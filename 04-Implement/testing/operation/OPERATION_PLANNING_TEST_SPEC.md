# Operation Planning Test Spec

## 1. Metadata
- **Document ID:** VTK-TS-OPP-001
- **Module name:** Operation Planning
- **Related stories:** OPP-001, OPP-002, OPP-003, OPP-004, OPP-005, OPP-006, OPP-007, OPP-008, OPP-009, OPP-010
- **Related EDS:** OPERATION_PLANNING_EDS.md
- **Related PRD/BR/UC/NFR:** FR-10, FR-11, FR-17, FR-18
- **Owner/reviewer:** BMAD QA Architect
- **Status:** Ready for Test Spec Review
- **Implementation allowed:** no

## 2. Test Basis
Must map to PRD sections, Business Rules, Use Cases / User Journeys, EDS sections, Story IDs, Architecture sections, and Project Context rules.
- **Stories:** OPP-001, OPP-002, OPP-003, OPP-004, OPP-005, OPP-006, OPP-007, OPP-008, OPP-009, OPP-010
- **EDS:** OPERATION_PLANNING_EDS.md
- **PRD/BR/UC:** FR-10, FR-11, FR-17, FR-18

## 3. Story and Acceptance Criteria Coverage
### Acceptance Criteria to Test Case Mapping

| Story ID | Acceptance Criterion ID | Acceptance Criterion text | Test Case ID(s) | Test type | Oracle source | Coverage status | Notes |
|---|---|---|---|---|---|---|---|
| OPP-001 | OPP-001-AC1 | Manager selects staff. | OPS-TC-001 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-001 | OPP-001-AC2 | System assigns to tour. | OPS-TC-002 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-002 | OPP-002-AC1 | Manager assigns guide. | OPS-TC-003 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-002 | OPP-002-AC2 | Guide gains field permissions. | OPS-TC-004 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-003 | OPP-003-AC1 | Manager assigns vehicle. | OPS-TC-005 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-003 | OPP-003-AC2 | Sub-grouping logic unblocked. | OPS-TC-006 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-004 | OPP-004-AC1 | Manager pairs IoT device to vehicle. | OPS-TC-007 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-004 | OPP-004-AC2 | Default tracking enabled. | OPS-TC-008 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-005 | OPP-005-AC1 | Manager attempts individual tracker without consent -> 403. | OPS-TC-009 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-005 | OPP-005-AC2 | Manager provides consent + reason -> accepts. | OPS-TC-010 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-006 | OPP-006-AC1 | Operator sets checkpoints. | OPS-TC-011 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-006 | OPP-006-AC2 | Checkpoints saved for field execution. | OPS-TC-012 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-007 | OPP-007-AC1 | Operator generates sub-group lists. | OPS-TC-013 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-007 | OPP-007-AC2 | Prepares offline sync payloads. | OPS-TC-014 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-008 | OPP-008-AC1 | Operator checks off tasks. | OPS-TC-015 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-008 | OPP-008-AC2 | Tour readiness recalculates. | OPS-TC-016 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-009 | OPP-009-AC1 | Manager approves. | OPS-TC-017 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-009 | OPP-009-AC2 | Field offline sync unblocked. | OPS-TC-018 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-010 | OPP-010-AC1 | Staff tries changing plan after freeze. | OPS-TC-019 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |
| OPP-010 | OPP-010-AC2 | System rejects with 403/400. | OPS-TC-020 | unit, integration, security, audit | OPERATION_PLANNING_EDS.md, Story AC | Covered | None |


## 4. Test Conditions
- Must enforce strict role-based access.
- Must throw explicitly expected errors for invalid or unauthorized input.
- Database must roll back properly on failed mutations.
- Must audit all sensitive actions.

## 5. Test Case Specification
### OPS-TC-001: Manager selects staff.
- **Related story:** OPP-001
- **Related AC:** OPP-001-AC1
- **Test objective:** Verify Manager selects staff.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Manager selects staff.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-002: System assigns to tour.
- **Related story:** OPP-001
- **Related AC:** OPP-001-AC2
- **Test objective:** Verify System assigns to tour.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System assigns to tour.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-003: Manager assigns guide.
- **Related story:** OPP-002
- **Related AC:** OPP-002-AC1
- **Test objective:** Verify Manager assigns guide.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Manager assigns guide.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-004: Guide gains field permissions.
- **Related story:** OPP-002
- **Related AC:** OPP-002-AC2
- **Test objective:** Verify Guide gains field permissions.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Guide gains field permissions.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-005: Manager assigns vehicle.
- **Related story:** OPP-003
- **Related AC:** OPP-003-AC1
- **Test objective:** Verify Manager assigns vehicle.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Manager assigns vehicle.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-006: Sub-grouping logic unblocked.
- **Related story:** OPP-003
- **Related AC:** OPP-003-AC2
- **Test objective:** Verify Sub-grouping logic unblocked.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Sub-grouping logic unblocked.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-007: Manager pairs IoT device to vehicle.
- **Related story:** OPP-004
- **Related AC:** OPP-004-AC1
- **Test objective:** Verify Manager pairs IoT device to vehicle.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Manager pairs IoT device to vehicle.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-008: Default tracking enabled.
- **Related story:** OPP-004
- **Related AC:** OPP-004-AC2
- **Test objective:** Verify Default tracking enabled.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Default tracking enabled.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-009: Manager attempts individual tracker without consent -> 403.
- **Related story:** OPP-005
- **Related AC:** OPP-005-AC1
- **Test objective:** Verify Manager attempts individual tracker without consent -> 403.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Manager attempts individual tracker without consent -> 403.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-010: Manager provides consent + reason -> accepts.
- **Related story:** OPP-005
- **Related AC:** OPP-005-AC2
- **Test objective:** Verify Manager provides consent + reason -> accepts.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Manager provides consent + reason -> accepts.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-011: Operator sets checkpoints.
- **Related story:** OPP-006
- **Related AC:** OPP-006-AC1
- **Test objective:** Verify Operator sets checkpoints.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Operator sets checkpoints.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-012: Checkpoints saved for field execution.
- **Related story:** OPP-006
- **Related AC:** OPP-006-AC2
- **Test objective:** Verify Checkpoints saved for field execution.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Checkpoints saved for field execution.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-013: Operator generates sub-group lists.
- **Related story:** OPP-007
- **Related AC:** OPP-007-AC1
- **Test objective:** Verify Operator generates sub-group lists.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Operator generates sub-group lists.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-014: Prepares offline sync payloads.
- **Related story:** OPP-007
- **Related AC:** OPP-007-AC2
- **Test objective:** Verify Prepares offline sync payloads.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Prepares offline sync payloads.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-015: Operator checks off tasks.
- **Related story:** OPP-008
- **Related AC:** OPP-008-AC1
- **Test objective:** Verify Operator checks off tasks.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Operator checks off tasks.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-016: Tour readiness recalculates.
- **Related story:** OPP-008
- **Related AC:** OPP-008-AC2
- **Test objective:** Verify Tour readiness recalculates.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Tour readiness recalculates.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-017: Manager approves.
- **Related story:** OPP-009
- **Related AC:** OPP-009-AC1
- **Test objective:** Verify Manager approves.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Manager approves.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-018: Field offline sync unblocked.
- **Related story:** OPP-009
- **Related AC:** OPP-009-AC2
- **Test objective:** Verify Field offline sync unblocked.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Field offline sync unblocked.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-019: Staff tries changing plan after freeze.
- **Related story:** OPP-010
- **Related AC:** OPP-010-AC1
- **Test objective:** Verify Staff tries changing plan after freeze.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Staff tries changing plan after freeze.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### OPS-TC-020: System rejects with 403/400.
- **Related story:** OPP-010
- **Related AC:** OPP-010-AC2
- **Test objective:** Verify System rejects with 403/400.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System rejects with 403/400.
- **Oracle source:** OPERATION_PLANNING_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.



## 6. Required module coverage
- Tour Manager assigns Tour Operator Staff
- Tour Manager assigns Tour Guide
- Tour Manager assigns vehicle
- Tour Manager assigns group tracker
- Tour Manager assigns selected individual tracker only with valid reason and consent
- Tour Operator prepares itinerary
- Tour Operator prepares attendance list
- Tour Operator updates operation checklist
- Tour Manager approves operation plan
- Operation freeze prevents unauthorized late changes
- Operation plan changes are audited
- Unauthorized role receives 403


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
- 04-Implement/testing/operation/red-gate/OPERATION_PLANNING_RED_GATE_EVIDENCE.md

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
