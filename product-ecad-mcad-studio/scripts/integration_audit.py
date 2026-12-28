#!/usr/bin/env python3
"""Deterministic 4-domain electronics integration & 3D packing density auditor.

Zero external dependencies (Python 3.9+ standard library only).
Implements tri-state auditing ('pass' / 'fail' / 'warn' / 'not_evaluated' — missing != error
and missing != pass) across:
  1. Interface baseline rules (N1 duplicate ID, N2 direction conflict, N3 illegal direction,
     N5 missing voltage domain, N7 phantom module/component reference)
  2. Power-tree DAG rules (PW7 phantom upstream, PW8 power/enable cycle, PW9 unconsumed rail,
     PW13/PW14 power-up sequencing conflict, PW16 voltage chain mismatch)
  3. Interconnect, stackup & 3D physical integration density metrics (double-sided SMT,
     volumetric cavity packing, stacked PCBs, FPC/rigid-flex, power density)
  4. Reliability, thermal, DFT, derating & WCCA guardrails (D4, D12, F13, F14, W8, W9, W14, W17)
  5. Decoupling boundary red-line detection (when NOT to integrate further)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

ALLOWED_DIRECTIONS = {"input", "output", "bidir", "power", "gnd", "passive", "open_drain"}
MANDATORY_WCCA_DIMS = {"eol_aging", "self_heating_temp_drift", "dc_ac_transient", "parasitic_mechanical"}
VALID_MARGIN_REFS = {"spec", "physical_failure"}
HIGH_INTEGRATION_PATHS = {"soc", "asic", "sip", "2.5d", "3d", "single_pmic"}


def _box_from_component(comp: Dict[str, Any], pcb_map: Dict[str, Dict[str, Any]]) -> Tuple[List[float], List[float]]:
    if "min_mm" in comp and "max_mm" in comp:
        return [float(v) for v in comp["min_mm"]], [float(v) for v in comp["max_mm"]]
    bbox = [float(v) for v in (comp.get("bbox_mm") or [0.0, 0.0, 0.0])]
    if "kicad_pos_mm" in comp and pcb_map:
        pname = str(comp.get("pcb_name") or next(iter(pcb_map)))
        pcb = pcb_map.get(pname) or next(iter(pcb_map.values()))
        pcx, pcy, pcz = [float(v) for v in pcb["center_mm"]]
        pt = float(pcb["size_mm"][2])
        xk, yk = float(comp["kicad_pos_mm"][0]), float(comp["kicad_pos_mm"][1])
        rad = math.radians(float(comp.get("kicad_rot_deg", 0.0)))
        c, s = abs(math.cos(rad)), abs(math.sin(rad))
        ex, ey, ez = bbox[0] * c + bbox[1] * s, bbox[0] * s + bbox[1] * c, bbox[2]
        x3, y3 = pcx + xk, pcy - yk
        side = str(comp.get("side", "top")).lower()
        if side == "bottom":
            zmax = pcz - pt / 2.0
            zmin = zmax - ez
        else:
            zmin = pcz + pt / 2.0
            zmax = zmin + ez
        return [x3 - ex / 2.0, y3 - ey / 2.0, zmin], [x3 + ex / 2.0, y3 + ey / 2.0, zmax]
    pos = [float(v) for v in (comp.get("pos_mm") or [0.0, 0.0, 0.0])]
    origin = str(comp.get("origin", "bottom_center")).lower()
    if origin == "centroid":
        mn = [pos[i] - bbox[i] / 2.0 for i in range(3)]
        mx = [pos[i] + bbox[i] / 2.0 for i in range(3)]
    else:
        mn = [pos[0] - bbox[0] / 2.0, pos[1] - bbox[1] / 2.0, pos[2]]
        mx = [pos[0] + bbox[0] / 2.0, pos[1] + bbox[1] / 2.0, pos[2] + bbox[2]]
    return mn, mx


def compute_physical_metrics(layout: Dict[str, Any]) -> Dict[str, Any]:
    """Compute formula-based physical integration density metrics from a layout JSON."""
    pcbs_in = layout.get("pcbs") or ([] if "pcb" not in layout else [layout["pcb"]])
    pcb_map: Dict[str, Dict[str, Any]] = {}
    total_pcb_area = 0.0
    total_pcb_vol = 0.0
    for idx, p in enumerate(pcbs_in):
        pname = str(p.get("name", f"PCB_{idx+1}"))
        sx, sy, sz = [float(v) for v in p["size_mm"]]
        total_pcb_area += max(0.0, sx * sy)
        total_pcb_vol += max(0.0, sx * sy * sz)
        pcb_map[pname] = dict(p, name=pname)

    comps = layout.get("components") or []
    top_area = 0.0
    bot_area = 0.0
    top_count = 0
    bot_count = 0
    total_comp_vol = 0.0
    unique_bom: Set[str] = set()
    power_known = False
    total_power_w = 0.0
    fpc_count = 0
    shield_count = 0
    tp_count = 0
    b2b_count = 0

    for comp in comps:
        mn, mx = _box_from_component(comp, pcb_map)
        dx, dy, dz = max(0.0, mx[0] - mn[0]), max(0.0, mx[1] - mn[1]), max(0.0, mx[2] - mn[2])
        vol = dx * dy * dz
        total_comp_vol += vol

        bom_key = str(comp.get("mpn") or comp.get("part_id") or comp.get("category") or comp.get("name") or "")
        if bom_key:
            unique_bom.add(bom_key)

        mount = str(comp.get("mount_surface", "pcb" if "kicad_pos_mm" in comp else "chassis")).lower()
        side = str(comp.get("side", "top")).lower()
        if mount == "pcb":
            if side == "bottom":
                bot_area += dx * dy
                bot_count += 1
            else:
                top_area += dx * dy
                top_count += 1

        role = str(comp.get("role", "")).lower()
        cat = str(comp.get("category", "")).lower()
        nm = str(comp.get("name", "")).lower()
        if any(k in (role, cat) or k in nm for k in ("fpc", "rigid_flex", "flex")):
            fpc_count += 1
        if any(k in (role, cat) or k in nm for k in ("shield", "emi_can")):
            shield_count += 1
        if role == "test_point" or comp.get("dft_required"):
            tp_count += 1
        if any(k in (role, cat) or k in nm for k in ("b2b", "mezzanine", "interposer")):
            b2b_count += 1

        if comp.get("power_dissipation_w") is not None:
            power_known = True
            total_power_w += float(comp["power_dissipation_w"])

    cavity = layout.get("enclosure_inner_mm")
    cavity_vol: Optional[float] = None
    packing_ratio: Optional[float] = None
    if isinstance(cavity, dict) and "min_mm" in cavity and "max_mm" in cavity:
        cmin = [float(v) for v in cavity["min_mm"]]
        cmax = [float(v) for v in cavity["max_mm"]]
        cavity_vol = max(0.0, (cmax[0] - cmin[0]) * (cmax[1] - cmin[1]) * (cmax[2] - cmin[2]))
        if cavity_vol > 0:
            packing_ratio = round((total_comp_vol + total_pcb_vol) / cavity_vol, 4)

    pcb_area_cm2 = total_pcb_area / 100.0
    power_density_w_cm2 = round(total_power_w / pcb_area_cm2, 4) if (power_known and pcb_area_cm2 > 0) else None

    suggestions: List[str] = []
    if len(pcb_map) > 0 and bot_count == 0 and top_count >= 10:
        suggestions.append(
            "Only top-side PCB placement detected; consider double-sided SMT (bottom MLCC/ESD passives under ICs) if area compression is needed and double-reflow/clearance permits."
        )
    if packing_ratio is not None and packing_ratio < 0.25 and len(comps) >= 5:
        suggestions.append(
            f"Volumetric packing ratio is {packing_ratio:.2%}; evaluate shaped PCB cutouts, orthogonal slotted daughterboards, or lower-profile Z-stackup if enclosure miniaturization is a goal."
        )
    if packing_ratio is not None and packing_ratio > 0.75:
        suggestions.append(
            f"Volumetric packing ratio is high ({packing_ratio:.2%}); verify thermal extraction paths, airflow clearance, and DFT/rework accessibility before further compression."
        )
    if tp_count == 0 and len(comps) >= 5:
        suggestions.append(
            "No explicit DFT test points tagged (role='test_point' or dft_required=true); front-load test-point & debug access columns before freezing compact layout."
        )

    return {
        "component_count": len(comps),
        "unique_bom_lines": len(unique_bom),
        "pcb_count": len(pcb_map),
        "double_sided_smt": top_count > 0 and bot_count > 0,
        "pcb_top_component_count": top_count,
        "pcb_bottom_component_count": bot_count,
        "total_pcb_area_mm2": round(total_pcb_area, 2),
        "top_footprint_area_mm2": round(top_area, 2),
        "bottom_footprint_area_mm2": round(bot_area, 2),
        "pcb_top_fill_ratio": round(top_area / total_pcb_area, 4) if total_pcb_area > 0 else None,
        "pcb_bottom_fill_ratio": round(bot_area / total_pcb_area, 4) if total_pcb_area > 0 else None,
        "total_component_volume_mm3": round(total_comp_vol, 2),
        "total_pcb_volume_mm3": round(total_pcb_vol, 2),
        "enclosure_inner_volume_mm3": round(cavity_vol, 2) if cavity_vol is not None else None,
        "volumetric_packing_ratio": packing_ratio,
        "power_dissipation_w": round(total_power_w, 4) if power_known else "not_evaluated",
        "pcb_power_density_w_per_cm2": power_density_w_cm2 if power_density_w_cm2 is not None else "not_evaluated",
        "co_integration_features": {
            "stacked_or_multi_pcb": len(pcb_map) > 1,
            "b2b_mezzanine_or_interposer_count": b2b_count,
            "fpc_or_rigid_flex_count": fpc_count,
            "emi_shield_can_count": shield_count,
            "dft_test_point_count": tp_count,
        },
        "modeling_suggestions": suggestions,
    }


def audit_interfaces(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Check interface baseline rules N1, N2, N3, N5, N7 with tri-state output."""
    interfaces = spec.get("interfaces")
    if interfaces is None:
        return {"status": "not_evaluated", "blocking": [], "warnings": [], "checked_count": 0}

    modules: Optional[Set[str]] = None
    if isinstance(spec.get("modules"), list):
        modules = {str(m["id"] if isinstance(m, dict) else m) for m in spec["modules"]}

    blocking: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    seen_ids: Set[str] = set()

    for idx, iface in enumerate(interfaces):
        iid = str(iface.get("id", "")).strip()
        if not iid:
            blocking.append({"rule": "N1", "detail": f"interfaces[{idx}] missing non-empty 'id'."})
            continue
        if iid in seen_ids:
            blocking.append({"rule": "N1", "interface": iid, "detail": f"Duplicate interface ID '{iid}' (ISO 10007)."})
        seen_ids.add(iid)

        if not iface.get("voltage_domain"):
            warnings.append({"rule": "N5", "interface": iid, "detail": f"Interface '{iid}' missing 'voltage_domain'."})

        endpoints = iface.get("endpoints") or []
        if not endpoints and "direction" in iface:
            # Single-direction shorthand
            d = str(iface.get("direction", "")).lower()
            if d not in ALLOWED_DIRECTIONS:
                blocking.append({"rule": "N3", "interface": iid, "detail": f"Illegal direction '{d}' on '{iid}'."})
            for key in ("source", "target"):
                ref = iface.get(key)
                if modules is not None and ref and str(ref) not in modules:
                    blocking.append({"rule": "N7", "interface": iid, "detail": f"Phantom module reference '{ref}' in '{iid}'."})
            continue

        output_drivers = 0
        for ep in endpoints:
            mod = str(ep.get("module", "")).strip()
            direction = str(ep.get("direction", "")).lower().strip()
            if modules is not None and mod not in modules:
                blocking.append({"rule": "N7", "interface": iid, "detail": f"Phantom endpoint module '{mod}' in '{iid}'."})
            if direction not in ALLOWED_DIRECTIONS:
                blocking.append({"rule": "N3", "interface": iid, "detail": f"Illegal direction '{direction}' on '{iid}' endpoint '{mod}'."})
            elif direction == "output":
                output_drivers += 1

        if output_drivers > 1:
            blocking.append(
                {
                    "rule": "N2",
                    "interface": iid,
                    "detail": f"Direction conflict on '{iid}': {output_drivers} active 'output' drivers without open_drain/bidir arbitration.",
                }
            )
        if len(endpoints) >= 2:
            dirs = {str(ep.get("direction", "")).lower() for ep in endpoints}
            if dirs == {"input"}:
                blocking.append(
                    {"rule": "N2", "interface": iid, "detail": f"Direction conflict on '{iid}': all endpoints are 'input' (no driver)."}
                )

    status = "fail" if blocking else ("warn" if warnings else "pass")
    return {"status": status, "blocking": blocking, "warnings": warnings, "checked_count": len(interfaces)}


def audit_power_tree(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Check Power Tree DAG rules PW7, PW8, PW9, PW13, PW14, PW16 with tri-state output."""
    tree = spec.get("power_tree")
    if tree is None:
        return {"status": "not_evaluated", "blocking": [], "warnings": [], "rail_count": 0}

    rails = tree.get("rails") if isinstance(tree, dict) else tree
    if not isinstance(rails, list) or not rails:
        return {"status": "not_evaluated", "blocking": [], "warnings": [], "rail_count": 0}

    rail_map: Dict[str, Dict[str, Any]] = {}
    blocking: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    for r in rails:
        rid = str(r.get("id", "")).strip()
        if not rid:
            blocking.append({"rule": "PW7", "detail": "Power rail entry missing 'id'."})
            continue
        rail_map[rid] = r

    # Track consumers for PW9 and adjacency for PW8 cycle detection
    children: Dict[str, List[str]] = {rid: [] for rid in rail_map}
    dep_graph: Dict[str, List[str]] = {rid: [] for rid in rail_map}

    for rid, r in rail_map.items():
        upstream = r.get("upstream")
        if upstream is not None:
            up_id = str(upstream)
            if up_id not in rail_map:
                blocking.append({"rule": "PW7", "rail": rid, "detail": f"Phantom upstream power domain '{up_id}' referenced by '{rid}'."})
            else:
                children[up_id].append(rid)
                dep_graph[rid].append(up_id)
                up_r = rail_map[up_id]

                # PW13 / PW14: Sequence check
                seq_up = up_r.get("sequence_order")
                seq_cur = r.get("sequence_order")
                if seq_up is not None and seq_cur is not None:
                    if float(seq_up) > float(seq_cur):
                        blocking.append(
                            {
                                "rule": "PW14",
                                "rail": rid,
                                "detail": f"Sequencing conflict: upstream '{up_id}' (seq={seq_up}) starts AFTER downstream '{rid}' (seq={seq_cur}).",
                            }
                        )
                    elif float(seq_up) == float(seq_cur) and not r.get("simultaneous_ok"):
                        warnings.append(
                            {
                                "rule": "PW13",
                                "rail": rid,
                                "detail": f"Equal sequence index ({seq_cur}) between upstream '{up_id}' and downstream '{rid}'; verify latch-up/back-feed margin.",
                            }
                        )

                # PW16: Voltage chain compatibility
                up_vout = up_r.get("v_out_v")
                vmin = r.get("v_in_min_v")
                vmax = r.get("v_in_max_v")
                if up_vout is not None and (vmin is not None or vmax is not None):
                    vout_f = float(up_vout)
                    if vmin is not None and vout_f < float(vmin):
                        blocking.append(
                            {
                                "rule": "PW16",
                                "rail": rid,
                                "detail": f"Voltage chain mismatch: upstream '{up_id}' v_out={vout_f}V < '{rid}' v_in_min={vmin}V.",
                            }
                        )
                    if vmax is not None and vout_f > float(vmax):
                        blocking.append(
                            {
                                "rule": "PW16",
                                "rail": rid,
                                "detail": f"Voltage chain mismatch: upstream '{up_id}' v_out={vout_f}V > '{rid}' v_in_max={vmax}V.",
                            }
                        )

        # Enable interlock dependencies also participate in PW8 deadlock cycle check
        for en_dep in (r.get("enable_by") or []):
            en_id = str(en_dep)
            if en_id not in rail_map:
                blocking.append({"rule": "PW7", "rail": rid, "detail": f"Phantom enable_by domain '{en_id}' referenced by '{rid}'."})
            else:
                dep_graph[rid].append(en_id)

    # PW8: DFS cycle detection over power + enable dependency graph
    color: Dict[str, int] = {rid: 0 for rid in rail_map}  # 0=unvisited, 1=visiting, 2=done
    cycle_nodes: Set[str] = set()

    def dfs(u: str, path: List[str]) -> None:
        color[u] = 1
        for v in dep_graph.get(u, []):
            if color[v] == 1:
                cyc = path[path.index(v):] + [v]
                key = "->".join(cyc)
                if key not in cycle_nodes:
                    cycle_nodes.add(key)
                    blocking.append({"rule": "PW8", "cycle": cyc, "detail": f"Power/enable dependency cycle detected: {key}"})
            elif color[v] == 0:
                dfs(v, path + [v])
        color[u] = 2

    for rid in rail_map:
        if color[rid] == 0:
            dfs(rid, [rid])

    # PW9: Dangling / unconsumed domain warning
    for rid, r in rail_map.items():
        loads = r.get("loads") or []
        is_source = r.get("upstream") is None and str(r.get("role", "")).lower() == "source"
        if not children[rid] and not loads and not is_source:
            warnings.append({"rule": "PW9", "rail": rid, "detail": f"Dangling power rail '{rid}' has no downstream rails or declared loads (wasted Iq)."})

    status = "fail" if blocking else ("warn" if warnings else "pass")
    return {"status": status, "blocking": blocking, "warnings": warnings, "rail_count": len(rail_map)}


def audit_interconnect(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Audit stackup/return-path priority & packaging path trade-offs."""
    ic = spec.get("interconnect")
    if ic is None:
        return {"status": "not_evaluated", "blocking": [], "warnings": []}

    blocking: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    high_density = bool(ic.get("hdi_microvia") or ic.get("any_layer") or ic.get("fine_pitch_bga") or ic.get("high_speed_signals"))
    stackup_locked = ic.get("stackup_defined_before_routing")
    ref_planes = ic.get("continuous_reference_planes")

    if high_density and stackup_locked is False:
        blocking.append(
            {
                "rule": "SI_PI_STACKUP",
                "detail": "High-density / high-speed routing attempted before locking PCB stackup & return paths (IPC-2141 / IPC-2226).",
            }
        )
    if high_density and ref_planes is False:
        blocking.append(
            {
                "rule": "SI_PI_RETURN",
                "detail": "Missing continuous reference plane under high-density/high-speed signals (crosstalk/SSN/EMI risk).",
            }
        )
    if ic.get("plane_splits_under_signals"):
        warnings.append(
            {
                "rule": "SI_PI_SPLIT",
                "detail": "Signals cross reference plane splits or dense anti-pad cutouts; verify return-path stitching capacitors/vias.",
            }
        )
    if ic.get("assembly_path") in ("sip", "2.5d", "3d") and not ic.get("thermal_extraction_plan"):
        warnings.append(
            {
                "rule": "PKG_THERMAL",
                "detail": f"Assembly path '{ic.get('assembly_path')}' has strong internal thermal coupling / inner-layer heat trapping; declare thermal_extraction_plan.",
            }
        )

    status = "fail" if blocking else ("warn" if warnings else "pass")
    return {
        "status": status,
        "blocking": blocking,
        "warnings": warnings,
        "layer_count": ic.get("pcb_layers", "not_evaluated"),
        "cross_board_interconnect_count": ic.get("cross_board_interconnect_count", "not_evaluated"),
        "assembly_path": ic.get("assembly_path", "not_evaluated"),
    }


def audit_reliability(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Check Derating (D4/D12), FMEA (S>=8, F13/F14), WCCA (W8/W9/W14/W17) & DFT."""
    rel = spec.get("reliability")
    if rel is None:
        return {"status": "not_evaluated", "blocking": [], "warnings": [], "to_be_confirmed": []}

    blocking: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    tbc: List[str] = []
    evaluated_any = False

    # Derating checks (D4, D12, missing != 0)
    for item in (rel.get("derating") or []):
        evaluated_any = True
        ref = str(item.get("ref", "unknown"))
        param = str(item.get("parameter", "stress"))
        table_lim = item.get("table_limit")
        decl_lim = item.get("declared_limit")

        if table_lim is None:
            blocking.append({"rule": "D4", "ref": ref, "detail": f"Derating item '{ref}.{param}' missing baseline table_limit (missing criterion != pass)."})
            continue
        if decl_lim is not None and float(decl_lim) > float(table_lim):
            blocking.append(
                {
                    "rule": "D12",
                    "ref": ref,
                    "detail": f"Derating limit relaxation blocked on '{ref}.{param}': declared_limit ({decl_lim}) > table_limit ({table_lim}).",
                }
            )
        actual = item.get("actual_stress")
        rated = item.get("rated_value")
        if actual is None or rated is None or float(rated) <= 0:
            tbc.append(f"derating:{ref}.{param} (missing actual_stress or rated_value -> to_be_confirmed, never 0)")
            warnings.append({"rule": "D_TBC", "ref": ref, "detail": f"'{ref}.{param}' numeric stress missing -> marked to_be_confirmed (not 0)."})
        else:
            ratio = float(actual) / float(rated)
            if ratio > float(table_lim):
                blocking.append(
                    {
                        "rule": "D_LIMIT",
                        "ref": ref,
                        "detail": f"Derating exceeded on '{ref}.{param}': stress_ratio={ratio:.3f} > table_limit={table_lim}.",
                    }
                )

    # FMEA checks (S >= 8 mandatory closure, F13, F14)
    for fm in (rel.get("fmea") or []):
        evaluated_any = True
        fid = str(fm.get("id", "unknown"))
        sev = fm.get("S")
        single_point = bool(fm.get("single_point"))
        mit = str(fm.get("mitigation") or "").strip()
        ver = str(fm.get("verification") or "").strip()

        if (sev is not None and float(sev) >= 8) or single_point:
            if not mit:
                blocking.append(
                    {
                        "rule": "F13",
                        "fmea_id": fid,
                        "detail": f"FMEA '{fid}' (S={sev}, single_point={single_point}) requires mandatory mitigation regardless of RPN.",
                    }
                )
            if not ver:
                blocking.append(
                    {
                        "rule": "F14",
                        "fmea_id": fid,
                        "detail": f"FMEA '{fid}' mitigation lacks a concrete verification method.",
                    }
                )

    # WCCA checks (W8, W9, W14, W17)
    for wc in (rel.get("wcca") or []):
        evaluated_any = True
        wid = str(wc.get("id", "unknown"))
        if wc.get("extremes_aligned") is False:
            blocking.append({"rule": "W8", "wcca_id": wid, "detail": f"WCCA '{wid}' uses inconsistent/fake extreme combination."})
        dims = {str(d) for d in (wc.get("dimensions_covered") or [])}
        missing_dims = sorted(MANDATORY_WCCA_DIMS - dims)
        if missing_dims:
            blocking.append(
                {
                    "rule": "W9",
                    "wcca_id": wid,
                    "detail": f"WCCA '{wid}' missing mandatory worst-case dimensions: {missing_dims}.",
                }
            )
        mref = str(wc.get("margin_reference") or "").strip()
        if mref not in VALID_MARGIN_REFS:
            blocking.append(
                {
                    "rule": "W14",
                    "wcca_id": wid,
                    "detail": f"WCCA '{wid}' missing explicit margin_reference ('spec' or 'physical_failure').",
                }
            )
        within = wc.get("result_within_spec")
        if within is False:
            blocking.append({"rule": "W17", "wcca_id": wid, "detail": f"WCCA '{wid}' worst-case result exceeds specification limit."})
        elif within is None:
            tbc.append(f"wcca:{wid} (result_within_spec unprovided -> to_be_confirmed)")

    # DFT front-loading check
    dft = rel.get("dft")
    if isinstance(dft, dict):
        evaluated_any = True
        if dft.get("test_points_reserved") is False:
            warnings.append({"rule": "DFT_TP", "detail": "Test points not front-loaded before compact layout; Detection D cannot be lowered post-layout."})
        if dft.get("fault_isolation_partitioned") is False:
            warnings.append({"rule": "DFT_ISO", "detail": "Partitioned power-off / current-limit fault isolation not reserved."})

    if not evaluated_any:
        return {"status": "not_evaluated", "blocking": [], "warnings": [], "to_be_confirmed": []}

    status = "fail" if blocking else ("warn" if warnings else "pass")
    return {"status": status, "blocking": blocking, "warnings": warnings, "to_be_confirmed": tbc}


def audit_decoupling_boundaries(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Check the 4 stop-integrating red lines (decoupling recommendation gate)."""
    triggers = spec.get("decoupling_triggers")
    if not isinstance(triggers, dict):
        return {"status": "not_evaluated", "active_triggers": [], "recommendations": []}

    path = str(spec.get("proposed_path") or (spec.get("interconnect") or {}).get("assembly_path") or "").lower()
    active = [k for k in ("frequent_req_change", "mandatory_second_source", "safety_critical_isolation", "thermal_path_saturated") if triggers.get(k)]
    recs: List[str] = []
    if "frequent_req_change" in active:
        recs.append("Requirements change frequently: keep volatile logic on modular/replaceable board rather than monolithic SoC/SiP.")
    if "mandatory_second_source" in active:
        recs.append("Mandatory second-source required: avoid single-vendor custom PMIC/SoC lock-in; standardize pin-compatible footprints.")
    if "safety_critical_isolation" in active:
        recs.append("Safety-critical isolation required (ISO 26262 / IPC-2221 HV-LV): enforce physical separation, milled air slots, or isolated sub-modules.")
    if "thermal_path_saturated" in active:
        recs.append("Thermal path near saturation: externalize high-loss power stages/FETs/LDOs onto dedicated spreaders instead of collapsing into one PMIC/SiP.")

    conflict = bool(active and path in HIGH_INTEGRATION_PATHS)
    status = "warn" if active else "pass"
    return {
        "status": status,
        "proposed_path": path or "unspecified",
        "active_triggers": active,
        "high_integration_conflict": conflict,
        "recommendations": recs,
    }


def run_full_audit(spec: Dict[str, Any], layout_override: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    d_iface = audit_interfaces(spec)
    d_pwr = audit_power_tree(spec)
    d_ic = audit_interconnect(spec)
    d_rel = audit_reliability(spec)
    d_dec = audit_decoupling_boundaries(spec)

    layout = layout_override if layout_override is not None else spec.get("layout")
    phys_metrics = compute_physical_metrics(layout) if isinstance(layout, dict) else {"status": "not_evaluated"}

    domain_statuses = [d_iface["status"], d_pwr["status"], d_ic["status"], d_rel["status"]]
    all_blocking = (
        d_iface.get("blocking", [])
        + d_pwr.get("blocking", [])
        + d_ic.get("blocking", [])
        + d_rel.get("blocking", [])
    )
    all_warnings = (
        d_iface.get("warnings", [])
        + d_pwr.get("warnings", [])
        + d_ic.get("warnings", [])
        + d_rel.get("warnings", [])
    )

    if all_blocking:
        decision = "decouple_or_revise"
        passed = False
    elif all(s == "not_evaluated" for s in domain_statuses) and d_dec["status"] == "not_evaluated":
        decision = "insufficient_input_not_evaluated"
        passed = False
    elif d_dec.get("high_integration_conflict"):
        decision = "decouple_recommended"
        passed = True
    else:
        decision = "freeze_integration"
        passed = True

    return {
        "passed": passed,
        "decision": decision,
        "tri_state_policy": "missing != error and missing != pass; unprovided domains remain 'not_evaluated'.",
        "summary": {
            "blocking_count": len(all_blocking),
            "warning_count": len(all_warnings) + (len(d_dec.get("recommendations", [])) if d_dec.get("high_integration_conflict") else 0),
            "domain_status": {
                "interfaces": d_iface["status"],
                "power_tree": d_pwr["status"],
                "interconnect": d_ic["status"],
                "reliability": d_rel["status"],
                "decoupling_boundaries": d_dec["status"],
            },
        },
        "interfaces": d_iface,
        "power_tree": d_pwr,
        "interconnect": d_ic,
        "reliability": d_rel,
        "decoupling_boundaries": d_dec,
        "physical_metrics": phys_metrics,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="integration_audit.py",
        description="Deterministic 4-domain electronics integration auditor (Interface N1-N7, Power DAG PW7-PW16, SI/PI, Derating/FMEA/WCCA, Decoupling & 3D packing metrics).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_aud = sub.add_parser("audit", help="Run tri-state 4-domain integration decision gate on an architecture JSON.")
    p_aud.add_argument("spec_json", type=Path, help="Path to integration architecture specification JSON.")
    p_aud.add_argument("--layout", type=Path, default=None, help="Optional stackup_check-compatible layout JSON for 3D packing metrics.")
    p_aud.add_argument("--strict", action="store_true", help="Exit non-zero if decoupling high-integration conflict or warnings exist.")
    p_aud.add_argument("--output", type=Path, default=None, help="Optional path to save JSON audit report.")

    p_met = sub.add_parser("metrics", help="Compute 3D physical integration density & volumetric packing metrics from a layout JSON.")
    p_met.add_argument("layout_json", type=Path, help="Path to stackup_check-compatible assembly layout JSON.")
    p_met.add_argument("--output", type=Path, default=None, help="Optional path to save JSON metrics report.")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "metrics":
        if not args.layout_json.exists():
            print(json.dumps({"ok": False, "error": f"File not found: {args.layout_json}"}), file=sys.stderr)
            return 1
        layout = json.loads(args.layout_json.read_text(encoding="utf-8"))
        report = compute_physical_metrics(layout)
        text = json.dumps(report, ensure_ascii=False, indent=2)
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text, encoding="utf-8")
        print(text)
        return 0

    if args.command == "audit":
        if not args.spec_json.exists():
            print(json.dumps({"passed": False, "error": f"File not found: {args.spec_json}"}), file=sys.stderr)
            return 1
        spec = json.loads(args.spec_json.read_text(encoding="utf-8"))
        layout_ov = json.loads(args.layout.read_text(encoding="utf-8")) if args.layout else None
        report = run_full_audit(spec, layout_override=layout_ov)
        text = json.dumps(report, ensure_ascii=False, indent=2)
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text, encoding="utf-8")
        print(text)
        if not report["passed"]:
            return 1
        if args.strict and (report["summary"]["warning_count"] > 0 or report["decoupling_boundaries"].get("high_integration_conflict")):
            return 1
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
