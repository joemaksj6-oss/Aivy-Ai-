"""Automatic database initialization, demo user seeding, and LMSYS historical dataset seeding."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from core.auth.auth_service import create_user
from core.config import HISTORICAL_CSV_PATH
from core.db.database import get_connection, init_db, query_all


def seed_database() -> None:
    """Initialize tables and seed demo accounts + historical LMSYS baseline if empty."""
    init_db()

    # Seed demo user & admin accounts
    existing_users = query_all("SELECT id FROM users LIMIT 1")
    if not existing_users:
        create_user(
            username="alex_user",
            email="user@aivy.ai",
            password="aivyuser123",
            role="user",
            monthly_token_limit=500_000,
            monthly_cost_limit_usd=25.0,
        )
        create_user(
            username="aivy_admin",
            email="admin@aivy.ai",
            password="aivyadmin123",
            role="admin",
            monthly_token_limit=2_000_000,
            monthly_cost_limit_usd=100.0,
        )

    # Seed historical LMSYS Chatbot Arena baseline
    existing_hist = query_all(
        "SELECT id FROM telemetry_events WHERE data_source = 'historical' LIMIT 1"
    )
    if not existing_hist:
        if not HISTORICAL_CSV_PATH.exists():
            from scripts.fetch_lmsys_dataset import generate_datasets

            generate_datasets()

        df = pd.read_csv(HISTORICAL_CSV_PATH).fillna("")
        records = [
            (
                str(r["timestamp"]),
                "historical",
                str(r["task_category"]),
                str(r["intent_label"]),
                str(r["provider"]),
                str(r["model_name"]),
                str(r.get("routing_mode", "auto")),
                int(r["input_tokens"]),
                int(r["output_tokens"]),
                int(r["total_tokens"]),
                float(r["cost_usd"]),
                float(r["latency_ms"]),
                str(r["status"]),
                str(r.get("error_message", "")) or None,
                float(r["quality_score"]),
                str(r.get("prompt_preview", ""))[:160],
                str(r.get("source_dataset_id", "")),
            )
            for _, r in df.iterrows()
        ]
        with get_connection() as conn:
            conn.executemany(
                """
                INSERT INTO telemetry_events (
                    timestamp, data_source, task_category, intent_label, provider, model_name,
                    routing_mode, input_tokens, output_tokens, total_tokens, cost_usd, latency_ms,
                    status, error_message, quality_score, prompt_preview, source_dataset_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                records,
            )

        # Seed initial agent logs for Monitoring visibility on first boot
        now_iso = datetime.now(timezone.utc).isoformat()
        sample_logs = [
            ("seed-001", now_iso, "Intent Classifier", None, "INFO", "Seeded 500 historical LMSYS Arena baseline events.", 12.4),
            ("seed-002", now_iso, "Model Router", "Claude", "INFO", "Balanced policy initialized across 6 AI providers.", 8.1),
            ("seed-003", now_iso, "Quality Evaluator", "Perplexity", "INFO", "Baseline citation & quality thresholds calibrated.", 15.0),
            ("seed-004", now_iso, "Provider Execution", "Runway", "WARN", "Historical baseline contains 2.2% simulated upstream timeouts.", 4200.0),
        ]
        with get_connection() as conn:
            conn.executemany(
                """
                INSERT INTO agent_logs (trace_id, timestamp, stage, provider, level, message, duration_ms)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                sample_logs,
            )
