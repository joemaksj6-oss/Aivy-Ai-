"""Compiled LangGraph StateGraph and streaming orchestrator runner."""

from __future__ import annotations

import uuid
from dataclasses import asdict
from typing import Any, Callable, Iterator, Optional

from langgraph.graph import END, START, StateGraph

from core.orchestrator.intent_classifier import intent_classifier_node
from core.orchestrator.model_router import model_router_node
from core.orchestrator.quality_evaluator import quality_evaluator_node
from core.orchestrator.response_processor import response_processor_node
from core.orchestrator.state import AivyPipelineState
from core.providers import PROVIDER_REGISTRY


def _execute_provider_node(state: AivyPipelineState) -> dict[str, Any]:
    provider_name = state.get("chosen_provider", "OpenAI")
    adapter = PROVIDER_REGISTRY.get(provider_name, PROVIDER_REGISTRY["OpenAI"])
    result = adapter.execute(
        prompt=state.get("prompt", ""),
        intent_label=state.get("intent_label", "general_qa"),
        attachment_path=state.get("attachment_path"),
    )
    events = list(state.get("pipeline_events", []))
    events.append(
        {
            "stage": "Provider Execution",
            "status": "completed" if result.status == "success" else "error",
            "provider": result.provider,
            "latency_ms": result.latency_ms,
            "tokens": result.input_tokens + result.output_tokens,
            "cost_usd": result.cost_usd,
            "message": f"{result.provider} ({result.model_name}) finished in {result.latency_ms:.0f} ms [{result.mode}]",
        }
    )
    return {"raw_result": asdict(result), "pipeline_events": events}


def build_aivy_graph():
    """Compile the LangGraph orchestration state machine."""
    builder = StateGraph(AivyPipelineState)
    builder.add_node("intent_classifier", intent_classifier_node)
    builder.add_node("model_router", model_router_node)
    builder.add_node("provider_execution", _execute_provider_node)
    builder.add_node("response_processor", response_processor_node)
    builder.add_node("quality_evaluator", quality_evaluator_node)

    builder.add_edge(START, "intent_classifier")
    builder.add_edge("intent_classifier", "model_router")
    builder.add_edge("model_router", "provider_execution")
    builder.add_edge("provider_execution", "response_processor")
    builder.add_edge("response_processor", "quality_evaluator")
    builder.add_edge("quality_evaluator", END)
    return builder.compile()


AIVY_GRAPH = build_aivy_graph()


def run_pipeline_stream(
    prompt: str,
    user_id: int,
    session_id: str,
    selected_model: str = "Auto",
    routing_policy: str = "balanced",
    modality_hint: str = "text",
    attachment_path: Optional[str] = None,
    media_progress_cb: Optional[Callable[[int, str], None]] = None,
) -> Iterator[dict[str, Any]]:
    """Run the LangGraph pipeline step-by-step, yielding live stage updates for the 3D UI / SSE."""
    initial_state: AivyPipelineState = {
        "trace_id": str(uuid.uuid4())[:8],
        "user_id": user_id,
        "session_id": session_id,
        "prompt": prompt,
        "modality_hint": modality_hint,
        "attachment_path": attachment_path,
        "selected_model": selected_model,
        "routing_policy": routing_policy,
        "pipeline_events": [],
    }

    # If a progress callback is supplied (e.g. slow Runway video), stream step updates explicitly
    if media_progress_cb is not None:
        s1 = {**initial_state, **intent_classifier_node(initial_state)}
        yield {"node": "intent_classifier", "state": s1}

        s2 = {**s1, **model_router_node(s1)}
        yield {"node": "model_router", "state": s2}

        provider_name = s2["chosen_provider"]
        adapter = PROVIDER_REGISTRY.get(provider_name, PROVIDER_REGISTRY["OpenAI"])
        res = adapter.execute(
            prompt=prompt,
            intent_label=s2["intent_label"],
            attachment_path=attachment_path,
            progress_cb=media_progress_cb,
        )
        ev = list(s2.get("pipeline_events", []))
        ev.append(
            {
                "stage": "Provider Execution",
                "status": "completed" if res.status == "success" else "error",
                "provider": res.provider,
                "latency_ms": res.latency_ms,
                "tokens": res.input_tokens + res.output_tokens,
                "cost_usd": res.cost_usd,
                "message": f"{res.provider} ({res.model_name}) finished in {res.latency_ms:.0f} ms [{res.mode}]",
            }
        )
        s3 = {**s2, "raw_result": asdict(res), "pipeline_events": ev}
        yield {"node": "provider_execution", "state": s3}

        s4 = {**s3, **response_processor_node(s3)}
        yield {"node": "response_processor", "state": s4}

        s5 = {**s4, **quality_evaluator_node(s4)}
        yield {"node": "quality_evaluator", "state": s5}
        return

    # Standard compiled LangGraph stream
    merged: dict[str, Any] = dict(initial_state)
    for chunk in AIVY_GRAPH.stream(initial_state):
        for node_name, delta in chunk.items():
            merged.update(delta)
            yield {"node": node_name, "state": dict(merged)}
