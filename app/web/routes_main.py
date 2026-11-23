"""Home and dashboard routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.config import Settings
from app.db import get_db
from app.models.audit import AuditLog
from app.models.identity import User
from app.models.organisation import SecurityClassification
from app.models.records import RecordFile
from app.models.tracking import Document
from app.security.authorization import (
    has_permission,
    is_department_scoped,
    permission_codes,
)
from app.web.deps import get_current_session, get_current_user
from app.web.templating import TEMPLATES

router = APIRouter()


def _context(request: Request, **extra: Any) -> dict[str, Any]:
    settings: Settings = request.app.state.settings
    context: dict[str, Any] = {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
    }
    context.update(extra)
    return context


def _visible_count(
    db: Session,
    model,
    user: User,
    department_column,
    *,
    personal_column=None,
    subject_column=None,
) -> int:
    """Count only rows the user is permitted to see."""
    query = (
        select(func.count())
        .select_from(model)
        .join(
            SecurityClassification,
            model.classification_id == SecurityClassification.id,
        )
        .where(SecurityClassification.rank <= user.clearance_level)
    )
    if is_department_scoped(user):
        query = query.where(department_column == user.department_id)
    if personal_column is not None and not has_permission(
        db, user, "records.view_all"
    ):
        query = query.where(
            or_(personal_column.is_(False), subject_column == user.id)
        )
    return db.scalar(query) or 0


@router.get("/")
def home(request: Request):
    user = getattr(request.state, "user", None)
    return TEMPLATES.TemplateResponse(
        request,
        "home.html",
        _context(request, signed_in=user is not None),
    )


@router.get("/dashboard")
def dashboard(
    request: Request,
    user: User = Depends(get_current_user),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    codes = permission_codes(db, user)
    cards: list[dict[str, Any]] = []
    if "tracking.view" in codes:
        cards.append(
            {
                "label": "Tracked documents",
                "value": _visible_count(
                    db, Document, user, Document.owning_department_id
                ),
            }
        )
    if "records.view" in codes:
        cards.append(
            {
                "label": "Record files",
                "value": _visible_count(
                    db,
                    RecordFile,
                    user,
                    RecordFile.department_id,
                    personal_column=RecordFile.is_personal,
                    subject_column=RecordFile.subject_user_id,
                ),
            }
        )
    if "audit.view" in codes:
        cards.append(
            {
                "label": "Audit events",
                "value": db.scalar(select(func.count()).select_from(AuditLog)) or 0,
            }
        )
    if "admin.users" in codes:
        cards.append(
            {
                "label": "Active users",
                "value": db.scalar(
                    select(func.count())
                    .select_from(User)
                    .where(User.is_active.is_(True))
                )
                or 0,
            }
        )
    context = _context(
        request,
        cards=cards,
        username=user.username,
        full_name=user.full_name,
        role=user.role.name,
        csrf_token=user_session.csrf_token,
        current_username=user.username,
        can_audit="audit.view" in codes,
    )
    return TEMPLATES.TemplateResponse(request, "dashboard.html", context)
