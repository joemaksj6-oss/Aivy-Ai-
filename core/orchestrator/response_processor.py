"""Response Processor node: normalizes output, deduplicates sources, and prepares final payload."""

from __future__ import annotations

import time
from typing import Any

from core.orchestrator.state import AivyPipelineState


def response_processor_node(state: AivyPipelineState) -> dict[str, Any]:
    """Normalize provider output and extract deduplicated citations."""
    t0 = time.perf_counter()
    raw = dict(state.get("raw_result", {}))
    sources = raw.get("sources") or []

    # Deduplicate sources by URL
    seen_urls: set[str] = set()
    clean_sources: list[dict[str, str]] = []
    for src in sources:
        url = str(src.get("url", "")).strip()
        if url and url not in seen_urls:
            seen_urls.add(url)
            clean_sources.append({"title": str(src.get("title", url)), "url": url})

    normalized = {
        "provider": raw.get("provider", state.get("chosen_provider", "OpenAI")),
        "model_name": raw.get("model_name", ""),
        "content": str(raw.get("content", "")).strip(),
        "modality": raw.get("modality", "text"),
        "media_path": raw.get("media_path"),
        "sources": clean_sources,
        "input_tokens": int(raw.get("input_tokens", 0)),
        "output_tokens": int(raw.get("output_tokens", 0)),
        "latency_ms": float(raw.get("latency_ms", 0.0)),
        "cost_usd": float(raw.get("cost_usd", 0.0)),
        "status": raw.get("status", "success"),
        "error_message": raw.get("error_message"),
        "mode": raw.get("mode", "sandbox"),
    }

    dur = round((time.perf_counter() - t0) * 1000.0, 1)
    events = list(state.get("pipeline_events", []))
    events.append(
        {
            "stage": "Response Processor",
            "status": "completed" if normalized["status"] == "success" else "error",
            "provider": normalized["provider"],
            "latency_ms": max(dur, 11.0),
            "message": f"Normalized {normalized['modality']} payload ({len(clean_sources)} citations)",
        }
    )
    return {"normalized_response": normalized, "pipeline_events": events}
