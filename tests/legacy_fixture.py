"""A faithful, minimal copy of the legacy desktop schema and its live data.

The rows mirror the five documents and ten movements in ``records_db`` so the
import tests exercise the real inconsistencies (current department drift,
duplicate reference prefixes, missing receipt acknowledgements).
"""

from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.engine import Engine

LEGACY_TABLES = (
    "document_movements",
    "documents",
    "users",
    "document_types",
    "classifications",
    "departments",
    "roles",
)

DDL = (
    """
    CREATE TABLE roles (
        id int NOT NULL AUTO_INCREMENT,
        name varchar(50) NOT NULL,
        description varchar(255) DEFAULT NULL,
        created_at timestamp NULL DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (id),
        UNIQUE KEY name (name)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE departments (
        id int NOT NULL AUTO_INCREMENT,
        name varchar(100) NOT NULL,
        code varchar(20) NOT NULL,
        description varchar(255) DEFAULT NULL,
        is_active tinyint(1) DEFAULT '1',
        created_at timestamp NULL DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (id),
        UNIQUE KEY name (name),
        UNIQUE KEY code (code)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE classifications (
        id int NOT NULL AUTO_INCREMENT,
        name varchar(60) NOT NULL,
        security_level int DEFAULT '1',
        is_active tinyint(1) DEFAULT '1',
        PRIMARY KEY (id),
        UNIQUE KEY name (name)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE document_types (
        id int NOT NULL AUTO_INCREMENT,
        name varchar(50) NOT NULL,
        is_active tinyint(1) DEFAULT '1',
        PRIMARY KEY (id),
        UNIQUE KEY name (name)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE users (
        id int NOT NULL AUTO_INCREMENT,
        username varchar(50) NOT NULL,
        full_name varchar(120) NOT NULL,
        email varchar(120) DEFAULT NULL,
        password_hash varchar(255) NOT NULL,
        role_id int NOT NULL,
        department_id int DEFAULT NULL,
        is_active tinyint(1) DEFAULT '1',
        must_change_password tinyint(1) DEFAULT '1',
        created_at timestamp NULL DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (id),
        UNIQUE KEY username (username),
        KEY fk_user_role (role_id),
        KEY fk_user_dept (department_id),
        CONSTRAINT fk_user_dept FOREIGN KEY (department_id) REFERENCES departments (id) ON DELETE RESTRICT,
        CONSTRAINT fk_user_role FOREIGN KEY (role_id) REFERENCES roles (id) ON DELETE RESTRICT
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE documents (
        id int NOT NULL AUTO_INCREMENT,
        reference_number varchar(60) NOT NULL,
        direction enum('incoming','outgoing') NOT NULL,
        title varchar(255) NOT NULL,
        sender varchar(150) DEFAULT NULL,
        recipient varchar(150) DEFAULT NULL,
        date_received date DEFAULT NULL,
        date_dispatched date DEFAULT NULL,
        due_date date DEFAULT NULL,
        document_type_id int NOT NULL,
        classification_id int NOT NULL,
        department_id int NOT NULL,
        responsible_officer_id int DEFAULT NULL,
        priority enum('low','normal','high','urgent') DEFAULT 'normal',
        status enum('registered','in_transit','pending_action','acknowledged','completed','archived') DEFAULT 'registered',
        file_reference varchar(80) DEFAULT NULL,
        description text,
        created_by int NOT NULL,
        version int DEFAULT '1',
        is_archived tinyint(1) DEFAULT '0',
        created_at timestamp NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        PRIMARY KEY (id),
        UNIQUE KEY reference_number (reference_number)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE document_movements (
        id int NOT NULL AUTO_INCREMENT,
        document_id int NOT NULL,
        from_department_id int DEFAULT NULL,
        to_department_id int NOT NULL,
        from_user_id int DEFAULT NULL,
        to_user_id int DEFAULT NULL,
        action_taken varchar(150) NOT NULL,
        remarks text,
        moved_at timestamp NULL DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (id),
        KEY fk_move_doc (document_id),
        KEY fk_move_from_dept (from_department_id),
        KEY fk_move_to_dept (to_department_id),
        KEY fk_move_from_user (from_user_id),
        KEY fk_move_to_user (to_user_id),
        CONSTRAINT fk_move_doc FOREIGN KEY (document_id) REFERENCES documents (id) ON DELETE CASCADE,
        CONSTRAINT fk_move_from_dept FOREIGN KEY (from_department_id) REFERENCES departments (id),
        CONSTRAINT fk_move_from_user FOREIGN KEY (from_user_id) REFERENCES users (id),
        CONSTRAINT fk_move_to_dept FOREIGN KEY (to_department_id) REFERENCES departments (id),
        CONSTRAINT fk_move_to_user FOREIGN KEY (to_user_id) REFERENCES users (id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
)

ROLES = [
    (1, "System Administrator", "Full access to all system settings, users, and records", "2026-11-21 12:16:13"),
    (2, "Records Officer", "Can register, move, and manage all documents", "2026-11-21 12:16:13"),
    (3, "Department Officer", "Can view and manage documents for their assigned department only", "2026-11-21 12:16:13"),
    (4, "Management", "Read-only access to documents and full access to reports", "2026-11-21 12:16:13"),
    (5, "Auditor", "Read-only access to all records and audit logs", "2026-11-21 12:16:13"),
]

DEPARTMENTS = [
    (1, "Administration", "ADM", "General administration and management", 1, "2026-11-21 12:18:28"),
    (2, "Human Resources", "HR", "Staffing, welfare, and personnel records", 1, "2026-11-21 12:18:28"),
    (3, "Records Section", "REC", "Central registry and correspondence tracking", 1, "2026-11-21 12:18:28"),
    (4, "Finance", "FIN", "Accounts, payroll, and budgeting", 1, "2026-11-21 12:18:28"),
    (5, "IT Support", "IT", "Technology and network infrastructure", 1, "2026-11-21 12:18:28"),
]

CLASSIFICATIONS = [
    (1, "Subject File", 1, 1),
    (2, "Confidential File", 3, 1),
    (3, "Personal File", 3, 1),
    (4, "Archival Record", 2, 1),
]

DOCUMENT_TYPES = [
    (1, "Letter", 1),
    (2, "Memo", 1),
    (3, "Circular", 1),
    (4, "Report", 1),
    (5, "Application", 1),
    (6, "Contract", 1),
]

# Password hashes are real bcrypt hashes from the legacy database. Their plain
# text values are not known to the test suite and are never needed.
USERS = [
    (1, "admin", "System Admin", "admin@example.com", "$2b$12$KvGPnF2qhCoOZwbTn7uWXOr.dIvJZAJtSLNCJCnGMnP.NfRepaDjC", 1, None, 1, 1, "2026-11-21 12:21:22"),
    (2, "records1", "Baba Records", "baba@example.com", "$2b$12$yTuaiDLJ5rz5Q3mttSK.Wefl3X6EatekZRfqRjjjlK1uvo.S1SjO2", 2, 3, 1, 1, "2026-11-21 12:21:22"),
    (3, "hr_officer", "Jane HR", "jane@example.com", "$2b$12$DxZXf0ovmBJguvbCm3IB0OSgA372mA81MKFUZUm2VvSS5IAGDjn2G", 3, 2, 1, 1, "2026-11-21 12:21:22"),
]

DOCUMENTS = [
    (1, "ADM/LET/2026/00001", "incoming", "Request for Annual Budget", "Ministry of Finance", None, None, None, None, 1, 1, 3, 3, "normal", "registered", None, None, 2, 1, 0, "2026-11-21 12:29:08", "2026-11-21 12:29:08"),
    (2, "IN/1/2026/00002", "incoming", "Request for Annual Audit", "Audit Service Ghana", None, None, None, None, 1, 1, 3, 2, "normal", "registered", None, None, 2, 1, 0, "2026-11-21 13:41:25", "2026-11-21 13:41:25"),
    (3, "IN/1/2026/00003", "incoming", "Staff Promotion List", "Audit Service Ghana", None, None, None, None, 1, 1, 3, 2, "normal", "registered", None, None, 2, 1, 0, "2026-11-21 13:41:26", "2026-11-21 13:41:26"),
    (4, "IN/2/2026/00004", "incoming", "fghj", "dfghj", None, None, None, None, 2, 3, 1, 2, "normal", "registered", None, None, 2, 1, 0, "2026-11-21 14:45:08", "2026-11-21 14:45:08"),
    (5, "IN/1/2026/00005", "incoming", "fghj", "dfghj", None, None, None, None, 1, 1, 1, 2, "normal", "registered", None, None, 2, 1, 0, "2026-11-21 15:12:08", "2026-11-21 15:12:08"),
]

MOVEMENTS = [
    (1, 1, 3, 2, 2, 3, "Forwarded for HR review", None, "2026-11-21 12:29:41"),
    (2, 2, None, 3, None, 2, "Document Registered", "Initial registration into the system", "2026-11-21 13:41:25"),
    (3, 3, None, 3, None, 2, "Document Registered", "Initial registration into the system", "2026-11-21 13:41:26"),
    (4, 4, None, 1, None, 2, "Document Registered", "Initial registration into the system", "2026-11-21 14:45:08"),
    (5, 5, None, 1, None, 2, "Document Registered", "Initial registration into the system", "2026-11-21 15:12:08"),
    (6, 5, 1, 3, 2, 2, "fg", "Forwarded via UI", "2026-11-21 15:12:40"),
    (7, 5, 1, 3, 2, 2, "g", "Forwarded via UI", "2026-11-21 15:13:47"),
    (8, 5, 1, 3, 2, 2, "j", "Forwarded via UI", "2026-11-21 15:17:17"),
    (9, 3, 3, 2, 2, 3, "gh", "Forwarded via UI", "2026-11-21 15:17:50"),
    (10, 4, 1, 3, 2, 2, "ghj", "Forwarded via UI", "2026-11-21 15:18:02"),
]


def drop_legacy_schema(engine: Engine) -> None:
    with engine.begin() as connection:
        connection.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        for table in LEGACY_TABLES:
            connection.execute(text(f"DROP TABLE IF EXISTS `{table}`"))
        connection.execute(text("SET FOREIGN_KEY_CHECKS=1"))


def create_legacy_schema(engine: Engine) -> None:
    with engine.begin() as connection:
        for statement in DDL:
            connection.execute(text(statement))
        connection.execute(
            text(
                "INSERT INTO roles (id, name, description, created_at) "
                "VALUES (:id, :name, :description, :created_at)"
            ),
            [
                {"id": r[0], "name": r[1], "description": r[2], "created_at": r[3]}
                for r in ROLES
            ],
        )
        connection.execute(
            text(
                "INSERT INTO departments (id, name, code, description, is_active, created_at) "
                "VALUES (:id, :name, :code, :description, :is_active, :created_at)"
            ),
            [
                {
                    "id": r[0],
                    "name": r[1],
                    "code": r[2],
                    "description": r[3],
                    "is_active": r[4],
                    "created_at": r[5],
                }
                for r in DEPARTMENTS
            ],
        )
        connection.execute(
            text(
                "INSERT INTO classifications (id, name, security_level, is_active) "
                "VALUES (:id, :name, :security_level, :is_active)"
            ),
            [
                {"id": r[0], "name": r[1], "security_level": r[2], "is_active": r[3]}
                for r in CLASSIFICATIONS
            ],
        )
        connection.execute(
            text(
                "INSERT INTO document_types (id, name, is_active) "
                "VALUES (:id, :name, :is_active)"
            ),
            [{"id": r[0], "name": r[1], "is_active": r[2]} for r in DOCUMENT_TYPES],
        )
        connection.execute(
            text(
                "INSERT INTO users (id, username, full_name, email, password_hash, role_id, "
                "department_id, is_active, must_change_password, created_at) VALUES "
                "(:id, :username, :full_name, :email, :password_hash, :role_id, "
                ":department_id, :is_active, :must_change_password, :created_at)"
            ),
            [
                {
                    "id": r[0],
                    "username": r[1],
                    "full_name": r[2],
                    "email": r[3],
                    "password_hash": r[4],
                    "role_id": r[5],
                    "department_id": r[6],
                    "is_active": r[7],
                    "must_change_password": r[8],
                    "created_at": r[9],
                }
                for r in USERS
            ],
        )
        connection.execute(
            text(
                "INSERT INTO documents (id, reference_number, direction, title, sender, "
                "recipient, date_received, date_dispatched, due_date, document_type_id, "
                "classification_id, department_id, responsible_officer_id, priority, status, "
                "file_reference, description, created_by, version, is_archived, created_at, "
                "updated_at) VALUES (:id, :reference_number, :direction, :title, :sender, "
                ":recipient, :date_received, :date_dispatched, :due_date, :document_type_id, "
                ":classification_id, :department_id, :responsible_officer_id, :priority, "
                ":status, :file_reference, :description, :created_by, :version, :is_archived, "
                ":created_at, :updated_at)"
            ),
            [
                {
                    "id": r[0],
                    "reference_number": r[1],
                    "direction": r[2],
                    "title": r[3],
                    "sender": r[4],
                    "recipient": r[5],
                    "date_received": r[6],
                    "date_dispatched": r[7],
                    "due_date": r[8],
                    "document_type_id": r[9],
                    "classification_id": r[10],
                    "department_id": r[11],
                    "responsible_officer_id": r[12],
                    "priority": r[13],
                    "status": r[14],
                    "file_reference": r[15],
                    "description": r[16],
                    "created_by": r[17],
                    "version": r[18],
                    "is_archived": r[19],
                    "created_at": r[20],
                    "updated_at": r[21],
                }
                for r in DOCUMENTS
            ],
        )
        connection.execute(
            text(
                "INSERT INTO document_movements (id, document_id, from_department_id, "
                "to_department_id, from_user_id, to_user_id, action_taken, remarks, moved_at) "
                "VALUES (:id, :document_id, :from_department_id, :to_department_id, "
                ":from_user_id, :to_user_id, :action_taken, :remarks, :moved_at)"
            ),
            [
                {
                    "id": r[0],
                    "document_id": r[1],
                    "from_department_id": r[2],
                    "to_department_id": r[3],
                    "from_user_id": r[4],
                    "to_user_id": r[5],
                    "action_taken": r[6],
                    "remarks": r[7],
                    "moved_at": r[8],
                }
                for r in MOVEMENTS
            ],
        )
