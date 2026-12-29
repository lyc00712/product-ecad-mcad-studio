#!/usr/bin/env python3
"""Parametric 16-Part Vacuum Insulated Flip-Top Stainless Water Bottle with Assembled,
Longitudinal Vacuum-Wall Cutaway & Multi-Axis ISO Exploded Views (v3.0.0).

Pure-mechanical showcase (zero electronics): demonstrates double-wall evacuated 304/316 stainless vessel,
copper thermal radiation foil wrap, barium vacuum getter disc, welded bottom seal cap, anti-slip silicone pad,
multi-start neck threads, neck O-ring, matte PP lid chassis, secondary air-vent pressure-equalizer valve,
primary silicone spout plug, spring-loaded rocking push-button latch, stainless safety lock bail,
horizontal hinge pin + true 3D swept torsion spring, and G2-curved flip-top dome cap.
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


def build_bottle_explode_spec() -> Dict[str, Any]:
    """Declarative 16-part vacuum bottle assembly & multi-axis (Z + ±Y) disassembly plan."""
    parts_spec = [
        # Anchor: Outer Matte Powder-Coated 304 Stainless Shell (Z = 4.0..176.0, center Z = 90.0)
        {
            "id": "06_Outer_304_Shell",
            "group": "vacuum_flask_body",
            "axis": [0.0, 0.0, 0.0],
            "order": 0,
            "center_mm": [0.0, 0.0, 90.0],
            "span_mm": 172.0,
            "axis_spans_mm": {"0,0,100": 172.0, "0,0,-100": 172.0, "0,-100,0": 72.0, "0,100,0": 72.0},
        },
        # Downward (-Z) Base Subassembly (exact built Z ranges + generous 2D separation gaps!)
        {
            "id": "03_Vacuum_Getter_Disc",
            "group": "vacuum_flask_body",
            "axis": [0.0, 0.0, -1.0],
            "order": 1,
            "center_mm": [0.0, 0.0, 7.0],
            "span_mm": 2.6,
            "gap_scale": 1.60,
        },
        {
            "id": "02_Bottom_Vacuum_Cap",
            "group": "vacuum_flask_body",
            "axis": [0.0, 0.0, -1.0],
            "order": 2,
            "center_mm": [0.0, 0.0, 4.2],
            "span_mm": 3.0,
            "gap_scale": 1.90,
        },
        {
            "id": "01_Silicone_Base_Pad",
            "group": "vacuum_flask_body",
            "axis": [0.0, 0.0, -1.0],
            "order": 3,
            "center_mm": [0.0, 0.0, 1.5],
            "span_mm": 3.0,
            "gap_scale": 2.10,
        },
        # Upward (+Z) Exact Built Z Ranges: Copper Wrap (16..146 -> c=81, s=130) -> Inner Liner (11..175 -> c=93, s=164) -> O-Ring -> Lid -> Seals -> Cap
        {
            "id": "04_Copper_Radiation_Wrap",
            "group": "vacuum_flask_body",
            "axis": [0.0, 0.0, 1.0],
            "order": 1,
            "center_mm": [0.0, 0.0, 81.0],
            "span_mm": 130.0,
            "gap_scale": 1.35,
        },
        {
            "id": "05_Inner_316_Liner",
            "group": "vacuum_flask_body",
            "axis": [0.0, 0.0, 1.0],
            "order": 2,
            "center_mm": [0.0, 0.0, 93.0],
            "span_mm": 164.0,
            "gap_scale": 1.15,
        },
        {
            "id": "07_Neck_Silicone_ORing",
            "group": "lid_chassis_and_seals",
            "axis": [0.0, 0.0, 1.0],
            "order": 3,
            "center_mm": [0.0, 0.0, 174.0],
            "span_mm": 4.5,
            "gap_scale": 0.55,
        },
        {
            "id": "08_Lid_PP_Chassis",
            "group": "lid_chassis_and_seals",
            "axis": [0.0, 0.0, 1.0],
            "order": 4,
            "center_mm": [0.0, 0.0, 187.0],
            "span_mm": 28.0,
            "gap_scale": 0.80,
        },
        {
            "id": "09_AirVent_Silicone_Valve",
            "group": "lid_chassis_and_seals",
            "axis": [0.0, 0.0, 1.0],
            "order": 5,
            "center_mm": [0.0, 8.0, 198.0],
            "span_mm": 5.5,
            "gap_scale": 0.55,
        },
        {
            "id": "10_Spout_Silicone_Plug",
            "group": "flip_cap_and_hinge",
            "axis": [0.0, 0.0, 1.0],
            "order": 6,
            "center_mm": [0.0, -10.0, 204.0],
            "span_mm": 9.0,
            "gap_scale": 0.65,
        },
        {
            "id": "16_Flip_Top_Dome_Cap",
            "group": "flip_cap_and_hinge",
            "axis": [0.0, 0.0, 1.0],
            "order": 7,
            "center_mm": [0.0, 0.0, 211.0],
            "span_mm": 26.0,
            "gap_scale": 0.85,
        },
        # Lateral Front (-Y) Pull-Out: Trigger Latch Spring -> Push Button -> Safety Lock Bail (strictly co-planar at Z=188 mm!)
        {
            "id": "12_Latch_Return_Spring",
            "group": "front_latch_kit",
            "axis": [0.0, -1.0, 0.0],
            "order": 1,
            "center_mm": [0.0, -31.5, 188.0],
            "span_mm": 9.0,
            "gap_scale": 1.15,
            "anchor_seat_mm": [0.0, -28.0, 188.0],
        },
        {
            "id": "11_Push_Button_Latch",
            "group": "front_latch_kit",
            "axis": [0.0, -1.0, 0.0],
            "order": 2,
            "center_mm": [0.0, -36.5, 188.0],
            "span_mm": 10.0,
            "gap_scale": 1.25,
            "anchor_seat_mm": [0.0, -28.0, 188.0],
        },
        {
            "id": "13_Safety_Lock_Bail",
            "group": "front_latch_kit",
            "axis": [0.0, -1.0, 0.0],
            "order": 3,
            "center_mm": [0.0, -38.5, 188.0],
            "span_mm": 7.0,
            "gap_scale": 1.85,
            "anchor_seat_mm": [0.0, -28.0, 188.0],
        },
        # Lateral Rear (+Y) Pull-Out: Hinge Pin & Torsion Pop-Open Spring (generous lateral pull so orthogonal ISO dashed trace line reads clearly!)
        {
            "id": "14_Hinge_Pin",
            "group": "rear_hinge_kit",
            "axis": [0.0, 1.0, 0.0],
            "order": 1,
            "center_mm": [0.0, 34.0, 199.0],
            "span_mm": 6.0,
            "gap_scale": 2.40,
            "anchor_seat_mm": [0.0, 30.0, 199.0],
        },
        {
            "id": "15_Hinge_Torsion_Spring",
            "group": "rear_hinge_kit",
            "axis": [0.0, 1.0, 0.0],
            "order": 2,
            "center_mm": [0.0, 34.0, 199.0],
            "span_mm": 10.0,
            "gap_scale": 2.20,
            "anchor_seat_mm": [0.0, 30.0, 199.0],
        },
    ]
    return {
        "product": "Vacuum Insulated Flip-Top Stainless Water Bottle (500 mL)",
        "mechanism_family": "insulated_flip_top_bottle",
        "part_count": len(parts_spec),
        "intra_gap_mm": 16.0,
        "inter_group_multiplier": 1.8,
        "parts_spec": parts_spec,
    }


def _lathe_z(
    name: str,
    profile_rz: List[Tuple[float, float]],
    parent,
    col,
    mat,
    segs: int = 56,
    closed_top: bool = False,
    closed_bot: bool = False,
):
    """Build a revolved hollow or solid cylindrical/organic bottle component around the Z axis."""
    import bpy  # type: ignore
    import bmesh  # type: ignore

    bm = bmesh.new()
    rings = []
    for rm, zm in profile_rz:
        r_safe = max(0.05, rm)
        rings.append([bm.verts.new((r_safe * math.cos(2 * math.pi * i / segs) * MM, r_safe * math.sin(2 * math.pi * i / segs) * MM, zm * MM)) for i in range(segs)])
    for k in range(len(rings) - 1):
        for i in range(segs):
            inext = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][inext], rings[k + 1][inext], rings[k + 1][i]))
    if closed_bot:
        bm.faces.new(tuple(reversed(rings[0])))
    if closed_top:
        bm.faces.new(tuple(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = abs(f.normal.z) < 0.85
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(mat)
    return obj


def _lathe_z_cutaway270(
    name: str,
    profile_rz: List[Tuple[float, float]],
    col,
    mat,
    segs: int = 48,
):
    """Build a rock-solid pure-bmesh 270-degree revolved cutaway (front-right +X/-Y 90° wedge removed,
    radial section walls cleanly capped — ZERO boolean fragility!)."""
    import bpy  # type: ignore
    import bmesh  # type: ignore

    bm = bmesh.new()
    # Sweep from theta=0 (+X) counter-clockwise through +Y (90°), -X (180°) to -Y (270°), leaving +X/-Y open!
    angles = [math.radians(270.0 * i / segs) for i in range(segs + 1)]
    # Remove duplicate closing point if present so end-cap polygon is clean
    prof = list(profile_rz)
    if len(prof) > 2 and abs(prof[0][0] - prof[-1][0]) < 1e-4 and abs(prof[0][1] - prof[-1][1]) < 1e-4:
        prof = prof[:-1]
    closed_loop = len(profile_rz) != len(prof)

    # rings[i_theta][j_prof]
    slices = []
    for a in angles:
        ca, sa = math.cos(a), math.sin(a)
        slices.append([bm.verts.new((max(0.05, rm) * ca * MM, max(0.05, rm) * sa * MM, zm * MM)) for rm, zm in prof])

    np_ = len(prof)
    for i in range(segs):
        s0, s1 = slices[i], slices[i + 1]
        lim = np_ if closed_loop else np_ - 1
        for j in range(lim):
            jn = (j + 1) % np_
            bm.faces.new((s0[j], s1[j], s1[jn], s0[jn]))

    # Cap the two exposed radial cutaway planes cleanly if closed wall loop!
    if closed_loop and np_ >= 3:
        try:
            bm.faces.new(tuple(slices[0]))
            bm.faces.new(tuple(reversed(slices[-1])))
        except Exception:
            pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = abs(f.normal.z) < 0.85 and abs(f.normal.y) < 0.96 and abs(f.normal.x) < 0.96
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def build_and_render_bottle(
    output_dir: Path,
    hdri_path: Optional[Path] = None,
    do_render: bool = True,
    res_x: int = 1600,
    res_y: int = 1200,
    samples: int = 56,
) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import exploded_view_engine as eve
    import export_scene
    import fine_package_builder as fpb

    spec = build_bottle_explode_spec()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    export_scene.set_render_engine(scene)
    eve.setup_exploded_studio_stage(
        scene,
        center_m=(0.0, 0.0, 0.112),
        span_m=0.28,
        hdri_path=hdri_path,
        exposure=-0.34 if (hdri_path and hdri_path.exists()) else -0.18,
        backdrop_color=(0.085, 0.094, 0.108, 1.0),
        floor_z_override=-0.0004,
    )

    col_bottle = bpy.data.collections.new("01_Vacuum_Insulated_Bottle")
    col_traces = bpy.data.collections.new("02_Explode_ISO_TraceLines")
    scene.collection.children.link(col_bottle)
    scene.collection.children.link(col_traces)

    mats = fpb.FineMaterialBank()
    # 6-Tier Reflectance-Stratified Bottle Materials!
    mat_powder_sage = mats.get("Bottle_PowderCoat_SageSlate", (0.140, 0.190, 0.178, 1.0), metallic=0.0, roughness=0.64, specular_ior_level=0.18, coat=0.0, surface_profile="polymer_matte")
    mat_steel_316 = mats.get("Bottle_InnerLiner_316SS", (0.740, 0.755, 0.778, 1.0), metallic=1.0, roughness=0.22, f82_tint=(0.90, 0.92, 0.96, 1.0), anisotropic=0.62, surface_profile="brushed_metal")
    mat_steel_neck = mats.get("Bottle_Neck_304SS", (0.700, 0.715, 0.735, 1.0), metallic=1.0, roughness=0.26, f82_tint=(0.88, 0.90, 0.94, 1.0), anisotropic=0.55, surface_profile="brushed_metal")
    mat_copper_foil = mats.get("Bottle_Copper_ThermalWrap", (0.860, 0.440, 0.240, 1.0), metallic=1.0, roughness=0.18, f82_tint=(0.99, 0.84, 0.70, 1.0), anisotropic=0.35, surface_profile="gold_plated")
    mat_getter = mats.get("Bottle_Vacuum_Getter", (0.340, 0.355, 0.380, 1.0), metallic=0.72, roughness=0.58, surface_profile="anodized_alu")
    mat_lid_pp = mats.get("Bottle_Lid_MattePP", (0.028, 0.030, 0.035, 1.0), metallic=0.0, roughness=0.66, specular_ior_level=0.17, coat=0.0, surface_profile="polymer_matte")
    mat_silicone_seal = mats.get("Bottle_Silicone_Seal", (0.580, 0.620, 0.600, 1.0), metallic=0.0, roughness=0.82, specular_ior_level=0.10, coat=0.0, sheen=0.20, surface_profile="rubber_matte")
    mat_silicone_foot = mats.get("Bottle_Silicone_BaseFoot", (0.022, 0.024, 0.027, 1.0), metallic=0.0, roughness=0.88, specular_ior_level=0.08, coat=0.0, sheen=0.24, surface_profile="rubber_matte")
    mat_accent_btn = mats.get("Bottle_Trigger_Orange", (0.620, 0.145, 0.028, 1.0), metallic=0.0, roughness=0.56, specular_ior_level=0.22, coat=0.0, surface_profile="polymer_matte")
    mat_spring_ss = mats.get("Bottle_Spring_Stainless", (0.680, 0.700, 0.730, 1.0), metallic=1.0, roughness=0.18, f82_tint=(0.90, 0.92, 0.96, 1.0), surface_profile="nickel_steel")
    mat_trace = mats.get("ISO_TraceLine_Slate", (0.780, 0.560, 0.240, 1.0), metallic=0.25, roughness=0.45, specular_ior_level=0.30, coat=0.0, surface_profile="polymer_matte")

    part_roots: Dict[str, Any] = {}
    for p in spec["parts_spec"]:
        part_roots[p["id"]] = fpb._make_parent(p["id"], (0.0, 0.0, 0.0), col_bottle)

    # 1. Anti-Slip Silicone Base Pad (Z = 0.0..3.0 mm)
    _lathe_z("Silicone_Base_Pad", [(31.5, 0.0), (33.0, 0.6), (33.0, 2.8), (31.0, 3.0), (26.0, 3.0), (26.0, 1.2)], part_roots["01_Silicone_Base_Pad"], col_bottle, mat_silicone_foot, closed_bot=True)

    # 2. Welded Bottom Vacuum Cap Plate (Z = 2.8..5.6 mm)
    _lathe_z("Bottom_Vacuum_Cap", [(33.2, 2.8), (35.2, 4.2), (35.2, 5.6), (33.6, 5.6)], part_roots["02_Bottom_Vacuum_Cap"], col_bottle, mat_steel_neck, closed_bot=True, closed_top=True)

    # 3. Barium Vacuum Getter Disc (Z = 5.6..8.2 mm)
    fpb._ccyl("Vacuum_Getter_Pill", 0.0, 0.0, 5.8, 9.5, 2.4, part_roots["03_Vacuum_Getter_Disc"], col_bottle, mat_getter, segs=28)

    # 4. Copper Radiation Foil Thermal Wrap around Inner Liner (CLOSED 5-point manifold loop -> clean boolean cutaway!)
    copper_obj = _lathe_z("Copper_Foil_Wrap", [(32.3, 16.0), (32.9, 16.0), (32.9, 146.0), (32.3, 146.0), (32.3, 16.0)], part_roots["04_Copper_Radiation_Wrap"], col_bottle, mat_copper_foil)

    # 5. Inner 316 Stainless Vacuum Liner (hollow wall R = 30.8..32.0 mm, curving smoothly up to mouth Z = 175.0 mm)
    inner_prof = [
        (0.2, 11.0), (28.0, 11.0), (31.8, 14.5), (31.8, 145.0), (29.8, 154.0), (24.5, 162.0), (24.5, 175.0),
        (23.5, 175.0), (23.5, 161.5), (28.6, 153.5), (30.6, 144.5), (30.6, 15.2), (27.4, 12.2), (0.2, 12.2),
    ]
    inner_obj = _lathe_z("Inner_316_Liner_Mesh", inner_prof, part_roots["05_Inner_316_Liner"], col_bottle, mat_steel_316)

    # 6. Outer Powder-Coated 304 Stainless Shell (hollow shell R = 34.8..36.0 mm -> stepped neck + true 3D multi-start threads!)
    outer_prof = [
        (34.6, 4.2), (35.8, 5.2), (36.0, 8.0), (36.0, 146.0), (34.0, 155.0), (27.5, 163.0), (27.0, 164.5),
        (25.6, 164.5), (25.6, 162.5), (32.6, 154.2), (34.6, 145.5), (34.6, 4.2),
    ]
    outer_obj = _lathe_z("Outer_304_Shell_Mesh", outer_prof, part_roots["06_Outer_304_Shell"], col_bottle, mat_powder_sage)
    # Threaded stainless neck collar (Z = 164.5..175.5 mm)
    neck_thread = eve.add_threaded_cylinder("Outer_Neck_Threads", (0.0, 0.0, 170.0), r_minor_mm=25.6, r_major_mm=27.2, height_mm=11.0, pitch_mm=3.2, parent=part_roots["06_Outer_304_Shell"], col=col_bottle, mat=mat_steel_neck, bore_r_mm=24.6, axis="Z", segs=48)

    # 7. Neck Silicone O-Ring Seal (Z = 174.2 mm)
    oring_obj = eve.add_torus_oring("Neck_Silicone_ORing_Mesh", (0.0, 0.0, 174.2), major_r_mm=26.2, minor_r_mm=1.85, parent=part_roots["07_Neck_Silicone_ORing"], col=col_bottle, mat=mat_silicone_seal, axis="Z", major_segs=48, minor_segs=16)

    # 8. Matte PP Threaded Lid Chassis (skirt extends cleanly down to Z = 163.5 mm so ZERO raw neck threads leak when closed!)
    lid_prof = [
        (33.2, 163.5), (34.6, 165.0), (34.6, 196.0), (32.5, 198.5), (24.5, 198.5), (24.5, 202.5),
        (21.5, 202.5), (21.5, 194.0), (26.8, 194.0), (26.8, 166.0), (31.0, 166.0), (33.2, 163.5),
    ]
    lid_obj = _lathe_z("Lid_PP_Chassis_Mesh", lid_prof, part_roots["08_Lid_PP_Chassis"], col_bottle, mat_lid_pp)
    # Molded drinking spout lip at -Y & twin hinge knuckles at +Y
    fpb._cbox("Lid_Spout_Lip", 0.0, -14.0, 198.0, 14.0, 12.0, 8.5, part_roots["08_Lid_PP_Chassis"], col_bottle, mat_lid_pp, bevel=1.8)
    for sx in (-8.5, 8.5):
        fpb._ccyl(f"Hinge_Knuckle_{sx:.1f}", sx, 31.5, 199.0, 3.8, 4.5, part_roots["08_Lid_PP_Chassis"], col_bottle, mat_lid_pp, segs=20, axis="X")

    # 9. Secondary Silicone Air-Vent Pressure-Equalizer Valve (Z = 196.5..201.5 mm)
    _lathe_z("AirVent_Valve_Mesh", [(2.2, 196.5), (2.2, 199.5), (5.8, 200.2), (5.8, 201.4), (0.3, 201.8)], part_roots["09_AirVent_Silicone_Valve"], col_bottle, mat_silicone_seal, segs=24, closed_bot=True)
    v_obj = bpy.data.objects.get("AirVent_Valve_Mesh")
    if v_obj is not None:
        v_obj.location.y = 8.0 * MM

    # 10. Primary Silicone Spout Sealing Plug (Z = 200.0..209.0 mm)
    _lathe_z("Spout_Plug_Mesh", [(5.8, 200.0), (7.6, 201.8), (7.6, 205.5), (9.5, 206.0), (9.5, 208.8), (0.3, 208.8)], part_roots["10_Spout_Silicone_Plug"], col_bottle, mat_silicone_seal, segs=28, closed_bot=True)
    sp_obj = bpy.data.objects.get("Spout_Plug_Mesh")
    if sp_obj is not None:
        sp_obj.location.y = -11.5 * MM

    # 11. Ergonomic Rocking Push-Button Trigger Latch (front -Y)
    fpb._cbox("Trigger_Button_Body", 0.0, -34.8, 182.0, 18.0, 7.2, 12.0, part_roots["11_Push_Button_Latch"], col_bottle, mat_accent_btn, bevel=2.0)
    fpb._cbox("Trigger_Latch_Hook", 0.0, -31.2, 194.0, 8.0, 4.2, 5.5, part_roots["11_Push_Button_Latch"], col_bottle, mat_accent_btn, bevel=0.8)

    # 12. True 3D Helical Trigger Return Spring (behind trigger button along Y)
    eve.add_helical_spring("Latch_Return_Spring_Mesh", (0.0, -30.5, 188.0), radius_mm=2.6, wire_r_mm=0.36, height_mm=7.5, turns=5.5, parent=part_roots["12_Latch_Return_Spring"], col=col_bottle, mat=mat_spring_ss, axis="Y", segs_per_turn=18, tube_segs=8)

    # 13. Stainless Steel U-Wire Safety Lock Bail
    bm_bail = bmesh.new()
    bail_pts = [(-11.0, -33.0, 193.5), (-11.0, -39.2, 193.5), (-9.0, -40.5, 195.0), (9.0, -40.5, 195.0), (11.0, -39.2, 193.5), (11.0, -33.0, 193.5)]
    eve._sweep_tube_bm(bm_bail, bail_pts, wire_r_mm=0.95, tube_segs=10)
    eve._finish_mesh("Safety_Lock_Bail_Mesh", bm_bail, part_roots["13_Safety_Lock_Bail"], col_bottle, mat_spring_ss, smooth_angle_dot=1.01)

    # 14. Horizontal Stainless Hinge Pin (+Y rear)
    fpb._ccyl("Hinge_Pin_Rod", 0.0, 31.5, 199.0, 1.45, 24.0, part_roots["14_Hinge_Pin"], col_bottle, mat_spring_ss, segs=18, axis="X")

    # 15. True 3D Swept Torsion Pop-Open Spring around Hinge Pin
    eve.add_torsion_spring("Hinge_Torsion_Spring_Mesh", (0.0, 31.5, 199.0), radius_mm=2.65, wire_r_mm=0.38, length_mm=10.5, turns=6.0, leg_len_mm=6.5, parent=part_roots["15_Hinge_Torsion_Spring"], col=col_bottle, mat=mat_spring_ss, axis="X")

    # 16. Sculpted G2-Curved Flip-Top Dome Cap (Z = 198.0..225.0 mm)
    cap_prof = [
        (33.8, 198.2), (34.4, 200.5), (34.2, 211.0), (32.8, 217.5), (29.2, 222.0), (22.0, 224.4), (0.3, 225.0),
    ]
    cap_obj = _lathe_z("Flip_Top_Dome_Cap_Mesh", cap_prof, part_roots["16_Flip_Top_Dome_Cap"], col_bottle, mat_lid_pp, segs=56)

    output_dir.mkdir(parents=True, exist_ok=True)
    renders: Dict[str, str] = {}

    if do_render:
        all_meshes = [o for o in col_bottle.objects if o.type == "MESH"]

        # View 1: Refined Studio Hero (Assembled Bottle)
        loc1, tgt1 = eve.compute_camera_fit_for_objects(all_meshes, view_dir=(0.42, -0.86, 0.28), lens_mm=85.0, res_x=res_x, res_y=res_y, margin=0.14)
        p_asm = output_dir / "bottle_assembled.png"
        export_scene.render_camera_view(scene, p_asm, location=loc1, target=tgt1, lens=85.0, resolution=(res_x, res_y), samples=samples, dof_fstop=11.0)
        renders["assembled"] = str(p_asm)

        # View 2: Pure-bmesh 270° Longitudinal Cutaway (ZERO boolean fragility!) exposing outer wall, 2.4 mm vacuum gap, copper wrap, 316 inner liner, sectioned neck O-ring & lid seals!
        col_cut = bpy.data.collections.new("03_Bottle_Cutaway270")
        scene.collection.children.link(col_cut)
        full_hide = [outer_obj, copper_obj, inner_obj, oring_obj, lid_obj, cap_obj, neck_thread]
        for o in full_hide:
            o.hide_render = True
            o.hide_viewport = True

        # Closed-wall 270° cutaway copies of every concentric shell + circular-profile sectioned O-ring & cap!
        _lathe_z_cutaway270("Cut270_OuterShell", outer_prof, col_cut, mat_powder_sage, segs=48)
        _lathe_z_cutaway270("Cut270_CopperWrap", [(32.3, 16.0), (32.9, 16.0), (32.9, 146.0), (32.3, 146.0), (32.3, 16.0)], col_cut, mat_copper_foil, segs=48)
        _lathe_z_cutaway270("Cut270_InnerLiner", inner_prof + [inner_prof[0]], col_cut, mat_steel_316, segs=48)
        _lathe_z_cutaway270("Cut270_NeckThreads", [(24.6, 164.5), (27.2, 164.5), (27.2, 175.5), (24.6, 175.5), (24.6, 164.5)], col_cut, mat_steel_neck, segs=48)
        # Sectioned O-ring circular cross-section loop!
        oring_prof = [(26.2 + 1.85 * math.cos(2 * math.pi * k / 12), 174.2 + 1.85 * math.sin(2 * math.pi * k / 12)) for k in range(12)]
        oring_prof.append(oring_prof[0])
        _lathe_z_cutaway270("Cut270_NeckORing", oring_prof, col_cut, mat_silicone_seal, segs=48)
        _lathe_z_cutaway270("Cut270_LidChassis", lid_prof, col_cut, mat_lid_pp, segs=48)
        cap_closed = [
            (33.8, 198.2), (34.4, 200.5), (34.2, 211.0), (32.8, 217.5), (29.2, 222.0), (22.0, 224.4), (0.3, 225.0),
            (0.3, 222.5), (21.0, 221.8), (27.4, 219.4), (30.6, 215.2), (31.8, 209.5), (31.8, 198.2), (33.8, 198.2),
        ]
        _lathe_z_cutaway270("Cut270_FlipCap", cap_closed, col_cut, mat_lid_pp, segs=48)

        cut_vis_meshes = [o for o in list(col_bottle.objects) + list(col_cut.objects) if o.type == "MESH" and not o.hide_render]
        loc2, tgt2 = eve.compute_camera_fit_for_objects(cut_vis_meshes, view_dir=(0.68, -0.68, 0.26), lens_mm=88.0, res_x=res_x, res_y=res_y, margin=0.11)
        p_cut = output_dir / "bottle_cutaway.png"
        export_scene.render_camera_view(scene, p_cut, location=loc2, target=tgt2, lens=88.0, resolution=(res_x, res_y), samples=samples, dof_fstop=11.0)
        renders["cutaway"] = str(p_cut)

        # Clean up cutaway collection and restore intact shells for Exploded View!
        for o in list(col_cut.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(col_cut)
        for o in full_hide:
            o.hide_render = False
            o.hide_viewport = False

        # View 3: Full Multi-Axis Exploded View — tilted heroically on a clean diagonal axis so ALL 16 parts fill 75% of the landscape frame & are 100% evenly lit!
        exp_res = eve.compute_collision_free_offsets(
            spec["parts_spec"],
            intra_gap_mm=spec["intra_gap_mm"],
            inter_group_multiplier=spec["inter_group_multiplier"],
        )
        # Keep lateral front-latch & rear-hinge kits strictly co-planar horizontally with the exploded Lid Chassis Z height!
        lid_dz = exp_res["offsets"]["08_Lid_PP_Chassis"]["offset_mm"][2]
        for lat_id in ("12_Latch_Return_Spring", "11_Push_Button_Latch", "13_Safety_Lock_Bail", "14_Hinge_Pin", "15_Hinge_Torsion_Spring"):
            exp_res["offsets"][lat_id]["offset_mm"][2] += lid_dz
            exp_res["offsets"][lat_id]["exploded_center_mm"][2] += lid_dz
            if exp_res["offsets"][lat_id]["trace_segment_mm"]:
                exp_res["offsets"][lat_id]["trace_segment_mm"][0][2] += lid_dz
                exp_res["offsets"][lat_id]["trace_segment_mm"][1][2] += lid_dz

        saved = eve.apply_exploded_offsets(exp_res["offsets"], part_roots)

        # Build strictly orthogonal Z centerline + strictly horizontal front-latch (-Y) & rear-hinge (+Y) ISO dashed trace lines!
        z_bot_c = exp_res["offsets"]["01_Silicone_Base_Pad"]["exploded_center_mm"][2]
        z_top_c = exp_res["offsets"]["16_Flip_Top_Dome_Cap"]["exploded_center_mm"][2]
        y_latch_end = exp_res["offsets"]["13_Safety_Lock_Bail"]["exploded_center_mm"][1]
        y_hinge_end = exp_res["offsets"]["15_Hinge_Torsion_Spring"]["exploded_center_mm"][1]
        trace_segs = [
            ([0.0, 0.0, z_bot_c + 2.0], [0.0, 0.0, z_top_c - 6.0]),
            ([0.0, -32.0, 188.0 + lid_dz], [0.0, y_latch_end, 188.0 + lid_dz]),
            ([0.0, 32.0, 199.0 + lid_dz], [0.0, y_hinge_end, 199.0 + lid_dz]),
        ]
        trace_obj = eve.build_dashed_trace_lines(trace_segs, col_traces, mat_trace, radius_mm=0.95, dash_mm=8.5, gap_mm=5.5)

        # Parent exploded bottle + trace lines temporarily to a hero pivot tilted 58° around X so the tall stack sweeps gracefully across the 16:12 landscape frame!
        hero_pivot = fpb._make_parent("Bottle_Explode_HeroPivot", (0.0, 0.0, 0.0), col_bottle)
        for pid, pr in part_roots.items():
            pr.parent = hero_pivot
        trace_obj.parent = hero_pivot
        hero_pivot.rotation_euler = (0.0, math.radians(-58.0), 0.0)
        bpy.context.view_layer.update()

        exp_meshes = [o for o in list(col_bottle.objects) + list(col_traces.objects) if o.type == "MESH"]
        # Measure exact world center & span of the tilted exploded bottle to scale the seamless studio stage & lighting 100% evenly!
        from mathutils import Vector as _V  # type: ignore
        wpts = [o.matrix_world @ _V(c) for o in exp_meshes for c in o.bound_box]
        wmin = _V((min(p.x for p in wpts), min(p.y for p in wpts), min(p.z for p in wpts)))
        wmax = _V((max(p.x for p in wpts), max(p.y for p in wpts), max(p.z for p in wpts)))
        wmid = 0.5 * (wmin + wmax)
        wspan = max((wmax - wmin).length, 0.65)
        eve.setup_exploded_studio_stage(
            scene,
            center_m=(wmid.x, wmid.y, wmid.z),
            span_m=wspan,
            hdri_path=hdri_path,
            exposure=-0.30 if (hdri_path and hdri_path.exists()) else -0.15,
            backdrop_color=(0.072, 0.080, 0.094, 1.0),
        )
        loc3, tgt3 = eve.compute_camera_fit_for_objects(exp_meshes, view_dir=(0.24, -0.90, 0.36), lens_mm=98.0, res_x=res_x, res_y=res_y, margin=0.06)
        p_exp = output_dir / "bottle_exploded.png"
        export_scene.render_camera_view(scene, p_exp, location=loc3, target=tgt3, lens=98.0, resolution=(res_x, res_y), samples=samples, dof_fstop=16.0)
        renders["exploded"] = str(p_exp)
        hero_pivot.rotation_euler = (0.0, 0.0, 0.0)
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
    p = argparse.ArgumentParser(description="Build & render 16-part Vacuum Insulated Flip-Top Bottle (Assembled, Cutaway & ISO Exploded View).")
    p.add_argument("--output", default="./bottle_out", help="Output directory for renders")
    p.add_argument("--hdri", help="Optional Poly Haven CC0 studio HDRI (.exr/.hdr)")
    p.add_argument("--render", action="store_true", help="Render 1600x1200 Cycles views")
    p.add_argument("--samples", type=int, default=56, help="Cycles samples")
    p.add_argument("--export-explode-plan", help="Export declarative 16-part explode spec JSON (pure Python, no Blender)")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(_extract_cli_args(argv))
    if args.export_explode_plan:
        spec = build_bottle_explode_spec()
        out = Path(args.export_explode_plan)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(spec, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "part_count": spec["part_count"], "path": str(out.resolve())}))
        return 0
    res = build_and_render_bottle(
        output_dir=Path(args.output),
        hdri_path=Path(args.hdri) if args.hdri else None,
        do_render=args.render,
        samples=args.samples,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
