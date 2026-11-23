# Existing-System Compatibility Addendum (Filing, Pre-Implementation)

**Status:** Read-only inspection deliverable — **documentation only**. No application code, SQLAlchemy models, Alembic migrations, database, or Tracking changes made.  
**Date:** 2026-11-23  
**Baseline:** `records_db_v2` at Alembic `c00f654dfeb0` (head); live DB 33 tables; `pytest -q -p no:warnings` = **89 passed** (collected 89). Project directory is **not a Git repository**.  
**Scope:** Filing compatibility decisions C1–C5 required before implementation planning. Filing design remains frozen (`docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3) except genuine blocker-driven clarifications approved by user. **D1–D14 and T1–T7 remain pending explicit approval.**

## 1. Inspection baseline (what currently works)

| Area | Baseline evidence | Notes |
|---|---|---|
| Alembic | `c00f654dfeb0 (head)`; migrations `d1cccf6aed89_initial_schema`, `f8a07b52a666_protect_append_only_history`, `c00f654dfeb0_add_role_default_clearance` | `alembic/versions/*` |
| Tests | 89 collected, 89 passed (`.\.venv\Scripts\python.exe -m pytest -q -p no:warnings`) | `tests/conftest.py` uses `records_test`/`records_web_test`; never `records_db_v2` |
| Live schema | 33 tables in `records_db_v2` | Includes `record_files`, `record_documents`, `document_versions`, `document_filing_links`, `archive_transfers/retrievals/disposals`, Tracking tables, audit/auth tables |
| Tracking | `documents`, `document_movements`, `document_receipts`, `tracking_attachments`, `document_filing_links`; append-only triggers on movements/receipts; RESTRICT FKs | `app/models/tracking.py`, `tests/test_schema.py`, `tests/test_legacy_import.py` |
| Records | `record_categories`, `record_files`, `record_documents`, `document_versions`, `record_file_events`, `file_access_grants` | `app/models/records.py` |
| Archive | `archive_categories/locations/transfers/retrievals/disposals`; transfers FK `record_file_id -> record_files.id` RESTRICT | `app/models/archive.py` |
| AuthZ | Permission/department-scope/clearance/explicit grants; personal-file subject self-access currently allowed when clearance permits | `app/security/authorization.py` |
| Numbering | `reference_formats` + `number_sequences` + `allocate_number`/`seed_sequence` (`SELECT ... FOR UPDATE`) | `app/services/numbering.py`, `tests/test_numbering.py` |
| Legacy import | Imports legacy documents/movements into Tracking tables; preserves reference parsing/seeding | `app/services/legacy_import.py`, `tests/test_legacy_import.py` |
| Git/backup safeguard | **No Git repo**; prior verified backup reported in checkpoint: `backups/records_db_v2_phase2-auth-foundation_20261123_081227.sql` | Git repo + initial baseline commit should be established before implementation |

## 2. Compatibility decisions (C1–C5)

### C1 — Existing `record_files` vs Filing file identity

**Current implementation / dependencies**
- Table/model: `record_files` (`app/models/records.py:RecordFile`, table `record_files`). Key fields: `file_number` UK, `title`, `category_id` FK `record_categories`, `department_id`, `classification_id`, `subject_name`, `subject_user_id` FK users, `opening_date`, `is_personal`, `physical_location` (string), `status` CHECK (`active,closed,archived,pending_disposal,disposed`), retention/disposal fields, `created_by`, `closed_at`, `row_version`.
- Dependencies: `record_documents.record_file_id` FK; `record_file_events.record_file_id`; `file_access_grants.record_file_id`; `archive_transfers.record_file_id`; `archive_retrievals.record_file_id`; `app/security/authorization.py` (`can_view_record_file`, personal-file logic); `app/web/routes_main.py` dashboard count; seed/root categories; tests (`test_authorization.py`, `test_schema.py`, model imports).

**Proposed treatment options**

| Option | Description | Advantages | Disadvantages / risks | Data preservation | Tracking/Archive impact |
|---|---|---|---|---|---|
| **C1-A: Evolve existing `record_files` in place (recommended)** | Additive columns/FKs/tables to extend `record_files` into Filing file container (workspace_id, file_type/category workspace model mapping, current_volume_id, physical_location_id, file_reference strategy, lifecycle timestamps/CHECKs as approved). Keep table name and PK `id`. | Preserves PK/FKs/history; no bridge duplication; lowest risk to Archive/records links; aligns with "no independent parallel system". | Requires careful additive migration, backfill, compatibility defaults, and widened service logic; existing string `physical_location`/category semantics need mapping. | **Best**: preserves IDs, FKs, events, grants, archive links. | **Low/medium**: Archive transfers keep same `record_file_id`; Tracking unaffected directly. |
| C1-B: New Filing file table + compatibility bridge | Create new table (e.g., `filing_record_files`) and migrate/map old `record_files`. | Clean new schema; less legacy baggage. | Creates dual identity/bridge complexity; high migration risk; all FKs/tests/services must move or dual-write; conflicts with "no independent system representing same files". | Medium/high risk during migration; possible ID remap complexity. | **High**: Archive and record-document FKs must be repointed/bridged; regression risk. |
| C1-B2: Rename existing table to preserve name for Filing | Rename old table and create new `record_files`. | Lets Filing keep design name. | Destructive/complex rename ripple through DB, models, Alembic, tests, imports; high regression risk; unnecessary. | Risky if not perfectly scripted. | High ripple. |

**Recommended option:** **C1-A (evolve in place)**, subject to explicit approval. It preserves authoritative file identity and existing archive/records dependencies. Filing package naming can be treated as logical design; physical schema should extend current `record_files` where collision exists.

**Decisions requiring approval**
- Approve in-place evolution of `record_files` as Filing file container (no parallel authoritative file table).
- Approve mapping/backfill rules for existing `file_number` -> permanent file reference semantics, `physical_location` string -> `physical_locations`, and existing category/department/personal fields into workspace-aware Filing model.
- Approve handling of existing status/retention fields vs Filing lifecycle/status/timestamp rules.

### C2 — Existing `record_documents` / versions vs Filing document identity

**Current implementation / dependencies**
- `record_documents` (`app/models/records.py`): `record_file_id` FK, title/date/type/description/status, `current_version_id` FK `document_versions` (use_alter), `created_by`, row_version. Relationships: versions, current_version, filing_links.
- `document_versions`: immutable version rows, `record_document_id`, `version_no` UK per document, `stored_file_id`, hash/size/mime/original filename, uploader/uploaded_at.
- `document_filing_links`: UK (`tracking_document_id`,`record_document_id`) bridges Tracking `documents` to `record_documents`.
- `record_file_events` has document-added/version-added event types.
- Tests/schema expect `record_documents` and `current_version_id` FK.

**Proposed treatment options**

| Option | Description | Advantages | Disadvantages / risks | Data preservation | Tracking/Archive impact |
|---|---|---|---|---|---|
| **C2-A: Evolve existing `record_documents` in place; add Filing attachment/folio/volume fields additively (recommended)** | Keep `record_documents` PK and existing version model. Add workspace/volume/folio/custody fields required by Filing as nullable/backfilled then constrained as approved. Model Filing "attachments" as additive child table(s) compatible with existing `stored_files`/versions. | Preserves IDs, version history, and `document_filing_links`; avoids parallel document authority. | Requires careful semantic mapping: Filing "record_document" vs existing "record_document+versions"; attachment model must not duplicate versioning. | **Best** for IDs/version history/links. | **Low** for Tracking if `document_filing_links` unchanged. |
| C2-B: New Filing document table + migrate links | New document table; repoint filing links and versions. | Clean target shape. | High migration risk; breaks link/version continuity if mishandled; dual identity risk. | Risky; requires meticulous remap. | **High**: `document_filing_links` and any future record UI depend on stable doc identity. |

**Recommended option:** **C2-A**. Preserve existing document/version identity and extend additively. Filing's attachment concept should be reconciled with existing `document_versions`/`stored_files` before implementation (do not create competing authoritative binary-history systems).

**Decisions requiring approval**
- Approve in-place evolution of `record_documents` and preservation of `document_versions` as authoritative version history.
- Approve how Filing folio/volume/custody applies to existing documents: preserve verified existing filing information; do not invent Volume 1 assignments or folio numbers; unknown or unverified foliation remains explicitly unassigned / awaiting foliation; assign volumes and folios only through an approved process.
- Approve attachment/version reconciliation rule: whether existing `document_versions` satisfy Filing "attachment/electronic copy" requirements or a separate attachment table is needed with strict non-duplication rules.

### C3 — Existing `record_categories` vs Filing `file_types`/`file_categories`

**Current implementation / dependencies**
- `record_categories`: hierarchical, global, unique `code`, unique (`parent_key`,`name`), default classification/retention, `is_personal`, sort/active, creator. `record_files.category_id` FK RESTRICT.
- Seeded root categories include Personal/Subject/Administrative/Financial/Confidential/General Correspondence/Other.
- Authorization/UI/reporting assumptions currently minimal but schema/tests depend on category presence.

**Proposed treatment options**

| Option | Description | Advantages | Disadvantages / risks | Data preservation | Tracking/Archive impact |
|---|---|---|---|---|---|
| **C3-A: Compatibility mapping layer + phased taxonomy migration (recommended)** | Keep `record_categories` as legacy-compatible source initially; introduce Filing `file_types`/workspace `file_categories` additively; map existing `record_files.category_id` to approved workspace/category/type values via explicit backfill rules. Eventually deprecate old semantics only after approval. | Avoids destructive taxonomy rewrite; preserves existing data; allows controlled transition. | Two structures may coexist temporarily; requires clear authoritative source and UI/service rules. | **Good** with explicit mapping table/backfill. | Indirect; Archive unaffected unless category semantics are used in reports. |
| C3-B: Replace `record_categories` directly with Filing taxonomy | Drop/repurpose old categories into new workspace-scoped tables. | Single taxonomy. | High migration complexity; global categories currently not workspace-scoped; personal/special categories need careful remap; risk to existing records/reports. | Risky without detailed mapping. | Possible reporting/filtering impact. |

**Recommended option:** **C3-A**. Do not maintain two competing *authoritative* systems long-term; but allow a controlled compatibility mapping during migration. Filing workspace taxonomy should become authoritative only after mapping/backfill/approval.

**Decisions requiring approval**
- Approve category-to-workspace/file-type mapping for existing seeded categories and any live data rows.
- Approve whether `is_personal` remains on category, file, or both for compatibility; and how it maps to Filing personal-file rules.
- Approve deprecation timeline/criteria for legacy `record_categories` after Filing taxonomy is authoritative.

### C4 — Existing numbering/reference formats vs Filing permanent file references

**Current implementation / dependencies**
- `reference_formats` (`tracking`, `record_file`, `archive_transfer`), `number_sequences`, `app/services/numbering.py` allocate/seed with `SELECT ... FOR UPDATE`.
- `record_files.file_number` UK; `documents.reference_number` UK (Tracking); `archive_transfers.transfer_number` UK.
- Legacy import parses/seeds tracking references; tests cover tracking numbering and scope behavior.

**Proposed treatment options**

| Option | Description | Advantages | Disadvantages / risks | Data preservation | Tracking/Archive impact |
|---|---|---|---|---|---|
| **C4-A: Preserve existing numbering infrastructure; add Filing prefix registry/sequences as additive, authoritative for new Filing file refs (recommended)** | Keep `reference_formats/number_sequences` for tracking/archive/existing flows. Introduce Filing `file_reference_prefix_registry`/`file_reference_sequences` per design for Filing file references. Map/preserve existing `record_files.file_number` as permanent legacy/reference value; define one canonical display/reference field. | Preserves Tracking/Archive behavior; supports Filing global-prefix collision rules; avoids breaking existing allocator. | Two numbering subsystems coexist; needs clear authority rules and migration for existing file refs. | **Good** if existing refs copied/retained immutably. | **Low** for Tracking/Archive if their formats untouched. |
| C4-B: Force Filing file references through existing `reference_formats` engine | Model registry/sequences inside existing generic tables. | Fewer tables. | Existing engine not designed for Filing global prefix registry ownership/lifecycle; may distort semantics and complicate constraints. | Possible, but semantic strain. | Medium if shared code changes. |

**Recommended option:** **C4-A**. Keep Tracking/Archive numbering untouched. Preserve all existing `record_files.file_number` values as immutable historical/permanent references; Filing registry governs new Filing references per approved policy.

**Decisions requiring approval**
- Approve canonical permanent reference for existing `record_files` (`file_number` retained as immutable; optionally mirrored into new `file_reference`).
- Approve coexistence of existing `reference_formats` with Filing prefix registry/sequences (no Tracking/Archive renumbering).
- Approve prefix ownership/lifecycle rules and migration for existing file-number prefixes/collisions (D14/D1-D14 related decisions still pending where applicable).

### C5 — `DocumentFilingLink` and Archive dependencies

**Current implementation / dependencies**
- `document_filing_links`: bridges `documents.id` (Tracking) to `record_documents.id` (Records), UK pair, RESTRICT FKs; relationship exposed in models.
- `archive_transfers.record_file_id -> record_files.id` RESTRICT; retrievals/disposals depend on transfers; archive transfer numbering exists.
- Dashboard/authorization use records/tracking counts; no Filing routes yet.

**Proposed treatment options**

| Option | Description | Advantages | Disadvantages / risks | Data preservation | Tracking/Archive impact |
|---|---|---|---|---|---|
| **C5-A: Preserve existing FKs/IDs and evolve targets in place (recommended)** | Keep `document_filing_links` schema and semantics; evolve `record_documents`/`record_files` in place so existing IDs remain valid. Add new Filing submission/filing relationships additively. | Preserves bridges and archive chains; minimal regression surface. | Requires disciplined in-place evolution; no table renames/PK changes. | **Best**. | **Lowest** - Tracking link and Archive chain remain intact. |
| C5-B: Repoint links to new Filing document/file tables | Change FKs after migration to new tables. | Possible with clean new model. | High-risk FK repointing/data migration; easy to break historical links. | Risky. | **High** for Tracking/Archive. |

**Recommended option:** **C5-A**. Treat existing `record_files.id`, `record_documents.id`, `document_filing_links`, and `archive_transfers` chains as preserved compatibility anchors.

**Decisions requiring approval**
- Approve "no PK/ID remap" rule for existing `record_files` and `record_documents` rows referenced by archive/filing links.
- Approve additive evolution only for link/anchor tables; any future deprecation requires separate approved migration.
- Approve compatibility behavior for Filing submissions vs existing `document_filing_links` (complementary, not replacement, unless explicitly approved later).

## 3. Cross-cutting blocker: personal-file self-access policy conflict

- **Current behavior:** `app/security/authorization.py` allows subject self-access to personal `record_files` when `subject_user_id == user.id` and clearance allows; also allows explicit grants and Records/Admin view-all paths. Dashboard visibility has similar personal-file logic. Seed/test data include `is_personal` and subject linkage.
- **Required policy:** Employees must NEVER have RMS access, including Personal Files/self-service. Personal Files managed internally by authorised records personnel only.
- **Impact:** Security/policy blocker. Must be resolved before Filing access implementation. Requires audit of users/roles/grants/routes/data; cannot be "fixed" silently by new Filing tables.
- **Recommendation:** Plan a controlled removal of subject-self-access paths, `subject_user_id`-as-RMS-user semantics, and related UI assumptions; preserve historical data as non-access metadata only under approved C2/C3 rules. Requires explicit approval and regression tests.

## 4. Additional pre-implementation safeguard (blocker)

- **Git repository missing** (`git status` => not a git repository). Before implementation: create Git repo, make initial baseline commit representing current working application, create/verify separate `records_db_v2` backup, and record baseline (89 passing tests, Alembic `c00f654dfeb0`, 33 tables). This is a delivery safeguard; it does not redesign Filing.

## 5. Recommended next step (no implementation)

Produce an approved, focused **Compatibility Decision Record** (or approve C1-C5 in this addendum) with explicit choices for:
- C1: in-place `record_files` evolution vs bridge (recommend in-place).
- C2: in-place `record_documents`/version preservation vs new identity (recommend in-place).
- C3: category/taxonomy mapping strategy (recommend compatibility mapping, then authoritative Filing taxonomy).
- C4: numbering coexistence and canonical permanent reference (recommend preserve existing refs; additive Filing registry).
- C5: preserve link/archive anchors and IDs (recommend no remap, additive evolution).

After decisions are approved: perform read-only dependency inventory for selected strategy, draft additive migration plan on backup copy, and only then request implementation/migration approval. No migrations/models/code/DB/Tracking changes have been made by this addendum.