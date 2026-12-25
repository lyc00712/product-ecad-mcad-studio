#!/usr/bin/env python3
"""Multi-source 3D component sourcing hub producing a Candidate Matrix JSON.

Queries inbox_models, local_kicad, partreel, kicad_gitlab, lcsc_easyeda,
ultralibrarian (optional), traceparts (optional), and sketchfab with bounded
<=15s per-source timeouts. Emits explicit Host Agent WebSearch backfill queries
whenever automated APIs return no verified 3D candidates.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from model_sources import (  # noqa: E402
    asset_resolver,
    kicad_gitlab,
    lcsc_easyeda,
    local_kicad,
    partreel,
    sketchfab,
    traceparts,
    ultralibrarian,
)

DEFAULT_CACHE_DIR = Path(".ecad_assets")
DEFAULT_INBOX_DIR = Path("inbox_models")


def _timed_call(name: str, fn: Callable[[], Dict[str, Any]]) -> Dict[str, Any]:
    t0 = time.monotonic()
    try:
        res = fn()
        elapsed = round((time.monotonic() - t0) * 1000.0, 1)
        cands = res.get("candidates") or []
        return {
            "source": name,
            "status": res.get("status") or ("hit" if cands else "miss"),
            "hit_count": len(cands),
            "elapsed_ms": elapsed,
            "candidates": cands,
            "trace": res.get("resolution_trace") or [],
            "error": None,
        }
    except Exception as exc:
        return {
            "source": name,
            "status": "error",
            "hit_count": 0,
            "elapsed_ms": round((time.monotonic() - t0) * 1000.0, 1),
            "candidates": [],
            "trace": [{"source": name, "status": "error", "reason": str(exc)}],
            "error": str(exc),
        }


def build_candidate_matrix(
    query: str,
    package_name: str = "",
    mpn: str = "",
    lcsc_id: Optional[str] = None,
    include_sketchfab: bool = True,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    inbox_dir: Path = DEFAULT_INBOX_DIR,
    per_source_timeout: float = 15.0,
) -> Dict[str, Any]:
    pkg = package_name or query
    timeout = min(max(1.0, per_source_timeout), 15.0)

    def _check_inbox() -> Dict[str, Any]:
        hit = asset_resolver.scan_inbox_models(mpn or pkg, inbox_dir=inbox_dir)
        return {"status": "hit" if hit else "miss", "candidates": [hit["candidate"]] if hit else [], "resolution_trace": []}

    tasks: Dict[str, Callable[[], Dict[str, Any]]] = {
        "inbox_models": _check_inbox,
        "local_kicad": lambda: local_kicad.search_local_kicad(pkg, limit=5),
        "partreel": lambda: partreel.search_partreel_candidates(mpn or query, limit=5, cache_dir=cache_dir / "partreel", timeout=timeout),
        "kicad_gitlab": lambda: kicad_gitlab.search_kicad_gitlab(pkg, limit=5, timeout=timeout),
        "lcsc_easyeda": lambda: lcsc_easyeda.fetch_lcsc_3d(lcsc_id, query_hint=f"{mpn or query} {pkg}", cache_dir=cache_dir / "lcsc_easyeda"),
        "ultralibrarian": lambda: ultralibrarian.search_ultralibrarian(mpn or query, limit=5, timeout=timeout),
        "traceparts": lambda: traceparts.search_traceparts(mpn or query, limit=5, timeout=timeout),
    }
    if include_sketchfab:
        tasks["sketchfab"] = lambda: sketchfab.search_sketchfab(query, count=6, timeout=timeout)

    summary: List[Dict[str, Any]] = []
    all_candidates: List[Dict[str, Any]] = []
    all_traces: List[Dict[str, Any]] = []

    with ThreadPoolExecutor(max_workers=min(8, len(tasks))) as pool:
        futs = {name: pool.submit(_timed_call, name, fn) for name, fn in tasks.items()}
        for name, fut in futs.items():
            try:
                out = fut.result(timeout=timeout + 2.0)
            except FutureTimeout:
                out = {
                    "source": name,
                    "status": "timeout",
                    "hit_count": 0,
                    "elapsed_ms": round(timeout * 1000.0, 1),
                    "candidates": [],
                    "trace": [{"source": name, "status": "timeout", "reason": f"exceeded_{timeout}s"}],
                    "error": f"timeout>{timeout}s",
                }
            summary.append({k: out[k] for k in ("source", "status", "hit_count", "elapsed_ms", "error")})
            all_candidates.extend(out["candidates"])
            all_traces.extend(out["trace"])

    nc_warnings = [
        {"source": c["source"], "model_id": c["model_id"], "license": c["license"], "url": c["source_url"]}
        for c in all_candidates
        if c.get("commercial_use_allowed") is False
    ]

    needs_backfill = len(all_candidates) == 0 or not any(
        any(f in ("step", "glb", "gltf", "wrl", "obj", "stl") for f in (c.get("formats") or []))
        for c in all_candidates
    )

    backfill_protocol = {
        "required": needs_backfill,
        "host_agent_websearch_queries": [
            f"site:item.szlcsc.com {mpn or query} {pkg}".strip(),
            f"{mpn or query} {pkg} datasheet pdf package outline".strip(),
            f"{query} sketchfab OR grabcad free 3d model step".strip(),
        ],
        "instructions": (
            "If no verified 3D candidate matched, run native WebSearch/WebFetch with the queries above to retrieve "
            "a real LCSC C-code, datasheet outline dimensions, or GrabCAD/Sketchfab candidate URLs (never fabricate C-codes; "
            "for GrabCAD, present links for the user to place downloads in inbox_models/)."
        ),
    }

    return {
        "schema_version": "1.1.0",
        "query": query,
        "package": pkg,
        "mpn": mpn,
        "lcsc_id": lcsc_id,
        "total_candidates": len(all_candidates),
        "source_summary": summary,
        "non_commercial_warnings": nc_warnings,
        "agent_websearch_backfill": backfill_protocol,
        "candidates": all_candidates,
        "resolution_trace": all_traces,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="sourcing_hub.py",
        description="Aggregate multi-source 3D component searches into a unified Candidate Matrix JSON (<=15s per source).",
    )
    p.add_argument("query", help="Component search query (e.g. 'IHW20N135R5', 'TO-220-3', 'cooling fan 100mm').")
    p.add_argument("--package", default="", help="Canonical package name (e.g. 'TO-220-3', 'C_0805', 'LQFP-32').")
    p.add_argument("--mpn", default="", help="Manufacturer Part Number.")
    p.add_argument("--lcsc-id", default=None, help="Verified LCSC C-code (e.g. C2040).")
    p.add_argument("--no-sketchfab", action="store_true", help="Skip Sketchfab public search.")
    p.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    p.add_argument("--inbox-dir", type=Path, default=DEFAULT_INBOX_DIR)
    p.add_argument("--timeout", type=float, default=15.0, help="Per-source timeout in seconds (max 15s).")
    p.add_argument("--output", type=Path, default=None, help="Optional JSON file output path.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    matrix = build_candidate_matrix(
        query=args.query,
        package_name=args.package,
        mpn=args.mpn,
        lcsc_id=args.lcsc_id,
        include_sketchfab=not args.no_sketchfab,
        cache_dir=args.cache_dir,
        inbox_dir=args.inbox_dir,
        per_source_timeout=args.timeout,
    )
    text = json.dumps(matrix, ensure_ascii=False, indent=2)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
