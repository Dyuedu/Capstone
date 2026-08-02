"""Generate 80-student roster matching 02-Requirement/roster.xlsx (unified sheet)."""

from __future__ import annotations

from collections import Counter
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "02-Requirement" / "roster-80-students.xlsx"

# Form: 02-Requirement/roster.xlsx
SHEET_NAME = "Danh sach hoc sinh"
HEADERS = [
    "TT",
    "Họ và tên HS",
    "Ngày sinh",
    "Lớp",
    "Mã định danh",
    "Tên phụ huynh",
    "SĐT phụ huynh",
    "Lưu ý đặc biệt",
    "Số xe",
    "Loại Xe",
]

HO = [
    "Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng",
    "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý", "Đinh", "Trịnh", "Đoàn", "Mai",
]
DEM_M = ["Văn", "Hữu", "Đức", "Minh", "Quốc", "Thanh", "Công", "Tuấn", "Anh", "Hoài"]
DEM_F = ["Thị", "Ngọc", "Thu", "Kim", "Hồng", "Thanh", "Mai", "Lan", "Bích", "Tú"]
TEN_M = [
    "An", "Bình", "Cường", "Dũng", "Đạt", "Hùng", "Khoa", "Long", "Nam", "Phúc",
    "Quang", "Sơn", "Thành", "Việt", "Hải", "Khôi", "Lâm", "Phong", "Tài", "Uy",
]
TEN_F = [
    "Anh", "Chi", "Dung", "Hà", "Hương", "Lan", "Linh", "Mai", "Nga", "Ngọc",
    "Oanh", "Phương", "Quỳnh", "Trang", "Uyên", "Vy", "Yến", "Thảo", "My", "Nhi",
]
PARENT_TEN_M = ["Hùng", "Sơn", "Nam", "Dũng", "Hải", "Tuấn", "Phong", "Khang", "Bảo", "Thắng"]
PARENT_TEN_F = ["Hoa", "Lan", "Hương", "Mai", "Linh", "Nga", "Trang", "Thảo", "Vy", "Yến"]

NOTES = [
    None,
    None,
    None,
    None,
    None,
    None,
    "Dị ứng hải sản nhẹ",
    "Dị ứng đậu phộng",
    "Không ăn đồ cay",
    "Hen suyễn nhẹ — mang ống hít",
    "Dị ứng sữa bò",
    "Chế độ ăn chay",
    "Cận thị — mang kính",
    "Dễ say xe",
]

# 4 lớp × 20 HS = 80; mỗi lớp 1 xe (đúng style "Xe Số 01")
CLASSES = ["5A", "5B", "5C", "6A"]
CLASS_VEHICLE = {
    "5A": ("Xe Số 01", "Xe 45 chỗ"),
    "5B": ("Xe Số 02", "Xe 45 chỗ"),
    "5C": ("Xe Số 03", "Xe 29 chỗ"),
    "6A": ("Xe Số 04", "Xe 29 chỗ"),
}


def make_name(gender: str, i: int, used: set[str]) -> str:
    for offset in range(200):
        n = i + offset
        ho = HO[n % len(HO)]
        if gender == "Nam":
            if n % 3 == 0:
                name = f"{ho} {DEM_M[n % len(DEM_M)]} {TEN_M[(n * 5) % len(TEN_M)]}"
            elif n % 3 == 1:
                name = f"{ho} {TEN_M[(n * 7) % len(TEN_M)]}"
            else:
                name = f"{ho} {DEM_M[(n + 1) % len(DEM_M)]} {TEN_M[(n * 3) % len(TEN_M)]}"
        else:
            if n % 3 == 0:
                name = f"{ho} {DEM_F[n % len(DEM_F)]} {TEN_F[(n * 5) % len(TEN_F)]}"
            elif n % 3 == 1:
                name = f"{ho} {TEN_F[(n * 7) % len(TEN_F)]}"
            else:
                name = f"{ho} {DEM_F[(n + 2) % len(DEM_F)]} {TEN_F[(n * 3) % len(TEN_F)]}"
        if name not in used:
            used.add(name)
            return name
    fallback = f"{HO[i % len(HO)]} Test {i:03d}"
    used.add(fallback)
    return fallback


def parent_name(i: int) -> str:
    ho = HO[(i + 2) % len(HO)]
    if i % 2 == 0:
        return f"{ho} Thị {PARENT_TEN_F[i % len(PARENT_TEN_F)]}"
    return f"{ho} Văn {PARENT_TEN_M[i % len(PARENT_TEN_M)]}"


def dob_for(class_name: str, i: int) -> str:
    base_year = 2015 if class_name.startswith("5") else 2014
    year = base_year + (i % 2)
    month = 1 + (i % 12)
    day = 1 + ((i * 3) % 28)
    return date(year, month, day).strftime("%d/%m/%Y")


def build_students() -> list[list]:
    used_names: set[str] = set()
    rows: list[list] = []
    idx = 0
    for class_name in CLASSES:
        for _ in range(20):
            idx += 1
            gender = "Nam" if idx % 2 == 1 else "Nữ"
            vehicle_label, vehicle_type = CLASS_VEHICLE[class_name]
            rows.append(
                [
                    idx,  # TT
                    make_name(gender, idx, used_names),
                    dob_for(class_name, idx),
                    class_name,
                    f"{(201400000000 + idx):012d}",
                    parent_name(idx),
                    f"09{(10000000 + idx * 137) % 100000000:08d}",
                    NOTES[idx % len(NOTES)],
                    vehicle_label,
                    vehicle_type,
                ]
            )
    return rows


def build_accompanying(start_tt: int) -> list[list]:
    """Unified form: role goes in 'Ngày sinh' column (PH / GVCN / HDV)."""
    rows = [
        ["Trần Văn Cường", "GVCN", "5A", None, None, "0987000001", "Giáo viên chủ nhiệm lớp 5A", "Xe Số 01", "Xe 45 chỗ"],
        ["Lê Thị Hạnh", "GVCN", "5B", None, None, "0987000002", "Giáo viên chủ nhiệm lớp 5B", "Xe Số 02", "Xe 45 chỗ"],
        ["Phạm Quốc Bảo", "GVCN", "5C", None, None, "0987000003", "Giáo viên chủ nhiệm lớp 5C", "Xe Số 03", "Xe 29 chỗ"],
        ["Nguyễn Thu Hà", "GVCN", "6A", None, None, "0987000004", "Giáo viên chủ nhiệm lớp 6A", "Xe Số 04", "Xe 29 chỗ"],
        ["Hoàng Minh Tuấn", "HDV", "5A+5B", None, None, "0987000010", "Hướng dẫn viên xe 01-02", "Xe Số 01", "Xe 45 chỗ"],
        ["Đỗ Thị Lan", "HDV", "5C+6A", None, None, "0987000011", "Hướng dẫn viên xe 03-04", "Xe Số 03", "Xe 29 chỗ"],
        ["Vũ Văn Khoa", "PH", "5A", None, None, "0987000020", "Phụ huynh đi kèm lớp 5A", "Xe Số 01", "Xe 45 chỗ"],
        ["Bùi Thị Nga", "PH", "6A", None, None, "0987000021", "Phụ huynh đi kèm lớp 6A", "Xe Số 04", "Xe 29 chỗ"],
    ]
    out = []
    for i, row in enumerate(rows):
        out.append([start_tt + i, *row])
    return out


def main() -> None:
    students = build_students()
    accompanying = build_accompanying(len(students) + 1)
    assert len(students) == 80

    wb = Workbook()
    ws = wb.active
    ws.title = SHEET_NAME
    header_font = Font(bold=True)
    header_fill = PatternFill("solid", fgColor="DDEBF7")
    thin = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    for c, h in enumerate(HEADERS, 1):
        cell = ws.cell(1, c, h)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin

    all_rows = students + accompanying
    for r, row in enumerate(all_rows, 2):
        for c, value in enumerate(row, 1):
            cell = ws.cell(r, c, value if value is not None else None)
            cell.border = thin
            if c in (1, 3, 4, 9):
                cell.alignment = Alignment(horizontal="center")

    widths = [6, 24, 12, 10, 16, 22, 14, 32, 12, 12]
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + i)].width = width

    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)

    print(f"OK file: {OUT}")
    print(f"sheet: {SHEET_NAME}")
    print(f"students: {len(students)}")
    print(f"accompanying: {len(accompanying)}")
    print(f"total data rows: {len(all_rows)}")
    print(f"unique names: {len({s[1] for s in students})}")
    print(f"unique phones: {len({s[6] for s in students})}")
    print(f"unique identity: {len({s[4] for s in students})}")
    print(f"by class: {dict(Counter(s[3] for s in students))}")
    print(f"by vehicle: {dict(Counter(s[8] for s in students))}")
    print(f"with notes: {sum(1 for s in students if s[7])}")
    print(f"sample student: {students[0]}")
    print(f"sample accompanying: {accompanying[0]}")


if __name__ == "__main__":
    main()
