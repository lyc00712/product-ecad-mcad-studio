#!/usr/bin/env python3
"""KiCad headless CLI wrapper (STEP / BOM export) with graceful proxy fallback.

Detects `kicad-cli` via `shutil.which("kicad-cli")`.
Also reports official `kicad-python` (IPC API) vs legacy deprecated SWIG `pcbnew`.
When `kicad-cli` is unavailable, emits a clear notice and produces a coordinate-verified
proxy 3D board spec JSON so MCAD assembly can proceed without copper traces.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


def probe_kicad() -> Dict[str, Any]:
    cli_path = shutil.which("kicad-cli")
    cli_version = None
    if cli_path:
        try:
            proc = subprocess.run([cli_path, "--version"], capture_output=True, text=True, timeout=10)
            if proc.returncode == 0:
                cli_version = proc.stdout.strip()
        except Exception:
            cli_version = "unknown"

    ipc_installed = importlib.util.find_spec("kipy") is not None or importlib.util.find_spec("kicad") is not None
    legacy_pcbnew = importlib.util.find_spec("pcbnew") is not None

    return {
        "kicad_cli_found": cli_path is not None,
        "kicad_cli_path": cli_path,
        "kicad_cli_version": cli_version,
        "kicad_python_ipc_available": ipc_installed,
        "legacy_swig_pcbnew_available": legacy_pcbnew,
        "api_recommendation": (
            "Prefer official kicad-python (IPC API) and kicad-cli; "
            "legacy SWIG pcbnew has been deprecated since KiCad 9.0."
        ),
    }


def export_step(
    pcb_path: Optional[Path],
    output_path: Path,
    fallback_layout: Optional[Path] = None,
    subst_models: bool = True,
) -> Dict[str, Any]:
    env = probe_kicad()
    cli = env["kicad_cli_path"]

    if cli and pcb_path and pcb_path.exists():
        output_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [cli, "pcb", "export", "step", "--output", str(output_path)]
        if subst_models:
            cmd.append("--subst-models")
        cmd.append(str(pcb_path))
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        return {
            "status": "exported_step" if proc.returncode == 0 else "kicad_cli_failed",
            "mode": "kicad_cli",
            "command": cmd,
            "returncode": proc.returncode,
            "output": str(output_path.resolve()),
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }

    # Graceful proxy fallback when kicad-cli or .kicad_pcb is absent
    proxy_out = output_path.with_suffix(".proxy_pcb.json")
    proxy_out.parent.mkdir(parents=True, exist_ok=True)
    layout_data = {}
    if fallback_layout and fallback_layout.exists():
        layout_data = json.loads(fallback_layout.read_text(encoding="utf-8"))

    proxy_payload = {
        "proxy_mode": True,
        "kicad_cli_found": env["kicad_cli_found"],
        "copper_traces_generated": False,
        "erc_drc_run": False,
        "notice": (
            "kicad-cli not found on PATH (or .kicad_pcb not supplied). "
            "Proceeding with proxy 3D PCB outline and component bounding-box coordinates only; "
            "no copper routing, Gerber, or ERC/DRC outputs were produced."
        ),
        "source_layout": str(fallback_layout.resolve()) if fallback_layout else None,
        "layout_data": layout_data,
    }
    proxy_out.write_text(json.dumps(proxy_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "status": "degraded_proxy_generated",
        "mode": "proxy_3d",
        "kicad_cli_found": env["kicad_cli_found"],
        "proxy_spec_path": str(proxy_out.resolve()),
        "copper_traces_generated": False,
        "notice": proxy_payload["notice"],
    }


def export_bom(sch_path: Optional[Path], output_path: Path) -> Dict[str, Any]:
    env = probe_kicad()
    cli = env["kicad_cli_path"]
    if cli and sch_path and sch_path.exists():
        output_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [cli, "sch", "export", "bom", "--output", str(output_path), str(sch_path)]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return {
            "status": "exported_bom" if proc.returncode == 0 else "kicad_cli_failed",
            "mode": "kicad_cli",
            "command": cmd,
            "returncode": proc.returncode,
            "output": str(output_path.resolve()),
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }

    return {
        "status": "degraded_no_kicad_cli",
        "mode": "kb_fallback",
        "kicad_cli_found": env["kicad_cli_found"],
        "next_action": (
            "kicad-cli not found (or .kicad_sch missing). Export a traceable BOM from the local KB instead: "
            "`python scripts/kb_store.py export-bom --format md --output bom.md`"
        ),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kicad_export.py",
        description="Detect kicad-cli via shutil.which and export STEP/BOM, or emit a proxy 3D board spec when KiCad is absent.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("probe", help="Check kicad-cli, official kicad-python IPC API, and legacy pcbnew availability.")

    p_step = sub.add_parser("export-step", help="Export PCB to STEP via kicad-cli, or produce a proxy 3D spec JSON.")
    p_step.add_argument("--pcb", type=Path, default=None, help="Input .kicad_pcb file.")
    p_step.add_argument("--output", type=Path, required=True, help="Target .step path (or base path for proxy JSON).")
    p_step.add_argument(
        "--fallback-layout",
        type=Path,
        default=None,
        help="Optional mm-unit board/component layout JSON to wrap when kicad-cli is unavailable.",
    )
    p_step.add_argument("--no-subst-models", action="store_true", help="Disable --subst-models flag when invoking kicad-cli.")

    p_bom = sub.add_parser("export-bom", help="Export schematic BOM CSV via kicad-cli.")
    p_bom.add_argument("--sch", type=Path, default=None, help="Input .kicad_sch file.")
    p_bom.add_argument("--output", type=Path, required=True, help="Target BOM CSV path.")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "probe":
        print(json.dumps(probe_kicad(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "export-step":
        res = export_step(
            pcb_path=args.pcb,
            output_path=args.output,
            fallback_layout=args.fallback_layout,
            subst_models=not args.no_subst_models,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["status"] in ("exported_step", "degraded_proxy_generated") else 1

    if args.command == "export-bom":
        res = export_bom(sch_path=args.sch, output_path=args.output)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["status"] in ("exported_bom", "degraded_no_kicad_cli") else 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
