#!/usr/bin/env python3
"""Local persistent component knowledge base (KB) manager.

Stores normalized part.schema.json files under `--dir` (default: `./.part_kb`).
Supports CRUD, domain-isolated search, and BOM export (Markdown / CSV / JSON).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_KB_DIR = Path(".part_kb")
REQUIRED_PART_KEYS = {
    "schema_version",
    "part_id",
    "mpn",
    "name",
    "category",
    "part_domain",
    "bbox_local_mm",
    "model_3d",
    "provenance",
    "confidence",
}
VALID_DOMAINS = {"electronic", "electromechanical", "mechanical"}


def _parts_dir(kb_dir: Path) -> Path:
    return kb_dir / "parts"


def _index_path(kb_dir: Path) -> Path:
    return kb_dir / "index.json"


def _rebuild_index(kb_dir: Path) -> List[Dict[str, Any]]:
    pdir = _parts_dir(kb_dir)
    pdir.mkdir(parents=True, exist_ok=True)
    entries: List[Dict[str, Any]] = []
    for pfile in sorted(pdir.glob("*.json")):
        try:
            rec = json.loads(pfile.read_text(encoding="utf-8"))
        except Exception:
            continue
        entries.append(
            {
                "part_id": rec.get("part_id"),
                "mpn": rec.get("mpn"),
                "name": rec.get("name"),
                "category": rec.get("category"),
                "part_domain": rec.get("part_domain"),
                "package": rec.get("package"),
                "confidence": rec.get("confidence"),
                "proxy_3d": bool((rec.get("model_3d") or {}).get("proxy_3d", True)),
                "file": pfile.name,
            }
        )
    _index_path(kb_dir).write_text(json.dumps({"count": len(entries), "parts": entries}, ensure_ascii=False, indent=2), encoding="utf-8")
    return entries


def put_part(kb_dir: Path, record: Dict[str, Any]) -> Path:
    missing = sorted(REQUIRED_PART_KEYS - set(record.keys()))
    if missing:
        raise ValueError(f"Part record missing required keys: {missing}. Normalize with scripts/normalize_part.py first.")
    domain = record.get("part_domain")
    if domain not in VALID_DOMAINS:
        raise ValueError(f"Invalid part_domain '{domain}'. Must be one of {sorted(VALID_DOMAINS)}.")
    part_id = str(record["part_id"]).strip()
    if not part_id or "/" in part_id or "\\" in part_id or ".." in part_id:
        raise ValueError(f"Unsafe or empty part_id: '{part_id}'")

    pdir = _parts_dir(kb_dir)
    pdir.mkdir(parents=True, exist_ok=True)
    dest = pdir / f"{part_id}.json"
    dest.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    _rebuild_index(kb_dir)
    return dest


def get_part(kb_dir: Path, part_id: str) -> Optional[Dict[str, Any]]:
    path = _parts_dir(kb_dir) / f"{part_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def list_parts(
    kb_dir: Path,
    domain: Optional[str] = None,
    category: Optional[str] = None,
    confidence: Optional[str] = None,
) -> List[Dict[str, Any]]:
    pdir = _parts_dir(kb_dir)
    if not pdir.exists():
        return []
    out: List[Dict[str, Any]] = []
    for pfile in sorted(pdir.glob("*.json")):
        rec = json.loads(pfile.read_text(encoding="utf-8"))
        if domain and rec.get("part_domain") != domain:
            continue
        if category and str(rec.get("category", "")).lower() != category.lower():
            continue
        if confidence and rec.get("confidence") != confidence:
            continue
        out.append(rec)
    return out


def search_parts(kb_dir: Path, query: str, domain: Optional[str] = None) -> List[Dict[str, Any]]:
    q = query.strip().lower()
    matches = []
    for rec in list_parts(kb_dir, domain=domain):
        blob = " ".join(
            [
                str(rec.get("part_id", "")),
                str(rec.get("mpn", "")),
                str(rec.get("name", "")),
                str(rec.get("category", "")),
                str(rec.get("package", "")),
                " ".join(str(t) for t in (rec.get("tags") or [])),
            ]
        ).lower()
        if q in blob:
            matches.append(rec)
    return matches


def delete_part(kb_dir: Path, part_id: str) -> bool:
    path = _parts_dir(kb_dir) / f"{part_id}.json"
    if not path.exists():
        return False
    path.unlink()
    _rebuild_index(kb_dir)
    return True


def format_bom(records: List[Dict[str, Any]], fmt: str) -> str:
    if fmt == "json":
        return json.dumps(records, ensure_ascii=False, indent=2)

    headers = [
        "part_id",
        "mpn",
        "name",
        "part_domain",
        "package",
        "bbox_mm",
        "confidence",
        "proxy_3d",
        "source_urls",
        "attribution",
    ]
    rows = []
    for r in records:
        b = r.get("bbox_local_mm") or {}
        bbox_str = f"{b.get('x')}x{b.get('y')}x{b.get('z')}"
        urls = "; ".join((r.get("provenance") or {}).get("source_urls") or [])
        m3d = r.get("model_3d") or {}
        rows.append(
            [
                str(r.get("part_id", "")),
                str(r.get("mpn", "")),
                str(r.get("name", "")),
                str(r.get("part_domain", "")),
                str(r.get("package", "")),
                bbox_str,
                str(r.get("confidence", "")),
                "true" if m3d.get("proxy_3d", True) else "false",
                urls or "UNVERIFIED",
                str(m3d.get("attribution") or ""),
            ]
        )

    if fmt == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(headers)
        writer.writerows(rows)
        return buf.getvalue()

    # Markdown table
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in rows:
        safe = [cell.replace("|", "\\|") for cell in row]
        lines.append("| " + " | ".join(safe) + " |")
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kb_store.py",
        description="Read/write local component knowledge base (.part_kb/ by default) with domain isolation and BOM export.",
    )
    parser.add_argument(
        "--dir",
        type=Path,
        default=DEFAULT_KB_DIR,
        help=f"KB root directory (default: {DEFAULT_KB_DIR})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_put = sub.add_parser("put", help="Store a normalized part JSON file into the local KB.")
    p_put.add_argument("part_json", type=Path, help="Path to normalized part JSON.")

    p_get = sub.add_parser("get", help="Retrieve a stored part by part_id.")
    p_get.add_argument("part_id", help="Exact part_id slug.")

    p_list = sub.add_parser("list", help="List parts in the local KB with optional filters.")
    p_list.add_argument("--domain", choices=sorted(VALID_DOMAINS), default=None)
    p_list.add_argument("--category", default=None)
    p_list.add_argument("--confidence", default=None)

    p_search = sub.add_parser("search", help="Keyword search within the local KB.")
    p_search.add_argument("query", help="Search substring.")
    p_search.add_argument("--domain", choices=sorted(VALID_DOMAINS), default=None)

    p_del = sub.add_parser("delete", help="Remove a part from the local KB.")
    p_del.add_argument("part_id", help="Exact part_id slug.")

    p_bom = sub.add_parser("export-bom", help="Export KB parts as a traceable BOM (Markdown, CSV, or JSON).")
    p_bom.add_argument("--format", choices=["md", "csv", "json"], default="md")
    p_bom.add_argument("--domain", choices=sorted(VALID_DOMAINS), default=None)
    p_bom.add_argument("--output", type=Path, default=None)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "put":
            rec = json.loads(args.part_json.read_text(encoding="utf-8"))
            saved = put_part(args.dir, rec)
            print(json.dumps({"status": "saved", "part_id": rec["part_id"], "path": str(saved.resolve())}, indent=2))
            return 0

        if args.command == "get":
            rec = get_part(args.dir, args.part_id)
            if rec is None:
                print(json.dumps({"status": "not_found", "part_id": args.part_id}), file=sys.stderr)
                return 1
            print(json.dumps(rec, ensure_ascii=False, indent=2))
            return 0

        if args.command == "list":
            recs = list_parts(args.dir, domain=args.domain, category=args.category, confidence=args.confidence)
            print(json.dumps({"count": len(recs), "parts": recs}, ensure_ascii=False, indent=2))
            return 0

        if args.command == "search":
            recs = search_parts(args.dir, args.query, domain=args.domain)
            print(json.dumps({"query": args.query, "count": len(recs), "parts": recs}, ensure_ascii=False, indent=2))
            return 0

        if args.command == "delete":
            ok = delete_part(args.dir, args.part_id)
            print(json.dumps({"status": "deleted" if ok else "not_found", "part_id": args.part_id}))
            return 0 if ok else 1

        if args.command == "export-bom":
            recs = list_parts(args.dir, domain=args.domain)
            rendered = format_bom(recs, args.format)
            if args.output is not None:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(rendered, encoding="utf-8")
            print(rendered)
            return 0

    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
