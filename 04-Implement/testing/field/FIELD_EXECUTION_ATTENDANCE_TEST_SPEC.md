# Field Execution & Attendance Test Spec

**Document ID:** `VTK-TS-FLD-001`
**Owner/Reviewer:** BMAD QA Architect
**Status:** DRAFT

## 1. Metadata & Test Basis
- **Related Stories:** FLD-001 Tour Guide views assigned tour, FLD-002 Tour Guide selects current checkpoint/activity, FLD-003 Tour Guide confirms manual attendance/headcount, FLD-004 Teacher confirms manual headcount for assigned students, FLD-005 Teacher creates student status note, FLD-006 Teacher confirms final handover, FLD-007 Tour Guide reports incident, FLD-008 Field actions produce audit logs, FLD-009 Attendance/headcount records are protected from unauthorized roles, FLD-010 QR attendance must not be introduced
- **Related EDS Sections:** `FIELD_EXECUTION_ATTENDANCE_EDS`
- **Related PRD/BR/UC/NFR:** FR-14, FR-15, FR-16, FR-35
- **Test Basis:** Verify functional bounds, RBAC guards, and error cases for Field Execution & Attendance.
- **Implementation Warning:** Implementation is not authorized by this Test Spec. This document is for planning and review only. Implementation remains blocked until Test Spec Review PASS and future Red Gate Evidence PASS for the selected module.

## 2. Test Conditions
- Must enforce strict role-based access.
- Must throw explicitly expected errors for invalid or unauthorized input.
- Database must roll back properly on failed mutations.

## 3. Test Case Specification

### FLD-TC-001: Manual Headcount Confirmation
- **Related Story:** FLD-003, FLD-004
- **Related AC:** AC-FLD-003-03, AC-FLD-003-04, AC-FLD-004-03, AC-FLD-004-04
- **Related AC text:** Actor: Tour Guide/Teacher | Precondition: Authorized | Action: Creates manual headcount
- **Related EDS clause:** FLD-CTR-01
- **Objective:** Verify Teacher/Guide can submit numeric headcount.
- **Preconditions:** Tour is active. User has GUIDE or TEACHER role assigned to the tour.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story FLD-003 AC AC-FLD-003-03; EDS FLD-CTR-01
- **Test type:** Integration
- **Security/audit relevance:** Yes, requires 403 checks and audit emit.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:**
  1. Login as unauthenticated user and POST to headcount. Verify 401 unauthenticated access is rejected.
  2. Login as unauthorized role (e.g. Parent) and POST. Verify 403 unauthorized role.
  3. Login as Teacher assigned to a different group (school/tour scope violation). Verify 403.
  4. Login as valid Teacher for the group. POST manual headcount creation. Verify 200 OK.
  5. Login as valid Teacher and submit teacher group-scoped headcount confirmation. Verify 200 OK.
  6. Check audit logs to ensure headcount creation and confirmation audit event verification succeeds.

### FLD-TC-002: Offline Sync Conflict Resolution (Last-Write-Wins)
- **Related Story:** FLD-003
- **Related AC:** AC-FLD-003-03
- **Related AC text:** Offline: Queued for sync
- **Related EDS clause:** FLD-CTR-08
- **Objective:** Verify batched sync resolves conflicts correctly based on device timestamp.
- **Preconditions:** Two payloads for same headcount key, different device timestamps.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story FLD-003 AC AC-FLD-003-03; EDS FLD-CTR-08
- **Test type:** Unit
- **Security/audit relevance:** No.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Server receives payload A (timestamp T1).
  2. Server receives payload B (timestamp T2 > T1).
  3. Server receives payload C (timestamp T3 < T2).
  4. Verify Last-Write-Wins logic resolves to Payload B.

### FLD-TC-004: Select Current Checkpoint
- **Related Story:** FLD-001, FLD-002
- **Related AC:** AC-FLD-001-01, AC-FLD-001-02, AC-FLD-002-01, AC-FLD-002-02
- **Related AC text:** Actor: Tour Guide | Precondition: Assigned to tour | Action: Selects current checkpoint
- **Related EDS clause:** FLD-CTR-02
- **Objective:** Verify Tour Guide can select active checkpoint.
- **Preconditions:** Active tour, Guide assigned.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story FLD-001 AC AC-FLD-001-02; EDS FLD-CTR-02
- **Test type:** Integration
- **Security/audit relevance:** Yes, 403 checks.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. GET assigned tours as Guide. Verify assigned tour visibility is enforced.
  2. POST to select next logical checkpoint for checkpoint/activity selection. Verify 200 OK.
  3. POST with unauthorized guide. Verify 403.
  4. Verify checkpoint selection audit event is generated.

### FLD-TC-005: Create Student Status Note
- **Related Story:** FLD-005
- **Related AC:** AC-FLD-005-05
- **Related AC text:** Actor: Teacher | Precondition: Authorized | Action: Creates student status note
- **Related EDS clause:** FLD-CTR-03
- **Objective:** Verify Teacher can attach note to student.
- **Preconditions:** Assigned Teacher.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story FLD-005 AC AC-FLD-005-05; EDS FLD-CTR-03
- **Test type:** Integration
- **Security/audit relevance:** Yes.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Teacher POST to create student status note. Verify 200 OK and note is saved.
  2. Unauthorized GET request. Verify sensitive child/student data masking or scope-limitation is enforced.
  3. Verify audit event for note creation.

### FLD-TC-006: Final Handover Confirmation
- **Related Story:** FLD-006
- **Related AC:** AC-FLD-006-06
- **Related AC text:** Actor: School Rep | Precondition: Authorized | Action: Confirms final handover
- **Related EDS clause:** FLD-CTR-04
- **Objective:** Verify School Rep can confirm final handover.
- **Preconditions:** Tour ending.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story FLD-006 AC AC-FLD-006-06; EDS FLD-CTR-04
- **Test type:** Integration
- **Security/audit relevance:** Yes.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Guide attempts to confirm final handover. Verify 403 (School Rep required).
  2. School Rep submits final handover confirmation. Verify 200 OK.
  3. Verify handover audit event.

### FLD-TC-007: Jump to Incident Report
- **Related Story:** FLD-007
- **Related AC:** AC-FLD-007-07
- **Related AC text:** Actor: Tour Guide | Precondition: Authorized | Action: Reports incident
- **Related EDS clause:** FLD-CTR-05
- **Objective:** Verify UI linkage/API accessibility to emergency endpoints from field.
- **Preconditions:** Active tour.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story FLD-007 AC AC-FLD-007-07; EDS FLD-CTR-05
- **Test type:** Integration
- **Security/audit relevance:** Yes.
- **Red Gate expectation:** Handled in Emergency tests.
- **Steps:** 
  1. Guide submits incident report creation payload. Verify 200 OK.
  2. Verify incident contains reporter, timestamp, and context.

### FLD-TC-008: QR Attendance Prohibition
- **Related Story:** FLD-010
- **Related AC:** AC-FLD-010-07
- **Related AC text:** Negative case: QR attendance is not used
- **Related EDS clause:** FLD-CTR-06
- **Objective:** Verify no QR endpoints exist.
- **Preconditions:** Codebase ready.
- **Test data classification:** None
- **Oracle source:** Story FLD-010 AC AC-FLD-010-07; EDS FLD-CTR-06
- **Test type:** Security/Architecture Review
- **Security/audit relevance:** Yes.
- **Red Gate expectation:** N/A.
- **Steps:** 
  1. Scan routing configurations for any QR attendance mappings.
  2. Verify QR attendance prohibition is absolute. Zero matches found.

### FLD-TC-009: Field Action Audit
- **Related Story:** FLD-008, FLD-009
- **Related AC:** AC-FLD-008-01, AC-FLD-009-01
- **Related AC text:** Audit: Read event logged
- **Related EDS clause:** FLD-CTR-07
- **Objective:** Verify all field mutations log audit trails and unauthorized access is blocked.
- **Preconditions:** Tour data exists.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story FLD-008 AC AC-FLD-008-01; EDS FLD-CTR-07
- **Test type:** Integration
- **Security/audit relevance:** Yes.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Send valid mutation. Verify audit event verification passes.
  2. PARENT tries to view raw attendance records. Verify 403 Forbidden.
  3. Verify sensitive data masking prevents PII leaks.

## 4. Execution Plans
### Acceptance Criteria to Test Case Mapping

| Story ID | AC ID | AC text | Test Case ID(s) | Test type | Oracle source | Coverage status | Notes |
|---|---|---|---|---|---|---|---|
| FLD-001 | AC-FLD-001-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-001 AC AC-FLD-001-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-001 | AC-FLD-001-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-001 AC AC-FLD-001-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-001 | AC-FLD-001-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-001 AC AC-FLD-001-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-001 | AC-FLD-001-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-001 AC AC-FLD-001-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-001 | AC-FLD-001-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-001 AC AC-FLD-001-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-001 | AC-FLD-001-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-001 AC AC-FLD-001-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-001 | AC-FLD-001-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-001 AC AC-FLD-001-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |
| FLD-002 | AC-FLD-002-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-002 AC AC-FLD-002-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-002 | AC-FLD-002-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-002 AC AC-FLD-002-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-002 | AC-FLD-002-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-002 AC AC-FLD-002-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-002 | AC-FLD-002-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-002 AC AC-FLD-002-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-002 | AC-FLD-002-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-002 AC AC-FLD-002-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-002 | AC-FLD-002-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-002 AC AC-FLD-002-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-002 | AC-FLD-002-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-002 AC AC-FLD-002-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |
| FLD-003 | AC-FLD-003-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-003 AC AC-FLD-003-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-003 | AC-FLD-003-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-003 AC AC-FLD-003-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-003 | AC-FLD-003-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-003 AC AC-FLD-003-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-003 | AC-FLD-003-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-003 AC AC-FLD-003-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-003 | AC-FLD-003-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-003 AC AC-FLD-003-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-003 | AC-FLD-003-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-003 AC AC-FLD-003-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-003 | AC-FLD-003-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-003 AC AC-FLD-003-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |
| FLD-004 | AC-FLD-004-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-004 AC AC-FLD-004-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-004 | AC-FLD-004-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-004 AC AC-FLD-004-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-004 | AC-FLD-004-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-004 AC AC-FLD-004-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-004 | AC-FLD-004-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-004 AC AC-FLD-004-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-004 | AC-FLD-004-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-004 AC AC-FLD-004-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-004 | AC-FLD-004-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-004 AC AC-FLD-004-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-004 | AC-FLD-004-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-004 AC AC-FLD-004-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |
| FLD-005 | AC-FLD-005-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-005 AC AC-FLD-005-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-005 | AC-FLD-005-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-005 AC AC-FLD-005-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-005 | AC-FLD-005-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-005 AC AC-FLD-005-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-005 | AC-FLD-005-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-005 AC AC-FLD-005-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-005 | AC-FLD-005-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-005 AC AC-FLD-005-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-005 | AC-FLD-005-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-005 AC AC-FLD-005-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-005 | AC-FLD-005-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-005 AC AC-FLD-005-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |
| FLD-006 | AC-FLD-006-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-006 AC AC-FLD-006-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-006 | AC-FLD-006-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-006 AC AC-FLD-006-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-006 | AC-FLD-006-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-006 AC AC-FLD-006-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-006 | AC-FLD-006-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-006 AC AC-FLD-006-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-006 | AC-FLD-006-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-006 AC AC-FLD-006-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-006 | AC-FLD-006-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-006 AC AC-FLD-006-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-006 | AC-FLD-006-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-006 AC AC-FLD-006-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |
| FLD-007 | AC-FLD-007-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-007 AC AC-FLD-007-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-007 | AC-FLD-007-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-007 AC AC-FLD-007-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-007 | AC-FLD-007-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-007 AC AC-FLD-007-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-007 | AC-FLD-007-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-007 AC AC-FLD-007-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-007 | AC-FLD-007-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-007 AC AC-FLD-007-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-007 | AC-FLD-007-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-007 AC AC-FLD-007-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-007 | AC-FLD-007-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-007 AC AC-FLD-007-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |
| FLD-008 | AC-FLD-008-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-008 AC AC-FLD-008-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-008 | AC-FLD-008-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-008 AC AC-FLD-008-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-008 | AC-FLD-008-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-008 AC AC-FLD-008-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-008 | AC-FLD-008-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-008 AC AC-FLD-008-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-008 | AC-FLD-008-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-008 AC AC-FLD-008-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-008 | AC-FLD-008-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-008 AC AC-FLD-008-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-008 | AC-FLD-008-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-008 AC AC-FLD-008-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |
| FLD-009 | AC-FLD-009-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-009 AC AC-FLD-009-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-009 | AC-FLD-009-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-009 AC AC-FLD-009-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-009 | AC-FLD-009-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-009 AC AC-FLD-009-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-009 | AC-FLD-009-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-009 AC AC-FLD-009-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-009 | AC-FLD-009-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-009 AC AC-FLD-009-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-009 | AC-FLD-009-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-009 AC AC-FLD-009-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-009 | AC-FLD-009-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-009 AC AC-FLD-009-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |
| FLD-010 | AC-FLD-010-01 | **Actor:** Tour Guide | **Precondition:** Authenti... | FLD-TC-004 | Integration | Story FLD-010 AC AC-FLD-010-01; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-010 | AC-FLD-010-02 | **Actor:** Tour Guide | **Precondition:** Assigned... | FLD-TC-004 | Integration | Story FLD-010 AC AC-FLD-010-02; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.2 | COVERED | None |
| FLD-010 | AC-FLD-010-03 | **Actor:** Tour Guide/Teacher | **Precondition:** ... | FLD-TC-001 | Integration | Story FLD-010 AC AC-FLD-010-03; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-010 | AC-FLD-010-04 | **Actor:** Teacher | **Precondition:** Assigned to... | FLD-TC-001 | Integration | Story FLD-010 AC AC-FLD-010-04; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.1 | COVERED | None |
| FLD-010 | AC-FLD-010-05 | **Actor:** Teacher | **Precondition:** Authorized ... | FLD-TC-005 | Integration | Story FLD-010 AC AC-FLD-010-05; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.3 | COVERED | None |
| FLD-010 | AC-FLD-010-06 | **Actor:** School Rep | **Precondition:** Authoriz... | FLD-TC-006 | Integration | Story FLD-010 AC AC-FLD-010-06; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.4 | COVERED | None |
| FLD-010 | AC-FLD-010-07 | **Actor:** Tour Guide | **Precondition:** Authoriz... | FLD-TC-007 | Integration | Story FLD-010 AC AC-FLD-010-07; EDS FIELD_EXECUTION_ATTENDANCE_EDS.md §7.5 | COVERED | None |


## 5. Protocol & Tracker
- **Red Gate Protocol:** Red Gate means tests fail as expected against stub/incomplete implementation. Red Gate does not authorize production implementation. Passing tests against a stub means Red Gate is invalid or feature already exists. No production logic may be implemented during Red Phase. No real PII may be used. Evidence must include command, failing test IDs, failure summary, and PII confirmation.
- **Red Gate Evidence Location:** `04-Implement/testing/field/red-gate/FIELD_EXECUTION_ATTENDANCE_RED_GATE_EVIDENCE.md`
- **Red-Green-Refactor Tracker:** Pending -> Red Phase -> Green Phase -> Refactored.

## 6. Execution Rules
- **Oracle Source:** The mapped EDS contract.
- **Test Data Classification:** SYNTHETIC DATA ONLY.
- **No real PII rule:** Strict enforcement. Real CCCDs/IDs are strictly prohibited in tests.

## 7. Entry/Exit Criteria & Rollback
- **Entry Criteria:** EDS approved. Red Gate stubbed.
- **Exit Criteria:** All tests passing. No Red Phase stubs remaining.

## 8. Readiness
- **Final Readiness Summary:** Implementation is not authorized by this Test Spec. This document is for planning and review only. Implementation remains blocked until Test Spec Review PASS and future Red Gate Evidence PASS for the selected module.
