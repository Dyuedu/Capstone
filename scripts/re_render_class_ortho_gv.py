# -*- coding: utf-8 -*-
"""Re-render all class diagrams with Graphviz orthogonal connectors."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"c:\Capstone2026\su26-sep490_g70")
ASSETS = ROOT / "03-Design" / "_sds_docx_assets"
JAR = ASSETS / "plantuml.jar"
DOT = ASSETS / "graphviz" / "Graphviz-12.2.1-win64" / "bin" / "dot.exe"
PUML_CLASS = ASSETS / "puml" / "class"
PNG_CLASS = ASSETS / "png" / "class"
PNG_F71114 = ASSETS / "png" / "features_71_114" / "class"

os.environ["GRAPHVIZ_DOT"] = str(DOT)
os.environ["PATH"] = str(DOT.parent) + os.pathsep + os.environ.get("PATH", "")

INJECT = "skinparam linetype ortho\nskinparam nodesep 120\nskinparam ranksep 140\n"


def patch_puml(text: str) -> str:
    text = re.sub(r"(?m)^!pragma layout\s+\S+\s*\n?", "", text)
    text = re.sub(r"(?m)^skinparam linetype ortho\s*\n?", "", text)
    text = re.sub(r"(?m)^skinparam nodesep .*\n?", "", text)
    text = re.sub(r"(?m)^skinparam ranksep .*\n?", "", text)
    if text.lstrip().startswith("@startuml"):
        text = re.sub(r"^@startuml\s*\n", "@startuml\n" + INJECT, text, count=1, flags=re.M)
    else:
        text = "@startuml\n" + INJECT + text
    return text


def kill_process_tree(pid: int) -> None:
    try:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(pid)],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except Exception:
        pass


def render_one(puml: Path, out: Path, timeout: int = 90) -> tuple[bool, str]:
    cmd = [
        "java",
        "-Djava.awt.headless=true",
        "-jar",
        str(JAR),
        "-tpng",
        "-charset",
        "UTF-8",
        "-graphvizdot",
        str(DOT),
        str(puml),
    ]
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=os.environ.copy(),
    )
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        kill_process_tree(proc.pid)
        try:
            proc.communicate(timeout=10)
        except Exception:
            pass
        return False, "timeout"

    produced = puml.with_suffix(".png")
    if produced.exists() and produced.stat().st_size > 500:
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists() and out.resolve() != produced.resolve():
            out.unlink()
        if produced.resolve() != out.resolve():
            produced.replace(out)
        else:
            # already in place
            pass
        return True, "ok"
    err = (stderr or stdout or "").strip()[:400]
    return False, err or f"exit={proc.returncode}"


def main() -> None:
    assert DOT.exists(), DOT
    assert JAR.exists(), JAR
    pumls = sorted(PUML_CLASS.glob("*.puml"))
    # skip temp test files
    pumls = [p for p in pumls if not p.name.startswith("_")]
    # Prefer stems already in features_71_114; also derive from matching sequence assets
    f71 = {p.stem for p in PNG_F71114.glob("*.png")}
    seq71 = ASSETS / "png" / "features_71_114" / "sequence"
    if seq71.exists():
        f71 |= {
            s.name.replace("_Sequence_Diagram.png", "_Class_Diagram")
            for s in seq71.glob("*_Sequence_Diagram.png")
        }
    print(f"dot={DOT}")
    print(f"puml={len(pumls)} features71_stems={len(f71)}", flush=True)

    ok = fail = 0
    fails: list[str] = []
    for i, puml in enumerate(pumls, 1):
        text = patch_puml(puml.read_text(encoding="utf-8"))
        puml.write_text(text, encoding="utf-8")
        stem = puml.stem
        out = (PNG_F71114 / f"{stem}.png") if stem in f71 else (PNG_CLASS / f"{stem}.png")

        if i == 1 or i % 10 == 0 or i == len(pumls):
            print(f"[{i}/{len(pumls)}] {stem}", flush=True)

        success, msg = render_one(puml, out)
        if success:
            ok += 1
        else:
            fail += 1
            fails.append(f"{stem}: {msg}")
            print(f"FAIL {stem}: {msg}", flush=True)

    print(f"DONE ok={ok} fail={fail}", flush=True)
    for line in fails:
        print(f"  - {line}", flush=True)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
