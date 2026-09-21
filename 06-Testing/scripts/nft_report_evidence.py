"""Render evidence cards and embed screenshots into the NFT test report workbook."""

from __future__ import annotations

from pathlib import Path

from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "07-Reports" / "non-functional" / "20260919-221846"
SHOTS = RUN / "evidence-images"
CARDS = SHOTS / "cards"
PREP = SHOTS / "_xlsx"
FONT_UI = Path(r"C:\Windows\Fonts\segoeui.ttf")
FONT_BD = Path(r"C:\Windows\Fonts\segoeuib.ttf")
FONT_MONO = Path(r"C:\Windows\Fonts\consola.ttf")

NAVY = (31, 78, 121)
GREEN = (39, 174, 96)
RED = (192, 57, 43)
AMBER = (214, 137, 16)
GRAY = (52, 73, 94)
WHITE = (255, 255, 255)
BG = (248, 250, 252)
LINE = (220, 226, 232)

K6_ROWS = [
    ("auth-smoke", 595, 0, 14, 0),
    ("booking-smoke", 292, 0, 170, 0),
    ("auth-load", 4415, 0, 7, 0),
    ("booking-load", 2830, 0, 37, 99),
    ("catalog-load", 10731, 40, 13, 99),
    ("operations-load", 4437, 50, 6, 99),
    ("tracking-load", 3772, 0, 6, 0),
    ("attendance-load", 7831, 0, 6, 0),
    ("media-load", 6535, 67, 5, 99),
    ("notification-load", 5305, 0, 6, 0),
    ("ai-load", 2148, 50, 5, 99),
    ("admin-load", 7786, 0, 86, 0),
    ("full-app-load", 21198, 9, 30, 99),
    ("soak", 10505, 0, 34, 0),
    ("spike", 10954, 0, 5, 0),
    ("db-pool-stress", 19107, 0, None, 0),
    ("kafka-burst", 50248, 100, 1, 99),
    ("auth-stress", 20415, 0, None, 0),
]


def _font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default()


def crop_whitespace(im: Image.Image, pad: int = 18, max_h: int = 1100) -> Image.Image:
    im = im.convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((8, 8)))
    diff = ImageChops.difference(im, bg)
    bbox = diff.getbbox()
    if bbox:
        left, top, right, bottom = bbox
        left = max(0, left - pad)
        top = max(0, top - pad)
        right = min(im.width, right + pad)
        bottom = min(im.height, min(bottom + pad, top + max_h))
        im = im.crop((left, top, right, bottom))
    elif im.height > max_h:
        im = im.crop((0, 0, im.width, max_h))
    return im


def prepare_image(src: Path, dest: Path, max_w: int = 860, max_h: int = 520) -> tuple[int, int]:
    im = Image.open(src)
    if im.mode in ("RGBA", "P"):
        im = im.convert("RGB")
    im = crop_whitespace(im)
    im.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, "JPEG", quality=82, optimize=True)
    return im.size


def render_card(path: Path, title: str, body: str, result: str) -> Path:
    color = {"Passed": GREEN, "Failed": RED, "N/A": AMBER}.get(result, GRAY)
    title_font = _font(FONT_BD, 22)
    meta_font = _font(FONT_BD, 16)
    body_font = _font(FONT_MONO, 15)
    lines = []
    for raw in body.split("\n"):
        if len(raw) <= 92:
            lines.append(raw)
            continue
        while raw:
            lines.append(raw[:92])
            raw = raw[92:]
    width, height = 980, 92 + 22 * max(len(lines), 1) + 36
    im = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, width, 64), fill=NAVY)
    draw.rectangle((0, 0, 10, height), fill=color)
    draw.text((24, 18), title, font=title_font, fill=WHITE)
    badge = f"Round 1  {result}"
    bw = draw.textlength(badge, font=meta_font)
    draw.rounded_rectangle((width - bw - 48, 16, width - 20, 48), 8, fill=color)
    draw.text((width - bw - 34, 20), badge, font=meta_font, fill=WHITE)
    y = 82
    for line in lines:
        draw.text((28, y), line, font=body_font, fill=GRAY)
        y += 22
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "PNG")
    return path


def render_k6_charts() -> list[Path]:
    title_font = _font(FONT_BD, 22)
    label_font = _font(FONT_UI, 13)
    small = _font(FONT_UI, 12)
    rows = K6_ROWS
    left, row_h, bar_max = 210, 28, 620
    width = 980
    height = 70 + row_h * len(rows) + 36

    p95_vals = [r[3] or 0 for r in rows]
    p95_max = max(p95_vals) or 1
    im = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, width, 52), fill=NAVY)
    draw.text((24, 14), "NFT Round 1 — k6 p95 latency (ms)", font=title_font, fill=WHITE)
    y = 68
    for name, _n, failed, p95, _exit in rows:
        draw.text((16, y + 4), name, font=label_font, fill=GRAY)
        val = 0 if p95 is None else p95
        bw = max(4, int(bar_max * (val / p95_max)))
        color = GREEN if (p95 is not None and p95 <= 200 and failed < 1) else (AMBER if failed < 1 else RED)
        if p95 is None:
            color = GREEN if failed < 1 else RED
        draw.rectangle((left, y + 4, left + bw, y + 20), fill=color)
        label = "n/a in log" if p95 is None else f"{p95} ms"
        draw.text((left + bw + 8, y + 4), label, font=small, fill=GRAY)
        y += row_h
    p95_path = CARDS / "k6-p95.png"
    CARDS.mkdir(parents=True, exist_ok=True)
    im.save(p95_path)

    fail_max = max(r[2] for r in rows) or 1
    im = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, width, 52), fill=NAVY)
    draw.text((24, 14), "NFT Round 1 — k6 http_req_failed (%)", font=title_font, fill=WHITE)
    y = 68
    for name, n, failed, _p95, exit_code in rows:
        draw.text((16, y + 4), name, font=label_font, fill=GRAY)
        bw = max(4, int(bar_max * (failed / fail_max))) if failed else 4
        color = GREEN if failed < 1 else RED
        draw.rectangle((left, y + 4, left + bw, y + 20), fill=color)
        draw.text((left + bw + 8, y + 4), f"{failed}%   {n} req   exit {exit_code}", font=small, fill=GRAY)
        y += row_h
    fail_path = CARDS / "k6-failed.png"
    im.save(fail_path)
    return [p95_path, fail_path]


def render_summary_card() -> Path:
    path = CARDS / "round1-summary.png"
    im = Image.new("RGB", (980, 280), WHITE)
    draw = ImageDraw.Draw(im)
    title_font = _font(FONT_BD, 24)
    big = _font(FONT_BD, 36)
    small = _font(FONT_UI, 16)
    draw.rectangle((0, 0, 980, 64), fill=NAVY)
    draw.text((24, 16), "NFT Round 1 — 2026-09-19  |  Report profile  |  not signed off", font=title_font, fill=WHITE)
    boxes = [
        (40, "25", "Passed", GREEN),
        (270, "12", "Failed", RED),
        (500, "14", "N/A", AMBER),
        (730, "51", "Total TCs", NAVY),
    ]
    for x, num, label, color in boxes:
        draw.rounded_rectangle((x, 92, x + 200, 200), 12, outline=color, width=3)
        draw.text((x + 24, 108), num, font=big, fill=color)
        draw.text((x + 24, 160), label, font=small, fill=GRAY)
    draw.text((40, 224), "Fails: 403/400 endpoints, booking throughput@20VU, headers, /blog redirect, Redis-down health timeout — not API latency.", font=small, fill=GRAY)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    return path


def generate_cards() -> dict[str, Path]:
    CARDS.mkdir(parents=True, exist_ok=True)
    files = {
        "summary": render_summary_card(),
        "env-01": render_card(CARDS / "env-01-health.png", "NFT-ENV-01  GET /actuator/health", 'HTTP 200\n{"status": "UP"}\nChecked on http://localhost:8080 (not :18080).', "Passed"),
        "env-02": render_card(CARDS / "env-02-prom.png", "NFT-ENV-02  Prometheus", "GET :9090/-/healthy  ->  Prometheus Server is Healthy.\nTarget ventourkid-api up == 1\nFamilies: http_server_requests, hikaricp, jvm_memory", "Passed"),
        "env-04": render_card(CARDS / "env-04-login.png", "NFT-ENV-04  Login", "admin.demo@seed.vn  ->  HTTP 401 (not on this DB)\nadmin@test.vn / 123456  ->  HTTP 200 + accessToken\nToken redacted in this report.", "Passed"),
        "sec-01": render_card(CARDS / "sec-01-missing.png", "NFT-SEC-01  Missing JWT", 'GET /api/v1/auth/session  (no Authorization)\nHTTP 401\n{"code":"AUTH_UNAUTHORIZED","message":"Authentication is required"}', "Passed"),
        "sec-02": render_card(CARDS / "sec-02-malformed.png", "NFT-SEC-02  Malformed JWT", "Authorization: Bearer not.a.valid.jwt\nHTTP 401  AUTH_UNAUTHORIZED\nNo stack trace / secrets in body.", "Passed"),
        "sec-03": render_card(CARDS / "sec-03-session.png", "NFT-SEC-03  Valid session", "GET /api/v1/auth/session + Bearer (admin@test.vn)\nHTTP 200  email=admin@test.vn  roles=[ADMIN]\nPermissions list omitted.", "Passed"),
        "sec-04": render_card(CARDS / "sec-04-ratelimit.png", "NFT-SEC-04  Bad-login rate limit", "25 POST /auth/login wrong password\nidentifier=ratelimit.nft@test.vn\nHTTP codes: 10 x 401  then  15 x 429", "Passed"),
        "sec-06": render_card(CARDS / "sec-06-public.png", "NFT-SEC-06  Public catalog PII", "GET /api/v1/public/tour-packages?page=0&size=12\nHTTP 200   pii email/phone/token = False\nPackages: Hoang Thanh Thang Long, Bao tang LSQS,\nCon Son Kiep Bac, Lang Bac, Van Mieu...", "Passed"),
        "sec-07": render_card(CARDS / "sec-07-headers.png", "NFT-SEC-07  Security headers", "curl -I http://localhost:5173/\nHTTP/1.1 200 OK\nServer: nginx/1.31.6\nCache-Control: no-store, no-cache\nMISSING: X-Content-Type-Options, X-Frame-Options, Referrer-Policy", "Failed"),
        "perf-403": render_card(CARDS / "perf-403.png", "NFT-PERF-03/04  Staff 403", 'GET /api/v1/destinations        -> 403 ACCESS_DENIED\nGET /api/v1/activities         -> 403 ACCESS_DENIED\nGET /api/v1/operation-plans    -> 403 ACCESS_DENIED\nadmin@test.vn token. Latency p95 still < 20 ms.', "Failed"),
        "perf-400": render_card(CARDS / "perf-400.png", "NFT-PERF-07/09  400 responses", 'GET /search/media  -> 400 ES-003 "Student name or student ID is required"\nPOST /ai/query     -> 400 VALIDATION_FAILED\nk6 counts 4xx as http_req_failed.', "Failed"),
        "rel-01": render_card(CARDS / "rel-01.png", "NFT-REL-01  Redis stop 60s", "before: {status: UP}\nduring: /actuator/health TIMED OUT\nafter docker compose start redis (~5s):\n  health UP, login HTTP 200 (token redacted)", "Failed"),
        "web-metrics": render_card(CARDS / "web-metrics.png", "NFT-WEB-02/03  Playwright vitals", "/login load 519 ms   transfer ~4.18 MB\n/tour-packages load 482 ms   transfer ~4.18 MB\n/  load 763 ms but innerText blank (SPA)\n/blog HTTP 0  (301 dropped port 5173)", "Passed"),
    }
    p95, failed = render_k6_charts()
    files["k6-p95"] = p95
    files["k6-failed"] = failed
    return files


def _item(title: str, *candidates: Path) -> tuple[str, Path] | None:
    for path in candidates:
        if path and path.exists():
            return title, path
    return None


def evidence_groups(cards: dict[str, Path]) -> dict[str, list[tuple[str, Path]]]:
    orig = RUN
    live = SHOTS
    groups: dict[str, list[tuple[str, Path]]] = {
        "Cover-Process": [
            x for x in [
                _item("Round 1 scorecard", cards["summary"]),
            ] if x
        ],
        "ENV-Smoke": [
            x for x in [
                _item("NFT-ENV-01 API health UP", cards["env-01"], live / "env-api-health.png"),
                _item("NFT-ENV-01 browser: GET :8080/actuator/health", live / "env-api-health.png"),
                _item("NFT-ENV-02 Prometheus healthy + API target", cards["env-02"]),
                _item("NFT-ENV-02 Prometheus targets (ventourkid-api UP)", live / "obs-prometheus-targets.png"),
                _item("NFT-ENV-04 Login result", cards["env-04"]),
            ] if x
        ],
        "Security": [
            x for x in [
                _item("NFT-SEC-01 Missing JWT → 401", cards["sec-01"]),
                _item("NFT-SEC-02 Malformed JWT → 401", cards["sec-02"]),
                _item("NFT-SEC-03 Valid session → 200", cards["sec-03"]),
                _item("NFT-SEC-04 Rate limit 401 then 429", cards["sec-04"]),
                _item("NFT-SEC-06 Public catalog no PII", cards["sec-06"]),
                _item("NFT-SEC-07 Missing security headers", cards["sec-07"]),
            ] if x
        ],
        "Performance": [
            x for x in [
                _item("k6 p95 latency — all suites", cards["k6-p95"]),
                _item("k6 failed rate — all suites", cards["k6-failed"]),
                _item("NFT-PERF-03/04 destinations & operation-plans 403", cards["perf-403"]),
                _item("NFT-PERF-07/09 media search & AI query 400", cards["perf-400"]),
            ] if x
        ],
        "Scale-Reliability": [
            x for x in [
                _item("k6 failed rate (stress / spike / kafka / pool)", cards["k6-failed"]),
                _item("NFT-REL-01 Redis down then recover", cards["rel-01"]),
                _item("Grafana during/after run — API UP, error ratio 0%", live / "obs-grafana-dashboard.png"),
            ] if x
        ],
        "Web-Mobile-WebRTC": [
            x for x in [
                _item("NFT-WEB-01 Round 1 screenshot  /  (Playwright run)", orig / "web-performance--.png"),
                _item("NFT-WEB-01 Recapture  /login  (original run was blank grey)", live / "web-login.png"),
                _item("NFT-WEB-01 Round 1 screenshot  /tour-packages", orig / "web-performance--tour-packages.png"),
                _item("NFT-WEB-01/04 Round 1  /blog  ERR_CONNECTION_REFUSED", orig / "web-performance--blog.png"),
                _item("NFT-WEB-01 Recapture  /  after wait", live / "web-home.png"),
                _item("NFT-WEB-01 Recapture  /ai-assistant", live / "web-ai-assistant.png"),
                _item("NFT-WEB-02/03 load + transfer", cards["web-metrics"]),
            ] if x
        ],
        "Observability-UX": [
            x for x in [
                _item("NFT-OBS-01 PromQL up{job=ventourkid-api} = 1", live / "obs-prometheus-up-api.png"),
                _item("NFT-OBS-01 Prometheus up graph", live / "obs-prometheus-up-graph.png"),
                _item("NFT-OBS-01 Prometheus targets", live / "obs-prometheus-targets.png"),
                _item("NFT-OBS-02 Grafana /api/health database ok", live / "obs-grafana-api-health.png"),
                _item("NFT-OBS-02 Grafana login (service up)", live / "obs-grafana-login.png"),
                _item("NFT-OBS-02 Grafana dashboard VentourKids Lightweight Operations", live / "obs-grafana-dashboard.png"),
            ] if x
        ],
    }
    return groups


def embed_gallery(ws, items: list[tuple[str, Path]], start_row: int, heading: str) -> int:
    if not items:
        return start_row
    ws.cell(start_row, 1, heading)
    ws.cell(start_row, 1).font = Font(bold=True, size=14, color="1F4E79")
    ws.merge_cells(start_row=start_row, start_column=1, end_row=start_row, end_column=8)
    ws.row_dimensions[start_row].height = 22
    row = start_row + 2
    PREP.mkdir(parents=True, exist_ok=True)
    for i, (title, src) in enumerate(items, 1):
        ws.cell(row, 1, f"{i}. {title}")
        ws.cell(row, 1).font = Font(bold=True, size=11, color="1F4E79")
        ws.cell(row, 1).alignment = Alignment(wrap_text=True, vertical="center")
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=8)
        ws.row_dimensions[row].height = 20
        row += 1
        dest = PREP / f"{ws.title}_{src.stem}_{i}.jpg"
        width, height = prepare_image(src, dest)
        img = XLImage(str(dest))
        img.width = width
        img.height = height
        ws.add_image(img, f"A{row}")
        skip = max(10, int(height / 13) + 2)
        for r in range(row, row + skip):
            ws.row_dimensions[r].height = 15
        row += skip + 1
    return row


def add_evidence_sheet(wb, name: str, heading: str, items: list[tuple[str, Path]], index: int) -> None:
    ws = wb.create_sheet(name, index)
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 18
    for col in range(2, 10):
        ws.column_dimensions[get_column_letter(col)].width = 16
    ws["A1"] = heading
    ws["A1"].font = Font(bold=True, size=16, color="1F4E79")
    ws.merge_cells("A1:H1")
    ws["A2"] = "Ảnh nhúng trong file (không dùng hyperlink / đường dẫn)."
    ws["A2"].font = Font(italic=True, size=10, color="666666")
    ws.merge_cells("A2:H2")
    embed_gallery(ws, items, 4, "")


def attach_all(wb, last_rows: dict[str, int]) -> None:
    cards = generate_cards()
    groups = evidence_groups(cards)

    cover_items = groups["Cover-Process"]
    if "Cover" in wb.sheetnames and cover_items:
        embed_gallery(wb["Cover"], cover_items, 14, "ROUND 1 RESULT SNAPSHOT (embedded image)")
    if "Test Process" in wb.sheetnames:
        embed_gallery(
            wb["Test Process"],
            cover_items + groups["Observability-UX"][:1] + groups["Web-Mobile-WebRTC"][:1],
            19,
            "EVIDENCE SNAPSHOTS (embedded)",
        )

    for feat_sheet, key in [
        ("ENV-Smoke", "ENV-Smoke"),
        ("Security", "Security"),
        ("Performance", "Performance"),
        ("Scale-Reliability", "Scale-Reliability"),
        ("Web-Mobile-WebRTC", "Web-Mobile-WebRTC"),
        ("Observability-UX", "Observability-UX"),
    ]:
        if feat_sheet not in wb.sheetnames:
            continue
        start = last_rows.get(feat_sheet, 24) + 2
        ws = wb[feat_sheet]
        banner = ws.cell(start, 1, "ROUND 1 EVIDENCE — ẢNH NHÚNG (không phải link)")
        banner.font = Font(bold=True, size=12, color="FFFFFF")
        banner.fill = PatternFill("solid", fgColor="1F4E79")
        for c in range(1, 16):
            ws.cell(start, c).fill = PatternFill("solid", fgColor="1F4E79")
        embed_gallery(ws, groups[key], start + 1, "")

    # dedicated evidence sheets after Test Statistics
    stats_idx = wb.sheetnames.index("Test Statistics") + 1 if "Test Statistics" in wb.sheetnames else 4
    add_evidence_sheet(wb, "Evidence-ENV", "Evidence — Environment & smoke", groups["ENV-Smoke"], stats_idx)
    add_evidence_sheet(wb, "Evidence-SEC", "Evidence — Security", groups["Security"], stats_idx + 1)
    add_evidence_sheet(wb, "Evidence-PERF", "Evidence — Performance / load / k6", groups["Performance"], stats_idx + 2)
    add_evidence_sheet(wb, "Evidence-WEB", "Evidence — Web screenshots", groups["Web-Mobile-WebRTC"], stats_idx + 3)
    add_evidence_sheet(wb, "Evidence-OBS", "Evidence — Grafana / Prometheus", groups["Observability-UX"] + groups["Scale-Reliability"], stats_idx + 4)
