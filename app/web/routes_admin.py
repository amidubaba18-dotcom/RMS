"""Administration and audit web routes for Phase 2."""

from __future__ import annotations

import secrets
from string import Formatter
from typing import Any

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import Settings
from app.db import get_db
from app.models.audit import AuditLog
from app.models.identity import Permission, Role, RolePermission, User
from app.models.organisation import (
    AppSetting,
    Department,
    DocumentType,
    ReferenceFormat,
    SecurityClassification,
)
from app.security.authorization import has_permission
from app.security.passwords import hash_password
from app.security.sessions import revoke_all_sessions
from app.services.audit import record_audit
from app.services.auth import create_password_reset_token
from app.utils.dates import format_datetime, utcnow
from app.web.deps import get_current_session, permission_dependency, require_csrf
from app.web.templating import TEMPLATES

router = APIRouter(prefix="/admin", tags=["administration"])

admin_users = permission_dependency("admin.users")
admin_roles = permission_dependency("admin.roles")
admin_departments = permission_dependency("admin.departments")
admin_reference = permission_dependency("admin.reference")
admin_settings = permission_dependency("admin.settings")
audit_view = permission_dependency("audit.view")

ALLOWED_TEMPLATE_FIELDS = {
    "direction",
    "dept",
    "year",
    "seq",
    "category",
}


def _context(
    request: Request, db: Session, user_session, **extra: Any
) -> dict[str, Any]:
    settings: Settings = request.app.state.settings
    user = user_session.user
    context: dict[str, Any] = {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "csrf_token": user_session.csrf_token,
        "current_username": user.username,
        "can_tracker_view": has_permission(db, user, "tracking.view"),
        "can_filing_view": has_permission(db, user, "filing.view"),
        "can_audit": has_permission(db, user, "audit.view"),
    }
    context.update(extra)
    return context


def _audit(
    request: Request,
    db: Session,
    actor: User,
    action: str,
    entity_type: str,
    entity_id: Any,
    summary: str,
    changes: dict[str, Any] | None = None,
) -> None:
    record_audit(
        db,
        actor_id=actor.id,
        actor_username=actor.username,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        summary=summary,
        changes=changes,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )


@router.get("")
def admin_index(
    request: Request,
    user=Depends(admin_users),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    counts = {
        "users": db.scalar(
            select(func.count()).select_from(User).where(User.is_active.is_(True))
        ),
        "roles": db.scalar(
            select(func.count()).select_from(Role).where(Role.is_active.is_(True))
        ),
        "departments": db.scalar(
            select(func.count())
            .select_from(Department)
            .where(Department.is_active.is_(True))
        ),
        "audit_events": db.scalar(select(func.count()).select_from(AuditLog)),
    }
    context = _context(request, db, user_session, counts=counts, user=user)
    return TEMPLATES.TemplateResponse(request, "admin_index.html", context)


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------


@router.get("/users")
def users_list(
    request: Request,
    user=Depends(admin_users),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    users = db.execute(select(User).order_by(User.id)).scalars().all()
    context = _context(request, db, user_session, users=users, user=user)
    return TEMPLATES.TemplateResponse(request, "admin_users.html", context)


@router.get("/users/new")
def user_new(
    request: Request,
    user=Depends(admin_users),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    context = _context(
        request,
        db,
        user_session,
        target=None,
        roles=db.execute(select(Role).order_by(Role.id)).scalars().all(),
        departments=db.execute(select(Department).order_by(Department.id)).scalars().all(),
        errors=[],
        user=user,
    )
    return TEMPLATES.TemplateResponse(request, "admin_user_form.html", context)


@router.post("/users")
def user_create(
    request: Request,
    username: str = Form(...),
    full_name: str = Form(...),
    email: str = Form(""),
    role_id: int = Form(...),
    department_id: int | None = Form(None),
    clearance_level: int = Form(1),
    issue_reset: bool = Form(False),
    db: Session = Depends(get_db),
    user=Depends(admin_users),
    user_session=Depends(get_current_session),
    _: None = Depends(require_csrf),
):
    username = username.strip()
    errors: list[str] = []
    if not username or not full_name.strip():
        errors.append("Username and full name are required.")
    if not 1 <= clearance_level <= 4:
        errors.append("Clearance must be between 1 and 4.")
    if db.scalar(select(User).where(User.username == username)):
        errors.append("That username is already in use.")
    if email.strip() and db.scalar(select(User).where(User.email == email.strip())):
        errors.append("That email address is already in use.")
    if errors:
        context = _context(
            request,
            db,
            user_session,
            target=None,
            roles=db.execute(select(Role).order_by(Role.id)).scalars().all(),
            departments=db.execute(select(Department).order_by(Department.id)).scalars().all(),
            errors=errors,
            user=user,
        )
        return TEMPLATES.TemplateResponse(request, "admin_user_form.html", context)

    target = User(
        username=username,
        full_name=full_name.strip(),
        email=email.strip() or None,
        role_id=role_id,
        department_id=department_id,
        clearance_level=clearance_level,
        # A random hash makes the account unusable until the reset link is used.
        password_hash=hash_password(secrets.token_urlsafe(24)),
        must_change_password=True,
    )
    db.add(target)
    db.flush()
    _audit(
        request, db, user, "user_created", "user", target.id, f"Created user {username}"
    )
    reset_url = None
    if issue_reset:
        raw = create_password_reset_token(
            db, target, created_by=user, settings=request.app.state.settings
        )
        reset_url = f"/reset/{raw}"
    db.commit()
    context = _context(
        request,
        user_session,
        target=target,
        reset_url=reset_url,
        user=user,
    )
    return TEMPLATES.TemplateResponse(request, "admin_reset_link.html", context)


@router.get("/users/{user_id}/edit")
def user_edit(
    request: Request,
    user_id: int,
    user=Depends(admin_users),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="User not found")
    context = _context(
        request,
        db,
        user_session,
        target=target,
        roles=db.execute(select(Role).order_by(Role.id)).scalars().all(),
        departments=db.execute(select(Department).order_by(Department.id)).scalars().all(),
        errors=[],
        user=user,
    )
    return TEMPLATES.TemplateResponse(request, "admin_user_form.html", context)


@router.post("/users/{user_id}/edit")
def user_update(
    request: Request,
    user_id: int,
    full_name: str = Form(...),
    email: str = Form(""),
    role_id: int = Form(...),
    department_id: int | None = Form(None),
    clearance_level: int = Form(1),
    is_active: bool = Form(False),
    db: Session = Depends(get_db),
    user=Depends(admin_users),
    user_session=Depends(get_current_session),
    _: None = Depends(require_csrf),
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="User not found")
    errors: list[str] = []
    if not 1 <= clearance_level <= 4:
        errors.append("Clearance must be between 1 and 4.")
    if email.strip() and db.scalar(
        select(User).where(User.email == email.strip(), User.id != user_id)
    ):
        errors.append("That email address is already in use.")
    if errors:
        context = _context(
            request,
            db,
            user_session,
            target=target,
            roles=db.execute(select(Role).order_by(Role.id)).scalars().all(),
            departments=db.execute(select(Department).order_by(Department.id)).scalars().all(),
            errors=errors,
            user=user,
        )
        return TEMPLATES.TemplateResponse(request, "admin_user_form.html", context)

    changes: dict[str, Any] = {}
    for field, value in (
        ("full_name", full_name.strip()),
        ("role_id", role_id),
        ("department_id", department_id),
        ("clearance_level", clearance_level),
        ("is_active", is_active),
    ):
        old = getattr(target, field)
        if old != value:
            changes[field] = {"old": old, "new": value}
            setattr(target, field, value)
    if changes and "is_active" in changes and not is_active:
        target.deactivated_at = utcnow()
    if changes:
        revoke_all_sessions(
            db, target.id, reason="account_or_role_changed"
        )
    target.email = email.strip() or None
    _audit(
        request,
        db,
        user,
        "user_updated",
        "user",
        target.id,
        f"Updated user {target.username}",
        changes,
    )
    db.commit()
    return RedirectResponse("/admin/users?updated=1", status_code=303)


@router.post("/users/{user_id}/deactivate")
def user_deactivate(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    user=Depends(admin_users),
    _: None = Depends(require_csrf),
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="User not found")
    target.is_active = False
    target.deactivated_at = utcnow()
    revoke_all_sessions(db, target.id, reason="deactivated")
    _audit(
        request,
        db,
        user,
        "user_deactivated",
        "user",
        target.id,
        f"Deactivated user {target.username}",
    )
    db.commit()
    return RedirectResponse("/admin/users?deactivated=1", status_code=303)


@router.post("/users/{user_id}/reset-link")
def user_reset_link(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    user=Depends(admin_users),
    user_session=Depends(get_current_session),
    _: None = Depends(require_csrf),
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="User not found")
    raw = create_password_reset_token(
        db, target, created_by=user, settings=request.app.state.settings
    )
    revoke_all_sessions(db, target.id, reason="password_reset_requested")
    db.commit()
    context = _context(
        request,
        user_session,
        target=target,
        reset_url=f"/reset/{raw}",
        user=user,
    )
    return TEMPLATES.TemplateResponse(request, "admin_reset_link.html", context)


# ---------------------------------------------------------------------------
# Roles and permissions
# ---------------------------------------------------------------------------


@router.get("/roles")
def roles_list(
    request: Request,
    user=Depends(admin_roles),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    roles = db.execute(select(Role).order_by(Role.id)).scalars().all()
    context = _context(request, db, user_session, roles=roles, user=user)
    return TEMPLATES.TemplateResponse(request, "admin_roles.html", context)


def _permission_groups(
    db: Session, role: Role | None = None
) -> list[dict[str, Any]]:
    permissions = db.execute(select(Permission).order_by(Permission.module, Permission.code)).scalars().all()
    selected: set[int] = set()
    if role is not None:
        selected = {
            rp.permission_id
            for rp in db.execute(
                select(RolePermission).where(RolePermission.role_id == role.id)
            ).scalars()
        }
    groups: dict[str, list[dict[str, Any]]] = {}
    for permission in permissions:
        groups.setdefault(permission.module, []).append(
            {
                "code": permission.code,
                "name": permission.name,
                "checked": permission.id in selected,
            }
        )
    return [
        {"name": name, "items": groups[name]} for name in sorted(groups)
    ]


@router.get("/roles/{role_id}/edit")
def role_edit(
    request: Request,
    role_id: int,
    user=Depends(admin_roles),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    role = db.get(Role, role_id)
    if role is None:
        raise HTTPException(status_code=404, detail="Role not found")
    context = _context(
        request,
        db,
        user_session,
        role=role,
        groups=_permission_groups(db, role),
        user=user,
    )
    return TEMPLATES.TemplateResponse(request, "admin_role_form.html", context)


@router.post("/roles/{role_id}/edit")
def role_update(
    request: Request,
    role_id: int,
    permissions: list[str] = Form(default=[]),
    default_clearance: int = Form(1),
    is_active: bool = Form(False),
    db: Session = Depends(get_db),
    user=Depends(admin_roles),
    _: None = Depends(require_csrf),
):
    role = db.get(Role, role_id)
    if role is None:
        raise HTTPException(status_code=404, detail="Role not found")
    if not 1 <= default_clearance <= 4:
        raise HTTPException(status_code=400, detail="Invalid clearance")

    wanted = set(permissions)
    known_codes = set(db.execute(select(Permission.code)).scalars().all())
    unknown = wanted - known_codes
    if unknown:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown permission codes: {', '.join(sorted(unknown))}",
        )
    current = {
        permission.code
        for permission in db.execute(
            select(Permission)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .where(RolePermission.role_id == role.id)
        ).scalars()
    }
    codes_to_add = wanted - current
    codes_to_remove = current - wanted
    permission_rows = {
        row.code: row
        for row in db.execute(
            select(Permission).where(Permission.code.in_(wanted | current))
        ).scalars()
    }
    for code in codes_to_remove:
        link = db.scalar(
            select(RolePermission).where(
                RolePermission.role_id == role.id,
                RolePermission.permission_id == permission_rows[code].id,
            )
        )
        if link is not None:
            db.delete(link)
    for code in codes_to_add:
        db.add(
            RolePermission(
                role_id=role.id, permission_id=permission_rows[code].id
            )
        )

    clearance_changed = role.default_clearance != default_clearance
    active_changed = role.is_active != is_active
    role.default_clearance = default_clearance
    role.is_active = is_active
    if clearance_changed:
        for member in role.users:
            member.clearance_level = default_clearance
    if codes_to_add or codes_to_remove or clearance_changed or active_changed:
        for member in role.users:
            revoke_all_sessions(db, member.id, reason="role_changed")
    _audit(
        request,
        db,
        user,
        "role_updated",
        "role",
        role.id,
        f"Updated role {role.name}",
        {
            "added": sorted(codes_to_add),
            "removed": sorted(codes_to_remove),
            "clearance_changed": clearance_changed,
            "active_changed": active_changed,
        },
    )
    db.commit()
    return RedirectResponse("/admin/roles?updated=1", status_code=303)


# ---------------------------------------------------------------------------
# Simple reference-data administration
# ---------------------------------------------------------------------------


def _simple_list(
    request: Request,
    db: Session,
    user_session,
    user: User,
    model,
    template: str,
    title: str,
):
    rows = db.execute(select(model).order_by(model.id)).scalars().all()
    context = _context(
        request, db, user_session, rows=rows, title=title, model_name=model.__name__, user=user
    )
    return TEMPLATES.TemplateResponse(request, template, context)


@router.get("/departments")
def departments_list(
    request: Request,
    user=Depends(admin_departments),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    return _simple_list(
        request, db, user_session, user, Department, "admin_departments.html", "Departments"
    )


@router.post("/departments")
def department_create(
    request: Request,
    name: str = Form(...),
    code: str = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
    user=Depends(admin_departments),
    _: None = Depends(require_csrf),
):
    code = code.strip().upper()
    if db.scalar(select(Department).where(Department.code == code)):
        raise HTTPException(status_code=400, detail="Department code already exists")
    row = Department(name=name.strip(), code=code, description=description.strip() or None)
    db.add(row)
    db.flush()
    _audit(request, db, user, "department_created", "department", row.id, f"Created department {name}")
    db.commit()
    return RedirectResponse("/admin/departments?created=1", status_code=303)


@router.post("/departments/{row_id}/update")
def department_update(
    request: Request,
    row_id: int,
    name: str = Form(...),
    code: str = Form(...),
    description: str = Form(""),
    is_active: bool = Form(False),
    db: Session = Depends(get_db),
    user=Depends(admin_departments),
    _: None = Depends(require_csrf),
):
    row = db.get(Department, row_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Department not found")
    row.name = name.strip()
    row.code = code.strip().upper()
    row.description = description.strip() or None
    row.is_active = is_active
    _audit(request, db, user, "department_updated", "department", row.id, f"Updated department {row.name}")
    db.commit()
    return RedirectResponse("/admin/departments?updated=1", status_code=303)


@router.get("/document-types")
def document_types_list(
    request: Request,
    user=Depends(admin_reference),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    return _simple_list(
        request, db, user_session, user, DocumentType, "admin_document_types.html", "Document types"
    )


@router.post("/document-types")
def document_type_create(
    request: Request,
    name: str = Form(...),
    code: str = Form(...),
    db: Session = Depends(get_db),
    user=Depends(admin_reference),
    _: None = Depends(require_csrf),
):
    code = code.strip().upper()
    if db.scalar(select(DocumentType).where(DocumentType.code == code)):
        raise HTTPException(status_code=400, detail="Document type code already exists")
    row = DocumentType(name=name.strip(), code=code)
    db.add(row)
    db.flush()
    _audit(request, db, user, "document_type_created", "document_type", row.id, f"Created document type {name}")
    db.commit()
    return RedirectResponse("/admin/document-types?created=1", status_code=303)


@router.post("/document-types/{row_id}/update")
def document_type_update(
    request: Request,
    row_id: int,
    name: str = Form(...),
    code: str = Form(...),
    is_active: bool = Form(False),
    db: Session = Depends(get_db),
    user=Depends(admin_reference),
    _: None = Depends(require_csrf),
):
    row = db.get(DocumentType, row_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Document type not found")
    row.name = name.strip()
    row.code = code.strip().upper()
    row.is_active = is_active
    _audit(request, db, user, "document_type_updated", "document_type", row.id, f"Updated document type {row.name}")
    db.commit()
    return RedirectResponse("/admin/document-types?updated=1", status_code=303)


@router.get("/classifications")
def classifications_list(
    request: Request,
    user=Depends(admin_reference),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    return _simple_list(
        request, db, user_session, user, SecurityClassification, "admin_classifications.html", "Security classifications"
    )


@router.post("/classifications")
def classification_create(
    request: Request,
    name: str = Form(...),
    code: str = Form(...),
    rank: int = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
    user=Depends(admin_reference),
    _: None = Depends(require_csrf),
):
    if not 1 <= rank <= 4:
        raise HTTPException(status_code=400, detail="Rank must be between 1 and 4")
    code = code.strip().upper()
    if db.scalar(select(SecurityClassification).where(SecurityClassification.rank == rank)):
        raise HTTPException(status_code=400, detail="That rank already exists")
    row = SecurityClassification(
        name=name.strip(), code=code, rank=rank, description=description.strip() or None
    )
    db.add(row)
    db.flush()
    _audit(request, db, user, "classification_created", "security_classification", row.id, f"Created classification {name}")
    db.commit()
    return RedirectResponse("/admin/classifications?created=1", status_code=303)


@router.post("/classifications/{row_id}/update")
def classification_update(
    request: Request,
    row_id: int,
    name: str = Form(...),
    code: str = Form(...),
    rank: int = Form(...),
    description: str = Form(""),
    is_active: bool = Form(False),
    db: Session = Depends(get_db),
    user=Depends(admin_reference),
    _: None = Depends(require_csrf),
):
    row = db.get(SecurityClassification, row_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Classification not found")
    if not 1 <= rank <= 4:
        raise HTTPException(status_code=400, detail="Rank must be between 1 and 4")
    clash = db.scalar(
        select(SecurityClassification).where(
            SecurityClassification.rank == rank,
            SecurityClassification.id != row_id,
        )
    )
    if clash:
        raise HTTPException(status_code=400, detail="That rank already exists")
    row.name = name.strip()
    row.code = code.strip().upper()
    row.rank = rank
    row.description = description.strip() or None
    row.is_active = is_active
    _audit(request, db, user, "classification_updated", "security_classification", row.id, f"Updated classification {row.name}")
    db.commit()
    return RedirectResponse("/admin/classifications?updated=1", status_code=303)


@router.get("/reference-formats")
def reference_formats_list(
    request: Request,
    user=Depends(admin_reference),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    rows = db.execute(select(ReferenceFormat).order_by(ReferenceFormat.id)).scalars().all()
    context = _context(request, db, user_session, rows=rows, user=user)
    return TEMPLATES.TemplateResponse(request, "admin_reference_formats.html", context)


def _validate_template(template: str) -> list[str]:
    errors: list[str] = []
    fields = {
        field for _, field, _, _ in Formatter().parse(template) if field
    }
    unknown = fields - ALLOWED_TEMPLATE_FIELDS
    if unknown:
        errors.append(f"Unknown placeholders: {', '.join(sorted(unknown))}")
    if "{seq}" not in template:
        errors.append("Template must contain {seq}.")
    return errors


@router.post("/reference-formats/{row_id}/update")
def reference_format_update(
    request: Request,
    row_id: int,
    template: str = Form(...),
    padding: int = Form(5),
    reset_yearly: bool = Form(False),
    is_active: bool = Form(False),
    db: Session = Depends(get_db),
    user=Depends(admin_reference),
    _: None = Depends(require_csrf),
):
    row = db.get(ReferenceFormat, row_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Reference format not found")
    errors = _validate_template(template)
    if not 1 <= padding <= 10:
        errors.append("Padding must be between 1 and 10.")
    if errors:
        raise HTTPException(status_code=400, detail="; ".join(errors))
    row.template = template
    row.padding = padding
    row.reset_yearly = reset_yearly
    row.is_active = is_active
    _audit(request, db, user, "reference_format_updated", "reference_format", row.id, f"Updated format {row.code}")
    db.commit()
    return RedirectResponse("/admin/reference-formats?updated=1", status_code=303)


@router.get("/settings")
def settings_list(
    request: Request,
    user=Depends(admin_settings),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    rows = db.execute(select(AppSetting).order_by(AppSetting.key)).scalars().all()
    context = _context(request, db, user_session, rows=rows, user=user)
    return TEMPLATES.TemplateResponse(request, "admin_settings.html", context)


@router.post("/settings")
async def settings_update(
    request: Request,
    db: Session = Depends(get_db),
    user=Depends(admin_settings),
    user_session=Depends(get_current_session),
    _: None = Depends(require_csrf),
):
    form = await request.form()
    changes: dict[str, Any] = {}
    for key, raw_value in form.items():
        if key == "csrf_token":
            continue
        setting = db.get(AppSetting, key)
        if setting is None:
            continue
        value = raw_value.strip()
        if setting.value_type == "int":
            try:
                int(value)
            except ValueError:
                raise HTTPException(status_code=400, detail=f"{key} must be an integer")
        if setting.value != value:
            changes[key] = {"old": setting.value, "new": value}
            setting.value = value
    _audit(request, db, user, "settings_updated", "app_setting", None, "Updated application settings", changes)
    db.commit()
    return RedirectResponse("/admin/settings?updated=1", status_code=303)


# ---------------------------------------------------------------------------
# Audit viewer
# ---------------------------------------------------------------------------


@router.get("/audit")
def audit_list(
    request: Request,
    action: str | None = None,
    actor: str | None = None,
    user=Depends(audit_view),
    user_session=Depends(get_current_session),
    db: Session = Depends(get_db),
):
    query = select(AuditLog).order_by(AuditLog.id.desc()).limit(200)
    if action:
        query = query.where(AuditLog.action.like(f"%{action}%"))
    if actor:
        query = query.where(AuditLog.actor_username.like(f"%{actor}%"))
    rows = db.execute(query).scalars().all()
    context = _context(
        request,
        db,
        user_session,
        rows=rows,
        action=action or "",
        actor=actor or "",
        format_datetime=format_datetime,
        user=user,
    )
    return TEMPLATES.TemplateResponse(request, "admin_audit.html", context)
