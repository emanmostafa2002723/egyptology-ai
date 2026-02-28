import os
from pathlib import Path
from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)

GROQ_API_KEY   = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Groq — fast general model for routing, travel, follow-ups
GROQ_MODEL = "llama-3.3-70b-versatile"

# Gemini 2.0 Flash — fast, knowledgeable, free tier, great for history
HISTORY_MODEL = "gemini-flash-latest"

# Groq LLaMA 4 Scout — vision model for image analysis
VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

print(f"🔍 Looking for .env at: {ENV_PATH}")
print(f"📄 .env file exists:    {ENV_PATH.exists()}")
print(f"🔑 GROQ_API_KEY:        {'✅' if GROQ_API_KEY  else '❌ MISSING'}")
print(f"🔑 GEMINI_API_KEY:      {'✅' if GEMINI_API_KEY else '❌ MISSING'}")

if not GROQ_API_KEY:
    raise ValueError(f"GROQ_API_KEY is not set. Looked for .env at: {ENV_PATH}")
if not GEMINI_API_KEY:
    raise ValueError(f"GEMINI_API_KEY is not set. Looked for .env at: {ENV_PATH}")

