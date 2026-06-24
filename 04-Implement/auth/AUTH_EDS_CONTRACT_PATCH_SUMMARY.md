# Auth EDS Contract Patch Summary (AUTH-003)

This document summarizes the contract updates made to the Authentication & RBAC External Design Specification (EDS) to clarify the lock and unlock endpoint contract for **AUTH-003: Account lock and unlock control**.

## 1. What Changed
- **API Contract:** Added the existing admin account lock/unlock endpoints to the Confirmed MVP Contract.
- **DTO Definitions:** Added the existing request and response DTO schemas (`AccountStatusChangeRequest` and `AccountResponse`) into both the DTO section and the Expanded DTO Contract table.
- **Service Contract:** Appended the service layer interface signatures for `lockAccount` and `unlockAccount` matching the existing Spring Boot implementation package.
- **Error Codes:** Added error code definitions matching the codebase's existing exception hierarchy and new safety-related exceptions.
- **Authorization policies:** Defined safety rules for prevention of accidental self-locking and protection of Admin roles.
- **Audit Logging:** Explicitly required `ACCOUNT_LOCKED` and `ACCOUNT_UNLOCKED` events.
- **Test Scenarios:** Added named security, integration, and audit test scenarios.
- **EDS Readiness Summary:** Updated the matrix indicating that AUTH-003 is now ready for Test Spec generation.

## 2. Endpoint Decision
We confirmed that the lock and unlock endpoints already exist in the codebase:
- **Base prefix:** `/api/v1/admin/accounts`
- **Lock Endpoint:** `POST /api/v1/admin/accounts/{accountId}/lock`
- **Unlock Endpoint:** `POST /api/v1/admin/accounts/{accountId}/unlock`
- **Controller location:** `com.ventourkids.features.identity.controller.AccountAdminController`

These endpoints are now promoted from unlisted status to the **Confirmed MVP Contract** section.

## 3. Error-Code Decision
We aligned the error handling with the existing custom exception (`AppException`) and error codes from the Java identity module:
- `AUTH_ACCOUNT_NOT_FOUND` (404 Not Found)
- `VALIDATION_FAILED` (400 Bad Request, max 500 chars limit for reason)
- `IAM_ACCOUNT_ANONYMIZED` (409 Conflict, lock/unlock cannot be performed on anonymized accounts)

We also added new design-level error codes to support the safety requirements:
- `AUTH_SELF_LOCK_FORBIDDEN` (400 Bad Request, prevents locking one's own account)
- `AUTH_TARGET_ROLE_PROTECTED` (403 Forbidden, prevents locking other accounts with the ADMIN role)

## 4. DTO Decision
Confirmed and documented DTOs matching the active codebase implementation:
- **Request Body:** `AccountStatusChangeRequest` (record)
  - `reason` (String): Not blank, max 500 characters.
- **Response Wrapper:** `ApiResponse<AccountResponse>` where `AccountResponse` contains:
  - `accountId` (UUID)
  - `phoneNumber` (String)
  - `email` (String)
  - `fullName` (String)
  - `roles` (List of `AccountRole` enum)
  - `status` (`AccountStatus` enum)

## 5. AUTH-003 Status
- **Verdict:** **PASS (Ready for Test Spec)**
- **Reasoning:** The backend endpoints, parameters, and service contracts are fully identified and aligned. The story is no longer blocked by contract uncertainty.

## 6. Whether AUTH-001/AUTH-002 Can Proceed
- **AUTH-001 and AUTH-002 can proceed to Test Spec immediately.**
- Since AUTH-003's contract is now clarified in the EDS, all three authentication/RBAC stories (**AUTH-001, AUTH-002, and AUTH-003**) are now unblocked for Test Spec creation.
- **Note:** Implementation by a Dev Agent remains strictly blocked for all stories until the Test Spec is finalized and Red Gate validation evidence is generated.

## 7. Recommended Next Prompt

To proceed with creating the Test Specification covering AUTH-001, AUTH-002, and AUTH-003, run the following prompt:

```text
Act as BMAD QA Architect + Technical Writer for VentourKids.

Inputs:
- Story Readiness Review: 04-Implement/stories/STORY_READINESS_REVIEW.md
- Story Readiness Matrix: 04-Implement/stories/STORY_READINESS_MATRIX.md
- Auth EDS: 04-Implement/auth/AUTHENTICATION_RBAC_EDS.md
- Test Spec template: 00-Policy/PHASE-4_Test-Spec.md
- Project Context: _bmad-output/project-context.md

Create only:
- 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md

Scope:
- Cover AUTH-001, AUTH-002, and the now-confirmed AUTH-003 account lock/unlock scenarios.
- Do not create production code.
- Do not create Dev Story.
- Include Red Gate protocol, 401/403 tests, token/session tests, RBAC tests, audit-event tests, migration checks, and no-real-PII test data rules.
```
