#!/usr/bin/env python3
"""PartReel 3D asset source adapter returning unified AssetCandidate records.

Wraps the public PartReel REST API (no key required) with local disk caching,
CC-BY-4.0 attribution, and verify.py authenticity checks.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPTS_ROOT = Path(__file__).resolve().parent.parent
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import http_request_bytes, make_candidate  # type: ignore
    from verify import verify_file  # type: ignore
else:
    from . import http_request_bytes, make_candidate
    from .verify import verify_file

import search_parts as _legacy_partreel  # noqa: E402

DEFAULT_CACHE_DIR = Path(".ecad_assets") / "partreel"


def search_partreel_candidates(
    query: str,
    category: Optional[str] = None,
    limit: int = 8,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    timeout: float = 15.0,
) -> Dict[str, Any]:
    trace: List[Dict[str, Any]] = []
    try:
        catalog, cache_status = _legacy_partreel.fetch_catalog(cache_dir=cache_dir, timeout=timeout)
        hits = _legacy_partreel.search_catalog(catalog, query, category=category, limit=limit)
    except Exception as exc:
        trace.append({"source": "partreel", "status": "error", "reason": str(exc)})
        return {"source": "partreel", "candidates": [], "resolution_trace": trace}

    candidates = []
    for h in hits:
        candidates.append(
            make_candidate(
                source="partreel",
                model_id=str(h.get("id", "")),
                title=str(h.get("name", h.get("id", ""))),
                package_name=str(h.get("family", "")),
                mpn=str(h.get("name", "")),
                formats=["kicad_sym", "kicad_mod", "step", "glb"],
                source_url=h.get("page") or h.get("api"),
                license_name="CC-BY-4.0",
                author="PartReel",
                commercial_use_allowed=True,
                extra={"api": h.get("api"), "match_score": h.get("_match_score"), "verified": h.get("verified")},
            )
        )
    trace.append({"source": "partreel", "status": "hit" if candidates else "miss", "cache_status": cache_status, "count": len(candidates)})
    return {"source": "partreel", "candidates": candidates, "resolution_trace": trace}


def download_partreel_3d(
    part_id: str,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    prefer_format: str = "glb",
    timeout: float = 15.0,
) -> Dict[str, Any]:
    trace: List[Dict[str, Any]] = []
    try:
        detail, cache_status = _legacy_partreel.fetch_part_detail(part_id, cache_dir=cache_dir, timeout=timeout)
    except Exception as exc:
        trace.append({"source": "partreel", "part_id": part_id, "status": "error", "reason": str(exc)})
        return {"status": "error", "resolution_trace": trace}

    files = detail.get("files") or {}
    order = [("glb", "preview"), ("step", "model_3d")] if prefer_format == "glb" else [("step", "model_3d"), ("glb", "preview")]
    for fmt, key in order:
        url = files.get(key)
        if not url or not isinstance(url, str) or not url.strip():
            trace.append({"source": "partreel", "part_id": part_id, "format": fmt, "status": "unavailable"})
            continue
        dest = cache_dir / "models" / part_id / f"{part_id}.{fmt}"
        if dest.exists() and verify_file(dest, expected_format=fmt)["valid"]:
            trace.append({"source": "partreel", "part_id": part_id, "format": fmt, "status": "cache_hit"})
            return {"status": "cache_hit", "format": fmt, "path": str(dest.resolve()), "url": url, "license": "CC-BY-4.0", "author": "PartReel", "resolution_trace": trace}

        status, _, body = http_request_bytes(url, timeout=timeout)
        if status != 200:
            trace.append({"source": "partreel", "part_id": part_id, "format": fmt, "status": f"http_{status}"})
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(body)
        v = verify_file(dest, expected_format=fmt)
        if not v["valid"]:
            dest.unlink(missing_ok=True)
            trace.append({"source": "partreel", "part_id": part_id, "format": fmt, "status": "verify_failed", "reason": v["reason"]})
            continue
        trace.append({"source": "partreel", "part_id": part_id, "format": fmt, "status": "downloaded_and_verified"})
        return {
            "status": "downloaded_and_verified",
            "format": fmt,
            "path": str(dest.resolve()),
            "url": url,
            "license": "CC-BY-4.0",
            "author": "PartReel",
            "datasheet_url": detail.get("datasheet"),
            "verification": v,
            "resolution_trace": trace,
        }

    return {"status": "no_3d_available", "part_id": part_id, "cache_status": cache_status, "resolution_trace": trace}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="partreel.py", description="PartReel AssetCandidate search & verified 3D downloader (CC-BY-4.0).")
    sub = p.add_subparsers(dest="command", required=True)
    ps = sub.add_parser("search", help="Search PartReel catalog and return AssetCandidate records.")
    ps.add_argument("query")
    ps.add_argument("--category", default=None)
    ps.add_argument("--limit", type=int, default=8)
    ps.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)

    pd = sub.add_parser("download", help="Download and verify GLB/STEP 3D file for a PartReel part_id.")
    pd.add_argument("part_id")
    pd.add_argument("--prefer", choices=["glb", "step"], default="glb")
    pd.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "search":
        print(json.dumps(search_partreel_candidates(args.query, category=args.category, limit=args.limit, cache_dir=args.cache_dir), ensure_ascii=False, indent=2))
        return 0
    if args.command == "download":
        res = download_partreel_3d(args.part_id, cache_dir=args.cache_dir, prefer_format=args.prefer)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["status"] in ("cache_hit", "downloaded_and_verified") else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
