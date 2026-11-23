"""Document tracking models."""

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
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import relationship

from app.db import Base
from app.models.base import (
    CreatedAtMixin,
    DateTime6,
    RowVersionMixin,
    TimestampMixin,
)


class Document(Base, TimestampMixin, RowVersionMixin):
    __tablename__ = "documents"
    __table_args__ = (
        CheckConstraint("direction IN ('incoming','outgoing')", name="direction"),
        CheckConstraint(
            "priority IN ('low','normal','high','urgent')", name="priority"
        ),
        CheckConstraint(
            "status IN ('registered','pending_action','completed','closed','cancelled')",
            name="status",
        ),
        CheckConstraint(
            "custody_state IN ('held','in_transit')", name="custody_state"
        ),
        Index("ix_documents_direction_status", "direction", "status"),
        Index(
            "ix_documents_current_department_status",
            "current_department_id",
            "status",
        ),
        Index(
            "ix_documents_responsible_officer_status",
            "responsible_officer_id",
            "status",
        ),
        Index("ix_documents_due_date", "due_date"),
        Index("ix_documents_created_at", "created_at"),
        Index("ix_documents_title", "title"),
        Index("ix_documents_sender", "sender"),
        Index("ix_documents_recipient", "recipient"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    reference_number = Column(String(80), nullable=False, unique=True)
    direction = Column(String(10), nullable=False)
    title = Column(String(255), nullable=False)
    subject = Column(String(255))
    sender = Column(String(150))
    recipient = Column(String(150))
    external_reference = Column(String(100))
    date_received = Column(Date)
    date_dispatched = Column(Date)
    due_date = Column(Date)
    document_type_id = Column(
        Integer, ForeignKey("document_types.id", ondelete="RESTRICT"), nullable=False
    )
    classification_id = Column(
        Integer,
        ForeignKey("security_classifications.id", ondelete="RESTRICT"),
        nullable=False,
    )
    owning_department_id = Column(
        Integer, ForeignKey("departments.id", ondelete="RESTRICT"), nullable=False
    )
    current_department_id = Column(
        Integer, ForeignKey("departments.id", ondelete="RESTRICT"), nullable=False
    )
    responsible_officer_id = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    current_officer_id = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    custody_state = Column(
        String(20), nullable=False, default="held", server_default=text("'held'")
    )
    priority = Column(
        String(10), nullable=False, default="normal", server_default=text("'normal'")
    )
    status = Column(
        String(20),
        nullable=False,
        default="registered",
        server_default=text("'registered'"),
    )
    description = Column(Text)
    legacy_file_reference = Column(String(80))
    created_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    completed_at = Column(DateTime6)
    completed_by = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    closed_at = Column(DateTime6)

    document_type = relationship("DocumentType")
    classification = relationship("SecurityClassification")
    owning_department = relationship("Department", foreign_keys=[owning_department_id])
    current_department = relationship("Department", foreign_keys=[current_department_id])
    responsible_officer = relationship("User", foreign_keys=[responsible_officer_id])
    current_officer = relationship("User", foreign_keys=[current_officer_id])
    creator = relationship("User", foreign_keys=[created_by])
    completed_by_user = relationship("User", foreign_keys=[completed_by])
    movements = relationship(
        "DocumentMovement",
        back_populates="document",
        foreign_keys="DocumentMovement.document_id",
    )
    receipts = relationship(
        "DocumentReceipt",
        back_populates="document",
        foreign_keys="DocumentReceipt.document_id",
    )
    attachments = relationship("TrackingAttachment", back_populates="document")
    filing_links = relationship(
        "DocumentFilingLink", back_populates="tracking_document"
    )


class DocumentMovement(Base):
    __tablename__ = "document_movements"
    __table_args__ = (
        CheckConstraint(
            "movement_type IN "
            "('registration','forward','return','recall','reassignment','completion','note','closure')",
            name="movement_type",
        ),
        Index("ix_document_movements_document_occurred", "document_id", "occurred_at"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    document_id = Column(
        BigInteger, ForeignKey("documents.id", ondelete="RESTRICT"), nullable=False
    )
    movement_type = Column(String(20), nullable=False)
    from_department_id = Column(
        Integer, ForeignKey("departments.id", ondelete="RESTRICT"), nullable=True
    )
    to_department_id = Column(
        Integer, ForeignKey("departments.id", ondelete="RESTRICT"), nullable=True
    )
    from_user_id = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    to_user_id = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    action_taken = Column(String(255))
    remarks = Column(Text)
    occurred_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    recorded_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    receipt_required = Column(
        Boolean, nullable=False, default=False, server_default=text("0")
    )
    created_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )

    document = relationship(
        "Document", back_populates="movements", foreign_keys=[document_id]
    )
    from_department = relationship("Department", foreign_keys=[from_department_id])
    to_department = relationship("Department", foreign_keys=[to_department_id])
    from_user = relationship("User", foreign_keys=[from_user_id])
    to_user = relationship("User", foreign_keys=[to_user_id])
    recorded_by_user = relationship("User", foreign_keys=[recorded_by])
    receipt = relationship(
        "DocumentReceipt",
        back_populates="movement",
        uselist=False,
        foreign_keys="DocumentReceipt.movement_id",
    )


class DocumentReceipt(Base, CreatedAtMixin):
    __tablename__ = "document_receipts"
    __table_args__ = (
        UniqueConstraint("movement_id", name="uq_document_receipts_movement"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    movement_id = Column(
        BigInteger,
        ForeignKey("document_movements.id", ondelete="RESTRICT"),
        nullable=False,
    )
    document_id = Column(
        BigInteger, ForeignKey("documents.id", ondelete="RESTRICT"), nullable=False
    )
    received_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    received_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    remarks = Column(Text)

    movement = relationship(
        "DocumentMovement", back_populates="receipt", foreign_keys=[movement_id]
    )
    document = relationship(
        "Document", back_populates="receipts", foreign_keys=[document_id]
    )
    received_by_user = relationship("User", foreign_keys=[received_by])


class TrackingAttachment(Base):
    __tablename__ = "tracking_attachments"
    __table_args__ = (
        CheckConstraint(
            "attachment_type IN ('scanned_copy','supporting_document')",
            name="attachment_type",
        ),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    document_id = Column(
        BigInteger, ForeignKey("documents.id", ondelete="RESTRICT"), nullable=False
    )
    stored_file_id = Column(
        BigInteger, ForeignKey("stored_files.id", ondelete="RESTRICT"), nullable=False
    )
    attachment_type = Column(String(30), nullable=False)
    description = Column(String(255))
    uploaded_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    uploaded_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))

    document = relationship("Document", back_populates="attachments")
    stored_file = relationship("StoredFile")
    uploader = relationship("User", foreign_keys=[uploaded_by])


class DocumentFilingLink(Base):
    __tablename__ = "document_filing_links"
    __table_args__ = (
        UniqueConstraint(
            "tracking_document_id",
            "record_document_id",
            name="uq_document_filing_links_pair",
        ),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tracking_document_id = Column(
        BigInteger, ForeignKey("documents.id", ondelete="RESTRICT"), nullable=False
    )
    record_document_id = Column(
        BigInteger,
        ForeignKey("record_documents.id", ondelete="RESTRICT"),
        nullable=False,
    )
    linked_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    linked_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    note = Column(String(255))

    tracking_document = relationship("Document", back_populates="filing_links")
    record_document = relationship("RecordDocument")
    linked_by_user = relationship("User", foreign_keys=[linked_by])
