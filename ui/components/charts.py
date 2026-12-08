"""Dark-navy Plotly chart builders for Cost & Usage Dashboard and Admin Monitoring."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

AIVY_COLORS = {
    "OpenAI": "#2B50F0",
    "Claude": "#795BFF",
    "Gemini": "#35C9E0",
    "Perplexity": "#22D3EE",
    "Runway": "#F472B6",
    "ElevenLabs": "#10B981",
}


def _style_fig(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(family="Outfit", size=16, color="#FFFFFF")),
        paper_bgcolor="rgba(16, 25, 52, 0.45)",
        plot_bgcolor="rgba(10, 15, 31, 0.35)",
        font=dict(family="Outfit", color="#CBD5E1"),
        margin=dict(l=18, r=18, t=46, b=18),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#E2E8F0")),
        xaxis=dict(gridcolor="rgba(53, 201, 224, 0.10)"),
        yaxis=dict(gridcolor="rgba(53, 201, 224, 0.10)"),
    )
    return fig


def chart_cost_by_provider(prov_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        prov_df,
        x="provider",
        y="cost_usd",
        color="provider",
        color_discrete_map=AIVY_COLORS,
        text_auto=".3f",
    )
    fig.update_traces(showlegend=False)
    return _style_fig(fig, "API Cost (USD) by AI Provider")


def chart_requests_by_category(df: pd.DataFrame) -> go.Figure:
    cat_df = df.groupby("task_category", as_index=False).agg(requests=("id", "count"))
    fig = px.pie(
        cat_df,
        names="task_category",
        values="requests",
        hole=0.58,
        color_discrete_sequence=["#2B50F0", "#35C9E0", "#795BFF", "#10B981"],
    )
    return _style_fig(fig, "Routing Distribution by Task Category")


def chart_tokens_over_time(df: pd.DataFrame) -> go.Figure:
    temp = df.copy()
    temp["day"] = pd.to_datetime(temp["timestamp"], errors="coerce", utc=True).dt.strftime("%Y-%m-%d")
    daily = temp.groupby(["day", "data_source"], as_index=False).agg(
        total_tokens=("total_tokens", "sum"),
        cost_usd=("cost_usd", "sum"),
    )
    fig = px.area(
        daily,
        x="day",
        y="total_tokens",
        color="data_source",
        color_discrete_map={"historical": "#2B50F0", "uploaded": "#35C9E0", "live_chat": "#10B981"},
    )
    return _style_fig(fig, "Token Consumption Timeline (Historical vs. New Data)")


def chart_latency_by_provider(prov_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Avg Latency (ms)",
            x=prov_df["provider"],
            y=prov_df["avg_latency_ms"],
            marker_color="#2B50F0",
        )
    )
    fig.add_trace(
        go.Bar(
            name="P95 Latency (ms)",
            x=prov_df["provider"],
            y=prov_df["p95_latency_ms"],
            marker_color="#35C9E0",
        )
    )
    fig.update_layout(barmode="group")
    return _style_fig(fig, "Provider Latency: Avg vs. P95 (ms)")


def chart_failure_rate(prov_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        prov_df,
        x="provider",
        y="failure_rate_pct",
        color="failure_rate_pct",
        color_continuous_scale=["#10B981", "#F59E0B", "#F43F5E"],
        text_auto=".2f",
    )
    return _style_fig(fig, "Provider Failure Rate (%)")
