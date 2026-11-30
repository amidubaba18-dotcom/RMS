# IRR-16 Departmental Outcome Projection Security Contract Review (Revision 2 — Stage 1 — Not Approved)

**Status:** Revision 2 Stage 1 documentation-only review produced for user review. IRR-16 remains **Open**. This is **not** Stage 2 approval, **not** implementation authorization, and **not** migration authorization.  
**Type:** Documentation-only review. **No code, model, route, permission, seed, test, schema, Alembic migration, database inspection, database write, grant inspection or change, workflow change, frozen-specification change, backup, or restore was performed.**  
**Date:** 2026-11-25  
**Revision:** 2 — focused corrections define the default “own submission” predicate, tighten response-field representations, strengthen source-owned versus Central Records attachment boundaries, require one authorised result set across every output, and strengthen lineage/cross-user isolation. Revision 1 boundaries are otherwise preserved.  
**Source gate:** `docs/CONSOLIDATED_IMPLEMENTATION_READINESS_REVIEW.md` §5 IRR-16; `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md` §5 deferred gate; `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md` §10.  
**Controlling sources:** `docs/B3_SUBMISSION_RESUBMISSION_LINEAGE_SPECIFICATION.md` §10; `docs/FILING_DECISIONS_REGISTER.md` D3, D6, D9, D12, D14; `docs/D1-D14_IMPLEMENTATION_RECONCILIATION_ADDENDUM.md`; `docs/B1_B2_B3_B6_TECHNICAL_SPECIFICATION_RESOLUTION_PACKAGE.md` §5; `docs/IRR-07_WORKSPACE_CAPABILITIES_RESOLUTION.md` capability `dept.submission.view_own`; `docs/IRR-11_B3_SUBMISSION_LINEAGE_AND_CUSTODY_CONTRACT_REVIEW.md` Revision 4.  
**Boundaries preserved:** IRR-12 and IRR-24 remain separate; IRR-07 through IRR-12 remain Stage 2-resolved design directions only; Stage 3 implementation remains unauthorized.

## 1. Scope and documentation-only boundary

IRR-16 concerns the security contract for the departmental outcome projection. It answers:

1. what an authorized departmental submitter may see about their own submissions;
2. what must remain hidden about Central Records;
3. how search, identifiers, counts, errors, attachments, status messages, events, reports, lineage, and cross-user relationships must prevent indirect disclosure;
4. what remains unresolved for Stage 2 policy decision or Stage 3 verification.

This review does not implement, query, or alter the application or database. It does not decide exact schema, SQL, route code, test code, or permission seeds. It does not merge the projection contract with B6 subject-self retirement (IRR-12), grant-evidence preservation (IRR-24), exceptional-access authorisation (IRR-10), or any other gate.

Revision 2 remains a Stage 1 review. It records focused corrections for user review; it does not approve them and does not close IRR-16.

## 2. Settled authority and visibility boundary

### 2.1 Controlling rules

The following are already settled and are not reopened:

- B1 workspace isolation and D9 single active Central Records workspace.
- D3 resubmission creates a new submission and reference; the prior terminal submission remains immutable.
- D6 physical custody is recorded through submission fields and immutable custody events; receipt does not transfer ownership.
- D12 originating/owning department metadata never grants access and must not create reciprocal access.
- D14 `withdrawn_before_receipt` is terminal and auditable, with custody-sufficiency constraints.
- B3 §10 permits only a departmental workspace-scoped outcome projection and prohibits CR workspace/content/queue access and CR click-through by default.
- IRR-07 defines `dept.submission.view_own` for viewing status/acknowledgement/projection for own submissions.
- IRR-11 Revision 4 established `prior_submission_id` as the canonical parent-child lineage edge and preserved the departmental no-click-through boundary.

### 2.2 Core security rule

Before any projection, list, detail, search, autocomplete, filter, sort, facet, pagination total, dashboard count, badge, export, report, event, timeline, attachment, lineage, resubmission, error, or denied-access response is rendered, the system must:

1. resolve the canonical submission/resource and its source workspace;
2. deny if the resource is unknown, unresolved, workspace-ambiguous, or outside the authorized departmental source workspace;
3. verify the actor has the applicable workspace capability, including `dept.submission.view_own` where relevant;
4. verify the submission satisfies the default “own submission” predicate in §3.1;
5. derive the output from the same authorised submission set defined in §5.0;
6. project only approved allowlisted fields in an approved safe representation;
7. deny CR navigation, content, queues, result click-through, cross-user exposure, and all non-allowlisted data;
8. write security/audit evidence for denied attempts without writing those denials into business submission-event history;
9. fail closed where any required actor, workspace, resource, lineage, or authorization relationship is unresolved.

This applies the B2 “resolve canonical resource/workspace before authorization” rule to the outcome projection itself without merging B2 exceptional access into submission visibility.

## 3. What departmental submitters may see

For submissions they are authorized for, the approved B3 §10.1 projection is limited to the categories below. The table records safe representation limits for Stage 2 review; an allowed category does **not** authorise every underlying database field.

| Allowed category | Allowed content and safe representation limit |
|---|---|
| Submission identity | `submission_ref` may be displayed as approved metadata. It must not expose internal CR identifiers or become a lookup key for CR records. Its exact display representation is unresolved. |
| Source workspace | Only an approved source-workspace representation may be displayed. It must not expose unnecessary internal workspace identifiers or navigation. Its exact display representation is unresolved. |
| Submission activity | Submitted actor and time are limited to the authorised submission’s recorded submitting identity and timestamp. The actor display must not resolve into an unrelated user profile or CR-staff directory. |
| Status | Current status and terminal status may be displayed using only approved B3/D3/D6/D14 vocabulary. Exact user-facing status text remains an unresolved representation question. |
| Decision | Decision outcome, reason, decision actor, and decision time may be displayed. Decision actor information must use only an explicitly approved display representation; it must not expose internal CR account IDs, profiles, workspace navigation, or unrelated staff information. The approved representation is unresolved. |
| Withdrawal | Withdrawal reason, initiating user, authorising actor where required, and timestamp may be displayed under D14. Any custody-resolution evidence reference must be non-navigational metadata only, never a direct access path to internal evidence. Its exact display representation is unresolved. |
| Timeline | Submission events scoped to that authorised submission may be displayed. The exact event display set and text remain unresolved. Security-denial events must not be presented as submission business history. |
| Lineage summary | Parent ID/ref, resubmission number, and chain root ID/ref may be displayed only where each displayed element independently satisfies the approved visibility predicate. Lineage must not expose another user’s submission or a CR result. Exact display representation is unresolved. |

### 3.1 Default “own submission” predicate

The default visibility rule for Stage 2 review requires **all** of the following:

1. the submission belongs to the authenticated actor’s authorised departmental source workspace;
2. the actor is the recorded submitting actor for that submission;
3. the actor holds the required workspace-scoped capability, including `dept.submission.view_own`;
4. the canonical submission identity and workspace association are unambiguous and valid.

Explicit limitations:

- Membership of the same department does **not** automatically grant visibility.
- Holding a departmental role does **not** automatically grant visibility to another person’s submissions.
- `records.view_all`, privileged role names, originating department metadata, subject identity, and Central Records authority cannot substitute for the approved predicate.
- Delegated or shared departmental submission visibility requires a separate explicit governance decision. This review does not invent a delegation mechanism.
- Any unresolved actor or workspace relationship fails closed.
- For resubmissions, a new submission must satisfy its own visibility predicate. A user who can view one submission does **not** automatically gain visibility to every parent or child in its lineage.

### 3.2 Unresolved display-representation questions

The following questions are not settled by controlling documents and are not decided by this review:

1. What exact display representation is approved for `submission_ref` and source workspace?
2. What exact display representation is approved for submitted actor and decision actor, especially for decision actor identity?
3. What exact status, decision, withdrawal, and timeline text is approved for departmental display?
4. What exact non-navigational representation is approved for custody-resolution evidence references?
5. What exact lineage summary representation is approved, and how are independently authorised parent/root elements labelled without implying access?

These are policy/representation questions for Stage 2 decision or explicitly scoped Stage 3 verification. They must not be filled by assumption.

## 4. What must remain hidden from departmental submitters

The following are prohibited exposure under B3 §10.2 and must not appear directly or indirectly in the departmental outcome projection:

- Central Records workspace navigation, list/query access, queues, or record/document detail access.
- CR record or document content, versions, attachments, issuance details, or internal filing artifacts.
- CR-held copies or attachments created, stored, or linked within Central Records.
- Internal CR identifiers embedded in submission, result, lineage, attachment, or evidence references.
- Custody location detail beyond the submission’s own recorded custody events.
- Internal CR workflow queues or CR-only workflow state.
- Internal CR account IDs, profiles, workspace navigation, or unrelated staff information through decision or withdrawal actor display.
- Cross-workspace report joins that reveal CR-only records through originating, lineage, result, or attachment metadata.
- CR result file/document click-through by default.
- Any ability to review, accept, reject, return, or cancel CR-side workflow decisions.
- Another user’s submission disclosed through lineage, shared departmental role, or cross-user query.
- Other departments’ submissions or workspace data.
- Non-allowlisted internal notes, internal actor detail, identifiers, or status values.
- Any CR result reference treated as a navigable link, lookup key, or authorization to underlying records.

A result reference may be displayed only if separately approved as read-only, non-navigational metadata. Showing such a reference must not grant access, resolve through departmental routes, or enable lookup of the CR object.

## 5. Indirect-disclosure control contract

The following controls are Stage 1 proposed security directions for review. They are not approved or implemented by this document.

### 5.0 One authorised result set for every output

Every departmental projection output must derive from the same authorised submission set defined by §3.1 and §2.2. This applies to:

- lists and detail pages;
- search results and autocomplete;
- filters, sorting, facets, and pagination totals;
- dashboard counts and badges;
- exports and downloadable reports;
- event and timeline APIs;
- attachment lists and downloads;
- lineage and resubmission summaries;
- error responses and denied-access behaviour.

No output may calculate, filter, count, rank, paginate, export, or reveal information from an unfiltered cross-workspace result set. No output may disclose whether an inaccessible submission or CR resource exists. Denied, not-found, and inaccessible targets must not be distinguishable in a way that reveals existence, workspace placement, status, or CR linkage.

### 5.1 Search and listing

- Search and list queries must be scoped by the authorised source workspace and the exact §3.1 “own submission” predicate before any CR-related join or projection.
- Autocomplete, filters, sorting, facets, and pagination totals must use the same authorised result set as the base query.
- No global submission search, CR queue search, or cross-workspace result set may be exposed through the departmental projection.
- Unknown, unresolved, deleted, or workspace-ambiguous resource IDs must deny or be omitted uniformly.
- Search must not reveal that a CR submission/resource exists but is inaccessible.

### 5.2 Identifiers and references

- `submission_ref` and allowed lineage references may appear only as allowlisted metadata.
- Submission references must not expose internal CR identifiers or become lookup keys for CR records.
- CR result file IDs, document IDs, attachment IDs, filing references, or internal queue identifiers must be hidden by default.
- If a result reference is separately approved for display, it must be rendered as non-clickable, non-navigational text, must not resolve through departmental routes, and must not become an API lookup key.
- Identifier enumeration must not distinguish between “not found,” “not yours,” and “CR-only” in a way that reveals existence or workspace placement.

### 5.3 Counts and aggregates

- Counts, badges, dashboard summaries, facet totals, and pagination totals must include only submissions authorized under the same projection predicate as lists and details.
- No CR queue count, CR result count, cross-workspace count, attachment count derived from CR-held content, or facet count may be exposed.
- Aggregate counts must not be derived after an unfiltered join to CR-only data.
- Empty, denied, and not-found result sets must not produce count differences that reveal CR data.
- Exports and reports must use the same count and filter basis as the authorised result set.

### 5.4 Errors and denied access

- Errors must be uniform and must not reveal CR existence, status, location, actor, result identity, or internal identifier.
- Unauthorized access attempts must deny without exposing whether the target exists in CR or belongs to another user.
- Security denials must be recorded in the appropriate security/audit mechanism, not as `resubmission_blocked` or other submission business events authored by unauthorized users.
- If required security/audit evidence cannot be written, sensitive projection access must fail closed.

### 5.5 Attachments and versions

A strict distinction must be maintained:

- **Source-owned attachments:** attachments submitted by the department from the authorised departmental source workspace.
- **CR-held copies or attachments:** copies or attachments created, stored, linked, versioned, or issued within Central Records.

Only source-owned attachments that are independently authorised under departmental workspace rules may be exposed. CR-held copies or attachments must never be exposed through the outcome projection.

Attachment filenames, identifiers, versions, timestamps, counts, previews, download links, and storage URLs must not reveal CR-held content or the existence of inaccessible CR resources. An attachment reference must never become a route or API path into Central Records.

Source-owned content references used in a resubmission must be revalidated under IRR-11 rules; they must not become CR access paths or expose a CR-held copy.

### 5.6 Status messages and timeline events

- Status messages must use only the approved B3/D3/D6/D14 status and decision vocabulary.
- Internal CR workflow states, queue transitions, assignment details, and non-allowlisted notes must not appear in departmental status text.
- Withdrawal status may show the approved D14 content, but must not fabricate receipt or expose unresolved custody detail beyond the submission’s own recorded events.
- Decision actor display must use only an explicitly approved representation and must not expose internal CR account IDs, profiles, workspace navigation, or unrelated staff information.
- Timeline events must be scoped to the submission, must independently satisfy the visibility predicate, and must not include unrelated CR workflow, other-workspace events, cross-user events, or security-denial business events.
- Terminal-status distinctions must be preserved without exposing CR-only records or navigational result references.

### 5.7 Event APIs, audit, and reports

- Reports and event APIs must derive from the same authorised submission set and filter by workspace/resource authorization before rendering, not after.
- No report may join departmental submissions to CR records in a way that reveals CR-only fields.
- Audit/event access must be separately authorized; audit visibility must not become a back door to CR workflow records.
- Security-denial evidence must remain separate from submission business history under IRR-11/IRR-10 audit boundaries.
- Exports and downloadable reports must not contain more fields, rows, counts, or identifiers than the authorised interactive projection.

### 5.8 Lineage and resubmission

- `prior_submission_id` remains the canonical lineage relationship under IRR-11 Revision 4.
- Lineage integrity does not confer visibility.
- Each parent, child, and displayed lineage summary element must independently satisfy the approved §3.1 visibility predicate.
- A lineage chain must not disclose another user’s submission merely because it is linked to an authorised submission.
- Conflicting, unresolved, or cross-workspace lineage evidence fails closed.
- No CR result, filing record, document, or attachment becomes accessible through lineage.
- Prior receipt, custody, acknowledgement, decision, and CR result facts must never be carried forward as current truth in a resubmission projection.
- This section preserves IRR-11 Revision 4 as Stage 2-resolved and does not reopen its decisions.

## 6. Open IRR-16 verification items

These are proposed Stage 1 verification items only. The Revision 2 corrections are reflected in the existing items; no new item was added because the corrections do not create a genuinely distinct verification area.

| ID | Issue | Acceptance requirement |
|---|---|---|
| IRR-16-A | Default “own submission” predicate requires exact enforcement. | Verify all four §3.1 conditions, including authenticated actor identity, authorised departmental source workspace, recorded submitting actor, `dept.submission.view_own`, and unambiguous canonical identity/workspace association. Verify same-department membership, departmental role, `records.view_all`, privileged role names, originating metadata, subject identity, and CR authority do not substitute. Verify unresolved relationships fail closed. |
| IRR-16-B | Field allowlist and safe representation are not settled. | Verify that only §3 allowlisted categories are rendered and that each uses an approved safe representation. Verify no allowed category exposes every underlying field, internal CR identifier, CR account ID, profile, navigation path, or unrelated staff information. Resolve the §3.2 display-representation questions before approving response shapes. |
| IRR-16-C | CR result reference display policy requires confirmation. | Verify default hidden or non-navigational treatment. Verify any separately approved result reference is non-clickable, non-resolvable through departmental routes, not an API lookup key, and not authorization to the CR object. |
| IRR-16-D | Query predicates and common authorised result set require exact definition. | Verify canonical resource resolution, workspace pre-filtering, exact §3.1 predicate, and no-CR-join rules. Verify lists, detail, search, autocomplete, filters, sorting, facets, pagination totals, exports, reports, events, timelines, attachments, lineage, errors, and denials all derive from the same authorised result set. |
| IRR-16-E | Count and aggregate side channels require concrete control. | Verify dashboard counts, badges, facet totals, pagination totals, export counts, and attachment counts use only the authorised result set. Verify no CR-derived or cross-workspace count is exposed. |
| IRR-16-F | Identifier and error ambiguity requires uniform behavior. | Verify uniform not-found/denied/inaccessible responses. Verify no existence, status, workspace placement, CR linkage, or internal identifier is disclosed through identifiers or errors. |
| IRR-16-G | Attachment boundary requires exact enforcement. | Verify only independently authorised source-owned attachments are exposed. Verify CR-held copies, versions, previews, filenames, identifiers, timestamps, counts, download links, storage URLs, and filing-link targets do not reveal CR content or inaccessible CR resources and never become routes/APIs into CR. |
| IRR-16-H | Status and event message allowlist requires exact definition. | Verify only approved B3/D3/D6/D14 vocabulary is displayed. Verify no internal CR workflow state, queue transition, assignment detail, non-allowlisted note, cross-user event, or security-denial business event appears. Verify decision actor display uses only an approved representation. |
| IRR-16-I | Audit/event API authorization requires exact control. | Verify filters and authorization are applied before rendering, exports match the interactive authorised set, denial logging uses security/audit evidence rather than business history, and fail-closed behavior applies when required evidence cannot be written. |
| IRR-16-J | Cross-workspace report joins require verification. | Verify no report, event API, originating metadata, lineage metadata, result metadata, or attachment metadata reveals CR-only records or CR-held content. |
| IRR-16-K | Regression coverage requires definition and execution in an authorized phase. | Define and later verify tests for the default predicate, all §5.0 outputs, safe field representations, search, IDs, counts, errors, attachments, status text, reports, event APIs, lineage, cross-user isolation, CR denial, Tracking, Archive, and Phase 1. |

Implementation-time verification remains separate from Stage 2 design approval. Approval of this contract would not approve any query, route, field value, export definition, migration, schema change, or test execution.

## 7. Dependencies without merging gates

| Gate | Boundary |
|---|---|
| IRR-11 | Revision 4 remains Stage 2-resolved. It settles canonical lineage and preservation principles but leaves the exact outcome allowlist in IRR-11-I for later verification. IRR-16 does not reopen IRR-11. |
| IRR-12 | Stage 2-resolved B6 subject-self retirement only. Its no-subject-based projection rule supports, but does not resolve, IRR-16. |
| IRR-24 | Open grant-evidence preservation gate. It is unrelated to departmental outcome visibility and is not merged here. |
| IRR-10 | Stage 2-resolved exceptional-access authorisation direction only. B2 canonical resolution principles apply, but D4/D5 workflow is not implemented by IRR-16. |
| IRR-08 | Mapping-authority designation remains outstanding and does not grant submission visibility. |
| E-07-5 | Seed/role reconciliation remains open and separately authorized. |
| B1/D9/D12 | Workspace isolation, single CR workspace, and non-access metadata rules remain controlling. |
| Tracking/Archive/Phase 1 | No change is made or authorized. |

## 8. Classification of report content and next action

### 8.1 Settled security directions preserved by this review

These are controlling directions already settled by approved sources:

- B3 §10 allowlist and CR non-exposure rules.
- B1 workspace isolation and D9 single active CR workspace.
- D3/D6/D14 lineage, custody, status, withdrawal, and display requirements.
- IRR-07 `dept.submission.view_own`.
- IRR-11 Revision 4 canonical lineage and no-click-through boundary.
- No CR workspace, content, queue, result click-through, or CR-side workflow authority through departmental outcome projection.
- No merging with IRR-12, IRR-24, IRR-10, or other gates.

### 8.2 Proposed security directions requiring Stage 2 decision

Revision 2 proposes the following for Stage 2 review:

- the default §3.1 “own submission” predicate;
- the §3 response-field safe representation limits;
- the §5.0 common authorised result set rule;
- the strengthened attachment, identifier, count, error, status, event API, report, lineage, and cross-user controls;
- the updated verification register in §6.

None is approved by this document.

### 8.3 Remaining policy questions

The §3.2 display-representation questions and any delegation/shared-visibility mechanism remain separate policy questions. Delegated or shared visibility requires an explicit governance decision; this review does not invent one.

### 8.4 Exact next action

1. Preserve this Revision 2 document unchanged unless a focused correction is requested.
2. The user may consider a Stage 2 decision on the proposed security contract. Such a decision must state whether the §3.1 predicate, §3 safe representation limits, §5.0 common authorised result set rule, and §5 controls are approved as design direction only.
3. Any remaining §3.2 representation question must be resolved by a separate decision or explicitly deferred to authorized Stage 3 verification.
4. Stage 3 must separately authorize any exact query, field value, route, event, report, export, test, schema, or permission work.
5. IRR-16 remains open until a Stage 2 decision is recorded.

## 9. Stage 3 remains unauthorized

This document does not authorize implementation, code changes, model or route changes, permission or seed changes, test changes or test execution, database inspection or writes, schema changes, DDL, Alembic migrations, workflow changes, or frozen-specification changes.

IRR-16 remains **Open**. IRR-24 remains open. IRR-07 through IRR-12 remain Stage 2-resolved only. Stage 3 implementation authorization remains separate and has not been granted.

## 10. Evidence limitations

- This review used documentation only; no live routes, database rows, query plans, test results, event APIs, or attachment storage were inspected.
- The exact current implementation state cannot be established from this review.
- Exact “own submission” semantics, response-field representations, query predicates, attachment handling, count behavior, error behavior, route behavior, and report behavior require separately authorized verification.
- No conclusion is made about whether the current application already prevents indirect disclosure through search, identifiers, counts, errors, attachments, status messages, reports, event APIs, lineage, or cross-user relationships.
