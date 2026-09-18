"""Split Tour Catalog Master data CRUD into clear Create/Update/List TCs."""
from copy import copy
from datetime import datetime

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

path = "06-Testing/Report6_Integration_Test_Cases.xlsx"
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

cases = [
    ("Destination", None),
    (
        "CAT-01",
        "[Both] Create Destination",
        "1. Login as staff with DESTINATION_MANAGE (TM/Admin).\n"
        "2. Create destination with name, contact, phone, email, address, price, lat/lng.\n"
        "3. Open detail by returned id.",
        "- 201 Created; status ACTIVE.\n- Detail matches submitted fields; id persisted.",
        "Staff role with DESTINATION_MANAGE.",
    ),
    (
        "CAT-02",
        "[Both] Update Destination",
        "1. Open an existing ACTIVE destination.\n"
        "2. Update name/contact/phone/email/address/price/coordinates.\n"
        "3. Save and reopen detail.",
        "- 200 OK; fields updated; id unchanged; status remains ACTIVE.",
        "Destination from CAT-01 exists.",
    ),
    (
        "CAT-03",
        "[Both] List Destinations",
        "1. Call/list destinations filtered by status=ACTIVE (page/size).\n"
        "2. Find destination updated in CAT-02.",
        "- List returns destination with updated name and correct id.",
        "At least one ACTIVE destination exists.",
    ),
    ("Activity", None),
    (
        "CAT-04",
        "[Both] Create Activity linked to Destination",
        "1. Login as staff with ACTIVITY_MANAGE.\n"
        "2. Create activity with name, detail, destinationId of an ACTIVE destination.\n"
        "3. Open activity detail.",
        "- 201 Created; status ACTIVE.\n"
        "- destinationId and destinationName match parent destination.",
        "ACTIVE destination exists (CAT-01/03).",
    ),
    (
        "CAT-05",
        "[Both] Update Activity",
        "1. Open activity from CAT-04.\n"
        "2. Update name/detail (keep same destinationId).\n"
        "3. Save and reopen detail.",
        "- 200 OK; fields updated; destination linkage unchanged.",
        "Activity from CAT-04 exists.",
    ),
    (
        "CAT-06",
        "[Both] List Activities by Destination (verify linkage)",
        "1. List activities under destinationId (GET destinations/{id}/activities).\n"
        "2. Confirm activity from CAT-04/05 appears.\n"
        "3. Optionally filter GET /activities?destinationId=...",
        "- Activity listed only under correct destinationId.\n"
        "- No orphan / wrong-destination linkage.",
        "Activity linked to ACTIVE destination.",
    ),
    ("Tour Package", None),
    (
        "CAT-07",
        "[Both] Create Tour Package with itinerary/images/tags",
        "1. Create package with media + itinerary + tags.\n2. Save.",
        "- Package stored with all components.",
        "Destination/activity ready.",
    ),
    (
        "CAT-08",
        "[Both] Publish / deactivate / archive package",
        "1. Publish package.\n2. Deactivate.\n3. Archive.",
        "- Only published packages appear on public list.\n- Inactive cannot be booked.",
        "Package exists.",
    ),
    (
        "CAT-09",
        "[Both] Public list/detail shows published only",
        "1. As guest, open public packages.\n2. Open detail of published.\n3. Try draft id.",
        "- Published visible.\n- Draft/archived hidden or 404.",
        "Mix of published/draft packages.",
    ),
    (
        "CAT-10",
        "[Both] Booking uses published package",
        "1. Create booking selecting published package.",
        "- booking.tourPackageId correct.",
        "Published package + school/sales actor.",
    ),
    ("Public browse extras", None),
    (
        "CAT-11",
        "[Web] Public tour package detail deep content",
        "1. Open public package detail.\n2. Check itinerary/images/tags.",
        "- Content matches published package.",
        "Published package with media.",
    ),
    (
        "CAT-12",
        "[Web] Deactivated package hidden from public immediately",
        "1. Deactivate package.\n2. Refresh public list/detail.",
        "- Hidden/404 on public.",
        "Was published.",
    ),
    (
        "CAT-13",
        "[Web] Sales analytics package filter still sees own inactive history",
        "1. View sales tourPackages analytics after deactivate.",
        "- Historical stats still attributable per scope rules.",
        "Sales bookings on package.",
    ),
]

for r in range(11, ws.max_row + 1):
    for c in range(1, 19):
        cell = ws.cell(r, c)
        cell.value = None
        cell.fill = PatternFill()
        cell.font = Font()
        cell.border = Border()

row = 11
for item in cases:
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

tcl = wb["Test Cases"]
master_row = None
for r in range(9, tcl.max_row + 1):
    if (
        tcl.cell(r, 3).value == "Master data"
        and tcl.cell(r, 4).value == "Tour Catalog Management"
    ):
        master_row = r
        break
if master_row is None:
    raise SystemExit("Master data row not found in Test Cases")

tcl.insert_rows(master_row + 1)
tcl.cell(master_row, 3).value = "Destination"
tcl.cell(master_row, 5).value = "Verify Destination under Tour Catalog Management"

for c in range(2, 6):
    src = tcl.cell(master_row, c)
    dst = tcl.cell(master_row + 1, c)
    if src.has_style:
        dst.font = copy(src.font)
        dst.border = copy(src.border)
        dst.fill = copy(src.fill)
        dst.alignment = copy(src.alignment)
        dst.number_format = src.number_format

tcl.cell(master_row + 1, 3).value = "Activity"
tcl.cell(master_row + 1, 4).value = "Tour Catalog Management"
tcl.cell(master_row + 1, 5).value = "Verify Activity under Tour Catalog Management"

n = tcl.cell(master_row, 2).value
for r in range(master_row, tcl.max_row + 1):
    if tcl.cell(r, 3).value:
        tcl.cell(r, 2).value = n
        n += 1

wb.save(path)
print("Saved", path)
print("Tour Catalog rows:")
for r in range(11, ws.max_row + 1):
    a, b = ws.cell(r, 1).value, ws.cell(r, 2).value
    if a:
        print(r, a, "|", b)
print("Test Cases catalog section:")
for r in range(master_row, master_row + 4):
    print(r, [tcl.cell(r, c).value for c in range(2, 6)])
