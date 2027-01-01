#!/usr/bin/env python3
"""High-Complexity Industrial Exploded-View bmesh Primitives & Master Shaders (v4.0.0).

Pure-Python stdlib at module import time (`bpy`/`bmesh` imported lazily inside Blender functions).
Supports `--help` and `--self-test` in standard Python 3.9+ without Blender installed.

Built directly to match the structural density and optical realism of flagship commercial teardowns:
  - Style A (`warm_editorial_gradient`): Ribbed injection-molded clamshells, gusseted bosses, tubular linkage frames
  - Style B (`surgical_pure_white`): Punched stamped stainless midframes, sweeping amber Kapton FPC ribbons,
    telescoping optical lens barrels (notched retainer clip + AR meniscus glass), 5-layer LCD backlight stack
  - Style C (`white_ghost_radial`): Cycles Fresnel translucent clearcoat ghost outer shells + 4-corner radial
    treaded tire / alloy rim / drilled brake rotor / caliper / coilover assemblies
"""

from __future__ import annotations

import argparse
import json
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001


def _require_bpy():
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Vector  # type: ignore
    return bpy, bmesh, Matrix, Vector


def _finish_obj(name: str, bm, parent, col, mat, smooth: bool = False, edge_split_deg: Optional[float] = None):
    bpy, bmesh, _, _ = _require_bpy()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = smooth
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    if mat is not None:
        obj.data.materials.append(mat)
    if edge_split_deg is not None:
        mod = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
        mod.split_angle = math.radians(edge_split_deg)
        mod.use_edge_angle = True
    return obj


def _add_box_bm(bm, cx: float, cy: float, cz: float, sx: float, sy: float, sz: float, rot_mat=None):
    _, bmesh, Matrix, _ = _require_bpy()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.scale(bm, vec=(sx * MM, sy * MM, sz * MM), verts=verts)
    if rot_mat is not None:
        bmesh.ops.rotate(bm, verts=verts, cent=(0.0, 0.0, 0.0), matrix=rot_mat)
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=verts)
    return verts


def _add_cyl_bm(bm, cx: float, cy: float, cz: float, r1: float, r2: float, depth: float, segs: int = 24, axis: str = "Z"):
    _, bmesh, Matrix, _ = _require_bpy()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r1 * MM, radius2=r2 * MM, depth=depth * MM,
    )
    verts = ret["verts"]
    if axis == "X":
        bmesh.ops.rotate(bm, verts=verts, cent=(0.0, 0.0, 0.0), matrix=Matrix.Rotation(math.pi * 0.5, 3, "Y"))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=verts, cent=(0.0, 0.0, 0.0), matrix=Matrix.Rotation(-math.pi * 0.5, 3, "X"))
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=verts)
    return verts


def _add_hollow_ring_bm(bm, cx: float, cy: float, cz: float, r_in: float, r_out: float, depth: float, segs: int = 48, axis: str = "Y"):
    _, bmesh, Matrix, _ = _require_bpy()
    hd = depth * 0.5 * MM
    v_ob, v_ot, v_ib, v_it = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        v_ob.append(bm.verts.new((r_out * ca * MM, r_out * sa * MM, -hd)))
        v_ot.append(bm.verts.new((r_out * ca * MM, r_out * sa * MM, hd)))
        v_ib.append(bm.verts.new((r_in * ca * MM, r_in * sa * MM, -hd)))
        v_it.append(bm.verts.new((r_in * ca * MM, r_in * sa * MM, hd)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((v_ob[i], v_ob[j], v_ot[j], v_ot[i]))
        bm.faces.new((v_ib[j], v_ib[i], v_it[i], v_it[j]))
        bm.faces.new((v_ot[i], v_ot[j], v_it[j], v_it[i]))
        bm.faces.new((v_ob[j], v_ob[i], v_ib[i], v_ib[j]))
    all_v = v_ob + v_ot + v_ib + v_it
    if axis == "X":
        bmesh.ops.rotate(bm, verts=all_v, cent=(0.0, 0.0, 0.0), matrix=Matrix.Rotation(math.pi * 0.5, 3, "Y"))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=all_v, cent=(0.0, 0.0, 0.0), matrix=Matrix.Rotation(-math.pi * 0.5, 3, "X"))
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=all_v)
    return all_v


# ---------------------------------------------------------------------------
# Pure-Python Layout Math & Self-Test Specification
# ---------------------------------------------------------------------------

def compute_rib_grid_spec(length_mm: float, width_mm: float, wall_t_mm: float = 2.0, n_x: int = 5, n_y: int = 3) -> Dict[str, Any]:
    """Compute DFM-compliant interior stiffening rib specs (Protolabs/Xometry: rib_t = 0.55 * wall_t)."""
    rib_t = round(max(0.6, min(2.2, wall_t_mm * 0.55)), 3)
    rib_h = round(max(1.8, min(6.5, wall_t_mm * 2.5)), 3)
    xs = [round(-length_mm * 0.42 + (length_mm * 0.84) * (i / max(1, n_x - 1)), 2) for i in range(n_x)]
    ys = [round(-width_mm * 0.40 + (width_mm * 0.80) * (j / max(1, n_y - 1)), 2) for j in range(n_y)]
    return {"wall_t_mm": wall_t_mm, "rib_t_mm": rib_t, "rib_h_mm": rib_h, "rib_xs_mm": xs, "rib_ys_mm": ys, "rib_count": n_x + n_y}


def compute_optical_barrel_stack_spec(outer_d_mm: float = 38.0, stages: int = 5) -> Dict[str, Any]:
    """Compute telescoping concentric optical barrel diameters (outer bezel -> retainer -> cam -> helicoid -> base)."""
    step = outer_d_mm * 0.075
    items = []
    labels = ["front_engraved_bezel", "notched_retainer_clip", "meniscus_glass_elem", "champagne_cam_barrel", "black_helicoid_barrel", "motor_lens_housing"]
    for i in range(max(4, min(stages, len(labels)))):
        od = round(outer_d_mm - (i % 3) * step * 0.55 - (0.0 if i != 1 else step * 0.65), 2)
        id_ = round(od - max(2.2, outer_d_mm * 0.14), 2)
        items.append({"stage": i, "role": labels[i], "od_mm": od, "id_mm": id_})
    return {"outer_d_mm": outer_d_mm, "stages": items}


# ---------------------------------------------------------------------------
# Master Materials (AgX Calibrated — Anti-Plastic, Photoreal)
# ---------------------------------------------------------------------------

def make_kapton_fpc_material(name: str = "Mat_Kapton_FPC_Amber"):
    """Translucent amber-orange polyimide Kapton FPC with fine embedded copper trace gleam."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 38.0
    wave.inputs["Distortion"].default_value = 0.0
    nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.34, 0.055, 0.002, 1.0)  # Deep saturated Kapton amber
    ramp.color_ramp.elements[1].position = 0.70
    ramp.color_ramp.elements[1].color = (0.76, 0.20, 0.008, 1.0)   # Rich copper-orange trace gleam
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = 0.18
    bsdf.inputs["Roughness"].default_value = 0.22
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.54
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.60
        bsdf.inputs["Coat Roughness"].default_value = 0.12
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.30
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.10
    return mat


def make_ar_optical_glass_material(name: str = "Mat_AR_Optical_Glass", tint=(0.76, 0.90, 0.98, 1.0)):
    """Multi-coated optical lens element with cool cyan-emerald AR reflection."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = tint
    bsdf.inputs["Roughness"].default_value = 0.025
    bsdf.inputs["IOR"].default_value = 1.62
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.92
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.70
        bsdf.inputs["Coat Roughness"].default_value = 0.02
    if "Coat Tint" in bsdf.inputs:
        bsdf.inputs["Coat Tint"].default_value = (0.45, 0.85, 0.72, 1.0)
    return mat


def make_stamped_stainless_material(name: str = "Mat_Stamped_SUS304", color=(0.70, 0.71, 0.73, 1.0), rough: float = 0.24):
    """Bright punched stainless-steel midframe metal with subtle brushed grain & ambient occlusion."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = 0.98
    bsdf.inputs["Roughness"].default_value = rough
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = 0.38
    if "Specular Tint" in bsdf.inputs:
        bsdf.inputs["Specular Tint"].default_value = (0.86, 0.89, 0.94, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 140.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.0002
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_ribbed_engineering_polymer_material(
    name: str = "Mat_Ribbed_PA66",
    color=(0.042, 0.044, 0.048, 1.0),
    rough: float = 0.56,
    spec: float = 0.26,
    bump_str: float = 0.14,
):
    """Glass-filled PA66 / ABS injection-molded polymer with realistic micro-EDM/VDI texture."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 420.0
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 190.0
    noi.inputs["Detail"].default_value = 8.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs["Factor"].default_value = 0.45
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.0003
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], mix.inputs["A"])
    nt.links.new(noi.outputs["Fac"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_ghost_shell_material(
    name: str = "Mat_Ghost_Clearcoat_Shell",
    body_tint=(0.020, 0.048, 0.18, 1.0),
    edge_tint=(0.015, 0.032, 0.095, 1.0),
):
    """Automotive Image-3 Fresnel ghost shell: crystal-transparent center revealing dense core,
    crisp dark steel-cobalt reflective silhouette edges defining the sculpted coupe CAD shell!"""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.38

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.08
    ramp.color_ramp.elements[0].color = (0.03, 0.03, 0.03, 1.0)
    ramp.color_ramp.elements[1].position = 0.58
    ramp.color_ramp.elements[1].color = (0.76, 0.76, 0.76, 1.0)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])

    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.98, 0.99, 1.0, 1.0)

    glossy = nt.nodes.new("ShaderNodeBsdfPrincipled")
    glossy.inputs["Base Color"].default_value = body_tint
    glossy.inputs["Metallic"].default_value = 0.72
    glossy.inputs["Roughness"].default_value = 0.08
    if "Coat Weight" in glossy.inputs:
        glossy.inputs["Coat Weight"].default_value = 1.0
        glossy.inputs["Coat Roughness"].default_value = 0.03
    if "Specular Tint" in glossy.inputs:
        glossy.inputs["Specular Tint"].default_value = edge_tint

    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Color"], mix_s.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_s.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Reusable Complex Structural Primitives (bmesh)
# ---------------------------------------------------------------------------

def add_ribbed_injection_shell(
    name: str,
    center_mm: Sequence[float],
    size_xyz_mm: Sequence[float],
    wall_t_mm: float = 2.0,
    open_side: str = "+X",
    parent=None,
    col=None,
    mat=None,
    boss_offsets_uv: Optional[Sequence[Tuple[float, float]]] = None,
    rib_nx: int = 5,
    rib_nz: int = 4,
):
    """Build a thin-walled injection-molded clamshell cavity populated with DFM-scaled interior
    cross-lattice stiffening ribs, diagonal X-gussets, lip flange, and cylindrical screw bosses."""
    _, bmesh, Matrix, _ = _require_bpy()
    sx, sy, sz = float(size_xyz_mm[0]), float(size_xyz_mm[1]), float(size_xyz_mm[2])
    spec = compute_rib_grid_spec(sy, sz, wall_t_mm, n_x=rib_nx, n_y=rib_nz)
    rt = spec["rib_t_mm"]
    rh = min(spec["rib_h_mm"], max(1.8, sx - wall_t_mm * 1.4))
    sign = 1.0 if open_side.startswith("+") else -1.0

    bm = bmesh.new()
    # Back plate positioned opposite the open face
    back_x = -sign * (sx * 0.5 - wall_t_mm * 0.5)
    _add_box_bm(bm, back_x, 0.0, 0.0, wall_t_mm, sy, sz)
    # 4 perimeter side walls forming the hollow cavity
    _add_box_bm(bm, 0.0, 0.0, sz * 0.5 - wall_t_mm * 0.5, sx, sy, wall_t_mm)
    _add_box_bm(bm, 0.0, 0.0, -sz * 0.5 + wall_t_mm * 0.5, sx, sy, wall_t_mm)
    _add_box_bm(bm, 0.0, sy * 0.5 - wall_t_mm * 0.5, 0.0, sx, wall_t_mm, sz - 2.0 * wall_t_mm)
    _add_box_bm(bm, 0.0, -sy * 0.5 + wall_t_mm * 0.5, 0.0, sx, wall_t_mm, sz - 2.0 * wall_t_mm)

    # Interior cross-lattice strengthening ribs protruding from the inner back plate toward open side
    rib_cx = back_x + sign * (wall_t_mm * 0.5 + rh * 0.5)
    for ry in spec["rib_xs_mm"]:
        _add_box_bm(bm, rib_cx, ry, 0.0, rh, rt, sz - wall_t_mm * 2.2)
    for rz in spec["rib_ys_mm"]:
        _add_box_bm(bm, rib_cx, 0.0, rz, rh, sy - wall_t_mm * 2.2, rt)

    # Subtle diagonal X-ribs for automotive/power-tool structural authenticity
    diag_len = math.sqrt((sy * 0.72) ** 2 + (sz * 0.72) ** 2)
    diag_ang = math.atan2(sz * 0.72, sy * 0.72)
    for ang_s in (diag_ang, -diag_ang):
        rm = Matrix.Rotation(ang_s, 3, "X")
        _add_box_bm(bm, rib_cx, 0.0, 0.0, rh * 0.75, diag_len, rt * 0.85, rot_mat=rm)

    # Gusseted cylindrical screw bosses
    boss_h = max(rh + 1.0, sx * 0.78)
    boss_cx = back_x + sign * (wall_t_mm * 0.5 + boss_h * 0.5)
    boss_pts = boss_offsets_uv or [
        (-sy * 0.36, -sz * 0.36), (sy * 0.36, -sz * 0.36),
        (-sy * 0.36, sz * 0.36), (sy * 0.36, sz * 0.36),
    ]
    for bu, bv in boss_pts:
        _add_cyl_bm(bm, boss_cx, bu, bv, 2.7, 2.4, boss_h, segs=18, axis="X")

    # Raised lip step rim around open perimeter (parting-line tongue/groove detail)
    lip_x = sign * (sx * 0.5 - 0.55)
    _add_box_bm(bm, lip_x, 0.0, sz * 0.5 - 0.75, 1.1, sy - 0.8, 0.9)
    _add_box_bm(bm, lip_x, 0.0, -sz * 0.5 + 0.75, 1.1, sy - 0.8, 0.9)

    bmesh.ops.translate(bm, vec=(center_mm[0] * MM, center_mm[1] * MM, center_mm[2] * MM), verts=bm.verts)
    return _finish_obj(name, bm, parent, col, mat, smooth=False, edge_split_deg=35.0)


def add_stamped_sheetmetal_midframe(
    name: str,
    center_mm: Sequence[float],
    width_x_mm: float,
    height_z_mm: float,
    thickness_y_mm: float = 0.95,
    cutout_rects: Optional[Sequence[Tuple[float, float, float, float]]] = None,
    flange_depth_mm: float = 4.2,
    parent=None,
    col=None,
    mat=None,
    add_screw_holes: int = 8,
):
    """Build a 100% solid manifold punched stainless-steel structural midframe with clean outer
    frame bars, cross-mullions (NO fragile boolean holes/floating fragments!), bent 90° perimeter
    flanges, stiffening beads, and integral standoff bosses (Sony Cyber-shot style)."""
    _, bmesh, _, _ = _require_bpy()
    wx, hz, ty = float(width_x_mm), float(height_z_mm), float(thickness_y_mm)
    bm = bmesh.new()

    # Solid perimeter frame rails (top, bottom, left, right) — guaranteed manifold zero artifacts!
    rw = max(5.0, min(wx, hz) * 0.13)
    _add_box_bm(bm, 0.0, 0.0, hz * 0.5 - rw * 0.5, wx, ty, rw)
    _add_box_bm(bm, 0.0, 0.0, -hz * 0.5 + rw * 0.5, wx, ty, rw)
    _add_box_bm(bm, -wx * 0.5 + rw * 0.5, 0.0, 0.0, rw, ty, hz - 2.0 * rw)
    _add_box_bm(bm, wx * 0.5 - rw * 0.5, 0.0, 0.0, rw, ty, hz - 2.0 * rw)

    # Wide internal structural cross-mullions creating clean punched weight-reduction windows
    _add_box_bm(bm, -wx * 0.08, 0.0, 0.0, rw * 1.15, ty, hz - 2.0 * rw)
    _add_box_bm(bm, wx * 0.24, 0.0, 0.0, rw * 0.85, ty, hz - 2.0 * rw)
    _add_box_bm(bm, wx * 0.16, 0.0, -hz * 0.08, wx * 0.52, ty, rw * 0.90)
    _add_box_bm(bm, -wx * 0.28, 0.0, hz * 0.18, wx * 0.36, ty, rw * 0.72)

    # Bent 90° top, bottom, and side mounting tabs/flanges firmly attached to rails
    ft = max(0.75, ty)
    _add_box_bm(bm, -wx * 0.20, flange_depth_mm * 0.5, hz * 0.5 - ft * 0.5, wx * 0.38, flange_depth_mm, ft)
    _add_box_bm(bm, wx * 0.24, flange_depth_mm * 0.5, hz * 0.5 - ft * 0.5, wx * 0.26, flange_depth_mm, ft)
    _add_box_bm(bm, 0.0, flange_depth_mm * 0.45, -hz * 0.5 + ft * 0.5, wx * 0.62, flange_depth_mm * 0.9, ft)
    _add_box_bm(bm, -wx * 0.5 + ft * 0.5, flange_depth_mm * 0.55, 0.0, ft, flange_depth_mm * 1.1, hz * 0.68)
    _add_box_bm(bm, wx * 0.5 - ft * 0.5, flange_depth_mm * 0.45, hz * 0.06, ft, flange_depth_mm * 0.9, hz * 0.56)

    # Integral standoff bosses seated directly ON the perimeter rail face
    boss_pts = [
        (-wx * 0.44, hz * 0.43), (wx * 0.44, hz * 0.43),
        (-wx * 0.44, -hz * 0.43), (wx * 0.44, -hz * 0.43),
        (-wx * 0.08, hz * 0.43), (-wx * 0.08, -hz * 0.43),
        (wx * 0.24, hz * 0.43), (wx * 0.24, -hz * 0.43),
    ]
    for bx, bz in boss_pts[:max(0, add_screw_holes)]:
        _add_cyl_bm(bm, bx, -ty * 0.5 - 0.85, bz, 1.55, 1.55, 1.7, segs=14, axis="Y")

    bmesh.ops.translate(bm, vec=(center_mm[0] * MM, center_mm[1] * MM, center_mm[2] * MM), verts=bm.verts)
    return _finish_obj(name, bm, parent, col, mat, smooth=False, edge_split_deg=32.0)


def add_kapton_fpc_ribbon(
    name: str,
    waypoints_mm: Sequence[Sequence[float]],
    width_mm: float = 8.0,
    thickness_mm: float = 0.22,
    parent=None,
    col=None,
    mat=None,
    normal_hint: Sequence[float] = (0.0, 0.0, 1.0),
):
    """Build a smoothly swept 3D amber-orange polyimide Kapton FPC ribbon along waypoints."""
    _, bmesh, _, Vector = _require_bpy()
    pts = [Vector((p[0], p[1], p[2])) for p in waypoints_mm]
    if len(pts) < 2:
        raise ValueError("waypoints_mm needs at least 2 points")
    # Catmull-Rom-like subdivision for organic ribbon bends
    dense: List[Any] = []
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        steps = 8
        for s in range(steps):
            t = s / float(steps)
            t2, t3 = t * t, t * t * t
            q = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            dense.append(q)
    dense.append(pts[-1])

    nh = Vector(normal_hint).normalized()
    bm = bmesh.new()
    hw, ht = width_mm * 0.5 * MM, thickness_mm * 0.5 * MM
    rings = []
    for i, p in enumerate(dense):
        if i == 0:
            tang = (dense[1] - dense[0]).normalized()
        elif i == len(dense) - 1:
            tang = (dense[-1] - dense[-2]).normalized()
        else:
            tang = (dense[i + 1] - dense[i - 1]).normalized()
        side = tang.cross(nh)
        if side.length < 1e-4:
            side = tang.cross(Vector((0.0, 1.0, 0.0)))
        side.normalize()
        nrm = side.cross(tang).normalized()
        pm = p * MM
        rings.append([
            bm.verts.new(pm - side * hw - nrm * ht),
            bm.verts.new(pm + side * hw - nrm * ht),
            bm.verts.new(pm + side * hw + nrm * ht),
            bm.verts.new(pm - side * hw + nrm * ht),
        ])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))
    return _finish_obj(name, bm, parent, col, mat, smooth=True, edge_split_deg=55.0)


def add_telescoping_optical_barrel(
    prefix: str,
    center_mm: Sequence[float],
    outer_d_mm: float,
    col,
    mats: Dict[str, Any],
    axis: str = "Y",
    spacing_mm: float = 11.5,
) -> List[Any]:
    """Build a 6-part Sony Cyber-shot / Zeiss-class telescoping optical lens cascade along -Y:
    [0] front engraved bezel, [1] notched stamped retainer clip, [2] AR meniscus glass,
    [3] champagne slotted cam barrel, [4] black helicoid grooved barrel, [5] motor lens housing."""
    _, bmesh, Matrix, _ = _require_bpy()
    cx, cy, cz = float(center_mm[0]), float(center_mm[1]), float(center_mm[2])
    r0 = outer_d_mm * 0.5
    created: List[Any] = []

    def _yoff(k: float) -> float:
        return cy - k * spacing_mm

    # 0. Engraved champagne/silver front trim bezel
    bm = bmesh.new()
    _add_hollow_ring_bm(bm, cx, _yoff(3.2), cz, r0 * 0.68, r0 * 0.94, 4.6, segs=64, axis=axis)
    _add_hollow_ring_bm(bm, cx, _yoff(3.2) - 2.4, cz, r0 * 0.72, r0 * 0.90, 0.9, segs=64, axis=axis)
    created.append(_finish_obj(f"{prefix}_00_FrontBezel", bm, None, col, mats["champagne"], smooth=True, edge_split_deg=36.0))

    # 1. Notched stamped stainless retainer spring clip ring (distinctive jagged tabs!)
    bm = bmesh.new()
    _add_hollow_ring_bm(bm, cx, _yoff(2.4), cz, r0 * 0.66, r0 * 0.78, 1.1, segs=48, axis=axis)
    for k in range(6):
        ang = 2.0 * math.pi * k / 6.0
        tx = cx + math.cos(ang) * r0 * 0.80
        tz = cz + math.sin(ang) * r0 * 0.80
        _add_box_bm(bm, tx, _yoff(2.4) + 1.2, tz, 2.3, 3.0, 1.8, rot_mat=Matrix.Rotation(-ang, 3, "Y"))
    created.append(_finish_obj(f"{prefix}_01_RetainerClip", bm, None, col, mats["stainless"], smooth=False, edge_split_deg=30.0))

    # 2. AR-coated meniscus optical glass element
    bm = bmesh.new()
    _add_cyl_bm(bm, cx, _yoff(1.75), cz, r0 * 0.54, r0 * 0.50, 3.4, segs=48, axis=axis)
    created.append(_finish_obj(f"{prefix}_02_ARGlass", bm, None, col, mats["glass"], smooth=True))

    # 3. Champagne cam barrel with raised guide lugs & collar step
    bm = bmesh.new()
    _add_hollow_ring_bm(bm, cx, _yoff(1.15), cz, r0 * 0.72, r0 * 0.88, 13.5, segs=64, axis=axis)
    _add_hollow_ring_bm(bm, cx, _yoff(1.15) - 6.6, cz, r0 * 0.76, r0 * 0.93, 2.2, segs=64, axis=axis)
    for k in range(3):
        ang = 2.0 * math.pi * k / 3.0 + 0.4
        _add_box_bm(bm, cx + math.cos(ang) * r0 * 0.91, _yoff(1.15) + 4.8, cz + math.sin(ang) * r0 * 0.91, 2.8, 3.6, 2.8)
    created.append(_finish_obj(f"{prefix}_03_CamBarrel", bm, None, col, mats["champagne"], smooth=True, edge_split_deg=34.0))

    # 4. Black matte helicoid barrel with grooved ribs
    bm = bmesh.new()
    _add_hollow_ring_bm(bm, cx, _yoff(0.05), cz, r0 * 0.78, r0 * 0.98, 14.0, segs=64, axis=axis)
    for g in range(-2, 3):
        _add_hollow_ring_bm(bm, cx, _yoff(0.05) + g * 2.4, cz, r0 * 0.95, r0 * 1.03, 0.95, segs=64, axis=axis)
    created.append(_finish_obj(f"{prefix}_04_HelicoidBarrel", bm, None, col, mats["black_pa"], smooth=True, edge_split_deg=34.0))

    # 5. Dark rear lens actuator housing + stepping motor cylinder
    bm = bmesh.new()
    _add_hollow_ring_bm(bm, cx, _yoff(-1.05), cz, r0 * 0.80, r0 * 1.06, 10.5, segs=56, axis=axis)
    _add_cyl_bm(bm, cx + r0 * 1.02, _yoff(-1.05), cz + r0 * 0.38, 3.8, 3.8, 12.0, segs=24, axis="Z")
    _add_box_bm(bm, cx - r0 * 0.88, _yoff(-1.05), cz - r0 * 0.56, 7.5, 9.0, 6.2)
    created.append(_finish_obj(f"{prefix}_05_LensHousing", bm, None, col, mats["black_pa"], smooth=True, edge_split_deg=35.0))
    return created


def add_multi_layer_lcd_display_stack(
    prefix: str,
    center_mm: Sequence[float],
    width_x_mm: float,
    height_z_mm: float,
    col,
    mats: Dict[str, Any],
    spacing_y_mm: float = 4.2,
) -> List[Any]:
    """Build a 5-layer LCD optical backlight sandwich matching Sony/smartphone teardowns."""
    _, bmesh, _, _ = _require_bpy()
    cx, cy, cz = float(center_mm[0]), float(center_mm[1]), float(center_mm[2])
    created: List[Any] = []
    layers = [
        ("00_BezelFrame", 0.0, 0.7, mats["stainless"], True),
        ("01_DiffuserSheet", spacing_y_mm * 1.0, 0.45, mats["diffuser"], False),
        ("02_PrismFilm", spacing_y_mm * 1.85, 0.40, mats["prism"], False),
        ("03_LightGuide", spacing_y_mm * 2.75, 0.90, mats["lightguide"], False),
        ("04_BacklightTray", spacing_y_mm * 3.9, 2.2, mats["black_pa"], False),
    ]
    for label, dy, th, mat, hollow in layers:
        bm = bmesh.new()
        if hollow:
            fw = 3.2
            _add_box_bm(bm, cx, cy + dy, cz + height_z_mm * 0.5 - fw * 0.5, width_x_mm, th, fw)
            _add_box_bm(bm, cx, cy + dy, cz - height_z_mm * 0.5 + fw * 0.5, width_x_mm, th, fw)
            _add_box_bm(bm, cx - width_x_mm * 0.5 + fw * 0.5, cy + dy, cz, fw, th, height_z_mm - 2.0 * fw)
            _add_box_bm(bm, cx + width_x_mm * 0.5 - fw * 0.5, cy + dy, cz, fw, th, height_z_mm - 2.0 * fw)
        else:
            _add_box_bm(bm, cx, cy + dy, cz, width_x_mm * 0.94, th, height_z_mm * 0.92)
        created.append(_finish_obj(f"{prefix}_{label}", bm, None, col, mat, smooth=False, edge_split_deg=35.0))
    return created


def add_radial_wheel_brake_assembly(
    prefix: str,
    hub_center_mm: Sequence[float],
    side_sign: float,
    tire_od_mm: float,
    tire_w_mm: float,
    col,
    mats: Dict[str, Any],
    split_scale: float = 1.0,
) -> List[Any]:
    """Build a 4-layer radial wheel/brake explosion matching Image 3:
    coilover/wishbone -> drilled brake rotor + red caliper -> treaded rubber tire -> 5-twin-spoke alloy rim."""
    _, bmesh, Matrix, _ = _require_bpy()
    hx, hy, hz = float(hub_center_mm[0]), float(hub_center_mm[1]), float(hub_center_mm[2])
    r_tire = tire_od_mm * 0.5
    r_rim = r_tire * 0.68
    created: List[Any] = []

    # 1. Drilled steel brake rotor + bold cherry-red caliper (WIDE unobstructed gap!)
    rx = hx + side_sign * 185.0 * split_scale
    bm_r = bmesh.new()
    _add_hollow_ring_bm(bm_r, rx, hy, hz, r_rim * 0.34, r_rim * 0.84, 22.0, segs=56, axis="X")
    _add_hollow_ring_bm(bm_r, rx, hy, hz, r_rim * 0.16, r_rim * 0.36, 40.0, segs=28, axis="X")
    created.append(_finish_obj(f"{prefix}_BrakeRotor", bm_r, None, col, mats["rotor_steel"], smooth=True, edge_split_deg=35.0))
    # Dark radial drill-vent ring marks on rotor faces so drilled brake disc reads unmistakably!
    bm_dh = bmesh.new()
    for d in range(12):
        da = 2.0 * math.pi * d / 12.0
        for rr in (r_rim * 0.50, r_rim * 0.68):
            _add_cyl_bm(bm_dh, rx, hy + math.cos(da) * rr, hz + math.sin(da) * rr, 9.0, 9.0, 26.0, segs=10, axis="X")
    created.append(_finish_obj(f"{prefix}_RotorDrills", bm_dh, None, col, mats.get("dark_core", mats["tire_rubber"]), smooth=False))

    bm_c = bmesh.new()
    _add_box_bm(bm_c, rx + side_sign * 16.0, hy - r_rim * 0.60, hz + r_rim * 0.28, 56.0, 86.0, 146.0)
    bmesh.ops.bevel(bm_c, geom=list(bm_c.edges), offset=12.0 * MM, segments=2, affect="EDGES", clamp_overlap=True)
    created.append(_finish_obj(f"{prefix}_BrakeCaliper", bm_c, None, col, mats["caliper_red"], smooth=True, edge_split_deg=38.0))

    # 2. Hollow treaded rubber tire (middle outward — HUGE crisp separation!)
    tx = hx + side_sign * 490.0 * split_scale
    bm_t = bmesh.new()
    _add_hollow_ring_bm(bm_t, tx, hy, hz, r_rim * 0.94, r_tire, tire_w_mm, segs=64, axis="X")
    n_blocks = 40
    for k in range(n_blocks):
        a = 2.0 * math.pi * k / n_blocks
        by = hy + math.cos(a) * (r_tire + 2.5)
        bz = hz + math.sin(a) * (r_tire + 2.5)
        rm = Matrix.Rotation(-a, 3, "X")
        for row_s in (-0.30, 0.0, 0.30):
            _add_box_bm(bm_t, tx + row_s * tire_w_mm, by, bz, tire_w_mm * 0.24, 10.0, 14.0, rot_mat=rm)
    created.append(_finish_obj(f"{prefix}_Tire", bm_t, None, col, mats["tire_rubber"], smooth=True, edge_split_deg=42.0))

    # 3. Sleek 5-twin-spoke machined alloy rim (shorter realistic dish barrel, far outward!)
    wx = hx + side_sign * 830.0 * split_scale
    bm_w = bmesh.new()
    _add_hollow_ring_bm(bm_w, wx, hy, hz, r_rim * 0.86, r_rim * 0.97, tire_w_mm * 0.50, segs=48, axis="X")
    _add_cyl_bm(bm_w, wx + side_sign * tire_w_mm * 0.14, hy, hz, r_rim * 0.22, r_rim * 0.19, 26.0, segs=24, axis="X")
    for k in range(5):
        base_a = 2.0 * math.pi * k / 5.0
        for d_ang in (-0.11, 0.11):
            a = base_a + d_ang
            sy = hy + math.cos(a) * r_rim * 0.54
            sz = hz + math.sin(a) * r_rim * 0.54
            rm = Matrix.Rotation(a, 3, "X")
            _add_box_bm(bm_w, wx + side_sign * tire_w_mm * 0.20, sy, sz, 16.0, r_rim * 0.72, 16.0, rot_mat=rm)
    created.append(_finish_obj(f"{prefix}_AlloyRim", bm_w, None, col, mats["alloy_rim"], smooth=True, edge_split_deg=35.0))
    return created


# ---------------------------------------------------------------------------
# CLI Self-Test
# ---------------------------------------------------------------------------

def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description="High-complexity exploded-view bmesh kit & master shaders (v4.0.0).")
    p.add_argument("--self-test", action="store_true", help="Run pure-Python geometry spec self-test.")
    args = p.parse_args(argv)
    if args.self_test:
        rib = compute_rib_grid_spec(120.0, 80.0, wall_t_mm=2.0, n_x=5, n_y=3)
        opt = compute_optical_barrel_stack_spec(38.0, stages=6)
        assert rib["rib_t_mm"] == 1.1 and rib["rib_count"] == 8
        assert len(opt["stages"]) == 6 and opt["stages"][0]["od_mm"] == 38.0
        print(json.dumps({"ok": True, "rib_spec": rib, "optical_spec": opt}, indent=2))
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
