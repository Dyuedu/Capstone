# -*- coding: utf-8 -*-
"""Generate Report 4 Software Design Specification markdown (v2 — richer diagrams)."""
from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sds_rich_sequences import build_rich_seq

ROOT = Path(r"c:\Capstone2026\su26-sep490_g70")
OUT = ROOT / "03-Design" / "Report4_Software_Design_Specification.md"
DB_FRAG = ROOT / "03-Design" / "_sds_db_tables_fragment.md"


def puml_block(body: str) -> str:
    return "```plantuml\n" + body.strip() + "\n```\n"


def class_diagram(title: str, classes: list[dict]) -> str:
    """classes: [{name, stereotype?, attrs?, methods?}] with associations as optional 'links'."""
    lines = [
        f"@startuml",
        f"title {title}",
        "skinparam classAttributeIconSize 0",
        "skinparam shadowing false",
            ]
    for c in classes:
        stereo = f" <<{c['stereotype']}>>" if c.get("stereotype") else ""
        lines.append(f"class {c['name']}{stereo} {{")
        for a in c.get("attrs") or []:
            lines.append(f"  {a}")
        if (c.get("attrs") or []) and (c.get("methods") or []):
            lines.append("  --")
        for m in c.get("methods") or []:
            lines.append(f"  {m}")
        lines.append("}")
    for link in classes[0].get("links") if False else []:
        pass
    # Collect links from any class entry under key links at top-level via side channel
    lines.append("@enduml")
    body = "\n".join(lines)
    return body


def puml_member(text: str) -> str:
    """Make class member text PlantUML-safe (generics, commas, etc.)."""
    s = str(text).strip()
    # PlantUML parses <...> as HTML-like tags — use ~T~ for Java generics
    s = s.replace("<", "~").replace(">", "~")
    return s


def puml_class_name(name: str) -> str:
    """Normalize class/interface names so PlantUML can parse them."""
    n = str(name).strip()
    # e.g. "BookingService / BookingServiceImpl" was invalid
    if " / " in n:
        n = n.split(" / ", 1)[0].strip()
    n = n.replace(" ", "").replace("/", "")
    return n


def class_diagram_full(title: str, classes: list[dict], relations: list[str] | None = None) -> str:
    stereo_colors = {
        "controller": "#C8E6C9",
        "service": "#FFF9C4",
        "repository": "#FFE0B2",
        "dto": "#E1BEE7",
        "entity": "#BBDEFB",
        "component": "#F5F5F5",
        "mqtt": "#B2EBF2",
        "integration": "#B2EBF2",
        "scheduler": "#F5F5F5",
        "validator": "#F5F5F5",
    }
    lines = [
        "@startuml",
        f"title {title}",
        "skinparam linetype ortho",
        "skinparam nodesep 120",
        "skinparam ranksep 140",
        "skinparam classAttributeIconSize 0",
        "skinparam shadowing false",
        "skinparam classFontStyle bold",
    ]
    seen_names: set[str] = set()
    for c in classes:
        kind = c.get("kind") or ("interface" if c.get("stereotype") == "interface" else "class")
        name = puml_class_name(c["name"])
        if not name or name in seen_names:
            continue
        seen_names.add(name)
        stereo = c.get("stereotype")
        if kind == "interface" or stereo == "interface":
            lines.append(f"interface {name} << (I,#B3E5FC) >> {{")
        else:
            word = stereo if stereo and stereo != "interface" else None
            if word:
                color = stereo_colors.get(word, "#EEEEEE")
                lines.append(f"class {name} << (C,{color}) {word} >> {{")
            else:
                lines.append(f"class {name} {{")
        for a in c.get("attrs") or []:
            lines.append(f"  {puml_member(a)}")
        if (c.get("attrs") or []) and (c.get("methods") or []):
            lines.append("  --")
        for m in c.get("methods") or []:
            ms = puml_member(m)
            lines.append(f"  +{ms}" if not ms.startswith(("+", "-", "#", "~")) else f"  {ms}")
        lines.append("}")
    for r in relations or []:
        lines.append(r)
    lines.append("@enduml")
    return "\n".join(lines)



def seq_diagram(
    title: str,
    actor: str,
    ui: str,
    controller: str,
    service: str,
    repo: str,
    steps: list[tuple[str, str, str]],
    notes: list[str] | None = None,
) -> str:
    """steps: list of (from, to, message) after Actor->UI and UI->Controller are handled by caller in steps."""
    lines = [
        "@startuml",
        f"title {title}",
        "skinparam shadowing false",
        f"actor \"{actor}\" as Actor",
        f"participant \"{ui}\" as UI",
        f"participant \"{controller}\" as Ctrl",
        f"participant \"{service}\" as Svc",
        f"participant \"{repo}\" as Repo",
        "",
        "Actor -> UI: initiate",
        "activate UI",
        "UI -> Ctrl: HTTP request",
        "activate Ctrl",
        "Ctrl -> Svc: invoke service",
        "activate Svc",
        "Svc -> Repo: persist / query",
        "activate Repo",
        "Repo --> Svc: result",
        "deactivate Repo",
        "Svc --> Ctrl: response DTO",
        "deactivate Svc",
        "Ctrl --> UI: ApiResponse",
        "deactivate Ctrl",
        "UI --> Actor: show result",
        "deactivate UI",
    ]
    # If custom steps provided, rebuild
    if steps:
        lines = [
            "@startuml",
            f"title {title}",
            "skinparam shadowing false",
            f"actor \"{actor}\" as Actor",
            f"participant \"{ui}\" as UI",
            f"participant \"{controller}\" as Ctrl",
            f"participant \"{service}\" as Svc",
            f"participant \"{repo}\" as Repo",
            "",
        ]
        active = set()
        for frm, to, msg in steps:
            arrow = "-->" if msg.startswith("return") or msg.startswith("result") or "response" in msg.lower() or msg.startswith("token") or msg.startswith("OK") or msg.startswith("error") or msg.startswith("void") else "->"
            # simpler: use --> for returns marked with <<
            if msg.startswith("<<"):
                arrow = "-->"
                msg = msg[2:].strip()
            lines.append(f"{frm} {arrow} {to}: {msg}")
            # activate/deactivate heuristics
            if arrow == "->" and to not in ("Actor",) and to not in active:
                lines.append(f"activate {to}")
                active.add(to)
            if arrow == "-->" and frm in active:
                # deactivate after return if next would leave
                pass
        # explicit deactivate chain for standard pattern
        # Re-do with explicit activate in steps builder below — prefer explicit steps with ACT/DEACT markers
        lines.append("@enduml")
        # Actually rebuild properly below
    if notes:
        pass
    return "\n".join(lines) if not steps else None  # placeholder


def seq_explicit(title: str, participants: list[tuple[str, str, str]], body_lines: list[str]) -> str:
    """participants: (kind, alias, label) kind in actor|participant|database|collections"""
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


def standard_seq(
    title: str,
    actor: str,
    ui_label: str,
    ctrl: str,
    svc: str,
    repo: str,
    req_msg: str,
    svc_msg: str,
    repo_msg: str = "save / find",
) -> str:
    return seq_explicit(
        title,
        [
            ("actor", "Actor", actor),
            ("participant", "UI", ui_label),
            ("participant", "Ctrl", ctrl),
            ("participant", "Svc", svc),
            ("participant", "Repo", repo),
        ],
        [
            f"Actor -> UI: {req_msg}",
            "activate UI",
            f"UI -> Ctrl: {req_msg}",
            "activate Ctrl",
            f"Ctrl -> Svc: {svc_msg}",
            "activate Svc",
            f"Svc -> Repo: {repo_msg}",
            "activate Repo",
            "Repo --> Svc: entity / result",
            "deactivate Repo",
            "Svc --> Ctrl: domain result",
            "deactivate Svc",
            "Ctrl --> UI: ApiResponse",
            "deactivate Ctrl",
            "UI --> Actor: render success / error",
            "deactivate UI",
        ],
    )


# ---------------------------------------------------------------------------
# Feature catalog (2.1 .. 2.114)
# ---------------------------------------------------------------------------

FEATURES: list[dict] = []


def add_feature(**kwargs):
    FEATURES.append(kwargs)


# Auth group
add_feature(
    title="Login",
    ui="WebApp",
    actor="User",
    ctrl="AuthController",
    svc="AuthService",
    repo="AccountRepository",
    classes=[
        {"name": "AuthController", "stereotype": "controller", "attrs": ["-authService: AuthService", "-cookieSecure: boolean", "-refreshCookieMaxAgeSeconds: long"],
         "methods": ["sendRegisterOtp(...)", "sendPasswordResetOtp(...)", "register(RegisterRequest): ApiResponse<AccountResponse>", "resetPassword(ResetPasswordRequest): ApiResponse<Void>", "login(...): ApiResponse<AuthTokensResponse>", "googleLogin(...): ApiResponse<AuthTokensResponse>", "session(Authentication): ApiResponse<AuthSessionResponse>", "refresh(...): ApiResponse<AuthTokensResponse>", "logout(...): ApiResponse<Void>"]},
        {"name": "AuthService", "stereotype": "service", "attrs": ["-accountRepository: AccountRepository", "-passwordEncoder: PasswordEncoder", "-jwtService: JwtService", "-refreshTokenStore: RefreshTokenStore"],
         "methods": ["login(username, password): AuthTokensResponse", "googleLogin(idToken): AuthTokensResponse", "refresh(refreshToken): AuthTokensResponse", "logout(refreshToken): void", "session(accountId): AuthSessionResponse", "register(...): AccountResponse", "resetPassword(...): void", "sendRegisterOtp(...): void", "sendPasswordResetOtp(...): void"]},
        {"name": "AccountRepository", "stereotype": "repository", "methods": ["findByUsername(String)", "findByEmail(String)", "save(Account)"]},
    ],
    relations=["AuthController --> AuthService", "AuthService --> AccountRepository"],
    req="submit credentials",
    svc_call="login(username, password)",
    repo_call="findByUsername / verify password hash",
)

add_feature(
    title="Register",
    ui="WebApp",
    actor="Guest",
    ctrl="AuthController",
    svc="AuthService",
    repo="AccountRepository",
    classes=[
        {"name": "AuthController", "stereotype": "controller", "attrs": ["-authService: AuthService"],
         "methods": ["sendRegisterOtp(...)", "register(RegisterRequest): ApiResponse<AccountResponse>"]},
        {"name": "AuthService", "stereotype": "service", "methods": ["sendRegisterOtp(phoneOrEmail): void", "register(RegisterRequest): AccountResponse"]},
        {"name": "AccountRepository", "stereotype": "repository", "methods": ["existsByUsername", "existsByEmail", "save(Account)"]},
    ],
    relations=["AuthController --> AuthService", "AuthService --> AccountRepository"],
    req="submit registration + OTP",
    svc_call="register(request)",
    repo_call="save(new Account)",
)

add_feature(
    title="Google Login",
    ui="WebApp",
    actor="User",
    ctrl="AuthController",
    svc="AuthService",
    repo="AccountRepository",
    classes=[
        {"name": "AuthController", "stereotype": "controller", "attrs": ["-authService: AuthService"], "methods": ["googleLogin(...): ApiResponse<AuthTokensResponse>"]},
        {"name": "AuthService", "stereotype": "service", "methods": ["googleLogin(idToken): AuthTokensResponse"]},
        {"name": "GoogleTokenVerifier", "stereotype": "integration", "methods": ["verify(idToken): GoogleProfile"]},
        {"name": "AccountRepository", "stereotype": "repository", "methods": ["findByEmail", "save"]},
    ],
    relations=["AuthController --> AuthService", "AuthService --> GoogleTokenVerifier", "AuthService --> AccountRepository"],
    req="Google ID token",
    svc_call="googleLogin(idToken)",
    repo_call="findOrCreate by email",
)

add_feature(
    title="Refresh Session",
    ui="WebApp",
    actor="User",
    ctrl="AuthController",
    svc="AuthService",
    repo="RefreshTokenStore",
    classes=[
        {"name": "AuthController", "stereotype": "controller", "attrs": ["-authService: AuthService"], "methods": ["refresh(...): ApiResponse<AuthTokensResponse>", "session(Authentication): ApiResponse<AuthSessionResponse>"]},
        {"name": "AuthService", "stereotype": "service", "methods": ["refresh(refreshToken): AuthTokensResponse", "session(accountId): AuthSessionResponse"]},
        {"name": "RefreshTokenStore", "stereotype": "component", "methods": ["validate(token)", "rotate(token)"]},
    ],
    relations=["AuthController --> AuthService", "AuthService --> RefreshTokenStore"],
    req="refresh cookie / token",
    svc_call="refresh(refreshToken)",
    repo_call="validate + rotate refresh token",
)

add_feature(
    title="Logout",
    ui="WebApp",
    actor="User",
    ctrl="AuthController",
    svc="AuthService",
    repo="RefreshTokenStore",
    classes=[
        {"name": "AuthController", "stereotype": "controller", "attrs": ["-authService: AuthService"], "methods": ["logout(...): ApiResponse<Void>"]},
        {"name": "AuthService", "stereotype": "service", "methods": ["logout(refreshToken): void"]},
        {"name": "RefreshTokenStore", "stereotype": "component", "methods": ["revoke(token)"]},
    ],
    relations=["AuthController --> AuthService", "AuthService --> RefreshTokenStore"],
    req="logout",
    svc_call="logout(refreshToken)",
    repo_call="revoke(refreshToken)",
)

add_feature(
    title="Reset Password",
    ui="WebApp",
    actor="User",
    ctrl="AuthController",
    svc="AuthService",
    repo="AccountRepository",
    classes=[
        {"name": "AuthController", "stereotype": "controller", "attrs": ["-authService: AuthService"],
         "methods": ["sendPasswordResetOtp(...)", "resetPassword(ResetPasswordRequest): ApiResponse<Void>"]},
        {"name": "AuthService", "stereotype": "service", "methods": ["sendPasswordResetOtp(...)", "resetPassword(...)"]},
        {"name": "AccountRepository", "stereotype": "repository", "methods": ["findByEmail", "save"]},
    ],
    relations=["AuthController --> AuthService", "AuthService --> AccountRepository"],
    req="OTP + new password",
    svc_call="resetPassword(request)",
    repo_call="update password_hash",
)

add_feature(
    title="Update Profile",
    ui="WebApp",
    actor="User",
    ctrl="ProfileController",
    svc="ProfileService",
    repo="AccountRepository",
    classes=[
        {"name": "ProfileController", "stereotype": "controller", "attrs": ["-profileService: ProfileService"],
         "methods": ["getOwnProfile(Authentication): ApiResponse<AccountResponse>", "updateOwnProfile(...): ApiResponse<AccountResponse>"]},
        {"name": "ProfileService", "stereotype": "service", "methods": ["getOwnProfile(accountId)", "updateOwnProfile(accountId, request)"]},
        {"name": "AccountRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["ProfileController --> ProfileService", "ProfileService --> AccountRepository"],
    req="update profile fields",
    svc_call="updateOwnProfile(accountId, request)",
    repo_call="save(Account)",
)

add_feature(
    title="Request Account Anonymization",
    ui="WebApp",
    actor="User",
    ctrl="AnonymizationController",
    svc="AnonymizationService",
    repo="DataAnonymizationRequestRepository",
    classes=[
        {"name": "AnonymizationController", "stereotype": "controller", "attrs": ["-anonymizationService: AnonymizationService"],
         "methods": ["requestOwnAnonymization(...): ApiResponse<AnonymizationRequestResponse>", "approve(...): ApiResponse<AnonymizationRequestResponse>"]},
        {"name": "AnonymizationService", "stereotype": "service", "methods": ["requestOwnAnonymization(accountId)", "approve(requestId, adminId)"]},
        {"name": "DataAnonymizationRequestRepository", "stereotype": "repository", "methods": ["save", "findById"]},
    ],
    relations=["AnonymizationController --> AnonymizationService", "AnonymizationService --> DataAnonymizationRequestRepository"],
    req="request anonymization",
    svc_call="requestOwnAnonymization(accountId)",
    repo_call="save(DataAnonymizationRequest)",
)

add_feature(
    title="Approve Anonymization Request",
    ui="WebApp",
    actor="Admin",
    ctrl="AnonymizationController",
    svc="AnonymizationService",
    repo="DataAnonymizationRequestRepository",
    classes=[
        {"name": "AnonymizationController", "stereotype": "controller", "attrs": ["-anonymizationService: AnonymizationService"],
         "methods": ["approve(...): ApiResponse<AnonymizationRequestResponse>"]},
        {"name": "AnonymizationService", "stereotype": "service", "methods": ["approve(requestId, adminId)"]},
        {"name": "DataAnonymizationRequestRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["AnonymizationController --> AnonymizationService", "AnonymizationService --> DataAnonymizationRequestRepository"],
    req="approve anonymization request",
    svc_call="approve(requestId, adminId)",
    repo_call="update status APPROVED + scrub PII",
)

add_feature(
    title="Search Public Schools",
    ui="WebApp",
    actor="Guest",
    ctrl="PublicSchoolController",
    svc="PublicSchoolSearchService",
    repo="SchoolRepository",
    classes=[
        {"name": "PublicSchoolController", "stereotype": "controller", "attrs": ["-schoolSearchService: PublicSchoolSearchService"],
         "methods": ["searchSchools(...): ResponseEntity<Page<PublicSchoolSearchResponse>>"]},
        {"name": "PublicSchoolSearchService", "stereotype": "service", "methods": ["search(query, pageable): Page<...>"]},
        {"name": "SchoolRepository", "stereotype": "repository", "methods": ["searchByName(String, Pageable)"]},
    ],
    relations=["PublicSchoolController --> PublicSchoolSearchService", "PublicSchoolSearchService --> SchoolRepository"],
    req="search schools by keyword",
    svc_call="search(query, pageable)",
    repo_call="searchByName",
)

add_feature(
    title="Submit School Representative Registration",
    ui="WebApp",
    actor="School Representative",
    ctrl="SchoolRepresentativeRegistrationController",
    svc="SchoolRepresentativeRegistrationService",
    repo="SchoolRepresentativeRegistrationRequestRepository",
    classes=[
        {"name": "SchoolRepresentativeRegistrationController", "stereotype": "controller",
         "attrs": ["-registrationService: SchoolRepresentativeRegistrationService", "-map4dClient: Map4dClient", "-rateLimitService: RateLimitService"],
         "methods": ["submitRegistration(...)", "verifyPhoneOtp(...)", "getStatus(requestId)", "autocompletePlace(...)", "placeDetails(...)"]},
        {"name": "SchoolRepresentativeRegistrationService", "stereotype": "service",
         "methods": ["submitRegistration(request)", "verifyPhoneOtp(requestId, otp)", "getStatus(requestId)"]},
        {"name": "SchoolRepresentativeRegistrationRequestRepository", "stereotype": "repository", "methods": ["save", "findById"]},
    ],
    relations=["SchoolRepresentativeRegistrationController --> SchoolRepresentativeRegistrationService",
               "SchoolRepresentativeRegistrationService --> SchoolRepresentativeRegistrationRequestRepository"],
    req="submit school registration form",
    svc_call="submitRegistration(request)",
    repo_call="save(registration request)",
)

add_feature(
    title="Verify School Representative Phone",
    ui="WebApp",
    actor="School Representative",
    ctrl="SchoolRepresentativeRegistrationController",
    svc="SchoolRepresentativeRegistrationService",
    repo="SchoolRepresentativeRegistrationRequestRepository",
    classes=[
        {"name": "SchoolRepresentativeRegistrationController", "stereotype": "controller",
         "attrs": ["-registrationService: SchoolRepresentativeRegistrationService"],
         "methods": ["verifyPhoneOtp(...)"]},
        {"name": "SchoolRepresentativeRegistrationService", "stereotype": "service", "methods": ["verifyPhoneOtp(requestId, otp)"]},
        {"name": "SchoolRepresentativeRegistrationRequestRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["SchoolRepresentativeRegistrationController --> SchoolRepresentativeRegistrationService",
               "SchoolRepresentativeRegistrationService --> SchoolRepresentativeRegistrationRequestRepository"],
    req="submit phone OTP",
    svc_call="verifyPhoneOtp(requestId, otp)",
    repo_call="update phone verified flag",
)

# Booking
add_feature(
    title="Create Booking",
    ui="WebApp",
    actor="School Representative",
    ctrl="BookingController",
    svc="BookingService",
    repo="BookingRepository",
    classes=[
        {"name": "BookingController", "stereotype": "controller",
         "attrs": ["-bookingService: BookingService", "-actorResolver: BookingActorResolver"],
         "methods": ["create(CreateBookingRequest)", "findAll", "findById", "findHistory", "claim", "decline", "recordRejection", "cancel"]},
        {"name": "BookingService", "stereotype": "interface", "kind": "interface",
         "methods": ["create(req, actor)", "findAll(actor)", "findById", "findHistory", "claim", "decline", "recordRejection", "cancel"]},
        {"name": "BookingServiceImpl", "stereotype": "service",
         "attrs": ["-repository: BookingRepository"],
         "methods": ["create(req, actor)", "findAll(actor)", "findById", "findHistory", "claim", "decline", "recordRejection", "cancel"]},
        {"name": "BookingRepository", "stereotype": "repository", "methods": ["save", "findById", "findAllForActor"]},
    ],
    relations=["BookingController --> BookingService", "BookingServiceImpl ..|> BookingService", "BookingServiceImpl --> BookingRepository"],
    req="create booking",
    svc_call="create(req, actor)",
    repo_call="save(Booking + initial BookingVersion)",
)

add_feature(
    title="Claim Booking",
    ui="WebApp",
    actor="Sales Staff",
    ctrl="BookingController",
    svc="BookingService",
    repo="BookingRepository",
    classes=[
        {"name": "BookingController", "stereotype": "controller", "attrs": ["-bookingService: BookingService"], "methods": ["claim(id, authentication)"]},
        {"name": "BookingServiceImpl", "stereotype": "service", "methods": ["claim(id, actor)"]},
        {"name": "BookingRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["BookingController --> BookingService", "BookingServiceImpl --> BookingRepository"],
    req="claim booking from queue",
    svc_call="claim(id, actor)",
    repo_call="update assignee + status",
)

add_feature(
    title="Decline Booking",
    ui="WebApp",
    actor="Sales Staff",
    ctrl="BookingController",
    svc="BookingService",
    repo="BookingRepository",
    classes=[
        {"name": "BookingController", "stereotype": "controller", "attrs": ["-bookingService: BookingService"], "methods": ["decline(id)", "recordRejection(id, reason)"]},
        {"name": "BookingServiceImpl", "stereotype": "service", "methods": ["decline(id, actor)", "recordRejection(id, reason, actor)"]},
        {"name": "BookingRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["BookingController --> BookingService", "BookingServiceImpl --> BookingRepository"],
    req="decline booking",
    svc_call="decline(id, actor)",
    repo_call="update status DECLINED",
)

add_feature(
    title="Cancel Booking",
    ui="WebApp",
    actor="School Representative",
    ctrl="BookingController",
    svc="BookingService",
    repo="BookingRepository",
    classes=[
        {"name": "BookingController", "stereotype": "controller", "attrs": ["-bookingService: BookingService"], "methods": ["cancel(id, CancelRequest)"]},
        {"name": "BookingServiceImpl", "stereotype": "service", "methods": ["cancel(id, reason, actor)"]},
        {"name": "BookingRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["BookingController --> BookingService", "BookingServiceImpl --> BookingRepository"],
    req="cancel booking with reason",
    svc_call="cancel(id, reason, actor)",
    repo_call="update status CANCELLED",
)

add_feature(
    title="Create Booking Version Proposal",
    ui="WebApp",
    actor="Sales Staff",
    ctrl="BookingVersionController",
    svc="BookingVersionService",
    repo="BookingVersionRepository",
    classes=[
        {"name": "BookingVersionController", "stereotype": "controller",
         "attrs": ["-bookingVersionService: BookingVersionService", "-actorResolver: BookingActorResolver"],
         "methods": ["findActiveOrLatest", "findAllVersions", "getProposalTemplate", "createProposal", "accept", "reject"]},
        {"name": "BookingVersionService", "stereotype": "service", "methods": ["createProposal(bookingId, request, actor)", "accept(id, actor)", "reject(id, reason, actor)"]},
        {"name": "BookingVersionRepository", "stereotype": "repository", "methods": ["save", "findById", "findByBookingId"]},
    ],
    relations=["BookingVersionController --> BookingVersionService", "BookingVersionService --> BookingVersionRepository"],
    req="create version proposal",
    svc_call="createProposal(bookingId, request, actor)",
    repo_call="save(BookingVersion PROPOSED)",
)

add_feature(
    title="Accept Booking Version",
    ui="WebApp",
    actor="School Representative",
    ctrl="BookingVersionController",
    svc="BookingVersionService",
    repo="BookingVersionRepository",
    classes=[
        {"name": "BookingVersionController", "stereotype": "controller", "attrs": ["-bookingVersionService: BookingVersionService"], "methods": ["accept(id)"]},
        {"name": "BookingVersionService", "stereotype": "service", "methods": ["accept(id, actor)"]},
        {"name": "BookingVersionRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["BookingVersionController --> BookingVersionService", "BookingVersionService --> BookingVersionRepository"],
    req="accept proposed version",
    svc_call="accept(id, actor)",
    repo_call="mark version ACCEPTED",
)

add_feature(
    title="Reject Booking Version",
    ui="WebApp",
    actor="School Representative",
    ctrl="BookingVersionController",
    svc="BookingVersionService",
    repo="BookingVersionRepository",
    classes=[
        {"name": "BookingVersionController", "stereotype": "controller", "attrs": ["-bookingVersionService: BookingVersionService"], "methods": ["reject(id, RejectRequest)"]},
        {"name": "BookingVersionService", "stereotype": "service", "methods": ["reject(id, reason, actor)"]},
        {"name": "BookingVersionRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["BookingVersionController --> BookingVersionService", "BookingVersionService --> BookingVersionRepository"],
    req="reject proposed version",
    svc_call="reject(id, reason, actor)",
    repo_call="mark version REJECTED",
)


add_feature(
    title="Create Contract",
    ui="WebApp",
    actor="Sales Staff",
    ctrl="ContractController",
    svc="ContractService",
    repo="ContractRepository",
    classes=[
        {"name": "ContractController", "stereotype": "controller",
         "attrs": ["-contractService: ContractService", "-actorResolver: BookingActorResolver"],
         "methods": ["createDraft", "attachSignedFile", "extractAmounts", "confirmAmounts", "listRevenue", "submitReview", "finalizeSignedContract", "updateClauses", "export", "findById", "findActiveByBookingVersion"]},
        {"name": "ContractServiceImpl", "stereotype": "service",
         "methods": ["createDraft(bookingVersionId, actor)", "attachSignedFile", "extractAmounts", "confirmAmounts", "finalizeSignedContract", "submitReview"]},
        {"name": "ContractRepository", "stereotype": "repository", "methods": ["save", "findById", "findActiveByBookingVersion"]},
    ],
    relations=["ContractController --> ContractService", "ContractServiceImpl ..|> ContractService", "ContractServiceImpl --> ContractRepository"],
    req="create contract draft",
    svc_call="createDraft(bookingVersionId, actor)",
    repo_call="save(Contract DRAFT)",
)

add_feature(
    title="Upload Signed Contract",
    ui="WebApp",
    actor="Sales Staff",
    ctrl="ContractController",
    svc="ContractService",
    repo="ContractRepository",
    classes=[
        {"name": "ContractController", "stereotype": "controller", "attrs": ["-contractService: ContractService"], "methods": ["attachSignedFile(id, file)"]},
        {"name": "ContractServiceImpl", "stereotype": "service", "methods": ["attachSignedFile(id, file, actor)"]},
        {"name": "StorageClient", "stereotype": "integration", "methods": ["upload(file): objectKey"]},
        {"name": "ContractRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["ContractController --> ContractService", "ContractServiceImpl --> StorageClient", "ContractServiceImpl --> ContractRepository"],
    req="upload signed PDF",
    svc_call="attachSignedFile(id, file, actor)",
    repo_call="save signed file metadata",
)

add_feature(
    title="Extract Contract Amounts",
    ui="WebApp",
    actor="Sales Staff",
    ctrl="ContractController",
    svc="ContractService",
    repo="ContractRepository",
    classes=[
        {"name": "ContractController", "stereotype": "controller", "attrs": ["-contractService: ContractService"], "methods": ["extractAmounts(id)", "confirmAmounts(id, amounts)"]},
        {"name": "ContractServiceImpl", "stereotype": "service", "methods": ["extractAmounts(id, actor)", "confirmAmounts(id, amounts, actor)"]},
        {"name": "VietOcrClient", "stereotype": "integration", "methods": ["extractAmounts(documentBytes)"]},
        {"name": "ContractRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["ContractController --> ContractService", "ContractServiceImpl --> VietOcrClient", "ContractServiceImpl --> ContractRepository"],
    req="extract amounts from signed contract",
    svc_call="extractAmounts(id, actor)",
    repo_call="persist extracted amount fields",
)

add_feature(
    title="Finalize Contract",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="ContractController",
    svc="ContractService",
    repo="ContractRepository",
    classes=[
        {"name": "ContractController", "stereotype": "controller", "attrs": ["-contractService: ContractService"], "methods": ["submitReview", "finalizeSignedContract"]},
        {"name": "ContractServiceImpl", "stereotype": "service", "methods": ["submitReview(id, actor)", "finalizeSignedContract(id, actor)"]},
        {"name": "ContractRepository", "stereotype": "repository", "methods": ["findById", "save"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["save(initial plan)"]},
    ],
    relations=["ContractController --> ContractService", "ContractServiceImpl --> ContractRepository", "ContractServiceImpl --> OperationPlanRepository"],
    req="finalize signed contract",
    svc_call="finalizeSignedContract(id, actor)",
    repo_call="mark FINALIZED + create OperationPlan",
)

add_feature(
    title="Import Roster Spreadsheet",
    ui="WebApp",
    actor="School Representative",
    ctrl="RosterController",
    svc="RosterImportService",
    repo="BookingRosterStudentRepository",
    classes=[
        {"name": "RosterController", "stereotype": "controller",
         "attrs": ["-rosterImportService: RosterImportService", "-rosterStudentCommandService: RosterStudentCommandService", "-medicalService: RosterStudentMedicalService"],
         "methods": ["importRoster", "getImportStatus", "listStudents", "createStudent", "updateStudent", "deleteStudent", "upsertStudentMedical", "listAccompanying", "createAccompanying", "updateAccompanying", "deleteAccompanying", "downloadTemplate"]},
        {"name": "RosterImportService", "stereotype": "service", "methods": ["importRoster(bookingId, file, actor)", "getImportStatus(batchId)"]},
        {"name": "RosterImportBatchRepository", "stereotype": "repository", "methods": ["save", "findById"]},
        {"name": "BookingRosterStudentRepository", "stereotype": "repository", "methods": ["saveAll", "findByBookingId"]},
    ],
    relations=["RosterController --> RosterImportService", "RosterImportService --> RosterImportBatchRepository", "RosterImportService --> BookingRosterStudentRepository"],
    req="upload roster spreadsheet",
    svc_call="importRoster(bookingId, file, actor)",
    repo_call="save import batch + students",
)

add_feature(
    title="Add Roster Student",
    ui="WebApp",
    actor="School Representative",
    ctrl="RosterController",
    svc="RosterStudentCommandService",
    repo="BookingRosterStudentRepository",
    classes=[
        {"name": "RosterController", "stereotype": "controller", "attrs": ["-rosterStudentCommandService: RosterStudentCommandService"], "methods": ["createStudent", "updateStudent", "deleteStudent"]},
        {"name": "RosterStudentCommandService", "stereotype": "service", "methods": ["createStudent", "updateStudent", "deleteStudent"]},
        {"name": "BookingRosterStudentRepository", "stereotype": "repository", "methods": ["save", "findById", "delete"]},
    ],
    relations=["RosterController --> RosterStudentCommandService", "RosterStudentCommandService --> BookingRosterStudentRepository"],
    req="add student to roster",
    svc_call="createStudent(bookingId, request)",
    repo_call="save(BookingRosterStudent)",
)

add_feature(
    title="Update Roster Student Medical Info",
    ui="WebApp",
    actor="School Representative",
    ctrl="RosterController",
    svc="RosterStudentMedicalService",
    repo="RosterStudentMedicalRepository",
    classes=[
        {"name": "RosterController", "stereotype": "controller", "attrs": ["-medicalService: RosterStudentMedicalService"], "methods": ["listStudentMedical", "upsertStudentMedical"]},
        {"name": "RosterStudentMedicalService", "stereotype": "service", "methods": ["list", "upsert"]},
        {"name": "RosterStudentMedicalRepository", "stereotype": "repository", "methods": ["findByStudentId", "save"]},
    ],
    relations=["RosterController --> RosterStudentMedicalService", "RosterStudentMedicalService --> RosterStudentMedicalRepository"],
    req="upsert medical info",
    svc_call="upsert(studentId, medicalRequest)",
    repo_call="save(RosterStudentMedical)",
)

add_feature(
    title="Manage Accompanying Staff",
    ui="WebApp",
    actor="School Representative",
    ctrl="RosterController",
    svc="BookingRosterAccompanyingService",
    repo="BookingRosterAccompanyingRepository",
    classes=[
        {"name": "RosterController", "stereotype": "controller", "attrs": ["-accompanyingService: BookingRosterAccompanyingService"], "methods": ["listAccompanying", "createAccompanying", "updateAccompanying", "deleteAccompanying"]},
        {"name": "BookingRosterAccompanyingService", "stereotype": "service", "methods": ["list", "create", "update", "delete"]},
        {"name": "BookingRosterAccompanyingRepository", "stereotype": "repository", "methods": ["save", "findByBookingId", "delete"]},
    ],
    relations=["RosterController --> BookingRosterAccompanyingService", "BookingRosterAccompanyingService --> BookingRosterAccompanyingRepository"],
    req="manage accompanying adults",
    svc_call="create/update/delete accompanying",
    repo_call="persist accompanying rows",
)

add_feature(
    title="Confirm Operation Plan Roster",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="OperationPlanController",
    svc="OperationPlanService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller",
         "attrs": ["-operationPlanService: OperationPlanService"],
         "methods": ["lockRoster", "confirmRoster"]},
        {"name": "OperationPlanServiceImpl", "stereotype": "service", "methods": ["lockRoster(id, actor)", "confirmRoster(id, actor)"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["OperationPlanController --> OperationPlanService", "OperationPlanServiceImpl --> OperationPlanRepository"],
    req="confirm / lock roster on plan",
    svc_call="confirmRoster(id, actor)",
    repo_call="update rosterConfirmed flags",
)

add_feature(
    title="Dispatch Parent Consent Package",
    ui="WebApp",
    actor="School Representative",
    ctrl="ParentConsentController",
    svc="ParentConsentInvitationService",
    repo="AuthorizationRecordRepository",
    classes=[
        {"name": "ParentConsentController", "stereotype": "controller",
         "attrs": ["-service: ParentConsentInvitationService", "-bookingActorResolver: BookingActorResolver"],
         "methods": ["dispatch", "statuses", "schoolStatuses", "open", "sendOtp", "submit"]},
        {"name": "ParentConsentInvitationService", "stereotype": "service", "methods": ["dispatch(planId, actor)", "statuses(planId)", "open(token)", "sendOtp(token)", "submit(token, otp, choices)"]},
        {"name": "AuthorizationRecordRepository", "stereotype": "repository", "methods": ["saveAll", "findByPlanId"]},
        {"name": "NotificationService", "stereotype": "service", "methods": ["sendConsentInvite(parent)"]},
    ],
    relations=["ParentConsentController --> ParentConsentInvitationService", "ParentConsentInvitationService --> AuthorizationRecordRepository", "ParentConsentInvitationService --> NotificationService"],
    req="dispatch consent package",
    svc_call="dispatch(planId, actor)",
    repo_call="create pending FACE authz + send links",
)

add_feature(
    title="Submit Public Parent Consent",
    ui="WebApp PublicConsentPage",
    actor="Parent",
    ctrl="ParentConsentController",
    svc="ParentConsentInvitationService",
    repo="AuthorizationRecordRepository",
    classes=[
        {"name": "ParentConsentController", "stereotype": "controller", "attrs": ["-service: ParentConsentInvitationService"], "methods": ["open(token)", "sendOtp(token)", "submit(token, body)"]},
        {"name": "ParentConsentInvitationService", "stereotype": "service", "methods": ["open", "sendOtp", "submit"]},
        {"name": "ConsentGateService", "stereotype": "service", "methods": ["assertConsentOpen(token)", "recordDecision(...)"]},
        {"name": "AuthorizationRecordRepository", "stereotype": "repository", "methods": ["findByToken", "save"]},
    ],
    relations=["ParentConsentController --> ParentConsentInvitationService", "ParentConsentInvitationService --> ConsentGateService", "ParentConsentInvitationService --> AuthorizationRecordRepository"],
    req="open link + OTP + submit FACE choice",
    svc_call="submit(token, otp, choices)",
    repo_call="update AuthorizationRecord GRANTED/DENIED",
)

add_feature(
    title="Face Consent Deadline Auto-Decline",
    ui="Scheduler",
    actor="System",
    ctrl="FaceConsentDeadlineJob",
    svc="FaceConsentDeadlineService",
    repo="AuthorizationRecordRepository",
    special_seq=True,
    classes=[
        {"name": "FaceConsentDeadlineJob", "stereotype": "scheduler", "attrs": ["-faceConsentDeadlineService: FaceConsentDeadlineService"], "methods": ["run(): void"]},
        {"name": "FaceConsentDeadlineService", "stereotype": "service", "methods": ["autoDeclineExpired(): int"]},
        {"name": "AuthorizationRecordRepository", "stereotype": "repository", "methods": ["findExpiredPendingFace()", "saveAll"]},
    ],
    relations=["FaceConsentDeadlineJob --> FaceConsentDeadlineService", "FaceConsentDeadlineService --> AuthorizationRecordRepository"],
    req="scheduled tick",
    svc_call="autoDeclineExpired()",
    repo_call="mark expired PENDING FACE as DENIED",
)

add_feature(
    title="Claim Operation Plan",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="OperationPlanController",
    svc="OperationPlanService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller",
         "attrs": ["-operationPlanService: OperationPlanService", "-operationVehicleService: OperationVehicleService", "-guideAssignmentBoardService: GuideAssignmentBoardService", "-actorResolver: OperationPlanActorResolver"],
         "methods": ["findQueue", "getById", "getByBooking", "claim", "assign", "submit", "review", "lock", "lockRoster", "confirmRoster", "start", "complete", "readyCheck", "guideAssignmentBoard", "assignStudentVehicle", "assignAccompanyingVehicle", "updateCheckpoint"]},
        {"name": "OperationPlanServiceImpl", "stereotype": "service", "methods": ["claim", "assign", "submit", "review", "lock", "start", "complete", "readyCheck"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save", "findQueue"]},
    ],
    relations=["OperationPlanController --> OperationPlanService", "OperationPlanServiceImpl --> OperationPlanRepository"],
    req="claim operation plan",
    svc_call="claim(id, actor)",
    repo_call="assign owner + status CLAIMED",
)

add_feature(
    title="Submit Operation Plan for Review",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="OperationPlanController",
    svc="OperationPlanService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller", "attrs": ["-operationPlanService: OperationPlanService"], "methods": ["submit(id)"]},
        {"name": "OperationPlanServiceImpl", "stereotype": "service", "methods": ["submit(id, actor)"]},
        {"name": "OperationPlanReadyValidator", "stereotype": "component", "methods": ["validateForSubmit(plan)"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["OperationPlanController --> OperationPlanService", "OperationPlanServiceImpl --> OperationPlanReadyValidator", "OperationPlanServiceImpl --> OperationPlanRepository"],
    req="submit plan for review",
    svc_call="submit(id, actor)",
    repo_call="status -> PENDING_REVIEW",
)

add_feature(
    title="Review Operation Plan",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="OperationPlanController",
    svc="OperationPlanService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller", "attrs": ["-operationPlanService: OperationPlanService"], "methods": ["review(id, decision)"]},
        {"name": "OperationPlanServiceImpl", "stereotype": "service", "methods": ["review(id, decision, actor)"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["OperationPlanController --> OperationPlanService", "OperationPlanServiceImpl --> OperationPlanRepository"],
    req="approve or request changes",
    svc_call="review(id, decision, actor)",
    repo_call="update review status",
)

add_feature(
    title="Lock Operation Plan to READY",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="OperationPlanController",
    svc="OperationPlanService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller", "attrs": ["-operationPlanService: OperationPlanService"], "methods": ["lock(id)", "readyCheck(id)"]},
        {"name": "OperationPlanServiceImpl", "stereotype": "service", "methods": ["lock(id, actor)", "readyCheck(id)"]},
        {"name": "OperationPlanReadyValidator", "stereotype": "component", "methods": ["validateReadyGates(plan): ReadyCheckResponse"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["OperationPlanController --> OperationPlanService", "OperationPlanServiceImpl --> OperationPlanReadyValidator", "OperationPlanServiceImpl --> OperationPlanRepository"],
    req="lock plan to READY",
    svc_call="lock(id, actor) after readyCheck",
    repo_call="status -> READY when gates pass",
)

add_feature(
    title="Start Operation Plan",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="OperationPlanController",
    svc="OperationPlanService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller", "attrs": ["-operationPlanService: OperationPlanService"], "methods": ["start(id)"]},
        {"name": "OperationPlanServiceImpl", "stereotype": "service", "methods": ["start(id, actor)"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["OperationPlanController --> OperationPlanService", "OperationPlanServiceImpl --> OperationPlanRepository"],
    req="start operation",
    svc_call="start(id, actor)",
    repo_call="status -> IN_PROGRESS",
)

add_feature(
    title="Complete Operation Plan",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="OperationPlanController",
    svc="OperationPlanService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller", "attrs": ["-operationPlanService: OperationPlanService"], "methods": ["complete(id)"]},
        {"name": "OperationPlanServiceImpl", "stereotype": "service", "methods": ["complete(id, actor)"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["OperationPlanController --> OperationPlanService", "OperationPlanServiceImpl --> OperationPlanRepository"],
    req="complete operation",
    svc_call="complete(id, actor)",
    repo_call="status -> COMPLETED",
)

add_feature(
    title="Assign Student to Vehicle",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="OperationPlanController",
    svc="OperationVehicleService",
    repo="OperationVehicleRosterRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller", "attrs": ["-operationVehicleService: OperationVehicleService"], "methods": ["assignStudentVehicle", "assignAccompanyingVehicle"]},
        {"name": "OperationVehicleController", "stereotype": "controller", "attrs": ["-vehicleService: OperationVehicleService"], "methods": ["findAll", "create", "update", "delete", "link", "assignGuide", "placeGuide", "clearGuidePlacement", "assignTracker"]},
        {"name": "OperationVehicleService", "stereotype": "service", "methods": ["assignStudentVehicle", "assignAccompanyingVehicle", "assignGuide", "assignTracker"]},
        {"name": "OperationVehicleRosterRepository", "stereotype": "repository", "methods": ["save", "findByPlanId"]},
    ],
    relations=["OperationPlanController --> OperationVehicleService", "OperationVehicleController --> OperationVehicleService", "OperationVehicleService --> OperationVehicleRosterRepository"],
    req="assign student to vehicle",
    svc_call="assignStudentVehicle(planId, studentId, vehicleId)",
    repo_call="upsert OperationVehicleRoster",
)

add_feature(
    title="Assign Tour Guide to Vehicle",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="OperationVehicleController",
    svc="OperationVehicleService",
    repo="OperationVehicleRepository",
    classes=[
        {"name": "OperationVehicleController", "stereotype": "controller", "attrs": ["-vehicleService: OperationVehicleService"], "methods": ["assignGuide", "placeGuide", "clearGuidePlacement"]},
        {"name": "OperationVehicleService", "stereotype": "service", "methods": ["assignGuide", "placeGuide", "clearGuidePlacement"]},
        {"name": "GuideAssignmentBoardService", "stereotype": "service", "methods": ["board(planId)"]},
        {"name": "OperationVehicleRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["OperationVehicleController --> OperationVehicleService", "OperationVehicleService --> OperationVehicleRepository"],
    req="assign guide to vehicle",
    svc_call="assignGuide(planId, vehicleRowId, guideId)",
    repo_call="update guide assignment",
)

add_feature(
    title="Upload Operation Plan Insurance",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="OperationPlanInsuranceController",
    svc="OperationPlanInsuranceService",
    repo="DocumentMetadataRepository",
    classes=[
        {"name": "OperationPlanInsuranceController", "stereotype": "controller",
         "attrs": ["-insuranceService: OperationPlanInsuranceService", "-actorResolver: OperationPlanActorResolver"],
         "methods": ["findAll", "upload", "verify", "delete"]},
        {"name": "OperationPlanInsuranceService", "stereotype": "service", "methods": ["findAll", "upload", "verify", "delete"]},
        {"name": "DocumentMetadataRepository", "stereotype": "repository", "methods": ["save", "findByPlanId", "delete"]},
    ],
    relations=["OperationPlanInsuranceController --> OperationPlanInsuranceService", "OperationPlanInsuranceService --> DocumentMetadataRepository"],
    req="upload insurance document",
    svc_call="upload(planId, file, actor)",
    repo_call="store file + metadata",
)

add_feature(
    title="Manage Operation Prep Tasks",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="OperationPrepTaskController",
    svc="OperationPrepTaskService",
    repo="OperationPlanItemRepository",
    classes=[
        {"name": "OperationPrepTaskController", "stereotype": "controller",
         "attrs": ["-prepTaskService: OperationPrepTaskService"],
         "methods": ["findAll", "create", "updateStatus"]},
        {"name": "OperationPrepTaskService", "stereotype": "service", "methods": ["findAll", "create", "updateStatus"]},
        {"name": "OperationPlanItemRepository", "stereotype": "repository", "methods": ["save", "findByPlanId"]},
    ],
    relations=["OperationPrepTaskController --> OperationPrepTaskService", "OperationPrepTaskService --> OperationPlanItemRepository"],
    req="create/update prep task",
    svc_call="create / updateStatus",
    repo_call="persist prep task items",
)


add_feature(
    title="Dispatch Parent Invitations",
    ui="WebApp",
    actor="School Representative",
    ctrl="ParentInvitationController",
    svc="ParentInvitationService",
    repo="ParentInvitationRepository",
    classes=[
        {"name": "ParentInvitationController", "stereotype": "controller", "attrs": ["-parentInvitationService: ParentInvitationService"], "methods": ["invite", "resend", "list"]},
        {"name": "ParentInvitationService", "stereotype": "service", "methods": ["invite(batch)", "resend", "list"]},
        {"name": "ParentInvitationRepository", "stereotype": "repository", "methods": ["saveAll", "findByBookingId"]},
        {"name": "NotificationService", "stereotype": "service", "methods": ["sendInvitationSmsEmail"]},
    ],
    relations=["ParentInvitationController --> ParentInvitationService", "ParentInvitationService --> ParentInvitationRepository", "ParentInvitationService --> NotificationService"],
    req="dispatch parent invitations",
    svc_call="invite(batchRequest)",
    repo_call="save invitations + notify",
)

add_feature(
    title="Accept Parent Invitation",
    ui="MobileApp",
    actor="Parent",
    ctrl="InvitationActivationController",
    svc="InvitationActivationService",
    repo="ParentInvitationRepository",
    classes=[
        {"name": "InvitationActivationController", "stereotype": "controller", "attrs": ["-activationService: InvitationActivationService"], "methods": ["accept", "setPassword"]},
        {"name": "InvitationActivationService", "stereotype": "service", "methods": ["accept(token)", "setPassword(token, password)"]},
        {"name": "ParentInvitationRepository", "stereotype": "repository", "methods": ["findByToken", "save"]},
        {"name": "AccountRepository", "stereotype": "repository", "methods": ["save"]},
    ],
    relations=["InvitationActivationController --> InvitationActivationService", "InvitationActivationService --> ParentInvitationRepository", "InvitationActivationService --> AccountRepository"],
    req="accept invitation token",
    svc_call="accept(token) / setPassword",
    repo_call="activate account + mark invitation used",
)

add_feature(
    title="Link Parent to Child",
    ui="MobileApp",
    actor="Parent",
    ctrl="ParentChildController",
    svc="ParentChildService",
    repo="ParentLinkRepository",
    classes=[
        {"name": "ParentChildController", "stereotype": "controller",
         "attrs": ["-parentChildService: ParentChildService", "-parentTripLinkService: ParentTripLinkService"],
         "methods": ["linkChild", "searchChildren", "getLinkPrerequisites", "linkChildByStudentId", "createParentTripLink", "verifyTripLinkOtp", "linkChildByFace", "getLinkedChildren"]},
        {"name": "ParentChildService", "stereotype": "service", "methods": ["linkChild", "linkChildByStudentId", "linkChildByFace", "getLinkedChildren"]},
        {"name": "ParentLinkRepository", "stereotype": "repository", "methods": ["save", "findByParentId"]},
    ],
    relations=["ParentChildController --> ParentChildService", "ParentChildService --> ParentLinkRepository"],
    req="link parent to child",
    svc_call="linkChild / linkChildByStudentId",
    repo_call="save(ParentLink)",
)

add_feature(
    title="Verify Parent Trip Link",
    ui="MobileApp",
    actor="Parent",
    ctrl="ParentChildController",
    svc="ParentTripLinkService",
    repo="ParentLinkRepository",
    classes=[
        {"name": "ParentChildController", "stereotype": "controller", "attrs": ["-parentTripLinkService: ParentTripLinkService"],
         "methods": ["createParentTripLink", "sendTripLinkOtp", "verifyTripLinkOtp", "listTripLinkCandidates"]},
        {"name": "ParentTripLinkService", "stereotype": "service", "methods": ["createParentTripLink", "sendTripLinkOtp", "verifyTripLinkOtp"]},
        {"name": "ParentLinkRepository", "stereotype": "repository", "methods": ["save", "findPending"]},
    ],
    relations=["ParentChildController --> ParentTripLinkService", "ParentTripLinkService --> ParentLinkRepository"],
    req="verify trip link OTP",
    svc_call="verifyTripLinkOtp(otp)",
    repo_call="mark trip link verified",
)

add_feature(
    title="Dispatch Accompanying Field Invitations",
    ui="WebApp",
    actor="School Representative",
    ctrl="AccompanyingFieldInvitationController",
    svc="AccompanyingFieldInvitationService",
    repo="TripFieldGrantRepository",
    classes=[
        {"name": "AccompanyingFieldInvitationController", "stereotype": "controller", "attrs": ["-fieldInvitationService: AccompanyingFieldInvitationService"], "methods": ["invite", "resend", "list"]},
        {"name": "AccompanyingFieldInvitationService", "stereotype": "service", "methods": ["invite", "resend", "list"]},
        {"name": "TripFieldGrantRepository", "stereotype": "repository", "methods": ["saveAll", "findByPlanId"]},
    ],
    relations=["AccompanyingFieldInvitationController --> AccompanyingFieldInvitationService", "AccompanyingFieldInvitationService --> TripFieldGrantRepository"],
    req="invite accompanying field staff",
    svc_call="invite(batch)",
    repo_call="save trip_field_grants + notify",
)

add_feature(
    title="Start Attendance Session",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="AttendanceSessionController",
    svc="AttendanceSessionService",
    repo="AttendanceSessionRepository",
    classes=[
        {"name": "AttendanceSessionController", "stereotype": "controller",
         "attrs": ["-attendanceSessionService: AttendanceSessionService", "-vehicleInspectionService: VehicleInspectionService"],
         "methods": ["listActiveTours", "listUpcomingTours", "listTourHistory", "listActiveTourStudents", "listActiveTourCheckpoints", "getActiveTourItinerary", "getPreTripChecklist", "updatePreTripChecklist", "completeCheckpoint", "sendVehicleInspectionOtp", "confirmVehicleInspection", "listActiveTourSessions", "startSession", "getResults", "overrideRecord", "closeSession"]},
        {"name": "AttendanceSessionService", "stereotype": "service", "methods": ["startSession", "getResults", "overrideRecord", "closeSession", "listActiveTours"]},
        {"name": "AttendanceSessionRepository", "stereotype": "repository", "methods": ["save", "findById", "findActiveByTour"]},
    ],
    relations=["AttendanceSessionController --> AttendanceSessionService", "AttendanceSessionService --> AttendanceSessionRepository"],
    req="start attendance session",
    svc_call="startSession(tourId, checkpointId, mode)",
    repo_call="save(AttendanceSession OPEN)",
)

add_feature(
    title="Capture Face Attendance",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="FaceVectorController",
    svc="FaceVectorService",
    repo="AttendanceRecordRepository",
    classes=[
        {"name": "FaceVectorController", "stereotype": "controller", "attrs": ["-faceVectorService: FaceVectorService"],
         "methods": ["getStatus", "enroll", "enrollImage", "enrollMultiAngle", "updateMultiAngle", "search", "listStudentsNeedingFaceEnroll", "listOfflineTemplates", "captureAttendance", "captureAttendanceImage"]},
        {"name": "FaceVectorService", "stereotype": "service", "methods": ["captureAttendance", "captureAttendanceImage", "enroll", "search", "enrollMultiAngle"]},
        {"name": "ConsentGateService", "stereotype": "service", "methods": ["assertFaceGranted(studentId, planId)"]},
        {"name": "InsightFaceClient", "stereotype": "integration", "methods": ["match(embedding)"]},
        {"name": "AttendanceRecordRepository", "stereotype": "repository", "methods": ["save"]},
    ],
    relations=["FaceVectorController --> FaceVectorService", "FaceVectorService --> ConsentGateService", "FaceVectorService --> InsightFaceClient", "FaceVectorService --> AttendanceRecordRepository"],
    req="capture face for attendance",
    svc_call="captureAttendance(sessionId, image)",
    repo_call="save AttendanceRecord PRESENT/UNKNOWN",
)

add_feature(
    title="Override Attendance Record",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="AttendanceSessionController",
    svc="AttendanceSessionService",
    repo="AttendanceRecordRepository",
    classes=[
        {"name": "AttendanceSessionController", "stereotype": "controller", "attrs": ["-attendanceSessionService: AttendanceSessionService"], "methods": ["overrideRecord", "getResults"]},
        {"name": "AttendanceSessionService", "stereotype": "service", "methods": ["overrideRecord(sessionId, studentId, status, reason)"]},
        {"name": "AttendanceRecordRepository", "stereotype": "repository", "methods": ["findBySessionAndStudent", "save"]},
    ],
    relations=["AttendanceSessionController --> AttendanceSessionService", "AttendanceSessionService --> AttendanceRecordRepository"],
    req="manual override attendance",
    svc_call="overrideRecord(...)",
    repo_call="update AttendanceRecord",
)

add_feature(
    title="Close Attendance Session",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="AttendanceSessionController",
    svc="AttendanceSessionService",
    repo="AttendanceSessionRepository",
    classes=[
        {"name": "AttendanceSessionController", "stereotype": "controller", "attrs": ["-attendanceSessionService: AttendanceSessionService"], "methods": ["closeSession"]},
        {"name": "AttendanceSessionService", "stereotype": "service", "methods": ["closeSession(sessionId)"]},
        {"name": "AttendanceSessionRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["AttendanceSessionController --> AttendanceSessionService", "AttendanceSessionService --> AttendanceSessionRepository"],
    req="close attendance session",
    svc_call="closeSession(sessionId)",
    repo_call="status -> CLOSED",
)

add_feature(
    title="Confirm Vehicle Inspection",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="AttendanceSessionController",
    svc="VehicleInspectionService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "AttendanceSessionController", "stereotype": "controller",
         "attrs": ["-vehicleInspectionService: VehicleInspectionService"],
         "methods": ["sendVehicleInspectionOtp", "confirmVehicleInspection", "getPreTripChecklist", "updatePreTripChecklist"]},
        {"name": "VehicleInspectionService", "stereotype": "service", "methods": ["sendOtp", "confirm(planId, vehicleId, otp, checklist)"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["AttendanceSessionController --> VehicleInspectionService", "VehicleInspectionService --> OperationPlanRepository"],
    req="confirm vehicle inspection with OTP",
    svc_call="confirm(planId, vehicleId, otp, checklist)",
    repo_call="persist inspection confirmation",
)

add_feature(
    title="Enroll Student Face Vectors",
    ui="MobileApp",
    actor="Teacher",
    ctrl="FaceVectorController",
    svc="FaceVectorService",
    repo="FaceEmbeddingRepository",
    classes=[
        {"name": "FaceVectorController", "stereotype": "controller", "attrs": ["-faceVectorService: FaceVectorService"],
         "methods": ["enroll", "enrollImage", "enrollMultiAngle", "updateMultiAngle", "getStatus", "listStudentsNeedingFaceEnroll"]},
        {"name": "FaceVectorService", "stereotype": "service", "methods": ["enroll", "enrollMultiAngle", "getStatus"]},
        {"name": "ConsentGateService", "stereotype": "service", "methods": ["assertFaceGranted"]},
        {"name": "InsightFaceClient", "stereotype": "integration", "methods": ["embed(image)"]},
        {"name": "FaceEmbeddingRepository", "stereotype": "repository", "methods": ["save", "findByStudentId"]},
    ],
    relations=["FaceVectorController --> FaceVectorService", "FaceVectorService --> ConsentGateService", "FaceVectorService --> InsightFaceClient", "FaceVectorService --> FaceEmbeddingRepository"],
    req="enroll multi-angle face",
    svc_call="enrollMultiAngle(studentId, images)",
    repo_call="save face_embedding rows",
)

add_feature(
    title="Assign Tracking Device to Operation",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="TrackingOperationController",
    svc="TrackerAssignmentService",
    repo="TrackerAssignmentRepository",
    classes=[
        {"name": "TrackingOperationController", "stereotype": "controller",
         "attrs": ["-trackingSnapshotService: TrackingSnapshotService", "-trackingStaffService: TrackingStaffService", "-trackingOperationQueryService: TrackingOperationQueryService"],
         "methods": ["snapshot", "operations", "claim", "staff"]},
        {"name": "TrackerController", "stereotype": "controller", "attrs": ["-service: TrackerService"], "methods": ["register", "findAll", "findById", "findByCode", "changeStatus"]},
        {"name": "OperationVehicleController", "stereotype": "controller", "attrs": ["-vehicleService: OperationVehicleService"], "methods": ["assignTracker"]},
        {"name": "TrackerAssignmentService", "stereotype": "service", "methods": ["assign(planId, deviceId, target)", "replaceByQr"]},
        {"name": "TrackerAssignmentRepository", "stereotype": "repository", "methods": ["save", "findActiveByPlan"]},
    ],
    relations=["OperationVehicleController --> OperationVehicleService", "TrackerAssignmentService --> TrackerAssignmentRepository"],
    req="assign tracker to vehicle/student",
    svc_call="assignTracker / assign(...)",
    repo_call="save TrackerAssignment",
)

add_feature(
    title="Ingest Telemetry",
    ui="GPS Device Gateway",
    actor="GPS/LBS Device",
    ctrl="TelemetryController",
    svc="TelemetryIngestService",
    repo="TelemetryEventRepository",
    classes=[
        {"name": "TelemetryController", "stereotype": "controller", "attrs": ["-telemetryIngestService: TelemetryIngestService"],
         "methods": ["ingestTelemetry", "ingestBatch", "ingestLegacy"]},
        {"name": "TelemetryIngestService", "stereotype": "service", "methods": ["ingest", "ingestBatch", "verifyHmacV2"]},
        {"name": "DeviceRegistryService", "stereotype": "service", "methods": ["resolveCredential(credentialRef)"]},
        {"name": "TelemetryEventRepository", "stereotype": "repository", "methods": ["save", "saveAll"]},
    ],
    relations=["TelemetryController --> TelemetryIngestService", "TelemetryIngestService --> DeviceRegistryService", "TelemetryIngestService --> TelemetryEventRepository"],
    req="POST telemetry payload",
    svc_call="ingest(request) with HMAC v2",
    repo_call="save TelemetryEvent",
)

add_feature(
    title="Stream Realtime Tracking",
    ui="WebApp",
    actor="Tour Operator Staff",
    ctrl="TrackingRealtimeController",
    svc="TrackingSseService",
    repo="TrackingSnapshotService",
    classes=[
        {"name": "TrackingRealtimeController", "stereotype": "controller",
         "attrs": ["-ticketService: TrackingRealtimeTicketService", "-trackingSseService: TrackingSseService"],
         "methods": ["createTicket", "stream(ticket)"]},
        {"name": "TrackingRealtimeTicketService", "stereotype": "service", "methods": ["createTicket(planId, actor)"]},
        {"name": "TrackingSseService", "stereotype": "service", "methods": ["stream(ticket): SseEmitter"]},
        {"name": "TrackingSnapshotService", "stereotype": "service", "methods": ["latestSnapshot(planId)"]},
    ],
    relations=["TrackingRealtimeController --> TrackingRealtimeTicketService", "TrackingRealtimeController --> TrackingSseService", "TrackingSseService --> TrackingSnapshotService"],
    req="open realtime tracking stream",
    svc_call="createTicket + stream(SSE)",
    repo_call="push latest positions",
)

add_feature(
    title="Record Vehicle Departure Journey",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="VehicleJourneyController",
    svc="VehicleJourneyService",
    repo="VehicleJourneyRepository",
    classes=[
        {"name": "VehicleJourneyController", "stereotype": "controller", "attrs": ["-vehicleJourneyService: VehicleJourneyService"],
         "methods": ["startJourney", "updateJourneyStatus", "getJourneys", "confirmDeparture", "confirmArrival"]},
        {"name": "VehicleJourneyService", "stereotype": "service", "methods": ["startJourney", "confirmDeparture", "confirmArrival", "updateJourneyStatus"]},
        {"name": "VehicleJourneyRepository", "stereotype": "repository", "methods": ["save", "findByOperationPlanId"]},
    ],
    relations=["VehicleJourneyController --> VehicleJourneyService", "VehicleJourneyService --> VehicleJourneyRepository"],
    req="confirm vehicle departure",
    svc_call="confirmDeparture(operationPlanId, vehicleId)",
    repo_call="save journey DEPARTURE",
)

add_feature(
    title="Record Vehicle Arrival Journey",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="VehicleJourneyController",
    svc="VehicleJourneyService",
    repo="VehicleJourneyRepository",
    classes=[
        {"name": "VehicleJourneyController", "stereotype": "controller", "attrs": ["-vehicleJourneyService: VehicleJourneyService"], "methods": ["confirmArrival", "updateJourneyStatus"]},
        {"name": "VehicleJourneyService", "stereotype": "service", "methods": ["confirmArrival"]},
        {"name": "VehicleJourneyRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["VehicleJourneyController --> VehicleJourneyService", "VehicleJourneyService --> VehicleJourneyRepository"],
    req="confirm vehicle arrival",
    svc_call="confirmArrival(journeyId)",
    repo_call="update journey ARRIVED",
)

add_feature(
    title="Replace Tracker by QR Scan",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="TrackerController",
    svc="TrackerAssignmentService",
    repo="TrackerAssignmentRepository",
    classes=[
        {"name": "TrackerController", "stereotype": "controller", "attrs": ["-service: TrackerService"], "methods": ["findByCode", "changeStatus"]},
        {"name": "TrackerAssignmentService", "stereotype": "service", "methods": ["replaceByQr(planId, oldCode, newCode, actor)"]},
        {"name": "DeviceRegistryService", "stereotype": "service", "methods": ["resolveByQr(code)"]},
        {"name": "TrackerAssignmentRepository", "stereotype": "repository", "methods": ["findActive", "save"]},
    ],
    relations=["TrackerAssignmentService --> DeviceRegistryService", "TrackerAssignmentService --> TrackerAssignmentRepository"],
    req="scan QR to replace tracker",
    svc_call="replaceByQr(...)",
    repo_call="close old assignment + open new",
)

add_feature(
    title="Upload Tour Media",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="TourMediaController",
    svc="TourMediaService",
    repo="TourMediaRepository",
    classes=[
        {"name": "TourMediaController", "stereotype": "controller", "attrs": ["-tourMediaService: TourMediaService"],
         "methods": ["uploadAsAccompanyingParent", "uploadBatch", "getTourTimeline", "getMedia", "moderate", "retryFaceProcessing", "hideByPolicy", "deleteByPolicy"]},
        {"name": "TourMediaService", "stereotype": "service", "methods": ["uploadBatch", "getTourTimeline", "moderate", "retryFaceProcessing"]},
        {"name": "StorageClient", "stereotype": "integration", "methods": ["upload"]},
        {"name": "TourMediaRepository", "stereotype": "repository", "methods": ["save", "findByTourId"]},
    ],
    relations=["TourMediaController --> TourMediaService", "TourMediaService --> StorageClient", "TourMediaService --> TourMediaRepository"],
    req="upload tour photo/video",
    svc_call="upload(tourId, file, tags)",
    repo_call="save TourMedia PENDING_REVIEW",
)

add_feature(
    title="Moderate Tour Media",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="TourMediaController",
    svc="TourMediaService",
    repo="TourMediaRepository",
    classes=[
        {"name": "TourMediaController", "stereotype": "controller", "attrs": ["-tourMediaService: TourMediaService"], "methods": ["getReviewQueue", "moderate", "retryFaceProcessing", "hideByPolicy", "deleteByPolicy"]},
        {"name": "TourMediaService", "stereotype": "service", "methods": ["moderate(mediaId, decision)", "hideByPolicy", "deleteByPolicy"]},
        {"name": "TourMediaRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["TourMediaController --> TourMediaService", "TourMediaService --> TourMediaRepository"],
    req="approve/hide/delete media",
    svc_call="moderate / hideByPolicy",
    repo_call="update media status",
)

add_feature(
    title="Start Livestream",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="LivestreamController",
    svc="LivestreamService",
    repo="LivestreamSessionRepository",
    classes=[
        {"name": "LivestreamController", "stereotype": "controller", "attrs": ["-livestreamService: LivestreamService"],
         "methods": ["getGuideSetupOptions", "startLivestream", "stopLivestream", "watchLivestream", "getActiveLivestreamSessions", "getSessionInfo", "sendInteraction", "getInteractions", "getRecentReplays", "getReplaySessions", "getReplayPresignedUrl"]},
        {"name": "LivestreamService", "stereotype": "service", "methods": ["startLivestream", "stopLivestream", "watchLivestream"]},
        {"name": "LiveKitClient", "stereotype": "integration", "methods": ["createRoom", "issueToken"]},
        {"name": "LivestreamSessionRepository", "stereotype": "repository", "methods": ["save", "findActive"]},
    ],
    relations=["LivestreamController --> LivestreamService", "LivestreamService --> LiveKitClient", "LivestreamService --> LivestreamSessionRepository"],
    req="start livestream",
    svc_call="startLivestream(tourId, options)",
    repo_call="save session + LiveKit token",
)

add_feature(
    title="Watch Livestream",
    ui="MobileApp",
    actor="Parent",
    ctrl="LivestreamController",
    svc="LivestreamService",
    repo="LivestreamSessionRepository",
    classes=[
        {"name": "LivestreamController", "stereotype": "controller", "attrs": ["-livestreamService: LivestreamService"], "methods": ["watchLivestream", "getActiveLivestreamSessions", "sendInteraction"]},
        {"name": "LivestreamService", "stereotype": "service", "methods": ["watchLivestream(sessionId, parentId)"]},
        {"name": "LiveKitClient", "stereotype": "integration", "methods": ["issueViewerToken"]},
        {"name": "LivestreamSessionRepository", "stereotype": "repository", "methods": ["findById"]},
    ],
    relations=["LivestreamController --> LivestreamService", "LivestreamService --> LiveKitClient", "LivestreamService --> LivestreamSessionRepository"],
    req="watch active livestream",
    svc_call="watchLivestream(sessionId)",
    repo_call="issue viewer token",
)

add_feature(
    title="Stop Livestream",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="LivestreamController",
    svc="LivestreamService",
    repo="LivestreamSessionRepository",
    classes=[
        {"name": "LivestreamController", "stereotype": "controller", "attrs": ["-livestreamService: LivestreamService"], "methods": ["stopLivestream"]},
        {"name": "LivestreamService", "stereotype": "service", "methods": ["stopLivestream(sessionId)"]},
        {"name": "LiveKitClient", "stereotype": "integration", "methods": ["closeRoom"]},
        {"name": "LivestreamSessionRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["LivestreamController --> LivestreamService", "LivestreamService --> LiveKitClient", "LivestreamService --> LivestreamSessionRepository"],
    req="stop livestream",
    svc_call="stopLivestream(sessionId)",
    repo_call="mark session ENDED",
)

add_feature(
    title="Report Incident",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="IncidentController",
    svc="IncidentService",
    repo="IncidentReportRepository",
    classes=[
        {"name": "IncidentController", "stereotype": "controller", "attrs": ["-incidentService: IncidentService"],
         "methods": ["create", "attachEvidence", "uploadEvidenceFile", "missingStudent", "findById", "listByTour", "listMine", "listByStudent"]},
        {"name": "IncidentServiceImpl", "stereotype": "service", "methods": ["create", "attachEvidence", "missingStudent", "escalate", "resolve"]},
        {"name": "IncidentReportRepository", "stereotype": "repository", "methods": ["save", "findById", "findByTourId"]},
    ],
    relations=["IncidentController --> IncidentService", "IncidentServiceImpl ..|> IncidentService", "IncidentServiceImpl --> IncidentReportRepository"],
    req="report incident",
    svc_call="create(reportRequest)",
    repo_call="save IncidentReport OPEN",
)

add_feature(
    title="Report Missing Student",
    ui="MobileApp",
    actor="Tour Guide",
    ctrl="IncidentController",
    svc="IncidentService",
    repo="IncidentReportRepository",
    classes=[
        {"name": "IncidentController", "stereotype": "controller", "attrs": ["-incidentService: IncidentService"], "methods": ["missingStudent"]},
        {"name": "IncidentServiceImpl", "stereotype": "service", "methods": ["missingStudent(tourId, studentId, details)"]},
        {"name": "NotificationService", "stereotype": "service", "methods": ["notifyOpsAndParents"]},
        {"name": "IncidentReportRepository", "stereotype": "repository", "methods": ["save"]},
    ],
    relations=["IncidentController --> IncidentService", "IncidentServiceImpl --> IncidentReportRepository", "IncidentServiceImpl --> NotificationService"],
    req="report missing student",
    svc_call="missingStudent(...)",
    repo_call="save MISSING_STUDENT incident + notify",
)

add_feature(
    title="Escalate Resolve Incident",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="IncidentManagementController",
    svc="IncidentService",
    repo="IncidentReportRepository",
    classes=[
        {"name": "IncidentManagementController", "stereotype": "controller", "attrs": ["-incidentService: IncidentService"], "methods": ["escalate", "resolve", "listQueue"]},
        {"name": "IncidentServiceImpl", "stereotype": "service", "methods": ["escalate(id, level)", "resolve(id, resolution)"]},
        {"name": "IncidentReportRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["IncidentManagementController --> IncidentService", "IncidentServiceImpl --> IncidentReportRepository"],
    req="escalate or resolve incident",
    svc_call="escalate / resolve",
    repo_call="update incident status",
)

add_feature(
    title="List Notifications",
    ui="MobileApp",
    actor="User",
    ctrl="NotificationController",
    svc="NotificationService",
    repo="NotificationRecipientRepository",
    classes=[
        {"name": "NotificationController", "stereotype": "controller",
         "attrs": ["-notificationService: NotificationService", "-realtimePublisher: NotificationRealtimePublisher", "-deviceTokenService: DeviceTokenService"],
         "methods": ["list", "unreadCount", "stream", "markRead", "markAllRead", "registerDeviceToken", "unregisterDeviceToken"]},
        {"name": "NotificationService", "stereotype": "service", "methods": ["list", "unreadCount", "markRead", "markAllRead", "create"]},
        {"name": "NotificationRecipientRepository", "stereotype": "repository", "methods": ["findByAccountId", "save"]},
    ],
    relations=["NotificationController --> NotificationService", "NotificationService --> NotificationRecipientRepository"],
    req="list notifications",
    svc_call="list(accountId, page)",
    repo_call="query notification_recipients",
)

add_feature(
    title="Mark Notification Read",
    ui="MobileApp",
    actor="User",
    ctrl="NotificationController",
    svc="NotificationService",
    repo="NotificationRecipientRepository",
    classes=[
        {"name": "NotificationController", "stereotype": "controller", "attrs": ["-notificationService: NotificationService"], "methods": ["markRead", "markAllRead"]},
        {"name": "NotificationService", "stereotype": "service", "methods": ["markRead(recipientId)", "markAllRead(accountId)"]},
        {"name": "NotificationRecipientRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["NotificationController --> NotificationService", "NotificationService --> NotificationRecipientRepository"],
    req="mark notification read",
    svc_call="markRead(recipientId)",
    repo_call="set read_at",
)

add_feature(
    title="Publish Blog Post",
    ui="WebApp",
    actor="Admin",
    ctrl="BlogPostController",
    svc="BlogPostService",
    repo="BlogPostRepository",
    classes=[
        {"name": "BlogPostController", "stereotype": "controller", "attrs": ["-blogPostService: BlogPostService"],
         "methods": ["create", "findAll", "findById", "update", "publish", "archive"]},
        {"name": "BlogPostService", "stereotype": "service", "methods": ["create", "update", "publish", "archive", "findAll"]},
        {"name": "BlogPostRepository", "stereotype": "repository", "methods": ["save", "findById", "findAll"]},
    ],
    relations=["BlogPostController --> BlogPostService", "BlogPostService --> BlogPostRepository"],
    req="publish blog post",
    svc_call="publish(id)",
    repo_call="status -> PUBLISHED",
)

add_feature(
    title="Tour Closing Complete",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="TourClosingController",
    svc="TourClosingService",
    repo="TourClosingChecklistRepository",
    classes=[
        {"name": "TourClosingController", "stereotype": "controller",
         "attrs": ["-tourClosingService: TourClosingService", "-operationPlanActorResolver: OperationPlanActorResolver"],
         "methods": ["getChecklist", "readyCheck", "confirmFinalAttendance", "confirmHandover", "returnDevices", "inspectDevices", "refreshIncidents", "completeTour", "generateReport", "exportReport", "approveReport", "rejectReport", "submitFeedback"]},
        {"name": "TourClosingService", "stereotype": "service", "methods": ["getChecklist", "readyCheck", "completeTour", "generateReport", "approveReport"]},
        {"name": "TourClosingChecklistRepository", "stereotype": "repository", "methods": ["findByPlanId", "save"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["save"]},
    ],
    relations=["TourClosingController --> TourClosingService", "TourClosingService --> TourClosingChecklistRepository", "TourClosingService --> OperationPlanRepository"],
    req="complete tour closing checklist",
    svc_call="completeTour(planId)",
    repo_call="finalize checklist + close plan",
)

# ---------------------------------------------------------------------------
# Extended features (71+) — gaps vs full codebase surface
# ---------------------------------------------------------------------------

add_feature(
    title="AI Chat Query",
    ui="WebApp",
    actor="User",
    ctrl="AiQueryController",
    svc="AiAssistantService",
    repo="AiConversationRepository",
    classes=[
        {"name": "AiQueryController", "stereotype": "controller",
         "attrs": ["-aiAssistantService: AiAssistantService"],
         "methods": ["query(AiQueryRequest): ApiResponse<AiQueryResponse>"]},
        {"name": "AiConversationController", "stereotype": "controller",
         "methods": ["streamMessage(...)", "listConversations", "getConversation"]},
        {"name": "AiAssistantService", "stereotype": "service",
         "methods": ["query(request, actor)", "stream(request, actor)"]},
        {"name": "AiConversationRepository", "stereotype": "repository", "methods": ["save", "findById", "findByAccount"]},
        {"name": "OpenAiClient", "stereotype": "integration", "methods": ["chatCompletion", "embed"]},
    ],
    relations=[
        "AiQueryController --> AiAssistantService",
        "AiConversationController --> AiAssistantService",
        "AiAssistantService --> AiConversationRepository",
        "AiAssistantService --> OpenAiClient",
    ],
    req="ask AI assistant a question",
    svc_call="query(request, actor)",
    repo_call="save conversation + messages",
)

add_feature(
    title="Manage AI Knowledge Base",
    ui="WebApp",
    actor="Admin",
    ctrl="AiChatbotAdminController",
    svc="AiKnowledgeService",
    repo="AiKnowledgeChunkRepository",
    classes=[
        {"name": "AiChatbotAdminController", "stereotype": "controller",
         "methods": ["listChunks", "createChunk", "updateChunk", "reindexEmbeddings"]},
        {"name": "AiKnowledgeService", "stereotype": "service",
         "methods": ["upsertChunk", "reindex", "searchSimilar"]},
        {"name": "AiKnowledgeChunkRepository", "stereotype": "repository", "methods": ["save", "findAll", "findByEnabled"]},
    ],
    relations=["AiChatbotAdminController --> AiKnowledgeService", "AiKnowledgeService --> AiKnowledgeChunkRepository"],
    req="upsert FAQ / knowledge chunk",
    svc_call="upsertChunk(request, admin)",
    repo_call="save AiKnowledgeChunk + embedding",
)

add_feature(
    title="View Analytics Dashboard",
    ui="WebApp",
    actor="Manager",
    ctrl="AnalyticsController",
    svc="AnalyticsService",
    repo="AnalyticsQueryRepository",
    classes=[
        {"name": "AnalyticsController", "stereotype": "controller",
         "methods": ["overview", "monthlyRevenue", "tourStatus", "feedback", "tourManagerDailyOps"]},
        {"name": "AnalyticsService", "stereotype": "service",
         "methods": ["overview(range)", "monthlyRevenue", "tourStatus", "feedbackSummary", "dailyOps"]},
        {"name": "AnalyticsQueryRepository", "stereotype": "repository", "methods": ["aggregateRevenue", "countToursByStatus"]},
    ],
    relations=["AnalyticsController --> AnalyticsService", "AnalyticsService --> AnalyticsQueryRepository"],
    req="open analytics dashboard",
    svc_call="overview(dateRange)",
    repo_call="aggregate booking/contract/ops metrics",
)

add_feature(
    title="Publish Tour Package",
    ui="WebApp",
    actor="Admin",
    ctrl="TourPackageController",
    svc="TourPackageService",
    repo="TourPackageRepository",
    classes=[
        {"name": "TourPackageController", "stereotype": "controller",
         "methods": ["create", "update", "publish", "unpublish", "addItineraryItem", "uploadImage"]},
        {"name": "TourPackageService", "stereotype": "interface", "kind": "interface",
         "methods": ["create", "update", "publish", "unpublish"]},
        {"name": "TourPackageServiceImpl", "stereotype": "service", "methods": ["create", "update", "publish"]},
        {"name": "TourPackageRepository", "stereotype": "repository", "methods": ["save", "findById"]},
        {"name": "PublicTourPackageController", "stereotype": "controller", "methods": ["search", "getBySlug"]},
    ],
    relations=[
        "TourPackageController --> TourPackageService",
        "TourPackageServiceImpl ..|> TourPackageService",
        "TourPackageServiceImpl --> TourPackageRepository",
        "PublicTourPackageController --> TourPackageService",
    ],
    req="publish tour package to catalog",
    svc_call="publish(packageId, actor)",
    repo_call="status -> PUBLISHED",
)

add_feature(
    title="Manage Destination",
    ui="WebApp",
    actor="Admin",
    ctrl="DestinationController",
    svc="DestinationService",
    repo="DestinationRepository",
    classes=[
        {"name": "DestinationController", "stereotype": "controller", "methods": ["create", "update", "activate", "deactivate", "findAll"]},
        {"name": "DestinationService", "stereotype": "interface", "kind": "interface", "methods": ["create", "update", "activate"]},
        {"name": "DestinationServiceImpl", "stereotype": "service", "methods": ["create", "update", "activate"]},
        {"name": "DestinationRepository", "stereotype": "repository", "methods": ["save", "findById", "findAll"]},
    ],
    relations=["DestinationController --> DestinationService", "DestinationServiceImpl ..|> DestinationService", "DestinationServiceImpl --> DestinationRepository"],
    req="create or activate destination",
    svc_call="create(request) / activate(id)",
    repo_call="save Destination",
)

add_feature(
    title="Manage Activity Template",
    ui="WebApp",
    actor="Admin",
    ctrl="ActivityController",
    svc="ActivityService",
    repo="ActivityTemplateRepository",
    classes=[
        {"name": "ActivityController", "stereotype": "controller", "methods": ["create", "update", "activate", "findAll"]},
        {"name": "ActivityService", "stereotype": "interface", "kind": "interface", "methods": ["create", "update", "activate"]},
        {"name": "ActivityServiceImpl", "stereotype": "service", "methods": ["create", "update", "activate"]},
        {"name": "ActivityTemplateRepository", "stereotype": "repository", "methods": ["save", "findByDestination"]},
    ],
    relations=["ActivityController --> ActivityService", "ActivityServiceImpl ..|> ActivityService", "ActivityServiceImpl --> ActivityTemplateRepository"],
    req="create activity template for destination",
    svc_call="create(request)",
    repo_call="save ActivityTemplate",
)

add_feature(
    title="Offline Field Sync",
    ui="MobileApp",
    actor="Guide",
    ctrl="OfflineSyncController",
    svc="OfflineSyncService",
    repo="AttendanceRecordRepository",
    classes=[
        {"name": "OfflineSyncController", "stereotype": "controller",
         "methods": ["syncOffline(OfflineSyncRequest): ApiResponse<OfflineSyncResponse>"]},
        {"name": "OfflineSyncService", "stereotype": "service",
         "methods": ["sync(batch, actor)", "applyAttendanceEvents", "applyIncidentEvents"]},
        {"name": "AttendanceRecordRepository", "stereotype": "repository", "methods": ["saveAll"]},
        {"name": "FaceVectorController", "stereotype": "controller", "methods": ["listOfflineTemplates"]},
    ],
    relations=["OfflineSyncController --> OfflineSyncService", "OfflineSyncService --> AttendanceRecordRepository"],
    req="upload offline attendance / field batch",
    svc_call="sync(batch, actor)",
    repo_call="upsert offline events idempotently",
)

add_feature(
    title="Tour Closing Confirm Handover",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="TourClosingController",
    svc="TourClosingService",
    repo="TourClosingChecklistRepository",
    classes=[
        {"name": "TourClosingController", "stereotype": "controller",
         "methods": ["confirmHandover", "returnDevices", "generateReport", "approveReport", "submitFeedback"]},
        {"name": "TourClosingService", "stereotype": "service",
         "methods": ["confirmHandover", "returnDevices", "generateReport", "approveReport"]},
        {"name": "TourClosingChecklistRepository", "stereotype": "repository", "methods": ["findByPlanId", "save"]},
    ],
    relations=["TourClosingController --> TourClosingService", "TourClosingService --> TourClosingChecklistRepository"],
    req="confirm student handover at closing",
    svc_call="confirmHandover(planId, request, actor)",
    repo_call="update checklist handover gate",
)

add_feature(
    title="Acknowledge Tracking Alert",
    ui="WebApp",
    actor="Ops Lead",
    ctrl="TrackingAlertController",
    svc="TrackingAlertService",
    repo="TrackingAlertRepository",
    classes=[
        {"name": "TrackingAlertController", "stereotype": "controller",
         "methods": ["listAlerts", "acknowledgeAlert", "resolveAlert"]},
        {"name": "TrackingAlertService", "stereotype": "service",
         "methods": ["acknowledge", "resolve", "listOpen"]},
        {"name": "TrackingAlertRepository", "stereotype": "repository", "methods": ["findById", "save", "findOpenByPlan"]},
    ],
    relations=["TrackingAlertController --> TrackingAlertService", "TrackingAlertService --> TrackingAlertRepository"],
    req="acknowledge open tracking alert",
    svc_call="acknowledge(alertId, actor)",
    repo_call="status ACKNOWLEDGED + actor",
)

add_feature(
    title="Send Field SOS",
    ui="MobileApp",
    actor="Guide",
    ctrl="TrackingIncidentController",
    svc="TrackingIncidentService",
    repo="IncidentReportRepository",
    classes=[
        {"name": "TrackingIncidentController", "stereotype": "controller",
         "methods": ["sendSos(SosRequest): ApiResponse<IncidentResponse>"]},
        {"name": "TrackingIncidentService", "stereotype": "service",
         "methods": ["sendSos(request, actor)", "attachTrackerSnapshot"]},
        {"name": "IncidentReportRepository", "stereotype": "repository", "methods": ["save"]},
        {"name": "NotificationService", "stereotype": "service", "methods": ["notifyOpsEscalation"]},
    ],
    relations=[
        "TrackingIncidentController --> TrackingIncidentService",
        "TrackingIncidentService --> IncidentReportRepository",
        "TrackingIncidentService --> NotificationService",
    ],
    req="press SOS on field app",
    svc_call="sendSos(request, actor)",
    repo_call="create SOS incident + snapshot",
)

add_feature(
    title="Create Staff Account",
    ui="WebApp",
    actor="Admin",
    ctrl="AccountAdminController",
    svc="AccountAdminService",
    repo="AccountRepository",
    classes=[
        {"name": "AccountAdminController", "stereotype": "controller",
         "methods": ["createStaffAccount", "lockAccount", "unlockAccount", "changeRole"]},
        {"name": "AccountAdminService", "stereotype": "service",
         "methods": ["createStaff", "lock", "changeRole"]},
        {"name": "AccountRepository", "stereotype": "repository", "methods": ["save", "findByEmail"]},
        {"name": "RoleRepository", "stereotype": "repository", "methods": ["findByCode"]},
    ],
    relations=["AccountAdminController --> AccountAdminService", "AccountAdminService --> AccountRepository", "AccountAdminService --> RoleRepository"],
    req="provision staff account with role",
    svc_call="createStaff(request, admin)",
    repo_call="insert Account + AccountRole",
)

add_feature(
    title="Update Role Permissions",
    ui="WebApp",
    actor="Admin",
    ctrl="AdminManagementController",
    svc="AdminManagementService",
    repo="RoleRepository",
    classes=[
        {"name": "AdminManagementController", "stereotype": "controller",
         "methods": ["updateRolePermissions", "updateSystemPolicy", "updateRetentionPolicy", "revokeSession"]},
        {"name": "AdminManagementService", "stereotype": "service",
         "methods": ["updateRolePermissions", "updateSystemPolicy", "revokeSession"]},
        {"name": "RoleRepository", "stereotype": "repository", "methods": ["findById", "save"]},
        {"name": "SystemPolicyRepository", "stereotype": "repository", "methods": ["save"]},
    ],
    relations=["AdminManagementController --> AdminManagementService", "AdminManagementService --> RoleRepository"],
    req="edit RBAC permissions JSON for role",
    svc_call="updateRolePermissions(roleId, permissions, admin)",
    repo_call="save Role.permissions",
)

add_feature(
    title="Parent Current Tour Dashboard",
    ui="MobileApp",
    actor="Parent",
    ctrl="ParentChildController",
    svc="ParentTourDashboardService",
    repo="ParentLinkRepository",
    classes=[
        {"name": "ParentChildController", "stereotype": "controller",
         "methods": ["getCurrentTour", "getTourHistory", "getApprovedMedia", "submitTripConsents", "linkChildByFace", "authorizeFaceAttendance"]},
        {"name": "ParentTourDashboardService", "stereotype": "service",
         "methods": ["currentTour(parentId)", "tourHistory", "approvedMedia"]},
        {"name": "ParentLinkRepository", "stereotype": "repository", "methods": ["findByParentProfile"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findActiveForStudent"]},
    ],
    relations=[
        "ParentChildController --> ParentTourDashboardService",
        "ParentTourDashboardService --> ParentLinkRepository",
        "ParentTourDashboardService --> OperationPlanRepository",
    ],
    req="open parent current tour screen",
    svc_call="currentTour(parentProfileId)",
    repo_call="resolve linked children + active plan",
)

add_feature(
    title="Verify Operation Plan Insurance",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="OperationPlanInsuranceController",
    svc="OperationPlanInsuranceService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanInsuranceController", "stereotype": "controller",
         "methods": ["upload", "verify", "getInsurance"]},
        {"name": "OperationPlanInsuranceService", "stereotype": "interface", "kind": "interface",
         "methods": ["upload", "verify"]},
        {"name": "OperationPlanInsuranceServiceImpl", "stereotype": "service", "methods": ["upload", "verify"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=[
        "OperationPlanInsuranceController --> OperationPlanInsuranceService",
        "OperationPlanInsuranceServiceImpl ..|> OperationPlanInsuranceService",
        "OperationPlanInsuranceServiceImpl --> OperationPlanRepository",
    ],
    req="verify uploaded insurance document",
    svc_call="verify(planId, actor)",
    repo_call="mark insuranceVerifiedAt",
)

add_feature(
    title="Lock Operation Plan Roster",
    ui="WebApp",
    actor="Ops Lead",
    ctrl="OperationPlanController",
    svc="OperationPlanService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller",
         "methods": ["lockRoster(UUID id, LockRosterRequest): ResponseEntity<ApiResponse<?>>"]},
        {"name": "OperationPlanService", "stereotype": "interface", "kind": "interface",
         "methods": ["lockRoster(planId, actor, request)"]},
        {"name": "OperationPlanServiceImpl", "stereotype": "service", "methods": ["lockRoster"]},
        {"name": "OperationPlanStateMachine", "stereotype": "component", "methods": ["recordRosterLock"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=[
        "OperationPlanController --> OperationPlanService",
        "OperationPlanServiceImpl ..|> OperationPlanService",
        "OperationPlanServiceImpl --> OperationPlanRepository",
        "OperationPlanServiceImpl --> OperationPlanStateMachine",
    ],
    req="lock roster after school confirmation",
    svc_call="lockRoster(planId, actor, request)",
    repo_call="set rosterLockedAt (+ phone attestation if needed)",
)

add_feature(
    title="Register GPS Tracking Device",
    ui="WebApp",
    actor="Admin",
    ctrl="TrackerController",
    svc="TrackerService",
    repo="GpsDeviceRepository",
    classes=[
        {"name": "TrackerController", "stereotype": "controller", "methods": ["register", "findAll", "activate", "deactivate"]},
        {"name": "TrackingDeviceAdminController", "stereotype": "controller", "methods": ["registerDevice", "revokeCredential"]},
        {"name": "TrackerService", "stereotype": "interface", "kind": "interface", "methods": ["register", "activate"]},
        {"name": "TrackerServiceImpl", "stereotype": "service", "methods": ["register", "activate"]},
        {"name": "GpsDeviceRepository", "stereotype": "repository", "methods": ["save", "findByImei"]},
        {"name": "DeviceRegistryService", "stereotype": "service", "methods": ["provisionCredential"]},
    ],
    relations=[
        "TrackerController --> TrackerService",
        "TrackerServiceImpl ..|> TrackerService",
        "TrackerServiceImpl --> GpsDeviceRepository",
        "TrackingDeviceAdminController --> DeviceRegistryService",
    ],
    req="register GPS device into inventory",
    svc_call="register(request, admin)",
    repo_call="insert GpsDevice + credential",
)

add_feature(
    title="Manage Transport Provider",
    ui="WebApp",
    actor="Admin",
    ctrl="TransportProviderController",
    svc="TransportProviderService",
    repo="TransportProviderRepository",
    classes=[
        {"name": "TransportProviderController", "stereotype": "controller", "methods": ["create", "update", "activate", "findAll"]},
        {"name": "TransportProviderService", "stereotype": "interface", "kind": "interface", "methods": ["create", "update", "activate"]},
        {"name": "TransportProviderServiceImpl", "stereotype": "service", "methods": ["create", "update", "activate"]},
        {"name": "TransportProviderRepository", "stereotype": "repository", "methods": ["save", "findAll"]},
    ],
    relations=["TransportProviderController --> TransportProviderService", "TransportProviderServiceImpl ..|> TransportProviderService", "TransportProviderServiceImpl --> TransportProviderRepository"],
    req="create transport provider",
    svc_call="create(request)",
    repo_call="save TransportProvider",
)

add_feature(
    title="Manage Vehicle Fleet",
    ui="WebApp",
    actor="Admin",
    ctrl="VehicleController",
    svc="VehicleService",
    repo="VehicleRepository",
    classes=[
        {"name": "VehicleController", "stereotype": "controller", "methods": ["create", "update", "activate", "findAll"]},
        {"name": "VehicleService", "stereotype": "interface", "kind": "interface", "methods": ["create", "update", "activate"]},
        {"name": "VehicleServiceImpl", "stereotype": "service", "methods": ["create", "update", "activate"]},
        {"name": "VehicleRepository", "stereotype": "repository", "methods": ["save", "findByProvider"]},
    ],
    relations=["VehicleController --> VehicleService", "VehicleServiceImpl ..|> VehicleService", "VehicleServiceImpl --> VehicleRepository"],
    req="register vehicle under provider",
    svc_call="create(request)",
    repo_call="save Vehicle",
)

add_feature(
    title="Register Tour Guide",
    ui="WebApp",
    actor="Admin",
    ctrl="TourGuideController",
    svc="TourGuideService",
    repo="UserProfileRepository",
    classes=[
        {"name": "TourGuideController", "stereotype": "controller", "methods": ["register", "quickAdd", "activate", "deactivate", "findAll"]},
        {"name": "TourGuideService", "stereotype": "interface", "kind": "interface", "methods": ["register", "quickAdd", "activate"]},
        {"name": "TourGuideServiceImpl", "stereotype": "service", "methods": ["register", "quickAdd", "activate"]},
        {"name": "UserProfileRepository", "stereotype": "repository", "methods": ["save", "findByGuideCode"]},
    ],
    relations=["TourGuideController --> TourGuideService", "TourGuideServiceImpl ..|> TourGuideService", "TourGuideServiceImpl --> UserProfileRepository"],
    req="register tour guide profile",
    svc_call="register(request, admin)",
    repo_call="save TOUR_GUIDE user_profile",
)

add_feature(
    title="Manage Managed School",
    ui="WebApp",
    actor="Admin",
    ctrl="ManagedSchoolController",
    svc="ManagedSchoolService",
    repo="SchoolRepository",
    classes=[
        {"name": "ManagedSchoolController", "stereotype": "controller", "methods": ["create", "update", "search", "findById"]},
        {"name": "ManagedSchoolService", "stereotype": "service", "methods": ["create", "update", "search"]},
        {"name": "SchoolRepository", "stereotype": "repository", "methods": ["save", "findById", "search"]},
    ],
    relations=["ManagedSchoolController --> ManagedSchoolService", "ManagedSchoolService --> SchoolRepository"],
    req="create managed school master record",
    svc_call="create(request, admin)",
    repo_call="save School",
)

add_feature(
    title="Confirm Contract Amounts",
    ui="WebApp",
    actor="Sales Staff",
    ctrl="ContractController",
    svc="ContractService",
    repo="ContractRepository",
    classes=[
        {"name": "ContractController", "stereotype": "controller", "methods": ["confirmAmounts", "submitReview", "export", "updateClauses", "listRevenue"]},
        {"name": "ContractService", "stereotype": "interface", "kind": "interface", "methods": ["confirmAmounts", "submitReview", "export"]},
        {"name": "ContractServiceImpl", "stereotype": "service", "methods": ["confirmAmounts", "submitReview"]},
        {"name": "ContractRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["ContractController --> ContractService", "ContractServiceImpl ..|> ContractService", "ContractServiceImpl --> ContractRepository"],
    req="confirm OCR/proposal commercial amounts",
    svc_call="confirmAmounts(id, amounts, actor)",
    repo_call="set confirmed_* + amountsConfirmedAt",
)

add_feature(
    title="Submit Contract for Review",
    ui="WebApp",
    actor="Sales Staff",
    ctrl="ContractController",
    svc="ContractService",
    repo="ContractRepository",
    classes=[
        {"name": "ContractController", "stereotype": "controller", "methods": ["submitReview"]},
        {"name": "ContractService", "stereotype": "interface", "kind": "interface", "methods": ["submitReview"]},
        {"name": "ContractServiceImpl", "stereotype": "service", "methods": ["submitReview"]},
        {"name": "ContractRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["ContractController --> ContractService", "ContractServiceImpl ..|> ContractService", "ContractServiceImpl --> ContractRepository"],
    req="submit signed contract for TM review",
    svc_call="submitReview(id, actor)",
    repo_call="status -> IN_REVIEW",
)

add_feature(
    title="Record School Booking Rejection",
    ui="WebApp",
    actor="School Representative",
    ctrl="BookingController",
    svc="BookingService",
    repo="BookingRepository",
    classes=[
        {"name": "BookingController", "stereotype": "controller", "methods": ["recordRejection"]},
        {"name": "BookingService", "stereotype": "interface", "kind": "interface", "methods": ["recordRejection"]},
        {"name": "BookingServiceImpl", "stereotype": "service", "methods": ["recordRejection"]},
        {"name": "BookingStateMachine", "stereotype": "component", "methods": ["transition"]},
        {"name": "BookingRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["BookingController --> BookingService", "BookingServiceImpl ..|> BookingService", "BookingServiceImpl --> BookingStateMachine", "BookingServiceImpl --> BookingRepository"],
    req="school records rejection of booking/proposal",
    svc_call="recordRejection(id, request, actor)",
    repo_call="status REJECTED + history",
)

add_feature(
    title="Record Staff Authorization",
    ui="WebApp",
    actor="Ops Lead",
    ctrl="AuthorizationRecordController",
    svc="AuthorizationRecordService",
    repo="AuthorizationRecordRepository",
    classes=[
        {"name": "AuthorizationRecordController", "stereotype": "controller", "methods": ["recordByStaff", "recordBySchool", "listByPlan"]},
        {"name": "AuthorizationRecordService", "stereotype": "service", "methods": ["recordByStaff", "recordBySchool"]},
        {"name": "AuthorizationRecordRepository", "stereotype": "repository", "methods": ["save", "findByPlanAndStudent"]},
    ],
    relations=["AuthorizationRecordController --> AuthorizationRecordService", "AuthorizationRecordService --> AuthorizationRecordRepository"],
    req="staff records paper/phone authorization for student scope",
    svc_call="recordByStaff(request, actor)",
    repo_call="insert AuthorizationRecord GRANTED/DENIED",
)

add_feature(
    title="Parent Submit Trip Consents",
    ui="MobileApp",
    actor="Parent",
    ctrl="ParentChildController",
    svc="ParentConsentService",
    repo="AuthorizationRecordRepository",
    classes=[
        {"name": "ParentChildController", "stereotype": "controller", "methods": ["submitTripConsents", "authorizeFaceAttendance"]},
        {"name": "ParentConsentService", "stereotype": "service", "methods": ["submitTripConsents", "authorizeFaceAttendance"]},
        {"name": "AuthorizationRecordRepository", "stereotype": "repository", "methods": ["save"]},
        {"name": "ParentLinkRepository", "stereotype": "repository", "methods": ["findByParentAndStudent"]},
    ],
    relations=["ParentChildController --> ParentConsentService", "ParentConsentService --> AuthorizationRecordRepository", "ParentConsentService --> ParentLinkRepository"],
    req="parent submits trip consent scopes in-app",
    svc_call="submitTripConsents(request, parent)",
    repo_call="upsert AuthorizationRecord scopes",
)

add_feature(
    title="Link Child By Face",
    ui="MobileApp",
    actor="Parent",
    ctrl="ParentChildController",
    svc="ParentChildLinkService",
    repo="ParentLinkRepository",
    classes=[
        {"name": "ParentChildController", "stereotype": "controller", "methods": ["linkChildByFace"]},
        {"name": "ParentChildLinkService", "stereotype": "service", "methods": ["linkChildByFace"]},
        {"name": "InsightFaceClient", "stereotype": "integration", "methods": ["match"]},
        {"name": "ParentLinkRepository", "stereotype": "repository", "methods": ["save"]},
        {"name": "FaceEmbeddingRepository", "stereotype": "repository", "methods": ["findByStudent"]},
    ],
    relations=["ParentChildController --> ParentChildLinkService", "ParentChildLinkService --> InsightFaceClient", "ParentChildLinkService --> ParentLinkRepository"],
    req="link child using face match",
    svc_call="linkChildByFace(request, parent)",
    repo_call="create ParentLink after face match",
)

add_feature(
    title="Tour Closing Return Devices",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="TourClosingController",
    svc="TourClosingService",
    repo="TourClosingChecklistRepository",
    classes=[
        {"name": "TourClosingController", "stereotype": "controller", "methods": ["returnDevices", "inspectDevices"]},
        {"name": "TourClosingService", "stereotype": "service", "methods": ["returnDevices", "inspectDevices"]},
        {"name": "TourClosingChecklistRepository", "stereotype": "repository", "methods": ["findByPlanId", "save"]},
        {"name": "TrackerAssignmentService", "stereotype": "service", "methods": ["releaseDevices"]},
    ],
    relations=["TourClosingController --> TourClosingService", "TourClosingService --> TourClosingChecklistRepository", "TourClosingService --> TrackerAssignmentService"],
    req="return GPS devices at tour closing",
    svc_call="returnDevices(planId, request, actor)",
    repo_call="checklist devicesReturned + release assignments",
)

add_feature(
    title="Tour Closing Generate Report",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="TourClosingController",
    svc="TourClosingService",
    repo="TourClosingChecklistRepository",
    classes=[
        {"name": "TourClosingController", "stereotype": "controller", "methods": ["generateReport", "approveReport", "rejectReport", "exportReport"]},
        {"name": "TourClosingService", "stereotype": "service", "methods": ["generateReport", "approveReport", "rejectReport"]},
        {"name": "TourClosingChecklistRepository", "stereotype": "repository", "methods": ["findByPlanId", "save"]},
        {"name": "DocumentStorageService", "stereotype": "integration", "methods": ["putObject"]},
    ],
    relations=["TourClosingController --> TourClosingService", "TourClosingService --> TourClosingChecklistRepository", "TourClosingService --> DocumentStorageService"],
    req="generate tour closing report",
    svc_call="generateReport(planId, actor)",
    repo_call="persist report document metadata",
)

add_feature(
    title="Tour Closing Submit Feedback",
    ui="WebApp",
    actor="School Representative",
    ctrl="TourClosingController",
    svc="TourClosingService",
    repo="TourClosingChecklistRepository",
    classes=[
        {"name": "TourClosingController", "stereotype": "controller", "methods": ["submitFeedback"]},
        {"name": "TourClosingService", "stereotype": "service", "methods": ["submitFeedback"]},
        {"name": "TourClosingChecklistRepository", "stereotype": "repository", "methods": ["findByPlanId", "save"]},
    ],
    relations=["TourClosingController --> TourClosingService", "TourClosingService --> TourClosingChecklistRepository"],
    req="submit post-tour feedback",
    svc_call="submitFeedback(planId, request, actor)",
    repo_call="store feedback on checklist",
)

add_feature(
    title="Complete Attendance Checkpoint",
    ui="MobileApp",
    actor="Guide",
    ctrl="AttendanceSessionController",
    svc="AttendanceSessionService",
    repo="OperationCheckpointRepository",
    classes=[
        {"name": "AttendanceSessionController", "stereotype": "controller", "methods": ["completeCheckpoint", "updatePreTripChecklist"]},
        {"name": "AttendanceSessionService", "stereotype": "service", "methods": ["completeCheckpoint", "updatePreTripChecklist"]},
        {"name": "OperationCheckpointRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["AttendanceSessionController --> AttendanceSessionService", "AttendanceSessionService --> OperationCheckpointRepository"],
    req="mark itinerary checkpoint completed",
    svc_call="completeCheckpoint(checkpointId, actor)",
    repo_call="checkpoint status COMPLETED",
)

add_feature(
    title="Update Pre Trip Checklist",
    ui="MobileApp",
    actor="Guide",
    ctrl="AttendanceSessionController",
    svc="AttendanceSessionService",
    repo="OperationVehicleRepository",
    classes=[
        {"name": "AttendanceSessionController", "stereotype": "controller", "methods": ["updatePreTripChecklist"]},
        {"name": "AttendanceSessionService", "stereotype": "service", "methods": ["updatePreTripChecklist"]},
        {"name": "OperationVehicleRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["AttendanceSessionController --> AttendanceSessionService", "AttendanceSessionService --> OperationVehicleRepository"],
    req="update pre-trip vehicle checklist",
    svc_call="updatePreTripChecklist(vehicleId, items, actor)",
    repo_call="persist checklist JSON",
)

add_feature(
    title="Like Tour Media",
    ui="MobileApp",
    actor="Parent",
    ctrl="TourMediaController",
    svc="TourMediaService",
    repo="TourMediaRepository",
    classes=[
        {"name": "TourMediaController", "stereotype": "controller", "methods": ["toggleLike", "addComment", "hideByPolicy"]},
        {"name": "TourMediaService", "stereotype": "service", "methods": ["toggleLike", "addComment", "hideByPolicy"]},
        {"name": "TourMediaRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["TourMediaController --> TourMediaService", "TourMediaService --> TourMediaRepository"],
    req="like an approved tour media item",
    svc_call="toggleLike(mediaId, actor)",
    repo_call="upsert like edge / count",
)

add_feature(
    title="Get Livestream Replay",
    ui="MobileApp",
    actor="Parent",
    ctrl="LivestreamController",
    svc="LivestreamService",
    repo="LivestreamSessionRepository",
    classes=[
        {"name": "LivestreamController", "stereotype": "controller", "methods": ["getReplaySessions", "getReplayPresignedUrl"]},
        {"name": "ParentLivestreamController", "stereotype": "controller", "methods": ["listActiveForParent"]},
        {"name": "LivestreamService", "stereotype": "service", "methods": ["listReplays", "presignReplay"]},
        {"name": "LivestreamSessionRepository", "stereotype": "repository", "methods": ["findReplaysByPlan"]},
        {"name": "S3StorageClient", "stereotype": "integration", "methods": ["presignGet"]},
    ],
    relations=["LivestreamController --> LivestreamService", "LivestreamService --> LivestreamSessionRepository", "LivestreamService --> S3StorageClient"],
    req="open livestream replay URL",
    svc_call="presignReplay(sessionId, actor)",
    repo_call="load recording metadata + S3 key",
)

add_feature(
    title="Search Students And Media",
    ui="WebApp",
    actor="Ops Lead",
    ctrl="SearchController",
    svc="SearchService",
    repo="ElasticsearchClient",
    classes=[
        {"name": "SearchController", "stereotype": "controller", "methods": ["searchStudents", "searchMedia"]},
        {"name": "SearchService", "stereotype": "service", "methods": ["searchStudents", "searchMedia"]},
        {"name": "ElasticsearchClient", "stereotype": "integration", "methods": ["search"]},
    ],
    relations=["SearchController --> SearchService", "SearchService --> ElasticsearchClient"],
    req="search students or tour media",
    svc_call="searchStudents(q) / searchMedia(q)",
    repo_call="Elasticsearch query",
)

add_feature(
    title="Register Notification Device Token",
    ui="MobileApp",
    actor="User",
    ctrl="NotificationController",
    svc="NotificationService",
    repo="DeviceTokenRepository",
    classes=[
        {"name": "NotificationController", "stereotype": "controller", "methods": ["registerDeviceToken", "stream", "unreadCount"]},
        {"name": "NotificationService", "stereotype": "service", "methods": ["registerDeviceToken", "openSseStream"]},
        {"name": "DeviceTokenRepository", "stereotype": "repository", "methods": ["save", "findByAccount"]},
        {"name": "FcmClient", "stereotype": "integration", "methods": ["send"]},
    ],
    relations=["NotificationController --> NotificationService", "NotificationService --> DeviceTokenRepository", "NotificationService --> FcmClient"],
    req="register FCM/APNs device token",
    svc_call="registerDeviceToken(request, actor)",
    repo_call="upsert DeviceToken",
)

add_feature(
    title="View Public Blog Post",
    ui="WebApp",
    actor="Guest",
    ctrl="PublicBlogController",
    svc="BlogPostService",
    repo="BlogPostRepository",
    classes=[
        {"name": "PublicBlogController", "stereotype": "controller", "methods": ["listPublished", "getBySlug"]},
        {"name": "BlogInteractionController", "stereotype": "controller", "methods": ["like", "comment"]},
        {"name": "BlogPostService", "stereotype": "interface", "kind": "interface", "methods": ["listPublished", "getBySlug"]},
        {"name": "BlogPostServiceImpl", "stereotype": "service", "methods": ["listPublished", "getBySlug"]},
        {"name": "BlogPostRepository", "stereotype": "repository", "methods": ["findBySlug", "findPublished"]},
    ],
    relations=["PublicBlogController --> BlogPostService", "BlogPostServiceImpl ..|> BlogPostService", "BlogPostServiceImpl --> BlogPostRepository"],
    req="open public blog by slug",
    svc_call="getBySlug(slug)",
    repo_call="find PUBLISHED post",
)

add_feature(
    title="Configure Contact Site",
    ui="WebApp",
    actor="Admin",
    ctrl="AdminContactConfigController",
    svc="ContactConfigService",
    repo="SystemPolicyRepository",
    classes=[
        {"name": "AdminContactConfigController", "stereotype": "controller", "methods": ["getConfig", "updateConfig"]},
        {"name": "PublicContactController", "stereotype": "controller", "methods": ["getPublicConfig", "submitInquiry"]},
        {"name": "ContactConfigService", "stereotype": "service", "methods": ["get", "update", "submitInquiry"]},
        {"name": "SystemPolicyRepository", "stereotype": "repository", "methods": ["findByKey", "save"]},
    ],
    relations=["AdminContactConfigController --> ContactConfigService", "PublicContactController --> ContactConfigService", "ContactConfigService --> SystemPolicyRepository"],
    req="update public contact page config",
    svc_call="update(config, admin)",
    repo_call="save contact system policy",
)

add_feature(
    title="Get App Distribution Config",
    ui="MobileApp",
    actor="Guest",
    ctrl="PublicAppDistributionController",
    svc="AppDistributionService",
    repo="SystemPolicyRepository",
    classes=[
        {"name": "PublicAppDistributionController", "stereotype": "controller", "methods": ["getConfiguration"]},
        {"name": "AppDistributionService", "stereotype": "service", "methods": ["getConfiguration"]},
        {"name": "SystemPolicyRepository", "stereotype": "repository", "methods": ["findByKey"]},
    ],
    relations=["PublicAppDistributionController --> AppDistributionService", "AppDistributionService --> SystemPolicyRepository"],
    req="fetch Android/iOS download links",
    svc_call="getConfiguration()",
    repo_call="read app-distribution policy",
)

add_feature(
    title="Parent Invitation Expiry Job",
    ui="WebApp",
    actor="Scheduler",
    ctrl="InvitationExpiryJob",
    svc="ParentInvitationService",
    repo="ParentInvitationRepository",
    classes=[
        {"name": "InvitationExpiryJob", "stereotype": "scheduler", "methods": ["run()"]},
        {"name": "ParentInvitationService", "stereotype": "service", "methods": ["expireOverdue()"]},
        {"name": "ParentInvitationRepository", "stereotype": "repository", "methods": ["findExpiredPending", "saveAll"]},
    ],
    relations=["InvitationExpiryJob --> ParentInvitationService", "ParentInvitationService --> ParentInvitationRepository"],
    req="cron expire overdue parent invitations",
    svc_call="expireOverdue()",
    repo_call="PENDING -> EXPIRED",
)

add_feature(
    title="Face Enrollment Reminder Job",
    ui="WebApp",
    actor="Scheduler",
    ctrl="FaceEnrollmentReminderJob",
    svc="FaceEnrollmentReminderService",
    repo="AuthorizationRecordRepository",
    classes=[
        {"name": "FaceEnrollmentReminderJob", "stereotype": "scheduler", "methods": ["run()"]},
        {"name": "FaceEnrollmentReminderService", "stereotype": "service", "methods": ["remindMissingEnrollments()"]},
        {"name": "NotificationService", "stereotype": "service", "methods": ["notifyParents"]},
        {"name": "AuthorizationRecordRepository", "stereotype": "repository", "methods": ["findGrantedWithoutEmbedding"]},
    ],
    relations=["FaceEnrollmentReminderJob --> FaceEnrollmentReminderService", "FaceEnrollmentReminderService --> AuthorizationRecordRepository", "FaceEnrollmentReminderService --> NotificationService"],
    req="cron remind parents to enroll face",
    svc_call="remindMissingEnrollments()",
    repo_call="find FACE GRANTED without embedding",
)

add_feature(
    title="Post Tour Retention Job",
    ui="WebApp",
    actor="Scheduler",
    ctrl="PostTourRetentionJob",
    svc="RetentionService",
    repo="FaceEmbeddingRepository",
    classes=[
        {"name": "PostTourRetentionJob", "stereotype": "scheduler", "methods": ["run()"]},
        {"name": "RetentionService", "stereotype": "service", "methods": ["purgeExpiredFaceAndMedia()"]},
        {"name": "FaceEmbeddingRepository", "stereotype": "repository", "methods": ["deleteExpired"]},
        {"name": "TourMediaRepository", "stereotype": "repository", "methods": ["markExpiredHidden"]},
    ],
    relations=["PostTourRetentionJob --> RetentionService", "RetentionService --> FaceEmbeddingRepository", "RetentionService --> TourMediaRepository"],
    req="cron purge post-tour retained PII/media",
    svc_call="purgeExpiredFaceAndMedia()",
    repo_call="delete/hide past retention window",
)

add_feature(
    title="Update Tracking Policy",
    ui="WebApp",
    actor="Tour Manager",
    ctrl="OperationTrackingPolicyController",
    svc="TrackingPolicyService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationTrackingPolicyController", "stereotype": "controller", "methods": ["getPolicy", "updatePolicy"]},
        {"name": "TrackingPolicyService", "stereotype": "service", "methods": ["getPolicy", "updatePolicy"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["OperationTrackingPolicyController --> TrackingPolicyService", "TrackingPolicyService --> OperationPlanRepository"],
    req="update per-tour tracking policy",
    svc_call="updatePolicy(planId, policy, actor)",
    repo_call="save tracking policy JSON on plan",
)

add_feature(
    title="View Tracking Trail Snapshot",
    ui="WebApp",
    actor="Parent",
    ctrl="TrackingTrailController",
    svc="TrackingSnapshotService",
    repo="TelemetryEventRepository",
    classes=[
        {"name": "TrackingTrailController", "stereotype": "controller", "methods": ["getTrail"]},
        {"name": "TrackingOperationController", "stereotype": "controller", "methods": ["snapshot"]},
        {"name": "LocationSnapshotController", "stereotype": "controller", "methods": ["route"]},
        {"name": "TrackingSnapshotService", "stereotype": "service", "methods": ["trail", "snapshot", "eta"]},
        {"name": "TelemetryEventRepository", "stereotype": "repository", "methods": ["findByDeviceAndRange"]},
    ],
    relations=["TrackingTrailController --> TrackingSnapshotService", "TrackingOperationController --> TrackingSnapshotService", "TrackingSnapshotService --> TelemetryEventRepository"],
    req="load vehicle trail / live snapshot",
    svc_call="trail(planId, vehicleId, range)",
    repo_call="query TelemetryEvent points",
)

add_feature(
    title="Assign Operation Plan",
    ui="WebApp",
    actor="Admin",
    ctrl="OperationPlanController",
    svc="OperationPlanService",
    repo="OperationPlanRepository",
    classes=[
        {"name": "OperationPlanController", "stereotype": "controller", "methods": ["assign"]},
        {"name": "OperationPlanService", "stereotype": "interface", "kind": "interface", "methods": ["assign"]},
        {"name": "OperationPlanServiceImpl", "stereotype": "service", "methods": ["assign"]},
        {"name": "OperationPlanRepository", "stereotype": "repository", "methods": ["findById", "save"]},
    ],
    relations=["OperationPlanController --> OperationPlanService", "OperationPlanServiceImpl ..|> OperationPlanService", "OperationPlanServiceImpl --> OperationPlanRepository"],
    req="admin assigns lead operator to plan",
    svc_call="assign(planId, operatorId, admin)",
    repo_call="set leadOperatorProfileId",
)

# ---------------------------------------------------------------------------
# v2 enrichment: interfaces, DTOs, rich sequences
# ---------------------------------------------------------------------------

"""Enrichment + rich diagram helpers for SDS v2. Applied by patch script."""

FULL_CONTROLLER_METHODS = {
    "AuthController": [
        "sendRegisterOtp(SendOtpRequest): ApiResponse<Void>",
        "sendPasswordResetOtp(SendOtpRequest): ApiResponse<Void>",
        "register(RegisterRequest): ApiResponse<AccountResponse>",
        "resetPassword(ResetPasswordRequest): ApiResponse<Void>",
        "login(LoginRequest, HttpServletResponse): ApiResponse<AuthTokensResponse>",
        "googleLogin(GoogleLoginRequest, HttpServletResponse): ApiResponse<AuthTokensResponse>",
        "session(Authentication): ApiResponse<AuthSessionResponse>",
        "refresh(HttpServletRequest, HttpServletResponse): ApiResponse<AuthTokensResponse>",
        "logout(HttpServletRequest, HttpServletResponse): ApiResponse<Void>",
    ],
    "BookingController": [
        "create(CreateBookingRequest): ResponseEntity<ApiResponse<BookingResponse>>",
        "findAll(): ResponseEntity<ApiResponse<List<BookingResponse>>>",
        "findById(UUID id): ResponseEntity<ApiResponse<BookingResponse>>",
        "findHistory(UUID id): ResponseEntity<ApiResponse<List<BookingStatusHistoryResponse>>>",
        "claim(UUID id): ResponseEntity<ApiResponse<BookingResponse>>",
        "decline(UUID id, DeclineBookingRequest): ResponseEntity<ApiResponse<BookingResponse>>",
        "recordRejection(UUID id, RejectBookingRequest): ResponseEntity<ApiResponse<BookingResponse>>",
        "cancel(UUID id, CancelBookingRequest): ResponseEntity<ApiResponse<BookingResponse>>",
    ],
    "OperationPlanController": [
        "findAll(): ResponseEntity<ApiResponse<List<OperationPlanResponse>>>",
        "findById(UUID id): ResponseEntity<ApiResponse<OperationPlanResponse>>",
        "claim(UUID id): ResponseEntity<ApiResponse<OperationPlanResponse>>",
        "submitForReview(UUID id): ResponseEntity<ApiResponse<OperationPlanResponse>>",
        "review(UUID id, ReviewDecisionRequest): ResponseEntity<ApiResponse<OperationPlanResponse>>",
        "readyCheck(UUID id): ResponseEntity<ApiResponse<ReadyCheckResponse>>",
        "lock(UUID id): ResponseEntity<ApiResponse<OperationPlanResponse>>",
        "start(UUID id): ResponseEntity<ApiResponse<OperationPlanResponse>>",
        "complete(UUID id): ResponseEntity<ApiResponse<OperationPlanResponse>>",
        "confirmRoster(UUID id): ResponseEntity<ApiResponse<OperationPlanResponse>>",
        "lockRoster(UUID id): ResponseEntity<ApiResponse<OperationPlanResponse>>",
        "assignStudentVehicle(...): ResponseEntity<ApiResponse<?>>",
        "assignAccompanyingVehicle(...): ResponseEntity<ApiResponse<?>>",
        "uploadInsurance(...): ResponseEntity<ApiResponse<?>>",
        "managePrepTasks(...): ResponseEntity<ApiResponse<?>>",
    ],
    "ParentConsentController": [
        "dispatch(UUID bookingId, DispatchConsentRequest): ResponseEntity<ApiResponse<?>>",
        "statuses(UUID bookingId): ResponseEntity<ApiResponse<?>>",
        "schoolStatuses(UUID bookingId): ResponseEntity<ApiResponse<?>>",
        "open(String token): ResponseEntity<ApiResponse<?>>",
        "sendOtp(String token, SendOtpRequest): ResponseEntity<ApiResponse<Void>>",
        "submit(String token, SubmitConsentRequest): ResponseEntity<ApiResponse<?>>",
        "resend(UUID invitationId): ResponseEntity<ApiResponse<?>>",
    ],
    "ContractController": [
        "create(CreateContractRequest): ResponseEntity<ApiResponse<ContractResponse>>",
        "findById(UUID id): ResponseEntity<ApiResponse<ContractResponse>>",
        "findByBooking(UUID bookingId): ResponseEntity<ApiResponse<ContractResponse>>",
        "uploadSigned(UUID id, MultipartFile file): ResponseEntity<ApiResponse<ContractResponse>>",
        "extractAmounts(UUID id): ResponseEntity<ApiResponse<ContractResponse>>",
        "review(UUID id, ReviewContractRequest): ResponseEntity<ApiResponse<ContractResponse>>",
        "finalize(UUID id): ResponseEntity<ApiResponse<ContractResponse>>",
    ],
    "TelemetryController": [
        "ingest(TelemetryIngestRequest): ResponseEntity<ApiResponse<?>>",
        "ingestBatch(List<TelemetryIngestRequest>): ResponseEntity<ApiResponse<?>>",
        "health(): ResponseEntity<ApiResponse<?>>",
    ],
    "AttendanceSessionController": [
        "start(StartAttendanceSessionRequest): ResponseEntity<ApiResponse<AttendanceSessionResponse>>",
        "findById(UUID id): ResponseEntity<ApiResponse<AttendanceSessionResponse>>",
        "captureFace(UUID id, CaptureFaceRequest): ResponseEntity<ApiResponse<?>>",
        "overrideRecord(UUID id, OverrideAttendanceRequest): ResponseEntity<ApiResponse<?>>",
        "close(UUID id): ResponseEntity<ApiResponse<AttendanceSessionResponse>>",
        "checklist(UUID id): ResponseEntity<ApiResponse<?>>",
    ],
}

# Feature-specific failure codes / HTTP paths for richer sequences
FEATURE_SEQ_META = {
    "Login": {
        "http": "POST /api/v1/auth/login",
        "svc_call": "login(request, response)",
        "success": "AuthTokensResponse + Set-Cookie refresh",
        "fail_cond": "invalid credentials or locked account",
        "fail_code": "401 AUTH_INVALID_CREDENTIALS",
        "extra": ["Svc -> Repo: findByEmail", "Repo --> Svc: Account"],
    },
    "Register": {
        "http": "POST /api/v1/auth/register",
        "svc_call": "register(request)",
        "success": "AccountResponse",
        "fail_cond": "OTP invalid or email exists",
        "fail_code": "400 AUTH_OTP_INVALID / CONFLICT",
    },
    "Google Login": {
        "http": "POST /api/v1/auth/google",
        "svc_call": "googleLogin(request, response)",
        "success": "AuthTokensResponse",
        "fail_cond": "Google ID token invalid",
        "fail_code": "401 AUTH_GOOGLE_TOKEN_INVALID",
    },
    "Refresh Session": {
        "http": "POST /api/v1/auth/refresh",
        "svc_call": "refresh(request, response)",
        "success": "rotated AuthTokensResponse",
        "fail_cond": "refresh token missing or revoked",
        "fail_code": "401 AUTH_REFRESH_INVALID",
    },
    "Logout": {
        "http": "POST /api/v1/auth/logout",
        "svc_call": "logout(request, response)",
        "success": "204/200 void",
        "fail_cond": "no active refresh cookie",
        "fail_code": "200 already cleared (idempotent) or 401",
    },
    "Reset Password": {
        "http": "POST /api/v1/auth/reset-password",
        "svc_call": "resetPassword(request)",
        "success": "password updated",
        "fail_cond": "OTP expired or mismatch",
        "fail_code": "400 AUTH_OTP_INVALID",
    },
    "Update Profile": {
        "http": "PUT /api/v1/accounts/me",
        "svc_call": "updateProfile(actor, request)",
        "success": "AccountResponse",
        "fail_cond": "validation fail",
        "fail_code": "400 VALIDATION_ERROR",
    },
    "Request Account Anonymization": {
        "http": "POST /api/v1/accounts/me/anonymization-requests",
        "svc_call": "requestAnonymization(actor)",
        "success": "AnonymizationRequestResponse",
        "fail_cond": "pending request already exists",
        "fail_code": "409 ANON_REQUEST_EXISTS",
    },
    "Approve Anonymization Request": {
        "http": "POST /api/v1/admin/anonymization-requests/{id}/approve",
        "svc_call": "approve(id, admin)",
        "success": "account anonymized",
        "fail_cond": "request not pending",
        "fail_code": "409 ANON_INVALID_STATE",
    },
    "Search Public Schools": {
        "http": "GET /api/v1/public/schools?q=",
        "svc_call": "searchPublic(q)",
        "success": "List<SchoolSummary>",
        "fail_cond": "query too short",
        "fail_code": "400 VALIDATION_ERROR",
    },
    "Submit School Representative Registration": {
        "http": "POST /api/v1/public/school-representative-registrations",
        "svc_call": "submit(request)",
        "success": "registration created PENDING",
        "fail_cond": "duplicate phone/email or Map4D place invalid",
        "fail_code": "409 REGISTRATION_CONFLICT",
    },
    "Verify School Representative Phone": {
        "http": "POST /api/v1/public/school-representative-registrations/verify-phone",
        "svc_call": "verifyPhone(request)",
        "success": "phoneVerified=true",
        "fail_cond": "OTP mismatch",
        "fail_code": "400 AUTH_OTP_INVALID",
    },
    "Create Booking": {
        "http": "POST /api/v1/bookings",
        "svc_call": "create(request, actor)",
        "success": "BookingResponse DRAFT/SUBMITTED",
        "fail_cond": "actor not school rep or invalid payload",
        "fail_code": "403 / 400",
    },
    "Claim Booking": {
        "http": "POST /api/v1/bookings/{id}/claim",
        "svc_call": "claim(id, salesActor)",
        "success": "BookingResponse CLAIMED",
        "fail_cond": "already claimed or wrong status",
        "fail_code": "409 BOOKING_INVALID_STATE",
    },
    "Decline Booking": {
        "http": "POST /api/v1/bookings/{id}/decline",
        "svc_call": "decline(id, request, actor)",
        "success": "BookingResponse DECLINED",
        "fail_cond": "not claimable by actor",
        "fail_code": "403 / 409",
    },
    "Cancel Booking": {
        "http": "POST /api/v1/bookings/{id}/cancel",
        "svc_call": "cancel(id, request, actor)",
        "success": "BookingResponse CANCELLED",
        "fail_cond": "cancel not allowed in current status",
        "fail_code": "409 BOOKING_INVALID_STATE",
    },
    "Create Booking Version Proposal": {
        "http": "POST /api/v1/bookings/{id}/versions",
        "svc_call": "createProposal(bookingId, request, actor)",
        "success": "BookingVersionResponse PROPOSED",
        "fail_cond": "booking not in negotiable state",
        "fail_code": "409 BOOKING_VERSION_INVALID_STATE",
    },
    "Accept Booking Version": {
        "http": "POST /api/v1/bookings/{id}/versions/{vid}/accept",
        "svc_call": "accept(versionId, actor)",
        "success": "version ACCEPTED",
        "fail_cond": "not school actor or wrong version",
        "fail_code": "403 / 409",
    },
    "Reject Booking Version": {
        "http": "POST /api/v1/bookings/{id}/versions/{vid}/reject",
        "svc_call": "reject(versionId, request, actor)",
        "success": "version REJECTED",
        "fail_cond": "version not PROPOSED",
        "fail_code": "409 BOOKING_VERSION_INVALID_STATE",
    },
    "Create Contract": {
        "http": "POST /api/v1/contracts",
        "svc_call": "create(request, actor)",
        "success": "ContractResponse DRAFT",
        "fail_cond": "booking not accepted",
        "fail_code": "409 CONTRACT_PRECONDITION_FAILED",
    },
    "Upload Signed Contract": {
        "http": "POST /api/v1/contracts/{id}/upload-signed",
        "svc_call": "uploadSigned(id, file, actor)",
        "success": "file stored on S3 + metadata",
        "fail_cond": "invalid file type or contract state",
        "fail_code": "400 / 409",
        "opt": "Svc -> S3: putObject(key, bytes)",
    },
    "Extract Contract Amounts": {
        "http": "POST /api/v1/contracts/{id}/extract-amounts",
        "svc_call": "extractAmounts(id, actor)",
        "success": "OCR amounts filled",
        "fail_cond": "OCR failure or no signed file",
        "fail_code": "422 OCR_FAILED",
        "opt": "Svc -> VietOCR: extract(pdf)",
    },
    "Finalize Contract": {
        "http": "POST /api/v1/contracts/{id}/finalize",
        "svc_call": "finalize(id, actor)",
        "success": "Contract FINALIZED + op plan seed",
        "fail_cond": "amounts incomplete or review pending",
        "fail_code": "409 CONTRACT_NOT_READY",
    },
    "Import Roster Spreadsheet": {
        "http": "POST /api/v1/rosters/{planId}/import",
        "svc_call": "importSpreadsheet(planId, file, actor)",
        "success": "imported student rows",
        "fail_cond": "schema validation errors",
        "fail_code": "400 ROSTER_IMPORT_INVALID",
    },
    "Add Roster Student": {
        "http": "POST /api/v1/rosters/{planId}/students",
        "svc_call": "addStudent(planId, request, actor)",
        "success": "RosterStudentResponse",
        "fail_cond": "roster locked",
        "fail_code": "409 ROSTER_LOCKED",
    },
    "Update Roster Student Medical Info": {
        "http": "PATCH /api/v1/rosters/students/{id}/medical",
        "svc_call": "updateMedical(id, request, actor)",
        "success": "updated medical fields",
        "fail_cond": "student not found",
        "fail_code": "404 STUDENT_NOT_FOUND",
    },
    "Manage Accompanying Staff": {
        "http": "POST /api/v1/rosters/{planId}/accompanying",
        "svc_call": "upsertAccompanying(planId, request, actor)",
        "success": "AccompanyingStaffResponse",
        "fail_cond": "roster locked",
        "fail_code": "409 ROSTER_LOCKED",
    },
    "Confirm Operation Plan Roster": {
        "http": "POST /api/v1/operation-plans/{id}/confirm-roster",
        "svc_call": "confirmRoster(id, actor)",
        "success": "rosterConfirmed=true",
        "fail_cond": "empty roster or incomplete medical",
        "fail_code": "409 ROSTER_NOT_CONFIRMABLE",
    },
    "Dispatch Parent Consent Package": {
        "http": "POST /api/v1/parent-consents/dispatch",
        "svc_call": "dispatch(bookingId, request, actor)",
        "success": "invitations created",
        "fail_cond": "roster not confirmed",
        "fail_code": "409 CONSENT_PRECONDITION_FAILED",
        "opt": "Svc -> Notify: send SMS/email consent links",
    },
    "Submit Public Parent Consent": {
        "http": "POST /api/v1/public/parent-consents/{token}/submit",
        "svc_call": "submit(token, request)",
        "success": "FACE_ATTENDANCE GRANTED/DENIED",
        "fail_cond": "token expired or OTP invalid",
        "fail_code": "401 / 400 CONSENT_TOKEN_INVALID",
    },
    "Face Consent Deadline Auto-Decline": {
        "http": "FaceConsentDeadlineJob.run()",
        "svc_call": "autoDeclineExpired()",
        "success": "PENDING -> DENIED count",
        "fail_cond": "no expired rows",
        "fail_code": "0 declined (no-op)",
        "special": "scheduler",
    },
    "Claim Operation Plan": {
        "http": "POST /api/v1/operation-plans/{id}/claim",
        "svc_call": "claim(id, actor)",
        "success": "plan CLAIMED",
        "fail_cond": "already claimed",
        "fail_code": "409 OPPLAN_ALREADY_CLAIMED",
    },
    "Submit Operation Plan for Review": {
        "http": "POST /api/v1/operation-plans/{id}/submit-review",
        "svc_call": "submitForReview(id, actor)",
        "success": "status IN_REVIEW",
        "fail_cond": "incomplete prep",
        "fail_code": "409 OPPLAN_NOT_SUBMITTABLE",
    },
    "Review Operation Plan": {
        "http": "POST /api/v1/operation-plans/{id}/review",
        "svc_call": "review(id, decision, actor)",
        "success": "APPROVED or CHANGES_REQUESTED",
        "fail_cond": "not IN_REVIEW",
        "fail_code": "409 OPPLAN_INVALID_STATE",
    },
    "Lock Operation Plan to READY": {
        "http": "POST /api/v1/operation-plans/{id}/lock",
        "svc_call": "lock(id, actor)",
        "success": "status READY",
        "fail_cond": "any hard gate failed",
        "fail_code": "409 OPPLAN_READY_PRECONDITION_FAILED",
        "ready": True,
    },
    "Start Operation Plan": {
        "http": "POST /api/v1/operation-plans/{id}/start",
        "svc_call": "start(id, actor)",
        "success": "status IN_PROGRESS",
        "fail_cond": "plan not READY",
        "fail_code": "409 OPPLAN_INVALID_STATE",
    },
    "Complete Operation Plan": {
        "http": "POST /api/v1/operation-plans/{id}/complete",
        "svc_call": "complete(id, actor)",
        "success": "status COMPLETED",
        "fail_cond": "open incidents or attendance incomplete",
        "fail_code": "409 OPPLAN_COMPLETE_BLOCKED",
    },
    "Assign Student to Vehicle": {
        "http": "POST /api/v1/operation-plans/{id}/assign-student-vehicle",
        "svc_call": "assignStudentVehicle(...)",
        "success": "roster vehicle assignment saved",
        "fail_cond": "capacity exceeded or plan locked",
        "fail_code": "409 VEHICLE_ASSIGN_FAILED",
    },
    "Assign Tour Guide to Vehicle": {
        "http": "POST /api/v1/operation-vehicles/{id}/assign-guide",
        "svc_call": "assignGuide(vehicleId, guideId)",
        "success": "guide placed",
        "fail_cond": "guide already assigned elsewhere",
        "fail_code": "409 GUIDE_CONFLICT",
    },
    "Upload Operation Plan Insurance": {
        "http": "POST /api/v1/operation-plans/{id}/insurance",
        "svc_call": "uploadInsurance(id, file, actor)",
        "success": "insurance document linked",
        "fail_cond": "invalid file",
        "fail_code": "400 VALIDATION_ERROR",
        "opt": "Svc -> S3: putObject",
    },
    "Manage Operation Prep Tasks": {
        "http": "PUT /api/v1/operation-plans/{id}/prep-tasks",
        "svc_call": "updatePrepTasks(id, tasks, actor)",
        "success": "prep checklist updated",
        "fail_cond": "unknown task code",
        "fail_code": "400 VALIDATION_ERROR",
    },
    "Dispatch Parent Invitations": {
        "http": "POST /api/v1/parent-invitations/dispatch",
        "svc_call": "dispatch(planId, actor)",
        "success": "invitations sent",
        "fail_cond": "missing parent contacts",
        "fail_code": "409 INVITE_PRECONDITION_FAILED",
        "opt": "Svc -> Notify: SMS/email invites",
    },
    "Accept Parent Invitation": {
        "http": "POST /api/v1/public/parent-invitations/{token}/accept",
        "svc_call": "accept(token, request)",
        "success": "parent account linked",
        "fail_cond": "token expired",
        "fail_code": "401 INVITE_TOKEN_INVALID",
    },
    "Link Parent to Child": {
        "http": "POST /api/v1/parent-child-links",
        "svc_call": "link(request, actor)",
        "success": "ParentChildLink created",
        "fail_cond": "verification required / duplicate",
        "fail_code": "409 LINK_EXISTS",
    },
    "Verify Parent Trip Link": {
        "http": "POST /api/v1/parent-trip-links/verify",
        "svc_call": "verify(request, actor)",
        "success": "trip link VERIFIED",
        "fail_cond": "code mismatch",
        "fail_code": "400 VERIFY_FAILED",
    },
    "Dispatch Accompanying Field Invitations": {
        "http": "POST /api/v1/field-invitations/accompanying/dispatch",
        "svc_call": "dispatchAccompanying(planId, actor)",
        "success": "field invites sent",
        "fail_cond": "staff list empty",
        "fail_code": "409 INVITE_PRECONDITION_FAILED",
        "opt": "Svc -> Notify: send field invites",
    },
    "Start Attendance Session": {
        "http": "POST /api/v1/attendance-sessions",
        "svc_call": "start(request, actor)",
        "success": "AttendanceSession OPEN",
        "fail_cond": "plan not IN_PROGRESS or duplicate open session",
        "fail_code": "409 ATTENDANCE_SESSION_INVALID",
    },
    "Capture Face Attendance": {
        "http": "POST /api/v1/attendance-sessions/{id}/capture-face",
        "svc_call": "captureFace(sessionId, request, actor)",
        "success": "match + PRESENT mark",
        "fail_cond": "FACE consent not granted or low score",
        "fail_code": "403 CONSENT_DENIED / 422 FACE_NO_MATCH",
        "face": True,
    },
    "Override Attendance Record": {
        "http": "POST /api/v1/attendance-sessions/{id}/override",
        "svc_call": "override(sessionId, request, actor)",
        "success": "manual status + audit",
        "fail_cond": "session closed or unauthorized",
        "fail_code": "403 / 409",
    },
    "Close Attendance Session": {
        "http": "POST /api/v1/attendance-sessions/{id}/close",
        "svc_call": "close(sessionId, actor)",
        "success": "session CLOSED",
        "fail_cond": "session already closed",
        "fail_code": "409 ATTENDANCE_SESSION_CLOSED",
    },
    "Confirm Vehicle Inspection": {
        "http": "POST /api/v1/vehicle-inspections/{id}/confirm",
        "svc_call": "confirm(inspectionId, actor)",
        "success": "inspection CONFIRMED",
        "fail_cond": "checklist incomplete",
        "fail_code": "409 INSPECTION_INCOMPLETE",
    },
    "Enroll Student Face Vectors": {
        "http": "POST /api/v1/face-vectors/enroll",
        "svc_call": "enroll(request, actor)",
        "success": "vectors stored",
        "fail_cond": "ConsentGate FACE not GRANTED",
        "fail_code": "403 CONSENT_DENIED",
        "opt": "Svc -> InsightFace: embed(images)",
    },
    "Assign Tracking Device to Operation": {
        "http": "POST /api/v1/tracking/operations/{planId}/devices",
        "svc_call": "assignDevice(planId, request, actor)",
        "success": "device reserved/assigned",
        "fail_cond": "device not AVAILABLE",
        "fail_code": "409 DEVICE_NOT_AVAILABLE",
    },
    "Ingest Telemetry": {
        "http": "POST /api/v1/telemetry/ingest",
        "svc_call": "ingest(request)",
        "success": "TelemetryEvent persisted",
        "fail_cond": "HMAC v2 verification failed",
        "fail_code": "401 TELEMETRY_HMAC_INVALID",
        "hmac": True,
        "ui": "Mosquitto",
    },
    "Stream Realtime Tracking": {
        "http": "GET /api/v1/tracking/stream?ticket=",
        "svc_call": "openSseStream(ticket)",
        "success": "SSE position events",
        "fail_cond": "ticket expired/unauthorized",
        "fail_code": "401 TRACKING_TICKET_INVALID",
    },
    "Record Vehicle Departure Journey": {
        "http": "POST /api/v1/vehicle-journeys/{id}/depart",
        "svc_call": "recordDeparture(id, actor)",
        "success": "journey DEPARTED",
        "fail_cond": "inspection not confirmed",
        "fail_code": "409 JOURNEY_PRECONDITION_FAILED",
    },
    "Record Vehicle Arrival Journey": {
        "http": "POST /api/v1/vehicle-journeys/{id}/arrive",
        "svc_call": "recordArrival(id, actor)",
        "success": "journey ARRIVED",
        "fail_cond": "not departed",
        "fail_code": "409 JOURNEY_INVALID_STATE",
    },
    "Replace Tracker by QR Scan": {
        "http": "POST /api/v1/tracking/replace-by-qr",
        "svc_call": "replaceByQr(request, actor)",
        "success": "old device released, new assigned",
        "fail_cond": "QR unknown or device busy",
        "fail_code": "404 / 409 DEVICE_REPLACE_FAILED",
    },
    "Upload Tour Media": {
        "http": "POST /api/v1/tour-media",
        "svc_call": "upload(request, file, actor)",
        "success": "media PENDING_MODERATION",
        "fail_cond": "file too large / wrong type",
        "fail_code": "400 VALIDATION_ERROR",
        "opt": "Svc -> S3: putObject",
    },
    "Moderate Tour Media": {
        "http": "POST /api/v1/tour-media/{id}/moderate",
        "svc_call": "moderate(id, decision, actor)",
        "success": "APPROVED or REJECTED",
        "fail_cond": "already moderated",
        "fail_code": "409 MEDIA_INVALID_STATE",
    },
    "Start Livestream": {
        "http": "POST /api/v1/livestreams",
        "svc_call": "start(request, actor)",
        "success": "LiveKit room + publisher token",
        "fail_cond": "plan not IN_PROGRESS",
        "fail_code": "409 LIVESTREAM_PRECONDITION_FAILED",
        "opt": "Svc -> LiveKit: createRoom",
    },
    "Watch Livestream": {
        "http": "POST /api/v1/livestreams/{id}/viewer-token",
        "svc_call": "issueViewerToken(id, actor)",
        "success": "viewer JWT",
        "fail_cond": "stream not live / unauthorized parent",
        "fail_code": "403 / 404",
    },
    "Stop Livestream": {
        "http": "POST /api/v1/livestreams/{id}/stop",
        "svc_call": "stop(id, actor)",
        "success": "room closed",
        "fail_cond": "stream already stopped",
        "fail_code": "409 LIVESTREAM_NOT_ACTIVE",
        "opt": "Svc -> LiveKit: deleteRoom",
    },
    "Report Incident": {
        "http": "POST /api/v1/incidents",
        "svc_call": "report(request, actor)",
        "success": "IncidentReport OPEN",
        "fail_cond": "validation fail",
        "fail_code": "400 VALIDATION_ERROR",
        "opt": "Svc -> Notify: alert ops",
    },
    "Report Missing Student": {
        "http": "POST /api/v1/incidents/missing-student",
        "svc_call": "reportMissing(request, actor)",
        "success": "MISSING_STUDENT incident",
        "fail_cond": "student not on plan roster",
        "fail_code": "404 STUDENT_NOT_ON_ROSTER",
        "opt": "Svc -> Notify: escalate alert",
    },
    "Escalate Resolve Incident": {
        "http": "POST /api/v1/incidents/{id}/escalate-or-resolve",
        "svc_call": "escalateOrResolve(id, request, actor)",
        "success": "ESCALATED or RESOLVED",
        "fail_cond": "incident already closed",
        "fail_code": "409 INCIDENT_INVALID_STATE",
    },
    "List Notifications": {
        "http": "GET /api/v1/notifications",
        "svc_call": "listForUser(actor, page)",
        "success": "paged notifications",
        "fail_cond": "unauthorized",
        "fail_code": "401 UNAUTHORIZED",
    },
    "Mark Notification Read": {
        "http": "POST /api/v1/notifications/{id}/read",
        "svc_call": "markRead(id, actor)",
        "success": "readAt set",
        "fail_cond": "notification not owned",
        "fail_code": "404 NOTIFICATION_NOT_FOUND",
    },
    "Publish Blog Post": {
        "http": "POST /api/v1/blog-posts/{id}/publish",
        "svc_call": "publish(id, actor)",
        "success": "status PUBLISHED",
        "fail_cond": "missing content or unauthorized",
        "fail_code": "403 / 400",
    },
    "Tour Closing Complete": {
        "http": "POST /api/v1/tour-closing/{planId}/complete",
        "svc_call": "completeTour(planId, actor)",
        "success": "checklist complete + plan closed",
        "fail_cond": "readyCheck gates fail",
        "fail_code": "409 TOUR_CLOSING_NOT_READY",
    },

    "AI Chat Query": {
        "http": "POST /api/v1/ai/query",
        "svc_call": "query(request, actor)",
        "success": "AiQueryResponse answer",
        "fail_cond": "LLM provider error or empty prompt",
        "fail_code": "502 AI_PROVIDER_ERROR / 400",
    },
    "Manage AI Knowledge Base": {
        "http": "POST /api/v1/admin/ai/knowledge-chunks",
        "svc_call": "upsertChunk(request, admin)",
        "success": "chunk saved (+ optional reindex)",
        "fail_cond": "invalid chunk payload",
        "fail_code": "400 VALIDATION_ERROR",
    },
    "View Analytics Dashboard": {
        "http": "GET /api/v1/analytics/overview",
        "svc_call": "overview(dateRange)",
        "success": "AnalyticsOverviewResponse",
        "fail_cond": "unauthorized role",
        "fail_code": "403 FORBIDDEN",
    },
    "Publish Tour Package": {
        "http": "POST /api/v1/tour-packages/{id}/publish",
        "svc_call": "publish(packageId, actor)",
        "success": "TourPackage PUBLISHED",
        "fail_cond": "incomplete itinerary or images",
        "fail_code": "409 PACKAGE_NOT_PUBLISHABLE",
    },
    "Manage Destination": {
        "http": "POST /api/v1/destinations",
        "svc_call": "create(request)",
        "success": "DestinationResponse",
        "fail_cond": "duplicate code/name",
        "fail_code": "409 DESTINATION_CONFLICT",
    },
    "Manage Activity Template": {
        "http": "POST /api/v1/activities",
        "svc_call": "create(request)",
        "success": "ActivityTemplateResponse",
        "fail_cond": "destination missing",
        "fail_code": "404 DESTINATION_NOT_FOUND",
    },
    "Offline Field Sync": {
        "http": "POST /api/v1/offline/sync",
        "svc_call": "sync(batch, actor)",
        "success": "accepted/rejected event counts",
        "fail_cond": "schema invalid or conflict",
        "fail_code": "400 / 409 OFFLINE_SYNC_CONFLICT",
        "ui": "MobileApp",
    },
    "Tour Closing Confirm Handover": {
        "http": "POST /api/v1/tour-closing/{planId}/handover",
        "svc_call": "confirmHandover(planId, request, actor)",
        "success": "handoverConfirmed=true",
        "fail_cond": "attendance not finalized",
        "fail_code": "409 TOUR_CLOSING_HANDOVER_BLOCKED",
    },
    "Acknowledge Tracking Alert": {
        "http": "POST /api/v1/tracking/alerts/{id}/acknowledge",
        "svc_call": "acknowledge(alertId, actor)",
        "success": "alert ACKNOWLEDGED",
        "fail_cond": "alert already resolved",
        "fail_code": "409 ALERT_INVALID_STATE",
    },
    "Send Field SOS": {
        "http": "POST /api/v1/tracking/incidents/sos",
        "svc_call": "sendSos(request, actor)",
        "success": "SOS IncidentReport created",
        "fail_cond": "plan not IN_PROGRESS",
        "fail_code": "409 SOS_PRECONDITION_FAILED",
        "ui": "MobileApp",
        "opt": "Svc -> Notify: escalate to ops",
    },
    "Create Staff Account": {
        "http": "POST /api/v1/admin/accounts/staff",
        "svc_call": "createStaff(request, admin)",
        "success": "AccountResponse ACTIVE",
        "fail_cond": "email exists or role invalid",
        "fail_code": "409 / 400",
    },
    "Update Role Permissions": {
        "http": "PUT /api/v1/admin/roles/{id}/permissions",
        "svc_call": "updateRolePermissions(roleId, permissions, admin)",
        "success": "Role permissions updated",
        "fail_cond": "system role locked",
        "fail_code": "409 ROLE_PERMISSIONS_LOCKED",
    },
    "Parent Current Tour Dashboard": {
        "http": "GET /api/v1/parent/children/current-tour",
        "svc_call": "currentTour(parentProfileId)",
        "success": "ParentCurrentTourResponse",
        "fail_cond": "no linked children or no active tour",
        "fail_code": "404 PARENT_NO_ACTIVE_TOUR",
        "ui": "MobileApp",
    },
    "Verify Operation Plan Insurance": {
        "http": "POST /api/v1/operation-plans/{id}/insurance/verify",
        "svc_call": "verify(planId, actor)",
        "success": "insuranceVerified=true",
        "fail_cond": "no insurance file uploaded",
        "fail_code": "409 INSURANCE_MISSING",
    },
    "Lock Operation Plan Roster": {
        "http": "POST /api/v1/operation-plans/{id}/lock-roster",
        "svc_call": "lockRoster(planId, actor, request)",
        "success": "rosterLockedAt set",
        "fail_cond": "empty roster / school not confirmed / phone attestation required",
        "fail_code": "409 OPPLAN_ROSTER_*",
    },
    "Register GPS Tracking Device": {
        "http": "POST /api/v1/trackers",
        "svc_call": "register(request, admin)",
        "success": "GpsDevice AVAILABLE",
        "fail_cond": "IMEI duplicate",
        "fail_code": "409 DEVICE_IMEI_EXISTS",
    },
    "Manage Transport Provider": {
        "http": "POST /api/v1/transport-providers",
        "svc_call": "create(request)",
        "success": "TransportProviderResponse",
        "fail_cond": "validation fail",
        "fail_code": "400 VALIDATION_ERROR",
    },
    "Manage Vehicle Fleet": {
        "http": "POST /api/v1/vehicles",
        "svc_call": "create(request)",
        "success": "VehicleResponse",
        "fail_cond": "provider missing or plate duplicate",
        "fail_code": "404 / 409",
    },

    "Register Tour Guide": {
        "http": "POST /api/v1/tour-guides",
        "svc_call": "register(request, admin)",
        "success": "TourGuide profile created",
        "fail_cond": "guide code duplicate",
        "fail_code": "409 GUIDE_CODE_EXISTS",
    },
    "Manage Managed School": {
        "http": "POST /api/v1/admin/managed-schools",
        "svc_call": "create(request, admin)",
        "success": "School created",
        "fail_cond": "duplicate school",
        "fail_code": "409 SCHOOL_EXISTS",
    },
    "Confirm Contract Amounts": {
        "http": "POST /api/v1/contracts/{id}/confirm-amounts",
        "svc_call": "confirmAmounts(id, amounts, actor)",
        "success": "confirmed amounts saved",
        "fail_cond": "contract wrong state",
        "fail_code": "409 CONTRACT_INVALID_STATE",
    },
    "Submit Contract for Review": {
        "http": "POST /api/v1/contracts/{id}/submit-review",
        "svc_call": "submitReview(id, actor)",
        "success": "IN_REVIEW",
        "fail_cond": "amounts not confirmed",
        "fail_code": "409 CONTRACT_AMOUNTS_REQUIRED",
    },
    "Record School Booking Rejection": {
        "http": "POST /api/v1/bookings/{id}/record-rejection",
        "svc_call": "recordRejection(id, request, actor)",
        "success": "booking REJECTED",
        "fail_cond": "not school actor",
        "fail_code": "403 FORBIDDEN",
    },
    "Record Staff Authorization": {
        "http": "POST /api/v1/authorization-records/staff",
        "svc_call": "recordByStaff(request, actor)",
        "success": "AuthorizationRecord created",
        "fail_cond": "student not on roster",
        "fail_code": "404 STUDENT_NOT_ON_ROSTER",
    },
    "Parent Submit Trip Consents": {
        "http": "POST /api/v1/parent/trip-consents",
        "svc_call": "submitTripConsents(request, parent)",
        "success": "scopes GRANTED/DENIED",
        "fail_cond": "child not linked",
        "fail_code": "403 PARENT_CHILD_NOT_LINKED",
        "ui": "MobileApp",
    },
    "Link Child By Face": {
        "http": "POST /api/v1/parent/children/link-by-face",
        "svc_call": "linkChildByFace(request, parent)",
        "success": "ParentLink created",
        "fail_cond": "no face match",
        "fail_code": "422 FACE_NO_MATCH",
        "ui": "MobileApp",
    },
    "Tour Closing Return Devices": {
        "http": "POST /api/v1/tour-closing/{planId}/return-devices",
        "svc_call": "returnDevices(planId, request, actor)",
        "success": "devices returned",
        "fail_cond": "devices still assigned",
        "fail_code": "409 DEVICES_STILL_ASSIGNED",
    },
    "Tour Closing Generate Report": {
        "http": "POST /api/v1/tour-closing/{planId}/report",
        "svc_call": "generateReport(planId, actor)",
        "success": "report document ready",
        "fail_cond": "checklist incomplete",
        "fail_code": "409 TOUR_CLOSING_NOT_READY",
    },
    "Tour Closing Submit Feedback": {
        "http": "POST /api/v1/tour-closing/{planId}/feedback",
        "svc_call": "submitFeedback(planId, request, actor)",
        "success": "feedback stored",
        "fail_cond": "tour not closable",
        "fail_code": "409 TOUR_CLOSING_INVALID",
    },
    "Complete Attendance Checkpoint": {
        "http": "POST /api/v1/attendance/checkpoints/{id}/complete",
        "svc_call": "completeCheckpoint(checkpointId, actor)",
        "success": "checkpoint COMPLETED",
        "fail_cond": "attendance incomplete",
        "fail_code": "409 CHECKPOINT_BLOCKED",
        "ui": "MobileApp",
    },
    "Update Pre Trip Checklist": {
        "http": "PUT /api/v1/attendance/vehicles/{id}/pretrip-checklist",
        "svc_call": "updatePreTripChecklist(vehicleId, items, actor)",
        "success": "checklist saved",
        "fail_cond": "vehicle not on plan",
        "fail_code": "404 VEHICLE_NOT_FOUND",
        "ui": "MobileApp",
    },
    "Like Tour Media": {
        "http": "POST /api/v1/tour-media/{id}/like",
        "svc_call": "toggleLike(mediaId, actor)",
        "success": "liked=true/false",
        "fail_cond": "media not approved",
        "fail_code": "409 MEDIA_NOT_APPROVED",
        "ui": "MobileApp",
    },
    "Get Livestream Replay": {
        "http": "GET /api/v1/livestreams/{id}/replay-url",
        "svc_call": "presignReplay(sessionId, actor)",
        "success": "presigned replay URL",
        "fail_cond": "recording not ready",
        "fail_code": "409 REPLAY_NOT_READY",
        "ui": "MobileApp",
    },
    "Search Students And Media": {
        "http": "GET /api/v1/search/students?q=",
        "svc_call": "searchStudents(q)",
        "success": "paged search hits",
        "fail_cond": "query too short",
        "fail_code": "400 VALIDATION_ERROR",
    },
    "Register Notification Device Token": {
        "http": "POST /api/v1/notifications/device-tokens",
        "svc_call": "registerDeviceToken(request, actor)",
        "success": "token registered",
        "fail_cond": "invalid token",
        "fail_code": "400 VALIDATION_ERROR",
        "ui": "MobileApp",
    },
    "View Public Blog Post": {
        "http": "GET /api/v1/public/blog/{slug}",
        "svc_call": "getBySlug(slug)",
        "success": "BlogPostResponse",
        "fail_cond": "not published",
        "fail_code": "404 BLOG_NOT_FOUND",
    },
    "Configure Contact Site": {
        "http": "PUT /api/v1/admin/contact-config",
        "svc_call": "update(config, admin)",
        "success": "contact config saved",
        "fail_cond": "validation",
        "fail_code": "400 VALIDATION_ERROR",
    },
    "Get App Distribution Config": {
        "http": "GET /api/v1/public/app-distribution",
        "svc_call": "getConfiguration()",
        "success": "store/APK links",
        "fail_cond": "config missing",
        "fail_code": "404 APP_DISTRIBUTION_MISSING",
        "ui": "MobileApp",
    },
    "Parent Invitation Expiry Job": {
        "http": "InvitationExpiryJob.run()",
        "svc_call": "expireOverdue()",
        "success": "expiredCount",
        "fail_cond": "no overdue rows",
        "fail_code": "0 expired (no-op)",
    },
    "Face Enrollment Reminder Job": {
        "http": "FaceEnrollmentReminderJob.run()",
        "svc_call": "remindMissingEnrollments()",
        "success": "reminders queued",
        "fail_cond": "none missing",
        "fail_code": "0 reminders",
    },
    "Post Tour Retention Job": {
        "http": "PostTourRetentionJob.run()",
        "svc_call": "purgeExpiredFaceAndMedia()",
        "success": "purged counts",
        "fail_cond": "nothing expired",
        "fail_code": "0 purged",
    },
    "Update Tracking Policy": {
        "http": "PUT /api/v1/operation-plans/{id}/tracking-policy",
        "svc_call": "updatePolicy(planId, policy, actor)",
        "success": "policy saved",
        "fail_cond": "plan locked",
        "fail_code": "409 OPPLAN_INVALID_STATE",
    },
    "View Tracking Trail Snapshot": {
        "http": "GET /api/v1/tracking/trails",
        "svc_call": "trail(planId, vehicleId, range)",
        "success": "GeoJSON / point list",
        "fail_cond": "no telemetry",
        "fail_code": "404 TRAIL_EMPTY",
    },
    "Assign Operation Plan": {
        "http": "POST /api/v1/operation-plans/{id}/assign",
        "svc_call": "assign(planId, operatorId, admin)",
        "success": "lead assigned",
        "fail_cond": "already assigned",
        "fail_code": "409 OPPLAN_ALREADY_ASSIGNED",
    },
}


def infer_dto_names(title: str, svc: str) -> tuple[str, str, str]:
    base = svc.replace("Service", "") if svc.endswith("Service") else title.replace(" ", "")
    return f"{base}Request", f"{base}Response", f"{base}Entity"



REAL_INTERFACES = {
    "BookingService", "BookingVersionService", "ContractService", "OperationPlanService",
    "OperationVehicleService", "OperationPrepTaskService", "OperationPlanInsuranceService",
    "IncidentService", "BlogPostService", "TourPackageService", "PublicTourPackageService",
    "DestinationService", "ActivityService", "TourGuideService", "TransportProviderService",
    "VehicleService", "TrackerService", "ContractStorageService", "MediaStorageService",
    "OperationPlanDocumentStorageService",
}

CONCRETE_SERVICES = {
    "AuthService", "AnonymizationService", "ParentConsentInvitationService",
    "FaceConsentDeadlineService", "ConsentGateService", "NotificationService",
    "TelemetryIngestService", "AttendanceSessionService", "FaceVectorService",
    "TourMediaService", "DeviceRegistryService", "TrackerAssignmentService",
    "RosterImportService", "RosterStudentCommandService", "RosterStudentMedicalService",
    "BookingRosterAccompanyingService", "GuideAssignmentBoardService",
    "TrackingRealtimeTicketService", "TrackingSnapshotService",
    "OperationPlanReadyValidator", "ProfileService",
}

def enrich_feature(feat: dict) -> dict:
    """Upgrade classes/relations for richer PlantUML class diagrams."""
    title = feat["title"]
    ctrl = feat.get("ctrl", "Controller")
    svc = feat.get("svc", "Service")
    repo = feat.get("repo", "Repository")
    classes = list(feat.get("classes") or [])
    relations = list(feat.get("relations") or [])
    names = {c["name"] for c in classes}

    # Ensure interface OR concrete service for primary service
    iface = svc
    impl = f"{svc}Impl" if not svc.endswith("Impl") else svc
    if iface.endswith("Impl"):
        iface = svc[:-4] if svc.endswith("Impl") else svc
        impl = svc

    # Only treat as Java interface when in REAL_INTERFACES, or when both Xxx + XxxImpl exist in classes
    has_iface_name = any(c["name"] == iface for c in classes)
    has_impl_name = any(c["name"] == impl for c in classes)
    is_real_interface = (
        iface in REAL_INTERFACES
        or (has_iface_name and has_impl_name and iface not in CONCRETE_SERVICES)
    ) and iface not in CONCRETE_SERVICES

    converted_attrs = []
    converted_methods = []

    if is_real_interface:
        # Normalize: ensure interface + Impl
        if not any(c["name"] == iface and (c.get("stereotype") == "interface" or c.get("kind") == "interface") for c in classes):
            for c in classes:
                if c["name"] == iface and c.get("stereotype") in ("service", None) and "Impl" not in c["name"]:
                    converted_attrs = list(c.get("attrs") or [])
                    converted_methods = list(c.get("methods") or [])
                    c["stereotype"] = "interface"
                    c["kind"] = "interface"
                    c["attrs"] = []
                    break
            else:
                impl_methods = []
                for c in classes:
                    if c["name"] == impl or (c["name"].endswith("ServiceImpl") and svc in c["name"]):
                        impl_methods = list(c.get("methods") or [])
                        break
                if not impl_methods:
                    impl_methods = [feat.get("svc_call", "execute(...)")]
                classes.insert(0, {
                    "name": iface,
                    "stereotype": "interface",
                    "kind": "interface",
                    "methods": [m.split("(")[0] + "(...)" if "(" in str(m) else str(m) for m in impl_methods[:12]],
                })
                names.add(iface)
                converted_methods = impl_methods

        if not any(c["name"] == impl for c in classes):
            methods = converted_methods or [feat.get("svc_call", "execute")]
            attrs = converted_attrs or [f"-repository: {repo}"]
            classes.append({"name": impl, "stereotype": "service", "attrs": attrs, "methods": methods})
        else:
            for c in classes:
                if c["name"] == impl:
                    if converted_methods and len(c.get("methods") or []) < 2:
                        c["methods"] = converted_methods
                    if converted_attrs and not c.get("attrs"):
                        c["attrs"] = converted_attrs
                    break
    else:
        # Concrete service class — do NOT invent interface/Impl
        impl = iface  # relations use concrete class
        for c in classes:
            if c["name"] == iface:
                if c.get("stereotype") == "interface" or c.get("kind") == "interface":
                    c["stereotype"] = "component" if iface == "OperationPlanReadyValidator" else "service"
                    c["kind"] = "class"
                else:
                    c.setdefault("stereotype", "component" if iface == "OperationPlanReadyValidator" else "service")
                    c["kind"] = "class"
                break
        else:
            classes.insert(0, {
                "name": iface,
                "stereotype": "component" if iface == "OperationPlanReadyValidator" else "service",
                "kind": "class",
                "attrs": [f"-repository: {repo}"],
                "methods": [feat.get("svc_call", "execute")],
            })
            names.add(iface)
        # Drop fake Impl if present for concrete services
        classes[:] = [c for c in classes if c["name"] != f"{iface}Impl"]

    # Ensure controller points to interface; expand full methods when applicable
    for c in classes:
        if c["name"] == ctrl:
            if ctrl in FULL_CONTROLLER_METHODS and ctrl in (
                "AuthController", "BookingController", "OperationPlanController",
                "ParentConsentController", "ContractController", "TelemetryController",
                "AttendanceSessionController",
            ):
                # Only expand when this controller is primary for the feature
                c["methods"] = list(FULL_CONTROLLER_METHODS[ctrl])
            c.setdefault("stereotype", "controller")
            # fix attr type to interface
            attrs = []
            for a in c.get("attrs") or []:
                if "Service" in a and "Impl" not in a:
                    attrs.append(a)
                else:
                    attrs.append(a)
            if not attrs:
                attrs = [f"-{iface[0].lower() + iface[1:]}: {iface}"]
            c["attrs"] = attrs

    # DTOs + entity
    req_n, res_n, ent_n = infer_dto_names(title, iface)
    # Prefer existing dto-like names from methods
    if not any(c.get("stereotype") == "dto" for c in classes):
        classes.append({"name": req_n, "stereotype": "dto", "attrs": ["+payload fields..."], "methods": []})
        classes.append({"name": res_n, "stereotype": "dto", "attrs": ["+id: UUID", "+status: String"], "methods": []})
    if not any(c.get("stereotype") == "entity" for c in classes):
        # guess entity from repo name
        ent = repo.replace("Repository", "") if repo.endswith("Repository") else ent_n
        if not any(c["name"] == ent for c in classes):
            classes.append({"name": ent, "stereotype": "entity", "attrs": ["+id: UUID", "+status: String"], "methods": []})
            ent_n = ent
        else:
            ent_n = ent

    # Find concrete entity name
    ent_names = [c["name"] for c in classes if c.get("stereotype") == "entity"]
    ent_n = ent_names[0] if ent_names else ent_n
    dto_req = [c["name"] for c in classes if c.get("stereotype") == "dto"]
    req_n = dto_req[0] if dto_req else req_n
    res_n = dto_req[1] if len(dto_req) > 1 else (dto_req[0] if dto_req else res_n)

    # Validators / state machines already in classes — keep associations
    # Rebuild relations richly
    new_rels = []
    if is_real_interface and impl != iface:
        new_rels.append(f"{impl} ..|> {iface}")
    new_rels.append(f"{ctrl} --> {iface}")
    if any(c["name"] == repo for c in classes):
        new_rels.append(f"{impl} --> {repo}")
    for c in classes:
        if c.get("stereotype") == "repository" and c["name"] != repo:
            new_rels.append(f"{impl} --> {c['name']}")
        if c.get("stereotype") in ("component", "validator") or "Validator" in c["name"] or "Gate" in c["name"] or "Job" in c["name"]:
            if c["name"] not in (ctrl, iface, impl):
                new_rels.append(f"{impl} --> {c['name']}")
        if c.get("stereotype") == "entity":
            new_rels.append(f"{impl} ..> {c['name']} : persists")
            new_rels.append(f"{repo} ..> {c['name']} : maps")
    new_rels.append(f"{ctrl} ..> {req_n} : uses")
    new_rels.append(f"{impl} ..> {res_n} : returns")

    # Keep any unique custom relations not covered
    for r in relations:
        if r not in new_rels and "..|>" not in r:
            # skip old Controller --> Service if we have interface
            if "-->" in r and iface in r:
                continue
            if r not in new_rels:
                new_rels.append(r)

    # Dedup while preserving order
    seen = set()
    final_rels = []
    for r in new_rels:
        if r not in seen:
            seen.add(r)
            final_rels.append(r)

    feat["classes"] = classes
    feat["relations"] = final_rels
    feat["iface"] = iface
    feat["impl"] = impl
    return feat


# build_rich_seq imported from sds_rich_sequences (deep sequences for all 88 features)


for _feat in FEATURES:
    enrich_feature(_feat)

assert len(FEATURES) == 114, len(FEATURES)

# ---------------------------------------------------------------------------
# Section 3 controller / service specs
# ---------------------------------------------------------------------------

CONTROLLERS_SPEC = [
    {
        "name": "AuthController",
        "purpose": "Exposes authentication endpoints for OTP, register, login, Google OAuth, session, refresh, and logout.",
        "attrs": [
            ("authService", "AuthService", "Injected authentication application service"),
            ("cookieSecure", "boolean", "Whether refresh cookie uses Secure flag"),
            ("refreshCookieMaxAgeSeconds", "long", "Refresh cookie max-age"),
        ],
        "methods": [
            ("sendRegisterOtp", "public", "ApiResponse<Void>", "Send registration OTP"),
            ("sendPasswordResetOtp", "public", "ApiResponse<Void>", "Send password-reset OTP"),
            ("register", "public", "ApiResponse<AccountResponse>", "Register account after OTP"),
            ("resetPassword", "public", "ApiResponse<Void>", "Reset password with OTP"),
            ("login", "public", "ApiResponse<AuthTokensResponse>", "Password login"),
            ("googleLogin", "public", "ApiResponse<AuthTokensResponse>", "Google ID-token login"),
            ("session", "public", "ApiResponse<AuthSessionResponse>", "Current session snapshot"),
            ("refresh", "public", "ApiResponse<AuthTokensResponse>", "Rotate access/refresh tokens"),
            ("logout", "public", "ApiResponse<Void>", "Revoke refresh token and clear cookie"),
        ],
    },
    {
        "name": "BookingController",
        "purpose": "Manages school booking lifecycle: create, query, claim, decline, reject, and cancel.",
        "attrs": [
            ("bookingService", "BookingService", "Booking domain service"),
            ("actorResolver", "BookingActorResolver", "Resolves booking actor from security context"),
        ],
        "methods": [
            ("create", "public", "ResponseEntity<ApiResponse<BookingResponse>>", "Create booking"),
            ("findAll", "public", "ResponseEntity<ApiResponse<List<BookingResponse>>>", "List bookings for actor"),
            ("findById", "public", "ResponseEntity<ApiResponse<BookingResponse>>", "Get booking detail"),
            ("findHistory", "public", "ResponseEntity<ApiResponse<List<BookingStatusHistoryResponse>>>", "Status history"),
            ("claim", "public", "ResponseEntity<ApiResponse<BookingResponse>>", "Sales claims booking"),
            ("decline", "public", "ResponseEntity<ApiResponse<BookingResponse>>", "Decline booking"),
            ("recordRejection", "public", "ResponseEntity<ApiResponse<BookingResponse>>", "Record rejection reason"),
            ("cancel", "public", "ResponseEntity<ApiResponse<BookingResponse>>", "Cancel booking"),
        ],
    },
    {
        "name": "BookingVersionController",
        "purpose": "Handles booking version proposals and school accept/reject decisions.",
        "attrs": [
            ("bookingVersionService", "BookingVersionService", "Version workflow service"),
            ("actorResolver", "BookingActorResolver", "Actor resolution"),
        ],
        "methods": [
            ("findActiveOrLatest", "public", "ResponseEntity<ApiResponse<BookingVersionResponse>>", "Active/latest version"),
            ("findAllVersions", "public", "ResponseEntity<ApiResponse<List<BookingVersionResponse>>>", "All versions"),
            ("getProposalTemplate", "public", "ResponseEntity<ApiResponse<ProposalTemplateResponse>>", "Proposal template"),
            ("createProposal", "public", "ResponseEntity<ApiResponse<BookingVersionResponse>>", "Create proposal"),
            ("accept", "public", "ResponseEntity<ApiResponse<BookingVersionResponse>>", "Accept version"),
            ("reject", "public", "ResponseEntity<ApiResponse<BookingVersionResponse>>", "Reject version"),
        ],
    },
    {
        "name": "ContractController",
        "purpose": "Creates drafts, attaches signed files, OCR-extracts amounts, reviews, and finalizes contracts.",
        "attrs": [
            ("contractService", "ContractService", "Contract workflow service"),
            ("actorResolver", "BookingActorResolver", "Actor resolution"),
        ],
        "methods": [
            ("createDraft", "public", "ResponseEntity<ApiResponse<ContractResponse>>", "Create draft contract"),
            ("attachSignedFile", "public", "ResponseEntity<ApiResponse<ContractResponse>>", "Upload signed file"),
            ("extractAmounts", "public", "ResponseEntity<ApiResponse<ContractResponse>>", "OCR extract amounts"),
            ("confirmAmounts", "public", "ResponseEntity<ApiResponse<ContractResponse>>", "Confirm amounts"),
            ("listRevenue", "public", "ResponseEntity<ApiResponse<List<ContractRevenueItemResponse>>>", "Revenue list"),
            ("submitReview", "public", "ResponseEntity<ApiResponse<ContractResponse>>", "Submit for TM review"),
            ("finalizeSignedContract", "public", "ResponseEntity<ApiResponse<ContractResponse>>", "Finalize contract"),
            ("updateClauses", "public", "ResponseEntity<ApiResponse<ContractResponse>>", "Update clauses"),
            ("export", "public", "ResponseEntity<byte[]>", "Export contract bytes"),
            ("findById", "public", "ResponseEntity<ApiResponse<ContractResponse>>", "Get by id"),
            ("findActiveByBookingVersion", "public", "ResponseEntity<ApiResponse<ContractResponse>>", "Active by version"),
        ],
    },
    {
        "name": "ParentConsentController",
        "purpose": "Dispatches parent FACE consent packages and accepts public OTP-verified submissions.",
        "attrs": [
            ("service", "ParentConsentInvitationService", "Consent invitation orchestration"),
            ("bookingActorResolver", "BookingActorResolver", "Actor checks for school/ops"),
        ],
        "methods": [
            ("dispatch", "public", "ResponseEntity<ApiResponse<Map<String,Object>>>", "Dispatch consent links"),
            ("statuses", "public", "ResponseEntity<ApiResponse<List<Map<String,Object>>>>", "Ops consent statuses"),
            ("schoolStatuses", "public", "ResponseEntity<ApiResponse<List<Map<String,Object>>>>", "School consent statuses"),
            ("open", "public", "ApiResponse<Map<String,Object>>", "Open public invitation"),
            ("sendOtp", "public", "ApiResponse<Map<String,Object>>", "Send consent OTP"),
            ("submit", "public", "ApiResponse<List<AuthorizationRecordResponse>>", "Submit consent decisions"),
        ],
    },
    {
        "name": "OperationPlanController",
        "purpose": "Drives operation-plan queue, claim, review, READY lock, start/complete, and vehicle roster assignment.",
        "attrs": [
            ("operationPlanService", "OperationPlanService", "Plan state machine"),
            ("operationVehicleService", "OperationVehicleService", "Vehicle roster ops"),
            ("guideAssignmentBoardService", "GuideAssignmentBoardService", "Guide board projection"),
            ("actorResolver", "OperationPlanActorResolver", "Ops actor resolution"),
            ("bookingActorResolver", "BookingActorResolver", "Booking-side actor resolution"),
        ],
        "methods": [
            ("findQueue", "public", "ResponseEntity<ApiResponse<List<OperationPlanSummaryResponse>>>", "Ops queue"),
            ("getById", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Plan detail"),
            ("getByBooking", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "By booking"),
            ("claim", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Claim plan"),
            ("assign", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Assign owner"),
            ("submit", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Submit for review"),
            ("review", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Review decision"),
            ("lock", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Lock to READY"),
            ("lockRoster", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Lock roster"),
            ("confirmRoster", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Confirm roster"),
            ("start", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Start plan"),
            ("complete", "public", "ResponseEntity<ApiResponse<OperationPlanDetailResponse>>", "Complete plan"),
            ("readyCheck", "public", "ResponseEntity<ApiResponse<ReadyCheckResponse>>", "READY gates check"),
            ("guideAssignmentBoard", "public", "ResponseEntity<ApiResponse<GuideAssignmentBoardResponse>>", "Guide board"),
            ("assignStudentVehicle", "public", "ResponseEntity<ApiResponse<Void>>", "Assign student vehicle"),
            ("assignAccompanyingVehicle", "public", "ResponseEntity<ApiResponse<Void>>", "Assign accompanying vehicle"),
            ("updateCheckpoint", "public", "ResponseEntity<ApiResponse<OperationCheckpointResponse>>", "Update checkpoint"),
        ],
    },
    {
        "name": "OperationVehicleController",
        "purpose": "CRUD for operation vehicles and guide/tracker placement on a plan.",
        "attrs": [
            ("vehicleService", "OperationVehicleService", "Vehicle operations"),
            ("actorResolver", "OperationPlanActorResolver", "Actor resolution"),
        ],
        "methods": [
            ("findAll", "public", "ResponseEntity<ApiResponse<List<OperationVehicleResponse>>>", "List vehicles"),
            ("create", "public", "ResponseEntity<ApiResponse<OperationVehicleResponse>>", "Create vehicle row"),
            ("update", "public", "ResponseEntity<ApiResponse<OperationVehicleResponse>>", "Update vehicle row"),
            ("delete", "public", "ResponseEntity<ApiResponse<Void>>", "Delete vehicle row"),
            ("link", "public", "ResponseEntity<ApiResponse<OperationVehicleResponse>>", "Link catalog vehicle"),
            ("assignGuide", "public", "ResponseEntity<ApiResponse<OperationVehicleResponse>>", "Assign guide"),
            ("placeGuide", "public", "ResponseEntity<ApiResponse<OperationVehicleResponse>>", "Place guide"),
            ("clearGuidePlacement", "public", "ResponseEntity<ApiResponse<OperationVehicleResponse>>", "Clear guide"),
            ("assignTracker", "public", "ResponseEntity<ApiResponse<OperationVehicleResponse>>", "Assign tracker"),
        ],
    },
    {
        "name": "RosterController",
        "purpose": "Imports and maintains booking roster students, medical data, and accompanying adults.",
        "attrs": [
            ("rosterImportService", "RosterImportService", "Spreadsheet import"),
            ("rosterStudentQueryService", "RosterStudentQueryService", "Student queries"),
            ("rosterStudentCommandService", "RosterStudentCommandService", "Student commands"),
            ("accompanyingQueryService", "AccompanyingQueryService", "Accompanying queries"),
            ("accompanyingService", "BookingRosterAccompanyingService", "Accompanying commands"),
            ("authorizationService", "RosterAuthorizationService", "Roster authz"),
            ("bookingRepository", "BookingRepository", "Booking lookup"),
            ("operationPlanRepository", "OperationPlanRepository", "Plan lookup"),
            ("medicalService", "RosterStudentMedicalService", "Medical upsert"),
            ("templateDownloadService", "RosterTemplateDownloadService", "Template download"),
        ],
        "methods": [
            ("importRoster", "public", "ResponseEntity<ApiResponse<RosterImportResponse>>", "Import spreadsheet"),
            ("getImportStatus", "public", "ResponseEntity<ApiResponse<RosterImportResponse>>", "Import batch status"),
            ("listStudents", "public", "ResponseEntity<ApiResponse<RosterStudentPageResponse>>", "Page students"),
            ("createStudent", "public", "ResponseEntity<ApiResponse<RosterStudentResponse>>", "Add student"),
            ("updateStudent", "public", "ResponseEntity<ApiResponse<RosterStudentResponse>>", "Update student"),
            ("deleteStudent", "public", "ResponseEntity<ApiResponse<Void>>", "Delete student"),
            ("upsertStudentMedical", "public", "ResponseEntity<ApiResponse<RosterStudentMedicalResponse>>", "Upsert medical"),
            ("listAccompanying", "public", "ResponseEntity<ApiResponse<List<AccompanyingAdultResponse>>>", "List accompanying"),
            ("createAccompanying", "public", "ResponseEntity<ApiResponse<AccompanyingAdultResponse>>", "Add accompanying"),
            ("downloadTemplate", "public", "ResponseEntity<byte[]>", "Download import template"),
        ],
    },
    {
        "name": "AttendanceSessionController",
        "purpose": "Field attendance sessions, pre-trip checklist, vehicle inspection OTP, overrides, and close.",
        "attrs": [
            ("attendanceSessionService", "AttendanceSessionService", "Session lifecycle"),
            ("vehicleInspectionService", "VehicleInspectionService", "Vehicle inspection OTP/confirm"),
        ],
        "methods": [
            ("listActiveTours", "public", "ApiResponse<List<ActiveAttendanceTourResponse>>", "Active tours"),
            ("listUpcomingTours", "public", "ApiResponse<List<ActiveAttendanceTourResponse>>", "Upcoming tours"),
            ("listTourHistory", "public", "ApiResponse<List<ActiveAttendanceTourResponse>>", "Tour history"),
            ("listActiveTourStudents", "public", "ApiResponse<List<ActiveAttendanceStudentResponse>>", "Tour students"),
            ("listActiveTourCheckpoints", "public", "ApiResponse<List<ActiveAttendanceCheckpointResponse>>", "Checkpoints"),
            ("getActiveTourItinerary", "public", "ApiResponse<ActiveAttendanceItineraryResponse>", "Itinerary"),
            ("getPreTripChecklist", "public", "ApiResponse<PreTripChecklistResponse>", "Pre-trip checklist"),
            ("updatePreTripChecklist", "public", "ApiResponse<PreTripChecklistResponse>", "Update checklist"),
            ("completeCheckpoint", "public", "ApiResponse<CompleteCheckpointResponse>", "Complete checkpoint"),
            ("sendVehicleInspectionOtp", "public", "ApiResponse<VehicleInspectionOtpResponse>", "Send inspection OTP"),
            ("confirmVehicleInspection", "public", "ApiResponse<VehicleInspectionConfirmResponse>", "Confirm inspection"),
            ("listActiveTourSessions", "public", "ApiResponse<List<ActiveAttendanceSessionResponse>>", "Active sessions"),
            ("startSession", "public", "ApiResponse<StartAttendanceSessionResponse>", "Start session"),
            ("getResults", "public", "ApiResponse<AttendanceSessionResultsResponse>", "Session results"),
            ("overrideRecord", "public", "ApiResponse<AttendanceRecordResponse>", "Override record"),
            ("closeSession", "public", "ApiResponse<CloseAttendanceSessionResponse>", "Close session"),
        ],
    },
    {
        "name": "FaceVectorController",
        "purpose": "Face enrollment, search, offline templates, and face-attendance capture gated by FACE consent.",
        "attrs": [("faceVectorService", "FaceVectorService", "Face vector application service")],
        "methods": [
            ("getStatus", "public", "ApiResponse<FaceStatusResponse>", "Enrollment status"),
            ("enroll", "public", "ApiResponse<FaceEnrollmentResponse>", "Enroll embedding"),
            ("enrollImage", "public", "ApiResponse<FaceEnrollmentResponse>", "Enroll from image"),
            ("enrollMultiAngle", "public", "ApiResponse<MultiAngleFaceEnrollmentResponse>", "Multi-angle enroll"),
            ("updateMultiAngle", "public", "ApiResponse<MultiAngleFaceEnrollmentResponse>", "Update multi-angle"),
            ("search", "public", "ApiResponse<List<FaceSearchResult>>", "Search by face"),
            ("listStudentsNeedingFaceEnroll", "public", "ApiResponse<List<FaceNeedsEnrollStudentResponse>>", "Needs enroll"),
            ("listOfflineTemplates", "public", "ApiResponse<List<OfflineFaceTemplateResponse>>", "Offline templates"),
            ("captureAttendance", "public", "ApiResponse<FaceAttendanceCaptureResponse>", "Capture attendance"),
            ("captureAttendanceImage", "public", "ApiResponse<FaceAttendanceCaptureResponse>", "Capture from image"),
        ],
    },
    {
        "name": "TourMediaController",
        "purpose": "Uploads tour media to object storage and supports moderation / face-processing hooks.",
        "attrs": [("tourMediaService", "TourMediaService", "Media service")],
        "methods": [
            ("uploadAsAccompanyingParent", "public", "ApiResponse<MediaUploadResponse>", "Upload as accompanying parent"),
            ("uploadBatch", "public", "ApiResponse<List<MediaUploadResponse>>", "Batch upload media"),
            ("getTourTimeline", "public", "ApiResponse<Page<MediaItemResponse>>", "Tour media timeline"),
            ("getMedia", "public", "ApiResponse<MediaItemResponse>", "Get media item"),
            ("updateMedia", "public", "ApiResponse<MediaItemResponse>", "Update media metadata"),
            ("toggleLike", "public", "ApiResponse<MediaItemResponse>", "Toggle like"),
            ("addComment", "public", "ApiResponse<MediaItemResponse>", "Add comment"),
            ("getReviewQueue", "public", "ApiResponse<Page<MediaItemResponse>>", "Moderation queue"),
            ("moderate", "public", "ApiResponse<MediaItemResponse>", "Moderate media"),
            ("retryFaceProcessing", "public", "ApiResponse<MediaItemResponse>", "Retry face processing"),
            ("hideByPolicy", "public", "ApiResponse<MediaItemResponse>", "Hide by policy"),
            ("deleteByPolicy", "public", "ApiResponse<MediaItemResponse>", "Delete by policy"),
        ],
    },
    {
        "name": "LivestreamController",
        "purpose": "Starts/stops LiveKit livestreams and issues guide/viewer tokens plus replay URLs.",
        "attrs": [("livestreamService", "LivestreamService", "Livestream orchestration")],
        "methods": [
            ("getGuideSetupOptions", "public", "ApiResponse<GuideLivestreamSetupOptionsResponse>", "Guide setup"),
            ("startLivestream", "public", "ApiResponse<LivestreamTokenResponse>", "Start stream"),
            ("stopLivestream", "public", "ApiResponse<Void>", "Stop stream"),
            ("watchLivestream", "public", "ApiResponse<LivestreamTokenResponse>", "Viewer token"),
            ("getActiveLivestreamSessions", "public", "ApiResponse<List<LivestreamSessionResponse>>", "Active sessions"),
            ("getSessionInfo", "public", "ApiResponse<LivestreamSessionResponse>", "Session info"),
            ("sendInteraction", "public", "ApiResponse<LivestreamInteractionResponse>", "Send interaction"),
            ("getInteractions", "public", "ApiResponse<Page<LivestreamInteractionResponse>>", "List interactions"),
            ("getRecentReplays", "public", "ApiResponse<List<ReplaySessionResponse>>", "Recent replays"),
            ("getReplaySessions", "public", "ApiResponse<List<ReplaySessionResponse>>", "Replay sessions"),
            ("getReplayPresignedUrl", "public", "ApiResponse<ReplayUrlResponse>", "Replay URL"),
        ],
    },
    {
        "name": "IncidentController",
        "purpose": "Field incident reporting including missing-student fast path and evidence attachment.",
        "attrs": [("incidentService", "IncidentService", "Incident domain service")],
        "methods": [
            ("create", "public", "ResponseEntity<ApiResponse<IncidentReportResponse>>", "Create incident"),
            ("attachEvidence", "public", "ResponseEntity<ApiResponse<IncidentEvidenceResponse>>", "Attach evidence meta"),
            ("uploadEvidenceFile", "public", "ResponseEntity<ApiResponse<IncidentEvidenceFileResponse>>", "Upload evidence file"),
            ("missingStudent", "public", "ResponseEntity<ApiResponse<IncidentReportResponse>>", "Missing student"),
            ("findById", "public", "ResponseEntity<ApiResponse<IncidentReportResponse>>", "Get incident"),
            ("listByTour", "public", "ResponseEntity<ApiResponse<List<IncidentSummaryResponse>>>", "List by tour"),
            ("listMine", "public", "ResponseEntity<ApiResponse<List<IncidentSummaryResponse>>>", "List mine"),
            ("listByStudent", "public", "ResponseEntity<ApiResponse<List<IncidentSummaryResponse>>>", "List by student"),
        ],
    },
    {
        "name": "NotificationController",
        "purpose": "Lists notifications, SSE stream, mark-read, and FCM device token registration.",
        "attrs": [
            ("notificationService", "NotificationService", "Notification queries/commands"),
            ("realtimePublisher", "NotificationRealtimePublisher", "SSE/realtime fan-out"),
            ("deviceTokenService", "DeviceTokenService", "FCM device tokens"),
        ],
        "methods": [
            ("list", "public", "ApiResponse<NotificationPageResponse>", "Paged list"),
            ("unreadCount", "public", "ApiResponse<UnreadCountResponse>", "Unread count"),
            ("stream", "public", "SseEmitter", "SSE stream"),
            ("markRead", "public", "ApiResponse<NotificationResponse>", "Mark one read"),
            ("markAllRead", "public", "ApiResponse<Map<String, Long>>", "Mark all read"),
            ("registerDeviceToken", "public", "ApiResponse<Map<String, Object>>", "Register FCM token"),
            ("unregisterDeviceToken", "public", "ApiResponse<Map<String, Object>>", "Unregister token"),
        ],
    },
    {
        "name": "TelemetryController",
        "purpose": "Ingests GPS/LBS telemetry (single, batch, legacy) with device credential verification.",
        "attrs": [("telemetryIngestService", "TelemetryIngestService", "Ingest + HMAC verification")],
        "methods": [
            ("ingestTelemetry", "public", "ApiResponse<TelemetryIngestResponse>", "Ingest v2 telemetry"),
            ("ingestBatch", "public", "ApiResponse<List<TelemetryIngestResponse>>", "Batch ingest"),
            ("ingestLegacy", "public", "ApiResponse<TelemetryIngestResponse>", "Legacy ingest"),
        ],
    },
    {
        "name": "TrackingOperationController",
        "purpose": "Operation-centric tracking snapshots, staff claim, and operations listing for ops console.",
        "attrs": [
            ("trackingSnapshotService", "TrackingSnapshotService", "Latest positions"),
            ("trackingStaffService", "TrackingStaffService", "Staff claim"),
            ("trackingOperationQueryService", "TrackingOperationQueryService", "Operations query"),
        ],
        "methods": [
            ("snapshot", "public", "ApiResponse<TrackingSnapshotResponse>", "Snapshot"),
            ("operations", "public", "ApiResponse<Map<String, Object>>", "List operations"),
            ("claim", "public", "ApiResponse<StaffClaimResponse>", "Staff claim"),
            ("staff", "public", "ApiResponse<String>", "Staff listing"),
        ],
    },
    {
        "name": "VehicleJourneyController",
        "purpose": "Records vehicle journey start, departure, arrival, and status updates for an operation.",
        "attrs": [("vehicleJourneyService", "VehicleJourneyService", "Journey lifecycle")],
        "methods": [
            ("startJourney", "public", "ApiResponse<VehicleJourney>", "Start journey"),
            ("updateJourneyStatus", "public", "ApiResponse<VehicleJourney>", "Update status"),
            ("getJourneys", "public", "ApiResponse<List<VehicleJourney>>", "List journeys"),
            ("confirmDeparture", "public", "ApiResponse<VehicleJourney>", "Confirm departure"),
            ("confirmArrival", "public", "ApiResponse<VehicleJourney>", "Confirm arrival"),
        ],
    },
    {
        "name": "SchoolRepresentativeRegistrationController",
        "purpose": "Public school-representative registration with phone OTP and Map4D place helpers.",
        "attrs": [
            ("registrationService", "SchoolRepresentativeRegistrationService", "Registration workflow"),
            ("map4dClient", "Map4dClient", "Map4D place APIs"),
            ("rateLimitService", "RateLimitService", "Abuse rate limiting"),
        ],
        "methods": [
            ("submitRegistration", "public", "ResponseEntity<RegistrationRequestResponse>", "Submit registration"),
            ("verifyPhoneOtp", "public", "ResponseEntity<RegistrationRequestResponse>", "Verify phone OTP"),
            ("getStatus", "public", "ResponseEntity<RegistrationStatusResponse>", "Registration status"),
            ("autocompletePlace", "public", "ResponseEntity<ApiResponse<Map<String, Object>>>", "Place autocomplete"),
            ("placeDetails", "public", "ResponseEntity<ApiResponse<Map<String, Object>>>", "Place details"),
        ],
    },
    {
        "name": "BlogPostController",
        "purpose": "Admin CRUD and publish/archive lifecycle for marketing blog posts.",
        "attrs": [("blogPostService", "BlogPostService", "Blog post service")],
        "methods": [
            ("create", "public", "ResponseEntity<ApiResponse<BlogPostResponse>>", "Create post"),
            ("findAll", "public", "ApiResponse<List<BlogPostResponse>>", "List posts"),
            ("findById", "public", "ApiResponse<BlogPostResponse>", "Get post"),
            ("update", "public", "ApiResponse<BlogPostResponse>", "Update post"),
            ("publish", "public", "ApiResponse<BlogPostResponse>", "Publish post"),
            ("archive", "public", "ApiResponse<BlogPostResponse>", "Archive post"),
        ],
    },
    {
        "name": "TourClosingController",
        "purpose": "Tour-closing checklist, device return/inspect, report generation, and complete-tour.",
        "attrs": [
            ("tourClosingService", "TourClosingService", "Closing workflow"),
            ("operationPlanActorResolver", "OperationPlanActorResolver", "Actor resolution"),
        ],
        "methods": [
            ("getChecklist", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Get checklist"),
            ("readyCheck", "public", "ResponseEntity<ApiResponse<ClosingReadyCheckResponse>>", "Closing ready check"),
            ("confirmFinalAttendance", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Final attendance"),
            ("confirmHandover", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Confirm handover"),
            ("returnDevices", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Return devices"),
            ("inspectDevices", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Inspect devices"),
            ("refreshIncidents", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Refresh incidents"),
            ("completeTour", "public", "ResponseEntity<ApiResponse<CompleteTourResponse>>", "Complete tour"),
            ("generateReport", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Generate report"),
            ("exportReport", "public", "ResponseEntity<byte[]>", "Export report"),
            ("approveReport", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Approve report"),
            ("rejectReport", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Reject report"),
            ("submitFeedback", "public", "ResponseEntity<ApiResponse<TourClosingChecklistResponse>>", "Submit feedback"),
        ],
    },
    {
        "name": "TourPackageController",
        "purpose": "Tour catalog package CRUD, publish lifecycle, itinerary items, images, and tags.",
        "attrs": [
            ("tourPackageService", "TourPackageService", "Catalog service"),
            ("actorResolver", "TourCatalogActorResolver", "Catalog actor"),
            ("objectMapper", "ObjectMapper", "JSON mapping for multipart"),
        ],
        "methods": [
            ("create", "public", "ResponseEntity<ApiResponse<TourPackageResponse>>", "Create package"),
            ("createWithImages", "public", "ResponseEntity<ApiResponse<TourPackageResponse>>", "Create with images"),
            ("findAll", "public", "ResponseEntity<ApiResponse<List<TourPackageResponse>>>", "List packages"),
            ("findById", "public", "ResponseEntity<ApiResponse<TourPackageResponse>>", "Get package"),
            ("update", "public", "ResponseEntity<ApiResponse<TourPackageResponse>>", "Update package"),
            ("publish", "public", "ResponseEntity<ApiResponse<TourPackageResponse>>", "Publish"),
            ("deactivate", "public", "ResponseEntity<ApiResponse<TourPackageResponse>>", "Deactivate"),
            ("reactivate", "public", "ResponseEntity<ApiResponse<TourPackageResponse>>", "Reactivate"),
            ("archive", "public", "ResponseEntity<ApiResponse<TourPackageResponse>>", "Archive"),
            ("addItineraryItem", "public", "ResponseEntity<ApiResponse<TourPackageItineraryItemResponse>>", "Add itinerary"),
            ("findImages", "public", "ResponseEntity<ApiResponse<List<TourPackageImageResponse>>>", "List images"),
            ("addImages", "public", "ResponseEntity<ApiResponse<List<TourPackageImageResponse>>>", "Add images"),
        ],
    },
    {
        "name": "TrackerController",
        "purpose": "Registers and manages GPS/LBS tracker inventory (code lookup and status changes).",
        "attrs": [("service", "TrackerService", "Tracker inventory service")],
        "methods": [
            ("register", "public", "ResponseEntity<ApiResponse<TrackerResponse>>", "Register device"),
            ("findAll", "public", "ResponseEntity<ApiResponse<List<TrackerResponse>>>", "List devices"),
            ("findById", "public", "ResponseEntity<ApiResponse<TrackerResponse>>", "Get by id"),
            ("findByCode", "public", "ResponseEntity<ApiResponse<TrackerResponse>>", "Get by device code/QR"),
            ("changeStatus", "public", "ResponseEntity<ApiResponse<TrackerResponse>>", "Change status"),
        ],
    },
    {
        "name": "ProfileController",
        "purpose": "Returns and updates the authenticated user's own profile.",
        "attrs": [("profileService", "ProfileService", "Profile service")],
        "methods": [
            ("getOwnProfile", "public", "ApiResponse<AccountResponse>", "Get own profile"),
            ("updateOwnProfile", "public", "ApiResponse<AccountResponse>", "Update own profile"),
        ],
    },
    {
        "name": "AuthorizationRecordController",
        "purpose": "Lists authorization records and supports restricted staff/school paper paths where still enabled.",
        "attrs": [
            ("authorizationRecordService", "AuthorizationRecordService", "Authorization records"),
            ("bookingActorResolver", "BookingActorResolver", "Actor resolution"),
        ],
        "methods": [
            ("list", "public", "ResponseEntity<ApiResponse<List<AuthorizationRecordResponse>>>", "List records"),
            ("recordByStaff", "public", "ResponseEntity<ApiResponse<List<AuthorizationRecordResponse>>>", "Staff record path"),
            ("recordBySchool", "public", "ResponseEntity<ApiResponse<List<AuthorizationRecordResponse>>>", "School record path"),
        ],
    },
    {
        "name": "TrackingRealtimeController",
        "purpose": "Issues short-lived realtime tickets and streams tracking updates over SSE.",
        "attrs": [
            ("ticketService", "TrackingRealtimeTicketService", "Ticket issuer"),
            ("trackingSseService", "TrackingSseService", "SSE stream service"),
        ],
        "methods": [
            ("createTicket", "public", "ApiResponse<RealtimeTicketResponse>", "Create stream ticket"),
            ("stream", "public", "SseEmitter", "Open SSE stream"),
        ],
    },
]

SERVICES_SPEC = [
    {
        "name": "AuthService",
        "purpose": "Implements credential and OAuth login, token refresh/logout, registration and password reset.",
        "methods": [
            ("login", "Authenticate username/password and issue tokens"),
            ("googleLogin", "Verify Google ID token and issue tokens"),
            ("refresh", "Rotate refresh/access tokens"),
            ("logout", "Revoke refresh token"),
            ("session", "Build session DTO for current account"),
            ("register", "Create account after OTP verification"),
            ("resetPassword", "Set new password after OTP"),
            ("sendRegisterOtp", "Send registration OTP"),
            ("sendPasswordResetOtp", "Send reset OTP"),
        ],
    },
    {
        "name": "BookingServiceImpl",
        "purpose": "Implements booking create/claim/decline/cancel transitions and history queries.",
        "methods": [
            ("create", "Create booking and initial version"),
            ("claim", "Assign sales owner"),
            ("decline", "Decline booking"),
            ("recordRejection", "Store rejection reason"),
            ("cancel", "Cancel booking with reason"),
            ("findAll", "List for actor"),
            ("findById", "Detail with authorization"),
            ("findHistory", "Status history"),
        ],
    },
    {
        "name": "ContractServiceImpl",
        "purpose": "Contract draft, signed upload, VietOCR amount extraction, review, and finalize creating operation plan.",
        "methods": [
            ("createDraft", "Create draft from booking version"),
            ("attachSignedFile", "Store signed PDF in S3"),
            ("extractAmounts", "OCR extract commercial amounts"),
            ("confirmAmounts", "Confirm extracted amounts"),
            ("submitReview", "Submit to tour manager"),
            ("finalizeSignedContract", "Finalize and spawn operation plan"),
            ("updateClauses", "Update contract clauses"),
            ("export", "Export contract document"),
        ],
    },
    {
        "name": "OperationPlanServiceImpl",
        "purpose": "Operation-plan state machine including READY gates, roster confirm, start and complete.",
        "methods": [
            ("claim", "Claim plan from queue"),
            ("submit", "Submit for review"),
            ("review", "Manager review decision"),
            ("lock", "Lock to READY after gate validation"),
            ("readyCheck", "Evaluate READY gates"),
            ("confirmRoster", "Confirm roster"),
            ("start", "Start IN_PROGRESS"),
            ("complete", "Complete plan"),
        ],
    },
    {
        "name": "ParentConsentInvitationService",
        "purpose": "Dispatches consent packages and processes public OTP-gated FACE consent submissions.",
        "methods": [
            ("dispatch", "Create invitations and notify parents"),
            ("statuses", "Aggregate consent statuses"),
            ("open", "Open invitation by token"),
            ("sendOtp", "Send OTP for public submit"),
            ("submit", "Verify OTP and persist decisions"),
        ],
    },
    {
        "name": "TelemetryIngestService",
        "purpose": "Verifies device credentials (HMAC v2) and persists telemetry events for tracking.",
        "methods": [
            ("ingest", "Ingest single telemetry payload"),
            ("ingestBatch", "Ingest batch payloads"),
            ("verifyHmacV2", "Validate HMAC signature and credentialRef"),
        ],
    },
    {
        "name": "AttendanceSessionService",
        "purpose": "Starts/closes attendance sessions and applies manual overrides to records.",
        "methods": [
            ("startSession", "Open attendance session"),
            ("getResults", "Session results"),
            ("overrideRecord", "Manual override"),
            ("closeSession", "Close session"),
            ("listActiveTours", "Tours available for attendance"),
        ],
    },
    {
        "name": "FaceVectorService",
        "purpose": "Enrolls embeddings via InsightFace and captures face attendance under ConsentGateService.",
        "methods": [
            ("enroll", "Enroll embedding"),
            ("enrollMultiAngle", "Multi-angle enrollment"),
            ("captureAttendance", "Match face into attendance record"),
            ("search", "1:N face search"),
            ("getStatus", "Enrollment status"),
        ],
    },
    {
        "name": "ConsentGateService",
        "purpose": "Enforces FACE_ATTENDANCE authorization before enrollment or face capture.",
        "methods": [
            ("assertFaceGranted", "Throw if FACE not GRANTED"),
            ("assertConsentOpen", "Validate invitation still open"),
        ],
    },
    {
        "name": "FaceConsentDeadlineService",
        "purpose": "Auto-declines pending FACE consent rows whose package deadlineAt has passed.",
        "methods": [
            ("autoDeclineExpired", "Find expired PENDING FACE and mark DENIED"),
        ],
    },
    {
        "name": "OperationPlanReadyValidator",
        "purpose": "Evaluates READY gates (consent, roster, vehicles, insurance, trackers, etc.) before lock.",
        "methods": [
            ("validateReadyGates", "Return ReadyCheckResponse with per-gate results"),
            ("validateForSubmit", "Lighter checks before submit"),
        ],
    },
    {
        "name": "TourMediaService",
        "purpose": "Uploads media to S3, triggers optional face tagging, and applies moderation policies.",
        "methods": [
            ("upload", "Store media + metadata"),
            ("listByTour", "List media for tour"),
            ("requestFaceProcessing", "Queue face matching"),
            ("hideByPolicy", "Hide media"),
            ("deleteByPolicy", "Delete media"),
        ],
    },
    {
        "name": "IncidentServiceImpl",
        "purpose": "Creates field incidents, missing-student alerts, escalation and resolution.",
        "methods": [
            ("create", "Create incident"),
            ("missingStudent", "Fast-path missing student"),
            ("attachEvidence", "Attach evidence"),
            ("escalate", "Escalate severity/owner"),
            ("resolve", "Resolve incident"),
        ],
    },
    {
        "name": "NotificationService",
        "purpose": "Creates notifications, queries recipient inboxes, and marks read state.",
        "methods": [
            ("create", "Create notification + recipients"),
            ("list", "Paged inbox"),
            ("unreadCount", "Unread counter"),
            ("markRead", "Mark one read"),
            ("markAllRead", "Mark all read"),
        ],
    },
    {
        "name": "DeviceRegistryService",
        "purpose": "Resolves GPS device credentials by credentialRef/QR for telemetry and assignment.",
        "methods": [
            ("resolveCredential", "Resolve credentialRef to device secret"),
            ("resolveByQr", "Resolve device by QR/code"),
        ],
    },
    {
        "name": "TrackerAssignmentService",
        "purpose": "Assigns trackers to operation targets and supports QR-based field replacement.",
        "methods": [
            ("assign", "Create active assignment"),
            ("replaceByQr", "Replace device via QR scan"),
            ("release", "Release assignment"),
        ],
    },
]


def render_attr_table(attrs):
    lines = [
        "| No | Name | Description |",
        "|---:|---|---|",
    ]
    for i, (name, typ, purpose) in enumerate(attrs, 1):
        lines.append(f"| {i} | {name} | Visibility: private / Type: {typ} / Purpose: {purpose} |")
    return "\n".join(lines)


def render_method_table(methods):
    lines = [
        "| No | Name | Description |",
        "|---:|---|---|",
    ]
    for i, m in enumerate(methods, 1):
        if len(m) == 4:
            name, vis, typ, purpose = m
            lines.append(f"| {i} | {name} | Visibility: {vis} / Type: {typ} / Purpose: {purpose} |")
        else:
            name, purpose = m
            lines.append(f"| {i} | {name} | Visibility: public / Purpose: {purpose} |")
    return "\n".join(lines)


def render_feature_section(idx: int, feat: dict) -> str:
    n = idx
    title = feat["title"]
    parts = [f"### 2.{n} {title}", "", f"#### 2.{n}.1 Class Diagram", ""]
    parts.append(puml_block(class_diagram_full(f"{title} Class Diagram", feat["classes"], feat.get("relations"))))
    parts.append(f"#### 2.{n}.2 Sequence Diagram")
    parts.append("")
    parts.append(puml_block(build_rich_seq(feat)))
    return "\n".join(parts)


def package_desc_table(rows):
    lines = ["| No | Package | Description |", "|---:|---|---|"]
    for i, (name, desc) in enumerate(rows, 1):
        lines.append(f"| {i} | `{name}` | {desc} |")
    return "\n".join(lines)


API_FEATURE_PACKAGES = [
    ("aiassistant", "AI chatbot conversations and admin knowledge tools"),
    ("analytics", "Operational analytics endpoints"),
    ("appdistribution", "Public mobile app distribution links"),
    ("attendance", "Attendance sessions, checklist, vehicle inspection"),
    ("authorization", "Authorization records and parent FACE consent"),
    ("booking", "Bookings, versions, and contracts"),
    ("consent", "Consent-related helpers"),
    ("contact", "Public/admin contact configuration"),
    ("document", "Document metadata handling"),
    ("facevector", "Face enrollment and face attendance capture"),
    ("identity", "Auth, profile, anonymization, managed schools"),
    ("incident", "Field incident reporting"),
    ("livestream", "LiveKit livestream sessions"),
    ("media", "Tour media upload and moderation hooks"),
    ("notification", "In-app notifications and device tokens"),
    ("offline", "Offline sync endpoints"),
    ("parent", "Parent invitations, child links, field invitations"),
    ("profile", "User profile feature glue"),
    ("retention", "Data retention policies"),
    ("roster", "Roster import and student/accompanying management"),
    ("schoolregistration", "Public school search and representative registration"),
    ("search", "Search integrations"),
    ("tour", "Tour-facing feature helpers"),
    ("tourclosing", "Tour closing checklist and completion"),
    ("tracking", "Telemetry, journeys, realtime tracking"),
]

API_MGMT_PACKAGES = [
    ("account", "Account administration"),
    ("activity", "Activity templates"),
    ("admin", "Admin management and S3 admin tools"),
    ("auditlog", "Audit log management"),
    ("blog", "Blog posts and public blog APIs"),
    ("contract", "Contract management helpers (management layer)"),
    ("destination", "Destination catalog"),
    ("gpsdevice", "GPS tracker inventory (TrackerController)"),
    ("incidentreview", "Incident management/review queue"),
    ("invoice", "Invoice management"),
    ("mediareview", "Media review queue"),
    ("operationplan", "Operation plans, vehicles, insurance, prep tasks"),
    ("report", "Operational reports"),
    ("rolepermission", "Roles and permissions"),
    ("sales", "Sales management views"),
    ("school", "School management"),
    ("systemconfig", "System configuration"),
    ("tourcatalog", "Tour packages catalog"),
    ("tourguide", "Tour guide management"),
    ("transportsupplier", "Transport providers and vehicles"),
]

API_INTEG_PACKAGES = [
    ("email", "Email sending adapters"),
    ("face", "Face recognition client facades"),
    ("gemini", "Gemini AI client"),
    ("insightface", "InsightFace service client"),
    ("kafka", "Kafka producers/consumers"),
    ("livestream", "LiveKit integration"),
    ("mail", "Mail templates/transport"),
    ("map", "Map provider abstractions"),
    ("map4d", "Map4D places/geocoding"),
    ("oauth", "OAuth/Google token verification"),
    ("openai", "OpenAI client"),
    ("search", "Search engine integration"),
    ("sms", "SMS gateway"),
    ("storage", "S3/object storage"),
    ("vietocr", "VietOCR contract amount extraction"),
]

WEB_FEATURES = [
    ("activity", "Activity management UI"),
    ("ai-assistant", "AI assistant chat UI"),
    ("analytics", "Analytics dashboards"),
    ("attendance", "Attendance monitoring (web)"),
    ("auth", "Login/register/session UI"),
    ("blog", "Blog authoring and public pages"),
    ("booking", "School booking and sales workflows"),
    ("consent", "Consent status and dispatch UI"),
    ("dashboard", "Role dashboards"),
    ("destination", "Destination catalog UI"),
    ("document", "Document management UI"),
    ("face-ops", "Face operations console"),
    ("identity", "Identity/account admin UI"),
    ("incident", "Incident review UI"),
    ("legal", "Legal pages"),
    ("livestream", "Livestream ops UI"),
    ("marketing", "Marketing landing content"),
    ("media", "Media moderation UI"),
    ("notification", "Notification center"),
    ("operation-plan", "Operation plan workspace"),
    ("profile", "User profile settings"),
    ("resource", "Shared resource screens"),
    ("roster", "Roster import/edit UI"),
    ("school", "School management UI"),
    ("tourpackage", "Tour package catalog UI"),
    ("tracking", "Realtime tracking map UI"),
]

MOBILE_FEATURES = [
    ("ai_assistant", "In-app AI assistant"),
    ("attendance", "Guide/teacher attendance flows"),
    ("auth", "Mobile authentication"),
    ("child-linking", "Parent-child linking"),
    ("consent", "Consent-related mobile screens"),
    ("document", "Document viewing"),
    ("face_attendance", "Face capture attendance"),
    ("guide", "Tour guide home/tools"),
    ("identity", "Identity/profile glue"),
    ("incident", "Field incident reporting"),
    ("livestream", "Start/watch livestream"),
    ("media", "Tour media capture/upload"),
    ("newsfeed", "News/blog feed"),
    ("notification", "Push/in-app notifications"),
    ("offline_sync", "Offline sync"),
    ("parent", "Parent home and trip views"),
    ("profile", "Profile settings"),
    ("teacher", "Teacher tools"),
    ("tour", "Tour detail screens"),
    ("tour_closing", "Tour closing mobile steps"),
    ("tracking", "Field tracking / QR replace"),
    ("vehicle_inspection", "Vehicle inspection checklist"),
]


def build_architecture_puml() -> str:
    return puml_block(
        """
@startuml
title VentourKids System Architecture
skinparam componentStyle rectangle
skinparam shadowing false

actor Parent
actor "School Rep / Sales / Ops / Admin" as WebUser
actor "Guide / Teacher" as FieldUser
node "GPS/LBS Device" as Device

rectangle "VentourKids Web\\n(React / Vite)" as Web
rectangle "VentourKids Mobile\\n(Flutter)" as Mobile
rectangle "Spring Boot API\\n(com.ventourkids)" as API

database "PostgreSQL" as PG
database "Redis" as Redis
queue "Kafka" as Kafka
queue "MQTT Broker" as MQTT

rectangle "AWS S3" as S3
rectangle "LiveKit" as LiveKit
rectangle "InsightFace" as InsightFace
rectangle "FCM" as FCM
rectangle "Map4D" as Map4D
rectangle "OpenAI / Gemini" as AI
rectangle "SMTP / SMS" as Notify
rectangle "VietOCR" as VietOCR

WebUser --> Web
Parent --> Mobile
Parent --> Web : public consent page
FieldUser --> Mobile
Mobile --> API
Web --> API
Device --> API : HTTPS telemetry
Device --> MQTT : optional MQTT telemetry
MQTT --> API

API --> PG
API --> Redis
API --> Kafka
API --> S3
API --> LiveKit
API --> InsightFace
API --> FCM
API --> Map4D
API --> AI
API --> Notify
API --> VietOCR

note right of API
Web React + Mobile Flutter clients
call Spring Boot REST/SSE APIs.
Integrations: Postgres, Redis, MQTT,
S3, LiveKit, InsightFace, FCM,
Map4D, OpenAI, SMTP/SMS, VietOCR, Kafka.
end note
@enduml
"""
    )


def build_api_package_puml() -> str:
    feat = "\\n".join(p for p, _ in API_FEATURE_PACKAGES)
    mgmt = "\\n".join(p for p, _ in API_MGMT_PACKAGES)
    integ = "\\n".join(p for p, _ in API_INTEG_PACKAGES)
    # PlantUML package listing as components for readability
    lines = [
        "@startuml",
        "title ventourkid-api Package Diagram (com.ventourkids)",
        "skinparam packageStyle rectangle",
        "skinparam shadowing false",
        "left to right direction",
        'component "VentourKidsApplication" as App',
        'package "com.ventourkids" {',
        '  package "features" as F {',
    ]
    for name, _ in API_FEATURE_PACKAGES:
        lines.append(f'    component "{name}" as F_{name}')
    lines.append("  }")
    lines.append('  package "management" as M {')
    for name, _ in API_MGMT_PACKAGES:
        safe = name.replace("-", "_")
        lines.append(f'    component "{name}" as M_{safe}')
    lines.append("  }")
    lines.append('  package "integration" as I {')
    for name, _ in API_INTEG_PACKAGES:
        lines.append(f'    component "{name}" as I_{name}')
    lines.append("  }")
    lines.append('  package "common" as C {')
    for n in ["api", "dto", "exception", "pagination", "util", "validation"]:
        lines.append(f'    component "{n}"')
    lines.append("  }")
    lines.append('  package "config" as CFG {')
    for n in ["openapi", "scheduler", "security", "storage", "web"]:
        lines.append(f'    component "{n}"')
    lines.append("  }")
    lines.append('  package "security" as SEC {')
    for n in ["annotation", "currentuser", "jwt", "permission"]:
        lines.append(f'    component "{n}"')
    lines.append("  }")
    lines.append("}")
    lines += [
        "App --> CFG",
        "App --> C",
        "App --> SEC",
        "App --> F",
        "App --> M",
        "App --> I",
        "F ..> C",
        "F ..> SEC",
        "F ..> I",
        "M ..> C",
        "M ..> SEC",
        "M ..> I",
        "@enduml",
    ]
    return puml_block("\n".join(lines))


def build_web_package_puml() -> str:
    lines = [
        "@startuml",
        "title ventourkid-web Package Diagram (src/features)",
        "skinparam packageStyle rectangle",
        "skinparam shadowing false",
        'package "src" {',
        '  package "features" as WF {',
    ]
    for name, _ in WEB_FEATURES:
        safe = name.replace("-", "_")
        lines.append(f'    component "{name}" as W_{safe}')
    lines += [
        "  }",
        '  package "shared" as WS',
        '  package "app" as WA',
        "}",
        "WA --> WF",
        "WF ..> WS",
        "@enduml",
    ]
    return puml_block("\n".join(lines))


def build_mobile_package_puml() -> str:
    lines = [
        "@startuml",
        "title ventourkid-mobile Package Diagram (lib/features)",
        "skinparam packageStyle rectangle",
        "skinparam shadowing false",
        'package "lib" {',
        '  package "features" as MF {',
    ]
    for name, _ in MOBILE_FEATURES:
        safe = name.replace("-", "_")
        lines.append(f'    component "{name}" as M_{safe}')
    lines += [
        "  }",
        '  package "core" as MC',
        '  package "shared" as MS',
        "}",
        "MF ..> MC",
        "MF ..> MS",
        "@enduml",
    ]
    return puml_block("\n".join(lines))


def build_toc() -> str:
    lines = [
        "# Table of Contents",
        "",
        "- [Record of Changes](#record-of-changes)",
        "- [1. High Level Design](#1-high-level-design)",
        "  - [1.1 Architecture](#11-architecture)",
        "  - [1.2 Package Diagrams](#12-package-diagrams)",
        "  - [1.3 Database Design](#13-database-design)",
        "- [2. Detailed Design](#2-detailed-design)",
    ]
    for i, f in enumerate(FEATURES, 1):
        anchor = f"2{i}-{f['title'].lower().replace(' ', '-')}"
        lines.append(f"  - [2.{i} {f['title']}](#{anchor})")
    lines += [
        "- [3. Class Specifications](#3-class-specifications)",
        "  - [3.1 Controllers](#31-controllers)",
        "  - [3.2 Services](#32-services)",
        "- [4. Integrations and Algorithms](#4-integrations-and-algorithms)",
        "  - [4.1 Integrations](#41-integrations)",
        "  - [4.2 Algorithms](#42-algorithms)",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    db_frag = DB_FRAG.read_text(encoding="utf-8")
    out: list[str] = []

    out.append("# CAPSTONE PROJECT REPORT")
    out.append("")
    out.append("# Report 4 - Software Design Specification")
    out.append("")
    out.append("## VentourKids - Kids' Tour Booking and Monitoring System (KTBMS)")
    out.append("")
    out.append("**Group:** SU26-SEP490_G70  ")
    out.append("**Document:** Software Design Specification (SDS)  ")
    out.append("**Hanoi, August 2026**")
    out.append("")
    out.append("---")
    out.append("")
    out.append(build_toc())
    out.append("---")
    out.append("")
    out.append("# Record of Changes")
    out.append("")
    out.append("| Date | A, M, D | In charge | Change Description |")
    out.append("|---|---|---|---|")
    out.append("| 07/08/2026 | A | G70 | Create complete Report 4 Software Design Specification (SDS) markdown: HLD architecture/packages/DB (58 tables), detailed design for 70 features with class & sequence diagrams, class specifications, integrations and algorithms. |")
    out.append("| 07/08/2026 | M | G70 | Upgrade SDS diagrams (v2): service interfaces/impl, DTO/entity stereotypes, richer PlantUML relations, activate/deactivate sequences with alt/else and opt for all 70 features. |")
    out.append("| 07/08/2026 | M | G70 | Deepen all 70 sequence diagrams to SDS-reference depth: 8–13 lifelines, nested alt/opt/loop, validators/state machines/events/integrations; hand-written flows for auth, booking, READY lock, consent, face, telemetry (`sds_rich_sequences.py`). |")
    out.append("| 08/08/2026 | A | G70 | Add 18 SDS detailed-design features (2.71–2.88): AI chat/knowledge, analytics, tour catalog, offline sync, tour closing handover, tracking alert/SOS, admin RBAC, parent dashboard, insurance verify, roster lock, GPS device/fleet resources. |")
    out.append("| 08/08/2026 | A | G70 | Add 26 SDS detailed-design features (2.89–2.114): tour guide/school master, contract amounts/review, school rejection, staff auth, parent consent/face-link, tour closing devices/report/feedback, attendance checkpoint/pretrip, media like, livestream replay, search, notify tokens, public blog/contact/app distribution, retention/expiry jobs, tracking policy/trail, assign op-plan. |")
    out.append("")
    out.append("*A - Added; M - Modified; D - Deleted*")
    out.append("")
    out.append("---")
    out.append("")
    out.append("# 1. High Level Design")
    out.append("")
    out.append("This section describes the VentourKids high-level architecture, package structure across API/Web/Mobile, and the relational database design derived from `scripts/public_backup.sql`.")
    out.append("")
    out.append("## 1.1 Architecture")
    out.append("")
    out.append("VentourKids is a multi-client system: a **React** web portal, a **Flutter** mobile app, and a **Spring Boot** API backed by **PostgreSQL** and **Redis**, with integrations for **MQTT** telemetry, **AWS S3**, **LiveKit**, **InsightFace**, **FCM**, **Map4D**, **OpenAI**, and **SMTP/SMS**.")
    out.append("")
    out.append("**Figure 1.1 — System Architecture**")
    out.append("")
    out.append(build_architecture_puml())
    out.append("## 1.2 Package Diagrams")
    out.append("")
    out.append("### 1.2.1 API (`com.ventourkids`)")
    out.append("")
    out.append(build_api_package_puml())
    out.append("**Table 1.2.1a — `features` packages**")
    out.append("")
    out.append(package_desc_table(API_FEATURE_PACKAGES))
    out.append("")
    out.append("**Table 1.2.1b — `management` packages**")
    out.append("")
    out.append(package_desc_table(API_MGMT_PACKAGES))
    out.append("")
    out.append("**Table 1.2.1c — `integration` packages**")
    out.append("")
    out.append(package_desc_table(API_INTEG_PACKAGES))
    out.append("")
    out.append("Shared foundation packages: `common` (api, dto, exception, pagination, util, validation), `config` (openapi, scheduler, security, storage, web), and `security` (annotation, currentuser, jwt, permission).")
    out.append("")
    out.append("### 1.2.2 Web (`src/features/*`)")
    out.append("")
    out.append(build_web_package_puml())
    out.append("**Table 1.2.2 — Web feature packages**")
    out.append("")
    out.append(package_desc_table(WEB_FEATURES))
    out.append("")
    out.append("### 1.2.3 Mobile (`lib/features/*`)")
    out.append("")
    out.append(build_mobile_package_puml())
    out.append("**Table 1.2.3 — Mobile feature packages**")
    out.append("")
    out.append(package_desc_table(MOBILE_FEATURES))
    out.append("")
    out.append("## 1.3 Database Design")
    out.append("")
    out.append("The database design below is generated from the PostgreSQL schema dump `scripts/public_backup.sql` and covers **58** application tables in the `public` schema. Each subsection lists columns with PK/FK/UN/NN markers.")
    out.append("")
    out.append(db_frag.strip())
    out.append("")
    out.append("---")
    out.append("")
    out.append("# 2. Detailed Design")
    out.append("")
    out.append("This section provides class and sequence diagrams for each primary feature flow. Class diagrams include service interfaces and implementations, repositories, DTOs/entities, and key validators. Sequence diagrams use activate/deactivate lifelines with nested alt/else/opt/loop fragments, SecurityFilter (when protected), collaborators (validators, state machines, encoders, external clients), PostgreSQL, and ApplicationEventPublisher/NotificationService side effects where applicable. Controllers and public methods align with `ventourkid-api`; UI participants are WebApp, MobileApp, or Mosquitto according to the primary client for that flow.")
    out.append("")

    for i, feat in enumerate(FEATURES, 1):
        out.append(render_feature_section(i, feat))
        out.append("")

    out.append("---")
    out.append("")
    out.append("# 3. Class Specifications")
    out.append("")
    out.append("## 3.1 Controllers")
    out.append("")
    for spec in CONTROLLERS_SPEC:
        out.append(f"### {spec['name']}")
        out.append("")
        out.append(spec["purpose"])
        out.append("")
        out.append("**Attributes**")
        out.append("")
        out.append(render_attr_table(spec["attrs"]))
        out.append("")
        out.append("**Methods**")
        out.append("")
        out.append(render_method_table(spec["methods"]))
        out.append("")

    out.append("## 3.2 Services")
    out.append("")
    for spec in SERVICES_SPEC:
        out.append(f"### {spec['name']}")
        out.append("")
        out.append(spec["purpose"])
        out.append("")
        out.append("**Key Methods**")
        out.append("")
        out.append(render_method_table([(m[0], m[1]) for m in spec["methods"]]))
        out.append("")

    out.append("---")
    out.append("")
    out.append("# 4. Integrations and Algorithms")
    out.append("")
    out.append("## 4.1 Integrations")
    out.append("")

    integrations = [
        ("AWS S3", "Object storage for contracts, media, insurance, evidence, and replays.", "Spring `StorageClient` / AWS SDK via `integration.storage` and admin S3 controllers; multipart uploads return object keys stored in DB metadata."),
        ("MQTT", "Optional device telemetry transport alongside HTTPS ingest.", "Devices publish to MQTT broker; API bridge or device gateway forwards payloads into `TelemetryController` / ingest pipeline."),
        ("LiveKit", "Realtime audio/video rooms for tour livestream.", "`integration.livestream` issues room create/close and participant tokens used by `LivestreamService`."),
        ("InsightFace", "Face embedding and 1:N matching for enrollment/attendance.", "HTTP client under `integration.insightface` / face adapters invoked by `FaceVectorService`."),
        ("FCM", "Push notifications to mobile devices.", "`DeviceTokenService` stores tokens; notification dispatch uses FCM when pushing to registered devices."),
        ("SMTP", "Transactional email (invites, OTP, consent links).", "`integration.email` / `mail` senders used by identity, parent invitation, and consent flows."),
        ("Map4D", "Places autocomplete/geocoding for school registration and maps.", "`Map4dClient` (`integration.map4d`) called from school registration and map features."),
        ("OpenAI", "AI assistant completions (with Gemini as alternate provider).", "`integration.openai` / `gemini` clients used by AI assistant feature modules."),
        ("VietOCR", "OCR extraction of commercial amounts from signed contracts.", "`VietOcrClient` called from `ContractServiceImpl.extractAmounts`."),
        ("SMS", "OTP and invitation SMS to parents/staff.", "`integration.sms` gateway invoked for OTP and invitation dispatch."),
        ("Redis", "Cache, rate limits, refresh-token/session auxiliaries, short-lived tickets.", "Spring Data Redis / custom stores (e.g. rate limit, realtime tickets)."),
        ("Kafka", "Async event streaming between modules where configured.", "`integration.kafka` producers/consumers for decoupled processing."),
        ("PostgreSQL", "System of record for all 58 domain tables.", "Spring Data JPA repositories against `public` schema from `public_backup.sql`."),
    ]
    for name, purpose, method in integrations:
        out.append(f"### {name}")
        out.append("")
        out.append(f"- **Description / Purpose:** {purpose}")
        out.append(f"- **Integration Method:** {method}")
        out.append("")

    out.append("## 4.2 Algorithms")
    out.append("")
    out.append("### 4.2.1 READY gates validation")
    out.append("")
    out.append("`OperationPlanReadyValidator.validateReadyGates(plan)` aggregates boolean gates required before `OperationPlanService.lock` can move a plan to READY. Typical gates include roster confirmation, parent FACE consent coverage (G-CONSENT), vehicle/guide assignment, insurance documents, tracker assignment where required, and other ops checklist items (including G16-style field readiness). `readyCheck` returns a structured `ReadyCheckResponse`; lock fails if any mandatory gate is false.")
    out.append("")
    out.append("### 4.2.2 FACE consent deadline auto-decline")
    out.append("")
    out.append("`FaceConsentDeadlineJob` periodically invokes `FaceConsentDeadlineService.autoDeclineExpired()`. The service queries `authorization_records` (FACE_ATTENDANCE) that remain PENDING past the consent package `deadlineAt`, then persists DENIED (default-deny). Subsequent face enroll/capture calls fail `ConsentGateService.assertFaceGranted`.")
    out.append("")
    out.append("### 4.2.3 Telemetry HMAC v2 verification")
    out.append("")
    out.append("`TelemetryIngestService` resolves `credentialRef` via `DeviceRegistryService`, recomputes an HMAC over the canonical v2 payload fields with the device secret, and compares it to the provided signature. On success the event is stored in `telemetry_events` and published to realtime tracking consumers; on failure the ingest is rejected without persisting position data.")
    out.append("")
    out.append("---")
    out.append("")
    out.append("# End of Report 4 - Software Design Specification")
    out.append("")

    text = "\n".join(out)
    OUT.write_text(text, encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"bytes={OUT.stat().st_size}")
    print(f"lines={text.count(chr(10)) + 1}")


if __name__ == "__main__":
    main()
