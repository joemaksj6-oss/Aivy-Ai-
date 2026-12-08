"""Live Agent Pipeline 3D/glass node visualizer driven by real LangGraph stage events."""

from __future__ import annotations

from typing import Any

import streamlit as st

PIPELINE_STAGES = [
    "Intent Classifier",
    "Model Router",
    "Provider Execution",
    "Response Processor",
    "Quality Evaluator",
    "Final Response",
]


def render_live_pipeline(
    events: list[dict[str, Any]],
    active_stage: str | None = None,
    chosen_provider: str | None = None,
) -> None:
    """Render the interactive 6-node glass sphere pipeline with glowing status transitions."""
    status_by_stage = {ev.get("stage"): ev.get("status", "completed") for ev in events}
    msg_by_stage = {ev.get("stage"): ev.get("message", "") for ev in events}

    cols = st.columns(len(PIPELINE_STAGES))
    for idx, stage in enumerate(PIPELINE_STAGES):
        label = stage
        if stage == "Provider Execution" and chosen_provider:
            label = chosen_provider

        state = status_by_stage.get(stage, "inactive")
        if active_stage == stage and state == "inactive":
            state = "active"

        if state == "active":
            bg = "radial-gradient(circle at 30% 30%, #FFFFFF, #35C9E0 45%, #2B50F0 100%)"
            border = "#35C9E0"
            glow = "0 0 22px rgba(53, 201, 224, 0.78)"
            badge = "ACTIVE"
            badge_col = "#35C9E0"
        elif state == "completed":
            bg = "radial-gradient(circle at 30% 30%, #D1FAE5, #10B981 55%, #0D9488 100%)"
            border = "#10B981"
            glow = "0 0 18px rgba(16, 185, 129, 0.45)"
            badge = "DONE"
            badge_col = "#10B981"
        elif state == "error":
            bg = "radial-gradient(circle at 30% 30%, #FFE4E6, #F43F5E 65%, #9F1239 100%)"
            border = "#F43F5E"
            glow = "0 0 18px rgba(244, 63, 94, 0.55)"
            badge = "ERROR"
            badge_col = "#F43F5E"
        else:
            bg = "radial-gradient(circle at 30% 30%, rgba(255,255,255,0.16), rgba(30,41,59,0.72))"
            border = "rgba(148, 163, 184, 0.25)"
            glow = "none"
            badge = "WAIT"
            badge_col = "#64748B"

        detail = msg_by_stage.get(stage, "")
        with cols[idx]:
            st.markdown(
                f"""
                <div style="background:rgba(16,25,52,0.58);border:1px solid {border};border-radius:16px;
                            padding:0.75rem 0.45rem;text-align:center;min-height:142px;
                            box-shadow:{glow};backdrop-filter:blur(12px);">
                  <div style="width:42px;height:42px;margin:0 auto 0.55rem auto;border-radius:50%;
                              background:{bg};border:1px solid rgba(255,255,255,0.4);
                              box-shadow:{glow};"></div>
                  <div style="font-size:0.82rem;font-weight:600;color:#FFFFFF;line-height:1.2;">{label}</div>
                  <div style="font-size:0.68rem;font-weight:700;letter-spacing:0.08em;color:{badge_col};margin-top:0.35rem;">{badge}</div>
                  <div style="font-size:0.68rem;color:#94A3B8;margin-top:0.25rem;line-height:1.25;">{detail[:48]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
