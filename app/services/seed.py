"""Idempotent reference-data seeding."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.archive import ArchiveCategory, ArchiveLocation
from app.models.identity import Permission, Role, RolePermission
from app.models.organisation import (
    AppSetting,
    Department,
    DocumentType,
    ReferenceFormat,
    SecurityClassification,
)
from app.models.records import RecordCategory


@dataclass(frozen=True)
class PermissionSeed:
    code: str
    name: str
    module: str
    description: str = ""


PERMISSIONS: tuple[PermissionSeed, ...] = (
    PermissionSeed("tracking.view", "View tracked documents", "Tracking"),
    PermissionSeed("tracking.create", "Register tracked documents", "Tracking"),
    PermissionSeed("tracking.forward", "Forward tracked documents", "Tracking"),
    PermissionSeed("tracking.receive", "Acknowledge receipt", "Tracking"),
    PermissionSeed("tracking.complete", "Complete action on a document", "Tracking"),
    PermissionSeed("tracking.close", "Close a tracked document", "Tracking"),
    PermissionSeed("tracking.cancel", "Cancel a tracked document", "Tracking"),
    PermissionSeed("tracking.attach", "Attach files to a tracked document", "Tracking"),
    PermissionSeed("tracking.manage", "Edit tracked document metadata", "Tracking"),
    PermissionSeed("tracking.view_all", "View all departments' tracked documents", "Tracking"),
    PermissionSeed("records.view", "View record files", "Records"),
    PermissionSeed("records.create", "Create record files and documents", "Records"),
    PermissionSeed("records.manage", "Edit and organise record files", "Records"),
    PermissionSeed("records.upload", "Upload record documents", "Records"),
    PermissionSeed("records.download", "Download record documents", "Records"),
    PermissionSeed("records.version", "Replace and view document versions", "Records"),
    PermissionSeed("records.grant_access", "Grant file access", "Records"),
    PermissionSeed("records.view_all", "View all departments' record files", "Records"),
    PermissionSeed("archive.view", "View archived records", "Archive"),
    PermissionSeed("archive.transfer", "Transfer records to archive", "Archive"),
    PermissionSeed("archive.retrieve", "Retrieve and return archived records", "Archive"),
    PermissionSeed("archive.dispose", "Approve or execute disposal", "Archive"),
    PermissionSeed("archive.manage", "Manage archive categories and locations", "Archive"),
    PermissionSeed("archive.view_all", "View all departments' archived records", "Archive"),
    PermissionSeed("search.global", "Use global search", "Search"),
    PermissionSeed("reports.export", "Export Excel reports", "Reports"),
    PermissionSeed("admin.users", "Manage users", "Administration"),
    PermissionSeed("admin.roles", "Manage roles and permissions", "Administration"),
    PermissionSeed("admin.departments", "Manage departments", "Administration"),
    PermissionSeed("admin.reference", "Manage reference formats", "Administration"),
    PermissionSeed("admin.settings", "Manage application settings", "Administration"),
    PermissionSeed("admin.backup", "Create and download backups", "Administration"),
    PermissionSeed("admin.restore", "Restore backups", "Administration"),
    PermissionSeed("audit.view", "View the audit log", "Audit"),
    # Filing module (Phase 1 foundation). Restricted to Records Officer for now;
    # departmental/management/auditor filing access is deferred until workspace-
    # aware authorization is explicitly designed and approved.
    PermissionSeed("filing.view", "View filing module", "Filing"),
    PermissionSeed("filing.manage", "Manage filing workflows", "Filing"),
)

ROLES = (
    ("System Administrator", "Full system administration.", False, 4, True),
    ("Records Officer", "Manages tracking, records and archives.", False, 3, True),
    ("Department Officer", "Works within their own department.", True, 2, True),
    ("Management", "Read-only oversight and reports.", False, 3, True),
    ("Auditor", "Read-only access to records and audit logs.", False, 4, True),
)

_TRACKING_CODES = tuple(item.code for item in PERMISSIONS if item.module == "Tracking")
_RECORDS_CODES = tuple(item.code for item in PERMISSIONS if item.module == "Records")
_ARCHIVE_CODES = tuple(item.code for item in PERMISSIONS if item.module == "Archive")

# Approved by the user on 23 November 2026. These are the exact built-in role
# sets; administrators may create additional roles with custom permissions.
ROLE_PERMISSIONS: dict[str, tuple[str, ...]] = {
    "System Administrator": tuple(item.code for item in PERMISSIONS),
    "Records Officer": (
        _TRACKING_CODES
        + _RECORDS_CODES
        + _ARCHIVE_CODES
        + ("search.global", "reports.export", "audit.view", "filing.view", "filing.manage")
    ),
    "Department Officer": (
        "tracking.view",
        "tracking.create",
        "tracking.forward",
        "tracking.receive",
        "tracking.complete",
        "tracking.close",
        "tracking.cancel",
        "tracking.attach",
        "tracking.manage",
        "records.view",
        "records.create",
        "records.manage",
        "records.upload",
        "records.download",
        "records.version",
        "archive.view",
    ),
    "Management": (
        "tracking.view",
        "tracking.view_all",
        "records.view",
        "records.view_all",
        "records.download",
        "archive.view",
        "archive.view_all",
        "search.global",
        "reports.export",
    ),
    "Auditor": (
        "tracking.view",
        "tracking.view_all",
        "records.view",
        "records.view_all",
        "records.download",
        "archive.view",
        "archive.view_all",
        "search.global",
        "reports.export",
        "audit.view",
    ),
}

CLASSIFICATIONS = (
    ("Public", "PUB", 1, "Information that may be shared openly."),
    ("Internal", "INT", 2, "Routine internal information."),
    ("Confidential", "CONF", 3, "Sensitive organisational information."),
    ("Restricted", "RES", 4, "Highly restricted personal or confidential information."),
)

DEPARTMENTS = (
    ("Administration", "ADM", "General administration and management"),
    ("Human Resources", "HR", "Staffing, welfare and personnel records"),
    ("Records Section", "REC", "Central registry and correspondence tracking"),
    ("Finance", "FIN", "Accounts, payroll and budgeting"),
    ("IT Support", "IT", "Technology and network infrastructure"),
)

DOCUMENT_TYPES = (
    ("Letter", "LET"),
    ("Memo", "MEMO"),
    ("Circular", "CIRC"),
    ("Report", "REP"),
    ("Application", "APP"),
    ("Contract", "CONT"),
)

ROOT_CATEGORIES = (
    ("Personal Files", "PF", "Restricted", 84, True, 10),
    ("Subject Files", "SF", "Internal", 60, False, 20),
    ("Administrative Files", "ADM", "Internal", 60, False, 30),
    ("Financial Files", "FIN", "Confidential", 84, False, 40),
    ("Confidential Files", "CONF", "Restricted", 84, False, 50),
    ("General Correspondence", "GEN", "Internal", 36, False, 60),
    ("Other", "OTH", "Internal", 60, False, 70),
)

REFERENCE_FORMATS = (
    ("tracking", "Tracking reference", "{direction}/{dept}/{year}/{seq}", 5, True),
    ("record_file", "Record file number", "{category}/{year}/{seq}", 5, True),
    ("archive_transfer", "Archive transfer number", "ARC/{year}/{seq}", 5, True),
)

APP_SETTINGS = (
    ("organisation_name", "Organisation Records Management System", "string", "Displayed in the application header."),
    ("timezone", "Africa/Accra", "string", "Timezone used for display and date-based calculations."),
    ("session_idle_minutes", "30", "int", "Idle session timeout in minutes."),
    ("session_absolute_hours", "12", "int", "Maximum session lifetime in hours."),
    ("max_upload_mb", "25", "int", "Maximum upload size in megabytes."),
    ("allowed_extensions", "pdf,png,jpg,jpeg,webp,docx,xlsx,csv,txt", "string", "Comma-separated upload allowlist."),
    ("login_max_attempts", "5", "int", "Failed login attempts before lockout."),
    ("login_lockout_minutes", "15", "int", "Lockout duration in minutes."),
    ("password_min_length", "10", "int", "Minimum password length."),
    ("overdue_grace_days", "0", "int", "Grace period before a due document is overdue."),
    ("backup_retention_days", "90", "int", "Backup retention in days."),
    ("records_default_retention_months", "60", "int", "Fallback retention period for record files."),
)

ARCHIVE_CATEGORIES = (
    ("Personnel Archives", "PERS", "Archived personnel and personal files."),
    ("Financial Archives", "FIN", "Archived financial records."),
    ("Administrative Archives", "ADM", "Archived administrative records."),
    ("Subject Archives", "SUB", "Archived subject files."),
    ("Confidential Archives", "CONF", "Archived confidential and restricted records."),
)

ARCHIVE_LOCATIONS = (
    ("Main Archive Room", "MAIN", "Head Office", "Archive Room 1", "A1", "Cabinet 1"),
)


def _get_or_create(session: Session, model, defaults: dict | None = None, **filters):
    instance = session.execute(select(model).filter_by(**filters)).scalar_one_or_none()
    if instance is None:
        instance = model(**filters, **(defaults or {}))
        session.add(instance)
        session.flush()
    return instance


def seed_reference_data(session: Session) -> dict[str, int]:
    """Insert missing reference data without overwriting administrator changes."""
    counts = {
        "permissions": 0,
        "roles": 0,
        "role_permissions": 0,
        "classifications": 0,
        "departments": 0,
        "document_types": 0,
        "record_categories": 0,
        "reference_formats": 0,
        "app_settings": 0,
        "archive_categories": 0,
        "archive_locations": 0,
    }

    permissions: dict[str, Permission] = {}
    for item in PERMISSIONS:
        existing = session.execute(
            select(Permission).where(Permission.code == item.code)
        ).scalar_one_or_none()
        if existing is None:
            existing = Permission(
                code=item.code,
                name=item.name,
                module=item.module,
                description=item.description,
            )
            session.add(existing)
            counts["permissions"] += 1
        permissions[item.code] = existing
    session.flush()

    roles: dict[str, Role] = {}
    for name, description, department_scoped, default_clearance, is_system in ROLES:
        role = session.execute(select(Role).where(Role.name == name)).scalar_one_or_none()
        if role is None:
            role = Role(
                name=name,
                description=description,
                department_scoped=department_scoped,
                default_clearance=default_clearance,
                is_system=is_system,
                is_active=True,
            )
            session.add(role)
            counts["roles"] += 1
        else:
            role.default_clearance = default_clearance
        roles[name] = role
    session.flush()

    # Apply the approved built-in role matrix idempotently. Extra links are
    # removed so built-in roles always match the approved set; custom roles are
    # not touched.
    for role_name, permission_codes in ROLE_PERMISSIONS.items():
        role = roles[role_name]
        desired_ids = {permissions[code].id for code in permission_codes}
        existing_links = session.execute(
            select(RolePermission).where(RolePermission.role_id == role.id)
        ).scalars().all()
        existing_ids = {link.permission_id for link in existing_links}
        for permission_id in existing_ids - desired_ids:
            session.execute(
                delete(RolePermission).where(
                    RolePermission.role_id == role.id,
                    RolePermission.permission_id == permission_id,
                )
            )
        for permission_id in desired_ids - existing_ids:
            session.add(
                RolePermission(role_id=role.id, permission_id=permission_id)
            )
            counts["role_permissions"] += 1
    session.flush()

    classification_ids: dict[str, int] = {}
    for name, code, rank, description in CLASSIFICATIONS:
        classification = session.execute(
            select(SecurityClassification).where(SecurityClassification.name == name)
        ).scalar_one_or_none()
        if classification is None:
            classification = SecurityClassification(
                name=name, code=code, rank=rank, description=description, is_active=True
            )
            session.add(classification)
            session.flush()
            counts["classifications"] += 1
        classification_ids[name] = classification.id

    for name, code, description in DEPARTMENTS:
        existing = session.execute(
            select(Department).where(Department.code == code)
        ).scalar_one_or_none()
        if existing is None:
            session.add(
                Department(name=name, code=code, description=description, is_active=True)
            )
            counts["departments"] += 1
    session.flush()

    for name, code in DOCUMENT_TYPES:
        existing = session.execute(
            select(DocumentType).where(DocumentType.name == name)
        ).scalar_one_or_none()
        if existing is None:
            session.add(DocumentType(name=name, code=code, is_active=True))
            counts["document_types"] += 1
    session.flush()

    for name, code, classification_name, retention, is_personal, sort_order in ROOT_CATEGORIES:
        existing = session.execute(
            select(RecordCategory).where(RecordCategory.code == code)
        ).scalar_one_or_none()
        if existing is None:
            session.add(
                RecordCategory(
                    name=name,
                    code=code,
                    default_classification_id=classification_ids[classification_name],
                    default_retention_months=retention,
                    is_personal=is_personal,
                    sort_order=sort_order,
                    is_active=True,
                )
            )
            counts["record_categories"] += 1
    session.flush()

    for code, name, template, padding, reset_yearly in REFERENCE_FORMATS:
        existing = session.execute(
            select(ReferenceFormat).where(ReferenceFormat.code == code)
        ).scalar_one_or_none()
        if existing is None:
            session.add(
                ReferenceFormat(
                    code=code,
                    name=name,
                    template=template,
                    padding=padding,
                    reset_yearly=reset_yearly,
                    is_active=True,
                )
            )
            counts["reference_formats"] += 1
    session.flush()

    for key, value, value_type, description in APP_SETTINGS:
        existing = session.get(AppSetting, key)
        if existing is None:
            session.add(
                AppSetting(
                    key=key,
                    value=value,
                    value_type=value_type,
                    description=description,
                )
            )
            counts["app_settings"] += 1
    session.flush()

    for name, code, description in ARCHIVE_CATEGORIES:
        existing = session.execute(
            select(ArchiveCategory).where(ArchiveCategory.code == code)
        ).scalar_one_or_none()
        if existing is None:
            session.add(
                ArchiveCategory(
                    name=name, code=code, description=description, is_active=True
                )
            )
            counts["archive_categories"] += 1
    session.flush()

    for name, code, building, room, shelf, cabinet in ARCHIVE_LOCATIONS:
        existing = session.execute(
            select(ArchiveLocation).where(ArchiveLocation.code == code)
        ).scalar_one_or_none()
        if existing is None:
            session.add(
                ArchiveLocation(
                    name=name,
                    code=code,
                    building=building,
                    room=room,
                    shelf=shelf,
                    cabinet=cabinet,
                    is_active=True,
                )
            )
            counts["archive_locations"] += 1
    session.flush()

    return counts
