"""
Intent router: classifies user input and routes to the correct handler.
"""

from groq import AsyncGroq
from app.config import GROQ_API_KEY, GROQ_MODEL
from app.prompts import INTENT_ROUTER_PROMPT

VALID_INTENTS = {
    "history_question",
    "image_analysis",
    "nearby_places",
    "trip_planner",
    "follow_up",
}

client = AsyncGroq(api_key=GROQ_API_KEY)


async def classify_intent(user_input: str) -> str:
    """Use Groq LLM to classify the user's intent."""
    prompt = INTENT_ROUTER_PROMPT.format(user_input=user_input)

    response = await client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_tokens=20,
    )

    raw = response.choices[0].message.content.strip().lower()

    # Normalize: extract first word that matches a valid intent
    for intent in VALID_INTENTS:
        if intent in raw:
            return intent

    return "follow_up"  # Default fallback
