# Implementation Readiness Decision Record (Review Outcomes Recorded — Not Implementation Authorization)

**Status:** Review outcomes recorded on 2026-11-25. IRR-01-P through IRR-04-P approved as decision directions; IRR-05-P approved with amendment; IRR-06-P approved with amendment after read-only investigation, investigation closed as reviewed; IRR-07 Revision 5 approved at Stage 2 as a decision direction and resolved at Stage 2 only; IRR-08 Revision 3 approved at Stage 2 as a decision direction and resolved at Stage 2 only; IRR-09 Revision 2 approved at Stage 2 as a technical design direction and resolved at Stage 2 only; IRR-10 Revision 3 approved at Stage 2 as a design and governance decision direction and resolved at Stage 2 only; IRR-11 Revision 4 approved at Stage 2 as a design direction and resolved at Stage 2 only; IRR-12 Revision 2 approved at Stage 2 as a design direction and resolved at Stage 2 only; IRR-16 Revision 2 approved at Stage 2 as a design direction and resolved at Stage 2 only; IRR-20 approved at Stage 2 as a verification protocol and resolved at Stage 2 only as a verification protocol. IRR-20 does not mean that MySQL configuration, trigger privileges, migration readiness, backup integrity or rollback capability have been verified; those remain outstanding implementation-readiness requirements. IRR-24 approved at Stage 2 as a grant-evidence preservation direction and resolved at Stage 2 only as such a direction; `audit_logs` is conditionally preferred and not verified sufficient, and all IRR-24 verification and remediation requirements remain open. Actual mapping-authority designation for IRR-08 remains an outstanding prerequisite. The IRR-10 approval does not appoint any actual exceptional-access authoriser; any required formal designation remains a separate governance action. **These outcomes are decisions only and do not authorize implementation or migration.**  
**Type:** Documentation-only and read-only inspection only. **Not implementation authorization. Not migration authorization. No code, model, schema, Alembic migration, database record/schema change, seed execution, workflow, test, or frozen-specification change made.** Read-only SELECT inspection was used for the IRR-06 evidence report and the original IRR-07 resolution document; Revisions 2, 3, 4, and 5 of the IRR-07 resolution relied on those previously recorded results and made no new database access. Revision 5 was a final focused documentation correction. The Stage 2 approval of IRR-07 Revision 5 made no new database access. The Stage 2 approval recording for IRR-08 Revision 3 made no new database inspection. The Stage 2 approval recording for IRR-09 Revision 2 made no new database inspection. The Stage 2 approval recording for IRR-10 Revision 3 made no new database inspection. The Stage 2 approval recording for IRR-11 Revision 4 made no new database inspection. The Stage 2 approval recording for IRR-12 Revision 2 made no new database inspection. The Stage 2 approval recording for IRR-16 Revision 2 made no new database inspection. The Stage 2 approval recording for IRR-20 made no new database inspection, privilege check, backup, restore, DDL, trigger change, or test execution. The Stage 2 approval recording for IRR-24 made no grant inspection, audit-row inspection, grant inventory creation, grant change, audit implementation, schema change, migration, trigger change, backup, restore, test execution, or workflow action.  
**Date:** 2026-11-25  
**Source review:** `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md`  
**Related baselines (read-only):** `docs/FILING_DECISIONS_REGISTER.md`; `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3; `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`; `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`; `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`; `docs/B2_EXCEPTIONAL_ACCESS_SPECIFICATION.md`; `docs/B3_SUBMISSION_RESUBMISSION_LINEAGE_SPECIFICATION.md`; `docs/B6_PERSONAL_FILE_SELF_ACCESS_RETIREMENT_SPECIFICATION.md`; closed Phase 1 Filing foundation.

## 1. Purpose

This record presents proposed resolutions for the six focused findings IRR-01 through IRR-06 from the consolidated implementation-readiness review. It also records the remaining high-severity findings as **open implementation-readiness gates**.

The recommendations below were technical proposals when drafted. The review outcomes recorded in §1.1 identify which have become approved decision directions and which remain held. Approved directions are still not implementation authorization.

This record does not:

- authorize implementation, migration, or database operations;
- change any frozen specification;
- change Phase 1 code or tests;
- resolve or close any gate other than the decision directions expressly recorded in §1.1;
- permit code/schema/model/Alembic work.

## 1.1 Recorded review outcomes (2026-11-25)

| ID | Outcome recorded by user | Scope of outcome |
|---|---|---|
| IRR-01-P | **Approved** | Decision direction only. |
| IRR-02-P | **Approved** | Decision direction only. |
| IRR-03-P | **Approved** | Decision direction only. |
| IRR-04-P | **Approved** | Decision direction only. |
| IRR-05-P | **Approved with amendment** | Decision direction only, subject to the exact-key verification requirement recorded below. |
| IRR-06-P | **Approved with amendment — investigation closed as reviewed** | Mapping direction only; actual status conversion not approved as a completed technical decision; conditions recorded below. |
| IRR-07 | **Approved at Stage 2 — resolved at Stage 2 only** | Approval of `docs/IRR-07_WORKSPACE_CAPABILITIES_RESOLUTION.md` Revision 5 as the decision direction only; Stage 3 implementation remains unauthorized. |
| IRR-08 | **Approved at Stage 2 — resolved at Stage 2 only** | Approval of `docs/IRR-08_LEGACY_DEPARTMENT_MAPPING_EVIDENCE_REPORT.md` Revision 3 as decision direction only; actual mapping-authority designation remains outstanding; no mapping register or workspace mapping/seeding/backfill may rely on an undesignated authority; Stage 3 implementation remains unauthorized. |
| IRR-09 | **Approved at Stage 2 — resolved at Stage 2 only** | Approval of `docs/IRR-09_WORKSPACE_GUARD_AND_TRIGGER_TECHNICAL_DESIGN_REVIEW.md` Revision 2 as a technical design direction only; exact SQL and Stage 3 implementation remain unauthorized. |
| IRR-10 | **Approved at Stage 2 — resolved at Stage 2 only** | Approval of `docs/IRR-10_EXCEPTIONAL_ACCESS_AUTHORISER_AND_WORKFLOW_STORAGE_REVIEW.md` Revision 3 as a design and governance decision direction only; no actual exceptional-access authoriser is appointed; Stage 3 implementation remains unauthorized. |
| IRR-11 | **Approved at Stage 2 — resolved at Stage 2 only** | Approval of `docs/IRR-11_B3_SUBMISSION_LINEAGE_AND_CUSTODY_CONTRACT_REVIEW.md` Revision 4 as a design direction only; Stage 3 implementation remains unauthorized. |
| IRR-12 | **Approved at Stage 2 — resolved at Stage 2 only** | Approval of `docs/IRR-12_B6_REMEDIATION_MECHANICS_REVIEW.md` Revision 2 as a design direction only; Stage 3 implementation remains unauthorized. |
| IRR-16 | **Approved at Stage 2 — resolved at Stage 2 only** | Approval of `docs/IRR-16_DEPARTMENTAL_OUTCOME_PROJECTION_SECURITY_CONTRACT_REVIEW.md` Revision 2 as the departmental outcome projection security design direction only; five §3.2 display-representation questions remain implementation-time details subject to recorded restrictions; IRR-16-A through IRR-16-K remain open implementation/readiness verification requirements; Stage 3 implementation remains unauthorized. |
| IRR-20 | **Approved at Stage 2 — resolved at Stage 2 only as a verification protocol** | Approval of the IRR-20 migration, MySQL DDL, trigger privilege and rollback verification protocol only; MySQL configuration, trigger privileges, migration readiness, backup integrity and rollback capability are not verified; all outstanding evidence remains open; Stage 3 implementation and live migration remain unauthorized. |
| IRR-24 | **Approved at Stage 2 — resolved at Stage 2 only as a grant-evidence preservation direction** | Approval of the conditional grant-evidence preservation direction only; `audit_logs` is preferred but not verified sufficient; IRR-24-A through IRR-24-K and all verification/remediation requirements remain open; Stage 3 implementation and grant remediation remain unauthorized. |

Approval of a decision direction does not authorize implementation, migration, schema changes, database operations, code changes, or changes to frozen specifications.

## 1.2 Remaining-gates resolution programme

A separate documentation-only programme is recorded at `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md`. The agreed order is:

1. IRR-07 — workspace capabilities and departmental permissions.
2. IRR-08 — legacy department-to-workspace mapping.
3. IRR-09 — workspace database guards and triggers.
4. IRR-10 — exceptional-access authoriser governance.
5. IRR-11 — B3 submission lineage and custody contract.
6. IRR-12 — B6 remediation mechanics.

The departmental outcome projection security contract (IRR-16) was reviewed separately after the six work packages, the IRR-20 verification protocol was approved separately after IRR-16, and the IRR-24 grant-evidence preservation direction was approved separately after IRR-20. All three Stage 2 decisions are recorded below.

### Approval-stage terminology

| Stage | Meaning |
|---|---|
| **Stage 1 — Proposal reviewed** | The user has inspected the documentation. Review alone does not approve the proposal. |
| **Stage 2 — Decision direction approved** | The user explicitly approves the proposal, possibly with amendments. This settles policy/design direction only. |
| **Stage 3 — Implementation separately authorized** | A separate explicit authorization identifies implementation scope, phase, safeguards, and permitted changes. Only then may authorized implementation work begin. |

Stage 2 approval never grants Stage 3 implementation authorization.

Work package 1 produced `docs/IRR-07_WORKSPACE_CAPABILITIES_RESOLUTION.md` Revision 5 after focused review corrections. Revision 3 added five focused amendments without reopening the settled capability catalogue; Revision 4 tightened the remaining governance and security details; Revision 5 made the final corrections on mandatory file-scope expiry, administrative authority separation, and historical status labelling. The Revision 5 document and its history are preserved.

The user approved IRR-07 Revision 5 as the Stage 2 decision direction on 2026-11-25. IRR-07 is resolved at Stage 2 only. The approval covers the proposed capability catalogue, workspace-scoped capability profiles, departmental authority governance, ordinary-versus-exceptional authorization separation, `dept.file.file_into` file-scope allowance controls, System Administrator restrictions, and the administrative authority distinctions documented in Revision 5. The mandatory expiry requirement is preserved for every file-scope allowance; a review date must never substitute for expiry. B1, B2, B3, B6, and all previously approved D1–D14 decisions remain preserved.

This Stage 2 approval does not resolve E-07-5, which remains open and requires separately authorized reconciliation. IRR-08 has since been approved at Stage 2 as recorded below. IRR-09 has since been approved at Stage 2 as recorded below. IRR-10 has since been approved at Stage 2 as recorded below. IRR-12/B6 has since been approved at Stage 2 as recorded below. IRR-16 has since been approved at Stage 2 as recorded below; IRR-20 and IRR-24 have since been approved at Stage 2 only as recorded below, with IRR-24 verification and remediation remaining open. Stage 3 implementation authorization must be requested and granted separately with an explicit scope and safeguards. No implementation, code change, schema change, migration, seed execution, database write, test, workflow change, or frozen-specification change is authorized by this approval.

The user approved `docs/IRR-08_LEGACY_DEPARTMENT_MAPPING_EVIDENCE_REPORT.md` Revision 3 at Stage 2 as decision direction only on 2026-11-25. IRR-08 is resolved at Stage 2 only. The approval covers the evidence hierarchy, mapping register framework, positive Central Records placement evidence, row-specific departmental evidence requirements, field-population rules, unresolved-row dispositions, reconciliation requirements, prohibition on inventing workspaces, and the governance rule requiring formal designation of mapping authority, separation of proposer/reviewer/approver, no self-approval or self-designation, and auditable mapping decisions.

The Stage 2 approval does **not** appoint or designate the actual mapping authority. That remains a separate outstanding governance action. No mapping register may be treated as approved, and no workspace mapping, seeding, or backfill may rely on an undesignated authority. D1–D14, B1/B2/B3/B6, Tracking compatibility, Archive compatibility, and the closed Phase 1 boundary remain preserved. IRR-06 status conversion remains subject to its separate approved direction and implementation prerequisites. Stage 3 implementation remains unauthorized and requires separate explicit approval with scope and safeguards.

The user approved `docs/IRR-09_WORKSPACE_GUARD_AND_TRIGGER_TECHNICAL_DESIGN_REVIEW.md` Revision 2 at Stage 2 as a technical design direction only on 2026-11-25. IRR-09 is resolved at Stage 2 only. The approval accepts the layered enforcement model: service-layer authorization and validation, database structural constraints, and B1 triggers as defense in depth. The guard inventory and trigger-versus-service responsibility boundaries are accepted as design directions, not approved SQL. The workspace-first exclusive row-locking protocol in §7.1 is a mandatory design requirement; all file-operation paths must follow it, and any path capable of bypassing it is an implementation blocker. Inactive-workspace rules, controlled-correction requirements, privilege verification, backup-copy validation, and rollback requirements remain mandatory. IRR-09-A through IRR-09-I remain implementation-time verification requirements where applicable.

The IRR-09 Stage 2 approval does not authorize exact SQL, trigger creation, DDL, migration, database writes, seeding, backfill, or any other Stage 3 work. Stage 3 implementation requires a separate explicit authorization with scope and safeguards. IRR-08's actual mapping-authority designation remains outstanding, and no workspace mapping, seeding, or backfill may rely on an undesignated authority. D1–D14, B1/B2/B3/B6, Tracking compatibility, Archive compatibility, and the closed Phase 1 boundary remain preserved. All previously approved decisions and all other outstanding gates remain preserved.

The user approved `docs/IRR-10_EXCEPTIONAL_ACCESS_AUTHORISER_AND_WORKFLOW_STORAGE_REVIEW.md` Revision 3 at Stage 2 as a design and governance decision direction only on 2026-11-25. IRR-10 is resolved at Stage 2 only. The approved requirements are:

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

This Stage 2 approval does not appoint or designate any actual exceptional-access authoriser or alternate. That remains a separate governance action. No exceptional-access tables, models, services, permissions, routes, migrations, seeds, workflows, or database operations are authorized. Exact storage, workflow, DDL, per-request enforcement, audit integration, and IRR-10-A through IRR-10-L implementation/readiness verification remain future work requiring separate Stage 3 authorization. D1–D14, B1/B2/B3/B6, Tracking compatibility, Archive compatibility, the closed Phase 1 boundary, IRR-08 mapping-authority separation, IRR-09 workspace guard requirements, and all other outstanding gates remain preserved.

**External governance dependency clarification.** The person preparing and maintaining the RMS documentation is not authorized to appoint the IRR-08 mapping authority or the IRR-10 primary and alternate exceptional-access authorisers. The project currently has no access to the organization's actual governance body for obtaining or confirming these appointments. No appointment may be inferred, assumed, or fabricated, and no names, identities, authority classes, scopes, effective dates, expiry dates, approval references, conflict checks, or designation evidence may be invented. Preparing templates, proposed procedures, or appointment records does not constitute an appointment. Accordingly, the IRR-08 mapping-authority designation remains outstanding and externally dependent, and the IRR-10 primary and alternate exceptional-access authoriser appointments remain outstanding and externally dependent. IRR-08 workspace mapping, mapping-register approval, seeding, backfill, and `workspace_id` population remain prohibited until the required genuine designation and approval evidence exist. IRR-10 authoriser-dependent workflow implementation and testing cannot be treated as complete without genuine appointments. These dependencies must be satisfied through actual organizational governance approval, with recorded evidence. This clarification does not change either gate to appointed, approved, completed, or resolved, does not alter their Stage 2 decision-direction approvals or any other gate status, does not imply that the governance design is rejected, and does not authorize Stage 3 implementation.

The user approved `docs/IRR-11_B3_SUBMISSION_LINEAGE_AND_CUSTODY_CONTRACT_REVIEW.md` Revision 4 at Stage 2 as a design direction only on 2026-11-25. IRR-11 is resolved at Stage 2 only. The approved design directions are: canonical `prior_submission_id` lineage with derived or corroborating lineage artifacts; append-only submission and custody-event records; custody continuity and the §8 evidence matrix, including the dispatched versus never-dispatched `not_received` distinction; safe `submission_ref` generation with collision, transaction-failure, idempotency, and post-commit exposure rules; transactional one-active-child enforcement; explicit acknowledgement resets; separation of submission business events from security/audit evidence; and fail-closed handling of contradictory records. B3 and approved D3/D6/D14 remain authoritative. Tracking, Archive, B1 workspace isolation, B2 exceptional-access controls, IRR-09 workspace guard requirements, IRR-10 Stage 2-only status, the closed Phase 1 boundary, and all other outstanding gates remain preserved.

This Stage 2 approval does not authorize implementation, schema changes, table or trigger creation, DDL, migrations, seeds, database operations, workflow development, tests, or frozen-specification changes. Exact lineage columns, event enum values, custody-event storage, `submission_ref` format, idempotency scope and retention details, active-child guard mechanism, acknowledgement-reset payload, departmental outcome allowlist, and IRR-11-A through IRR-11-N verification items remain implementation-time work requiring separate Stage 3 authorization. The IRR-11 report and its revision history are preserved unchanged by this recording.

The user approved `docs/IRR-12_B6_REMEDIATION_MECHANICS_REVIEW.md` Revision 2 at Stage 2 as a design direction only on 2026-11-25. IRR-12 is resolved at Stage 2 only. The approved design directions are: D10 and B6-G1 remain controlling; exact legacy `subject_user_id` linkage is permitted only for the narrow deny-only runtime retirement gate and the read-only grant inventory; subject-self denial takes precedence over direct grants, role grants, `records.view_all`, privileged role names, and clearance for the subject's own personal file; authorized Records Officer access to other people's personal files remains governed by B1/B2; no blanket role revocation is permitted; role grants are assessed at individual member/file level; one shared deny-first authorization boundary applies to all current and future personal-file access paths; dashboard counts reflect only records authorized under applicable approved access rules; `audit_logs` is the preferred evidence destination subject to implementation-time verification of capacity, required fields, append-only protection, and reconstructability; insufficient audit-evidence capability requires stopping and returning for a separate decision, with no new evidence table, event enum, CHECK change, or migration presumed; admin guardrails prevent known subject-self access routes without inventing an employee registry or claiming unavailable identity knowledge; the future grant inventory is reproducible, read-only, evidence-backed, and non-mutating; and targeted grant remediation follows runtime denial, reviewed classification, explicit authorization, verified backup/restore readiness, and rollback planning. The required regression coverage and evidence-preservation requirements in Revision 2 are accepted as implementation-time requirements.

The approval explicitly preserves the admin identity limitation: because no authoritative employee registry exists, the application cannot reliably identify every newly created RMS account as belonging to an employee. Exact legacy subject links may identify known candidate accounts only; external employee references must not be automatically matched to RMS accounts; automated guardrails must not claim to detect employee identities unsupported by approved evidence; and any future authoritative employee identity source or additional identity-matching mechanism requires a separate decision. The prohibition on employee RMS accounts remains a governing policy and is not weakened by this technical limitation.

This Stage 2 approval does not authorize code changes, implementation, model/route/permission/seed changes, test changes or test execution, database inspection or grant inventory execution, grant revocation/disablement/modification, schema changes, DDL, Alembic migrations, backup/restore execution, remediation operations, or changes to Tracking, Archive, Phase 1, or frozen specifications. Exact runtime enforcement code, inventory execution, evidence-event details, grant disposition decisions, rollback mechanics, and IRR-12-A through IRR-12-L implementation/readiness verification remain future work requiring separate Stage 3 authorization. IRR-24 has since been approved at Stage 2 only as a separate grant-evidence preservation direction; its verification and remediation requirements remain open. All other outstanding gates remain preserved. The IRR-12 report and its revision history are preserved unchanged by this recording.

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

The five §3.2 display-representation questions remain implementation-time representation details and are not decided by this Stage 2 approval. They remain subject to these mandatory restrictions: Central Records internal identifiers remain hidden; CR result references remain hidden by default and any separately approved display must be non-navigational and must not become an API lookup key; internal CR staff identities, account IDs, profiles, and unrelated staff information remain hidden; status, decision, withdrawal, and timeline text must use approved vocabulary and exclude internal CR workflow details; custody-resolution evidence references remain non-navigational and must not provide access to internal evidence; lineage display must independently satisfy the approved visibility predicate and must not imply access to inaccessible submissions; and no delegated/shared departmental visibility is permitted without a separate governance decision. No exact display label, identifier format, staff-display policy, or delegation mechanism is invented or approved.

IRR-16-A through IRR-16-K remain open implementation/readiness verification requirements. Stage 2 approval does not mean their implementation has been verified. Exact query predicates, field values, safe representations, export definitions, report fields, event payloads, attachment handling, count behaviour, error behaviour, route behaviour, and test execution require separate Stage 3 authorization.

This Stage 2 approval grants no implementation authorization. No route, query, field, event, export, report, permission, test, schema, migration, database, or workflow change is authorized. Stage 3 requires a separate explicit decision with defined scope and safeguards. IRR-11 Revision 4 remains Stage 2-resolved and is not reopened. IRR-12 remains Stage 2-resolved only. IRR-24 has since been approved at Stage 2 only as a separate grant-evidence preservation direction, with its verification and remediation requirements still open. IRR-10 remains Stage 2-resolved only, with actual exceptional-access authoriser appointments outstanding. IRR-08 authority designation remains outstanding. IRR-20 verification requirements, E-07-5, and all other outstanding gates remain preserved. This approval does not close, merge, or resolve any other gate. B1 workspace isolation, B3 §10 restrictions, D3/D6/D9/D12/D14, IRR-07 `dept.submission.view_own`, and Tracking, Archive, and Phase 1 boundaries remain preserved. The IRR-16 report and its revision history are preserved unchanged by this recording.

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

The approval distinguishes three stages:

- **A. Stage 2 — design direction approval.** Approves the verification protocol only. It does not authorize operational activity.
- **B. Separately authorized pre-migration readiness verification.** Read-only inspection of actual MySQL configuration, privileges, credentials, trigger inventory and relevant dependencies; isolated restored-copy DDL validation; backup and restore/rollback drill; evidence recording and acceptance. These checks must be completed before any live Filing migration. They must not silently authorize live DDL or schema changes.
- **C. Separately authorized live migration.** Requires accepted pre-migration evidence, a fresh verified backup, exact approved DDL and execution order, explicit scope, safeguards, stop conditions and a rollback plan. It must not be inferred from Stage 2 approval or pre-migration verification.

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

This Stage 2 approval grants no implementation authorization. No live database inspection, backup, restore, privilege change, DDL, trigger change, migration, test execution or workflow operation is authorized by this decision. Live migration requires a separate explicit authorization after pre-migration evidence is accepted. IRR-09, IRR-10, IRR-12, IRR-16, IRR-24 verification and remediation requirements, IRR-20 verification requirements, E-07-5, IRR-08, and all other independent gates are not merged or resolved by this decision. All existing decisions, outstanding appointments, design requirements and verification items remain preserved.

The user approved IRR-24 as a grant-evidence preservation direction at Stage 2 on 2026-11-25. IRR-24 is **Stage 2-resolved as a grant-evidence preservation direction only**. This does not verify `audit_logs`, authorize operational activity, or establish that grant evidence is currently sufficient. No new IRR-24 review report was created, and `docs/IRR-24_GRANT_EVIDENCE_PRESERVATION_REVIEW.md` is preserved unchanged by this recording. The approved directions are:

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

The approval distinguishes three stages:

- **A. Stage 2 — design direction.** Approves the evidence-preservation direction only. It does not verify `audit_logs` and does not authorize operational activity.
- **B. Separately authorized verification.** Define and review the exact evidence contract; verify append-only enforcement, capacity, actor retention and reconstructability; verify read-only grant inventory linkage and integrity; verify backup/restore readiness; record evidence and obtain acceptance before grant remediation.
- **C. Separately authorized remediation.** Requires confirmed runtime subject-self denial under IRR-12, reviewed grant inventory and classification, accepted evidence capability, backup/restore readiness and rollback plan, and explicit authorization defining the exact remediation scope. Neither Stage B nor Stage C has occurred or been authorized by this decision.

This Stage 2 approval grants no implementation authorization. No grant inspection, audit-row inspection, inventory creation, grant revocation, disabling, deletion, audit-write implementation, schema change, migration, trigger change, backup, restore, test execution or workflow action is authorized by this decision. Any verification or remediation requires separate explicit authorization. IRR-12, IRR-10, IRR-16, IRR-20 verification requirements, IRR-08 authority designation, E-07-5, and IRR-13 through IRR-23 retain their independently recorded statuses and are not merged or further resolved by this decision. IRR-10 exceptional-access authoriser appointments and IRR-08 mapping-authority designation remain outstanding. All previously approved decisions and open verification requirements remain preserved.

This programme does not authorize implementation, schema changes, migrations, database operations, or changes to frozen specifications.

## 2. Proposed decisions — IRR-01 to IRR-06

> **Legend:** The original proposal text is retained for traceability. Current status is recorded in §1.1, in each item header, and in §3. Approved items are decision directions only; no item authorizes implementation.

### IRR-01 — Precedence rule for stale frozen-document status

**Proposal ID:** IRR-01-P  
**Status:** **APPROVED — decision direction only, recorded 2026-11-25**  
**Approval note:** Approved as a decision direction. Not implementation or migration authorization.

**Proposal:** Approve a precedence rule that the approved `FILING_DECISIONS_REGISTER.md` and the frozen B1, B2, B3, and B6 specifications control over older frozen-document statements that still describe D1–D14 or D14 as pending/unresolved.

**Evidence:**

- `FILING_TECHNICAL_DESIGN_PACKAGE.md` §11 lists D1–D14 as unresolved.
- `FILING_TECHNICAL_DESIGN_PACKAGE.md` §6.2 describes `withdrawn_before_receipt` as pending D14 approval.
- `IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md` §11 says D1–D14 are pending.
- B1/B2/B3 titles still say “Draft” despite approved freeze notes.

**Proposed rule if approved:**

1. Older frozen documents remain historical/read-only baselines and are not edited.
2. For implementation-readiness purposes, approved decisions and frozen B-specs take precedence over stale status wording.
3. Future implementation documents must cite the precedence rule when referring to approved decisions.

**Rationale:** Prevents an implementation phase from re-opening already approved decisions or treating approved security/workflow rules as optional.

**Not authorized by this proposal:** No change to frozen documents, code, schema, or implementation scope.

---

### IRR-02 — CR `owning_department_id` semantics

**Proposal ID:** IRR-02-P  
**Status:** **APPROVED — decision direction only, recorded 2026-11-25**  
**Approval note:** Approved as a decision direction. Not implementation or migration authorization.

**Proposal:** Adopt B1 INV-B1-2 and D12 as controlling for implementation: files in the Central Records workspace must have `owning_department_id IS NULL`. Origin/departmental provenance must be represented by nullable descriptive `originating_department_id`, never by CR ownership metadata.

**Evidence:**

- B1 INV-B1-2: CR workspace files require `owning_department_id IS NULL`.
- D12: CR `owning_department_id` may be NULL; originating department is descriptive/reporting metadata only.
- Frozen design line 310 allows CR `owning_department_id` to be NULL **or** an approved originating department metadata value.

**Proposed rule if approved:**

1. `workspace_id` determines filing workspace and access boundary.
2. For `central_records` workspace files: `owning_department_id IS NULL`.
3. For departmental workspace files: `owning_department_id` is aligned with the workspace department under B1 rules.
4. `originating_department_id` is nullable metadata only and never grants access.
5. The frozen design sentence allowing non-null CR `owning_department_id` is treated as superseded by B1/D12, without editing the frozen design.

**Rationale:** Removes ambiguity between ownership, provenance, and access authority; preserves strict workspace isolation.

**Not authorized by this proposal:** No schema change or migration decision is approved. Exact DDL remains a future proposal.

---

### IRR-03 — Exceptional-access model direction

**Proposal ID:** IRR-03-P  
**Status:** **APPROVED — decision direction only, recorded 2026-11-25**  
**Approval note:** Approved as a decision direction. Not implementation or migration authorization.

**Proposal:** Adopt the B2 D4/D5 model as controlling over the frozen single-table `exceptional_access_grants` design. In any future authorized implementation, do not repurpose ordinary `file_access_grants`, and do not create two competing tables with the same name.

**Evidence:**

- Frozen design defines one `exceptional_access_grants` table with `action_code` ENUM including `support_diagnostic_read`, but lacks request workflow, resource/action child models, extension lineage, alternate authoriser fields, 4-hour max duration guard, and per-request event table.
- B2 requires separate request, grant, resource, action, and event entities with independent authorisation, exact resource scope, separate download approval, extension lineage, and per-request enforcement.

**Proposed direction if approved:**

1. Use B2 as the controlling exceptional-access specification.
2. In future authorized schema work, define the B2 model as:
   - `exceptional_access_requests`
   - `exceptional_access_grants` as the enforceable grant row, expanded to include request linkage, starts/ends, extension lineage, revocation, and approval integrity fields
   - `exceptional_access_grant_resources`
   - `exceptional_access_grant_actions`
   - `exceptional_access_events`
3. Exclude `support_diagnostic_read` from permitted action codes unless separately approved; technical/support access must follow the same D4/D5 workflow and must never become routine operations access.
4. Preserve the B2/Q-B2-2 boundary: ordinary `file_access_grants` are not converted, migrated, or repurposed into exceptional-access grants.
5. Exact table/column names, DDL, and migration mechanics remain proposals requiring migration-readiness review.

**Rationale:** Aligns the target schema with approved D4/D5/B2 requirements and avoids building an incompatible or duplicate access mechanism.

**Not authorized by this proposal:** No table creation, schema change, grant change, or migration is approved.

---

### IRR-04 — Canonical `file_reference` length

**Proposal ID:** IRR-04-P  
**Status:** **APPROVED — decision direction only, recorded 2026-11-25**  
**Approval note:** Approved as a decision direction. Not implementation or migration authorization.

**Proposal:** Retain `VARCHAR(80)` as the canonical length for `record_files.file_reference`, aligned with the frozen v2.5.3 design and the current `record_files.file_number VARCHAR(80)`.

**Evidence:**

- Frozen design: `record_files.file_reference VARCHAR(80)`.
- Architecture plan §5.1: `file_reference VARCHAR(120)`.
- Current model: `record_files.file_number VARCHAR(80)`.

**Proposed rule if approved:**

1. Use `VARCHAR(80)` for Filing `file_reference` unless a later, separately approved change demonstrates a need to widen it.
2. Preserve existing `file_number` values exactly; no renumbering.
3. Any canonical-reference backfill must be lossless and uniqueness-checked.

**Rationale:** Minimizes schema drift and preserves compatibility with existing reference values.

**Not authorized by this proposal:** No column addition, backfill, or DDL is approved.

---

### IRR-05 — BIGINT alignment for Filing FKs to current anchors

**Proposal ID:** IRR-05-P  
**Status:** **APPROVED WITH AMENDMENT — decision direction only, recorded 2026-11-25**  
**Approval note:** Approved as a decision direction, subject to the exact-key verification requirement below. Not implementation or migration authorization.

**Proposal:** Correlate the frozen design’s `INT` reference types to current anchor types: any new Filing column or composite FK that references `record_files.id`, `record_documents.id`, or other current `BIGINT` anchors must be `BIGINT`.

**Evidence:**

- Frozen design uses `INT` for `record_files.id`, `record_documents.id`, `file_volumes.id`, submission result refs, and submission item source refs.
- Current `app/models/records.py` uses `BigInteger` for `RecordFile.id`, `RecordDocument.id`, `FileAccessGrant.record_file_id`, and archive FKs.
- Frozen design §1.4 states types match referenced PK/UK columns, which would fail if copied literally against current anchors.

**Proposed rule if approved:**

1. New Filing tables keep their own `BIGINT` PKs where the design already specifies `BIGINT` (for example submissions, submission items, submission events).
2. All FK columns referencing current `record_files.id` or `record_documents.id` become `BIGINT`, including:
   - `file_volumes.record_file_id`
   - `record_documents.record_file_id`
   - `folio_assignment_events.record_file_id` / `record_document_id`
   - `record_document_attachments.record_file_id` / `record_document_id`
   - `file_location_movements.record_file_id`
   - `file_issuances.record_file_id`
   - `file_submissions.result_central_record_file_id`
   - `file_submissions.result_central_record_document_id`
   - `file_submission_items.source_record_file_id`
   - `file_submission_items.source_record_document_id`
3. Composite FK order and supporting UNIQUE keys must match exactly in any future DDL.
4. `workspace_id`, `user_id`, `department_id`, and classification IDs remain `INT` where current schemas use `INT`.
5. Exact DDL remains subject to backup-copy validation.

**Recorded amendment:** Before any implementation, verify the exact definition of every referenced primary and unique key, including:

1. Integer width.
2. Signedness/unsignedness.
3. Composite key column order.
4. Storage-engine compatibility.
5. Existing FK dependencies.

Every new FK must be compatible with the exact referenced key definition, not merely use the same broad integer type. This verification must be performed before DDL design is accepted for implementation.

**Rationale:** Prevents FK creation failures and unsafe type casts; preserves C1/C2/C5 anchor compatibility.

**Not authorized by this approval:** No schema change or migration is approved.

---

### IRR-06 — `record_files` status/lifecycle mapping

**Proposal ID:** IRR-06-P  
**Status:** **APPROVED WITH AMENDMENT — mapping direction only, recorded 2026-11-25; investigation closed as reviewed**

**Proposal:** Define an explicit conservative mapping from current `record_files.status` values to Filing lifecycle values, with unresolved values blocking cutover rather than being silently reclassified.

**Evidence:**

- Current CHECK: `active`, `closed`, `archived`, `pending_disposal`, `disposed`.
- Frozen design CHECK: `open`, `closed`, `transferred`, `archived`, `disposed`.
- Current schema includes `opening_date DATE` and retention fields; design uses `opened_at DATETIME(6)` and lifecycle timestamps.

**Proposed mapping if approved:**

| Current value | Proposed Filing treatment |
|---|---|
| `active` | Map to Filing `open`. |
| `closed` | Map to Filing `closed`. |
| `archived` | Map to Filing `archived`. |
| `disposed` | Map to Filing `disposed`. |
| `pending_disposal` | **Do not silently map.** Preserve as legacy status; affected rows remain unresolved until a separately approved mapping/disposition rule exists. |
| `transferred` | No current equivalent; do not backfill current rows into `transferred`. Available only under future approved workflow/design. |

Additional proposed rules:

1. Preserve existing `opening_date`, `closed_at`, and retention fields; no destructive overwrite.
2. Derive Filing `opened_at` or equivalent only through a lossless, reviewed mapping rule.
3. Rows with unresolved status mapping block global Filing cutover for affected scope.
4. No lifecycle state is fabricated to satisfy a CHECK constraint.

**Recorded review outcome:** The IRR-06 investigation is closed as reviewed. The conservative mapping direction is approved subject to the amendment below. This does **not** approve the actual status conversion as a completed technical decision and does not authorize any data, constraint, model, migration, or schema change.

**Recorded amendment — approved mapping direction with conditions:**

| Existing status | Approved decision direction |
|---|---|
| `active` | Retain as a candidate for `open`; equivalence still requires design confirmation. |
| `closed` | Candidate for `closed`. |
| `archived` | Candidate for `archived`. |
| `disposed` | Candidate for `disposed`. |
| `pending_disposal` | Preserve separately; no automatic mapping and no silent conversion to `disposed`, `archived`, or `closed`. |
| `transferred` | Reserved for the future approved workflow; no historical backfill. |

Additional approved condition: the future design must decide whether `pending_disposal` remains a supported legacy state or is represented through a separate disposal-governance status. That decision must preserve the existing meaning and must not bypass disposal approval.

The evidence report at `docs/IRR-06_STATUS_MAPPING_EVIDENCE_REPORT.md` confirmed zero live Filing records; therefore the proposed lifecycle mapping is not proven against historical data and must not be treated as validated row-level migration.

**Rationale:** Prevents historical records from being silently reclassified and protects archive/records compatibility.

**Not authorized by this approval:** No status update, data migration, DDL, schema change, or implementation is approved.

## 3. Approval status of the six proposals

| ID | Topic | Status |
|---|---|---|
| IRR-01-P | Precedence rule | **APPROVED — decision direction only** |
| IRR-02-P | CR `owning_department_id` | **APPROVED — decision direction only** |
| IRR-03-P | Exceptional-access model | **APPROVED — decision direction only** |
| IRR-04-P | `file_reference` length | **APPROVED — decision direction only** |
| IRR-05-P | BIGINT FK alignment | **APPROVED WITH AMENDMENT — decision direction only** |
| IRR-06-P | Status/lifecycle mapping | **APPROVED WITH AMENDMENT — mapping direction only; investigation closed** |

Approved decision directions do not authorize implementation, migration, schema changes, database operations, or code changes. IRR-06's mapping direction is approved subject to the recorded conditions; the conversion mechanics remain unapproved.

## 4. Remaining high-severity implementation-readiness gates

These findings remain open gates before implementation authorization, except IRR-07, IRR-08, IRR-09, IRR-10, IRR-11, IRR-12, and IRR-16, which are now resolved at Stage 2 as decision directions only, IRR-20, which is Stage 2-resolved as a verification protocol only with all environment evidence still open, and IRR-24, which is Stage 2-resolved as a grant-evidence preservation direction only with all verification and remediation requirements still open. IRR-01-P through IRR-06-P, IRR-07, IRR-08, IRR-09, IRR-10, IRR-11, IRR-12, and IRR-16 have been resolved only as decision directions; IRR-20 has been resolved only as a verification protocol; IRR-24 has been resolved only as a grant-evidence preservation direction; none closes the remaining implementation gates or authorizes implementation.

No approval in this record weakens Departmental/Central Records isolation, B2 exceptional-access controls, B3 submission lineage and custody requirements, or B6 personal-file self-access retirement and grant-evidence preservation.

| ID | Open gate | Current status | Required before implementation authorization |
|---|---|---|---|
| IRR-07 | Workspace capability catalogue and Phase 1 boundary | **Resolved at Stage 2 — Revision 5 approved as decision direction only; Stage 3 not authorized** | Stage 3 implementation authorization must identify explicit scope and safeguards; E-07-5 reconciliation remains separately authorized; remainders of this gate (role/workspace mapping, grant/revoke implementation, admin/UI implementation, seed strategy execution, and role-permission verification) require their own authorized phase. Closed Phase 1 baseline remains unchanged until Stage 3 is separately authorized. |
| IRR-08 | Legacy `department_id` mapping/backfill | **Resolved at Stage 2 — Revision 3 approved as decision direction only; actual mapping-authority designation outstanding; Stage 3 not authorized** | Formal designation of the actual mapping authority; no approved mapping register or workspace mapping, seeding, or backfill may rely on an undesignated authority. Stage 3 implementation authorization must identify explicit scope and safeguards; IRR-06 status conversion prerequisites remain separate. |
| IRR-09 | B1 trigger/guard technical design | **Approved at Stage 2 — Revision 2 approved as a technical design direction only; resolved at Stage 2 only; Stage 3 not authorized** | Exact SQL, trigger creation, DDL, and migration remain implementation-time work requiring separate Stage 3 authorization. Verify IRR-09-A through IRR-09-I where applicable; apply the mandatory §7.1 workspace-first exclusive row-locking protocol to all file-operation paths; treat any bypass path as an implementation blocker; preserve inactive-workspace, controlled-correction, privilege, backup-copy, and rollback requirements. |
| IRR-10 | B2 authoriser/workflow storage | **Resolved at Stage 2 — Revision 3 approved as a design and governance decision direction only; no actual authoriser appointed; Stage 3 not authorized** | Exact storage, workflow, DDL, per-request enforcement, audit integration, and IRR-10-A through IRR-10-L implementation/readiness verification remain future work requiring separate Stage 3 authorization. Any required formal authoriser designation remains a separate governance action. Ordinary `file_access_grants` are not repurposed, and all B2/D4/D5/IRR-03, workspace-isolation, employee-access prohibition, and audit requirements remain preserved. |
| IRR-11 | B3 event/storage and reset contract | **Resolved at Stage 2 — Revision 4 approved as a design direction only; Stage 3 not authorized** | Exact lineage columns, event set, custody-event storage, `submission_ref` format and idempotency details, active-child guard mechanism, acknowledgement-reset payload, outcome visibility allowlist, and IRR-11-A through IRR-11-N implementation/readiness verification remain future work requiring separate Stage 3 authorization. B3/D3/D6/D14, Tracking, Archive, B1, B2, IRR-09, IRR-10 Stage 2-only status, and closed Phase 1 boundaries remain preserved. |
| IRR-12 | B6 remediation mechanics | **Resolved at Stage 2 — Revision 2 approved as a design direction only; Stage 3 not authorized** | Runtime denial first through one shared deny-first boundary; exact legacy subject linkage only for the deny gate and read-only inventory; no employee registry, no automatic external identity matching, and no blanket role revocation; `audit_logs` evidence capability must be verified before implementation, with stop-and-return if insufficient; future inventory must be reproducible, read-only, evidence-backed, and non-mutating; targeted remediation requires explicit Stage 3 authorization, reviewed classification, backup/restore readiness, and rollback planning; preserve IRR-24 and all other outstanding gates. |
| IRR-16 | B3 departmental outcome projection security contract | **Resolved at Stage 2 — Revision 2 approved as a design direction only; Stage 3 not authorized** | IRR-16-A through IRR-16-K remain open implementation/readiness verification requirements; exact predicates, safe representations, query/route/report/export behaviour, event payloads, attachment handling, and tests require separate Stage 3 authorization; five §3.2 display-representation questions remain implementation-time details subject to recorded restrictions; no delegated/shared visibility without a separate governance decision. |
| IRR-17 | In-place anchor evolution | **Open** | Verify additive staged migration for `record_files`/`record_documents` against all dependent FKs; no PK/ID remap. |
| IRR-18 | Unmapped historical rows | **Open** | Reconciliation report; no invented workspace; no default to CR/user department; scoped exception only if separately approved. |
| IRR-19 | Personal identity migration | **Open** | Add descriptive subject fields, retain legacy subject metadata as non-authoritative, never treat external refs as auth, no destructive rename/drop. |
| IRR-23 | Tracking/Archive regression | **Open** | No Tracking schema/workflow/reference change; preserve `document_filing_links` and archive FK chains; run regression suite each implementation slice. |
| IRR-24 | B6 grant evidence preservation | **Stage 2-resolved as a grant-evidence preservation direction only; `audit_logs` not verified sufficient; verification and remediation requirements open; Stage 3 not authorized** | Separately authorized verification of the evidence contract, append-only enforcement, evidence capacity, actor retention, reconstructability, read-only inventory linkage and integrity, and backup/restore readiness before any grant remediation; IRR-24-A through IRR-24-K remain open; hard deletion remains prohibited unless separately justified and explicitly approved. |
| IRR-20 | MySQL DDL auto-commit and trigger privileges | **Stage 2-resolved as a verification protocol only; MySQL configuration, privileges, migration readiness, backup integrity and rollback capability not verified; Stage 3 not authorized** | Separately authorized pre-migration readiness verification required before any live Filing migration: read-only privilege/configuration/inventory checks, isolated restored-copy DDL validation, fresh verified backup, backup/restore rollback drill, valid/invalid write and concurrency testing, dependency checks, and evidence acceptance. Live migration requires separate explicit authorization after evidence is accepted. |

## 5. Other deferred gates

These are lower-severity but still unresolved before their relevant implementation slice:

| ID | Deferred gate |
|---|---|
| IRR-13 | D1/D2 configuration snapshot fields and controlled-change command. |
| IRR-14 | D8 closed-file issuance exception model and archived retrieval workflow. |
| IRR-15 | C2 attachment/version reconciliation with existing `document_versions`/`stored_files`. |
| IRR-21 | Reference coexistence between `reference_formats`/`number_sequences` and Filing prefix registry. |
| IRR-22 | Category dual authority between `record_categories` and Filing `file_types`/`file_categories`. |

## 6. Readiness gate confirmation

Even with IRR-01-P through IRR-06-P, IRR-07, IRR-08, IRR-09, IRR-10, IRR-11, IRR-12, and IRR-16 approved as decision directions, IRR-20 approved as a verification protocol only, and IRR-24 approved as a grant-evidence preservation direction only, implementation remains blocked until:

1. IRR-06 mapping conditions are satisfied in a future approved design, including design confirmation of `active`/`open` equivalence and a decision on `pending_disposal` representation that preserves its meaning and does not bypass disposal approval.
2. The actual IRR-08 mapping authority is formally designated and documented; no mapping register is treated as approved, and no workspace mapping, seeding, or backfill relies on an undesignated authority.
3. All remaining high-severity gates in §4 are resolved and approved where required.
4. A specific implementation phase is explicitly authorized under Stage 3, with scope, safeguards, and permitted changes identified.
5. IRR-20 pre-migration evidence is accepted, including a fresh verified backup and restore/rollback drill.
6. Exact DDL, composite FKs, BIGINT alignment, exact key definitions required by IRR-05-P, triggers, privileges, DEFINER policy, binary logging state, `log_bin_trust_function_creators`, trigger inventory, and dependencies are verified on an isolated restored copy before any live Filing migration.
7. Security tests, Tracking/Archive regression tests, and IDOR/cross-workspace tests are defined.
8. Migration mapping reports for departments, statuses, categories, references, physical locations, personal identity, and document foliation are reviewed.
9. Frozen specifications remain unchanged.
10. A separate implementation/migration authorization is granted.
11. IRR-24 evidence capability is accepted under separately authorized verification before any grant remediation.

## 7. Boundary statement

This record now contains recorded review outcomes, but it does not authorize implementation, authorize migration, permit database writes or schema changes, or modify any frozen specification. Stage 2 decision directions remain decisions only. In particular, IRR-07, IRR-08, IRR-09, IRR-10, IRR-11, IRR-12, and IRR-16 are resolved at Stage 2 only, IRR-20 is Stage 2-resolved as a verification protocol only, and IRR-24 is Stage 2-resolved as a grant-evidence preservation direction only; their approvals neither grant Stage 3 implementation authorization nor resolve E-07-5 or the other open gates. IRR-11's approval settles the B3 submission lineage and custody design direction only; exact DDL, event enum values, custody-event storage, `submission_ref` format and idempotency details, active-child guard mechanism, acknowledgement-reset payload, and implementation/readiness verification remain unauthorized. IRR-12's approval settles the B6 remediation mechanics design direction only; runtime code, inventory execution, grant changes, evidence-event details, backup/restore execution, remediation operations, and implementation/readiness verification remain unauthorized. IRR-24's approval settles the conditional grant-evidence preservation direction only; `audit_logs` remains unverified, IRR-24-A through IRR-24-K remain open, no evidence contract or audit-write implementation is approved, and verification and remediation require separate explicit authorization. IRR-10's approval settles the design and governance direction only; it does not appoint an actual exceptional-access authoriser, and exact storage, workflow, DDL, enforcement, and audit implementation remain unauthorized. IRR-09's approval settles the design direction only; exact SQL, trigger creation, DDL, database writes, seeding, and backfill remain unauthorized. IRR-16's approval settles the departmental outcome projection security design direction only; the five §3.2 display-representation questions, IRR-16-A through IRR-16-K verification, and exact query, field, route, event, export, report, and test details remain unauthorized. IRR-08's actual mapping-authority designation remains an outstanding prerequisite, and no mapping register or workspace mapping, seeding, or backfill may rely on an undesignated authority. IRR-20 is Stage 2-resolved as a verification protocol only; it does not verify MySQL configuration, trigger privileges, migration readiness, backup integrity or rollback capability, and it grants no live database inspection, backup, restore, privilege change, DDL, trigger change, migration, test execution or workflow operation. Live migration requires separately accepted pre-migration evidence and a separate explicit authorization. IRR-24 is Stage 2-resolved as a grant-evidence preservation direction only; it does not verify `audit_logs`, approve an evidence contract, authorize grant inspection or remediation, or authorize any schema, migration, trigger, backup, restore, test, or workflow action. IRR-24-A through IRR-24-K and all verification and remediation requirements remain open under separate explicit authorization. All other outstanding gates remain preserved. Stage 3 implementation requires a separate explicit authorization with scope and safeguards.
