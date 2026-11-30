# IRR-12 Read-Only Grant Inventory Process Specification (Design and Process Definition Only)

**Date:** 2026-11-25  
**Type:** Process specification only.  
**Status:** Accepted by project owner as the approved IRR-12 read-only grant inventory process specification on 2026-11-25. Acceptance is process-definition only. **Not inventory-execution authorization. Not grant-classification authorization. Not Stage 3 authorization.**  
**Gate status unchanged:** IRR-12 process specification accepted; inventory execution not authorized; the IRR-12 Stage 2 mechanics direction remains Stage 2-resolved only; IRR-24 Open; IRR-20 Open; B6 Closed; grant remediation blocked.

No grant inventory was executed. No actual grant record, audit row, database state, live privilege, or live trigger was inspected. No code, schema, table, column, enum, constraint, migration, grant, role, permission, user, audit implementation, or frozen design document was changed.

## 1. Controlling documents and distinction

### 1.1 Controlling requirements

| Source | Controlling content |
|---|---|
| `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md` §1 IRR-12 approval | Stage 2 design direction only: exact legacy `subject_user_id` linkage is permitted only for the deny-only retirement gate and read-only inventory; the future inventory must be reproducible, read-only, evidence-backed, and non-mutating. |
| `docs/REMAINING_GATES_RESOLUTION_PROGRAMME.md` §9 | IRR-12 closure criteria; preserved restriction that inventory execution, grant changes, backup/restore, and remediation remain separately authorized. |
| `docs/PRE_DEVELOPMENT_CHECKLIST.md` row 27 | Class C preparation and verification of the read-only grant-inventory process; this row does not execute an inventory or inspect grants. |
| `docs/IRR-12_B6_REMEDIATION_MECHANICS_REVIEW.md` Revision 2 §§5, 6, 8, 10, 14, 15.1 | Stage 1 material containing approved design directions for subject-link limits, grant classification, evidence, sequencing, and inventory acceptance requirements. It is preserved unchanged and is not overwritten by this specification. |
| `docs/B6_PERSONAL_FILE_SELF_ACCESS_RETIREMENT_SPECIFICATION.md` §§3.1, 3.2, 6 | Frozen B6 classification and evidence requirements. B6 remains Closed and is not reopened. |
| `docs/IRR-24_EVIDENCE_CONTRACT_REVISION_2.md` and its decision-resolution addendum | Artifact reference, SHA256, decision/evidence-chain linkage, unknown-value handling, and `grant_review_incomplete` compatibility requirements. |
| `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md` §1 IRR-20 protocol | Environment, backup, restore, trigger, and rollback evidence dependencies. IRR-20 remains Open. |

### 1.2 Required distinction

The B6 remediation-mechanics material defines remediation direction and grant classes. It is **not** itself the grant-inventory process specification. The latest IRR-24 decisions define how inventory evidence must connect to audit evidence. This document defines only the future read-only inventory process: collection, preservation, classification, review, and verification without changing operational data.

No existing standalone inventory-process specification was found. This is the single narrowly scoped process specification created under the current authorization.

## 2. Process scope and boundaries

In scope:

- define the future candidate record set;
- define read-only execution safeguards;
- define artifact format, hashing, metadata, and preservation;
- define classification and review fields;
- define status vocabulary and transitions;
- define exception handling;
- define IRR-24 compatibility and IRR-20 dependencies;
- define measurable acceptance criteria.

Out of scope:

- executing the inventory;
- inspecting actual grant rows;
- changing grants, users, roles, permissions, audit data, or database records;
- designing or implementing remediation;
- reopening B6;
- implementing D4/D5 exceptional-access workflow storage;
- changing Tracking, Archive, Filing, B1, B2, or B3 behavior;
- creating a new audit or inventory storage architecture.

## 3. Inventory scope and sources

### 3.1 Candidate record populations

A future inventory must cover, at minimum:

1. all rows in `file_access_grants`;
2. every personal file referenced by those grants;
3. exact legacy subject links on personal files;
4. grantee users and roles, including role membership;
5. role-derived permissions relevant to record access;
6. clearance, department-scope, and privileged role-name mechanisms that can affect personal-file access;
7. supporting audit evidence for grant creation or administrative changes where available;
8. future workspace-capability and exceptional-access sources only when those are approved and present.

The inventory must not assume that all access mechanisms are represented by `file_access_grants`.

### 3.2 Authoritative current-model sources

| Source | Fields used | Purpose |
|---|---|---|
| `file_access_grants` | `id`, `record_file_id`, `user_id`, `role_id`, `permission`, `granted_by`, `granted_at`, `expires_at`, `revoked_at`, `revoked_by` | Primary explicit grant records. |
| `record_files` | `id`, `file_number`, `title`, `is_personal`, `subject_user_id`, `subject_name`, `department_id`, `classification_id`, `status`, `created_by`, `closed_at` | Resource identity, personal-file flag, exact legacy subject linkage, scope metadata. |
| `users` | `id`, `username`, `role_id`, `department_id`, `clearance_level`, `is_active`, `deactivated_at` | Grantee/grantor identity, active state, clearance context. |
| `roles` | `id`, `name`, `is_active`, `department_scoped`, `default_clearance`, `is_system` | Role-derived access, privileged role names, default clearance. |
| `role_permissions` | `role_id`, `permission_id` | Role-to-permission relationship. |
| `permissions` | `id`, `code`, `module` | Permission codes such as `records.view`, `records.download`, `records.grant_access`, `records.view_all`. |
| `audit_logs` | `id`, `actor_user_id`, `actor_username`, `action`, `entity_type`, `entity_id`, `summary`, `changes`, `request_id`, `created_at` | Read-only supporting evidence for creator, approver, or administrative change where available. No audit writes are permitted. |

### 3.3 Future or non-authoritative sources

| Mechanism | Handling |
|---|---|
| B1 workspace/capability tables | Do not query or infer until approved workspace data exists. If unavailable, record `workspace_status = "not_available"` and do not invent identity. |
| B2/D4/D5 exceptional-access storage | Do not query or infer until approved workflow storage exists. Record as `exceptional_access_future` only if an approved source becomes available. |
| External employee references | Review metadata only. Never automatically matched to RMS accounts. |
| Filing foundation | Boundary evidence only: employees must never receive RMS access or personal-file self-service. No grant rows are inferred from Filing. |
| Tracking/Archive | Outside this grant inventory except as a preservation boundary; no Tracking/Archive data is changed or repurposed. |

### 3.4 Access-mechanism distinction

Each observation must carry `access_mechanism` with one of:

- `direct_user_grant` — `file_access_grants.user_id` grant;
- `role_grant` — `file_access_grants.role_id` grant;
- `role_permission` — permission derived from `role_permissions`;
- `clearance_or_view_all` — clearance, `records.view_all`, or privileged role-name path;
- `subject_metadata_only` — exact legacy `subject_user_id` metadata with no grant;
- `workspace_capability_future` — future approved workspace mechanism;
- `exceptional_access_future` — future approved exceptional-access mechanism;
- `other_non_grant_mechanism` — explicitly observed but not represented by grant rows;
- `unknown` — source unavailable or not determinable.

Role grants must be evaluated at individual member/file level. A role member must not be classified as exposed merely because another member is a personal-file subject.

### 3.5 Record-state handling

| State | Handling |
|---|---|
| Active | Record observed active state with grant, expiry, and revocation fields. |
| Inactive user or role | Record as observed state; do not delete or silently reinterpret the grant. |
| Expired | Capture `expires_at` and observed state; do not treat a review date as expiry. |
| Revoked | Capture `revoked_at`, `revoked_by`, and whether evidence exists elsewhere. |
| Incomplete | Mark `incomplete`; no valid classification or final decision may be derived. |
| Ambiguous | Mark `ambiguous`; fail closed for self-access and leave unresolved. |
| Conflicting | Mark `conflicting`; record both sources and do not silently repair. |
| Unavailable | Mark `unavailable`; record source and reason; do not infer values. |

## 4. Read-only execution safeguards

### 4.1 Required access mode

Future execution must use a dedicated read-only database account with no state-changing privileges.

Permitted database operations:

- `SELECT`;
- `SHOW` statements needed to capture environment and privilege evidence;
- `information_schema` reads;
- read-only transaction control statements.

Prohibited operations:

- `INSERT`, `UPDATE`, `DELETE`, `REPLACE`;
- DDL of any kind;
- trigger creation, alteration, or removal;
- migrations;
- grant or privilege changes;
- stored procedure or function calls that could write;
- temporary tables in the production database;
- any write to `audit_logs`, `file_access_grants`, users, roles, permissions, or metadata tables;
- any action that changes operational data.

### 4.2 Connection and transaction expectations

- Use a read-only connection dedicated to the inventory run.
- Start a read-only transaction where the database supports it.
- Use a consistent snapshot / repeatable-read isolation where available.
- Use deterministic ordering for every extraction query.
- Keep artifacts local to the executor; do not write to database-managed storage.
- Close the connection at completion or on stop.
- Record connection metadata without credentials or secrets.

### 4.3 Demonstrating read-only behavior

Evidence must include:

- `SHOW GRANTS FOR CURRENT_USER` and, where roles are active or inherited, effective role/privilege evidence sufficient to show no state-changing privilege is available;
- confirmation that the account has no `INSERT`, `UPDATE`, `DELETE`, DDL, `CREATE TEMPORARY TABLE`, or write-capable `EXECUTE` privilege applicable to the inventory run;
- current user and connection metadata;
- read-only transaction status and isolation evidence from read-only queries;
- MySQL version and SQL mode from read-only queries;
- Alembic revision from read-only query;
- exact extraction queries with hashes;
- pre-run and post-run local checksums of in-scope table extractions as corroborative evidence only;
- a no-write assertion log;
- stop-condition log, if any.

Read-only proof must demonstrate effective database privileges, not merely a read-only connection setting.

### 4.4 Stop conditions

Execution must stop and return without a valid artifact if:

- effective read-only privileges cannot be demonstrated, including active or inherited role privileges;
- any state-changing operation is attempted or permitted;
- the transaction cannot be established as read-only;
- a required source is unavailable;
- extraction is incomplete;
- pre/post checksums differ;
- the artifact hash cannot be verified;
- source and audit evidence are inconsistent beyond recorded unresolved exception handling;
- any other read-only guarantee fails.

A failed read-only safeguard must never be recorded as a successful inventory.

## 5. Inventory artifact

### 5.1 Proposed format

No existing project artifact format conflicts with a structured JSON-based artifact. The approved process artifact format is:

- `manifest.json` — UTF-8 JSON manifest;
- `observations.jsonl` — newline-delimited JSON, one observed fact record per line;
- `review.jsonl` — newline-delimited JSON, one reviewer conclusion per line;
- `exceptions.jsonl` — newline-delimited JSON, one unresolved exception per line;
- `checksums.json` — separate UTF-8 JSON checksum sidecar containing `manifest_sha256`; excluded from `artifact_set_sha256`.

This format was accepted with the process specification on 2026-11-25. Acceptance does not authorize inventory execution. The separation of observations, review conclusions, and exceptions is mandatory so that observed facts are never overwritten by reviewer decisions.

### 5.2 Stable identifiers

- `artifact_id` is a UUIDv4 generated once for the inventory run.
- `inventory_run_id` equals `artifact_id`.
- `observation_id` is stable within `observations.jsonl`.
- `review_id` is stable within `review.jsonl`.
- `inventory_entry_id` used by IRR-24 is the `observation_id` paired with its `review_id`.
- `classification_record_ref` used by IRR-24 is the `review_id` for the classification conclusion.

### 5.3 Manifest required fields

`manifest.json` must contain:

- `artifact_id`;
- `contract_version` — `irr24-evidence-v2` compatibility marker where applicable;
- `process_spec_version`;
- `created_at` — UTC capture timestamp;
- `environment` — application environment name;
- `database` — database name only, no credentials;
- `host_port_reference` — non-secret environment identifier;
- `mysql_version`;
- `sql_mode`;
- `alembic_revision`;
- `extraction` — query IDs, SQL text hashes, parameters, isolation mode, transaction mode;
- `source_counts` — declared table counts;
- `observed_counts` — extracted row counts;
- `completeness_status`;
- `read_only_evidence_refs`;
- `component_sha256` map for the exact non-manifest component files;
- `artifact_set_sha256`;
- `checksum_sidecar_ref` — separate checksum sidecar filename/path containing `manifest_sha256`;
- `reproducibility_info` — process version, tool versions, ordering rules, canonical hash rules;
- `preservation_location` — approved secure location;
- `status_summary`;
- `unresolved_exception_count`.

`manifest.json` must not contain `manifest_sha256`. The finalized manifest's SHA256 is recorded only in the separate checksum sidecar.

### 5.4 SHA256 procedure

1. Freeze the component set before hashing. The component set must exactly equal all non-manifest, non-sidecar files physically present in the artifact directory at freeze time. The expected minimum component files are `observations.jsonl`, `review.jsonl`, and `exceptions.jsonl`. `manifest.json` and `checksums.json` are excluded.
2. Normalize each component path before recording or hashing it: relative to the artifact root; forward slashes only; no leading `/`, drive letter, `./`, `../`, duplicate separators, or trailing slash. No Unicode normalization is performed; paths are compared as exact UTF-8 byte sequences. Path comparison and sorting are case-sensitive. For the current format, component paths are the flat filenames listed in §5.1 unless a different component set is explicitly accepted.
3. Compute SHA256 over the exact bytes of each component file. Record each value as lowercase hexadecimal in `component_sha256`, keyed by the normalized relative POSIX-style artifact path.
4. Build the canonical artifact-set input as UTF-8 bytes of lines in the form `{normalized_relative_posix_path}:{component_sha256}`, sorted ascending by path using case-sensitive UTF-8 byte order, with LF line endings and no trailing blank line.
5. Compute `artifact_set_sha256` as SHA256 over that canonical input and record it in `manifest.json`.
6. Finalize `manifest.json` after all manifest fields are set. `manifest.json` must not contain `manifest_sha256`.
7. Compute `manifest_sha256` as SHA256 over the exact bytes of the finalized `manifest.json`.
8. Write `checksums.json` as a separate sidecar containing at least `artifact_id`, `artifact_set_sha256`, `manifest_filename`, and `manifest_sha256`. The sidecar is not included in `artifact_set_sha256` and is not hashed by `manifest.json`.
9. Later evidence review must independently recompute component hashes, `artifact_set_sha256`, and `manifest_sha256`, then compare them with the manifest and sidecar values. Verification must fail if any component file is missing, modified, renamed, case-changed, or unexpectedly present; if the actual component set differs from the keys in `component_sha256`; if any component hash differs; if the canonical artifact-set input differs; or if either manifest/sidecar hash differs. IRR-24 `inventory_artifact_sha256` uses `artifact_set_sha256`.

A hash mismatch or component-set mismatch must reject the artifact and block review or IRR-24 linkage.

### 5.5 Reproducibility and preservation

Reproducibility evidence must include exact queries, query hashes, ordering, isolation settings, process version, and tool versions. Volatile timestamps and generated artifact IDs must be excluded from the canonical observation hash used for reproducibility comparison.

Preservation must use an approved secure location with restricted access, outside the database and outside version control if required by project policy. Retention period and storage path require project-owner approval; no location is invented here.

## 6. Classification and review

### 6.1 Observed facts

`observations.jsonl` records facts only:

- `observation_id`;
- `access_mechanism`;
- `source_table`;
- `source_primary_key`;
- `record_file_id`, `file_number`;
- `is_personal`;
- `subject_user_id`, `subject_link_status`;
- `grant_id` where applicable;
- `grantee_type`, `grantee_user_id`, `grantee_role_id`;
- `permission`;
- `granted_by`, `granted_at`;
- `expires_at`;
- `revoked_at`, `revoked_by`;
- `grant_state`;
- `grantee_active`, `role_active`;
- `role_permissions_observed`;
- `clearance_observed`;
- `department_observed`;
- `workspace_observed` or `not_available`;
- `creator_evidence_ref`;
- `approver_evidence_ref` or explicit unknown;
- `unknown_fields`.

Observed facts must not be altered by review conclusions.

### 6.2 Reviewer conclusions

`review.jsonl` records conclusions only:

- `review_id`;
- `observation_id`;
- `classification`;
- `proposed_disposition`;
- `review_outcome`;
- `approval_outcome`;
- `evidence_status`;
- `unresolved_questions`;
- `reviewer_user_id` / `reviewer_username`;
- `reviewed_at`;
- `classification_record_ref`;
- `decision_id` where a decision process exists.

### 6.3 Classification values

IRR-24-compatible classification values are contract-level values, not a database enum:

- `direct_subject_grant`;
- `role_grant_member_file_exposure`;
- `other_person_personal_file`;
- `legitimate_records_access`;
- `privileged_subject_self`;
- `ambiguous_unresolved`.

The inventory process may also record `not_in_scope` in `review.jsonl` as a process-only marker for observations outside grant-review scope. `not_in_scope` must not be used as an IRR-24 `classification` value or written to IRR-24 classification fields. Where an IRR-24 event has no applicable classification because the item is out of scope, use explicit `not_applicable` handling under the IRR-24 contract rather than `not_in_scope`.

Classification must distinguish direct grants, role grants, and other access mechanisms. `ambiguous_unresolved` must never be silently converted to a valid class.

### 6.4 Creation and approval evidence

- Creator evidence may be drawn from `granted_by` and read-only `audit_logs` records.
- Approver evidence must come from accepted governance evidence.
- Missing approver evidence remains unknown.
- Missing or unknown approver evidence must not be mapped to approval `not_required`.
- If approval is required and approver identity is unknown, evidence is incomplete under the IRR-24 decision-resolution addendum.
- No approver may be inferred from role name, department, or current grant state.

## 7. Status vocabulary and transitions

### 7.1 Inventory completeness

| Status | Meaning |
|---|---|
| `not_started` | No run started. |
| `extracting` | Read-only extraction in progress. |
| `extracted` | Extraction completed; not yet verified. |
| `verified` | Technical verification only: declared completeness, read-only, and hash checks passed. Does not mean grants are valid, classified, reviewed, approved, or remediated. Terminal for the extraction run only. |
| `incomplete` | Required source or extraction evidence was unavailable or the declared scope was not fully covered; no verified artifact. Terminal for the run; a new run is required. |
| `rejected` | Extraction or safeguards failed. Terminal. |

Transitions: `not_started → extracting`; `extracting → extracted | incomplete | rejected`; `extracted → verified | incomplete | rejected`.

`verified` applies only to the artifact/run. Grant validity, classification, review outcome, approval, and disposition remain separate decisions recorded elsewhere. Extraction success alone does not produce approval.

### 7.2 Grant classification

| Status | Meaning |
|---|---|
| `unclassified` | No classification conclusion recorded. |
| `classified` | Classification conclusion recorded with sufficient evidence. |
| `incomplete` | Required evidence missing or unavailable. |
| `conflict` | Contradictory evidence recorded. |

Transitions: `unclassified → classified | incomplete | conflict`. A terminal `incomplete` or `conflict` may be reopened only through a new inventory run with new evidence.

### 7.3 Review outcome

| Status | Meaning |
|---|---|
| `not_reviewed` | No review recorded. |
| `in_review` | Review in progress. |
| `review_complete` | Review concluded with sufficient evidence. Terminal. |
| `review_incomplete` | Review concluded as insufficient. Terminal until a new run. |
| `refer_for_review` | Referred to another authority. May transition after formal response. |

Transitions: `not_reviewed → in_review → review_complete | review_incomplete | refer_for_review`; `refer_for_review → review_complete | review_incomplete`.

### 7.4 Approval outcome

| Status | Meaning |
|---|---|
| `not_submitted` | No approval request recorded. |
| `pending` | Approval request submitted. |
| `approved` | Approved by the required authority. Terminal. |
| `rejected` | Rejected by the required authority. Terminal. |
| `not_required` | Accepted governance rule establishes that approval is genuinely unnecessary; never inferred from an unknown or missing approver. Terminal. |
| `withdrawn` | Request withdrawn. Terminal. |

Transitions: `not_submitted → pending → approved | rejected | withdrawn`; `not_submitted → not_required` only where an accepted governance rule establishes `approval_required = false`. An unknown approver must not be mapped to `not_required`.

### 7.5 Evidence completeness

| Status | Meaning |
|---|---|
| `complete` | All blocking evidence present; non-blocking unknowns explicit. |
| `incomplete` | One or more blocking values missing, ambiguous, or unavailable. |
| `not_applicable` | Field or event does not require evidence completeness. |
| `unknown` | Transitional unresolved state. |

Transitions: `unknown → complete | incomplete | not_applicable`.

### 7.6 Authority separation

Formal organizational authority is required for:

- IRR-08 mapping-authority decisions;
- IRR-10 exceptional-access authoriser appointments;
- any exception to the no-blanket-role-revocation rule, requiring separate explicit evidence and approval; this specification does not authorize or create a role-wide revocation pathway;
- hard-deletion approvals;
- governance decisions used as reason codes.

No appointment or authority is invented by this specification.

Technical or project-owner acceptance applies to:

- process specification acceptance;
- read-only execution evidence;
- artifact completeness and hashing;
- classification evidence sufficiency;
- IRR-24 compatibility;
- preservation suitability.

Operational grant disposition is not approved by inventory extraction or technical review.

## 8. Exception handling

| Exception | Required handling |
|---|---|
| Missing records or fields | Record `incomplete` and `unknown_fields`; no valid classification. |
| Ambiguous identities | Record unresolved exception; no automatic identity match; fail closed for self-access. |
| Duplicate or conflicting grants | Record `conflict`; retain both observations; no silent repair or disposition. |
| Unverifiable approvals | Record `approver_evidence_ref` unknown; block completion if approval is required. |
| Unavailable database source | Record source and reason; set inventory completeness `rejected` or `incomplete`; do not infer values. |
| Incomplete extraction | Reject the run; no reviewed artifact. |
| Hash or component-set mismatch | Reject the artifact; block IRR-24 linkage. |
| Failed read-only safeguards | Immediate stop; discard results; no valid artifact. |
| Source/audit evidence inconsistency | Record both sources; mark unresolved; do not silently classify as valid. |

Unresolved evidence remains unresolved. It must not be classified as valid, approved, or complete merely to finish the inventory.

## 9. IRR-24 compatibility

### 9.1 Mapping

| IRR-24 field | Inventory process source |
|---|---|
| `inventory.inventory_run_id` | `artifact_id` |
| `inventory.inventory_entry_id` | `observation_id` plus `review_id` |
| `inventory.classification_record_ref` | `review_id` for classification |
| `inventory.classification` | One of the six IRR-24-compatible classification values; process-only `not_in_scope` must not be written here. |
| `inventory.inventory_artifact_ref` | approved preservation path / artifact identifier |
| `inventory.inventory_artifact_sha256` | `artifact_set_sha256` |
| `inventory.review_status` | accepted IRR-12 review-status value |
| `inventory.approval_status` | accepted IRR-12 approval-status value |
| `inventory.reviewer_user_id` / `username` | reviewer identity in `review.jsonl` |
| `inventory.reviewed_at` | review timestamp |

### 9.2 Required compatibility behaviors

- Emit stable artifact references and hashes for every observation.
- Emit stable entry and classification references for decision linkage.
- Do not write audit events; only produce references usable by a later authorized audit-write implementation.
- Capture pre-remediation grant state as observed facts before any later remediation.
- Represent unknown and unavailable values explicitly.
- Support `grant_review_incomplete` by producing `review_incomplete` and unresolved exception evidence.
- Make inventory applicability explicit: where no inventory item applies, later audit events must record `inventory = null` with `not_applicable`, never omit required keys.

### 9.3 Remaining incompatibilities

1. The status vocabulary in Section 7 is accepted as the IRR-12 process vocabulary for this specification; IRR-24 must still map only to accepted values and may not invent statuses.
2. The bounded reason-code set and flagged values remain unresolved in the IRR-24 addendum.
3. The governance rule determining when approval is required remains unresolved.
4. Live `audit_logs.id` reference timing remains an implementation-design dependency.
5. IRR-20 environment evidence is missing.
6. Artifact format, preservation location, retention, and access controls require owner approval.

## 10. IRR-20 dependencies

### 10.1 Minimum environment evidence before inventory execution

Before a read-only inventory may be executed:

- read-only account privileges must be evidenced;
- MySQL version and SQL mode must be recorded;
- transaction isolation and read-only mode must be evidenced;
- current Alembic revision must be recorded read-only;
- source table inventory and declared scope must be recorded;
- live trigger inventory must be read-only and recorded where relevant to audit evidence;
- no backup or restore is required for a purely read-only extraction unless the project owner decides otherwise.

If any step requires state-changing access, the run must stop and return.

### 10.2 Minimum evidence before later operational remediation

Before any grant remediation:

- fresh verified backup;
- isolated restore verification with table and data parity confirmation;
- approved rollback plan;
- trigger privileges and `DEFINER` evidence;
- binary logging and `log_bin_trust_function_creators` evidence;
- existing trigger names and activation-order inventory;
- application credential privilege minimization evidence;
- replication/recovery impact assessment;
- valid/invalid write and concurrency testing under authorized test scope.

Historical M0 backup evidence is not a substitute for a fresh verified backup.

No backup, restore, database inspection, or environment verification is performed by this specification.

## 11. Acceptance criteria and required evidence

| Criterion | Evidence required |
|---|---|
| 1. Reproducible | Approved process version; exact query texts and SQL hashes; query parameters; deterministic ordering; tool versions; canonical observation hash; second-run comparison result. |
| 2. Complete within declared scope | Declared source list; source table counts; extracted counts; reconciliation explanation; zero unexplained omissions; `completeness_status = verified`. |
| 3. Read-only and non-mutating | Effective privilege evidence including active/inherited roles; read-only transaction and isolation evidence; no-write assertion log; pre/post checksum equality as corroboration; prohibited-operation log showing none. |
| 4. Traceable to authoritative sources | `source_table` and `source_primary_key` for every observation; join metadata; field-level provenance; no inferred identities. |
| 5. Hash-verifiable | Component SHA256 values; exact component-set equality evidence; canonical `artifact_set_sha256`; finalized `manifest_sha256` in separate `checksums.json` sidecar; independent recomputation result; missing/extra/modified-file failure evidence; no mismatch. |
| 6. Explicit missing/conflicting evidence | Populated `unknown_fields`; exception register; `incomplete` or `conflict` statuses where applicable; no silent repair. |
| 7. Facts distinguished from decisions | Separate `observations.jsonl` and `review.jsonl`; observation hash; reviewer identity and timestamp only in review file. |
| 8. IRR-24 compatible | Mapping evidence for artifact reference, hash, run/entry IDs, classification ref, status values, and unresolved evidence; no audit writes. |
| 9. Suitable for controlled review and approval | Status transitions observed; reviewer and approver identity evidence; extraction success not treated as approval; authority class recorded. |
| 10. Preserved for later verification | Approved preservation location; access-control evidence; retention record; manifest and artifact hashes; copy-verification evidence. |

## 12. Decisions accepted with this process specification and decisions still outstanding

Accepted with the project-owner acceptance of this process specification:

1. The JSON manifest/JSONL artifact format and separate `checksums.json` sidecar in §5.1.
2. The Section 7 status vocabulary and transitions for this inventory process.
3. The canonical `artifact_set_sha256` procedure, manifest-hash sidecar separation, component-set equality check, and verification failure rules in §5.4.

Still requiring separate project-owner, organizational, or dependency resolution:

1. Approved preservation location, access controls, and retention period.
2. Formal organizational authority and appointments for governance approvals; no appointments are inferred.
3. Rule determining when `approval_required = true`.
4. Final acceptance of the IRR-24 reason-code vocabulary and flagged values.
5. Whether a fresh backup is required before a purely read-only inventory execution.
6. Future inclusion rules for approved B1 workspace-capability and B2 exceptional-access sources.

Acceptance of this process specification does not resolve these outstanding items and does not authorize inventory execution or remediation.

## 13. Confirmation

No actual inventory was executed. No grant records were inspected. No database, backup, restore, environment verification, audit write, code change, schema change, migration, role, permission, user, or grant change occurred.

The project owner accepted this process specification on 2026-11-25 as the approved IRR-12 read-only grant inventory process specification. That acceptance is limited to process definition only. The IRR-12 Stage 2 mechanics direction remains Stage 2-resolved only; inventory execution, grant classification, and remediation remain separately unauthorized. IRR-24 remains Open. IRR-20 remains Open. B6 remains Closed. This acceptance does not close broader IRR-12 execution/readiness work, does not accept IRR-24, and does not authorize execution or remediation.
