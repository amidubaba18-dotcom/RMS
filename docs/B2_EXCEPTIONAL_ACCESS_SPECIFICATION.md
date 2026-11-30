# B2 — Exceptional Access Enforcement Specification (Draft)

**Status:** Draft specification resolution — **documentation only**. **Not implementation authorization. Not migration authorization. No code, schema, migration, test, or database changes made.**  
**Date:** 2026-11-25  
**Phase:** B2 specification resolution (after Phase 1 closure; B1 baseline approved for freeze).  
**Frozen baselines unchanged:** `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3; `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`; `docs/IMPLEMENTATION_ARCHITECTURE_AND_MIGRATION_PLAN.md`; closed Phase 1 Filing foundation baseline.  
**Related baselines/references (read-only):** `docs/FILING_DECISIONS_REGISTER.md` D4, D5, D10, D12; `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md`; `docs/B1_B2_B3_B6_TECHNICAL_SPECIFICATION_RESOLUTION_PACKAGE.md` §4.  
**Scope:** Filing exceptional-access authorization, enforcement, expiry, and audit specification only. No Tracking redesign (D11/T1–T7). No B3/B6 implementation.

## 1. Purpose

Define a precise, enforceable D4/D5 model for exceptional access that is time-bound, narrowly scoped, independently authorized, audited on every attempt, and **never** routine workspace access. This spec resolves B2 at documentation level; it does not authorize implementation.

## 2. D4/D5 non-negotiables (preserved)

| Source | Rule |
|---|---|
| D4 | Exceptional access authorized by formally designated Governance/Security Officer or Records Head, as appropriate to resource and governance structure. Requester never approves own request. System Administrator never self-authorizes exceptional access. Authoriser independent and appropriately authorized. If designated authoriser unavailable/conflicted, explicitly designated alternate authority approves. Approval specifies justification, target workspace/resource, permitted actions, duration, and authoriser. Approval does not grant general workspace access or override Central Records/departmental isolation. Every request, approval, rejection, access event, and revocation is auditable. |
| D5 | Time-bound, narrowly scoped, minimum necessary. Default max **4 hours** per approval; no open-ended/indefinite grants; extension requires fresh approval under D4; auto-expire at approved end; early revocation supported/audited. Resource scope is specifically identified file/document/case; whole-workspace access prohibited by default; multiple resources require explicit justification and identification. Actions: metadata/content view default; download requires separate explicit justification and approval; edit/delete/classification change/ownership transfer/user management/permission management prohibited; bulk export prohibited. Audit records requester, authoriser, justification, resource scope, permitted actions, start, expiry, actual access events, revocation. Enforce scope and expiry on every access request, not only at login. Never becomes general workspace access or overrides isolation. |

## 3. Current-state evidence and boundary

| Area | Current state | Evidence | B2 constraint |
|---|---|---|---|
| Ordinary grants | `file_access_grants` supports user/role, `view/download/manage`, expiry, revocation; authorization checks active grant. | `app/models/records.py`; `app/security/authorization.py`; `tests/test_authorization.py` | **Do not auto-repurpose** `file_access_grants` as D4/D5 exceptional grants. They lack D4 workflow, 4-hour max, resource-type scope model, download-separate approval, extension lineage, per-request event contract, conflict/alternate handling, and bulk/whole-workspace prohibitions. |
| Permissions/roles | `records.grant_access`, `records.download`, `reports.export`, `admin.*` exist in seed/role mappings. | `app/services/seed.py` | Ordinary RBAC permissions must not bypass D4/D5. Any future mapping/split requires explicit implementation approval. |
| Routes | No dedicated records/document download/export web routes currently present; authorization helpers exist. | `app/web/*`, `app/security/authorization.py` | B2 must cover future/latent protected endpoints: deny by default before endpoint exists. |
| B1 dependency | Workspace is primary boundary; `workspace_id` resolves resource scope. | `docs/B1_WORKSPACE_OWNERSHIP_SPECIFICATION.md` | Exceptional access is scoped to resolved resource + workspace; never workspace-wide routine access. |

## 4. Core B2 model

### 4.1 Separate exceptional-access path

Exceptional access is a **separate additive authorization path** from ordinary workspace assignment/capability and ordinary `file_access_grants`. It is evaluated only after ordinary access is denied, or by an explicit exceptional-access flow, and it can only grant the specific approved action on the specific approved resource(s) during the approved window.

**Rule:** No existing ordinary grant, RBAC permission, admin role, or System Administrator technical role implies D4/D5 exceptional access.

### 4.2 Canonical resource identification

Every exceptional-access request/grant and every protected endpoint decision must resolve a canonical resource:

| Field | Description |
|---|---|
| `resource_type` | Controlled enum; initial Filing scope: `record_file`, `record_document`, `record_document_attachment`, `file_submission` as applicable. `case`/other types only if/when a canonical entity exists and is approved. |
| `resource_id` | Canonical BIGINT/string identifier of the resolved entity. |
| `resource_workspace_id` | Workspace resolved from the canonical entity at approval time and revalidated on every request. |
| `resource_locator_snapshot` | Immutable display/reference snapshot (e.g., file reference, document title/id, version ref) captured for audit; not authorization authority. |
| `resource_version_ref` (optional, by type) | For content/download, specific version/ref when applicable; prevents scope drift. |

**Resolution rules:**
- Deny by default if resource type is unknown, unsupported, unresolved, deleted/inaccessible to resolver, or workspace cannot be resolved.
- No endpoint may authorize by raw URL ID alone. Resolve object -> canonical record -> workspace -> authorization decision.
- Document/download/preview resolves attachment/version/document to `record_document` to `record_file` to workspace.
- Export resolves to an explicit set of approved resource IDs; dataset/workspace-wide export requests are denied under exceptional access.

### 4.3 Deny-by-default per-request enforcement

```text
DENY by default
1. Authenticate session/user; reject inactive/locked/expired session.
2. Resolve requested canonical resource(s) and workspace(s).
3. Evaluate ordinary workspace/capability/classification access.
4. If ordinary access allows: ALLOW under normal rules (no exceptional grant needed).
5. Else evaluate exceptional grant:
   a. find active grant for grantee + resource + action;
   b. verify request/approval integrity: independent authoriser, not SA self-authorized;
   c. verify time window: now >= starts_at and now < ends_at; not revoked;
   d. verify workspace/resource exact match; no whole-workspace;
   e. verify action exact match and not prohibited;
   f. verify download has separate download approval/justification;
   g. verify classification/clearance policy (see §7);
   h. verify no bulk export / no prohibited mutation;
6. Write immutable access-attempt event (allow/deny + reason) before returning sensitive content.
7. ALLOW only the specific approved action; otherwise DENY.
```

**Per-request rule:** Checks run on every request. Mid-session expiry/revocation takes effect on next request. Login-time caching is forbidden for exceptional-access authorization.

## 5. Who can approve (D4)

| Role/actor | May request | May approve | Notes |
|---|---|---|---|
| Designated Governance/Security Officer | Yes, if not approving own request | Yes, for resources within designated authority | Independent of request. |
| Designated Records Head | Yes, if not approving own request | Yes, for resources within designated authority | Independent of request. |
| Explicitly designated alternate authority | Yes, if not approving own request | Yes, only when primary unavailable/conflicted and alternate authority is explicitly designated | Must record unavailability/conflict reason. |
| System Administrator | May submit technical request only through same workflow | **No. Never self-authorize.** | May administer technical config only; cannot bypass D4/D5. |
| Requester | Yes | **No. Never approve own request.** | Includes same user by id and equivalent identity. |
| Any user with conflict of interest | May be blocked from approving | No | Conflict must be recorded and alternate used. |

**Approval record must capture:** requester, authoriser, alternate authoriser (if any) + reason, justification, target workspace, specific resource(s), permitted actions, start, end/duration, decision timestamp, approval reference. Rejection records same required context plus rejection reason.

## 6. What can be granted (D5)

### 6.1 Allowed actions (explicitly approved only)

| Action | Default | Conditions |
|---|---|---|
| `view_metadata` | Allowed when approved | Resource-scoped; audited per request. |
| `view_content` | Allowed when approved | Resource-scoped; audited per request; classification/clearance enforced. |
| `download_copy` | **Not default** | Requires separate explicit justification and download approval flag/reason; resource-scoped; audited; no bulk export. |

### 6.2 Prohibited actions (never granted by D4/D5 exceptional access)

- Edit/update/delete record content or metadata.
- Change classification.
- Transfer ownership/workspace assignment.
- Manage users/roles/permissions/workspace assignments.
- Approve own request or self-authorize SA access.
- Bulk export / workspace-wide export / unscoped export.
- Whole-workspace access by default (initial scope: prohibited).
- Any action outside approved resource/action/time window.

### 6.3 Resource scope rules

- Grant must identify specific resource(s) and resolved workspace(s).
- Multiple resources require explicit justification and enumeration/identified set; no wildcard workspace scope.
- Resource scope is validated at approval and revalidated at request time against canonical workspace/resource resolution.
- If B1 inactive-workspace rules apply, exceptional access to inactive-workspace historical records is allowed only where explicitly authorized by approved governance policy and still time-bound/resource-scoped/audited; routine operational access remains denied.

## 7. Time, expiry, revocation, and extension

| Rule | Specification |
|---|---|
| Default maximum | **4 hours** per approval (`ends_at <= starts_at + 4 hours`). Stricter duration allowed. |
| Open-ended | Prohibited. `ends_at` required. |
| Start/end | `starts_at` required; `ends_at` required; `ends_at > starts_at`. |
| Auto-expiry | Effective on every request when `now >= ends_at`. Background status update may exist but is not authoritative. |
| Early revocation | Supported; requires authorized revoker identity and reason; effective next request. |
| Extension | **Fresh D4 approval required.** Creates new request/grant lineage (`extension_of_grant_id` or equivalent lineage). Never mutate old `ends_at` forward. |
| Mid-session | Active app session does not extend exceptional access; next protected request denied after expiry/revocation. |

## 8. Classification/clearance and conflict handling

| Topic | Rule | Recommendation/status |
|---|---|---|
| Classification/clearance | Exceptional grant does not silently override classification/clearance. | **Q-B2-1 recommendation: deny if clearance insufficient.** Any clearance override requires separate security-policy decision and explicit approved workflow; not part of D4/D5 baseline. |
| Conflict of interest | Authoriser cannot approve if requester, same identity, direct subject/conflict, or otherwise conflicted by policy. | Record conflict reason; route to explicitly designated alternate authority. |
| Unavailable authoriser | Use explicitly designated alternate authority. | Record unavailability reason and alternate identity. |
| SA boundary | SA may support technical operations only under approved config/admin scope; cannot self-authorize, cannot bypass per-request checks. | Audit all admin/config actions. |

## 9. Audit and evidence requirements

### 9.1 Minimum audit events

`request_created`, `request_rejected`, `request_approved`, `grant_created`, `grant_activated` (if used), `grant_denied`, `grant_extended`, `grant_revoked`, `grant_expired`, `access_attempt_allowed`, `access_attempt_denied`, `download_approved`, `download_denied`.

### 9.2 Minimum audit fields

| Field group | Required fields |
|---|---|
| Actor/decision | requester_user_id, authoriser_user_id, alternate_authoriser_user_id/null, revoker_user_id/null, actor_user_id, conflict/unavailability reason where applicable. |
| Target/scope | target_workspace_id, resource_type, resource_id, resource_locator_snapshot, resource_set summary/count for multi-resource approvals. |
| Action/time | requested/permitted actions, download_approved flag/reason, starts_at, ends_at, duration_minutes, decision_at, event_at, revoked_at/expiry_at. |
| Request context | justification, decision reason/result code, request_id/correlation id, IP, user agent, endpoint/action attempted. |
| Integrity | immutable event record; no silent overwrite; correction by explicit audited event. |

**Rule:** Every allow/deny decision for an exceptional-access attempt emits an audit event. Missing audit write for a sensitive allow path is a failure condition; implementation must define safe failure behavior (default deny unless explicitly approved otherwise).

## 10. Proposed additive data model (future, approval required)

| Entity | Purpose | Key constraints (proposal) |
|---|---|---|
| `exceptional_access_requests` | Workflow request/decision record. | requester != authoriser; SA cannot be authoriser for own/SA-self request; justification required; explicit resource scope required. |
| `exceptional_access_grants` | Enforceable grant. | FK to request; grantee; workspace; starts_at/ends_at required; `ends_at <= starts_at + 4h`; no open-ended; revoked fields; extension lineage; no self-authorization. |
| `exceptional_access_grant_resources` | Exact resource scope rows. | FK grant; resource_type/id/workspace/ref snapshot; unique per grant/resource/action scope as needed. |
| `exceptional_access_grant_actions` | Explicit action rows/flags. | Only allowed action codes representable; download requires approval metadata. |
| `exceptional_access_events` | Immutable audit/event log. | Append-only; actor/timestamp/reason/result; request/grant/resource linkage. |

**Not selected:** auto-conversion/reuse of `file_access_grants` rows as D4/D5 grants.

## 11. Compatibility and Q-B2-2 recommendation

| Existing element | Disposition | Recommendation |
|---|---|---|
| `file_access_grants` | Ordinary legacy/explicit record grant mechanism; not D4/D5. | **Q-B2-2 recommendation:** retain as separate ordinary grant mechanism for now; do not auto-repurpose, auto-migrate, or silently expand. Any phase-out, read-only restriction, or mapping is a later explicitly approved implementation decision with migration/review plan. |
| `records.grant_access` permission | RBAC permission for ordinary grant workflows. | Do not treat as D4/D5 approval authority. If retained, scope it to ordinary grants only in a future approved change. |
| Existing authorization tests | Cover ordinary grant behavior. | Preserve unless a separately approved change is authorized; add separate D4/D5 tests. |

## 12. Required future acceptance tests (before implementation signoff)

1. Requester cannot approve own request; SA cannot self-authorize; alternate authoriser required/recorded for conflict/unavailability.
2. Max 4-hour duration enforced; no open-ended; extension is fresh D4 approval + new lineage; old grant immutable.
3. Per-request enforcement: expired/revoked mid-session denies next request.
4. Exact resource/workspace match required; wrong resource denied; whole-workspace denied; unknown/unresolved resource denied.
5. Download denied without separate download approval/justification; allowed only when approved.
6. Edit/delete/classification/ownership/user/permission/bulk export denied.
7. Classification/clearance enforced per approved policy (deny by default recommendation).
8. Every allow/deny emits immutable audit event with required fields.
9. Ordinary `file_access_grants` behavior unchanged unless separately approved.
10. Tracking/Archive/Phase 1 baseline unaffected.

## 13. Decision points for approval

| ID | Decision needed | Recommendation | Notes |
|---|---|---|---|
| Q-B2-1 | Classification/clearance override? | **Recommend deny by default.** | No override in D4/D5 baseline; separate policy decision required for any exception. |
| Q-B2-2 | Future of ordinary `file_access_grants`? | **Recommend retain as separate ordinary mechanism for now; no auto-repurpose/migration.** | Revisit only with explicit implementation/migration/review plan. |

## 14. B2 freeze recommendation

Freeze B2 after Q-B2-1 and Q-B2-2 are explicitly decided/accepted. This document is **documentation-only**; it does not authorize schema, migration, code, or workflow implementation. After B2 freeze, proceed to **B3 — submission and resubmission lineage** specification only.
## 15. B2 Freeze Note

Approved as B2 specification baseline on 2026-11-25 (user decision). Q-B2-1 accepted: insufficient clearance denies even with exceptional approval; any clearance override requires a separate security-policy decision. Q-B2-2 accepted: file_access_grants remain a separate ordinary mechanism with no automatic conversion/migration/repurposing. Implementation safeguards retained: (1) audit-failure fail-closed for sensitive exceptional access; (2) resolve actual resource and workspace before authorization; URL/record ID guessing is never sufficient; (3) check grant validity on every protected request so an open session does not keep expired exceptional access alive. Documentation-only; no implementation authorized.
