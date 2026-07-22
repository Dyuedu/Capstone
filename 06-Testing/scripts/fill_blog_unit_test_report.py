"""Fill Report5_Unit_Test.xlsx for Blog module (2 functions)."""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "Report5_Unit_Test.xlsx"
OUTPUT_PROJECT = ROOT / "Report5_Unit_Test_Blog.xlsx"
OUTPUT_DOWNLOADS = Path(r"c:\Users\ADMIN\Downloads\Report5_Unit_Test_Blog.xlsx")

EXEC_DATE = datetime(2026, 7, 20)


def clear_marks(ws, start_col: int, end_col: int, rows: range) -> None:
    for row in rows:
        for col in range(start_col, end_col + 1):
            if ws.cell(row, col).value == "O":
                ws.cell(row, col).value = None


def fill_function_sheet(
    ws,
    *,
    loc: int,
    requirement: str,
    created_by: str,
    executed_by: str,
    preconditions: list[tuple[str, list[int]]],
    inputs: list[tuple[str, list[tuple[str, list[int]]]]],
    returns: list[tuple[str, list[int]]],
    exceptions: list[tuple[str, list[int]]],
    case_types: list[str],
    case_results: list[str],
) -> None:
    ws["C4"] = loc
    ws["C5"] = requirement
    ws["C3"] = created_by
    ws["L3"] = executed_by

    clear_marks(ws, 6, 20, range(10, 30))
    clear_marks(ws, 6, 20, range(31, 40))

    for col in range(6, 6 + len(case_types)):
        ws.cell(9, col).value = f"UTCID{col - 5:02d}"

    ws["D11"] = "Spring test context; mocked repositories"
    for idx, (_, cases) in enumerate(preconditions):
        row = 12 + idx
        for case in cases:
            ws.cell(row, 5 + case).value = "O"

    row = 14
    for label, values in inputs:
        ws.cell(row, 2).value = label
        row += 1
        for value, cases in values:
            ws.cell(row, 4).value = value
            for case in cases:
                ws.cell(row, 5 + case).value = "O"
            row += 1
        row += 1

    ws["B32"] = "BlogPostResponse / sanitized HTML"
    row = 32
    for value, cases in returns:
        ws.cell(row, 4).value = value
        for case in cases:
            ws.cell(row, 5 + case).value = "O"
        row += 1

    row = 34
    for value, cases in exceptions:
        ws.cell(row, 4).value = value
        for case in cases:
            ws.cell(row, 5 + case).value = "O"
        row += 1

    for idx, (case_type, result) in enumerate(zip(case_types, case_results), start=1):
        col = 5 + idx
        ws.cell(39, col).value = case_type
        ws.cell(40, col).value = result
        ws.cell(41, col).value = EXEC_DATE

    for col in range(6 + len(case_types), 21):
        ws.cell(9, col).value = None
        ws.cell(39, col).value = None
        ws.cell(40, col).value = None
        ws.cell(41, col).value = None


def main() -> None:
    shutil.copy2(TEMPLATE, OUTPUT_PROJECT)
    wb = openpyxl.load_workbook(OUTPUT_PROJECT)

    cover = wb["Cover"]
    cover["B4"] = "VentourKids — Blog Management"
    cover["B5"] = "SU26-SEP490-G70"
    cover["B6"] = "SU26-SEP490-G70_BLOG_UT_v1.0"
    cover["F4"] = "SEP490-G70 Team"
    cover["F6"] = EXEC_DATE

    functions = wb["Functions"]
    functions["E7"] = (
        "1. JDK 17\n2. Maven 3.9+\n3. JUnit 5 + Mockito\n4. Spring Boot test slice"
    )

    functions["B11"] = "UC-PUB-05 / BLOG-BR-002"
    functions["C11"] = "BlogPostServiceImpl"
    functions["D11"] = "create"
    functions["E11"] = "BLOG-F01"
    functions["F11"] = "Function 1"
    functions["G11"] = "Tạo bài viết blog mới với slug ổn định và trạng thái DRAFT"
    functions["H11"] = "Account tồn tại; repository khả dụng"

    functions["B12"] = "BLOG-BR-003 / BLOG-TC-010"
    functions["C12"] = "BlogHtmlSanitizer"
    functions["D12"] = "sanitize"
    functions["E12"] = "BLOG-F02"
    functions["F12"] = "Function 2"
    functions["G12"] = "Làm sạch HTML nội dung blog, loại bỏ XSS và URL media không hợp lệ"
    functions["H12"] = "Không cần DB; input là chuỗi HTML"

    for row in (13,):
        for col in range(2, 9):
            functions.cell(row, col).value = None

    fill_function_sheet(
        wb["Function 1"],
        loc=12,
        requirement="BLOG-BR-002: slug unique/ổn định; tạo draft; snapshot tác giả",
        created_by="SEP490-G70 Team",
        executed_by="SEP490-G70 Team",
        preconditions=[("Account + repository mocked", [1, 2, 3, 4, 5, 6, 7, 8])],
        inputs=[
            (
                "title",
                [
                    ('"Hành trình Đà Lạt"', [1]),
                    ('"Tin mới" (slug trùng)', [2]),
                    ('"###" (không có ký tự slug)', [5]),
                    ("200 ký tự hợp lệ", [6]),
                ],
            ),
            (
                "actorId",
                [
                    ("UUID hợp lệ, account tồn tại", [1, 2, 3, 5, 6, 7, 8]),
                    ("UUID không tồn tại", [4]),
                ],
            ),
            (
                "author.fullName",
                [
                    ('"Ban biên tập"', [1, 2, 5, 6, 7, 8]),
                    ('"" / blank', [3]),
                ],
            ),
            (
                "repository.existsBySlug",
                [
                    ("false", [1, 3, 4, 5, 6, 7, 8]),
                    ('"tin-moi" = true', [2]),
                ],
            ),
        ],
        returns=[
            ("slug=hanh-trinh-da-lat; status=DRAFT", [1]),
            ("slug=tin-moi-2; status=DRAFT", [2]),
            ('authorName="VentourKids"', [3]),
            ("slug=bai-viet; status=DRAFT", [5]),
            ("coverImageUrl giữ nguyên khi hợp lệ", [6]),
            ("content đã qua BlogHtmlSanitizer", [7]),
            ("title/excerpt/category lưu đúng request", [8]),
        ],
        exceptions=[
            ("AppException BLOG_AUTHOR_NOT_FOUND (404)", [4]),
        ],
        case_types=["N", "N", "N", "A", "B", "N", "N", "N"],
        case_results=["P"] * 8,
    )

    fill_function_sheet(
        wb["Function 2"],
        loc=24,
        requirement="BLOG-BR-003: loại bỏ script/XSS; chỉ giữ blog-media URL nội bộ",
        created_by="SEP490-G70 Team",
        executed_by="SEP490-G70 Team",
        preconditions=[("BlogHtmlSanitizer bean", [1, 2, 3, 4, 5, 6, 7, 8])],
        inputs=[
            (
                "html",
                [
                    ('"<p>OK</p><script>alert(1)</script>"', [1]),
                    ('external img https://evil.example/x.jpg', [2]),
                    ('managed /api/v1/public/blog-media/{uuid}', [3, 8]),
                    ('"" / blank', [4]),
                    ('"<p>   </p>" whitespace', [5]),
                    ('external video https://evil.example/a.mp4', [7]),
                    ("<p>An toàn</p> + managed img", [6]),
                ],
            ),
        ],
        returns=[
            ("script bị loại; giữ markup an toàn", [1]),
            ("loại ảnh external; giữ text", [2]),
            ("giữ URL blog-media nội bộ", [3, 8]),
            ("loại video external; giữ text", [7]),
            ("HTML sạch khi input hợp lệ", [6]),
        ],
        exceptions=[
            ("AppException BLOG_CONTENT_REQUIRED (400)", [4, 5]),
        ],
        case_types=["N", "N", "N", "A", "A", "N", "N", "B"],
        case_results=["P"] * 8,
    )

    stats = wb["Statistics"]
    stats["F6"] = EXEC_DATE
    stats["B7"] = "Blog module — create(), sanitize()"
    stats["A14"] = None
    stats["B14"] = None
    stats["C14"] = None
    stats["D14"] = None
    stats["E14"] = None
    stats["F14"] = None
    stats["G14"] = None
    stats["H14"] = None
    stats["I14"] = None

    wb.save(OUTPUT_PROJECT)
    shutil.copy2(OUTPUT_PROJECT, OUTPUT_DOWNLOADS)
    print(f"Saved: {OUTPUT_PROJECT}")
    print(f"Saved: {OUTPUT_DOWNLOADS}")


if __name__ == "__main__":
    main()
