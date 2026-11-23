"""Reference-data seeding tests."""

from __future__ import annotations

from sqlalchemy import func, select

from app.models.identity import Permission, Role, RolePermission
from app.models.organisation import (
    AppSetting,
    Department,
    DocumentType,
    ReferenceFormat,
    SecurityClassification,
)
from app.models.records import RecordCategory
from app.services.seed import ROLE_PERMISSIONS, seed_reference_data


def test_seed_creates_reference_data(db):
    counts = seed_reference_data(db)
    assert counts["permissions"] > 0
    assert counts["roles"] == 5
    assert counts["classifications"] == 4
    assert counts["departments"] == 5
    assert counts["record_categories"] == 7
    assert db.scalar(select(func.count()).select_from(Permission)) > 0
    assert db.scalar(select(func.count()).select_from(Department)) == 5
    assert db.scalar(select(func.count()).select_from(DocumentType)) == 6
    assert db.scalar(select(func.count()).select_from(ReferenceFormat)) == 3
    assert db.scalar(select(func.count()).select_from(RecordCategory)) == 7


def test_seed_is_idempotent(db):
    seed_reference_data(db)
    second_run = seed_reference_data(db)
    assert sum(second_run.values()) == 0


def test_admin_role_receives_the_full_permission_catalog(db):
    seed_reference_data(db)
    admin = db.execute(
        select(Role).where(Role.name == "System Administrator")
    ).scalar_one()
    permission_count = db.scalar(select(func.count()).select_from(Permission))
    granted = db.scalar(
        select(func.count())
        .select_from(RolePermission)
        .where(RolePermission.role_id == admin.id)
    )
    assert granted == permission_count


def test_approved_role_matrix_is_applied(db):
    seed_reference_data(db)
    for name, expected_codes in ROLE_PERMISSIONS.items():
        role = db.execute(select(Role).where(Role.name == name)).scalar_one()
        granted = set(
            db.execute(
                select(Permission.code)
                .join(RolePermission, RolePermission.permission_id == Permission.id)
                .where(RolePermission.role_id == role.id)
            ).scalars()
        )
        assert granted == set(expected_codes), name


def test_approved_default_clearances_are_seeded(db):
    seed_reference_data(db)
    clearances = {
        row.name: row.default_clearance
        for row in db.execute(select(Role)).scalars()
    }
    assert clearances == {
        "System Administrator": 4,
        "Records Officer": 3,
        "Department Officer": 2,
        "Management": 3,
        "Auditor": 4,
    }


def test_classification_ranks_are_ordered(db):
    seed_reference_data(db)
    rows = db.execute(
        select(SecurityClassification).order_by(SecurityClassification.rank)
    ).scalars()
    assert [(row.name, row.rank) for row in rows] == [
        ("Public", 1),
        ("Internal", 2),
        ("Confidential", 3),
        ("Restricted", 4),
    ]


def test_operational_settings_are_seeded(db):
    seed_reference_data(db)
    keys = {row.key for row in db.execute(select(AppSetting)).scalars()}
    assert {
        "organisation_name",
        "timezone",
        "session_idle_minutes",
        "max_upload_mb",
        "login_max_attempts",
    } <= keys
