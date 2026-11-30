# Proposed IRR-24 Evidence Contract — Revision 2

**Date:** 2026-11-25  
**Type:** Contract revision only.  
**Status:** Proposed for project-owner review. **Not accepted. Not implementation authorization. Not migration authorization.**  
**Gate status unchanged:** IRR-24 Open — contract awaiting acceptance; IRR-12 Open; IRR-20 Open; B6 Closed; grant remediation blocked.

Revision 2 incorporates amendments A1–A9 from `docs/IRR-24_EVIDENCE_CONTRACT_REVIEW.md` and adds the distinct `grant_review_incomplete` event path. Revision 1 in `docs/IRR-24_EVIDENCE_CONTRACT_ASSESSMENT.md` is preserved; this document is the current proposed text for review.

## 1. Storage principle

The contract uses the existing `audit_logs` storage architecture only.

- No new audit table.
- No new database enum.
- No new column.
- No new CHECK constraint.
- No migration.
- No modification to the existing audit implementation by this revision.

Logical action strings, statuses, and JSON keys below are **contract-level values** stored in existing columns. They are not database enums or constraints.

Existing columns used:

| Column | Contract use |
|---|---|
| `id` | Unique audit event reference once the row is written. |
| `action` | Exact logical action string. |
| `entity_type`, `entity_id` | Primary entity for the event. |
| `actor_user_id`, `actor_username` | Audit-writing actor and durable username snapshot. |
| `created_at` | Database-generated event timestamp. |
| `request_id` | Correlation/reference ID. |
| `summary` | Non-authoritative short summary. |
| `changes` | Structured contract payload. |
| `ip_address`, `user_agent` | Optional request metadata. |

## 2. Relationship model

The contract is organized around one decision process:

```text
decision_id
 ├── grant_review_completed | grant_review_incomplete
 ├── grant_classification_recorded
 ├── grant_history_preserved
 ├── grant_decision_recorded
 └── subject_linked_grant_revoked | subject_linked_grant_disabled
```

### 2.1 `decision_id`

- Required for every grant review, classification, history, decision, and remediation event.
- Stable for the whole decision process.
- Must be a bounded UUID or approved operational reference that fits `request_id`/JSON limits.
- All events for one decision carry the same `decision_id`.
- A new decision process must use a new `decision_id`.
- An incomplete decision must not be silently upgraded. A later complete process uses a new `decision_id` and may record `supersedes_decision_id`.

### 2.2 `evidence_chain`

Each event carries `evidence_chain`, an ordered array of references to prior events in the same decision process.

Each entry contains:

- `event_ref` — the `audit_logs.id` of the prior event;
- `action` — the prior event's action string;
- `decision_id` — must match the current event's `decision_id`;
- `relation` — `reviews`, `classifies`, `preserves_history_for`, `decides_from`, or `remediates`.

Rules:

- The first event may have `evidence_chain: []`.
- `grant_classification_recorded` must reference the review event.
- `grant_history_preserved` must reference review and classification events.
- `grant_decision_recorded` must reference review, classification, and history events.
- A remediation event must reference the decision event and the history event.
- An incomplete event must not be referenced by a final decision or remediation event.

### 2.3 Inventory artifact relationship

Every grant decision event links to one reviewed inventory item through:

- `inventory.inventory_run_id`
- `inventory.inventory_entry_id`
- `inventory.classification_record_ref`
- `inventory.inventory_artifact_ref`
- `inventory.inventory_artifact_sha256`
- `inventory.review_status`
- `inventory.approval_status`
- `inventory.reviewer_user_id` / `inventory.reviewer_username`
- `inventory.reviewed_at`

Relationship rules:

- One inventory entry may support many audit events within the same `decision_id`.
- All events in a decision process must reference the same inventory run, entry, and artifact hash.
- A final decision or remediation event requires `review_status = "accepted"` and `approval_status = "approved"`.
- If no inventory item applies, `inventory` must be `null` and `unknown_fields` must contain a `not_applicable` entry. Required keys must not be omitted.

## 3. Logical action vocabulary

These are proposed action strings for the existing `action` column. They are not a database enum.

| Action | Phase | Meaning |
|---|---|---|
| `grant_review_completed` | Review | Evidence was sufficient to complete review. |
| `grant_review_incomplete` | Review | Evidence was unresolved, unavailable, or insufficient; no final decision may follow from this event. |
| `grant_classification_recorded` | Classification | A B6/IRR-12 grant class was assigned. Classification is not disposition. |
| `grant_history_preserved` | History | Pre-remediation grant state was captured before any remediation. |
| `grant_decision_recorded` | Decision | A complete, reviewed, approved disposition was recorded. |
| `subject_linked_grant_revoked` | Remediation | A targeted grant was soft-revoked. |
| `subject_linked_grant_disabled` | Remediation | A targeted grant was soft-disabled. |
| `subject_metadata_mapping_recorded` | Supporting | Exact legacy subject metadata was recorded as non-authoritative review metadata. |
| `admin_subject_account_blocked` | Supporting | An admin guardrail blocked a subject-self-enabling change. |
| `subject_self_access_denied` | Runtime | A subject-self access attempt was denied. This does not reopen B6. |

Review, classification, decision, history preservation, and remediation are distinct events. One must not be used as a substitute for another.

## 4. Common event envelope

Required for all contract events:

| JSON key | Requirement |
|---|---|
| `contract_version` | `irr24-evidence-v2`. |
| `event` | Same string as `audit_logs.action`. |
| `decision_id` | Required for decision-chain events; `null` with `not_applicable` for standalone supporting events. |
| `evidence_chain` | Required array; empty only for the first event in a chain. |
| `evidence_status` | `complete`, `incomplete`, or `not_applicable` under Section 7. |
| `inventory` | Required or explicitly `null` with `not_applicable` under Section 2.3. |
| `unknown_fields` | Required array; empty when no unknown/unavailable/inapplicable values exist. |

The existing column envelope applies as defined in Section 1. `summary` must never be the sole evidence.

## 5. Pre-remediation grant-state snapshot

`grant_history_preserved` must capture the following before any revoke or disable action.

### 5.1 `grant` object

- `grant_id`
- `record_file_id`
- `file_reference`
- `grantee_type` — `user` or `role`
- `grantee_user_id` / `grantee_role_id`
- `permission`
- `granted_by`
- `granted_at`
- `expires_at`
- `prior_revoked_at`
- `prior_revoked_by`
- `grantee_status` — `active`, `expired`, `revoked`, or `unknown`
- `creator_status` — `known` or `unknown`
- `approver_status` — `known` or `unknown`
- `approver_user_id` / `approver_username` when known
- `original_scope` — structured object below
- `original_duration` — structured object below

`revoked_at` and `revoked_by` on the grant row remain current-state projections only and are not the sole evidence.

### 5.2 `original_scope` object

- `record_file_id`
- `file_reference`
- `is_personal`
- `department_id`
- `workspace_id` when available
- `classification_id`
- `permission`
- `scope_status` — `known`, `unavailable`, `ambiguous`, or `not_applicable`

No scope value may be inferred from user department, role membership, external subject references, or legacy `department_id`.

### 5.3 `original_duration` object

- `starts_at`
- `expires_at`
- `duration_status` — `known`, `unknown`, or `not_applicable`

If expiry is unknown, record `expires_at: null` and an `unknown_fields` entry. Do not substitute a review date for an expiry date.

### 5.4 `subject` object

- `record_file_id`
- `file_reference`
- `is_personal`
- `subject_user_id` — exact legacy metadata only, never authorization evidence
- `subject_link_status` — `exact`, `ambiguous`, `unknown`, or `not_subject`
- `external_ref_handling` — `not_matched_automatically` where external references exist

## 6. Revoke / disable evidence

`subject_linked_grant_revoked` and `subject_linked_grant_disabled` require all of the following.

### 6.1 Actor evidence

- envelope `actor_user_id` and `actor_username` — the audit-writing actor;
- `actors.responsible_actor_user_id`;
- `actors.responsible_actor_username`;
- `actors.approver_user_id` / `actors.approver_username` with `approver_status` where an approval exists;
- `actors.distinction` — `same_actor` or `separate_actor`, stating whether the writer and responsible actor are the same.

The audit writer, responsible actor, and approver must not be conflated.

### 6.2 Timestamp evidence

- `created_at` — event time, database-generated;
- `remediation.effective_at` — when the soft revoke/disable takes effect;
- `inventory.reviewed_at` — review evidence time.

### 6.3 Reason and decision evidence

- `reason_code` — bounded project-approved code;
- `reason_text` — bounded explanatory text;
- `decision` — `revoke` or `disable` only;
- `classification` — from the approved classification values;
- `decision_id` and `evidence_chain` linking to review, classification, history, and decision events;
- `inventory` with `accepted`/`approved` status and artifact hash.

### 6.4 Remediation object

- `method` — `soft_revoke` or `soft_disable`;
- `effective_at`;
- `hard_deleted` — must be `false`;
- `history_ref` — `event_ref` of the `grant_history_preserved` event;
- `decision_ref` — `event_ref` of the `grant_decision_recorded` event.

Hard deletion is not a valid path under this contract unless separately justified and explicitly approved outside this revision.

## 7. Unknown, unavailable, inapplicable, and evidence status

### 7.1 Value rules

- Required keys must not be omitted.
- A missing required value is represented as `null` plus an `unknown_fields` entry.
- `unknown_fields` entries use: `{ "field": "...", "reason": "unknown|unavailable|ambiguous|not_applicable" }`.
- No placeholder IDs, invented approvers, `"unknown"` user IDs, or assumed identities are permitted.
- External subject references must never be automatically matched to RMS accounts.
- Ambiguous subject linkage must be recorded as `ambiguous` or `unknown` and must fail closed for self-access.
- `not_applicable` may be used only where the field genuinely does not apply to the event type.

### 7.2 Blocking and non-blocking unknowns

**Blocking unknowns** make evidence incomplete and prevent final decision or remediation:

- `grant_id`;
- `record_file_id`;
- `grantee_type` and grantee identity;
- `permission`;
- inventory run/entry/artifact reference or hash;
- inventory `review_status` or `approval_status`;
- `decision_id`;
- required prior event references in `evidence_chain`;
- `decision`;
- `reason_code`;
- responsible actor identity;
- remediation `effective_at`;
- `subject_link_status` where relied upon.

**Non-blocking unknowns** must be explicit but may still allow `evidence_status = "complete"`:

- approver identity where `approver_status = "unknown"`;
- `workspace_id` where not available or not applicable;
- external reference details not used for identity matching;
- `prior_revoked_at` / `prior_revoked_by` where the grant had never been revoked;
- optional request metadata.

### 7.3 `evidence_status` states

| State | Meaning |
|---|---|
| `complete` | All blocking fields are present and valid; non-blocking unknowns are explicitly recorded; required inventory and event-chain prerequisites are satisfied. |
| `incomplete` | One or more blocking fields are missing, unknown, unavailable, ambiguous, or unsupported by inventory/event-chain evidence. No final decision or remediation may follow. |
| `not_applicable` | The event is outside a grant decision chain and has no evidence-completion gate, for example `subject_self_access_denied` or `admin_subject_account_blocked`. It must still carry explicit `unknown_fields` for inapplicable required keys. |

A decision is considered complete only when all of the following hold:

1. `evidence_status = "complete"`;
2. `decision` is one of `retain`, `revoke`, or `disable`;
3. inventory status is `accepted`/`approved` with artifact hash;
4. `evidence_chain` contains the required review, classification, and history events;
5. required actors, timestamps, and reason code are present;
6. validation succeeded before the audit write.

`refer_for_review` is not a final decision and must always be recorded through `grant_review_incomplete`.

## 8. Event-specific requirements

| Event | Required chain | Required inventory | `evidence_status` | Decision allowed |
|---|---|---|---|---|
| `grant_review_completed` | Empty or prior supporting events | Accepted or pending inventory reference | `complete` | No final decision; review outcome only. |
| `grant_review_incomplete` | Empty or prior supporting events | Inventory reference where available; otherwise explicit `not_applicable` | `incomplete` | Only `refer_for_review`. |
| `grant_classification_recorded` | Review event | Required | `complete` or `incomplete` matching review | No final decision; classification only. |
| `grant_history_preserved` | Review and classification events | Required | `complete` required to support decision | No final decision; snapshot only. |
| `grant_decision_recorded` | Review, classification, and history events | Accepted and approved with hash | `complete` only | `retain`, `revoke`, or `disable`. |
| `subject_linked_grant_revoked` | Decision and history events | Accepted and approved with hash | `complete` only | Implements `revoke`. |
| `subject_linked_grant_disabled` | Decision and history events | Accepted and approved with hash | `complete` only | Implements `disable`. |
| `subject_metadata_mapping_recorded` | Optional | Explicit reference or `not_applicable` | `not_applicable` or `complete` | No decision. |
| `admin_subject_account_blocked` | Optional | `not_applicable` | `not_applicable` | No grant decision. |
| `subject_self_access_denied` | Optional | `not_applicable` unless a specific grant is involved | `not_applicable` | No grant decision. |

## 9. Incomplete-evidence protection

1. An incomplete event must never use `grant_review_completed`.
2. An incomplete event must never use `grant_decision_recorded` with a final decision.
3. An incomplete event must never be referenced by a remediation event.
4. Validation must occur before the audit write at the audit-write boundary.
5. If a caller attempts a final decision or remediation with blocking unknowns, the write must fail closed or be redirected to `grant_review_incomplete`.
6. Silent correction of an incomplete event is prohibited. A later complete process uses a new `decision_id` and may record `supersedes_decision_id`.
7. No new database CHECK, enum, table, or column is proposed to enforce these rules; enforcement belongs in the separately authorized audit-write contract.

## 10. Classification values

Contract-level classification values, not a database enum:

- `direct_subject_grant`
- `role_grant_member_file_exposure`
- `other_person_personal_file`
- `legitimate_records_access`
- `privileged_subject_self`
- `ambiguous_unresolved`

Classification is recorded by `grant_classification_recorded`; it does not itself authorize disposition.

## 11. Storage determination

The existing `audit_logs` structure remains structurally adequate for this revised contract:

- all proposed action strings fit `String(80)`;
- IDs and references fit `String(64)`;
- actor username fits `String(50)`;
- `changes` JSON carries the structured evidence;
- no new table, enum, column, constraint, or migration is justified by this contract revision.

Current implementation and environment capability remain unverified and are not accepted by this revision.

## 12. Unresolved design questions

These questions remain for project-owner or separately authorized technical settlement. They do not change gate status.

1. **Action-name acceptance.** Confirm `grant_decision_recorded` and `grant_review_incomplete` as acceptable logical action strings under B6 §6's "approved equivalent" allowance.
2. **Inventory artifact form.** Decide whether the reviewed inventory artifact will be a versioned file, report record, or other immutable object, so `inventory_artifact_ref` and `inventory_artifact_sha256` have a stable meaning.
3. **Event reference timing.** Decide how dependent events obtain `audit_logs.id` references when written in the same transaction, or whether a client-side event reference must also be carried in `changes`.
4. **Correlation ID generation.** Define the generator and format for `request_id`/`decision_id` where no HTTP request exists.
5. **Workspace scope availability.** Decide whether `workspace_id` is blocking for complete decisions once B1 workspace data exists, versus permanently non-blocking where unavailable.
6. **Approver semantics.** Confirm that `approver_status = "unknown"` is non-blocking where the original grant has no approver evidence, versus requiring an approver for every complete decision.
7. **Runtime denial scope.** Decide whether `subject_self_access_denied` evidence is in scope for IRR-24 implementation verification or remains a separate B6/runtime verification matter.
8. **Reason code set.** Define the bounded `reason_code` values before implementation. This revision requires the field but does not invent its full value set.
9. **Inventory approval statuses.** Confirm accepted values for `review_status` and `approval_status`, including whether `not_required` is ever valid for a final decision.

## 13. Boundaries preserved

- No application code, audit implementation, database record, grant, role, permission, migration, or frozen design document was changed.
- No grant inventory was executed and no grant remediation was performed.
- No backup, restore, DDL, trigger change, or test execution occurred.
- B6 remains Closed and was not reopened.
- IRR-24 remains Open and awaiting project-owner acceptance of a settled contract.
- Other RMS development remains independently governed by its own dependencies and authorization.
