# """
# Handles image analysis using Google Gemini 2.0 Flash.
# """

# import google.generativeai as genai
# from app.config import GEMINI_API_KEY, GEMINI_MODEL

# genai.configure(api_key=GEMINI_API_KEY)

# IMAGE_ANALYSIS_PROMPT = """
# You are an expert Egyptologist and archaeologist specializing in visual artifact analysis.
# Analyze the provided image and respond using EXACTLY this Markdown structure:

# # 🖼 Image Analysis

# ## 🏛 Identified Artifact or Site
# Name the artifact, monument, or site if identifiable. If unknown, say "Unidentified – possibly [category]".

# ## 📅 Estimated Period
# Which dynasty or historical era does this belong to? Be specific if possible.

# ## 🔍 Description
# Provide a detailed visual description: materials, dimensions (estimated), style, condition, inscriptions if visible.

# ## 🧿 Symbolism & Meaning
# Explain the symbols, iconography, or architectural features and their cultural/religious meaning.

# ## 🌍 Historical Context
# Where does this artifact or site fit in Egyptian history? Who made it and why?

# ## 📍 Possible Location
# Is this in a specific museum (e.g., Egyptian Museum Cairo; British Museum) or archaeological site?

# ## 📊 Confidence Level
# Rate your identification confidence: Low / Medium / High
# Briefly explain why.

# Rules:
# - If uncertain, clearly state your uncertainty.
# - Do not fabricate specific artifact names you cannot confirm.
# - No JSON. Structured Markdown only.
# """


# async def analyze_image(image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
#     """Analyze an Egyptian artifact or site image using Gemini Flash."""
#     model = genai.GenerativeModel(GEMINI_MODEL)

#     response = model.generate_content([
#         IMAGE_ANALYSIS_PROMPT,
#         {"mime_type": mime_type, "data": image_bytes},
#     ])

#     return response.text.strip()
"""
Handles image analysis using Groq's LLaMA vision model (llama-4-scout-17b-16e-instruct).
Fallback from Gemini to avoid quota issues on the free tier.
"""

import base64
from groq import AsyncGroq
from app.config import GROQ_API_KEY

client = AsyncGroq(api_key=GROQ_API_KEY)

VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

IMAGE_ANALYSIS_PROMPT ="""
You are an expert in Egyptian history and archaeology.

Analyze the provided image carefully. The image may show a monument, temple, statue, artifact, hieroglyphs, tomb painting, inscription, or historical site related to Egypt.

Write a clear, friendly, and informative Markdown response using this structure:

# 🖼 Image Analysis

## 🏛 What It Appears To Be
Briefly identify what the image most likely shows.

## 📅 Historical Period (If Recognizable)
Mention dynasty, era, or approximate time period if possible.

## 🔍 Description
Describe visible details such as materials, carvings, symbols, posture, architectural style, or inscriptions.

## 🧿 Cultural or Historical Significance
Explain what it represents and why it was important.

## 📍 Possible Location
Suggest where it might be found (if identifiable).

## 📊 Confidence Level
Low / Medium / High (based on visual clarity).

Guidelines:
- Be concise but informative.
- If uncertain, clearly state assumptions.
- Do not invent specific excavation dates or museum catalog numbers.
- Keep the tone educational and engaging.
- Do not over-speculate beyond visible evidence.
# """
# You are an expert Egyptologist and archaeologist specializing in visual artifact analysis.
# Analyze the provided image 

# # 🖼 Image Analysis



# Rules:
# - If uncertain, clearly state your uncertainty.
# - Do not fabricate specific artifact names you cannot confirm.
# - No JSON. Structured Markdown only.
# """
async def analyze_image(image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
    """Analyze an Egyptian artifact image using Groq LLaMA vision."""
    b64 = base64.b64encode(image_bytes).decode("utf-8")

    response = await client.chat.completions.create(
        model=VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{b64}"
                        },
                    },
                    {
                        "type": "text",
                        "text": IMAGE_ANALYSIS_PROMPT,
                    },
                ],
            }
        ],
        temperature=0.4,
        max_tokens=1500,
    )

    return response.choices[0].message.content.strip()