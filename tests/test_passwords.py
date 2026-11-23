"""Password hashing and policy tests."""

from __future__ import annotations

import pytest

from app.security.passwords import (
    hash_password,
    validate_password_policy,
    verify_password,
)


def test_hash_round_trip():
    hashed = hash_password("Correct-Horse-9")
    assert hashed != "Correct-Horse-9"
    assert hashed.startswith("$2b$")
    assert verify_password("Correct-Horse-9", hashed)
    assert not verify_password("wrong-password", hashed)


def test_hashes_are_salted():
    first = hash_password("Correct-Horse-9")
    second = hash_password("Correct-Horse-9")
    assert first != second


def test_password_policy_accepts_a_strong_password():
    assert validate_password_policy("Str0ng-Passphrase") == []


def test_password_policy_reports_every_violation():
    errors = validate_password_policy("short")
    assert len(errors) >= 4
    assert any("at least" in error for error in errors)
    assert any("uppercase" in error for error in errors)
    assert any("digit" in error for error in errors)
    assert any("symbol" in error for error in errors)


def test_password_longer_than_bcrypt_limit_is_rejected():
    with pytest.raises(ValueError):
        hash_password("a" * 73)
    assert validate_password_policy("Aa1!" + "a" * 70)


def test_invalid_hash_is_treated_as_a_failed_login():
    assert not verify_password("anything", "not-a-bcrypt-hash")
