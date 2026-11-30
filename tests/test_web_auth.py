"""End-to-end Phase 2 web tests against the dedicated web_test database."""

from __future__ import annotations

import re
from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.main import create_app

from app.models.audit import AuditLog
from app.models.identity import Role, User
from app.models.organisation import AppSetting, Department, SecurityClassification
from app.models.records import RecordCategory, RecordFile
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


def _page_csrf(response) -> str:
    match = re.search(r'name="csrf_token" value="([^"]+)"', response.text)
    assert match is not None
    return match.group(1)


def _dashboard_card_value(response, label: str) -> int:
    pattern = (
        rf'<p class="stat-label">{re.escape(label)}</p>\s*'
        r'<p class="stat-value">(\d+)</p>'
    )
    match = re.search(pattern, response.text)
    assert match is not None
    return int(match.group(1))


def _dashboard_reference_ids(web_engine):
    with Session(web_engine, expire_on_commit=False) as db:
        department = db.scalar(select(Department).where(Department.code == "HR"))
        classification = db.scalar(
            select(SecurityClassification).where(SecurityClassification.rank == 2)
        )
        category = db.scalar(select(RecordCategory).where(RecordCategory.code == "PF"))
        assert department is not None
        assert classification is not None
        assert category is not None
        return department.id, classification.id, category.id


def _add_record_file(
    web_engine,
    *,
    file_number,
    created_by,
    department_id,
    classification_id,
    category_id,
    subject_id=None,
    personal=True,
):
    with Session(web_engine, expire_on_commit=False) as db:
        record = RecordFile(
            file_number=file_number,
            title=file_number,
            category_id=category_id,
            department_id=department_id,
            classification_id=classification_id,
            created_by=created_by,
            opening_date=date(2026, 1, 1),
            is_personal=personal,
        )
        record.subject_user_id = subject_id
        db.add(record)
        db.commit()


def test_login_page_sets_csrf_cookie(web_client):
    client, _, _ = web_client
    token = _login_csrf(client)
    assert token
    assert client.cookies.get("rms_login_csrf") == token


def test_login_without_valid_csrf_is_rejected(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "alice", "Records Officer")

    response = client.post(
        "/login",
        data={
            "username": "alice",
            "password": "Password123!",
            "csrf_token": "wrong-token",
        },
        follow_redirects=False,
    )
    assert response.status_code == 403


def test_failed_login_is_recorded(web_client):
    client, web_engine, _ = web_client
    user_id = _prepare_user(web_engine, "bob", "Records Officer")
    token = _login_csrf(client)

    response = client.post(
        "/login",
        data={
            "username": "bob",
            "password": "WrongPassword!",
            "csrf_token": token,
        },
        follow_redirects=False,
    )
    assert response.status_code == 200
    assert "Sign-in failed" in response.text
    with Session(web_engine) as db:
        user = db.get(User, user_id)
        assert user.failed_login_count == 1
        assert db.scalar(
            select(AuditLog).where(AuditLog.action == "login_failed")
        ) is not None


def test_dashboard_and_admin_pages_require_permission(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "officer", "Department Officer")
    _prepare_user(web_engine, "rootadmin", "System Administrator")

    assert client.get("/dashboard", follow_redirects=False).status_code == 303

    _sign_in(client, "officer")
    assert client.get("/dashboard").status_code == 200
    assert client.get("/admin", follow_redirects=False).status_code == 403
    assert client.get("/filing", follow_redirects=False).status_code == 403

    client.post("/logout", data={"csrf_token": _page_csrf(client.get("/dashboard"))})
    _sign_in(client, "rootadmin")
    assert client.get("/admin").status_code == 200
    assert client.get("/admin/audit").status_code == 200


def test_dashboard_excludes_subject_self_personal_files(web_client):
    client, web_engine, _ = web_client
    admin_id = _prepare_user(web_engine, "b6admin", "System Administrator")

    with Session(web_engine, expire_on_commit=False) as db:
        department = db.scalar(select(Department).where(Department.code == "HR"))
        classification = db.scalar(
            select(SecurityClassification).where(SecurityClassification.rank == 2)
        )
        category = db.scalar(select(RecordCategory).where(RecordCategory.code == "PF"))
        assert department is not None
        assert classification is not None
        assert category is not None
        department_id = department.id
        classification_id = classification.id
        category_id = category.id

    subject_id = _prepare_user(
        web_engine,
        "b6subject",
        "Department Officer",
        department_id=department_id,
    )

    with Session(web_engine, expire_on_commit=False) as db:
        personal = RecordFile(
            file_number="B6-SELF",
            title="B6 personal file",
            category_id=category_id,
            department_id=department_id,
            classification_id=classification_id,
            created_by=admin_id,
            opening_date=date(2026, 1, 1),
            is_personal=True,
        )
        personal.subject_user_id = subject_id
        ordinary = RecordFile(
            file_number="B6-ORDINARY",
            title="B6 ordinary file",
            category_id=category_id,
            department_id=department_id,
            classification_id=classification_id,
            created_by=admin_id,
            opening_date=date(2026, 1, 1),
            is_personal=False,
        )
        other_personal = RecordFile(
            file_number="B6-OTHER",
            title="B6 other person's personal file",
            category_id=category_id,
            department_id=department_id,
            classification_id=classification_id,
            created_by=admin_id,
            opening_date=date(2026, 1, 1),
            is_personal=True,
        )
        other_personal.subject_user_id = admin_id
        db.add_all([personal, ordinary, other_personal])
        db.commit()

    _sign_in(client, "b6subject")
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert _dashboard_card_value(response, "Record files") == 1


def test_management_view_all_dashboard_excludes_own_personal_file(web_client):
    client, web_engine, _ = web_client
    admin_id = _prepare_user(web_engine, "b6mgmtadmin", "System Administrator")
    department_id, classification_id, category_id = _dashboard_reference_ids(web_engine)
    user_id = _prepare_user(
        web_engine, "b6mgmt", "Management", department_id=department_id
    )
    _add_record_file(
        web_engine,
        file_number="B6-MGMT-SELF",
        created_by=admin_id,
        department_id=department_id,
        classification_id=classification_id,
        category_id=category_id,
        subject_id=user_id,
    )

    _sign_in(client, "b6mgmt")
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert _dashboard_card_value(response, "Record files") == 0


def test_records_officer_dashboard_excludes_own_personal_file(web_client):
    client, web_engine, _ = web_client
    admin_id = _prepare_user(web_engine, "b6roadmin", "System Administrator")
    department_id, classification_id, category_id = _dashboard_reference_ids(web_engine)
    user_id = _prepare_user(
        web_engine, "b6roself", "Records Officer", department_id=department_id
    )
    _add_record_file(
        web_engine,
        file_number="B6-RO-SELF",
        created_by=admin_id,
        department_id=department_id,
        classification_id=classification_id,
        category_id=category_id,
        subject_id=user_id,
    )

    _sign_in(client, "b6roself")
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert _dashboard_card_value(response, "Record files") == 0


def test_system_administrator_dashboard_excludes_own_personal_file(web_client):
    client, web_engine, _ = web_client
    admin_id = _prepare_user(web_engine, "b6saadmin", "System Administrator")
    department_id, classification_id, category_id = _dashboard_reference_ids(web_engine)
    user_id = _prepare_user(
        web_engine, "b6saself", "System Administrator", department_id=department_id
    )
    _add_record_file(
        web_engine,
        file_number="B6-SA-SELF",
        created_by=admin_id,
        department_id=department_id,
        classification_id=classification_id,
        category_id=category_id,
        subject_id=user_id,
    )

    _sign_in(client, "b6saself")
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert _dashboard_card_value(response, "Record files") == 0


def test_records_officer_dashboard_counts_other_personal_file(web_client):
    client, web_engine, _ = web_client
    admin_id = _prepare_user(web_engine, "b6ro2admin", "System Administrator")
    department_id, classification_id, category_id = _dashboard_reference_ids(web_engine)
    officer_id = _prepare_user(
        web_engine, "b6ro2", "Records Officer", department_id=department_id
    )
    other_subject_id = _prepare_user(
        web_engine, "b6othersubject", "Department Officer", department_id=department_id
    )
    _add_record_file(
        web_engine,
        file_number="B6-RO2-SELF",
        created_by=admin_id,
        department_id=department_id,
        classification_id=classification_id,
        category_id=category_id,
        subject_id=officer_id,
    )
    _add_record_file(
        web_engine,
        file_number="B6-RO2-OTHER",
        created_by=admin_id,
        department_id=department_id,
        classification_id=classification_id,
        category_id=category_id,
        subject_id=other_subject_id,
    )

    _sign_in(client, "b6ro2")
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert _dashboard_card_value(response, "Record files") == 1


def test_null_subject_personal_file_is_not_self_match(web_client):
    client, web_engine, _ = web_client
    admin_id = _prepare_user(web_engine, "b6nulladmin", "System Administrator")
    department_id, classification_id, category_id = _dashboard_reference_ids(web_engine)
    officer_id = _prepare_user(
        web_engine, "b6nullro", "Records Officer", department_id=department_id
    )
    _add_record_file(
        web_engine,
        file_number="B6-NULL-SELF",
        created_by=admin_id,
        department_id=department_id,
        classification_id=classification_id,
        category_id=category_id,
        subject_id=officer_id,
    )
    _add_record_file(
        web_engine,
        file_number="B6-NULL-SUBJECT",
        created_by=admin_id,
        department_id=department_id,
        classification_id=classification_id,
        category_id=category_id,
        subject_id=None,
    )

    _sign_in(client, "b6nullro")
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert _dashboard_card_value(response, "Record files") == 1


def test_logout_requires_csrf_and_revokes_session(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "carol", "Records Officer")
    _sign_in(client, "carol")

    dashboard = client.get("/dashboard")
    token = _page_csrf(dashboard)
    assert client.post("/logout", data={}, follow_redirects=False).status_code == 422
    assert client.post(
        "/logout", data={"csrf_token": "wrong"}, follow_redirects=False
    ).status_code == 403

    response = client.post(
        "/logout", data={"csrf_token": token}, follow_redirects=False
    )
    assert response.status_code == 303
    assert client.get("/dashboard", follow_redirects=False).status_code == 303


def test_forced_password_change_is_enforced(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "dave", "Records Officer", must_change_password=True)
    _sign_in(client, "dave")

    assert client.get("/dashboard", follow_redirects=False).headers["location"] == (
        "/change-password"
    )

    page = client.get("/change-password")
    token = _page_csrf(page)
    response = client.post(
        "/change-password",
        data={
            "csrf_token": token,
            "current_password": "Password123!",
            "new_password": "BrandNewPass123!",
            "confirm_password": "BrandNewPass123!",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert client.get("/dashboard").status_code == 200


def test_admin_action_creates_audit_row(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "admin", "System Administrator")
    _sign_in(client, "admin")

    page = client.get("/admin/departments")
    token = _page_csrf(page)
    response = client.post(
        "/admin/departments",
        data={"csrf_token": token, "name": "New Unit", "code": "NEW"},
        follow_redirects=False,
    )
    assert response.status_code == 303

    with Session(web_engine) as db:
        assert db.scalar(
            select(AuditLog).where(AuditLog.action == "department_created")
        ) is not None


def test_password_is_stored_only_as_a_hash(web_client):
    client, web_engine, _ = web_client
    user_id = _prepare_user(web_engine, "secure", "Records Officer")
    with Session(web_engine) as db:
        stored = db.get(User, user_id).password_hash
    assert stored != "Password123!"
    assert stored.startswith("$2b$")

    token = _login_csrf(client)
    response = client.post(
        "/login",
        data={"username": "secure", "password": "Password123!", "csrf_token": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert "Password123!" not in response.text


def test_role_change_revokes_target_sessions(web_client):
    client, web_engine, web_settings = web_client
    target_id = _prepare_user(web_engine, "moved", "Department Officer")
    _prepare_user(web_engine, "admin", "System Administrator")

    with TestClient(create_app(web_settings)) as officer_client:
        _sign_in(officer_client, "moved")
        assert officer_client.get("/dashboard").status_code == 200

        _sign_in(client, "admin")
        page = client.get(f"/admin/users/{target_id}/edit")
        token = _page_csrf(page)
        response = client.post(
            f"/admin/users/{target_id}/edit",
            data={
                "csrf_token": token,
                "full_name": "Moved User",
                "email": "",
                "role_id": 1,
                "clearance_level": 4,
                "is_active": "on",
            },
            follow_redirects=False,
        )
        assert response.status_code == 303
        assert officer_client.get("/dashboard", follow_redirects=False).status_code == 303


def test_all_admin_pages_render(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "admin", "System Administrator")
    _sign_in(client, "admin")

    paths = [
        "/admin",
        "/admin/users",
        "/admin/users/new",
        "/admin/roles",
        "/admin/roles/2/edit",
        "/admin/departments",
        "/admin/document-types",
        "/admin/classifications",
        "/admin/reference-formats",
        "/admin/settings",
        "/admin/audit",
    ]
    for path in paths:
        response = client.get(path)
        assert response.status_code == 200, (path, response.status_code)


def test_settings_update_is_audited(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "admin", "System Administrator")
    _sign_in(client, "admin")

    token = _page_csrf(client.get("/admin/settings"))
    response = client.post(
        "/admin/settings",
        data={"csrf_token": token, "organisation_name": "Test Organisation"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    with Session(web_engine) as db:
        assert db.scalar(
            select(AuditLog).where(AuditLog.action == "settings_updated")
        ) is not None
        assert db.execute(
            select(AppSetting).where(AppSetting.key == "organisation_name")
        ).scalar_one().value == "Test Organisation"


def test_role_update_rejects_unknown_permission(web_client):
    client, web_engine, _ = web_client
    _prepare_user(web_engine, "admin", "System Administrator")
    _sign_in(client, "admin")

    token = _page_csrf(client.get("/admin/roles/2/edit"))
    response = client.post(
        "/admin/roles/2/edit",
        data={
            "csrf_token": token,
            "permissions": ["not.a.permission"],
            "default_clearance": "3",
            "is_active": "on",
        },
        follow_redirects=False,
    )
    assert response.status_code == 400


def test_deactivation_replaces_cookie_with_redirect(web_client):
    client, web_engine, _ = web_client
    target_id = _prepare_user(web_engine, "target", "Department Officer")
    _prepare_user(web_engine, "admin", "System Administrator")
    _sign_in(client, "admin")

    page = client.get("/admin/users")
    token = _page_csrf(page)
    response = client.post(
        f"/admin/users/{target_id}/deactivate",
        data={"csrf_token": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    with Session(web_engine) as db:
        assert db.get(User, target_id).is_active is False
        assert db.scalar(
            select(AuditLog).where(AuditLog.action == "user_deactivated")
        ) is not None
