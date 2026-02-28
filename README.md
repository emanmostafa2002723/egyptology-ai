# 🏺 Egyptology Smart Assistant

> A production-ready, multi-model AI assistant specialized in Egyptian history, artifact image analysis, and Egypt travel planning — powered by **Groq LLaMA 3.3 70B** and **Google Gemini 1.5 Flash**.

---

## 📌 Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Models](#models)
- [Prompt Engineering](#prompt-engineering)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [API Usage](#api-usage)
- [Example Outputs](#example-outputs)
- [Deployment Guide](#deployment-guide)

---

## 🎯 Project Overview

The **Egyptology Smart Assistant** is a domain-specialized AI backend that handles four types of user requests:

| Intent | Description |
|---|---|
| `history_question` | Academic answers about pharaohs, dynasties, myths, artifacts |
| `image_analysis` | Visual identification of Egyptian artifacts and monuments |
| `nearby_places` | Restaurant, hotel, and activity recommendations near Egyptian sites |
| `trip_planner` | Full multi-day Egypt travel itineraries |

All responses are returned as **clean, structured Markdown** — no JSON, no unformatted text.

### Key Design Decisions

- ✅ **Prompt engineering only** — no RAG, no embeddings, no vector databases
- ✅ **Free-tier API models** (Groq free tier + Gemini free tier)
- ✅ **Intent routing** — a lightweight LLM call classifies each request before routing
- ✅ **Domain restriction** — non-Egypt topics are gracefully refused
- ✅ **Async FastAPI** — all model calls are non-blocking

---

## 🏗 Architecture

```
User Request
     │
     ▼
┌─────────────────────────────┐
│     POST /ask               │
│  (text input)               │
└────────────┬────────────────┘
             │
             ▼
    ┌─────────────────┐
    │  Intent Router  │  ← Groq LLaMA (fast, low-token classification)
    └────────┬────────┘
             │
    ┌────────┴──────────────────────────────┐
    │                                       │
    ▼                                       ▼
history_question          nearby_places / trip_planner / follow_up
    │                                       │
    ▼                                       ▼
Groq LLaMA 3.3 70B              Groq LLaMA 3.3 70B
(History Prompt)           (Nearby/Planner/Follow-up Prompts)
    │                                       │
    └─────────────┬─────────────────────────┘
                  │
                  ▼
         Structured Markdown Response


User Uploads Image
     │
     ▼
┌─────────────────────────────┐
│   POST /analyze-image       │
└────────────┬────────────────┘
             │
             ▼
   Google Gemini 1.5 Flash
   (Image Analysis Prompt)
             │
             ▼
   Structured Markdown Response
```

---

## 🤖 Models

### Text Model: Groq — LLaMA 3.3 70B Versatile
- **Used for:** History Q&A, travel recommendations, trip planning, follow-up conversation, intent classification
- **Why Groq:** Ultra-fast inference (hundreds of tokens/second), generous free tier, excellent instruction following
- **API:** `https://api.groq.com`

### Image Model: Google Gemini 1.5 Flash
- **Used for:** Artifact recognition, monument analysis, hieroglyph reading, image-based Q&A
- **Why Gemini Flash:** Multimodal (text + image), strong visual reasoning, free tier available
- **API:** Google AI Studio (`https://aistudio.google.com`)

---

## 🧠 Prompt Engineering

This project uses **prompt engineering exclusively** — no vector databases, no RAG pipelines.

### How It Works

Every prompt template in `app/prompts.py` is carefully crafted with:

1. **Role definition** — the model is told exactly what expert it is
2. **Mandatory output format** — exact Markdown structure with headers, bullets, and emojis specified
3. **Domain constraints** — explicit instructions to refuse off-topic requests
4. **Quality rules** — no speculation, no JSON, academic tone

### Intent Router
A minimal 2-shot classification prompt sends the user's input to Groq with `temperature=0` and `max_tokens=20`. This is deliberately cheap and fast — it only needs to return one of five labels.

### History Prompt Strategy
The history prompt enforces a 6-section Markdown structure. By specifying **exactly** which headings to use (with emojis as markers), the model reliably produces consistent output that can be rendered directly in any Markdown viewer.

### Image Analysis Prompt
Sent directly to Gemini with the image bytes. Includes a 7-section template covering identification, period, description, symbolism, context, location, and confidence level. The prompt explicitly instructs the model to express uncertainty rather than fabricate.

### Trip Planner Prompt
Uses a day-by-day template with morning/afternoon/evening/food sub-sections. Geographic logic is enforced by prompt instruction ("Cairo → Luxor → Aswan, not random jumps").

---

## 📁 Project Structure

```
egyptology-ai/
│
├── app/
│   ├── __init__.py         # Package marker
│   ├── main.py             # FastAPI app, routes, CORS
│   ├── router.py           # Intent classification via Groq
│   ├── prompts.py          # All prompt templates
│   ├── history_model.py    # History Q&A handler (Groq)
│   ├── image_model.py      # Image analysis handler (Gemini)
│   ├── travel_model.py     # Nearby recommendations handler (Groq)
│   ├── trip_planner.py     # Trip itinerary handler (Groq)
│   ├── config.py           # API key loading, model names
│   └── utils.py            # Validation, sanitization, error helpers
│
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── .gitignore              # Git exclusions
├── Dockerfile              # Container deployment
└── README.md               # This file
```

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.10+
- A [Groq API key](https://console.groq.com/keys) (free)
- A [Gemini API key](https://aistudio.google.com/app/apikey) (free)

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/egyptology-ai.git
cd egyptology-ai
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your real API keys:

```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
GEMINI_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxx
```

### 5. Run the Server

```bash
uvicorn app.main:app --reload --port 8000
```

The API is now live at `http://localhost:8000`

Interactive API docs: `http://localhost:8000/docs`

---

## 🚀 API Usage

### POST `/ask` — Text Questions

**Request:**
```json
{
  "message": "Who was Cleopatra and what was her role in Egyptian history?"
}
```

**Response:**
```json
{
  "intent": "history_question",
  "response": "# 🏺 Cleopatra VII – The Last Pharaoh of Egypt\n\n## 📜 Historical Period\n..."
}
```

**cURL example:**
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"message": "Tell me about the Valley of the Kings"}'
```

---

### POST `/analyze-image` — Image Upload

**Request:** Multipart form upload

```bash
curl -X POST http://localhost:8000/analyze-image \
  -F "file=@artifact.jpg"
```

**Response:**
```json
{
  "intent": "image_analysis",
  "response": "# 🖼 Image Analysis\n\n## 🏛 Identified Artifact or Site\nCanopic Jar..."
}
```

**Supported formats:** JPEG, PNG, WebP  
**Max file size:** 10 MB

---

### GET `/health` — Health Check

```bash
curl http://localhost:8000/health
# {"status": "healthy"}
```

---

## 📄 Example Outputs

### History Question

**Input:** `"What was the purpose of the pyramids of Giza?"`

```markdown
# 🏺 The Pyramids of Giza – Royal Tombs of the Old Kingdom

## 📜 Historical Period
Old Kingdom, 4th Dynasty (c. 2580–2510 BCE) — the era of Egypt's greatest monumental construction.

## 📖 Overview
The three main pyramids at Giza were built as royal tombs for Pharaohs Khufu, Khafre, and Menkaure...
[continues with full structured response]

## 🔑 Key Facts
- The Great Pyramid of Khufu stood 146.5 meters tall, making it the tallest man-made structure for over 3,800 years
- Approximately 2.3 million stone blocks were used in its construction
- The complex includes the Sphinx, mortuary temples, and subsidiary pyramids for queens

## ⭐ Historical Importance
The Giza pyramids represent the pinnacle of Old Kingdom administrative power...

## 🗺 Related Sites
- Saqqara Step Pyramid – earlier prototype by Imhotep
- Dahshur – Bent Pyramid and Red Pyramid of Sneferu
- Valley of the Kings, Luxor – later royal burial tradition
```

---

### Trip Planner

**Input:** `"Plan a 5-day trip to Egypt for a history enthusiast"`

```markdown
# 🇪🇬 5-Day Egypt Travel Itinerary

## ✈️ Trip Overview
An immersive journey through 5,000 years of civilization — from Cairo's iconic pyramids to Luxor's temple complexes and the serene waters of Aswan.

---

## 🗓 Day 1 – Cairo

### 🌅 Morning
Visit the Giza Plateau: explore the Great Pyramid, Khafre's Pyramid, and the Great Sphinx...

### ☀️ Afternoon
Egyptian Museum in Tahrir Square — home to Tutankhamun's golden mask and thousands of artifacts...
```

---

### Nearby Recommendations

**Input:** `"What should I do near Luxor?"`

```markdown
# 🌍 Nearby Recommendations for Luxor

## 🍽 Restaurants
- **Sofra Restaurant** – Beloved local spot serving authentic Egyptian cuisine; try the molokhia and grilled meats
- **1886 Restaurant (Winter Palace)** – Elegant colonial dining with Nile views; mid-to-high price range

## 🏨 Hotels
- **Sofitel Winter Palace** – Luxury heritage hotel built in 1886; historic gardens overlooking the Nile
- **Steigenberger Nile Palace** – Upscale riverside hotel with pool; ideal for families

## 🎯 Activities
- Valley of the Kings – Explore royal tombs of New Kingdom pharaohs including Tutankhamun
- Karnak Temple Complex – Largest religious complex in ancient Egypt; stunning at sunset
```

---

## 🌐 Deployment Guide

### Option A: Render (Recommended — Free Tier)

1. Push to GitHub:
```bash
git init
git add .
git commit -m "Initial commit: Egyptology Smart Assistant"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/egyptology-ai.git
git push -u origin main
```

2. Go to [render.com](https://render.com) → New Web Service → Connect your GitHub repo

3. Configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Environment:** Python 3.11

4. Add Environment Variables in Render dashboard:
   - `GROQ_API_KEY` = your key
   - `GEMINI_API_KEY` = your key

---

### Option B: Railway

1. Install Railway CLI:
```bash
npm install -g @railway/cli
railway login
```

2. Deploy:
```bash
railway init
railway up
```

3. Set environment variables:
```bash
railway variables set GROQ_API_KEY=your_key
railway variables set GEMINI_API_KEY=your_key
```

---

### Option C: Docker

```bash
# Build
docker build -t egyptology-ai .

# Run
docker run -p 8000:8000 \
  -e GROQ_API_KEY=your_key \
  -e GEMINI_API_KEY=your_key \
  egyptology-ai
```

---

## 📋 Tech Stack

| Component | Technology |
|---|---|
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| Text Model | Groq API — LLaMA 3.3 70B Versatile |
| Image Model | Google Gemini 1.5 Flash |
| Environment Config | python-dotenv |
| Data Validation | Pydantic v2 |
| Containerization | Docker |

---

## 🔮 Possible Extensions

- Add a React/Next.js frontend with Markdown rendering
- Implement conversation history (in-memory or Redis)
- Add support for Arabic language queries
- Integrate a map layer for site recommendations
- Add streaming responses for long itineraries

---

## 📜 License

MIT License — free to use, modify, and distribute.

---

*Built with ❤️ for history enthusiasts and Egypt lovers.*
