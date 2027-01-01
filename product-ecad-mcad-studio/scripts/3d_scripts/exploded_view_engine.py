#!/usr/bin/env python3
"""Reusable Multi-Axis 3D Exploded-View Decomposition Engine & Mechanical Kinematics bmesh Toolkit (v3.0.0).

Pure-Python core (`compute_collision_free_offsets`) runs with zero third-party dependencies for unit testing
and deterministic layout calculation. Blender functions (`apply_exploded_offsets`, `build_dashed_trace_lines`,
`frame_exploded_camera`, and mechanical primitives: helical springs, torsion springs, DIN 82 diamond knurling,
helical screw threads, and elastomer O-rings) execute inside Blender 4.x / 5.x (`bpy`).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001


def _norm3(v: Sequence[float]) -> Tuple[float, float, float]:
    x, y, z = float(v[0]), float(v[1]), float(v[2])
    n = math.sqrt(x * x + y * y + z * z)
    if n < 1e-9:
        return (0.0, 0.0, 1.0)
    return (x / n, y / n, z / n)


def _dot3(a: Sequence[float], b: Sequence[float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _axis_key(v: Tuple[float, float, float]) -> Tuple[int, int, int]:
    return (int(round(v[0] * 100)), int(round(v[1] * 100)), int(round(v[2] * 100)))


def compute_collision_free_offsets(
    parts_spec: List[Dict[str, Any]],
    intra_gap_mm: float = 8.0,
    inter_group_multiplier: float = 2.1,
    compression_mode: str = "standard",
) -> Dict[str, Any]:
    """Deterministically compute hierarchical, collision-free multi-axis 3D explosion offsets.

    compression_mode:
      - 'standard'       : Classic v3.0 spacing using caller's intra_gap_mm & inter_group_multiplier.
      - 'tight_editorial': Portfolio domino-nesting compression matching flagship Sony/Maxi-Cosi teardowns
                           (tighter intra gaps & crisp 1.45-1.65x group rhythm, still guaranteed 0 overlap).

    Each item in `parts_spec`:
      - id: str (unique part or sub-assembly identifier)
      - group: str (functional subassembly group id; group transitions get `inter_group_multiplier * intra_gap_mm`)
      - axis: [ax, ay, az] (explosion direction vector; [0,0,0] or order==0 stays anchored)
      - order: float (0 = anchor, >0 = disassembly step rank outward along `axis`)
      - center_mm: [cx, cy, cz] (assembled 3D center in mm)
      - span_mm: float (part's full physical extent along `axis` in mm)
      - gap_scale: optional float (default 1.0; use 0.55-0.70 for tiny O-rings, pins, grommets, springs)
      - anchor_seat_mm: optional [sx, sy, sz] (exact mating seat point for ISO dashed trace line)
    """
    if compression_mode == "tight_editorial":
        intra_gap_mm = min(float(intra_gap_mm), max(3.5, float(intra_gap_mm) * 0.58))
        inter_group_multiplier = min(float(inter_group_multiplier), 1.55)

    anchors = [p for p in parts_spec if float(p.get("order", 0.0)) <= 0.0]
    by_axis: Dict[Tuple[int, int, int], List[Dict[str, Any]]] = {}
    axis_vecs: Dict[Tuple[int, int, int], Tuple[float, float, float]] = {}

    offsets: Dict[str, Dict[str, Any]] = {}
    for a in anchors:
        c = [float(v) for v in a["center_mm"]]
        offsets[a["id"]] = {
            "id": a["id"],
            "group": str(a.get("group", "core")),
            "axis": [0.0, 0.0, 0.0],
            "order": 0.0,
            "offset_mm": [0.0, 0.0, 0.0],
            "exploded_center_mm": c,
            "trace_segment_mm": None,
        }

    for p in parts_spec:
        if float(p.get("order", 0.0)) <= 0.0:
            continue
        ax = _norm3(p.get("axis", (0.0, 0.0, 1.0)))
        ak = _axis_key(ax)
        axis_vecs[ak] = ax
        by_axis.setdefault(ak, []).append(p)

    overlap_count = 0
    for ak, items in by_axis.items():
        ax = axis_vecs[ak]
        items_sorted = sorted(items, key=lambda x: float(x["order"]))
        # Determine anchor boundary along this explosion axis so the first extracted part clears the anchor cleanly
        anchor_front = None
        for a in anchors:
            ac = [float(v) for v in a["center_mm"]]
            aspan = float(a.get("axis_spans_mm", {}).get(f"{ak[0]},{ak[1]},{ak[2]}", a.get("span_mm", 0.0)))
            proj_front = _dot3(ac, ax) + aspan * 0.5
            if anchor_front is None or proj_front > anchor_front:
                anchor_front = proj_front

        prev_front = anchor_front
        prev_group = str(anchors[0].get("group", "core")) if anchors else None
        placed_intervals: List[Tuple[float, float]] = []

        for item in items_sorted:
            c = [float(v) for v in item["center_mm"]]
            span = max(0.2, float(item.get("span_mm", 4.0)))
            grp = str(item.get("group", "default"))
            gscale = float(item.get("gap_scale", 1.0))
            base_gap = intra_gap_mm * (inter_group_multiplier if (prev_group is not None and grp != prev_group) else 1.0)
            req_gap = max(1.0, base_gap * gscale)

            cur_proj = _dot3(c, ax)
            cur_rear = cur_proj - span * 0.5
            if prev_front is None:
                shift = req_gap
            else:
                needed_rear = prev_front + req_gap
                shift = max(req_gap * 0.5, needed_rear - cur_rear)

            # Ensure strictly non-overlapping interval along this axis
            new_rear = cur_rear + shift
            new_front = new_rear + span
            for iv_lo, iv_hi in placed_intervals:
                if not (new_front <= iv_lo - 1e-6 or new_rear >= iv_hi + 1e-6):
                    overlap_count += 1
            placed_intervals.append((new_rear, new_front))

            dx, dy, dz = ax[0] * shift, ax[1] * shift, ax[2] * shift
            exp_c = [round(c[0] + dx, 4), round(c[1] + dy, 4), round(c[2] + dz, 4)]
            seat = [float(v) for v in (item.get("anchor_seat_mm") or c)]
            offsets[item["id"]] = {
                "id": item["id"],
                "group": grp,
                "axis": [round(ax[0], 4), round(ax[1], 4), round(ax[2], 4)],
                "order": float(item["order"]),
                "shift_mm": round(shift, 4),
                "offset_mm": [round(dx, 4), round(dy, 4), round(dz, 4)],
                "exploded_center_mm": exp_c,
                "trace_segment_mm": [seat, exp_c],
            }
            prev_front = new_front
            prev_group = grp

    groups = sorted({v["group"] for v in offsets.values()})
    return {
        "ok": overlap_count == 0,
        "summary": {
            "part_count": len(offsets),
            "group_count": len(groups),
            "axis_count": len(by_axis),
            "overlap_count": overlap_count,
            "intra_gap_mm": intra_gap_mm,
            "inter_group_multiplier": inter_group_multiplier,
            "compression_mode": compression_mode,
        },
        "offsets": offsets,
    }


# ---------------------------------------------------------------------------
# v5.1.0 Assemble-First (t = 0) Physical Containment & Mating Gate (Pure Python)
# ---------------------------------------------------------------------------

def verify_assembled_t0_containment(
    enclosure_zones: Dict[str, Dict[str, Sequence[float]]],
    parts_aabb: Sequence[Dict[str, Any]],
    disallowed_overlaps: Optional[Sequence[Tuple[str, str]]] = None,
    tolerance_mm: float = 0.5,
) -> Dict[str, Any]:
    """Verify at t = 0 (assembled state) that every internal part fits strictly inside its
    declared enclosure cavity, every mating part matches its partner footprint, and zero
    disallowed internal collisions occur. Runs in pure Python with zero bpy dependency."""
    axes = ("X", "Y", "Z")
    errors: List[Dict[str, Any]] = []
    margins: Dict[str, Dict[str, float]] = {}

    parts_by_id: Dict[str, Dict[str, Any]] = {}
    for p in parts_aabb:
        pid = str(p["id"])
        parts_by_id[pid] = {
            "min_mm": [float(v) for v in p["min_mm"]],
            "max_mm": [float(v) for v in p["max_mm"]],
            "zone": p.get("zone"),
            "mating_partner": p.get("mating_partner"),
            "mating_axes": tuple(int(a) for a in p.get("mating_axes", (0, 1))),
            "max_footprint_mismatch_mm": float(p.get("max_footprint_mismatch_mm", 4.0)),
        }

    # 1. Strict 3-axis enclosure cavity containment
    for pid, pinfo in parts_by_id.items():
        zname = pinfo["zone"]
        if not zname:
            continue
        if zname not in enclosure_zones:
            errors.append({"type": "unknown_zone", "part": pid, "zone": zname})
            continue
        zmin = [float(v) for v in enclosure_zones[zname]["min_mm"]]
        zmax = [float(v) for v in enclosure_zones[zname]["max_mm"]]
        pmin, pmax = pinfo["min_mm"], pinfo["max_mm"]
        p_margins: Dict[str, float] = {}
        for i, ax in enumerate(axes):
            lo_gap = pmin[i] - zmin[i]
            hi_gap = zmax[i] - pmax[i]
            p_margins[f"{ax}_min"] = round(lo_gap, 2)
            p_margins[f"{ax}_max"] = round(hi_gap, 2)
            if lo_gap < -tolerance_mm:
                errors.append({
                    "type": "enclosure_overflow",
                    "part": pid,
                    "zone": zname,
                    "axis": f"-{ax}",
                    "overflow_mm": round(-lo_gap, 2),
                })
            if hi_gap < -tolerance_mm:
                errors.append({
                    "type": "enclosure_overflow",
                    "part": pid,
                    "zone": zname,
                    "axis": f"+{ax}",
                    "overflow_mm": round(-hi_gap, 2),
                })
        margins[pid] = p_margins

    # 2. Mating footprint alignment (e.g., slide-on battery pack vs flared battery shoe)
    for pid, pinfo in parts_by_id.items():
        partner_id = pinfo["mating_partner"]
        if not partner_id:
            continue
        if partner_id in enclosure_zones:
            ref = enclosure_zones[partner_id]
        elif partner_id in parts_by_id:
            ref = parts_by_id[partner_id]
        else:
            errors.append({"type": "unknown_mating_partner", "part": pid, "partner": partner_id})
            continue
        rmin = [float(v) for v in ref["min_mm"]]
        rmax = [float(v) for v in ref["max_mm"]]
        pmin, pmax = pinfo["min_mm"], pinfo["max_mm"]
        max_mm = pinfo["max_footprint_mismatch_mm"]
        for i in pinfo["mating_axes"]:
            ax = axes[i]
            lo_diff = abs(pmin[i] - rmin[i])
            hi_diff = abs(pmax[i] - rmax[i])
            span_diff = abs((pmax[i] - pmin[i]) - (rmax[i] - rmin[i]))
            worst = max(lo_diff, hi_diff, span_diff)
            if worst > max_mm + tolerance_mm:
                errors.append({
                    "type": "mating_footprint_mismatch",
                    "part": pid,
                    "partner": partner_id,
                    "axis": ax,
                    "mismatch_mm": round(worst, 2),
                    "allowed_mm": round(max_mm, 2),
                })

    # 3. Disallowed pairwise internal collisions
    pairs = list(disallowed_overlaps or [])
    for id_a, id_b in pairs:
        if id_a not in parts_by_id or id_b not in parts_by_id:
            continue
        amin, amax = parts_by_id[id_a]["min_mm"], parts_by_id[id_a]["max_mm"]
        bmin, bmax = parts_by_id[id_b]["min_mm"], parts_by_id[id_b]["max_mm"]
        ox = min(amax[0], bmax[0]) - max(amin[0], bmin[0])
        oy = min(amax[1], bmax[1]) - max(amin[1], bmin[1])
        oz = min(amax[2], bmax[2]) - max(amin[2], bmin[2])
        if ox > tolerance_mm and oy > tolerance_mm and oz > tolerance_mm:
            errors.append({
                "type": "internal_collision",
                "parts": [id_a, id_b],
                "overlap_mm": [round(ox, 2), round(oy, 2), round(oz, 2)],
            })

    return {
        "ok": len(errors) == 0,
        "error_count": len(errors),
        "errors": errors,
        "part_margins_mm": margins,
        "summary": {
            "zones_checked": len(enclosure_zones),
            "parts_checked": len(parts_aabb),
            "overlap_pairs_checked": len(pairs),
        },
    }


# ---------------------------------------------------------------------------
# Blender 4.x / 5.x Scene Application, ISO Dashed Trace Lines & Auto-Framing
# ---------------------------------------------------------------------------

def _require_bpy():
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Vector  # type: ignore
    return bpy, bmesh, Matrix, Vector


def extract_blender_subassembly_aabbs_mm(
    subassembly_groups: Dict[str, Sequence[Any]],
) -> Dict[str, Dict[str, List[float]]]:
    """Extract world-space AABBs in mm for each named subassembly group at current pose (call at t=0)."""
    bpy, _, _, Vector = _require_bpy()
    bpy.context.view_layer.update()
    result: Dict[str, Dict[str, List[float]]] = {}
    for gid, objs in subassembly_groups.items():
        pts = [
            obj.matrix_world @ Vector(corner)
            for obj in objs
            if obj is not None and getattr(obj, "type", None) == "MESH"
            for corner in obj.bound_box
        ]
        if not pts:
            continue
        result[gid] = {
            "min_mm": [round(min(p.x for p in pts) * 1000.0, 3), round(min(p.y for p in pts) * 1000.0, 3), round(min(p.z for p in pts) * 1000.0, 3)],
            "max_mm": [round(max(p.x for p in pts) * 1000.0, 3), round(max(p.y for p in pts) * 1000.0, 3), round(max(p.z for p in pts) * 1000.0, 3)],
        }
    return result


def create_subassembly_pivots(
    subassembly_groups: Dict[str, Sequence[Any]],
    col,
) -> Tuple[Dict[str, Any], Dict[str, Tuple[float, float, float]]]:
    """Parent each subassembly's meshes to a named Empty pivot anchored at its t=0 AABB center
    while preserving world transforms exactly."""
    bpy, _, _, Vector = _require_bpy()
    bpy.context.view_layer.update()
    pivots: Dict[str, Any] = {}
    saved_t0: Dict[str, Tuple[float, float, float]] = {}
    for gid, objs in subassembly_groups.items():
        meshes = [o for o in objs if o is not None and getattr(o, "type", None) == "MESH"]
        if not meshes:
            continue
        pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        cx = 0.5 * (min(p.x for p in pts) + max(p.x for p in pts))
        cy = 0.5 * (min(p.y for p in pts) + max(p.y for p in pts))
        cz = 0.5 * (min(p.z for p in pts) + max(p.z for p in pts))
        empty = bpy.data.objects.new(f"Pivot_{gid}", None)
        empty.empty_display_type = "PLAIN_AXES"
        empty.empty_display_size = 0.015
        col.objects.link(empty)
        empty.location = (cx, cy, cz)
        bpy.context.view_layer.update()
        inv = empty.matrix_world.inverted()
        for o in objs:
            if o is None or o == empty:
                continue
            mw = o.matrix_world.copy()
            o.parent = empty
            o.matrix_parent_inverse = inv
            o.matrix_world = mw
        pivots[gid] = empty
        saved_t0[gid] = (float(cx), float(cy), float(cz))
    bpy.context.view_layer.update()
    return pivots, saved_t0


def set_explosion_factor(
    pivots_map: Dict[str, Any],
    saved_t0_locations: Dict[str, Tuple[float, float, float]],
    explosion_vectors_mm: Dict[str, Sequence[float]],
    t: float,
) -> None:
    """Deterministically set subassembly pivots to `loc_t0 + vec_mm * (t * MM)`.
    t=0.0 restores exact intact assembly; t=1.0 applies full exploded displacement with ZERO rescaling."""
    bpy, _, _, _ = _require_bpy()
    tf = float(t)
    for gid, empty in pivots_map.items():
        if empty is None or gid not in saved_t0_locations:
            continue
        bx, by, bz = saved_t0_locations[gid]
        vx, vy, vz = explosion_vectors_mm.get(gid, (0.0, 0.0, 0.0))
        empty.location = (bx + float(vx) * tf * MM, by + float(vy) * tf * MM, bz + float(vz) * tf * MM)
    bpy.context.view_layer.update()


def apply_exploded_offsets(offsets_map: Dict[str, Dict[str, Any]], obj_map: Dict[str, Any]) -> Dict[str, Tuple[float, float, float]]:
    """Displace Blender objects/empties non-destructively and return original world locations for instant reset."""
    saved: Dict[str, Tuple[float, float, float]] = {}
    for pid, info in offsets_map.items():
        obj = obj_map.get(pid)
        if obj is None:
            continue
        saved[pid] = (float(obj.location.x), float(obj.location.y), float(obj.location.z))
        dx, dy, dz = info["offset_mm"]
        obj.location = (
            obj.location.x + dx * MM,
            obj.location.y + dy * MM,
            obj.location.z + dz * MM,
        )
    return saved


def restore_assembled_positions(saved_locations: Dict[str, Tuple[float, float, float]], obj_map: Dict[str, Any]) -> None:
    for pid, loc in saved_locations.items():
        obj = obj_map.get(pid)
        if obj is not None:
            obj.location = loc


def set_exploded_shadow_casting(objects: Sequence[Any], cast_shadows: bool = False) -> None:
    """Suppress cast shadows on elevated floating exploded parts so upper shells never drop dark blotches onto lower PCBs."""
    for obj in objects:
        if obj is None or getattr(obj, "type", None) != "MESH":
            continue
        if hasattr(obj, "visible_shadow"):
            obj.visible_shadow = bool(cast_shadows)


def build_dashed_trace_lines(
    segments_mm: List[Tuple[Sequence[float], Sequence[float]]],
    col,
    mat,
    name: str = "Explode_ISO_TraceLines",
    radius_mm: float = 0.16,
    dash_mm: float = 2.4,
    gap_mm: float = 1.8,
):
    """Build crisp physical 3D ISO-style dashed alignment centerlines connecting exploded parts back to seats."""
    bpy, bmesh, Matrix, Vector = _require_bpy()
    bm = bmesh.new()
    step = dash_mm + gap_mm
    for p0_mm, p1_mm in segments_mm:
        v0 = Vector((float(p0_mm[0]), float(p0_mm[1]), float(p0_mm[2])))
        v1 = Vector((float(p1_mm[0]), float(p1_mm[1]), float(p1_mm[2])))
        dv = v1 - v0
        dist = dv.length
        if dist < 0.8:
            continue
        u = dv.normalized()
        q = Vector((0.0, 0.0, 1.0)).rotation_difference(u).to_matrix().to_4x4()
        t = 0.6
        while t < dist - 0.6:
            dlen = min(dash_mm, dist - 0.4 - t)
            if dlen < 0.35:
                break
            mid = (v0 + u * (t + dlen * 0.5)) * MM
            ret = bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=8,
                radius1=radius_mm * MM, radius2=radius_mm * MM, depth=dlen * MM,
            )
            bmesh.ops.transform(bm, matrix=Matrix.Translation(mid) @ q, verts=ret["verts"])
            t += step
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    if mat is not None:
        obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def compute_camera_fit_for_objects(
    objects: List[Any],
    view_dir: Sequence[float] = (0.35, -0.82, 0.45),
    lens_mm: float = 95.0,
    res_x: int = 1600,
    res_y: int = 1200,
    margin: float = 0.14,
) -> Tuple[Tuple[float, float, float], Tuple[float, float, float]]:
    """Compute exact camera (location, target) in meters so ALL visible objects fit inside frame with `margin`."""
    bpy, _, _, Vector = _require_bpy()
    bpy.context.view_layer.update()
    pts: List[Any] = []
    for obj in objects:
        if obj.type != "MESH" or obj.hide_render:
            continue
        mw = obj.matrix_world
        for corner in obj.bound_box:
            pts.append(mw @ Vector(corner))
    if not pts:
        return ((0.3, -0.4, 0.25), (0.0, 0.0, 0.05))

    vd = Vector(view_dir).normalized()
    # Camera looks from target + vd*dist toward target -> forward = -vd
    fwd = -vd
    world_up = Vector((0.0, 0.0, 1.0)) if abs(fwd.z) < 0.96 else Vector((0.0, 1.0, 0.0))
    right = fwd.cross(world_up).normalized()
    up = right.cross(fwd).normalized()

    xs = [p.dot(right) for p in pts]
    ys = [p.dot(up) for p in pts]
    zs = [p.dot(vd) for p in pts]

    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    cz = 0.5 * (min(zs) + max(zs))
    target = right * cx + up * cy + vd * cz

    half_w = 0.5 * (max(xs) - min(xs))
    half_h = 0.5 * (max(ys) - min(ys))
    half_d = 0.5 * (max(zs) - min(zs))

    sensor_w = 36.0
    aspect = float(res_x) / float(res_y)
    sensor_h = sensor_w / aspect
    tan_hx = (sensor_w * 0.5) / lens_mm
    tan_hy = (sensor_h * 0.5) / lens_mm
    fill = max(0.45, 1.0 - 2.0 * margin)

    dist_x = half_w / (tan_hx * fill) + half_d
    dist_y = half_h / (tan_hy * fill) + half_d
    dist = max(dist_x, dist_y, 0.08)
    loc = target + vd * dist
    return ((loc.x, loc.y, loc.z), (target.x, target.y, target.z))


def setup_exploded_studio_stage(
    scene,
    center_m: Sequence[float] = (0.0, 0.0, 0.05),
    span_m: float = 0.35,
    hdri_path: Optional[Path] = None,
    exposure: float = -0.35,
    backdrop_color: Tuple[float, float, float, float] = (0.075, 0.082, 0.095, 1.0),
    floor_z_override: Optional[float] = None,
) -> None:
    """Build a scale-adaptive seamless studio cyclorama & proportional 3-point softbox rig so tall/wide exploded
    views NEVER hit finite floor edges, black voids, or unlit upper tiers!"""
    bpy, bmesh, _, Vector = _require_bpy()
    import export_scene

    # Clean old 99_Studio_Rig if present
    old_rig = bpy.data.collections.get("99_Studio_Rig")
    if old_rig is not None:
        for obj in list(old_rig.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old_rig)

    col = bpy.data.collections.new("99_Studio_Rig")
    scene.collection.children.link(col)

    # World background: balanced neutral-cool studio HDRI or soft lit dome (never pitch black!)
    export_scene.setup_world_studio_hdri(scene, hdri_path=hdri_path, strength=0.42 if hdri_path else 0.55, rotation_z_deg=45.0, rotation_x_deg=18.0)

    for view_name in ("AgX", "Filmic", "Standard"):
        try:
            scene.view_settings.view_transform = view_name
            break
        except TypeError:
            continue
    for look_name in ("AgX - Medium High Contrast", "AgX - Base Contrast", "None"):
        try:
            scene.view_settings.look = look_name
            break
        except TypeError:
            continue
    scene.view_settings.exposure = exposure

    if hasattr(scene, "cycles"):
        scene.cycles.max_bounces = 8
        scene.cycles.diffuse_bounces = 4
        scene.cycles.glossy_bounces = 6
        scene.cycles.transmission_bounces = 6

    cx, cy, cz = float(center_m[0]), float(center_m[1]), float(center_m[2])
    s = max(0.18, float(span_m))

    # Huge smooth seamless curved L-sweep cyclorama studio backdrop (NO flat-clamp horizon crease, NO pitch-black void!)
    bm = bmesh.new()
    floor_z = float(floor_z_override) if floor_z_override is not None else min(-0.001, cz - s * 0.62)
    r_arc = s * 2.2
    y_back = cy + s * 3.8
    y_front = cy - s * 6.5
    z_top = cz + s * 5.2
    half_w = s * 8.0

    # Smooth profile along Y-Z: flat front floor -> big quarter-circle seamless cove -> tall vertical wall -> forward ceiling canopy
    prof_yz: List[Tuple[float, float]] = [(y_front, floor_z), (y_back - r_arc, floor_z)]
    for k in range(1, 17):
        ang = -math.pi * 0.5 + (math.pi * 0.5) * (k / 16.0)
        prof_yz.append((y_back - r_arc + r_arc * math.cos(ang), floor_z + r_arc + r_arc * math.sin(ang)))
    prof_yz.append((y_back, z_top))
    prof_yz.append((y_front, z_top))

    rows = []
    for yp, zp in prof_yz:
        rows.append([
            bm.verts.new((cx - half_w, yp, zp)),
            bm.verts.new((cx, yp, zp)),
            bm.verts.new((cx + half_w, yp, zp)),
        ])
    for i in range(len(rows) - 1):
        for j in range(2):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    mesh = bpy.data.meshes.new("Seamless_Cyclorama_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    cyc = bpy.data.objects.new("Seamless_Studio_Cyclorama", mesh)
    col.objects.link(cyc)
    cmat = bpy.data.materials.new("Mat_Seamless_Cyclorama")
    cmat.use_nodes = True
    bsdf = next(n for n in cmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = backdrop_color
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    cyc.data.materials.append(cmat)

    def _add_softbox(name: str, offset_mul: Tuple[float, float, float], size_x: float, size_y: float, energy: float, color: Tuple[float, float, float], spread_deg: float = 82.0, aim_target: Optional[Tuple[float, float, float]] = None):
        ld = bpy.data.lights.new(name=f"{name}_Data", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = size_x * s
        ld.size_y = size_y * s
        ld.energy = energy * (s * s) * 18.0
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        col.objects.link(lo)
        lo.location = (cx + offset_mul[0] * s, cy + offset_mul[1] * s, cz + offset_mul[2] * s)
        tgt_v = Vector(aim_target) if aim_target is not None else Vector((cx, cy, cz))
        lo.rotation_euler = (tgt_v - lo.location).to_track_quat("-Z", "Y").to_euler()
        return lo

    # Scale-proportional 3-point + cyclorama wash softbox rig (even smooth backdrop gradient + crisp product rim!)
    _add_softbox("Stage_Key_FrontRight",  (1.55, -1.65, 1.15), 1.6, 1.6, 8.8,  (1.00, 0.96, 0.90), spread_deg=72.0)
    _add_softbox("Stage_Fill_FrontLeft",  (-1.85, -1.35, 0.85), 2.0, 1.8, 5.2, (0.88, 0.93, 1.00), spread_deg=86.0)
    _add_softbox("Stage_Rim_BackTop",     (-0.55, 1.65, 1.45),  2.2, 1.2, 8.0, (0.84, 0.91, 1.00), spread_deg=68.0)
    _add_softbox("Stage_Backdrop_Wash",   (0.0,  0.40, 2.60),   3.2, 2.2, 5.4, (0.94, 0.96, 1.00), spread_deg=118.0, aim_target=(cx, y_back, cz + s * 0.5))


def setup_japanese_studio_stage(
    scene,
    center_m: Sequence[float] = (0.0, 0.0, 0.09),
    span_m: float = 0.34,
    hdri_path: Optional[Path] = None,
    exposure: Optional[float] = None,
    backdrop_color: Optional[Tuple[float, float, float, float]] = None,
    floor_z_override: Optional[float] = 0.0,
    product_tone: str = "dark",
) -> None:
    """Build a luminous Japanese Shoji-daylight & architectural alabaster/warm-stone studio stage (Kenya Hara / MUJI /
    IMA portfolio standard):
      - product_tone='dark'  -> luminous warm alabaster sweep (#F1EFEA) + tall vertical Shoji key + crisp rim strip
      - product_tone='light' -> refined warm light-stone sweep (#DBD8D3) + Fresnel back-rim + invisible negative-fill flags
    """
    bpy, bmesh, _, Vector = _require_bpy()
    import export_scene

    old_rig = bpy.data.collections.get("99_Studio_Rig")
    if old_rig is not None:
        for obj in list(old_rig.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old_rig)

    col = bpy.data.collections.new("99_Studio_Rig")
    scene.collection.children.link(col)

    is_light_prod = str(product_tone).lower() == "light"
    if backdrop_color is None:
        backdrop_color = (0.38, 0.365, 0.34, 1.0) if is_light_prod else (0.86, 0.84, 0.80, 1.0)
    if exposure is None:
        exposure = -0.10 if is_light_prod else 0.14

    export_scene.setup_world_studio_hdri(
        scene,
        hdri_path=hdri_path,
        strength=(0.24 if is_light_prod else 0.32) if hdri_path else 0.45,
        rotation_z_deg=30.0,
        rotation_x_deg=14.0,
    )

    for view_name in ("AgX", "Filmic", "Standard"):
        try:
            scene.view_settings.view_transform = view_name
            break
        except TypeError:
            continue
    for look_name in ("AgX - Base Contrast", "AgX - Medium High Contrast", "None"):
        try:
            scene.view_settings.look = look_name
            break
        except TypeError:
            continue
    scene.view_settings.exposure = float(exposure)

    if hasattr(scene, "cycles"):
        scene.cycles.max_bounces = 8
        scene.cycles.diffuse_bounces = 4
        scene.cycles.glossy_bounces = 6
        scene.cycles.transmission_bounces = 8

    cx, cy, cz = float(center_m[0]), float(center_m[1]), float(center_m[2])
    s = max(0.20, float(span_m))

    bm = bmesh.new()
    floor_z = float(floor_z_override) if floor_z_override is not None else min(-0.001, cz - s * 0.58)
    r_arc = s * 2.5
    y_back = cy + s * 4.2
    y_front = cy - s * 6.5
    z_top = cz + s * 5.6
    half_w = s * 8.5

    prof_yz: List[Tuple[float, float]] = [(y_front, floor_z), (y_back - r_arc, floor_z)]
    for k in range(1, 17):
        ang = -math.pi * 0.5 + (math.pi * 0.5) * (k / 16.0)
        prof_yz.append((y_back - r_arc + r_arc * math.cos(ang), floor_z + r_arc + r_arc * math.sin(ang)))
    prof_yz.append((y_back, z_top))
    prof_yz.append((y_front, z_top))

    rows = [
        [bm.verts.new((cx - half_w, yp, zp)), bm.verts.new((cx, yp, zp)), bm.verts.new((cx + half_w, yp, zp))]
        for yp, zp in prof_yz
    ]
    for i in range(len(rows) - 1):
        for j in range(2):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    mesh = bpy.data.meshes.new("Japanese_Washi_Cyclorama_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    cyc = bpy.data.objects.new("Japanese_Washi_Cyclorama", mesh)
    col.objects.link(cyc)
    cmat = bpy.data.materials.new("Mat_Japanese_Washi_Plaster")
    cmat.use_nodes = True
    bsdf = next(n for n in cmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = backdrop_color
    bsdf.inputs["Roughness"].default_value = 0.95
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.03
    cyc.data.materials.append(cmat)

    def _add_shoji_panel(name: str, offset_mul: Tuple[float, float, float], size_x: float, size_y: float, energy: float, color: Tuple[float, float, float], spread_deg: float = 88.0, aim_target: Optional[Tuple[float, float, float]] = None):
        ld = bpy.data.lights.new(name=f"{name}_Data", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = size_x * s
        ld.size_y = size_y * s
        ld.energy = energy * (s * s) * 16.0
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        col.objects.link(lo)
        lo.location = (cx + offset_mul[0] * s, cy + offset_mul[1] * s, cz + offset_mul[2] * s)
        tgt_v = Vector(aim_target) if aim_target is not None else Vector((cx, cy, cz))
        lo.rotation_euler = (tgt_v - lo.location).to_track_quat("-Z", "Y").to_euler()
        return lo

    # 1. Tall vertical Shoji side-key softbox (sculpts smooth continuous highlight ribbon down vessels!)
    _add_shoji_panel("Shoji_Window_Key",    (-2.05, -1.25, 1.20), 1.45, 2.85, 8.8 if not is_light_prod else 7.2, (1.00, 0.97, 0.92), spread_deg=74.0)
    # 2. Gentle cool architectural sky fill on opposite side (keeps warm-cool contrast & shadow depth)
    _add_shoji_panel("Shoji_Sky_Fill",      (2.15, -1.40, 1.00),  2.40, 2.20, 3.0 if not is_light_prod else 2.2, (0.91, 0.95, 1.00), spread_deg=102.0)
    # 3. Narrow high-output rear-top rim strip (cuts crisp Fresnel edge separation on both sumi & frosted porcelain!)
    _add_shoji_panel("Shoji_Rim_Strip",     (0.55, 1.65, 1.45),   2.60, 0.68, 7.6 if not is_light_prod else 8.4, (0.99, 0.98, 0.96), spread_deg=56.0)
    # 4. Bright even cyclorama backdrop wash (eliminates murky dark-grey walls completely!)
    _add_shoji_panel("Shoji_Backdrop_Wash", (0.0,  0.55, 2.80),   4.20, 2.80, 6.4 if not is_light_prod else 4.2, (0.99, 0.98, 0.95), spread_deg=118.0, aim_target=(cx, y_back, cz + s * 0.45))

    # 5. Negative-fill dark edge-sculpting flags (camera-invisible) for white/porcelain products so silhouettes pop!
    if is_light_prod:
        fmat = bpy.data.materials.new("Mat_Negative_Fill_Flag")
        fmat.use_nodes = True
        fbsdf = next(n for n in fmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        fbsdf.inputs["Base Color"].default_value = (0.015, 0.015, 0.016, 1.0)
        fbsdf.inputs["Roughness"].default_value = 0.98
        for side_name, sx_mul in (("NegFill_Right", 2.05), ("NegFill_LeftBack", -1.95)):
            bm_f = bmesh.new()
            ret = bmesh.ops.create_grid(bm_f, x_segments=1, y_segments=1, size=0.5)
            bmesh.ops.scale(bm_f, vec=(1.2 * s, 2.2 * s, 1.0), verts=ret["verts"])
            fmesh = bpy.data.meshes.new(f"{side_name}_Mesh")
            bm_f.to_mesh(fmesh)
            bm_f.free()
            fobj = bpy.data.objects.new(side_name, fmesh)
            col.objects.link(fobj)
            fobj.data.materials.append(fmat)
            fobj.location = (cx + sx_mul * s, cy + (0.25 if sx_mul > 0 else 0.75) * s, cz + 0.15 * s)
            fobj.rotation_euler = (Vector((cx, cy, cz)) - fobj.location).to_track_quat("-Z", "Y").to_euler()
            if hasattr(fobj, "visible_camera"):
                fobj.visible_camera = False
            if hasattr(fobj, "visible_shadow"):
                fobj.visible_shadow = False


def setup_master_exploded_stage(
    scene,
    style: str = "surgical_pure_white",
    center_m: Sequence[float] = (0.0, 0.0, 0.05),
    span_m: float = 0.35,
    hdri_path: Optional[Path] = None,
    exposure: Optional[float] = None,
    floor_z_override: Optional[float] = None,
    use_keyshot_pins: bool = True,
) -> None:
    """Configure one of the 3 Master Commercial Exploded-View Studio Styles (v4.1.0).

      When `use_keyshot_pins=True` (default), delegates to `photoreal_lookdev_kit.setup_keyshot_pin_lighting_stage`
      for black-and-white KeyShot reflection ribbons, pitch-black negative-fill baffles, `Is Camera Ray`
      backdrop isolation, and preserved inter-part depth shadows.
    """
    if use_keyshot_pins:
        try:
            import photoreal_lookdev_kit as _plk  # type: ignore
            _plk.setup_keyshot_pin_lighting_stage(
                scene, style=style, center_m=center_m, span_m=span_m,
                exposure=exposure, floor_z_override=floor_z_override,
            )
            return
        except Exception:
            pass
    bpy, bmesh, _, Vector = _require_bpy()
    import export_scene

    st = str(style).strip().lower()
    if st not in ("surgical_pure_white", "warm_editorial_gradient", "white_ghost_radial"):
        raise ValueError(f"Unknown master exploded style '{style}'")

    old_rig = bpy.data.collections.get("99_Studio_Rig")
    if old_rig is not None:
        for obj in list(old_rig.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old_rig)

    col = bpy.data.collections.new("99_Studio_Rig")
    scene.collection.children.link(col)

    cx, cy, cz = float(center_m[0]), float(center_m[1]), float(center_m[2])
    s = max(0.18, float(span_m))

    for view_name in ("AgX", "Filmic", "Standard"):
        try:
            scene.view_settings.view_transform = view_name
            break
        except TypeError:
            continue
    for look_name in ("AgX - High Contrast", "AgX - Medium High Contrast", "AgX - Base Contrast", "None"):
        try:
            scene.view_settings.look = look_name
            break
        except TypeError:
            continue
    if exposure is None:
        exposure = -1.05 if st == "warm_editorial_gradient" else -1.15
    scene.view_settings.exposure = float(exposure)

    if hasattr(scene, "cycles"):
        scene.cycles.max_bounces = 8
        scene.cycles.diffuse_bounces = 4
        scene.cycles.glossy_bounces = 6
        scene.cycles.transmission_bounces = 8
        scene.cycles.transparent_max_bounces = 14

    # Controlled dark-contrasty HDRI / studio illumination so metals have rich dark-to-bright ribbons!
    export_scene.setup_world_studio_hdri(
        scene,
        hdri_path=hdri_path,
        strength=0.18 if hdri_path else 0.24,
        rotation_z_deg=42.0,
        rotation_x_deg=18.0,
    )

    # Pure #FFFFFF Camera-Ray override for surgical_pure_white & white_ghost_radial
    if st in ("surgical_pure_white", "white_ghost_radial"):
        world = scene.world
        world.use_nodes = True
        nt = world.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_WORLD"), None)
        if out is not None and out.inputs["Surface"].is_linked:
            src_sock = out.inputs["Surface"].links[0].from_socket
            lp = nt.nodes.new("ShaderNodeLightPath")
            bg_white = nt.nodes.new("ShaderNodeBackground")
            bg_white.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
            # High linear emission beats AgX highlight roll-off even at -1.2 EV -> exact #FFFFFF (254-255)!
            bg_white.inputs["Strength"].default_value = 32.0
            mix_s = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(lp.outputs["Is Camera Ray"], mix_s.inputs["Fac"])
            nt.links.new(src_sock, mix_s.inputs[1])
            nt.links.new(bg_white.outputs["Background"], mix_s.inputs[2])
            nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])

    if st == "warm_editorial_gradient":
        # Place huge vertical backdrop perpendicular to camera direction via World shader gradient (never clipped/angled!)
        world = scene.world
        world.use_nodes = True
        nt = world.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_WORLD"), None)
        if out is not None and out.inputs["Surface"].is_linked:
            src_sock = out.inputs["Surface"].links[0].from_socket
            lp = nt.nodes.new("ShaderNodeLightPath")
            tc = nt.nodes.new("ShaderNodeTexCoord")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["Window"], sep.inputs["Vector"])
            # Window coords: (0,0) bottom-left .. (1,1) top-right!
            # Upper-left warm taupe #9C8B7D -> bottom-center/right luminous pearl #EFEAE5
            m_x = nt.nodes.new("ShaderNodeMath")
            m_x.operation = "MULTIPLY"
            m_x.inputs[1].default_value = 0.45
            m_y = nt.nodes.new("ShaderNodeMath")
            m_y.operation = "SUBTRACT"
            m_y.inputs[0].default_value = 1.0
            m_add = nt.nodes.new("ShaderNodeMath")
            m_add.operation = "ADD"
            nt.links.new(sep.outputs["X"], m_x.inputs[0])
            nt.links.new(sep.outputs["Y"], m_y.inputs[1])
            nt.links.new(m_x.outputs["Value"], m_add.inputs[0])
            nt.links.new(m_y.outputs["Value"], m_add.inputs[1])
            map_r = nt.nodes.new("ShaderNodeMapRange")
            map_r.interpolation_type = "SMOOTHSTEP"
            map_r.inputs["From Min"].default_value = 0.0
            map_r.inputs["From Max"].default_value = 1.48
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.interpolation = "EASE"
            ramp.color_ramp.elements[0].position = 0.0
            ramp.color_ramp.elements[0].color = (0.24, 0.19, 0.15, 1.0)     # Smooth warm taupe upper-left
            e_mid = ramp.color_ramp.elements.new(0.52)
            e_mid.color = (0.50, 0.44, 0.39, 1.0)                           # Warm stone mid
            ramp.color_ramp.elements[2].position = 1.0
            ramp.color_ramp.elements[2].color = (0.94, 0.91, 0.88, 1.0)     # Pearl alabaster bottom
            nt.links.new(m_add.outputs["Value"], map_r.inputs["Value"])
            nt.links.new(map_r.outputs["Result"], ramp.inputs["Fac"])
            bg_grad = nt.nodes.new("ShaderNodeBackground")
            bg_grad.inputs["Strength"].default_value = 2.65
            nt.links.new(ramp.outputs["Color"], bg_grad.inputs["Color"])
            mix_s = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(lp.outputs["Is Camera Ray"], mix_s.inputs["Fac"])
            nt.links.new(src_sock, mix_s.inputs[1])
            nt.links.new(bg_grad.outputs["Background"], mix_s.inputs[2])
            nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])

    if st == "white_ghost_radial":
        # Cycles Shadow Catcher floor plane beneath lowest assembly point
        floor_z = float(floor_z_override) if floor_z_override is not None else (cz - s * 0.42)
        bm_f = bmesh.new()
        ret = bmesh.ops.create_grid(bm_f, x_segments=1, y_segments=1, size=s * 5.0)
        bmesh.ops.translate(bm_f, vec=(cx, cy, floor_z), verts=ret["verts"])
        fmesh = bpy.data.meshes.new("Shadow_Catcher_Mesh")
        bm_f.to_mesh(fmesh)
        bm_f.free()
        sc_obj = bpy.data.objects.new("Master_Shadow_Catcher", fmesh)
        col.objects.link(sc_obj)
        sc_obj.is_shadow_catcher = True
        sc_mat = bpy.data.materials.new("Mat_Shadow_Catcher")
        sc_mat.use_nodes = True
        bsdf = next(n for n in sc_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        sc_obj.data.materials.append(sc_mat)

    def _add_rect(name: str, offset_mul: Tuple[float, float, float], sx_m: float, sy_m: float, energy: float, color: Tuple[float, float, float], spread_deg: float = 68.0):
        ld = bpy.data.lights.new(name=f"{name}_Data", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx_m * s
        ld.size_y = sy_m * s
        ld.energy = energy * (s * s) * 20.0
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        col.objects.link(lo)
        lo.location = (cx + offset_mul[0] * s, cy + offset_mul[1] * s, cz + offset_mul[2] * s)
        lo.rotation_euler = (Vector((cx, cy, cz)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        return lo

    # Crisp high-contrast studio shaping lights calibrated for -1.1 EV AgX High Contrast (NO blowout!)
    def _add_rect_scaled(name: str, offset_mul: Tuple[float, float, float], sx_m: float, sy_m: float, energy: float, color: Tuple[float, float, float], spread_deg: float = 62.0):
        ld = bpy.data.lights.new(name=f"{name}_Data", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx_m * s
        ld.size_y = sy_m * s
        ld.energy = energy * (s * s) * 10.5
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        col.objects.link(lo)
        lo.location = (cx + offset_mul[0] * s, cy + offset_mul[1] * s, cz + offset_mul[2] * s)
        lo.rotation_euler = (Vector((cx, cy, cz)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        return lo

    if st == "warm_editorial_gradient":
        _add_rect_scaled("Master_Key_Left",   (-2.05, -1.55, 1.35), 1.15, 2.25, 6.8, (1.00, 0.96, 0.90), spread_deg=54.0)
        _add_rect_scaled("Master_Fill_Right", (2.25, -1.15, 0.55),  1.80, 1.60, 1.8, (0.88, 0.93, 1.00), spread_deg=86.0)
        _add_rect_scaled("Master_Rim_Top",    (0.45, 1.55, 1.65),   2.20, 0.58, 7.2, (0.98, 0.96, 0.92), spread_deg=44.0)
    elif st == "white_ghost_radial":
        # Strong crisp overhead-right key produces unmistakable rich neutral-gray contact shadows on Shadow Catcher!
        _add_rect_scaled("Master_Key_OverheadRight", (1.20, -1.35, 2.15), 0.95, 1.05, 8.6, (1.00, 0.99, 0.97), spread_deg=42.0)
        _add_rect_scaled("Master_Fill_Left",         (-2.15, -1.50, 0.90), 2.00, 1.60, 2.4, (0.92, 0.95, 1.00), spread_deg=84.0)
        _add_rect_scaled("Master_Rim_Back",          (-0.45, 1.75, 1.45),  2.40, 0.65, 6.2, (0.95, 0.97, 1.00), spread_deg=50.0)
    else:
        _add_rect_scaled("Master_Key_FrontRight", (1.70, -1.75, 1.45), 1.10, 1.65, 7.4, (1.00, 0.99, 0.97), spread_deg=52.0)
        _add_rect_scaled("Master_Fill_Left",      (-2.10, -1.35, 0.85), 1.90, 1.60, 2.2, (0.92, 0.96, 1.00), spread_deg=84.0)
        _add_rect_scaled("Master_Rim_Back",       (-0.45, 1.75, 1.50), 2.30, 0.68, 6.4, (0.95, 0.97, 1.00), spread_deg=48.0)

    # Invisible black negative-fill bounce cards give metals & brushed silver razor dark-to-bright specular ribbons!
    nf_mat = bpy.data.materials.new("Mat_Master_NegFill")
    nf_mat.use_nodes = True
    nbsdf = next(n for n in nf_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nbsdf.inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1.0)
    nbsdf.inputs["Roughness"].default_value = 0.98
    for nf_name, off_m in (("Master_NegFill_A", (-1.65, 0.65, 0.25)), ("Master_NegFill_B", (1.85, 0.95, -0.10))):
        bm_nf = bmesh.new()
        ret = bmesh.ops.create_grid(bm_nf, x_segments=1, y_segments=1, size=0.5)
        bmesh.ops.scale(bm_nf, vec=(1.4 * s, 1.9 * s, 1.0), verts=ret["verts"])
        nfm = bpy.data.meshes.new(f"{nf_name}_Mesh")
        bm_nf.to_mesh(nfm)
        bm_nf.free()
        nfo = bpy.data.objects.new(nf_name, nfm)
        col.objects.link(nfo)
        nfo.data.materials.append(nf_mat)
        nfo.location = (cx + off_m[0] * s, cy + off_m[1] * s, cz + off_m[2] * s)
        nfo.rotation_euler = (Vector((cx, cy, cz)) - nfo.location).to_track_quat("-Z", "Y").to_euler()
        for attr in ("visible_camera", "visible_shadow", "visible_diffuse"):
            if hasattr(nfo, attr):
                setattr(nfo, attr, False)


# ---------------------------------------------------------------------------
# True 3D Mechanical Geometry Primitives (Springs, Knurling, Threads, O-Rings)
# ---------------------------------------------------------------------------

def _finish_mesh(name: str, bm, parent, col, mat, smooth_angle_dot: float = 0.72, axis_vec=(0.0, 0.0, 1.0)):
    bpy, bmesh, _, Vector = _require_bpy()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    av = Vector(axis_vec).normalized()
    for f in bm.faces:
        f.smooth = abs(f.normal.dot(av)) < smooth_angle_dot
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def _sweep_tube_bm(bm, spine_pts_mm: List[Tuple[float, float, float]], wire_r_mm: float, tube_segs: int = 10):
    _, _, _, Vector = _require_bpy()
    rings = []
    n = len(spine_pts_mm)
    prev_u = None
    for i, p in enumerate(spine_pts_mm):
        pv = Vector((p[0] * MM, p[1] * MM, p[2] * MM))
        if i == 0:
            t = (Vector(spine_pts_mm[1]) - Vector(spine_pts_mm[0])).normalized()
        elif i == n - 1:
            t = (Vector(spine_pts_mm[-1]) - Vector(spine_pts_mm[-2])).normalized()
        else:
            t = (Vector(spine_pts_mm[i + 1]) - Vector(spine_pts_mm[i - 1])).normalized()
        if prev_u is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            u = t.cross(ref).normalized()
        else:
            u = (prev_u - t * prev_u.dot(t))
            if u.length < 1e-6:
                ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
                u = t.cross(ref).normalized()
            else:
                u.normalize()
        prev_u = u
        v = t.cross(u).normalized()
        ring = []
        for s in range(tube_segs):
            a = 2.0 * math.pi * s / tube_segs
            pt = pv + (u * math.cos(a) + v * math.sin(a)) * (wire_r_mm * MM)
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(tube_segs):
            sn = (s + 1) % tube_segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))


def add_helical_spring(
    name: str,
    center_mm: Sequence[float],
    radius_mm: float,
    wire_r_mm: float,
    height_mm: float,
    turns: float,
    parent,
    col,
    mat,
    axis: str = "Z",
    segs_per_turn: int = 20,
    tube_segs: int = 10,
):
    """Build a true 3D swept helical compression spring with flattened end coils (never stacked toruses!)."""
    _, bmesh, Matrix, _ = _require_bpy()
    bm = bmesh.new()
    steps = max(24, int(round(turns * segs_per_turn)))
    spine: List[Tuple[float, float, float]] = []
    for i in range(steps + 1):
        u = i / steps
        ang = u * turns * 2.0 * math.pi
        # Smooth ease-in/ease-out at ends for ground flat seating coils
        if u < 0.08:
            zf = 0.04 * (u / 0.08)
        elif u > 0.92:
            zf = 0.96 + 0.04 * ((u - 0.92) / 0.08)
        else:
            zf = 0.04 + 0.92 * ((u - 0.08) / 0.84)
        z_loc = (zf - 0.5) * (height_mm - 2.0 * wire_r_mm)
        spine.append((radius_mm * math.cos(ang), radius_mm * math.sin(ang), z_loc))
    _sweep_tube_bm(bm, spine, wire_r_mm, tube_segs=tube_segs)
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2.0, 3, "X"))
    bmesh.ops.translate(bm, vec=(center_mm[0] * MM, center_mm[1] * MM, center_mm[2] * MM), verts=bm.verts)
    return _finish_mesh(name, bm, parent, col, mat, smooth_angle_dot=1.01)


def add_torsion_spring(
    name: str,
    center_mm: Sequence[float],
    radius_mm: float,
    wire_r_mm: float,
    length_mm: float,
    turns: float,
    leg_len_mm: float,
    parent,
    col,
    mat,
    axis: str = "X",
):
    """Build a true 3D swept torsion spring with two radial torque legs (for flip-top lid hinges!)."""
    _, bmesh, Matrix, _ = _require_bpy()
    bm = bmesh.new()
    steps = max(24, int(round(turns * 18)))
    spine: List[Tuple[float, float, float]] = [(radius_mm, -leg_len_mm, -length_mm * 0.5)]
    for i in range(steps + 1):
        u = i / steps
        ang = u * turns * 2.0 * math.pi
        z_loc = (u - 0.5) * length_mm
        spine.append((radius_mm * math.cos(ang), radius_mm * math.sin(ang), z_loc))
    last_ang = turns * 2.0 * math.pi
    spine.append((radius_mm * math.cos(last_ang) - leg_len_mm * math.sin(last_ang), radius_mm * math.sin(last_ang) + leg_len_mm * math.cos(last_ang), length_mm * 0.5))
    _sweep_tube_bm(bm, spine, wire_r_mm, tube_segs=8)
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2.0, 3, "X"))
    bmesh.ops.translate(bm, vec=(center_mm[0] * MM, center_mm[1] * MM, center_mm[2] * MM), verts=bm.verts)
    return _finish_mesh(name, bm, parent, col, mat, smooth_angle_dot=1.01)


def add_diamond_knurled_cylinder(
    name: str,
    center_mm: Sequence[float],
    r_inner_mm: float,
    r_peak_mm: float,
    height_mm: float,
    rings_z: int,
    segs_theta: int,
    parent,
    col,
    mat,
    bore_r_mm: float = 0.0,
    axis: str = "Z",
):
    """Build true 3D DIN 82 cross-hatched diamond-pyramid knurling on a metal cylindrical grip."""
    _, bmesh, Matrix, _ = _require_bpy()
    bm = bmesh.new()
    nz = max(6, rings_z)
    nt = max(24, segs_theta - (segs_theta % 2))
    # Build outer knurled grid (alternating valley/peak checkerboard creates authentic 45° raised diamonds!)
    outer_rings = []
    for iz in range(nz + 1):
        u = iz / nz
        z_loc = (u - 0.5) * height_mm
        is_end = (iz == 0 or iz == nz)
        ring = []
        for it in range(nt):
            a = 2.0 * math.pi * it / nt
            if is_end:
                r = r_inner_mm
            else:
                is_peak = ((iz + it) % 2 == 0)
                r = r_peak_mm if is_peak else r_inner_mm
            ring.append(bm.verts.new((r * math.cos(a) * MM, r * math.sin(a) * MM, z_loc * MM)))
        outer_rings.append(ring)
    for iz in range(nz):
        r0, r1 = outer_rings[iz], outer_rings[iz + 1]
        for it in range(nt):
            itn = (it + 1) % nt
            bm.faces.new((r0[it], r0[itn], r1[itn], r1[it]))
    if bore_r_mm > 0.1 and bore_r_mm < r_inner_mm - 0.1:
        ib = [bm.verts.new((bore_r_mm * math.cos(2.0 * math.pi * it / nt) * MM, bore_r_mm * math.sin(2.0 * math.pi * it / nt) * MM, -height_mm * 0.5 * MM)) for it in range(nt)]
        it_top = [bm.verts.new((bore_r_mm * math.cos(2.0 * math.pi * it / nt) * MM, bore_r_mm * math.sin(2.0 * math.pi * it / nt) * MM, height_mm * 0.5 * MM)) for it in range(nt)]
        for it in range(nt):
            itn = (it + 1) % nt
            bm.faces.new((ib[itn], ib[it], it_top[it], it_top[itn]))
            bm.faces.new((outer_rings[0][itn], outer_rings[0][it], ib[it], ib[itn]))
            bm.faces.new((outer_rings[-1][it], outer_rings[-1][itn], it_top[itn], it_top[it]))
    else:
        bm.faces.new(tuple(reversed(outer_rings[0])))
        bm.faces.new(tuple(outer_rings[-1]))

    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2.0, 3, "X"))
    bmesh.ops.translate(bm, vec=(center_mm[0] * MM, center_mm[1] * MM, center_mm[2] * MM), verts=bm.verts)
    # Keep diamond facets crisp & flat-shaded so every pyramid catches distinct metallic glints!
    return _finish_mesh(name, bm, parent, col, mat, smooth_angle_dot=-1.0)


def add_threaded_cylinder(
    name: str,
    center_mm: Sequence[float],
    r_minor_mm: float,
    r_major_mm: float,
    height_mm: float,
    pitch_mm: float,
    parent,
    col,
    mat,
    bore_r_mm: float = 0.0,
    axis: str = "Z",
    segs: int = 36,
):
    """Build a true 3D multi-turn stepped screw-thread cylinder (for couplers, cones & bottle necks)."""
    _, bmesh, Matrix, _ = _require_bpy()
    bm = bmesh.new()
    n_turns = max(2, int(round(height_mm / max(0.3, pitch_mm))))
    # 4 profile rings per thread pitch: valley -> crest -> crest -> valley
    z_prof: List[Tuple[float, float]] = [(-height_mm * 0.5, r_minor_mm)]
    for t in range(n_turns):
        z0 = -height_mm * 0.5 + (t / n_turns) * height_mm
        dz = height_mm / n_turns
        z_prof.append((z0 + 0.15 * dz, r_minor_mm))
        z_prof.append((z0 + 0.42 * dz, r_major_mm))
        z_prof.append((z0 + 0.58 * dz, r_major_mm))
        z_prof.append((z0 + 0.85 * dz, r_minor_mm))
    z_prof.append((height_mm * 0.5, r_minor_mm))

    rings = []
    for zl, rl in z_prof:
        rings.append([bm.verts.new((rl * math.cos(2.0 * math.pi * i / segs) * MM, rl * math.sin(2.0 * math.pi * i / segs) * MM, zl * MM)) for i in range(segs)])
    for k in range(len(rings) - 1):
        for i in range(segs):
            inext = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][inext], rings[k + 1][inext], rings[k + 1][i]))
    if bore_r_mm > 0.1 and bore_r_mm < r_minor_mm - 0.1:
        ib = [bm.verts.new((bore_r_mm * math.cos(2.0 * math.pi * i / segs) * MM, bore_r_mm * math.sin(2.0 * math.pi * i / segs) * MM, -height_mm * 0.5 * MM)) for i in range(segs)]
        it = [bm.verts.new((bore_r_mm * math.cos(2.0 * math.pi * i / segs) * MM, bore_r_mm * math.sin(2.0 * math.pi * i / segs) * MM, height_mm * 0.5 * MM)) for i in range(segs)]
        for i in range(segs):
            inext = (i + 1) % segs
            bm.faces.new((ib[inext], ib[i], it[i], it[inext]))
            bm.faces.new((rings[0][inext], rings[0][i], ib[i], ib[inext]))
            bm.faces.new((rings[-1][i], rings[-1][inext], it[inext], it[i]))
    else:
        bm.faces.new(tuple(reversed(rings[0])))
        bm.faces.new(tuple(rings[-1]))

    ax_v = (0.0, 0.0, 1.0)
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"))
        ax_v = (1.0, 0.0, 0.0)
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2.0, 3, "X"))
        ax_v = (0.0, 1.0, 0.0)
    bmesh.ops.translate(bm, vec=(center_mm[0] * MM, center_mm[1] * MM, center_mm[2] * MM), verts=bm.verts)
    return _finish_mesh(name, bm, parent, col, mat, smooth_angle_dot=0.72, axis_vec=ax_v)


def add_torus_oring(
    name: str,
    center_mm: Sequence[float],
    major_r_mm: float,
    minor_r_mm: float,
    parent,
    col,
    mat,
    axis: str = "Z",
    major_segs: int = 44,
    minor_segs: int = 16,
):
    """Build a true 3D elastomer O-ring seal."""
    _, bmesh, Matrix, _ = _require_bpy()
    bm = bmesh.new()
    rings = []
    for i in range(major_segs):
        theta = 2.0 * math.pi * i / major_segs
        ct, st = math.cos(theta), math.sin(theta)
        ring = []
        for j in range(minor_segs):
            phi = 2.0 * math.pi * j / minor_segs
            r = major_r_mm + minor_r_mm * math.cos(phi)
            z = minor_r_mm * math.sin(phi)
            ring.append(bm.verts.new((r * ct * MM, r * st * MM, z * MM)))
        rings.append(ring)
    for i in range(major_segs):
        inext = (i + 1) % major_segs
        for j in range(minor_segs):
            jnext = (j + 1) % minor_segs
            bm.faces.new((rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]))
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2.0, 3, "X"))
    bmesh.ops.translate(bm, vec=(center_mm[0] * MM, center_mm[1] * MM, center_mm[2] * MM), verts=bm.verts)
    return _finish_mesh(name, bm, parent, col, mat, smooth_angle_dot=1.01)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Multi-axis 3D Exploded-View Decomposition Engine & Assemble-First Containment Gate (v5.1.0).")
    p.add_argument("--plan", help="Path to JSON explode plan containing `parts_spec` list")
    p.add_argument("--intra-gap-mm", type=float, default=8.0, help="Intra-subassembly gap (mm)")
    p.add_argument("--inter-mult", type=float, default=2.1, help="Inter-subassembly gap multiplier (default 2.1)")
    p.add_argument("--self-test", action="store_true", help="Run pure-Python t=0 containment gate self-test")
    return p


def _run_self_test() -> int:
    # Case A: Old broken drill (72x106 battery on 43x76 boot + 50x68 cradle in 34x44 grip) MUST FAIL
    bad_zones = {
        "grip_cavity": {"min_mm": [-16.0, -4.0, 10.0], "max_mm": [16.0, 36.0, 66.0]},
        "boot_outer": {"min_mm": [-21.5, -24.0, -18.0], "max_mm": [21.5, 46.0, 2.0]},
    }
    bad_parts = [
        {"id": "oversized_cradle", "min_mm": [-25.0, -32.0, 36.0], "max_mm": [25.0, 36.0, 48.0], "zone": "grip_cavity"},
        {"id": "oversized_pack", "min_mm": [-36.0, -52.0, -68.0], "max_mm": [36.0, 54.0, -18.0], "mating_partner": "boot_outer", "mating_axes": [0, 1], "max_footprint_mismatch_mm": 3.0},
    ]
    res_bad = verify_assembled_t0_containment(bad_zones, bad_parts)
    bad_types = {e["type"] for e in res_bad["errors"]}
    assert res_bad["ok"] is False, "Old broken drill must fail containment gate"
    assert "enclosure_overflow" in bad_types, f"Expected enclosure_overflow, got {bad_types}"
    assert "mating_footprint_mismatch" in bad_types, f"Expected mating_footprint_mismatch, got {bad_types}"

    # Case B: Properly proportioned flared-shoe drill MUST PASS with 0 errors
    good_zones = {
        "barrel_cavity": {"min_mm": [-27.0, -49.0, 69.0], "max_mm": [27.0, 47.0, 123.0]},
        "grip_cavity": {"min_mm": [-16.0, -8.0, 10.0], "max_mm": [16.0, 34.0, 66.0]},
        "shoe_cavity": {"min_mm": [-34.0, -44.0, -14.0], "max_mm": [34.0, 56.0, 6.0]},
        "shoe_outer": {"min_mm": [-38.0, -48.0, -18.0], "max_mm": [38.0, 60.0, 10.0]},
        "pack_cavity": {"min_mm": [-35.0, -45.0, -64.0], "max_mm": [35.0, 57.0, -22.0]},
    }
    good_parts = [
        {"id": "bldc_motor", "min_mm": [-21.5, -12.0, 74.5], "max_mm": [21.5, 32.0, 117.5], "zone": "barrel_cavity"},
        {"id": "gearbox", "min_mm": [-23.5, -46.0, 72.5], "max_mm": [23.5, -20.0, 119.5], "zone": "barrel_cavity"},
        {"id": "trigger_switch", "min_mm": [-10.0, -6.0, 22.0], "max_mm": [10.0, 18.0, 50.0], "zone": "grip_cavity"},
        {"id": "mosfet_heatsink", "min_mm": [-26.0, -27.0, -10.5], "max_mm": [26.0, 39.0, 2.5], "zone": "shoe_cavity"},
        {"id": "batt_5s_cells", "min_mm": [-34.0, -43.0, -57.0], "max_mm": [34.0, 55.0, -35.0], "zone": "pack_cavity"},
        {"id": "batt_pack_outer", "min_mm": [-38.0, -48.0, -68.0], "max_mm": [38.0, 60.0, -18.0], "mating_partner": "shoe_outer", "mating_axes": [0, 1], "max_footprint_mismatch_mm": 3.0},
    ]
    res_good = verify_assembled_t0_containment(
        good_zones,
        good_parts,
        disallowed_overlaps=[("bldc_motor", "gearbox"), ("trigger_switch", "mosfet_heatsink"), ("mosfet_heatsink", "batt_5s_cells")],
    )
    assert res_good["ok"] is True and res_good["error_count"] == 0, res_good

    print(json.dumps({
        "ok": True,
        "broken_drill_caught_types": sorted(bad_types),
        "broken_drill_errors": res_bad["error_count"],
        "flared_shoe_drill_ok": res_good["ok"],
        "flared_shoe_drill_errors": res_good["error_count"],
    }, indent=2))
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.self_test:
        return _run_self_test()
    if args.plan:
        doc = json.loads(Path(args.plan).read_text(encoding="utf-8"))
        parts = doc["parts_spec"] if isinstance(doc, dict) else doc
        res = compute_collision_free_offsets(parts, intra_gap_mm=args.intra_gap_mm, inter_group_multiplier=args.inter_mult)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    build_parser().print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
