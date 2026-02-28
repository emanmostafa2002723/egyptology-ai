"""
Egyptology Smart Assistant – FastAPI with streaming support.
"""

import json
import uuid
import re
from typing import Optional, AsyncGenerator

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.router import classify_intent
from app.history_model import answer_history_question
from app.image_model import analyze_image
from app.travel_model import get_nearby_recommendations
from app.trip_planner import plan_trip
from app.utils import validate_image_type, sanitize_markdown, build_error_response

from groq import AsyncGroq
from app.config import GROQ_API_KEY, GROQ_MODEL
from app.prompts import FOLLOW_UP_PROMPT

groq_client = AsyncGroq(api_key=GROQ_API_KEY)

# ─── Session memory ───────────────────────────────────────────────────────────
sessions: dict[str, list] = {}
MAX_HISTORY = 16


def get_history(sid: str) -> list:
    return sessions.get(sid, [])


def save_turn(sid: str, user_msg: str, assistant_msg: str):
    if sid not in sessions:
        sessions[sid] = []
    sessions[sid].append({"role": "user",      "content": user_msg})
    sessions[sid].append({"role": "assistant",  "content": assistant_msg})
    sessions[sid] = sessions[sid][-MAX_HISTORY:]


# ─── Follow-up (streaming) ────────────────────────────────────────────────────
async def handle_follow_up(user_input: str, history: list):
    history_text = "\n".join(
        f"{'User' if t['role']=='user' else 'Assistant'}: {t['content']}"
        for t in history[-6:]
    )
    prompt = FOLLOW_UP_PROMPT.format(history=history_text or "None", user_input=user_input)
    stream = await groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=600,
        stream=True,
    )
    async for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


# ─── App ──────────────────────────────────────────────────────────────────────
app = FastAPI(title="Egyptology Smart Assistant", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)


# ─── Models ───────────────────────────────────────────────────────────────────
class AskRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class AskResponse(BaseModel):
    intent: str
    response: str
    session_id: str


# ─── SSE helper ──────────────────────────────────────────────────────────────
def sse(data: str) -> str:
    """Format a Server-Sent Event."""
    return f"data: {json.dumps(data)}\n\n"


async def stream_response(intent: str, generator, session_id: str, user_input: str) -> AsyncGenerator:
    """Wrap any async generator into SSE format and save to session when done."""
    # Send intent first so the UI knows what's coming
    yield sse({"type": "intent", "value": intent, "session_id": session_id})

    full = ""
    try:
        async for chunk in generator:
            full += chunk
            yield sse({"type": "chunk", "value": chunk})
    except Exception as e:
        yield sse({"type": "error", "value": str(e)})
        return

    # Save completed turn to memory
    save_turn(session_id, user_input, sanitize_markdown(full))
    yield sse({"type": "done", "value": ""})


# ─── Routes ───────────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    return {"status": "online", "version": "2.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/stream")
async def stream_ask(request: AskRequest):
    """
    Streaming endpoint using Server-Sent Events.
    The UI connects here and receives chunks as they're generated.
    """
    user_input = request.message.strip()
    if not user_input:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    session_id = request.session_id or str(uuid.uuid4())
    history    = get_history(session_id)

    try:
        intent = await classify_intent(user_input)
    except Exception as e:
        intent = "follow_up"

    if intent == "history_question":
        gen = answer_history_question(user_input, history)
    elif intent == "nearby_places":
        gen = get_nearby_recommendations(user_input, history)
    elif intent == "trip_planner":
        gen = plan_trip(user_input, history)
    elif intent == "image_analysis":
        async def _image_msg():
            yield "Please use the 📷 upload button to attach your image."
        gen = _image_msg()
    else:
        gen = handle_follow_up(user_input, history)

    return StreamingResponse(
        stream_response(intent, gen, session_id, user_input),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",   # disables Nginx buffering
        },
    )


@app.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest):
    """Non-streaming fallback endpoint."""
    user_input = request.message.strip()
    if not user_input:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    session_id = request.session_id or str(uuid.uuid4())
    history    = get_history(session_id)

    try:
        intent = await classify_intent(user_input)
        full   = ""

        if intent == "history_question":
            async for chunk in answer_history_question(user_input, history):
                full += chunk
        elif intent == "nearby_places":
            async for chunk in get_nearby_recommendations(user_input, history):
                full += chunk
        elif intent == "trip_planner":
            async for chunk in plan_trip(user_input, history):
                full += chunk
        elif intent == "image_analysis":
            full = "Please use the 📷 upload button to attach your image."
        else:
            async for chunk in handle_follow_up(user_input, history):
                full += chunk

        full = sanitize_markdown(full)
        save_turn(session_id, user_input, full)
        return AskResponse(intent=intent, response=full, session_id=session_id)

    except Exception as e:
        raise HTTPException(status_code=500, detail=build_error_response(str(e))["response"])


@app.post("/analyze-image", response_model=AskResponse)
async def analyze_image_endpoint(file: UploadFile = File(...), session_id: Optional[str] = None):
    sid = session_id or str(uuid.uuid4())
    try:
        mime_type   = validate_image_type(file)
        image_bytes = await file.read()
        if len(image_bytes) > 10 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Image too large. Max 10 MB.")
        answer = await analyze_image(image_bytes, mime_type)
        answer = sanitize_markdown(answer)
        save_turn(sid, "[Image uploaded]", answer)
        return AskResponse(intent="image_analysis", response=answer, session_id=sid)
    except ValueError as ve:
        raise HTTPException(status_code=415, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=build_error_response(str(e))["response"])


@app.delete("/session/{session_id}/clear")
async def clear_session(session_id: str):
    sessions.pop(session_id, None)
    return {"status": "cleared", "session_id": session_id}