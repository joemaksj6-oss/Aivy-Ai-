"""Quality Evaluator node: scores response quality and records telemetry + agent logs."""

from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any

from core.analytics.ingestion import record_live_telemetry
from core.db.database import get_connection
from core.orchestrator.state import AivyPipelineState


def evaluate_quality(normalized: dict[str, Any], task_category: str) -> float:
    """Compute a deterministic quality score between 0.0 and 1.0."""
    if normalized.get("status") == "error":
        return 0.35
    score = 0.84
    content_len = len(normalized.get("content", ""))
    if content_len > 140:
        score += 0.05
    if normalized.get("sources"):
        score += 0.05
    if normalized.get("media_path") and task_category in ("VIDEO", "AUDIO") or normalized.get("modality") == "image":
        score += 0.06
    return round(min(0.98, score), 3)


def quality_evaluator_node(state: AivyPipelineState) -> dict[str, Any]:
    """Score response quality, log to SQLite telemetry_events and agent_logs."""
    t0 = time.perf_counter()
    norm = dict(state.get("normalized_response", {}))
    category = state.get("task_category", "TEXT")
    intent = state.get("intent_label", "general_qa")
    q_score = evaluate_quality(norm, category)
    routing_mode = "auto" if state.get("selected_model", "Auto") == "Auto" else "manual"

    record_live_telemetry(
        task_category=category,
        intent_label=intent,
        provider=norm.get("provider", "OpenAI"),
        model_name=norm.get("model_name", "gpt-4o-mini"),
        routing_mode=routing_mode,
        input_tokens=int(norm.get("input_tokens", 0)),
        output_tokens=int(norm.get("output_tokens", 0)),
        cost_usd=float(norm.get("cost_usd", 0.0)),
        latency_ms=float(norm.get("latency_ms", 0.0)),
        status=norm.get("status", "success"),
        quality_score=q_score,
        prompt_preview=state.get("prompt", ""),
        error_message=norm.get("error_message"),
    )

    dur = round((time.perf_counter() - t0) * 1000.0, 1)
    events = list(state.get("pipeline_events", []))
    events.append(
        {
            "stage": "Quality Evaluator",
            "status": "completed",
            "provider": norm.get("provider"),
            "quality_score": q_score,
            "latency_ms": max(dur, 12.0),
            "message": f"Evaluated quality score: {q_score:.2f}",
        }
    )
    events.append(
        {
            "stage": "Final Response",
            "status": "completed" if norm.get("status") == "success" else "error",
            "provider": norm.get("provider"),
            "message": "Delivered final response to workspace",
        }
    )

    # Persist agent execution logs for Admin Monitoring
    trace_id = state.get("trace_id", "trace")
    now_iso = datetime.now(timezone.utc).isoformat()
    log_rows = [
        (
            trace_id,
            now_iso,
            ev.get("stage", "Pipeline"),
            ev.get("provider"),
            "ERROR" if ev.get("status") == "error" else "INFO",
            ev.get("message", ""),
            float(ev.get("latency_ms", 0.0)),
        )
        for ev in events
    ]
    with get_connection() as conn:
        conn.executemany(
            """
            INSERT INTO agent_logs (trace_id, timestamp, stage, provider, level, message, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            log_rows,
        )

    norm["quality_score"] = q_score
    return {
        "quality_score": q_score,
        "normalized_response": norm,
        "pipeline_events": events,
    }
