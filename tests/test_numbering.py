"""Reference-number allocation tests."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from app.models.organisation import NumberSequence
from app.services.numbering import (
    allocate_number,
    parse_reference_year,
    parse_sequence_suffix,
    render_reference,
    render_scope_key,
    seed_sequence,
    validate_template,
)


def test_allocate_number_is_sequential_per_department(seeded):
    context = {"direction": "incoming", "dept": "ADM", "year": 2026}
    first, _ = allocate_number(seeded, "tracking", context)
    second, _ = allocate_number(seeded, "tracking", context)
    assert first == "IN/ADM/2026/00001"
    assert second == "IN/ADM/2026/00002"


def test_sequences_are_independent_per_department(seeded):
    adm, _ = allocate_number(
        seeded, "tracking", {"direction": "incoming", "dept": "ADM", "year": 2026}
    )
    hr, _ = allocate_number(
        seeded, "tracking", {"direction": "incoming", "dept": "HR", "year": 2026}
    )
    assert adm.endswith("00001")
    assert hr.endswith("00001")


def test_incoming_and_outgoing_have_separate_sequences(seeded):
    incoming, _ = allocate_number(
        seeded, "tracking", {"direction": "incoming", "dept": "ADM", "year": 2026}
    )
    outgoing, _ = allocate_number(
        seeded, "tracking", {"direction": "outgoing", "dept": "ADM", "year": 2026}
    )
    assert incoming.startswith("IN/")
    assert outgoing.startswith("OUT/")


def test_seed_sequence_raises_the_floor_but_never_lowers_it(seeded):
    context = {"direction": "incoming", "dept": "ADM", "year": 2026}
    seed_sequence(seeded, "tracking", context, 7)
    reference, _ = allocate_number(seeded, "tracking", context)
    assert reference == "IN/ADM/2026/00007"

    seed_sequence(seeded, "tracking", context, 3)
    reference, _ = allocate_number(seeded, "tracking", context)
    assert reference == "IN/ADM/2026/00008"


def test_sequence_row_is_shared_by_scope(seeded):
    context = {"direction": "incoming", "dept": "ADM", "year": 2026}
    allocate_number(seeded, "tracking", context)
    rows = seeded.execute(select(NumberSequence)).scalars().all()
    assert len(rows) == 1
    assert rows[0].next_value == 2


def test_template_validation_rejects_unknown_placeholders():
    with pytest.raises(ValueError):
        validate_template("{direction}/{unknown}/{seq}")


def test_template_validation_requires_sequence_at_the_end():
    with pytest.raises(ValueError):
        validate_template("{seq}/{direction}")
    with pytest.raises(ValueError):
        validate_template("{direction}/{year}")


def test_render_reference_and_scope_key():
    template = "{direction}/{dept}/{year}/{seq}"
    assert (
        render_reference(template, {"direction": "in", "dept": "HR", "year": 2026}, 12)
        == "IN/HR/2026/00012"
    )
    assert (
        render_scope_key(template, {"direction": "in", "dept": "HR", "year": 2026})
        == "IN/HR/2026"
    )


def test_parse_helpers_read_legacy_references():
    assert parse_reference_year("ADM/LET/2026/00001") == 2026
    assert parse_sequence_suffix("IN/1/2026/00005") == 5
    assert parse_reference_year("no-year") is None
    assert parse_sequence_suffix("no-sequence") is None
