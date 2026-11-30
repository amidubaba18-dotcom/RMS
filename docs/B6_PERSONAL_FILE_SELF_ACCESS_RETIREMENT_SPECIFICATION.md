# B6 — Retirement of Personal-File Subject Self-Access Specification

**Status:** Approved specification baseline — **frozen**. **Documentation only. Not implementation authorization. Not migration authorization. No code, schema, migration, test, workflow, or database changes made.**  
**Date:** 2026-11-25  
**Phase:** B6 specification resolution (after Phase 1 closure; B1/B2/B3 specification baselines approved/frozen).  
**Frozen baselines unchanged:** `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3; `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`; `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`; closed Phase 1 Filing foundation baseline.  
**Related baselines/references (read-only):** `docs/FILING_DECISIONS_REGISTER.md` D10, D12; `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md`; `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`; `docs/B2_EXCEPTIONAL_ACCESS_SPECIFICATION.md`; `docs/B3_SUBMISSION_RESUBMISSION_LINEAGE_SPECIFICATION.md`; `docs/B1_B2_B3_B6_TECHNICAL_SPECIFICATION_RESOLUTION_PACKAGE.md` §6.  
**Scope:** Complete inventory and retirement specification for any path that could let a personal-file subject (employee) see their own personal file through subject linkage. No B2/B3 implementation; no Tracking redesign.

## 1. Purpose and governing decision

D10 approved: personal-file subjects are records metadata, not RMS users/authentication principals; optional external employee references must never grant authentication/authorization; existing `subject_user_id` values must not grant access or be treated as active authorization relationships; historical subject linkage is non-authoritative metadata; all personal-file subject self-access paths must be retired; employees must never receive RMS accounts or self-service access through Personal Files.

B6 resolves Q-B6-1 (disposition of existing live grants to subject users / employee-subject accounts). This document is an approved, frozen specification baseline only and does not authorize implementation.

## 2. Complete current-state inventory

Inventory performed across `app/`, `tests/`, and `alembic/versions/` for `subject_user_id`, `is_personal`, `personal`, `FileAccessGrant`, `file_access_grants`, `can_view_record_file`, `can_download_record_file`, and `_visible_count`. Current phase code has **no dedicated record detail/list/download/export routes**; exposure is through authorization helpers, dashboard counting, ordinary grant data, admin account/role management, and tests encoding old behavior.

### 2.1 Data model / schema anchors

| ID | Location | Current behavior / self-access relevance | B6 disposition |
|---|---|---|---|
| INV-1 | `app/models/records.py:110-112` `RecordFile.subject_user_id` FK `users.id` nullable. | Links a personal file to an RMS user account; source of subject-self authorization. | Preserve historical value only; never authorization input. Future rename/removal only by approved migration. |
| INV-2 | `app/models/records.py:122` `RecordFile.is_personal`; `app/models/records.py:109` `subject_name`; index `:97`. | Marks personal files and subject metadata; used by auth/dashboard filters. | `is_personal` remains classification metadata; subject fields descriptive/historical only. |
| INV-3 | `app/models/records.py:138` `subject_user` relationship. | ORM relationship can be used to resolve subject user. | Retain as legacy non-authoritative metadata if needed; exclude from auth predicates. |
| INV-4 | `app/models/records.py:274-317` `FileAccessGrant` (`user_id` or `role_id`, `permission` view/download/manage, `granted_by`, `expires_at`, `revoked_at/by`). | Ordinary grant path; can grant a subject user or their role view/download on their own personal file. | Keep ordinary grants as separate mechanism (B2 Q-B2-2), but add subject-self prohibition and governed review of subject-linked grants (Q-B6-1). |
| INV-5 | `alembic/versions/d1cccf6aed89_initial_schema.py:381,385,402` `subject_user_id`, `is_personal`, FK. | Schema baseline encodes legacy subject linkage. | No schema change in B6 spec. Any future change requires explicit migration authorization. |
| INV-6 | `alembic/versions/d1cccf6aed89_initial_schema.py:473-495` `file_access_grants` table/constraints/indexes. | Enables ordinary grants; no D4/D5 workflow. | No schema change in B6 spec; future grant policy guardrails require authorization. |
| INV-7 | `app/services/seed.py:42-49` permissions `records.view`, `records.download`, `records.grant_access`, `records.view_all`; role mappings `:87-135`. | Built-in roles distribute record permissions; System Administrator has all permissions; Records Officer all Records codes; Management/Auditor `records.view_all`; Department Officer has `records.view/download` but not `view_all/grant_access`. | Preserve unless explicitly approved; D10 requires no subject-self grant regardless role. |

### 2.2 Authorization checks / helper paths

| ID | Location | Current behavior / self-access relevance | B6 disposition |
|---|---|---|---|
| AUTH-1 | `app/security/authorization.py:15-26` `permission_codes` / `has_permission`. | Supplies permission sets that gate record view/download. | Retain; B6 does not change ordinary RBAC foundation. |
| AUTH-2 | `app/security/authorization.py:41-46` `can_access_department`. | Department-scope check for non-personal records/tracking; personal branch deliberately avoids department membership. | Retain for non-personal paths; never use for subject self-access. |
| AUTH-3 | `app/security/authorization.py:49-52` `clearance_allows`. | Clearance gate applied before personal branch; subject still allowed if clearance sufficient. | Retain clearance gate; clearance never makes subject self-access lawful. |
| AUTH-4 | `app/security/authorization.py:55-73` `_active_grant`. | Loads active user/role grants for requested permission; checks expiry/revocation. Used by view/download. | Retain separate ordinary grant mechanism; add subject-self denial in future evaluator. |
| AUTH-5 | `app/security/authorization.py:76-100` `can_view_record_file`, specifically `:84-87`. | **Direct D10/B6 conflict:** if `record_file.is_personal` and `record_file.subject_user_id == user.id`, returns `True` after `records.view` + clearance. Subject can view own personal file regardless department. | Remove subject-self branch entirely in authorized implementation. |
| AUTH-6 | `app/security/authorization.py:88-94` personal-file grant/view_all branch. | Explicit grant allows view; `records.view_all` only allows view when role name is `System Administrator` or `Records Officer`. | Subject-self must be denied before/independent of this branch. Authorized records personnel access must derive from approved workspace/role/capability rules, not subject linkage or role-name-only shortcuts ideally; exact refactor requires implementation scope approval. |
| AUTH-7 | `app/security/authorization.py:103-108` `can_download_record_file`. | Requires `records.download` and delegates to `can_view_record_file`; therefore inherits subject-self view path. | After AUTH-5 removal, subject cannot download via self-link. No download route currently exists. |
| AUTH-8 | `app/security/authorization.py:111-123` `can_view_document` (Tracking). | Uses creator/officer/department rules; no personal-file subject logic. | Do not change (D11 Tracking isolation). |

### 2.3 Routes / queries that can expose or enable exposure

| ID | Location | Current behavior / self-access relevance | B6 disposition |
|---|---|---|---|
| WEB-1 | `app/web/routes_main.py:40-67` `_visible_count`. | Count query joins classification, filters `rank <= user.clearance_level`, applies department scope, and when `personal_column` is set and user lacks `records.view_all`, filters `or_(personal_column.is_(False), subject_column == user.id)`. This counts own personal files for non-`view_all` subjects. | Remove personal-subject filter in authorized implementation; dashboard must not expose "my personal file" counts. |
| WEB-2 | `app/web/routes_main.py:80-111` `GET /dashboard`. | Adds "Record files" card for users with `records.view`; calls `_visible_count(... personal_column=RecordFile.is_personal, subject_column=RecordFile.subject_user_id)` at `:102-109`. This is the only current route that encodes subject-self visibility. | Dashboard count must reflect only authorized records access under approved workspace/role/capability rules; no subject-self counting. |
| WEB-3 | `app/web/routes_main.py:70-77` `GET /`; `app/main.py:90-93` routers. | Home/foundation routes; no personal-file record data. | No B6 change except preserve baseline. |
| WEB-4 | `app/web/routes/filing.py:38-59` `GET /filing`; `app/services/filing/access.py:28-50`. | Generic Phase 1 landing; no DB queries/workspace data; explicitly states employees must never receive personal-file self-service (`:47`). | Preserve closed baseline unchanged. |
| WEB-5 | `app/web/routes_admin.py:124-319` user create/edit/deactivate/reset routes. | Admin can create/edit users, roles, department, clearance; no explicit prohibition on creating an employee-subject RMS account or elevating that subject's role/clearance. Not self-service, but an account/grant enabling path. | Add policy guardrails in authorized implementation: employees/personal-file subjects must not receive RMS accounts; role/clearance changes affecting subject users require review. No change in B6 spec. |
| WEB-6 | `app/web/routes_admin.py:381-524` role list/edit/update. | `POST /admin/roles/{role_id}/edit` can add permissions including `records.view`, `records.download`, `records.view_all`, `records.grant_access`; can raise `default_clearance` for all role members (`:498-507`) and revokes sessions. Could indirectly enable subject-self or broad personal-file access. | Treat as sensitive grant path; authorized implementation must add guardrails/audit review for permissions affecting personal files. No change in B6 spec. |
| WEB-7 | `app/web/routes_auth.py:38-116` login routes. | Establishes authenticated session for any valid RMS user, including employee-subject accounts if created. | No authentication behavior change in B6 spec; D10 says employee identity/external refs must not authenticate/authorize personal-file access. |
| WEB-8 | `app/web/routes_admin.py:834+` audit route. | Admin/audit permission-gated log view; may contain historical event metadata but no personal-file self-service route. | Preserve; B6 requires audit events for retirement/grant review but no new employee access. |
| WEB-9 | Full route scan (`app/web/routes_admin.py`, `routes_auth.py`, `routes_main.py`, `routes/filing.py`, `app/main.py:82-93`). | No record-file detail/list/download/export/search route exists in current code. Helpers `can_view_record_file`/`can_download_record_file` are latent for future routes. | Future routes must implement B1/B2/B6 deny-by-default checks; no route may authorize by `subject_user_id`. |

### 2.4 Grant paths

| ID | Path | Current behavior | B6 disposition / Q-B6-1 |
|---|---|---|---|
| GRANT-1 | `subject_user_id == user.id` direct branch (`AUTH-5`). | Automatic self-access without explicit grant. | Remove entirely. Highest-priority retirement. |
| GRANT-2 | `FileAccessGrant(user_id=subject.id, permission='view'/'download')`. | Ordinary grant enables subject self-access if active/unexpired; test `test_clearance_applies_even_to_subject_and_grantees` explicitly creates this. | Subject-linked grants must not create self-access. Q-B6-1 approved in principle: runtime denial first, then reviewed/remediated under §3. |
| GRANT-3 | `FileAccessGrant(role_id=subject.role_id, permission='view'/'download')`. | Grant to role applies to all members, including subject user; no subject check in `_active_grant`. | Same prohibition; review role grants that expose personal files to employee subjects. |
| GRANT-4 | `records.view_all` permission + role name `System Administrator`/`Records Officer` (`AUTH-6`). | Allows those roles to view personal files; not subject-self per se, but can be assigned to a subject user via admin role management. | Authorized records personnel access only; ensure subject status never elevates access and admin assignment of subject users is governed. |
| GRANT-5 | Admin role permission/clearance update (`WEB-6`) and user role/clearance update (`WEB-5`). | Can create policy-inconsistent subject accounts or elevate subject users. | Add guardrails in authorized implementation; do not block unrelated admin work without explicit approval. |
| GRANT-6 | `records.grant_access` permission seeded (`INV-7`). | No route currently creates file grants; permission exists. | Do not treat as D4/D5 authority (B2 Q-B2-2); future grant UI must enforce B6 subject-self denial. |

### 2.5 Tests encoding or guarding current behavior

| ID | Location | Current assertion / relevance | B6 action (future) |
|---|---|---|---|
| TEST-1 | `tests/test_authorization.py:97-126` `test_personal_file_requires_subject_grant_or_admin`. | Asserts subject can view own personal file (`:111`), colleague denied (`:112`), explicit grant allows colleague (`:126`), Records Officer/admin allowed (`:114-115`). | Replace with denial for subject-self; keep/rework authorized grant and records-personnel assertions. |
| TEST-2 | `tests/test_authorization.py:129-150` `test_clearance_applies_even_to_subject_and_grantees`. | Creates subject grant (`:138-145`); asserts subject denied only due insufficient clearance (`:149`); admin allowed. | Replace with subject denied regardless clearance/grant; preserve clearance checks for authorized users. |
| TEST-3 | `tests/test_authorization.py:153-173` `test_expired_grant_is_ignored`. | Ordinary non-personal grant expiry; no subject-self. | Preserve as ordinary grant regression. |
| TEST-4 | `tests/test_authorization.py:53-69` `test_approved_role_matches`. | Permission counts and `records.grant_access` absent from Department Officer. | Preserve; update only if approved permission changes occur. |
| TEST-5 | `tests/test_authorization.py:72-94` `test_department_scope_and_clearance`. | Non-personal department/clearance behavior. | Preserve. |
| TEST-6 | `tests/test_filing_foundation.py:100-121`. | Generic Filing page must not expose `subject_user_id` or record data. | Preserve closed Phase 1 boundary. |
| TEST-7 | `tests/test_web_auth.py:118-133`. | Dashboard/auth permission routing; no personal-file count assertion. | Add future dashboard regression: no subject-self personal-file count. |
| TEST-8 | `tests/test_schema.py:26,34`. | Schema baseline includes `file_access_grants` and `record_files`. | Preserve unless approved migration changes. |
| TEST-9 | `tests/conftest.py:69-87,103-132`. | Test DB fixtures isolate from live `records_db_v2`; seed used for authorization tests. | Preserve isolation for future B6 tests. |

## 3. Q-B6-1 decision — approved in principle

**Decision:** B6-G1 is approved in principle: runtime denial first, followed by reviewed and auditable grant revocation/disablement, subject to the safeguards below. No live database, migration, or grant action is authorized by this specification.

Options considered:

| Option | Description | Disposition |
|---|---|---|
| **B6-G1** | **Reviewed revoke/disable + migration review report.** Inventory all `file_access_grants` where grantee user or role includes a `record_files.subject_user_id` subject on the same personal file; revoke/disable those grants under approved change control with immutable audit evidence; preserve grant rows/history where possible; block future subject-self grants. | **Approved in principle**, with safeguards in §3.1–§3.3. |
| B6-G2 | Disable runtime evaluation of subject-linked grants without DB cleanup; add code guard. | Retained as the first runtime-denial stage of B6-G1, not as a substitute for reviewed remediation. |
| B6-G3 | Migration review report only; no revoke/disable now. | Not approved as the final disposition; insufficient without runtime denial and remediation. |

### 3.1 Safeguard 1 — distinguish direct grants, role grants, and legitimate Records Officer grants

The grant review must classify each relevant grant before any disposition:

| Class | Review requirement | Disposition rule |
|---|---|---|
| Direct grants assigned to employee accounts | Identify `file_access_grants.user_id` grants held by employee/personal-file subject accounts on their own personal file or on other personal files as applicable. | Deny at runtime; revoke/disable only the specific employee-subject grant after review. |
| Role-based grants that could give employee accounts access | Identify `file_access_grants.role_id` grants where the role is held by an employee/personal-file subject and could expose that employee's own personal file. | Evaluate affected members and resources individually. Do **not** revoke an entire role's permissions merely because some employees might hold that role. |
| Grants assigned to authorised Records Officers who may legitimately manage personal files | Identify grants held by Records Officers or other authorised records personnel with a legitimate business need to manage personal files. | Preserve where independently authorised, scoped, and auditable; subject to B1/B2 workspace/capability rules. Do not revoke solely because the grant concerns a personal file. |

Any role-wide revocation requires separate, explicit evidence and approval identifying why the whole role — not just affected member/grant combinations — must be changed. The default is targeted remediation of specific grants or grantee/resource combinations.

### 3.2 Safeguard 2 — preserve historical evidence

Grant revocation/disablement must not delete grant history. The future implementation must retain, in immutable or append-only evidence:

- Original grant identity.
- Who created and who approved the grant.
- Original scope and duration.
- Revocation/disablement date.
- Reason for revocation/disablement.
- Actor responsible for the revocation/disablement.

Soft disablement/revocation is preferred over hard deletion. Any hard deletion requires a separate explicit decision and must not erase audit history needed to reconstruct the original grant and its remediation.

### 3.3 Safeguard 3 — comprehensive runtime denial

Removing the subject-self branch alone is insufficient. Future implementation must ensure `subject_user_id` cannot influence access through any of the following:

- View authorization.
- Download authorization.
- Dashboard counts.
- Search and listing queries.
- Ordinary grants.
- Exports and future endpoints.

Historical subject metadata remains intact and non-authoritative for access decisions. Runtime denial must be enforced at the authorization/evaluation layer and at every resource-resolving query endpoint so that a future route cannot reintroduce subject-self exposure by querying, filtering, or projecting by `subject_user_id`.

### 3.4 Implementation sequence

1. Add comprehensive runtime denial across the paths in §3.3.
2. Produce a reviewed grant inventory using the classifications in §3.1.
3. Preserve evidence under §3.2 for each remediation action.
4. Revoke/disable only after explicit implementation authorization, verified backup/restore readiness, approvals, and rollback plan.
5. Block new grants that would create employee personal-file self-service.

## 4. Target invariants after authorized B6 implementation

1. `subject_user_id` is never evaluated in any authentication or authorization predicate, view check, download check, query filter, grant match, dashboard count, search/listing query, export, future endpoint, or UI logic.
2. `subject_employee_ref` / external employee identifiers never authenticate or authorize RMS access.
3. No route returns personal-file metadata, count, content, versions, or download to a user solely because they are the subject.
4. Explicit ordinary grants (`file_access_grants`) never create employee personal-file self-service; subject-linked grants are denied/revoked/disabled per approved Q-B6-1 disposition using targeted, classified remediation.
5. Authorized Records Officer/System Administrator/approved records personnel access continues only through approved workspace/role/capability + classification + audit rules (B1/B2), never subject linkage.
6. Employees/personal-file subjects receive no RMS account or self-service entry point through Personal Files; admin workflows include guardrails.
7. Historical subject metadata (`subject_user_id`, `subject_name`, subject links in events/audit) is preserved as non-authoritative history; grant history and audit evidence are retained under §3.2; no personal-file records or audit evidence deleted merely because identity model changed.
8. Direct employee grants, employee-held role grants, and legitimate Records Officer grants are distinguished during review; no entire role's permissions are revoked merely because some employees hold that role.
9. Tracking, Archive, ordinary non-personal record access, and Phase 1 foundation remain unchanged except explicitly approved B1 workspace refactors.

## 5. Required implementation removals/guards (future, approval required)

- `app/security/authorization.py`: remove subject-self branch at `:84-87`; ensure personal-file path denies subject-self before grant/view_all evaluation; add subject-self prohibition in `_active_grant` evaluation for personal files; keep clearance and ordinary authorization rules for authorized users.
- `app/web/routes_main.py`: remove `personal_column/subject_column` arguments from dashboard record count call (`:102-109`) and subject-self filter from `_visible_count` (`:61-66`); dashboard must count only authorized records under approved model.
- Future records/API/search/listing/export/download endpoints and any other future endpoints: resolve canonical resource/workspace, apply B1/B2/B6 deny-by-default checks; never query, filter, project, sort, or count by "my subject_user_id".
- Admin user/role management: add eligibility/guardrail policy preventing creation/elevation of personal-file subject RMS accounts and subject-self authorizations; audit changes.
- Grant administration: block user/role grants that would create subject-self access; classify grants under §3.1; remediate specific grants or grantee/resource combinations; do not revoke an entire role merely because some employees hold that role.
- Grant remediation: preserve original grant identity, creator/approver, original scope/duration, revocation/disablement date, reason, and responsible actor under §3.2; use append-only audit/status records rather than hard deletion.
- Tests: replace TEST-1/TEST-2 with subject-denied tests; add view/download/dashboard/search/listing/export/future-endpoint no-self-exposure tests; add direct-grant vs role-grant vs Records Officer-grant review tests; add evidence-preservation and no-blanket-role-revocation tests; preserve ordinary grant and Tracking regressions.

## 6. Audit requirements (future implementation)

Audit events: `subject_self_access_denied` (where observable), `subject_linked_grant_revoked/disabled`, `grant_review_completed`, `grant_classification_recorded`, `grant_history_preserved`, `subject_metadata_mapping_recorded`, `admin_subject_account_blocked` (if guardrail implemented), and relevant `role_updated` / `user_updated` details. Include actor, timestamp, user/file IDs, reason, decision, grant classification, original grant identity, creator/approver where known, original scope/duration, revocation/disablement date, responsible actor, and correlation/request ID; no secrets or unnecessary subject content. Historical grant evidence must remain reconstructable after remediation.

## 7. Required future acceptance tests

1. Subject user with `records.view`, `records.download`, sufficient clearance, and legacy `subject_user_id` present cannot view or download own personal file.
2. Subject user cannot gain access via direct user grant or role grant on own personal file.
3. `subject_user_id` has no effect in view authorization, download authorization, dashboard counts, search/listing queries, ordinary grants, exports, or future endpoints.
4. External subject identifier fields do not authenticate/authorize.
5. Dashboard, API, search, listing, export, detail, and any future endpoint expose no "my personal file" count/record/content and do not filter or project by subject identity.
6. Authorized Records Officer/System Administrator/approved personnel still access permitted personal files via approved workspace/role/capability/clearance rules; no regression from D10 enforcement.
7. Grant review distinguishes direct employee grants, employee-held role grants, and legitimate Records Officer grants; targeted remediation occurs without blanket role-wide revocation unless separately approved.
8. Historical grant evidence retains original grant identity, creator/approver, original scope/duration, revocation/disablement date, reason, and responsible actor.
9. Non-personal department/clearance behavior and ordinary grants remain unchanged unless explicitly approved.
10. Subject-linked existing grants are reviewed and dispositioned per Q-B6-1 with immutable audit evidence.
11. Tracking (D11), Archive, Phase 1 Filing foundation, and baseline 95-test suite remain passing except explicitly approved updated tests.

## 8. Compatibility and boundary controls

- **B1:** Workspace is authority boundary; department ownership metadata never grants access; no subject-based workspace assignment.
- **B2:** Exceptional access does not become subject self-service; every protected request resolves resource/workspace and enforces expiry/scope with audit.
- **B3:** Submission lineage/outcome projection never uses subject linkage to grant personal-file access.
- **D11/T1–T7:** Tracking untouched; `can_view_document` not modified.
- **Archive:** No archive self-access via subject linkage.
- **Phase 1:** Generic Filing foundation and closed baseline unchanged.

## 9. Decision recorded for B6 freeze

| ID | Decision | Outcome |
|---|---|---|
| Q-B6-1 | Existing live grants to subject users / employee-subject accounts. | **B6-G1 approved in principle:** runtime denial first, followed by reviewed and auditable grant revocation/disablement with migration review report, audit evidence, verified backup, rollback plan, and explicit implementation authorization. No live DB change in this spec phase. |

## 10. B6 Freeze Note

Approved as B6 specification baseline on 2026-11-25 (user decision). B6-G1 is approved in principle: comprehensive runtime denial first, followed by reviewed and auditable grant remediation. No schema, migration, code, workflow, database, or grant action is authorized by this freeze.

The user-approved safeguards are retained:

1. **Distinguish direct grants from role grants:** the review must identify direct grants assigned to employee accounts, role-based grants that could give employee accounts access, and grants assigned to authorised Records Officers who may legitimately manage personal files. Do not revoke an entire role's permissions merely because some employees might hold that role; targeted remediation is the default.
2. **Preserve historical evidence:** revocation/disablement must not delete grant history. Retain original grant identity, creator and approver, original scope and duration, revocation/disablement date, reason for revocation, and responsible actor.
3. **Comprehensive runtime denial:** removing the subject-self branch alone is insufficient. `subject_user_id` must not influence access through view authorization, download authorization, dashboard counts, search/listing queries, ordinary grants, exports, or future endpoints. Historical subject metadata remains intact and non-authoritative.

At this point B1, B2, B3, and B6 are resolved at specification level. The next task is a consolidated specification and implementation-readiness review, not immediate database changes. Approval of these specifications does **not** authorize implementation; implementation requires a separate explicit decision.