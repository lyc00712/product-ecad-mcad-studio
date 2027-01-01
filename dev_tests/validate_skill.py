#!/usr/bin/env python3
"""Validate product-ecad-mcad-studio (v5.1.0) against the Agent Skills Open Specification."""

from __future__ import annotations

import json
import math
import py_compile
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import yaml

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = WORKSPACE_ROOT / "product-ecad-mcad-studio"
ALLOWED_FRONTMATTER_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_REGEX = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FORBIDDEN_INTERNAL_FILES = {"README.md", "CHANGELOG.md", "plugin.json"}
HARDCODED_PATH_PATTERNS = [
    re.compile(r"D:\\\\|D:\\桌面"),
    re.compile(r"C:\\Users\\lyc"),
    re.compile(r"/Users/"),
    re.compile(r"/home/"),
]


def parse_frontmatter(skill_md: Path) -> Dict[str, Any]:
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter delimiter '---'")
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        raise ValueError("SKILL.md missing closing YAML frontmatter delimiter '---'")
    data = yaml.safe_load(parts[1])
    if not isinstance(data, dict):
        raise ValueError("YAML frontmatter did not parse to a mapping")
    return data


def run_validation() -> int:
    results: List[Dict[str, Any]] = []
    failures = 0

    def record(name: str, passed: bool, detail: str) -> None:
        nonlocal failures
        if not passed:
            failures += 1
        results.append({"check": name, "passed": passed, "detail": detail})

    # 1. Directory exists & purity
    record("skill_dir_exists", SKILL_DIR.is_dir(), str(SKILL_DIR))
    forbidden_found, pycache_found, binary_cache_found, oversized_gallery = [], [], [], []
    gallery_dir = SKILL_DIR / "assets" / "reference_gallery"
    for p in SKILL_DIR.rglob("*"):
        if p.name in FORBIDDEN_INTERNAL_FILES or ".agents" in p.parts:
            forbidden_found.append(str(p.relative_to(SKILL_DIR)))
        if "__pycache__" in p.parts or p.suffix == ".pyc":
            pycache_found.append(str(p.relative_to(SKILL_DIR)))
        if p.is_file():
            suf = p.suffix.lower()
            if suf in {".step", ".stp", ".glb", ".blend", ".zip"}:
                binary_cache_found.append(str(p.relative_to(SKILL_DIR)))
            elif suf in {".png", ".jpg", ".jpeg", ".webp"}:
                try:
                    p.relative_to(gallery_dir)
                    if p.stat().st_size > 512 * 1024:
                        oversized_gallery.append(f"{p.relative_to(SKILL_DIR)} ({p.stat().st_size} B)")
                except ValueError:
                    binary_cache_found.append(str(p.relative_to(SKILL_DIR)))
    record("package_purity_no_forbidden_files", not forbidden_found, f"forbidden={forbidden_found}")
    record("package_purity_no_pycache", not pycache_found, f"pycache={pycache_found}")
    record("package_purity_no_external_binary_assets", not binary_cache_found, f"binaries={binary_cache_found}")
    record("reference_gallery_size_cap_512KB", not oversized_gallery, f"oversized={oversized_gallery}")

    # 2. SKILL.md frontmatter & size checks
    skill_md = SKILL_DIR / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    size_bytes = len(text.encode("utf-8"))
    record("skill_md_line_limit", len(lines) <= 500, f"{len(lines)} lines (limit <= 500)")
    record("skill_md_byte_limit", size_bytes < 24 * 1024, f"{size_bytes} bytes (limit < 24576)")

    fm = parse_frontmatter(skill_md)
    extra_keys = sorted(set(fm.keys()) - ALLOWED_FRONTMATTER_KEYS)
    record("frontmatter_standard_fields_only", not extra_keys, f"keys={sorted(fm.keys())}, extra={extra_keys}")
    sname = str(fm.get("name", ""))
    record("name_matches_dirname", sname == SKILL_DIR.name, f"name='{sname}' vs dir='{SKILL_DIR.name}'")
    record("name_regex_valid", bool(NAME_REGEX.match(sname)) and len(sname) <= 64, f"name='{sname}', len={len(sname)}")

    desc = str(fm.get("description", ""))
    record("description_length_valid", 1 <= len(desc) <= 1024, f"len={len(desc)} (limit 1..1024)")
    record("version_5_1_0", str((fm.get("metadata") or {}).get("version")) == "5.1.0", f"metadata={fm.get('metadata')}")

    # 3. Check 31 reference files present
    refs = sorted((SKILL_DIR / "references").glob("*.md"))
    record("references_complete", len(refs) == 31, f"count={len(refs)}: {[r.name for r in refs]}")

    # 3b. Validate curated reference gallery manifest & Cortico <=350-token Experience Cards
    g_idx_path = gallery_dir / "gallery_index.json"
    if g_idx_path.is_file():
        g_idx = json.loads(g_idx_path.read_text(encoding="utf-8"))
        missing_g = [it["path"] for it in g_idx.get("images", []) if not (SKILL_DIR / it["path"]).is_file()]
        record("reference_gallery_manifest_integrity", len(g_idx.get("images", [])) >= 60 and not missing_g, f"count={len(g_idx.get('images', []))}, missing={missing_g}")
    else:
        record("reference_gallery_manifest_integrity", False, "missing gallery_index.json")

    ec_idx_path = SKILL_DIR / "assets" / "experience_cards" / "index.json"
    if ec_idx_path.is_file():
        ec_idx = json.loads(ec_idx_path.read_text(encoding="utf-8"))
        over_budget = []
        for card in ec_idx.get("cards", []):
            cf = SKILL_DIR / "assets" / "experience_cards" / card["file"]
            if not cf.is_file():
                over_budget.append(f"missing:{card['file']}")
                continue
            txt = cf.read_text(encoding="utf-8")
            cjk = sum(1 for ch in txt if "\u4e00" <= ch <= "\u9fff" or "\u3000" <= ch <= "\u303f" or "\uff00" <= ch <= "\uffef")
            toks = int(math.ceil(cjk * 0.6 + (len(txt) - cjk) * 0.3))
            if toks > 350:
                over_budget.append(f"{card['file']}:{toks}>350")
        record("cortico_experience_cards_le_350_tokens", len(ec_idx.get("cards", [])) >= 27 and not over_budget, f"cards={len(ec_idx.get('cards', []))}, over={over_budget}")
    else:
        record("cortico_experience_cards_le_350_tokens", False, "missing experience_cards/index.json")

    # 4. No hardcoded personal machine paths inside Skill package
    bad_paths = []
    for f in SKILL_DIR.rglob("*"):
        if f.is_file() and f.suffix in {".md", ".py", ".json"}:
            content = f.read_text(encoding="utf-8")
            for pat in HARDCODED_PATH_PATTERNS:
                if pat.search(content):
                    bad_paths.append(f"{f.relative_to(SKILL_DIR)} matched {pat.pattern}")
    record("no_hardcoded_host_paths", not bad_paths, f"matches={bad_paths}")

    # 5. Validate all JSON files under assets/ (including package_recipes)
    asset_jsons = sorted((SKILL_DIR / "assets").rglob("*.json"))
    record("assets_json_present", len(asset_jsons) >= 26, f"count={len(asset_jsons)}")
    for jf in asset_jsons:
        try:
            obj = json.loads(jf.read_text(encoding="utf-8"))
            if jf.name.endswith(".schema.json"):
                try:
                    import jsonschema
                    jsonschema.Draft202012Validator.check_schema(obj)
                except ImportError:
                    pass
            record(f"json_valid:{jf.relative_to(SKILL_DIR)}", True, "valid JSON")
        except Exception as exc:
            record(f"json_valid:{jf.relative_to(SKILL_DIR)}", False, str(exc))

    # 6. model_sources/*.py line limit (<350 lines each)
    ms_files = sorted((SKILL_DIR / "scripts" / "model_sources").glob("*.py"))
    record("model_sources_present", len(ms_files) == 10, f"count={len(ms_files)}")
    for mf in ms_files:
        lc = len(mf.read_text(encoding="utf-8").splitlines())
        record(f"line_limit<350:{mf.name}", lc < 350, f"{lc} lines")

    # 7. py_compile & `--help` exit code 0 for EVERY script under scripts/ (except __init__.py)
    scripts = sorted((SKILL_DIR / "scripts").rglob("*.py"))
    for sc in scripts:
        rel = str(sc.relative_to(SKILL_DIR))
        try:
            py_compile.compile(str(sc), doraise=True)
            record(f"py_compile:{rel}", True, "syntax ok")
        except py_compile.PyCompileError as exc:
            record(f"py_compile:{rel}", False, str(exc))
        if sc.name == "__init__.py":
            continue
        proc = subprocess.run([sys.executable, "-B", str(sc), "--help"], capture_output=True, text=True, timeout=15)
        ok_help = proc.returncode == 0 and ("usage:" in proc.stdout.lower())
        record(f"cli_help:{rel}", ok_help, f"rc={proc.returncode}, stdout_len={len(proc.stdout)}")

    # Clean any __pycache__ created by py_compile
    for pc in list(SKILL_DIR.rglob("__pycache__")):
        for child in pc.rglob("*"):
            if child.is_file():
                child.unlink()
        pc.rmdir()

    report = {
        "skill_dir": str(SKILL_DIR),
        "total_checks": len(results),
        "passed_checks": sum(1 for r in results if r["passed"]),
        "failed_checks": failures,
        "all_passed": failures == 0,
        "results": results,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(run_validation())
