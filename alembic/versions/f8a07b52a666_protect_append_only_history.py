"""protect append-only history

Revision ID: f8a07b52a666
Revises: d1cccf6aed89
Create Date: 2026-11-23 08:05:00.000000

History tables are records of events, not mutable state. Foreign keys with
ON DELETE RESTRICT stop parents being deleted while history exists, but they do
not stop a direct UPDATE or DELETE on the history row itself. These MySQL
triggers close that gap. Corrections must be appended as reversal events.
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op

revision: str = "f8a07b52a666"
down_revision: Union[str, None] = "d1cccf6aed89"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


HISTORY_TABLES = ("document_movements", "document_receipts", "audit_logs")


def _trigger_name(table: str, event: str) -> str:
    return f"trg_{table}_no_{event.lower()}"


def upgrade() -> None:
    for table in HISTORY_TABLES:
        for event in ("UPDATE", "DELETE"):
            op.execute(
                f"CREATE TRIGGER {_trigger_name(table, event)} "
                f"BEFORE {event} ON {table} "
                "FOR EACH ROW "
                "SIGNAL SQLSTATE '45000' "
                f"SET MESSAGE_TEXT = '{table} rows are append-only'"
            )


def downgrade() -> None:
    for table in HISTORY_TABLES:
        for event in ("UPDATE", "DELETE"):
            op.execute(f"DROP TRIGGER IF EXISTS {_trigger_name(table, event)}")
