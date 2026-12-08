"""Screen 8: Settings (Routing Policy, 3D Lite Mode, Budget Limits, Data Ingestion & Provider Status)."""

from __future__ import annotations

import streamlit as st

from core.analytics.ingestion import ingest_uploaded_file, reset_new_data
from core.auth.auth_service import get_user_by_id, update_user_limits
from core.config import PROVIDERS, SAMPLE_NEW_CSV_PATH, provider_has_live_key


def render_settings() -> None:
    """Render user preferences, 3D performance controls, data ingestion, and key readiness."""
    user = st.session_state["user"]
    st.markdown("### Platform Settings")

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("#### Orchestration & Performance")
        policy = st.selectbox(
            "Default Auto-Routing Policy",
            ["balanced", "lowest_cost", "lowest_latency", "highest_quality"],
            index=["balanced", "lowest_cost", "lowest_latency", "highest_quality"].index(
                st.session_state.get("routing_policy", "balanced")
            ),
        )
        lite_mode = st.toggle(
            "Lite 3D Mode (Lower particle count / Low-end device optimization)",
            value=st.session_state.get("lite_mode", False),
        )
        reduce_motion = st.toggle(
            "Reduce Motion (Accessibility override)",
            value=st.session_state.get("reduce_motion", False),
        )

        if st.button("Save Visual & Routing Preferences", type="primary"):
            st.session_state["routing_policy"] = policy
            st.session_state["lite_mode"] = lite_mode
            st.session_state["reduce_motion"] = reduce_motion
            st.success("Preferences updated.")
            st.rerun()

        if st.button("Replay Cinematic Splash Screen"):
            st.session_state["splash_seen"] = False
            st.session_state["nav_page"] = "Landing"
            st.rerun()

    with col2:
        st.markdown("#### Monthly Usage Limits")
        tok_limit = st.number_input(
            "Monthly Token Limit",
            min_value=10_000,
            max_value=50_000_000,
            step=50_000,
            value=int(user.get("monthly_token_limit", 500_000)),
        )
        cost_limit = st.number_input(
            "Monthly Cost Limit (USD)",
            min_value=1.0,
            max_value=10_000.0,
            step=5.0,
            value=float(user.get("monthly_cost_limit_usd", 25.0)),
        )
        if st.button("Update Quota Limits"):
            update_user_limits(user["id"], int(tok_limit), float(cost_limit))
            st.session_state["user"] = get_user_by_id(user["id"])
            st.success("Quota limits saved to database.")

    st.markdown("---")
    st.markdown("#### Dataset Ingestion & Reset (Historical LMSYS + New Data)")
    d1, d2 = st.columns([2, 1])
    with d1:
        up = st.file_uploader("Upload New Telemetry CSV or JSON", type=["csv", "json"], key="settings_upload")
        if up is not None and st.button("Ingest Dataset", type="primary", key="settings_ingest_btn"):
            try:
                res = ingest_uploaded_file(up.name, up.getvalue())
                st.success(f"Ingested {res['inserted']} rows! All Dashboard & Monitoring charts updated.")
            except Exception as exc:
                st.error(f"Upload failed: {exc}")
        if SAMPLE_NEW_CSV_PATH.exists():
            st.download_button(
                "Download Sample New-Traffic CSV Template",
                data=SAMPLE_NEW_CSV_PATH.read_bytes(),
                file_name="sample_new_traffic.csv",
                mime="text/csv",
            )
    with d2:
        st.markdown("**Reset Analytics State**")
        include_live = st.checkbox("Also clear live chat telemetry", value=False)
        if st.button("Reset to Historical Baseline", use_container_width=True):
            removed = reset_new_data(include_live_chat=include_live)
            st.warning(f"Cleared {removed} non-historical rows.")

    st.markdown("---")
    st.markdown("#### Server-Side Provider Key Status (`.env` / `st.secrets` only)")
    p_cols = st.columns(3)
    for idx, (pname, spec) in enumerate(PROVIDERS.items()):
        live = provider_has_live_key(pname)
        badge = "Live API Configured" if live else "Sandbox Fallback Active"
        col = p_cols[idx % 3]
        with col:
            st.markdown(
                f"""
                <div class="aivy-glass" style="margin-bottom:0.75rem;padding:0.9rem 1rem;">
                  <div style="font-weight:600;color:#fff;">{pname}</div>
                  <div style="font-size:0.8rem;color:#94A3B8;">{spec.specialty}</div>
                  <div style="margin-top:0.4rem;font-size:0.78rem;color:{'#10B981' if live else '#35C9E0'};">{badge}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
