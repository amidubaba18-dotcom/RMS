"""Home and dashboard routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.config import Settings
from app.db import get_db
from app.models.audit import AuditLog
from app.models.identity import User
from app.models.organisation import SecurityClassification
from app.models.records import RecordFile
from app.models.tracking import Document, DocumentMovement
from app.security.authorization import (
    can_view_document,
    has_permission,
    is_department_scoped,
    permission_codes,
)
from app.utils.dates import format_datetime
from app.web.deps import (
    get_current_session,
    get_current_user,
    permission_dependency,
)
from app.web.templating import TEMPLATES

router = APIRouter()
require_tracker_view = permission_dependency("tracking.view")

_TRACKER_ACTIONS = (
    {
        "key": "new-document",
        "title": "New Document",
        "description": (
            "Register a new document and automatically generate its unique "
            "tracking reference."
        ),
        "icon": "+",
    },
    {
        "key": "incoming-document",
        "title": "Incoming Document",
        "description": (
            "Find and receive documents dispatched or tracked to the user's "
            "department."
        ),
        "icon": "\u2193",
    },
    {
        "key": "dispatch-document",
        "title": "Dispatch Document",
        "description": (
            "Find a registered document and initiate dispatch to its "
            "destination department."
        ),
        "icon": "\u2191",
    },
    {
        "key": "recall-document",
        "title": "Recall Document",
        "description": (
            "Locate previously dispatched documents and initiate or manage "
            "recall."
        ),
        "icon": "\u21bb",
    },
)

_MOVEMENT_LABELS = {
    "registration": "Document registered",
    "forward": "Forwarded",
    "return": "Returned",
    "recall": "Recall initiated",
    "reassignment": "Reassigned",
    "completion": "Completed",
    "note": "Note added",
    "closure": "Closed",
}

_RECENT_ACTIVITY_SCAN_LIMIT = 50
_RECENT_ACTIVITY_DISPLAY_LIMIT = 5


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
    if personal_column is not None:
        if not has_permission(db, user, "records.view_all"):
            # B6/D10: subject identity is not an authorization principal, so
            # non-view_all users do not count personal files through department
            # membership or through being the recorded subject.
            query = query.where(personal_column.is_(False))
        elif subject_column is not None:
            # B6/D10 applies even to view_all users: never disclose the current
            # user's own personal file through a count. NULL subject IDs are
            # not subject-self matches and remain eligible under view_all.
            query = query.where(
                or_(
                    personal_column.is_(False),
                    subject_column.is_(None),
                    subject_column != user.id,
                )
            )
    return db.scalar(query) or 0


def _department_label(department) -> str | None:
    if department is None:
        return None
    return f"{department.name} ({department.code})"


def _activity_counterpart(movement: DocumentMovement, document: Document) -> str:
    from_label = _department_label(movement.from_department)
    to_label = _department_label(movement.to_department)
    if from_label and to_label:
        return f"{from_label} → {to_label}"
    if to_label:
        return f"To {to_label}"
    if from_label:
        return f"From {from_label}"
    return _department_label(document.current_department) or "—"


def _recent_tracking_activity(
    db: Session, user: User, timezone_name: str
) -> list[dict[str, str]]:
    """Build recent activity from documents the user is already authorized to view."""
    statement = (
        select(DocumentMovement)
        .join(Document, DocumentMovement.document_id == Document.id)
        .join(SecurityClassification, Document.classification_id == SecurityClassification.id)
        .where(SecurityClassification.rank <= user.clearance_level)
        .options(
            joinedload(DocumentMovement.document).joinedload(Document.classification),
            joinedload(DocumentMovement.document).joinedload(
                Document.current_department
            ),
            joinedload(DocumentMovement.from_department),
            joinedload(DocumentMovement.to_department),
        )
        .order_by(DocumentMovement.occurred_at.desc(), DocumentMovement.id.desc())
        .limit(_RECENT_ACTIVITY_SCAN_LIMIT)
    )
    if is_department_scoped(user) and not has_permission(db, user, "tracking.view_all"):
        # Mirror can_view_document's ownership/scope predicates in SQL so a
        # department-scoped user does not miss authorized rows behind newer
        # activity they cannot view. can_view_document remains the final check.
        statement = statement.where(
            or_(
                Document.created_by == user.id,
                Document.responsible_officer_id == user.id,
                Document.current_officer_id == user.id,
                Document.owning_department_id == user.department_id,
            )
        )

    activity: list[dict[str, str]] = []
    for movement in db.scalars(statement).all():
        document = movement.document
        if not can_view_document(db, user, document):
            continue
        label = _MOVEMENT_LABELS.get(
            movement.movement_type,
            movement.movement_type.replace("_", " ").title(),
        )
        if movement.action_taken:
            label = f"{label}: {movement.action_taken}"
        activity.append(
            {
                "timestamp": format_datetime(movement.occurred_at, timezone_name),
                "datetime_iso": movement.occurred_at.isoformat(),
                "reference": document.reference_number,
                "activity": label,
                "counterpart": _activity_counterpart(movement, document),
                "status": document.status.replace("_", " ").title(),
            }
        )
        if len(activity) >= _RECENT_ACTIVITY_DISPLAY_LIMIT:
            break
    return activity


def _tracker_department_context(user: User) -> str:
    label = _department_label(user.department)
    if label:
        return label
    return "Organisation-wide"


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
        can_tracker_view="tracking.view" in codes,
        can_audit="audit.view" in codes,
        can_filing_view="filing.view" in codes,
    )
    return TEMPLATES.TemplateResponse(request, "dashboard.html", context)


@router.get("/tracker")
@router.get("/tracker/")
def tracker_dashboard(
    request: Request,
    user: User = Depends(require_tracker_view),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    """Tracker home: action navigation and authorized recent tracking activity."""
    codes = permission_codes(db, user)
    settings: Settings = request.app.state.settings
    actions = [
        {
            **action,
            # No destination workflow route exists yet. A link would be an
            # unapproved substitute, so availability is reported honestly.
            "href": None,
            "status": "Destination workflow not yet available",
        }
        for action in _TRACKER_ACTIONS
    ]
    context = _context(
        request,
        actions=actions,
        recent_activity=_recent_tracking_activity(
            db, user, settings.timezone
        ),
        department_context=_tracker_department_context(user),
        username=user.username,
        full_name=user.full_name,
        role=user.role.name,
        csrf_token=user_session.csrf_token,
        current_username=user.username,
        can_tracker_view=True,
        can_audit="audit.view" in codes,
        can_filing_view="filing.view" in codes,
    )
    return TEMPLATES.TemplateResponse(request, "tracker/dashboard.html", context)
