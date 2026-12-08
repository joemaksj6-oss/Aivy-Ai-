# Technical Implementation Plan (`implementation.md`) — Aivy

## 1. Architecture Overview (Lightweight Streamlit + Modular Core)
To honor both the **Aivy System Architecture** diagram and the **lightweight deployable Streamlit** requirement, Aivy uses a clean two-tier modular architecture inside one repository:

1. **Unified Lightweight Mode (Default for Streamlit Cloud / Local)**:
   - `app.py` (Streamlit UI) imports `core/` directly in-process.
   - Zero extra ports or sidecar processes required—just `streamlit run app.py`.
2. **Decoupled API Mode (Optional Production Scaling)**:
   - `backend/main.py` exposes FastAPI endpoints (`/api/chat/stream` via SSE, `/api/analytics`, `/api/ingest`, `/api/monitoring`) wrapping the exact same `core/` package.

---

## 2. Tech Stack
- **Frontend**: Streamlit + custom CSS (`Outfit` font, `#0A0F1F` navy glassmorphism, `#2B50F0` blue, `#35C9E0` cyan, `#795BFF` purple) + lightweight Three.js / Canvas HTML widgets (`st.components.v1.html`) for the Splash, 3D AI Core, and Live Agent Pipeline + Plotly (`plotly.express` / `plotly.graph_objects`) for smooth dark-themed interactive charts.
- **Orchestration**: `langgraph` (`StateGraph`) implementing the 5-stage pipeline (`intent_classifier` → `model_router` → `execute_provider` → `response_processor` → `quality_evaluator`).
- **Backend (Optional SSE)**: `fastapi`, `uvicorn`, `sse-starlette`.
- **Database**: `sqlalchemy` supporting **SQLite** (`sqlite:///data/aivy.db`) by default and **PostgreSQL** (`DATABASE_URL=postgresql+psycopg2://...`) in production.
- **Data & Analytics**: `pandas` + `datasets` (optional script to pull fresh rows from Hugging Face `lmsys/chatbot_arena_conversations`) + bundled `data/historical_baseline.csv`.

---

## 3. Database Schema (`core/db/models.py`)
1. **`users`**: `id`, `username`, `email`, `password_hash`, `role` (`'user'` | `'admin'`), `monthly_token_limit`, `monthly_cost_limit_usd`, `created_at`
2. **`sessions`**: `id`, `user_id`, `title`, `created_at`, `updated_at`
3. **`messages`**: `id`, `session_id`, `role` (`'user'` | `'assistant'`), `content`, `modality` (`'text'` | `'image'` | `'video'` | `'audio'`), `media_path`, `sources_json`, `provider`, `task_category`, `pipeline_trace_json`, `quality_score`, `latency_ms`, `tokens_used`, `cost_usd`, `created_at`
4. **`telemetry_events`** *(Drives Dynamic Analytics & Monitoring)*:
   - `id`, `timestamp`, `data_source` (`'historical'` | `'uploaded'` | `'live_chat'`)
   - `task_category` (`'TEXT'` | `'RESEARCH'` | `'VIDEO'` | `'AUDIO'`)
   - `intent_label` (`'coding'`, `'reasoning'`, `'general_qa'`, `'web_research'`, `'video_gen'`, `'voice_tts'`, `'image_gen'`)
   - `provider` (`'OpenAI'` | `'Claude'` | `'Gemini'` | `'Perplexity'` | `'Runway'` | `'ElevenLabs'`)
   - `model_name`, `routing_mode` (`'auto'` | `'manual'`)
   - `input_tokens`, `output_tokens`, `total_tokens`, `cost_usd`, `latency_ms`
   - `status` (`'success'` | `'error'`), `error_message`
   - `quality_score` (`0.0`–`1.0`), `prompt_preview`, `source_dataset_id`
5. **`agent_logs`**: `id`, `trace_id`, `timestamp`, `stage`, `provider`, `level` (`'INFO'` | `'WARN'` | `'ERROR'`), `message`, `duration_ms`

---

## 4. LangGraph Routing State Machine (`core/orchestrator/graph.py`)
```python
class AivyState(TypedDict):
    user_id: int
    session_id: str
    prompt: str
    modality_hint: str          # text | voice | file
    attachment_path: str | None
    selected_model: str         # "Auto" or provider name
    routing_policy: str         # balanced | lowest_cost | lowest_latency | highest_quality
    task_category: str          # TEXT | RESEARCH | VIDEO | AUDIO
    intent_label: str
    chosen_provider: str        # OpenAI | Claude | Gemini | Perplexity | Runway | ElevenLabs
    raw_output: dict
    normalized_response: dict
    quality_score: float
    pipeline_events: list[dict]
```
### Routing Decision Rules:
1. **`intent_classifier`**: Detects keywords, attachment MIME type, and voice/media intent → outputs `task_category` (`TEXT`, `RESEARCH`, `VIDEO`, `AUDIO`) and `intent_label`.
2. **`model_router`**:
   - If `selected_model != "Auto"`, pins `chosen_provider = selected_model`.
   - Else:
     - `RESEARCH` → `Perplexity`
     - `VIDEO` → `Runway`
     - `AUDIO` → `ElevenLabs`
     - `TEXT` → chooses among `OpenAI`, `Claude`, `Gemini`:
       - `coding` / `reasoning` + `balanced`/`highest_quality` → `Claude`
       - `image_gen` / `multimodal` → `Gemini` or `OpenAI`
       - `lowest_cost` / `lowest_latency` → `Gemini` (Flash tier) or `OpenAI` (mini tier)
3. **`execute_provider`**: Calls the provider adapter (`core/providers/`). Uses real API key from `os.getenv(...)` when present; otherwise runs realistic deterministic/mock adapter with simulated latency & media assets so demo/testing works cleanly.
4. **`response_processor`**: Normalizes text, extracts citation links (`sources`), stores generated media files under `storage/`, and formats errors.
5. **`quality_evaluator`**: Computes heuristic/LLM-graded quality score (`0.0–1.0`), checks completeness, and writes both `telemetry_events` and `agent_logs` to SQLite/PostgreSQL.

---

## 5. Dataset Seeding & Dynamic Analytics Pipeline (`core/analytics/`)
### Historical Baseline (`lmsys/chatbot_arena_conversations`)
- `data/historical_baseline.csv` holds ~500 curated, normalized rows derived from the well-known **LMSYS Chatbot Arena Conversations** dataset (`question_id`, `model_a`/`model_b`, `winner`, `turn`, `language`), mapped into Aivy's schema (`TEXT` / `RESEARCH` / `VIDEO` / `AUDIO` + all 6 providers + token/cost/latency/quality fields) with `data_source = 'historical'`.
- `scripts/fetch_lmsys_dataset.py` allows refreshing/re-generating the baseline directly from Hugging Face `lmsys/chatbot_arena_conversations`.
- On first startup, `seed_database()` loads `historical_baseline.csv` into `telemetry_events` if empty.

### Dynamic Recalculation on New Data
1. **CSV / JSON Upload**: User uploads a file in **Cost & Usage Dashboard** or **Settings → Data Ingestion**. `IngestionService` validates columns (supporting flexible mapping like `model` → `provider`, `tokens` → `total_tokens`, `cost` → `cost_usd`), tags rows with `data_source = 'uploaded'`, and inserts them into `telemetry_events`.
2. **Live Chat Execution**: Every chat prompt executed in **AI Chat Workspace** inserts a row with `data_source = 'live_chat'`.
3. **Instant Recompute**: `AnalyticsService` computes:
   - Overall KPIs + **Delta vs. Historical Baseline** (`+12.4% avg latency`, `-8.1% cost/req`, etc.)
   - Provider market share, token spend, budget utilization gauge
   - Failure rate & p95 latency trends (for Admin Monitoring)
   - View filter toggle: `Combined (Historical + New)` | `Historical Baseline Only` | `New Data Only`

---

## 6. Phased Build Plan
- **Phase 1 — Design System, Logo, Splash & 3D AI Core**: Implement `ui/theme.py` (`Outfit` font, `#0A0F1F` glassmorphism CSS, SVG Aivy logo) and `ui/components/three_core.py` (WebGL/Canvas 5-state AI Core + Splash + Lite Mode/Reduce Motion fallback).
- **Phase 2 — Database, Auth & Dataset Seeding**: Build `core/db/`, PBKDF2 auth with `user`/`admin` roles, and seed `data/historical_baseline.csv` from LMSYS Chatbot Arena.
- **Phase 3 — LangGraph Pipeline & 6 Provider Adapters**: Implement `IntentClassifier`, `ModelRouter`, 6 provider adapters (live env-key + sandbox mock fallback), `ResponseProcessor`, `QualityEvaluator`, and `Live Agent Pipeline` 3D visualizer.
- **Phase 4 — Screens 1–5 (Landing, Login, Chat, Results Viewer, History)**: Wire interactive chat, file/voice upload, Runway video progress bar, ElevenLabs audio player, and session history replay.
- **Phase 5 — Screens 6–8 (Dynamic Cost & Usage, Admin Monitoring, Settings) & Deployment**: Build dynamic Plotly dashboards, CSV/JSON new-data uploader, RBAC-protected Admin Monitoring, optional `backend/main.py` FastAPI SSE service, and `Dockerfile` / Streamlit Cloud config.
