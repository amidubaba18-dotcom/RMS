# IRR-10 Exceptional Access Authoriser and Workflow Storage Review (Revision 3 — Stage 1 — Not Approved)

**Status:** Revision 3 Stage 1 documentation-only review produced for user review. IRR-10 remains **Open**. This is **not** Stage 2 approval, **not** implementation authorization, and **not** migration authorization.  
**Type:** Documentation-only review. **No code, model, schema, Alembic migration, database inspection, database write, seed execution, test, workflow, frozen-specification change, or Phase 1 change was performed.**  
**Date:** 2026-11-25  
**Revision:** 3 — narrows §4.4 to distinguish routine designation expiry/replacement from security, integrity, misconduct, or approval-authority suspensions/revocations. Revision 2 scope, independence, identity-separation, and all prior findings and boundaries are preserved.  
**Source gate:** `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md` §7 — IRR-10 exceptional-access authoriser governance.  
**Related findings:** `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md` §5 IRR-10; `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md` IRR-03 approval; `docs/B2_EXCEPTIONAL_ACCESS_SPECIFICATION.md`; `docs/FILING_DECISIONS_REGISTER.md` D4/D5; `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md`; `docs/IRR-07_WORKSPACE_CAPABILITIES_RESOLUTION.md`; `docs/IRR-08_LEGACY_DEPARTMENT_MAPPING_EVIDENCE_REPORT.md`; `docs/IRR-09_WORKSPACE_GUARD_AND_TRIGGER_TECHNICAL_DESIGN_REVIEW.md` Revision 2.  
**MySQL reference basis (read-only):** no new MySQL reference review was performed for this Stage 1 report; database-specific verification remains implementation-time work.

## 1. Executive conclusion

The B2/D4/D5 policy direction is settled at specification level, and IRR-03 already approved the broad additive model direction. What remains unresolved for IRR-10 is the concrete governance-and-storage design: how designated Governance/Security Officer, Records Head, and alternate authority identities are formally recorded, changed, conflict-checked, referenced, audited, and connected to enforceable time-bound grants.

The safe Stage 1 review position is:

1. **Exceptional access remains a separate authorization path.** It is not a workspace capability, not an ordinary `file_access_grants` record, not a global RBAC permission, and not an administrative bypass.
2. **Approval authority must come from formal designation with explicit resource scope, not from role names alone.** Current roles and permissions do not establish eligible D4 authorisers, and approval authority does not confer access to the underlying records or workspaces.
3. **Workflow records must preserve approval integrity and lineage.** Requests, grants, resource scope, permitted actions, extension lineage, revocation, and immutable events must be represented in a way that supports per-request enforcement. Designation changes must also distinguish routine expiry/replacement from security-related suspension or revocation using recorded reason and evidence.
4. **Conflict and unavailability routing must be evidence-driven.** Alternate authority use is valid only where the primary is unavailable or conflicted, the reason plus alternate identity are recorded, and the alternate independently satisfies the same designation, scope, and conflict checks as a primary authoriser.
5. **Enforcement must be deny-by-default and per-request.** Expiry, revocation, exact resource/action match, separate download approval, classification/clearance checks, prohibited-action denial, and immutable audit writes apply on every protected request.
6. **Fail closed when required audit or approval evidence cannot be durably recorded.**
7. **IRR-10 remains Open** until the user approves a Stage 2 design direction. Exact SQL, DDL, migrations, seed changes, workflow code, and database writes remain unauthorized.

The most important gaps identified in this review are: no current designated-authoriser storage, no exact conflict/unavailability evidence contract, no approval-reference generation rule, no resolved DDL mapping from the frozen single-table design to the approved IRR-03 entity set, and no defined durable audit-write ordering for sensitive allow decisions.

## 2. Review basis and boundaries

### 2.1 Materials reviewed

This review used read-only inspection of existing documentation and source files:

- B2 frozen specification and freeze note.
- D4/D5 in `docs/FILING_DECISIONS_REGISTER.md`.
- D1–D14 reconciliation addendum entries for D4/D5.
- IRR-03 approved model direction in `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md`.
- IRR-10 source finding in `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md`.
- Work package 4 requirements in `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md`.
- IRR-07 Stage 2-approved ordinary-versus-exceptional path direction.
- IRR-08 distinction between mapping authority and exceptional-access authority.
- IRR-09 Revision 2 boundary that database guards do not replace service authorization or transaction management.
- Current identity, role, permission, ordinary grant, and audit models.
- Current seed role/permission catalogue and authorization helpers.
- Frozen v2.5.3 `exceptional_access_grants` section.

### 2.2 Boundaries preserved

Nothing in this review:

- approves IRR-10;
- authorizes implementation, migration, DDL, trigger creation, seed execution, database writes, or workflow changes;
- changes B2, B1, B3, B6, D1–D14, or any frozen specification;
- creates roles, permissions, authoriser designations, or exceptional grants;
- repurposes ordinary `file_access_grants`;
- resolves E-07-5 or changes the closed Phase 1 foundation;
- changes Tracking or Archive behavior;
- appoints an IRR-08 mapping authority;
- weakens Central Records/departmental workspace isolation.

Employees must never receive RMS accounts or direct RMS access. Central Records remains exclusively managed by authorised Records Officers. System Administrator remains technical-only and must never self-authorise exceptional access. Mandatory `dept.file.file_into` file-scope expiry remains preserved; a review date must never substitute for expiry.

## 3. Current-state findings

| Area | Current-state fact | IRR-10 implication |
|---|---|---|
| User/role model | `users` link to one `role`; `roles` and `permissions` exist; no designated authoriser entity exists in current models. | Eligibility cannot be inferred from role membership alone. Formal designation storage is required. |
| Built-in roles | Seed roles are `System Administrator`, `Records Officer`, `Department Officer`, `Management`, and `Auditor`. No `Governance/Security Officer`, `Records Head`, or alternate-authority designation entity is present. | D4 approver classes are not currently represented. Seed changes require separate authorization. |
| System Administrator | Seed currently grants System Administrator all permission codes, but IRR-07 direction and E-07-13 require technical administration separated from records management. E-07-5 remains open. | Existing seed state must not be treated as D4 authority. System Administrator must never self-authorise. |
| Ordinary grants | `file_access_grants` supports user/role grantee, `view`/`download`/`manage`, nullable expiry, and revocation fields. | This is an ordinary grant mechanism only. It lacks D4/D5 workflow, exact resource set, separate download approval, extension lineage, conflict handling, and per-request event contract. |
| Authorization helpers | Current helpers check permissions, department scope, clearance, and ordinary active grants. No exceptional-access evaluator or per-request exceptional audit event exists. | A separate B2 evaluator/service boundary is required. Existing helpers must not be silently extended into D4/D5. |
| Frozen design | Frozen v2.5.3 defines one `exceptional_access_grants` table with `support_diagnostic_read` and no request/workflow/resource/action/event model. | IRR-03 controls over this shape. Exact DDL resolution must avoid duplicate or competing tables with the same name. |
| B2 freeze | Q-B2-1 accepted: insufficient clearance denies; any override requires a separate policy decision. Q-B2-2 accepted: ordinary grants are not repurposed. | Report must preserve deny-by-default clearance and separate ordinary grant handling. |
| IRR-07 direction | Ordinary workspace capability and exceptional access are independent paths. Missing approval or audit evidence denies the exceptional action. | Exceptional access design must not combine with capability checks into a single permissive condition. |
| IRR-08 boundary | Exceptional-access authority is distinct from mapping authority. | Do not conflate IRR-08 mapping-authority designation with D4 authoriser designation. |
| IRR-09 boundary | Database guards are defense in depth, not authorization or transaction management. | Database constraints may support integrity, but service logic remains primary for authoriser eligibility, workflow state, and enforcement. |

## 4. Proposed authoriser designation design direction

No storage design is approved. The following is a Stage 1 design direction for review.

### 4.1 Formal designation must be separate from roles

A designated authoriser should be represented as a governed designation record, not inferred from role name, permission code, department, or administrator status.

Minimum logical attributes for review:

- designated user identity;
- authority class: Governance/Security Officer, Records Head, or explicitly designated alternate;
- explicit resource scope, with exact storage-level granularity still to be resolved;
- effective start and end or expiry, where applicable;
- active/suspended/revoked/expired status;
- independent governance approval reference and evidence;
- designator/approver identity;
- creation, change, suspension, and revocation timestamps;
- immutable designation events;
- conflict-scope metadata, where applicable.

Required rules:

- no self-designation;
- no self-approval of designation changes;
- no System Administrator authority to create, replace, or bypass designation by technical privilege alone;
- no authority from role membership without an active, in-scope designation;
- no global or cross-workspace authority may be inferred from job title, role, permission, technical administrator status, or ordinary grant;
- authority to approve exceptional access does not itself confer access to the underlying records or workspaces;
- designation changes must be auditable and must not silently transfer authority;
- designation revocation or suspension must block new approvals immediately after it takes effect;
- treatment of grants approved before designation change requires a separately reviewed rule and must preserve history.

### 4.2 Scope model remains an open decision

B2 says authorisers act “as appropriate to resource and governance structure,” but does not define the exact storage-level scope model.

Revision 2 distinguishes three approval-scope classes for review:

| Scope class | Meaning |
|---|---|
| Central Records approval scope | Designation may approve exceptional access to Central Records resources only. |
| Departmental approval scope | Designation may approve exceptional access to resources in explicitly listed departmental workspace scope only. |
| Combined approval scope | Designation may approve both Central Records and explicitly scoped departmental resources only where formally designated for both. |

Required scope rule: every designation must have explicit resource scope. No global or cross-workspace authority may be inferred from job title, role, permission, technical administrator status, or ordinary grant. Authority to approve exceptional access does not itself confer access to the underlying records or workspaces.

Exact scope dimensions, precedence, and conflict resolution remain implementation/readiness verification matters under IRR-10-B.

### 4.3 Designation lifecycle

Proposed lifecycle direction:

1. nomination or proposal;
2. independent governance approval with approval reference and evidence;
3. active designation;
4. suspension, change, expiry, or revocation;
5. immutable event history preserved.

Review dates may be recorded for governance review but must not replace expiry where an expiry exists. This does not alter the mandatory file-scope expiry rule for `dept.file.file_into`.

### 4.4 Effect of designation change on existing grants (Revision 3)

Designation changes must be classified by recorded reason and evidence. Routine designation expiry or replacement is not equivalent to suspension or revocation for a security, integrity, misconduct, or approval-authority concern. The system must have enough recorded reason and evidence to distinguish these cases. If the reason is unknown, ambiguous, or indicates a possible security/integrity concern, the more protective temporary-suspension treatment in part B applies until independent review.

**A. Routine designation expiry or replacement**

- Prevent the affected authoriser from approving new requests after the designation ceases to be active.
- Identify active grants approved under that designation.
- Flag those grants for independent review.
- Pending review, grants may remain enforceable only within their original approved resource, action, workspace, and time window, provided all other per-request checks pass.
- No extension, broadening, or silent transfer is permitted.
- Grants expire at their original `ends_at` unless independently revalidated under a valid approval process.

**B. Suspension or revocation for a security, integrity, misconduct, or approval-authority concern**

- Immediately prevent new approvals under the affected designation.
- Identify all active grants approved under that designation.
- Temporarily suspend affected active grants from exceptional-access enforcement pending independent review.
- Suspended grants must deny protected requests, even if their original time window has not expired.
- An independently eligible authority may review, reinstate through a fresh documented decision, or revoke each affected grant.
- Reinstatement must preserve the original approval history and record the independent review, justification, decision, and approval reference.
- A grant must never be automatically reinstated merely because the designation is later restored.
- Original expiry continues to apply; review cannot extend the original grant.

**C. Historical evidence**

- Preserve original requests, approvals, grants, and access events.
- Record designation changes and resulting grant suspensions as separate immutable events.
- Never rewrite or erase historical approval decisions.

These are proposed rules for review only. Exact workflow state, timing, enforcement mechanics, and recorded reason/evidence classification remain implementation-time verification work under IRR-10-I.

## 5. Proposed workflow storage design direction

No SQL or DDL is proposed. The entity names below describe the IRR-03 approved direction as a logical model for review.

### 5.1 `exceptional_access_requests`

Logical purpose: record the request and decision workflow.

Minimum logical content:

- request reference or ID;
- requester identity;
- grantee identity where different from requester;
- target workspace;
- explicit resource set;
- requested actions;
- requested start and end;
- justification;
- status;
- conflict/unavailability context;
- proposed authoriser and alternate, where applicable;
- decision, decision reason, decision timestamp, and approval reference;
- immutable request events.

### 5.2 `exceptional_access_grants`

Logical purpose: record the enforceable grant after approved request decision.

Minimum logical content:

- link to approved request;
- grantee identity;
- authoriser and alternate identity, if any;
- approval reference;
- approved workspace and resource set snapshot;
- permitted actions;
- separate download approval and justification where applicable;
- required `starts_at` and `ends_at`;
- maximum duration evidence;
- status;
- extension lineage pointer;
- revocation actor, time, and reason where applicable;
- immutable grant events.

### 5.3 Resource scope records

Logical purpose: bind the grant to exact canonical resources.

Minimum logical content:

- grant or request linkage;
- controlled resource type;
- canonical resource ID;
- resolved workspace ID;
- immutable locator/reference snapshot;
- optional version reference;
- multi-resource set count or summary where applicable.

Unknown, unsupported, unresolved, deleted, or workspace-ambiguous resources must deny. Raw URL IDs are never sufficient.

### 5.4 Action records or flags

Logical purpose: represent only explicitly approved permitted actions.

Permitted action direction from B2:

- `view_metadata`;
- `view_content`;
- `download_copy` only with separate explicit justification and approval.

Prohibited actions must not be representable as allowed exceptional actions: edit, delete, classification change, ownership/workspace transfer, user/role/permission management, self-approval, bulk/workspace-wide export, whole-workspace access, or any action outside exact resource/action/time scope.

### 5.5 `exceptional_access_events`

Logical purpose: immutable audit and evidence trail.

Minimum event direction:

- request created/rejected/approved;
- grant created/activated if used, denied, extended, revoked, expired;
- download approved/denied;
- access attempt allowed/denied;
- designation-related events where integrated into workflow evidence.

Events must be append-only. Corrections must be appended as explicit correction events, not silent rewrites.

### 5.6 Frozen-design reconciliation

The frozen single-table `exceptional_access_grants` shape is not sufficient for B2/IRR-03. Implementation must not create two competing tables with the same name. The exact naming, migration, field mapping, retirement of stale `support_diagnostic_read` semantics, and compatibility treatment remain Stage 3 design/implementation work under separate authorization.

## 6. Approval integrity, conflict, and alternate authority

### 6.1 Eligible authoriser checks

Before an approval is valid, the service must verify that the approver:

- has an active, formally approved designation;
- has designation scope covering the requested resource and workspace;
- is independent of the request;
- passes the same independence and conflict checks as a primary authoriser, including no requester self-approval, no System Administrator self-authorisation, and no policy conflict;
- is using primary authority only where primary authority is appropriate;
- if acting as alternate, is an explicitly designated alternate and the reason for alternate routing is recorded;
- cannot appoint or substitute another alternate through an informal or self-authorised process.

### 6.2 Conflict and unavailability evidence

B2 requires conflict/unavailability handling but does not define the exact evidence contract. Revision 2 requires that any alternate-authoriser path use a formally designated alternate and record:

- primary authoriser identity;
- conflict or unavailability reason;
- alternate authority identity;
- alternate designation evidence;
- confirmation that no informal or self-authorised alternate substitution occurred;
- decision timestamp and approval reference.

Exact conflict categories and validation rules remain an open design issue.

### 6.3 Approval reference

Approval references must be unique, durable, retry-safe, and auditable. A reference must not itself grant authority; it is evidence linking request, approval, grant, and events to the same governed decision. Exact generation algorithm, format, collision handling, and retry behavior remain implementation-time design work.

### 6.4 Identity separation checks (Revision 2)

The service must validate actual user identities, not role labels or permission codes:

- the requester must never approve their own request;
- where requester and grantee differ, the service must still validate requester-versus-approver and grantee-versus-approver separation;
- an approver must independently satisfy the applicable designation, resource scope, conflict, and separation-of-duties rules;
- different role names or permission codes are not proof of independence;
- equivalent or reused identities must be treated as the same identity for self-approval prevention where the implementation identifies them as such;
- every separation decision must be recorded in the immutable event trail with enough evidence to review it.

No approval is valid if any required separation check fails.

## 7. Grant lifecycle and per-request enforcement

### 7.1 Lifecycle rules

- No grant is enforceable before approved request decision.
- `starts_at` and `ends_at` are required.
- Default maximum duration is four hours; stricter durations are allowed.
- Open-ended grants are prohibited.
- Expiry is effective on every request when the approved end is reached, without requiring a background status update.
- Early revocation is supported, audited, and effective on the next protected request.
- Extension requires a fresh D4 approval and new lineage; old `ends_at` must not be mutated forward.
- Multi-resource access requires explicit enumeration and justification.
- Whole-workspace access and workspace-wide export are denied by default under exceptional access.

### 7.2 Per-request enforcement sequence

The service-layer enforcement direction is deny-by-default:

1. authenticate the session and reject inactive, locked, or expired sessions;
2. resolve the canonical resource(s) and workspace(s);
3. evaluate ordinary authorization under approved rules;
4. if ordinary access allows, allow under ordinary rules and do not manufacture an exceptional grant;
5. otherwise evaluate the exceptional grant for grantee, resource, workspace, and action;
6. verify approval integrity, independence, no self-approval, and no System Administrator self-authorisation;
7. verify active status, time window, non-revocation, exact resource match, and exact action match;
8. verify separate download approval where download is requested;
9. verify classification/clearance under the accepted deny-by-default rule;
10. verify no prohibited action and no bulk/workspace-wide export;
11. durably record the allow/deny audit event before returning sensitive content;
12. allow only the exact approved action; otherwise deny.

Login-time caching of exceptional authorization is prohibited. Active sessions do not extend expired or revoked grants.

### 7.3 Audit-write failure

If required approval evidence or required audit event cannot be durably recorded, the sensitive exceptional action must be denied. This fail-closed rule is mandatory and must not be satisfied by writing an audit record later.

### 7.4 Transaction and race considerations

The request/grant/audit workflow must be service-transactional. Exact lock scope, isolation level, audit-event ordering, and handling of concurrent revocation versus access attempts require implementation-time verification. The design must not assume that a trigger or constraint can manage actor identity, approval authority, workflow atomicity, or retry behavior.

## 8. Compatibility and non-repurposing rules

Revision 2 preserves D4/D5; B2 and the approved IRR-03 logical entity direction; the four-hour maximum default duration; fresh approval for extensions; separate download approval; exact resource and action scope; deny-by-default enforcement; classification/clearance restrictions; fail-closed audit requirements; ordinary `file_access_grants` separation; Central Records and departmental workspace isolation; the employee RMS access prohibition; IRR-08 mapping-authority separation; and IRR-09 workspace guard requirements. IRR-10-A through IRR-10-L remain implementation/readiness verification requirements wherever they remain applicable; Stage 2 review does not resolve implementation details requiring verification.

- Ordinary `file_access_grants` remain unchanged unless separately approved.
- `records.grant_access` and other ordinary RBAC permissions are not D4 approval authority.
- `filing.view` and `filing.manage` are not exceptional access and do not authorize data access.
- Workspace capabilities never grant exceptional access; exceptional access never creates workspace capability or membership.
- D4 exceptional authority is distinct from IRR-08 mapping authority.
- Central Records and departmental isolation remain intact.
- Inactive-workspace historical access under exceptional rules requires explicit approved governance policy and remains time-bound, resource-scoped, and audited.
- Employee RMS accounts and direct RMS access remain prohibited.
- Tracking, Archive, B3, B6, and the closed Phase 1 foundation remain unchanged.
- E-07-5 remains open and requires separately authorized reconciliation.

## 9. Implementation-time verification requirements

Before any authorized implementation, the following must be verified on a backup copy or in a separately approved implementation review:

1. exact DDL for the logical entities, with no duplicate or competing same-name tables;
2. exact FK, UK, CK, index, generated-column, and type alignment;
3. append-only event enforcement and trigger naming/order compatibility;
4. authoriser designation scope, status, and expiry behavior;
5. conflict/unavailability evidence contract;
6. approval-reference uniqueness and retry safety;
7. request/grant lifecycle state transitions;
8. extension lineage and immutability of prior grants;
9. per-request evaluator integration for every protected endpoint;
10. durable audit-write ordering for allow and deny decisions;
11. concurrent revocation, expiry, and access-attempt behavior;
12. ordinary grant behavior unchanged;
13. classification/clearance deny-by-default enforcement;
14. prohibited action and bulk-export denial;
15. backup-copy validation and rollback drill;
16. trigger privilege and DDL auto-commit review under IRR-20;
17. regression coverage for Phase 1, Tracking, and Archive.

## 10. Open design issues requiring resolution

| ID | Issue | Required resolution |
|---|---|---|
| IRR-10-A | No current storage exists for formal authoriser designation. | Define and approve a designation model separate from roles and permissions. |
| IRR-10-B | Authoriser scope granularity is unresolved, including Central Records, departmental, and combined scope. | Decide scope dimensions, precedence, and exact resource scope while preserving the rule that no global or cross-workspace authority is inferred and approval authority does not confer access. |
| IRR-10-C | Conflict/unavailability evidence contract is not exact. | Define required reasons, identities, evidence fields, validation rules, and proof that alternate substitution was formally designated rather than informal or self-authorised. |
| IRR-10-D | Approval-reference generation is undefined. | Define uniqueness, durability, retry safety, and audit linkage before implementation. |
| IRR-10-E | Frozen single-table shape conflicts with the approved IRR-03 entity set. | Resolve exact DDL and naming without duplicate competing tables. |
| IRR-10-F | Durable audit-write ordering for sensitive allow decisions is not yet specified. | Define service transaction and fail-closed behavior before protected endpoints exist. |
| IRR-10-G | Per-request evaluator integration depends on future endpoint inventory. | Define every protected resource/action path before implementation. |
| IRR-10-H | “Independent authoriser” identity/conflict detection needs exact rules. | Define actual-user identity checks, identity equivalence, requester/approver and grantee/approver separation, conflict checks, and alternate routing; role names or permission codes are insufficient. |
| IRR-10-I | Effect of designation expiry, replacement, suspension, or revocation on existing grants is unresolved, including the distinction between routine and security-related cases. | Define recorded reason/evidence classification; immediate blocking of new approvals; identification and review of affected active grants; routine pending-review rules under §4.4-A; temporary suspension and fresh documented reinstatement under §4.4-B; no automatic reinstatement; original expiry; and preservation of historical approval/event evidence. |
| IRR-10-J | Classification/clearance enforcement is accepted as deny-by-default but not implemented. | Define exact policy integration; no override without separate security-policy decision. |
| IRR-10-K | IRR-08 mapping authority must not be conflated with D4 exceptional authority. | Keep separate designations, evidence, and approval scopes. |
| IRR-10-L | Seed and role changes are not authorized and E-07-5 remains open. | Handle any role/permission reconciliation in a separately authorized phase. |

These issues do not authorize changes now. They identify what must be resolved under a later approved design and implementation phase.

## 11. Recommendation for Stage 2 review

For user review only, the recommended Stage 2 decision direction would be:

- accept formal authoriser designation as a governed identity record separate from roles, with explicit resource scope;
- accept the Central Records, departmental, and combined approval-scope distinction in §4.2, including the rule that approval authority does not confer access;
- accept the alternate-authoriser independence and identity-separation requirements in §§6.1, 6.2, and 6.4;
- accept the Revision 3 designation-change rule in §4.4, including routine expiry/replacement pending review and temporary suspension of affected grants for security, integrity, misconduct, or approval-authority concerns;
- accept the IRR-03 entity set as the workflow storage direction, with exact DDL deferred;
- accept conflict/unavailability evidence, approval-reference durability, and append-only event requirements as mandatory;
- accept deny-by-default per-request enforcement, four-hour maximum default duration, fresh extension approval, separate download approval, prohibited-action denial, and fail-closed audit behavior;
- preserve ordinary `file_access_grants`, current roles/seed, Tracking, Archive, B3, B6, and the closed Phase 1 foundation;
- require IRR-10-A through IRR-10-L to be resolved before Stage 3;
- keep IRR-10 Open until explicit Stage 2 approval;
- keep Stage 3 implementation unauthorized even after Stage 2 approval.

No such approval is recorded here.

## 12. Boundary statement

This Revision 3 document is a Stage 1 technical review only. It does not approve IRR-10, does not mark IRR-10 resolved, and does not authorize code, models, schema changes, Alembic migrations, seeds, database inspection, database writes, tests, workflow changes, frozen-specification changes, or Phase 1 changes. The scope, independence, identity-separation, and revised designation-change rules are design directions for review only. IRR-07, IRR-08, and IRR-09 remain Stage 2 resolved decision directions only. IRR-10 remains Open. Stage 3 implementation remains unauthorized for all gates.
