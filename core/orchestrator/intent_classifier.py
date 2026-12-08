"""Intent Classifier node: classifies prompt & modality into Task Category and intent label."""

from __future__ import annotations

import time
from typing import Any

from core.orchestrator.state import AivyPipelineState


def classify_intent(prompt: str, modality_hint: str = "text", attachment_path: str | None = None) -> tuple[str, str]:
    """Return (task_category, intent_label) according to Aivy routing flow."""
    low = (prompt or "").lower()

    if any(k in low for k in ("video", "animate", "animation", "clip", "movie", "cinematic orbit", "runway")):
        return "VIDEO", "video_gen"
    if any(k in low for k in ("voice", "speak", "audio", "tts", "narrate", "podcast", "speech", "elevenlabs")):
        return "AUDIO", "voice_tts"
    if any(
        k in low
        for k in (
            "research",
            "latest",
            "news",
            "search",
            "citations",
            "sources",
            "benchmark",
            "paper",
            "statistics",
            "2025",
            "2026",
            "compare",
        )
    ):
        return "RESEARCH", "web_research"
    if any(k in low for k in ("generate image", "draw", "illustration", "logo", "poster", "render image", "picture of")):
        return "TEXT", "image_gen"
    if any(
        k in low
        for k in (
            "code",
            "python",
            "sql",
            "debug",
            "refactor",
            "architecture",
            "algorithm",
            "function",
            "api",
            "fastapi",
            "langgraph",
            "reason",
            "analyze",
            "tradeoff",
        )
    ):
        label = "coding" if any(c in low for c in ("code", "python", "sql", "debug", "refactor", "function", "api")) else "reasoning"
        return "TEXT", label
    if attachment_path or modality_hint == "file":
        return "TEXT", "multimodal"
    return "TEXT", "general_qa"


def intent_classifier_node(state: AivyPipelineState) -> dict[str, Any]:
    """LangGraph node for Intent Classification."""
    t0 = time.perf_counter()
    category, intent = classify_intent(
        state.get("prompt", ""),
        state.get("modality_hint", "text"),
        state.get("attachment_path"),
    )
    dur = round((time.perf_counter() - t0) * 1000.0, 1)
    events = list(state.get("pipeline_events", []))
    events.append(
        {
            "stage": "Intent Classifier",
            "status": "completed",
            "task_category": category,
            "intent_label": intent,
            "latency_ms": max(dur, 14.0),
            "message": f"Classified as {category} ({intent})",
        }
    )
    return {
        "task_category": category,
        "intent_label": intent,
        "pipeline_events": events,
    }
