# Environment Variables & Lightweight Deployment Checklist

## `.env.example`
```ini
# Database (SQLite by default for lightweight deploy; PostgreSQL for production)
DATABASE_URL=sqlite:///data/aivy.db

# Optional AI Provider API Keys (Leave blank to run in Sandbox/Mock Mode)
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
GEMINI_API_KEY=
PERPLEXITY_API_KEY=
RUNWAY_API_KEY=
ELEVENLABS_API_KEY=

# App Security
AIVY_SECRET_KEY=change-me-in-production
```

## Lightweight `requirements.txt`
```text
streamlit>=1.39.0
langgraph>=0.2.0
langchain-core>=0.3.0
pandas>=2.2.0
plotly>=5.24.0
sqlalchemy>=2.0.30
pydantic>=2.9.0
python-dotenv>=1.0.1
httpx>=0.27.2
fastapi>=0.115.0
uvicorn>=0.30.0
sse-starlette>=2.1.0
pytest>=8.3.0
```

## Deployment Targets
1. **Local / Dev**:
   `pip install -r requirements.txt` → `streamlit run app.py`
2. **Streamlit Community Cloud**:
   Set entry point to `app.py`, copy `.env` keys into Streamlit Cloud **Secrets** (`[secrets]`), keep `DATABASE_URL=sqlite:///data/aivy.db` (or external PostgreSQL URL for persistent multi-instance storage).
3. **Optional FastAPI SSE Mode**:
   Run `uvicorn backend.main:app --port 8000` alongside `streamlit run app.py` when testing decoupled SSE streaming.
