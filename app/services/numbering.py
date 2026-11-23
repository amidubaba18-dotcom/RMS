"""Configurable, transaction-safe reference numbering."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from zoneinfo import ZoneInfo

from app.models.organisation import NumberSequence, ReferenceFormat

ALLOWED_PLACEHOLDERS = {"direction", "dept", "type", "category", "year", "seq"}
DIRECTION_CODES = {"incoming": "IN", "outgoing": "OUT", "in": "IN", "out": "OUT"}


def validate_template(template: str) -> None:
    placeholders = set(re.findall(r"\{([a-zA-Z_]+)\}", template))
    unknown = placeholders - ALLOWED_PLACEHOLDERS
    if unknown:
        raise ValueError(f"Unknown template placeholders: {', '.join(sorted(unknown))}")
    if "seq" not in placeholders:
        raise ValueError("The template must contain {seq}.")
    if not template.rstrip().endswith("{seq}"):
        raise ValueError("The {seq} placeholder must be at the end of the template.")


def _values(
    template: str,
    context: dict[str, Any],
    *,
    seq: int | None,
    padding: int,
    timezone_name: str,
) -> dict[str, str]:
    validate_template(template)
    values: dict[str, str] = {}
    for key in ALLOWED_PLACEHOLDERS:
        if key == "seq":
            values[key] = "" if seq is None else str(seq).zfill(padding)
        else:
            raw = context.get(key, "")
            values[key] = "" if raw is None else str(raw)
    direction = values["direction"].lower()
    if direction in DIRECTION_CODES:
        values["direction"] = DIRECTION_CODES[direction]
    if not values["year"]:
        values["year"] = str(datetime.now(ZoneInfo(timezone_name)).year)
    return values


def render_scope_key(
    template: str,
    context: dict[str, Any],
    *,
    timezone_name: str = "Africa/Accra",
) -> str:
    values = _values(template, context, seq=None, padding=5, timezone_name=timezone_name)
    rendered = template.format(**values)
    return re.sub(r"[-/_. ]+$", "", rendered)


def render_reference(
    template: str,
    context: dict[str, Any],
    seq: int,
    *,
    padding: int = 5,
    timezone_name: str = "Africa/Accra",
) -> str:
    values = _values(
        template, context, seq=seq, padding=padding, timezone_name=timezone_name
    )
    return template.format(**values)


def parse_sequence_suffix(reference: str) -> int | None:
    match = re.search(r"(\d+)\s*$", reference or "")
    return int(match.group(1)) if match else None


def parse_reference_year(reference: str) -> int | None:
    match = re.search(r"(20\d{2})", reference or "")
    return int(match.group(1)) if match else None


def _get_format(session: Session, format_code: str) -> ReferenceFormat:
    reference_format = session.execute(
        select(ReferenceFormat).where(
            ReferenceFormat.code == format_code,
            ReferenceFormat.is_active.is_(True),
        )
    ).scalar_one_or_none()
    if reference_format is None:
        raise ValueError(f"Active reference format '{format_code}' was not found.")
    validate_template(reference_format.template)
    return reference_format


def allocate_number(
    session: Session,
    format_code: str,
    context: dict[str, Any],
    *,
    timezone_name: str = "Africa/Accra",
) -> tuple[str, int]:
    """Allocate the next reference number inside the caller's transaction.

    The sequence row is locked with ``SELECT ... FOR UPDATE``. The lock is held
    until the caller commits, so concurrent registrations cannot reuse a number.
    """
    reference_format = _get_format(session, format_code)
    values = _values(
        reference_format.template,
        context,
        seq=None,
        padding=reference_format.padding,
        timezone_name=timezone_name,
    )
    year = int(values["year"])
    scope_key = render_scope_key(
        reference_format.template, context, timezone_name=timezone_name
    )
    predicate = (
        NumberSequence.format_id == reference_format.id,
        NumberSequence.year == year,
        NumberSequence.scope_key == scope_key,
    )
    sequence = session.execute(
        select(NumberSequence).where(*predicate).with_for_update()
    ).scalar_one_or_none()

    if sequence is None:
        try:
            with session.begin_nested():
                sequence = NumberSequence(
                    format_id=reference_format.id,
                    year=year,
                    scope_key=scope_key,
                    next_value=1,
                )
                session.add(sequence)
                session.flush()
        except IntegrityError:
            sequence = session.execute(
                select(NumberSequence).where(*predicate).with_for_update()
            ).scalar_one()

    value = sequence.next_value
    sequence.next_value = value + 1
    session.flush()

    reference = render_reference(
        reference_format.template,
        context,
        value,
        padding=reference_format.padding,
        timezone_name=timezone_name,
    )
    return reference, value


def seed_sequence(
    session: Session,
    format_code: str,
    context: dict[str, Any],
    next_value: int,
    *,
    timezone_name: str = "Africa/Accra",
) -> None:
    """Seed or raise a sequence floor without ever lowering it."""
    if next_value < 1:
        return
    reference_format = _get_format(session, format_code)
    values = _values(
        reference_format.template,
        context,
        seq=None,
        padding=reference_format.padding,
        timezone_name=timezone_name,
    )
    year = int(values["year"])
    scope_key = render_scope_key(
        reference_format.template, context, timezone_name=timezone_name
    )
    predicate = (
        NumberSequence.format_id == reference_format.id,
        NumberSequence.year == year,
        NumberSequence.scope_key == scope_key,
    )
    sequence = session.execute(
        select(NumberSequence).where(*predicate).with_for_update()
    ).scalar_one_or_none()
    if sequence is None:
        try:
            with session.begin_nested():
                session.add(
                    NumberSequence(
                        format_id=reference_format.id,
                        year=year,
                        scope_key=scope_key,
                        next_value=next_value,
                    )
                )
                session.flush()
        except IntegrityError:
            sequence = session.execute(
                select(NumberSequence).where(*predicate).with_for_update()
            ).scalar_one()
            if sequence.next_value < next_value:
                sequence.next_value = next_value
    elif sequence.next_value < next_value:
        sequence.next_value = next_value
        session.flush()
