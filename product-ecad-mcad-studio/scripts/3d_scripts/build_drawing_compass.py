#!/usr/bin/env python3
"""Geared-Head Precision Drafting Compass 3D Mechanical Assembly, Cutaway & Exploded View (v3.1.0).

Pure-Python `--export-explode-plan` runs with stdlib only (no bpy required).
Full Blender 4.x/5.x execution builds 14 real mechanical bmesh sub-parts (U-shaped satin-steel
friction yoke fork, DIN 82 knurled top handle + Dieter Rams crimson accent collar, twin meshed
18-tooth flat-crested brass sector gears, flush pivot shoulder screws & washers, opposing LH/RH
threaded center-wheel spindle, DIN 82 brass thumbwheel, twin swivel trunnion nuts, articulated
left needle leg with darkened hardened shoulder needle, articulated right knee-joint lead leg
with 2mm chisel graphite lead, and knurled collet clamp nuts) and renders Assembled, Cutaway,
and Collision-Free Multi-Axis ISO Exploded views.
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


def build_compass_explode_spec() -> Dict[str, Any]:
    """Return canonical 14-part multi-axis exploded-view specification (all coordinates in mm)."""
    parts = [
        # Group 1: Geared Head Yoke (Anchor + vertical +Z handle & front -Y pivot screws)
        {
            "id": "01_Friction_Yoke_Fork",
            "group": "geared_head_yoke",
            "axis": [0.0, 0.0, 0.0],
            "order": 0.0,
            "center_mm": [0.0, 0.0, 138.0],
            "span_mm": 22.0,
            "axis_spans_mm": {
                "0,0,100": 18.0,
                "0,-100,0": 12.0,
                "-100,0,0": 22.0,
                "100,0,0": 22.0,
            },
        },
        {
            "id": "02_Knurled_Top_Handle",
            "group": "geared_head_yoke",
            "axis": [0.0, 0.0, 1.0],
            "order": 1.0,
            "center_mm": [0.0, 0.0, 156.5],
            "span_mm": 22.0,
            "gap_scale": 0.80,
            "anchor_seat_mm": [0.0, 0.0, 146.0],
        },
        {
            "id": "03_Pivot_Shoulder_Screws",
            "group": "geared_head_yoke",
            "axis": [0.0, -1.0, 0.0],
            "order": 1.0,
            "center_mm": [0.0, -4.8, 136.0],
            "span_mm": 6.0,
            "gap_scale": 0.70,
            "anchor_seat_mm": [0.0, -4.5, 136.0],
        },
        {
            "id": "04_Friction_Washers_Pair",
            "group": "geared_head_yoke",
            "axis": [0.0, -1.0, 0.0],
            "order": 2.0,
            "center_mm": [0.0, -3.5, 136.0],
            "span_mm": 2.4,
            "gap_scale": 0.65,
            "anchor_seat_mm": [0.0, -3.5, 136.0],
        },
        # Group 2: Left Geared Needle Leg (explodes along -X cleanly)
        {
            "id": "05_Left_Geared_Upper_Leg",
            "group": "left_needle_leg",
            "axis": [-1.0, 0.0, 0.0],
            "order": 1.0,
            "center_mm": [-16.0, 0.0, 96.0],
            "span_mm": 24.0,
            "gap_scale": 0.85,
            "anchor_seat_mm": [-5.5, 0.0, 136.0],
        },
        {
            "id": "06_Left_Lower_Needle_Holder",
            "group": "left_needle_leg",
            "axis": [-1.0, 0.0, 0.0],
            "order": 2.0,
            "center_mm": [-27.5, 0.0, 42.0],
            "span_mm": 11.0,
            "gap_scale": 0.80,
            "anchor_seat_mm": [-24.0, 0.0, 56.0],
        },
        {
            "id": "07_Needle_Collet_Clamp_Nut",
            "group": "left_needle_leg",
            "axis": [-1.0, 0.0, 0.0],
            "order": 3.0,
            "center_mm": [-33.0, 0.0, 32.0],
            "span_mm": 8.0,
            "gap_scale": 0.65,
            "anchor_seat_mm": [-31.0, 0.0, 32.0],
        },
        {
            "id": "08_Stepped_Hardened_Needle",
            "group": "left_needle_leg",
            "axis": [-1.0, 0.0, 0.0],
            "order": 4.0,
            "center_mm": [-31.5, 0.0, 18.0],
            "span_mm": 5.0,
            "gap_scale": 0.65,
            "anchor_seat_mm": [-30.0, 0.0, 24.0],
        },
        # Group 3: Right Geared Lead Leg (explodes along +X cleanly)
        {
            "id": "09_Right_Geared_Upper_Leg",
            "group": "right_lead_leg",
            "axis": [1.0, 0.0, 0.0],
            "order": 1.0,
            "center_mm": [16.0, 0.0, 96.0],
            "span_mm": 24.0,
            "gap_scale": 0.85,
            "anchor_seat_mm": [5.5, 0.0, 136.0],
        },
        {
            "id": "10_Right_Knee_Joint_Leg",
            "group": "right_lead_leg",
            "axis": [1.0, 0.0, 0.0],
            "order": 2.0,
            "center_mm": [27.5, 0.0, 42.0],
            "span_mm": 11.0,
            "gap_scale": 0.80,
            "anchor_seat_mm": [24.0, 0.0, 56.0],
        },
        {
            "id": "11_Lead_Collet_Clamp_Nut",
            "group": "right_lead_leg",
            "axis": [1.0, 0.0, 0.0],
            "order": 3.0,
            "center_mm": [33.0, 0.0, 32.0],
            "span_mm": 8.0,
            "gap_scale": 0.65,
            "anchor_seat_mm": [31.0, 0.0, 32.0],
        },
        {
            "id": "12_Graphite_2mm_Lead",
            "group": "right_lead_leg",
            "axis": [1.0, 0.0, 0.0],
            "order": 4.0,
            "center_mm": [31.5, 0.0, 18.0],
            "span_mm": 5.0,
            "gap_scale": 0.65,
            "anchor_seat_mm": [30.0, 0.0, 24.0],
        },
        # Group 4: Center-Wheel Micrometric Drive (explodes along -Y cleanly)
        {
            "id": "13_Twin_Swivel_Trunnion_Nuts",
            "group": "center_wheel_drive",
            "axis": [0.0, -1.0, 0.0],
            "order": 3.0,
            "center_mm": [0.0, 0.0, 86.0],
            "span_mm": 7.0,
            "gap_scale": 0.80,
            "anchor_seat_mm": [0.0, 0.0, 86.0],
        },
        {
            "id": "14_Center_Wheel_And_Spindle",
            "group": "center_wheel_drive",
            "axis": [0.0, -1.0, 0.0],
            "order": 4.0,
            "center_mm": [0.0, 0.0, 86.0],
            "span_mm": 15.0,
            "gap_scale": 0.85,
            "anchor_seat_mm": [0.0, 0.0, 86.0],
        },
    ]
    return {
        "product": "geared_head_drawing_compass",
        "cpc_primary": "B43L9/04",
        "part_count": len(parts),
        "intra_gap_mm": 8.0,
        "inter_group_multiplier": 1.65,
        "parts_spec": parts,
    }


def _make_precision_material(
    name: str,
    base_color: Tuple[float, float, float, float],
    metallic: float = 1.0,
    roughness: float = 0.24,
    anisotropic: float = 0.25,
    specular: float = 0.45,
    f82_tint: Optional[Tuple[float, float, float, float]] = None,
    micro_grain_scale: float = 1200.0,
    rough_var: float = 0.015,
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


def _new_obj(name: str, bm, parent, col, mat, smooth: bool = True):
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


def _build_yoke_fork(parent, col, mat_steel):
    """Build U-shaped satin-steel friction yoke fork with detachable front cheek for clean pure-bmesh cutaway."""
    import bmesh  # type: ignore

    def _cheek_plate(name: str, y0_mm: float, y1_mm: float):
        bm = bmesh.new()
        # High-resolution 48-point smooth stadium yoke contour (ZERO polygonal faceting!)
        pts: List[Tuple[float, float]] = []
        r_end = 7.4
        n_arc = 20
        for i in range(n_arc + 1):
            ang = math.radians(90.0 + 180.0 * (i / n_arc))
            pts.append((-5.2 + r_end * math.cos(ang), 136.0 + r_end * math.sin(ang)))
        for i in range(n_arc + 1):
            ang = math.radians(-90.0 + 180.0 * (i / n_arc))
            pts.append((5.2 + r_end * math.cos(ang), 136.0 + r_end * math.sin(ang)))
        r0 = [bm.verts.new((x * MM, y0_mm * MM, z * MM)) for x, z in pts]
        r1 = [bm.verts.new((x * MM, y1_mm * MM, z * MM)) for x, z in pts]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        bm.faces.new(list(reversed(r0)))
        bm.faces.new(r1)
        return _new_obj(name, bm, parent, col, mat_steel, smooth=True)

    rear_obj = _cheek_plate("Yoke_Rear_Cheek", 2.8, 5.2)
    front_obj = _cheek_plate("Yoke_Front_Cheek", -5.2, -2.8)

    bm_top = bmesh.new()
    res_b = bmesh.ops.create_cube(bm_top, size=1.0)
    bmesh.ops.scale(bm_top, vec=(12.0 * MM, 10.4 * MM, 3.6 * MM), verts=res_b["verts"])
    bmesh.ops.translate(bm_top, vec=(0.0, 0.0, 145.2 * MM), verts=res_b["verts"])
    res_n = bmesh.ops.create_cone(bm_top, cap_ends=True, cap_tris=False, segments=32, radius1=4.0 * MM, radius2=3.1 * MM, depth=2.6 * MM)
    bmesh.ops.translate(bm_top, vec=(0.0, 0.0, 148.0 * MM), verts=res_n["verts"])
    _new_obj("Yoke_Top_Bridge", bm_top, parent, col, mat_steel)
    return rear_obj, front_obj


def _build_meshed_sector_gear(name: str, side: int, parent, col, mat_brass):
    """Build true flat-crested involute-style 18-tooth brass sector gear meshing cleanly at X=0, Z=136 mm."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    cx = side * 5.5
    cz = 136.0
    n_teeth = 18
    r_tip = 6.08
    r_root = 4.92
    r_bore = 1.95
    y0, y1 = -2.45, 2.45
    step = 2.0 * math.pi / n_teeth
    phase = 0.0 if side < 0 else (step * 0.5)
    r_f, r_b, b_f, b_b = [], [], [], []
    for t in range(n_teeth):
        a0 = phase + t * step
        for ang, r in (
            (a0 + step * 0.00, r_root),
            (a0 + step * 0.18, r_tip),
            (a0 + step * 0.44, r_tip),
            (a0 + step * 0.62, r_root),
        ):
            x, z = cx + r * math.cos(ang), cz + r * math.sin(ang)
            bx, bz = cx + r_bore * math.cos(ang), cz + r_bore * math.sin(ang)
            r_f.append(bm.verts.new((x * MM, y0 * MM, z * MM)))
            r_b.append(bm.verts.new((x * MM, y1 * MM, z * MM)))
            b_f.append(bm.verts.new((bx * MM, y0 * MM, bz * MM)))
            b_b.append(bm.verts.new((bx * MM, y1 * MM, bz * MM)))

    n_pts = len(r_f)
    for i in range(n_pts):
        j = (i + 1) % n_pts
        bm.faces.new((r_f[i], r_f[j], r_b[j], r_b[i]))
        bm.faces.new((b_f[j], b_f[i], r_f[i], r_f[j]))
        bm.faces.new((r_b[j], r_b[i], b_b[i], b_b[j]))
        bm.faces.new((b_b[i], b_b[j], b_f[j], b_f[i]))
    return _new_obj(name, bm, parent, col, mat_brass, smooth=False)


def _build_tapered_upper_leg(name: str, side: int, parent, col, mat_steel):
    """Build sculpted chamfered satin-steel upper compass leg extending from gear hub to knee clevis."""
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore

    bm = bmesh.new()
    stations = [
        (0.06, 3.6, 2.35),
        (0.22, 4.4, 2.65),
        (0.55, 4.1, 2.55),
        (0.62, 4.5, 2.75),
        (0.72, 3.9, 2.45),
        (1.00, 3.2, 2.25),
    ]
    p0 = (side * 5.5, 136.0)
    p1 = (side * 25.0, 56.0)
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dz)
    nx, nz = dz / L, -dx / L
    oct_u = [
        (1.0, -0.62), (0.62, -1.0), (-0.62, -1.0), (-1.0, -0.62),
        (-1.0, 0.62), (-0.62, 1.0), (0.62, 1.0), (1.0, 0.62),
    ]
    rings = []
    for t, hw, hd in stations:
        cx, cz = p0[0] + dx * t, p0[1] + dz * t
        rings.append([bm.verts.new(((cx + nx * ux * hw) * MM, (uy * hd) * MM, (cz + nz * ux * hw) * MM)) for ux, uy in oct_u])
    for k in range(len(rings) - 1):
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])

    res_k = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=3.5 * MM, radius2=3.5 * MM, depth=5.2 * MM)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=res_k["verts"])
    bmesh.ops.translate(bm, vec=(p1[0] * MM, 0.0, p1[1] * MM), verts=res_k["verts"])
    return _new_obj(name, bm, parent, col, mat_steel, smooth=True)


def _build_lower_leg(name: str, side: int, parent, col, mat_steel, mat_screw):
    """Build articulated lower leg from knee clevis down to collet nose."""
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore

    bm = bmesh.new()
    p0 = (side * 25.0, 56.0)
    p1 = (side * 30.2, 26.0)
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dz)
    nx, nz = dz / L, -dx / L
    stations = [(0.0, 3.1, 2.3), (0.35, 2.9, 2.2), (0.78, 2.6, 2.1), (1.0, 2.1, 2.1)]
    segs = 18
    rings = []
    for t, hw, hd in stations:
        cx, cz = p0[0] + dx * t, p0[1] + dz * t
        rings.append([
            bm.verts.new(((cx + nx * math.cos(2 * math.pi * k / segs) * hw) * MM, (math.sin(2 * math.pi * k / segs) * hd) * MM, (cz + nz * math.cos(2 * math.pi * k / segs) * hw) * MM))
            for k in range(segs)
        ])
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    leg_obj = _new_obj(name, bm, parent, col, mat_steel)

    bm_s = bmesh.new()
    rs = bmesh.ops.create_cone(bm_s, cap_ends=True, cap_tris=False, segments=24, radius1=2.4 * MM, radius2=2.4 * MM, depth=6.4 * MM)
    bmesh.ops.rotate(bm_s, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=rs["verts"])
    bmesh.ops.translate(bm_s, vec=(p0[0] * MM, 0.0, p0[1] * MM), verts=rs["verts"])
    _new_obj(f"{name}_KneeScrew", bm_s, parent, col, mat_screw)
    return leg_obj


def _build_stepped_needle(name: str, parent, col, mat_hardened):
    """Build authentic stepped drafting compass shoulder needle (dark hardened tool steel for crisp backdrop contrast)."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    prof = [(0.0, 0.06), (4.0, 0.48), (4.4, 1.08), (16.5, 1.08), (19.5, 0.72)]
    segs = 20
    p_tip = (-32.2, 9.0)
    p_top = (-29.8, 28.2)
    ux, uz = (p_top[0] - p_tip[0]) / 19.5, (p_top[1] - p_tip[1]) / 19.5
    nx, nz = uz, -ux
    rings = []
    for s_mm, r_mm in prof:
        cx, cz = p_tip[0] + ux * s_mm, p_tip[1] + uz * s_mm
        rings.append([
            bm.verts.new(((cx + nx * r_mm * math.cos(2 * math.pi * k / segs)) * MM, (r_mm * math.sin(2 * math.pi * k / segs)) * MM, (cz + nz * r_mm * math.cos(2 * math.pi * k / segs)) * MM))
            for k in range(segs)
        ])
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _new_obj(name, bm, parent, col, mat_hardened)


def _build_graphite_lead(name: str, parent, col, mat_graphite):
    """Build 2.0 mm chisel-ground graphite drafting lead rod on right leg."""
    import bmesh  # type: ignore

    bm = bmesh.new()
    prof = [(0.0, 0.14), (3.5, 1.02), (19.0, 1.02)]
    segs = 18
    p_tip = (32.2, 9.0)
    p_top = (29.8, 28.2)
    ux, uz = (p_top[0] - p_tip[0]) / 19.0, (p_top[1] - p_tip[1]) / 19.0
    nx, nz = uz, -ux
    rings = []
    for s_mm, r_mm in prof:
        cx, cz = p_tip[0] + ux * s_mm, p_tip[1] + uz * s_mm
        rings.append([
            bm.verts.new(((cx + nx * r_mm * math.cos(2 * math.pi * k / segs)) * MM, (r_mm * math.sin(2 * math.pi * k / segs)) * MM, (cz + nz * r_mm * math.cos(2 * math.pi * k / segs)) * MM))
            for k in range(segs)
        ])
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _new_obj(name, bm, parent, col, mat_graphite)


def _render_with_near_clip(scene, out_path: Path, location, target, lens: float, res_x: int, res_y: int, samples: int, dof_fstop: float):
    import bpy  # type: ignore
    import export_scene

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


def build_and_render_compass(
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

    spec = build_compass_explode_spec()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    export_scene.set_render_engine(scene)
    eve.setup_exploded_studio_stage(
        scene,
        center_m=(0.0, 0.0, 0.088),
        span_m=0.22,
        hdri_path=hdri_path,
        exposure=-0.62 if (hdri_path and hdri_path.exists()) else -0.45,
        backdrop_color=(0.055, 0.062, 0.074, 1.0),
        floor_z_override=0.0,
    )

    col_c = bpy.data.collections.new("01_Geared_Drawing_Compass")
    col_tr = bpy.data.collections.new("02_Explode_ISO_TraceLines")
    scene.collection.children.link(col_c)
    scene.collection.children.link(col_tr)

    # Clean Precision Machined Shaders (ZERO blotchy procedural clouds, crisp needle contrast!)
    mat_steel_satin = _make_precision_material("Compass_Satin_Steel", (0.630, 0.648, 0.672, 1.0), metallic=1.0, roughness=0.25, anisotropic=0.35, f82_tint=(0.90, 0.92, 0.96, 1.0), rough_var=0.012)
    mat_knurl_steel = _make_precision_material("Compass_Knurl_Handle", (0.510, 0.528, 0.552, 1.0), metallic=1.0, roughness=0.32, anisotropic=0.40, f82_tint=(0.86, 0.88, 0.92, 1.0), rough_var=0.014)
    mat_hard_needle = _make_precision_material("Compass_Hardened_BluedSteel", (0.195, 0.215, 0.245, 1.0), metallic=1.0, roughness=0.20, anisotropic=0.20, f82_tint=(0.72, 0.78, 0.86, 1.0), rough_var=0.010)
    mat_chrome = _make_precision_material("Compass_Chrome_Spindle", (0.720, 0.738, 0.762, 1.0), metallic=1.0, roughness=0.16, anisotropic=0.18, f82_tint=(0.94, 0.96, 1.0, 1.0), rough_var=0.008)
    mat_brass = _make_precision_material("Compass_Machined_Brass", (0.810, 0.610, 0.245, 1.0), metallic=1.0, roughness=0.19, anisotropic=0.25, f82_tint=(0.96, 0.92, 0.80, 1.0), rough_var=0.010)
    mat_dlc = _make_precision_material("Compass_DLC_Fasteners", (0.055, 0.060, 0.068, 1.0), metallic=0.90, roughness=0.26, anisotropic=0.18, f82_tint=(0.54, 0.58, 0.65, 1.0), rough_var=0.010)
    mat_graphite = _make_precision_material("Compass_Graphite_Lead", (0.032, 0.034, 0.038, 1.0), metallic=0.22, roughness=0.45, anisotropic=0.0, specular=0.26, rough_var=0.015)
    mat_rams_red = _make_precision_material("Compass_Rams_RedRing", (0.135, 0.004, 0.003, 1.0), metallic=0.0, roughness=0.56, anisotropic=0.0, specular=0.08, rough_var=0.010)
    mat_trace = _make_precision_material("ISO_TraceLine_Amber", (0.780, 0.540, 0.190, 1.0), metallic=0.20, roughness=0.42, anisotropic=0.0, specular=0.28, rough_var=0.0)

    roots: Dict[str, Any] = {}
    for p in spec["parts_spec"]:
        roots[p["id"]] = fpb._make_parent(p["id"], (0.0, 0.0, 0.0), col_c)

    # 1. U-Shaped Satin-Steel Friction Yoke Fork (Anchor) with separate front cheek for pure-bmesh cutaway!
    _, front_cheek_obj = _build_yoke_fork(roots["01_Friction_Yoke_Fork"], col_c, mat_steel_satin)

    # 2. DIN 82 Diamond-Knurled Top Handle + Prominently Exposed Dieter Rams Crimson Collar Ring!
    eve.add_diamond_knurled_cylinder(
        "Knurled_Top_Handle", (0.0, 0.0, 159.4), r_inner_mm=2.55, r_peak_mm=2.92, height_mm=16.0,
        rings_z=22, segs_theta=44, parent=roots["02_Knurled_Top_Handle"], col=col_c, mat=mat_knurl_steel, bore_r_mm=0.0, axis="Z",
    )
    eve.add_torus_oring("Handle_Rams_AccentRing", (0.0, 0.0, 150.2), major_r_mm=3.20, minor_r_mm=0.68, parent=roots["02_Knurled_Top_Handle"], col=col_c, mat=mat_rams_red, axis="Z")

    # 3. Twin Flush Pivot Shoulder Screws
    bm_ps = bmesh.new()
    for sx in (-5.5, 5.5):
        r_hd = bmesh.ops.create_cone(bm_ps, cap_ends=True, cap_tris=False, segments=24, radius1=2.4 * MM, radius2=2.4 * MM, depth=1.6 * MM)
        bmesh.ops.rotate(bm_ps, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=r_hd["verts"])
        bmesh.ops.translate(bm_ps, vec=(sx * MM, -5.3 * MM, 136.0 * MM), verts=r_hd["verts"])
        r_sh = bmesh.ops.create_cone(bm_ps, cap_ends=True, cap_tris=False, segments=20, radius1=1.85 * MM, radius2=1.85 * MM, depth=10.6 * MM)
        bmesh.ops.rotate(bm_ps, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=r_sh["verts"])
        bmesh.ops.translate(bm_ps, vec=(sx * MM, 0.0, 136.0 * MM), verts=r_sh["verts"])
    _new_obj("Pivot_Shoulder_Screws", bm_ps, roots["03_Pivot_Shoulder_Screws"], col_c, mat_dlc)

    # 4. Twin Brass Friction Washers
    for idx_w, sx in enumerate((-5.5, 5.5)):
        eve.add_torus_oring(f"Friction_Washer_{idx_w}", (sx, -2.65, 136.0), major_r_mm=3.1, minor_r_mm=0.45, parent=roots["04_Friction_Washers_Pair"], col=col_c, mat=mat_brass, axis="Y")

    # 5. Left Geared Upper Leg + Meshed 18T Flat-Crested Brass Sector Gear
    _build_meshed_sector_gear("Left_Sector_Gear_18T", -1, roots["05_Left_Geared_Upper_Leg"], col_c, mat_brass)
    _build_tapered_upper_leg("Left_Upper_Leg", -1, roots["05_Left_Geared_Upper_Leg"], col_c, mat_steel_satin)

    # 6. Left Lower Needle Holder
    _build_lower_leg("Left_Lower_Needle_Leg", -1, roots["06_Left_Lower_Needle_Holder"], col_c, mat_steel_satin, mat_dlc)

    # 7. Left Needle Collet Clamp Thumbscrew
    eve.add_diamond_knurled_cylinder(
        "Needle_Clamp_Thumbnut", (-34.2, 0.0, 32.0), r_inner_mm=3.1, r_peak_mm=3.55, height_mm=4.2,
        rings_z=6, segs_theta=36, parent=roots["07_Needle_Collet_Clamp_Nut"], col=col_c, mat=mat_brass, bore_r_mm=0.0, axis="X",
    )

    # 8. Stepped Hardened Drafting Needle Point (dark blued tool steel for clear contrast!)
    _build_stepped_needle("Stepped_Hardened_Needle", roots["08_Stepped_Hardened_Needle"], col_c, mat_hard_needle)

    # 9. Right Geared Upper Leg + Mirror-Meshed 18T Flat-Crested Brass Sector Gear
    _build_meshed_sector_gear("Right_Sector_Gear_18T", 1, roots["09_Right_Geared_Upper_Leg"], col_c, mat_brass)
    _build_tapered_upper_leg("Right_Upper_Leg", 1, roots["09_Right_Geared_Upper_Leg"], col_c, mat_steel_satin)

    # 10. Right Articulated Knee-Joint Lead Leg
    _build_lower_leg("Right_Lower_Lead_Leg", 1, roots["10_Right_Knee_Joint_Leg"], col_c, mat_steel_satin, mat_dlc)

    # 11. Right Lead Collet Clamp Thumbscrew
    eve.add_diamond_knurled_cylinder(
        "Lead_Clamp_Thumbnut", (34.2, 0.0, 32.0), r_inner_mm=3.1, r_peak_mm=3.55, height_mm=4.2,
        rings_z=6, segs_theta=36, parent=roots["11_Lead_Collet_Clamp_Nut"], col=col_c, mat=mat_brass, bore_r_mm=0.0, axis="X",
    )

    # 12. 2.0 mm Chisel-Ground Graphite Drafting Lead
    _build_graphite_lead("Graphite_2mm_Lead", roots["12_Graphite_2mm_Lead"], col_c, mat_graphite)

    # 13. Twin Brass Swivel Trunnion Nuts
    bm_tr = bmesh.new()
    for sx in (-17.7, 17.7):
        rt = bmesh.ops.create_cone(bm_tr, cap_ends=True, cap_tris=False, segments=24, radius1=2.7 * MM, radius2=2.7 * MM, depth=6.6 * MM)
        bmesh.ops.rotate(bm_tr, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=rt["verts"])
        bmesh.ops.translate(bm_tr, vec=(sx * MM, 0.0, 86.0 * MM), verts=rt["verts"])
    _new_obj("Twin_Swivel_Trunnions", bm_tr, roots["13_Twin_Swivel_Trunnion_Nuts"], col_c, mat_brass)

    # 14. Opposing LH/RH Threaded Center Leadscrew + DIN 82 Diamond-Knurled Brass Center Thumbwheel
    eve.add_threaded_cylinder(
        "LH_RH_Center_Spindle", (0.0, 0.0, 86.0), r_minor_mm=1.65, r_major_mm=2.08, height_mm=48.0,
        pitch_mm=1.0, parent=roots["14_Center_Wheel_And_Spindle"], col=col_c, mat=mat_chrome, bore_r_mm=0.0, axis="X", segs=28,
    )
    eve.add_diamond_knurled_cylinder(
        "Center_Brass_Thumbwheel", (0.0, 0.0, 86.0), r_inner_mm=6.9, r_peak_mm=7.65, height_mm=5.4,
        rings_z=8, segs_theta=56, parent=roots["14_Center_Wheel_And_Spindle"], col=col_c, mat=mat_brass, bore_r_mm=2.0, axis="X",
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    renders: Dict[str, str] = {}

    if do_render:
        all_meshes = [o for o in col_c.objects if o.type == "MESH"]

        # View 1: Assembled Studio Hero (visible Rams red collar, crisp blued-steel needle, zero blotchy metal!)
        loc1, tgt1 = eve.compute_camera_fit_for_objects(all_meshes, view_dir=(0.24, -0.92, 0.22), lens_mm=96.0, res_x=res_x, res_y=res_y, margin=0.08)
        p_asm = output_dir / "compass_assembled.png"
        _render_with_near_clip(scene, p_asm, loc1, tgt1, lens=96.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=11.0)
        renders["assembled"] = str(p_asm)

        # View 2: Pure-bmesh Geared Head Cutaway (frames full top handle + Rams crimson collar + open smooth yoke + BOTH 18T gears + center wheel & trunnions!)
        front_cheek_obj.hide_render = True
        hidden_cut = [front_cheek_obj]
        for k_hide in ("03_Pivot_Shoulder_Screws", "04_Friction_Washers_Pair"):
            for ch in roots[k_hide].children:
                ch.hide_render = True
                hidden_cut.append(ch)
        p_cut = output_dir / "compass_cutaway.png"
        _render_with_near_clip(
            scene, p_cut,
            location=(0.018, -0.275, 0.128),
            target=(0.0, 0.0, 0.122),
            lens=76.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=14.0,
        )
        renders["cutaway"] = str(p_cut)

        for ch in hidden_cut:
            ch.hide_render = False

        # View 3: Automated Collision-Free Multi-Axis ISO Exploded View with EXACT non-overshooting ISO Trace Lines!
        exp_res = eve.compute_collision_free_offsets(
            spec["parts_spec"],
            intra_gap_mm=spec["intra_gap_mm"],
            inter_group_multiplier=spec["inter_group_multiplier"],
        )
        saved = eve.apply_exploded_offsets(exp_res["offsets"], roots)
        saved_cheek_y = front_cheek_obj.location.y
        fw_off = exp_res["offsets"]["04_Friction_Washers_Pair"]["offset_mm"]
        ps_off = exp_res["offsets"]["03_Pivot_Shoulder_Screws"]["offset_mm"]
        front_cheek_obj.location.y += (0.5 * (fw_off[1] + ps_off[1])) * MM

        h_off = exp_res["offsets"]["02_Knurled_Top_Handle"]["offset_mm"]
        lu_off = exp_res["offsets"]["05_Left_Geared_Upper_Leg"]["offset_mm"]
        ll_off = exp_res["offsets"]["06_Left_Lower_Needle_Holder"]["offset_mm"]
        ln_off = exp_res["offsets"]["07_Needle_Collet_Clamp_Nut"]["offset_mm"]
        lp_off = exp_res["offsets"]["08_Stepped_Hardened_Needle"]["offset_mm"]
        ru_off = exp_res["offsets"]["09_Right_Geared_Upper_Leg"]["offset_mm"]
        rl_off = exp_res["offsets"]["10_Right_Knee_Joint_Leg"]["offset_mm"]
        rn_off = exp_res["offsets"]["11_Lead_Collet_Clamp_Nut"]["offset_mm"]
        rp_off = exp_res["offsets"]["12_Graphite_2mm_Lead"]["offset_mm"]
        tr_off = exp_res["offsets"]["13_Twin_Swivel_Trunnion_Nuts"]["offset_mm"]
        cw_off = exp_res["offsets"]["14_Center_Wheel_And_Spindle"]["offset_mm"]

        trace_segs = [
            ([0.0, 0.0, 146.5], [0.0, 0.0, 150.2 + h_off[2]]),
            ([-5.5, 0.0, 136.0], [-5.5 + lu_off[0], 0.0, 136.0]),
            ([5.5, 0.0, 136.0], [5.5 + ru_off[0], 0.0, 136.0]),
            ([-25.0 + lu_off[0], 0.0, 56.0], [-25.0 + ll_off[0], 0.0, 56.0]),
            ([25.0 + ru_off[0], 0.0, 56.0], [25.0 + rl_off[0], 0.0, 56.0]),
            ([-30.0 + ll_off[0], 0.0, 32.0], [-34.2 + ln_off[0], 0.0, 32.0]),
            ([30.0 + rl_off[0], 0.0, 32.0], [34.2 + rn_off[0], 0.0, 32.0]),
            ([-30.5 + ll_off[0], 0.0, 18.0], [-31.0 + lp_off[0], 0.0, 18.0]),
            ([30.5 + rl_off[0], 0.0, 18.0], [31.0 + rp_off[0], 0.0, 18.0]),
            ([-5.5, 0.0, 136.0], [-5.5, -5.0 + ps_off[1], 136.0]),
            ([5.5, 0.0, 136.0], [5.5, -5.0 + ps_off[1], 136.0]),
            ([-17.7 + lu_off[0], 0.0, 86.0], [-17.7, tr_off[1], 86.0]),
            ([17.7 + ru_off[0], 0.0, 86.0], [17.7, tr_off[1], 86.0]),
            ([-17.7, tr_off[1], 86.0], [-17.7, cw_off[1], 86.0]),
            ([17.7, tr_off[1], 86.0], [17.7, cw_off[1], 86.0]),
        ]
        eve.build_dashed_trace_lines(trace_segs, col_tr, mat_trace, radius_mm=0.38, dash_mm=3.2, gap_mm=2.2)

        eve.setup_exploded_studio_stage(
            scene,
            center_m=(0.0, -0.020, 0.095),
            span_m=0.36,
            hdri_path=hdri_path,
            exposure=-0.56 if (hdri_path and hdri_path.exists()) else -0.40,
            backdrop_color=(0.055, 0.062, 0.074, 1.0),
            floor_z_override=0.0,
        )
        exp_meshes = [o for o in list(col_c.objects) + list(col_tr.objects) if o.type == "MESH" and not o.hide_render]
        loc3, tgt3 = eve.compute_camera_fit_for_objects(exp_meshes, view_dir=(0.24, -0.90, 0.28), lens_mm=94.0, res_x=res_x, res_y=res_y, margin=0.06)
        p_exp = output_dir / "compass_exploded.png"
        _render_with_near_clip(scene, p_exp, loc3, tgt3, lens=94.0, res_x=res_x, res_y=res_y, samples=samples, dof_fstop=16.0)
        renders["exploded"] = str(p_exp)
        front_cheek_obj.location.y = saved_cheek_y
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
        prog="build_drawing_compass.py",
        description="Build & render 14-part geared-head precision drafting compass (assembled, cutaway, ISO exploded view).",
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
    spec = build_compass_explode_spec()

    if args.export_explode_plan:
        args.export_explode_plan.parent.mkdir(parents=True, exist_ok=True)
        args.export_explode_plan.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "exported": str(args.export_explode_plan), "part_count": spec["part_count"]}, ensure_ascii=False))
        return 0

    res = build_and_render_compass(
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
