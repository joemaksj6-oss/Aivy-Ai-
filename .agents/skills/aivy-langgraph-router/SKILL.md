---
name: aivy-langgraph-router
description: >-
  Implement Aivy's LangGraph agent orchestration pipeline: Intent Classifier, Model Router,
  6 AI provider adapters (OpenAI, Claude, Gemini, Perplexity, Runway, ElevenLabs), Response
  Processor, and Quality Evaluator with live stage events and sandbox fallbacks.
  Use when building or modifying agent orchestration, routing logic, or provider integrations.
---

# Aivy LangGraph Multi-Model Router Skill

Use this skill to implement the exact routing flow and orchestration pipeline for Aivy.

## Steps
1. **Review Routing Rules**: Read [routing-matrix.md](./references/routing-matrix.md) before writing router nodes.
2. **Define Graph State (`core/orchestrator/state.py`)**:
   - Include `prompt`, `modality_hint`, `attachment_path`, `selected_model` (default `"Auto"`), `routing_policy`, `task_category`, `intent_label`, `chosen_provider`, `raw_output`, `normalized_response`, `quality_score`, and `pipeline_events`.
3. **Implement Pipeline Nodes (`core/orchestrator/`)**:
   - `intent_classifier.py`: Classify request into `TEXT`, `RESEARCH`, `VIDEO`, or `AUDIO` plus granular `intent_label`.
   - `model_router.py`: Respect manual selection if `selected_model != "Auto"`; otherwise apply the routing matrix across the 6 providers using the user's `routing_policy` (`balanced`, `lowest_cost`, `lowest_latency`, `highest_quality`).
   - `response_processor.py`: Normalize text, extract citations/sources (`sources_json`), persist generated images/videos/audio under `storage/`, and capture structured error payloads.
   - `quality_evaluator.py`: Compute quality/relevance score (`0.0–1.0`), record `telemetry_events` and `agent_logs` in SQLite/PostgreSQL.
4. **Implement 6 Provider Adapters (`core/providers/`)**:
   - `openai_provider.py`, `claude_provider.py`, `gemini_provider.py`, `perplexity_provider.py`, `runway_provider.py`, `elevenlabs_provider.py`.
   - Read API keys strictly from `os.getenv(...)` / `st.secrets` on the server.
   - If a key is missing, execute a realistic **Sandbox Simulation** (including staged progress callbacks for slow `Runway` video generation and valid playable demo audio/image/video artifacts) and tag `mode="sandbox"`.
5. **Stream Stage Events**:
   - Expose a generator `run_pipeline_stream(...)` yielding stage events after every node so Streamlit updates the 3D AI Core and Live Agent Pipeline in real time (and `backend/main.py` can stream them as SSE).

## Validation
- Run `pytest tests/test_routing.py` and verify:
  - Coding/reasoning prompts route to `Claude` (or `Gemini`/`OpenAI` under `lowest_cost`/`lowest_latency`).
  - Research/citation prompts route to `Perplexity`.
  - Video prompts route to `Runway` and voice/TTS prompts route to `ElevenLabs`.
