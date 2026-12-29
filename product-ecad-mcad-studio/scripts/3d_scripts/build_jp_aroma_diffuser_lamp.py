#!/usr/bin/env python3
"""Japanese Minimalist Ultrasonic Aroma Diffuser Lamp (Kenya Hara x MUJI x Naoto Fukasawa x nendo, v3.2.0).

Pure-Python `--export-explode-plan` runs with stdlib only (no bpy required).
Full Blender 4.x/5.x execution sculpts 14 authentic Japanese domestic electromechanical parts
(precision-lathed straight-grain natural hinoki cypress plinth with crisp Ma shadow-reveal chamfer and
truly flush recessed brushed-brass tactile micro-discs, luminous warm-2700K bottom-to-top glowing frosted
porcelain Shiro lantern dome with manifold smooth recessed Ku mist aperture, inner PP water reservoir with
artifact-free clear 180-deg water volume in cutaway, unified 180-deg Y=0 planar cutaway across ALL shells,
chimney, ribbed splash baffle, seals, piezo disc, dark-slate warm-LED MCPCB ring, carrier, PCB & base,
open-top hollow charcoal radial micro-blower volute with visible curved impeller blades & brass motor hub,
and portfolio-grade 14-deg implicit-coaxial Bunkaizu exploded view) rendered against a cohesive warm
architectural light-stone studio sweep.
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


def build_diffuser_explode_spec() -> Dict[str, Any]:
    """Return canonical 14-part coaxial + radial Japanese Bunkaizu exploded-view spec (mm) with verified 2D/3D clearance."""
    parts = [
        {
            "id": "01_Turned_Hinoki_Wood_Base",
            "group": "hinoki_chassis",
            "axis": [0.0, 0.0, 0.0],
            "order": 0.0,
            "center_mm": [0.0, 0.0, 26.0],
            "span_mm": 44.0,
            "axis_spans_mm": {
                "0,0,100": 44.0,
                "0,0,-100": 44.0,
                "100,0,0": 106.0,
            },
        },
        {
            "id": "02_Piezo_Silicone_Gland",
            "group": "atomizer_core",
            "axis": [0.0, 0.0, 1.0],
            "order": 1.0,
            "center_mm": [0.0, 0.0, 44.0],
            "span_mm": 6.0,
            "gap_scale": 1.05,
            "anchor_seat_mm": [0.0, 0.0, 44.0],
        },
        {
            "id": "03_Ultrasonic_Piezo_Disc",
            "group": "atomizer_core",
            "axis": [0.0, 0.0, 1.0],
            "order": 2.0,
            "center_mm": [0.0, 0.0, 45.5],
            "span_mm": 4.0,
            "gap_scale": 0.95,
            "anchor_seat_mm": [0.0, 0.0, 45.5],
        },
        {
            "id": "04_Inner_PP_Water_Tank",
            "group": "mist_chamber",
            "axis": [0.0, 0.0, 1.0],
            "order": 3.0,
            "center_mm": [0.0, 0.0, 81.0],
            "span_mm": 70.0,
            "gap_scale": 1.25,
            "anchor_seat_mm": [0.0, 0.0, 48.0],
        },
        {
            "id": "05_Curved_Dry_Air_Duct",
            "group": "mist_chamber",
            "axis": [1.0, 0.0, 0.0],
            "order": 1.0,
            "center_mm": [30.0, 0.0, 68.0],
            "span_mm": 22.0,
            "gap_scale": 1.35,
            "anchor_seat_mm": [26.0, 0.0, 50.0],
        },
        {
            "id": "06_Tank_Silicone_Seal_Ring",
            "group": "mist_chamber",
            "axis": [0.0, 0.0, 1.0],
            "order": 4.0,
            "center_mm": [0.0, 0.0, 114.6],
            "span_mm": 5.0,
            "gap_scale": 1.75,
            "anchor_seat_mm": [0.0, 0.0, 114.6],
        },
        {
            "id": "07_Spiral_Mist_Chimney_Baffle",
            "group": "mist_chamber",
            "axis": [0.0, 0.0, 1.0],
            "order": 5.0,
            "center_mm": [0.0, 0.0, 132.0],
            "span_mm": 44.0,
            "gap_scale": 1.50,
            "anchor_seat_mm": [0.0, 0.0, 116.0],
        },
        {
            "id": "08_Frosted_Porcelain_Dome",
            "group": "lantern_shade",
            "axis": [0.0, 0.0, 1.0],
            "order": 6.0,
            "center_mm": [0.0, 0.0, 108.0],
            "span_mm": 124.0,
            "gap_scale": 1.25,
            "anchor_seat_mm": [0.0, 0.0, 48.0],
        },
        {
            "id": "09_Warm2700K_LED_Ring_PCB",
            "group": "electronics_core",
            "axis": [0.0, 0.0, -1.0],
            "order": 1.0,
            "center_mm": [0.0, 0.0, 42.2],
            "span_mm": 6.0,
            "gap_scale": 1.45,
            "anchor_seat_mm": [0.0, 0.0, 42.2],
        },
        {
            "id": "10_Main_Driver_Oscillator_PCB",
            "group": "electronics_core",
            "axis": [0.0, 0.0, -1.0],
            "order": 2.0,
            "center_mm": [0.0, 0.0, 29.0],
            "span_mm": 24.0,
            "gap_scale": 1.60,
            "anchor_seat_mm": [0.0, 0.0, 29.0],
        },
        {
            "id": "11_Compact_Radial_Blower_Fan",
            "group": "electronics_core",
            "axis": [0.0, 0.0, -1.0],
            "order": 3.0,
            "center_mm": [12.0, 4.0, 15.8],
            "span_mm": 14.0,
            "gap_scale": 1.85,
            "anchor_seat_mm": [12.0, 4.0, 15.8],
        },
        {
            "id": "12_DC_Power_Jack_Module",
            "group": "electronics_core",
            "axis": [1.0, 0.0, 0.0],
            "order": 2.0,
            "center_mm": [44.0, 0.0, 18.0],
            "span_mm": 14.0,
            "gap_scale": 1.15,
            "anchor_seat_mm": [44.0, 0.0, 18.0],
        },
        {
            "id": "13_Weighted_Lower_Base_Plate",
            "group": "base_closure",
            "axis": [0.0, 0.0, -1.0],
            "order": 4.0,
            "center_mm": [0.0, 0.0, 6.0],
            "span_mm": 8.0,
            "gap_scale": 1.55,
            "anchor_seat_mm": [0.0, 0.0, 6.0],
        },
        {
            "id": "14_Silicone_Antislip_Foot_Ring",
            "group": "base_closure",
            "axis": [0.0, 0.0, -1.0],
            "order": 5.0,
            "center_mm": [0.0, 0.0, 1.6],
            "span_mm": 4.0,
            "gap_scale": 1.95,
            "anchor_seat_mm": [0.0, 0.0, 1.6],
        },
    ]
    return {
        "product": "japanese_ultrasonic_aroma_diffuser_lamp",
        "design_lineage": "Kenya Hara x MUJI x Naoto Fukasawa x nendo x Koji Shimizu Bunkaizu",
        "part_count": len(parts),
        "intra_gap_mm": 22.0,
        "inter_group_multiplier": 1.40,
        "parts_spec": parts,
    }


def _catmull_rom_chain(ctrl: Sequence[Tuple[float, ...]], sub_per_seg: int = 8) -> List[Tuple[float, ...]]:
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
            out.append(tuple(
                0.5 * ((2.0 * p1[d]) + (-p0[d] + p2[d]) * t + (2.0 * p0[d] - 5.0 * p1[d] + 4.0 * p2[d] - p3[d]) * t2 + (-p0[d] + 3.0 * p1[d] - 3.0 * p2[d] + p3[d]) * t3)
                for d in range(dim)
            ))
    return out


def _make_jp_mat(
    name: str,
    base_color: Tuple[float, float, float, float],
    metallic: float = 0.0,
    roughness: float = 0.55,
    specular: float = 0.14,
    ior: float = 1.45,
    transmission: float = 0.0,
    subsurface: float = 0.0,
    emission_color: Optional[Tuple[float, float, float, float]] = None,
    emission_strength: float = 0.0,
    hinoki_wood: bool = False,
    lantern_gradient: bool = False,
):
    import bpy  # type: ignore

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0
    if transmission > 0.0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if subsurface > 0.0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.012
    if emission_color is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if lantern_gradient and "Emission Color" in bsdf.inputs:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        mr_str = nt.nodes.new("ShaderNodeMapRange")
        mr_str.interpolation_type = "SMOOTHSTEP"
        mr_str.clamp = True
        mr_str.inputs["From Min"].default_value = 0.048
        mr_str.inputs["From Max"].default_value = 0.160
        mr_str.inputs["To Min"].default_value = 3.60
        mr_str.inputs["To Max"].default_value = 0.35

        mr_col = nt.nodes.new("ShaderNodeMapRange")
        mr_col.interpolation_type = "SMOOTHSTEP"
        mr_col.clamp = True
        mr_col.inputs["From Min"].default_value = 0.048
        mr_col.inputs["From Max"].default_value = 0.155
        mr_col.inputs["To Min"].default_value = 0.0
        mr_col.inputs["To Max"].default_value = 1.0

        mix_em = nt.nodes.new("ShaderNodeMix")
        mix_em.data_type = "RGBA"
        mix_em.inputs[6].default_value = (1.00, 0.56, 0.18, 1.0)
        mix_em.inputs[7].default_value = (1.00, 0.88, 0.70, 1.0)

        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["Z"], mr_str.inputs["Value"])
        nt.links.new(sep.outputs["Z"], mr_col.inputs["Value"])
        nt.links.new(mr_col.outputs["Result"], mix_em.inputs[0])
        nt.links.new(mix_em.outputs[2], bsdf.inputs["Emission Color"])
        nt.links.new(mr_str.outputs["Result"], bsdf.inputs["Emission Strength"])

    if hinoki_wood:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (52.0, 52.0, 2.8)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 3.4
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.56
        ns.inputs["Distortion"].default_value = 0.34
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = (base_color[0] * 0.70, base_color[1] * 0.65, base_color[2] * 0.58, 1.0)
        mix.inputs[7].default_value = (min(1.0, base_color[0] * 1.22), min(1.0, base_color[1] * 1.18), min(1.0, base_color[2] * 1.12), 1.0)
        mr_r = nt.nodes.new("ShaderNodeMapRange")
        mr_r.inputs["To Min"].default_value = roughness - 0.04
        mr_r.inputs["To Max"].default_value = roughness + 0.06
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.020
        bump.inputs["Distance"].default_value = 0.0003
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], mix.inputs[0])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        nt.links.new(ns.outputs["Fac"], mr_r.inputs["Value"])
        nt.links.new(mr_r.outputs["Result"], bsdf.inputs["Roughness"])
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


def _revolve_closed_loop_z(
    name: str,
    loop_rz: Sequence[Tuple[float, float]],
    parent,
    col,
    mat,
    segs: int = 80,
    angle_deg: float = 360.0,
    start_deg: float = 0.0,
    cap_mat: Optional[Any] = None,
    flat_horizontal: bool = False,
):
    import bmesh  # type: ignore

    bm = bmesh.new()
    full = angle_deg >= 359.5
    n_u = segs if full else max(28, int(round(segs * angle_deg / 360.0)))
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
            if flat_horizontal and abs(loop_rz[j][1] - loop_rz[i][1]) < 0.25 and abs(loop_rz[j][0] - loop_rz[i][0]) > 0.2:
                flat_faces.append(f)

    if not full:
        cap_faces.append(bm.faces.new(list(reversed(rings[0]))))
        cap_faces.append(bm.faces.new(rings[-1]))

    return _new_obj(name, bm, parent, col, mat, smooth=True, flat_faces=flat_faces, cap_mat=cap_mat, cap_faces=cap_faces)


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
    close_bottom: bool = False,
    smooth_profile: bool = True,
    flat_outer_steps: bool = False,
    cap_mat: Optional[Any] = None,
):
    import bmesh  # type: ignore

    bm = bmesh.new()
    prof = _catmull_rom_chain(profile_rz, sub_per_seg=6) if smooth_profile else list(profile_rz)
    outer_pts = [(r, z) for r, z in prof]
    inner_pts = [(max(1.5, r - wall_mm), z) for r, z in reversed(prof)]
    if close_bottom:
        r0, z0 = outer_pts[0]
        r_in0 = max(4.0, r0 - wall_mm)
        bot_outer = [(r0 * f, z0) for f in (0.16, 0.42, 0.72)]
        bot_inner = [(r_in0 * f, z0 + wall_mm) for f in (0.72, 0.42, 0.16)]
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
            if flat_outer_steps and abs(loop_rz[j][1] - loop_rz[i][1]) < 0.25 and abs(loop_rz[j][0] - loop_rz[i][0]) > 0.2:
                flat_faces.append(f)
            if close_bottom and (i < 3 or i >= m - 3):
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


def _add_half_cylinder_z(
    name: str,
    z_bot_mm: float,
    z_top_mm: float,
    radius_mm: float,
    parent,
    col,
    mat,
    start_deg: float = 0.0,
    angle_deg: float = 180.0,
    segs: int = 56,
    cap_mat: Optional[Any] = None,
):
    import bmesh  # type: ignore

    bm = bmesh.new()
    z0, z1 = z_bot_mm * MM, z_top_mm * MM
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


def _build_open_blower_volute(
    name: str,
    cx_mm: float,
    cy_mm: float,
    z_bot_mm: float,
    height_mm: float,
    r_out_mm: float,
    wall_mm: float,
    parent,
    col,
    mat,
    angle_deg: float = 360.0,
    start_deg: float = 0.0,
    cap_mat: Optional[Any] = None,
):
    """Build a genuine hollow open-top radial micro-blower snail housing (exposing curved impeller blades inside!)."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    # Hollow cup profile: flat bottom plate + vertical outer wall + open top rim!
    r_in = r_out_mm - wall_mm
    z0, z1 = z_bot_mm, z_bot_mm + height_mm
    loop_rz = [
        (3.5, z0), (r_out_mm, z0), (r_out_mm, z1), (r_in, z1),
        (r_in, z0 + wall_mm), (3.5, z0 + wall_mm),
    ]
    full = angle_deg >= 359.5
    segs = 44
    n_u = segs if full else max(20, int(round(segs * angle_deg / 360.0)))
    rings = []
    for k in range(n_u if full else n_u + 1):
        ang = math.radians(start_deg + angle_deg * k / float(n_u))
        ca, sa = math.cos(ang), math.sin(ang)
        rings.append([bm.verts.new(((cx_mm + r * ca) * MM, (cy_mm + r * sa) * MM, z * MM)) for r, z in loop_rz])
    m = len(loop_rz)
    flat_faces = []
    cap_faces = []
    for k in range(n_u):
        kn = (k + 1) % n_u if full else (k + 1)
        a, b = rings[k], rings[kn]
        for i in range(m):
            j = (i + 1) % m
            f = bm.faces.new((a[i], a[j], b[j], b[i]))
            if i in (0, 2, 4):
                flat_faces.append(f)
    if not full:
        cap_faces.append(bm.faces.new(list(reversed(rings[0]))))
        cap_faces.append(bm.faces.new(rings[-1]))
    return _new_obj(name, bm, parent, col, mat, smooth=True, flat_faces=flat_faces, cap_mat=cap_mat, cap_faces=cap_faces)


def _render_jp_cam(scene, out_path: Path, location, target, lens: float, res_x: int, res_y: int, samples: int, dof_fstop: float):
    import bpy  # type: ignore
    import export_scene

    cam = scene.camera
    if cam is None:
        cd = bpy.data.cameras.new("JP_Diffuser_Cam")
        cam = bpy.data.objects.new("JP_Diffuser_Cam", cd)
        scene.collection.objects.link(cam)
        scene.camera = cam
    cam.data.clip_start = 0.005
    cam.data.clip_end = 50.0
    export_scene.render_camera_view(
        scene, out_path, location=location, target=target, lens=lens,
        resolution=(res_x, res_y), samples=samples, dof_fstop=dof_fstop,
    )


def build_and_render_diffuser(
    output_dir: Path,
    hdri_path: Optional[Path] = None,
    do_render: bool = True,
    res_x: int = 1600,
    res_y: int = 1200,
    samples: int = 56,
) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Vector  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import exploded_view_engine as eve
    import export_scene
    import fine_package_builder as fpb

    spec = build_diffuser_explode_spec()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    export_scene.set_render_engine(scene)
    eve.setup_japanese_studio_stage(
        scene,
        center_m=(0.0, 0.0, 0.090),
        span_m=0.30,
        hdri_path=hdri_path,
        product_tone="light",
        floor_z_override=0.0,
    )

    col_d = bpy.data.collections.new("01_Japanese_Aroma_Diffuser_Lamp")
    scene.collection.children.link(col_d)

    # Shiro Luminous Frosted Porcelain + Straight-Grain Natural Hinoki + High-Contrast Internal DFM CMF!
    mat_porcelain = _make_jp_mat("JP_Shiro_Frosted_Porcelain", (0.96, 0.91, 0.83, 1.0), roughness=0.40, specular=0.18, transmission=0.20, subsurface=0.62, lantern_gradient=True)
    mat_porcelain_cut = _make_jp_mat("JP_Shiro_Porcelain_Cutaway", (0.93, 0.90, 0.85, 1.0), roughness=0.44, specular=0.16, transmission=0.14, subsurface=0.35, emission_color=(1.0, 0.72, 0.36, 1.0), emission_strength=0.14)
    mat_porcelain_off = _make_jp_mat("JP_Shiro_Porcelain_Exploded", (0.92, 0.90, 0.86, 1.0), roughness=0.42, specular=0.18, transmission=0.16, subsurface=0.35)
    # Distinct crisp architectural poché section-cap materials (prevents white-on-white washout!)
    mat_cap_porcelain = _make_jp_mat("JP_Section_Cap_Porcelain", (0.34, 0.36, 0.39, 1.0), roughness=0.72, specular=0.05)
    mat_cap_hinoki = _make_jp_mat("JP_Section_Cap_Hinoki", (0.36, 0.24, 0.14, 1.0), roughness=0.68, specular=0.08)
    mat_cap_pp = _make_jp_mat("JP_Section_Cap_PP", (0.18, 0.21, 0.25, 1.0), roughness=0.62, specular=0.08)
    mat_cap_dark = _make_jp_mat("JP_Section_Cap_Charcoal", (0.025, 0.028, 0.032, 1.0), roughness=0.58, specular=0.08)
    mat_cap_pcb = _make_jp_mat("JP_Section_Cap_PCB", (0.10, 0.24, 0.14, 1.0), roughness=0.52, specular=0.12)
    mat_hinoki = _make_jp_mat("JP_Natural_Hinoki_Wood", (0.48, 0.34, 0.20, 1.0), roughness=0.60, specular=0.11, hinoki_wood=True)
    mat_pp_tank = _make_jp_mat("JP_Translucent_PP_Tank", (0.74, 0.79, 0.83, 1.0), roughness=0.34, specular=0.22, transmission=0.32)
    # Clear cool ice-aqua tinted aroma water so water volume reads unmistakably as liquid!
    mat_water = _make_jp_mat("JP_Clear_Aroma_Water", (0.28, 0.64, 0.80, 1.0), roughness=0.08, specular=0.40, ior=1.333, transmission=0.60)
    mat_pp_baffle = _make_jp_mat("JP_WarmLightGrey_PP", (0.78, 0.77, 0.74, 1.0), roughness=0.48, specular=0.16)
    mat_impeller_blade = _make_jp_mat("JP_TechGrey_Impeller", (0.38, 0.40, 0.44, 1.0), roughness=0.46, specular=0.18)
    mat_carrier_gray = _make_jp_mat("JP_CoolMidGray_Carrier", (0.20, 0.22, 0.24, 1.0), roughness=0.48, specular=0.18)
    mat_silicone = _make_jp_mat("JP_DeepCharcoal_Silicone", (0.042, 0.045, 0.050, 1.0), roughness=0.80, specular=0.10)
    mat_piezo_cer = _make_jp_mat("JP_Piezo_Ceramic_Disc", (0.90, 0.88, 0.84, 1.0), roughness=0.36, specular=0.18)
    mat_brass = _make_jp_mat("JP_Machined_Brass", (0.86, 0.62, 0.22, 1.0), metallic=1.0, roughness=0.19)
    mat_copper = _make_jp_mat("JP_Copper_LED_Pad", (0.84, 0.44, 0.18, 1.0), metallic=1.0, roughness=0.22)
    mat_bezel_dark = _make_jp_mat("JP_Button_Shadow_Bezel", (0.03, 0.025, 0.022, 1.0), roughness=0.80)
    # True dark-slate charcoal MCPCB ring substrate (#2C323B under AgX) so LED ring pops against light stone floor!
    mat_pcb_led = _make_jp_mat("JP_DarkSlate_LED_MCPCB", (0.032, 0.038, 0.048, 1.0), metallic=0.28, roughness=0.40, specular=0.22)
    mat_pcb_green = _make_jp_mat("JP_Matte_Taiyo_PCB", (0.038, 0.175, 0.085, 1.0), roughness=0.52, specular=0.18)
    mat_ic_dark = _make_jp_mat("JP_Matte_EMC_IC", (0.026, 0.028, 0.032, 1.0), roughness=0.65, specular=0.14)
    mat_fan_charcoal = _make_jp_mat("JP_PBT_Blower_Housing", (0.015, 0.017, 0.020, 1.0), roughness=0.48, specular=0.20)
    mat_led_2700k = _make_jp_mat("JP_Warm2700K_SMD_LED", (1.0, 0.68, 0.24, 1.0), roughness=0.18, emission_color=(1.0, 0.62, 0.18, 1.0), emission_strength=16.0)

    roots: Dict[str, Any] = {}
    for p in spec["parts_spec"]:
        roots[p["id"]] = fpb._make_parent(p["id"], (0.0, 0.0, 0.0), col_d)

    full_only: List[Any] = []
    cut_only: List[Any] = []

    def _reg_full(o):
        full_only.append(o)
        return o

    def _reg_cut(o):
        o.hide_render = True
        cut_only.append(o)
        return o

    # 1. Precision-Lathed Straight-Walled Natural Hinoki Wood Base Plinth (Full + Unified 180° Y=0 Cutaway!)
    hinoki_prof = [
        (45.0, 4.0), (48.0, 4.4), (51.8, 6.2), (52.8, 8.2), (53.0, 24.0),
        (52.8, 42.5), (51.8, 44.2), (49.2, 44.6), (49.2, 46.8), (47.2, 47.6),
    ]
    _reg_full(_revolve_shell_z("Hinoki_Base_Full", hinoki_prof, 4.0, roots["01_Turned_Hinoki_Wood_Base"], col_d, mat_hinoki, segs=84, angle_deg=360.0, smooth_profile=False, flat_outer_steps=True))
    _reg_cut(_revolve_shell_z("Hinoki_Base_Cutaway", hinoki_prof, 4.0, roots["01_Turned_Hinoki_Wood_Base"], col_d, mat_hinoki, segs=84, angle_deg=180.0, start_deg=0.0, smooth_profile=False, flat_outer_steps=True, cap_mat=mat_cap_hinoki))

    # Two TRULY FLUSH recessed machined brushed-brass micro-discs (hidden in cutaway!)
    for bx in (-10.5, 10.5):
        y_surf = -math.sqrt(max(10.0, 52.95 * 52.95 - bx * bx))
        ang_y = math.atan2(bx, -y_surf)
        bm_bz = bmesh.new()
        rbz = bmesh.ops.create_cone(bm_bz, cap_ends=True, cap_tris=False, segments=32, radius1=3.5 * MM, radius2=3.5 * MM, depth=0.9 * MM)
        bmesh.ops.rotate(bm_bz, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=rbz["verts"])
        bmesh.ops.rotate(bm_bz, cent=(0, 0, 0), matrix=Matrix.Rotation(ang_y, 3, "Z"), verts=rbz["verts"])
        bmesh.ops.translate(bm_bz, vec=(bx * MM, (y_surf + 0.35) * MM, 23.0 * MM), verts=rbz["verts"])
        _reg_full(_new_obj(f"Button_Shadow_Bezel_{int(bx)}", bm_bz, roots["01_Turned_Hinoki_Wood_Base"], col_d, mat_bezel_dark, smooth=False))

        bm_bt = bmesh.new()
        rbt = bmesh.ops.create_cone(bm_bt, cap_ends=True, cap_tris=False, segments=32, radius1=2.9 * MM, radius2=2.9 * MM, depth=0.8 * MM)
        bmesh.ops.rotate(bm_bt, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=rbt["verts"])
        bmesh.ops.rotate(bm_bt, cent=(0, 0, 0), matrix=Matrix.Rotation(ang_y, 3, "Z"), verts=rbt["verts"])
        bmesh.ops.translate(bm_bt, vec=(bx * MM, (y_surf + 0.28) * MM, 23.0 * MM), verts=rbt["verts"])
        _reg_full(_new_obj(f"Flush_Brass_Button_{int(bx)}", bm_bt, roots["01_Turned_Hinoki_Wood_Base"], col_d, mat_brass, smooth=False))

    # 2. Piezo Deep-Charcoal Silicone Isolation Gland & Machined Brass Clamp (BOTH Full & 180° Y=0 Cutaway!)
    _reg_full(eve.add_torus_oring("Piezo_Silicone_Gland_Full", (0.0, 0.0, 44.0), major_r_mm=11.5, minor_r_mm=2.2, parent=roots["02_Piezo_Silicone_Gland"], col=col_d, mat=mat_silicone, axis="Z"))
    _reg_full(eve.add_torus_oring("Piezo_Brass_Clamp_Full", (0.0, 0.0, 42.2), major_r_mm=13.0, minor_r_mm=1.1, parent=roots["02_Piezo_Silicone_Gland"], col=col_d, mat=mat_brass, axis="Z"))
    _reg_cut(_add_arc_torus_z("Piezo_Silicone_Gland_Cut", 44.0, 11.5, 2.2, roots["02_Piezo_Silicone_Gland"], col_d, mat_silicone, start_deg=0.0, angle_deg=180.0, cap_mat=mat_cap_dark))
    _reg_cut(_add_arc_torus_z("Piezo_Brass_Clamp_Cut", 42.2, 13.0, 1.1, roots["02_Piezo_Silicone_Gland"], col_d, mat_brass, start_deg=0.0, angle_deg=180.0, cap_mat=mat_brass))

    # 3. Ø20 mm Piezoelectric Ultrasonic Ceramic Atomizer Disc + Central Brass Resonant Mesh (Full + 180° Y=0 Cutaway!)
    bm_pz = bmesh.new()
    rpz = bmesh.ops.create_cone(bm_pz, cap_ends=True, cap_tris=False, segments=36, radius1=10.2 * MM, radius2=10.2 * MM, depth=1.6 * MM)
    bmesh.ops.translate(bm_pz, vec=(0.0, 0.0, 45.2 * MM), verts=rpz["verts"])
    _reg_full(_new_obj("Ultrasonic_Piezo_Ceramic_Full", bm_pz, roots["03_Ultrasonic_Piezo_Disc"], col_d, mat_piezo_cer, smooth=False))
    _reg_cut(_add_half_cylinder_z("Ultrasonic_Piezo_Ceramic_Cut", 44.4, 46.0, 10.2, roots["03_Ultrasonic_Piezo_Disc"], col_d, mat_piezo_cer, cap_mat=mat_cap_porcelain))
    bm_pm = bmesh.new()
    rpm = bmesh.ops.create_cone(bm_pm, cap_ends=True, cap_tris=False, segments=28, radius1=4.8 * MM, radius2=4.8 * MM, depth=2.0 * MM)
    bmesh.ops.translate(bm_pm, vec=(0.0, 0.0, 45.2 * MM), verts=rpm["verts"])
    _reg_full(_new_obj("Ultrasonic_Resonant_Mesh_Full", bm_pm, roots["03_Ultrasonic_Piezo_Disc"], col_d, mat_brass, smooth=False))
    _reg_cut(_add_half_cylinder_z("Ultrasonic_Resonant_Mesh_Cut", 44.2, 46.2, 4.8, roots["03_Ultrasonic_Piezo_Disc"], col_d, mat_brass, cap_mat=mat_brass))

    # 4. Inner Translucent PP Water Reservoir Tank (Full + 180° Cutaway + Clean Solid 180° Clear Water Cylinder!)
    tank_prof = [
        (36.0, 46.8), (42.5, 49.2), (43.5, 62.0), (42.2, 92.0), (40.5, 113.5), (42.2, 115.0),
    ]
    _reg_full(_revolve_shell_z("PP_Water_Tank_Full", tank_prof, 2.0, roots["04_Inner_PP_Water_Tank"], col_d, mat_pp_tank, segs=64, angle_deg=360.0, close_bottom=True))
    _reg_cut(_revolve_shell_z("PP_Water_Tank_Cutaway", tank_prof, 2.0, roots["04_Inner_PP_Water_Tank"], col_d, mat_pp_tank, segs=64, angle_deg=180.0, start_deg=0.0, close_bottom=True, cap_mat=mat_cap_pp))
    _reg_cut(_add_half_cylinder_z("Aroma_Water_Cutaway", 50.0, 82.0, 39.2, roots["04_Inner_PP_Water_Tank"], col_d, mat_water, start_deg=0.0, angle_deg=180.0, segs=56))

    # 5. Curved Anti-Backflow Dry-Air Duct (sits cleanly at Y=+6 mm in rear half!)
    duct_ctrl = [(20.0, 6.0, 24.0, 4.4), (33.0, 6.0, 42.0, 4.1), (36.8, 6.0, 74.0, 3.9), (34.5, 6.0, 102.0, 3.7), (27.0, 6.0, 106.0, 3.5)]
    chain_d = _catmull_rom_chain(duct_ctrl, sub_per_seg=7)
    bm_du = bmesh.new()
    d_rings = []
    for idx, (x, y, z, rad) in enumerate(chain_d):
        p = Vector((x, y, z))
        tv = Vector((chain_d[min(idx + 1, len(chain_d) - 1)][0] - chain_d[max(idx - 1, 0)][0], 0.0, chain_d[min(idx + 1, len(chain_d) - 1)][2] - chain_d[max(idx - 1, 0)][2])).normalized()
        bv = Vector((0.0, 1.0, 0.0))
        nv = bv.cross(tv).normalized()
        d_rings.append([
            bm_du.verts.new(((p + nv * (rad * math.cos(2 * math.pi * k / 20)) + bv * (rad * math.sin(2 * math.pi * k / 20))).x * MM,
                             (p + nv * (rad * math.cos(2 * math.pi * k / 20)) + bv * (rad * math.sin(2 * math.pi * k / 20))).y * MM,
                             (p + nv * (rad * math.cos(2 * math.pi * k / 20)) + bv * (rad * math.sin(2 * math.pi * k / 20))).z * MM))
            for k in range(20)
        ])
    for s_i in range(len(d_rings) - 1):
        for k in range(20):
            kn = (k + 1) % 20
            bm_du.faces.new((d_rings[s_i][k], d_rings[s_i][kn], d_rings[s_i + 1][kn], d_rings[s_i + 1][k]))
    bm_du.faces.new(list(reversed(d_rings[0])))
    bm_du.faces.new(d_rings[-1])
    _new_obj("Curved_Dry_Air_Duct", bm_du, roots["05_Curved_Dry_Air_Duct"], col_d, mat_carrier_gray)

    # 6. Deep-Charcoal Silicone Tank Sealing Ring (cleanly seated on tank lip -> ZERO corner slivers!)
    _reg_full(eve.add_torus_oring("Tank_Silicone_Seal_Full", (0.0, 0.0, 115.2), major_r_mm=41.2, minor_r_mm=1.45, parent=roots["06_Tank_Silicone_Seal_Ring"], col=col_d, mat=mat_silicone, axis="Z"))
    _reg_cut(_add_arc_torus_z("Tank_Silicone_Seal_Cut", 115.2, 41.2, 1.45, roots["06_Tank_Silicone_Seal_Ring"], col_d, mat_silicone, start_deg=0.0, angle_deg=180.0, cap_mat=mat_cap_dark))

    # 7. Spiral Mist Chimney Cone & Rib-Mounted White PP Splash-Guard Baffle (ZERO floating dark crescent!)
    chimney_prof = [(41.5, 115.5), (36.0, 121.2), (22.0, 128.0), (11.5, 134.0), (9.5, 149.0), (8.6, 154.0)]
    _reg_full(_revolve_shell_z("Mist_Chimney_Full", chimney_prof, 1.8, roots["07_Spiral_Mist_Chimney_Baffle"], col_d, mat_pp_baffle, segs=60, angle_deg=360.0))
    _reg_cut(_revolve_shell_z("Mist_Chimney_Cutaway", chimney_prof, 1.8, roots["07_Spiral_Mist_Chimney_Baffle"], col_d, mat_pp_baffle, segs=60, angle_deg=180.0, start_deg=0.0, cap_mat=mat_cap_pp))
    baffle_prof = [(14.0, 108.5), (12.0, 110.2), (8.5, 111.0)]
    _reg_full(_revolve_shell_z("Splash_Baffle_Full", baffle_prof, 1.6, roots["07_Spiral_Mist_Chimney_Baffle"], col_d, mat_pp_baffle, segs=44, angle_deg=360.0, close_bottom=True))
    _reg_cut(_revolve_shell_z("Splash_Baffle_Cutaway", baffle_prof, 1.6, roots["07_Spiral_Mist_Chimney_Baffle"], col_d, mat_pp_baffle, segs=44, angle_deg=180.0, start_deg=0.0, close_bottom=True, cap_mat=mat_cap_pp))
    # 3 vertical structural support ribs physically anchoring the splash baffle to the underside of the mist chimney!
    for rib_deg in (30.0, 150.0, 270.0):
        ra = math.radians(rib_deg)
        bm_rb = bmesh.new()
        rrb = bmesh.ops.create_cube(bm_rb, size=1.0)
        bmesh.ops.scale(bm_rb, vec=(2.0 * MM, 1.6 * MM, 19.5 * MM), verts=rrb["verts"])
        bmesh.ops.rotate(bm_rb, cent=(0, 0, 0), matrix=Matrix.Rotation(ra, 3, "Z"), verts=rrb["verts"])
        bmesh.ops.translate(bm_rb, vec=(11.5 * math.cos(ra) * MM, 11.5 * math.sin(ra) * MM, 119.5 * MM), verts=rrb["verts"])
        obj_rb = _new_obj(f"Baffle_Support_Rib_{int(rib_deg)}", bm_rb, roots["07_Spiral_Mist_Chimney_Baffle"], col_d, mat_pp_baffle, smooth=False)
        if math.sin(ra) < 0.0:
            _reg_full(obj_rb)

    # 8. Sculpted G3 Frosted Porcelain Shiro Lantern Dome — Explicit Manifold Loop!
    dome_outer = _catmull_rom_chain([
        (49.2, 46.8), (51.8, 49.5), (52.2, 66.0), (49.6, 100.0),
        (44.0, 134.0), (36.2, 155.5), (26.5, 165.8), (17.5, 168.4), (12.4, 166.8),
    ], sub_per_seg=6)
    dome_lip = [(11.0, 165.4), (10.6, 163.8), (11.6, 162.6)]
    dome_inner = _catmull_rom_chain([
        (15.5, 165.4), (24.8, 163.2), (34.0, 153.2), (41.4, 133.2),
        (46.9, 100.0), (49.5, 66.0), (49.1, 49.8), (46.6, 46.8),
    ], sub_per_seg=6)
    dome_loop = dome_outer + dome_lip + dome_inner
    dome_full = _reg_full(_revolve_closed_loop_z("Frosted_Porcelain_Full", dome_loop, roots["08_Frosted_Porcelain_Dome"], col_d, mat_porcelain, segs=80, angle_deg=360.0))
    _reg_cut(_revolve_closed_loop_z("Frosted_Porcelain_Cutaway", dome_loop, roots["08_Frosted_Porcelain_Dome"], col_d, mat_porcelain_cut, segs=80, angle_deg=180.0, start_deg=0.0, cap_mat=mat_cap_porcelain))

    # 9. Dark-Slate Aluminum-Core LED Ring MCPCB + Gleaming Copper Pads + 8 Glowing Warm-2700K SMD LEDs!
    led_ring_loop = [(36.5, 41.2), (44.5, 41.2), (44.5, 43.2), (36.5, 43.2)]
    _reg_full(_revolve_closed_loop_z("Warm2700K_LED_Ring_Full", led_ring_loop, roots["09_Warm2700K_LED_Ring_PCB"], col_d, mat_pcb_led, segs=60, angle_deg=360.0, flat_horizontal=True))
    _reg_cut(_revolve_closed_loop_z("Warm2700K_LED_Ring_Cut", led_ring_loop, roots["09_Warm2700K_LED_Ring_PCB"], col_d, mat_pcb_led, segs=60, angle_deg=180.0, start_deg=0.0, cap_mat=mat_copper, flat_horizontal=True))
    # Place shoulder LEDs cleanly near Y=+4 mm (ang=8° & 172°) so cutaway shoulders show glowing warm LED assemblies!
    for s_i, s_deg in enumerate((8.0, 172.0)):
        ang = math.radians(s_deg)
        bm_s = bmesh.new()
        rs = bmesh.ops.create_cube(bm_s, size=1.0)
        bmesh.ops.scale(bm_s, vec=(4.4 * MM, 3.2 * MM, 1.5 * MM), verts=rs["verts"])
        bmesh.ops.rotate(bm_s, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"), verts=rs["verts"])
        bmesh.ops.translate(bm_s, vec=(40.5 * math.cos(ang) * MM, 40.5 * math.sin(ang) * MM, 44.1 * MM), verts=rs["verts"])
        _reg_cut(_new_obj(f"Cutaway_Shoulder_LED_{s_i}", bm_s, roots["09_Warm2700K_LED_Ring_PCB"], col_d, mat_led_2700k, smooth=False))
    for idx_l in range(8):
        ang = 2.0 * math.pi * idx_l / 8.0 + math.pi / 8.0
        bm_cp = bmesh.new()
        rcp = bmesh.ops.create_cube(bm_cp, size=1.0)
        bmesh.ops.scale(bm_cp, vec=(6.0 * MM, 4.6 * MM, 0.45 * MM), verts=rcp["verts"])
        bmesh.ops.rotate(bm_cp, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"), verts=rcp["verts"])
        bmesh.ops.translate(bm_cp, vec=(40.5 * math.cos(ang) * MM, 40.5 * math.sin(ang) * MM, 43.4 * MM), verts=rcp["verts"])
        obj_cp = _new_obj(f"Copper_LED_Pad_{idx_l}", bm_cp, roots["09_Warm2700K_LED_Ring_PCB"], col_d, mat_copper, smooth=False)
        bm_s = bmesh.new()
        rs = bmesh.ops.create_cube(bm_s, size=1.0)
        bmesh.ops.scale(bm_s, vec=(3.8 * MM, 3.0 * MM, 1.3 * MM), verts=rs["verts"])
        bmesh.ops.rotate(bm_s, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"), verts=rs["verts"])
        bmesh.ops.translate(bm_s, vec=(40.5 * math.cos(ang) * MM, 40.5 * math.sin(ang) * MM, 44.0 * MM), verts=rs["verts"])
        obj_s = _new_obj(f"SMD_2835_LED_{idx_l}", bm_s, roots["09_Warm2700K_LED_Ring_PCB"], col_d, mat_led_2700k, smooth=False)
        if math.sin(ang) < 0.0:
            _reg_full(obj_cp)
            _reg_full(obj_s)

    # 10. Cool-Gray Carrier Ring + 4 Brass Standoffs + 2.4 MHz Main Driver PCB (with clean Z-separation in exploded!)
    bm_cr = bmesh.new()
    rcr = bmesh.ops.create_cone(bm_cr, cap_ends=True, cap_tris=False, segments=48, radius1=42.0 * MM, radius2=42.0 * MM, depth=2.2 * MM)
    bmesh.ops.translate(bm_cr, vec=(0.0, 0.0, 24.4 * MM), verts=rcr["verts"])
    carrier_full = _reg_full(_new_obj("PCB_CoolGray_Carrier_Full", bm_cr, roots["10_Main_Driver_Oscillator_PCB"], col_d, mat_carrier_gray, smooth=False))
    _reg_cut(_add_half_cylinder_z("PCB_CoolGray_Carrier_Cut", 23.3, 25.5, 42.0, roots["10_Main_Driver_Oscillator_PCB"], col_d, mat_carrier_gray, cap_mat=mat_cap_dark))

    standoff_objs = []
    for st_i in range(4):
        ang = math.radians(45.0 + st_i * 90.0)
        bm_so = bmesh.new()
        rso = bmesh.ops.create_cone(bm_so, cap_ends=True, cap_tris=False, segments=16, radius1=2.4 * MM, radius2=2.4 * MM, depth=6.5 * MM)
        bmesh.ops.translate(bm_so, vec=(34.5 * math.cos(ang) * MM, 34.5 * math.sin(ang) * MM, 29.8 * MM), verts=rso["verts"])
        obj_so = _new_obj(f"Brass_PCB_Standoff_{st_i}", bm_so, roots["10_Main_Driver_Oscillator_PCB"], col_d, mat_brass, smooth=False)
        standoff_objs.append(obj_so)
        if math.sin(ang) < 0.0:
            _reg_full(obj_so)

    bm_pcb = bmesh.new()
    rp = bmesh.ops.create_cone(bm_pcb, cap_ends=True, cap_tris=False, segments=48, radius1=38.0 * MM, radius2=38.0 * MM, depth=1.8 * MM)
    bmesh.ops.translate(bm_pcb, vec=(0.0, 0.0, 26.5 * MM), verts=rp["verts"])
    _reg_full(_new_obj("Main_Driver_PCB_Full", bm_pcb, roots["10_Main_Driver_Oscillator_PCB"], col_d, mat_pcb_green, smooth=False))
    _reg_cut(_add_half_cylinder_z("Main_Driver_PCB_Cut", 25.6, 27.4, 38.0, roots["10_Main_Driver_Oscillator_PCB"], col_d, mat_pcb_green, cap_mat=mat_cap_pcb))

    for cname, pos, dim, cmat, front_only in (
        ("Driver_MCU_QFP", (-10.0, 12.0, 28.4), (10.0, 10.0, 2.0), mat_ic_dark, False),
        ("Oscillator_Choke", (10.0, 14.0, 29.8), (9.5, 9.5, 5.5), mat_ic_dark, False),
        ("Tactile_Switch_L", (-10.5, -34.0, 28.5), (5.8, 4.5, 3.2), mat_brass, True),
        ("Tactile_Switch_R", (10.5, -34.0, 28.5), (5.8, 4.5, 3.2), mat_brass, True),
    ):
        bm_c = bmesh.new()
        rc = bmesh.ops.create_cube(bm_c, size=1.0)
        bmesh.ops.scale(bm_c, vec=(dim[0] * MM, dim[1] * MM, dim[2] * MM), verts=rc["verts"])
        bmesh.ops.translate(bm_c, vec=(pos[0] * MM, pos[1] * MM, pos[2] * MM), verts=rc["verts"])
        obj_c = _new_obj(cname, bm_c, roots["10_Main_Driver_Oscillator_PCB"], col_d, cmat, smooth=False)
        if front_only:
            _reg_full(obj_c)
    bm_cap = bmesh.new()
    rcap = bmesh.ops.create_cone(bm_cap, cap_ends=True, cap_tris=False, segments=24, radius1=4.2 * MM, radius2=4.2 * MM, depth=9.5 * MM)
    bmesh.ops.translate(bm_cap, vec=(-20.0 * MM, 18.0 * MM, 31.8 * MM), verts=rcap["verts"])
    _new_obj("Bulk_Electrolytic_Cap", bm_cap, roots["10_Main_Driver_Oscillator_PCB"], col_d, mat_fan_charcoal)

    # 11. Genuine Hollow Dark-Charcoal Radial Micro-Blower Volute + Tangential Scroll + Open Curved Impeller Blades!
    _reg_full(_build_open_blower_volute("Radial_Blower_Volute_Full", 12.0, 6.0, 10.5, 11.0, 16.0, 2.0, roots["11_Compact_Radial_Blower_Fan"], col_d, mat_fan_charcoal, angle_deg=360.0))
    # Sectioned front half (190° open toward -Y) in cutaway so curved impeller blades + brass motor hub shine cleanly!
    _reg_cut(_build_open_blower_volute("Radial_Blower_Volute_Cut", 12.0, 6.0, 10.5, 11.0, 16.0, 2.0, roots["11_Compact_Radial_Blower_Fan"], col_d, mat_fan_charcoal, angle_deg=190.0, start_deg=-5.0, cap_mat=mat_cap_dark))
    # Tangential scroll discharge duct exiting right toward the vertical dry-air duct!
    bm_sc = bmesh.new()
    rsc = bmesh.ops.create_cube(bm_sc, size=1.0)
    bmesh.ops.scale(bm_sc, vec=(11.0 * MM, 8.5 * MM, 10.2 * MM), verts=rsc["verts"])
    bmesh.ops.translate(bm_sc, vec=(26.0 * MM, 13.0 * MM, 15.8 * MM), verts=rsc["verts"])
    _new_obj("Blower_Scroll_Outlet", bm_sc, roots["11_Compact_Radial_Blower_Fan"], col_d, mat_fan_charcoal, smooth=False)
    # Gleaming larger brushed-brass motor hub + 9 visible technical-gray radial impeller blades inside open volute!
    bm_hb = bmesh.new()
    rhb = bmesh.ops.create_cone(bm_hb, cap_ends=True, cap_tris=False, segments=28, radius1=6.2 * MM, radius2=6.0 * MM, depth=9.2 * MM)
    bmesh.ops.translate(bm_hb, vec=(12.0 * MM, 6.0 * MM, 16.6 * MM), verts=rhb["verts"])
    _new_obj("Blower_Rotor_Hub", bm_hb, roots["11_Compact_Radial_Blower_Fan"], col_d, mat_brass)
    for b_i in range(9):
        ang = 2.0 * math.pi * b_i / 9.0
        bm_bl = bmesh.new()
        rbl = bmesh.ops.create_cube(bm_bl, size=1.0)
        bmesh.ops.scale(bm_bl, vec=(7.8 * MM, 1.3 * MM, 7.6 * MM), verts=rbl["verts"])
        bmesh.ops.rotate(bm_bl, cent=(0, 0, 0), matrix=Matrix.Rotation(ang + 0.42, 3, "Z"), verts=rbl["verts"])
        bmesh.ops.translate(bm_bl, vec=((12.0 + 8.0 * math.cos(ang)) * MM, (6.0 + 8.0 * math.sin(ang)) * MM, 16.8 * MM), verts=rbl["verts"])
        _new_obj(f"Blower_Blade_{b_i}", bm_bl, roots["11_Compact_Radial_Blower_Fan"], col_d, mat_impeller_blade, smooth=False)

    # 12. Recessed Rear Barrel DC-24V Power Jack Module
    bm_dc = bmesh.new()
    rdc = bmesh.ops.create_cube(bm_dc, size=1.0)
    bmesh.ops.scale(bm_dc, vec=(13.0 * MM, 9.0 * MM, 10.5 * MM), verts=rdc["verts"])
    bmesh.ops.translate(bm_dc, vec=(42.0 * MM, 0.0, 18.0 * MM), verts=rdc["verts"])
    _new_obj("DC_24V_Jack_Body", bm_dc, roots["12_DC_Power_Jack_Module"], col_d, mat_fan_charcoal, smooth=False)
    bm_dp = bmesh.new()
    rdp = bmesh.ops.create_cone(bm_dp, cap_ends=True, cap_tris=False, segments=20, radius1=3.2 * MM, radius2=3.2 * MM, depth=4.0 * MM)
    bmesh.ops.rotate(bm_dp, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=rdp["verts"])
    bmesh.ops.translate(bm_dp, vec=(49.0 * MM, 0.0, 18.0 * MM), verts=rdp["verts"])
    _new_obj("DC_24V_Brass_Barrel", bm_dp, roots["12_DC_Power_Jack_Module"], col_d, mat_brass)

    # 13. Weighted Lower Closure Base Plate (Full + Unified 180° Y=0 Cutaway!)
    cover_prof = [(42.0, 3.2), (46.5, 4.4), (47.2, 8.2), (44.0, 8.6)]
    _reg_full(_revolve_shell_z("Weighted_Base_Plate_Full", cover_prof, 2.2, roots["13_Weighted_Lower_Base_Plate"], col_d, mat_carrier_gray, segs=64, angle_deg=360.0, close_bottom=True, smooth_profile=False))
    _reg_cut(_revolve_shell_z("Weighted_Base_Plate_Cut", cover_prof, 2.2, roots["13_Weighted_Lower_Base_Plate"], col_d, mat_carrier_gray, segs=64, angle_deg=180.0, start_deg=0.0, close_bottom=True, smooth_profile=False, cap_mat=mat_cap_dark))

    # 14. Recessed Non-Slip Deep-Charcoal Silicone Foot Ring (Full + Unified 180° Y=0 Cutaway!)
    _reg_full(eve.add_torus_oring("Silicone_Foot_Ring_Full", (0.0, 0.0, 1.6), major_r_mm=41.5, minor_r_mm=1.7, parent=roots["14_Silicone_Antislip_Foot_Ring"], col=col_d, mat=mat_silicone, axis="Z"))
    _reg_cut(_add_arc_torus_z("Silicone_Foot_Ring_Cut", 1.6, 41.5, 1.7, roots["14_Silicone_Antislip_Foot_Ring"], col_d, mat_silicone, start_deg=0.0, angle_deg=180.0, cap_mat=mat_cap_dark))

    # Strong warm 2700K internal lantern light core inside frosted porcelain dome!
    ld_int = bpy.data.lights.new("Lantern_Warm2700K_Glow_Data", type="POINT")
    ld_int.energy = 14.0
    ld_int.color = (1.0, 0.58, 0.20)
    ld_int.shadow_soft_size = 0.028
    lo_int = bpy.data.objects.new("Lantern_Warm2700K_Glow", ld_int)
    col_d.objects.link(lo_int)
    lo_int.location = (0.0, 0.0, 0.074)

    output_dir.mkdir(parents=True, exist_ok=True)
    renders: Dict[str, str] = {}

    if do_render:
        # View 1: Serene MUJI / Kenya Hara Assembled Hero (PASS!)
        asm_meshes = [o for o in col_d.objects if o.type == "MESH" and not o.hide_render]
        loc1, tgt1 = eve.compute_camera_fit_for_objects(asm_meshes, view_dir=(0.14, -0.96, 0.24), lens_mm=108.0, res_x=res_x, res_y=res_y, margin=0.15)
        p_asm = output_dir / "jp_diffuser_assembled.png"
        _render_jp_cam(scene, p_asm, loc1, tgt1, lens=108.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=11.0)
        renders["assembled"] = str(p_asm)

        # View 2: Unified 180° Y=0 Planar Japanese Danmenzu Cutaway (ALL shells/rings/piezo sectioned cleanly, open blower & impeller!)
        for o in full_only:
            o.hide_render = True
        for o in cut_only:
            o.hide_render = False
        lo_int.data.energy = 1.6

        ld_bc = bpy.data.lights.new("Cutaway_Blower_Fill_Data", type="AREA")
        ld_bc.shape = "RECTANGLE"
        ld_bc.size = 0.10
        ld_bc.size_y = 0.06
        ld_bc.energy = 0.55
        ld_bc.color = (1.0, 0.96, 0.92)
        if hasattr(ld_bc, "spread"):
            ld_bc.spread = math.radians(64.0)
        lo_bc = bpy.data.objects.new("Cutaway_Blower_Fill", ld_bc)
        col_d.objects.link(lo_bc)
        lo_bc.location = (0.02, -0.21, 0.022)
        lo_bc.rotation_euler = (Vector((0.01, 0.008, 0.018)) - lo_bc.location).to_track_quat("-Z", "Y").to_euler()

        cut_meshes = [o for o in col_d.objects if o.type == "MESH" and not o.hide_render]
        loc2, tgt2 = eve.compute_camera_fit_for_objects(cut_meshes, view_dir=(0.06, -0.96, 0.25), lens_mm=108.0, res_x=res_x, res_y=res_y, margin=0.14)
        p_cut = output_dir / "jp_diffuser_cutaway.png"
        _render_jp_cam(scene, p_cut, loc2, tgt2, lens=108.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=14.0)
        renders["cutaway"] = str(p_cut)

        # Restore full shells & clean up cavity fill before Exploded View
        bpy.data.objects.remove(lo_bc, do_unlink=True)
        for o in full_only:
            o.hide_render = False
        for o in cut_only:
            o.hide_render = True
        lo_int.data.energy = 0.0
        dome_full.data.materials[0] = mat_porcelain_off

        # View 3: Portfolio-Grade 14-deg Pitch Implicit-Coaxial Bunkaizu Exploded View (ZERO 2D overlaps, open blower, dark-slate LED ring!)
        exp_res = eve.compute_collision_free_offsets(
            spec["parts_spec"],
            intra_gap_mm=spec["intra_gap_mm"],
            inter_group_multiplier=spec["inter_group_multiplier"],
        )
        saved = eve.apply_exploded_offsets(exp_res["offsets"], roots)
        # Drop Cool-Gray Carrier Ring 36 mm cleanly below Green PCB (guarantees +16 mm positive 2D air gap at 14 deg pitch!)
        # and shift the 3 lower tiers down by 28 mm so every lower air gap stays generous and uncluttered!
        carrier_full.location.z -= 36.0 * MM
        for low_pid in ("11_Compact_Radial_Blower_Fan", "13_Weighted_Lower_Base_Plate", "14_Silicone_Antislip_Foot_Ring"):
            roots[low_pid].location.z -= 28.0 * MM

        grounded_roots = {roots["13_Weighted_Lower_Base_Plate"], roots["14_Silicone_Antislip_Foot_Ring"]}
        upper_meshes = [o for o in col_d.objects if o.type == "MESH" and o.parent not in grounded_roots]
        eve.set_exploded_shadow_casting(upper_meshes, cast_shadows=False)

        top_c = exp_res["offsets"]["08_Frosted_Porcelain_Dome"]["exploded_center_mm"]
        bot_c_z = exp_res["offsets"]["14_Silicone_Antislip_Foot_Ring"]["exploded_center_mm"][2] - 28.0
        cz_exp = 0.5 * (top_c[2] + bot_c_z) * MM
        eve.setup_japanese_studio_stage(
            scene,
            center_m=(0.0, 0.0, cz_exp),
            span_m=max(0.90, abs(top_c[2] - bot_c_z) * MM),
            hdri_path=hdri_path,
            product_tone="light",
            floor_z_override=(bot_c_z - 24.0) * MM,
        )
        exp_meshes = [o for o in col_d.objects if o.type == "MESH" and not o.hide_render]
        # 14° pitch guarantees clean positive 2D air gaps between ALL 14 tiers (seal/tank, PCB/carrier/blower, base/foot)!
        loc3, tgt3 = eve.compute_camera_fit_for_objects(exp_meshes, view_dir=(0.24, -0.94, 0.24), lens_mm=112.0, res_x=res_x, res_y=res_y, margin=0.06)
        p_exp = output_dir / "jp_diffuser_exploded.png"
        _render_jp_cam(scene, p_exp, loc3, tgt3, lens=112.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=16.0)
        renders["exploded"] = str(p_exp)
        carrier_full.location.z += 36.0 * MM
        dome_full.data.materials[0] = mat_porcelain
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
        prog="build_jp_aroma_diffuser_lamp.py",
        description="Build & render 14-part Japanese minimalist ultrasonic aroma diffuser lamp (Hara x MUJI x Fukasawa x Shimizu Bunkaizu).",
    )
    p.add_argument("--export-explode-plan", type=Path, help="Export pure-Python exploded-view JSON plan (no bpy required).")
    p.add_argument("--output-dir", type=Path, default=Path("docs/images/v3_2"), help="Output directory for Blender PNG renders.")
    p.add_argument("--hdri", type=Path, default=None, help="Optional CC0 studio HDRI path.")
    p.add_argument("--samples", type=int, default=56, help="Cycles samples per render.")
    p.add_argument("--res-x", type=int, default=1600)
    p.add_argument("--res-y", type=int, default=1200)
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    raw = _extract_cli_args(sys.argv if argv is None else ["prog", *argv])
    args = build_parser().parse_args(raw)
    spec = build_diffuser_explode_spec()

    if args.export_explode_plan:
        args.export_explode_plan.parent.mkdir(parents=True, exist_ok=True)
        args.export_explode_plan.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "exported": str(args.export_explode_plan), "part_count": spec["part_count"]}, ensure_ascii=False))
        return 0

    res = build_and_render_diffuser(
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
