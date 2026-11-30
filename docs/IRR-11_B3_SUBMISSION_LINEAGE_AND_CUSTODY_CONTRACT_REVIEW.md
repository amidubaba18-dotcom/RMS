# IRR-11 — B3 Submission Lineage and Custody Contract Review (Stage 1 — Documentation Only)

**Revision:** Revision 4 — narrow `not_received` custody clarification for never-dispatched originals.  
**Status:** Stage 1 documentation-only review produced for user review. IRR-11 remains **Open**. This is **not** Stage 2 approval, **not** implementation authorization, and **not** migration authorization.  
**Type:** Documentation-only review. **No code, model, schema, Alembic migration, database inspection, database write, seed execution, test, workflow, frozen-specification change, or Phase 1 change was performed.**  
**Date:** 2026-11-25  
**Source gate:** `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md` §8 — IRR-11 B3 submission lineage and custody contract.  
**Related findings:** `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md` §IRR-11; `docs/B3_SUBMISSION_RESUBMISSION_LINEAGE_SPECIFICATION.md`; `docs/FILING_DECISIONS_REGISTER.md` D3, D6, D7, D9, D11, D12, D14; `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md`; `docs/B1_B2_B3_B6_TECHNICAL_SPECIFICATION_RESOLUTION_PACKAGE.md` §5; `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3 §§1.2.16–1.2.18; `docs/IRR-06_STATUS_MAPPING_EVIDENCE_REPORT.md`.  
**MySQL reference basis (read-only):** no new MySQL reference review was performed for this Stage 1 report; database-specific verification remains implementation-time work.

## Revision history

| Revision | Date | Change |
|---|---|---|
| 1 | 2026-11-25 | Initial Stage 1 documentation-only review. |
| 2 | 2026-11-25 | Focused clarifications only: canonical `prior_submission_id` authority; derived/validated `lineage_root_submission_id` and `resubmission_no`; optional reverse pointers; corroborating lineage events; lineage-conflict blocking; custody continuity, current custodian/location, and no simultaneous active holders; removal of `access_attempt_denied` from the submission business-event stream; reference collision, transaction-failure, client-retry, idempotency, and exposure rules; and authoritative-versus-supplementary event classification. No B3-required event coverage was removed and no new receipt or handover event types were invented. |
| 3 | 2026-11-25 | Final narrow clarifications only: lineage events cannot establish or repair the canonical parent-child edge; custody chains require an evidenced starting custodian/location and documented dispatch/handover; idempotency keys require defined requesting actor/workspace, operation scope, payload binding, and sufficient retention; and `resubmission_blocked` is limited to authorized business-workflow rejections, with unauthorized access recorded only as security/audit evidence. No design expansion or new event types. |
| 4 | 2026-11-25 | Narrow `not_received` custody correction only: distinguished an original that was dispatched from an original that never left the department, with corresponding integrity checks and implementation-time verification requirements. No other design section was reopened and no dispatch event is invented. |

## 1. Executive conclusion

B3 and the approved D3/D6/D14 rules are authoritative. The settled policy direction is clear: every resubmission creates a new submission and new `submission_ref`; the prior terminal submission remains immutable; receipt, custody, acknowledgement, decision, and CR result fields never carry forward; physical originals must undergo a fresh custody and receipt process; and departmental outcome visibility must never become Central Records workspace or content access.

The unresolved IRR-11 issue is the concrete event/storage and reset contract: which lineage fields and event types are authoritative, how physical custody handovers are represented, what exact evidence makes a parent submission custody-resolved, how references are safely generated, how one active child per parent is enforced, how acknowledgement resets are recorded, and how inconsistent histories are detected and handled.

The safe Stage 1 review position is:

1. **Submission lineage is not physical custody or ownership.** Lineage proves chain relationships only. It does not prove receipt, custody, acknowledgement, acceptance, or ownership.
2. **There is one canonical parent-child relationship.** `prior_submission_id` is the single authoritative immutable parent-child edge on the child submission. Root IDs, resubmission numbers, reverse pointers, and lineage events are derived, optional, or corroborating artifacts; they are not competing sources of truth.
3. **Receipt, acknowledgement, acceptance, and custody remain distinct.** Each requires its own state and event evidence.
4. **A custody-resolved parent requires evidence, not just a status value.** Current-state fields are projections; immutable events and required evidence are the source of truth.
5. **Physical custody must be continuous.** Each handover must reconcile with the next unless an independently evidenced custody transition explains the difference. The current custodian and physical location must be identifiable whenever the original is outside Central Records, and conflicting simultaneous active custody holders must block resolution.
6. **Every resubmission must be a fresh submission identity.** No prior receipt, custody, acknowledgement, decision, or CR result fact may be copied as current truth.
7. **The one-active-child rule must be enforced transactionally.** Concurrent resubmissions must serialize or be denied; no duplicate `submission_ref` may be issued.
8. **Reference generation must fail closed on collision, transaction failure, or unsafe retry.** A committed reference is never reused, is not externally exposed before commit, and repeated client requests must not create duplicate submissions.
9. **Security-denial logging is separate from business-event history.** Denied access attempts belong in the appropriate security/audit mechanism, not in a submission’s authoritative business-event stream. An unauthorized user must never write directly to submission event history.
10. **Fail closed on missing or contradictory evidence.** Ambiguous lineage/custody histories must block resubmission and relevant terminal transitions until reviewed through append-only correction events.
11. **IRR-11 remains Open** until the user approves a Stage 2 design direction. Exact DDL, enum values, table additions, triggers, service code, tests, and database work remain unauthorized.

## 2. Review basis and boundaries

### 2.1 Materials reviewed

This review used read-only inspection of existing documentation only:

- B3 frozen specification and freeze note.
- D3, D6, D7, D9, D11, D12, and D14 in the decisions register.
- D1–D14 reconciliation addendum entries for D3, D6, D7, D14, and submission/custody enforcement.
- B1/B2/B3/B6 technical resolution package §5.
- Frozen v2.5.3 `file_submissions`, `file_submission_items`, and `file_submission_events` sections.
- Original IRR-11 readiness finding.
- IRR-11 work-package requirements.
- IRR-06 status-mapping direction for interaction with submission statuses.
- IRR-09 workspace guard boundary and IRR-10 Stage 2-only resolution boundary.

### 2.2 Boundaries preserved

Nothing in this review:

- approves IRR-11;
- authorizes implementation, migration, DDL, triggers, tests, seeds, workflows, or database operations;
- changes B3, D3, D6, D14, or any frozen specification;
- creates submission tables, models, routes, permissions, or services;
- modifies Tracking, Archive, IRR-09 guards, IRR-10 exceptional-access design, or the closed Phase 1 foundation;
- appoints an exceptional-access authoriser or any other authority;
- treats IRR-06 record-file status mapping as submission-status authority;
- introduces a new receipt or handover event type;
- assumes an existing submission-numbering registry or approves a new `submission_ref` format.

Employees must never receive RMS accounts or direct RMS access. Central Records remains exclusively managed by authorised Records Officers. B1 workspace isolation and B2 exceptional-access restrictions remain unchanged. A submission to Central Records does not grant the submitting department access to Central Records workspaces, records, or documents.

## 3. Current-state findings and conflicts

| Area | Current state | Conflict / IRR-11 implication |
|---|---|---|
| Submission tables | No current submission tables exist in the Phase 1/2 baseline. | Any future tables are additive implementation work requiring separate Stage 3 authorization. |
| Frozen `file_submissions` | Defines `submission_ref` global UK, type/intent, physical receipt status, submission status, decision fields, acknowledgement note, and result refs. | It has no lineage columns, no active-child guard, and no normalized custody handover detail. |
| Frozen `file_submission_events` | Append-only, `VARCHAR(50)` `event_type`, `from_status`, `to_status`, `actor_user_id`, `remarks`, timestamps. | B3 requires a wider event set; package §5.7 lists a shorter/different set. Exact event-type value set is unresolved. |
| B3 §7.3 | Requires `submission_created`, `submission_submitted`, `submission_received`, `review_started`, `decision_recorded`, terminal events, physical receipt/return/resolution events, lineage events, prefill/reset events, and `resubmission_blocked`. | Storage mechanism is explicitly not approved; B3 allows `file_submission_events` and/or a separately approved custody-event structure. |
| Package §5.7 | Lists seven audit events: `submission_created`, `submission_resubmitted`, `lineage_linked`, `prefill_applied`, `custody_reset_confirmed`, `submission_terminalized`, `resubmission_blocked`. | This is not the same as B3 §7.3. It cannot silently replace the B3 set. Overlapping events require explicit authority classification. |
| Canonical lineage authority | B3 and package §5 refer to `prior_submission_id`, `lineage_root_submission_id`, `resubmission_no`, reverse pointers, and lineage events without designating a single authoritative parent-child edge. | This review identifies `prior_submission_id` as canonical and immutable. Other fields/events are derived, optional, or corroborating only. Conflicts block processing. |
| D6 / addendum | Require immutable custody events with releasing person, receiving person, responsible officers, timestamp, condition/remarks, before/after custody, and correction-of-event reference. | Frozen design has only `physical_custody_note` and generic submission events. A custody-event representation must be selected or explicitly reconciled. Continuity between handovers must also be validated. |
| Custody continuity | Earlier draft stated handover content and transitions but did not explicitly require receiving/releasing custodian continuity or identifiable current custodian/location outside CR. | This review adds continuity validation without inventing new receipt or handover event types. Missing or contradictory continuity leaves custody unresolved. |
| Acknowledgement reset | B3 requires acknowledgement fields to reset; event list has `custody_reset_confirmed` but no explicit acknowledgement reset event. | Every resubmission needs explicit acknowledgement-reset evidence; exact event name/payload is unresolved. |
| `withdrawn_before_receipt` | Approved by D14 and B3 Q-B3-1; frozen design text still describes it as recommended/pending approval. | Approved decisions control. Frozen wording is documentation drift only; do not edit the frozen spec in this review. |
| IRR-06 | Approves conservative record-file status mapping direction only; `active → open` is not proven. | IRR-06 does not alter submission statuses or parent eligibility. Its uncertainty must not be used to infer terminal/resubmission status. |
| One-active-child | B3 recommends one active child per parent; package suggests a DB unique/lock guard. | Frozen schema has no guard. Exact guard mechanism and branching policy remain unresolved. |
| `submission_ref` | B3 requires globally unique, immutable, generated-at-creation, never reused; package says approved numbering service with retry-safe allocator. | Exact format, prefix/namespace, collision handling, client-retry/idempotency, transaction failure handling, and external exposure point remain unresolved. Do not assume the `file_reference` prefix registry applies to submissions. |
| Security-denial logging | Earlier draft proposed `access_attempt_denied` in the submission business-event stream. | Denied access attempts must use the appropriate security/audit mechanism. Business-event history must not be written by unauthorized users. B2 fail-closed audit is preserved. |
| Outcome visibility | B3 allows only scoped departmental outcome projection and no CR click-through by default. | Frozen `file_submissions` has CR result refs. Field allowlist and non-navigational display rules remain unresolved. |

## 4. Settled requirements that must not be weakened

The following are settled by B3, D3, D6, D7, D14, and prior approvals:

- Returned, rejected, cancelled, and `withdrawn_before_receipt` submissions are resubmission-eligible only when terminal and custody-resolved.
- `accepted` is not a resubmission parent.
- Active/non-terminal, unresolved-custody, unknown, and future-status submissions are not eligible parents.
- Every resubmission creates a new submission row and new `submission_ref`.
- The original parent and its terminal outcome remain immutable.
- Corrections are append-only events; historical approval/status/custody facts are never silently overwritten.
- Only descriptive/source-owned metadata may be prefilled as new editable values.
- Administrative receipt, physical receipt/custody, acknowledgement, decision, and CR result references never carry forward.
- Physical originals require a fresh custody and receipt process.
- CR physical receipt does not transfer ownership.
- `transfer_request` cannot become `accepted` in the initial workflow; recording it changes no ownership, access, workspace, custody, or filing responsibility.
- Direct `withdrawn_before_receipt` is prohibited when physical original custody is awaiting, in transit, uncertain, or unresolved.
- Awaiting-receipt withdrawal or correction return requires recall/custody-resolution events before terminal status.
- Departmental users receive only a workspace-scoped outcome projection; no CR workspace, record content, queue, or click-through access by default.
- Tracking remains separate and unchanged; `document_filing_links` compatibility is preserved.
- Archive history and existing record identities remain unchanged; no `record_files.id` remap.
- B1 workspace isolation and B2 exceptional-access controls remain unchanged.
- Phase 1 remains closed and unchanged.

## 5. Submission lineage fields and parent-child relationships

### 5.1 Proposed lineage field direction

No storage design is approved. The following logical fields are proposed for Stage 2 consideration.

**Canonical authority:** the single authoritative parent-child relationship is `prior_submission_id` on the child submission pointing to its immediate parent. It is immutable once established. `NULL` is permitted only for the first submission in a chain. No other field, pointer, projection, or event creates an alternative parent-child edge. A `lineage_linked` event cannot establish, substitute for, or repair a parent-child relationship when the canonical database edge is absent or different. If the event disagrees with `prior_submission_id`, the canonical edge controls for authority and the disagreement blocks processing as an integrity exception; the event is evidence to be reconciled, not authority to mutate the edge.

| Logical field | Authority | Purpose |
|---|---|---|
| `id` | Identity only | Immutable submission identity. |
| `submission_ref` | Identity label only | Immutable globally unique reference; new value for every resubmission. |
| `prior_submission_id` | **Canonical parent-child edge** | Immediate parent; NULL for original; immutable once set; must not equal self. |
| `lineage_root_submission_id` | Derived projection | Stable root of the chain; self for root, otherwise inherited from and validated against the canonical parent chain. |
| `resubmission_no` | Derived projection | 0 for original; otherwise validated as parent `resubmission_no + 1`. |
| `superseded_by_submission_id` | Optional reverse projection | Not necessary for lineage authority; if used, must point back to the canonical child and must not create a competing parent relationship. |
| `lineage_event_id` / immutable lineage event | Corroborating evidence | Records parent/child IDs and refs, actor, time, reason, source/target workspaces, prefill summary, and reset confirmation. It corroborates the canonical edge but does not replace it. |

Exact column names, FK declarations, indexes, generated columns, and constraint syntax remain implementation-time work.

### 5.2 Parent-child rules

Proposed rules:

- A parent must be resolved by immutable ID/ref in the authorized source departmental workspace.
- The actor must be authorized in that source workspace; CR receipt or review authority does not create resubmission authority.
- The parent must be terminal, resubmission-eligible under B3 Q-B3-1, and custody-resolved.
- The canonical edge is the child’s `prior_submission_id`; it is set once at creation and is never mutated to create a different parent.
- `lineage_root_submission_id`, where persisted, must be derived from the canonical chain: self for the root, otherwise identical to the parent’s lineage root.
- `resubmission_no`, where persisted, must be derived from the canonical chain: 0 for the root, otherwise exactly one greater than the parent’s value.
- A reverse pointer, where used, is optional and must equal the child ID whose canonical `prior_submission_id` points back to the parent. It is not required to establish lineage.
- An immutable `lineage_linked` event must corroborate the canonical parent/child IDs and refs but must not be treated as an alternative source of the parent-child edge. It cannot create, establish, or repair the relationship if `prior_submission_id` is absent, different, or invalid; such a conflict blocks processing and requires append-only reconciliation under separately authorized review.
- The child must preserve the same lineage root inherited from the parent.
- The parent row is never mutated to non-terminal status.
- A child must not become the parent of a cycle; self-parent and cycles are denied by validating the canonical edge chain.
- Lineage reports distinguish original from resubmission and must not render CR-only data.
- Branching/forking from the same parent is not authorized by default. Any later sibling/branch policy requires separate approval.

Lineage is chain metadata only. It does not prove that a physical original was received, acknowledged, accepted, or owned by Central Records.

### 5.3 Conflicting lineage evidence

Any disagreement involving the canonical edge blocks further lineage-dependent processing. Conflicts include:

- `prior_submission_id` disagrees with the `lineage_linked` event parent/child IDs or refs;
- persisted `lineage_root_submission_id` does not match the root derived from canonical parents;
- persisted `resubmission_no` is not the parent value plus one;
- an optional reverse pointer points to a child that does not canonically reference the parent;
- more than one candidate parent or more than one active child exists for the same submission chain;
- self-parent, cycle, missing parent, or parent outside the authorized source workspace;
- a resubmission lacks required lineage event evidence;
- lineage/outcome projection shows a chain inconsistent with the canonical edge.

“Further processing” means: creation of a new resubmission, parent-eligibility determination, terminal transitions that rely on lineage, and lineage/outcome reporting that relies on the disputed chain. Conflicts must be recorded as integrity exceptions through the appropriate integrity/security-audit mechanism and must not be silently repaired. Corrections, if later authorized, must be append-only events referencing prior evidence.

## 6. Proposed complete event type set

No enum value set is approved. The following is a proposed complete event contract for Stage 2 consideration. It combines the required B3 §7.3 coverage, package §5.7 audit events, D6 custody events, frozen-design recall workflow events, and the acknowledgement-reset gap. Revisions 2 and 3 change classification and separation only; they do not remove B3-required coverage or invent new receipt or handover event types.

### 6.1 Non-terminal submission and workflow events

| Proposed event | Meaning |
|---|---|
| `submission_created` | New submission row/reference created; authoritative creation event for both originals and resubmissions. |
| `submission_submitted` | Submission presented from authorized departmental workspace to active CR target. |
| `submission_received` | CR administrative receipt recorded; distinct from physical receipt. |
| `review_started` | CR review started. |
| `status_changed` | Supplementary generic non-terminal status transition where no more specific event applies. |
| `acknowledgement_recorded` | Acknowledgement/communication confirmation recorded; distinct from receipt/acceptance/custody. |

Denied access attempts are not listed here. They belong in security/audit evidence, not in the submission business-event stream; see §6.7.

### 6.2 Physical custody and resolution events

| Proposed event | Meaning |
|---|---|
| `physical_receipt_recorded` | CR physical receipt of original recorded; must not fabricate history if later returned/resolved. |
| `physical_return_recorded` | Physical original returned from CR custody; links to handover evidence. |
| `custody_handover_recorded` | Individual handover with parties, timestamp, condition, remarks, before/after status. |
| `correction_return_recall_requested` | Recall requested before correction return with unresolved/in-transit custody. |
| `withdrawal_recall_requested` | Recall requested before pre-receipt withdrawal with unresolved/in-transit custody. |
| `custody_recall_dispatched` | Recall/handoff dispatched under approved authority. |
| `custody_return_confirmed` | Return/non-receipt outcome confirmed outside CR custody. |
| `custody_resolution_recorded` | Authoritative custody-resolution marker where resolution is established by required evidence. |
| `physical_custody_resolved` | Supplementary projection that a physical custody episode reached a resolved state such as `not_received` or `returned`. |
| `custody_not_applicable_recorded` | Evidence recorded that no physical original is involved and custody is not applicable. |
| `custody_correction_recorded` | Append-only correction referencing a prior custody event; never a rewrite. |

Continuity validation applies to these events as described in §7 and §8.

### 6.3 Resubmission, lineage, and reset events

| Proposed event | Meaning |
|---|---|
| `resubmission_created` | Supplementary sub-type marker emitted only where a canonical parent exists; it does not independently create identity or lineage. |
| `submission_resubmitted` | Optional supplementary roll-up/alias only if Stage 2 explicitly approves one unambiguous meaning; not authoritative and must not duplicate authoritative creation, lineage, or reset events. |
| `lineage_linked` | Authoritative corroboration event recording canonical parent/root/child linkage; not an alternative source of truth. |
| `prefill_applied` | Authoritative evidence that allowed metadata was copied as new editable values; payload summarizes fields, not secrets. |
| `custody_reset_confirmed` | Authoritative evidence that custody/receipt fields were reset for the new submission. |
| `acknowledgement_reset_confirmed` | Authoritative evidence that acknowledgement fields and dispatch refs were reset for the new submission. |
| `decision_reset_confirmed` | Authoritative evidence that decision and outcome fields were reset for the new submission. |
| `resubmission_blocked` | Business-workflow rejection written only when an authorized business operation actually reaches the submission workflow and is rejected for ineligible parent, active child, custody issue, or integrity failure. Unauthorized access failures are security/audit evidence only, not submission events. |

### 6.4 Terminal outcome events

| Proposed event | Meaning |
|---|---|
| `decision_recorded` | Decision recorded with actor, time, reason/outcome. |
| `submission_accepted` | Terminal accepted outcome; must satisfy acceptance prerequisites. Accepted is not a resubmission parent. |
| `returned_for_correction` | Terminal correction-return outcome; requires custody resolution where physical original involved. |
| `rejected` | Terminal rejection; requires custody resolution where physical original involved. |
| `cancelled` | Terminal post-receipt cancellation; requires custody resolution where physical original involved. |
| `withdrawn_before_receipt` | Terminal pre-receipt withdrawal; no fabricated receipt; direct use only when custody is `not_applicable` or `not_received`. |
| `submission_terminalized` | Supplementary generic terminalization marker; not a replacement for specific terminal events. |

### 6.5 Event contract rules

- Events are append-only; corrections are new events referencing prior events.
- Specific events control over generic supplementary events.
- Every business event records actor, timestamp, reason where required, source/target workspace context, and before/after values where applicable.
- Required business events for a transition must be written in the same service transaction as the state change.
- If a mandatory business event cannot be durably written, the sensitive transition must fail closed.
- Business events are written only by authorized submission services; no unauthorized user writes directly to a submission’s authoritative event history.
- Exact enum values, storage table(s), and trigger behavior remain unresolved implementation matters.

### 6.6 Authority classification for overlapping events

| Event / event group | Classification | Rule |
|---|---|---|
| `submission_created` | Authoritative | Emitted once for every submission, including resubmissions. It establishes business creation, not lineage. |
| `resubmission_created` | Supplementary | Emitted only where `prior_submission_id` is non-null. It must not be counted as a second submission, create identity, or establish lineage. |
| `submission_resubmitted` | Optional supplementary | Not required to satisfy B3 coverage. If approved, it must be one unambiguous roll-up/alias and must not replace `lineage_linked`, reset evidence, or authoritative terminal events. If its semantics duplicate `resubmission_created` or `lineage_linked`, it should be omitted rather than silently merged. |
| `lineage_linked` | Authoritative corroboration | Records the canonical parent/child IDs and refs. It corroborates `prior_submission_id` but cannot establish, substitute for, or repair the parent-child edge when the canonical database edge is absent or different. |
| `prefill_applied`, `custody_reset_confirmed`, `acknowledgement_reset_confirmed`, `decision_reset_confirmed` | Authoritative reset/prefill evidence | Required evidence that new-editable prefill occurred and no receipt/custody/acknowledgement/decision/CR result fact carried forward. |
| Specific terminal events | Authoritative | `submission_accepted`, `returned_for_correction`, `rejected`, `cancelled`, and `withdrawn_before_receipt` establish terminal outcome under their own rules. |
| `submission_terminalized` | Supplementary | May supplement, but must not replace, the specific authoritative terminal event. |
| `status_changed` | Supplementary | May supplement non-terminal transitions but must not replace a more specific required event. |
| `custody_handover_recorded` | Authoritative handover evidence | The detailed custody-event stream remains authoritative for handover parties, condition, timestamps, and continuity. |
| `physical_receipt_recorded`, `physical_return_recorded`, `custody_return_confirmed` | Authoritative custody fact markers | They record receipt, return, or confirmation facts; continuity and current custodian/location checks still apply. |
| `custody_resolution_recorded` | Authoritative resolution marker | Valid only when the evidence matrix in §8 and continuity checks in §7 are satisfied. |
| `physical_custody_resolved` | Supplementary | Projection of resolution state; must not substitute for required custody evidence. |
| `custody_not_applicable_recorded` | Authoritative | Required evidence where no physical original custody applies. |
| `custody_correction_recorded` | Authoritative append-only correction | References prior events; never rewrites them. |

No B3-required event coverage is removed by this classification.

### 6.7 Business-event history versus security/audit evidence

- **Submission business-event history** records authoritative business facts: creation, submission, receipt, review, custody state facts, reset, lineage corroboration, decisions, and terminal outcomes. It is append-only and written only by authorized services in the same controlled transaction as the business state change.
- **Security/audit evidence** records access decisions and denials, including denied attempts to view or use lineage/outcome/submission data. It is written through the appropriate security/audit mechanism under service control.
- `access_attempt_denied` is removed from the proposed submission business-event stream. A denied attempt must not be represented as a business event on the submission.
- `resubmission_blocked` is written only when an authorized business operation reaches the submission workflow and is rejected on business grounds. A person who lacks permission to access the submission must generate security/audit evidence only; no `resubmission_blocked` or other submission business event is created for that access denial.
- An unauthorized user must never write directly to a submission’s authoritative event history, whether through a route, form, import, API, or other pathway.
- If required security/audit evidence for a denial cannot be durably recorded, the access decision must fail closed and deny.
- B2 fail-closed audit requirements are preserved. This separation does not weaken auditability; it prevents security evidence from being mistaken for business state.

## 7. Physical custody-event representation

### 7.1 Proposed representation direction

No table addition is approved. For Stage 2 consideration, the preferred representation is:

- `file_submission_events` remains the immutable submission workflow/audit event stream.
- A separate append-only custody-event structure, provisionally named `file_submission_custody_events`, holds normalized handover detail required by D6.
- Current physical receipt/custody fields on `file_submissions` remain convenience projections, not the source of truth.

This direction reconciles the frozen design with the D1–D14 addendum proposal. Exact table name, columns, FKs, indexes, and triggers remain Stage 3 work.

### 7.2 Required custody-event content and continuity

Each handover or custody-resolution event must be capable of recording:

- submission identity and immutable submission ref;
- source and target workspace context where applicable;
- event type;
- occurred-at timestamp and recorded-at timestamp;
- releasing person name/ref;
- receiving person name/ref;
- responsible officers;
- custody status before and after;
- condition of the physical original;
- remarks/reason;
- actor user identity and authority basis where applicable;
- related administrative receipt event, if any;
- correction-of-event reference where the event corrects a prior event;
- evidence/reference for recall, dispatch, courier/manifest, or non-receipt confirmation where applicable.

Continuity requirements:

- A custody chain must have an evidenced starting custodian and physical location before any receiving handover is treated as complete.
- Where an original is first dispatched from a department, the documented dispatch/handover from that starting custodian and location must precede and reconcile with the first receiving handover. A first receiving handover without that evidenced start is incomplete and leaves custody unresolved.
- The receiving custodian from one handover must reconcile with the releasing custodian in the next handover.
- A difference between successive custodians is permitted only where an independently evidenced custody transition explains the difference by linking the intervening custody event, custodian, location, and authority basis.
- Wherever the physical original is outside Central Records, an identifiable current custodian and physical location must be recorded and reconciled with the latest handover or confirmed transition.
- Conflicting simultaneous active custody holders or locations must block custody resolution.
- Missing, contradictory, or incomplete handover evidence leaves custody unresolved.
- No event or receipt fact may be erased; corrections are appended with references to prior events.
- Revisions 3 and 4 add no new receipt or handover event types. These continuity checks apply to the existing proposed custody events above.

Responsible officers may be multiple parties; exact representation is unresolved. External couriers or non-RMS persons must not require invented RMS accounts.

### 7.3 Custody transition rules

Proposed allowed transition direction:

- `not_applicable → awaiting_receipt` is not valid because `not_applicable` means no physical original custody process applies to that submission intent/type.
- Physical original or original-custody hybrid submissions begin at `awaiting_receipt`.
- `awaiting_receipt → received` is the normal CR physical receipt path.
- `awaiting_receipt → not_received` is allowed only after recall/custody-resolution events confirm the original was not received by CR and is retained/returned outside CR custody.
- `received → returned` is allowed after recorded return handover/evidence.
- `received → not_received` is prohibited; prior receipt fact is irreversible.
- `awaiting_receipt → returned` is invalid because no CR receipt exists.
- Any correction is appended; no event or receipt fact is erased.
- Successive handovers must satisfy the continuity rules in §7.2, including the evidenced starting custodian/location and documented dispatch/handover where the original is first sent from a department.
- A submission with unresolved continuity, unknown current custodian/location outside CR, or conflicting simultaneous custody holders is not custody-resolved.

CR physical receipt never transfers ownership. Custody status, ownership, workspace assignment, access permissions, and filing responsibility remain separate.

## 8. Custody-resolved evidence definition

A submission is custody-resolved only where the current custody status and immutable events together support one of the following evidence states, including continuity validation.

| State | Required evidence before custody-resolved | Effect |
|---|---|---|
| `not_applicable` | Submission type/intent establishes no physical original custody process; `physical_received_at/by` and `physical_returned_at/by` are null; `custody_not_applicable_recorded` or equivalent event exists. | Resolved for D3 parent eligibility if all other parent rules pass. |
| `not_received` | No CR receipt fabricated; `physical_received_at/by` and `physical_returned_at/by` are null; custody-sufficiency evidence records current whereabouts/custodian; direct withdrawal has required initiating/authorising actor where required; awaiting/in-transit cases have recall and confirmation events ending in `not_received`; the continuity chain begins with an evidenced starting custodian/location; where the original was dispatched, documented dispatch/handover and continuity evidence reconcile the chain from dispatch/recall to the final outside-CR custodian and location, with each receiving/releasing custodian pair reconciled or explained by an independently evidenced transition; where the original was never dispatched, evidence establishes that it remained with the identified starting custodian at the established location and no handover or dispatch is claimed; no conflicting simultaneous active custodian exists; and current custodian and physical location are identifiable outside CR. | Resolved for eligible parent/terminal outcomes where D14/D3 rules otherwise pass. |
| `returned` | Prior `received` event with actor/time; return handover event with releasing/receiving parties, responsible officers, timestamp, condition/remarks; `physical_received_at/by` and `physical_returned_at/by` present; `physical_returned_at >= physical_received_at`; the original's chain began with an evidenced starting custodian/location and documented departmental dispatch/handover where applicable, and continuity from CR release to the receiving outside-CR custodian and location is complete; no conflicting simultaneous active custodian exists; and any custodian difference is explained by an independently evidenced transition. | Resolved for correction return, rejection, cancellation, and D3 parent eligibility. |
| `awaiting_receipt` | Original may be in transit; no completed receipt/return/resolution evidence; continuity may be incomplete. | Not custody-resolved; blocks direct withdrawal, correction return, rejection/cancellation with unresolved custody, and resubmission parent use. |
| `received` without return/resolution | CR has physical receipt; no return or approved resolution evidence; continuity after receipt is unresolved or current custodian/location is not established. | Not custody-resolved for D3 parent use or terminal outcomes that require custody resolution. Acceptance may still be valid under its own rules. |
| Contradictory or incomplete | Status/events/fields disagree; required handover evidence is missing where a handover is claimed or required, starting-custodian/location evidence is missing, or dispatch evidence is missing where the original was dispatched; actor/time/reason missing; correction history unresolved; custodian continuity fails; current custodian/location outside CR is unknown; or conflicting simultaneous active holders exist. | Not custody-resolved; block resubmission and affected terminal transitions until reconciled by append-only correction events. |

For `not_received`, Revision 4 distinguishes a dispatched original from one that never left the department. A never-dispatched original may be custody-resolved by evidence that it remained with the identified starting custodian at the established location; no dispatch or handover event is required or assumed. This preserves D14 without forcing a false custody event.

Administrative receipt, acknowledgement, acceptance, and ownership are not substitutes for custody-resolved evidence. D6 and D14 remain controlling; this clarification strengthens evidence validation without inventing new receipt or handover events.

## 9. `submission_ref` generation, uniqueness, permanence, and retry safety

### 9.1 Settled requirements

- Globally unique.
- Immutable after creation.
- Generated at creation.
- Never reused.
- Every resubmission receives a new reference.
- Frozen design defines `VARCHAR(80)` with a global unique key.

### 9.2 Proposed contract direction

- Reference generation uses a dedicated approved allocator/numbering service for submissions.
- The submission reference namespace is distinct from `record_files.file_reference`; no prefix, format, or sequence from the file-reference registry is assumed.
- No unapproved `submission_ref` format is introduced by this review. Reference format, prefix ownership, year/scope, padding, retry count, and collision audit details remain unresolved.
- Candidate allocation, submission insertion, lineage edge creation, and mandatory business events must be part of one transaction. Sequence allocation is serialized by row locking or equivalent protection, and the global unique key remains the final guard.
- **Candidate collision:** a colliding candidate is discarded as a failed candidate, never reassigned or reused. The service obtains a new candidate under the same transaction rules. Repeated collision, allocator exhaustion, or inability to obtain a safe candidate fails closed. Collision handling is recorded through the appropriate audit mechanism where required.
- **Transaction failure:** if the transaction fails or rolls back, no submission or externally visible reference exists. The consumed candidate is not reused; a retry obtains a fresh candidate. Sequence gaps are acceptable and do not authorize reuse.
- **Client retries:** an approved client request identifier/idempotency key or equivalent mechanism is required so repeated requests do not create duplicate submissions. The eventual design must define the key's uniqueness scope as the requesting actor, requesting workspace, and operation scope; the same key must not be reusable for a different payload or different operation, and payload binding must be defined. A repeat with the same key and same bound payload must return the already committed submission and reference, not create a second row. A distinct key is evaluated as a separate request under normal eligibility, one-active-child, and uniqueness rules. The key and result reference must be retained long enough to prevent duplicate creation for the defined retry window; exact retention duration remains unresolved and must be approved rather than assumed.
- **Issued versus exposed:** an internal candidate is not “issued” until the submission transaction commits successfully. It is “externally exposed” only after commit through an authorized response, event, report, or notification. No candidate may be exposed before commit.
- A committed `submission_ref` is never reused. Rollbacks, collisions, retries, and failed requests do not permit reissue of a committed value.
- Duplicate allocation is never silently overwritten. If mandatory event or audit writes required for the transaction cannot be completed, the creation fails closed.

`submission_ref` is an identity label only. It does not grant access, prove custody, or authorize workflow action.

## 10. One-active-child guard and concurrent resubmissions

### 10.1 Proposed rule

- At most one non-terminal child submission may exist per parent by default.
- Active child statuses are `submitted`, `received`, and `under_review`, plus any future non-terminal status explicitly approved.
- Terminal child statuses are `accepted`, `rejected`, `returned_for_correction`, `cancelled`, and `withdrawn_before_receipt`.
- Branching or sibling creation after a child becomes terminal is not authorized by default and requires separate policy approval.
- A repeated client request with the same approved idempotency key is not a second resubmission; it returns the existing committed child. A distinct request key is a separate attempt subject to the guard.

### 10.2 Proposed enforcement direction

- Lock the parent row and active-child guard in the same transaction.
- Revalidate parent eligibility after the lock: terminal, eligible status, custody-resolved, and workspace authorized.
- Verify lineage root consistency and absence of an existing active child.
- Insert the new child, canonical `prior_submission_id`, derived lineage projections, lineage link, reset confirmation events, and active-child guard atomically.
- Release or convert the active-child guard only when the child reaches a terminal state, in the same audited transaction as the terminal event.
- A second distinct concurrent attempt must either wait and then deny because an active child exists, or fail immediately under the unique guard; it must not create a second child.
- Authorized business-workflow rejections emit `resubmission_blocked` with reason and actor/time where business-event writing is available. A person who lacks permission to access the submission generates security/audit evidence only and must not produce a `resubmission_blocked` or other submission business event.
- The reference is not exposed to the client until the transaction commits.

Exact guard mechanism — nullable unique column, dedicated guard table, or other constraint — remains unresolved. Any future implementation that writes or moves files must also obey the mandatory IRR-09 §7.1 workspace-first exclusive row-locking protocol; this review does not implement or bypass it.

## 11. Acknowledgement reset semantics

Acknowledgement is distinct from administrative receipt, physical custody, acceptance, and ownership.

For every eligible resubmission:

- `acknowledgement_note`, acknowledged actor/time fields where introduced, and dispatch/reference fields must start empty or at their approved initial values.
- No prior acknowledgement fact becomes true in the new submission.
- The reset must be recorded in an immutable `acknowledgement_reset_confirmed` event or, if Stage 2 approves a combined event, in an explicit acknowledgement section of the reset event payload.
- The event must reference the parent submission/ref and confirm that acknowledgement fields were not carried forward.
- If acknowledgement-reset evidence cannot be written, resubmission creation must fail closed.

This closes the gap between B3 §8.2 acknowledgement reset and the narrower `custody_reset_confirmed` event name in earlier proposals.

## 12. Reconciliation and integrity checks

### 12.1 Required checks

Future implementation and any authorized reconciliation must detect, without silently repairing:

1. Missing `submission_created` or `submission_submitted` events.
2. Missing lineage link for a resubmission.
3. Parent not found, not resolved in authorized source workspace, non-terminal, ineligible, or custody-unresolved.
4. Self-parent, cycles, inconsistent `lineage_root_submission_id`, or broken `resubmission_no` sequence.
5. More than one active child for a parent.
6. Duplicate or reused `submission_ref`.
7. Missing custody evidence for a physical original.
8. Contradiction between `physical_receipt_status`, `physical_received_at/by`, `physical_returned_at/by`, and custody events.
9. `received → not_received` or other prohibited custody transition.
10. Fabricated administrative receipt on `withdrawn_before_receipt`.
11. Terminal semantic fields changed after terminalization.
12. Missing decision/reason/actor/time for terminal outcomes.
13. Missing acknowledgement-reset, custody-reset, decision-reset, or CR-result-reset confirmation on resubmission.
14. Missing authorization or security-denial evidence for lineage/outcome access attempts.
15. Security-denial evidence incorrectly written into submission business-event history, or suspected unauthorized direct writes to submission event history.
16. Outcome projection exposing CR workspace, content, queue, or navigational result references beyond the approved allowlist.
17. Tracking or Archive references altered by Filing submission workflow.
18. Canonical `prior_submission_id` disagrees with `lineage_linked` event evidence, derived root, derived `resubmission_no`, or optional reverse pointer.
19. A resubmission has more than one candidate parent, no canonical parent edge, or a parent edge that was mutated.
20. Custody continuity gap: next releasing custodian does not reconcile with prior receiving custodian without an independently evidenced transition.
21. Current custodian or physical location missing where the original is outside Central Records.
22. Conflicting simultaneous active custody holders or locations.
23. Duplicate submission created from repeated client request or repeated idempotency key.
24. A committed `submission_ref` reused, reassigned after rollback/collision, or externally exposed before commit.
25. Overlapping event semantics recorded without approved authoritative/supplementary classification.
26. A `resubmission_blocked` event created for an unauthorized access denial rather than an authorized business-workflow rejection.
27. A custody chain begins without an evidenced starting custodian/location; a dispatched original lacks documented dispatch/handover or continuity evidence; a first receiving handover is treated as complete without the required dispatch-linked start; or a never-dispatched original is recorded as handed over/dispatched without supporting evidence.
28. An idempotency key reused for a different payload/operation or lacking defined requesting actor/workspace, operation scope, payload binding, or sufficient retention.
29. A `not_received` outcome for a never-dispatched original lacks evidence that it remained with the identified starting custodian at the established location, or records an unsupported handover claim.

### 12.2 Handling rule

Inconsistent, incomplete, or contradictory lineage/custody histories must:

- block resubmission and affected terminal transitions;
- block further lineage-dependent processing where the canonical edge or corroborating evidence conflicts;
- leave custody unresolved where handover continuity, current custodian/location, or simultaneous-holder checks fail;
- be recorded as integrity exceptions, not silently corrected;
- be reviewable through an append-only correction or resolution event referencing prior events;
- preserve all prior decisions and event history;
- require separately authorized remediation if data repair is needed.

No reconciliation in this review has been performed. No database was inspected.

## 13. Compatibility and non-repurposing rules

- B3 and approved D3/D6/D14 rules remain authoritative.
- Submission lineage is not physical custody, receipt, acknowledgement, acceptance, or ownership.
- `prior_submission_id` is the single canonical parent-child edge; other lineage fields and events are derived, optional, or corroborating only.
- Custody continuity, identifiable current custodian/location outside CR, and no conflicting simultaneous active holders are required before custody resolution.
- Acknowledgement, receipt, acceptance, and custody remain distinct states and events.
- Submission business-event history and security/audit evidence remain distinct. Denied access attempts do not become submission business events.
- Unauthorized users cannot write directly to submission event history. B2 fail-closed audit is preserved.
- Reference generation does not assume an existing numbering registry or an approved new format. Committed references are never reused or exposed before commit.
- Tracking remains separate and unchanged; `document_filing_links` compatibility is preserved.
- Archive history and existing record identities are preserved; no `record_files.id` remap.
- B1 workspace isolation and B2 exceptional-access controls remain unchanged.
- Exceptional access does not provide submission workflow authority or CR workspace access.
- IRR-10 remains resolved at Stage 2 only; no authoriser appointment or implementation is implied by this review.
- IRR-06 record-file status mapping direction is not evidence for submission-status eligibility.
- Phase 1 remains closed and unchanged.
- Ordinary grants, roles, and existing record/document identities are not repurposed.

## 14. Risks requiring explicit Stage 2 attention

| Risk | Description |
|---|---|
| Lineage mistaken for authority | A lineage link could be misread as CR access, custody, receipt, or ownership. Deny by design. |
| Canonical lineage ambiguity | Conflicting `prior_submission_id`, root/no projections, reverse pointers, or lineage events could create multiple “parents.” Canonical edge conflicts block processing. |
| Status-only custody | Current custody status without immutable handover evidence or continuity could create false custody-resolved decisions. |
| Custody continuity gap | A receiving custodian not reconciling with the next releasing custodian, missing current custodian/location, or conflicting simultaneous holders could leave the original unaccounted for. |
| Concurrent resubmission | Two distinct users could create two active children from the same parent without a transactional guard. |
| Duplicate client retry | Repeated requests could create duplicate submissions or expose a reference before commit without idempotency controls. |
| Duplicate reference | Retry or collision handling could produce duplicate or reused `submission_ref`. |
| Missing acknowledgement reset | Prior acknowledgement could be perceived as valid in the new submission. |
| Contradictory history | Conflicting events could make parent eligibility ambiguous. Fail closed. |
| Event semantic overlap | `resubmission_created`, `submission_resubmitted`, `lineage_linked`, generic status/terminal events, and custody projection events must have clear authority classification. |
| Security log mixing | Denied access attempts in business-event history could be mistaken for business state or written by unauthorized users. |
| Storage conflict | D6/addendum propose normalized custody events; B3 says storage mechanism is not approved. |
| Outcome leakage | Departmental outcome projection could expose CR records, content, queues, or click-through paths. |
| Tracking/Archive regression | Filing submission work could alter Tracking links or archive FK chains. Blocked by compatibility rule. |

## 15. Open design issues requiring resolution

| ID | Issue | Required resolution |
|---|---|---|
| IRR-11-A | Exact lineage column set and FK/index details are unresolved; Revision 2 established and Revision 3 reaffirms `prior_submission_id` as canonical but not physical schema. | Define and approve storage-level lineage fields without changing B3/D3 semantics; preserve canonical authority. |
| IRR-11-B | Event-type value set and authority classification remain unresolved across B3 §7.3, package §5.7, and frozen `file_submission_events`. | Approve one complete event enum/set, with authoritative versus supplementary classification and terminal/non-terminal definitions. |
| IRR-11-C | Custody-event storage mechanism is unresolved. | Decide between an append-only dedicated custody table and another approved equivalent; do not silently add tables. |
| IRR-11-D | Handover party representation and continuity representation are unresolved. | Define exact representation for starting custodian/location, documented departmental dispatch/handover, releasing/receiving persons, responsible officers, external couriers, condition, remarks, timestamps, current custodian/location, and explained transitions. |
| IRR-11-E | Custody-resolved evidence is not exact. | Approve the evidence matrix in §8, including continuity, current custodian/location, and no-simultaneous-holder checks. |
| IRR-11-F | `submission_ref` format/namespace and retry contract are undefined. | Define allocator, format, prefix governance, collision handling, transaction-failure handling, client-retry/idempotency actor/workspace and operation scope, payload binding, retention, exposure point, and audit behavior; do not assume an existing registry. |
| IRR-11-G | One-active-child guard mechanism is undefined. | Approve unique/lock guard, active-status set, release timing, branching policy, and idempotent retry interaction. |
| IRR-11-H | Acknowledgement reset event/payload is not settled. | Approve explicit acknowledgement-reset event or combined reset payload with mandatory fields. |
| IRR-11-I | Departmental outcome field allowlist and no-click-through contract are not exact. | Define allowed fields and prohibit CR navigation/content/result click-through unless separately approved. |
| IRR-11-J | Reconciliation handling for contradictory histories is unresolved. | Approve fail-closed blocking and append-only correction workflow, including canonical lineage and custody continuity conflicts. |
| IRR-11-K | Exact audit-write transaction ordering, security-denial logging destination, and failure behavior are unresolved. | Define fail-closed behavior for mandatory business events and separate security/audit evidence without allowing unauthorized direct business-event writes; keep unauthorized access denials out of `resubmission_blocked` and other submission business-event history. |
| IRR-11-L | Branching/sibling resubmission policy is unresolved. | Decide whether only one child total is allowed or whether siblings require separate approval. |
| IRR-11-M | IRR-06 status uncertainty could be misapplied to submission statuses. | Record that IRR-06 governs record-file status mapping only, not submission parent eligibility. |
| IRR-11-N | Exact regression tests are not yet specified. | Define future tests for canonical lineage, custody continuity, reset, refs, retry/idempotency, event classification, security logging, concurrency, visibility, Tracking, Archive, and Phase 1. |

These issues do not authorize changes now. They identify what must be resolved under a later approved design and implementation phase.

## 16. Implementation-time verification requirements

Before any authorized implementation:

1. review exact DDL, FKs, UKs, CHECKs, indexes, and generated columns on a backup copy;
2. verify append-only triggers and event ordering under MySQL 8.0/InnoDB;
3. verify canonical `prior_submission_id`, derived root/no, optional reverse pointer, and lineage event consistency, including conflict blocking;
4. verify one-active-child guard under concurrent distinct attempts and idempotent repeated requests;
5. verify `submission_ref` uniqueness, retry safety, permanence, collision handling, transaction rollback behavior, no premature exposure, and no committed reuse;
6. verify custody transitions, prohibition on `received → not_received`, handover continuity, current custodian/location outside CR, and no conflicting simultaneous holders;
7. verify custody-resolved evidence before parent use and terminal transitions;
8. verify no carry-over of receipt, custody, acknowledgement, decision, or CR result fields;
9. verify acknowledgement-reset event on every resubmission;
10. verify terminal-field immutability and append-only corrections;
11. verify denied access attempts are recorded in security/audit evidence, not submission business-event history, and fail closed when audit evidence cannot be written;
12. verify authoritative versus supplementary event classification and that no B3-required coverage is lost;
13. verify departmental outcome projection has no CR access or click-through leakage;
14. verify B1 workspace validation, B2 separation, and IRR-09 locking protocol for any file-writing path;
15. verify Tracking and Archive compatibility and unchanged `document_filing_links`;
16. verify Phase 1 tests remain unaffected;
17. verify backup-copy validation and rollback drill;
18. verify audit-write failure causes fail-closed denial for sensitive transitions;
19. verify custody chains have an evidenced starting custodian/location; verify documented dispatch/handover and continuity where an original was dispatched before first receiving handover completion; and verify never-dispatched `not_received` cases retain the original with the identified custodian/location without an invented dispatch event;
20. verify idempotency keys are scoped by requesting actor/workspace and operation, bound to payload, and retained for the approved retry window;
21. verify unauthorized access denials create security/audit evidence only and never create `resubmission_blocked` or other submission business events;
22. verify pre-receipt withdrawal of a never-dispatched original satisfies D14 with continuous identified-custodian/location evidence and no unsupported handover claim.

## 17. Recommendation for Stage 2 review

For user review only, the recommended Stage 2 decision direction would be:

- accept the settled B3/D3/D6/D14 requirements as controlling and not reopen them;
- accept the Revision 3 and Revision 4 clarifications as narrow refinements: lineage events cannot establish or repair the canonical edge, custody chains require an evidenced starting custodian/location and documented dispatch/handover where an original was dispatched, a never-dispatched original may be custody-resolved by evidence that it remained with the identified starting custodian at the established location without an invented dispatch event, idempotency keys require actor/workspace/operation scope, payload binding, and sufficient retention, and `resubmission_blocked` is limited to authorized business-workflow rejections;
- accept `prior_submission_id` as the single canonical immutable parent-child edge, with `lineage_root_submission_id` and `resubmission_no` derived/validated, reverse pointers optional, and lineage events corroborating only;
- accept lineage-conflict blocking and append-only correction handling;
- accept the lineage field direction in §5 as logical design direction, with exact DDL deferred;
- accept the complete event-set direction in §6 and the authority classification in §6.6, while preserving all B3-required coverage;
- accept separation of submission business-event history from security/audit evidence, with denied access attempts excluded from the business stream and B2 fail-closed audit preserved;
- accept the separate append-only custody-event direction in §7, with exact table/columns deferred;
- accept the custody-resolved evidence matrix in §8, including custody continuity, current custodian/location, and no conflicting simultaneous holders;
- accept `submission_ref` uniqueness, permanence, collision, transaction-failure, client-retry/idempotency, and post-commit exposure principles in §9, with exact format deferred and no assumed registry;
- accept the one-active-child transactional guard direction in §10, with exact mechanism and branching policy deferred;
- accept explicit acknowledgement reset in §11;
- accept fail-closed reconciliation and integrity handling in §12;
- preserve Tracking, Archive, B1, B2, IRR-09, IRR-10 Stage 2-only status, and Phase 1 boundaries;
- keep IRR-11 Open until explicit Stage 2 approval;
- keep Stage 3 implementation unauthorized even after Stage 2 approval.

No such approval is recorded here.

## 18. Boundary statement

This document is Revision 4 of a Stage 1 technical review only. It does not approve IRR-11, does not mark IRR-11 resolved, and does not authorize code, models, schema changes, Alembic migrations, seeds, database inspection, database writes, tests, workflow changes, frozen-specification changes, or Phase 1 changes. The proposed lineage, event, custody, reference, guard, reset, and reconciliation directions are review material only. IRR-07 through IRR-10 remain Stage 2 resolved decision directions only. IRR-11 remains Open. Stage 3 implementation remains unauthorized for all gates.
