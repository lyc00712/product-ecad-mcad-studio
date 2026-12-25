#!/usr/bin/env python3
"""Optional Ultra Librarian REST API client (runs only when ULTRALIB_TOKEN is set).

Endpoint: GET https://api.ultralibrarian.com/api/v1/cip/keywordsearch
Params: keyword, requires_3d=true
Auth: Header `Authorization: Bearer <ULTRALIB_TOKEN>`
Also returns image_url (usable as Track-A reference photo) and datasheet_url.
Consult https://api.ultralibrarian.com/ for current token/download specs.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import http_get_json, make_candidate  # type: ignore
else:
    from . import http_get_json, make_candidate

SEARCH_URL = "https://api.ultralibrarian.com/api/v1/cip/keywordsearch"
DOCS_URL = "https://api.ultralibrarian.com/"


def search_ultralibrarian(
    keyword: str,
    requires_3d: bool = True,
    limit: int = 8,
    timeout: float = 15.0,
) -> Dict[str, Any]:
    token = os.environ.get("ULTRALIB_TOKEN", "").strip()
    if not token:
        return {
            "source": "ultralibrarian",
            "status": "skipped_no_credentials",
            "docs_url": DOCS_URL,
            "candidates": [],
            "resolution_trace": [
                {
                    "source": "ultralibrarian",
                    "status": "skipped",
                    "reason": "ULTRALIB_TOKEN_not_set (optional; see https://api.ultralibrarian.com/)",
                }
            ],
        }

    qs = urllib.parse.urlencode({"keyword": keyword, "requires_3d": str(requires_3d).lower()})
    url = f"{SEARCH_URL}?{qs}"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    try:
        payload = http_get_json(url, headers=headers, timeout=timeout)
    except Exception as exc:
        return {
            "source": "ultralibrarian",
            "status": "error",
            "candidates": [],
            "resolution_trace": [{"source": "ultralibrarian", "status": "error", "reason": str(exc)}],
        }

    items = payload if isinstance(payload, list) else (payload.get("results") or payload.get("parts") or payload.get("data") or [])
    candidates = []
    for item in items[: max(1, limit)]:
        if not isinstance(item, dict):
            continue
        mpn = str(item.get("mpn") or item.get("partNumber") or "")
        uid = str(item.get("uid") or item.get("id") or mpn)
        has_step = bool(item.get("ecad_model_step_exists") or item.get("has3dModel"))
        formats = ["step"] if has_step else []
        candidates.append(
            make_candidate(
                source="ultralibrarian",
                model_id=uid,
                title=str(item.get("description") or mpn or uid),
                package_name=str(item.get("package") or item.get("footprintName") or ""),
                mpn=mpn or None,
                formats=formats,
                preview_image_url=item.get("image_url") or item.get("imageUrl"),
                datasheet_url=item.get("datasheet_url") or item.get("datasheetUrl"),
                source_url=item.get("url") or f"https://app.ultralibrarian.com/details/{uid}",
                license_name="UltraLibrarian-Terms",
                author=str(item.get("manufacturer") or "Ultra Librarian"),
                commercial_use_allowed=True,
                extra={"ecad_model_step_exists": has_step},
            )
        )

    return {
        "source": "ultralibrarian",
        "status": "hit" if candidates else "miss",
        "candidates": candidates,
        "resolution_trace": [{"source": "ultralibrarian", "status": "hit" if candidates else "miss", "count": len(candidates)}],
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ultralibrarian.py",
        description="Optional Ultra Librarian keyword search client (reads ULTRALIB_TOKEN; skips gracefully if unset).",
    )
    p.add_argument("keyword", help="Part MPN or keyword to search.")
    p.add_argument("--allow-no-3d", action="store_true", help="Set requires_3d=false.")
    p.add_argument("--limit", type=int, default=8)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    res = search_ultralibrarian(args.keyword, requires_3d=not args.allow_no_3d, limit=args.limit)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
