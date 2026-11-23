# Final Filing Database and Technical Design Package (Corrected v2.5.3)

**Status:** Corrected design package for review â€” **no implementation, no code changes, no Alembic migrations, no database changes**.  
**Date:** 2026-11-23  
**Scope:** Filing module only. Tracking redesign is **not** approved by this package.  
**Boundaries:** Preserve all existing Phase 1/2 functionality, especially working Tracking. Do not weaken workspace access-control rules.

---

## 0. Executive technical verdict

**Verdict:** Architecture and boundaries remain sound and are accepted in direction. v2.5.3 applies focused reconciliation corrections to v2.5.2; it does **not** redesign Filing, Tracking, or workspace boundaries. This remains a **review document only** and is **not migration-ready** or implementation approval. The validation checklist and correction register are design aids, not proof; actual relationships, constraints, state transitions, concurrency behavior, and Tracking regressions must be tested on a backup copy before any migration readiness claim.

| Criterion | Verdict | Notes |
|---|---|---|
| Architecture and boundaries | **Accept** | Central Records/departmental isolation, submission-only boundary, no employee RMS access, System Administrator technical-only boundary, Filing/Tracking separation preserved. Exceptional SA access remains narrowly controlled and never routine. |
| Database integrity | **Corrected in design; verification pending** | v2 A-J, v2.1 1-6, v2.2 1-10, v2.3 1-7, and v2.4 1-7 addressed in text. MySQL cannot declaratively enforce all cross-row/workflow/transition rules; those are explicitly classified and must be tested. |
| MySQL 8.0 enforceability | **Mostly yes** | PK/FK/UK/CHECK/generated STORED/composite FKs/triggers/transactions are MySQL 8.0/InnoDB compatible. Folio overlap, workspace-type checks on referenced rows, polymorphic exceptional-access resource ownership, attachment-count consistency, status-transition sequencing, and some workflow prerequisites require service/trigger enforcement. |
| Security against cross-workspace access | **Yes, by design** | Requires workspace-scoped service layer, scoped queries, IDOR-safe fetches, no cross-workspace search, strict RBAC+workspace capabilities, audited exceptional access. DB constraints are defense-in-depth. |
| Migration readiness | **Not approved** | No migration execution. Requires approved business decisions D1-D14, read-only live DB/Alembic/dependency inspection, draft additive migrations on backup copy, and passing migration/concurrency/security/regression tests. D14 is recommended but not approved. |

---

## 0.1 Correction register

**ID normalization (v2.5.3):** Prior register rows are preserved as historical records. Earlier versions used mixed IDs (`A-J`, `v2.x-y`, and `v2.5.1-x` style). From v2.5.3 onward, correction IDs use `vMAJOR.MINOR-N`. Existing rows are not renumbered; this note resolves the inconsistency without rewriting historical evidence.

| ID | Finding | Correction | Enforcement |
|---|---|---|---|
| A | Submission item could match source workspace different from parent submission | `file_submissions` UK(`id,source_workspace_id`); `file_submission_items` composite FK to it | DB FK |
| B | Folio event could identify wrong file | `folio_assignment_events` references document identity via `record_documents(id,record_file_id,workspace_id)` and event volume via `file_volumes(id,record_file_id,workspace_id)`; preserves historical volume identity | DB FK + service |
| C | Attachment could be associated with wrong parent file | `record_document_attachments` composite FK `(record_document_id,record_file_id,workspace_id) -> record_documents(id,record_file_id,workspace_id)` | DB FK |
| D | Submission result document could belong to different CR file | `file_submissions` result doc composite FK to `record_documents(id,record_file_id,workspace_id)` + result-pair/acceptance CHECKs | DB FK + CK |
| E | Submission events not tied to actual submission workspaces | `file_submission_events` composite FK to `file_submissions(id,source_workspace_id,target_workspace_id)` | DB FK |
| F | Personal-file CHECK ineffective | Meaningful CHECK requires `subject_display_name` for personal files; no employee RMS account | DB CK + service |
| G | Issuance status/date contradictions | Issuance state model replaced with `pending_handover/issued/returned/cancelled/lost_reported`; status/date/handover/cancel CHECKs aligned | DB CK |
| H | "At most one CR workspace" not "exactly one" | DB enforces at most one by `workspace_key` UK; deployment validation ensures exactly one active CR before Filing operational | DB UK + service/ops |
| I | Exceptional access scope weak | `workspace_id` NN; no self-authorise; limited action ENUM; resource/workspace ownership validated by service | DB NN/CK + service |
| J | Reference generation schema missing | `file_reference_sequences` + safe concurrent first-time creation/upsert+lock procedure | DB UK + service tx |
| v2.1-1 | Folio default contradicted CHECK | `folio_state` default `awaiting_foliation` | DB default/CK |
| v2.1-2 | Physical receipt consistency undefined | Physical receipt status/timestamp/by-user CHECK; auditable events | DB CK + service/events |
| v2.1-3 | Submission acceptance outcome ambiguous | Accepted requires result file; no pre-acceptance result refs | DB CK + service tx |
| v2.1-4 | Physical-only/electronic-copy consistency | CHECK prevents physical-only+electronic-copy contradiction; attachment tx maintains `has_electronic_copy` | DB CK + service |
| v2.1-5 | Issuance cancellation ambiguous | Cancellation only before handover; after handover use return/lost workflow | DB CK + service |
| v2.1-6 | Department ownership consistency ambiguous | MySQL 8.0 null-safe trigger comparison; service validation primary | Trigger/service |
| v2.2-1 | Unsupported MySQL `IS DISTINCT FROM` | Replaced with null-safe `<=>` logic: `NOT (NEW.owning_department_id <=> ws_dept_id)` | MySQL 8.0 trigger syntax |
| v2.2-2 | Document movement/fixed-volume FK conflict | Document may move between volumes within same file/workspace only via audited tx; no cross-file/cross-workspace move in initial design. Folio events store event volume and FK to file_volumes, not current document volume. | DB FK + service tx |
| v2.2-3 | Physical receipt prerequisite for acceptance | `digital_copy` acceptance requires no physical receipt; `physical_original` and custody-intended `hybrid` require `physical_receipt_status='received'` before acceptance; copy-filing `hybrid` requires `not_applicable` | DB CK + service tx |
| v2.2-4 | Issuance default-state inconsistency | Added `pending_handover` default; handover tx moves to `issued`; CHECK and insert workflow aligned | DB CK/default + service tx |
| v2.2-5 | Submission decision consistency weak | Added `ck_file_submissions_decision_consistency` for required/prohibited decision fields by status | DB CK |
| v2.2-6 | Issuance history preservation undefined | Added dedicated immutable `file_issuance_events`; audit log remains supplementary | DB table + trigger/service |
| v2.2-7 | Sequence first-time creation race | Defined safe insert/upsert + `SELECT ... FOR UPDATE` allocation procedure | Service tx + DB UK |
| v2.2-8 | `subject_user_id` unjustified/risky | Removed. Personal-file subject uses `subject_display_name` + optional `subject_employee_ref`; no RMS employee account | Schema + policy |
| v2.2-9 | Physical location movement atomicity unspecified | Defined single transaction: lock file, validate location, update `record_files.physical_location_id`, insert movement, audit, commit | Service tx |
| v2.2-10 | Submission transitions/inactive assignment state unclear | Added submission status-transition matrix and clarified workspace-assignment inactive vs revoked states | Service tx + schema rules |
| v2.3-1 | Volume-move history incomplete | Added `old_volume_id`/`new_volume_id` to `folio_assignment_events` with composite FKs and shape CHECK; move tx records both volume IDs and old/new folio range | DB FK/CK + service tx |
| v2.3-2 | Expected return checked against wrong timestamp | Kept `issued_at` as creation/request timestamp; handover tx requires `expected_return_at >= handed_over_at`; CHECK enforces when handed over | Service tx + DB CK |
| v2.3-3 | Lost-report state/history gap | Tightened lost/returned CHECKs; added `lost_reported_at/by_user_id`, `recovered_at/by_user_id`; added `recovered` issuance event type and lifecycle rules | DB CK + service tx/events |
| v2.3-4 | Prefix collision possible across workspaces | Added `file_reference_prefix_registry` with globally unique `prefix` ownership and sequence FK to registry | DB UK/FK + service validation |
| v2.3-5 | Hybrid submission intent inconsistent | Acceptance physical-receipt requirement now depends on intent/custody: copy-for-filing hybrids require `not_applicable`; original-custody hybrids/physical originals require `received` before acceptance | DB CK + service tx |
| v2.3-6 | Submission administrative receipt lifecycle unclear | Added `ck_file_submissions_receipt_consistency` and transition rules for `received_by_user_id/received_at` separate from physical receipt | DB CK + service tx |
| v2.3-7 | Documentation/table-count inconsistency | Reconciled table count to 20 Filing tables (v2.5.3 adds `workspace_access_assignment_events` as a full schema table); updated inventory/ER/FK summary/enforcement matrix/checklist/package text | Documentation |
| v2.4-1 | Prefix registry/sequence mismatch possible | Removed duplicated `file_reference_sequences.prefix`; sequence references registry `(id,workspace_id)` and retrieves prefix from registry; added prefix lifecycle rule (no rename/reassign after use) | DB FK/UK + service/ops policy |
| v2.4-2 | Cancelled submission could leave physical custody unresolved | Added `ck_file_submissions_cancel_physical_custody`: cancellation allowed only when physical receipt is not applicable/not_received or has been returned; custody-resolving tx required before cancel | DB CK + service tx |
| v2.4-3 | Cancelled issuance could retain handover details | Tightened cancelled issuance CHECK to require `issued_by_user_id IS NULL` and `condition_out IS NULL` | DB CK |
| v2.4-4 | Issuance handover timestamp chronology incomplete | Added `ck_file_issuances_handover_after_issue` (`handed_over_at IS NULL OR handed_over_at >= issued_at`); handover tx enforces same rule | DB CK + service tx |
| v2.4-5 | Admin-receipt cancellation exception inconsistent with CHECK | Made policy explicit: cancellation before CR admin receipt is not represented as `status='cancelled'` while keeping receipt NULL; use `cancelled_before_receipt` submission event and terminal `rejected`/policy-defined pre-receipt closure, or record receipt then cancel. Transition matrix and CHECK aligned. | DB CK + service tx/matrix |
| v2.4-6 | Recovery sequencing not explicit | Defined exact recovery-then-return transaction: lock issuance, confirm lost_reported, record recovery actor/time, insert recovered event, record return, insert returned event, update status, commit. | Service tx + immutable events |
| v2.4-7 | Prefix ownership lifecycle undefined / FK declarations incomplete | Defined prefix registry lifecycle (no reassignment/rename after use; deactivate stops new allocations; historical lookups preserved). Added explicit FK declaration reconciliation note and named FK lists for columns marked FK. | Schema/policy + documentation |
| v2.5-1 | ER diagram stale after prefix removal | Removed `string prefix` from `file_reference_sequences` in §2 ER diagram to match §1.2.19. | Documentation |
| v2.5-2 | FK-labelled columns lacked explicit named declarations | Reconciled FK-labelled columns in schema tables with explicit named FK declarations, delete rules, and self/composite references where applicable. Full DDL draft must still reconcile every FK before migration. | Documentation/schema specification |
| v2.5-3 | Pre-receipt withdrawal unresolved | Added dedicated terminal status `withdrawn_before_receipt` (recommended; requires approval). Submission cannot be cancelled before CR admin receipt; pre-receipt withdrawal is explicit terminal state with no fabricated receipt. | DB CK + service tx/matrix (approval required) |
| v2.5-4 | Physical custody history reversible by status edits | Defined irreversible physical-receipt history: once `physical_received_at/by` recorded, receipt fact is immutable; only recorded return/not-received resolution paths allowed by service; events immutable. | Service tx + immutable events + CHECK support |
| v2.5-5 | Submission source/target workspace provenance under-specified | Added explicit validation rules: source workspace must be departmental and match `source_department_id`; target must be active Central Records; validated on create and process. | DB trigger/service validation (cross-table) |
| v2.5.1-1 | Conflicting FK delete rules on history-bearing submission fields | Changed `file_submissions.received_by_user_id`, `physical_received_by_user_id`, `physical_returned_by_user_id`, and `decision_by_user_id` from `ON DELETE SET NULL` to `ON DELETE RESTRICT`; history-bearing actor identities preserved. | DB FK/CK consistency |
| v2.5.1-2 | Other SET NULL FKs inconsistent with active/history constraints | Reviewed all `ON DELETE SET NULL` FKs against CHECKs/state rules. Kept only those compatible with nullable/audit-safe history (`workspace_access_assignments` grant/revoke actor refs; `exceptional_access_grants.revoked_by_user_id` guarded by service rule; `file_reference_prefix_registry` allocated/deactivated-by refs). No other conflicting SET NULL found. | Schema review |
| v2.5.1-3 | Version/decision/documentation drift | Updated title/verdict/register heading to v2.5.1; executive summary requires D1-D14; target workspace active requirement reconciled across matrix/acceptance/enforcement/checklist. | Documentation |
| v2.5.2-1 | Pre-receipt withdrawal allowed while physical receipt awaiting | Narrowed `withdrawn_before_receipt` to physical receipt `not_applicable` or `not_received` only. Awaiting-receipt withdrawal requires a separate approved recall/return/custody-resolution process before terminal withdrawal; no new tables added in this design correction. | DB CK + service tx/matrix |
| v2.5.2-2 | Returned-for-correction allowed with unresolved physical custody | `returned_for_correction` now requires resolved physical custody when CR has received original; custody must be returned/resolved by explicit recorded process before terminal correction return. History remains immutable. | DB CK + service tx/matrix |
| v2.5.3-1 | Awaiting-receipt return-for-correction lifecycle incomplete | Explicitly prohibited direct `returned_for_correction` while `physical_receipt_status='awaiting_receipt'`; defined recall/return/custody-resolution workflow with actors, authorization, immutable events, timestamps, reasons, outcomes, and permitted transitions before terminal correction return. | DB CK + service tx/matrix |
| v2.5.3-2 | FK declarations incomplete/generic in key tables | Added complete named FK declarations (source cols, referenced table/cols, order/types, ON DELETE/UPDATE, supporting unique keys) for all Filing tables, with explicit attention to `workspace_access_assignments`, `file_types`, `file_categories`, `physical_locations`, `record_files`, `record_documents`, `record_document_attachments`, `file_location_movements`, `file_issuances`, `file_issuance_events`. | Schema specification |
| v2.5.3-3 | Workspace assignment history model ambiguous | Adopted mutable current-row + immutable `workspace_access_assignment_events` history model; reconciled `uq_workspace_access_user_workspace`/active-slot behavior; defined revocation/reactivation/role-change/regrant rules. | DB schema + service tx |
| v2.5.3-8 | Assignment event could mismatch assignment workspace/user by independent FKs | Added `uq_workspace_access_id_workspace_user` on `workspace_access_assignments` and replaced independent event FKs with composite FK `fk_workspace_access_events_assignment_workspace_user(assignment_id,workspace_id,user_id)` referencing assignment `(id,workspace_id,user_id)`. | DB FK/UK |
| v2.5.3-9 | Table inventory/count and section-reference inconsistencies | Confirmed `workspace_access_assignment_events` has complete schema definition and is included in 20-table inventory; reconciled section numbering (`1.2.3` events, `1.2.4` exceptional access), removed duplicated transfer-request matrix row, and cleaned § encoding artifacts. | Documentation |
| v2.5.3-4 | `transfer_request` acceptance ambiguous | Initial implementation: `transfer_request` cannot become `accepted`; acceptance tx rejects it. CHECK/transition/case/enforcement matrix reconciled; filing acceptance never implies ownership transfer. | DB CK + service tx/matrix |
| v2.5.3-5 | Returned issuance without loss report could retain loss/recovery fields | Tightened `ck_file_issuances_status_dates`: returned with no loss report requires all loss/recovery fields NULL; lost-returned path preserves complete recovery sequence. | DB CK |
| v2.5.3-6 | File/volume lifecycle timestamps inconsistent with statuses | Added `ck_record_files_status_dates` and `ck_file_volumes_status_dates`; defined close/archive/transfer/dispose timestamp rules and service-enforced transitions. | DB CK + service tx |
| v2.5.3-7 | Correction register ID/version inconsistency | Added normalization note; preserved historical IDs; standardized new v2.5.3 IDs. | Documentation |

---

## 1. Corrected complete Filing database schema

### 1.1 Conventions and assumptions

| Convention | Meaning |
|---|---|
| PK | Primary key |
| FK | Foreign key, `ON DELETE RESTRICT` unless stated |
| NN / N | NOT NULL / NULL |
| UK | Unique constraint/index |
| CK | CHECK constraint (MySQL 8.0.16+ enforces) |
| IDX | Non-unique index |
| G-STORED | Generated STORED column |
| AI | Auto-increment |

**Assumptions:** MySQL 8.0+, InnoDB, `utf8mb4_0900_ai_ci`, `DATETIME(6)`, strict SQL mode, transactions enabled. MySQL composite FKs use MATCH SIMPLE behavior: if any FK column is NULL, the FK is not enforced for that row; required relationships must have NN participating columns or a CHECK that forces them present. `IS DISTINCT FROM` is **not** used; MySQL null-safe equality is `<=>`. Every column marked FK in this package has an explicit named FK declaration in its table constraints; delete/update rules default to `ON DELETE RESTRICT ON UPDATE RESTRICT` unless stated otherwise. Full DDL draft must still be reconciled against this list before migration.

### 1.2 Table inventory (20 tables)

| # | Table | Purpose |
|---|---|---|
| 1 | `filing_workspaces` | Central Records / departmental workspace boundaries |
| 2 | `workspace_access_assignments` | Current mutable workspace-scoped capability assignments (one active row per workspace/user/capability) |
| 3 | `workspace_access_assignment_events` | Immutable assignment grant/revoke/reactivate/role-change history |
| 4 | `exceptional_access_grants` | Narrow, audited exceptional technical access |
| 5 | `file_types` | Workspace-scoped file type definitions |
| 6 | `file_categories` | Workspace-scoped category hierarchy |
| 7 | `physical_locations` | Workspace-scoped physical storage locations |
| 8 | `record_files` | Logical filing records/files |
| 9 | `file_volumes` | File volumes and folio capacity |
| 10 | `record_documents` | Documents/folios metadata within files/volumes |
| 11 | `folio_assignment_events` | Immutable folio/range/volume-move history |
| 12 | `record_document_attachments` | Electronic attachment versions |
| 13 | `file_location_movements` | Immutable physical location movement history |
| 14 | `file_issuances` | Physical file issuance/custody state |
| 15 | `file_issuance_events` | Immutable issuance lifecycle history |
| 16 | `file_submissions` | Controlled cross-workspace submission workflow |
| 17 | `file_submission_items` | Submission items/provenance |
| 18 | `file_submission_events` | Immutable submission lifecycle history |
| 19 | `file_reference_prefix_registry` | Globally managed prefix ownership for references |
| 20 | `file_reference_sequences` | Concurrent reference sequence allocation |

### 1.3 Table definitions

#### 1.2.1 `filing_workspaces`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | INT | NN | AI | PK |
| `code` | VARCHAR(30) | NN |  | UK |
| `name` | VARCHAR(120) | NN |  | UK |
| `workspace_type` | ENUM('central_records','departmental') | NN |  |  |
| `department_id` | INT | N | NULL | FK `departments.id` |
| `is_active` | TINYINT(1) | NN | 1 |  |
| `workspace_key` | VARCHAR(40) | NN | G-STORED | `CASE WHEN workspace_type='central_records' THEN 'CR' ELSE CONCAT('DEPT:', department_id) END` |
| `created_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `updated_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) ON UPDATE |  |

**Constraints/indexes:** PK(`id`); UK `uq_filing_workspaces_code`(`code`); UK `uq_filing_workspaces_name`(`name`); UK `uq_filing_workspaces_workspace_key`(`workspace_key`); FK `fk_filing_workspaces_department`(`department_id`) -> `departments(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; CK `ck_filing_workspaces_type_dept` (`(workspace_type='central_records' AND department_id IS NULL) OR (workspace_type='departmental' AND department_id IS NOT NULL)`); IDX(`workspace_type`,`is_active`).

**Rules:** At most one Central Records workspace and one departmental workspace per department by DB. Deployment seed/validation must ensure exactly one active Central Records workspace exists before Filing becomes operational. Deactivating the last active Central Records workspace is blocked by service policy unless an explicitly approved governance procedure exists. Workspace department remap after operational data exists is blocked by service policy; any approved remap requires controlled migration.

#### 1.2.2 `workspace_access_assignments`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `workspace_id` | INT | NN |  | FK `filing_workspaces.id` |
| `user_id` | INT | NN |  | FK `users.id` |
| `capability_code` | VARCHAR(80) | NN |  | Workspace-scoped capability |
| `is_active` | TINYINT(1) | NN | 1 | current mutable state |
| `granted_by_user_id` | INT | N | NULL | FK `users.id` SET NULL |
| `granted_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) | current grant/reactivation timestamp |
| `revoked_by_user_id` | INT | N | NULL | FK `users.id` SET NULL |
| `revoked_at` | DATETIME(6) | N | NULL |  |
| `revoke_reason` | VARCHAR(255) | N | NULL |  |
| `active_slot` | TINYINT | N | G-STORED | `CASE WHEN is_active=1 AND revoked_at IS NULL THEN 1 ELSE NULL END` |
| `created_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `updated_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) ON UPDATE |  |

**Constraints/indexes:** PK(`id`); UK `uq_workspace_access_user_workspace_capability`(`workspace_id`,`user_id`,`capability_code`); UK `uq_workspace_access_active_slot`(`workspace_id`,`user_id`,`capability_code`,`active_slot`); UK `uq_workspace_access_id_workspace_user`(`id`,`workspace_id`,`user_id`) (supports composite FK from `workspace_access_assignment_events`); FK `fk_workspace_access_workspace`(`workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_workspace_access_user`(`user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_workspace_access_granted_by`(`granted_by_user_id`) -> `users(id)` ON DELETE SET NULL ON UPDATE RESTRICT; FK `fk_workspace_access_revoked_by`(`revoked_by_user_id`) -> `users(id)` ON DELETE SET NULL ON UPDATE RESTRICT; CK `ck_workspace_access_active_slot`(`active_slot IS NULL OR active_slot=1`); CK `ck_workspace_access_state`(`(is_active=1 AND revoked_at IS NULL AND revoked_by_user_id IS NULL AND revoke_reason IS NULL) OR (is_active=0 AND revoked_at IS NOT NULL)`); IDX(`user_id`,`is_active`,`revoked_at`); IDX(`workspace_id`,`capability_code`,`is_active`).

**v2.5.3 model (resolved):** **One mutable current assignment row per `(workspace_id,user_id,capability_code)` + immutable history events.** This reconciles uniqueness and history: `uq_workspace_access_user_workspace_capability` prevents duplicate current rows; `active_slot` UK prevents ambiguous "active" states and allows at most one active row for the natural key. History is preserved in `workspace_access_assignment_events`. Events are bound to the assignment's workspace/user by composite FK (`assignment_id,workspace_id,user_id`) -> `workspace_access_assignments(id,workspace_id,user_id)`, supported by `uq_workspace_access_id_workspace_user`; independent FKs are not relied on for that combined relationship.

**Lifecycle rules:**  
- **Grant:** insert active row if absent; insert `granted` event in same tx.  
- **Revocation:** `UPDATE` row to `is_active=0`, set `revoked_at/by/reason`, clear `active_slot` by generated value; insert `revoked` event.  
- **Reactivation/re-grant:** `UPDATE` same row back to active with new `granted_at/by`, clear revocation fields; insert `reactivated` event. No duplicate natural-key row.  
- **Role/capability change:** represented as revoke old capability row + grant/reactivate new capability row in same audited tx; both events recorded. No in-place capability_code mutation after history exists.  
- All changes require authorization, audit log, and immutable assignment event in same tx.

#### 1.2.3 `workspace_access_assignment_events` (immutable, v2.5.3)

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `assignment_id` | BIGINT | NN |  | FK `workspace_access_assignments.id` |
| `workspace_id` | INT | NN |  |  |
| `user_id` | INT | NN |  | affected user |
| `capability_code` | VARCHAR(80) | NN |  |  |
| `event_type` | ENUM('granted','revoked','reactivated','suspended','capability_changed_from','capability_changed_to') | NN |  |  |
| `actor_user_id` | INT | NN |  | FK `users.id` |
| `reason` | VARCHAR(255) | N | NULL | required for revoke/suspend/change by policy |
| `event_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `details` | JSON | N | NULL | structured non-secret metadata |

**Constraints/indexes:** PK(`id`); FK `fk_workspace_access_events_assignment_workspace_user`(`assignment_id`,`workspace_id`,`user_id`) -> `workspace_access_assignments(id,workspace_id,user_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_workspace_access_id_workspace_user`; prevents an event referencing an assignment belonging to a different workspace or user); FK `fk_workspace_access_events_actor`(`actor_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; IDX(`assignment_id`,`event_at`); IDX(`workspace_id`,`event_at`); IDX(`user_id`,`event_at`); append-only trigger blocks UPDATE/DELETE.

#### 1.2.4 `exceptional_access_grants`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `requester_user_id` | INT | NN |  | FK `users.id` |
| `authorised_by_user_id` | INT | NN |  | FK `users.id` |
| `workspace_id` | INT | NN |  | FK `filing_workspaces.id` |
| `resource_type` | ENUM('record_file','record_document','submission','attachment') | NN |  |  |
| `resource_id` | BIGINT | NN |  | Polymorphic ID |
| `action_code` | ENUM('view_metadata','view_content','download_copy','support_diagnostic_read') | NN |  | No routine ops |
| `justification` | TEXT | NN |  |  |
| `authorised_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `starts_at` | DATETIME(6) | NN |  |  |
| `ends_at` | DATETIME(6) | NN |  |  |
| `revoked_at` | DATETIME(6) | N | NULL |  |
| `revoked_by_user_id` | INT | N | NULL | FK `users.id` SET NULL |
| `created_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |

**Constraints/indexes:** PK(`id`); FK `fk_exceptional_access_requester`(`requester_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_exceptional_access_authoriser`(`authorised_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_exceptional_access_workspace`(`workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_exceptional_access_revoked_by`(`revoked_by_user_id`) -> `users(id)` ON DELETE SET NULL ON UPDATE RESTRICT; CK `ck_exceptional_access_self_auth`(`authorised_by_user_id <> requester_user_id`); CK `ck_exceptional_access_window`(`ends_at > starts_at`); CK `ck_exceptional_access_justification`(`CHAR_LENGTH(TRIM(justification)) >= 10`); IDX(`requester_user_id`,`starts_at`,`ends_at`,`revoked_at`); IDX(`workspace_id`,`resource_type`,`resource_id`).

**Rules:** Service validates resource exists, matches type, and belongs to workspace. System Administrator cannot self-authorise or use grant for routine filing/retrieval/issuance/submission review. Future system-wide technical scope requires separate approved model.

#### 1.2.5 `file_types`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | INT | NN | AI | PK |
| `workspace_id` | INT | NN |  | FK `filing_workspaces.id` |
| `code` | VARCHAR(30) | NN |  |  |
| `name` | VARCHAR(120) | NN |  |  |
| `description` | VARCHAR(255) | N | NULL |  |
| `is_active` | TINYINT(1) | NN | 1 |  |

**Constraints/indexes:** PK(`id`); UK `uq_file_types_workspace_code`(`workspace_id`,`code`); UK `uq_file_types_workspace_name`(`workspace_id`,`name`); UK `uq_file_types_id_workspace`(`id`,`workspace_id`); FK `fk_file_types_workspace`(`workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; IDX(`workspace_id`,`is_active`).

#### 1.2.6 `file_categories`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | INT | NN | AI | PK |
| `workspace_id` | INT | NN |  | FK `filing_workspaces.id` |
| `parent_id` | INT | N | NULL | self, same workspace |
| `code` | VARCHAR(30) | NN |  |  |
| `name` | VARCHAR(120) | NN |  |  |
| `parent_key` | INT | NN | G-STORED | `COALESCE(parent_id,0)` |
| `is_active` | TINYINT(1) | NN | 1 |  |
| `retention_months` | INT | N | NULL |  |

**Constraints/indexes:** PK(`id`); UK `uq_file_categories_id_workspace`(`id`,`workspace_id`); UK `uq_file_categories_workspace_parent_name`(`workspace_id`,`parent_key`,`name`); UK `uq_file_categories_workspace_code`(`workspace_id`,`code`); FK `fk_file_categories_workspace`(`workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_categories_parent_same_workspace`(`parent_id`,`workspace_id`) -> `file_categories(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_categories_id_workspace`); CK `ck_file_categories_retention_nonneg`(`retention_months IS NULL OR retention_months >= 0`); IDX(`workspace_id`,`parent_id`,`is_active`).

#### 1.2.7 `physical_locations`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | INT | NN | AI | PK |
| `workspace_id` | INT | NN |  | FK `filing_workspaces.id` |
| `label` | VARCHAR(255) | NN |  |  |
| `site` | VARCHAR(120) | N | NULL |  |
| `room` | VARCHAR(120) | N | NULL |  |
| `cabinet` | VARCHAR(120) | N | NULL |  |
| `shelf` | VARCHAR(120) | N | NULL |  |
| `box` | VARCHAR(120) | N | NULL |  |
| `is_active` | TINYINT(1) | NN | 1 |  |

**Constraints/indexes:** PK(`id`); UK `uq_physical_locations_id_workspace`(`id`,`workspace_id`); UK `uq_physical_locations_workspace_label`(`workspace_id`,`label`); FK `fk_physical_locations_workspace`(`workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; IDX(`workspace_id`,`is_active`).

#### 1.2.8 `record_files`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | INT | NN | AI | PK |
| `workspace_id` | INT | NN |  | FK `filing_workspaces.id` |
| `file_reference` | VARCHAR(80) | NN |  | UK global |
| `title` | VARCHAR(255) | NN |  |  |
| `file_type_id` | INT | NN |  |  |
| `category_id` | INT | NN |  |  |
| `owning_department_id` | INT | N | NULL | FK `departments.id`; metadata only |
| `classification_id` | INT | NN |  | FK `security_classifications.id` |
| `physical_location_id` | INT | N | NULL | current managed location |
| `current_volume_id` | INT | N | NULL | NULL only during create-file tx before volume set |
| `status` | ENUM('open','closed','transferred','archived','disposed') | NN | 'open' |  |
| `is_personal` | TINYINT(1) | NN | 0 |  |
| `subject_display_name` | VARCHAR(200) | N | NULL | required for personal file |
| `subject_employee_ref` | VARCHAR(80) | N | NULL | optional external HR ref; not RMS user |
| `opened_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `closed_at` | DATETIME(6) | N | NULL | required when not open; see lifecycle rule |
| `created_by_user_id` | INT | NN |  | FK `users.id` |
| `row_version` | INT | NN | 1 | optimistic concurrency |

**Constraints/indexes:** PK(`id`); UK `uq_record_files_reference`(`file_reference`); UK `uq_record_files_id_workspace`(`id`,`workspace_id`); FK `fk_record_files_workspace`(`workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_record_files_owning_department`(`owning_department_id`) -> `departments(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_record_files_classification`(`classification_id`) -> `security_classifications(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_record_files_created_by`(`created_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_record_files_type_workspace`(`file_type_id`,`workspace_id`) -> `file_types(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_types_id_workspace`); FK `fk_record_files_category_workspace`(`category_id`,`workspace_id`) -> `file_categories(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_categories_id_workspace`); FK `fk_record_files_location_workspace`(`physical_location_id`,`workspace_id`) -> `physical_locations(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_physical_locations_id_workspace`); FK `fk_record_files_current_volume`(`current_volume_id`,`id`,`workspace_id`) -> `file_volumes(id,record_file_id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_volumes_id_file_workspace`; added by ALTER after `file_volumes` exists); CK `ck_record_files_personal_subject`(`(is_personal=0) OR (subject_display_name IS NOT NULL AND CHAR_LENGTH(TRIM(subject_display_name)) > 0)`); CK `ck_record_files_status_dates`(`(status='open' AND closed_at IS NULL) OR (status IN ('closed','transferred','archived','disposed') AND closed_at IS NOT NULL AND closed_at >= opened_at)`); IDX(`workspace_id`,`status`,`opened_at`); IDX(`workspace_id`,`file_reference`).

**v2.5.3 lifecycle timestamps:** `closed_at` is the terminal lifecycle timestamp for any non-open file state. `open -> closed/transferred/archived/disposed` requires setting `closed_at` in the same audited tx. Reopening is not modeled in initial design; if approved later, it requires explicit policy, event/audit, and CHECK revision. `transferred` and `disposed` are terminal administrative states; `archived` is terminal unless a separately approved retrieval/reactivation workflow exists.

**v2.2-8:** `subject_user_id` removed. No employee RMS account; no RMS user linkage for personal-file subject identity in initial design.

**Department ownership rule (v2.2-1):** `owning_department_id` is business metadata, never access control. Service validates on create/update. DB trigger defense on INSERT/UPDATE:

```sql
-- MySQL 8.0 trigger logic (illustrative)
SELECT workspace_type, department_id
  INTO ws_type, ws_dept_id
  FROM filing_workspaces
 WHERE id = NEW.workspace_id;

IF ws_type = 'departmental' AND NOT (NEW.owning_department_id <=> ws_dept_id) THEN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Departmental file owning_department_id must match workspace department';
END IF;
```

For Central Records workspace, `owning_department_id` may be NULL or an approved originating department metadata value (D12); it must not grant access.

#### 1.2.9 `file_volumes`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | INT | NN | AI | PK |
| `workspace_id` | INT | NN |  |  |
| `record_file_id` | INT | NN |  |  |
| `volume_no` | INT | NN |  | >=1 |
| `max_folios` | INT | NN |  | configurable |
| `folio_unit` | VARCHAR(30) | NN | 'page' | policy snapshot |
| `status` | ENUM('open','closed','archived') | NN | 'open' |  |
| `opened_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `closed_at` | DATETIME(6) | N | NULL | required when not open |
| `created_by_user_id` | INT | NN |  | FK `users.id` |

**Constraints/indexes:** PK(`id`); UK `uq_file_volumes_id_file_workspace`(`id`,`record_file_id`,`workspace_id`); UK `uq_file_volumes_id_workspace`(`id`,`workspace_id`); UK `uq_file_volumes_file_volume_no`(`record_file_id`,`volume_no`); FK `fk_file_volumes_workspace`(`workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_volumes_file_workspace`(`record_file_id`,`workspace_id`) -> `record_files(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_files_id_workspace`); FK `fk_file_volumes_created_by`(`created_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; CK `ck_file_volumes_no`(`volume_no >= 1`); CK `ck_file_volumes_max_folios`(`max_folios >= 1`); CK `ck_file_volumes_status_dates`(`(status='open' AND closed_at IS NULL) OR (status IN ('closed','archived') AND closed_at IS NOT NULL AND closed_at >= opened_at)`); IDX(`workspace_id`,`record_file_id`,`status`).

**v2.5.3 lifecycle timestamps:** `open -> closed/archived` sets `closed_at` in same audited tx. `archived` is terminal for initial design unless separately approved. Volume status changes must be consistent with parent file lifecycle by service rule (e.g., archived file cannot have open volume except during explicitly approved migration workflow; not modeled).

#### 1.2.10 `record_documents`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | INT | NN | AI | PK |
| `workspace_id` | INT | NN |  |  |
| `record_file_id` | INT | NN |  |  |
| `volume_id` | INT | NN |  | current volume |
| `title` | VARCHAR(255) | NN |  |  |
| `document_date` | DATE | N | NULL |  |
| `description` | TEXT | N | NULL |  |
| `folio_state` | ENUM('assigned','awaiting_foliation','scanned_after_foliation') | NN | 'awaiting_foliation' |  |
| `folio_start` | INT | N | NULL |  |
| `folio_end` | INT | N | NULL |  |
| `is_physical_only` | TINYINT(1) | NN | 0 |  |
| `has_electronic_copy` | TINYINT(1) | NN | 0 | maintained by attachment tx |
| `created_by_user_id` | INT | NN |  | FK `users.id` |
| `created_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `updated_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) ON UPDATE |  |

**Constraints/indexes:** PK(`id`); UK `uq_record_documents_id_workspace`(`id`,`workspace_id`); UK `uq_record_documents_id_file_workspace`(`id`,`record_file_id`,`workspace_id`); UK `uq_record_documents_id_file_volume_workspace`(`id`,`record_file_id`,`volume_id`,`workspace_id`); FK `fk_record_documents_file_workspace`(`record_file_id`,`workspace_id`) -> `record_files(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_files_id_workspace`); FK `fk_record_documents_volume_file_workspace`(`volume_id`,`record_file_id`,`workspace_id`) -> `file_volumes(id,record_file_id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_volumes_id_file_workspace`); FK `fk_record_documents_created_by`(`created_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; CK `ck_record_documents_folio_state` (`(folio_state='awaiting_foliation' AND folio_start IS NULL AND folio_end IS NULL) OR (folio_state IN ('assigned','scanned_after_foliation') AND folio_start IS NOT NULL AND folio_end IS NOT NULL AND folio_start>=1 AND folio_end>=folio_start)`); CK `ck_record_documents_physical_electronic` (`NOT (is_physical_only=1 AND has_electronic_copy=1)`); IDX(`workspace_id`,`record_file_id`,`created_at`); IDX(`volume_id`,`folio_start`,`folio_end`).

**v2.2-2/v2.3-1 document movement rule:** Allowed: move document between volumes **within the same file and same workspace** via audited service transaction. Not allowed in initial design: move between files, move between workspaces, or any operation that changes workspace identity. Cross-file/cross-workspace lifecycle requires a separate approved workflow (e.g., new document record with provenance link), not an in-place move.

**Volume-move transaction (same file/workspace):**
```text
BEGIN
  SELECT record_documents FOR UPDATE
  SELECT source and target file_volumes FOR UPDATE (same record_file_id/workspace_id)
  Validate source == current document volume; target belongs to same file/workspace; target != source
  Revalidate/assign folio range in target volume (overlap lock/query as §7)
  Capture old/new volume IDs and old/new folio state/range
  UPDATE record_documents SET volume_id=target, folio fields/state as approved
  INSERT folio_assignment_events (
    event_type='volume_moved',
    event_volume_id=target_volume_id,
    old_volume_id=source_volume_id,
    new_volume_id=target_volume_id,
    old/new folio state/range, reason, actor
  )
  INSERT audit_log
COMMIT
```

Attachments remain valid because they FK to document/file/workspace, not volume. Historical folio events remain valid because `event_volume_id/old_volume_id/new_volume_id` FK to `file_volumes`, not current document volume.

#### 1.2.11 `folio_assignment_events` (immutable)

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `workspace_id` | INT | NN |  |  |
| `record_file_id` | INT | NN |  |  |
| `event_volume_id` | INT | NN |  | volume affected by this event; for `volume_moved`, destination volume |
| `old_volume_id` | INT | N | NULL | required for `volume_moved`; otherwise NULL |
| `new_volume_id` | INT | N | NULL | required for `volume_moved`; otherwise NULL |
| `record_document_id` | INT | NN |  |  |
| `event_type` | ENUM('assigned','corrected','voided','linked_scan','state_changed','volume_moved') | NN |  |  |
| `old_folio_state` | VARCHAR(30) | N | NULL |  |
| `new_folio_state` | VARCHAR(30) | N | NULL |  |
| `old_folio_start` | INT | N | NULL |  |
| `old_folio_end` | INT | N | NULL |  |
| `new_folio_start` | INT | N | NULL |  |
| `new_folio_end` | INT | N | NULL |  |
| `reason` | TEXT | N | NULL | required for correction/void/move by service |
| `actor_user_id` | INT | NN |  | FK `users.id` |
| `created_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |

**Constraints/indexes:** PK(`id`); FK `fk_folio_events_doc_file_workspace`(`record_document_id`,`record_file_id`,`workspace_id`) -> `record_documents(id,record_file_id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_documents_id_file_workspace`); FK `fk_folio_events_event_volume_file_workspace`(`event_volume_id`,`record_file_id`,`workspace_id`) -> `file_volumes(id,record_file_id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_volumes_id_file_workspace`); FK `fk_folio_events_old_volume_file_workspace`(`old_volume_id`,`record_file_id`,`workspace_id`) -> `file_volumes(id,record_file_id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_volumes_id_file_workspace`); FK `fk_folio_events_new_volume_file_workspace`(`new_volume_id`,`record_file_id`,`workspace_id`) -> `file_volumes(id,record_file_id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_volumes_id_file_workspace`); FK `fk_folio_events_actor`(`actor_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; CK `ck_folio_events_volume_move_shape` (`(event_type='volume_moved' AND old_volume_id IS NOT NULL AND new_volume_id IS NOT NULL AND event_volume_id = new_volume_id AND old_volume_id <> new_volume_id) OR (event_type <> 'volume_moved' AND old_volume_id IS NULL AND new_volume_id IS NULL)`); IDX(`record_document_id`,`created_at`); IDX(`event_volume_id`,`created_at`); IDX(`old_volume_id`,`created_at`); IDX(`new_volume_id`,`created_at`); append-only trigger blocks UPDATE/DELETE.

**v2.3-1 fix:** volume moves now have explicit source/destination volume IDs, both bound to the same file/workspace by composite FKs. For `volume_moved`, `event_volume_id` equals `new_volume_id` so existing event-volume queries remain useful. Old/new folio range and state columns record the pre/post move assignment in the same event. The service tx must record reason and complete old/new volume+range details.

#### 1.2.12 `record_document_attachments`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `workspace_id` | INT | NN |  |  |
| `record_file_id` | INT | NN |  |  |
| `record_document_id` | INT | NN |  |  |
| `version_no` | INT | NN |  | >=1 |
| `file_name` | VARCHAR(255) | NN |  |  |
| `storage_key` | VARCHAR(500) | NN |  | controlled storage identifier |
| `mime_type` | VARCHAR(120) | NN |  |  |
| `size_bytes` | BIGINT | NN |  | >=0 |
| `sha256` | CHAR(64) | NN |  |  |
| `uploaded_by_user_id` | INT | NN |  | FK `users.id` |
| `uploaded_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |

**Constraints/indexes:** PK(`id`); UK `uq_record_doc_attachments_doc_version`(`record_document_id`,`version_no`); FK `fk_record_doc_attachments_doc_file_workspace`(`record_document_id`,`record_file_id`,`workspace_id`) -> `record_documents(id,record_file_id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_documents_id_file_workspace`); FK `fk_record_doc_attachments_uploaded_by`(`uploaded_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; CK `ck_record_doc_attachments_version_no`(`version_no >= 1`); CK `ck_record_doc_attachments_size_bytes`(`size_bytes >= 0`); IDX(`workspace_id`,`uploaded_at`).

#### 1.2.13 `file_location_movements` (immutable)

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `workspace_id` | INT | NN |  |  |
| `record_file_id` | INT | NN |  |  |
| `from_location_id` | INT | N | NULL |  |
| `to_location_id` | INT | NN |  |  |
| `from_location_label` | VARCHAR(255) | N | NULL | snapshot |
| `to_location_label` | VARCHAR(255) | NN |  | snapshot |
| `moved_by_user_id` | INT | NN |  | FK `users.id` |
| `moved_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `reason` | VARCHAR(255) | NN |  |  |
| `notes` | TEXT | N | NULL |  |

**Constraints/indexes:** PK(`id`); FK `fk_file_location_movements_file_workspace`(`record_file_id`,`workspace_id`) -> `record_files(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_files_id_workspace`); FK `fk_file_location_movements_from_location_workspace`(`from_location_id`,`workspace_id`) -> `physical_locations(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_physical_locations_id_workspace`); FK `fk_file_location_movements_to_location_workspace`(`to_location_id`,`workspace_id`) -> `physical_locations(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_physical_locations_id_workspace`); FK `fk_file_location_movements_moved_by`(`moved_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; IDX(`record_file_id`,`moved_at`); append-only trigger.

#### 1.2.14 `file_issuances`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `workspace_id` | INT | NN |  |  |
| `record_file_id` | INT | NN |  |  |
| `borrower_type` | ENUM('internal_person','external_person','organization_unit') | NN |  |  |
| `borrower_name` | VARCHAR(200) | NN |  |  |
| `borrower_department` | VARCHAR(200) | N | NULL |  |
| `borrower_contact` | VARCHAR(200) | N | NULL |  |
| `requested_by_user_id` | INT | NN |  | FK `users.id`; creator/requester |
| `issued_by_user_id` | INT | N | NULL | FK `users.id`; required at handover |
| `issued_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) | request/record creation |
| `handed_over_at` | DATETIME(6) | N | NULL | physical handover |
| `expected_return_at` | DATETIME(6) | NN |  |  |
| `actual_return_at` | DATETIME(6) | N | NULL |  |
| `received_by_user_id` | INT | N | NULL | FK `users.id` |
| `cancelled_at` | DATETIME(6) | N | NULL |  |
| `cancelled_by_user_id` | INT | N | NULL | FK `users.id` |
| `cancellation_reason` | VARCHAR(255) | N | NULL |  |
| `lost_reported_at` | DATETIME(6) | N | NULL | required when lost_reported |
| `lost_reported_by_user_id` | INT | N | NULL | FK `users.id`; required when lost_reported |
| `recovered_at` | DATETIME(6) | N | NULL | required when recovered then returned |
| `recovered_by_user_id` | INT | N | NULL | FK `users.id`; required when recovered then returned |
| `current_custodian_name` | VARCHAR(200) | NN |  |  |
| `condition_out` | VARCHAR(255) | N | NULL | required at handover |
| `condition_in` | VARCHAR(255) | N | NULL | required at return |
| `status` | ENUM('pending_handover','issued','returned','cancelled','lost_reported') | NN | **'pending_handover'** |  |
| `remarks` | TEXT | N | NULL |  |
| `active_slot` | TINYINT | N | G-STORED | `CASE WHEN status IN ('pending_handover','issued','lost_reported') THEN 1 ELSE NULL END` |

**Constraints/indexes:** PK(`id`); FK `fk_file_issuances_file_workspace`(`record_file_id`,`workspace_id`) -> `record_files(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_files_id_workspace`); FK `fk_file_issuances_requested_by`(`requested_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_issuances_issued_by`(`issued_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_issuances_received_by`(`received_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_issuances_cancelled_by`(`cancelled_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_issuances_lost_reported_by`(`lost_reported_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_issuances_recovered_by`(`recovered_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; UK `uq_file_issuances_active`(`record_file_id`,`active_slot`); UK `uq_file_issuances_id_workspace_file`(`id`,`workspace_id`,`record_file_id`); CK `ck_file_issuances_expected_after_issue`(`expected_return_at >= issued_at`); CK `ck_file_issuances_handover_after_issue`(`handed_over_at IS NULL OR handed_over_at >= issued_at`); CK `ck_file_issuances_expected_after_handover`(`handed_over_at IS NULL OR expected_return_at >= handed_over_at`); CK `ck_file_issuances_status_dates`(
`(status='pending_handover' AND handed_over_at IS NULL AND issued_by_user_id IS NULL AND condition_out IS NULL AND actual_return_at IS NULL AND received_by_user_id IS NULL AND condition_in IS NULL AND cancelled_at IS NULL AND cancelled_by_user_id IS NULL AND cancellation_reason IS NULL AND lost_reported_at IS NULL AND lost_reported_by_user_id IS NULL AND recovered_at IS NULL AND recovered_by_user_id IS NULL)
OR (status='issued' AND handed_over_at IS NOT NULL AND issued_by_user_id IS NOT NULL AND condition_out IS NOT NULL AND actual_return_at IS NULL AND received_by_user_id IS NULL AND condition_in IS NULL AND cancelled_at IS NULL AND cancelled_by_user_id IS NULL AND cancellation_reason IS NULL AND lost_reported_at IS NULL AND lost_reported_by_user_id IS NULL AND recovered_at IS NULL AND recovered_by_user_id IS NULL)
OR (status='lost_reported' AND handed_over_at IS NOT NULL AND issued_by_user_id IS NOT NULL AND condition_out IS NOT NULL AND actual_return_at IS NULL AND received_by_user_id IS NULL AND condition_in IS NULL AND cancelled_at IS NULL AND cancelled_by_user_id IS NULL AND cancellation_reason IS NULL AND lost_reported_at IS NOT NULL AND lost_reported_by_user_id IS NOT NULL AND lost_reported_at >= handed_over_at AND recovered_at IS NULL AND recovered_by_user_id IS NULL)
OR (status='returned' AND handed_over_at IS NOT NULL AND issued_by_user_id IS NOT NULL AND condition_out IS NOT NULL AND actual_return_at IS NOT NULL AND received_by_user_id IS NOT NULL AND condition_in IS NOT NULL AND actual_return_at >= handed_over_at AND cancelled_at IS NULL AND cancelled_by_user_id IS NULL AND cancellation_reason IS NULL AND ((lost_reported_at IS NULL AND lost_reported_by_user_id IS NULL AND recovered_at IS NULL AND recovered_by_user_id IS NULL) OR (lost_reported_at IS NOT NULL AND lost_reported_by_user_id IS NOT NULL AND recovered_at IS NOT NULL AND recovered_by_user_id IS NOT NULL AND lost_reported_at >= handed_over_at AND recovered_at >= lost_reported_at AND actual_return_at >= recovered_at)))
OR (status='cancelled' AND handed_over_at IS NULL AND issued_by_user_id IS NULL AND condition_out IS NULL AND actual_return_at IS NULL AND received_by_user_id IS NULL AND condition_in IS NULL AND cancelled_at IS NOT NULL AND cancelled_by_user_id IS NOT NULL AND cancellation_reason IS NOT NULL AND lost_reported_at IS NULL AND lost_reported_by_user_id IS NULL AND recovered_at IS NULL AND recovered_by_user_id IS NULL)`
); IDX(`workspace_id`,`expected_return_at`,`actual_return_at`); IDX(`record_file_id`,`issued_at`).

**v2.5.3:** CK renamed/treated as `ck_file_issuances_status_dates` for consistency. Returned-without-loss-report branch explicitly requires all loss/recovery fields NULL (`lost_reported_at/by`, `recovered_at/by` all NULL). Lost-reported-then-returned branch requires complete recovery sequence fields and timestamps.

**v2.3-2/v2.4-4:** `issued_at` remains request/record creation time. DB enforces `expected_return_at >= issued_at`, `handed_over_at >= issued_at` when present, and `expected_return_at >= handed_over_at` when present. The handover tx must also reject handover when expected return predates handover.

**v2.3-3/v2.4-6:** `lost_reported` requires loss-report fields and prohibits return/cancellation/recovery-complete fields. Recovery is not a silent status flip: it must be recorded as an explicit event and, if physically returned, followed by return in the same transaction. The immutable event history must capture loss report, recovery confirmation, and return.

**v2.2-4/v2.4-3 cancel rule:** default `pending_handover` resolves insert/CHECK conflict. Initial insert creates a reservation/request with no physical handover. Handover tx sets `status='issued'`, `handed_over_at`, `issued_by_user_id`, `condition_out`. Cancellation only before handover from `pending_handover`; cancelled rows must not retain handover officer/condition-out details. After handover, use return or lost-reported workflow.

#### 1.2.15 `file_issuance_events` (immutable, v2.2-6, v2.3-3)

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `issuance_id` | BIGINT | NN |  | FK `file_issuances.id` |
| `workspace_id` | INT | NN |  |  |
| `record_file_id` | INT | NN |  |  |
| `event_type` | ENUM('created','handover','returned','cancelled','lost_reported','recovered','remark_updated','custody_changed') | NN |  |  |
| `from_status` | VARCHAR(30) | N | NULL |  |
| `to_status` | VARCHAR(30) | N | NULL |  |
| `actor_user_id` | INT | NN |  | FK `users.id` |
| `event_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `details` | JSON | N | NULL | structured non-secret details (who reported loss/recovery, timestamps, condition, custody) |
| `remarks` | TEXT | N | NULL |  |

**Constraints/indexes:** PK(`id`); FK `fk_file_issuance_events_issuance_workspace_file`(`issuance_id`,`workspace_id`,`record_file_id`) -> `file_issuances(id,workspace_id,record_file_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_issuances_id_workspace_file`); FK `fk_file_issuance_events_actor`(`actor_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; IDX(`issuance_id`,`event_at`); IDX(`record_file_id`,`event_at`); append-only trigger.

**History rule:** Every issuance create/handover/return/cancel/loss report/recovery/custody/remark change inserts an event in the same transaction. Audit log is supplementary; this table is the issuance lifecycle source of truth.

#### 1.2.16 `file_submissions`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `submission_ref` | VARCHAR(80) | NN |  | UK global |
| `source_workspace_id` | INT | NN |  | FK `filing_workspaces.id` |
| `target_workspace_id` | INT | NN |  | FK `filing_workspaces.id` |
| `source_department_id` | INT | NN |  | FK `departments.id` |
| `submitted_by_user_id` | INT | NN |  | FK `users.id` |
| `submitted_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `received_by_user_id` | INT | N | NULL | FK `users.id` RESTRICT; CR administrative receipt |
| `received_at` | DATETIME(6) | N | NULL | CR administrative receipt time |
| `submission_type` | ENUM('digital_copy','physical_original','hybrid') | NN |  |  |
| `intent` | ENUM('submit_copy_for_filing','submit_original_for_custody_and_filing','transfer_request') | NN |  | transfer deferred |
| `physical_receipt_status` | ENUM('not_applicable','awaiting_receipt','received','returned','not_received') | NN | 'not_applicable' | physical custody receipt, separate from admin receipt |
| `physical_received_at` | DATETIME(6) | N | NULL |  |
| `physical_received_by_user_id` | INT | N | NULL | FK `users.id` RESTRICT |
| `physical_returned_at` | DATETIME(6) | N | NULL |  |
| `physical_returned_by_user_id` | INT | N | NULL | FK `users.id` RESTRICT |
| `physical_custody_note` | TEXT | N | NULL |  |
| `status` | ENUM('submitted','received','under_review','accepted','rejected','returned_for_correction','cancelled','withdrawn_before_receipt') | NN | 'submitted' |  |
| `decision_by_user_id` | INT | N | NULL | FK `users.id` RESTRICT |
| `decision_at` | DATETIME(6) | N | NULL |  |
| `decision_remarks` | TEXT | N | NULL |  |
| `acknowledgement_note` | TEXT | N | NULL |  |
| `result_central_record_file_id` | INT | N | NULL |  |
| `result_central_record_document_id` | INT | N | NULL |  |
| `created_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `updated_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) ON UPDATE |  |

**Constraints/indexes:** PK(`id`); UK `uq_file_submissions_submission_ref`(`submission_ref`); UK `uq_file_submissions_id_source_workspace`(`id`,`source_workspace_id`); UK `uq_file_submissions_id_source_target_workspace`(`id`,`source_workspace_id`,`target_workspace_id`); FK `fk_file_submissions_source_workspace`(`source_workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_submissions_target_workspace`(`target_workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_submissions_source_department`(`source_department_id`) -> `departments(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_submissions_submitted_by`(`submitted_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_submissions_received_by`(`received_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_submissions_physical_received_by`(`physical_received_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_submissions_physical_returned_by`(`physical_returned_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_submissions_decision_by`(`decision_by_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_submissions_result_file_workspace`(`result_central_record_file_id`,`target_workspace_id`) -> `record_files(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_files_id_workspace`); FK `fk_file_submissions_result_doc_file_workspace`(`result_central_record_document_id`,`result_central_record_file_id`,`target_workspace_id`) -> `record_documents(id,record_file_id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_documents_id_file_workspace`); CK `ck_file_submissions_result_pair`(`(result_central_record_document_id IS NULL) OR (result_central_record_file_id IS NOT NULL)`); CK `ck_file_submissions_acceptance_result`(`(status='accepted' AND result_central_record_file_id IS NOT NULL) OR (status <> 'accepted' AND result_central_record_file_id IS NULL AND result_central_record_document_id IS NULL)`); CK `ck_file_submissions_receipt_consistency`(`(status IN ('submitted','withdrawn_before_receipt') AND received_by_user_id IS NULL AND received_at IS NULL) OR (status NOT IN ('submitted','withdrawn_before_receipt') AND received_by_user_id IS NOT NULL AND received_at IS NOT NULL AND received_at >= submitted_at)`); CK `ck_file_submissions_physical_receipt`(
`(physical_receipt_status='not_applicable' AND physical_received_at IS NULL AND physical_received_by_user_id IS NULL AND physical_returned_at IS NULL AND physical_returned_by_user_id IS NULL)
OR (physical_receipt_status='awaiting_receipt' AND physical_received_at IS NULL AND physical_received_by_user_id IS NULL AND physical_returned_at IS NULL AND physical_returned_by_user_id IS NULL)
OR (physical_receipt_status='received' AND physical_received_at IS NOT NULL AND physical_received_by_user_id IS NOT NULL AND physical_returned_at IS NULL AND physical_returned_by_user_id IS NULL)
OR (physical_receipt_status='returned' AND physical_received_at IS NOT NULL AND physical_received_by_user_id IS NOT NULL AND physical_returned_at IS NOT NULL AND physical_returned_by_user_id IS NOT NULL AND physical_returned_at >= physical_received_at)
OR (physical_receipt_status='not_received' AND physical_received_at IS NULL AND physical_received_by_user_id IS NULL AND physical_returned_at IS NULL AND physical_returned_by_user_id IS NULL)`
); CK `ck_file_submissions_type_intent_receipt`(
`(submission_type='digital_copy' AND intent='submit_copy_for_filing' AND physical_receipt_status='not_applicable')
OR (submission_type='physical_original' AND intent IN ('submit_original_for_custody_and_filing','transfer_request') AND physical_receipt_status IN ('awaiting_receipt','received','returned','not_received'))
OR (submission_type='hybrid' AND intent='submit_original_for_custody_and_filing' AND physical_receipt_status IN ('awaiting_receipt','received','returned','not_received'))
OR (submission_type='hybrid' AND intent='submit_copy_for_filing' AND physical_receipt_status='not_applicable')`
); CK `ck_file_submissions_decision_consistency`(
`(status IN ('submitted','received','under_review') AND decision_by_user_id IS NULL AND decision_at IS NULL AND decision_remarks IS NULL)
OR (status='accepted' AND decision_by_user_id IS NOT NULL AND decision_at IS NOT NULL)
OR (status IN ('rejected','returned_for_correction','cancelled','withdrawn_before_receipt') AND decision_by_user_id IS NOT NULL AND decision_at IS NOT NULL AND decision_remarks IS NOT NULL)`
); CK `ck_file_submissions_transfer_request_not_accepted`(`status <> 'accepted' OR intent <> 'transfer_request'`); CK `ck_file_submissions_cancel_physical_custody`(
`status <> 'cancelled' OR physical_receipt_status IN ('not_applicable','not_received','returned')`
); CK `ck_file_submissions_withdrawal_physical_custody`(
`status <> 'withdrawn_before_receipt' OR physical_receipt_status IN ('not_applicable','not_received')`
); CK `ck_file_submissions_correction_physical_custody`(
`status <> 'returned_for_correction' OR physical_receipt_status IN ('not_applicable','not_received','returned')`
); IDX(`source_workspace_id`,`status`,`submitted_at`); IDX(`target_workspace_id`,`status`,`submitted_at`).

**v2.3-5:** submission type and intent are distinct. `digital_copy` is copy-for-filing only with `not_applicable` physical receipt. `physical_original` requires custody/transfer intent and CR physical receipt lifecycle. `hybrid` may be either: copy-for-filing (physical original remains with department; CR physical receipt `not_applicable`) or original-custody/filing (CR physical receipt required before acceptance).

**v2.5-3/v2.5.3 (recommended, requires approval D14):** pre-receipt withdrawal is represented by dedicated terminal status `withdrawn_before_receipt`. It is allowed only before CR administrative receipt (`received_by_user_id/received_at` remain NULL), requires decision fields/reason, and is permitted only when `physical_receipt_status IN ('not_applicable','not_received')`. It is **not** permitted when physical receipt is `awaiting_receipt` because the original may still be in transit. If the department needs to withdraw while an original is awaiting receipt, the service must first execute an explicitly approved recall/return/custody-resolution process with immutable events and a resolved custody outcome before any terminal withdrawal; this process is not represented as direct `withdrawn_before_receipt` in the initial design. D14 remains pending approval.

**v2.5.3 awaiting-receipt return-for-correction / recall workflow (no new table):** Direct `returned_for_correction` is **prohibited** while `physical_receipt_status='awaiting_receipt'`. Before terminal correction return, the responsible actors must complete a recorded custody-resolution process:

| Step | Actor/authorization | Required action | Immutable event(s) | Custody/result |
|---|---|---|---|---|
| 1 | Records Officer (CR) initiates; Dept Filing Officer/User acknowledges as required by approved SOP | Record reason, in-transit reference/courier/manifest context in `physical_custody_note` (append-only note semantics by service; never erase prior fact) | `file_submission_events.event_type='correction_return_recall_requested'` with actor, timestamp, reason | `physical_receipt_status` remains `awaiting_receipt`; status remains `received/under_review` |
| 2 | Authorised receiving/dispatch custodian (CR or designated courier/department representative per approved SOP), with Records Officer confirmation | Record physical handoff back/not received outcome; set `physical_receipt_status` to `not_received` only when original confirmed not received by CR and returned/retained outside CR custody, **or** `returned` only if CR previously recorded receipt (not applicable to awaiting-receipt case). For awaiting-receipt pre-receipt recall, allowed resolved outcome is `not_received` (or another explicitly approved non-received terminal custody state added by future approved schema change; none added here). | `custody_recall_dispatched` / `custody_return_confirmed` / `physical_custody_resolved` events; each with actor_user_id, event_at, reason, from/to custody status | resolves to `physical_receipt_status='not_received'`; `physical_received_at/by` remain NULL |
| 3 | Records Officer (CR) | Only after custody resolved and recorded, perform `returned_for_correction` transition | `status_changed`/`returned_for_correction` event | terminal correction return allowed by CHECK; decision fields required |

All events are appended in `file_submission_events` (immutable, append-only trigger). Service tx must include: row lock, authorization, reason required, actor identity, timestamp, before/after status/custody, and audit log. No receipt-history rewrite; because `awaiting_receipt` has no `physical_received_at/by`, resolution to `not_received` does not fabricate receipt.

**v2.4-2/v2.5.4/v2.5.3:** cancellation, rejection, or return-for-correction cannot silently leave CR physical custody unresolved. If `physical_receipt_status='received'`, the submission must first transition to a recorded custody-resolved state (`returned`, or another explicitly approved custody-resolution process with immutable events, named actors, timestamps, reason, and resulting status) before terminal `cancelled`, `rejected`, or `returned_for_correction`. Physical receipt history is irreversible: once `physical_received_at/by` are recorded, the service must not clear them or rewrite receipt fact; `file_submission_events` receipt/return/custody-resolution events are immutable. Transitioning from `received` to `not_received` is prohibited by service rule.

**v2.5.3 transfer request:** `intent='transfer_request'` may be recorded/reviewed but **cannot be accepted** in initial implementation until a separately approved ownership-transfer workflow exists. `ck_file_submissions_transfer_request_not_accepted` and acceptance tx enforce this. A filing acceptance must never imply ownership transfer.

#### 1.2.17 `file_submission_items`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `submission_id` | BIGINT | NN |  |  |
| `source_workspace_id` | INT | NN |  |  |
| `item_type` | ENUM('source_file_ref','source_document_ref','uploaded_copy','physical_original_manifest') | NN |  |  |
| `source_record_file_id` | INT | N | NULL |  |
| `source_record_document_id` | INT | N | NULL |  |
| `uploaded_storage_key` | VARCHAR(500) | N | NULL |  |
| `uploaded_checksum_sha256` | CHAR(64) | N | NULL |  |
| `title` | VARCHAR(255) | NN |  |  |
| `description` | TEXT | N | NULL |  |
| `provenance_snapshot` | JSON | N | NULL |  |
| `created_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |

**Constraints/indexes:** PK(`id`); FK `fk_submission_items_submission_workspace`(`submission_id`,`source_workspace_id`) -> `file_submissions(id,source_workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_submissions_id_source_workspace`); FK `fk_submission_items_source_file_workspace`(`source_record_file_id`,`source_workspace_id`) -> `record_files(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_files_id_workspace`); FK `fk_submission_items_source_doc_file_workspace`(`source_record_document_id`,`source_record_file_id`,`source_workspace_id`) -> `record_documents(id,record_file_id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_record_documents_id_file_workspace`); CK `ck_submission_items_shape` (`(item_type='source_file_ref' AND source_record_file_id IS NOT NULL AND source_record_document_id IS NULL AND uploaded_storage_key IS NULL AND uploaded_checksum_sha256 IS NULL) OR (item_type='source_document_ref' AND source_record_file_id IS NOT NULL AND source_record_document_id IS NOT NULL AND uploaded_storage_key IS NULL AND uploaded_checksum_sha256 IS NULL) OR (item_type='uploaded_copy' AND uploaded_storage_key IS NOT NULL AND uploaded_checksum_sha256 IS NOT NULL AND (source_record_document_id IS NULL OR source_record_file_id IS NOT NULL)) OR (item_type='physical_original_manifest' AND uploaded_storage_key IS NULL AND uploaded_checksum_sha256 IS NULL AND (source_record_document_id IS NULL OR source_record_file_id IS NOT NULL))`); IDX(`submission_id`); IDX(`source_record_file_id`).

#### 1.2.18 `file_submission_events` (immutable)

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `submission_id` | BIGINT | NN |  |  |
| `source_workspace_id` | INT | NN |  |  |
| `target_workspace_id` | INT | NN |  |  |
| `event_type` | VARCHAR(50) | NN |  | status/receipt/ack events |
| `from_status` | VARCHAR(30) | N | NULL |  |
| `to_status` | VARCHAR(30) | N | NULL |  |
| `actor_user_id` | INT | NN |  | FK `users.id` |
| `remarks` | TEXT | N | NULL |  |
| `created_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |

**Constraints/indexes:** PK(`id`); FK `fk_submission_events_submission_workspaces`(`submission_id`,`source_workspace_id`,`target_workspace_id`) -> `file_submissions(id,source_workspace_id,target_workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_submissions_id_source_target_workspace`); FK `fk_submission_events_actor`(`actor_user_id`) -> `users(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; IDX(`submission_id`,`created_at`); IDX(`target_workspace_id`,`created_at`); append-only trigger.

#### 1.2.19 `file_reference_prefix_registry` (v2.3-4, v2.4-1, v2.4-7)

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | INT | NN | AI | PK |
| `prefix` | VARCHAR(30) | NN |  | globally unique owned prefix; immutable after first use |
| `workspace_id` | INT | NN |  | FK `filing_workspaces.id`; immutable after first use |
| `is_active` | TINYINT(1) | NN | 1 | deactivation stops new allocations only |
| `allocated_by_user_id` | INT | N | NULL | FK `users.id` SET NULL |
| `allocated_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) |  |
| `deactivated_at` | DATETIME(6) | N | NULL |  |
| `deactivated_by_user_id` | INT | N | NULL | FK `users.id` SET NULL |
| `notes` | VARCHAR(255) | N | NULL |  |

**Constraints/indexes:** PK(`id`); UK `uq_file_reference_prefix_registry_prefix`(`prefix`); UK `uq_file_reference_prefix_registry_id_workspace`(`id`,`workspace_id`); FK `fk_file_reference_prefix_registry_workspace`(`workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; FK `fk_file_reference_prefix_registry_allocated_by`(`allocated_by_user_id`) -> `users(id)` ON DELETE SET NULL ON UPDATE RESTRICT; FK `fk_file_reference_prefix_registry_deactivated_by`(`deactivated_by_user_id`) -> `users(id)` ON DELETE SET NULL ON UPDATE RESTRICT; IDX(`workspace_id`,`is_active`).

**Lifecycle rules (v2.4-7):** Prefix ownership is centrally managed and globally unique before file creation. A prefix may not be renamed or reassigned to another workspace after any `file_reference_sequences` row or `record_files.file_reference` has used it. Deactivation prevents new allocations but preserves historical ownership and lookup. Reactivation is allowed only for the same workspace/prefix row if governance approves; no reassignment. Existing sequences/references remain valid historical records.

#### 1.2.20 `file_reference_sequences`

| Column | Type | N | Default | Notes |
|---|---|---|---|---|
| `id` | BIGINT | NN | AI | PK |
| `workspace_id` | INT | NN |  | FK `filing_workspaces.id` |
| `prefix_registry_id` | INT | NN |  | registry source of truth for prefix |
| `year` | SMALLINT | NN |  |  |
| `next_value` | INT | NN | 1 | next to allocate |
| `padding` | SMALLINT | NN | 3 |  |
| `updated_at` | DATETIME(6) | NN | CURRENT_TIMESTAMP(6) ON UPDATE |  |

**Constraints/indexes:** PK(`id`); UK `uq_file_reference_sequences_scope`(`workspace_id`,`prefix_registry_id`,`year`); FK `fk_file_reference_sequences_registry_workspace`(`prefix_registry_id`,`workspace_id`) -> `file_reference_prefix_registry(id,workspace_id)` ON DELETE RESTRICT ON UPDATE RESTRICT (supported by `uq_file_reference_prefix_registry_id_workspace`); FK `fk_file_reference_sequences_workspace`(`workspace_id`) -> `filing_workspaces(id)` ON DELETE RESTRICT ON UPDATE RESTRICT; CK `ck_file_reference_sequences_year`(`year >= 2000 AND year <= 9999`); CK `ck_file_reference_sequences_next_value`(`next_value >= 1`); CK `ck_file_reference_sequences_padding`(`padding >= 1 AND padding <= 10`); IDX(`workspace_id`,`year`).

**v2.4-1/v2.2-7 safe first-time allocation (MySQL 8.0):**
```text
BEGIN
  -- validate prefix ownership before allocation
  SELECT id, prefix, workspace_id, is_active
    FROM file_reference_prefix_registry
   WHERE id=:registry_id
   FOR UPDATE;
  reject if missing/inactive/not owned by :ws or prefix mismatch

  -- ensure sequence row exists safely under concurrency
  INSERT INTO file_reference_sequences (workspace_id,prefix_registry_id,year,next_value,padding)
  VALUES (:ws,:registry_id,:year,1,:padding)
  ON DUPLICATE KEY UPDATE id = LAST_INSERT_ID(id);

  SELECT id,next_value,padding
    FROM file_reference_sequences
   WHERE workspace_id=:ws AND prefix_registry_id=:registry_id AND year=:year
   FOR UPDATE;

  candidate = format(registry.prefix, year, next_value, padding)
  INSERT record_files(... file_reference=candidate ...)
  UPDATE file_reference_sequences SET next_value = next_value + 1 WHERE id=:id
COMMIT
```

**Notes (v2.4-1):** duplicated `prefix` column removed. The registry is the only source of prefix text/ownership; sequence cannot drift by storing a different prefix. Global `record_files.file_reference` UK remains final guard. Because prefix text is no longer denormalized on the sequence, reporting that groups by prefix should join registry.

### 1.4 Table-by-table FK reconciliation summary (v2.5.3)

All FK-labelled columns below have explicit named FK declarations in §1.2/1.3. Default `ON UPDATE RESTRICT`; `ON DELETE` as stated. Types match referenced PK/UK columns.

| Table | FK name | Source cols (type) | Referenced table(cols) (type) | ON DELETE | Supporting UK/requirement |
|---|---|---|---|---|---|
| `filing_workspaces` | `fk_filing_workspaces_department` | `department_id` INT NULL | `departments(id)` INT | RESTRICT | source nullable; CK enforces type/department rule |
| `workspace_access_assignments` | `fk_workspace_access_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
|  | `fk_workspace_access_user` | `user_id` INT NN | `users(id)` INT | RESTRICT | PK |
|  | `fk_workspace_access_granted_by` | `granted_by_user_id` INT NULL | `users(id)` INT | SET NULL | audit-safe nullable actor |
|  | `fk_workspace_access_revoked_by` | `revoked_by_user_id` INT NULL | `users(id)` INT | SET NULL | audit-safe nullable actor |
| `workspace_access_assignment_events` | `fk_workspace_access_events_assignment` | `assignment_id` BIGINT NN | `workspace_access_assignments(id)` BIGINT | RESTRICT | PK |
|  | `fk_workspace_access_events_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
|  | `fk_workspace_access_events_user` | `user_id` INT NN | `users(id)` INT | RESTRICT | PK |
|  | `fk_workspace_access_events_actor` | `actor_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
| `exceptional_access_grants` | `fk_exceptional_access_requester` | `requester_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
|  | `fk_exceptional_access_authoriser` | `authorised_by_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
|  | `fk_exceptional_access_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
|  | `fk_exceptional_access_revoked_by` | `revoked_by_user_id` INT NULL | `users(id)` INT | SET NULL | audit-safe nullable actor |
| `file_types` | `fk_file_types_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
| `file_categories` | `fk_file_categories_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
|  | `fk_file_categories_parent_same_workspace` | `parent_id,workspace_id` INT NULL,INT NN | `file_categories(id,workspace_id)` INT,INT | RESTRICT | `uq_file_categories_id_workspace`; MATCH SIMPLE allows NULL parent_id |
| `physical_locations` | `fk_physical_locations_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
| `record_files` | `fk_record_files_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
|  | `fk_record_files_owning_department` | `owning_department_id` INT NULL | `departments(id)` INT | RESTRICT | metadata only; trigger/service validates |
|  | `fk_record_files_classification` | `classification_id` INT NN | `security_classifications(id)` INT | RESTRICT | PK |
|  | `fk_record_files_created_by` | `created_by_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
|  | `fk_record_files_type_workspace` | `file_type_id,workspace_id` INT NN,INT NN | `file_types(id,workspace_id)` INT,INT | RESTRICT | `uq_file_types_id_workspace` |
|  | `fk_record_files_category_workspace` | `category_id,workspace_id` INT NN,INT NN | `file_categories(id,workspace_id)` INT,INT | RESTRICT | `uq_file_categories_id_workspace` |
|  | `fk_record_files_location_workspace` | `physical_location_id,workspace_id` INT NULL,INT NN | `physical_locations(id,workspace_id)` INT,INT | RESTRICT | `uq_physical_locations_id_workspace`; nullable location allowed |
|  | `fk_record_files_current_volume` | `current_volume_id,id,workspace_id` INT NULL,INT NN,INT NN | `file_volumes(id,record_file_id,workspace_id)` INT,INT,INT | RESTRICT | `uq_file_volumes_id_file_workspace`; added after `file_volumes` exists |
| `file_volumes` | `fk_file_volumes_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
|  | `fk_file_volumes_file_workspace` | `record_file_id,workspace_id` INT NN,INT NN | `record_files(id,workspace_id)` INT,INT | RESTRICT | `uq_record_files_id_workspace` |
|  | `fk_file_volumes_created_by` | `created_by_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
| `record_documents` | `fk_record_documents_file_workspace` | `record_file_id,workspace_id` INT NN,INT NN | `record_files(id,workspace_id)` INT,INT | RESTRICT | `uq_record_files_id_workspace` |
|  | `fk_record_documents_volume_file_workspace` | `volume_id,record_file_id,workspace_id` INT NN,INT NN,INT NN | `file_volumes(id,record_file_id,workspace_id)` INT,INT,INT | RESTRICT | `uq_file_volumes_id_file_workspace` |
|  | `fk_record_documents_created_by` | `created_by_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
| `folio_assignment_events` | `fk_folio_events_doc_file_workspace` | `record_document_id,record_file_id,workspace_id` INT NN,INT NN,INT NN | `record_documents(id,record_file_id,workspace_id)` INT,INT,INT | RESTRICT | `uq_record_documents_id_file_workspace` |
|  | `fk_folio_events_event_volume_file_workspace` | `event_volume_id,record_file_id,workspace_id` INT NN,INT NN,INT NN | `file_volumes(id,record_file_id,workspace_id)` INT,INT,INT | RESTRICT | `uq_file_volumes_id_file_workspace` |
|  | `fk_folio_events_old_volume_file_workspace` | `old_volume_id,record_file_id,workspace_id` INT NULL,INT NN,INT NN | `file_volumes(id,record_file_id,workspace_id)` INT,INT,INT | RESTRICT | nullable by shape CHECK |
|  | `fk_folio_events_new_volume_file_workspace` | `new_volume_id,record_file_id,workspace_id` INT NULL,INT NN,INT NN | `file_volumes(id,record_file_id,workspace_id)` INT,INT,INT | RESTRICT | nullable by shape CHECK |
|  | `fk_folio_events_actor` | `actor_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
| `record_document_attachments` | `fk_record_doc_attachments_doc_file_workspace` | `record_document_id,record_file_id,workspace_id` INT NN,INT NN,INT NN | `record_documents(id,record_file_id,workspace_id)` INT,INT,INT | RESTRICT | `uq_record_documents_id_file_workspace` |
|  | `fk_record_doc_attachments_uploaded_by` | `uploaded_by_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
| `file_location_movements` | `fk_file_location_movements_file_workspace` | `record_file_id,workspace_id` INT NN,INT NN | `record_files(id,workspace_id)` INT,INT | RESTRICT | `uq_record_files_id_workspace` |
|  | `fk_file_location_movements_from_location_workspace` | `from_location_id,workspace_id` INT NULL,INT NN | `physical_locations(id,workspace_id)` INT,INT | RESTRICT | `uq_physical_locations_id_workspace`; nullable from |
|  | `fk_file_location_movements_to_location_workspace` | `to_location_id,workspace_id` INT NN,INT NN | `physical_locations(id,workspace_id)` INT,INT | RESTRICT | `uq_physical_locations_id_workspace` |
|  | `fk_file_location_movements_moved_by` | `moved_by_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
| `file_issuances` | `fk_file_issuances_file_workspace` | `record_file_id,workspace_id` INT NN,INT NN | `record_files(id,workspace_id)` INT,INT | RESTRICT | `uq_record_files_id_workspace` |
|  | `fk_file_issuances_requested_by` | `requested_by_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
|  | `fk_file_issuances_issued_by` | `issued_by_user_id` INT NULL | `users(id)` INT | RESTRICT | nullable by status CHECK |
|  | `fk_file_issuances_received_by` | `received_by_user_id` INT NULL | `users(id)` INT | RESTRICT | nullable by status CHECK |
|  | `fk_file_issuances_cancelled_by` | `cancelled_by_user_id` INT NULL | `users(id)` INT | RESTRICT | nullable by status CHECK |
|  | `fk_file_issuances_lost_reported_by` | `lost_reported_by_user_id` INT NULL | `users(id)` INT | RESTRICT | nullable by status CHECK |
|  | `fk_file_issuances_recovered_by` | `recovered_by_user_id` INT NULL | `users(id)` INT | RESTRICT | nullable by status CHECK |
| `file_issuance_events` | `fk_file_issuance_events_issuance_workspace_file` | `issuance_id,workspace_id,record_file_id` BIGINT NN,INT NN,INT NN | `file_issuances(id,workspace_id,record_file_id)` BIGINT,INT,INT | RESTRICT | `uq_file_issuances_id_workspace_file` |
|  | `fk_file_issuance_events_actor` | `actor_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
| `file_submissions` | `fk_file_submissions_source_workspace` | `source_workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
|  | `fk_file_submissions_target_workspace` | `target_workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
|  | `fk_file_submissions_source_department` | `source_department_id` INT NN | `departments(id)` INT | RESTRICT | PK |
|  | `fk_file_submissions_submitted_by` | `submitted_by_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
|  | `fk_file_submissions_received_by` | `received_by_user_id` INT NULL | `users(id)` INT | RESTRICT | history-preserving |
|  | `fk_file_submissions_physical_received_by` | `physical_received_by_user_id` INT NULL | `users(id)` INT | RESTRICT | history-preserving |
|  | `fk_file_submissions_physical_returned_by` | `physical_returned_by_user_id` INT NULL | `users(id)` INT | RESTRICT | history-preserving |
|  | `fk_file_submissions_decision_by` | `decision_by_user_id` INT NULL | `users(id)` INT | RESTRICT | history-preserving |
|  | `fk_file_submissions_result_file_workspace` | `result_central_record_file_id,target_workspace_id` INT NULL,INT NN | `record_files(id,workspace_id)` INT,INT | RESTRICT | `uq_record_files_id_workspace` |
|  | `fk_file_submissions_result_doc_file_workspace` | `result_central_record_document_id,result_central_record_file_id,target_workspace_id` INT NULL,INT NULL,INT NN | `record_documents(id,record_file_id,workspace_id)` INT,INT,INT | RESTRICT | `uq_record_documents_id_file_workspace` |
| `file_submission_items` | `fk_submission_items_submission_workspace` | `submission_id,source_workspace_id` BIGINT NN,INT NN | `file_submissions(id,source_workspace_id)` BIGINT,INT | RESTRICT | `uq_file_submissions_id_source_workspace` |
|  | `fk_submission_items_source_file_workspace` | `source_record_file_id,source_workspace_id` INT NULL,INT NN | `record_files(id,workspace_id)` INT,INT | RESTRICT | `uq_record_files_id_workspace` |
|  | `fk_submission_items_source_doc_file_workspace` | `source_record_document_id,source_record_file_id,source_workspace_id` INT NULL,INT NULL,INT NN | `record_documents(id,record_file_id,workspace_id)` INT,INT,INT | RESTRICT | `uq_record_documents_id_file_workspace` |
| `file_submission_events` | `fk_submission_events_submission_workspaces` | `submission_id,source_workspace_id,target_workspace_id` BIGINT NN,INT NN,INT NN | `file_submissions(id,source_workspace_id,target_workspace_id)` BIGINT,INT,INT | RESTRICT | `uq_file_submissions_id_source_target_workspace` |
|  | `fk_submission_events_actor` | `actor_user_id` INT NN | `users(id)` INT | RESTRICT | PK |
| `file_reference_prefix_registry` | `fk_file_reference_prefix_registry_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |
|  | `fk_file_reference_prefix_registry_allocated_by` | `allocated_by_user_id` INT NULL | `users(id)` INT | SET NULL | audit-safe |
|  | `fk_file_reference_prefix_registry_deactivated_by` | `deactivated_by_user_id` INT NULL | `users(id)` INT | SET NULL | audit-safe |
| `file_reference_sequences` | `fk_file_reference_sequences_registry_workspace` | `prefix_registry_id,workspace_id` INT NN,INT NN | `file_reference_prefix_registry(id,workspace_id)` INT,INT | RESTRICT | `uq_file_reference_prefix_registry_id_workspace` |
|  | `fk_file_reference_sequences_workspace` | `workspace_id` INT NN | `filing_workspaces(id)` INT | RESTRICT | PK |

---

## 2. Updated Mermaid ER diagram

```mermaid
erDiagram
    departments ||--o{ filing_workspaces : has
    filing_workspaces ||--o{ workspace_access_assignments : access
    workspace_access_assignments ||--o{ workspace_access_assignment_events : history
    users ||--o{ workspace_access_assignments : assigned
    users ||--o{ workspace_access_assignment_events : acted_on
    users ||--o{ exceptional_access_grants : requester
    users ||--o{ exceptional_access_grants : authoriser
    filing_workspaces ||--o{ exceptional_access_grants : scope

    filing_workspaces ||--o{ file_types : owns
    filing_workspaces ||--o{ file_categories : owns
    file_categories ||--o{ file_categories : parent
    filing_workspaces ||--o{ physical_locations : owns
    filing_workspaces ||--o{ record_files : owns
    file_types ||--o{ record_files : type
    file_categories ||--o{ record_files : category
    physical_locations ||--o{ record_files : location

    record_files ||--o{ file_volumes : volumes
    file_volumes ||--o{ record_files : current_volume
    record_files ||--o{ record_documents : contains
    file_volumes ||--o{ record_documents : current_volume
    record_documents ||--o{ folio_assignment_events : folio_history
    file_volumes ||--o{ folio_assignment_events : event_or_old_new_volume
    record_documents ||--o{ record_document_attachments : attachments
    record_files ||--o{ file_location_movements : movements
    physical_locations ||--o{ file_location_movements : from_to
    record_files ||--o{ file_issuances : issuances
    file_issuances ||--o{ file_issuance_events : issuance_history

    filing_workspaces ||--o{ file_submissions : source
    filing_workspaces ||--o{ file_submissions : target_cr
    file_submissions ||--o{ file_submission_items : items
    file_submissions ||--o{ file_submission_events : events
    record_files ||--o{ file_submission_items : source_file
    record_documents ||--o{ file_submission_items : source_doc
    record_files ||--o{ file_submissions : result_file
    record_documents ||--o{ file_submissions : result_doc
    filing_workspaces ||--o{ file_reference_prefix_registry : owns_prefix
    file_reference_prefix_registry ||--o{ file_reference_sequences : allocates
    filing_workspaces ||--o{ file_reference_sequences : sequences

    record_files {
        int id PK
        int workspace_id FK
        string file_reference UK
        int owning_department_id FK
        int current_volume_id FK
    }
    record_documents {
        int id PK
        int record_file_id FK
        int volume_id FK
        int workspace_id FK
        enum folio_state
        bool has_electronic_copy
    }
    folio_assignment_events {
        bigint id PK
        int record_document_id FK
        int record_file_id FK
        int event_volume_id FK
        int old_volume_id FK
        int new_volume_id FK
        int workspace_id FK
        enum event_type
    }
    file_issuances {
        bigint id PK
        int record_file_id FK
        int workspace_id FK
        enum status
        datetime handed_over_at
        datetime actual_return_at
        datetime lost_reported_at
        datetime recovered_at
    }
    file_issuance_events {
        bigint id PK
        bigint issuance_id FK
        int workspace_id FK
        int record_file_id FK
        enum event_type
    }
    file_submissions {
        bigint id PK
        int source_workspace_id FK
        int target_workspace_id FK
        enum status
        enum physical_receipt_status
        datetime received_at
        int result_central_record_file_id FK
    }
    file_reference_prefix_registry {
        int id PK
        string prefix UK
        int workspace_id FK
    }
    file_reference_sequences {
        bigint id PK
        int workspace_id FK
        int prefix_registry_id FK
        int year
        int next_value
    }
```

## 3. Updated workspace-boundary and submission-flow diagrams

### 3.1 Workspace boundary

```mermaid
flowchart TB
    subgraph CR[Central Records Workspace]
        RO[Records Officer - sole operational manager]
        CRF[CR files/volumes/docs/folios/issuances]
    end
    subgraph DA[Departmental Workspace A]
        DAU[Dept A Filing Officer/User only]
        DAF[Dept A files/volumes/docs/folios/issuances]
    end
    subgraph DB[Departmental Workspace B]
        DBU[Dept B Filing Officer/User only]
        DBF[Dept B files/volumes/docs/folios/issuances]
    end
    subgraph SUB[Controlled Submission Workflow]
        S[file_submissions/items/events]
    end
    subgraph EA[Exceptional Technical Access]
        SA[System Administrator - technical only]
        E[Explicitly authorised, justified, time-bound, audited]
    end

    DAU -->|create submission| S
    RO -->|review/receipt/accept/reject/create-link CR record| S
    S -->|accepted: explicit CR create/link| CRF
    S -->|status/acknowledgement only| DAU

    RO x--x DAF
    RO x--x DBF
    DAU x--x CRF
    DAU x--x DBF
    DBU x--x CRF
    DBU x--x DAF
    SA -. exceptional audited access only .-> CRF
    SA -. exceptional audited access only .-> DAF
```

### 3.2 Submission flow

```mermaid
sequenceDiagram
    autonumber
    participant Dept as Dept Filing User/Officer
    participant SW as Dept Workspace Service
    participant Sub as file_submissions/items/events
    participant RO as Records Officer (CR)
    participant CR as Central Records Workspace

    Dept->>SW: Create submission (digital_copy/physical_original/hybrid)
    SW->>Sub: Validate source workspace, item shape, intent, receipt status
    Sub-->>Dept: submission_ref, status=submitted

    RO->>Sub: Receive/review (CR queue only)
    opt Physical original/hybrid
        RO->>Sub: Record physical received/returned/not_received events
    end
    alt Accepted
        RO->>Sub: Validate acceptance prerequisites
        RO->>CR: Explicitly create/link CR file (+doc) in same tx
        CR-->>Sub: result_central_record_file_id (+optional doc id)
        Sub-->>Dept: status/acknowledgement only
    else Rejected/Returned for correction/Cancelled
        Sub-->>Dept: status/decision/acknowledgement only
    end
```

## 4. Rule enforcement matrix

| Rule | DB constraint | Trigger | Application/service | Classification |
|---|---|---|---|---|
| One CR workspace max; one departmental workspace per department | `workspace_key` UK + type/department CHECK | Optional | Seed/validation ensures exactly one active CR before Filing operational | DB + service/ops |
| Workspace assignment active/inactive/revoked | `uq_workspace_access_user_workspace_capability` + `uq_workspace_access_active_slot` + state CHECK | Optional | Mutable current row + immutable assignment events; revoke/reactivate/role-change tx | DB + service/trigger |
| File type/category in same workspace as file | Composite FKs | Optional | Validation | DB |
| Category parent same workspace; NULL-parent uniqueness | Self composite FK + `parent_key` UK | Optional | Validation | DB |
| Volume belongs to file/workspace | Composite FK | Optional | Validation | DB |
| Current volume belongs to same file/workspace | Composite FK `record_files(current_volume_id,id,workspace_id)->file_volumes(...)` | Optional | Create-file tx sets volume 1 then current | DB + service tx |
| Physical location ownership | Composite FKs on files/movements; `to_location_id` NN | Optional | Validation | DB |
| Atomic physical location movement | - | Optional | Lock file, validate, update file location, insert movement, audit, commit | Service tx |
| Document current volume belongs to same file/workspace | Composite FK `record_documents(volume_id,record_file_id,workspace_id)->file_volumes(...)` | Optional | Validation | DB |
| Folio event preserves historical volume identity and doc identity | FKs to doc/file/workspace and event/old/new volumes/file/workspace; shape CHECK | Append-only trigger | Event service | DB + trigger + service |
| Attachment tied to exact document/file/workspace | Composite FK to `record_documents(id,record_file_id,workspace_id)` | Optional | Upload service | DB + service |
| Document move allowed only within same file/workspace | Current volume FK + event volume FKs | Optional | Audited move tx; cross-file/workspace moves rejected | DB + service tx |
| Document foliation default/shape | Default `awaiting_foliation`; `ck_record_documents_folio_state` | Optional | Folio allocation service | DB + service |
| No folio overlap/duplicate active range | Range-shape CHECK only | Optional defense | **Primary:** lock volume row(s) `FOR UPDATE`, overlap query, same tx for all write paths | Service tx |
| Physical-only/electronic-copy contradiction | `ck_record_documents_physical_electronic` | Optional reconciliation | Attachment tx maintains `has_electronic_copy` | DB + service |
| Submission item belongs to parent submission source workspace | Composite FK to `file_submissions(id,source_workspace_id)` | Optional | Creation service | DB |
| Submission source refs belong to source workspace and doc belongs to file | Composite FKs to files/docs | Optional | Validation | DB |
| Submission source workspace is departmental and matches source department | - | Trigger/service validation before insert/update; service tx at create and process | Validate `filing_workspaces.workspace_type='departmental'` and `department_id=source_department_id` on submission create and during processing/review/acceptance; revalidate target is active Central Records | Service/trigger |
| Submission target workspace is active Central Records | - | Trigger/service validation before insert/update/review | Validate `filing_workspaces.workspace_type='central_records'` and `is_active=1` on create/process/review | Service/trigger |
| Submission result file in target CR workspace | Composite FK result file/workspace | Trigger validates target is CR | Acceptance tx | DB + trigger/service |
| Submission result doc belongs to result file and target CR workspace | Composite FK result doc/file/workspace + pair CHECK | Trigger validates target is CR | Acceptance tx | DB + trigger/service |
| Accepted submission requires result file; no pre-acceptance result refs | `ck_file_submissions_acceptance_result` | Optional | Acceptance tx only | DB + service tx |
| Submission administrative receipt lifecycle | `ck_file_submissions_receipt_consistency` | Optional | Status transition tx sets received_by/at; no fabricated receipt; pre-receipt withdrawal is terminal status | DB + service |
| Physical receipt status/timestamp consistency | `ck_file_submissions_physical_receipt` | Optional | Submission event service | DB + service |
| Physical receipt history irreversible | - | Optional | Once received, cannot clear receipt fact or convert to `not_received`; only recorded return/resolution | Service tx + immutable events |
| Submission type/intent/physical receipt combination | `ck_file_submissions_type_intent_receipt` | Optional | Creation/acceptance validation | DB + service |
| Submission decision consistency by status | `ck_file_submissions_decision_consistency` | Optional | Status transition service | DB + service |
| Submission withdrawal/cancellation/return-for-correction/rejection physical-custody safety | `ck_file_submissions_withdrawal_physical_custody` + `ck_file_submissions_cancel_physical_custody` + `ck_file_submissions_correction_physical_custody` | Optional | Withdrawal/return-for-correction: no direct terminal transition while `awaiting_receipt`; awaiting-receipt requires §6.4 recall/custody-resolution before terminal state. `received` requires return/resolution before terminal cancel/reject/return-for-correction. Rejection custody rule is service-enforced. | DB CK + service tx |
| Transfer request acceptance prohibited (initial) | `ck_file_submissions_transfer_request_not_accepted` | Optional | Acceptance tx rejects `intent='transfer_request'`; filing acceptance never implies ownership transfer | DB CK + service tx |
| Physical-original/hybrid custody acceptance requires received custody | - | Optional | Acceptance tx checks type/intent and `physical_receipt_status='received'` where required | Service tx |
| Submission status transitions | - | Optional | Transition matrix enforced in service tx; events appended | Service tx |
| Submission event tied to actual submission workspaces | Composite FK to `file_submissions(id,source_workspace_id,target_workspace_id)` | Append-only trigger | Event service | DB + trigger |
| Submission item shape validity | `ck_submission_items_shape` | Optional | Validation | DB |
| One active issuance per file | `active_slot` generated UK | Optional | Issue/handover/return/cancel tx | DB + service |
| Issuance default/status/date/handover/cancel/loss/recovery consistency | Default `pending_handover` + issuance CHECKs | Optional | Workflow tx; cancelled rows cannot retain handover officer/condition-out | DB + service |
| Handover not before request; expected return not before handover | `ck_file_issuances_handover_after_issue` + `ck_file_issuances_expected_after_handover` | Optional | Handover tx enforces same rules | DB + service |
| Issuance recovery sequencing | - | Optional | Lock issuance, confirm lost_reported, record recovery actor/time, insert recovered event, record return, insert returned event, update status, commit | Service tx + immutable events |
| Issuance history preservation | `file_issuance_events` table + append-only trigger | Append-only trigger | Event service inserts on all transitions including recovery | DB + trigger + service |
| Department ownership consistency with workspace | No cross-table CHECK possible | MySQL 8.0 trigger with `<=>` null-safe comparison | Primary validation; CR/dept rules | Service + trigger defense |
| Reference prefix ownership/global collision prevention | `file_reference_prefix_registry.prefix` UK; sequence FK to registry `(id,workspace_id)`; no duplicated prefix in sequence | No | Validate active owned prefix before allocation; prefix immutable/no reassignment after use | DB + service tx/policy |
| Reference uniqueness/concurrency | `file_reference` UK; sequence scope UK | No | Safe insert/upsert + `SELECT ... FOR UPDATE`, allocate/insert/increment from registry prefix | DB + service tx |
| No cross-workspace access | Ownership/composite FKs | Optional | **Primary** RBAC + workspace capability + scoped queries + IDOR-safe fetch + no cross-workspace search | Service primary, DB defense |
| Exceptional access constraints | `workspace_id` NN, no self-authorise, window, justification, action ENUM | Optional | Authoriser policy, resource-in-workspace validation, no routine ops; SA exception remains narrow/non-routine | DB + service |
| Workspace assignment history preservation | `workspace_access_assignment_events` append-only; mutable current row UKs | BEFORE UPDATE/DELETE trigger on assignment events | Revoke/reactivate/role-change/regrant recorded in same tx; no silent overwrite of history | DB + trigger + service tx |
| File/volume lifecycle timestamps | `ck_record_files_status_dates`, `ck_file_volumes_status_dates` | Optional | Status transitions set `closed_at`/open rules in same audited tx | DB CK + service tx |
| Immutability | - | BEFORE UPDATE/DELETE triggers on event/audit tables | Service never updates/deletes; restricted DB privileges | Trigger + ops |

## 5. Final permission matrix

| Capability | Records Officer (Central Records) | Dept Filing Officer (own dept) | Dept Filing User (own dept) | System Administrator | Employee |
|---|---|---|---|---|---|
| RMS account | Yes | Yes | Yes | Yes | **No** |
| Central Records workspace | **Yes, sole operational manager** | No | No | No routine access | No |
| Own departmental workspace | No | Yes | Yes (limited) | No routine access | No |
| Other departmental workspaces | No | No | No | No routine access | No |
| Cross-workspace browse/search | No | No | No | No | No |
| Create/manage CR structure/files | Yes | No | No | No | No |
| Create/manage own dept structure/files | No | Yes | No | No | No |
| File into authorised existing own dept files | No | Yes | Yes | No | No |
| Create submission to CR | No | Yes | Yes, if explicitly granted | No | No |
| View own dept submission status/acknowledgement | No | Yes | Yes, if explicitly granted | Audit visibility only as authorised | No |
| Review/accept/reject CR submissions | Yes | No | No | No | No |
| Create/link CR record after acceptance | Yes | No | No | No | No |
| Access resulting CR file from submission | N/A | No | No | No routine access | No |
| Issue/receive physical files in authorised workspace | Yes (CR) | Yes (own dept) | If explicitly granted | No | No |
| Routine filing/retrieval/issuance/submission review | Yes (CR only) | Yes (own dept only) | Limited own dept only | **No** | No |
| Exceptional technical access | Only if separately authorised by policy | Only if separately authorised | Only if separately authorised | Only if explicitly authorised, justified, time-bound, audited; **never self-authorised**; **never routine ops**; narrowly controlled exception, not routine records access | No |

## 6. Corrected submission, acceptance, and transition rules

### 6.1 Case distinction

| Case | submission_type | intent | physical_receipt_status | Ownership | Acceptance prerequisite/outcome |
|---|---|---|---|---|---|
| Digital copy for CR filing | `digital_copy` | `submit_copy_for_filing` | `not_applicable` | Source remains departmental-owned | No physical receipt required; RO creates/links CR file (+ optional doc) in acceptance tx |
| Original physical for CR filing/custody | `physical_original` | `submit_original_for_custody_and_filing` | `awaiting_receipt`/`received`/`returned`/`not_received` | **No automatic ownership transfer** | **Must be `received` before acceptance**; acceptance records CR filing/custody metadata only, no ownership transfer |
| Hybrid for copy filing (no CR custody) | `hybrid` | `submit_copy_for_filing` | `not_applicable` | Source remains departmental-owned; physical original remains with department | No CR physical receipt required; submission records explicitly that physical original is not in CR custody |
| Hybrid for CR custody/filing | `hybrid` | `submit_original_for_custody_and_filing` | `awaiting_receipt`/`received`/`returned`/`not_received` | **No automatic ownership transfer** | **Must be `received` before acceptance**; acceptance records CR filing/custody metadata only, no ownership transfer |
| Formal ownership transfer request | `physical_original` (or policy-approved type) | `transfer_request` | as applicable | **No transfer in initial implementation** | **Not acceptable in initial implementation.** May be recorded/reviewed/returned/rejected/cancelled only under approved rules; cannot become `accepted` until a separately approved ownership-transfer workflow exists. Filing acceptance must never imply ownership transfer. |

### 6.4 Awaiting-receipt recall / custody-resolution workflow (v2.5.3)

This workflow applies before terminal `withdrawn_before_receipt` or terminal `returned_for_correction` when `physical_receipt_status='awaiting_receipt'` (original may be in transit).

| Aspect | Rule |
|---|---|
| Direct terminal transition | **Prohibited.** `ck_file_submissions_withdrawal_physical_custody` and `ck_file_submissions_correction_physical_custody` disallow `awaiting_receipt`. |
| Authorisation | Records Officer (CR) initiates/records CR-side actions; source Dept Filing Officer/User or authorised dispatch/custodian confirms non-receipt/recall outcome as per approved SOP; all actions audited. |
| Required service tx | `SELECT file_submissions FOR UPDATE`; validate current status/custody; require reason; record actor and `event_at`; append immutable `file_submission_events`; append `audit_log`; update custody fields only through allowed resolution path. |
| Immutable events (minimum) | `correction_return_recall_requested` or `withdrawal_recall_requested`; `physical_custody_resolution_recorded` (or equivalent specific event type); final terminal status event. Each event includes `actor_user_id`, `created_at`, `remarks`/reason, and from/to status where applicable. |
| Allowed custody resolution for awaiting-receipt pre-receipt case | `awaiting_receipt -> not_received` after confirmed non-receipt/recall outside CR custody. `awaiting_receipt -> received` is a normal receipt path (not a correction/withdrawal recall resolution). `awaiting_receipt -> returned` is invalid because no CR receipt exists. |
| Timestamps/fields | `physical_received_at/by` remain NULL for `not_received` resolution. `physical_custody_note` records resolution context; prior facts not erased. |
| Terminal transition after resolution | Only after `not_received` (or approved resolved state) may service perform `withdrawn_before_receipt` or `returned_for_correction`, with decision fields and immutable status event. |
| No schema change | Uses existing `file_submission_events`, `physical_receipt_status`, `physical_custody_note`, audit log; no new table added. |

### 6.2 Submission status-transition matrix (v2.5.3)

| From | To | Allowed actor | Required conditions | Decision fields | Administrative receipt fields |
|---|---|---|---|---|---|
| - | `submitted` | Dept Filing Officer/User in source workspace | Valid source workspace, items, type/intent/receipt combination; source workspace departmental and matches `source_department_id`; target workspace is active CR | none | `received_by_user_id/received_at` NULL |
| `submitted` | `received` | Records Officer (CR) | Target is active CR; submission in queue; set admin receipt fields in same tx | none | set both required; `received_at >= submitted_at` |
| `submitted` | `withdrawn_before_receipt` | Dept Filing Officer/User or authorised policy actor | No CR admin receipt; no physical original in CR custody and not in transit to CR (`physical_receipt_status IN ('not_applicable','not_received')` only); reason recorded | decision_by/at/remarks required | remains NULL |
| `submitted` (`awaiting_receipt`) | `withdrawn_before_receipt` | Not allowed directly | Original may be in transit. First execute separately approved recall/return/custody-resolution process with immutable events; only after custody is resolved to `not_received`/approved resolved state may terminal withdrawal occur by policy | n/a | remains NULL until resolved process permits |
| `submitted`/`received` | `under_review` | Records Officer (CR) | In CR queue; if from submitted, set admin receipt fields first/in same tx | none | required |
| `received`/`under_review` | `accepted` | Records Officer (CR) | **Intent != `transfer_request` (initial implementation).** Type/intent/physical-receipt prerequisites satisfied; physical custody not unresolved; result file created/linked in same tx | decision_by/at required; remarks optional; acknowledgement optional | required |
| any eligible pre-terminal | `accepted` where `intent='transfer_request'` | Not allowed (initial implementation) | Deferred until separately approved ownership-transfer workflow exists. Filing acceptance must never imply ownership transfer. | n/a | n/a |
| `received`/`under_review` | `rejected` | Records Officer (CR) | Reason recorded; if physical original received, custody must be resolved/returned before terminal rejection by approved process | decision_by/at/remarks required | required |
| `received`/`under_review` | `returned_for_correction` | Records Officer (CR) | Reason recorded; **direct transition prohibited when `physical_receipt_status='awaiting_receipt'`**. If CR has received physical original (`physical_receipt_status='received'`), record return or explicitly approved custody-resolution process with immutable events before transition; no receipt-history rewrite. If `awaiting_receipt`, complete recall/custody-resolution workflow first (see §1.2.16 note / §6.4) until custody resolved to `not_received`, then transition. | decision_by/at/remarks required | required |
| `received`/`under_review` (`awaiting_receipt`) | `returned_for_correction` | Not allowed directly | In-transit original; execute recall/custody-resolution process first; terminal correction return only after custody resolved. | n/a | required |
| `received`/`under_review`/`returned_for_correction` | `cancelled` | Authorised actor by policy | Reason recorded; no CR result refs; admin receipt already present; physical custody must not be unresolved (`received` not allowed) | decision_by/at/remarks required | required |
| `returned_for_correction` | `submitted` | Not allowed by default; create new submission/ref | Preserves immutable history (recommended D3) | n/a | n/a |
| `accepted` | any | Not allowed | Immutable acceptance outcome except separately approved exceptional correction workflow | n/a | n/a |
| `withdrawn_before_receipt` | any | Not allowed | Terminal pre-receipt closure | n/a | n/a |

**v2.5.3 rules:**
- `withdrawn_before_receipt` is a dedicated terminal status (recommended, pending approval D14, not approved). It prevents withdrawn submissions from appearing as active CR queue items and does not fabricate receipt.
- Direct `withdrawn_before_receipt` is allowed only when physical receipt is `not_applicable` or `not_received`. `awaiting_receipt` means the original may be in transit; terminal withdrawal is not allowed until a separately approved recall/return/custody-resolution process records explicit immutable events and resolves custody.
- Direct `returned_for_correction` is prohibited while `physical_receipt_status='awaiting_receipt'`. Use the §6.4 recall/custody-resolution workflow first; only resolved custody may precede terminal correction return.
- `cancelled` is post-receipt only under this design.
- `returned_for_correction`, `rejected`, and `cancelled` must not leave CR physical custody unresolved. If `physical_receipt_status='received'`, record return or explicitly approved custody-resolution process first (immutable event, actor, timestamp, reason, resulting status) before terminal transition.
- `transfer_request` is recordable/reviewable but **not acceptable** in initial implementation; acceptance tx and `ck_file_submissions_transfer_request_not_accepted` reject it.
- Target workspace must be an active Central Records workspace at create/process/review time.
- Physical receipt history is irreversible. Once `physical_received_at/by` are recorded, service must never clear them or convert `received` to `not_received`. Allowed custody progression after received: `returned` (or separately approved explicit custody-resolution process with immutable events).
- All transitions are service-transaction enforced and append `file_submission_events` + audit log.

### 6.3 Atomic acceptance transaction

```text
BEGIN
  SELECT file_submissions FOR UPDATE
  Authorize: Records Officer + CR submission review capability
  Validate transition allowed by matrix
  Validate source workspace is departmental and source_department_id matches source workspace.department_id
  Validate target workspace is active Central Records
  Validate no existing result refs and status not accepted
  Validate administrative receipt: status != submitted/withdrawn_before_receipt implies received_by_user_id/received_at present
  Reject if intent='transfer_request' (initial implementation: ownership-transfer workflow not approved; filing acceptance must never imply ownership transfer)
  Validate type/intent/physical-receipt prerequisites (v2.3-5/v2.5.3):
    - digital_copy + submit_copy_for_filing => physical_receipt_status='not_applicable'
    - physical_original + submit_original_for_custody_and_filing => physical_receipt_status='received'
    - hybrid + submit_copy_for_filing => physical_receipt_status='not_applicable' (no CR physical custody)
    - hybrid + submit_original_for_custody_and_filing => physical_receipt_status='received'
    - transfer_request => NOT ACCEPTABLE in initial implementation (rejected above; no ownership transfer)
  Validate submission items/shapes/source workspace (DB FKs)
  Validate physical receipt history is not rewritten; received originals cannot be converted to not_received

  IF create new CR record:
    create record_files in Central Records workspace
    create file_volume 1
    set record_files.current_volume_id in same tx
    create record_documents/attachments as needed (folio default awaiting_foliation unless explicitly assigned via folio tx)
  IF link existing CR record:
    SELECT target record_file FOR UPDATE
    validate target workspace == target_workspace_id
    if result document: validate doc belongs to target file/workspace

  UPDATE file_submissions
    SET status='accepted', decision_by_user_id, decision_at, decision_remarks/acknowledgement,
        result_central_record_file_id=CR file id (required),
        result_central_record_document_id=CR doc id or NULL
  INSERT file_submission_events (accepted, linked_central_record, acknowledgement_sent)
  INSERT audit_log
COMMIT
```

## 7. Folio allocation and concurrency strategy

- Default `awaiting_foliation` with NULL range.
- All folio write paths use same lock: assign, scanned-after-foliation, correction, void, volume move.
- Tx: lock affected `file_volumes` row(s) `FOR UPDATE`; validate ownership; validate range/capacity; overlap query against active ranges excluding current doc; update document; insert immutable `folio_assignment_events`; commit.
- For `volume_moved`, lock both source and destination volume rows in deterministic order, validate same file/workspace, recheck destination overlap, record `event_type='volume_moved'`, `event_volume_id=new_volume_id`, `old_volume_id`, `new_volume_id`, and old/new folio state/range.
- Overlap query: `WHERE volume_id=:v AND folio_state IN ('assigned','scanned_after_foliation') AND :start <= folio_end AND :end >= folio_start AND (:exclude IS NULL OR id<>:exclude) LIMIT 1 FOR UPDATE`.

## 8. Issuance and physical-location transaction rules

### 8.1 Issuance lifecycle

| Status | Meaning | Allowed next | Required fields/events |
|---|---|---|---|
| `pending_handover` | Reserved/requested, not physically handed over | `issued`, `cancelled` | create event; handover sets `handed_over_at`, `issued_by_user_id`, `condition_out`; cancel sets `cancelled_at/by/reason` and clears handover details |
| `issued` | Physically handed over | `returned`, `lost_reported` | handover event; return/loss-report events required |
| `lost_reported` | Handed over but confirmed missing/lost | `returned` only after recovery confirmation | `lost_reported_at/by_user_id` required; `lost_reported` event required; no actual return/cancel/recovery-complete fields |
| `returned` | Returned and received | terminal | `actual_return_at`, `received_by_user_id`, `condition_in` required; if previously lost, `recovered_at/by_user_id` required and `recovered` event before/with return event in same tx |
| `cancelled` | Cancelled before handover | terminal | `cancelled_at/by/reason` required; `issued_by_user_id/condition_out/handover/return/loss/recovery` NULL |

**Recovery transaction (v2.4-6):**
```text
BEGIN
  SELECT file_issuances FOR UPDATE
  Confirm status == 'lost_reported' and workspace/file scope authorized
  Validate recovery actor and recovery timestamp >= lost_reported_at
  Set recovered_at/by_user_id; insert file_issuance_events(event_type='recovered', from_status='lost_reported', to_status='lost_reported' or implementation-specific detail)
  Validate physical return details; set actual_return_at, received_by_user_id, condition_in
  Update status to 'returned'
  Insert file_issuance_events(event_type='returned', from_status='lost_reported', to_status='returned')
  Insert audit_log
COMMIT
```

All issuance transitions insert `file_issuance_events` and audit rows in the same tx. Event history and issuance state must never disagree.

### 8.2 Atomic physical location movement (v2.2-9)

```text
BEGIN
  SELECT record_files FOR UPDATE WHERE id=:file AND workspace_id=:authorized_workspace
  Validate location_id belongs to same workspace
  Capture from_location_id/label
  UPDATE record_files SET physical_location_id=:to_location_id, row_version=row_version+1
  INSERT file_location_movements (...)
  INSERT audit_log
COMMIT
```

## 9. Data migration and preservation considerations

- **No destructive changes in initial Filing migration.** No table/column drops/renames.
- **Preserve untouched:** Tracking tables/data/refs/behavior; audit/session/login data; legacy import evidence; `records_db`.
- **Additive evolution:** existing filing-related tables may gain nullable columns/backfill/tightening after validation.
- **Circular FK:** create `record_files` without current-volume FK, create `file_volumes`, then `ALTER TABLE record_files ADD CONSTRAINT fk_record_files_current_volume ...`.
- **Create-file tx:** insert file (`current_volume_id NULL`) -> insert volume 1 -> update file current volume in same tx.
- **Explicit FK reconciliation before DDL:** every column marked FK in the schema must have an explicit named FK declaration in the migration/DDL draft, including user, department, security-classification, workspace, and self/composite FKs. No FK relationship may be left to interpretation.
- **Backup/rollback:** verified backup before migration; test on backup copy; MySQL DDL auto-commits so restore-from-backup is primary rollback.
- **Testing required before migration readiness:** backup-copy migration, FK/UK/CK validation, folio concurrency tests, cross-workspace IDOR tests, submission acceptance/cancellation/physical-custody tests, issuance handover/loss/recovery/return tests, reference prefix-registry tests, and Tracking regression suite.

## 10. Final validation checklist

| Check | Result | Notes |
|---|---|---|
| Every composite FK references appropriate unique key with matching order/types | **Pass by design review** | Includes assignment-event composite FK (`assignment_id,workspace_id,user_id`) supported by `uq_workspace_access_id_workspace_user`, issuance-event, folio old/new volume, submission/result, prefix-registry/sequence FKs. Recheck in actual DDL. |
| Every column marked FK has explicit named FK declaration in draft DDL | **Pass in design package; recheck in DDL** | v2.5.3 completes named FK reconciliation for all Filing tables, including previously under-specified key tables; `workspace_access_assignment_events` is included in inventory/schema/FK summary with composite assignment-workspace-user FK. DDL draft must still be verified against live DB/types/order before migration. |
| Nullable composite-FK columns cannot bypass a required relationship | **Pass with conditions** | Required relationships use NN columns/CHECKs; optional relationships remain optional by design. |
| CHECK constraints meaningful and not contradictory to defaults | **Pass** | Folio default awaiting_foliation; issuance default pending_handover; submission/issuance receipt, decision, type/intent, custody-cancel, handover chronology, and loss/recovery CHECKs aligned; history-bearing submission actor FKs use RESTRICT to avoid CHECK/FK conflict. |
| Workflow status values cannot produce misleading/impossible records | **Improved; service still required** | CHECKs cover key impossible states; transition sequencing, recovery sequencing, pre-receipt withdrawal/awaiting-receipt custody rules, return-for-correction custody resolution, and acceptance prerequisites enforced by service tx/matrix/CHECKs. |
| DB guarantees vs service-only guarantees identified honestly | **Pass** | §4 labels classifications; checklist is not proof of runtime behavior. |
| ON DELETE SET NULL FKs reviewed against CHECK/state rules | **Pass by design review** | Conflicting submission history FKs changed to RESTRICT; remaining SET NULL FKs are nullable/audit-safe (`workspace_access_assignments.granted_by/revoked_by`, `workspace_access_assignment_events` has no SET NULL actor FKs, `exceptional_access_grants.revoked_by`, `file_reference_prefix_registry.allocated_by/deactivated_by`). |
| No terminal submission state leaves received physical original in undefined/untracked custody | **Pass by design; service test required** | `withdrawn_before_receipt` disallows `awaiting_receipt/received`; `cancelled` and `returned_for_correction` disallow `received` by CHECK; direct awaiting-receipt terminal withdrawal/correction prohibited and routed through §6.4 custody resolution; service tx must record return/custody-resolution immutable events before terminal transition. |
| Transfer request cannot be accepted in initial implementation | **Pass by design; service test required** | `ck_file_submissions_transfer_request_not_accepted`, §6.1, §6.2, §6.3, and §4 all prohibit acceptance and ownership transfer. |
| Circular current-volume FK has valid creation and tx strategy | **Pass** | DDL order + same-tx file/volume/current volume. |
| Reference prefix/sequence mechanism prevents cross-workspace collisions and preserves global uniqueness | **Pass by design; test required** | Registry is sole prefix source; sequence has no duplicated prefix column; global `file_reference` UK final guard; prefix immutable/no reassignment after use. |
| Folio overlap mechanism uses same volume lock across every write path | **Service rule required** | All folio write paths must use same `file_volumes ... FOR UPDATE` tx service; moves lock source+destination. |

## 11. Genuinely unresolved business decisions requiring approval

| ID | Decision | Recommended default (not approved) | Trade-off |
|---|---|---|---|
| D1 | Initial suggested `max_folios` UI default | Suggest 200, editable, no hard rule | Familiar vs policy-implying |
| D2 | Folio unit config level | Workspace default + file type override; volume inherits snapshot | Flexibility vs complexity |
| D3 | Resubmission policy | Returned/rejected/cancelled creates new submission/ref; immutable history retained | Audit clarity vs convenience |
| D4 | Exceptional access authoriser | Designated governance/security officer or Records Head; never requester; SA cannot self-authorise | Control vs delay |
| D5 | Exceptional access max duration/scope | Time-bound, narrow resource/action scope, metadata/view/download only | Response vs risk |
| D6 | Physical original custody model | Record receipt/custody in submission fields/events; no ownership transfer | Traceability vs extra workflow |
| D7 | Ownership transfer workflow | Deferred; `transfer_request` intent recorded only | Simpler initial phase vs future need |
| D8 | Closed/archived file issuance | Default No; archived uses retrieval workflow; closed only by explicit authorised exception | Safety vs flexibility |
| D9 | Central Records workspace count | Exactly one active Central Records workspace | Simplicity vs future multi-CR orgs |
| D10 | Personal-file subject identity model | `subject_display_name` + optional external employee ref; no RMS user ID | Privacy/simplicity vs richer HR linkage |
| D11 | Tracking redesign (T1-T7) | Separate review/approval; no Tracking implementation now | Protects working Tracking |
| D12 | Central Records `owning_department_id` semantics | Nullable for CR files; optional originating department metadata only, never access control | Reporting value vs confusion |
| D13 | Document move between volumes in same file | Allowed via audited tx; cross-file/cross-workspace moves disallowed initially | Operational flexibility vs complexity |
| D14 | Pre-receipt withdrawal representation | Add dedicated terminal status `withdrawn_before_receipt` (no fabricated admin receipt); remove from active CR queue; direct withdrawal allowed only when physical receipt is `not_applicable/not_received`; awaiting-receipt requires separate approved recall/custody-resolution process before terminal withdrawal or correction return | Clear reporting vs in-transit custody risk |

## 12. Final verdict

- **Architecture and boundaries:** **Accept**. No redesign needed. SA exceptional access is a narrowly controlled, audited, non-routine exception only.
- **Database integrity:** **Corrected in v2.5.3 design; implementation verification pending**. v2.5.3 findings are addressed in schema/constraints/workflows/matrix, but overlap, status transitions, polymorphic resource ownership, workspace-type checks, attachment-count consistency, physical-receipt irreversibility, awaiting-receipt recall/custody-resolution process behavior, recovery/acceptance sequencing, and FK DDL exactness remain service/trigger-enforced and/or require backup-copy DDL verification and testing.
- **Security against cross-workspace access:** **Yes, by design**. Requires strict service-layer enforcement and tests; DB is defense-in-depth.
- **Migration readiness:** **Not approved**. This is a review document only. Next safe steps: approve D1-D14 (and separate T1-T7), perform read-only live DB/Alembic/dependency inspection, compare proposed schema against actual DB/models/Tracking dependencies, draft additive migrations on backup copy with full explicit named FK reconciliation, and run migration/concurrency/reference/folio/submission/issuance/IDOR/Tracking-regression tests.

