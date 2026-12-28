#!/usr/bin/env python3
"""Fetch CC0 PBR texture sets from ambientCG v3 and Poly Haven (stdlib only).

Saves extracted Color / Normal(GL) / Roughness / Metalness maps into
project-local `.ecad_assets/materials/` (never inside the Skill package).
Credits: "Powered by ambientCG / Poly Haven (CC0 1.0)".
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

USER_AGENT = "product-ecad-mcad-studio/1.5 (+https://agentskills.io)"
AMBIENTCG_V3_URL = "https://ambientcg.com/api/v3/assets"
POLYHAVEN_ASSETS_URL = "https://api.polyhaven.com/assets?type=textures"
POLYHAVEN_HDRIS_URL = "https://api.polyhaven.com/assets?type=hdris"
POLYHAVEN_FILES_URL = "https://api.polyhaven.com/files/{asset_id}"
DEFAULT_CACHE_DIR = Path(".ecad_assets") / "materials"
DEFAULT_HDRI_DIR = Path(".ecad_assets") / "hdris"


def _http_get(url: str, timeout: float = 15.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json, */*"})
    with urllib.request.urlopen(req, timeout=min(timeout, 25.0)) as resp:
        return resp.read()


def _classify_maps(directory: Path) -> Dict[str, str]:
    maps: Dict[str, str] = {}
    for p in sorted(directory.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".jpg", ".jpeg", ".png", ".exr"):
            continue
        low = p.name.lower()
        if "_color" in low or "_diff_" in low or "_col_" in low or "albedo" in low:
            maps.setdefault("color", str(p.resolve()))
        elif "normalgl" in low or "nor_gl" in low:
            maps["normal_gl"] = str(p.resolve())
        elif "normaldx" in low or "nor_dx" in low:
            maps.setdefault("normal_dx", str(p.resolve()))
        elif "_rough" in low or "roughness" in low:
            maps.setdefault("roughness", str(p.resolve()))
        elif "metalness" in low or "_metal_" in low or "_metallic" in low:
            maps.setdefault("metalness", str(p.resolve()))
        elif "ambientocclusion" in low or "_ao_" in low:
            maps.setdefault("ao", str(p.resolve()))
        elif "displacement" in low or "_disp_" in low:
            maps.setdefault("displacement", str(p.resolve()))
    return maps


def search_ambientcg(query: str, limit: int = 5, timeout: float = 15.0) -> List[Dict[str, Any]]:
    qs = urllib.parse.urlencode({"type": "material", "q": query, "limit": limit, "include": "downloads,maps"})
    data = json.loads(_http_get(f"{AMBIENTCG_V3_URL}?{qs}", timeout=timeout).decode("utf-8"))
    out = []
    for asset in data.get("assets") or []:
        dls = [d for d in (asset.get("downloads") or []) if str(d.get("extension", "")).lower() == "zip"]
        out.append(
            {
                "source": "ambientcg",
                "asset_id": asset.get("id"),
                "maps_available": asset.get("maps") or [],
                "downloads": dls,
                "license": "CC0-1.0",
                "attribution": "Powered by ambientCG (CC0 1.0)",
            }
        )
    return out


def download_ambientcg(
    query_or_id: str,
    resolution: str = "1K-JPG",
    cache_dir: Path = DEFAULT_CACHE_DIR,
    timeout: float = 25.0,
) -> Dict[str, Any]:
    hits = search_ambientcg(query_or_id, limit=5, timeout=min(timeout, 15.0))
    if not hits:
        return {"ok": False, "source": "ambientcg", "reason": f"no_material_found_for:{query_or_id}"}

    # Prefer exact asset_id match if given, else first match with a zip download
    chosen = next((h for h in hits if str(h["asset_id"]).lower() == query_or_id.lower()), hits[0])
    aid = str(chosen["asset_id"])
    dls = chosen["downloads"]
    dl = next((d for d in dls if str(d.get("attributes", "")).upper() == resolution.upper()), None)
    if dl is None:
        dl = next((d for d in dls if "1K" in str(d.get("attributes", "")).upper()), dls[0] if dls else None)
    if dl is None or not dl.get("url"):
        return {"ok": False, "source": "ambientcg", "asset_id": aid, "reason": "no_zip_download_available"}

    out_dir = (cache_dir / "ambientcg" / f"{aid}_{dl['attributes']}").resolve()
    existing_maps = _classify_maps(out_dir) if out_dir.is_dir() else {}
    if existing_maps.get("color"):
        return {
            "ok": True,
            "status": "cache_hit",
            "source": "ambientcg",
            "asset_id": aid,
            "resolution": dl["attributes"],
            "directory": str(out_dir),
            "maps": existing_maps,
            "license": "CC0-1.0",
            "attribution": "Powered by ambientCG (CC0 1.0)",
        }

    zip_bytes = _http_get(dl["url"], timeout=timeout)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"{aid}.zip"
    zip_path.write_bytes(zip_bytes)
    if not zipfile.is_zipfile(zip_path):
        zip_path.unlink(missing_ok=True)
        return {"ok": False, "source": "ambientcg", "asset_id": aid, "reason": "downloaded_file_not_valid_zip"}

    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            target = (out_dir / member.filename).resolve()
            if str(target).startswith(str(out_dir)):
                zf.extract(member, out_dir)
    zip_path.unlink(missing_ok=True)

    maps = _classify_maps(out_dir)
    return {
        "ok": bool(maps),
        "status": "downloaded_and_extracted",
        "source": "ambientcg",
        "asset_id": aid,
        "resolution": dl["attributes"],
        "download_url": dl["url"],
        "directory": str(out_dir),
        "maps": maps,
        "license": "CC0-1.0",
        "attribution": "Powered by ambientCG (CC0 1.0)",
    }


def search_polyhaven(query: str, limit: int = 5, timeout: float = 15.0) -> List[Dict[str, Any]]:
    catalog = json.loads(_http_get(POLYHAVEN_ASSETS_URL, timeout=timeout).decode("utf-8"))
    tokens = [t.lower() for t in query.strip().split() if t]
    scored = []
    for aid, info in (catalog.items() if isinstance(catalog, dict) else []):
        blob = " ".join([aid, str(info.get("name", "")), " ".join(info.get("tags") or []), " ".join(info.get("categories") or [])]).lower()
        hits = sum(1 for tok in tokens if tok in blob)
        if hits > 0:
            scored.append((hits, aid, info))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [
        {
            "source": "polyhaven",
            "asset_id": aid,
            "name": info.get("name", aid),
            "tags": info.get("tags") or [],
            "license": "CC0-1.0",
            "attribution": "Powered by Poly Haven (CC0 1.0)",
        }
        for _, aid, info in scored[: max(1, limit)]
    ]


def download_polyhaven(
    query_or_id: str,
    resolution: str = "1k",
    cache_dir: Path = DEFAULT_CACHE_DIR,
    timeout: float = 20.0,
) -> Dict[str, Any]:
    # Try direct asset_id lookup first; fall back to search
    aid = query_or_id.strip()
    files_doc = None
    try:
        files_doc = json.loads(_http_get(POLYHAVEN_FILES_URL.format(asset_id=urllib.parse.quote(aid)), timeout=timeout).decode("utf-8"))
    except Exception:
        hits = search_polyhaven(query_or_id, limit=3, timeout=timeout)
        if not hits:
            return {"ok": False, "source": "polyhaven", "reason": f"no_texture_found_for:{query_or_id}"}
        aid = str(hits[0]["asset_id"])
        files_doc = json.loads(_http_get(POLYHAVEN_FILES_URL.format(asset_id=urllib.parse.quote(aid)), timeout=timeout).decode("utf-8"))

    out_dir = (cache_dir / "polyhaven" / f"{aid}_{resolution}").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    map_key_aliases = {
        "color": ("Diffuse", "col", "albedo"),
        "normal_gl": ("nor_gl", "Normal"),
        "roughness": ("Rough", "rough"),
        "metalness": ("Metal", "metal"),
        "ao": ("AO", "ao"),
    }
    saved: Dict[str, str] = {}
    for canonical, aliases in map_key_aliases.items():
        node = next((files_doc[k] for k in aliases if isinstance(files_doc, dict) and k in files_doc), None)
        if not isinstance(node, dict):
            continue
        res_node = node.get(resolution) or node.get("1k") or node.get("2k")
        if not isinstance(res_node, dict):
            continue
        fmt_node = res_node.get("jpg") or res_node.get("png")
        if not isinstance(fmt_node, dict) or not fmt_node.get("url"):
            continue
        url = fmt_node["url"]
        fname = Path(urllib.parse.urlparse(url).path).name or f"{aid}_{canonical}.jpg"
        dest = out_dir / fname
        if not dest.exists():
            dest.write_bytes(_http_get(url, timeout=timeout))
        saved[canonical] = str(dest.resolve())

    return {
        "ok": bool(saved),
        "status": "downloaded_and_cached",
        "source": "polyhaven",
        "asset_id": aid,
        "resolution": resolution,
        "directory": str(out_dir),
        "maps": saved,
        "license": "CC0-1.0",
        "attribution": "Powered by Poly Haven (CC0 1.0)",
    }


def search_polyhaven_hdri(query: str, limit: int = 5, timeout: float = 15.0) -> List[Dict[str, Any]]:
    catalog = json.loads(_http_get(POLYHAVEN_HDRIS_URL, timeout=timeout).decode("utf-8"))
    tokens = [t.lower() for t in query.strip().split() if t]
    scored = []
    for aid, info in (catalog.items() if isinstance(catalog, dict) else []):
        blob = " ".join([aid, str(info.get("name", "")), " ".join(info.get("tags") or []), " ".join(info.get("categories") or [])]).lower()
        hits = sum(1 for tok in tokens if tok in blob) if tokens else 1
        if hits > 0:
            scored.append((hits, aid, info))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [
        {
            "source": "polyhaven",
            "type": "hdri",
            "asset_id": aid,
            "name": info.get("name", aid),
            "tags": info.get("tags") or [],
            "categories": info.get("categories") or [],
            "license": "CC0-1.0",
            "attribution": "Powered by Poly Haven (CC0 1.0)",
        }
        for _, aid, info in scored[: max(1, limit)]
    ]


def download_polyhaven_hdri(
    query_or_id: str,
    resolution: str = "1k",
    cache_dir: Path = DEFAULT_HDRI_DIR,
    timeout: float = 25.0,
) -> Dict[str, Any]:
    aid = query_or_id.strip()
    files_doc = None
    try:
        files_doc = json.loads(_http_get(POLYHAVEN_FILES_URL.format(asset_id=urllib.parse.quote(aid)), timeout=timeout).decode("utf-8"))
    except Exception:
        hits = search_polyhaven_hdri(query_or_id, limit=5, timeout=timeout)
        if not hits:
            return {"ok": False, "type": "hdri", "source": "polyhaven", "reason": f"no_hdri_found_for:{query_or_id}"}
        aid = str(hits[0]["asset_id"])
        files_doc = json.loads(_http_get(POLYHAVEN_FILES_URL.format(asset_id=urllib.parse.quote(aid)), timeout=timeout).decode("utf-8"))

    hdri_node = (files_doc or {}).get("hdri") if isinstance(files_doc, dict) else None
    if not isinstance(hdri_node, dict):
        return {"ok": False, "type": "hdri", "source": "polyhaven", "asset_id": aid, "reason": "no_hdri_payload"}
    res_node = hdri_node.get(resolution) or hdri_node.get("1k") or hdri_node.get("2k")
    if not isinstance(res_node, dict):
        return {"ok": False, "type": "hdri", "source": "polyhaven", "asset_id": aid, "reason": f"resolution_unavailable:{resolution}"}
    fmt_key = "exr" if isinstance(res_node.get("exr"), dict) and res_node["exr"].get("url") else "hdr"
    fmt_node = res_node.get(fmt_key)
    if not isinstance(fmt_node, dict) or not fmt_node.get("url"):
        return {"ok": False, "type": "hdri", "source": "polyhaven", "asset_id": aid, "reason": "no_exr_or_hdr_url"}

    url = str(fmt_node["url"])
    out_dir = (cache_dir / "polyhaven").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    fname = Path(urllib.parse.urlparse(url).path).name or f"{aid}_{resolution}.{fmt_key}"
    dest = out_dir / fname
    status = "cache_hit"
    if not dest.exists() or dest.stat().st_size < 1024:
        raw = _http_get(url, timeout=timeout)
        # Validate EXR (\x76\x2f\x31\x01) or Radiance HDR (#?RADIANCE / #?RGBE) magic bytes
        valid_magic = raw.startswith(b"\x76\x2f\x31\x01") or raw.startswith(b"#?RADIANCE") or raw.startswith(b"#?RGBE")
        if not valid_magic:
            return {"ok": False, "type": "hdri", "source": "polyhaven", "asset_id": aid, "reason": "invalid_hdri_magic_header"}
        dest.write_bytes(raw)
        status = "downloaded_and_cached"

    return {
        "ok": True,
        "status": status,
        "type": "hdri",
        "source": "polyhaven",
        "asset_id": aid,
        "resolution": resolution,
        "format": fmt_key,
        "path": str(dest.resolve()),
        "size_bytes": dest.stat().st_size,
        "license": "CC0-1.0",
        "attribution": "Powered by Poly Haven (CC0 1.0)",
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="fetch_pbr_material.py",
        description="Search and download CC0 PBR texture sets (ambientCG v3 / Poly Haven) or studio HDRIs (Poly Haven) into .ecad_assets/.",
    )
    p.add_argument("--source", choices=["ambientcg", "polyhaven", "auto"], default="ambientcg")
    p.add_argument("--type", dest="asset_type", choices=["material", "hdri"], default="material", help="Asset type: 'material' PBR maps or 'hdri' studio environment (Poly Haven CC0).")
    p.add_argument("--cache-dir", type=Path, default=None, help="Cache dir (default: .ecad_assets/materials or .ecad_assets/hdris).")
    sub = p.add_subparsers(dest="command", required=True)

    ps = sub.add_parser("search", help="Search available CC0 PBR materials or studio HDRIs.")
    ps.add_argument("query")
    ps.add_argument("--limit", type=int, default=5)

    pd = sub.add_parser("download", help="Download and cache a CC0 PBR texture pack or studio HDRI.")
    pd.add_argument("query_or_id", help="Search keyword or exact asset ID (e.g. 'Metal032', 'brushed metal', 'studio_small_09').")
    pd.add_argument("--resolution", default=None, help="Resolution tag (ambientCG: '1K-JPG'/'2K-JPG'; Poly Haven: '1k'/'2k').")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    cache_dir = args.cache_dir or (DEFAULT_HDRI_DIR if args.asset_type == "hdri" else DEFAULT_CACHE_DIR)
    try:
        if args.asset_type == "hdri":
            if args.command == "search":
                res = search_polyhaven_hdri(args.query, limit=args.limit)
                print(json.dumps({"source": "polyhaven", "type": "hdri", "results": res}, ensure_ascii=False, indent=2))
                return 0
            if args.command == "download":
                res = download_polyhaven_hdri(args.query_or_id, resolution=args.resolution or "1k", cache_dir=cache_dir)
                print(json.dumps(res, ensure_ascii=False, indent=2))
                return 0 if res.get("ok") else 1

        if args.command == "search":
            if args.source == "polyhaven":
                res = search_polyhaven(args.query, limit=args.limit)
            elif args.source == "ambientcg":
                res = search_ambientcg(args.query, limit=args.limit)
            else:
                try:
                    res = search_ambientcg(args.query, limit=args.limit)
                except Exception:
                    res = []
                if not res:
                    res = search_polyhaven(args.query, limit=args.limit)
            print(json.dumps({"source": args.source, "results": res}, ensure_ascii=False, indent=2))
            return 0
        if args.command == "download":
            if args.source == "ambientcg":
                res = download_ambientcg(args.query_or_id, resolution=args.resolution or "1K-JPG", cache_dir=cache_dir)
            elif args.source == "polyhaven":
                res = download_polyhaven(args.query_or_id, resolution=args.resolution or "1k", cache_dir=cache_dir)
            else:
                try:
                    res = download_ambientcg(args.query_or_id, resolution=args.resolution or "1K-JPG", cache_dir=cache_dir)
                except Exception as exc:
                    res = {"ok": False, "source": "ambientcg", "error": str(exc)}
                if not res.get("ok"):
                    fb = download_polyhaven(args.query_or_id, resolution="1k", cache_dir=cache_dir)
                    fb["fallback_from"] = {"source": "ambientcg", "reason": res.get("reason") or res.get("error")}
                    res = fb
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res.get("ok") else 1
    except Exception as exc:
        print(json.dumps({"ok": False, "source": args.source, "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
