#!/usr/bin/env python3
"""Shared AssetCandidate model and stdlib HTTP helpers for scripts/model_sources."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

USER_AGENT = "product-ecad-mcad-studio/1.1 (+https://agentskills.io)"
DEFAULT_TIMEOUT_SEC = 15.0

CANDIDATE_FIELDS = (
    "source",
    "model_id",
    "title",
    "package_name",
    "lcsc_id",
    "mpn",
    "formats",
    "preview_image_url",
    "datasheet_url",
    "source_url",
    "license",
    "author",
    "commercial_use_allowed",
)


def make_candidate(
    source: str,
    model_id: str,
    title: str,
    package_name: str = "",
    lcsc_id: Optional[str] = None,
    mpn: Optional[str] = None,
    formats: Optional[List[str]] = None,
    preview_image_url: Optional[str] = None,
    datasheet_url: Optional[str] = None,
    source_url: Optional[str] = None,
    license_name: Optional[str] = None,
    author: Optional[str] = None,
    commercial_use_allowed: Optional[bool] = True,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Construct a normalized AssetCandidate dictionary."""
    rec: Dict[str, Any] = {
        "source": source,
        "model_id": str(model_id),
        "title": str(title),
        "package_name": str(package_name or ""),
        "lcsc_id": lcsc_id,
        "mpn": mpn,
        "formats": list(formats or []),
        "preview_image_url": preview_image_url,
        "datasheet_url": datasheet_url,
        "source_url": source_url,
        "license": license_name,
        "author": author,
        "commercial_use_allowed": commercial_use_allowed,
    }
    if extra:
        rec["extra"] = extra
    return rec


def http_request_bytes(
    url: str,
    headers: Optional[Dict[str, str]] = None,
    data: Optional[bytes] = None,
    method: Optional[str] = None,
    timeout: float = DEFAULT_TIMEOUT_SEC,
) -> Tuple[int, Dict[str, str], bytes]:
    """Perform an HTTP request via stdlib urllib with bounded timeout <= 15s."""
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=min(timeout, 15.0)) as resp:
            status = getattr(resp, "status", 200)
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            return int(status), resp_headers, resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read() if exc.fp else b""
        resp_headers = {k.lower(): v for k, v in (exc.headers.items() if exc.headers else [])}
        return int(exc.code), resp_headers, body


def http_get_json(
    url: str,
    headers: Optional[Dict[str, str]] = None,
    timeout: float = DEFAULT_TIMEOUT_SEC,
) -> Any:
    hdrs = {"Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    status, _, body = http_request_bytes(url, headers=hdrs, timeout=timeout)
    if status < 200 or status >= 300:
        snippet = body[:240].decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {status} for {url}: {snippet}")
    return json.loads(body.decode("utf-8"))
