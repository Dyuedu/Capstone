#!/usr/bin/env python3
"""Fix Auth PlantUML class diagrams: AuthService is a concrete service, not an interface."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SDS_PATH = ROOT / "03-Design" / "Report4_Software_Design_Specification.md"

AUTH_SERVICE_CLASS = """class AuthService <<service>> {
  -accountRepository: AccountRepository
  -passwordEncoder: PasswordEncoder
  -jwtService: JwtService
  -refreshTokenStore: RefreshTokenStore
  --
  +login(...)
  +googleLogin(...)
  +refresh(...)
  +logout(...)
  +session(...)
  +register(...)
  +resetPassword(...)
  +sendRegisterOtp(...)
  +sendPasswordResetOtp(...)
}"""

BLOCK_RE = re.compile(
    r"(?ms)^(?:interface|class)\s+(\w+)\s*<<[^>]+>>\s*\{.*?^\}\s*$"
)

PLANTUML_RE = re.compile(r"(?ms)```plantuml\n(.*?)```")


def has_class(body: str, name: str) -> bool:
    return re.search(rf"(?m)^(?:interface|class)\s+{re.escape(name)}\s*<<", body) is not None


def is_auth_class_diagram(body: str) -> bool:
    """Auth *class* diagrams (not sequences)."""
    if re.search(r"(?m)^participant\s+", body):
        return False
    title_m = re.search(r"(?m)^title\s+(.+)$", body)
    title = (title_m.group(1) if title_m else "").lower()
    if "class diagram" not in title and "AuthController" not in body:
        return False
    if "AuthController" not in body and "AuthService" not in body:
        return False
    # Bound to auth flows (exclude attendance session etc.)
    if "attendance" in title:
        return False
    auth_title_hints = (
        "login",
        "register",
        "google",
        "refresh",
        "logout",
        "reset password",
        "password",
        "auth",
    )
    if any(h in title for h in auth_title_hints):
        return True
    return "AuthController" in body and (
        "interface AuthService" in body or "AuthServiceImpl" in body or has_class(body, "AuthService")
    )


def extract_named_blocks(body: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for m in BLOCK_RE.finditer(body):
        found[m.group(1)] = m.group(0)
    return found


def rewrite_auth_class_diagram(body: str) -> tuple[str, dict[str, int]]:
    stats = {
        "interface_removed": 0,
        "impl_removed": 0,
        "service_inserted": 0,
        "relations_rewritten": 0,
        "orphan_relations_removed": 0,
    }
    blocks = extract_named_blocks(body)
    new_body = body

    # Remove interface AuthService
    if "AuthService" in blocks and blocks["AuthService"].lstrip().startswith("interface"):
        new_body = new_body.replace(blocks["AuthService"], "", 1)
        stats["interface_removed"] += 1
    else:
        pat = re.compile(r"(?ms)^interface\s+AuthService\s*<<interface>>\s*\{.*?^\}\s*\n?")
        new_body, n = pat.subn("", new_body, count=1)
        stats["interface_removed"] += n

    # Remove AuthServiceImpl
    if "AuthServiceImpl" in extract_named_blocks(new_body):
        impl_blocks = extract_named_blocks(new_body)
        if "AuthServiceImpl" in impl_blocks:
            new_body = new_body.replace(impl_blocks["AuthServiceImpl"], "", 1)
            stats["impl_removed"] += 1
    else:
        pat = re.compile(r"(?ms)^class\s+AuthServiceImpl\s*<<service>>\s*\{.*?^\}\s*\n?")
        new_body, n = pat.subn("", new_body, count=1)
        stats["impl_removed"] += n

    # Ensure single concrete AuthService class with canonical body
    concrete_pat = re.compile(r"(?ms)^class\s+AuthService\s*<<service>>\s*\{.*?^\}\s*$")
    if concrete_pat.search(new_body):
        new_body, n = concrete_pat.subn(AUTH_SERVICE_CLASS, new_body, count=1)
        stats["service_inserted"] += n
    else:
        ctrl_pat = re.compile(r"(?ms)^class\s+AuthController\s*<<controller>>\s*\{.*?^\}\s*$")
        m = ctrl_pat.search(new_body)
        if m:
            insert_at = m.end()
            new_body = new_body[:insert_at] + "\n" + AUTH_SERVICE_CLASS + new_body[insert_at:]
            stats["service_inserted"] += 1
        else:
            skin_pat = re.compile(r"(?m)^(skinparam[^\n]*\n)+")
            sm = skin_pat.search(new_body)
            if sm:
                insert_at = sm.end()
                new_body = new_body[:insert_at] + AUTH_SERVICE_CLASS + "\n" + new_body[insert_at:]
            else:
                new_body = AUTH_SERVICE_CLASS + "\n" + new_body
            stats["service_inserted"] += 1

    new_body = re.sub(r"\n{3,}", "\n\n", new_body)

    # Remove realization
    new_body, n = re.subn(r"(?m)^AuthServiceImpl\s*\.\.\|>\s*AuthService\s*\n?", "", new_body)
    stats["relations_rewritten"] += n

    def rel_sub(m: re.Match[str]) -> str:
        stats["relations_rewritten"] += 1
        return "AuthService" + m.group(1)

    new_body, _ = re.subn(
        r"(?m)^AuthServiceImpl(\s*(?:-->|\.\.>|\.\.|>|<--|<\.\.|--|\.\.)[^\n]*)",
        rel_sub,
        new_body,
    )

    def ensure_relation(line: str) -> None:
        nonlocal new_body
        if re.search(rf"(?m)^{re.escape(line)}\s*$", new_body):
            return
        new_body = re.sub(r"(?m)^@enduml\s*$", f"{line}\n@enduml", new_body, count=1)
        stats["relations_rewritten"] += 1

    def remove_relation(line: str) -> None:
        nonlocal new_body
        new_body, n = re.subn(rf"(?m)^{re.escape(line)}\s*\n?", "", new_body)
        stats["orphan_relations_removed"] += n

    if not re.search(r"(?m)^AuthController\s*-->\s*AuthService\s*$", new_body):
        ensure_relation("AuthController --> AuthService")

    # Use declared *classes*, not field type mentions inside AuthService body
    account_repo_declared = has_class(new_body, "AccountRepository")
    account_declared = has_class(new_body, "Account")
    refresh_declared = has_class(new_body, "RefreshTokenStore")
    auth_entity_declared = has_class(new_body, "AuthEntity")
    auth_response_declared = has_class(new_body, "AuthResponse")

    if account_repo_declared:
        ensure_relation("AuthService --> AccountRepository")
    else:
        remove_relation("AuthService --> AccountRepository")

    if refresh_declared:
        ensure_relation("AuthService --> RefreshTokenStore")

    if account_declared:
        ensure_relation("AuthService ..> Account : persists")
    else:
        remove_relation("AuthService ..> Account : persists")

    if auth_entity_declared:
        ensure_relation("AuthService ..> AuthEntity : persists")
    elif not account_declared:
        remove_relation("AuthService ..> AuthEntity : persists")

    if auth_response_declared:
        ensure_relation("AuthService ..> AuthResponse : returns")

    if "AuthServiceImpl" in new_body:
        new_body = new_body.replace("AuthServiceImpl", "AuthService")
        stats["relations_rewritten"] += 1

    # Deduplicate identical relation lines (keep first)
    lines = new_body.splitlines(keepends=True)
    seen_rels: set[str] = set()
    out: list[str] = []
    for line in lines:
        stripped = line.strip()
        if re.match(r"^(AuthController|AuthService)\s*(-->|\.\.>)", stripped):
            if stripped in seen_rels:
                stats["orphan_relations_removed"] += 1
                continue
            seen_rels.add(stripped)
        out.append(line)
    new_body = "".join(out)
    new_body = re.sub(r"\n{3,}", "\n\n", new_body)

    return new_body, stats


def fix_ready_validator(body: str) -> tuple[str, int]:
    n = 0
    body2, c = re.subn(
        r"\+validateReadyGates\(plan\):\s*ReadyCheckResponse",
        "+check(plan): ReadyCheckResponse",
        body,
    )
    n += c
    body2, c = re.subn(r"validateReadyGates\(plan\)", "check(plan)", body2)
    n += c
    return body2, n


def main() -> int:
    text = SDS_PATH.read_text(encoding="utf-8")
    totals = {
        "diagrams_fixed": 0,
        "interface_removed": 0,
        "impl_removed": 0,
        "service_inserted": 0,
        "relations_rewritten": 0,
        "orphan_relations_removed": 0,
        "ready_validator_renames": 0,
    }

    def repl(m: re.Match[str]) -> str:
        body = m.group(1)
        body, rn = fix_ready_validator(body)
        totals["ready_validator_renames"] += rn

        if not is_auth_class_diagram(body):
            return f"```plantuml\n{body}```"

        new_body, stats = rewrite_auth_class_diagram(body)
        totals["diagrams_fixed"] += 1
        for k, v in stats.items():
            totals[k] += v
        return f"```plantuml\n{new_body}```"

    new_text = PLANTUML_RE.sub(repl, text)
    SDS_PATH.write_text(new_text, encoding="utf-8")

    final = SDS_PATH.read_text(encoding="utf-8")
    verify = {
        "AuthServiceImpl_remaining": final.count("AuthServiceImpl"),
        "interface_AuthService_remaining": len(
            re.findall(r"interface\s+AuthService\s*<<interface>>", final)
        ),
        "class_AuthService_service": len(re.findall(r"class\s+AuthService\s*<<service>>", final)),
        "AuthController_to_AuthService": len(
            re.findall(r"AuthController\s*-->\s*AuthService", final)
        ),
        "AuthService_to_AccountRepository": len(
            re.findall(r"(?m)^AuthService\s*-->\s*AccountRepository\s*$", final)
        ),
        "AuthService_to_RefreshTokenStore": len(
            re.findall(r"(?m)^AuthService\s*-->\s*RefreshTokenStore\s*$", final)
        ),
        "validateReadyGates_in_plantuml": 0,
        "participant_AuthService": len(
            re.findall(r'participant\s+"AuthService"\s+as\s+Svc', final)
        ),
    }
    for pm in PLANTUML_RE.finditer(final):
        if "validateReadyGates" in pm.group(1):
            verify["validateReadyGates_in_plantuml"] += pm.group(1).count("validateReadyGates")

    # Per-diagram relation sanity: AccountRepository edge only if class declared
    orphan_account_repo_edges = 0
    for pm in PLANTUML_RE.finditer(final):
        body = pm.group(1)
        if not is_auth_class_diagram(body):
            continue
        if re.search(r"(?m)^AuthService\s*-->\s*AccountRepository\s*$", body) and not has_class(
            body, "AccountRepository"
        ):
            orphan_account_repo_edges += 1
    verify["orphan_AccountRepository_edges"] = orphan_account_repo_edges

    print("=== Fix totals ===")
    for k, v in totals.items():
        print(f"{k}: {v}")
    print("=== Verification ===")
    for k, v in verify.items():
        print(f"{k}: {v}")

    ok = (
        verify["AuthServiceImpl_remaining"] == 0
        and verify["interface_AuthService_remaining"] == 0
        and verify["orphan_AccountRepository_edges"] == 0
    )
    if not ok:
        print("FAILED verification", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
