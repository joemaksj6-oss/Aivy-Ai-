"""Chat session and message persistence helpers."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from core.db.database import get_connection, query_all


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_chat_session(user_id: int, title: str = "New Aivy Session") -> str:
    """Create and persist a new chat session."""
    sid = str(uuid.uuid4())[:12]
    now = _utc_now()
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO chat_sessions (id, user_id, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (sid, int(user_id), title[:80], now, now),
        )
    return sid


def list_user_sessions(user_id: int, search: str = "") -> list[dict[str, Any]]:
    """Return user's chat sessions ordered by most recent activity."""
    if search.strip():
        pattern = f"%{search.strip()}%"
        return query_all(
            """
            SELECT DISTINCT s.* FROM chat_sessions s
            LEFT JOIN messages m ON m.session_id = s.id
            WHERE s.user_id = ? AND (s.title LIKE ? OR m.content LIKE ?)
            ORDER BY s.updated_at DESC
            """,
            (int(user_id), pattern, pattern),
        )
    return query_all(
        "SELECT * FROM chat_sessions WHERE user_id = ? ORDER BY updated_at DESC",
        (int(user_id),),
    )


def get_session_messages(session_id: str) -> list[dict[str, Any]]:
    """Load all messages in chronological order for a session."""
    rows = query_all(
        "SELECT * FROM messages WHERE session_id = ? ORDER BY id ASC",
        (session_id,),
    )
    for r in rows:
        r["sources"] = json.loads(r["sources_json"]) if r.get("sources_json") else []
        r["pipeline_trace"] = json.loads(r["pipeline_trace_json"]) if r.get("pipeline_trace_json") else []
    return rows


def append_message(
    session_id: str,
    role: str,
    content: str,
    modality: str = "text",
    media_path: Optional[str] = None,
    sources: Optional[list[dict[str, str]]] = None,
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    task_category: Optional[str] = None,
    pipeline_trace: Optional[list[dict[str, Any]]] = None,
    quality_score: Optional[float] = None,
    latency_ms: Optional[float] = None,
    tokens_used: int = 0,
    cost_usd: float = 0.0,
) -> None:
    """Append a user or assistant message and bump session timestamp."""
    now = _utc_now()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO messages (
                session_id, role, content, modality, media_path, sources_json,
                provider, model_name, task_category, pipeline_trace_json,
                quality_score, latency_ms, tokens_used, cost_usd, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                role,
                content,
                modality,
                media_path,
                json.dumps(sources or []),
                provider,
                model_name,
                task_category,
                json.dumps(pipeline_trace or []),
                quality_score,
                latency_ms,
                int(tokens_used),
                float(cost_usd),
                now,
            ),
        )
        if role == "user":
            # Auto-title first prompt if still generic
            conn.execute(
                """
                UPDATE chat_sessions
                SET title = CASE WHEN title = 'New Aivy Session' THEN ? ELSE title END,
                    updated_at = ?
                WHERE id = ?
                """,
                (content[:52], now, session_id),
            )
        else:
            conn.execute("UPDATE chat_sessions SET updated_at = ? WHERE id = ?", (now, session_id))
