#!/usr/bin/env python3
"""Track-A physical reference image downloader with Content-Type & magic verification.

Downloads real component photographs and datasheet outline images into the
project-local `refs/` directory (NEVER inside the Skill package) so the Agent
can visually inspect exact aspect ratios, pin counts, pitch, and polarity marks
before writing 3D geometry.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

USER_AGENT = "product-ecad-mcad-studio/1.1 (+https://agentskills.io)"
DEFAULT_REFS_DIR = Path("refs")


def detect_image_ext(head: bytes, content_type: str) -> Optional[str]:
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if head.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return ".webp"
    if head.startswith((b"GIF87a", b"GIF89a")):
        return ".gif"
    if "svg" in content_type.lower() and b"<svg" in head[:512].lower():
        return ".svg"
    return None


def download_reference_image(
    url: str,
    part_slug: str,
    refs_dir: Path = DEFAULT_REFS_DIR,
    timeout: float = 15.0,
) -> Dict[str, Any]:
    safe_slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", part_slug.strip()).strip("_") or "part"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "image/avif,image/webp,image/png,image/jpeg,image/*;q=0.8"},
    )
    try:
        with urllib.request.urlopen(req, timeout=min(timeout, 15.0)) as resp:
            status = getattr(resp, "status", 200)
            ctype = str(resp.headers.get("Content-Type", "")).split(";")[0].strip().lower()
            data = resp.read()
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
        return {"ok": False, "url": url, "reason": f"network_error: {exc}"}

    if status < 200 or status >= 300:
        return {"ok": False, "url": url, "http_status": status, "reason": "non_2xx_response"}

    if not ctype.startswith("image/"):
        return {
            "ok": False,
            "url": url,
            "content_type": ctype,
            "reason": f"rejected_non_image_content_type ({ctype})",
        }

    ext = detect_image_ext(data[:512], ctype)
    if ext is None:
        return {"ok": False, "url": url, "content_type": ctype, "reason": "invalid_image_magic_bytes"}

    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:10]
    out_dir = (refs_dir / safe_slug).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / f"{safe_slug}_{digest}{ext}"
    dest.write_bytes(data)

    return {
        "ok": True,
        "url": url,
        "content_type": ctype,
        "size_bytes": len(data),
        "saved_path": str(dest),
        "next_step": "Inspect saved_path visually with read_file to record L:W:H ratio, pin count/pitch, and polarity before modeling.",
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="fetch_reference_images.py",
        description="Download and validate Track-A physical reference images (Content-Type: image/*) into project-local refs/.",
    )
    p.add_argument("--part", required=True, help="Part slug or reference name (e.g. 'to220_igbt', 'gbu2510', 'axial_fan_100mm').")
    p.add_argument("--url", action="append", required=True, help="Image URL to download (repeatable).")
    p.add_argument("--refs-dir", type=Path, default=DEFAULT_REFS_DIR, help=f"Project reference cache directory (default: {DEFAULT_REFS_DIR}).")
    p.add_argument("--timeout", type=float, default=15.0)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    results = [download_reference_image(u, args.part, refs_dir=args.refs_dir, timeout=args.timeout) for u in args.url]
    ok_count = sum(1 for r in results if r["ok"])
    payload = {
        "part": args.part,
        "refs_dir": str(args.refs_dir.resolve()),
        "requested": len(results),
        "downloaded": ok_count,
        "results": results,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if ok_count > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
