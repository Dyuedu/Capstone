"""Generate Report6 Non-Functional Test Cases workbook (Report 5.2 / Report 6 columns)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "Report6_Non_Functional_Test_Cases.xlsx"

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
    "A": 16,
    "B": 42,
    "C": 52,
    "D": 46,
    "E": 32,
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
    "R": 40,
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


def C(id_, desc, procedure, expected, pre, note=""):
    return {
        "id": id_,
        "desc": desc,
        "procedure": procedure,
        "expected": expected,
        "pre": pre,
        "note": note,
    }


FEATURES: list[dict] = []


def add_feature(sheet: str, name: str, requirement: str, groups: list):
    FEATURES.append(
        {
            "sheet": sheet,
            "name": name,
            "requirement": requirement,
            "groups": groups,
        }
    )


def write_feature_sheet(ws, feature_name: str, requirement: str, groups: list[tuple[str, list[dict]]]):
    for col, w in COL_WIDTHS.items():
        ws.column_dimensions[col].width = w

    ws["A2"] = "Feature"
    ws["B2"] = feature_name
    ws["A3"] = "Test requirement"
    ws["B3"] = requirement
    ws["A4"] = "Number of TCs"
    ws["B4"] = '=COUNTIF(A12:A1008,"NFT-*")'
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

    dv = DataValidation(type="list", formula1='"Passed,Failed,Pending,N/A"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("F12:F996")
    dv.add("J12:J996")
    dv.add("N12:N996")

    row = 11
    for section, cases in groups:
        cell = ws.cell(row, 1, section)
        cell.font = section_font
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
                "Pending",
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
            ws.row_dimensions[row].height = 78
            row += 1


def define_cases():
    add_feature(
        "ENV-Smoke",
        "NFT-ENV Environment & Smoke",
        "API/Web stack healthy; one-time seed login; session and booking read before any load.",
        [
            (
                "Environment gate",
                [
                    C(
                        "NFT-ENV-01",
                        "API health UP on direct port 8080",
                        "1. curl http://localhost:8080/actuator/health\n2. Confirm JSON/status body.",
                        "HTTP 200. Body contains UP. Do not use localhost:18080/actuator/health.",
                        "ventourkid-api container healthy.",
                        "Nginx does not proxy /actuator. See NFT-TEST-SCENARIOS.md §3.",
                    ),
                    C(
                        "NFT-ENV-02",
                        "Prometheus scrape API metrics",
                        "1. curl http://localhost:8080/actuator/prometheus\n2. curl http://localhost:9090/-/healthy\n3. Check target ventourkid-api up==1.",
                        "Metrics include http_server_requests, hikaricp, jvm_memory. Prometheus healthy.",
                        "docker compose --profile monitoring up -d prometheus grafana",
                    ),
                    C(
                        "NFT-ENV-03",
                        "Nginx proxies /api only",
                        "1. curl -i http://localhost:18080/api/v1/auth/session\n2. curl -i http://localhost:18080/actuator/health",
                        "/api/ returns API JSON (401/403). /actuator/health via nginx may be web HTML — not a health check.",
                        "nginx up on 18080",
                    ),
                    C(
                        "NFT-ENV-04",
                        "Seed account login once",
                        "POST /api/v1/auth/login with identifier=admin.demo@seed.vn password=123456 deviceId=nft-smoke",
                        "HTTP 200 and data.accessToken present.",
                        "Seed from 06-Testing/seed_data_example/ACCOUNTS.md. Fallback admin@test.vn / 123456.",
                        "Do not use loadtest@ventourkids.local unless that user exists.",
                    ),
                    C(
                        "NFT-ENV-05",
                        "Auth smoke 5 VU x 1 minute",
                        ".\\06-Testing\\non-functional\\tools\\run-nft.ps1 -Suite smoke -BaseUrl http://localhost:18080",
                        "Login OK; GET /auth/session 200; http_req_failed < 1%. Stop NFT if this fails.",
                        "NFT-ENV-01 and NFT-ENV-04 passed.",
                    ),
                    C(
                        "NFT-ENV-06",
                        "Booking smoke read",
                        "Same smoke suite; GET /api/v1/bookings with token from setup().",
                        "HTTP 200 with data (empty list OK). 403 means wrong role — switch TEST_USER_IDENTIFIER.",
                        "Staff token (admin.demo or sales.seed).",
                    ),
                ],
            ),
        ],
    )

    add_feature(
        "Security",
        "NFT-SEC Security baseline",
        "JWT reject, login rate-limit, RBAC on admin, public API does not leak PII, optional ZAP.",
        [
            (
                "JWT and rate limit",
                [
                    C(
                        "NFT-SEC-01",
                        "Missing JWT rejected",
                        "GET http://localhost:18080/api/v1/auth/session with no Authorization header.",
                        "HTTP 401 or 403. No stack trace.",
                        "API up",
                        "jwt-security-test.sh",
                    ),
                    C(
                        "NFT-SEC-02",
                        "Malformed JWT rejected",
                        "GET session with Authorization: Bearer not.a.valid.jwt",
                        "HTTP 401 or 403. Body does not leak secrets.",
                        "API up",
                    ),
                    C(
                        "NFT-SEC-03",
                        "Valid JWT reads session",
                        "Login once, GET /auth/session with Bearer token.",
                        "HTTP 200 with data.",
                        "NFT-ENV-04",
                    ),
                    C(
                        "NFT-SEC-04",
                        "Bad-login rate limit",
                        "25 POST /auth/login with wrong password for same identifier (rate-limit-test.sh).",
                        "At least one HTTP 429.",
                        "AUTH_RATE_LIMIT_LOGIN enabled. Wait window before load tests on same user.",
                    ),
                ],
            ),
            (
                "Access control and scan",
                [
                    C(
                        "NFT-SEC-05",
                        "Parent cannot call admin API",
                        "Login parent.demo@seed.vn then GET /api/v1/admin/roles",
                        "HTTP 401 or 403.",
                        "Parent seed account",
                    ),
                    C(
                        "NFT-SEC-06",
                        "Public catalog has no PII",
                        "GET /api/v1/public/tour-packages?page=0&size=12",
                        "200/204. No parent email/phone, tokens, or secrets.",
                        "Public catalog data",
                    ),
                    C(
                        "NFT-SEC-07",
                        "Nginx security headers",
                        "curl -I http://localhost:18080/",
                        "X-Content-Type-Options and/or X-Frame-Options / Referrer-Policy present if configured. Missing header = Failed with note, do not block other cases.",
                        "nginx",
                    ),
                    C(
                        "NFT-SEC-08",
                        "OWASP ZAP baseline (optional)",
                        "TARGET=http://host.docker.internal:18080 ./06-Testing/non-functional/security/zap-scan.sh",
                        "No unaccepted High/Critical. Medium documented. N/A if image not pulled.",
                        "Docker + zap2docker-stable",
                    ),
                ],
            ),
        ],
    )

    add_feature(
        "Performance",
        "NFT-PERF Domain load",
        "Read-path load per domain. Login once in setup(); VUs only call APIs with token. SLA: failed < 1%, p95 per NFT-TEST-SCENARIOS.md §4.",
        [
            (
                "Core read paths",
                [
                    C(
                        "NFT-PERF-01",
                        "Auth session load (no login storm)",
                        "k6 run 06-Testing/non-functional/k6/auth/load.test.js\nMust GET /auth/session with setup() token. Do not POST /auth/login per VU.",
                        "p95 ≤ 400 ms; failed < 1%. 429 means script still logins per iteration — treat as script defect.",
                        "Token from setup()",
                    ),
                    C(
                        "NFT-PERF-02",
                        "Booking list load",
                        "k6 run 06-Testing/non-functional/k6/booking/load.test.js",
                        "p95 ≤ 700 ms; Full profile read throughput ≥ 200 req/s; failed < 1%.",
                        "Staff token",
                    ),
                    C(
                        "NFT-PERF-03",
                        "Catalog public + staff load",
                        "k6 run 06-Testing/non-functional/k6/catalog/load.test.js",
                        "Public 200/204; staff 200; p95 ≤ 500 ms.",
                        "Staff token",
                    ),
                    C(
                        "NFT-PERF-04",
                        "Operation plans load",
                        "k6 run 06-Testing/non-functional/k6/operations/load.test.js\nOptional OPERATION_PLAN_ID for ready-check/snapshot.",
                        "HTTP 200; p95 ≤ 500 ms.",
                        "TM/Admin token",
                    ),
                    C(
                        "NFT-PERF-05",
                        "Tracking operations load",
                        "k6 run 06-Testing/non-functional/k6/tracking/load.test.js",
                        "p95 ≤ 300 ms; failed < 1%.",
                        "Role allowed to list tracking operations",
                    ),
                    C(
                        "NFT-PERF-06",
                        "Attendance list load",
                        "k6 run 06-Testing/non-functional/k6/attendance/load.test.js\nGUIDE_USER_IDENTIFIER=guide1.seed@seed.vn",
                        "HTTP 200; p95 ≤ 500 ms.",
                        "Guide seed; optional ATTENDANCE_TOUR_ID",
                    ),
                    C(
                        "NFT-PERF-07",
                        "Media + search load",
                        "k6 run 06-Testing/non-functional/k6/media/load.test.js",
                        "200 or documented 403 by role; no sustained 5xx.",
                        "Token with media/search permission",
                    ),
                    C(
                        "NFT-PERF-08",
                        "Notification load",
                        "k6 run 06-Testing/non-functional/k6/notification/load.test.js",
                        "HTTP 200; p95 ≤ 500 ms.",
                        "Any authenticated seed user",
                    ),
                    C(
                        "NFT-PERF-09",
                        "AI public load",
                        "k6 run 06-Testing/non-functional/k6/ai/load.test.js",
                        "GET /ai/config 200/204. POST /ai/query 200/202/400/429/503 acceptable. No sustained 5xx.",
                        "AI enabled or controlled 503",
                    ),
                    C(
                        "NFT-PERF-10",
                        "Admin dashboard load",
                        "k6 run 06-Testing/non-functional/k6/admin/load.test.js\nLogin once in setup, not per VU.",
                        "HTTP 200 as admin; p95 ≤ 700 ms.",
                        "admin.demo@seed.vn",
                    ),
                ],
            ),
            (
                "Mixed load and soak",
                [
                    C(
                        "NFT-LOAD-01",
                        "Full-app mixed public + authenticated",
                        ".\\06-Testing\\non-functional\\tools\\run-nft.ps1 -Suite full -BaseUrl http://localhost:18080\nUses k6/full-app/load.test.js",
                        "Authenticated failed < 1%; read p95 ≤ 500 ms. Public may be 200/204/429/503.",
                        "NFT-ENV smoke passed",
                    ),
                    C(
                        "NFT-LOAD-02",
                        "Soak stability",
                        "k6 run 06-Testing/non-functional/k6/soak.test.js\nFull: 30 VU x 30 min. Report: 10 VU x 5 min. Watch heap + Hikari on Grafana.",
                        "failed < 1%; p95 ≤ 750 ms; heap does not keep rising after stop; Hikari pending < 5; no sustained 5xx.",
                        "Scrape metrics on :8080 not nginx",
                    ),
                    C(
                        "NFT-LOAD-03",
                        "Soak metrics URL is API direct",
                        "Confirm soak/stress prometheus scrape uses http://localhost:8080/actuator/prometheus",
                        "Soak does not fail because nginx returned HTML.",
                        "NFT-ENV-03",
                    ),
                ],
            ),
        ],
    )

    add_feature(
        "Scale-Reliability",
        "NFT-SCALE / NFT-REL",
        "Capacity (Hikari, Kafka burst, stress, spike) then chaos on Redis/Kafka/API only. Never stop Supabase Postgres.",
        [
            (
                "Scalability",
                [
                    C(
                        "NFT-SCALE-01",
                        "Hikari pool stress",
                        "k6 run 06-Testing/non-functional/scalability/db-pool-stress.test.js\nReuse token; ramp 25→150 VU.",
                        "failed < 5%; p95 < 2500 ms; hikaricp_connections_pending < 5 most of the time. Pending ≥ 5 = Fail.",
                        "Grafana Hikari panel",
                    ),
                    C(
                        "NFT-SCALE-02",
                        "Kafka / telemetry burst",
                        "k6 run 06-Testing/non-functional/scalability/kafka-burst.test.js",
                        "No mass 5xx; Kafka recovers after burst.",
                        "Kafka healthy",
                    ),
                    C(
                        "NFT-SCALE-03",
                        "Stress to breaking point",
                        "k6 run 06-Testing/non-functional/k6/auth/stress.test.js on session reads, not login storm.",
                        "Record VU when p95 > 2000 ms or failed > 1%. Local break under 150 VU is observation, not product fail by itself.",
                        "Token reuse",
                    ),
                    C(
                        "NFT-SCALE-04",
                        "Spike 5→500→5 VU",
                        "k6 run 06-Testing/non-functional/reliability/spike.test.js",
                        "During spike p95 < 3000 ms acceptable. After ramp-down: failed < 1%, health UP, no manual restart.",
                        "Smoke passed",
                    ),
                ],
            ),
            (
                "Reliability / chaos",
                [
                    C(
                        "NFT-REL-01",
                        "Redis down 60 seconds then recover",
                        "1. Session load.\n2. docker compose stop redis (60s).\n3. docker compose up -d redis",
                        "Session/login recovers without API restart. Rate-limit may reset — note it. Health UP within 2 minutes.",
                        "Redis used for session/limit. Do not stop Postgres.",
                    ),
                    C(
                        "NFT-REL-02",
                        "Kafka interruption during tracking load",
                        "1. Tracking load.\n2. docker compose stop kafka.\n3. Observe API + alerts.\n4. docker compose up -d kafka",
                        "API stays up; async/tracking recovers. Broker-down alert if rules exist.",
                        "Kafka + tracking",
                    ),
                    C(
                        "NFT-REL-03",
                        "Restart API during spike",
                        "1. Spike test.\n2. docker compose restart ventourkid-api\n3. Wait health on :8080",
                        "Health UP; /api/ through nginx recovers; no 5xx after 5 minutes.",
                        "REL playbook",
                    ),
                    C(
                        "NFT-REL-04",
                        "Recovery checklist complete",
                        "Walk 06-Testing/non-functional/reliability/recovery-checklist.md",
                        "All items checked or N/A with reason.",
                        "NFT-REL-01..03",
                    ),
                ],
            ),
        ],
    )

    add_feature(
        "Web-Mobile-WebRTC",
        "NFT-WEB / NFT-MOB / NFT-RTC",
        "Playwright web vitals, Flutter analyze/test/APK size, LiveKit join latency.",
        [
            (
                "Web performance",
                [
                    C(
                        "NFT-WEB-01",
                        "Public routes render",
                        ".\\06-Testing\\non-functional\\tools\\run-nft.ps1 -Suite web -WebUrl http://localhost:5173",
                        "HTTP < 400; non-empty body; screenshot per route.",
                        "Web running on WEB_URL",
                    ),
                    C(
                        "NFT-WEB-02",
                        "FCP and load event",
                        "Same Playwright run; read web-performance.json",
                        "FCP ≤ 2500 ms; load ≤ 5000 ms.",
                        "NFT-WEB-01",
                    ),
                    C(
                        "NFT-WEB-03",
                        "Transfer size",
                        "Same run; transferSizeBytes vs 5 MB (override WEB_PERF_TRANSFER_BYTES if needed).",
                        "≤ 5 MB or Failed with measured KB. Does not block security cases.",
                        "NFT-WEB-01",
                    ),
                    C(
                        "NFT-WEB-04",
                        "No blank /blog or /ai; correct slugs",
                        "If HTTP 0 or blank, set WEB_PERF_ROUTES to real slugs (/packages vs /tour-packages) and rerun.",
                        "No HTTP 0; no blank body.",
                        "Route list matches ventourkid-web",
                    ),
                ],
            ),
            (
                "Mobile",
                [
                    C(
                        "NFT-MOB-01",
                        "Flutter analyze",
                        "cd 05-Development/ventourkid-mobile && flutter analyze --no-fatal-infos",
                        "Exit 0. Analyzer errors = Failed. Infos/warnings in Note.",
                        "Flutter SDK",
                    ),
                    C(
                        "NFT-MOB-02",
                        "Flutter test with coverage",
                        "flutter test --coverage",
                        "Exit 0. Coverage log stored in report folder.",
                        "NFT-MOB-01 reasonably clean",
                    ),
                    C(
                        "NFT-MOB-03",
                        "Release APK size analysis",
                        "flutter build apk --release --analyze-size\nDo not use --debug --analyze-size.",
                        "Build succeeds; size compared to previous baseline.",
                        "Android SDK licenses",
                    ),
                    C(
                        "NFT-MOB-04",
                        "Device evidence",
                        "Follow mobile/mobile-nft-checklist.md: phone, tablet, low-memory; offline; push.",
                        "Screenshots + device/OS/role recorded.",
                        "Installable APK",
                    ),
                ],
            ),
            (
                "WebRTC",
                [
                    C(
                        "NFT-RTC-01",
                        "LiveKit join load",
                        "run-nft.ps1 -Suite webrtc\nor node 06-Testing/non-functional/webrtc/livekit-load-test.mjs --publishers 5 --subscribers 50",
                        "Join success ≥ 95%; p95 join ≤ 2000 ms.",
                        "LIVEKIT_* in .env",
                    ),
                ],
            ),
        ],
    )

    add_feature(
        "Observability-UX",
        "NFT-OBS / NFT-UX",
        "Prometheus/Grafana evidence during load; Flutter field UX checklist.",
        [
            (
                "Observability",
                [
                    C(
                        "NFT-OBS-01",
                        "Required metric families",
                        "Follow observability/metrics-verification.md against :8080",
                        "http_server_requests_seconds_*, jvm_memory_*, hikaricp_connections_*, process_cpu_usage present. Target ventourkid-api up==1.",
                        "NFT-ENV-02",
                    ),
                    C(
                        "NFT-OBS-02",
                        "Grafana dashboard has data",
                        "Import observability/grafana-dashboard.json; open during k6 load.",
                        "Panels for rate, latency, error, heap, Hikari show fresh data.",
                        "Grafana http://localhost:3000",
                    ),
                    C(
                        "NFT-OBS-03",
                        "4xx alert path",
                        "ATTEMPTS=60 rate-limit-test.sh then PromQL rate of 4xx.",
                        "4xx series increases; alert pending/firing if rule exists. N/A if no rule.",
                        "NFT-SEC-04",
                    ),
                    C(
                        "NFT-OBS-04",
                        "Target-down alert",
                        "docker compose stop ventourkid-api; wait one scrape; up{job=\"ventourkid-api\"}==0; start API again.",
                        "Down visible; after start up==1.",
                        "Monitoring profile",
                    ),
                    C(
                        "NFT-OBS-05",
                        "Logs and traces not in stack",
                        "Confirm Loki/Tempo not deployed.",
                        "N/A with explanation: metrics only (1 of 3 pillars). Not a product Fail for NFT v2.",
                        "—",
                    ),
                ],
            ),
            (
                "Usability",
                [
                    C(
                        "NFT-UX-01",
                        "Flutter field UX checklist",
                        "Complete usability/flutter-ux-checklist.md (nav, empty/loading, forms, 48dp, SOS ≤ 2 taps, offline mark).",
                        "All checklist items Passed or N/A.",
                        "Device + Guide/Parent role",
                    ),
                    C(
                        "NFT-UX-02",
                        "UX evidence",
                        "Screenshots phone + tablet; record role and OS.",
                        "Files stored under 07-Reports/non-functional/<run>/",
                        "NFT-UX-01",
                    ),
                ],
            ),
        ],
    )


def build_workbook():
    define_cases()
    wb = Workbook()

    cover = wb.active
    cover.title = "Cover"
    cover["B2"] = "TEST REPORT DOCUMENT"
    cover["B2"].font = Font(bold=True, size=16, color="1F4E79")
    cover.merge_cells("B2:F2")
    cover["B3"] = "Non-Functional Test Cases — VentourKids"
    cover["B3"].font = Font(bold=True, size=13, color="1F4E79")
    cover["A5"] = "Project Name"
    cover["B5"] = "VentourKids / KTBMS"
    cover["E5"] = "Issue Date"
    cover["F5"] = date(2026, 9, 19)
    cover["A6"] = "Project Code"
    cover["B6"] = "KTBMS"
    cover["E6"] = "Version"
    cover["F6"] = "v2.0.0"
    cover["A7"] = "Document Code"
    cover["B7"] = "KTBMS_Report6_Non-Functional Test"
    cover["A8"] = "Master scenario"
    cover["B8"] = "06-Testing/non-functional/NFT-TEST-SCENARIOS.md"
    cover["A10"] = "Record of change"
    cover["A10"].font = Font(bold=True)
    for c, h in enumerate(
        ["Effective Date", "Version", "Change Item", "*A,D,M", "Change description", "Reference"],
        1,
    ):
        cell = cover.cell(11, c, h)
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="D9E2F3")
    cover["A12"] = date(2026, 8, 11)
    cover["B12"] = "v1.0.0"
    cover["C12"] = "Initial NFT runbook + k6 suites"
    cover["D12"] = "A"
    cover["E12"] = "README / FULL-RUN-GUIDE / k6"
    cover["A13"] = date(2026, 9, 19)
    cover["B13"] = "v2.0.0"
    cover["C13"] = "Rewrite whole-system NFT scenarios for Report 6"
    cover["D13"] = "M"
    cover["E13"] = "Fix seed accounts, health URL, no login-storm, Report vs Full profiles"
    cover["F13"] = "NFT-TEST-SCENARIOS.md"
    for col, w in zip("ABCDEF", [16, 12, 62, 10, 55, 36]):
        cover.column_dimensions[col].width = w

    tcl = wb.create_sheet("Test Cases")
    tcl["D1"] = "TEST CASE LIST"
    tcl["D1"].font = Font(bold=True, size=14, color="1F4E79")
    tcl["B3"] = "Project Name"
    tcl["D3"] = "VentourKids / KTBMS"
    tcl["B4"] = "Project Code"
    tcl["D4"] = "KTBMS"
    tcl["B5"] = "Test Environment Setup Description"
    tcl["D5"] = (
        "1. Backend: Spring Boot ventourkid-api + Supabase Postgres (do not start/stop local Postgres)\n"
        "2. Infra: redis, kafka, elasticsearch, mqtt, nginx\n"
        "3. Frontend: ventourkid-web (5173 or 18080), ventourkid-mobile\n"
        "4. Monitoring: prometheus:9090, grafana:3000 (profile monitoring)\n"
        "5. Health: http://localhost:8080/actuator/health (NOT 18080/actuator)\n"
        "6. Seed: admin.demo@seed.vn / guide1.seed@seed.vn / 123456\n"
        "7. Tools: k6, Playwright, curl, Flutter, optional OWASP ZAP\n"
        "8. Runner: 06-Testing/non-functional/tools/run-nft.ps1"
    )
    tcl["D5"].alignment = wrap
    tcl.row_dimensions[5].height = 140
    for c, h in enumerate(["No", "Function Name", "Sheet Name", "Description", "Pre-Condition"], 2):
        cell = tcl.cell(8, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = thin
    n = 1
    r = 9
    for feat in FEATURES:
        for section, _cases in feat["groups"]:
            tcl.cell(r, 2, n).border = thin
            tcl.cell(r, 3, section).border = thin
            tcl.cell(r, 3).alignment = wrap
            tcl.cell(r, 4, feat["sheet"]).border = thin
            tcl.cell(r, 5, feat["requirement"]).border = thin
            tcl.cell(r, 5).alignment = wrap
            tcl.cell(r, 6, "See NFT-TEST-SCENARIOS.md §3–§6").border = thin
            tcl.cell(r, 6).alignment = wrap
            tcl.row_dimensions[r].height = 36
            n += 1
            r += 1
    tcl.column_dimensions["B"].width = 8
    tcl.column_dimensions["C"].width = 36
    tcl.column_dimensions["D"].width = 22
    tcl.column_dimensions["E"].width = 55
    tcl.column_dimensions["F"].width = 40

    sla = wb.create_sheet("SLA")
    sla["A1"] = "NFT SLA (sign-off)"
    sla["A1"].font = Font(bold=True, size=14, color="1F4E79")
    sla_headers = ["Metric", "Target", "Applies to", "Notes"]
    for c, h in enumerate(sla_headers, 1):
        cell = sla.cell(3, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = thin
    sla_rows = [
        ("p95 read", "≤ 500 ms", "PERF catalog/ops/attendance/notification", "k6 THRESHOLDS"),
        ("p95 auth session", "≤ 400 ms", "NFT-PERF-01", "Not login POST"),
        ("p95 booking", "≤ 700 ms", "NFT-PERF-02", ""),
        ("p95 tracking", "≤ 300 ms", "NFT-PERF-05", ""),
        ("p99 heavy", "≤ 1500 ms", "AI/search/soak", ""),
        ("HTTP failed", "< 1%", "All load except SEC-04", "429 on rate-limit test is pass"),
        ("Hikari pending", "< 5", "LOAD/SCALE/soak", "≥ 5 = Fail"),
        ("JVM heap", "< 85% and not rising after soak", "NFT-LOAD-02", ""),
        ("Web FCP", "≤ 2500 ms", "NFT-WEB-02", ""),
        ("Web load", "≤ 5000 ms", "NFT-WEB-02", ""),
        ("Web transfer", "≤ 5 MB", "NFT-WEB-03", "May override env"),
        ("WebRTC join p95", "≤ 2000 ms, success ≥ 95%", "NFT-RTC-01", ""),
    ]
    for i, rowv in enumerate(sla_rows, 4):
        for c, v in enumerate(rowv, 1):
            cell = sla.cell(i, c, v)
            cell.alignment = wrap
            cell.border = thin
    for col, w in zip("ABCD", [22, 36, 40, 28]):
        sla.column_dimensions[col].width = w

    used = {"Cover", "Test Cases", "SLA"}
    for feat in FEATURES:
        title = feat["sheet"][:31]
        if title in used:
            title = f"{title[:28]}-{len(used)}"
        used.add(title)
        ws = wb.create_sheet(title)
        write_feature_sheet(ws, feat["name"], feat["requirement"], feat["groups"])

    out = ROOT / "Report6_Non_Functional_Test_Cases.xlsx"
    wb.save(out)
    print(f"Wrote {out}")
    return out


if __name__ == "__main__":
    build_workbook()
