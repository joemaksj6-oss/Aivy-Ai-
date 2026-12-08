"""Screen 2: Authentication (Login / Signup + Demo Role Access)."""

from __future__ import annotations

import streamlit as st

from core.auth.auth_service import authenticate_user, create_user
from ui.theme import get_aivy_logo_svg


def render_auth(go_to: callable) -> None:
    """Render glassmorphic Login / Signup view with Standard User and Admin RBAC."""
    col_l, col_mid, col_r = st.columns([0.8, 1.5, 0.8])
    with col_mid:
        st.markdown(
            f"<div style='text-align:center;margin-bottom:1.2rem;'>{get_aivy_logo_svg(size=46, wordmark_size=30)}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="aivy-glass" style="text-align:center;margin-bottom:1rem;">
              <h3 style="margin:0;color:#FFFFFF;">Access Aivy Operating System</h3>
              <p style="margin:0.35rem 0 0 0;color:#94A3B8;font-size:0.92rem;">
                Sign in or create an account. Role-based permissions govern Admin Monitoring access.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tab_login, tab_signup = st.tabs(["Sign In", "Create Account"])

        with tab_login:
            with st.form("aivy_login_form"):
                identifier = st.text_input("Email or Username", placeholder="user@aivy.ai")
                password = st.text_input("Password", type="password", placeholder="••••••••")
                submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)
                if submitted:
                    user = authenticate_user(identifier, password)
                    if user:
                        st.session_state["user"] = user
                        st.success(f"Welcome back, {user['username']} ({user['role']}).")
                        go_to("Chat Workspace")
                    else:
                        st.error("Invalid credentials. Try one of the quick demo accounts below.")

            st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)
            st.caption("Quick Demo Access (Pre-seeded RBAC accounts):")
            d1, d2 = st.columns(2)
            with d1:
                if st.button("Demo Standard User", use_container_width=True):
                    u = authenticate_user("user@aivy.ai", "aivyuser123")
                    if u:
                        st.session_state["user"] = u
                        go_to("Chat Workspace")
            with d2:
                if st.button("Demo Admin", use_container_width=True):
                    u = authenticate_user("admin@aivy.ai", "aivyadmin123")
                    if u:
                        st.session_state["user"] = u
                        go_to("Chat Workspace")

        with tab_signup:
            with st.form("aivy_signup_form"):
                new_username = st.text_input("Username", placeholder="jane_doe")
                new_email = st.text_input("Email", placeholder="jane@company.com")
                new_password = st.text_input("Password (min 4 chars)", type="password")
                reg_submit = st.form_submit_button("Create Account", type="primary", use_container_width=True)
                if reg_submit:
                    try:
                        user = create_user(new_username, new_email, new_password, role="user")
                        st.session_state["user"] = user
                        st.success("Account created! Entering workspace...")
                        go_to("Chat Workspace")
                    except ValueError as exc:
                        st.error(str(exc))
