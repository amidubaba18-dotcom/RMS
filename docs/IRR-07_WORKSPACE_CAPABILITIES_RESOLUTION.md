# IRR-07 Workspace Capability Catalogue and Departmental Permissions Resolution — Revised (Documentation Only)

**Status:** Revision 5 prepared after the user's fourth review. This is **Stage 1 — proposal reviewed** only. IRR-07 remains **open and pending the user's explicit Stage 2 decision-direction approval**. No part of this revision is an approved decision or an implementation authorization.  
**Type:** Documentation-only and read-only inspection. **Not implementation authorization. Not migration authorization. No code, model, schema, Alembic migration, database record, seed execution, workflow, test, or frozen-specification change made.** Revision 5 makes no new database access and reopens no settled part of the capability catalogue.  
**Date:** 2026-11-25  
**Revision:** 5 — final focused correction limited to mandatory expiry for file-scope allowances, explicit separation of technical screen access, administrative interface authority, and governance authority, and historical labelling of superseded unresolved-status statements. Revision 2, Revision 3, and Revision 4 content is retained except where superseded by §20.  
**Source review:** `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md` §5, finding IRR-07.  
**Programme:** `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md`, work package 1.  
**Related baselines (read-only):** `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3; `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`; `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`; `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`; `docs/B2_EXCEPTIONAL_ACCESS_SPECIFICATION.md`; `docs/B3_SUBMISSION_RESUBMISSION_LINEAGE_SPECIFICATION.md`; `docs/B6_PERSONAL_FILE_SELF_ACCESS_RETIREMENT_SPECIFICATION.md`; `docs/FILING_DECISIONS_REGISTER.md` D9/D10/D12/D14; `docs/PHASE1_REPORT.md`; closed Phase 1 Filing foundation.

## 1. Executive conclusion

IRR-07 cannot be closed yet. Revision 5 has been prepared as a final focused correction and reviewed at Stage 1, but the user has not given the explicit Stage 2 decision-direction approval. Stage 3 implementation authorization has not been requested or granted.

The revised position is:

1. **System Administrator conflict (E-07-13) is explicitly addressed as a proposed decision direction.** In any future authorised seed/reconciliation, `System Administrator` must not receive `filing.view` or `filing.manage` merely through the full-catalogue permission generator. It receives no Central Records or departmental workspace capabilities by default. Technical administration remains separate from records-management authorization. No administrator may grant themselves records-management access.
2. **`filing.view` has one narrow purpose:** generic Filing module entry/landing page only. Neither `filing.view` nor `filing.manage` may independently authorize access to records, workspaces, submissions, volumes, folios, documents, or custody information.
3. **`filing.manage` has no distinct justified future purpose.** The recommendation is to retire it from the future permission catalogue rather than retain a redundant universal-sounding permission. The closed Phase 1 baseline is not changed.
4. **Department Filing User governance is specified:** role creation and assignment are governed administrative actions; default capabilities are minimal; optional capabilities require explicit assignment; the role is confined to the user's own departmental workspace and never grants Central Records or cross-department access.
5. **The capability catalogue is refined:** broad `*.file.manage` capabilities are replaced with precise metadata, volume, folio, location, custody, and issuance capabilities where the operational risk or duty differs. Capabilities are not multiplied beyond those distinctions.
6. **E-07-5 remains unresolved:** seed code has 36 permissions; live database has 34 with no `filing.view` or `filing.manage`. No seed was run and no database record was changed. Reconciliation requires explicit authorization and complete role-permission matrix verification.
7. **Revision 3 addressed the five focused gaps without reopening the catalogue:** ordinary and exceptional access are separate authorization paths; `dept.file.file_into` requires an explicit file-scope allowance; departmental authority is formally designated, scoped and revocable; `Department Filing Officer` is a workspace-scoped capability-profile label rather than a new overlapping built-in role; and default capabilities require explicit audited workspace assignments.
8. **Revision 4 tightens the remaining governance details without reopening the catalogue:** exceptional access now states the full B2/D4/D5 restrictions and a fail-closed audit rule; file-scope allowances have an approval and lifecycle model; departmental authorities have separation-of-duties safeguards; capability-profile terminology is consistent; the three approval stages are explicit; and `admin.workspace_capabilities` is limited to technical screen entry rather than governance authority.
9. **Revision 5 makes three narrow corrections without reopening the catalogue:** file-scope allowances require a mandatory expiry timestamp that a review date cannot replace; §9.2 distinguishes technical screen access, administrative interface authority, and governance authority; and historical change-log status statements are labelled as historical with the current stage position preserved in §20.2.

This revision preserves all approved isolation and access-control decisions. It does not authorize implementation.

### 1.1 Three distinct approval stages

| Stage | Meaning | Current position |
|---|---|---|
| **Stage 1 — Proposal reviewed** | The user has inspected the documentation. Review alone does not approve the proposal. | Revision 5 is at this stage only. |
| **Stage 2 — Decision direction approved** | The user explicitly approves the proposal, possibly with amendments. This settles the relevant policy/design direction only. | Not reached for IRR-07. |
| **Stage 3 — Implementation separately authorized** | A separate explicit authorization identifies the implementation scope, phase, safeguards, and permitted changes. Only then may authorized implementation work begin. | Not granted. |

Stage 2 approval of IRR-07 would not grant Stage 3 authorization.

## 2. Status classification of statements

| Category | Meaning | Where used in this document |
|---|---|---|
| **Existing verified facts** | Observed from read-only file and database inspection. Not proposals. | §3 |
| **Decisions already approved** | Previously approved by the user or frozen in approved baselines. Not reopened here. | §4 |
| **Proposed decisions** | Reviewable directions from Revision 2 and focused amendments in Revisions 3, 4, and 5. **Stage 1 only; pending explicit Stage 2 approval.** | §5–§10, §15, §18–§20 |
| **Outstanding questions** | Items requiring a user decision before IRR-07 can be resolved. | §13 |
| **Implementation prerequisites** | Conditions that must be satisfied before any authorised implementation phase. | §14 |

Stage 2 approval of a proposal in a later user decision would create a decision direction only. It would not by itself authorize implementation, migration, seeding, or database writes. Stage 3 requires a separate explicit implementation authorization.

## 3. Existing verified facts

### 3.1 Files inspected

- `app/services/seed.py`
- `app/security/authorization.py`
- `app/web/routes/filing.py`
- `app/services/filing/access.py`
- `app/services/filing/__init__.py`
- `app/web/templates/filing/index.html`
- `app/web/templates/base.html`
- `app/web/routes_admin.py`
- `app/web/routes_main.py`
- `tests/test_filing_foundation.py`
- `tests/test_authorization.py`
- `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3
- `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`
- `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`
- `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`
- `docs/B2_EXCEPTIONAL_ACCESS_SPECIFICATION.md`
- `docs/B3_SUBMISSION_RESUBMISSION_LINEAGE_SPECIFICATION.md`
- `docs/B6_PERSONAL_FILE_SELF_ACCESS_RETIREMENT_SPECIFICATION.md`
- `docs/FILING_DECISIONS_REGISTER.md`
- `docs/PHASE1_REPORT.md`

### 3.2 Read-only SQL inspection results

Read-only `SELECT` and inspector calls were previously executed against `records_db_v2` using configured application read credentials. Credentials were not printed. No `INSERT`, `UPDATE`, `DELETE`, `ALTER`, `CREATE`, `DROP`, seed run, Alembic operation, restore, or test-suite execution was performed.

| Query (read-only) | Result |
|---|---|
| `SELECT VERSION()` | `8.0.46` |
| Inspector table-name check for `filing_workspaces` | `False` |
| Inspector table-name check for `workspace_access_assignments` | `False` |
| Inspector table-name check for `workspace_access_assignment_events` | `False` |
| `SELECT COUNT(*) FROM permissions` | `34` |
| `SELECT COUNT(*) FROM roles` | `5` |
| `SELECT COUNT(*) FROM users` | `3` |
| `SELECT COUNT(*) FROM record_files` | `0` |
| `SELECT r.name, COUNT(rp.permission_id) ... GROUP BY r.id` | `Auditor 10`, `Department Officer 16`, `Management 9`, `Records Officer 27`, `System Administrator 34` |
| `SELECT r.name, p.code ... WHERE p.code IN ('filing.view','filing.manage')` | **No rows** |
| `SELECT code FROM permissions WHERE code LIKE 'filing.%'` | **No rows** |
| Expected seed codes vs live codes | seed `36`, live `34`; missing from live: `filing.manage`, `filing.view`; extra in live: none |
| `SELECT name, department_scoped, default_clearance FROM roles` | `Auditor 0/4`, `Department Officer 1/2`, `Management 0/3`, `Records Officer 0/3`, `System Administrator 0/4` |
| `SELECT r.name, COUNT(u.id) FROM roles r LEFT JOIN users u ...` | `Auditor 0`, `Department Officer 1`, `Management 0`, `Records Officer 1`, `System Administrator 1` |

### 3.3 Verified application baseline

- `app/services/seed.py` defines 36 permission codes: the original 34 plus `filing.view` and `filing.manage`.
- The current seed generator gives `System Administrator` **all** codes in `PERMISSIONS`, including `filing.view` and `filing.manage`.
- The current seed matrix gives `filing.view` and `filing.manage` to `Records Officer`.
- `Department Officer`, `Management`, and `Auditor` do not receive Filing codes in the code/test baseline.
- The live database contains only 34 permissions and contains neither Filing code. This is finding **E-07-5**.
- `app/web/routes/filing.py` requires `filing.view` for `/filing`.
- `app/services/filing/access.py` provides static landing metadata only; it contains no database queries and no workspace logic. `filing.manage` is used only to set a `can_manage` display flag for a note saying no management actions are available in Phase 1.
- `tests/test_filing_foundation.py` verifies authentication, permission denial for Department Officer/Management/Auditor, generic landing content, navigation visibility, and rejection of POST requests.
- `app/security/authorization.py` uses global permissions, department scope, clearance, and ordinary `file_access_grants`. It has no workspace-capability logic.
- Current built-in roles are `System Administrator`, `Records Officer`, `Department Officer`, `Management`, and `Auditor`. There is no built-in `Department Filing User` role.
- No admin UI exists for workspace assignments. Current `/admin` routes use global `admin.*` permissions.

### 3.4 Verified frozen-design facts

- The frozen design defines `workspace_access_assignments` with `capability_code VARCHAR(80)`, one mutable current row per `(workspace_id, user_id, capability_code)`, and immutable `workspace_access_assignment_events`.
- The frozen design does not enumerate capability code values. A code catalogue is a new resolution artefact.
- The frozen design assumes exactly one active Central Records workspace.
- The frozen final permission matrix forbids cross-workspace browse/search, reciprocal access, routine System Administrator records access, and employee RMS accounts.
- B1 makes `workspace_id` the primary authorization boundary and forbids using `owning_department_id` or `originating_department_id` for access.
- B2 separates exceptional access from ordinary RBAC, ordinary grants, and workspace capabilities.
- B3 makes controlled submission the only department-to-CR boundary and forbids submission from granting CR access.
- B6 retires personal-file subject self-access and requires grant-evidence preservation.

## 4. Decisions already approved relevant to IRR-07

| Source | Approved decision/rule | Effect on this revision |
|---|---|---|
| IRR-01-P | Approved decisions and frozen B-specs take precedence over stale wording. | Frozen B1/B2/B3/B6 and D-register control this proposal. |
| IRR-02-P | CR files have `owning_department_id IS NULL`; origin is descriptive only. | Capabilities must not be derived from origin metadata. |
| IRR-03-P | B2 D4/D5 model controls exceptional access. | Exceptional access is not a workspace capability. |
| IRR-04-P | Canonical `file_reference VARCHAR(80)`. | No reference-width change proposed. |
| IRR-05-P | Exact key verification before FK implementation. | No schema/DDL proposed here. |
| IRR-06-P | Conservative status-mapping direction approved with conditions. | No status conversion or workflow proposed here. |
| D9 | Exactly one active Central Records workspace initially. | Seed strategy assumes one active CR workspace. |
| D10 | Personal-file subjects are metadata, not RMS users; external refs never grant auth. | No subject self-access capability proposed. |
| D12 | Submission to CR gives no departmental access to CR files. | No reciprocal capability proposed. |
| D14 | Pre-receipt withdrawal is terminal and custody-sensitive. | `dept.submission.withdraw_own` is optional and conditional. |
| B1 | Workspace is the primary security boundary. | Workspace capabilities govern operational access. |
| B2 | Exceptional access is independent, time-bound, and non-routine. | SA and admin roles cannot bypass B2/D4/D5. |
| B3 | Submission lineage and custody are immutable and reset on resubmission. | Submission capabilities do not grant CR access or carry custody forward. |
| B6 | Personal-file subject self-access retired. | Employees and subjects receive no RMS self-service capability. |
| Phase 1 closure | `/filing` foundation is closed with generic landing page and tests. | Phase 1 code/tests/templates are not modified. |

## 5. Proposed global Filing permission boundaries — pending Stage 2 approval

**Proposal IRR-07-C1:** Separate global permissions, workspace capabilities, and exceptional access into distinct authorization layers.

| Layer | Examples | Purpose | Scope |
|---|---|---|---|
| Module/global permission | `filing.view`; previously also `filing.manage` | Generic module entry only. | User/role-wide, but **not** data authority. |
| Workspace capability | Proposed `cr.*` / `dept.*` codes in §7 | Operational Filing authority inside one workspace. | One `(workspace_id, user_id, capability_code)` assignment. |
| Exceptional access | B2/D4/D5 grants | Narrow, time-bound exception after ordinary access denial. | Specific resource/action; never workspace-wide. |

### 5.1 Exact boundary of `filing.view`

**Proposal IRR-07-C2 (pending Stage 2 approval):**

- `filing.view` provides access only to the generic Filing module entry/landing page.
- It does not authorize viewing or changing any record, workspace, submission, volume, folio, document, physical location, custody record, issuance, or archive item.
- It must never be used as a substitute for an active workspace capability.
- It must remain compatible with the closed Phase 1 landing page and tests.

### 5.2 Exact boundary of `filing.manage`

**Proposal IRR-07-C3 (pending Stage 2 approval):**

- `filing.manage` must not bypass workspace isolation.
- It must not act as a universal records-management permission.
- It must not independently authorize any operational Filing action.
- In the closed Phase 1 baseline it remains only a display flag with no actions.
- In future phases, operational authority must come from workspace capabilities.

### 5.3 Recommendation to retire `filing.manage`

**Proposal IRR-07-C4 (pending Stage 2 approval):** Retire `filing.manage` from the future permission catalogue because it has no distinct justified purpose beyond the Phase 1 placeholder. Retain it in the closed Phase 1 code/test baseline unchanged; removal would require a separate authorised phase.

If the user decides to retain `filing.manage` temporarily, it must be treated as a deprecated module-entry flag only, never as data authority.

### 5.4 Deny rule for all future Filing data endpoints

```text
DENY by default.

ORDINARY ACCESS PATH — ALLOW only when all apply:
  authenticated active session
  AND required module entry permission where still applicable
  AND active workspace capability for the resource's workspace
  AND resource resolved from workspace-scoped query (IDOR-safe)
  AND classification/clearance rule
  AND any applicable resource-level scope allowance
  AND no conflicting active restriction
  AND the action is audited where audit is required

EXCEPTIONAL ACCESS PATH — evaluated separately, not as an add-on:
  authenticated active session
  AND valid, active, unexpired B2/D4/D5 exceptional grant
  AND independent approval by the designated, eligible authoriser
  AND no requester self-approval and no System Administrator self-authorisation
  AND grant covers the exact resource and requested action
  AND resource-level scope is exact
  AND the maximum four-hour default duration is not exceeded
  AND any extension requires fresh approval before it takes effect
  AND automatic expiry and revocation rules are satisfied
  AND download, where applicable, has separate approval
  AND metadata/view access is not treated as download permission
  AND prohibited operations remain denied, including editing, deletion,
      classification changes, ownership changes, permission changes, and bulk export
  AND all grant restrictions are enforced for every protected request,
      not merely when the grant is initially issued
  AND independent approval evidence exists
  AND the required approval evidence and required audit event can be durably recorded
```

**Fail-closed audit rule:** If required approval evidence or the required audit event cannot be durably recorded, the exceptional action must be denied. The action must not proceed on the assumption that an audit record can be written later.

The two paths are independent. Exceptional access is considered when ordinary authorization is absent or denied, but it does not require a workspace capability and must never create, imply, or extend ordinary workspace access or general workspace access. Conversely, an ordinary workspace capability never creates exceptional access. Neither global Filing permission independently satisfies either path. No new exceptional-access permission is created by this clarification.

## 6. Proposed System Administrator boundary — E-07-13 resolution direction — pending Stage 2 approval

**Proposal IRR-07-C5 (pending Stage 2 approval; resolves E-07-13 as a direction only):**

1. `System Administrator` must not receive `filing.view` or `filing.manage` merely because the seed generator grants all permission codes.
2. A future authorised seed/reconciliation must handle Filing module permissions through an explicit allow-list, not the generic full-catalogue generator.
3. `System Administrator` receives no Central Records or departmental workspace capabilities by default.
4. Technical administration remains separate from records-management authorization.
5. System Administrator may administer technical configuration only within separately authorised boundaries.
6. System Administrator may request exceptional access only through the B2/D4/D5 workflow and must never self-authorise.
7. No administrator may grant themselves records-management access, workspace capability, or exceptional access.

This is a proposed resolution of E-07-13 only. It does not change `app/services/seed.py`, live permissions, tests, or role links. E-07-13 can be closed only after the user approves this direction and a separately authorised reconciliation verifies the outcome.

## 7. Proposed refined capability catalogue — pending Stage 2 approval

### 7.1 Separation-of-duties assessment

The earlier catalogue used broad capabilities such as `cr.file.manage` and `dept.file.manage`. Those were reviewed against D1/D2, D6, D8, D13, B1, B2, B3, and the frozen design.

| Function group | Earlier treatment | Revised proposal | Rationale |
|---|---|---|---|
| File metadata | Combined in `*.file.manage` | Separate `*.file.metadata.manage` | Descriptive metadata is a different duty from structural and physical operations. |
| Volume management | Combined in `*.file.manage` | Separate `*.volume.manage` | Volume opening/capacity is structural and configuration-sensitive under D1/D2; must not be bundled with routine metadata edits. |
| Folio operations | Combined in `*.file.manage` | Separate `*.folio.manage` | Folio assignment/move is per-document, concurrency-sensitive, and history-bearing under D2/D13. |
| Physical location | Combined in `*.file.manage` | Separate `*.location.manage` | Physical location is distinct from electronic filing and physical custody under D6/D13. |
| Custody handover/receipt/return | Already separate | Keep separate | Custody crosses workflow boundaries and requires immutable evidence under B3/D6/D14. |
| Issuance | Already separate | Keep separate | Issuance has its own lifecycle and exception rules under D8/IRR-14. |
| Submission decision | Separate | Keep grouped as `cr.submission.decide` | Accept/reject/return/cancel/withdraw are alternative outcomes of one CR governance decision; splitting them would multiply capabilities without improving safety. |

The final proposal splits only where duty, evidence, or lifecycle risk differs. It does not create one capability per UI action.

### 7.2 Final Central Records capabilities

These supersede the earlier `cr.file.manage` proposal.

| Proposed code | Purpose | Intended role |
|---|---|---|
| `cr.workspace.view` | View CR workspace queues and structure metadata. | Records Officer only. |
| `cr.file.create` | Create a CR record file only as part of an accepted submission transaction. | Records Officer only. |
| `cr.file.metadata.manage` | Manage CR file descriptive metadata. | Records Officer only. |
| `cr.volume.manage` | Open/configure volumes under approved D1/D2 rules. | Records Officer only. |
| `cr.folio.manage` | Assign/move folios under approved D2/D13 rules. | Records Officer only. |
| `cr.location.manage` | Record physical location updates within CR. | Records Officer only. |
| `cr.submission.receive` | Record administrative receipt. | Records Officer only. |
| `cr.submission.review` | Review a submission in the active CR workspace. | Records Officer only. |
| `cr.submission.decide` | Accept, reject, return for correction, cancel, or withdraw under the B3 transition matrix. | Records Officer only. |
| `cr.custody.receive` | Record CR receipt of a physical original. | Records Officer only. |
| `cr.custody.return` | Record return or custody resolution of a physical original. | Records Officer only. |
| `cr.issuance.manage` | Issue/receive physical files within the CR workspace. | Records Officer only. |

### 7.3 Final departmental capabilities

These supersede the earlier `dept.file.manage` proposal. The capability codes themselves are unchanged from Revision 2; Revisions 3, 4, and 5 only clarify interpretation, governance, and enforcement.

"Default" means the standard assignment set that must be explicitly provisioned as audited workspace capability assignments for the relevant workspace-scoped capability profile. It does not mean automatic role/profile inheritance. If the assignment or its required immutable event is absent, inactive, or inconsistent, access is denied.

`Department Filing Officer` and `Department Filing User` are proposed workspace-scoped capability profiles. Neither label independently grants access; see §8.1.

| Proposed code | Purpose | Department Filing Officer workspace-scoped capability profile | Department Filing User workspace-scoped capability profile |
|---|---|---|---|
| `dept.workspace.view` | View assigned departmental workspace. | Default | Default |
| `dept.structure.manage` | Create/manage departmental filing structure. | Default | No |
| `dept.file.create` | Create files in own departmental workspace. | Default | No |
| `dept.file.metadata.manage` | Manage metadata of departmental files. | Default | No |
| `dept.volume.manage` | Open/configure departmental volumes. | Default | No |
| `dept.folio.manage` | Assign/move folios in departmental files. | Default | No |
| `dept.location.manage` | Record physical location updates in own department. | Default | No |
| `dept.file.file_into` | File documents into authorised existing own-department files; requires explicit file-scope allowance under §8.2.1. | Default, subject to §8.2.1 file scope | Default, limited to authorised files and subject to §8.2.1 file scope |
| `dept.submission.create` | Create a controlled submission to the active CR workspace. | Default | Explicit assignment only |
| `dept.submission.view_own` | View status/acknowledgement/projection for own submissions. | Default | Explicit assignment only |
| `dept.submission.withdraw_own` | Withdraw pre-receipt submissions under D14 where custody is resolved. | Conditional | Explicit assignment only |
| `dept.custody.handover` | Record physical handover/return for departmental originals. | Default | Explicit assignment only |
| `dept.issuance.manage` | Issue/receive physical files in own department. | Default | Explicit assignment only |

### 7.4 Explicitly excluded capability types

**Proposal IRR-07-C6 (pending Stage 2 approval):** The following must not be represented as workspace capabilities:

| Excluded type | Control |
|---|---|
| Cross-workspace browsing | Forbidden by frozen permission matrix; no capability code exists for it. |
| Bulk or unrestricted export | Forbidden by D5/B2; no capability code exists for it. |
| Exceptional access | Separate B2/D4/D5 request/grant/event path only. |
| Personal-file subject self-access | Forbidden by B6/D10; no subject or employee capability. |
| Reciprocal CR access from departmental submission | Forbidden by D12/B3; no `dept.*` capability grants CR access. |
| Access from `owning_department_id` or `originating_department_id` | Forbidden by B1 INV-B1-5. |
| System Administrator routine records access | Forbidden by frozen matrix and E-07-13 direction. |

## 8. Proposed workspace-scoped capability profiles and departmental governance — pending Stage 2 approval

### 8.1 Role creation and assignment

**Proposal IRR-07-C7 (pending Stage 2 approval):**

| Aspect | Proposed rule |
|---|---|
| Role-name relationship | `Department Officer` remains the existing built-in global role. `Department Filing Officer` is a proposed workspace-scoped capability profile label, not a new built-in global role and not a separate overlapping role; it describes the standard `dept.*` capability grouping assigned to an authorised user in their own departmental workspace. `Department Filing User` is the proposed limited operational workspace-scoped capability profile, subject to the approved governance and implementation design. |
| Capability profiles do not grant access | Neither the `Department Filing Officer` nor the `Department Filing User` label independently grants access. Every effective capability requires an explicit active workspace assignment for `(workspace_id, user_id, capability_code)` and its required immutable assignment event. |
| Role definition/creation | Governance-approved administrative action under role administration. Not created by an employee and not created by System Administrator alone. |
| Formal designation of departmental authority | A departmental authority must be formally designated by the Records Management Governance Authority, or its delegated governance body, and recorded with approval reference, department scope, permitted capability scope, effective date, and end/review date. This is a governance action, not an application self-service action. |
| Department Officer status | A `Department Officer` does **not** automatically qualify as a departmental authority and does not automatically receive unrestricted capability-granting power. |
| Multiple authorities | A department may nominate multiple authorities only if governance approves each designation. Each authority is scoped to the same department and an explicit capability set; no authority is unrestricted by default. |
| Nomination and approval | The department may nominate candidates, but nomination alone grants no authority. The Designating Governance Authority approves the nomination before any grant/revoke action is valid. |
| Authority self-designation prohibited | A designated departmental authority cannot approve their own designation, additional authority, or change of scope. Independent governance approval is required. |
| No self-grant or self-approval | A designated authority cannot grant themselves capabilities or file-scope allowances. A requester cannot approve their own capability or allowance request. |
| Conflict or unavailable authority | Where an authority is conflicted, unavailable, or is the requester or recipient, approval must be routed to another eligible authority under the governance framework. |
| Independent governance evidence | Any authority designation, change, suspension, or revocation requires the prescribed independent governance approval and immutable evidence. |
| Authority change or departure | On change, departure, or loss of eligibility, the designation is revoked in an audited transaction; the former authority can no longer grant or revoke. Grants made by that authority are flagged for review and re-attestation under a successor. History is preserved and no authority or capability silently transfers. |
| Scope of authority | A designated departmental authority may grant/revoke only approved `dept.*` capabilities and approved exact file-scope allowances for users in that authority's own department and active departmental workspace. No `cr.*`, cross-department, exceptional-access, employee/subject, or self-access capability may be granted. |
| User assignment to capability profile | Assignment to the `Department Filing User` or `Department Filing Officer` workspace-scoped capability profile is performed only by an authorised administrator or a formally designated departmental authority under governance policy. No self-assignment and no grant to colleagues outside the approved scope. |
| System Administrator boundary | May administer technical configuration only; may not use administrator permissions to grant themselves or others records-management authority outside approved governance, replace the designated governance authority, or bypass the approval process. |
| Department restriction | User's department must match the assigned departmental workspace's `department_id`. Mismatch denies access. |
| Workspace restriction | Assignment is valid only for the user's own active departmental workspace. No CR workspace and no other department. |
| Source of restriction | Derived from authorised user/workspace assignment, never from legacy `department_id`, `owning_department_id`, or `originating_department_id`. |

### 8.2 Standard assignments for workspace-scoped capability profiles

"Default" remains a provisioning standard, not automatic authority. `Department Filing Officer` and `Department Filing User` are workspace-scoped capability profiles; neither profile label independently grants access. Every default capability must be created as an individual workspace capability assignment for `(workspace_id, user_id, capability_code)` in the same audited transaction that assigns the user to the profile, with an immutable assignment event. Role or profile membership alone never grants access.

Standard assignment set for the `Department Filing User` workspace-scoped capability profile:

- `dept.workspace.view`
- `dept.file.file_into`, subject to the file-level scope mechanism in §8.2.1.

Standard assignment set for the `Department Filing Officer` workspace-scoped capability profile (not a new built-in global role):

- the approved `dept.*` capabilities marked "Default" in §7.3, each created as an explicit audited workspace assignment.

#### 8.2.1 File-level scope for `dept.file.file_into`

The workspace assignment key `(workspace_id, user_id, capability_code)` identifies a capability in a workspace but does not identify an individual file. Therefore `dept.file.file_into` must not be interpreted as authority to file into every file in the workspace. The file-scope allowance is a narrow, action-specific control distinct from the workspace capability assignment and from B2 exceptional access. It is not an ordinary `file_access_grants` record.

Minimum proposed enforcement rule:

```text
ALLOW dept.file.file_into only when:
  the target file is in the user's own active departmental workspace
  AND an active dept.file.file_into workspace capability exists for that workspace
  AND an active resource-scoped allowance exists for that exact user,
      that exact file, that exact workspace, and that exact action
  AND the allowance has a mandatory expiry timestamp that has not passed
  AND any separate review date has not replaced or extended that expiry
  AND the allowance is in the same workspace as the file
  AND the allowance was approved by an eligible authority under the approved
      departmental governance model, with no requester self-approval
  AND the current workspace, active status, lifecycle state, classification/
      clearance, and filing eligibility checks pass at the time of the filing action
  AND the required approval and audit evidence can be durably recorded
  AND the action is audited
DENY otherwise, including where no file-scope allowance exists or any required evidence cannot be recorded.
```

| Lifecycle element | Proposed rule |
|---|---|
| Approval | The allowance must be approved by an eligible authority under the approved departmental governance model. Nomination alone is insufficient. |
| No self-grant | The recipient cannot approve or grant their own allowance. A person who requests an allowance cannot approve that same request. |
| Exact scope | Bind the allowance to the exact user, exact file, exact workspace, and `file_into` action. No wildcard, bulk, or workspace-wide scope is permitted. |
| Duration and expiry | Every allowance must have a mandatory expiry timestamp. A review date may be recorded separately, but it must not replace, defer, or extend expiry. Once the expiry timestamp is reached, the allowance must automatically become ineffective and deny `dept.file.file_into` without requiring a separate revocation action or completed review. No arbitrary duration is invented here. |
| Revocation | Revocation must be audited and take effect immediately; no cache may extend authority. |
| Role/workspace changes | Revoke or suspend the allowance when the user's role, departmental authority, workspace assignment, or eligibility changes. No silent transfer to another user is permitted. |
| Revalidation | At the time of each filing action, recheck the file's current workspace, active status, lifecycle state, classification/clearance, and filing eligibility. An allowance must not override a file that is closed, archived, transferred, or otherwise ineligible. |
| Audit | Preserve grant, approval, use, and revocation evidence. If required authorization or audit evidence cannot be recorded, deny the protected filing action. |

The minimum logical scope record must bind an assignment/user to `resource_type = record_file`, `resource_id`, exact workspace, `action = file_into`, active status, mandatory expiry timestamp, optional review date, grant actor, approver, approval reference, timestamp, reason, revocation actor/time/reason where applicable, and immutable grant/approval/use/revoke events. Exact storage, keys, FKs, and guards are implementation-time design subject to IRR-09 and separate authorization; no DDL is proposed here.

No wildcard, whole-workspace, or bulk file-scope allowance is permitted. Cross-department and Central Records files are always denied. Existing ordinary `file_access_grants` must not be repurposed as this file-scope mechanism or as B2 exceptional access without a separate approved design and evidence-preserving migration review.

### 8.3 Optional capabilities requiring explicit assignment

Each requires a separate audited workspace capability assignment; profile membership alone never grants them:

- `dept.submission.create`
- `dept.submission.view_own`
- `dept.submission.withdraw_own`
- `dept.custody.handover`
- `dept.issuance.manage`

Never available under the `Department Filing User` workspace-scoped capability profile:

- any `cr.*` capability;
- any other department's `dept.*` capability;
- `dept.structure.manage`, `dept.file.create`, `dept.file.metadata.manage`, `dept.volume.manage`, `dept.folio.manage`, or `dept.location.manage`;
- exceptional access;
- personal-file subject self-access.

### 8.4 Revocation and role changes

All role/capability changes must be audited:

1. Revoke the role link or capability assignment in an audited transaction.
2. Append the corresponding assignment event with actor, timestamp, reason, and approval reference where applicable.
3. Deny access immediately on revocation; no cache may extend authority.
4. Record a change from the `Department Filing User` workspace-scoped capability profile to another profile/role as an explicit governance action; re-evaluate and re-grant capabilities rather than silently inheriting them.
5. Preserve prior grant/revocation evidence; do not delete history.
6. Do not create a personal-file self-access path during remediation.
7. Revoke or suspend related `dept.file.file_into` file-scope allowances when the user's role, departmental authority, workspace assignment, or eligibility changes; no silent transfer to another user.

## 9. Proposed assignment lifecycle and admin/UI contract — pending Stage 2 approval

### 9.1 Assignment lifecycle

| Action | Proposed rule |
|---|---|
| Grant | Insert one active assignment for `(workspace_id, user_id, capability_code)` and append a `granted` event in the same transaction. |
| Revoke | Set `is_active=0`, record `revoked_at`, `revoked_by_user_id`, reason, and append `revoked` event in the same transaction. |
| Reactivate / re-grant | Reactivate the same natural-key row with new grant actor/time and append `reactivated`. Do not create a duplicate row. |
| Capability change | Revoke old capability and grant/reactivate new capability in the same audited transaction; no in-place capability-code mutation after history exists. |
| Scoped file allowance | Grant/revoke only through an explicit audited resource-scope record linked to the user/capability, with approval by an eligible authority, exact user/file/workspace/action scope, mandatory expiry timestamp that a review date cannot replace, immediate audited revocation, revalidation at use, and audit-failure denial; missing, expired, or ambiguous scope denies the `dept.file.file_into` action. |
| Departmental authority event | Designation, change, suspension, and revocation of a departmental authority are recorded as governance events with actor, reason, approval reference, and effective time; no silent transfer. |
| Inactive workspace | Routine grant/reactivate denied; historical-read exception only if separately approved under B1/B2 governance. |
| Assignment events | Append-only; UPDATE/DELETE blocked; event workspace/user must match assignment by composite key. |
| Deny on ambiguity | Duplicate, inactive, expired, conflicting, or unresolved assignment state denies access. |

### 9.2 Admin/UI contract

A future authorised UI must preserve three distinct authority layers:

| Layer | Meaning | Limit |
|---|---|---|
| Technical permission to enter the administration screen | The proposed `admin.workspace_capabilities` screen-entry permission only permits entry to the interface. | It is not governance authority and does not itself permit any grant, revocation, approval, or records-management capability assignment. |
| Administrative authority to operate the assignment interface | A separately authorised, scoped ability to use the interface after governance requirements are satisfied. | It does not confer governance authority and does not permit approval of a capability, file-scope allowance, or records-management grant. |
| Governance authority to approve and grant records-management capabilities | The formal Records Management Governance Authority, its delegated governance body, or a formally designated departmental authority under §8.1. | It cannot be derived from technical screen access or interface operation. System Administrator must remain excluded from records-management grants regardless of technical privileges. |

A future authorised UI must:

1. Provide a dedicated workspace-capability administration section, separate from generic role/permission editing.
2. Gate the section with a proposed technical screen-entry permission, provisionally `admin.workspace_capabilities` — proposal only, not currently seeded. This permission is not governance authority and does not itself confer the right to grant, revoke, approve, or administer records-management capabilities.
3. Keep the three authority layers distinct; possession of technical screen entry or administrative interface authority must never independently confer governance authority.
4. Require the applicable governance authority's approval and grant action for every records-management capability, workspace assignment, and file-scope allowance, even where a user can enter or operate the administration screen.
5. Prevent any administrator, including System Administrator, from approving their own access or granting themselves records-management capabilities, workspace capabilities, file-scope allowances, or exceptional access.
6. Prevent System Administrator from using technical administrator privileges to bypass governance, create departmental authority, grant `cr.*`, grant cross-department access, or grant exceptional access.
7. Limit departmental administrators to their formally designated department and approved `dept.*` scope.
8. Restrict Central Records capability administration to the separately approved governance and Records Officer arrangements.
9. Prevent assignment to inactive workspaces by default.
10. Prevent assignment to employees or personal-file subjects.
11. Prevent cross-workspace assignment from a departmental screen.
12. Prevent CR capability assignment from a departmental screen.
13. Prevent creation of cross-workspace browse, bulk export, exceptional access, or self-access capabilities.
14. Write immutable assignment events and audit log entries in the same transaction.
15. Audit all grants, revocations, approvals, and attempted out-of-scope actions with the appropriate evidence; failure to record required approval or audit evidence must deny the protected administrative action.
16. Show effective workspace, workspace type, active status, and capability source, but never treat provenance metadata as authority.
17. Provide a separate governance screen for designating, changing, and revoking departmental authorities; no Department Officer self-service authority.
18. Provide file-scope grant/revoke controls for `dept.file.file_into` that require exact file selection, eligible approval, a mandatory expiry timestamp, any optional review date, automatic expiry enforcement, and forbid wildcard or workspace-wide scope.
19. Not create a new global administrator role or additional permissions as part of this documentation revision.

## 10. Proposed seed strategy — pending Stage 2 approval, no write authorised

### 10.1 Phase 1 boundary

- Do not edit closed Phase 1 Filing foundation code, tests, routes, templates, or landing-page behaviour.
- Do not add workspace data to `/filing`.
- Do not run seed against `records_db_v2`.

### 10.2 E-07-5 — unresolved live permission drift

E-07-5 remains open and unresolved:

- `app/services/seed.py` defines 36 permission codes.
- Live `records_db_v2.permissions` has 34 codes.
- `filing.view` and `filing.manage` are absent from the live database.
- No live role is linked to either Filing code.
- No seed, permission update, or database write was performed in this review.

Any future reconciliation must be explicitly authorised and must:

1. Decide the final future Filing permission catalogue, including whether `filing.manage` is retired.
2. Insert/reconcile only the approved Filing permission codes.
3. Exclude `System Administrator` from Filing codes under E-07-13/C5.
4. Link `filing.view` only to the roles approved for the generic module entry.
5. Avoid the generic full-catalogue generator for Filing codes.
6. Verify the complete role-permission matrix for all five current roles and any future `Department Filing User` role.
7. Produce a reconciliation report and audit evidence.
8. Use backup/restore readiness before any write.

### 10.3 Future workspace seed

When workspace tables are eventually authorised:

1. Seed exactly one active Central Records workspace under D9.
2. Seed departmental workspaces only from the approved IRR-08 mapping. No workspace may be invented to satisfy `NOT NULL`.
3. Seed capability codes as controlled reference data only if a registry is separately approved; otherwise keep codes documentation-controlled in assignments.
4. Do not seed departmental users into Central Records.
5. Do not seed Records Officers into departmental workspaces.
6. Do not seed Management, Auditor, employees, or subjects into workspace capabilities.
7. Do not seed System Administrator routine records capabilities.
8. Keep seeding idempotent and audited.

## 11. Required tests before any future implementation — proposal

1. Module entry tests: `filing.view` grants only the generic landing page and no data access.
2. Global permission-negative tests: neither `filing.view` nor any retained `filing.manage` flag permits records, workspace, submission, volume, folio, document, custody, or issuance access by itself.
3. E-07-13 tests: System Administrator has no `filing.view`, no `filing.manage`, and no workspace capability by default.
4. Seed/live drift regression: seed code catalogue and live database catalogue agree after authorised reconciliation; complete role matrix verified.
5. Role matrix tests: intended exact codes for all roles; future `Department Filing User` has minimal defaults only.
6. Department restriction tests: user department must match workspace department; other departments and CR denied.
7. Workspace assignment tests: one active assignment per `(workspace_id, user_id, capability_code)`.
8. Grant/revoke/reactivate tests: events appended in the same transaction; no duplicate rows; no in-place capability mutation.
9. IDOR/cross-workspace tests: resource fetch resolves workspace and denies foreign workspace IDs.
10. Separation-of-duty tests: metadata, volume, folio, location, custody, and issuance capabilities do not imply one another.
11. Submission boundary tests: departmental submission does not grant CR access or reciprocal access.
12. B2 separation tests: no workspace capability grants exceptional access; no self-authorisation.
13. B6 tests: subject-self access denied in views, downloads, dashboard counts, search/listing, exports, and future endpoints.
14. Management/Auditor tests: no workspace capability and no record click-through pending IRR-16.
15. Event immutability tests: UPDATE/DELETE of assignment events rejected.
16. Tracking/Archive regression tests: no change to Tracking routes/schema/references or archive FK chains.
17. Ordinary-versus-exceptional path tests: B2 grant works without a workspace capability; workspace capability never grants exceptional access; the two paths do not combine into one condition.
18. B2/D4/D5 per-request restriction tests: independent authoriser, no self-approval, exact resource/action, maximum four-hour default duration, fresh extension approval, automatic expiry/revocation, separate download approval, no metadata-to-download implication, prohibited operations, and all restrictions enforced on every protected request.
19. Fail-closed audit tests: exceptional action is denied when approval evidence or the required audit event cannot be durably recorded; no deferred audit write is accepted.
20. File-scope tests for `dept.file.file_into`: exact authorised file allowed; another file in the same workspace denied; missing, expired, wildcard, or workspace-wide scope denied; CR and cross-department files denied.
21. File-scope lifecycle tests: eligible approval required; no requester self-approval; immediate audited revocation; revoke/suspend on role, authority, workspace, or eligibility change; no silent transfer; revalidation of workspace, status, lifecycle state, classification/clearance, and filing eligibility at use; audit-failure denial.
22. Departmental authority tests: Department Officer does not automatically grant authority; only a formally designated authority may grant; nomination alone grants nothing; multiple authorities are separately scoped; self-designation, self-grant, and out-of-scope colleague grants are denied; conflicted or unavailable authorities route to another eligible authority.
23. Authority change/departure tests: former authority immediately loses grant power; grants made by that authority are flagged for review; history is preserved; no silent inheritance to a successor; independent governance evidence required.
24. Explicit default-assignment tests: profile membership alone grants nothing; every default capability requires an active assignment and immutable event; missing event denies access.
25. Administration-permission tests: `admin.workspace_capabilities` screen entry alone grants no authority; only scoped authorised actors can grant/revoke; System Administrator cannot bypass governance or grant `cr.*`, cross-department access, exceptional access, or departmental authority; out-of-scope attempts and missing approval/audit evidence deny.
26. Mandatory-expiry tests: an allowance without an expiry timestamp is denied; an expired allowance is denied automatically; a review date alone does not keep, extend, or revive an allowance.

## 12. Evidence and consistency checks

| Source | Check result |
|---|---|
| Frozen Filing Technical Design Package v2.5.3 | Revised capability model uses `capability_code VARCHAR(80)`, composite FKs, one mutable assignment row, immutable events, and frozen permission matrix. No frozen text changed. |
| B1 Workspace Ownership Specification | `workspace_id` remains primary boundary; capabilities derive only from workspace assignments; ownership/origin metadata never grants access; inactive-workspace rules retained. |
| B2 Exceptional Access Specification | Exceptional access remains separate, resource-scoped, time-bound, independently authorised, and never routine; no capability grants exceptional access. D4/D5 restrictions are preserved on every protected request. |
| B3 Submission/Resubmission Lineage Specification | Submission is the only department-to-CR boundary; no reciprocal access; custody reset and immutable lineage remain outside capability authority. |
| B6 Personal File Self-Access Retirement Specification | No subject self-access, no employee RMS account; role/capability remediation preserves evidence. |
| D9 | One active Central Records workspace retained in seed strategy. |
| D10 | Personal-file subjects remain metadata; external references never grant authentication or authorization. |
| D12 | Originating department metadata never grants access or places a file in a workspace. |
| D14 | Withdrawal capability is optional, conditional, custody-sensitive, and never fabricates receipt. |
| Closed Phase 1 report and tests | Generic `/filing` landing page, permission boundary, no record data, no POST actions, and navigation visibility remain unchanged. |
| B2 Exceptional Access Specification (Revisions 3–4 clarification) | Ordinary and exceptional access are independent paths. Exceptional access requires exact resource/action, independent eligible approval, no self-approval, maximum four-hour default duration, fresh extension approval, automatic expiry/revocation, separate download approval where applicable, prohibited-operation denial, per-request enforcement, and fail-closed audit evidence. It never creates a workspace capability. |
| File-level scope proposal | `dept.file.file_into` requires a distinct exact file-scope allowance with eligible approval, no self-grant, a mandatory expiry timestamp that a review date cannot replace, immediate audited revocation, role/workspace-change handling, revalidation at use, and audit-failure denial; no wildcard or workspace-wide scope; legacy `file_access_grants` are not repurposed without a separate approved design. |
| Departmental authority governance | Authority is formally designated, scoped, revocable, and audited; Department Officer does not automatically qualify; `Department Filing Officer` is a workspace-scoped capability-profile label, not a new overlapping built-in role; self-designation, self-grant, and requester self-approval are prohibited and conflicts route to another eligible authority. |
| `admin.workspace_capabilities` governance | Technical screen entry, administrative interface authority, and governance authority are distinct. The proposed permission is technical screen entry only; interface authority does not confer governance authority; System Administrator remains excluded from records-management grants regardless of technical privileges; departmental designation, Records Officer arrangements, and B2 approval requirements cannot be bypassed. |

No proposed amendment weakens Departmental/Central Records isolation, B2 controls, B3 lineage/custody, or B6 retirement and grant-evidence preservation.

## 13. Outstanding questions

These are Stage 1 proposals that have been reviewed. Explicit Stage 2 approval is required before any item becomes an approved decision direction. Stage 3 implementation authorization is separate and has not been requested or granted.

The following require explicit Stage 2 decisions before IRR-07 can be resolved:

1. Approve or amend the separate ordinary and exceptional authorization paths in §5.4, including the B2/D4/D5 restrictions, independent eligible approval, no self-approval, maximum four-hour default duration, fresh extension approval, separate download approval, prohibited operations, and per-request enforcement.
2. Approve or amend the fail-closed audit rule in §5.4, including denial where required approval evidence or the required audit event cannot be durably recorded.
3. Approve or amend the file-scope mechanism for `dept.file.file_into` in §8.2.1, including approval, no self-grant, exact scope, mandatory expiry timestamp that a review date cannot replace, automatic expiry denial, immediate revocation, role/workspace-change handling, revalidation at use, audit-failure denial, and the rule that legacy `file_access_grants` are not repurposed without a separate approved design.
4. Approve or amend formal departmental authority designation, multiple-authority limits, and change/departure handling in §8.1.
5. Approve or amend departmental-authority separation of duties in §8.1, including no self-designation, no self-grant, no requester self-approval, conflict routing, and independent governance evidence.
6. Approve or amend the `Department Officer` versus `Department Filing Officer` relationship and consistent workspace-scoped capability-profile terminology in §7.3 and §8.1.
7. Approve or amend explicit audited assignment of all default capabilities in §7.3 and §8.2.
8. Approve or amend the E-07-13 direction excluding `System Administrator` from Filing codes and workspace capabilities by default.
9. Approve or amend the exact boundary of `filing.view`.
10. Decide whether to retire `filing.manage` from the future catalogue as recommended, or retain it as a deprecated non-authoritative flag.
11. Approve the standard and optional capability sets for the `Department Filing User` workspace-scoped capability profile.
12. Approve the refined `cr.*`/`dept.*` capability catalogue and the split between metadata, volume, folio, location, custody, and issuance.
13. Approve the future E-07-5 reconciliation approach, including complete role-permission matrix verification.
14. Confirm that no future capability registry table is desired unless separately proposed.
15. Confirm that Management/Auditor visibility remains non-click-through pending IRR-16.
16. Approve or amend the governance of `admin.workspace_capabilities` in §9.2 so technical screen entry and administrative interface authority remain distinct from governance authority, do not bypass departmental designation, Records Officer arrangements, or B2 approval requirements, and never enable System Administrator records-management grants.
17. Confirm the three-stage distinction in §1.1: proposal reviewed, decision direction approved, and implementation separately authorized.

## 14. Implementation prerequisites

Even if this revision receives Stage 2 approval, implementation remains blocked until:

1. IRR-07 receives explicit Stage 2 approval as a decision direction.
2. E-07-5 reconciliation is separately authorised and verified.
3. IRR-08 department-to-workspace mapping is approved.
4. IRR-09 guard/trigger design is approved.
5. IRR-10 B2 authoriser governance is approved.
6. IRR-12/B6 remediation and IRR-24 grant-evidence preservation are approved.
7. IRR-16 departmental outcome projection/no-click-through contract is approved.
8. Exact DDL, keys, composite FKs, and trigger behaviour are reviewed on a backup copy.
9. Backup/restore readiness is re-confirmed.
10. Required security, IDOR, cross-workspace, and regression tests are defined and approved.
11. A specific implementation phase is explicitly authorized under Stage 3, identifying scope, safeguards, and permitted changes.

## 15. Evidence findings and unresolved risks

| ID | Finding / risk | Status | Required handling |
|---|---|---|---|
| E-07-1 | Live `records_db_v2` has no `filing_workspaces` table. | Open | Requires separately authorised schema work. |
| E-07-2 | Live DB has no `workspace_access_assignments` or event table. | Open | No current assignments exist; no capability can be validated against live data. |
| E-07-3 | Capability codes are not enumerated in frozen design. | Open — revised proposal pending Stage 2 approval | Approve or amend §7 catalogue. |
| E-07-4 | Current authorization helper has no workspace-capability logic. | Open | Future implementation must add workspace-scoped resolution; no code now. |
| E-07-5 | Seed code has 36 permissions including Filing codes; live DB has 34 without them; role counts match older matrix. | **Open — unresolved; preserved** | Explicitly authorised reconciliation and complete role-permission matrix verification required. No seed or DB write now. |
| E-07-6 | `Department Filing User` is in the frozen permission matrix but not a current built-in role. | Open — revised governance pending Stage 2 approval | Approve §8 creation/assignment model. |
| E-07-7 | No admin UI exists for workspace assignments. | Open | Approve §9 admin contract; implement only after authorisation. |
| E-07-8 | IRR-08 department-to-workspace mapping is open. | Open | Departmental workspace seeding depends on reviewed mapping. |
| E-07-9 | IRR-09 guards/triggers are open. | Open | Capability and workspace invariants need guard design before DDL. |
| E-07-10 | IRR-10 B2 authoriser governance is open. | Open | Exceptional access remains outside capability catalogue. |
| E-07-11 | IRR-12/B6 subject self-access conflict remains open. | Open | Personal-file self-access must not be introduced through capabilities. |
| E-07-12 | IRR-16 departmental outcome projection contract is open. | Open | Status/acknowledgement projection must not become record click-through. |
| E-07-13 | Current seed generator grants `System Administrator` all 36 codes, including `filing.view`/`filing.manage`, while approved architecture limits SA to technical administration. | **Addressed by proposed direction C5 — pending Stage 2 approval** | Approve §6/C5; implement only in authorised reconciliation; verify after change. |
| E-07-14 | `filing.manage` has no distinct justified future purpose beyond Phase 1 placeholder. | Open — recommendation pending Stage 2 approval | Decide retirement under C4; do not change closed Phase 1 baseline. |
| E-07-15 | Revision 2 combined ordinary capability and exceptional grant into one authorization condition. | **Addressed in Revision 3 §5.4 — pending Stage 2 approval** | Approve separate paths; exceptional access never creates ordinary workspace access. |
| E-07-16 | `dept.file.file_into` workspace assignment could not distinguish individual files. | **Addressed in Revision 3 §8.2.1 — pending Stage 2 approval** | Approve explicit file-scope allowance; no wildcard/bulk scope; no legacy grant repurposing. |
| E-07-17 | Departmental authority designation and `Department Officer`/`Department Filing Officer` relationship were under-specified. | **Addressed in Revision 3 §8.1 — pending Stage 2 approval** | Approve formal governance, no automatic Department Officer authority, profile-label naming. |
| E-07-18 | Default capabilities could be read as role-derived rather than individually assigned. | **Addressed in Revision 3 §7.3/§8.2 — pending Stage 2 approval** | Require explicit audited assignments for all defaults. |
| E-07-19 | Revision 3 did not fully state B2/D4/D5 restrictions or fail-closed audit evidence for exceptional access. | **Addressed in Revision 4 §5.4 — pending Stage 2 approval** | Approve per-request restrictions, no self-approval, four-hour default limit, extension/expiry, separate download approval, prohibited-operation denial, and audit-failure denial. |
| E-07-20 | File-scope allowance approval, duration, revocation, change handling, and revalidation were under-specified; Revision 4 allowed a review date to be read as replacing expiry. | **Addressed in Revision 4 §8.2.1 and corrected in Revision 5 §8.2.1 — pending Stage 2 approval** | Approve explicit allowance lifecycle with mandatory expiry timestamp; review date may be separate but cannot replace expiry; no wildcard, bulk, or legacy grant repurposing. |
| E-07-21 | Departmental authority separation of duties and conflict routing were not explicit. | **Addressed in Revision 4 §8.1 — pending Stage 2 approval** | Prohibit self-designation, self-grant, and requester self-approval; route conflicts to another eligible authority; require independent governance evidence. |
| E-07-22 | Capability-profile terminology was inconsistent and could imply automatic entitlement. | **Addressed in Revision 4 §7.3/§8 — pending Stage 2 approval** | Use workspace-scoped capability-profile terminology; require explicit active assignments and immutable events. |
| E-07-23 | Three approval stages were not consistently distinguished. | **Addressed in Revision 4 §1.1/§13/§16 — pending Stage 2 approval** | Distinguish proposal reviewed, decision direction approved, and implementation separately authorized. |
| E-07-24 | `admin.workspace_capabilities` could be misread as governance authority, and interface operation could be read as sufficient grant authority. | **Addressed in Revision 4 §9.2 and corrected in Revision 5 §9.2 — pending Stage 2 approval** | Treat as technical screen entry only; distinguish screen entry, administrative interface authority, and governance authority; prohibit bypass, self-approval, `cr.*`, cross-department, and exceptional-access grants; keep System Administrator excluded from records-management grants; deny on missing audit evidence. |

## 16. Closure criteria and decision requested

### 16.1 Three-stage distinction

| Stage | Meaning | Current position |
|---|---|---|
| **Stage 1 — Proposal reviewed** | The user has inspected Revision 5. Review does not approve the proposal. | Complete for Revision 5. |
| **Stage 2 — Decision direction approved** | The user explicitly approves the proposal, possibly with amendments. IRR-07 may then be marked resolved as an approved decision direction only. | Not reached for IRR-07. |
| **Stage 3 — Implementation separately authorized** | A later explicit authorization identifies implementation scope, phase, safeguards, and permitted changes. Only then may authorized implementation begin. | Not granted. |

Stage 2 approval does not grant Stage 3 authorization.

### 16.2 Stage 2 decision criteria

IRR-07 may be marked resolved only after the user explicitly approves Revision 5, including:

1. the E-07-13 System Administrator exclusion direction;
2. the `filing.view` boundary and the decision on `filing.manage`;
3. the corrected ordinary-versus-exceptional authorization logic, including B2/D4/D5 restrictions, independent eligible approval, no self-approval, maximum four-hour default duration, fresh extension approval, automatic expiry/revocation, separate download approval, prohibited operations, and per-request enforcement;
4. the fail-closed audit rule for exceptional access;
5. the file-scope mechanism for `dept.file.file_into`, including approval, no self-grant, exact scope, mandatory expiry timestamp that a review date cannot replace, automatic expiry denial, immediate revocation, role/workspace-change handling, revalidation at use, audit-failure denial, and no repurposing of `file_access_grants`;
6. departmental authority governance, separation of duties, conflict routing, and the `Department Officer`/`Department Filing Officer` relationship;
7. consistent `Department Filing Officer` and `Department Filing User` workspace-scoped capability-profile terminology, with no access inherited from the labels;
8. explicit audited assignment of all default capabilities;
9. the workspace-scoped capability profile governance model;
10. the refined capability catalogue;
11. the admin/UI contract, including governance limits on `admin.workspace_capabilities` and the distinction between technical screen entry, administrative interface authority, and governance authority;
12. the E-07-5 reconciliation approach;
13. the required test list;
14. the Revision 5 corrections: mandatory file-scope expiry that a review date cannot replace, the three-layer authority distinction in §9.2, and historical labelling of superseded status statements.

### 16.3 Requested user review outcome

1. **Approve** — Stage 2 decision direction approved; IRR-07 may be marked resolved as a decision direction only.
2. **Approve with amendment** — Stage 2 direction accepted with stated conditions; IRR-07 may then be marked resolved only as amended.
3. **Reject** — direction conflicts with an established requirement; IRR-07 remains open.
4. **Needs investigation** — further read-only evidence required; IRR-07 remains open.

Until an explicit Stage 2 approval is recorded, IRR-07 remains open at Stage 1. Stage 3 implementation, migration, seeding, schema changes, database writes, and changes to frozen specifications remain unauthorized.

## 17. Revision 2 change log and unresolved issues

### 17.1 Amendments made

| Review requirement | Amendment in this revision |
|---|---|
| 1. System Administrator permission conflict | Added §6/C5 as a proposed direction resolving E-07-13: no `filing.view`/`filing.manage` through the full-catalogue generator, no default workspace capabilities, technical administration separated from records management, B2/D4/D5-only exceptional access, and no self-granting. No seed or live permission was changed. |
| 2. Global Filing permissions | Added §5.1–§5.4: exact `filing.view` landing-page-only boundary; neither global Filing permission independently authorizes records/workspaces/submissions/volumes/folios/documents/custody; `filing.manage` cannot bypass isolation; recommendation to retire `filing.manage` from the future catalogue while leaving closed Phase 1 unchanged. |
| 3. Department Filing User governance | Added §8 covering role creation, authorised administrator or designated departmental authority assignment, own-department-only restriction, default capabilities, explicitly assigned optional capabilities, revocation/role-change audit evidence, and absolute CR/cross-department exclusions. |
| 4. Capability catalogue review | Added §7.1 separation-of-duties assessment and refined §7.2/§7.3 codes. Broad `*.file.manage` was replaced by precise metadata, volume, folio, location, custody, and issuance capabilities where risk or duty differs; §7.4 exclusions for cross-workspace browsing, bulk export, exceptional access, subject self-access, reciprocal CR access, and provenance-based authority were retained. |
| 5. Live permission drift | Preserved E-07-5 as open in §10.2 and §15. Recorded 36-code seed versus 34-code live catalogue, absence of both Filing codes, need for explicitly authorised reconciliation, complete role-permission matrix verification, and the fact that no seed or database write was performed. |
| 6. Evidence and consistency checks | Added §4 approved-decision table and §12 consistency checks against frozen Filing Design v2.5.3, B1, B2, B3, B6, D9, D10, D12, D14, and the closed Phase 1 report/tests. Approved isolation and access-control decisions were not weakened. |
| 7. Statement classification and deliverables | Added §2 classification of verified facts, approved decisions, proposed decisions, outstanding questions, and implementation prerequisites; §13 outstanding questions; §14 implementation prerequisites; §16 closure criteria; and this change log. |

### 17.2 Unresolved issues carried forward

**Historical position at the end of Revision 2; superseded by the current position in §20.2.** The statements below are retained for change-log history and are not the current status of IRR-07.

- At that time, IRR-07 remained open pending the user's explicit Stage 2 approval of every proposed direction then recorded.
- E-07-5 remains unresolved; no live permission reconciliation was performed.
- E-07-13 has a proposed direction only; no seed code, live permission, test, or role link was changed.
- Retirement of `filing.manage` is a recommendation only; the final future catalogue decision remains open.
- Department Filing User governance needs a final decision on who qualifies as a designated departmental authority and how role creation is recorded.
- IRR-08, IRR-09, IRR-10, IRR-12/B6, IRR-16, and IRR-24 remain open.
- Exact DDL, composite FK, trigger behaviour, and backup/restore readiness remain implementation-time prerequisites.
- No approval in this revision authorizes implementation, migration, seeding, database writes, or frozen-specification changes.

## 18. Revision 3 focused amendment change log

### 18.1 Amendments made

| User review item | Amendment |
|---|---|
| 1. Ordinary vs exceptional authorization | Replaced §5.4 with two independent paths. Ordinary access requires workspace capability plus applicable checks; exceptional access requires a valid, exact-scope, time-bound B2/D4/D5 grant with independent approval. Neither path requires or creates the other. |
| 2. `dept.file.file_into` file scope | Added §8.2.1: exact user/file/action scope allowance, same-workspace requirement, no wildcard or workspace-wide scope, no legacy `file_access_grants` repurposing without a separate approved design, and no DDL proposed. |
| 3. Departmental authority | Expanded §8.1 with formal designation by the Records Management Governance Authority or delegated body, recorded scope and approval reference, multiple-authority limits, nomination-versus-approval distinction, and audited revocation/review on change or departure. |
| 4. `Department Officer` vs `Department Filing Officer` | Defined `Department Filing Officer` as a workspace-scoped profile label, not a new built-in role and not an overlapping role. `Department Officer` remains the existing built-in role and does not automatically gain grant authority. |
| 5. Default capabilities | Clarified §7.3 and §8.2: "Default" means explicit, audited workspace capability assignments created at provisioning; role/profile membership alone grants nothing. |
| Scope control | No capability codes were added or removed. The §7.2/§7.3 catalogue remains the Revision 2 catalogue; only explanatory text, file-scope enforcement, and governance rules changed. |

### 18.2 Unresolved issues carried forward

**Historical position at the end of Revision 3; superseded by the current position in §20.2.** The statements below are retained for change-log history and are not the current status of IRR-07.

- At that time, IRR-07 remained open pending the user's explicit Stage 2 approval of Revision 3.
- E-07-5 remains unresolved; no live permission reconciliation was performed.
- Exact storage, keys, FKs, guards, and trigger behaviour for file-scope allowances are not designed or approved and remain subject to IRR-09 and separate implementation authorization.
- Existing `file_access_grants` remain unchanged; any reuse as file-scope or exceptional-access machinery requires a separate approved design.
- The identity of the Records Management Governance Authority/delegated body and the nominated departmental authorities is a governance decision, not an application decision made here.
- IRR-08, IRR-09, IRR-10, IRR-12/B6, IRR-16, and IRR-24 remain open.
- Approval of IRR-07, if given, would be a Stage 2 decision direction only. Stage 3 implementation remains a separate authorization decision.

## 19. Revision 4 focused governance and security amendment change log

### 19.1 Amendments made

| User review item | Amendment |
|---|---|
| A. Exceptional-access restrictions and audit failure | §5.4 now states independent approval by the designated eligible authoriser, no requester self-approval or System Administrator self-authorisation, exact resource/action scope, maximum four-hour default duration, fresh approval for extension, automatic expiry and revocation, separate download approval where applicable, no metadata/view-to-download implication, prohibited operations including editing/deletion/classification/ownership/permission changes and bulk export, per-request enforcement, and a fail-closed rule when approval or audit evidence cannot be durably recorded. |
| B. File-scope allowance lifecycle | §8.2.1 now separates the file-scope allowance from the workspace capability, defines eligible approval, no self-grant, exact user/file/workspace/action scope, validity or review/expiry with automatic expiry denial, immediate audited revocation, revocation/suspension on role/authority/workspace/eligibility change, no silent transfer, revalidation at each filing action, preserved grant/approval/use/revocation evidence, and audit-failure denial. |
| C. Departmental authority separation of duties | §8.1 now prohibits self-designation, self-grant, and requester self-approval; limits grants to approved `dept.*` capabilities and exact file-scope allowances within the designated department/scope; requires independent governance approval and immutable evidence for designation changes; routes conflicted/unavailable/requester/recipient cases to another eligible authority; and prevents System Administrator from replacing governance authority or bypassing approval. |
| D. Consistent capability-profile terminology | §7.3 and §8 now consistently use `Department Filing Officer` and `Department Filing User` as workspace-scoped capability profiles. `Department Officer` remains the built-in global role; neither profile grants access by label; every effective capability requires explicit active assignment and an immutable event; "Default" means the standard explicitly provisioned assignment set. |
| E. Three approval stages | §1.1, §13, and §16 now distinguish Stage 1 proposal reviewed, Stage 2 decision direction approved, and Stage 3 implementation separately authorized. IRR-07 remains open at Stage 1. |
| F. Governance of `admin.workspace_capabilities` | §9.2 now defines the permission as technical screen entry only, not governance authority. Only formally authorised administrators or designated departmental authorities may act within scope; approval requirements remain mandatory; self-approval, governance bypass, `cr.*` grants, cross-department grants, exceptional-access grants, and new global administrator roles are prohibited; missing approval/audit evidence denies protected administrative actions. |
| Scope control | No capability codes were added or removed. The §7.2/§7.3 catalogue remains the Revision 2 catalogue; only explanatory text, governance, lifecycle, and enforcement rules changed. |

### 19.2 Unresolved issues carried forward

**Historical position at the end of Revision 4; superseded by the current position in §20.2.** The statements below are retained for change-log history and are not the current status of IRR-07.

- At that time, IRR-07 remained open at Stage 1 pending the user's explicit Stage 2 approval of Revision 4.
- E-07-5 remains unresolved; no live permission reconciliation was performed.
- Exact storage, keys, FKs, guards, and trigger behaviour for file-scope allowances are not designed or approved and remain subject to IRR-09 and Stage 3 authorization.
- Existing `file_access_grants` remain unchanged; any reuse as file-scope or exceptional-access machinery requires a separate approved design.
- The identity of the Records Management Governance Authority/delegated body and the nominated departmental authorities remains a formal governance designation, not an application decision made here.
- IRR-08, IRR-09, IRR-10, IRR-12/B6, IRR-16, and IRR-24 remain open.
- Stage 2 approval of IRR-07, if given, would be a decision direction only. Stage 3 implementation remains a separate authorization decision.

### 19.3 Documentation-only consistency checks performed

- Revision 3's five focused amendments remain intact.
- B2 exceptional access remains independent of ordinary workspace access and is not a capability.
- D4/D5 restrictions are preserved, including four-hour default duration, exact resource/action, separate download approval, prohibited operations, extension approval, expiry/revocation, and auditability.
- B1 workspace isolation remains authoritative; B3 submission boundaries and custody rules remain intact; B6 personal-file self-access retirement and evidence preservation remain intact.
- No employee or personal-file subject gains RMS access; System Administrator remains excluded from routine records-management access.
- `file_access_grants` has not been repurposed; E-07-5 remains open and unresolved.
- IRR-08, IRR-09, IRR-10, IRR-12/B6, IRR-16, and IRR-24 remain open where applicable.
- No implementation authorization is implied.

## 20. Revision 5 final focused correction change log

### 20.1 Amendments made

| User review item | Amendment |
|---|---|
| A. Mandatory file-scope allowance expiry | §8.2.1 now requires a mandatory expiry timestamp for every `dept.file.file_into` file-scope allowance. A review date may be recorded separately but must not replace, defer, or extend expiry. At expiry the allowance automatically becomes ineffective and denies the filing action without a separate revocation action or completed review. §9.1, §9.2, §11, §12, §13, §15, and §16.2 were aligned; no capability code changed. |
| B. Administrative authority distinction | §9.2 now explicitly distinguishes technical permission to enter the administration screen, administrative authority to operate the assignment interface, and governance authority to approve and grant records-management capabilities. Technical screen entry or interface operation never independently confers governance authority. System Administrator remains excluded from records-management grants regardless of technical privileges. |
| C. Historical revision references | §§17.2 and 18.2 are labelled as historical positions at the end of Revisions 2 and 3; §19.2 is labelled as the historical position at the end of Revision 4. Each directs the reader to §20.2 for the current position. The historical text is retained rather than rewritten. |
| Scope control | No capability codes were added, removed, or redefined. The five Revision 3 amendments and six Revision 4 amendments were not reopened. No code, model, schema, migration, seed, database write, workflow, test, or frozen-specification change was made. |

### 20.2 Current position

- IRR-07 remains open at Stage 1 after the Revision 5 focused corrections.
- Stage 2 decision-direction approval is pending; Revision 5 is not approved.
- Stage 3 implementation authorization is not granted.
- E-07-5 remains unresolved; no seed or live permission reconciliation was performed.
- No implementation, migration, seeding, schema change, database write, test, workflow change, or frozen-specification change is authorized by this revision.

### 20.3 Documentation-only consistency checks performed

- The three Revision 5 corrections are limited to §8.2.1, §9.2, and historical status labelling; aligned references in §1, §2, §9.1, §11, §12, §13, §15, and §16 were updated only as needed to preserve consistency.
- Mandatory expiry cannot be replaced by a review date, and expired allowances deny automatically.
- Technical screen entry, administrative interface authority, and governance authority are distinct.
- System Administrator remains excluded from records-management grants; employees and personal-file subjects remain excluded.
- No capability code changed; the §7.2/§7.3 catalogue remains the Revision 2 catalogue.
- The five Revision 3 amendments and six Revision 4 amendments remain intact.
- B1 workspace isolation, B2 exceptional-access separation, B3 submission boundaries/custody, and B6 personal-file self-access retirement remain intact.
- `file_access_grants` has not been repurposed; E-07-5 remains open and unresolved.
- Historical change logs are preserved with the current stage position stated in §20.2.
- No implementation authorization is implied.
