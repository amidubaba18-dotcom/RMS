# IRR-06 Status-Mapping Evidence Report (Read-Only Inspection)

**Status:** Evidence report reviewed and closed on 2026-11-25. IRR-06-P is **approved with amendment — mapping direction only; not a completed status-conversion decision**.  
**Type:** Documentation-only and read-only inspection. **Not implementation authorization. Not migration authorization. No code, model, test, Alembic migration, database record, schema, or frozen-specification change made.**  
**Date:** 2026-11-25  
**Source decision record:** `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md`  
**Scope:** Read-only inspection of `record_files.status` values and row counts, status-related application services and queries, Archive/disposal dependencies, existing tests and constraints, and whether `active` and `open` have genuinely equivalent operational meanings.

## 1. Executive conclusion

IRR-06-P cannot be approved from the available evidence.

The live `records_db_v2` database contains **zero `record_files` rows** and zero rows in the dependent record-document, event, grant, archive-transfer, archive-retrieval, and archive-disposal tables. There are therefore **no affected row counts to reconcile today**, but there is also no row-level operational evidence proving that current `active` means the same thing as target `open`.

The current schema and target Filing design use materially different lifecycle semantics:

| Area | Current `records_db_v2` | Frozen Filing target |
|---|---|---|
| `record_files.status` | `VARCHAR(20)`, default `active`, values `active, closed, archived, pending_disposal, disposed` | `ENUM('open','closed','transferred','archived','disposed')`, default `open` |
| Opening timestamp | `opening_date DATE`, NOT NULL | `opened_at DATETIME(6)`, NOT NULL |
| Closed timestamp | `closed_at DATETIME(6)`, nullable, no status-date CHECK in current schema | `closed_at` required for every non-`open` state, governed by `ck_record_files_status_dates` |
| `pending_disposal` | Present and explicitly allowed | Absent |
| `transferred` | Absent | Present |
| Lifecycle services | None found in application routes/services | Service transaction/event/transition rules required by design |

**Outcome:** the conservative mapping direction was reviewed and approved with amendment as a direction only. `pending_disposal` remains separately preserved, and the actual status conversion is not an approved technical decision. Do not update records, constraints, models, migrations, or frozen specifications.

## 2. Read-only inspection basis

Read-only `SELECT` queries were executed against:

- live database `records_db_v2`, using configured application read credentials;
- legacy database `records_db`, using configured legacy read credentials.

No `INSERT`, `UPDATE`, `DELETE`, `ALTER`, `CREATE`, `DROP`, Alembic operation, backup restore, or test-suite execution was performed. Test and application files were read only.

## 3. Actual status values and row counts

### 3.1 Live `records_db_v2.record_files`

The grouped query `SELECT status, COUNT(*) ... GROUP BY status` returned **no rows**, and the total count returned **0**.

| Status value | Actual row count |
|---|---:|
| `active` | 0 |
| `closed` | 0 |
| `archived` | 0 |
| `pending_disposal` | 0 |
| `disposed` | 0 |
| **Total** | **0** |

The five listed values are the current CHECK-allowed values; the zero counts are derived from the confirmed total of zero rows plus the live CHECK definition.

### 3.2 Dependent table row counts

| Table | Row count | Relationship / relevance |
|---|---:|---|
| `record_files` | 0 | Status-bearing table. |
| `record_documents` | 0 | FK to `record_files.id`. |
| `record_file_events` | 0 | FK to `record_files.id`; contains lifecycle/disposal event types in its CHECK. |
| `file_access_grants` | 0 | FK to `record_files.id`. |
| `archive_transfers` | 0 | FK to `record_files.id`; independent archive status lifecycle. |
| `archive_retrievals` | 0 | FK to `record_files.id` and `archive_transfers.id`. |
| `archive_disposals` | 0 | FK to `archive_transfers.id`. |

Joined breakdowns by `record_files.status` for archive transfers, archive disposals, retrievals, and record-file events were all empty.

### 3.3 Legacy `records_db`

The legacy database has no `record_files` table. Its tables are:

`audit_logs`, `classifications`, `departments`, `document_movements`, `document_types`, `documents`, `roles`, `users`.

The only legacy status column found was:

| Table | Column | Definition |
|---|---|---|
| `documents` | `status` | `enum('registered','in_transit','pending_action','acknowledged','completed','archived')`, default `registered` |

Legacy row counts:

| Item | Count |
|---|---:|
| `documents` total | 5 |
| `documents.status = 'registered'` | 5 |
| `document_movements` total | 10 |

These are Tracking/document-movement statuses, not `record_files` lifecycle statuses. They are **not** evidence that `active` and `open` are equivalent.

## 4. Existing constraints and column definitions

### 4.1 Live database facts

| Item | Evidence |
|---|---|
| MySQL version | `8.0.46` |
| Storage engine | `InnoDB` for `record_files`, `record_documents`, `record_file_events`, `file_access_grants`, `archive_transfers`, `archive_retrievals`, `archive_disposals` |
| Collation | `utf8mb4_unicode_ci` for the inspected tables |
| `record_files.id` | `bigint`, NOT NULL, `auto_increment` |
| `record_files.status` | `varchar(20)`, NOT NULL, default `'active'` |
| `archive_transfers.status` | `varchar(20)`, NOT NULL, default `'in_archive'` |
| `archive_disposals.decision` | `varchar(20)`, NOT NULL |
| `record_file_events.event_type` | `varchar(40)`, NOT NULL |

Live CHECK clauses, normalized from `information_schema`:

| Table | Constraint | Clause |
|---|---|---|
| `record_files` | `ck_record_files_status` | `status IN ('active','closed','archived','pending_disposal','disposed')` |
| `record_files` | `ck_record_files_retention_non_negative` | `retention_period_months IS NULL OR retention_period_months >= 0` |
| `archive_transfers` | `ck_archive_transfers_status` | `status IN ('in_archive','on_loan','returned_to_active','disposed')` |
| `archive_transfers` | `ck_archive_transfers_retention_non_negative` | `retention_period_months >= 0` |

The live initial migration `alembic/versions/d1cccf6aed89_initial_schema.py` matches these definitions: `status` is `String(20)` with server default `'active'`, CHECK `status IN ('active','closed','archived','pending_disposal','disposed')`, index `ix_record_files_status`, nullable `closed_at`, nullable retention fields, and NOT NULL `opening_date DATE`.

### 4.2 FK dependencies on `record_files`

The following live FKs reference `record_files.id` and must remain intact:

| Table | Constraint | Column |
|---|---|---|
| `archive_retrievals` | `fk_archive_retrievals_record_file_id_record_files` | `record_file_id` |
| `archive_transfers` | `fk_archive_transfers_record_file_id_record_files` | `record_file_id` |
| `file_access_grants` | `fk_file_access_grants_record_file_id_record_files` | `record_file_id` |
| `record_documents` | `fk_record_documents_record_file_id_record_files` | `record_file_id` |
| `record_file_events` | `fk_record_file_events_record_file_id_record_files` | `record_file_id` |

All inspected `record_file_id` columns are `bigint`, consistent with `record_files.id`. Any future status work must also observe the IRR-05-P exact-key verification amendment.

## 5. Application services, queries, tests, and dependencies

### 5.1 Application services and queries

Read-only inspection found **no application route or service that creates, updates, transitions, or filters by `record_files.status`**.

Relevant findings:

- `app/models/records.py` defines `RecordFile.status`, the CHECK, default `active`, index, `opening_date DATE`, `closed_at DATETIME(6)`, and retention/disposal fields.
- `app/web/routes_main.py` dashboard counting uses `RecordFile` but applies clearance, department scope, and personal/subject predicates only; it does not filter or interpret `status`.
- `app/services/legacy_import.py` imports Tracking documents and document movements; it does not create `RecordFile` rows.
- `app/services/seed.py` seeds permissions and a default retention setting, but contains no record-file lifecycle service.
- No Filing submission, resubmission, volume, folio, custody, or issuance implementation exists in the current application.

Therefore there is **no runtime behavior evidence** that `active` currently means “open for filing” or that `pending_disposal` has a tested transition rule.

### 5.2 Existing tests

- `tests/test_schema.py` asserts that `record_files` exists but does not assert status values or status lifecycle constraints.
- `tests/test_authorization.py` constructs a `RecordFile` without specifying `status`, relying on the server default `active`.
- No test found exercises `closed`, `archived`, `pending_disposal`, `disposed`, status transitions, or status-date relationships.

### 5.3 Archive and disposal dependencies

Model-level dependencies found:

- `ArchiveTransfer.status` values: `in_archive`, `on_loan`, `returned_to_active`, `disposed`.
- `ArchiveDisposal.decision` values: `eligible`, `approved`, `rejected`, `executed`.
- `ArchiveRetrieval` tracks retrieval and return of transferred files.
- `RecordFileEvent.event_type` includes `archived`, `retrieved`, `returned`, `disposal_eligible`, and `disposed`.

Current archive/disposal tables contain zero rows, but any future mapping must avoid conflating:

1. `record_files.status` lifecycle state;
2. `archive_transfers.status` physical/archive state;
3. `archive_disposals.decision` disposal governance state;
4. immutable `record_file_events` history.

No current workflow code links these states, so compatibility cannot be demonstrated behaviorally.

## 6. Frozen Filing design comparison

The frozen `docs/FILING_TECHNICAL_DESIGN_PACKAGE.md` v2.5.3 defines target `record_files.status` as:

`ENUM('open','closed','transferred','archived','disposed')`, default `open`.

It also defines:

- `opened_at DATETIME(6)`, NOT NULL;
- `closed_at DATETIME(6)`, required for `closed`, `transferred`, `archived`, and `disposed`;
- `ck_record_files_status_dates` enforcing `(status='open' AND closed_at IS NULL) OR (status IN ('closed','transferred','archived','disposed') AND closed_at IS NOT NULL AND closed_at >= opened_at)`;
- explicit service transitions for close/archive/transfer/dispose;
- no `active` and no `pending_disposal` state.

This is not a simple value rename. It changes the lifecycle model, timestamp requirements, and service semantics.

## 7. Are `active` and `open` genuinely equivalent?

**Finding: not established.**

Arguments against treating them as equivalent without further evidence:

1. Current `active` is simply the default insert state for a broad legacy-style record container.
2. No current service assigns or interprets `active`.
3. Current `closed_at` is nullable and has no status-date CHECK.
4. Target `open` is a specific Filing lifecycle state with `closed_at IS NULL`, `opened_at DATETIME(6)`, volume/lifecycle rules, and controlled transitions.
5. Current `opening_date` is a date only; target `opened_at` includes time to microsecond precision.
6. No test or production workflow demonstrates that `active` excludes transferred, archived, pending-disposal, or other operational meanings.

Conclusion: `active → open` is approved only as a **candidate mapping**; it is not approved as proven equivalence and must not be treated as a completed conversion decision.

## 8. Recommended mapping — approved as direction only, not a conversion decision

| Current value | Candidate Filing treatment | Status |
|---|---|---|
| `active` | Candidate mapping to Filing `open`. | **Approved as candidate only; equivalence not established.** |
| `closed` | Candidate mapping to Filing `closed`. | **Approved as candidate only.** |
| `archived` | Candidate mapping to Filing `archived`. | **Approved as candidate only.** |
| `disposed` | Candidate mapping to Filing `disposed`. | **Approved as candidate only.** |
| `pending_disposal` | No mapping. Preserve existing meaning; affected rows remain unresolved. | **Approved: preserve separately; no automatic mapping.** |
| `transferred` | No current equivalent. Do not backfill current rows into `transferred`. | **Approved: no historical backfill.** |

Additional approved direction only, not implementation rules:

1. Preserve `opening_date`, `closed_at`, and retention fields; no destructive overwrite.
2. Derive Filing `opened_at` only through a lossless, reviewed rule.
3. Rows with unresolved mapping block the affected Filing cutover scope.
4. No lifecycle state is fabricated to satisfy a CHECK constraint.

## 9. Unresolved cases and affected row counts

| Case | Current affected rows | Disposition |
|---|---:|---|
| `active` requiring equivalence evidence | 0 | No row-level evidence available; mapping remains unapproved. |
| `closed` | 0 | Candidate only. |
| `archived` | 0 | Candidate only. |
| `disposed` | 0 | Candidate only. |
| `pending_disposal` | 0 | Preserve existing meaning; do not invent a mapping. |
| `transferred` backfill | 0 | No current equivalent; no backfill. |
| Archive-transfer status conflicts | 0 | No rows today; future reconciliation required. |
| Legacy `documents.status = 'registered'` | 5 | Tracking status, not record-file status; excluded from this mapping. |

## 10. Compatibility risks

1. **Change of status domain:** moving from `VARCHAR(20)` with `active`/`pending_disposal` to a Filing ENUM with `open`/`transferred` changes business semantics, not just storage.
2. **No row-level evidence:** zero live rows means there is no dataset against which to validate a transformation, uniqueness, or historical interpretation.
3. **Timestamp mismatch:** `opening_date DATE` cannot by itself prove `opened_at DATETIME(6)` without inventing time data.
4. **Closed-at constraints:** target non-open states require `closed_at >= opened_at`; current data has no analogous enforced rule.
5. **Archive state separation:** `archived`/`disposed` may be represented in both `record_files` and archive tables; future rows must be reconciled rather than assumed.
6. **Irreversible history:** `record_file_events` includes lifecycle/disposal event types; any future transition implementation must append events rather than rewrite history.
7. **Absent workflow code:** no service currently maintains status transitions, so a mapped status would not yet have operational enforcement.
8. **Exact FK/key compatibility:** all future Filing columns/FKs must satisfy the IRR-05-P exact primary/unique key verification amendment.
9. **Cutover scope:** unresolved status or workspace mapping rows must block affected scope; no status may be fabricated to satisfy a constraint.
10. **Frozen baselines:** the frozen design, compatibility addendum, architecture plan, B1/B2/B3/B6 specs, and Phase 1 implementation remain unchanged.

## 11. Closure outcome (2026-11-25)

The user reviewed this report and approved IRR-06-P **with amendment**.

The investigation is closed as reviewed. The approval covers the **conservative mapping direction only**. It does not approve the actual status conversion as a completed technical decision, and it does not authorize implementation, migration, DDL, or data changes.

Approved conditions:

| Existing status | Approved decision direction |
|---|---|
| `active` | Retain as a candidate for `open`; equivalence still requires design confirmation. |
| `closed` | Candidate for `closed`. |
| `archived` | Candidate for `archived`. |
| `disposed` | Candidate for `disposed`. |
| `pending_disposal` | Preserve separately; no automatic mapping and no silent conversion to `disposed`, `archived`, or `closed`. |
| `transferred` | Reserved for the future approved workflow; no historical backfill. |

Additional approved condition: the future design must decide whether `pending_disposal` remains a supported legacy state or is represented through a separate disposal-governance status. That decision must preserve the existing meaning and must not bypass disposal approval.

The zero-row finding remains controlling evidence: there is no historical `record_files` dataset against which the lifecycle mapping has been proven. Any future conversion design must satisfy the conditions above and be separately reviewed before approval.

No records, constraints, models, tests, migrations, schema, application code, or frozen specifications were changed. Implementation and migration remain unauthorized.
