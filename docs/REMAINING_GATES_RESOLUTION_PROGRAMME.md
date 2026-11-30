# Remaining-Gates Resolution Programme (Documentation Only)

**Status:** Documentation-only programme. IRR-07 Revision 5 approved at Stage 2 as a decision direction and resolved at Stage 2 only; IRR-08 Revision 3 approved at Stage 2 as a decision direction and resolved at Stage 2 only; IRR-09 Revision 2 approved at Stage 2 as a technical design direction and resolved at Stage 2 only; IRR-10 Revision 3 approved at Stage 2 as a design and governance decision direction and resolved at Stage 2 only; IRR-11 Revision 4 approved at Stage 2 as a design direction and resolved at Stage 2 only; IRR-12 Revision 2 approved at Stage 2 as a design direction and resolved at Stage 2 only; IRR-16 Revision 2 approved at Stage 2 as a design direction and resolved at Stage 2 only; IRR-20 approved at Stage 2 and resolved at Stage 2 only as a verification protocol. IRR-20 does not mean that MySQL configuration, trigger privileges, migration readiness, backup integrity or rollback capability have been verified; those remain outstanding implementation-readiness requirements. IRR-24 approved at Stage 2 as a grant-evidence preservation direction and resolved at Stage 2 only as such a direction; `audit_logs` is conditionally preferred and not verified sufficient, and all IRR-24 verification and remediation requirements remain open. Actual mapping-authority designation for IRR-08 remains an outstanding prerequisite. The IRR-10 approval does not appoint any actual exceptional-access authoriser; any required formal designation remains a separate governance action. **Not implementation authorization. Not migration authorization. No code, model, schema, Alembic migration, database record, test, workflow, or frozen-specification changes authorized.**  
**Date:** 2026-11-25  
**Source decisions:** `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md`  
**Related evidence:** `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md`; `docs/IRR-06_STATUS_MAPPING_EVIDENCE_REPORT.md`  
**Overall verdict:** Specification governance has made strong progress; IRR-07, IRR-08, IRR-09, IRR-10, IRR-11, IRR-12, and IRR-16 are resolved at Stage 2 only, and IRR-20 is Stage 2-resolved as a verification protocol only with environment evidence still open; IRR-24 is Stage 2-resolved as a grant-evidence preservation direction only with verification and remediation still open; other outstanding gates remain open; implementation readiness is **not ready**; implementation authorization is **not granted**.

## 1. Purpose

This programme resolves the remaining implementation-readiness gates through staged, read-only inspection and documentation deliverables. Each gate must produce a reviewable resolution document or decision record. Nothing in this programme permits implementation, schema changes, migrations, database operations, or changes to frozen specifications.

The programme began with IRR-07, IRR-08, IRR-09, IRR-10, and IRR-11, then addressed IRR-12, separately recorded the IRR-16 departmental outcome projection security contract, approved the IRR-20 verification protocol, and approved the IRR-24 grant-evidence preservation direction. The order is deliberate:

1. Workspace capabilities and departmental permissions.
2. Legacy department-to-workspace mapping.
3. Workspace database guards and triggers.
4. Exceptional-access authoriser governance.
5. Submission lineage and custody contract.
6. Personal-file self-access retirement and grant-evidence preservation.
7. Departmental outcome projection security contract.
8. MySQL DDL, trigger privilege and rollback verification protocol.
9. B6 grant-evidence preservation direction.

## 2. Approved decision directions already recorded

| ID | Direction | Scope |
|---|---|---|
| IRR-01-P | Document precedence rule | Approved decision direction only. |
| IRR-02-P | Central Records `owning_department_id IS NULL` | Approved decision direction only. |
| IRR-03-P | B2 exceptional-access model direction | Approved decision direction only. |
| IRR-04-P | Canonical `file_reference VARCHAR(80)` | Approved decision direction only. |
| IRR-05-P | BIGINT alignment with exact-key verification | Approved with amendment; decision direction only. |
| IRR-06-P | Conservative status-mapping direction | Approved with amendment; mapping direction only, not a completed conversion decision. |
| IRR-07 | Workspace capability catalogue and departmental permissions | Revision 5 approved at Stage 2 as a decision direction; resolved at Stage 2 only; Stage 3 implementation not authorized. |
| IRR-08 | Legacy `department_id` mapping and workspace ownership | Revision 3 approved at Stage 2 as a decision direction; resolved at Stage 2 only; actual mapping-authority designation outstanding; Stage 3 implementation not authorized. |
| IRR-09 | Workspace database guards and triggers | Revision 2 approved at Stage 2 as a technical design direction; resolved at Stage 2 only; Stage 3 implementation not authorized. |
| IRR-10 | Exceptional-access authoriser governance | Revision 3 approved at Stage 2 as a design and governance decision direction; resolved at Stage 2 only; no actual authoriser appointed; Stage 3 implementation not authorized. |
| IRR-11 | B3 submission lineage and custody contract | Revision 4 approved at Stage 2 as a design direction; resolved at Stage 2 only; Stage 3 implementation not authorized. |
| IRR-12 | B6 remediation mechanics | Revision 2 approved at Stage 2 as a design direction; resolved at Stage 2 only; Stage 3 implementation not authorized. |
| IRR-16 | B3 departmental outcome projection security contract | Revision 2 approved at Stage 2 as a design direction; resolved at Stage 2 only; five §3.2 display-representation questions remain implementation-time details; IRR-16-A through IRR-16-K remain open verification requirements; Stage 3 implementation not authorized. |
| IRR-20 | MySQL DDL, trigger privilege and rollback verification protocol | Approved at Stage 2 and resolved at Stage 2 only as a verification protocol; MySQL configuration, trigger privileges, migration readiness, backup integrity and rollback capability are not verified; outstanding evidence remains open; Stage 3 implementation and live migration not authorized. |
| IRR-24 | B6 grant-evidence preservation direction | Approved at Stage 2 and resolved at Stage 2 only as a grant-evidence preservation direction; `audit_logs` is conditionally preferred and not verified sufficient; IRR-24-A through IRR-24-K and all verification/remediation requirements remain open; Stage 3 implementation and grant remediation not authorized. |

These approvals do not close the remaining implementation gates and do not authorize implementation. IRR-07, IRR-08, IRR-09, IRR-10, IRR-11, IRR-12, and IRR-16 are resolved only at the Stage 2 decision-direction level; IRR-20 is resolved only at the Stage 2 verification-protocol level; IRR-24 is resolved only at the Stage 2 grant-evidence-preservation-direction level.

## 3. Programme rules

Every work package in this programme must follow these rules:

1. **Documentation-only:** produce reviewable documents, not code, models, tests, migrations, schema, or database changes.
2. **Read-only inspection:** SELECT/queries and file inspection are permitted; no writes, DDL, DML, Alembic operations, restores, or test runs that create data.
3. **Frozen baselines unchanged:** do not edit the frozen Filing design, compatibility addendum, architecture/migration plan, D1–D14 register, B1/B2/B3/B6 specifications, or closed Phase 1 implementation.
4. **Proposals remain proposals:** resolution documents must clearly label recommendations as pending Stage 2 approval unless the user has explicitly approved them.
5. **No implementation authorization:** approval of a resolution document is not authorization to implement.
6. **Security invariants preserved:** no resolution may weaken Departmental/Central Records isolation, B2 controls, B3 lineage/custody, or B6 subject-self retirement and evidence preservation.

### Approval-stage terminology

| Stage | Meaning |
|---|---|
| **Stage 1 — Proposal reviewed** | The user has inspected the documentation. Review alone does not approve the proposal. |
| **Stage 2 — Decision direction approved** | The user explicitly approves the proposal, possibly with amendments. This settles policy/design direction only. |
| **Stage 3 — Implementation separately authorized** | A separate explicit authorization identifies implementation scope, phase, safeguards, and permitted changes. Only then may authorized implementation work begin. |

Stage 2 approval never grants Stage 3 implementation authorization.

## 4. Work package 1 — IRR-07: workspace capabilities and departmental permissions

**Priority:** 1  
**Status:** Resolved at Stage 2 — Revision 5 approved as decision direction only on 2026-11-25; Stage 3 implementation not authorized  
**Resolution document:** `docs/IRR-07_WORKSPACE_CAPABILITIES_RESOLUTION.md` (Revision 5; document and history preserved)  
**Objective:** Define a complete, reviewable workspace capability catalogue and permission model without modifying closed Phase 1, including the Revision 2 and Revision 3 amendments, the focused Revision 4 governance and security corrections, and the Revision 5 final corrections on mandatory file-scope expiry, administrative authority separation, and historical status labelling.

### Required inspection

- Current permission catalogue in `app/services/seed.py`.
- Current role-to-permission mapping and Phase 1 Filing restriction to `filing.view`/`filing.manage`.
- Frozen Filing design `workspace_access_assignments` and capability-related rules.
- B1 workspace ownership and immutable identity rules.
- B3 departmental submission/outcome visibility rules.
- Current authorization helpers in `app/security/authorization.py`.

### Required resolution content

- Proposed capability code catalogue, separated from global permissions, with separation-of-duties rationale.
- Capability-to-workspace-type rules for Central Records and departmental workspaces.
- Exact boundaries for `filing.view` and a decision recommendation for `filing.manage`.
- Proposed E-07-13 direction excluding System Administrator from Filing codes and routine workspace capabilities.
- Separate ordinary and exceptional authorization paths; exceptional access must never create ordinary workspace access.
- Full B2/D4/D5 restrictions on every exceptional request, including independent eligible approval, no self-approval, maximum four-hour default duration, fresh extension approval, automatic expiry/revocation, separate download approval, prohibited operations, and fail-closed audit evidence.
- Workspace-scoped capability profile creation, assignment, standard/optional capability sets, revocation, and audit rules.
- Exact file-scope mechanism for `dept.file.file_into`, including approval, no self-grant, exact scope, mandatory expiry timestamp that a review date cannot replace, immediate revocation, role/workspace-change handling, revalidation at use, audit-failure denial, and no repurposing of legacy `file_access_grants`.
- Formal designation, separation of duties, conflict routing, limits, change, and revocation of departmental authorities; explicit `Department Officer` versus `Department Filing Officer` relationship.
- Consistent workspace-scoped capability-profile terminology; no access inherited from profile labels; explicit audited workspace assignments for all default capabilities.
- Grant/revoke/reactivate workflow and event requirements.
- Admin/UI contract at specification level, including governance limits on `admin.workspace_capabilities`, the distinction between technical screen entry, administrative interface authority, and governance authority, no self-granting, System Administrator exclusion from records-management grants, and denial where required audit evidence cannot be recorded.
- Seed strategy that does not reopen or alter closed Phase 1 and preserves E-07-5 for authorised reconciliation.
- Role mapping proposal that preserves Records Officer authority and employee exclusion.
- Three-stage distinction between proposal reviewed, decision direction approved, and implementation separately authorized.
- Tests required before any future implementation.

### Closure criteria

Stage 2 approval was recorded on 2026-11-25 for `docs/IRR-07_WORKSPACE_CAPABILITIES_RESOLUTION.md` Revision 5. IRR-07 is resolved at Stage 2 only as a decision direction. The Revision 5 document and its history are preserved. The approval covers the proposed capability catalogue, workspace-scoped capability profiles, departmental authority governance, ordinary-versus-exceptional authorization separation, `dept.file.file_into` file-scope allowance controls, System Administrator restrictions, and the administrative authority distinctions documented in Revision 5.

The mandatory expiry requirement is preserved for every file-scope allowance; a review date must never substitute for expiry. B1, B2, B3, B6, and all previously approved D1–D14 decisions remain preserved. E-07-5 remains open and requires separately authorized reconciliation. IRR-08 has since been approved at Stage 2 as recorded in §5. IRR-09 has since been approved at Stage 2 as recorded in §6. IRR-10 has since been approved at Stage 2 as recorded in §7. IRR-11 has since been approved at Stage 2 as recorded in §8. IRR-12/B6 has since been approved at Stage 2 as recorded in §9. IRR-16 has since been approved at Stage 2 as recorded in §10. IRR-20 has since been approved at Stage 2 as a verification protocol as recorded in §11; its environment evidence remains open. IRR-24 has since been approved at Stage 2 as a grant-evidence preservation direction as recorded in §12; its verification and remediation requirements remain open.

Stage 3 implementation authorization must be requested and granted separately with an explicit scope and safeguards. No implementation, code change, schema change, migration, seed execution, database write, test, workflow change, or frozen-specification change is authorized by this Stage 2 decision.

### 4.1 Proposed E-07-5 verification charter and evidence matrix (Class A preparation only)

**Status:** Proposed preparation material only. It is not a new report, not a gate closure, not an appointment, not a verification result, not Class C authorization, and not Stage 3 implementation authorization. E-07-5 remains **open** and requires separate authorization. No live application or database inspection is executed by this section.

#### 4.1.1 Historical starting evidence — not current state

The following figures are historical starting evidence previously recorded in the IRR-07 review. They must not be described as the current live state unless a separately authorized Class C inspection confirms them:

- seed source previously defined 36 permission codes;
- the historical live permission catalogue previously had 34 codes;
- `filing.view` and `filing.manage` were historically absent from the live catalogue;
- the historical seed generator granted `System Administrator` all seed codes, including Filing codes;
- historical role and user-role counts reflected an older matrix;
- no seed execution, permission change, role change, database write, or grant change was performed by that review.

This section asserts no current live facts.

#### 4.1.2 Objective and scope

The objective of a future, separately authorized E-07-5 verification is to establish what exists, identify differences, and determine whether those differences comply with approved decisions. It is not a permission-redesign exercise.

Every finding must distinguish three things:

1. **Existing state:** what the seed source and database actually contain at the time of the authorized inspection.
2. **Approved target direction:** what approved governance decisions require for the future Filing permission model.
3. **Implementation disposition:** what may eventually need to change, recorded only as a candidate for a separate authorization.

A difference between existing state and approved target direction is not permission to modify the system.

#### 4.1.3 Future evidence sources

A future Class C authorization may define read-only access to the following sources. This list does not authorize access now:

- seed source defining permission codes and role-to-permission assignments;
- live permission catalogue, role catalogue, role-permission links, and user-role membership counts where needed to explain drift;
- approved governance baselines, including the implementation-readiness decision record, IRR-07 Revision 5, B1, B2, B3, B6, D1–D14 decisions, and the closed Phase 1 boundary;
- previously recorded IRR-07 evidence as historical context only.

Exact queries, connection method, evidence-capture format, credential handling, reviewer ownership, and access duration must be defined in the future Class C authorization. Ordinary grants, exceptional-access grants, audit rows, workspace mappings, and `file_access_grants` are outside this E-07-5 evidence scope unless separately included under their own gates.

#### 4.1.4 Reconciliation fields

The evidence matrix must use the following fields. No current values are populated here.

| Field | Required content |
|---|---|
| Item ID | Stable identifier for each permission code, role, or role-permission link examined. |
| Source scope | Seed source, live catalogue, role table, role-permission link table, or user-role count source. |
| Historical starting value | Value previously recorded in IRR-07, explicitly labelled historical. |
| Authorized current observation | Value observed only under a future Class C authorization; blank until then. |
| Approved target direction | Approved requirement or direction, with source reference. |
| Comparison result | `aligned`, `seed-only historical`, `missing/extra code`, `role-link mismatch`, `unresolved target`, or `out-of-scope`. |
| Three-way finding | `existing state`, `approved target direction`, or `implementation disposition candidate`. |
| Disposition status | `no change`, `candidate for separately authorized implementation`, `governance decision required`, or `blocked/insufficient evidence`. |
| Governance basis | Decision record, approved specification, or other controlling source. Do not use job title, role name, seed entry, permission code, or technical access as authority evidence. |
| Evidence reference | Read-only evidence location, capture identifier, timestamp, and scope. |
| Preparer/observer | Person who prepared or captured the evidence, as recorded in the Class C authorization. |
| Independent reviewer | Independently authorized reviewer; no reviewer is appointed by this section. |
| Acceptance status | `pending`, `accepted`, `rejected`, or `requires governance return`, with reasons and limitations. |
| Notes and limitations | Ambiguities, exclusions, conflicts, and any stop-condition outcome. |

#### 4.1.5 Decision rules

The future verification must apply approved decisions only:

1. `filing.view` is limited to generic Filing module entry and does not independently authorize records, workspaces, submissions, volumes, folios, documents, custody, or issuance access.
2. `filing.manage` has no distinct justified future purpose; its recorded retirement direction concerns the future catalogue only and does not alter the closed Phase 1 baseline.
3. `System Administrator` must not receive Filing codes through a full-catalogue generator and receives no Central Records or departmental workspace capabilities by default; technical administration remains separate from records-management authority.
4. Role names, permission codes, seed entries, clearance values, department scope, technical access, or administrator status do not appoint or evidence exceptional-access authority.
5. Existing built-in roles and capability-profile labels do not themselves grant workspace capabilities; workspace capability assignment remains subject to the approved IRR-07 model and separate authorization.
6. Ordinary and exceptional authorization paths remain separate; E-07-5 verification must not combine them.
7. No unresolved design question may be settled inside E-07-5. Such a question must return through the appropriate governance process.
8. No implementation disposition may be executed under E-07-5. Any change requires a later, explicitly authorized Stage 3 slice.
9. IRR-08 mapping authority, IRR-10 authoriser appointments, IRR-12/IRR-24 grant and evidence work, and workspace mapping/backfill remain outside E-07-5 unless separately authorized.

#### 4.1.6 Independent reviewer and acceptance requirements

A future Class C authorization must identify an independent reviewer. No reviewer is appointed here, and the documentation preparer may not appoint or self-certify the reviewer.

Acceptance requires:

- recorded reviewer identity and authority basis under the Class C authorization;
- independence from the person who created or executed the inspection;
- explicit review of scope, evidence, comparison results, exceptions, and limitations;
- recorded acceptance, rejection, or governance-return decision;
- separation of verified findings from implementation disposition candidates;
- confirmation that no seed, permission, role, grant, workspace capability, schema, code, or operational change occurred.

No acceptance may close E-07-5 or authorize implementation.

#### 4.1.7 Stop conditions

The future inspection must stop and return when:

- Class C authorization is absent, expired, ambiguous, or exceeded;
- access cannot be limited to read-only inspection;
- a write, seed execution, DDL/DML operation, grant change, test execution, or workflow action is proposed;
- evidence is incomplete, ambiguous, or cannot be independently reproduced;
- authority would have to be inferred from a role, permission, seed entry, job title, technical access, or administrator status;
- IRR-08 mapping, workspace seeding, backfill, or `workspace_id` population would be required without genuine mapping-authority designation;
- IRR-10 authoriser appointment or designation would be inferred or required;
- ordinary grants, exceptional-access grants, audit rows, audit evidence, or `file_access_grants` would be inspected outside their own authorized gates;
- the finding conflicts with approved B1, B2, B3, B6, IRR-07, D1–D14, or closed Phase 1 boundaries;
- an unresolved design question requires a governance decision; or
- an independent reviewer cannot be identified under the Class C authorization.

#### 4.1.8 Explicit exclusions

This charter and matrix do not authorize or perform:

- live application or database inspection now;
- creation, retirement, assignment, or reassignment of permissions;
- role creation, role changes, or user-role assignment changes;
- seed execution or seed/code changes;
- exceptional-access authoriser appointment or designation;
- workspace capability grants or workspace membership changes;
- workspace mapping, mapping-register approval, seeding, backfill, or `workspace_id` population;
- grant inspection, grant remediation, audit-row inspection, or audit-evidence design under other gates;
- test execution;
- schema, model, route, migration, permission, grant, or frozen-specification changes;
- closure of E-07-5; or
- Stage 3 implementation of any kind.

#### 4.1.9 Future Class C authorization boundary

Any future Class C authorization must expressly state:

- the named E-07-5 objective and scope;
- permitted read-only sources and fields;
- permitted inspection method and evidence-capture format;
- least-privilege access terms and credential-handling limits;
- preparer, independent reviewer, and acceptance ownership;
- reconciliation fields and decision rules;
- stop conditions and reporting route;
- exclusions, including no implementation and no appointment;
- expiry or review point for the authorization.

A Class C authorization for E-07-5 would permit read-only reconciliation evidence only. It would not authorize permission redesign, implementation, workspace mapping, grants, exceptional-access workflows, Tracking changes, Archive changes, or unrelated migrations.

## 5. Work package 2 — IRR-08: legacy department-to-workspace mapping

**Priority:** 2  
**Status:** Resolved at Stage 2 — Revision 3 approved as decision direction only on 2026-11-25; actual mapping-authority designation outstanding; Stage 3 implementation not authorized  
**Resolution document:** `docs/IRR-08_LEGACY_DEPARTMENT_MAPPING_EVIDENCE_REPORT.md` (Revision 3; preserved unchanged by this recording)  
**Objective:** Define evidence rules for mapping existing departmental data into Filing workspaces without inventing ownership or access.

### Required inspection

- Current `record_files.department_id` usage and legacy rows/counts, read-only.
- Current `departments` data, read-only.
- B1 rules prohibiting direct copy from legacy `department_id`.
- Frozen design workspace/department constraints.
- D12 ownership/provenance separation.
- IRR-06 zero-row and status-mapping evidence for interaction with cutover scope.

### Required resolution content

- Proposed mapping sources and evidence hierarchy.
- Rules for identifying CR-like legacy rows.
- Rules for `workspace_id`, `owning_department_id`, and `originating_department_id`.
- Unresolved-row disposition rules.
- Reconciliation report format.
- Explicit prohibition on inventing a workspace to satisfy `NOT NULL`.

### Closure criteria

IRR-08 is resolved at Stage 2 only. The user approved Revision 3 as decision direction, including the evidence hierarchy, mapping register framework, positive Central Records placement evidence, row-specific departmental evidence requirements, field-population rules, unresolved-row dispositions, reconciliation requirements, and prohibition on inventing workspaces. The user also approved the governance rule requiring formal designation of mapping authority, separation of proposer/reviewer/approver, no self-approval or self-designation, and auditable mapping decisions.

The Stage 2 approval does **not** appoint or designate the actual mapping authority. Actual designation remains a separate outstanding governance action and prerequisite. No mapping register may be treated as approved, and no workspace mapping, seeding, or backfill may rely on an undesignated authority. D1–D14, B1/B2/B3/B6, Tracking compatibility, Archive compatibility, and the closed Phase 1 boundary remain preserved. IRR-06 status conversion remains subject to its separate approved direction and implementation prerequisites. Stage 3 implementation remains unauthorized and requires separate explicit approval with scope and safeguards.

**Cross-reference:** the external governance dependency clarification in §7 applies equally to this IRR-08 gate. The documentation preparer cannot appoint the mapping authority; no appointment may be inferred, assumed, or fabricated; and mapping-register approval, workspace mapping, seeding, backfill, and `workspace_id` population remain prohibited until genuine designation and approval evidence exist.

## 6. Work package 3 — IRR-09: workspace database guards and triggers

**Priority:** 3  
**Status:** Approved at Stage 2 — Revision 2 approved as a technical design direction only on 2026-11-25; resolved at Stage 2 only; Stage 3 implementation not authorized  
**Resolution document:** `docs/IRR-09_WORKSPACE_GUARD_AND_TRIGGER_TECHNICAL_DESIGN_REVIEW.md` (Revision 2; not modified by this recording)  
**Objective:** Define the exact review process and technical conditions for future B1 workspace guards and triggers, without writing SQL for implementation.

### Required inspection

- B1 E1 service-validation and trigger requirements.
- Frozen design constraints for `filing_workspaces`, `record_files`, `workspace_id`, and identity immutability.
- Current MySQL 8.0.46 environment facts already recorded in IRR-06 evidence.
- Existing FK dependencies and storage-engine facts.
- M0 backup/rollback safeguards.

### Required resolution content

- Proposed guard inventory.
- Trigger-vs-service responsibility matrix.
- Transaction sequencing requirements.
- Concurrent workspace deactivation/reactivation and file-operation locking protocol, including workspace-first exclusive row locking and retry handling.
- Inactive-workspace update rules.
- Controlled correction path.
- MySQL privilege and `log_bin_trust_function_creators` review requirements.
- Backup-copy validation and rollback drill requirements.

### Closure criteria

IRR-09 is resolved at Stage 2 only. The user approved Revision 2 at Stage 2 as a technical design direction on 2026-11-25. The approval accepts the layered enforcement model: service-layer authorization and validation, database structural constraints, and B1 triggers as defense in depth. The guard inventory and trigger-versus-service responsibility boundaries are accepted as design directions, not approved SQL. The workspace-first exclusive row-locking protocol in §7.1 is a mandatory design requirement; all file-operation paths must follow it, and any path capable of bypassing it is an implementation blocker. Inactive-workspace rules, controlled-correction requirements, privilege verification, backup-copy validation, and rollback requirements remain mandatory. IRR-09-A through IRR-09-I remain implementation-time verification requirements where applicable.

The approval does not authorize exact SQL, trigger creation, DDL, migration, database writes, seeding, backfill, or any other Stage 3 work. Stage 3 implementation requires a separate explicit authorization with scope and safeguards. IRR-08's actual mapping-authority designation remains outstanding, and no workspace mapping, seeding, or backfill may rely on an undesignated authority. D1–D14, B1/B2/B3/B6, Tracking compatibility, Archive compatibility, and the closed Phase 1 boundary remain preserved. All previously approved decisions and all other outstanding gates remain preserved.

## 7. Work package 4 — IRR-10: exceptional-access authoriser governance

**Priority:** 4  
**Status:** Resolved at Stage 2 — Revision 3 approved as a design and governance decision direction only on 2026-11-25; Stage 3 implementation not authorized; no actual exceptional-access authoriser appointed  
**Resolution document:** `docs/IRR-10_EXCEPTIONAL_ACCESS_AUTHORISER_AND_WORKFLOW_STORAGE_REVIEW.md` (Revision 3; not modified by this recording)  
**Objective:** Define how B2 designated authorisers and alternates are represented, changed, conflict-checked, and audited.

### Required inspection

- B2 authorization rules, including independent authorisation, conflict/unavailability evidence, no self-authorisation, and alternate authoriser path.
- D4/D5 reconciliation addendum requirements.
- Current user/role model, read-only.
- IRR-03 approved exceptional-access model direction.
- Audit requirements in the frozen design and B2.

### Required resolution content

- Proposed authoriser designation storage model.
- Governance/Security Officer, Records Head, and alternate authority representation.
- Change workflow and audit requirements.
- Conflict-of-interest and unavailability evidence contract.
- Approval reference generation requirements.
- Per-request event write contract.
- Explicit boundary that ordinary `file_access_grants` are not repurposed.

### Closure criteria

IRR-10 is resolved at Stage 2 only. The user approved `docs/IRR-10_EXCEPTIONAL_ACCESS_AUTHORISER_AND_WORKFLOW_STORAGE_REVIEW.md` Revision 3 at Stage 2 as a design and governance decision direction only on 2026-11-25. The approved requirements are:

1. Formal exceptional-access authoriser designation remains separate from ordinary application roles and permissions.
2. Authoriser scope must be explicitly designated; no authority is inferred from job title, role, or technical access.
3. Requesters cannot approve their own requests. System Administrators cannot self-authorise.
4. Primary and alternate authoriser routing must be formally designated, independently verified, and auditable.
5. Routine authoriser expiry or replacement must be distinguished from security-related suspension or revocation.
6. For routine expiry or replacement, existing grants may remain enforceable only within their original scope and expiry while independently reviewed. They cannot be extended, broadened, or silently transferred.
7. Where suspension or revocation involves security, integrity, misconduct, or approval-authority concerns, affected active grants must be temporarily suspended and protected requests denied pending independent review.
8. Reinstatement requires a fresh, independently authorised and documented decision. There must be no automatic reinstatement.
9. Original grant expiry remains applicable; reinstatement must not silently extend it.
10. Historical approvals and events must remain preserved and immutable.
11. Existing ordinary `file_access_grants` must not be repurposed as exceptional-access grants.
12. All applicable B2, D4, D5, IRR-03, workspace-isolation, employee-access prohibition, and audit requirements remain preserved.

This Stage 2 approval does not appoint or designate any actual exceptional-access authoriser or alternate. That remains a separate governance action. Exact storage, workflow, DDL, per-request enforcement, audit integration, and IRR-10-A through IRR-10-L implementation/readiness verification remain future work requiring separate Stage 3 authorization. No exceptional-access tables, models, services, permissions, routes, migrations, seeds, workflows, or database operations are authorized. D1–D14, B1/B2/B3/B6, Tracking compatibility, Archive compatibility, the closed Phase 1 boundary, IRR-08 mapping-authority separation, IRR-09 workspace guard requirements, and all other outstanding gates remain preserved.

**External governance dependency clarification.** The person preparing and maintaining the RMS documentation is not authorized to appoint the IRR-08 mapping authority or the IRR-10 primary and alternate exceptional-access authorisers. The project currently has no access to the organization's actual governance body for obtaining or confirming these appointments. No appointment may be inferred, assumed, or fabricated, and no names, identities, authority classes, scopes, effective dates, expiry dates, approval references, conflict checks, or designation evidence may be invented. Preparing templates, proposed procedures, or appointment records does not constitute an appointment. Accordingly, the IRR-08 mapping-authority designation remains outstanding and externally dependent, and the IRR-10 primary and alternate exceptional-access authoriser appointments remain outstanding and externally dependent. IRR-08 workspace mapping, mapping-register approval, seeding, backfill, and `workspace_id` population remain prohibited until the required genuine designation and approval evidence exist. IRR-10 authoriser-dependent workflow implementation and testing cannot be treated as complete without genuine appointments. These dependencies must be satisfied through actual organizational governance approval, with recorded evidence. This clarification does not change either gate to appointed, approved, completed, or resolved, does not alter their Stage 2 decision-direction approvals or any other gate status, does not imply that the governance design is rejected, and does not authorize Stage 3 implementation.

## 8. Work package 5 — IRR-11: B3 submission lineage and custody contract

**Priority:** 5  
**Status:** Resolved at Stage 2 — Revision 4 approved as a design direction only on 2026-11-25; Stage 3 implementation not authorized  
**Resolution document:** `docs/IRR-11_B3_SUBMISSION_LINEAGE_AND_CUSTODY_CONTRACT_REVIEW.md` (Revision 4; preserved unchanged by this recording)  
**Objective:** Define the event/storage and reset contract for resubmissions while preserving original identity and fresh custody processing.

### Required inspection

- B3 frozen baseline.
- Frozen design `file_submissions`, `file_submission_items`, and `file_submission_events`.
- D3/D6/D14 reconciliation requirements.
- IRR-06 status direction interaction with returned/rejected/cancelled/withdrawn parents.
- Current Tracking/Archive boundaries.

### Required resolution content

- Proposed lineage columns/events.
- Event type set and immutable event contract.
- Custody-resolved evidence definition.
- `submission_ref` generation and retry guard.
- One-active-child guard.
- Acknowledgement reset semantics.
- Departmental outcome visibility field allowlist and no-click-through rule.
- Required regression tests.

### Closure criteria

IRR-11 is resolved at Stage 2 only. The user approved `docs/IRR-11_B3_SUBMISSION_LINEAGE_AND_CUSTODY_CONTRACT_REVIEW.md` Revision 4 at Stage 2 as a design direction only on 2026-11-25. The approved design directions are:

1. `prior_submission_id` as the sole canonical immutable parent-child lineage edge; root IDs, resubmission numbers, reverse pointers, and lineage events remain derived, optional, or corroborating only.
2. Append-only submission and custody-event records, with lineage separate from receipt, custody, acknowledgement, acceptance, and ownership.
3. Custody continuity and the §8 evidence matrix, including the distinction between dispatched originals and never-dispatched originals that remain with the identified custodian at the known location.
4. Safe `submission_ref` generation with collision, transaction-failure, client-retry/idempotency, and post-commit exposure rules; no committed reference is reused.
5. Transactional one-active-child enforcement and idempotent repeated requests.
6. Explicit acknowledgement resets and fail-closed reset evidence.
7. Separation of submission business-event history from security/audit evidence; unauthorized access denials do not create submission business events.
8. Fail-closed handling of contradictory lineage or custody records through append-only correction or resolution events.

B3 and approved D3/D6/D14 remain authoritative. Tracking, Archive, B1 workspace isolation, B2 exceptional-access controls, IRR-09 workspace guard requirements, IRR-10 Stage 2-only status, the closed Phase 1 boundary, and all other outstanding gates remain preserved. The IRR-11 report and its revision history are preserved unchanged by this recording.

This Stage 2 approval does not authorize implementation, schema changes, table or trigger creation, DDL, migrations, seeds, database operations, workflow development, tests, or frozen-specification changes. Exact lineage columns, event enum values, custody-event storage, `submission_ref` format and idempotency scope/retention details, active-child guard mechanism, acknowledgement-reset payload, departmental outcome allowlist, and IRR-11-A through IRR-11-N implementation/readiness verification remain future work requiring separate Stage 3 authorization.

## 9. Work package 6 — IRR-12: B6 remediation mechanics

**Priority:** 6  
**Status:** Resolved at Stage 2 — Revision 2 approved as a design direction only on 2026-11-25; Stage 3 implementation not authorized  
**Resolution document:** `docs/IRR-12_B6_REMEDIATION_MECHANICS_REVIEW.md` (Revision 2; preserved unchanged by this recording)  
**Objective:** Define runtime-denial-first and evidence-preserving remediation mechanics for personal-file subject self-access retirement.

### Required inspection

- B6 frozen baseline.
- `app/security/authorization.py` subject-self branch.
- `app/web/routes_main.py` subject-self dashboard counting.
- `file_access_grants` structure and current grant rows, read-only.
- D10 reconciliation requirements.
- IRR-24 grant-evidence preservation requirement.

### Required resolution content

- Subject-account detection approach.
- Direct grant vs role-based grant classification.
- Legitimate Records Officer grant precedence.
- Subject-self denial precedence even for a subject user holding Records Officer role.
- Evidence/audit schema for revocation or disablement.
- Admin guardrails preventing new subject-self grants.
- Runtime-denial-first sequencing before any reviewed grant remediation.
- Required tests for view, download, dashboard counts, search/listing, ordinary grants, exports, and future endpoints.

### Closure criteria

IRR-12 is resolved at Stage 2 only. The user approved `docs/IRR-12_B6_REMEDIATION_MECHANICS_REVIEW.md` Revision 2 at Stage 2 as a design direction only on 2026-11-25. The approved direction accepts D10 and B6-G1 as controlling; exact legacy `subject_user_id` linkage only for the deny-only runtime retirement gate and read-only grant inventory; subject-self denial precedence over direct grants, role grants, `records.view_all`, privileged role names, and clearance for the subject's own personal file; B1/B2-governed Records Officer access to other people's personal files; no blanket role revocation; individual member/file role-grant assessment; one shared deny-first boundary for all current and future personal-file access paths; dashboard counts based only on applicable approved access rules; `audit_logs` as the preferred evidence destination subject to implementation-time verification and stop-and-return if insufficient, with no new evidence table, event enum, CHECK change, or migration presumed; narrowly scoped admin guardrails; a reproducible, read-only, evidence-backed, non-mutating future inventory; and targeted remediation after runtime denial, reviewed classification, explicit authorization, backup/restore readiness, and rollback planning.

The approval explicitly preserves the admin identity limitation: because no authoritative employee registry exists, exact legacy subject links may identify known candidate accounts only; external employee references must not be automatically matched to RMS accounts; automated guardrails must not claim unsupported employee-identity detection; the prohibition on employee RMS accounts remains a governing policy and is not weakened; and any future authoritative employee identity source or matching mechanism requires a separate decision.

The required regression coverage and evidence-preservation requirements in Revision 2 are accepted as implementation-time requirements. This Stage 2 approval does not authorize code changes, implementation, model/route/permission/seed changes, test changes or test execution, database inspection, grant inventory execution, grant revocation/disablement/modification, schema changes, DDL, migrations, backup/restore execution, remediation operations, or changes to Tracking, Archive, Phase 1, or frozen specifications. IRR-24 has since been approved at Stage 2 only as a separate grant-evidence preservation direction, with its verification and remediation requirements still open; all other outstanding gates remain preserved.

## 10. Work package 7 — IRR-16: departmental outcome projection security contract

**Priority:** 7  
**Status:** Resolved at Stage 2 — Revision 2 approved as a design direction only on 2026-11-25; Stage 3 implementation not authorized  
**Resolution document:** `docs/IRR-16_DEPARTMENTAL_OUTCOME_PROJECTION_SECURITY_CONTRACT_REVIEW.md` (Revision 2; preserved unchanged by this recording)  
**Objective:** Define the departmental outcome projection security contract for authorized own-submission visibility, Central Records non-exposure, and prevention of indirect disclosure.

### Stage 2 decision recorded

The user approved `docs/IRR-16_DEPARTMENTAL_OUTCOME_PROJECTION_SECURITY_CONTRACT_REVIEW.md` Revision 2 at Stage 2 as a design direction only on 2026-11-25. IRR-16 is resolved at Stage 2 only. The approval is limited to the departmental outcome projection security design direction. The approved directions are:

1. The default four-condition own-submission predicate in §3.1: authorised departmental source workspace, recorded submitting actor, required workspace-scoped capability including `dept.submission.view_own`, and unambiguous valid canonical submission identity/workspace association.
2. No automatic visibility from same-department membership, departmental role, `records.view_all`, privileged role names, originating department metadata, subject identity, or Central Records authority.
3. No delegated or shared departmental submission visibility unless separately approved by an explicit governance decision; no delegation mechanism is invented or approved.
4. The restricted response-field categories and safe representation limits in §3; an allowed category does not authorise every underlying database field.
5. No exposure of internal Central Records identifiers, profiles, workspace navigation, CR-held attachments, CR result references as navigable links or lookup keys, or CR result access through the outcome projection.
6. The common authorised result set requirement in §5.0 across every output, including lists, detail, search, autocomplete, filters, sorting, facets, pagination totals, dashboard counts, badges, exports, reports, events, timelines, attachments, lineage summaries, errors, and denials.
7. The search, listing, autocomplete, filtering, sorting, pagination, count, badge, export, report, event, attachment, error, and denial protections in §5.
8. Independent authorization for every parent, child, and lineage element; lineage integrity does not confer visibility.
9. Fail-closed behaviour for unresolved actor, workspace, resource, or lineage relationships.
10. Separation of security-denial evidence from business submission-event history.

### Display-representation qualification

The five §3.2 display-representation questions remain implementation-time representation details and are not decided by this Stage 2 approval. They remain subject to these mandatory restrictions: Central Records internal identifiers remain hidden; CR result references remain hidden by default and any separately approved display must be non-navigational and must not become an API lookup key; internal CR staff identities, account IDs, profiles, and unrelated staff information remain hidden; status, decision, withdrawal, and timeline text must use approved vocabulary and exclude internal CR workflow details; custody-resolution evidence references remain non-navigational and must not provide access to internal evidence; lineage display must independently satisfy the approved visibility predicate and must not imply access to inaccessible submissions; and no delegated/shared departmental visibility is permitted without a separate governance decision. No exact display label, identifier format, staff-display policy, or delegation mechanism is invented or approved.

### Verification requirements

IRR-16-A through IRR-16-K remain open implementation/readiness verification requirements. Stage 2 approval does not mean their implementation has been verified. Exact query predicates, field values, safe representations, export definitions, report fields, event payloads, attachment handling, count behaviour, error behaviour, route behaviour, and test execution require separate Stage 3 authorization.

### Stage 3 boundary and preserved gates

This Stage 2 approval grants no implementation authorization. No route, query, field, event, export, report, permission, test, schema, migration, database, or workflow change is authorized. Stage 3 requires a separate explicit decision with defined scope and safeguards. IRR-11 Revision 4 remains Stage 2-resolved and is not reopened. IRR-12 remains Stage 2-resolved only. IRR-24 has since been approved at Stage 2 only as a separate grant-evidence preservation direction, with its verification and remediation requirements still open. IRR-10 remains Stage 2-resolved only, with actual exceptional-access authoriser appointments outstanding. IRR-08 authority designation remains outstanding. IRR-20 verification requirements, E-07-5, and all other outstanding gates remain preserved. This approval does not close, merge, or resolve any other gate. B1 workspace isolation, B3 §10 restrictions, D3/D6/D9/D12/D14, IRR-07 `dept.submission.view_own`, and Tracking, Archive, and Phase 1 boundaries remain preserved. The IRR-16 report and its revision history are preserved unchanged by this recording.

## 11. Work package 8 — IRR-20: MySQL DDL, trigger privilege and rollback verification protocol

**Priority:** 8  
**Status:** Stage 2-resolved as a verification protocol only on 2026-11-25; MySQL configuration, privileges, migration readiness, backup integrity and rollback capability not verified; Stage 3 implementation and live migration not authorized  
**Resolution basis:** Existing governance and design evidence only; no new IRR-20 review report was created and no live environment evidence was inspected.  
**Objective:** Record the mandatory verification protocol for Filing migrations, MySQL DDL implicit commits, trigger privileges, backup-copy validation and restore rollback.

### Stage 2 decision recorded

The user approved the IRR-20 migration, MySQL DDL, trigger privilege and rollback verification protocol at Stage 2 on 2026-11-25. IRR-20 is **Stage 2-resolved as a verification protocol only**. This does not mean that MySQL configuration, trigger privileges, migration readiness, backup integrity or rollback capability have been verified. The approved mandatory directions are:

1. Filing migrations must be small, staged and additive-first.
2. Initial Filing migrations must not perform destructive drops or renames unless separately justified and explicitly authorized.
3. MySQL DDL implicit commits, including trigger DDL, must be treated as hard transaction boundaries.
4. Alembic transaction wrapping must not be represented as a complete rollback mechanism for DDL.
5. Restore from a verified backup is the primary rollback strategy for DDL-related failures.
6. A fresh verified backup must be created before each authorized live migration. The historical M0 backup is not a substitute.
7. Exact proposed DDL must first be applied to an isolated restored database copy in the exact intended execution order.
8. The restored-copy exercise must validate foreign keys, unique constraints, CHECK constraints, defaults, generated columns, triggers, indexes, and dependencies.
9. IRR-09 §§10–11 privilege, backup, validation and rollback requirements are mandatory.
10. Trigger privileges, `DEFINER` policy, binary logging configuration, and `log_bin_trust_function_creators` must be verified from actual environment evidence. No value or privilege may be assumed.
11. Existing trigger names and activation order must be inventoried, including collision checks against existing append-only audit triggers.
12. Application database credentials must not retain unnecessary DDL or trigger-management privileges.
13. Replication, recovery and operational consequences must be assessed before trigger DDL.
14. Valid and invalid write tests, inactive-workspace rejection tests, concurrency/deadlock tests, and Tracking/Archive/Filing dependency checks must be completed in an authorized test environment.
15. Any inconclusive privilege, DDL, backup, restore, trigger or dependency validation stops the affected migration and requires review before proceeding.

### Three-stage sequencing

- **A. Stage 2 — design direction approval.** Approves the verification protocol only. It does not authorize operational activity.
- **B. Separately authorized pre-migration readiness verification.** Read-only inspection of actual MySQL configuration, privileges, credentials, trigger inventory and relevant dependencies; isolated restored-copy DDL validation; backup and restore/rollback drill; evidence recording and acceptance. These checks must be completed before any live Filing migration. They must not silently authorize live DDL or schema changes.
- **C. Separately authorized live migration.** Requires accepted pre-migration evidence, a fresh verified backup, exact approved DDL and execution order, explicit scope, safeguards, stop conditions and a rollback plan. It must not be inferred from Stage 2 approval or pre-migration verification.

### Outstanding evidence

The following remain open implementation-readiness requirements until actually evidenced and accepted:

- MySQL version and SQL mode.
- Binary logging state and format.
- `log_bin_trust_function_creators` value.
- Migration-account trigger and referenced-table privileges.
- Trigger `DEFINER` policy.
- Existing trigger names and activation order.
- Replication/recovery impact.
- InnoDB, collation and type compatibility.
- Application credential privilege minimization.
- Fresh verified backup.
- Exact DDL application and validation on a restored copy.
- Valid/invalid write and concurrency testing.
- Tracking/Archive/Filing dependency checks.
- Restore-from-backup rollback drill and schema/data parity confirmation.

### Stage 3 boundary and preserved gates

This Stage 2 approval grants no implementation authorization. No live database inspection, backup, restore, privilege change, DDL, trigger change, migration, test execution or workflow operation is authorized by this decision. Live migration requires a separate explicit authorization after pre-migration evidence is accepted. IRR-09, IRR-10, IRR-12, IRR-16, IRR-24 verification and remediation requirements, IRR-20 verification requirements, E-07-5, IRR-08, and all other independent gates are not merged or resolved by this decision. All existing decisions, outstanding appointments, design requirements and verification items remain preserved.

## 12. Work package 9 — IRR-24: B6 grant-evidence preservation direction

**Priority:** 9  
**Status:** Stage 2-resolved as a grant-evidence preservation direction only on 2026-11-25; `audit_logs` not verified sufficient; verification and remediation requirements open; Stage 3 implementation and grant remediation not authorized  
**Resolution basis:** `docs/IRR-24_GRANT_EVIDENCE_PRESERVATION_REVIEW.md` Revision 1, preserved unchanged by this recording; no new IRR-24 review report was created.  
**Objective:** Record the conditional evidence-preservation direction for B6 grant remediation, including original grant provenance, remediation authority, append-only preservation and reconstructability.

### Stage 2 decision recorded

The user approved IRR-24 as a grant-evidence preservation direction at Stage 2 on 2026-11-25. IRR-24 is **Stage 2-resolved as a grant-evidence preservation direction only**. This does not verify `audit_logs`, authorize operational activity, or establish that grant evidence is currently sufficient. The approved directions are:

1. `audit_logs` is the preferred existing evidence destination, conditionally subject to verification. It is not claimed to be sufficient as-is.
2. The B6 §3.2 and B6 §6 evidence requirements remain mandatory.
3. Original grant identity, grantor, approver where known, grantee, permission, scope, duration, expiry and classification must be preserved before remediation.
4. Remediation decision, reason, responsible actor, timestamp, request/correlation ID and reviewed inventory reference must be preserved.
5. Original grant state must be captured before revocation, disabling or other remediation.
6. Every remediated grant must link to its reviewed read-only inventory entry.
7. Soft revoke/disable is the default.
8. Hard deletion is prohibited unless separately justified and explicitly approved.
9. Append-only enforcement, evidence capacity, actor retention and reconstructability must be verified before any grant remediation.
10. If `audit_logs` cannot satisfy the evidence contract, work must stop and return for a separate decision. No new evidence table, event enum, CHECK constraint or alternate architecture may be silently introduced.

No exact action string, JSON key, SQL statement, audit-write implementation, schema change or migration is invented or approved by this Stage 2 decision. Those details require a controlled evidence contract and separately authorized verification.

### Verification requirements

IRR-24-A through IRR-24-K remain open implementation/readiness verification requirements:

- IRR-24-A — evidence event contract.
- IRR-24-B — required-field validation.
- IRR-24-C — original grant snapshot.
- IRR-24-D — remediation decision evidence.
- IRR-24-E — append-only enforcement.
- IRR-24-F — reconstructability.
- IRR-24-G — soft revoke/disable.
- IRR-24-H — capacity and field behavior.
- IRR-24-I — actor retention.
- IRR-24-J — IRR-12 inventory linkage.
- IRR-24-K — boundary preservation.

Also preserved as open requirements: live trigger and privilege evidence under IRR-20; a reproducible read-only grant inventory; reviewed classification and integrity exceptions; backup/restore readiness; and proof that hard deletion cannot remove reconstructable history.

### Mandatory three-stage distinction

- **A. Stage 2 — design direction.** Approves the evidence-preservation direction only. It does not verify `audit_logs` and does not authorize operational activity.
- **B. Separately authorized verification.** Define and review the exact evidence contract; verify append-only enforcement, capacity, actor retention and reconstructability; verify read-only grant inventory linkage and integrity; verify backup/restore readiness; record evidence and obtain acceptance before grant remediation.
- **C. Separately authorized remediation.** Requires confirmed runtime subject-self denial under IRR-12, reviewed grant inventory and classification, accepted evidence capability, backup/restore readiness and rollback plan, and explicit authorization defining the exact remediation scope. Neither Stage B nor Stage C has occurred or been authorized by this decision.

### Stage 3 boundary and preserved gates

This Stage 2 approval grants no implementation authorization. No grant inspection, audit-row inspection, inventory creation, grant revocation, disabling, deletion, audit-write implementation, schema change, migration, trigger change, backup, restore, test execution or workflow action is authorized by this decision. Any verification or remediation requires separate explicit authorization. IRR-12, IRR-10, IRR-16, IRR-20 verification requirements, IRR-08 authority designation, E-07-5, and IRR-13 through IRR-23 retain their independently recorded statuses and are not merged or further resolved by this decision. IRR-10 exceptional-access authoriser appointments and IRR-08 mapping-authority designation remain outstanding. All previously approved decisions and open verification requirements remain preserved.

## 13. Cross-cutting gates that remain open

The following gates remain open and must not be treated as resolved by this programme unless separately addressed and approved:

- IRR-13 — D1/D2 configuration snapshot fields.
- IRR-14 — D8 closed-file issuance exception model.
- IRR-15 — attachment/version reconciliation.
- IRR-17 — in-place anchor evolution.
- IRR-18 — unmapped historical rows.
- IRR-19 — personal identity migration.
- IRR-21 — reference coexistence.
- IRR-22 — category dual authority.
- IRR-23 — Tracking/Archive regression.

IRR-08 was resolved at Stage 2 only after the IRR-07 Stage 2 decision; its actual mapping-authority designation remains outstanding. IRR-09 was resolved at Stage 2 only after the IRR-08 Stage 2 decision. IRR-10 was resolved at Stage 2 only after the IRR-09 Stage 2 decision; its approval does not appoint any actual exceptional-access authoriser. IRR-11 was resolved at Stage 2 only after the IRR-10 Stage 2 decision; its approval settles the B3 design direction only and does not authorize Stage 3 work. IRR-12/B6 has since been resolved at Stage 2 only; its approval settles the B6 remediation mechanics design direction only and does not authorize Stage 3 work. IRR-16 has since been resolved at Stage 2 only as recorded in §10; its approval settles the departmental outcome projection security design direction only and does not authorize Stage 3 work. IRR-20 has since been approved at Stage 2 only as a verification protocol as recorded in §11; it does not verify MySQL configuration, trigger privileges, migration readiness, backup integrity or rollback capability, and it does not authorize Stage 3 work. IRR-24 has since been approved at Stage 2 only as a grant-evidence preservation direction as recorded in §12; it does not verify `audit_logs`, approve an evidence contract, or authorize verification or remediation, and it does not authorize Stage 3 work. E-07-5 remains open and requires separately authorized reconciliation. The IRR-07, IRR-08, IRR-09, IRR-10, IRR-11, IRR-12, and IRR-16 decision directions, the IRR-20 verification protocol, and the IRR-24 grant-evidence preservation direction do not close any of these remaining gates or authorize Stage 3 work.

## 14. Stop condition

This programme stops at documentation and review boundaries. After each work package, present the produced document to the user and wait for an explicit decision:

1. **Approve** — Stage 2 decision direction approved; resolution becomes a decision direction only.
2. **Approve with amendment** — Stage 2 direction accepted with stated conditions.
3. **Reject** — direction conflicts with an established requirement; gate remains open.
4. **Needs investigation** — further read-only evidence required; gate remains open.

IRR-07, IRR-08, IRR-09, IRR-10, IRR-11, IRR-12, and IRR-16 reached outcome 1: Stage 2 decision direction approved, with each gate resolved at Stage 2 only. For IRR-08, actual mapping-authority designation remains an outstanding prerequisite. For IRR-10, no actual exceptional-access authoriser is appointed by this approval. For IRR-11, the B3 submission lineage and custody design direction is approved only; implementation, schema, migration, and workflow development remain unauthorized. For IRR-12, the B6 remediation mechanics design direction is approved only; runtime code, grant inventory execution, grant changes, evidence implementation, backup/restore execution, and remediation operations remain unauthorized. For IRR-16, the departmental outcome projection security design direction is approved only; exact predicates, safe representations, queries, routes, events, exports, reports, attachments, tests, and all IRR-16-A through IRR-16-K verification remain unauthorized. For IRR-20, the verification protocol is approved only; MySQL configuration, trigger privileges, migration readiness, backup integrity, rollback capability, pre-migration evidence acceptance and live migration remain unmet and unauthorized. For IRR-24, the grant-evidence preservation direction is approved only; `audit_logs` verification, evidence contract acceptance, IRR-24-A through IRR-24-K, grant remediation and all operational prerequisites remain unmet and unauthorized. Work packages 6, 7, 8, and 9 are resolved at Stage 2 only; the cross-cutting gates remain at their recorded open statuses.

No work package grants Stage 3 implementation, migration, schema, database, or frozen-specification authority.
