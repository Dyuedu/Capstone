# Roster & Documentation Test Spec

**Document ID:** `VTK-TS-ROS-001`
**Owner/Reviewer:** BMAD QA Architect
**Status:** Ready for Test Spec Review

## 1. Metadata & Test Basis
- **Related Stories:** ROS-001, ROS-002, ROS-004
- **Related EDS Sections:** `ROSTER_DOCUMENTATION_EDS`
- **Related PRD/BR/UC/NFR:** FR-9, FR-12, FR-21
- **Test Basis:** Verify roster import lifecycle, validation reporting, idempotency, and document metadata review.

## 2. Acceptance Criteria to Test Case Mapping

| Story ID | AC ID | Acceptance Criterion text | Test Case ID(s) | Test type | Oracle source | Coverage | Notes |
|----------|-------|---------------------------|-----------------|-----------|---------------|----------|-------|
| ROS-001 | 1 | School Representative in booking school scope can create roster_import_batch using fileRef, sourceFileName, and idempotencyKey. | ROS-TC-001 | integration | EDS | Covered | |
| ROS-001 | 2 | Parent or unauthorized actor receives 403 for roster import. | ROS-TC-002 | security | EDS | Covered | |
| ROS-001 | 3 | Same booking/actor/idempotencyKey returns existing import summary instead of duplicate batch. | ROS-TC-003 | integration | EDS | Covered | |
| ROS-001 | 4 | Raw CCCD/fallback identifiers are never logged and only masked/hash forms are persisted. | ROS-TC-004 | security | EDS | Covered | |
| ROS-001 | 5 | Import success or validation failure emits audit event. | ROS-TC-005 | audit | EDS | Covered | |
| ROS-002 | 1 | Authorized actor can view row-level errors with rowNumber, fieldName, errorCode, message, maskedValue, and severity. | ROS-TC-006 | integration | EDS | Covered | |
| ROS-002 | 2 | Unauthorized actor receives 403 for import detail. | ROS-TC-007 | security | EDS | Covered | |
| ROS-002 | 3 | School Representative can repair import with matching repairVersion. | ROS-TC-008 | integration | EDS | Covered | |
| ROS-002 | 4 | Stale repairVersion is rejected and no partial repair is applied. | ROS-TC-009 | unit | EDS | Covered | |
| ROS-002 | 5 | Sensitive values in validation output use maskedValue and never raw value. | ROS-TC-010 | security | EDS | Covered | |
| ROS-004 | 1 | Authorized School Representative, assigned Tour Manager, or Admin can review document status through POST /api/v1/documents/{documentId}/review. | ROS-TC-011 | integration | EDS | Covered | |
| ROS-004 | 2 | Unauthorized actor receives 403 for document review. | ROS-TC-012 | security | EDS | Covered | |
| ROS-004 | 3 | GET /api/v1/documents/{documentId} returns metadata and only authorized signed/proxied access. | ROS-TC-013 | integration | EDS | Covered | |
| ROS-004 | 4 | Sensitive review note content is masked in non-admin views and audit context as required. | ROS-TC-014 | security | EDS | Covered | |
| ROS-004 | 5 | Document access or review emits audit event. | ROS-TC-015 | audit | EDS | Covered | |

## 3. Execution Plans
- **Unit test plan:** JUnit 5 for idempotency and repair version checks.
- **Integration test plan:** MockMvc tests verifying End-to-End endpoints.
- **Security test plan:** @WithMockUser tests ensuring 401/403 coverage.
- **Audit test plan:** Verify `roster.imported`, `document.reviewed`.
- **Migration test plan:** Verify Flyway migration creates `roster_import_batch` and `student`.

## 4. Red Gate Evidence Location
- **Path:** `04-Implement/testing/roster/red-gate/ROSTER_DOCUMENTATION_RED_GATE_EVIDENCE.md`

## 5. Protocol & Execution Rules
- **Red Gate Protocol:** 
  - Red Gate means tests fail as expected against stub/incomplete implementation.
  - Red Gate does not authorize production implementation.
  - Tests passing unexpectedly means Red Gate invalid or feature already implemented.
  - Evidence must include command, failing test IDs, failure summary, and confirmation no real PII was used.
- **Oracle Source:** The mapped EDS contract.
- **Test Data Classification:** SYNTHETIC DATA ONLY. No real PII rule applies.

## 6. Entry/Exit Criteria & Rollback
- **Entry Criteria:** EDS approved. Red Gate stubbed.
- **Exit Criteria:** All tests passing. No Red Phase stubs remaining.
- **Rollback Plan:** Revert Git commit. Drop schema.

This Test Spec is documentation-only. It does not authorize implementation. Implementation remains blocked until Test Spec Review PASS and Red Gate Evidence PASS for the selected story/module.

## 7. Readiness
- **Ready for Test Spec Review:** yes
- **Ready for Red Gate later:** yes
- **Implementation allowed:** no
- **Remaining concerns:** None.
