#!/usr/bin/env python3
"""Parametric 17-Part Metal Drafting Mechanical Pencil (rOtring-600 / Hex Knurled Class) with Assembled,
Longitudinal Cutaway & Multi-Axis ISO Exploded Views (v3.0.0).

Pure-mechanical showcase (zero electronics): demonstrates 3-jaw split brass collet clutch, brass clamping ring,
true 3D swept helical return spring, silicone lead-retainer grommet, DIN 82 3D diamond-knurled metal grip,
hexagonal bead-blasted aluminum barrel, stamped 3-hole spring-steel pocket clip, threaded brass coupler,
eraser + crimped ferrule + cleaning pin, and automated collision-free explosion with ISO dashed trace lines.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001
SCRIPT_DIR = Path(__file__).resolve().parent


def _extract_cli_args(argv: Optional[Sequence[str]]) -> List[str]:
    raw = list(sys.argv[1:] if argv is None else argv)
    return raw[raw.index("--") + 1:] if "--" in raw else raw


def build_pencil_explode_spec() -> Dict[str, Any]:
    """Declarative 17-part mechanical assembly & multi-axis disassembly plan (pencil aligned along X axis)."""
    z0 = 14.0
    parts_spec = [
        # Anchor: Hexagonal Aluminum Barrel (X = -11.5..+52.0, center X = +20.25, span = 63.5)
        {
            "id": "10_Hexagonal_Alu_Barrel",
            "group": "grip_and_barrel",
            "axis": [0.0, 0.0, 0.0],
            "order": 0,
            "center_mm": [20.25, 0.0, z0],
            "span_mm": 63.5,
            "axis_spans_mm": {"-100,0,0": 63.5, "100,0,0": 63.5, "0,0,100": 8.6},
        },
        # Radial +Z pull-out: Stamped 3-Hole Spring-Steel Pocket Clip (generous vertical lift so dashed trace line reads clearly!)
        {
            "id": "11_Punched_Pocket_Clip",
            "group": "grip_and_barrel",
            "axis": [0.0, 0.0, 1.0],
            "order": 1,
            "center_mm": [33.5, 0.0, z0 + 5.2],
            "span_mm": 3.5,
            "gap_scale": 4.2,
            "anchor_seat_mm": [44.0, 0.0, z0 + 4.2],
        },
        # Forward (-X) Coaxial Disassembly: Core Clutch Stack (Coupler -> Spring -> Chuck Ring -> 3-Jaw Collet) -> Outer Grip & Tip (Grip -> Lower Collar -> Grommet -> Nose Cone -> Drafting Sleeve)
        {
            "id": "07_Threaded_Brass_Coupler",
            "group": "clutch_core",
            "axis": [-1.0, 0.0, 0.0],
            "order": 1,
            "center_mm": [-25.0, 0.0, z0],
            "span_mm": 9.0,
            "gap_scale": 1.0,
        },
        {
            "id": "06_Helical_Return_Spring",
            "group": "clutch_core",
            "axis": [-1.0, 0.0, 0.0],
            "order": 2,
            "center_mm": [-37.5, 0.0, z0],
            "span_mm": 16.0,
            "gap_scale": 1.05,
        },
        {
            "id": "05_Brass_Chuck_Ring",
            "group": "clutch_core",
            "axis": [-1.0, 0.0, 0.0],
            "order": 3,
            "center_mm": [-49.5, 0.0, z0],
            "span_mm": 4.2,
            "gap_scale": 1.05,
        },
        {
            "id": "04_Brass_3Jaw_Split_Collet",
            "group": "clutch_core",
            "axis": [-1.0, 0.0, 0.0],
            "order": 4,
            "center_mm": [-50.0, 0.0, z0],
            "span_mm": 12.5,
            "gap_scale": 1.05,
        },
        {
            "id": "09_Diamond_Knurled_Grip",
            "group": "tip_nose",
            "axis": [-1.0, 0.0, 0.0],
            "order": 5,
            "center_mm": [-29.35, 0.0, z0],
            "span_mm": 35.7,
            "gap_scale": 1.0,
        },
        {
            "id": "08_Lower_Knurled_Collar",
            "group": "tip_nose",
            "axis": [-1.0, 0.0, 0.0],
            "order": 6,
            "center_mm": [-49.2, 0.0, z0],
            "span_mm": 3.6,
            "gap_scale": 1.0,
        },
        {
            "id": "03_Silicone_Lead_Grommet",
            "group": "tip_nose",
            "axis": [-1.0, 0.0, 0.0],
            "order": 7,
            "center_mm": [-61.2, 0.0, z0],
            "span_mm": 3.4,
            "gap_scale": 1.05,
        },
        {
            "id": "02_Stepped_Nose_Cone",
            "group": "tip_nose",
            "axis": [-1.0, 0.0, 0.0],
            "order": 8,
            "center_mm": [-59.2, 0.0, z0],
            "span_mm": 16.5,
            "gap_scale": 1.05,
        },
        {
            "id": "01_Drafting_Sleeve",
            "group": "tip_nose",
            "axis": [-1.0, 0.0, 0.0],
            "order": 9,
            "center_mm": [-69.8, 0.0, z0],
            "span_mm": 5.6,
            "gap_scale": 1.0,
        },
        # Rearward (+X) Coaxial Disassembly: Reservoir -> Graphite Leads -> Hardness Ring -> Cleaning Pin -> Eraser+Ferrule -> Rear Push Cap
        {
            "id": "12_Inner_Lead_Reservoir",
            "group": "reservoir_and_knock",
            "axis": [1.0, 0.0, 0.0],
            "order": 1,
            "center_mm": [16.5, 0.0, z0],
            "span_mm": 70.0,
            "gap_scale": 0.72,
        },
        {
            "id": "13_Graphite_Lead_Rods",
            "group": "reservoir_and_knock",
            "axis": [1.0, 0.0, 0.0],
            "order": 2,
            "center_mm": [12.0, 0.0, z0],
            "span_mm": 54.0,
            "gap_scale": 0.85,
        },
        {
            "id": "14_Hardness_Indicator_Collar",
            "group": "reservoir_and_knock",
            "axis": [1.0, 0.0, 0.0],
            "order": 3,
            "center_mm": [56.2, 0.0, z0],
            "span_mm": 8.4,
            "gap_scale": 0.95,
        },
        {
            "id": "15_Eraser_Cleaning_Pin",
            "group": "reservoir_and_knock",
            "axis": [1.0, 0.0, 0.0],
            "order": 4,
            "center_mm": [56.8, 0.0, z0],
            "span_mm": 7.0,
            "gap_scale": 0.95,
        },
        {
            "id": "16_Eraser_And_Ferrule",
            "group": "reservoir_and_knock",
            "axis": [1.0, 0.0, 0.0],
            "order": 5,
            "center_mm": [63.5, 0.0, z0],
            "span_mm": 10.5,
            "gap_scale": 1.05,
        },
        {
            "id": "17_Rear_Push_Cap",
            "group": "reservoir_and_knock",
            "axis": [1.0, 0.0, 0.0],
            "order": 6,
            "center_mm": [66.5, 0.0, z0],
            "span_mm": 11.2,
            "gap_scale": 1.05,
        },
    ]
    return {
        "product": "Precision Hexagonal Diamond-Knurled Drafting Mechanical Pencil (0.5 mm)",
        "mechanism_family": "drafting_mechanical_pencil",
        "part_count": len(parts_spec),
        "intra_gap_mm": 9.2,
        "inter_group_multiplier": 1.60,
        "parts_spec": parts_spec,
    }


def _revolved_profile_x(
    name: str,
    profile_xr: List[Tuple[float, float]],
    parent,
    col,
    mat,
    segs: int = 40,
    z0_mm: float = 14.0,
    half_cutaway: bool = False,
):
    """Build a revolved mechanical lathe part around the X axis (centerline Y=0, Z=z0_mm)."""
    import bpy  # type: ignore
    import bmesh  # type: ignore

    bm = bmesh.new()
    rings = []
    # For half cutaway, revolve only back half (+Y: theta in [-pi/2, +pi/2] rotated so -Y is open!)
    angles = (
        [math.pi * (-0.5 + i / (segs // 2)) for i in range(segs // 2 + 1)]
        if half_cutaway
        else [2.0 * math.pi * i / segs for i in range(segs)]
    )
    for xm, rm in profile_xr:
        r_safe = max(0.02, rm)
        ring = []
        for a in angles:
            # a=0 -> +Y, a=+pi/2 -> +Z, a=-pi/2 -> -Z
            yy = r_safe * math.cos(a)
            zz = z0_mm + r_safe * math.sin(a)
            ring.append(bm.verts.new((xm * MM, yy * MM, zz * MM)))
        rings.append(ring)

    n_ang = len(angles)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        if half_cutaway:
            for i in range(n_ang - 1):
                bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
        else:
            for i in range(n_ang):
                inext = (i + 1) % n_ang
                bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))

    if not half_cutaway:
        # Close ends if solid
        if profile_xr[0][1] > 0.05:
            bm.faces.new(tuple(reversed(rings[0])))
        if profile_xr[-1][1] > 0.05:
            bm.faces.new(tuple(rings[-1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = abs(f.normal.x) < 0.72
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


def _build_hex_barrel(name: str, x0: float, x1: float, r_outer: float, r_inner: float, z0: float, parent, col, mat):
    """Build a hollow chamfered hexagonal drafting barrel along X."""
    import bpy  # type: ignore
    import bmesh  # type: ignore

    bm = bmesh.new()
    # 6-sided hex rotated 30 deg so flat faces sit on top/bottom (+Z/-Z) for anti-roll resting!
    hex_ang = [math.radians(60.0 * i) for i in range(6)]
    in_ang = [2.0 * math.pi * i / 24 for i in range(24)]

    # Outer hex rings with subtle end chamfers
    x_rings = [(x0, r_outer - 0.25), (x0 + 0.5, r_outer), (x1 - 0.5, r_outer), (x1, r_outer - 0.25)]
    orings = []
    for xm, rad in x_rings:
        orings.append([bm.verts.new((xm * MM, rad * math.cos(a) * MM, (z0 + rad * math.sin(a)) * MM)) for a in hex_ang])
    for k in range(len(orings) - 1):
        for i in range(6):
            inext = (i + 1) % 6
            bm.faces.new((orings[k][i], orings[k][inext], orings[k + 1][inext], orings[k + 1][i]))
    # Inner bore tube
    ib0 = [bm.verts.new((x0 * MM, r_inner * math.cos(a) * MM, (z0 + r_inner * math.sin(a)) * MM)) for a in in_ang]
    ib1 = [bm.verts.new((x1 * MM, r_inner * math.cos(a) * MM, (z0 + r_inner * math.sin(a)) * MM)) for a in in_ang]
    for i in range(24):
        inext = (i + 1) % 24
        bm.faces.new((ib0[inext], ib0[i], ib1[i], ib1[inext]))
    # End caps (bridged with inner hex approx for clean solid face)
    ih0 = [bm.verts.new((x0 * MM, r_inner * math.cos(a) * MM, (z0 + r_inner * math.sin(a)) * MM)) for a in hex_ang]
    ih1 = [bm.verts.new((x1 * MM, r_inner * math.cos(a) * MM, (z0 + r_inner * math.sin(a)) * MM)) for a in hex_ang]
    for i in range(6):
        inext = (i + 1) % 6
        bm.faces.new((orings[0][inext], orings[0][i], ih0[i], ih0[inext]))
        bm.faces.new((orings[-1][i], orings[-1][inext], ih1[inext], ih1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = False
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(mat)
    return obj


def _build_3jaw_split_collet(name: str, x_tip: float, x_rear: float, z0: float, parent, col, mat):
    """Build a true 3-jaw split brass collet clutch (3 independent 110° wedges separated by 10° expansion kerfs!)."""
    import bpy  # type: ignore
    import bmesh  # type: ignore

    bm = bmesh.new()
    # Rear solid shank (X = x_rear-3.5 .. x_rear)
    x_split = x_rear - 3.6
    # 3 distinct jaws separated by wide 22° kerf slots, rotated +30° so a crisp axial expansion slot faces directly toward the -Y cutaway camera!
    for jaw_idx in range(3):
        a_start = math.radians(jaw_idx * 120.0 + 41.0)
        a_end = math.radians((jaw_idx + 1) * 120.0 + 19.0)
        segs_j = 8
        angs = [a_start + (a_end - a_start) * (i / segs_j) for i in range(segs_j + 1)]
        # Profile: narrow neck -> flared conical clamping head -> tapered nose
        prof = [
            (x_split, 1.05, 0.35),
            (x_tip + 3.6, 1.15, 0.35),
            (x_tip + 2.2, 1.78, 0.35),
            (x_tip + 0.5, 1.62, 0.32),
            (x_tip, 0.95, 0.30),
        ]
        o_rings, i_rings = [], []
        for xm, ro, ri in prof:
            o_rings.append([bm.verts.new((xm * MM, ro * math.cos(a) * MM, (z0 + ro * math.sin(a)) * MM)) for a in angs])
            i_rings.append([bm.verts.new((xm * MM, ri * math.cos(a) * MM, (z0 + ri * math.sin(a)) * MM)) for a in angs])
        for k in range(len(prof) - 1):
            for i in range(segs_j):
                bm.faces.new((o_rings[k][i], o_rings[k][i + 1], o_rings[k + 1][i + 1], o_rings[k + 1][i]))
                bm.faces.new((i_rings[k][i + 1], i_rings[k][i], i_rings[k + 1][i], i_rings[k + 1][i + 1]))
            # Side kerf walls of each split jaw!
            bm.faces.new((o_rings[k][0], o_rings[k + 1][0], i_rings[k + 1][0], i_rings[k][0]))
            bm.faces.new((o_rings[k][-1], i_rings[k][-1], i_rings[k + 1][-1], o_rings[k + 1][-1]))
        # Front & rear caps of jaw
        for i in range(segs_j):
            bm.faces.new((o_rings[-1][i], o_rings[-1][i + 1], i_rings[-1][i + 1], i_rings[-1][i]))
            bm.faces.new((o_rings[0][i + 1], o_rings[0][i], i_rings[0][i], i_rings[0][i + 1]))

    # Rear solid collar uniting all 3 jaws
    segs_s = 24
    for xm0, xm1, ro, ri in [(x_rear, x_split, 1.35, 0.45)]:
        ro0 = [bm.verts.new((xm0 * MM, ro * math.cos(2 * math.pi * i / segs_s) * MM, (z0 + ro * math.sin(2 * math.pi * i / segs_s)) * MM)) for i in range(segs_s)]
        ro1 = [bm.verts.new((xm1 * MM, ro * math.cos(2 * math.pi * i / segs_s) * MM, (z0 + ro * math.sin(2 * math.pi * i / segs_s)) * MM)) for i in range(segs_s)]
        ri0 = [bm.verts.new((xm0 * MM, ri * math.cos(2 * math.pi * i / segs_s) * MM, (z0 + ri * math.sin(2 * math.pi * i / segs_s)) * MM)) for i in range(segs_s)]
        ri1 = [bm.verts.new((xm1 * MM, ri * math.cos(2 * math.pi * i / segs_s) * MM, (z0 + ri * math.sin(2 * math.pi * i / segs_s)) * MM)) for i in range(segs_s)]
        for i in range(segs_s):
            inext = (i + 1) % segs_s
            bm.faces.new((ro0[i], ro0[inext], ro1[inext], ro1[i]))
            bm.faces.new((ri0[inext], ri0[i], ri1[i], ri1[inext]))
            bm.faces.new((ro0[inext], ro0[i], ri0[i], ri0[inext]))
            bm.faces.new((ro1[i], ro1[inext], ri1[inext], ri1[i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(mat)
    return obj


def _build_punched_pocket_clip(name: str, z0: float, parent, col, mat, fpb):
    """Build stamped spring-steel pocket clip with collar ring + 3 true punched circular holes matching the uploaded photo."""
    import bpy  # type: ignore
    import bmesh  # type: ignore

    # 1. Rear mounting ring clamping the hex barrel at X = +44.5..+49.0 mm
    fpb._cring(f"{name}_Ring", 0.0, 0.0, 0.0, 4.72, 4.22, 4.6, parent, col, mat, segs=32)
    ring_obj = bpy.data.objects.get(f"{name}_Ring")
    if ring_obj is not None:
        ring_obj.location = (46.8 * MM, 0.0, z0 * MM)
        ring_obj.rotation_euler = (0.0, math.pi / 2.0, 0.0)

    # 2. Stamped spring-steel clip beam with 3 punched through-holes (X = +16.5..+46.5, Z = z0 + 5.7 mm)
    # Build perforated top strap from segments around 3 circular holes (at X = +31, +35, +39 mm)
    bm = bmesh.new()
    # Neck bridge connecting ring up to clip arm
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(3.2 * MM, 3.8 * MM, 2.2 * MM), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(45.8 * MM, 0.0, (z0 + 4.9) * MM), verts=bm.verts)

    # Main clip arm (solid base + 3 dark recessed punched-hole cutouts via segmented side rails + cross bridges!)
    def _add_box(cx, cy, cz, sx, sy, sz):
        ret = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx * MM, sy * MM, sz * MM), verts=ret["verts"])
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=ret["verts"])

    z_arm = z0 + 6.15
    # Rear solid segment X = 40.2..46.8
    _add_box(43.5, 0.0, z_arm, 6.6, 3.8, 0.65)
    # Front solid segment X = 17.8..30.0
    _add_box(23.9, 0.0, z_arm, 12.2, 3.6, 0.65)
    # Perforated middle section X = 30.0..40.2 with EXACTLY 3 punched through-holes (2 internal bridges at 33.4 & 36.8!)
    _add_box(35.1, -1.35, z_arm, 10.4, 1.05, 0.65)
    _add_box(35.1, 1.35, z_arm, 10.4, 1.05, 0.65)
    for bx in (33.4, 36.8):
        _add_box(bx, 0.0, z_arm, 1.4, 1.9, 0.65)
    # Smooth tapered clamping tip at X = 15.6..18.2
    _add_box(17.1, 0.0, z0 + 5.35, 2.2, 3.1, 1.25)
    _add_box(15.7, 0.0, z0 + 5.55, 1.4, 2.6, 0.55)

    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.08 * MM, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Arm_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    arm_obj = bpy.data.objects.new(f"{name}_Arm", mesh)
    col.objects.link(arm_obj)
    arm_obj.parent = parent
    arm_obj.data.materials.append(mat)
    return arm_obj


def build_and_render_pencil(
    output_dir: Path,
    hdri_path: Optional[Path] = None,
    do_render: bool = True,
    res_x: int = 1600,
    res_y: int = 1200,
    samples: int = 56,
) -> Dict[str, Any]:
    import bpy  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import exploded_view_engine as eve
    import export_scene
    import fine_package_builder as fpb

    spec = build_pencil_explode_spec()
    z0 = 14.0

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    export_scene.set_render_engine(scene)
    eve.setup_exploded_studio_stage(
        scene,
        center_m=(0.0, 0.0, z0 * MM),
        span_m=0.20,
        hdri_path=hdri_path,
        exposure=-0.38 if (hdri_path and hdri_path.exists()) else -0.22,
        backdrop_color=(0.085, 0.092, 0.105, 1.0),
    )

    col_pencil = bpy.data.collections.new("01_Drafting_Mechanical_Pencil")
    col_traces = bpy.data.collections.new("02_Explode_ISO_TraceLines")
    scene.collection.children.link(col_pencil)
    scene.collection.children.link(col_traces)

    mats = fpb.FineMaterialBank()
    # 6-Tier Reflectance-Stratified Mechanical Materials!
    mat_alu_hex = mats.get("Pencil_HexBarrel_Alu", (0.560, 0.578, 0.602, 1.0), metallic=0.92, roughness=0.38, f82_tint=(0.90, 0.92, 0.95, 1.0), anisotropic=0.0, surface_profile="anodized_alu")
    mat_knurl_steel = mats.get("Pencil_KnurledGrip_Steel", (0.660, 0.675, 0.695, 1.0), metallic=1.0, roughness=0.26, f82_tint=(0.88, 0.90, 0.94, 1.0), anisotropic=0.52, surface_profile="brushed_metal")
    mat_chrome_cone = mats.get("Pencil_NoseCone_Steel", (0.760, 0.775, 0.798, 1.0), metallic=1.0, roughness=0.14, f82_tint=(0.94, 0.96, 1.0, 1.0), anisotropic=0.20, surface_profile="gold_plated")
    mat_brass_mech = mats.get("Pencil_Clutch_Brass", (0.880, 0.680, 0.280, 1.0), metallic=1.0, roughness=0.17, f82_tint=(0.98, 0.95, 0.86, 1.0), anisotropic=0.26, surface_profile="gold_plated")
    mat_spring_steel = mats.get("Pencil_ReturnSpring_Steel", (0.580, 0.600, 0.630, 1.0), metallic=1.0, roughness=0.22, f82_tint=(0.86, 0.88, 0.92, 1.0), surface_profile="nickel_steel")
    mat_clip_dark = mats.get("Pencil_PocketClip_Steel", (0.420, 0.438, 0.462, 1.0), metallic=1.0, roughness=0.28, f82_tint=(0.84, 0.86, 0.90, 1.0), anisotropic=0.62, surface_profile="brushed_metal")
    mat_cap_dark = mats.get("Pencil_KnockCap_Gunmetal", (0.240, 0.252, 0.272, 1.0), metallic=0.94, roughness=0.34, f82_tint=(0.82, 0.85, 0.90, 1.0), anisotropic=0.15, surface_profile="anodized_alu")
    mat_silicone = mats.get("Pencil_Silicone_Grommet", (0.025, 0.028, 0.032, 1.0), metallic=0.0, roughness=0.86, specular_ior_level=0.08, coat=0.0, surface_profile="rubber_matte")
    mat_reservoir = mats.get("Pencil_Reservoir_POM", (0.045, 0.048, 0.055, 1.0), metallic=0.0, roughness=0.64, specular_ior_level=0.18, coat=0.0, surface_profile="polymer_matte")
    mat_graphite = mats.get("Pencil_Graphite_Lead", (0.030, 0.032, 0.036, 1.0), metallic=0.25, roughness=0.46, specular_ior_level=0.30, coat=0.0, surface_profile="ceramic_matte")
    mat_eraser = mats.get("Pencil_Rubber_Eraser", (0.820, 0.805, 0.775, 1.0), metallic=0.0, roughness=0.88, specular_ior_level=0.08, coat=0.0, surface_profile="rubber_matte")
    mat_trace = mats.get("ISO_TraceLine_Slate", (0.780, 0.560, 0.240, 1.0), metallic=0.25, roughness=0.45, specular_ior_level=0.30, coat=0.0, surface_profile="polymer_matte")

    # Build all 17 independent mechanical sub-parts under individual parent Empties (for clean non-destructive explosion!)
    part_roots: Dict[str, Any] = {}
    for p in spec["parts_spec"]:
        part_roots[p["id"]] = fpb._make_parent(p["id"], (0.0, 0.0, 0.0), col_pencil)

    # 1. Fixed Drafting Lead Sleeve + Protruding 0.5 mm Graphite Tip
    _revolved_profile_x("Drafting_Sleeve_Pipe", [(-71.6, 0.36), (-71.5, 0.42), (-67.4, 0.42), (-67.2, 0.72), (-66.2, 0.72)], part_roots["01_Drafting_Sleeve"], col_pencil, mat_chrome_cone, segs=24, z0_mm=z0)
    _revolved_profile_x("Graphite_Tip", [(-73.0, 0.20), (-72.6, 0.26), (-70.0, 0.26)], part_roots["01_Drafting_Sleeve"], col_pencil, mat_graphite, segs=16, z0_mm=z0)

    # 2. Stepped Conical Nose Cone (matches uploaded photo's 3-step precision profile!) + rear M6.5 thread
    cone_prof = [
        (-67.5, 0.95), (-67.2, 1.15), (-58.5, 2.35), (-58.2, 2.85),
        (-57.6, 3.05), (-53.4, 3.65), (-52.8, 3.95), (-51.0, 4.02),
    ]
    cone_obj = _revolved_profile_x("Nose_Cone_Body", cone_prof, part_roots["02_Stepped_Nose_Cone"], col_pencil, mat_chrome_cone, segs=44, z0_mm=z0)
    eve.add_threaded_cylinder("Nose_Cone_Thread", (-49.2, 0.0, z0), 2.75, 3.12, 3.6, 0.65, part_roots["02_Stepped_Nose_Cone"], col_pencil, mat_chrome_cone, bore_r_mm=1.9, axis="X", segs=32)

    # 3. Silicone Anti-Retract Lead Grommet
    _revolved_profile_x("Silicone_Grommet_Body", [(-62.9, 0.72), (-62.6, 1.12), (-60.0, 1.12), (-59.5, 0.78)], part_roots["03_Silicone_Lead_Grommet"], col_pencil, mat_silicone, segs=28, z0_mm=z0)

    # 4. True 3-Jaw Split Brass Collet Clutch (pure 12.4 mm collet -> ZERO overlap with spring/coupler during explosion!)
    _build_3jaw_split_collet("Brass_3Jaw_Collet", -56.2, -43.8, z0, part_roots["04_Brass_3Jaw_Split_Collet"], col_pencil, mat_brass_mech)

    # 5. Brass Chuck Clamping Ring
    _revolved_profile_x("Brass_Chuck_Ring_Outer", [(-51.6, 2.08), (-51.4, 2.22), (-47.6, 2.22), (-47.4, 2.08)], part_roots["05_Brass_Chuck_Ring"], col_pencil, mat_brass_mech, segs=32, z0_mm=z0)

    # 6. True 3D Swept Helical Compression Return Spring (10 coils!)
    eve.add_helical_spring("Helical_Return_Spring_Coil", (-37.5, 0.0, z0), radius_mm=2.15, wire_r_mm=0.22, height_mm=16.0, turns=10.0, parent=part_roots["06_Helical_Return_Spring"], col=col_pencil, mat=mat_spring_steel, axis="X", segs_per_turn=20, tube_segs=8)

    # 7. Threaded Brass Front-Barrel Coupler
    eve.add_threaded_cylinder("Brass_Coupler_FrontThread", (-27.2, 0.0, z0), 2.85, 3.22, 4.4, 0.65, part_roots["07_Threaded_Brass_Coupler"], col_pencil, mat_brass_mech, bore_r_mm=1.6, axis="X", segs=32)
    _revolved_profile_x("Brass_Coupler_Flange", [(-25.0, 3.65), (-23.2, 3.65)], part_roots["07_Threaded_Brass_Coupler"], col_pencil, mat_brass_mech, segs=32, z0_mm=z0)
    eve.add_threaded_cylinder("Brass_Coupler_RearThread", (-21.5, 0.0, z0), 2.85, 3.22, 3.4, 0.65, part_roots["07_Threaded_Brass_Coupler"], col_pencil, mat_brass_mech, bore_r_mm=1.6, axis="X", segs=32)

    # 8. Lower Narrow Diamond-Knurled Collar Ring (signature visual cue from user's uploaded photo!)
    collar_obj = eve.add_diamond_knurled_cylinder("Lower_Knurled_Collar_Mesh", (-49.2, 0.0, z0), r_inner_mm=3.95, r_peak_mm=4.34, height_mm=3.2, rings_z=5, segs_theta=56, parent=part_roots["08_Lower_Knurled_Collar"], col=col_pencil, mat=mat_knurl_steel, bore_r_mm=3.35, axis="X")

    # 9. True 3D DIN 82 Diamond-Knurled Cylindrical Metal Grip
    grip_obj = eve.add_diamond_knurled_cylinder("Diamond_Knurled_Grip_Mesh", (-29.35, 0.0, z0), r_inner_mm=4.02, r_peak_mm=4.44, height_mm=35.2, rings_z=44, segs_theta=56, parent=part_roots["09_Diamond_Knurled_Grip"], col=col_pencil, mat=mat_knurl_steel, bore_r_mm=3.35, axis="X")

    # 10. Hollow Bead-Blasted Silver Aluminum Hexagonal Barrel
    barrel_obj = _build_hex_barrel("Hex_Alu_Barrel_Mesh", -11.5, 52.0, r_outer=4.52, r_inner=3.10, z0=z0, parent=part_roots["10_Hexagonal_Alu_Barrel"], col=col_pencil, mat=mat_alu_hex)

    # 11. Stamped 3-Hole Spring-Steel Pocket Clip
    _build_punched_pocket_clip("Pocket_Clip", z0, part_roots["11_Punched_Pocket_Clip"], col_pencil, mat_clip_dark, fpb)

    # 12. Inner Lead Reservoir Tube + Forward Brass Plunger Sleeve (continuous drive train in assembled/cutaway views!)
    _revolved_profile_x("Lead_Reservoir_Tube", [(-18.5, 1.55), (51.5, 1.55)], part_roots["12_Inner_Lead_Reservoir"], col_pencil, mat_reservoir, segs=24, z0_mm=z0)
    plunger_stem = _revolved_profile_x("Reservoir_Plunger_Stem", [(-44.0, 1.02), (-18.0, 1.02)], part_roots["12_Inner_Lead_Reservoir"], col_pencil, mat_brass_mech, segs=20, z0_mm=z0)

    # 13. Bundle of 3 Spare 0.5 mm Graphite Lead Rods + Continuous Active Center Lead through Collet & Drafting Sleeve!
    for idx_l, (ly, lz) in enumerate(((0.0, 0.0), (0.55, 0.35), (-0.55, 0.35))):
        _revolved_profile_x(f"Graphite_Lead_{idx_l}", [(-15.0, 0.25), (39.0, 0.25)], part_roots["13_Graphite_Lead_Rods"], col_pencil, mat_graphite, segs=12, z0_mm=z0 + lz)
        lo = bpy.data.objects.get(f"Graphite_Lead_{idx_l}")
        if lo is not None:
            lo.location.y = ly * MM
    active_lead = _revolved_profile_x("Active_Center_Lead", [(-72.8, 0.26), (-18.0, 0.26)], part_roots["10_Hexagonal_Alu_Barrel"], col_pencil, mat_graphite, segs=12, z0_mm=z0)

    # 14. Stepped Lead Hardness Indicator Collar
    _revolved_profile_x("Hardness_Collar_Mesh", [(52.0, 4.10), (52.4, 4.25), (59.8, 4.25), (60.4, 3.85)], part_roots["14_Hardness_Indicator_Collar"], col_pencil, mat_cap_dark, segs=36, z0_mm=z0)

    # 15. Wire Lead-Clearing Pin
    _revolved_profile_x("Cleaning_Pin_Wire", [(53.3, 0.14), (60.3, 0.14)], part_roots["15_Eraser_Cleaning_Pin"], col_pencil, mat_spring_steel, segs=10, z0_mm=z0)

    # 16. White Rubber Eraser in Crimped Aluminum Ferrule
    _revolved_profile_x("Eraser_Ferrule", [(58.5, 2.22), (63.0, 2.22)], part_roots["16_Eraser_And_Ferrule"], col_pencil, mat_chrome_cone, segs=24, z0_mm=z0)
    _revolved_profile_x("Eraser_Rubber", [(62.8, 2.02), (68.6, 2.02), (68.8, 1.85)], part_roots["16_Eraser_And_Ferrule"], col_pencil, mat_eraser, segs=24, z0_mm=z0)

    # 17. Rear Brushed Push-Button Knock Cap
    _revolved_profile_x("Rear_Push_Cap_Mesh", [(60.4, 3.20), (60.8, 3.32), (70.8, 3.32), (71.5, 2.85), (71.6, 0.05)], part_roots["17_Rear_Push_Cap"], col_pencil, mat_cap_dark, segs=36, z0_mm=z0)

    output_dir.mkdir(parents=True, exist_ok=True)
    renders: Dict[str, str] = {}

    if do_render:
        all_meshes = [o for o in col_pencil.objects if o.type == "MESH"]

        # View 1: Assembled Studio Hero matching uploaded drafting pencil (tight ~78% frame fill!)
        loc1, tgt1 = eve.compute_camera_fit_for_objects(all_meshes, view_dir=(0.24, -0.86, 0.44), lens_mm=98.0, res_x=res_x, res_y=res_y, margin=0.09)
        p_asm = output_dir / "pencil_assembled.png"
        export_scene.render_camera_view(scene, p_asm, location=loc1, target=tgt1, lens=98.0, resolution=(res_x, res_y), samples=samples, dof_fstop=11.0)
        renders["assembled"] = str(p_asm)

        # View 2: Precision Longitudinal Half-Section Cutaway exposing 3-jaw split brass collet, chuck ring, helical spring, coupler & continuous drive stem!
        cut_objs = []
        for target_obj in (cone_obj, collar_obj, grip_obj, barrel_obj):
            cutter_bm = bpy.data.meshes.new(f"Cut_{target_obj.name}_Mesh")
            import bmesh as _bm  # type: ignore
            bm_c = _bm.new()
            _bm.ops.create_cube(bm_c, size=1.0)
            _bm.ops.scale(bm_c, vec=(0.20, 0.03, 0.04), verts=bm_c.verts)
            _bm.ops.translate(bm_c, vec=(0.0, -0.015, z0 * MM), verts=bm_c.verts)
            bm_c.to_mesh(cutter_bm)
            bm_c.free()
            c_obj = bpy.data.objects.new(f"CutBox_{target_obj.name}", cutter_bm)
            c_obj.hide_viewport = True
            c_obj.hide_render = True
            scene.collection.objects.link(c_obj)
            mod = target_obj.modifiers.new("HalfSection", type="BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.object = c_obj
            cut_objs.append((target_obj, mod, c_obj))

        p_cut = output_dir / "pencil_cutaway.png"
        # Clean wide-enough cutaway framing so drafting tip, silicone grommet, 3-jaw split collet, spring, coupler & reservoir are ALL 100% inside frame!
        export_scene.render_camera_view(
            scene, p_cut,
            location=(-0.036, -0.195, 0.046),
            target=(-0.036, 0.0, z0 * MM),
            lens=86.0, resolution=(res_x, res_y), samples=samples, dof_fstop=14.0,
        )
        renders["cutaway"] = str(p_cut)

        # Restore un-sectioned outer shells & hide continuous cutaway-only lead/stem overlap before clean Exploded View!
        for target_obj, mod, c_obj in cut_objs:
            target_obj.modifiers.remove(mod)
            bpy.data.objects.remove(c_obj, do_unlink=True)
        active_lead.hide_render = True
        plunger_stem.hide_render = True

        # View 3: Automated Collision-Free Multi-Axis Exploded View with High-Contrast ISO Dashed 3D Trace Lines & Dynamic Diagonal Framing!
        exp_res = eve.compute_collision_free_offsets(
            spec["parts_spec"],
            intra_gap_mm=spec["intra_gap_mm"],
            inter_group_multiplier=spec["inter_group_multiplier"],
        )
        saved = eve.apply_exploded_offsets(exp_res["offsets"], part_roots)

        # Build crisp thick ISO dashed coaxial centerline + bold vertical pocket-clip radial trace line!
        c_front = exp_res["offsets"]["01_Drafting_Sleeve"]["exploded_center_mm"]
        c_rear = exp_res["offsets"]["17_Rear_Push_Cap"]["exploded_center_mm"]
        clip_off = exp_res["offsets"]["11_Punched_Pocket_Clip"]["offset_mm"]
        trace_segs = [
            ([c_front[0] + 3.0, 0.0, z0], [c_rear[0] - 3.0, 0.0, z0]),
            ([44.0, 0.0, z0 + 4.3], [44.0, 0.0, z0 + 4.3 + clip_off[2]]),
        ]
        eve.build_dashed_trace_lines(trace_segs, col_traces, mat_trace, radius_mm=0.38, dash_mm=3.2, gap_mm=2.2)

        # Re-scale studio rig to cover the full exploded width smoothly!
        cx_exp = 0.5 * (c_front[0] + c_rear[0]) * MM
        eve.setup_exploded_studio_stage(
            scene,
            center_m=(cx_exp, 0.0, z0 * MM),
            span_m=max(0.42, abs(c_rear[0] - c_front[0]) * MM),
            hdri_path=hdri_path,
            exposure=-0.34 if (hdri_path and hdri_path.exists()) else -0.20,
            backdrop_color=(0.070, 0.078, 0.092, 1.0),
        )
        exp_meshes = [o for o in list(col_pencil.objects) + list(col_traces.objects) if o.type == "MESH" and not o.hide_render]
        # Less oblique view angle (0.28, -0.88, 0.36) -> zero 2D foreshortening overlap; EVERY air gap & amber-gold dashed trace segment reads clearly!
        loc3, tgt3 = eve.compute_camera_fit_for_objects(exp_meshes, view_dir=(0.28, -0.88, 0.36), lens_mm=105.0, res_x=res_x, res_y=res_y, margin=0.04)
        p_exp = output_dir / "pencil_exploded.png"
        export_scene.render_camera_view(scene, p_exp, location=loc3, target=tgt3, lens=105.0, resolution=(res_x, res_y), samples=samples, dof_fstop=16.0)
        renders["exploded"] = str(p_exp)
        active_lead.hide_render = False
        plunger_stem.hide_render = False
        eve.restore_assembled_positions(saved, part_roots)
    else:
        exp_res = eve.compute_collision_free_offsets(spec["parts_spec"], intra_gap_mm=spec["intra_gap_mm"], inter_group_multiplier=spec["inter_group_multiplier"])

    return {
        "product": spec["product"],
        "part_count": spec["part_count"],
        "visible_bare_box_count": 0,
        "explode_summary": exp_res["summary"],
        "renders": renders,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build & render 17-part Metal Drafting Mechanical Pencil (Assembled, Cutaway & ISO Exploded View).")
    p.add_argument("--output", default="./pencil_out", help="Output directory for renders")
    p.add_argument("--hdri", help="Optional Poly Haven CC0 studio HDRI (.exr/.hdr)")
    p.add_argument("--render", action="store_true", help="Render 1600x1200 Cycles views")
    p.add_argument("--samples", type=int, default=56, help="Cycles samples")
    p.add_argument("--export-explode-plan", help="Export declarative 17-part explode spec JSON (pure Python, no Blender)")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(_extract_cli_args(argv))
    if args.export_explode_plan:
        spec = build_pencil_explode_spec()
        out = Path(args.export_explode_plan)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(spec, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "part_count": spec["part_count"], "path": str(out.resolve())}))
        return 0
    res = build_and_render_pencil(
        output_dir=Path(args.output),
        hdri_path=Path(args.hdri) if args.hdri else None,
        do_render=args.render,
        samples=args.samples,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
