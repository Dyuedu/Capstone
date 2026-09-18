"""Assign Round 1 Tester evenly across 3 people by whole feature sheets."""

from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

REPORT = Path(
    r"D:\FPT\Summer 2026\SEP_490\su26-sep490_g70\06-Testing\Report6_Integration_Test_Cases.xlsx"
)

# 3 testers (even split by module load)
PERSON_1 = "Hoang Van Duy"
PERSON_2 = "Tran Xuan Chien"
PERSON_3 = "Phan Quang Giap"

# Balanced partition (~101 / ~106 / ~103) — whole sheets only
ASSIGNMENTS: dict[str, str] = {
    # Person 1 ~101
    "Booking & Contract Management": PERSON_1,
    "Tour Media": PERSON_1,
    "Cross-feature Golden Paths": PERSON_1,
    "System Admin & RBAC": PERSON_1,
    "Parent Invite & Activation": PERSON_1,
    "AI Chat Assistant": PERSON_1,
    "Operational Resources": PERSON_1,
    # Person 2 ~106
    "Authen Management": PERSON_2,
    "Attendance & Vehicle Inspection": PERSON_2,
    "Tour Closing & Feedback": PERSON_2,
    "Livestream": PERSON_2,
    "Face Enrollment": PERSON_2,
    "School Registration": PERSON_2,
    "Tour Catalog Management": PERSON_2,
    "Offline Sync": PERSON_2,
    # Person 3 ~103
    "Tracking & Telemetry": PERSON_3,
    "Operation Plan Prep & READY": PERSON_3,
    "Consent & Authorization": PERSON_3,
    "Incident & Emergency": PERSON_3,
    "Student Roster Management": PERSON_3,
    "Notifications": PERSON_3,
    "Reporting & Analytics": PERSON_3,
    "Blog - Public - Contact": PERSON_3,
}

SKIP = {"Cover", "Test Cases", "Test Statistics", "Coverage Notes", "Template"}


def is_case_id(value) -> bool:
    if value is None:
        return False
    s = str(value).strip()
    return "-" in s and any(ch.isdigit() for ch in s)


def main() -> None:
    wb = load_workbook(REPORT)
    counts = {PERSON_1: 0, PERSON_2: 0, PERSON_3: 0}
    per_sheet = []

    for name in wb.sheetnames:
        if name in SKIP:
            continue
        person = ASSIGNMENTS.get(name)
        if not person:
            print("UNASSIGNED sheet:", name)
            continue
        ws = wb[name]
        n = 0
        for r in range(11, (ws.max_row or 10) + 1):
            if not is_case_id(ws.cell(r, 1).value):
                continue
            # Round 1 Tester = column I (9)
            ws.cell(r, 9).value = person
            n += 1
            counts[person] += 1
        per_sheet.append((name, person, n))

    out = REPORT
    try:
        wb.save(out)
    except PermissionError:
        out = REPORT.with_name(REPORT.stem + "_testers.xlsx")
        wb.save(out)

    print(f"Saved: {out}")
    print("\nBy person:")
    for p, c in counts.items():
        print(f"  {p}: {c} TCs")
    print("\nBy sheet:")
    for name, person, n in per_sheet:
        print(f"  {n:3d} | {person} | {name}")


if __name__ == "__main__":
    main()
