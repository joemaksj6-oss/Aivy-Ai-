"""Tests verifying historical LMSYS baseline seeding and dynamic analytics recalculation."""

from __future__ import annotations

from pathlib import Path

from core.analytics.ingestion import ingest_uploaded_file, reset_new_data
from core.analytics.metrics import compute_kpis_and_deltas
from core.config import SAMPLE_NEW_CSV_PATH


def test_historical_baseline_and_dynamic_ingestion(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{(tmp_path / 'test_analytics.db').as_posix()}")
    from core.db.seed import seed_database

    seed_database()
    base = compute_kpis_and_deltas("Combined (Historical + New)")
    assert base["active"]["requests"] == 500
    assert base["has_new_data"] is False

    # Ingest sample new traffic CSV -> analytics MUST update
    res = ingest_uploaded_file(SAMPLE_NEW_CSV_PATH.name, SAMPLE_NEW_CSV_PATH.read_bytes())
    assert res["inserted"] == 60

    updated = compute_kpis_and_deltas("Combined (Historical + New)")
    assert updated["active"]["requests"] == 560
    assert updated["has_new_data"] is True
    assert updated["deltas"]["new_rows_count"] == 60
    assert updated["active"]["cost_usd"] > base["active"]["cost_usd"]
    assert updated["deltas"]["latency_delta_pct"] is not None

    # Reset back to historical baseline
    removed = reset_new_data(include_live_chat=True)
    assert removed == 60
    restored = compute_kpis_and_deltas("Combined (Historical + New)")
    assert restored["active"]["requests"] == 500
    assert restored["has_new_data"] is False
