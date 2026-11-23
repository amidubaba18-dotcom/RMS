"""Import all models so SQLAlchemy metadata is complete for Alembic."""

from app.models.archive import (
    ArchiveCategory,
    ArchiveDisposal,
    ArchiveLocation,
    ArchiveRetrieval,
    ArchiveTransfer,
)
from app.models.audit import AuditLog
from app.models.identity import (
    LoginAttempt,
    PasswordResetToken,
    Permission,
    Role,
    RolePermission,
    User,
    UserSession,
)
from app.models.operations import BackupJob
from app.models.organisation import (
    AppSetting,
    Department,
    DocumentType,
    NumberSequence,
    ReferenceFormat,
    SecurityClassification,
)
from app.models.records import (
    DocumentVersion,
    FileAccessGrant,
    RecordCategory,
    RecordDocument,
    RecordFile,
    RecordFileEvent,
)
from app.models.storage import StoredFile
from app.models.tracking import (
    Document,
    DocumentFilingLink,
    DocumentMovement,
    DocumentReceipt,
    TrackingAttachment,
)

__all__ = [
    "ArchiveCategory",
    "ArchiveDisposal",
    "ArchiveLocation",
    "ArchiveRetrieval",
    "ArchiveTransfer",
    "AuditLog",
    "AppSetting",
    "BackupJob",
    "Department",
    "Document",
    "DocumentFilingLink",
    "DocumentMovement",
    "DocumentReceipt",
    "DocumentType",
    "DocumentVersion",
    "FileAccessGrant",
    "LoginAttempt",
    "NumberSequence",
    "PasswordResetToken",
    "Permission",
    "RecordCategory",
    "RecordDocument",
    "RecordFile",
    "RecordFileEvent",
    "ReferenceFormat",
    "Role",
    "RolePermission",
    "SecurityClassification",
    "StoredFile",
    "TrackingAttachment",
    "User",
    "UserSession",
]
