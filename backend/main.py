"""Optional decoupled FastAPI Server-Sent Events (SSE) backend wrapping Aivy core."""

from __future__ import annotations

import json
from typing import Any, Optional

try:
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import StreamingResponse
    from pydantic import BaseModel
except ImportError as exc:  # pragma: no cover
    raise RuntimeError("Install fastapi to run the optional decoupled SSE backend.") from exc

from core.analytics.metrics import compute_kpis_and_deltas
from core.db.seed import seed_database
from core.orchestrator.graph import run_pipeline_stream

app = FastAPI(title="Aivy Orchestration API", version="1.0.0")


class ChatRequest(BaseModel):
    prompt: str
    user_id: int = 1
    session_id: str = "api-session"
    selected_model: str = "Auto"
    routing_policy: str = "balanced"


@app.on_event("startup")
def _startup() -> None:
    seed_database()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "aivy-orchestrator"}


@app.get("/api/analytics")
def analytics(scope: str = "Combined (Historical + New)") -> dict[str, Any]:
    return compute_kpis_and_deltas(scope=scope)


@app.post("/api/chat/stream")
def chat_stream(req: ChatRequest) -> StreamingResponse:
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt must not be empty.")

    def event_generator():
        for update in run_pipeline_stream(
            prompt=req.prompt,
            user_id=req.user_id,
            session_id=req.session_id,
            selected_model=req.selected_model,
            routing_policy=req.routing_policy,
        ):
            payload = {
                "node": update["node"],
                "events": update["state"].get("pipeline_events", []),
                "chosen_provider": update["state"].get("chosen_provider"),
                "normalized_response": update["state"].get("normalized_response"),
            }
            yield f"data: {json.dumps(payload)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
