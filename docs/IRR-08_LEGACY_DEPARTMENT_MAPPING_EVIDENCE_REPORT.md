# IRR-08 Legacy `department_id` Mapping and Workspace Ownership Evidence Report — Revision 3 (Read-Only Inspection — Stage 1 Proposal Only)

**Status:** Revision 3 prepared after the user's review. This is **Stage 1 — evidence report and proposed resolution only**. IRR-08 remains **open** pending explicit Stage 2 decision-direction approval. No part of this revision is an approved decision or an implementation authorization.  
**Type:** Documentation-only clarification. **Not implementation authorization. Not migration authorization. No code, model, schema, Alembic migration, database record, seed execution, database write, workflow, test, or frozen-specification change made.** Revision 3 made **no new database inspection** and relies on the read-only evidence recorded in Revision 1. No database-changing operation was performed.  
**Date:** 2026-11-25  
**Revision:** 3 — distinguishes Stage 2 approval of the mapping-governance rule and evidence framework from the separate, still-unassigned formal governance designation of the authority that may approve mappings; preserves the Revision 2 history and every Revision 1 safeguard and proposal.  
**Source decision record:** `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md`  
**Programme:** `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md`, work package 2.  
**Related baselines (read-only):** `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`; `docs/B2_EXCEPTIONAL_ACCESS_SPECIFICATION.md`; `docs/B3_SUBMISSION_RESUBMISSION_LINEAGE_SPECIFICATION.md`; `docs/B6_PERSONAL_FILE_SELF_ACCESS_RETIREMENT_SPECIFICATION.md`; `docs/FILING_DECISIONS_REGISTER.md` D1–D14; `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3; `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`; `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`; `docs/IRR-06_STATUS_MAPPING_EVIDENCE_REPORT.md`; `docs/IRR-07_WORKSPACE_CAPABILITIES_RESOLUTION.md` Revision 5, approved at Stage 2 as decision direction only; closed Phase 1 Filing foundation.

## 1. Executive conclusion

IRR-08 cannot be closed yet. This report supplies the requested evidence and a proposed resolution only. The user has not approved the mapping evidence rules, CR-like row identification, field-population rules, unresolved-row handling, or reconciliation report format.

The controlling evidence is:

1. Live `records_db_v2` contains **zero `record_files` rows**. There are no legacy file rows to assign to workspaces today.
2. Live `records_db_v2` has no `filing_workspaces`, `workspace_access_assignments`, or `workspace_access_assignment_events` tables. No workspace mapping can be installed or validated against live schema today.
3. Live `records_db_v2` has five active departments. The legacy database has the same five department identities. This proves a stable department catalogue; it does **not** prove any file-to-workspace mapping.
4. The legacy database has Tracking `documents` and `document_movements`, but no `record_files` table and no `document_filing_links`. Tracking department history is not Filing workspace ownership evidence.
5. Current runtime authorization still uses legacy `record_files.department_id` through `can_access_department()` and dashboard counting. B1 requires that this semantic be retired from Filing authorization after cutover.
6. B1, D12, and the Stage 2-approved IRR-07 direction all forbid direct copying of legacy `department_id` into new workspace, ownership, or authorization fields.
7. IRR-06 confirmed zero affected `record_files` rows and left status mapping as a direction only. No status mapping or workspace mapping may be fabricated to satisfy a future `NOT NULL` constraint.
8. The approved governance documents do **not** expressly designate an authority to approve the department-to-workspace mapping register, create or designate departmental workspace mappings, or approve mapping exceptions or changes. IRR-07 Stage 2 approved a governance model for capability grants, but it did not name the designating authority or extend that authority to mapping approval. Formal designation of the mapping authority is therefore an outstanding governance decision.

**Revision 3 clarification — two distinct matters:**

- **A. Stage 2 decision direction:** the user may approve the governance rule that mapping authority must be formally designated by governance; proposer, evidence reviewer, and approver must be separate; self-approval and self-designation are prohibited; mapping approval, exceptions, changes, and revocation must be auditable; and `Department Officer`, `Department Filing Officer`, `Records Officer`, and `System Administrator` do not automatically possess mapping authority.
- **B. Actual governance designation:** the identity of the body or person exercising mapping authority remains unassigned until a separate formal governance designation is made and documented. Revision 3 does not invent or assume an authority. IRR-07's capability-grant authority does not automatically extend to IRR-08 mapping decisions.

Stage 2 approval may approve the governance rule and evidence framework without appointing the actual mapping authority. No department-to-workspace mapping becomes governance-approved until the actual authority is formally designated. No mapping register may be treated as approved, and no workspace mapping, seeding, or backfill may rely on an undesignated authority. Actual designation remains a governance prerequisite before mapping approval and any related implementation. Stage 3 remains separately authorized and is not implied by Stage 2.

**Proposed Stage 2 direction:** adopt an evidence hierarchy in which authoritative governance/submission evidence and immutable event history outrank legacy metadata; require formal designation of the mapping authority with proposer/reviewer/approver separation and no self-approval or self-designation; require auditable mapping approvals, exceptions, changes, and revocations; require independently verifiable row-specific evidence before assigning a legacy file to a departmental workspace; map each legacy file row only to an approved active workspace; treat Central Records as requiring positive CR evidence, never as a default; populate `owning_department_id` and `originating_department_id` by separate, documented rules; limit archive, custody, and Tracking evidence to its approved evidentiary role; leave unresolved rows blocking the affected cutover scope; and prohibit inventing a workspace merely to satisfy `NOT NULL`.

This proposal does not approve implementation, schema changes, backfill, seed execution, database writes, tests, workflow changes, or frozen-specification changes. Stage 3 authorization must be requested and granted separately.

## 2. Status classification of statements

| Category | Meaning | Where used |
|---|---|---|
| **Existing verified facts** | Observed from read-only database, code, and document inspection. Not proposals. | §4 |
| **Decisions already approved** | Previously approved by the user or frozen in approved baselines. Not reopened here. | §4.5 and §5 |
| **Proposed Stage 2 governance rule** | The policy requirement that mapping authority be formally designated, roles be separated, no self-approval/self-designation occur, and mapping actions be auditable. **Stage 1 only; pending explicit Stage 2 approval. Approval of this rule does not designate the authority.** | §1, §6.2.1, §9.1 |
| **Proposed decisions** | Reviewable evidence and mapping directions in this report. **Stage 1 only; pending explicit Stage 2 approval.** | §6–§8, §9.3 |
| **Outstanding governance designation** | The actual body or person exercising mapping authority remains unassigned until a separate formal governance designation is documented. Not supplied by this report. | §4.6, §6.2.1, §9.2 |
| **Other outstanding questions** | Items requiring a user decision before IRR-08 can be resolved. | §9.3 |
| **Implementation prerequisites** | Conditions that must be satisfied before any authorised implementation phase, including separate governance designation and separate Stage 3 authorization. | §10 |

## 3. Read-only inspection basis

### 3.1 Databases inspected

Read-only `SELECT` queries and SQLAlchemy inspector calls were executed against:

- live database `records_db_v2`, using configured application read credentials;
- legacy database `records_db`, using configured legacy read credentials.

No `INSERT`, `UPDATE`, `DELETE`, `ALTER`, `CREATE`, `DROP`, Alembic operation, seed run, restore, or test-suite execution was performed. Credentials were not printed. Revision 2 made no new database inspection; it adds governance and evidence clarifications only. Revision 3 also made no new database inspection and adds only the clarification separating approval of the governance rule from the actual governance designation.

### 3.2 Files inspected

- `app/models/records.py`
- `app/models/organisation.py`
- `app/models/identity.py`
- `app/security/authorization.py`
- `app/web/routes_main.py`
- `app/services/legacy_import.py`
- `tests/test_authorization.py`
- `tests/test_filing_foundation.py`
- `tests/test_legacy_import.py`
- `docs/FILING_DECISIONS_REGISTER.md`
- `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`
- `docs/B2_EXCEPTIONAL_ACCESS_SPECIFICATION.md`
- `docs/B3_SUBMISSION_RESUBMISSION_LINEAGE_SPECIFICATION.md`
- `docs/B6_PERSONAL_FILE_SELF_ACCESS_RETIREMENT_SPECIFICATION.md`
- `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3
- `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`
- `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`
- `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md`
- `docs/IRR-06_STATUS_MAPPING_EVIDENCE_REPORT.md`
- `docs/IRR-07_WORKSPACE_CAPABILITIES_RESOLUTION.md` Revision 5
- `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md`
- `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md`

## 4. Existing verified facts

### 4.1 Live `records_db_v2` evidence

| Query / inspection | Result |
|---|---|
| `SELECT VERSION()` | `8.0.46` |
| `record_files` table exists | Yes |
| `departments` table exists | Yes |
| `users` table exists | Yes |
| `filing_workspaces` table exists | No |
| `workspace_access_assignments` table exists | No |
| `workspace_access_assignment_events` table exists | No |
| `SELECT COUNT(*) FROM record_files` | `0` |
| `SELECT department_id, COUNT(*) FROM record_files GROUP BY department_id` | No rows |
| `SELECT status, COUNT(*) FROM record_files GROUP BY status` | No rows |
| `SELECT COUNT(*) FROM record_files WHERE department_id IS NULL` | `0` |
| `SELECT COUNT(*) FROM record_files WHERE is_personal = 1` | `0` |
| `record_files.department_id` in live table | Present, currently `NOT NULL` in application model |
| `SELECT COUNT(*) FROM record_documents` | `0` |
| `SELECT COUNT(*) FROM record_file_events` | `0` |
| `SELECT COUNT(*) FROM file_access_grants` | `0` |
| `SELECT COUNT(*) FROM archive_transfers` | `0` |
| `SELECT COUNT(*) FROM archive_retrievals` | `0` |
| `SELECT COUNT(*) FROM archive_disposals` | `0` |
| `SELECT COUNT(*) FROM document_filing_links` | `0` |
| `SELECT COUNT(*) FROM record_categories` | `7` |
| `SELECT COUNT(*) FROM security_classifications` | `4` |
| `SELECT COUNT(*) FROM roles` | `5` |

The zero `record_files` count is controlling: there are no current file rows requiring workspace assignment, ownership backfill, or unresolved-row disposition today.

### 4.2 Live department catalogue

| `id` | Name | Code | `parent_id` | `is_active` |
|---:|---|---|---|---:|
| 1 | Administration | ADM | NULL | 1 |
| 2 | Human Resources | HR | NULL | 1 |
| 3 | Records Section | REC | NULL | 1 |
| 4 | Finance | FIN | NULL | 1 |
| 5 | IT Support | IT | NULL | 1 |

All five live departments are active. No `filing_workspaces` rows exist because the table does not exist.

Live users by department were counted without printing usernames: `NULL = 1`, `department_id 2 = 1`, `department_id 3 = 1`. User-department membership is not accepted as workspace ownership evidence.

### 4.3 Legacy database evidence

| Query / inspection | Result |
|---|---|
| MySQL version | `8.0.46` |
| `record_files` table exists | No |
| `filing_workspaces` table exists | No |
| `workspace_access_assignments` table exists | No |
| `document_filing_links` table exists | No |
| `departments` row count | `5` |
| `users` row count | `3` |
| `documents` row count | `5` |
| `document_movements` row count | `10` |

Legacy departments are the same five identities and codes as live `records_db_v2`: `ADM`, `HR`, `REC`, `FIN`, and `IT`, all active. Legacy Tracking documents and movements exist, but there is no legacy Filing `record_files` table and no Filing link table. Tracking movement history must not be treated as Filing workspace assignment evidence without an approved rule.

### 4.4 Current code usage of `department_id`

- `app/models/records.py` defines `RecordFile.department_id` as a non-nullable FK to `departments.id`.
- `app/security/authorization.py` defines `can_access_department(user, department_id)` and uses `RecordFile.department_id` in `can_view_record_file()` for ordinary non-personal file access.
- `can_access_department()` treats `NULL` department as unrestricted, which is a further reason not to carry legacy semantics into Filing authorization.
- `app/web/routes_main.py` counts record-file dashboard cards using `RecordFile.department_id`.
- `app/services/legacy_import.py` maps legacy department IDs into Tracking `documents.owning_department_id`, `documents.current_department_id`, and movement from/to department fields. This is legacy import behavior for Tracking, not Filing workspace ownership.
- `app/web/templates/filing/index.html` and the closed Phase 1 Filing foundation remain generic landing-page behavior with no workspace data.

### 4.5 Frozen baseline and approved decisions

| Source | Verified rule |
|---|---|
| B1 field semantics | `workspace_id` is the primary authorization boundary. `owning_department_id` is departmental alignment metadata only. `originating_department_id` is descriptive provenance only. Legacy `department_id` receives no new semantics and is not used by Filing authorization after cutover. |
| B1 INV-B1-1 | `workspace_id` is `NOT NULL` and FK to `filing_workspaces.id`. |
| B1 INV-B1-2 | Central Records workspace files have `owning_department_id IS NULL`. |
| B1 INV-B1-3 | Departmental workspace files have `owning_department_id` equal to that workspace's `department_id`. |
| B1 INV-B1-5 | Authorization uses workspace plus active assignments/capabilities and classification/exception rules, never owning or originating department. |
| B1 INV-B1-6 | Legacy `department_id` is not used by Filing authorization and not written by new Filing code after cutover. |
| B1 §8 | No global `workspace_id NOT NULL` until every in-scope row has an approved, validated workspace mapping. `preserve-legacy-only` blocks global cutover. No unresolved row may be silently defaulted to CR, user department, or legacy department. |
| D9 | Exactly one active Central Records workspace in initial scope. Departmental workspaces remain isolated; CR gets no reciprocal departmental access. |
| D10 | Personal-file subjects are metadata, not RMS users. External references and historical subject-user links never grant access. Employees receive no RMS self-service. |
| D11 | Tracking tables, references, movement/receipt history, services, permissions, routes, and `document_filing_links` remain unchanged. |
| D12 | CR `owning_department_id` may be NULL; origin is descriptive only; submitting departments gain no CR access; legacy `department_id` requires careful mapping and no direct copy assumption. |
| Frozen Filing design | `filing_workspaces` permits `central_records` with `department_id NULL`, or `departmental` with non-null `department_id`; at most one departmental workspace per department and one active CR workspace. `record_files.workspace_id` is `NOT NULL`; `owning_department_id` is metadata only. |
| IRR-06 | Live row counts are zero; status mapping remains a direction only; unresolved rows block affected cutover scope; no status may be fabricated to satisfy a constraint. |
| IRR-07 Stage 2 approval | Departmental workspace seeding must use the approved IRR-08 mapping; no workspace may be invented to satisfy `NOT NULL`; departmental capabilities never grant CR access; System Administrator remains excluded from routine records-management access. |

### 4.6 Governance authority inspection result

Approved governance documents were checked for an expressly designated authority for IRR-08 mapping decisions.

| Decision area | Expressly designated authority in approved governance documents? | Verified result |
|---|---|---|
| Approval of the department-to-workspace mapping register | No | D12 and B1 require an approved mapping but do not name an approving body or role. The architecture plan requires deterministic mapping approval but does not designate an authority. |
| Creation or designation of departmental workspace mappings | No | IRR-07 Stage 2 requires departmental workspaces to be seeded from the approved IRR-08 mapping, but it does not designate who approves that mapping. |
| Approval of a mapping exception or change | No | B1 permits separately approved scoped exceptions, but does not identify the approver. |
| Exceptional-access authorisation | Yes, for exceptional access only | D4/B2 designate a formally designated Governance/Security Officer or Records Head, with independence and no self-approval. This authority is limited to exceptional access and does not establish mapping authority. |
| Departmental authority for capability grants | Partially, as a governance model only | IRR-07 Stage 2 refers to the Records Management Governance Authority, its delegated governance body, or a formally designated departmental authority for `dept.*` capability grants. It does not name the body/person and does not extend that authority to mapping registration, workspace mapping designation, or mapping exceptions. |
| System Administrator authority | No | IRR-07 Stage 2 expressly keeps System Administrator technical-only and excludes it from records-management grants. No approved document grants mapping authority to System Administrator. |

**Fact:** no approved governance document establishes an expressly designated authority for the mapping register, mapping creation/designation, or mapping exceptions/changes.  
**Outstanding governance decision:** a formal designation is required before any mapping can be treated as governance-approved. This report does not designate that authority. Proposer, evidence reviewer, and approver must be separate roles with no self-approval.  
**Revision 3 clarification:** approving the governance rule in Stage 2 is distinct from making this designation. Stage 2 may approve the rule requiring formal designation without identifying the body or person. The actual authority remains unassigned until a separate formal governance designation is made and documented.

## 5. Interaction with IRR-06 and IRR-07

1. **IRR-06:** both reports independently confirm zero live `record_files` rows. No workspace mapping can be validated against row data today. Status mapping and workspace mapping must not be invented together to satisfy future constraints.
2. **IRR-07:** Stage 2 approval established the capability and authority model, but it did not approve department-to-workspace mapping. IRR-07 explicitly leaves IRR-08 open and requires approved mapping before departmental workspace seeding.
3. **Cutover sequence:** mapping evidence and unresolved-row disposition must be approved before any implementation phase can add workspace columns, seed workspaces, backfill rows, enforce `workspace_id NOT NULL`, or retire legacy authorization behavior.
4. **No implicit CR access:** a legacy `department_id`, a department named `Records Section`, a Tracking movement to CR, or physical custody receipt does not grant Central Records workspace access or reciprocal departmental access.
5. **Authority gap:** no approved governance document expressly designates the mapping authority. Formal designation is an outstanding governance decision, not something this report or any application role may supply by assumption. Stage 2 approval of the governance rule does not supply the designation; the identity of the body or person remains unassigned until separately and formally documented.

## 6. Proposed decision direction — Stage 1 only, pending Stage 2 approval

### 6.1 Evidence hierarchy

**Proposal IRR-08-M1:** adopt the following hierarchy for every legacy file row. Higher tiers outrank lower tiers; lower-tier metadata may support review but may not by itself establish workspace assignment.

| Tier | Evidence source | Permitted use | Limitation |
|---:|---|---|---|
| 1 | Approved governance decision or approved Filing submission/acceptance record that explicitly identifies the target workspace. | May establish `workspace_id` and CR-versus-departmental placement. | Must cite approval reference and be independently verifiable. None exists today because there are no `record_files` rows. |
| 2 | Immutable system evidence: `record_file_events`, archive transfers/retrievals/disposals, physical custody/location events, and approved Filing submission events. | May support a workspace decision only where an approved, immutable event explicitly identifies the relevant Filing workspace and the approved mapping rules permit that evidence to establish placement. | Archive transfers, archive retrievals, physical custody events, and Tracking movements do not independently establish Filing workspace ownership. Physical receipt, custody, or departmental handling must never silently become workspace ownership or access authority. |
| 3 | Approved department-to-workspace mapping and authoritative active department data. | May map a file to an approved departmental workspace where Tier 1/2 evidence establishes that the file is departmental. | Mapping is not row-level proof of CR acceptance and cannot place a file in CR. No automatic mapping from an inactive or unmapped department. |
| 4 | Descriptive legacy metadata: `department_id`, department code/name, category, title, subject, physical-location string, creator, and legacy grant records. | May support reviewer analysis and provenance notes. | Cannot alone determine `workspace_id`, `owning_department_id`, access, or CR status. |
| 5 | Absent, conflicting, or unverifiable evidence. | Produces `ambiguous`, `conflict`, or `preserve-legacy-only` disposition. | Blocks affected scope; no default assignment is permitted. |

Archive transfers, archive retrievals, physical custody events, and Tracking movements may corroborate a decision only in the limited circumstance stated in Tier 2. They do not independently establish Filing workspace ownership and must never silently become workspace ownership or access authority.

No heuristic based solely on department name, code, user membership, subject identity, category, or physical location is permitted. No evidence tier may be added or reordered without a separate Stage 2 decision.

### 6.2 Department-to-workspace mapping register

**Proposal IRR-08-M2:** use a reviewed mapping register, controlled as documentation until any separate implementation authorization, with at least these fields:

| Field | Purpose |
|---|---|
| `department_id` and `department_code` | Legacy and current department identity. |
| `department_name` | Human-readable verification only. |
| `department_is_active` | Eligibility check; inactive departments do not auto-map. |
| `approved_workspace_code` / `workspace_key` | Target departmental workspace identity after workspaces are authorised and seeded. |
| `workspace_type` | Must be `departmental` for this register; CR is governed separately under D9. |
| `approval_reference` | Governance evidence for the mapping. |
| `effective_date` and `review_or_end_date` | Lifecycle and review control. |
| `mapping_status` | `approved`, `pending`, `rejected`, `retired`, or `superseded`. |
| `reviewer` and `approver` | Segregated review evidence; no self-approval. |
| `notes` | Conflict handling and evidence references. |

Rules:

1. At most one approved active departmental workspace per department, consistent with the frozen design.
2. No CR workspace row may be created from this register. CR is created and seeded only under D9 and an approved implementation phase.
3. A department map not approved by governance grants no authority and must not be used for backfill.
4. Workspace type and department identity are immutable after dependent records/history exist, per B1.
5. Mapping changes require a new approved version, audited governance evidence, and conflict review; no silent remap.

#### 6.2.1 Proposed governance authority rule and separation of duties

**Proposal IRR-08-M2-A (Stage 1 only):** approval of the governance rule and actual designation of the authority are two distinct matters. Stage 2 may approve the rule below without appointing the body or person that will exercise the authority.

**A. Stage 2 decision direction — proposed governance rule:**

1. **Formal designation required:** the authority approving the mapping register, creating or designating departmental workspace mappings, and approving mapping exceptions or changes must be formally designated by governance. Until that designation exists and is recorded with an approval reference, no mapping is governance-approved.
2. **No automatic authority:** a `Department Officer`, `Department Filing Officer`, `Records Officer`, or `System Administrator` does **not** automatically hold mapping authority. A role name, technical permission, or capability label never substitutes for formal designation.
3. **No inferred authority from IRR-07:** the IRR-07 Stage 2-approved governance model for `dept.*` capability grants does not itself designate the IRR-08 mapping authority. Any use of the Records Management Governance Authority, delegated governance body, or designated departmental authority for mapping requires an express governance decision.
4. **Three separate roles:** the person proposing a mapping, the person reviewing the supporting evidence, and the authorised approver must be distinct. The approver may not be the proposer or the evidence reviewer.
5. **No self-approval, self-designation, or conflicts:** self-designation, self-approval, and requester approval of their own mapping or exception are prohibited. A conflicted or unavailable authority must be replaced by another formally designated alternate before the decision is valid.
6. **Auditable actions:** mapping approval, exceptions, changes, and revocation must be auditable. Every designation, approval, exception, change, and revocation must record actor, timestamp, reason, approval reference, scope, effective date, and immutable audit evidence.
7. **Scope of approved authority:** mapping authority covers only the mapping register, departmental workspace mapping designation, and mapping exceptions/changes within the approved scope. It does not create or approve a CR workspace, grant Filing capabilities, create employee accounts, or authorize exceptional access.

**B. Actual governance designation — separate and currently unassigned:**

The identity of the body or person exercising mapping authority remains unassigned until a separate formal governance designation is made and documented. This report does not invent or assume an authority. Approval of Proposal IRR-08-M2-A as Stage 2 decision direction approves the governance rule only; it does not designate the Records Management Governance Authority, a delegated governance body, a departmental authority, any named person, or any application role as the IRR-08 mapping authority.

**Approval and implementation consequences:**

1. Stage 2 approval may approve the governance rule and evidence framework without appointing the actual mapping authority.
2. No department-to-workspace mapping becomes governance-approved until the actual authority is formally designated.
3. No mapping register may be treated as approved, and no workspace mapping, seeding, or backfill may rely on an undesignated authority.
4. Actual designation remains a governance prerequisite before mapping approval and any related implementation.
5. Stage 3 remains separately authorized and is not implied by Stage 2.

### 6.3 Identifying CR-like legacy rows

**Proposal IRR-08-M3:** a legacy row is CR-like only when positive evidence establishes that the file belongs to the active Central Records workspace.

Permitted positive evidence:

- an approved Filing submission acceptance that created or placed the file in CR;
- an approved governance decision explicitly assigning the file to Central Records;
- immutable Filing event evidence explicitly identifying the CR workspace; or
- another evidence source specifically approved under Stage 2 for this purpose.

Not sufficient:

- `department_id = 3` or department name `Records Section`;
- department code `REC`;
- a Tracking movement to the Records Section;
- physical receipt or custody by Records Section under D6;
- legacy `file_access_grants` to a Records Officer;
- user role or user department membership;
- absence of a departmental mapping;
- a need to satisfy a future `NOT NULL` constraint.

Current affected rows: **0**. No CR-like row can be identified today. Future rows that lack positive CR evidence must not be defaulted to CR.

### 6.4 Departmental workspace mapping

#### 6.4.1 Row-level departmental evidence rule

**Proposal IRR-08-M4-A (Stage 1 only):** none of the following, alone or in combination without an approved row-level assignment rule, establishes that a legacy file belongs to a particular departmental workspace:

- legacy `department_id`;
- department name or code;
- department activity status;
- user department membership;
- legacy category or subject metadata;
- a department-to-workspace catalogue mapping.

A department-to-workspace mapping identifies the approved workspace for a department. It does **not**, by itself, prove that an individual legacy file belongs in that workspace.

Before assigning `workspace_id`, independently verifiable row-specific evidence must establish departmental Filing placement for that exact file. Where such evidence is absent, ambiguous, or conflicting, the row retains its unresolved disposition and blocks the affected cutover scope.

No row-level assignment rule is approved by this report. Any such rule requires explicit Stage 2 approval and later Stage 3 authorization.

#### 6.4.2 Limits of archive and custody evidence

**Proposal IRR-08-M4-B (Stage 1 only):** archive transfers, archive retrievals, physical custody events, and Tracking movements do not independently establish Filing workspace ownership.

They may support a decision only where both conditions are met:

1. an approved, immutable event explicitly identifies the relevant Filing workspace; and
2. the approved mapping rules permit that evidence to establish placement for the specific row.

Physical receipt, custody, or departmental handling must never silently become workspace ownership or access authority. D6 custody rules, D11 Tracking compatibility, and B1 workspace-based authorization remain controlling.

**Proposal IRR-08-M4:** where positive evidence establishes that a file belongs to a departmental filing workspace:

1. Establish departmental Filing placement for that exact file under §6.4.1, not from current user department, legacy grant, or the catalogue mapping alone.
2. Resolve the target department from that approved row-level evidence and the approved mapping register.
3. Set `workspace_id` only to that approved workspace.
4. Set `owning_department_id` to the workspace's `department_id`.
5. Set `originating_department_id` only where provenance evidence supports it; otherwise leave NULL.
6. Retain legacy `department_id` temporarily as read-only compatibility metadata; do not use it for Filing authorization after cutover.
7. Deny cross-department and CR access even where origin metadata references another department.

### 6.5 Field-population rules

| Field | Proposed rule |
|---|---|
| `workspace_id` | Populate only from approved row-specific evidence under §6.4.1 plus an approved workspace mapping. Never copy directly from legacy `department_id`, infer from the catalogue mapping alone, or use archive/custody/Tracking evidence independently. Never invent a workspace. Missing, ambiguous, or conflicting row-level evidence leaves the row unresolved and blocks affected scope. |
| `owning_department_id` | For departmental workspace rows, set to the workspace's `department_id`. For CR rows, leave NULL. Never use for access decisions. Do not populate from legacy `department_id` unless an approved mapping and row-level evidence establish departmental placement. |
| `originating_department_id` | Populate only as descriptive provenance where evidence identifies a source department, including an approved submission source. It never grants access, places a file in a workspace, or creates reciprocal CR access. Leave NULL where origin is uncertain. |
| legacy `department_id` | Preserve temporarily as historical compatibility data. No new Filing writes and no Filing authorization use after cutover. Drop/rename only in a later separately authorized cleanup phase. |
| `is_personal`, `subject_user_id`, subject metadata | Do not use subject identity or legacy user linkage to select a workspace or grant access. D10/B6 controls apply. |
| `status` and lifecycle fields | Governed by IRR-06 direction; no workspace mapping decision may fabricate a status. |
| `file_number` / future `file_reference` | Preserve identity and immutability; canonical-reference conversion remains outside IRR-08 unless separately approved. |

### 6.6 Unresolved-row disposition

**Proposal IRR-08-M5:** adopt the B1 dispositions without silent defaults:

| Disposition | Meaning | Cutover effect |
|---|---|---|
| `mapped` | Approved workspace and metadata are complete and validated. | Eligible for affected cutover scope. |
| `ambiguous` | Evidence is missing or insufficient. | Blocks affected scope. |
| `conflict` | Evidence conflicts or violates an invariant. | Blocks affected scope. |
| `preserve-legacy-only` | Row cannot be safely placed in the Filing workspace model now. | Blocks global cutover and global `workspace_id NOT NULL` unless a separately approved scoped exception exists. |

Handling:

1. Preferred path: resolve all unresolved rows before any global `NOT NULL` enforcement.
2. Controlled exception path: only with explicit governance approval, owner, rationale, scope, time bound, audit trail, remediation plan, and no global `NOT NULL`.
3. Legacy Quarantine workspace is not the default and requires exceptional explicit approval.
4. No unresolved row may be silently assigned to CR, the user's department, the legacy department, or any workspace invented to satisfy a constraint.

Current row-level unresolved count is `0` because `record_files` has zero rows. This does not authorize workspace schema work or cutover; the workspace tables do not exist.

### 6.7 Reconciliation report format

**Proposal IRR-08-M6:** any future authorised mapping/backfill phase must produce a per-row reconciliation report before enforcement, with at least:

- `file_id`;
- `file_number`;
- legacy `department_id`, department code, and department name;
- `is_personal`;
- presence or absence of `subject_user_id` and subject metadata;
- current `status`, opening date, and closed date;
- category and classification;
- presence of `record_documents`, `record_file_events`, `file_access_grants`, archive links, and `document_filing_links`;
- evidence tier and exact evidence references;
- proposed `workspace_id`, workspace code, and workspace type;
- proposed `owning_department_id`;
- proposed `originating_department_id`;
- rule identifier and rationale;
- confidence and reviewer;
- approver and approval reference;
- disposition (`mapped`, `ambiguous`, `conflict`, `preserve-legacy-only`);
- exception owner, deadline, and remediation reference where applicable;
- before/after checksum or row-hash evidence;
- immutable audit event reference once implementation is authorised.

Summary totals must include rows by disposition, rows by target workspace, rows by department, CR rows, departmental rows, unresolved rows, FK/link integrity results, and confirmation that no workspace was invented to satisfy `NOT NULL`.

The report must be reviewed and approved before any future backfill enforcement. No report is generated as an approved artefact by this document.

### 6.8 Explicit prohibition on inventing workspaces

**Proposal IRR-08-M7:** no workspace may be created, seeded, or inferred solely to satisfy `NOT NULL` or to absorb unresolved rows. Specifically:

1. No `Legacy Quarantine`, `Unknown`, `REC-by-default`, or similar workspace may be created without separate explicit governance approval.
2. No departmental workspace may be invented for an unmapped, inactive, renamed, or dissolved department.
3. No second CR workspace may be created under initial D9 scope.
4. Workspace seed depends on the approved IRR-08 mapping and D9 governance, not on row counts or constraint errors.
5. Unresolved rows block cutover rather than forcing artificial workspace assignment.

## 7. Proposed tests for any later authorised implementation

These are future test requirements only; no tests are authorized or run now.

1. Zero-row baseline: no mapping or backfill writes occur when `record_files` is empty.
2. No direct copy: legacy `department_id` alone never determines `workspace_id` or `owning_department_id`.
3. CR identification: positive CR evidence required; `REC` department code/name never creates CR placement.
4. Departmental mapping: approved active mapping only; inactive, unmapped, and superseded mappings denied.
5. Field separation: `owning_department_id` never grants access; `originating_department_id` never places a file in a workspace or grants reciprocal access.
6. CR ownership: CR rows have `owning_department_id NULL`; optional origin is descriptive only.
7. Departmental ownership: departmental rows have `owning_department_id` equal to workspace department.
8. Unresolved rows: `ambiguous`, `conflict`, and `preserve-legacy-only` block affected scope and global `NOT NULL`.
9. No workspace invention: no workspace created from missing mapping or to satisfy a constraint.
10. IRR-06 interaction: no status fabricated to satisfy lifecycle checks during workspace mapping.
11. IDOR/cross-workspace: resource queries resolve through `workspace_id`; foreign workspace IDs denied.
12. B1 authorization guard: Filing authorization never uses legacy `department_id`, owning department, or originating department.
13. B6/D10: personal-file subjects and employees gain no RMS access through mapping.
14. D11: Tracking tables, movements, receipts, and `document_filing_links` are unchanged.
15. Archive regression: archive FK chains and `record_files.id` remain stable.
16. Immutability: mapping approvals, workspace assignments, and reconciliation evidence are auditable and append-only where required.
17. Reconciliation completeness: every in-scope row has a disposition, evidence reference, and reviewer/approver before enforcement.
18. System Administrator boundary: technical administration never substitutes for governance approval of mapping or workspace creation.

## 8. Consistency checks performed

| Source | Check result |
|---|---|
| B1 | No direct copy from legacy `department_id`; workspace remains primary boundary; unresolved rows block global `NOT NULL`. |
| B2 | Exceptional access remains separate and is not created by mapping. |
| B3 | Submission remains the only department-to-CR boundary; no reciprocal access from origin metadata. |
| B6/D10 | No personal-file subject self-access or employee RMS access introduced. |
| Mapping governance | No Department Officer, Department Filing Officer, Records Officer, or System Administrator automatic authority; formal designation outstanding; proposer, reviewer, and approver separated with no self-approval. |
| Row-level evidence | Department-to-workspace catalogue mapping is not row-level proof; independently verifiable row-specific evidence is required before `workspace_id` assignment. |
| Archive/custody/Tracking evidence | Does not independently establish Filing workspace ownership; usable only through an approved immutable event that explicitly identifies the Filing workspace and permitted mapping rules. |
| D9 | One active CR workspace; no default or invented CR workspace. |
| D11 | No Tracking redesign or `document_filing_links` change proposed. |
| D12 | Ownership and provenance remain separated; CR origin metadata never grants access. |
| IRR-06 | Zero-row evidence preserved; status mapping is not converted by this report. |
| IRR-07 Stage 2 | Approved capability model preserved; departmental workspace seeding awaits approved IRR-08 mapping. |
| Closed Phase 1 | Generic Filing landing page and tests are unchanged. |

No proposed rule weakens Departmental/Central Records isolation, B2 controls, B3 lineage/custody, B6 retirement, or D1–D14 decisions.

## 9. Outstanding questions requiring Stage 2 decision or separate governance designation

Stage 2 decision-direction approval and actual governance designation are distinct. The user may approve the governance rule and evidence framework in Stage 2 without appointing the actual mapping authority. IRR-08 remains open until the user explicitly approves or amends the applicable Stage 2 decision direction. Even if that approval is given, the actual mapping authority remains unassigned until a separate formal governance designation is made and documented.

### 9.1 Stage 2 governance-rule approval

The user may approve, amend, or reject the policy requirement that:

1. Mapping authority must be formally designated by governance before any mapping is governance-approved.
2. Proposer, evidence reviewer, and approver must be separate roles.
3. No self-approval or self-designation is permitted, including requester approval of their own mapping or exception.
4. Mapping approval, exceptions, changes, and revocation must be auditable with actor, timestamp, reason, approval reference, scope, effective date, and immutable audit evidence.
5. `Department Officer`, `Department Filing Officer`, `Records Officer`, and `System Administrator` do not automatically possess mapping authority.
6. IRR-07's capability-grant authority does not automatically extend to IRR-08 mapping decisions.
7. Approval of this governance rule does not itself appoint or designate the authority.

### 9.2 Separate actual governance designation — not appointed by Stage 2 report approval

The following remain outstanding and require a separate formal governance action:

1. Identify and formally designate the body or person authorised to approve the mapping register, create or designate departmental workspace mappings, and approve mapping exceptions, changes, and revocations.
2. Record that designation with governance evidence, approval reference, scope, effective date, and immutable audit evidence.
3. Confirm that no department-to-workspace mapping becomes governance-approved until that designation exists.
4. Confirm that no mapping register may be treated as approved, and no workspace mapping, seeding, or backfill may rely on an undesignated authority.
5. Confirm that actual designation is a governance prerequisite before mapping approval and any related implementation.
6. Confirm that no body, person, departmental role, Records Officer role, or System Administrator role is inferred as the mapping authority from this report or from IRR-07.

### 9.3 Other proposed decisions requiring Stage 2 approval

1. The evidence hierarchy in §6.1.
2. The department-to-workspace mapping register and governance rules in §6.2.
3. The CR-like row identification rules in §6.3, including the prohibition on defaulting unknown rows to CR.
4. The departmental workspace mapping rules in §6.4, including the row-level evidence requirement and archive/custody/Tracking evidence limits.
5. The field-population rules in §6.5.
6. The unresolved-row dispositions in §6.6 and the global `NOT NULL` blocking rule.
7. The reconciliation report format in §6.7.
8. The explicit prohibition on inventing workspaces in §6.8.
9. The future test requirements in §7.
10. Confirmation that Tracking and Archive baselines remain unchanged.
11. Confirmation that Stage 3 implementation remains separately authorized and is not implied by Stage 2 decision-direction approval.

## 10. Implementation prerequisites

Even if Stage 2 decision-direction approval is given, implementation remains blocked until:

1. IRR-08 receives explicit Stage 2 decision-direction approval of the governance rule and evidence framework; that approval does not appoint the actual mapping authority.
2. The actual body or person authorised for the mapping register, mapping creation/designation, and mapping exceptions, changes, and revocations is formally designated and documented in a separate governance action with an approval reference.
3. It is recorded that Stage 2 approval of the rule did not designate the authority and that IRR-07's capability-grant authority was not extended to IRR-08 mapping decisions by implication.
4. No mapping register is treated as approved, and no workspace mapping, seeding, or backfill relies on an undesignated authority.
5. Actual governance designation is complete as a prerequisite before mapping approval and any related implementation.
6. The department-to-workspace mapping register is formally approved under the designated authority.
7. Proposer, evidence reviewer, and approver roles are separated with recorded no-self-approval and no-self-designation evidence.
8. The row-level departmental assignment rule and the archive/custody evidence limits are approved.
9. IRR-09 workspace guard/trigger design is approved.
10. E-07-5 reconciliation is separately authorized and verified where relevant to workspace capability assignment.
11. IRR-06 status-direction prerequisites are respected and any status conversion is separately designed.
12. Exact DDL, keys, composite FKs, trigger behavior, locking, FK interaction, and migration privileges are reviewed on a backup copy.
13. Backup/restore readiness is re-confirmed.
14. Required reconciliation reports and tests are defined and approved.
15. A specific Stage 3 implementation phase is explicitly authorized with scope, safeguards, and permitted changes.

Stage 2 approval does not satisfy items 2–5 and does not authorize implementation. Stage 3 remains separately authorized and is not implied by Stage 2.

## 11. Current position and stop condition

- IRR-08 remains **open at Stage 1**; Revision 3 is proposed only.
- Stage 2 decision-direction approval is pending.
- Stage 2 approval of the governance rule would not appoint the actual mapping authority.
- Stage 3 implementation authorization is not granted and is not implied by Stage 2 approval.
- Formal designation of the actual mapping authority remains outstanding.
- No code, model, schema, migration, seed, database write, test, workflow, or frozen-specification change was made.
- Revision 2 made no new database inspection; Revision 3 also made no new database inspection; no database-changing operation was performed.
- Work package 2 status remains open until the user reviews and decides.

## 12. Revision 2 change log and preserved safeguards

### 12.1 Amendments made

| Review finding | Revision 2 amendment |
|---|---|
| Mapping governance authority | Added §4.6 governance inspection result and §6.2.1 proposed authority model. Recorded that no approved governance document expressly designates an authority for the mapping register, mapping creation/designation, or mapping exceptions/changes. Formal designation is an outstanding governance decision. |
| No automatic role authority | Stated that `Department Officer`, `Department Filing Officer`, `Records Officer`, and `System Administrator` do not automatically hold mapping authority. IRR-07's capability-governance model does not itself designate IRR-08 mapping authority. |
| Separation of duties | Required distinct proposer, evidence reviewer, and authorised approver, with no self-approval, no self-designation, and conflict routing to another designated authority. |
| Row-level departmental evidence | Added §6.4.1. Stated that legacy `department_id`, department name/code, department activity status, user department membership, legacy category/subject metadata, and a department-to-workspace catalogue mapping do not alone or in combination establish row-level placement without an approved row-level assignment rule. |
| Independent row evidence | Required independently verifiable, row-specific evidence before assigning `workspace_id`; absent, ambiguous, or conflicting evidence retains the unresolved disposition and blocks affected scope. |
| Archive/custody/Tracking limits | Added §6.4.2 and strengthened Tier 2 in §6.1. Archive transfers, archive retrievals, physical custody events, and Tracking movements do not independently establish Filing workspace ownership; they support a decision only through an approved immutable event explicitly identifying the Filing workspace and permitted mapping rules. |
| Traceability | Added status-category row, consistency rows, outstanding governance questions, and implementation prerequisites so facts, approved decisions, proposals, and outstanding governance questions remain distinct. |

### 12.2 Safeguards preserved from Revision 1

Revision 2 does not weaken or remove:

- the evidence hierarchy and no-direct-copy rule;
- the positive-evidence requirement for Central Records placement;
- D9's single initial Central Records workspace;
- D12's separation of workspace, ownership metadata, and provenance;
- B1 workspace-based authorization;
- B2 exceptional-access controls;
- B3 submission and resubmission lineage;
- B6/D10 personal-file and employee access restrictions;
- D11 Tracking compatibility;
- IRR-06 status-mapping restrictions;
- IRR-07 Revision 5 Stage 2-approved direction;
- the prohibition on inventing workspaces or assigning unresolved records to satisfy `NOT NULL`;
- the existing unresolved-row dispositions;
- the reconciliation report requirements;
- all verified inspection facts recorded in Revision 1.

### 12.3 Scope control

Revision 2 is documentation-only. No new database inspection was performed. No code, model, schema, migration, seed, database write, test, workflow, frozen-specification change, implementation authorization, or Stage 3 authorization is granted.

## 13. Revision 3 change log and preserved history

### 13.1 Amendment made

| Review finding | Revision 3 amendment |
|---|---|
| Separate governance rule from actual designation | Added the Revision 3 clarification in §1, §4.6, §5, and §6.2.1. Stage 2 may approve the governance rule and evidence framework without appointing the actual mapping authority. The identity of the body or person exercising mapping authority remains unassigned until a separate formal governance designation is made and documented. |
| No invented or inferred authority | Stated that this report does not invent or assume an authority and that IRR-07's capability-grant authority does not automatically extend to IRR-08 mapping decisions. |
| Approval consequences | Stated that no department-to-workspace mapping becomes governance-approved until the actual authority is formally designated; no mapping register may be treated as approved; and no workspace mapping, seeding, or backfill may rely on an undesignated authority. |
| Governance prerequisite and Stage 3 boundary | Stated that actual designation is a governance prerequisite before mapping approval and any related implementation, and that Stage 3 remains separately authorized and is not implied by Stage 2. |
| Updated decision and prerequisite sections | Rewrote §§9–10 to distinguish Stage 2 governance-rule approval, separate actual governance designation, other Stage 2 decisions, and implementation prerequisites. |

### 13.2 Preserved Revision 2 history and safeguards

Revision 3 preserves §12 and the complete Revision 2 change log. It does not weaken or remove the evidence hierarchy, no-direct-copy rule, positive-evidence requirement for Central Records placement, D9's single initial Central Records workspace, D12's separation of workspace/ownership/provenance, B1 workspace-based authorization, B2 exceptional-access controls, B3 submission and resubmission lineage, B6/D10 personal-file and employee access restrictions, D11 Tracking compatibility, IRR-06 status-mapping restrictions, IRR-07 Revision 5 Stage 2-approved direction, unresolved-row dispositions, reconciliation report requirements, row-level evidence requirements, field rules, prohibition on inventing workspaces, or the prohibition on assigning unresolved records to satisfy `NOT NULL`.

### 13.3 Scope control

Revision 3 is documentation-only. No new database inspection was performed. No code, model, schema, migration, seed, database write, test, workflow, or frozen-specification change was made. IRR-08 remains open at Stage 1. No Stage 2 approval is granted by Revision 3. Stage 3 implementation remains unauthorized.
