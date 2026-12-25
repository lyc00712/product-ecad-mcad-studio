#!/usr/bin/env python3
"""PartReel REST API client with keyword search, disk cache, and asset download.

Zero third-party dependencies (Python stdlib only).
Endpoints:
  - Catalog: GET https://partreel.com/api/v1/parts.json
  - Detail:  GET https://partreel.com/api/v1/parts/{id}.json
Assets are licensed under CC-BY-4.0 (attribution: "PartReel").
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

CATALOG_URL = "https://partreel.com/api/v1/parts.json"
DETAIL_URL_TEMPLATE = "https://partreel.com/api/v1/parts/{part_id}.json"
USER_AGENT = "product-ecad-mcad-studio/1.0 (+https://agentskills.io)"
DEFAULT_CACHE_DIR = Path(".part_kb") / "cache" / "partreel"
DEFAULT_CACHE_TTL_SEC = 86400
ATTRIBUTION_TEXT = "PartReel (CC-BY-4.0)"

FORMAT_FILE_KEYS = {
    "step": "model_3d",
    "glb": "preview",
    "kicad_mod": "footprint",
    "kicad_sym": "symbol",
    "footprint_svg": "footprint_svg",
    "symbol_svg": "symbol_svg",
}


def _http_get_bytes(url: str, timeout: float = 20.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _load_json_with_cache(
    url: str,
    cache_path: Path,
    ttl_sec: int,
    refresh: bool,
    timeout: float,
    allow_stale_on_error: bool = False,
) -> Tuple[Dict[str, Any], str]:
    now = time.time()
    if not refresh and cache_path.exists():
        age = now - cache_path.stat().st_mtime
        if age <= ttl_sec:
            with cache_path.open("r", encoding="utf-8") as fh:
                return json.load(fh), "cache_hit"

    try:
        raw = _http_get_bytes(url, timeout=timeout)
        data = json.loads(raw.decode("utf-8"))
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with cache_path.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        return data, "live_fetched_and_cached"
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        if allow_stale_on_error and cache_path.exists():
            with cache_path.open("r", encoding="utf-8") as fh:
                return json.load(fh), f"stale_cache_fallback ({exc})"
        raise RuntimeError(f"PartReel live request failed for {url}: {exc}") from exc


def fetch_catalog(
    cache_dir: Path = DEFAULT_CACHE_DIR,
    ttl_sec: int = DEFAULT_CACHE_TTL_SEC,
    refresh: bool = False,
    timeout: float = 20.0,
    allow_stale: bool = False,
) -> Tuple[Dict[str, Any], str]:
    cache_file = cache_dir / "parts_index.json"
    return _load_json_with_cache(CATALOG_URL, cache_file, ttl_sec, refresh, timeout, allow_stale)


def fetch_part_detail(
    part_id: str,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    ttl_sec: int = DEFAULT_CACHE_TTL_SEC,
    refresh: bool = False,
    timeout: float = 20.0,
    allow_stale: bool = False,
) -> Tuple[Dict[str, Any], str]:
    safe_id = re.sub(r"[^a-zA-Z0-9._-]", "_", part_id.strip())
    if not safe_id:
        raise ValueError("part_id must be non-empty")
    url = DETAIL_URL_TEMPLATE.format(part_id=safe_id)
    cache_file = cache_dir / "parts" / f"{safe_id}.json"
    return _load_json_with_cache(url, cache_file, ttl_sec, refresh, timeout, allow_stale)


def score_part(part: Dict[str, Any], tokens: List[str]) -> float:
    pid = str(part.get("id", "")).lower()
    name = str(part.get("name", "")).lower()
    family = str(part.get("family", "")).lower()
    mfr = str(part.get("manufacturer", "")).lower()
    cat = str(part.get("category", "")).lower()
    kws = " ".join(str(k).lower() for k in (part.get("keywords") or []))
    haystack = " ".join([pid, name, family, mfr, cat, kws])

    full_query = " ".join(tokens)
    score = 0.0
    if full_query == pid:
        score += 120.0
    elif full_query in pid:
        score += 60.0
    if full_query in name:
        score += 45.0

    matched = 0
    for tok in tokens:
        if tok in pid:
            score += 25.0
            matched += 1
        elif tok in name:
            score += 20.0
            matched += 1
        elif tok in kws:
            score += 12.0
            matched += 1
        elif tok in family or tok in mfr or tok in cat:
            score += 8.0
            matched += 1
        elif tok in haystack:
            score += 4.0
            matched += 1

    if matched == 0:
        return 0.0
    if matched == len(tokens):
        score += 20.0
    if part.get("verified"):
        score += 2.0
    return score


def search_catalog(
    catalog: Dict[str, Any],
    query: str,
    category: Optional[str] = None,
    limit: int = 10,
) -> List[Dict[str, Any]]:
    parts = catalog.get("parts") or []
    tokens = [t for t in re.split(r"[\s/,_-]+", query.strip().lower()) if t]
    cat_filter = category.strip().lower() if category else None

    scored: List[Tuple[float, Dict[str, Any]]] = []
    for item in parts:
        if cat_filter and str(item.get("category", "")).lower() != cat_filter:
            continue
        if not tokens:
            scored.append((1.0, item))
            continue
        sc = score_part(item, tokens)
        if sc > 0:
            scored.append((sc, item))

    scored.sort(key=lambda pair: (-pair[0], str(pair[1].get("id", ""))))
    results = []
    for sc, item in scored[: max(1, limit)]:
        entry = dict(item)
        entry["_match_score"] = round(sc, 2)
        results.append(entry)
    return results


def inspect_part_assets(detail: Dict[str, Any]) -> Dict[str, Any]:
    files = detail.get("files") or {}
    step_url = files.get("model_3d") or None
    glb_url = files.get("preview") or None
    return {
        "id": detail.get("id"),
        "name": detail.get("name"),
        "manufacturer": detail.get("manufacturer"),
        "mpn_pattern": detail.get("mpn_pattern"),
        "category": detail.get("category"),
        "license": detail.get("license", "CC-BY-4.0"),
        "attribution": ATTRIBUTION_TEXT,
        "has_step_3d": bool(step_url),
        "has_glb_3d": bool(glb_url),
        "proxy_3d_required": not (bool(step_url) or bool(glb_url)),
        "files": {
            "kicad_sym": files.get("symbol") or None,
            "kicad_mod": files.get("footprint") or None,
            "step": step_url,
            "glb": glb_url,
        },
        "datasheet": detail.get("datasheet") or None,
        "page": detail.get("page") or None,
        "api": detail.get("api") or None,
    }


def download_assets(
    detail: Dict[str, Any],
    download_dir: Path,
    requested_formats: List[str],
    timeout: float = 30.0,
) -> Dict[str, Any]:
    files = detail.get("files") or {}
    part_id = str(detail.get("id", "unknown_part"))
    out_dir = download_dir / part_id
    out_dir.mkdir(parents=True, exist_ok=True)

    downloaded: Dict[str, str] = {}
    skipped: Dict[str, str] = {}

    for fmt in requested_formats:
        fmt_key = fmt.strip().lower()
        file_key = FORMAT_FILE_KEYS.get(fmt_key)
        if not file_key:
            skipped[fmt_key] = f"unsupported format (choose from {', '.join(FORMAT_FILE_KEYS)})"
            continue
        url = files.get(file_key)
        if not url or not isinstance(url, str) or not url.strip():
            skipped[fmt_key] = "not_available_on_partreel (URL empty; use proxy_3d if 3D required)"
            continue
        filename = Path(url.split("?")[0]).name or f"{part_id}.{fmt_key}"
        dest = out_dir / filename
        data = _http_get_bytes(url, timeout=timeout)
        dest.write_bytes(data)
        downloaded[fmt_key] = str(dest.resolve())

    return {"downloaded": downloaded, "skipped": skipped, "attribution": ATTRIBUTION_TEXT}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="search_parts.py",
        description="Query the live PartReel REST API (no API key), cache results locally, and download verified ECAD/3D assets.",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"Local disk cache directory (default: {DEFAULT_CACHE_DIR})",
    )
    parser.add_argument(
        "--cache-ttl",
        type=int,
        default=DEFAULT_CACHE_TTL_SEC,
        help=f"Cache TTL in seconds (default: {DEFAULT_CACHE_TTL_SEC})",
    )
    parser.add_argument("--refresh", action="store_true", help="Bypass cache and fetch fresh JSON from partreel.com")
    parser.add_argument("--timeout", type=float, default=20.0, help="HTTP request timeout in seconds (default: 20)")
    parser.add_argument(
        "--offline-fallback",
        action="store_true",
        help="Use stale cached JSON only if live network request fails (never fabricates data).",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search the PartReel catalog by keyword and optional category.")
    p_search.add_argument("query", help="Search keywords (e.g. 'usb_c_16p', 'to-247', 'capacitor', 'connector')")
    p_search.add_argument("--category", default=None, help="Filter by PartReel category (e.g. connector, ic, power, passive)")
    p_search.add_argument("--limit", type=int, default=10, help="Max results to return (default: 10)")

    p_get = sub.add_parser("get", help="Fetch full JSON metadata for a single PartReel part ID and optionally download assets.")
    p_get.add_argument("part_id", help="Exact PartReel part ID (e.g. 'usb_c_16p')")
    p_get.add_argument(
        "--download-dir",
        type=Path,
        default=None,
        help="Directory to download requested asset files into.",
    )
    p_get.add_argument(
        "--formats",
        default="step,glb,kicad_mod,kicad_sym",
        help="Comma-separated formats to download when --download-dir is set (default: step,glb,kicad_mod,kicad_sym)",
    )
    p_get.add_argument(
        "--raw",
        action="store_true",
        help="Print the complete upstream PartReel JSON payload alongside the asset summary.",
    )

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "search":
            catalog, cache_status = fetch_catalog(
                cache_dir=args.cache_dir,
                ttl_sec=args.cache_ttl,
                refresh=args.refresh,
                timeout=args.timeout,
                allow_stale=args.offline_fallback,
            )
            matches = search_catalog(catalog, args.query, category=args.category, limit=args.limit)
            payload = {
                "source": "PartReel",
                "catalog_url": CATALOG_URL,
                "cache_status": cache_status,
                "cache_dir": str(args.cache_dir.resolve()),
                "catalog_total_parts": len(catalog.get("parts") or []),
                "query": args.query,
                "category_filter": args.category,
                "attribution": ATTRIBUTION_TEXT,
                "results": matches,
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0

        if args.command == "get":
            detail, cache_status = fetch_part_detail(
                args.part_id,
                cache_dir=args.cache_dir,
                ttl_sec=args.cache_ttl,
                refresh=args.refresh,
                timeout=args.timeout,
                allow_stale=args.offline_fallback,
            )
            summary = inspect_part_assets(detail)
            output: Dict[str, Any] = {
                "source": "PartReel",
                "cache_status": cache_status,
                "cache_file": str((args.cache_dir / "parts" / f"{args.part_id}.json").resolve()),
                "summary": summary,
            }
            if args.download_dir is not None:
                fmts = [f for f in args.formats.split(",") if f.strip()]
                output["downloads"] = download_assets(detail, args.download_dir, fmts, timeout=args.timeout)
            if args.raw:
                output["raw"] = detail
            print(json.dumps(output, ensure_ascii=False, indent=2))
            return 0

    except Exception as exc:
        err = {"status": "error", "source": "PartReel", "error": str(exc)}
        print(json.dumps(err, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
