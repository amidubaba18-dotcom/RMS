# IRR-12 Read-Only Grant Inventory Process Specification — Acceptance Record

**Date:** 2026-11-25  
**Type:** Project-owner acceptance record.  
**Decision:** Accepted.  
**Accepted artifact:** `docs/IRR-12_READ_ONLY_GRANT_INVENTORY_PROCESS_SPECIFICATION.md`  
**Acceptance scope:** Process specification only.

## 1. Acceptance decision

The project owner accepted the corrected IRR-12 read-only grant inventory process specification as the approved process specification for any future grant inventory.

This decision records acceptance of the process definition only. It does **not** authorize inventory execution, actual grant inspection, grant classification, grant disposition, remediation, database access, or Stage 3 implementation.

## 2. What was accepted

The accepted specification defines:

- inventory scope and authoritative source fields;
- read-only execution safeguards and stop conditions;
- artifact format, stable identifiers, manifest fields, and checksum sidecar;
- canonical SHA256 procedure, including component-set equality, path normalization, case-sensitive sorting, UTF-8/LF canonicalization, and verification failure conditions;
- observed-fact, reviewer-conclusion, review, exception, and evidence-status separation;
- status vocabulary and transitions for this inventory process;
- classification handling and IRR-24 compatibility;
- exception handling;
- IRR-20 environment dependencies;
- ten measurable acceptance criteria and their required evidence.

The following decisions accepted with the specification are now part of the approved process:

1. JSON manifest/JSONL artifact format with separate `checksums.json` sidecar.
2. Section 7 status vocabulary and transitions for this inventory process.
3. Canonical `artifact_set_sha256` procedure, manifest-hash sidecar separation, component-set equality check, and verification failure rules.

## 3. What was not accepted or authorized

This acceptance does not authorize or perform:

- executing a grant inventory;
- inspecting actual grant records;
- classifying any actual grant;
- approving any grant disposition;
- revoking, disabling, deleting, or changing any grant;
- changing users, roles, permissions, or database records;
- changing `audit_logs` or audit implementation;
- creating tables, columns, enums, constraints, or migrations;
- running DDL, backup, restore, tests, or environment verification;
- Stage 3 remediation;
- reopening B6.

This decision does not accept IRR-24, close IRR-20, or close broader IRR-12 execution/readiness work.

## 4. Distinctions preserved

| Distinction | Recorded position |
|---|---|
| Process specification accepted vs inventory executed | The process specification is accepted; no inventory has been executed. |
| Inventory verification vs grant approval | A future verified inventory would establish artifact and process evidence, not grant approval. |
| Grant classification vs revocation authority | Classification records review conclusions; it does not authorize revocation, disablement, deletion, or other remediation. |
| IRR-24 dependency | IRR-24 remains Open and separately governs audit evidence capability and linkage. |
| IRR-20 dependency | IRR-20 remains Open and separately governs environment, trigger, backup, restore, and rollback evidence. |
| B6 boundary | B6 remains Closed and was not reopened. |

## 5. Outstanding items preserved

The following remain unresolved and are not settled by this acceptance:

1. Approved preservation location, access controls, and retention period.
2. Formal organizational authority and appointments for governance approvals; no appointments are inferred.
3. Rule determining when `approval_required = true`.
4. Final acceptance of the IRR-24 reason-code vocabulary and flagged values.
5. Whether a fresh backup is required before a purely read-only inventory execution.
6. Future inclusion rules for approved B1 workspace-capability and B2 exceptional-access sources.
7. IRR-24 evidence-capability acceptance, including append-only enforcement, capacity, actor retention, reconstructability, and inventory linkage.
8. IRR-20 environment evidence acceptance.
9. Separate authorization for any future inventory execution, grant classification, or remediation.

## 6. Project position after this decision

| Workstream | Position |
|---|---|
| B6 | Closed |
| IRR-12 process specification | Accepted |
| IRR-24 | Open |
| IRR-20 | Open |
| Grant inventory execution | Not authorized |
| Grant classification | Not authorized |
| Grant remediation | Blocked |

A project-owner planning estimate of approximately 56% overall RMS completion was recorded. This is a rough planning estimate only. The progress recorded here is governance and process-design progress, not Filing implementation.

## 7. Boundaries and preservation

No grant inventory was executed. No grant records were inspected. No database, backup, restore, environment verification, audit write, code change, schema change, migration, role, permission, user, grant, or frozen design document change occurred.

The accepted process specification and this acceptance record are documentation-level deliverables only. All existing decisions, outstanding appointments, gates, and implementation-readiness requirements remain preserved.
