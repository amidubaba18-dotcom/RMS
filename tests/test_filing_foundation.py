"""Phase 1 Filing module foundation tests.

These tests verify the limited application foundation only: route registration,
permission boundary, generic landing page, and navigation visibility. They do
not authorize or test workspace data, workflows, schema, or migrations.
"""

from __future__ import annotations

import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.identity import Role, User
from app.security.passwords import hash_password
from app.services.seed import seed_reference_data


def _prepare_user(web_engine, username: str, role_name: str, **overrides) -> int:
    with Session(web_engine, expire_on_commit=False) as db:
        seed_reference_data(db)
        db.commit()
        role = db.scalar(select(Role).where(Role.name == role_name))
        assert role is not None
        user = User(
            username=username,
            full_name=username.title(),
            password_hash=hash_password("Password123!"),
            role_id=role.id,
            clearance_level=role.default_clearance,
            must_change_password=False,
            is_active=True,
        )
        for key, value in overrides.items():
            setattr(user, key, value)
        db.add(user)
        db.commit()
        return user.id


def _login_csrf(client) -> str:
    response = client.get("/login")
    assert response.status_code == 200
    match = re.search(r'name="csrf_token" value="([^"]+)"', response.text)
    assert match is not None
    return match.group(1)


def _sign_in(client, username: str, password: str = "Password123!") -> None:
    token = _login_csrf(client)
    response = client.post(
        "/login",
        data={
            "username": username,
            "password": password,
            "csrf_token": token,
            "next": "/dashboard",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303, response.text


def test_filing_requires_authentication(web_client):
    client, _, _ = web_client
    response = client.get("/filing", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"].startswith("/login")


def test_filing_rejects_authenticated_user_without_permission(web_client):
    client, web_engine, _ = web_client
    # Phase 1: filing.view is restricted to Records Officer. Department Officer,
    # Management, and Auditor must not receive Filing access until workspace-aware
    # authorization is explicitly designed and approved.
    for username, role_name in [
        ("nofiling_dept", "Department Officer"),
        ("nofiling_mgmt", "Management"),
        ("nofiling_aud", "Auditor"),
    ]:
        _prepare_user(web_engine, username, role_name)
        _sign_in(client, username)
        response = client.get("/filing", follow_redirects=False)
        assert response.status_code == 403, (username, role_name, response.status_code)
        client.post("/logout", data={"csrf_token": _page_csrf(client, "/dashboard")})


def test_filing_landing_page_renders_for_authorized_user(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "rec", "Records Officer")
    _sign_in(client, "rec")
    response = client.get("/filing")
    assert response.status_code == 200
    assert "Filing" in response.text
    assert "Phase 1" in response.text
    assert "Application Foundation" in response.text


def test_filing_landing_page_does_not_expose_workspace_or_record_data(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "rec", "Records Officer")
    _sign_in(client, "rec")
    response = client.get("/filing")
    assert response.status_code == 200
    body = response.text.lower()
    # Generic foundation page should not expose record/file identifiers or
    # workspace-specific data.
    for forbidden in [
        "record_file",
        "file_number",
        "workspace_id",
        "owning_department_id",
        "originating_department_id",
        "subject_user_id",
        "central records workspace",
        "departmental workspace records",
    ]:
        assert forbidden not in body
    # No table of records/workspaces.
    assert "<table" not in body


def test_filing_navigation_visible_only_with_permission(web_client):
    client, web_engine, _ = web_client

    # Department Officer no longer receives filing.view in Phase 1 foundation;
    # Filing nav must not appear for them.
    _prepare_user(web_engine, "nonav", "Department Officer")
    _sign_in(client, "nonav")
    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert 'href="/filing"' not in dashboard.text

    client.post("/logout", data={"csrf_token": _page_csrf(client, "/dashboard")})
    _prepare_user(web_engine, "recnav", "Records Officer")
    _sign_in(client, "recnav")
    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert 'href="/filing"' in dashboard.text


def _page_csrf(client, path: str) -> str:
    response = client.get(path)
    assert response.status_code == 200
    match = re.search(r'name="csrf_token" value="([^"]+)"', response.text)
    assert match is not None
    return match.group(1)


def test_filing_post_not_allowed(web_client):
    """Phase 1 exposes no mutating filing actions."""
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "recpost", "Records Officer")
    _sign_in(client, "recpost")
    token = _page_csrf(client, "/filing")
    response = client.post(
        "/filing",
        data={"csrf_token": token},
        follow_redirects=False,
    )
    assert response.status_code == 405
