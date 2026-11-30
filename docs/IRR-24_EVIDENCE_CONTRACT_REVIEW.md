# IRR-24 Evidence Contract Review (Proposed Amendments — Not Acceptance)

**Date:** 2026-11-25  
**Type:** Focused read-only review of `docs/IRR-24_EVIDENCE_CONTRACT_ASSESSMENT.md`.  
**Status:** Review findings and proposed amendments only. **Not acceptance. Not implementation authorization. Not a gate closure.**  
**Gate status unchanged:** IRR-24 Open — contract awaiting acceptance; IRR-12 Open; IRR-20 Open; B6 Closed; grant remediation blocked.

This is a contract review, not another outcome record. No code, schema, migration, audit implementation, grant, database record, or frozen document was changed.

## 1. Review verdict

The proposed contract is directionally correct and should be retained as the basis for IRR-24. It is **not yet acceptable as written** because six areas need tightening before a project-owner acceptance decision.

| Focus area | Verdict |
|---|---|
| Every event can reconstruct the original grant decision | Partial — needs explicit decision identity and event chaining. |
| Grant identity, scope, permissions, duration, and expiry preserved | Partial — identity/permission/duration are present; scope needs a structured definition and pre-remediation state needs capture. |
| Revocation/disabling records who acted, when, and why | Mostly adequate — needs distinct reason code, effective time, and actor/approver precision. |
| Each event links to the relevant reviewed inventory item | Partial — inventory IDs exist; artifact identity and explicit not-applicable handling are missing. |
| Unknown or unavailable values explicitly represented | Directionally correct — needs a strict no-invention rule and null-to-unknown mapping. |
| Incomplete evidence cannot be recorded as a successful decision | Gap — needs an `evidence_status` gate and an incomplete-review event path. |

## 2. Proposed amendments

These amendments are proposed for project-owner settlement. They do not authorize implementation.

### A1 — Add stable decision identity

Add a required top-level `decision_id` (bounded UUID or approved operational reference). All events belonging to one grant decision — review, classification, history preservation, revoke/disable — must carry the same `decision_id`.

**Why:** Without this, reconstruction depends only on `request_id` and timestamps, which may span multiple events or be absent in non-HTTP workflows.

### A2 — Add explicit evidence chaining

Add a required `evidence_chain` array containing references to prior audit event IDs for the same `decision_id`, where applicable:

- `review_event_ref`
- `classification_event_ref`
- `history_event_ref`

Remediation events must reference the `grant_history_preserved` event they rely on. `history_ref` already exists in the remediation object and should be aligned with this chain.

**Why:** Reconstruction must not depend on external correlation or manual inference.

### A3 — Define `original_scope` as structured evidence

Replace the free-form `original_scope` value with a structured object containing, where available:

- `record_file_id`
- `file_reference`
- `is_personal`
- `department_id`
- `workspace_id` when available
- `classification_id`
- `permission`
- `scope_status`

No value may be inferred from user department, role membership, external subject references, or legacy `department_id`. Unavailable values must follow A7.

**Why:** A string is insufficient to reconstruct which resource and authority boundary the original grant covered.

### A4 — Preserve pre-remediation grant state

Add to the `grant` object:

- `prior_revoked_at`
- `prior_revoked_by`
- `grantee_status` — `active`, `expired`, `revoked`, `unknown`

These record the state before remediation. Current `revoked_at`/`revoked_by` remain current-state projections, not sole evidence.

**Why:** A remediation event must show what it changed from, not only what it changed to.

### A5 — Tighten revocation/disablement evidence

Require:

- `reason_code` plus bounded `reason_text`;
- event `created_at` plus `remediation.effective_at`;
- `actors.responsible_actor_user_id` and `actors.responsible_actor_username`;
- `actors.approver_user_id` / `actors.approver_username` with `approver_status` when an approval exists;
- `remediation.method` of `soft_revoke` or `soft_disable`;
- `remediation.hard_deleted = false` for approved remediation.

**Why:** B6 §3.2 requires who acted, when, and why. The audit writer, responsible actor, and approver must not be conflated.

### A6 — Strengthen inventory linkage

Add to the `inventory` object:

- `inventory_artifact_ref`
- `inventory_artifact_sha256`

Require the reviewed inventory entry and classification record reference on every grant review, classification, history-preservation, and remediation event.

For events where no inventory item applies, set `inventory` to `null` and add an `unknown_fields` entry with reason `not_applicable`. Required keys must not be omitted.

**Why:** Linkage must identify the specific reviewed evidence artifact, not only an internal label.

### A7 — Strict unknown-value rule

Add a binding rule:

- every required field that is `null` must have a matching `unknown_fields` entry;
- placeholder values such as fabricated IDs, invented approvers, `"unknown"` user IDs, or assumed employee identities are prohibited;
- external subject references must never be auto-matched to RMS accounts;
- ambiguous subject linkage must be recorded as `subject_link_status = "ambiguous"` or `"unknown"` and must fail closed for self-access;
- unknown approver is represented as `approver_status = "unknown"` with `approver_user_id = null`, not by naming a presumed approver.

**Why:** The contract must preserve absence of evidence rather than manufacture it.

### A8 — Prevent incomplete evidence from becoming a successful decision

Add required `evidence_status` with values `complete` or `incomplete`.

Rules:

1. `grant_review_completed` requires `evidence_status = "complete"`.
2. Final decisions `retain`, `revoke`, and `disable` require `evidence_status = "complete"` and an accepted inventory link.
3. Incomplete evidence must use a new proposed action `grant_review_incomplete`, or `grant_classification_recorded` with `classification = "ambiguous_unresolved"` and `decision = "refer_for_review"`, and must carry `evidence_status = "incomplete"`.
4. Incomplete evidence must never be recorded as a completed review or as authority to remediate.
5. Validation must occur before the audit write at the audit-write boundary; no new DB CHECK, enum, or table is proposed.

**Why:** This directly addresses the requirement that incomplete evidence cannot be recorded as a successful decision.

### A9 — Clarify event inventory applicability

Update the action set:

| Action | Inventory linkage |
|---|---|
| `grant_review_completed` | Required |
| `grant_review_incomplete` | Required where a candidate inventory entry exists; otherwise explicit `not_applicable` |
| `grant_classification_recorded` | Required |
| `grant_history_preserved` | Required |
| `subject_linked_grant_revoked` | Required |
| `subject_linked_grant_disabled` | Required |
| `subject_metadata_mapping_recorded` | Explicit `not_applicable` or inventory reference if mapping is part of a reviewed inventory run |
| `admin_subject_account_blocked` | Explicit `not_applicable` |
| `subject_self_access_denied` | Explicit `not_applicable` unless a specific grant is involved |

**Why:** The contract must not allow silent omission of inventory linkage.

## 3. Revised settlement question

The project owner should accept, amend, or reject the contract with A1–A9 considered. A reasonable settlement position would be:

> Accept the existing `audit_logs` structure as the prospective evidence destination, subject to the contract in `IRR-24_EVIDENCE_CONTRACT_ASSESSMENT.md` as amended by A1–A9, with no new audit table, enum, CHECK, column, or migration presumed, and with implementation, environment verification, inventory work, and remediation requiring separate explicit authorization.

This wording is proposed only. It is not recorded as an approval by this review.

## 4. Boundaries preserved

- No code changes are authorized.
- No new audit table, event enum, CHECK constraint, column, or migration is authorized.
- No grant inspection, classification, revocation, disablement, or deletion is authorized.
- No database write, backup, restore, or test execution is authorized.
- B6 remains Closed and is not reopened.
- IRR-10 D4/D5 workflow storage is not merged into this contract.
- Other RMS development remains independently governed by its own dependencies and authorization.
