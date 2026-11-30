"""Focused web tests for the Tracker dashboard UI slice."""

from __future__ import annotations

import re
from datetime import timedelta
from html import unescape

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.identity import Role, User
from app.models.organisation import Department, DocumentType, SecurityClassification
from app.models.tracking import Document, DocumentMovement
from app.security.passwords import hash_password
from app.services.seed import seed_reference_data
from app.utils.dates import utcnow


def _login_csrf(client: TestClient) -> str:
    response = client.get("/login")
    assert response.status_code == 200
    match = re.search(r'name="csrf_token" value="([^"]+)"', response.text)
    assert match is not None
    return match.group(1)


def _sign_in(client: TestClient, username: str) -> None:
    response = client.post(
        "/login",
        data={
            "username": username,
            "password": "Password123!",
            "csrf_token": _login_csrf(client),
            "next": "/tracker",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303, response.text


def _create_user(
    web_engine,
    username: str,
    role_name: str,
    *,
    department_id: int | None = None,
    full_name: str | None = None,
) -> int:
    with Session(web_engine, expire_on_commit=False) as db:
        seed_reference_data(db)
        db.commit()
        role = db.scalar(select(Role).where(Role.name == role_name))
        assert role is not None
        user = User(
            username=username,
            full_name=full_name or username.title(),
            password_hash=hash_password("Password123!"),
            role_id=role.id,
            department_id=department_id,
            clearance_level=3,
            must_change_password=False,
            is_active=True,
        )
        db.add(user)
        db.commit()
        return user.id


def _reference_data(web_engine):
    with Session(web_engine, expire_on_commit=False) as db:
        seed_reference_data(db)
        db.commit()
        adm = db.scalar(select(Department).where(Department.code == "ADM"))
        hr = db.scalar(select(Department).where(Department.code == "HR"))
        classification = db.scalar(
            select(SecurityClassification).where(SecurityClassification.rank == 2)
        )
        document_type = db.scalar(select(DocumentType).where(DocumentType.code == "LET"))
        assert adm is not None
        assert hr is not None
        assert classification is not None
        assert document_type is not None
        return adm.id, hr.id, classification.id, document_type.id


def _add_movement(
    web_engine,
    *,
    document: Document,
    recorded_by: int,
    from_department_id: int | None,
    to_department_id: int | None,
    movement_type: str,
    action_taken: str | None,
    occurred_at,
) -> None:
    with Session(web_engine, expire_on_commit=False) as db:
        db.add(
            DocumentMovement(
                document_id=document.id,
                movement_type=movement_type,
                from_department_id=from_department_id,
                to_department_id=to_department_id,
                action_taken=action_taken,
                occurred_at=occurred_at,
                recorded_by=recorded_by,
            )
        )
        db.commit()


def _add_document(
    web_engine,
    *,
    reference_number: str,
    title: str,
    owning_department_id: int,
    current_department_id: int,
    classification_id: int,
    document_type_id: int,
    created_by: int,
) -> int:
    with Session(web_engine, expire_on_commit=False) as db:
        document = Document(
            reference_number=reference_number,
            direction="incoming",
            title=title,
            document_type_id=document_type_id,
            classification_id=classification_id,
            owning_department_id=owning_department_id,
            current_department_id=current_department_id,
            created_by=created_by,
            custody_state="held",
            priority="normal",
            status="registered",
        )
        db.add(document)
        db.commit()
        return document.id


def test_tracker_requires_authentication_and_tracking_view(web_client):
    client, web_engine, _ = web_client

    anonymous = client.get("/tracker", follow_redirects=False)
    assert anonymous.status_code == 303

    with Session(web_engine, expire_on_commit=False) as db:
        seed_reference_data(db)
        db.commit()
        role = Role(
            name="No Tracker Access",
            description="Custom role without tracking permissions.",
            is_system=False,
            department_scoped=False,
            default_clearance=2,
            is_active=True,
        )
        db.add(role)
        db.flush()
        db.add(
            User(
                username="notracker",
                full_name="No Tracker",
                password_hash=hash_password("Password123!"),
                role_id=role.id,
                department_id=None,
                clearance_level=2,
                must_change_password=False,
                is_active=True,
            )
        )
        db.commit()

    _sign_in(client, "notracker")
    forbidden = client.get("/tracker", follow_redirects=False)
    assert forbidden.status_code == 403


def test_tracker_dashboard_renders_actions_context_and_reference_guidance(web_client):
    client, web_engine, _ = web_client
    adm_id, _, _, _ = _reference_data(web_engine)
    _create_user(
        web_engine, "trackeradmin", "System Administrator", full_name="Tracker Admin"
    )
    _create_user(
        web_engine,
        "trackeruser",
        "Department Officer",
        department_id=adm_id,
        full_name="Ada Officer",
    )

    _sign_in(client, "trackeruser")
    response = client.get("/tracker")
    assert response.status_code == 200
    body = unescape(response.text)

    assert 'class="tracker-layout"' in body
    assert "Administration (ADM)" in body
    assert "Ada Officer" in body

    for expected in (
        "New Document",
        "Register a new document and automatically generate its unique tracking reference.",
        "Incoming Document",
        "Find and receive documents dispatched or tracked to the user's department.",
        "Dispatch Document",
        "Find a registered document and initiate dispatch to its destination department.",
        "Recall Document",
        "Locate previously dispatched documents and initiate or manage recall.",
    ):
        assert expected in body

    cards = re.findall(
        r'<article class="action-card" data-action-key="([^"]+)" '
        r'data-route-status="unavailable">',
        body,
    )
    assert cards == [
        "new-document",
        "incoming-document",
        "dispatch-document",
        "recall-document",
    ]
    assert body.count("Destination workflow not yet available") == 4

    assert "ADM/2/11/0001" in body
    assert "ADM/PF/11/0002" in body
    assert "system-generated, permanent and globally unique" in body
    assert "reset monthly within the originating department and subject category" in body
    assert "Filing physical folio numbering is separate" in body

    assert "Reports" not in body
    assert "Recent Activity" in body

    overview = client.get("/dashboard")
    assert overview.status_code == 200
    assert "Overview" in overview.text
    assert "Record files" in overview.text


def test_tracker_recent_activity_only_shows_authorized_documents(web_client):
    client, web_engine, _ = web_client
    adm_id, hr_id, classification_id, document_type_id = _reference_data(web_engine)
    creator_id = _create_user(web_engine, "activityadmin", "System Administrator")
    _create_user(
        web_engine, "activityuser", "Department Officer", department_id=adm_id
    )

    authorized_id = _add_document(
        web_engine,
        reference_number="ADM/2/11/0001",
        title="Authorized department document",
        owning_department_id=adm_id,
        current_department_id=adm_id,
        classification_id=classification_id,
        document_type_id=document_type_id,
        created_by=creator_id,
    )
    unauthorized_id = _add_document(
        web_engine,
        reference_number="HR/2/11/0002",
        title="Other department document",
        owning_department_id=hr_id,
        current_department_id=hr_id,
        classification_id=classification_id,
        document_type_id=document_type_id,
        created_by=creator_id,
    )
    now = utcnow()
    _add_movement(
        web_engine,
        document=_get_document(web_engine, unauthorized_id),
        recorded_by=creator_id,
        from_department_id=None,
        to_department_id=hr_id,
        movement_type="registration",
        action_taken="Registered for HR",
        occurred_at=now - timedelta(minutes=5),
    )
    _add_movement(
        web_engine,
        document=_get_document(web_engine, authorized_id),
        recorded_by=creator_id,
        from_department_id=adm_id,
        to_department_id=hr_id,
        movement_type="forward",
        action_taken="Sent to HR",
        occurred_at=now - timedelta(minutes=1),
    )

    _sign_in(client, "activityuser")
    response = client.get("/tracker")
    assert response.status_code == 200
    body = response.text

    assert "ADM/2/11/0001" in body
    assert "Sent to HR" in body
    assert "Human Resources (HR)" in body
    assert "HR/2/11/0002" not in body
    assert "Other department document" not in body


def test_tracker_shows_organisation_wide_context_without_department(web_client):
    client, web_engine, _ = web_client
    _create_user(web_engine, "wideuser", "System Administrator")

    _sign_in(client, "wideuser")
    response = client.get("/tracker")
    assert response.status_code == 200
    assert "Organisation-wide" in response.text
    assert "No recent tracking activity is available for your authorised scope." in (
        response.text
    )


def _get_document(web_engine, document_id: int) -> Document:
    with Session(web_engine, expire_on_commit=False) as db:
        return db.get(Document, document_id)
