#!/usr/bin/env python3
"""Unified multi-source 3D asset resolver with authenticity verification & trace.

Priority order:
  1. inbox_models/ (user-downloaded GrabCAD / vendor CAD files)
  2. local_kicad   (zero-download local KiCad 3dmodels)
  3. partreel      (live PartReel GLB/STEP + disk cache, CC-BY-4.0)
  4. kicad_gitlab  (live GitLab tree lookup + on-demand single STEP download)
  5. lcsc_easyeda  (external AGPL easyeda2kicad CLI when verified C-code given)
  6. ultralibrarian / traceparts (optional API-key sources)
  7. sketchfab     (fans/heatsinks/assemblies; public search + token download)
  8. fine_parametric fallback directive (NEVER falls back to bare visible boxes!)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import kicad_gitlab  # type: ignore
    import lcsc_easyeda  # type: ignore
    import local_kicad  # type: ignore
    import partreel  # type: ignore
    import sketchfab  # type: ignore
    import traceparts  # type: ignore
    import ultralibrarian  # type: ignore
    from __init__ import make_candidate  # type: ignore
    from verify import verify_file  # type: ignore
else:
    from . import kicad_gitlab, lcsc_easyeda, local_kicad, make_candidate, partreel, sketchfab, traceparts, ultralibrarian
    from .verify import verify_file

DEFAULT_CACHE_DIR = Path(".ecad_assets")
DEFAULT_INBOX_DIR = Path("inbox_models")


def scan_inbox_models(query: str, inbox_dir: Path = DEFAULT_INBOX_DIR) -> Optional[Dict[str, Any]]:
    if not inbox_dir.is_dir():
        return None
    q = query.strip().lower()
    for ext in ("*.glb", "*.gltf", "*.step", "*.stp", "*.obj", "*.stl", "*.wrl"):
        for fpath in sorted(inbox_dir.rglob(ext)):
            if q and q not in fpath.stem.lower():
                continue
            v = verify_file(fpath)
            if v["valid"]:
                return {
                    "cached_file": str(fpath.resolve()),
                    "candidate": make_candidate(
                        source="inbox_models",
                        model_id=fpath.name,
                        title=fpath.stem,
                        package_name=query,
                        formats=[fpath.suffix.lstrip(".").lower()],
                        source_url=str(fpath.resolve()),
                        license_name="User-Supplied (Check Upstream GrabCAD/Vendor Terms)",
                        author="User Inbox",
                        commercial_use_allowed=None,
                    ),
                    "verification": v,
                }
    return None


def resolve_asset(
    query: str,
    package_name: str = "",
    mpn: str = "",
    lcsc_id: Optional[str] = None,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    inbox_dir: Path = DEFAULT_INBOX_DIR,
    download: bool = True,
    allow_sketchfab: bool = False,
) -> Dict[str, Any]:
    trace: List[Dict[str, Any]] = []
    pkg = package_name or query

    # 1. User inbox_models/
    inbox_hit = scan_inbox_models(mpn or pkg, inbox_dir=inbox_dir)
    if inbox_hit:
        trace.append({"source": "inbox_models", "status": "resolved", "file": inbox_hit["cached_file"]})
        return {
            "resolved": True,
            "asset_source": "inbox_models",
            "cached_file": inbox_hit["cached_file"],
            "candidate": inbox_hit["candidate"],
            "fallback_to_fine_parametric": False,
            "resolution_trace": trace,
        }
    trace.append({"source": "inbox_models", "status": "miss", "dir": str(inbox_dir)})

    # 2. Local KiCad (zero download)
    lk = local_kicad.search_local_kicad(pkg, limit=3)
    trace.extend(lk.get("resolution_trace") or [])
    if lk["candidates"]:
        top = lk["candidates"][0]
        lpath = (top.get("extra") or {}).get("local_path")
        if lpath and verify_file(Path(lpath))["valid"]:
            return {
                "resolved": True,
                "asset_source": "local_kicad",
                "cached_file": lpath,
                "candidate": top,
                "fallback_to_fine_parametric": False,
                "resolution_trace": trace,
            }

    # 3. PartReel (GLB/STEP, CC-BY-4.0)
    pr = partreel.search_partreel_candidates(mpn or query, limit=3, cache_dir=cache_dir / "partreel")
    trace.extend(pr.get("resolution_trace") or [])
    if pr["candidates"] and download:
        top = pr["candidates"][0]
        dl = partreel.download_partreel_3d(top["model_id"], cache_dir=cache_dir / "partreel", prefer_format="glb")
        trace.extend(dl.get("resolution_trace") or [])
        if dl.get("status") in ("cache_hit", "downloaded_and_verified"):
            return {
                "resolved": True,
                "asset_source": "partreel",
                "cached_file": dl["path"],
                "candidate": top,
                "fallback_to_fine_parametric": False,
                "resolution_trace": trace,
            }

    # 4. KiCad Official GitLab Tree API (by package name ONLY)
    kg = kicad_gitlab.search_kicad_gitlab(pkg, limit=3)
    trace.extend(kg.get("resolution_trace") or [])
    if kg["candidates"] and download:
        top = kg["candidates"][0]
        ex = top.get("extra") or {}
        dl = kicad_gitlab.download_kicad_step(ex["lib_dir"], ex["filename"], cache_dir=cache_dir / "kicad_gitlab")
        trace.append({"source": "kicad_gitlab", "download_status": dl.get("status"), "file": dl.get("path")})
        if dl.get("status") in ("cache_hit", "downloaded_and_verified"):
            return {
                "resolved": True,
                "asset_source": "kicad_gitlab",
                "cached_file": dl["path"],
                "candidate": top,
                "fallback_to_fine_parametric": False,
                "resolution_trace": trace,
            }

    # 5. LCSC via external easyeda2kicad CLI
    lc = lcsc_easyeda.fetch_lcsc_3d(lcsc_id, query_hint=f"{mpn} {pkg}".strip(), cache_dir=cache_dir / "lcsc_easyeda")
    trace.extend(lc.get("resolution_trace") or [])
    if lc.get("candidates"):
        top = lc["candidates"][0]
        return {
            "resolved": True,
            "asset_source": "lcsc_easyeda",
            "cached_file": (top.get("extra") or {}).get("local_path"),
            "candidate": top,
            "fallback_to_fine_parametric": False,
            "resolution_trace": trace,
        }

    # 6. Optional credentialed APIs (Ultra Librarian, TraceParts)
    ul = ultralibrarian.search_ultralibrarian(mpn or query, limit=3)
    trace.extend(ul.get("resolution_trace") or [])
    tp = traceparts.search_traceparts(mpn or query, limit=3)
    trace.extend(tp.get("resolution_trace") or [])

    # 7. Optional Sketchfab search (fans, heatsinks, non-standard assemblies)
    sf_candidates: List[Dict[str, Any]] = []
    if allow_sketchfab:
        sf = sketchfab.search_sketchfab(query, count=5)
        trace.extend(sf.get("resolution_trace") or [])
        sf_candidates = sf.get("candidates") or []

    # 8. Deterministic fine parametric fallback (NEVER bare visible cube!)
    return {
        "resolved": False,
        "asset_source": "fine_parametric",
        "cached_file": None,
        "candidate": None,
        "sketchfab_candidates": sf_candidates,
        "ultralibrarian_candidates": ul.get("candidates") or [],
        "fallback_to_fine_parametric": True,
        "agent_backfill_hints": [
            f"site:item.szlcsc.com {mpn or query} {pkg}".strip(),
            f"{mpn or query} datasheet pdf package outline".strip(),
            f"{query} sketchfab OR grabcad free 3d model step".strip(),
        ],
        "resolution_trace": trace,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="asset_resolver.py",
        description="Resolve a component's real 3D CAD file across inbox_models, local KiCad, PartReel, KiCad GitLab, LCSC, UltraLibrarian, TraceParts, and Sketchfab.",
    )
    p.add_argument("query", help="Component query or name.")
    p.add_argument("--package", default="", help="Canonical package name (e.g. 'TO-220-3', 'C_0805', 'LQFP-32').")
    p.add_argument("--mpn", default="", help="Manufacturer Part Number.")
    p.add_argument("--lcsc-id", default=None, help="Verified LCSC C-code (e.g. C2040).")
    p.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    p.add_argument("--inbox-dir", type=Path, default=DEFAULT_INBOX_DIR)
    p.add_argument("--no-download", action="store_true", help="Search only without downloading files.")
    p.add_argument("--allow-sketchfab", action="store_true", help="Include Sketchfab public search for non-standard assemblies.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    res = resolve_asset(
        query=args.query,
        package_name=args.package,
        mpn=args.mpn,
        lcsc_id=args.lcsc_id,
        cache_dir=args.cache_dir,
        inbox_dir=args.inbox_dir,
        download=not args.no_download,
        allow_sketchfab=args.allow_sketchfab,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
