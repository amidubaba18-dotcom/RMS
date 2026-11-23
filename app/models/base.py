"""Shared column mixins."""

from __future__ import annotations

from sqlalchemy import Column, DateTime, Integer, text
from sqlalchemy.dialects.mysql import DATETIME as MySQLDateTime
from sqlalchemy.sql import func

# MySQL stores fractional seconds only when the column declares an fsp value.
# ``DateTime(6)`` would be interpreted as ``timezone=6``, so use an explicit
# MySQL variant while keeping the generic type for other dialects.
DateTime6 = DateTime().with_variant(MySQLDateTime(fsp=6), "mysql")


class CreatedAtMixin:
    created_at = Column(
        DateTime6,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP(6)"),
    )


class TimestampMixin(CreatedAtMixin):
    updated_at = Column(
        DateTime6,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP(6)"),
        onupdate=func.now(6),
    )


class RowVersionMixin:
    row_version = Column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
