"""Build Report6 Non-Functional Test Report from Report5_Test Report.xlsx."""

from __future__ import annotations

import sys
from copy import copy
from datetime import date
from pathlib import Path
from shutil import copy2

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nft_report_evidence import attach_all  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "Report5_Test Report.xlsx"
OUT = ROOT / "Report6_Non_Functional_Test_Report.xlsx"

TEST_DATE = date(2026, 9, 19)
TESTER = "G70"
EVIDENCE = "07-Reports/non-functional/20260919-221846/"
WRAP = Alignment(wrap_text=True, vertical="top")
SECTION_FILL = PatternFill("solid", fgColor="D6EAF8")
SECTION_FONT = Font(bold=True, size=11, color="1F4E79")
THIN = Border(
    left=Side(style="thin", color="BFBFBF"),
    right=Side(style="thin", color="BFBFBF"),
    top=Side(style="thin", color="BFBFBF"),
    bottom=Side(style="thin", color="BFBFBF"),
)


def C(id_, desc, procedure, expected, pre, result, note=""):
    return {
        "id": id_,
        "desc": desc,
        "procedure": procedure,
        "expected": expected,
        "pre": pre,
        "result": result,
        "note": note,
    }


FEATURES = [
    {
        "sheet": "ENV-Smoke",
        "name": "NFT-ENV Environment & Smoke",
        "requirement": "API/Web stack healthy; one-time seed login; session and booking read before any load. Gate for the rest of NFT.",
        "groups": [
            (
                "Environment gate",
                [
                    C("NFT-ENV-01", "API health UP on direct port 8080",
                      "1. curl http://localhost:8080/actuator/health\n2. Confirm JSON/status body.",
                      "HTTP 200. Body contains UP. Do not use localhost:18080/actuator/health.",
                      "ventourkid-api container healthy.",
                      "Passed", "GET :8080/actuator/health -> {\"status\":\"UP\"}. Ảnh nhúng dưới bảng."),
                    C("NFT-ENV-02", "Prometheus scrape API metrics",
                      "1. curl http://localhost:8080/actuator/prometheus\n2. curl http://localhost:9090/-/healthy\n3. Check target ventourkid-api up==1.",
                      "Metrics include http_server_requests, hikaricp, jvm_memory. Prometheus healthy.",
                      "docker compose --profile monitoring up -d prometheus grafana",
                      "Passed", "Prometheus 200; hikaricp/http_server_requests/jvm_memory; /-/healthy OK; up{job=ventourkid-api}=1. Ảnh Prometheus targets nhúng dưới bảng."),
                    C("NFT-ENV-03", "Nginx proxies /api only",
                      "1. curl -i http://localhost:18080/api/v1/auth/session\n2. curl -i http://localhost:18080/actuator/health",
                      "/api/ returns API JSON (401/403). /actuator/health via nginx may be web HTML — not a health check.",
                      "nginx up on 18080",
                      "N/A", "Local compose has no :18080 nginx. API mapped to :8080, web to :5173. Session without token on :8080 = 401."),
                    C("NFT-ENV-04", "Seed account login once",
                      "POST /api/v1/auth/login with identifier + password=123456 + deviceId=nft-smoke",
                      "HTTP 200 and data.accessToken present.",
                      "Seed ACCOUNTS.md or known local admin.",
                      "Passed", "admin.demo@seed.vn = 401. Fallback admin@test.vn / 123456 = 200 + accessToken. Card login nhúng dưới bảng."),
                    C("NFT-ENV-05", "Auth smoke 5 VU x 1 minute",
                      "k6 auth/smoke.test.js --vus 5 --duration 1m (Docker grafana/k6, BASE_URL=http://ventourkid-api:8080)",
                      "Login OK; GET /auth/session 200; http_req_failed < 1%. Stop NFT if this fails.",
                      "NFT-ENV-01 and NFT-ENV-04 passed.",
                      "Passed", "595 req, failed 0%, checks 100%, p95=14ms. Biểu đồ k6 nhúng sheet Performance."),
                    C("NFT-ENV-06", "Booking smoke read",
                      "k6 booking/smoke.test.js --vus 5 --duration 1m. GET /api/v1/bookings with setup() token.",
                      "HTTP 200 with data (empty list OK).",
                      "Staff token (admin@test.vn).",
                      "Passed", "292 req, failed 0%, checks 100%, p95=170ms."),
                ],
            ),
        ],
    },
    {
        "sheet": "Security",
        "name": "NFT-SEC Security baseline",
        "requirement": "JWT reject, login rate-limit, RBAC on admin, public API does not leak PII, optional ZAP.",
        "groups": [
            (
                "JWT and rate limit",
                [
                    C("NFT-SEC-01", "Missing JWT rejected",
                      "GET http://localhost:8080/api/v1/auth/session with no Authorization header.",
                      "HTTP 401 or 403. No stack trace.",
                      "API up",
                      "Passed", "HTTP 401 AUTH_UNAUTHORIZED. Ảnh card nhúng dưới bảng."),
                    C("NFT-SEC-02", "Malformed JWT rejected",
                      "GET session with Authorization: Bearer not.a.valid.jwt",
                      "HTTP 401 or 403. Body does not leak secrets.",
                      "API up",
                      "Passed", "HTTP 401 AUTH_UNAUTHORIZED. Ảnh card nhúng dưới bảng."),
                    C("NFT-SEC-03", "Valid JWT reads session",
                      "Login once, GET /auth/session with Bearer token.",
                      "HTTP 200 with data.",
                      "NFT-ENV-04",
                      "Passed", "HTTP 200 email=admin@test.vn roles=[ADMIN]. Ảnh card nhúng dưới bảng."),
                    C("NFT-SEC-04", "Bad-login rate limit",
                      "25 POST /auth/login with wrong password for identifier ratelimit.nft@test.vn",
                      "At least one HTTP 429.",
                      "AUTH_RATE_LIMIT_LOGIN enabled.",
                      "Passed", "10x401 then 15x429. Ảnh card nhúng dưới bảng."),
                ],
            ),
            (
                "Access control and scan",
                [
                    C("NFT-SEC-05", "Parent cannot call admin API",
                      "Login parent.demo@seed.vn then GET /api/v1/admin/roles",
                      "HTTP 401 or 403.",
                      "Parent seed account",
                      "N/A", "parent.demo@seed.vn not present on this database."),
                    C("NFT-SEC-06", "Public catalog has no PII",
                      "GET /api/v1/public/tour-packages?page=0&size=12",
                      "200/204. No parent email/phone, tokens, or secrets.",
                      "Public catalog data",
                      "Passed", "HTTP 200, pii email/phone/token = False. Ảnh card nhúng dưới bảng."),
                    C("NFT-SEC-07", "Nginx/web security headers",
                      "curl -I http://localhost:5173/",
                      "X-Content-Type-Options and/or X-Frame-Options / Referrer-Policy present.",
                      "Web nginx",
                      "Failed", "Chỉ có Server/Cache-Control. Thiếu X-Content-Type-Options, X-Frame-Options, Referrer-Policy. Ảnh card nhúng dưới bảng."),
                    C("NFT-SEC-08", "OWASP ZAP baseline (optional)",
                      "TARGET=http://host.docker.internal:5173 ./06-Testing/non-functional/security/zap-scan.sh",
                      "No unaccepted High/Critical. N/A if image not pulled.",
                      "Docker + zap2docker-stable",
                      "N/A", "ZAP image not pulled in this run."),
                ],
            ),
        ],
    },
    {
        "sheet": "Performance",
        "name": "NFT-PERF / NFT-LOAD Domain load",
        "requirement": "Read-path load per domain then mixed/soak. Login once in setup(). Report profile stages 30s:10, 1m:20, 30s:0. SLA: failed < 1%, p95 per NFT-TEST-SCENARIOS.md §4.",
        "groups": [
            (
                "Core read paths",
                [
                    C("NFT-PERF-01", "Auth session load (no login storm)",
                      "k6 k6/auth/load.test.js. GET /auth/session with setup() token.",
                      "p95 ≤ 400 ms; failed < 1%.",
                      "Token from setup()",
                      "Passed", "4415 req, failed 0%, p95=6.6ms. auth-load.log"),
                    C("NFT-PERF-02", "Booking list load",
                      "k6 k6/booking/load.test.js",
                      "p95 ≤ 700 ms; Full profile read throughput ≥ 200 req/s; failed < 1%.",
                      "Staff token",
                      "Failed", "Latency/error pass: 2830 req, failed 0%, p95=37ms. Throughput 23.5 req/s vs rate>=200 (Report 20 VU). Biểu đồ k6 nhúng dưới bảng."),
                    C("NFT-PERF-03", "Catalog public + staff load",
                      "k6 k6/catalog/load.test.js",
                      "Public 200/204; staff 200; p95 ≤ 500 ms.",
                      "Staff token",
                      "Failed", "Public OK. GET /destinations and /activities = 403 ACCESS_DENIED. failed~40%, p95=13ms. Ảnh 403 nhúng dưới bảng."),
                    C("NFT-PERF-04", "Operation plans load",
                      "k6 k6/operations/load.test.js",
                      "HTTP 200; p95 ≤ 500 ms.",
                      "TM/Admin token",
                      "Failed", "GET /operation-plans = 403 ACCESS_DENIED với admin@test.vn. failed~50%, p95=6ms. Ảnh nhúng dưới bảng."),
                    C("NFT-PERF-05", "Tracking operations load",
                      "k6 k6/tracking/load.test.js",
                      "p95 ≤ 300 ms; failed < 1%.",
                      "Role allowed to list tracking",
                      "Passed", "3772 req, failed 0%, p95=5.6ms."),
                    C("NFT-PERF-06", "Attendance list load",
                      "k6 k6/attendance/load.test.js with GUIDE_USER=admin@test.vn (guide seed missing)",
                      "HTTP 200; p95 ≤ 500 ms.",
                      "Guide or admin with ATTENDANCE_OPERATE",
                      "Passed", "7831 req, failed 0%, p95=5.5ms."),
                    C("NFT-PERF-07", "Media + search load",
                      "k6 k6/media/load.test.js",
                      "200 or documented 403 by role; no sustained 5xx.",
                      "Token with media/search permission",
                      "Failed", "review-queue 200; /search/media = 400 ES-003. failed~67%. Ảnh 400 nhúng dưới bảng."),
                    C("NFT-PERF-08", "Notification load",
                      "k6 k6/notification/load.test.js",
                      "HTTP 200; p95 ≤ 500 ms.",
                      "Any authenticated user",
                      "Passed", "5305 req, failed 0%, p95=6ms."),
                    C("NFT-PERF-09", "AI public load",
                      "k6 k6/ai/load.test.js",
                      "GET /ai/config 200/204. POST /ai/query 200/202/400/429/503 acceptable. No sustained 5xx.",
                      "AI enabled or controlled 503",
                      "Failed", "config 200; POST /ai/query 400 VALIDATION_FAILED. k6 http_req_failed=50%. Ảnh nhúng dưới bảng."),
                    C("NFT-PERF-10", "Admin dashboard load",
                      "k6 k6/admin/load.test.js. Login once in setup.",
                      "HTTP 200 as admin; p95 ≤ 700 ms.",
                      "admin@test.vn",
                      "Passed", "7786 req, failed 0%, p95=86ms."),
                ],
            ),
            (
                "Mixed load and soak",
                [
                    C("NFT-LOAD-01", "Full-app mixed public + authenticated",
                      "k6 k6/full-app/load.test.js Report stages",
                      "Authenticated failed < 1%; read p95 ≤ 500 ms.",
                      "NFT-ENV smoke passed",
                      "Failed", "21198 req, failed 9.09% (same 403/400 as catalog/ops/search), p95=30ms."),
                    C("NFT-LOAD-02", "Soak stability (Report profile)",
                      "k6 k6/soak.test.js --stage 1m:10 --stage 5m:10 --stage 30s:0",
                      "failed < 1%; p95 ≤ 750 ms; no sustained 5xx.",
                      "Scrape metrics on :8080",
                      "Passed", "10505 req, failed 0%, p95=34ms. soak.log"),
                    C("NFT-LOAD-03", "Soak metrics URL is API direct",
                      "Confirm soak prometheus scrape uses http://localhost:8080/actuator/prometheus (HEALTH_URL).",
                      "Soak does not fail because nginx returned HTML.",
                      "NFT-ENV-03",
                      "Passed", "HEALTH_URL=http://ventourkid-api:8080 inside Docker k6 network."),
                ],
            ),
        ],
    },
    {
        "sheet": "Scale-Reliability",
        "name": "NFT-SCALE / NFT-REL",
        "requirement": "Capacity (Hikari, Kafka burst, stress, spike) then chaos on Redis/Kafka/API only. Never stop Supabase Postgres.",
        "groups": [
            (
                "Scalability",
                [
                    C("NFT-SCALE-01", "Hikari pool stress (Report)",
                      "k6 scalability/db-pool-stress.test.js --stage 30s:15 --stage 1m:40 --stage 30s:0",
                      "failed < 5%; p95 < 2500 ms; hikaricp pending < 5 most of the time.",
                      "Grafana Hikari panel",
                      "Passed", "19107 req, failed 0%. db-pool-stress.log"),
                    C("NFT-SCALE-02", "Kafka / telemetry burst",
                      "k6 scalability/kafka-burst.test.js",
                      "API not mass-5xx; Kafka recovers after burst. 401 without device secret is predictable.",
                      "Kafka healthy; optional TRACKING_DEVICE_SECRET",
                      "Failed", "50248 req, http_req_failed 100% HTTP 401. Checks 'auth rejected predictably' 100%. No TRACKING_DEVICE_SECRET."),
                    C("NFT-SCALE-03", "Stress to breaking point",
                      "k6 k6/auth/stress.test.js on session reads --stage 30s:20 --stage 1m:50 --stage 30s:0",
                      "Record VU when p95 > 2000 ms or failed > 1%.",
                      "Token reuse",
                      "Passed", "20415 req, failed 0%. No breaking point at 50 VU."),
                    C("NFT-SCALE-04", "Spike (Report shortened)",
                      "k6 reliability/spike.test.js --stage 20s:5 --stage 30s:50 --stage 20s:5",
                      "During spike p95 < 3000 ms. After ramp-down failed < 1%, health UP.",
                      "Smoke passed",
                      "Passed", "10954 req, failed 0%, p95=5ms."),
                ],
            ),
            (
                "Reliability / chaos",
                [
                    C("NFT-REL-01", "Redis down 60 seconds then recover",
                      "1. Record health.\n2. docker compose stop redis (60s).\n3. docker compose start redis\n4. Login again.",
                      "Session/login recovers without API restart. Health UP within 2 minutes.",
                      "Redis used for session/limit. Do not stop Postgres.",
                      "Failed", "Redis stop: /actuator/health timeout. Sau start redis: health UP + login 200 trong ~5s. Ảnh card nhúng dưới bảng."),
                    C("NFT-REL-02", "Kafka interruption during tracking load",
                      "1. Tracking load.\n2. docker compose stop kafka.\n3. Observe API + alerts.\n4. docker compose up -d kafka",
                      "API stays up; async/tracking recovers.",
                      "Kafka + tracking",
                      "N/A", "Not run this round (keep stack up after REL-01)."),
                    C("NFT-REL-03", "Restart API during spike",
                      "1. Spike test.\n2. docker compose restart ventourkid-api\n3. Wait health on :8080",
                      "Health UP; API recovers; no 5xx after 5 minutes.",
                      "REL playbook",
                      "N/A", "Not run this round."),
                    C("NFT-REL-04", "Recovery checklist complete",
                      "Walk 06-Testing/non-functional/reliability/recovery-checklist.md",
                      "All items checked or N/A with reason.",
                      "NFT-REL-01..03",
                      "N/A", "Only REL-01 executed."),
                ],
            ),
        ],
    },
    {
        "sheet": "Web-Mobile-WebRTC",
        "name": "NFT-WEB / NFT-MOB / NFT-RTC",
        "requirement": "Playwright web vitals, Flutter analyze/test/APK size, LiveKit join latency.",
        "groups": [
            (
                "Web performance",
                [
                    C("NFT-WEB-01", "Public routes render",
                      "node web-performance.mjs --url http://localhost:5173\nWEB_PERF_ROUTES=/,/login,/tour-packages,/blog,/ai-assistant",
                      "HTTP < 400; non-empty body; screenshot per route.",
                      "Web running on :5173",
                      "Failed", "/login và /tour-packages 200+body. / và /ai-assistant blank innerText. /blog HTTP 0. Ảnh Playwright nhúng dưới bảng."),
                    C("NFT-WEB-02", "FCP and load event",
                      "Same Playwright run; read web-performance.json",
                      "FCP ≤ 2500 ms; load ≤ 5000 ms.",
                      "NFT-WEB-01",
                      "Passed", "load event 482–763 ms. FCP metric 0 (Playwright/Edge paint API)."),
                    C("NFT-WEB-03", "Transfer size",
                      "Same run; transferSizeBytes vs 5 MB.",
                      "≤ 5 MB.",
                      "NFT-WEB-01",
                      "Passed", "~4.18 MB (4275665 bytes) on rendered routes."),
                    C("NFT-WEB-04", "No blank /blog; correct slugs",
                      "If HTTP 0, inspect nginx Location header and rerun with real slugs.",
                      "No HTTP 0; no blank body.",
                      "Route list matches ventourkid-web",
                      "Failed", "/blog nginx 301 Location: http://localhost/blog/ mất port 5173 → ERR_CONNECTION_REFUSED. Ảnh lỗi nhúng dưới bảng."),
                ],
            ),
            (
                "Mobile",
                [
                    C("NFT-MOB-01", "Flutter analyze",
                      "cd 05-Development/ventourkid-mobile && flutter analyze --no-fatal-infos",
                      "Exit 0. Analyzer errors = Failed. Infos/warnings in Note.",
                      "Flutter SDK",
                      "Failed", "exit 1, 50 issues (info/deprecation in log). mobile-analyze.log"),
                    C("NFT-MOB-02", "Flutter test with coverage",
                      "flutter test --coverage",
                      "Exit 0. Coverage log stored in report folder.",
                      "NFT-MOB-01 reasonably clean",
                      "N/A", "Not run this round."),
                    C("NFT-MOB-03", "Release APK size analysis",
                      "flutter build apk --release --analyze-size",
                      "Build succeeds; size compared to previous baseline.",
                      "Android SDK licenses",
                      "N/A", "Not run this round."),
                    C("NFT-MOB-04", "Device evidence",
                      "Follow mobile/mobile-nft-checklist.md: phone, tablet, low-memory; offline; push.",
                      "Screenshots + device/OS/role recorded.",
                      "Installable APK",
                      "N/A", "Manual device evidence not captured."),
                ],
            ),
            (
                "WebRTC",
                [
                    C("NFT-RTC-01", "LiveKit join load",
                      "node 06-Testing/non-functional/webrtc/livekit-load-test.mjs --publishers 5 --subscribers 50",
                      "Join success ≥ 95%; p95 join ≤ 2000 ms.",
                      "LIVEKIT_* in .env",
                      "N/A", "Not run this round."),
                ],
            ),
        ],
    },
    {
        "sheet": "Observability-UX",
        "name": "NFT-OBS / NFT-UX",
        "requirement": "Prometheus/Grafana evidence during load; Flutter field UX checklist.",
        "groups": [
            (
                "Observability",
                [
                    C("NFT-OBS-01", "Required metric families",
                      "Follow observability/metrics-verification.md against :8080",
                      "http_server_requests_seconds_*, jvm_memory_*, hikaricp_connections_*, process_cpu_usage. Target ventourkid-api up==1.",
                      "NFT-ENV-02",
                      "Passed", "Families present. Prometheus query up{job=ventourkid-api}=1. Optional exporters (redis/node/cadvisor/es) down as expected."),
                    C("NFT-OBS-02", "Grafana health",
                      "GET http://localhost:3000/api/health during/after k6 load.",
                      "Grafana database ok; dashboard can show rate/latency/error/heap/Hikari.",
                      "Grafana :3000",
                      "Passed", "Grafana 10.4.2, database ok. Ảnh dashboard + /api/health nhúng dưới bảng."),
                    C("NFT-OBS-03", "4xx alert path",
                      "SEC-04 rate-limit then PromQL rate of 4xx.",
                      "4xx series increases; alert pending/firing if rule exists.",
                      "NFT-SEC-04",
                      "Passed", "429 burst observed. Alert rule firing not separately confirmed."),
                    C("NFT-OBS-04", "Target-down alert",
                      "docker compose stop ventourkid-api; wait one scrape; up==0; start API again.",
                      "Down visible; after start up==1.",
                      "Monitoring profile",
                      "N/A", "API not stopped this round (keep stack after REL-01)."),
                    C("NFT-OBS-05", "Logs and traces not in stack",
                      "Confirm Loki/Tempo not deployed.",
                      "N/A with explanation: metrics only (1 of 3 pillars).",
                      "—",
                      "N/A", "Metrics-only. Not a product Fail for NFT v2."),
                ],
            ),
            (
                "Usability",
                [
                    C("NFT-UX-01", "Flutter field UX checklist",
                      "Complete usability/flutter-ux-checklist.md (nav, empty/loading, forms, 48dp, SOS ≤ 2 taps, offline mark).",
                      "All checklist items Passed or N/A.",
                      "Device + Guide/Parent role",
                      "N/A", "Manual UX not executed."),
                    C("NFT-UX-02", "UX evidence",
                      "Screenshots phone + tablet; record role and OS.",
                      "Files stored under 07-Reports/non-functional/<run>/",
                      "NFT-UX-01",
                      "N/A", "No device screenshots this round."),
                ],
            ),
        ],
    },
]


def style_copy(src, dst):
    if src.has_style:
        dst.font = copy(src.font)
        dst.fill = copy(src.fill)
        dst.border = copy(src.border)
        dst.alignment = copy(src.alignment)
        dst.number_format = src.number_format


def clear_from(ws, start_row: int):
    for row in ws.iter_rows(min_row=start_row, max_row=max(ws.max_row, start_row), max_col=18):
        for cell in row:
            cell.value = None


def write_feature(ws, feature: dict, proto_case, proto_section):
    ws["B2"] = feature["name"]
    ws["B3"] = feature["requirement"]
    ws["B4"] = '=COUNTIF(A12:A1000,"NFT-*")'
    ws["B6"] = "=COUNTIF($F12:$F996,B5)"
    ws["C6"] = "=COUNTIF($F12:$F996,C5)"
    ws["D6"] = "=COUNTIF($F12:$F996,D5)"
    ws["E6"] = "=COUNTIF($F12:$F996,E5)"
    ws["B7"] = "=COUNTIF($I12:$I996,B5)"
    ws["C7"] = "=COUNTIF($I12:$I996,C5)"
    ws["D7"] = "=COUNTIF($I12:$I996,D5)"
    ws["E7"] = "=COUNTIF($I12:$I996,E5)"
    ws["B8"] = "=COUNTIF($L12:$L996,B5)"
    ws["C8"] = "=COUNTIF($L12:$L996,C5)"
    ws["D8"] = "=COUNTIF($L12:$L996,D5)"
    ws["E8"] = "=COUNTIF($L12:$L996,E5)"

    clear_from(ws, 11)
    row = 11
    for section, cases in feature["groups"]:
        cell = ws.cell(row, 1, section)
        style_copy(proto_section, cell)
        cell.font = SECTION_FONT
        cell.fill = SECTION_FILL
        for c in range(1, 16):
            ws.cell(row, c).fill = SECTION_FILL
            ws.cell(row, c).border = THIN
        ws.row_dimensions[row].height = 18
        row += 1
        for case in cases:
            values = [
                case["id"],
                case["desc"],
                case["procedure"],
                case["expected"],
                case["pre"],
                case["result"],
                TEST_DATE,
                TESTER,
                "N/A",
                None,
                None,
                "N/A",
                None,
                None,
                case["note"],
            ]
            for col, val in enumerate(values, 1):
                dst = ws.cell(row, col, val)
                style_copy(proto_case, dst)
                dst.alignment = WRAP
                dst.border = THIN
            ws.cell(row, 7).number_format = "YYYY-MM-DD"
            ws.row_dimensions[row].height = 78
            row += 1

    dv = DataValidation(type="list", formula1="$R$2:$R$5", allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"F12:F{row}")
    dv.add(f"I12:I{row}")
    dv.add(f"L12:L{row}")
    return row


def fill_cover(ws):
    ws["B4"] = "VentourKids / KTBMS"
    ws["B5"] = "KTBMS"
    ws["F4"] = "G70"
    ws["F5"] = TEST_DATE
    ws["B6"] = 'KTBMS_Report6_Non-Functional Test Report'
    ws["F6"] = "v2.0.0"
    ws["A11"] = TEST_DATE
    ws["B11"] = "v2.0.0"
    ws["C11"] = "Non-functional test report (process + Round 1 results)"
    ws["D11"] = "A"
    ws["E11"] = "Whole-system NFT: ENV, SEC, PERF/LOAD, SCALE, REL, WEB, MOB, OBS"
    ws["F11"] = "NFT-TEST-SCENARIOS.md; screenshots embedded in this workbook"


def add_process_sheet(wb):
    ws = wb.create_sheet("Test Process", 1)
    ws.sheet_view.showGridLines = False
    ws["B2"] = "TEST PROCESS — NON-FUNCTIONAL"
    ws["B2"].font = Font(bold=True, size=16, color="1F4E79")
    ws.merge_cells("B2:F2")
    rows = [
        (4, "Document", "KTBMS_Report6_Non-Functional Test Report v2.0.0"),
        (5, "Round", "Round 1 — Report profile (local), 2026-09-19"),
        (6, "Sign-off", "NOT signed off. Gate ENV+JWT pass. Remaining fails are 403/400, throughput-at-20VU, headers, web redirect — not API timeout."),
        (7, "Scope", "Whole system NFT: API, Web, Mobile analyze, observability. Out of scope: unit/integration/UAT, payment, Postgres chaos, ZAP/WebRTC/APK this round."),
        (8, "Environment", "Docker Compose local. API http://localhost:8080. Web http://localhost:5173. Redis, Kafka, Elasticsearch. Prometheus :9090, Grafana :3000. No nginx :18080. DB = Supabase via .env (do not stop Postgres)."),
        (9, "Account", "admin@test.vn / 123456 (ADMIN). Seed admin.demo@seed.vn / guide1.seed@seed.vn not on this DB."),
        (10, "Tools", "k6 via Docker grafana/k6:v2.2.0 on network su26-sep490_g70_default. curl, Playwright Chromium/Edge, Flutter analyze, Prometheus, Grafana."),
        (11, "Execution order", "1) NFT-ENV smoke (stop if fail)\n2) NFT-SEC JWT + rate-limit (dummy identifier, do not lock admin)\n3) NFT-PERF domain load\n4) NFT-LOAD mixed + soak\n5) NFT-SCALE pool/stress/spike\n6) NFT-REL Redis only\n7) NFT-WEB Playwright\n8) NFT-OBS metrics\n9) NFT-MOB analyze"),
        (12, "Load profile", "Report: --stage 30s:10, 1m:20, 30s:0. Soak: 1m:10, 5m:10, 30s:0. Full 50VU/30min soak not used on local."),
        (13, "SLA", "p95 read ≤ 500ms; auth session ≤ 400ms; booking ≤ 700ms; tracking ≤ 300ms; http_req_failed < 1% (except SEC-04 429); Hikari pending < 5; web load ≤ 5000ms; transfer ≤ 5MB."),
        (14, "Evidence", "Ảnh nhúng trong file (sheet Evidence-* và dưới mỗi bảng case). Không dùng hyperlink. Run folder chỉ là nguồn chụp: " + EVIDENCE),
        (15, "Pass criteria (sign-off)", "ENV-01, ENV-04, SEC-01, SEC-02 Passed. Core PERF-01/02/03/08 error < 1% and p95 within SLA. WEB-01 not blank/4xx-5xx. OBS-01 API target up. All Failed have notes."),
        (16, "This round vs criteria", "ENV-01/04 and SEC-01/02 Passed. PERF-03 failed (403). WEB-01 failed (blog redirect + blank SPA). Overall: cannot sign off."),
        (17, "Follow-up", "1. Official NFT account on this DB.\n2. Fix /destinations /activities /operation-plans 403.\n3. Media search query params; AI 400 vs k6 failed-rate.\n4. Booking rate>=200 only on Full profile.\n5. nginx /blog Location must keep Host:port.\n6. Security headers.\n7. Redis-down health timeout.\n8. Staging: Full soak, ZAP, WebRTC, Flutter test/APK."),
    ]
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 28
    ws.column_dimensions["C"].width = 110
    ws.merge_cells("C4:F4")
    for r, label, value in rows:
        ws.cell(r, 2, label).font = Font(bold=True)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=6)
        cell = ws.cell(r, 3, value)
        cell.alignment = WRAP
        ws.row_dimensions[r].height = 48 if r >= 11 else 32
    ws.row_dimensions[11].height = 90
    ws.row_dimensions[17].height = 110


def fill_test_cases(ws):
    ws["D3"] = "VentourKids / KTBMS"
    ws["D4"] = "KTBMS"
    ws["D5"] = (
        "1. Backend:\n"
        "   - Spring Boot ventourkid-api @ http://localhost:8080\n"
        "   - Supabase Postgres (do not stop); Redis, Kafka, Elasticsearch\n\n"
        "2. Frontend:\n"
        "   - ventourkid-web @ http://localhost:5173\n"
        "   - ventourkid-mobile (Flutter analyze only this round)\n\n"
        "3. Monitoring: Prometheus :9090, Grafana :3000\n"
        "4. Tools: Docker grafana/k6, curl, Playwright, Flutter\n"
        "5. Account: admin@test.vn / 123456\n"
        "6. Evidence: ảnh nhúng trong workbook (Evidence-ENV/SEC/PERF/WEB/OBS và dưới bảng case).\n"
        "7. Process: see sheet Test Process. Order ENV → SEC → PERF/LOAD → SCALE → REL → WEB → OBS"
    )
    ws["D5"].alignment = WRAP
    ws.row_dimensions[5].height = 160
    # clear sample function rows
    for r in range(9, 22):
        for c in range(2, 7):
            ws.cell(r, c).value = None
    n = 1
    r = 9
    for feat in FEATURES:
        for section, cases in feat["groups"]:
            ws.cell(r, 2, n)
            ws.cell(r, 3, section)
            ws.cell(r, 4, feat["sheet"])
            ws.cell(r, 5, f"{len(cases)} TCs — {feat['name']}")
            ws.cell(r, 6, "See Test Process + feature sheet pre-conditions. Stack up, admin@test.vn.")
            for c in range(2, 7):
                ws.cell(r, c).alignment = WRAP
                ws.cell(r, c).border = THIN
            ws.row_dimensions[r].height = 36
            n += 1
            r += 1


def fill_statistics(ws):
    ws["C3"] = "VentourKids / KTBMS"
    ws["C4"] = "KTBMS"
    ws["C5"] = "KTBMS_Report6_Non-Functional Test Report_v2.0.0"
    ws["H5"] = TEST_DATE
    ws["C6"] = (
        "Round 1 local Report-profile NFT. Modules: ENV-Smoke, Security, Performance, "
        "Scale-Reliability, Web-Mobile-WebRTC, Observability-UX. "
        "Counts are formula-linked to each feature sheet Round 1 (F)."
    )
    ws["C6"].alignment = WRAP
    ws.row_dimensions[6].height = 48
    # remove old 2-row feature formulas; write 6 modules starting row 11
    for r in range(11, 20):
        for c in range(2, 9):
            ws.cell(r, c).value = None
    for i, feat in enumerate(FEATURES, 1):
        r = 10 + i
        ref = f"'{feat['sheet']}'"
        ws.cell(r, 2, i)
        ws.cell(r, 3, f"={ref}!B2")
        ws.cell(r, 4, f"={ref}!B6")
        ws.cell(r, 5, f"={ref}!C6")
        ws.cell(r, 6, f"={ref}!D6")
        ws.cell(r, 7, f"={ref}!E6")
        ws.cell(r, 8, f"={ref}!B4")
        for c in range(2, 9):
            ws.cell(r, c).border = THIN
    last = 10 + len(FEATURES)
    sub = last + 2
    ws.cell(sub, 3, "Sub total")
    ws.cell(sub, 4, f"=SUM(D11:D{last})")
    ws.cell(sub, 5, f"=SUM(E11:E{last})")
    ws.cell(sub, 6, f"=SUM(F11:F{last})")
    ws.cell(sub, 7, f"=SUM(G11:G{last})")
    ws.cell(sub, 8, f"=SUM(H11:H{last})")
    for c in range(3, 9):
        ws.cell(sub, c).font = Font(bold=True)
        ws.cell(sub, c).border = THIN
    ws.cell(sub + 2, 3, "Test coverage")
    ws.cell(sub + 2, 5, f"=(D{sub}+E{sub})*100/(H{sub}-G{sub})")
    ws.cell(sub + 2, 6, "%")
    ws.cell(sub + 3, 3, "Test successful coverage")
    ws.cell(sub + 3, 5, f"=D{sub}*100/(H{sub}-G{sub})")
    ws.cell(sub + 3, 6, "%")


def build():
    wb = load_workbook(TEMPLATE)
    proto = wb["Feature 1"]
    proto_section = proto["A11"]
    proto_case = proto["A12"]

    fill_cover(wb["Cover"])
    add_process_sheet(wb)
    fill_test_cases(wb["Test Cases"])

    created = []
    last_rows = {}
    for feat in FEATURES:
        ws = wb.copy_worksheet(proto)
        ws.title = feat["sheet"]
        # drop copied validations then rewrite
        ws.data_validations.dataValidation = []
        last_rows[ws.title] = write_feature(ws, feat, proto_case, proto_section)
        created.append(ws.title)

    fill_statistics(wb["Test Statistics"])
    wb.remove(wb["Feature 1"])
    wb.remove(wb["Feature 2"])
    attach_all(wb, last_rows)

    # sheet order
    order = (
        ["Cover", "Test Process", "Test Cases", "Test Statistics"]
        + ["Evidence-ENV", "Evidence-SEC", "Evidence-PERF", "Evidence-WEB", "Evidence-OBS"]
        + [f["sheet"] for f in FEATURES]
    )
    for idx, name in enumerate(order):
        wb.move_sheet(name, offset=idx - wb.sheetnames.index(name))

    wb.save(OUT)
    copy2(OUT, ROOT.parent / "07-Reports" / "non-functional" / "20260919-221846" / OUT.name)
    print(f"Wrote {OUT}")
    print("Sheets:", wb.sheetnames)
    total = sum(len(cases) for f in FEATURES for _, cases in f["groups"])
    passed = sum(1 for f in FEATURES for _, cases in f["groups"] for c in cases if c["result"] == "Passed")
    failed = sum(1 for f in FEATURES for _, cases in f["groups"] for c in cases if c["result"] == "Failed")
    na = sum(1 for f in FEATURES for _, cases in f["groups"] for c in cases if c["result"] == "N/A")
    print(f"TCs={total} Passed={passed} Failed={failed} N/A={na}")


if __name__ == "__main__":
    build()
