"""Authentication and Role-Based Access Control (RBAC) for Aivy."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime, timezone
from typing import Any, Optional

from core.db.database import get_connection, query_all


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def hash_password(password: str, salt: Optional[str] = None) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random per-user salt."""
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored salt$digest string."""
    if "$" not in stored_hash:
        return False
    salt, expected = stored_hash.split("$", 1)
    candidate = hash_password(password, salt).split("$", 1)[1]
    return hmac.compare_digest(candidate, expected)


def create_user(
    username: str,
    email: str,
    password: str,
    role: str = "user",
    monthly_token_limit: int = 500_000,
    monthly_cost_limit_usd: float = 25.0,
) -> dict[str, Any]:
    """Register a new user account."""
    role = "admin" if role == "admin" else "user"
    clean_email = email.strip().lower()
    clean_user = username.strip()
    if not clean_email or not clean_user or len(password) < 4:
        raise ValueError("Username, valid email, and password (4+ chars) are required.")

    pw_hash = hash_password(password)
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE LOWER(email) = ? OR LOWER(username) = ?",
            (clean_email, clean_user.lower()),
        ).fetchone()
        if existing:
            raise ValueError("An account with that email or username already exists.")
        cur = conn.execute(
            """
            INSERT INTO users (username, email, password_hash, role, monthly_token_limit, monthly_cost_limit_usd, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (clean_user, clean_email, pw_hash, role, monthly_token_limit, monthly_cost_limit_usd, _utc_now()),
        )
        user_id = cur.lastrowid
    return get_user_by_id(int(user_id))  # type: ignore


def authenticate_user(identifier: str, password: str) -> Optional[dict[str, Any]]:
    """Authenticate by email or username and return sanitized user dict if valid."""
    ident = identifier.strip().lower()
    rows = query_all(
        "SELECT * FROM users WHERE LOWER(email) = ? OR LOWER(username) = ? LIMIT 1",
        (ident, ident),
    )
    if not rows:
        return None
    user = rows[0]
    if not verify_password(password, user["password_hash"]):
        return None
    user.pop("password_hash", None)
    return user


def get_user_by_id(user_id: int) -> Optional[dict[str, Any]]:
    """Fetch sanitized user record by ID."""
    rows = query_all(
        "SELECT id, username, email, role, monthly_token_limit, monthly_cost_limit_usd, created_at FROM users WHERE id = ?",
        (user_id,),
    )
    return rows[0] if rows else None


def update_user_limits(user_id: int, token_limit: int, cost_limit_usd: float) -> None:
    """Update monthly token & cost thresholds for a user."""
    with get_connection() as conn:
        conn.execute(
            "UPDATE users SET monthly_token_limit = ?, monthly_cost_limit_usd = ? WHERE id = ?",
            (int(token_limit), float(cost_limit_usd), int(user_id)),
        )


def is_admin(user: Optional[dict[str, Any]]) -> bool:
    """RBAC helper checking whether the current user holds the admin role."""
    return bool(user and user.get("role") == "admin")
