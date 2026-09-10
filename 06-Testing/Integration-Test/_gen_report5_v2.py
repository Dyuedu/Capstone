# -*- coding: utf-8 -*-
"""Generate Report5_Integration_Tests_v2.xlsx from v1 layout + 114 UC catalog."""
from __future__ import annotations

import shutil
from copy import copy
from datetime import date
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from _gen_v2_extra import EXTRA, UC_114

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Report5_Integration_Tests.xlsx"
DST = ROOT / "Report5_Integration_Tests_v2.xlsx"
# If v2 is open in Excel/Cursor, write beside it then user can replace.
DST_FALLBACK = ROOT / "Report5_Integration_Tests_v2_regen.xlsx"

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
GROUP_FILL = PatternFill("solid", fgColor="D6EAF8")
GROUP_FONT = Font(name="Calibri", size=11, bold=True, color="1F4E79")
LABEL_FONT = Font(name="Calibri", size=11, bold=True, color="1F4E79")
BODY_FONT = Font(name="Calibri", size=11)
WRAP = Alignment(wrap_text=True, vertical="top")
LEFT = Alignment(vertical="center")
THIN = Border(
    left=Side(style="thin", color="B0B0B0"),
    right=Side(style="thin", color="B0B0B0"),
    top=Side(style="thin", color="B0B0B0"),
    bottom=Side(style="thin", color="B0B0B0"),
)
PENDING_FILL = PatternFill("solid", fgColor="FFF2CC")
NA_FILL = PatternFill("solid", fgColor="F2F2F2")
COVER_TITLE_FONT = Font(name="Calibri", size=16, bold=True, color="1F4E79")

# Each TC: (id, group, description, procedure, expected, pre, note)
# note always includes UC ids for mapping to BAO_CAO_PHAN_LOAI_114_UC.

SHEETS: list[dict] = []


def S(name: str, req: str, cases: list[tuple]) -> None:
    SHEETS.append({"name": name, "req": req, "cases": cases})


S(
    "Authen Management",
    "AUTH-01..06 and PUB-06: register (Parent + School Rep guest), password/Google login, session/logout, forgot-password, profile. Access control and managed schools are on System Admin & RBAC.",
    [
        ("AU-01", "Login", "[Both] Successful password login for each role",
         "1. Open Web `/login` (staff / School Rep) or Mobile `/login` (Parent / Guide / Teacher).\n"
         "2. Sign in with valid credentials for that role.\n"
         "3. Repeat Admin, Sales, TM, Ops, School Rep on Web; Guide, Teacher, Parent on Mobile.",
         "- Session is created; user is not left on login.\n"
         "- Web staff/School Rep land on `/dashboard` with that role's menus.\n"
         "- Mobile Parent/Guide/Teacher land on that role's home (no staff menus).\n"
         "- Guide/Teacher/Parent on Web see a use-the-mobile-app message, not a staff dashboard.",
         "Logged out. One active account per role under test.",
         "UC: AUTH-02 | Platform: Both"),
        ("AU-02", "Login", "[Both] Login rejected when the password is wrong",
         "1. Open login (Web or Mobile).\n"
         "2. Enter a real account email with an incorrect password.\n"
         "3. Submit.",
         "- Login fails (401 / error banner).\n"
         "- No session; protected pages still require login.",
         "Logged out. An existing active account.",
         "UC: AUTH-02 | Platform: Both"),
        ("AU-03", "Login", "[Both] Login rejected for an email that is not registered",
         "1. Open login.\n"
         "2. Enter an unregistered email and any password.\n"
         "3. Submit.",
         "- Login is rejected.\n"
         "- Error is generic; it must not say the account does not exist.",
         "Logged out. That email must not belong to any user.",
         "UC: AUTH-02 | Platform: Both"),
        ("AU-04", "Login", "[Both] Client validation when email or password is blank",
         "1. Open login with both fields empty and submit.\n"
         "2. Fill only email, submit.\n"
         "3. Fill only password, submit.",
         "- Client required-field errors; no successful session.",
         "Logged-out login screen.",
         "UC: AUTH-02 | Platform: Both"),
        ("AU-05", "Login", "[Both] Parent Google login, including cancel",
         "1. Open login. Choose Continue with Google and complete consent.\n"
         "2. Repeat: start Google login and cancel before consent completes.\n"
         "3. If Google is not available, mark N/A.",
         "- Completed consent: Parent session; Parent home (Mobile) or allowed Web parent surface.\n"
         "- Cancel: stay on login; no session.",
         "Logged out. Google OAuth available, otherwise N/A.",
         "UC: AUTH-02 | Platform: Both"),
        ("AU-06", "Login", "[Both] Locked account cannot login",
         "1. As Admin, lock a spare user (not a shared account the team still needs).\n"
         "2. Try login with that user's correct password.\n"
         "3. Unlock afterwards.",
         "- Login is rejected while locked.\n"
         "- After unlock, the same password works.",
         "Admin can lock users. A spare unlocked account exists.",
         "UC: AUTH-02, ADM-01 | Platform: Both"),
        ("AU-07", "Register", "[Both] Parent registers with OTP (Web and Mobile)",
         "1. Web: open `/register`. Fill unique name/email/phone/password, send OTP, enter the correct code.\n"
         "2. Login with the new Parent on Web or Mobile as designed.\n"
         "3. Mobile: open `/register-parent` with a second unique email and complete the same OTP path.",
         "- Account is created only after OTP succeeds.\n"
         "- New Parent reaches Parent home on the client used.\n"
         "- One case covers both Web and Mobile — do not split into two IDs.",
         "Logged-out register screen. Two unused emails/phones. Tester can read OTP.",
         "UC: AUTH-01 | Platform: Both"),
        ("AU-08", "Register", "[Both] Parent register rejected for wrong OTP or duplicate email/phone",
         "1. Start parent register with a unique email, send OTP, submit a wrong code.\n"
         "2. Start again using an email or phone that already belongs to a Parent.",
         "- Wrong OTP: account is not created; that email cannot login.\n"
         "- Duplicate: rejected; existing Parent is not overwritten.",
         "Logged-out register. One unused email for the wrong-OTP path; one existing Parent email/phone for duplicate.",
         "UC: AUTH-01 | Platform: Both"),
        ("AU-09", "Register", "[Web] School representative registers with OTP",
         "1. Guest open `/register/school`.\n"
         "2. Fill school + representative fields; use address autocomplete if shown.\n"
         "3. Submit, enter email OTP, confirm.",
         "- Request is verified / queued for admin.\n"
         "- Address fields populate from the place suggestion when autocomplete is used.",
         "Logged-out Web. Unused email/phone. Tester can read OTP. Map autocomplete if configured.",
         "UC: PUB-06 | Platform: Web"),
        ("AU-10", "Register", "[Web] School-rep register rejected (blank fields or duplicate)",
         "1. Submit `/register/school` with required fields blank.\n"
         "2. Submit a second request using the same email or phone as an existing registration.",
         "- Blank fields: client/server validation; nothing persisted.\n"
         "- Duplicate: rejected or clearly queued as duplicate.",
         "Logged-out Web. For duplicate, one school-rep request already submitted.",
         "UC: PUB-06 | Platform: Web"),
        ("AU-11", "Register", "[Mobile] School-rep registration is Web-only",
         "1. On Mobile as Parent/Guide, confirm there is no `/register/school` flow.",
         "- Mobile has no school-rep registration console.",
         "Mobile app.",
         "UC: PUB-06 | Platform: Mobile"),
        ("AU-12", "Forgot Password", "[Both] Reset password with a valid OTP then login",
         "1. From login, open Forgot Password.\n"
         "2. Request OTP for a registered account whose inbox you can read.\n"
         "3. Enter the OTP, set a new password, login with it.",
         "- OTP accepted; old password fails; new password logs in.",
         "Forgot-password screen. An active account. Tester can read the OTP.",
         "UC: AUTH-03 | Platform: Both"),
        ("AU-13", "Forgot Password", "[Both] Reset rejected for a wrong or expired OTP",
         "1. Request OTP.\n"
         "2. Submit a wrong code.\n"
         "3. Optionally wait until expiry and submit the old code.",
         "- Verification fails; previous password still logs in.",
         "Forgot-password screen. OTP already requested. Do not complete a successful reset.",
         "UC: AUTH-03 | Platform: Both"),
        ("AU-14", "Session / Logout / Remember", "[Both] Refresh token keeps the user signed in",
         "1. Sign in. This case is not visible on the screen — use Network evidence.\n"
         "2. Web: DevTools → Network, filter `auth/refresh`. Mobile: HTTP proxy.\n"
         "3. Stay signed in until the access token expires (default 1 hour), then open a protected page. Do not logout.\n"
         "4. If you cannot wait 1 hour, mark N/A and note TTL.",
         "- `POST /v1/auth/refresh` returns 200 and a new access token.\n"
         "- UI stays signed in. Evidence = Network screenshot, not a token on screen.",
         "Already signed in. Access token TTL known (default 1 hour). DevTools or proxy available.",
         "UC: AUTH-04 | Platform: Both"),
        ("AU-15", "Session / Logout / Remember", "[Both] Logout revokes the session",
         "1. From a signed-in session, use Logout.\n"
         "2. Open a protected URL (Web) or a protected Mobile screen.",
         "- Session revoked; UI shows login; protected API returns 401.",
         "Already signed in on that client.",
         "UC: AUTH-04 | Platform: Both"),
        ("AU-16", "Session / Logout / Remember", "[Mobile] Cold start restores a remembered session",
         "1. Stay signed in on Mobile.\n"
         "2. Force-kill the app (not only background) and reopen.",
         "- Splash appears.\n"
         "- Valid refresh token → role home without password.\n"
         "- Revoked token → login screen.",
         "Mobile app. Already signed in. Do not logout before killing the app.",
         "UC: AUTH-04 | Platform: Mobile"),
        ("AU-17", "Session / Logout / Remember", "[Both] Same account signed in on two clients",
         "1. Sign in the same account on two clients.\n"
         "2. Use both, then logout on one and check the other.",
         "- Document actual policy (both stay, or second login revokes the first).\n"
         "- No crash. The logged-out client requires login.",
         "One account that can sign in on both clients.",
         "UC: AUTH-04 | Platform: Both"),
        ("AU-18", "Profile", "[Both] View and update own profile",
         "1. Open Profile from a signed-in session.\n"
         "2. Change an allowed field, save, leave, and reopen.\n"
         "3. Switch language VI/EN and confirm the session stays.",
         "- GET/PATCH succeeds; new value persists.\n"
         "- Language switch does not log the user out.",
         "Signed in. Language switcher available.",
         "UC: AUTH-05 | Platform: Both"),
        ("AU-19", "Profile", "[Both] Profile update rejected for invalid data",
         "1. Open Profile.\n"
         "2. Submit an invalid phone or email format if that field is editable.",
         "- Validation error; stored profile unchanged after reload.",
         "Signed in.",
         "UC: AUTH-05 | Platform: Both"),
    ],
)

S(
    "Tour Catalog Management",
    "CAT-01..03 + PUB-02/03: destinations (duplicate check), activities, packages (itinerary/images/publish). Tag UI removed.",
    [
        ("CAT-01", "Destination", "[Web] Create destination with duplicate-name check",
         "1. `/management/destinations` → New.\n2. Fill name/location → Save.\n3. Create another with same name.",
         "- First saved.\n- Duplicate check blocks second (CAT-01).",
         "DESTINATION_MANAGE.", "UC: CAT-01 | ADDED duplicate check | Platform: Web"),
        ("CAT-02", "Destination", "[Web] Update destination and activate/deactivate",
         "1. Open existing destination.\n2. Edit fields → Save.\n3. Toggle activate/deactivate.",
         "- Updates persist.\n- Inactive hidden from new package pickers as designed.",
         "Existing destination.", "UC: CAT-01 | Platform: Web"),
        ("CAT-03", "Destination", "[Web] List destinations",
         "1. Open destination list.\n2. Search/filter.",
         "- List loads; details open.",
         "DESTINATION_MANAGE.", "UC: CAT-01 | Platform: Web"),
        ("CAT-04", "Activity", "[Web] Create activity linked to destination",
         "1. `/management/activities` → New.\n2. Attach destination → Save.",
         "- Activity linked to destination.",
         "Destination exists.", "UC: CAT-02 | Platform: Web"),
        ("CAT-05", "Activity", "[Web] Update activity and activate",
         "1. Edit activity.\n2. Save / activate.",
         "- Changes persist.",
         "Existing activity.", "UC: CAT-02 | Platform: Web"),
        ("CAT-06", "Activity", "[Web] List activities by destination",
         "1. Filter activities by destination.",
         "- Only linked activities shown.",
         "Linked data exists.", "UC: CAT-02 | Platform: Web"),
        ("CAT-07", "Tour Package", "[Web] Create tour package with itinerary and images (no tag UI)",
         "1. `/management/tour-packages/new`.\n2. Fill info + itinerary + images.\n3. Confirm there is NO tag editor.\n4. Save draft.",
         "- Package saved.\n- No tag UI (removed).",
         "TOURPACKAGE_MANAGE; destination/activity exist.", "UC: CAT-03 | REMOVED tags | Platform: Web"),
        ("CAT-08", "Tour Package", "[Web] Publish tour package",
         "1. Open draft package.\n2. Publish.",
         "- Status published.\n- Visible on public catalog.",
         "Draft package.", "UC: CAT-03, PUB-02 | Platform: Web"),
        ("CAT-09", "Tour Package", "[Web] Deactivate tour package",
         "1. Deactivate a published package.",
         "- Hidden from public immediately.",
         "Published package.", "UC: CAT-03, PUB-02 | Platform: Web"),
        ("CAT-10", "Tour Package", "[Web] Archive tour package",
         "1. Archive package.",
         "- Archived; public 404/hidden.",
         "Published or draft package.", "UC: CAT-03 | Platform: Web"),
        ("CAT-11", "Public catalog (guest)", "[Web] Public list shows published packages only",
         "1. Guest open `/tour-packages`.\n2. Filter/search.",
         "- Only published packages.\n- Draft/archived absent.",
         "Mix of published/draft.", "UC: PUB-02 | Platform: Web"),
        ("CAT-12", "Public catalog (guest)", "[Web] Public detail of published package",
         "1. Open a published package detail.",
         "- Itinerary/images readable.",
         "Published package.", "UC: PUB-03 | Platform: Web"),
        ("CAT-13", "Public catalog (guest)", "[Web] Public detail of draft/archived returns 404",
         "1. Guest open draft/archived package URL directly.",
         "- 404 or not-found; no leak.",
         "Known unpublished id.", "UC: PUB-03 | Platform: Web"),
        ("CAT-14", "Public catalog (guest)", "[Web] School booking uses published package only",
         "1. School Rep create booking.\n2. Pick package.",
         "- Picker only published packages.",
         "School Rep session.", "UC: SCH-01, PUB-02 | Platform: Web"),
    ],
)

S(
    "Tour Guide Catalog",
    "CAT-04 tour-guide master only. Transport-provider / vehicle-fleet / GPS-hardware tracker registry REMOVED. Vehicles are created inside OpPlan (OPS-02), not a fleet catalog.",
    [
        ("GDE-01", "Guides", "[Web] CRUD tour guide and activate",
         "1. `/management/tour-guides/new`.\n2. Fill name/phone/license → Save.\n3. Activate.",
         "- Guide available for OpPlan assignment.",
         "TOURGUIDE_MANAGE.", "UC: CAT-04 | Platform: Web"),
        ("GDE-02", "Guides", "[Web] Deactivate tour guide blocks new assignment",
         "1. Set guide INACTIVE.\n2. OpPlan → assign that guide.",
         "- Assignment rejected.",
         "Active then deactivated guide.", "UC: CAT-04, OPS-03 | Platform: Web"),
        ("GDE-03", "Guides", "[Web] Guide availability for plan date",
         "1. Open OpPlan assignment board.\n2. Query available guides for plan date.",
         "- Busy/inactive guides not offered (or flagged).",
         "Two guides; one already assigned same date.", "UC: CAT-04, OPS-03 | Platform: Web"),
        ("GDE-04", "Guides", "[Web] No transport-provider / vehicle-fleet / tracker registry pages",
         "1. As TM/Admin, try `/management/transport-providers`, `/management/vehicles`, `/management/trackers`.",
         "- Routes gone or empty scaffold — NOT in product.\n- Do not file as product bug if 404.",
         "Staff session.", "REMOVED: RES-02/03/06/09 | Platform: Web"),
        ("GDE-05", "Guides", "[Mobile] Guide catalog is Web-only",
         "1. Login Guide Mobile.\n2. Confirm no master-data CRUD for guides.",
         "- Mobile is field app only.",
         "Guide seed.", "UC: CAT-04 | Platform: Mobile"),
    ],
)

S(
    "Booking & Contract Management",
    "SCH-01..05/12, SAL-01..13, TM-01..04/12: school ONLINE auto-assigns Sale (no manual claim on happy path), Sales OFFLINE owns immediately, decline→next Sale, proposal, contract, early/late cancel. TM assigns leftover / reassigns Sale. Contract template TM-03.",
    [
        ("BKG-01", "Booking lifecycle", "[Web] School creates ONLINE booking — auto-assign Sale",
         "1. School Rep → published package → date/headcount → submit (one step; no save-as-DRAFT).",
         "- Booking persisted (channel ONLINE).\n"
         "- If ≥1 active Sales: owner set (least-busy), status IN_CONSULTATION — not left in unclaimed PENDING.\n"
         "- Transfer history AUTO_ASSIGN.\n"
         "- Only if no available Sales: stays PENDING with no owner (then BKG-18).",
         "Published package; School Rep; ≥1 active Sales for the happy path.",
         "UC: SCH-01, SAL-02 | Platform: Web"),
        ("BKG-02", "Booking lifecycle", "[Web] Sales creates OFFLINE booking (+ managed school)",
         "1. Sales `/sales/bookings/new`.\n2. Create/select school + tour → submit.",
         "- Channel OFFLINE; creator is the sales owner immediately.\n"
         "- Not in the shared unclaimed queue.\n"
         "- Status typically PENDING until that Sale sends a proposal (proposal CLAIM→IN_CONSULTATION).",
         "Sales seed.", "UC: SAL-01 | Platform: Web"),
        ("BKG-03", "Booking lifecycle", "[Web] Assigned Sale works the booking — no Claim on happy path",
         "1. After BKG-01, open `/sales/bookings` as the assigned Sale.\n"
         "2. Open the booking detail.\n"
         "3. As a different Sale, confirm it is not an unclaimed queue item.",
         "- Assigned Sale: booking in their list; IN_CONSULTATION; **Nhận booking** (Claim) hidden.\n"
         "- Other Sale: cannot claim it (already has owner). Isolation of the record is BKG-17.\n"
         "- Do not treat missing Claim as a bug — ADR-ALT-ASSIGN.",
         "BKG-01 happy path (owner already set).",
         "UC: SAL-02 | Platform: Web"),
        ("BKG-04", "Booking lifecycle", "[Web] Assigned Sale declines with reason → next Sale auto-assigned",
         "1. Open an assigned booking (IN_CONSULTATION or PENDING-with-owner).\n"
         "2. Assigned Sale: decline / busy + required reason.\n"
         "3. Check owner + history.",
         "- Declining Sale is on declinedBy list and is no longer owner.\n"
         "- Next active Sale (not in declined list) is auto-assigned.\n"
         "- If pool empty: no owner, PENDING leftover → TM BKG-18.\n"
         "- Status stays workable (IN_CONSULTATION if it already was).",
         "Assigned booking; ≥2 active Sales.",
         "UC: SAL-03 | Platform: Web"),
        ("BKG-05", "Booking lifecycle", "[Web] Create proposal and send to school",
         "1. Assigned booking → proposal form.\n2. Fill price/terms → send.",
         "- PROPOSAL_SENT.",
         "Assigned booking PENDING or IN_CONSULTATION (owner = current Sale).",
         "UC: SAL-05 | Platform: Web"),
        ("BKG-06", "Booking lifecycle", "[Web] School accept proposal",
         "1. School open proposal.\n2. Accept.",
         "- ACCEPTED.",
         "ONLINE PROPOSAL_SENT.", "UC: SCH-03 | Platform: Web"),
        ("BKG-07", "Booking lifecycle", "[Web] School reject proposal with reason",
         "1. School reject + reason.",
         "- Back to consultation; reason stored.",
         "ONLINE PROPOSAL_SENT.", "UC: SCH-04 | Platform: Web"),
        ("BKG-08", "Booking lifecycle", "[Web] Sales record rejection for OFFLINE booking",
         "1. Offline proposal path → recordRejection.",
         "- Rejection recorded.",
         "OFFLINE booking with proposal.", "UC: SAL-04 | Platform: Web"),
        ("BKG-09", "Booking lifecycle", "[Web] School/Sales early-cancel before contract (not late-cancel)",
         "1. Open booking still IN_CONSULTATION (typical after auto-assign) — or PENDING leftover.\n"
         "2. Cancel + reason (not TourCancellationPanel).",
         "- CANCELLED.\n- Not the late-cancel quote flow.\n"
         "- School create UI submits in one step — DRAFT is rare; do not block the case waiting for DRAFT.",
         "School- or Sales-owned early-state booking.", "UC: SCH-05, SAL-12 | Platform: Web"),
        ("BKG-10", "Booking lifecycle", "[Web] School booking list/detail",
         "1. `/school-rep/bookings` → open detail.",
         "- Own bookings only.",
         "School Rep with bookings.", "UC: SCH-02 | Platform: Web"),
        ("BKG-11", "Contract", "[Web] Sales draft contract, attach signed PDF, confirm amounts",
         "1. ACCEPTED booking → create draft.\n2. Upload signed PDF ≤10MB.\n3. Confirm amounts.",
         "- File attached; amounts confirmed.",
         "ACCEPTED booking.", "UC: SAL-06 | Platform: Web"),
        ("BKG-12", "Contract", "[Web] Reject invalid signed file type/size",
         "1. Upload exe or oversized file.",
         "- Rejected.",
         "Contract draft.", "UC: SAL-06 | Platform: Web"),
        ("BKG-13", "Contract", "[Web] Submit review (routing) then finalize SIGNED + CONFIRMED",
         "1. DRAFT contract → submit review (SAL-07).\n"
         "2. ONLINE and total ≤ 100tr → expect APPROVED_FOR_SIGNING (skip TM).\n"
         "3. OFFLINE or total > 100tr → PENDING_REVIEW (TM path).\n"
         "4. Signed PDF + amounts confirmed → finalize.",
         "- SIGNED + booking CONFIRMED.\n- OpPlan exists.",
         "ACCEPTED (or OFFLINE PROPOSAL_SENT) with draft contract.",
         "UC: SAL-07, SAL-08 | Platform: Web"),
        ("BKG-14", "Contract", "[Web] Finalize without confirmed amounts fails",
         "1. Try finalize before confirm amounts.",
         "- Blocked.",
         "Draft contract.", "UC: SAL-08 | Platform: Web"),
        ("BKG-15", "Contract", "[Web] Regenerate from template / export file",
         "1. Use active template or export.",
         "- File generated/downloadable.",
         "TM published template (BKG-19).", "UC: SAL-09, TM-03 | Platform: Web"),
        ("BKG-16", "Contract", "[Web] Sales recognized revenue list (incl. late-cancel closed-won)",
         "1. `/sales/contract-revenue`.",
         "- Shows recognized revenue including CLOSED_WON_CANCELLED if executed.",
         "SIGNED and/or executed late-cancel.", "UC: SAL-10 | Platform: Web"),
        ("BKG-17", "Booking lifecycle", "[Web] Sales cannot view another Sale's booking",
         "1. Sales A open Sales B booking URL/API.",
         "- 403 / hidden.",
         "Two sales accounts; B owns a booking.", "UC: SAL-02 | Platform: Web"),
        ("BKG-18", "TM sales ops", "[Web] TM assigns Sale only when booking has no owner",
         "1. Need PENDING + salesStaffProfileId empty (auto-assign failed or every Sale declined).\n"
         "2. TM booking detail → **Gán sale** → pick Sale (assign API, not reassign).\n"
         "3. If seed always auto-assigns: create leftover via BKG-04 until pool empty, else N/A + reason.",
         "- Owner set; CLAIM → IN_CONSULTATION.\n"
         "- TM cannot use this assign API on a booking that already has a Sale (use BKG-19).",
         "TM/Admin. Unclaimed PENDING leftover.",
         "UC: TM-02 | ADDED | Platform: Web"),
        ("BKG-19", "TM sales ops", "[Web] TM reassigns booking to another Sale + reason",
         "1. Booking already has a Sale (normal after BKG-01).\n"
         "2. `/tour-manager/sales-workload` or detail → **Đổi sale**.\n"
         "3. Pick a different Sale + required reason → save.",
         "- New owner persisted.\n- Transfer history MANAGER_REASSIGN.\n- Same Sale rejected.",
         "TM/Admin; assigned (not CANCELLED/COMPLETED) booking; second Sale.",
         "UC: TM-01 | ADDED | Platform: Web"),
        ("BKG-20", "TM sales ops", "[Web] TM sales workload read-only view",
         "1. Open sales workload.",
         "- Workload visible.",
         "TM seed.", "UC: TM-04 | ADDED | Platform: Web"),
        ("BKG-21", "TM sales ops", "[Web] TM publish immutable contract template",
         "1. `/tour-manager/contract-templates`.\n2. Edit → publish version.",
         "- Immutable version published; sales can generate from it.",
         "TM seed.", "UC: TM-03 | ADDED | Platform: Web"),
        ("BKG-22", "Late cancellation", "[Web] School requests late cancel on ACCEPTED/CONFIRMED — see quote",
         "1. School booking detail → TourCancellationPanel.\n2. Open quote (band/refund).\n3. Submit request + reason.",
         "- Quote shown from TOUR_CANCELLATION policy.\n- Request REQUESTED.\n- School cannot execute.",
         "ACCEPTED or CONFIRMED booking.", "UC: SCH-12 | ADDED | Platform: Web"),
        ("BKG-23", "Late cancellation", "[Web] Sales requests late cancel on behalf of school",
         "1. Sales panel mode `sales`.\n2. Quote → request.",
         "- REQUESTED.\n- Sales cannot execute.",
         "ACCEPTED/CONFIRMED.", "UC: SAL-13 | ADDED | Platform: Web"),
        ("BKG-24", "Late cancellation", "[Web] TM/Admin reject late-cancel request",
         "1. `/tour-manager/tour-cancellations`.\n2. Open request → reject + note.",
         "- REJECTED; booking unchanged.",
         "REQUESTED cancellation.", "UC: TM-12 | ADDED | Platform: Web"),
        ("BKG-25", "Late cancellation", "[Web] TM/Admin execute late cancel",
         "1. Queue → execute (grounds).\n2. Check booking, contract, plan.",
         "- Booking CANCELLED.\n- Contract TERMINATED if signed.\n- Plan cancelled if not yet IN_PROGRESS.\n- Revenue recognition per policy.",
         "CONFIRMED booking, plan not ONGOING.", "UC: TM-12 | ADDED | Platform: Web"),
        ("BKG-26", "Late cancellation", "[Web] Cannot late-cancel ONGOING/COMPLETED via this flow",
         "1. Try request/execute on ONGOING booking.",
         "- Blocked (not in TOUR_CANCELLED set).",
         "Tour already START.", "UC: TM-12, SCH-12 | ADDED | Platform: Web"),
        ("BKG-27", "Web vs Mobile", "[Mobile] No Sales/TM booking admin on Mobile",
         "1. Login Parent/Guide Mobile.\n2. Confirm no sales workspace.",
         "- Mobile has no booking admin.",
         "Mobile build.", "UC: SAL-* | Platform: Mobile"),
        ("BKG-28", "Idempotent / invalid state", "[Web] Accept proposal twice is idempotent/rejected",
         "1. Accept.\n2. Accept again.",
         "- Second accept rejected or no double side-effect.",
         "PROPOSAL_SENT.", "UC: SCH-03 | Platform: Web"),
        ("BKG-29", "Idempotent / invalid state", "[Web] Finalize already finalized contract rejected",
         "1. Finalize twice.",
         "- Second finalize rejected.",
         "Already SIGNED.", "UC: SAL-08 | Platform: Web"),
    ],
)

S(
    "Student Roster Management",
    "OPS-12/08/04, SCH-07: Excel import, student/medical/accompanying CRUD, lock, seating.",
    [
        ("ROS-01", "Import & CRUD", "[Web] Download roster Excel template",
         "1. Open roster → download template.",
         "- Template downloads.",
         "Confirmed booking / plan.", "UC: OPS-12 | Platform: Web"),
        ("ROS-02", "Import & CRUD", "[Web] Import valid roster Excel",
         "1. Import `06-Testing/mock-data` roster xlsx.",
         "- Students created; counts match.",
         "Template-compatible file.", "UC: OPS-12 | Platform: Web"),
        ("ROS-03", "Import & CRUD", "[Web] Import invalid Excel rejected",
         "1. Import broken/missing-column file.",
         "- Rejected with row errors.",
         "Invalid file.", "UC: OPS-12 | Platform: Web"),
        ("ROS-04", "Import & CRUD", "[Web] CRUD student and medical notes",
         "1. Add/edit student.\n2. Upsert medical/allergy.",
         "- Persisted; allergy later visible to field (ATT-09).",
         "Unlocked roster.", "UC: OPS-12, PAR-04 | Platform: Web"),
        ("ROS-05", "Import & CRUD", "[Web] CRUD accompanying adults",
         "1. Add teacher/parent accompanying.\n2. Save.",
         "- Accompanying list updated.",
         "Unlocked roster.", "UC: OPS-12 | Platform: Web"),
        ("ROS-06", "Lock / Vehicle", "[Web] Lock roster",
         "1. Meet lock conditions → lockRoster.",
         "- Roster locked.",
         "Imported roster.", "UC: OPS-08 | Platform: Web"),
        ("ROS-07", "Lock / Vehicle", "[Web] Edit roster while locked fails",
         "1. Try CRUD after lock.",
         "- Rejected.",
         "Locked roster.", "UC: OPS-08 | Platform: Web"),
        ("ROS-08", "Lock / Vehicle", "[Web] Assign students and accompanying to vehicles (seating)",
         "1. OpPlan seating tab.\n2. Assign HS + accompanying to bus.\n3. Try overflow vs capacity.",
         "- Assignments persist.\n- Overflow warned/blocked.",
         "Vehicles on plan (OPS-02).", "UC: OPS-04 | Platform: Web"),
        ("ROS-09", "Web roster", "[Web] School confirms roster",
         "1. School plan review → confirm roster.",
         "- Confirm persisted.",
         "School Rep; roster ready.", "UC: SCH-07 | Platform: Web"),
        ("ROS-10", "Web roster", "[Web] School edits student medical before lock",
         "1. School edit medical.",
         "- Allowed if unlocked.",
         "Unlocked.", "UC: OPS-12 | Platform: Web"),
        ("ROS-11", "Web roster", "[Mobile] Guide accompanying list read",
         "1. Guide Mobile open field list.",
         "- Sees accompanying for own tour.",
         "Guide assigned; tour READY/IN_PROGRESS.", "UC: FLD-01 | Platform: Mobile"),
        ("ROS-12", "Web roster", "[Web] School cannot edit after lock",
         "1. School try edit locked roster.",
         "- Blocked.",
         "Locked.", "UC: OPS-08, SCH-07 | Platform: Web"),
    ],
)

S(
    "Operation Plan Prep & READY",
    "OPS-01..07/13, TM-05..08, SCH-06: claim, workspace (items/vehicles/checkpoints/prep — no GPS hardware), insurance, submit/review/return/lock/start.",
    [
        ("OPP-01", "Plan lifecycle", "[Web] OpPlan auto-created after booking CONFIRMED",
         "1. Finalize contract (BKG-13).\n2. Open operator plans.",
         "- Plan exists PENDING_PLANNING.",
         "Just confirmed booking.", "UC: OPS-01 | Platform: Web"),
        ("OPP-02", "Plan lifecycle", "[Web] Ops claim / TM assign operator",
         "1. Ops claim queue item — OR TM assign operator.",
         "- PLANNING + operator set.",
         "PENDING_PLANNING plan.", "UC: OPS-01, TM-05 | Platform: Web"),
        ("OPP-03", "Plan lifecycle", "[Web] Draft plan: items, vehicles, checkpoints, prep (no tracker device)",
         "1. Workspace: add vehicles (inline, not fleet master).\n2. Checkpoints + prep tasks + plan items.\n3. Save.\n4. Confirm no GPS-hardware tracker picker.",
         "- Plan content persisted.\n- No tracker IMEI assignment UI.",
         "PLANNING plan.", "UC: OPS-02 | REMOVED hardware tracker | Platform: Web"),
        ("OPP-04", "Plan lifecycle", "[Web] Upload insurance; TM verify",
         "1. Ops upload insurance file.\n2. TM verify.",
         "- Upload + verified status.",
         "PLANNING plan.", "UC: OPS-05, TM-08 | Platform: Web"),
        ("OPP-05", "Plan lifecycle", "[Web] Ready-check fails without insurance",
         "1. Try submit/lock without insurance.",
         "- Gate FAIL.",
         "Plan missing insurance.", "UC: OPS-06, OPS-07 | Platform: Web"),
        ("OPP-06", "Guides", "[Web] Assign guide to vehicle / placement board",
         "1. Assignment board → place guide on vehicle.\n2. Clear placement.",
         "- Place/clear persist.",
         "Active guide + vehicle on plan.", "UC: OPS-03 | Platform: Web"),
        ("OPP-07", "READY / START", "[Web] Submit → TM review approve → lock READY",
         "1. Ops submit.\n2. TM approve.\n3. Lock.",
         "- IN_REVIEW → APPROVED → READY.",
         "Gates can pass.", "UC: OPS-06, TM-06, OPS-07 | Platform: Web"),
        ("OPP-08", "READY / START", "[Web] TM return plan to operator",
         "1. TM review → return + note.",
         "- Back to PLANNING with note.",
         "IN_REVIEW plan.", "UC: TM-07 | Platform: Web"),
        ("OPP-09", "READY / START", "[Web] START tour → IN_PROGRESS (booking ONGOING)",
         "1. READY plan → confirm start.",
         "- Plan IN_PROGRESS.\n- Booking ONGOING cascade (SYS-02, not a user UC).",
         "READY + roster locked + consent/face gates as designed.", "UC: OPS-13 | Platform: Web"),
        ("OPP-10", "READY / START", "[Web] Start blocked when not READY",
         "1. Try start from PLANNING/APPROVED without lock.",
         "- Blocked.",
         "Not READY.", "UC: OPS-13 | Platform: Web"),
        ("OPP-11", "READY / START", "[Web] Ready-check fails missing face/consent when required",
         "1. Open ready-check with missing FACE/consent.",
         "- Gate FAIL naming missing items.",
         "Roster with missing enroll/consent.", "UC: OPS-07 | Platform: Web"),
        ("OPP-12", "School view", "[Web] School reviews operation plan read-only",
         "1. School `/school-rep/bookings/:id/plan`.",
         "- Read-only plan view.",
         "School Rep.", "UC: SCH-06 | Platform: Web"),
        ("OPP-13", "Insurance & READY extras", "[Web] Delete/re-verify insurance document",
         "1. Delete insurance.\n2. Re-upload.\n3. Re-verify.",
         "- Status updates.",
         "Uploaded insurance.", "UC: OPS-05, TM-08 | Platform: Web"),
        ("OPP-14", "Insurance & READY extras", "[Mobile] Guide sees tour only after READY/START rules",
         "1. Guide Mobile before READY vs after START.",
         "- Hidden or not operable before rules; visible after.",
         "Assigned guide.", "UC: FLD-01, OPS-13 | Platform: Mobile"),
        ("OPP-15", "Insurance & READY extras", "[Web] Lock roster on Web prevents School edits",
         "1. Lock roster.\n2. School edit attempt.",
         "- Blocked (ROS-12).",
         "Imported roster.", "UC: OPS-08 | Platform: Web"),
    ],
)

S(
    "Consent & Authorization",
    "OPS-09, PUB-08, SCH-08, PAR-05: dispatch public OTP consent (GPS/MEDIA/FACE — no LIVESTREAM). In-app PAR-06 not routed — do not test as live UC.",
    [
        ("CON-01", "Dispatch & Submit", "[Web] Dispatch consent package to parents",
         "1. Roster ready → dispatch consents.",
         "- Invite/consent tokens created.",
         "Roster with parent contacts.", "UC: OPS-09 | Platform: Web"),
        ("CON-02", "Dispatch & Submit", "[Web] Parent GRANT via public page + OTP (PUB-08)",
         "1. Open `/consent/:token` (Web or Mobile browser).\n2. OTP → accept GPS/media → FACE optional → submit.",
         "- GRANT records persisted.\n- No LIVESTREAM scope.",
         "Valid token.", "UC: PUB-08 | REMOVED livestream scope | Platform: Both"),
        ("CON-03", "Dispatch & Submit", "[Both] Expired token / wrong OTP rejected",
         "1. Use expired link or wrong OTP.",
         "- Rejected.",
         "Expired or live token.", "UC: PUB-08 | Platform: Both"),
        ("CON-04", "Gates", "[Web] Ops/School consent status dashboard",
         "1. Ops workspace + School consent screen.",
         "- Per-student FACE/MEDIA/GPS status.",
         "Dispatched package.", "UC: SCH-08, OPS-09 | Platform: Web"),
        ("CON-05", "FACE grant", "[Mobile] Parent grants face-attendance (PAR-05)",
         "1. Parent dashboard → FACE grant.\n2. Confirm.",
         "- FACE grant persisted (separate from public package if product shows it).",
         "Parent linked to child.", "UC: PAR-05 | ADDED | Platform: Mobile"),
        ("CON-06", "Web public vs in-app", "[Web] Public consent page is the live path",
         "1. Open public token link on Web.",
         "- Page works.",
         "Token.", "UC: PUB-08 | Platform: Web"),
        ("CON-07", "Web public vs in-app", "[Mobile] In-app TripConsentPage is NOT a live UC",
         "1. Parent app: confirm no routed in-app consent OTP screen (PAR-06).\n2. Use public link instead.",
         "- No in-app consent route — N/A if still unrouted.",
         "Parent app.", "UC: PAR-06 OUT | REMOVED from 114 | Platform: Mobile"),
        ("CON-08", "Gates", "[Web] School consent status view",
         "1. School open consent statuses.",
         "- Own school only.",
         "School Rep.", "UC: SCH-08 | Platform: Web"),
        ("CON-09", "Gates", "[Mobile] Withdraw/deny MEDIA reflects parent gallery",
         "1. Submit MEDIA DENY (or withdraw if UI exists).\n2. Parent gallery.",
         "- Denied media not shown / blurred per policy.",
         "Consent + media exist.", "UC: PUB-08, PAR-08 | Platform: Mobile"),
        ("CON-10", "Gates", "[Both] No LIVESTREAM consent scope in UI",
         "1. Inspect consent form scopes.",
         "- FACE / MEDIA / GPS (TRACKER) only.\n- No LIVESTREAM checkbox.",
         "Consent form.", "REMOVED livestream | Platform: Both"),
    ],
)

S(
    "Parent Invite & Activation",
    "OPS-10/11, PAR-01..04: invite set-password, trip-link OTP, dashboard/history, medical, accompanying field invite.",
    [
        ("INV-01", "Invite & Activate", "[Both] Accept invitation and set password",
         "1. Open invite token (Web `/invite/:token` or Mobile).\n2. Accept → set password.\n3. Login.",
         "- Account activated.",
         "Fresh invite token.", "UC: PAR-01 | Platform: Both"),
        ("INV-02", "Invite & Activate", "[Both] Used/expired invite token rejected",
         "1. Reuse token or wait expiry.",
         "- Rejected.",
         "Used/expired token.", "UC: PAR-01 | Platform: Both"),
        ("INV-03", "Invite & Activate", "[Mobile] Link-child / trip-link OTP",
         "1. Parent pick candidate child.\n2. Send OTP → verify.",
         "- Trip-link persisted.",
         "Invited parent; roster child.", "UC: PAR-02 | Platform: Mobile"),
        ("INV-04", "Invite & Activate", "[Both] Parent dashboard: children, current tour, history",
         "1. Open parent dashboard / history.",
         "- Own children/tours only; no duplicates.",
         "Linked parent.", "UC: PAR-03 | Platform: Both"),
        ("INV-05", "Invite & Activate", "[Web] Accompanying field invitation send/resend/accept",
         "1. Ops roster → invite accompanying.\n2. Resend.\n3. Accept on invitee side.",
         "- Invite lifecycle works.",
         "Accompanying on roster.", "UC: OPS-11 | Platform: Web"),
        ("INV-06", "Invite & Activate", "[Web] Operator/School invite parent + resend",
         "1. Invite parent from roster.\n2. Resend.",
         "- Invite recorded; email/async job acceptable.",
         "Student with parent contact.", "UC: OPS-10 | Platform: Web"),
        ("INV-07", "Invite & Activate", "[Mobile] Parent update child medical note",
         "1. Parent open medical form → save.",
         "- Upsert persisted.",
         "Linked child.", "UC: PAR-04 | Platform: Mobile"),
        ("INV-08", "Web vs Mobile", "[Mobile] Accept invitation screens on Mobile",
         "1. Open invite deep link on Mobile.",
         "- Set-password UI works.",
         "Token.", "UC: PAR-01 | Platform: Mobile"),
        ("INV-09", "Web vs Mobile", "[Mobile] Parent tour history + media on Mobile",
         "1. History → open past tour.",
         "- History + approved media scoped.",
         "Completed/ongoing linked tour.", "UC: PAR-03, PAR-08 | Platform: Mobile"),
    ],
)

S(
    "Face Enrollment",
    "PAR-07 (+ FAC ops search as MED-03): parent enroll, quality reject, teacher fallback, needs-enroll, offline embeddings. FaceOps console is staff search, not a parent UC.",
    [
        ("FAC-01", "Enrollment", "[Mobile] Parent multi-angle face enroll success",
         "1. Parent `/face-enroll`.\n2. Capture required angles → upload.",
         "- Embedding persisted.\n- Student leaves needs-enroll.",
         "FACE grant; child linked. Seed: parent.me@seed.vn / student Hoc Sinh Test.",
         "UC: PAR-07 | Platform: Mobile"),
        ("FAC-02", "Enrollment", "[Mobile] Reject low-quality face images",
         "1. Submit blurry/dark captures.",
         "- Rejected; no bad embedding.",
         "FACE grant.", "UC: PAR-07 | Platform: Mobile"),
        ("FAC-03", "Enrollment", "[Mobile] Teacher fallback enrollment if product still exposes it",
         "1. Teacher capture for student missing face.",
         "- Allowed only if API/UI still present; else N/A.",
         "Teacher on tour.", "UC: PAR-07 / FLD-02 | Platform: Mobile"),
        ("FAC-04", "Enrollment", "[Web] Needs-enroll list shows missing students",
         "1. FaceOps or OpPlan ready-check.",
         "- Missing students listed.",
         "One child without face.", "UC: PAR-07, MED-03 | Platform: Web"),
        ("FAC-05", "Enrollment", "[Mobile] Offline embeddings download for guide",
         "1. Guide download offline pack (see Offline Sync).",
         "- Embeddings included for assigned tour.",
         "Guide assigned.", "UC: FLD-02 | Platform: Mobile"),
        ("FAC-06", "Enrollment", "[Mobile] Enroll blocked without FACE consent/grant",
         "1. Parent without FACE GRANT tries enroll.",
         "- Blocked.",
         "MEDIA/GPS only, no FACE.", "UC: PAR-05, PAR-07 | Platform: Mobile"),
        ("FAC-07", "Enrollment", "[Web] FaceOps / student-image search (staff)",
         "1. Web FaceOps or search UI.\n2. Query student/media.",
         "- Staff-only; results scoped.",
         "MEDIA/SEARCH permission.", "UC: MED-03 | Platform: Web"),
        ("FAC-08", "Enrollment", "[Mobile] Update/re-enroll face embedding",
         "1. Parent re-capture → submit.",
         "- Embedding updated.",
         "Already enrolled.", "UC: PAR-07 | Platform: Mobile"),
        ("FAC-09", "Web vs Mobile", "[Mobile] Parent enroll is Mobile-primary",
         "1. Confirm Web parent has no full camera enroll (or limited).",
         "- Enroll camera flow on Mobile.",
         "Parent.", "UC: PAR-07 | Platform: Mobile"),
        ("FAC-10", "Web vs Mobile", "[Web] FaceOps console not on Mobile parent",
         "1. Parent Mobile dashboard — no FaceOps admin.",
         "- Chat/field only.",
         "Parent mobile.", "UC: MED-03 | Platform: Both"),
    ],
)

S(
    "Attendance & Vehicle Inspection",
    "FLD-01..06: dashboard/itinerary, face/manual attendance, headcount, vehicle OTP, checkpoint/manual arrival, allergy alerts. Pre-trip dedicated checklist UC removed.",
    [
        ("ATT-01", "Dashboard", "[Mobile] Guide/Teacher dashboard and itinerary",
         "1. Login Guide/Teacher.\n2. Open dashboard + itinerary.",
         "- Assigned tour + checkpoints visible.",
         "Tour READY or IN_PROGRESS.", "UC: FLD-01 | Platform: Mobile"),
        ("ATT-02", "Inspection", "[Mobile] Teacher vehicle inspection OTP confirm",
         "1. `/teacher/vehicle-inspection`.\n2. Fill checklist → OTP → confirm.",
         "- Inspection persisted.",
         "Teacher on IN_PROGRESS tour.", "UC: FLD-04 | Platform: Mobile"),
        ("ATT-03", "Attendance", "[Mobile] Start PICKUP attendance session",
         "1. After START.\n2. Start PICKUP session.",
         "- Session open.",
         "IN_PROGRESS.", "UC: FLD-02 | Platform: Mobile"),
        ("ATT-04", "Attendance", "[Mobile] Face capture marks student PRESENT",
         "1. Capture enrolled student.",
         "- PRESENT recorded (online or queued offline).",
         "Face enrolled; session open.", "UC: FLD-02 | Platform: Mobile"),
        ("ATT-05", "Attendance", "[Mobile] Manual override / close with unchecked",
         "1. Override a record if needed.\n2. Close session with unchecked students.",
         "- Close rules applied (warning or forced statuses per product).",
         "Open session.", "UC: FLD-02 | Platform: Mobile"),
        ("ATT-06", "Checkpoint", "[Mobile] Complete checkpoint / confirm manual arrival",
         "1. Itinerary → complete checkpoint OR manual arrival + reason.",
         "- Checkpoint/arrival persisted.",
         "IN_PROGRESS.", "UC: FLD-05 | Platform: Mobile"),
        ("ATT-07", "Attendance", "[Mobile] DROPOFF session near end (Tour B seed)",
         "1. guide2.seed Tour B.\n2. Start/close DROPOFF.",
         "- DROPOFF works after PICKUP closed.",
         "Tour B IN_PROGRESS.", "UC: FLD-02 | Platform: Mobile"),
        ("ATT-08", "Attendance", "[Mobile] Cannot start attendance before tour START",
         "1. Guide on READY-not-started tour → start session.",
         "- Blocked.",
         "READY plan not started.", "UC: FLD-02, OPS-13 | Platform: Mobile"),
        ("ATT-09", "Allergy", "[Mobile] Food allergy alerts list",
         "1. Open `/field/food-allergy-alerts`.",
         "- Students with allergy notes listed.",
         "Medical allergy on roster.", "UC: FLD-06 | ADDED | Platform: Mobile"),
        ("ATT-10", "Headcount", "[Mobile] Submit actual headcount",
         "1. `/guide/actual-headcount`.\n2. Enter/photo → submit.",
         "- Headcount persisted.",
         "IN_PROGRESS.", "UC: FLD-03 | ADDED | Platform: Mobile"),
        ("ATT-11", "Attendance", "[Mobile] Teacher assisting attendance",
         "1. Teacher start/capture on same tour.",
         "- Teacher can operate attendance per ATTENDANCE_OPERATE.",
         "Teacher seed.", "UC: FLD-02 | Platform: Mobile"),
        ("ATT-12", "Attendance", "[Web] Staff attendance view limited/read-only if any",
         "1. Web staff open tour; look for attendance console.",
         "- No full field capture on Web (or read-only).",
         "Ops/TM web.", "UC: FLD-02 | Platform: Web"),
        ("ATT-13", "Inspection", "[Mobile] Dedicated pre-trip checklist UC is removed",
         "1. Confirm no separate pre-trip checklist UC beyond vehicle OTP + prep tasks on Web OpPlan.",
         "- Pre-trip as standalone field UC = N/A.",
         "Guide/Teacher.", "REMOVED pre-trip UC | Platform: Mobile"),
    ],
)

S(
    "Tracking & Telemetry",
    "TRK-01..04 + SYS-01: phone GPS ingest (not hardware IMEI), map/SSE, claim shift, alert ack/resolve, GPS-gap report. Tracker registry / policy / QR / gpsemulator-device REMOVED.",
    [
        ("TRK-01", "Map", "[Web] Staff tracking list + snapshot + SSE",
         "1. Web `/tracking`.\n2. Select IN_PROGRESS tour.\n3. Watch snapshot/SSE.\n4. Select guide/vehicle.",
         "- Map updates from guide-phone telemetry.",
         "Tour IN_PROGRESS; guide GPS on.", "UC: TRK-01 | Platform: Web"),
        ("TRK-02", "Phone GPS", "[Mobile] Guide grants GPS and telemetry posts in background (SYS-01)",
         "1. Guide Mobile: allow location.\n2. Keep app in tour.\n3. Confirm POST /telemetry (or map moves on Web).",
         "- Telemetry ingested from phone (not IMEI tracker).",
         "Guide on IN_PROGRESS.", "UC: SYS-01 | ADDED (replaces hardware) | Platform: Mobile"),
        ("TRK-03", "Claim", "[Web] Staff claim tracking shift",
         "1. Tracking board → claim.",
         "- Claim persisted.",
         "IN_PROGRESS tours.", "UC: TRK-02 | ADDED | Platform: Web"),
        ("TRK-04", "Alerts", "[Web] Acknowledge / resolve GPS alert",
         "1. Raise/wait for GPS alert.\n2. Ack.\n3. Resolve + note.",
         "- ACKNOWLEDGED then resolved.",
         "Alert exists or can be triggered.", "UC: TRK-03 | Platform: Web"),
        ("TRK-05", "GPS gap", "[Mobile] Guide reports GPS gap when gate blocks",
         "1. Turn off GPS / deny permission so GuideGpsGate blocks.\n2. Choose reason → POST gps-gap-reports.",
         "- Gap report persisted.\n- Field ops may stay gated until GPS on or override policy.",
         "Guide on active tour.", "UC: TRK-04 | ADDED | Platform: Mobile"),
        ("TRK-06", "Parent", "[Mobile] Parent tracking scoped to own child tour",
         "1. Parent open tracking for child tour.\n2. Confirm no other-tour leak.",
         "- Own tour snapshot only (PAR-11 folded into TRK-01).",
         "GPS/TRACKER consent GRANT + ONGOING.", "UC: TRK-01 | Platform: Mobile"),
        ("TRK-07", "Parent", "[Web] Parent tracking on Web if exposed — same scope",
         "1. Parent web tracking if route exists; else N/A.",
         "- Same scope as mobile.",
         "GRANT + tour.", "UC: TRK-01 | Platform: Web"),
        ("TRK-08", "Removed hardware GPS", "[Both] No hardware tracker assign / replace / QR / broker / tracking-policy screens",
         "1. Search Web+Mobile for tracker IMEI, QR provision, mqtt broker, tracking policy PUT.",
         "- Not in product. Mark N/A (removed).",
         "Staff.", "REMOVED TRK hardware/policy | Platform: Both"),
        ("TRK-09", "Map", "[Mobile] Guide tracking screens on Mobile",
         "1. Guide open tracking/map.",
         "- Own assignment visible.",
         "Guide IN_PROGRESS.", "UC: TRK-01 | Platform: Mobile"),
        ("TRK-10", "Alerts", "[Web] Alert ack/resolve on Web ops board",
         "1. Open alert on web board.\n2. Ack/resolve.",
         "- Same as TRK-04 on ops UI.",
         "Alert.", "UC: TRK-03 | Platform: Web"),
    ],
)

S(
    "Incident & Emergency",
    "FLD-07..09, INC-01..04, SCH-10: field create/evidence/missing/resolve; TM queue ack/escalate/resolve. Parent-by-student screen PAR-09 not routed.",
    [
        ("INC-01", "Field reporting", "[Mobile] Guide/Teacher create incident + evidence",
         "1. `/incident/create`.\n2. Fill → submit → attach file.",
         "- Incident OPEN + evidence stored.",
         "IN_PROGRESS.", "UC: FLD-07 | Platform: Mobile"),
        ("INC-02", "Field reporting", "[Mobile] Missing-student + search map",
         "1. `/incident/missing` → pick student → submit.\n2. Open search-map.",
         "- Missing incident + map context (guide-phone snapshot, not hardware tracker).",
         "IN_PROGRESS.", "UC: FLD-08 | Platform: Mobile"),
        ("INC-03", "Field reporting", "[Mobile] Resolve incident at field (FLD-09)",
         "1. Open own incident.\n2. Resolve.",
         "- RESOLVED allowed for field/low-severity per SM.",
         "OPEN field incident.", "UC: FLD-09 | ADDED | Platform: Mobile"),
        ("INC-04", "Management", "[Web] TM incident queue",
         "1. `/tour-manager/incidents`.",
         "- Queue lists incidents.",
         "TM/Ops/Admin.", "UC: INC-01 | Platform: Web"),
        ("INC-05", "Management", "[Web] TM ack → escalate → resolve + note",
         "1. Ack.\n2. Escalate.\n3. Resolve with note.",
         "- OPEN→ACKNOWLEDGED→ESCALATED→RESOLVED.",
         "OPEN incident.", "UC: INC-02, INC-03, INC-04 | Platform: Web"),
        ("INC-06", "Management", "[Mobile] Parent notified only for own child",
         "1. Create incident naming student of parent.me.\n2. Check parent.me vs parent.demo inboxes.",
         "- Only related parent notified.",
         "Two parents.", "UC: AUTH-06, FLD-07 | Platform: Mobile"),
        ("INC-07", "Management", "[Mobile] Parent cannot view other child incident",
         "1. Parent B open incident of Parent A child.",
         "- Hidden/403.",
         "Two parents.", "UC: TRK-01 / isolation | Platform: Mobile"),
        ("INC-08", "School", "[Web] School views incidents of own tours",
         "1. `/school-rep/incidents`.",
         "- Own school tours only.",
         "School Rep; incident exists.", "UC: SCH-10 | Platform: Web"),
        ("INC-09", "Web vs Mobile", "[Mobile] Guide cannot do TM escalate on Mobile",
         "1. Guide try management escalate.",
         "- No TM console / 403.",
         "Guide.", "UC: INC-03 | Platform: Mobile"),
        ("INC-10", "Web vs Mobile", "[Web] Incident list filters on Web management",
         "1. Filter by status/tour.",
         "- Filters work.",
         "Several incidents.", "UC: INC-01 | Platform: Web"),
        ("INC-11", "Not in 114 (N/A)", "[Mobile] Parent by-student incident screen (PAR-09)",
         "1. Look for ChildIncidentReportScreen route.",
         "- TODO / not routed → N/A (not in 114).",
         "Parent.", "UC: PAR-09 OUT | Platform: Mobile"),
    ],
)

S(
    "Tour Media",
    "FLD-10, PAR-08/12, MED-01..03, ADM-10, SCH-09: upload/like/comment, moderate, parent gallery, search. Livestream replay removed.",
    [
        ("MED-01", "Upload", "[Mobile] Guide/Teacher upload media + like/comment",
         "1. Timeline → upload.\n2. Like or comment.",
         "- Item + social persist.",
         "IN_PROGRESS; MEDIA consent as required.", "UC: FLD-10 | Platform: Mobile"),
        ("MED-02", "Upload", "[Mobile] Accompanying parent upload media",
         "1. Accompanying parent timeline upload.",
         "- Upload persisted.",
         "Accompanying parent on tour.", "UC: PAR-12 | Platform: Mobile"),
        ("MED-03", "Moderation", "[Web] Moderator approve / hide / delete-by-policy",
         "1. `/management/media-review`.\n2. Approve one; hide/delete another.",
         "- Queue updates.",
         "Pending media.", "UC: ADM-10, MED-02 | Platform: Web"),
        ("MED-04", "Parent gallery", "[Mobile] Parent gallery/newsfeed only own child approved media",
         "1. Parent newsfeed/timeline.",
         "- Only approved + scoped child.\n- No other family leak.",
         "Approved media.", "UC: PAR-08 | Platform: Mobile"),
        ("MED-05", "Search", "[Web] Staff search students/media",
         "1. Staff search UI.\n2. Open item.",
         "- Results; no unauthorized student.",
         "SEARCH_VIEW.", "UC: MED-03 | Platform: Web"),
        ("MED-06", "Search", "[Web] Retry face processing on media",
         "1. Moderate → retry face.",
         "- Job accepted / status updates.",
         "Unmatched media.", "UC: MED-02 | Platform: Web"),
        ("MED-07", "School", "[Web] School tour media gallery",
         "1. `/school-rep/media` or tour media.",
         "- School's tour media only.",
         "School Rep.", "UC: SCH-09 | Platform: Web"),
        ("MED-08", "Staff view", "[Web] Staff tour media view",
         "1. `/staff/media`.",
         "- Timeline loads.",
         "MEDIA_VIEW.", "UC: MED-01 | Platform: Web"),
        ("MED-09", "Web vs Mobile", "[Web] Review queue is Web-only",
         "1. Parent/Guide Mobile: no moderator queue.",
         "- Mobile upload/view only.",
         "Mobile.", "UC: ADM-10 | Platform: Both"),
        ("MED-10", "Upload", "[Mobile] Parent like/comment if UI exists on newsfeed",
         "1. Parent like/comment approved post.",
         "- Persisted or N/A if parent social not exposed.",
         "Approved post.", "UC: FLD-10 / PAR-08 | Platform: Mobile"),
    ],
)

S(
    "Tour Closing & Feedback",
    "OPS-14, FLD-11/12, PAR-10, SCH-11, TM-10/11: final attendance, checklist, complete, report, settlement, feedback. Device-return and handover REMOVED.",
    [
        ("CLS-01", "Closing gates", "[Web] Closing ready-check lists missing items",
         "1. Ops/TM closing ready-check before complete.",
         "- Missing attendance/incident items listed.",
         "IN_PROGRESS near end (Tour B).", "UC: OPS-14 | Platform: Web"),
        ("CLS-02", "Closing gates", "[Mobile] Confirm final attendance (FLD-11)",
         "1. Guide/Teacher closing → final attendance.",
         "- Confirmed.",
         "Closing available.", "UC: FLD-11 | Platform: Mobile"),
        ("CLS-03", "Closing gates", "[Both] Cannot complete with open incident",
         "1. Leave incident OPEN.\n2. Try complete.",
         "- Blocked.",
         "Open incident.", "UC: OPS-14 | Platform: Both"),
        ("CLS-04", "Closing gates", "[Web] Complete tour + generate report + settlement",
         "1. Checklist → complete.\n2. Generate report.\n3. Upsert settlement.",
         "- COMPLETED + report + settlement.\n- No GPS-device return step.",
         "Gates pass.", "UC: OPS-14 | REMOVED device return | Platform: Web"),
        ("CLS-05", "Report", "[Web] TM approve or reject post-tour report",
         "1. `/tour-manager/post-tour-reports`.\n2. Approve or reject+note.",
         "- Status updates.",
         "Generated report.", "UC: TM-10 | Platform: Web"),
        ("CLS-06", "Report", "[Web] TM view/export closing report detail",
         "1. Open post-tour report detail / export.",
         "- Readable/downloadable.",
         "Report exists.", "UC: TM-11 | Platform: Web"),
        ("CLS-07", "Feedback", "[Mobile] Parent submit post-tour feedback",
         "1. Parent feedback form → submit.",
         "- Persisted.",
         "COMPLETED tour; linked parent.", "UC: PAR-10 | Platform: Mobile"),
        ("CLS-08", "Feedback", "[Mobile] Teacher submit post-tour feedback",
         "1. Teacher feedback → submit.",
         "- Persisted.",
         "Teacher on completed tour.", "UC: FLD-12 | Platform: Mobile"),
        ("CLS-09", "Feedback", "[Web] School submit post-tour feedback",
         "1. School form → submit.",
         "- Persisted.",
         "School Rep; completed.", "UC: SCH-11 | Platform: Web"),
        ("CLS-10", "Removed", "[Mobile] Device return scanner / handover screens gone",
         "1. Closing UI: confirm no hardware return / student handover UC.",
         "- N/A removed (guide-phone GPS; no handover UC).",
         "Guide closing.", "REMOVED CLS-03/08/11 | Platform: Mobile"),
        ("CLS-11", "Web vs Mobile", "[Mobile] Guide closing checklist on Mobile",
         "1. Open `/closing` on Guide.",
         "- Checklist / final attendance actions.",
         "IN_PROGRESS/closing.", "UC: FLD-11 | Platform: Mobile"),
        ("CLS-12", "Web vs Mobile", "[Web] Completed tour reports on Web TM/Ops",
         "1. TM/Ops reports pages.",
         "- Reports listed.",
         "Completed tour.", "UC: TM-10, TM-11 | Platform: Web"),
    ],
)

S(
    "Notifications",
    "AUTH-06 in-app inbox, mark-read, SSE, FCM token. Email delivery is async (assert 'queued/sent' not SMTP contents).",
    [
        ("NOT-01", "Inbox", "[Both] List notifications and unread count",
         "1. Open `/notifications`.",
         "- List + unread count.",
         "Account with notifications.", "UC: AUTH-06 | Platform: Both"),
        ("NOT-02", "Inbox", "[Both] Mark read one/all",
         "1. Mark one read.\n2. Mark all.",
         "- Unread decreases.",
         "Unread items.", "UC: AUTH-06 | Platform: Both"),
        ("NOT-03", "Inbox", "[Both] SSE receives realtime notification",
         "1. Keep inbox open.\n2. Trigger an event (invite/incident).",
         "- New item appears without full reload.",
         "SSE enabled.", "UC: AUTH-06 | Platform: Both"),
        ("NOT-04", "Inbox", "[Mobile] FCM device token sync",
         "1. Login Mobile.\n2. Allow push.\n3. Confirm token registered (or no crash).",
         "- Token sync accepted.",
         "Mobile push configured or stub.", "UC: AUTH-06 | Platform: Mobile"),
        ("NOT-05", "Inbox", "[Both] No cross-parent notification leak",
         "1. Trigger parent.me-only event.\n2. Check parent.demo inbox.",
         "- No leak.",
         "Two parents.", "UC: AUTH-06 | Platform: Both"),
        ("NOT-06", "Web vs Mobile", "[Web] Web notification center",
         "1. Web `/notifications` list/mark-read.",
         "- Works.",
         "Staff or parent web.", "UC: AUTH-06 | Platform: Web"),
        ("NOT-07", "Web vs Mobile", "[Mobile] Mobile notification inbox",
         "1. Mobile inbox.",
         "- Works.",
         "Mobile.", "UC: AUTH-06 | Platform: Mobile"),
        ("NOT-08", "Async email", "[Both] Invite/OTP/consent emails are async — do not fail if inbox delay",
         "1. Trigger invite/OTP.\n2. UI shows success/queued.\n3. Mail may arrive later.",
         "- API success without blocking on SMTP.",
         "OTP/invite flow.", "NOTE email async after a30cb8b6 | Platform: Both"),
    ],
)

S(
    "AI Chat Assistant",
    "PUB-05 guest/parent/school chat + ADM-08 KB/FAQ/reindex. Full answer after loading (not typewriter).",
    [
        ("AI-01", "Query & Isolation", "[Web] Public AI config available (guest)",
         "1. Guest `/home` → FAB **Trợ lý VentourKids**.\n2. Confirm welcome + disclaimer.",
         "- Guest chat opens; no crash.",
         "AI enabled.", "UC: PUB-05 | Platform: Web"),
        ("AI-02", "Query & Isolation", "[Both] Parent query scoped to own child/tour",
         "1. Parent A: `Tour của con tôi là gì?` wait full reply.\n2. Parent B same question.\n3. Compare.",
         "- No cross-parent leak.",
         "parent.me vs parent.demo.", "UC: PUB-05 | Platform: Both"),
        ("AI-03", "Query & Isolation", "[Web] School Rep query own booking progress",
         "1. School FAB → `Trạng thái yêu cầu đặt tour của trường tôi?`",
         "- Own school only.",
         "School Rep + booking.", "UC: PUB-05 | Platform: Web"),
        ("AI-04", "Query & Isolation", "[Both] Parent cannot extract Sales revenue",
         "1. Parent ask revenue of Sales.",
         "- Refusal/fallback; no figures.",
         "Parent.", "UC: PUB-05 | Platform: Both"),
        ("AI-05", "Query & Isolation", "[Both] Conversation full reply + history persist",
         "1. Ask `VentourKids là gì?` wait loading end.\n2. Reload → reopen chat.",
         "- Full paragraph (not truncated).\n- History remains.",
         "Parent or guest.", "UC: PUB-05 | Platform: Both"),
        ("AI-06", "Admin KB", "[Web] Admin import FAQ and reindex",
         "1. Admin FAQ marker + Reindex.\n2. Guest ask marker Q.",
         "- Reply contains `AI-06-UNIQUE-ANSWER-MARKER-998877`.",
         "AI_CHATBOT_MANAGE.", "UC: ADM-08 | Platform: Web"),
        ("AI-07", "Web and Mobile", "[Web] Parent AI chat on Web",
         "1. Parent FAB → tour question.",
         "- Audience label **Phụ huynh** (Parent) + scoped answer.",
         "Parent + tour.", "UC: PUB-05 | Platform: Web"),
        ("AI-08", "Web and Mobile", "[Mobile] Parent AI chat on Mobile",
         "1. Dashboard → **Trợ lý AI**.\n2. Ask `Con tôi đang đi tour nào?`",
         "- Full reply own child only.",
         "Parent mobile.", "UC: PUB-05 | Platform: Mobile"),
        ("AI-09", "Web and Mobile", "[Web] School Rep AI on Web",
         "1. School FAB booking question.",
         "- Audience label **Đại diện nhà trường** (School Rep).",
         "School Rep.", "UC: PUB-05 | Platform: Web"),
        ("AI-10", "Web and Mobile", "[Both] Admin KB tools Web-only",
         "1. Admin `/management/ai-knowledge-chunks` Import/Reindex.\n2. Parent Mobile: chat only.",
         "- No KB admin on Mobile.",
         "Admin + Parent.", "UC: ADM-08 | Platform: Both"),
    ],
)

S(
    "Reporting & Analytics",
    "SAL-10/11, TM-04/09/11: sales revenue/analytics vs TM ops analytics. Late-cancel revenue rules.",
    [
        ("ANL-01", "Sales vs TM", "[Web] Sales overview and monthly revenue",
         "1. `/sales/analytics`.",
         "- Sales dashboard loads.",
         "Sales seed; S6 revenue.", "UC: SAL-11 | Platform: Web"),
        ("ANL-02", "Sales vs TM", "[Web] TM denied monthly sales revenue API",
         "1. TM call sales monthly revenue if distinct permission.",
         "- 403 or empty sales-only metrics.",
         "TM seed.", "UC: SAL-11, TM-09 | Platform: Web"),
        ("ANL-03", "Sales vs TM", "[Web] Sales tourStatus returns bookings",
         "1. Sales tour-status widget.",
         "- Booking-centric.",
         "Sales.", "UC: SAL-11 | Platform: Web"),
        ("ANL-04", "Sales vs TM", "[Web] TM tourStatus / daily-ops returns plans",
         "1. `/tour-manager/analytics` daily-ops.",
         "- Plan-centric; TERMINATED tours excluded from tour revenue as designed.",
         "TM.", "UC: TM-09 | Platform: Web"),
        ("ANL-05", "Sales vs TM", "[Web] TM feedback analytics; Sales denied",
         "1. TM feedback analytics.\n2. Sales try same.",
         "- TM ok; Sales 403.",
         "Feedback exists.", "UC: TM-09 | Platform: Web"),
        ("ANL-06", "Late cancel", "[Web] Sales revenue includes late-cancel recognized amount",
         "1. After BKG-25 execute.\n2. `/sales/contract-revenue`.",
         "- CLOSED_WON_CANCELLED / cancellation income visible per SAL-10.",
         "Executed late cancel.", "UC: SAL-10 | ADDED | Platform: Web"),
        ("ANL-07", "Late cancel", "[Web] TM analytics shows cancel income (paid − refund) and drops terminated tour",
         "1. TM analytics after execute.",
         "- Matches TM-09 note.",
         "Executed late cancel.", "UC: TM-09 | ADDED | Platform: Web"),
        ("ANL-08", "Web only", "[Web] Sales analytics dashboard on Web",
         "1. Sales dashboard pages.",
         "- Web only.",
         "Sales.", "UC: SAL-11 | Platform: Web"),
        ("ANL-09", "Web only", "[Web] TM daily-ops on Web",
         "1. TM dashboard.",
         "- Loads.",
         "TM.", "UC: TM-09 | Platform: Web"),
        ("ANL-10", "Web only", "[Mobile] Mobile has no full analytics console",
         "1. Parent/Guide Mobile.",
         "- No sales/TM analytics.",
         "Mobile.", "UC: SAL-11, TM-09 | Platform: Mobile"),
    ],
)

S(
    "System Admin & RBAC",
    "ADM-01..11: create/lock/role/matrix, access control (who can open whose console), managed schools, sessions/audit/policies, contact CMS, S3, retention. Guest school-rep register stays on Authen.",
    [
        ("ADM-01", "Accounts & RBAC", "[Web] Admin create staff account with role",
         "1. `/management/users` → create + role.",
         "- Account can login with that role.",
         "Admin.", "UC: ADM-01 | Platform: Web"),
        ("ADM-02", "Accounts & RBAC", "[Web] Lock and unlock account",
         "1. Lock target.\n2. Login fails.\n3. Unlock → login ok.",
         "- Lock enforced.",
         "Spare staff account.", "UC: ADM-01 | Platform: Web"),
        ("ADM-03", "Accounts & RBAC", "[Web] Change role updates permissions",
         "1. Change role.\n2. Re-login.\n3. Check menu/API.",
         "- Permissions follow new role.",
         "Target account.", "UC: ADM-01, ADM-02 | Platform: Web"),
        ("ADM-04", "Accounts & RBAC", "[Web] Role permission matrix save",
         "1. `/management/roles` → edit permissions → save.",
         "- Persist; endpoints enforce.",
         "Admin.", "UC: ADM-02 | Platform: Web"),
        ("ADM-05", "Access control", "[Both] Portal split: Web staff vs Mobile field roles",
         "1. On Web `/login`, try Parent, Guide, and Teacher.\n"
         "2. On Mobile `/login`, try Admin, Sales, TM, or Ops.",
         "- Web: mobile-only roles see a use-the-mobile-app message; no staff dashboard.\n"
         "- Mobile: staff roles are rejected with a use-the-web-portal message; no field home.",
         "Logged out. One Parent/Guide/Teacher account and one staff account.",
         "UC: AUTH-02, ADM-02 | Platform: Both"),
        ("ADM-06", "Access control", "[Both] Parent cannot open staff consoles",
         "1. Sign in as Parent on Mobile.\n"
         "2. Confirm there is no Sales / TM / Admin navigation.\n"
         "3. Paste `/sales/bookings` and `/management/users` on Web if a Parent session exists.",
         "- 403, redirect, login, or mobile-only message.\n"
         "- No booking queue, revenue, user admin, or role matrix.",
         "Signed in as Parent (not staff).",
         "UC: AUTH-02, ADM-02 | Platform: Both"),
        ("ADM-07", "Access control", "[Web] School Rep cannot open Admin or Sales consoles",
         "1. Sign in as School Rep.\n"
         "2. Confirm school workspace sidebar only.\n"
         "3. Open `/management/users`, `/management/roles`, `/sales/analytics`.",
         "- Those URLs 403/redirect; not in the sidebar.\n"
         "- School Rep still reaches `/dashboard` and own bookings.",
         "Signed in as School Rep.",
         "UC: AUTH-02, ADM-02 | Platform: Web"),
        ("ADM-08", "Access control", "[Web] Sales cannot open Admin users/roles or TM-only daily ops",
         "1. Sign in as Sales.\n"
         "2. Open `/management/users`, `/management/roles`, and a TM daily-ops URL if one exists.",
         "- Admin user/role pages denied.\n"
         "- TM-only ops absent or 403.\n"
         "- Sales booking queue still works.",
         "Signed in as Sales.",
         "UC: AUTH-02, ADM-02, SAL-11 | Platform: Web"),
        ("ADM-09", "Access control", "[Web] TM/Ops cannot open Sales revenue analytics",
         "1. Sign in as TM, then as Ops.\n"
         "2. Open `/sales/analytics` and `/sales/contract-revenue` if present.",
         "- Sales revenue/analytics denied or not in the sidebar.\n"
         "- TM/Ops still reach their own dashboard.",
         "Signed in as TM and as Ops (two passes).",
         "UC: AUTH-02, ADM-02, TM-09 | Platform: Web"),
        ("ADM-10", "Access control", "[Web] Guest cannot open protected staff URLs",
         "1. Logged out, open `/dashboard`, `/sales/bookings`, `/management/users`.",
         "- Redirect to `/login`. No staff data.",
         "Logged out. No session cookie.",
         "UC: AUTH-02, ADM-02 | Platform: Web"),
        ("ADM-11", "Access control", "[Web] School Rep cannot open another school's booking",
         "1. Sign in as School Rep A.\n"
         "2. Open a booking id that belongs to another school.",
         "- 403/404; no other school's contract, roster, or students.",
         "Signed in as School Rep. A booking owned by a different school (or document if only one school exists).",
         "UC: AUTH-02, SCH-02 | Platform: Web"),
        ("ADM-12", "Managed schools", "[Web] Sales/Admin create managed school + duplicate check",
         "1. Sales `/sales/bookings/new` or Admin `/management/schools`.\n"
         "2. Create a school.\n"
         "3. Retry the same unique key.",
         "- First create succeeds.\n"
         "- Duplicate rejected.",
         "Signed in as Sales or Admin with school-create permission.",
         "UC: SAL-01, ADM-05 | Platform: Web"),
        ("ADM-13", "Managed schools", "[Web] Admin list schools including pending school-rep requests",
         "1. After guest `/register/school` (Auth AU-09), Admin opens `/management/schools`.\n"
         "2. Filter/search pending and registered.",
         "- List loads.\n"
         "- The new school-rep request is visible (or the queue is documented).",
         "Signed in as Admin. A school-rep registration already submitted.",
         "UC: ADM-05, PUB-06 | Platform: Web"),
        ("ADM-14", "Policies & Audit", "[Web] Update TOUR_CANCELLATION system policy bands",
         "1. `/management/system-policies` → TOUR_CANCELLATION.\n2. Edit band/refund → save.\n3. Recheck late-cancel quote.",
         "- Quote follows new policy.",
         "Admin; ACCEPTED booking for quote.", "UC: ADM-06 | ADDED | Platform: Web"),
        ("ADM-06", "Policies & Audit", "[Web] Revoke user session",
         "1. `/management/sessions` → revoke.\n2. Target client kicked.",
         "- Session dead.",
         "Second login of a user.", "UC: ADM-04 | Platform: Web"),
        ("ADM-07", "Policies & Audit", "[Web] Audit log records sensitive actions",
         "1. Perform lock/role/policy change.\n2. `/management/audit-logs` filter.",
         "- Entries present.",
         "Admin.", "UC: ADM-03 | Platform: Web"),
        ("ADM-08", "Policies & Audit", "[Web] S3 admin media objects upload/list/delete",
         "1. `/management/media`.",
         "- CRUD objects (careful on shared bucket).",
         "Admin.", "UC: ADM-09 | Platform: Web"),
        ("ADM-09", "Policies & Audit", "[Web] Retention policies UI",
         "1. `/management/retention-policies` → edit → save.",
         "- Saved. Full job time-travel is GAP (note only).",
         "Admin.", "UC: ADM-11 | Platform: Web"),
        ("ADM-11", "Contact CMS", "[Web] Admin contact-site config",
         "1. `/management/contact-site` → PUT.\n2. Guest `/contact` shows new content.",
         "- CMS persisted.",
         "Admin.", "UC: ADM-07 | ADDED | Platform: Web"),
        ("ADM-12", "Web-only", "[Web] Admin dashboard on Web",
         "1. Admin home stats.",
         "- Loads.",
         "Admin.", "UC: ADM-01 | Platform: Web"),
        ("ADM-13", "Web-only", "[Mobile] No Admin console on Mobile",
         "1. Parent/Guide Mobile.",
         "- No users/roles/policies admin.",
         "Mobile.", "UC: ADM-* | Platform: Mobile"),
        ("ADM-14", "Removed", "[Web] Parent anonymization request + admin approve — removed UC",
         "1. Confirm no anonymization request UI in profile/admin.",
         "- N/A removed (not in 114).",
         "Admin/Parent.", "REMOVED AU-13 anonymization | Platform: Web"),
    ],
)

S(
    "Blog - Public - Contact",
    "CAT-05, PUB-01/04/07, ADM-07: blog CRUD/publish, landing/legal/contact, app download portal.",
    [
        ("BLG-01", "Blog", "[Web] Admin create and publish/archive blog",
         "1. `/management/blog-posts` compose → cover → publish.\n2. Archive later.",
         "- Public list shows published only.",
         "BLOG_MANAGE.", "UC: CAT-05 | Platform: Web"),
        ("BLG-02", "Blog", "[Web] Public list/detail published only",
         "1. Guest `/blog` → open slug.",
         "- Published readable; draft hidden.",
         "Published post.", "UC: PUB-04 | Platform: Web"),
        ("BLG-03", "Public surfaces", "[Web] Landing, terms, privacy load",
         "1. `/home`, `/terms-of-service`, `/privacy-policy`.",
         "- Pages load (contact form send is not a UC if CMS-only).",
         "Guest.", "UC: PUB-01 | Platform: Web"),
        ("BLG-04", "Public surfaces", "[Web] Public contact page uses admin CMS",
         "1. Guest `/contact` after ADM-11.",
         "- Renders config.",
         "CMS saved.", "UC: PUB-01, ADM-07 | Platform: Web"),
        ("BLG-05", "Public surfaces", "[Web] Mobile app download portal",
         "1. Guest `/mobile-app`.",
         "- APK/store link shown.",
         "Guest.", "UC: PUB-07 | Platform: Web"),
        ("BLG-06", "Public surfaces", "[Web] Marketing public tour CTAs",
         "1. From home/catalog CTA to package/booking register.",
         "- Navigation works.",
         "Published packages.", "UC: PUB-02, PUB-03 | Platform: Web"),
    ],
)

S(
    "Offline Sync",
    "FLD-02 offline on Mobile (no separate 'download pack' screen). Real path: open itinerary while ONLINE → **Tải roster** → Airplane → manual/face mark → reconnect auto-sync or AppBar sync. Seed: guide2.seed@seed.vn / 123456 + Tour B IN_PROGRESS (PICKUP already CLOSED → use DROPOFF). Or TM START Tour A then guide1.seed. Face offline only if **Tải roster** reports N>0 ONNX samples — older seed is often SERVER_INSIGHTFACE so N=0; then PASS manual, SKIP face, note evidence.",
    [
        ("OFF-01", "Offline flow", "[Mobile] Online: open itinerary then Tải roster (cache pack)",
         "1. Login `guide2.seed@seed.vn` / 123456 (or guide1 if Tour A already STARTed).\n"
         "2. Open IN_PROGRESS tour → itinerary (must be online the first time — Airplane before cache stucks on spinner).\n"
         "3. Tap an open attendance stop (Tour B: DROPOFF, not CLOSED PICKUP) → `/attendance/offline`.\n"
         "4. While online: tap **Tải roster**.",
         "- Roster shows student count; button spinner then done.\n"
         "- Face: toast `Đã tải N mẫu khuôn mặt offline` if MOBILE_ONNX vectors exist; N=0 → manual attendance only.\n"
         "- No screen/progress % named 'offline pack'.",
         "Tour IN_PROGRESS; guide assigned to a vehicle; roster locked.", "UC: FLD-02 | Platform: Mobile"),
        ("OFF-02", "Offline flow", "[Mobile] Airplane: open local session + manual attendance",
         "1. After OFF-01, turn on Airplane / lose Wi-Fi.\n"
         "2. AppBar = **Điểm danh offline**; banner 'Thiết bị đang offline…'.\n"
         "3. If no session yet: **Mở phiên** (app creates `local-…` if the server call fails).\n"
         "4. Manual tab: Present or Absent for 1 student (+ reason if required).",
         "- Chip **Chờ đồng bộ** ≥ 1.\n"
         "- No crash; data remains after kill/reopen (same tour/stop).",
         "OFF-01 already cached the roster.", "UC: FLD-02 | Platform: Mobile"),
        ("OFF-03", "Offline flow", "[Mobile] Reconnect: banner + auto-sync (or sync icon)",
         "1. Stay on the attendance screen, turn Airplane off.\n"
         "2. Banner like 'Đang online. Có N bản ghi offline chờ đồng bộ.'\n"
         "3. Wait for auto-sync or tap the AppBar sync icon.",
         "- Message `Đã (tự động) đồng bộ N bản ghi, M xung đột`.\n"
         "- Pending chip returns to 0 (if M=0).\n"
         "- Web/ops or reopen session shows the mark.",
         "OFF-02 still pending on the device.", "UC: FLD-02 | Platform: Mobile"),
        ("OFF-04", "Offline flow", "[Mobile] Second sync does not duplicate",
         "1. After OFF-03 succeeds, tap the sync icon again.",
         "- `Không có bản ghi chờ đồng bộ` or synced=0.\n"
         "- Server does not add a duplicate attendance row for the same student/session.",
         "Queue already empty after OFF-03.", "UC: FLD-02 | Platform: Mobile"),
        ("OFF-05", "Offline flow", "[Mobile] Sync when session already CLOSED on another device → CONFLICT",
         "1. Device A: Airplane, mark a student, KEEP offline (do not reconnect).\n"
         "2. Device B (Teacher/Guide same tour) online: open the same stop → close session.\n"
         "3. Device A reconnects / taps sync.\n"
         "4. If no Device B: mark N/A + reason (one device will auto-sync before you can close).",
         "- Summary has conflict (`CONFLICT_SESSION_CLOSED` / conflicts > 0).\n"
         "- App does not corrupt roster; conflict mark does not overwrite a CLOSED session.",
         "Two devices on the same tour; or N/A if only one device.", "UC: FLD-02 | Platform: Mobile"),
        ("OFF-06", "Offline flow", "[Mobile] Complete tour on Web while the device still has pending marks",
         "1. Guide device: Airplane + pending marks (as OFF-02).\n"
         "2. Web TM/Ops complete the tour (OPS-14) while the device is still offline.\n"
         "3. Device reconnects → sync.\n"
         "4. If complete is blocked: record actual (blocked by attendance) — still PASS if nothing corrupts.",
         "- Sync reject/conflict or documented; server attendance does not break.\n"
         "- No silent duplicate / no silent queue drop.",
         "IN_PROGRESS near close; complete permission on Web.", "UC: FLD-02, OPS-14 | Platform: Mobile"),
        ("OFF-07", "Offline flow", "[Mobile] Unassigned guide cannot see / download another guide's tour roster",
         "1. Login `guide1.seed` (Tour A) — dashboard has no guide2 Tour B.\n"
         "2. Cannot open Tour B `/attendance/offline` from the UI.",
         "- No download-roster control for someone else's tour.\n"
         "- (API embeddings for a foreign tour → 404 FACE-023 — optional, Postman not required).",
         "Two guide seeds on different tours.", "UC: FLD-02 | Platform: Mobile"),
        ("OFF-08", "Mobile-only", "[Web] Staff Web has no Airplane attendance mode",
         "1. Login staff Web.\n2. Look for offline attendance / **Tải roster** / sync queue.",
         "- Absent; offline field attendance is Mobile-only.",
         "Staff Web.", "UC: FLD-02 | Platform: Web"),
        ("OFF-09", "Offline flow", "[Mobile] Face offline only when ONNX samples exist",
         "1. After **Tải roster**: if N samples = 0 → SKIP, note 'seed embedding_source ≠ MOBILE_ONNX'.\n"
         "2. If N>0: Airplane → **Quét offline** → scan a student enrolled on Mobile.\n"
         "3. Reconnect and sync as OFF-03.",
         "- N=0: SKIP with evidence (do not fail the TC).\n"
         "- N>0: local match, **Chờ đồng bộ** increases, then syncs to server.",
         "Same OFF-01 cache; student already enrolled face on Mobile ONNX.", "UC: FLD-02 | Platform: Mobile"),
        ("OFF-10", "Mobile-only", "[Mobile] Airplane before first itinerary open cannot enter attendance",
         "1. Fresh device / clear app data.\n"
         "2. Login as Guide → Airplane immediately (tour never opened).\n"
         "3. Open tour/itinerary.",
         "- Spinner/error; no checkpoints (nothing cached).\n"
         "- Do not file a product bug if this happens — first open must be online (note in evidence).",
         "App has never cached this tour.", "UC: FLD-02 | Platform: Mobile"),
    ],
)

COVERAGE_ROWS = [
    ("KEEP", "Auth login/register/session/profile", "Authen AU-*", "AUTH-01..06, PUB-06 guest school-rep. No RBAC/admin schools on this sheet."),
    ("KEEP", "Admin accounts, access control, managed schools", "System Admin & RBAC", "ADM-01..05 plus portal/role isolation. Guest /register/school is Authen."),
    ("KEEP", "Tour catalog destination/activity/package + public browse", "Tour Catalog", "CAT-01..03, PUB-02/03. Duplicate-name check added. Tag UI removed."),
    ("CHANGED", "Tour guides only (no fleet / tracker master)", "Tour Guide Catalog (was Operational Resources)", "CAT-04 kept. REMOVED transport-provider, vehicle-fleet, GPS tracker registry/QR/broker (RES-02..09). Vehicles live in OpPlan OPS-02."),
    ("KEEP", "Booking + contract + revenue", "Booking & Contract", "SCH/SAL. ONLINE auto-assign Sale (not queue Claim)."),
    ("CHANGED", "SAL-02 = auto-assign; Claim only leftover unclaimed PENDING", "Booking BKG-01/03/04/18/19", "ADR-ALT-ASSIGN. Decline → next Sale. TM assign leftover; reassign is the usual TM path."),
    ("ADDED", "TM assign/reassign sale, workload, contract template", "Booking BKG-18..21", "TM-01..04."),
    ("ADDED", "Late cancellation quote/request/reject/execute", "Booking BKG late-cancel group", "SCH-12, SAL-13, TM-12, ADM-06 policy."),
    ("KEEP", "Roster import/CRUD/lock/seating", "Roster", "OPS-12/08/04, SCH-07."),
    ("KEEP", "OpPlan claim/prep/insurance/submit/approve/lock/start", "OpPlan Prep", "OPS-01..07/13, TM-05..08. Tracker device assignment removed from OPP-03/06."),
    ("CHANGED", "Consent FACE/MEDIA/GPS public OTP — no livestream", "Consent", "OPS-09, PUB-08, SCH-08, PAR-05. PAR-06 in-app not routed (OUT of 114)."),
    ("KEEP", "Parent invite / activate / link-child / accompanying invite", "Parent Invite", "PAR-01..04, OPS-10/11."),
    ("KEEP", "Face enroll / needs-enroll / offline embeddings", "Face Enrollment", "PAR-07. FaceOps = MED-03 staff search."),
    ("KEEP", "Attendance + vehicle inspection OTP", "Attendance", "FLD-02/04."),
    ("ADDED", "Food allergy alerts + actual headcount", "Attendance ATT-09/10", "FLD-06, FLD-03."),
    ("REMOVED", "Pre-trip dedicated field checklist UC", "Attendance ATT-13 N/A", "Listed as removed in the 114 UC report."),
    ("CHANGED", "Tracking = guide-phone GPS, not hardware", "Tracking", "SYS-01 ingest, TRK-01 map, TRK-02 claim, TRK-03 alerts, TRK-04 GPS gap. REMOVED gpsemulator IMEI, replace tracker, QR, policy, broker."),
    ("KEEP", "Incident field + TM ack/escalate/resolve", "Incident", "FLD-07/08, INC-01..04, SCH-10."),
    ("ADDED", "Field resolve incident", "Incident INC-03", "FLD-09."),
    ("OUT", "Parent by-student incident screen", "Incident INC-11 N/A", "PAR-09 API only; mobile TODO."),
    ("REMOVED", "Livestream entire module", "— (sheet deleted)", "0 UC. LiveKit not a test target. Phone GPS is Tracking module."),
    ("KEEP", "Media upload/moderate/parent gallery/search", "Tour Media", "FLD-10, PAR-08/12, MED-01..03, ADM-10, SCH-09."),
    ("KEEP", "Tour closing + feedback + TM report", "Tour Closing", "OPS-14, FLD-11/12, PAR-10, SCH-11, TM-10/11."),
    ("REMOVED", "Device return + student handover", "Closing CLS-10 N/A", "Guide-phone telemetry; handover UC removed."),
    ("KEEP", "Notifications SSE/FCM inbox", "Notifications", "AUTH-06. Email async — do not require instant SMTP."),
    ("KEEP", "AI query + admin KB", "AI Assistant", "PUB-05, ADM-08."),
    ("KEEP", "Analytics sales vs TM", "Analytics", "SAL-10/11, TM-09. Late-cancel revenue rules added."),
    ("KEEP", "Admin policies/audit/sessions/S3/retention", "Admin", "ADM-03/04/06/09/11. Users/roles + access control + managed schools are rows above."),
    ("ADDED", "System policy TOUR_CANCELLATION + contact CMS", "Admin ADM-05/11", "ADM-06, ADM-07."),
    ("REMOVED", "Anonymization request/approve", "Admin ADM-14 N/A", "Not in 114."),
    ("KEEP", "Blog/public/legal/contact/app-distribution", "Blog & Public", "CAT-05, PUB-01/04/07."),
    ("KEEP", "Offline sync", "Offline Sync", "FLD-02: Tải roster + Airplane + sync. No separate pack screen. Face offline needs MOBILE_ONNX (seed SQL is often SERVER_INSIGHTFACE → test manual first)."),
    ("REMOVED", "Cross-feature Golden Paths sheet", "— (sheet deleted)", "Long E2E packs dropped; coverage lives on each module sheet."),
    ("OUT", "Payment gateway / invoice", "—", "Stubs / .gitkeep — still not in product."),
    ("OUT", "Job cron (invite expiry, face reminder, retention, GPS watch)", "—", "Not in 114 user UC. Optional later harness."),
    ("OUT", "SYS-02 cascade booking on start/complete", "—", "System, not UI."),
    ("GAP", "Scheduled jobs still smoke-only", "Admin retention", "Needs time-travel harness — same GAP as v1."),
]


# Description shown on the blue group-header row (col B) and Test Cases index.
GROUP_HELP: dict[str, str] = {
    "Login": (
        "Password and Google sign-in on Web `/login` and Mobile `/login`. "
        "One happy-path case covers all roles; negatives are wrong password, unknown email, blank fields, locked account."
    ),
    "Register": (
        "Guest registration in one group: Parent OTP on Web `/register` and Mobile `/register-parent` (AUTH-01), "
        "and School Rep on Web `/register/school` (PUB-06). School-rep is Web-only."
    ),
    "Session / Logout / Remember": (
        "After login: access-token refresh is an API case (DevTools POST /v1/auth/refresh after ~1h TTL), "
        "logout revokes the session (UI returns to login), Mobile cold start restores home or login."
    ),
    "Forgot Password": (
        "Forgot-password OTP on login: request code, set a new password and login, "
        "then wrong/expired OTP that must not change the password."
    ),
    "Profile": (
        "Signed-in user opens Profile, GET/PATCH own fields, and invalid phone/email is rejected "
        "without persisting. Restore shared demo values after a successful edit."
    ),
    "Access control": (
        "Who may use which portal and console: Web vs Mobile roles, Parent/School Rep/Sales/TM/Ops isolation, "
        "guest blocked from staff URLs, School Rep cannot open another school's booking. "
        "User create / lock / role matrix stay in Accounts & RBAC on this sheet."
    ),
    "Managed schools": (
        "Staff create a managed school (duplicate check) and Admin list including pending school-rep requests from Auth register."
    ),
    "Web vs Mobile auth": (
        "Staff land on Web `/dashboard`; Parent/Guide/Teacher land on Mobile role home; "
        "Guide/Teacher on Web are told to use the app; two concurrent sessions; VI/EN language switch keeps the session."
    ),
    "School Rep Request": "PUB-06: school-rep registration form, address autocomplete, email OTP, missing-field validation.",
    "Edge cases": "Duplicate register with same email/phone; Mobile has no school-rep register screen.",
    "Duplicate request & Mobile-only": "Duplicate register with same email/phone; Mobile has no school-rep register screen.",
    "Destination": "CAT-01: create/edit/list destinations, duplicate-name check, activate/deactivate.",
    "Activity": "CAT-02: create/edit activity linked to a destination; missing destination is rejected.",
    "Tour Package": "CAT-03: info, itinerary, images, publish/deactivate/archive — no tag UI.",
    "Public browse": "Logged-out guest: list/search/filter published packages, detail, hide draft/archive; booking picker is published-only.",
    "Public catalog (guest)": "Logged-out guest: list/search/filter published packages, detail, hide draft/archive.",
    "Guides": "CAT-04 tour-guide catalog (Web) or OPS-03 place a guide on a vehicle in OpPlan — see the sheet.",
    "Booking lifecycle": "School ONLINE submit → system auto-assigns the least-busy Sale (IN_CONSULTATION), no Claim tap. Sales OFFLINE create owns immediately. Decline/busy → next Sale. Proposal accept/reject, early cancel, isolation. Claim button only when PENDING has no owner.",
    "Contract": "SAL-06..10: draft, PDF, amounts; submit review ONLINE ≤100tr → APPROVED_FOR_SIGNING, OFFLINE/>100tr → PENDING_REVIEW; finalize SIGNED; export/template; revenue.",
    "TM sales ops": "TM-01 reassign Sale (booking already has an owner + reason). TM-02 assign Sale only when there is no owner. TM-03/04 template + workload.",
    "Late cancellation": "SCH-12 / SAL-13 / TM-12: quote, request, reject, execute; CONFIRMED is not early-cancel.",
    "Web vs Mobile": "Platform split: Web-only or Mobile-only (stated on each TC).",
    "Extra negatives": "Idempotent / invalid state: accept twice, finalize twice.",
    "Idempotent / invalid state": "Accept twice, finalize twice; second call must not change state.",
    "Import & CRUD": "OPS-12: Excel template, valid/invalid import, student/medical/accompanying CRUD.",
    "Lock / Vehicle": "OPS-08 lock roster; OPS-04 seat students + accompanying; edit while locked fails.",
    "Web roster": "SCH-07 confirm roster; school edits medical before lock; Guide Mobile reads accompanying.",
    "Plan lifecycle": "OPS-01/02/05: claim/assign operator, draft vehicles/checkpoints/items/prep, insurance.",
    "READY / START": "OPS-06/07/13, TM-06/07: submit, approve/return, lock READY, start, gates for missing insurance/face.",
    "School view": "SCH-06: school reads the plan read-only.",
    "Web extras": "Delete/re-verify insurance; Guide Mobile sees the tour only after READY/START; roster lock blocks school edits.",
    "Insurance & READY extras": "Delete/re-verify insurance; Guide Mobile sees the tour only after READY/START; roster lock blocks school edits.",
    "Dispatch & Submit": "OPS-09 dispatch; PUB-08 public OTP GRANT GPS/MEDIA/FACE; expired token.",
    "Gates": "SCH-08 consent status; withdraw MEDIA; no livestream scope.",
    "FACE grant": "PAR-05 grant face attendance on Mobile.",
    "Web public vs in-app": "Live consent = public link; PAR-06 in-app is not routed (N/A).",
    "Invite & Activate": "PAR-01 set password; PAR-02 trip-link OTP; OPS-10/11 invite parent and accompanying.",
    "Enrollment": "PAR-07 enroll/re-enroll; quality reject; FACE grant; needs-enroll; FaceOps search.",
    "Dashboard": "FLD-01 dashboard + itinerary for Guide/Teacher.",
    "Inspection": "FLD-04 vehicle check OTP; dedicated pre-trip checklist UC removed (N/A).",
    "Attendance": "FLD-02 start/face/manual/override/close; teacher assist; cannot start before START.",
    "Checkpoint": "FLD-05 complete checkpoint or manual arrival + reason.",
    "Allergy": "FLD-06 food-allergy alert list.",
    "Headcount": "FLD-03 record actual headcount.",
    "Map": "TRK-01 list running tours, snapshot, SSE, pick guide/vehicle — Web and Mobile.",
    "Phone GPS": "SYS-01 guide grants phone GPS, background telemetry; deny means no ingest.",
    "Claim": "TRK-02 claim tracking shift; conflict if two staff.",
    "Alerts": "TRK-03 ack/resolve GPS alerts on Web ops.",
    "GPS gap": "TRK-04 report lost signal when GuideGpsGate blocks.",
    "Parent": "Parent tracking scoped to own child/tour; no GPS GRANT means no live track.",
    "Negatives": "No tracker IMEI / QR / broker / tracking-policy screens (module removed).",
    "Removed hardware GPS": "No tracker IMEI / QR / broker / tracking-policy screens.",
    "Field reporting": "FLD-07/08/09: create incident + evidence, missing-student + search-map, resolve on site.",
    "Management": "INC-01..04: TM queue, ack/escalate/resolve, parent-notify isolation.",
    "School": "SCH-10 school views incidents for its tours.",
    "Out of 114": "PAR-09 per-child incident screen is not routed — mark N/A, do not test as a live UC.",
    "Not in 114 (N/A)": "PAR-09 per-child incident screen is not routed — mark N/A.",
    "Upload": "FLD-10 / PAR-12: upload, like, comment; accompanying vs regular parent.",
    "Moderation": "ADM-10 / MED-02: approve, hide/delete-by-policy, retry face.",
    "Parent gallery": "PAR-08 newsfeed/gallery only approved media of the child.",
    "Search": "MED-03 staff search for student/photos.",
    "Staff view": "MED-01 staff gallery.",
    "Closing gates": "OPS-14 / FLD-11: ready-check, final attendance, complete; block if attendance/incident missing.",
    "Report": "TM-10/11: generate, approve/reject+note, export; settlement.",
    "Feedback": "PAR-10 / FLD-12 / SCH-11 post-tour feedback.",
    "Inbox": "AUTH-06 list, mark-read, SSE, FCM, no cross-parent leak; email is async.",
    "Async email": "Invite/OTP/consent email is async — UI success does not wait for SMTP.",
    "Query & Isolation": "PUB-05 chat for guest/parent/school; no Sales revenue leak; history persists.",
    "Admin KB": "ADM-08 config, FAQ, knowledge chunk, reindex.",
    "Web and Mobile": "Parent/School chat on the right channel; KB admin is Web-only.",
    "Sales vs TM": "SAL-10/11 vs TM-09: revenue/analytics stay in scope; Sales cannot open TM daily-ops.",
    "Late cancel": "Late-cancel revenue on Sales revenue and TM analytics.",
    "Web only": "Analytics/console is Web-only; none on Mobile.",
    "Accounts & RBAC": "ADM-01/02: create user, lock/unlock, change role, permission matrix.",
    "Policies & Audit": "ADM-03/04/06/09/11: audit, session revoke, TOUR_CANCELLATION, S3, retention. Schools are in Managed schools.",
    "Contact CMS": "ADM-07 contact-page CMS; guest `/contact` shows it.",
    "Web-only": "Admin console is Web-only; none on Mobile.",
    "Removed": "Anonymization removed — N/A.",
    "Blog": "CAT-05 compose/cover/publish/archive; PUB-04 published list/detail.",
    "Public surfaces": "PUB-01 landing/terms/privacy/contact CMS; PUB-07 app download portal.",
    "Offline flow": "FLD-02: cache roster/samples while online (**Tải roster**), Airplane manual/face, reconnect auto-sync / sync icon, CLOSED-session conflict.",
    "Mobile-only": "**Tải roster** / Airplane UI; Web has no offline attendance; first itinerary open must be online.",
    "Mobile-only offline": "**Tải roster** / Airplane then sync on Mobile.",
}


def group_blurb(group: str) -> str:
    return GROUP_HELP.get(group) or f"Function group «{group}» — test cases are in the rows below."


def apply_font(cell, font: Font) -> None:
    cell.font = font


def style_header_row(ws: Worksheet, row: int, cols: int) -> None:
    for col in range(1, cols + 1):
        cell = ws.cell(row, col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = THIN


def style_group_row(ws: Worksheet, row: int, cols: int) -> None:
    for col in range(1, cols + 1):
        cell = ws.cell(row, col)
        cell.fill = GROUP_FILL
        cell.font = GROUP_FONT
        cell.alignment = LEFT
        cell.border = THIN


def unmerge_all(ws: Worksheet) -> None:
    for m in list(ws.merged_cells.ranges):
        ws.unmerge_cells(str(m))


def is_removed_uc_row(note: str) -> bool:
    """N/A only for TCs that document deleted UCs — not 'REMOVED tags' notes on live TCs."""
    text = (note or "").strip()
    upper = text.upper()
    if text.startswith("REMOVED"):
        return True
    if "REMOVED FROM 114" in upper:
        return True
    if " OUT |" in f" {text}":
        return True
    return False


def merge_extra_cases() -> None:
    by_name = {spec["name"]: spec for spec in SHEETS}
    missing = [name for name in EXTRA if name not in by_name]
    if missing:
        raise SystemExit(f"EXTRA sheets not in SHEETS: {missing}")
    for name, cases in EXTRA.items():
        by_name[name]["cases"].extend(cases)
    renumber_cases()


def renumber_cases() -> None:
    """Sequential IDs per sheet after add/remove (AU-01, AU-02, … no gaps)."""
    import re

    for spec in SHEETS:
        cases = spec["cases"]
        if not cases:
            continue
        match = re.match(r"^([A-Z0-9]+)-", str(cases[0][0]))
        prefix = match.group(1) if match else "TC"
        spec["cases"] = [
            (f"{prefix}-{i:02d}", group, desc, proc, expected, pre, note)
            for i, (_old, group, desc, proc, expected, pre, note) in enumerate(cases, 1)
        ]


def collect_uc_hits() -> dict[str, list[str]]:
    import re
    pat = re.compile(r"\b((?:AUTH|PUB|SCH|SAL|TM|OPS|CAT|ADM|PAR|FLD|INC|MED|TRK|SYS)-\d{2})\b")
    hits: dict[str, list[str]] = {uc[0]: [] for uc in UC_114}
    for spec in SHEETS:
        for tc in spec["cases"]:
            tc_id, _group, _desc, _proc, _expected, _pre, note = tc
            if is_removed_uc_row(note):
                continue
            for uc_id in pat.findall(note or ""):
                if uc_id in hits and tc_id not in hits[uc_id]:
                    hits[uc_id].append(f"{spec['name'][:22]}:{tc_id}")
    return hits


def coverage_label(kind: str, tx: int, n: int) -> str:
    if n <= 0:
        return "MISSING"
    # ~350 function-level TCs: 1 TC is enough; walk arrows inside that case.
    return "FULL" if n >= 2 else "OK"


def rebuild_uc_matrix(ws: Worksheet) -> None:
    unmerge_all(ws)
    if ws.max_row > 1:
        ws.delete_rows(1, ws.max_row)
    ws.merge_cells("A1:J1")
    ws["A1"] = "UC COVERAGE (114) — map every running use case to integration TCs"
    ws["A1"].font = COVER_TITLE_FONT
    ws.merge_cells("A2:J2")
    ws["A2"] = (
        "Workbook ~350 TCs (function-level). FULL = ≥2 TCs; OK = 1 TC covering the UC — "
        "still walk every Transaction arrow inside that case. "
        "Do not split OTP cooldown / empty-field into their own TCs. MISSING = not mapped. "
        "Source: BAO_CAO_PHAN_LOAI_114_UC_THEO_TRANSACTION.md"
    )
    ws["A2"].alignment = WRAP
    ws.row_dimensions[2].height = 48
    headers = [
        "UC ID",
        "Actor",
        "Use case",
        "Tx",
        "Kind",
        "Transactions (must walk)",
        "TC IDs",
        "# TCs",
        "Coverage",
        "How to not miss a function",
    ]
    for col, h in enumerate(headers, 1):
        ws.cell(4, col, h)
        ws.cell(4, col).fill = HEADER_FILL
        ws.cell(4, col).font = HEADER_FONT
        ws.cell(4, col).alignment = Alignment(wrap_text=True, vertical="center")
        ws.cell(4, col).border = THIN
    fills = {
        "FULL": PatternFill("solid", fgColor="D5F5E3"),
        "OK": PatternFill("solid", fgColor="FCF3CF"),
        "MISSING": PatternFill("solid", fgColor="FADBD8"),
    }
    hits = collect_uc_hits()
    r = 5
    counts = {"FULL": 0, "OK": 0, "MISSING": 0}
    for uc_id, actor, name, tx, kind, steps in UC_114:
        ids = hits.get(uc_id, [])
        n = len(ids)
        label = coverage_label(kind, tx, n)
        counts[label] += 1
        how = (
            f"Walk in order: {steps}. Each arrow is one UI/API action that must be seen. "
            "If one TC covers several steps, still tick each step in Evidence."
        )
        values = [uc_id, actor, name, tx, kind, steps, ", ".join(ids), n, label, how]
        for col, val in enumerate(values, 1):
            ws.cell(r, col, val)
            ws.cell(r, col).font = BODY_FONT
            ws.cell(r, col).alignment = WRAP
            ws.cell(r, col).border = THIN
            ws.cell(r, col).fill = fills[label]
        ws.row_dimensions[r].height = 42
        r += 1
    r += 1
    ws.cell(r, 1, "Summary")
    apply_font(ws.cell(r, 1), LABEL_FONT)
    ws.cell(r, 2, f"FULL {counts['FULL']} / OK {counts['OK']} / MISSING {counts['MISSING']} / total {len(UC_114)}")
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
    widths = {"A": 12, "B": 22, "C": 42, "D": 6, "E": 10, "F": 55, "G": 55, "H": 8, "I": 12, "J": 55}
    for letter, w in widths.items():
        ws.column_dimensions[letter].width = w
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:J{4 + len(UC_114)}"


def style_body_row(ws: Worksheet, row: int, cols: int, round1: str = "Pending") -> None:
    for col in range(1, cols + 1):
        cell = ws.cell(row, col)
        cell.font = BODY_FONT
        cell.alignment = WRAP
        cell.border = THIN
    ws.cell(row, 7).fill = NA_FILL if round1 == "N/A" else PENDING_FILL
    ws.cell(row, 10).fill = NA_FILL
    ws.cell(row, 13).fill = NA_FILL


def write_feature_header(ws: Worksheet, feature: str, req: str) -> None:
    ws["A2"] = "Feature"
    ws["B2"] = feature
    apply_font(ws["A2"], LABEL_FONT)
    ws["A3"] = "Test requirement"
    ws["B3"] = req
    apply_font(ws["A3"], LABEL_FONT)
    ws["B3"].alignment = WRAP
    ws["A4"] = "Number of TCs"
    ws["B4"] = '=COUNTIF(A12:A1008,"*-*")'
    apply_font(ws["A4"], LABEL_FONT)
    ws["A5"] = "Testing Round"
    ws["B5"] = "Passed"
    ws["C5"] = "Failed"
    ws["D5"] = "Pending"
    ws["E5"] = "N/A"
    apply_font(ws["A5"], LABEL_FONT)
    ws["A6"] = "Round 1"
    ws["B6"] = '=COUNTIF($G12:$G996,B5)'
    ws["C6"] = '=COUNTIF($G12:$G996,C5)'
    ws["D6"] = '=COUNTIF($G12:$G996,D5)'
    ws["E6"] = '=COUNTIF($G12:$G996,E5)'
    ws["A7"] = "Round 2"
    ws["B7"] = '=COUNTIF($J12:$J996,B5)'
    ws["C7"] = '=COUNTIF($J12:$J996,C5)'
    ws["D7"] = '=COUNTIF($J12:$J996,D5)'
    ws["E7"] = '=COUNTIF($J12:$J996,E5)'
    ws["A8"] = "Round 3"
    ws["B8"] = '=COUNTIF($M12:$M996,B5)'
    ws["C8"] = '=COUNTIF($M12:$M996,C5)'
    ws["D8"] = '=COUNTIF($M12:$M996,D5)'
    ws["E8"] = '=COUNTIF($M12:$M996,E5)'
    headers = [
        "Test Case ID",
        "Test Case Description",
        "Test Case Procedure",
        "Expected Results",
        "Pre-conditions",
        "Evidence",
        "Round 1",
        "Test date",
        "Tester",
        "Round 2",
        "Test date",
        "Tester",
        "Round 3",
        "Test date",
        "Tester",
        "Note",
    ]
    for col, h in enumerate(headers, 1):
        ws.cell(10, col, h)
    style_header_row(ws, 10, 16)
    ws.row_dimensions[10].height = 30
    ws.freeze_panes = "A11"
    widths = {
        "A": 17,
        "B": 48,
        "C": 52,
        "D": 44,
        "E": 32,
        "F": 18,
        "G": 12,
        "H": 12,
        "I": 12,
        "J": 12,
        "K": 12,
        "L": 12,
        "M": 12,
        "N": 12,
        "O": 12,
        "P": 40,
    }
    for letter, w in widths.items():
        ws.column_dimensions[letter].width = w


def clear_sheet_cells(ws: Worksheet) -> None:
    if ws.max_row and ws.max_row > 1:
        ws.delete_rows(1, ws.max_row)


def fill_feature_sheet(ws: Worksheet, spec: dict) -> None:
    clear_sheet_cells(ws)
    write_feature_header(ws, spec["name"], spec["req"])
    row = 11
    last_group = None
    for tc in spec["cases"]:
        tc_id, group, desc, proc, expected, pre, note = tc
        if group != last_group:
            ws.cell(row, 1, group)
            ws.cell(row, 2, group_blurb(group))
            ws.cell(row, 3, "Test cases for this group are listed in the rows below.")
            ws.cell(row, 5, "See Pre-conditions on each test case.")
            style_group_row(ws, row, 16)
            ws.row_dimensions[row].height = 48
            last_group = group
            row += 1
        round1 = "N/A" if is_removed_uc_row(note) else "Pending"
        values = [
            tc_id,
            desc,
            proc,
            expected,
            pre,
            None,
            round1,
            None,
            None,
            "N/A",
            None,
            None,
            "N/A",
            None,
            None,
            note,
        ]
        for col, val in enumerate(values, 1):
            ws.cell(row, col, val)
        style_body_row(ws, row, 16, round1)
        ws.row_dimensions[row].height = 78
        row += 1


def rebuild_cover(ws: Worksheet) -> None:
    unmerge_all(ws)
    ws.merge_cells("B2:F2")
    ws.merge_cells("B4:C4")
    ws.merge_cells("B5:C5")
    ws.merge_cells("B6:C6")
    ws["B2"] = "TEST REPORT DOCUMENT"
    ws["B2"].font = COVER_TITLE_FONT
    ws["A4"] = "Project Name"
    ws["B4"] = "VentourKids / KTBMS"
    ws["E4"] = "Creator"
    ws["F4"] = "SEP490-G70"
    ws["A5"] = "Project Code"
    ws["B5"] = "KTBMS"
    ws["E5"] = "Issue Date"
    ws["F5"] = date(2026, 9, 8)
    ws["A6"] = "Document Code"
    ws["B6"] = "KTBMS_Integration Test Report_v2.0"
    ws["E6"] = "Version"
    ws["F6"] = "2.0"
    ws["A8"] = "Purpose"
    ws["B8"] = (
        "Retest workbook aligned to 114 running UCs in "
        "02-Requirement/BAO_CAO_PHAN_LOAI_114_UC_THEO_TRANSACTION.md and current 05-Development. "
        "~350 function-level TCs (not 500+ micro-steps). "
        "Open UC Coverage (114) to see each UC → TC. Sub-steps (cooldown, blank field) are inside Procedure, not separate IDs."
    )
    ws["B8"].alignment = WRAP
    ws.merge_cells("B8:F8")
    ws.merge_cells("B9:F9")
    ws["A9"] = "How to execute"
    ws["B9"] = (
        "1) Seed ACCOUNTS.md password 123456. 2) Round 1 Pending — fill Passed/Failed + Evidence. "
        "3) N/A = removed UCs. 4) Note maps UC ids. 5) UC Coverage (114) is the function checklist."
    )
    ws["B9"].alignment = WRAP
    ws.row_dimensions[8].height = 60
    ws.row_dimensions[9].height = 48
    apply_font(ws["A4"], LABEL_FONT)
    apply_font(ws["A5"], LABEL_FONT)
    apply_font(ws["A6"], LABEL_FONT)
    apply_font(ws["A8"], LABEL_FONT)
    apply_font(ws["A9"], LABEL_FONT)
    apply_font(ws["E4"], LABEL_FONT)
    apply_font(ws["E5"], LABEL_FONT)
    apply_font(ws["E6"], LABEL_FONT)


def rebuild_test_cases_index(ws: Worksheet) -> None:
    unmerge_all(ws)
    if ws.max_row > 7:
        ws.delete_rows(8, ws.max_row - 7)
    ws.merge_cells("B3:C3")
    ws.merge_cells("D3:E3")
    ws.merge_cells("B4:C4")
    ws.merge_cells("D4:E4")
    ws.merge_cells("B5:C5")
    ws.merge_cells("D5:E5")
    ws["D1"] = "TEST CASE LIST"
    ws["D1"].font = COVER_TITLE_FONT
    ws["B3"] = "Project Name"
    ws["D3"] = "VentourKids / KTBMS"
    ws["B4"] = "Project Code"
    ws["D4"] = "KTBMS"
    ws["B5"] = "Test Environment Setup Description"
    ws["D5"] = (
        "1. Backend:\n   - Spring Boot (ventourkid-api)\n   - PostgreSQL\n\n"
        "2. Frontend:\n   - React Web (ventourkid-web)\n   - Flutter Mobile (ventourkid-mobile)\n\n"
        "3. Tools / Seed:\n   - 06-Testing/seed_data_example\n   - mock-data roster xlsx\n"
        "   - Password seed: 123456\n   - GPS: guide phone (NOT gpsemulator IMEI hardware)\n\n"
        "4. Scope: 114 UCs. Livestream / GPS tracker hardware / fleet master / tags / anonymization = out."
    )
    ws["D5"].alignment = WRAP
    headers = ["No", "Function Name", "Sheet Name", "Description", "Pre-Condition"]
    # original used B-F
    for col, h in enumerate(headers, 2):
        ws.cell(8, col, h)
        ws.cell(8, col).fill = HEADER_FILL
        ws.cell(8, col).font = HEADER_FONT
        ws.cell(8, col).border = THIN
    n = 1
    r = 9
    for spec in SHEETS:
        groups = []
        for tc in spec["cases"]:
            if tc[1] not in groups:
                groups.append(tc[1])
        for g in groups:
            ws.cell(r, 2, n).border = THIN
            ws.cell(r, 3, g).border = THIN
            ws.cell(r, 4, spec["name"]).border = THIN
            ws.cell(r, 5, group_blurb(g)).border = THIN
            ws.cell(r, 6, "See Pre-conditions on each test case in the feature sheet.").border = THIN
            for c in range(2, 7):
                ws.cell(r, c).alignment = WRAP
                ws.cell(r, c).font = BODY_FONT
            n += 1
            r += 1
    ws.column_dimensions["B"].width = 8
    ws.column_dimensions["C"].width = 36
    ws.column_dimensions["D"].width = 34
    ws.column_dimensions["E"].width = 55
    ws.column_dimensions["F"].width = 42
    ws.row_dimensions[5].height = 90


def rebuild_statistics(ws: Worksheet) -> None:
    unmerge_all(ws)
    if ws.max_row > 1:
        ws.delete_rows(1, ws.max_row)
    ws.merge_cells("B1:H1")
    ws["B1"] = "TEST STATISTICS"
    ws["B1"].font = COVER_TITLE_FONT
    ws["B3"] = "Project Name"
    ws["C3"] = "VentourKids / KTBMS"
    ws["E3"] = "Creator"
    ws["G3"] = "SEP490-G70"
    ws["B4"] = "Project Code"
    ws["C4"] = "KTBMS"
    ws["E4"] = "Reviewer/Approver"
    ws["G4"] = "GiapPQ"
    ws["B5"] = "Document Code"
    ws["C5"] = "KTBMS_Report_5_Integration Test_v2"
    ws["E5"] = "Issue Date"
    ws["G5"] = date(2026, 9, 8)
    ws["B6"] = "Notes"
    ws["C6"] = (
        "Round 1 counts formula-linked to each feature sheet. Default Pending. "
        "N/A rows = removed UCs (livestream, hardware GPS, fleet, anonymization, handover). "
        "Source: 114 UC report + 05-Development."
    )
    ws.merge_cells("C6:H6")
    ws["C6"].alignment = WRAP
    ws.row_dimensions[6].height = 36
    for cell_addr in ("B3", "B4", "B5", "B6", "E3", "E4", "E5"):
        apply_font(ws[cell_addr], LABEL_FONT)

    headers = ["No", "Module code", "Passed", "Failed", "Pending", "N/A", "Number of test cases"]
    for col, h in enumerate(headers, 2):
        ws.cell(10, col, h)
        ws.cell(10, col).fill = HEADER_FILL
        ws.cell(10, col).font = HEADER_FONT
        ws.cell(10, col).alignment = Alignment(horizontal="center", wrap_text=True)
        ws.cell(10, col).border = THIN

    start = 11
    for i, spec in enumerate(SHEETS):
        r = start + i
        name = spec["name"]
        quoted = f"'{name}'"
        ws.cell(r, 2, i + 1).border = THIN
        ws.cell(r, 3, name).border = THIN
        ws.cell(r, 4, f"={quoted}!B6").border = THIN
        ws.cell(r, 5, f"={quoted}!C6").border = THIN
        ws.cell(r, 6, f"={quoted}!D6").border = THIN
        ws.cell(r, 7, f"={quoted}!E6").border = THIN
        ws.cell(r, 8, f"={quoted}!B4").border = THIN
        for c in range(2, 9):
            ws.cell(r, c).font = BODY_FONT
            if c >= 4:
                ws.cell(r, c).alignment = Alignment(horizontal="center")
    last = start + len(SHEETS) - 1
    tot = last + 1
    ws.cell(tot, 3, "Sub total").font = Font(name="Calibri", bold=True)
    ws.cell(tot, 4, f"=SUM(D{start}:D{last})")
    ws.cell(tot, 5, f"=SUM(E{start}:E{last})")
    ws.cell(tot, 6, f"=SUM(F{start}:F{last})")
    ws.cell(tot, 7, f"=SUM(G{start}:G{last})")
    ws.cell(tot, 8, f"=SUM(H{start}:H{last})")
    for c in range(3, 9):
        ws.cell(tot, c).font = Font(name="Calibri", bold=True)
        ws.cell(tot, c).border = THIN
        ws.cell(tot, c).fill = GROUP_FILL

    summary_row = tot + 3
    ws.cell(summary_row, 4, "Passed")
    ws.cell(summary_row, 5, f"=D{tot}")
    ws.cell(summary_row + 1, 4, "Failed")
    ws.cell(summary_row + 1, 5, f"=E{tot}")
    ws.cell(summary_row + 2, 4, "Pending")
    ws.cell(summary_row + 2, 5, f"=F{tot}")
    ws.cell(summary_row + 3, 4, "N/A")
    ws.cell(summary_row + 3, 5, f"=G{tot}")
    for i in range(4):
        apply_font(ws.cell(summary_row + i, 4), LABEL_FONT)

    ws.column_dimensions["B"].width = 8
    ws.column_dimensions["C"].width = 34
    for letter in "DEFGH":
        ws.column_dimensions[letter].width = 16


def rebuild_coverage(ws: Worksheet) -> None:
    unmerge_all(ws)
    if ws.max_row > 1:
        ws.delete_rows(1, ws.max_row)
    ws.merge_cells("A1:D1")
    ws.merge_cells("A2:D2")
    ws["A1"] = "SOURCE COVERAGE REVIEW — VentourKids Integration Workbook v2 (114 UC)"
    ws["A1"].font = COVER_TITLE_FONT
    ws["A2"] = (
        "v1 (Report5, 2026-06-28) had ~297 TCs / 23 modules including Livestream + GPS hardware. "
        "v2 retests current 05-Development mapped to 114 user UCs. "
        "WEB vs MOBILE: prefix [Web]/[Mobile]/[Both] in Description; UC ids in Note. "
        "Function Name on Test Cases sheet = group; Number of TCs counts IDs with '-'."
    )
    ws["A2"].alignment = WRAP
    ws.row_dimensions[2].height = 60
    headers = ["Status", "Capability / Feature", "Where covered in workbook", "Notes from source"]
    for col, h in enumerate(headers, 1):
        ws.cell(4, col, h)
        ws.cell(4, col).fill = HEADER_FILL
        ws.cell(4, col).font = HEADER_FONT
        ws.cell(4, col).border = THIN
        ws.cell(4, col).alignment = Alignment(wrap_text=True, vertical="center")
    status_fill = {
        "KEEP": PatternFill("solid", fgColor="D5F5E3"),
        "ADDED": PatternFill("solid", fgColor="D6EAF8"),
        "CHANGED": PatternFill("solid", fgColor="FCF3CF"),
        "REMOVED": PatternFill("solid", fgColor="FADBD8"),
        "OUT": PatternFill("solid", fgColor="E5E8E8"),
        "GAP": PatternFill("solid", fgColor="FAD7A0"),
    }
    r = 5
    for status, cap, where, notes in COVERAGE_ROWS:
        ws.cell(r, 1, status)
        ws.cell(r, 2, cap)
        ws.cell(r, 3, where)
        ws.cell(r, 4, notes)
        fill = status_fill.get(status, PatternFill())
        for c in range(1, 5):
            ws.cell(r, c).font = BODY_FONT
            ws.cell(r, c).alignment = WRAP
            ws.cell(r, c).border = THIN
            ws.cell(r, c).fill = fill
        ws.row_dimensions[r].height = 36
        r += 1
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 52
    ws.column_dimensions["C"].width = 42
    ws.column_dimensions["D"].width = 78


def ensure_template(ws: Worksheet) -> None:
    clear_sheet_cells(ws)
    write_feature_header(ws, "<Feature>", "<description>")
    ws.cell(11, 1, "<Function group>")
    style_group_row(ws, 11, 16)
    sample = [
        "XX-01",
        "[Both] <description>",
        "1. ...",
        "- ...",
        "<pre>",
        None,
        "Pending",
        None,
        None,
        "N/A",
        None,
        None,
        "N/A",
        None,
        None,
        "UC: ... | Platform: Both",
    ]
    for col, val in enumerate(sample, 1):
        ws.cell(12, col, val)
    style_body_row(ws, 12, 16)


def main() -> None:
    if not SRC.exists():
        raise SystemExit(f"Missing source workbook: {SRC}")
    merge_extra_cases()
    dest = None
    for candidate in (DST, DST_FALLBACK, ROOT / "Report5_Integration_Tests_v2_350.xlsx"):
        try:
            shutil.copyfile(SRC, candidate)
            dest = candidate
            if candidate != DST:
                print(f"Previous xlsx is locked. Writing {candidate.name} instead.")
            break
        except PermissionError:
            continue
    if dest is None:
        raise PermissionError("Close the integration xlsx in Excel/Cursor, then re-run.")
    wb = load_workbook(dest)

    # Remove obsolete sheets
    for obsolete in ("Livestream", "Operational Resources", "Cross-feature Golden Paths", "School Registration"):
        if obsolete in wb.sheetnames:
            del wb[obsolete]

    uc_sheet_name = "UC Coverage (114)"
    meta = ["Cover", "Test Cases", "Test Statistics", "Coverage Notes", uc_sheet_name]
    existing_features = [n for n in wb.sheetnames if n not in ["Cover", "Test Cases", "Test Statistics", "Coverage Notes", "Template", uc_sheet_name]]

    wanted = [s["name"] for s in SHEETS]
    pool = list(existing_features)
    name_map: dict[str, Worksheet] = {}
    for name in wanted:
        if name in wb.sheetnames:
            name_map[name] = wb[name]
            if name in pool:
                pool.remove(name)
        elif pool:
            ws = wb[pool.pop(0)]
            ws.title = name
            name_map[name] = ws
        else:
            name_map[name] = wb.create_sheet(name)

    for leftover in pool:
        if leftover not in meta + ["Template"] + wanted:
            del wb[leftover]

    if uc_sheet_name not in wb.sheetnames:
        wb.create_sheet(uc_sheet_name)

    for spec in SHEETS:
        fill_feature_sheet(name_map[spec["name"]], spec)

    rebuild_cover(wb["Cover"])
    rebuild_test_cases_index(wb["Test Cases"])
    rebuild_statistics(wb["Test Statistics"])
    rebuild_coverage(wb["Coverage Notes"])
    rebuild_uc_matrix(wb[uc_sheet_name])
    if "Template" in wb.sheetnames:
        ensure_template(wb["Template"])

    order = meta + wanted + (["Template"] if "Template" in wb.sheetnames else [])
    wb._sheets = [wb[name] for name in order if name in wb.sheetnames]

    wb.save(dest)
    total = sum(len(s["cases"]) for s in SHEETS)
    hits = collect_uc_hits()
    labels = {}
    for uc_id, actor, name, tx, kind, steps in UC_114:
        labels[coverage_label(kind, tx, len(hits[uc_id]))] = labels.get(coverage_label(kind, tx, len(hits[uc_id])), 0) + 1
    print(f"Wrote {dest}")
    print(f"Feature sheets: {len(SHEETS)}")
    print(f"Test cases: {total}")
    print(f"UC coverage: {labels}")
    missing = [u[0] for u in UC_114 if coverage_label(u[4], u[3], len(hits[u[0]])) == "MISSING"]
    ok = [u[0] for u in UC_114 if coverage_label(u[4], u[3], len(hits[u[0]])) == "OK"]
    if missing:
        print("MISSING", missing)
    if ok:
        print("OK (1 TC)", ok)
    for s in SHEETS:
        ids = [c[0] for c in s["cases"]]
        rng = f"{ids[0]}…{ids[-1]}" if ids else "(none)"
        print(f"  {s['name']}: {len(s['cases'])}  {rng}")


if __name__ == "__main__":
    main()
