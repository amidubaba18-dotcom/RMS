"""Legacy import tests using a faithful copy of the live desktop data."""

from __future__ import annotations

import pytest
from sqlalchemy import MetaData, Table, func, select

from app.models.audit import AuditLog
from app.models.identity import User
from app.models.organisation import Department
from app.models.tracking import Document, DocumentMovement
from app.services.legacy_import import LegacyImportError, run_import
from app.services.numbering import allocate_number


def _departments(db) -> dict[str, int]:
    return {
        department.code: department.id
        for department in db.execute(select(Department)).scalars()
    }


def _users(db) -> dict[str, int]:
    return {user.username: user.id for user in db.execute(select(User)).scalars()}


def test_dry_run_reports_repairs_without_writing(seeded, legacy_engine):
    report = run_import(legacy_engine, seeded, apply=False)

    assert report["mode"] == "dry-run"
    assert report["source_counts"] == {
        "roles": 5,
        "departments": 5,
        "users": 3,
        "document_types": 6,
        "classifications": 4,
        "documents": 5,
        "document_movements": 10,
    }
    repaired = {row["document_id"] for row in report["current_location_repairs"]}
    assert repaired == {1, 3, 4, 5}
    assert seeded.scalar(select(func.count()).select_from(Document)) == 0
    assert seeded.scalar(select(func.count()).select_from(User)) == 0


def test_apply_imports_all_records_and_preserves_identifiers(seeded, legacy_engine):
    report = run_import(legacy_engine, seeded, apply=True)
    seeded.flush()

    assert report["checks"] == {
        "counts_match": True,
        "references_preserved": True,
        "password_hashes_preserved": True,
    }
    assert seeded.scalar(select(func.count()).select_from(User)) == 3
    assert seeded.scalar(select(func.count()).select_from(Document)) == 5
    assert seeded.scalar(select(func.count()).select_from(DocumentMovement)) == 10

    documents = {
        document.id: document
        for document in seeded.execute(select(Document)).scalars()
    }
    assert set(documents) == {1, 2, 3, 4, 5}
    assert documents[1].reference_number == "ADM/LET/2026/00001"
    assert documents[5].reference_number == "IN/1/2026/00005"

    hashes = {
        user.username: user.password_hash
        for user in seeded.execute(select(User)).scalars()
    }
    assert hashes["admin"].startswith("$2b$12$")
    assert hashes["records1"].startswith("$2b$12$")
    assert hashes["hr_officer"].startswith("$2b$12$")


def test_import_repairs_current_department_from_latest_movement(seeded, legacy_engine):
    run_import(legacy_engine, seeded, apply=True)
    seeded.flush()

    departments = _departments(seeded)
    users = _users(seeded)
    documents = {
        document.id: document
        for document in seeded.execute(select(Document)).scalars()
    }

    # Document 1 was forwarded from Records to HR; the legacy row still says Records.
    assert documents[1].owning_department_id == departments["REC"]
    assert documents[1].current_department_id == departments["HR"]
    assert documents[1].current_officer_id == users["hr_officer"]

    # Document 2 has no forwarding movement: no repair.
    assert documents[2].current_department_id == departments["REC"]

    # Documents 3 and 4 were last forwarded to HR and Records respectively.
    assert documents[3].current_department_id == departments["HR"]
    assert documents[4].current_department_id == departments["REC"]

    # Document 5 has three forwards, all from Administration; the latest wins.
    assert documents[5].current_department_id == departments["REC"]
    assert documents[5].current_officer_id == users["records1"]


def test_import_attributes_registration_movements_to_the_document_creator(
    seeded, legacy_engine
):
    run_import(legacy_engine, seeded, apply=True)
    seeded.flush()

    users = _users(seeded)
    movements = {
        movement.id: movement
        for movement in seeded.execute(select(DocumentMovement)).scalars()
    }

    for movement_id in (2, 3, 4, 5):
        assert movements[movement_id].movement_type == "registration"
        assert movements[movement_id].recorded_by == users["records1"]
    for movement_id in (1, 6, 7, 8, 9, 10):
        assert movements[movement_id].movement_type == "forward"

    # The legacy schema had no receipt acknowledgement; the gap is recorded.
    assert "no receipt acknowledgement" in movements[2].remarks
    assert movements[1].action_taken == "Forwarded for HR review"


def test_import_seeds_sequences_above_the_legacy_maximum(seeded, legacy_engine):
    run_import(legacy_engine, seeded, apply=True)
    seeded.flush()

    reference, value = allocate_number(
        seeded,
        "tracking",
        {"direction": "incoming", "dept": "REC", "year": 2026},
    )
    assert value == 6
    assert reference == "IN/REC/2026/00006"


def test_import_writes_an_audit_record(seeded, legacy_engine):
    run_import(legacy_engine, seeded, apply=True)
    seeded.flush()

    entry = seeded.execute(
        select(AuditLog).where(AuditLog.action == "legacy_import")
    ).scalar_one()
    assert entry.changes["location_repairs"] == 4
    assert entry.changes["target_counts"]["documents"] == 5


def test_import_refuses_to_run_twice(seeded, legacy_engine):
    run_import(legacy_engine, seeded, apply=True)
    seeded.flush()
    with pytest.raises(LegacyImportError):
        run_import(legacy_engine, seeded, apply=True)


def test_import_does_not_touch_the_source(seeded, legacy_engine):
    legacy_documents = Table(
        "documents", MetaData(), autoload_with=legacy_engine
    )
    with legacy_engine.connect() as connection:
        before = connection.execute(
            select(func.count()).select_from(legacy_documents)
        ).scalar_one()
    run_import(legacy_engine, seeded, apply=True)
    seeded.flush()
    with legacy_engine.connect() as connection:
        after = connection.execute(
            select(func.count()).select_from(legacy_documents)
        ).scalar_one()
    assert before == after == 5
