"""Screen 7: Admin-Only Monitoring (API Latency, Failure Rate, Agent/Error Logs & Drift)."""

from __future__ import annotations

import streamlit as st

from core.analytics.metrics import (
    compute_kpis_and_deltas,
    load_recent_logs,
    load_telemetry_df,
    provider_breakdown,
)
from core.auth.auth_service import is_admin
from ui.components.charts import chart_failure_rate, chart_latency_by_provider


def render_monitoring() -> None:
    """Render Admin-only operational monitoring, failure rate, and execution logs."""
    user = st.session_state.get("user")
    if not is_admin(user):
        st.error("Access Denied: Admin Monitoring is restricted to users with the `admin` role.")
        st.info("Sign in with the Demo Admin account (`admin@aivy.ai`) to inspect system latency and logs.")
        return

    st.markdown("### Admin Monitoring & Telemetry")
    st.caption("Real-time provider latency, failure rates, historical-vs-new dataset shift, and agent logs.")

    scope = st.radio(
        "Monitoring Scope",
        ["Combined (Historical + New)", "Historical Baseline Only", "New Data Only"],
        horizontal=True,
        key="mon_scope",
    )

    summary = compute_kpis_and_deltas(scope=scope)
    active = summary["active"]
    deltas = summary["deltas"]
    df = load_telemetry_df(scope=scope)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(
        "Avg API Latency",
        f"{active['avg_latency_ms']:.1f} ms",
        delta=f"{deltas['latency_delta_pct']:+.1f}%" if deltas["latency_delta_pct"] is not None else None,
        delta_color="inverse",
    )
    m2.metric("P95 Latency", f"{active['p95_latency_ms']:.1f} ms")
    m3.metric(
        "Failure Rate",
        f"{active['failure_rate_pct']:.2f}%",
        delta=f"{deltas['failure_delta_pp']:+.2f} pp" if deltas["failure_delta_pp"] is not None else None,
        delta_color="inverse",
    )
    m4.metric("Evaluated Quality", f"{active['avg_quality']:.3f}")

    if not df.empty:
        prov_df = provider_breakdown(df)
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(chart_latency_by_provider(prov_df), use_container_width=True)
        with c2:
            st.plotly_chart(chart_failure_rate(prov_df), use_container_width=True)

        # Error telemetry table
        err_df = df[df["status"] == "error"]
        st.markdown(f"**API Error Events ({len(err_df)})**")
        if err_df.empty:
            st.success("Zero failed requests in the selected scope.")
        else:
            st.dataframe(
                err_df[["timestamp", "data_source", "provider", "model_name", "latency_ms", "error_message"]].tail(50),
                use_container_width=True,
                hide_index=True,
            )

    st.markdown("---")
    st.markdown("**Agent Execution Logs**")
    lvl = st.selectbox("Filter Log Level", ["ALL", "INFO", "WARN", "ERROR"], index=0)
    logs_df = load_recent_logs(limit=100, level_filter=lvl)
    if logs_df.empty:
        st.caption("No logs matching filter.")
    else:
        st.dataframe(logs_df, use_container_width=True, hide_index=True)
