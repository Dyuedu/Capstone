# ROSTER_DOCUMENTATION_EDS

## Document Control

- **Document ID:** `VENTOURKIDS-ROSTER-IMP-004`
- **Owner:** Architecture / Backend Lead
- **Reviewer:** Product Owner, Data Privacy Reviewer, QA Lead
- **Status:** Ready for Test Spec

### Changelog

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | 2026-06-24 | BMAD Architect + Technical Writer | Initial MVP EDS for roster import, student records, and supporting documentation |

## 1. Module Overview

This EDS covers:

- roster import and repair
- student-tour participation records
- parent/school supporting documentation related to roster/linking readiness
- handoff outputs required by parent-linking, consent, and operation planning

This document intentionally combines **roster + documentation** because current MVP flows tie roster correctness to documentation readiness and later child-linking/consent flows.

## 2. Scope / Out of Scope

### In Scope

- roster batch import
- duplicate/error review
- student participation mapping
- supporting document upload metadata and review hooks
- roster-side data masking
- document references used in child-linking / authorization readiness

### Out of Scope

- dynamic parent consent override
- public student self-registration
- universal document workflow engine
- OCR/extraction automation beyond metadata capture

## 3. Source of Truth

- PRD: FR-9, FR-12, FR-21, sensitive data governance
- UX:
  - booking confirmation + roster upload
  - parent child linking / document submission
- Architecture:
  - roster/student
  - parent-linking
  - document
  - consent
- Project Context

## 4. Related PRD Sections

- `§4.3 School Booking, Roster & Operation Planning`
- `§4.4 School-Managed Authorization`
- `§4.7 Parent Portal & Observer Monitoring`
- `§6 Sensitive Data Governance`

## 5. Related BR

- `BR-ROSTER-001`: School Representative owns school roster submission for booking scope.
- `BR-ROSTER-002`: Parent cannot bulk update school roster.
- `BR-ROSTER-003`: Sensitive identifiers must be masked and access-scoped.
- `BR-ROSTER-004`: Document references must not leak outside authorized viewers.
- `BR-ROSTER-005`: Roster import errors must be repairable before downstream operational use.

## 6. Related UC

- `UC-ROSTER-001` Upload roster
- `UC-ROSTER-002` Review and repair roster import errors
- `UC-ROSTER-003` Read student record in scope
- `UC-DOC-001` Upload supporting document
- `UC-DOC-002` Review supporting document metadata

## 7. Related ADR

- `ADR-001` Modular monolith
- `ADR-007` RBAC four-layer enforcement
- `ADR-010` Sensitive binaries in object storage

## 8. Traceability Matrix

| EDS Item | PRD / BR / UC / ADR / NFR |
|---|---|
| Roster import batch | FR-9, UC-ROSTER-001 |
| Roster repair flow | FR-9, BR-ROSTER-005 |
| Student participation record | FR-9, FR-10 |
| Document metadata / storage refs | FR-12, FR-21, UC-DOC-001 |
| Masked sensitive identity view | Sensitive governance, BR-ROSTER-003 |

## 9. NFR / SLA

- Roster import validation should complete with actionable result, not opaque failure.
- Bulk import should not expose raw PII in error logs.
- Document metadata retrieval must be access-controlled.

## 10. Static Model

```plantuml
@startuml
class RosterImportBatch
class RosterImportError
class Student
class StudentTourParticipation
class DocumentRecord
class RosterService
class DocumentService

RosterService --> RosterImportBatch
RosterService --> RosterImportError
RosterService --> Student
RosterService --> StudentTourParticipation
DocumentService --> DocumentRecord
@enduml
```

## 11. Sequence Diagram

```plantuml
@startuml
actor "School Representative" as SR
participant "RosterController" as C
participant "RosterService" as S
database DB

SR -> C: POST /bookings/{id}/roster-imports
C -> S: importRoster(fileRef, bookingId, actor)
S -> DB: create import batch
S -> DB: validate rows, store errors
S -> DB: create/update student + participation records
S --> C: import result summary
C --> SR: ApiResponse.success(...)
@enduml
```

## 12. Domain Events

- `roster.import.started`
- `roster.import.completed`
- `roster.import.failed`
- `roster.student.updated`
- `document.uploaded`
- `document.reviewed`

## 13. API Specification

### Confirmed MVP Contract

- `POST /api/v1/bookings/{bookingId}/roster-imports`
- `GET /api/v1/roster-imports/{importId}`
- `POST /api/v1/roster-imports/{importId}/repair`
- `GET /api/v1/bookings/{bookingId}/students`
- `GET /api/v1/students/{studentId}`
- `POST /api/v1/documents/upload-init`
- `POST /api/v1/documents`
- `GET /api/v1/documents/{documentId}`
- `POST /api/v1/documents/{documentId}/review`

### Proposed Contract (needs review)

- `GET /api/v1/students/{studentId}/documents` - PROPOSED - DO NOT INCLUDE IN MVP STORY UNLESS APPROVED.
- Parent child-summary and parent document browsing stories are blocked until Parent Linking EDS and Consent EDS exist.

## 14. DTO Contract

### Request DTOs

- `RosterImportRequest`
  - file reference
  - bookingId
- `RosterRepairRequest`
  - corrected rows / mapping decisions
- `DocumentCreateRequest`
  - object key/reference
  - document type
  - studentId or parentLinkContext
  - note
- `DocumentReviewRequest`
  - status
  - reviewerNote

### Response DTOs

- `RosterImportSummaryResponse`
- `RosterImportErrorResponse`
- `StudentSummaryResponse`
- `StudentDetailResponse`
- `DocumentResponse`

### Validation Notes

- reject malformed roster columns
- reject missing minimum identifiers required by booking/school policy
- never echo raw sensitive values unnecessarily in validation error payload

## 15. Service Contract

```java
public interface RosterApplicationService {
    RosterImportSummaryResponse importRoster(UUID bookingId, RosterImportRequest request, ActorContext actor);
    RosterImportSummaryResponse getImport(UUID importId, ActorContext actor);
    RosterImportSummaryResponse repairImport(UUID importId, RosterRepairRequest request, ActorContext actor);
    Page<StudentSummaryResponse> listStudents(UUID bookingId, ActorContext actor);
    StudentDetailResponse getStudent(UUID studentId, ActorContext actor);
}

public interface DocumentApplicationService {
    UploadInitResponse initUpload(DocumentUploadInitRequest request, ActorContext actor);
    DocumentResponse create(DocumentCreateRequest request, ActorContext actor);
    DocumentResponse get(UUID documentId, ActorContext actor);
    DocumentResponse review(UUID documentId, DocumentReviewRequest request, ActorContext actor);
}
```

## 16. Repository / Data Access Contract

- `RosterImportBatchRepository`
- `RosterImportErrorRepository`
- `StudentRepository`
- `StudentTourParticipationRepository`
- `DocumentRepository`

Rules:

- document binaries belong in object storage
- repositories do not generate signed URLs without service/policy layer

## 17. Database Table / Entity Impact

Expected tables/entities:

- `roster_import_batch`
- `roster_import_error`
- `student`
- `student_tour_participation`
- `document_record`
- optional `document_review`

### Migration Notes

- Any new identifier column must be reviewed against masking and retention policies.
- Do not add columns for unrestricted parent self-booking or QR attendance flows.

### Rollback Note

- If import schema migration fails, freeze import endpoint and preserve existing student rows.

## 18. Error Codes

- `ROSTER_IMPORT_INVALID_FILE`
- `ROSTER_IMPORT_VALIDATION_FAILED`
- `ROSTER_IMPORT_ACCESS_DENIED`
- `ROSTER_IMPORT_NOT_FOUND`
- `STUDENT_NOT_FOUND`
- `STUDENT_ACCESS_DENIED`
- `DOCUMENT_ACCESS_DENIED`
- `DOCUMENT_NOT_FOUND`
- `DOCUMENT_INVALID_TYPE`

## 19. Authorization Matrix

| Action | Parent | Teacher | School Rep | Sales Staff | Tour Operator | Tour Guide | Tour Manager | Admin |
|---|---|---|---|---|---|---|---|---|
| Upload roster | No | No | Yes | No | No | No | No | Yes |
| Repair roster import | No | No | Yes | No | No | No | No | Yes |
| View booking student list | Own child summary only later | Limited school/tour scope | Yes | Limited commercial view only if approved | Yes | Assigned scope only | Yes | Yes |
| Upload supporting document | Own scope only where policy allows | Limited | Yes | No | No | No | Limited review | Yes |
| Review supporting document | No | Limited if approved workflow | Yes for school-scope review | No | No | No | Yes | Yes |

## 20. Sensitive Data Handling

- CCCD/fallback identifiers are high sensitivity.
- Parent documents and student identifiers are not to be logged in raw form.
- Student detail endpoints must return role-appropriate masked fields.
- Document download/access must be signed/proxied and audited.

## 21. Audit Logging Rule

Emit audit events for:

- roster import create
- roster repair
- student record update
- document upload
- document review
- document access where sensitivity policy requires

## 22. Offline Behavior

- Roster and document administrative operations are online-only.
- No offline bulk roster import in MVP.

## 23. Implementation Steps

1. Define roster import file schema and validation map.
2. Implement import batch + error persistence.
3. Implement repair workflow.
4. Implement student participation read model.
5. Implement document metadata + upload init contract.
6. Add masking and audit hooks.

## 24. Rollback / Incident Runbook

- If bad import corrupts student mapping:
  - freeze downstream planning for affected booking
  - inspect import batch + error records
  - restore from pre-import snapshot/admin repair path
- If document visibility leak occurs:
  - revoke signed access
  - audit all accesses
  - patch authorization filter

## 25. Test Scenarios

### Unit

- roster row validation
- duplicate detection
- masking of student identifiers

### Integration

- upload roster -> persist batch -> create errors -> repair -> persist clean result
- create document metadata -> review status update

### Security

- parent uploading school roster -> 403
- unauthorized actor reading unrelated student detail -> 403
- unauthorized actor reading document -> 403

### Audit

- roster import emits audit event
- document access/review emits audit event as required

## 26. Verification Method

- JUnit 5 + Mockito
- MockMvc
- Testcontainers PostgreSQL for import workflow persistence
- object-storage contract mocked at adapter boundary

## 27. API Verification Samples

```http
POST /api/v1/bookings/booking-uuid-001/roster-imports
Authorization: Bearer <school-representative-token>
Content-Type: application/json

{
  "fileRef": "object-storage-key-from-upload-init",
  "sourceFileName": "grade-5-roster.xlsx",
  "idempotencyKey": "school-001-booking-001-roster-v1"
}
```

Expected:

- `200`
- import summary with counts and error references

```http
GET /api/v1/students/student-uuid-001
Authorization: Bearer <unrelated-parent-token>
```

Expected:

- `403`

## 28. AI Prompt Constraints

- Do not expose roster entity directly as API.
- Do not return raw CCCD/fallback identifiers except where explicitly reviewed and masked.
- Do not add parent self-service roster mutation.
- Do not skip document audit logging on sensitive access paths.

## 29. Wave 1 Readiness Fix Addendum

This addendum supersedes shorthand endpoint, DTO, DB, upload-flow, and test language above when a conflict exists.

### 29.1 Red Gate Evidence Requirement

Dev Agent must not implement or modify production code for Roster/Documentation before Red Gate evidence exists.

Required failing test categories before implementation:

| Category | Minimum failing cases | Expected command | Evidence location |
|---|---|---|---|
| Unit | ROS-TC-001 roster schema validation, ROS-TC-002 duplicate row detection, ROS-TC-003 masking of identifiers | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/roster/evidence/red-gate/ROSTER_RED_GATE.md` |
| Integration | ROS-TC-004 upload-init + fileRef roster import, ROS-TC-005 repair workflow, ROS-TC-006 document metadata review | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/roster/evidence/red-gate/ROSTER_RED_GATE.md` |
| Security | ROS-TC-007 parent roster upload -> 403, ROS-TC-008 unrelated student detail -> 403, ROS-TC-009 unauthorized document read -> 403 | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/roster/evidence/red-gate/ROSTER_RED_GATE.md` |
| Audit | ROS-TC-010 roster import audit, ROS-TC-011 document access/review audit | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/roster/evidence/red-gate/ROSTER_RED_GATE.md` |
| Migration | ROS-TC-012 roster/document tables, indexes, idempotency, and retention linkage | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/roster/evidence/red-gate/ROSTER_RED_GATE.md` |

Red Gate evidence must include failing output, test IDs, command used, and confirmation that no production code was created before Red Gate capture.

### 29.2 MVP Upload Flow Decision

MVP document and roster file ingestion uses **upload-init + file-reference**.

Flow:

1. Client requests `POST /api/v1/documents/upload-init` or module-specific upload-init if later approved.
2. Client uploads binary to object storage using the returned signed target.
3. Client calls `POST /api/v1/bookings/{bookingId}/roster-imports` or `POST /api/v1/documents` with a file reference.

Multipart upload is not part of Wave 1 MVP contract for roster/document stories. If multipart is later needed, it must be added as a separate approved contract with security and size-limit tests.

### 29.3 Roster Import File Schema

Accepted MVP file type: XLSX or CSV as configured by adapter; file must be referenced by object key, not inline body.

Required roster columns:

| Column | Type | Required | Validation | Sensitive class |
|---|---|---:|---|---|
| student_code | String | Yes | Unique within booking; max 64 chars | Student roster identifier |
| full_name | String | Yes | 1..255 chars | PII |
| date_of_birth | LocalDate | Conditional | Required if fallback linking policy uses DOB | Sensitive PII |
| class_name | String | Optional | Max 100 chars | Internal |
| school_notes | String | Optional | Max 500 chars; no medical free-text unless policy approves | Sensitive if present |
| fallback_identifier | String | Conditional | Required only if school policy requires non-CCCD linking fallback; masked at rest/read | Sensitive PII |
| cccd_last4 | String | Optional | Exactly 4 digits if provided; full CCCD must not be imported in roster MVP unless policy approves | Sensitive PII |
| guardian_hint | String | Optional | Max 255 chars; no raw document content | Sensitive if present |

Row-level validation output:

| Field | Java type | Required | Example |
|---|---|---:|---|
| rowNumber | Integer | Yes | `12` |
| fieldName | String | Yes | `date_of_birth` |
| errorCode | String | Yes | `ROSTER_IMPORT_VALIDATION_FAILED` |
| message | String | Yes | `Date of birth is required by linking policy` |
| maskedValue | String | Optional | `****1990` |
| severity | String | Yes | ERROR, WARNING |

### 29.4 Import Idempotency and Dependency Boundaries

| Rule | Contract |
|---|---|
| Idempotency key | `RosterImportRequest.idempotencyKey` is required for import create. Unique per booking + actor + key. |
| Duplicate file | Same idempotency key returns existing import summary; different key may create a new import batch. |
| Repair idempotency | Repair requests include `repairVersion`; stale repair version returns ROSTER_IMPORT_VALIDATION_FAILED. |
| Parent child summary | Blocked until Parent Linking EDS and Consent EDS exist. |
| Parent document browsing | Blocked until Parent Linking EDS and Consent EDS exist. |
| Consent dependency | Roster can prepare student records but cannot grant consent or selected tracker authorization. |

### 29.5 Exact Authorization Scope Predicates

| Action | Predicate |
|---|---|
| Upload roster | Actor is School Representative for booking.schoolId or Admin. |
| Repair roster import | Actor is School Representative for booking.schoolId or Admin. |
| View booking student list | Actor is Admin, School Representative for booking.schoolId, Tour Operator Staff/Tour Manager assigned to booking/tour, or Tour Guide assigned to group after operation planning. Parent path is blocked until Parent Linking/Consent EDS. |
| View student detail | Actor passes school scope, assigned tour scope, own linked child scope after Parent Linking/Consent EDS, or Admin. |
| Upload supporting document | Actor has own linked child scope after Parent Linking EDS, School Representative school scope, Tour Manager approved review scope, or Admin. Parent path blocked until dependency EDS exists. |
| Review supporting document | Actor is School Representative in school scope, Tour Manager assigned scope, or Admin. |
| Staff-only sensitive operation | Staff role plus school/assigned-tour scope; role alone is insufficient. |

### 29.6 Expanded DTO Contract

| DTO | Field | Java type | Required | Validation / enum | Masking behavior | Example |
|---|---|---|---:|---|---|---|
| RosterImportRequest | fileRef | String | Yes | Object storage key from upload-init | Never exposes signed URL in audit | `rosters/booking-001/v1.xlsx` |
| RosterImportRequest | sourceFileName | String | Yes | .xlsx or .csv; max 255 chars | Display only | `grade-5-roster.xlsx` |
| RosterImportRequest | idempotencyKey | String | Yes | Unique per booking/actor/key | Not sensitive | `school-001-booking-001-roster-v1` |
| RosterRepairRequest | repairVersion | Long | Yes | Must match current import version | N/A | `2` |
| RosterRepairRequest | correctedRows | List<RosterCorrectedRow> | Yes | Max batch size by policy | Sensitive fields masked in logs | `[...]` |
| DocumentUploadInitRequest | fileName | String | Yes | Allowed extension by policy | Display only | `parent-consent.pdf` |
| DocumentUploadInitRequest | contentType | String | Yes | PDF/JPEG/PNG or approved type | N/A | `application/pdf` |
| DocumentUploadInitRequest | sizeBytes | Long | Yes | >0 and <= policy limit | N/A | `1048576` |
| DocumentCreateRequest | objectKey | String | Yes | Returned by upload-init | Never public raw bucket path | `documents/abc.pdf` |
| DocumentCreateRequest | documentType | String | Yes | PARENT_ID, SCHOOL_AUTHORIZATION, MEDICAL_NOTE_REF, OTHER_APPROVED | Sensitive by type | `SCHOOL_AUTHORIZATION` |
| DocumentCreateRequest | studentId | UUID | Optional | Required for student-scoped document | Mask by role | `33333333-3333-3333-3333-333333333333` |
| DocumentCreateRequest | parentLinkContext | UUID | Optional | Only after Parent Linking EDS | Blocked for Wave 1 stories | `44444444-4444-4444-4444-444444444444` |
| DocumentReviewRequest | status | String | Yes | PENDING_REVIEW, APPROVED, REJECTED, NEEDS_REPLACEMENT, REMOVED | No raw document content | `APPROVED` |
| DocumentReviewRequest | reviewerNote | String | Optional | Max 1000 chars, no raw PII | Mask in non-admin views | `Document is readable` |
| StudentSummaryResponse | studentId | UUID | Yes | Existing student | Visible only in scope | `33333333-3333-3333-3333-333333333333` |
| StudentSummaryResponse | displayName | String | Yes | Existing student | Full or masked by role | `Nguyen V. A` |
| StudentDetailResponse | fallbackIdentifierMasked | String | Conditional | Masked only | Never raw | `****-1234` |
| DocumentResponse | downloadUrl | String | Conditional | Short-lived signed/proxied URL only if authorized | Never in audit logs | `https://signed-url.example.test/...` |

Example roster import request:

~~~json
{
  "fileRef": "rosters/booking-001/v1.xlsx",
  "sourceFileName": "grade-5-roster.xlsx",
  "idempotencyKey": "school-001-booking-001-roster-v1"
}
~~~

Example error response:

~~~json
{
  "success": false,
  "data": null,
  "error": {
    "code": "ROSTER_IMPORT_VALIDATION_FAILED",
    "message": "Roster contains validation errors"
  }
}
~~~

### 29.7 DB / Migration-Grade Contract

| Table | Columns / types | Constraints and indexes | Notes |
|---|---|---|---|
| roster_import_batch | id UUID PK, booking_id UUID not null, file_ref varchar not null, source_file_name varchar not null, idempotency_key varchar not null, status varchar not null, total_rows int, valid_rows int, error_rows int, created_by UUID, created_at timestamp, updated_at timestamp, version bigint | unique(booking_id, created_by, idempotency_key), index(booking_id,status), index(created_at) | Status enum: RECEIVED, VALIDATING, NEEDS_REPAIR, VALIDATED, APPLIED, FAILED. |
| roster_import_error | id UUID PK, import_id UUID FK, row_number int, field_name varchar, error_code varchar, message varchar, masked_value varchar, severity varchar | index(import_id), index(error_code), unique(import_id,row_number,field_name,error_code) | No raw sensitive values. |
| student | id UUID PK, school_id UUID not null, student_code varchar not null, full_name varchar not null, date_of_birth date null, fallback_identifier_hash varchar null, fallback_identifier_masked varchar null, cccd_last4 varchar null, created_at timestamp, updated_at timestamp, anonymized_at timestamp null, version bigint | unique(school_id, student_code), index(school_id), index(fallback_identifier_hash) | Store hash/masked fallback, not raw identifier. |
| student_tour_participation | id UUID PK, student_id UUID FK, booking_id UUID FK, status varchar not null, group_id UUID null, created_at timestamp, updated_at timestamp | unique(student_id, booking_id), index(booking_id,status), index(group_id) | Status enum: IMPORTED, CONFIRMED, REMOVED, ARCHIVED. |
| document_record | id UUID PK, object_key varchar not null, document_type varchar not null, student_id UUID null, booking_id UUID null, parent_link_context UUID null, status varchar not null, uploaded_by UUID, reviewed_by UUID null, reviewed_at timestamp null, retention_until timestamp null, archived_at timestamp null, removed_at timestamp null, created_at timestamp, updated_at timestamp, version bigint | index(student_id), index(booking_id), index(status), index(retention_until), unique(object_key) | Object storage binary, DB metadata only. |
| document_review | id UUID PK, document_id UUID FK, status varchar not null, reviewer_note varchar(1000), reviewer_id UUID not null, created_at timestamp | index(document_id), index(reviewer_id), index(status) | Append review history; latest status also denormalized on document_record. |

Retention linkage:

- Document retention policy is sourced from Policy/Configuration EDS when available.
- Until then, `retention_until` must be nullable and set by configuration, not hardcoded.
- Archive/Report module owns final archival movement; roster/document module only marks archive-ready metadata.

Rollback-safe behavior:

- Failed import migration must preserve existing student rows and block new import.
- Failed document migration must revoke new signed access and keep metadata read-only until fixed.

### 29.8 Named Test Scenario IDs

| ID | Type | Scenario |
|---|---|---|
| ROS-TC-001 | Unit | Roster schema validation detects missing required columns. |
| ROS-TC-002 | Unit | Duplicate student_code in booking is reported as row-level error. |
| ROS-TC-003 | Unit | CCCD/fallback identifiers are masked in validation output. |
| ROS-TC-004 | Integration | Upload-init + fileRef roster import persists batch and errors. |
| ROS-TC-005 | Integration | Repair workflow validates version and updates batch. |
| ROS-TC-006 | Integration | Document metadata create and review status update persist correctly. |
| ROS-TC-007 | Security | Parent roster upload returns 403. |
| ROS-TC-008 | Security | Unrelated actor reading student detail returns 403. |
| ROS-TC-009 | Security | Unauthorized document read returns 403. |
| ROS-TC-010 | Audit | Roster import emits audit event without raw PII. |
| ROS-TC-011 | Audit | Document access/review emits audit event. |
| ROS-TC-012 | Migration | Roster/document tables, indexes, idempotency unique key, and retention columns exist. |

### 29.9 Open Questions

- Confirm accepted roster file extensions for MVP adapter: XLSX only or XLSX + CSV.
- Confirm fallback identifier policy after Parent Linking EDS.
- Confirm whether parent document upload is included in first roster/document story or blocked until Parent Linking EDS.

### 29.10 EDS Readiness Summary

| Item | Status |
|---|---|
| Status | Ready for Test Spec |
| Remaining blockers | Parent child-summary/document browsing stories remain blocked until Parent Linking EDS + Consent EDS. Proposed student-documents endpoint excluded. |
| Required Test Spec file | `04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md` |
| Red Gate required | Yes |
| Dev Agent allowed | No until Test Spec + Red Gate evidence exists. |
