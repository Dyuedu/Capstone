"""Rebuild Report6_Integration_Test_Cases.xlsx using Report5.2 column layout."""

from __future__ import annotations

from copy import copy
from datetime import date
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = ROOT / "Report5.2_Integration Test.xlsx"
OUT_PATH = ROOT / "Report6_Integration_Test_Cases.xlsx"
OUT_PATH_ALT = ROOT / "Report6_Integration_Test_Cases_v2.xlsx"

# Column layout (same as Report5.2 Template / Authen)
CASE_HEADERS = [
    "Test Case ID",
    "Test Case Description",
    "Test Case Procedure",
    "Expected Results",
    "Pre-conditions",
    "Round 1",
    "Evidence",
    "Test date",
    "Tester",
    "Round 2",
    "Evidence",
    "Test date",
    "Tester",
    "Round 3",
    "Evidence",
    "Test date",
    "Tester",
    "Note",
]

COL_WIDTHS = {
    "A": 17,
    "B": 40,
    "C": 48,
    "D": 42,
    "E": 30,
    "F": 10,
    "G": 18,
    "H": 12,
    "I": 10,
    "J": 10,
    "K": 12,
    "L": 12,
    "M": 10,
    "N": 10,
    "O": 12,
    "P": 12,
    "Q": 10,
    "R": 36,
}

header_fill = PatternFill("solid", fgColor="1F4E79")
header_font = Font(bold=True, color="FFFFFF", size=11)
section_fill = PatternFill("solid", fgColor="D6EAF8")
section_font = Font(bold=True, size=11, color="1F4E79")
meta_label_font = Font(bold=True)
thin = Border(
    left=Side(style="thin", color="BFBFBF"),
    right=Side(style="thin", color="BFBFBF"),
    top=Side(style="thin", color="BFBFBF"),
    bottom=Side(style="thin", color="BFBFBF"),
)
wrap = Alignment(wrap_text=True, vertical="top")


def style_copy(src, dst):
    if src.has_style:
        dst.font = copy(src.font)
        dst.fill = copy(src.fill)
        dst.border = copy(src.border)
        dst.alignment = copy(src.alignment)
        dst.number_format = src.number_format


def write_feature_sheet(ws, feature_name: str, requirement: str, groups: list[tuple[str, list[dict]]]):
    """groups: [(section_title, [case_dict, ...]), ...]
    case_dict keys: id, desc, procedure, expected, pre, note
    """
    for col, w in COL_WIDTHS.items():
        ws.column_dimensions[col].width = w

    ws["A2"] = "Feature"
    ws["B2"] = feature_name
    ws["A3"] = "Test requirement"
    ws["B3"] = requirement
    ws["A4"] = "Number of TCs"
    ws["B4"] = '=COUNTIF(A12:A1008,"*-*")'
    ws["A5"] = "Testing Round"
    ws["B5"] = "Passed"
    ws["C5"] = "Failed"
    ws["D5"] = "Pending"
    ws["E5"] = "N/A"
    ws["A6"] = "Round 1"
    ws["B6"] = "=COUNTIF($F12:$F996,B5)"
    ws["C6"] = "=COUNTIF($F12:$F996,C5)"
    ws["D6"] = "=COUNTIF($F12:$F996,D5)"
    ws["E6"] = "=COUNTIF($F12:$F996,E5)"
    ws["A7"] = "Round 2"
    ws["B7"] = "=COUNTIF($J12:$J996,B5)"
    ws["C7"] = "=COUNTIF($J12:$J996,C5)"
    ws["D7"] = "=COUNTIF($J12:$J996,D5)"
    ws["E7"] = "=COUNTIF($J12:$J996,E5)"
    ws["A8"] = "Round 3"
    ws["B8"] = "=COUNTIF($N12:$N996,B5)"
    ws["C8"] = "=COUNTIF($N12:$N996,C5)"
    ws["D8"] = "=COUNTIF($N12:$N996,D5)"
    ws["E8"] = "=COUNTIF($N12:$N996,E5)"

    for r in range(2, 9):
        ws.cell(r, 1).font = meta_label_font

    for c, h in enumerate(CASE_HEADERS, 1):
        cell = ws.cell(10, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = thin
    ws.row_dimensions[10].height = 30
    ws.freeze_panes = "A11"

    row = 11
    for section, cases in groups:
        # section header row
        cell = ws.cell(row, 1, section)
        cell.font = section_font
        cell.fill = section_fill
        for c in range(1, 19):
            ws.cell(row, c).fill = section_fill
            ws.cell(row, c).border = thin
        row += 1
        for case in cases:
            values = [
                case["id"],
                case["desc"],
                case["procedure"],
                case["expected"],
                case["pre"],
                "Pending",  # Round 1 default
                "",
                "",
                "",
                "N/A",
                "",
                "",
                "",
                "N/A",
                "",
                "",
                "",
                case.get("note", ""),
            ]
            for c, v in enumerate(values, 1):
                cell = ws.cell(row, c, v)
                cell.alignment = wrap
                cell.border = thin
            ws.row_dimensions[row].height = 75
            row += 1


def C(id_, desc, procedure, expected, pre, note="", platform="Both"):
    """platform: Web | Mobile | Both | API | Web+Mobile(separate runs)."""
    plat = f"[{platform}]"
    desc_out = desc if desc.startswith("[") else f"{plat} {desc}"
    note_out = note
    if note_out:
        if "[Platform:" not in note_out and platform:
            note_out = f"Platform: {platform}. {note_out}"
    else:
        note_out = f"Platform: {platform}"
    return {
        "id": id_,
        "desc": desc_out,
        "procedure": procedure,
        "expected": expected,
        "pre": pre,
        "note": note_out,
    }


# ===== Feature data (Report5.2 columns) =====
FEATURES: list[dict] = []


def add_feature(sheet: str, name: str, requirement: str, groups: list):
    # Sheet tab name == Module code (Feature B2) so Statistics/Module code match tabs.
    FEATURES.append(
        {
            "sheet": name,
            "name": name,
            "key": sheet,
            "requirement": requirement,
            "groups": groups,
        }
    )


def _append_group(sheet_name: str, section: str, cases: list):
    for feat in FEATURES:
        if (
            feat["sheet"] == sheet_name
            or feat["name"] == sheet_name
            or feat.get("key") == sheet_name
        ):
            feat["groups"].append((section, cases))
            return
    raise KeyError(sheet_name)


def expand_to_target_coverage():
    """Add Web/Mobile-split cases + extra negatives/edges to reach ~300 TCs."""

    _append_group(
        "Authen",
        "Web vs Mobile auth",
        [
            C("AU-15", "Web login Staff (Sales/TM/Ops) lands DashboardLayout",
              "1. Open web /login.\n2. Login sales.seed / tm.seed / ops.seed.\n3. Check menu items.",
              "- Correct staff dashboard; no mobile-only screens.",
              "Seed staff accounts.", platform="Web"),
            C("AU-16", "Mobile login Parent/Guide/Teacher lands role home",
              "1. Open mobile login.\n2. Login parent.me / guide1 / teacher.\n3. Check bottom nav/home.",
              "- Role home correct; splash → home if remember me.",
              "Seed mobile roles.", platform="Mobile"),
            C("AU-17", "Mobile Google sign-in Parent",
              "1. Tap Continue with Google on mobile.\n2. Complete consent.",
              "- Parent session; home shown.",
              "Google OAuth + Android SHA configured.", platform="Mobile"),
            C("AU-18", "Web forgot-password full UI flow",
              "1. Web forgot password pages.\n2. OTP + reset.\n3. Login new password.",
              "- Password changed via web UI.",
              "Mail/OTP works.", platform="Web"),
            C("AU-19", "Mobile forgot-password flow",
              "1. Mobile forgot-password screens.\n2. OTP + reset.",
              "- Same backend result as web; mobile UX validation OK.",
              "Mail/OTP works.", platform="Mobile"),
            C("AU-20", "Concurrent web + mobile session same account",
              "1. Login Parent on web.\n2. Login same Parent on mobile.\n3. Use both.",
              "- Both sessions work OR refresh/revoke policy documented.",
              "Parent account.", platform="Both"),
            C("AU-21", "Logout on mobile does not always kill web (policy check)",
              "1. Login both platforms.\n2. Logout mobile.\n3. Refresh web.",
              "- Behavior matches session design (independent vs global revoke).",
              "Dual sessions.", platform="Both"),
            C("AU-22", "Language switch VI/EN on web and mobile keeps session",
              "1. Switch language on web.\n2. Switch on mobile.",
              "- UI translated; still authenticated.",
              "Logged in.", platform="Both"),
        ],
    )

    _append_group(
        "Booking & Contract",
        "Web role surfaces",
        [
            C("BKG-18", "School Rep creates booking on Web",
              "1. Web school-rep booking create.\n2. Submit request.",
              "- Booking in Sales queue.",
              "School Rep web access.", platform="Web"),
            C("BKG-19", "Sales claim + proposal on Web workspace",
              "1. Sales queue claim.\n2. Create/send proposal on web.",
              "- Version SENT visible to school web.",
              "Unclaimed booking.", platform="Web"),
            C("BKG-20", "School accept/reject proposal on Web",
              "1. School opens proposal page.\n2. Accept then (separate run) reject path.",
              "- State machine transitions correct on web.",
              "SENT ONLINE proposal.", platform="Web"),
            C("BKG-21", "Sales contract upload + finalize on Web",
              "1. Upload signed PDF.\n2. Confirm amounts.\n3. Finalize.",
              "- CONFIRMED + OpPlan seeded.",
              "Accepted booking.", platform="Web"),
            C("BKG-22", "Contract revenue page filters recognized only",
              "1. Open /sales/contract-revenue.",
              "- Only revenue_recognized_at rows.",
              "Mixed contracts.", platform="Web"),
            C("BKG-23", "Mobile has no Sales booking admin (negative)",
              "1. Login Sales on mobile if route exists / try deep link.",
              "- No full sales booking console OR blocked.",
              "Sales account on mobile build.", platform="Mobile"),
        ],
    )

    _append_group(
        "Consent",
        "Web public vs Mobile in-app",
        [
            C("CON-10", "Public consent page on Web (token link)",
              "1. Open /consent/:token in browser.\n2. OTP + GRANT.",
              "- Scopes GRANTED.",
              "Dispatched token.", platform="Web"),
            C("CON-11", "Parent trip consent on Mobile in-app",
              "1. Parent mobile opens trip consent screens.\n2. Submit decisions.",
              "- Same authorization statuses as web public flow.",
              "Parent linked to tour.", platform="Mobile"),
            C("CON-12", "Ops consent status dashboard on Web",
              "1. Open op-plan consent statuses on web.",
              "- Counts match DB.",
              "Dispatched package.", platform="Web"),
            C("CON-13", "School consent status view on Web",
              "1. School opens consent status.",
              "- School-scoped statuses only.",
              "School Rep.", platform="Web"),
            C("CON-14", "Withdraw MEDIA on mobile reflects parent gallery",
              "1. Parent withdraws MEDIA on mobile.\n2. Refresh gallery/newsfeed.",
              "- Newly gated content hidden/blurred.",
              "Previously GRANTED MEDIA.", platform="Mobile"),
            C("CON-15", "DENY LIVESTREAM on web token blocks mobile viewer",
              "1. DENY via web public page.\n2. Open mobile livestream viewer.",
              "- Mobile blocked/blurred.",
              "Live active.", platform="Both"),
        ],
    )

    _append_group(
        "Parent Invite",
        "Web landing vs Mobile activation",
        [
            C("INV-08", "Invite landing page on Web",
              "1. Open /invite/:token on web.\n2. Set password.",
              "- Account activated; can login web+mobile.",
              "Valid invite.", platform="Web"),
            C("INV-09", "Accept invitation screens on Mobile",
              "1. Open invite deep link/app screens.\n2. Set password.\n3. Login mobile.",
              "- Parent home reachable.",
              "Valid invite.", platform="Mobile"),
            C("INV-10", "Parent dashboard tour list Web vs Mobile parity",
              "1. Compare tour list count/status on web parent area (if any) and mobile.",
              "- Same tours; no duplicate rows.",
              "Parent with multiple tours.", platform="Both"),
            C("INV-11", "Parent tour history detail + media on Mobile",
              "1. Mobile history → detail → media lightbox.",
              "- Approved own-child media only.",
              "Past tour + media.", platform="Mobile"),
        ],
    )

    _append_group(
        "Face Enrollment",
        "Mobile primary + Web FaceOps",
        [
            C("FAC-09", "Parent face enroll multi-angle on Mobile",
              "1. parent.me enroll HS Test on mobile camera flow.",
              "- Enrollment ACTIVE.",
              "FACE consent.", platform="Mobile"),
            C("FAC-10", "Teacher fallback capture on Mobile",
              "1. Teacher mobile fallback enroll path.",
              "- Enrollment saved with teacher actor.",
              "Fallback allowed.", platform="Mobile"),
            C("FAC-11", "FaceOps console search on Web only",
              "1. Staff opens web FaceOps.\n2. Search student face.",
              "- Match results; mobile guide uses attendance capture instead.",
              "Embeddings exist.", platform="Web"),
            C("FAC-12", "Needs-enroll list on Web FaceOps and Guide mobile",
              "1. Check needs-enroll web.\n2. Check guide mobile indicators.",
              "- Same missing students.",
              "1+ student missing face.", platform="Both"),
        ],
    )

    _append_group(
        "Attendance",
        "Mobile field execution",
        [
            C("ATT-10", "Guide active tours on Mobile dashboard",
              "1. Guide opens mobile dashboard.",
              "- Assigned tours listed.",
              "Guide assigned.", platform="Mobile"),
            C("ATT-11", "Vehicle inspection OTP confirm on Mobile",
              "1. Mobile vehicle inspection flow.",
              "- PASSED audited.",
              "Vehicle assigned.", platform="Mobile"),
            C("ATT-12", "Face attendance capture on Mobile",
              "1. Start session.\n2. Capture enrolled face.",
              "- PRESENT + capture stored.",
              "Session open.", platform="Mobile"),
            C("ATT-13", "Manual override on Mobile with reason",
              "1. Override absent/present + reason.",
              "- Stored correctly.",
              "Open session.", platform="Mobile"),
            C("ATT-14", "Checkpoint complete on Mobile itinerary",
              "1. Complete checkpoint + headcount.",
              "- Item DONE.",
              "Checkpoint exists.", platform="Mobile"),
            C("ATT-15", "Web attendance view (if any) read-only/limited",
              "1. Open web attendance-related pages as Ops/TM.",
              "- Can monitor or limited actions per design; no replace full guide flow.",
              "Tour IN_PROGRESS.", platform="Web"),
            C("ATT-16", "Teacher assisting attendance on Mobile",
              "1. Teacher accompanying joins allowed attendance actions.",
              "- Scoped to assigned tour only.",
              "Teacher accompanying.", platform="Mobile"),
            C("ATT-17", "Close PICKUP then start DROPOFF on Mobile",
              "1. Close PICKUP.\n2. Later start DROPOFF.",
              "- Two sessions distinct; results retained.",
              "Tour day flow.", platform="Mobile"),
        ],
    )

    _append_group(
        "Tracking",
        "Web ops vs Mobile field",
        [
            C("TRK-13", "Ops TrackingPage realtime map on Web",
              "1. Open web /tracking.\n2. Watch SSE updates while emulator sends points.",
              "- Map updates near realtime.",
              "Tour IN_PROGRESS + emulator.", platform="Web"),
            C("TRK-14", "Guide/ops tracking screens on Mobile",
              "1. Open mobile tracking ops.\n2. Confirm location/journey actions.",
              "- Shows assignment location; actions permitted.",
              "Assigned tour.", platform="Mobile"),
            C("TRK-15", "Tracker replacement scanner on Mobile",
              "1. Scan/replace device on mobile.",
              "- Replacement succeeds; web admin reflects new device.",
              "Assigned tracker.", platform="Mobile"),
            C("TRK-16", "Parent tracking child on Mobile with consent",
              "1. Parent opens tracking.",
              "- Scoped location only.",
              "TRACKER GRANT.", platform="Mobile"),
            C("TRK-17", "Parent tracking on Web (if exposed) same scope",
              "1. Parent web tracking view if available.",
              "- Same scope rules as mobile.",
              "TRACKER GRANT.", platform="Web"),
            C("TRK-18", "Alert ack/resolve on Web ops board",
              "1. Ack/resolve alerts on web.",
              "- Lifecycle correct.",
              "Open alert.", platform="Web"),
        ],
    )

    _append_group(
        "Incident",
        "Mobile report vs Web management",
        [
            C("INC-07", "Guide create incident + evidence on Mobile",
              "1. Mobile create incident + attach evidence.",
              "- OPEN + evidence stored.",
              "Tour IN_PROGRESS.", platform="Mobile"),
            C("INC-08", "Missing-student flow on Mobile",
              "1. Mobile missing-student report.",
              "- Location snapshot + notify.",
              "Tracking active.", platform="Mobile"),
            C("INC-09", "TM incident management on Web ack/escalate/resolve",
              "1. Web IncidentManagement queue actions.",
              "- Status transitions + statistics update.",
              "OPEN incident.", platform="Web"),
            C("INC-10", "Parent notification on Mobile for own child incident",
              "1. Trigger missing-student.\n2. Check mobile notification inbox.",
              "- Parent notified; deep link opens detail if supported.",
              "Two parents.", platform="Mobile"),
            C("INC-11", "Guide cannot resolve management-level on Mobile",
              "1. Guide tries escalate/resolve management APIs from mobile.",
              "- 403 or UI hidden.",
              "Guide session.", platform="Mobile"),
            C("INC-12", "Incident list filters on Web management",
              "1. Filter by status/tour on web.",
              "- Filters match API results.",
              "Multiple incidents.", platform="Web"),
        ],
    )

    _append_group(
        "Livestream",
        "Guide mobile + Parent mobile + Web ops",
        [
            C("LIVE-09", "Guide start/stop live on Mobile",
              "1. Mobile guide livestream start then stop.",
              "- LIVE → ENDED.",
              "LiveKit OK.", platform="Mobile"),
            C("LIVE-10", "Parent watch live on Mobile with GRANT",
              "1. Parent mobile viewer.",
              "- Stream plays.",
              "GRANT + live.", platform="Mobile"),
            C("LIVE-11", "Web LiveOperations monitor/start (staff)",
              "1. Open web operations/live pages.",
              "- Staff can monitor/control per role.",
              "Staff role + tour active.", platform="Web"),
            C("LIVE-12", "Parent replay on Mobile",
              "1. Open mobile replay history/player.",
              "- Own tours only.",
              "Replay exists.", platform="Mobile"),
            C("LIVE-13", "Web replay pages staff/parent as designed",
              "1. Open web replay routes.",
              "- Access matches role.",
              "Replay exists.", platform="Web"),
        ],
    )

    _append_group(
        "Media",
        "Upload mobile + moderate web + parent both",
        [
            C("MED-12", "Guide/Teacher upload media on Mobile",
              "1. Mobile media timeline upload.",
              "- PENDING_REVIEW.",
              "Tour active.", platform="Mobile"),
            C("MED-13", "Moderator review queue on Web",
              "1. Web media review approve/reject.",
              "- Status updates; parent visibility follows.",
              "PENDING media.", platform="Web"),
            C("MED-14", "Parent gallery on Mobile",
              "1. Mobile parent media/history.",
              "- Own child only.",
              "APPROVED media.", platform="Mobile"),
            C("MED-15", "Parent newsfeed on Mobile",
              "1. Open newsfeed.",
              "- Scoped posts; no PII leak.",
              "Approved items.", platform="Mobile"),
            C("MED-16", "Like/comment from Mobile parent",
              "1. Like/comment approved media.",
              "- Counts update on refresh.",
              "APPROVED media.", platform="Mobile"),
            C("MED-17", "Search student images on Web ops",
              "1. Web search by student.",
              "- Hits return.",
              "Indexed media.", platform="Web"),
        ],
    )

    _append_group(
        "Tour Closing",
        "Mobile field closing + Web reports",
        [
            C("CLS-10", "Guide closing checklist on Mobile",
              "1. Mobile tour_closing ready-check + final attendance + handover.",
              "- Gates update.",
              "Tour near end.", platform="Mobile"),
            C("CLS-11", "Device return scanner on Mobile",
              "1. Scan return device.",
              "- Tracker AVAILABLE.",
              "Assigned tracker.", platform="Mobile"),
            C("CLS-12", "Completed tour reports on Web TM/Ops",
              "1. Generate/export/approve report on web.",
              "- Report status correct.",
              "Closing done.", platform="Web"),
            C("CLS-13", "Parent feedback on Mobile",
              "1. Submit post-tour feedback mobile.",
              "- Stored; appears analytics.",
              "Tour completed.", platform="Mobile"),
            C("CLS-14", "Teacher feedback on Mobile",
              "1. Teacher submits closing feedback.",
              "- Allowed; stored.",
              "Teacher accompanying completed tour.", platform="Mobile"),
            C("CLS-15", "School post-tour feedback on Web",
              "1. School web feedback page.",
              "- Stored.",
              "Tour completed.", platform="Web"),
        ],
    )

    _append_group(
        "Notification",
        "Web center vs Mobile push",
        [
            C("NOT-06", "Web notification center list/mark-read",
              "1. Open web notifications.\n2. Mark read.",
              "- Unread updates.",
              "Events exist.", platform="Web"),
            C("NOT-07", "Mobile notification inbox list/mark-read",
              "1. Open mobile notifications.",
              "- Same events as web for account.",
              "Events exist.", platform="Mobile"),
            C("NOT-08", "Mobile FCM push received for incident",
              "1. Register token.\n2. Trigger incident for child.\n3. Observe push.",
              "- Push arrives (or logged) for parent device.",
              "Firebase configured.", platform="Mobile"),
            C("NOT-09", "SSE notification on Web while tab open",
              "1. Keep web open with SSE.\n2. Trigger invite event.",
              "- Toast/list updates without full refresh.",
              "Web logged in.", platform="Web"),
            C("NOT-10", "Unread count parity Web vs Mobile",
              "1. Create 2 unread.\n2. Compare counts web/mobile.\n3. Read one on web; refresh mobile.",
              "- Counts converge.",
              "Dual login.", platform="Both"),
        ],
    )

    _append_group(
        "AI Assistant",
        "Web and Mobile AI",
        [
            C("AI-07", "Parent AI chat on Web",
              "1. Open web AI assistant.\n2. Ask about own tour.",
              "- Scoped answer.",
              "Parent + tour.", platform="Web"),
            C("AI-08", "Parent AI chat on Mobile",
              "1. Open mobile AI page.\n2. Stream reply.",
              "- Stream OK; no cross-child leak.",
              "Parent + tour.", platform="Mobile"),
            C("AI-09", "School Rep AI on Web",
              "1. Ask booking progress.",
              "- Own school bookings only.",
              "School Rep.", platform="Web"),
            C("AI-10", "Admin AI KB tools on Web only",
              "1. Admin AI chatbot config/import/reindex.",
              "- Tools available on web admin; not on mobile parent app.",
              "Admin.", platform="Web"),
        ],
    )

    _append_group(
        "OpPlan Prep",
        "Web ops workspace extras",
        [
            C("OPP-15", "OpPlan workspace full prep on Web",
              "1. Web operator/TM op-plan workspace: tasks, items, vehicles, insurance.",
              "- All saves persist; ready-check reflects.",
              "Plan claimed.", platform="Web"),
            C("OPP-16", "ReadyCheckTab hard gates UI on Web",
              "1. Toggle missing insurance/face/consent and refresh ready-check UI.",
              "- UI lists failing gates clearly.",
              "Plan nearly ready.", platform="Web"),
            C("OPP-17", "Guide mobile sees tour only after READY/START rules",
              "1. Before READY: guide mobile tour not startable.\n2. After START: visible/operable.",
              "- Matches backend gates.",
              "Guide assigned.", platform="Mobile"),
            C("OPP-18", "Lock roster on Web prevents School mobile/web edits",
              "1. Lock roster web.\n2. School tries edit roster.",
              "- Rejected on API for both clients.",
              "Roster locked.", platform="Both"),
        ],
    )

    _append_group(
        "Roster",
        "Web roster management",
        [
            C("ROS-09", "Import roster Excel on Web",
              "1. Web StudentRosterPage import mock file.",
              "- Students created.",
              "Confirmed booking.", platform="Web"),
            C("ROS-10", "School edits student medical on Web",
              "1. Update medical/notes.",
              "- Persisted.",
              "Roster unlocked.", platform="Web"),
            C("ROS-11", "Guide mobile accompanying list read",
              "1. Guide opens accompanying list mobile.",
              "- Sees teacher/parent accompanying.",
              "Tour assigned.", platform="Mobile"),
            C("ROS-12", "Assign students to buses on Web OpPlan",
              "1. Web assign student→vehicle.",
              "- Headcounts correct.",
              "Vehicles + students.", platform="Web"),
        ],
    )

    _append_group(
        "E2E Golden",
        "Web+Mobile combined journeys",
        [
            C("E2E-11", "Web booking/contract + Mobile parent enroll/attendance day",
              "1. Complete BF-01 on Web.\n2. Parent mobile consent/face.\n3. Guide mobile attendance.",
              "- Seam Web→Mobile data consistent.",
              "Catalog + seed roles.", platform="Both"),
            C("E2E-12", "Mobile incident → Web TM resolve → Mobile parent notify",
              "1. Guide mobile missing-student.\n2. TM web resolve.\n3. Parent mobile notification.",
              "- Full loop OK.",
              "Tour + tracking.", platform="Both"),
            C("E2E-13", "Mobile media upload → Web moderate → Mobile parent gallery",
              "1. Guide upload mobile.\n2. Web approve.\n3. Parent gallery mobile.",
              "- Own-child only visible.",
              "Tour IN_PROGRESS.", platform="Both"),
            C("E2E-14", "Mobile live start → Parent mobile watch → Web ops monitor",
              "1. Guide start live.\n2. Parent watch.\n3. Staff web monitor.",
              "- All three surfaces consistent session state.",
              "LiveKit + GRANT.", platform="Both"),
            C("E2E-15", "Mobile closing device return → Web report approve → Mobile feedback",
              "1. Guide closing mobile.\n2. TM web report.\n3. Parent/Teacher mobile feedback.",
              "- Analytics shows feedback; tracker free.",
              "Tour B near end.", platform="Both"),
        ],
    )

    _append_group(
        "Admin",
        "Web-only admin console",
        [
            C("ADM-11", "Admin dashboard stats on Web",
              "1. Open admin dashboard.",
              "- Widgets load without 500.",
              "Admin.", platform="Web"),
            C("ADM-12", "No Admin console on Mobile app",
              "1. Login admin/staff on mobile.\n2. Confirm no full admin RBAC console.",
              "- Admin functions remain web-only.",
              "Mobile build.", platform="Mobile"),
            C("ADM-13", "Retention policies UI on Web",
              "1. Update retention policy values on web.",
              "- Saved via API.",
              "Admin.", platform="Web"),
            C("ADM-14", "Sessions revoke on Web logs out target client",
              "1. Parent login mobile.\n2. Admin revoke session web.\n3. Parent refresh mobile.",
              "- Mobile forced re-login.",
              "Admin + parent session.", platform="Both"),
        ],
    )

    _append_group(
        "Analytics",
        "Web analytics only",
        [
            C("ANL-08", "Sales analytics dashboard on Web",
              "1. Open sales analytics pages.",
              "- Revenue/overview render.",
              "Recognized revenue.", platform="Web"),
            C("ANL-09", "TM daily-ops on Web dashboard",
              "1. Open TM analytics/daily-ops.",
              "- Counts render.",
              "Plans exist.", platform="Web"),
            C("ANL-10", "Mobile has no full analytics console",
              "1. Login Sales/TM on mobile.",
              "- No full analytics module (or read-only summary only per design).",
              "Mobile build.", platform="Mobile"),
        ],
    )

    _append_group(
        "Offline Sync",
        "Mobile-only offline",
        [
            C("OFF-06", "Offline pack download progress UI on Mobile",
              "1. Download pack; observe progress/errors.",
              "- Completes; usable offline.",
              "Assigned guide.", platform="Mobile"),
            C("OFF-07", "Airplane mode face attendance then sync banner",
              "1. Airplane → attend → online → sync CTA.",
              "- Queue clears; server updated once.",
              "Pack ready.", platform="Mobile"),
            C("OFF-08", "Web cannot perform offline attendance",
              "1. Confirm web has no offline attendance mode.",
              "- Field offline is mobile-only.",
              "None.", platform="Web"),
        ],
    )

    _append_group(
        "Tour Catalog",
        "Public browse extras",
        [
            C("CAT-15", "Public tour package detail deep content",
              "1. Open public package detail.\n2. Check itinerary/images/tags.",
              "- Content matches published package.",
              "Published package with media.", platform="Web"),
            C("CAT-16", "Deactivated package hidden from public immediately",
              "1. Deactivate package.\n2. Refresh public list/detail.",
              "- Hidden/404 on public.",
              "Was published.", platform="Web"),
            C("CAT-17", "Sales analytics package filter still sees own inactive history",
              "1. View sales tourPackages analytics after deactivate.",
              "- Historical stats still attributable per scope rules.",
              "Sales bookings on package.", platform="Web"),
        ],
    )

    _append_group(
        "Resources",
        "Resource lifecycle extras",
        [
            C("RES-07", "Deactivate tour guide blocks new assignment",
              "1. Deactivate guide.\n2. Assign to new op-plan vehicle.",
              "- Assignment rejected.",
              "Active then deactivated guide.", platform="Web"),
            C("RES-08", "Vehicle capacity vs student assign overflow warning",
              "1. Assign more students than capacity.",
              "- Validation error or hard block.",
              "Small capacity vehicle.", platform="Web"),
            C("RES-09", "Tracker by-code lookup",
              "1. Lookup tracker by code in admin/resources.",
              "- Returns correct device.",
              "Registered tracker.", platform="Web"),
        ],
    )

    _append_group(
        "School Registration",
        "Edge cases",
        [
            C("SCH-09", "Duplicate school-rep request same phone",
              "1. Submit second request with same phone while pending.",
              "- Rejected or merged per business rule.",
              "Pending request exists.", platform="Web"),
            C("SCH-10", "Status page after admin reject shows reason",
              "1. Admin rejects with reason.\n2. Applicant opens status.",
              "- REJECTED + reason visible.",
              "Pending request.", platform="Web"),
        ],
    )

    _append_group(
        "Blog & Public",
        "Public extras",
        [
            C("BLG-07", "Blog comment moderation / list on public slug",
              "1. Comment on published post.\n2. Reload public slug.",
              "- Comment visible per moderation rule.",
              "Published blog.", platform="Web"),
            C("BLG-08", "Contact page renders admin contact-site config",
              "1. Update contact-site admin.\n2. Open public /contact.",
              "- Public page shows new values.",
              "Admin config.", platform="Web"),
        ],
    )

    _append_group(
        "Booking & Contract",
        "Extra negatives",
        [
            C("BKG-24", "Accept proposal twice is idempotent/rejected",
              "1. Accept SENT proposal.\n2. Accept again.",
              "- Second call rejected or no-op safely.",
              "SENT proposal.", platform="Web"),
            C("BKG-25", "Finalize already finalized contract rejected",
              "1. Finalize contract.\n2. Finalize again.",
              "- Business error; no double revenue.",
              "Finalized contract.", platform="Web"),
        ],
    )


add_feature(
    "Authen",
    "Authen Management",
    "Test authentication, session, password reset, Google login, and RBAC access for VentourKids.",
    [
        (
            "Login",
            [
                C("AU-01", "Login successfully with valid credentials (all roles)",
                  "1. Open Login page (Web/Mobile).\n2. Enter seed account email + password 123456.\n3. Submit login.\n4. Repeat for Sales/TM/Ops/School/Guide/Teacher/Parent.",
                  "- Session created successfully.\n- User redirected to role-specific home/dashboard.\n- GET /auth/session returns authenticated user + roles.",
                  "Seed accounts in 06-Testing/seed_data_example/ACCOUNTS.md exist and are active."),
                C("AU-02", "Login fail with incorrect password",
                  "1. Open Login page.\n2. Enter valid email + wrong password.\n3. Submit.",
                  "- Login rejected (401).\n- Error message shown; no session created.",
                  "Account exists."),
                C("AU-03", "Login fail with non-existent account",
                  "1. Enter unknown email/phone + any password.\n2. Submit.",
                  "- Login rejected.\n- Generic error; does not leak whether account exists.",
                  "None"),
                C("AU-04", "Client validation missing required fields",
                  "1. Leave email/password blank.\n2. Click login.",
                  "- Client validation errors shown.\n- No backend call (or backend also rejects).",
                  "None"),
                C("AU-05", "Login successfully with Google (Parent)",
                  "1. On Login page, choose Continue with Google.\n2. Complete Google consent.",
                  "- Parent session created/linked.\n- Redirect to home.",
                  "Google OAuth configured; Google account valid."),
            ],
        ),
        (
            "Session / Logout / Remember",
            [
                C("AU-06", "Refresh token keeps session alive",
                  "1. Login successfully.\n2. Trigger token refresh (near expiry / app resume).",
                  "- New access token issued.\n- User remains logged in.",
                  "Valid refresh token."),
                C("AU-07", "Logout invalidates session",
                  "1. Login.\n2. Logout.\n3. Call protected API / reopen app.",
                  "- Session invalidated.\n- User must login again.",
                  "User logged in."),
                C("AU-08", "Remember me / cold-start splash (Mobile)",
                  "1. Login with remember me.\n2. Force-kill app.\n3. Reopen app.",
                  "- Brand splash shows.\n- If session valid → home; else → login.",
                  "Mobile build with remember-login enabled."),
            ],
        ),
        (
            "Forgot Password",
            [
                C("AU-09", "Request OTP / reset password successfully",
                  "1. Open Forgot Password.\n2. Request OTP for registered email/phone.\n3. Verify OTP.\n4. Set new password.\n5. Login with new password.",
                  "- OTP delivered.\n- Password changed.\n- Old password no longer works.",
                  "Account exists; OTP channel available."),
                C("AU-10", "Reset password fail with wrong/expired OTP",
                  "1. Request OTP.\n2. Enter wrong or expired OTP.",
                  "- Verification rejected with clear error.",
                  "OTP previously requested."),
            ],
        ),
        (
            "Profile & Privacy",
            [
                C("AU-11", "View and update own profile",
                  "1. Login.\n2. Open profile.\n3. Update allowed fields with valid data.",
                  "- GET/PATCH /me/profile succeed.\n- Updated values persisted.",
                  "User authenticated."),
                C("AU-12", "Update profile with invalid data",
                  "1. Enter invalid phone/email format.\n2. Save.",
                  "- Validation error.\n- DB unchanged.",
                  "User authenticated."),
                C("AU-13", "Parent anonymization request + Admin approve",
                  "1. Parent submits anonymization request.\n2. Admin approves.",
                  "- Request PENDING then approved.\n- PII handled per privacy policy.",
                  "Parent account with data; Admin role."),
            ],
        ),
        (
            "RBAC",
            [
                C("AU-14", "Parent cannot call staff-only APIs",
                  "1. Login as Parent.\n2. Call staff endpoints (e.g. management/op-plan admin).",
                  "- 403 Access Denied.",
                  "Parent session."),
            ],
        ),
    ],
)

add_feature(
    "School Registration",
    "School Registration",
    "Test school representative registration, phone verify, admin approval, and managed school.",
    [
        (
            "School Rep Request",
            [
                C("SCH-01", "Submit school representative registration",
                  "1. Open School Registration page.\n2. Fill required school + phone fields.\n3. Submit.",
                  "- Request created with PENDING status.",
                  "Maps/place API available."),
                C("SCH-02", "Verify phone OTP for school-rep request",
                  "1. Receive OTP.\n2. Submit correct OTP.",
                  "- Phone verified; request status updated.",
                  "Request already created."),
                C("SCH-03", "Place autocomplete selects school address",
                  "1. Type address.\n2. Select place suggestion.",
                  "- Normalized address saved.",
                  "Place API key configured."),
                C("SCH-04", "Missing required fields rejected",
                  "1. Submit with empty school name/phone.",
                  "- Validation errors client + server.",
                  "None"),
            ],
        ),
        (
            "Admin & Managed School",
            [
                C("SCH-05", "Admin approve/reject school request",
                  "1. Admin opens pending request.\n2. Approve or reject with reason.",
                  "- Applicant status updates.\n- Approve grants School Rep access.",
                  "Pending request exists."),
                C("SCH-06", "Create managed school + duplicate check",
                  "1. Create managed school.\n2. Retry with duplicate identity.",
                  "- First create succeeds.\n- Duplicate blocked.",
                  "School Rep or Admin authenticated."),
                C("SCH-07", "Public school search",
                  "1. Search schools by name.",
                  "- Matching schools returned for booking picker.",
                  "Schools exist in DB."),
                C("SCH-08", "Map4D place autocomplete used by registration",
                  "1. Type address on school registration.\n2. Select suggestion.\n3. Load place details.",
                  "- Autocomplete/details via Map4D integration succeed.",
                  "Map4D API key configured."),
            ],
        ),
    ],
)

add_feature(
    "Tour Catalog",
    "Tour Catalog Management",
    "Test destinations, activities, tour packages, publish lifecycle, and public browse.",
    [
        (
            "Destination",
            [
                C("CAT-01", "Create Destination",
                  "1. Login as staff with DESTINATION_MANAGE (TM/Admin).\n"
                  "2. Create destination with name, contact, phone, email, address, price, lat/lng.\n"
                  "3. Open detail by returned id.",
                  "- 201 Created; status ACTIVE.\n"
                  "- Detail matches submitted fields; id persisted.",
                  "Staff role with DESTINATION_MANAGE."),
                C("CAT-02", "Update Destination",
                  "1. Open an existing ACTIVE destination.\n"
                  "2. Update name/contact/phone/email/address/price/coordinates.\n"
                  "3. Save and reopen detail.",
                  "- 200 OK; fields updated; id unchanged; status remains ACTIVE.",
                  "Destination from CAT-01 exists."),
                C("CAT-03", "List Destinations",
                  "1. Call/list destinations filtered by status=ACTIVE (page/size).\n"
                  "2. Find destination updated in CAT-02.",
                  "- List returns destination with updated name and correct id.",
                  "At least one ACTIVE destination exists."),
            ],
        ),
        (
            "Activity",
            [
                C("CAT-04", "Create Activity linked to Destination",
                  "1. Login as staff with ACTIVITY_MANAGE.\n"
                  "2. Create activity with name, detail, destinationId of an ACTIVE destination.\n"
                  "3. Open activity detail.",
                  "- 201 Created; status ACTIVE.\n"
                  "- destinationId and destinationName match parent destination.",
                  "ACTIVE destination exists (CAT-01/03)."),
                C("CAT-05", "Update Activity",
                  "1. Open activity from CAT-04.\n"
                  "2. Update name/detail (keep same destinationId).\n"
                  "3. Save and reopen detail.",
                  "- 200 OK; fields updated; destination linkage unchanged.",
                  "Activity from CAT-04 exists."),
                C("CAT-06", "List Activities by Destination (verify linkage)",
                  "1. List activities under destinationId (GET destinations/{id}/activities).\n"
                  "2. Confirm activity from CAT-04/05 appears.\n"
                  "3. Optionally filter GET /activities?destinationId=...",
                  "- Activity listed only under correct destinationId.\n"
                  "- No orphan / wrong-destination linkage.",
                  "Activity linked to ACTIVE destination."),
            ],
        ),
        (
            "Tour Package",
            [
                C("CAT-07", "Create Tour Package with itinerary/images/tags",
                  "1. Create package with media + itinerary + tags.\n2. Save.",
                  "- Package stored with all components (DRAFT).",
                  "Destination/activity ready."),
                C("CAT-08", "Publish Tour Package",
                  "1. Open DRAFT package.\n"
                  "2. Publish (PATCH /tour-packages/{id}/publish).\n"
                  "3. Open staff detail + public detail.",
                  "- Status = PUBLISHED.\n"
                  "- Package visible on public list/detail.",
                  "DRAFT package exists (CAT-07)."),
                C("CAT-09", "Deactivate Tour Package",
                  "1. Open PUBLISHED package.\n"
                  "2. Deactivate (PATCH /tour-packages/{id}/deactivate).\n"
                  "3. Check public detail + try create booking with this id.",
                  "- Status = DEACTIVATED.\n"
                  "- Hidden/404 on public.\n"
                  "- Cannot be booked (PKG_TOURPACKAGE_NOT_FOUND).",
                  "PUBLISHED package exists (CAT-08)."),
                C("CAT-10", "Archive Tour Package",
                  "1. Open DRAFT/PUBLISHED/DEACTIVATED package (lifecycle package).\n"
                  "2. Archive (PATCH /tour-packages/{id}/archive).\n"
                  "3. Confirm staff detail status; public detail.",
                  "- Status = ARCHIVED (terminal).\n"
                  "- Hidden/404 on public; cannot publish again.",
                  "Non-archived package exists (prefer lifecycle package, not booking fixture)."),
                C("CAT-11", "Public list shows published packages only",
                  "1. As guest (no token), GET /api/v1/public/tour-packages.\n"
                  "2. Confirm PUBLISHED package appears.\n"
                  "3. Confirm DRAFT/DEACTIVATED/ARCHIVED ids do not appear.",
                  "- Only PUBLISHED packages in public list.",
                  "Mix of published and non-published packages."),
                C("CAT-12", "Public detail of published package",
                  "1. As guest, GET /api/v1/public/tour-packages/{publishedId}.\n"
                  "2. Check name/itinerary/basic content.",
                  "- 200 OK; content matches published package.",
                  "At least one PUBLISHED package."),
                C("CAT-13", "Public detail of draft/archived returns 404",
                  "1. As guest, GET public detail with DRAFT package id.\n"
                  "2. Optionally retry with ARCHIVED id.",
                  "- 404 (no existence leak for non-published).",
                  "DRAFT and/or ARCHIVED package ids known."),
                C("CAT-14", "Booking uses published package",
                  "1. Login Sale or SchoolRep.\n"
                  "2. Create booking selecting PUBLISHED package.\n"
                  "3. Open booking detail.",
                  "- 201 Created; booking.tourPackageId correct.",
                  "Published package + school/sales actor."),
            ],
        ),
    ],
)

add_feature(
    "Resources",
    "Operational Resources",
    "Test tour guides, transport providers, vehicles, GPS trackers, and assignment into operation plans.",
    [
        (
            "Guides / Transport / Vehicles",
            [
                C("RES-01", "CRUD Tour Guide and activate",
                  "1. Create guide.\n2. Activate.\n3. List.",
                  "- Guide available for op-plan assignment.",
                  "TM/Admin role."),
                C("RES-02", "CRUD Transport Provider and Vehicle",
                  "1. Create provider.\n2. Create vehicle under provider.",
                  "- Vehicle linked to provider with capacity/plate.",
                  "TM/Ops role."),
            ],
        ),
        (
            "Trackers & Assignment",
            [
                C("RES-03", "Register GPS tracker",
                  "1. Register tracker device.\n2. Check status AVAILABLE.",
                  "- Tracker registered and assignable.",
                  "TM/Admin role."),
                C("RES-04", "Assign guide + vehicle + tracker to Op Plan",
                  "1. Open Op Plan workspace.\n2. Assign resources.",
                  "- Assignments persisted.\n- Ready-check reflects resources.",
                  "Op Plan + resources exist."),
                C("RES-05", "Cannot assign revoked tracker",
                  "1. Revoke tracker.\n2. Attempt assign to plan.",
                  "- Assignment rejected.",
                  "Revoked tracker exists."),
                C("RES-06", "Provision device credential/QR",
                  "1. Generate device credential/QR.\n2. Sync broker if applicable.",
                  "- Credential usable by device/emulator.",
                  "Tracker registered."),
            ],
        ),
    ],
)

add_feature(
    "Booking & Contract",
    "Booking & Contract Management",
    "Test booking request/proposal lifecycle and contract finalize path (BF-01).",
    [
        (
            "Booking lifecycle",
            [
                C("BKG-01", "School creates ONLINE booking request",
                  "1. School Rep creates booking with date/headcount/package.\n2. Sales opens queue.",
                  "- Booking PENDING and visible to Sales.",
                  "Published package + linked school."),
                C("BKG-02", "Sales creates OFFLINE booking",
                  "1. Sales creates offline booking for school.",
                  "- Channel OFFLINE; owned by Sales.",
                  "Sales staff + school + package."),
                C("BKG-03", "Sales claim/decline booking",
                  "1. Sales A claims booking.\n2. Sales B tries claim.",
                  "- First claim OK; second fails.",
                  "Unclaimed booking."),
                C("BKG-04", "Create proposal version and send to school",
                  "1. Sales creates version.\n2. Send proposal.",
                  "- Version SENT; School can open.",
                  "Claimed booking."),
                C("BKG-05", "School accept proposal (ONLINE)",
                  "1. School opens SENT proposal.\n2. Accept.",
                  "- Booking transitions per state machine (ACCEPTED).",
                  "ONLINE SENT proposal."),
                C("BKG-06", "School reject proposal with reason",
                  "1. Reject with reason.",
                  "- Version VOID/REJECTED.\n- Booking returns to consultation.",
                  "SENT proposal."),
                C("BKG-07", "Sales record rejection for OFFLINE booking",
                  "1. Sales records school rejection + reason.",
                  "- Rejection recorded; actor audited as Sales.",
                  "OFFLINE SENT proposal."),
            ],
        ),
        (
            "Contract",
            [
                C("BKG-08", "Create contract shell APPROVED_FOR_SIGNING",
                  "1. Create contract without template (standard path).",
                  "- Status APPROVED_FOR_SIGNING ready for signed upload.",
                  "Accepted booking version."),
                C("BKG-09", "Attach signed PDF (<=10MB)",
                  "1. Upload valid signed PDF.",
                  "- Status SIGNED; document stored.",
                  "Contract ready-to-sign."),
                C("BKG-10", "Reject invalid signed file type/size",
                  "1. Upload non-PDF or >10MB.",
                  "- Validation error; status unchanged.",
                  "Contract ready-to-sign."),
                C("BKG-11", "Confirm amounts then finalize contract",
                  "1. Extract/confirm amounts.\n2. Finalize.",
                  "- Booking CONFIRMED.\n- revenue_recognized_at set.\n- Operation Plan seeded.",
                  "Signed contract."),
                C("BKG-12", "Finalize without confirmed amounts fails",
                  "1. Call finalize before confirm amounts.",
                  "- Business error; tour not confirmed.",
                  "Signed contract without confirm."),
                C("BKG-13", "List recognized revenue",
                  "1. Open revenue list as Sales/Admin.",
                  "- Only finalized contracts with revenue appear.",
                  "At least one finalized contract."),
                C("BKG-14", "Access scope: cannot view other sales booking",
                  "1. Sales A opens booking owned by Sales B.",
                  "- 403 or not listed.",
                  "Two sales with separate bookings."),
                C("BKG-15", "Cancel booking in allowed state",
                  "1. Cancel booking before tour confirmed/closed.",
                  "- Status CANCELLED; no new op-plan side effects.",
                  "Cancellable booking."),
                C("BKG-16", "Booking history list for school/sales",
                  "1. Open booking history views.",
                  "- Past bookings listed with correct status.",
                  "Completed/cancelled bookings exist."),
                C("BKG-17", "Legacy submit-review / update clauses / export DOC",
                  "1. Template contract → submitReview.\n2. Update editable clauses.\n3. Export DOC.",
                  "- Routing auto-approve or PENDING_REVIEW.\n- Clauses update.\n- DOC downloadable.",
                  "Contract template available."),
            ],
        ),
    ],
)

add_feature(
    "Roster",
    "Student Roster Management",
    "Test roster template/import, student & accompanying CRUD, lock/confirm, vehicle assignment (BF-02).",
    [
        (
            "Import & CRUD",
            [
                C("ROS-01", "Download roster Excel template",
                  "1. Open roster page for confirmed booking.\n2. Download template.",
                  "- Template columns match import format.",
                  "Confirmed booking."),
                C("ROS-02", "Import valid roster Excel",
                  "1. Import mock-data roster_40_students_2_buses.xlsx (or seed roster).",
                  "- Students created; success count reported.",
                  "Template + booking."),
                C("ROS-03", "Import invalid Excel rejected",
                  "1. Import broken/missing-column file.",
                  "- Clear row errors; no corrupt partial state.",
                  "None"),
                C("ROS-04", "CRUD student and medical notes",
                  "1. Add/edit/delete student.\n2. Update medical/notes.",
                  "- Changes persisted per policy.",
                  "Roster exists."),
                C("ROS-05", "CRUD accompanying (teacher/parent/guide)",
                  "1. Add accompanying persons by type.",
                  "- List shows correct types.",
                  "Roster exists."),
            ],
        ),
        (
            "Lock / Vehicle",
            [
                C("ROS-06", "Lock and confirm roster on Op Plan",
                  "1. Lock roster.\n2. Confirm roster.",
                  "- Ready-check roster gate PASS.\n- Edits blocked while locked.",
                  "Sufficient roster data."),
                C("ROS-07", "Edit roster while locked fails",
                  "1. Attempt student update after lock.",
                  "- Rejected.",
                  "Roster locked."),
                C("ROS-08", "Assign students to vehicles",
                  "1. Assign each student to a bus.",
                  "- Assignments saved; headcount matches capacity rules.",
                  "Vehicles + students ready."),
            ],
        ),
    ],
)

add_feature(
    "OpPlan Prep",
    "Operation Plan Prep & READY",
    "Test op-plan seed, prep tasks, insurance, resources, ready-check gates, start (BF-02).",
    [
        (
            "Plan lifecycle",
            [
                C("OPP-01", "Op Plan auto-created after booking CONFIRMED",
                  "1. Finalize contract.\n2. Query op-plan by booking.",
                  "- Plan exists with PLANNING status.",
                  "Contract finalize succeeded."),
                C("OPP-02", "Ops claim / TM assign plan",
                  "1. Claim or assign operator.",
                  "- Owner set; others cannot reclaim incorrectly.",
                  "Unassigned plan."),
                C("OPP-03", "Manage prep tasks and checkpoints",
                  "1. Create/complete prep tasks.\n2. Add attendance/activity checkpoints.",
                  "- Progress and item order persisted.",
                  "Claimed plan."),
                C("OPP-04", "Upload and verify insurance",
                  "1. Upload insurance document.\n2. Verify.",
                  "- Insurance ready-check PASS.",
                  "Plan exists; sample insurance file available."),
                C("OPP-05", "Ready-check fails without insurance",
                  "1. Run ready-check without insurance.",
                  "- Insurance gate FAIL.",
                  "Plan without insurance."),
            ],
        ),
        (
            "READY / START",
            [
                C("OPP-06", "Assign vehicles/guides/trackers complete",
                  "1. Assign all required resources.",
                  "- Resource gates PASS on ready-check.",
                  "Resources available."),
                C("OPP-07", "Submit → TM review → lock",
                  "1. Ops submit.\n2. TM review/lock.",
                  "- Status transitions correct.",
                  "Prep nearly complete."),
                C("OPP-08", "All gates PASS → READY then START",
                  "1. Ready-check PASS.\n2. Start tour.",
                  "- Status READY then IN_PROGRESS.\n- Attendance/tracking unlocked.",
                  "Roster+consent+face+insurance+resources ready (Seed Tour A after face enroll)."),
                C("OPP-09", "Start blocked when not READY",
                  "1. Call start on PLANNING plan.",
                  "- Rejected.",
                  "Plan not READY."),
                C("OPP-10", "Ready-check fails missing face/consent",
                  "1. Leave one student without face or consent.\n2. Ready-check.",
                  "- Corresponding gate FAIL with student detail.",
                  "Seed Tour A missing face for tester student."),
                C("OPP-11", "Tour guide availability query for plan date",
                  "1. Open tour-guide-availability for plan.\n2. Check busy/free guides.",
                  "- Availability reflects conflicts/assignments.",
                  "Multiple guides + overlapping plans."),
                C("OPP-12", "Guide assignment board and vehicle guide placement",
                  "1. Open guide board.\n2. Place guide on operation vehicle.",
                  "- Placement persisted; ready-check guide gate updates.",
                  "Op vehicles exist."),
                C("OPP-13", "School reviews operation plan",
                  "1. School Rep opens review op-plan page.\n2. Confirm/comment per rule.",
                  "- School sees itinerary/vehicles/guides.",
                  "Plan submitted for school review."),
                C("OPP-14", "Delete/re-verify insurance document",
                  "1. Upload insurance.\n2. Delete.\n3. Re-upload and verify.",
                  "- List updates; ready-check toggles insurance gate.",
                  "Plan exists."),
            ],
        ),
    ],
)

add_feature(
    "Consent",
    "Consent & Authorization",
    "Test consent package dispatch, public submit, and feature gates FACE/MEDIA/LIVESTREAM/TRACKER (BF-04).",
    [
        (
            "Dispatch & Submit",
            [
                C("CON-01", "Create authorization records for scopes",
                  "1. Create FACE/MEDIA/LIVESTREAM/TRACKER records for roster.",
                  "- Records PENDING per student/scope.",
                  "Confirmed roster."),
                C("CON-02", "Dispatch consent package to parents",
                  "1. Dispatch package.",
                  "- Parents receive link/token; status DISPATCHED.",
                  "Authorization records exist."),
                C("CON-03", "Parent GRANT scopes via public page + OTP",
                  "1. Open token link.\n2. OTP verify.\n3. GRANT scopes.",
                  "- Statuses GRANTED; related gates open.",
                  "Valid token."),
                C("CON-04", "Parent DENY MEDIA scope",
                  "1. Submit DENY for MEDIA.",
                  "- MEDIA gate deny.\n- Upload pipeline must blur/exclude child.",
                  "Valid token."),
                C("CON-05", "Expired token / wrong OTP rejected",
                  "1. Use expired token or wrong OTP.",
                  "- Submit rejected.",
                  "Expired/invalid token."),
            ],
        ),
        (
            "Gates",
            [
                C("CON-06", "Face enroll blocked without FACE consent",
                  "1. Parent attempts face enroll without FACE GRANT.",
                  "- Blocked with consent message.",
                  "FACE not granted."),
                C("CON-07", "Livestream watch blocked when DENY",
                  "1. Parent opens live viewer with LIVESTREAM DENY.",
                  "- Access blocked/blurred per policy.",
                  "Active livestream + DENY consent."),
                C("CON-08", "Tracking view blocked when TRACKER DENY",
                  "1. Parent opens child tracking.",
                  "- Location not exposed.",
                  "TRACKER DENY."),
                C("CON-09", "Ops/School consent status dashboard",
                  "1. Open consent status views.",
                  "- Counts GRANTED/PENDING/DENIED accurate.",
                  "Dispatched package."),
            ],
        ),
    ],
)

add_feature(
    "Parent Invite",
    "Parent Invite & Activation",
    "Test parent invitations, activation, link-child, and parent tour history.",
    [
        (
            "Invite & Activate",
            [
                C("INV-01", "Bulk invite parents from roster",
                  "1. Ops/School send invitations for roster parents.",
                  "- Invites created; notifications sent.",
                  "Roster with parent phones."),
                C("INV-02", "Accept invitation and set password",
                  "1. Open invite link.\n2. Set password.\n3. Login.",
                  "- PARENT account active.",
                  "Valid invite token."),
                C("INV-03", "Used/expired invite token rejected",
                  "1. Open used or expired token.",
                  "- Friendly error; cannot set password.",
                  "Used/expired token."),
                C("INV-04", "Link-child / trip-link OTP verify",
                  "1. Parent links child via OTP/trip link.",
                  "- Child linked; parent sees tours.",
                  "Invite/tour context ready."),
                C("INV-05", "Parent tour history detail without duplicates",
                  "1. Open parent tour history and detail + media.",
                  "- Tour count correct (no duplicate rows).\n- Approved media visible.",
                  "Past tours + approved media."),
                C("INV-06", "Accompanying field invitation send/resend/accept",
                  "1. Ops sends field invitation for accompanying parent.\n2. Resend.\n3. Accept + set password.",
                  "- Field grant active; accompanying parent can access allowed field features.",
                  "Accompanying parent on roster."),
                C("INV-07", "Parent link-child prerequisites and face sample path",
                  "1. Parent opens link-child.\n2. Check prerequisites.\n3. Complete link (+ face sample if required).",
                  "- Child linked; prereq blockers clear/message correctly.",
                  "Parent account + roster student phone/email match rules."),
            ],
        ),
    ],
)

add_feature(
    "Face Enrollment",
    "Face Enrollment",
    "Test parent/teacher face enrollment, needs-enroll list, and consent gate (BF-05).",
    [
        (
            "Enrollment",
            [
                C("FAC-01", "Parent multi-angle face enroll success",
                  "1. Login parent.me.\n2. Enroll face for Học Sinh Test with required angles.",
                  "- Enrollment ACTIVE.\n- Ready-check face gate updates.",
                  "FACE consent + child linked (Seed Tour A)."),
                C("FAC-02", "Reject low-quality face images",
                  "1. Upload non-face/low-quality images.",
                  "- Quality rejection + retry guidance.",
                  "Consent OK."),
                C("FAC-03", "Teacher fallback enrollment",
                  "1. Teacher enrolls allowed student under policy.",
                  "- Enrollment recorded with teacher actor.",
                  "Fallback policy + consent."),
                C("FAC-04", "Needs-enroll list shows missing students",
                  "1. Open needs-enroll for Ops/Guide.",
                  "- Lists only students missing face.",
                  "At least one student without enroll."),
                C("FAC-05", "Offline embeddings download for guide",
                  "1. Guide downloads offline embeddings for active tour.",
                  "- Local cache contains tour students.",
                  "Tour active + faces enrolled."),
                C("FAC-06", "Enroll blocked without FACE consent",
                  "1. Attempt enroll without consent.",
                  "- Blocked.",
                  "No FACE GRANT."),
                C("FAC-07", "Face Ops console search/match (Web)",
                  "1. Open Face Ops console.\n2. Search/match face for tour student.",
                  "- Candidate student returned for enrolled faces.",
                  "Staff Face Ops permission; embeddings exist."),
                C("FAC-08", "Update/re-enroll face embedding",
                  "1. Re-upload multi-angle for already enrolled child.",
                  "- Embedding updated; old primary handling per rule.",
                  "Existing enrollment."),
            ],
        ),
    ],
)

add_feature(
    "Attendance",
    "Attendance & Vehicle Inspection",
    "Test vehicle inspection, attendance sessions, face match, override, checkpoints (BF-03).",
    [
        (
            "Pretrip & Inspection",
            [
                C("ATT-01", "Guide sees active/upcoming tours",
                  "1. Login Guide.\n2. Open dashboard.",
                  "- Assigned READY/IN_PROGRESS tours listed.",
                  "Guide assigned to tours."),
                C("ATT-02", "Vehicle inspection OTP confirm",
                  "1. Start vehicle inspection.\n2. OTP confirm.",
                  "- Inspection PASSED and audited.",
                  "Vehicle assigned; tour started/ready per rule."),
            ],
        ),
        (
            "Attendance session",
            [
                C("ATT-03", "Start PICKUP attendance session",
                  "1. Start PICKUP session on IN_PROGRESS tour.",
                  "- Session OPEN; student list loaded.",
                  "Tour IN_PROGRESS."),
                C("ATT-04", "Face capture marks student PRESENT",
                  "1. Capture enrolled student face.",
                  "- Marked PRESENT with confidence; capture stored.",
                  "Face enrolled; session open."),
                C("ATT-05", "Manual override with reason",
                  "1. Override present/absent with reason.",
                  "- Status changed; reason required/stored.",
                  "Open session."),
                C("ATT-06", "Close session with unchecked students",
                  "1. Attempt close while unchecked remain.",
                  "- Warning/force behavior per business rule; consistent result.",
                  "Open session with unchecked."),
                C("ATT-07", "Checkpoint complete with headcount",
                  "1. Complete checkpoint with headcount.",
                  "- Item DONE; mismatch alert if count differs.",
                  "Checkpoint item exists."),
                C("ATT-08", "DROPOFF session near end (Tour B)",
                  "1. Start/close DROPOFF on Tour B.",
                  "- Final attendance ready for closing.",
                  "Seed Tour B IN_PROGRESS."),
                C("ATT-09", "Cannot start attendance before tour START",
                  "1. Try start session on READY-not-started plan.",
                  "- Rejected.",
                  "Plan READY not started."),
            ],
        ),
    ],
)

add_feature(
    "Tracking",
    "Tracking & Telemetry",
    "Test tracker assignment, telemetry ingest, realtime, alerts, SOS, parent scoped view (BF-03).",
    [
        (
            "Assignment & Telemetry",
            [
                C("TRK-01", "Assign tracker to plan/vehicle",
                  "1. Assign AVAILABLE tracker.",
                  "- Assignment active.",
                  "Tracker AVAILABLE + plan."),
                C("TRK-02", "Ingest telemetry via gpsemulator",
                  "1. Run gpsemulator against assigned device.\n2. Observe map/trail.",
                  "- Locations update; trail stored.",
                  "Active assignment; emulator configured."),
                C("TRK-03", "Realtime SSE/ticket updates map",
                  "1. Open tracking page with realtime.\n2. Send new points.",
                  "- UI receives near-realtime updates.",
                  "Tour IN_PROGRESS."),
                C("TRK-04", "Replace tracker with preview",
                  "1. Preview replacement.\n2. Replace device.",
                  "- Old replaced; new active.",
                  "Assigned tracker."),
            ],
        ),
        (
            "Journey / Alerts / Parent",
            [
                C("TRK-05", "Journey departure and arrival",
                  "1. Mark departure.\n2. Mark arrival.",
                  "- Journey statuses correct.",
                  "Tour IN_PROGRESS."),
                C("TRK-06", "Alert ack and resolve",
                  "1. Trigger/create alert.\n2. Ack.\n3. Resolve.",
                  "- Lifecycle Passed/ack/resolve correct.",
                  "Tracking policy can raise alerts."),
                C("TRK-07", "Tracking SOS creates incident/alert",
                  "1. Guide sends SOS.",
                  "- Alert/incident created; Ops/TM notified.",
                  "Tour active."),
                C("TRK-08", "Parent tracking with TRACKER consent",
                  "1. Parent opens tracking of child tour.",
                  "- Sees scoped location only.",
                  "TRACKER GRANT + active tour."),
                C("TRK-09", "Revoke device stops ingest",
                  "1. Revoke device.\n2. Send telemetry.",
                  "- Further ingest rejected.",
                  "Provisioned device."),
                C("TRK-10", "Device provision QR / credential / broker retry",
                  "1. Create credential.\n2. Show QR/provisioning.\n3. Trigger broker retry if pending/failed.",
                  "- Device can authenticate; broker sync status updates.",
                  "Tracker registered."),
                C("TRK-11", "Get/put operation tracking policy",
                  "1. GET policy.\n2. PUT speed/geofence thresholds.",
                  "- Policy saved; subsequent alerts follow new thresholds.",
                  "TM/Ops permission; active plan."),
                C("TRK-12", "Ops tracking snapshot claim/staff board",
                  "1. Open ops snapshot/list.\n2. Claim staff responsibility.",
                  "- Board shows active tours; claim persisted.",
                  "IN_PROGRESS tours."),
            ],
        ),
    ],
)

add_feature(
    "Incident",
    "Incident & Emergency",
    "Test incident create/evidence, missing-student, management ack/escalate/resolve, parent notify (BF-06).",
    [
        (
            "Field reporting",
            [
                C("INC-01", "Guide creates incident with evidence",
                  "1. Create incident.\n2. Upload evidence.",
                  "- Incident OPEN; evidence stored.",
                  "Tour IN_PROGRESS."),
                C("INC-02", "Missing-student with location snapshot",
                  "1. Report missing student.",
                  "- Incident includes last location.\n- Parent/ops notified per rules.",
                  "Tracking active."),
                C("INC-03", "List my incidents / by-student filters",
                  "1. Open list with filters.",
                  "- Results scoped to actor/tour.",
                  "Incidents exist."),
            ],
        ),
        (
            "Management",
            [
                C("INC-04", "TM ack → escalate → resolve",
                  "1. Ack.\n2. Escalate.\n3. Resolve with note.",
                  "- Status transitions correct; closing can refresh.",
                  "OPEN incident."),
                C("INC-05", "Parent notified only for own child",
                  "1. Create missing-student for child A.\n2. Check parent A vs parent B notifications.",
                  "- Parent A notified; Parent B not.",
                  "Two parents."),
                C("INC-06", "Parent cannot view other child incident",
                  "1. Parent A opens incident of child B.",
                  "- 403/empty.",
                  "Two parents with incidents."),
            ],
        ),
    ],
)

add_feature(
    "Livestream",
    "Livestream",
    "Test guide start/stop livestream, parent watch consent gate, webhook, replay (BF-03/04).",
    [
        (
            "Live session",
            [
                C("LIVE-01", "Guide starts livestream",
                  "1. Guide starts live on IN_PROGRESS tour.",
                  "- Session LIVE; eligible parents can see.",
                  "LiveKit configured; tour IN_PROGRESS."),
                C("LIVE-02", "Parent watches with LIVESTREAM GRANT",
                  "1. Parent opens viewer.",
                  "- Stream playable.",
                  "Consent GRANT + live active."),
                C("LIVE-03", "Parent blocked with LIVESTREAM DENY",
                  "1. Parent opens viewer.",
                  "- Blocked/blurred.",
                  "Consent DENY + live active."),
                C("LIVE-04", "Stop livestream + webhook ends session",
                  "1. Stop live.\n2. Ensure webhook processed.",
                  "- Status ENDED; replay available if configured.",
                  "Live active."),
                C("LIVE-05", "Parent replay history only own tours",
                  "1. Open replay history/player.",
                  "- Only own child tours listed.",
                  "Replay exists."),
                C("LIVE-06", "Cannot start live on completed tour",
                  "1. Attempt start on COMPLETED tour.",
                  "- Rejected.",
                  "Completed tour."),
                C("LIVE-07", "Livestream interactions during live",
                  "1. Parent/Guide send interaction (chat/react if enabled).",
                  "- Interaction persisted/shown per rule.",
                  "Live active."),
                C("LIVE-08", "LiveKit webhook handling",
                  "1. Stop room / receive webhook event.",
                  "- Backend updates session state; invalid signature rejected.",
                  "LiveKit webhook configured."),
            ],
        ),
    ],
)

add_feature(
    "Media",
    "Tour Media",
    "Test media upload, consent blur, moderation, parent-scoped gallery, search (BF-07).",
    [
        (
            "Upload & Moderation",
            [
                C("MED-01", "Guide/Teacher upload media",
                  "1. Upload photo/video for active tour.",
                  "- Media PENDING_REVIEW.",
                  "Tour active; uploader role allowed."),
                C("MED-02", "DENY MEDIA child is blurred/excluded",
                  "1. Upload media containing DENY-MEDIA student face.",
                  "- Face blurred/excluded; not exposed to wrong parents.",
                  "Student with MEDIA DENY."),
                C("MED-03", "Moderator approve media",
                  "1. Open review queue.\n2. Approve.",
                  "- APPROVED; appears in eligible parent gallery.",
                  "PENDING media."),
                C("MED-04", "Moderator reject media",
                  "1. Reject pending media.",
                  "- Not shown in parent gallery.",
                  "PENDING media."),
            ],
        ),
        (
            "Parent gallery & policy",
            [
                C("MED-05", "Parent gallery shows only own child media",
                  "1. Parent opens tour media/history detail.",
                  "- Only media of own child visible.",
                  "Approved + face-grouped media."),
                C("MED-06", "Hide / delete-by-policy",
                  "1. Hide or delete media by policy.",
                  "- Removed from parent/public views.",
                  "Existing media."),
                C("MED-07", "Search media by student",
                  "1. Ops/Guide search by student.",
                  "- Matching media returned.",
                  "Indexed media."),
                C("MED-08", "Parent cannot upload tour media",
                  "1. Parent calls upload API.",
                  "- 403.",
                  "Parent session."),
                C("MED-09", "Student-image search + reindex",
                  "1. Reindex search.\n2. Search images by student.",
                  "- Matching media/student hits returned.",
                  "Indexed media + Face groups."),
                C("MED-10", "Parent newsfeed shows approved scoped posts",
                  "1. Open mobile newsfeed as parent.",
                  "- Only allowed tour/child content; no other-student PII leak.",
                  "Approved media/news items."),
                C("MED-11", "Face-processing retry on media",
                  "1. Trigger face-retry on media item.",
                  "- Face tags refreshed without crashing pipeline.",
                  "Approved/pending media with faces."),
            ],
        ),
    ],
)

add_feature(
    "Tour Closing",
    "Tour Closing & Feedback",
    "Test closing ready-check, final attendance, device return, report, feedback (BF-03).",
    [
        (
            "Closing gates",
            [
                C("CLS-01", "Closing ready-check lists missing items",
                  "1. Open closing ready-check near end of tour.",
                  "- Lists missing attendance/devices/open incidents as applicable.",
                  "Tour near end."),
                C("CLS-02", "Confirm final attendance",
                  "1. Confirm final attendance after DROPOFF.",
                  "- Final attendance gate PASS.",
                  "DROPOFF closed."),
                C("CLS-03", "Device return and inspect",
                  "1. Scan/return tracker.\n2. Inspect.",
                  "- Tracker AVAILABLE again; closing device gate PASS.",
                  "Tracker assigned."),
                C("CLS-04", "Cannot complete with open incident or unreturned device",
                  "1. Attempt complete closing with OPEN incident or unreturned device.",
                  "- Hard gate FAIL.",
                  "Blocking condition present."),
                C("CLS-05", "Complete closing successfully",
                  "1. Satisfy gates.\n2. Complete closing.",
                  "- Closing COMPLETED.",
                  "All gates PASS."),
            ],
        ),
        (
            "Report & Feedback",
            [
                C("CLS-06", "Generate/export report and TM approve/reject",
                  "1. Generate/export report.\n2. TM approve or reject.",
                  "- Report status updates correctly.",
                  "Closing done."),
                C("CLS-07", "Parent/School/Teacher submit post-tour feedback",
                  "1. Submit feedback/rating from allowed roles.",
                  "- Feedback stored; analytics can read it.",
                  "Tour completed."),
                C("CLS-08", "Student handover recorded before complete",
                  "1. Perform handover step in closing checklist.",
                  "- Handover recorded; ready-check updates.",
                  "Final attendance confirmed."),
                C("CLS-09", "Refresh incidents during closing",
                  "1. Leave one incident OPEN.\n2. Refresh incidents in closing.\n3. Resolve then complete.",
                  "- Complete blocked while OPEN; allowed after resolve.",
                  "Closing in progress + open incident."),
            ],
        ),
    ],
)

add_feature(
    "Notification",
    "Notifications",
    "Test notification list, mark-read, SSE, FCM token, and scope isolation.",
    [
        (
            "Inbox",
            [
                C("NOT-01", "List notifications and unread count",
                  "1. Open notification center after events.",
                  "- List and unread count accurate.",
                  "Events generated."),
                C("NOT-02", "Mark read one/all",
                  "1. Mark notifications read.",
                  "- Unread decreases.",
                  "Unread > 0."),
                C("NOT-03", "SSE receives realtime notification",
                  "1. Keep SSE connected.\n2. Trigger invite/incident event.",
                  "- Notification arrives near realtime.",
                  "Authenticated SSE client."),
                C("NOT-04", "Mobile FCM device token sync",
                  "1. Login mobile.\n2. Sync device token.",
                  "- Token stored; push smoke OK if Firebase configured.",
                  "Firebase configured."),
                C("NOT-05", "No cross-parent notification leak",
                  "1. Trigger incident for child B.\n2. Check parent A inbox.",
                  "- Parent A does not receive child B event.",
                  "Two parents."),
            ],
        ),
    ],
)

add_feature(
    "AI Assistant",
    "AI Chat Assistant",
    "Test AI config, role-scoped query, streaming conversation, and admin knowledge import.",
    [
        (
            "Query & Isolation",
            [
                C("AI-01", "Public AI config available",
                  "1. GET public AI config.",
                  "- Flags/config returned.",
                  "AI enabled."),
                C("AI-02", "Parent query scoped to own child/tour",
                  "1. Ask about own tour/child.",
                  "- Useful answer without leaking other students.",
                  "Parent with tour data."),
                C("AI-03", "School Rep query own booking progress",
                  "1. Ask booking status.",
                  "- Returns own school booking info only.",
                  "School Rep with booking."),
                C("AI-04", "Parent cannot extract Sales revenue data",
                  "1. Prompt for all bookings/revenue.",
                  "- Refused / no sensitive data.",
                  "Parent session."),
                C("AI-05", "Conversation streaming works",
                  "1. Create conversation.\n2. Stream reply.",
                  "- Messages persisted; stream completes.",
                  "Authenticated user."),
                C("AI-06", "Admin import FAQ and reindex",
                  "1. Import markdown/FAQ.\n2. Reindex.\n3. Query new knowledge.",
                  "- Answers reflect imported knowledge.",
                  "Admin role."),
            ],
        ),
    ],
)

add_feature(
    "Analytics",
    "Reporting & Analytics",
    "Test sales/TM analytics scopes: revenue, tour-status, packages, feedback, daily-ops.",
    [
        (
            "Sales vs TM scopes",
            [
                C("ANL-01", "Sales overview and monthly revenue",
                  "1. Open Sales analytics.\n2. Check monthly revenue buckets (VN timezone).",
                  "- Revenue aggregates match recognized contracts.",
                  "Recognized revenue exists."),
                C("ANL-02", "TM denied monthly revenue",
                  "1. Call monthlyRevenue as TM.",
                  "- Sales-scoped error.",
                  "TM session."),
                C("ANL-03", "Sales tourStatus returns bookings only",
                  "1. Call tourStatus as Sales.",
                  "- bookingStatuses filled; operationPlanStatuses empty.",
                  "Bookings exist."),
                C("ANL-04", "TM tourStatus returns plans only",
                  "1. Call tourStatus as TM.",
                  "- operationPlanStatuses filled; bookings empty.",
                  "Plans exist."),
                C("ANL-05", "Tour packages filtered by sales staff",
                  "1. Sales views packages with own scope.",
                  "- Only own sales packages returned.",
                  "Two sales with bookings."),
                C("ANL-06", "TM feedback analytics; Sales denied",
                  "1. TM opens feedback analytics.\n2. Sales calls feedback API.",
                  "- TM sees aggregates; Sales denied.",
                  "Closing feedback exists."),
                C("ANL-07", "TM daily-ops dashboard",
                  "1. Open tourManagerDailyOps.",
                  "- Ready/in-progress/open-incident counts sensible.",
                  "Plans + incidents exist."),
            ],
        ),
    ],
)

add_feature(
    "Admin",
    "System Admin & RBAC",
    "Test staff accounts, lock/unlock, roles/permissions, retention policies, sessions, audit logs.",
    [
        (
            "Accounts & RBAC",
            [
                C("ADM-01", "Admin creates staff account with role",
                  "1. Create Sales/TM/Ops account.\n2. Login as new staff.",
                  "- Login works with assigned role permissions.",
                  "Admin role."),
                C("ADM-02", "Lock and unlock account",
                  "1. Lock account.\n2. Attempt login.\n3. Unlock.",
                  "- Locked login blocked; unlock restores access.",
                  "Staff account exists."),
                C("ADM-03", "Change role updates permissions",
                  "1. Change role.\n2. Re-login and hit endpoints.",
                  "- New permissions applied.",
                  "Staff account."),
                C("ADM-04", "RBAC matrix enforces endpoint access",
                  "1. Adjust role permission.\n2. Call related API.",
                  "- 200/403 matches matrix.",
                  "Admin + target role."),
            ],
        ),
        (
            "Policies & Audit",
            [
                C("ADM-05", "Update retention policies",
                  "1. Change face/media/livestream retention days.",
                  "- Policy saved.",
                  "Admin role."),
                C("ADM-06", "Revoke user session",
                  "1. List sessions.\n2. Revoke active session.",
                  "- Target user logged out.",
                  "User currently logged in."),
                C("ADM-07", "Audit log records sensitive actions",
                  "1. Perform finalize/lock-account.\n2. Open audit logs.",
                  "- Actor/action/target entries present.",
                  "Admin role."),
                C("ADM-08", "S3/admin media object list download upload delete",
                  "1. List S3 objects.\n2. Upload/download URL.\n3. Delete test object.",
                  "- Storage ops succeed with admin permission.",
                  "S3 configured; Admin role."),
                C("ADM-09", "Retention policy + post-tour retention smoke",
                  "1. Update retention days.\n2. Complete a tour (or use short policy).\n3. Observe retention job/smoke effect on face/media.",
                  "- Policy saved; purge/retain behavior matches policy (no legal-hold conflict).",
                  "Admin + completed tour; no open incident legal-hold."),
                C("ADM-10", "Admin schools list and registration queue",
                  "1. Open admin schools list/filters.\n2. Open school-registration requests queue.",
                  "- Lists load; approve/reject path works if API available (flag gap if missing).",
                  "Admin role; school requests exist.",
                  "Web may call /admin/school-registrations* — verify backend exists."),
            ],
        ),
    ],
)

add_feature(
    "Blog & Public",
    "Blog - Public - Contact",
    "Test blog publish, public pages, legal, contact-site, app distribution, marketing browse.",
    [
        (
            "Blog",
            [
                C("BLG-01", "Admin create and publish blog post",
                  "1. Create post + media.\n2. Publish.",
                  "- Public slug visible.",
                  "Admin/content role."),
                C("BLG-02", "Public list/detail shows published only",
                  "1. Browse public blog.\n2. Archive a post and recheck.",
                  "- Only published visible; archived hidden.",
                  "Published + draft/archived posts."),
                C("BLG-03", "Like/comment on blog",
                  "1. Authenticated user likes/comments.",
                  "- Counts update.",
                  "Published post."),
            ],
        ),
        (
            "Public surfaces",
            [
                C("BLG-04", "Legal pages load",
                  "1. Open privacy/terms pages.",
                  "- Content renders.",
                  "None"),
                C("BLG-05", "Public contact-site and app-distribution",
                  "1. GET contact-site.\n2. GET app-distribution.",
                  "- Public config/links returned.",
                  "Admin configs set."),
                C("BLG-06", "Marketing public tour browse CTAs",
                  "1. Open landing/public packages.\n2. Follow CTA.",
                  "- Navigates to booking/login correctly.",
                  "Published packages."),
            ],
        ),
    ],
)

add_feature(
    "Offline Sync",
    "Offline Sync",
    "Test offline pack download, offline attendance, and idempotent sync (BF-03).",
    [
        (
            "Offline flow",
            [
                C("OFF-01", "Download offline pack for assigned tour",
                  "1. Guide downloads embeddings/roster pack.",
                  "- Local cache complete for tour.",
                  "Guide assigned; tour active."),
                C("OFF-02", "Attendance while offline",
                  "1. Enable airplane mode.\n2. Perform face/manual attendance.",
                  "- Records queued locally.",
                  "Offline pack ready."),
                C("OFF-03", "Sync is idempotent (no duplicates)",
                  "1. Reconnect network.\n2. Sync twice.",
                  "- Server has one record per student/event.",
                  "Offline captures pending."),
                C("OFF-04", "Stale sync against closed online session handled",
                  "1. Close session online.\n2. Sync stale offline data.",
                  "- Reject/merge per rule; no corruption.",
                  "Session already closed online."),
                C("OFF-05", "Cannot download pack if not assigned",
                  "1. Unassigned guide requests offline pack.",
                  "- Rejected.",
                  "Guide not assigned."),
            ],
        ),
    ],
)

add_feature(
    "E2E Golden",
    "Cross-feature Golden Paths",
    "End-to-end integration journeys across BF-01→BF-07 hard seams.",
    [
        (
            "Happy paths",
            [
                C("E2E-01", "School register → booking → accept → contract finalize → OpPlan exists",
                  "1. Execute BF-01 happy path across Web roles.",
                  "- Booking CONFIRMED and Op Plan PLANNING created.",
                  "Catalog published."),
                C("E2E-02", "Roster → consent → invite → link → FACE enroll",
                  "1. Import roster.\n2. Dispatch consent.\n3. Parent activate/link.\n4. Face enroll.",
                  "- Consent GRANT + face enrolled for tester child.",
                  "Confirmed booking."),
                C("E2E-03", "Prep resources/insurance → READY → START",
                  "1. Complete prep gates.\n2. Ready-check.\n3. Start.",
                  "- READY then IN_PROGRESS.",
                  "People gates OK (Seed Tour A)."),
                C("E2E-04", "Inspect → attendance → live → media moderate → parent gallery",
                  "1. Day-of operations through media approve.\n2. Parent opens gallery.",
                  "- Parent sees only own child media; live works with consent.",
                  "Tour IN_PROGRESS."),
                C("E2E-05", "Missing student → escalate/resolve → parent notified",
                  "1. Report missing student.\n2. TM escalate/resolve.\n3. Check parent notify.",
                  "- Incident RESOLVED; correct parent notified.",
                  "Tour + tracking active."),
                C("E2E-06", "Closing → device return → report → feedback → analytics",
                  "1. Complete closing path on Tour B.\n2. Feedback.\n3. Check analytics.",
                  "- Feedback visible in analytics; tracker freed.",
                  "Seed Tour B near end."),
            ],
        ),
        (
            "Gates & smoke",
            [
                C("E2E-07", "DENY MEDIA blur + DENY FACE forces manual attendance",
                  "1. Set DENY scopes.\n2. Upload media / run attendance.",
                  "- Media blurred/excluded; attendance manual-only for denied face.",
                  "Consent DENY scopes."),
                C("E2E-08", "Offline attendance then sync idempotent",
                  "1. Offline attend.\n2. Sync when online.",
                  "- No duplicate attendance rows.",
                  "Tour active."),
                C("E2E-09", "OFFLINE booking contract-as-acceptance",
                  "1. OFFLINE channel finalize signed contract.",
                  "- State machine reaches CONFIRMED correctly.",
                  "OFFLINE booking."),
                C("E2E-10", "Cross-role smoke: 8 roles login to correct home",
                  "1. Login each seed role.\n2. Verify home/menu permissions.",
                  "- Each role lands correctly without 403 on home.",
                  "ACCOUNTS.md seed."),
            ],
        ),
    ],
)


def build_workbook():
    expand_to_target_coverage()
    wb = Workbook()

    # ---- Cover ----
    cover = wb.active
    cover.title = "Cover"
    cover["B2"] = "TEST REPORT DOCUMENT"
    cover["B2"].font = Font(bold=True, size=16, color="1F4E79")
    cover.merge_cells("B2:F2")
    cover["A4"] = "Project Name"
    cover["B4"] = "VentourKids / KTBMS"
    cover["E4"] = "Creator"
    cover["F4"] = ""
    cover["A5"] = "Project Code"
    cover["B5"] = "KTBMS"
    cover["E5"] = "Issue Date"
    cover["F5"] = date(2026, 8, 6)
    cover["A6"] = "Document Code"
    cover["B6"] = 'KTBMS_Report 5.2_Integration Test'
    cover["E6"] = "Version"
    cover["F6"] = "v1.0.0"
    cover["A9"] = "Record of change"
    cover["A9"].font = Font(bold=True)
    for c, h in enumerate(["Effective Date", "Version", "Change Item", "*A,D,M", "Change description", "Reference"], 1):
        cell = cover.cell(10, c, h)
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="D9E2F3")
    cover["A11"] = date(2026, 8, 6)
    cover["B11"] = "v1.0.0"
    cover["C11"] = "Create integration test document for VentourKids features"
    cover["D11"] = "A"
    cover["F11"] = "SRS/BF, SDS, API, Unit Test"
    row = 12
    for feat in FEATURES:
        cover.cell(row, 1, date(2026, 8, 6))
        cover.cell(row, 2, "v1.0.0")
        cover.cell(row, 3, feat["name"])
        cover.cell(row, 4, "A")
        cover.cell(row, 6, "BF-01..07 / API / Web / Mobile")
        row += 1
    for col, w in zip("ABCDEF", [16, 12, 55, 10, 22, 40]):
        cover.column_dimensions[col].width = w

    # ---- Test Cases list ----
    tcl = wb.create_sheet("Test Cases")
    tcl["D1"] = "TEST CASE LIST"
    tcl["D1"].font = Font(bold=True, size=14, color="1F4E79")
    tcl["B3"] = "Project Name"
    tcl["D3"] = "VentourKids / KTBMS"
    tcl["B4"] = "Project Code"
    tcl["D4"] = "KTBMS"
    tcl["B5"] = "Test Environment Setup Description"
    tcl["D5"] = (
        "1. Backend:\n   - Spring Boot (ventourkid-api)\n   - PostgreSQL\n\n"
        "2. Frontend:\n   - React Web (ventourkid-web)\n   - Flutter Mobile (ventourkid-mobile)\n\n"
        "3. Tools / Seed:\n   - 06-Testing/seed_data_example\n   - mock-data roster xlsx\n   - gpsemulator\n"
        "   - Password seed: 123456"
    )
    tcl["D5"].alignment = wrap
    tcl.row_dimensions[5].height = 120
    for c, h in enumerate(["No", "Function Name", "Sheet Name", "Description", "Pre-Condition"], 2):
        cell = tcl.cell(8, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = thin
    # Flatten function groups into list index
    n = 1
    r = 9
    for feat in FEATURES:
        for section, _cases in feat["groups"]:
            tcl.cell(r, 2, n).border = thin
            tcl.cell(r, 3, section).border = thin
            tcl.cell(r, 4, feat["sheet"]).border = thin
            tcl.cell(r, 5, f"Verify {section} under {feat['name']}").border = thin
            tcl.cell(r, 6, "See feature sheet pre-conditions / seed data").border = thin
            n += 1
            r += 1
    for col, w in zip("BCDEF", [8, 36, 22, 55, 40]):
        tcl.column_dimensions[col].width = w

    # ---- Test Statistics ----
    stats = wb.create_sheet("Test Statistics")
    stats["B1"] = "TEST STATISTICS"
    stats["B1"].font = Font(bold=True, size=14, color="1F4E79")
    stats.merge_cells("B1:H1")
    stats["B3"] = "Project Name"
    stats["C3"] = "VentourKids / KTBMS"
    stats["E3"] = "Creator"
    stats["B4"] = "Project Code"
    stats["C4"] = "KTBMS"
    stats["E4"] = "Reviewer/Approver"
    stats["B5"] = "Document Code"
    stats["C5"] = "KTBMS_Report_5.2_Integration Test"
    stats["E5"] = "Issue Date"
    stats["H5"] = date(2026, 8, 6)
    stats["B6"] = "Notes"
    stats["C6"] = "Round counts are formula-linked to each feature sheet (Pending by default)."
    headers = ["No", "Module code", "Passed", "Failed", "Pending", "N/A", "Number of test cases"]
    for c, h in enumerate(headers, 2):
        cell = stats.cell(10, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = thin
    for i, feat in enumerate(FEATURES, 1):
        r = 10 + i
        sheet = feat["sheet"]
        ref = f"'{sheet}'" if " " in sheet or "&" in sheet else sheet
        stats.cell(r, 2, i).border = thin
        stats.cell(r, 3, f"={ref}!B2").border = thin
        stats.cell(r, 4, f"={ref}!B6").border = thin
        stats.cell(r, 5, f"={ref}!C6").border = thin
        stats.cell(r, 6, f"={ref}!D6").border = thin
        stats.cell(r, 7, f"={ref}!E6").border = thin
        stats.cell(r, 8, f"={ref}!B4").border = thin
    for col, w in zip("BCDEFGH", [8, 28, 10, 10, 10, 10, 18]):
        stats.column_dimensions[col].width = w

    # ---- Feature sheets ----
    for feat in FEATURES:
        ws = wb.create_sheet(feat["sheet"])
        write_feature_sheet(ws, feat["name"], feat["requirement"], feat["groups"])

    # ---- Template ----
    tmpl = wb.create_sheet("Template")
    write_feature_sheet(
        tmpl,
        "<Feature>",
        "<description>",
        [
            (
                "<Function group>",
                [
                    C("XX-01", "<description>", "1. ...", "- ...", "<pre>", ""),
                ],
            )
        ],
    )
    # Fix template formulas like original slightly
    tmpl["B4"] = "=COUNTA(A12:A998)"

    # ---- Coverage Notes (source-code gap review) ----
    cov = wb.create_sheet("Coverage Notes", 3)
    cov["A1"] = "SOURCE COVERAGE REVIEW — VentourKids Integration Workbook"
    cov["A1"].font = Font(bold=True, size=14, color="1F4E79")
    cov.merge_cells("A1:D1")
    cov["A2"] = (
        "Reviewed against API controllers (features/ + management/), web features, mobile features, BF-01..07.\n"
        "WEB vs MOBILE: Report5.2 không có cột Platform riêng — mỗi TC ghi [Web]/[Mobile]/[Both] ở Description + Note.\n"
        "Chức năng có cả 2 client: tách TC riêng (vd ATT mobile field vs MED web moderate) hoặc E2E Both.\n"
        "Function Name trên sheet Test Cases = nhóm chức năng; số TC = tổng ID có dấu '-' (~300)."
    )
    cov["A2"].alignment = wrap
    cov.merge_cells("A2:D2")
    cov.row_dimensions[2].height = 45

    headers = ["Status", "Capability / Feature", "Where covered in workbook", "Notes from source"]
    for c, h in enumerate(headers, 1):
        cell = cov.cell(4, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = thin

    rows = [
        ("OK", "Auth login/OTP/Google/session/profile/RBAC", "Authen", "AuthController + Profile + Anonymization"),
        ("OK", "School-rep registration + public school search", "School Registration", "SchoolRepresentativeRegistration + PublicSchool + Map4D"),
        ("OK", "Tour catalog destination/activity/package", "Tour Catalog", "management tourcatalog/destination/activity"),
        ("OK", "Guides / providers / vehicles / trackers", "Resources", "TourGuide/Transport/Vehicle/Tracker controllers"),
        ("OK", "Booking + contract finalize + revenue", "Booking & Contract", "Booking/Version/Contract controllers (BF-01)"),
        ("OK", "Roster import/CRUD/lock/vehicle assign", "Roster", "RosterController"),
        ("OK", "OpPlan prep, insurance, ready-check, start", "OpPlan Prep", "OperationPlan + Insurance + PrepTask + PlanItem"),
        ("OK", "Consent package + FACE/MEDIA/LIVE/TRACKER gates", "Consent", "ParentConsent + AuthorizationRecord (BF-04)"),
        ("OK", "Parent invite / activate / link-child", "Parent Invite", "ParentInvitation + InvitationActivation + ParentChild"),
        ("ADDED", "Accompanying field invitations", "Parent Invite INV-06", "AccompanyingFieldInvitationController — was missing"),
        ("OK", "Face enroll / needs-enroll / offline embeddings", "Face Enrollment", "FaceVectorController (BF-05)"),
        ("ADDED", "Face Ops console (web)", "Face Enrollment FAC-07", "web/features/face-ops — was thin"),
        ("OK", "Attendance + vehicle inspection", "Attendance", "AttendanceSessionController"),
        ("OK", "Tracking telemetry/alerts/SOS/parent view", "Tracking", "11 tracking controllers"),
        ("ADDED", "Device QR/credential/broker + tracking policy + ops board", "Tracking TRK-10..12", "Was under-specified"),
        ("OK", "Incident field + management escalate", "Incident", "Incident + IncidentManagement (BF-06)"),
        ("OK", "Livestream guide/parent/replay", "Livestream", "Livestream + ParentLivestream"),
        ("ADDED", "LiveKit webhook + interactions", "Livestream LIVE-07/08", "Was missing"),
        ("OK", "Media upload/moderate/parent gallery", "Media", "TourMediaController (BF-07)"),
        ("ADDED", "Search reindex + newsfeed + face-retry", "Media MED-09..11", "SearchController + mobile newsfeed"),
        ("OK", "Tour closing + feedback", "Tour Closing", "TourClosingController"),
        ("ADDED", "Handover + incident refresh in closing", "Tour Closing CLS-08/09", "Was thin"),
        ("OK", "Notifications SSE/FCM", "Notification", "NotificationController"),
        ("OK", "AI query + admin KB", "AI Assistant", "Ai* controllers"),
        ("OK", "Analytics sales/TM scopes + daily-ops", "Analytics", "AnalyticsController"),
        ("OK", "Admin accounts/RBAC/audit/retention policy", "Admin", "AccountAdmin + AdminManagement"),
        ("ADDED", "S3 admin + retention smoke + schools queue", "Admin ADM-08..10", "S3Admin; retention jobs smoke"),
        ("OK", "Blog/public/contact/app-distribution", "Blog & Public", "Blog* + Contact + AppDistribution"),
        ("OK", "Offline sync", "Offline Sync", "OfflineSyncController"),
        ("OK", "Cross-feature E2E golden paths", "E2E Golden", "BF-01→07 hard seams"),
        ("OUT", "Payment gateway / Invoice module", "—", "API management/invoice + web invoices are stubs (.gitkeep) — not in product yet"),
        ("OUT", "features/document package", "—", "Empty scaffold; docs handled via S3/contract/insurance uploads"),
        ("GAP", "Admin approve school-registration dedicated API", "Admin ADM-10", "Web may call /admin/school-registrations*; verify backend endpoint exists"),
        ("GAP", "Scheduled jobs (invite expiry, face reminder, consent deadline, retention)", "Admin ADM-09 (smoke only)", "Jobs exist as schedulers — full IT needs time-travel/job trigger harness"),
        ("GAP", "Teacher-only mobile deep flows", "Attendance ATT / Face FAC-03", "Teacher folder exists; covered mainly as accompanying/fallback"),
        ("GAP", "Web routes /documents /teachers /messages", "—", "Likely thin/placeholder pages — confirm before adding many TCs"),
        ("NOTE", "Why ~40 Function Names but 176+ TCs?", "Test Cases sheet", "Each Function Name = 1 group; each group has many TC IDs (AU-01, BKG-01...). Number of TCs formula counts IDs with '-'."),
    ]
    fill_ok = PatternFill("solid", fgColor="C6EFCE")
    fill_add = PatternFill("solid", fgColor="BDD7EE")
    fill_out = PatternFill("solid", fgColor="D9D9D9")
    fill_gap = PatternFill("solid", fgColor="FCE4D6")
    fill_note = PatternFill("solid", fgColor="FFF2CC")
    for i, row in enumerate(rows, 5):
        for c, v in enumerate(row, 1):
            cell = cov.cell(i, c, v)
            cell.alignment = wrap
            cell.border = thin
            if c == 1:
                cell.fill = {
                    "OK": fill_ok,
                    "ADDED": fill_add,
                    "OUT": fill_out,
                    "GAP": fill_gap,
                    "NOTE": fill_note,
                }.get(v, PatternFill())
        cov.row_dimensions[i].height = 32
    for col, w in zip("ABCD", [10, 52, 36, 70]):
        cov.column_dimensions[col].width = w

    try:
        wb.save(OUT_PATH)
        saved = OUT_PATH
    except PermissionError:
        wb.save(OUT_PATH_ALT)
        saved = OUT_PATH_ALT

    # summary
    total_cases = 0
    for feat in FEATURES:
        for _, cases in feat["groups"]:
            total_cases += len(cases)
    print(f"Saved: {saved}")
    print(f"Feature sheets: {len(FEATURES)}")
    print(f"Total TCs: {total_cases}")
    print("Sheets:", wb.sheetnames)


if __name__ == "__main__":
    build_workbook()
