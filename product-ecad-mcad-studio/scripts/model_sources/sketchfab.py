#!/usr/bin/env python3
"""Sketchfab Data API v3 search & immediate glTF zip downloader/extractor.

Ideal for fans, heatsinks, housings, and non-standard electromechanical assemblies.
- Public search (no token required): GET https://api.sketchfab.com/v3/search?type=models&q=<q>&downloadable=true&count=12
- Download (requires SKETCHFAB_API_TOKEN): GET https://api.sketchfab.com/v3/models/{uid}/download
  Immediately downloads & extracts the 300-second expiring zip into .ecad_assets/
  WITHOUT EVER caching the temporary URL.
- Flags NonCommercial (NC) licenses explicitly for commercial/competition review.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import http_get_json, http_request_bytes, make_candidate  # type: ignore
    from verify import verify_file  # type: ignore
else:
    from . import http_get_json, http_request_bytes, make_candidate
    from .verify import verify_file

SEARCH_URL = "https://api.sketchfab.com/v3/search"
DOWNLOAD_URL_TMPL = "https://api.sketchfab.com/v3/models/{uid}/download"
DEFAULT_CACHE_DIR = Path(".ecad_assets") / "sketchfab"


def _parse_license(lic_obj: Any) -> tuple[str, bool, Optional[str]]:
    if isinstance(lic_obj, dict):
        label = str(lic_obj.get("label") or lic_obj.get("slug") or "Unknown")
    else:
        label = str(lic_obj or "Unknown")
    low = label.lower()
    is_nc = ("noncommercial" in low) or ("-nc" in low) or (" nc" in low)
    warning = "NON_COMMERCIAL_LICENSE: Replace or obtain permission before commercial/competition use." if is_nc else None
    return label, (not is_nc), warning


def search_sketchfab(query: str, count: int = 12, timeout: float = 15.0) -> Dict[str, Any]:
    qs = urllib.parse.urlencode({"type": "models", "q": query, "downloadable": "true", "count": min(count, 24)})
    url = f"{SEARCH_URL}?{qs}"
    try:
        data = http_get_json(url, timeout=timeout)
    except Exception as exc:
        return {
            "source": "sketchfab",
            "status": "error",
            "candidates": [],
            "resolution_trace": [{"source": "sketchfab", "status": "error", "reason": str(exc)}],
        }

    candidates = []
    for item in (data.get("results") or [])[:count]:
        uid = str(item.get("uid", ""))
        lic_label, comm_ok, nc_warn = _parse_license(item.get("license"))
        thumbs = ((item.get("thumbnails") or {}).get("images") or [])
        preview = thumbs[0].get("url") if thumbs else None
        author = str((item.get("user") or {}).get("displayName") or (item.get("user") or {}).get("username") or "Unknown")
        extra = {"vertex_count": item.get("vertexCount"), "face_count": item.get("faceCount")}
        if nc_warn:
            extra["commercial_warning"] = nc_warn
        candidates.append(
            make_candidate(
                source="sketchfab",
                model_id=uid,
                title=str(item.get("name") or uid),
                formats=["gltf"],
                preview_image_url=preview,
                source_url=item.get("viewerUrl") or f"https://sketchfab.com/3d-models/{uid}",
                license_name=lic_label,
                author=author,
                commercial_use_allowed=comm_ok,
                extra=extra,
            )
        )

    return {
        "source": "sketchfab",
        "status": "hit" if candidates else "miss",
        "candidates": candidates,
        "resolution_trace": [{"source": "sketchfab", "status": "hit" if candidates else "miss", "count": len(candidates)}],
    }


def download_and_extract_sketchfab(uid: str, cache_dir: Path = DEFAULT_CACHE_DIR, timeout: float = 15.0) -> Dict[str, Any]:
    token = os.environ.get("SKETCHFAB_API_TOKEN", "").strip()
    if not token:
        return {
            "source": "sketchfab",
            "status": "skipped_no_token",
            "reason": "SKETCHFAB_API_TOKEN not set (public search works without token; downloading requires free Sketchfab API token).",
            "uid": uid,
        }

    # Step 1: Request expiring 300s download URL (NEVER persist this URL to cache!)
    url = DOWNLOAD_URL_TMPL.format(uid=uid)
    try:
        meta = http_get_json(url, headers={"Authorization": f"Token {token}"}, timeout=timeout)
    except Exception as exc:
        # Retry with Bearer scheme if Token scheme rejected
        try:
            meta = http_get_json(url, headers={"Authorization": f"Bearer {token}"}, timeout=timeout)
        except Exception:
            return {"source": "sketchfab", "status": "error", "uid": uid, "reason": str(exc)}

    gltf_entry = meta.get("gltf") or {}
    temp_zip_url = gltf_entry.get("url")
    if not temp_zip_url:
        return {"source": "sketchfab", "status": "no_gltf_download", "uid": uid}

    # Step 2: Immediately fetch zip and extract scene.gltf + .bin + textures/
    st, _, zip_bytes = http_request_bytes(temp_zip_url, timeout=timeout)
    if st != 200:
        return {"source": "sketchfab", "status": "zip_download_failed", "http_status": st, "uid": uid}

    out_dir = (cache_dir / uid).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"{uid}.zip"
    zip_path.write_bytes(zip_bytes)

    v = verify_file(zip_path, expected_format="zip")
    if not v["valid"]:
        zip_path.unlink(missing_ok=True)
        return {"source": "sketchfab", "status": "invalid_zip", "verification": v, "uid": uid}

    with zipfile.ZipFile(zip_path, "r") as zf:
        # Safe extraction preventing zip-slip path traversal
        for member in zf.infolist():
            target = (out_dir / member.filename).resolve()
            if not str(target).startswith(str(out_dir)):
                continue
            zf.extract(member, out_dir)
    zip_path.unlink(missing_ok=True)

    gltf_files = list(out_dir.rglob("*.gltf")) + list(out_dir.rglob("*.glb"))
    scene_file = str(gltf_files[0].resolve()) if gltf_files else None
    return {
        "source": "sketchfab",
        "status": "extracted" if scene_file else "extracted_no_gltf_found",
        "uid": uid,
        "extracted_dir": str(out_dir),
        "scene_gltf": scene_file,
        "note": "Temporary 300s Sketchfab URL was consumed immediately and NOT cached.",
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="sketchfab.py",
        description="Sketchfab public downloadable 3D search and immediate expiring-zip glTF extractor.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    ps = sub.add_parser("search", help="Publicly search downloadable Sketchfab models (no token required).")
    ps.add_argument("query")
    ps.add_argument("--count", type=int, default=12)

    pd = sub.add_parser("download", help="Download & immediately extract a Sketchfab glTF zip (requires SKETCHFAB_API_TOKEN).")
    pd.add_argument("uid", help="Sketchfab model UID.")
    pd.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "search":
        print(json.dumps(search_sketchfab(args.query, count=args.count), ensure_ascii=False, indent=2))
        return 0
    if args.command == "download":
        res = download_and_extract_sketchfab(args.uid, cache_dir=args.cache_dir)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("status") in ("extracted", "skipped_no_token") else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
