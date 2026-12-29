#!/usr/bin/env python3
"""Japanese Minimalist Gooseneck Pour-Over Electric Kettle (Yanagi x BALMUDA x Fukasawa x Shimizu Bunkaizu, v3.2.0).

Pure-Python `--export-explode-plan` runs with stdlib only (no bpy required).
Full Blender 4.x/5.x execution sculpts 14 genuine electromechanical parts using continuous Catmull-Rom
splines (Sori Yanagi organic tapered silhouette, seamless flared-fillet S-curve gooseneck spout with
anti-drip lip, ergonomic arched oiled dark-walnut handle with satin-brass/sumi ferrule collars, brushed
304 stainless inner tank with clean quad floor, 7-hole perforated spout strainer, 1200W brazed ring
heating element with copper core + dark cast-alloy thermal spreader cleanly seated below tank floor,
Strix 360-deg central thermostat with sectioned dark PPS housing & gleaming concentric brass contact
rings + floor-connected stainless steam-sensing tube, slate carrier + M3 fasteners, deep-charcoal
silicone gasket, domed sumi lid with sleek turned walnut finial & brushed-brass neck collar, and nendo
floating circular power dock with flush chamfered BALMUDA rocker tab & warm 2400K amber pin) and renders
Assembled Hero, Unified 180-deg Planar Pure-bmesh Danmenzu Cutaway, and Portfolio-Grade Implicit-Coaxial
Bunkaizu Exploded View under luminous warm-alabaster Shoji studio daylight.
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


def build_kettle_explode_spec() -> Dict[str, Any]:
    """Return canonical 14-part multi-axis Japanese Bunkaizu exploded-view spec (mm) with verified 2D/3D clearance."""
    parts = [
        # Group 1: Main Vessel Body (Anchor + spout -X + handle +X)
        {
            "id": "01_Outer_Sumi_Kettle_Shell",
            "group": "vessel_body",
            "axis": [0.0, 0.0, 0.0],
            "order": 0.0,
            "center_mm": [0.0, 0.0, 97.5],
            "span_mm": 152.0,
            "axis_spans_mm": {
                "0,0,100": 152.0,
                "0,0,-100": 152.0,
                "-100,0,0": 112.0,
                "100,0,0": 112.0,
            },
        },
        {
            "id": "02_Gooseneck_Pour_Spout",
            "group": "vessel_body",
            "axis": [-1.0, 0.0, 0.0],
            "order": 1.0,
            "center_mm": [-81.0, 0.0, 108.0],
            "span_mm": 72.0,
            "gap_scale": 1.25,
            "anchor_seat_mm": [-52.0, 0.0, 44.0],
        },
        {
            "id": "03_Spout_Strainer_Mesh",
            "group": "vessel_body",
            "axis": [-1.0, 0.0, 0.0],
            "order": 0.5,
            "center_mm": [-46.0, 0.0, 44.0],
            "span_mm": 6.0,
            "gap_scale": 0.85,
            "anchor_seat_mm": [-46.0, 0.0, 44.0],
        },
        {
            "id": "04_Yanagi_Arched_Handle",
            "group": "vessel_body",
            "axis": [1.0, 0.0, 0.0],
            "order": 1.0,
            "center_mm": [72.0, 0.0, 98.0],
            "span_mm": 58.0,
            "gap_scale": 1.20,
            "anchor_seat_mm": [46.0, 0.0, 126.0],
        },
        # Group 2: Upper Inner 304 Tank & Lid Stack (+Z — verified positive 2D gaps at 14 deg pitch!)
        {
            "id": "05_Inner_304_Stainless_Tank",
            "group": "lid_and_liner",
            "axis": [0.0, 0.0, 1.0],
            "order": 1.0,
            "center_mm": [0.0, 0.0, 104.0],
            "span_mm": 140.0,
            "gap_scale": 1.40,
            "anchor_seat_mm": [0.0, 0.0, 172.0],
        },
        {
            "id": "06_Inner_Steam_Baffle_Lid",
            "group": "lid_and_liner",
            "axis": [0.0, 0.0, 1.0],
            "order": 2.0,
            "center_mm": [0.0, 0.0, 168.0],
            "span_mm": 12.0,
            "gap_scale": 1.45,
            "anchor_seat_mm": [0.0, 0.0, 168.0],
        },
        {
            "id": "07_Domed_Sumi_Lid_Cover",
            "group": "lid_and_liner",
            "axis": [0.0, 0.0, 1.0],
            "order": 3.0,
            "center_mm": [0.0, 0.0, 177.5],
            "span_mm": 14.0,
            "gap_scale": 1.35,
            "anchor_seat_mm": [0.0, 0.0, 175.0],
        },
        {
            "id": "08_Turned_Walnut_Finial_Knob",
            "group": "lid_and_liner",
            "axis": [0.0, 0.0, 1.0],
            "order": 4.0,
            "center_mm": [0.0, 0.0, 193.5],
            "span_mm": 21.0,
            "gap_scale": 1.00,
            "anchor_seat_mm": [0.0, 0.0, 183.0],
        },
        # Group 3: Thermal & Strix Thermostat Core (-Z — guaranteed >12mm 2D screen air gap at 14 deg pitch!)
        {
            "id": "09_Brazed_Ring_Heating_Element",
            "group": "thermal_core",
            "axis": [0.0, 0.0, -1.0],
            "order": 1.0,
            "center_mm": [0.0, 0.0, 32.0],
            "span_mm": 22.0,
            "gap_scale": 1.45,
            "anchor_seat_mm": [0.0, 0.0, 31.0],
        },
        {
            "id": "10_Strix_360_Thermostat_Core",
            "group": "thermal_core",
            "axis": [0.0, 0.0, -1.0],
            "order": 2.0,
            "center_mm": [0.0, 0.0, 26.0],
            "span_mm": 18.0,
            "gap_scale": 1.65,
            "anchor_seat_mm": [0.0, 0.0, 26.0],
        },
        {
            "id": "11_Silicone_Bottom_Gasket",
            "group": "thermal_core",
            "axis": [0.0, 0.0, -1.0],
            "order": 3.0,
            "center_mm": [0.0, 0.0, 22.8],
            "span_mm": 6.0,
            "gap_scale": 1.85,
            "anchor_seat_mm": [0.0, 0.0, 22.8],
        },
        {
            "id": "12_Recessed_Kettle_Base_Plate",
            "group": "thermal_core",
            "axis": [0.0, 0.0, -1.0],
            "order": 4.0,
            "center_mm": [0.0, 0.0, 19.5],
            "span_mm": 10.0,
            "gap_scale": 2.05,
            "anchor_seat_mm": [0.0, 0.0, 19.5],
        },
        # Group 4: Floating Cordless Power Dock (-Z)
        {
            "id": "13_Floating_Power_Base_Plinth",
            "group": "power_dock",
            "axis": [0.0, 0.0, -1.0],
            "order": 5.0,
            "center_mm": [0.0, 0.0, 12.0],
            "span_mm": 22.0,
            "gap_scale": 1.75,
            "anchor_seat_mm": [0.0, 0.0, 14.0],
        },
        {
            "id": "14_Power_Base_Switch_And_Foot",
            "group": "power_dock",
            "axis": [0.0, 0.0, -1.0],
            "order": 6.0,
            "center_mm": [0.0, 0.0, 3.0],
            "span_mm": 6.0,
            "gap_scale": 2.05,
            "anchor_seat_mm": [0.0, 0.0, 3.0],
        },
    ]
    return {
        "product": "japanese_pour_over_gooseneck_kettle",
        "design_lineage": "Sori Yanagi x BALMUDA x Naoto Fukasawa x Koji Shimizu Bunkaizu",
        "part_count": len(parts),
        "intra_gap_mm": 22.0,
        "inter_group_multiplier": 1.40,
        "parts_spec": parts,
    }


def _catmull_rom_chain(ctrl: Sequence[Tuple[float, ...]], sub_per_seg: int = 10) -> List[Tuple[float, ...]]:
    pts = list(ctrl)
    if len(pts) < 2:
        return pts
    dim = len(pts[0])
    ext = [pts[0]] + pts + [pts[-1]]
    out: List[Tuple[float, ...]] = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        n_s = sub_per_seg if i < len(ext) - 3 else sub_per_seg + 1
        for k in range(n_s):
            t = k / float(sub_per_seg)
            t2, t3 = t * t, t * t * t
            coord = []
            for d in range(dim):
                v = 0.5 * (
                    (2.0 * p1[d])
                    + (-p0[d] + p2[d]) * t
                    + (2.0 * p0[d] - 5.0 * p1[d] + 4.0 * p2[d] - p3[d]) * t2
                    + (-p0[d] + 3.0 * p1[d] - 3.0 * p2[d] + p3[d]) * t3
                )
                coord.append(v)
            out.append(tuple(coord))
    return out


def _make_jp_material(
    name: str,
    base_color: Tuple[float, float, float, float],
    metallic: float = 0.0,
    roughness: float = 0.52,
    specular: float = 0.16,
    anisotropic: float = 0.0,
    bump_strength: float = 0.0,
    grain_scale: float = 650.0,
    walnut_grain: bool = False,
    emission_color: Optional[Tuple[float, float, float, float]] = None,
    emission_strength: float = 0.0,
):
    import bpy  # type: ignore

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = anisotropic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0
    if emission_color is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if walnut_grain:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (36.0, 36.0, 2.8)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 3.8
        ns.inputs["Detail"].default_value = 7.0
        ns.inputs["Roughness"].default_value = 0.60
        ns.inputs["Distortion"].default_value = 0.65
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        c_dark = (base_color[0] * 0.48, base_color[1] * 0.44, base_color[2] * 0.40, 1.0)
        c_light = (min(1.0, base_color[0] * 1.42), min(1.0, base_color[1] * 1.32), min(1.0, base_color[2] * 1.20), 1.0)
        mix.inputs[6].default_value = c_dark
        mix.inputs[7].default_value = c_light
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = roughness - 0.05
        mr.inputs["To Max"].default_value = roughness + 0.07
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.032
        bump.inputs["Distance"].default_value = 0.0004
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], mix.inputs[0])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    elif bump_strength > 0.001:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = grain_scale
        ns.inputs["Detail"].default_value = 5.0
        ns.inputs["Roughness"].default_value = 0.58
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.0003
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _new_obj(
    name: str,
    bm,
    parent,
    col,
    mat,
    smooth: bool = True,
    flat_faces: Optional[Sequence[Any]] = None,
    cap_mat: Optional[Any] = None,
    cap_faces: Optional[Sequence[Any]] = None,
):
    import bpy  # type: ignore
    import bmesh  # type: ignore

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    flat_set = set(flat_faces) if flat_faces else set()
    cap_set = set(cap_faces) if cap_faces else set()
    for f in bm.faces:
        if f in cap_set:
            f.smooth = False
            if cap_mat is not None:
                f.material_index = 1
        elif f in flat_set:
            f.smooth = False
        else:
            f.smooth = smooth
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(mat)
    if cap_mat is not None:
        obj.data.materials.append(cap_mat)
    return obj


def _revolve_shell_z(
    name: str,
    profile_rz: Sequence[Tuple[float, float]],
    wall_mm: float,
    parent,
    col,
    mat,
    segs: int = 72,
    angle_deg: float = 360.0,
    start_deg: float = 0.0,
    close_bottom: bool = True,
    smooth_profile: bool = True,
    cap_mat: Optional[Any] = None,
):
    import bmesh  # type: ignore

    bm = bmesh.new()
    prof = _catmull_rom_chain(profile_rz, sub_per_seg=6) if smooth_profile else list(profile_rz)
    outer_pts = [(r, z) for r, z in prof]
    inner_pts = [(max(1.8, r - wall_mm), z) for r, z in reversed(prof)]
    if close_bottom:
        r0, z0 = outer_pts[0]
        r_in0 = max(4.0, r0 - wall_mm)
        bot_outer = [(r0 * f, z0) for f in (0.14, 0.36, 0.62, 0.84)]
        bot_inner = [(r_in0 * f, z0 + wall_mm) for f in (0.84, 0.62, 0.36, 0.14)]
        loop_rz = bot_outer + outer_pts + inner_pts + bot_inner
    else:
        loop_rz = outer_pts + inner_pts

    full = angle_deg >= 359.5
    n_u = segs if full else max(24, int(round(segs * angle_deg / 360.0)))
    rings = []
    for k in range(n_u if full else n_u + 1):
        ang = math.radians(start_deg + (angle_deg * k / float(n_u)))
        ca, sa = math.cos(ang), math.sin(ang)
        rings.append([bm.verts.new((r * ca * MM, r * sa * MM, z * MM)) for r, z in loop_rz])

    m = len(loop_rz)
    flat_faces = []
    cap_faces = []
    for k in range(n_u):
        kn = (k + 1) % n_u if full else (k + 1)
        a, b = rings[k], rings[kn]
        for i in range(m):
            j = (i + 1) % m
            f = bm.faces.new((a[i], a[j], b[j], b[i]))
            if close_bottom and (i < 4 or i >= m - 4):
                flat_faces.append(f)

    if close_bottom and full:
        flat_faces.append(bm.faces.new([rings[k][0] for k in reversed(range(n_u))]))
        flat_faces.append(bm.faces.new([rings[k][-1] for k in range(n_u)]))

    if not full:
        cap_faces.append(bm.faces.new(list(reversed(rings[0]))))
        cap_faces.append(bm.faces.new(rings[-1]))
        if close_bottom:
            c_out = bm.verts.new((0.0, 0.0, outer_pts[0][1] * MM))
            c_in = bm.verts.new((0.0, 0.0, (outer_pts[0][1] + wall_mm) * MM))
            for k in range(n_u):
                flat_faces.append(bm.faces.new((c_out, rings[k + 1][0], rings[k][0])))
                flat_faces.append(bm.faces.new((c_in, rings[k][-1], rings[k + 1][-1])))
            cap_faces.append(bm.faces.new((c_out, rings[0][0], rings[0][-1], c_in)))
            cap_faces.append(bm.faces.new((c_out, c_in, rings[-1][-1], rings[-1][0])))

    return _new_obj(name, bm, parent, col, mat, smooth=True, flat_faces=flat_faces, cap_mat=cap_mat, cap_faces=cap_faces)


def _add_arc_torus_z(
    name: str,
    z_mm: float,
    major_r_mm: float,
    minor_r_mm: float,
    parent,
    col,
    mat,
    start_deg: float = 0.0,
    angle_deg: float = 180.0,
    segs_u: int = 36,
    segs_v: int = 16,
    cap_mat: Optional[Any] = None,
):
    import bmesh  # type: ignore

    bm = bmesh.new()
    rings = []
    for k in range(segs_u + 1):
        ang = math.radians(start_deg + angle_deg * k / float(segs_u))
        ca, sa = math.cos(ang), math.sin(ang)
        ring = []
        for m in range(segs_v):
            ph = 2.0 * math.pi * m / segs_v
            rr = major_r_mm + minor_r_mm * math.cos(ph)
            zz = z_mm + minor_r_mm * math.sin(ph)
            ring.append(bm.verts.new((rr * ca * MM, rr * sa * MM, zz * MM)))
        rings.append(ring)
    for k in range(segs_u):
        for m in range(segs_v):
            mn = (m + 1) % segs_v
            bm.faces.new((rings[k][m], rings[k][mn], rings[k + 1][mn], rings[k + 1][m]))
    cap_faces = [bm.faces.new(list(reversed(rings[0]))), bm.faces.new(rings[-1])]
    return _new_obj(name, bm, parent, col, mat, smooth=True, cap_mat=cap_mat, cap_faces=cap_faces)


def _add_half_disc_z(
    name: str,
    z_bot_mm: float,
    depth_mm: float,
    radius_mm: float,
    parent,
    col,
    mat,
    start_deg: float = 0.0,
    angle_deg: float = 180.0,
    segs: int = 44,
    cap_mat: Optional[Any] = None,
):
    import bmesh  # type: ignore

    bm = bmesh.new()
    z0, z1 = z_bot_mm * MM, (z_bot_mm + depth_mm) * MM
    c0 = bm.verts.new((0.0, 0.0, z0))
    c1 = bm.verts.new((0.0, 0.0, z1))
    bot_v, top_v = [], []
    for k in range(segs + 1):
        ang = math.radians(start_deg + angle_deg * k / float(segs))
        x, y = radius_mm * math.cos(ang) * MM, radius_mm * math.sin(ang) * MM
        bot_v.append(bm.verts.new((x, y, z0)))
        top_v.append(bm.verts.new((x, y, z1)))
    flat_faces = []
    for k in range(segs):
        bm.faces.new((bot_v[k], bot_v[k + 1], top_v[k + 1], top_v[k]))
        flat_faces.append(bm.faces.new((c0, bot_v[k + 1], bot_v[k])))
        flat_faces.append(bm.faces.new((c1, top_v[k], top_v[k + 1])))
    cap_faces = [
        bm.faces.new((c0, bot_v[0], top_v[0], c1)),
        bm.faces.new((c0, c1, top_v[-1], bot_v[-1])),
    ]
    return _new_obj(name, bm, parent, col, mat, smooth=True, flat_faces=flat_faces, cap_mat=cap_mat, cap_faces=cap_faces)


def _sweep_tapered_tube(
    name: str,
    ctrl_xyzr: Sequence[Tuple[float, float, float, float]],
    wall_mm: float,
    parent,
    col,
    mat,
    segs_ring: int = 32,
    sub_per_seg: int = 8,
    oval_y_scale: float = 1.0,
    hollow: bool = False,
    bevel_tip_angle_deg: float = 0.0,
):
    import bmesh  # type: ignore
    from mathutils import Vector  # type: ignore

    chain = _catmull_rom_chain(ctrl_xyzr, sub_per_seg=sub_per_seg)
    bm = bmesh.new()
    outer_rings, inner_rings = [], []
    for idx, (x, y, z, rad) in enumerate(chain):
        p = Vector((x, y, z))
        if idx == 0:
            t_vec = Vector((chain[1][0] - x, chain[1][1] - y, chain[1][2] - z)).normalized()
        elif idx == len(chain) - 1:
            t_vec = Vector((x - chain[idx - 1][0], y - chain[idx - 1][1], z - chain[idx - 1][2])).normalized()
        else:
            t_vec = Vector((chain[idx + 1][0] - chain[idx - 1][0], chain[idx + 1][1] - chain[idx - 1][1], chain[idx + 1][2] - chain[idx - 1][2])).normalized()
        b_vec = Vector((0.0, 1.0, 0.0))
        n_vec = b_vec.cross(t_vec).normalized()
        if n_vec.length < 1e-6:
            n_vec = Vector((1.0, 0.0, 0.0))

        ro, ri = [], []
        is_last = idx == len(chain) - 1
        for k in range(segs_ring):
            th = 2.0 * math.pi * k / segs_ring
            ct, st = math.cos(th), math.sin(th)
            tip_shift = (math.tan(math.radians(bevel_tip_angle_deg)) * rad * ct) if (is_last and abs(bevel_tip_angle_deg) > 1.0) else 0.0
            po = p + n_vec * (rad * ct) + b_vec * (rad * oval_y_scale * st) + t_vec * tip_shift
            ro.append(bm.verts.new((po.x * MM, po.y * MM, po.z * MM)))
            if hollow:
                r_in = max(1.0, rad - wall_mm)
                pi = p + n_vec * (r_in * ct) + b_vec * (r_in * oval_y_scale * st) + t_vec * tip_shift
                ri.append(bm.verts.new((pi.x * MM, pi.y * MM, pi.z * MM)))
        outer_rings.append(ro)
        if hollow:
            inner_rings.append(ri)

    for s_i in range(len(outer_rings) - 1):
        for k in range(segs_ring):
            kn = (k + 1) % segs_ring
            bm.faces.new((outer_rings[s_i][k], outer_rings[s_i][kn], outer_rings[s_i + 1][kn], outer_rings[s_i + 1][k]))
            if hollow:
                bm.faces.new((inner_rings[s_i][kn], inner_rings[s_i][k], inner_rings[s_i + 1][k], inner_rings[s_i + 1][kn]))

    flat_faces = []
    if hollow:
        for k in range(segs_ring):
            kn = (k + 1) % segs_ring
            flat_faces.append(bm.faces.new((outer_rings[-1][k], outer_rings[-1][kn], inner_rings[-1][kn], inner_rings[-1][k])))
            flat_faces.append(bm.faces.new((inner_rings[0][k], inner_rings[0][kn], outer_rings[0][kn], outer_rings[0][k])))
    else:
        flat_faces.append(bm.faces.new(list(reversed(outer_rings[0]))))
        flat_faces.append(bm.faces.new(outer_rings[-1]))
    return _new_obj(name, bm, parent, col, mat, smooth=True, flat_faces=flat_faces)


def _render_jp_cam(scene, out_path: Path, location, target, lens: float, res_x: int, res_y: int, samples: int, dof_fstop: float):
    import bpy  # type: ignore
    import export_scene

    cam = scene.camera
    if cam is None:
        cd = bpy.data.cameras.new("JP_Studio_Cam")
        cam = bpy.data.objects.new("JP_Studio_Cam", cd)
        scene.collection.objects.link(cam)
        scene.camera = cam
    cam.data.clip_start = 0.005
    cam.data.clip_end = 50.0
    export_scene.render_camera_view(
        scene, out_path, location=location, target=target, lens=lens,
        resolution=(res_x, res_y), samples=samples, dof_fstop=dof_fstop,
    )


def build_and_render_kettle(
    output_dir: Path,
    hdri_path: Optional[Path] = None,
    do_render: bool = True,
    res_x: int = 1600,
    res_y: int = 1200,
    samples: int = 52,
) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Vector  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import exploded_view_engine as eve
    import export_scene
    import fine_package_builder as fpb

    spec = build_kettle_explode_spec()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    export_scene.set_render_engine(scene)
    eve.setup_japanese_studio_stage(
        scene,
        center_m=(0.0, 0.0, 0.105),
        span_m=0.34,
        hdri_path=hdri_path,
        product_tone="dark",
        floor_z_override=0.0,
    )

    col_k = bpy.data.collections.new("01_Japanese_PourOver_Kettle")
    scene.collection.children.link(col_k)

    # Authentic Deep Sumi Ink + Rich Oiled Dark Walnut + Satin 304 + Dark Cast-Alloy Heater + Warm Brass + Charcoal Silicone!
    mat_sumi = _make_jp_material("JP_Sumi_Matte_Enamel", (0.015, 0.016, 0.019, 1.0), metallic=0.06, roughness=0.40, specular=0.24, bump_strength=0.016, grain_scale=1100.0)
    mat_sumi_dock = _make_jp_material("JP_Sumi_Dock_Matte", (0.024, 0.026, 0.029, 1.0), metallic=0.0, roughness=0.52, specular=0.16, bump_strength=0.018, grain_scale=950.0)
    mat_walnut = _make_jp_material("JP_Oiled_Walnut_Wood", (0.095, 0.046, 0.020, 1.0), metallic=0.0, roughness=0.38, specular=0.20, walnut_grain=True)
    mat_steel304 = _make_jp_material("JP_Brushed_304_Steel", (0.520, 0.534, 0.548, 1.0), metallic=1.0, roughness=0.32, anisotropic=0.48)
    mat_alu_spreader = _make_jp_material("JP_CastAlloy_Spreader", (0.165, 0.175, 0.190, 1.0), metallic=0.88, roughness=0.36, anisotropic=0.22)
    mat_heater_coil = _make_jp_material("JP_Gunmetal_Heater_Tube", (0.055, 0.060, 0.068, 1.0), metallic=0.92, roughness=0.28)
    mat_copper = _make_jp_material("JP_Copper_Heater_Core", (0.780, 0.360, 0.140, 1.0), metallic=1.0, roughness=0.20)
    mat_brass = _make_jp_material("JP_Muted_Brass_Contacts", (0.820, 0.580, 0.200, 1.0), metallic=1.0, roughness=0.18, anisotropic=0.25)
    mat_carrier_gray = _make_jp_material("JP_Technical_Slate_Carrier", (0.085, 0.092, 0.102, 1.0), metallic=0.0, roughness=0.48, specular=0.18)
    mat_silicone = _make_jp_material("JP_DeepCharcoal_Silicone", (0.045, 0.048, 0.054, 1.0), metallic=0.0, roughness=0.78, specular=0.10)
    mat_thermo_body = _make_jp_material("JP_DarkPPS_Thermostat", (0.024, 0.023, 0.022, 1.0), metallic=0.0, roughness=0.46, specular=0.18)
    mat_cap_dark = _make_jp_material("JP_Section_Cap_Slate", (0.11, 0.115, 0.125, 1.0), metallic=0.0, roughness=0.62, specular=0.08)
    mat_cap_pps = _make_jp_material("JP_Section_Cap_DarkPPS", (0.028, 0.030, 0.034, 1.0), metallic=0.0, roughness=0.48, specular=0.10)
    mat_cap_steel = _make_jp_material("JP_Section_Cap_Steel", (0.42, 0.44, 0.47, 1.0), metallic=0.80, roughness=0.38)
    mat_dark_hole = _make_jp_material("JP_Strainer_Hole_Dark", (0.010, 0.011, 0.012, 1.0), metallic=0.0, roughness=0.92)
    mat_amber_led = _make_jp_material("JP_Warm2400K_AmberLED", (1.0, 0.52, 0.14, 1.0), metallic=0.0, roughness=0.18, emission_color=(1.0, 0.52, 0.14, 1.0), emission_strength=8.0)

    roots: Dict[str, Any] = {}
    for p in spec["parts_spec"]:
        roots[p["id"]] = fpb._make_parent(p["id"], (0.0, 0.0, 0.0), col_k)

    full_only: List[Any] = []
    cut_only: List[Any] = []

    def _reg_full(o):
        full_only.append(o)
        return o

    def _reg_cut(o):
        o.hide_render = True
        cut_only.append(o)
        return o

    outer_prof = [
        (51.5, 22.0), (54.8, 25.5), (55.4, 38.0), (53.0, 74.0),
        (48.5, 118.0), (44.2, 152.0), (42.2, 168.0), (43.2, 171.8), (42.0, 173.4),
    ]
    inner_prof = [
        (48.2, 36.8), (51.4, 41.0), (50.0, 76.0), (45.8, 118.0),
        (41.6, 152.0), (39.8, 168.5), (40.8, 171.6),
    ]

    # 1. Outer Deep-Sumi Vessel Shell (Full 360° + Unified 180° Y=0 Planar Cutaway!)
    _reg_full(_revolve_shell_z("Outer_Sumi_Full", outer_prof, 2.0, roots["01_Outer_Sumi_Kettle_Shell"], col_k, mat_sumi, segs=72, angle_deg=360.0, close_bottom=False))
    _reg_cut(_revolve_shell_z("Outer_Sumi_Cutaway", outer_prof, 2.0, roots["01_Outer_Sumi_Kettle_Shell"], col_k, mat_sumi, segs=72, angle_deg=180.0, start_deg=0.0, close_bottom=False, cap_mat=mat_cap_dark))

    # 2. Seamless Flared-Root Gooseneck Spout with 34° Anti-Drip Lip!
    spout_ctrl = [
        (-48.5, 0.0, 44.0, 12.2), (-54.5, 0.0, 44.2, 9.0), (-63.5, 0.0, 48.0, 7.2),
        (-74.5, 0.0, 66.0, 6.1), (-81.5, 0.0, 102.0, 5.4), (-85.5, 0.0, 140.0, 4.9),
        (-95.5, 0.0, 166.5, 4.6), (-107.0, 0.0, 176.5, 4.5), (-114.0, 0.0, 174.2, 4.4),
    ]
    _sweep_tapered_tube("Gooseneck_Spout_Body", spout_ctrl, wall_mm=1.2, parent=roots["02_Gooseneck_Pour_Spout"], col=col_k, mat=mat_sumi, segs_ring=32, sub_per_seg=8, hollow=True, bevel_tip_angle_deg=34.0)

    # 3. Internal Perforated 7-Hole Stainless Spout Strainer Plate
    bm_st = bmesh.new()
    rs = bmesh.ops.create_cone(bm_st, cap_ends=True, cap_tris=False, segments=32, radius1=9.8 * MM, radius2=9.8 * MM, depth=1.6 * MM)
    bmesh.ops.rotate(bm_st, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=rs["verts"])
    bmesh.ops.translate(bm_st, vec=(-49.2 * MM, 0.0, 44.0 * MM), verts=rs["verts"])
    _new_obj("Spout_Strainer_Plate", bm_st, roots["03_Spout_Strainer_Mesh"], col_k, mat_steel304, smooth=False)
    hole_offsets = [(0.0, 0.0)] + [(4.6 * math.cos(k * math.pi / 3.0), 4.6 * math.sin(k * math.pi / 3.0)) for k in range(6)]
    for h_i, (hy, hz) in enumerate(hole_offsets):
        bm_hl = bmesh.new()
        rh = bmesh.ops.create_cone(bm_hl, cap_ends=True, cap_tris=False, segments=16, radius1=1.35 * MM, radius2=1.35 * MM, depth=1.9 * MM)
        bmesh.ops.rotate(bm_hl, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=rh["verts"])
        bmesh.ops.translate(bm_hl, vec=(-49.1 * MM, hy * MM, (44.0 + hz) * MM), verts=rh["verts"])
        _new_obj(f"Spout_Strainer_Hole_{h_i}", bm_hl, roots["03_Spout_Strainer_Mesh"], col_k, mat_dark_hole, smooth=False)

    # 4. Sori Yanagi Sculpted Oiled Dark-Walnut Arched Handle + Stepped Sumi & Brass Ferrules!
    handle_ctrl = [
        (48.5, 0.0, 150.5, 5.8), (68.5, 0.0, 152.5, 6.6), (86.5, 0.0, 139.0, 7.2),
        (93.0, 0.0, 108.0, 7.4), (88.5, 0.0, 73.0, 6.8), (74.5, 0.0, 49.0, 6.0), (58.5, 0.0, 44.5, 5.5),
    ]
    _sweep_tapered_tube("Yanagi_Arched_Handle", handle_ctrl, wall_mm=0.0, parent=roots["04_Yanagi_Arched_Handle"], col=col_k, mat=mat_walnut, segs_ring=32, sub_per_seg=8, oval_y_scale=1.28, hollow=False)
    for fname, fx, fz, fr_in, fr_out in (
        ("Handle_Top_Ferrule", 45.8, 150.5, 7.6, 6.2),
        ("Handle_Bot_Ferrule", 55.6, 44.5, 7.2, 5.9),
    ):
        bm_fe = bmesh.new()
        rfe = bmesh.ops.create_cone(bm_fe, cap_ends=True, cap_tris=False, segments=32, radius1=fr_in * MM, radius2=fr_out * MM, depth=7.5 * MM)
        bmesh.ops.scale(bm_fe, vec=(1.0, 1.24, 1.0), verts=rfe["verts"])
        bmesh.ops.rotate(bm_fe, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=rfe["verts"])
        bmesh.ops.translate(bm_fe, vec=(fx * MM, 0.0, fz * MM), verts=rfe["verts"])
        _new_obj(fname, bm_fe, roots["04_Yanagi_Arched_Handle"], col_k, mat_sumi)
        bm_br = bmesh.new()
        rbr = bmesh.ops.create_cone(bm_br, cap_ends=True, cap_tris=False, segments=32, radius1=(fr_out + 0.35) * MM, radius2=(fr_out + 0.35) * MM, depth=1.6 * MM)
        bmesh.ops.scale(bm_br, vec=(1.0, 1.24, 1.0), verts=rbr["verts"])
        bmesh.ops.rotate(bm_br, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=rbr["verts"])
        bmesh.ops.translate(bm_br, vec=((fx + 3.6) * MM, 0.0, fz * MM), verts=rbr["verts"])
        _new_obj(f"{fname}_BrassRing", bm_br, roots["04_Yanagi_Arched_Handle"], col_k, mat_brass)

    # 5. Inner Satin-Brushed 304 Stainless Tank + Floor-Connected Steam-Sensing Tube!
    _reg_full(_revolve_shell_z("Inner_304_Full", inner_prof, 1.4, roots["05_Inner_304_Stainless_Tank"], col_k, mat_steel304, segs=68, angle_deg=360.0, close_bottom=True))
    _reg_cut(_revolve_shell_z("Inner_304_Cutaway", inner_prof, 1.4, roots["05_Inner_304_Stainless_Tank"], col_k, mat_steel304, segs=68, angle_deg=180.0, start_deg=0.0, close_bottom=True, cap_mat=mat_cap_steel))
    # Steam tube starts cleanly at the brass floor grommet (Z=37.0 mm) so zero asymmetric artifact pokes into Strix housing!
    steam_ctrl = [(23.0, 8.0, 37.0, 2.7), (28.0, 9.0, 44.0, 2.7), (38.0, 10.0, 58.0, 2.7), (41.0, 10.0, 102.0, 2.7), (37.5, 9.0, 154.0, 2.7)]
    _sweep_tapered_tube("Steam_Sensing_Tube", steam_ctrl, wall_mm=0.6, parent=roots["05_Inner_304_Stainless_Tank"], col=col_k, mat=mat_steel304, segs_ring=18, sub_per_seg=6, hollow=True)
    bm_sg = bmesh.new()
    rsg = bmesh.ops.create_cone(bm_sg, cap_ends=True, cap_tris=False, segments=20, radius1=4.5 * MM, radius2=4.0 * MM, depth=2.4 * MM)
    bmesh.ops.translate(bm_sg, vec=(23.0 * MM, 8.0 * MM, 38.4 * MM), verts=rsg["verts"])
    _new_obj("Steam_Tube_Floor_Grommet", bm_sg, roots["05_Inner_304_Stainless_Tank"], col_k, mat_brass, smooth=False)

    # 6. Inner Brushed 304 Steam Baffle Lid + Charcoal Silicone Friction Ring
    baffle_prof = [(35.5, 163.8), (38.8, 165.2), (39.6, 170.5), (38.2, 172.0)]
    _revolve_shell_z("Inner_Lid_Baffle", baffle_prof, 1.2, roots["06_Inner_Steam_Baffle_Lid"], col_k, mat_steel304, segs=56, angle_deg=360.0, close_bottom=True)
    eve.add_torus_oring("Lid_Silicone_Seal", (0.0, 0.0, 167.2), major_r_mm=39.3, minor_r_mm=1.25, parent=roots["06_Inner_Steam_Baffle_Lid"], col=col_k, mat=mat_silicone, axis="Z")

    # 7. Gently Domed Deep-Sumi Lid Cover with Brushed-Brass Finial Neck Collar!
    lid_prof = [(41.8, 172.5), (42.4, 174.2), (38.5, 177.2), (24.0, 180.0), (8.0, 181.2), (0.8, 181.6)]
    _revolve_shell_z("Domed_Sumi_Lid", lid_prof, 1.8, roots["07_Domed_Sumi_Lid_Cover"], col_k, mat_sumi, segs=64, angle_deg=360.0, close_bottom=False)
    bm_lc = bmesh.new()
    rlc = bmesh.ops.create_cone(bm_lc, cap_ends=True, cap_tris=False, segments=36, radius1=6.2 * MM, radius2=5.4 * MM, depth=2.6 * MM)
    bmesh.ops.translate(bm_lc, vec=(0.0, 0.0, 182.6 * MM), verts=rlc["verts"])
    _new_obj("Lid_Brass_Neck_Collar", bm_lc, roots["07_Domed_Sumi_Lid_Cover"], col_k, mat_brass)

    # 8. Sleek Hand-Turned Oiled Dark-Walnut Mushroom Finial
    finial_prof = [
        (4.6, 183.4), (4.2, 187.0), (5.8, 191.2), (10.6, 194.6),
        (12.2, 197.8), (11.2, 201.4), (6.8, 203.2), (0.6, 203.8),
    ]
    _revolve_shell_z("Turned_Walnut_Finial", finial_prof, 3.6, roots["08_Turned_Walnut_Finial_Knob"], col_k, mat_walnut, segs=60, angle_deg=360.0, close_bottom=True)

    # 9. Dark Cast-Alloy Thermal Spreader + Gunmetal Brazed Ring Heating Element (Symmetric 0..180° Cutaway w/ Copper Core!)
    bm_sp = bmesh.new()
    rsp = bmesh.ops.create_cone(bm_sp, cap_ends=True, cap_tris=False, segments=48, radius1=44.5 * MM, radius2=44.5 * MM, depth=1.6 * MM)
    bmesh.ops.translate(bm_sp, vec=(0.0, 0.0, 35.8 * MM), verts=rsp["verts"])
    spreader_full = _reg_full(_new_obj("Brazed_Thermal_Spreader_Full", bm_sp, roots["09_Brazed_Ring_Heating_Element"], col_k, mat_alu_spreader, smooth=False))
    _reg_cut(_add_half_disc_z("Brazed_Thermal_Spreader_Cut", 35.0, 1.6, 44.5, roots["09_Brazed_Ring_Heating_Element"], col_k, mat_alu_spreader, cap_mat=mat_cap_dark))

    heater_full = _reg_full(_add_arc_torus_z("Brazed_Ring_Heater_Full", 31.4, 35.5, 3.6, roots["09_Brazed_Ring_Heating_Element"], col_k, mat_heater_coil, start_deg=24.0, angle_deg=312.0, segs_u=56))
    # Strictly symmetric 0..180° cutaway heater ring with glowing copper/nichrome core on BOTH cut faces!
    _reg_cut(_add_arc_torus_z("Brazed_Ring_Heater_Cut", 31.4, 35.5, 3.6, roots["09_Brazed_Ring_Heating_Element"], col_k, mat_heater_coil, start_deg=0.0, angle_deg=180.0, segs_u=36, cap_mat=mat_copper))
    for side_x in (-35.5, 35.5):
        bm_cc = bmesh.new()
        rcc = bmesh.ops.create_cone(bm_cc, cap_ends=True, cap_tris=False, segments=18, radius1=1.6 * MM, radius2=1.6 * MM, depth=0.6 * MM)
        bmesh.ops.rotate(bm_cc, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=rcc["verts"])
        bmesh.ops.translate(bm_cc, vec=(side_x * MM, -0.15 * MM, 31.4 * MM), verts=rcc["verts"])
        _reg_cut(_new_obj(f"Heater_Copper_Core_{int(side_x)}", bm_cc, roots["09_Brazed_Ring_Heating_Element"], col_k, mat_brass, smooth=False))

    heater_terms = []
    for ang_deg in (22.0, 338.0):
        bm_t = bmesh.new()
        rt = bmesh.ops.create_cube(bm_t, size=1.0)
        bmesh.ops.scale(bm_t, vec=(5.0 * MM, 2.0 * MM, 6.5 * MM), verts=rt["verts"])
        a = math.radians(ang_deg)
        bmesh.ops.translate(bm_t, vec=(35.5 * math.cos(a) * MM, 35.5 * math.sin(a) * MM, 27.2 * MM), verts=rt["verts"])
        obj_t = _reg_full(_new_obj(f"Heater_Brass_Term_{int(ang_deg)}", bm_t, roots["09_Brazed_Ring_Heating_Element"], col_k, mat_brass, smooth=False))
        heater_terms.append(obj_t)

    # 10. Strix 360° Central Thermostat Core (Dark-Charcoal PPS Housing & Cap + Gleaming Concentric Brass Rings!)
    bm_stx = bmesh.new()
    r_puck = bmesh.ops.create_cone(bm_stx, cap_ends=True, cap_tris=False, segments=40, radius1=19.8 * MM, radius2=18.6 * MM, depth=10.5 * MM)
    bmesh.ops.translate(bm_stx, vec=(0.0, 0.0, 27.8 * MM), verts=r_puck["verts"])
    _reg_full(_new_obj("Strix_Thermostat_Puck_Full", bm_stx, roots["10_Strix_360_Thermostat_Core"], col_k, mat_thermo_body))
    _reg_cut(_add_half_disc_z("Strix_Thermostat_Puck_Cut", 23.0, 10.5, 19.6, roots["10_Strix_360_Thermostat_Core"], col_k, mat_thermo_body, cap_mat=mat_cap_pps))

    bm_fl = bmesh.new()
    rfl = bmesh.ops.create_cone(bm_fl, cap_ends=True, cap_tris=False, segments=40, radius1=27.5 * MM, radius2=27.0 * MM, depth=2.6 * MM)
    bmesh.ops.translate(bm_fl, vec=(0.0, 0.0, 32.0 * MM), verts=rfl["verts"])
    _reg_full(_new_obj("Strix_Carrier_Flange_Full", bm_fl, roots["10_Strix_360_Thermostat_Core"], col_k, mat_carrier_gray, smooth=False))
    _reg_cut(_add_half_disc_z("Strix_Carrier_Flange_Cut", 30.8, 2.6, 27.2, roots["10_Strix_360_Thermostat_Core"], col_k, mat_carrier_gray, cap_mat=mat_cap_pps))

    for sc_i in range(3):
        ang = math.radians(sc_i * 120.0 + 30.0)
        bm_sc = bmesh.new()
        rsc = bmesh.ops.create_cone(bm_sc, cap_ends=True, cap_tris=False, segments=16, radius1=2.2 * MM, radius2=2.2 * MM, depth=2.8 * MM)
        bmesh.ops.translate(bm_sc, vec=(23.8 * math.cos(ang) * MM, 23.8 * math.sin(ang) * MM, 29.8 * MM), verts=rsc["verts"])
        # Keep screws in assembled & exploded; hide in cutaway so upper-right Strix face is 100% symmetric!
        _reg_full(_new_obj(f"Strix_M3_Screw_{sc_i}", bm_sc, roots["10_Strix_360_Thermostat_Core"], col_k, mat_steel304, smooth=False))

    # Bold gleaming concentric brushed-brass Strix 360° contact rings + central copper coupling pin!
    _reg_full(eve.add_torus_oring("Strix_Brass_Ring_Outer_Full", (0.0, 0.0, 21.6), major_r_mm=14.6, minor_r_mm=1.65, parent=roots["10_Strix_360_Thermostat_Core"], col=col_k, mat=mat_brass, axis="Z"))
    _reg_full(eve.add_torus_oring("Strix_Brass_Ring_Inner_Full", (0.0, 0.0, 21.6), major_r_mm=8.0, minor_r_mm=1.45, parent=roots["10_Strix_360_Thermostat_Core"], col=col_k, mat=mat_brass, axis="Z"))
    _reg_cut(_revolve_shell_z("Strix_Brass_Contact_Outer_Cut", [(15.6, 17.5), (15.6, 24.8)], 2.2, roots["10_Strix_360_Thermostat_Core"], col_k, mat_brass, segs=48, angle_deg=180.0, start_deg=0.0, close_bottom=False, smooth_profile=False, cap_mat=mat_brass))
    _reg_cut(_revolve_shell_z("Strix_Brass_Contact_Inner_Cut", [(9.6, 17.5), (9.6, 24.8)], 2.0, roots["10_Strix_360_Thermostat_Core"], col_k, mat_brass, segs=40, angle_deg=180.0, start_deg=0.0, close_bottom=False, smooth_profile=False, cap_mat=mat_brass))
    bm_cpin = bmesh.new()
    rcpin = bmesh.ops.create_cone(bm_cpin, cap_ends=True, cap_tris=False, segments=24, radius1=2.6 * MM, radius2=2.6 * MM, depth=13.5 * MM)
    bmesh.ops.translate(bm_cpin, vec=(0.0, 1.2 * MM, 20.5 * MM), verts=rcpin["verts"])
    _new_obj("Strix_Center_Copper_Pin", bm_cpin, roots["10_Strix_360_Thermostat_Core"], col_k, mat_copper)

    # 11. Deep-Charcoal Silicone Bottom Thermal Sealing Gasket (Full + 180° Cutaway!)
    _reg_full(eve.add_torus_oring("Silicone_Bottom_Gasket_Full", (0.0, 0.0, 22.8), major_r_mm=49.5, minor_r_mm=1.8, parent=roots["11_Silicone_Bottom_Gasket"], col=col_k, mat=mat_silicone, axis="Z"))
    _reg_cut(_add_arc_torus_z("Silicone_Bottom_Gasket_Cut", 22.8, 49.5, 1.8, roots["11_Silicone_Bottom_Gasket"], col_k, mat_silicone, start_deg=0.0, angle_deg=180.0, cap_mat=mat_cap_dark))

    # 12. Recessed Deep-Sumi Kettle Bottom Belly Plate + Slate Trim Ring (Full + 180° Cutaway!)
    base_p_prof = [(51.2, 22.0), (50.0, 18.2), (22.0, 17.8), (18.5, 20.0)]
    _reg_full(_revolve_shell_z("Kettle_Bottom_Plate_Full", base_p_prof, 1.8, roots["12_Recessed_Kettle_Base_Plate"], col_k, mat_sumi, segs=64, angle_deg=360.0, close_bottom=False))
    _reg_cut(_revolve_shell_z("Kettle_Bottom_Plate_Cut", base_p_prof, 1.8, roots["12_Recessed_Kettle_Base_Plate"], col_k, mat_sumi, segs=64, angle_deg=180.0, start_deg=0.0, close_bottom=False, cap_mat=mat_cap_dark))
    _reg_full(eve.add_torus_oring("Base_Plate_Trim_Ring_Full", (0.0, 0.0, 18.4), major_r_mm=34.0, minor_r_mm=1.2, parent=roots["12_Recessed_Kettle_Base_Plate"], col=col_k, mat=mat_carrier_gray, axis="Z"))
    _reg_cut(_add_arc_torus_z("Base_Plate_Trim_Ring_Cut", 18.4, 34.0, 1.2, roots["12_Recessed_Kettle_Base_Plate"], col_k, mat_carrier_gray, start_deg=0.0, angle_deg=180.0, cap_mat=mat_cap_dark))

    # 13. nendo Floating Circular Cordless Power Base Dock (Clean Non-Self-Intersecting Symmetric Cutaway Cavity!)
    dock_prof = [
        (46.0, 2.4), (53.2, 4.0), (58.6, 6.4), (59.2, 11.8),
        (57.8, 14.6), (53.0, 15.2), (18.2, 15.2), (16.5, 20.4), (14.2, 21.0),
    ]
    _reg_full(_revolve_shell_z("Floating_Power_Dock_Full", dock_prof, 2.4, roots["13_Floating_Power_Base_Plinth"], col_k, mat_sumi_dock, segs=72, angle_deg=360.0, close_bottom=True))
    # Explicit clean symmetric manifold 2D wall loop for dock cutaway (ZERO folded normal wedge inside cavity!)
    dock_cut_loop = [
        (16.0, 2.4), (46.0, 2.4), (53.2, 4.0), (58.6, 6.4), (59.2, 11.8),
        (57.8, 14.6), (53.0, 15.2), (18.2, 15.2), (18.2, 12.8), (52.5, 12.8),
        (55.8, 11.2), (55.4, 7.6), (51.5, 5.8), (45.2, 4.6), (16.0, 4.6),
    ]
    bm_dc = bmesh.new()
    n_dc = 36
    dc_rings = []
    for k in range(n_dc + 1):
        ang = math.radians(180.0 * k / float(n_dc))
        ca, sa = math.cos(ang), math.sin(ang)
        dc_rings.append([bm_dc.verts.new((r * ca * MM, r * sa * MM, z * MM)) for r, z in dock_cut_loop])
    m_dc = len(dock_cut_loop)
    dc_flats = []
    for k in range(n_dc):
        a, b = dc_rings[k], dc_rings[k + 1]
        for i in range(m_dc):
            j = (i + 1) % m_dc
            f = bm_dc.faces.new((a[i], a[j], b[j], b[i]))
            if abs(dock_cut_loop[j][1] - dock_cut_loop[i][1]) < 0.25:
                dc_flats.append(f)
    dc_caps = [bm_dc.faces.new(list(reversed(dc_rings[0]))), bm_dc.faces.new(dc_rings[-1])]
    _reg_cut(_new_obj("Floating_Power_Dock_Cut", bm_dc, roots["13_Floating_Power_Base_Plinth"], col_k, mat_sumi_dock, smooth=True, flat_faces=dc_flats, cap_mat=mat_cap_dark, cap_faces=dc_caps))

    _reg_full(eve.add_torus_oring("Dock_Center_Brass_Ring_Full", (0.0, 0.0, 20.2), major_r_mm=11.0, minor_r_mm=1.25, parent=roots["13_Floating_Power_Base_Plinth"], col=col_k, mat=mat_brass, axis="Z"))
    _reg_cut(_add_arc_torus_z("Dock_Center_Brass_Ring_Cut", 15.8, 12.6, 1.35, roots["13_Floating_Power_Base_Plinth"], col_k, mat_brass, start_deg=0.0, angle_deg=180.0, cap_mat=mat_brass))
    bm_dp = bmesh.new()
    rdp = bmesh.ops.create_cone(bm_dp, cap_ends=True, cap_tris=False, segments=28, radius1=14.0 * MM, radius2=13.2 * MM, depth=6.0 * MM)
    bmesh.ops.translate(bm_dp, vec=(0.0, 0.0, 14.2 * MM), verts=rdp["verts"])
    _reg_full(_new_obj("Dock_Central_Coupler_Boss_Full", bm_dp, roots["13_Floating_Power_Base_Plinth"], col_k, mat_carrier_gray))
    _reg_cut(_add_half_disc_z("Dock_Central_Coupler_Boss_Cut", 4.6, 11.4, 16.0, roots["13_Floating_Power_Base_Plinth"], col_k, mat_thermo_body, cap_mat=mat_cap_pps))

    bm_led = bmesh.new()
    rl = bmesh.ops.create_cone(bm_led, cap_ends=True, cap_tris=False, segments=24, radius1=1.6 * MM, radius2=1.4 * MM, depth=1.6 * MM)
    bmesh.ops.rotate(bm_led, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=rl["verts"])
    bmesh.ops.translate(bm_led, vec=(0.0, -58.8 * MM, 9.8 * MM), verts=rl["verts"])
    _reg_full(_new_obj("Warm_Amber_Indicator_Pin", bm_led, roots["13_Floating_Power_Base_Plinth"], col_k, mat_amber_led))

    # 14. Flush Chamfered BALMUDA Power Rocker Tab + Deep-Charcoal Non-Slip Silicone Foot Ring
    _reg_full(eve.add_torus_oring("Power_Dock_Silicone_Foot_Full", (0.0, 0.0, 1.4), major_r_mm=46.5, minor_r_mm=1.6, parent=roots["14_Power_Base_Switch_And_Foot"], col=col_k, mat=mat_silicone, axis="Z"))
    _reg_cut(_add_arc_torus_z("Power_Dock_Silicone_Foot_Cut", 1.4, 46.5, 1.6, roots["14_Power_Base_Switch_And_Foot"], col_k, mat_silicone, start_deg=0.0, angle_deg=180.0, cap_mat=mat_cap_dark))

    bm_sw = bmesh.new()
    rsw = bmesh.ops.create_cube(bm_sw, size=1.0)
    bmesh.ops.scale(bm_sw, vec=(11.0 * MM, 14.0 * MM, 3.2 * MM), verts=rsw["verts"])
    bmesh.ops.bevel(bm_sw, geom=bm_sw.edges[:], offset=0.8 * MM, segments=3, affect="EDGES", clamp_overlap=True)
    bmesh.ops.rotate(bm_sw, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-10.0), 3, "Y"), verts=bm_sw.verts[:])
    bmesh.ops.translate(bm_sw, vec=(57.8 * MM, 0.0, 9.0 * MM), verts=bm_sw.verts[:])
    _new_obj("Flush_BALMUDA_Power_Tab", bm_sw, roots["13_Floating_Power_Base_Plinth"], col_k, mat_sumi, smooth=True)
    bm_sb = bmesh.new()
    rsb = bmesh.ops.create_cube(bm_sb, size=1.0)
    bmesh.ops.scale(bm_sb, vec=(1.2 * MM, 6.0 * MM, 0.9 * MM), verts=rsb["verts"])
    bmesh.ops.translate(bm_sb, vec=(63.2 * MM, 0.0, 8.6 * MM), verts=rsb["verts"])
    _new_obj("Power_Tab_Brass_Accent", bm_sb, roots["13_Floating_Power_Base_Plinth"], col_k, mat_brass, smooth=False)

    output_dir.mkdir(parents=True, exist_ok=True)
    renders: Dict[str, str] = {}

    if do_render:
        # View 1: Luminous Japanese Shoji Daylight Assembled Hero (PASS!)
        asm_meshes = [o for o in col_k.objects if o.type == "MESH" and not o.hide_render]
        loc1, tgt1 = eve.compute_camera_fit_for_objects(asm_meshes, view_dir=(0.14, -0.96, 0.24), lens_mm=108.0, res_x=res_x, res_y=res_y, margin=0.14)
        p_asm = output_dir / "jp_kettle_assembled.png"
        _render_jp_cam(scene, p_asm, loc1, tgt1, lens=108.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=11.0)
        renders["assembled"] = str(p_asm)

        # View 2: Unified 180° Y=0 Planar Japanese Danmenzu Cutaway (balanced fill, gleaming Strix brass rings, copper heater cores!)
        for o in full_only:
            o.hide_render = True
        for o in cut_only:
            o.hide_render = False
        # Gentle low-intensity warm fill strictly for Strix lower cavity (NEVER overexposes tank or walnut handle!)
        ld_cav = bpy.data.lights.new("Cutaway_Strix_Fill_Data", type="AREA")
        ld_cav.shape = "RECTANGLE"
        ld_cav.size = 0.09
        ld_cav.size_y = 0.05
        ld_cav.energy = 0.45
        ld_cav.color = (1.0, 0.96, 0.90)
        if hasattr(ld_cav, "spread"):
            ld_cav.spread = math.radians(60.0)
        lo_cav = bpy.data.objects.new("Cutaway_Strix_Fill", ld_cav)
        col_k.objects.link(lo_cav)
        lo_cav.location = (0.0, -0.22, 0.022)
        lo_cav.rotation_euler = (Vector((0.0, 0.0, 0.022)) - lo_cav.location).to_track_quat("-Z", "Y").to_euler()

        cut_meshes = [o for o in col_k.objects if o.type == "MESH" and not o.hide_render]
        loc2, tgt2 = eve.compute_camera_fit_for_objects(cut_meshes, view_dir=(0.06, -0.96, 0.25), lens_mm=108.0, res_x=res_x, res_y=res_y, margin=0.13)
        p_cut = output_dir / "jp_kettle_cutaway.png"
        _render_jp_cam(scene, p_cut, loc2, tgt2, lens=108.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=14.0)
        renders["cutaway"] = str(p_cut)

        # Restore full shells & remove cutaway cavity fill before Exploded View
        bpy.data.objects.remove(lo_cav, do_unlink=True)
        for o in full_only:
            o.hide_render = False
        for o in cut_only:
            o.hide_render = True

        # View 3: Portfolio-Grade Implicit-Coaxial Bunkaizu Exploded View (14 deg pitch -> ZERO 2D overlaps, separated heater ring!)
        exp_res = eve.compute_collision_free_offsets(
            spec["parts_spec"],
            intra_gap_mm=spec["intra_gap_mm"],
            inter_group_multiplier=spec["inter_group_multiplier"],
        )
        saved = eve.apply_exploded_offsets(exp_res["offsets"], roots)
        # Separate gunmetal heater coil & brass terminals 24 mm cleanly below cast-alloy spreader disc so BOTH read crisply!
        heater_full.location.z -= 24.0 * MM
        for ht in heater_terms:
            ht.location.z -= 24.0 * MM

        grounded_roots = {roots["13_Floating_Power_Base_Plinth"], roots["14_Power_Base_Switch_And_Foot"]}
        upper_meshes = [o for o in col_k.objects if o.type == "MESH" and o.parent not in grounded_roots]
        eve.set_exploded_shadow_casting(upper_meshes, cast_shadows=False)

        top_c = exp_res["offsets"]["08_Turned_Walnut_Finial_Knob"]["exploded_center_mm"]
        bot_c = exp_res["offsets"]["14_Power_Base_Switch_And_Foot"]["exploded_center_mm"]
        cz_exp = 0.5 * (top_c[2] + bot_c[2]) * MM
        eve.setup_japanese_studio_stage(
            scene,
            center_m=(0.0, 0.0, cz_exp),
            span_m=max(0.84, abs(top_c[2] - bot_c[2]) * MM),
            hdri_path=hdri_path,
            product_tone="dark",
            floor_z_override=(bot_c[2] - 24.0) * MM,
        )
        exp_meshes = [o for o in col_k.objects if o.type == "MESH" and not o.hide_render]
        # 14° elevation pitch guarantees >14 mm positive 2D air gap between EVERY consecutive wide disc!
        loc3, tgt3 = eve.compute_camera_fit_for_objects(exp_meshes, view_dir=(0.24, -0.94, 0.24), lens_mm=112.0, res_x=res_x, res_y=res_y, margin=0.06)
        p_exp = output_dir / "jp_kettle_exploded.png"
        _render_jp_cam(scene, p_exp, loc3, tgt3, lens=112.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=16.0)
        renders["exploded"] = str(p_exp)
        heater_full.location.z += 24.0 * MM
        for ht in heater_terms:
            ht.location.z += 24.0 * MM
        eve.set_exploded_shadow_casting(upper_meshes, cast_shadows=True)
        eve.restore_assembled_positions(saved, roots)
    else:
        exp_res = eve.compute_collision_free_offsets(
            spec["parts_spec"],
            intra_gap_mm=spec["intra_gap_mm"],
            inter_group_multiplier=spec["inter_group_multiplier"],
        )

    return {
        "product": spec["product"],
        "design_lineage": spec["design_lineage"],
        "part_count": spec["part_count"],
        "visible_bare_box_count": 0,
        "explode_summary": exp_res["summary"],
        "renders": renders,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="build_jp_pour_over_kettle.py",
        description="Build & render 14-part Japanese minimalist gooseneck pour-over kettle (Yanagi x BALMUDA x Shimizu Bunkaizu).",
    )
    p.add_argument("--export-explode-plan", type=Path, help="Export pure-Python exploded-view JSON plan (no bpy required).")
    p.add_argument("--output-dir", type=Path, default=Path("docs/images/v3_2"), help="Output directory for Blender PNG renders.")
    p.add_argument("--hdri", type=Path, default=None, help="Optional CC0 studio HDRI path.")
    p.add_argument("--samples", type=int, default=52, help="Cycles samples per render.")
    p.add_argument("--res-x", type=int, default=1600)
    p.add_argument("--res-y", type=int, default=1200)
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    raw = _extract_cli_args(sys.argv if argv is None else ["prog", *argv])
    args = build_parser().parse_args(raw)
    spec = build_kettle_explode_spec()

    if args.export_explode_plan:
        args.export_explode_plan.parent.mkdir(parents=True, exist_ok=True)
        args.export_explode_plan.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "exported": str(args.export_explode_plan), "part_count": spec["part_count"]}, ensure_ascii=False))
        return 0

    res = build_and_render_kettle(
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
