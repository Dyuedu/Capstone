# Audit & Compliance Test Spec

**Document ID:** `VTK-TS-AUD-001`
**Owner/Reviewer:** BMAD QA Architect
**Status:** Ready for Test Spec Review

## 1. Metadata & Test Basis
- **Related Stories:** AUD-001
- **Related EDS Sections:** `AUDIT_COMPLIANCE_EDS`
- **Related PRD/BR/UC/NFR:** FR-33, FR-34
- **Test Basis:** Verify functional bounds, RBAC guards, tamper resistance, and error cases for Audit.

## 2. Acceptance Criteria to Test Case Mapping

| Story ID | AC ID | Acceptance Criterion text | Test Case ID(s) | Test type | Oracle source | Coverage | Notes |
|----------|-------|---------------------------|-----------------|-----------|---------------|----------|-------|
| AUD-001 | 1 | AuditService.record appends audit_event with action, resource, actor, outcome, sensitivity class, and masked context. | AUD-TC-001 | unit | EDS | Covered | |
| AUD-001 | 2 | Admin can search audit events through GET /api/v1/audit-events. | AUD-TC-002 | integration | EDS | Covered | |
| AUD-001 | 3 | Admin can view audit detail through GET /api/v1/audit-events/{eventId}. | AUD-TC-003 | integration | EDS | Covered | |
| AUD-001 | 4 | Parent, Teacher, School Representative, and Tour Guide receive 403 for audit explorer. | AUD-TC-004 | security | EDS | Covered | |
| AUD-001 | 5 | Tour Manager scoped audit returns only assigned operational resource types. | AUD-TC-005 | security | EDS | Covered | |
| AUD-001 | 6 | Audit read access emits audit.accessed. | AUD-TC-006 | audit | EDS | Covered | |
| AUD-001 | 7 | Tamper hash-chain mismatch is observable in tests. | AUD-TC-007 | unit | EDS | Covered | |

## 3. Execution Plans
- **Unit test plan:** JUnit 5 for AuditService hash chaining.
- **Integration test plan:** MockMvc tests verifying End-to-End endpoints.
- **Security test plan:** @WithMockUser tests ensuring 401/403 coverage.
- **Audit test plan:** Verify `audit.accessed` events write correctly.
- **Migration test plan:** Verify Flyway migration creates `audit_event` and `audit_event_index` tables.

## 4. Red Gate Evidence Location
- **Path:** `04-Implement/testing/audit/red-gate/AUDIT_COMPLIANCE_RED_GATE_EVIDENCE.md`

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
