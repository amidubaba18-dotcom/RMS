# B1 — Workspace and Ownership Fields Specification (Draft)

**Status:** Draft specification resolution — **documentation only**. **Not implementation authorization. Not migration authorization. No code, schema, migration, test, or database changes made.**  
**Date:** 2026-11-25  
**Phase:** B1 specification resolution (after Phase 1 closure).  
**Frozen baselines unchanged:** `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3; `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`; `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`.  
**Related baselines/references (read-only):** `docs/FILING_DECISIONS_REGISTER.md` (D1–D14, especially D12); `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md`; `docs/B1_B2_B3_B6_TECHNICAL_SPECIFICATION_RESOLUTION_PACKAGE.md` §3.  
**Scope:** Filing module workspace/ownership field semantics only. No Tracking redesign (D11/T1–T7). No B2/B3/B6 implementation.

## 1. Purpose

This document resolves B1 (workspace and ownership fields) to a reviewable specification baseline. It separates workspace boundary, departmental alignment metadata, and provenance metadata; defines invariants; and specifies staged migration/reconciliation rules. It does **not** authorize implementation.

## 2. Current-state evidence (compatibility anchors)

| Area | Current state | Evidence | B1 constraint |
|---|---|---|---|
| Record file authority | `record_files` is authoritative. PK `id` BIGINT; `file_number` UK; `department_id` NOT NULL FK `departments.id`; `subject_user_id` nullable FK `users.id`; `is_personal`; string `physical_location`; status/retention/lifecycle fields; `row_version`. | `app/models/records.py` (`RecordFile`) | Evolve in place (C1-A/C5-A). Preserve IDs/FKs/history. No parallel authoritative file table. |
| Legacy access behavior | `can_access_department(user, record_file.department_id)` and dashboard counting by `RecordFile.department_id` / subject-self visibility. | `app/security/authorization.py`; `app/web/routes_main.py` | Legacy `department_id` semantics are embedded in runtime. B1 cutover must retire them from Filing auth; B6 handles subject self-access conflict separately. |
| Dependencies | `record_documents`, `document_versions`, `record_file_events`, `file_access_grants`, `archive_transfers`, `archive_retrievals` depend on `record_files.id`; `document_filing_links` bridges Tracking and record documents. | `app/models/records.py`, `app/models/archive.py`, `app/models/tracking.py` | Additive evolution only; no PK/ID remap; no FK breakage; no Tracking schema/workflow change. |
| Schema baseline | 33-table baseline expects `record_files`. | `tests/test_schema.py` | Future schema changes require explicit migration authorization and tests in that approved phase. |

## 3. Approved direction (in principle, pending B1 freeze)

| Decision point | Direction | Status |
|---|---|---|
| Q-B1-1 | **B1-A (recommended/accepted in principle):** retain `record_files.department_id` temporarily as a legacy nullable/read-only compatibility column; add `workspace_id`, `owning_department_id`, `originating_department_id` additively; backfill by reviewed mapping; no direct copy from legacy `department_id`; retire legacy field from Filing auth after cutover; drop/rename only in a later approved cleanup migration. | Accepted in principle; documentation-only. |
| Q-B1-2 | **E1 (recommended/accepted in principle):** service-layer validation + MySQL BEFORE INSERT/UPDATE triggers for workspace-type invariants + reconciliation reports. Trigger DDL/transaction behavior must be reviewed against MySQL 8.0/InnoDB semantics, FK rules, and project migration conventions before implementation. | Accepted in principle; no trigger implementation approved. |

## 4. Field semantics

| Field | Meaning | Authoritative for | Access/auth use | Reporting/UI |
|---|---|---|---|---|
| `workspace_id` | Filing workspace boundary for the file/container. | Workspace isolation, capability/assignment scope, CR vs departmental boundary, queue/report scope. | **Yes — primary.** All Filing resource checks resolve through resource workspace. | "Filing Workspace" |
| `owning_department_id` | Departmental alignment metadata for departmental workspace files only. **NULL for Central Records files.** | Integrity/validation of departmental workspace alignment only. | **No. Never** grant/deny access. | "Owning Department (departmental alignment)" |
| `originating_department_id` | Descriptive provenance/origin metadata. | Provenance/audit/reporting only. | **No. Never** grant access, place a file in workspace, or create reciprocal CR/departmental access. | "Originating Department (provenance metadata)" |
| `department_id` (legacy) | Existing Phase 1/2 department column. | Temporary compatibility during staged migration only. | **No new semantics.** Not used by Filing auth after cutover; not written by new Filing code after cutover. | Legacy only until retired |

### D12 rules (must hold)

- Central Records workspace assignment determines filing workspace and access boundary.
- `owning_department_id` is NULL for Central Records workspace files.
- `originating_department_id` is descriptive/reporting metadata only; it never grants access.
- A department submitting a document to Central Records does not gain access to the resulting Central Records filing record.
- Originating department metadata must not place a Central Records file in a departmental workspace or create reciprocal access.
- For departmental files, workspace ownership and authorization follow the approved workspace-isolation model.
- Existing `record_files.department_id` values require careful compatibility mapping and approved migration/backfill rules; **no direct copy** into new ownership/workspace fields.

## 5. Target invariants

| ID | Invariant | Enforcement |
|---|---|---|
| INV-B1-1 | `workspace_id` is NOT NULL and FK to existing `filing_workspaces.id`. | DB FK/NN + service. |
| INV-B1-2 | If workspace type = `central_records`, `owning_department_id IS NULL`. | Service + DB trigger/guard (E1). |
| INV-B1-3 | If workspace type = `departmental`, `owning_department_id IS NOT NULL` and equals `filing_workspaces.department_id` for the file's `workspace_id`. | Service + DB trigger/guard (E1). |
| INV-B1-4 | `originating_department_id` is nullable FK to `departments.id`; provenance metadata only. | DB FK + service. |
| INV-B1-5 | Authorization decisions use `workspace_id` + active workspace assignments/capabilities + classification/exception rules; never `owning_department_id` or `originating_department_id`. | Service rule + tests/static guard. |
| INV-B1-6 | Legacy `department_id` is not used by Filing authorization and not written by new Filing code after cutover. | Cutover guard + tests/review. |
| INV-B1-7 | New operational Filing assignments/writes target only **active** workspaces; historical records remain bound to existing workspace identity unless a separately approved controlled migration occurs. | Service + DB trigger/guard/policy. |
| INV-B1-8 | `filing_workspaces.workspace_type` and departmental identity (`department_id`) are immutable once dependent Filing records/assignments/history exist, except by separately approved controlled migration. | Service + DB trigger/guard. |

**MySQL 8.0 note:** CHECK constraints cannot use subqueries or inspect another table's workspace type. Conditional workspace-type invariants require service + trigger/guard strategy, or an approved composite/discriminator alternative (E3, not selected).

## 6. Clarification 1 — Active workspace validation

### 6.1 Principle

A foreign key proves **existence** of `filing_workspaces.id`, not that the workspace is **active/eligible** for new operational use. Active-state eligibility must be enforced separately.

### 6.2 Rules

| Scenario | Rule | Rationale |
|---|---|---|
| New `record_files` creation | Allowed only when target `filing_workspaces.is_active = 1`. | Prevents new records entering inactive operational boundary. |
| New workspace access assignment/capability grant | Allowed only for active workspace, unless a separately approved governance exception exists for audited historical-read access. | Prevents routine access expansion into inactive workspace. |
| New submission targeting/acceptance creating or filing into workspace | Target workspace must be active. | Prevents new operational intake into inactive workspace. |
| File move/volume/issuance/location/custody operations | Allowed only within active workspace by default; no move into inactive workspace. | Inactive workspace is non-operational. |
| Existing historical records in inactive workspace | Records remain valid and retain `workspace_id` FK. They are not deleted or remapped by deactivation. | Preserves history, auditability, and referential integrity. |
| Read access to historical records in inactive workspace | Denied by default for routine operational roles. Allowed only through explicitly authorized, narrowly scoped, audited governance/admin or exceptional-read capability if approved by policy. | Avoids silent exposure while allowing controlled historical access. |
| Reactivation | Reactivating a workspace restores eligibility for new operational activity only after governance checks; it does not retroactively alter historical audit events. | Controlled resumption. |

### 6.3 Enforcement

- **Service layer (required):** all create/write/assign/submit/accept/move paths validate `workspace.is_active = 1`.
- **DB guard (recommended under E1):** BEFORE INSERT/UPDATE trigger on `record_files` rejects new rows or workspace reassignment targeting inactive workspace. Trigger behavior for updates to historical rows inside an inactive workspace must be explicitly specified before implementation (default: block routine updates; allow only separately approved controlled administrative correction path).
- **Audit:** workspace activation/deactivation is an audited governance event.
- **UI/reporting:** inactive workspace clearly labeled; historical records visible only where explicitly authorized.

## 7. Clarification 2 — Workspace identity changes

### 7.1 Principle

Workspace identity is a security boundary, not an editable label. Changes to `workspace_type` or departmental identity can invalidate ownership invariants and access boundaries.

### 7.2 Rules

| Field/change | Rule |
|---|---|
| `workspace_type` | **Immutable after creation.** A Central Records workspace cannot become departmental, and vice versa. |
| `filing_workspaces.department_id` for departmental workspace | **Immutable after any dependent Filing record, assignment, submission, or audit-linked operational history exists.** Before dependent data exists, change may be allowed only through audited governance action and validation. |
| Central Records `department_id` | Must remain NULL always. |
| `code`/`name`/descriptive metadata | May be changed only through audited governance process if uniqueness/integrity preserved; must not alter security meaning. |
| `is_active` | Governed state transition, audited; not a substitute for identity change. |
| Deleting workspace with dependents | Prohibited (RESTRICT/blocked). |

### 7.3 Trigger/guard strategy impact

E1 must account for **both** `record_files` and `filing_workspaces`:

- **`record_files` BEFORE INSERT/UPDATE:** validate target workspace exists, is eligible (active for new operational writes), and type/department alignment matches INV-B1-2/3.
- **`filing_workspaces` BEFORE UPDATE/DELETE (or equivalent guard):** reject `workspace_type` changes; reject `department_id` changes when dependents exist or when CR NULL rule would be violated; reject deletion with dependents. Exact MySQL trigger/constraint design requires review for locking, FK behavior, and migration privilege conventions before implementation.
- **Service-layer governance validation:** required before any workspace metadata/state change.
- **Migration exception:** any approved identity remap requires separate design, backup/restore check, full dependency reconciliation, audited migration, and explicit authorization.

## 8. Clarification 3 — Unmapped historical records and NOT NULL reconciliation

### 8.1 Problem

M1-map includes `preserve-legacy-only` for rows that cannot be safely mapped. M1-enforce proposes making `workspace_id` NOT NULL. These conflict if unresolved rows remain.

### 8.2 Reconciliation rule

**No global `workspace_id NOT NULL` constraint may be enforced until every in-scope `record_files` row has an approved, validated workspace mapping.** `preserve-legacy-only` is a blocking disposition for global Filing cutover, not a silent bypass.

### 8.3 Dispositions

| Disposition | Meaning | Cutover effect |
|---|---|---|
| `mapped` | Reviewed mapping to target workspace and metadata fields is complete and validated. | Eligible for cutover. |
| `ambiguous` | Insufficient/conflicting evidence; cannot safely map. | Blocks affected scope; must be resolved. |
| `conflict` | Mapping candidates violate invariants or evidence conflicts. | Blocks affected scope; must be resolved. |
| `preserve-legacy-only` | Cannot be safely placed in new Filing workspace model at this time; historical record preserved. | **Blocks global NOT NULL/cutover** until resolved or a separately approved exception scope is authorized. |

### 8.4 Allowed paths when unresolved rows exist

| Path | Description | Risk / requirement |
|---|---|---|
| **P1 (preferred)** | Resolve all unmapped rows before M1-enforce. | Safest; preserves simple invariant. |
| **P2 (controlled exception, separately approved)** | Defer Filing cutover for unresolved rows by keeping them outside Filing workspace operations under legacy controls, with an explicit approved scoped constraint strategy. A global NOT NULL is **not** applied. Any temporary CHECK/guard allowing NULL must be narrowly scoped, documented, time-bound, audited, and approved. | Higher complexity; risk of dual-mode confusion. Requires explicit governance approval and remediation plan. |
| **P3 (not recommended)** | Assign unresolved rows to a "Legacy Quarantine" workspace. | High risk to isolation semantics; only possible with exceptional explicit approval, strict controls, and clear non-operational status. Not default. |

### 8.5 Required controls

- Unmapped/unresolved rows must be visible in a reconciliation report and excluded from Filing workspace-scoped operational claims.
- No unresolved row may be silently defaulted to Central Records, user department, or legacy `department_id`.
- Any exception path requires: owner, rationale, risk acceptance, remediation deadline/review date, audit trail, and explicit approval.
- M1-enforce gate checklist must include: `unresolved_count = 0` for in-scope cutover, or approved exception package recorded.

## 9. Compatibility and regression constraints

| Area | Constraint |
|---|---|
| Tracking (D11) | No changes to Tracking tables, references, movement/receipt history, append-only behavior, permissions, routes, services, or `document_filing_links`. |
| Archive | No changes to archive tables/FKs/chains; `record_files.id` remains stable. |
| B6 | Subject self-access runtime conflict remains outstanding; do not silently change in B1. B6 implementation will retire it by explicit approval. |
| B2/B3 | Exceptional access and submission/resubmission lineage remain unresolved/spec-only until separately approved. |
| Phase 1 baseline | Closed Phase 1 Filing foundation remains unchanged. |

## 10. Required future acceptance gates (before any implementation)

B1 implementation/migration must not start until:

1. B1 spec frozen (this document clarified and approved).
2. B2/B3/B6 specs resolved and approved as needed for target phase scope.
3. Explicit implementation/migration authorization granted.
4. Verified backup/restore check completed; `records_db` untouched.
5. Additive migration plan reviewed for MySQL 8.0/InnoDB/FK/trigger behavior.
6. Tests defined for invariants, active-workspace rules, workspace identity immutability, unmapped-row gate, Tracking/Archive regressions, and authorization boundaries.

## 11. Recommendation

Accept **B1-A** and **E1 in principle**, with Clarifications 1–3 incorporated above. Freeze B1 only after these clarifications are reviewed and accepted. This remains **documentation-only**; no code, DB, or migration work is authorized.
## 12. B1 Freeze Note

Approved as B1 specification baseline on 2026-11-25 (user decision), subject to implementation-time technical review for exact MySQL trigger/constraint behavior, transaction semantics, FK rules, and project migration conventions. Documentation-only; no implementation authorized.
