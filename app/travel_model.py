# """
# Handles nearby place recommendations using Groq LLaMA.
# """

# from groq import AsyncGroq
# from app.config import GROQ_API_KEY, GROQ_MODEL
# from app.prompts import NEARBY_PROMPT

# client = AsyncGroq(api_key=GROQ_API_KEY)


# async def get_nearby_recommendations(user_input: str, history: list = None) -> str:
#     messages = [
#         {
#             "role": "system",
#             "content": (
#                 "You are an Egyptian travel concierge. Give geographically accurate, "
#                 "realistic recommendations for Egyptian locations only. "
#                 "Respond in clean Markdown. Never use JSON."
#             ),
#         }
#     ]

#     if history:
#         for turn in history:
#             messages.append({"role": turn["role"], "content": turn["content"]})

#     messages.append({"role": "user", "content": NEARBY_PROMPT.format(user_input=user_input)})

#     response = await client.chat.completions.create(
#         model=GROQ_MODEL,
#         messages=messages,
#         temperature=0.5,
#         max_tokens=1200,
#     )

#     return response.choices[0].message.content.strip()
"""
Nearby recommendations via Groq — streaming enabled.
"""
from groq import AsyncGroq
from app.config import GROQ_API_KEY, GROQ_MODEL
from app.prompts import NEARBY_PROMPT

client = AsyncGroq(api_key=GROQ_API_KEY)


async def get_nearby_recommendations(user_input: str, history: list = None):
    messages = [{ "role": "system",
           "content": (
               "You are an Egyptian travel concierge. Give geographically accurate, "
               "realistic recommendations for Egyptian locations only. "
                "Respond in clean Markdown. Never use JSON.")}]
    if history:
        for turn in history:
            messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": NEARBY_PROMPT.format(user_input=user_input)})

    stream = await client.chat.completions.create(
        model=GROQ_MODEL, messages=messages, temperature=0.5, max_tokens=1000, stream=True
    )
    async for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta