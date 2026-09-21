"""Generate Report6 Non-Functional Test Cases — k6 local -> VPS."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
REPO = r"C:\Capstone2026\su26-sep490_g70"
API = "https://api.ventourkids.io.vn"
WEB = "http://103.118.29.216"
IP = "103.118.29.216"
ADMIN = "admin@test.vn"
PASS = "123456"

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
    "B": 44,
    "C": 78,
    "D": 48,
    "E": 36,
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
    "R": 42,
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

FEATURES: list[dict] = []


def C(id_, desc, procedure, expected, pre, note=""):
    return {
        "id": id_,
        "desc": desc,
        "procedure": procedure,
        "expected": expected,
        "pre": pre,
        "note": note,
    }


def add_feature(sheet: str, name: str, requirement: str, groups: list):
    FEATURES.append({"sheet": sheet, "name": name, "requirement": requirement, "groups": groups})


def k6_run(script: str, summary: str, extra: list[str] | None = None) -> str:
    extras = extra or []

    def flag(e: str) -> str:
        return f'-e "{e}"' if any(ch in e for ch in "&|<> \"{") else f"-e {e}"

    extra_part = (" " + " ".join(flag(e) for e in extras)) if extras else ""
    return (
        f"k6 run -e BASE_URL={API} -e TEST_USER_IDENTIFIER={ADMIN} "
        f"-e TEST_USER_PASSWORD={PASS} -e SKIP_ACTUATOR=1{extra_part} "
        f"--summary-export \"$out\\{summary}.json\" {script}"
    )


def proc_k6(script: str, summary: str, sla: list[str], extra: list[str] | None = None, extra_steps: str = "") -> str:
    sla_txt = "\n".join(f"   - {s}" for s in sla)
    extra_block = f"\n{extra_steps}\n" if extra_steps else "\n"
    return f"""Mục tiêu: chạy k6 trên máy local, gửi HTTP tới VPS {IP} qua {API}.

1. Mở PowerShell.
2. cd {REPO}
3. Gõ: k6 version
   Nếu báo không nhận lệnh: winget install k6 rồi đóng/mở lại PowerShell.
4. Tạo thư mục evidence:
   $out="07-Reports\\non-functional\\$(Get-Date -Format yyyyMMdd-HHmmss)"
   New-Item -ItemType Directory -Force -Path $out | Out-Null
5. Copy nguyên một dòng sau, dán vào PowerShell, Enter. Đợi chạy xong, không Ctrl+C:
   {k6_run(script, summary, extra)}
{extra_block}6. Đọc khối SUMMARY cuối terminal: checks, http_req_failed, http_req_duration avg / p(95) / p(99).
7. Mở file $out\\{summary}.json nếu cần số liệu chính xác.
8. Chụp màn hình SUMMARY. Ghi đường dẫn $out vào cột Evidence.
9. So sánh SLA:
{sla_txt}"""


def write_feature_sheet(ws, feature_name: str, requirement: str, groups: list[tuple[str, list[dict]]]):
    for col, w in COL_WIDTHS.items():
        ws.column_dimensions[col].width = w

    ws["A2"] = "Feature"
    ws["B2"] = feature_name
    ws["A3"] = "Test requirement"
    ws["B3"] = requirement
    ws["A4"] = "Number of TCs"
    ws["B4"] = '=COUNTIF(A12:A2008,"NFT-*")'
    ws["A5"] = "Testing Round"
    ws["B5"] = "Passed"
    ws["C5"] = "Failed"
    ws["D5"] = "Pending"
    ws["E5"] = "N/A"
    ws["A6"] = "Round 1"
    ws["B6"] = "=COUNTIF($F12:$F1996,B5)"
    ws["C6"] = "=COUNTIF($F12:$F1996,C5)"
    ws["D6"] = "=COUNTIF($F12:$F1996,D5)"
    ws["E6"] = "=COUNTIF($F12:$F1996,E5)"
    ws["A7"] = "Round 2"
    ws["B7"] = "=COUNTIF($J12:$J1996,B5)"
    ws["C7"] = "=COUNTIF($J12:$J1996,C5)"
    ws["D7"] = "=COUNTIF($J12:$J1996,D5)"
    ws["E7"] = "=COUNTIF($J12:$J1996,E5)"
    ws["A8"] = "Round 3"
    ws["B8"] = "=COUNTIF($N12:$N1996,B5)"
    ws["C8"] = "=COUNTIF($N12:$N1996,C5)"
    ws["D8"] = "=COUNTIF($N12:$N1996,D5)"
    ws["E8"] = "=COUNTIF($N12:$N1996,E5)"

    for r in range(2, 9):
        ws.cell(r, 1).font = meta_label_font
    ws["B3"].alignment = wrap
    ws.row_dimensions[3].height = 48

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
    dv.add("F12:F1996")
    dv.add("J12:J1996")
    dv.add("N12:N1996")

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
            ws.row_dimensions[row].height = 140
            row += 1


def define_cases():
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from nft_case_defs import populate

    populate(add_feature, C, proc_k6)


def write_cover(wb):
    cover = wb.active
    cover.title = "Cover"
    cover["B2"] = "TEST REPORT DOCUMENT"
    cover["B2"].font = Font(bold=True, size=16, color="1F4E79")
    cover.merge_cells("B2:F2")
    cover["B3"] = "Non-Functional Test Cases — VentourKids (k6 local → VPS)"
    cover["B3"].font = Font(bold=True, size=13, color="1F4E79")
    cover.merge_cells("B3:F3")
    cover["A5"] = "Project Name"
    cover["B5"] = "VentourKids / KTBMS"
    cover["E5"] = "Issue Date"
    cover["F5"] = date(2026, 9, 21)
    cover["A6"] = "Project Code"
    cover["B6"] = "KTBMS"
    cover["E6"] = "Version"
    cover["F6"] = "v3.1.0"
    cover["A7"] = "Document Code"
    cover["B7"] = "KTBMS_Report6_Non-Functional Test"
    cover["A8"] = "Tool"
    cover["B8"] = "k6 (chạy trên máy tester)"
    cover["A9"] = "Target VPS"
    cover["B9"] = f"{IP}  |  API={API}  |  Web app=https://ventourkids.io.vn  |  IP thuần={WEB} (NPM default)"
    cover.merge_cells("B9:F9")
    cover["A10"] = "Record of change"
    cover["A10"].font = Font(bold=True)
    for c, h in enumerate(
        ["Effective Date", "Version", "Change Item", "*A,D,M", "Change description", "Reference"],
        1,
    ):
        cell = cover.cell(11, c, h)
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="D9E2F3")
    rows = [
        (date(2026, 8, 11), "v1.0.0", "Initial NFT + k6", "A", "Local compose runbook", "README"),
        (date(2026, 9, 19), "v2.0.0", "Whole-system NFT Report 6", "M", "Seed, health URL, no login-storm", "NFT-TEST-SCENARIOS.md"),
        (
            date(2026, 9, 21),
            "v3.0.0",
            "Redesign 4 loại k6 trên VPS",
            "M",
            "Performance / Load / Stress / Security; procedure thủ công; BASE_URL HTTPS API host",
            "generate_nft_test_workbook.py",
        ),
        (
            date(2026, 9, 21),
            "v3.1.0",
            "Mở rộng TC theo endpoint",
            "A",
            "Tách PERF/LOAD/STRESS/SEC theo API P0/P1; endpoint.test.js + unauth matrix (~190 TC)",
            "nft_case_defs.py",
        ),
    ]
    for i, rowv in enumerate(rows, 12):
        cover.cell(i, 1, rowv[0])
        cover.cell(i, 2, rowv[1])
        cover.cell(i, 3, rowv[2])
        cover.cell(i, 4, rowv[3])
        cover.cell(i, 5, rowv[4])
        cover.cell(i, 6, rowv[5])
    for col, w in zip("ABCDEF", [16, 12, 42, 10, 70, 36]):
        cover.column_dimensions[col].width = w


def write_guide(wb):
    ws = wb.create_sheet("HuongDan", 1)
    ws["A1"] = "Hướng dẫn kiểm thử thủ công (k6 local → VPS)"
    ws["A1"].font = Font(bold=True, size=14, color="1F4E79")
    ws.merge_cells("A1:B1")
    ws["A3"] = (
        "Môi trường\n"
        f"- VPS IP: {IP}\n"
        f"- Web (IP :80, default NPM): {WEB}  → trang Congratulations, KHÔNG phải app\n"
        f"- Web app: https://ventourkids.io.vn\n"
        f"- API k6 bắt buộc: {API}  (DNS trỏ đúng IP trên)\n"
        f"- KHÔNG dùng http://{IP}/api/... — Nginx Proxy Manager trả HTML 404 nếu thiếu Host HTTPS.\n"
        "- Actuator / Prometheus KHÔNG public trên VPS → mọi script dùng SKIP_ACTUATOR=1.\n"
        f"- Tài khoản VPS đã xác nhận: {ADMIN} / {PASS} (ADMIN).\n"
        "- admin.demo@seed.vn, parent@test.vn, guide@test.vn: có thể 401 trên VPS này. "
        "Case RBAC/IDOR nhánh parent → N/A nếu login parent fail.\n"
        "\n"
        "Cài k6 (một lần)\n"
        "  winget install k6\n"
        "  k6 version\n"
        "\n"
        "Thứ tự bắt buộc\n"
        "  1) Sheet ENV (ENV-01 → ENV-05). Fail thì dừng.\n"
        "  2) Sheet Security (SEC-01, 03, 04 trước; SEC-02 rate-limit; rồi SEC-05/06).\n"
        "     Sau SEC-02 đợi 2–5 phút rồi mới PERF/LOAD (tránh 429).\n"
        "  3) Sheet Performance (baseline 5 VU × 1 phút / module).\n"
        "  4) Sheet Load (10→20 VU, soak 5 phút).\n"
        "  5) Sheet Stress (cuối cùng, báo team, tối đa ~80 VU).\n"
        "\n"
        "Chạy cả nhóm (tuỳ chọn, vẫn điền từng TC trên Excel)\n"
        f"  cd {REPO}\n"
        "  .\\06-Testing\\non-functional\\tools\\run-nft.ps1 -Suite smoke -BaseUrl https://api.ventourkids.io.vn\n"
        "  .\\06-Testing\\non-functional\\tools\\run-nft.ps1 -Suite security -BaseUrl https://api.ventourkids.io.vn\n"
        "  .\\06-Testing\\non-functional\\tools\\run-nft.ps1 -Suite perf -BaseUrl https://api.ventourkids.io.vn\n"
        "  .\\06-Testing\\non-functional\\tools\\run-nft.ps1 -Suite load -Profile report -BaseUrl https://api.ventourkids.io.vn\n"
        "  .\\06-Testing\\non-functional\\tools\\run-nft.ps1 -Suite stress -BaseUrl https://api.ventourkids.io.vn\n"
        "\n"
        "Cách đọc k6 SUMMARY\n"
        "- http_req_failed: tỷ lệ request k6 coi là fail (mặc định status ≥ 400). Bài SEC cố ý 401 — script dùng checks, không lấy failed làm pass/fail.\n"
        "- checks: assertion trong script. PERF/LOAD cần checks cao và failed < 1%.\n"
        "- p(95): 95% request nhanh hơn mức này.\n"
        "\n"
        "Điền Round 1\n"
        "- Passed / Failed / Pending / N/A (dropdown).\n"
        "- Evidence: thư mục 07-Reports/non-functional/<timestamp>/ + ảnh chụp SUMMARY.\n"
        "- Tester / Test date: ghi tên và ngày chạy.\n"
        "\n"
        "An toàn VPS\n"
        "- Không NFT_PROFILE=full (50 VU 17 phút / spike 500) trừ cửa bảo trì.\n"
        "- Không chạy 2 k6 song song.\n"
        "- Không stop Postgres/Redis trên VPS.\n"
        "- Rate-limit dùng identifier giả nft-ratelimit-notexist@test.vn.\n"
        "\n"
        "Số TC v3.1: ENV 10 + PERF 72 + LOAD 32 + STRESS 20 + SEC 60 = 194.\n"
        "Hầu hết PERF/LOAD/STRESS dùng 06-Testing/non-functional/k6/endpoint.test.js với -e PATH=...\n"
        "k6 p95 gồm RTT máy tester → VPS. Nếu catalog ~700ms do mạng, ghi số đo + note, không kết luận server chậm nếu ping đã ~200ms."
    )
    ws["A3"].alignment = wrap
    ws.row_dimensions[3].height = 460
    ws.column_dimensions["A"].width = 120
    ws.merge_cells("A3:B3")


def write_index(wb):
    tcl = wb.create_sheet("Test Cases")
    tcl["D1"] = "TEST CASE LIST"
    tcl["D1"].font = Font(bold=True, size=14, color="1F4E79")
    tcl["B3"] = "Project Name"
    tcl["D3"] = "VentourKids / KTBMS"
    tcl["B4"] = "Project Code"
    tcl["D4"] = "KTBMS"
    tcl["B5"] = "Test Environment Setup Description"
    tcl["D5"] = (
        f"1. Tester máy local cài k6; không cần Docker API local.\n"
        f"2. Target VPS {IP}. Web: {WEB}\n"
        f"3. k6 BASE_URL={API} (bắt buộc HTTPS + host name).\n"
        f"4. Login: {ADMIN} / {PASS}\n"
        f"5. SKIP_ACTUATOR=1 (actuator không public).\n"
        f"6. Thứ tự: ENV → Security → Performance → Load → Stress.\n"
        f"7. Evidence: 07-Reports/non-functional/<yyyyMMdd-HHmmss>/"
    )
    tcl["D5"].alignment = wrap
    tcl.row_dimensions[5].height = 130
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
            tcl.cell(r, 6, "Xem sheet HuongDan").border = thin
            tcl.row_dimensions[r].height = 40
            n += 1
            r += 1
    tcl.column_dimensions["B"].width = 8
    tcl.column_dimensions["C"].width = 42
    tcl.column_dimensions["D"].width = 16
    tcl.column_dimensions["E"].width = 70
    tcl.column_dimensions["F"].width = 28


def write_sla(wb):
    sla = wb.create_sheet("SLA")
    sla["A1"] = "NFT SLA — VPS profile report (sign-off)"
    sla["A1"].font = Font(bold=True, size=14, color="1F4E79")
    for c, h in enumerate(["Metric", "Target", "Applies to", "Notes"], 1):
        cell = sla.cell(3, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = thin
    sla_rows = [
        ("p95 read", "≤ 500 ms", "PERF/LOAD catalog, ops, attendance, notification", "5 VU baseline hoặc 20 VU report"),
        ("p95 auth session", "≤ 400 ms", "NFT-PERF-01, NFT-LOAD-01", "Không đo POST /login"),
        ("p95 booking", "≤ 700 ms", "NFT-PERF-02, NFT-LOAD-02", ""),
        ("p95 tracking", "≤ 300 ms", "NFT-PERF-05, NFT-LOAD-04", "Nới khi 403 đúng role"),
        ("p99 heavy", "≤ 1500 ms", "AI, media search, soak", ""),
        ("HTTP failed (load/perf)", "< 1%", "PERF, LOAD, soak authenticated", "401 cố ý ở SEC không tính"),
        ("HTTP failed (stress)", "< 5%", "STRESS-01..05", "Ghi breaking point nếu vượt"),
        ("Spike p95 in-burst", "< 3000 ms", "NFT-STRESS-06", "Sau hạ tải failed < 1%"),
        ("JWT reject", "401/403", "NFT-SEC-01", "Không stack trace"),
        ("Login rate-limit", "≥ 1 lần 429 / 25 attempts", "NFT-SEC-02", "Identifier giả"),
        ("Public PII", "Không email/SĐT phụ huynh, không token", "NFT-SEC-03", ""),
        ("Anonymous tracking", "401/403", "NFT-SEC-04", "P0 vị trí trẻ"),
        ("Parent vs admin", "401/403", "NFT-SEC-05", "N/A nếu không có user PARENT"),
        ("Roster IDOR", "401/403/404 cho parent/anonymous", "NFT-SEC-06", ""),
    ]
    for i, rowv in enumerate(sla_rows, 4):
        for c, v in enumerate(rowv, 1):
            cell = sla.cell(i, c, v)
            cell.alignment = wrap
            cell.border = thin
        sla.row_dimensions[i].height = 32
    for col, w in zip("ABCD", [26, 48, 42, 36]):
        sla.column_dimensions[col].width = w


def build_workbook():
    FEATURES.clear()
    define_cases()
    wb = Workbook()
    write_cover(wb)
    write_guide(wb)
    write_index(wb)
    write_sla(wb)

    used = {"Cover", "HuongDan", "Test Cases", "SLA"}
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
