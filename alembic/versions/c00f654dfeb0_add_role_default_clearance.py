"""add role default clearance

Revision ID: c00f654dfeb0
Revises: f8a07b52a666
Create Date: 2026-11-23 08:06:56.709263

Approved role matrix: each role now carries its default clearance, and the
three imported users inherit the approved value from their role.
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "c00f654dfeb0"
down_revision: Union[str, None] = "f8a07b52a666"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


CLEARANCES = {
    "System Administrator": 4,
    "Records Officer": 3,
    "Department Officer": 2,
    "Management": 3,
    "Auditor": 4,
}


def upgrade() -> None:
    op.add_column(
        "roles",
        sa.Column(
            "default_clearance",
            sa.Integer(),
            server_default=sa.text("1"),
            nullable=False,
        ),
    )
    op.execute(
        "ALTER TABLE roles ADD CONSTRAINT ck_roles_default_clearance_range "
        "CHECK (default_clearance BETWEEN 1 AND 4)"
    )
    for name, clearance in CLEARANCES.items():
        op.execute(
            sa.text(
                "UPDATE roles SET default_clearance = :clearance WHERE name = :name"
            ).bindparams(clearance=clearance, name=name)
        )
    op.execute(
        "UPDATE users u JOIN roles r ON r.id = u.role_id "
        "SET u.clearance_level = r.default_clearance"
    )


def downgrade() -> None:
    op.execute(
        "ALTER TABLE roles DROP CONSTRAINT ck_roles_default_clearance_range"
    )
    op.drop_column("roles", "default_clearance")
