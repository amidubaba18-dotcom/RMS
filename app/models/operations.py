"""Operational models."""

from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    ForeignKey,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.orm import relationship

from app.db import Base
from app.models.base import DateTime6


class BackupJob(Base):
    __tablename__ = "backup_jobs"
    __table_args__ = (
        CheckConstraint("kind IN ('database','full')", name="kind"),
        CheckConstraint("status IN ('running','completed','failed')", name="status"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    kind = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False)
    started_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    finished_at = Column(DateTime6)
    size_bytes = Column(BigInteger)
    sha256 = Column(String(64))
    storage_path = Column(String(500))
    created_by = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    error_message = Column(Text)
    notes = Column(Text)

    creator = relationship("User", foreign_keys=[created_by])
