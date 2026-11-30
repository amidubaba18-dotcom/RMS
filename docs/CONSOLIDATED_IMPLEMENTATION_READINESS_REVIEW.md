# Consolidated Implementation-Readiness Review (Documentation Only)

**Status:** Readiness review only. **Not implementation authorization. Not migration authorization. No code, model, schema, Alembic migration, database, workflow, test, or frozen-specification changes made.**  
**Date:** 2026-11-25  
**Phase:** Post-B1/B2/B3/B6 specification resolution; before any consolidated implementation phase.  
**Frozen baselines unchanged:** `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3; `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`; `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`; closed Phase 1 Filing foundation baseline; B1/B2/B3/B6 specification baselines.  
**Review inputs:** original Filing technical design; compatibility addendum C1–C5; architecture/migration plan; current SQLAlchemy models; Tracking/Archive boundaries; `docs/FILING_DECISIONS_REGISTER.md` D1–D14; `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md`; completed Phase 1/2 implementation evidence; frozen B1/B2/B3/B6 specifications.

## 1. Executive verdict

Specification governance is complete: B1, B2, B3, and B6 are frozen, and D1–D14 are approved. However, the system is **not yet implementation-ready**. The specifications are mostly aligned, but there are concrete contradictions, stale frozen-document statements, schema/type mismatches, and unresolved implementation details that must be resolved before any code, model, migration, or database work is authorized.

The highest-priority issues are:

1. Frozen planning documents still describe D1–D14/D14 as pending, while the decisions register and B1/B2/B3/B6 are now controlling.
2. The frozen exceptional-access table shape does not match the B2 D4/D5 model.
3. The frozen design uses `INT` IDs for Filing tables that must reference current `BIGINT` record/document anchors.
4. B1’s CR `owning_department_id IS NULL` rule conflicts with one stale design sentence allowing a non-null CR owning department value.
5. Phase 1 grants Filing access only to Records Officer; future departmental submitter capability must be added only in an authorized phase.
6. B6 retirement remains a live runtime conflict until authorized implementation.

This review does **not** modify any frozen document. Any resolution of the findings below requires explicit approval.

## 2. Baseline evidence

| Item | Recorded baseline |
|---|---|
| Git | `0f32e73` — “Baseline: Phase 2 foundation before Filing M0 safeguards” (`docs/M0_SAFEGUARDS_REPORT.md`) |
| Alembic head | `c00f654dfeb0` |
| Live schema | 33 tables including `alembic_version` |
| M0 backup | `backups/records_db_v2_m0-safeguard-verified_20261123_142339.sql`, SHA256 `26bd90f0debe507749580cacab404248048ee9283bafa3e5da0e5f05f5d187a1` |
| Test baseline | 95 passed after Phase 1 permission correction (recorded); future migration-readiness must rerun the full suite |
| Phase 1 Filing | Closed foundation only: `/filing` server-side protection, permission checks, nav, tests; no workspace/record/submission workflows |
| Current live conflict | `app/security/authorization.py` still allows personal-file subject self-access; `app/web/routes_main.py` still counts subject personal files |

## 3. Review matrix

| Source reviewed | Result |
|---|---|
| Original Filing design v2.5.3 | Structurally strong, but stale decision-status text and several target-schema types/fields conflict with current anchors and later B specs. |
| Compatibility addendum C1–C5 | Direction remains sound: evolve anchors in place, preserve IDs, no parallel authoritative file/document system. Several “decisions requiring approval” are now resolved by D1–D14/B specs, but the frozen addendum was not edited. |
| Architecture/migration plan | Sound sequencing, but still marks D1–D14 as pending and contains a `file_reference` length mismatch. |
| Current models | Confirms `record_files.id`/`record_documents.id` are `BIGINT`, current status values differ from design, and `subject_user_id` remains live. |
| Tracking/Archive boundaries | No Filing authorization found that changes Tracking or Archive; protection must remain explicit in implementation. |
| D1–D14 | Approved. Reconciliation addendum captures most service/audit/test requirements; some details remain under-specified. |
| Phase 1 implementation | Safe closed baseline but insufficient for departmental Filing capabilities; `filing.view/manage` are Records Officer-only. |
| B1/B2/B3/B6 | Provide strong security semantics, but introduce schema/workflow details not present in frozen design. |

## 4. Findings — contradictions and required precedence

### IRR-01 — Frozen planning documents contain stale decision status — **High**

| Evidence | Impact | Required resolution |
|---|---|---|
| `FILING_TECHNICAL_DESIGN_PACKAGE.md` §11 lists D1–D14 as unresolved; §6.2 calls `withdrawn_before_receipt` “recommended, pending approval D14”; `IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md` §11 says D1–D14 pending; B1/B2/B3 titles still say “Draft” despite freeze notes. | An implementation phase could mistakenly treat approved decisions as optional or block on already-resolved questions. | Record an approved precedence rule: `FILING_DECISIONS_REGISTER.md` and frozen B1/B2/B3/B6 govern over stale status wording in older frozen docs. Do not edit frozen docs. |

### IRR-02 — CR `owning_department_id` rule conflict — **High**

| Evidence | Impact | Required resolution |
|---|---|---|
| B1 INV-B1-2: Central Records files must have `owning_department_id IS NULL`. Frozen design line 310 says CR `owning_department_id` may be NULL **or** an approved originating department metadata value. D12 says CR origin should be descriptive `originating_department_id`. | Ambiguous schema/service validation for CR files; risk of deprecating department semantics as ownership/access. | Adopt B1 + D12 for implementation: CR `owning_department_id IS NULL`; provenance goes in `originating_department_id`. Treat the design sentence as superseded by later approved spec, without editing frozen doc. |

### IRR-03 — Exceptional-access model mismatch — **High**

| Evidence | Impact | Required resolution |
|---|---|---|
| Frozen design has one `exceptional_access_grants` table with `action_code` ENUM including `support_diagnostic_read`, no request table, no resource/action child tables, no `extension_of_grant_id`, no alternate authoriser fields, no 4-hour CK, no per-request event table. B2 requires `exceptional_access_requests`, `exceptional_access_grants`, `exceptional_access_grant_resources`, `exceptional_access_grant_actions`, `exceptional_access_events`, explicit download approval, extension lineage, and D4/D5 workflow. | Risk of building the wrong table shape or having two conflicting tables with the same name. Ordinary grants must not be repurposed. | Decide whether to evolve/rename the frozen table or add a new D4/D5 entity set; define mapping, action codes, and retirement of stale `support_diagnostic_read` semantics. Requires explicit implementation/migration decision. |

### IRR-04 — `file_reference` length mismatch — **Medium**

| Evidence | Impact | Required resolution |
|---|---|---|
| Frozen design: `record_files.file_reference VARCHAR(80)`; architecture plan §5.1 says `VARCHAR(120)`; current `file_number` is `VARCHAR(80)`. | DDL ambiguity; potential unnecessary widening or inconsistency with existing references. | Choose canonical length before DDL. Recommendation: retain `VARCHAR(80)` to align with frozen design and current `file_number`, unless explicitly approved otherwise. |

### IRR-05 — ID type mismatch between design and live anchors — **High**

| Evidence | Impact | Required resolution |
|---|---|---|
| Frozen design uses `INT` for `record_files.id`, `record_documents.id`, `file_volumes.id`, `file_submission_items.source_record_file_id`, and submission result refs. Current `app/models/records.py` uses `BigInteger` for `RecordFile.id`, `RecordDocument.id`, `FileAccessGrant.record_file_id`, and archive FKs. | Composite FKs such as `record_files(id,workspace_id)` and `record_documents(id,record_file_id,workspace_id)` will not match if copied as `INT`; FK creation fails or requires unsafe casts. | Adjust all new Filing columns/FKs that reference current anchors to `BIGINT`; verify exact type/order in DDL against live schema. This is a technical correction to implementation DDL, not a change to approved business decisions. |

### IRR-06 — `record_files` status/lifecycle mismatch — **High**

| Evidence | Impact | Required resolution |
|---|---|---|
| Current CHECK: `active,closed,archived,pending_disposal,disposed`; current `opening_date DATE`, retention fields. Design CHECK: `open,closed,transferred,archived,disposed`; `opened_at DATETIME(6)`, no direct `pending_disposal` state. | Risk of silent semantic rewrite of historical records. | Define explicit mapping: current `active` → design `open` (or approved equivalent); `pending_disposal` handling; `transferred` introduction; retention fields retained or mapped. No silent overwrite; migration report required. |

## 5. Findings — missing implementation details

### IRR-07 — Workspace capability catalogue and Phase 1 boundary — **High**

Phase 1 intentionally grants `filing.view`/`filing.manage` only to Records Officer. The design and B3 require departmental submitters and workspace-scoped capabilities. Missing: capability code catalogue, grant/revoke workflow, admin UI contract, seed strategy, and mapping from existing roles to workspace capabilities.

**Required:** define capabilities and assignments in an authorized implementation phase. Do not modify closed Phase 1 baseline in this review.

### IRR-08 — Legacy `department_id` mapping/backfill — **High**

B1 correctly forbids direct copy of `record_files.department_id` into new workspace/ownership fields, but no concrete mapping table or evidence rules are approved. Missing: how to identify CR-like legacy rows, departmental workspace mapping, `owning_department_id` vs `originating_department_id` population, and unresolved-row disposition.

**Required:** reviewed mapping/backfill specification with reconciliation report before `workspace_id NOT NULL`.

### IRR-09 — B1 trigger/guard technical design — **High**

B1 E1 accepts service + MySQL triggers in principle but explicitly defers exact SQL, transaction behavior, FK interaction, and privilege review. Missing: `record_files` insert/update guards, `filing_workspaces` identity/type immutability guards, inactive-workspace update behavior, and controlled correction path.

**Required:** implementation-time MySQL 8.0/InnoDB trigger review and backup-copy test before DDL.

### IRR-10 — B2 authoriser/workflow storage — **High**

B2 defines who may approve but not how designated Governance/Security Officer, Records Head, and alternate authority identities are stored or changed. Missing: conflict/unavailability evidence structure, approval reference generation, fail-closed audit behavior, and per-request event write contract.

**Required:** concrete workflow/service spec before B2 implementation.

### IRR-11 — B3 event/storage and reset contract — **High**

B3 defines lineage fields and required event coverage but states storage mechanism is not approved. The frozen design has `file_submission_events.event_type VARCHAR(50)` with no lineage columns. Missing: exact lineage columns, event-type enum/value set, custody-event representation, “custody-resolved” evidence definition, `submission_ref` generation/retry guard, one-active-child uniqueness guard, and acknowledgement reset event semantics.

**Required:** finalize B3 implementation data model before submission workflow code.

### IRR-12 — B6 remediation mechanics — **High**

B6 freezes the policy but not the exact mechanics. Missing: subject-account detection query, direct vs role grant classification implementation, legitimate Records Officer grant precedence, evidence/audit schema for revocation, and admin guardrails preventing new subject-self grants.

**Required:** implementation spec for runtime denial first, then reviewed grant remediation. Ensure subject-self denial wins even if the subject user is also a Records Officer.

### IRR-13 — D1/D2 configuration snapshot fields — **Medium**

Design `file_volumes` has `max_folios` and `folio_unit`, but reconciliation addendum proposes snapshot provenance fields (`max_folios_snapshot`, `folio_unit_snapshot`, `settings_snapshot_at`, `settings_source`). Missing: workspace/file-type config tables, precedence resolver, and controlled-change command.

**Required:** define config model before volume creation implementation; preserve “200 suggested only, not a hard DB rule”.

### IRR-14 — D8 issuance exception model — **Medium**

D8 requires closed-file issuance exceptions and archived retrieval workflow, but no concrete exception entity/workflow is approved in the frozen design. Missing: approver, justification, scope, duration, conditions, no-reopen invariant, and archived retrieval integration.

**Required:** separate implementation spec before issuance exception code.

### IRR-15 — Attachment/version reconciliation — **Medium**

Compatibility addendum C2 and architecture plan require reconciling `record_document_attachments` with existing `document_versions`/`stored_files`. No non-duplication rule is approved.

**Required:** decide whether existing versions satisfy Filing electronic-copy requirements; avoid parallel authoritative binary history.

### IRR-16 — Departmental outcome projection security contract — **Medium**

B3 defines the projection content and prohibitions but not the exact resource-resolution/filtering contract. Missing: field allowlist, query predicates, event filtering, audit/event API authorization, and no-click-through enforcement for CR result refs.

**Required:** apply B2 rule “resolve canonical resource/workspace before authorization” to the outcome projection itself.

## 6. Findings — migration and compatibility risks

| ID | Risk | Severity | Control required |
|---|---|---|---|
| IRR-17 | In-place evolution of `record_files`/`record_documents` with archive, filing-link, grants, events, and version dependencies. | High | Additive-only staged migration; no PK/ID remap; backup-copy dry run; FK/UK/CK validation; preserve all IDs. |
| IRR-18 | Unmapped historical `record_files` rows block global `workspace_id NOT NULL`. | High | Reconciliation report; no invented workspace; no default to CR/user department; scoped exception only if separately approved. |
| IRR-19 | Personal identity migration: current `subject_user_id`/`subject_name` vs design `subject_display_name`/`subject_employee_ref`. | High | Add new descriptive fields; retain legacy subject data as non-authoritative; never treat external ref as auth; no destructive rename/drop. |
| IRR-20 | MySQL DDL auto-commit and trigger privileges (`log_bin_trust_function_creators` already noted in Phase 1 environment). | Medium/high | Small staged migrations, restore-from-backup rollback drill, trigger privilege review. |
| IRR-21 | Reference coexistence: existing `reference_formats`/`number_sequences` vs Filing prefix registry. | Medium | Preserve existing refs immutable; no renumbering; define canonical `file_reference` and registry rules. |
| IRR-22 | Category dual authority: `record_categories` vs `file_types`/`file_categories`. | Medium | Approved mapping table; single authoritative target after migration; deprecation gate. |
| IRR-23 | Tracking/Archive regression. | High | No Tracking schema/workflow/reference change; preserve `document_filing_links` and archive FK chains; run regression suite every slice. |
| IRR-24 | B6 grant remediation could delete evidence. | High | Preserve original grant identity, creator/approver, scope/duration, revocation date/reason/actor; soft revoke/disable by default. |

## 7. Confirmed alignments

| Area | Finding |
|---|---|
| B1 workspace boundary | Consistent with D12 and Phase 1 isolation: workspace is authority boundary; department metadata never grants access. |
| B2 vs ordinary grants | Consistent with Q-B2-2: `file_access_grants` remain separate; no auto-repurpose. |
| B3 parent rules | Consistent with D3/D14 and design status matrix: eligible terminal parents require custody resolution; `accepted` and active statuses excluded. |
| B6 subject metadata | Consistent with D10: subject metadata is historical/non-authoritative; no employee self-service. |
| No reciprocal access | B3 and design agree: submission to CR does not grant submitting department access to CR contents; CR users gain no departmental workspace access. |
| Anchors | C1/C2/C5 remain sound: preserve `record_files.id`, `record_documents.id`, versions, filing links, and archive chains. |
| Phase 1 | Closed foundation contains no workspace/record data; it can remain unchanged while future phases add functionality. |

## 8. Implementation-readiness gates

Implementation and migration must remain blocked until all of the following are satisfied:

1. **Precedence approval:** approve that the decisions register and frozen B1/B2/B3/B6 override stale status wording in older frozen docs, without editing those docs.
2. **Conflict resolution:** explicitly resolve IRR-02 through IRR-06.
3. **Implementation scope approval:** define which slice is authorized first (e.g., workspace foundation, security cleanup, submission workflow); no blanket “do everything” authorization.
4. **Migration-readiness technical review:** exact DDL, BIGINT alignment, composite FKs, triggers, MySQL privileges, and backup-copy rollback drill.
5. **Security detail approval:** capability catalogue, B2 workflow storage, B3 event/reset contract, and B6 remediation mechanics.
6. **Backfill evidence:** mapping report for legacy departments, categories, references, physical locations, personal subject identity, and document foliation; unresolved rows handled explicitly.
7. **Regression evidence:** full baseline tests plus Tracking, Archive, IDOR, cross-workspace, employee-no-access, and append-only history tests.
8. **Explicit final authorization:** separate approval for code, Alembic migration, and any live database action.

## 9. Recommended next step

Produce a short, separately approved **Implementation Readiness Decision Record** that resolves IRR-01 through IRR-06 and confirms the readiness gates. Do not start code, schema changes, migrations, or database work.

This review is documentation-only. It does not authorize implementation and does not modify frozen specifications.
