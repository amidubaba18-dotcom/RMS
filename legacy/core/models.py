from sqlalchemy import Column, Integer, String, Enum, Date, Boolean, ForeignKey, Text, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    email = Column(String(120), nullable=True)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="RESTRICT"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="RESTRICT"), nullable=True)
    is_active = Column(Boolean, default=True)
    must_change_password = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships (so we can easily get user.role.name or user.department.name)
    role = relationship("Role")
    department = relationship("Department")


class DocumentType(Base):
    __tablename__ = "document_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)


class Classification(Base):
    __tablename__ = "classifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(60), unique=True, nullable=False)
    security_level = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reference_number = Column(String(60), unique=True, nullable=False)
    direction = Column(Enum('incoming', 'outgoing'), nullable=False)
    title = Column(String(255), nullable=False)
    sender = Column(String(150), nullable=True)
    recipient = Column(String(150), nullable=True)
    date_received = Column(Date, nullable=True)
    date_dispatched = Column(Date, nullable=True)
    due_date = Column(Date, nullable=True)
    document_type_id = Column(Integer, ForeignKey("document_types.id"), nullable=False)
    classification_id = Column(Integer, ForeignKey("classifications.id"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    responsible_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    priority = Column(Enum('low', 'normal', 'high', 'urgent'), default='normal')
    status = Column(Enum('registered', 'in_transit', 'pending_action', 'acknowledged', 'completed', 'archived'), default='registered')
    file_reference = Column(String(80), nullable=True)
    description = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    version = Column(Integer, default=1)
    is_archived = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    document_type = relationship("DocumentType")
    classification = relationship("Classification")
    department = relationship("Department")
    responsible_officer = relationship("User", foreign_keys=[responsible_officer_id])


class DocumentMovement(Base):
    __tablename__ = "document_movements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    from_department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    to_department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    from_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action_taken = Column(String(150), nullable=False)
    remarks = Column(Text, nullable=True)
    moved_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    document = relationship("Document")
    from_department = relationship("Department", foreign_keys=[from_department_id])
    to_department = relationship("Department", foreign_keys=[to_department_id])