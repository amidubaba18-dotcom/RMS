# B3 — Submission and Resubmission Lineage Specification (Draft)

**Status:** Draft specification resolution — **documentation only**. **Not implementation authorization. Not migration authorization. No code, schema, migration, test, workflow, or database changes made.**  
**Date:** 2026-11-25  
**Phase:** B3 specification resolution (after Phase 1 closure; B1 and B2 specification baselines approved).  
**Frozen baselines unchanged:** `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3; `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`; `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`; closed Phase 1 Filing foundation baseline.  
**Related baselines/references (read-only):** `docs/FILING_DECISIONS_REGISTER.md` D3, D6, D7, D9, D12, D14; `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md`; `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`; `docs/B2_EXCEPTIONAL_ACCESS_SPECIFICATION.md`; `docs/B1_B2_B3_B6_TECHNICAL_SPECIFICATION_RESOLUTION_PACKAGE.md` §5.  
**Scope:** Filing submission and resubmission lineage specification only. No Tracking redesign (D11/T1–T7). No B6 implementation.

## 1. Purpose

Define implementation-ready semantics for controlled submissions from departmental workspaces to Central Records, especially original-vs-resubmission identity, immutable terminal history, permitted prefill/carry-forward, physical custody/reset rules, and safe outcome visibility. This document is a specification baseline candidate only; it does not authorize implementation.

## 2. Preserved approved decisions

| Decision | Rule preserved |
|---|---|
| D3 | Returned, rejected, or cancelled resubmission creates a **new submission record and reference**; original submission and terminal outcome remain immutable; explicit lineage/provenance required; metadata may be reused/prefilled for convenience only as new values; custody/receipt/acknowledgement statuses must never carry over; physical originals require the custody/receipt process again; UI/reports distinguish original vs resubmission. |
| D6 | Physical original custody explicitly recorded with immutable events; each handover records releasing person, receiving person, responsible officers, timestamp, condition/remarks; CR physical receipt does **not** transfer ownership; corrections are explicit auditable events; resubmissions follow D3. |
| D7 | Ownership transfer is deferred; `transfer_request`, if represented, is intent-only; recording it must not change ownership, workspace assignment, access permissions, physical custody, or filing responsibility. |
| D9 | Initial model assumes exactly one active Central Records workspace; departmental workspaces isolated; no reciprocal access. |
| D12 | Originating department metadata is descriptive/reporting only; submission to CR does not grant submitting department access to CR filing record. |
| D14 | `withdrawn_before_receipt` is terminal; no fabricated receipt; direct withdrawal only when physical receipt is `not_applicable` or `not_received`; awaiting/in-transit/uncertain custody requires recall/custody-resolution process before terminal withdrawal/correction return; history immutable; resubmission follows D3. |
| B1 | Workspace is the primary security boundary; source/target workspaces must be resolved by `filing_workspaces` identity and active eligibility rules. |
| B2 | Exceptional access is separate, time-bound, resource-scoped, and never routine workspace access; submission lineage visibility must not bypass B2. |

## 3. Current-state evidence and boundary

| Area | Current state | Constraint |
|---|---|---|
| Filing foundation | Phase 1 closed; `/filing` is a generic server-side protected landing page with no workspace/record data or workflows. | Do not modify closed Phase 1 baseline in B3. |
| Submission tables | No current `file_submissions`, `file_submission_items`, or `file_submission_events` tables/models in the Phase 1/2 schema baseline. | Any future submission tables require explicit implementation/migration authorization. |
| Tracking | `documents`, `document_movements`, `document_receipts`, `tracking_attachments`, and `document_filing_links` exist and are working. | No Tracking schema/workflow/permission/reference change (D11). Filing submissions must remain compatible with `document_filing_links`; no silent Tracking behavior change. |
| Archive | `archive_transfers/retrievals/disposals` depend on `record_files.id`. | No PK/ID remap or archive chain change. |
| Workspace | B1 defines workspace identity and active-workspace rules. | Submission source must be departmental and match source department; target must be active Central Records; submission does not grant reciprocal workspace access. |

## 4. Submission identity and boundaries

### 4.1 Source/target rules

| Rule | Specification |
|---|---|
| Source | Submission originates only from an authorized departmental workspace; `source_department_id` must match the source workspace's departmental identity. |
| Target | Submission targets the active Central Records workspace only (D9); inactive or departmental target workspaces are denied for submission. |
| Boundary | Controlled submission is the only department-to-CR transfer path. Submitting to CR does not grant departmental users CR workspace access or CR record access. |
| Ownership | Submission acceptance, receipt, or filing result does not transfer departmental ownership (D7). |
| CR authority | Records Officers/authorized CR personnel control receipt, review, decision, acceptance, and filing; departmental users cannot review/accept in CR. |

### 4.2 Canonical submission identity

Each submission is an independent record with immutable identity:

| Element | Rule |
|---|---|
| `id` | Immutable primary identity (BIGINT or approved equivalent). |
| `submission_ref` | Globally unique, immutable, generated at creation; never reused. Every resubmission gets a new reference. |
| `source_workspace_id`, `target_workspace_id` | Immutable after creation; source/target integrity enforced by service/DB constraints in any future implementation. |
| `submitted_by_user_id`, `submitted_at` | Immutable actor/time of original submission creation for that record. |
| `status` | Controlled status; transitions only through authorized events; terminal statuses immutable. |

## 5. Q-B3-1 — Exact terminal statuses eligible as resubmission parents

### 5.1 Recommended resolution

**Approve Q-B3-1 as follows:** a prior submission may be used as a resubmission parent only if it is **terminal, resubmission-eligible, and custody-resolved**.

| Status | Eligible as resubmission parent? | Notes |
|---|---|---|
| `returned_for_correction` (D3 "returned") | **Yes** | Must not leave physical custody unresolved; if CR received original, return/custody resolution must be recorded first. |
| `rejected` | **Yes** | Decision/reason/actor/time required; custody resolved. |
| `cancelled` | **Yes** | Only valid after CR administrative receipt under the approved state model; pre-receipt closure must use `withdrawn_before_receipt`, not `cancelled`; custody resolved. |
| `withdrawn_before_receipt` | **Yes** | D14 terminal status; no fabricated CR receipt; direct withdrawal only when physical receipt is `not_applicable` or `not_received`; awaiting/in-transit cases require recall/custody-resolution before terminal status. |
| `accepted` | **No** | Accepted is terminal but not a D3 resubmission parent. Any amendment/replacement of an accepted filing requires a separate approved workflow; do not silently treat it as resubmission. |
| `submitted`, `received`, `under_review` | **No** | Non-terminal; cannot be parent. |
| Any awaiting-receipt / in-transit / unresolved-custody terminal attempt | **No** | Blocked until custody resolution is recorded. |
| Unknown/future status | **No** | Deny by default until explicitly approved. |

### 5.2 Parent validation before resubmission creation

1. Resolve parent by ID/ref in the authorized **source workspace** only.
2. Verify actor is authorized in that departmental workspace.
3. Verify parent status is in the eligible set above.
4. Verify no unresolved physical custody/receipt condition remains.
5. Verify no active non-terminal child resubmission already exists (recommended: one active child per parent; branching requires separate approval).
6. Verify lineage chain/root consistency.
7. Create new submission, lineage link, prefill summary, and reset confirmation in a single audited transaction.

## 6. Original vs resubmission identity and lineage

### 6.1 Required lineage fields (future schema proposal)

| Field | Purpose |
|---|---|
| `prior_submission_id` | Nullable self-FK to the immediate parent submission; NULL for original; `prior_submission_id <> id`. |
| `lineage_root_submission_id` | Stable root of the chain; self for root, inherited from parent otherwise. |
| `resubmission_no` | 0 for original; incremented per chain. |
| `superseded_by_submission_id` | Optional reverse pointer to later submission, set only by controlled service event; not required if event-sourced. |
| `lineage_event` | Immutable event recording prior/new IDs/refs, actor, timestamp, reason, source/target workspace, prefill summary, and reset confirmation. |

### 6.2 Lineage rules

- Every resubmission creates a new submission row and new `submission_ref`; no reuse of parent reference.
- Parent row is never mutated to non-terminal status; no overwriting of decision, receipt, custody, acknowledgement, or terminal outcome fields.
- Corrections are appended as immutable events; if a business correction requires a new submission outcome, create a new submission in the chain per D3.
- Chain is linear by default. Additional child from the same parent while an active child exists is blocked by default; branching/forking requires explicit policy approval.
- Lineage reports distinguish original vs resubmission by `submission_ref`, `resubmission_no`, parent/root links, and terminal outcome labels.

## 7. Immutable history of terminal submissions

### 7.1 Terminal statuses

`accepted`, `rejected`, `returned_for_correction`, `cancelled`, and `withdrawn_before_receipt` are terminal. Terminal submissions cannot transition back to active/non-terminal states.

### 7.2 Immutable fields after terminalization

Decision fields, receipt fields, custody facts/history, acknowledgement fields, terminal reason/actor/time, lineage links, and result references must not be silently overwritten. Corrections require append-only events referencing the prior event with actor, timestamp, reason, and correction details.

### 7.3 Required immutable event coverage

`submission_created`, `submission_submitted`, `submission_received` (administrative), `review_started`, `decision_recorded`, `returned_for_correction`, `rejected`, `cancelled`, `withdrawn_before_receipt`, `physical_receipt_recorded`, `physical_return_recorded`, `custody_resolution_recorded`, `resubmission_created`, `lineage_linked`, `prefill_applied`, `custody_reset_confirmed`, and `resubmission_blocked`.

Storage mechanism is not approved by this document: event types may be represented in `file_submission_events` and/or a separately approved append-only custody-event structure. No table addition is authorized here.

## 8. Prefill / carry-forward rules

### 8.1 Eligible for prefill (new editable values only)

| Field group | Eligible | Notes |
|---|---|---|
| Descriptive metadata | Title, description/subject, document type/category/requested file type, cover note/draft text. | Copied as **new values** into the resubmission draft; submitter may edit; no shared mutable link to prior submission. |
| Origin metadata | `originating_department_id`/descriptive provenance. | Metadata only; never access authority (D12). |
| Submission intent | Submission type/intent where still applicable. | Revalidated at resubmission. |
| Source-owned content references | Attachments/documents selected by submitter from source workspace. | Revalidate authorization, existence, and current version/snapshot at resubmission; capture new reference/snapshot; no stale mutable state. |

### 8.2 Never carried forward (always reset)

| Group | Must reset on new submission |
|---|---|
| Administrative receipt | `received_at`, `received_by_user_id`, receipt remarks/evidence. |
| Physical receipt/custody | `physical_received_at/by`, `physical_receipt_status`, `custody_status`, custody location/handover current-state refs, custody-sufficiency evidence, chain-of-custody projections. |
| Acknowledgement | `acknowledged_at/by`, acknowledgement notes/dispatch refs. |
| Decision/outcome | `decision`, `decision_at/by`, decision remarks, rejection/return/cancellation/withdrawal reasons, terminal timestamps/actors. |
| CR result refs | `result_central_record_file_id`, `result_central_record_document_id`, accepted file/document references. |
| Workflow/terminal flags | status returns to initial draft/submitted state; terminal flags false/null. |
| Lineage exception | `prior_submission_id`, `lineage_root_submission_id`, `resubmission_no`, and lineage event are set — these are lineage, not state carry-over. |

**Core rule:** Prefill copies only descriptive/source-owned inputs as new values. No prior receipt, custody, acknowledgement, decision, or CR result fact becomes true in the new submission.

## 9. Physical custody and receipt rules

### 9.1 Reset on resubmission

- New submission always starts with fresh custody/receipt/acknowledgement state.
- If a physical original is resubmitted, it must undergo the full custody and receipt process again (D3/D6); no prior receipt fact is reused.
- If no physical original is involved, reset to `not_applicable` per new submission type; do not inherit prior physical status.

### 9.2 Handover evidence

- Each physical handover records releasing person, receiving person, responsible officers, timestamp, condition, remarks, and actor; history is append-only.
- CR physical receipt does not transfer ownership (D6/D7).
- Once physical receipt is recorded, the fact is not silently cleared; corrections are explicit events.

### 9.3 Terminal transitions and unresolved custody

- `withdrawn_before_receipt`: direct only when physical receipt is `not_applicable` or `not_received`; no fabricated `received_by_user_id/received_at`; awaiting/in-transit/uncertain custody blocks direct terminal withdrawal until recall/custody-resolution events establish a resolved outcome (D14).
- `returned_for_correction`, `rejected`, `cancelled`: must not leave a received physical original untracked; if CR has received the original, record return or approved custody resolution before terminal transition.
- Pre-receipt closure uses `withdrawn_before_receipt`, not `cancelled`.
- Any terminal status with unresolved physical custody is blocked.

## 10. Departmental outcome visibility without CR access

### 10.1 Outcome projection

Authorized departmental submitters may see only a **departmental workspace-scoped outcome projection** of submissions they are authorized for:

- `submission_ref`, source workspace, submitted actor/time, current/terminal status.
- Decision outcome, reason, decision actor/time.
- Withdrawal reason, initiating user, authorising actor where required, timestamp, and custody-resolution evidence reference where applicable.
- Timeline of submission events scoped to that submission.
- Lineage summary: parent/ref, resubmission number, chain root/ref.

### 10.2 Prohibited exposure

- No Central Records workspace navigation, list/query access, or record/document detail access from submission lineage.
- No CR record/document content, versions, attachments, issuance, custody location detail beyond the submission's own recorded custody events, or internal CR workflow queues.
- No cross-workspace report/join that reveals CR-only records through originating/lineage metadata.
- No click-through to CR result file/document from departmental outcome view by default. Any result reference shown must be explicitly approved as read-only, non-navigational metadata and must not grant access.
- No ability for departmental users to review/accept/reject/return/cancel CR-side workflow decisions.

### 10.3 CR visibility

CR personnel may see submissions addressed to CR as part of CR workflow and lineage, but do not gain departmental workspace access by receiving a submission. Reports/audit/event APIs must filter by workspace/resource authorization before rendering.

## 11. Future audit requirements

Required audit events include those listed in §7.3 plus `access_attempt_denied` for unauthorized submission/lineage/outcome access attempts.

Minimum payload: prior/new submission IDs/refs, lineage root, actor, timestamp, reason, source/target workspace IDs, decision/outcome, allowed prefill field summary, reset-field confirmation, physical custody event references, and authorization result.

Audit writes for sensitive transitions are mandatory; implementation must define fail-closed behavior if audit writing fails (consistent with B2 fail-closed principle for sensitive access).

## 12. Future concurrency and integrity requirements

- Concurrent resubmission attempts from the same parent: only one allowed by default; use transaction locking/unique guard in any future implementation.
- Parent status change concurrently with resubmission creation: recheck/lock parent before commit; deny if parent no longer eligible.
- Terminal immutability enforced; no update of terminal semantic fields.
- Reference generation retry-safe; no duplicate/reused `submission_ref`.
- No carry-over of receipt/custody/ack/decision fields; tests must assert reset state.
- Outcome projection must not expose CR workspace data; tests must assert denied CR access after submission and after resubmission.

## 13. Compatibility and regression constraints

| Area | Constraint |
|---|---|
| Tracking (D11) | No Tracking schema/workflow/reference/permission change. Preserve `document_filing_links` compatibility; filing result linking remains separate from submission lineage. |
| Archive | No archive FK/chain change; no `record_files.id` remap. |
| B1 | Workspace identity/source-target validation and active workspace rules apply. |
| B2 | Exceptional access does not provide submission workflow authority or CR workspace access; lineage visibility cannot bypass B2. |
| Phase 1 | `/filing` foundation remains closed/unchanged; B3 is spec-only. |

## 14. Decision point for approval

| ID | Decision needed | Recommendation |
|---|---|---|
| Q-B3-1 | Exact terminal statuses eligible as resubmission parents. | **Approve §5.1:** `returned_for_correction`, `rejected`, `cancelled`, and `withdrawn_before_receipt` are eligible when terminal and custody-resolved; `accepted`, active/non-terminal, unresolved-custody, and unknown statuses are not eligible. |

## 15. Required future acceptance tests (before implementation signoff)

1. New submission/ref created for every resubmission; original parent unchanged.
2. Only eligible terminal statuses can be resubmission parents; accepted/active/unresolved-custody parents denied.
3. Terminal submission semantic fields immutable; corrections append-only.
4. Prefill copies only allowed metadata as new editable values; no shared mutable state.
5. Receipt/custody/acknowledgement/decision/CR-result fields reset; physical original requires new custody/receipt process.
6. `withdrawn_before_receipt` has no fabricated receipt; awaiting/in-transit custody blocks direct withdrawal/correction return until resolution events.
7. Departmental submitters see only scoped outcome projection; no CR workspace/content/queue access.
8. CR users gain no departmental workspace access from submissions.
9. Lineage/report/audit APIs filter by workspace/resource authorization; no cross-workspace leakage.
10. Concurrent resubmission attempts serialized/blocked per policy; reference uniqueness enforced.
11. All required events emitted with actor/time/reason/source/target/resource context.
12. Tracking, Archive, Phase 1 baseline, and existing tests unaffected.

## 16. B3 Freeze Note

Approved as B3 specification baseline on 2026-11-25 (user decision). Q-B3-1 accepted: eligible resubmission parents are `returned_for_correction`, `rejected`, `cancelled`, and `withdrawn_before_receipt`, only when terminal and custody-resolved. `accepted`, active/non-terminal submissions, submissions with unresolved custody, and unknown/future statuses are ineligible unless explicitly approved later.

Retained safeguards: every resubmission must create a new submission identity and reference; the original submission remains unchanged; every new submission undergoes fresh administrative receipt, acknowledgement, and physical-custody processing, with no inheritance of prior receipt/custody facts. Departmental outcome visibility is restricted to the scoped outcome projection and never grants Central Records workspace/content access.

This document remains documentation-only; no schema, migration, code, workflow, or database implementation is authorized by this freeze.