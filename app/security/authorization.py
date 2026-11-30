"""Permission, department-scope, clearance and explicit-grant helpers."""

from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.identity import Permission, RolePermission, User
from app.models.records import FileAccessGrant, RecordFile
from app.models.tracking import Document
from app.utils.dates import utcnow


def permission_codes(session: Session, user: User) -> set[str]:
    return set(
        session.execute(
            select(Permission.code)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .where(RolePermission.role_id == user.role_id)
        ).scalars().all()
    )


def has_permission(session: Session, user: User, code: str) -> bool:
    return code in permission_codes(session, user)


def require_permission(session: Session, user: User, code: str) -> None:
    if not has_permission(session, user, code):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Missing permission: {code}",
        )


def is_department_scoped(user: User) -> bool:
    return bool(user.role.department_scoped)


def can_access_department(user: User, department_id: int | None) -> bool:
    if department_id is None:
        return True
    if not is_department_scoped(user):
        return True
    return user.department_id == department_id


def clearance_allows(user: User, classification_rank: int | None) -> bool:
    if classification_rank is None:
        return True
    return user.clearance_level >= classification_rank


def _active_grant(
    session: Session, user: User, record_file: RecordFile, permission: str
) -> bool:
    now = utcnow()
    grants = session.execute(
        select(FileAccessGrant).where(
            FileAccessGrant.record_file_id == record_file.id,
            FileAccessGrant.permission == permission,
            FileAccessGrant.revoked_at.is_(None),
        )
    ).scalars().all()
    for grant in grants:
        if grant.expires_at and grant.expires_at <= now:
            continue
        if grant.user_id == user.id:
            return True
        if grant.role_id == user.role_id:
            return True
    return False


def can_view_record_file(
    session: Session, user: User, record_file: RecordFile
) -> bool:
    # B6/D10: subject identity is historical metadata, never an authorization
    # principal. Deny before permission, clearance, grants, view_all or role-name
    # checks so no later branch can restore subject-self access.
    if (
        record_file.is_personal
        and record_file.subject_user_id is not None
        and record_file.subject_user_id == user.id
    ):
        return False

    if not has_permission(session, user, "records.view"):
        return False
    if not clearance_allows(user, record_file.classification.rank):
        return False

    # Personal files are never visible through department membership alone.
    if record_file.is_personal:
        if _active_grant(session, user, record_file, "view"):
            return True
        return (
            has_permission(session, user, "records.view_all")
            and user.clearance_level >= record_file.classification.rank
            and user.role.name in ("System Administrator", "Records Officer")
        )

    if has_permission(session, user, "records.view_all"):
        return True
    if _active_grant(session, user, record_file, "view"):
        return True
    return can_access_department(user, record_file.department_id)


def can_download_record_file(
    session: Session, user: User, record_file: RecordFile
) -> bool:
    return has_permission(
        session, user, "records.download"
    ) and can_view_record_file(session, user, record_file)


def can_view_document(session: Session, user: User, document: Document) -> bool:
    if not has_permission(session, user, "tracking.view"):
        return False
    if not clearance_allows(user, document.classification.rank):
        return False
    if has_permission(session, user, "tracking.view_all"):
        return True
    return (
        document.created_by == user.id
        or document.responsible_officer_id == user.id
        or document.current_officer_id == user.id
        or can_access_department(user, document.owning_department_id)
    )
