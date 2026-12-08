"""Screen 5: Searchable Chat History & Pipeline Trace Replay."""

from __future__ import annotations

import streamlit as st

from core.db.chat_store import get_session_messages, list_user_sessions
from ui.components.pipeline_viz import render_live_pipeline
from ui.components.results_viewer import render_result_card


def render_history(go_to: callable) -> None:
    """Render searchable past sessions with full results & pipeline trace replay."""
    user = st.session_state["user"]
    st.markdown("### Chat History & Trace Replay")
    st.caption("Browse previous multi-model runs, inspect citations/media, and replay LangGraph routing traces.")

    search = st.text_input("Search conversations by title or prompt keyword", placeholder="e.g. Runway, Python, research...")
    sessions = list_user_sessions(user["id"], search=search)

    if not sessions:
        st.info("No saved chat sessions yet. Start a conversation in the AI Chat Workspace!")
        if st.button("Go to Chat Workspace", type="primary"):
            go_to("Chat Workspace")
        return

    left, right = st.columns([1.0, 2.0], gap="large")
    with left:
        st.markdown("**Sessions**")
        selected_sid = st.session_state.get("history_selected_sid", sessions[0]["id"])
        for sess in sessions:
            label = f"{sess['title'][:38]}  ({sess['updated_at'][:10]})"
            btn_type = "primary" if sess["id"] == selected_sid else "secondary"
            if st.button(label, key=f"hist_{sess['id']}", type=btn_type, use_container_width=True):
                st.session_state["history_selected_sid"] = sess["id"]
                selected_sid = sess["id"]

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        if st.button("Resume Selected Session in Chat →", use_container_width=True):
            st.session_state["active_session_id"] = selected_sid
            go_to("Chat Workspace")

    with right:
        msgs = get_session_messages(selected_sid)
        if not msgs:
            st.caption("This session has no messages yet.")
            return
        for msg in msgs:
            if msg["role"] == "user":
                st.markdown(f'<div class="aivy-msg-user">{msg["content"]}</div>', unsafe_allow_html=True)
            else:
                render_result_card(msg)
                if msg.get("pipeline_trace"):
                    with st.expander("Replay LangGraph Pipeline Trace", expanded=False):
                        render_live_pipeline(msg["pipeline_trace"], chosen_provider=msg.get("provider"))
