"""Screen 6: Dynamic Cost & Usage Dashboard (LMSYS Historical Baseline + Live/Uploaded New Data)."""

from __future__ import annotations

import streamlit as st

from core.analytics.ingestion import ingest_uploaded_file, reset_new_data
from core.analytics.metrics import compute_kpis_and_deltas, load_telemetry_df, provider_breakdown
from core.config import SAMPLE_NEW_CSV_PATH
from ui.components.charts import (
    chart_cost_by_provider,
    chart_requests_by_category,
    chart_tokens_over_time,
)


def render_dashboard() -> None:
    """Render dynamic cost, token usage, budget gauge, and historical-vs-new dataset controls."""
    user = st.session_state["user"]
    st.markdown("### Cost & Usage Dashboard")
    st.caption(
        "Built on the **LMSYS Chatbot Arena (`lmsys/chatbot_arena_conversations`)** historical baseline. "
        "Upload new CSV/JSON traffic or run live chats to see all analytics recalculate immediately."
    )

    # Interactive Data Ingestion bar right inside the dashboard
    with st.expander("Feed New Data to Recalculate Analytics (CSV / JSON)", expanded=False):
        up_col, btn_col1, btn_col2 = st.columns([2.2, 1.1, 1.0])
        with up_col:
            up_file = st.file_uploader(
                "Upload new telemetry CSV or JSON",
                type=["csv", "json"],
                key="dash_ingest_upload",
            )
            if up_file is not None and st.button("Ingest Uploaded File", type="primary"):
                try:
                    res = ingest_uploaded_file(up_file.name, up_file.getvalue())
                    st.success(f"Ingested {res['inserted']} new records! Analytics updated.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Ingestion failed: {exc}")
        with btn_col1:
            st.markdown("<div style='height:1.65rem'></div>", unsafe_allow_html=True)
            if st.button("Load Sample New Traffic (60 rows)", use_container_width=True):
                if SAMPLE_NEW_CSV_PATH.exists():
                    res = ingest_uploaded_file(SAMPLE_NEW_CSV_PATH.name, SAMPLE_NEW_CSV_PATH.read_bytes())
                    st.success(f"Loaded {res['inserted']} sample new-traffic records!")
                    st.rerun()
        with btn_col2:
            st.markdown("<div style='height:1.65rem'></div>", unsafe_allow_html=True)
            if st.button("Reset Uploaded Data", use_container_width=True):
                removed = reset_new_data(include_live_chat=False)
                st.info(f"Removed {removed} uploaded rows; restored historical baseline.")
                st.rerun()

    # Scope selector
    scope = st.radio(
        "Analytics Scope",
        ["Combined (Historical + New)", "Historical Baseline Only", "New Data Only"],
        horizontal=True,
    )

    summary = compute_kpis_and_deltas(scope=scope)
    active = summary["active"]
    deltas = summary["deltas"]
    df = load_telemetry_df(scope=scope)

    if summary["has_new_data"]:
        st.info(
            f"Active New Data Detected: **{deltas['uploaded_count']}** uploaded rows + "
            f"**{deltas['live_chat_count']}** live chat runs. Deltas show shift vs. historical baseline."
        )

    # KPI Row
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Requests", f"{active['requests']:,}", delta=f"+{deltas['new_rows_count']} new" if deltas["new_rows_count"] else None)
    k2.metric("Total Tokens", f"{active['tokens']:,}")
    k3.metric(
        "Total API Cost",
        f"${active['cost_usd']:,.4f}",
        delta=f"{deltas['avg_cost_delta_pct']:+.1f}% avg/req" if deltas["avg_cost_delta_pct"] is not None else None,
        delta_color="inverse",
    )
    k4.metric(
        "Avg Latency",
        f"{active['avg_latency_ms']:.0f} ms",
        delta=f"{deltas['latency_delta_pct']:+.1f}%" if deltas["latency_delta_pct"] is not None else None,
        delta_color="inverse",
    )
    k5.metric(
        "Avg Quality Score",
        f"{active['avg_quality']:.3f}",
        delta=f"{deltas['quality_delta']:+.3f}" if deltas["quality_delta"] is not None else None,
    )

    # Usage Limits Progress
    tok_limit = max(1, int(user.get("monthly_token_limit", 500_000)))
    cost_limit = max(0.01, float(user.get("monthly_cost_limit_usd", 25.0)))
    tok_pct = min(1.0, active["tokens"] / tok_limit)
    cost_pct = min(1.0, active["cost_usd"] / cost_limit)

    l1, l2 = st.columns(2)
    with l1:
        st.markdown(f"**Monthly Token Quota**: `{active['tokens']:,} / {tok_limit:,}` ({tok_pct * 100:.1f}%)")
        st.progress(tok_pct)
    with l2:
        st.markdown(f"**Monthly Cost Budget**: `${active['cost_usd']:.2f} / ${cost_limit:.2f}` ({cost_pct * 100:.1f}%)")
        st.progress(cost_pct)

    if df.empty:
        st.warning("No records in this scope yet. Upload new data or send a prompt in Chat Workspace.")
        return

    prov_df = provider_breakdown(df)

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(chart_cost_by_provider(prov_df), use_container_width=True)
    with c2:
        st.plotly_chart(chart_requests_by_category(df), use_container_width=True)

    st.plotly_chart(chart_tokens_over_time(df), use_container_width=True)

    st.markdown("**Provider Cost & Quality Breakdown**")
    st.dataframe(prov_df, use_container_width=True, hide_index=True)
