# Master Build Prompt for Antigravity (`PROMPT.md`)

Copy and paste the prompt below directly into **Antigravity** inside your Aivy workspace (after extracting the zip):

---

```text
Build **Aivy — Intelligent Multi-Model AI Agent Orchestration Platform** as a lightweight, deployable **Streamlit** web application by following the project specifications and workspace skills already present in this repository:

1. Read `GEMINI.md`, `.agents/rules/aivy-architecture.md`, `description.md`, `prd.md`, `implementation.md`, and `FILE_STRUCTURE.md`.
2. Activate and follow the 4 workspace skills in `.agents/skills/`:
   - `aivy-brand-3d-ui`
   - `aivy-langgraph-router`
   - `aivy-dynamic-analytics`
   - `aivy-streamlit-deploy`

Build the application step by step in these 5 phases, verifying each phase before moving on:

- **Phase 1 (Design System, Logo, Splash & 3D AI Core)**:
  - Create `requirements.txt`, `.env.example`, `.gitignore`, and `.streamlit/config.toml`.
  - Implement `ui/theme.py` with Outfit typography, `#0A0F1F` deep navy background, `#2B50F0` blue, `#35C9E0` cyan, `#795BFF` purple, glassmorphism cards, subtle 3D grid, and the inline SVG white chat-bubble voice-wave Aivy logo + lowercase `aivy` wordmark.
  - Implement `ui/components/three_core.py` with the particle-assembly Splash Screen and the 5-state 3D AI Core (`IDLE`, `LISTENING`, `THINKING`, `PROCESSING`, `COMPLETED`), supporting Lite 3D Mode and `prefers-reduced-motion` while targeting 60 FPS.

- **Phase 2 (Database, Auth/RBAC & Well-Known Historical Dataset)**:
  - Implement `core/db/` with SQLAlchemy supporting SQLite (`sqlite:///data/aivy.db`) and PostgreSQL (`DATABASE_URL`).
  - Implement `core/auth/auth_service.py` with PBKDF2 password hashing and `user` / `admin` roles.
  - Create `data/historical_baseline.csv` (500 realistic records derived from the well-known **LMSYS Chatbot Arena Conversations** `lmsys/chatbot_arena_conversations` schema mapped across OpenAI, Claude, Gemini, Perplexity, Runway, ElevenLabs and `TEXT`/`RESEARCH`/`VIDEO`/`AUDIO`) plus `scripts/fetch_lmsys_dataset.py` and `data/sample_new_traffic.csv` for testing dynamic analytics updates.
  - Auto-seed `historical_baseline.csv` and demo accounts on first startup.

- **Phase 3 (LangGraph Pipeline & 6 AI Providers)**:
  - Implement `core/orchestrator/` (`Intent Classifier` → `Model Router` (`Auto` default) → `Provider Execution` → `Response Processor` → `Quality Evaluator`) and `core/providers/` for OpenAI, Claude, Gemini, Perplexity, Runway (with staged progress updates), and ElevenLabs.
  - Keep all API keys strictly in `.env` / `st.secrets`; when keys are absent, run seamlessly in Sandbox Simulation mode with real generated demo text/citations/images/audio/video assets.
  - Implement `ui/components/pipeline_viz.py` driven by real orchestrator stage events.

- **Phase 4 (Screens 1–5)**:
  - Build `ui/views/landing.py` ("One Mind. Many Models.", floating 6 provider glass pills, "Experience Aivy" CTA), `ui/views/auth.py` (Login/Signup), `ui/views/chat.py` (Text, Voice input/upload, File upload, `Auto` model dropdown, Live 3D Core + Pipeline), `ui/components/results_viewer.py` (Text+Sources, Image, Video with loading/progress/error states, Audio player), and `ui/views/history.py`.

- **Phase 5 (Dynamic Analytics, Monitoring, Settings, Optional FastAPI SSE & Tests)**:
  - Implement `core/analytics/ingestion.py` and `metrics.py` so uploading new CSV/JSON data or running live chat queries immediately updates all KPIs, baseline deltas, Cost & Usage charts (`ui/views/dashboard.py`), and Admin-only Monitoring (`ui/views/monitoring.py`: latency, failure rate, API/Error/Agent logs, dataset shift).
  - Build `ui/views/settings.py` (routing policy, Lite 3D Mode, budget limits, CSV/JSON upload & Reset to Historical Baseline) and optional `backend/main.py` FastAPI SSE server.
  - Write and run `pytest tests/` and launch `streamlit run app.py` to verify all 8 screens work cleanly end-to-end with zero errors.
```
