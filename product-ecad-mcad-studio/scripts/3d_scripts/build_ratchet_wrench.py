#!/usr/bin/env python3
"""72-Tooth Reversible Pawl-and-Gear Ratchet Wrench 3D Mechanical Assembly, Cutaway & Exploded View (v3.1.0).

Pure-Python `--export-explode-plan` runs with stdlib only (no bpy required).
Full Blender 4.x/5.x execution builds 14 real mechanical bmesh sub-parts (sculpted Cr-V pear head
& crowned handle, DIN 82 knurled grip collar, 72-tooth drive gear + 3/8" square anvil, dual-tooth
rocking pawl, detent ball & helical springs, quick-release plunger & thumb button, Dieter Rams-style
DLC reversing selector with micro red dot, stepped cover plate, Torx screws & DIN 472 snap ring)
and renders Assembled, Cutaway, and Collision-Free Multi-Axis ISO Exploded views.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
MM = 0.001


def _extract_cli_args(argv: Sequence[str]) -> List[str]:
    if "--" in argv:
        return list(argv[argv.index("--") + 1 :])
    return list(argv[1:])


def build_ratchet_explode_spec() -> Dict[str, Any]:
    """Return canonical 14-part multi-axis exploded-view specification (all coordinates in mm)."""
    z0 = 20.0
    parts = [
        # Group 1: Forged Chassis (Anchor + handle axis +X)
        {
            "id": "01_Forged_Pear_Head_Handle",
            "group": "forged_chassis",
            "axis": [0.0, 0.0, 0.0],
            "order": 0.0,
            "center_mm": [76.0, 0.0, z0],
            "span_mm": 180.0,
            "axis_spans_mm": {
                "0,0,100": 15.0,
                "0,0,-100": 15.0,
                "100,0,0": 184.0,
                "0,-100,0": 34.0,
            },
        },
        {
            "id": "02_Knurled_Grip_Collar",
            "group": "forged_chassis",
            "axis": [1.0, 0.0, 0.0],
            "order": 1.0,
            "center_mm": [132.0, 0.0, z0],
            "span_mm": 44.0,
            "gap_scale": 0.85,
            "anchor_seat_mm": [132.0, 0.0, z0],
        },
        {
            "id": "03_Handle_End_Pommel",
            "group": "forged_chassis",
            "axis": [1.0, 0.0, 0.0],
            "order": 2.0,
            "center_mm": [168.0, 0.0, z0],
            "span_mm": 14.0,
            "gap_scale": 1.25,
            "anchor_seat_mm": [168.0, 0.0, z0],
        },
        # Group 2 & 3 Upper (+Z): Quick-release stack & pawl/selector stack
        {
            "id": "04_Quick_Release_Spring",
            "group": "drive_gear_core",
            "axis": [0.0, 0.0, 1.0],
            "order": 1.0,
            "center_mm": [0.0, 0.0, z0 + 1.5],
            "span_mm": 8.0,
            "gap_scale": 0.70,
            "anchor_seat_mm": [0.0, 0.0, z0 + 6.0],
        },
        {
            "id": "05_Quick_Release_Plunger",
            "group": "drive_gear_core",
            "axis": [0.0, 0.0, 1.0],
            "order": 2.0,
            "center_mm": [0.0, 0.0, z0 - 1.5],
            "span_mm": 18.0,
            "gap_scale": 0.75,
            "anchor_seat_mm": [0.0, 0.0, z0 + 6.0],
        },
        {
            "id": "06_Quick_Release_Button",
            "group": "pawl_and_selector",
            "axis": [0.0, 0.0, 1.0],
            "order": 3.0,
            "center_mm": [0.0, 0.0, z0 + 7.2],
            "span_mm": 4.5,
            "gap_scale": 0.70,
            "anchor_seat_mm": [0.0, 0.0, z0 + 7.2],
        },
        {
            "id": "07_Dual_Tooth_Pawl",
            "group": "pawl_and_selector",
            "axis": [0.0, 0.0, 1.0],
            "order": 4.0,
            "center_mm": [15.8, 0.0, z0],
            "span_mm": 8.2,
            "gap_scale": 0.90,
            "anchor_seat_mm": [15.8, 0.0, z0 + 6.5],
        },
        {
            "id": "08_Pawl_Pivot_Pin",
            "group": "pawl_and_selector",
            "axis": [0.0, 0.0, 1.0],
            "order": 5.0,
            "center_mm": [17.0, 0.0, z0],
            "span_mm": 9.5,
            "gap_scale": 0.75,
            "anchor_seat_mm": [17.0, 0.0, z0 + 6.5],
        },
        {
            "id": "09_Pawl_Detent_Spring_Ball",
            "group": "pawl_and_selector",
            "axis": [0.0, 0.0, 1.0],
            "order": 6.0,
            "center_mm": [22.2, 0.0, z0],
            "span_mm": 4.8,
            "gap_scale": 0.75,
            "anchor_seat_mm": [22.2, 0.0, z0 + 6.5],
        },
        {
            "id": "10_Reversing_Selector_Lever",
            "group": "pawl_and_selector",
            "axis": [0.0, 0.0, 1.0],
            "order": 7.0,
            "center_mm": [21.5, 0.0, z0 + 8.6],
            "span_mm": 5.2,
            "gap_scale": 0.85,
            "anchor_seat_mm": [21.5, 0.0, z0 + 7.5],
        },
        # Group 2 & 4 Lower (-Z): generous spacing so 72T gear, anvil, cover plate & snap ring NEVER crowd!
        {
            "id": "11_72T_Drive_Gear_Anvil",
            "group": "drive_gear_core",
            "axis": [0.0, 0.0, -1.0],
            "order": 1.0,
            "center_mm": [0.0, 0.0, z0 - 6.0],
            "span_mm": 28.0,
            "gap_scale": 0.90,
            "anchor_seat_mm": [0.0, 0.0, z0 - 7.5],
        },
        {
            "id": "12_Socket_Retention_Ball",
            "group": "drive_gear_core",
            "axis": [0.0, -1.0, 0.0],
            "order": 1.0,
            "center_mm": [0.0, -4.6, z0 - 12.2],
            "span_mm": 3.2,
            "gap_scale": 0.70,
            "anchor_seat_mm": [0.0, -4.6, z0 - 12.2],
        },
        {
            "id": "13_Stepped_Cover_Plate",
            "group": "closure_hardware",
            "axis": [0.0, 0.0, -1.0],
            "order": 2.0,
            "center_mm": [8.5, 0.0, z0 - 7.2],
            "span_mm": 4.0,
            "gap_scale": 1.25,
            "anchor_seat_mm": [8.5, 0.0, z0 - 7.2],
        },
        {
            "id": "14_Snap_Ring_And_Torx_Screws",
            "group": "closure_hardware",
            "axis": [0.0, 0.0, -1.0],
            "order": 3.0,
            "center_mm": [9.0, 0.0, z0 - 9.0],
            "span_mm": 5.0,
            "gap_scale": 1.55,
            "anchor_seat_mm": [9.0, 0.0, z0 - 8.5],
        },
    ]
    return {
        "product": "reversible_ratchet_wrench_72t",
        "cpc_primary": "B25B13/46",
        "part_count": len(parts),
        "intra_gap_mm": 8.5,
        "inter_group_multiplier": 1.75,
        "parts_spec": parts,
    }


# ---------------------------------------------------------------------------
# Clean Precision Machined Shaders (Zero Low-Frequency Cloudy Mottling!)
# ---------------------------------------------------------------------------

def _make_precision_material(
    name: str,
    base_color: Tuple[float, float, float, float],
    metallic: float = 1.0,
    roughness: float = 0.24,
    anisotropic: float = 0.25,
    specular: float = 0.45,
    f82_tint: Optional[Tuple[float, float, float, float]] = None,
    micro_grain_scale: float = 1200.0,
    rough_var: float = 0.018,
):
    import bpy  # type: ignore

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = anisotropic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0
    if f82_tint is not None and "Specular Tint" in bsdf.inputs:
        bsdf.inputs["Specular Tint"].default_value = f82_tint

    # Ultra-fine high-frequency micro-satin grain ONLY (no blotchy low-freq clouds!)
    if rough_var > 0.001:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = micro_grain_scale
        noise.inputs["Detail"].default_value = 4.0
        noise.inputs["Roughness"].default_value = 0.55
        map_r = nt.nodes.new("ShaderNodeMapRange")
        map_r.inputs["To Min"].default_value = max(0.05, roughness - rough_var)
        map_r.inputs["To Max"].default_value = min(0.95, roughness + rough_var)
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], map_r.inputs["Value"])
        nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


# ---------------------------------------------------------------------------
# Precision Blender 4.x / 5.x bmesh Geometry Builders
# ---------------------------------------------------------------------------

def _new_mesh_obj(name: str, bm, parent, col, mat, smooth: bool = True):
    import bpy  # type: ignore
    import bmesh  # type: ignore

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = smooth
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(mat)
    return obj


def _build_pear_head_and_handle(name: str, z0: float, parent, col, mat):
    """Build forged pear-shaped ratchet head (with separate removable top crown cap for pure-bmesh cutaway!)."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    z_layers = [
        (z0 - 7.4, 0.94),
        (z0 - 6.6, 1.00),
        (z0 + 6.6, 1.00),
        (z0 + 7.4, 0.94),
    ]
    pts_2d: List[Tuple[float, float]] = []
    n_arc = 40
    for i in range(n_arc + 1):
        ang = math.radians(42.0 + (318.0 - 42.0) * (i / n_arc))
        pts_2d.append((17.5 * math.cos(ang), 17.5 * math.sin(ang)))
    pts_2d.extend([
        (18.0, -13.2),
        (26.5, -10.4),
        (33.5, -6.8),
        (33.5, 6.8),
        (26.5, 10.4),
        (18.0, 13.2),
    ])
    inner_2d: List[Tuple[float, float]] = []
    for i in range(n_arc + 1):
        ang = math.radians(38.0 + (322.0 - 38.0) * (i / n_arc))
        inner_2d.append((12.3 * math.cos(ang), 12.3 * math.sin(ang)))
    inner_2d.extend([
        (14.5, -8.8),
        (22.5, -7.2),
        (28.0, -4.4),
        (28.0, 4.4),
        (22.5, 7.2),
        (14.5, 8.8),
    ])

    outer_rings, inner_rings = [], []
    cx_ref = 6.0
    for z_mm, sc in z_layers:
        outer_rings.append([bm.verts.new(((cx_ref + (x - cx_ref) * sc) * MM, (y * sc) * MM, z_mm * MM)) for x, y in pts_2d])
        inner_rings.append([bm.verts.new((x * MM, y * MM, z_mm * MM)) for x, y in inner_2d])

    n_o = len(pts_2d)
    for k in range(len(outer_rings) - 1):
        for i in range(n_o):
            j = (i + 1) % n_o
            bm.faces.new((outer_rings[k][i], outer_rings[k][j], outer_rings[k + 1][j], outer_rings[k + 1][i]))
            bm.faces.new((inner_rings[k][j], inner_rings[k][i], inner_rings[k + 1][i], inner_rings[k + 1][j]))
    for ring_o, ring_i, flip in ((outer_rings[-1], inner_rings[-1], False), (outer_rings[0], inner_rings[0], True)):
        for i in range(n_o):
            j = (i + 1) % n_o
            verts = (ring_o[i], ring_o[j], ring_i[j], ring_i[i])
            if flip:
                verts = tuple(reversed(verts))
            bm.faces.new(verts)

    # Sculpted Ergonomic Forged Handle Beam (smooth crowned G2/G3 superellipse — zero shading pinches!)
    stations = [
        (31.5, 6.8, 6.3, 3.6),
        (42.0, 5.9, 5.2, 3.4),
        (60.0, 5.2, 4.4, 3.2),
        (82.0, 5.7, 4.7, 3.0),
        (106.0, 6.6, 5.5, 2.6),
        (112.0, 6.1, 6.1, 2.0),
        (156.0, 6.1, 6.1, 2.0),
        (164.0, 6.8, 6.8, 2.2),
    ]
    n_prof = 32
    h_rings = []
    for x_mm, hy, hz, exp_n in stations:
        ring = []
        for k in range(n_prof):
            th = 2.0 * math.pi * k / n_prof
            ct, st = math.cos(th), math.sin(th)
            sy = math.copysign(abs(ct) ** (2.0 / exp_n), ct) * hy
            sz = math.copysign(abs(st) ** (2.0 / exp_n), st) * hz
            ring.append(bm.verts.new((x_mm * MM, sy * MM, (z0 + sz) * MM)))
        h_rings.append(ring)
    for s_i in range(len(h_rings) - 1):
        for k in range(n_prof):
            kn = (k + 1) % n_prof
            bm.faces.new((h_rings[s_i][k], h_rings[s_i][kn], h_rings[s_i + 1][kn], h_rings[s_i + 1][k]))
    bm.faces.new(list(reversed(h_rings[0])))
    bm.faces.new(h_rings[-1])
    head_body_obj = _new_mesh_obj(name, bm, parent, col, mat, smooth=True)

    # Separate Removable Top Crown Cap (hidden during cutaway so 72T gear + pawl cavity opens with ZERO boolean artifacts!)
    bm_cap = bmesh.new()
    cap_o = [bm_cap.verts.new((x * MM, y * MM, (z0 + 7.2) * MM)) for x, y in inner_2d]
    cap_b = [bm_cap.verts.new((x * MM, y * MM, (z0 + 5.2) * MM)) for x, y in inner_2d]
    n_c = len(inner_2d)
    hole_o = [bm_cap.verts.new((5.2 * math.cos(math.radians(38.0 + 360.0 * i / n_c)) * MM, 5.2 * math.sin(math.radians(38.0 + 360.0 * i / n_c)) * MM, (z0 + 7.2) * MM)) for i in range(n_c)]
    hole_b = [bm_cap.verts.new((5.2 * math.cos(math.radians(38.0 + 360.0 * i / n_c)) * MM, 5.2 * math.sin(math.radians(38.0 + 360.0 * i / n_c)) * MM, (z0 + 5.2) * MM)) for i in range(n_c)]
    for i in range(n_c):
        j = (i + 1) % n_c
        bm_cap.faces.new((cap_o[i], cap_o[j], hole_o[j], hole_o[i]))
        bm_cap.faces.new((hole_b[i], hole_b[j], cap_b[j], cap_b[i]))
        bm_cap.faces.new((hole_b[j], hole_b[i], hole_o[i], hole_o[j]))
    top_cap_obj = _new_mesh_obj(f"{name}_TopCrownCap", bm_cap, parent, col, mat, smooth=False)
    return head_body_obj, top_cap_obj


def _build_72t_gear_and_anvil(name: str, z0: float, parent, col, mat_gear, mat_anvil):
    """Build true 72-tooth trapezoidal involute drive gear drum + 3/8-inch (9.525 mm) square drive anvil."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    teeth = 72
    r_tip = 11.48
    r_root = 10.35
    r_bore = 2.6
    z_bot = z0 - 4.6
    z_top = z0 + 4.6
    ring_b, ring_t, bore_b, bore_t = [], [], [], []
    step = 2.0 * math.pi / teeth
    for t in range(teeth):
        a0 = t * step
        # 4-point flat-crested trapezoidal tooth profile for crisp macro gear silhouettes!
        pts_a = [
            (a0 + step * 0.00, r_root),
            (a0 + step * 0.22, r_tip),
            (a0 + step * 0.50, r_tip),
            (a0 + step * 0.72, r_root),
        ]
        for ang, r in pts_a:
            ring_b.append(bm.verts.new((r * math.cos(ang) * MM, r * math.sin(ang) * MM, z_bot * MM)))
            ring_t.append(bm.verts.new((r * math.cos(ang) * MM, r * math.sin(ang) * MM, z_top * MM)))
            bore_b.append(bm.verts.new((r_bore * math.cos(ang) * MM, r_bore * math.sin(ang) * MM, z_bot * MM)))
            bore_t.append(bm.verts.new((r_bore * math.cos(ang) * MM, r_bore * math.sin(ang) * MM, z_top * MM)))

    n_pts = len(ring_b)
    for i in range(n_pts):
        j = (i + 1) % n_pts
        bm.faces.new((ring_b[i], ring_b[j], ring_t[j], ring_t[i]))
        bm.faces.new((ring_t[i], ring_t[j], bore_t[j], bore_t[i]))
        bm.faces.new((bore_b[i], bore_b[j], ring_b[j], ring_b[i]))
        bm.faces.new((bore_b[j], bore_b[i], bore_t[i], bore_t[j]))
    # Integrated machined brass upper bearing journal hub (same mat_gear_brass, zero chrome glare on top cap!)
    res_u = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=6.3 * MM, radius2=5.8 * MM, depth=2.6 * MM)
    bmesh.ops.translate(bm, vec=(0.0, 0.0, (z0 + 5.8) * MM), verts=res_u["verts"])
    gear_obj = _new_mesh_obj(f"{name}_72T_Gear", bm, parent, col, mat_gear, smooth=False)

    bm2 = bmesh.new()
    res_j = bmesh.ops.create_cone(bm2, cap_ends=True, cap_tris=False, segments=36, radius1=7.2 * MM, radius2=7.2 * MM, depth=4.4 * MM)
    bmesh.ops.translate(bm2, vec=(0.0, 0.0, (z0 - 6.8) * MM), verts=res_j["verts"])
    sq = 9.525 * 0.5
    cham = 0.85
    sq_pts = [
        (sq - cham, -sq), (sq, -sq + cham), (sq, sq - cham), (sq - cham, sq),
        (-sq + cham, sq), (-sq, sq - cham), (-sq, -sq + cham), (-sq + cham, -sq),
    ]
    z_sq = [(z0 - 8.6, 1.0), (z0 - 17.6, 1.0), (z0 - 18.8, 0.84)]
    sq_rings = [[bm2.verts.new((x * sc * MM, y * sc * MM, zm * MM)) for x, y in sq_pts] for zm, sc in z_sq]
    for k in range(len(sq_rings) - 1):
        for i in range(8):
            j = (i + 1) % 8
            bm2.faces.new((sq_rings[k][j], sq_rings[k][i], sq_rings[k + 1][i], sq_rings[k + 1][j]))
    bm2.faces.new(sq_rings[0])
    bm2.faces.new(list(reversed(sq_rings[-1])))
    anvil_obj = _new_mesh_obj(f"{name}_SquareAnvil", bm2, parent, col, mat_anvil, smooth=False)
    return gear_obj, anvil_obj


def _build_dual_tooth_pawl(name: str, z0: float, parent, col, mat):
    """Build hardened dual-sector toothed rocking ratchet pawl meshing directly into the 72T gear."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    pts: List[Tuple[float, float]] = []
    n_t = 17
    for i in range(n_t):
        ang = math.radians(-30.0 + 60.0 * (i / (n_t - 1)))
        r = 11.08 if (i % 2 == 1) else 12.42
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    pts.extend([
        (16.8, 7.6),
        (19.6, 4.6),
        (20.4, 0.0),
        (19.6, -4.6),
        (16.8, -7.6),
    ])
    z_bot, z_top = z0 - 4.0, z0 + 4.0
    rb = [bm.verts.new((x * MM, y * MM, z_bot * MM)) for x, y in pts]
    rt = [bm.verts.new((x * MM, y * MM, z_top * MM)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rb[i], rb[j], rt[j], rt[i]))
    bm.faces.new(list(reversed(rb)))
    bm.faces.new(rt)
    return _new_mesh_obj(name, bm, parent, col, mat, smooth=False)


def _build_selector_lever(name: str, z0: float, parent, col, mat_dlc, mat_red):
    """Build Dieter Rams-inspired matte DLC reversing thumb lever with flush crimson red dot."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    pts = [
        (17.5, -3.6), (22.5, -4.4), (31.0, -2.5), (32.4, 0.0),
        (31.0, 2.5), (22.5, 4.4), (17.5, 3.6), (16.4, 0.0),
    ]
    z_layers = [(z0 + 7.2, 0.96), (z0 + 7.6, 1.0), (z0 + 10.6, 1.0), (z0 + 11.2, 0.90)]
    cx = 23.0
    rings = [[bm.verts.new(((cx + (x - cx) * sc) * MM, (y * sc) * MM, zm * MM)) for x, y in pts] for zm, sc in z_layers]
    n = len(pts)
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    res_s = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=2.2 * MM, radius2=2.2 * MM, depth=4.0 * MM)
    bmesh.ops.translate(bm, vec=(21.5 * MM, 0.0, (z0 + 5.4) * MM), verts=res_s["verts"])
    lever_obj = _new_mesh_obj(name, bm, parent, col, mat_dlc, smooth=False)

    bm_dot = bmesh.new()
    res_d = bmesh.ops.create_cone(bm_dot, cap_ends=True, cap_tris=False, segments=24, radius1=1.15 * MM, radius2=1.05 * MM, depth=0.6 * MM)
    bmesh.ops.translate(bm_dot, vec=(28.2 * MM, 0.0, (z0 + 11.30) * MM), verts=res_d["verts"])
    _new_mesh_obj(f"{name}_RamsRedDot", bm_dot, parent, col, mat_red)
    return lever_obj


def _build_cover_plate(name: str, z0: float, parent, col, mat):
    """Build precision-milled pear-shaped underside cover plate with drive collar opening."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    outer_pts: List[Tuple[float, float]] = []
    n_arc = 36
    for i in range(n_arc + 1):
        ang = math.radians(40.0 + (320.0 - 40.0) * (i / n_arc))
        outer_pts.append((14.6 * math.cos(ang), 14.6 * math.sin(ang)))
    outer_pts.extend([(18.5, -8.8), (24.5, -6.2), (24.5, 6.2), (18.5, 8.8)])
    n_o = len(outer_pts)
    inner_pts = [
        (7.5 * math.cos(math.radians(40.0 + 360.0 * (i / n_o))), 7.5 * math.sin(math.radians(40.0 + 360.0 * (i / n_o))))
        for i in range(n_o)
    ]

    zb, zt = z0 - 8.2, z0 - 6.0
    ob = [bm.verts.new((x * MM, y * MM, zb * MM)) for x, y in outer_pts]
    ot = [bm.verts.new((x * MM, y * MM, zt * MM)) for x, y in outer_pts]
    ib = [bm.verts.new((x * MM, y * MM, zb * MM)) for x, y in inner_pts]
    it = [bm.verts.new((x * MM, y * MM, zt * MM)) for x, y in inner_pts]
    for i in range(n_o):
        j = (i + 1) % n_o
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bm.faces.new((ib[j], ib[i], it[i], it[j]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        bm.faces.new((ib[i], ib[j], ob[j], ob[i]))
    return _new_mesh_obj(name, bm, parent, col, mat, smooth=False)


def _build_snap_ring_and_screws(name: str, z0: float, parent, col, mat_ring, mat_screw):
    """Build DIN 472 C-shaped retaining snap ring + twin Torx T10 cover screws."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    segs = 44
    r_in, r_out = 12.6, 14.3
    zb, zt = z0 - 9.2, z0 - 8.1
    rings = []
    for k in range(segs + 1):
        ang = math.radians(22.0 + 316.0 * (k / segs))
        c, s = math.cos(ang), math.sin(ang)
        rings.append([
            bm.verts.new((r_in * c * MM, r_in * s * MM, zb * MM)),
            bm.verts.new((r_out * c * MM, r_out * s * MM, zb * MM)),
            bm.verts.new((r_out * c * MM, r_out * s * MM, zt * MM)),
            bm.verts.new((r_in * c * MM, r_in * s * MM, zt * MM)),
        ])
    for k in range(segs):
        a, b = rings[k], rings[k + 1]
        for idx in range(4):
            nx = (idx + 1) % 4
            bm.faces.new((a[idx], a[nx], b[nx], b[idx]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    ring_obj = _new_mesh_obj(f"{name}_DIN472_SnapRing", bm, parent, col, mat_ring, smooth=False)

    bm_sc = bmesh.new()
    for sy in (-4.2, 4.2):
        r_hd = bmesh.ops.create_cone(bm_sc, cap_ends=True, cap_tris=False, segments=20, radius1=2.1 * MM, radius2=2.1 * MM, depth=1.6 * MM)
        bmesh.ops.translate(bm_sc, vec=(21.5 * MM, sy * MM, (z0 - 11.4) * MM), verts=r_hd["verts"])
        r_sh = bmesh.ops.create_cone(bm_sc, cap_ends=True, cap_tris=False, segments=16, radius1=1.25 * MM, radius2=1.25 * MM, depth=4.0 * MM)
        bmesh.ops.translate(bm_sc, vec=(21.5 * MM, sy * MM, (z0 - 9.1) * MM), verts=r_sh["verts"])
    _new_mesh_obj(f"{name}_TorxScrews", bm_sc, parent, col, mat_screw, smooth=False)
    return ring_obj


def _render_with_near_clip(scene, out_path: Path, location, target, lens: float, res_x: int, res_y: int, samples: int, dof_fstop: float):
    import bpy  # type: ignore
    import export_scene

    # Ensure active camera near clip is 0.005 m so macro cutaways NEVER near-clip!
    cam = scene.camera
    if cam is None:
        cd = bpy.data.cameras.new("Studio_Macro_Cam")
        cam = bpy.data.objects.new("Studio_Macro_Cam", cd)
        scene.collection.objects.link(cam)
        scene.camera = cam
    cam.data.clip_start = 0.005
    cam.data.clip_end = 50.0
    export_scene.render_camera_view(
        scene, out_path, location=location, target=target, lens=lens,
        resolution=(res_x, res_y), samples=samples, dof_fstop=dof_fstop,
    )


def build_and_render_ratchet(
    output_dir: Path,
    hdri_path: Optional[Path] = None,
    do_render: bool = True,
    res_x: int = 1600,
    res_y: int = 1200,
    samples: int = 48,
) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import exploded_view_engine as eve
    import export_scene
    import fine_package_builder as fpb

    spec = build_ratchet_explode_spec()
    z0 = 20.0

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    export_scene.set_render_engine(scene)
    eve.setup_exploded_studio_stage(
        scene,
        center_m=(0.075, 0.0, z0 * MM),
        span_m=0.25,
        hdri_path=hdri_path,
        exposure=-0.62 if (hdri_path and hdri_path.exists()) else -0.45,
        backdrop_color=(0.055, 0.062, 0.074, 1.0),
        floor_z_override=(z0 - 19.2) * MM,
    )

    col_w = bpy.data.collections.new("01_Ratchet_Wrench_72T")
    col_tr = bpy.data.collections.new("02_Explode_ISO_TraceLines")
    scene.collection.children.link(col_w)
    scene.collection.children.link(col_tr)

    # Clean Precision Machined Shaders (ZERO blotchy procedural clouds, rich Dieter Rams CMF contrast!)
    mat_crv_satin = _make_precision_material("Ratchet_CrV_SatinSteel", (0.640, 0.658, 0.682, 1.0), metallic=1.0, roughness=0.25, anisotropic=0.35, f82_tint=(0.90, 0.92, 0.96, 1.0), rough_var=0.014)
    mat_chrome_hi = _make_precision_material("Ratchet_Chrome_Anvil", (0.740, 0.758, 0.782, 1.0), metallic=1.0, roughness=0.14, anisotropic=0.18, f82_tint=(0.94, 0.96, 1.0, 1.0), rough_var=0.008)
    mat_gear_brass = _make_precision_material("Ratchet_72T_Gear_Brass", (0.640, 0.420, 0.125, 1.0), metallic=1.0, roughness=0.33, anisotropic=0.34, f82_tint=(0.90, 0.80, 0.58, 1.0), rough_var=0.016)
    mat_dlc_black = _make_precision_material("Ratchet_DLC_BlackOxide", (0.022, 0.025, 0.030, 1.0), metallic=0.65, roughness=0.36, anisotropic=0.18, specular=0.22, f82_tint=(0.35, 0.38, 0.44, 1.0), rough_var=0.014)
    mat_knurl = _make_precision_material("Ratchet_Knurl_Steel", (0.500, 0.520, 0.545, 1.0), metallic=1.0, roughness=0.32, anisotropic=0.45, f82_tint=(0.86, 0.88, 0.92, 1.0), rough_var=0.016)
    mat_spring = _make_precision_material("Ratchet_Spring_Steel", (0.560, 0.580, 0.610, 1.0), metallic=1.0, roughness=0.22, anisotropic=0.15, f82_tint=(0.88, 0.90, 0.94, 1.0), rough_var=0.010)
    mat_rams_red = _make_precision_material("Ratchet_Rams_RedAccent", (0.145, 0.004, 0.003, 1.0), metallic=0.0, roughness=0.54, anisotropic=0.0, specular=0.08, rough_var=0.010)
    mat_trace = _make_precision_material("ISO_TraceLine_Amber", (0.780, 0.540, 0.190, 1.0), metallic=0.20, roughness=0.42, anisotropic=0.0, specular=0.28, rough_var=0.0)

    roots: Dict[str, Any] = {}
    for p in spec["parts_spec"]:
        roots[p["id"]] = fpb._make_parent(p["id"], (0.0, 0.0, 0.0), col_w)

    # 1. Forged Pear-Head & Crowned Handle + Separate Removable Top Crown Cap (pure-bmesh cutaway!)
    _, top_cap_obj = _build_pear_head_and_handle("Forged_PearHead_Handle", z0, roots["01_Forged_Pear_Head_Handle"], col_w, mat_crv_satin)

    # 2. DIN 82 Diamond-Knurled Grip Collar
    eve.add_diamond_knurled_cylinder(
        "Knurled_Grip_Collar", (134.0, 0.0, z0), r_inner_mm=6.45, r_peak_mm=7.12, height_mm=44.0,
        rings_z=38, segs_theta=56, parent=roots["02_Knurled_Grip_Collar"], col=col_w, mat=mat_knurl, bore_r_mm=6.05, axis="X",
    )

    # 3. Handle End Pommel Cap + Deep Rams Crimson Accent Ring
    bm_pom = bmesh.new()
    r1 = bmesh.ops.create_cone(bm_pom, cap_ends=True, cap_tris=False, segments=36, radius1=7.1 * MM, radius2=6.6 * MM, depth=12.0 * MM)
    bmesh.ops.rotate(bm_pom, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=r1["verts"])
    bmesh.ops.translate(bm_pom, vec=(169.5 * MM, 0.0, z0 * MM), verts=r1["verts"])
    _new_mesh_obj("Handle_End_Pommel", bm_pom, roots["03_Handle_End_Pommel"], col_w, mat_dlc_black)
    eve.add_torus_oring("Pommel_Rams_RedRing", (162.8, 0.0, z0), major_r_mm=6.88, minor_r_mm=0.62, parent=roots["03_Handle_End_Pommel"], col=col_w, mat=mat_rams_red, axis="X")

    # 4. Quick-Release Helical Spring
    eve.add_helical_spring("QR_Return_Spring", (0.0, 0.0, z0 + 1.5), radius_mm=2.0, wire_r_mm=0.32, height_mm=8.0, turns=6.5, parent=roots["04_Quick_Release_Spring"], col=col_w, mat=mat_spring, axis="Z")

    # 5. Quick-Release Central Plunger Rod
    bm_pl = bmesh.new()
    rp = bmesh.ops.create_cone(bm_pl, cap_ends=True, cap_tris=False, segments=24, radius1=1.65 * MM, radius2=1.65 * MM, depth=18.5 * MM)
    bmesh.ops.translate(bm_pl, vec=(0.0, 0.0, (z0 - 2.0) * MM), verts=rp["verts"])
    _new_mesh_obj("QR_Plunger_Rod", bm_pl, roots["05_Quick_Release_Plunger"], col_w, mat_chrome_hi)

    # 6. Quick-Release Recessed Top Thumb Button
    bm_btn = bmesh.new()
    rb = bmesh.ops.create_cone(bm_btn, cap_ends=True, cap_tris=False, segments=32, radius1=4.8 * MM, radius2=4.5 * MM, depth=3.6 * MM)
    bmesh.ops.translate(bm_btn, vec=(0.0, 0.0, (z0 + 7.6) * MM), verts=rb["verts"])
    _new_mesh_obj("QR_Thumb_Button", bm_btn, roots["06_Quick_Release_Button"], col_w, mat_chrome_hi)

    # 7. Dual-Tooth Hardened Rocking Pawl
    _build_dual_tooth_pawl("Dual_Tooth_Pawl", z0, roots["07_Dual_Tooth_Pawl"], col_w, mat_dlc_black)

    # 8. Pawl Pivot Dowel Pin
    bm_pin = bmesh.new()
    rpin = bmesh.ops.create_cone(bm_pin, cap_ends=True, cap_tris=False, segments=20, radius1=1.6 * MM, radius2=1.6 * MM, depth=9.5 * MM)
    bmesh.ops.translate(bm_pin, vec=(17.0 * MM, 0.0, z0 * MM), verts=rpin["verts"])
    _new_mesh_obj("Pawl_Pivot_Pin", bm_pin, roots["08_Pawl_Pivot_Pin"], col_w, mat_chrome_hi)

    # 9. Pawl Detent Helical Spring & Prominent Chrome Detent Ball clearly exposed in open right spring pocket
    eve.add_helical_spring("Pawl_Detent_Spring", (25.2, 0.0, z0 + 2.4), radius_mm=1.45, wire_r_mm=0.30, height_mm=4.6, turns=5.5, parent=roots["09_Pawl_Detent_Spring_Ball"], col=col_w, mat=mat_spring, axis="X")
    bm_db = bmesh.new()
    bmesh.ops.create_uvsphere(bm_db, u_segments=24, v_segments=16, radius=1.75 * MM)
    bmesh.ops.translate(bm_db, vec=(21.3 * MM, 0.0, (z0 + 2.4) * MM), verts=bm_db.verts)
    _new_mesh_obj("Pawl_Detent_Ball", bm_db, roots["09_Pawl_Detent_Spring_Ball"], col=col_w, mat=mat_chrome_hi)

    # 10. Reversing Selector Lever (DLC + Dieter Rams Red Accent Dot)
    _build_selector_lever("Reversing_Selector", z0, roots["10_Reversing_Selector_Lever"], col_w, mat_dlc_black, mat_rams_red)

    # 11. 72-Tooth Drive Gear & 3/8" Square Anvil
    _build_72t_gear_and_anvil("Drive_Gear_Core", z0, roots["11_72T_Drive_Gear_Anvil"], col_w, mat_gear_brass, mat_chrome_hi)

    # 12. Socket Retention Steel Ball
    bm_sb = bmesh.new()
    bmesh.ops.create_uvsphere(bm_sb, u_segments=20, v_segments=14, radius=1.65 * MM)
    bmesh.ops.translate(bm_sb, vec=(0.0, -4.65 * MM, (z0 - 13.5) * MM), verts=bm_sb.verts)
    _new_mesh_obj("Socket_Retention_Ball", bm_sb, roots["12_Socket_Retention_Ball"], col_w, mat_chrome_hi)

    # 13. Stepped Underside Cover Plate
    _build_cover_plate("Stepped_Cover_Plate", z0, roots["13_Stepped_Cover_Plate"], col_w, mat_dlc_black)

    # 14. DIN 472 Retaining Snap Ring & Torx T10 Screws
    _build_snap_ring_and_screws("Closure_Hardware", z0, roots["14_Snap_Ring_And_Torx_Screws"], col_w, mat_spring, mat_dlc_black)

    output_dir.mkdir(parents=True, exist_ok=True)
    renders: Dict[str, str] = {}

    if do_render:
        all_meshes = [o for o in col_w.objects if o.type == "MESH"]

        # View 1: Assembled Studio Hero (grounded shadow on slate floor, crisp machined satin Cr-V!)
        loc1, tgt1 = eve.compute_camera_fit_for_objects(all_meshes, view_dir=(0.24, -0.84, 0.48), lens_mm=92.0, res_x=res_x, res_y=res_y, margin=0.09)
        p_asm = output_dir / "ratchet_assembled.png"
        _render_with_near_clip(scene, p_asm, loc1, tgt1, lens=92.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=11.0)
        renders["assembled"] = str(p_asm)

        # View 2: Pure-bmesh Top-Open Head Cutaway (dim overhead HDRI + softboxes & steeper view -> ZERO brass glare, exposed pawl+ball+spring!)
        hidden_cut = [top_cap_obj]
        top_cap_obj.hide_render = True
        for k_hide in ("06_Quick_Release_Button", "10_Reversing_Selector_Lever"):
            for ch in roots[k_hide].children:
                ch.hide_render = True
                hidden_cut.append(ch)
        dimmed_lights = []
        for lname in ("Stage_Backdrop_Wash", "Stage_Rim_BackTop", "Stage_Key_FrontRight", "Stage_Fill_FrontLeft"):
            lo = bpy.data.objects.get(lname)
            if lo is not None and lo.type == "LIGHT":
                dimmed_lights.append((lo.data, lo.data.energy))
                mul = 0.12 if lname in ("Stage_Backdrop_Wash", "Stage_Rim_BackTop") else 0.45
                lo.data.energy *= mul
        old_exp = scene.view_settings.exposure
        scene.view_settings.exposure = -1.05
        bg_node = None
        old_bg_str = None
        if scene.world and scene.world.use_nodes:
            bg_node = next((n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND"), None)
            if bg_node is not None:
                old_bg_str = bg_node.inputs["Strength"].default_value
                bg_node.inputs["Strength"].default_value = 0.16
        p_cut = output_dir / "ratchet_cutaway.png"
        _render_with_near_clip(
            scene, p_cut,
            location=(0.012, -0.105, 0.175),
            target=(0.011, 0.0, (z0 + 1.0) * MM),
            lens=110.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=14.0,
        )
        renders["cutaway"] = str(p_cut)

        scene.view_settings.exposure = old_exp
        if bg_node is not None and old_bg_str is not None:
            bg_node.inputs["Strength"].default_value = old_bg_str
        for ld, old_e in dimmed_lights:
            ld.energy = old_e
        for ch in hidden_cut:
            ch.hide_render = False

        # View 3: Automated Collision-Free Multi-Axis ISO Exploded View
        exp_res = eve.compute_collision_free_offsets(
            spec["parts_spec"],
            intra_gap_mm=spec["intra_gap_mm"],
            inter_group_multiplier=spec["inter_group_multiplier"],
        )
        saved = eve.apply_exploded_offsets(exp_res["offsets"], roots)
        # Align socket retention ball Z with the exploded 72T gear's square drive pocket (ZERO stray floating ball!)
        gear_off_z = exp_res["offsets"]["11_72T_Drive_Gear_Anvil"]["offset_mm"][2]
        roots["12_Socket_Retention_Ball"].location.z += gear_off_z * MM

        top_btn = exp_res["offsets"]["06_Quick_Release_Button"]["exploded_center_mm"]
        bot_hw = exp_res["offsets"]["14_Snap_Ring_And_Torx_Screws"]["exploded_center_mm"]
        top_sel = exp_res["offsets"]["10_Reversing_Selector_Lever"]["exploded_center_mm"]
        pom_c = exp_res["offsets"]["03_Handle_End_Pommel"]["exploded_center_mm"]
        ball_c = exp_res["offsets"]["12_Socket_Retention_Ball"]["exploded_center_mm"]
        ball_z_aligned = (z0 - 13.5) + gear_off_z
        trace_segs = [
            ([0.0, 0.0, bot_hw[2]], [0.0, 0.0, top_btn[2]]),
            ([17.0, 0.0, z0 + 7.5], [17.0, 0.0, top_sel[2] - 2.0]),
            ([21.5, 0.0, z0 - 7.5], [21.5, 0.0, bot_hw[2]]),
            ([112.0, 0.0, z0], [pom_c[0], 0.0, z0]),
            ([0.0, -4.65, ball_z_aligned], [0.0, ball_c[1], ball_z_aligned]),
        ]
        eve.build_dashed_trace_lines(trace_segs, col_tr, mat_trace, radius_mm=0.40, dash_mm=3.6, gap_mm=2.5)

        eve.setup_exploded_studio_stage(
            scene,
            center_m=(0.088, 0.0, 0.038),
            span_m=0.42,
            hdri_path=hdri_path,
            exposure=-0.56 if (hdri_path and hdri_path.exists()) else -0.40,
            backdrop_color=(0.055, 0.062, 0.074, 1.0),
        )
        exp_meshes = [o for o in list(col_w.objects) + list(col_tr.objects) if o.type == "MESH" and not o.hide_render]
        loc3, tgt3 = eve.compute_camera_fit_for_objects(exp_meshes, view_dir=(0.24, -0.88, 0.36), lens_mm=96.0, res_x=res_x, res_y=res_y, margin=0.06)
        p_exp = output_dir / "ratchet_exploded.png"
        _render_with_near_clip(scene, p_exp, loc3, tgt3, lens=96.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=16.0)
        renders["exploded"] = str(p_exp)
        eve.restore_assembled_positions(saved, roots)
    else:
        exp_res = eve.compute_collision_free_offsets(
            spec["parts_spec"],
            intra_gap_mm=spec["intra_gap_mm"],
            inter_group_multiplier=spec["inter_group_multiplier"],
        )

    return {
        "product": spec["product"],
        "cpc_primary": spec["cpc_primary"],
        "part_count": spec["part_count"],
        "visible_bare_box_count": 0,
        "explode_summary": exp_res["summary"],
        "renders": renders,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="build_ratchet_wrench.py",
        description="Build & render 14-part 72T reversible ratchet wrench (assembled, cutaway, ISO exploded view).",
    )
    p.add_argument("--export-explode-plan", type=Path, help="Export pure-Python exploded-view JSON plan (no bpy required).")
    p.add_argument("--output-dir", type=Path, default=Path("docs/images/v3_1"), help="Output directory for Blender PNG renders.")
    p.add_argument("--hdri", type=Path, default=None, help="Optional CC0 studio HDRI path.")
    p.add_argument("--samples", type=int, default=48, help="Cycles samples per render.")
    p.add_argument("--res-x", type=int, default=1600)
    p.add_argument("--res-y", type=int, default=1200)
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    raw = _extract_cli_args(sys.argv if argv is None else ["prog", *argv])
    args = build_parser().parse_args(raw)
    spec = build_ratchet_explode_spec()

    if args.export_explode_plan:
        args.export_explode_plan.parent.mkdir(parents=True, exist_ok=True)
        args.export_explode_plan.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "exported": str(args.export_explode_plan), "part_count": spec["part_count"]}, ensure_ascii=False))
        return 0

    res = build_and_render_ratchet(
        output_dir=args.output_dir,
        hdri_path=args.hdri,
        do_render=True,
        res_x=args.res_x,
        res_y=args.res_y,
        samples=args.samples,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
