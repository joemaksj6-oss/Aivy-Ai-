---
name: aivy-dynamic-analytics
description: >-
  Seed Aivy's historical baseline from the well-known LMSYS Chatbot Arena dataset and build
  the dynamic ingestion & analytics engine so uploading new CSV/JSON data or running live chats
  immediately updates all dashboard and monitoring metrics. Use when building data seeding,
  ingestion, or analytics charts.
---

# Aivy Dynamic Dataset & Analytics Skill

Use this skill to ensure Aivy's analytics are grounded in a recognized public dataset AND react dynamically when new data arrives.

## Steps
1. **Inspect Schema**: Read [dataset-schema.md](./references/dataset-schema.md) for exact column names, types, and delta formulas.
2. **Prepare Historical Baseline (`data/historical_baseline.csv` + `scripts/fetch_lmsys_dataset.py`)**:
   - Base the historical dataset on **LMSYS Chatbot Arena Conversations** (`lmsys/chatbot_arena_conversations`).
   - Ship a lightweight `data/historical_baseline.csv` (500 rows) pre-mapped to Aivy's 6 providers (`OpenAI`, `Claude`, `Gemini`, `Perplexity`, `Runway`, `ElevenLabs`) and 4 categories (`TEXT`, `RESEARCH`, `VIDEO`, `AUDIO`), tagged `data_source='historical'`.
   - Provide `scripts/fetch_lmsys_dataset.py` so developers can regenerate/refresh the baseline directly from Hugging Face `datasets` when desired.
3. **Seed on First Boot (`core/db/seed.py`)**:
   - Load `data/historical_baseline.csv` into `telemetry_events` if the table has 0 historical rows.
4. **Build New-Data Ingestion (`core/analytics/ingestion.py`)**:
   - Accept uploaded `.csv` or `.json` files in **Cost & Usage Dashboard** or **Settings**.
   - Normalize flexible column aliases (e.g., `model` → `provider`, `tokens` → `total_tokens`, `cost` → `cost_usd`, `latency` → `latency_ms`), validate values, tag `data_source='uploaded'`, and bulk-insert into SQLite/PostgreSQL.
   - Ensure every live chat execution also inserts a `data_source='live_chat'` row.
   - Provide a `"Reset to Historical Baseline"` action that deletes `uploaded` and/or `live_chat` rows cleanly.
5. **Compute Dynamic Metrics & Deltas (`core/analytics/metrics.py`)**:
   - Support scope filter: `All Data (Historical + New)`, `Historical Baseline Only`, `New Data Only`.
   - Compute KPIs (Total Requests, Total Tokens, Total Cost USD, Avg Latency ms, Failure Rate %, Avg Quality Score) **plus** `% / numeric delta vs. Historical Baseline` whenever new data exists.
   - Never cache stale aggregates across ingestion—clear/version cache immediately after upload or chat completion.

## Validation
- Run `pytest tests/test_analytics.py` to confirm:
  1. Initial DB boot loads the historical baseline.
  2. Ingesting `data/sample_new_traffic.csv` changes Total Requests, Cost, Provider Share, Latency, and Baseline Deltas.
  3. Resetting restores exact baseline numbers.
