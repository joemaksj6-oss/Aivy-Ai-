"""Screen 1: Splash Intro + Cinematic Landing Page with 3D AI Core & 6 Provider Pills."""

from __future__ import annotations

import streamlit as st

from ui.components.three_core import render_ai_core, render_splash_animation
from ui.theme import get_aivy_logo_svg


def render_landing(go_to: callable) -> None:
    """Render the splash intro (first visit) and the futuristic 3D hero landing page."""
    lite_mode = st.session_state.get("lite_mode", False)

    if not st.session_state.get("splash_seen", False):
        render_splash_animation(lite_mode=lite_mode)
        c1, c2, c3 = st.columns([1.2, 1, 1.2])
        with c2:
            if st.button("Enter Aivy Workspace →", type="primary", use_container_width=True):
                st.session_state["splash_seen"] = True
                st.rerun()
        return

    # Top bar
    top_l, top_r = st.columns([3, 1])
    with top_l:
        st.markdown(get_aivy_logo_svg(size=42, wordmark_size=28), unsafe_allow_html=True)
    with top_r:
        if st.session_state.get("user"):
            if st.button("Open Chat →", type="primary", use_container_width=True):
                go_to("Chat Workspace")
        else:
            if st.button("Sign In / Sign Up", use_container_width=True):
                go_to("Login / Signup")

    st.markdown("<div style='height:1.1rem'></div>", unsafe_allow_html=True)

    # Hero Split
    left_col, right_col = st.columns([1.15, 1.0], gap="large")
    with left_col:
        st.markdown(
            '<span class="aivy-badge aivy-badge-cyan">Intelligent Multi-Model AI OS</span>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="aivy-hero-title">One Mind.<br/>Many Models.</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="aivy-hero-sub">'
            'One intelligent workspace. Multiple AI models. Infinite possibilities. '
            'Aivy classifies intent, routes across six specialized AI providers in real time, '
            'evaluates output quality, and tracks dynamic cost &amp; performance telemetry.'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)

        cta1, cta2 = st.columns([1, 1])
        with cta1:
            if st.button("Experience Aivy", type="primary", use_container_width=True):
                if st.session_state.get("user"):
                    go_to("Chat Workspace")
                else:
                    go_to("Login / Signup")
        with cta2:
            if st.button("Explore Live Analytics", use_container_width=True):
                if st.session_state.get("user"):
                    go_to("Cost & Usage Dashboard")
                else:
                    go_to("Login / Signup")

    with right_col:
        core_mode = st.selectbox(
            "Preview 3D AI Core State",
            ["IDLE", "LISTENING", "THINKING", "PROCESSING", "COMPLETED"],
            index=0,
            key="hero_core_preview",
        )
        render_ai_core(
            state=core_mode,
            height=305,
            lite_mode=lite_mode,
            subtitle="Interactive WebGL/Canvas Core",
        )

    st.markdown("<div style='height:1.3rem'></div>", unsafe_allow_html=True)

    # Six Provider Nodes (text labels only as floating glassmorphism elements)
    st.markdown(
        "<div style='text-align:center;color:#94A3B8;font-size:0.85rem;letter-spacing:0.12em;"
        "text-transform:uppercase;margin-bottom:0.7rem;'>Orchestrated Provider Mesh</div>",
        unsafe_allow_html=True,
    )
    providers = ["OpenAI", "Claude", "Gemini", "Perplexity", "Runway", "ElevenLabs"]
    p_cols = st.columns(6)
    for idx, pname in enumerate(providers):
        with p_cols[idx]:
            st.markdown(
                f'<div class="aivy-provider-pill" style="width:100%;">{pname}</div>',
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1.6rem'></div>", unsafe_allow_html=True)

    # Architecture highlights
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            """
            <div class="aivy-glass">
              <span class="aivy-badge aivy-badge-blue">LangGraph Pipeline</span>
              <h4 style="margin:0.6rem 0 0.35rem 0;color:#fff;">Intent-Driven Routing</h4>
              <p style="color:#94A3B8;font-size:0.9rem;margin:0;">
                Classifies TEXT, RESEARCH, VIDEO, and AUDIO requests and routes automatically
                across OpenAI, Claude, Gemini, Perplexity, Runway, and ElevenLabs.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
            <div class="aivy-glass">
              <span class="aivy-badge aivy-badge-cyan">LMSYS Arena Baseline</span>
              <h4 style="margin:0.6rem 0 0.35rem 0;color:#fff;">Dynamic New-Data Analytics</h4>
              <p style="color:#94A3B8;font-size:0.9rem;margin:0;">
                Grounded on LMSYS Chatbot Arena historical benchmarks—upload new CSV/JSON logs
                or run live chats to recalculate every KPI and chart instantly.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            """
            <div class="aivy-glass">
              <span class="aivy-badge aivy-badge-purple">Zero-Leak Security</span>
              <h4 style="margin:0.6rem 0 0.35rem 0;color:#fff;">Server Keys &amp; RBAC</h4>
              <p style="color:#94A3B8;font-size:0.9rem;margin:0;">
                API keys never leave server .env/secrets. Role-based authorization separates
                standard workspaces from Admin Monitoring telemetry.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
