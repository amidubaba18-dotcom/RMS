# IRR-12 — B6 Remediation Mechanics Review (Stage 1 — Documentation and Read-Only Code Review)

**Revision:** Revision 2 — focused Stage 1 documentation and read-only code review clarifications.  
**Status:** Stage 1 review produced for user review. IRR-12 remains **Open**. This is **not** Stage 2 approval, **not** implementation authorization, **not** migration authorization, and **not** grant-remediation authorization.  
**Type:** Documentation and read-only code inspection only. **No code, model, schema, Alembic migration, database inspection, database write, seed execution, grant change, test, workflow, frozen-specification change, or Phase 1 change was performed.**  
**Date:** 2026-11-25  
**Source gate:** `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md` §9 — Work Package 6 / IRR-12 B6 remediation mechanics.  
**Related findings:** `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md` §IRR-12; `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md` §4; `docs/B6_PERSONAL_FILE_SELF_ACCESS_RETIREMENT_SPECIFICATION.md`; `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md` D10; `docs/FILING_DECISIONS_REGISTER.md` D10/D12; `docs/B1_B2_B3_B6_TECHNICAL_SPECIFICATION_RESOLUTION_PACKAGE.md` §6; `docs/IRR-10_EXCEPTIONAL_ACCESS_AUTHORISER_AND_WORKFLOW_STORAGE_REVIEW.md` Stage 2-only boundary; `docs/IRR-11_B3_SUBMISSION_LINEAGE_AND_CUSTODY_CONTRACT_REVIEW.md` Stage 2-only boundary.  
**MySQL/reference basis:** no new database inspection was performed; any grant inventory, backup verification, restore drill, or remediation execution remains future, separately authorized work.

## Revision history

| Revision | Date | Change |
|---|---|---|
| 1 | 2026-11-25 | Initial Stage 1 documentation and read-only code review for B6 remediation mechanics. |
| 2 | 2026-11-25 | Focused Stage 1 clarifications for legacy subject linkage, role-grant inventory, audit evidence, admin guardrails, shared authorization boundary, inventory acceptance, and regression coverage. No findings, settled requirements, or boundaries were redesignated. |

## 1. Executive conclusion

B6 and D10 are settled and authoritative. Personal-file subjects are metadata, not authentication or authorization principals. External employee references never grant RMS access. Existing `subject_user_id` values are historical, non-authoritative linkage and must not grant access. All subject self-access paths are to be retired. B6-G1 is already approved in principle: **runtime denial first, followed by reviewed and auditable grant revocation/disablement**, with direct grants, role grants, and legitimate Records Officer grants distinguished.

The unresolved IRR-12 issue is the concrete mechanical contract: how to detect subject-linked accounts without inventing an employee registry, how to make subject-self denial win over grants and privileged roles, how to classify grants before disposition, where remediation evidence is written without assuming schema changes, how to guard admin paths against creating new self-service enabling accounts, and how to prove the result without changing Tracking, Archive, or the closed Phase 1 baseline.

The safe Stage 1 review position is:

1. **`subject_user_id` is not an authorization source.** It must never positively grant access, broaden access, create workspace membership, or affect dashboard/search/export results.
2. **Subject-self denial is a narrow deny-first retirement gate.** For a specific personal file, a user linked as that file's subject must be denied before grants, `records.view_all`, privileged role names, or clearance are considered. This is a negative safety check only, not a new authorization source.
3. **Subject-self denial wins even for a Records Officer or System Administrator** who is the subject of that specific personal file. Authorized records personnel access remains available for personal files they are not the subject of, through approved B1/B2 workspace/role/capability, classification, and audit rules.
4. **Runtime denial comes before any database remediation.** No grant is revoked, disabled, deleted, or rewritten until a separately authorized implementation phase with backup/restore readiness, approvals, and rollback plan.
5. **Targeted remediation is the default.** Direct employee-subject grants and specific role-member/file exposures are reviewed individually; an entire role is never revoked merely because some members are personal-file subjects.
6. **Grant evidence must be append-only and reconstructable.** Original grant identity, creator/approver where known, original scope/duration, revocation/disablement date, reason, and responsible actor must survive remediation.
7. **No new schema or event enum is assumed.** The generic `audit_logs` structure is the preferred evidence destination for this design direction; any new table, CHECK change, or `record_file_events` value addition remains Stage 3 work.
8. **Admin guardrails must be deny-first on unresolved subject-link status.** No employee/subject account may be created or elevated into personal-file self-service capability through user or role administration.
9. **Employees receive no personal-file self-service entry point.** No dashboard count, search, listing, export, detail, download, or future endpoint may count, filter, project, or expose personal files by “my subject” identity.
10. **IRR-12 remains Open** until the user approves a Stage 2 design direction. Exact code edits, DDL, evidence tables, query text, test edits, grant inventory execution, backup/restore work, and remediation remain unauthorized.

## 2. Review basis and boundaries

### 2.1 Materials reviewed

This review used read-only inspection of existing documentation and current code:

- B6 frozen specification and freeze note.
- D10 in `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md` and the decisions register.
- Original IRR-12 and IRR-24 findings from the consolidated readiness review.
- Work Package 6 requirements in the Remaining-Gates Resolution Programme.
- Current authorization helpers in `app/security/authorization.py`.
- Current dashboard count path in `app/web/routes_main.py`.
- Current record/grant models in `app/models/records.py`.
- Current audit model in `app/models/audit.py`.
- Current permission/role seed in `app/services/seed.py`.
- Current admin user and role update paths in `app/web/routes_admin.py`.
- Current tests in `tests/test_authorization.py`, `tests/test_web_auth.py`, and `tests/test_schema.py`.
- Phase 1 filing boundary note in `app/services/filing/access.py`.
- IRR-07, IRR-08, IRR-09, IRR-10, and IRR-11 Stage 2-only boundaries.

### 2.2 Boundaries preserved

Nothing in this review:

- approves IRR-12;
- authorizes implementation, code edits, DDL, migrations, seeds, database inspection, database writes, grant changes, tests, workflows, or backup/restore execution;
- changes B6, D10, D12, B1, B2, B3, Tracking, Archive, or any frozen specification;
- creates or removes RMS accounts, roles, permissions, workspaces, grants, or evidence tables;
- treats `subject_user_id` or an external employee reference as an authentication or authorization source;
- reopens the approved B6-G1 disposition or its three safeguards;
- reopens IRR-07, IRR-08, IRR-09, IRR-10, or IRR-11 Stage 2 decisions;
- changes the closed Phase 1 Filing foundation.

Employees must never receive personal-file self-service through RMS. Central Records remains managed by authorised Records Officers. Departmental workspace isolation, B2 exceptional-access controls, B3 submission lineage/custody separation, Tracking separation, Archive history, and existing record identities remain unchanged.

## 3. Current-state evidence

| Area | Current evidence | B6 / IRR-12 implication |
|---|---|---|
| Direct subject branch | `app/security/authorization.py` lines 84–94: if `record_file.is_personal` and `record_file.subject_user_id == user.id`, `can_view_record_file` returns `True` after `records.view` and clearance. | This is the live D10/B6 conflict. The positive subject-self grant must be removed and replaced by deny-first retirement logic. |
| Grant helper | `app/security/authorization.py` lines 55–73: `_active_grant` checks active user and role grants without subject-self exclusion. | Direct and role grants can currently create subject self-access. Runtime denial must cover grant evaluation as well as the direct branch. |
| Download path | `app/security/authorization.py` lines 103–108: `can_download_record_file` requires `records.download` and delegates to `can_view_record_file`. | Removing the view self-branch prevents download self-access; no separate download self-path is identified. |
| Dashboard count | `app/web/routes_main.py` lines 40–67 and 98–110: `_visible_count` filters `or_(personal_column.is_(False), subject_column == user.id)` for users lacking `records.view_all`; dashboard passes `RecordFile.is_personal` and `RecordFile.subject_user_id`. | Dashboard currently counts the subject's own personal files. This must be removed; no subject-based count may remain. |
| Data model | `app/models/records.py` lines 110–112, 122, 138: legacy `subject_user_id`, `is_personal`, and `subject_user` relationship. | Retain as historical metadata; exclude from positive authorization and from query projections that expose subject self-access. |
| Grant model | `app/models/records.py` lines 274–317: `FileAccessGrant` has grantee user/role, permission, `granted_by`, `granted_at`, `expires_at`, `revoked_at`, `revoked_by`; no reason/approver/original-scope snapshot. | Current fields can support soft revoke state but not the full evidence contract. Append-only evidence is required elsewhere or by a later approved schema change. |
| Audit model | `app/models/audit.py`: `audit_logs` has `action`, `entity_type`, `entity_id`, `summary`, `changes` JSON, actor, request id, timestamp. | Generic audit storage can carry B6 evidence without an enum CHECK change. Exact event schema still needs Stage 2 direction. |
| Record-file events | `app/models/records.py` lines 243–268: `record_file_events.event_type` CHECK lists existing values and not B6 remediation event names. | Adding B6 event names would require DDL/CHECK change. This review does not assume that change. |
| Permissions/roles | `app/services/seed.py` lines 42–49 and 73–136: `records.view`, `records.download`, `records.grant_access`, `records.view_all`; System Administrator has all codes, Records Officer has records codes, Department Officer has view/download but not `view_all`/`grant_access`. | Subject-self denial must override all of these for the subject's own personal file. No built-in role/permission set is reopened. |
| Admin user paths | `app/web/routes_admin.py` lines 156–319: user create/update can set role, department, clearance, and active state; no subject-link guardrail. | Future guardrail must block subject-self enabling account changes and fail closed on unresolved subject-link status. |
| Admin role path | `app/web/routes_admin.py` lines 441–524: role update can add records permissions and change default clearance for all members; no subject-link guardrail. | Role-wide changes affecting personal-file access require sensitive-path review and audit; no blanket revocation is implied. |
| Tests encoding old behavior | `tests/test_authorization.py` lines 97–150 assert subject self-view and subject grant behavior. | These tests must be replaced in an authorized implementation phase; no test is changed now. |
| Dashboard tests | `tests/test_web_auth.py` lines 118–133 check permission-gated dashboard access but no personal-file count assertion. | Add future regression proving no subject-self personal-file count. |
| Route inventory | No record detail/list/download/export/search route was found in current app code; exposure is through helpers and dashboard count. | Future endpoints must use one deny-first evaluator and must not introduce subject-based filtering or projection. |
| Phase 1 boundary | `app/services/filing/access.py` line 47 states employees must never receive RMS access or personal-file self-service. | Preserve closed Phase 1; no filing foundation change is required by IRR-12. |

## 4. Settled requirements that must not be reopened

The following are settled by D10, B6-G1, and prior approvals:

- Personal-file subjects are metadata, not RMS authentication principals.
- External employee references never authenticate or authorize.
- Existing `subject_user_id` values are non-authoritative historical linkage and must never grant access.
- All personal-file subject self-access paths must be retired.
- B6-G1 is approved in principle: runtime denial first, then reviewed and auditable revoke/disable.
- Runtime evaluation of subject-linked grants is the first stage of B6-G1, not a substitute for reviewed remediation.
- Direct grants, role grants, and legitimate Records Officer grants must be distinguished.
- Targeted remediation is the default; no entire role is revoked merely because some members are subjects.
- Grant history and remediation evidence must be preserved; soft revoke/disable is preferred.
- `subject_user_id` must not affect view authorization, download authorization, dashboard counts, search/listing queries, ordinary grants, exports, or future endpoints.
- Historical subject metadata is preserved and remains non-authoritative.
- Authorized Records Officer/System Administrator/approved records personnel access continues only through approved B1/B2 rules, never subject linkage.
- Employees receive no personal-file self-service entry point.
- Tracking, Archive, non-personal record access, ordinary grants, and the closed Phase 1 baseline remain unchanged except by separate approval.
- IRR-07 through IRR-11 remain Stage 2-resolved decision directions only; Stage 3 implementation remains unauthorized.

## 5. Subject-account detection and legacy linkage direction

Revision 2 clarification: existing exact `subject_user_id` links may be consulted only by the dedicated deny-only runtime retirement gate and the read-only grant inventory described in §6. They must never positively authorize access, establish workspace membership, or become a general-purpose employee identity source. External employee references must not be automatically matched to RMS user accounts. Ambiguous external references or uncertain identity matches must remain unresolved review exceptions. No new employee registry, employee flag, or subject-to-user authorization relationship is to be introduced. New personal-file records must not establish new authoritative subject-user relationships through `subject_user_id`. Any necessary handling of legacy `subject_user_id` values must preserve historical metadata and be separately reviewed.

No employee registry, employee-status column, or new subject table exists in the reviewed baseline. This review does not invent one.

For **runtime denial**, detection is narrow and file-specific:

- Resolve the requested personal file.
- Determine whether the current user is the subject of that same personal file from the retained legacy subject linkage.
- If so, deny before grant, `records.view_all`, role name, or clearance evaluation.
- This comparison is a **deny-only retirement gate**. It does not grant access, does not create an authorization relationship, does not establish workspace membership, and must not be reused as a positive authorization predicate or general-purpose employee identity source.
- External employee references must not be automatically matched to RMS user accounts for this purpose.
- For a personal file where the user is not the subject, evaluate normally under B1/B2 workspace/role/capability, classification, and audit rules.

For **grant review and inventory**, detection is broader but non-authoritative:

- Identify users referenced by exact legacy `record_files.subject_user_id` values on personal files as candidate subject-linked accounts only.
- Identify direct grants to those users on their own personal files.
- Identify role grants where those users' roles could expose their own personal files, evaluated at individual member/file level under §6.
- Identify external subject references only as review metadata, never as authentication or authorization evidence.
- Record unresolved or ambiguous subject-link status as an exception for review; do not silently infer employee status, do not automatically match external references to RMS accounts, and do not silently grant access.

Stage 2 must accept this narrow deny-first interpretation; otherwise B6-G1 cannot be implemented without inventing a new authoritative subject registry.

## 6. Grant classification and precedence

Each relevant grant must be classified before disposition.

The future **read-only grant inventory report** must contain, where available:

- Personal file ID and reference.
- Exact subject-linked user ID.
- Grant ID.
- Direct-user or role-grant classification.
- Grantee user or role.
- Granted permission.
- Whether the subject currently holds the relevant role.
- Whether the grant creates subject-self exposure.
- Proposed disposition.
- Review and approval status.
- Unresolved evidence or identity exceptions.

The inventory must be reproducible, evidence-backed, and non-mutating. It must identify unresolved or contradictory records without silently repairing them. No grant inventory was executed in this review, and no grant was changed.

A role grant must be evaluated at individual member/file level. A role grant creates subject-self exposure only where a specific subject-linked member's own personal file would be exposed to that member. Do not classify every member of a role as exposed merely because one member is the subject of a personal file.

| Class | Detection | Runtime rule | Remediation rule |
|---|---|---|---|
| Direct subject grant on own personal file | `file_access_grants.user_id` equals the user who is the subject of that same `is_personal` file. | Deny at runtime before grant evaluation. | After review and authorization, revoke/disable only that specific grant; preserve evidence. |
| Role grant exposing subject's own personal file | For an individual member/file pair, `file_access_grants.role_id` is held by the subject user and the grant would expose that user's own personal file. | Deny for that subject/file combination at runtime. | Review affected members and resources individually. Do not revoke the entire role merely because a subject holds it. |
| Grant on another person's personal file | Grantee is not the subject of that file. | Evaluate under approved B1/B2 rules; no subject-self denial. | Do not remediate solely because the record is personal. Require independent evidence if remediation is proposed. |
| Legitimate Records Officer / approved records personnel grant | Grantee is an authorised records user with legitimate business need, scoped and auditable. | Allowed only under approved workspace/role/capability, classification, and audit rules. | Preserve where independently authorised and scoped. Do not revoke solely because the file is personal. |
| Subject user who also holds Records Officer or System Administrator role | The user is the subject of the specific personal file. | Subject-self denial wins for that file; privileged role and `view_all` do not override it. | Any grant enabling that specific self-access is treated as subject-self enabling and reviewed under the direct/role class above. |
| Ambiguous or unresolved subject linkage | Candidate subject link exists but ownership/employee status or file subject cannot be confidently resolved. | Fail closed for self-access denial where the same file/user link is present. | Record an integrity exception; require reviewed classification before any grant change. |

No grant inventory was executed in this review. No grant was changed.

## 7. Runtime denial mechanics and shared authorization boundary

Revision 2 clarification: there must be one shared deny-first authorization boundary for all personal-file access paths. Every current or future route must use that boundary for view, download, search, listing, detail, export, dashboard counts, and API access. Within that boundary, subject-self denial must occur before direct grants, role grants, `records.view_all`, privileged role names, or clearance-based access.

The proposed implementation-time direction is:

1. Resolve the record file and classify whether it is personal.
2. For a personal file, apply the narrow subject-self deny gate before direct grants, role grants, `records.view_all`, role-name, or clearance-based access is considered.
3. If the deny gate fires, deny and write security/audit evidence; do not continue to evaluate grants or privileged access for that request.
4. If the deny gate does not fire, continue with the existing approved permission, clearance, workspace/capability, classification, and grant rules.
5. Remove the current positive `subject_user_id == user.id` view grant branch.
6. Add defense-in-depth in grant evaluation so a direct or role grant cannot create subject-self access even if called from a future path.
7. Keep download dependent on the same boundary; no independent subject-self download path.
8. Dashboard counts must reflect only records authorized under the applicable approved workspace, role/capability, classification, and grant rules. Removing the old subject filter and the `personal_column`/`subject_column` arguments is necessary but not sufficient.
9. No subject-based query, filter, projection, sorting, counting, or export mechanism may be used to create self-service access. Future search, listing, detail, export, download, and API endpoints must call the same boundary and must not query, filter, project, sort, count, or export by `subject_user_id` as a self-access mechanism.
10. Tracking `can_view_document` and D11 behavior remain unchanged.

This direction does not alter non-personal department/clearance behavior or ordinary active grants. It only retires subject self-access.

## 8. Evidence and audit direction

No new evidence table or enum value is approved. For Stage 2 consideration:

- The generic `app/models/audit.py` `audit_logs` structure is the preferred existing evidence destination because it has an action string, entity type/id, JSON changes, actor, request id, and timestamp, and does not require an enum CHECK change.
- The preference for `audit_logs` is subject to implementation-time verification of:
  - required evidence fields and their storage capacity;
  - preservation of original grant identity, permission, grantee, scope, duration, creator/approver where known, remediation decision, reason, actor, timestamp, request/correlation ID, and inventory reference;
  - append-only protection and resistance to ordinary application alteration or deletion;
  - ability to reconstruct the remediation decision and original grant state.
- If the existing structure cannot meet the evidence requirements, implementation must stop and return for a separate decision. No new evidence table, CHECK change, event enum, or migration may be assumed.
- `FileAccessGrant.revoked_at` and `revoked_by` remain current-state projections, not the sole remediation evidence.
- `record_file_events.event_type` is not extended by this review; adding B6 event values would require separate Stage 3 DDL authorization.
- Evidence must remain append-only. No grant row or audit event may be hard-deleted to hide remediation history.

Required evidence fields where applicable:

- event/action name from B6 §6 or an approved equivalent;
- actor, timestamp, request/correlation id;
- user id and personal file id;
- grant id and grant type/classification;
- original grantee user/role;
- original permission and scope;
- creator and approver where known;
- original duration/expiry;
- revocation/disablement date;
- reason and decision;
- responsible actor for remediation;
- inventory/report reference linking the action to the reviewed classification.

Soft revoke/disable is preferred. Any hard deletion requires a separate explicit decision and must not erase reconstructable history. IRR-24 remains separately open; this report proposes an evidence direction but does not close that cross-cutting gate.

## 9. Admin guardrails direction

No admin route or user/role model is changed by this review.

Revision 2 clarification: prevention of new self-access routes is distinct from detection of existing legacy subject-linked accounts. Existing exact legacy subject links may be used only to identify candidate accounts for review. External employee references must never automatically establish account identity. Do not claim that an authoritative employee identity check is possible without an approved source.

For Stage 2 consideration, future implementation must treat these as sensitive paths:

- user creation and update (`role_id`, `department_id`, `clearance_level`, active state);
- role permission and default-clearance updates;
- any future grant administration route;
- any future subject-link or external-employee-reference mapping path.

Guardrail direction:

- Existing exact legacy subject links may be used to identify candidate accounts for review only; they are not authoritative employee identity evidence.
- External employee references must never automatically establish account identity.
- Account creation or role/permission changes must not create a subject-self access route.
- Grant administration must prevent direct or role grants from enabling subject-self access.
- Ambiguous subject linkage must never be treated as positive authorization evidence.
- Unrelated account administration must remain available.
- No blanket role restriction, employee registry, or invented employee-status flag is permitted.
- Record denials in security/audit evidence, not as personal-file business events.
- Preserve System Administrator restrictions, Records Officer authority, B1 workspace isolation, and B2 exceptional-access separation.

## 10. Remediation sequencing

Implementation order must remain:

1. Add comprehensive runtime denial across view, download, dashboard, search/listing, grant evaluation, export, and future endpoints.
2. Produce a read-only grant inventory using the §6 classification.
3. Record classification decisions and integrity exceptions with append-only evidence.
4. Obtain explicit implementation authorization, verified backup/restore readiness, approvals, and a rollback plan.
5. Revoke/disable only targeted grants or specific grantee/file combinations.
6. Preserve original grant evidence for every action.
7. Verify no blanket role-wide revocation occurred without separate approval.
8. Block future subject-self grants at grant administration and runtime evaluation.
9. Replace old tests, add new regression coverage, and preserve the closed Phase 1 baseline.

No step in this sequence is authorized by this Stage 1 report.

## 11. Reconciliation and integrity checks

Future implementation and any authorized reconciliation must detect, without silently repairing:

1. Live subject-self view grant through `subject_user_id == user.id`.
2. Subject-self access through a direct user grant.
3. Subject-self exposure through a role grant held by the subject.
4. Subject-self download path through the view helper.
5. Dashboard count filtered by subject identity.
6. Any future search/list/export/detail/API query filtering or projecting by subject identity for self-access.
7. Admin creation or elevation of a subject-linked account into personal-file self-service capability.
8. Role-wide revocation performed without separate evidence and approval.
9. Revocation/disablement without preserved original grant identity, creator/approver, scope/duration, reason, actor, and date.
10. Hard deletion of grant or audit evidence.
11. Unresolved or contradictory subject-link status used as a positive authorization source.
12. External employee reference used for authentication or authorization.
13. Loss of authorized Records Officer access to personal files where the user is not the subject.
14. Change to Tracking, Archive, non-personal record access, ordinary grants, or Phase 1 foundation.
15. Tests still asserting subject self-access.
16. Missing audit evidence for a denial, classification, or remediation action.
17. Runtime denial applied only to the current `can_view_record_file` branch but not to other resource-resolving paths.

Inconsistent or contradictory records must fail closed for subject-self access, be recorded as integrity exceptions, and require reviewed append-only correction or resolution. No reconciliation was performed in this review.

## 12. Compatibility and non-repurposing rules

- B6-G1 and its safeguards remain controlling.
- D10 subject metadata is historical and non-authoritative.
- B1 workspace authority, B2 exceptional-access controls, B3 lineage/custody separation, and IRR-09 workspace-first locking remain unchanged.
- IRR-10 remains Stage 2-resolved only; no exceptional-access authoriser is appointed by this review.
- IRR-11 remains Stage 2-resolved only; submission lineage/custody design is not reopened.
- Tracking, D11, Archive history, and `document_filing_links` remain unchanged.
- Ordinary `file_access_grants` are not converted into D4/D5 exceptional grants.
- Existing roles and permissions are not repurposed as employee-subject self-service mechanisms.
- System Administrator restrictions and Records Officer authority remain preserved.
- Phase 1 remains closed and unchanged.
- No new RMS account, employee account, subject registry, workspace, schema, or migration is created or assumed.

## 13. Risks requiring explicit Stage 2 attention

| Risk | Description |
|---|---|
| Subject link treated as authorization | The most important risk is reintroducing `subject_user_id` as a positive grant, even if named differently. |
| Deny gate overreach | Deny-first logic must deny only the subject's own personal file; it must not strip authorized personnel access to other personal files. |
| Privileged subject conflict | A Records Officer or System Administrator who is the subject of a file must still be denied for that file. |
| Role-wide over-remediation | Removing an entire role's permissions because some members are subjects would violate B6 safeguards. |
| Evidence loss | Hard deletion or incomplete revocation evidence would break IRR-24 preservation requirements. |
| Schema assumptions | Adding event enum values or a new evidence table without Stage 3 authorization would exceed scope. |
| Admin path enablement | User/role administration could recreate subject-self capability after runtime cleanup. |
| Latent future endpoints | Future search, export, detail, download, or API routes could reintroduce subject-based querying if not forced through the shared evaluator. |
| Unresolved employee detection | No authoritative employee registry exists; unresolved status must fail closed and be reviewed, not guessed. |
| Test regressions | Old tests encode self-access; future replacement must preserve ordinary grant, clearance, Tracking, and Phase 1 regressions. |

## 14. Open design issues requiring resolution

Revision 2 status: the items below are clarified for Stage 2 review but remain **Open**. No item is approved or resolved by this report.

| ID | Issue | Revision 2 clarification / required resolution | Stage 2 status |
|---|---|---|---|
| IRR-12-A | The exact meaning of “`subject_user_id` is never evaluated” conflicts with the need for a deny-first self check. | Clarified: exact legacy subject linkage may be consulted only by the dedicated deny-only retirement gate and read-only grant inventory; never as positive authorization, workspace membership, general employee identity, query, count, or projection source. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-B | Subject-account detection has no authoritative employee registry. | Clarified: no registry, employee flag, or subject-to-user authorization relationship is introduced; external employee references are not automatically matched to RMS accounts; ambiguous matches are unresolved review exceptions. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-C | Role-grant exposure evaluation is undefined at member/resource granularity. | Strengthened: the read-only inventory report fields are defined in §6; role grants are evaluated per individual member/file pair; no role member is classified as exposed merely because another member is a personal-file subject. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-D | Records Officer precedence needs exact wording. | Preserved: subject-self denial wins for the subject's own file; authorized Records Officer or other personnel access to another person's personal file remains under B1/B2 rules. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-E | Evidence storage is unresolved. | Strengthened: `audit_logs` is the preferred existing destination, subject to implementation-time verification of fields, capacity, preservation, append-only protection, and reconstructability; insufficiency requires stopping and returning for a separate decision. No new table, CHECK, event enum, or migration is assumed. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-F | Grant inventory criteria are not yet approved. | Strengthened: future inventory must be reproducible, evidence-backed, non-mutating, use the §6 fields and classification, identify unresolved/contradictory records without silent repair, and record review/approval status and exceptions. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-G | Admin guardrail scope and override policy are undefined. | Strengthened narrowly: candidate detection from exact legacy links only; no automatic external identity matching; block new self-access routes through account, role, permission, or grant administration; ambiguous linkage never positive; unrelated admin work remains available; no blanket role restriction or invented employee-status flag. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-H | Dashboard count semantics under future B1/B2 are not exact. | Strengthened: counts must reflect only records authorized under applicable approved workspace, role/capability, classification, and grant rules; removing the subject filter alone is insufficient; no subject-based counting mechanism may remain. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-I | Shared evaluator contract for future endpoints is not defined. | Strengthened: one shared deny-first authorization boundary applies to all current/future personal-file access paths, including view, download, search, listing, detail, export, dashboard counts, and API access; subject-self denial precedes all grants, `view_all`, privileged role names, and clearance. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-J | Test replacement set is not specified. | Strengthened: future regression coverage is specified in §15.2, including subject-self denial, direct/role grant denial, `view_all`, privileged subject, authorized non-subject access, dashboard, non-personal records, ordinary grants, Tracking/Archive, Phase 1, evidence preservation, and no blanket role revocation. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-K | Backup, rollback, and remediation authorization prerequisites are not settled. | Preserved: explicit implementation authorization, backup/restore verification, approvals, and rollback plan remain prerequisites before any grant change. | Clarified; remains Open pending Stage 2 approval. |
| IRR-12-L | IRR-24 remains separately open. | Preserved: IRR-24 remains open; IRR-12 evidence direction must satisfy its preservation requirements but does not close it. | Clarified; remains Open pending Stage 2 approval. |

These issues do not authorize changes now. They identify what Stage 2 must settle before any Stage 3 implementation request.

## 15. Implementation-time verification requirements

Before any authorized implementation:

1. review exact code changes against B6 §5 and §7;
2. verify no positive subject-self view or download path remains;
3. verify the deny-first gate applies before grant, `view_all`, role-name, and clearance-based access for the subject's own personal file;
4. verify direct user grants and role grants cannot create subject-self access;
5. verify subject user holding Records Officer or System Administrator role is denied for their own personal file;
6. verify authorized records personnel access to other personal files remains under B1/B2 rules;
7. verify dashboard counts no longer include or filter by subject identity;
8. verify search, listing, detail, export, download, and future endpoints use the shared deny-first evaluator;
9. verify `subject_user_id` and external employee references are not used as positive authorization sources;
10. verify admin user/role paths block subject-self enabling changes and fail closed on unresolved status;
11. verify grant inventory classifications and integrity exceptions are complete;
12. verify targeted remediation only, with no blanket role revocation unless separately approved;
13. verify append-only evidence contains original grant identity, creator/approver where known, original scope/duration, revocation date, reason, actor, and correlation id;
14. verify soft revoke/disable is used and no history is hard-deleted;
15. verify Tracking, Archive, non-personal grants, clearance behavior, and Phase 1 tests remain unaffected;
16. verify old subject-self tests are replaced and new regression tests pass;
17. verify backup/restore readiness and rollback drill before any grant change;
18. verify audit-write failure fails closed for denials and sensitive admin changes.

### 15.1 Read-only inventory acceptance requirements

The future read-only inventory must be:

- reproducible from documented criteria;
- evidence-backed and linked to reviewed classification records;
- non-mutating, with no grant, user, role, workspace, or record changes;
- limited to exact legacy subject links and other approved review metadata;
- explicit that external employee references are not automatically matched to RMS accounts;
- able to identify unresolved, contradictory, and ambiguous records without silently repairing them;
- able to distinguish direct-user grants from role grants and evaluate role grants at individual member/file level;
- able to record proposed disposition, review/approval status, and unresolved evidence or identity exceptions.

### 15.2 Future regression coverage

Future authorized implementation must define regression coverage proving:

- subject-self denial;
- direct-grant denial for the subject's own file;
- role-grant denial for the subject's own file;
- `records.view_all` cannot override subject-self denial;
- Records Officer access to another person's personal file remains possible when authorized;
- System Administrator subject-self denial;
- dashboard count protection;
- non-personal record access preservation;
- ordinary grant behavior preservation;
- Tracking and Archive regression protection;
- Phase 1 preservation;
- evidence preservation following targeted grant remediation;
- no blanket role revocation.

No test was modified or run in this review.

## 16. Recommendation for Stage 2 review

For user review only, the recommended Stage 2 decision direction would be:

- accept D10 and B6-G1 as controlling and not reopen them;
- accept the narrow deny-first interpretation in §5, where exact legacy subject linkage is consulted only by a deny-only retirement gate and read-only grant inventory, never as positive authorization, workspace membership, general employee identity, query, count, or projection source;
- accept that external employee references are not automatically matched to RMS accounts, that ambiguous matches remain unresolved review exceptions, and that no employee registry, employee flag, subject-to-user authorization relationship, or new authoritative `subject_user_id` relationship is introduced;
- accept the §6 grant classification, read-only inventory report fields, and individual member/file evaluation of role grants, including subject-self denial for privileged subjects and no blanket role revocation;
- accept the §7 shared deny-first authorization boundary for every current or future view, download, search, listing, detail, export, dashboard count, and API access path, with Tracking authorization unchanged;
- accept that dashboard counts reflect only records authorized under applicable approved workspace, role/capability, classification, and grant rules, and that subject-based query, filter, projection, sorting, counting, or export mechanisms are prohibited;
- accept generic `audit_logs` as the preferred evidence destination, subject to implementation-time verification, with insufficiency requiring a stop and separate decision, and with no new table, CHECK, event enum, or migration assumed;
- accept narrowly scoped admin guardrails that prevent new self-access routes while distinguishing that prevention from detection of existing legacy subject-linked accounts, without authoritative employee identity claims;
- accept the §10 sequencing and §15 acceptance requirements: runtime denial first, reproducible read-only inventory, reviewed classification, then separately authorized targeted remediation with backup/restore readiness and rollback plan;
- preserve IRR-07 through IRR-11 Stage 2-only outcomes, B1/B2/B3, Tracking, Archive, Phase 1, ordinary grants, and all outstanding gates including IRR-24;
- keep IRR-12 Open until explicit Stage 2 approval;
- keep Stage 3 implementation, migration, grant changes, and test edits unauthorized even after Stage 2 approval.

No such approval is recorded here.

## 17. Boundary statement

This document is Revision 2 of a Stage 1 documentation and read-only code review, including focused clarifications only. It does not approve IRR-12, does not mark IRR-12 resolved, and does not authorize code changes, model changes, schema changes, Alembic migrations, seeds, database inspection, database writes, grant changes, tests, workflow changes, frozen-specification changes, or Phase 1 changes. The proposed detection, denial, classification, evidence, guardrail, sequencing, inventory acceptance, regression, and reconciliation directions are review material only. IRR-07 through IRR-11 remain Stage 2-resolved decision directions only. IRR-12 remains Open. Stage 3 implementation remains unauthorized for all gates.
