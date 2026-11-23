"""Schema integrity checks against the migrated test database."""

from __future__ import annotations

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import OperationalError

EXPECTED_TABLES = {
    "alembic_version",
    "app_settings",
    "archive_categories",
    "archive_disposals",
    "archive_locations",
    "archive_retrievals",
    "archive_transfers",
    "audit_logs",
    "backup_jobs",
    "departments",
    "document_filing_links",
    "document_movements",
    "document_receipts",
    "document_types",
    "document_versions",
    "documents",
    "file_access_grants",
    "login_attempts",
    "number_sequences",
    "password_reset_tokens",
    "permissions",
    "record_categories",
    "record_documents",
    "record_file_events",
    "record_files",
    "reference_formats",
    "role_permissions",
    "roles",
    "security_classifications",
    "stored_files",
    "tracking_attachments",
    "user_sessions",
    "users",
}


def test_expected_tables_exist(test_engine):
    actual = set(inspect(test_engine).get_table_names())
    assert EXPECTED_TABLES <= actual, EXPECTED_TABLES - actual


def test_tracking_history_cannot_cascade_delete(test_engine):
    inspector = inspect(test_engine)
    foreign_keys = inspector.get_foreign_keys("document_movements")
    document_fk = next(
        fk for fk in foreign_keys if fk["referred_table"] == "documents"
    )
    assert document_fk["options"].get("ondelete") == "RESTRICT"


def test_documents_have_referential_integrity(test_engine):
    inspector = inspect(test_engine)
    referenced = {
        fk["referred_table"] for fk in inspector.get_foreign_keys("documents")
    }
    assert {"departments", "document_types", "security_classifications", "users"} <= referenced


def test_record_documents_have_current_version_foreign_key(test_engine):
    inspector = inspect(test_engine)
    foreign_keys = inspector.get_foreign_keys("record_documents")
    targets = {fk["referred_table"] for fk in foreign_keys}
    assert "document_versions" in targets


def test_reference_numbers_are_unique(test_engine):
    inspector = inspect(test_engine)
    unique_columns = {
        tuple(index["column_names"])
        for index in inspector.get_indexes("documents")
        if index.get("unique")
    }
    unique_columns |= {
        tuple(constraint["column_names"])
        for constraint in inspector.get_unique_constraints("documents")
    }
    assert ("reference_number",) in unique_columns


def test_sensitive_identity_fields_are_unique(test_engine):
    inspector = inspect(test_engine)
    user_unique = {
        tuple(constraint["column_names"])
        for constraint in inspector.get_unique_constraints("users")
    }
    assert ("username",) in user_unique
    assert ("email",) in user_unique


def test_audit_log_has_expected_columns(test_engine):
    inspector = inspect(test_engine)
    columns = {column["name"] for column in inspector.get_columns("audit_logs")}
    assert {"actor_user_id", "action", "entity_type", "entity_id", "created_at"} <= columns


@pytest.mark.parametrize("table", ("document_movements", "document_receipts", "audit_logs"))
@pytest.mark.parametrize("event", ("UPDATE", "DELETE"))
def test_history_tables_have_immutability_triggers(test_engine, table, event):
    with test_engine.connect() as connection:
        names = connection.execute(
            text(
                "SELECT trigger_name FROM information_schema.triggers "
                "WHERE trigger_schema = DATABASE() AND event_object_table = :table "
                "AND event_manipulation = :event"
            ),
            {"table": table, "event": event},
        ).scalars().all()
    assert f"trg_{table}_no_{event.lower()}" in names


def test_history_triggers_reject_updates_and_deletes(test_engine):
    with test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            connection.execute(
                text(
                    "INSERT INTO audit_logs (action, entity_type) "
                    "VALUES ('test', 'test')"
                )
            )
            with pytest.raises(OperationalError, match="append-only"):
                connection.execute(text("UPDATE audit_logs SET action = 'changed'"))
            with pytest.raises(OperationalError, match="append-only"):
                connection.execute(text("DELETE FROM audit_logs"))
        finally:
            transaction.rollback()
