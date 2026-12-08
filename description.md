# Aivy — Project Description (`description.md`)

## What Is Aivy?
**Aivy** (*"One Mind. Many Models."*) is an **Intelligent Multi-Model AI Agent Orchestration Platform** wrapped in a futuristic, motion-driven 3D interface. Instead of forcing users to switch tabs between different AI tools for writing, coding, deep research, image generation, video creation, and voice synthesis, Aivy acts as a single unified AI operating system.

When a user submits a prompt (text, voice, or file), Aivy does not blindly forward it to one hardcoded model. Instead, a **LangGraph agent pipeline** inspects the request, classifies the user's intent, evaluates cost/capability/latency trade-offs, routes the task to the optimal AI provider among **six specialized services** (**OpenAI, Claude, Gemini, Perplexity, Runway, ElevenLabs**), normalizes the output, evaluates answer quality, and streams real-time state updates to an interactive **3D AI Core** and **Live Agent Pipeline**.

---

## What Problem Does Aivy Solve?
1. **Model Fragmentation**: Different AI models excel at different tasks (e.g., Claude for reasoning/coding, Perplexity for cited web research, Runway for video, ElevenLabs for voice, OpenAI/Gemini for general multimodal work).
2. **Opaque Cost & Latency**: Teams lack visibility into token spend, provider failure rates, latency spikes, and output quality across providers.
3. **Static Dashboards**: Most AI analytics tools show fixed snapshots rather than comparing a trusted historical benchmark against newly ingested production traffic or live user queries.

---

## How Aivy Works (3 Core Pillars)

### 1. High-Level System Architecture
- **Frontend Layer (Lightweight Streamlit + Embedded 3D Motion UI)**:
  - Styled with Aivy's dark-navy glassmorphism system (`#0A0F1F` background, `#2B50F0` blue, `#35C9E0` cyan, `#795BFF` purple, `Outfit` typography).
  - Features an animated particle splash screen, a 5-state reactive **3D AI Core** (`IDLE`, `LISTENING`, `THINKING`, `PROCESSING`, `COMPLETED`), a **Live Agent Pipeline** visualizer, and 8 cohesive screens.
- **Backend & Orchestration Layer (Python / LangGraph + Optional FastAPI SSE)**:
  - Embedded in-process Python orchestration engine (`core/`) for zero-friction single-command Streamlit deployment, plus an optional decoupled FastAPI Server-Sent Events (SSE) API (`backend/`) for distributed deployments.
  - **LangGraph** manages state transitions, tool calling, retries, and quality evaluation.

### 2. Intelligent Routing Logic
Every user request flows through a deterministic-yet-adaptive LangGraph workflow:
1. **Intent Classifier**: Analyzes the query, modality, and uploaded attachments to determine the **Task Category**:
   - `TEXT` (General Q&A, Reasoning, Coding, Multimodal/Image)
   - `RESEARCH` (Live Web Search, Citations, Current Events)
   - `MEDIA` → `VIDEO` (Text-to-Video, Image-to-Video) or `AUDIO` (Voice Generation, Text-to-Speech)
2. **AI Model Router**:
   - In **`Auto` mode (default)**, `TEXT` tasks are dynamically routed across **OpenAI**, **Claude**, or **Gemini** based on capability, cost, and latency policies (Balanced / Lowest Cost / Lowest Latency / Highest Quality).
   - `RESEARCH` tasks route to **Perplexity**.
   - `MEDIA:VIDEO` routes to **Runway**; `MEDIA:AUDIO` routes to **ElevenLabs**.
   - Users can also manually override the model at any time.
3. **Response Processor**: Collects raw outputs, normalizes formatting, handles provider errors/timeouts, and extracts web sources/citations or media URLs.
4. **Quality Evaluator**: Scores relevance, completeness, and safety, deduplicates citations, and logs model performance metrics.
5. **Final Response**: Renders rich text with citations, images, video players (with staged loading/progress), and audio players.

### 3. Supporting Infrastructure & Dynamic Dataset Analytics
- **Database**: SQLite for lightweight local/Streamlit Cloud deployment; PostgreSQL-ready via SQLAlchemy connection string for production. Stores users, sessions, chat history, pipeline traces, API/error/agent logs, and cost/telemetry events.
- **File Storage**: Organized local/object storage for user uploads, generated images, videos, and audio clips.
- **Security**: API keys stay strictly in server-side `.env` / `st.secrets` (never exposed to the client). Includes authentication and role-based access control (`user` vs. `admin` for Monitoring).
- **Historical Baseline + Dynamic New-Data Analytics**:
  - Aivy seeds its analytics engine from a well-known public multi-model benchmark dataset — **LMSYS Chatbot Arena Conversations (`lmsys/chatbot_arena_conversations`)** — mapped to Aivy's task categories, cost schedules, latency profiles, and quality scores.
  - Whenever a user **uploads a new CSV/JSON dataset** or **runs live prompts in the Chat Workspace**, Aivy ingests those new records into SQLite and **immediately recalculates all dashboard analytics** (token usage, API cost, provider routing share, latency percentiles, failure rates, quality scores, and Historical-vs-New delta indicators).
