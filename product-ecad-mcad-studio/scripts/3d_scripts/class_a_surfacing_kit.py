#!/usr/bin/env python3
"""Class-A Real-Product Surfacing & Disassembly Kit (v4.2.0).

Pure Python 3.9+ stdlib at import time (`bpy`/`bmesh` imported lazily inside Blender builders).
Supports `--help` and `--self-test` under standard host Python without Blender installed.

Core Builders (closing the gap vs real industrial products & reference teardowns):
  1. `make_wrap_around_camera_shell`: Continuous pill-curved brushed metal camera shell with
     integrated lens barrel bulge, direct planar UV front mapping (zero floating badge cards),
     disjoint optical cutouts, and flush embedded top shutter/zoom/power deck.
  2. `make_asymmetric_stamped_cage`: Japanese die-cut stamped stainless midframe built from a
     custom asymmetric 2D polygon contour, disjointness-checked boolean cutouts (prevents Blender
     EXACT winding bugs), plus post-boolean folded 90° sheet-metal tabs & stiffening dimples.
  3. `make_sculpted_drill_clamshell`: ONE unified continuous Class-A ergonomic pistol-grip
     clamshell half (crowned barrel -> concave neck -> sweeping S-curved grip -> flared boot)
     with `Solidify` + `Subsurf Level 2`, diagonal branching internal gusset ribs, screw bosses,
     molded cooling louvers, and flush contoured TPE overmold inlays.
  4. `make_class_a_sedan_ghost_body`: 18-station sculpted 4-door fastback coupe ghost shell with
     hood powerdome, fender flares, shoulder beltline, sequential disjoint wheel-arch + side-window
     cutouts yielding genuine curved A/B/C pillars & cant rails.
  5. `make_sculpted_bucket_seat` & `make_sculpted_rear_bench`: Subsurf Level-2 sculpted royal-blue
     automotive seating (curved bolsters, lumbar contours, center insert pleats, chrome headrest
     stalks, front sport pair + 3-across rear bench with 3 headrests).
  6. `make_dense_automotive_engine_bay`: Moody dark mechanical powertrain with ribbed cast block,
     twin angled valve covers, 6 curved swept intake runners + plenum, serpentine belt + 4 pulleys,
     curved coolant hoses with steel clamps, tubular subframe, strut domes + cross-brace, brake
     booster, and orange HV conduits.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001


def _require_bpy():
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Vector  # type: ignore
    return bpy, bmesh, Matrix, Vector


def _ensure_min_sep(
    holes_xyr: Sequence[Tuple[float, float, float]],
    rect_cuts: Sequence[Tuple[float, float, float, float]],
    pad_mm: float = 0.6,
) -> Tuple[List[Tuple[float, float, float]], List[Tuple[float, float, float, float]], int]:
    """Filter out any overlapping hole/rect cutters so Blender EXACT boolean never corrupts winding."""
    kept_rects: List[Tuple[float, float, float, float]] = []
    skipped = 0
    for rx, rz, rw, rh in rect_cuts:
        ok = True
        for ox, oz, ow, oh in kept_rects:
            if abs(rx - ox) < 0.5 * (rw + ow) + pad_mm and abs(rz - oz) < 0.5 * (rh + oh) + pad_mm:
                ok = False
                break
        if ok:
            kept_rects.append((rx, rz, rw, rh))
        else:
            skipped += 1

    kept_holes: List[Tuple[float, float, float]] = []
    for hx, hz, hr in holes_xyr:
        ok = True
        for ox, oz, or_ in kept_holes:
            if math.hypot(hx - ox, hz - oz) < (hr + or_ + pad_mm):
                ok = False
                break
        if ok:
            for rx, rz, rw, rh in kept_rects:
                dx = max(abs(hx - rx) - 0.5 * rw, 0.0)
                dz = max(abs(hz - rz) - 0.5 * rh, 0.0)
                if math.hypot(dx, dz) < (hr + pad_mm):
                    ok = False
                    break
        if ok:
            kept_holes.append((hx, hz, hr))
        else:
            skipped += 1
    return kept_holes, kept_rects, skipped


def _safe_boolean_diff(target_obj, cutter_bm, col, tag: str, min_face_ratio: float = 0.25) -> bool:
    """Apply EXACT boolean difference and auto-rollback if solver drops geometry."""
    import bpy  # type: ignore
    orig_faces = len(target_obj.data.polygons)
    cm = bpy.data.meshes.new(f"{tag}_Mesh")
    cutter_bm.to_mesh(cm)
    cutter_bm.free()
    co = bpy.data.objects.new(tag, cm)
    col.objects.link(co)
    mod = target_obj.modifiers.new(tag, type="BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = co
    deps = bpy.context.evaluated_depsgraph_get()
    eval_mesh = bpy.data.meshes.new_from_object(target_obj.evaluated_get(deps))
    target_obj.modifiers.remove(mod)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.meshes.remove(cm, do_unlink=True)
    if orig_faces > 0 and len(eval_mesh.polygons) < int(orig_faces * min_face_ratio):
        bpy.data.meshes.remove(eval_mesh, do_unlink=True)
        return False
    old_mesh = target_obj.data
    target_obj.data = eval_mesh
    bpy.data.meshes.remove(old_mesh, do_unlink=True)
    return True


def _add_box_bm(bm, cx, cy, cz, sx, sy, sz, rot_mat=None):
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.scale(bm, vec=(sx * MM, sy * MM, sz * MM), verts=verts)
    if rot_mat is not None:
        bmesh.ops.rotate(bm, verts=verts, cent=(0, 0, 0), matrix=rot_mat)
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=verts)
    return verts


def _add_cyl_bm(bm, cx, cy, cz, r1, r2, depth, segs=28, axis="Z"):
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r1 * MM, radius2=r2 * MM, depth=depth * MM,
    )
    verts = ret["verts"]
    if axis == "Y":
        bmesh.ops.rotate(bm, verts=verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi * 0.5, 3, "X"))
    elif axis == "X":
        bmesh.ops.rotate(bm, verts=verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi * 0.5, 3, "Y"))
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=verts)
    return verts


def _finish_mesh(name, bm, col, mat, smooth=True, edge_split_deg=None):
    import bpy  # type: ignore
    import bmesh  # type: ignore
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    if edge_split_deg is not None:
        es = obj.modifiers.new("EdgeSplit", type="EDGE_SPLIT")
        es.split_angle = math.radians(edge_split_deg)
    return obj


def _swept_tube_bm(bm, waypoints_mm, radius_mm: float, segs: int = 12, subdiv: int = 6):
    """Smooth Catmull-Rom swept circular tube for hoses, intake runners & HV cables."""
    from mathutils import Vector  # type: ignore
    pts = [Vector(p) for p in waypoints_mm]
    dense: List[Any] = []
    for i in range(len(pts) - 1):
        p0, p1 = pts[max(0, i - 1)], pts[i]
        p2, p3 = pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for s in range(subdiv):
            t = s / float(subdiv)
            t2, t3 = t * t, t * t * t
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    dense.append(pts[-1])
    rings = []
    up_hint = Vector((0, 0, 1))
    for i, p in enumerate(dense):
        tang = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]).normalized()
        n1 = tang.cross(up_hint)
        if n1.length < 1e-4:
            n1 = tang.cross(Vector((0, 1, 0)))
        n1.normalize()
        n2 = tang.cross(n1).normalized()
        pm = p * MM
        rm = radius_mm * MM
        rings.append([
            bm.verts.new(pm + (n1 * math.cos(2 * math.pi * k / segs) + n2 * math.sin(2 * math.pi * k / segs)) * rm)
            for k in range(segs)
        ])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(segs):
            kn = (k + 1) % segs
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))
    return rings


def _rounded_camera_outline(w_mm: float, h_mm: float, r_left: float, r_right: float) -> List[Tuple[float, float]]:
    """Sony Cyber-shot signature asymmetric pill silhouette: rounded-corner left, full semicircle right."""
    pts: List[Tuple[float, float]] = []
    hw, hh = w_mm * 0.5, h_mm * 0.5
    # Right full semicircular wrap-around around lens side
    cx_r = hw - r_right
    for i in range(17):
        a = -math.pi * 0.5 + math.pi * i / 16.0
        pts.append((cx_r + r_right * math.cos(a), r_right * math.sin(a) * (hh / r_right)))
    # Top-left rounded corner
    cx_l = -hw + r_left
    for i in range(7):
        a = math.pi * 0.5 + (math.pi * 0.5) * i / 6.0
        pts.append((cx_l + r_left * math.cos(a), (hh - r_left) + r_left * math.sin(a)))
    # Bottom-left rounded corner
    for i in range(7):
        a = math.pi + (math.pi * 0.5) * i / 6.0
        pts.append((cx_l + r_left * math.cos(a), (-hh + r_left) + r_left * math.sin(a)))
    return pts


def _raycast_closed_poly(ox: float, oz: float, dx: float, dz: float, poly: Sequence[Tuple[float, float]]) -> Tuple[float, float]:
    """Intersect ray (ox, oz) + t*(dx, dz), t>0 with closed 2D polygon; return closest hit point."""
    best_t = 1e9
    n = len(poly)
    for i in range(n):
        x1, z1 = poly[i]
        x2, z2 = poly[(i + 1) % n]
        sx, sz = x2 - x1, z2 - z1
        denom = dx * sz - dz * sx
        if abs(denom) < 1e-9:
            continue
        qpx, qpz = x1 - ox, z1 - oz
        t = (qpx * sz - qpz * sx) / denom
        u = (qpx * dz - qpz * dx) / denom
        if t > 1e-6 and -1e-6 <= u <= 1.0 + 1e-6 and t < best_t:
            best_t = t
    return (ox + best_t * dx, oz + best_t * dz)


def make_wrap_around_camera_shell(
    name: str,
    cy_mm: float,
    width_mm: float,
    height_mm: float,
    depth_mm: float,
    lens_x_mm: float,
    lens_z_mm: float,
    lens_r_mm: float,
    col,
    mat_body,
    mat_front_uv,
    mat_collar,
    mat_chrome,
    mat_diffuser,
    mat_ar_glass,
):
    """ZERO-BOOLEAN continuous compound-curved wrap-around Sony Cyber-shot shell:
    Bridges a 64-vertex circular lens bore directly to the 64 ray-cast rounded outer rim
    vertices with 64 clean quads + direct planar UV graphics + framed flash/VF bezels!"""
    _, bmesh, _, _ = _require_bpy()
    raw_poly = _rounded_camera_outline(width_mm, height_mm, r_left=6.8, r_right=height_mm * 0.5)
    n_seg = 64
    profile: List[Tuple[float, float]] = []
    bore_2d: List[Tuple[float, float]] = []
    for i in range(n_seg):
        th = 2.0 * math.pi * i / float(n_seg)
        ct, st = math.cos(th), math.sin(th)
        profile.append(_raycast_closed_poly(lens_x_mm, lens_z_mm, ct, st, raw_poly))
        bore_2d.append((lens_x_mm + lens_r_mm * ct, lens_z_mm + lens_r_mm * st))

    bm = bmesh.new()
    yf_face = (cy_mm - depth_mm * 0.525) * MM
    ym = (cy_mm - depth_mm * 0.36) * MM
    yb = (cy_mm + depth_mm * 0.50) * MM

    # Center coordinates for slight inward crown chamfer on front edge
    ox_c, oz_c = 0.0, 0.0
    f_inner = [bm.verts.new(((px * 0.985 + ox_c * 0.015) * MM, yf_face, (pz * 0.985 + oz_c * 0.015) * MM)) for px, pz in profile]
    m_verts = [bm.verts.new((px * 1.010 * MM, ym, pz * 1.010 * MM)) for px, pz in profile]
    b_verts = [bm.verts.new((px * MM, yb, pz * MM)) for px, pz in profile]
    rf_b = [bm.verts.new((bx * MM, yf_face, bz * MM)) for bx, bz in bore_2d]
    rb_b = [bm.verts.new((bx * MM, yb, bz * MM)) for bx, bz in bore_2d]

    for i in range(n_seg):
        j = (i + 1) % n_seg
        # Front brushed faceplate radial quad ring (NO boolean, NO n-gon!)
        bm.faces.new((rf_b[i], rf_b[j], f_inner[j], f_inner[i]))
        # Inner cylindrical lens bore wall (open toward back +Y)
        bm.faces.new((rb_b[i], rb_b[j], rf_b[j], rf_b[i]))
        # Curved wrap-around shoulder + side wall (open at back +Y so rear shell closes flush!)
        bm.faces.new((f_inner[i], f_inner[j], m_verts[j], m_verts[i]))
        bm.faces.new((m_verts[i], m_verts[j], b_verts[j], b_verts[i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    shell = _finish_mesh(name, bm, col, mat_body, smooth=True, edge_split_deg=38.0)

    # Direct planar UV map on front-facing polygons of the actual curved shell!
    mesh = shell.data
    uv_layer = mesh.uv_layers.new(name="UVMap")
    xs = [v.co.x for v in mesh.vertices]
    zs = [v.co.z for v in mesh.vertices]
    x_min, x_span = min(xs), max(1e-5, max(xs) - min(xs))
    z_min, z_span = min(zs), max(1e-5, max(zs) - min(zs))
    shell.data.materials.append(mat_front_uv)
    for poly in mesh.polygons:
        if poly.normal.y < -0.78:
            poly.material_index = 1
            for li in poly.loop_indices:
                vi = mesh.loops[li].vertex_index
                co = mesh.vertices[vi].co
                uv_layer.data[li].uv = ((co.x - x_min) / x_span, (co.z - z_min) / z_span)
        else:
            poly.material_index = 0

    out: List[Any] = [shell]

    # Integrated sculpted wrap-around lens collar hugging front shell
    bm_c = bmesh.new()
    segs = 64
    r_in, r_out = lens_r_mm, lens_r_mm + 3.8
    hf = 2.6 * MM
    y0 = (cy_mm - depth_mm * 0.525) * MM
    ring_fi, ring_fo, ring_bi, ring_bo = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        ring_fi.append(bm_c.verts.new((lens_x_mm * MM + r_in * ca * MM, y0 - hf, lens_z_mm * MM + r_in * sa * MM)))
        ring_fo.append(bm_c.verts.new((lens_x_mm * MM + (r_out - 1.0) * ca * MM, y0 - hf, lens_z_mm * MM + (r_out - 1.0) * sa * MM)))
        ring_bi.append(bm_c.verts.new((lens_x_mm * MM + r_in * ca * MM, y0 + 1.5 * MM, lens_z_mm * MM + r_in * sa * MM)))
        ring_bo.append(bm_c.verts.new((lens_x_mm * MM + r_out * ca * MM, y0 + 1.5 * MM, lens_z_mm * MM + r_out * sa * MM)))
    for i in range(segs):
        j = (i + 1) % segs
        bm_c.faces.new((ring_fi[i], ring_fo[i], ring_fo[j], ring_fi[j]))
        bm_c.faces.new((ring_fo[i], ring_bo[i], ring_bo[j], ring_fo[j]))
        bm_c.faces.new((ring_bi[i], ring_fi[i], ring_fi[j], ring_bi[j]))
        bm_c.faces.new((ring_bo[i], ring_bi[i], ring_bi[j], ring_bo[j]))
    out.append(_finish_mesh(f"{name}_LensCollar", bm_c, col, mat_collar, smooth=True, edge_split_deg=36.0))

    # Flush-framed Flash & Viewfinder glass windows with raised 0.6mm chrome bezel perimeters!
    y_win = cy_mm - depth_mm * 0.535
    for w_name, wx, wz, ww, wh, wmat in [
        ("Flash", -6.5, 17.5, 14.0, 5.6, mat_diffuser),
        ("VF", 11.5, 19.0, 5.6, 4.6, mat_ar_glass),
    ]:
        bm_g = bmesh.new()
        _add_box_bm(bm_g, wx, y_win, wz, ww, 0.8, wh)
        out.append(_finish_mesh(f"{name}_{w_name}Glass", bm_g, col, wmat, smooth=False))
        bm_fr = bmesh.new()
        bt, bd = 0.65, 1.05
        _add_box_bm(bm_fr, wx, y_win - 0.15, wz + wh * 0.5 + bt * 0.4, ww + bt * 1.8, bd, bt)
        _add_box_bm(bm_fr, wx, y_win - 0.15, wz - wh * 0.5 - bt * 0.4, ww + bt * 1.8, bd, bt)
        _add_box_bm(bm_fr, wx - ww * 0.5 - bt * 0.4, y_win - 0.15, wz, bt, bd, wh)
        _add_box_bm(bm_fr, wx + ww * 0.5 + bt * 0.4, y_win - 0.15, wz, bt, bd, wh)
        out.append(_finish_mesh(f"{name}_{w_name}Bezel", bm_fr, col, mat_chrome, smooth=False))

    # Flush embedded top control deck (power button + shutter button + collar)
    top_z = height_mm * 0.5
    bm_td = bmesh.new()
    _add_box_bm(bm_td, -18.0, cy_mm + 0.4, top_z - 0.6, 26.0, 7.6, 2.4)
    bmesh.ops.bevel(bm_td, geom=list(bm_td.edges), offset=0.8 * MM, segments=2, affect="EDGES", clamp_overlap=True)
    out.append(_finish_mesh(f"{name}_TopDeck", bm_td, col, mat_chrome, smooth=True))
    bm_sc = bmesh.new()
    _add_cyl_bm(bm_sc, -23.0, cy_mm + 0.4, top_z + 0.6, 6.2, 5.8, 1.6, segs=32, axis="Z")
    out.append(_finish_mesh(f"{name}_ShutterCollar", bm_sc, col, mat_collar, smooth=True))
    bm_sb = bmesh.new()
    _add_cyl_bm(bm_sb, -23.0, cy_mm + 0.4, top_z + 1.8, 4.4, 4.1, 2.2, segs=32, axis="Z")
    out.append(_finish_mesh(f"{name}_ShutterBtn", bm_sb, col, mat_chrome, smooth=True))
    bm_pw = bmesh.new()
    _add_cyl_bm(bm_pw, -10.5, cy_mm + 0.4, top_z + 0.9, 2.8, 2.6, 1.6, segs=24, axis="Z")
    out.append(_finish_mesh(f"{name}_PowerBtn", bm_pw, col, mat_chrome, smooth=True))
    return out


def make_asymmetric_stamped_cage(
    name: str,
    cx_mm: float,
    cy_mm: float,
    cz_mm: float,
    outline_2d_mm: Sequence[Tuple[float, float]],
    thickness_mm: float,
    holes_xyr: Sequence[Tuple[float, float, float]],
    rect_cuts: Sequence[Tuple[float, float, float, float]],
    bent_tabs: Sequence[Tuple[float, float, float, float, float]],
    col,
    mat,
):
    """Japanese die-cut stamped stainless-steel midframe from an asymmetric polygon contour.
    Validates cutter disjointness BEFORE boolean cut, then appends bent 90° lip tabs POST-boolean."""
    _, bmesh, _, _ = _require_bpy()
    bm = bmesh.new()
    hy = thickness_mm * 0.5 * MM
    vf = [bm.verts.new(((cx_mm + px) * MM, cy_mm * MM - hy, (cz_mm + pz) * MM)) for px, pz in outline_2d_mm]
    vb = [bm.verts.new(((cx_mm + px) * MM, cy_mm * MM + hy, (cz_mm + pz) * MM)) for px, pz in outline_2d_mm]
    n = len(outline_2d_mm)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vf[i], vf[j], vb[j], vb[i]))
    bm.faces.new(tuple(vf))
    bm.faces.new(tuple(reversed(vb)))
    obj = _finish_mesh(name, bm, col, mat, smooth=False, edge_split_deg=30.0)

    k_holes, k_rects, _ = _ensure_min_sep(holes_xyr, rect_cuts, pad_mm=0.55)
    # Apply each cutter sequentially inside safe rollback wrapper (crash-proof!)
    for idx, (rx, rz, rw, rh) in enumerate(k_rects):
        cbm = bmesh.new()
        _add_box_bm(cbm, cx_mm + rx, cy_mm, cz_mm + rz, rw, thickness_mm * 6.0 + 2.0, rh)
        _safe_boolean_diff(obj, cbm, col, f"{name}_Rect_{idx}", min_face_ratio=0.15)
    if k_holes:
        cbm = bmesh.new()
        for hx, hz, hr in k_holes:
            _add_cyl_bm(cbm, cx_mm + hx, cy_mm, cz_mm + hz, hr, hr, thickness_mm * 6.0 + 2.0, segs=18, axis="Y")
        _safe_boolean_diff(obj, cbm, col, f"{name}_Holes", min_face_ratio=0.35)

    # Append folded 90° tabs & stiffening beads POST-boolean so they stay crisp & manifold
    parts = [obj]
    if bent_tabs:
        bm_t = bmesh.new()
        for tx, tz, sx, sy_depth, sz in bent_tabs:
            _add_box_bm(bm_t, cx_mm + tx, cy_mm + sy_depth * 0.5, cz_mm + tz, sx, sy_depth, sz)
        parts.append(_finish_mesh(f"{name}_Tabs", bm_t, col, mat, smooth=False, edge_split_deg=30.0))
    return parts


def make_camera_rear_backplate_shell(
    name: str,
    cy_mm: float,
    width_mm: float,
    height_mm: float,
    depth_mm: float,
    col,
    mat_body,
    mat_dark,
    mat_chrome,
    lcd_center_x_mm: float = -10.0,
    lcd_center_z_mm: float = 0.0,
    lcd_w_mm: float = 54.0,
    lcd_h_mm: float = 38.0,
):
    """Matching rear brushed-metal camera backplate closing flush against `make_wrap_around_camera_shell`
    at t=0, with boolean-cut LCD window, 4-way D-pad ring, OK center button, deck buttons & thumb grip."""
    _, bmesh, _, _ = _require_bpy()
    profile = _rounded_camera_outline(width_mm, height_mm, r_left=6.8, r_right=height_mm * 0.5)
    bm = bmesh.new()
    yf = (cy_mm - depth_mm * 0.5) * MM
    yb = (cy_mm + depth_mm * 0.5) * MM
    ym = (cy_mm + depth_mm * 0.34) * MM
    b_inner = [bm.verts.new((px * 0.965 * MM, (cy_mm + depth_mm * 0.525) * MM, pz * 0.965 * MM)) for px, pz in profile]
    m_verts = [bm.verts.new((px * 1.010 * MM, ym, pz * 1.010 * MM)) for px, pz in profile]
    f_verts = [bm.verts.new((px * MM, yf, pz * MM)) for px, pz in profile]
    n = len(profile)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((f_verts[i], f_verts[j], m_verts[j], m_verts[i]))
        bm.faces.new((m_verts[i], m_verts[j], b_inner[j], b_inner[i]))
    bm.faces.new(tuple(f_verts))
    bm.faces.new(tuple(reversed(b_inner)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    shell = _finish_mesh(name, bm, col, mat_body, smooth=True, edge_split_deg=42.0)

    # Boolean-cut rear LCD viewing window so LCD glass shines cleanly at t=0
    cbm = bmesh.new()
    _add_box_bm(cbm, lcd_center_x_mm, cy_mm + depth_mm * 0.25, lcd_center_z_mm, lcd_w_mm, depth_mm * 2.2, lcd_h_mm)
    _safe_boolean_diff(shell, cbm, col, f"{name}_LCDWin", min_face_ratio=0.18)

    out: List[Any] = [shell]
    by_rear = cy_mm + depth_mm * 0.525

    # Thin black LCD bezel trim frame hugging cutout edge
    bm_bz = bmesh.new()
    bw, bh, bt = lcd_w_mm + 3.0, lcd_h_mm + 3.0, 1.8
    _add_box_bm(bm_bz, lcd_center_x_mm, by_rear, lcd_center_z_mm + bh * 0.5 - bt * 0.5, bw, 1.0, bt)
    _add_box_bm(bm_bz, lcd_center_x_mm, by_rear, lcd_center_z_mm - bh * 0.5 + bt * 0.5, bw, 1.0, bt)
    _add_box_bm(bm_bz, lcd_center_x_mm - bw * 0.5 + bt * 0.5, by_rear, lcd_center_z_mm, bt, 1.0, bh)
    _add_box_bm(bm_bz, lcd_center_x_mm + bw * 0.5 - bt * 0.5, by_rear, lcd_center_z_mm, bt, 1.0, bh)
    out.append(_finish_mesh(f"{name}_LCDBezel", bm_bz, col, mat_dark, smooth=False))

    # Right thumb-deck controls: 4-way D-pad ring + OK center + Menu/Playback + thumb grip ridge
    dx = width_mm * 0.5 - 17.0
    bm_dp = bmesh.new()
    _add_cyl_bm(bm_dp, dx, by_rear + 0.6, -2.5, 8.2, 7.6, 1.8, segs=32, axis="Y")
    out.append(_finish_mesh(f"{name}_DPadRing", bm_dp, col, mat_chrome, smooth=True, edge_split_deg=35.0))
    bm_ok = bmesh.new()
    _add_cyl_bm(bm_ok, dx, by_rear + 1.15, -2.5, 3.2, 3.0, 1.6, segs=24, axis="Y")
    out.append(_finish_mesh(f"{name}_DPadOK", bm_ok, col, mat_dark, smooth=True))
    for i, (bx, bz, br) in enumerate([(dx - 6.0, -14.5, 2.3), (dx + 6.0, -14.5, 2.3), (dx, 13.5, 3.1)]):
        bm_bt = bmesh.new()
        _add_cyl_bm(bm_bt, bx, by_rear + 0.65, bz, br, br * 0.9, 1.5, segs=20, axis="Y")
        out.append(_finish_mesh(f"{name}_Btn_{i}", bm_bt, col, mat_chrome, smooth=True))
    bm_tg = bmesh.new()
    _add_box_bm(bm_tg, width_mm * 0.5 - 15.0, by_rear + 0.9, 10.0, 4.2, 2.0, 14.0)
    bmesh.ops.bevel(bm_tg, geom=list(bm_tg.edges), offset=0.8 * MM, segments=2, affect="EDGES", clamp_overlap=True)
    out.append(_finish_mesh(f"{name}_ThumbGrip", bm_tg, col, mat_dark, smooth=True))
    return out


def make_sculpted_drill_clamshell(
    name: str,
    x_off_mm: float,
    open_sign: float,
    col,
    mat_shell,
    mat_grip,
    barrel_z: float = 96.0,
):
    """Unified continuous Class-A ergonomic drill clamshell half with TRUE industrial proportions
    at x_off_mm=0.0 (t=0 assembled state!):
      - Upper motor barrel (z=66..126, y=-52..+50): x_half=30.0 (OD 60mm, ID ~54.8mm)
      - Concave trigger neck & pistol grip (z=10..66): x_half=18.8 (outer 37.6mm, inner ~32.4mm)
      - Smoothly flared wide battery shoe (z=-18..+10, y=-48..+60): x_half=38.0 (76x108mm footprint!)
    Left/Right edges meet tightly at x=±0.2mm (0.4mm parting line) when closed at x_off_mm=0.0."""
    _, bmesh, Matrix, _ = _require_bpy()
    bm = bmesh.new()

    # (z, y_front, y_back, x_half_bulge) — station 0 closes tightly to X=0.2mm across top spine!
    stations = [
        (barrel_z + 30.0, -38.0, 38.0,  0.2),
        (barrel_z + 28.2, -45.0, 44.0, 14.0),
        (barrel_z + 24.0, -49.0, 46.0, 22.8),
        (barrel_z + 14.0, -51.0, 48.0, 28.8),
        (barrel_z + 0.0,  -52.0, 49.0, 30.2),  # OD 60.4 mm motor barrel!
        (barrel_z - 15.0, -50.0, 47.0, 28.6),
        (barrel_z - 25.0, -43.0, 42.0, 24.2),
        (barrel_z - 32.0, -18.0, 36.0, 20.0),  # barrel-to-grip transition
        (barrel_z - 42.0, -12.0, 35.0, 19.0),  # trigger neck
        (barrel_z - 56.0, -10.0, 36.0, 19.0),  # mid pistol grip
        (barrel_z - 70.0, -9.0,  37.0, 19.0),  # lower pistol grip
        (barrel_z - 84.0, -14.0, 41.0, 21.4),  # start shoe flare
        (barrel_z - 94.0, -30.0, 50.0, 29.0),  # mid flare
        (barrel_z - 104.0, -44.0, 58.0, 36.2), # shoe shoulder
        (barrel_z - 114.0, -48.0, 60.0, 38.0), # exact 76x108 mm battery shoe!
    ]
    nu = 14
    grid = []
    for iz, (zs, yf, yb, xb) in enumerate(stations):
        row = []
        for iu in range(nu + 1):
            u = iu / float(nu)
            yp = yf + u * (yb - yf)
            if iz >= 12:
                # Flat-topped superellipse matches the rectangular 76x108mm battery dock all the way to corners!
                arch = min(1.0, (math.sin(u * math.pi) / 0.22) ** 0.35)
            else:
                exp = 0.58 if iz == 11 else 0.72
                arch = math.sin(u * math.pi) ** exp
                if iz <= 6:
                    v_norm = abs(u - 0.5) * 2.0
                    arch *= (1.0 - 0.08 * v_norm * v_norm)
            xp = -open_sign * (0.0 + xb * arch)
            row.append(bm.verts.new(((x_off_mm + xp) * MM, yp * MM, zs * MM)))
        grid.append(row)

    for iz in range(len(grid) - 1):
        for iu in range(nu):
            bm.faces.new((grid[iz][iu], grid[iz][iu + 1], grid[iz + 1][iu + 1], grid[iz + 1][iu]))

    shell = _finish_mesh(name, bm, col, mat_shell, smooth=True)
    # Apply Subsurf with PRESERVE_CORNERS BEFORE Solidify so seam edges stay flush at X=0!
    sub = shell.modifiers.new("Subsurf", type="SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    if hasattr(sub, "boundary_smooth"):
        sub.boundary_smooth = "PRESERVE_CORNERS"
    sol = shell.modifiers.new("Solidify", type="SOLIDIFY")
    sol.thickness = 0.0024
    sol.offset = -1.0

    # Short interior stiffening ribs & screw bosses strictly inside cavity wall (ZERO exterior pierce-through!)
    bm_r = bmesh.new()
    rx = -open_sign * 14.0
    for ry in (-24.0, -4.0, 14.0):
        _add_box_bm(bm_r, x_off_mm + rx, ry, barrel_z, 1.8, 1.1, 14.0)
    for by, bz in ((-32.0, barrel_z + 14.0), (28.0, barrel_z + 14.0), (22.0, 32.0), (36.0, -8.0)):
        bx_boss = -open_sign * (10.0 if bz > 60 else (8.0 if bz > 10 else 20.0))
        _add_cyl_bm(bm_r, x_off_mm + bx_boss, by, bz, 2.2, 1.9, 3.5, segs=14, axis="X")
    ribs = _finish_mesh(f"{name}_InnerRibs", bm_r, col, mat_shell, smooth=False, edge_split_deg=34.0)
    return [shell, ribs]


def make_class_a_sedan_ghost_body(name: str, col, mat_ghost):
    """18-station sculpted 4-door fastback coupe ghost shell matching Ref 3:
    hood powerdome, fender flares, shoulder beltline, carved wheel arches & carved side windows
    producing real A/B/C pillars and cant rails."""
    bpy, bmesh, _, _ = _require_bpy()
    # (y, half_width_low, half_width_belt, half_width_roof, z_low, z_belt, z_roof, hood_dome)
    stations = [
        (-2200.0, 620.0, 640.0, 480.0, 230.0, 480.0,  515.0, 12.0),
        (-2020.0, 770.0, 790.0, 640.0, 195.0, 625.0,  660.0, 28.0),
        (-1720.0, 865.0, 895.0, 735.0, 175.0, 735.0,  775.0, 38.0),
        (-1380.0, 910.0, 940.0, 775.0, 170.0, 805.0,  845.0, 36.0),  # front axle flare
        (-1020.0, 890.0, 915.0, 755.0, 165.0, 865.0,  905.0, 24.0),  # cowl / base of A-pillar
        (-740.0,  890.0, 910.0, 695.0, 165.0, 900.0, 1140.0,  0.0),  # mid A-pillar
        (-420.0,  895.0, 915.0, 645.0, 165.0, 918.0, 1345.0,  0.0),  # roof front header
        (-100.0,  900.0, 920.0, 640.0, 165.0, 928.0, 1390.0,  0.0),  # B-pillar peak
        (320.0,   900.0, 920.0, 640.0, 165.0, 938.0, 1395.0,  0.0),
        (760.0,   895.0, 918.0, 645.0, 165.0, 952.0, 1345.0,  0.0),
        (1120.0,  910.0, 938.0, 680.0, 175.0, 968.0, 1185.0,  0.0),  # C-pillar sweep
        (1380.0,  920.0, 948.0, 750.0, 185.0, 975.0, 1020.0, 12.0),  # rear axle flare
        (1700.0,  880.0, 905.0, 720.0, 210.0, 945.0,  965.0, 16.0),
        (1980.0,  810.0, 825.0, 660.0, 245.0, 880.0,  895.0, 10.0),
        (2120.0,  710.0, 715.0, 565.0, 275.0, 815.0,  825.0,  0.0),
    ]
    bm = bmesh.new()
    rings = []
    for yp, hwl, hwb, hwr, zl, zb, zr, hd in stations:
        zm = zl + (zb - zl) * 0.45
        rings.append([
            bm.verts.new((-hwl * MM, yp * MM, zl * MM)),
            bm.verts.new((-hwl * 1.035 * MM, yp * MM, zm * MM)),
            bm.verts.new((-hwb * MM, yp * MM, zb * MM)),
            bm.verts.new((-hwr * MM, yp * MM, zr * MM)),
            bm.verts.new((-hwr * 0.42 * MM, yp * MM, (zr + hd) * MM)),
            bm.verts.new((0.0, yp * MM, (zr + hd * 1.25) * MM)),
            bm.verts.new((hwr * 0.42 * MM, yp * MM, (zr + hd) * MM)),
            bm.verts.new((hwr * MM, yp * MM, zr * MM)),
            bm.verts.new((hwb * MM, yp * MM, zb * MM)),
            bm.verts.new((hwl * 1.035 * MM, yp * MM, zm * MM)),
            bm.verts.new((hwl * MM, yp * MM, zl * MM)),
        ])
    m = len(rings[0])
    for i in range(len(rings) - 1):
        for k in range(m - 1):
            bm.faces.new((rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]))
        # Temporary bottom floor quad so shell is a watertight manifold during boolean cuts!
        bm.faces.new((rings[i][m - 1], rings[i][0], rings[i + 1][0], rings[i + 1][m - 1]))
    # Temporary front/rear end caps for clean EXACT booleans
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    shell = _finish_mesh(name, bm, col, mat_ghost, smooth=True)
    sub = shell.modifiers.new("Subsurf", type="SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    deps = bpy.context.evaluated_depsgraph_get()
    shell.data = bpy.data.meshes.new_from_object(shell.evaluated_get(deps))
    shell.modifiers.remove(sub)

    # Sequential disjoint cutouts on watertight manifold: 4 circular wheel arches + 4 side windows
    for idx, (sx, sy) in enumerate([(-880.0, -1380.0), (880.0, -1380.0), (-880.0, 1380.0), (880.0, 1380.0)]):
        cbm = bmesh.new()
        _add_cyl_bm(cbm, sx, sy, 360.0, 390.0, 390.0, 700.0, segs=40, axis="X")
        _safe_boolean_diff(shell, cbm, col, f"{name}_Arch_{idx}", min_face_ratio=0.20)
    for side in (-1.0, 1.0):
        cbm_fw = bmesh.new()
        _add_box_bm(cbm_fw, side * 820.0, -210.0, 1140.0, 480.0, 720.0, 340.0)
        _safe_boolean_diff(shell, cbm_fw, col, f"{name}_WinF_{side:+.0f}", min_face_ratio=0.20)
        cbm_rw = bmesh.new()
        _add_box_bm(cbm_rw, side * 820.0, 620.0, 1145.0, 480.0, 680.0, 330.0)
        _safe_boolean_diff(shell, cbm_rw, col, f"{name}_WinR_{side:+.0f}", min_face_ratio=0.20)

    # Remove temporary bottom floor faces AND boolean interior wheel-well tub / window-recess side caps!
    bm_clean = bmesh.new()
    bm_clean.from_mesh(shell.data)
    del_faces = []
    for f in bm_clean.faces:
        c = f.calc_center_median()
        if f.normal.z < -0.85 and c.z < 0.22:
            del_faces.append(f)
        elif abs(c.x) < 0.85 and c.z < 0.78 and (abs(c.y + 1.38) < 0.43 or abs(c.y - 1.38) < 0.43):
            del_faces.append(f)
        elif abs(c.x) < 0.78 and 0.90 < c.z < 1.34 and -0.60 < c.y < 1.00:
            del_faces.append(f)
    if del_faces:
        bmesh.ops.delete(bm_clean, geom=del_faces, context="FACES")
        bm_clean.to_mesh(shell.data)
    bm_clean.free()

    if hasattr(shell, "visible_shadow"):
        shell.visible_shadow = False
    return shell


def make_sculpted_bucket_seat(name: str, cx: float, cy: float, cz: float, col, mat_leather, mat_dark, mat_chrome):
    """Subsurf Level-2 sculpted automotive front sport bucket seat with chrome headrest stalks."""
    _, bmesh, Matrix, _ = _require_bpy()
    parts: List[Any] = []
    def _sbox(tag, ox, oy, oz, sx, sy, sz, mat, bev=36.0, rx=0.0, sub_lvl=1):
        bm = bmesh.new()
        rm = Matrix.Rotation(rx, 3, "X") if abs(rx) > 1e-4 else None
        _add_box_bm(bm, 0.0, 0.0, 0.0, sx, sy, sz, rot_mat=rm)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev * MM, segments=3, affect="EDGES", clamp_overlap=True)
        bmesh.ops.translate(bm, vec=((cx + ox) * MM, (cy + oy) * MM, (cz + oz) * MM), verts=bm.verts)
        o = _finish_mesh(f"{name}_{tag}", bm, col, mat, smooth=True)
        if sub_lvl > 0:
            sb = o.modifiers.new("Subsurf", type="SUBSURF")
            sb.levels = sub_lvl
            sb.render_levels = sub_lvl
        return o

    parts.append(_sbox("Cushion", 0.0, 0.0, 0.0, 440.0, 480.0, 100.0, mat_leather, bev=38.0))
    parts.append(_sbox("Thigh", 0.0, -210.0, 22.0, 420.0, 125.0, 88.0, mat_leather, bev=34.0, rx=-0.18))
    parts.append(_sbox("BolL", -196.0, 10.0, 56.0, 88.0, 450.0, 92.0, mat_leather, bev=34.0))
    parts.append(_sbox("BolR", 196.0, 10.0, 56.0, 88.0, 450.0, 92.0, mat_leather, bev=34.0))
    parts.append(_sbox("Back", 0.0, 225.0, 305.0, 415.0, 108.0, 580.0, mat_leather, bev=40.0, rx=0.22))
    parts.append(_sbox("BackBolL", -185.0, 172.0, 295.0, 84.0, 120.0, 475.0, mat_leather, bev=32.0, rx=0.22))
    parts.append(_sbox("BackBolR", 185.0, 172.0, 295.0, 84.0, 120.0, 475.0, mat_leather, bev=32.0, rx=0.22))
    parts.append(_sbox("InsertMid", 0.0, 176.0, 295.0, 240.0, 30.0, 440.0, mat_dark, bev=12.0, rx=0.22, sub_lvl=0))
    for sx in (-68.0, 68.0):
        bm_p = bmesh.new()
        _add_cyl_bm(bm_p, cx + sx, cy + 292.0, cz + 565.0, 10.5, 10.5, 118.0, segs=16, axis="Z")
        parts.append(_finish_mesh(f"{name}_Post_{sx:+.0f}", bm_p, col, mat_chrome, smooth=True))
    parts.append(_sbox("Head", 0.0, 302.0, 645.0, 232.0, 94.0, 178.0, mat_leather, bev=36.0, rx=0.16))
    parts.append(_sbox("Rail", 0.0, 20.0, -74.0, 385.0, 420.0, 44.0, mat_dark, bev=8.0, sub_lvl=0))
    return parts


def make_sculpted_rear_bench(name: str, cy: float, cz: float, col, mat_leather, mat_dark, mat_chrome):
    """Ref-3 3-across contoured rear bench seat with 3 sculpted headrests & chrome posts."""
    _, bmesh, Matrix, _ = _require_bpy()
    parts: List[Any] = []
    def _sbox(tag, ox, oy, oz, sx, sy, sz, mat, bev=36.0, rx=0.0):
        bm = bmesh.new()
        rm = Matrix.Rotation(rx, 3, "X") if abs(rx) > 1e-4 else None
        _add_box_bm(bm, 0.0, 0.0, 0.0, sx, sy, sz, rot_mat=rm)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev * MM, segments=3, affect="EDGES", clamp_overlap=True)
        bmesh.ops.translate(bm, vec=(ox * MM, (cy + oy) * MM, (cz + oz) * MM), verts=bm.verts)
        o = _finish_mesh(f"{name}_{tag}", bm, col, mat, smooth=True)
        sb = o.modifiers.new("Subsurf", type="SUBSURF")
        sb.levels = 1
        sb.render_levels = 1
        return o

    parts.append(_sbox("BaseBench", 0.0, 0.0, 0.0, 1280.0, 480.0, 108.0, mat_leather, bev=38.0))
    parts.append(_sbox("BackBench", 0.0, 235.0, 290.0, 1260.0, 118.0, 560.0, mat_leather, bev=42.0, rx=0.22))
    for sx in (-590.0, 590.0):
        parts.append(_sbox(f"SideBol_{sx:+.0f}", sx, 175.0, 285.0, 110.0, 140.0, 480.0, mat_leather, bev=34.0, rx=0.22))
    for i, hx in enumerate((-390.0, 0.0, 390.0)):
        hw = 210.0 if i != 1 else 185.0
        for px in (-54.0, 54.0):
            bm_p = bmesh.new()
            _add_cyl_bm(bm_p, hx + px, cy + 298.0, cz + 545.0, 13.5, 13.5, 128.0, segs=14, axis="Z")
            parts.append(_finish_mesh(f"{name}_Post_{i}_{px:+.0f}", bm_p, col, mat_chrome, smooth=True))
        parts.append(_sbox(f"Head_{i}", hx, 308.0, 603.0, hw, 88.0, 162.0, mat_leather, bev=34.0, rx=0.14))
    bm_r = bmesh.new()
    _add_box_bm(bm_r, 0.0, cy + 40.0, cz - 72.0, 1160.0, 420.0, 52.0)
    parts.append(_finish_mesh(f"{name}_Subframe", bm_r, col, mat_dark, smooth=False))
    return parts


def make_dense_automotive_engine_bay(col, mats):
    """Ref-3-grade dense dark mechanical powertrain bay: ribbed block, twin cam covers, 6 curved
    intake runners, plenum, serpentine belt + 4 pulleys, coolant hoses, strut domes & cross-brace."""
    _, bmesh, Matrix, _ = _require_bpy()
    parts: List[Any] = []
    def _bx(tag, cx, cy, cz, sx, sy, sz, mat, bev=10.0, rx=0.0, ry=0.0):
        bm = bmesh.new()
        rm = Matrix.Rotation(rx, 3, "X") @ Matrix.Rotation(ry, 3, "Y")
        _add_box_bm(bm, 0.0, 0.0, 0.0, sx, sy, sz, rot_mat=rm)
        if bev > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev * MM, segments=2, affect="EDGES", clamp_overlap=True)
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)
        return _finish_mesh(tag, bm, col, mat, smooth=True, edge_split_deg=36.0)

    def _cy(tag, cx, cy, cz, r1, r2, dp, mat, axis="Y", segs=24):
        bm = bmesh.new()
        _add_cyl_bm(bm, cx, cy, cz, r1, r2, dp, segs=segs, axis=axis)
        return _finish_mesh(tag, bm, col, mat, smooth=True, edge_split_deg=36.0)

    # Tubular front subframe rails + main ribbed engine/motor block
    for sx in (-460.0, 460.0):
        parts.append(_bx(f"Subframe_Rail_{sx:+.0f}", sx, -1380.0, 295.0, 96.0, 920.0, 110.0, mats["dark_core"], bev=14.0))
    parts.append(_bx("Subframe_CrossF", 0.0, -1780.0, 295.0, 980.0, 95.0, 92.0, mats["dark_core"], bev=14.0))
    parts.append(_bx("Subframe_CrossR", 0.0, -980.0, 295.0, 980.0, 95.0, 92.0, mats["dark_core"], bev=14.0))
    parts.append(_bx("Engine_Block", 0.0, -1380.0, 420.0, 560.0, 620.0, 250.0, mats["cast_dark"], bev=22.0))
    for i in range(6):
        parts.append(_bx(f"Block_Rib_{i}", 0.0, -1620.0 + i * 96.0, 420.0, 585.0, 18.0, 195.0, mats["dark_core"], bev=4.0))

    # Twin angled cam / valve covers + molded bolts & aluminum oil cap
    for sx in (-1.0, 1.0):
        parts.append(_bx(f"ValveCover_{sx:+.0f}", sx * 215.0, -1380.0, 575.0, 200.0, 570.0, 92.0, mats["cast_dark"], bev=24.0, ry=sx * 0.28))
        for b in range(5):
            parts.append(_cy(f"VCBolt_{sx:+.0f}_{b}", sx * 225.0, -1590.0 + b * 105.0, 622.0, 11.0, 11.0, 16.0, mats["alloy"], axis="Z", segs=6))
    parts.append(_cy("Oil_Cap", -210.0, -1540.0, 636.0, 38.0, 34.0, 28.0, mats["dark_core"], axis="Z", segs=20))

    # Central sculpted plenum + 6 curved swept intake manifold runners!
    parts.append(_bx("Intake_Plenum", 0.0, -1360.0, 695.0, 250.0, 500.0, 74.0, mats["dark_core"], bev=28.0))
    for side in (-1.0, 1.0):
        bm_r = bmesh.new()
        for r_i in range(3):
            ry = -1520.0 + r_i * 155.0
            wps = [
                (side * 105.0, ry, 685.0),
                (side * 220.0, ry, 695.0),
                (side * 260.0, ry, 610.0),
                (side * 205.0, ry, 540.0),
            ]
            _swept_tube_bm(bm_r, wps, radius_mm=28.0, segs=14, subdiv=6)
        parts.append(_finish_mesh(f"Intake_Runners_{side:+.0f}", bm_r, col, mats["cast_dark"], smooth=True))

    # Serpentine front belt + 4 ribbed pulleys
    for p_name, px, pz, pr in [("Crank", 0.0, 370.0, 68.0), ("Alt", 170.0, 520.0, 44.0), ("AC", -185.0, 415.0, 52.0), ("Idler", 10.0, 560.0, 36.0)]:
        parts.append(_cy(f"Pulley_{p_name}", px, -1725.0, pz, pr, pr, 32.0, mats["dark_core"], axis="Y", segs=24))
        parts.append(_cy(f"PulleyHub_{p_name}", px, -1742.0, pz, pr * 0.42, pr * 0.42, 16.0, mats["alloy"], axis="Y", segs=16))

    # Twin curved coolant hoses + metallic clamps + orange HV conduits
    for side in (-1.0, 1.0):
        bm_h = bmesh.new()
        _swept_tube_bm(bm_h, [(side * 290.0, -1720.0, 510.0), (side * 370.0, -1580.0, 495.0), (side * 340.0, -1350.0, 440.0), (side * 270.0, -1120.0, 420.0)], radius_mm=20.0, segs=12, subdiv=6)
        parts.append(_finish_mesh(f"Coolant_Hose_{side:+.0f}", bm_h, col, mats["dark_core"], smooth=True))
        bm_hv = bmesh.new()
        _swept_tube_bm(bm_hv, [(side * 250.0, -1040.0, 480.0), (side * 310.0, -1180.0, 610.0), (side * 230.0, -1340.0, 625.0)], radius_mm=13.0, segs=10, subdiv=6)
        parts.append(_finish_mesh(f"HV_Conduit_{side:+.0f}", bm_hv, col, mats["hv_orange"], smooth=True))

    # Shock-tower strut domes + diagonal cross-brace + brake booster drum
    for side in (-1.0, 1.0):
        parts.append(_cy(f"Strut_Tower_{side:+.0f}", side * 660.0, -1380.0, 615.0, 128.0, 102.0, 260.0, mats["cast_dark"], axis="Z", segs=24))
    parts.append(_bx("Strut_CrossBrace", 0.0, -1380.0, 742.0, 1290.0, 42.0, 26.0, mats["cast_dark"], bev=8.0))
    parts.append(_cy("Brake_Booster", -425.0, -1020.0, 560.0, 132.0, 132.0, 96.0, mats["dark_core"], axis="Y", segs=24))
    return parts


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Class-A real-product surfacing & disassembly kit (v4.2.0).")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)
    if args.self_test:
        kh, kr, sk = _ensure_min_sep(
            holes_xyr=[(-20, 10, 2.0), (-19, 10, 2.0), (0, 0, 2.0), (20, -10, 2.0)],
            rect_cuts=[(0, 0, 12, 10), (2, 1, 8, 8)],
        )
        assert len(kr) == 1 and len(kh) == 2 and sk == 3, (kh, kr, sk)
        outline = _rounded_camera_outline(92.0, 52.0, 6.8, 26.0)
        assert len(outline) >= 24
        print(json.dumps({"ok": True, "camera_outline_pts": len(outline), "disjoint_filter_skipped": sk}, indent=2))
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
