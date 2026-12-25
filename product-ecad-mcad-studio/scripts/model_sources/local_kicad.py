#!/usr/bin/env python3
"""Zero-download local KiCad 3D model library scanner.

Checks KICAD9_3DMODEL_DIR..KICAD6_3DMODEL_DIR and standard OS KiCad install
directories, matching .step / .wrl files by canonical package name.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import make_candidate  # type: ignore
else:
    from . import make_candidate

ENV_VARS = ("KICAD9_3DMODEL_DIR", "KICAD8_3DMODEL_DIR", "KICAD7_3DMODEL_DIR", "KICAD6_3DMODEL_DIR", "KICAD_3DMODEL_DIR")


def discover_local_kicad_dirs() -> List[Path]:
    found: List[Path] = []
    seen = set()

    def _add(p: Path) -> None:
        try:
            rp = p.resolve()
        except Exception:
            rp = p
        key = str(rp).lower()
        if key not in seen and rp.is_dir():
            seen.add(key)
            found.append(rp)

    for var in ENV_VARS:
        val = os.environ.get(var)
        if val:
            _add(Path(val))

    # Windows standard KiCad installations
    prog_kicad = Path(r"C:\Program Files\KiCad")
    if prog_kicad.is_dir():
        for ver_dir in sorted(prog_kicad.iterdir(), reverse=True):
            _add(ver_dir / "share" / "kicad" / "3dmodels")

    # Linux / macOS standard paths
    for cand in (
        Path("/usr/share/kicad/3dmodels"),
        Path("/usr/local/share/kicad/3dmodels"),
        Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels"),
    ):
        _add(cand)

    return found


def search_local_kicad(package_name: str, limit: int = 10, extra_dirs: Optional[List[Path]] = None) -> Dict[str, Any]:
    dirs = discover_local_kicad_dirs()
    if extra_dirs:
        for d in extra_dirs:
            if d.is_dir() and d not in dirs:
                dirs.append(d)

    trace: List[Dict[str, Any]] = []
    if not dirs:
        trace.append({"source": "local_kicad", "status": "skipped", "reason": "no_local_kicad_3dmodels_dir_found"})
        return {"source": "local_kicad", "dirs_checked": [], "candidates": [], "resolution_trace": trace}

    tokens = [t for t in re.split(r"[\s/,_-]+", package_name.strip().lower()) if t]
    scored = []
    for root in dirs:
        for ext in ("*.step", "*.stp", "*.wrl"):
            for fpath in root.rglob(ext):
                stem = fpath.stem.lower()
                rel = str(fpath.relative_to(root)).lower()
                hits = sum(1 for tok in tokens if tok in stem or tok in rel)
                if hits == 0:
                    continue
                score = hits * 10 + (15 if package_name.lower() in stem else 0) + (5 if fpath.suffix.lower() == ".step" else 0)
                scored.append((score, fpath, root))

    scored.sort(key=lambda x: (-x[0], x[1].name))
    candidates = []
    for score, fpath, root in scored[: max(1, limit)]:
        fmt = fpath.suffix.lstrip(".").lower()
        candidates.append(
            make_candidate(
                source="local_kicad",
                model_id=str(fpath.relative_to(root)).replace("\\", "/"),
                title=fpath.stem,
                package_name=package_name,
                formats=[fmt],
                source_url=str(fpath),
                license_name="CC-BY-SA-4.0-KiCad-Exception",
                author="KiCad Official Library",
                commercial_use_allowed=True,
                extra={"local_path": str(fpath), "match_score": score},
            )
        )

    trace.append(
        {
            "source": "local_kicad",
            "status": "hit" if candidates else "miss",
            "dirs_checked": [str(d) for d in dirs],
            "count": len(candidates),
        }
    )
    return {"source": "local_kicad", "dirs_checked": [str(d) for d in dirs], "candidates": candidates, "resolution_trace": trace}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="local_kicad.py",
        description="Search locally installed KiCad 3D model libraries by package name (zero network download).",
    )
    p.add_argument("package", help="Package name to search (e.g. 'TO-220-3', 'C_0805', 'LQFP-32').")
    p.add_argument("--extra-dir", type=Path, action="append", default=[], help="Additional local 3dmodels directory to scan.")
    p.add_argument("--limit", type=int, default=10, help="Maximum candidates to return (default: 10).")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    res = search_local_kicad(args.package, limit=args.limit, extra_dirs=args.extra_dir)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
