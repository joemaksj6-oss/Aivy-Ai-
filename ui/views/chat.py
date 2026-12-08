"""Screen 3 & 4: AI Chat Workspace + Live 3D Core + Live Agent Pipeline + Results Viewer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import streamlit as st

from core.config import PROVIDERS, STORAGE_DIR, ensure_directories, provider_has_live_key
from core.db.chat_store import append_message, create_chat_session, get_session_messages
from core.orchestrator.graph import run_pipeline_stream
from ui.components.pipeline_viz import render_live_pipeline
from ui.components.results_viewer import render_result_card
from ui.components.three_core import render_ai_core

QUICK_PROMPTS = {
    "Coding (Claude)": "Write a clean Python asyncio worker pool with graceful shutdown.",
    "Web Research (Perplexity)": "Research latest benchmarks on multi-model LLM routing and provide citations.",
    "Video Gen (Runway)": "Create a 5-second cinematic video orbit around a glowing blue AI core.",
    "Voice TTS (ElevenLabs)": "Narrate a crisp futuristic voice intro for Aivy.",
    "Image Gen (OpenAI)": "Generate image of a futuristic dark-navy glassmorphism neural interface.",
}


def _save_upload(uploaded_file: Any) -> str:
    ensure_directories()
    out_path = STORAGE_DIR / "uploads" / uploaded_file.name
    out_path.write_bytes(uploaded_file.getvalue())
    return str(out_path)


def render_chat_workspace() -> None:
    """Render the interactive multi-model AI workspace."""
    user = st.session_state["user"]
    lite_mode = st.session_state.get("lite_mode", False)
    routing_policy = st.session_state.get("routing_policy", "balanced")

    if "active_session_id" not in st.session_state:
        st.session_state["active_session_id"] = create_chat_session(user["id"], "New Aivy Session")

    session_id = st.session_state["active_session_id"]

    # Header controls
    h1, h2, h3 = st.columns([2.2, 1.3, 0.9])
    with h1:
        st.markdown("### AI Orchestration Workspace")
        st.caption(f"Routing Policy: `{routing_policy}`  •  Session `{session_id}`")
    with h2:
        model_choice = st.selectbox(
            "Model Selection",
            ["Auto", "OpenAI", "Claude", "Gemini", "Perplexity", "Runway", "ElevenLabs"],
            index=0,
            help="Auto lets LangGraph Intent Classifier & Model Router pick the optimal AI service.",
        )
    with h3:
        st.markdown("<div style='height:1.7rem'></div>", unsafe_allow_html=True)
        if st.button("+ New Session", use_container_width=True):
            st.session_state["active_session_id"] = create_chat_session(user["id"], "New Aivy Session")
            st.session_state["core_state"] = "IDLE"
            st.session_state["last_pipeline_events"] = []
            st.session_state["last_provider"] = None
            st.rerun()

    # Provider key status strip (never exposes actual keys)
    live_count = sum(1 for p in PROVIDERS if provider_has_live_key(p))
    if live_count == 0:
        st.info(
            "Running in **Sandbox Simulation Mode** (no external API keys set in `.env` / `st.secrets`). "
            "All 6 providers, multi-modal players, LangGraph routing, and live analytics work out of the box."
        )
    else:
        st.success(f"{live_count}/6 providers connected with live server-side API keys.")

    # Top interactive 3D AI Core + Live Agent Pipeline
    core_col, pipe_col = st.columns([1.0, 2.1], gap="medium")
    core_placeholder = core_col.empty()
    pipe_placeholder = pipe_col.empty()

    current_core_state = st.session_state.get("core_state", "IDLE")
    last_events = st.session_state.get("last_pipeline_events", [])
    last_provider = st.session_state.get("last_provider")

    with core_placeholder.container():
        render_ai_core(
            state=current_core_state,
            height=225,
            lite_mode=lite_mode,
            subtitle=f"Selected: {last_provider or model_choice}",
        )
    with pipe_placeholder.container():
        st.markdown("**Live Agent Pipeline**")
        render_live_pipeline(last_events, chosen_provider=last_provider)

    st.markdown("---")

    # Quick demo prompt buttons
    q_cols = st.columns(len(QUICK_PROMPTS))
    triggered_quick_prompt = None
    for idx, (label, sample_txt) in enumerate(QUICK_PROMPTS.items()):
        with q_cols[idx]:
            if st.button(label, use_container_width=True, key=f"qp_{idx}"):
                triggered_quick_prompt = sample_txt

    # Attachments & Voice Input drawer
    with st.expander("Voice & File Input (Optional)", expanded=False):
        a1, a2 = st.columns(2)
        with a1:
            uploaded_file = st.file_uploader(
                "Attach context file or image",
                type=["txt", "pdf", "csv", "json", "png", "jpg", "jpeg"],
                key="chat_file_upload",
            )
        with a2:
            voice_audio = None
            audio_input_fn = getattr(st, "audio_input", None)
            if audio_input_fn is not None:
                voice_audio = audio_input_fn("Record Voice Prompt", key="chat_voice_rec")
            else:
                voice_audio = st.file_uploader("Upload Voice Clip (wav/mp3)", type=["wav", "mp3"], key="chat_voice_up")

        if voice_audio is not None:
            st.session_state["core_state"] = "LISTENING"
            st.caption("Voice clip captured — core switched to LISTENING state.")

    # Conversation history for current session
    messages = get_session_messages(session_id)
    for msg in messages:
        if msg["role"] == "user":
            st.markdown(f'<div class="aivy-msg-user">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            render_result_card(msg)

    # Chat Composer
    user_prompt = st.chat_input("Ask Aivy anything (text, code, web research, image, video, or voice)...")
    final_prompt = triggered_quick_prompt or user_prompt

    if final_prompt:
        attachment_path = _save_upload(uploaded_file) if uploaded_file is not None else None
        modality_hint = "voice" if voice_audio is not None else ("file" if attachment_path else "text")
        if voice_audio is not None and not triggered_quick_prompt:
            final_prompt = f"[Voice Input] {final_prompt}"

        append_message(session_id, role="user", content=final_prompt, modality=modality_hint)
        st.markdown(f'<div class="aivy-msg-user">{final_prompt}</div>', unsafe_allow_html=True)

        # Live streaming pipeline execution
        status_box = st.status("Aivy LangGraph Orchestrator executing...", expanded=True)
        progress_bar = st.progress(0, text="Starting pipeline...")

        def _on_media_progress(pct: int, msg_text: str) -> None:
            progress_bar.progress(min(100, max(0, pct)), text=msg_text)
            status_box.write(f"• {msg_text}")

        final_state: dict[str, Any] = {}
        stage_progress = {
            "intent_classifier": 20,
            "model_router": 40,
            "provider_execution": 75,
            "response_processor": 90,
            "quality_evaluator": 100,
        }

        try:
            for update in run_pipeline_stream(
                prompt=final_prompt,
                user_id=user["id"],
                session_id=session_id,
                selected_model=model_choice,
                routing_policy=routing_policy,
                modality_hint=modality_hint,
                attachment_path=attachment_path,
                media_progress_cb=_on_media_progress,
            ):
                node_name = update["node"]
                final_state = update["state"]
                events = final_state.get("pipeline_events", [])
                chosen = final_state.get("chosen_provider")
                pct = stage_progress.get(node_name, 50)
                progress_bar.progress(pct, text=f"Stage: {node_name.replace('_', ' ').title()}")

                if events:
                    status_box.write(f"✓ {events[-1].get('stage')}: {events[-1].get('message')}")

                # Update live Core + Pipeline UI
                core_mode = "THINKING" if node_name in ("intent_classifier", "model_router") else (
                    "PROCESSING" if node_name in ("provider_execution", "response_processor") else "COMPLETED"
                )
                with core_placeholder.container():
                    render_ai_core(
                        state=core_mode,
                        height=225,
                        lite_mode=lite_mode,
                        subtitle=f"Active: {chosen or model_choice}",
                    )
                with pipe_placeholder.container():
                    st.markdown("**Live Agent Pipeline**")
                    render_live_pipeline(events, chosen_provider=chosen)

            status_box.update(label="Orchestration complete", state="complete", expanded=False)
            norm = final_state.get("normalized_response", {})
            events = final_state.get("pipeline_events", [])

            st.session_state["core_state"] = "COMPLETED"
            st.session_state["last_pipeline_events"] = events
            st.session_state["last_provider"] = norm.get("provider")

            append_message(
                session_id=session_id,
                role="assistant",
                content=norm.get("content", ""),
                modality=norm.get("modality", "text"),
                media_path=norm.get("media_path"),
                sources=norm.get("sources", []),
                provider=norm.get("provider"),
                model_name=norm.get("model_name"),
                task_category=final_state.get("task_category"),
                pipeline_trace=events,
                quality_score=norm.get("quality_score"),
                latency_ms=norm.get("latency_ms"),
                tokens_used=int(norm.get("input_tokens", 0)) + int(norm.get("output_tokens", 0)),
                cost_usd=float(norm.get("cost_usd", 0.0)),
            )
            st.rerun()
        except Exception as exc:
            status_box.update(label="Orchestration failed", state="error")
            st.error(f"Pipeline error: {exc}")
