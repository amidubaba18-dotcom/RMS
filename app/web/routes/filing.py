"""Filing module routes (Phase 1 application foundation).

Phase 1 provides only a generic landing page and permission boundary. It does
not expose record data, workspace contents, or unresolved B1-B3 behaviour.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.config import Settings
from app.db import get_db
from app.models.identity import User
from app.security.authorization import has_permission, permission_codes
from app.services.filing import get_filing_landing_context
from app.web.deps import get_current_session, permission_dependency
from app.web.templating import TEMPLATES

router = APIRouter(prefix="/filing", tags=["filing"])

require_filing_view = permission_dependency("filing.view")


def _context(request: Request, **extra: Any) -> dict[str, Any]:
    settings: Settings = request.app.state.settings
    context: dict[str, Any] = {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
    }
    context.update(extra)
    return context


@router.get("")
@router.get("/")
def filing_index(
    request: Request,
    user: User = Depends(require_filing_view),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    codes = permission_codes(db, user)
    landing = get_filing_landing_context(user=user, permission_codes=codes)
    context = _context(
        request,
        user=user,
        current_username=user.username,
        full_name=user.full_name,
        role=user.role.name,
        csrf_token=user_session.csrf_token,
        can_tracker_view="tracking.view" in codes,
        can_audit=has_permission(db, user, "audit.view"),
        can_filing_view=True,
        filing=landing,
    )
    return TEMPLATES.TemplateResponse(request, "filing/index.html", context)
