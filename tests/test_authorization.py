"""Permission, scope, clearance and personal-file access tests."""

from __future__ import annotations

from datetime import date

from sqlalchemy import select

from app.models.identity import Role, User
from app.models.organisation import Department, SecurityClassification
from app.models.records import FileAccessGrant, RecordCategory, RecordFile
from app.security.authorization import (
    can_access_department,
    can_download_record_file,
    can_view_record_file,
    permission_codes,
)
from app.security.passwords import hash_password
from app.utils.dates import utcnow


def _user(db, username: str, role_name: str, department) -> User:
    role = db.scalar(select(Role).where(Role.name == role_name))
    user = User(
        username=username,
        full_name=username.title(),
        password_hash=hash_password("Password123!"),
        role_id=role.id,
        department_id=department.id if department else None,
        clearance_level=role.default_clearance,
    )
    db.add(user)
    db.flush()
    return user


def _record_file(
    db, created_by: User, department, classification, personal=False, *, file_number=None
):
    category = db.scalar(select(RecordCategory).where(RecordCategory.code == "PF"))
    record = RecordFile(
        file_number=file_number or f"TEST-{classification.rank}-{int(personal)}",
        title="Test file",
        category_id=category.id,
        department_id=department.id,
        classification_id=classification.id,
        created_by=created_by.id,
        opening_date=date(2026, 1, 1),
        is_personal=personal,
    )
    db.add(record)
    db.flush()
    return record


def test_approved_role_matches(seeded):
    codes = permission_codes(seeded, _user(seeded, "adminx", "System Administrator", None))
    assert len(codes) == 36
    assert "admin.restore" in codes
    assert "filing.view" in codes
    assert "filing.manage" in codes

    officer = permission_codes(
        seeded, _user(seeded, "officerx", "Department Officer", None)
    )
    assert len(officer) == 16
    assert "tracking.create" in officer
    assert "tracking.view_all" not in officer
    assert "records.grant_access" not in officer
    assert "archive.transfer" not in officer
    assert "filing.view" not in officer
    assert "filing.manage" not in officer


def test_department_scope_and_clearance(seeded):
    admin = _user(seeded, "adminy", "System Administrator", None)
    dept_a = db_dept(seeded, "AAA")
    dept_b = db_dept(seeded, "BBB")
    officer = _user(seeded, "officery", "Department Officer", dept_a)

    assert can_access_department(officer, dept_a.id)
    assert not can_access_department(officer, dept_b.id)
    assert can_access_department(officer, None)
    assert can_access_department(admin, dept_b.id)

    internal = seeded.scalar(
        select(SecurityClassification).where(SecurityClassification.rank == 2)
    )
    confidential = seeded.scalar(
        select(SecurityClassification).where(SecurityClassification.rank == 3)
    )
    internal_file = _record_file(seeded, admin, dept_a, internal)
    confidential_file = _record_file(seeded, admin, dept_a, confidential)

    assert can_view_record_file(seeded, officer, internal_file)
    assert not can_view_record_file(seeded, officer, confidential_file)
    assert can_view_record_file(seeded, admin, confidential_file)


def test_personal_file_denies_subject_self_and_allows_authorized_officers(seeded):
    admin = _user(seeded, "adminz", "System Administrator", None)
    records_officer = _user(seeded, "recz", "Records Officer", None)
    subject = _user(seeded, "subjectz", "Department Officer", None)
    colleague = _user(seeded, "colleaguez", "Department Officer", None)
    dept = db_dept(seeded, "PPP")
    internal = seeded.scalar(
        select(SecurityClassification).where(SecurityClassification.rank == 2)
    )
    personal = _record_file(
        seeded,
        admin,
        dept,
        internal,
        personal=True,
        file_number="TEST-B6-PERSONAL",
    )
    personal.subject_user_id = subject.id
    seeded.flush()

    # Subject identity is historical metadata, never an authorization principal.
    assert not can_view_record_file(seeded, subject, personal)
    assert not can_download_record_file(seeded, subject, personal)

    # Department membership alone never exposes another person's file.
    assert not can_view_record_file(seeded, colleague, personal)
    assert not can_download_record_file(seeded, colleague, personal)

    # Authorized officers may still access other people's personal files.
    assert can_view_record_file(seeded, records_officer, personal)
    assert can_download_record_file(seeded, records_officer, personal)
    assert can_view_record_file(seeded, admin, personal)
    assert can_download_record_file(seeded, admin, personal)

    seeded.add(
        FileAccessGrant(
            record_file_id=personal.id,
            user_id=colleague.id,
            permission="view",
            granted_by=admin.id,
        )
    )
    seeded.add(
        FileAccessGrant(
            record_file_id=personal.id,
            user_id=colleague.id,
            permission="download",
            granted_by=admin.id,
        )
    )
    seeded.flush()
    assert can_view_record_file(seeded, colleague, personal)
    assert can_download_record_file(seeded, colleague, personal)


def test_subject_self_denial_overrides_direct_grant(seeded):
    admin = _user(seeded, "admind", "System Administrator", None)
    subject = _user(seeded, "subjectd", "Department Officer", None)
    dept = db_dept(seeded, "DDD")
    internal = seeded.scalar(
        select(SecurityClassification).where(SecurityClassification.rank == 2)
    )
    personal = _record_file(
        seeded,
        admin,
        dept,
        internal,
        personal=True,
        file_number="TEST-B6-DIRECT",
    )
    personal.subject_user_id = subject.id
    seeded.add(
        FileAccessGrant(
            record_file_id=personal.id,
            user_id=subject.id,
            permission="view",
            granted_by=admin.id,
        )
    )
    seeded.add(
        FileAccessGrant(
            record_file_id=personal.id,
            user_id=subject.id,
            permission="download",
            granted_by=admin.id,
        )
    )
    seeded.flush()

    assert not can_view_record_file(seeded, subject, personal)
    assert not can_download_record_file(seeded, subject, personal)


def test_subject_self_denial_overrides_role_grant(seeded):
    admin = _user(seeded, "adminrg", "System Administrator", None)
    subject = _user(seeded, "subjectrg", "Department Officer", None)
    dept = db_dept(seeded, "RRG")
    internal = seeded.scalar(
        select(SecurityClassification).where(SecurityClassification.rank == 2)
    )
    personal = _record_file(
        seeded,
        admin,
        dept,
        internal,
        personal=True,
        file_number="TEST-B6-ROLE-GRANT",
    )
    personal.subject_user_id = subject.id
    seeded.add(
        FileAccessGrant(
            record_file_id=personal.id,
            role_id=subject.role_id,
            permission="view",
            granted_by=admin.id,
        )
    )
    seeded.add(
        FileAccessGrant(
            record_file_id=personal.id,
            role_id=subject.role_id,
            permission="download",
            granted_by=admin.id,
        )
    )
    seeded.flush()

    assert not can_view_record_file(seeded, subject, personal)
    assert not can_download_record_file(seeded, subject, personal)


def test_subject_self_denial_overrides_view_all_and_privileged_roles(seeded):
    admin = _user(seeded, "adminv", "System Administrator", None)
    dept = db_dept(seeded, "VVV")
    internal = seeded.scalar(
        select(SecurityClassification).where(SecurityClassification.rank == 2)
    )
    cases = (
        ("subjectmgmt", "Management", "TEST-B6-MANAGEMENT"),
        ("subjectrec", "Records Officer", "TEST-B6-RECORDS-OFFICER"),
        ("subjectadmin", "System Administrator", "TEST-B6-SYSADMIN"),
    )
    for username, role_name, file_number in cases:
        subject = _user(seeded, username, role_name, None)
        personal = _record_file(
            seeded,
            admin,
            dept,
            internal,
            personal=True,
            file_number=file_number,
        )
        personal.subject_user_id = subject.id
        seeded.flush()

        assert "records.view_all" in permission_codes(seeded, subject)
        assert "records.download" in permission_codes(seeded, subject)
        assert not can_view_record_file(seeded, subject, personal)
        assert not can_download_record_file(seeded, subject, personal)


def test_clearance_still_applies_to_non_subject_grantees(seeded):
    admin = _user(seeded, "adminr", "System Administrator", None)
    subject = _user(seeded, "subjectr", "Department Officer", None)
    grantee = _user(seeded, "granteer", "Department Officer", None)
    dept = db_dept(seeded, "RRR")
    restricted = seeded.scalar(
        select(SecurityClassification).where(SecurityClassification.rank == 4)
    )
    personal = _record_file(
        seeded,
        admin,
        dept,
        restricted,
        personal=True,
        file_number="TEST-B6-CLEARANCE",
    )
    personal.subject_user_id = subject.id
    seeded.add(
        FileAccessGrant(
            record_file_id=personal.id,
            user_id=grantee.id,
            permission="view",
            granted_by=admin.id,
        )
    )
    seeded.add(
        FileAccessGrant(
            record_file_id=personal.id,
            user_id=grantee.id,
            permission="download",
            granted_by=admin.id,
        )
    )
    seeded.flush()

    # Clearance is still applied to authorized non-subject users.
    assert not can_view_record_file(seeded, grantee, personal)
    assert not can_download_record_file(seeded, grantee, personal)
    assert not can_view_record_file(seeded, subject, personal)
    assert can_view_record_file(seeded, admin, personal)
    assert can_download_record_file(seeded, admin, personal)


def test_expired_grant_is_ignored(seeded):
    admin = _user(seeded, "admine", "System Administrator", None)
    other_dept = db_dept(seeded, "OTH")
    officer = _user(seeded, "usere", "Department Officer", other_dept)
    target_dept = db_dept(seeded, "EEE")
    internal = seeded.scalar(
        select(SecurityClassification).where(SecurityClassification.rank == 2)
    )
    record = _record_file(seeded, admin, target_dept, internal)
    seeded.add(
        FileAccessGrant(
            record_file_id=record.id,
            user_id=officer.id,
            permission="view",
            granted_by=admin.id,
            expires_at=utcnow(),
        )
    )
    seeded.flush()

    assert not can_view_record_file(seeded, officer, record)


def db_dept(db, code: str) -> Department:
    dept = Department(name=f"Dept {code}", code=code)
    db.add(dept)
    db.flush()
    return dept
