# """
# Handles Egyptian history questions using Google Gemini 3 Flash Preview.
# Gemini 3 Flash has Pro-level reasoning at Flash speed, with a free tier.
# """

# import re
# import google.generativeai as genai
# from app.config import GEMINI_API_KEY, HISTORY_MODEL
# from app.prompts import HISTORY_PROMPT

# genai.configure(api_key=GEMINI_API_KEY)


# async def answer_history_question(user_input: str, history: list = None) -> str:
#     """Generate a history answer using Gemini 3 Flash with reasoning."""

#     model = genai.GenerativeModel(
#         model_name=HISTORY_MODEL,
#         system_instruction=(
#             "You are an expert Egyptologist. Respond in clean Markdown. "
#             "Match response length to question complexity — short questions get short answers. "
#             "Never use JSON. Never discuss topics outside ancient Egypt and Egyptology."
#         ),
#     )

#     # Build conversation history for Gemini's chat format
#     gemini_history = []
#     if history:
#         for turn in history:
#             role = "user" if turn["role"] == "user" else "model"
#             gemini_history.append({"role": role, "parts": [turn["content"]]})

#     chat = model.start_chat(history=gemini_history)

#     prompt = HISTORY_PROMPT.format(user_input=user_input)

#     response = chat.send_message(
#         prompt,
#         generation_config=genai.GenerationConfig(
#             temperature=0.5,
#             max_output_tokens=2000,
#         ),
#     )

#     content = response.text.strip()

#     # Strip any leftover think tags just in case
#     content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()

#     return content
# """
# History questions via Gemini — streaming wrapped in async generator.
# """
# import re
# import asyncio
# import google.generativeai as genai
# from app.config import GEMINI_API_KEY, HISTORY_MODEL
# from app.prompts import HISTORY_PROMPT

# genai.configure(api_key=GEMINI_API_KEY)


# async def answer_history_question(user_input: str, history: list = None):
#     """Yields text chunks as they stream from Gemini."""
#     model = genai.GenerativeModel(
#         model_name=HISTORY_MODEL,
#         system_instruction=(
#             "You are an expert Egyptologist. Respond in clean Markdown. "
#             "Match length to complexity. Never discuss non-Egypt topics."
#         ),
#     )

#     gemini_history = []
#     if history:
#         for turn in history:
#             role = "user" if turn["role"] == "user" else "model"
#             gemini_history.append({"role": role, "parts": [turn["content"]]})

#     chat = model.start_chat(history=gemini_history)
#     prompt = HISTORY_PROMPT.format(user_input=user_input)

#     # Gemini's stream=True returns a sync iterator — run it in a thread
#     # so we don't block the async event loop
#     loop = asyncio.get_event_loop()
#     response = await loop.run_in_executor(
#         None,
#         lambda: chat.send_message(
#             prompt,
#             generation_config=genai.GenerationConfig(
#                 temperature=0.5,
#                 max_output_tokens=1500,
#             ),
#             stream=True,
#         )
#     )

#     # response is now a sync iterable of chunks — yield each one
#     for chunk in response:
#         if chunk.text:
#             yield chunk.text
#             await asyncio.sleep(0)   # yield control back to event loop between chunks

"""
History questions via Gemini — true async streaming using the new google-genai SDK.
"""
from google import genai
from google.genai import types
from app.config import GEMINI_API_KEY, HISTORY_MODEL
from app.prompts import HISTORY_PROMPT

# New SDK: single client with native async support
client = genai.Client(api_key=GEMINI_API_KEY)


async def answer_history_question(user_input: str, history: list = None):
    """Yields text chunks as they truly stream from Gemini — non-blocking."""

    # Build conversation history in the new SDK format
    contents = []
    if history:
        for turn in history:
            role = "user" if turn["role"] == "user" else "model"
            contents.append({"role": role, "parts": [{"text": turn["content"]}]})

    # Add current question
    contents.append({
        "role": "user",
        "parts": [{"text": HISTORY_PROMPT.format(user_input=user_input)}]
    })

    # True async streaming — no thread pool, no blocking
    async for chunk in await client.aio.models.generate_content_stream(
        model=HISTORY_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are an expert Egyptologist. Respond in clean Markdown. "
                "Match length to complexity. Never discuss non-Egypt topics."
            ),
            temperature=0.5,
            max_output_tokens=1500,
        ),
    ):
        if chunk.text:
            yield chunk.text