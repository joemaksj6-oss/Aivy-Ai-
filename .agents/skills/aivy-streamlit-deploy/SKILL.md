---
name: aivy-streamlit-deploy
description: >-
  Assemble Aivy's 8 Streamlit views, RBAC authentication (user vs admin), SQLite/PostgreSQL
  persistence, optional FastAPI SSE backend, and lightweight deployment configuration.
  Use when wiring pages, auth, media players, error/loading states, or deployment files.
---

# Aivy Lightweight Streamlit Assembly & Deployment Skill

Use this skill to assemble all 8 screens cleanly in a lightweight, deployable Streamlit application.

## Steps
1. **Configure Environment & Secrets**: Follow [env-and-deploy.md](./references/env-and-deploy.md). Keep all API keys strictly in `.env` or `.streamlit/secrets.toml` (gitignored).
2. **Implement Auth & RBAC (`core/auth/auth_service.py`)**:
   - Hash passwords with PBKDF2-HMAC-SHA256 + per-user salt.
   - Seed two clearly labeled demo accounts for testing: standard `user` (`user@aivy.ai`) and `admin` (`admin@aivy.ai`).
   - Protect **Admin Monitoring** (`ui/views/monitoring.py`) so only `role == "admin"` can view latency/failure/agent logs.
3. **Wire All 8 Screens (`app.py` + `ui/views/`)**:
   - Landing Page (Splash + 3D Hero + 6 provider labels + `"Experience Aivy"` CTA)
   - Login / Signup
   - AI Chat Workspace (Text, Voice audio upload/mic, File upload, `Auto` default model selector, live 3D Core + Pipeline)
   - Results Viewer (Text + Sources, Image viewer, Video player with multi-step progress & retry for slow Runway jobs, Audio player)
   - Chat History (Searchable sessions + pipeline trace replay)
   - Cost & Usage Dashboard (Tokens, API cost, usage limits gauge, Historical + New dynamic charts)
   - Admin Monitoring (Admin-only latency p50/p95, failure rate, API/Error/Agent logs, baseline shift)
   - Settings (Routing policy, Lite 3D / Reduce Motion, Budget Limits, CSV/JSON Data Ingestion & Reset)
4. **Verify Loading, Progress & Error States**:
   - Wrap slow media generation (especially `Runway` video) in an explicit `st.progress` + status banner + retry handler.
5. **Run Verification Suite**:
   - Run `pytest tests/` to verify routing, RBAC, and dynamic analytics tests pass.
   - Launch `streamlit run app.py` and verify every view renders with zero tracebacks.
