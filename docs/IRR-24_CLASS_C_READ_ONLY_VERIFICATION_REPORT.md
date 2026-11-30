# IRR-24 / IRR-12 / IRR-20 Read-Only Verification Report (Class C — Findings Only)

**Date:** 2026-11-25  
**Status:** Verification performed under a narrow read-only authorization. **Not acceptance. Not a gate closure. Not Stage 3 authorization.**  
**Outcome:** Gaps remain. `audit_logs` is structurally capable but is **not accepted as sufficient**. The IRR-12 read-only grant-inventory process is **not accepted**. IRR-20 evidence is **partially historical only**.

## Scope performed

This verification covered only the authorized read-only items:

1. IRR-24-A through IRR-24-K — audit evidence capability.
2. IRR-12 — reproducibility, evidence basis, and non-mutating nature of the read-only grant-inventory process.
3. IRR-20 — inspection of existing backup/recovery evidence only.

Explicitly not performed:

- no grant inspection, grant inventory execution, grant classification, or grant remediation;
- no database inspection, audit-row inspection, or live trigger inspection;
- no database write, DDL, migration, schema change, trigger change, seed change, or new table;
- no backup execution, restore, restore drill, or test execution;
- no code, model, route, permission, or frozen-document change;
- no B6 reopening and no IRR-10 D4/D5 workflow implementation.

## Evidence inspected

- `docs/IRR-24_GRANT_EVIDENCE_PRESERVATION_REVIEW.md`
- `docs/IMPLEMENTATION_READINESS_DECISION_RECORD.md` §§1–4
- `docs/PRE_DEVELOPMENT_CHECKLIST.md` rows 24–27
- `docs/IRR-12_B6_REMEDIATION_MECHANICS_REVIEW.md` §§5, 6, 8, 10, 14, 15.1
- `docs/B6_PERSONAL_FILE_SELF_ACCESS_RETIREMENT_SPECIFICATION.md` §§3.2, 6, 7
- `app/models/audit.py`
- `app/services/audit.py`
- `app/web/routes_admin.py` (`_audit` helper)
- `app/services/auth.py` (audit action strings)
- `app/models/records.py` (`RecordFile.subject_user_id`, `is_personal`, `FileAccessGrant`)
- `alembic/versions/d1cccf6aed89_initial_schema.py`
- `alembic/versions/f8a07b52a666_protect_append_only_history.py`
- `alembic/versions/c00f654dfeb0_add_role_default_clearance.py`
- `scripts/backup_database.py`
- `docs/M0_SAFEGUARDS_REPORT.md`
- existing backup manifests:
  - `backups/records_db_v2_m0-safeguard-verified_20261123_142339.json`
  - `backups/records_db_v2_phase2-auth-foundation_20261123_084554.json`
  - `backups/pre_phase1_backup_summary.json`
- source searches across `app/` and `scripts/` for grant-evidence audit call sites and inventory artifacts.

## 1. IRR-24-A through IRR-24-K findings

Verdict legend: **Gap** = not demonstrated; **Partial — source only** = source-level capability exists but environment proof is absent; **Pass for this verification only** = no boundary breach found in this activity.

| ID | Requirement | Verdict | Finding |
|---|---|---|---|
| IRR-24-A | Evidence event contract | Gap | B6 §6 lists candidate event names (`grant_review_completed`, `grant_classification_recorded`, `grant_history_preserved`, `subject_linked_grant_revoked/disabled`, and others), but no approved exact action strings, JSON key layout, required/optional field list, or unknown-value convention was found. Stage 2 expressly says no exact action string or JSON key is invented or approved. |
| IRR-24-B | Required-field validation | Gap | `record_audit()` accepts an arbitrary `changes: dict[str, Any] | None` and writes it directly. The admin `_audit()` helper passes caller-supplied `changes` through. No grant-evidence field validation or explicit unknown-marking was found. |
| IRR-24-C | Original grant snapshot | Gap | `FileAccessGrant` stores current-state grantee, permission, grantor, granted time, expiry, revocation time, and revocation actor, but no reason, approver, original scope snapshot, or classification. No source call site was found that captures the original grant state before remediation. Grant rows were not inspected by authorization. |
| IRR-24-D | Remediation decision evidence | Gap | No grant review/classification/remediation audit event population was found. Classification, reason, decision, inventory reference, responsible actor, timestamp, and correlation ID are required by B6/IRR-12 but are not demonstrated in source. |
| IRR-24-E | Append-only enforcement | Partial — source only | Migration `f8a07b52a666` creates `BEFORE UPDATE` and `BEFORE DELETE` triggers on `audit_logs` raising SQLSTATE `45000`; `c00f654dfeb0` descends from that revision; `backup_database.py` uses `--triggers`. Live trigger presence, enabled state, `DEFINER`, privilege behavior, and ordinary-path bypass resistance were not verified because database inspection was excluded. |
| IRR-24-F | Reconstructability | Gap | With no accepted event contract and no demonstrated populated grant evidence, a reviewer cannot be shown to reconstruct original grant state and remediation authority after revocation, disablement, change, or deletion. No reconstruction exercise was performed. |
| IRR-24-G | Soft revoke/disable | Gap | The model can represent soft revocation through `revoked_at`/`revoked_by`, but no remediation implementation was found and no proof was produced that hard deletion cannot remove reconstructable history. Grant rows were not inspected. |
| IRR-24-H | Capacity and field behavior | Partial — source only | Source field sizes are known: `action` 80, `entity_type` 50, `entity_id` 64, `summary` 255, `request_id` 64, `actor_username` 50, `user_agent` 255, and `changes` JSON. Actual JSON capacity, truncation behavior, and field behavior in the live environment were not verified. |
| IRR-24-I | Actor retention | Gap | `audit_logs.actor_user_id` uses `ON DELETE SET NULL` while `actor_username` is a snapshot. The append-only `BEFORE UPDATE` trigger may interact with `SET NULL` on user deletion; actual behavior was not tested. Preservation of actor identity under user change/removal is not demonstrated. |
| IRR-24-J | IRR-12 inventory linkage | Gap | IRR-12 §6 and §15.1 define required inventory fields, but no executable inventory artifact, inventory output, reviewed classification record, or grant-to-inventory linkage was found. Inventory execution was excluded from this authorization. |
| IRR-24-K | Boundary preservation | Pass for this verification only | This verification changed no code, model, schema, database record, grant, migration, frozen document, Tracking/Archive state, B1/B2/B3/B6 behavior, or Phase 1 baseline. It did not implement or merge IRR-10 D4/D5 workflow storage and did not reopen IRR-12. Pre-existing working-tree changes were preserved. |

### IRR-24 conclusion

`audit_logs` has a generic structure capable of carrying the required evidence, but the system cannot currently be assumed to preserve and demonstrate the required grant history. The IRR-12 stop-and-return condition remains applicable. No evidence contract is accepted, no audit-write implementation is approved, and IRR-24 remains open.

## 2. IRR-12 read-only grant-inventory process

| Acceptance requirement | Finding |
|---|---|
| Reproducible from documented criteria | Criteria and required fields are documented in IRR-12 §6 and §15.1, but no executable process, query set, parameters, versioned procedure, or run record was found. Reproducibility of an actual process is not demonstrated. |
| Evidence-backed and linked to reviewed classification records | No inventory report, classification record, exception register, or approval-status record was found. |
| Non-mutating | No implemented artifact was found to inspect for write behavior, and inventory execution was excluded. The design requires non-mutation, but acceptance cannot be recorded. |
| Limited to exact legacy `subject_user_id` links and approved review metadata | Design requirement is recorded; implementation is not demonstrated. |
| External employee references not automatically matched to RMS accounts | Design requirement is recorded; implementation is not demonstrated. |
| Unresolved, contradictory, and ambiguous records identified without silent repair | Design requirement is recorded; no exception-handling evidence was found. |
| Direct grants distinguished from role grants; role grants assessed at member/file level | Design requirement is recorded; no process evidence was found. |
| Proposed disposition, review/approval status, and unresolved exceptions recorded | Design requirement is recorded; no artifact was found. |

`scripts/` contains only `seed_data.py`, `run_server.py`, `provision_database.py`, `import_legacy.py`, `generate_certificate.py`, and `backup_database.py`. A source search across `*.py` found no inventory implementation. No grant inventory was executed.

**IRR-12 inventory-process verdict:** Not accepted. The process criteria exist as a Stage 2 design direction only. Reproducibility, evidence backing, and non-mutating behavior remain unverified.

## 3. IRR-20 relevant existing backup/recovery evidence

### Existing evidence found

- `scripts/backup_database.py` creates a `mysqldump` with `--single-transaction`, `--quick`, `--triggers`, `--no-tablespaces`, and `--set-gtid-purged=OFF`; records file size and SHA256 in a JSON manifest; optionally restores into `records_restore_check`; compares source and restored table counts; clears the scratch database; and records a `backup_jobs` metadata row.
- `docs/M0_SAFEGUARDS_REPORT.md` records the M0 verified backup, isolated restore/table-count match, 33-table baseline, Alembic head `c00f654dfeb0`, and an explicit qualification that the backup script wrote a normal `backup_jobs` metadata row to live `records_db_v2`.
- Manifest `records_db_v2_m0-safeguard-verified_20261123_142339.json` records `verified: true`, 33 table counts, `alembic_revision: c00f654dfeb0`, and SHA256 `26bd90f0debe507749580cacab404248048ee9283bafa3e5da0e5f05f5d187a1`. Recomputing the file hash produced the same value.
- Manifest `records_db_v2_phase2-auth-foundation_20261123_084554.json` records `verified: true`, 33 table counts, `alembic_revision: c00f654dfeb0`, and SHA256 `94aa8dece31d422453516076ab1f1690ff0ef9380560dc4fdeb09ab088e13584`. Recomputing the file hash produced the same value.
- `pre_phase1_backup_summary.json` records an older pre-Phase-1 restore verification for database `records_db`.

### Gaps

- No fresh backup was created for this verification or for grant remediation. IRR-20 states that the historical M0 backup is not a substitute for a fresh verified backup before each authorized live migration.
- The recorded restore verification is table-count parity in an isolated schema. It is not schema/data parity confirmation or a full rollback drill.
- No live trigger inventory, trigger-name collision check, activation-order evidence, `DEFINER` policy, trigger-privilege evidence, binary-logging evidence, or `log_bin_trust_function_creators` evidence was found or inspected.
- No current-state restore/rollback acceptance exists for the post-B6 working tree.
- No backup/recovery evidence in this verification was accepted for grant remediation or any DDL/migration.

**IRR-20 verdict:** Historical backup integrity evidence exists, but the environment evidence required by IRR-20 remains open.

## 4. Overall decision

- **IRR-24:** Not accepted. A–J remain unverified; K is satisfied only for the boundary of this verification. No evidence contract is approved.
- **IRR-12 inventory process:** Not accepted. Criteria exist; process evidence does not.
- **IRR-20:** Partially evidenced historically only; not sufficient for remediation or migration.
- **Grant remediation:** Remains blocked. No grant inspection, classification, revocation, disablement, or deletion was performed or authorized by this verification.
- **Stage 3:** Still unauthorized. Any evidence-contract preparation, inventory-process preparation/verification, or remediation slice requires a separate explicit authorization with defined scope and safeguards.

## 5. Preservation statement

No existing file was modified by this verification. This report is the only new file created. All pre-existing working-tree changes remain preserved. No frozen design document, database record, role, permission, grant, migration, commit, push, merge, or deployment was changed.
