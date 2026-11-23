# Phase 1 Report — Records Management and Document Tracking System

**Status:** Phase 1 complete and verified. Phase 2 has **not** started.
**Date:** 23 November 2026
**Scope:** Foundation, database schema, Alembic migrations, seed data, verified legacy import and automated tests.

---

## 1. Summary

Phase 1 delivered the new local-first FastAPI/Jinja2 foundation and a new MySQL 8 database, `records_db_v2`. The original `records_db` and the original PySide6 source were backed up before any changes, then left intact. All five legacy documents and ten legacy movements were imported into `records_db_v2` with their reference numbers, bcrypt hashes and movement history preserved. The old desktop application was moved to `legacy/` unchanged.

The application shell currently exposes only `/healthz` and a placeholder home page. Authentication, business workflows, permissions enforcement, uploads, reports and the full UI are deliberately **not** implemented in this phase.

The role matrix in section 7 is a **proposal for approval**. Only the System Administrator role was granted the full permission catalogue as a bootstrap measure; the other four roles have no permissions in the database yet.

---

## 2. Safety and rollback evidence

A full pre-change backup was taken and restore-verified before provisioning:

| Artefact | Size | Notes |
|---|---:|---|
| `backups/records_db_pre_phase1_20261121_175335.sql` | 14,456 bytes | Restore check passed |
| `backups/source_pre_phase1_20261121_175335.zip` | 38,568 bytes | Original PySide6 source |

Original database counts, checked again after the migration and import:

| Table | Rows |
|---|---:|
| `users` | 3 |
| `documents` | 5 |
| `document_movements` | 10 |

No data was deleted from `records_db`. All new-application credentials and secrets are read from the generated, gitignored `.env`. The quarantined `legacy/core/database.py` still contains the original hard-coded root credential as historical evidence; it is not imported by the new app and must never be run. The original bulk password-reset script is likewise retained only under `legacy/` with a warning not to run it.

---

## 3. Environment and provisioning

- Python virtual environment: `.venv` with FastAPI, Uvicorn, Jinja2, SQLAlchemy, Alembic, PyMySQL, bcrypt, cryptography, openpyxl, pytest, httpx, pydantic-settings, `tzdata` and related dependencies.
- MySQL 8.0.46 service `MySQL80` on `127.0.0.1:3306`.
- Provisioned databases: `records_db_v2`, `records_test`, `records_legacy_test`, `records_restore_check`.
- Provisioned least-privilege accounts: `records_app`, `records_migrator`, `records_backup`, `records_legacy_reader`. All four connection checks passed.
- Application never connects as `root`. Root credentials were supplied only to the provisioning script via environment/prompt and are not stored in project files.
- Default timezone: `Africa/Accra`. `tzdata` is installed because Windows does not ship IANA timezone data at system level.
- Because binary logging is enabled and the migrator account is not granted the broad `SUPER` privilege, provisioning now sets `log_bin_trust_function_creators = 1` so that Alembic can create append-only triggers.

---

## 4. Schema and migrations

Two Alembic revisions are applied to `records_db_v2`:

| Revision | Purpose |
|---|---|
| `d1cccf6aed89` | Initial schema — 32 domain tables |
| `f8a07b52a666` | `BEFORE UPDATE` / `BEFORE DELETE` triggers on `document_movements`, `document_receipts` and `audit_logs` |

Current state:

- 33 tables including `alembic_version`.
- `alembic check` reports **“No new upgrade operations detected.”**
- Six immutability triggers are present: update and delete protection for each of the three history tables.
- History foreign keys use `ON DELETE RESTRICT`.
- MySQL-specific corrections reviewed during migration:
  - `DATETIME(6)` is emitted using the MySQL variant with fractional-second precision, not `timezone=6`.
  - Reserved `rank` is quoted in the classification check constraint.
  - `record_categories.parent_key` is generated with `COALESCE(parent_id, 0)`.
  - The circular `record_documents.current_version_id` → `document_versions.id` foreign key is added after both tables exist.

Useful commands:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
```

---

## 5. Seed data

`scripts/seed_data.py` was run successfully. Inserted counts:

| Data | Rows inserted |
|---|---:|
| Permissions | 34 |
| Roles | 5 |
| Role–permission links | 34 (System Administrator only) |
| Security classifications | 4 |
| Departments | 5 |
| Document types | 6 |
| Record categories | 7 |
| Reference formats | 3 |
| Application settings | 12 |
| Archive categories | 5 |
| Archive locations | 1 |

Seeding is idempotent: existing administrator edits are not overwritten.

Security classifications:

| Rank | Name | Meaning |
|---:|---|---|
| 1 | Public | May be shared openly |
| 2 | Internal | Routine internal information |
| 3 | Confidential | Sensitive organisational information |
| 4 | Restricted | Highly restricted personal or confidential information |

---

## 6. Legacy import

`scripts/import_legacy.py` was first run in dry-run mode, reviewed, then run with `--apply`.

Source counts:

| Table | Rows |
|---|---:|
| roles | 5 |
| departments | 5 |
| users | 3 |
| document_types | 6 |
| classifications | 4 |
| documents | 5 |
| document_movements | 10 |

Imported into `records_db_v2`:

| Table | Rows |
|---|---:|
| users | 3 |
| documents | 5 |
| document_movements | 10 |

Verification results:

- All five original reference numbers preserved:
  - `ADM/LET/2026/00001`
  - `IN/1/2026/00002`
  - `IN/1/2026/00003`
  - `IN/2/2026/00004`
  - `IN/1/2026/00005`
- Password hashes preserved as `$2b$12$...`; all imported users remain `must_change_password = 1`.
- Classification mapping applied:
  - `Subject File` → `Internal`
  - `Confidential File` → `Confidential`
  - `Personal File` → `Restricted`
  - `Archival Record` → `Confidential`
- Four current-location repairs were needed because the legacy stored location contradicted the latest movement. They were applied to documents 1, 3, 4 and 5; document 2 needed no repair. The historical movement rows were not rewritten.
- All five legacy documents are incoming. Registration movements with `from_user_id = NULL` were attributed to each document’s creator, `records1`.
- Five incoming/2026 sequence rows were seeded, one per department, each starting at `6`. New incoming references will therefore continue from `00006`.
- An append-only audit entry records the import and its counts.
- A second `--apply` run is correctly refused by the target-not-empty guard.

Current imported custody:

| Reference | Owning dept | Current dept | Current officer |
|---|---|---|---|
| `ADM/LET/2026/00001` | REC | HR | `hr_officer` |
| `IN/1/2026/00002` | REC | REC | `records1` |
| `IN/1/2026/00003` | REC | HR | `hr_officer` |
| `IN/2/2026/00004` | ADM | REC | `records1` |
| `IN/1/2026/00005` | ADM | REC | `records1` |

---

## 7. Role matrix — FOR APPROVAL, NOT YET APPLIED

The complete 34-permission catalogue is now seeded. The following exact sets are the proposed assignments. **They have not been written to `role_permissions` except for System Administrator.**

### 7.1 Clearance rules

Every user has a `clearance_level` from 1 to 4. A record is visible only when `user.clearance_level >= classification.rank`. Clearance does not replace department scope or an explicit grant.

### 7.2 Proposed exact role permissions

| Role | Proposed permission codes | Scope | Clearance |
|---|---|---|---:|
| **System Administrator** | All 34 codes listed below | Global | 4 — Restricted |
| **Records Officer** | All 10 tracking, all 8 records, all 6 archive, `search.global`, `reports.export`, `audit.view` (27 codes). Excludes all seven `admin.*` codes. | Global view; confidential and restricted still require clearance/grant | 3 — Confidential |
| **Department Officer** | `tracking.view`, `tracking.create`, `tracking.forward`, `tracking.receive`, `tracking.complete`, `tracking.close`, `tracking.cancel`, `tracking.attach`, `tracking.manage`, `records.view`, `records.create`, `records.manage`, `records.upload`, `records.download`, `records.version`, `archive.view` (16 codes) | Own department only; no `*.view_all`; no archive transfer/disposal | 2 — Internal |
| **Management** | `tracking.view`, `tracking.view_all`, `records.view`, `records.view_all`, `records.download`, `archive.view`, `archive.view_all`, `search.global`, `reports.export` (9 codes) | Global, read-only | 3 — Confidential |
| **Auditor** | `tracking.view`, `tracking.view_all`, `records.view`, `records.view_all`, `records.download`, `archive.view`, `archive.view_all`, `search.global`, `reports.export`, `audit.view` (10 codes) | Global, read-only | 4 — Restricted |

Full permission catalogue:

- **Tracking (10):** `tracking.view`, `tracking.create`, `tracking.forward`, `tracking.receive`, `tracking.complete`, `tracking.close`, `tracking.cancel`, `tracking.attach`, `tracking.manage`, `tracking.view_all`
- **Records (8):** `records.view`, `records.create`, `records.manage`, `records.upload`, `records.download`, `records.version`, `records.grant_access`, `records.view_all`
- **Archive (6):** `archive.view`, `archive.transfer`, `archive.retrieve`, `archive.dispose`, `archive.manage`, `archive.view_all`
- **Search/reports (2):** `search.global`, `reports.export`
- **Administration (7):** `admin.users`, `admin.roles`, `admin.departments`, `admin.reference`, `admin.settings`, `admin.backup`, `admin.restore`
- **Audit (1):** `audit.view`

### 7.3 Explicit grants and confidential/personal files

The `file_access_grants` table supports exactly one grantee per row — either `user_id` or `role_id`, never both — with `permission` of `view`, `download` or `manage`, plus `granted_by`, `granted_at`, optional `expires_at`, and optional `revoked_at`/`revoked_by`.

Proposed evaluation rules:

1. Ordinary record files are scoped by `department_id` unless the user has `records.view_all`.
2. Classification clearance is always applied in addition to permission and department scope.
3. Personal files (`is_personal = 1` or category `PF`) are **never** visible merely because a user belongs to the same department. Access requires one of:
   - the user is `subject_user_id` of the file; or
   - an active, unexpired grant to that user or one of their roles; or
   - an administrator/records role with `records.view_all` **and** clearance at or above the file classification.
4. A Department Officer in the same department does **not** automatically see another person’s personal file.
5. Restricted files (rank 4) require clearance 4. The proposed Records Officer clearance of 3 is therefore **not sufficient by itself** for Restricted personal files; an explicit grant or an approved clearance increase is required.
6. Downloads require `records.download` plus view access. Every grant, revocation, view/download and archive action will be audited in Phase 2.
7. Archive access requires `archive.view` plus the same file-level access and clearance checks. Retrieval, return and disposal require their specific archive permissions.

There are currently zero explicit grants and zero record files in `records_db_v2`, so no live access decision has been made yet.

### 7.4 Decisions still needed

Please confirm or amend:

1. Whether the exact proposed permission sets above are accepted.
2. Whether Department Officers should have `archive.view` for their own department.
3. Whether Department Officers should be allowed `records.grant_access`.
4. Whether Management should receive `audit.view`.
5. Whether Management/Auditor should be able to download confidential or restricted documents, subject to clearance.
6. Imported users currently all have `clearance_level = 1` pending approval. Proposed values are: `admin` → 4, `records1` → 3, `hr_officer` → 2.
7. Whether Records Officer should remain clearance 3 or be raised to 4 for Restricted personal files.

---

## 8. Automated tests

`pytest` was run against the dedicated `records_test` and `records_legacy_test` databases. Production and live legacy data were not touched.

**Result: 62 tests passed.**

Coverage includes:

- schema shape, indexes, unique constraints and foreign keys;
- current-version circular foreign key;
- append-only trigger presence and rejection of UPDATE/DELETE;
- idempotent seed data;
- transaction-safe reference-number allocation;
- faithful legacy fixture, dry-run and apply import;
- location repairs, sequence seeding and classification mapping;
- bcrypt password hashing/verification;
- file type/size/path validation;
- Africa/Accra date handling;
- health endpoint, placeholder page, security headers and trusted hosts.

---

## 9. HTTPS and LAN access

A local CA and server certificate were generated:

- DNS names: `DESKTOP-MAOEPR9`, `localhost`
- IP addresses: `10.146.255.27`, `100.126.100.62`, `127.0.0.1`

The minimal HTTPS server was started and `/healthz` returned HTTP 200 from `localhost`, the LAN address and the Tailscale address. Trusted hosts were verified to include all three addresses.

Remaining manual step: install `certs/ca.crt` as a trusted root on the laptop and on each authorised phone. The CA key `certs/ca.key` must remain private. Certificate files, `.env`, storage and backups are gitignored.

---

## 10. Final verified backup

A verified logical database backup was taken after the final migration and import:

| Field | Value |
|---|---|
| SQL file | `backups/records_db_v2_phase1-final_20261123_075338.sql` |
| Manifest | `backups/records_db_v2_phase1-final_20261123_075338.json` |
| Size | 79,898 bytes |
| SHA-256 | `f92a43cce22d951233484f5a9948d8197d0fa03b97b6f846138cb48d74cf08c0` |
| Alembic revision | `f8a07b52a666` |
| Restore verification | Passed |
| Documents / movements | 5 / 10 |

The backup script currently verifies the **database only**. Zipping the managed storage directory into the same manifest is still a Phase 2 task; the storage directory is empty at present.

---

## 11. Explicitly not completed in Phase 1

No claim is made that the following are ready:

- login, sessions, CSRF, lockout or password-change flows;
- enforcement of the role matrix in application code;
- tracking, records, archive, search, report or dashboard screens;
- uploads, file storage, versioning or downloads;
- Excel exports;
- restore CLI/UI or storage-inclusive backup bundles;
- desktop app-mode shortcut;
- installation of certificate trust on devices;
- cleanup of the two legacy documents with gibberish titles (preserved deliberately);
- any Phase 2 feature.

---

## 12. Phase 2 gate

Phase 2 should not begin until the role matrix and open decisions in section 7.4 are approved, the CA certificate is trusted on the intended devices, and the user confirms that the Phase 1 evidence above is acceptable.
