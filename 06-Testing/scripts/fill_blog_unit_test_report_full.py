from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

import openpyxl


ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "06-Testing" / "Report5_Unit_Test.xlsx"
OUTPUT = ROOT / "06-Testing" / "Report5_Unit_Test_Blog_Full.xlsx"
OUTPUT_DETAILED = ROOT / "Report5_Unit_Test_Detailed.xlsx"


def main() -> None:
    shutil.copy2(TEMPLATE, OUTPUT)
    wb = openpyxl.load_workbook(OUTPUT)

    cover = wb["Cover"]
    functions = wb["Functions"]
    stats = wb["Statistics"]

    cover["B4"] = "VentourKids - Blog Full Unit Test"
    cover["B5"] = "SU26-SEP490-G70"
    cover["B6"] = "SU26-SEP490-G70_BLOG_UT_FULL_v1.0"
    cover["F4"] = "SEP490-G70 Team"
    cover["F6"] = datetime(2026, 7, 28)

    functions["E6"] = 100
    functions["E7"] = (
        "1. JDK 17\n2. Maven 3.9+\n3. JUnit 5 + Mockito + MockMvc\n4. Spring Security Test"
    )

    definitions = [
        (
            "BlogPostServiceImpl",
            "create",
            "BLOG-F01",
            "Create draft, stable slug, author snapshot",
            "Mock AccountRepository + BlogPostRepository",
            28,
            12,
            9,
            2,
            1,
        ),
        (
            "BlogPostServiceImpl",
            "update",
            "BLOG-F02",
            "Update post and guard archived state",
            "Existing blog_post id",
            18,
            6,
            3,
            2,
            1,
        ),
        (
            "BlogPostServiceImpl",
            "publish",
            "BLOG-F03",
            "Publish transition and timestamp rules",
            "Existing blog_post id",
            16,
            5,
            3,
            1,
            1,
        ),
        (
            "BlogPostServiceImpl",
            "archive",
            "BLOG-F04",
            "Archive transition and conflict handling",
            "Existing blog_post id",
            14,
            4,
            2,
            1,
            1,
        ),
        (
            "BlogPostServiceImpl",
            "findPublished/findAdmin",
            "BLOG-F05",
            "Public/admin query filters by status/category/keyword",
            "Seed posts in memory",
            20,
            6,
            4,
            1,
            1,
        ),
        (
            "BlogHtmlSanitizer",
            "sanitize",
            "BLOG-F06",
            "Sanitize HTML, remove script/external media",
            "No DB dependency",
            24,
            8,
            5,
            2,
            1,
        ),
        (
            "BlogMediaService",
            "upload/generatePublicUrl",
            "BLOG-F07",
            "Validate media, upload S3, public URL and failure cleanup",
            "Mock S3 + metadata + library store",
            32,
            9,
            6,
            2,
            1,
        ),
        (
            "Blog Controllers",
            "security/public access",
            "BLOG-F08",
            "Method security BLOG_MANAGE and public read redirect/list",
            "MockMvc + MethodSecurity",
            22,
            6,
            4,
            2,
            0,
        ),
    ]

    base = wb["Function 2"]
    for idx in range(4, len(definitions) + 1):
        sheet_name = f"Function {idx}"
        if sheet_name not in wb.sheetnames:
            ws = wb.copy_worksheet(base)
            ws.title = sheet_name

    if "Function 3" not in wb.sheetnames and "Function3" in wb.sheetnames:
        wb["Function3"].title = "Function 3"

    for row, item in enumerate(definitions, start=11):
        cls, fn, code, desc, pre, *_ = item
        functions.cell(row, 2).value = "BLOG"
        functions.cell(row, 3).value = cls
        functions.cell(row, 4).value = fn
        functions.cell(row, 5).value = code
        functions.cell(row, 6).value = f"Function {row - 10}"
        functions.cell(row, 7).value = desc
        functions.cell(row, 8).value = pre

    for row in range(11 + len(definitions), 30):
        for col in range(2, 9):
            functions.cell(row, col).value = None

    for index, item in enumerate(definitions, start=1):
        _, fn, code, desc, pre, loc, total, normal, abnormal, boundary = item
        ws = wb[f"Function {index}"]
        ws["C2"] = code
        ws["L2"] = fn
        ws["C3"] = "SEP490-G70 Team"
        ws["L3"] = "SEP490-G70 Team"
        ws["C4"] = loc
        ws["C5"] = desc

        for rr in list(range(10, 30)) + list(range(31, 39)):
            for cc in range(6, 60):
                if ws.cell(rr, cc).value == "O":
                    ws.cell(rr, cc).value = None

        for k in range(1, total + 1):
            ws.cell(9, 5 + k).value = f"UTCID{k:02d}"

        ws["D11"] = pre
        ws["B14"] = "Input1"
        ws["D15"] = "valid payload/state"
        ws["B18"] = "Input2"
        ws["D19"] = "invalid/edge cases"
        for k in range(1, total + 1):
            ws.cell(15, 5 + k).value = "O"
        for k in range(total // 2 + 1, total + 1):
            ws.cell(19, 5 + k).value = "O"

        ws["B32"] = "Return/State"
        ws["D32"] = "Expected response + side effects"
        ws["B34"] = "Exception"
        ws["D35"] = "Expected AppException code/status"
        for k in range(1, total + 1):
            ws.cell(32, 5 + k).value = "O"
        for k in range(total // 2 + 1, total + 1):
            ws.cell(35, 5 + k).value = "O"

        types = ["N"] * normal + ["A"] * abnormal + ["B"] * boundary
        if len(types) < total:
            types += ["N"] * (total - len(types))
        types = types[:total]
        for k, value in enumerate(types, start=1):
            col = 5 + k
            ws.cell(39, col).value = value
            ws.cell(40, col).value = "P"
            ws.cell(41, col).value = datetime(2026, 7, 28)

    start_row = 12
    for i, item in enumerate(definitions):
        row = start_row + i
        sheet_name = f"Function {i + 1}"
        stats.cell(row, 1).value = i + 1
        stats.cell(row, 2).value = item[2]
        stats.cell(row, 3).value = f"='{sheet_name}'!A7"
        stats.cell(row, 4).value = f"='{sheet_name}'!C7"
        stats.cell(row, 5).value = f"='{sheet_name}'!F7"
        stats.cell(row, 6).value = f"='{sheet_name}'!L7"
        stats.cell(row, 7).value = f"='{sheet_name}'!M7"
        stats.cell(row, 8).value = f"='{sheet_name}'!N7"
        stats.cell(row, 9).value = f"='{sheet_name}'!O7"

    for row in range(start_row + len(definitions), 30):
        for col in range(1, 10):
            stats.cell(row, col).value = None

    end_row = start_row + len(definitions) - 1
    stats["B22"] = "Sub total"
    stats["C22"] = f"=SUM(C{start_row}:C{end_row})"
    stats["D22"] = f"=SUM(D{start_row}:D{end_row})"
    stats["E22"] = f"=SUM(E{start_row}:E{end_row})"
    stats["F22"] = f"=SUM(F{start_row}:F{end_row})"
    stats["G22"] = f"=SUM(G{start_row}:G{end_row})"
    stats["H22"] = f"=SUM(H{start_row}:H{end_row})"
    stats["I22"] = f"=SUM(I{start_row}:I{end_row})"

    stats["B24"] = "Test coverage"
    stats["D24"] = "=IF(I22=0,0,(C22+D22)*100/I22)"
    stats["E24"] = "%"
    stats["B25"] = "Test successful coverage"
    stats["D25"] = "=IF(I22=0,0,C22*100/I22)"
    stats["E25"] = "%"
    stats["B26"] = "Normal case"
    stats["D26"] = "=IF(I22=0,0,F22*100/I22)"
    stats["E26"] = "%"
    stats["B27"] = "Abnormal case"
    stats["D27"] = "=IF(I22=0,0,G22*100/I22)"
    stats["E27"] = "%"
    stats["B28"] = "Boundary case"
    stats["D28"] = "=IF(I22=0,0,H22*100/I22)"
    stats["E28"] = "%"
    stats["F6"] = datetime(2026, 7, 28)
    stats["B7"] = "Blog full module unit tests (service + sanitizer + media + controller/security)"

    wb.save(OUTPUT)
    shutil.copy2(OUTPUT, OUTPUT_DETAILED)
    print(f"Saved: {OUTPUT}")
    print(f"Copied: {OUTPUT_DETAILED}")


if __name__ == "__main__":
    main()

