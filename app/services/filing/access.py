"""Filing access boundary helpers (Phase 1 application foundation).

This module intentionally contains no database queries and no workspace logic.
Workspace resolution depends on unresolved B1 schema semantics and must not be
implemented in this phase.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.models.identity import User

FILING_VIEW_PERMISSION = "filing.view"
FILING_MANAGE_PERMISSION = "filing.manage"


@dataclass(frozen=True)
class FilingLandingContext:
    """Static landing-page metadata safe to render for any filing viewer."""

    can_manage: bool
    implementation_phase: str
    workspace_scope_note: str
    boundary_notes: tuple[str, ...]


def get_filing_landing_context(
    *, user: User, permission_codes: set[str]
) -> FilingLandingContext:
    # user is accepted for future phase integration (workspace-aware context)
    # but not used now to avoid inventing B1/B2/B3 behavior.
    _ = user
    return FilingLandingContext(
        can_manage=FILING_MANAGE_PERMISSION in permission_codes,
        implementation_phase="Phase 1 — Application Foundation",
        workspace_scope_note=(
            "Workspace-specific filing data is not available in this phase. "
            "Workspace boundaries and ownership semantics will be enforced in "
            "later phases only after approved schema and authorization specs."
        ),
        boundary_notes=(
            "Central Records is managed by authorised Records Officers only.",
            "Departmental filing workspaces must remain isolated.",
            "Departmental users must not access Central Records or another department's workspace.",
            "Records Officers must not gain reciprocal access to departmental workspaces.",
            "Employees must never receive RMS access or personal-file self-service.",
            "System Administrators are not routine records-management users.",
        ),
    )
