# IRR-09 Workspace Guard and Trigger Technical Design Review (Revision 2 — Stage 1 — Not Approved)

**Status:** Revision 2 Stage 1 technical design review produced for user review. IRR-09 remains **Open**. This is **not** Stage 2 approval, **not** implementation authorization, and **not** migration authorization.  
**Type:** Documentation-only review. **No code, model, schema, Alembic migration, database inspection, database write, seed execution, test, workflow, frozen-specification change, or Phase 1 change was performed.**  
**Date:** 2026-11-25  
**Revision:** 2 — adds the explicit concurrent workspace deactivation/reactivation and file-operation locking protocol in §7.1. All prior findings and boundaries are preserved.  
**Source gate:** `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md` §6 — IRR-09 workspace database guards and triggers.  
**Related findings:** `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md` §5 IRR-09 and §6 IRR-20; B1 freeze note and E1 direction in `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`; frozen v2.5.3 capability/constraint model in `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md`; environment facts in `docs/IRR-06_STATUS_MAPPING_EVIDENCE_REPORT.md`; safeguards in `docs/M0_SAFEGUARDS_REPORT.md`.  
**MySQL reference basis (read-only):** MySQL 8.0 Reference Manual sections on trigger syntax/behavior, statements causing implicit commit, CHECK constraints, FOREIGN KEY constraints, and stored-program binary logging.

## 1. Executive conclusion

The proposed E1 direction — service validation plus MySQL BEFORE INSERT/UPDATE triggers as defense in depth — is technically workable on MySQL 8.0/InnoDB, but it must not be treated as a substitute for service-layer authorization or as a reason to approve implementation now.

The safe design position for review is:

1. **Service layer remains primary** for authorization, workspace resolution, active-workspace eligibility, approval context, and auditable business transitions.
2. **Database constraints remain primary** for existence, key alignment, uniqueness, and immutable identity where expressible with NOT NULL, UNIQUE, CHECK, and FK declarations.
3. **B1 triggers are secondary guards** for cross-table invariants that MySQL CHECK constraints cannot express, especially workspace type/department alignment and rejection of routine writes into inactive workspaces.
4. **Triggers must not decide application authorization**. The application uses database credentials, not trustworthy per-user database identities; trigger logic must not rely on assuming the DB session user is the filing actor.
5. **Exact SQL, trigger creation, DDL ordering, and live execution remain implementation-time work** requiring a separate Stage 3 authorization, backup-copy validation, and rollback drill.
6. **IRR-09 should remain Open** until the user approves a Stage 2 design direction. This document records a proposed review position only.

The most important technical cautions are:

- MySQL CHECK constraints cannot inspect another table; cross-table workspace-type rules require service plus trigger/guard logic.
- Foreign keys prove existence and key consistency; they do not prove that a workspace is active, correctly typed for a business transition, or authorized for a user.
- Cascaded FK actions do not activate triggers; the design should not rely on cascades for B1 enforcement.
- MySQL DDL, including trigger creation and deletion, causes implicit commit; restore-from-backup is the rollback strategy, not a single application transaction.
- Current FK evidence uses `BIGINT` `record_file_id` values, while parts of the frozen design text describe `INT`; exact type/key alignment must be verified in the implementation DDL before any trigger or FK work.

## 2. Review basis and boundaries

### 2.1 Materials reviewed

This review used read-only inspection of existing documentation and source files:

- B1 frozen specification and E1 direction in `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`.
- Frozen v2.5.3 design package sections covering `filing_workspaces`, `record_files`, composite FKs, append-only triggers, transaction patterns, migration notes, and final validation checklist.
- Consolidated readiness findings for IRR-09 and IRR-20.
- Current SQLAlchemy model definitions in `app/models/records.py`.
- Current naming convention in `app/db.py`.
- Existing append-only trigger migration in `alembic/versions/f8a07b52a666_protect_append_only_history.py`.
- Previously recorded database facts in `docs/IRR-06_STATUS_MAPPING_EVIDENCE_REPORT.md`; no new database connection was made.
- M0 backup/rollback evidence in `docs/M0_SAFEGUARDS_REPORT.md`.
- Read-only MySQL 8.0 reference documentation for trigger behavior, DDL implicit commits, CHECK constraints, FK restrictions, and stored-program binary logging.

### 2.2 Boundaries preserved

Nothing in this review:

- approves IRR-09;
- authorizes implementation, migration, DDL, trigger creation, seed execution, or database writes;
- changes frozen specifications;
- changes B1/B2/B3/B6 or D1–D14;
- changes the closed Phase 1 Filing foundation;
- changes Tracking or Archive behavior;
- creates or approves workspace mappings;
- appoints an IRR-08 mapping authority;
- performs a new database inspection;
- resolves E-07-5 or the D10/B6 runtime conflict.

The mandatory file-scope expiry requirement remains preserved. A review date must never substitute for expiry. Employees must never have RMS accounts or direct RMS access; Central Records remains exclusively managed by authorised Records Officers; System Administrator remains technical-only.

## 3. MySQL 8.0 / InnoDB capability review

| Area | MySQL 8.0 fact | Design implication |
|---|---|---|
| BEFORE INSERT/UPDATE triggers | Supported; can inspect `NEW` values and read referenced table rows; can reject the operation with an error. | Suitable for B1 row-shape guards such as workspace type/department alignment and inactive-workspace rejection. |
| Trigger failure | In InnoDB, an error in a BEFORE trigger prevents the row operation; an error in a trigger fails the statement and transactional changes made by that statement are rolled back. | Useful as a hard stop, but only within the statement. It does not replace service transaction design for multi-table workflows. |
| Trigger transaction control | Triggers cannot issue explicit transaction begin, commit, or rollback statements. | Service transactions must own workflow atomicity, event insertion, audit logging, and error mapping. No trigger-managed transaction logic. |
| CHECK constraints | Enforced from MySQL 8.0.16, but cannot use subqueries or columns from other tables. | Single-row same-table rules can be CHECK constraints. Workspace type/department alignment and active-workspace state cannot be pure CHECK constraints. |
| Foreign keys | Enforce existence and referential actions; require compatible types, same storage engine, and a suitable referenced index. | FKs should enforce existence/identity. They cannot express “active workspace”, “authorized user”, or “this workflow step is allowed”. |
| Composite FK NULL behavior | MySQL uses MATCH SIMPLE behavior: if a participating FK column is NULL, the FK is generally not enforced for that row. | Required composite relationships must use NOT NULL columns or be paired with CHECK/trigger rules that force presence where required. |
| Cascaded FK actions | Cascaded FK actions do not activate triggers. | Do not rely on triggers to police cascades. Keep the intended RESTRICT/NO ACTION model and review any SET NULL actor references separately. |
| DDL implicit commit | CREATE, ALTER, and DROP statements, including trigger DDL, cause implicit commit. | Alembic transaction wrapping cannot be treated as a full rollback boundary. Backup/restore on a copy is the primary rollback drill. |
| Trigger names | Trigger names are unique within a schema; multiple triggers may share table/event/time with activation order. | B1 trigger names must avoid collision with existing `trg_<table>_no_update/no_delete` append-only triggers; order must be explicit if more than one trigger applies. |
| Binary logging and privileges | With binary logging enabled, trigger creation/execution privilege behavior can involve `TRIGGER`, referenced-table `SELECT`, DEFINER, and possibly elevated privilege or `log_bin_trust_function_creators` considerations. | Actual server variables, DEFINER choice, and migration account privileges must be verified in the separately authorized implementation phase. This review does not assume the current value. |
| Generated columns | Stored generated columns can support uniqueness slots; virtual generated columns cannot be FK targets. | The design’s stored generated uniqueness approach is conceptually compatible, but exact DDL must be reviewed against live types and FK targets. |

Reference URLs reviewed read-only:

- `https://dev.mysql.com/doc/refman/8.0/en/trigger-syntax.html`
- `https://dev.mysql.com/doc/refman/8.0/en/implicit-commit.html`
- `https://dev.mysql.com/doc/refman/8.0/en/create-table-check-constraints.html`
- `https://dev.mysql.com/doc/refman/8.0/en/create-table-foreign-keys.html`
- `https://dev.mysql.com/doc/refman/8.0/en/stored-programs-logging.html`

## 4. Existing FK and dependency review

### 4.1 Current `record_files` dependencies

Previously recorded read-only evidence identified these live FKs referencing `record_files.id`:

| Child table | Constraint | Column |
|---|---|---|
| `archive_retrievals` | `fk_archive_retrievals_record_file_id_record_files` | `record_file_id` |
| `archive_transfers` | `fk_archive_transfers_record_file_id_record_files` | `record_file_id` |
| `file_access_grants` | `fk_file_access_grants_record_file_id_record_files` | `record_file_id` |
| `record_documents` | `fk_record_documents_record_file_id_record_files` | `record_file_id` |
| `record_file_events` | `fk_record_file_events_record_file_id_record_files` | `record_file_id` |

These must remain intact. No PK/ID remap is acceptable. The current model also shows `BIGINT` `record_files.id` and dependent `BIGINT` `record_file_id` columns.

### 4.2 Target-design workspace dependencies

The frozen design proposes many workspace-scoped composite relationships, including:

- `record_files(id, workspace_id)` as a referenced key for child tables;
- `file_volumes(id, record_file_id, workspace_id)`;
- `record_documents(id, record_file_id, workspace_id)`;
- assignment, issuance, folio, submission, and prefix-registry composite keys.

These are design relationships only. Before any implementation, exact DDL must verify:

1. referenced unique keys exist in the correct column order;
2. child and parent column types match exactly;
3. nullable composite FK columns do not accidentally bypass required relationships;
4. every intended RESTRICT/SET NULL action is explicit and consistent with lifecycle CHECK rules;
5. no FK is added to a virtual generated column;
6. storage engines match;
7. existing dependent rows would satisfy any new constraint before tightening.

### 4.3 Type-alignment caution

The frozen design text uses `INT` in several target table descriptions for `record_files.id` and related columns, while current live/model evidence uses `BIGINT`. This must be reconciled during implementation DDL review. No reconciliation is made in this Stage 1 document and no schema change is approved.

### 4.4 Existing trigger precedent

The current Alembic migration `f8a07b52a666_protect_append_only_history.py` creates append-only BEFORE UPDATE/DELETE triggers for `document_movements`, `document_receipts`, and `audit_logs`, using `trg_<table>_no_<event>` names. B1 trigger naming must not collide with these and must preserve the principle that corrections are appended as reversal events, not made by editing history.

## 5. Proposed guard inventory

The following inventory is proposed for review only. No SQL is included and no trigger is approved.

| ID | Guard / rule | Proposed primary enforcement | Proposed B1 trigger role |
|---|---|---|---|
| G-B1-01 | `record_files.workspace_id` exists and is non-null for in-scope Filing rows. | FK to `filing_workspaces.id`; NOT NULL only after mapping gate is satisfied. | Optional fail-fast with consistent error message; must not replace FK verification. |
| G-B1-02 | New `record_files` rows may target only active workspaces. | Service validates active workspace before insert. | BEFORE INSERT guard rejects inactive target. |
| G-B1-03 | Existing `record_files.workspace_id` is not reassigned by routine update. | Service rejects reassignment; composite FKs reinforce identity where applicable. | BEFORE UPDATE guard rejects `workspace_id` change unless a separately approved controlled migration path is used. |
| G-B1-04 | Central Records files have `owning_department_id` NULL; departmental files have owning department matching the workspace department. | Service validation plus CHECK/FK where possible. | BEFORE INSERT/UPDATE cross-table guard using `<=>` null-safe comparison, consistent with B1 and the frozen design note. |
| G-B1-05 | `originating_department_id` remains provenance metadata only. | Service and tests; never authorization logic. | No trigger auth decision. Optional shape check only if separately specified. |
| G-B1-06 | `filing_workspaces.workspace_type` is immutable after creation. | Service governance validation. | BEFORE UPDATE guard rejects any type change. |
| G-B1-07 | Departmental `filing_workspaces.department_id` is immutable once dependents/history exist; CR workspace department remains NULL. | FK/CHECK for existence and static shape; service governance validation. | BEFORE UPDATE guard rejects disallowed department identity change. |
| G-B1-08 | Workspace deletion with dependents is blocked. | RESTRICT FKs are primary. | Optional BEFORE DELETE guard for clearer error and coverage of any non-FK dependency identified in implementation review. |
| G-B1-09 | Inactive workspace is non-operational for new records and routine updates. | Service validation on all create/write/assign/submit/move paths. | For this IRR-09 slice, guard `record_files` insert/update; extension to other tables belongs to their own gates/phases. |
| G-B1-10 | Workspace activation/deactivation is a governed, audited event. | Service governance workflow and audit event. | Trigger should not infer actor identity or approval authority. |
| G-B1-11 | Filing event/history tables remain append-only where required. | Restricted privileges plus append-only triggers in the relevant implementation slice. | Follow existing append-only trigger precedent; avoid direct history edits. |
| G-B1-12 | Controlled corrections are exceptional, auditable, and separately authorized. | Governance-approved migration/service procedure. | No generic bypass flag; trigger bypass must be narrow, temporary, and verified after restoration of guards. |

## 6. Trigger-versus-service responsibility matrix

| Responsibility | Service | DB constraint / trigger | Notes |
|---|---:|---:|---|
| Resolve workspace from authorized resource | Primary | Not primary | Triggers cannot know the approved actor from normal pooled DB credentials. |
| Enforce user capabilities and assignments | Primary | No | IRR-07 direction covers capability catalogue; authorization must remain service-side. |
| Reject cross-workspace IDOR attempts | Primary | Supportive | Composite FKs and workspace-scoped queries help; they do not prove user authorization. |
| Validate workspace active for new operational writes | Primary | Supportive guard | BEFORE INSERT/UPDATE trigger can reject inactive `record_files` writes. |
| Validate workspace type/department alignment | Primary | Supportive guard | Cross-table CHECK is impossible in MySQL; trigger defense is appropriate. |
| Enforce file-scope allowances and expiry | Primary | Supportive CK/FK where expressible | Mandatory expiry preserved; review date never substitutes for expiry. |
| Enforce B1 CR/department metadata rules | Primary | FK/CHECK + trigger defense | `owning_department_id` is never authorization metadata. |
| Preserve immutable history | Primary | Append-only triggers + restricted privileges | Corrections are appended as reversal events. |
| Ensure workflow events and audit rows are written with the business change | Primary | Not safe in B1 trigger | Actor/approval context belongs to service transactions. |
| Manage transaction boundaries | Primary | Trigger must not | MySQL triggers cannot commit or roll back the transaction. |
| Recover from failed DDL | Backup/restore procedure | DDL is implicit-commit | Restore-from-backup drill is mandatory in the authorized phase. |

## 7. Transaction sequencing requirements

For future implementation, the proposed sequence must preserve atomicity at the service layer and keep DDL outside application transactions:

1. Resolve the target workspace and its current state through the service using the authorized resource path.
2. Acquire appropriate row locks where concurrent workspace or workflow changes are possible; use indexed lookups to reduce lock scope.
3. Validate active-workspace eligibility, workspace type, department alignment, classification, and authorization in the service before mutation.
4. Perform the row mutation, required event insertion, and audit insertion in one application transaction.
5. Treat any trigger error as a hard failure; do not swallow, downgrade, or convert it into a success path.
6. Keep trigger bodies small and deterministic; avoid nondeterministic functions and avoid relying on session variables for actor identity.
7. Create supporting tables, columns, keys, and constraints before creating dependent triggers.
8. Create or change triggers as separate DDL steps with implicit-commit awareness; verify trigger definitions immediately afterward.
9. Run backup-copy validation before touching any live database.

No transaction sequence is approved by this document.

### 7.1 Concurrent workspace deactivation and file operations (Revision 2)

IRR-09 must not rely on a non-locking active-workspace check. A file operation that reads `is_active = 1`, then commits after a workspace deactivation has committed, would be based on stale state. The service layer must serialize file creation/update and workspace state changes through the same workspace row lock.

#### 7.1.1 Which workspace row must be locked

| Operation | Workspace row to lock | Reason |
|---|---|---|
| Create a `record_files` row | The target workspace row. | The operation’s permission to create depends on that workspace being active and eligible at commit time. |
| Update an existing `record_files` row | The workspace row currently bound to that file. | The operation’s permission to update depends on the file’s current workspace state. The locked workspace must match the file’s `workspace_id` after the file row is re-read. |
| Deactivate a workspace | The workspace row being deactivated. | State change must be serialized against all file operations that rely on its active state. |
| Reactivate a workspace | The workspace row being reactivated. | State change must use the same serialization point as deactivation. |

A routine file update must not attempt to change `workspace_id`; G-B1-03 rejects workspace reassignment outside a separately approved controlled migration. If a requested update contains a workspace reassignment, the service must reject it before acquiring any second workspace lock. Controlled workspace remap requires its own approved protocol and is not decided here.

#### 7.1.2 Required lock type and transaction sequence

The required service-side lock is an **exclusive InnoDB row lock on the workspace primary-key row**, obtained through an indexed locking read using `FOR UPDATE` semantics. This is a design requirement, not implementation code. Exact lock scope depends on isolation level, index use, and MySQL execution details, so implementation-time verification remains required.

Required sequence for file creation/update:

1. Begin the service transaction.
2. Resolve the target workspace identity from the authorized resource path. Any initial non-locking read used for lookup is preliminary only and is not the authoritative active-state check.
3. Acquire the exclusive workspace row lock using the workspace primary key.
4. Re-read the workspace state under that lock and re-validate active status, workspace type, department alignment, and authorization.
5. Only after the workspace lock is held, lock and re-read the affected `record_files` row for updates, or proceed to insert for creates. Verify that the file’s `workspace_id` matches the locked workspace.
6. Perform the file mutation, required immutable event/audit writes, and any same-transaction dependent-row writes before commit.
7. Commit only if all checks still pass under the lock. On any validation failure, trigger error, deadlock, or lock-wait failure, roll back the entire transaction and release the lock.

Required sequence for deactivation/reactivation:

1. Begin the service transaction.
2. Acquire the exclusive row lock on the workspace primary key.
3. Re-validate governance authorization, current workspace state, and any policy condition such as the last-Central-Records-workspace rule.
4. Apply the state change and write the required governance/audit event in the same transaction.
5. Commit. On failure, roll back the full transaction.

Deactivation and reactivation do not need to lock every dependent file row. Serialization on the single workspace row is sufficient **only if every operational file path that depends on active state follows the same workspace-first locking protocol**. Any path that skips this protocol is an implementation blocker.

#### 7.1.3 Consistent locking order

The required locking order is:

1. workspace row;
2. target `record_files` row, if updating;
3. same-workspace configuration/dependent rows, if required;
4. event/audit rows written with the business change.

Workspace deactivation/reactivation uses only the first step plus its governance/audit event write. No operational file path may lock a `record_files` row, configuration row, or event row before locking the relevant workspace row when the operation depends on workspace active state.

This ordering is designed to prevent a deadlock between file operations and workspace state changes. It does not eliminate deadlocks involving unrelated transactions, controlled migrations, or future workspace remap workflows.

#### 7.1.4 Interleaving outcomes

| Interleaving | Required outcome |
|---|---|
| Deactivation obtains the workspace lock first | File creation/update waits. After deactivation commits, the file operation re-reads the workspace as inactive and fails closed; no file write commits from a stale active check. If the waiting operation hits a lock timeout, it is rolled back and handled under the retry rules below. |
| File creation/update obtains the workspace lock first | Deactivation waits. The file operation completes under the active state it read while holding the lock and commits. Deactivation then applies to the workspace and affects subsequent operations only; it does not retroactively invalidate the committed file operation. |
| Reactivation obtains the workspace lock first | File creation/update waits, then re-reads the workspace as active and may proceed if all other checks pass. |
| File creation/update obtains the workspace lock first during reactivation | Reactivation waits; the file operation commits or rolls back first, then reactivation proceeds. Reactivation is effective for operations that acquire the lock after its commit. |
| Deactivation/reactivation fails or rolls back | Waiting file operations re-read the unchanged workspace state and proceed only if all other checks pass. |

These outcomes preserve B1’s rule that inactive workspaces are non-operational without rewriting or deleting historical file rows.

#### 7.1.5 Deadlocks and transaction retries

- The workspace-first ordering should prevent a direct file-operation-versus-deactivation deadlock, but MySQL may still return deadlock or lock-wait errors because of other transactions, bulk operations, or controlled migrations.
- On deadlock or lock-wait failure, the service must roll back the entire transaction, release all locks, and fail the current attempt. It must not continue with previously read workspace state.
- A bounded retry may be used only for operations that are idempotent or made transactionally idempotent. Each retry must start a new transaction, re-acquire the workspace lock, re-read workspace state, and repeat authorization and business validation.
- Retries must use bounded attempts and backoff/jitter. Exhausted retries fail closed and are recorded for review.
- No non-transactional side effect, such as external storage mutation, notification, or non-transactional audit write, may be repeated unsafely by a retry. Any such side effect must be arranged so retries cannot duplicate it; this is an implementation-time requirement.
- Trigger failures are handled as transaction failures by the service. Triggers do not manage retries.

#### 7.1.6 Trigger role and outstanding verification

The database trigger remains a **secondary guard**. It may reject a row that violates B1 shape rules, but it does **not** replace service-layer authorization, service-layer transaction management, or the explicit workspace-row locking protocol. A trigger-side read of workspace state must not be treated as proof of serialization.

The exact locking mechanism is not approved or implemented by this Revision 2 review. Before Stage 3, implementation-time verification must confirm:

- the locking read uses an index that resolves to the intended workspace primary-key row;
- the chosen transaction isolation level and MySQL lock behavior produce the required serialization;
- all file create/update paths, including bulk/admin/backfill paths if any are ever approved, follow the workspace-first protocol or are blocked;
- trigger reads do not create a false assumption that the trigger itself serializes deactivation;
- deadlock, lock-wait, and retry behavior is safe for every affected operation;
- event/audit writes are inside the same transaction boundary;
- non-transactional side effects cannot be duplicated by retries;
- controlled corrections and workspace identity remaps have separate approved locking rules.

Until those items are verified under a separately authorized implementation phase, the concurrency protocol is a required design direction only.

## 8. Inactive-workspace update rules

Proposed rule set for review:

| Scenario | Proposed rule |
|---|---|
| Insert new `record_files` row into inactive workspace | Block by service and B1 BEFORE INSERT guard. |
| Change `record_files.workspace_id` from active to inactive | Block under default rule; workspace reassignment is not routine. |
| Update historical `record_files` row already in inactive workspace | Block routine updates by default. |
| Narrow administrative correction to historical row in inactive workspace | Allow only through separately approved controlled correction path with evidence, approval, audit, and post-change verification. |
| Read historical records in inactive workspace | Deny routine operational roles by default; allow only explicitly approved, narrowly scoped, audited historical-read or exceptional-read paths. |
| Reactivate workspace | Governed service action with audit; does not rewrite historical events. |
| Deactivate last Central Records workspace | Service governance policy blocks unless separately approved; not decided by trigger logic. |

These rules preserve B1 Clarification 1 and do not allow inactive workspaces to become routine operational targets.

**Revision 2 clarification:** these rules are safe only when the §7.1 service locking protocol is followed. Deactivation does not rewrite existing file rows or retroactively invalidate operations that committed before deactivation. A file operation that acquires the workspace lock after deactivation commits must fail closed. Reactivation affects only operations that acquire the lock after reactivation commits.

## 9. Controlled correction path

A controlled correction path is required because some historical or migration corrections cannot safely be performed through ordinary service routes. The proposed requirements are:

- correction is separately authorized and records scope, row IDs, before/after values, reason, evidence, proposer, reviewer, and approver;
- no self-approval and no self-designation;
- correction does not invent a workspace, remap identity by guesswork, or use an unresolved department mapping;
- trigger bypass is not a generic application flag;
- a controlled correction that changes workspace state or a file’s `workspace_id` must define its own locking and serialization rule; it must not bypass the §7.1 protocol except under the separately approved migration scope;
- preferred mechanism is a dedicated, approved migration performed on a verified copy first, with triggers removed/recreated or otherwise narrowly disabled only for the approved scope;
- all guards are restored and verified before the system returns to routine operation;
- immutable events append the correction rationale rather than rewriting history;
- restore-from-backup remains the rollback path if DDL or data correction fails.

No controlled correction mechanism is approved in this Stage 1 review.

## 10. Privilege, logging, and operational preconditions

Before any future trigger implementation, the authorized phase must verify and record:

- MySQL server version and SQL mode;
- binary logging enabled state and binary log format;
- `log_bin_trust_function_creators` value and whether reliance on it is necessary;
- migration account privileges for `CREATE TRIGGER`, `DROP TRIGGER`, and `SELECT` on referenced tables;
- trigger DEFINER policy and whether elevated privilege is required;
- existing trigger names and activation order in the target schema;
- whether any replication or recovery process would be affected by trigger-created changes;
- whether all relevant tables are InnoDB and use compatible collations/types;
- that application DB credentials do not grant unnecessary DDL or trigger-management privileges.

This review does not inspect live server variables and does not assume that a previously noted Phase 1 environment observation remains current.

## 11. Backup-copy validation and rollback drill requirements

Before live DDL, a separately authorized implementation phase must validate on a restored copy:

1. start from a verified backup with matching table counts;
2. apply the exact DDL in the exact migration order;
3. verify every FK, UK, CK, default, generated column, and trigger definition from `information_schema` and `SHOW CREATE TABLE`/trigger metadata;
4. test valid inserts and updates for Central Records and departmental workspaces;
5. test rejection of inactive-workspace writes;
6. test workspace-type change rejection and department identity immutability;
7. test a historical inactive-workspace update under both routine denial and controlled correction;
8. test concurrent update behavior and deadlock/error handling;
9. test that dependent Filing, Tracking, and Archive rows remain intact;
10. test rollback by restoring the pre-migration backup and confirming schema/data parity;
11. record the migration as failed and stop if any validation is inconclusive.

The M0 baseline backup and recorded SHA256 remain historical safeguards. A new verified backup is required for any future authorized migration; no backup or restore operation is authorized by this review.

## 12. Open design issues requiring resolution before Stage 3

| ID | Issue | Required resolution |
|---|---|---|
| IRR-09-A | Frozen design type inconsistency: current/model `BIGINT` vs design text `INT` for record-file keys. | Exact DDL type and composite-key alignment review before migration. |
| IRR-09-B | Frozen design line permits CR `owning_department_id` as originating metadata, while B1 INV-B1-2 requires NULL. | Treat B1 freeze/decisions as authoritative; do not edit frozen docs; verify implementation follows B1. |
| IRR-09-C | Global `workspace_id` NOT NULL conflicts with unmapped historical rows. | No global NOT NULL until unresolved count is zero or a separately approved exception scope exists. |
| IRR-09-D | Mapping authority for IRR-08 is still undesignated. | No backfill or workspace assignment work may rely on an undesignated authority. |
| IRR-09-E | Trigger privilege and binary-logging facts were not newly inspected. | Verify in authorized phase; record actual values before DDL. |
| IRR-09-F | Existing append-only trigger names and potential new B1 trigger names share a schema namespace. | Define collision-free names and explicit ordering before DDL. |
| IRR-09-G | Trigger enforcement must not be mistaken for authorization. | Keep service authorization, capability checks, and actor/approval context service-side. |
| IRR-09-H | Cascades do not activate triggers. | Keep RESTRICT/NO ACTION design and review any SET NULL references against lifecycle rules. |
| IRR-09-I | Concurrent workspace deactivation/reactivation and file operations require verified service-side workspace-row locking; exact MySQL lock behavior, isolation effects, and retry safety are not yet implementation-verified. | Verify §7.1 against actual DDL/indexes, isolation level, every file write path, trigger behavior, deadlock/lock-wait handling, retry idempotency, and transaction side effects before Stage 3. Any path that can skip the protocol is a blocker. |

These issues do not authorize changes now. They identify what must be resolved under a later approved design/implementation phase.

## 13. Recommendation for Stage 2 review

For user review only, the recommended Stage 2 decision direction would be:

- accept the layered model: service primary, DB constraints primary for structural identity, B1 triggers as defense-in-depth;
- accept the proposed guard inventory in §5 as a review basis, not as approved DDL;
- accept the trigger-versus-service boundary in §6;
- require the transaction, concurrency/locking, inactive-workspace, controlled-correction, privilege, and backup-copy rules in §§7–11, including the Revision 2 protocol in §7.1;
- require the open design issues in §12, including IRR-09-I, to be resolved before Stage 3;
- keep IRR-09 Open until the user explicitly approves the design direction at Stage 2;
- keep Stage 3 implementation unauthorized even after Stage 2 approval.

No such approval is recorded here.

## 14. Boundary statement

This Revision 2 document is a Stage 1 technical design review only. It does not approve IRR-09, does not mark IRR-09 resolved, and does not authorize code, models, schema changes, Alembic migrations, seeds, database inspection, database writes, tests, workflow changes, frozen-specification changes, or Phase 1 changes. The added concurrency protocol is a design requirement for review, not an implemented mechanism. D1–D14 and B1/B2/B3/B6 remain preserved. IRR-07 and IRR-08 remain Stage 2 decision directions only. Stage 3 implementation remains unauthorized for all gates.
