# IRR-24 Revision 2 — Decision-Resolution Addendum

**Date:** 2026-11-25  
**Type:** Design-resolution addendum only.  
**Status:** Project-owner directions applied to the nine unresolved questions in `docs/IRR-24_EVIDENCE_CONTRACT_REVISION_2.md`. **Not contract acceptance. Not implementation authorization. Not a gate closure.**  
**Gate status unchanged:** IRR-24 Open — contract awaiting final acceptance; IRR-12 Open; IRR-20 Open; B6 Closed; grant remediation blocked.

This addendum does not change application code, database records, grants, roles, permissions, migrations, audit implementation, or frozen design documents. The existing `audit_logs` storage architecture remains preserved.

## 1. Resolution of the nine questions

| # | Question | Project-owner direction | Resolution |
|---|---|---|---|
| 1 | Action-name acceptance | Accept `grant_decision_recorded` and `grant_review_incomplete` as logical action values in the existing audit action field; no enum. | **Resolved.** Both action strings are accepted as logical contract values stored in `audit_logs.action`. No database enum or constraint is introduced. |
| 2 | Inventory artifact form | Require a stable artifact reference and SHA256 hash with a verifiable relationship to preserved inventory evidence. | **Resolved in principle.** Exact artifact format and verification mechanics remain dependent on the accepted IRR-12 inventory process. |
| 3 | Event reference timing | Dependent events must reference actual preceding `audit_logs.id` values; related writes must follow the approved transaction and failure-handling contract. | **Resolved in principle.** No synthetic or placeholder IDs are permitted. Transaction/failure-handling details belong to separately authorized implementation work. |
| 4 | Correlation ID generation | Define stable UUID generation for `request_id` and `decision_id`, including non-HTTP operations. | **Resolved.** See Section 2. |
| 5 | Workspace scope availability | Treat `workspace_id` as non-blocking until workspace data exists; define future applicability without inventing identities. | **Resolved.** See Section 3. |
| 6 | Approver semantics | Unknown approver blocks completion whenever approval is required; never interpreted as approval. | **Resolved.** See Section 4. |
| 7 | Runtime denial scope | Keep `subject_self_access_denied` outside IRR-24 grant-review scope; preserve its separate B6/runtime context. | **Resolved.** See Section 5. |
| 8 | Reason-code vocabulary | Define a bounded reason-code vocabulary before implementation; identify values requiring further project-owner decisions. | **Partially resolved.** See Section 6. |
| 9 | Inventory statuses | Align `review_status` and `approval_status` with the separately accepted IRR-12 process; do not invent accepted statuses. | **Deferred to IRR-12.** See Section 7. |

## 2. UUID generation rule

- `decision_id` is generated once when a grant decision process begins, using UUIDv4 in canonical lowercase hyphenated form (36 characters).
- `request_id` is generated once per logical audit operation:
  - for HTTP-originated operations, an existing canonical request ID may be reused if it is a UUID and fits `String(64)`;
  - otherwise generate UUIDv4;
  - for non-HTTP or operational remediation events, always generate UUIDv4 if no approved request ID exists.
- Generated IDs are immutable once recorded.
- `decision_id` may be reused across events in the same decision process only.
- `request_id` must not be reused across unrelated decision processes.
- Both values fit the existing `String(64)` column without schema change.

## 3. Workspace applicability

- Current contract state: `workspace_id = null` with `workspace_status = "not_available"` or `not_applicable` and an explicit `unknown_fields` entry.
- `workspace_id` is **non-blocking** while authoritative workspace data does not exist.
- No workspace identity may be invented or inferred from department, role, user, subject metadata, or legacy `department_id`.
- Once authoritative B1 workspace data exists, a decision whose grant scope depends on workspace authority must populate `workspace_id` from that authoritative source. At that point, missing workspace identity becomes a blocking unknown for that decision.
- This future rule requires an authorized B1/IRR-07/IRR-08/IRR-18 dependency; it does not create workspace data now.

## 4. Approver completion rule

Each decision event must carry `approval_required` with values `true`, `false`, or `unknown`.

- If `approval_required = true`, completion requires `approver_status = "known"` plus approver user ID and username snapshot.
- If `approver_status = "unknown"`, `unavailable`, or `ambiguous` while approval is required, `evidence_status` must be `incomplete`; no final decision or remediation may follow.
- Unknown approver must never be interpreted as approval.
- If `approval_required = false`, approver identity may remain explicitly unknown and non-blocking.
- If `approval_required = unknown`, completion is blocked.

The governance rule determining when approval is required remains a dependency; this addendum does not invent approval authority.

## 5. Runtime denial scope

`subject_self_access_denied` is outside IRR-24 grant-review scope.

- It must be removed from the IRR-24 decision-chain event table or marked explicitly out of scope.
- It carries no IRR-24 `decision_id`, no inventory linkage, no grant decision, and no `evidence_chain`.
- It remains in the separate B6/runtime security context.
- This does not reopen B6 or change its Closed status.

## 6. Reason-code vocabulary

A bounded vocabulary must be defined before implementation. The following is a proposed bounded set for owner settlement; it is not accepted by this addendum:

| Proposed code | Meaning |
|---|---|
| `subject_self_exposure_confirmed` | Direct grant enables subject access to the subject's own personal file. |
| `role_member_file_exposure_confirmed` | Role grant exposes a specific member's own personal file to that member. |
| `privileged_subject_self_confirmed` | Privileged role or `view_all` would enable subject-self exposure for the specific file. |
| `authorized_retention` | Grant is preserved as independently authorized records access. |
| `non_subject_personal_file` | Grant concerns another person's personal file and is not subject-self exposure. |
| `unresolved_subject_link` | Subject linkage is ambiguous, contradictory, or unavailable. |
| `insufficient_evidence` | Required review evidence is missing or incomplete. |
| `expired_grant` | Grant expiry is the stated basis for disposition. |
| `inventory_exception` | Reviewed inventory records an exception affecting disposition. |
| `governance_decision` | Disposition rests on a separate governance decision reference. |

Values requiring further project-owner decision:

- `authorized_retention` — confirm the evidence standard for independently authorized retention.
- `expired_grant` — confirm whether expiry alone is sufficient for remediation or only for review.
- `inventory_exception` — confirm whether this can support a final decision or only `refer_for_review`.
- `governance_decision` — confirm required authority, reference format, and acceptance evidence.
- `non_subject_personal_file` — confirm it is a retention reason only and never a standalone remediation reason.

No additional reason codes may be invented during implementation without project-owner settlement.

## 7. Inventory artifact and status dependency

Stable inventory artifact requirements:

- every IRR-24 decision-chain event records `inventory.inventory_artifact_ref` and `inventory.inventory_artifact_sha256`;
- `inventory_run_id` and `inventory_entry_id` must resolve within that artifact;
- `classification_record_ref` must resolve to the reviewed classification evidence for the same entry;
- final decision and remediation events require successful verification of this relationship;
- no artifact hash or accepted status may be fabricated.

IRR-12 dependency:

- the accepted IRR-12 read-only inventory process must define the artifact format, status vocabulary, exception handling, and classification evidence;
- Revision 2's provisional `accepted` / `approved` status language must be replaced by the accepted IRR-12 values;
- until IRR-12 is accepted, no IRR-24 contract event may rely on invented review or approval statuses.

## 8. Exact contract sections requiring revision

| Revision 2 section | Required revision |
|---|---|
| §2.3 Inventory artifact relationship | Replace provisional status values with IRR-12-defined values; add verifiable artifact/hash relationship rule from Section 7. |
| §3 Logical action vocabulary | Confirm `grant_decision_recorded` and `grant_review_incomplete` as accepted logical values; mark `subject_self_access_denied` out of IRR-24 scope. |
| §4 Common event envelope | Add UUID generation rules from Section 2; add `approval_required`; clarify that `request_id`/`decision_id` are generated values, not inferred values. |
| §5.1 `grant` object | Preserve current fields; add no schema field. Ensure approver handling defers to Section 4. |
| §5.2 `original_scope` | Add `workspace_status` rule from Section 3. |
| §5.3 `original_duration` | No change except reaffirm no review-date substitution for expiry. |
| §6.1 Actor evidence | Add `approval_required` semantics and approver-blocking rule. |
| §6.3 Reason and decision evidence | Replace open reason-code requirement with the bounded vocabulary in Section 6, subject to owner settlement of flagged values. |
| §6.4 Remediation object | Reaffirm actual preceding `audit_logs.id` references and no synthetic IDs. |
| §7.2 Blocking and non-blocking unknowns | Add unknown approver when approval is required as blocking; make unavailable `workspace_id` non-blocking until B1 workspace data exists. |
| §7.3 `evidence_status` states | Add final decision condition that approval-required events cannot complete with unknown approver. |
| §8 Event-specific requirements | Remove or mark `subject_self_access_denied` out of scope; defer inventory status values to IRR-12. |
| §10 Classification values | No structural change; keep separate from reason codes. |
| §12 Unresolved design questions | Replace with this addendum's resolved/remaining question register. |

## 9. Remaining unresolved questions

1. Final acceptance of the proposed bounded reason-code vocabulary and the five flagged values in Section 6.
2. IRR-12-defined artifact format, status vocabulary, classification evidence, and exception handling.
3. Governance rule determining when `approval_required = true`.
4. Approved transaction and failure-handling contract for dependent audit event writes.
5. Live environment evidence required by IRR-20: append-only trigger behavior, JSON capacity, actor-retention behavior, fresh backup, restore drill, and rollback readiness.

## 10. Dependencies

### IRR-12

- Defines the read-only inventory process, artifact format, accepted review/approval statuses, classification evidence, and exception handling.
- Required before IRR-24 contract events can rely on inventory references or status values.
- No grant inventory may be executed under this addendum.

### IRR-20

- Supplies environment evidence for live trigger behavior, backup integrity, restore/rollback readiness, and MySQL configuration relevant to reliable append-only evidence.
- Required before any operational database change or remediation.
- Not closed by this addendum.

## 11. Boundaries preserved

- No new audit table, column, enum, constraint, or migration.
- No application code or audit implementation change.
- No grant inspection, inventory execution, remediation, database write, backup, restore, DDL, or test execution.
- B6 remains Closed and not reopened.
- IRR-24 remains Open and not accepted or closed.
- Other RMS development remains independently governed by its own dependencies and authorization.
