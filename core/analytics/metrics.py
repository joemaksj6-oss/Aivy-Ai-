"""Dynamic analytics computations over historical LMSYS baseline + uploaded/live data."""

from __future__ import annotations

from typing import Any

import pandas as pd

from core.db.database import query_all


def load_telemetry_df(scope: str = "Combined (Historical + New)") -> pd.DataFrame:
    """Load telemetry_events filtered by data source scope."""
    rows = query_all("SELECT * FROM telemetry_events ORDER BY timestamp ASC, id ASC")
    df = pd.DataFrame(rows)
    if df.empty:
        return df

    df["parsed_ts"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
    if scope == "Historical Baseline Only":
        return df[df["data_source"] == "historical"].copy()
    if scope == "New Data Only":
        return df[df["data_source"] != "historical"].copy()
    return df


def compute_kpis_and_deltas(scope: str = "Combined (Historical + New)") -> dict[str, Any]:
    """Compute KPIs for the chosen scope plus deltas relative to the historical baseline."""
    full_df = load_telemetry_df("Combined (Historical + New)")
    active_df = load_telemetry_df(scope)
    hist_df = full_df[full_df["data_source"] == "historical"] if not full_df.empty else full_df
    new_df = full_df[full_df["data_source"] != "historical"] if not full_df.empty else full_df

    def _summarize(frame: pd.DataFrame) -> dict[str, float]:
        if frame.empty:
            return {
                "requests": 0,
                "tokens": 0,
                "cost_usd": 0.0,
                "avg_cost_usd": 0.0,
                "avg_latency_ms": 0.0,
                "p95_latency_ms": 0.0,
                "failure_rate_pct": 0.0,
                "avg_quality": 0.0,
            }
        return {
            "requests": int(len(frame)),
            "tokens": int(frame["total_tokens"].sum()),
            "cost_usd": round(float(frame["cost_usd"].sum()), 4),
            "avg_cost_usd": round(float(frame["cost_usd"].mean()), 5),
            "avg_latency_ms": round(float(frame["latency_ms"].mean()), 1),
            "p95_latency_ms": round(float(frame["latency_ms"].quantile(0.95)), 1),
            "failure_rate_pct": round(float((frame["status"] == "error").mean() * 100.0), 2),
            "avg_quality": round(float(frame["quality_score"].mean()), 3),
        }

    active_stats = _summarize(active_df)
    hist_stats = _summarize(hist_df)
    has_new = not new_df.empty

    def _pct_delta(curr: float, base: float) -> float | None:
        if not has_new or base == 0:
            return None
        return round(((curr - base) / base) * 100.0, 2)

    deltas = {
        "new_rows_count": int(len(new_df)),
        "uploaded_count": int((new_df["data_source"] == "uploaded").sum()) if has_new else 0,
        "live_chat_count": int((new_df["data_source"] == "live_chat").sum()) if has_new else 0,
        "avg_cost_delta_pct": _pct_delta(active_stats["avg_cost_usd"], hist_stats["avg_cost_usd"]),
        "latency_delta_pct": _pct_delta(active_stats["avg_latency_ms"], hist_stats["avg_latency_ms"]),
        "failure_delta_pp": (
            round(active_stats["failure_rate_pct"] - hist_stats["failure_rate_pct"], 2) if has_new else None
        ),
        "quality_delta": (
            round(active_stats["avg_quality"] - hist_stats["avg_quality"], 3) if has_new else None
        ),
    }

    return {
        "active": active_stats,
        "historical": hist_stats,
        "deltas": deltas,
        "has_new_data": has_new,
    }


def provider_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate requests, tokens, cost, latency, failure rate, and quality per provider."""
    if df.empty:
        return pd.DataFrame(
            columns=["provider", "requests", "tokens", "cost_usd", "avg_latency_ms", "failure_rate_pct", "avg_quality"]
        )
    grouped = (
        df.groupby("provider", as_index=False)
        .agg(
            requests=("id", "count"),
            tokens=("total_tokens", "sum"),
            cost_usd=("cost_usd", "sum"),
            avg_latency_ms=("latency_ms", "mean"),
            p95_latency_ms=("latency_ms", lambda s: s.quantile(0.95)),
            failure_rate_pct=("status", lambda s: (s == "error").mean() * 100.0),
            avg_quality=("quality_score", "mean"),
        )
        .sort_values("requests", ascending=False)
    )
    grouped["cost_usd"] = grouped["cost_usd"].round(4)
    grouped["avg_latency_ms"] = grouped["avg_latency_ms"].round(1)
    grouped["p95_latency_ms"] = grouped["p95_latency_ms"].round(1)
    grouped["failure_rate_pct"] = grouped["failure_rate_pct"].round(2)
    grouped["avg_quality"] = grouped["avg_quality"].round(3)
    return grouped


def load_recent_logs(limit: int = 100, level_filter: str = "ALL") -> pd.DataFrame:
    """Fetch recent agent_logs and error telemetry for Admin Monitoring."""
    if level_filter != "ALL":
        rows = query_all(
            "SELECT * FROM agent_logs WHERE level = ? ORDER BY id DESC LIMIT ?",
            (level_filter, int(limit)),
        )
    else:
        rows = query_all("SELECT * FROM agent_logs ORDER BY id DESC LIMIT ?", (int(limit),))
    return pd.DataFrame(rows)
