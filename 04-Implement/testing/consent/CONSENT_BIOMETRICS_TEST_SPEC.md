# Consent & Biometrics Test Spec

## 1. Metadata
- **Document ID:** VTK-TS-CON-001
- **Module name:** Consent & Biometrics
- **Related stories:** CON-001, CON-002, CON-003, CON-004, CON-005, CON-006, CON-007, CON-008
- **Related EDS:** CONSENT_BIOMETRICS_EDS.md
- **Related PRD/BR/UC/NFR:** FR-12, FR-13, FR-14, FR-33
- **Owner/reviewer:** BMAD QA Architect
- **Status:** Ready for Test Spec Review
- **Implementation allowed:** no

## 2. Test Basis
Must map to PRD sections, Business Rules, Use Cases / User Journeys, EDS sections, Story IDs, Architecture sections, and Project Context rules.
- **Stories:** CON-001, CON-002, CON-003, CON-004, CON-005, CON-006, CON-007, CON-008
- **EDS:** CONSENT_BIOMETRICS_EDS.md
- **PRD/BR/UC:** FR-12, FR-13, FR-14, FR-33

## 3. Story and Acceptance Criteria Coverage
### Acceptance Criteria to Test Case Mapping

| Story ID | Acceptance Criterion ID | Acceptance Criterion text | Test Case ID(s) | Test type | Oracle source | Coverage status | Notes |
|---|---|---|---|---|---|---|---|
| CON-001 | CON-001-AC1 | Parent toggles consent. | CONS-TC-001 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-001 | CON-001-AC2 | Updated in DB. | CONS-TC-002 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-001 | CON-001-AC3 | Audit log written. | CONS-TC-003 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-002 | CON-002-AC1 | Parent toggles media consent. | CONS-TC-004 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-002 | CON-002-AC2 | System updates consent bounds. | CONS-TC-005 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-003 | CON-003-AC1 | Parent approves tracking. | CONS-TC-006 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-003 | CON-003-AC2 | Unblocks tracker assignment logic. | CONS-TC-007 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-004 | CON-004-AC1 | Staff uploads paper consent mapping. | CONS-TC-008 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-004 | CON-004-AC2 | System updates consent. | CONS-TC-009 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-005 | CON-005-AC1 | Teacher confirms receiving paper consent. | CONS-TC-010 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-005 | CON-005-AC2 | System records delegation. | CONS-TC-011 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-006 | CON-006-AC1 | Teacher tries to enroll student without consent. | CONS-TC-012 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-006 | CON-006-AC2 | System blocks with 403. | CONS-TC-013 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-007 | CON-007-AC1 | Teacher submits valid photo. | CONS-TC-014 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-007 | CON-007-AC2 | System accepts if consent exists. | CONS-TC-015 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-008 | CON-008-AC1 | Admin queries consent history. | CONS-TC-016 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |
| CON-008 | CON-008-AC2 | System returns immutable audit trail. | CONS-TC-017 | unit, integration, security, audit | CONSENT_BIOMETRICS_EDS.md, Story AC | Covered | None |


## 4. Test Conditions
- Must enforce strict role-based access.
- Must throw explicitly expected errors for invalid or unauthorized input.
- Database must roll back properly on failed mutations.
- Must audit all sensitive actions.

## 5. Test Case Specification
### CONS-TC-001: Parent toggles consent.
- **Related story:** CON-001
- **Related AC:** CON-001-AC1
- **Test objective:** Verify Parent toggles consent.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Parent toggles consent.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-002: Updated in DB.
- **Related story:** CON-001
- **Related AC:** CON-001-AC2
- **Test objective:** Verify Updated in DB.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Updated in DB.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-003: Audit log written.
- **Related story:** CON-001
- **Related AC:** CON-001-AC3
- **Test objective:** Verify Audit log written.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Audit log written.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-004: Parent toggles media consent.
- **Related story:** CON-002
- **Related AC:** CON-002-AC1
- **Test objective:** Verify Parent toggles media consent.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Parent toggles media consent.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-005: System updates consent bounds.
- **Related story:** CON-002
- **Related AC:** CON-002-AC2
- **Test objective:** Verify System updates consent bounds.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System updates consent bounds.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-006: Parent approves tracking.
- **Related story:** CON-003
- **Related AC:** CON-003-AC1
- **Test objective:** Verify Parent approves tracking.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Parent approves tracking.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-007: Unblocks tracker assignment logic.
- **Related story:** CON-003
- **Related AC:** CON-003-AC2
- **Test objective:** Verify Unblocks tracker assignment logic.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Unblocks tracker assignment logic.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-008: Staff uploads paper consent mapping.
- **Related story:** CON-004
- **Related AC:** CON-004-AC1
- **Test objective:** Verify Staff uploads paper consent mapping.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Staff uploads paper consent mapping.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-009: System updates consent.
- **Related story:** CON-004
- **Related AC:** CON-004-AC2
- **Test objective:** Verify System updates consent.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System updates consent.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-010: Teacher confirms receiving paper consent.
- **Related story:** CON-005
- **Related AC:** CON-005-AC1
- **Test objective:** Verify Teacher confirms receiving paper consent.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Teacher confirms receiving paper consent.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-011: System records delegation.
- **Related story:** CON-005
- **Related AC:** CON-005-AC2
- **Test objective:** Verify System records delegation.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System records delegation.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-012: Teacher tries to enroll student without consent.
- **Related story:** CON-006
- **Related AC:** CON-006-AC1
- **Test objective:** Verify Teacher tries to enroll student without consent.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Teacher tries to enroll student without consent.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-013: System blocks with 403.
- **Related story:** CON-006
- **Related AC:** CON-006-AC2
- **Test objective:** Verify System blocks with 403.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System blocks with 403.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-014: Teacher submits valid photo.
- **Related story:** CON-007
- **Related AC:** CON-007-AC1
- **Test objective:** Verify Teacher submits valid photo.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Teacher submits valid photo.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-015: System accepts if consent exists.
- **Related story:** CON-007
- **Related AC:** CON-007-AC2
- **Test objective:** Verify System accepts if consent exists.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System accepts if consent exists.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-016: Admin queries consent history.
- **Related story:** CON-008
- **Related AC:** CON-008-AC1
- **Test objective:** Verify Admin queries consent history.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches Admin queries consent history.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.

### CONS-TC-017: System returns immutable audit trail.
- **Related story:** CON-008
- **Related AC:** CON-008-AC2
- **Test objective:** Verify System returns immutable audit trail.
- **Preconditions:** Auth valid, required data exists.
- **Test data classification:** Synthetic users only, no real PII.
- **Steps:** 1. Setup condition. 2. Execute action. 3. Assert outcome.
- **Expected result:** Matches System returns immutable audit trail.
- **Oracle source:** CONSENT_BIOMETRICS_EDS.md
- **Test type:** Integration/Unit/Security
- **Security/audit relevance:** Yes
- **Red Gate expectation:** Throws Red Phase stub exception.



## 6. Required module coverage
- Parent grants face attendance consent
- Parent revokes face attendance consent
- Parent grants/revokes media and livestream consent separately
- Parent grants selected tracker consent
- School Representative imports paper consent
- Teacher records delegated paper consent confirmation
- Teacher cannot start face enrollment without valid consent
- Teacher starts face enrollment when consent exists
- Teacher submits face enrollment samples
- Consent history is auditable
- Consent revocation prevents future gated action
- Face/media/tracker consent scopes remain independent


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
- 04-Implement/testing/consent/red-gate/CONSENT_BIOMETRICS_RED_GATE_EVIDENCE.md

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
