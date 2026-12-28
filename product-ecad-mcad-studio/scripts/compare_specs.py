#!/usr/bin/env python3
"""Grounded consumer-electronics specification lookup & Markdown comparison CLI.

Pure Python 3.9+ stdlib (zero external dependencies).
Adapts zyovo-0829/GadgetGuide_AI- (MIT) structured product-comparison & provenance-labeling
methodology directly onto bundled assets/electronics_kb/consumer_gadgets_kb.json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_KB = SKILL_ROOT / "assets" / "electronics_kb" / "consumer_gadgets_kb.json"
DOMAIN_CARDS_DIR = SKILL_ROOT / "assets" / "domain_cards"

COMPARE_FIELDS = [
    ("Year", "year"),
    ("Dimensions (mm)", "dimensions_mm"),
    ("Weight (g)", "weight_g"),
    ("CMF / Enclosure", "cmf"),
    ("Display", "display"),
    ("SoC / Compute", "soc"),
    ("Camera / Optics", "camera_system"),
    ("Ports / I/O", "ports_io"),
    ("Battery / Charging", "battery_charging"),
    ("Wireless / RF", "wireless"),
    ("Thermal Architecture", "thermal_architecture"),
    ("Acoustics", "acoustics"),
    ("Controls & Sensors", "controls_sensors"),
    ("Ingress Protection", "ingress_protection"),
]


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", text.lower())


def load_kb(kb_path: Path = DEFAULT_KB) -> Dict[str, Any]:
    return json.loads(kb_path.read_text(encoding="utf-8"))


def find_product(kb: Dict[str, Any], query: str) -> Optional[Dict[str, Any]]:
    qn = _norm(query)
    if not qn:
        return None
    products = kb.get("products") or []
    # 1. Exact normalized match on id, name, or alias
    for p in products:
        cands = [p.get("id", ""), p.get("name", "")] + list(p.get("aliases") or [])
        if any(_norm(c) == qn for c in cands):
            return p
    # 2. Substring match scored by tightness
    best = None
    best_score = 10**9
    for p in products:
        cands = [p.get("id", ""), p.get("name", "")] + list(p.get("aliases") or [])
        for c in cands:
            cn = _norm(c)
            if qn in cn or cn in qn:
                score = abs(len(cn) - len(qn))
                if score < best_score:
                    best_score = score
                    best = p
    return best


def _fmt_val(val: Any) -> str:
    if isinstance(val, dict):
        return " × ".join(f"{k}:{v}" for k, v in val.items())
    if isinstance(val, list):
        return ", ".join(str(x) for x in val)
    return str(val)


def render_comparison_markdown(prod_a: Dict[str, Any], prod_b: Dict[str, Any], source_repo: str) -> str:
    lines = [
        f"### Hardware Specification Comparison: `{prod_a['name']}` vs `{prod_b['name']}`",
        f"> Provenance: Verified local KB (`{source_repo}`, MIT License)",
        "",
        f"| Dimension | {prod_a['name']} | {prod_b['name']} |",
        "|---|---|---|",
    ]
    for label, key in COMPARE_FIELDS:
        va = _fmt_val(prod_a.get(key, "N/A")).replace("|", "/")
        vb = _fmt_val(prod_b.get(key, "N/A")).replace("|", "/")
        lines.append(f"| **{label}** | {va} | {vb} |")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="compare_specs.py",
        description="Query and compare verified consumer-electronics hardware specs from the bundled KB (zero fabrication).",
    )
    p.add_argument("--kb", type=Path, default=DEFAULT_KB, help="Path to consumer_gadgets_kb.json.")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List all verified products in the electronics KB and available domain cards.")

    p_lk = sub.add_parser("lookup", help="Look up a single electronic product by name or alias.")
    p_lk.add_argument("query", help="Product name or alias (e.g. 'iPhone 16 Pro', 'MacBook Air M4').")

    p_cmp = sub.add_parser("compare", help="Compare two electronic products side-by-side in Markdown or JSON.")
    p_cmp.add_argument("product_a", help="First product name or alias.")
    p_cmp.add_argument("product_b", help="Second product name or alias.")
    p_cmp.add_argument("--format", choices=["markdown", "json"], default="markdown")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    kb = load_kb(args.kb)

    if args.cmd == "list":
        cards = sorted(p.stem for p in DOMAIN_CARDS_DIR.glob("*.json")) if DOMAIN_CARDS_DIR.is_dir() else []
        out = {
            "source_repository": kb.get("source_repository"),
            "source_license": kb.get("source_license"),
            "product_count": len(kb.get("products") or []),
            "products": [{"id": x["id"], "name": x["name"], "category": x["category"], "year": x["year"]} for x in kb.get("products") or []],
            "domain_cards": cards,
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "lookup":
        prod = find_product(kb, args.query)
        if prod is None:
            print(json.dumps({
                "ok": False,
                "status": "unverified_not_in_kb",
                "query": args.query,
                "note": "Product not found in local verified KB. Do NOT fabricate specs; search official datasheets or explicitly mark preliminary estimates.",
            }, ensure_ascii=False, indent=2))
            return 1
        print(json.dumps({"ok": True, "status": "verified_kb", "source_repository": kb.get("source_repository"), "product": prod}, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "compare":
        pa = find_product(kb, args.product_a)
        pb = find_product(kb, args.product_b)
        missing = []
        if pa is None:
            missing.append(args.product_a)
        if pb is None:
            missing.append(args.product_b)
        if missing:
            print(json.dumps({
                "ok": False,
                "status": "unverified_not_in_kb",
                "missing_products": missing,
                "note": "One or more products are absent from the verified KB. Do not fabricate comparison rows.",
            }, ensure_ascii=False, indent=2))
            return 1
        if args.format == "json":
            print(json.dumps({"ok": True, "status": "verified_kb", "product_a": pa, "product_b": pb}, ensure_ascii=False, indent=2))
        else:
            print(render_comparison_markdown(pa, pb, str(kb.get("source_repository", ""))))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
