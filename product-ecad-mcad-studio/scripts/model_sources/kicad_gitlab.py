#!/usr/bin/env python3
"""KiCad Official 3D Packages GitLab API client (on-demand single-file download).

Queries the live GitLab repository tree API first to verify REAL .3dshapes
folder names and filenames (never guesses paths), then downloads individual
.step files into project-local .ecad_assets/ cache and validates via verify.py.

License: CC-BY-SA-4.0 with KiCad Library Exception (on-demand local cache ONLY;
never redistribute library packs).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import http_get_json, http_request_bytes, make_candidate  # type: ignore
    from verify import verify_file  # type: ignore
else:
    from . import http_get_json, http_request_bytes, make_candidate
    from .verify import verify_file

GITLAB_PROJECT = "kicad%2Flibraries%2Fkicad-packages3D"
TREE_API = f"https://gitlab.com/api/v4/projects/{GITLAB_PROJECT}/repository/tree"
RAW_BASE = "https://gitlab.com/kicad/libraries/kicad-packages3D/-/raw/master"
DEFAULT_CACHE_DIR = Path(".ecad_assets") / "kicad_gitlab"

# Package prefix hints used ONLY to pick which live GitLab tree directory to inspect first
PACKAGE_DIR_HINTS = {
    "to-220": ["Package_TO_SOT_THT.3dshapes"],
    "to-247": ["Package_TO_SOT_THT.3dshapes"],
    "to-92": ["Package_TO_SOT_THT.3dshapes"],
    "sot-23": ["Package_TO_SOT_SMD.3dshapes"],
    "sot-223": ["Package_TO_SOT_SMD.3dshapes"],
    "qfp": ["Package_QFP.3dshapes"],
    "lqfp": ["Package_QFP.3dshapes"],
    "qfn": ["Package_DFN_QFN.3dshapes"],
    "soic": ["Package_SO.3dshapes"],
    "sop": ["Package_SO.3dshapes"],
    "dip": ["Package_DIP.3dshapes"],
    "c_0402": ["Capacitor_SMD.3dshapes"],
    "c_0603": ["Capacitor_SMD.3dshapes"],
    "c_0805": ["Capacitor_SMD.3dshapes"],
    "c_1206": ["Capacitor_SMD.3dshapes"],
    "0805": ["Capacitor_SMD.3dshapes", "Resistor_SMD.3dshapes"],
    "1206": ["Capacitor_SMD.3dshapes", "Resistor_SMD.3dshapes"],
    "r_0805": ["Resistor_SMD.3dshapes"],
    "r_0603": ["Resistor_SMD.3dshapes"],
    "cp_radial": ["Capacitor_THT.3dshapes"],
    "mkp": ["Capacitor_THT.3dshapes"],
    "buzzer": ["Buzzer_Beeper.3dshapes"],
    "jst": ["Connector_JST.3dshapes"],
    "usb": ["Connector_USB.3dshapes"],
    "fuse": ["Fuse.3dshapes"],
    "inductor": ["Inductor_THT.3dshapes", "Inductor_SMD.3dshapes"],
    "heatsink": ["Heatsink.3dshapes"],
}


def list_tree(path: str = "", timeout: float = 15.0) -> List[Dict[str, Any]]:
    params = {"per_page": "100", "ref": "master"}
    if path:
        params["path"] = path
    url = f"{TREE_API}?{urllib.parse.urlencode(params)}"
    data = http_get_json(url, timeout=timeout)
    return data if isinstance(data, list) else []


def resolve_candidate_dirs(package_name: str, explicit_lib: Optional[str] = None, timeout: float = 15.0) -> List[str]:
    if explicit_lib:
        lib = explicit_lib if explicit_lib.endswith(".3dshapes") else f"{explicit_lib}.3dshapes"
        return [lib]

    low = package_name.strip().lower()
    dirs: List[str] = []
    for key, libs in PACKAGE_DIR_HINTS.items():
        if key in low:
            for lb in libs:
                if lb not in dirs:
                    dirs.append(lb)
    if dirs:
        return dirs[:3]

    # Live root tree discovery when package doesn't match common prefix hints
    root_items = list_tree("", timeout=timeout)
    tokens = [t for t in re.split(r"[\s/,_-]+", low) if len(t) >= 2]
    matched = [
        item["name"]
        for item in root_items
        if item.get("type") == "tree"
        and item["name"].endswith(".3dshapes")
        and any(tok in item["name"].lower() for tok in tokens)
    ]
    return matched[:3]


def search_kicad_gitlab(
    package_name: str,
    lib_dir: Optional[str] = None,
    limit: int = 8,
    timeout: float = 15.0,
) -> Dict[str, Any]:
    trace: List[Dict[str, Any]] = []
    try:
        target_dirs = resolve_candidate_dirs(package_name, explicit_lib=lib_dir, timeout=timeout)
    except Exception as exc:
        trace.append({"source": "kicad_gitlab", "status": "error", "reason": str(exc)})
        return {"source": "kicad_gitlab", "candidates": [], "resolution_trace": trace}

    if not target_dirs:
        trace.append({"source": "kicad_gitlab", "status": "miss", "reason": f"no_matching_3dshapes_dir_for:{package_name}"})
        return {"source": "kicad_gitlab", "candidates": [], "resolution_trace": trace}

    tokens = [t for t in re.split(r"[\s/,_-]+", package_name.strip().lower()) if t]
    scored = []
    for dname in target_dirs:
        try:
            entries = list_tree(dname, timeout=timeout)
        except Exception as exc:
            trace.append({"source": "kicad_gitlab", "dir": dname, "status": "error", "reason": str(exc)})
            continue
        step_files = [e["name"] for e in entries if e.get("type") == "blob" and e["name"].lower().endswith(".step")]
        trace.append({"source": "kicad_gitlab", "dir": dname, "status": "inspected", "step_files_in_page": len(step_files)})
        for fname in step_files:
            low_f = fname.lower()
            hits = sum(1 for tok in tokens if tok in low_f)
            if hits == 0:
                continue
            exact_bonus = 25 if package_name.lower() in low_f else 0
            vert_bonus = 3 if "vertical" in low_f else 0
            scored.append((hits * 10 + exact_bonus + vert_bonus, dname, fname))

    scored.sort(key=lambda x: (-x[0], len(x[2]), x[2]))
    candidates = []
    for score, dname, fname in scored[: max(1, limit)]:
        rel_path = f"{dname}/{fname}"
        raw_url = f"{RAW_BASE}/{urllib.parse.quote(dname)}/{urllib.parse.quote(fname)}"
        candidates.append(
            make_candidate(
                source="kicad_gitlab",
                model_id=rel_path,
                title=Path(fname).stem,
                package_name=package_name,
                formats=["step"],
                source_url=raw_url,
                license_name="CC-BY-SA-4.0-KiCad-Exception",
                author="KiCad Official Library",
                commercial_use_allowed=True,
                extra={"lib_dir": dname, "filename": fname, "raw_url": raw_url, "match_score": score},
            )
        )

    return {"source": "kicad_gitlab", "candidates": candidates, "resolution_trace": trace}


def download_kicad_step(
    lib_dir: str,
    filename: str,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    timeout: float = 15.0,
) -> Dict[str, Any]:
    raw_url = f"{RAW_BASE}/{urllib.parse.quote(lib_dir)}/{urllib.parse.quote(filename)}"
    dest = cache_dir / lib_dir / filename
    if dest.exists():
        v = verify_file(dest, expected_format="step")
        if v["valid"]:
            return {"status": "cache_hit", "path": str(dest.resolve()), "url": raw_url, "verification": v}

    status, _, body = http_request_bytes(raw_url, timeout=timeout)
    if status != 200:
        return {"status": "download_failed", "http_status": status, "url": raw_url}

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)
    v = verify_file(dest, expected_format="step")
    if not v["valid"]:
        dest.unlink(missing_ok=True)
        return {"status": "verification_failed", "url": raw_url, "verification": v}
    return {
        "status": "downloaded_and_verified",
        "path": str(dest.resolve()),
        "url": raw_url,
        "license": "CC-BY-SA-4.0-KiCad-Exception",
        "verification": v,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="kicad_gitlab.py",
        description="Search live KiCad official 3D packages via GitLab Tree API and download single .step files on demand.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    ps = sub.add_parser("search", help="Inspect live GitLab .3dshapes tree by package name.")
    ps.add_argument("package", help="Package name (e.g. 'TO-220-3', 'C_0805', 'LQFP-32').")
    ps.add_argument("--lib", default=None, help="Optional exact .3dshapes folder name.")
    ps.add_argument("--limit", type=int, default=8)

    pd = sub.add_parser("download", help="Download and verify a single verified KiCad .step model into local cache.")
    pd.add_argument("--lib", required=True, help="Verified .3dshapes directory (e.g. Package_TO_SOT_THT.3dshapes).")
    pd.add_argument("--file", required=True, help="Verified .step filename (e.g. TO-220-3_Vertical.step).")
    pd.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "search":
        res = search_kicad_gitlab(args.package, lib_dir=args.lib, limit=args.limit)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.command == "download":
        res = download_kicad_step(args.lib, args.file, cache_dir=args.cache_dir)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["status"] in ("cache_hit", "downloaded_and_verified") else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
