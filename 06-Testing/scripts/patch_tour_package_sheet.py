"""Split Tour Package CAT-08/09 into atomic TCs; renumber CAT-10+."""
from datetime import datetime

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

path = "06-Testing/Report6_Integration_Test_Cases.xlsx"
alt_path = "06-Testing/Report6_Integration_Test_Cases_tour_package.xlsx"
wb = load_workbook(path)
ws = wb["Tour Catalog Management"]

section_fill = PatternFill("solid", fgColor="D6EAF8")
section_font = Font(bold=True)
thin = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)
wrap = Alignment(wrap_text=True, vertical="top")
test_date = datetime(2026, 7, 4)
tester = "Tran Xuan Chien"

# Keep Destination + Activity rows (11-18), rewrite from Tour Package (row 19)
cases_from_tour_package = [
    ("Tour Package", None),
    (
        "CAT-07",
        "[Both] Create Tour Package with itinerary/images/tags",
        "1. Create package with media + itinerary + tags.\n2. Save.",
        "- Package stored with all components (DRAFT).",
        "Destination/activity ready.",
    ),
    (
        "CAT-08",
        "[Both] Publish Tour Package",
        "1. Open DRAFT package.\n"
        "2. Publish (PATCH /tour-packages/{id}/publish).\n"
        "3. Open staff detail + public detail.",
        "- Status = PUBLISHED.\n- Package visible on public list/detail.",
        "DRAFT package exists (CAT-07).",
    ),
    (
        "CAT-09",
        "[Both] Deactivate Tour Package",
        "1. Open PUBLISHED package.\n"
        "2. Deactivate (PATCH /tour-packages/{id}/deactivate).\n"
        "3. Check public detail + try create booking with this id.",
        "- Status = DEACTIVATED.\n"
        "- Hidden/404 on public.\n"
        "- Cannot be booked (PKG_TOURPACKAGE_NOT_FOUND).",
        "PUBLISHED package exists (CAT-08).",
    ),
    (
        "CAT-10",
        "[Both] Archive Tour Package",
        "1. Open DRAFT/PUBLISHED/DEACTIVATED package (lifecycle package).\n"
        "2. Archive (PATCH /tour-packages/{id}/archive).\n"
        "3. Confirm staff detail status; public detail.",
        "- Status = ARCHIVED (terminal).\n"
        "- Hidden/404 on public; cannot publish again.",
        "Non-archived package exists (prefer lifecycle package, not booking fixture).",
    ),
    (
        "CAT-11",
        "[Both] Public list shows published packages only",
        "1. As guest (no token), GET /api/v1/public/tour-packages.\n"
        "2. Confirm PUBLISHED package appears.\n"
        "3. Confirm DRAFT/DEACTIVATED/ARCHIVED ids do not appear.",
        "- Only PUBLISHED packages in public list.",
        "Mix of published and non-published packages.",
    ),
    (
        "CAT-12",
        "[Both] Public detail of published package",
        "1. As guest, GET /api/v1/public/tour-packages/{publishedId}.\n"
        "2. Check name/itinerary/basic content.",
        "- 200 OK; content matches published package.",
        "At least one PUBLISHED package.",
    ),
    (
        "CAT-13",
        "[Both] Public detail of draft/archived returns 404",
        "1. As guest, GET public detail with DRAFT package id.\n"
        "2. Optionally retry with ARCHIVED id.",
        "- 404 (no existence leak for non-published).",
        "DRAFT and/or ARCHIVED package ids known.",
    ),
    (
        "CAT-14",
        "[Both] Booking uses published package",
        "1. Login Sale or SchoolRep.\n"
        "2. Create booking selecting PUBLISHED package.\n"
        "3. Open booking detail.",
        "- 201 Created; booking.tourPackageId correct.",
        "Published package + school/sales actor.",
    ),
    ("Public browse extras", None),
    (
        "CAT-15",
        "[Web] Public tour package detail deep content",
        "1. Open public package detail.\n2. Check itinerary/images/tags.",
        "- Content matches published package.",
        "Published package with media.",
    ),
    (
        "CAT-16",
        "[Web] Deactivated package hidden from public immediately",
        "1. Deactivate package.\n2. Refresh public list/detail.",
        "- Hidden/404 on public.",
        "Was published.",
    ),
    (
        "CAT-17",
        "[Web] Sales analytics package filter still sees own inactive history",
        "1. View sales tourPackages analytics after deactivate.",
        "- Historical stats still attributable per scope rules.",
        "Sales bookings on package.",
    ),
]

# Clear from row 19 onward (Tour Package section start)
for r in range(19, ws.max_row + 5):
    for c in range(1, 19):
        cell = ws.cell(r, c)
        cell.value = None
        cell.fill = PatternFill()
        cell.font = Font()
        cell.border = Border()

row = 19
for item in cases_from_tour_package:
    if item[1] is None:
        section = item[0]
        for c in range(1, 19):
            cell = ws.cell(row, c, section if c == 1 else None)
            cell.fill = section_fill
            cell.border = thin
            if c == 1:
                cell.font = section_font
        ws.row_dimensions[row].height = 18
    else:
        tc_id, desc, proc, exp, pre = item
        platform = "Web" if desc.startswith("[Web]") else "Both"
        values = [
            tc_id,
            desc,
            proc,
            exp,
            pre,
            "Pending",
            None,
            test_date,
            tester,
            "N/A",
            None,
            None,
            None,
            "N/A",
            None,
            None,
            None,
            f"Platform: {platform}",
        ]
        for c, v in enumerate(values, 1):
            cell = ws.cell(row, c, v)
            cell.alignment = wrap
            cell.border = thin
        ws.row_dimensions[row].height = 75
    row += 1

try:
    wb.save(path)
    saved = path
except PermissionError:
    wb.save(alt_path)
    saved = alt_path
    print("WARNING: original xlsx locked; wrote", alt_path)

print("Saved", saved)
for r in range(19, row):
    print(r, ws.cell(r, 1).value, "|", ws.cell(r, 2).value)
