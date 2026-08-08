# -*- coding: utf-8 -*-
"""Rich PlantUML sequence builders for VentourKid SDS (all 70 features).

Exports:
    build_rich_seq(feat: dict) -> str
"""

from __future__ import annotations

from typing import Callable

# ---------------------------------------------------------------------------
# Core helpers
# ---------------------------------------------------------------------------


def seq_explicit(title: str, participants: list[tuple[str, str, str]], body_lines: list[str]) -> str:
    lines = ["@startuml", f"title {title}", "skinparam shadowing false"]
    for kind, alias, label in participants:
        if kind == "actor":
            lines.append(f'actor "{label}" as {alias}')
        elif kind == "database":
            lines.append(f'database "{label}" as {alias}')
        else:
            lines.append(f'participant "{label}" as {alias}')
    lines.append("")
    lines.extend(body_lines)
    lines.append("@enduml")
    return "\n".join(lines)


def base_participants(
    actor: str,
    ui: str,
    ctrl: str,
    svc: str,
    repo: str,
    extras: list[tuple[str, str, str]] | None = None,
    *,
    include_auth: bool = True,
    include_events: bool = True,
    include_notify: bool = False,
    include_db: bool = True,
) -> list[tuple[str, str, str]]:
    parts: list[tuple[str, str, str]] = [
        ("actor", "Actor", actor),
        ("participant", "UI", ui),
    ]
    if include_auth:
        parts.append(("participant", "Sec", "SecurityFilter"))
    parts.extend(
        [
            ("participant", "Ctrl", ctrl),
            ("participant", "Svc", svc),
        ]
    )
    if extras:
        parts.extend(extras)
    parts.append(("participant", "Repo", repo))
    if include_events:
        parts.append(("participant", "Events", "ApplicationEventPublisher"))
    if include_notify:
        parts.append(("participant", "Notify", "NotificationService"))
    if include_db:
        parts.append(("database", "DB", "PostgreSQL"))
    return parts


def _feat_fields(feat: dict) -> tuple[str, str, str, str, str, str]:
    actor = feat.get("actor", "User")
    ui = feat.get("ui", "WebApp")
    ctrl = feat.get("ctrl", "Controller")
    svc = feat.get("iface") or feat.get("svc", "Service")
    repo = feat.get("repo", "Repository")
    title = feat.get("title", "Feature")
    return title, actor, ui, ctrl, svc, repo


# ---------------------------------------------------------------------------
# Feature META — HTTP, collaborators, error codes (used by template + explicit)
# ---------------------------------------------------------------------------

FEATURE_META: dict[str, dict] = {
    "Login": {
        "http": "POST /api/v1/auth/login",
        "svc_call": "login(loginRequest)",
        "public": True,
        "success": "AuthTokensResponse + Set-Cookie refresh",
        "fail_a": ("rate limited", "429 AUTH_RATE_LIMITED"),
        "fail_b": ("invalid credentials / inactive / mustChangePassword", "401 AUTH_INVALID_CREDENTIALS"),
        "collaborators": [
            ("participant", "RL", "RateLimitService"),
            ("participant", "Enc", "PasswordEncoder"),
            ("participant", "Jwt", "JwtTokenProvider"),
            ("participant", "RT", "RefreshTokenService"),
        ],
    },
    "Register": {
        "http": "POST /api/v1/auth/register",
        "svc_call": "register(registerRequest)",
        "public": True,
        "success": "AccountResponse",
        "fail_a": ("OTP invalid or expired", "400 AUTH_OTP_INVALID"),
        "fail_b": ("email/username already exists", "409 AUTH_ACCOUNT_EXISTS"),
        "collaborators": [
            ("participant", "Otp", "OtpService"),
            ("participant", "Enc", "PasswordEncoder"),
            ("participant", "Roles", "RoleAssignmentService"),
        ],
        "notify": True,
    },
    "Google Login": {
        "http": "POST /api/v1/auth/google",
        "svc_call": "googleLogin(googleLoginRequest)",
        "public": True,
        "success": "AuthTokensResponse",
        "fail_a": ("Google ID token invalid", "401 AUTH_GOOGLE_TOKEN_INVALID"),
        "fail_b": ("account DISABLED", "403 AUTH_ACCOUNT_DISABLED"),
        "collaborators": [
            ("participant", "Ggl", "GoogleTokenProvider"),
            ("participant", "Roles", "RoleAssignmentService"),
            ("participant", "Jwt", "JwtTokenProvider"),
            ("participant", "RT", "RefreshTokenService"),
        ],
    },
    "Refresh Session": {
        "http": "POST /api/v1/auth/refresh",
        "svc_call": "refresh(refreshToken)",
        "public": True,
        "success": "rotated AuthTokensResponse",
        "fail_a": ("rate limited", "429 AUTH_RATE_LIMITED"),
        "fail_b": ("refresh missing/revoked/blacklisted", "401 AUTH_REFRESH_INVALID"),
        "collaborators": [
            ("participant", "RL", "RateLimitService"),
            ("participant", "RT", "RefreshTokenService"),
            ("participant", "Jwt", "JwtTokenProvider"),
            ("participant", "BL", "TokenBlacklistService"),
        ],
    },
    "Logout": {
        "http": "POST /api/v1/auth/logout",
        "svc_call": "logout(refreshToken)",
        "public": True,
        "success": "200 void + clear cookie",
        "fail_a": ("refresh already revoked (idempotent)", "200 already cleared"),
        "fail_b": ("malformed refresh cookie", "401 AUTH_REFRESH_INVALID"),
        "collaborators": [
            ("participant", "RT", "RefreshTokenService"),
            ("participant", "BL", "TokenBlacklistService"),
        ],
    },
    "Reset Password": {
        "http": "POST /api/v1/auth/reset-password",
        "svc_call": "resetPassword(resetPasswordRequest)",
        "public": True,
        "success": "password_hash updated",
        "fail_a": ("OTP expired or mismatch", "400 AUTH_OTP_INVALID"),
        "fail_b": ("account not found", "404 AUTH_ACCOUNT_NOT_FOUND"),
        "collaborators": [
            ("participant", "Otp", "OtpService"),
            ("participant", "Enc", "PasswordEncoder"),
            ("participant", "RT", "RefreshTokenService"),
        ],
        "notify": True,
    },
    "Update Profile": {
        "http": "PUT /api/v1/accounts/me",
        "svc_call": "updateOwnProfile(accountId, request)",
        "success": "AccountResponse",
        "fail_a": ("validation fail", "400 VALIDATION_ERROR"),
        "fail_b": ("phone already used", "409 PROFILE_PHONE_CONFLICT"),
        "collaborators": [("participant", "Val", "ProfileValidator")],
    },
    "Request Account Anonymization": {
        "http": "POST /api/v1/accounts/me/anonymization-requests",
        "svc_call": "requestOwnAnonymization(accountId)",
        "success": "AnonymizationRequestResponse PENDING",
        "fail_a": ("pending request already exists", "409 ANON_REQUEST_EXISTS"),
        "fail_b": ("account already anonymized", "409 ANON_ALREADY_DONE"),
        "collaborators": [("participant", "Audit", "AuditLogService")],
        "notify": True,
    },
    "Approve Anonymization Request": {
        "http": "POST /api/v1/admin/anonymization-requests/{id}/approve",
        "svc_call": "approve(requestId, adminId)",
        "success": "account PII scrubbed + APPROVED",
        "fail_a": ("request not PENDING", "409 ANON_INVALID_STATE"),
        "fail_b": ("admin not authorized", "403 FORBIDDEN"),
        "collaborators": [
            ("participant", "Scrub", "PiiScrubberService"),
            ("participant", "Audit", "AuditLogService"),
        ],
        "notify": True,
    },
    "Search Public Schools": {
        "http": "GET /api/v1/public/schools?q=",
        "svc_call": "search(query, pageable)",
        "public": True,
        "success": "Page<PublicSchoolSearchResponse>",
        "fail_a": ("query too short", "400 VALIDATION_ERROR"),
        "fail_b": ("page size exceeds limit", "400 PAGE_SIZE_INVALID"),
        "collaborators": [("participant", "Cache", "SchoolSearchCache")],
    },
    "Submit School Representative Registration": {
        "http": "POST /api/v1/public/school-representative-registrations",
        "svc_call": "submit(request)",
        "public": True,
        "success": "registration PENDING",
        "fail_a": ("duplicate phone/email", "409 REGISTRATION_CONFLICT"),
        "fail_b": ("Map4D place invalid", "422 PLACE_INVALID"),
        "collaborators": [
            ("participant", "Map", "Map4DPlaceClient"),
            ("participant", "Otp", "OtpService"),
        ],
        "notify": True,
    },
    "Verify School Representative Phone": {
        "http": "POST /api/v1/public/school-representative-registrations/verify-phone",
        "svc_call": "verifyPhone(request)",
        "public": True,
        "success": "phoneVerified=true",
        "fail_a": ("OTP mismatch", "400 AUTH_OTP_INVALID"),
        "fail_b": ("registration not found", "404 REGISTRATION_NOT_FOUND"),
        "collaborators": [("participant", "Otp", "OtpService")],
    },
    "Create Booking": {
        "http": "POST /api/v1/bookings",
        "svc_call": "create(request, actor)",
        "success": "BookingResponse DRAFT/SUBMITTED",
        "fail_a": ("actor not school rep for school", "403 BOOKING_FORBIDDEN"),
        "fail_b": ("invalid package/dates", "400 BOOKING_VALIDATION_FAILED"),
        "collaborators": [
            ("participant", "SM", "BookingStateMachine"),
            ("participant", "Pkg", "TourPackageService"),
        ],
        "notify": True,
    },
    "Claim Booking": {
        "http": "POST /api/v1/bookings/{id}/claim",
        "svc_call": "claim(id, salesActor)",
        "success": "BookingResponse CLAIMED",
        "fail_a": ("already claimed", "409 BOOKING_ALREADY_CLAIMED"),
        "fail_b": ("wrong status for claim", "409 BOOKING_INVALID_STATE"),
        "collaborators": [
            ("participant", "SM", "BookingStateMachine"),
            ("participant", "Lock", "OptimisticLockHelper"),
        ],
        "notify": True,
    },
    "Decline Booking": {
        "http": "POST /api/v1/bookings/{id}/decline",
        "svc_call": "decline(id, request, actor)",
        "success": "BookingResponse DECLINED",
        "fail_a": ("not claimable by actor", "403 BOOKING_FORBIDDEN"),
        "fail_b": ("invalid decline state", "409 BOOKING_INVALID_STATE"),
        "collaborators": [("participant", "SM", "BookingStateMachine")],
        "notify": True,
    },
    "Cancel Booking": {
        "http": "POST /api/v1/bookings/{id}/cancel",
        "svc_call": "cancel(id, request, actor)",
        "success": "BookingResponse CANCELLED",
        "fail_a": ("cancel not allowed in status", "409 BOOKING_INVALID_STATE"),
        "fail_b": ("contract already FINALIZED", "409 BOOKING_CANCEL_BLOCKED"),
        "collaborators": [("participant", "SM", "BookingStateMachine")],
        "notify": True,
    },
    "Create Booking Version Proposal": {
        "http": "POST /api/v1/bookings/{id}/versions",
        "svc_call": "createProposal(bookingId, request, actor)",
        "success": "BookingVersionResponse PROPOSED",
        "fail_a": ("booking not negotiable", "409 BOOKING_VERSION_INVALID_STATE"),
        "fail_b": ("price/date validation fail", "400 VERSION_VALIDATION_FAILED"),
        "collaborators": [
            ("participant", "SM", "BookingStateMachine"),
            ("participant", "Ver", "BookingVersionService"),
        ],
        "notify": True,
    },
    "Accept Booking Version": {
        "http": "POST /api/v1/bookings/{id}/versions/{vid}/accept",
        "svc_call": "accept(versionId, actor)",
        "success": "version ACCEPTED + booking updated",
        "fail_a": ("not school actor", "403 BOOKING_FORBIDDEN"),
        "fail_b": ("version not PROPOSED", "409 BOOKING_VERSION_INVALID_STATE"),
        "collaborators": [
            ("participant", "SM", "BookingStateMachine"),
            ("participant", "Ver", "BookingVersionService"),
        ],
        "notify": True,
    },
    "Reject Booking Version": {
        "http": "POST /api/v1/bookings/{id}/versions/{vid}/reject",
        "svc_call": "reject(versionId, request, actor)",
        "success": "version REJECTED",
        "fail_a": ("version not PROPOSED", "409 BOOKING_VERSION_INVALID_STATE"),
        "fail_b": ("reason required", "400 VALIDATION_ERROR"),
        "collaborators": [("participant", "Ver", "BookingVersionService")],
        "notify": True,
    },
    "Create Contract": {
        "http": "POST /api/v1/contracts",
        "svc_call": "create(request, actor)",
        "success": "ContractResponse DRAFT",
        "fail_a": ("booking not accepted", "409 CONTRACT_PRECONDITION_FAILED"),
        "fail_b": ("contract already exists", "409 CONTRACT_EXISTS"),
        "collaborators": [
            ("participant", "Bkg", "BookingService"),
            ("participant", "SM", "ContractStateMachine"),
        ],
    },
    "Upload Signed Contract": {
        "http": "POST /api/v1/contracts/{id}/upload-signed",
        "svc_call": "uploadSigned(id, file, actor)",
        "success": "signed file metadata + S3 key",
        "fail_a": ("invalid file type/size", "400 CONTRACT_FILE_INVALID"),
        "fail_b": ("contract wrong state", "409 CONTRACT_INVALID_STATE"),
        "collaborators": [
            ("participant", "S3", "ContractStorageService"),
            ("participant", "SM", "ContractStateMachine"),
        ],
    },
    "Extract Contract Amounts": {
        "http": "POST /api/v1/contracts/{id}/extract-amounts",
        "svc_call": "extractAmounts(id, actor)",
        "success": "OCR amounts filled",
        "fail_a": ("no signed file", "409 CONTRACT_NO_SIGNED_FILE"),
        "fail_b": ("OCR failure", "422 OCR_FAILED"),
        "collaborators": [
            ("participant", "S3", "ContractStorageService"),
            ("participant", "OCR", "VietOCRClient"),
        ],
    },
    "Finalize Contract": {
        "http": "POST /api/v1/contracts/{id}/finalize",
        "svc_call": "finalize(id, actor)",
        "success": "Contract FINALIZED + op plan seed",
        "fail_a": ("amounts incomplete", "409 CONTRACT_NOT_READY"),
        "fail_b": ("review still pending", "409 CONTRACT_REVIEW_PENDING"),
        "collaborators": [
            ("participant", "SM", "ContractStateMachine"),
            ("participant", "Op", "OperationPlanService"),
        ],
        "notify": True,
    },
    "Import Roster Spreadsheet": {
        "http": "POST /api/v1/rosters/{planId}/import",
        "svc_call": "importSpreadsheet(planId, file, actor)",
        "success": "imported student rows + report",
        "fail_a": ("schema validation errors", "400 ROSTER_IMPORT_INVALID"),
        "fail_b": ("roster locked", "409 ROSTER_LOCKED"),
        "collaborators": [
            ("participant", "Xlsx", "RosterSpreadsheetParser"),
            ("participant", "Val", "RosterRowValidator"),
        ],
    },
    "Add Roster Student": {
        "http": "POST /api/v1/rosters/{planId}/students",
        "svc_call": "addStudent(planId, request, actor)",
        "success": "RosterStudentResponse",
        "fail_a": ("roster locked", "409 ROSTER_LOCKED"),
        "fail_b": ("duplicate student code", "409 STUDENT_DUPLICATE"),
        "collaborators": [("participant", "Val", "RosterStudentValidator")],
    },
    "Update Roster Student Medical Info": {
        "http": "PATCH /api/v1/rosters/students/{id}/medical",
        "svc_call": "updateMedical(id, request, actor)",
        "success": "updated medical fields",
        "fail_a": ("student not found", "404 STUDENT_NOT_FOUND"),
        "fail_b": ("roster locked / plan READY+", "409 ROSTER_LOCKED"),
        "collaborators": [("participant", "Audit", "AuditLogService")],
    },
    "Manage Accompanying Staff": {
        "http": "POST /api/v1/rosters/{planId}/accompanying",
        "svc_call": "upsertAccompanying(planId, request, actor)",
        "success": "AccompanyingStaffResponse",
        "fail_a": ("roster locked", "409 ROSTER_LOCKED"),
        "fail_b": ("phone invalid", "400 VALIDATION_ERROR"),
        "collaborators": [("participant", "Val", "AccompanyingStaffValidator")],
    },
    "Confirm Operation Plan Roster": {
        "http": "POST /api/v1/operation-plans/{id}/confirm-roster",
        "svc_call": "confirmRoster(id, actor)",
        "success": "rosterConfirmed=true",
        "fail_a": ("empty roster or incomplete medical", "409 ROSTER_NOT_CONFIRMABLE"),
        "fail_b": ("school auth / phone attestation failed", "403 ROSTER_CONFIRM_FORBIDDEN"),
        "collaborators": [
            ("participant", "Attest", "PhoneAttestationService"),
            ("participant", "Val", "RosterConfirmValidator"),
        ],
        "notify": True,
    },
    "Dispatch Parent Consent Package": {
        "http": "POST /api/v1/parent-consents/dispatch",
        "svc_call": "dispatch(bookingId, request, actor)",
        "success": "consent invitations created",
        "fail_a": ("roster not confirmed", "409 CONSENT_PRECONDITION_FAILED"),
        "fail_b": ("no parent contacts", "409 CONSENT_NO_CONTACTS"),
        "collaborators": [
            ("participant", "Tok", "ConsentTokenService"),
            ("participant", "SMS", "SmsSender"),
            ("participant", "Mail", "EmailSender"),
        ],
        "notify": True,
    },
    "Submit Public Parent Consent": {
        "http": "POST /api/v1/public/parent-consents/{token}/submit",
        "svc_call": "submit(token, request)",
        "public": True,
        "success": "FACE_ATTENDANCE GRANTED/DENIED",
        "fail_a": ("token expired", "401 CONSENT_TOKEN_INVALID"),
        "fail_b": ("OTP invalid", "400 AUTH_OTP_INVALID"),
        "collaborators": [
            ("participant", "Tok", "ConsentTokenService"),
            ("participant", "Otp", "OtpService"),
            ("participant", "Authz", "AuthorizationRecordService"),
        ],
    },
    "Face Consent Deadline Auto-Decline": {
        "http": "FaceConsentDeadlineJob.run()",
        "svc_call": "autoDeclineExpired()",
        "public": True,
        "special": "scheduler",
        "success": "PENDING -> DENIED count",
        "fail_a": ("no expired rows", "0 declined (no-op)"),
        "fail_b": ("partial persist failure", "500 JOB_PARTIAL_FAILURE"),
        "collaborators": [],
    },
    "Claim Operation Plan": {
        "http": "POST /api/v1/operation-plans/{id}/claim",
        "svc_call": "claim(id, actor)",
        "success": "plan CLAIMED",
        "fail_a": ("already claimed", "409 OPPLAN_ALREADY_CLAIMED"),
        "fail_b": ("wrong status", "409 OPPLAN_INVALID_STATE"),
        "collaborators": [("participant", "SM", "OperationPlanStateMachine")],
        "notify": True,
    },
    "Submit Operation Plan for Review": {
        "http": "POST /api/v1/operation-plans/{id}/submit-review",
        "svc_call": "submitForReview(id, actor)",
        "success": "status IN_REVIEW",
        "fail_a": ("incomplete prep", "409 OPPLAN_NOT_SUBMITTABLE"),
        "fail_b": ("not lead/manager", "403 OPPLAN_FORBIDDEN"),
        "collaborators": [
            ("participant", "SM", "OperationPlanStateMachine"),
            ("participant", "Prep", "OperationPrepTaskService"),
        ],
        "notify": True,
    },
    "Review Operation Plan": {
        "http": "POST /api/v1/operation-plans/{id}/review",
        "svc_call": "review(id, decision, actor)",
        "success": "APPROVED or CHANGES_REQUESTED",
        "fail_a": ("not IN_REVIEW", "409 OPPLAN_INVALID_STATE"),
        "fail_b": ("reviewer unauthorized", "403 OPPLAN_FORBIDDEN"),
        "collaborators": [("participant", "SM", "OperationPlanStateMachine")],
        "notify": True,
    },
    "Lock Operation Plan to READY": {
        "http": "POST /api/v1/operation-plans/{id}/lock",
        "svc_call": "lock(id, actor)",
        "success": "status READY",
        "fail_a": ("ready gates failed", "409 OPPLAN_READY_PRECONDITION_FAILED"),
        "fail_b": ("resource availability failed", "409 OPPLAN_RESOURCES_UNAVAILABLE"),
        "collaborators": [
            ("participant", "Val", "OperationPlanReadyValidator"),
            ("participant", "Res", "ResourceAvailabilityService"),
            ("participant", "SM", "OperationPlanStateMachine"),
            ("participant", "Veh", "OperationVehicleService"),
        ],
        "notify": True,
    },
    "Start Operation Plan": {
        "http": "POST /api/v1/operation-plans/{id}/start",
        "svc_call": "start(id, actor)",
        "success": "status IN_PROGRESS",
        "fail_a": ("plan not READY", "409 OPPLAN_INVALID_STATE"),
        "fail_b": ("start window not open", "409 OPPLAN_START_WINDOW"),
        "collaborators": [("participant", "SM", "OperationPlanStateMachine")],
        "notify": True,
    },
    "Complete Operation Plan": {
        "http": "POST /api/v1/operation-plans/{id}/complete",
        "svc_call": "complete(id, actor)",
        "success": "status COMPLETED",
        "fail_a": ("open incidents", "409 OPPLAN_COMPLETE_BLOCKED"),
        "fail_b": ("attendance incomplete", "409 OPPLAN_ATTENDANCE_OPEN"),
        "collaborators": [
            ("participant", "SM", "OperationPlanStateMachine"),
            ("participant", "Inc", "IncidentService"),
        ],
        "notify": True,
    },
    "Assign Student to Vehicle": {
        "http": "POST /api/v1/operation-plans/{id}/assign-student-vehicle",
        "svc_call": "assignStudentVehicle(...)",
        "success": "roster vehicle assignment saved",
        "fail_a": ("capacity exceeded", "409 VEHICLE_CAPACITY_EXCEEDED"),
        "fail_b": ("plan locked READY+", "409 VEHICLE_ASSIGN_FAILED"),
        "collaborators": [
            ("participant", "Cap", "VehicleCapacityService"),
            ("participant", "Veh", "OperationVehicleService"),
        ],
    },
    "Assign Tour Guide to Vehicle": {
        "http": "POST /api/v1/operation-vehicles/{id}/assign-guide",
        "svc_call": "assignGuide(vehicleId, guideId)",
        "success": "guide placed on vehicle",
        "fail_a": ("guide already assigned elsewhere", "409 GUIDE_CONFLICT"),
        "fail_b": ("vehicle not on plan", "404 VEHICLE_NOT_FOUND"),
        "collaborators": [("participant", "Board", "GuideAssignmentBoardService")],
    },
    "Upload Operation Plan Insurance": {
        "http": "POST /api/v1/operation-plans/{id}/insurance",
        "svc_call": "uploadInsurance(id, file, actor)",
        "success": "insurance document linked",
        "fail_a": ("invalid file", "400 VALIDATION_ERROR"),
        "fail_b": ("plan not editable", "409 OPPLAN_INVALID_STATE"),
        "collaborators": [("participant", "S3", "OperationPlanDocumentStorageService")],
    },
    "Manage Operation Prep Tasks": {
        "http": "PUT /api/v1/operation-plans/{id}/prep-tasks",
        "svc_call": "updatePrepTasks(id, tasks, actor)",
        "success": "prep checklist updated",
        "fail_a": ("unknown task code", "400 VALIDATION_ERROR"),
        "fail_b": ("plan not editable", "409 OPPLAN_INVALID_STATE"),
        "collaborators": [("participant", "Prep", "OperationPrepTaskService")],
    },
    "Dispatch Parent Invitations": {
        "http": "POST /api/v1/parent-invitations/dispatch",
        "svc_call": "dispatch(planId, actor)",
        "success": "invitations sent",
        "fail_a": ("missing parent contacts", "409 INVITE_PRECONDITION_FAILED"),
        "fail_b": ("roster not confirmed", "409 INVITE_ROSTER_NOT_CONFIRMED"),
        "collaborators": [
            ("participant", "Tok", "InvitationTokenService"),
            ("participant", "SMS", "SmsSender"),
            ("participant", "Mail", "EmailSender"),
        ],
        "notify": True,
    },
    "Accept Parent Invitation": {
        "http": "POST /api/v1/public/parent-invitations/{token}/accept",
        "svc_call": "accept(token, request)",
        "public": True,
        "success": "parent account linked",
        "fail_a": ("token expired", "401 INVITE_TOKEN_INVALID"),
        "fail_b": ("account create conflict", "409 ACCOUNT_EXISTS"),
        "collaborators": [
            ("participant", "Tok", "InvitationTokenService"),
            ("participant", "Auth", "AuthService"),
        ],
    },
    "Link Parent to Child": {
        "http": "POST /api/v1/parent-child-links",
        "svc_call": "link(request, actor)",
        "success": "ParentChildLink created",
        "fail_a": ("duplicate link", "409 LINK_EXISTS"),
        "fail_b": ("verification required", "422 LINK_VERIFY_REQUIRED"),
        "collaborators": [("participant", "Ver", "ParentChildVerificationService")],
        "notify": True,
    },
    "Verify Parent Trip Link": {
        "http": "POST /api/v1/parent-trip-links/verify",
        "svc_call": "verify(request, actor)",
        "success": "trip link VERIFIED",
        "fail_a": ("code mismatch", "400 VERIFY_FAILED"),
        "fail_b": ("link expired", "401 TRIP_LINK_EXPIRED"),
        "collaborators": [("participant", "Tok", "TripLinkTokenService")],
    },
    "Dispatch Accompanying Field Invitations": {
        "http": "POST /api/v1/field-invitations/accompanying/dispatch",
        "svc_call": "dispatchAccompanying(planId, actor)",
        "success": "field invites sent",
        "fail_a": ("staff list empty", "409 INVITE_PRECONDITION_FAILED"),
        "fail_b": ("plan not claimable stage", "409 OPPLAN_INVALID_STATE"),
        "collaborators": [
            ("participant", "Tok", "InvitationTokenService"),
            ("participant", "SMS", "SmsSender"),
        ],
        "notify": True,
    },
    "Start Attendance Session": {
        "http": "POST /api/v1/attendance-sessions",
        "svc_call": "start(request, actor)",
        "success": "AttendanceSession OPEN",
        "fail_a": ("plan not IN_PROGRESS", "409 ATTENDANCE_SESSION_INVALID"),
        "fail_b": ("duplicate open session", "409 ATTENDANCE_SESSION_OPEN"),
        "collaborators": [("participant", "Op", "OperationPlanService")],
    },
    "Capture Face Attendance": {
        "http": "POST /api/v1/attendance-sessions/{id}/capture-face",
        "svc_call": "captureFace(sessionId, request, actor)",
        "success": "match + PRESENT mark",
        "fail_a": ("FACE consent not GRANTED", "403 CONSENT_DENIED"),
        "fail_b": ("low score / no match", "422 FACE_NO_MATCH"),
        "collaborators": [
            ("participant", "Gate", "ConsentGateService"),
            ("participant", "Face", "InsightFaceClient"),
        ],
    },
    "Override Attendance Record": {
        "http": "POST /api/v1/attendance-sessions/{id}/override",
        "svc_call": "override(sessionId, request, actor)",
        "success": "manual status + audit",
        "fail_a": ("session closed", "409 ATTENDANCE_SESSION_CLOSED"),
        "fail_b": ("unauthorized role", "403 ATTENDANCE_OVERRIDE_FORBIDDEN"),
        "collaborators": [("participant", "Audit", "AuditLogService")],
    },
    "Close Attendance Session": {
        "http": "POST /api/v1/attendance-sessions/{id}/close",
        "svc_call": "close(sessionId, actor)",
        "success": "session CLOSED",
        "fail_a": ("already closed", "409 ATTENDANCE_SESSION_CLOSED"),
        "fail_b": ("unmarked critical students", "409 ATTENDANCE_INCOMPLETE"),
        "collaborators": [("participant", "Sum", "AttendanceSummaryService")],
        "notify": True,
    },
    "Confirm Vehicle Inspection": {
        "http": "POST /api/v1/vehicle-inspections/{id}/confirm",
        "svc_call": "confirm(inspectionId, actor)",
        "success": "inspection CONFIRMED",
        "fail_a": ("checklist incomplete", "409 INSPECTION_INCOMPLETE"),
        "fail_b": ("not assigned driver/guide", "403 INSPECTION_FORBIDDEN"),
        "collaborators": [("participant", "Chk", "InspectionChecklistService")],
    },
    "Enroll Student Face Vectors": {
        "http": "POST /api/v1/face-vectors/enroll",
        "svc_call": "enroll(request, actor)",
        "success": "vectors stored",
        "fail_a": ("ConsentGate FACE not GRANTED", "403 CONSENT_DENIED"),
        "fail_b": ("embedding quality too low", "422 FACE_QUALITY_LOW"),
        "collaborators": [
            ("participant", "Gate", "ConsentGateService"),
            ("participant", "Face", "InsightFaceClient"),
            ("participant", "S3", "MediaStorageService"),
        ],
    },
    "Assign Tracking Device to Operation": {
        "http": "POST /api/v1/tracking/operations/{planId}/devices",
        "svc_call": "assignDevice(planId, request, actor)",
        "success": "device reserved/assigned",
        "fail_a": ("device not AVAILABLE", "409 DEVICE_NOT_AVAILABLE"),
        "fail_b": ("plan not editable", "409 OPPLAN_INVALID_STATE"),
        "collaborators": [
            ("participant", "Reg", "DeviceRegistryService"),
            ("participant", "Asg", "TrackerAssignmentService"),
        ],
    },
    "Ingest Telemetry": {
        "http": "POST /api/v1/telemetry/ingest  OR  MQTT telemetry topic",
        "svc_call": "ingest(payload)",
        "public": True,
        "success": "TelemetryEvent persisted",
        "fail_a": ("credential unknown", "401 TELEMETRY_DEVICE_UNKNOWN"),
        "fail_b": ("HMAC v2 invalid", "401 TELEMETRY_HMAC_INVALID"),
        "collaborators": [
            ("participant", "Reg", "DeviceRegistryService"),
            ("participant", "RT", "TrackingRealtimePublisher"),
        ],
        "ui_override": "Mosquitto",
    },
    "Stream Realtime Tracking": {
        "http": "GET /api/v1/tracking/stream?ticket=",
        "svc_call": "openSseStream(ticket)",
        "success": "SSE position events",
        "fail_a": ("ticket expired", "401 TRACKING_TICKET_INVALID"),
        "fail_b": ("unauthorized for plan", "403 TRACKING_FORBIDDEN"),
        "collaborators": [
            ("participant", "Tkt", "TrackingRealtimeTicketService"),
            ("participant", "Snap", "TrackingSnapshotService"),
        ],
    },
    "Record Vehicle Departure Journey": {
        "http": "POST /api/v1/vehicle-journeys/{id}/depart",
        "svc_call": "recordDeparture(id, actor)",
        "success": "journey DEPARTED",
        "fail_a": ("inspection not confirmed", "409 JOURNEY_PRECONDITION_FAILED"),
        "fail_b": ("already departed", "409 JOURNEY_INVALID_STATE"),
        "collaborators": [
            ("participant", "Insp", "VehicleInspectionService"),
            ("participant", "SM", "JourneyStateMachine"),
        ],
        "notify": True,
    },
    "Record Vehicle Arrival Journey": {
        "http": "POST /api/v1/vehicle-journeys/{id}/arrive",
        "svc_call": "recordArrival(id, actor)",
        "success": "journey ARRIVED",
        "fail_a": ("not departed", "409 JOURNEY_INVALID_STATE"),
        "fail_b": ("geofence mismatch (soft)", "422 JOURNEY_GEOFENCE_WARN"),
        "collaborators": [
            ("participant", "SM", "JourneyStateMachine"),
            ("participant", "Geo", "GeofenceService"),
        ],
        "notify": True,
    },
    "Replace Tracker by QR Scan": {
        "http": "POST /api/v1/tracking/replace-by-qr",
        "svc_call": "replaceByQr(request, actor)",
        "success": "old device released, new assigned",
        "fail_a": ("QR unknown", "404 DEVICE_QR_UNKNOWN"),
        "fail_b": ("new device busy", "409 DEVICE_REPLACE_FAILED"),
        "collaborators": [
            ("participant", "Reg", "DeviceRegistryService"),
            ("participant", "Asg", "TrackerAssignmentService"),
        ],
    },
    "Upload Tour Media": {
        "http": "POST /api/v1/tour-media",
        "svc_call": "upload(request, file, actor)",
        "success": "media PENDING_MODERATION",
        "fail_a": ("file too large / wrong type", "400 VALIDATION_ERROR"),
        "fail_b": ("plan not IN_PROGRESS", "409 MEDIA_PRECONDITION_FAILED"),
        "collaborators": [("participant", "S3", "MediaStorageService")],
    },
    "Moderate Tour Media": {
        "http": "POST /api/v1/tour-media/{id}/moderate",
        "svc_call": "moderate(id, decision, actor)",
        "success": "APPROVED or REJECTED",
        "fail_a": ("already moderated", "409 MEDIA_INVALID_STATE"),
        "fail_b": ("moderator unauthorized", "403 MEDIA_FORBIDDEN"),
        "collaborators": [("participant", "Audit", "AuditLogService")],
        "notify": True,
    },
    "Start Livestream": {
        "http": "POST /api/v1/livestreams",
        "svc_call": "start(request, actor)",
        "success": "LiveKit room + publisher token",
        "fail_a": ("plan not IN_PROGRESS", "409 LIVESTREAM_PRECONDITION_FAILED"),
        "fail_b": ("active stream already exists", "409 LIVESTREAM_ALREADY_ACTIVE"),
        "collaborators": [("participant", "LK", "LiveKitClient")],
        "notify": True,
    },
    "Watch Livestream": {
        "http": "POST /api/v1/livestreams/{id}/viewer-token",
        "svc_call": "issueViewerToken(id, actor)",
        "success": "viewer JWT",
        "fail_a": ("stream not live", "404 LIVESTREAM_NOT_FOUND"),
        "fail_b": ("unauthorized parent", "403 LIVESTREAM_FORBIDDEN"),
        "collaborators": [
            ("participant", "LK", "LiveKitClient"),
            ("participant", "Link", "ParentTripLinkService"),
        ],
    },
    "Stop Livestream": {
        "http": "POST /api/v1/livestreams/{id}/stop",
        "svc_call": "stop(id, actor)",
        "success": "room closed",
        "fail_a": ("stream already stopped", "409 LIVESTREAM_NOT_ACTIVE"),
        "fail_b": ("not stream owner", "403 LIVESTREAM_FORBIDDEN"),
        "collaborators": [("participant", "LK", "LiveKitClient")],
        "notify": True,
    },
    "Report Incident": {
        "http": "POST /api/v1/incidents",
        "svc_call": "report(request, actor)",
        "success": "IncidentReport OPEN",
        "fail_a": ("validation fail", "400 VALIDATION_ERROR"),
        "fail_b": ("plan not active", "409 INCIDENT_PRECONDITION_FAILED"),
        "collaborators": [("participant", "SM", "IncidentStateMachine")],
        "notify": True,
    },
    "Report Missing Student": {
        "http": "POST /api/v1/incidents/missing-student",
        "svc_call": "reportMissing(request, actor)",
        "success": "MISSING_STUDENT incident OPEN",
        "fail_a": ("student not on roster", "404 STUDENT_NOT_ON_ROSTER"),
        "fail_b": ("duplicate open missing case", "409 INCIDENT_DUPLICATE"),
        "collaborators": [
            ("participant", "SM", "IncidentStateMachine"),
            ("participant", "Att", "AttendanceSessionService"),
        ],
        "notify": True,
    },
    "Escalate Resolve Incident": {
        "http": "POST /api/v1/incidents/{id}/escalate-or-resolve",
        "svc_call": "escalateOrResolve(id, request, actor)",
        "success": "ESCALATED or RESOLVED",
        "fail_a": ("incident already closed", "409 INCIDENT_INVALID_STATE"),
        "fail_b": ("unauthorized", "403 INCIDENT_FORBIDDEN"),
        "collaborators": [
            ("participant", "SM", "IncidentStateMachine"),
            ("participant", "Audit", "AuditLogService"),
        ],
        "notify": True,
    },
    "List Notifications": {
        "http": "GET /api/v1/notifications",
        "svc_call": "listForUser(actor, page)",
        "success": "paged NotificationResponse",
        "fail_a": ("unauthorized", "401 UNAUTHORIZED"),
        "fail_b": ("invalid page params", "400 VALIDATION_ERROR"),
        "collaborators": [("participant", "Pref", "NotificationPreferenceService")],
        "notify": True,
    },
    "Mark Notification Read": {
        "http": "POST /api/v1/notifications/{id}/read",
        "svc_call": "markRead(id, actor)",
        "success": "readAt set",
        "fail_a": ("notification not owned", "404 NOTIFICATION_NOT_FOUND"),
        "fail_b": ("already read (idempotent)", "200 already read"),
        "collaborators": [],
        "notify": True,
    },
    "Publish Blog Post": {
        "http": "POST /api/v1/blog-posts/{id}/publish",
        "svc_call": "publish(id, actor)",
        "success": "status PUBLISHED",
        "fail_a": ("missing content", "400 BLOG_CONTENT_REQUIRED"),
        "fail_b": ("unauthorized editor", "403 BLOG_FORBIDDEN"),
        "collaborators": [
            ("participant", "SM", "BlogPostStateMachine"),
            ("participant", "Slug", "SlugService"),
        ],
        "notify": True,
    },
    "Tour Closing Complete": {
        "http": "POST /api/v1/tour-closing/{planId}/complete",
        "svc_call": "completeTour(planId, actor)",
        "success": "checklist complete + plan closed",
        "fail_a": ("closing gates fail", "409 TOUR_CLOSING_NOT_READY"),
        "fail_b": ("open incidents remain", "409 TOUR_CLOSING_INCIDENTS_OPEN"),
        "collaborators": [
            ("participant", "Chk", "TourClosingChecklistService"),
            ("participant", "SM", "OperationPlanStateMachine"),
        ],
        "notify": True,
    },
}

ALL_TITLES: list[str] = list(FEATURE_META.keys())


# ---------------------------------------------------------------------------
# Rich CRUD / generic protected+public flow template
# ---------------------------------------------------------------------------


def rich_crud_flow(feat: dict, meta: dict | None = None) -> str:
    """Produce a deep sequence (8–12 lifelines, 20+ messages, nested alt/opt)."""
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    meta = meta or FEATURE_META.get(title, {})
    if meta.get("ui_override"):
        ui = meta["ui_override"]
    http = meta.get("http", feat.get("req", title))
    svc_call = meta.get("svc_call", feat.get("svc_call", "execute"))
    success = meta.get("success", "domain result")
    fail_a_cond, fail_a_code = meta.get("fail_a", ("precondition failed", "409 CONFLICT"))
    fail_b_cond, fail_b_code = meta.get("fail_b", ("validation failed", "400 VALIDATION_ERROR"))
    public = bool(meta.get("public"))
    notify = bool(meta.get("notify"))
    collabs = list(meta.get("collaborators") or [])
    domain_hint = meta.get("domain_action", "apply domain rules")
    load_hint = meta.get("load", f"find / load aggregate for {title}")
    save_hint = meta.get("save", "save(entity)")
    event_hint = meta.get("event", f"{title.replace(' ', '')}Event")

    extras = collabs[:]
    participants = base_participants(
        actor,
        ui,
        ctrl,
        svc,
        repo,
        extras=extras,
        include_auth=not public,
        include_events=True,
        include_notify=notify,
        include_db=True,
    )

    # Alias list of collaborator short names for body messages
    col_aliases = [c[1] for c in collabs]

    body: list[str] = [
        f"Actor -> UI: {feat.get('req', title)}",
        "activate UI",
        f"UI -> Ctrl: {http}",
        "activate Ctrl",
    ]

    if not public:
        body += [
            "Ctrl -> Sec: authenticate + authorize",
            "activate Sec",
            "alt JWT valid and role permitted",
            "  Sec --> Ctrl: Authentication principal",
            "  deactivate Sec",
        ]
    else:
        body += [
            "note right of Ctrl: public endpoint — skip bearer auth",
        ]

    body += [
        "Ctrl -> Ctrl: validate request DTO (@Valid)",
        f"Ctrl -> Svc: {svc_call}",
        "activate Svc",
        f"Svc -> Repo: {load_hint}",
        "activate Repo",
        "Repo -> DB: SELECT ...",
        "DB --> Repo: rowset",
        "Repo --> Svc: entity / Optional",
        "deactivate Repo",
    ]

    # Nested validation with collaborators
    if col_aliases:
        first = col_aliases[0]
        body += [
            f"Svc -> {first}: check preconditions / collaborate",
            f"activate {first}",
            f"{first} --> Svc: precondition result",
            f"deactivate {first}",
        ]
        for alias in col_aliases[1:3]:
            body += [
                f"Svc -> {alias}: support step",
                f"activate {alias}",
                f"{alias} --> Svc: OK / data",
                f"deactivate {alias}",
            ]

    body += [
        "alt preconditions satisfied",
        f"  Svc -> Svc: {domain_hint}",
        f"  Svc -> Repo: {save_hint}",
        "  activate Repo",
        "  Repo -> DB: INSERT/UPDATE ...",
        "  DB --> Repo: ok",
        "  Repo --> Svc: persisted entity",
        "  deactivate Repo",
        "  opt side effects",
        f"    Svc -> Events: publish({event_hint})",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
    ]
    if notify:
        body += [
            "    Svc -> Notify: enqueue user/ops notification",
            "    activate Notify",
            "    Notify --> Svc: queued",
            "    deactivate Notify",
        ]
    body += [
        "  end",
        "  Svc -> Svc: map entity -> response DTO",
        f"  Svc --> Ctrl: {success}",
        "  Ctrl --> UI: 200 ApiResponse",
        f"else {fail_a_cond}",
        f"  Svc --> Ctrl: {fail_a_code}",
        "  Ctrl --> UI: error status + ProblemDetail",
        f"else {fail_b_cond}",
        f"  Svc --> Ctrl: {fail_b_code}",
        "  Ctrl --> UI: error status + ProblemDetail",
        "end",
    ]

    if not public:
        # close the auth alt that wrapped the happy path start — we opened auth alt earlier
        # Restructure: auth failure as outer else. Simpler: add auth failure before deactivate.
        # Actually the auth alt opened but never closed with else. Fix by closing properly.
        pass

    body += [
        "deactivate Svc",
        "deactivate Ctrl",
        "UI --> Actor: render success / error toast",
        "deactivate UI",
    ]

    # Fix auth wrapping: rebuild with proper nested structure when protected
    if not public:
        body = _protected_body(
            feat,
            title,
            http,
            svc_call,
            success,
            fail_a_cond,
            fail_a_code,
            fail_b_cond,
            fail_b_code,
            load_hint,
            save_hint,
            domain_hint,
            event_hint,
            col_aliases,
            notify,
        )

    return seq_explicit(f"{title} Sequence Diagram", participants, body)


def _protected_body(
    feat: dict,
    title: str,
    http: str,
    svc_call: str,
    success: str,
    fail_a_cond: str,
    fail_a_code: str,
    fail_b_cond: str,
    fail_b_code: str,
    load_hint: str,
    save_hint: str,
    domain_hint: str,
    event_hint: str,
    col_aliases: list[str],
    notify: bool,
) -> list[str]:
    body = [
        f"Actor -> UI: {feat.get('req', title)}",
        "activate UI",
        f"UI -> Ctrl: {http}",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate + authorize",
        "activate Sec",
        "alt JWT valid and role permitted",
        "  Sec --> Ctrl: Authentication principal",
        "  deactivate Sec",
        "  Ctrl -> Ctrl: validate request DTO (@Valid)",
        f"  Ctrl -> Svc: {svc_call}",
        "  activate Svc",
        f"  Svc -> Repo: {load_hint}",
        "  activate Repo",
        "  Repo -> DB: SELECT ...",
        "  DB --> Repo: rowset",
        "  Repo --> Svc: entity / Optional",
        "  deactivate Repo",
    ]
    if col_aliases:
        first = col_aliases[0]
        body += [
            f"  Svc -> {first}: check preconditions / collaborate",
            f"  activate {first}",
            f"  {first} --> Svc: precondition result",
            f"  deactivate {first}",
        ]
        for alias in col_aliases[1:3]:
            body += [
                f"  Svc -> {alias}: support step",
                f"  activate {alias}",
                f"  {alias} --> Svc: OK / data",
                f"  deactivate {alias}",
            ]
    body += [
        "  alt preconditions satisfied",
        f"    Svc -> Svc: {domain_hint}",
        f"    Svc -> Repo: {save_hint}",
        "    activate Repo",
        "    Repo -> DB: INSERT/UPDATE ...",
        "    DB --> Repo: ok",
        "    Repo --> Svc: persisted entity",
        "    deactivate Repo",
        "    opt side effects",
        f"      Svc -> Events: publish({event_hint})",
        "      activate Events",
        "      Events --> Svc: published",
        "      deactivate Events",
    ]
    if notify:
        body += [
            "      Svc -> Notify: enqueue notification",
            "      activate Notify",
            "      Notify --> Svc: queued",
            "      deactivate Notify",
        ]
    body += [
        "    end",
        "    Svc -> Svc: map entity -> response DTO",
        f"    Svc --> Ctrl: {success}",
        "    Ctrl --> UI: 200 ApiResponse",
        f"  else {fail_a_cond}",
        f"    Svc --> Ctrl: {fail_a_code}",
        "    Ctrl --> UI: error status + ProblemDetail",
        f"  else {fail_b_cond}",
        f"    Svc --> Ctrl: {fail_b_code}",
        "    Ctrl --> UI: error status + ProblemDetail",
        "  end",
        "  deactivate Svc",
        "else authentication/authorization failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: render success / error toast",
        "deactivate UI",
    ]
    return body


def fallback_rich_seq(feat: dict) -> str:
    """Never fall back to the old 5-box simple pattern."""
    title = feat.get("title", "Unknown")
    meta = FEATURE_META.get(title, {
        "http": feat.get("req", "HTTP request"),
        "svc_call": feat.get("svc_call", "execute"),
        "success": "domain result",
        "fail_a": ("business rule failed", "409 CONFLICT"),
        "fail_b": ("validation failed", "400 VALIDATION_ERROR"),
        "collaborators": [("participant", "Val", "DomainValidator")],
        "notify": True,
    })
    return rich_crud_flow(feat, meta)


# ---------------------------------------------------------------------------
# Explicit high-quality builders
# ---------------------------------------------------------------------------


def seq_login(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor,
        ui,
        ctrl,
        svc,
        repo,
        extras=[
            ("participant", "RL", "RateLimitService"),
            ("participant", "Enc", "PasswordEncoder"),
            ("participant", "Jwt", "JwtTokenProvider"),
            ("participant", "RT", "RefreshTokenService"),
        ],
        include_auth=False,
        include_events=True,
        include_notify=False,
    )
    body = [
        "Actor -> UI: submit username/email + password",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/auth/login",
        "activate Ctrl",
        "Ctrl -> Ctrl: validate LoginRequest (@Valid)",
        "Ctrl -> Svc: login(loginRequest)",
        "activate Svc",
        "Svc -> RL: check(loginIdentifier, clientIp)",
        "activate RL",
        "alt under rate limit",
        "  RL --> Svc: OK",
        "  deactivate RL",
        "  Svc -> Repo: findByLoginIdentifier(identifier)",
        "  activate Repo",
        "  Repo -> DB: SELECT account WHERE email/username",
        "  DB --> Repo: Account?",
        "  Repo --> Svc: Optional<Account>",
        "  deactivate Repo",
        "  alt account present",
        "    Svc -> Enc: matches(rawPassword, passwordHash)",
        "    activate Enc",
        "    Enc --> Svc: boolean",
        "    deactivate Enc",
        "    alt password matches AND status == ACTIVE AND NOT mustChangePassword",
        "      Svc -> Jwt: generateAccessToken(account)",
        "      activate Jwt",
        "      Jwt --> Svc: accessJwt",
        "      deactivate Jwt",
        "      Svc -> RT: create(accountId, deviceMeta)",
        "      activate RT",
        "      RT -> DB: INSERT refresh_token",
        "      DB --> RT: ok",
        "      RT --> Svc: refreshToken + jti",
        "      deactivate RT",
        "      Svc -> Events: publish(UserLoggedInEvent)",
        "      activate Events",
        "      Events --> Svc: published",
        "      deactivate Events",
        "      Svc --> Ctrl: AuthTokensResponse",
        "      Ctrl --> UI: 200 + Set-Cookie refresh",
        "    else mustChangePassword (invitation not activated)",
        "      Svc --> Ctrl: 403 AUTH_MUST_ACTIVATE_INVITATION",
        "      Ctrl --> UI: 403 ProblemDetail",
        "    else bad password OR status != ACTIVE",
        "      Svc -> RL: recordFailure(identifier)",
        "      Svc --> Ctrl: 401 AUTH_INVALID_CREDENTIALS",
        "      Ctrl --> UI: 401",
        "    end",
        "  else account missing",
        "    Svc -> RL: recordFailure(identifier)",
        "    Svc --> Ctrl: 401 AUTH_INVALID_CREDENTIALS",
        "    Ctrl --> UI: 401",
        "  end",
        "else rate limited",
        "  RL --> Svc: 429 AUTH_RATE_LIMITED",
        "  deactivate RL",
        "  Svc --> Ctrl: 429 AUTH_RATE_LIMITED",
        "  Ctrl --> UI: 429",
        "end",
        "deactivate Svc",
        "deactivate Ctrl",
        "UI --> Actor: redirect home / show error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_register(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "Otp", "OtpService"),
            ("participant", "Enc", "PasswordEncoder"),
            ("participant", "Roles", "RoleAssignmentService"),
        ],
        include_auth=False, include_events=True, include_notify=True,
    )
    body = [
        "Actor -> UI: submit registration + OTP",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/auth/register",
        "activate Ctrl",
        "Ctrl -> Ctrl: validate RegisterRequest",
        "Ctrl -> Svc: register(registerRequest)",
        "activate Svc",
        "Svc -> Otp: verify(phoneOrEmail, otpCode)",
        "activate Otp",
        "alt OTP valid",
        "  Otp --> Svc: OK",
        "  deactivate Otp",
        "  Svc -> Repo: existsByEmail / existsByUsername",
        "  activate Repo",
        "  Repo -> DB: SELECT EXISTS ...",
        "  DB --> Repo: false/true",
        "  Repo --> Svc: uniqueness flags",
        "  deactivate Repo",
        "  alt identifiers free",
        "    Svc -> Enc: encode(rawPassword)",
        "    activate Enc",
        "    Enc --> Svc: passwordHash",
        "    deactivate Enc",
        "    Svc -> Repo: save(new Account ACTIVE)",
        "    activate Repo",
        "    Repo -> DB: INSERT account",
        "    DB --> Repo: id",
        "    Repo --> Svc: Account",
        "    deactivate Repo",
        "    Svc -> Roles: assignDefaultParentRole(accountId)",
        "    activate Roles",
        "    Roles --> Svc: role linked",
        "    deactivate Roles",
        "    Svc -> Events: publish(AccountRegisteredEvent)",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
        "    opt welcome notification",
        "      Svc -> Notify: sendWelcome(account)",
        "      activate Notify",
        "      Notify --> Svc: queued",
        "      deactivate Notify",
        "    end",
        "    Svc --> Ctrl: AccountResponse",
        "    Ctrl --> UI: 201 ApiResponse",
        "  else email/username taken",
        "    Svc --> Ctrl: 409 AUTH_ACCOUNT_EXISTS",
        "    Ctrl --> UI: 409",
        "  end",
        "else OTP invalid or expired",
        "  Otp --> Svc: AUTH_OTP_INVALID",
        "  deactivate Otp",
        "  Svc --> Ctrl: 400 AUTH_OTP_INVALID",
        "  Ctrl --> UI: 400",
        "end",
        "deactivate Svc",
        "deactivate Ctrl",
        "UI --> Actor: show created account / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_google_login(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "Ggl", "GoogleTokenProvider"),
            ("participant", "Roles", "RoleAssignmentService"),
            ("participant", "Jwt", "JwtTokenProvider"),
            ("participant", "RT", "RefreshTokenService"),
        ],
        include_auth=False, include_events=True, include_notify=False,
    )
    body = [
        "Actor -> UI: Google Sign-In ID token",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/auth/google",
        "activate Ctrl",
        "Ctrl -> Svc: googleLogin(googleLoginRequest)",
        "activate Svc",
        "Svc -> Ggl: verify(idToken)",
        "activate Ggl",
        "alt ID token signature + audience valid",
        "  Ggl --> Svc: GoogleProfile(email, sub, name)",
        "  deactivate Ggl",
        "  Svc -> Repo: findByEmail(email)",
        "  activate Repo",
        "  Repo -> DB: SELECT account",
        "  DB --> Repo: Account?",
        "  Repo --> Svc: Optional<Account>",
        "  deactivate Repo",
        "  alt account exists",
        "    opt status != ACTIVE",
        "      Svc --> Ctrl: 403 AUTH_ACCOUNT_DISABLED",
        "      Ctrl --> UI: 403",
        "    else active",
        "      Svc -> Svc: use existing account",
        "    end",
        "  else new Google user",
        "    Svc -> Repo: save(new Account from GoogleProfile)",
        "    activate Repo",
        "    Repo -> DB: INSERT account",
        "    DB --> Repo: Account",
        "    Repo --> Svc: Account",
        "    deactivate Repo",
        "    Svc -> Roles: assign(PARENT)",
        "    activate Roles",
        "    Roles --> Svc: role linked",
        "    deactivate Roles",
        "  end",
        "  Svc -> Jwt: generateAccessToken(account)",
        "  activate Jwt",
        "  Jwt --> Svc: accessJwt",
        "  deactivate Jwt",
        "  Svc -> RT: create(accountId)",
        "  activate RT",
        "  RT --> Svc: refreshToken",
        "  deactivate RT",
        "  Svc -> Events: publish(UserLoggedInEvent)",
        "  activate Events",
        "  Events --> Svc: published",
        "  deactivate Events",
        "  Svc --> Ctrl: AuthTokensResponse",
        "  Ctrl --> UI: 200 + Set-Cookie",
        "else Google token invalid",
        "  Ggl --> Svc: AUTH_GOOGLE_TOKEN_INVALID",
        "  deactivate Ggl",
        "  Svc --> Ctrl: 401 AUTH_GOOGLE_TOKEN_INVALID",
        "  Ctrl --> UI: 401",
        "end",
        "deactivate Svc",
        "deactivate Ctrl",
        "UI --> Actor: session established / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_refresh(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "RL", "RateLimitService"),
            ("participant", "RT", "RefreshTokenService"),
            ("participant", "Jwt", "JwtTokenProvider"),
            ("participant", "BL", "TokenBlacklistService"),
        ],
        include_auth=False, include_events=True, include_notify=False,
    )
    body = [
        "Actor -> UI: session nearing expiry / silent refresh",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/auth/refresh (cookie)",
        "activate Ctrl",
        "Ctrl -> Svc: refresh(refreshToken)",
        "activate Svc",
        "Svc -> RL: check(refreshIpKey)",
        "activate RL",
        "alt under rate limit",
        "  RL --> Svc: OK",
        "  deactivate RL",
        "  Svc -> RT: rotate(refreshToken)",
        "  activate RT",
        "  RT -> Repo: findByTokenHash",
        "  activate Repo",
        "  Repo -> DB: SELECT refresh_token",
        "  DB --> Repo: row?",
        "  Repo --> RT: RefreshToken?",
        "  deactivate Repo",
        "  alt token valid and not revoked",
        "    RT -> BL: blacklist(oldJti)",
        "    activate BL",
        "    BL --> RT: blacklisted",
        "    deactivate BL",
        "    RT -> Repo: save(newRefresh) + revoke(old)",
        "    activate Repo",
        "    Repo -> DB: UPDATE/INSERT",
        "    DB --> Repo: ok",
        "    Repo --> RT: rotated",
        "    deactivate Repo",
        "    RT --> Svc: newRefreshToken + accountId",
        "    deactivate RT",
        "    Svc -> Jwt: generateAccessToken(accountId)",
        "    activate Jwt",
        "    Jwt --> Svc: accessJwt",
        "    deactivate Jwt",
        "    Svc -> Events: publish(TokenRotatedEvent)",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
        "    Svc --> Ctrl: AuthTokensResponse",
        "    Ctrl --> UI: 200 + rotated Set-Cookie",
        "  else missing / revoked / blacklisted",
        "    RT --> Svc: AUTH_REFRESH_INVALID",
        "    deactivate RT",
        "    Svc --> Ctrl: 401 AUTH_REFRESH_INVALID",
        "    Ctrl --> UI: 401 clear cookie",
        "  end",
        "else rate limited",
        "  RL --> Svc: 429 AUTH_RATE_LIMITED",
        "  deactivate RL",
        "  Svc --> Ctrl: 429",
        "  Ctrl --> UI: 429",
        "end",
        "deactivate Svc",
        "deactivate Ctrl",
        "UI --> Actor: continue session / force re-login",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_logout(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "RT", "RefreshTokenService"),
            ("participant", "BL", "TokenBlacklistService"),
        ],
        include_auth=False, include_events=True, include_notify=False,
    )
    body = [
        "Actor -> UI: click Logout",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/auth/logout",
        "activate Ctrl",
        "Ctrl -> Svc: logout(refreshTokenFromCookie)",
        "activate Svc",
        "alt refresh cookie present",
        "  Svc -> RT: revoke(refreshToken)",
        "  activate RT",
        "  RT -> Repo: findByTokenHash",
        "  activate Repo",
        "  Repo -> DB: SELECT",
        "  DB --> Repo: row?",
        "  Repo --> RT: Optional",
        "  deactivate Repo",
        "  opt token found",
        "    RT -> BL: blacklist(jti)",
        "    activate BL",
        "    BL --> RT: ok",
        "    deactivate BL",
        "    RT -> Repo: markRevoked",
        "    activate Repo",
        "    Repo -> DB: UPDATE revoked_at",
        "    DB --> Repo: ok",
        "    Repo --> RT: revoked",
        "    deactivate Repo",
        "  end",
        "  RT --> Svc: done (idempotent)",
        "  deactivate RT",
        "  Svc -> Events: publish(UserLoggedOutEvent)",
        "  activate Events",
        "  Events --> Svc: published",
        "  deactivate Events",
        "  Svc --> Ctrl: void",
        "  Ctrl --> UI: 200 + clear refresh cookie",
        "else no cookie",
        "  Svc --> Ctrl: void (idempotent)",
        "  Ctrl --> UI: 200 already cleared",
        "end",
        "deactivate Svc",
        "deactivate Ctrl",
        "UI --> Actor: redirect login",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_reset_password(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "Otp", "OtpService"),
            ("participant", "Enc", "PasswordEncoder"),
            ("participant", "RT", "RefreshTokenService"),
        ],
        include_auth=False, include_events=True, include_notify=True,
    )
    body = [
        "Actor -> UI: submit OTP + new password",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/auth/reset-password",
        "activate Ctrl",
        "Ctrl -> Svc: resetPassword(resetPasswordRequest)",
        "activate Svc",
        "Svc -> Otp: verify(email, otpCode, RESET_PASSWORD)",
        "activate Otp",
        "alt OTP valid",
        "  Otp --> Svc: OK",
        "  deactivate Otp",
        "  Svc -> Repo: findByEmail(email)",
        "  activate Repo",
        "  Repo -> DB: SELECT account",
        "  DB --> Repo: Account?",
        "  Repo --> Svc: Optional<Account>",
        "  deactivate Repo",
        "  alt account found",
        "    Svc -> Enc: encode(newPassword)",
        "    activate Enc",
        "    Enc --> Svc: passwordHash",
        "    deactivate Enc",
        "    Svc -> Repo: save(updated password_hash)",
        "    activate Repo",
        "    Repo -> DB: UPDATE account",
        "    DB --> Repo: ok",
        "    Repo --> Svc: Account",
        "    deactivate Repo",
        "    Svc -> RT: revokeAllForAccount(accountId)",
        "    activate RT",
        "    RT --> Svc: sessions cleared",
        "    deactivate RT",
        "    Svc -> Events: publish(PasswordResetEvent)",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
        "    Svc -> Notify: sendPasswordChangedNotice",
        "    activate Notify",
        "    Notify --> Svc: queued",
        "    deactivate Notify",
        "    Svc --> Ctrl: void",
        "    Ctrl --> UI: 200",
        "  else account missing",
        "    Svc --> Ctrl: 404 AUTH_ACCOUNT_NOT_FOUND",
        "    Ctrl --> UI: 404",
        "  end",
        "else OTP invalid",
        "  Otp --> Svc: AUTH_OTP_INVALID",
        "  deactivate Otp",
        "  Svc --> Ctrl: 400 AUTH_OTP_INVALID",
        "  Ctrl --> UI: 400",
        "end",
        "deactivate Svc",
        "deactivate Ctrl",
        "UI --> Actor: success / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_create_booking(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "SM", "BookingStateMachine"),
            ("participant", "Pkg", "TourPackageService"),
            ("participant", "School", "SchoolAuthorizationService"),
        ],
        include_auth=True, include_events=True, include_notify=True,
    )
    body = _protected_body(
        feat, title,
        "POST /api/v1/bookings", "create(request, actor)",
        "BookingResponse DRAFT/SUBMITTED",
        "actor not school rep for school", "403 BOOKING_FORBIDDEN",
        "invalid package/dates", "400 BOOKING_VALIDATION_FAILED",
        "load school + actor membership", "save(Booking)",
        "SM.transition(CREATE/SUBMIT)", "BookingCreatedEvent",
        ["School", "Pkg", "SM"], True,
    )
    # enrich with more explicit SM calls by replacing template for this important flow
    body = [
        "Actor -> UI: create booking form submit",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/bookings",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate + authorize SCHOOL_REP",
        "activate Sec",
        "alt authorized",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        "  Ctrl -> Ctrl: validate CreateBookingRequest",
        "  Ctrl -> Svc: create(request, actor)",
        "  activate Svc",
        "  Svc -> School: assertRepOfSchool(actor, schoolId)",
        "  activate School",
        "  alt school membership OK",
        "    School --> Svc: OK",
        "    deactivate School",
        "    Svc -> Pkg: getActivePackage(packageId)",
        "    activate Pkg",
        "    Pkg --> Svc: TourPackage",
        "    deactivate Pkg",
        "    alt package/dates valid",
        "      Svc -> SM: transition(null, CREATE)",
        "      activate SM",
        "      SM --> Svc: DRAFT/SUBMITTED",
        "      deactivate SM",
        "      Svc -> Repo: save(Booking)",
        "      activate Repo",
        "      Repo -> DB: INSERT booking",
        "      DB --> Repo: id",
        "      Repo --> Svc: Booking",
        "      deactivate Repo",
        "      Svc -> Events: publish(BookingCreatedEvent)",
        "      activate Events",
        "      Events --> Svc: published",
        "      deactivate Events",
        "      Svc -> Notify: notifySalesQueue(booking)",
        "      activate Notify",
        "      Notify --> Svc: queued",
        "      deactivate Notify",
        "      Svc --> Ctrl: BookingResponse",
        "      Ctrl --> UI: 201 ApiResponse",
        "    else invalid package/dates",
        "      Svc --> Ctrl: 400 BOOKING_VALIDATION_FAILED",
        "      Ctrl --> UI: 400",
        "    end",
        "  else not school rep",
        "    School --> Svc: BOOKING_FORBIDDEN",
        "    deactivate School",
        "    Svc --> Ctrl: 403 BOOKING_FORBIDDEN",
        "    Ctrl --> UI: 403",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401/403",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: show booking / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_claim_booking(feat: dict) -> str:
    return _booking_transition_seq(
        feat,
        http="POST /api/v1/bookings/{id}/claim",
        svc_call="claim(id, salesActor)",
        action="CLAIM",
        success="BookingResponse CLAIMED",
        fail_a=("already claimed", "409 BOOKING_ALREADY_CLAIMED"),
        fail_b=("wrong status for claim", "409 BOOKING_INVALID_STATE"),
        notify_msg="notifySchoolRep(claimed)",
    )


def seq_decline_booking(feat: dict) -> str:
    return _booking_transition_seq(
        feat,
        http="POST /api/v1/bookings/{id}/decline",
        svc_call="decline(id, request, actor)",
        action="DECLINE",
        success="BookingResponse DECLINED",
        fail_a=("not claimable by actor", "403 BOOKING_FORBIDDEN"),
        fail_b=("invalid decline state", "409 BOOKING_INVALID_STATE"),
        notify_msg="notifySchoolRep(declined)",
    )


def seq_cancel_booking(feat: dict) -> str:
    return _booking_transition_seq(
        feat,
        http="POST /api/v1/bookings/{id}/cancel",
        svc_call="cancel(id, request, actor)",
        action="CANCEL",
        success="BookingResponse CANCELLED",
        fail_a=("cancel not allowed in status", "409 BOOKING_INVALID_STATE"),
        fail_b=("contract already FINALIZED", "409 BOOKING_CANCEL_BLOCKED"),
        notify_msg="notifyParties(cancelled)",
    )


def _booking_transition_seq(
    feat: dict,
    *,
    http: str,
    svc_call: str,
    action: str,
    success: str,
    fail_a: tuple[str, str],
    fail_b: tuple[str, str],
    notify_msg: str,
) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "SM", "BookingStateMachine"),
            ("participant", "Lock", "OptimisticLockHelper"),
        ],
        include_auth=True, include_events=True, include_notify=True,
    )
    fa_c, fa_code = fail_a
    fb_c, fb_code = fail_b
    body = [
        f"Actor -> UI: {feat.get('req', title)}",
        "activate UI",
        f"UI -> Ctrl: {http}",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate + authorize",
        "activate Sec",
        "alt authorized",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        f"  Ctrl -> Svc: {svc_call}",
        "  activate Svc",
        "  Svc -> Repo: findByIdForUpdate(bookingId)",
        "  activate Repo",
        "  Repo -> DB: SELECT ... FOR UPDATE",
        "  DB --> Repo: Booking",
        "  Repo --> Svc: Booking",
        "  deactivate Repo",
        "  Svc -> Lock: assertVersion(booking)",
        "  activate Lock",
        "  Lock --> Svc: OK / OptimisticLockException",
        "  deactivate Lock",
        f"  Svc -> SM: canTransition(status, {action})",
        "  activate SM",
        "  alt transition allowed",
        f"    SM --> Svc: nextStatus",
        "    deactivate SM",
        f"    Svc -> SM: transition({action})",
        "    activate SM",
        "    SM --> Svc: updated status",
        "    deactivate SM",
        "    Svc -> Repo: save(Booking)",
        "    activate Repo",
        "    Repo -> DB: UPDATE booking",
        "    DB --> Repo: ok",
        "    Repo --> Svc: Booking",
        "    deactivate Repo",
        f"    Svc -> Events: publish(Booking{action.title()}Event)",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
        f"    Svc -> Notify: {notify_msg}",
        "    activate Notify",
        "    Notify --> Svc: queued",
        "    deactivate Notify",
        f"    Svc --> Ctrl: {success}",
        "    Ctrl --> UI: 200 ApiResponse",
        f"  else {fa_c}",
        f"    SM --> Svc: {fa_code}",
        "    deactivate SM",
        f"    Svc --> Ctrl: {fa_code}",
        "    Ctrl --> UI: error",
        "  end",
        f"  opt secondary guard failed ({fb_c})",
        f"    Svc --> Ctrl: {fb_code}",
        "    Ctrl --> UI: error",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401/403",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: render result",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_lock_ready(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "Val", "OperationPlanReadyValidator"),
            ("participant", "Res", "ResourceAvailabilityService"),
            ("participant", "SM", "OperationPlanStateMachine"),
            ("participant", "Veh", "OperationVehicleService"),
        ],
        include_auth=True, include_events=True, include_notify=True,
    )
    body = [
        "Actor -> UI: lock operation plan to READY",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/operation-plans/{id}/lock",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate + authorize LEAD/MANAGER",
        "activate Sec",
        "alt authorized",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        "  Ctrl -> Svc: lock(id, actor)",
        "  activate Svc",
        "  Svc -> Repo: getOrThrow(id)",
        "  activate Repo",
        "  Repo -> DB: SELECT operation_plan",
        "  DB --> Repo: OperationPlan",
        "  Repo --> Svc: OperationPlan",
        "  deactivate Repo",
        "  Svc -> Svc: requireLeadOrManager(actor, plan)",
        "  Svc -> Val: check(plan)",
        "  activate Val",
        "  Val --> Svc: ReadyCheckResponse",
        "  deactivate Val",
        "  alt readyCheck.ready == true",
        "    Svc -> Res: validatePlanResources(plan)",
        "    activate Res",
        "    alt resources available",
        "      Res --> Svc: OK",
        "      deactivate Res",
        "      Svc -> SM: transition(LOCK)",
        "      activate SM",
        "      SM --> Svc: status=READY",
        "      deactivate SM",
        "      Svc -> Repo: save(plan)",
        "      activate Repo",
        "      Repo -> DB: UPDATE status=READY, locked_at",
        "      DB --> Repo: ok",
        "      Repo --> Svc: OperationPlan",
        "      deactivate Repo",
        "      opt reserved trackers exist",
        "        Svc -> Veh: activateReservedTrackers(planId)",
        "        activate Veh",
        "        Veh --> Svc: activated devices",
        "        deactivate Veh",
        "      end",
        "      Svc -> Events: publish(OperationPlanReadyEvent)",
        "      activate Events",
        "      Events --> Svc: published",
        "      deactivate Events",
        "      Svc -> Notify: notifyOpsReady(plan)",
        "      activate Notify",
        "      Notify --> Svc: queued",
        "      deactivate Notify",
        "      Svc --> Ctrl: OperationPlanResponse READY",
        "      Ctrl --> UI: 200 ApiResponse",
        "    else resource conflict",
        "      Res --> Svc: OPPLAN_RESOURCES_UNAVAILABLE",
        "      deactivate Res",
        "      Svc --> Ctrl: 409 OPPLAN_RESOURCES_UNAVAILABLE",
        "      Ctrl --> UI: 409",
        "    end",
        "  else hard gate failed",
        "    Svc --> Ctrl: 409 OPPLAN_READY_PRECONDITION_FAILED",
        "    Ctrl --> UI: 409 + gate details",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401/403",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: show READY or gate errors",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_confirm_roster(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "School", "SchoolAuthorizationService"),
            ("participant", "Attest", "PhoneAttestationService"),
            ("participant", "Val", "RosterConfirmValidator"),
        ],
        include_auth=True, include_events=True, include_notify=True,
    )
    body = [
        "Actor -> UI: confirm operation plan roster",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/operation-plans/{id}/confirm-roster",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate",
        "activate Sec",
        "alt authenticated",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        "  Ctrl -> Svc: confirmRoster(id, actor)",
        "  activate Svc",
        "  Svc -> Repo: getOrThrow(planId)",
        "  activate Repo",
        "  Repo -> DB: SELECT plan + roster",
        "  DB --> Repo: aggregate",
        "  Repo --> Svc: OperationPlan",
        "  deactivate Repo",
        "  alt ONLINE school-rep path",
        "    Svc -> School: assertRepOfSchool(actor, schoolId)",
        "    activate School",
        "    School --> Svc: OK / FORBIDDEN",
        "    deactivate School",
        "  else OFFLINE phone attestation path",
        "    Svc -> Attest: verifyPhoneAttestation(actor, plan)",
        "    activate Attest",
        "    Attest --> Svc: OK / FORBIDDEN",
        "    deactivate Attest",
        "  end",
        "  Svc -> Val: validateRosterConfirmable(plan)",
        "  activate Val",
        "  alt roster complete (students + medical)",
        "    Val --> Svc: OK",
        "    deactivate Val",
        "    Svc -> Repo: save(rosterConfirmed=true)",
        "    activate Repo",
        "    Repo -> DB: UPDATE",
        "    DB --> Repo: ok",
        "    Repo --> Svc: OperationPlan",
        "    deactivate Repo",
        "    Svc -> Events: publish(RosterConfirmedEvent)",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
        "    Svc -> Notify: notifyOps(rosterConfirmed)",
        "    activate Notify",
        "    Notify --> Svc: queued",
        "    deactivate Notify",
        "    Svc --> Ctrl: rosterConfirmed=true",
        "    Ctrl --> UI: 200",
        "  else empty/incomplete roster",
        "    Val --> Svc: ROSTER_NOT_CONFIRMABLE",
        "    deactivate Val",
        "    Svc --> Ctrl: 409 ROSTER_NOT_CONFIRMABLE",
        "    Ctrl --> UI: 409",
        "  end",
        "  opt auth/attestation failed",
        "    Svc --> Ctrl: 403 ROSTER_CONFIRM_FORBIDDEN",
        "    Ctrl --> UI: 403",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401",
        "  deactivate Sec",
        "  Ctrl --> UI: 401",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: confirmed / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_consent_deadline(feat: dict) -> str:
    title = feat.get("title", "Face Consent Deadline Auto-Decline")
    parts = [
        ("actor", "Actor", "Scheduler"),
        ("participant", "Job", "FaceConsentDeadlineJob"),
        ("participant", "Svc", "FaceConsentDeadlineService"),
        ("participant", "Repo", "AuthorizationRecordRepository"),
        ("participant", "Events", "ApplicationEventPublisher"),
        ("participant", "Notify", "NotificationService"),
        ("database", "DB", "PostgreSQL"),
        ("participant", "Audit", "AuditLogService"),
    ]
    body = [
        "Actor -> Job: cron trigger (scheduled)",
        "activate Job",
        "Job -> Svc: autoDeclineExpired()",
        "activate Svc",
        "Svc -> Repo: findExpiredPendingFace(now)",
        "activate Repo",
        "Repo -> DB: SELECT authorization_records WHERE FACE_ATTENDANCE PENDING AND deadline_at < now",
        "DB --> Repo: pending rows",
        "Repo --> Svc: List<AuthorizationRecord>",
        "deactivate Repo",
        "alt expired PENDING FACE rows exist",
        "  loop each expired authorization_record",
        "    Svc -> Svc: mark DENIED (default-deny)",
        "    Svc -> Repo: save(record status=DENIED)",
        "    activate Repo",
        "    Repo -> DB: UPDATE status=DENIED, decided_at",
        "    DB --> Repo: ok",
        "    Repo --> Svc: updated",
        "    deactivate Repo",
        "    opt notify parent contact",
        "      Svc -> Notify: consentAutoDeclined(record)",
        "      activate Notify",
        "      Notify --> Svc: queued",
        "      deactivate Notify",
        "    end",
        "  end",
        "  Svc -> Repo: saveAll batch flush",
        "  activate Repo",
        "  Repo --> Svc: declinedCount",
        "  deactivate Repo",
        "  Svc -> Events: publish(FaceConsentAutoDeclinedEvent)",
        "  activate Events",
        "  Events --> Svc: published",
        "  deactivate Events",
        "  Svc -> Audit: writeJobResult(declinedCount)",
        "  activate Audit",
        "  Audit --> Svc: logged",
        "  deactivate Audit",
        "  Svc --> Job: declinedCount > 0",
        "else no expired rows",
        "  Svc --> Job: declinedCount = 0 (no-op)",
        "end",
        "deactivate Svc",
        "Job --> Actor: job finished",
        "deactivate Job",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_capture_face(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "Gate", "ConsentGateService"),
            ("participant", "Face", "InsightFaceClient"),
            ("participant", "Sess", "AttendanceSessionGuard"),
        ],
        include_auth=True, include_events=True, include_notify=False,
    )
    body = [
        "Actor -> UI: capture attendance face frame",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/attendance-sessions/{id}/capture-face",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate field staff",
        "activate Sec",
        "alt authorized",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        "  Ctrl -> Svc: captureFace(sessionId, request, actor)",
        "  activate Svc",
        "  Svc -> Sess: assertSessionOpen(sessionId)",
        "  activate Sess",
        "  Sess --> Svc: AttendanceSession OPEN",
        "  deactivate Sess",
        "  Svc -> Gate: assertFaceGranted(studentId)",
        "  activate Gate",
        "  alt FACE consent GRANTED",
        "    Gate --> Svc: OK",
        "    deactivate Gate",
        "    Svc -> Face: match(embedding, rosterGallery)",
        "    activate Face",
        "    Face --> Svc: matchScore + studentCandidate",
        "    deactivate Face",
        "    alt matchScore >= threshold",
        "      Svc -> Repo: mark PRESENT (AttendanceRecord)",
        "      activate Repo",
        "      Repo -> DB: UPSERT attendance_record",
        "      DB --> Repo: ok",
        "      Repo --> Svc: AttendanceRecord",
        "      deactivate Repo",
        "      Svc -> Events: publish(AttendanceMarkedEvent)",
        "      activate Events",
        "      Events --> Svc: published",
        "      deactivate Events",
        "      Svc --> Ctrl: capture success DTO",
        "      Ctrl --> UI: 200",
        "    else low score / no match",
        "      Svc --> Ctrl: 422 FACE_NO_MATCH",
        "      Ctrl --> UI: 422",
        "    end",
        "  else consent missing or DENIED",
        "    Gate --> Svc: CONSENT_DENIED",
        "    deactivate Gate",
        "    Svc --> Ctrl: 403 CONSENT_DENIED",
        "    Ctrl --> UI: 403",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401/403",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: show mark / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_ingest_telemetry(feat: dict) -> str:
    title = feat.get("title", "Ingest Telemetry")
    actor = feat.get("actor", "TrackingDevice")
    ui = "Mosquitto"
    ctrl = feat.get("ctrl", "TelemetryIngestController")
    svc = feat.get("iface") or feat.get("svc", "TelemetryIngestService")
    repo = feat.get("repo", "TelemetryEventRepository")
    parts = [
        ("actor", "Actor", actor),
        ("participant", "UI", ui),
        ("participant", "Ctrl", ctrl),
        ("participant", "Svc", svc),
        ("participant", "Reg", "DeviceRegistryService"),
        ("participant", "Hmac", "HmacV2Verifier"),
        ("participant", "Repo", repo),
        ("participant", "RT", "TrackingRealtimePublisher"),
        ("participant", "Events", "ApplicationEventPublisher"),
        ("database", "DB", "PostgreSQL"),
    ]
    body = [
        "Actor -> UI: publish telemetry payload (MQTT topic)",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/telemetry/ingest  OR  MQTT bridge",
        "activate Ctrl",
        "Ctrl -> Svc: ingest(payload)",
        "activate Svc",
        "Svc -> Reg: resolveCredential(credentialRef)",
        "activate Reg",
        "alt device credential found",
        "  Reg --> Svc: deviceSecret + deviceMeta",
        "  deactivate Reg",
        "  Svc -> Hmac: verifyV2(payload, signature, secret)",
        "  activate Hmac",
        "  alt HMAC v2 valid",
        "    Hmac --> Svc: OK",
        "    deactivate Hmac",
        "    Svc -> Repo: save(TelemetryEvent)",
        "    activate Repo",
        "    Repo -> DB: INSERT telemetry_event",
        "    DB --> Repo: id",
        "    Repo --> Svc: TelemetryEvent",
        "    deactivate Repo",
        "    Svc -> Events: publish(TelemetryIngestedEvent)",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
        "    opt realtime subscribers connected",
        "      Svc -> RT: publishPositionUpdate(planId, lat, lng, ts)",
        "      activate RT",
        "      RT --> Svc: fan-out OK",
        "      deactivate RT",
        "    end",
        "    Svc --> Ctrl: ingest OK",
        "    Ctrl --> UI: 202 Accepted / MQTT ack",
        "  else HMAC verification failed",
        "    Hmac --> Svc: TELEMETRY_HMAC_INVALID",
        "    deactivate Hmac",
        "    Svc --> Ctrl: 401 TELEMETRY_HMAC_INVALID",
        "    Ctrl --> UI: 401 / drop message",
        "  end",
        "else credential unknown",
        "  Reg --> Svc: TELEMETRY_DEVICE_UNKNOWN",
        "  deactivate Reg",
        "  Svc --> Ctrl: 401 TELEMETRY_DEVICE_UNKNOWN",
        "  Ctrl --> UI: 401",
        "end",
        "deactivate Svc",
        "deactivate Ctrl",
        "UI --> Actor: ack / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_dispatch_consent(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "Tok", "ConsentTokenService"),
            ("participant", "SMS", "SmsSender"),
            ("participant", "Mail", "EmailSender"),
        ],
        include_auth=True, include_events=True, include_notify=True,
    )
    body = [
        "Actor -> UI: dispatch parent consent package",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/parent-consents/dispatch",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate + authorize",
        "activate Sec",
        "alt authorized",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        "  Ctrl -> Svc: dispatch(bookingId, request, actor)",
        "  activate Svc",
        "  Svc -> Repo: load booking + confirmed roster contacts",
        "  activate Repo",
        "  Repo -> DB: SELECT ...",
        "  DB --> Repo: aggregate",
        "  Repo --> Svc: roster + parents",
        "  deactivate Repo",
        "  alt rosterConfirmed && contacts present",
        "    loop each parent contact",
        "      Svc -> Tok: issueConsentToken(studentId, parentContact)",
        "      activate Tok",
        "      Tok --> Svc: token + deadlineAt",
        "      deactivate Tok",
        "      Svc -> Repo: save(ConsentInvitation PENDING)",
        "      activate Repo",
        "      Repo -> DB: INSERT",
        "      DB --> Repo: ok",
        "      Repo --> Svc: invitation",
        "      deactivate Repo",
        "      opt SMS channel",
        "        Svc -> SMS: send(consentLink)",
        "        activate SMS",
        "        SMS --> Svc: accepted",
        "        deactivate SMS",
        "      end",
        "      opt email channel",
        "        Svc -> Mail: send(consentLink)",
        "        activate Mail",
        "        Mail --> Svc: accepted",
        "        deactivate Mail",
        "      end",
        "    end",
        "    Svc -> Events: publish(ConsentPackageDispatchedEvent)",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
        "    Svc -> Notify: summarizeDispatch(count)",
        "    activate Notify",
        "    Notify --> Svc: queued",
        "    deactivate Notify",
        "    Svc --> Ctrl: invitations created",
        "    Ctrl --> UI: 200",
        "  else roster not confirmed / no contacts",
        "    Svc --> Ctrl: 409 CONSENT_PRECONDITION_FAILED",
        "    Ctrl --> UI: 409",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401/403",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: dispatch summary / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_submit_public_consent(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "Tok", "ConsentTokenService"),
            ("participant", "Otp", "OtpService"),
            ("participant", "Authz", "AuthorizationRecordService"),
        ],
        include_auth=False, include_events=True, include_notify=True,
    )
    body = [
        "Actor -> UI: open consent link + submit decision",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/public/parent-consents/{token}/submit",
        "activate Ctrl",
        "note right of Ctrl: public endpoint",
        "Ctrl -> Svc: submit(token, request)",
        "activate Svc",
        "Svc -> Tok: resolve(token)",
        "activate Tok",
        "alt token valid and not expired",
        "  Tok --> Svc: ConsentInvitation",
        "  deactivate Tok",
        "  Svc -> Otp: verify(parentPhone, otp)",
        "  activate Otp",
        "  alt OTP OK",
        "    Otp --> Svc: OK",
        "    deactivate Otp",
        "    Svc -> Authz: upsertFaceAttendance(studentId, GRANTED|DENIED)",
        "    activate Authz",
        "    Authz -> Repo: save(AuthorizationRecord)",
        "    activate Repo",
        "    Repo -> DB: UPSERT authorization_records",
        "    DB --> Repo: ok",
        "    Repo --> Authz: record",
        "    deactivate Repo",
        "    Authz --> Svc: FACE_ATTENDANCE decision",
        "    deactivate Authz",
        "    Svc -> Events: publish(ParentConsentSubmittedEvent)",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
        "    Svc -> Notify: ackParent(decision)",
        "    activate Notify",
        "    Notify --> Svc: queued",
        "    deactivate Notify",
        "    Svc --> Ctrl: FACE_ATTENDANCE GRANTED/DENIED",
        "    Ctrl --> UI: 200",
        "  else OTP invalid",
        "    Otp --> Svc: AUTH_OTP_INVALID",
        "    deactivate Otp",
        "    Svc --> Ctrl: 400 AUTH_OTP_INVALID",
        "    Ctrl --> UI: 400",
        "  end",
        "else token invalid/expired",
        "  Tok --> Svc: CONSENT_TOKEN_INVALID",
        "  deactivate Tok",
        "  Svc --> Ctrl: 401 CONSENT_TOKEN_INVALID",
        "  Ctrl --> UI: 401",
        "end",
        "deactivate Svc",
        "deactivate Ctrl",
        "UI --> Actor: confirmation page / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_contract_upload(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "S3", "ContractStorageService"),
            ("participant", "SM", "ContractStateMachine"),
        ],
        include_auth=True, include_events=True, include_notify=False,
    )
    body = [
        "Actor -> UI: upload signed contract PDF",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/contracts/{id}/upload-signed (multipart)",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate + authorize",
        "activate Sec",
        "alt authorized",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        "  Ctrl -> Ctrl: validate file type/size",
        "  Ctrl -> Svc: uploadSigned(id, file, actor)",
        "  activate Svc",
        "  Svc -> Repo: findById(contractId)",
        "  activate Repo",
        "  Repo -> DB: SELECT contract",
        "  DB --> Repo: Contract",
        "  Repo --> Svc: Contract",
        "  deactivate Repo",
        "  alt contract state allows upload",
        "    Svc -> S3: putObject(key, bytes)",
        "    activate S3",
        "    alt S3 OK",
        "      S3 --> Svc: objectKey + etag",
        "      deactivate S3",
        "      Svc -> SM: transition(UPLOAD_SIGNED)",
        "      activate SM",
        "      SM --> Svc: SIGNED_UPLOADED",
        "      deactivate SM",
        "      Svc -> Repo: save(metadata)",
        "      activate Repo",
        "      Repo -> DB: UPDATE contract file fields",
        "      DB --> Repo: ok",
        "      Repo --> Svc: Contract",
        "      deactivate Repo",
        "      Svc -> Events: publish(ContractSignedUploadedEvent)",
        "      activate Events",
        "      Events --> Svc: published",
        "      deactivate Events",
        "      Svc --> Ctrl: file stored + metadata",
        "      Ctrl --> UI: 200",
        "    else storage failure",
        "      S3 --> Svc: STORAGE_ERROR",
        "      deactivate S3",
        "      Svc --> Ctrl: 502 STORAGE_ERROR",
        "      Ctrl --> UI: 502",
        "    end",
        "  else invalid state / bad file",
        "    Svc --> Ctrl: 400/409 CONTRACT_FILE_INVALID",
        "    Ctrl --> UI: 400/409",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401/403",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: upload result",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_extract_amounts(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "S3", "ContractStorageService"),
            ("participant", "OCR", "VietOCRClient"),
        ],
        include_auth=True, include_events=True, include_notify=False,
    )
    body = [
        "Actor -> UI: extract contract amounts",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/contracts/{id}/extract-amounts",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate + authorize",
        "activate Sec",
        "alt authorized",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        "  Ctrl -> Svc: extractAmounts(id, actor)",
        "  activate Svc",
        "  Svc -> Repo: findById(contractId)",
        "  activate Repo",
        "  Repo -> DB: SELECT",
        "  DB --> Repo: Contract",
        "  Repo --> Svc: Contract",
        "  deactivate Repo",
        "  alt signed file present",
        "    Svc -> S3: getObject(signedKey)",
        "    activate S3",
        "    S3 --> Svc: pdfBytes",
        "    deactivate S3",
        "    Svc -> OCR: extract(pdfBytes)",
        "    activate OCR",
        "    alt OCR success",
        "      OCR --> Svc: amounts DTO",
        "      deactivate OCR",
        "      Svc -> Repo: save(extracted amounts)",
        "      activate Repo",
        "      Repo -> DB: UPDATE amounts",
        "      DB --> Repo: ok",
        "      Repo --> Svc: Contract",
        "      deactivate Repo",
        "      Svc -> Events: publish(ContractAmountsExtractedEvent)",
        "      activate Events",
        "      Events --> Svc: published",
        "      deactivate Events",
        "      Svc --> Ctrl: OCR amounts filled",
        "      Ctrl --> UI: 200",
        "    else OCR failure",
        "      OCR --> Svc: OCR_FAILED",
        "      deactivate OCR",
        "      Svc --> Ctrl: 422 OCR_FAILED",
        "      Ctrl --> UI: 422",
        "    end",
        "  else no signed file",
        "    Svc --> Ctrl: 409 CONTRACT_NO_SIGNED_FILE",
        "    Ctrl --> UI: 409",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401/403",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: show amounts / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_enroll_face(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[
            ("participant", "Gate", "ConsentGateService"),
            ("participant", "Face", "InsightFaceClient"),
            ("participant", "S3", "MediaStorageService"),
        ],
        include_auth=True, include_events=True, include_notify=False,
    )
    body = [
        "Actor -> UI: enroll student face images",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/face-vectors/enroll",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate + authorize",
        "activate Sec",
        "alt authorized",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        "  Ctrl -> Svc: enroll(request, actor)",
        "  activate Svc",
        "  Svc -> Gate: assertFaceGranted(studentId)",
        "  activate Gate",
        "  alt FACE GRANTED",
        "    Gate --> Svc: OK",
        "    deactivate Gate",
        "    Svc -> Face: embed(images)",
        "    activate Face",
        "    alt quality OK",
        "      Face --> Svc: vectors",
        "      deactivate Face",
        "      opt store source images",
        "        Svc -> S3: putObject(enrollImages)",
        "        activate S3",
        "        S3 --> Svc: keys",
        "        deactivate S3",
        "      end",
        "      Svc -> Repo: save(FaceVector set)",
        "      activate Repo",
        "      Repo -> DB: INSERT face_vectors",
        "      DB --> Repo: ok",
        "      Repo --> Svc: stored",
        "      deactivate Repo",
        "      Svc -> Events: publish(FaceVectorsEnrolledEvent)",
        "      activate Events",
        "      Events --> Svc: published",
        "      deactivate Events",
        "      Svc --> Ctrl: vectors stored",
        "      Ctrl --> UI: 200",
        "    else embedding quality too low",
        "      Face --> Svc: FACE_QUALITY_LOW",
        "      deactivate Face",
        "      Svc --> Ctrl: 422 FACE_QUALITY_LOW",
        "      Ctrl --> UI: 422",
        "    end",
        "  else consent denied",
        "    Gate --> Svc: CONSENT_DENIED",
        "    deactivate Gate",
        "    Svc --> Ctrl: 403 CONSENT_DENIED",
        "    Ctrl --> UI: 403",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401/403",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: enroll result",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


def seq_livestream_start(feat: dict) -> str:
    title, actor, ui, ctrl, svc, repo = _feat_fields(feat)
    parts = base_participants(
        actor, ui, ctrl, svc, repo,
        extras=[("participant", "LK", "LiveKitClient")],
        include_auth=True, include_events=True, include_notify=True,
    )
    body = [
        "Actor -> UI: start livestream",
        "activate UI",
        "UI -> Ctrl: POST /api/v1/livestreams",
        "activate Ctrl",
        "Ctrl -> Sec: authenticate field publisher",
        "activate Sec",
        "alt authorized",
        "  Sec --> Ctrl: principal",
        "  deactivate Sec",
        "  Ctrl -> Svc: start(request, actor)",
        "  activate Svc",
        "  Svc -> Repo: load OperationPlan",
        "  activate Repo",
        "  Repo -> DB: SELECT",
        "  DB --> Repo: plan",
        "  Repo --> Svc: OperationPlan",
        "  deactivate Repo",
        "  alt plan IN_PROGRESS and no active stream",
        "    Svc -> LK: createRoom(planId)",
        "    activate LK",
        "    LK --> Svc: roomName",
        "    deactivate LK",
        "    Svc -> LK: issuePublisherToken(actor, room)",
        "    activate LK",
        "    LK --> Svc: publisherJwt",
        "    deactivate LK",
        "    Svc -> Repo: save(Livestream LIVE)",
        "    activate Repo",
        "    Repo -> DB: INSERT livestream",
        "    DB --> Repo: Livestream",
        "    Repo --> Svc: Livestream",
        "    deactivate Repo",
        "    Svc -> Events: publish(LivestreamStartedEvent)",
        "    activate Events",
        "    Events --> Svc: published",
        "    deactivate Events",
        "    Svc -> Notify: notifyParentsStreamLive",
        "    activate Notify",
        "    Notify --> Svc: queued",
        "    deactivate Notify",
        "    Svc --> Ctrl: room + publisher token",
        "    Ctrl --> UI: 200",
        "  else precondition failed",
        "    Svc --> Ctrl: 409 LIVESTREAM_PRECONDITION_FAILED",
        "    Ctrl --> UI: 409",
        "  end",
        "  deactivate Svc",
        "else auth failed",
        "  Sec --> Ctrl: 401/403",
        "  deactivate Sec",
        "  Ctrl --> UI: 401/403",
        "end",
        "deactivate Ctrl",
        "UI --> Actor: join as publisher / error",
        "deactivate UI",
    ]
    return seq_explicit(f"{title} Sequence Diagram", parts, body)


# ---------------------------------------------------------------------------
# Builder registry (exactly 70 titles)
# ---------------------------------------------------------------------------

EXPLICIT_BUILDERS: dict[str, Callable[[dict], str]] = {
    "Login": seq_login,
    "Register": seq_register,
    "Google Login": seq_google_login,
    "Refresh Session": seq_refresh,
    "Logout": seq_logout,
    "Reset Password": seq_reset_password,
    "Create Booking": seq_create_booking,
    "Claim Booking": seq_claim_booking,
    "Decline Booking": seq_decline_booking,
    "Cancel Booking": seq_cancel_booking,
    "Confirm Operation Plan Roster": seq_confirm_roster,
    "Dispatch Parent Consent Package": seq_dispatch_consent,
    "Submit Public Parent Consent": seq_submit_public_consent,
    "Face Consent Deadline Auto-Decline": seq_consent_deadline,
    "Lock Operation Plan to READY": seq_lock_ready,
    "Capture Face Attendance": seq_capture_face,
    "Enroll Student Face Vectors": seq_enroll_face,
    "Ingest Telemetry": seq_ingest_telemetry,
    "Upload Signed Contract": seq_contract_upload,
    "Extract Contract Amounts": seq_extract_amounts,
    "Start Livestream": seq_livestream_start,
}


def _make_meta_builder(feature_title: str) -> Callable[[dict], str]:
    def _builder(feat: dict) -> str:
        explicit = EXPLICIT_BUILDERS.get(feature_title)
        if explicit:
            return explicit(feat)
        return rich_crud_flow(feat, FEATURE_META[feature_title])

    _builder.__name__ = f"build_{feature_title.replace(' ', '_')}"
    return _builder


SEQUENCE_BUILDERS: dict[str, Callable[[dict], str]] = {
    t: _make_meta_builder(t) for t in ALL_TITLES
}

assert len(SEQUENCE_BUILDERS) == 70, len(SEQUENCE_BUILDERS)
assert set(SEQUENCE_BUILDERS) == set(FEATURE_META), "builder/meta title mismatch"
assert set(EXPLICIT_BUILDERS).issubset(set(SEQUENCE_BUILDERS))


def build_rich_seq(feat: dict) -> str:
    title = feat["title"]
    builder = SEQUENCE_BUILDERS.get(title)
    if builder:
        return builder(feat)
    return fallback_rich_seq(feat)


if __name__ == "__main__":
    # Smoke: every title builds a non-trivial PlantUML string
    missing = []
    for t in ALL_TITLES:
        puml = build_rich_seq(
            {
                "title": t,
                "actor": "User",
                "ui": "WebApp",
                "ctrl": "DemoController",
                "svc": "DemoService",
                "repo": "DemoRepository",
                "req": t,
                "svc_call": "execute()",
            }
        )
        assert puml.startswith("@startuml"), t
        assert puml.endswith("@enduml"), t
        msg_count = sum(1 for line in puml.splitlines() if "->" in line)
        part_count = sum(
            1
            for line in puml.splitlines()
            if line.startswith(("actor ", "participant ", "database "))
        )
        if msg_count < 15 or part_count < 7:
            missing.append((t, part_count, msg_count))
        if "alt " not in puml and "opt " not in puml and "loop " not in puml:
            missing.append((t, "no alt/opt/loop", msg_count))
    assert not missing, missing
    print(f"OK: {len(ALL_TITLES)} rich sequences generated")
