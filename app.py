"""Aivy — Intelligent Multi-Model AI Agent Orchestration Platform (Streamlit Entry Point)."""

from __future__ import annotations

import streamlit as st

from core.auth.auth_service import is_admin
from core.db.seed import seed_database
from ui.theme import get_aivy_logo_svg, inject_aivy_theme
from ui.views.auth import render_auth
from ui.views.chat import render_chat_workspace
from ui.views.dashboard import render_dashboard
from ui.views.history import render_history
from ui.views.landing import render_landing
from ui.views.monitoring import render_monitoring
from ui.views.settings import render_settings

st.set_page_config(
    page_title="Aivy — One Mind. Many Models.",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize SQLite schema & LMSYS historical baseline on first startup
seed_database()

# Inject global Outfit + deep-navy glassmorphism theme
inject_aivy_theme(reduce_motion=st.session_state.get("reduce_motion", False))


def go_to(page_name: str) -> None:
    st.session_state["nav_page"] = page_name
    st.rerun()


def main() -> None:
    user = st.session_state.get("user")

    # Build role-aware navigation list
    if user:
        pages = [
            "Landing",
            "Chat Workspace",
            "Chat History",
            "Cost & Usage Dashboard",
        ]
        if is_admin(user):
            pages.append("Admin Monitoring")
        pages.append("Settings")
        default_page = "Chat Workspace"
    else:
        pages = ["Landing", "Login / Signup"]
        default_page = "Landing"

    if st.session_state.get("nav_page") not in pages:
        st.session_state["nav_page"] = default_page

    # Sidebar Navigation
    with st.sidebar:
        st.markdown(get_aivy_logo_svg(size=36, wordmark_size=24), unsafe_allow_html=True)
        st.caption("One Mind. Many Models.")
        st.markdown("---")

        selected = st.radio(
            "Navigation",
            pages,
            index=pages.index(st.session_state["nav_page"]),
            label_visibility="collapsed",
        )
        if selected != st.session_state["nav_page"]:
            st.session_state["nav_page"] = selected
            st.rerun()

        st.markdown("---")
        if user:
            role_badge = "ADMIN" if is_admin(user) else "USER"
            st.markdown(
                f"""
                <div class="aivy-glass" style="padding:0.85rem 1rem;">
                  <div style="font-weight:600;color:#fff;">{user['username']}</div>
                  <div style="font-size:0.78rem;color:#94A3B8;">{user['email']}</div>
                  <div style="margin-top:0.35rem;">
                    <span class="aivy-badge aivy-badge-cyan">{role_badge}</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
            if st.button("Sign Out", use_container_width=True):
                st.session_state.pop("user", None)
                st.session_state.pop("active_session_id", None)
                st.session_state["nav_page"] = "Landing"
                st.rerun()
        else:
            st.caption("Sign in to unlock Chat Workspace, History, and Dynamic Analytics.")

    # Route to selected screen
    page = st.session_state["nav_page"]
    if page == "Landing":
        render_landing(go_to)
    elif page == "Login / Signup":
        render_auth(go_to)
    elif page == "Chat Workspace":
        render_chat_workspace()
    elif page == "Chat History":
        render_history(go_to)
    elif page == "Cost & Usage Dashboard":
        render_dashboard()
    elif page == "Admin Monitoring":
        render_monitoring()
    elif page == "Settings":
        render_settings()


if __name__ == "__main__":
    main()
