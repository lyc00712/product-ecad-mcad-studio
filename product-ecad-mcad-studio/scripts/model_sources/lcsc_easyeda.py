#!/usr/bin/env python3
"""Subprocess-only AGPL-compliant wrapper for easyeda2kicad (LCSC 3D models).

NEVER copies or vendors easyeda2kicad source code (AGPL-3.0). Invokes only an
externally installed `easyeda2kicad` CLI binary via subprocess.run and scans
the output cache directory for generated .step / .wrl / .obj files.
Models downloaded via EasyEDA remain subject to EasyEDA's Terms of Service.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import make_candidate  # type: ignore
    from verify import verify_file  # type: ignore
else:
    from . import make_candidate
    from .verify import verify_file

LCSC_RE = re.compile(r"^C\d{4,}$", re.IGNORECASE)
DEFAULT_CACHE_DIR = Path(".ecad_assets") / "lcsc_easyeda"


def probe_cli() -> Dict[str, Any]:
    exe = shutil.which("easyeda2kicad")
    help_ok = False
    flags_snippet = ""
    if exe:
        try:
            proc = subprocess.run([exe, "--help"], capture_output=True, text=True, timeout=10)
            help_ok = proc.returncode == 0
            flags_snippet = (proc.stdout or proc.stderr)[:400]
        except Exception as exc:
            flags_snippet = str(exc)
    return {
        "installed": exe is not None,
        "executable": exe,
        "help_verified": help_ok,
        "install_hint": "pip install easyeda2kicad",
        "license_note": "easyeda2kicad is AGPL-3.0 (external CLI invocation only); downloaded models are subject to EasyEDA Terms.",
        "help_snippet": flags_snippet,
    }


def fetch_lcsc_3d(
    lcsc_id: Optional[str],
    query_hint: str = "",
    cache_dir: Path = DEFAULT_CACHE_DIR,
    auto_install: bool = False,
) -> Dict[str, Any]:
    trace: List[Dict[str, Any]] = []

    if not lcsc_id or not LCSC_RE.match(lcsc_id.strip()):
        trace.append({"source": "lcsc_easyeda", "status": "needs_lcsc_id", "reason": "no_valid_lcsc_c_code_provided"})
        return {
            "source": "lcsc_easyeda",
            "status": "needs_agent_websearch",
            "candidates": [],
            "agent_backfill_query": f"site:item.szlcsc.com {query_hint}".strip(),
            "notice": "No verified LCSC C-code supplied. Use Host Agent WebSearch on item.szlcsc.com to find the real C-code (never fabricate one).",
            "resolution_trace": trace,
        }

    cid = lcsc_id.strip().upper()
    env = probe_cli()
    if not env["installed"]:
        if auto_install:
            inst = subprocess.run([sys.executable, "-m", "pip", "install", "easyeda2kicad"], capture_output=True, text=True, timeout=120)
            trace.append({"source": "lcsc_easyeda", "action": "auto_install", "returncode": inst.returncode})
            env = probe_cli()
        if not env["installed"]:
            trace.append({"source": "lcsc_easyeda", "status": "unavailable", "reason": "easyeda2kicad_not_installed"})
            return {
                "source": "lcsc_easyeda",
                "status": "degraded_missing_cli",
                "install_hint": "pip install easyeda2kicad",
                "lcsc_id": cid,
                "candidates": [],
                "resolution_trace": trace,
            }

    out_dir = (cache_dir / cid).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_prefix = out_dir / cid
    cmd = [env["executable"], "--3d", f"--lcsc_id={cid}", "--output", str(out_prefix)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    except Exception as exc:
        trace.append({"source": "lcsc_easyeda", "status": "error", "reason": str(exc)})
        return {"source": "lcsc_easyeda", "status": "error", "candidates": [], "resolution_trace": trace}

    trace.append({"source": "lcsc_easyeda", "command": cmd, "returncode": proc.returncode})
    found_files: List[Path] = []
    for ext in ("*.step", "*.stp", "*.wrl", "*.obj"):
        found_files.extend(sorted(out_dir.rglob(ext)))

    candidates = []
    for fpath in found_files:
        v = verify_file(fpath)
        if not v["valid"]:
            trace.append({"source": "lcsc_easyeda", "file": str(fpath), "status": "rejected", "reason": v["reason"]})
            continue
        candidates.append(
            make_candidate(
                source="lcsc_easyeda",
                model_id=cid,
                title=fpath.stem,
                lcsc_id=cid,
                formats=[fpath.suffix.lstrip(".").lower()],
                source_url=f"https://item.szlcsc.com/search.html?k={cid}",
                license_name="EasyEDA-Terms (via external AGPL-3.0 easyeda2kicad CLI)",
                author="LCSC / EasyEDA",
                commercial_use_allowed=None,
                extra={"local_path": str(fpath.resolve()), "verification": v},
            )
        )

    return {
        "source": "lcsc_easyeda",
        "status": "downloaded" if candidates else "no_3d_model_generated",
        "lcsc_id": cid,
        "candidates": candidates,
        "stdout": proc.stdout.strip()[:400],
        "stderr": proc.stderr.strip()[:400],
        "resolution_trace": trace,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="lcsc_easyeda.py",
        description="Subprocess-only AGPL-compliant easyeda2kicad wrapper for downloading verified LCSC 3D models.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("probe", help="Check whether easyeda2kicad CLI is installed and inspect --help.")

    pf = sub.add_parser("fetch", help="Download LCSC 3D model via external easyeda2kicad CLI.")
    pf.add_argument("--lcsc-id", default=None, help="Verified LCSC C-code (e.g. C2040). Never fabricated.")
    pf.add_argument("--query-hint", default="", help="Part description used to suggest WebSearch query if C-code is absent.")
    pf.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    pf.add_argument("--auto-install", action="store_true", help="Automatically run `pip install easyeda2kicad` if missing.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "probe":
        print(json.dumps(probe_cli(), ensure_ascii=False, indent=2))
        return 0
    if args.command == "fetch":
        res = fetch_lcsc_3d(args.lcsc_id, query_hint=args.query_hint, cache_dir=args.cache_dir, auto_install=args.auto_install)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["status"] in ("downloaded", "degraded_missing_cli", "needs_agent_websearch") else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
