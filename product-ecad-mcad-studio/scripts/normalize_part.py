#!/usr/bin/env python3
"""Normalize multi-source component metadata into assets/part.schema.json.

Handles:
- Unit conversion to canonical mm (supports mm, cm, m, mil, in, and strings like '15.9mm' / '0.0159m')
- Optional target-unit export projection (e.g. m for Blender/CodeToCAD/SOLIDWORKS, cm for Fusion/Maya)
- Provenance verification & anti-hallucination confidence gate
- PartReel CC-BY-4.0 attribution and automatic proxy_3d marking
- part_domain isolation (electronic / electromechanical / mechanical)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

UNIT_TO_MM = {
    "mm": 1.0,
    "cm": 10.0,
    "m": 1000.0,
    "mil": 0.0254,
    "in": 25.4,
    "inch": 25.4,
}

VALID_DOMAINS = {"electronic", "electromechanical", "mechanical"}
VERIFIED_REGISTRIES = {
    "partreel",
    "ecadlib",
    "circuit_agent",
    "kicad_official",
    "kicad_gitlab",
    "lcsc_easyeda",
    "ultralibrarian",
    "traceparts",
}
DIM_STRING_RE = re.compile(r"^\s*([+-]?\d+(?:\.\d+)?)\s*(mm|cm|m|mil|inch|in)?\s*$", re.IGNORECASE)


def parse_dimension_to_mm(value: Any, default_unit: str = "mm") -> float:
    default_u = default_unit.strip().lower()
    if default_u not in UNIT_TO_MM:
        raise ValueError(f"Unsupported unit '{default_unit}'. Use one of: {', '.join(UNIT_TO_MM)}")

    if isinstance(value, (int, float)):
        mm = float(value) * UNIT_TO_MM[default_u]
    elif isinstance(value, str):
        m = DIM_STRING_RE.match(value)
        if not m:
            raise ValueError(f"Cannot parse dimension string: '{value}'")
        num = float(m.group(1))
        unit = (m.group(2) or default_u).lower()
        mm = num * UNIT_TO_MM[unit]
    else:
        raise ValueError(f"Unsupported dimension value type: {type(value).__name__}")

    if mm <= 0:
        raise ValueError(f"Dimension must be strictly positive (got {mm} mm from {value!r})")
    return round(mm, 4)


def convert_mm_to_unit(value_mm: float, target_unit: str) -> float:
    u = target_unit.strip().lower()
    if u not in UNIT_TO_MM:
        raise ValueError(f"Unsupported target unit '{target_unit}'")
    return round(value_mm / UNIT_TO_MM[u], 7)


def slugify_part_id(text: str) -> str:
    slug = re.sub(r"[^a-z0-9._-]+", "_", text.strip().lower()).strip("._-")
    if not slug or not slug[0].isalnum():
        slug = "p_" + slug
    return slug[:128]


def count_independent_sources(urls: List[str], datasheet_url: Optional[str] = None) -> int:
    seen_hosts_or_urls = set()
    all_urls = list(urls)
    if datasheet_url:
        all_urls.append(datasheet_url)
    for raw in all_urls:
        u = str(raw).strip()
        if not u:
            continue
        parsed = urlparse(u)
        if parsed.scheme in ("http", "https") and parsed.netloc:
            seen_hosts_or_urls.add(parsed.netloc.lower())
        else:
            seen_hosts_or_urls.add(u.lower())
    return len(seen_hosts_or_urls)


def evaluate_provenance(
    source_type: str,
    source_urls: List[str],
    datasheet_url: Optional[str],
    datasheet_page: Optional[str],
    requested_confidence: Optional[str],
    explicit_independent_count: Optional[int] = None,
) -> Tuple[str, int, List[str]]:
    notes: List[str] = []
    clean_urls = [str(u).strip() for u in source_urls if str(u).strip()]
    indep = (
        int(explicit_independent_count)
        if explicit_independent_count is not None
        else count_independent_sources(clean_urls, datasheet_url)
    )

    has_datasheet_page = bool(datasheet_url and str(datasheet_url).strip() and datasheet_page and str(datasheet_page).strip())

    if requested_confidence == "hold_for_review":
        return "hold_for_review", indep, ["Flagged hold_for_review per caller or ecadlib triage."]

    if source_type in VERIFIED_REGISTRIES and len(clean_urls) >= 1:
        conf = requested_confidence if requested_confidence in ("verified", "high", "medium") else "verified"
        return conf, max(indep, 1), notes

    if has_datasheet_page:
        conf = requested_confidence if requested_confidence in ("verified", "high", "medium") else "high"
        return conf, max(indep, 1), notes

    if indep >= 2:
        conf = requested_confidence if requested_confidence in ("verified", "high", "medium") else "high"
        return conf, indep, notes

    notes.append(
        "PROVENANCE_GATE: Insufficient verification evidence (requires verified registry URL, >=2 independent sources, "
        "or manufacturer datasheet_url + datasheet_page). Downgraded to 'unverified'; ask user before relying on values."
    )
    return "unverified", indep, notes


def normalize_part_record(
    raw: Dict[str, Any],
    source_format: str = "generic",
    input_unit: str = "mm",
) -> Dict[str, Any]:
    now_iso = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()

    if source_format == "partreel":
        # Adapt PartReel /api/v1/parts/{id}.json response
        pid = slugify_part_id(str(raw.get("id") or raw.get("part_id") or "partreel_part"))
        files = raw.get("files") or {}
        prov_in = raw.get("provenance") or {}
        source_urls = [u for u in [raw.get("api"), raw.get("page"), raw.get("datasheet")] if u]
        bbox_in = raw.get("bbox_local_mm") or raw.get("bbox") or {"x": 10.0, "y": 10.0, "z": 5.0}
        step_url = files.get("model_3d") or None
        glb_url = files.get("preview") or None
        has_real_3d = bool(step_url or glb_url)
        domain = raw.get("part_domain", "electronic")
        if domain not in VALID_DOMAINS:
            raise ValueError(f"Invalid part_domain '{domain}'")

        bbox_mm = {
            "x": parse_dimension_to_mm(bbox_in["x"], input_unit),
            "y": parse_dimension_to_mm(bbox_in["y"], input_unit),
            "z": parse_dimension_to_mm(bbox_in["z"], input_unit),
            "origin": str(bbox_in.get("origin", "bottom_center")),
        }

        conf, indep, notes = evaluate_provenance(
            source_type="partreel",
            source_urls=source_urls,
            datasheet_url=raw.get("datasheet"),
            datasheet_page=raw.get("datasheet_page"),
            requested_confidence="verified" if raw.get("verified") else "medium",
        )
        dim_note = str(raw.get("dimensions_source") or prov_in.get("dimensions_source") or "")
        if "bbox_local_mm" not in raw and "bbox" not in raw:
            notes.append("PartReel JSON lacks explicit bbox dimensions; default placeholder used unless supplied via --bbox.")
            if not has_real_3d:
                conf = "unverified"

        params = raw.get("parameters") or {}
        mounting = str(params.get("mounting", "SMD+THT"))
        if mounting not in {"SMD", "THT", "SMD+THT", "chassis", "panel", "cable", "custom"}:
            mounting = "custom"

        return {
            "schema_version": "1.0.0",
            "part_id": pid,
            "mpn": str(raw.get("mpn_pattern") or raw.get("name") or pid),
            "manufacturer": str(raw.get("manufacturer") or "Generic"),
            "name": str(raw.get("name") or pid),
            "description": str(raw.get("description") or ""),
            "category": str(raw.get("category") or "electronic"),
            "part_domain": domain,
            "package": str(raw.get("family") or raw.get("package") or "custom"),
            "mounting": mounting,
            "bbox_local_mm": bbox_mm,
            "electrical": {"pin_count": params.get("contacts") or raw.get("pins")},
            "thermal": {
                "max_temp_c": None,
                "power_dissipation_w": None,
                "requires_heatsink": False,
                "heat_sensitive": False,
                "min_thermal_clearance_mm": 0.0,
            },
            "pcb_footprint": {
                "kicad_footprint": pid if files.get("footprint") else None,
                "kicad_symbol": pid if files.get("symbol") else None,
                "footprint_url": files.get("footprint") or None,
                "symbol_url": files.get("symbol") or None,
                "pad_standard": "KLC",
            },
            "model_3d": {
                "proxy_3d": not has_real_3d,
                "proxy_shape": "box",
                "step_url": step_url,
                "glb_url": glb_url,
                "local_path": None,
                "unit": "mm",
                "attribution": "PartReel (CC-BY-4.0)",
            },
            "provenance": {
                "source_type": "partreel",
                "source_urls": source_urls,
                "datasheet_url": raw.get("datasheet") or None,
                "datasheet_page": raw.get("datasheet_page") or None,
                "independent_source_count": indep,
                "license": str(raw.get("license") or "CC-BY-4.0"),
                "retrieved_at": now_iso,
                "notes": " | ".join([n for n in [dim_note, *notes] if n]),
            },
            "confidence": conf,
            "lifecycle_status": "active" if raw.get("verified") else "unknown",
            "tags": list(raw.get("keywords") or []),
        }

    # Generic / Datasheet / Manual source normalization
    domain = str(raw.get("part_domain", "electronic")).strip().lower()
    if domain not in VALID_DOMAINS:
        raise ValueError(f"Invalid part_domain '{domain}'. Must be one of {sorted(VALID_DOMAINS)}")

    bbox_in = raw.get("bbox_local_mm") or raw.get("bbox")
    if not isinstance(bbox_in, dict) or not all(k in bbox_in for k in ("x", "y", "z")):
        raise ValueError("Input must include bbox_local_mm (or bbox) with x, y, z dimensions.")

    bbox_mm = {
        "x": parse_dimension_to_mm(bbox_in["x"], input_unit),
        "y": parse_dimension_to_mm(bbox_in["y"], input_unit),
        "z": parse_dimension_to_mm(bbox_in["z"], input_unit),
        "origin": str(bbox_in.get("origin", "bottom_center")),
    }

    prov_in = raw.get("provenance") or {}
    source_type = str(prov_in.get("source_type") or raw.get("source_type") or "unverified")
    source_urls = list(prov_in.get("source_urls") or raw.get("source_urls") or [])
    datasheet_url = prov_in.get("datasheet_url") or raw.get("datasheet_url")
    datasheet_page = prov_in.get("datasheet_page") or raw.get("datasheet_page")
    req_conf = raw.get("confidence")

    conf, indep, gate_notes = evaluate_provenance(
        source_type=source_type,
        source_urls=source_urls,
        datasheet_url=datasheet_url,
        datasheet_page=datasheet_page,
        requested_confidence=req_conf,
        explicit_independent_count=prov_in.get("independent_source_count"),
    )

    m3d_in = raw.get("model_3d") or {}
    step_url = m3d_in.get("step_url") or raw.get("step_url") or None
    glb_url = m3d_in.get("glb_url") or raw.get("glb_url") or None
    local_path = m3d_in.get("local_path") or raw.get("local_path") or None
    has_real_3d = bool(step_url or glb_url or local_path)
    proxy_3d = True if not has_real_3d else bool(m3d_in.get("proxy_3d", False))

    attribution = m3d_in.get("attribution")
    license_str = prov_in.get("license")
    if source_type == "partreel":
        attribution = attribution or "PartReel (CC-BY-4.0)"
        license_str = license_str or "CC-BY-4.0"

    pid = slugify_part_id(str(raw.get("part_id") or raw.get("mpn") or raw.get("name") or "part"))
    existing_notes = str(prov_in.get("notes") or "")
    combined_notes = " | ".join([n for n in [existing_notes, *gate_notes] if n])

    record = {
        "schema_version": "1.1.0",
        "part_id": pid,
        "mpn": str(raw.get("mpn") or "GENERIC-PROXY"),
        "manufacturer": str(raw.get("manufacturer") or "Generic"),
        "name": str(raw.get("name") or pid),
        "description": str(raw.get("description") or ""),
        "category": str(raw.get("category") or "component"),
        "part_domain": domain,
        "package": str(raw.get("package") or "custom"),
        "mounting": str(raw.get("mounting") or "THT"),
        "bbox_local_mm": bbox_mm,
        "electrical": dict(raw.get("electrical") or {}),
        "thermal": {
            "max_temp_c": (raw.get("thermal") or {}).get("max_temp_c"),
            "power_dissipation_w": (raw.get("thermal") or {}).get("power_dissipation_w"),
            "requires_heatsink": bool((raw.get("thermal") or {}).get("requires_heatsink", False)),
            "heat_sensitive": bool((raw.get("thermal") or {}).get("heat_sensitive", False)),
            "min_thermal_clearance_mm": float((raw.get("thermal") or {}).get("min_thermal_clearance_mm", 0.0)),
        },
        "pcb_footprint": {
            "kicad_footprint": (raw.get("pcb_footprint") or {}).get("kicad_footprint"),
            "kicad_symbol": (raw.get("pcb_footprint") or {}).get("kicad_symbol"),
            "footprint_url": (raw.get("pcb_footprint") or {}).get("footprint_url"),
            "symbol_url": (raw.get("pcb_footprint") or {}).get("symbol_url"),
            "pad_standard": (raw.get("pcb_footprint") or {}).get("pad_standard"),
        },
        "model_3d": {
            "proxy_3d": proxy_3d,
            "proxy_shape": str(m3d_in.get("proxy_shape") or "box"),
            "step_url": step_url,
            "glb_url": glb_url,
            "local_path": local_path,
            "unit": "mm",
            "attribution": attribution,
        },
        "provenance": {
            "source_type": source_type if conf != "unverified" else (source_type if source_type != "manual_verified" else "unverified"),
            "source_urls": [str(u).strip() for u in source_urls if str(u).strip()],
            "datasheet_url": datasheet_url or None,
            "datasheet_page": datasheet_page or None,
            "independent_source_count": indep,
            "license": license_str,
            "retrieved_at": str(prov_in.get("retrieved_at") or now_iso),
            "notes": combined_notes,
        },
        "confidence": conf,
        "lifecycle_status": str(raw.get("lifecycle_status") or ("hold_for_review" if conf == "hold_for_review" else "unknown")),
        "tags": list(raw.get("tags") or []),
    }

    # Preserve optional v1.1.0 multi-source 3D asset & texture fields when provided
    for opt_key in (
        "asset_source",
        "model_file_cached_path",
        "lead_geometry_present",
        "materials_assigned",
        "texture_maps_used",
        "reference_image_urls",
        "license",
        "commercial_use_allowed",
        "resolution_trace",
    ):
        if opt_key in raw:
            record[opt_key] = raw[opt_key]
    return record


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="normalize_part.py",
        description="Normalize component data into unified part.schema.json with mm unit conversion and provenance gating.",
    )
    parser.add_argument("--input", type=Path, default=None, help="Input JSON file (PartReel or generic part dict).")
    parser.add_argument(
        "--source-format",
        choices=["generic", "partreel"],
        default="generic",
        help="Input JSON structure format (default: generic).",
    )
    parser.add_argument(
        "--input-unit",
        choices=["mm", "cm", "m", "mil", "in"],
        default="mm",
        help="Unit for bare numeric dimensions in input (default: mm).",
    )
    parser.add_argument(
        "--bbox",
        default=None,
        help="Override/supply bounding box as 'X,Y,Z' (supports unit suffixes, e.g. '15.9mm,5mm,21mm' or '0.0159,0.005,0.021').",
    )
    parser.add_argument("--part-id", default=None, help="Override part_id slug.")
    parser.add_argument("--mpn", default=None, help="Override MPN.")
    parser.add_argument("--name", default=None, help="Override human-readable name.")
    parser.add_argument("--category", default=None, help="Override category.")
    parser.add_argument("--domain", choices=sorted(VALID_DOMAINS), default=None, help="Override part_domain.")
    parser.add_argument("--source-type", default=None, help="Override provenance.source_type.")
    parser.add_argument("--source-url", action="append", default=[], help="Add provenance source URL (repeatable).")
    parser.add_argument("--datasheet-url", default=None, help="Manufacturer datasheet URL.")
    parser.add_argument("--datasheet-page", default=None, help="Exact datasheet page/section citation (e.g. 'p.14').")
    parser.add_argument(
        "--export-unit",
        choices=["mm", "cm", "m"],
        default=None,
        help="Include an additional '_export_bbox' projection converted to m (Blender/SOLIDWORKS/CodeToCAD) or cm (Fusion/Maya).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero (1) if provenance gate downgrades part to 'unverified'.",
    )
    parser.add_argument("--output", type=Path, default=None, help="Write normalized JSON to file (default: stdout).")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    raw: Dict[str, Any] = {}
    if args.input is not None:
        raw = json.loads(args.input.read_text(encoding="utf-8"))

    if args.part_id:
        raw["part_id"] = args.part_id
    if args.mpn:
        raw["mpn"] = args.mpn
    if args.name:
        raw["name"] = args.name
    if args.category:
        raw["category"] = args.category
    if args.domain:
        raw["part_domain"] = args.domain
    if args.source_type:
        raw.setdefault("provenance", {})["source_type"] = args.source_type
    if args.source_url:
        prov = raw.setdefault("provenance", {})
        prov["source_urls"] = list(prov.get("source_urls") or []) + list(args.source_url)
    if args.datasheet_url:
        raw.setdefault("provenance", {})["datasheet_url"] = args.datasheet_url
    if args.datasheet_page:
        raw.setdefault("provenance", {})["datasheet_page"] = args.datasheet_page
    if args.bbox:
        parts = [p.strip() for p in args.bbox.split(",")]
        if len(parts) != 3:
            print("Error: --bbox must be 'X,Y,Z'", file=sys.stderr)
            return 1
        raw["bbox_local_mm"] = {"x": parts[0], "y": parts[1], "z": parts[2]}

    try:
        normalized = normalize_part_record(raw, source_format=args.source_format, input_unit=args.input_unit)
    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    output_obj: Dict[str, Any] = normalized
    if args.export_unit:
        b = normalized["bbox_local_mm"]
        output_obj = dict(normalized)
        output_obj["_export_bbox"] = {
            "unit": args.export_unit,
            "x": convert_mm_to_unit(b["x"], args.export_unit),
            "y": convert_mm_to_unit(b["y"], args.export_unit),
            "z": convert_mm_to_unit(b["z"], args.export_unit),
        }

    text = json.dumps(output_obj, ensure_ascii=False, indent=2)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(text)

    if args.strict and normalized["confidence"] == "unverified":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
