# IRR-10 Revision 3 Completion and Correction Review (Documentation Only)

**Status:** Documentation-only completion and correction review produced on 2026-11-25. This review records verification only. It does not approve IRR-10 again, reopen or redesign any settled Stage 2 decision, appoint an authoriser, close a gate, or authorize Stage 3.  
**Type:** Read-only documentation comparison. **No code, model, route, permission, seed, test, schema, Alembic migration, database inspection, database write, grant inspection, grant change, workflow change, frozen-specification change, backup, restore, or remediation operation was performed.**  
**Verified report:** `docs/IRR-10_EXCEPTIONAL_ACCESS_AUTHORISER_AND_WORKFLOW_STORAGE_REVIEW.md` Revision 3.  
**Governance records compared:** `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md`; `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md`.  
**Controlling sources compared:** `docs/B2_EXCEPTIONAL_ACCESS_SPECIFICATION.md`; `docs/FILING_DECISIONS_REGISTER.md` D4/D5; `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md` D4/D5; `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` §1.2.4; `docs/IRR-03` record in the decision record.  
**Related gate boundaries compared:** IRR-08, IRR-11, IRR-12, IRR-16, IRR-20, IRR-24, E-07-5, and the closed Phase 1 boundary.

## 1. Scope and documentation-only boundary

This review answers a narrow question: whether the recorded Stage 2 approval of IRR-10 Revision 3 matches the actual IRR-10 report revision, whether a previously identified Revision 3 correction was completed, and whether any genuine correction remains outstanding.

The review inspected documentation only. It did not:

- modify the IRR-10 report;
- modify the Implementation Readiness Decision Record;
- modify the Remaining-Gates Resolution Programme;
- modify a frozen specification or approved decision document;
- inspect or modify code, tests, models, routes, permissions, seeds, schema, or migrations;
- inspect, inventory, revoke, disable, or alter any grant;
- inspect or modify the database;
- execute a backup, restore, migration, or test;
- appoint or designate any exceptional-access authoriser or alternate;
- record a new approval or close any gate.

The Stage 2 governance records remain authoritative for the recorded outcome. The IRR-10 report remains a historical Stage 1 review artifact and was not altered by its later Stage 2 approval.

## 2. Actual report revision verified

| Check | Verified result | Evidence |
|---|---|---|
| Actual IRR-10 report file | One IRR-10 report file was found in `docs`. | `docs/IRR-10_EXCEPTIONAL_ACCESS_AUTHORISER_AND_WORKFLOW_STORAGE_REVIEW.md` |
| Latest actual revision | **Revision 3.** | Report title: “Revision 3 — Stage 1 — Not Approved”; report header: “Revision: 3”. |
| Revision 3 exists | **Yes.** | The file content is Revision 3 and includes the §4.4 Revision 3 designation-change correction. |
| Later IRR-10 revision found | **No later IRR-10 revision was found in the documentation set.** | No Revision 4 or later IRR-10 report was identified. |
| Stage 2 governance reference | Governance records refer to the same file and Revision 3. | Decision record §1.1 and §1.2; programme §2 and §7. |
| Separate correction instruction or agent completion record | **None found in the documentation set searched.** | Documentation search for IRR-10, completion records, correction instructions, and related terms found only the report, governance records, and cross-references in other gate documents. |

**Conclusion:** The latest actual IRR-10 report revision is Revision 3. The governance records do not refer to a nonexistent or later revision.

## 3. Revision 3 correction status and evidence

### 3.1 Previously identified correction

The Revision 3 header states that Revision 3 “narrows §4.4 to distinguish routine designation expiry/replacement from security, integrity, misconduct, or approval-authority suspensions/revocations,” while preserving Revision 2 scope, independence, identity-separation, and prior findings and boundaries.

That correction is present in the report:

- **Report §4.4** classifies designation changes by recorded reason and evidence.
- **Report §4.4-A** defines routine designation expiry or replacement.
- **Report §4.4-B** defines suspension or revocation for security, integrity, misconduct, or approval-authority concerns.
- **Report §4.4-C** requires preservation of historical requests, approvals, grants, access events, designation changes, and grant suspensions as immutable evidence.
- **Report §10, IRR-10-I** records the same distinction as an implementation/readiness item.
- **Report §11** recommends acceptance of the Revision 3 designation-change rule at Stage 2.

The Stage 2 records reflect the same correction:

- Decision record §1.2, approved requirements 5–10.
- Programme §7, closure criteria 5–10.

**Conclusion:** The previously identified security/integrity suspension gap was corrected in Revision 3 and carried into the recorded Stage 2 approval.

### 3.2 Consequence of each designation-change case

The report and Stage 2 records agree on the consequences:

| Designation-change case | Consequence preserved |
|---|---|
| Routine expiry or replacement | Prevent new approvals after the designation ceases to be active; identify active grants approved under that designation; flag them for independent review; allow continued enforceability only within the original resource, action, workspace, and time window while all other checks pass; prohibit extension, broadening, or silent transfer; expire at the original `ends_at` unless independently revalidated under a valid approval process. |
| Security, integrity, misconduct, or approval-authority concern | Immediately prevent new approvals; identify affected active grants; temporarily suspend them from exceptional-access enforcement; deny protected requests even inside the original time window pending independent review; allow only an independently eligible authority to reinstate through a fresh documented decision or to revoke each grant; prohibit automatic reinstatement if the designation is later restored; preserve the original expiry; preserve all history. |
| Unknown, ambiguous, or possibly security-related reason | Apply the more protective temporary-suspension treatment in §4.4-B until independent review. |
| Historical evidence | Preserve original requests, approvals, grants, access events, designation changes, and grant suspensions as separate immutable events; never rewrite or erase prior decisions. |

### 3.3 Other inconsistencies

No substantive inconsistency was identified between the report and the Stage 2 decision record on revision identity, designation scope, conflict/alternate handling, identity separation, designation-change treatment, grant-lifecycle rules, separation from ordinary grants, or authorization boundaries.

One expected document-state difference exists:

- The IRR-10 report is a Stage 1 artifact and still says “Not Approved,” “IRR-10 remains Open,” and “No such approval is recorded here.”
- The governance records state that the user subsequently approved Revision 3 at Stage 2 on 2026-11-25 and that IRR-10 is resolved at Stage 2 only.

This is not a contradiction requiring correction. The report records the pre-approval Stage 1 state; the governance records carry the later Stage 2 outcome and remain authoritative. The report was correctly preserved unchanged by the approval recording.

**Conclusion:** No further Revision 3 correction is outstanding.

## 4. Stage 2 decisions already settled

The following decisions are already settled at Stage 2 and are not reopened by this review.

1. **Formal designation separate from roles and permissions.** Exceptional-access authoriser status is a governed designation, not a role name, permission code, department, administrator status, or ordinary grant.
2. **Explicit resource scope.** Every designation must have explicit scope. No global or cross-workspace authority may be inferred from job title, role, permission, technical access, or ordinary grant. Approval authority does not confer access to underlying records or workspaces.
3. **Primary and alternate authority eligibility.** Designated Governance/Security Officer and Records Head authority classes, and an explicitly designated alternate authority, are recognized. An alternate may act only where the primary is unavailable or conflicted, with the reason and alternate identity recorded. The alternate must independently satisfy the same designation, scope, and conflict checks.
4. **Separation of duties.** The requester must never approve their own request; where requester and grantee differ, requester-versus-approver and grantee-versus-approver separation must still be validated; System Administrators must never self-authorise; role labels and permission codes are not proof of independence.
5. **D5 duration and lifecycle.** Default maximum duration is four hours; open-ended grants are prohibited; expiry is automatic and effective per request; extension requires fresh D4 approval and new lineage; old grant expiry must not be silently extended; early revocation is audited and effective on the next protected request.
6. **Resource-level scope and prohibited operations.** Grants must identify specific resources and permitted actions. Whole-workspace access, bulk/workspace-wide export, edit, delete, classification change, ownership/workspace transfer, user/role/permission management, self-approval, and actions outside the exact approved scope are prohibited.
7. **Ordinary grants remain separate.** Existing ordinary `file_access_grants` must not be repurposed, converted, or silently expanded into exceptional-access grants. `records.grant_access`, `filing.view`, `filing.manage`, and ordinary RBAC permissions are not D4 approval authority.
8. **Deny-by-default and per-request enforcement.** Every protected request requires grantee, resource, workspace, action, time, revocation, approval-integrity, download-approval, classification/clearance, and prohibited-action checks. Login-time caching of exceptional authorization is prohibited.
9. **Clearance and fail-closed audit.** Insufficient clearance denies. Any clearance override requires a separate security-policy decision. If required approval evidence or a required audit event cannot be durably recorded, the sensitive exceptional action must be denied.
10. **Designation-change handling.** Routine expiry/replacement is distinguished from security, integrity, misconduct, or approval-authority suspension/revocation, with the consequences recorded in §3.2 above.
11. **History preservation.** Approval, grant, review, suspension, reinstatement, revocation, and access-event history must be preserved through append-only evidence; corrections are appended, not used to rewrite history.
12. **Frozen baseline and gate boundaries preserved.** B2/D4/D5, IRR-03, B1 workspace isolation, employee RMS access prohibition, IRR-08 authority separation, IRR-09 workspace guard requirements, Tracking, Archive, B3, B6, and the closed Phase 1 boundary remain preserved.

These are design and governance directions only. Exact storage, workflow, DDL, code, and implementation mechanics are not settled.

## 5. Genuine correction outstanding

**No genuine Revision 3 correction was identified.**

Specifically:

- Revision 3 exists.
- The §4.4 routine-versus-security suspension correction is present.
- The correction is reflected in the approved requirements in both governance records.
- The report and governance records are consistent on the substantive design direction.
- The remaining “Open” language in the report is a preserved Stage 1 historical state, not an unresolved correction.
- No new Stage 2 approval is required for IRR-10 based on this review.

This review does not revise the IRR-10 report and does not record a new approval.

## 6. Formal primary and alternate authoriser appointments still outstanding

The Stage 2 approval did **not** appoint or designate any actual exceptional-access authoriser or alternate. This review does not appoint anyone and does not treat any existing role, permission, title, or seed entry as an appointment.

The separate governance designation process must supply, for each actual designation:

| Required element | Governance requirement |
|---|---|
| Designated identity | Actual named user identity for the primary authoriser or explicitly designated alternate. |
| Authority class | Governance/Security Officer or Records Head as appropriate to resource and governance structure; an alternate must be explicitly designated as an alternate. |
| Resource scope | Explicit Central Records, departmental, or combined scope tied to actual resources/workspaces. No inferred global or cross-workspace authority. |
| Effective dates | Effective start and end or expiry where applicable; review dates must not replace expiry. |
| Status | Active, suspended, revoked, or expired status with effective timing. |
| Approval evidence | Independent governance approval reference, approval evidence, and designator/approver identity. No self-designation or self-approval. |
| Conflict checks | Conflict-of-interest and unavailability checks, with recorded reason and alternate-routing evidence where applicable. |
| Event history | Creation, change, suspension, reinstatement, expiry, and revocation timestamps and immutable designation events. |
| Separation from technical administration | System Administrator technical privilege must not create, replace, bypass, or self-appoint D4 authority. |
| Separation from IRR-08 | D4 exceptional-access authority must remain distinct from the IRR-08 mapping authority. |

Until that governance action occurs, no actual person is appointed by this review or by the Stage 2 design approval.

## 7. IRR-10-A through IRR-10-L implementation/readiness verification register

All items below remain separate from Stage 2 design decisions. They are not resolved, implemented, or authorized by this review.

| ID | Settled Stage 2 direction | Outstanding verification or governance action | Classification |
|---|---|---|---|
| IRR-10-A | Formal authoriser designation must be separate from roles and permissions. | Define and verify the exact designation model, fields, constraints, and storage behavior. Current-state statements in the report were not revalidated against code or database in this review. | Stage 3 implementation verification. |
| IRR-10-B | Central Records, departmental, and combined scope classes are accepted as direction; no global or cross-workspace authority is inferred. | Decide and verify exact scope dimensions, precedence, workspace/resource representation, and conflict resolution. | Stage 3 implementation verification. |
| IRR-10-C | Alternate use requires a designated alternate, recorded conflict/unavailability reason, alternate identity, and independent checks. | Define exact conflict categories, required evidence fields, validation rules, and proof that substitution was formally designated rather than informal or self-authorised. | Stage 3 implementation verification. |
| IRR-10-D | Approval references must be unique, durable, retry-safe, and auditable. | Define exact generation algorithm, format, collision handling, retry behavior, and audit linkage. | Stage 3 implementation verification. |
| IRR-10-E | B2/IRR-03 controls over the frozen single-table shape; no duplicate competing same-name tables. | Resolve exact entity names, DDL, field mapping, retirement of stale `support_diagnostic_read` semantics, and migration behavior on a backup copy. | Stage 3 implementation verification. |
| IRR-10-F | Required audit evidence must be durably written before sensitive content; failure denies. | Define exact service transaction boundaries, audit-write ordering, lock scope, isolation level, retry behavior, and fail-closed behavior. | Stage 3 implementation verification; related to IRR-20 for trigger privilege and DDL auto-commit. |
| IRR-10-G | Deny-by-default per-request evaluation applies to every protected endpoint. | Inventory all current and future protected resource/action paths and verify evaluator integration on each path. | Stage 3 implementation verification. |
| IRR-10-H | Requester, grantee, approver, alternate, and identity-separation checks are accepted as direction. | Define exact actual-user identity checks, identity equivalence, conflict checks, and audit evidence; role names and permission codes are insufficient. | Stage 3 implementation verification. |
| IRR-10-I | Routine expiry/replacement differs from security-related suspension/revocation, with the consequences recorded in §3.2. | Define exact reason/evidence classification, workflow states, timing, grant-suspension enforcement, independent review mechanics, reinstatement decision evidence, no-automatic-reinstatement guard, original-expiry preservation, and immutable history. | Stage 3 implementation verification. |
| IRR-10-J | Classification/clearance denial is accepted as deny-by-default; no override without a separate security-policy decision. | Define exact policy integration for every protected resource and action. Any override requires a separate decision. | Stage 3 implementation verification; separate security-policy decision if override is sought. |
| IRR-10-K | IRR-08 mapping authority is distinct from D4 exceptional-access authority. | Keep separate designations, evidence, and approval scopes. The actual IRR-08 mapping-authority designation remains outstanding. | Separate governance action under IRR-08; not resolved by IRR-10. |
| IRR-10-L | Seed and role changes are not authorized; E-07-5 remains open. | Handle any role/permission reconciliation in a separately authorized phase; do not infer D4 authority from current seed state. | Separate governance/implementation process under E-07-5; not resolved by IRR-10. |

Questions that cannot be conclusively verified from documentation alone include exact storage entities and columns, exact conflict/unavailability evidence fields, approval-reference generation, durable audit-write ordering, actual identity-equivalence rules, endpoint inventory, exact designation-change workflow timing, classification-policy integration, and seed/role reconciliation outcomes. All remain future verification work.

## 8. Dependencies on other gates without merging decision processes

| Gate | Boundary and dependency |
|---|---|
| IRR-08 | The actual legacy department-mapping authority remains formally undesignated. IRR-10 does not appoint it and does not merge mapping authority with D4 exceptional-access authority. No mapping register, workspace mapping, seeding, or backfill may rely on an undesignated authority. |
| IRR-11 | IRR-11 is Stage 2-resolved for B3 lineage and custody design only. It does not settle IRR-10 storage, authoriser designation, or exceptional-access workflow mechanics. |
| IRR-12 | IRR-12 is Stage 2-resolved for B6 subject-self denial and remediation mechanics only. Its Stage 2 evidence direction does not close IRR-24, change D4/D5, authorize grant changes, or implement an exceptional-access audit model. IRR-10 and IRR-12 remain separate decision processes. |
| IRR-24 | IRR-24 remains open. It concerns evidence preservation during B6 grant remediation, including original grant identity, creator/approver, scope/duration, revocation date/reason/actor, and soft revoke/disable by default. IRR-10 does not resolve, absorb, or close it. |
| IRR-16 | IRR-16 remains open. It requires its own departmental outcome projection field allowlist, query predicates, event filtering, and no-click-through contract. B2 canonical resource resolution applies as a principle, but IRR-16 is not resolved here. |
| E-07-5 | E-07-5 remains open and requires separately authorized reconciliation. IRR-10 does not change seed roles or permissions and does not treat current role state as authoriser authority. |
| IRR-20 | DDL auto-commit and trigger privileges remain implementation-time verification matters, including for any future designation/event triggers. This review performs no DDL or privilege verification. |
| IRR-17, IRR-18, IRR-19, IRR-21, IRR-22, IRR-23 | These open migration, identity, reference, category, and Tracking/Archive gates remain preserved. No IRR-10 correction changes their status. |
| IRR-13, IRR-14, IRR-15 | These deferred gates remain open and separate. |
| Phase 1, Tracking, Archive, B1, B2, B3, B6 | All remain preserved under their recorded boundaries. No frozen specification or closed implementation foundation is changed. |

## 9. Exact next action and responsible governance process

1. **No further IRR-10 Revision 3 correction or second Stage 2 approval is required** based on the documentation inspected.
2. The outstanding **actual primary and alternate exceptional-access authoriser designations** must be processed by the organisation’s authorized governance designation process under D4/IRR-10. That process must produce independent approval evidence, explicit resource scope, effective dates, conflict checks, and immutable event history. This review does not perform or replace that process.
3. IRR-24, IRR-16, E-07-5, IRR-08 authority designation, and all other open or deferred gates must continue through their own evidence and decision processes. None is closed by this review.
4. If implementation is later desired, a separate **Stage 3 authorization** must define the exact scope, safeguards, permitted changes, backup/restore prerequisites, migration and rollback plan, test obligations, and verification ownership. IRR-10 Stage 2 design approval alone is not sufficient.

## 10. Stage 3 authorization boundary

**Stage 3 remains unauthorized.**

This review does not authorize code changes, model or route changes, permission changes, seed changes, test changes or test execution, database inspection, grant inspection or inventory, grant changes, schema changes, DDL, Alembic migrations, workflow implementation, audit implementation, backup execution, restore execution, or remediation operations.

IRR-10 remains **resolved at Stage 2 only**. The formal authoriser appointments remain outstanding governance actions. IRR-24 and all other open gates remain open. No new approval is recorded by this document.

## 11. Evidence limitations

- This review compared documentation only; it did not independently revalidate the IRR-10 report’s current-state statements about code, models, seeds, roles, permissions, helpers, routes, or frozen design implementation.
- No database, grant, workflow, audit-event, or backup-copy state was inspected.
- No separate IRR-10 correction instruction or agent completion record was found in the documentation set searched; absence in that set is not proof that no such record exists outside the repository.
- Exact storage, workflow, identity, scope, audit, and lifecycle questions listed in §7 cannot be conclusively resolved from documentation alone and remain Stage 3 verification items.
- The report’s Stage 1 status language and the governance records’ Stage 2 outcome are reconciled as a historical-document versus governance-record distinction, not as a substantive inconsistency.
