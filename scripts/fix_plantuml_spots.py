# -*- coding: utf-8 -*-
"""Fix PlantUML class diagram interface/class spots in SDS markdown + update generator."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"c:\Capstone2026\su26-sep490_g70")
MD = ROOT / "03-Design" / "Report4_Software_Design_Specification.md"
GEN = ROOT / "scripts" / "generate_sds_specification_v2.py"

CONCRETE_SERVICES = {
    "AuthService",
    "AnonymizationService",
    "ParentConsentInvitationService",
    "FaceConsentDeadlineService",
    "ConsentGateService",
    "NotificationService",
    "TelemetryIngestService",
    "AttendanceSessionService",
    "FaceVectorService",
    "TourMediaService",
    "DeviceRegistryService",
    "TrackerAssignmentService",
    "RosterImportService",
    "RosterStudentCommandService",
    "RosterStudentMedicalService",
    "BookingRosterAccompanyingService",
    "GuideAssignmentBoardService",
    "TrackingRealtimeTicketService",
    "TrackingSnapshotService",
    "OperationPlanReadyValidator",
    "ProfileService",
}

REAL_INTERFACES = {
    "BookingService",
    "BookingVersionService",
    "ContractService",
    "OperationPlanService",
    "OperationVehicleService",
    "OperationPrepTaskService",
    "OperationPlanInsuranceService",
    "IncidentService",
    "BlogPostService",
    "TourPackageService",
    "PublicTourPackageService",
    "DestinationService",
    "ActivityService",
    "TourGuideService",
    "TransportProviderService",
    "VehicleService",
    "TrackerService",
    "ContractStorageService",
    "MediaStorageService",
    "OperationPlanDocumentStorageService",
}

STEREO_COLORS = {
    "controller": "#C8E6C9",
    "service": "#FFF9C4",
    "repository": "#FFE0B2",
    "dto": "#E1BEE7",
    "entity": "#BBDEFB",
    "component": "#F5F5F5",
    "mqtt": "#B2EBF2",
    "integration": "#B2EBF2",
    "scheduler": "#F5F5F5",
    "validator": "#F5F5F5",
}

CLASS_DECL_RE = re.compile(
    r"^(?P<indent>\s*)(?P<kind>interface|class)\s+(?P<name>[^\s{<]+(?:\s*/\s*[^\s{<]+)?)\s*<<(?P<stereo>[^>]+)>>\s*\{",
    re.M,
)


def normalize_stereo_token(raw: str) -> tuple[str | None, str | None]:
    """Return (spot_letter, stereotype_word) from existing <<...>> content."""
    s = raw.strip()
    # Already spotted: (I,#...) or (C,#COLOR) word
    m = re.match(r"\(\s*([IC])\s*,\s*([^)]+)\)\s*(.*)$", s)
    if m:
        letter, _color, rest = m.group(1), m.group(2).strip(), m.group(3).strip()
        word = rest.split()[0] if rest else None
        return letter, word
    # Plain stereotype word
    word = s.strip()
    return None, word if word else None


def format_interface(name: str) -> str:
    return f"interface {name} << (I,#B3E5FC) >> {{"


def format_class(name: str, stereo: str | None) -> str:
    if not stereo or stereo == "interface":
        # default concrete class without stereo — still use C spot as service-ish unknown
        return f"class {name} {{"
    color = STEREO_COLORS.get(stereo, "#EEEEEE")
    return f"class {name} << (C,{color}) {stereo} >> {{"


def extract_type_block(body: str, kind: str, name: str) -> tuple[str, str, str] | None:
    """Return (full_match, header_line, inner) for class/interface NAME { ... }"""
    pat = re.compile(
        rf"(?P<full>^(?P<header>\s*{kind}\s+{re.escape(name)}\s*<<[^>]+>>\s*\{{)\n(?P<inner>.*?)^\}})",
        re.M | re.S,
    )
    m = pat.search(body)
    if not m:
        return None
    return m.group("full"), m.group("header"), m.group("inner")


def remove_type_block(body: str, kind: str, name: str) -> str:
    pat = re.compile(
        rf"^\s*{kind}\s+{re.escape(name)}\s*<<[^>]+>>\s*\{{.*?\n\}}\n?",
        re.M | re.S,
    )
    return pat.sub("", body, count=1)


def rewrite_relations_for_concrete(body: str, name: str) -> str:
    impl = f"{name}Impl"
    # Remove implements
    body = re.sub(rf"^\s*{re.escape(impl)}\s*\.\.\|>\s*{re.escape(name)}\s*\n", "", body, flags=re.M)
    body = re.sub(rf"^\s*{re.escape(name)}\s*\.\.\|>\s*{re.escape(name)}\s*\n", "", body, flags=re.M)
    # Retarget Impl -> concrete name in relations (but not inside type decls already removed)
    # Only replace on relation lines (not containing {)
    lines = []
    for line in body.splitlines(keepends=True):
        if "{" in line or line.strip().startswith(("interface ", "class ", "title ", "skinparam ", "@")):
            lines.append(line)
            continue
        if impl in line:
            line = line.replace(impl, name)
        lines.append(line)
    return "".join(lines)


def fix_class_diagram(block: str) -> str:
    # Only class diagrams
    if "Class Diagram" not in block.split("\n", 3)[1] if "\n" in block else block:
        # check title line
        tm = re.search(r"^title (.+)$", block, re.M)
        if not tm or "Class Diagram" not in tm.group(1):
            return block

    body = block

    # 6. Remove broken slash class if BookingService interface + Impl exist
    if re.search(r"class\s+\w+\s*/\s*\w+\s*<<", body):
        for m in list(re.finditer(r"class\s+(\w+)\s*/\s*(\w+)\s*<<[^>]+>>\s*\{.*?\n\}", body, re.S)):
            left, right = m.group(1), m.group(2)
            has_iface = re.search(rf"interface\s+{re.escape(left)}\s*<<", body) is not None
            has_impl = re.search(rf"class\s+{re.escape(right)}\s*<<", body) is not None
            if has_iface and has_impl:
                body = body[: m.start()] + body[m.end() :].lstrip("\n")
            else:
                # replace with proper interface + impl stubs — unlikely needed
                body = body[: m.start()] + body[m.end() :].lstrip("\n")

    # Collect declarations
    decls = list(CLASS_DECL_RE.finditer(body))
    # Process from end to preserve indices
    concrete_converted: set[str] = set()

    # First pass: identify concrete interfaces to convert
    for m in decls:
        kind = m.group("kind")
        name_raw = m.group("name").strip()
        if " / " in name_raw or "/" in name_raw:
            continue
        name = name_raw
        letter, word = normalize_stereo_token(m.group("stereo"))

        if name in CONCRETE_SERVICES and (kind == "interface" or word == "interface"):
            concrete_converted.add(name)

    # Convert concrete interfaces -> class, merge/remove Impl
    for name in sorted(concrete_converted):
        impl = f"{name}Impl"
        iface_block = extract_type_block(body, "interface", name)
        # stereo might already be weird; also try class with interface stereo — skip
        impl_block = extract_type_block(body, "class", impl)

        stereo = "component" if name == "OperationPlanReadyValidator" else "service"
        # Prefer methods/attrs from Impl if present, else from interface
        inner = ""
        if impl_block:
            inner = impl_block[2]
        elif iface_block:
            inner = iface_block[2]

        # Remove both blocks
        if iface_block:
            body = remove_type_block(body, "interface", name)
        # If already a class with same name somehow
        if extract_type_block(body, "class", name):
            # keep existing class, just will reformat later
            pass
        else:
            # insert concrete class after controller if possible, else after skinparams
            new_decl = format_class(name, stereo) + "\n" + inner.rstrip() + "\n}\n"
            # place where interface was — after first skinparam block end / before first remaining class
            # Find insertion: after last skinparam line
            skin_matches = list(re.finditer(r"^skinparam .+$", body, re.M))
            if skin_matches:
                ins = skin_matches[-1].end()
                body = body[:ins] + "\n" + new_decl + body[ins:]
            else:
                body = new_decl + body

        if impl_block:
            body = remove_type_block(body, "class", impl)

        body = rewrite_relations_for_concrete(body, name)

    # OperationPlanReadyValidator: ensure component stereo (may already be class)
    # Second pass: rewrite all remaining declarations' stereotypes
    def repl_decl(m: re.Match) -> str:
        kind = m.group("kind")
        name_raw = m.group("name").strip()
        if " / " in name_raw or "/" in name_raw:
            # leftover slash — drop by converting later? keep skip
            left = name_raw.split("/")[0].strip()
            return format_class(left, "service")
        name = name_raw
        letter, word = normalize_stereo_token(m.group("stereo"))

        # Concrete forced class
        if name in CONCRETE_SERVICES:
            stereo = "component" if name == "OperationPlanReadyValidator" else "service"
            if word in STEREO_COLORS and word not in ("interface",):
                stereo = word
            return format_class(name, stereo)

        # Real interface or kind interface
        if kind == "interface" or word == "interface" or name in REAL_INTERFACES:
            return format_interface(name)

        # Regular class with stereotype
        if word and word != "interface":
            return format_class(name, word)

        return f"{kind} {name} {{"

    body = CLASS_DECL_RE.sub(repl_decl, body)

    # Cleanup duplicate blank lines (max 2)
    body = re.sub(r"\n{3,}", "\n\n", body)
    return body


def fix_markdown(text: str) -> str:
    def repl(m: re.Match) -> str:
        block = m.group(0)
        if re.search(r"^title .*\bClass Diagram\b", block, re.M):
            return fix_class_diagram(block)
        return block

    return re.sub(r"@startuml.*?@enduml", repl, text, flags=re.S)


def add_roc(text: str) -> str:
    line = (
        "| 07/08/2026 | M | G70 | Fix PlantUML interface spot (I) vs class spot (C); "
        "align interface vs concrete service with codebase. |"
    )
    if "Fix PlantUML interface spot (I) vs class spot (C)" in text:
        return text
    # Insert after last ROC table row before blank/note
    m = re.search(
        r"(\| 07/08/2026 \| M \| G70 \| Upgrade SDS diagrams \(v2\):[^\n]+\|\n)",
        text,
    )
    if m:
        return text[: m.end()] + line + "\n" + text[m.end() :]
    # Fallback: before *A - Added
    m = re.search(r"(\n\*A - Added;)", text)
    if m:
        return text[: m.start()] + "\n" + line + text[m.start() :]
    return text


def patch_generator(src: str) -> str:
    # Replace class_diagram_full function
    new_fn = '''def class_diagram_full(title: str, classes: list[dict], relations: list[str] | None = None) -> str:
    stereo_colors = {
        "controller": "#C8E6C9",
        "service": "#FFF9C4",
        "repository": "#FFE0B2",
        "dto": "#E1BEE7",
        "entity": "#BBDEFB",
        "component": "#F5F5F5",
        "mqtt": "#B2EBF2",
        "integration": "#B2EBF2",
        "scheduler": "#F5F5F5",
        "validator": "#F5F5F5",
    }
    lines = [
        "@startuml",
        f"title {title}",
        "skinparam classAttributeIconSize 0",
        "skinparam shadowing false",
        "skinparam classFontStyle bold",
    ]
    for c in classes:
        kind = c.get("kind") or ("interface" if c.get("stereotype") == "interface" else "class")
        name = c["name"]
        stereo = c.get("stereotype")
        if kind == "interface" or stereo == "interface":
            lines.append(f"interface {name} << (I,#B3E5FC) >> {{")
        else:
            word = stereo if stereo and stereo != "interface" else None
            if word:
                color = stereo_colors.get(word, "#EEEEEE")
                lines.append(f"class {name} << (C,{color}) {word} >> {{")
            else:
                lines.append(f"class {name} {{")
        for a in c.get("attrs") or []:
            lines.append(f"  {a}")
        if (c.get("attrs") or []) and (c.get("methods") or []):
            lines.append("  --")
        for m in c.get("methods") or []:
            ms = str(m)
            lines.append(f"  +{ms}" if not ms.startswith(("+", "-", "#", "~")) else f"  {ms}")
        lines.append("}")
    for r in relations or []:
        lines.append(r)
    lines.append("@enduml")
    return "\\n".join(lines)
'''

    src = re.sub(
        r"def class_diagram_full\(title: str, classes: list\[dict\], relations: list\[str\] \| None = None\) -> str:.*?return \"\\n\"\.join\(lines\)\n",
        new_fn + "\n",
        src,
        count=1,
        flags=re.S,
    )

    # Insert REAL_INTERFACES + CONCRETE_SERVICES near enrich_feature if missing
    constants = '''
REAL_INTERFACES = {
    "BookingService", "BookingVersionService", "ContractService", "OperationPlanService",
    "OperationVehicleService", "OperationPrepTaskService", "OperationPlanInsuranceService",
    "IncidentService", "BlogPostService", "TourPackageService", "PublicTourPackageService",
    "DestinationService", "ActivityService", "TourGuideService", "TransportProviderService",
    "VehicleService", "TrackerService", "ContractStorageService", "MediaStorageService",
    "OperationPlanDocumentStorageService",
}

CONCRETE_SERVICES = {
    "AuthService", "AnonymizationService", "ParentConsentInvitationService",
    "FaceConsentDeadlineService", "ConsentGateService", "NotificationService",
    "TelemetryIngestService", "AttendanceSessionService", "FaceVectorService",
    "TourMediaService", "DeviceRegistryService", "TrackerAssignmentService",
    "RosterImportService", "RosterStudentCommandService", "RosterStudentMedicalService",
    "BookingRosterAccompanyingService", "GuideAssignmentBoardService",
    "TrackingRealtimeTicketService", "TrackingSnapshotService",
    "OperationPlanReadyValidator", "ProfileService",
}

'''
    if "REAL_INTERFACES" not in src:
        src = src.replace(
            "def enrich_feature(feat: dict) -> dict:",
            constants + "def enrich_feature(feat: dict) -> dict:",
        )

    # Replace enrich_feature body for interface conversion logic — surgical replace of the block
    old_iface_block = '''    # Ensure interface for primary service
    iface = svc
    impl = f"{svc}Impl" if not svc.endswith("Impl") else svc
    if iface.endswith("Impl"):
        iface = svc[:-4] if svc.endswith("Impl") else svc
        impl = svc

    converted_attrs = []
    converted_methods = []
    # Normalize: if only Impl present without interface name in iface
    if not any(c["name"] == iface and c.get("stereotype") == "interface" for c in classes):
        # Convert existing XxxService class to interface if stereotype service without Impl
        for c in classes:
            if c["name"] == iface and c.get("stereotype") in ("service", None) and "Impl" not in c["name"]:
                converted_attrs = list(c.get("attrs") or [])
                converted_methods = list(c.get("methods") or [])
                c["stereotype"] = "interface"
                c["kind"] = "interface"
                c["attrs"] = []  # interfaces expose methods, not injected fields
                break
        else:
            # pull methods from impl if present
            impl_methods = []
            for c in classes:
                if c["name"] == impl or (c["name"].endswith("ServiceImpl") and svc in c["name"]):
                    impl_methods = list(c.get("methods") or [])
                    break
            if not impl_methods:
                impl_methods = [feat.get("svc_call", "execute(...)")]
            classes.insert(0, {
                "name": iface,
                "stereotype": "interface",
                "kind": "interface",
                "methods": [m.split("(")[0] + "(...)" if "(" in str(m) else str(m) for m in impl_methods[:12]],
            })
            names.add(iface)
            converted_methods = impl_methods

    # Ensure Impl exists with real methods/deps
    if not any(c["name"] == impl for c in classes):
        methods = converted_methods or [feat.get("svc_call", "execute")]
        attrs = converted_attrs or [f"-repository: {repo}"]
        classes.append({"name": impl, "stereotype": "service", "attrs": attrs, "methods": methods})
    else:
        for c in classes:
            if c["name"] == impl:
                if converted_methods and len(c.get("methods") or []) < 2:
                    c["methods"] = converted_methods
                if converted_attrs and not c.get("attrs"):
                    c["attrs"] = converted_attrs
                break
'''

    new_iface_block = '''    # Ensure interface OR concrete service for primary service
    iface = svc
    impl = f"{svc}Impl" if not svc.endswith("Impl") else svc
    if iface.endswith("Impl"):
        iface = svc[:-4] if svc.endswith("Impl") else svc
        impl = svc

    # Only treat as Java interface when in REAL_INTERFACES, or when both Xxx + XxxImpl exist in classes
    has_iface_name = any(c["name"] == iface for c in classes)
    has_impl_name = any(c["name"] == impl for c in classes)
    is_real_interface = (
        iface in REAL_INTERFACES
        or (has_iface_name and has_impl_name and iface not in CONCRETE_SERVICES)
    ) and iface not in CONCRETE_SERVICES

    converted_attrs = []
    converted_methods = []

    if is_real_interface:
        # Normalize: ensure interface + Impl
        if not any(c["name"] == iface and (c.get("stereotype") == "interface" or c.get("kind") == "interface") for c in classes):
            for c in classes:
                if c["name"] == iface and c.get("stereotype") in ("service", None) and "Impl" not in c["name"]:
                    converted_attrs = list(c.get("attrs") or [])
                    converted_methods = list(c.get("methods") or [])
                    c["stereotype"] = "interface"
                    c["kind"] = "interface"
                    c["attrs"] = []
                    break
            else:
                impl_methods = []
                for c in classes:
                    if c["name"] == impl or (c["name"].endswith("ServiceImpl") and svc in c["name"]):
                        impl_methods = list(c.get("methods") or [])
                        break
                if not impl_methods:
                    impl_methods = [feat.get("svc_call", "execute(...)")]
                classes.insert(0, {
                    "name": iface,
                    "stereotype": "interface",
                    "kind": "interface",
                    "methods": [m.split("(")[0] + "(...)" if "(" in str(m) else str(m) for m in impl_methods[:12]],
                })
                names.add(iface)
                converted_methods = impl_methods

        if not any(c["name"] == impl for c in classes):
            methods = converted_methods or [feat.get("svc_call", "execute")]
            attrs = converted_attrs or [f"-repository: {repo}"]
            classes.append({"name": impl, "stereotype": "service", "attrs": attrs, "methods": methods})
        else:
            for c in classes:
                if c["name"] == impl:
                    if converted_methods and len(c.get("methods") or []) < 2:
                        c["methods"] = converted_methods
                    if converted_attrs and not c.get("attrs"):
                        c["attrs"] = converted_attrs
                    break
    else:
        # Concrete service class — do NOT invent interface/Impl
        impl = iface  # relations use concrete class
        for c in classes:
            if c["name"] == iface:
                if c.get("stereotype") == "interface" or c.get("kind") == "interface":
                    c["stereotype"] = "component" if iface == "OperationPlanReadyValidator" else "service"
                    c["kind"] = "class"
                else:
                    c.setdefault("stereotype", "component" if iface == "OperationPlanReadyValidator" else "service")
                    c["kind"] = "class"
                break
        else:
            classes.insert(0, {
                "name": iface,
                "stereotype": "component" if iface == "OperationPlanReadyValidator" else "service",
                "kind": "class",
                "attrs": [f"-repository: {repo}"],
                "methods": [feat.get("svc_call", "execute")],
            })
            names.add(iface)
        # Drop fake Impl if present for concrete services
        classes[:] = [c for c in classes if c["name"] != f"{iface}Impl"]
'''

    if old_iface_block not in src:
        print("WARNING: old enrich_feature iface block not found exactly — trying flexible patch")
    else:
        src = src.replace(old_iface_block, new_iface_block, 1)

    # Fix relation building: only add Impl ..|> iface when real interface
    old_rel = '''    # Validators / state machines already in classes — keep associations
    # Rebuild relations richly
    new_rels = []
    new_rels.append(f"{impl} ..|> {iface}")
    new_rels.append(f"{ctrl} --> {iface}")
'''
    new_rel = '''    # Validators / state machines already in classes — keep associations
    # Rebuild relations richly
    new_rels = []
    if is_real_interface and impl != iface:
        new_rels.append(f"{impl} ..|> {iface}")
    new_rels.append(f"{ctrl} --> {iface}")
'''
    if old_rel in src:
        src = src.replace(old_rel, new_rel, 1)
    else:
        print("WARNING: relation block not found")

    return src


def verify(text: str) -> None:
    blocks = re.findall(r"@startuml\ntitle .+? Class Diagram.*?@enduml", text, re.S)
    joined = "\n".join(blocks)
    i_spot = len(re.findall(r"interface\s+\w+\s*<<\s*\(I,", joined))
    bad_iface = len(re.findall(r"interface\s+\w+\s*<<interface>>", joined))
    c_spot = len(re.findall(r"class\s+\w+\s*<<\s*\(C,", joined))
    plain_ctrl = len(re.findall(r"class\s+\w+\s*<<controller>>", joined))
    slash = re.findall(r"class\s+\w+\s*/\s*\w+", joined)
    print("class diagram blocks:", len(blocks))
    print("interface << (I, :", i_spot)
    print("interface <<interface>>:", bad_iface)
    print("class << (C, :", c_spot)
    print("class <<controller>> (plain):", plain_ctrl)
    print("slash classes:", slash)

    for title in ["Create Booking Class Diagram", "Lock Operation Plan to READY Class Diagram"]:
        m = re.search(rf"@startuml\ntitle {re.escape(title)}.*?@enduml", text, re.S)
        print("\n====", title, "====")
        if m:
            # print header lines (decls only)
            for line in m.group(0).splitlines():
                if line.startswith(("title ", "interface ", "class ", "@")) or line.startswith("skinparam"):
                    print(line)
                if line.startswith("@enduml"):
                    break


def main() -> None:
    text = MD.read_text(encoding="utf-8")
    text2 = fix_markdown(text)
    text2 = add_roc(text2)
    MD.write_text(text2, encoding="utf-8", newline="\n")
    print("Wrote", MD)

    gen = GEN.read_text(encoding="utf-8")
    gen2 = patch_generator(gen)
    GEN.write_text(gen2, encoding="utf-8", newline="\n")
    print("Wrote", GEN)

    verify(text2)


if __name__ == "__main__":
    main()
