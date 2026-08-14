"""Fill Round 1 Test date (col H) on Report6 feature sheets from iteration tracking dates.
Only writes Test date — no other columns changed.
"""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook

REPORT = Path(
    r"D:\FPT\Summer 2026\SEP_490\su26-sep490_g70\06-Testing\Report6_Integration_Test_Cases.xlsx"
)

# Sheet tab (= Module code) -> Test date = Act_End-date khi code feature đó xong
# (test ngay sau khi implement — KHÔNG dùng ngày "Execute … tests" muộn hơn ở Iter 4).
SHEET_TEST_DATE: dict[str, date] = {
    # Iteration 1 (2026-06-22 → 2026-07-05): Auth, profile, admin, tour catalog
    "Authen Management": date(2026, 6, 28),  # Code Iteration 1: Foundation, Authentication and Profiles
    "School Registration": date(2026, 7, 2),  # admin operator verification UI
    "System Admin & RBAC": date(2026, 7, 2),
    "Tour Catalog Management": date(2026, 7, 4),  # tour detail UI
    # Iteration 2 (2026-07-06 → 2026-07-19): Booking, roster, attendance, ops
    "Booking & Contract Management": date(2026, 7, 12),  # Code Iteration 2 booking cluster end
    "Student Roster Management": date(2026, 7, 8),  # booking participant model
    "Parent Invite & Activation": date(2026, 7, 9),  # parent booking UI window
    "Consent & Authorization": date(2026, 7, 12),
    "Face Enrollment": date(2026, 7, 11),  # QR / attendance face path
    "Attendance & Vehicle Inspection": date(2026, 7, 17),  # attendance dashboard / record API
    "Operational Resources": date(2026, 7, 16),  # guide assignment / assigned tour
    "Operation Plan Prep & READY": date(2026, 7, 19),  # Tour Operations prep
    "Offline Sync": date(2026, 7, 19),  # with attendance/ops field path
    # Iteration 3 (2026-07-20 → 2026-07-26): GPS tracking
    "Tracking & Telemetry": date(2026, 7, 26),  # Code Iteration 3 GPS/LBS Tracking Integration
    # Iteration 4 (2026-07-27 → 2026-08-02): Incident, notification
    "Incident & Emergency": date(2026, 7, 29),  # incident report API/UI
    "Notifications": date(2026, 7, 30),  # notification hub / center UI
    "Cross-feature Golden Paths": date(2026, 8, 2),  # System Test Plan end Iter 4
    # Iteration 5 (2026-08-03 → 2026-08-16): media, polish
    "Tour Media": date(2026, 8, 6),  # Finalize activity feed and media upload
    "Livestream": date(2026, 8, 6),
    "Tour Closing & Feedback": date(2026, 8, 6),
    "Blog - Public - Contact": date(2026, 8, 6),
    "AI Chat Assistant": date(2026, 8, 8),
    "Reporting & Analytics": date(2026, 8, 8),
}

SKIP = {"Cover", "Test Cases", "Test Statistics", "Coverage Notes", "Template"}


def is_case_id(value) -> bool:
    if value is None:
        return False
    s = str(value).strip()
    return "-" in s and any(ch.isdigit() for ch in s)


def main() -> None:
    wb = load_workbook(REPORT)
    filled = 0
    sheets_done = []
    missing = []

    for name in wb.sheetnames:
        if name in SKIP:
            continue
        if name not in SHEET_TEST_DATE:
            missing.append(name)
            continue
        d = SHEET_TEST_DATE[name]
        ws = wb[name]
        n = 0
        for r in range(11, (ws.max_row or 10) + 1):
            if not is_case_id(ws.cell(r, 1).value):
                continue
            # Round 1 Test date = column H (8)
            ws.cell(r, 8).value = datetime(d.year, d.month, d.day)
            ws.cell(r, 8).number_format = "YYYY-MM-DD"
            n += 1
            filled += 1
        sheets_done.append((name, str(d), n))

    out = REPORT
    try:
        wb.save(out)
    except PermissionError:
        out = REPORT.with_name(REPORT.stem + "_dated.xlsx")
        wb.save(out)

    print(f"Saved: {out}")
    print(f"Filled Test date cells: {filled}")
    for name, d, n in sheets_done:
        print(f"  {name}: {d} ({n} cases)")
    if missing:
        print("Sheets without mapping:", missing)
    if out != REPORT:
        print("NOTE: original file locked — wrote dated copy. Close Excel and rename if needed.")


if __name__ == "__main__":
    main()
