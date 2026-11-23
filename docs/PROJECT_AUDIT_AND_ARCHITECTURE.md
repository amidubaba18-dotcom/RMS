# Records Management & Document Tracking System

## Project Audit, Revised Architecture and Phased Implementation Plan

**Status:** Proposal v1, with Phase 1 implemented. See `docs/PHASE1_REPORT.md`.
**Date:** 21 November 2026
**Prepared after:** full source inspection, MySQL schema/data inspection, and environment checks.

> **Update (23 November 2026):** the frontend decision was confirmed as FastAPI +
> Jinja2. Phase 1 (foundation, schema, migrations, seed data, verified legacy
> import and automated tests) is complete. The original PySide6 application has
> been moved to `legacy/`. The role matrix in section 14 still requires approval
> before Phase 2.

---

## 1. Executive summary

The existing project is a **PySide6 desktop prototype** built on SQLAlchemy, PyMySQL, MySQL and bcrypt. It has a usable foundation:

- working database connection and seed data;
- bcrypt password hashing and a basic login service;
- a transactional document-registration service;
- a basic forwarding dialog;
- a dashboard with a few real database counts.

It does **not** yet cover most of the required system. The largest gaps are records management, archival management, electronic file storage/versioning, permission enforcement, web security, audit implementation, reporting, backup/restore, migrations and automated tests.

The audit also found several **defects in the existing behaviour**, not just missing features. The most serious are:

1. A MySQL root password is hardcoded in source.
2. Forwarding writes a movement record but **does not persist the document's new department/officer** because two different SQLAlchemy sessions are involved. The database already contains evidence of this.
3. Reference-number generation is race-prone and uses an inconsistent format.
4. Forwarding and receipt acknowledgement are conflated; there is no receipt event.
5. Dashboard "overdue" is hardcoded to `0`, and "pending" counts a status that is never set.
6. There is no permission enforcement at all: any logged-in user can see and forward every document.
7. The `audit_logs` table exists but has no model, service, or UI, and is empty.
8. The ORM declares foreign keys that the actual MySQL tables do not have.

**Recommended direction:** keep the old implementation under `legacy/` as reference, build the new LAN web application in `app/` using FastAPI + Jinja2 + Bootstrap, create a clean `records_db_v2` schema through Alembic, and import the existing data with a verified, reversible migration script. The current `records_db` remains untouched as a rollback copy.

This document proposes the architecture and a seven-phase plan. Implementation should begin only after approval of the decisions in section 14.

---

## 2. Audit scope and method

The following was inspected:

- every Python source file in `core/` and `ui/`;
- `main.py`, `requirements.txt`, `setup_passwords.py` and the manual test scripts;
- the live MySQL `records_db` schema (`SHOW CREATE TABLE`), row counts and representative data;
- the Python environment and installed packages;
- MySQL service configuration and client-tool locations;
- local network addresses relevant to LAN access.

No production data was modified during the audit.

---

## 3. Current architecture

### 3.1 Runtime shape

```
PySide6 windows (ui/)
        |
        v
Service classes (core/auth_service.py, core/document_service.py)
        |
        v
SQLAlchemy ORM models (core/models.py)
        |
        v
MySQL 8.0.46 database "records_db"
```

`main.py` starts a PySide6 `QApplication`, shows `LoginWindow`, and on success opens `DashboardWindow`. This is a single-user desktop process. There is no HTTP server, no browser interface, no session layer, and no file storage layer.

### 3.2 Source inventory

| Path | Purpose | Assessment |
|---|---|---|
| `main.py` | PySide6 entry point | Desktop-only; cannot serve a phone browser |
| `core/database.py` | Engine, session factory, Base | Works, but contains a hardcoded root password |
| `core/models.py` | 8 ORM models | Useful concepts; incomplete and drifted from the live schema |
| `core/security.py` | bcrypt hash/verify | Reusable; needs policy and error handling |
| `core/auth_service.py` | Login check | Reusable logic; no lockout, session, audit or password change |
| `core/document_service.py` | Reference generation + registration | Transaction pattern is reusable; numbering is defective |
| `ui/login_window.py` | Login form | Visual idea reusable; not web |
| `ui/dashboard_window.py` | Sidebar, KPI cards, recent table | Visual idea reusable; counts are partly wrong; inert buttons |
| `ui/register_dialog.py` | Registration form | Field set reusable; missing dates, priority, validation |
| `ui/forward_dialog.py` | Forwarding form | Contains the session bug; needs service rewrite |
| `setup_passwords.py` | Bulk-resets every password | Dangerous; must not be carried forward |
| `test_*.py` | Manual smoke scripts | Not automated tests; write to the live DB with hardcoded IDs |
| `requirements.txt` | 3 packages | Incomplete; no web stack, no test stack |

### 3.3 Live database inventory

Database: `records_db`, MySQL 8.0.46, InnoDB, `utf8mb4_unicode_ci`.

| Table | Rows | Notes |
|---|---:|---|
| `roles` | 5 | Administrator, Records Officer, Department Officer, Management, Auditor |
| `departments` | 5 | Administration, HR, Records, Finance, IT |
| `users` | 3 | `admin`, `records1`, `hr_officer` |
| `document_types` | 6 | Letter, Memo, Circular, Report, Application, Contract |
| `classifications` | 4 | Mixes security levels with record-category concepts |
| `documents` | 5 | Includes test/gibberish titles |
| `document_movements` | 10 | Includes repeated forwards caused by the location bug |
| `audit_logs` | 0 | Table exists; no ORM model or service |

### 3.4 Environment findings

| Item | Finding |
|---|---|
| OS | Windows |
| Python | 3.14.5 |
| Installed (relevant) | SQLAlchemy 2.1.9, PyMySQL 1.1.0, bcrypt 5.0.0, PySide6 |
| Not installed | FastAPI, Alembic, openpyxl, pytest, Jinja2, python-multipart |
| MySQL | 8.0.46 running as service `MySQL80` |
| MySQL install | `C:\mysql\mysql-8.0.46-winx64` |
| `mysqldump` / `mysql` | Available at `C:\mysql\mysql-8.0.46-winx64\bin\`; not on `PATH` |
| Other clients | MySQL 9.6 and Workbench clients also present |
| LAN IPv4 | `10.146.255.27` (Wi-Fi, /24) |
| Tailscale IPv4 | `100.126.100.62` (optional remote access) |

**Environment risk:** Python 3.14 is very new. All proposed dependencies should install in a project virtual environment; if any wheel is unavailable, fall back to Python 3.13 for the project venv. This does not affect the architecture.

**Environment note:** one audit connection was dropped with `WinError 10053` while several concurrent connections were being opened. This may be transient, but MySQL stability and `max_connections` should be verified before concurrency testing.

---

## 4. What already works and should be preserved

These behaviours are real and worth carrying into the new application:

1. **Database connectivity and session pattern.** `create_engine` + `sessionmaker` + `Base` is the correct foundation. The new app will use the same pattern with a dependency-managed request session.
2. **bcrypt hashing and verification.** `core/security.py` uses bcrypt directly (not passlib), which is the right choice. It will be ported and extended.
3. **Login checks.** Username lookup, active-account check and password verification are correct in principle.
4. **Transactional registration.** `register_document` commits the document and its initial movement together and rolls back on failure. That transactional discipline will be kept.
5. **Basic dashboard queries.** Total and incoming counts are real SQL counts, not hardcoded.
6. **Movement concept.** Recording from/to department and officer is the right domain concept; it needs a proper event model and receipt separation.
7. **Seed data.** The roles, departments, document types and users are a useful starting point for the migrated system.
8. **UI information architecture.** Sidebar, KPI cards and recent-document table translate well to a responsive web layout.

---

## 5. What is incomplete

| Area | Current state |
|---|---|
| Document tracking | Register, list and forward only. No receipt, completion, overdue workflow, due dates, priority UI, attachments or full history view. |
| Reference numbers | Hardcoded format, no admin configuration, no reliable sequence. |
| Search | Search button exists but does nothing. |
| Reports | Reports button exists but does nothing. |
| Logout | Button exists but does nothing. |
| Records management | Entire module absent. No categories, files, documents, metadata, uploads or versions. |
| Archival management | Entire module absent. No transfers, locations, retention, retrieval or disposal. |
| File storage | No managed storage directory, no uploads, no preview/download. |
| Users and access | No user administration, role/permission management, activation UI, password change/reset, lockout or session management. |
| Confidentiality | No enforcement. Every authenticated user sees every document. |
| Audit | Table only; no model, service, UI, or login/activity logging. |
| Backup/restore | Absent. |
| Migrations | No Alembic; schema was created manually. |
| Tests | Manual scripts only; no pytest suite. |
| Deployment | No `.env`, no run script, no LAN/firewall/phone instructions, no HTTPS option. |
| Documentation | No README, no operational guide. |

---

## 6. Defects found

Severity: **Critical** = data loss/security/core scope; **High** = incorrect behaviour or major requirement gap; **Medium** = maintainability/robustness; **Low** = polish.

| # | Severity | Defect | Evidence / consequence |
|---|---|---|---|
| 1 | Critical | Hardcoded MySQL root credentials in source | `core/database.py` contains `DB_USER = "root"` and a literal password. The app runs with full database privileges. |
| 2 | Critical | Forwarding does not persist the new location | `ui/forward_dialog.py` creates a new session, adds the movement, but mutates `self.document` which belongs to the dashboard's different session. The movement commits; the document update does not. DB evidence: document 3's latest movement targets department 2, but the document still says department 3. Document 5 has three forwards all originating from department 1. |
| 3 | Critical | No permission enforcement | Dashboard queries all documents; forwarding accepts any document. Role names are labels only. Confidential files would be exposed to every user in a web deployment. |
| 4 | Critical | Reference-number generation is race-prone and inconsistent | `core/document_service.py` locks the last document row and derives the next number from it. This does not prevent two concurrent inserts from choosing the same number, derives the sequence across unrelated scopes, can raise `ValueError` on a non-numeric suffix, and uses the numeric type ID in the reference. Live refs are inconsistent: `ADM/LET/2026/00001`, `IN/1/2026/00002`, etc. |
| 5 | Critical | Records, archival and file storage are absent | The required core modules do not exist. |
| 6 | Critical | No web session/CSRF/security layer | The desktop app has no HTTP surface. A naive port would expose state-changing GET/POST endpoints without CSRF, secure cookies, rate limiting or session revocation. |
| 7 | Critical | No backup/restore | No database dump, no document-storage backup, no restore procedure. |
| 8 | High | Forwarding and receipt acknowledgement are conflated | `DocumentMovement` is used for both. There is no receipt table, no acknowledgement timestamp/user, and no separate event. |
| 9 | High | Movement remarks are reversed/meaningless | `action_taken` stores free-text user remarks while `remarks` is hardcoded to `"Forwarded via UI"`. |
| 10 | High | Dashboard overdue is fake | `ui/dashboard_window.py` sets the overdue card to `"0"`. |
| 11 | High | Dashboard pending is effectively always zero | It counts `status == 'pending_action'`, but no code path sets that status. |
| 12 | High | Outgoing KPI missing | Dashboard has total/incoming/pending/overdue only. |
| 13 | High | Schema drift between ORM and database | `core/models.py` declares foreign keys for `documents`, but `SHOW CREATE TABLE documents` has no FK constraints and no indexes for those columns. The live schema was not created from the current ORM metadata. |
| 14 | High | Movement history can be cascade-deleted | `DocumentMovement.document_id` uses `ON DELETE CASCADE`, contradicting the requirement to protect movement history. |
| 15 | High | Audit table is unimplemented | `audit_logs` has no ORM model, no service, no UI, and zero rows. It also lacks old/new value details. |
| 16 | High | No search or reports | Buttons are inert. |
| 17 | High | No user/password administration | No create/edit/deactivate, no password change/reset, no role management, no department/type/classification management. |
| 18 | High | `requirements.txt` is incomplete | Missing FastAPI, Uvicorn, Jinja2, Alembic, python-multipart, openpyxl, pytest, httpx, etc. PySide6 is installed but not listed. |
| 19 | Medium | Classification table conflates two concepts | `classifications` contains "Subject File", "Confidential File", "Personal File", "Archival Record". These are a mix of security classification and record category. |
| 20 | Medium | Archival is modelled as a boolean | `documents.is_archived` and `status='archived'` conflate tracking with archival and cannot represent transfers, locations, retention, retrieval or disposal. |
| 21 | Medium | `must_change_password` is never enforced | Users can keep using the bulk-reset test password indefinitely. |
| 22 | Medium | Login reveals account state | A deactivated account returns a different message from an invalid password, enabling username enumeration. |
| 23 | Medium | No login lockout/rate limiting | Unlimited password attempts. |
| 24 | Medium | No timezone/date policy | `TIMESTAMP` server defaults with no configured timezone; due-date logic is absent. |
| 25 | Medium | No pagination | Lists would load everything. |
| 26 | Medium | `documents.version` is unused | No optimistic locking or edit-conflict protection. |
| 27 | Medium | Manual test scripts mutate the live DB | `test_documents.py` uses hardcoded IDs and inserts test rows; `setup_passwords.py` resets every user's password. |
| 28 | Medium | No structured error logging | Exceptions are printed or shown in dialogs; no request/error log. |
| 29 | Low | No health/readiness endpoint | Operational visibility is absent. |
| 30 | Low | No README/run/deployment instructions | Cannot be operated by anyone else. |

### 6.1 Important data-integrity observation

The live data already demonstrates defect #2:

- Document 3: latest movement goes to department 2, but `documents.department_id` is still 3.
- Document 5: three successive movements all originate from department 1, because the document's location never changed.
- Document 1: a movement targets department 2, while the document remains in department 3.

The migration will **repair current location from the latest movement**, not trust the stale `documents.department_id`. It will not fabricate receipt acknowledgements for legacy forwards; those will be marked as legacy movements without a receipt.

---

## 7. Revised architecture

### 7.1 Architectural principles

1. **Local-first and lightweight.** One FastAPI process, one MySQL instance, one managed storage directory. No cloud, no Redis, no message queue, no microservices.
2. **Server-rendered, mobile-responsive UI.** Jinja2 templates + Bootstrap 5, vendored locally. Small vanilla JavaScript for dependent selects, modals and confirmations. No SPA build chain.
3. **Relational integrity in MySQL.** Foreign keys, unique constraints, check constraints and indexes. The application does not rely on UI validation alone.
4. **Service-layer transactions.** Every operation that changes related rows is one transaction. Row locks are used for sequences and state transitions.
5. **Explicit access control.** Permission-based roles, department scoping, security classification clearance, and per-file access grants.
6. **Append-only history.** Movement, receipt, audit and archive-event history is never updated or deleted by normal application code. Database triggers reinforce this for the most sensitive tables.
7. **Immutable document versions.** Replacing a filed document adds a version; it never overwrites the previous file.
8. **Configuration over code.** Reference formats, categories, departments, document types, classifications, retention defaults and settings are database-driven and administrator-editable.
9. **Secrets only in environment variables.** No credentials in source. Separate least-privilege MySQL users for runtime, migrations and backups.
10. **Reversible migration.** Build a clean v2 schema, import legacy data, keep the old database untouched until acceptance.

### 7.2 Non-goals

To keep the system maintainable, the first release will **not** include:

- public internet deployment or cloud hosting;
- email/SMS notifications;
- OCR or automatic document classification;
- a separate search engine (Elasticsearch/Meilisearch);
- an SPA framework or native mobile app;
- digital signatures/PKI beyond TLS;
- workflow designer/business-process engine;
- multi-tenant organisation support.

These can be added later without changing the core schema.

### 7.3 Proposed technology stack

| Layer | Choice | Why |
|---|---|---|
| Web framework | FastAPI | Already agreed; async-capable, simple dependency injection, good docs |
| Templates | Jinja2 | Server-rendered pages; no SPA build tooling |
| CSS/UI | Bootstrap 5, vendored locally | Responsive on phone; works without internet |
| JS | Small vanilla modules | Dependent selects, confirmations, file preview; no framework |
| ORM | SQLAlchemy 2.x | Existing skill/code; explicit transactions and relationships |
| Migrations | Alembic | Reproducible schema; no manual DDL |
| Database | MySQL 8.0 (InnoDB, utf8mb4) | Already installed; relational integrity |
| Password hashing | bcrypt (direct) | Existing approach; avoid passlib/bcrypt compatibility issues |
| Sessions | Opaque token cookie + DB-backed `user_sessions` | Revocable, no Redis, survives restart |
| CSRF | Per-session token in forms | Required for cookie-based auth |
| Excel | openpyxl | Pure Python, no Office dependency |
| File type detection | `filetype` (pure Python) + extension allowlist | Avoid native libmagic dependency on Windows |
| Tests | pytest + FastAPI TestClient + MySQL test DB | Tests real locks/constraints, not SQLite approximations |
| Server | Uvicorn, one worker | Lightweight LAN deployment; DB-backed sessions allow more later |

### 7.4 Proposed project layout

```
DocumentsRecordsSystem/
├── app/
│   ├── main.py                  # FastAPI app factory, middleware, routers
│   ├── config.py                # env-backed settings
│   ├── db.py                    # engine, session dependency, Base
│   ├── models/                  # SQLAlchemy models by domain
│   │   ├── identity.py
│   │   ├── organisation.py
│   │   ├── tracking.py
│   │   ├── records.py
│   │   ├── archive.py
│   │   ├── storage.py
│   │   └── audit.py
│   ├── schemas/                 # form/validation schemas
│   ├── services/                # business logic and transactions
│   │   ├── auth.py
│   │   ├── numbering.py
│   │   ├── tracking.py
│   │   ├── records.py
│   │   ├── archive.py
│   │   ├── access.py
│   │   ├── storage.py
│   │   ├── dashboard.py
│   │   ├── reports.py
│   │   ├── audit.py
│   │   └── backup.py
│   ├── routers/                 # HTTP endpoints by module
│   ├── security/                # passwords, sessions, CSRF, headers
│   ├── templates/               # Jinja2 pages and partials
│   ├── static/                  # vendored Bootstrap, app CSS/JS
│   └── utils/                   # dates, pagination, filenames, MIME
├── alembic/
│   ├── env.py
│   └── versions/
├── scripts/
│   ├── create_admin.py
│   ├── import_legacy.py
│   ├── backup.py
│   ├── restore_backup.py
│   └── check_environment.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_access.py
│   ├── test_numbering.py
│   ├── test_tracking.py
│   ├── test_records.py
│   ├── test_archive.py
│   ├── test_reports.py
│   ├── test_backup.py
│   └── test_legacy_import.py
├── storage/                     # managed uploads (not web-served directly)
├── backups/                     # database + storage backups
├── legacy/                      # preserved PySide6 implementation
├── docs/
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
├── requirements-dev.txt
├── run.ps1
└── README.md
```

### 7.5 Runtime component diagram

```
Phone / laptop browser
        |
        | HTTP(S) on private LAN
        v
Uvicorn + FastAPI
  ├── TrustedHost / security headers / CSRF
  ├── Session auth (DB-backed) + permission checks
  ├── Jinja2 templates + local Bootstrap
  ├── Routers: dashboard, tracking, records, archive, search, reports, admin
  └── Services (transactions, row locks, audit)
        |
        ├── MySQL 8.0  (metadata, users, history, audit)
        └── Managed storage directory (uploaded files, relative paths in DB)
```

### 7.6 Security architecture

**Authentication**

- Username + password; bcrypt cost 12.
- Generic failure message for unknown user, wrong password, or inactive account (after correct password, an inactive message may be shown; otherwise generic).
- Failed-attempt counter per username and IP, configurable lockout (default: 5 failures → 15 minutes).
- Successful login updates `last_login_at`, resets failures, creates a new session, and audits the event.
- `must_change_password` forces a password change before any other page.
- Password change requires the current password and revokes other sessions.
- Password reset uses a one-time, hashed, expiring token generated by an administrator; no email dependency. The admin can copy the reset link to the user.

**Sessions**

- Random 32-byte opaque token in an `HttpOnly`, `SameSite=Lax` cookie; `Secure` when HTTPS is enabled.
- Only a SHA-256 hash of the token is stored in `user_sessions`.
- Absolute lifetime (default 12 hours) and idle timeout (default 30 minutes).
- Logout and deactivation revoke sessions.
- Session rotation on login and privilege change.

**CSRF**

- Per-session token in every state-changing form.
- Verified with `secrets.compare_digest` on POST/PUT/PATCH/DELETE.
- Rejection returns 403 and is audited.

**Authorization**

- Permission codes attached to roles (`role_permissions`).
- Department scoping enforced in the query layer, not just the template.
- Security classification clearance (`users.clearance_level`) compared with `security_classifications.rank`.
- Per-file access grants for exceptions and confidential personal files.
- Template checks hide unavailable actions, but services re-check every action.

**Transport**

- Default: HTTP on a trusted private LAN, bound to `0.0.0.0`, firewall restricted to the Private profile.
- Recommended: self-signed HTTPS for the laptop/phone, with `COOKIE_SECURE=true`; phone trusts the certificate once.
- Optional: Tailscale HTTPS if remote access is ever needed; still no public exposure.
- The residual risk of plain HTTP on Wi-Fi (credential sniffing) will be stated explicitly in the README.

**Headers**

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: same-origin`
- `Permissions-Policy` disabling camera/microphone/geolocation (file picker still works)
- Content-Security-Policy allowing only self-hosted assets; no inline scripts.
- HSTS only when HTTPS is enabled.

**Uploads**

- Extension allowlist and MIME sniffing; reject executables, HTML, SVG and scripts.
- Default allowed: PDF, PNG, JPEG, WEBP, DOCX, XLSX, CSV, TXT. Previewable: PDF, PNG, JPEG, WEBP.
- Configurable maximum size (default 25 MB), enforced while streaming.
- Files stored outside the web root with generated UUID names; original filename kept only as metadata.
- Path traversal prevented by resolving against the storage root.
- Downloads always go through an authorization-checked endpoint.
- Non-previewable files are served as attachments; previewable files are served inline with `nosniff`.
- SHA-256 checksum stored for integrity and backup verification.

**Database privileges**

- `records_app`: SELECT/INSERT/UPDATE/DELETE on the app schema only.
- `records_migrator`: DDL privileges for Alembic.
- `records_backup`: SELECT, LOCK TABLES, SHOW VIEW, TRIGGER, EVENT for `mysqldump`.
- The application never connects as `root`.

### 7.7 Reference-number architecture

A dedicated configuration and sequence design replaces the hardcoded generator.

**`reference_formats`**

- `code` (e.g. `tracking`, `record_file`, `archive_transfer`)
- `name`
- `template` (e.g. `{direction}/{dept}/{year}/{seq}`, `{category}/{year}/{seq}`, `ARC/{year}/{seq}`)
- `padding` (default 5)
- `reset_yearly` (default true)
- `is_active`
- Admin-editable with a live preview and placeholder validation.

**`number_sequences`**

- `format_id`, `year`, `scope_key`, `next_value`
- Unique on `(format_id, year, scope_key)`.
- Allocation locks the sequence row with `SELECT ... FOR UPDATE`, increments it, and commits with the business record.
- If the row does not exist, it is created inside the transaction; duplicate-key races retry.
- The unique constraint on `documents.reference_number` / `record_files.file_number` is the final safeguard.
- Existing reference numbers are preserved. New formats apply only to new records.
- Legacy import seeds sequences from the maximum numeric suffix per direction/year, so new numbers do not look out of sequence.

Examples:

- Incoming: `IN/REC/2026/00006`
- Outgoing: `OUT/ADM/2026/00001`
- Personal file: `PF/2026/00001`
- Archive transfer: `ARC/2026/00001`

### 7.8 File storage and versioning architecture

```
Upload -> temp file -> size/type/hash validation -> stored_files row
       -> atomic move to storage/YYYY/MM/<uuid>.<ext>
       -> document_versions row (version 1..n)
       -> update record_documents.current_version_id
```

- One `stored_files` row per physical file; immutable.
- A `record_document` has many `document_versions`; replacing a document creates a new version.
- The previous version remains downloadable to authorised users.
- A filed document is distinct from a record file/folder:
  - `record_files` = the file/folder with metadata.
  - `record_documents` = an individual document inside that file.
  - `document_versions` = the electronic renditions of that document.
- Tracking attachments use the same `stored_files` table but a separate link table; they do not automatically become filed records.
- An optional `document_filing_links` association connects a tracked document to a filed document. It is created deliberately, never automatically.

### 7.9 Archival workflow

Archival is a workflow, not a boolean:

1. **Transfer**: an active/closed record file is transferred to an archive category and physical archive location. A reason, archival date, retention period and disposal due date are recorded. The file status becomes `archived`.
2. **Retrieval**: an archived file is checked out to a named person with a purpose and expected return date. The transfer status becomes `on_loan`.
3. **Return**: the file is returned and received by a named officer. The retrieval row gets `returned_at`; the transfer returns to `in_archive`.
4. **Disposal eligibility**: a file becomes eligible when its disposal due date has passed, it is in the archive, it is not on loan, and no disposal has been approved/executed.
5. **Disposal decision**: an authorised officer records `approved`, `rejected` or `executed`, with a reason and certificate reference. Metadata and the disposal register are retained; content purge is a separate, explicit action.
6. **Return to active filing**: recorded as a transfer status change with a reason, preserving the full history.

Restricted access applies to archived files: `archive.view` permission, classification clearance, department/ACL check, and audit on every view/download/retrieval.

### 7.10 Audit and history protection

- `audit_logs` is append-only, with actor snapshot, IP, user agent, request ID and old/new JSON changes.
- Sensitive actions audited: login/logout/failures, user/role/permission changes, document create/edit/cancel/forward/receipt/complete, record category/file/document changes, uploads/downloads/replacements, access grants, archive transfer/retrieval/return/disposal, report exports, backup/restore.
- `document_movements`, `document_receipts` and `audit_logs` are protected by `BEFORE UPDATE` / `BEFORE DELETE` triggers that raise an error. Corrections are made by appending a reversal/correction event, not by rewriting history.
- Foreign keys use `ON DELETE RESTRICT` for all history and domain rows. There are no hard-delete endpoints for documents, movements, receipts, record files or archive records.
- Users and categories are deactivated, not deleted.

### 7.11 Backup and restore architecture

**Backup**

- Admin-only UI to create, list and download backups.
- Full backup = `mysqldump` SQL + zip of the managed storage directory + `manifest.json`.
- Manifest contains app version, Alembic revision, timestamp, database name, SQL SHA-256, storage file count and checksums.
- Credentials supplied via a temporary restricted `--defaults-extra-file`, not the command line.
- `backup_jobs` records status, size, checksum, creator and errors.
- Configurable retention (default: keep 14 daily + 8 weekly).
- Backups live outside the web root and are downloadable only by administrators; every download is audited.

**Restore**

- Restore is deliberately a **CLI operation with the application stopped**, because replacing a live database and storage tree is unsafe.
- `scripts/restore_backup.py` verifies the manifest and checksums, backs up the current state, imports the SQL with the MySQL client, replaces storage, and runs `alembic upgrade head` if required.
- Requires an explicit typed confirmation.
- Automated test restores into a separate test database and temporary storage directory.
- If a UI-triggered restore is required later, it will run in a maintenance mode and terminate the server process after completion; it will not attempt an in-process hot restore.

### 7.12 Search and reporting

- Global search across tracked documents and record files, respecting permissions before results are counted or returned.
- Advanced filters: reference/file number, title, sender, recipient, department, officer, date range, status, category, classification.
- SQL `LIKE` with escaped wildcards and indexed columns for exact/prefix filters. For the expected LAN data volume this is sufficient; FULLTEXT can be added later without schema redesign.
- Excel reports generated with openpyxl: tracking register, filing register, movement history, overdue documents, archival register, audit log.
- Each export includes filters, generated-by, generated-at and scope; exports are audited.

### 7.13 Dashboard

All figures come from SQL queries in a dashboard service:

- Tracking: total, incoming, outgoing, pending action, awaiting receipt, overdue, completed this month.
- Recent registrations and recent movements (permission-scoped).
- Records: categories, files, documents, files by department, confidential/personal counts where permitted.
- Archive: archived files, on loan, disposal due/eligible, recent transfers.
- Department summaries: grouped counts for tracking and records.
- Empty states show real zeros and "no data", never fake values.
- `today` is injected into the service so date-based tests are deterministic.

---

## 8. Revised database schema

### 8.1 Conventions

- MySQL 8.0, InnoDB, `utf8mb4_unicode_ci`.
- `BIGINT` primary keys for high-volume tables; `INT` for small lookup tables.
- `DATETIME(6)` in UTC for system timestamps; `DATE` for business dates.
- `VARCHAR` + CHECK constraints instead of native MySQL ENUMs (easier migrations, same validation).
- `ON DELETE RESTRICT` for domain/history; `SET NULL` only for audit actor references; `CASCADE` only for pure join tables.
- `created_at`, `updated_at`, `created_by`, `updated_by` where meaningful.
- `row_version` on mutable domain tables for optimistic locking.
- No soft-delete boolean as a substitute for a lifecycle status.
- Indexes on every foreign key and every frequent filter/sort column.
- All schema changes via Alembic; no `Base.metadata.create_all()` in production.

### 8.2 Entity-relationship overview

#### Identity and access

```mermaid
erDiagram
    ROLES ||--o{ USERS : assigns
    ROLES ||--o{ ROLE_PERMISSIONS : has
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : grants
    DEPARTMENTS ||--o{ USERS : employs
    USERS ||--o{ USER_SESSIONS : opens
    USERS ||--o{ LOGIN_ATTEMPTS : attempts
    USERS ||--o{ PASSWORD_RESET_TOKENS : receives
    USERS ||--o{ AUDIT_LOGS : acts
```

#### Document tracking

```mermaid
erDiagram
    DEPARTMENTS ||--o{ DOCUMENTS : owns
    USERS ||--o{ DOCUMENTS : responsible
    DOCUMENT_TYPES ||--o{ DOCUMENTS : types
    SECURITY_CLASSIFICATIONS ||--o{ DOCUMENTS : classifies
    DOCUMENTS ||--o{ DOCUMENT_MOVEMENTS : moves
    DOCUMENTS ||--o{ DOCUMENT_RECEIPTS : acknowledges
    DOCUMENT_MOVEMENTS ||--o| DOCUMENT_RECEIPTS : confirmed_by
    DOCUMENTS ||--o{ TRACKING_ATTACHMENTS : attaches
    STORED_FILES ||--o{ TRACKING_ATTACHMENTS : stored_as
    DOCUMENTS ||--o{ DOCUMENT_FILING_LINKS : links
    RECORD_DOCUMENTS ||--o{ DOCUMENT_FILING_LINKS : linked_from
```

#### Records management

```mermaid
erDiagram
    RECORD_CATEGORIES ||--o{ RECORD_CATEGORIES : parent_of
    RECORD_CATEGORIES ||--o{ RECORD_FILES : contains
    DEPARTMENTS ||--o{ RECORD_FILES : responsible
    SECURITY_CLASSIFICATIONS ||--o{ RECORD_FILES : classifies
    RECORD_FILES ||--o{ RECORD_DOCUMENTS : contains
    RECORD_DOCUMENTS ||--o{ DOCUMENT_VERSIONS : versioned_as
    STORED_FILES ||--o{ DOCUMENT_VERSIONS : stored_as
    RECORD_DOCUMENTS }o--|| DOCUMENT_VERSIONS : current_version
    RECORD_FILES ||--o{ RECORD_FILE_EVENTS : history
    RECORD_FILES ||--o{ FILE_ACCESS_GRANTS : grants
    USERS ||--o{ FILE_ACCESS_GRANTS : user_grant
    ROLES ||--o{ FILE_ACCESS_GRANTS : role_grant
```

#### Archival management

```mermaid
erDiagram
    RECORD_FILES ||--o{ ARCHIVE_TRANSFERS : transferred
    ARCHIVE_CATEGORIES ||--o{ ARCHIVE_TRANSFERS : categorises
    ARCHIVE_LOCATIONS ||--o{ ARCHIVE_TRANSFERS : stored_at
    ARCHIVE_TRANSFERS ||--o{ ARCHIVE_RETRIEVALS : retrieved
    ARCHIVE_TRANSFERS ||--o{ ARCHIVE_DISPOSALS : disposal_history
    USERS ||--o{ ARCHIVE_TRANSFERS : authorises
    USERS ||--o{ ARCHIVE_RETRIEVALS : retrieves
```

### 8.3 Table definitions

#### Organisation and configuration

**`departments`**

- `id` PK
- `name` unique, not null
- `code` unique, not null (used in reference numbers)
- `description`
- `parent_id` FK `departments.id`, nullable
- `is_active` default true
- `created_at`, `updated_at`

**`document_types`**

- `id` PK
- `name` unique, not null
- `code` unique, not null (e.g. `LET`, `MEMO`)
- `is_active`
- `created_at`

**`security_classifications`**

- `id` PK
- `name` unique (Public, Internal, Confidential, Restricted)
- `code` unique
- `rank` unique, not null (1–4)
- `description`
- `is_active`

This replaces the old `classifications` table. Old rows are mapped during import; they are not carried forward as categories.

**`reference_formats`**

- `id` PK
- `code` unique (e.g. `tracking`, `record_file`, `archive_transfer`)
- `name`
- `template` not null
- `padding` default 5
- `reset_yearly` default true
- `is_active`
- `created_at`, `updated_at`

**`number_sequences`**

- `id` PK
- `format_id` FK `reference_formats.id` RESTRICT
- `year` smallint
- `scope_key` varchar(160)
- `next_value` int not null default 1
- `updated_at`
- Unique `(format_id, year, scope_key)`

**`app_settings`**

- `key` PK varchar(80)
- `value` text
- `value_type` (`string`, `int`, `bool`, `json`)
- `description`
- `updated_by` FK users SET NULL
- `updated_at`

Business settings (organisation name, timezone, session timeouts, upload limits, allowed extensions, lockout policy, retention defaults, backup retention) live here. Secrets and filesystem paths live in `.env`.

#### Identity and access

**`roles`**

- `id` PK
- `name` unique
- `description`
- `is_system` (protect built-in roles from deletion)
- `department_scoped` (if true, data queries are restricted to the user's department unless a `view_all` permission applies)
- `is_active`
- `created_at`, `updated_at`

**`permissions`**

- `id` PK
- `code` unique (e.g. `tracking.forward`, `records.download`, `admin.backup`)
- `name`
- `description`
- `module`

**`role_permissions`**

- `role_id` FK RESTRICT
- `permission_id` FK RESTRICT
- Composite PK

**`users`**

- `id` PK
- `username` unique, not null
- `full_name` not null
- `email` unique, nullable
- `password_hash` not null
- `role_id` FK roles RESTRICT
- `department_id` FK departments RESTRICT, nullable
- `clearance_level` tinyint not null default 1
- `is_active` default true
- `must_change_password` default true
- `password_changed_at`
- `last_login_at`
- `failed_login_count` default 0
- `locked_until`
- `created_at`, `updated_at`, `deactivated_at`

**`user_sessions`**

- `id` PK
- `token_hash` char(64) unique
- `user_id` FK users RESTRICT
- `csrf_token` char(64)
- `ip_address` varchar(45)
- `user_agent` varchar(255)
- `created_at`
- `last_seen_at`
- `expires_at`
- `revoked_at`
- `revoked_reason`

**`login_attempts`**

- `id` PK
- `username_attempted`
- `user_id` FK users SET NULL, nullable
- `ip_address`
- `user_agent`
- `success`
- `failure_reason`
- `attempted_at`
- Indexes on `(username_attempted, attempted_at)`, `(ip_address, attempted_at)`

**`password_reset_tokens`**

- `id` PK
- `user_id` FK users RESTRICT
- `token_hash` char(64) unique
- `expires_at`
- `used_at`
- `created_by` FK users SET NULL
- `created_at`

**`audit_logs`**

- `id` BIGINT PK
- `actor_user_id` FK users SET NULL, nullable
- `actor_username` snapshot
- `action` varchar(80)
- `entity_type` varchar(50)
- `entity_id` varchar(64)
- `summary` varchar(255)
- `changes` JSON (old/new values, redacted)
- `ip_address`
- `user_agent`
- `request_id`
- `created_at`
- Indexes on `(entity_type, entity_id)`, `(actor_user_id, created_at)`, `(action, created_at)`

Append-only; triggers block UPDATE/DELETE.

#### Shared storage

**`stored_files`**

- `id` BIGINT PK
- `storage_key` varchar(255) unique (relative path)
- `original_filename` varchar(255)
- `mime_type` varchar(120)
- `size_bytes` BIGINT
- `sha256` char(64)
- `uploaded_by` FK users RESTRICT
- `created_at`
- Index on `sha256`

Immutable. Physical files are never overwritten.

#### Document tracking

**`documents`**

- `id` BIGINT PK
- `reference_number` varchar(80) unique not null
- `direction` (`incoming`, `outgoing`) not null
- `title` varchar(255) not null
- `subject` varchar(255) nullable
- `sender` varchar(150) nullable (required for incoming by service validation)
- `recipient` varchar(150) nullable (required for outgoing by service validation)
- `external_reference` varchar(100) nullable (sender's own reference)
- `date_received` date nullable
- `date_dispatched` date nullable
- `due_date` date nullable
- `document_type_id` FK RESTRICT
- `classification_id` FK `security_classifications` RESTRICT
- `owning_department_id` FK departments RESTRICT
- `current_department_id` FK departments RESTRICT
- `responsible_officer_id` FK users RESTRICT, nullable
- `current_officer_id` FK users RESTRICT, nullable
- `custody_state` (`held`, `in_transit`) not null default `held`
- `priority` (`low`, `normal`, `high`, `urgent`) default `normal`
- `status` (`registered`, `pending_action`, `completed`, `closed`, `cancelled`) default `registered`
- `description` text
- `legacy_file_reference` varchar(80) nullable (preserved from the old system; not a link)
- `created_by` FK users RESTRICT
- `created_at`, `updated_at`
- `completed_at`, `completed_by` FK users SET NULL
- `closed_at`
- `row_version` int default 1
- Indexes: `(direction, status)`, `(current_department_id, status)`, `(responsible_officer_id, status)`, `(due_date)`, `(created_at)`, `(title)`, `(sender)`, `(recipient)`

Overdue is computed: `due_date < today AND status IN ('registered','pending_action')`. It is never stored as a fake count.

**`document_movements`**

- `id` BIGINT PK
- `document_id` FK documents RESTRICT
- `movement_type` (`registration`, `forward`, `return`, `recall`, `reassignment`, `completion`, `note`, `closure`) not null
- `from_department_id` FK departments RESTRICT, nullable
- `to_department_id` FK departments RESTRICT, nullable
- `from_user_id` FK users RESTRICT, nullable
- `to_user_id` FK users RESTRICT, nullable
- `action_taken` varchar(255)
- `remarks` text
- `occurred_at` datetime not null
- `recorded_by` FK users RESTRICT
- `receipt_required` boolean default false
- `created_at`
- Index `(document_id, occurred_at)`

Append-only. No update/delete endpoints; triggers block UPDATE/DELETE.

**`document_receipts`**

- `id` BIGINT PK
- `movement_id` FK document_movements RESTRICT, unique
- `document_id` FK documents RESTRICT
- `received_by` FK users RESTRICT
- `received_at` datetime not null
- `remarks` text
- `created_at`

One receipt per forward movement. This is a separate event from the forward. The unique constraint on `movement_id` prevents double acknowledgement.

**`tracking_attachments`** (optional but included)

- `id` BIGINT PK
- `document_id` FK documents RESTRICT
- `stored_file_id` FK stored_files RESTRICT
- `attachment_type` (`scanned_copy`, `supporting_document`)
- `description`
- `uploaded_by` FK users RESTRICT
- `uploaded_at`
- `is_active` default true

**`document_filing_links`**

- `id` BIGINT PK
- `tracking_document_id` FK documents RESTRICT
- `record_document_id` FK record_documents RESTRICT
- `linked_by` FK users RESTRICT
- `linked_at`
- `note`
- Unique `(tracking_document_id, record_document_id)`

This is the only relationship between tracking and filing. It is created explicitly; registration never auto-files a document.

#### Records management

**`record_categories`**

- `id` PK
- `parent_id` FK record_categories RESTRICT, nullable
- `name` varchar(120) not null
- `code` varchar(20) not null
- `description`
- `default_classification_id` FK security_classifications RESTRICT
- `default_retention_months` int nullable
- `is_personal` boolean default false
- `sort_order` int default 0
- `is_active` default true
- `created_by` FK users RESTRICT
- `created_at`, `updated_at`
- Unique `(parent_key, name)` where `parent_key` is a stored generated column `COALESCE(parent_id, 0)` (MySQL permits multiple NULLs in a normal unique index, so the generated column is required to prevent duplicate root names).
- Service prevents cycles and enforces a maximum depth (default 5).

Seed root categories:

| Name | Code | Default classification | Personal | Default retention |
|---|---|---|---|---|
| Personal Files | PF | Restricted | Yes | 84 months |
| Subject Files | SF | Internal | No | 60 months |
| Administrative Files | ADM | Internal | No | 60 months |
| Financial Files | FIN | Confidential | No | 84 months |
| Confidential Files | CONF | Restricted | No | 84 months |
| General Correspondence | GEN | Internal | No | 36 months |
| Other | OTH | Internal | No | 60 months |

Subcategories are administrator-created. Optional demo seed can add the example subcategories (Recruitment, Procurement, Training and Development, Annual Reports) but production setup seeds only the roots.

**`record_files`**

- `id` BIGINT PK
- `file_number` varchar(80) unique not null
- `title` varchar(255) not null
- `category_id` FK record_categories RESTRICT
- `description` text
- `subject` varchar(255)
- `subject_name` varchar(150) (person or organisation the file is about)
- `subject_user_id` FK users RESTRICT, nullable (for staff personal files)
- `opening_date` date not null
- `department_id` FK departments RESTRICT
- `classification_id` FK security_classifications RESTRICT
- `is_personal` boolean default false (copied from category; supports fast filtering)
- `physical_location` varchar(255)
- `status` (`active`, `closed`, `archived`, `pending_disposal`, `disposed`) default `active`
- `retention_period_months` int nullable
- `retention_start_date` date nullable
- `disposal_due_date` date nullable
- `created_by` FK users RESTRICT
- `created_at`, `updated_at`
- `closed_at`
- `row_version` int default 1
- Indexes: `(category_id)`, `(department_id)`, `(classification_id)`, `(status)`, `(file_number)`, `(title)`, `(subject_name)`, `(disposal_due_date)`

**`record_documents`**

- `id` BIGINT PK
- `record_file_id` FK record_files RESTRICT
- `title` varchar(255) not null
- `document_date` date nullable
- `document_type_id` FK document_types RESTRICT, nullable
- `description` text
- `status` (`active`, `superseded`, `archived`, `disposed`) default `active`
- `current_version_id` FK document_versions RESTRICT, nullable (deferred/use_alter due to circular reference)
- `created_by` FK users RESTRICT
- `created_at`, `updated_at`
- `row_version` int default 1
- Indexes: `(record_file_id)`, `(title)`, `(document_date)`

A record file contains many record documents. This is the file/folder vs individual-document distinction required by the brief.

**`document_versions`**

- `id` BIGINT PK
- `record_document_id` FK record_documents RESTRICT
- `version_no` int not null
- `stored_file_id` FK stored_files RESTRICT
- `original_filename` varchar(255)
- `mime_type` varchar(120)
- `size_bytes` BIGINT
- `sha256` char(64)
- `change_note` varchar(500)
- `uploaded_by` FK users RESTRICT
- `uploaded_at`
- Unique `(record_document_id, version_no)`

Old versions are never overwritten. The current version is referenced by `record_documents.current_version_id`.

**`record_file_events`**

- `id` BIGINT PK
- `record_file_id` FK record_files RESTRICT
- `event_type` (`created`, `updated`, `renamed`, `moved_category`, `classification_changed`, `document_added`, `document_version_added`, `archived`, `retrieved`, `returned`, `disposal_eligible`, `disposed`, `access_granted`, `access_revoked`)
- `summary` varchar(255)
- `details` JSON
- `performed_by` FK users SET NULL
- `occurred_at`
- Index `(record_file_id, occurred_at)`

**`file_access_grants`**

- `id` BIGINT PK
- `record_file_id` FK record_files RESTRICT
- `user_id` FK users RESTRICT, nullable
- `role_id` FK roles RESTRICT, nullable
- `permission` (`view`, `download`, `manage`)
- `granted_by` FK users RESTRICT
- `granted_at`
- `expires_at` nullable
- `revoked_at`, `revoked_by` FK users SET NULL
- Check exactly one of `user_id` or `role_id` is set
- Index `(record_file_id)`, `(user_id)`, `(role_id)`

This is how exceptions to department/classification rules are handled, including confidential personal files.

#### Archival management

**`archive_categories`**

- `id` PK
- `name` unique
- `code` unique
- `description`
- `parent_id` FK archive_categories RESTRICT, nullable
- `is_active`
- `created_at`, `updated_at`

**`archive_locations`**

- `id` PK
- `name` unique
- `code` unique
- `building`, `room`, `shelf`, `cabinet`
- `description`
- `is_active`
- `created_at`, `updated_at`

**`archive_transfers`**

- `id` BIGINT PK
- `transfer_number` varchar(80) unique not null
- `record_file_id` FK record_files RESTRICT
- `archive_category_id` FK archive_categories RESTRICT
- `archive_location_id` FK archive_locations RESTRICT
- `archival_date` date not null
- `reason` text not null
- `retention_period_months` int not null
- `retention_start_date` date not null
- `disposal_due_date` date not null
- `authorised_by` FK users RESTRICT
- `transferred_by` FK users RESTRICT
- `status` (`in_archive`, `on_loan`, `returned_to_active`, `disposed`) default `in_archive`
- `notes` text
- `created_at`, `updated_at`
- `row_version` int default 1
- Indexes: `(record_file_id)`, `(status)`, `(disposal_due_date)`

**`archive_retrievals`**

- `id` BIGINT PK
- `archive_transfer_id` FK archive_transfers RESTRICT
- `record_file_id` FK record_files RESTRICT
- `retrieved_by` FK users RESTRICT
- `purpose` text not null
- `retrieved_at` datetime not null
- `expected_return_date` date nullable
- `returned_at` datetime nullable
- `received_by` FK users SET NULL, nullable
- `condition_notes` text
- `created_by` FK users RESTRICT
- `created_at`
- Index `(archive_transfer_id)`, `(returned_at)`

**`archive_disposals`**

- `id` BIGINT PK
- `archive_transfer_id` FK archive_transfers RESTRICT
- `decision` (`eligible`, `approved`, `rejected`, `executed`)
- `decided_by` FK users RESTRICT
- `decided_at` datetime not null
- `reason` text
- `certificate_reference` varchar(100)
- `disposal_date` date nullable
- `created_at`
- Index `(archive_transfer_id)`, `(decision)`

This is the retention/disposal register. It is not a boolean and it is not deleted.

#### Backup

**`backup_jobs`**

- `id` BIGINT PK
- `filename` varchar(255)
- `kind` (`database`, `full`)
- `status` (`running`, `completed`, `failed`)
- `started_at`, `finished_at`
- `size_bytes` BIGINT
- `sha256` char(64)
- `storage_path` varchar(500)
- `created_by` FK users SET NULL
- `error_message` text
- `notes` text
- Index `(created_at)`

---

## 9. Access-control model

### 9.1 Permission codes

| Module | Codes |
|---|---|
| Tracking | `tracking.view`, `tracking.create`, `tracking.forward`, `tracking.receive`, `tracking.complete`, `tracking.close`, `tracking.attach`, `tracking.manage`, `tracking.view_all` |
| Records | `records.view`, `records.create`, `records.manage`, `records.upload`, `records.download`, `records.version`, `records.grant_access`, `records.view_all` |
| Archive | `archive.view`, `archive.transfer`, `archive.retrieve`, `archive.dispose`, `archive.manage` |
| Search/reports | `search.global`, `reports.export` |
| Administration | `admin.users`, `admin.roles`, `admin.departments`, `admin.reference`, `admin.settings`, `admin.backup`, `audit.view` |

### 9.2 Recommended role matrix

| Role | Key permissions | Scope | Clearance |
|---|---|---|---|
| System Administrator | All permissions | Global | 4 (Restricted) |
| Records Officer | Tracking/records/archive operations, reports, audit view; no user/backup/settings administration by default | Global view, but confidential still requires clearance/ACL | 3 (Confidential) |
| Department Officer | Tracking and records operations within own department; no archive transfer/disposal | Department-scoped | 2 (Internal) |
| Management | Read-only tracking/records/archive, reports, global view | Global view | 3 (Confidential) |
| Auditor | Read-only all modules, audit view, reports; no changes | Global view | 4 (Restricted) |

Administrators can create additional roles and choose permissions, department scoping and a default clearance.

### 9.3 Access evaluation rules

1. Load the user, role, permissions, department and clearance from the session.
2. **Tracking:** if the user lacks `tracking.view_all`, restrict to documents they own, currently hold, are responsible for, or created, or that belong to their department. Apply classification clearance.
3. **Records:** if the user lacks `records.view_all`, restrict to files in their department, files where they are the subject (`subject_user_id`), or files with an explicit user/role grant. Apply classification clearance.
4. **Personal files:** never visible merely because the user can access the Records Repository. Access requires one of: the user is the subject; an explicit user/role grant; or an administrator/records role with sufficient clearance and `records.view_all`. A Department Officer in the same department does not automatically see another person's personal file.
5. **Downloads:** require `records.download` plus view access; every download is audited.
6. **Archives:** require `archive.view` plus file access; retrieval/return require `archive.retrieve`; disposal requires `archive.dispose`; all actions audited.
7. **Administration:** permission-based, global, and audited.
8. Services re-check every action; templates only hide controls.

---

## 10. Reuse map and legacy migration

### 10.1 Reuse map

| Existing asset | Reuse decision |
|---|---|
| `core/security.py` | Port bcrypt hash/verify into `app/security/passwords.py`; add password policy and safe error handling. |
| `core/auth_service.py` | Keep username/active/password checks; extend with lockout, generic errors, session creation, password-change enforcement and audit. |
| `core/models.py` Role/Department/User/DocumentType | Evolve into new models; preserve table names and IDs; add permissions, clearance, timestamps, lockout fields. |
| `core/models.py` Document/DocumentMovement | Keep concepts and table names; add fields, movement types, receipt separation, RESTRICT FKs, indexes. |
| `core/models.py` Classification | Do **not** carry forward as-is. Split into security classifications and record categories; map old values. |
| `core/document_service.py` | Keep the commit/rollback discipline; replace the numbering algorithm with `number_sequences`; add all missing fields and validation. |
| `ui/login_window.py` | Reuse the visual intent in a Jinja2 login page; not the code. |
| `ui/dashboard_window.py` | Reuse sidebar/KPI card information architecture in a responsive Bootstrap layout; replace all counts with scoped service queries. |
| `ui/register_dialog.py` | Reuse the field set; add dates, priority, external reference, validation, department/officer selection. |
| `ui/forward_dialog.py` | Reuse the forwarding concept; rewrite as a service that locks the document, updates custody atomically, and creates a separate receipt event. |
| `test_*.py` | Convert scenarios into pytest tests; preserve originals under `legacy/manual_checks/`. |
| `setup_passwords.py` | Do not carry forward. Replace with `scripts/create_admin.py` and a controlled reset flow. |
| `audit_logs` table | Keep the concept; new schema adds actor snapshot, changes JSON, request metadata and append-only protection. |
| `requirements.txt` | Replace with pinned runtime and development requirement files. |

### 10.2 Recommended migration strategy: clean v2 + import

**Recommendation:** create `records_db_v2` and import the existing data. Do not perform destructive in-place ALTERs on `records_db`.

Why:

- The live schema has drifted from the ORM (missing foreign keys).
- There is no Alembic history to baseline safely.
- The old classification table mixes unrelated concepts.
- Reference numbers are inconsistent.
- A clean schema is easier to review and test.
- The old database remains a complete rollback copy.
- The import can repair the known current-location defect.

**Migration steps**

1. Stop the old desktop application.
2. Create a pre-migration archive of the source tree (zip) and a verified `mysqldump` of `records_db` using `C:\mysql\mysql-8.0.46-winx64\bin\mysqldump.exe`.
3. Create `records_db_v2` and the least-privilege MySQL users.
4. Run `alembic upgrade head` to create the new schema and seed lookup data.
5. Run `python -m scripts.import_legacy --source records_db --target records_db_v2 --dry-run`; review the report.
6. Run the same command with `--apply`.
7. Verify:
   - row counts for roles, departments, users, document types, documents and movements;
   - all reference numbers preserved;
   - document 3 current department = 2 (from its latest movement);
   - document 5 current department = 3;
   - movement chronology preserved;
   - old bcrypt passwords still verify;
   - forced password change is set for imported users;
   - role/permission mappings are correct.
8. Switch `.env` to `DB_NAME=records_db_v2`; start the new app; run smoke tests.
9. Keep `records_db` read-only for one acceptance cycle. Roll back by switching `.env` back.

**Data mapping details**

- Roles: preserve IDs, names and descriptions; mark built-in roles `is_system`; map permissions; mark Department Officer `department_scoped`.
- Departments: preserve IDs, names, codes and descriptions.
- Users: preserve IDs, usernames, full names, emails, password hashes, active state and `must_change_password`; set clearance from role; leave `last_login_at` null.
- Document types: preserve IDs and names; add codes (`LET`, `MEMO`, etc.).
- Old classifications:
  - `Subject File` → `Internal` (rank 2)
  - `Confidential File` → `Confidential` (rank 3)
  - `Personal File` → `Restricted` (rank 4)
  - `Archival Record` → `Confidential` (rank 3)
- Documents: preserve IDs, reference numbers, direction, title, sender/recipient, dates, type, department, officer, priority, status, description, creator and timestamps. Put the old `file_reference` into `legacy_file_reference`; do not invent a filing link.
- Current location: set `current_department_id` and `current_officer_id` from the latest movement (repairing the stale document row). If no movement exists, use the document's department/officer.
- Movements: preserve IDs and chronology; map `"Document Registered"` to `registration`, other actions to `forward`; preserve the original action text in `remarks`; set `recorded_by` from the old from-user or document creator; set `receipt_required = false` for legacy forwards and add a note that no receipt was recorded. Do not fabricate acknowledgements.
- Sequences: seed `number_sequences` from the maximum numeric suffix per direction/year so new references continue naturally.
- Audit: create a `legacy_import` audit entry with counts and checksums; the old audit table is empty.

**Rollback:** the old database is untouched; switch `.env` back. The source archive and DB dump are retained.

### 10.3 In-place alternative (not recommended)

If the old database must be reused, an Alembic baseline plus a sequence of ALTER/data-migration revisions is possible, but it carries higher risk: the current schema must be reconciled first, old classification data must be transformed in place, and rollback requires a full restore. This is only advisable if the v2 cutover is unacceptable.

---

## 11. Implementation plan

Each phase ends with tests, a short change report, and a review point. No phase will claim unfinished functionality as complete.

### Phase 1 — Foundation, schema and legacy import

**Deliverables**

- Project structure, `.env.example`, `.gitignore`, `README` skeleton.
- Environment-backed settings; no credentials in source.
- SQLAlchemy engine/session dependency; Alembic configuration.
- Initial migration creating all tables, constraints, indexes and triggers.
- Seed data: roles, permissions, role mappings, departments, document types, security classifications, root record categories, reference formats, app settings.
- Least-privilege MySQL users and setup script.
- Pre-migration source/DB backup.
- `import_legacy.py` with dry-run/apply and a verification report.
- Test harness with a MySQL test database.
- Basic health endpoint and a placeholder home page proving the app starts.

**Acceptance criteria**

- `alembic upgrade head` creates the schema from an empty database.
- Legacy dry-run reports expected counts; apply imports all rows with no loss.
- Old database is unchanged.
- Known location defects are repaired in v2.
- Old bcrypt passwords verify.
- Schema/import tests pass.
- No secret is present in tracked files.

### Phase 2 — Authentication, sessions and administration

**Deliverables**

- Login/logout, forced password change, self-service password change.
- Admin-initiated one-time password reset.
- DB-backed sessions, CSRF, idle/absolute timeout, revocation.
- Login lockout and login-attempt logging.
- Permission-based authorization and department scoping helpers.
- Audit service and audit viewer.
- Admin pages: users, roles/permissions, departments, document types, security classifications, reference formats, app settings.
- Security headers and trusted-host configuration.

**Acceptance criteria**

- Login/logout/password/reset/lockout tests pass.
- CSRF rejection tests pass.
- Deactivation and role changes revoke sessions.
- Every sensitive admin action creates an audit row.
- Permission matrix tests pass for all built-in roles.
- No plaintext password is stored or logged.

### Phase 3 — Document tracking

**Deliverables**

- Registration form with all required fields and validation.
- Configurable, race-safe reference numbers.
- Tracking list with filters, search, pagination and scoping.
- Document detail with full chronological timeline.
- Forwarding (separate event) and receipt acknowledgement (separate event).
- Completion/closure with remarks.
- Overdue computation and filters.
- Optional tracking attachments.
- Department/officer reassignment.
- Tracking dashboard counts.

**Acceptance criteria**

- Forward creates a movement but does not update custody until receipt.
- Receipt updates current department/officer atomically and cannot be duplicated.
- Current location is correct after each step.
- Overdue query matches fixtures.
- Concurrent reference allocation test yields unique sequential numbers.
- Movement/receipt history is append-only and protected.
- Department/classification access tests pass.
- A document registered in tracking is not automatically filed.

### Phase 4 — Records management

**Deliverables**

- Category tree administration (create, rename, move, deactivate; cycle/depth validation).
- Record file creation/edit with full metadata.
- Configurable file numbering.
- Record document creation and upload.
- Version replacement with retained history.
- PDF/image preview and authorized download.
- File-level access grants and confidential/personal-file rules.
- File detail with document list, version history, events and metadata.
- Records search and filters.
- Optional tracking-to-filing link.
- Records dashboard counts.

**Acceptance criteria**

- A file can contain multiple documents; a document can have multiple versions.
- Old versions remain downloadable to authorized users.
- Confidential personal files are denied to unrelated department officers.
- Explicit user/role grants work and are audited.
- Path traversal, disallowed extension, MIME mismatch and oversized upload are rejected.
- Unauthorized download returns 403 and is audited.
- Category cycles and duplicate root names are rejected.
- File numbering is unique under concurrency.

### Phase 5 — Archival management

**Deliverables**

- Archive categories and locations administration.
- Transfer from active filing with reason, date, location and retention.
- Retention/disposal-due calculation.
- Retrieval and return workflow with expected return dates.
- Disposal eligibility, approval/rejection and execution register.
- Restricted archive access and audit.
- Archive search and file history.
- Archive dashboard statistics.

**Acceptance criteria**

- Archival is represented by transfer, retrieval and disposal records, not a boolean.
- Transfer updates file status and creates history atomically.
- Retrieval sets on-loan status; return clears it.
- Disposal eligibility respects due date, loan state and prior decisions.
- Archived files cannot be accessed without the required permission/clearance.
- All archive actions are audited.

### Phase 6 — Dashboard, global search, reports and audit UI

**Deliverables**

- Full dashboard with real, permission-scoped queries.
- Recent registrations, recent movements, department summaries.
- Global search across tracking and records.
- Advanced filters.
- Excel exports: tracking, filing, movement history, overdue, archival, audit.
- Audit log viewer with filters and export.

**Acceptance criteria**

- Every dashboard figure is traceable to a query and matches seeded fixtures.
- No hardcoded or placeholder figures.
- Search results and counts respect permissions.
- Exported workbooks open correctly and contain the expected rows.
- Export actions are audited.

### Phase 7 — Backup, hardening, deployment and acceptance

**Deliverables**

- Full backup (DB + storage + manifest) and retention.
- Admin backup list/download; CLI restore with verification.
- Restore test into a separate database/storage.
- Security hardening review: headers, uploads, sessions, CSRF, permissions, SQL injection, path traversal.
- LAN deployment: `run.ps1`, firewall rule, phone access, optional HTTPS, static IP/hostname guidance.
- Demo seed script and acceptance checklist.
- Final README with setup, operation, backup, restore and troubleshooting.

**Acceptance criteria**

- A full backup restores successfully into a clean test environment.
- Backup checksums are verified; a corrupted backup is rejected.
- Phone access works over the LAN with the documented steps.
- Security checklist passes.
- End-to-end tests cover the main workflows.
- The system is demonstrable without fake data.

---

## 12. Testing strategy

- **Framework:** pytest, FastAPI `TestClient`, MySQL test database (`records_test`), temporary storage directory.
- **Schema:** tests run Alembic migrations, not `create_all`, so migrations are exercised.
- **Isolation:** truncate tables in dependency order between tests; seed fixtures explicitly.
- **Deterministic dates:** inject `today`/clock into services; avoid sleeping.
- **Concurrency:** use separate sessions/connections in threads to test reference allocation and forward/receipt state locks.
- **Security tests:** CSRF, session expiry/revocation, lockout, password policy, permission matrix, confidential personal files, path traversal, upload type/size, unauthorized download.
- **Domain tests:** tracking lifecycle, receipt separation, overdue, record file/document/version lifecycle, archive transfer/retrieval/disposal, retention calculation.
- **Reporting tests:** open generated workbooks with openpyxl and assert rows/columns/scoping.
- **Backup tests:** manifest/checksum validation, mocked dump failure, restore validation; optional real restore integration test.
- **Legacy import tests:** sample legacy rows, count/ID preservation, classification mapping, current-location repair, password verification, sequence seeding.
- **Coverage:** focus on services and access rules; target meaningful coverage rather than a percentage target.

---

## 13. LAN deployment plan

1. Create a project virtual environment and install pinned requirements.
2. Create `.env` from `.env.example` with:
   - `DB_HOST`, `DB_PORT`, `DB_NAME=records_db_v2`, `DB_USER=records_app`, `DB_PASSWORD`;
   - `SECRET_KEY` (random, at least 32 bytes);
   - `STORAGE_ROOT`, `BACKUP_ROOT`;
   - `ALLOWED_HOSTS=localhost,127.0.0.1,10.146.255.27`;
   - `COOKIE_SECURE=false` for HTTP or `true` for HTTPS;
   - `MYSQL_BIN_DIR=C:\mysql\mysql-8.0.46-winx64\bin`.
3. Run `alembic upgrade head`.
4. Create the first administrator with `scripts/create_admin.py` (interactive; no default password in code).
5. Start the server:
   ```
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
6. Allow inbound TCP 8000 on the Windows **Private** firewall profile only.
7. From the laptop: `http://127.0.0.1:8000`.
8. From the phone on the same Wi-Fi: `http://10.146.255.27:8000`.
9. If the laptop IP changes, reserve a DHCP address or use the laptop hostname; update `ALLOWED_HOSTS`.
10. Optional HTTPS: generate a self-signed certificate, run Uvicorn with `--ssl-keyfile`/`--ssl-certfile`, set `COOKIE_SECURE=true`, and trust the certificate on the phone.
11. Optional remote access: Tailscale IP `100.126.100.62`; still no public exposure.
12. Back up before and after go-live.

**Troubleshooting notes to include in the README:** phone and laptop must be on the same network; guest Wi-Fi may block client-to-client traffic; Windows firewall must allow the port on the Private profile; MySQL must listen locally; check `ALLOWED_HOSTS` if you see a 400 Invalid Host error.

---

## 14. Decisions required before implementation

Please confirm or change the following:

1. **Architecture approval:** FastAPI + Jinja2 + Bootstrap, server-rendered, MySQL 8, Alembic, local file storage, DB-backed sessions.
2. **Database strategy:** new `records_db_v2` + verified legacy import, keeping `records_db` as rollback (recommended), or in-place migration.
3. **Legacy code:** move the PySide6 app to `legacy/` after scaffolding the new app (recommended), or leave it in place.
4. **Archival unit:** archive whole record files/folders (recommended), or individual documents within files.
5. **Legacy data:** preserve all five existing documents and ten movements (recommended), or start with a clean database and keep the old DB only as an archive.
6. **Transport:** HTTP on the trusted LAN (simplest), self-signed HTTPS (recommended for confidentiality), or Tailscale HTTPS.
7. **Timezone:** default to `Africa/Accra` (the seed data suggests Ghana), or specify another timezone.
8. **Roles:** approve the recommended role/permission matrix in section 9.2, especially that Records Officer clearance is Confidential (3) and Restricted personal files require an explicit grant or clearance 4.

Once these are approved, Phase 1 can begin.

---

## Appendix A — Known legacy data that needs attention

- `documents` rows 4 and 5 have gibberish titles (`fghj`) and sender (`dfghj`). They can be preserved as legacy test data or removed after backup; this is a decision, not an automatic cleanup.
- `document_movements` rows 6–8 for document 5 are repeated forwards from the same department due to the location bug. They will be preserved as historical events; the import will not rewrite them.
- All three users have `must_change_password = 1`; the old bulk-reset script set known test passwords. Imported users will be forced to change their password at first login.
- The old `audit_logs` table is empty, so there is no historical audit trail to migrate.

## Appendix B — Proposed default seed data

- Security classifications: Public (1), Internal (2), Confidential (3), Restricted (4).
- Root record categories: Personal Files, Subject Files, Administrative Files, Financial Files, Confidential Files, General Correspondence, Other.
- Reference formats: tracking (`{direction}/{dept}/{year}/{seq}`), record file (`{category}/{year}/{seq}`), archive transfer (`ARC/{year}/{seq}`).
- App settings: organisation name, timezone, session idle/absolute timeouts, max upload size, allowed extensions, login lockout policy, backup retention.
- No default user password. The first administrator is created interactively.

## Appendix C — Definition of done

The system is considered complete when:

- all required modules are implemented and permission-scoped;
- forwarding and receipt are separate, audited events;
- records and archives are independent of tracking and support the full lifecycle;
- uploads are validated, versioned and access-controlled;
- dashboard figures are real queries;
- Excel reports download successfully;
- audit history is append-only and visible to authorized users;
- backup and restore have been demonstrated;
- automated tests pass;
- the application is reachable from a phone over the LAN using the documented steps;
- no secrets are hardcoded and no unfinished feature is presented as complete.
