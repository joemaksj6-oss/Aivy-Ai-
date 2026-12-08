"""Dynamic dataset ingestion (CSV/JSON uploads + live chat telemetry) and baseline reset."""

from __future__ import annotations

import io
import json
from datetime import datetime, timezone
from typing import Any

import pandas as pd

from core.config import PROVIDERS, estimate_cost
from core.db.database import get_connection

VALID_PROVIDERS = set(PROVIDERS.keys())
VALID_CATEGORIES = {"TEXT", "RESEARCH", "VIDEO", "AUDIO"}


def _normalize_provider(val: Any) -> str:
    s = str(val or "").strip().lower()
    if "claude" in s or "anthropic" in s:
        return "Claude"
    if "gemini" in s or "google" in s:
        return "Gemini"
    if "perplexity" in s or "sonar" in s:
        return "Perplexity"
    if "runway" in s or "gen3" in s:
        return "Runway"
    if "eleven" in s or "voice" in s or "tts" in s:
        return "ElevenLabs"
    return "OpenAI"


def _normalize_category(val: Any, provider: str) -> str:
    s = str(val or "").strip().upper()
    if s in VALID_CATEGORIES:
        return s
    if provider == "Perplexity":
        return "RESEARCH"
    if provider == "Runway":
        return "VIDEO"
    if provider == "ElevenLabs":
        return "AUDIO"
    return "TEXT"


def ingest_dataframe(df: pd.DataFrame, data_source: str = "uploaded") -> dict[str, Any]:
    """Validate, normalize, and persist a DataFrame of new telemetry records into SQLite."""
    if df.empty:
        raise ValueError("Uploaded dataset is empty.")

    # Flexible alias mapping so external CSV/JSON schemas work cleanly
    col_map = {c.lower().strip(): c for c in df.columns}

    def _pick(row: pd.Series, *candidates: str, default: Any = None) -> Any:
        for cand in candidates:
            actual = col_map.get(cand)
            if actual is not None and pd.notna(row[actual]) and str(row[actual]).strip() != "":
                return row[actual]
        return default

    now_iso = datetime.now(timezone.utc).isoformat()
    records = []
    for idx, row in df.iterrows():
        raw_provider = _pick(row, "provider", "model", "model_name", "service", default="OpenAI")
        provider = _normalize_provider(raw_provider)
        category = _normalize_category(_pick(row, "task_category", "category", "task", default=""), provider)
        intent = str(_pick(row, "intent_label", "intent", default=category.lower()))
        model_name = str(_pick(row, "model_name", "model", default=PROVIDERS[provider].default_model))
        routing_mode = str(_pick(row, "routing_mode", default="auto")).lower()
        if routing_mode not in ("auto", "manual"):
            routing_mode = "auto"

        in_tok = int(float(_pick(row, "input_tokens", "prompt_tokens", default=120)))
        out_tok = int(float(_pick(row, "output_tokens", "completion_tokens", default=240)))
        tot_tok = int(float(_pick(row, "total_tokens", "tokens", default=in_tok + out_tok)))
        if tot_tok <= 0 and (in_tok + out_tok) > 0:
            tot_tok = in_tok + out_tok

        raw_cost = _pick(row, "cost_usd", "cost", "api_cost", default=None)
        cost = float(raw_cost) if raw_cost is not None else estimate_cost(provider, in_tok, out_tok)

        latency = float(_pick(row, "latency_ms", "latency", "duration_ms", default=650.0))
        status_raw = str(_pick(row, "status", default="success")).strip().lower()
        status = "error" if status_raw in ("error", "failed", "fail", "false", "0") else "success"
        err_msg = str(_pick(row, "error_message", "error", default="")) or (
            f"{provider} ingestion error" if status == "error" else None
        )
        quality = float(_pick(row, "quality_score", "quality", "score", default=0.88 if status == "success" else 0.45))
        quality = max(0.0, min(1.0, quality))
        ts = str(_pick(row, "timestamp", "created_at", "date", default=now_iso))
        prompt_prev = str(_pick(row, "prompt_preview", "prompt", "query", default="Uploaded telemetry event"))[:160]
        ds_id = str(_pick(row, "source_dataset_id", "id", default=f"upload_{idx}"))

        records.append(
            (
                ts,
                data_source,
                category,
                intent,
                provider,
                model_name,
                routing_mode,
                in_tok,
                out_tok,
                tot_tok,
                round(cost, 6),
                round(latency, 1),
                status,
                err_msg,
                round(quality, 3),
                prompt_prev,
                ds_id,
            )
        )

    with get_connection() as conn:
        conn.executemany(
            """
            INSERT INTO telemetry_events (
                timestamp, data_source, task_category, intent_label, provider, model_name,
                routing_mode, input_tokens, output_tokens, total_tokens, cost_usd, latency_ms,
                status, error_message, quality_score, prompt_preview, source_dataset_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            records,
        )
        conn.execute(
            """
            INSERT INTO agent_logs (trace_id, timestamp, stage, provider, level, message, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                f"ingest-{int(datetime.now().timestamp())}",
                now_iso,
                "Data Ingestion",
                None,
                "INFO",
                f"Ingested {len(records)} {data_source} telemetry records; analytics updated.",
                18.5,
            ),
        )

    return {"inserted": len(records), "data_source": data_source}


def ingest_uploaded_file(filename: str, raw_bytes: bytes) -> dict[str, Any]:
    """Parse an uploaded CSV or JSON file and ingest it into telemetry_events."""
    lower = filename.lower()
    if lower.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(raw_bytes))
    elif lower.endswith(".json"):
        payload = json.loads(raw_bytes.decode("utf-8"))
        if isinstance(payload, dict) and "records" in payload:
            payload = payload["records"]
        if not isinstance(payload, list):
            raise ValueError("JSON file must contain an array of objects or {'records': [...]}.")
        df = pd.DataFrame(payload)
    else:
        raise ValueError("Only .csv and .json files are supported.")
    return ingest_dataframe(df, data_source="uploaded")


def record_live_telemetry(
    task_category: str,
    intent_label: str,
    provider: str,
    model_name: str,
    routing_mode: str,
    input_tokens: int,
    output_tokens: int,
    cost_usd: float,
    latency_ms: float,
    status: str,
    quality_score: float,
    prompt_preview: str,
    error_message: str | None = None,
) -> None:
    """Persist a single live chat execution event so analytics update immediately."""
    now_iso = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO telemetry_events (
                timestamp, data_source, task_category, intent_label, provider, model_name,
                routing_mode, input_tokens, output_tokens, total_tokens, cost_usd, latency_ms,
                status, error_message, quality_score, prompt_preview, source_dataset_id
            ) VALUES (?, 'live_chat', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now_iso,
                task_category,
                intent_label,
                provider,
                model_name,
                routing_mode,
                int(input_tokens),
                int(output_tokens),
                int(input_tokens) + int(output_tokens),
                round(float(cost_usd), 6),
                round(float(latency_ms), 1),
                status,
                error_message,
                round(float(quality_score), 3),
                prompt_preview[:160],
                f"live_{int(datetime.now().timestamp())}",
            ),
        )


def reset_new_data(include_live_chat: bool = False) -> int:
    """Remove uploaded (and optionally live_chat) telemetry to restore historical baseline."""
    with get_connection() as conn:
        if include_live_chat:
            cur = conn.execute("DELETE FROM telemetry_events WHERE data_source != 'historical'")
        else:
            cur = conn.execute("DELETE FROM telemetry_events WHERE data_source = 'uploaded'")
        return cur.rowcount
