"""Immutable physical-file metadata."""

from __future__ import annotations

from sqlalchemy import BigInteger, Column, ForeignKey, Index, Integer, String, text
from sqlalchemy.orm import relationship

from app.db import Base
from app.models.base import DateTime6


class StoredFile(Base):
    __tablename__ = "stored_files"
    __table_args__ = (Index("ix_stored_files_sha256", "sha256"),)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    storage_key = Column(String(255), nullable=False, unique=True)
    original_filename = Column(String(255), nullable=False)
    mime_type = Column(String(120), nullable=False)
    size_bytes = Column(BigInteger, nullable=False)
    sha256 = Column(String(64), nullable=False)
    uploaded_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    created_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )

    uploader = relationship("User")
