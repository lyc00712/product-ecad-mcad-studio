#!/usr/bin/env python3
"""Optional TraceParts API Gateway client (runs only when credentials are set).

Reads TRACEPARTS_TENANT_UID and TRACEPARTS_API_KEY from environment variables.
Exchanges credentials for a Bearer token, requests STEP AP214 via
Product/cadRequest, and polls Product/cadFileUrl on HTTP 204 every 3 seconds
(max 20 attempts) until HTTP 200. Skips gracefully when credentials are absent.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import http_request_bytes, make_candidate  # type: ignore
    from verify import verify_file  # type: ignore
else:
    from . import http_request_bytes, make_candidate
    from .verify import verify_file

GATEWAY_BASE = "https://api-gateway.traceparts.com"
DEFAULT_CACHE_DIR = Path(".ecad_assets") / "traceparts"
STEP_AP214_FORMAT_ID = 19  # TraceParts STEP AP214 CAD format ID


def _get_credentials() -> tuple[str, str]:
    return (
        os.environ.get("TRACEPARTS_TENANT_UID", "").strip(),
        os.environ.get("TRACEPARTS_API_KEY", "").strip(),
    )


def _acquire_bearer_token(tenant_uid: str, api_key: str, timeout: float = 15.0) -> str:
    url = f"{GATEWAY_BASE}/v2/Authentication/token"
    body = json.dumps({"tenantUid": tenant_uid, "apiKey": api_key}).encode("utf-8")
    status, _, raw = http_request_bytes(
        url,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        data=body,
        method="POST",
        timeout=timeout,
    )
    if status < 200 or status >= 300:
        raise RuntimeError(f"TraceParts auth HTTP {status}: {raw[:200].decode('utf-8', errors='replace')}")
    doc = json.loads(raw.decode("utf-8"))
    tok = doc.get("access_token") or doc.get("token")
    if not tok:
        raise RuntimeError("TraceParts auth response missing access_token")
    return str(tok)


def search_traceparts(query: str, limit: int = 8, timeout: float = 15.0) -> Dict[str, Any]:
    tenant, api_key = _get_credentials()
    if not tenant or not api_key:
        return {
            "source": "traceparts",
            "status": "skipped_no_credentials",
            "candidates": [],
            "resolution_trace": [
                {"source": "traceparts", "status": "skipped", "reason": "TRACEPARTS_TENANT_UID_or_API_KEY_not_set"}
            ],
        }

    try:
        token = _acquire_bearer_token(tenant, api_key, timeout=timeout)
        qs = urllib.parse.urlencode({"query": query, "cultureInfo": "en"})
        status, _, raw = http_request_bytes(
            f"{GATEWAY_BASE}/v3/Search/PartNumberList?{qs}",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            timeout=timeout,
        )
        if status < 200 or status >= 300:
            raise RuntimeError(f"HTTP {status}: {raw[:200].decode('utf-8', errors='replace')}")
        data = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        return {
            "source": "traceparts",
            "status": "error",
            "candidates": [],
            "resolution_trace": [{"source": "traceparts", "status": "error", "reason": str(exc)}],
        }

    items = data if isinstance(data, list) else (data.get("partNumberList") or data.get("results") or [])
    candidates = []
    for item in items[: max(1, limit)]:
        if not isinstance(item, dict):
            continue
        pid = str(item.get("partNumber") or item.get("partId") or "")
        candidates.append(
            make_candidate(
                source="traceparts",
                model_id=pid,
                title=str(item.get("title") or item.get("description") or pid),
                mpn=pid or None,
                formats=["step"],
                source_url=item.get("productUrl") or "https://www.traceparts.com",
                license_name="TraceParts-Vendor-Terms",
                author=str(item.get("supplierName") or "TraceParts"),
                commercial_use_allowed=True,
                extra={"classificationId": item.get("classificationId"), "partId": item.get("partId")},
            )
        )
    return {
        "source": "traceparts",
        "status": "hit" if candidates else "miss",
        "candidates": candidates,
        "resolution_trace": [{"source": "traceparts", "status": "hit" if candidates else "miss", "count": len(candidates)}],
    }


def request_and_download_step(
    classification_id: str,
    part_number: str,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    cad_format_id: int = STEP_AP214_FORMAT_ID,
    max_polls: int = 20,
    poll_interval_sec: float = 3.0,
) -> Dict[str, Any]:
    tenant, api_key = _get_credentials()
    if not tenant or not api_key:
        return {"status": "skipped_no_credentials", "reason": "TRACEPARTS_TENANT_UID_or_API_KEY_not_set"}

    trace: List[Dict[str, Any]] = []
    token = _acquire_bearer_token(tenant, api_key)
    auth_hdrs = {"Authorization": f"Bearer {token}", "Accept": "application/json", "Content-Type": "application/json"}

    req_body = json.dumps(
        {"classificationId": classification_id, "partNumber": part_number, "cadFormatId": cad_format_id}
    ).encode("utf-8")
    st, _, raw = http_request_bytes(f"{GATEWAY_BASE}/v3/Product/cadRequest", headers=auth_hdrs, data=req_body, method="POST")
    trace.append({"step": "cadRequest", "http_status": st})
    if st < 200 or st >= 300:
        return {"status": "cad_request_failed", "http_status": st, "resolution_trace": trace}

    cad_req_id = (json.loads(raw.decode("utf-8")) or {}).get("cadRequestId")
    file_url = None
    for attempt in range(1, max_polls + 1):
        qs = urllib.parse.urlencode({"cadRequestId": cad_req_id})
        pst, _, praw = http_request_bytes(f"{GATEWAY_BASE}/v3/Product/cadFileUrl?{qs}", headers={"Authorization": f"Bearer {token}"})
        trace.append({"step": "cadFileUrl", "attempt": attempt, "http_status": pst})
        if pst == 200:
            file_url = (json.loads(praw.decode("utf-8")) or {}).get("filesPath")
            break
        if pst == 204:
            time.sleep(poll_interval_sec)
            continue
        return {"status": "poll_failed", "http_status": pst, "resolution_trace": trace}

    if not file_url:
        return {"status": "poll_timeout", "resolution_trace": trace}

    dst, _, body = http_request_bytes(file_url)
    if dst != 200:
        return {"status": "file_download_failed", "http_status": dst, "resolution_trace": trace}

    ext = ".zip" if file_url.lower().endswith(".zip") else ".step"
    dest = cache_dir / f"{part_number}{ext}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)
    v = verify_file(dest, expected_format=ext.lstrip("."))
    return {"status": "downloaded" if v["valid"] else "verification_failed", "path": str(dest.resolve()), "verification": v, "resolution_trace": trace}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="traceparts.py",
        description="Optional TraceParts STEP AP214 client (reads TRACEPARTS_TENANT_UID & TRACEPARTS_API_KEY; skips if unset).",
    )
    sub = p.add_subparsers(dest="command", required=True)
    ps = sub.add_parser("search", help="Search TraceParts catalog.")
    ps.add_argument("query")
    ps.add_argument("--limit", type=int, default=8)

    pd = sub.add_parser("download", help="Request STEP AP214 and poll cadFileUrl (HTTP 204 every 3s, max 20x).")
    pd.add_argument("--classification-id", required=True)
    pd.add_argument("--part-number", required=True)
    pd.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "search":
        print(json.dumps(search_traceparts(args.query, limit=args.limit), ensure_ascii=False, indent=2))
        return 0
    if args.command == "download":
        res = request_and_download_step(args.classification_id, args.part_number, cache_dir=args.cache_dir)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("status") in ("downloaded", "skipped_no_credentials") else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
