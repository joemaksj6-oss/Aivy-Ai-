"""Intelligent Model Router node: selects best provider among the 6 AI services."""

from __future__ import annotations

import time
from typing import Any

from core.config import PROVIDERS
from core.orchestrator.state import AivyPipelineState


def route_model(
    task_category: str,
    intent_label: str,
    selected_model: str = "Auto",
    routing_policy: str = "balanced",
) -> tuple[str, str]:
    """Select (provider_name, routing_reason) per Aivy Routing Flow."""
    if selected_model and selected_model != "Auto" and selected_model in PROVIDERS:
        return selected_model, f"Manual selection override -> {selected_model}"

    if task_category == "RESEARCH":
        return "Perplexity", "RESEARCH category routed to Perplexity for cited web search"
    if task_category == "VIDEO":
        return "Runway", "MEDIA:VIDEO routed to Runway Gen-3"
    if task_category == "AUDIO":
        return "ElevenLabs", "MEDIA:AUDIO routed to ElevenLabs voice synthesis"

    # TEXT branch -> AI Model Router (OpenAI | Claude | Gemini)
    if routing_policy == "lowest_cost":
        return "Gemini", "Lowest-cost TEXT policy -> Gemini Flash"
    if routing_policy == "lowest_latency":
        return "Gemini", "Lowest-latency TEXT policy -> Gemini Flash"
    if routing_policy == "highest_quality":
        if intent_label in ("coding", "reasoning"):
            return "Claude", "Highest-quality coding/reasoning -> Claude"
        return "OpenAI", "Highest-quality general TEXT -> OpenAI"

    # Balanced default
    if intent_label in ("coding", "reasoning"):
        return "Claude", f"Balanced TEXT router ({intent_label}) -> Claude"
    if intent_label == "multimodal":
        return "Gemini", "Balanced multimodal TEXT -> Gemini"
    return "OpenAI", f"Balanced TEXT router ({intent_label}) -> OpenAI"


def model_router_node(state: AivyPipelineState) -> dict[str, Any]:
    """LangGraph node for Model Routing."""
    t0 = time.perf_counter()
    provider, reason = route_model(
        state.get("task_category", "TEXT"),
        state.get("intent_label", "general_qa"),
        state.get("selected_model", "Auto"),
        state.get("routing_policy", "balanced"),
    )
    dur = round((time.perf_counter() - t0) * 1000.0, 1)
    events = list(state.get("pipeline_events", []))
    events.append(
        {
            "stage": "Model Router",
            "status": "completed",
            "provider": provider,
            "task_category": state.get("task_category", "TEXT"),
            "latency_ms": max(dur, 9.0),
            "message": reason,
        }
    )
    return {
        "chosen_provider": provider,
        "routing_reason": reason,
        "pipeline_events": events,
    }
