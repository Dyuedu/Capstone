# Parent Linking Test Spec

## 1. Metadata
- **Document ID:** VTK-TS-LNK-001
- **Module name:** Parent Linking
- **Related stories:** LNK-001, LNK-002, LNK-003, LNK-004
- **Related EDS:** PARENT_LINKING_EDS.md
- **Related PRD/BR/UC/NFR:** FR-21, UJ-3
- **Owner/reviewer:** BMAD QA Architect
- **Status:** Ready for Test Spec Review
- **Implementation allowed:** no

## 2. Test Basis
Must map to PRD sections, Business Rules, Use Cases / User Journeys, EDS sections, Story IDs, Architecture sections, and Project Context rules.
- **Stories:** LNK-001, LNK-002, LNK-003, LNK-004
- **EDS:** PARENT_LINKING_EDS.md
- **PRD/BR/UC:** FR-21, UJ-3

## 3. Story and Acceptance Criteria Coverage
### Acceptance Criteria to Test Case Mapping

| Story ID | Acceptance Criterion ID | Acceptance Criterion text | Test Case ID(s) | Test type | Oracle source | Coverage status | Notes |
|---|---|---|---|---|---|---|---|
| LNK-001 | LNK-001-AC1 | Parent submits CCCD. | PLINK-TC-001 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-001 | LNK-001-AC2 | System matches student. | PLINK-TC-002 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-001 | LNK-001-AC3 | Link created and audited. | PLINK-TC-003 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-002 | LNK-002-AC1 | Parent requests child list. | PLINK-TC-004 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-002 | LNK-002-AC2 | System returns only verified links. | PLINK-TC-005 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-003 | LNK-003-AC1 | Parent requests unlink. | PLINK-TC-006 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-003 | LNK-003-AC2 | Link removed from DB. | PLINK-TC-007 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-003 | LNK-003-AC3 | Roster record untouched. | PLINK-TC-008 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-004 | LNK-004-AC1 | Parent submits bad CCCD. | PLINK-TC-009 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-004 | LNK-004-AC2 | Rejection logged. | PLINK-TC-010 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |
| LNK-004 | LNK-004-AC3 | No hint of real CCCD format returned. | PLINK-TC-011 | unit, integration, security, audit | PARENT_LINKING_EDS.md, Story AC | Covered | None |


## 4. Test Conditions
- Must enforce strict role-based access.
- Must throw explicitly expected errors for invalid or unauthorized input.
- Database must roll back properly on failed mutations.
- Must audit all sensitive actions.

## 5. Test Case Specification
### PLINK-TC-001: Parent submits CCCD.
- **Related story:** LNK-001
- **Related AC:** LNK-001-AC1
- **Test objective:** Verify Parent submits CCCD.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Parent submits CCCD.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-002: System matches student.
- **Related story:** LNK-001
- **Related AC:** LNK-001-AC2
- **Test objective:** Verify System matches student.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System matches student.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-003: Link created and audited.
- **Related story:** LNK-001
- **Related AC:** LNK-001-AC3
- **Test objective:** Verify Link created and audited.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Link created and audited.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-004: Parent requests child list.
- **Related story:** LNK-002
- **Related AC:** LNK-002-AC1
- **Test objective:** Verify Parent requests child list.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Parent requests child list.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-005: System returns only verified links.
- **Related story:** LNK-002
- **Related AC:** LNK-002-AC2
- **Test objective:** Verify System returns only verified links.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System returns only verified links.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-006: Parent requests unlink.
- **Related story:** LNK-003
- **Related AC:** LNK-003-AC1
- **Test objective:** Verify Parent requests unlink.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Parent requests unlink.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-007: Link removed from DB.
- **Related story:** LNK-003
- **Related AC:** LNK-003-AC2
- **Test objective:** Verify Link removed from DB.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Link removed from DB.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-008: Roster record untouched.
- **Related story:** LNK-003
- **Related AC:** LNK-003-AC3
- **Test objective:** Verify Roster record untouched.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Roster record untouched.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-009: Parent submits bad CCCD.
- **Related story:** LNK-004
- **Related AC:** LNK-004-AC1
- **Test objective:** Verify Parent submits bad CCCD.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Parent submits bad CCCD.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-010: Rejection logged.
- **Related story:** LNK-004
- **Related AC:** LNK-004-AC2
- **Test objective:** Verify Rejection logged.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Rejection logged.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### PLINK-TC-011: No hint of real CCCD format returned.
- **Related story:** LNK-004
- **Related AC:** LNK-004-AC3
- **Test objective:** Verify No hint of real CCCD format returned.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches No hint of real CCCD format returned.
- **Oracle source:** PARENT_LINKING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.



## 6. Required module coverage
- Parent links child by CCCD
- Parent links child by approved fallback keys
- Wrong CCCD/fallback linking is rejected
- Parent cannot link child outside authorized school/tour scope
- Parent views linked child summary
- Parent unlinks child
- Unlink does not delete roster record
- Sensitive identifiers are masked
- Linking attempts are audited
- No raw CCCD/fallback identifiers are logged


## 7. Security Test Plan
- 401 unauthenticated cases
- 403 unauthorized role cases
- school scope violation
- assigned tour scope violation
- own linked child scope
- staff-only action protection
- sensitive data masking
- no raw PII in response/logs

## 8. Audit Test Plan
Each sensitive or safety-relevant action must have at least one audit verification test.

## 9. Integration Test Plan
Include API, service, repository, and DB boundary verification where relevant.

## 10. Migration/DB Test Plan
Verify Flyway migrations load successfully. Check new tables, indexes, constraints, enums.

## 11. Red Gate Protocol
- Red Gate means tests fail as expected against stub/incomplete implementation
- Red Gate does not authorize production implementation
- Passing tests against a stub means Red Gate is invalid or behavior already exists
- No production logic may be implemented during Red Phase
- No real PII may be used

## 12. Red Gate Evidence Location
- 04-Implement/testing/parent-linking/red-gate/PARENT_LINKING_RED_GATE_EVIDENCE.md

## 13. Oracle Source
Every expected result points back to Story AC, EDS, PRD/BR/UC, Architecture, or Project Context.

## 14. Test Data Classification
- synthetic users only
- synthetic child/student data only
- no real CCCD
- no real phone number
- no real face images
- no real documents
- no real GPS/tracker identity
- no real school/student identifiers

## 15. Anti-pattern Detection
Include checks against:
- hallucinated endpoint
- hallucinated DTO field
- hallucinated role/permission
- hallucinated error code
- hallucinated audit event
- real PII usage
- tests passing against stub
- over-mocking security logic
- missing 401/403 tests
- missing audit tests
- missing AC mapping

## 16. Entry Criteria
- Story Review PASS
- EDS exists and is traceable
- Test Spec Review pending
- No implementation started

## 17. Exit Criteria
- All story AC mapped
- All required security/audit tests listed
- Red Gate evidence path declared
- No hallucinated contract
- Ready for Test Spec Review

## 18. Final Readiness Summary
- **Ready for Test Spec Review:** yes
- **Ready for Red Gate later:** no until review PASS
- **Implementation allowed:** no
- **Remaining concerns:** None
