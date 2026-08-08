# -*- coding: utf-8 -*-
"""Convert scripts/public_structure_only.sql (pg_dump structure) → DBML."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"c:\Capstone2026\su26-sep490_g70")
SQL_PATH = ROOT / "scripts" / "public_structure_only.sql"
OUT_PATH = ROOT / "scripts" / "public_structure_only.dbml"


def strip_public(name: str) -> str:
    name = name.strip().strip('"')
    if name.startswith("public."):
        name = name[7:]
    return name.strip('"')


def map_type(sql_type: str) -> str:
    t = sql_type.strip()
    t = re.sub(r"\s+", " ", t)

    # extensions.vector(1536)
    m = re.match(r"(?:extensions\.)?vector\((\d+)\)", t, re.I)
    if m:
        return f"vector({m.group(1)})"

    replacements = [
        (r"^timestamp\(\d+\) with time zone$", "timestamptz"),
        (r"^timestamp with time zone$", "timestamptz"),
        (r"^timestamp\(\d+\) without time zone$", "timestamp"),
        (r"^timestamp without time zone$", "timestamp"),
        (r"^character varying\((\d+)\)$", r"varchar(\1)"),
        (r"^character varying$", "varchar"),
        (r"^character\((\d+)\)$", r"char(\1)"),
        (r"^double precision$", "float8"),
        (r"^boolean$", "bool"),
        (r"^integer$", "int"),
        (r"^bigint$", "bigint"),
        (r"^smallint$", "smallint"),
        (r"^numeric\((\d+),\s*(\d+)\)$", r"numeric(\1,\2)"),
        (r"^numeric\((\d+)\)$", r"numeric(\1)"),
        (r"^numeric$", "numeric"),
        (r"^text$", "text"),
        (r"^uuid$", "uuid"),
        (r"^jsonb$", "jsonb"),
        (r"^json$", "json"),
        (r"^bytea$", "bytea"),
        (r"^date$", "date"),
        (r"^time with time zone$", "timetz"),
        (r"^time without time zone$", "time"),
        (r"^inet$", "inet"),
        (r"^cidr$", "cidr"),
    ]
    for pat, repl in replacements:
        if re.match(pat, t, re.I):
            return re.sub(pat, repl, t, flags=re.I)
    return t.replace(" ", "_")


def clean_default(expr: str) -> str | None:
    e = expr.strip()
    if not e:
        return None
    # strip ::casts repeatedly
    while True:
        n = re.sub(
            r"::(?:character varying|text|uuid|jsonb|json|boolean|integer|bigint|numeric|timestamp with time zone|timestamp without time zone|timestamp\(\d+\) with time zone)\b",
            "",
            e,
            flags=re.I,
        )
        if n == e:
            break
        e = n
    e = e.strip()
    # unwrap outer quotes for simple literals already quoted
    if e.upper() in ("TRUE", "FALSE", "NULL"):
        return e.lower() if e.upper() != "NULL" else None
    # keep as-is; DBML uses default: 'x' or default: `expr`
    return e


def parse_column_defs(body: str) -> tuple[list[dict], list[str]]:
    """Return columns and table-level CHECK constraint expressions."""
    # Split by commas not inside parentheses
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    for ch in body:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append("".join(buf).strip())

    columns: list[dict] = []
    checks: list[str] = []
    for part in parts:
        if not part:
            continue
        if re.match(r"^CONSTRAINT\s+", part, re.I):
            m = re.search(r"CHECK\s*\((.*)\)\s*$", part, re.I | re.S)
            if m:
                checks.append(re.sub(r"\s+", " ", m.group(1).strip()))
            continue
        if re.match(r"^(PRIMARY KEY|UNIQUE|CHECK|FOREIGN KEY)\b", part, re.I):
            if part.upper().startswith("CHECK"):
                m = re.search(r"CHECK\s*\((.*)\)\s*$", part, re.I | re.S)
                if m:
                    checks.append(re.sub(r"\s+", " ", m.group(1).strip()))
            continue

        # column_name type [NOT NULL] [DEFAULT ...]
        m = re.match(
            r'^"?([a-zA-Z0-9_]+)"?\s+(.+)$',
            part,
            re.S,
        )
        if not m:
            continue
        col_name = m.group(1)
        rest = m.group(2).strip()

        not_null = bool(re.search(r"\bNOT NULL\b", rest, re.I))
        default_m = re.search(r"\bDEFAULT\s+(.+?)(?=\s+NOT NULL|\s+CONSTRAINT|\s*$)", rest, re.I | re.S)
        default = clean_default(default_m.group(1)) if default_m else None

        # type = rest without DEFAULT / NOT NULL / CONSTRAINT
        typ_src = rest
        typ_src = re.sub(r"\bDEFAULT\s+.+?(?=\s+NOT NULL|\s+CONSTRAINT|\s*$)", "", typ_src, flags=re.I | re.S)
        typ_src = re.sub(r"\bNOT NULL\b", "", typ_src, flags=re.I)
        typ_src = re.sub(r"\bCONSTRAINT\s+\S+\s+CHECK\s*\(.*\)\s*$", "", typ_src, flags=re.I | re.S)
        typ_src = re.sub(r"\bCHECK\s*\(.*\)\s*$", "", typ_src, flags=re.I | re.S)
        typ_src = typ_src.strip()

        columns.append(
            {
                "name": col_name,
                "type": map_type(typ_src),
                "not_null": not_null,
                "default": default,
                "pk": False,
                "unique": False,
                "note": None,
            }
        )
    return columns, checks


def parse_sql(sql: str) -> dict:
    tables: dict[str, dict] = {}
    # CREATE TABLE
    for m in re.finditer(
        r"CREATE TABLE public\.([a-zA-Z0-9_]+)\s*\((.*?)\);",
        sql,
        re.S | re.I,
    ):
        tname = m.group(1)
        cols, checks = parse_column_defs(m.group(2))
        tables[tname] = {
            "columns": {c["name"]: c for c in cols},
            "col_order": [c["name"] for c in cols],
            "checks": checks,
            "indexes": [],
            "note": None,
            "pks": [],
            "uniques": [],
        }

    # COMMENT ON TABLE
    for m in re.finditer(
        r"COMMENT ON TABLE public\.([a-zA-Z0-9_]+)\s+IS\s+'((?:[^']|'')*)'\s*;",
        sql,
        re.I,
    ):
        t = m.group(1)
        if t in tables:
            tables[t]["note"] = m.group(2).replace("''", "'")

    # COMMENT ON COLUMN
    for m in re.finditer(
        r"COMMENT ON COLUMN public\.([a-zA-Z0-9_]+)\.([a-zA-Z0-9_]+)\s+IS\s+'((?:[^']|'')*)'\s*;",
        sql,
        re.I,
    ):
        t, c, note = m.group(1), m.group(2), m.group(3).replace("''", "'")
        if t in tables and c in tables[t]["columns"]:
            tables[t]["columns"][c]["note"] = note

    # PRIMARY KEY
    for m in re.finditer(
        r"ALTER TABLE ONLY public\.([a-zA-Z0-9_]+)\s+ADD CONSTRAINT \S+\s+PRIMARY KEY\s*\(([^)]+)\)\s*;",
        sql,
        re.I,
    ):
        t = m.group(1)
        cols = [strip_public(x.strip()) for x in m.group(2).split(",")]
        if t not in tables:
            continue
        tables[t]["pks"] = cols
        if len(cols) == 1 and cols[0] in tables[t]["columns"]:
            tables[t]["columns"][cols[0]]["pk"] = True
        elif len(cols) > 1:
            tables[t]["indexes"].append(
                {"cols": cols, "pk": True, "unique": False, "name": f"{t}_pkey", "type": "btree"}
            )

    # UNIQUE CONSTRAINT
    for m in re.finditer(
        r"ALTER TABLE ONLY public\.([a-zA-Z0-9_]+)\s+ADD CONSTRAINT (\S+)\s+UNIQUE\s*\(([^)]+)\)\s*;",
        sql,
        re.I,
    ):
        t = m.group(1)
        cname = m.group(2)
        cols = [strip_public(x.strip()) for x in m.group(3).split(",")]
        if t not in tables:
            continue
        if len(cols) == 1 and cols[0] in tables[t]["columns"]:
            tables[t]["columns"][cols[0]]["unique"] = True
        else:
            tables[t]["indexes"].append(
                {"cols": cols, "pk": False, "unique": True, "name": cname, "type": "btree"}
            )

    # CREATE INDEX / UNIQUE INDEX
    for m in re.finditer(
        r"CREATE\s+(UNIQUE\s+)?INDEX\s+(\S+)\s+ON\s+public\.([a-zA-Z0-9_]+)\s+USING\s+(\w+)\s*\(([^)]+)\)",
        sql,
        re.I,
    ):
        unique = bool(m.group(1))
        iname = m.group(2)
        t = m.group(3)
        itype = m.group(4)
        raw_cols = m.group(5)
        # strip expressions like lower((email)::text) → email if simple, else keep raw
        cols = []
        for piece in raw_cols.split(","):
            piece = piece.strip()
            cm = re.search(r"([a-zA-Z0-9_]+)(?:\s*(?:ASC|DESC))?$", piece.replace(")", " ").split()[-1] if False else piece)
            # simpler: find identifiers
            ids = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*", piece)
            # filter SQL keywords / functions
            skip = {"lower", "upper", "coalesce", "text", "varchar", "uuid", "public", "asc", "desc", "nulls", "first", "last"}
            ids = [i for i in ids if i.lower() not in skip]
            if ids:
                cols.append(ids[-1] if "lower" in piece.lower() or "upper" in piece.lower() else ids[0])
            else:
                cols.append(piece)
        if t in tables:
            tables[t]["indexes"].append(
                {"cols": cols, "pk": False, "unique": unique, "name": iname, "type": itype}
            )

    # Also CREATE UNIQUE INDEX without USING
    for m in re.finditer(
        r"CREATE\s+(UNIQUE\s+)?INDEX\s+(\S+)\s+ON\s+public\.([a-zA-Z0-9_]+)\s*\(([^)]+)\)\s*;",
        sql,
        re.I,
    ):
        # skip if already captured with USING (same name)
        iname = m.group(2)
        t = m.group(3)
        if t not in tables:
            continue
        if any(ix["name"] == iname for ix in tables[t]["indexes"]):
            continue
        unique = bool(m.group(1))
        cols = [strip_public(x.strip().split()[0]) for x in m.group(4).split(",")]
        tables[t]["indexes"].append(
            {"cols": cols, "pk": False, "unique": unique, "name": iname, "type": "btree"}
        )

    # FOREIGN KEYS
    fks: list[dict] = []
    for m in re.finditer(
        r"ALTER TABLE ONLY public\.([a-zA-Z0-9_]+)\s+"
        r"ADD CONSTRAINT (\S+)\s+FOREIGN KEY\s*\(([^)]+)\)\s+"
        r"REFERENCES public\.([a-zA-Z0-9_]+)\s*\(([^)]+)\)"
        r"(?:\s+ON DELETE (CASCADE|SET NULL|RESTRICT|NO ACTION|SET DEFAULT))?"
        r"(?:\s+ON UPDATE (CASCADE|SET NULL|RESTRICT|NO ACTION|SET DEFAULT))?",
        sql,
        re.I,
    ):
        fks.append(
            {
                "from_table": m.group(1),
                "name": m.group(2),
                "from_cols": [strip_public(x.strip()) for x in m.group(3).split(",")],
                "to_table": m.group(4),
                "to_cols": [strip_public(x.strip()) for x in m.group(5).split(",")],
                "on_delete": (m.group(6) or "").upper() or None,
            }
        )

    return {"tables": tables, "fks": fks}


def escape_note(note: str) -> str:
    return note.replace("\\", "\\\\").replace("'", "\\'")


def format_default(default: str) -> str:
    d = default.strip()
    if re.match(r"^'.*'$", d):
        return d
    if re.match(r"^-?\d+(\.\d+)?$", d):
        return d
    if d.lower() in ("true", "false"):
        return d.lower()
    # function / expression
    return f"`{d}`"


# Domain order for readable ERD on dbdiagram.io
DOMAIN_GROUPS: list[tuple[str, str, str, list[str]]] = [
    # (group_id, title, headercolor, tables)
    (
        "identity_access",
        "1. Identity & Access",
        "#1565C0",
        [
            "accounts",
            "roles",
            "account_roles",
            "user_profiles",
            "device_tokens",
            "audit_logs",
            "data_anonymization_requests",
            "system_policies",
            "school_representative_registration_requests",
        ],
    ),
    (
        "schools_catalog",
        "2. Schools & Tour Catalog",
        "#2E7D32",
        [
            "schools",
            "destinations",
            "activity_templates",
            "tour_packages",
            "tour_package_images",
            "tour_package_itinerary_item",
            "blog_posts",
            "document_metadata",
        ],
    ),
    (
        "booking_contracts",
        "3. Booking & Contracts",
        "#6A1B9A",
        [
            "bookings",
            "booking_versions",
            "contract_templates",
            "contracts",
            "transactions",
        ],
    ),
    (
        "operations_roster",
        "4. Operations & Roster",
        "#E65100",
        [
            "operation_plans",
            "operation_checkpoints",
            "operation_checkpoint_events",
            "operation_plan_items",
            "operation_vehicles",
            "operation_vehicle_rosters",
            "roster_import_batches",
            "booking_roster_students",
            "roster_student_medical",
            "booking_roster_accompanying",
            "authorization_records",
            "tour_closing_checklists",
        ],
    ),
    (
        "parent_field",
        "5. Parent & Field Access",
        "#00838F",
        [
            "parent_invitations",
            "parent_links",
            "trip_field_grants",
        ],
    ),
    (
        "transport_tracking",
        "6. Transport & Tracking",
        "#37474F",
        [
            "transport_providers",
            "vehicles",
            "gps_devices",
            "gps_device_credentials",
            "tracker_assignments",
            "telemetry_events",
            "tracking_alerts",
            "vehicle_journeys",
        ],
    ),
    (
        "attendance_face",
        "7. Attendance & Face",
        "#AD1457",
        [
            "attendance_sessions",
            "attendance_records",
            "face_embedding",
        ],
    ),
    (
        "media_livestream",
        "8. Media & Livestream",
        "#4527A0",
        [
            "tour_media",
            "media_face_matches",
            "livestream_sessions",
            "livestream_session_audiences",
        ],
    ),
    (
        "incidents_notify",
        "9. Incidents & Notifications",
        "#C62828",
        [
            "incident_reports",
            "notifications",
            "notification_recipients",
        ],
    ),
    (
        "ai_assistant",
        "10. AI Assistant",
        "#546E7A",
        [
            "ai_conversation",
            "ai_message",
            "ai_knowledge_chunk",
        ],
    ),
]


def table_order_and_meta() -> tuple[list[str], dict[str, tuple[str, str, str]]]:
    """Return flat table order and map name -> (group_id, title, color)."""
    order: list[str] = []
    meta: dict[str, tuple[str, str, str]] = {}
    for gid, title, color, names in DOMAIN_GROUPS:
        for n in names:
            order.append(n)
            meta[n] = (gid, title, color)
    return order, meta


def emit_table(tname: str, t: dict, color: str | None = None) -> list[str]:
    lines: list[str] = []
    settings_parts: list[str] = []
    if color:
        settings_parts.append(f"headercolor: {color}")
    if t.get("note"):
        settings_parts.append(f"note: '{escape_note(t['note'])}'")
    note_suffix = f" [{', '.join(settings_parts)}]" if settings_parts else ""
    lines.append(f'Table "{tname}"{note_suffix} {{')
    for cname in t["col_order"]:
        c = t["columns"][cname]
        settings: list[str] = []
        if c["pk"]:
            settings.append("pk")
        if c["not_null"]:
            settings.append("not null")
        if c["unique"] and not c["pk"]:
            settings.append("unique")
        if c["default"] is not None:
            settings.append(f"default: {format_default(c['default'])}")
        if c.get("note"):
            settings.append(f"note: '{escape_note(c['note'])}'")
        setting_str = f" [{', '.join(settings)}]" if settings else ""
        lines.append(f'  "{cname}" {c["type"]}{setting_str}')

    if t["checks"]:
        lines.append("")
        lines.append("  Checks {")
        for chk in t["checks"]:
            simplified = chk
            simplified = re.sub(r"::character varying", "", simplified)
            simplified = re.sub(r"::text", "", simplified)
            lines.append(f"    `{simplified}`")
        lines.append("  }")

    idx_lines = []
    for ix in t["indexes"]:
        if len(ix["cols"]) > 1:
            cols_fmt = f"({', '.join(ix['cols'])})"
        else:
            cols_fmt = ix["cols"][0]
        flags = []
        if ix.get("pk"):
            flags.append("pk")
        if ix.get("unique"):
            flags.append("unique")
        if ix.get("type"):
            flags.append(f"type: {ix['type']}")
        if ix.get("name"):
            flags.append(f'name: "{ix["name"]}"')
        flag_str = f" [{', '.join(flags)}]" if flags else ""
        idx_lines.append(f"    {cols_fmt}{flag_str}")
    if idx_lines:
        lines.append("")
        lines.append("  Indexes {")
        lines.extend(idx_lines)
        lines.append("  }")

    lines.append("}")
    lines.append("")
    return lines


def emit_ref(fk: dict) -> str:
    if len(fk["from_cols"]) == 1 and len(fk["to_cols"]) == 1:
        left = f'"{fk["from_table"]}"."{fk["from_cols"][0]}"'
        right = f'"{fk["to_table"]}"."{fk["to_cols"][0]}"'
    else:
        left = f'"{fk["from_table"]}".({", ".join(fk["from_cols"])})'
        right = f'"{fk["to_table"]}".({", ".join(fk["to_cols"])})'
    settings = []
    if fk.get("on_delete"):
        od = fk["on_delete"].lower().replace("_", " ")
        settings.append(f"delete: {od}")
    setting_str = f" [{', '.join(settings)}]" if settings else ""
    name = fk.get("name")
    if name:
        return f'Ref "{name}": {left} > {right}{setting_str}'
    return f"Ref: {left} > {right}{setting_str}"


def emit_dbml(model: dict) -> str:
    tables = model["tables"]
    fks = model["fks"]
    order, meta = table_order_and_meta()

    groups = list(DOMAIN_GROUPS)
    # Any tables not in DOMAIN_GROUPS go to "other" at the end
    known = set(order)
    extras = sorted(n for n in tables if n not in known)
    if extras:
        groups.append(("other", "11. Other", "#9E9E9E", extras))
        for n in extras:
            order.append(n)
            meta[n] = ("other", "11. Other", "#9E9E9E")

    lines: list[str] = [
        "// =====================================================================",
        "// VentourKids — public schema DBML (domain-grouped for dbdiagram.io)",
        "// Source: scripts/public_structure_only.sql",
        "// Paste into https://dbdiagram.io",
        "// Groups: Identity → Catalog → Booking → Ops/Roster → Parent →",
        "//          Transport → Attendance → Media → Incidents → AI",
        "// =====================================================================",
        "",
    ]

    # Emit tables by domain
    for gid, title, color, names in groups:
        present = [n for n in names if n in tables]
        if not present:
            continue
        lines.append("// ---------------------------------------------------------------------")
        lines.append(f"// {title}")
        lines.append("// ---------------------------------------------------------------------")
        lines.append("")
        for tname in present:
            lines.extend(emit_table(tname, tables[tname], color))

    # Refs grouped by from-table domain
    if fks:
        lines.append("// =====================================================================")
        lines.append("// Foreign keys (ordered by source table domain)")
        lines.append("// =====================================================================")
        lines.append("")

        rank = {n: i for i, n in enumerate(order)}

        def fk_sort_key(fk: dict) -> tuple:
            return (
                rank.get(fk["from_table"], 10_000),
                fk["from_table"],
                fk["from_cols"][0] if fk["from_cols"] else "",
                fk.get("name") or "",
            )

        current_group = None
        for fk in sorted(fks, key=fk_sort_key):
            ft = fk["from_table"]
            gtitle = meta.get(ft, (None, "Other", None))[1]
            if gtitle != current_group:
                current_group = gtitle
                lines.append(f"// --- {gtitle} ---")
            lines.append(emit_ref(fk))
        lines.append("")

    # TableGroup blocks — clusters tables visually on dbdiagram canvas
    lines.append("// =====================================================================")
    lines.append("// Table groups (visual clusters on dbdiagram.io)")
    lines.append("// =====================================================================")
    lines.append("")
    for gid, title, _color, names in groups:
        present = [n for n in names if n in tables]
        if not present:
            continue
        lines.append(f"TableGroup {gid} {{")
        for n in present:
            lines.append(f"  {n}")
        lines.append("}")
        lines.append("")

    return "\n".join(lines)


def main() -> None:
    sql = SQL_PATH.read_text(encoding="utf-8")
    model = parse_sql(sql)
    dbml = emit_dbml(model)
    OUT_PATH.write_text(dbml, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    print(f"tables={len(model['tables'])} fks={len(model['fks'])}")
    print(f"bytes={OUT_PATH.stat().st_size} lines={dbml.count(chr(10))+1}")


if __name__ == "__main__":
    main()
