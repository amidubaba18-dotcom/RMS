"""Organisation, lookup and configuration models."""

from __future__ import annotations

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db import Base
from app.models.base import CreatedAtMixin, DateTime6, TimestampMixin


class Department(Base, TimestampMixin):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    code = Column(String(20), nullable=False, unique=True)
    description = Column(String(255))
    parent_id = Column(
        Integer, ForeignKey("departments.id", ondelete="RESTRICT"), nullable=True
    )
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))

    parent = relationship("Department", remote_side=[id], back_populates="children")
    children = relationship("Department", back_populates="parent")


class DocumentType(Base, CreatedAtMixin):
    __tablename__ = "document_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True)
    code = Column(String(20), nullable=False, unique=True)
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))


class SecurityClassification(Base):
    __tablename__ = "security_classifications"
    __table_args__ = (
        # RANK is reserved in MySQL 8; quote it in the raw check expression.
        CheckConstraint("`rank` BETWEEN 1 AND 4", name="rank_range"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(60), nullable=False, unique=True)
    code = Column(String(20), nullable=False, unique=True)
    rank = Column(Integer, nullable=False, unique=True)
    description = Column(String(255))
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))


class ReferenceFormat(Base, TimestampMixin):
    __tablename__ = "reference_formats"
    __table_args__ = (
        CheckConstraint("padding BETWEEN 1 AND 10", name="padding_range"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(40), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    template = Column(String(160), nullable=False)
    padding = Column(Integer, nullable=False, default=5, server_default=text("5"))
    reset_yearly = Column(
        Boolean, nullable=False, default=True, server_default=text("1")
    )
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))


class NumberSequence(Base):
    __tablename__ = "number_sequences"
    __table_args__ = (
        UniqueConstraint(
            "format_id",
            "year",
            "scope_key",
            name="uq_number_sequences_format_year_scope",
        ),
        CheckConstraint("next_value >= 1", name="next_value_positive"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    format_id = Column(
        Integer, ForeignKey("reference_formats.id", ondelete="RESTRICT"), nullable=False
    )
    year = Column(Integer, nullable=False)
    scope_key = Column(String(160), nullable=False)
    next_value = Column(Integer, nullable=False, default=1, server_default=text("1"))
    updated_at = Column(
        DateTime6,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP(6)"),
        onupdate=func.now(6),
    )

    format = relationship("ReferenceFormat")


class AppSetting(Base):
    __tablename__ = "app_settings"

    key = Column(String(80), primary_key=True)
    value = Column(Text, nullable=False)
    value_type = Column(String(20), nullable=False, default="string")
    description = Column(String(255))
    updated_by = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    updated_at = Column(
        DateTime6,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP(6)"),
        onupdate=func.now(6),
    )

    updated_by_user = relationship("User", foreign_keys=[updated_by])
