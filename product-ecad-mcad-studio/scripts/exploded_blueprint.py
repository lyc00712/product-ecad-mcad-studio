#!/usr/bin/env python3
"""Universal Product Complex Exploded-View Blueprint & Audit CLI (v4.0.0).

Pure Python 3.9+ stdlib — zero third-party dependencies.
Queries `assets/universal_product_exploded_architectures.json` (24+ mass-market product
categories & 3 Master Commercial Exploded-View Studio Styles) and audits any assembly
JSON against mandatory complexity & layering gates (>=6 strata, >=40 parts, interior ribs,
stamped midframe/skeleton, fasteners/seals, PCB or gear train, FPC/harness/linkages).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

KB_PATH = Path(__file__).resolve().parent.parent / "assets" / "universal_product_exploded_architectures.json"


def load_kb(kb_path: Path = KB_PATH) -> Dict[str, Any]:
    if not kb_path.is_file():
        raise FileNotFoundError(f"Missing exploded architectures KB: {kb_path}")
    return json.loads(kb_path.read_text(encoding="utf-8"))


def cmd_list(kb: Dict[str, Any]) -> Dict[str, Any]:
    archetypes = kb.get("archetypes") or {}
    rows = []
    for aid, info in sorted(archetypes.items()):
        strata = info.get("strata") or []
        parts = sum(len(s.get("parts") or []) for s in strata)
        rows.append({
            "id": aid,
            "category": info.get("category", ""),
            "style": info.get("recommended_style", ""),
            "strata_count": len(strata),
            "listed_parts": parts,
            "estimated_part_count": info.get("estimated_part_count", parts),
            "envelope_mm": info.get("typical_envelope_mm"),
        })
    return {
        "schema_version": kb.get("schema_version"),
        "master_styles": sorted((kb.get("master_styles") or {}).keys()),
        "total_archetypes": len(rows),
        "archetypes": rows,
    }


def cmd_lookup(kb: Dict[str, Any], query: str) -> Dict[str, Any]:
    q = query.strip().lower()
    hits = []
    for aid, info in (kb.get("archetypes") or {}).items():
        hay = " ".join([
            aid,
            str(info.get("category", "")),
            " ".join(info.get("aliases") or []),
            " ".join(s.get("layer_name", "") for s in (info.get("strata") or [])),
        ]).lower()
        if q in hay:
            hits.append({"id": aid, **info})
    return {"query": query, "match_count": len(hits), "matches": hits}


def cmd_plan(kb: Dict[str, Any], archetype_id: str, style_override: Optional[str] = None) -> Dict[str, Any]:
    archetypes = kb.get("archetypes") or {}
    if archetype_id not in archetypes:
        raise KeyError(f"Unknown archetype_id '{archetype_id}'. Run `list` to see valid IDs.")
    info = archetypes[archetype_id]
    style_id = style_override or info.get("recommended_style", "surgical_pure_white")
    styles = kb.get("master_styles") or {}
    if style_id not in styles:
        raise KeyError(f"Unknown style '{style_id}'. Valid: {sorted(styles.keys())}")
    return {
        "archetype_id": archetype_id,
        "category": info.get("category"),
        "typical_envelope_mm": info.get("typical_envelope_mm"),
        "style_id": style_id,
        "style_spec": styles[style_id],
        "compression_mode": "tight_editorial",
        "show_trace_lines": False,
        "primary_axes": info.get("primary_axes"),
        "realism_features": info.get("realism_features"),
        "mandatory_gates": kb.get("mandatory_complexity_gates"),
        "strata": info.get("strata"),
    }


def cmd_audit(kb: Dict[str, Any], assembly: Dict[str, Any]) -> Dict[str, Any]:
    gates = kb.get("mandatory_complexity_gates") or {}
    min_strata = int(gates.get("min_strata", 6))
    min_parts = int(gates.get("min_parts_hero", 40))
    req_feats = list(gates.get("required_realism_features") or [])

    strata_count = int(assembly.get("strata_count", len(assembly.get("strata") or [])))
    part_count = int(assembly.get("part_count", len(assembly.get("parts") or [])))
    present_feats = set(assembly.get("realism_features") or [])
    overlap_count = int(assembly.get("overlap_count", 0))
    bare_box_count = int(assembly.get("visible_bare_box_count", 0))
    style = str(assembly.get("style", ""))
    valid_styles = set((kb.get("master_styles") or {}).keys())

    missing_feats = [f for f in req_feats if f not in present_feats]
    checks = {
        "strata_count_ge_min": strata_count >= min_strata,
        "part_count_ge_min": part_count >= min_parts,
        "realism_features_complete": len(missing_feats) == 0,
        "zero_3d_overlap": overlap_count == 0,
        "zero_visible_bare_boxes": bare_box_count == 0,
        "valid_master_style": (not style) or (style in valid_styles),
    }
    return {
        "ok": all(checks.values()),
        "metrics": {
            "strata_count": strata_count,
            "part_count": part_count,
            "overlap_count": overlap_count,
            "visible_bare_box_count": bare_box_count,
            "missing_realism_features": missing_feats,
            "style": style,
        },
        "checks": checks,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Universal Product Complex Exploded-View Blueprint & Audit CLI (v4.0.0).")
    p.add_argument("--kb", default=str(KB_PATH), help="Path to universal_product_exploded_architectures.json")
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("list", help="List all product archetypes and master exploded-view styles.")

    sp_lk = sub.add_parser("lookup", help="Fuzzy-search product archetypes by keyword.")
    sp_lk.add_argument("query", help="Keyword (e.g., camera, drill, car, watch, espresso)")

    sp_pl = sub.add_parser("plan", help="Emit complete multi-strata explosion plan for an archetype.")
    sp_pl.add_argument("archetype_id", help="Exact archetype ID from `list`")
    sp_pl.add_argument("--style", choices=["warm_editorial_gradient", "surgical_pure_white", "white_ghost_radial"], default=None)

    sp_au = sub.add_parser("audit", help="Audit an assembly JSON against v4.0 complexity & realism gates.")
    sp_au.add_argument("assembly_json", help="Path to assembly JSON file")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 0
    kb = load_kb(Path(args.kb))
    if args.cmd == "list":
        print(json.dumps(cmd_list(kb), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "lookup":
        print(json.dumps(cmd_lookup(kb, args.query), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "plan":
        print(json.dumps(cmd_plan(kb, args.archetype_id, args.style), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "audit":
        doc = json.loads(Path(args.assembly_json).read_text(encoding="utf-8"))
        res = cmd_audit(kb, doc)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
