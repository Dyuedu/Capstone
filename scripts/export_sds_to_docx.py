# -*- coding: utf-8 -*-
"""Convert Report4_Software_Design_Specification.md → DOCX with rendered PlantUML PNGs."""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(r"c:\Capstone2026\su26-sep490_g70")
MD_PATH = ROOT / "03-Design" / "Report4_Software_Design_Specification.md"
DOCX_PATH = ROOT / "03-Design" / "Report4_Software_Design_Specification.docx"
CACHE_DIR = ROOT / "03-Design" / "_sds_docx_assets"
PNG_DIR = CACHE_DIR / "png"
PUML_DIR = CACHE_DIR / "puml"
PLANTUML_JAR = CACHE_DIR / "plantuml.jar"
PLANTUML_URL = "https://github.com/plantuml/plantuml/releases/download/v1.2024.8/plantuml-1.2024.8.jar"

DIAGRAM_KINDS = ("class", "sequence", "state", "package", "architecture", "other")


def diagram_kind(stem_or_title: str) -> str:
    s = stem_or_title.lower()
    if "sequence" in s:
        return "sequence"
    if "class" in s:
        return "class"
    if "state" in s:
        return "state"
    if "package" in s:
        return "package"
    if "architecture" in s:
        return "architecture"
    return "other"


def ensure_plantuml() -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    for kind in DIAGRAM_KINDS:
        (PNG_DIR / kind).mkdir(parents=True, exist_ok=True)
        (PUML_DIR / kind).mkdir(parents=True, exist_ok=True)
    if PLANTUML_JAR.exists() and PLANTUML_JAR.stat().st_size > 1_000_000:
        return PLANTUML_JAR
    print(f"Downloading PlantUML -> {PLANTUML_JAR}")
    urllib.request.urlretrieve(PLANTUML_URL, PLANTUML_JAR)
    print(f"Downloaded {PLANTUML_JAR.stat().st_size} bytes")
    return PLANTUML_JAR


def set_run_font(run, size=11, bold=False, italic=False, code=False, color=None):
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    name = "Consolas" if code else "Calibri"
    run.font.name = name
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), "Calibri" if not code else "Consolas")


def add_horizontal_line(paragraph):
    p = paragraph._p
    pPr = p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "666666")
    pBdr.append(bottom)
    pPr.append(pBdr)


def set_cell_shading(cell, hex_color: str):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def add_inline_runs(paragraph, text: str, *, base_size=11, bold=False):
    # split `code` and **bold**
    parts = re.split(r"(`[^`]+`|\*\*[^*]+\*\*)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            set_run_font(run, size=base_size - 1 if base_size > 9 else base_size, code=True, color=RGBColor(0x33, 0x33, 0x33))
        elif part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            set_run_font(run, size=base_size, bold=True)
        else:
            run = paragraph.add_run(part)
            set_run_font(run, size=base_size, bold=bold)


def is_plantuml_error_png(path: Path) -> bool:
    """PlantUML syntax-error pages are dark with green source text."""
    try:
        from PIL import Image

        with Image.open(path) as im:
            im = im.convert("RGB")
            w, h = im.size
            # sample a few pixels near top-left content area
            samples = [im.getpixel((2, 2)), im.getpixel((min(20, w - 1), min(40, h - 1)))]
            dark = sum(1 for r, g, b in samples if r < 45 and g < 45 and b < 45)
            return dark >= 1 and h > 200
    except Exception:
        return False


def diagram_stem(source: str) -> str:
    """Readable file stem from PlantUML title (fallback to content hash)."""
    m = re.search(r"(?m)^title\s+(.+)$", source)
    if m:
        s = m.group(1).strip()
        s = re.sub(r"[^\w\s\-]+", "", s, flags=re.UNICODE)
        s = re.sub(r"[\s\-]+", "_", s).strip("_")
        if s:
            return s[:120]
    return "diagram_" + hashlib.sha1(source.encode("utf-8")).hexdigest()[:12]


def asset_paths(stem: str) -> tuple[Path, Path, Path]:
    kind = diagram_kind(stem)
    out_png = PNG_DIR / kind / f"{stem}.png"
    src_path = PUML_DIR / kind / f"{stem}.puml"
    meta_path = PNG_DIR / kind / f"{stem}.sha1"
    return out_png, src_path, meta_path


def render_plantuml(source: str, jar: Path) -> Path | None:
    # Force Smetana layout so Graphviz is not required
    body = source.strip()
    is_class_diagram = bool(re.search(r"(?im)^title\s+.*\bClass Diagram\b", body)) or (
        "class " in body and "participant " not in body and "actor " not in body
    )
    # Class diagrams: orthogonal connectors (avoid smetana; ortho needs Graphviz)
    if is_class_diagram:
        body = re.sub(r"(?m)^!pragma layout\s+\S+\s*$\n?", "", body)
        body = re.sub(r"(?m)^skinparam linetype ortho\s*\n?", "", body)
        body = re.sub(r"(?m)^skinparam nodesep .*\n?", "", body)
        body = re.sub(r"(?m)^skinparam ranksep .*\n?", "", body)
        inject = "skinparam linetype ortho\nskinparam nodesep 120\nskinparam ranksep 140\n"
        if body.startswith("@startuml"):
            body = body.replace("@startuml", "@startuml\n" + inject.rstrip(), 1)
        else:
            body = "@startuml\n" + inject + body + "\n@enduml"
    elif "!pragma layout" not in body:
        if body.startswith("@startuml"):
            body = body.replace("@startuml", "@startuml\n!pragma layout smetana", 1)
        else:
            body = "@startuml\n!pragma layout smetana\n" + body + "\n@enduml"

    stem = diagram_stem(body)
    digest = hashlib.sha1(body.encode("utf-8")).hexdigest()[:16]
    out_png, src_path, meta_path = asset_paths(stem)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    src_path.parent.mkdir(parents=True, exist_ok=True)

    legacy_png = PNG_DIR / f"{stem}.png"
    legacy_puml = PUML_DIR / f"{stem}.puml"
    legacy_sha = PNG_DIR / f"{stem}.sha1"

    for candidate_png, candidate_sha in ((out_png, meta_path), (legacy_png, legacy_sha)):
        if (
            candidate_png.exists()
            and candidate_png.stat().st_size > 100
            and not is_plantuml_error_png(candidate_png)
            and candidate_sha.exists()
            and candidate_sha.read_text(encoding="utf-8").strip() == digest
        ):
            if candidate_png != out_png:
                if out_png.exists():
                    out_png.unlink()
                candidate_png.replace(out_png)
                if candidate_sha.exists():
                    if meta_path.exists():
                        meta_path.unlink()
                    candidate_sha.replace(meta_path)
                if legacy_puml.exists() and legacy_puml != src_path:
                    if src_path.exists():
                        src_path.unlink()
                    legacy_puml.replace(src_path)
            return out_png

    if out_png.exists() and is_plantuml_error_png(out_png):
        out_png.unlink(missing_ok=True)

    src_path.write_text(body, encoding="utf-8")
    cmd = [
        "java",
        "-Djava.awt.headless=true",
        "-jar",
        str(jar),
        "-tpng",
        "-charset",
        "UTF-8",
    ]
    dot = CACHE_DIR / "graphviz" / "Graphviz-12.2.1-win64" / "bin" / "dot.exe"
    if is_class_diagram and dot.exists():
        os.environ.setdefault("GRAPHVIZ_DOT", str(dot))
        os.environ["PATH"] = str(dot.parent) + os.pathsep + os.environ.get("PATH", "")
        cmd.extend(["-graphvizdot", str(dot)])
    cmd.append(str(src_path))
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        print(f"TIMEOUT {stem}")
        return None

    alt = src_path.with_suffix(".png")
    if alt.exists() and alt.resolve() != out_png.resolve():
        if out_png.exists():
            out_png.unlink()
        alt.replace(out_png)

    if out_png.exists() and out_png.stat().st_size > 100:
        if is_plantuml_error_png(out_png):
            print(f"ERROR-PAGE {stem}")
            return None
        meta_path.write_text(digest, encoding="utf-8")
        return out_png
    err = (proc.stderr or proc.stdout or "").strip()[:300]
    print(f"FAIL {stem}: {err}")
    return None


def parse_table_rows(lines: list[str]) -> list[list[str]]:
    rows = []
    for line in lines:
        line = line.strip()
        if not line.startswith("|"):
            continue
        if re.match(r"^\|[\s:\-|]+\|$", line.replace(" ", "")) or re.match(
            r"^\|[-:\s|]+\|$", line
        ):
            # separator
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(re.match(r"^:?-+:?$", c.replace(" ", "")) for c in cells):
                continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(cells)
    return rows


def add_table(doc: Document, rows: list[list[str]]):
    if not rows:
        return
    cols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=cols)
    table.style = "Table Grid"
    for i, row in enumerate(rows):
        for j in range(cols):
            cell = table.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            val = row[j] if j < len(row) else ""
            # strip md bold/code lightly
            val = re.sub(r"\*\*([^*]+)\*\*", r"\1", val)
            val = re.sub(r"`([^`]+)`", r"\1", val)
            run = p.add_run(val)
            set_run_font(run, size=9, bold=(i == 0))
            if i == 0:
                set_cell_shading(cell, "D9E2F3")


def add_code_block(doc: Document, code: str, lang: str = ""):
    # Fallback when PNG render fails
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(code[:8000] + ("\n… [truncated]" if len(code) > 8000 else ""))
    set_run_font(run, size=8, code=True, color=RGBColor(0x22, 0x22, 0x22))
    # light background via shading on paragraph
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), "F5F5F5")
    p._p.get_or_add_pPr().append(shd)


def migrate_flat_assets() -> None:
    """Move legacy flat png/puml files into kind subfolders."""
    for folder, ext in ((PNG_DIR, ".png"), (PUML_DIR, ".puml"), (PNG_DIR, ".sha1")):
        if not folder.exists():
            continue
        for path in list(folder.glob(f"*{ext}")):
            if not path.is_file():
                continue
            stem = path.stem
            kind = diagram_kind(stem)
            dest_dir = folder / kind
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / path.name
            if dest.exists():
                path.unlink()
            else:
                path.replace(dest)


def convert() -> None:
    jar = ensure_plantuml()
    migrate_flat_assets()
    md = MD_PATH.read_text(encoding="utf-8")
    lines = md.splitlines()

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    i = 0
    n = len(lines)
    puml_ok = 0
    puml_fail = 0
    puml_total = 0

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # fenced code
        if stripped.startswith("```"):
            lang = stripped[3:].strip().lower()
            i += 1
            block = []
            while i < n and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            if i < n:
                i += 1  # closing ```
            code = "\n".join(block)
            if lang in ("plantuml", "puml"):
                puml_total += 1
                if puml_total == 1 or puml_total % 20 == 0:
                    print(f"[{puml_total}] rendering plantuml...", flush=True)
                png = render_plantuml(code, jar)
                if png:
                    puml_ok += 1
                    # scale large diagrams
                    width = Inches(6.5)
                    try:
                        from PIL import Image

                        with Image.open(png) as im:
                            w, h = im.size
                            if w > 0:
                                # keep under page width; allow tall diagrams
                                inch_w = min(6.5, max(3.5, w / 110))
                                width = Inches(inch_w)
                    except Exception:
                        pass
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = p.add_run()
                    run.add_picture(str(png), width=width)
                    cap = doc.add_paragraph()
                    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    # try title from plantuml
                    tm = re.search(r"(?m)^title\s+(.+)$", code)
                    label = tm.group(1).strip() if tm else "PlantUML diagram"
                    r = cap.add_run(label)
                    set_run_font(r, size=9, italic=True, color=RGBColor(0x55, 0x55, 0x55))
                else:
                    puml_fail += 1
                    add_code_block(doc, code, lang)
            else:
                add_code_block(doc, code, lang)
            continue

        # headings
        hm = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if hm:
            level = len(hm.group(1))
            text = hm.group(2).strip()
            # Word heading styles 1-9
            h = doc.add_heading(level=min(level, 4))
            h.clear()
            add_inline_runs(h, text, base_size={1: 20, 2: 16, 3: 13, 4: 12}.get(level, 11), bold=True)
            i += 1
            continue

        # horizontal rule
        if re.match(r"^-{3,}$", stripped) or re.match(r"^\*{3,}$", stripped):
            p = doc.add_paragraph()
            add_horizontal_line(p)
            i += 1
            continue

        # table
        if stripped.startswith("|") and i + 1 < n and lines[i + 1].strip().startswith("|"):
            tlines = []
            while i < n and lines[i].strip().startswith("|"):
                tlines.append(lines[i])
                i += 1
            rows = parse_table_rows(tlines)
            add_table(doc, rows)
            continue

        # blank
        if not stripped:
            i += 1
            continue

        # list items
        lm = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if lm:
            text = lm.group(3)
            style_name = "List Number" if lm.group(2)[0].isdigit() else "List Bullet"
            try:
                p = doc.add_paragraph(style=style_name)
            except KeyError:
                p = doc.add_paragraph()
                prefix = "• " if not lm.group(2)[0].isdigit() else f"{lm.group(2)} "
                text = prefix + text
            p.clear()
            add_inline_runs(p, text)
            i += 1
            continue

        # normal paragraph (merge soft-wrapped? keep line-based)
        p = doc.add_paragraph()
        add_inline_runs(p, stripped)
        i += 1

    doc.save(DOCX_PATH)
    print(f"Wrote {DOCX_PATH}")
    print(f"size={DOCX_PATH.stat().st_size}")
    print(f"plantuml ok={puml_ok} fail={puml_fail} total={puml_total}")


if __name__ == "__main__":
    convert()
