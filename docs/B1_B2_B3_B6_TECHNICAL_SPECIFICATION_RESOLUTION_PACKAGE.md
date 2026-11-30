# Filing Technical Specification Resolution Package — B1, B2, B3, B6 (Documentation Only)

**Status:** Draft technical specification package — **not implementation authorization**, **not migration approval**, **no code/model/migration/test/DB changes executed**.  
**Date:** 2026-11-23  
**Baselines (read-only/unchanged):** `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3; `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`; `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`; `docs/FILING_DECISIONS_REGISTER.md`; `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md`.  
**Boundary:** Documentation/specification only. No frozen planning document or decision register modified. No reconciliation addendum modified. No application code, models, migrations, tests, or databases modified. No SQL executed. No Tracking T1–T7 started.

## 1. Purpose and scope

This package resolves review blockers **B1, B2, B3, B6** by defining concrete implementation-ready specifications. It does **not** reopen settled D1–D14 decisions. Where multiple technically valid options exist, alternatives are presented with a recommendation; no silent decision is made.

## 2. Current-state compatibility mapping (evidence anchors)

| Area | Current state | Evidence | B1-B3/B6 impact |
|---|---|---|---|
| Record file identity | `record_files` is authoritative; PK `id` BIGINT; `file_number` UK; `department_id` NN FK departments; `subject_user_id` nullable FK users; `is_personal` bool; string `physical_location`; status/lifecycle fields; row_version. | `app/models/records.py:81-145`, initial migration `alembic/versions/d1cccf6aed89_initial_schema.py` (`record_files`), `tests/test_schema.py` expects `record_files`. | B1 must evolve in place (C1-A), preserve IDs/FKs/history; no direct backfill from `department_id`. B6 must preserve historical subject metadata. |
| Personal-file self-access | Authorization grants personal-file view if `subject_user_id == user.id` and clearance allows; dashboard counts personal files visible to subject when not `records.view_all`. | `app/security/authorization.py:76-110`; `app/web/routes_main.py:40-141` (`_visible_count`, personal/subject filter). | Direct D10/B6 conflict. Must retire all subject self-access paths. |
| Explicit grants | `file_access_grants` supports user/role, `view/download/manage`, expiry, revocation; `_active_grant` used by view/download. | `app/models/records.py:274-317`; `app/security/authorization.py:55-109`; tests in `tests/test_authorization.py`. | B2 must not auto-repurpose existing grants for D4/D5 exceptional access; map/migrate/review separately. |
| Records routes/downloads | No dedicated records/document download/export web routes found in `app/web`; authorization has `can_download_record_file` and permissions `records.download`, `records.grant_access`, `reports.export` exist in seed/docs. | `app/web/routes_main.py`, `routes_admin.py`, `routes_auth.py`; grep scan; `app/services/seed.py`. | B2/B6 must cover future/latent endpoints: any read/download/export/preview/search-detail endpoint added later must pass deny-by-default checks. |
| Tracking/archive/version/filing links | `document_versions`, `document_filing_links`, `archive_transfers/retrievals/disposals` depend on record file/document IDs; Tracking separate. | `app/models/records.py:147-272`, `app/models/tracking.py`, `app/models/archive.py`, `app/models/__init__.py`. | B1-B3 proposals must be additive and preserve IDs/FKs/chains; D11 no Tracking change. |
| Tests | Authorization tests assert subject self-access and grants; schema tests expect 33 tables including `file_access_grants` and `record_files`. | `tests/test_authorization.py`, `tests/test_schema.py`, `tests/conftest.py`. | B6 requires test updates only under authorized implementation; this package defines required tests, not edits. |

## 3. B1 — D12 workspace and department semantics

### 3.1 Concrete implementation representation

#### 3.1.1 Field semantics

| Field | Meaning | Authoritative for | Access/auth use | Reporting use |
|---|---|---|---|---|
| `workspace_id` | Filing workspace owning the access boundary for the record/file container. | Workspace isolation, assignment/capability checks, CR vs departmental boundary, queue/report scope. | **Yes — primary**. All file/document/submission resource checks resolve through resource workspace. | Yes — “Filing Workspace”. |
| `owning_department_id` | Departmental ownership/alignment metadata for **departmental workspace files**. For CR workspace files it is NULL. | Departmental workspace alignment/validation only. | **No. Never** grant/deny access by this field except as data-integrity validation; authorization decisions must not branch on it. | Yes — “Owning Department (departmental alignment)”, only meaningful for departmental workspace files. |
| `originating_department_id` | Descriptive provenance/origin metadata (submitting/originating department/source). | Provenance/reporting/audit context only. | **No. Never** grant access, place file in workspace, or create reciprocal CR/departmental access. | Yes — “Originating Department (metadata only)”. |
| `record_files.department_id` (existing) | Legacy Phase 1/2 department column. | Legacy compatibility only during staged migration. | **No new access semantics.** Must be removed from final Filing authorization model after cutover. | Legacy reporting only until retired. |

#### 3.1.2 Existing `record_files.department_id` handling — alternatives

| Option | Description | Pros | Cons / risks | Recommendation |
|---|---|---|---|---|
| **B1-A (Recommended)** | **Retain `department_id` temporarily as legacy nullable/read-only compatibility column; add `workspace_id`, `owning_department_id`, `originating_department_id` additively; backfill via reviewed mapping; stop reading it for auth; drop/rename only in later approved cleanup migration.** | Safest staged migration; preserves rollback/auditability; supports reconciliation report; avoids destructive rename in same phase as semantic change. | Temporary column duplication; requires strict code guards preventing new writes/use. | **Recommend.** Best fit for C1-A, C5-A, MySQL expand/contract. |
| B1-B | Rename `department_id` to `owning_department_id` in-place and reinterpret semantics. | Fewer columns long-term. | High risk: current NN semantics and auth/reporting code assume old meaning; CR NULL rule conflicts with existing NN; rename ripple across ORM/tests/queries; difficult rollback. | Not recommended for initial migration. |
| B1-C | Keep `department_id` as permanent `owning_department_id` equivalent. | Minimal DDL. | Ambiguous semantics; CR files need NULL but existing NN and legacy meaning conflict; cannot represent originating department; invites accidental auth reuse. | Reject. |

### 3.2 Workspace-type invariants and MySQL enforcement

**Target invariants (post-cutover):**

| ID | Invariant | Applies |
|---|---|---|
| INV-D12-1 | `workspace_id` is NOT NULL and references active/existing `filing_workspaces.id`. | All `record_files` rows. |
| INV-D12-2 | If workspace type = `central_records`, then `owning_department_id IS NULL`. | CR files. |
| INV-D12-3 | If workspace type = `departmental`, then `owning_department_id IS NOT NULL` and equals `filing_workspaces.department_id` for the file’s `workspace_id`. | Departmental files. |
| INV-D12-4 | `originating_department_id` is nullable FK to `departments.id`; it never equals a workspace-access grant. | All files. |
| INV-D12-5 | Authorization decisions use `workspace_id` + workspace assignments/capabilities + classification/exception rules; they never use `owning_department_id` or `originating_department_id`. | All authz paths. |
| INV-D12-6 | `record_files.department_id` (legacy) is not used by Filing authorization and is not written by new Filing code after cutover. | Transition period. |

**MySQL enforcement strategy (proposal):** MySQL 8.0 CHECK constraints cannot contain subqueries or lookup another table’s workspace type. Therefore enforce with layered controls:

| Layer | Mechanism | Enforced invariants | Notes |
|---|---|---|---|
| DB FK/nullability | `workspace_id` NN FK; `owning_department_id` nullable FK; `originating_department_id` nullable FK. | Referential integrity. | Cannot express workspace-type conditional by FK alone unless composite pattern used. |
| DB trigger/procedure (proposed) | BEFORE INSERT/UPDATE trigger on `record_files` validates workspace type and alignment by joining `filing_workspaces`. | INV-D12-1..3. | Preferred DB guard because app/service bypass is less likely. Requires careful migration/privilege/testing. |
| Service-layer transaction | Filing domain service validates workspace type, alignment, and metadata-only fields before write; rejects unauthorized changes. | INV-D12-1..5. | Mandatory even with trigger; gives clear errors. |
| Code review/static guard | Authorization code must not reference `owning_department_id`/`originating_department_id` in allow/deny decisions. | INV-D12-5. | Add tests/grep guard in CI. |
| Reconciliation/audit report | Migration report lists every row mapping, unresolved rows, CR NULL ownership, departmental alignment. | All. | Unresolved rows block cutover. |

**Alternative enforcement options:**

| Option | Description | Pros | Cons | Recommendation |
|---|---|---|---|---|
| **E1 (Recommended)** | Service-layer enforcement + DB triggers for INV-D12-1..3 + reconciliation reports. | Strong defense in depth; workable in MySQL; clear errors. | Trigger complexity/migration management. | **Recommend**. |
| E2 | Service-layer only. | Simple DDL. | Risk of bypass by scripts/manual SQL/future code. | Not sufficient alone. |
| E3 | Composite FK/workspace-type discriminator copied into `record_files` (e.g., `workspace_type` + composite FKs). | DB-enforced without trigger logic. | Schema denormalization; extra constraints/indexes; wider row-change ripple. | Viable fallback if triggers undesirable. |

### 3.3 Departmental workspace ownership alignment

- Departmental workspace file must have `workspace_id` pointing to a workspace where `filing_workspaces.workspace_type='departmental'` and `filing_workspaces.department_id IS NOT NULL`.
- `record_files.owning_department_id` must equal `filing_workspaces.department_id` for that workspace. Mismatch is a validation failure.
- `owning_department_id` is **not** a substitute for workspace membership. A user in the same department but not assigned/capable in that workspace must not gain access. A user assigned to workspace gets access by workspace/capability rules, not by owning_department_id.
- Moving a file across workspaces is out of initial scope except explicitly approved flows; ordinary edit cannot change workspace ownership alignment ad hoc.

### 3.4 Central Records nullability and provenance rules

- CR workspace file: `owning_department_id` MUST be NULL.
- CR workspace file MAY have `originating_department_id` when provenance is known/approved. It MAY be NULL when unknown/unverified.
- `originating_department_id` is set only from verified provenance (e.g., accepted submission source department, reviewed legacy mapping). It is never inferred from user department for convenience.
- CR acceptance of a departmental submission may record originating department metadata on the CR file/submission record, but must not grant the originating department access to CR workspace/file.

### 3.5 Authorization and reporting implications

**Authorization:**
- All Filing file/document queries must include `workspace_id` scope predicate derived from active workspace assignments/capabilities.
- CR personnel do not gain departmental access by originating/owning metadata. Departmental personnel do not gain CR access by originating metadata.
- `owning_department_id` and `originating_department_id` excluded from permission predicates and grant matching.
- Existing `department_id`-based record access logic (`can_access_department(user, record_file.department_id)`) is legacy and must be replaced/retired in the authorized B6/B1 implementation phase.

**Reporting/UI:**
- Display labels: “Filing Workspace” (authoritative), “Owning Department (departmental alignment)”, “Originating Department (provenance metadata)”.
- Reports/filters may group by originating department only as metadata; access still constrained by workspace authorization.
- CR reports must not expose departmental-only records through originating metadata joins.

### 3.6 Safe staged migration and legacy-data reconciliation (no direct backfill)

**Staged proposal (expand/contract):**

| Stage | Action | Safety gate |
|---|---|---|
| M1-pre | Backup/restore-check; inventory `record_files.department_id`, `subject_user_id`, personal files, archive links, filing links. | No migration starts without verified backup. |
| M1-expand | Add nullable/additive columns: `workspace_id` NULL, `owning_department_id` NULL, `originating_department_id` NULL, legacy mapping/audit table. Keep `department_id`. | Additive only; existing app behavior preserved. |
| M1-map | Build reviewed mapping table per file: target workspace, confidence, source rule, reviewer, decision. **Do not direct-copy `department_id`**. | Unresolved/ambiguous rows reported; block cutover. |
| M1-backfill | Backfill `workspace_id` and conditional `owning_department_id`/`originating_department_id` only from approved mapping rows. | Row counts, checksums, FK/archive/filing-link integrity checks pass. |
| M1-enforce | Add FKs/triggers/CHECKs as approved; make `workspace_id` NN after complete backfill; install auth guards. | Staged on backup copy first. |
| M1-contract | Stop reading legacy `department_id` in auth/reporting; later approved migration can rename/drop legacy column after observation window. | Regression tests + audit review. |

**Legacy reconciliation rules:**
- Every existing `record_files` row gets a mapping disposition: `mapped`, `ambiguous`, `conflict`, `preserve-legacy-only`.
- `ambiguous/conflict` rows block Filing cutover for affected scope; no silent default to user department or file department.
- Mapping report includes file id, file_number, legacy department_id, is_personal, subject_user_id presence, archive/filing link presence, proposed workspace, proposed owning/originating department, rule, confidence, reviewer.
- Preserve original `department_id` values until post-cutover cleanup is approved.

## 4. B2 — D4/D5 exceptional access

### 4.1 Scope and non-repurposing rule

Existing `file_access_grants` are **ordinary record grants** (user/role, view/download/manage, expiry/revocation). They do **not** satisfy D4/D5: no D4 independent authoriser workflow, no 4-hour max default, no resource-type scope model, no separate download-approval field, no extension-as-fresh-approval lineage, no per-request access-event enforcement contract, no alternate authoriser/conflict handling, no whole-workspace prohibition semantics, no bulk-export prohibition model.

**Rule:** Do not auto-convert `file_access_grants` into D4/D5 exceptional grants. Existing grants may continue as legacy ordinary grants only if explicitly reviewed; D4/D5 exceptional access uses a separate additive model and service path.

### 4.2 Canonical resource identification and resolution

**Proposal:** Introduce a canonical resource reference used by exceptional-access requests, grants, and enforcement.

| Field | Description |
|---|---|
| `resource_type` | Enum/controlled value: `record_file`, `record_document`, `case` (future; only if case entity exists), etc. |
| `resource_id` | BIGINT/string canonical identifier for the resource type. |
| `resource_workspace_id` | Resolved workspace at approval time and revalidated on every request. |
| `resource_locator` | Immutable display ref (file_number/reference, document id/version ref) captured in audit snapshot. |

**Resolution rules:**
- Every protected endpoint must resolve the requested object to a canonical resource record before authorization. No endpoint may authorize by raw URL ID alone without resolving workspace/resource type.
- For document/download/preview endpoints, resolve document -> record_file -> workspace.
- For exports, resolve exported dataset scope to explicit resource IDs or deny (no workspace-wide exceptional export).
- If resource type is unsupported/unknown, deny by default.

### 4.3 Deny-by-default per-request enforcement

**Enforcement point:** Service-layer authorization guard called by every protected read/download/export/preview endpoint and by query repositories returning protected content.

```text
deny by default
-> authenticate session/user
-> resolve canonical resource(s)
-> evaluate ordinary workspace/capability/classification access
-> if ordinary access allows: allow (subject to normal rules)
-> else if exceptional grant path requested/applicable:
     - load active D4/D5 grant for user + resource + action
     - validate not revoked, not expired at request time, not before start
     - validate resource match, workspace match, action match
     - validate classification/clearance
     - validate download-specific approval for download
     - validate no prohibited action/bulk export
     - write access-attempt audit event (success/denied)
     - allow only specific action
-> else deny
```

**Per-request rule:** Expiry/scope/action checks run on every request. Mid-session expiry/revocation causes next request to deny; no login-time-only caching.

### 4.4 Grant model proposal (additive)

| Entity | Purpose | Key fields (proposal) |
|---|---|---|
| `exceptional_access_requests` | D4 request/approval workflow record. | requester_user_id, target_workspace_id, resource scope summary, justification, requested_actions, requested_start/end, requested_duration_minutes, status, alternate_authoriser_required/reason, conflict_of_interest_flag, created_at. |
| `exceptional_access_grants` | Approved, enforceable grant. | request_id, authoriser_user_id, alternate_authoriser_user_id nullable, granted_to_user_id, target_workspace_id, starts_at, ends_at, max_duration_minutes, status, extension_of_grant_id nullable, revoked_at/by/reason, justification snapshot. |
| `exceptional_access_grant_resources` | Resource-specific scope rows. | grant_id, resource_type, resource_id, resource_workspace_id, resource_ref_snapshot. |
| `exceptional_access_grant_actions` / action flags | Permitted actions. | grant_id, action_code (`view_metadata`,`view_content`,`download_copy` only as approved; no prohibited actions representable as allowed). |
| `exceptional_access_events` | Immutable audit trail. | request/grant/resource, event_type, actor, timestamp, reason, decision, action_code, result, ip/user_agent/request_id. |

**Constraints/proposals:**
- `ends_at <= starts_at + interval 4 hour` (or stricter configured max). No NULL ends_at.
- `requester_user_id <> authoriser_user_id`; SA cannot self-authorise.
- `granted_to_user_id` cannot be authoriser for own request unless separately approved policy exception exists — default deny.
- Whole-workspace scope cannot be represented as default; if ever approved later, requires explicit separate model decision. For D5, reject requests without resource rows.
- Download action requires `download_approved=true` and separate justification.

### 4.5 Extensions, revocation, expiry

- **Extension:** New request + fresh D4 approval + new grant row with `extension_of_grant_id` pointing to prior grant. Never mutate prior grant `ends_at` forward.
- **Early revocation:** Set `revoked_at/by/reason`; immediate effect on next request. Immutable event logged.
- **Auto-expiry:** If `now >= ends_at` or revoked, grant inactive. Background job may mark status, but enforcement must not depend on job.
- **Mid-session:** Session remains valid; exceptional resource request denied when grant no longer active.

### 4.6 Prohibited operations and bulk-export prevention

| Operation | D4/D5 rule |
|---|---|
| Metadata view / record content view | Allowed only if explicitly granted and resource-scoped. |
| Download copy | Denied unless separate download justification/approval recorded. |
| Edit/update/delete | Prohibited. |
| Change classification | Prohibited. |
| Transfer ownership / change workspace ownership | Prohibited. |
| Manage users/roles/permissions/workspace assignments | Prohibited. |
| Bulk export / multi-record export outside explicitly approved resource set | Prohibited by default. No exceptional bulk export in initial scope. |
| Whole-workspace access | Prohibited by default. |

### 4.7 Classification/clearance and conflict handling

- Exceptional grant does **not** override classification/clearance by default. User must meet clearance requirement, or approval workflow must include an explicit, separately approved clearance exception mechanism (not present in D4/D5 approval). **Recommendation:** deny if clearance insufficient; require separate policy decision for any clearance override.
- Alternate authoriser required when designated authoriser unavailable or has conflict of interest (requester, same person, direct subject, or configured conflict). Record conflict/unavailability reason.
- SA may administer technical workflow configuration but cannot self-authorise or bypass D4/D5 checks.

### 4.8 Existing `file_access_grants` mapping

| Existing element | Current behavior | D4/D5 disposition | Action |
|---|---|---|---|
| `file_access_grants` table/model | Ordinary explicit file grants; view/download/manage. | **Not** exceptional D4/D5. | Keep for legacy/ordinary grant review; do not auto-migrate. |
| `authorization._active_grant` | Checks non-revoked, unexpired, user/role match. | Insufficient for D4/D5. | Do not extend silently; create separate exceptional-access evaluator. |
| `records.grant_access` permission | Existing RBAC permission. | May be too broad for D4/D5 workflow. | Map to ordinary grants only or split in authorized implementation; D4/D5 approvals require independent authoriser workflow, not simple grant permission. |
| `tests/test_authorization.py` grant tests | Validate ordinary grant behavior. | Preserve as regression tests unless explicitly changed by approved scope. | Add separate D4/D5 tests; keep ordinary grant tests passing or deliberately migrate with approval. |

### 4.9 Audit and test requirements

**Audit events (minimum):** request_created, request_approved, request_rejected, grant_created, grant_extended, grant_revoked, grant_expired, access_attempt_allowed, access_attempt_denied, download_approved, download_denied. Include actor, authoriser, alternate authoriser/reason, target resource(s), workspace, actions, justification, start/end/expiry, IP/UA/request id, reason/result.

**Tests (required before implementation signoff):**
- Requester cannot self-approve; SA cannot self-authorise; alternate authoriser conflict/unavailability path.
- Default max 4 hours; no open-ended; extension creates new grant/request lineage; old grant unchanged.
- Per-request enforcement: expired/revoked mid-session denies next request.
- Resource-specific match only; wrong resource denied; whole-workspace denied.
- Download denied without separate download approval; allowed with it.
- Edit/delete/classification/ownership/user/permission/bulk export denied.
- Clearance/classification still enforced.
- Audit event emitted on every allow/deny.
- Existing ordinary `file_access_grants` behavior unchanged unless separately approved.

## 5. B3 — D3 submission lineage

### 5.1 Lineage data model and constraints (proposal)

No submission tables exist currently; proposal is additive.

| Field/table | Proposal | Constraint/purpose |
|---|---|---|
| `file_submissions.id` | PK | Immutable identity. |
| `submission_ref` | UK, generated at create | Never reused; new ref for every resubmission. |
| `prior_submission_id` | Nullable self-FK `file_submissions.id` ON DELETE RESTRICT | Direct lineage link. Null for first submission in chain. |
| `lineage_root_submission_id` | Nullable FK `file_submissions.id` ON DELETE RESTRICT | Stable chain root for queries/reporting. |
| `resubmission_no` | INT >= 0 | 0 for original, incremented per chain. |
| `superseded_by_submission_id` | Nullable FK to later submission, set only by controlled service event | Optional reverse pointer; not required if event-sourced. |
| `status` | controlled enum/check | Includes terminal statuses; `withdrawn_before_receipt` per D14. |
| `is_terminal` / terminal status rules | derived/service rule | Terminal rows immutable except non-semantic audit metadata prohibited. |
| `file_submission_events` | immutable event table | All state transitions, lineage, custody, receipt, correction, withdrawal. |

**Constraint rules:**
- `prior_submission_id <> id`.
- `prior_submission_id` must reference submission in same lineage chain and same source workspace/case context as policy defines.
- If `prior_submission_id` present, prior submission must be terminal and eligible for resubmission (`returned`, `rejected`, `cancelled`, or other approved terminal status; not accepted/active/pending receipt).
- `lineage_root_submission_id` equals self for root or root of prior chain.
- Unique `submission_ref`; no update/delete of historical submission rows; corrections/events append-only.

### 5.2 Prior-submission validation

Before creating resubmission:
1. Resolve prior submission by ID/ref in same authorized source workspace.
2. Verify status terminal and resubmission-eligible.
3. Verify actor authorized in submitting department workspace.
4. Verify no active non-terminal duplicate resubmission if policy requires one active child.
5. Verify lineage chain integrity (root/parent consistent).
6. Create new submission in single transaction with lineage event and reset fields.

### 5.3 Immutable terminal submission history

- Terminal statuses (`accepted`/`rejected`/`returned`/`cancelled`/`withdrawn_before_receipt` per approved model) cannot transition to non-terminal. 
- No overwrite of decision, receipt, custody, or lineage fields on terminal submission. 
- Corrections are new immutable events; if business correction requires new workflow, create new submission/resolution record per approved rules.
- Submitted records/content snapshots used for decision should be immutable or version-referenced.

### 5.4 Exact metadata eligible for prefill

**Eligible for prefill into a new draft/resubmission (copied as new editable values, not linked mutable state):**

| Field group | Eligible | Notes |
|---|---|---|
| Descriptive metadata | Title, description/subject, document type/category/requested file type, originating department metadata, comments/cover note draft text | Copied as new values; user may edit before submit. |
| Submission intent metadata | Submission type/intent where still applicable | Must be revalidated. |
| Attachments/content references | References to source-owned documents/attachments selected by submitter | Must be revalidated for access and current version/snapshot at resubmission time. |

**Not eligible for prefill/carry-over (must reset):** all custody, receipt, acknowledgement, decision, workflow ownership, and terminal outcome fields below.

### 5.5 Exact fields that must reset on resubmission

The new submission row must initialize/reset these fields (exact names TBD in approved schema; semantic fields mandatory):

| Group | Must reset / never carry over |
|---|---|
| Receipt | `received_at`, `received_by_user_id`, `physical_received_at`, `physical_received_by_user_id`, `receipt_status`, receipt remarks/evidence refs. |
| Custody | `custody_status`, `custody_location`, current handover refs, custody-sufficiency evidence, chain-of-custody projection fields. |
| Acknowledgement | `acknowledged_at`, `acknowledged_by_user_id`, acknowledgement notes/dispatch refs. |
| Decision | `decision`, `decision_at`, `decision_by_user_id`, `decision_remarks`, `returned_reason`, `rejection_reason`, acceptance/filing result refs. |
| Workflow/terminal | `status` = draft/submitted initial state per flow; `is_terminal` false; `terminal_at` null; `withdrawn_at/by/reason` null; `cancelled_at/by/reason` null. |
| CR result refs | `result_central_file_id`, `result_central_document_id`, `accepted_file_ref` etc. must be NULL. |
| Audit linkage exception | `prior_submission_id`/lineage refs are set; they are lineage, not carry-over of custody/decision state. |

### 5.6 Cross-workspace lineage visibility restrictions

- Lineage visible only within authorized workspace scope. Submitting department users can see their workspace’s submission chain metadata they are authorized for; they cannot gain CR workspace record content access through lineage.
- CR users can see lineage for submissions addressed to CR as part of CR workflow; cannot see departmental workspace records outside authorization.
- Reports must filter lineage by workspace/resource authorization before rendering.
- Audit/event APIs must not leak cross-workspace identifiers/content beyond authorized summary.

### 5.7 Reference generation and audit requirements

- New submission reference generated on every resubmission using approved numbering service; never reuse prior `submission_ref`.
- Reference generation occurs in transaction with uniqueness constraint/retry-safe allocator pattern.
- Audit events: `submission_created`, `submission_resubmitted`, `lineage_linked`, `prefill_applied`, `custody_reset_confirmed`, `submission_terminalized`, `resubmission_blocked`.

Minimum audit payload: prior_submission_id/ref, new_submission_id/ref, lineage_root, actor, timestamp, reason, eligible prefilled fields summary, reset-fields confirmation, source/target workspace IDs.

### 5.8 Concurrency, integrity, regression tests

- Concurrent resubmission attempts from same prior submission: only one allowed if policy requires; use DB unique/lock guard.
- Prior submission status changed concurrently: transaction recheck/lock prevents invalid lineage.
- Terminal immutability: updates to terminal submission fields rejected.
- Carry-over test: no receipt/custody/ack/decision fields copied.
- Lineage visibility: cross-workspace access denied.
- Reference uniqueness: no reuse across resubmissions.

## 6. B6 — D10 personal-file security remediation

### 6.1 Existing path map (current-state)

| Path | File / anchor | Current behavior | D10/B6 risk | Required disposition |
|---|---|---|---|---|
| Record model subject linkage | `app/models/records.py:110-112,138` `subject_user_id`, `subject_user` relationship. | Stores RMS user as personal-file subject. | Can be interpreted as auth linkage; enables self-access path. | Retain only as legacy non-authoritative metadata if approved; exclude from auth; migrate/add `subject_display_name`/`subject_employee_ref` in authorized implementation. |
| Personal-file view authorization | `app/security/authorization.py:84-95` | `if record_file.is_personal: if subject_user_id == user.id: return True ...` | **Direct violation of D10/B6.** Employee subject self-access. | Remove branch entirely. |
| Grants on personal files | `app/security/authorization.py:55-73,88,98-100`; `app/models/records.py:274-317` | Explicit grants may allow view/download. | If employee-subject users exist, grants could preserve self-access. | Review/grant cleanup: prohibit grants that create employee self-service; ordinary grants remain for authorized records personnel only per approved policy. |
| Dashboard personal-file count | `app/web/routes_main.py:40-69,99-111` | Non-`records.view_all` users see personal files where `subject_user_id == user.id`. | **Direct self-access visibility path.** | Remove subject filter; personal-file visibility must follow authorized workspace/role/capability model only. |
| Admin user management | `app/web/routes_admin.py` user create/edit/reset/deactivate. | Can create users generally; no employee-self-service route, but no explicit prohibition guardrails in UI/domain. | Operational risk of creating employee RMS accounts. | Add policy guardrails in authorized implementation: employees never receive RMS accounts/self-service via Personal Files; admin workflow must enforce role/eligibility policy. |
| Schema/tests encoding old behavior | `tests/test_authorization.py:93-147,149+`, `tests/test_schema.py` includes `file_access_grants`; initial migration has `subject_user_id` FK. | Tests assert subject can view own personal file. | Keeps prohibited behavior alive. | Update tests in authorized implementation phase; preserve history in docs/migration notes. |
| Docs/seed/reference behavior | `docs/PROJECT_AUDIT_AND_ARCHITECTURE.md`, `docs/PHASE1_REPORT.md`, `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`, `app/services/seed.py` permissions. | Legacy behavior documented/seeded. | Documentation drift; no runtime change by itself. | Update in authorized implementation/docs cleanup; frozen baselines remain unchanged. |

### 6.2 Retirement specification for `subject_user_id == user.id`

**Required removal points (authorized implementation scope):**
1. `app/security/authorization.py` — remove subject self-access branch in `can_view_record_file`; remove any equivalent in `can_download_record_file` or future helpers.
2. `app/web/routes_main.py` — remove `_visible_count` subject/self filter and personal-subject visibility logic.
3. Any future records routes/services/queries — must not filter “my personal files” by `subject_user_id`.
4. Any templates/UI components showing “My Personal File”/self-service subject views — remove/disable.
5. Any grant administration path allowing employee-subject self-grant — deny.
6. Tests asserting subject self-access — replace with denial tests.

**Required invariants after remediation:**
- `subject_user_id` is never evaluated in authorization predicates.
- `subject_employee_ref`/external employee identifiers are never authentication/authorization inputs.
- No route returns personal-file record/document content to a user solely because they are the subject.
- Records Officer/authorized records personnel access continues through approved workspace/role/capability/classification rules, not subject linkage.

### 6.3 Historical subject metadata preservation

| Data | Disposition |
|---|---|
| Existing `record_files.subject_user_id` | Preserve column/data during migration; mark legacy/non-authoritative; exclude from ORM auth queries and UI auth decisions. Optional later rename to `legacy_subject_user_id` only with approved migration. |
| Existing `subject_name` | Preserve; map/copy to `subject_display_name` per approved mapping rule where appropriate. |
| Personal-file records/events/audit | Preserve; no deletion. |
| Existing grants involving subject users | Review report required; revoke/disable grants that create employee self-access under approved change control, with audit trail. |

### 6.4 Avoiding unintended changes

- **Tracking:** No change to tracking permissions, movement, receipt, document routes, or `Document` authorization.
- **Non-personal records:** Department/workspace access rules may be refactored for B1, but B6 must not broaden or remove unrelated Records Officer/Admin access.
- **Audit/admin:** Audit routes remain admin/audit-permission protected; no new employee access.
- **Archive:** Archive access remains governed by archive/records rules; no subject self-access added.

### 6.5 B6 audit and test requirements

**Audit:** Log retirement migration decisions, grant review/revocation actions, subject-metadata migration mappings, and denied self-access attempts where observable.

**Tests:**
- Subject user cannot view/download own personal file, even with clearance and legacy `subject_user_id` present.
- Personal-file visibility requires authorized records/workspace role/capability + clearance; department membership alone insufficient.
- External subject ref fields do not create auth.
- Records Officer/Admin/authorized records personnel still access permitted personal files per approved rules.
- Dashboard/API/search do not expose “my personal file” to subject.
- Existing Tracking tests unchanged.

## 7. Proposed model and migration implications (proposals only)

> All items below are **proposals**, pending explicit implementation/migration authorization and B1-B3 spec approval.

| Area | Proposal | Migration note |
|---|---|---|
| B1 | Add `filing_workspaces` (if not already present in approved implementation phase), add `record_files.workspace_id`, `record_files.owning_department_id`, `record_files.originating_department_id`; retain legacy `record_files.department_id` temporarily. | Staged expand/backfill/enforce/contract. No direct copy from `department_id`. |
| B1 invariants | DB triggers or composite/discriminator strategy for workspace-type invariants; service validation mandatory. | MySQL trigger deployment reviewed carefully. |
| B2 | Add exceptional-access request/grant/resource/action/event tables; separate evaluator service. | Do not migrate `file_access_grants` rows automatically. |
| B3 | Add `file_submissions`, `file_submission_events`, lineage fields, custody reset behavior. | Additive; no existing submission data. |
| B6 | Add `subject_display_name`, `subject_employee_ref`; retain `subject_user_id` as legacy non-authoritative; remove auth use. | Preserve historical data; review/revoke self-access-enabling grants. |
| Compatibility | Keep `record_files.id`, `record_documents.id`, version/filing-link/archive FKs intact. | No PK/ID remap. |
| Rollback | Backup before each phase; additive rollback by feature disable where possible; restore-from-backup for destructive/cutover failures. | MySQL DDL transaction limits acknowledged. |

## 8. Service-level enforcement requirements (cross-cutting)

- **Deny by default** for protected resource access.
- **Workspace-first authorization**: resolve resource workspace, then evaluate assignment/capability, classification/clearance, and exceptional-access rules.
- **No metadata auth leak**: `owning_department_id`, `originating_department_id`, `subject_user_id`, `subject_employee_ref` never grant access.
- **Immutable history**: submission/custody/access/audit events append-only; corrections via new events.
- **Transactional integrity**: resubmission creation, custody reset, volume move, withdrawal/custody-resolution, and exceptional grant approval are atomic with audit/event writes.
- **Per-request exceptional enforcement**: expiry/scope/action/download checked every request.
- **Tracking isolation**: no Tracking schema/workflow/permission/reference behavior change.

## 9. Audit and test requirements (summary)

| Area | Audit | Tests |
|---|---|---|
| B1 | Mapping decisions, workspace assignment/changes, owning/originating metadata changes, denied access by workspace boundary. | Workspace invariants, CR NULL owning, departmental alignment, no auth from owning/originating, no direct `department_id` copy, legacy mapping reconciliation. |
| B2 | Request/approval/rejection/extension/revocation/expiry/access attempts, download approvals, alternate authoriser/conflicts. | 4-hour max, no open-ended, fresh extension, per-request checks, resource-specific scope, no whole-workspace, no prohibited actions/bulk export, clearance, existing grants unaffected. |
| B3 | Resubmission lineage, prefill summary, custody/receipt/ack/decision reset confirmation, terminal transitions. | New ref/row, prior terminal validation, immutable history, no carry-over, cross-workspace visibility, concurrency/uniqueness. |
| B6 | Self-access removal verification, legacy subject metadata mapping, grant review/revocation. | No subject self-access by `subject_user_id`; no “my personal file” dashboard/API; Records Officer/admin authorized access preserved; Tracking unchanged. |

## 10. Remaining unresolved questions and genuine blockers

| ID | Type | Item | Why unresolved / blocking | Needed before implementation |
|---|---|---|---|---|
| **Q-B1-1** | Requires clarification | Confirm B1-A (temporary legacy `department_id` retention) vs B1-B rename vs B1-C permanent. | Affects migration safety, ORM model shape, and rollback. | Explicit spec approval. |
| **Q-B1-2** | Requires clarification | MySQL invariant enforcement: E1 triggers vs E3 discriminator/composite FK. | DB complexity/privileges/maintainability differ. | Explicit spec approval. |
| **Q-B2-1** | Requires clarification | Classification/clearance override: deny always (recommended) or allow only by separate approved exception workflow. | D4/D5 do not explicitly authorize clearance override. | Security policy decision; recommend deny. |
| **Q-B2-2** | Requires clarification | Ordinary `file_access_grants` future: retain, phase out, or map read-only after D4/D5 introduction. | Affects permission model and backward compatibility. | Explicit implementation-scope decision. |
| **Q-B3-1** | Requires clarification | Exact terminal statuses eligible as resubmission parents (`returned/rejected/cancelled` confirmed; others?). | State machine detail needed for constraints/tests. | Workflow/spec approval. |
| **Q-B6-1** | Requires clarification | Handling existing live grants to subject users / employee-subject accounts: revoke, disable, or migration review report only. | Operational impact; must not preserve self-access. | Approved remediation plan. |
| **B4** | Genuine blocker | No implementation/migration authorization. | Specs/proposals cannot be executed. | Explicit implementation-phase scope and migration-readiness approval. |
| **B5** | Genuine blocker | T1–T7 separation. | Prevents accidental Tracking redesign. | Maintain D11 boundary; separate Tracking decision package. |

## 11. Clear statement — what remains to be approved before implementation can begin

Before any Filing implementation starts, the following must be explicitly approved:

1. **This B1/B2/B3/B6 spec package** (or an approved revision), including selected options for Q-B1-1, Q-B1-2, Q-B2-1, Q-B2-2, Q-B3-1, Q-B6-1. No silent decisions.
2. **Implementation authorization and phase scope** — limited, additive, C1-A/C2-A compatible, preserving IDs/FKs/history; no Tracking T1–T7 work.
3. **Migration-readiness approval** — verified backup/restore on backup copy, expand/contract plan, legacy mapping/reconciliation reports for `department_id` and `subject_user_id/grants`, rollback plan, MySQL DDL safety review.
4. **Security-remediation approval for B6** — explicit authorization to remove subject self-access paths and review/revoke affected grants, with regression tests.
5. **Test/acceptance gate approval** — required B1-B3/B6 tests plus baseline 89-test regression and Tracking isolation checks.

**Until those approvals are given, this document remains documentation/specification only.** No code, models, migrations, tests, or databases may be changed, and no SQL/migrations may be executed.