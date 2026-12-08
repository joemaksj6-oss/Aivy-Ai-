# Aivy Telemetry Dataset Schema & Delta Logic

## Source Dataset
- **Historical Benchmark**: `lmsys/chatbot_arena_conversations` (LMSYS Chatbot Arena Conversations)
- **Bundled Seed**: `data/historical_baseline.csv` (500 normalized historical events)
- **Sample New Upload**: `data/sample_new_traffic.csv` (50+ realistic new-traffic rows with higher Runway/Perplexity usage & latency spike so analytics visibly shift on upload)

## Canonical `telemetry_events` Schema
| Column | Type | Notes |
| :--- | :--- | :--- |
| `timestamp` | ISO-8601 datetime | Event time |
| `data_source` | enum | `historical` \| `uploaded` \| `live_chat` |
| `task_category` | enum | `TEXT` \| `RESEARCH` \| `VIDEO` \| `AUDIO` |
| `intent_label` | string | `coding`, `reasoning`, `general_qa`, `web_research`, `video_gen`, `voice_tts`, `image_gen` |
| `provider` | enum | `OpenAI` \| `Claude` \| `Gemini` \| `Perplexity` \| `Runway` \| `ElevenLabs` |
| `model_name` | string | Specific model identifier |
| `routing_mode` | enum | `auto` \| `manual` |
| `input_tokens` | int | Prompt tokens (0 for pure media if N/A) |
| `output_tokens` | int | Completion tokens |
| `total_tokens` | int | `input_tokens + output_tokens` |
| `cost_usd` | float | Computed USD cost |
| `latency_ms` | float | End-to-end provider latency in milliseconds |
| `status` | enum | `success` \| `error` |
| `error_message` | string (nullable) | Error reason when `status == 'error'` |
| `quality_score` | float | `0.0` to `1.0` |
| `prompt_preview` | string | Short sanitized prompt excerpt |

## Historical vs. New Delta Calculation
When `new_rows = df[df["data_source"] != "historical"]` is non-empty:
- `combined_avg_cost = df["cost_usd"].mean()` vs `hist_avg_cost = hist_df["cost_usd"].mean()`
- `cost_delta_pct = ((combined_avg_cost - hist_avg_cost) / hist_avg_cost) * 100`
- Same delta pattern for `avg_latency_ms`, `failure_rate_pct`, and `avg_quality_score`, displayed directly on KPI cards (`st.metric(..., delta=...)`) and side-by-side comparison charts.
