"""Database layer for Aivy (SQLite lightweight default + PostgreSQL support)."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator
from urllib.parse import urlparse

from core.config import DATA_DIR, ensure_directories, get_database_url


def _resolve_sqlite_path(db_url: str) -> Path:
    """Resolve sqlite:/// URL to a filesystem Path."""
    if db_url.startswith("sqlite:///"):
        raw = db_url[len("sqlite:///") :]
        p = Path(raw)
        if not p.is_absolute():
            p = Path.cwd() / p
        p.parent.mkdir(parents=True, exist_ok=True)
        return p
    parsed = urlparse(db_url)
    if parsed.scheme == "sqlite":
        return Path(parsed.path)
    return DATA_DIR / "aivy.db"


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Yield a configured SQLite connection (thread-safe per request)."""
    ensure_directories()
    db_url = get_database_url()
    if not db_url.startswith("sqlite"):
        # Optional PostgreSQL adapter when SQLAlchemy/psycopg2 is installed in prod
        try:
            import sqlalchemy  # type: ignore

            engine = sqlalchemy.create_engine(db_url, pool_pre_ping=True)
            with engine.begin() as conn:
                yield conn  # type: ignore
            return
        except ImportError as exc:
            raise RuntimeError(
                "PostgreSQL DATABASE_URL requires sqlalchemy and psycopg2-binary."
            ) from exc

    db_path = _resolve_sqlite_path(db_url)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Create all required tables if they do not yet exist."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                monthly_token_limit INTEGER NOT NULL DEFAULT 500000,
                monthly_cost_limit_usd REAL NOT NULL DEFAULT 25.0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chat_sessions (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                modality TEXT NOT NULL DEFAULT 'text',
                media_path TEXT,
                sources_json TEXT,
                provider TEXT,
                model_name TEXT,
                task_category TEXT,
                pipeline_trace_json TEXT,
                quality_score REAL,
                latency_ms REAL,
                tokens_used INTEGER DEFAULT 0,
                cost_usd REAL DEFAULT 0.0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS telemetry_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                data_source TEXT NOT NULL DEFAULT 'historical',
                task_category TEXT NOT NULL,
                intent_label TEXT NOT NULL,
                provider TEXT NOT NULL,
                model_name TEXT NOT NULL,
                routing_mode TEXT NOT NULL DEFAULT 'auto',
                input_tokens INTEGER NOT NULL DEFAULT 0,
                output_tokens INTEGER NOT NULL DEFAULT 0,
                total_tokens INTEGER NOT NULL DEFAULT 0,
                cost_usd REAL NOT NULL DEFAULT 0.0,
                latency_ms REAL NOT NULL DEFAULT 0.0,
                status TEXT NOT NULL DEFAULT 'success',
                error_message TEXT,
                quality_score REAL NOT NULL DEFAULT 0.9,
                prompt_preview TEXT,
                source_dataset_id TEXT
            );

            CREATE TABLE IF NOT EXISTS agent_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trace_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                stage TEXT NOT NULL,
                provider TEXT,
                level TEXT NOT NULL DEFAULT 'INFO',
                message TEXT NOT NULL,
                duration_ms REAL DEFAULT 0.0
            );

            CREATE INDEX IF NOT EXISTS idx_telemetry_source ON telemetry_events(data_source);
            CREATE INDEX IF NOT EXISTS idx_telemetry_provider ON telemetry_events(provider);
            CREATE INDEX IF NOT EXISTS idx_telemetry_ts ON telemetry_events(timestamp);
            CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id);
            """
        )


def query_all(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    """Run a SELECT query and return a list of dicts."""
    with get_connection() as conn:
        cur = conn.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]
