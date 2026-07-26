from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "06-Testing" / "AI" / "KTBMS-FINAL-REPORT-DATABASE-DESIGN-P492-554.md"
OUTPUT = ROOT / "06-Testing" / "AI" / "KTBMS-FINAL-REPORT-DATABASE-DESIGN-P492-554.docx"


def clean_cell(value: str) -> str:
    return (
        value.strip()
        .replace("`", "")
        .replace("<br>- ", "\n- ")
        .replace("<br>", "\n")
    )


def split_table_row(line: str) -> list[str]:
    return [clean_cell(cell) for cell in line.strip().strip("|").split("|")]


def is_separator(line: str) -> bool:
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    return bool(cells) and all(set(cell) <= {"-", ":"} for cell in cells)


def add_markdown_table(document: Document, table_lines: list[str]) -> None:
    rows = [split_table_row(line) for line in table_lines if not is_separator(line)]
    if not rows:
        return

    table = document.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for row_idx, row in enumerate(rows):
        cells = table.rows[row_idx].cells
        for col_idx, value in enumerate(row):
            cell = cells[col_idx]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            cell.text = value
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(9)
                    if row_idx == 0:
                        run.bold = True
                if row_idx == 0:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    document.add_paragraph()


def apply_normal_style(document: Document) -> None:
    styles = document.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"].font.size = Pt(12)
    for name in ["Heading 1", "Heading 2", "Heading 3"]:
        styles[name].font.name = "Times New Roman"
        styles[name].font.bold = True


def add_paragraph(document: Document, line: str) -> None:
    if line.startswith("# "):
        document.add_heading(line[2:].strip(), level=1)
    elif line.startswith("## "):
        document.add_heading(line[3:].strip(), level=2)
    elif line.startswith("### "):
        document.add_heading(line[4:].strip(), level=3)
    elif line.startswith("Figure "):
        paragraph = document.add_paragraph(line.strip())
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            run.italic = True
    elif line.startswith("Table ") and line.endswith(" Description"):
        paragraph = document.add_paragraph(line.strip())
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            run.italic = True
    elif line.strip() == "Image Detail":
        paragraph = document.add_paragraph("Image Detail")
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            run.italic = True
    elif line and line[0].isdigit() and ". " in line[:4]:
        document.add_paragraph(line.split(". ", 1)[1].strip(), style="List Number")
    elif line:
        document.add_paragraph(line)
    else:
        document.add_paragraph()


def main() -> None:
    document = Document()
    apply_normal_style(document)

    section = document.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)

    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if line.startswith("|"):
            table_lines: list[str] = []
            while idx < len(lines) and lines[idx].startswith("|"):
                table_lines.append(lines[idx])
                idx += 1
            add_markdown_table(document, table_lines)
            continue
        add_paragraph(document, line)
        idx += 1

    # Keep detailed tables readable after the narrative section.
    document.add_section(WD_SECTION.CONTINUOUS)
    document.save(OUTPUT)
    print(f"Generated {OUTPUT}")


if __name__ == "__main__":
    main()
