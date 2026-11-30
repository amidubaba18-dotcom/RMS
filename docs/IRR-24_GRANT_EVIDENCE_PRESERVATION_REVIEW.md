# IRR-24 Grant Evidence Preservation Review (Revision 1 — Stage 1 — Not Approved)

**Status:** Revision 1 Stage 1 documentation and read-only source review produced for user review. IRR-24 remains **Open**. This is **not** Stage 2 approval, **not** implementation authorization, and **not** migration authorization.  
**Type:** Documentation-only review with read-only inspection of the `audit_logs` model, audit service, and migration source. **No code, model, route, permission, seed, test, schema, Alembic migration, database record, database inspection, grant inspection, grant inventory execution, grant change, workflow change, frozen-specification change, backup, restore, or remediation operation was performed.**  
**Date:** 2026-11-25  
**Source gate:** `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md` §10 — cross-cutting gates that remain open; `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md` §6 IRR-24.  
**Related sources:** `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md` §4 and §7; `docs/B6_PERSONAL_FILE_SELF_ACCESS_RETIREMENT_SPECIFICATION.md` §6 and §7; `docs/IRR-12_B6_REMEDIATION_MECHANICS_REVIEW.md` Revision 2 §§4, 8, 14, and 15; `docs/IRR-10_REVISION_3_COMPLETION_AND_CORRECTION_REVIEW.md` boundary statements.  
**Read-only source evidence inspected:** `app/models/audit.py`; `app/services/audit.py`; `app/web/routes_admin.py` audit helper; `alembic/versions/d1cccf6aed89_initial_schema.py`; `alembic/versions/f8a07b52a666_protect_append_only_history.py`. No grant rows, audit rows, database state, or live triggers were inspected.

## 1. Scope and documentation-only boundary

IRR-24 concerns preservation and reconstructability of grant history during B6 subject-self access retirement and remediation. The central question is whether the system can preserve and demonstrate the history and authority behind affected grants: original grant identity, creator/approver where known, original scope and duration, and revocation or disablement date, reason, responsible actor, and correlation evidence.

This review only determines what can be established from documentation and read-only source inspection. It does **not**:

- inspect, inventory, revoke, disable, or alter any grant;
- inspect any database row or live trigger state;
- assume that `audit_logs` is sufficient;
- implement an audit event contract;
- add an event enum, CHECK constraint, table, column, or migration;
- close IRR-24 or record a new approval;
- reopen IRR-07 through IRR-12 or any settled Stage 2 decision;
- authorize Stage 3 implementation.

## 2. Gate scope clarification

IRR-24 is a cross-cutting grant-evidence preservation gate arising from the B6 self-access remediation finding. It is distinct from:

- **IRR-10**, which settled the design and governance direction for D4/D5 exceptional-access authorisers and workflow storage; and
- **IRR-12**, which settled the B6 runtime-denial and remediation design direction at Stage 2 only.

The term “exceptional-access grant” must not be used to merge these processes. D4/D5 exceptional-access workflow storage remains an IRR-10 Stage 2 design direction with Stage 3 implementation unauthorized. IRR-24 remains open and must be resolved through its own evidence and decision process.

Where IRR-12 identified `audit_logs` as the preferred evidence destination for B6 remediation evidence, that preference was expressly subject to verification. This review performs the documentation/source-level portion of that verification only.

## 3. Materials and findings basis

### 3.1 Documentation reviewed

- Consolidated readiness finding IRR-24: B6 grant remediation could delete evidence; preserve original grant identity, creator/approver, scope/duration, revocation date/reason/actor; soft revoke/disable by default.
- B6 §6 audit requirements: event list and required evidence content, including actor, timestamp, user/file IDs, reason, decision, grant classification, original grant identity, creator/approver where known, original scope/duration, revocation/disablement date, responsible actor, and correlation/request ID.
- B6 §7 acceptance test 8: historical grant evidence retains original identity, creator/approver, original scope/duration, revocation/disablement date, reason, and responsible actor.
- IRR-12 Revision 2 §8: `audit_logs` preferred, subject to field, capacity, preservation, append-only, and reconstructability verification; insufficiency requires stop-and-return; no new evidence table, CHECK, enum, or migration assumed.
- IRR-12 Revision 2 §15: implementation-time verification items 13 and 14 require append-only evidence and soft revoke/disable with no hard deletion of history.
- Governance records preserving IRR-24 as open and Stage 3 as unauthorized.

### 3.2 Read-only source facts

| Area | Verified source fact | Evidence limitation |
|---|---|---|
| `audit_logs` model | `AuditLog` defines `id`, `actor_user_id`, `actor_username`, `action`, `entity_type`, `entity_id`, `summary`, `changes` JSON, `ip_address`, `user_agent`, `request_id`, and `created_at`. Indexes cover entity, actor/created, and action/created. | Model inspection does not prove the live schema, field sizes, trigger deployment, or row content. |
| Audit service | `record_audit` appends an `AuditLog` to the current transaction with caller-supplied action, entity, summary, changes, request metadata, and actor snapshot. | The service does not itself define required evidence fields or validate a grant-evidence contract. |
| Append-only migration | Migration `f8a07b52a666` creates `BEFORE UPDATE` and `BEFORE DELETE` triggers on `document_movements`, `document_receipts`, and `audit_logs`, raising SQLSTATE `45000`. | The migration source exists; live trigger presence, enabled state, and privilege bypass resistance were not verified. |
| Initial schema | `audit_logs.action` is `String(80)`, `entity_type` `String(50)`, `entity_id` `String(64)`, `summary` `String(255)`, `request_id` `String(64)`, `changes` JSON, and `actor_user_id` FK `ON DELETE SET NULL`. | Actual JSON capacity and behavior on user deletion were not tested; the FK interaction with append-only protection requires implementation-time review. |
| Current audit call sites found | `record_audit` call sites were found in authentication/session flows and the admin `_audit` helper. No grant provenance or grant-remediation audit event call site was identified in the source search. | Absence in the searched source is not proof that no other component writes grant evidence, but no such capability was demonstrated by this review. |
| Grant model | IRR-12 records that `FileAccessGrant` has current-state fields for grantee, permission, grantor/granted-at, expiry, and revocation actor/time, but no reason, approver, or original-scope snapshot. | No grant rows or grant model source were inspected in this review; this fact is carried from the approved IRR-12 report. |

## 4. Can `audit_logs` provide the required evidence?

### 4.1 Structural capability

The existing `audit_logs` structure is **capable of carrying** the B6/IRR-24 evidence set in generic form:

- `action` can hold an event/action name.
- `entity_type` and `entity_id` can identify the affected grant, user, file, or remediation record.
- `actor_user_id` and `actor_username` can identify the acting user, with a username snapshot.
- `request_id` can hold a correlation/request reference.
- `created_at` provides the event timestamp.
- `changes` JSON can carry structured original grant state, classification, reason, decision, creator/approver where known, scope, duration, revocation/disablement details, responsible actor, and inventory/reference linkage.
- Migration source indicates append-only protection against ordinary `UPDATE` and `DELETE` on `audit_logs`.

No new event enum or CHECK change is required merely to write a string action and JSON payload.

### 4.2 Not sufficient as-is

The reviewed material does **not** establish that `audit_logs` is currently sufficient for IRR-24. The gaps are:

1. **No demonstrated grant-evidence event contract.** No required event names, field layout, or mandatory JSON keys for grant provenance and remediation were found in the inspected source.
2. **No demonstrated grant remediation events.** No source call site was identified that writes original grant identity, creator/approver, scope/duration, classification, reason, decision, revocation/disablement, responsible actor, and inventory reference before or during remediation.
3. **No field validation.** The audit model and service accept caller-supplied `changes` JSON without enforcing that required evidence fields are present.
4. **`summary` is limited.** The `String(255)` summary field cannot be treated as the sole evidence record; structured evidence must be in `changes`, whose exact capacity and validation remain unverified.
5. **Current-state grant fields are not sole evidence.** Revocation actor/time fields on a grant may be mutated as current state; IRR-12 already treats them as projections, not the sole remediation evidence.
6. **Append-only protection is source evidence only.** Live trigger deployment, enabled state, and privilege-bypass resistance were not verified.
7. **Actor identity retention needs verification.** `actor_user_id` uses `ON DELETE SET NULL`; interaction with append-only triggers and preservation of `actor_username` snapshots must be reviewed in an authorized implementation phase.
8. **Reconstructability is not demonstrated.** Without a defined event set and populated evidence, documentation cannot prove that the original grant state and remediation authority can be reconstructed after a grant is revoked, disabled, changed, or deleted.

**Conclusion:** `audit_logs` is a plausible and preferred evidence destination by structure, but it is **not demonstrated sufficient as-is**. It may only be relied on after an evidence contract is defined, populated, verified, and confirmed append-only under Stage 3. If it cannot meet the evidence requirements, the IRR-12-approved stop-and-return condition applies and a separate decision is required.

## 5. Evidence requirement mapping

| Required evidence | `audit_logs` mapping | Sufficiency |
|---|---|---|
| Event/action name | `action` string | Structurally capable; exact event names and allowed values not defined by this review. |
| Actor and timestamp | `actor_user_id`, `actor_username`, `created_at` | Structurally capable; identity retention and live behavior require verification. |
| Request/correlation ID | `request_id` | Structurally capable when populated consistently. |
| User ID and personal file ID | `entity_type`, `entity_id`, `changes` JSON | Capable in JSON; no dedicated fields or mandatory keys. |
| Grant ID, type, classification | `entity_type`, `entity_id`, `changes` JSON | Capable in JSON; no required schema. |
| Original grantee user/role | `changes` JSON | Capable but not currently demonstrated. |
| Original permission and scope | `changes` JSON; `summary` only supplementary | Capable in JSON; `summary` length is insufficient as sole evidence. |
| Creator and approver where known | `changes` JSON | Capable; ordinary grant state may lack approver, so captured value must be qualified as known/unknown. |
| Original duration/expiry | `changes` JSON | Capable if captured before remediation. |
| Revocation/disablement date | `created_at` plus `changes` JSON | Capable; current grant fields are not sole evidence. |
| Reason and decision | `changes` JSON | Capable; no validation currently. |
| Responsible actor for remediation | `actor_user_id`, `actor_username`, possibly separate JSON actor | Capable; must distinguish original grant actor from remediation actor. |
| Inventory/report reference | `request_id` or `changes` JSON | Capable if linked to the reviewed read-only inventory. |

No mapping above is approved for implementation by this review.

## 6. Current gap conclusion

The review identifies a documentation/source-level gap, not a live-system finding:

- The system has a generic append-only audit structure that **can** carry the evidence.
- The reviewed source does **not** demonstrate that grant provenance and remediation evidence are currently written to it.
- The system therefore cannot be assumed to preserve and demonstrate the required grant history.
- IRR-24 remains open.
- No new evidence table, event enum, CHECK change, or migration is presumed by this review.
- Any implementation must first define and approve an evidence contract, then verify population, preservation, and reconstructability before relying on `audit_logs`.

## 7. Proposed IRR-24 verification register

The following items are Stage 1 verification requirements only and are not approved by this document.

| ID | Verification item | Required outcome |
|---|---|---|
| IRR-24-A | Evidence event contract | Define approved event/action names for grant review, classification, history preservation, and revoke/disable, including required and optional fields. |
| IRR-24-B | Required-field validation | Verify that required grant-evidence fields cannot be omitted silently and that unknown values are explicitly marked. |
| IRR-24-C | Original grant snapshot | Verify that original grant identity, grantee, permission, scope, duration, creator/grantor, and approver where known are captured before remediation. |
| IRR-24-D | Remediation decision evidence | Verify that classification, reason, decision, inventory reference, responsible actor, timestamp, and correlation ID are captured. |
| IRR-24-E | Append-only enforcement | Verify live `audit_logs` UPDATE/DELETE triggers, trigger privilege behavior, and that ordinary application paths cannot alter or erase evidence. |
| IRR-24-F | Reconstructability | Verify that a reviewer can reconstruct the original grant state and remediation authority from append-only events after a grant is revoked, disabled, changed, or deleted. |
| IRR-24-G | Soft revoke/disable | Verify that remediation uses soft revoke/disable by default and that no hard deletion removes reconstructable history. |
| IRR-24-H | Capacity and field behavior | Verify `action`, `entity_id`, `request_id`, `summary`, and `changes` JSON capacity and behavior in the actual environment. |
| IRR-24-I | Actor retention | Verify actor identity preservation where users are changed or removed, including the `ON DELETE SET NULL` interaction with append-only protection. |
| IRR-24-J | IRR-12 inventory linkage | Verify that every remediated grant links to the reviewed read-only inventory and classification record. |
| IRR-24-K | Boundary preservation | Verify that IRR-24 evidence work does not implement or merge IRR-10 D4/D5 workflow storage, reopen IRR-12, or change Tracking, Archive, B1, B2, B3, B6, or Phase 1. |

## 8. Dependencies and boundaries

| Gate or baseline | Boundary |
|---|---|
| IRR-12 | Stage 2-resolved B6 runtime-denial and remediation direction only. Its `audit_logs` preference is conditional and does not close IRR-24. |
| IRR-10 | Stage 2-resolved D4/D5 design and governance direction only. Its authoriser/workflow storage direction is not implemented by this review and is not merged with IRR-24. |
| IRR-08 | Mapping-authority designation remains outstanding and unrelated to grant-evidence designation. |
| IRR-16 | Departmental outcome projection contract remains open and separate. |
| E-07-5 | Seed/role reconciliation remains open and separately authorized. |
| IRR-20 | DDL auto-commit and trigger privilege verification remain implementation-time matters relevant to append-only protection. |
| B6 | Audit requirements and soft revoke/disable preference remain authoritative; this review does not change B6. |
| B1/B2/B3 | Workspace, exceptional-access, and submission boundaries remain preserved. |
| Tracking, Archive, Phase 1 | No change is made or authorized. |

## 9. Exact next action

1. Preserve this Stage 1 review unchanged unless the user requests a focused correction.
2. Do not record Stage 2 approval or close IRR-24 in the governance documents until the user explicitly approves a Stage 2 evidence-preservation direction.
3. If user review produces a Stage 2 direction, that decision must state whether `audit_logs` is accepted as the evidence destination subject to the verification register, and must preserve the stop-and-return requirement if verification fails.
4. Exact implementation, schema, enum, migration, audit-write code, grant inventory execution, grant remediation, backup/restore work, and tests require a separate Stage 3 authorization.

## 10. Stage 3 remains unauthorized

This document does not authorize implementation, code changes, model or route changes, permission changes, seed changes, test changes or test execution, database inspection, grant inspection or inventory execution, grant changes, schema changes, DDL, Alembic migrations, audit implementation, backup execution, restore execution, or remediation operations.

IRR-24 remains **Open**. IRR-07 through IRR-12 remain Stage 2-resolved design directions only. Stage 3 implementation authorization remains separate and has not been granted.

## 11. Evidence limitations

- No database, grant row, audit row, live trigger, or deployed schema state was inspected.
- No test was executed and no backup/restore drill was performed.
- The conclusion about append-only protection is based on migration source only.
- The conclusion about current absence of grant-evidence call sites is based on the source search performed for this review; it is not a claim about unreviewed components or live data.
- Exact JSON capacity, field behavior, trigger privilege behavior, and actor-deletion behavior cannot be conclusively verified from documentation alone.
- This review cannot establish that the live application, database, grants, or audit system actually preserve or demonstrate the required history. That requires separately authorized implementation-time verification.
