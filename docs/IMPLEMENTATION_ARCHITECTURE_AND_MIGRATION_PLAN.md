# Filing Implementation Architecture and Migration Plan (Draft for Approval)

**Status:** Draft planning document — **NO implementation, NO SQLAlchemy model changes, NO Alembic migrations, NO database changes, NO Tracking redesign**.  
**Date:** 2026-11-23  
**Baseline:** `records_db_v2` Alembic `c00f654dfeb0` (head), 33 live tables, `pytest -q -p no:warnings` = **89 passed**. Project is **not a Git repository**.  
**Inputs:** `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3 (frozen design baseline for compatibility inspection), `docs/EXISTING_SYSTEM_COMPATIBILITY_ADDENDUM.md`, `docs/WORKFLOW_SPEC.md` (draft), `docs/PHASE1_REPORT.md`.

## 1. Purpose and decision boundary

This plan converts the approved **strategic compatibility direction** (C1–C5) into a concrete, reviewable implementation architecture and migration sequence. It is intentionally detailed enough for approval review, but it is **not** an authorization to modify code or databases.

### Strategic direction recommended for approval (user-stated)
- **C1-A:** Evolve existing `record_files`.
- **C2-A:** Evolve existing `record_documents`.
- **C3-A:** Compatibility mapping and phased taxonomy transition.
- **C4-A:** Preserve existing references; add Filing numbering compatibly.
- **C5-A:** Preserve existing Tracking and Archive relationships.
- Retire employee self-access to Personal Files.
- Establish Git, verified backup, and test baselines before implementation.

### Explicitly not approved by this plan
- D1–D14 and Tracking T1–T7 decisions.
- SQLAlchemy model edits, Alembic migrations, DB modifications, data migration execution.
- Filing feature implementation / UI rollout / permission rollout.
- Any Tracking redesign or behavior change.

## 2. Non-negotiable constraints

1. **Preserve identity/history anchors:** existing `record_files.id`, `record_documents.id`, `document_versions`, `document_filing_links`, `archive_transfers/retrievals/disposals`, Tracking tables/refs/history, audit/login/session history, and `records_db` legacy source remain intact.
2. **No parallel authoritative Records system:** no duplicate “old records” + “new filing records” authority. Filing capabilities are built by evolving existing Records anchors.
3. **No employee RMS access:** employees never get RMS accounts or self-service, including Personal Files. `subject_user_id` may remain only as non-access subject metadata if approved; it must never grant access.
4. **Workspace isolation:** Central Records and departmental workspaces remain strictly isolated; submission is the only controlled boundary; service-layer authorization is primary, DB constraints defense-in-depth.
5. **Additive-first migrations:** no destructive drops/renames in initial Filing migration. MySQL DDL auto-commits; rollback is restore-from-verified-backup.
6. **Tracking protected:** no changes to Tracking table semantics, movement/receipt immutability, reference behavior, or filing-link meaning without separate approved Tracking decision.

## 3. Pre-implementation safeguards (must complete before any code change)

| Step | Action | Evidence to capture | Blocker if missing |
|---|---|---|---|
| S1 | Create Git repository in project root; add `.gitignore` excluding `.env`, secrets, cert private keys as appropriate, DB dumps/backups containing sensitive data, local venv/cache/temp artifacts | `git init`, initial commit hash | Yes |
| S2 | Record baseline commit of current working application/docs/tests | commit id, tree clean status | Yes |
| S3 | Create verified backup of `records_db_v2`; restore to isolated throwaway DB and smoke-check | backup file, checksum/size, restore command/log, restored table count/Alembic | Yes |
| S4 | Record execution baseline | Alembic `c00f654dfeb0`, 33 tables, `pytest -q -p no:warnings` = 89 passed, Python/venv used | Yes |
| S5 | Confirm no live DB used for destructive tests; use `records_test`/`records_web_test`/throwaway restore DB only | test DB names/config | Yes |

## 4. Target architecture (existing-system evolution)

### 4.1 Identity anchor strategy

| Domain object | Existing anchor | Filing target | Strategy |
|---|---|---|---|
| File/container | `record_files.id` / `record_files.file_number` | Filing file / volume container | **Evolve in place**; add workspace/type/category/location/current-volume/Filing lifecycle fields; keep PK and existing relationships. |
| Document | `record_documents.id` | Filing record document | **Evolve in place**; add workspace/volume/folio/custody/electronic-copy fields; preserve versions/current_version. |
| Version/binary history | `document_versions`, `stored_files` | Document versions / electronic evidence | **Preserve**; Filing attachments reconciled to avoid parallel authority. |
| Tracking bridge | `document_filing_links` | Tracking-to-filing link | **Preserve** exactly; same target IDs. |
| Archive chain | `archive_transfers/retrievals/disposals` | Archive history | **Preserve**; `record_file_id` remains valid. |
| Categories | `record_categories` | Workspace file categories/types | **Transitional mapping**; old table retained read-compatible until explicit deprecation. |

### 4.2 Proposed module boundaries

- `app/models/records.py` - evolved existing record/category/document/version/event/grant models; careful additive fields only.
- `app/models/filing.py` (new, additive) - new Filing-only tables: workspaces, workspace assignments/events, file types/categories (new workspace-aware), physical locations, volumes, folio events, document attachments (if approved), location movements, issuances/issuance events, submissions/items/events, exceptional access, prefix registry/sequences.
- `app/services/filing/*` (new) - transaction-safe filing workflows: workspace authz, file create, volume/folio allocation, location movement, issuance lifecycle, submission acceptance/custody resolution, reference allocation.
- `app/security/authorization.py` - extend with workspace capability checks; **remove personal-file self-access path**; keep Tracking/legacy behavior intact where required.
- `app/web/routes_filing.py` / templates - new Filing UI, isolated by workspace capability; no employee access.
- `app/services/audit.py` and append-only trigger patterns - reused for immutable Filing events.

## 5. Table-by-table evolution plan

### 5.1 Existing tables evolved in place (C1/C2/C3/C4/C5)

#### `record_files` (anchor, evolve in place)
**Keep/preserve:** `id`, `file_number`, existing FKs, `title`, `description`, dates, retention, `created_by`, `row_version`, `record_documents`/events/grants/archive relationships. Existing rows remain valid.

**Add (additive, staged):**
- `workspace_id` INT NULL initially, then backfilled, then NN + FK `filing_workspaces.id`.
- `file_reference` VARCHAR(120) NULL/UK candidate for canonical Filing reference; initial backfill from `file_number` (or approved mapping) preserving immutability.
- `file_type_id` INT NULL -> mapped/backfilled -> NN + composite FK to workspace-aware file type.
- `filing_category_id` INT NULL/new FK (or mapped replacement strategy) to workspace-aware file category; do not silently repurpose old global `record_categories` semantics.
- `physical_location_id` INT NULL + FK `physical_locations.id,workspace_id` composite when workspace introduced.
- `current_volume_id` INT NULL with circular FK added after `file_volumes` exists.
- Filing lifecycle fields/timestamps/CHECKs per approved v2.5.3 rules, mapped from existing `status/closed_at/disposal_due_date` where compatible.
- `owning_department_id` compatibility: existing `department_id` preserved; map to Filing metadata rule per approval (D12 affects semantics).

**Compatibility/deprecation handling:**
- `file_number`: keep column, unique, immutable; treat as legacy/permanent reference. If `file_reference` becomes canonical, backfill `file_reference=file_number` where safe and unique; no renumbering.
- `physical_location` string: retain temporarily for legacy display/backfill source; new writes use `physical_location_id`; deprecate only after backfill verification.
- `subject_user_id`: **remove access-grant semantics**; keep column only as historical/metadata reference if approved, or migrate to non-RMS subject reference fields. No RMS self-access path.
- `category_id` (old): keep FK until mapping complete; introduce new workspace category FK; dual-read compatibility during transition.

#### `record_documents` (anchor, evolve in place)
**Keep/preserve:** `id`, `record_file_id`, `title`, `document_date`, `document_type_id`, `description`, `status`, `current_version_id`, `created_by`, timestamps, row_version, versions, filing links.

**Add (additive, staged):**
- `workspace_id` INT NULL -> backfilled from owning file -> NN.
- `volume_id` INT NULL -> backfilled only where a verified volume assignment can be established; otherwise remain NULL until explicitly assigned through approved Filing workflow. Do **not** fabricate volume placement. NN/composite FK tightening occurs only after approved backfill/assignment rules are satisfied.
- Folio fields: `folio_state`, `folio_start`, `folio_end`, `folio_assigned_at`, `folio_assigned_by_user_id` with CHECKs per v2.5.3.
- `has_electronic_copy`, `attachment_count`, custody/scan metadata as approved.
- `record_classification_id`/inheritance rule only if approved; avoid conflicting with file classification.

**Compatibility:** preserve existing document identity, versions, and filing links. Existing documents must retain verified existing filing information where available. Where folio/volume assignment is unknown or not verified, set/keep an explicit **awaiting foliation / unassigned** state (no fabricated folio numbers, no arbitrary "Volume 1" assumption). Any default used for newly created Filing records is separate from historical-data backfill.

#### `record_categories` (legacy compatibility, transitional)
**Keep:** table and rows for existing data integrity and old FKs during transition.
**Change:** no destructive removal. Add mapping metadata/table if needed (e.g., `legacy_record_category_mappings` or columns on new taxonomy) to map old category -> workspace/file_type/file_category.
**End state:** Filing workspace taxonomy authoritative; `record_categories` becomes legacy/read-only or deprecated after approved migration and verification.

#### `reference_formats` / `number_sequences` (preserve)
**Keep:** existing tracking/record_file/archive formats and allocator behavior. No changes to tracking/archive numbering.
**Additive:** new Filing prefix registry/sequences tables; Filing allocator service separate. Existing `record_files.file_number` preserved.

#### `document_filing_links`, `archive_transfers/retrievals/disposals` (preserve anchors)
**Keep:** all IDs/FKs/UKs/CHECKs/behavior. No PK remap. Any new Filing submission/result linkage is additive and separate from existing tracking filing link unless explicitly approved.

### 5.2 New tables (additive)

Implement v2.5.3 Filing tables as additive schema, with names adjusted only where unavoidable for collision avoidance; prefer preserving v2.5.3 names when no live conflict exists.

| New table | Purpose | Collision | Notes |
|---|---|---|---|
| `filing_workspaces` | CR/departmental workspace boundary | none | seed exactly one active CR workspace by D9 decision |
| `workspace_access_assignments` | mutable current capability row | none | includes `uq_workspace_access_id_workspace_user` for event composite FK |
| `workspace_access_assignment_events` | immutable assignment history | none | composite FK to assignment id/workspace/user |
| `file_types` | workspace file types | none | workspace-scoped |
| `file_categories` | workspace categories | none | do not confuse with legacy `record_categories` |
| `physical_locations` | controlled locations | name ok; semantic overlap with `record_files.physical_location` string | backfill/mapping required |
| `file_volumes` | volume management | none | circular FK with `record_files.current_volume_id` added post-create |
| `folio_assignment_events` | immutable folio history | none | volume-move aware per v2.5.3 |
| `record_document_attachments` | attachment metadata | reconcile with `document_versions` | must not create parallel authoritative version system; define rule before DDL |
| `file_location_movements` | immutable file movement history | none | updates `record_files.physical_location_id` in same tx |
| `file_issuances` | issuance state | none | separate from location movement |
| `file_issuance_events` | immutable issuance history | none |  |
| `file_submissions` | controlled submission to CR | none | no CR browse/access granted |
| `file_submission_items` | submission items | none |  |
| `file_submission_events` | immutable submission events | none |  |
| `exceptional_access_grants` | narrow SA/technical exceptional access | none | no self-authorize, time-bound, audited |
| `file_reference_prefix_registry` | global prefix ownership | none | additive alongside existing reference_formats |
| `file_reference_sequences` | Filing ref allocation | none | additive; no tracking/archive impact |

## 6. Data mapping / backfill strategy (draft, execute only after approval)

| Existing data | Target | Rule | Risk control |
|---|---|---|---|
| `record_files.file_number` | `record_files.file_number` (+ optional `file_reference`) | Preserve exactly; immutable; no renumbering. Backfill canonical reference only by approved lossless rule. | uniqueness check, before/after counts, checksum/report |
| `record_files.physical_location` text | `physical_locations` + `record_files.physical_location_id` | Parse/map into controlled locations per workspace; keep original text until verified. Unknowns go to reviewed staging mapping, not silent discard. | manual review report; no delete old text initially |
| `record_files.category_id` -> legacy `record_categories` | workspace `file_type_id`/`filing_category_id` | Deterministic mapping table approved before migration; Personal Files root mapped carefully. | dry-run mapping report; unresolved rows block cutover |
| `record_files.is_personal` + `subject_name/subject_user_id` | Filing personal-file metadata | Preserve historical subject metadata; remove self-access semantics; replace `subject_user_id` access use with non-access subject reference model as approved. | auth regression tests; no employee access |
| `record_files.department_id` | workspace ownership / metadata | Map to departmental workspace or CR ownership rule approved by D9/D12/C1 mapping. Existing CR-like records require explicit mapping. | mapping review; no silent cross-workspace moves |
| `record_documents` existing rows | Filing document fields | **Proposed backfill (not verified existing data):** backfill `workspace_id` from owning file where unambiguous. Create/assign volume only when an approved, verifiable rule exists; otherwise leave volume/folio unassigned. Preserve any verified existing filing/folio information; for unknown/unverified foliation, use explicit awaiting-foliation/unassigned state. **Never fabricate folio numbers or assign arbitrary Volume 1.** | per-file tx batches; counts, FK validation, and before/after reconciliation report |
| `document_versions` | unchanged | Preserve all versions and current_version pointers. | checksum/count by document |
| `document_filing_links` | unchanged | Preserve all rows; validate FK targets post-migration. | before/after counts |
| `archive_transfers/retrievals/disposals` | unchanged | Preserve all rows; validate record_file anchor. | before/after counts |
| existing users/roles/permissions | RBAC + workspace assignments | No employee accounts created. Review existing accounts for policy compliance; retire self-access grants/paths. | security review report |

## 7. Authorization and security migration plan

1. **Inventory current access paths:** `authorization.can_view_record_file`, dashboard personal-file filter, `FileAccessGrant`, role permissions `records.view_all`, admin user management, any routes exposing personal files.
2. **Retire employee self-access:** remove `subject_user_id == user.id` personal-file access path; remove dashboard subject-self visibility logic; review grants where user is subject-employee. Do not create employee self-service routes.
3. **Introduce workspace capability checks (additive):** new Filing authorization service checks active workspace assignment, capability, classification/clearance where applicable, and resource-workspace ownership. No cross-workspace search/list/detail/download.
4. **Exceptional access:** implement only approved narrow model; no self-authorisation; time-bound; audited; never routine.
5. **Tests required before rollout:** IDOR/cross-workspace negative tests, CR isolation, departmental isolation, submission-only boundary, no-employee-access regression, personal-file staff-only access, exceptional access audit.

## 8. Migration sequencing (draft; execute only on approved backup copy)

### Phase M0 - Safeguards and baseline
- S1-S5 complete. No schema changes.

### Phase M1 - Additive reference/workspace foundations
- Create `filing_workspaces`, workspace assignment tables/events, physical locations, file types/categories (new), prefix registry/sequences, exceptional access grants.
- Seed exactly one active CR workspace only if D9 approved.
- Add append-only triggers for immutable event tables.

### Phase M2 - Evolve anchors additively
- Add nullable Filing columns to `record_files` and `record_documents`.
- Create `file_volumes`; add `record_files.current_volume_id` circular FK after both exist.
- Add indexes/UKs/CHECKs in safe stages (add nullable -> backfill -> validate -> tighten).

### Phase M3 - Backfill and compatibility mapping
- Backfill workspace ownership, file references, physical location IDs, type/category mappings, and only verifiable document/file placement data.
- **Historical data rule:** preserve verified existing filing information. Do not fabricate folios, do not assign arbitrary Volume 1, and do not silently convert unknowns into normal assigned state. Unknown/unverified foliation remains explicitly awaiting foliation/unassigned until reviewed/assigned through approved workflow.
- Validate counts, FK integrity, uniqueness, unresolved mapping reports, and before/after reconciliation for every affected anchor table.

### Phase M4 - Filing workflow tables
- Create folio events, attachments (reconciled), location movements, issuances/events, submissions/items/events.
- Add required composite FKs/UKs/CHECKs per v2.5.3 and compatibility addendum.

### Phase M5 - Application/service rollout (code, after approval)
- Implement services/authorization/routes in slices. Keep existing Tracking/archive/admin behavior passing.
- Retire personal-file self-access path with tests.

### Phase M6 - Verification and readiness review
- Run backup-copy migration, full pytest, concurrency/security/regression suites. Produce readiness report; **do not claim migration readiness before evidence**.

## 9. Testing and acceptance gates

| Gate | Minimum evidence |
|---|---|
| Baseline preserved | 89 existing tests pass before and after additive changes; Alembic head reconciled |
| Migration integrity | backup-copy upgrade succeeds; FK/UK/CK validated; table/row counts reconciled; no orphaned anchors |
| Tracking regression | all tracking/legacy import/filing-link tests pass; movement/receipt append-only intact |
| Archive regression | archive transfer/retrieval/disposal FK chains intact; counts unchanged |
| Backfill integrity | every existing `record_files`/`record_documents`/version/link/archive row accounted for; no fabricated folios; unknown foliation remains explicit awaiting-foliation/unassigned; before/after reconciliation report reviewed |
| Security transition | employee self-access removed across authorization, dashboard/route guards, grants, and tests; no-employee-access and personal-file staff-only rules verified by negative tests |
| Filing workflows | folio/reference concurrency, submission lifecycle/custody rules, issuance/loss/recovery, location movement atomicity, immutable events |
| Rollback | restore-from-backup procedure documented and drill-verified on throwaway DB |

## 10. Risks and controls

| Risk | Impact | Control |
|---|---|---|
| `record_files`/`record_documents` in-place evolution breaks FKs or semantics | High | additive-only staged migration; preserve PKs; backup-copy dry run; full FK/count validation |
| Personal-file policy change breaks legitimate records operations | High | explicit role/capability mapping, audit review, staged auth change, negative/positive tests |
| Category/taxonomy dual authority | Medium/high | approved mapping table, single authoritative target, deprecation gate |
| Reference collisions or renumbering | High | preserve existing refs immutable; additive registry; uniqueness checks; no renumbering |
| Tracking regression via shared models/lookups | High | no Tracking table changes; run tracking/legacy tests every slice; dependency inventory |
| MySQL DDL auto-commit partial migration | Medium/high | small staged migrations, backup restore rollback, pre/post validation scripts |

## 11. Open approvals required before implementation

- **Strategic compatibility:** explicit approval of C1-A, C2-A, C3-A, C4-A, C5-A as written, including “evolve in place, no parallel authoritative system”.
- **Personal-file policy transition:** explicit approval for retiring employee self-access and handling `subject_user_id`/grants/metadata.
- **Pre-implementation safeguards:** approve Git+backup+baseline sequence.
- **Filing decisions D1–D14:** pending.
- **Tracking decisions T1–T7:** pending, separate.
- **Migration plan approval:** this document must be reviewed and explicitly approved before any model/Alembic/DB/code work.

## 12. Cross-document consistency check (pre-approval checkpoint)

| Check | Result | Evidence / note |
|---|---|---|
| C1–C5 described consistently | **Pass** | Design package defines Filing target; compatibility addendum recommends C1-A..C5-A; this plan adopts same strategic direction and “no parallel authoritative system”. |
| Existing FK dependencies preserved | **Pass by plan** | Plan preserves `record_files.id`, `record_documents.id`, `document_versions`, `document_filing_links`, and `archive_transfers/retrievals/disposals` anchors; no PK/ID remap; additive evolution only. Requires backup-copy DDL/FK verification before execution. |
| D1–D14 and T1–T7 clearly unresolved | **Pass** | All three docs state D1–D14 pending explicit approval; T1–T7 separate pending Tracking decisions; no approval implied. |
| M0 safeguards mandatory before any implementation | **Pass** | §3/S1-S5 and M0 mark safeguards as blockers before any code/schema/DB work. |
| No migration steps quietly assume unapproved decisions | **Pass with explicit guard** | D9-gated CR seeding is marked “only if D9 approved”; D12 mapping called out; document backfill now marked proposed and prohibits fabricated folios/arbitrary Volume 1. Any D1-D14/T1-T7-dependent behavior must remain blocked until approved. |
| Plan distinguishes proposed backfills from verified existing data | **Pass (after this correction)** | §5.1/§6/M3/§9 now distinguish verified existing filing information from proposed backfill and require explicit awaiting-foliation/unassigned handling for unknowns. |

## 13. Recommendation

Approve the strategic compatibility direction and safeguards, then review this plan as the implementation/migration blueprint. After explicit approval, begin with **M0 safeguards** and a **read-only dependency inventory** for C1-A/C2-A anchor evolution. Do not start coding or migrations before approval.