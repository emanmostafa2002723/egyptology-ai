# """
# Handles full Egypt trip itinerary planning using Groq LLaMA.
# """

# from groq import AsyncGroq
# from app.config import GROQ_API_KEY, GROQ_MODEL
# from app.prompts import TRIP_PLANNER_PROMPT

# client = AsyncGroq(api_key=GROQ_API_KEY)


# async def plan_trip(user_input: str, history: list = None) -> str:
#     messages = [
#         {
#             "role": "system",
#             "content": (
#                 "You are an expert Egyptian travel planner. "
#                 "Be geographically logical and tourist-friendly. "
#                 "Respond in clean Markdown. Never use JSON."
#             ),
#         }
#     ]

#     if history:
#         for turn in history:
#             messages.append({"role": turn["role"], "content": turn["content"]})

#     messages.append({"role": "user", "content": TRIP_PLANNER_PROMPT.format(user_input=user_input)})

#     response = await client.chat.completions.create(
#         model=GROQ_MODEL,
#         messages=messages,
#         temperature=0.6,
#         max_tokens=2000,
#     )

#     return response.choices[0].message.content.strip()
"""
Trip planner via Groq — streaming enabled.
"""
from groq import AsyncGroq
from app.config import GROQ_API_KEY, GROQ_MODEL
from app.prompts import TRIP_PLANNER_PROMPT

client = AsyncGroq(api_key=GROQ_API_KEY)


async def plan_trip(user_input: str, history: list = None):
    messages = [{"role": "system", "content": "Expert Egyptian travel planner. Markdown only. No JSON."}]
    if history:
        for turn in history:
            messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": TRIP_PLANNER_PROMPT.format(user_input=user_input)})

    stream = await client.chat.completions.create(
        model=GROQ_MODEL, messages=messages, temperature=0.6, max_tokens=1800, stream=True
    )
    async for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta