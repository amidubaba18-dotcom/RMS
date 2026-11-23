# Workflow Specification — Active Routing & Integrated Filing

**Status:** Draft — revised for review (no defaults approved)  
**Date:** 23 November 2026  
**Last revised:** 23 November 2026 — incorporated review refinements; approval status reset pending explicit user approval  
**Prepared from:** User workflow draft + current Phase 1/2 architecture + review refinements  
**Scope:** Defines the target workflow for Phase 3 (Tracking), Phase 4 (Filing/Records), and Phase 5 (Archival/Retention). This document supersedes workflow-specific parts of `PROJECT_AUDIT_AND_ARCHITECTURE.md` where they conflict; schema and security principles from that document remain unless explicitly changed here.

> **Approval status:** No recommendation or default in this document is user-approved unless explicitly approved by the user. Items marked **[PROPOSED]** are recommended defaults for review. Items marked **[CONFIRM]** require an explicit decision before implementation. Items marked **[LATER]** are intentionally deferred.

---

## 1. Core philosophy

The system is an **Active Routing and Dispatch Engine** for tracked documents and a **physical+digital filing system** for records.

- **Tracking is active.** A tracked document is a live task moving through departments/officers until resolved. It never silently disappears from tracking.
- **Tracking is permanent.** Tracking history remains available for accountability even after active routing is complete.
- **Filing is the record of custody for physical/electronic records.** One file is one filing reference and one shared physical+digital record.
- **Tracking and filing are related but separate.** A tracked document may be linked to a filed record/document, but registration in tracking does **not** automatically create a filing record.
- **Modules are distinct.** Tracking, Filing and Archival are separate modules. Filing implementation must not introduce unnecessary changes to working Tracking functionality.
- **Internal system only.** The RMS is strictly an internal records-management system. Employees must never have user accounts or direct access to the system, including access to their Personal Files.
- **Workspace isolation.** Central Records and departmental workspaces are isolated in both directions. No shared workspace access or automatic cross-workspace visibility. The only permitted connection is through explicitly authorised document submission/transfer workflows.
- **History is immutable.** Movement, receipt, recall, audit, file events, location movements, issuance/return events, submission events, and archival events are append-only. Corrections are recorded as new events, never by overwriting history.
- **The system assists; Records Officers decide.** Reference generation, foliation, indexing, location/issuance history, reminders, and integrity checks are automated. Records-management decisions (open/close, transfer, issuance, disposal approval, correction authorization, submission acceptance/rejection) are explicit human actions.
- **Preserve existing data.** Before changing Tracking, inspect existing workflows, database dependencies, imported records and references. Any redesign must preserve existing data and be migration-tested.

---

## 2. Glossary

| Term | Meaning |
|---|---|
| **Tracked Document** | A live routing item in the Tracking subsystem. Has a tracking reference, current location, current holder/queue, and movement history. |
| **Movement** | An immutable event in `document_movements` (registration, dispatch/forward, receive, recall, reassignment, completion, note, closure, etc.). |
| **Dispatch / Forward** | Sender sends document to next destination. Creates movement; document becomes in transit until received. |
| **Receive** | Destination acknowledges physical/electronic receipt. Document enters destination active queue. |
| **Recall** | Current sender withdraws an in-transit/unacted dispatch before it is accepted into normal processing, per recall rules. |
| **Record File** | A filing container/folder in Records Management. Has one permanent file reference, type, category, volumes, physical location, and filed documents. |
| **Volume** | A physical/electronic subdivision of a Record File. Volume 1 opens automatically; new volumes open when folio capacity is reached or by authorised action. |
| **Folio** | A sequential filing identifier within a volume. A folio may represent a page, document, sheet, or other organisationally configured filing unit; it can be a single folio or range. |
| **Record Document** | A document filed inside a Record File (uploaded/scanned/registered physical document metadata). |
| **Physical Location Movement** | A change to the file's storage location (cabinet/shelf/rack/box/room). Not a borrowing event. |
| **File Issuance / Borrowing** | A temporary custody transfer of a physical file to a borrower. Has issue/return lifecycle and overdue tracking. |
| **Document Submission** | A controlled, permissioned handoff of a document from a departmental workspace/process to Central Records. Submission does not grant Central Records browsing access to the source department. |
| **File Register** | Official index of all Record Files within an authorised workspace. |
| **Document Register** | Chronological index of documents/folios within a Record File. |

---

## 3. Tracking workflow (Phase 3)

### 3.1 Core rules

1. **No incoming/outgoing direction.** **[PROPOSED]** The `documents.direction` concept is removed from active workflow. Every tracked document is a routing record with a current location/state.
2. **Creation registers and dispatches.** A document is registered by an authorised user, assigned a tracking reference, and immediately dispatched to its first destination based on the minute/routing instruction. Registration and initial dispatch are recorded as immutable movements.
3. **Current location is authoritative.** The document's current department, current officer/queue, custody state, and status are derived from committed workflow transactions, never from UI state.
4. **Immutable movement history.** Every movement is appended. No movement/receipt row is edited or deleted by normal application code. DB protections should be added for tracking history tables.
5. **Tracking remains visible forever.** Completed/closed tracked documents remain searchable and viewable (subject to permissions). They are not removed by archival of filed records.
6. **Preserve working Tracking behaviour.** Before redesigning Tracking, inspect existing workflows, DB dependencies, imported records and references. Changes must be migration-tested and must not break working Tracking functionality outside the approved redesign scope.

### 3.2 Tracking reference numbering

**[PROPOSED]**

- **Format:** `{DEPT}/{YYYY}/{SEQ}` where `DEPT` is the creating department code, `YYYY` is four-digit year, `SEQ` is zero-padded sequence (default 5 digits).
- **Example:** `REC/2026/00001`, `HR/2026/00012`.
- **Scope:** Sequence is unique per **creating department + year**. Reset yearly.
- **Generation:** Auto-generate on registration inside a DB transaction with row lock (`SELECT ... FOR UPDATE` on sequence). No duplicate numbers under concurrency.
- **Manual/external reference:** The physical/original reference written on the letter is stored in `external_reference` (or `original_reference`) and is searchable. The system-generated tracking reference remains the canonical internal reference.
- **Legacy references:** Existing imported references are preserved exactly as `reference_number` and never rewritten. Legacy direction, if present, is preserved in `legacy_direction`/metadata for audit/migration traceability.
- **Configurability:** Format remains admin-configurable through `reference_formats` / numbering settings; the proposed default template is `{dept}/{year}/{seq}`. Any format change applies to new references only unless an explicit migration tool is approved.

**[CONFIRM]**: Accept `DEPT/YYYY/SEQ5` as default tracking reference format, with paper/original number stored in `external_reference`?

### 3.3 Document states

**[PROPOSED]**

| Field | Values | Meaning |
|---|---|---|
| `status` | `registered`, `in_progress`, `completed`, `closed`, `cancelled` | Business lifecycle. `pending_action` may be kept only if explicitly used; default is not to use ambiguous unused statuses. |
| `custody_state` | `held`, `in_transit` | Physical/electronic custody. `held` = in a department/officer queue; `in_transit` = dispatched, awaiting receipt. |

**Computed indicators (not stored as fake counters):**
- **Overdue:** `due_date < today_local AND status IN ('registered','in_progress')`.
- **My Inbox:** documents where current holder/department queue is the user/department and `custody_state='held'` and status active.
- **My Sent / Awaiting Receipt:** documents dispatched by user where latest forward is unreceived / custody in transit.

### 3.4 Movement types

**[PROPOSED]** Allowed `document_movements.movement_type` values:

| Type | When used | Notes |
|---|---|---|
| `registration` | Document created | Initial movement; records creator, owning dept, initial destination. |
| `forward` | Dispatched to next destination | Includes action/remark/minute. Sets custody to `in_transit`. |
| `receive` | Destination acknowledges receipt | Sets custody to `held`; updates current department/officer. |
| `recall` | Sender recalls dispatched document | Only allowed by rule in §3.6. Returns custody to sender queue. |
| `reassignment` | Administrative reassignment within same holder context | Audited; does not fabricate receipt. |
| `completion` | Action completed | Business completion; may remain in tracking. |
| `note` | Non-custody remark/note | No custody change. |
| `closure` | Formally closed | Terminal administrative closure; requires permission. |
| `cancelled` | Cancelled/voided before normal completion | Terminal; requires reason and permission. |

**[CONFIRM]**: Keep `receive` as an explicit movement/event? Proposed: `forward` moves custody to `in_transit`; `receive` confirms custody as `held` in the destination queue.

### 3.5 Dispatch and receive flow

**[PROPOSED]**

1. **Create/Register**
   - User with `tracking.create` registers document.
   - System generates tracking reference.
   - User enters metadata: title/subject, sender/recipient/external ref, date received/written, priority, due date, classification, owning department, first destination, action/remark/minute.
   - System creates document + `registration` movement in one transaction.
   - If first destination is different from creator queue, system creates initial `forward` movement to first destination and sets `custody_state='in_transit'`, `current_department_id=destination`, `current_officer_id=destination officer if assigned`.

2. **Receive**
   - Destination user sees item in “Awaiting Receipt / Incoming Queue”.
   - User with `tracking.receive` acknowledges receipt.
   - System creates `receive` movement/receipt event, sets `custody_state='held'`, updates current holder, timestamps receipt. Atomic transaction; cannot receive twice.

3. **Send to Next Destination**
   - Current holder with `tracking.forward` selects next department/officer and enters mandatory Action/Remark (minute).
   - System locks document row (`SELECT ... FOR UPDATE`), validates state/permissions, appends `forward` movement, sets `custody_state='in_transit'`, updates routing target. No overwrite of prior movements.

4. **Complete / Close**
   - `tracking.complete` marks business action completed; `tracking.close` closes administratively. Both append movements, require remarks, and are audited.

### 3.6 Recall rules

**[PROPOSED]**

- A recall is allowed only when:
  - document is `in_transit`;
  - the latest movement is a `forward`;
  - the logged-in user is the sender/dispatcher of that latest forward; and
  - no `receive` has been recorded for that forward.
- Recall action:
  - locks document row;
  - appends `recall` movement with reason;
  - sets custody back to `held`;
  - returns current department/officer to the recalling sender’s department/officer queue;
  - removes item from receiver’s awaiting-receipt queue.
- **Administrative override:** System Administrator or Records Officer may recall with `tracking.manage`/override permission and mandatory reason; action is audited as override.
- If receiver has already received, normal forward/back routing is used; recall is blocked.

**[CONFIRM]**: Sender-only recall for eligible unreceived dispatches, with audited Records Officer/System Administrator override?

### 3.7 Tracking UI requirements

- **Dashboard:** My Inbox, Awaiting Receipt, My Sent/Awaiting Receipt by others, Overdue, Recently Completed, quick search.
- **Register/List:** filters for reference, external reference, title, sender, recipient, current dept, current officer, status, custody, priority, date range, overdue.
- **Document detail:** full metadata, current custody, action buttons based on permissions/state, immutable timeline (registration/forward/receive/recall/complete/notes).
- **Actions:** Register Document, Send to Next Destination, Receive, Recall, Add Note, Complete, Close, Cancel (permissioned).
- **Recall screen:** search by reference/keyword/date; Recall button active only when rule allows.

### 3.8 Tracking permissions (proposed)

| Permission | Purpose |
|---|---|
| `tracking.view` | View scoped tracked documents |
| `tracking.view_all` | View across departments |
| `tracking.create` | Register/dispatch new tracked documents |
| `tracking.forward` | Send to next destination |
| `tracking.receive` | Receive/acknowledge |
| `tracking.recall` | Recall own eligible dispatch |
| `tracking.recall_override` | Admin/records override recall with reason |
| `tracking.complete` | Mark completed |
| `tracking.close` | Close |
| `tracking.cancel` | Cancel/void |
| `tracking.manage` | Administrative edit/reassign/note where allowed |
| `tracking.export` | Export tracking reports |

**[PROPOSED]** Records Officer gets most tracking permissions; Department Officer gets scoped view/create/forward/receive/recall/complete; Management/Auditor read-only as currently approved for their role profiles. Final permission mapping requires explicit confirmation.

---

## 4. Filing / Records Management workflow (Phase 4)

### 4.1 Core rules

1. **One file = one filing reference = shared physical and digital record.**
2. **File reference is permanent.** Editing title/metadata does not change file reference.
3. **Volume 1 is automatic.** Every new file starts at Volume 1, Folio 1 available.
4. **Folio integrity is strict.** Folios are never casually deleted/overwritten; corrections are audited events.
5. **No new folio for already-foliated physical docs.** If physical document already has folio/range, register existing folio info; do not auto-generate a new one.
6. **Physical and electronic records share identity.** Same file reference, volume, folio/range.
7. **Configurable foliation practice.** The organisation configures what a folio represents (e.g. page, document, sheet, or other unit). The system must not assume every folio represents one PDF page.

### 4.2 Filing structure

**[PROPOSED]**

- **Workspace:** separates filing contexts. Proposed default workspaces: `Central Records` and one workspace per department. Workspaces are isolated security boundaries, not just UI filters.
- **File Type:** configurable (Personal, Subject, Division, Special, etc.).
- **Category/Subcategory:** configurable tree under workspace/type as needed; categories are examples, not hardcoded.
- **File:** the official folder/case. Has unique reference, title, type, category, owner workspace, opening date, status, current volume, physical location.
- **Volume:** belongs to file; has volume number, opening date, closing date, max folio capacity.
- **Record Document / Folio Entry:** document metadata within a file volume; may have electronic file attachment(s) and physical folio range.
- **Submission:** controlled transfer record for documents submitted from a department to Central Records for review and possible filing.

### 4.3 Filing roles and workspace responsibilities

**[PROPOSED]**

| Role/capability | Central Records workspace | Departmental workspace |
|---|---|---|
| **Records Officer** | Exclusive access: create, modify, organise, retrieve and manage records/files/structure | No general or direct access. May only receive/process explicit submissions addressed to Central Records |
| **Departmental Filing Officer** | No access. May create submissions to Central Records and view own department submission status/history | Access/manage only own department workspace: create/manage files and structure, subject to administrator permissions |
| **Authorised departmental filing user** | No access. May create submissions only if explicitly granted and view own department submission status/history | May file documents within authorised existing files in own department workspace; cannot change workspace structure unless granted |
| **System Administrator** | Technical administration, configuration, security, backup/restore, and audit only. No routine records management. Records Officer remains sole operational manager of Central Records. Any exceptional technical access to records/content must be explicitly authorised, justified, time-bound where possible, and fully audited. | Same principle: no routine departmental records management and no general/direct workspace access. Any exceptional technical access must be explicitly authorised, justified, and fully audited. |

- **No employee accounts.** Employees are never system users. They cannot log in, view, retrieve, upload or manage their own Personal Files or any other records.
- **Central Records exclusivity.** No departmental user or other department can browse or access Central Records. The Records Officer is the sole operational manager of Central Records.
- **Departmental isolation.** Central Records personnel must not have general or direct access to departmental workspaces. Departmental workspaces are isolated from one another.
- **No cross-workspace visibility.** The system must not provide shared workspace browsing, global file search across unauthorised workspaces, or automatic visibility between Central Records and departmental workspaces.
- **System Administrator boundary.** System Administrator handles technical administration only, not routine records management. Any exceptional technical access to records/content must be explicitly authorised, justified, and fully audited.
- Workspace structure includes file types, categories, local configuration and file creation authority.
- All file creation, structural changes, issuance, returns, corrections, submissions, submission decisions, and exceptional access grants are audited.

#### Filing permission matrix (proposed)

| Capability | Records Officer (Central Records) | Dept. Filing Officer (own dept workspace) | Dept. Filing User (own dept workspace) | System Administrator |
|---|---|---|---|---|
| Access Central Records workspace | Yes (sole operational manager) | No | No | No routine access; exceptional technical access only if explicitly authorised, justified, and audited |
| Access own departmental workspace | No | Yes | Yes (limited) | No routine access; exceptional technical access only if explicitly authorised, justified, and audited |
| Access other departmental workspace | No | No | No | No routine access; exceptional technical access only if explicitly authorised, justified, and audited |
| Create/manage Central Records file structure/files | Yes | No | No | No routine records management |
| Create/manage own departmental file structure/files | No | Yes | No | No routine records management |
| File documents into authorised existing departmental files | No | Yes | Yes | No routine records management |
| Create submission to Central Records | No | Yes | Yes, if explicitly granted | No |
| View own department submission status/history/acknowledgement | No | Yes | Yes, if explicitly granted | Audit visibility as authorised |
| Review/accept/reject Central Records submissions | Yes | No | No | No |
| Create/link Central Records filing record after acceptance | Yes | No | No | No |
| Access resulting Central Records file from submission outcome | N/A (owns Central Records) | No | No | No routine access; exceptional only if explicitly authorised, justified, audited |
| Browse/retrieve records across workspace boundary | No | No | No | No |
| Employee self-service access | Never | Never | Never | Never |

### 4.4 File reference numbering

**[PROPOSED]**

- **Format:** `{PREFIX}/{SEQ}/{YYYY}` configurable per file type/category/workspace rule.
- **Examples:** `PER/001/2026`, `TD/001/2026`, `PR/001/2026`.
- **Organisation-wide distinguishability:** references must remain distinguishable across the organisation. Even if a physical file is relocated or a record is formally transferred through an authorised workflow, the reference must not become ambiguous.
- **Uniqueness rule:** generated references are globally unique by full reference string; sequence allocation is scoped by workspace + prefix + year (or stricter configured scope). Prefixes/codes must prevent collisions across departmental workspaces.
- **Transfer rule:** an authorised transfer does not change the original file reference. Any cross-workspace transfer must be an explicit workflow with audit history; it does not create shared workspace access.
- **Configurability:** Records Officer/admin can configure prefixes/formats/sequences without code changes, subject to uniqueness validation.

**[CONFIRM]**: Accept `PREFIX/SEQ/YYYY`, permanent file references, with organisation-wide uniqueness and collision-safe departmental prefixes?

### 4.5 Volume and folio management

**[PROPOSED]**

- New file => Volume 1 created automatically.
- Each volume has sequential folio numbering starting at 001.
- `max_folios_per_volume` is configurable per organisation/workspace/file type as appropriate. **No universal 200-folio rule is imposed.** Defaults may be suggested in UI but must be editable by authorised administrators.
- Capacity warnings: warn at configurable thresholds (e.g. 80%, 90%, 100%) and block/confirm according to policy when capacity is reached.
- Next-volume creation: controlled action. System may propose next volume when capacity is reached; creation requires authorised confirmation and is audited. No silent rollover that bypasses policy.
- Folio states supported:
  - **Assigned physical folio** — document already foliated physically; register existing folio/range.
  - **Awaiting foliation** — document/filed item recorded but physical folio not yet assigned; cannot be confused with assigned folio.
  - **Scanned after physical foliation** — electronic capture linked to already assigned folio/range; no new folio generated.
- Duplicate/overlap prevention: DB constraints and service validation must reject duplicate or overlapping folio assignments within the same file volume.
- Multipage/range support: a document may occupy a folio range where organisational practice allows; range boundaries are validated against capacity and overlaps.
- Folio numbering is consistent across physical and electronic records.
- Corrections: original folio assignment remains in history; correction event records reason, actor, old/new value, and authorisation. No silent overwrite.

### 4.6 Document upload/scanning/registration

**[PROPOSED]**

- In an existing file/volume, an authorised user within the same workspace can:
  - upload PDF/JPG/JPEG/PNG;
  - register a physical-only document (no scan yet) with existing folio or mark as awaiting foliation;
  - scan/import multipage PDF or images (initially via ordinary scanner software + file upload);
  - preview, rotate/reorder pages before final save, convert images to PDF.
- On save:
  - if physical already foliated, user enters existing folio/range and system validates availability/overlap;
  - if awaiting foliation, system records the item without assigning an active folio range until later assignment;
  - if scanned after physical foliation, system links the capture to the existing folio/range and does not generate a new folio;
  - otherwise system assigns next folio/range according to configured foliation practice.
  - system stores file metadata, checksum, version, uploader, timestamp, audit event.
- OCR/searchable PDF: **[LATER]** unless explicitly prioritised; keep design extensible.

### 4.7 Physical file information

**[PROPOSED]** Optional/configurable fields per file or current volume: cabinet, shelf, rack, box, physical file label, storage location/room, barcode/RFID later. Physical file label displays generated filing reference.

### 4.8 File register and file detail

**[PROPOSED]** File Register columns: file reference, title, type, category, workspace/department, date opened, current volume, physical location, status (Open/Closed/Transferred/Archived), responsible officer, current borrower/custodian (if issued), overdue indicator.

File detail shows: reference, title, type, category, date created/opened, current volume, physical location, documents within file, folio numbers/ranges/states, physical location movement history, issuance/return history, filing history/audit.

### 4.9 File lifecycle

**[PROPOSED]**

| Status | Meaning |
|---|---|
| `open` | Active; accepts new documents/folios |
| `closed` | No new documents unless reopened by authorised officer |
| `transferred` | Custody transferred to another workspace/storage; history retained |
| `archived` | Moved to archive workflow; tracking of file remains |
| `disposed` | Final disposal approved and executed; metadata/history retained per retention policy |

File opening/closing are explicit audited actions. Borrowing/issuance does not change the file's archival lifecycle status; it is tracked separately.

### 4.10 Departmental filing and workspace isolation

**[PROPOSED]**

- Same filing engine, separate workspace boundaries and separate access-control boundaries.
- Departmental workspace has independent structure/categories/references/volumes/folios/permissions.
- **Central Records isolation:** Central Records workspace is exclusively managed by the Records Officer. Only the Records Officer can access, create, modify, organise, retrieve and manage records within Central Records. No departmental user or other department can browse or access this workspace.
- **Departmental isolation:** Each department has its own separate filing workspace. Only authorised departmental filing personnel can access and manage their department's workspace. Central Records personnel must not have general or direct access to departmental workspaces. Departmental workspaces must remain isolated from one another.
- **No shared access:** Do not implement shared workspace access, cross-workspace browsing, or automatic cross-workspace visibility. Central Records and departmental workspaces are isolated in both directions.
- **Permitted connection only:** The only permitted connection between departmental workspaces and Central Records is through explicitly authorised document submission/transfer workflows (see §4.11).

### 4.11 Controlled document submission to Central Records

**[PROPOSED]**

Departments may submit documents to Central Records through a dedicated, permission-controlled submission process. Submission is the only permitted connection from departmental filing to Central Records.

- **No access grant.** Submission does not grant departmental users access to Central Records, and does not grant Records Officers general access to departmental workspaces.
- **Submission vs ownership transfer.** Submitting a document or copy to Central Records does **not** automatically transfer ownership of the original departmental record. The departmental record remains in its departmental workspace unless a separate, explicitly authorised transfer workflow is executed and audited. Submission packages may be originals, copies, or digital derivatives as policy allows; the submission record must capture the submission type/intent.
- **Submission creation.** An authorised departmental filing user/officer creates a submission from their own department context. The submission may reference a departmental file/document and include copies/attachments/metadata as policy allows.
- **Review and decision.** The Records Officer reviews submitted documents and decides whether to accept and formally file them into Central Records. Acceptance does not itself expose Central Records to the submitting department.
- **After acceptance.** The Records Officer creates a new Central Records filing record or links the accepted submission to an existing Central Records file/document through an explicit filing action. The resulting Central Records record is owned/managed within Central Records. The submitting department can see the submission outcome and acknowledgement, including the decision and timestamp, but cannot access, browse, retrieve, or open the resulting Central Records file.
- **Rejection/cancel/return.** Rejection records reason and preserving history. Any resubmission, if allowed, creates a new submission event/history.
- **Preserved history.** Preserve submission history, submitting department, submitting officer, receiving Records Officer, timestamps, submission type/intent, decision, decision remarks, acknowledgement, and linked Central Records file/document reference identifier for audit (reference visibility to submitter is limited to acknowledgement metadata; no file access).
- **Auditability.** All submission actions are immutable/audited events.

### 4.12 Physical location movement vs file issuance

**[PROPOSED]**

These are separate concepts with independent histories.

#### A. Physical location movement
Use when the file remains under normal records custody but its storage location changes (cabinet/shelf/rack/box/room/workstation/storage area).

Capture at minimum:
- file reference / file ID
- previous location
- new location
- moved by / responsible officer
- date/time
- reason
- optional note

No borrower/due date is required. A location movement does not mean the file is issued.

#### B. File issuance / borrowing
Use when a physical file is temporarily released to a borrower/custodian outside normal storage.

Capture at minimum:
- borrower
- borrower department/unit
- issuing officer
- issue date/time
- expected return date
- actual return date
- current custodian
- file condition at issue
- file condition at return
- remarks / purpose
- overdue indicator / overdue status

Rules:
- issuing and return are explicit audited actions;
- a file cannot have two active issuance records at once;
- overdue is computed from expected return date and no actual return date;
- returning a file records condition and receiving officer;
- location history and issuance history are linked by file but stored separately;
- borrowers are tracked as issuance records; employees/borrowers do not receive RMS user accounts.

### 4.13 Recommendations mapped to phases

| Recommendation | Priority | Proposed phase |
|---|---:|---|
| File Register | Essential | Phase 4A |
| File opening/closing | Essential | Phase 4A |
| Workspace isolation and access control | Essential | Phase 4A |
| Controlled Central Records submission workflow | Essential | Phase 4A/4B |
| Volume/folio integrity | Essential | Phase 4B |
| File movement/location history | Essential | Phase 4C |
| Physical file issuance/return | Essential | Phase 4C |
| File cover generation | Essential/Nice | Phase 4C (printable template) |
| Document register within file | Essential | Phase 4A/4B |
| Duplicate detection | Next phase | Phase 4D **[LATER]** |
| OCR | Next phase | Phase 6+ **[LATER]** |
| Retention management | Next phase | Phase 5 |
| Advanced integrity monitoring | Next phase | Phase 6+ **[LATER]** |

---

## 5. Archival, retention, and security

### 5.1 Archival

- **Tracking history never archived away.** Tracking remains permanent.
- **Archival applies to Record Files/records.** Archived file is not active for filing but remains searchable per permissions.
- Archive actions: transfer to archive, retrieve, return, dispose request/approve/execute. All audited.

### 5.2 Retention and disposal

**[PROPOSED/LATER]**

- Files/categories can have retention period.
- System notifies authorised Records Officers when due for review. No automatic destruction.
- Disposal requires approval workflow and audit record. Metadata and audit history retained after disposal; electronic content handling follows approved policy.

### 5.3 Security

- **No employee system access.** Employees must never have user accounts or direct RMS access, including to Personal Files. Personal File requests/borrowing are handled by authorised records personnel through internal workflows.
- **Central Records exclusivity.** Only Records Officers can access/create/modify/organise/retrieve/manage records in Central Records. Records Officer is the sole operational manager of Central Records.
- **System Administrator boundary.** System Administrator is responsible for technical administration, not routine records management. No routine access to Central Records or departmental filing records. Any exceptional technical access to records/content must be explicitly authorised, justified, time-bound where possible, and fully audited.
- **Departmental isolation.** Departmental workspaces are accessible only to authorised departmental filing personnel for that department. Central Records personnel have no general/direct access to departmental workspaces; departments cannot access each other's workspaces.
- **No cross-workspace visibility.** No shared workspace browsing, no automatic cross-workspace search visibility, no implicit grants through department membership outside the user's authorised workspace.
- **Controlled submission only.** The only permitted connection is an explicit document submission/transfer workflow to Central Records. Submission grants no Central Records browsing/retrieval access to submitters. Submission does not automatically transfer ownership of the original departmental record.
- **Post-acceptance boundary.** After acceptance, Records Officer creates/links the Central Records filing record. Submitter sees outcome/acknowledgement only and cannot access the resulting Central Records file.
- **No Confidential file category.** Confidentiality is via `security_classifications`, clearance, role permissions, workspace scope, and explicit grants.
- **Personal files.** Personal Files are managed internally by authorised records personnel within Central Records (or another explicitly authorised internal workspace, if approved). Employees cannot log in, view, retrieve, upload or manage their own files. No self-service, no employee portal, no employee user accounts.
- **File-level access control.** Grants/permissions may further restrict access within an authorised workspace; they must never bypass workspace isolation or create cross-workspace visibility.

---

## 6. Audit and integrity requirements

**[PROPOSED]**

Audit every sensitive action: login/logout/failure, user/role/permission changes, document registration/dispatch/receive/recall/complete/close/cancel, file create/edit/open/close/transfer, submission create/receive/review/accept/reject, folio assignment/correction, upload/download/view/print, location movement, issuance/return, archive/retrieval/disposal, backup/restore, exports.

Integrity controls:
- DB transactions for all multi-row workflow changes.
- Row locks for sequence allocation and document custody transitions.
- Unique constraints for references/folios.
- Append-only history for movements/receipts/audit/file events/location movements/issuance history/submission history.
- Checksums for stored files.
- Backup/restore verification before major changes.

---

## 7. Database impact (proposed, migration-tested)

> This is an implementation plan, not an executed migration. Existing `records_db_v2` data must be preserved through migrations. No destructive change without backup, test migration, and verification.

### 7.1 Pre-change inspection (required before Tracking redesign)

Before any Tracking schema/code redesign:
- inspect current Tracking routes/services/models/templates and tests;
- inspect DB dependencies: FKs, checks, triggers, indexes, views/reports, Alembic history;
- inspect imported legacy records and references in `records_db_v2` and confirm preserved `records_db`;
- identify all code paths using `direction`, `pending_action`, movement types, receipts, and reference formats;
- run baseline tests and take verified backup;
- prepare forward migration + rollback/restore plan.

### 7.2 Tracking changes (proposed)

- `documents`: remove `direction` from active use (**[CONFIRM]** keep nullable `legacy_direction` for imported rows/migration traceability); revise `status`/`custody_state` checks; add/confirm `external_reference/original_reference`, due/priority fields as needed.
- `document_movements`: expand `movement_type` enum/check; ensure sender/receiver/action/remarks/timestamps/immutable.
- `document_receipts`: keep if receive remains explicit; otherwise replace with receive movement semantics. **[PROPOSED]** keep explicit receive record/event.
- `reference_formats`: update default tracking template to `{dept}/{year}/{seq}`.
- `number_sequences`: support dept/year scope; legacy sequences preserved.

### 7.3 Final Filing database design (proposed, for review — no migration yet)

#### Design principles

- **Workspace-first scope.** `workspace_id` is the mandatory boundary for filing data. Every filing query must be scoped to an authorised workspace.
- **Central Records exclusivity.** Only Records Officer operational role/capabilities map to Central Records workspace.
- **No cross-workspace access.** No shared workspace membership, no cross-workspace browse/search, no automatic visibility.
- **Submission is a workflow, not access.** `file_submissions` connects departments to Central Records by explicit records; it never grants workspace access.
- **Submission != ownership transfer.** Submission records capture intent/type; departmental source record remains owned by departmental workspace unless a separate authorised transfer workflow occurs.
- **Post-acceptance isolation.** Records Officer creates/links Central Records file after acceptance. Submitter sees acknowledgement/outcome metadata only, never the Central Records file.
- **No employee users.** Borrowers/external persons are reference data, not `users` rows.

#### Entity relationship summary

| Table | Key columns (proposed) | Relationships / notes |
|---|---|---|
| `filing_workspaces` | `id`, `code`, `name`, `workspace_type` (`central_records`,`departmental`), `department_id` NULL, `is_active`, timestamps | One Central Records workspace; one departmental workspace per department (proposed). `department_id` FK to `departments` for departmental workspaces. Unique constraints on code/name and one active workspace per department/type policy. |
| `workspace_access_rules` (or role-workspace capability map) | `id`, `workspace_id`, `role_id`/`user_id`, `capability`, `granted_by`, `granted_at`, `revoked_at`, `reason` | Explicit internal access assignments. Must not allow cross-department workspace access except audited exceptional technical access record. |
| `file_types` | `id`, `workspace_id` NULL/global or scoped, `code`, `name`, `is_active`, config | Configurable file types. Scope decision: global with workspace enablement or per-workspace. |
| `file_categories` (evolve `record_categories`) | `id`, `workspace_id`, `parent_id`, `name`, `code`, `is_active`, retention/config | Category tree scoped to workspace. |
| `record_files` (evolve) | `id`, `workspace_id`, `file_type_id`, `category_id`, `file_reference`, `title`, `status`, `owning_department_id`/workspace owner, `current_volume_id`, `physical_location_id`, `opened_at`, `closed_at`, confidentiality/classification fields, timestamps | **Mandatory `workspace_id`**. File reference unique globally by full reference string. Central Records files have Central Records workspace; departmental files have departmental workspace. |
| `file_volumes` | `id`, `record_file_id`, `volume_no`, `status`, `max_folios`, `opened_at`, `closed_at` | Volume 1 created at file creation. `max_folios` configurable; no universal 200. Unique `(record_file_id, volume_no)`. |
| `record_documents` (evolve) | `id`, `record_file_id`, `volume_id`, `title`, `document_date`, `folio_state` (`assigned`,`awaiting_foliation`,`scanned_after_foliation`), `folio_start`, `folio_end`, `physical_only`, `created_by`, timestamps | Document register entry. Folio range nullable only for awaiting-foliation state. |
| `folio_assignments` / folio correction events | `id`, `record_document_id`, `volume_id`, `folio_start`, `folio_end`, `assignment_type`, `assigned_by`, `assigned_at`, `superseded_at`, `reason` | Enforces folio history/corrections. DB/service validation prevents duplicate/overlapping active ranges per volume. |
| `document_versions` / stored files | existing + `record_document_id`, checksum, storage path, mime, size, version, uploaded_by | Electronic capture; scanned-after-foliation links to existing assigned folio range. |
| `file_location_movements` | `id`, `record_file_id`, `from_location`, `to_location`, `moved_by`, `moved_at`, `reason`, `note` | Physical relocation history only; separate from issuance. |
| `file_issuances` | `id`, `record_file_id`, `borrower_name`, `borrower_department`, `borrower_contact/ref`, `issued_by`, `issued_at`, `expected_return_date`, `actual_return_date`, `received_by`, `current_custodian`, `condition_out`, `condition_in`, `remarks`, `status` | Temporary custody. No RMS user account required for borrower. One active issuance per file (partial/conditional unique constraint). Overdue computed. |
| `file_submissions` | `id`, `submission_ref`, `source_workspace_id`, `source_department_id`, `submitted_by_user_id`, `submitted_at`, `received_by_user_id`, `received_at`, `submission_type` (`original`,`copy`,`digital`,`hybrid`), `intent` (`submit_for_filing`,`submit_copy_for_filing`,`transfer_request` etc.), `status`, `decision`, `decision_by_user_id`, `decision_at`, `decision_remarks`, `acknowledgement_sent_at`, `result_central_file_id` NULL, `result_central_document_id` NULL | **Boundary workflow record**. Source is departmental workspace; destination conceptually Central Records. `result_central_file_id` is nullable FK to `record_files` but only set on acceptance; submitters can see acknowledgement metadata, not access target file. |
| `file_submission_items` | `id`, `submission_id`, `source_record_file_id` NULL, `source_record_document_id` NULL, `title`, `description`, `attachment_path/ref`, checksum/metadata | Submitted items/attachments. Source refs are workspace-scoped and not visible to Central Records as general browse access; only through submission context. |
| `file_submission_events` | `id`, `submission_id`, `event_type`, `actor_user_id`, `event_at`, `old_status`, `new_status`, `details` | Immutable submission status/audit history. |
| `file_access_grants` / exceptional technical access | evolve existing or add `exceptional_access_grants` | Explicit, time-bound, justified, audited exceptional access for technical administration. Must not create routine access path. |

#### Workspace boundary rules

| Boundary | Allowed | Not allowed |
|---|---|---|
| Central Records user -> Central Records files | Full operational access per Records Officer permissions | N/A |
| Central Records user -> Departmental workspace | No general/direct access | Browse, search, open, retrieve, modify departmental files |
| Departmental user -> own departmental workspace | Access per scoped role/capabilities | Structure management unless Filing Officer/admin-authorised |
| Departmental user -> other departmental workspace | None | Any access/visibility |
| Departmental user -> Central Records | Create submission; view own-department submission status/acknowledgement | Browse/search/retrieve/open Central Records files, including accepted-result file |
| System Administrator -> any workspace records | Exceptional technical access only: explicitly authorised, justified, time-bound where possible, fully audited | Routine records management, routine browsing, un-audited access |
| Employee -> RMS | None | Any account/access/self-service |

#### Submission relationships and ownership

```text
Departmental Workspace
  record_files/source docs
        |
        | (explicit submission action; no workspace access granted)
        v
file_submissions ----< file_submission_items
        |                  
        ----< file_submission_events (immutable)
        |
        | (Records Officer review)
        +--> rejected/cancelled/returned: outcome + acknowledgement only
        |
        +--> accepted: Records Officer explicitly creates/links
                 Central Records record_file / record_document
                 (result_central_file_id/result_central_document_id)
                         |
                         v
                 Central Records Workspace (isolated)
```

- **Ownership default:** source departmental record remains owned by departmental workspace.
- **Submission type/intent** distinguishes copy submission, original submission, or transfer request. A transfer request requires separate authorised transfer workflow; acceptance alone does not transfer ownership.
- **Submitter visibility:** submission status, timestamps, receiving officer role metadata as policy allows, decision, acknowledgement, and non-sensitive result reference/acknowledgement text. No link/button/access to Central Records file.

#### Access-control enforcement (application + DB)

- **Service layer required:** all filing queries go through workspace-scoped services. No raw unscoped file fetch by ID without workspace authorisation check.
- **Mandatory predicates:** `record_files.workspace_id IN authorised_workspaces` (normally one). Central Records queries exclude departmental workspace IDs.
- **Submission queries:** departmental users filtered by `source_workspace_id/source_department_id = own`; Records Officer filtered to submissions addressed to Central Records. Never join submission visibility to Central Records file content for submitters.
- **Exceptional access:** `exceptional_access_grants` or equivalent with requestor, authoriser, reason, scope, start/end, revoked_at, audit trail. Use only through audited break-glass path.
- **DB constraints/indexes:** unique file reference; FK integrity; check constraints for workspace type/department consistency; unique active issuance per file; non-overlapping folio ranges per volume (constraint/trigger/service transaction); append-only triggers/policies for submission events and audit tables where feasible.
- **Audit:** log actor, role, workspace, action, target, before/after metadata, reason, timestamp, IP/session; include denied access attempts for cross-workspace probes.

#### Migration/implementation note

This is a design for review only. Implementation requires Alembic migrations, service-layer authorization refactor, tests for workspace isolation/submission boundaries, and verified backup before applying to `records_db_v2`.

### 7.4 Proposed database access rules

- **Workspace scope is mandatory.** Every file, volume, document, location movement, issuance and submission query must be scoped by authorised workspace membership. No unscoped file query paths.
- **Central Records isolation.** Records Officer role/capability maps only to Central Records workspace. No direct FK/path grants Central Records visibility into departmental file rows, and no general Central Records query may return departmental workspace records.
- **Departmental isolation.** Departmental users are assigned to their own department workspace only. No row-level access across departmental workspaces.
- **No shared/cross-workspace visibility.** No shared workspace ACLs, no cross-workspace browse/search endpoints, no automatic visibility from submissions/transfers. Any exception must be an explicit, audited workflow object (submission/transfer), not workspace access.
- **Submission boundary.** Departmental users may create/read submission records for their own department; Records Officers may read/process submissions addressed to Central Records. Submission records expose status/history metadata only, not browsing access to source workspace files. Accepted filing into Central Records creates Central Records-owned records through an explicit action.
- **No employee principals.** Employees/borrowers are not represented in `users` for RMS login. Borrower identity is stored as issuance metadata/reference, subject to privacy and audit rules.
- **DB enforcement.** Use FKs, check constraints, unique constraints, and service-layer authorization. Consider DB views or query helpers that require workspace scope to reduce accidental unscoped access.

### 7.5 Data preservation rules

- Do not destroy `records_db` or legacy import evidence.
- Existing imported tracking references remain valid.
- Existing `direction` values mapped to legacy metadata (`legacy_direction` or equivalent) before active removal.
- Existing record/file tables need careful mapping into workspace/volume/folio model.
- All schema changes through Alembic, tested on `records_test`/`records_web_test` and verified backup/restore before production.

---

## 8. Implementation sequence (proposed)

### Phase 3A — Tracking redesign (after inspection and approval)
- Inspect existing tracking workflows/DB/imports/tests.
- Finalize approved state machine and reference format.
- Alembic migrations for tracking workflow changes.
- Registration, dispatch, receive, recall, complete/close/cancel.
- My Inbox / Awaiting Receipt / My Sent / detail timeline.
- Audit and permission tests. No filing-schema side effects.

### Phase 3B — Tracking usability
- Filters/search/dashboard counts/overdue.
- Recall screen.
- Exports and reports.

### Phase 4A — Filing core
- Workspaces, workspace roles/permissions, and strict isolation rules.
- File types/categories, file register.
- File creation with auto reference, Volume 1, physical location.
- File detail and document register.
- Controlled submission model and permissions (submission workflow can be completed in 4A/4B).

### Phase 4B — Folios and documents
- Volume/folio/range management with configurable capacity and warnings.
- Folio states: assigned, awaiting foliation, scanned-after-foliation.
- Upload/register physical docs, preview/download.
- Folio correction with audit.
- Central Records submission review/accept/reject and formal filing into Central Records.

### Phase 4C — Physical operations
- Physical location movement history (separate).
- File issuance/return management and overdue indicators.
- File cover generation.
- Open/close/transfer.

### Phase 5 — Archive/retention
- Archive transfer/retrieve/return.
- Retention schedules, review notifications, disposal approval workflow.

### Phase 6+ — Enhancements
- OCR/searchable PDF, direct scanner SDK integration, duplicate detection, advanced integrity monitoring, barcode/RFID.

---

## 9. Acceptance criteria (minimum)

### Tracking
- [ ] No active `direction` field used by tracking workflow.
- [ ] Existing tracking data/imported references preserved through migration.
- [ ] New tracking references are generated uniquely per configured scope under concurrency.
- [ ] Registration creates immutable history and first dispatch as defined.
- [ ] Forward/receive/recall transitions are atomic and permission-checked.
- [ ] Only current sender can recall eligible in-transit item; admin override is audited if approved.
- [ ] Movement/receipt history is append-only.
- [ ] Completed/closed docs remain in tracking and searchable.
- [ ] Filing implementation introduces no unnecessary changes to working Tracking functionality.

### Filing
- [ ] One file has one permanent filing reference.
- [ ] File references remain organisation-wide distinguishable, including after transfers.
- [ ] File register lists all files with required columns.
- [ ] New file starts at Volume 1; folio capacity is configurable and not hardcoded to 200.
- [ ] Capacity warnings and controlled next-volume creation work.
- [ ] Folio/range assignment is unique, non-overlapping, and consistent for physical/electronic records.
- [ ] Already-foliated physical docs can be registered without generating new folio.
- [ ] Awaiting-foliation and scanned-after-foliation states are supported.
- [ ] Folio corrections preserve audit history; no silent overwrite.
- [ ] Closed files reject new documents unless reopened by authorised user.
- [ ] Physical location movements and file issuance/return histories are separate and auditable.
- [ ] Issued files show borrower, issuing officer, dates, current custodian, condition, and overdue indicator.
- [ ] Controlled submissions preserve submitting department/officer, receiving Records Officer, timestamps, status, and decision.

### Security/Audit
- [ ] Employees have no RMS user accounts or direct system access, including Personal Files.
- [ ] Central Records is accessible only to Records Officers (and explicitly authorised system administration paths).
- [ ] Departmental workspaces are isolated from each other and from Central Records in both directions.
- [ ] No shared workspace browsing or automatic cross-workspace visibility exists.
- [ ] Document submission/transfer is the only permitted cross-boundary workflow and grants no Central Records browsing access.
- [ ] Confidential/personal access enforced by classification/clearance/grants/workspace scope, not category name.
- [ ] Departmental Filing Officer authority is scoped and permissioned.
- [ ] Sensitive actions create audit rows.
- [ ] Unauthorized actions return 403 and do not mutate state.

---

## 10. Decisions required before implementation

1. **Tracking reference format:** Accept `DEPT/YYYY/SEQ5` default and store paper/original number in `external_reference`?
2. **Receive model:** Keep explicit Receive step (`forward` => `in_transit`, `receive` => `held`)?
3. **Recall override:** Sender-only by default, with audited Records Officer/System Admin override?
4. **Legacy direction:** Remove active use; keep nullable `legacy_direction` for imported rows/migration traceability?
5. **File reference format/uniqueness:** Accept `PREFIX/SEQ/YYYY`, permanent references, organisation-wide uniqueness, collision-safe departmental prefixes?
6. **Volume capacity default:** No universal 200; what configurable default should UI suggest (if any)?
7. **Folio practice configuration:** Should folio unit be configurable per workspace/file type/volume (page, document, sheet, custom)?
8. **File issuance rules:** Who may issue/receive returns? Can a borrower be external/non-user? Is issue allowed for closed/archived files?
9. **Departmental workspaces:** Auto-create one workspace per department, with Records Officer/Admin management?
10. **Submission workflow details:** Which departmental roles may submit to Central Records? What statuses/notifications are visible to submitters? Can rejected submissions be revised/resubmitted? What metadata/attachments are required?

---

## 11. Recommended defaults summary (for review only — not approved)

- **Tracking ref:** `DEPT/YYYY/00001`, yearly reset, per department, legacy refs preserved.
- **Custody:** `forward` => `in_transit`; `receive` => `held` in destination queue. Receipt is explicit.
- **Recall:** current sender only while unreceived; audited admin override.
- **No direction:** remove from active model; preserve legacy value as `legacy_direction`.
- **Filing ref:** `PREFIX/001/2026`, configurable, permanent, organisation-wide distinguishable.
- **Filing model:** workspace + file type + category + file + volume + folio range/state.
- **Access model:** internal RMS only; no employee accounts. Central Records exclusive to Records Officer. Departmental workspaces isolated per department; Central Records has no general/direct departmental access.
- **Submission:** department-to-Central Records only through explicit submission workflow; no shared workspace browsing or cross-workspace visibility.
- **Departmental workspaces:** auto-create one workspace per department; Records Officer/Admin can manage mappings/configuration.
- **Issuance:** separate from location movement; full borrower/condition/overdue history. Borrowers are not RMS users.
- **MVP defer:** OCR, direct scanner SDK integration, advanced duplicate detection, automated retention disposal, advanced integrity monitoring.
- **Keep now:** file register, open/close, configurable volume/folio integrity, location history, issuance/return, submission workflow, document register, physical location, basic upload/preview, audit, file cover generation (Phase 4C).

*Draft revised for review; no defaults are approved until explicitly confirmed by the user.*