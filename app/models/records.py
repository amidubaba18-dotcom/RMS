"""Records management models: categories, files, documents and versions."""

from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    Computed,
    Date,
    ForeignKey,
    Index,
    Integer,
    JSON,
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


class RecordCategory(Base, TimestampMixin):
    __tablename__ = "record_categories"
    __table_args__ = (
        UniqueConstraint(
            "parent_key", "name", name="uq_record_categories_parent_name"
        ),
        CheckConstraint(
            "default_retention_months IS NULL OR default_retention_months >= 0",
            name="default_retention_non_negative",
        ),
        Index("ix_record_categories_parent_id", "parent_id"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    parent_id = Column(
        Integer, ForeignKey("record_categories.id", ondelete="RESTRICT"), nullable=True
    )
    # MySQL allows multiple NULLs in a unique index. This generated column makes
    # root-category names unique as well.
    parent_key = Column(
        BigInteger,
        Computed("COALESCE(parent_id, 0)", persisted=True),
        nullable=False,
    )
    name = Column(String(120), nullable=False)
    code = Column(String(20), nullable=False, unique=True)
    description = Column(Text)
    default_classification_id = Column(
        Integer,
        ForeignKey("security_classifications.id", ondelete="RESTRICT"),
        nullable=True,
    )
    default_retention_months = Column(Integer, nullable=True)
    is_personal = Column(Boolean, nullable=False, default=False, server_default=text("0"))
    sort_order = Column(Integer, nullable=False, default=0, server_default=text("0"))
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))
    created_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )

    parent = relationship(
        "RecordCategory", remote_side=[id], back_populates="children"
    )
    children = relationship("RecordCategory", back_populates="parent")
    default_classification = relationship("SecurityClassification")
    creator = relationship("User", foreign_keys=[created_by])
    files = relationship("RecordFile", back_populates="category")


class RecordFile(Base, TimestampMixin, RowVersionMixin):
    __tablename__ = "record_files"
    __table_args__ = (
        CheckConstraint(
            "status IN ('active','closed','archived','pending_disposal','disposed')",
            name="status",
        ),
        CheckConstraint(
            "retention_period_months IS NULL OR retention_period_months >= 0",
            name="retention_non_negative",
        ),
        Index("ix_record_files_category_id", "category_id"),
        Index("ix_record_files_department_id", "department_id"),
        Index("ix_record_files_classification_id", "classification_id"),
        Index("ix_record_files_status", "status"),
        Index("ix_record_files_title", "title"),
        Index("ix_record_files_subject_name", "subject_name"),
        Index("ix_record_files_disposal_due_date", "disposal_due_date"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    file_number = Column(String(80), nullable=False, unique=True)
    title = Column(String(255), nullable=False)
    category_id = Column(
        Integer, ForeignKey("record_categories.id", ondelete="RESTRICT"), nullable=False
    )
    description = Column(Text)
    subject = Column(String(255))
    subject_name = Column(String(150))
    subject_user_id = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    opening_date = Column(Date, nullable=False)
    department_id = Column(
        Integer, ForeignKey("departments.id", ondelete="RESTRICT"), nullable=False
    )
    classification_id = Column(
        Integer,
        ForeignKey("security_classifications.id", ondelete="RESTRICT"),
        nullable=False,
    )
    is_personal = Column(Boolean, nullable=False, default=False, server_default=text("0"))
    physical_location = Column(String(255))
    status = Column(
        String(20), nullable=False, default="active", server_default=text("'active'")
    )
    retention_period_months = Column(Integer)
    retention_start_date = Column(Date)
    disposal_due_date = Column(Date)
    created_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    closed_at = Column(DateTime6)

    category = relationship("RecordCategory", back_populates="files")
    department = relationship("Department")
    classification = relationship("SecurityClassification")
    subject_user = relationship("User", foreign_keys=[subject_user_id])
    creator = relationship("User", foreign_keys=[created_by])
    documents = relationship("RecordDocument", back_populates="record_file")
    events = relationship("RecordFileEvent", back_populates="record_file")
    access_grants = relationship("FileAccessGrant", back_populates="record_file")
    archive_transfers = relationship("ArchiveTransfer", back_populates="record_file")
    retrievals = relationship("ArchiveRetrieval", back_populates="record_file")


class RecordDocument(Base, TimestampMixin, RowVersionMixin):
    __tablename__ = "record_documents"
    __table_args__ = (
        CheckConstraint(
            "status IN ('active','superseded','archived','disposed')", name="status"
        ),
        Index("ix_record_documents_record_file_id", "record_file_id"),
        Index("ix_record_documents_title", "title"),
        Index("ix_record_documents_document_date", "document_date"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    record_file_id = Column(
        BigInteger, ForeignKey("record_files.id", ondelete="RESTRICT"), nullable=False
    )
    title = Column(String(255), nullable=False)
    document_date = Column(Date)
    document_type_id = Column(
        Integer, ForeignKey("document_types.id", ondelete="RESTRICT"), nullable=True
    )
    description = Column(Text)
    status = Column(
        String(20), nullable=False, default="active", server_default=text("'active'")
    )
    current_version_id = Column(
        BigInteger,
        ForeignKey(
            "document_versions.id",
            ondelete="RESTRICT",
            use_alter=True,
            name="fk_record_documents_current_version",
        ),
        nullable=True,
    )
    created_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )

    record_file = relationship("RecordFile", back_populates="documents")
    document_type = relationship("DocumentType")
    creator = relationship("User", foreign_keys=[created_by])
    versions = relationship(
        "DocumentVersion",
        back_populates="record_document",
        foreign_keys="DocumentVersion.record_document_id",
    )
    current_version = relationship(
        "DocumentVersion",
        foreign_keys=[current_version_id],
        post_update=True,
    )
    filing_links = relationship("DocumentFilingLink", back_populates="record_document")


class DocumentVersion(Base):
    __tablename__ = "document_versions"
    __table_args__ = (
        UniqueConstraint(
            "record_document_id",
            "version_no",
            name="uq_document_versions_document_version",
        ),
        Index("ix_document_versions_record_document_id", "record_document_id"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    record_document_id = Column(
        BigInteger,
        ForeignKey("record_documents.id", ondelete="RESTRICT"),
        nullable=False,
    )
    version_no = Column(Integer, nullable=False)
    stored_file_id = Column(
        BigInteger, ForeignKey("stored_files.id", ondelete="RESTRICT"), nullable=False
    )
    original_filename = Column(String(255), nullable=False)
    mime_type = Column(String(120), nullable=False)
    size_bytes = Column(BigInteger, nullable=False)
    sha256 = Column(String(64), nullable=False)
    change_note = Column(String(500))
    uploaded_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    uploaded_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )

    record_document = relationship(
        "RecordDocument",
        back_populates="versions",
        foreign_keys=[record_document_id],
    )
    stored_file = relationship("StoredFile")
    uploader = relationship("User", foreign_keys=[uploaded_by])


class RecordFileEvent(Base):
    __tablename__ = "record_file_events"
    __table_args__ = (
        CheckConstraint(
            "event_type IN "
            "('created','updated','renamed','moved_category','classification_changed',"
            "'document_added','document_version_added','archived','retrieved','returned',"
            "'disposal_eligible','disposed','access_granted','access_revoked')",
            name="event_type",
        ),
        Index("ix_record_file_events_file_occurred", "record_file_id", "occurred_at"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    record_file_id = Column(
        BigInteger, ForeignKey("record_files.id", ondelete="RESTRICT"), nullable=False
    )
    event_type = Column(String(40), nullable=False)
    summary = Column(String(255))
    details = Column(JSON)
    performed_by = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    occurred_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )

    record_file = relationship("RecordFile", back_populates="events")
    performer = relationship("User", foreign_keys=[performed_by])


class FileAccessGrant(Base):
    __tablename__ = "file_access_grants"
    __table_args__ = (
        CheckConstraint(
            "(user_id IS NOT NULL AND role_id IS NULL) OR "
            "(user_id IS NULL AND role_id IS NOT NULL)",
            name="one_grantee",
        ),
        CheckConstraint(
            "permission IN ('view','download','manage')", name="permission"
        ),
        Index("ix_file_access_grants_record_file_id", "record_file_id"),
        Index("ix_file_access_grants_user_id", "user_id"),
        Index("ix_file_access_grants_role_id", "role_id"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    record_file_id = Column(
        BigInteger, ForeignKey("record_files.id", ondelete="RESTRICT"), nullable=False
    )
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    role_id = Column(
        Integer, ForeignKey("roles.id", ondelete="RESTRICT"), nullable=True
    )
    permission = Column(String(10), nullable=False)
    granted_by = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    granted_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    expires_at = Column(DateTime6)
    revoked_at = Column(DateTime6)
    revoked_by = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    record_file = relationship("RecordFile", back_populates="access_grants")
    user = relationship("User", foreign_keys=[user_id])
    role = relationship("Role", foreign_keys=[role_id])
    grantor = relationship("User", foreign_keys=[granted_by])
    revoker = relationship("User", foreign_keys=[revoked_by])
