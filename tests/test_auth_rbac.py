"""Tests for authentication and user vs admin RBAC."""

from __future__ import annotations

from pathlib import Path

from core.auth.auth_service import authenticate_user, create_user, is_admin


def test_auth_and_rbac_roles(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{(tmp_path / 'test_auth.db').as_posix()}")
    from core.db.seed import seed_database

    seed_database()
    std_user = authenticate_user("user@aivy.ai", "aivyuser123")
    admin_user = authenticate_user("admin@aivy.ai", "aivyadmin123")

    assert std_user is not None and not is_admin(std_user)
    assert admin_user is not None and is_admin(admin_user)
    assert authenticate_user("admin@aivy.ai", "wrongpass") is None

    created = create_user("new_tester", "tester@aivy.ai", "secret123", role="user")
    assert created["role"] == "user"
    assert not is_admin(created)
