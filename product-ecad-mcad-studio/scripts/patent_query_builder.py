#!/usr/bin/env python3
"""Deterministic 3-Layer Patent CPC & Open-Licensed Sourcing Query Builder (v3.1.0).

Maps everyday mechanical and electronic products to verified Cooperative Patent Classification (CPC)
codes, patent search URLs (Google Patents, Espacenet, Lens.org, WIPO Patentscope), open-licensed visual
search endpoints (Wikimedia Commons), and strict licensing/compliance red-line checks (e.g., iFixit
CC-BY-NC-SA no-scraping rule & GrabCAD inbox_models rule). Uses Python stdlib only.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RECIPES = SKILL_ROOT / "assets" / "patent_cpc_recipes.json"


def load_recipes(path: Path = DEFAULT_RECIPES) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def score_recipe(recipe: Dict[str, Any], query: str) -> int:
    q = query.strip().lower()
    if not q:
        return 1
    tokens = [t for t in q.replace("-", " ").replace("_", " ").split() if t]
    hay = " ".join(
        [
            recipe.get("id", ""),
            recipe.get("name_en", ""),
            recipe.get("name_zh", ""),
            " ".join(recipe.get("cpc_codes") or []),
            " ".join(recipe.get("keywords_en") or []),
            " ".join(recipe.get("keywords_zh") or []),
            " ".join(recipe.get("key_internal_parts") or []),
            " ".join(recipe.get("open_cad_tags") or []),
        ]
    ).lower()
    score = 0
    if q == recipe.get("id", "").lower() or q in [c.lower() for c in recipe.get("cpc_codes") or []]:
        score += 100
    primary_title = f"{recipe.get('id', '')} {recipe.get('name_en', '')} {recipe.get('name_zh', '')}".lower()
    if q in primary_title:
        score += 35
    if q in hay:
        score += 40
    for tok in tokens:
        if tok in primary_title:
            score += 15
        if tok in hay:
            score += 10
    return score


def build_urls_for_recipe(recipe: Dict[str, Any], extra_terms: str = "") -> Dict[str, str]:
    primary_cpc = recipe["primary_cpc"]
    kw = " ".join((recipe.get("keywords_en") or [])[:3])
    if extra_terms.strip():
        kw = f"{kw} {extra_terms.strip()}"

    gp_q = f"({primary_cpc}) {kw}"
    esp_q = f'cpc="{primary_cpc}" AND ({kw})'
    lens_q = f"class_cpc.symbol:{primary_cpc} AND ({kw})"
    wipo_q = f"IC:{primary_cpc} AND ({kw})"
    commons_q = " ".join((recipe.get("open_cad_tags") or [])[:2]) or recipe["name_en"]

    return {
        "google_patents": f"https://patents.google.com/?q={urllib.parse.quote(gp_q)}",
        "espacenet": f"https://worldwide.espacenet.com/patent/search?q={urllib.parse.quote(esp_q)}",
        "lens_org": f"https://www.lens.org/lens/search/patent/list?q={urllib.parse.quote(lens_q)}",
        "wipo_patentscope": f"https://patentscope.wipo.int/search/en/result.jsf?query={urllib.parse.quote(wipo_q)}",
        "wikimedia_commons": f"https://commons.wikimedia.org/w/index.php?search={urllib.parse.quote(commons_q)}&ns6=1",
    }


def check_source_compliance(source_or_url: str, recipes_doc: Dict[str, Any]) -> Dict[str, Any]:
    s = source_or_url.strip().lower()
    if "ifixit" in s:
        return {
            "source": source_or_url,
            "allowed_for_automated_scrape": False,
            "allowed_for_mit_bundle": False,
            "license": "CC-BY-NC-SA-3.0",
            "verdict": "BLOCKED_RED_LINE",
            "reason": recipes_doc["compliance_red_lines"]["ifixit"]["rule"],
        }
    if "grabcad" in s:
        return {
            "source": source_or_url,
            "allowed_for_automated_scrape": False,
            "allowed_for_mit_bundle": False,
            "license": "GrabCAD Uploader Terms (Account-Gated)",
            "verdict": "MANUAL_INBOX_ONLY",
            "reason": recipes_doc["compliance_red_lines"]["grabcad"]["rule"],
        }
    if any(k in s for k in ("patents.google.com", "espacenet", "lens.org", "patentscope", "uspto.gov")):
        return {
            "source": source_or_url,
            "allowed_for_automated_scrape": True,
            "allowed_for_mit_bundle": True,
            "license": "Public Domain Patent Disclosure",
            "verdict": "ALLOWED_LAYER1_PATENT",
            "reason": recipes_doc["compliance_red_lines"]["patent_drawings"]["rule"],
        }
    if any(k in s for k in ("commons.wikimedia.org", "wikimedia", "openverse", "polyhaven", "ambientcg", "partreel")):
        return {
            "source": source_or_url,
            "allowed_for_automated_scrape": True,
            "allowed_for_mit_bundle": True,
            "license": "Verify per-asset CC0 / Public Domain / CC-BY / CC-BY-SA (reject NC/ND)",
            "verdict": "ALLOWED_LAYER2_OPEN",
            "reason": "Inspect per-asset license metadata and record author + source_url + license; reject NC/ND for MIT bundles.",
        }
    return {
        "source": source_or_url,
        "allowed_for_automated_scrape": False,
        "allowed_for_mit_bundle": False,
        "license": "unknown",
        "verdict": "MANUAL_LICENSE_REVIEW_REQUIRED",
        "reason": "Unrecognized source: confirm open license (CC0/PD/CC-BY/CC-BY-SA/MIT) before caching or bundling.",
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="patent_query_builder.py",
        description="Deterministic 3-layer CPC patent & open-licensed sourcing query builder and compliance checker.",
    )
    p.add_argument("--recipes", type=Path, default=DEFAULT_RECIPES, help="Path to patent_cpc_recipes.json")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List all 16 verified CPC sourcing recipes.")

    pq = sub.add_parser("query", help="Find matching CPC recipes and generate Layer-1/Layer-2 search URLs.")
    pq.add_argument("term", help="Product name, mechanism keyword, or CPC code (e.g. 'ratchet', '圆规', 'B43L9/04').")
    pq.add_argument("--extra", default="", help="Optional extra English patent query keywords.")
    pq.add_argument("--limit", type=int, default=3, help="Maximum matching recipes to return (default: 3).")

    pc = sub.add_parser("check-compliance", help="Check whether a source domain/URL is allowed or blocked by red lines.")
    pc.add_argument("source", help="URL or platform name (e.g. 'https://www.ifixit.com/...', 'patents.google.com').")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    doc = load_recipes(args.recipes)
    recipes = doc.get("recipes") or []

    if args.cmd == "list":
        out = {
            "schema_version": doc.get("schema_version"),
            "recipe_count": len(recipes),
            "recipes": [
                {
                    "id": r["id"],
                    "primary_cpc": r["primary_cpc"],
                    "cpc_codes": r["cpc_codes"],
                    "name_en": r["name_en"],
                    "name_zh": r["name_zh"],
                }
                for r in recipes
            ],
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "query":
        scored = [(score_recipe(r, args.term), r) for r in recipes]
        scored = [(sc, r) for sc, r in scored if sc > 0]
        scored.sort(key=lambda x: (-x[0], x[1]["id"]))
        matches = []
        for sc, r in scored[: max(1, args.limit)]:
            matches.append(
                {
                    "score": sc,
                    "id": r["id"],
                    "name_en": r["name_en"],
                    "name_zh": r["name_zh"],
                    "primary_cpc": r["primary_cpc"],
                    "cpc_codes": r["cpc_codes"],
                    "key_internal_parts": r["key_internal_parts"],
                    "mechanics_verify": r["mechanics_verify"],
                    "search_urls": build_urls_for_recipe(r, extra_terms=args.extra),
                }
            )
        out = {
            "query": args.term,
            "match_count": len(matches),
            "matches": matches,
            "compliance_reminder": "Use Layer-1 patent drawings & Layer-2 CC0/PD/CC-BY/CC-BY-SA assets; NEVER scrape iFixit (CC-BY-NC-SA).",
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0 if matches else 1

    if args.cmd == "check-compliance":
        res = check_source_compliance(args.source, doc)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["verdict"].startswith("ALLOWED") else 2

    return 1


if __name__ == "__main__":
    sys.exit(main())
