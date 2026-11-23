"""Verified import of the legacy desktop database into the new schema."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Any

from sqlalchemy import MetaData, Table, func, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.models.audit import AuditLog
from app.models.identity import Role, User
from app.models.organisation import Department, DocumentType, SecurityClassification
from app.models.tracking import Document, DocumentMovement
from app.services.numbering import (
    parse_reference_year,
    parse_sequence_suffix,
    seed_sequence,
)
from app.utils.dates import utcnow

LEGACY_TABLES = (
    "roles",
    "departments",
    "users",
    "document_types",
    "classifications",
    "documents",
    "document_movements",
)

CLASSIFICATION_MAP = {
    "Subject File": "Internal",
    "Confidential File": "Confidential",
    "Personal File": "Restricted",
    "Archival Record": "Confidential",
}

STATUS_MAP = {
    "registered": "registered",
    "in_transit": "pending_action",
    "pending_action": "pending_action",
    "acknowledged": "pending_action",
    "completed": "completed",
    "archived": "closed",
}

DOCUMENT_TYPE_CODES = {
    "Letter": "LET",
    "Memo": "MEMO",
    "Circular": "CIRC",
    "Report": "REP",
    "Application": "APP",
    "Contract": "CONT",
}


class LegacyImportError(RuntimeError):
    pass


def _reflect(engine: Engine) -> dict[str, Table]:
    metadata = MetaData()
    return {
        name: Table(name, metadata, autoload_with=engine) for name in LEGACY_TABLES
    }


def collect_source(engine: Engine) -> dict[str, list[dict[str, Any]]]:
    tables = _reflect(engine)
    data: dict[str, list[dict[str, Any]]] = {}
    with engine.connect() as connection:
        for name in LEGACY_TABLES:
            order_by = []
            if name == "documents":
                order_by = [tables[name].c.id]
            elif name == "document_movements":
                order_by = [tables[name].c.moved_at, tables[name].c.id]
            elif name in {"roles", "departments", "users", "document_types", "classifications"}:
                order_by = [tables[name].c.id]
            rows = connection.execute(select(tables[name]).order_by(*order_by)).mappings()
            data[name] = [dict(row) for row in rows]
    return data


def _count(session: Session, model) -> int:
    return int(session.scalar(select(func.count()).select_from(model)) or 0)


def _assert_target_empty(session: Session) -> None:
    counts = {
        "users": _count(session, User),
        "documents": _count(session, Document),
        "document_movements": _count(session, DocumentMovement),
    }
    non_empty = {name: value for name, value in counts.items() if value}
    if non_empty:
        raise LegacyImportError(
            "Target database already contains imported domain rows: "
            + ", ".join(f"{name}={value}" for name, value in non_empty.items())
        )


def _unique_code(session: Session, model, name: str, preferred: str) -> str:
    base = (preferred or name[:8]).upper().replace(" ", "")[:20] or "TYPE"
    candidate = base
    index = 2
    while session.execute(select(model).where(model.code == candidate)).scalar_one_or_none():
        candidate = f"{base[:17]}{index}"
        index += 1
    return candidate


def _target_maps(session: Session) -> dict[str, dict[Any, Any]]:
    roles = {role.name: role for role in session.scalars(select(Role)).all()}
    departments = {d.code: d for d in session.scalars(select(Department)).all()}
    document_types = {t.name: t for t in session.scalars(select(DocumentType)).all()}
    classifications = {
        c.name: c for c in session.scalars(select(SecurityClassification)).all()
    }
    return {
        "roles": roles,
        "departments": departments,
        "document_types": document_types,
        "classifications": classifications,
    }


def _ensure_maps(
    session: Session, source: dict[str, list[dict[str, Any]]], apply: bool
) -> tuple[dict[int, int], dict[int, int], dict[int, int], dict[int, int], dict[str, Any]]:
    maps = _target_maps(session)
    role_map: dict[int, int] = {}
    department_map: dict[int, int] = {}
    type_map: dict[int, int] = {}
    classification_map: dict[int, int] = {}
    created = {"roles": 0, "departments": 0, "document_types": 0}

    for row in source["roles"]:
        target = maps["roles"].get(row["name"])
        if target is None:
            target = Role(
                name=row["name"],
                description=row.get("description"),
                is_system=False,
                department_scoped=row["name"] == "Department Officer",
                is_active=True,
            )
            if apply:
                session.add(target)
                session.flush()
                maps["roles"][row["name"]] = target
            created["roles"] += 1
        if target is not None:
            role_map[row["id"]] = target.id

    for row in source["departments"]:
        target = maps["departments"].get(row["code"])
        if target is None:
            target = Department(
                name=row["name"],
                code=row["code"],
                description=row.get("description"),
                is_active=bool(row.get("is_active", 1)),
            )
            if apply:
                session.add(target)
                session.flush()
                maps["departments"][row["code"]] = target
            created["departments"] += 1
        if target is not None:
            department_map[row["id"]] = target.id

    for row in source["document_types"]:
        target = maps["document_types"].get(row["name"])
        if target is None:
            target = DocumentType(
                name=row["name"],
                code=_unique_code(
                    session, DocumentType, row["name"], DOCUMENT_TYPE_CODES.get(row["name"], "")
                ),
                is_active=bool(row.get("is_active", 1)),
            )
            if apply:
                session.add(target)
                session.flush()
                maps["document_types"][row["name"]] = target
            created["document_types"] += 1
        if target is not None:
            type_map[row["id"]] = target.id

    for row in source["classifications"]:
        mapped_name = CLASSIFICATION_MAP.get(row["name"], "Internal")
        target = maps["classifications"].get(mapped_name)
        if target is None:
            raise LegacyImportError(
                f"Target security classification '{mapped_name}' is missing. Run seed data first."
            )
        classification_map[row["id"]] = target.id

    return role_map, department_map, type_map, classification_map, created


def _latest_movements(
    movements: list[dict[str, Any]]
) -> dict[int, dict[str, Any]]:
    grouped: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for movement in movements:
        grouped[movement["document_id"]].append(movement)
    latest: dict[int, dict[str, Any]] = {}
    for document_id, rows in grouped.items():
        rows.sort(key=lambda item: (item["moved_at"], item["id"]))
        latest[document_id] = rows[-1]
    return latest


def _movement_remarks(movement: dict[str, Any]) -> str:
    remarks = (movement.get("remarks") or "").strip()
    note = "Legacy import: no receipt acknowledgement was recorded."
    if remarks:
        return f"{remarks}\n[{note}]"
    return f"[{note}]"


def _plan_sequences(
    source_documents: list[dict[str, Any]], departments: list[Department]
) -> list[dict[str, Any]]:
    max_by_direction_year: dict[tuple[str, int], int] = {}
    for document in source_documents:
        year = parse_reference_year(document["reference_number"])
        suffix = parse_sequence_suffix(document["reference_number"])
        if year is None or suffix is None:
            continue
        key = (document["direction"], year)
        max_by_direction_year[key] = max(max_by_direction_year.get(key, 0), suffix)

    plan: list[dict[str, Any]] = []
    for (direction, year), maximum in sorted(max_by_direction_year.items()):
        for department in departments:
            plan.append(
                {
                    "direction": direction,
                    "year": year,
                    "dept": department.code,
                    "next_value": maximum + 1,
                }
            )
    return plan


def run_import(
    source_engine: Engine,
    target_session: Session,
    *,
    apply: bool = False,
    timezone_name: str = "Africa/Accra",
) -> dict[str, Any]:
    """Import the legacy tracking database.

    ``apply=False`` performs validation and produces a plan without writing.
    ``apply=True`` writes inside the caller's transaction; the caller commits.
    """
    source = collect_source(source_engine)
    target_session.flush()
    _assert_target_empty(target_session)

    role_map, department_map, type_map, classification_map, created = _ensure_maps(
        target_session, source, apply
    )

    target_departments = target_session.scalars(
        select(Department).where(Department.id.in_(department_map.values()))
    ).all()
    departments_by_id = {department.id: department for department in target_departments}

    # Users
    user_map: dict[int, int] = {}
    users_planned = 0
    for row in source["users"]:
        target = target_session.execute(
            select(User).where(User.username == row["username"])
        ).scalar_one_or_none()
        if target is not None:
            raise LegacyImportError(
                f"Target already has a user named '{row['username']}'. "
                "Import into a fresh records_db_v2 before creating local users."
            )
        users_planned += 1
        if apply:
            imported_role = target_session.get(Role, role_map[row["role_id"]])
            target = User(
                id=row["id"],
                username=row["username"],
                full_name=row["full_name"],
                email=row.get("email") or None,
                password_hash=row["password_hash"],
                role_id=role_map[row["role_id"]],
                department_id=department_map.get(row.get("department_id")),
                clearance_level=imported_role.default_clearance,
                is_active=bool(row.get("is_active", 1)),
                must_change_password=True,
                failed_login_count=0,
                created_at=row["created_at"],
                updated_at=row["created_at"],
            )
            target_session.add(target)
            target_session.flush()
            user_map[row["id"]] = target.id

    latest = _latest_movements(source["document_movements"])
    repairs: list[dict[str, Any]] = []
    documents_planned = 0
    for row in source["documents"]:
        latest_movement = latest.get(row["id"])
        repaired_department_id = (
            latest_movement.get("to_department_id")
            if latest_movement and latest_movement.get("to_department_id")
            else row["department_id"]
        )
        repaired_officer_id = (
            latest_movement.get("to_user_id")
            if latest_movement and latest_movement.get("to_user_id")
            else row.get("responsible_officer_id")
        )
        if repaired_department_id != row["department_id"] or repaired_officer_id != row.get(
            "responsible_officer_id"
        ):
            repairs.append(
                {
                    "document_id": row["id"],
                    "reference_number": row["reference_number"],
                    "stored_department_id": row["department_id"],
                    "repaired_department_id": repaired_department_id,
                    "stored_officer_id": row.get("responsible_officer_id"),
                    "repaired_officer_id": repaired_officer_id,
                }
            )

        documents_planned += 1
        if apply:
            status = STATUS_MAP.get(row.get("status"), "registered")
            document = Document(
                id=row["id"],
                reference_number=row["reference_number"],
                direction=row["direction"],
                title=row["title"],
                subject=None,
                sender=row.get("sender"),
                recipient=row.get("recipient"),
                external_reference=None,
                date_received=row.get("date_received"),
                date_dispatched=row.get("date_dispatched"),
                due_date=row.get("due_date"),
                document_type_id=type_map[row["document_type_id"]],
                classification_id=classification_map[row["classification_id"]],
                owning_department_id=department_map[row["department_id"]],
                current_department_id=department_map[repaired_department_id],
                responsible_officer_id=user_map.get(row.get("responsible_officer_id")),
                current_officer_id=user_map.get(repaired_officer_id),
                custody_state="held",
                priority=row.get("priority") or "normal",
                status=status,
                description=row.get("description"),
                legacy_file_reference=row.get("file_reference"),
                created_by=user_map[row["created_by"]],
                created_at=row["created_at"],
                updated_at=row.get("updated_at") or row["created_at"],
                completed_at=(
                    row.get("updated_at") or row["created_at"]
                    if status == "completed"
                    else None
                ),
                completed_by=(
                    user_map.get(row["created_by"]) if status == "completed" else None
                ),
                row_version=1,
            )
            target_session.add(document)
    if apply:
        target_session.flush()

    document_creators = {
        document["id"]: document["created_by"] for document in source["documents"]
    }
    movements_planned = 0
    for row in source["document_movements"]:
        movements_planned += 1
        if apply:
            movement_type = (
                "registration"
                if (row.get("action_taken") or "").strip().lower()
                == "document registered"
                else "forward"
            )
            # Registration rows have no ``from_user_id``. Attribute them to the
            # officer who created the document instead of another document's owner.
            recorded_by = user_map.get(row.get("from_user_id")) or user_map.get(
                document_creators[row["document_id"]]
            )
            if recorded_by is None:
                raise LegacyImportError(
                    f"Could not determine who recorded movement {row['id']}."
                )
            movement = DocumentMovement(
                id=row["id"],
                document_id=row["document_id"],
                movement_type=movement_type,
                from_department_id=department_map.get(row.get("from_department_id")),
                to_department_id=department_map.get(row.get("to_department_id")),
                from_user_id=user_map.get(row.get("from_user_id")),
                to_user_id=user_map.get(row.get("to_user_id")),
                action_taken=row.get("action_taken"),
                remarks=_movement_remarks(row),
                occurred_at=row["moved_at"],
                recorded_by=recorded_by,
                receipt_required=False,
                created_at=row["moved_at"],
            )
            target_session.add(movement)
    if apply:
        target_session.flush()

    sequence_plan = _plan_sequences(source["documents"], list(departments_by_id.values()))
    if apply:
        for item in sequence_plan:
            seed_sequence(
                target_session,
                "tracking",
                {
                    "direction": item["direction"],
                    "dept": item["dept"],
                    "year": item["year"],
                },
                item["next_value"],
                timezone_name=timezone_name,
            )
        target_session.flush()

    report: dict[str, Any] = {
        "mode": "apply" if apply else "dry-run",
        "source_counts": {
            "roles": len(source["roles"]),
            "departments": len(source["departments"]),
            "users": len(source["users"]),
            "document_types": len(source["document_types"]),
            "classifications": len(source["classifications"]),
            "documents": len(source["documents"]),
            "document_movements": len(source["document_movements"]),
        },
        "planned": {
            "users": users_planned,
            "documents": documents_planned,
            "document_movements": movements_planned,
            "created_lookup_rows": created,
        },
        "classification_mapping": {
            row["name"]: CLASSIFICATION_MAP.get(row["name"], "Internal")
            for row in source["classifications"]
        },
        "current_location_repairs": repairs,
        "sequence_plan": sequence_plan,
    }

    if apply:
        target_counts = {
            "users": _count(target_session, User),
            "documents": _count(target_session, Document),
            "document_movements": _count(target_session, DocumentMovement),
        }
        report["target_counts_after"] = target_counts
        if target_counts["users"] != len(source["users"]):
            raise LegacyImportError("User count verification failed.")
        if target_counts["documents"] != len(source["documents"]):
            raise LegacyImportError("Document count verification failed.")
        if target_counts["document_movements"] != len(source["document_movements"]):
            raise LegacyImportError("Movement count verification failed.")

        # Reference-number and password-hash preservation checks.
        target_documents = {
            row.reference_number
            for row in target_session.scalars(select(Document)).all()
        }
        source_references = {row["reference_number"] for row in source["documents"]}
        if target_documents != source_references:
            raise LegacyImportError("Reference-number preservation check failed.")

        target_hashes = {
            row.username: row.password_hash
            for row in target_session.scalars(select(User)).all()
        }
        for row in source["users"]:
            if target_hashes.get(row["username"]) != row["password_hash"]:
                raise LegacyImportError(
                    f"Password hash preservation failed for {row['username']}."
                )

        report["checks"] = {
            "counts_match": True,
            "references_preserved": True,
            "password_hashes_preserved": True,
        }

        target_session.add(
            AuditLog(
                actor_user_id=None,
                actor_username="system",
                action="legacy_import",
                entity_type="system",
                entity_id="legacy_import",
                summary="Imported legacy desktop database",
                changes={
                    "source_counts": report["source_counts"],
                    "target_counts": target_counts,
                    "location_repairs": len(repairs),
                    "sequence_scopes": len(sequence_plan),
                },
                created_at=utcnow(),
            )
        )
        target_session.flush()

    return report
