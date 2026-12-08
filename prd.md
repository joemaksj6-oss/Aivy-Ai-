# Product Requirements Document (`prd.md`) — Aivy

## 1. Product Vision & Summary
**Product Name**: Aivy  
**Product Type**: Intelligent Multi-Model AI Agent Orchestration Platform  
**Deployment Target**: Lightweight, fast-loading **Streamlit** web application (deployable on Streamlit Community Cloud, Docker, or local Python) backed by modular Python/LangGraph orchestration and SQLite/PostgreSQL persistence.

Aivy delivers a futuristic AI operating system feel—combining **Outfit** typography, deep-navy glassmorphism, a 5-state **3D AI Core**, and a **Live Agent Pipeline**—while staying lightweight enough to run smoothly across desktop, tablet, and mobile devices.

---

## 2. Target Users & Roles
1. **Standard User (`user`)**:
   - Uses the AI Chat Workspace (`Auto` or manual model selection), uploads files/voice, views rich multi-modal results (text + sources, image, video, audio), browses Chat History, tracks personal Cost & Usage limits, ingests new datasets, and tunes UI/routing preferences in Settings.
2. **Platform Administrator (`admin`)**:
   - Has all Standard User capabilities plus exclusive access to **Admin Monitoring** (provider latency p50/p95, failure rate alerts, API/Error/Agent logs, and Historical-vs-New data drift inspection).

---

## 3. Visual Identity & Motion Requirements
### 3.1 Brand Tokens
- **Logo**: White futuristic rounded chat bubble containing 4 vertical rounded voice-waveform bars, paired with lowercase `aivy` wordmark.
- **Colors**:
  - Primary Blue: `#2B50F0`
  - Deep Navy Background: `#0A0F1F`
  - Neon Cyan: `#35C9E0`
  - Pure White: `#FFFFFF`
  - Secondary Purple: `#795BFF`
- **Typography**: `Outfit` (Google Fonts), clean geometric hierarchy, subtle animated headline reveals.
- **Surface Style**: Glassmorphism panels, 1px neon-tinted translucent borders, subtle 3D perspective grid, ambient soft particles.

### 3.2 Lightweight 3D & Motion Experience (Streamlit-Adapted)
- **Splash Screen**: Particles converge into the Aivy logo with expanding `#2B50F0` / `#35C9E0` energy rings, then smoothly transition to the Landing Hero (with an instant "Skip" option and session memory so it does not block repeat navigation).
- **Interactive 3D AI Core** (Three.js / WebGL via compact `st.components.v1.html` + CSS fallback):
  - `IDLE`: Slow breathing sphere + drifting particles.
  - `LISTENING`: Reactive voice-waveform rings.
  - `THINKING`: Accelerated multi-ring rotation + flowing particles.
  - `PROCESSING`: Light pulses orbiting along ring paths.
  - `COMPLETED`: Soft cyan burst returning smoothly to `IDLE`.
- **Live Agent Pipeline**: Interactive 3D/glass node graph (`Intent Classifier` → `Model Router` → `Selected AI Provider` → `Response Processor` → `Quality Evaluator` → `Final Response`) where inactive nodes stay subtle, active nodes glow `#2B50F0`/`#35C9E0`, completed nodes turn green/cyan, and light particles travel along active edges driven by backend/orchestrator events.
- **Performance & Accessibility**:
  - Target 60 FPS on modern browsers; automatically scale particle count down on mobile/low-end hardware.
  - Provide a **Lite Mode (Reduced 3D)** toggle in Settings and respect `prefers-reduced-motion: reduce`.

---

## 4. Functional Requirements — 8 Core Screens
1. **Landing Page with 3D Hero**:
   - Headline: *"One Mind. Many Models."*
   - Subtitle: *"One intelligent workspace. Multiple AI models. Infinite possibilities."*
   - Floating 3D AI Core + 6 glassmorphism provider pills (`OpenAI`, `Claude`, `Gemini`, `Perplexity`, `Runway`, `ElevenLabs` — text labels only) + *"Experience Aivy"* CTA.
2. **Login / Signup**:
   - Secure username/email + password login & registration (hashed passwords via PBKDF2/bcrypt), plus quick demo role switchers (if enabled in dev) clearly labeled `User` and `Admin`.
3. **AI Chat Workspace**:
   - Text composer, voice audio input/upload, file upload (`.txt`, `.pdf`, `.csv`, `.png`, `.jpg`), and model dropdown (**`Auto` by default**, or manual override to any of the 6 providers).
   - Live pipeline execution trace updating the 3D AI Core & Pipeline nodes step by step.
   - Works out-of-the-box in **Sandbox/Simulated Mode** when provider API keys are absent, and switches seamlessly to live API calls when keys are set in `.env` / `st.secrets`.
4. **Results Viewer**:
   - Structured output display supporting:
     - Formatted text with clickable source/citation cards (Perplexity / Research)
     - Image gallery preview & download (OpenAI / Gemini)
     - Video player with explicit progress bar, polling status, and error/retry UI for slow generation (Runway)
     - Audio player for synthesized speech (ElevenLabs)
   - Displays Quality Evaluator score, latency, token count, and estimated cost per response.
5. **Chat History**:
   - Persistent SQLite/PostgreSQL conversation list, filterable by provider, task category (`TEXT`, `RESEARCH`, `VIDEO`, `AUDIO`), or keyword search, with full pipeline trace replay.
6. **Cost & Usage Dashboard (Dynamic Historical + New Data)**:
   - Built on historical baseline data (`lmsys/chatbot_arena_conversations` derived baseline) + any newly uploaded CSV/JSON datasets + live chat runs.
   - Displays KPIs (Total Requests, Total Tokens, Total API Cost, Avg Quality Score, Usage Limit Progress Bar) with **delta vs. historical baseline**.
   - Interactive charts (Cost by Provider, Token Trend Over Time, Intent & Routing Breakdown, Quality vs. Latency scatter) that **immediately recalculate** when new data is ingested or filtered (`All Data` / `Historical Only` / `New Data Only`).
7. **Admin Monitoring (Admin Only)**:
   - Enforced RBAC gate (hidden/blocked for standard `user` accounts).
   - Displays provider API Latency (avg, p95), Failure Rate %, Error Logs, Agent Execution Logs, and **Dataset Drift / Shift Comparison** (Historical Baseline vs. New Data performance).
8. **Settings**:
   - Routing policy (`Balanced`, `Lowest Cost`, `Lowest Latency`, `Highest Quality`).
   - Monthly budget / token usage limit alerts.
   - Visual preferences (Lite 3D Mode, Reduce Motion, Show/Replay Splash).
   - **Data Ingestion & Reset**: Upload new CSV/JSON interaction logs to update analytics, download sample upload template, or reset newly uploaded data back to the historical baseline.

---

## 5. Dataset & Dynamic Analytics Requirements
- **Historical Benchmark Dataset**: Derived from the well-known public **LMSYS Chatbot Arena Conversations (`lmsys/chatbot_arena_conversations`)** dataset, enriched with Aivy routing metadata (6 providers, task category, token counts, cost, latency, failure flag, quality score, timestamp, `data_source='historical'`).
- **Live & Uploaded New Data**:
  - Users can upload CSV/JSON files matching the documented schema (or minimal prompt/model/latency/tokens/cost/status columns with smart column mapping).
  - Every live Aivy chat execution also appends a telemetry row (`data_source='live_chat'`).
  - Analytics queries must dynamically aggregate across the active filter so uploading new data visibly changes KPIs, charts, cost gauges, and monitoring alerts.

---

## 6. Non-Functional Requirements
- **Security**: All provider API keys stored exclusively in `.env` or server `st.secrets`. Zero secrets in client HTML/JS. Parameterized SQL queries.
- **Reliability**: Explicit loading spinners, multi-stage progress bars for slow video/media tasks, and actionable error messages with graceful fallback.
- **Deployability**: Single-command run (`streamlit run app.py`) with minimal dependencies (`streamlit`, `langgraph`, `pandas`, `plotly`, `sqlalchemy`, `pydantic`, `python-dotenv`, `httpx`).
