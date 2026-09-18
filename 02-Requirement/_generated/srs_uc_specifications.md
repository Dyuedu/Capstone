# Use Case Specifications

Each use case uses the standard **UC Description table** (2/4-column layout).

### UC-01 Login

| UC ID and Name | UC-01 Login |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to login. |  |  |
| Description | Perform Login using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Login is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the Login function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: submit credentials.<br>Step 4. The system validates authorization/input and executes: login(username, password).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-02 Register

| UC ID and Name | UC-02 Register |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Guest | Secondary Actors | None |
| Trigger | Guest needs to register. |  |  |
| Description | Perform Register using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Register is published.<br>PRE-3. Guest meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Guest opens the Register function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Guest provides input: submit registration + OTP.<br>Step 4. The system validates authorization/input and executes: register(request).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Guest cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-03 Google Login

| UC ID and Name | UC-03 Google Login |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to google login. |  |  |
| Description | Perform Google Login using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Google Login is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the Google Login function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: Google ID token.<br>Step 4. The system validates authorization/input and executes: googleLogin(idToken).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-04 Refresh Session

| UC ID and Name | UC-04 Refresh Session |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to refresh session. |  |  |
| Description | Perform Refresh Session using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Refresh Session is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the Refresh Session function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: refresh cookie / token.<br>Step 4. The system validates authorization/input and executes: refresh(refreshToken).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-05 Logout

| UC ID and Name | UC-05 Logout |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to logout. |  |  |
| Description | Perform Logout using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Logout is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the Logout function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: logout.<br>Step 4. The system validates authorization/input and executes: logout(refreshToken).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-06 Reset Password

| UC ID and Name | UC-06 Reset Password |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to reset password. |  |  |
| Description | Perform Reset Password using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Reset Password is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the Reset Password function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: OTP + new password.<br>Step 4. The system validates authorization/input and executes: resetPassword(request).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-07 Update Profile

| UC ID and Name | UC-07 Update Profile |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to update profile. |  |  |
| Description | Perform Update Profile using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Update Profile is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the Update Profile function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: update profile fields.<br>Step 4. The system validates authorization/input and executes: updateOwnProfile(accountId, request).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-08 Request Account Anonymization

| UC ID and Name | UC-08 Request Account Anonymization |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to request account anonymization. |  |  |
| Description | Perform Request Account Anonymization using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Request Account Anonymization is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the Request Account Anonymization function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: request anonymization.<br>Step 4. The system validates authorization/input and executes: requestOwnAnonymization(accountId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-09 Approve Anonymization Request

| UC ID and Name | UC-09 Approve Anonymization Request |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to approve anonymization request. |  |  |
| Description | Perform Approve Anonymization Request using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Approve Anonymization Request is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Approve Anonymization Request function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: approve anonymization request.<br>Step 4. The system validates authorization/input and executes: approve(requestId, adminId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-10 Search Public Schools

| UC ID and Name | UC-10 Search Public Schools |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Guest | Secondary Actors | None |
| Trigger | Guest needs to search public schools. |  |  |
| Description | Perform Search Public Schools using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Search Public Schools is published.<br>PRE-3. Guest meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Guest opens the Search Public Schools function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Guest provides input: search schools by keyword.<br>Step 4. The system validates authorization/input and executes: search(query, pageable).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Guest cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-11 Submit School Representative Registration

| UC ID and Name | UC-11 Submit School Representative Registration |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to submit school representative registration. |  |  |
| Description | Perform Submit School Representative Registration using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Submit School Representative Registration is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Submit School Representative Registration function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: submit school registration form.<br>Step 4. The system validates authorization/input and executes: submitRegistration(request).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-12 Verify School Representative Phone

| UC ID and Name | UC-12 Verify School Representative Phone |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to verify school representative phone. |  |  |
| Description | Perform Verify School Representative Phone using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Verify School Representative Phone is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Verify School Representative Phone function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: submit phone OTP.<br>Step 4. The system validates authorization/input and executes: verifyPhoneOtp(requestId, otp).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-03, BR-ID-04, BR-PR-01 |  |  |
| Other Information | Group: EP02. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-13 Create Booking

| UC ID and Name | UC-13 Create Booking |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to create booking. |  |  |
| Description | Perform Create Booking using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Create Booking is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Create Booking function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: create booking.<br>Step 4. The system validates authorization/input and executes: create(req, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-14 Claim Booking

| UC ID and Name | UC-14 Claim Booking |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales Staff needs to claim booking. |  |  |
| Description | Perform Claim Booking using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Claim Booking is published.<br>PRE-3. Sales Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Sales Staff opens the Claim Booking function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Sales Staff provides input: claim booking from queue.<br>Step 4. The system validates authorization/input and executes: claim(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Sales Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-15 Decline Booking

| UC ID and Name | UC-15 Decline Booking |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales Staff needs to decline booking. |  |  |
| Description | Perform Decline Booking using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Decline Booking is published.<br>PRE-3. Sales Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Sales Staff opens the Decline Booking function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Sales Staff provides input: decline booking.<br>Step 4. The system validates authorization/input and executes: decline(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Sales Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-16 Cancel Booking

| UC ID and Name | UC-16 Cancel Booking |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to cancel booking. |  |  |
| Description | Perform Cancel Booking using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Cancel Booking is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Cancel Booking function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: cancel booking with reason.<br>Step 4. The system validates authorization/input and executes: cancel(id, reason, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-17 Create Booking Version Proposal

| UC ID and Name | UC-17 Create Booking Version Proposal |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales Staff needs to create booking version proposal. |  |  |
| Description | Perform Create Booking Version Proposal using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Create Booking Version Proposal is published.<br>PRE-3. Sales Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Sales Staff opens the Create Booking Version Proposal function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Sales Staff provides input: create version proposal.<br>Step 4. The system validates authorization/input and executes: createProposal(bookingId, request, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Sales Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-18 Accept Booking Version

| UC ID and Name | UC-18 Accept Booking Version |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to accept booking version. |  |  |
| Description | Perform Accept Booking Version using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Accept Booking Version is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Accept Booking Version function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: accept proposed version.<br>Step 4. The system validates authorization/input and executes: accept(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-19 Reject Booking Version

| UC ID and Name | UC-19 Reject Booking Version |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to reject booking version. |  |  |
| Description | Perform Reject Booking Version using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Reject Booking Version is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Reject Booking Version function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: reject proposed version.<br>Step 4. The system validates authorization/input and executes: reject(id, reason, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-20 Create Contract

| UC ID and Name | UC-20 Create Contract |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales Staff needs to create contract. |  |  |
| Description | Perform Create Contract using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Create Contract is published.<br>PRE-3. Sales Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Sales Staff opens the Create Contract function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Sales Staff provides input: create contract draft.<br>Step 4. The system validates authorization/input and executes: createDraft(bookingVersionId, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Sales Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-21 Upload Signed Contract

| UC ID and Name | UC-21 Upload Signed Contract |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales Staff needs to upload signed contract. |  |  |
| Description | Perform Upload Signed Contract using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Upload Signed Contract is published.<br>PRE-3. Sales Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Sales Staff opens the Upload Signed Contract function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Sales Staff provides input: upload signed PDF.<br>Step 4. The system validates authorization/input and executes: attachSignedFile(id, file, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Sales Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-22 Extract Contract Amounts

| UC ID and Name | UC-22 Extract Contract Amounts |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales Staff needs to extract contract amounts. |  |  |
| Description | Perform Extract Contract Amounts using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Extract Contract Amounts is published.<br>PRE-3. Sales Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Sales Staff opens the Extract Contract Amounts function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Sales Staff provides input: extract amounts from signed contract.<br>Step 4. The system validates authorization/input and executes: extractAmounts(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Sales Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-23 Finalize Contract

| UC ID and Name | UC-23 Finalize Contract |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to finalize contract. |  |  |
| Description | Perform Finalize Contract using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Finalize Contract is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Finalize Contract function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: finalize signed contract.<br>Step 4. The system validates authorization/input and executes: finalizeSignedContract(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-24 Import Roster Spreadsheet

| UC ID and Name | UC-24 Import Roster Spreadsheet |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to import roster spreadsheet. |  |  |
| Description | Perform Import Roster Spreadsheet using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Import Roster Spreadsheet is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Import Roster Spreadsheet function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: upload roster spreadsheet.<br>Step 4. The system validates authorization/input and executes: importRoster(bookingId, file, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-25 Add Roster Student

| UC ID and Name | UC-25 Add Roster Student |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to add roster student. |  |  |
| Description | Perform Add Roster Student using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Add Roster Student is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Add Roster Student function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: add student to roster.<br>Step 4. The system validates authorization/input and executes: createStudent(bookingId, request).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-26 Update Roster Student Medical Info

| UC ID and Name | UC-26 Update Roster Student Medical Info |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to update roster student medical info. |  |  |
| Description | Perform Update Roster Student Medical Info using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Update Roster Student Medical Info is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Update Roster Student Medical Info function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: upsert medical info.<br>Step 4. The system validates authorization/input and executes: upsert(studentId, medicalRequest).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-27 Manage Accompanying Staff

| UC ID and Name | UC-27 Manage Accompanying Staff |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to manage accompanying staff. |  |  |
| Description | Perform Manage Accompanying Staff using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Manage Accompanying Staff is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Manage Accompanying Staff function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: manage accompanying adults.<br>Step 4. The system validates authorization/input and executes: create/update/delete accompanying.<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-28 Confirm Operation Plan Roster

| UC ID and Name | UC-28 Confirm Operation Plan Roster |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to confirm operation plan roster. |  |  |
| Description | Perform Confirm Operation Plan Roster using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Confirm Operation Plan Roster is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Confirm Operation Plan Roster function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: confirm / lock roster on plan.<br>Step 4. The system validates authorization/input and executes: confirmRoster(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-29 Dispatch Parent Consent Package

| UC ID and Name | UC-29 Dispatch Parent Consent Package |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to dispatch parent consent package. |  |  |
| Description | Perform Dispatch Parent Consent Package using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Dispatch Parent Consent Package is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Dispatch Parent Consent Package function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: dispatch consent package.<br>Step 4. The system validates authorization/input and executes: dispatch(planId, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-30 Submit Public Parent Consent

| UC ID and Name | UC-30 Submit Public Parent Consent |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to submit public parent consent. |  |  |
| Description | Perform Submit Public Parent Consent using the approved WebApp PublicConsentPage flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp PublicConsentPage channel is available.<br>PRE-2. Required public/authenticated configuration for Submit Public Parent Consent is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the Submit Public Parent Consent function on WebApp PublicConsentPage.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: open link + OTP + submit FACE choice.<br>Step 4. The system validates authorization/input and executes: submit(token, otp, choices).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp PublicConsentPage. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-31 Face Consent Deadline Auto-Decline

| UC ID and Name | UC-31 Face Consent Deadline Auto-Decline |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | System | Secondary Actors | None |
| Trigger | System needs to face consent deadline auto-decline. |  |  |
| Description | Perform Face Consent Deadline Auto-Decline using the approved Scheduler flow for the actor role. |  |  |
| Preconditions | PRE-1. The Scheduler channel is available.<br>PRE-2. Required public/authenticated configuration for Face Consent Deadline Auto-Decline is published.<br>PRE-3. System meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. System opens the Face Consent Deadline Auto-Decline function on Scheduler.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. System provides input: scheduled tick.<br>Step 4. The system validates authorization/input and executes: autoDeclineExpired().<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. System cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: Scheduler. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-32 Claim Operation Plan

| UC ID and Name | UC-32 Claim Operation Plan |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to claim operation plan. |  |  |
| Description | Perform Claim Operation Plan using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Claim Operation Plan is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Claim Operation Plan function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: claim operation plan.<br>Step 4. The system validates authorization/input and executes: claim(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-33 Submit Operation Plan for Review

| UC ID and Name | UC-33 Submit Operation Plan for Review |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to submit operation plan for review. |  |  |
| Description | Perform Submit Operation Plan for Review using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Submit Operation Plan for Review is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Submit Operation Plan for Review function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: submit plan for review.<br>Step 4. The system validates authorization/input and executes: submit(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-34 Review Operation Plan

| UC ID and Name | UC-34 Review Operation Plan |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to review operation plan. |  |  |
| Description | Perform Review Operation Plan using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Review Operation Plan is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Review Operation Plan function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: approve or request changes.<br>Step 4. The system validates authorization/input and executes: review(id, decision, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-35 Lock Operation Plan to READY

| UC ID and Name | UC-35 Lock Operation Plan to READY |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to lock operation plan to ready. |  |  |
| Description | Perform Lock Operation Plan to READY using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Lock Operation Plan to READY is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Lock Operation Plan to READY function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: lock plan to READY.<br>Step 4. The system validates authorization/input and executes: lock(id, actor) after readyCheck.<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-36 Start Operation Plan

| UC ID and Name | UC-36 Start Operation Plan |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to start operation plan. |  |  |
| Description | Perform Start Operation Plan using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Start Operation Plan is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Start Operation Plan function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: start operation.<br>Step 4. The system validates authorization/input and executes: start(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-37 Complete Operation Plan

| UC ID and Name | UC-37 Complete Operation Plan |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to complete operation plan. |  |  |
| Description | Perform Complete Operation Plan using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Complete Operation Plan is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Complete Operation Plan function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: complete operation.<br>Step 4. The system validates authorization/input and executes: complete(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-38 Assign Student to Vehicle

| UC ID and Name | UC-38 Assign Student to Vehicle |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to assign student to vehicle. |  |  |
| Description | Perform Assign Student to Vehicle using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Assign Student to Vehicle is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Assign Student to Vehicle function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: assign student to vehicle.<br>Step 4. The system validates authorization/input and executes: assignStudentVehicle(planId, studentId, vehicleId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-39 Assign Tour Guide to Vehicle

| UC ID and Name | UC-39 Assign Tour Guide to Vehicle |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to assign tour guide to vehicle. |  |  |
| Description | Perform Assign Tour Guide to Vehicle using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Assign Tour Guide to Vehicle is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Assign Tour Guide to Vehicle function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: assign guide to vehicle.<br>Step 4. The system validates authorization/input and executes: assignGuide(planId, vehicleRowId, guideId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-40 Upload Operation Plan Insurance

| UC ID and Name | UC-40 Upload Operation Plan Insurance |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to upload operation plan insurance. |  |  |
| Description | Perform Upload Operation Plan Insurance using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Upload Operation Plan Insurance is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Upload Operation Plan Insurance function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: upload insurance document.<br>Step 4. The system validates authorization/input and executes: upload(planId, file, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-41 Manage Operation Prep Tasks

| UC ID and Name | UC-41 Manage Operation Prep Tasks |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to manage operation prep tasks. |  |  |
| Description | Perform Manage Operation Prep Tasks using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Manage Operation Prep Tasks is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Manage Operation Prep Tasks function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: create/update prep task.<br>Step 4. The system validates authorization/input and executes: create / updateStatus.<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-42 Dispatch Parent Invitations

| UC ID and Name | UC-42 Dispatch Parent Invitations |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to dispatch parent invitations. |  |  |
| Description | Perform Dispatch Parent Invitations using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Dispatch Parent Invitations is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Dispatch Parent Invitations function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: dispatch parent invitations.<br>Step 4. The system validates authorization/input and executes: invite(batchRequest).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-43 Accept Parent Invitation

| UC ID and Name | UC-43 Accept Parent Invitation |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to accept parent invitation. |  |  |
| Description | Perform Accept Parent Invitation using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Accept Parent Invitation is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the Accept Parent Invitation function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: accept invitation token.<br>Step 4. The system validates authorization/input and executes: accept(token) / setPassword.<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-44 Link Parent to Child

| UC ID and Name | UC-44 Link Parent to Child |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to link parent to child. |  |  |
| Description | Perform Link Parent to Child using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Link Parent to Child is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the Link Parent to Child function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: link parent to child.<br>Step 4. The system validates authorization/input and executes: linkChild / linkChildByStudentId.<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-45 Verify Parent Trip Link

| UC ID and Name | UC-45 Verify Parent Trip Link |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to verify parent trip link. |  |  |
| Description | Perform Verify Parent Trip Link using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Verify Parent Trip Link is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the Verify Parent Trip Link function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: verify trip link OTP.<br>Step 4. The system validates authorization/input and executes: verifyTripLinkOtp(otp).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-46 Dispatch Accompanying Field Invitations

| UC ID and Name | UC-46 Dispatch Accompanying Field Invitations |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to dispatch accompanying field invitations. |  |  |
| Description | Perform Dispatch Accompanying Field Invitations using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Dispatch Accompanying Field Invitations is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Dispatch Accompanying Field Invitations function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: invite accompanying field staff.<br>Step 4. The system validates authorization/input and executes: invite(batch).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-47 Start Attendance Session

| UC ID and Name | UC-47 Start Attendance Session |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to start attendance session. |  |  |
| Description | Perform Start Attendance Session using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Start Attendance Session is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Start Attendance Session function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: start attendance session.<br>Step 4. The system validates authorization/input and executes: startSession(tourId, checkpointId, mode).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AT-01, BR-AT-02, BR-AT-03, BR-AT-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP07. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-48 Capture Face Attendance

| UC ID and Name | UC-48 Capture Face Attendance |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to capture face attendance. |  |  |
| Description | Perform Capture Face Attendance using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Capture Face Attendance is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Capture Face Attendance function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: capture face for attendance.<br>Step 4. The system validates authorization/input and executes: captureAttendance(sessionId, image).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AT-01, BR-AT-02, BR-AT-03, BR-AT-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP07. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-49 Override Attendance Record

| UC ID and Name | UC-49 Override Attendance Record |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to override attendance record. |  |  |
| Description | Perform Override Attendance Record using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Override Attendance Record is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Override Attendance Record function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: manual override attendance.<br>Step 4. The system validates authorization/input and executes: overrideRecord(...).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AT-01, BR-AT-02, BR-AT-03, BR-AT-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP07. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-50 Close Attendance Session

| UC ID and Name | UC-50 Close Attendance Session |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to close attendance session. |  |  |
| Description | Perform Close Attendance Session using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Close Attendance Session is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Close Attendance Session function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: close attendance session.<br>Step 4. The system validates authorization/input and executes: closeSession(sessionId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AT-01, BR-AT-02, BR-AT-03, BR-AT-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP07. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-51 Confirm Vehicle Inspection

| UC ID and Name | UC-51 Confirm Vehicle Inspection |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to confirm vehicle inspection. |  |  |
| Description | Perform Confirm Vehicle Inspection using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Confirm Vehicle Inspection is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Confirm Vehicle Inspection function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: confirm vehicle inspection with OTP.<br>Step 4. The system validates authorization/input and executes: confirm(planId, vehicleId, otp, checklist).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AT-01, BR-AT-02, BR-AT-03, BR-AT-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP07. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-52 Enroll Student Face Vectors

| UC ID and Name | UC-52 Enroll Student Face Vectors |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Teacher | Secondary Actors | None |
| Trigger | Teacher needs to enroll student face vectors. |  |  |
| Description | Perform Enroll Student Face Vectors using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Enroll Student Face Vectors is published.<br>PRE-3. Teacher meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Teacher opens the Enroll Student Face Vectors function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Teacher provides input: enroll multi-angle face.<br>Step 4. The system validates authorization/input and executes: enrollMultiAngle(studentId, images).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Teacher cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AT-01, BR-AT-02, BR-AT-03, BR-AT-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP07. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-53 Assign Tracking Device to Operation

| UC ID and Name | UC-53 Assign Tracking Device to Operation |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to assign tracking device to operation. |  |  |
| Description | Perform Assign Tracking Device to Operation using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Assign Tracking Device to Operation is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Assign Tracking Device to Operation function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: assign tracker to vehicle/student.<br>Step 4. The system validates authorization/input and executes: assignTracker / assign(...).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-54 Ingest Telemetry

| UC ID and Name | UC-54 Ingest Telemetry |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | GPS/LBS Device | Secondary Actors | None |
| Trigger | GPS/LBS Device needs to ingest telemetry. |  |  |
| Description | Perform Ingest Telemetry using the approved GPS Device Gateway flow for the actor role. |  |  |
| Preconditions | PRE-1. The GPS Device Gateway channel is available.<br>PRE-2. Required public/authenticated configuration for Ingest Telemetry is published.<br>PRE-3. GPS/LBS Device meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. GPS/LBS Device opens the Ingest Telemetry function on GPS Device Gateway.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. GPS/LBS Device provides input: POST telemetry payload.<br>Step 4. The system validates authorization/input and executes: ingest(request) with HMAC v2.<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. GPS/LBS Device cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: GPS Device Gateway. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-55 Stream Realtime Tracking

| UC ID and Name | UC-55 Stream Realtime Tracking |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Tour Operator Staff needs to stream realtime tracking. |  |  |
| Description | Perform Stream Realtime Tracking using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Stream Realtime Tracking is published.<br>PRE-3. Tour Operator Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the Stream Realtime Tracking function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Operator Staff provides input: open realtime tracking stream.<br>Step 4. The system validates authorization/input and executes: createTicket + stream(SSE).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Operator Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-56 Record Vehicle Departure Journey

| UC ID and Name | UC-56 Record Vehicle Departure Journey |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to record vehicle departure journey. |  |  |
| Description | Perform Record Vehicle Departure Journey using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Record Vehicle Departure Journey is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Record Vehicle Departure Journey function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: confirm vehicle departure.<br>Step 4. The system validates authorization/input and executes: confirmDeparture(operationPlanId, vehicleId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-57 Record Vehicle Arrival Journey

| UC ID and Name | UC-57 Record Vehicle Arrival Journey |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to record vehicle arrival journey. |  |  |
| Description | Perform Record Vehicle Arrival Journey using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Record Vehicle Arrival Journey is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Record Vehicle Arrival Journey function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: confirm vehicle arrival.<br>Step 4. The system validates authorization/input and executes: confirmArrival(journeyId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-58 Replace Tracker by QR Scan

| UC ID and Name | UC-58 Replace Tracker by QR Scan |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to replace tracker by qr scan. |  |  |
| Description | Perform Replace Tracker by QR Scan using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Replace Tracker by QR Scan is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Replace Tracker by QR Scan function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: scan QR to replace tracker.<br>Step 4. The system validates authorization/input and executes: replaceByQr(...).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-59 Upload Tour Media

| UC ID and Name | UC-59 Upload Tour Media |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to upload tour media. |  |  |
| Description | Perform Upload Tour Media using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Upload Tour Media is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Upload Tour Media function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: upload tour photo/video.<br>Step 4. The system validates authorization/input and executes: upload(tourId, file, tags).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-MD-01, BR-MD-02, BR-MD-03 |  |  |
| Other Information | Group: EP10. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-60 Moderate Tour Media

| UC ID and Name | UC-60 Moderate Tour Media |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to moderate tour media. |  |  |
| Description | Perform Moderate Tour Media using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Moderate Tour Media is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Moderate Tour Media function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: approve/hide/delete media.<br>Step 4. The system validates authorization/input and executes: moderate / hideByPolicy.<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-MD-01, BR-MD-02, BR-MD-03 |  |  |
| Other Information | Group: EP10. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-61 Start Livestream

| UC ID and Name | UC-61 Start Livestream |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to start livestream. |  |  |
| Description | Perform Start Livestream using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Start Livestream is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Start Livestream function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: start livestream.<br>Step 4. The system validates authorization/input and executes: startLivestream(tourId, options).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-MD-01, BR-MD-02, BR-MD-03 |  |  |
| Other Information | Group: EP10. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-62 Watch Livestream

| UC ID and Name | UC-62 Watch Livestream |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to watch livestream. |  |  |
| Description | Perform Watch Livestream using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Watch Livestream is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the Watch Livestream function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: watch active livestream.<br>Step 4. The system validates authorization/input and executes: watchLivestream(sessionId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-MD-01, BR-MD-02, BR-MD-03 |  |  |
| Other Information | Group: EP10. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-63 Stop Livestream

| UC ID and Name | UC-63 Stop Livestream |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to stop livestream. |  |  |
| Description | Perform Stop Livestream using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Stop Livestream is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Stop Livestream function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: stop livestream.<br>Step 4. The system validates authorization/input and executes: stopLivestream(sessionId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-MD-01, BR-MD-02, BR-MD-03 |  |  |
| Other Information | Group: EP10. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-64 Report Incident

| UC ID and Name | UC-64 Report Incident |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to report incident. |  |  |
| Description | Perform Report Incident using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Report Incident is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Report Incident function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: report incident.<br>Step 4. The system validates authorization/input and executes: create(reportRequest).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-IN-01, BR-IN-02, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP09. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-65 Report Missing Student

| UC ID and Name | UC-65 Report Missing Student |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | None |
| Trigger | Tour Guide needs to report missing student. |  |  |
| Description | Perform Report Missing Student using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Report Missing Student is published.<br>PRE-3. Tour Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Guide opens the Report Missing Student function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Guide provides input: report missing student.<br>Step 4. The system validates authorization/input and executes: missingStudent(...).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-IN-01, BR-IN-02, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP09. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-66 Escalate Resolve Incident

| UC ID and Name | UC-66 Escalate Resolve Incident |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to escalate resolve incident. |  |  |
| Description | Perform Escalate Resolve Incident using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Escalate Resolve Incident is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Escalate Resolve Incident function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: escalate or resolve incident.<br>Step 4. The system validates authorization/input and executes: escalate / resolve.<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-IN-01, BR-IN-02, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP09. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-67 List Notifications

| UC ID and Name | UC-67 List Notifications |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to list notifications. |  |  |
| Description | Perform List Notifications using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for List Notifications is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the List Notifications function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: list notifications.<br>Step 4. The system validates authorization/input and executes: list(accountId, page).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-NT-01, BR-NT-02 |  |  |
| Other Information | Group: EP13. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-68 Mark Notification Read

| UC ID and Name | UC-68 Mark Notification Read |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to mark notification read. |  |  |
| Description | Perform Mark Notification Read using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Mark Notification Read is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the Mark Notification Read function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: mark notification read.<br>Step 4. The system validates authorization/input and executes: markRead(recipientId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-NT-01, BR-NT-02 |  |  |
| Other Information | Group: EP13. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-69 Publish Blog Post

| UC ID and Name | UC-69 Publish Blog Post |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to publish blog post. |  |  |
| Description | Perform Publish Blog Post using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Publish Blog Post is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Publish Blog Post function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: publish blog post.<br>Step 4. The system validates authorization/input and executes: publish(id).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01 |  |  |
| Other Information | Group: EP01. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-70 Tour Closing Complete

| UC ID and Name | UC-70 Tour Closing Complete |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to tour closing complete. |  |  |
| Description | Perform Tour Closing Complete using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Tour Closing Complete is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Tour Closing Complete function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: complete tour closing checklist.<br>Step 4. The system validates authorization/input and executes: completeTour(planId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-CL-01, BR-CL-02, BR-CL-03, BR-CL-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP12. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-71 AI Chat Query

| UC ID and Name | UC-71 AI Chat Query |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to ai chat query. |  |  |
| Description | Perform AI Chat Query using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for AI Chat Query is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the AI Chat Query function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: ask AI assistant a question.<br>Step 4. The system validates authorization/input and executes: query(request, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AI-01, BR-AI-02 |  |  |
| Other Information | Group: EP14. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-72 Manage AI Knowledge Base

| UC ID and Name | UC-72 Manage AI Knowledge Base |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to manage ai knowledge base. |  |  |
| Description | Perform Manage AI Knowledge Base using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Manage AI Knowledge Base is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Manage AI Knowledge Base function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: upsert FAQ / knowledge chunk.<br>Step 4. The system validates authorization/input and executes: upsertChunk(request, admin).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AI-01, BR-AI-02 |  |  |
| Other Information | Group: EP14. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-73 View Analytics Dashboard

| UC ID and Name | UC-73 View Analytics Dashboard |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Manager | Secondary Actors | None |
| Trigger | Manager needs to view analytics dashboard. |  |  |
| Description | Perform View Analytics Dashboard using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for View Analytics Dashboard is published.<br>PRE-3. Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Manager opens the View Analytics Dashboard function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Manager provides input: open analytics dashboard.<br>Step 4. The system validates authorization/input and executes: overview(dateRange).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-AD-01, BR-AD-02, BR-PR-01 |  |  |
| Other Information | Group: EP15. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-74 Publish Tour Package

| UC ID and Name | UC-74 Publish Tour Package |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to publish tour package. |  |  |
| Description | Perform Publish Tour Package using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Publish Tour Package is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Publish Tour Package function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: publish tour package to catalog.<br>Step 4. The system validates authorization/input and executes: publish(packageId, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01 |  |  |
| Other Information | Group: EP01. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-75 Manage Destination

| UC ID and Name | UC-75 Manage Destination |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to manage destination. |  |  |
| Description | Perform Manage Destination using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Manage Destination is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Manage Destination function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: create or activate destination.<br>Step 4. The system validates authorization/input and executes: create(request) / activate(id).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01 |  |  |
| Other Information | Group: EP01. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-76 Manage Activity Template

| UC ID and Name | UC-76 Manage Activity Template |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to manage activity template. |  |  |
| Description | Perform Manage Activity Template using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Manage Activity Template is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Manage Activity Template function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: create activity template for destination.<br>Step 4. The system validates authorization/input and executes: create(request).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01 |  |  |
| Other Information | Group: EP01. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-77 Offline Field Sync

| UC ID and Name | UC-77 Offline Field Sync |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Guide | Secondary Actors | None |
| Trigger | Guide needs to offline field sync. |  |  |
| Description | Perform Offline Field Sync using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Offline Field Sync is published.<br>PRE-3. Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Guide opens the Offline Field Sync function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Guide provides input: upload offline attendance / field batch.<br>Step 4. The system validates authorization/input and executes: sync(batch, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-OF-01, BR-OF-02 |  |  |
| Other Information | Group: EP11. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-78 Tour Closing Confirm Handover

| UC ID and Name | UC-78 Tour Closing Confirm Handover |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to tour closing confirm handover. |  |  |
| Description | Perform Tour Closing Confirm Handover using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Tour Closing Confirm Handover is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Tour Closing Confirm Handover function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: confirm student handover at closing.<br>Step 4. The system validates authorization/input and executes: confirmHandover(planId, request, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-CL-01, BR-CL-02, BR-CL-03, BR-CL-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP12. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-79 Acknowledge Tracking Alert

| UC ID and Name | UC-79 Acknowledge Tracking Alert |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Ops Lead | Secondary Actors | None |
| Trigger | Ops Lead needs to acknowledge tracking alert. |  |  |
| Description | Perform Acknowledge Tracking Alert using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Acknowledge Tracking Alert is published.<br>PRE-3. Ops Lead meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Ops Lead opens the Acknowledge Tracking Alert function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Ops Lead provides input: acknowledge open tracking alert.<br>Step 4. The system validates authorization/input and executes: acknowledge(alertId, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Ops Lead cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-80 Send Field SOS

| UC ID and Name | UC-80 Send Field SOS |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Guide | Secondary Actors | None |
| Trigger | Guide needs to send field sos. |  |  |
| Description | Perform Send Field SOS using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Send Field SOS is published.<br>PRE-3. Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Guide opens the Send Field SOS function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Guide provides input: press SOS on field app.<br>Step 4. The system validates authorization/input and executes: sendSos(request, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-81 Create Staff Account

| UC ID and Name | UC-81 Create Staff Account |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to create staff account. |  |  |
| Description | Perform Create Staff Account using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Create Staff Account is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Create Staff Account function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: provision staff account with role.<br>Step 4. The system validates authorization/input and executes: createStaff(request, admin).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-AD-01, BR-AD-02, BR-PR-01 |  |  |
| Other Information | Group: EP15. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-82 Update Role Permissions

| UC ID and Name | UC-82 Update Role Permissions |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to update role permissions. |  |  |
| Description | Perform Update Role Permissions using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Update Role Permissions is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Update Role Permissions function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: edit RBAC permissions JSON for role.<br>Step 4. The system validates authorization/input and executes: updateRolePermissions(roleId, permissions, admin).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-AD-01, BR-AD-02, BR-PR-01 |  |  |
| Other Information | Group: EP15. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-83 Parent Current Tour Dashboard

| UC ID and Name | UC-83 Parent Current Tour Dashboard |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to parent current tour dashboard. |  |  |
| Description | Perform Parent Current Tour Dashboard using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Parent Current Tour Dashboard is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the Parent Current Tour Dashboard function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: open parent current tour screen.<br>Step 4. The system validates authorization/input and executes: currentTour(parentProfileId).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-CN-05, BR-CN-06 |  |  |
| Other Information | Group: EP06. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-84 Verify Operation Plan Insurance

| UC ID and Name | UC-84 Verify Operation Plan Insurance |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to verify operation plan insurance. |  |  |
| Description | Perform Verify Operation Plan Insurance using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Verify Operation Plan Insurance is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Verify Operation Plan Insurance function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: verify uploaded insurance document.<br>Step 4. The system validates authorization/input and executes: verify(planId, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-85 Lock Operation Plan Roster

| UC ID and Name | UC-85 Lock Operation Plan Roster |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Ops Lead | Secondary Actors | None |
| Trigger | Ops Lead needs to lock operation plan roster. |  |  |
| Description | Perform Lock Operation Plan Roster using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Lock Operation Plan Roster is published.<br>PRE-3. Ops Lead meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Ops Lead opens the Lock Operation Plan Roster function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Ops Lead provides input: lock roster after school confirmation.<br>Step 4. The system validates authorization/input and executes: lockRoster(planId, actor, request).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Ops Lead cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-86 Register GPS Tracking Device

| UC ID and Name | UC-86 Register GPS Tracking Device |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to register gps tracking device. |  |  |
| Description | Perform Register GPS Tracking Device using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Register GPS Tracking Device is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Register GPS Tracking Device function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: register GPS device into inventory.<br>Step 4. The system validates authorization/input and executes: register(request, admin).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-87 Manage Transport Provider

| UC ID and Name | UC-87 Manage Transport Provider |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to manage transport provider. |  |  |
| Description | Perform Manage Transport Provider using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Manage Transport Provider is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Manage Transport Provider function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: create transport provider.<br>Step 4. The system validates authorization/input and executes: create(request).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-88 Manage Vehicle Fleet

| UC ID and Name | UC-88 Manage Vehicle Fleet |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to manage vehicle fleet. |  |  |
| Description | Perform Manage Vehicle Fleet using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Manage Vehicle Fleet is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Manage Vehicle Fleet function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: register vehicle under provider.<br>Step 4. The system validates authorization/input and executes: create(request).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-89 Register Tour Guide

| UC ID and Name | UC-89 Register Tour Guide |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to register tour guide. |  |  |
| Description | Perform Register Tour Guide using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Register Tour Guide is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Register Tour Guide function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: register tour guide profile.<br>Step 4. The system validates authorization/input and executes: register(request, admin).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-90 Manage Managed School

| UC ID and Name | UC-90 Manage Managed School |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to manage managed school. |  |  |
| Description | Perform Manage Managed School using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Manage Managed School is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Manage Managed School function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: create managed school master record.<br>Step 4. The system validates authorization/input and executes: create(request, admin).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-AD-01, BR-AD-02, BR-PR-01 |  |  |
| Other Information | Group: EP15. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-91 Confirm Contract Amounts

| UC ID and Name | UC-91 Confirm Contract Amounts |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales Staff needs to confirm contract amounts. |  |  |
| Description | Perform Confirm Contract Amounts using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Confirm Contract Amounts is published.<br>PRE-3. Sales Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Sales Staff opens the Confirm Contract Amounts function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Sales Staff provides input: confirm OCR/proposal commercial amounts.<br>Step 4. The system validates authorization/input and executes: confirmAmounts(id, amounts, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Sales Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-92 Submit Contract for Review

| UC ID and Name | UC-92 Submit Contract for Review |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales Staff needs to submit contract for review. |  |  |
| Description | Perform Submit Contract for Review using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Submit Contract for Review is published.<br>PRE-3. Sales Staff meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Sales Staff opens the Submit Contract for Review function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Sales Staff provides input: submit signed contract for TM review.<br>Step 4. The system validates authorization/input and executes: submitReview(id, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Sales Staff cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-93 Record School Booking Rejection

| UC ID and Name | UC-93 Record School Booking Rejection |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to record school booking rejection. |  |  |
| Description | Perform Record School Booking Rejection using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Record School Booking Rejection is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Record School Booking Rejection function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: school records rejection of booking/proposal.<br>Step 4. The system validates authorization/input and executes: recordRejection(id, request, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-BK-01, BR-BK-02, BR-BK-03, BR-BK-04, BR-CT-01, BR-CT-02, BR-CT-03, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-94 Record Staff Authorization

| UC ID and Name | UC-94 Record Staff Authorization |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Ops Lead | Secondary Actors | None |
| Trigger | Ops Lead needs to record staff authorization. |  |  |
| Description | Perform Record Staff Authorization using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Record Staff Authorization is published.<br>PRE-3. Ops Lead meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Ops Lead opens the Record Staff Authorization function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Ops Lead provides input: staff records paper/phone authorization for student scope.<br>Step 4. The system validates authorization/input and executes: recordByStaff(request, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Ops Lead cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-95 Parent Submit Trip Consents

| UC ID and Name | UC-95 Parent Submit Trip Consents |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to parent submit trip consents. |  |  |
| Description | Perform Parent Submit Trip Consents using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Parent Submit Trip Consents is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the Parent Submit Trip Consents function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: parent submits trip consent scopes in-app.<br>Step 4. The system validates authorization/input and executes: submitTripConsents(request, parent).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-CN-05, BR-CN-06 |  |  |
| Other Information | Group: EP06. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-96 Parent Enroll Linked Student Face

| UC ID and Name | UC-96 Parent Enroll Linked Student Face |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to enroll face samples for an already-linked child so face attendance can run on tour. |  |  |
| Description | Parent uses MobileApp ParentFaceEnroll to capture/upload face samples for a linked student. The system verifies an active parent trip link, stores the sample image, embeds via InsightFace, and persists face_embedding / face_sample_submissions for attendance readiness. |  |  |
| Preconditions | PRE-1. Parent is authenticated on MobileApp.<br>PRE-2. Parent has an ACTIVE parent–child link and ACTIVE parent trip link for the student.<br>PRE-3. Target roster student exists on an eligible operation plan.<br>PRE-4. Camera/on-device face capture or image upload is available on the device. |  |  |
| Postconditions | POST-1. Face sample submission is stored (status ENROLLING) and linked to the student.<br>POST-2. Face embedding is persisted (or quality rejection is returned without corrupting prior valid state).<br>POST-3. Downstream consumers (attendance needs-enroll, reminders, search sync) can observe enrollment state. |  |  |
| Normal Flow | Step 1. Parent opens Face Enroll from Parent dashboard for a linked child.<br>Step 2. MobileApp captures face image(s) / on-device embedding.<br>Step 3. Parent submits upload to POST /api/v1/parents/children/{studentId}/face/samples/upload (or JSON submitFaceSample with imageUrl).<br>Step 4. ParentChildController authenticates Parent and calls ParentChildService.uploadFaceSample / submitFaceSample.<br>Step 5. Service asserts active trip link, uploads image via FaceVectorService, and enrolls embedding via InsightFace.<br>Step 6. System inserts face_sample_submissions and returns ParentFaceSampleResponse; UI shows success. |  |  |
| Alternative Flows | AF1. Parent cancels camera capture — no API call; no state change.<br>AF2. Parent retries after quality guidance — new upload creates a new submission attempt.<br>AF3. Parent uses JSON imageUrl path (submitFaceSample) when image was pre-uploaded. |  |  |
| Exceptions | E1. Unauthorized / non-Parent — 401/403; no enrollment.<br>E2. No active parent trip link — 403 PARENT_TRIP_LINK_REQUIRED; enrollment blocked.<br>E3. Embedding quality too low — 422 FACE_QUALITY_LOW; UI prompts recapture.<br>E4. Storage/InsightFace failure — system returns error; parent may retry. |  |  |
| Priority | High |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-CN-05, BR-CN-06 |  |  |
| Other Information | Group: EP06. UI: MobileApp. |  |  |
| Assumptions | Child is already linked (UC-44) and trip link verified when required; InsightFace and object storage are available; teacher-assisted enroll (UC-52) remains a fallback. |  |  |

### UC-97 Tour Closing Return Devices

| UC ID and Name | UC-97 Tour Closing Return Devices |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to tour closing return devices. |  |  |
| Description | Perform Tour Closing Return Devices using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Tour Closing Return Devices is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Tour Closing Return Devices function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: return GPS devices at tour closing.<br>Step 4. The system validates authorization/input and executes: returnDevices(planId, request, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-CL-01, BR-CL-02, BR-CL-03, BR-CL-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP12. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-98 Tour Closing Generate Report

| UC ID and Name | UC-98 Tour Closing Generate Report |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to tour closing generate report. |  |  |
| Description | Perform Tour Closing Generate Report using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Tour Closing Generate Report is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Tour Closing Generate Report function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: generate tour closing report.<br>Step 4. The system validates authorization/input and executes: generateReport(planId, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-CL-01, BR-CL-02, BR-CL-03, BR-CL-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP12. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-99 Tour Closing Submit Feedback

| UC ID and Name | UC-99 Tour Closing Submit Feedback |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to tour closing submit feedback. |  |  |
| Description | Perform Tour Closing Submit Feedback using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Tour Closing Submit Feedback is published.<br>PRE-3. School Representative meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. School Representative opens the Tour Closing Submit Feedback function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. School Representative provides input: submit post-tour feedback.<br>Step 4. The system validates authorization/input and executes: submitFeedback(planId, request, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. School Representative cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-CL-01, BR-CL-02, BR-CL-03, BR-CL-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP12. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-100 Complete Attendance Checkpoint

| UC ID and Name | UC-100 Complete Attendance Checkpoint |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Guide | Secondary Actors | None |
| Trigger | Guide needs to complete attendance checkpoint. |  |  |
| Description | Perform Complete Attendance Checkpoint using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Complete Attendance Checkpoint is published.<br>PRE-3. Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Guide opens the Complete Attendance Checkpoint function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Guide provides input: mark itinerary checkpoint completed.<br>Step 4. The system validates authorization/input and executes: completeCheckpoint(checkpointId, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AT-01, BR-AT-02, BR-AT-03, BR-AT-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP07. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-101 Update Pre Trip Checklist

| UC ID and Name | UC-101 Update Pre Trip Checklist |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Guide | Secondary Actors | None |
| Trigger | Guide needs to update pre trip checklist. |  |  |
| Description | Perform Update Pre Trip Checklist using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Update Pre Trip Checklist is published.<br>PRE-3. Guide meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Guide opens the Update Pre Trip Checklist function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Guide provides input: update pre-trip vehicle checklist.<br>Step 4. The system validates authorization/input and executes: updatePreTripChecklist(vehicleId, items, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Guide cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-AT-01, BR-AT-02, BR-AT-03, BR-AT-04, BR-WF-01, BR-WF-02, BR-WF-03, BR-WF-04 |  |  |
| Other Information | Group: EP07. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-102 Like Tour Media

| UC ID and Name | UC-102 Like Tour Media |  |  |
|---|---|---|---|
| Created By | GiapPQ | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to like tour media. |  |  |
| Description | Perform Like Tour Media using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Like Tour Media is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the Like Tour Media function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: like an approved tour media item.<br>Step 4. The system validates authorization/input and executes: toggleLike(mediaId, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-MD-01, BR-MD-02, BR-MD-03 |  |  |
| Other Information | Group: EP10. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-103 Get Livestream Replay

| UC ID and Name | UC-103 Get Livestream Replay |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to get livestream replay. |  |  |
| Description | Perform Get Livestream Replay using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Get Livestream Replay is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the Get Livestream Replay function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: open livestream replay URL.<br>Step 4. The system validates authorization/input and executes: presignReplay(sessionId, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-MD-01, BR-MD-02, BR-MD-03 |  |  |
| Other Information | Group: EP10. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-104 Search Students And Media

| UC ID and Name | UC-104 Search Students And Media |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Ops Lead | Secondary Actors | None |
| Trigger | Ops Lead needs to search students and media. |  |  |
| Description | Perform Search Students And Media using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Search Students And Media is published.<br>PRE-3. Ops Lead meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Ops Lead opens the Search Students And Media function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Ops Lead provides input: search students or tour media.<br>Step 4. The system validates authorization/input and executes: searchStudents(q) / searchMedia(q).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Ops Lead cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-AD-01, BR-AD-02, BR-PR-01 |  |  |
| Other Information | Group: EP15. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-105 Register Notification Device Token

| UC ID and Name | UC-105 Register Notification Device Token |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | User needs to register notification device token. |  |  |
| Description | Perform Register Notification Device Token using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Register Notification Device Token is published.<br>PRE-3. User meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. User opens the Register Notification Device Token function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. User provides input: register FCM/APNs device token.<br>Step 4. The system validates authorization/input and executes: registerDeviceToken(request, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. User cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-NT-01, BR-NT-02 |  |  |
| Other Information | Group: EP13. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-106 View Public Blog Post

| UC ID and Name | UC-106 View Public Blog Post |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Guest | Secondary Actors | None |
| Trigger | Guest needs to view public blog post. |  |  |
| Description | Perform View Public Blog Post using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for View Public Blog Post is published.<br>PRE-3. Guest meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Guest opens the View Public Blog Post function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Guest provides input: open public blog by slug.<br>Step 4. The system validates authorization/input and executes: getBySlug(slug).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Guest cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01 |  |  |
| Other Information | Group: EP01. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-107 Configure Contact Site

| UC ID and Name | UC-107 Configure Contact Site |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to configure contact site. |  |  |
| Description | Perform Configure Contact Site using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Configure Contact Site is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Configure Contact Site function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: update public contact page config.<br>Step 4. The system validates authorization/input and executes: update(config, admin).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01 |  |  |
| Other Information | Group: EP01. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-108 Get App Distribution Config

| UC ID and Name | UC-108 Get App Distribution Config |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Guest | Secondary Actors | None |
| Trigger | Guest needs to get app distribution config. |  |  |
| Description | Perform Get App Distribution Config using the approved MobileApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The MobileApp channel is available.<br>PRE-2. Required public/authenticated configuration for Get App Distribution Config is published.<br>PRE-3. Guest meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Guest opens the Get App Distribution Config function on MobileApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Guest provides input: fetch Android/iOS download links.<br>Step 4. The system validates authorization/input and executes: getConfiguration().<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Guest cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01 |  |  |
| Other Information | Group: EP01. UI: MobileApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-109 Parent Invitation Expiry Job

| UC ID and Name | UC-109 Parent Invitation Expiry Job |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Scheduler | Secondary Actors | None |
| Trigger | Scheduler needs to parent invitation expiry job. |  |  |
| Description | Perform Parent Invitation Expiry Job using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Parent Invitation Expiry Job is published.<br>PRE-3. Scheduler meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Scheduler opens the Parent Invitation Expiry Job function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Scheduler provides input: cron expire overdue parent invitations.<br>Step 4. The system validates authorization/input and executes: expireOverdue().<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Scheduler cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-110 Face Enrollment Reminder Job

| UC ID and Name | UC-110 Face Enrollment Reminder Job |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Scheduler | Secondary Actors | None |
| Trigger | Scheduler needs to face enrollment reminder job. |  |  |
| Description | Perform Face Enrollment Reminder Job using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Face Enrollment Reminder Job is published.<br>PRE-3. Scheduler meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Scheduler opens the Face Enrollment Reminder Job function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Scheduler provides input: cron remind parents to enroll face.<br>Step 4. The system validates authorization/input and executes: remindMissingEnrollments().<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Scheduler cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-RS-01, BR-RS-02, BR-RS-03, BR-CN-01, BR-CN-02, BR-CN-03, BR-CN-04, BR-CN-05 |  |  |
| Other Information | Group: EP04. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-111 Post Tour Retention Job

| UC ID and Name | UC-111 Post Tour Retention Job |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Scheduler | Secondary Actors | None |
| Trigger | Scheduler needs to post tour retention job. |  |  |
| Description | Perform Post Tour Retention Job using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Post Tour Retention Job is published.<br>PRE-3. Scheduler meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Scheduler opens the Post Tour Retention Job function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Scheduler provides input: cron purge post-tour retained PII/media.<br>Step 4. The system validates authorization/input and executes: purgeExpiredFaceAndMedia().<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Scheduler cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-AD-01, BR-AD-02, BR-PR-01 |  |  |
| Other Information | Group: EP15. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-112 Update Tracking Policy

| UC ID and Name | UC-112 Update Tracking Policy |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to update tracking policy. |  |  |
| Description | Perform Update Tracking Policy using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Update Tracking Policy is published.<br>PRE-3. Tour Manager meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Tour Manager opens the Update Tracking Policy function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Tour Manager provides input: update per-tour tracking policy.<br>Step 4. The system validates authorization/input and executes: updatePolicy(planId, policy, actor).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Tour Manager cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-113 View Tracking Trail Snapshot

| UC ID and Name | UC-113 View Tracking Trail Snapshot |  |  |
|---|---|---|---|
| Created By | ChienTX | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | None |
| Trigger | Parent needs to view tracking trail snapshot. |  |  |
| Description | Perform View Tracking Trail Snapshot using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for View Tracking Trail Snapshot is published.<br>PRE-3. Parent meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Parent opens the View Tracking Trail Snapshot function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Parent provides input: load vehicle trail / live snapshot.<br>Step 4. The system validates authorization/input and executes: trail(planId, vehicleId, range).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Parent cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-TK-01, BR-TK-02, BR-TK-03, BR-TK-04, BR-TK-05, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP08. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |

### UC-114 Assign Operation Plan

| UC ID and Name | UC-114 Assign Operation Plan |  |  |
|---|---|---|---|
| Created By | HoangDT | Date Created | 05/06/2026 |
| Primary Actor | Admin | Secondary Actors | None |
| Trigger | Admin needs to assign operation plan. |  |  |
| Description | Perform Assign Operation Plan using the approved WebApp flow for the actor role. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Required public/authenticated configuration for Assign Operation Plan is published.<br>PRE-3. Admin meets authorization rules when the operation is protected.<br>PRE-4. Required upstream entities exist (account/booking/plan/session/device as applicable). |  |  |
| Postconditions | POST-1. The requested change is saved with status, timestamp, and actor identity.<br>POST-2. Related audit records, notifications, or downstream workflow states are updated where applicable. |  |  |
| Normal Flow | Step 1. Admin opens the Assign Operation Plan function on WebApp.<br>Step 2. The system presents required inputs and validation rules.<br>Step 3. Admin provides input: admin assigns lead operator to plan.<br>Step 4. The system validates authorization/input and executes: assign(planId, operatorId, admin).<br>Step 5. The system persists results and returns confirmation or the updated view.<br>Step 6. Optional side-effects (notification/audit/workflow handoff) complete successfully. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights errors; no persistent state change.<br>AF2. Admin cancels or navigates away before submit — no change is saved. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Validation or business-rule violation — system returns a clear error and preserves prior valid state.<br>E3. Downstream/system failure — system reports failure and supports retry/offline path when defined. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-RS-03, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-WF-01, BR-WF-02, BR-WF-03 |  |  |
| Other Information | Group: EP05. UI: WebApp. |  |  |
| Assumptions | Users provide accurate information; required external services (auth, storage, face, OCR, LiveKit, MQTT/FCM as applicable) are available. |  |  |
