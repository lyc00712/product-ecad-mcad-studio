#!/usr/bin/env python3
"""CircuitAgent bridge and deterministic netlist schema/semantic validator.

Attempts `from client.synthesizer import synthesize_from_prompt` (PyPI: circuit-agent-client).
When unavailable, reports explicit install instructions and routes to the
'reference_design_confirmed' human-confirmation workflow without inventing wiring.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA = SKILL_ROOT / "assets" / "netlist.schema.json"
REF_PATTERN = re.compile(r"^[A-Z]+[0-9]+$")


def probe_environment() -> Dict[str, Any]:
    ca_spec = importlib.util.find_spec("client.synthesizer")
    ecadlib_spec = importlib.util.find_spec("ecadlib")
    return {
        "circuit_agent_installed": ca_spec is not None,
        "circuit_agent_install_cmd": "pip install circuit-agent-client",
        "ecadlib_installed": ecadlib_spec is not None,
        "ecadlib_install_cmd": "pip install ecadlib",
        "fallback_policy": (
            "If circuit-agent-client is not installed, DO NOT fabricate pin connections or nets. "
            "Use a manufacturer reference circuit with explicit user confirmation (source.generator='reference_design_confirmed')."
        ),
    }


def run_circuit_agent(prompt: str) -> Tuple[int, Dict[str, Any]]:
    try:
        from client.synthesizer import synthesize_from_prompt  # type: ignore
    except ImportError as exc:
        return 2, {
            "status": "degraded_missing_dependency",
            "missing_package": "circuit-agent-client",
            "import_error": str(exc),
            "install_hint": "pip install circuit-agent-client",
            "next_action": (
                "CircuitAgent (alpha) is not installed. Proceed via the Manufacturer Reference Circuit + "
                "Human Confirmation branch; record source.generator='reference_design_confirmed' and validate "
                "the confirmed netlist with `python scripts/circuit_bridge.py validate <netlist.json>`."
            ),
            "unmatched": [],
            "not_requested": [],
        }

    result = synthesize_from_prompt(prompt)
    unmatched = []
    not_requested = []
    if isinstance(result, dict):
        unmatched = list(result.get("unmatched") or [])
        not_requested = list(result.get("not_requested") or [])

    warnings = []
    if unmatched:
        warnings.append(
            f"UNMATCHED_FEATURES ({len(unmatched)}): CircuitBlocks do not support {unmatched}. "
            "Report these explicitly to the user; do NOT confuse them with not_requested."
        )

    return 0, {
        "status": "synthesized",
        "generator": "circuit_agent",
        "unmatched": unmatched,
        "not_requested": not_requested,
        "warnings": warnings,
        "result": result,
    }


def validate_netlist(data: Dict[str, Any], schema_path: Path = DEFAULT_SCHEMA) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": []}

    # Optional jsonschema validation if available in host Python
    try:
        import jsonschema  # type: ignore

        if schema_path.exists():
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            validator = jsonschema.Draft202012Validator(schema)
            for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
                loc = ".".join(str(p) for p in err.path) or "<root>"
                errors.append(f"schema[{loc}]: {err.message}")
    except ImportError:
        pass

    # Pure-Python deterministic structural & semantic checks (always active)
    required_top = ["schema_version", "project_name", "design_level", "source", "power_domains", "components", "nets"]
    for key in required_top:
        if key not in data:
            errors.append(f"Missing required top-level key: '{key}'")

    source = data.get("source")
    if isinstance(source, dict):
        unmatched = source.get("unmatched")
        not_requested = source.get("not_requested")
        if not isinstance(unmatched, list):
            errors.append("source.unmatched must be a list.")
        elif unmatched:
            warnings.append(
                f"Explicitly report unsupported/unmatched requested features to user: {unmatched}"
            )
        if not isinstance(not_requested, list):
            errors.append("source.not_requested must be a list.")
        if source.get("generator") == "reference_design_confirmed" and not source.get("human_confirmed"):
            warnings.append("Reference-design netlist has human_confirmed=false; require user confirmation before finalizing.")
    else:
        errors.append("source must be an object.")

    # 1. Component ref uniqueness & pin index
    components = data.get("components")
    comp_pins: Dict[str, Dict[str, str]] = {}
    gnd_pins_expected: Set[Tuple[str, str]] = set()
    if not isinstance(components, list) or not components:
        errors.append("components must be a non-empty list.")
    else:
        seen_refs: Set[str] = set()
        for idx, comp in enumerate(components):
            if not isinstance(comp, dict):
                errors.append(f"components[{idx}] must be an object.")
                continue
            ref = str(comp.get("ref", ""))
            if not REF_PATTERN.match(ref):
                errors.append(f"components[{idx}].ref '{ref}' does not match pattern ^[A-Z]+[0-9]+$.")
            if ref in seen_refs:
                errors.append(f"Duplicate component reference designator: '{ref}'.")
            seen_refs.add(ref)

            pins = comp.get("pins")
            if not isinstance(pins, list) or not pins:
                errors.append(f"Component '{ref}' must define at least one pin.")
                continue
            pin_map: Dict[str, str] = {}
            for pin_obj in pins:
                pnum = str(pin_obj.get("pin", ""))
                ptype = str(pin_obj.get("type", ""))
                if not pnum:
                    errors.append(f"Component '{ref}' has a pin with empty identifier.")
                    continue
                if pnum in pin_map:
                    errors.append(f"Component '{ref}' has duplicate pin '{pnum}'.")
                pin_map[pnum] = ptype
                if ptype == "gnd":
                    gnd_pins_expected.add((ref, pnum))
            comp_pins[ref] = pin_map

    # 2. Net endpoint existence & ground continuity
    nets = data.get("nets")
    connected_gnd_pins: Set[Tuple[str, str]] = set()
    ground_nets_found: List[str] = []
    if not isinstance(nets, list) or not nets:
        errors.append("nets must be a non-empty list.")
    else:
        seen_net_names: Set[str] = set()
        for idx, net in enumerate(nets):
            if not isinstance(net, dict):
                errors.append(f"nets[{idx}] must be an object.")
                continue
            nname = str(net.get("name", ""))
            if not nname:
                errors.append(f"nets[{idx}] missing name.")
            elif nname in seen_net_names:
                errors.append(f"Duplicate net name: '{nname}'.")
            seen_net_names.add(nname)

            nodes = net.get("nodes")
            if not isinstance(nodes, list) or len(nodes) < 2:
                errors.append(f"Net '{nname}' must connect at least 2 endpoints.")
                continue

            is_gnd = bool(net.get("is_ground")) or str(net.get("net_class", "")) == "GND"
            if is_gnd:
                ground_nets_found.append(nname)

            for node in nodes:
                ref = str(node.get("ref", ""))
                pin = str(node.get("pin", ""))
                if ref not in comp_pins:
                    errors.append(f"Net '{nname}' references unknown component '{ref}'.")
                elif pin not in comp_pins[ref]:
                    errors.append(f"Net '{nname}' references nonexistent pin '{pin}' on component '{ref}'.")
                else:
                    if is_gnd or comp_pins[ref][pin] == "gnd":
                        connected_gnd_pins.add((ref, pin))

    if not ground_nets_found:
        errors.append("Ground completeness failed: no net marked is_ground=true or net_class='GND'.")

    unconnected_gnd = sorted(gnd_pins_expected - connected_gnd_pins)
    if unconnected_gnd:
        errors.append(f"Ground completeness failed: unconnected GND pins {unconnected_gnd}.")

    # Deduplicate errors while preserving order
    dedup_errors = list(dict.fromkeys(errors))
    return {
        "valid": len(dedup_errors) == 0,
        "component_count": len(comp_pins),
        "net_count": len(nets) if isinstance(nets, list) else 0,
        "ground_nets": ground_nets_found,
        "unmatched": (source.get("unmatched") if isinstance(source, dict) else []) or [],
        "not_requested": (source.get("not_requested") if isinstance(source, dict) else []) or [],
        "errors": dedup_errors,
        "warnings": warnings,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="circuit_bridge.py",
        description="Bridge to CircuitAgent (circuit-agent-client) and validate deterministic netlists against netlist.schema.json.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check-env", help="Check whether circuit-agent-client and ecadlib are installed.")

    p_syn = sub.add_parser("synthesize", help="Invoke CircuitAgent synthesize_from_prompt (degrades safely if not installed).")
    p_syn.add_argument("--prompt", required=True, help="Functional circuit prompt for CircuitBlocks selection.")
    p_syn.add_argument("--output", type=Path, default=None, help="Optional path to save output JSON.")

    p_val = sub.add_parser("validate", help="Validate a netlist JSON file (unique refs, valid endpoints, ground continuity).")
    p_val.add_argument("netlist", type=Path, help="Path to netlist JSON file.")
    p_val.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA, help=f"Schema path (default: {DEFAULT_SCHEMA})")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "check-env":
        print(json.dumps(probe_environment(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "synthesize":
        code, payload = run_circuit_agent(args.prompt)
        text = json.dumps(payload, ensure_ascii=False, indent=2)
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text, encoding="utf-8")
        print(text)
        return code

    if args.command == "validate":
        if not args.netlist.exists():
            print(json.dumps({"valid": False, "errors": [f"File not found: {args.netlist}"]}), file=sys.stderr)
            return 1
        data = json.loads(args.netlist.read_text(encoding="utf-8"))
        report = validate_netlist(data, schema_path=args.schema)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["valid"] else 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
