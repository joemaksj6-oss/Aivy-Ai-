# GEMINI.md — Aivy Workspace Rules for Antigravity

## Project Identity
- **Project**: Aivy — Intelligent Multi-Model AI Agent Orchestration Platform
- **Tagline**: *"One Mind. Many Models."* / *"One intelligent workspace. Multiple AI models. Infinite possibilities."*
- **Architecture Mode**: Lightweight, deployable **Streamlit** web application with an embedded modular Python/LangGraph orchestration core (`core/`) and optional decoupled **FastAPI** SSE server (`backend/`).

## Visual Identity & Design System (Strict)
- **Logo**: White rounded chat bubble containing 4 vertical rounded voice-waveform bars, paired with lowercase `aivy` geometric wordmark.
- **Color Palette**:
  - Primary Blue: `#2B50F0`
  - Deep Navy Background: `#0A0F1F`
  - Neon Cyan: `#35C9E0`
  - Pure White: `#FFFFFF`
  - Secondary Purple: `#795BFF`
- **Typography**: `Outfit` (loaded via Google Fonts). Use large geometric headings with clean hierarchy.
- **Style**: Glassmorphism cards (`rgba(16, 24, 48, 0.55)` + `backdrop-filter: blur(16px)`), subtle neon edge glow, subtle 3D perspective grid, soft ambient particles.
- **Anti-Patterns (Avoid)**:
  - Never make Aivy look like a generic white/gray SaaS dashboard or stock Streamlit app (hide default Streamlit header/footer chrome where appropriate and style with custom CSS).
  - Avoid cluttered borders, cartoonish graphics, or excessive distracting animations.
  - Keep 3D lightweight: use a compact Three.js / Canvas HTML component via `st.components.v1.html` with a Lite Mode toggle and `prefers-reduced-motion` support targeting 60 FPS.

## Architecture & Routing Rules
1. **LangGraph Pipeline**: Every prompt must traverse:
   `Intent Classifier` → `Task Category` (`TEXT` | `RESEARCH` | `MEDIA:VIDEO` | `MEDIA:AUDIO`) → `AI Model Router` → `Selected Provider` (`OpenAI`, `Claude`, `Gemini`, `Perplexity`, `Runway`, `ElevenLabs`) → `Response Processor` → `Quality Evaluator` → `Final Response`.
2. **Real-Time Events**: Emit structured pipeline stage events (`stage`, `status`, `provider`, `latency_ms`, `tokens`, `cost_usd`, `quality_score`) so the UI 3D AI Core and Live Agent Pipeline animate from real execution state.
3. **Resilient Mock/Sandbox Fallback**: If an external provider API key is missing in `.env` / `st.secrets`, seamlessly fall back to a clearly badged simulated provider adapter so the entire app, pipeline, media players, and analytics remain 100% functional out of the box.

## Security & Data Rules
- **Secrets Isolation**: API keys MUST ONLY live in `.env` (backend/server environment) or Streamlit `secrets.toml` on the server—never hardcode keys, never print them in logs, and never send them to browser JS/HTML components.
- **Auth & RBAC**: Enforce authentication and role-based access control (`user` vs `admin`). Restrict the **Admin Monitoring** screen (latency, failure rate, system/agent/error logs) to `admin` role only.
- **Dataset-Driven Dynamic Analytics**:
  - Build the analytical baseline on a well-known public dataset (**LMSYS Chatbot Arena Conversations**, `lmsys/chatbot_arena_conversations`, stored as a lightweight seeded historical CSV in `data/historical_baseline.csv`).
  - Whenever new data is ingested (CSV/JSON upload or new live chat runs), persist it to SQLite (`data_source = 'uploaded' | 'live_chat'`) and dynamically recompute every KPI, chart, routing breakdown, cost tracker, and monitoring metric—showing historical vs. new deltas.

## Code Quality & Deployability
- Keep `requirements.txt` lean so the app deploys cleanly on Streamlit Community Cloud, Docker, or local Python 3.10+.
- Separate UI (`app.py`, `views/`), orchestration (`core/orchestrator/`), providers (`core/providers/`), data/analytics (`core/analytics/`), and persistence (`core/db/`).
- Always show explicit loading, progress (especially for slow Runway video generation), and graceful error states.
