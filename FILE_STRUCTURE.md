# Aivy — Complete Target File Structure (`FILE_STRUCTURE.md`)

```text
Aivy/
├── .env.example                          # Template for server-side API keys & DB URL (never commit real .env)
├── .gitignore                            # Excludes .env, *.db, storage/uploads, __pycache__
├── .streamlit/
│   └── config.toml                       # Dark navy theme defaults & headless server settings
├── GEMINI.md                             # Antigravity workspace rules (brand, architecture, security)
├── description.md                        # What Aivy does, architecture, routing & dynamic dataset overview
├── prd.md                                # Product Requirements Document
├── implementation.md                     # Technical implementation & phased build guide
├── FILE_STRUCTURE.md                     # This file tree reference
├── PROMPT.md                             # Master copy-paste prompt to build Aivy in Antigravity
├── requirements.txt                      # Lightweight Python dependencies for Streamlit Cloud / local
├── Dockerfile                            # Optional single-container deployment
│
├── .agents/                              # Antigravity workspace customizations
│   ├── rules/
│   │   └── aivy-architecture.md          # Routing, security & dynamic analytics guardrails
│   └── skills/
│       ├── aivy-brand-3d-ui/
│       │   ├── SKILL.md                  # Brand CSS, SVG logo, Splash & 5-state 3D AI Core skill
│       │   └── references/
│       │       └── design-tokens.md      # Palette hex codes, glassmorphism & animation specs
│       ├── aivy-langgraph-router/
│       │   ├── SKILL.md                  # LangGraph 5-stage pipeline & 6 provider adapters skill
│       │   └── references/
│       │       └── routing-matrix.md     # Intent -> Category -> Provider routing table
│       ├── aivy-dynamic-analytics/
│       │   ├── SKILL.md                  # LMSYS baseline seeding & dynamic new-data ingestion skill
│       │   └── references/
│       │       └── dataset-schema.md     # Telemetry schema & Historical-vs-New delta logic
│       └── aivy-streamlit-deploy/
│           ├── SKILL.md                  # Multi-view Streamlit app, RBAC auth & deployment skill
│           └── references/
│               └── env-and-deploy.md     # .env, secrets.toml & Streamlit Cloud checklist
│
├── app.py                                # Main Streamlit entry point (navigation, auth gate, theme injection)
│
├── core/                                 # Shared Python engine (used by Streamlit & optional FastAPI)
│   ├── __init__.py
│   ├── config.py                         # Server-side env/secrets loader & provider cost table
│   ├── auth/
│   │   ├── __init__.py
│   │   └── auth_service.py               # Password hashing, signup/login, RBAC ('user' | 'admin')
│   ├── db/
│   │   ├── __init__.py
│   │   ├── database.py                   # SQLAlchemy engine (SQLite dev / PostgreSQL prod)
│   │   ├── models.py                     # ORM models: User, Session, Message, TelemetryEvent, AgentLog
│   │   └── seed.py                       # Seeds demo users & historical_baseline.csv on first boot
│   ├── orchestrator/
│   │   ├── __init__.py
│   │   ├── state.py                      # LangGraph TypedDict state & pipeline stage event schema
│   │   ├── intent_classifier.py          # Classifies TEXT, RESEARCH, VIDEO, AUDIO + intent label
│   │   ├── model_router.py               # Selects OpenAI/Claude/Gemini/Perplexity/Runway/ElevenLabs
│   │   ├── response_processor.py         # Normalizes outputs, extracts sources, saves media
│   │   ├── quality_evaluator.py          # Scores quality/relevance & logs telemetry
│   │   └── graph.py                      # Compiled LangGraph StateGraph + streaming event iterator
│   ├── providers/
│   │   ├── __init__.py
│   │   ├── base.py                       # Abstract BaseProvider + uniform response contract
│   │   ├── openai_provider.py            # OpenAI (Text + Image) with sandbox fallback
│   │   ├── claude_provider.py            # Claude (Reasoning + Coding) with sandbox fallback
│   │   ├── gemini_provider.py            # Gemini (Multimodal + Image) with sandbox fallback
│   │   ├── perplexity_provider.py        # Perplexity (Research + Citations) with sandbox fallback
│   │   ├── runway_provider.py            # Runway (Video Gen + staged progress) with sandbox fallback
│   │   └── elevenlabs_provider.py        # ElevenLabs (Voice/TTS + WAV/MP3 asset) with fallback
│   └── analytics/
│       ├── __init__.py
│       ├── ingestion.py                  # Validates & ingests uploaded CSV/JSON & live chat events
│       └── metrics.py                    # Computes Cost, Tokens, Latency, Failure Rate & Baseline Deltas
│
├── backend/                              # Optional decoupled FastAPI SSE microservice
│   ├── __init__.py
│   └── main.py                           # FastAPI app with /health, /api/chat/stream (SSE), /api/analytics
│
├── ui/                                   # Lightweight Streamlit UI modules
│   ├── __init__.py
│   ├── theme.py                          # Outfit font, #0A0F1F glassmorphism CSS, Aivy SVG logo
│   ├── components/
│   │   ├── __init__.py
│   │   ├── three_core.py                 # Lightweight Three.js/Canvas Splash + 5-state 3D AI Core
│   │   ├── pipeline_viz.py               # Interactive Live Agent Pipeline 3D/glass node visualizer
│   │   ├── results_viewer.py             # Text+Sources, Image, Video (progress/error), Audio players
│   │   └── charts.py                     # Dark-navy Plotly visualizations for Usage & Monitoring
│   └── views/
│       ├── __init__.py
│       ├── landing.py                    # Screen 1: 3D Hero ("One Mind. Many Models.") & 6 provider pills
│       ├── auth.py                       # Screen 2: Login / Signup
│       ├── chat.py                       # Screen 3 & 4: AI Chat Workspace + Live Pipeline + Results Viewer
│       ├── history.py                    # Screen 5: Searchable Chat History & trace replay
│       ├── dashboard.py                  # Screen 6: Cost & Usage Dashboard (Historical + New Data)
│       ├── monitoring.py                 # Screen 7: Admin Monitoring (Latency, Failure Rate, Logs)
│       └── settings.py                   # Screen 8: Routing Policy, Lite 3D Mode, Data Ingestion/Reset
│
├── data/
│   ├── historical_baseline.csv           # Seeded LMSYS Chatbot Arena-derived historical telemetry
│   └── sample_new_traffic.csv            # Ready-to-upload sample dataset to test dynamic analytics shift
│
├── scripts/
│   └── fetch_lmsys_dataset.py            # Optional script to refresh historical_baseline.csv from HuggingFace
│
├── storage/                              # Runtime local file storage (gitignored contents)
│   ├── uploads/
│   ├── images/
│   ├── videos/
│   └── audio/
│
└── tests/
    ├── test_routing.py                   # Unit tests for Intent Classifier & Model Router
    ├── test_analytics.py                 # Verifies KPIs/charts change when new CSV/chat data is added
    └── test_auth_rbac.py                 # Verifies user vs admin access rules
```
