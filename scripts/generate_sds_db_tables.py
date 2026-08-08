#!/usr/bin/env python3
"""Parse public_backup.sql and generate SDS table markdown + JSON index."""
from __future__ import annotations

import json
import re
from pathlib import Path

SQL_PATH = Path(r"c:\Capstone2026\su26-sep490_g70\scripts\public_backup.sql")
MD_PATH = Path(r"c:\Capstone2026\su26-sep490_g70\03-Design\_sds_db_tables_fragment.md")
JSON_PATH = Path(r"c:\Capstone2026\su26-sep490_g70\03-Design\_sds_table_list.json")


def split_sql_list(s: str) -> list[str]:
    """Split on top-level commas (respect parentheses)."""
    parts: list[str] = []
    depth = 0
    start = 0
    for i, ch in enumerate(s):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append(s[start:i].strip())
            start = i + 1
    tail = s[start:].strip()
    if tail:
        parts.append(tail)
    return parts


def parse_columns(body: str) -> list[dict]:
    cols: list[dict] = []
    for item in split_sql_list(body):
        item = item.strip()
        if not item:
            continue
        # Skip table-level constraints
        if re.match(
            r"(?i)^(CONSTRAINT|PRIMARY\s+KEY|FOREIGN\s+KEY|UNIQUE|CHECK|EXCLUDE)\b",
            item,
        ):
            continue
        m = re.match(
            r'^"?([a-zA-Z_][\w]*)"?\s+(.+)$',
            item,
            re.S,
        )
        if not m:
            continue
        name = m.group(1)
        rest = m.group(2).strip()
        # Strip trailing inline CONSTRAINT / CHECK fragments from column line if any
        # Type is everything until DEFAULT/NOT NULL/NULL/CONSTRAINT/CHECK/COLLATE/GENERATED
        type_m = re.match(
            r"^((?:[a-zA-Z_][\w]*(?:\s+with\s+time\s+zone|\s+without\s+time\s+zone)?)"
            r"(?:\s*\([^)]*\))?|(?:double\s+precision)|(?:character\s+varying(?:\s*\([^)]*\))?)"
            r"|(?:timestamp(?:\s+with\s+time\s+zone|\s+without\s+time\s+zone)?)"
            r"|(?:time(?:\s+with\s+time\s+zone|\s+without\s+time\s+zone)?)"
            r"|(?:bit\s+varying(?:\s*\([^)]*\))?)"
            r"|(?:double\s+precision)"
            r"|[a-zA-Z_][\w]*(?:\s*\([^)]*\))?)"
            r"(?:\s*\[\])?",
            rest,
            re.I,
        )
        if type_m:
            col_type = re.sub(r"\s+", " ", type_m.group(0).strip())
        else:
            # fallback: first tokens
            col_type = rest.split()[0]
        not_null = bool(re.search(r"\bNOT\s+NULL\b", rest, re.I))
        cols.append({"name": name, "type": col_type, "not_null": not_null})
    return cols


def snake_to_words(name: str) -> str:
    words = name.replace("-", "_").split("_")
    words = [w for w in words if w]
    if not words:
        return name
    # Keep common acronyms upper
    acronyms = {"id", "pk", "fk", "uuid", "url", "uri", "api", "gps", "ai", "otp", "qr"}
    out = []
    for w in words:
        lw = w.lower()
        if lw in acronyms:
            out.append(lw.upper() if lw != "id" else "ID")
        else:
            out.append(w.capitalize())
    return " ".join(out)


def describe(col_name: str, is_pk: bool, fk_ref: str | None) -> str:
    if is_pk and (col_name == "id" or col_name.endswith("_id") is False and col_name == "id"):
        return "Primary key"
    if is_pk and col_name == "id":
        return "Primary key"
    if is_pk and not fk_ref:
        # composite PK column
        if col_name == "id" or re.fullmatch(r"id", col_name):
            return "Primary key"
        # still primary key part
        if col_name.endswith("_id") and not fk_ref:
            pass
        if not fk_ref and (col_name == "id" or len([c for c in [col_name] if c == "id"])):
            return "Primary key"
    if is_pk and not fk_ref:
        if col_name == "id":
            return "Primary key"
        # sole or part of PK without being FK
        return "Primary key" if col_name == "id" else f"{snake_to_words(col_name)} (primary key)"
    if fk_ref:
        table = fk_ref.split(".", 1)[0]
        return f"Foreign key to {table}"
    if is_pk:
        return "Primary key"
    # sensible defaults by suffix/prefix
    n = col_name.lower()
    if n == "id":
        return "Primary key"
    if n.endswith("_at"):
        return f"{snake_to_words(n[:-3])} timestamp"
    if n.endswith("_on"):
        return f"{snake_to_words(n[:-3])} date"
    if n in ("created_at", "updated_at", "deleted_at"):
        return snake_to_words(n)
    if n.endswith("_hash"):
        return f"{snake_to_words(n[:-5])} hash"
    if n.endswith("_code"):
        return f"{snake_to_words(n[:-5])} code"
    if n.endswith("_status") or n == "status":
        return "Status"
    if n.endswith("_count"):
        return f"{snake_to_words(n[:-6])} count"
    if n.startswith("is_") or n.startswith("has_") or n.startswith("must_"):
        return snake_to_words(n)
    return snake_to_words(n)


def describe_final(col_name: str, is_pk: bool, fk_ref: str | None) -> str:
    if is_pk and col_name == "id":
        return "Primary key"
    if fk_ref:
        table = fk_ref.split(".", 1)[0]
        return f"Foreign key to {table}"
    if is_pk:
        # composite PK without FK
        if col_name == "id":
            return "Primary key"
        return f"{snake_to_words(col_name)} (primary key)"
    return describe(col_name, False, None)


def main() -> None:
    text = SQL_PATH.read_text(encoding="utf-8", errors="replace")

    # CREATE TABLE blocks
    create_re = re.compile(
        r"CREATE TABLE public\.(\w+)\s*\((.*?)\);",
        re.S,
    )
    tables: list[tuple[str, list[dict]]] = []
    for m in create_re.finditer(text):
        tname = m.group(1)
        cols = parse_columns(m.group(2))
        tables.append((tname, cols))

    # Constraints after CREATE (ALTER TABLE)
    pk: dict[str, set[str]] = {}
    unique: dict[str, set[str]] = {}
    fk: dict[str, dict[str, str]] = {}  # table -> col -> ref_table.ref_col

    alter_pk = re.compile(
        r"ALTER TABLE ONLY public\.(\w+)\s*\n\s+ADD CONSTRAINT \w+ PRIMARY KEY \(([^)]+)\)",
        re.M,
    )
    alter_uq = re.compile(
        r"ALTER TABLE ONLY public\.(\w+)\s*\n\s+ADD CONSTRAINT \w+ UNIQUE \(([^)]+)\)",
        re.M,
    )
    alter_fk = re.compile(
        r"ALTER TABLE ONLY public\.(\w+)\s*\n\s+ADD CONSTRAINT \w+ FOREIGN KEY \(([^)]+)\) "
        r"REFERENCES public\.(\w+)\(([^)]+)\)",
        re.M,
    )

    for m in alter_pk.finditer(text):
        t = m.group(1)
        cols = [c.strip().strip('"') for c in m.group(2).split(",")]
        pk.setdefault(t, set()).update(cols)

    for m in alter_uq.finditer(text):
        t = m.group(1)
        cols = [c.strip().strip('"') for c in m.group(2).split(",")]
        unique.setdefault(t, set()).update(cols)

    for m in alter_fk.finditer(text):
        t = m.group(1)
        local = [c.strip().strip('"') for c in m.group(2).split(",")]
        ref_t = m.group(3)
        remote = [c.strip().strip('"') for c in m.group(4).split(",")]
        mapping = fk.setdefault(t, {})
        for lc, rc in zip(local, remote):
            # Prefer first mapping if duplicate (unlikely)
            mapping.setdefault(lc, f"{ref_t}.{rc}")

    # Also UNIQUE INDEX sometimes? User asked for unique constraint - ALTER UNIQUE is enough.
    # Create unique indexes like CREATE UNIQUE INDEX ... ON public.t (cols)
    uq_idx = re.compile(
        r"CREATE UNIQUE INDEX \w+ ON public\.(\w+) USING \w+ \(([^)]+)\)",
        re.M,
    )
    for m in uq_idx.finditer(text):
        t = m.group(1)
        # skip expression indexes with operators
        raw = m.group(2)
        if "(" in raw and ")" not in raw.split(",")[0]:
            continue
        cols = []
        for part in raw.split(","):
            part = part.strip()
            cm = re.match(r'^"?([a-zA-Z_][\w]*)"?', part)
            if cm:
                cols.append(cm.group(1))
        if cols:
            unique.setdefault(t, set()).update(cols)

    lines: list[str] = []
    table_names: list[str] = []

    for idx, (tname, cols) in enumerate(tables, start=1):
        table_names.append(tname)
        lines.append(f"### 1.3.{idx} `{tname}`")
        lines.append("")
        lines.append("| No | Field | PK | FK | UN | NN | Description |")
        lines.append("|---:|---|---|---|---|---|---|")
        pk_cols = pk.get(tname, set())
        uq_cols = unique.get(tname, set())
        fk_map = fk.get(tname, {})

        for i, col in enumerate(cols, start=1):
            cname = col["name"]
            is_pk = cname in pk_cols
            fk_ref = fk_map.get(cname)
            is_un = cname in uq_cols
            is_nn = col["not_null"] or is_pk  # PK implies NN in PG, but dump usually has NOT NULL

            pk_cell = "Y" if is_pk else ""
            fk_cell = fk_ref if fk_ref else ""
            un_cell = "Y" if is_un else ""
            nn_cell = "Y" if is_nn else ""
            desc = describe_final(cname, is_pk, fk_ref)

            # Escape pipes in cells
            def esc(s: str) -> str:
                return s.replace("|", "\\|")

            lines.append(
                f"| {i} | {esc(cname)} | {pk_cell} | {esc(fk_cell)} | {un_cell} | {nn_cell} | {esc(desc)} |"
            )
        lines.append("")

    MD_PATH.parent.mkdir(parents=True, exist_ok=True)
    MD_PATH.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    JSON_PATH.write_text(
        json.dumps({"tables": table_names, "count": len(table_names)}, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Tables generated: {len(table_names)}")
    print(f"Markdown: {MD_PATH}")
    print(f"JSON: {JSON_PATH}")
    # sanity: first and last section headers
    print("First:", table_names[0] if table_names else None)
    print("Last:", table_names[-1] if table_names else None)


if __name__ == "__main__":
    main()
