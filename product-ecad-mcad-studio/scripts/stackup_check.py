#!/usr/bin/env python3
"""Pure-Python 3D physical stackup, KiCad coordinate mapping, and clearance checker.

All dimensions are in millimeters (mm) in a right-handed Z-up coordinate system.
Checks:
  1. KiCad 2D -> 3D Z-up coordinate transform (y_3d = -y_kicad, top/bottom orientation)
  2. 3D bounding-box interference / collision
  3. PCB surface seating gap & board penetration
  4. Minimum inter-component air gap (excluding allowed mating/thermal contacts)
  5. Thermal contact (requires_heatsink) and electrolytic-to-heat-source separation
  6. HV-to-LV electrical keep-out clearance and coil-to-PCB magnetic Z-clearance
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def kicad_to_3d_box(
    pcb: Dict[str, Any],
    kicad_pos_mm: List[float],
    bbox_mm: List[float],
    side: str = "top",
    kicad_rot_deg: float = 0.0,
) -> Dict[str, Any]:
    """Map a KiCad board-local component (X right, Y down) into 3D Z-up world AABB (mm)."""
    pcx, pcy, pcz = [float(v) for v in pcb["center_mm"]]
    pt = float(pcb["size_mm"][2])
    xk, yk = float(kicad_pos_mm[0]), float(kicad_pos_mm[1])
    bx, by, bz = float(bbox_mm[0]), float(bbox_mm[1]), float(bbox_mm[2])

    # Rotate XY footprint by kicad_rot_deg for conservative AABB
    rad = math.radians(kicad_rot_deg)
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    eff_x = bx * c + by * s
    eff_y = bx * s + by * c

    x_3d = pcx + xk
    y_3d = pcy - yk  # MANDATORY KiCad Y-down -> 3D Y-up flip

    side_l = side.strip().lower()
    if side_l == "top":
        z_min = pcz + pt / 2.0
        z_max = z_min + bz
        rot_x_deg = 0.0
        rot_z_deg = kicad_rot_deg
    elif side_l == "bottom":
        z_max = pcz - pt / 2.0
        z_min = z_max - bz
        rot_x_deg = 180.0
        rot_z_deg = -kicad_rot_deg
    else:
        raise ValueError(f"Unsupported PCB side '{side}' (must be 'top' or 'bottom')")

    return {
        "min_mm": [round(x_3d - eff_x / 2.0, 4), round(y_3d - eff_y / 2.0, 4), round(z_min, 4)],
        "max_mm": [round(x_3d + eff_x / 2.0, 4), round(y_3d + eff_y / 2.0, 4), round(z_max, 4)],
        "center_3d_mm": [round(x_3d, 4), round(y_3d, 4), round((z_min + z_max) / 2.0, 4)],
        "rot_3d_deg": [rot_x_deg, 0.0, rot_z_deg],
    }


def resolve_component_aabb(comp: Dict[str, Any], pcb_map: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    if "min_mm" in comp and "max_mm" in comp:
        mn = [float(v) for v in comp["min_mm"]]
        mx = [float(v) for v in comp["max_mm"]]
        return {
            "min_mm": mn,
            "max_mm": mx,
            "center_3d_mm": [round((mn[i] + mx[i]) / 2.0, 4) for i in range(3)],
            "rot_3d_deg": list(comp.get("rot_3d_deg") or [0.0, 0.0, 0.0]),
        }

    bbox = [float(v) for v in comp["bbox_mm"]]
    if "kicad_pos_mm" in comp:
        pcb_name = str(comp.get("pcb_name") or next(iter(pcb_map)))
        if pcb_name not in pcb_map:
            raise ValueError(f"Component '{comp['name']}' references unknown PCB '{pcb_name}'")
        return kicad_to_3d_box(
            pcb=pcb_map[pcb_name],
            kicad_pos_mm=comp["kicad_pos_mm"],
            bbox_mm=bbox,
            side=str(comp.get("side", "top")),
            kicad_rot_deg=float(comp.get("kicad_rot_deg", 0.0)),
        )

    pos = [float(v) for v in comp["pos_mm"]]
    origin = str(comp.get("origin", "bottom_center")).lower()
    if origin == "centroid":
        mn = [pos[0] - bbox[0] / 2.0, pos[1] - bbox[1] / 2.0, pos[2] - bbox[2] / 2.0]
        mx = [pos[0] + bbox[0] / 2.0, pos[1] + bbox[1] / 2.0, pos[2] + bbox[2] / 2.0]
    else:  # bottom_center (default)
        mn = [pos[0] - bbox[0] / 2.0, pos[1] - bbox[1] / 2.0, pos[2]]
        mx = [pos[0] + bbox[0] / 2.0, pos[1] + bbox[1] / 2.0, pos[2] + bbox[2]]
    return {
        "min_mm": [round(v, 4) for v in mn],
        "max_mm": [round(v, 4) for v in mx],
        "center_3d_mm": [round((mn[i] + mx[i]) / 2.0, 4) for i in range(3)],
        "rot_3d_deg": list(comp.get("rot_3d_deg") or [0.0, 0.0, 0.0]),
    }


def aabb_gap_and_overlap(a_min: List[float], a_max: List[float], b_min: List[float], b_max: List[float]) -> Tuple[float, List[float]]:
    """Return (euclidean_surface_distance_mm, [overlap_x, overlap_y, overlap_z]).

    If boxes penetrate on all 3 axes, distance is 0.0 and all 3 overlap values are > 0.
    """
    gaps = []
    overlaps = []
    for i in range(3):
        ov = min(a_max[i], b_max[i]) - max(a_min[i], b_min[i])
        overlaps.append(ov)
        gaps.append(max(0.0, -ov))
    dist = math.sqrt(gaps[0] ** 2 + gaps[1] ** 2 + gaps[2] ** 2)
    return dist, overlaps


def check_assembly(
    assembly: Dict[str, Any],
    min_clearance_mm: float = 1.5,
    max_seating_gap_mm: float = 0.5,
    hv_to_lv_keepout_mm: float = 6.0,
    electrolytic_to_heatsink_min_mm: float = 15.0,
    coil_to_pcb_min_z_mm: float = 16.0,
    interference_tol_mm: float = 0.05,
    heat_source_spacing_mm: float = 5.0,
    max_decoupling_dist_mm: float = 5.0,
) -> Dict[str, Any]:
    rules = assembly.get("rules") or {}
    min_clearance_mm = float(rules.get("min_clearance_mm", min_clearance_mm))
    max_seating_gap_mm = float(rules.get("max_seating_gap_mm", max_seating_gap_mm))
    hv_to_lv_keepout_mm = float(rules.get("hv_to_lv_keepout_mm", hv_to_lv_keepout_mm))
    electrolytic_to_heatsink_min_mm = float(rules.get("electrolytic_to_heatsink_min_mm", electrolytic_to_heatsink_min_mm))
    coil_to_pcb_min_z_mm = float(rules.get("coil_to_pcb_min_z_mm", coil_to_pcb_min_z_mm))
    heat_source_spacing_mm = float(rules.get("heat_source_spacing_mm", heat_source_spacing_mm))
    max_decoupling_dist_mm = float(rules.get("max_decoupling_dist_mm", max_decoupling_dist_mm))

    pcbs_in = assembly.get("pcbs") or ([] if "pcb" not in assembly else [assembly["pcb"]])
    pcb_map: Dict[str, Dict[str, Any]] = {}
    for p in pcbs_in:
        pname = str(p.get("name", "Main_PCB"))
        c = [float(v) for v in p["center_mm"]]
        s = [float(v) for v in p["size_mm"]]
        pcb_copy = dict(p)
        pcb_copy["name"] = pname
        pcb_copy["min_mm"] = [c[0] - s[0] / 2.0, c[1] - s[1] / 2.0, c[2] - s[2] / 2.0]
        pcb_copy["max_mm"] = [c[0] + s[0] / 2.0, c[1] + s[1] / 2.0, c[2] + s[2] / 2.0]
        pcb_map[pname] = pcb_copy

    resolved: List[Dict[str, Any]] = []
    for comp in assembly.get("components") or []:
        box = resolve_component_aabb(comp, pcb_map)
        item = dict(comp)
        item.update(box)
        resolved.append(item)

    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    # 1. Hard Enclosure Inner Cavity Containment, Port Cutouts, Structural Ribs & PCB Standoff Clearance
    cavity = assembly.get("enclosure_inner_mm")
    if cavity is None and isinstance(assembly.get("enclosure_outer_mm"), dict):
        outer = assembly["enclosure_outer_mm"]
        wt = assembly.get("wall_thickness_mm", 2.0)
        if isinstance(wt, (int, float)):
            wvec = [float(wt), float(wt), float(wt)]
        else:
            wvec = [float(wt[0]), float(wt[1]), float(wt[2])]
        cavity = {
            "min_mm": [float(outer["min_mm"][i]) + wvec[i] for i in range(3)],
            "max_mm": [float(outer["max_mm"][i]) - wvec[i] for i in range(3)],
        }

    port_openings: Dict[str, Dict[str, Any]] = {}
    for po in (assembly.get("port_openings") or []):
        if isinstance(po, dict) and po.get("id"):
            port_openings[str(po["id"])] = po

    if isinstance(cavity, dict) and "min_mm" in cavity and "max_mm" in cavity:
        cmin = [float(v) for v in cavity["min_mm"]]
        cmax = [float(v) for v in cavity["max_mm"]]

        # 1a. Verify every PCB itself fits strictly inside inner shell walls + underside standoff clearance
        min_standoff = float(rules.get("min_pcb_standoff_mm", 1.5))
        for pname, pcb in pcb_map.items():
            for axis_idx, axis_name in enumerate(["X", "Y", "Z"]):
                if pcb["min_mm"][axis_idx] < cmin[axis_idx] - interference_tol_mm:
                    errors.append(
                        {
                            "type": "enclosure_wall_clipping",
                            "parts": [pname],
                            "detail": f"PCB '{pname}' clips through -{axis_name} inner enclosure wall ({pcb['min_mm'][axis_idx]:.2f} < {cmin[axis_idx]:.2f} mm)",
                        }
                    )
                if pcb["max_mm"][axis_idx] > cmax[axis_idx] + interference_tol_mm:
                    errors.append(
                        {
                            "type": "enclosure_wall_clipping",
                            "parts": [pname],
                            "detail": f"PCB '{pname}' clips through +{axis_name} inner enclosure wall ({pcb['max_mm'][axis_idx]:.2f} > {cmax[axis_idx]:.2f} mm)",
                        }
                    )
            if not pcb.get("allow_flush_floor") and (pcb["min_mm"][2] - cmin[2]) < min_standoff - interference_tol_mm:
                errors.append(
                    {
                        "type": "pcb_underside_clipping",
                        "parts": [pname],
                        "clearance_mm": round(pcb["min_mm"][2] - cmin[2], 3),
                        "detail": f"PCB '{pname}' underside standoff ({pcb['min_mm'][2] - cmin[2]:.2f} mm) is below min_pcb_standoff_mm ({min_standoff:.2f} mm); THT leads/bottom SMT risk shorting or clipping floor.",
                    }
                )

        # 1b. Verify every electronic component stays strictly inside enclosure cavity (with controlled port-cutout alignment!)
        for item in resolved:
            if item.get("ignore_cavity"):
                continue
            po_id = item.get("port_opening")
            po = port_openings.get(str(po_id)) if po_id else None
            allowed_wall = str(po.get("wall", "")).upper() if po else ""  # e.g. "-X", "+X", "-Y", "+Y", "+Z", "-Z"
            wall_protrude = float(po.get("max_protrusion_mm", 0.5)) if po else 0.0

            for axis_idx, axis_name in enumerate(["X", "Y", "Z"]):
                lo_lim = cmin[axis_idx] - (wall_protrude if allowed_wall == f"-{axis_name}" else 0.0)
                hi_lim = cmax[axis_idx] + (wall_protrude if allowed_wall == f"+{axis_name}" else 0.0)
                if item["min_mm"][axis_idx] < lo_lim - interference_tol_mm:
                    errors.append(
                        {
                            "type": "enclosure_overflow",
                            "parts": [item["name"]],
                            "detail": f"{item['name']} clips through -{axis_name} inner cavity wall ({item['min_mm'][axis_idx]:.2f} < {lo_lim:.2f} mm)",
                        }
                    )
                if item["max_mm"][axis_idx] > hi_lim + interference_tol_mm:
                    errors.append(
                        {
                            "type": "enclosure_overflow",
                            "parts": [item["name"]],
                            "detail": f"{item['name']} clips through +{axis_name} inner cavity wall ({item['max_mm'][axis_idx]:.2f} > {hi_lim:.2f} mm)",
                        }
                    )

            # Verify port connector fits cleanly inside its declared CNC cutout window with perimeter clearance
            if po is not None and "window_min_mm" in po and "window_max_mm" in po:
                wmin = [float(v) for v in po["window_min_mm"]]
                wmax = [float(v) for v in po["window_max_mm"]]
                # Check the 2 tangential axes of the wall (skip the wall normal axis)
                skip_axis = {"X": 0, "Y": 1, "Z": 2}.get(allowed_wall.lstrip("+-"), -1)
                tangential_axes = [a for a in (0, 1, 2) if a != skip_axis]
                for idx_t, ax in enumerate(tangential_axes):
                    if item["min_mm"][ax] < wmin[idx_t] - interference_tol_mm or item["max_mm"][ax] > wmax[idx_t] + interference_tol_mm:
                        errors.append(
                            {
                                "type": "port_cutout_misaligned",
                                "parts": [item["name"], str(po_id)],
                                "detail": f"Port component {item['name']} exceeds cutout '{po_id}' window bounds on axis {'XYZ'[ax]} ([{item['min_mm'][ax]:.2f}, {item['max_mm'][ax]:.2f}] vs [{wmin[idx_t]:.2f}, {wmax[idx_t]:.2f}] mm).",
                            }
                        )

    # 1c. Verify internal enclosure ribs, bosses, divider walls, and guide rails do not clip components
    for struct in (assembly.get("enclosure_structures") or []):
        if not isinstance(struct, dict) or "min_mm" not in struct or "max_mm" not in struct:
            continue
        sname = str(struct.get("name", "Enclosure_Rib"))
        smin = [float(v) for v in struct["min_mm"]]
        smax = [float(v) for v in struct["max_mm"]]
        s_allowed = set(struct.get("allowed_contacts") or [])
        for item in resolved:
            if item["name"] in s_allowed or sname in set(item.get("allowed_contacts") or []):
                continue
            _, ov = aabb_gap_and_overlap(smin, smax, item["min_mm"], item["max_mm"])
            if ov[0] > interference_tol_mm and ov[1] > interference_tol_mm and ov[2] > interference_tol_mm:
                errors.append(
                    {
                        "type": "enclosure_wall_clipping",
                        "parts": [item["name"], sname],
                        "penetration_mm": [round(v, 4) for v in ov],
                        "detail": f"Component {item['name']} clips into enclosure structure '{sname}' (overlap X={ov[0]:.2f}, Y={ov[1]:.2f}, Z={ov[2]:.2f} mm).",
                    }
                )

    # 2. PCB surface seating check
    for item in resolved:
        mount = str(item.get("mount_surface", "pcb" if "kicad_pos_mm" in item else "chassis")).lower()
        if mount != "pcb" or not pcb_map:
            continue
        pcb_name = str(item.get("pcb_name") or next(iter(pcb_map)))
        pcb = pcb_map[pcb_name]
        side = str(item.get("side", "top")).lower()
        pcb_z_top = pcb["max_mm"][2]
        pcb_z_bot = pcb["min_mm"][2]

        if side == "top":
            gap = item["min_mm"][2] - pcb_z_top
            if gap < -interference_tol_mm:
                errors.append(
                    {
                        "type": "pcb_penetration",
                        "parts": [item["name"], pcb_name],
                        "gap_mm": round(gap, 4),
                        "detail": f"Top-side {item['name']} penetrates into {pcb_name} by {abs(gap):.3f} mm",
                    }
                )
            elif gap > max_seating_gap_mm:
                errors.append(
                    {
                        "type": "pcb_floating",
                        "parts": [item["name"], pcb_name],
                        "gap_mm": round(gap, 4),
                        "detail": f"Top-side {item['name']} floats {gap:.3f} mm above {pcb_name} (max {max_seating_gap_mm} mm)",
                    }
                )
        elif side == "bottom":
            gap = pcb_z_bot - item["max_mm"][2]
            if gap < -interference_tol_mm:
                errors.append(
                    {
                        "type": "pcb_penetration",
                        "parts": [item["name"], pcb_name],
                        "gap_mm": round(gap, 4),
                        "detail": f"Bottom-side {item['name']} penetrates into {pcb_name} by {abs(gap):.3f} mm",
                    }
                )
            elif gap > max_seating_gap_mm:
                errors.append(
                    {
                        "type": "pcb_floating",
                        "parts": [item["name"], pcb_name],
                        "gap_mm": round(gap, 4),
                        "detail": f"Bottom-side {item['name']} floats {gap:.3f} mm below {pcb_name} (max {max_seating_gap_mm} mm)",
                    }
                )

    # 3. Pairwise interference, clearance, HV/LV separation, and thermal keep-out
    for i in range(len(resolved)):
        a = resolved[i]
        a_contacts = set(a.get("allowed_contacts") or [])
        for j in range(i + 1, len(resolved)):
            b = resolved[j]
            b_contacts = set(b.get("allowed_contacts") or [])
            contact_allowed = (b["name"] in a_contacts) or (a["name"] in b_contacts)

            dist, ov = aabb_gap_and_overlap(a["min_mm"], a["max_mm"], b["min_mm"], b["max_mm"])
            if ov[0] > interference_tol_mm and ov[1] > interference_tol_mm and ov[2] > interference_tol_mm:
                errors.append(
                    {
                        "type": "interference",
                        "parts": [a["name"], b["name"]],
                        "penetration_mm": [round(v, 4) for v in ov],
                        "detail": (
                            f"3D collision between {a['name']} and {b['name']} "
                            f"(overlap X={ov[0]:.2f}, Y={ov[1]:.2f}, Z={ov[2]:.2f} mm)"
                        ),
                    }
                )
                continue

            if not contact_allowed and dist < min_clearance_mm:
                pair_min = min_clearance_mm
                # Allow touching between stacked sub-assembly pieces only if explicitly marked in allowed_contacts
                warnings.append(
                    {
                        "type": "tight_clearance",
                        "parts": [a["name"], b["name"]],
                        "distance_mm": round(dist, 4),
                        "min_required_mm": pair_min,
                        "detail": f"Clearance between {a['name']} and {b['name']} is {dist:.2f} mm (< {pair_min:.2f} mm)",
                    }
                )

            # HV vs LV separation (IPC-2221 keep-out)
            va = str(a.get("voltage_domain", "")).upper()
            vb = str(b.get("voltage_domain", "")).upper()
            if (va.startswith("HV") and vb.startswith("LV")) or (vb.startswith("HV") and va.startswith("LV")):
                if dist < hv_to_lv_keepout_mm:
                    errors.append(
                        {
                            "type": "hv_lv_clearance",
                            "parts": [a["name"], b["name"]],
                            "distance_mm": round(dist, 4),
                            "min_required_mm": hv_to_lv_keepout_mm,
                            "detail": (
                                f"HV-to-LV clearance violation between {a['name']} ({va}) and {b['name']} ({vb}): "
                                f"{dist:.2f} mm < {hv_to_lv_keepout_mm:.2f} mm"
                            ),
                        }
                    )

            # Heat-sensitive (e.g. electrolytic cap) vs heat source / heatsink
            a_hot = bool(a.get("heat_source")) or str(a.get("role", "")).lower() == "heatsink"
            b_hot = bool(b.get("heat_source")) or str(b.get("role", "")).lower() == "heatsink"
            a_sens = bool(a.get("heat_sensitive"))
            b_sens = bool(b.get("heat_sensitive"))
            if (a_hot and b_sens) or (b_hot and a_sens):
                if dist < electrolytic_to_heatsink_min_mm:
                    errors.append(
                        {
                            "type": "thermal_keepout",
                            "parts": [a["name"], b["name"]],
                            "distance_mm": round(dist, 4),
                            "min_required_mm": electrolytic_to_heatsink_min_mm,
                            "detail": (
                                f"Heat-sensitive component too close to heat source/heatsink "
                                f"({a['name']} <-> {b['name']}): {dist:.2f} mm < {electrolytic_to_heatsink_min_mm:.2f} mm"
                            ),
                        }
                    )

            # High-density thermal coupling check between two separate heat sources
            if bool(a.get("heat_source")) and bool(b.get("heat_source")) and not contact_allowed:
                shared_hs = bool(a_contacts & b_contacts)
                if not shared_hs and dist < heat_source_spacing_mm:
                    warnings.append(
                        {
                            "type": "thermal_coupling",
                            "parts": [a["name"], b["name"]],
                            "distance_mm": round(dist, 4),
                            "min_recommended_mm": heat_source_spacing_mm,
                            "detail": (
                                f"Heat sources {a['name']} and {b['name']} are {dist:.2f} mm apart (< {heat_source_spacing_mm:.2f} mm); "
                                "verify thermal coupling Tj rise or add a shared thermal bridge."
                            ),
                        }
                    )

    # 4. Heatsink contact check for power devices requiring heatsinking
    heatsinks = [c for c in resolved if str(c.get("role", "")).lower() == "heatsink"]
    for item in resolved:
        if item.get("requires_heatsink"):
            if not heatsinks:
                errors.append(
                    {
                        "type": "missing_heatsink",
                        "parts": [item["name"]],
                        "detail": f"{item['name']} requires a heatsink, but no component has role='heatsink'.",
                    }
                )
            else:
                best = min(
                    aabb_gap_and_overlap(item["min_mm"], item["max_mm"], hs["min_mm"], hs["max_mm"])[0]
                    for hs in heatsinks
                )
                if best > 1.0:
                    errors.append(
                        {
                            "type": "heatsink_gap",
                            "parts": [item["name"]],
                            "distance_mm": round(best, 4),
                            "detail": f"{item['name']} requires heatsink contact, but nearest heatsink is {best:.2f} mm away (> 1.0 mm).",
                        }
                    )

    # 5. Coil / ferrite magnetic vertical clearance above main PCB
    coils = [c for c in resolved if str(c.get("role", "")).lower() in ("coil", "ferrite", "coil_assembly")]
    for coil in coils:
        for pname, pcb in pcb_map.items():
            if pcb.get("role", "main_pcb") != "main_pcb" and pname.lower().startswith("ui"):
                continue
            z_gap = coil["min_mm"][2] - pcb["max_mm"][2]
            if z_gap < coil_to_pcb_min_z_mm:
                errors.append(
                    {
                        "type": "magnetic_coil_pcb_clearance",
                        "parts": [coil["name"], pname],
                        "z_gap_mm": round(z_gap, 4),
                        "min_required_mm": coil_to_pcb_min_z_mm,
                        "detail": f"Coil/ferrite assembly {coil['name']} is only {z_gap:.2f} mm above {pname} (< {coil_to_pcb_min_z_mm:.2f} mm).",
                    }
                )

    # 6. High-density decoupling capacitor loop-proximity check (opt-in via 'decouples_ref')
    resolved_by_name = {c["name"]: c for c in resolved}
    for item in resolved:
        target_ref = item.get("decouples_ref")
        if not target_ref or str(target_ref) not in resolved_by_name:
            continue
        tgt = resolved_by_name[str(target_ref)]
        gx = max(0.0, max(item["min_mm"][0], tgt["min_mm"][0]) - min(item["max_mm"][0], tgt["max_mm"][0]))
        gy = max(0.0, max(item["min_mm"][1], tgt["min_mm"][1]) - min(item["max_mm"][1], tgt["max_mm"][1]))
        xy_dist = math.sqrt(gx * gx + gy * gy)
        if xy_dist > max_decoupling_dist_mm:
            warnings.append(
                {
                    "type": "decoupling_distance",
                    "parts": [item["name"], tgt["name"]],
                    "xy_distance_mm": round(xy_dist, 4),
                    "max_recommended_mm": max_decoupling_dist_mm,
                    "detail": (
                        f"Decoupling cap {item['name']} is {xy_dist:.2f} mm XY from {tgt['name']} "
                        f"(> {max_decoupling_dist_mm:.2f} mm); move closer or place on bottom side under IC to minimize loop inductance."
                    ),
                }
            )

    # 7. DFT test-point vertical probe-column access check (opt-in via role='test_point' or dft_required=true)
    for tp in resolved:
        if str(tp.get("role", "")).lower() != "test_point" and not tp.get("dft_required"):
            continue
        tp_side = str(tp.get("side", "top")).lower()
        for other in resolved:
            if other["name"] == tp["name"]:
                continue
            ov_x = min(tp["max_mm"][0], other["max_mm"][0]) - max(tp["min_mm"][0], other["min_mm"][0])
            ov_y = min(tp["max_mm"][1], other["max_mm"][1]) - max(tp["min_mm"][1], other["min_mm"][1])
            if ov_x <= interference_tol_mm or ov_y <= interference_tol_mm:
                continue
            blocked = (
                (tp_side == "top" and other["min_mm"][2] >= tp["max_mm"][2] - interference_tol_mm)
                or (tp_side == "bottom" and other["max_mm"][2] <= tp["min_mm"][2] + interference_tol_mm)
            )
            if blocked:
                errors.append(
                    {
                        "type": "dft_access_blocked",
                        "parts": [tp["name"], other["name"]],
                        "detail": f"DFT probe access to {tp['name']} ({tp_side} side) is obstructed vertically by {other['name']}.",
                    }
                )

    # 8. Formula-based physical integration density metrics
    total_pcb_area = sum(max(0.0, float(p["size_mm"][0]) * float(p["size_mm"][1])) for p in pcb_map.values())
    total_pcb_vol = sum(max(0.0, float(p["size_mm"][0]) * float(p["size_mm"][1]) * float(p["size_mm"][2])) for p in pcb_map.values())
    top_area, bot_area, top_n, bot_n, total_comp_vol = 0.0, 0.0, 0, 0, 0.0
    power_known, total_power_w = False, 0.0
    for item in resolved:
        dx = max(0.0, item["max_mm"][0] - item["min_mm"][0])
        dy = max(0.0, item["max_mm"][1] - item["min_mm"][1])
        dz = max(0.0, item["max_mm"][2] - item["min_mm"][2])
        total_comp_vol += dx * dy * dz
        mount = str(item.get("mount_surface", "pcb" if "kicad_pos_mm" in item else "chassis")).lower()
        if mount == "pcb":
            if str(item.get("side", "top")).lower() == "bottom":
                bot_area += dx * dy
                bot_n += 1
            else:
                top_area += dx * dy
                top_n += 1
        if item.get("power_dissipation_w") is not None:
            power_known = True
            total_power_w += float(item["power_dissipation_w"])

    cavity_vol: Optional[float] = None
    vol_packing: Optional[float] = None
    if isinstance(cavity, dict) and "min_mm" in cavity and "max_mm" in cavity:
        cmin_v = [float(v) for v in cavity["min_mm"]]
        cmax_v = [float(v) for v in cavity["max_mm"]]
        cavity_vol = max(0.0, (cmax_v[0] - cmin_v[0]) * (cmax_v[1] - cmin_v[1]) * (cmax_v[2] - cmin_v[2]))
        if cavity_vol > 0:
            vol_packing = round((total_comp_vol + total_pcb_vol) / cavity_vol, 4)

    integration_metrics = {
        "total_pcb_area_mm2": round(total_pcb_area, 2),
        "top_footprint_area_mm2": round(top_area, 2),
        "bottom_footprint_area_mm2": round(bot_area, 2),
        "double_sided_smt": top_n > 0 and bot_n > 0,
        "pcb_top_fill_ratio": round(top_area / total_pcb_area, 4) if total_pcb_area > 0 else None,
        "pcb_bottom_fill_ratio": round(bot_area / total_pcb_area, 4) if total_pcb_area > 0 else None,
        "total_component_volume_mm3": round(total_comp_vol, 2),
        "enclosure_inner_volume_mm3": round(cavity_vol, 2) if cavity_vol is not None else None,
        "volumetric_packing_ratio": vol_packing,
        "pcb_power_density_w_per_cm2": round(total_power_w / (total_pcb_area / 100.0), 4) if (power_known and total_pcb_area > 0) else "not_evaluated",
    }

    return {
        "passed": len(errors) == 0,
        "summary": {
            "component_count": len(resolved),
            "pcb_count": len(pcb_map),
            "error_count": len(errors),
            "warning_count": len(warnings),
        },
        "integration_metrics": integration_metrics,
        "errors": errors,
        "warnings": warnings,
        "resolved_components": [
            {
                "name": c["name"],
                "min_mm": c["min_mm"],
                "max_mm": c["max_mm"],
                "center_3d_mm": c["center_3d_mm"],
                "rot_3d_deg": c["rot_3d_deg"],
            }
            for c in resolved
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stackup_check.py",
        description="Check 3D bounding-box interference, PCB seating, KiCad Y-flip mapping, thermal keep-outs, and HV/LV clearances.",
    )
    parser.add_argument("assembly_json", type=Path, help="Path to assembly stackup JSON file (units in mm).")
    parser.add_argument("--min-clearance", type=float, default=1.5, help="Min non-contact air gap in mm (default: 1.5)")
    parser.add_argument("--max-seating-gap", type=float, default=0.5, help="Max PCB seating gap in mm (default: 0.5)")
    parser.add_argument("--hv-lv-keepout", type=float, default=6.0, help="Min HV-to-LV separation in mm (default: 6.0)")
    parser.add_argument(
        "--thermal-keepout",
        type=float,
        default=15.0,
        help="Min electrolytic/heat-sensitive to heatsink distance in mm (default: 15.0)",
    )
    parser.add_argument(
        "--coil-pcb-clearance",
        type=float,
        default=16.0,
        help="Min coil/ferrite Z clearance above main PCB in mm (default: 16.0)",
    )
    parser.add_argument("--output", type=Path, default=None, help="Optional JSON report output file.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.assembly_json.exists():
        print(json.dumps({"passed": False, "error": f"File not found: {args.assembly_json}"}), file=sys.stderr)
        return 1

    assembly = json.loads(args.assembly_json.read_text(encoding="utf-8"))
    report = check_assembly(
        assembly,
        min_clearance_mm=args.min_clearance,
        max_seating_gap_mm=args.max_seating_gap,
        hv_to_lv_keepout_mm=args.hv_lv_keepout,
        electrolytic_to_heatsink_min_mm=args.thermal_keepout,
        coil_to_pcb_min_z_mm=args.coil_pcb_clearance,
    )
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(text)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
