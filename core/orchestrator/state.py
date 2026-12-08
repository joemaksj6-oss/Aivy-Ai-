"""LangGraph state schema and pipeline event structures."""

from __future__ import annotations

from typing import Any, Optional, TypedDict


class AivyPipelineState(TypedDict, total=False):
    trace_id: str
    user_id: int
    session_id: str
    prompt: str
    modality_hint: str          # text | voice | file
    attachment_path: Optional[str]
    selected_model: str         # "Auto" or exact provider name
    routing_policy: str         # balanced | lowest_cost | lowest_latency | highest_quality
    task_category: str          # TEXT | RESEARCH | VIDEO | AUDIO
    intent_label: str
    chosen_provider: str
    routing_reason: str
    raw_result: dict[str, Any]
    normalized_response: dict[str, Any]
    quality_score: float
    pipeline_events: list[dict[str, Any]]
