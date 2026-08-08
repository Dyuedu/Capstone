# -*- coding: utf-8 -*-
"""Rename SDS PlantUML PNG/PUML assets by diagram title."""
from __future__ import annotations

import re
from pathlib import Path

from PIL import Image

ROOT = Path(r"c:\Capstone2026\su26-sep490_g70")
ASSETS = ROOT / "03-Design" / "_sds_docx_assets"
PNG_DIR = ASSETS / "png"
PUML_DIR = ASSETS / "puml"


def sanitize_title(title: str) -> str:
    s = title.strip()
    s = re.sub(r"[^\w\s\-]+", "", s, flags=re.UNICODE)
    s = re.sub(r"[\s\-]+", "_", s).strip("_")
    return s[:120] or "untitled"


def extract_title(puml_text: str) -> str | None:
    m = re.search(r"(?m)^title\s+(.+)$", puml_text)
    return m.group(1).strip() if m else None


def is_error_png(path: Path) -> bool:
    try:
        with Image.open(path) as im:
            im = im.convert("RGB")
            r, g, b = im.getpixel((2, 2))
            return r < 45 and g < 45 and b < 45
    except Exception:
        return True


def main() -> None:
    by_title: dict[str, list[Path]] = {}
    for puml in sorted(PUML_DIR.glob("*.puml")):
        text = puml.read_text(encoding="utf-8", errors="replace")
        title = extract_title(text) or puml.stem
        by_title.setdefault(title, []).append(puml)

    renamed_puml = 0
    renamed_png = 0
    removed_dup = 0
    used_stems: set[str] = set()

    for title, pumls in sorted(by_title.items(), key=lambda x: x[0].lower()):
        base_stem = sanitize_title(title)
        stem = base_stem
        n = 2
        while stem in used_stems:
            stem = f"{base_stem}__{n}"
            n += 1
        used_stems.add(stem)

        ranked: list[tuple[int, int, float, Path, Path | None]] = []
        for puml in pumls:
            png = PNG_DIR / f"{puml.stem}.png"
            if not png.exists():
                png = None
            score_ok = 0
            size = 0
            mtime = puml.stat().st_mtime
            if png is not None:
                size = png.stat().st_size
                mtime = max(mtime, png.stat().st_mtime)
                score_ok = 0 if is_error_png(png) else 1
            ranked.append((score_ok, size, mtime, puml, png))

        ranked.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)
        best_puml = ranked[0][3]
        best_png = ranked[0][4]

        target_puml = PUML_DIR / f"{stem}.puml"
        target_png = PNG_DIR / f"{stem}.png"

        # Rename best puml
        if best_puml.resolve() != target_puml.resolve():
            if target_puml.exists():
                target_puml.unlink()
            old = best_puml.name
            best_puml.rename(target_puml)
            renamed_puml += 1
            print(f"PUML: {old} -> {target_puml.name}")

        # Rename best png
        if best_png is not None and best_png.exists():
            if best_png.resolve() != target_png.resolve():
                if target_png.exists():
                    target_png.unlink()
                old = best_png.name
                best_png.rename(target_png)
                renamed_png += 1
                print(f"PNG : {old} -> {target_png.name}")

        # Delete other duplicates
        for _ok, _sz, _mt, puml, png in ranked[1:]:
            if puml.exists() and puml.resolve() != target_puml.resolve():
                print(f"DEL puml: {puml.name}")
                puml.unlink()
                removed_dup += 1
            if png is not None and png.exists() and png.resolve() != target_png.resolve():
                print(f"DEL png : {png.name}")
                png.unlink()
                removed_dup += 1

    # Orphans
    puml_stems = {p.stem for p in PUML_DIR.glob("*.puml")}
    for png in sorted(PNG_DIR.glob("*.png")):
        if png.stem not in puml_stems:
            print(f"ORPHAN png: {png.name}")

    print("---")
    print(f"titles={len(by_title)}")
    print(f"renamed_puml={renamed_puml} renamed_png={renamed_png} removed_dup={removed_dup}")
    print(f"png={len(list(PNG_DIR.glob('*.png')))} puml={len(list(PUML_DIR.glob('*.puml')))}")
    print("sample:")
    for p in sorted(PNG_DIR.glob("*.png"))[:8]:
        print(f"  {p.name}")


if __name__ == "__main__":
    main()
