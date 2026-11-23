"""Archival management models."""

from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    Date,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.orm import relationship

from app.db import Base
from app.models.base import DateTime6, RowVersionMixin, TimestampMixin


class ArchiveCategory(Base, TimestampMixin):
    __tablename__ = "archive_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False, unique=True)
    code = Column(String(20), nullable=False, unique=True)
    description = Column(Text)
    parent_id = Column(
        Integer, ForeignKey("archive_categories.id", ondelete="RESTRICT"), nullable=True
    )
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))

    parent = relationship(
        "ArchiveCategory", remote_side=[id], back_populates="children"
    )
    children = relationship("ArchiveCategory", back_populates="parent")


class ArchiveLocation(Base, TimestampMixin):
    __tablename__ = "archive_locations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False, unique=True)
    code = Column(String(20), nullable=False, unique=True)
    building = Column(String(120))
    room = Column(String(120))
    shelf = Column(String(120))
    cabinet = Column(String(120))
    description = Column(Text)
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))


class ArchiveTransfer(Base, TimestampMixin, RowVersionMixin):
    __tablename__ = "archive_transfers"
    __table_args__ = (
        CheckConstraint(
            "status IN ('in_archive','on_loan','returned_to_active','disposed')",
            name="status",
        ),
        CheckConstraint(
            "retention_period_months >= 0", name="retention_non_negative"
        ),
        Index("ix_archive_transfers_record_file_id", "record_file_id"),
        Index("ix_archive_transfers_status", "status"),
        Index("ix_archive_transfers_disposal_due_date", "disposal_due_date"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    transfer_number = Column(String(80), nullable=False, unique=True)
    record_file_id = Column(
        BigInteger, ForeignKey("record_files.id", ondelete="RESTRICT"), nullable=False
    )
    archive_category_id = Column(
        Integer,
        ForeignKey("archive_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    archive_location_id = Column(
        Integer,
        ForeignKey("archive_locations.id", ondelete="RESTRICT"),
        nullable=False,
    )
    archival_date = Column(Date, nullable=False)
    reason = Column(Text, nullable=False)
    retention_period_months = Column(Integer, nullable=False)
    retention_start_date = Column(Date, nullable=False)
    disposal_due_date = Column(Date, nullable=False)
    authorised_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    transferred_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    status = Column(
        String(20), nullable=False, default="in_archive", server_default=text("'in_archive'")
    )
    notes = Column(Text)

    record_file = relationship("RecordFile", back_populates="archive_transfers")
    archive_category = relationship("ArchiveCategory")
    archive_location = relationship("ArchiveLocation")
    authoriser = relationship("User", foreign_keys=[authorised_by])
    transferrer = relationship("User", foreign_keys=[transferred_by])
    retrievals = relationship("ArchiveRetrieval", back_populates="archive_transfer")
    disposals = relationship("ArchiveDisposal", back_populates="archive_transfer")


class ArchiveRetrieval(Base):
    __tablename__ = "archive_retrievals"
    __table_args__ = (
        Index("ix_archive_retrievals_transfer_id", "archive_transfer_id"),
        Index("ix_archive_retrievals_returned_at", "returned_at"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    archive_transfer_id = Column(
        BigInteger,
        ForeignKey("archive_transfers.id", ondelete="RESTRICT"),
        nullable=False,
    )
    record_file_id = Column(
        BigInteger, ForeignKey("record_files.id", ondelete="RESTRICT"), nullable=False
    )
    retrieved_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    purpose = Column(Text, nullable=False)
    retrieved_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    expected_return_date = Column(Date)
    returned_at = Column(DateTime6)
    received_by = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    condition_notes = Column(Text)
    created_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    created_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )

    archive_transfer = relationship("ArchiveTransfer", back_populates="retrievals")
    record_file = relationship("RecordFile", back_populates="retrievals")
    retriever = relationship("User", foreign_keys=[retrieved_by])
    receiver = relationship("User", foreign_keys=[received_by])
    creator = relationship("User", foreign_keys=[created_by])


class ArchiveDisposal(Base):
    __tablename__ = "archive_disposals"
    __table_args__ = (
        CheckConstraint(
            "decision IN ('eligible','approved','rejected','executed')",
            name="decision",
        ),
        Index("ix_archive_disposals_transfer_id", "archive_transfer_id"),
        Index("ix_archive_disposals_decision", "decision"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    archive_transfer_id = Column(
        BigInteger,
        ForeignKey("archive_transfers.id", ondelete="RESTRICT"),
        nullable=False,
    )
    decision = Column(String(20), nullable=False)
    decided_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    decided_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    reason = Column(Text)
    certificate_reference = Column(String(100))
    disposal_date = Column(Date)
    created_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )

    archive_transfer = relationship("ArchiveTransfer", back_populates="disposals")
    decider = relationship("User", foreign_keys=[decided_by])
