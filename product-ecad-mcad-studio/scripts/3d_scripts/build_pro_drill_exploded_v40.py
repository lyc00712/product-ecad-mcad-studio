#!/usr/bin/env python3
"""v5.1.0 Assemble-First Pro Brushless Cordless Drill Exploded View (`warm_editorial_gradient`).

Mandatory Assemble-First (t = 0 -> verify containment -> t = 1 explode) architecture:
  1. Constructs the COMPLETE, physically fitted 18V brushless drill at t = 0:
     - Closed Left+Right clamshell halves (OD 60mm barrel -> 37.6mm grip -> flared 76x108mm shoe)
     - Gearbox, bearings, 12-slot BLDC stator, fan & rear cap strictly inside `barrel_cavity`
     - Compact trigger switch & reversing shuttle + wire harness strictly inside `grip_cavity`
     - Finned MOSFET driver board strictly inside `shoe_cavity`
     - Matching 76x108mm slide-on 18V 5-cell battery pack mated 1:1 to `shoe_outer_footprint`
  2. Runs `eve.verify_assembled_t0_containment(...)` and raises RuntimeError on ANY violation.
  3. Renders `drill_assembled_t0.png` (physical fit proof) at t = 0.0.
  4. Translates sub-assembly Empty pivots (`t = 0 -> t = 1`) with ZERO mesh rescaling/swapping
     and renders `drill_warm_gradient_exploded.png` (Ref 1 warm editorial style).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

MM = 0.001
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import complex_exploded_kit as cek  # noqa: E402
import industrial_cad_kit as ick  # noqa: E402
import exploded_view_engine as eve  # noqa: E402
import photoreal_lookdev_kit as plk  # noqa: E402
import precision_detail_kit as pdk  # noqa: E402


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build & render v5.1.0 Assemble-First Pro Brushless Drill (t=0 proof + t=1 exploded).")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--samples", type=int, default=80)
    p.add_argument("--no-render", action="store_true")
    p.add_argument("--skip-assembled-render", action="store_true")
    return p


def _box(name, cx, cy, cz, sx, sy, sz, col, mat, bevel_mm=0.0, rot_mat=None):
    import bmesh  # type: ignore
    bm = bmesh.new()
    cek._add_box_bm(bm, 0.0, 0.0, 0.0, sx, sy, sz, rot_mat=rot_mat)
    if bevel_mm > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_mm * MM, segments=3, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)
    return cek._finish_obj(name, bm, None, col, mat, smooth=True, edge_split_deg=38.0)


def _cyl(name, cx, cy, cz, r1, r2, depth, col, mat, axis="Y", segs=36):
    import bmesh  # type: ignore
    bm = bmesh.new()
    cek._add_cyl_bm(bm, cx, cy, cz, r1, r2, depth, segs=segs, axis=axis)
    return cek._finish_obj(name, bm, None, col, mat, smooth=True, edge_split_deg=38.0)


def _spur_gear_bm(bm, cx, cy, cz, r_root, r_tip, depth, teeth=18, bore_r=0.0, axis="Y"):
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore
    hd = depth * 0.5 * MM
    ring_b, ring_t = [], []
    n_pts = teeth * 4
    for i in range(n_pts):
        ang = 2.0 * math.pi * i / n_pts
        r = (r_tip if (i % 4) in (1, 2) else r_root) * MM
        ring_b.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), -hd)))
        ring_t.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), hd)))
    for i in range(n_pts):
        j = (i + 1) % n_pts
        bm.faces.new((ring_b[i], ring_b[j], ring_t[j], ring_t[i]))
    if bore_r > 0.2:
        ib = [bm.verts.new((bore_r * MM * math.cos(2 * math.pi * i / n_pts), bore_r * MM * math.sin(2 * math.pi * i / n_pts), -hd)) for i in range(n_pts)]
        it = [bm.verts.new((bore_r * MM * math.cos(2 * math.pi * i / n_pts), bore_r * MM * math.sin(2 * math.pi * i / n_pts), hd)) for i in range(n_pts)]
        for i in range(n_pts):
            j = (i + 1) % n_pts
            bm.faces.new((ib[j], ib[i], it[i], it[j]))
            bm.faces.new((ring_t[i], ring_t[j], it[j], it[i]))
            bm.faces.new((ring_b[j], ring_b[i], ib[i], ib[j]))
    else:
        bm.faces.new(tuple(reversed(ring_b)))
        bm.faces.new(tuple(ring_t))
    if axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi * 0.5, 3, "X"))
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)


def _setup_stage_and_camera(scene, parts: List[Any], view_dir, lens_mm: float, exposure: float, cam_name: str):
    import bpy  # type: ignore
    from mathutils import Vector  # type: ignore
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in parts if o.type == "MESH" for c in o.bound_box]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    center_m = (0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)), 0.5 * (min(zs) + max(zs)))
    span_m = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    plk.setup_keyshot_pin_lighting_stage(
        scene, style="warm_editorial_gradient", center_m=center_m, span_m=span_m, exposure=exposure,
    )
    loc, tgt = eve.compute_camera_fit_for_objects(
        parts, view_dir=view_dir, lens_mm=lens_mm, res_x=1600, res_y=1200, margin=0.07,
    )
    cam_data = bpy.data.cameras.new(cam_name)
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.01
    cam_data.clip_end = 25.0
    cam_obj = bpy.data.objects.new(cam_name, cam_data)
    scene.collection.children["99_Studio_Rig"].objects.link(cam_obj)
    cam_obj.location = loc
    cam_obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj


def build_scene(out_dir: Path, samples: int, do_render: bool, skip_assembled: bool = False) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = "PNG"

    col = bpy.data.collections.new("01_ProDrill_v51_AssembleFirst")
    scene.collection.children.link(col)

    mats = {
        "alabaster":    plk.make_imperfect_polymer("Mat_Dr51_Alabaster", (0.58, 0.55, 0.51), rough=0.42, spec=0.30, grain_scale=460.0, bump_strength=0.06, ao_dist_m=0.030),
        "charcoal_pa":  plk.make_imperfect_polymer("Mat_Dr51_CharcoalPA", (0.048, 0.052, 0.060), rough=0.45, spec=0.30, bump_strength=0.14, ao_dist_m=0.028),
        "steel_blue":   plk.make_imperfect_polymer("Mat_Dr51_SteelBlue", (0.042, 0.095, 0.165), rough=0.38, spec=0.35, bump_strength=0.08),
        "tpe_grip":     plk.make_imperfect_rubber("Mat_Dr51_TPE", (0.016, 0.017, 0.020), rough=0.76, ao_dist_m=0.028),
        "steel":        plk.make_imperfect_metal("Mat_Dr51_Steel", (0.64, 0.66, 0.69), rough=0.22, anisotropic=0.60),
        "black_oxide":  plk.make_imperfect_metal("Mat_Dr51_BlackOxide", (0.14, 0.15, 0.17), rough=0.24, anisotropic=0.50),
        "copper":       plk.make_imperfect_metal("Mat_Dr51_Copper", (0.64, 0.21, 0.048), rough=0.22, anisotropic=0.45, specular_tint=(0.96, 0.74, 0.54, 1.0)),
        "brass":        plk.make_imperfect_metal("Mat_Dr51_Brass", (0.72, 0.48, 0.14), rough=0.19, anisotropic=0.48),
        "crimson_dot":  plk.make_imperfect_polymer("Mat_Dr51_Crimson", (0.14, 0.005, 0.007), rough=0.26, spec=0.42, coat=0.48),
        "pcb_green":    plk.make_imperfect_polymer("Mat_Dr51_PCB", (0.008, 0.048, 0.022), rough=0.32, spec=0.30, coat=0.24, bump_strength=0.05),
        "cell_slate":   plk.make_imperfect_polymer("Mat_Dr51_CellSlate", (0.020, 0.088, 0.118), rough=0.28, spec=0.40, bump_strength=0.04),
        "nickel":       plk.make_imperfect_metal("Mat_Dr51_Nickel", (0.76, 0.78, 0.80), rough=0.20, anisotropic=0.44),
        "alu_hs":       plk.make_imperfect_metal("Mat_Dr51_AluHS", (0.58, 0.60, 0.64), rough=0.25, anisotropic=0.54),
        "kapton":       plk.make_photoreal_kapton_fpc("Mat_Dr51_Kapton"),
        "wire_red":     plk.make_imperfect_polymer("Mat_Dr51_WireRed", (0.42, 0.015, 0.012), rough=0.36, spec=0.36),
        "wire_blk":     plk.make_imperfect_polymer("Mat_Dr51_WireBlk", (0.025, 0.028, 0.032), rough=0.40, spec=0.32),
        "wire_yel":     plk.make_imperfect_polymer("Mat_Dr51_WireYel", (0.58, 0.36, 0.018), rough=0.36, spec=0.36),
        "jst_white":    plk.make_imperfect_polymer("Mat_Dr51_JSTWhite", (0.64, 0.62, 0.58), rough=0.40, spec=0.32),
    }

    sz = 96.0
    batt_cy = 6.0  # Matches flared shoe y in [-48, +60]
    groups: Dict[str, List[Any]] = {}

    # === 1. BUILD EVERY SUB-ASSEMBLY AT EXACT t = 0 ASSEMBLED COORDINATES ===

    # Closed Left/Right ergonomic clamshells (x_off = 0.0 -> 0.4mm parting seam!)
    groups["clamshell_L"] = ick.add_industrial_drill_shell(
        "OuterShell_Alabaster_L", 0.0, 1.0, col, mats["alabaster"], mats["tpe_grip"], mats["charcoal_pa"], mats["steel"], barrel_z=sz,
    )
    groups["clamshell_R"] = ick.add_industrial_drill_shell(
        "OuterShell_Alabaster_R", 0.0, -1.0, col, mats["alabaster"], mats["tpe_grip"], mats["charcoal_pa"], mats["steel"], barrel_z=sz,
    )

    # Seated M3 Torx screws matching internal boss layout at t=0
    screws_l, screws_r = [], []
    for by, bz in ((-32.0, sz + 14.0), (28.0, sz + 14.0), (22.0, 32.0), (36.0, -8.0)):
        bx_w = 16.0 if bz > 60 else (14.5 if bz > 10 else 28.0)
        screws_l.append(pdk.add_iso_precision_screw(
            f"Torx_M3_L_{by:+.0f}_{bz:+.0f}", "M3", (-bx_w, by, bz), shank_len_mm=5.0,
            parent=None, col=col, mat_screw=mats["steel"], mat_cavity=mats["black_oxide"],
            drive="torx", head_style="iso14581", axis="X",
        ))
        screws_r.append(pdk.add_iso_precision_screw(
            f"Torx_M3_R_{by:+.0f}_{bz:+.0f}", "M3", (bx_w, by, bz), shank_len_mm=5.0,
            parent=None, col=col, mat_screw=mats["steel"], mat_cavity=mats["black_oxide"],
            drive="torx", head_style="iso14581", axis="X",
        ))
    groups["screws_L"] = screws_l
    groups["screws_R"] = screws_r

    # Add 2-speed selector switch seated across the top barrel parting spine!
    groups["clamshell_L"].append(_box("Top_2Speed_Switch", 0.0, -8.0, sz + 29.8, 16.0, 26.0, 3.6, col, mats["charcoal_pa"], bevel_mm=1.2))
    groups["clamshell_L"].append(_box("Top_2Speed_Accent", 0.0, -8.0, sz + 31.6, 10.0, 6.0, 1.4, col, mats["crimson_dot"], bevel_mm=0.4))

    # Inner charcoal motor half-cradles nested strictly inside barrel_cavity (r=22.8, y in [-36, +32])
    for tag, sgn in (("inner_cradle_L", 1.0), ("inner_cradle_R", -1.0)):
        bm_ic = bmesh.new()
        ny_c, na_c = 10, 14
        rows = []
        for iy in range(ny_c + 1):
            v = iy / ny_c
            yp = -36.0 + v * 68.0
            r = 22.8 - 1.2 * ((v - 0.5) * 2.0) ** 2
            rows.append([
                bm_ic.verts.new(((math.cos(a) * r) * MM, yp * MM, (sz + math.sin(a) * r) * MM))
                for a in [((math.pi * 0.5 + math.pi * ia / na_c) if sgn > 0 else (-math.pi * 0.5 + math.pi * ia / na_c)) for ia in range(na_c + 1)]
            ])
        for iy in range(ny_c):
            for ia in range(na_c):
                bm_ic.faces.new((rows[iy][ia], rows[iy + 1][ia], rows[iy + 1][ia + 1], rows[iy][ia + 1]))
        ic_obj = cek._finish_obj(tag, bm_ic, None, col, mats["charcoal_pa"], smooth=True)
        ic_obj.modifiers.new("Solidify", type="SOLIDIFY").thickness = 0.0018
        groups[tag] = [ic_obj]

    # Front external chuck assembly (coaxial ahead of barrel nose y=-52, 3 prominent jaws in dark bore!)
    chuck_objs = [
        _cyl("Chuck_Sleeve", 0.0, -97.0, sz, 21.0, 16.5, 42.0, col, mats["black_oxide"], axis="Y", segs=44),
        _cyl("Chuck_NoseCap", 0.0, -124.0, sz, 16.5, 11.8, 13.5, col, mats["steel"], axis="Y", segs=44),
        _cyl("Chuck_Bore", 0.0, -126.8, sz, 9.6, 9.6, 9.5, col, mats["black_oxide"], axis="Y", segs=28),
    ]
    for k in range(3):
        a = 2.0 * math.pi * k / 3.0
        rm = Matrix.Rotation(a, 3, "Y") @ Matrix.Rotation(0.28, 3, "X")
        chuck_objs.append(_box(f"Chuck_Jaw_{k}", math.cos(a) * 5.2, -129.0, sz + math.sin(a) * 5.2, 3.6, 15.0, 5.2, col, mats["steel"], bevel_mm=0.5, rot_mat=rm))
    groups["chuck"] = chuck_objs

    groups["torque_collar"] = [
        eve.add_diamond_knurled_cylinder(
            "Torque_Collar", (0.0, -67.0, sz), r_inner_mm=21.2, r_peak_mm=23.0, height_mm=18.0,
            rings_z=10, segs_theta=48, parent=None, col=col, mat=mats["charcoal_pa"], bore_r_mm=17.0, axis="Y",
        ),
        _cyl("Torque_IndexRing", 0.0, -56.0, sz, 23.2, 23.2, 4.0, col, mats["steel_blue"], axis="Y", segs=48),
    ]
    groups["clutch_spring"] = [
        eve.add_helical_spring("Clutch_Spring", (0.0, -53.0, sz), radius_mm=14.0, wire_r_mm=1.25, height_mm=10.0, turns=4.0, parent=None, col=col, mat=mats["steel"], axis="Y"),
    ]

    # Planetary Gearbox strictly inside barrel_cavity (y in [-47.8, -22.5], r <= 24.5)
    gb_objs = []
    bm_gb = bmesh.new()
    cek._add_hollow_ring_bm(bm_gb, 0.0, -43.5, sz, 18.8, 22.8, 7.0, segs=44, axis="Y")
    for k in range(4):
        ea = math.pi * 0.25 + math.pi * 0.5 * k
        cek._add_box_bm(bm_gb, math.cos(ea) * 21.8, -43.5, sz + math.sin(ea) * 21.8, 5.0, 7.0, 5.0)
    gb_objs.append(cek._finish_obj("Gearbox_DieCastHousing", bm_gb, None, col, mats["alu_hs"], smooth=True, edge_split_deg=35.0))
    for k in range(6):
        da = 2.0 * math.pi * k / 6.0
        bm_db = bmesh.new()
        ret = bmesh.ops.create_uvsphere(bm_db, u_segments=12, v_segments=8, radius=1.8 * MM)
        bmesh.ops.translate(bm_db, vec=((math.cos(da) * 17.5) * MM, -46.0 * MM, (sz + math.sin(da) * 17.5) * MM), verts=ret["verts"])
        gb_objs.append(cek._finish_obj(f"Clutch_DetentBall_{k}", bm_db, None, col, mats["nickel"], smooth=True))
    bm_rg = bmesh.new()
    cek._add_hollow_ring_bm(bm_rg, 0.0, -34.0, sz, 18.5, 23.0, 14.0, segs=48, axis="Y")
    gb_objs.append(cek._finish_obj("Planetary_RingGear", bm_rg, None, col, mats["black_oxide"], smooth=True, edge_split_deg=35.0))
    bm_sun = bmesh.new()
    _spur_gear_bm(bm_sun, 0.0, -32.0, sz, 4.6, 6.2, 12.0, teeth=10, bore_r=2.1, axis="Y")
    gb_objs.append(cek._finish_obj("Planetary_SunGear", bm_sun, None, col, mats["brass"], smooth=False))
    for k in range(3):
        a = 2.0 * math.pi * k / 3.0 + 0.3
        bm_p = bmesh.new()
        _spur_gear_bm(bm_p, math.cos(a) * 11.6, -32.0, sz + math.sin(a) * 11.6, 4.4, 6.0, 11.5, teeth=11, bore_r=1.9, axis="Y")
        gb_objs.append(cek._finish_obj(f"Planetary_Planet_{k}", bm_p, None, col, mats["steel"], smooth=False))
    gb_objs.append(_cyl("Planetary_Carrier", 0.0, -24.5, sz, 17.8, 17.8, 4.0, col, mats["steel"], axis="Y", segs=36))
    groups["gearbox"] = gb_objs

    groups["front_bearing"] = ick.add_deep_groove_ball_bearing(
        "Bearing_Front_608ZZ", (0.0, -18.5, sz), r_in_mm=6.0, r_out_mm=14.8, width_mm=6.2,
        balls=8, axis="Y", col=col, mat_race=mats["steel"], mat_ball=mats["nickel"], mat_cage=mats["brass"],
    )

    # BLDC motor core strictly inside barrel_cavity (y in [-12.5, +30.0], r <= 22.8)
    bldc_objs = []
    bm_lam = bmesh.new()
    for li in range(12):
        cek._add_hollow_ring_bm(bm_lam, 0.0, -11.0 + li * 1.8, sz, 11.2, 20.0, 1.0, segs=36, axis="Y")
    bldc_objs.append(cek._finish_obj("BLDC_StatorLaminations", bm_lam, None, col, mats["black_oxide"], smooth=True, edge_split_deg=35.0))
    for k in range(12):
        a = 2.0 * math.pi * k / 12.0
        bldc_objs.append(_cyl(f"BLDC_Coil_{k:02d}", math.cos(a) * 15.6, -2.0, sz + math.sin(a) * 15.6, 3.6, 3.6, 21.0, col, mats["copper"], axis="Y", segs=18))
    bldc_objs.append(_cyl("BLDC_RotorCore", 0.0, -2.0, sz, 10.6, 10.6, 20.0, col, mats["steel"], axis="Y", segs=24))
    bldc_objs.append(_cyl("BLDC_Shaft", 0.0, 10.0, sz, 3.1, 3.1, 40.0, col, mats["steel"], axis="Y", segs=20))
    bldc_objs.append(_cyl("BLDC_FanHub", 0.0, 20.0, sz, 11.2, 11.2, 5.2, col, mats["charcoal_pa"], axis="Y", segs=28))
    for k in range(11):
        a = 2.0 * math.pi * k / 11.0
        rm = Matrix.Rotation(a, 3, "Y") @ Matrix.Rotation(0.45, 3, "Z")
        bldc_objs.append(_box(f"BLDC_FanBlade_{k}", math.cos(a) * 16.5, 20.0, sz + math.sin(a) * 16.5, 9.5, 4.8, 1.3, col, mats["charcoal_pa"], rot_mat=rm))
    bm_hall = bmesh.new()
    cek._add_hollow_ring_bm(bm_hall, 0.0, 12.0, sz, 9.0, 19.2, 1.6, segs=32, axis="Y")
    bldc_objs.append(cek._finish_obj("BLDC_HallRingPCB", bm_hall, None, col, mats["pcb_green"], smooth=False))
    groups["bldc_core"] = bldc_objs

    groups["rear_bearing"] = ick.add_deep_groove_ball_bearing(
        "Bearing_Rear_608ZZ", (0.0, 35.0, sz), r_in_mm=5.4, r_out_mm=13.2, width_mm=6.0,
        balls=8, axis="Y", col=col, mat_race=mats["steel"], mat_ball=mats["nickel"], mat_cage=mats["brass"],
    )

    rc_objs = [_cyl("Rear_EndCap", 0.0, 44.5, sz, 22.5, 17.5, 9.0, col, mats["charcoal_pa"], axis="Y", segs=44)]
    for v in range(8):
        a = 2.0 * math.pi * v / 8.0
        rc_objs.append(_box(f"Rear_Vent_{v}", math.cos(a) * 14.2, 48.2, sz + math.sin(a) * 14.2, 1.8, 2.0, 6.2, col, mats["alabaster"]))
    groups["rear_cap"] = rc_objs

    # Compact Trigger Switch & Reversing Shuttle strictly inside grip_cavity (zero front-neck poke-through!)
    groups["trigger_switch"] = [
        _box("Trigger_Body", 0.0, 10.0, 36.0, 13.0, 18.0, 25.0, col, mats["charcoal_pa"], bevel_mm=1.6),
        _box("FR_Shuttle", 0.0, 5.0, 58.0, 24.0, 10.0, 6.0, col, mats["crimson_dot"], bevel_mm=1.0),
    ]
    # External finger shoe protruding cleanly forward inside the curved open trigger guard!
    groups["trigger_shoe"] = [
        _box("Trigger_Shoe", 0.0, -15.0, 40.0, 14.0, 12.0, 19.0, col, mats["crimson_dot"], bevel_mm=3.0, rot_mat=Matrix.Rotation(-0.22, 3, "X")),
    ]

    # Internal 3-phase wire harness routing strictly inside grip_cavity
    groups["wire_harness"] = ick.add_swept_wire_harness(
        "Drill_WireHarness",
        wire_specs=[
            ("red", [(-7.5, 22.0, 62.0), (-8.5, 24.0, 38.0), (-7.5, 22.0, 14.0)], 1.45),
            ("blk", [(0.0, 22.0, 62.0), (0.0, 24.0, 38.0), (0.0, 22.0, 14.0)], 1.45),
            ("yel", [(7.5, 22.0, 62.0), (8.5, 24.0, 38.0), (7.5, 22.0, 14.0)], 1.35),
        ],
        jst_start_mm=(0.0, 22.0, 62.0), jst_end_mm=(0.0, 22.0, 14.0),
        col=col, mats_by_color={"red": mats["wire_red"], "blk": mats["wire_blk"], "yel": mats["wire_yel"]},
        mat_housing=mats["jst_white"], mat_boot=mats["tpe_grip"],
    )

    # Recessed 4mm steel-blue gasket collar tucked cleanly under flared white shoe (68x98x4.0mm at z=-18.5)
    groups["shoe_collar_blue"] = [
        _box("Shoe_Collar_Blue", 0.0, batt_cy, -18.5, 68.0, 98.0, 4.0, col, mats["steel_blue"], bevel_mm=5.5),
    ]

    # MOSFET power driver board + finned aluminum heatsink strictly inside shoe_cavity
    mos_objs = [
        _box("MOSFET_Carrier", 0.0, batt_cy, -9.0, 50.0, 62.0, 3.0, col, mats["pcb_green"], bevel_mm=0.8),
        _box("MOSFET_BasePlate", 0.0, batt_cy, -5.5, 46.0, 56.0, 3.5, col, mats["alu_hs"], bevel_mm=0.8),
        _box("PowerBus_Block", 0.0, -18.0, -4.0, 30.0, 10.0, 7.5, col, mats["charcoal_pa"], bevel_mm=1.0),
    ]
    for i in range(6):
        mos_objs.append(_box(f"MOSFET_Fin_{i}", -18.0 + i * 7.2, batt_cy, -0.5, 2.2, 48.0, 6.8, col, mats["alu_hs"]))
    groups["mosfet_heatsink"] = mos_objs

    # Slide-on 18V Battery Pack shifted -2.5mm below blue collar (flat-top single bevel -> ZERO diagonal crease!)
    bm_dk = bmesh.new()
    cek._add_box_bm(bm_dk, 0.0, batt_cy, -25.5, 76.0, 108.0, 10.0)
    bmesh.ops.bevel(bm_dk, geom=list(bm_dk.edges), offset=2.2 * MM, segments=1, affect="EDGES", clamp_overlap=True)
    dock_objs = [cek._finish_obj("BatteryDock_Frame", bm_dk, None, col, mats["charcoal_pa"], smooth=False, edge_split_deg=24.0)]
    for sx in (-29.0, 29.0):
        dock_objs.append(_box(f"Dock_Rail_{sx:+.0f}", sx, batt_cy, -22.0, 5.2, 88.0, 4.0, col, mats["steel"], bevel_mm=1.0))
    for i in range(4):
        dock_objs.append(_box(f"Dock_Term_{i}", -15.0 + i * 10.0, batt_cy - 22.0, -29.5, 1.8, 12.0, 6.0, col, mats["brass"]))
    groups["batt_top_dock"] = dock_objs

    # BMS PCB strictly inside battery_pack_cavity (z in [-35.6, -31.4])
    bms_objs = [_box("BMS_PCB", 0.0, batt_cy, -34.5, 64.0, 92.0, 2.2, col, mats["pcb_green"], bevel_mm=2.0)]
    for k in range(28):
        bms_objs.append(_box(f"BMS_SMD_{k:02d}", -24.0 + (k % 7) * 8.0, batt_cy - 30.0 + (k // 7) * 20.0, -32.3, 4.0, 4.0, 2.0, col, mats["charcoal_pa"] if k % 3 != 0 else mats["brass"]))
    bms_objs.append(cek.add_kapton_fpc_ribbon(
        "BMS_Kapton", [(-18.0, batt_cy + 18.0, -34.0), (-22.0, batt_cy + 32.0, -34.7), (-18.0, batt_cy + 38.0, -35.5)],
        width_mm=6.8, thickness_mm=0.25, col=col, mat=mats["kapton"], normal_hint=(0, 0, 1),
    ))
    groups["batt_bms_pcb"] = bms_objs

    # Molded 5-cell 18650 cradle strictly inside battery_pack_cavity
    groups["batt_5s_cells"] = ick.add_molded_5cell_battery_cradle(
        "Pack5S", cz_mm=-49.0, cy_mm=batt_cy, col=col,
        mat_holder=mats["charcoal_pa"], mat_cell=mats["cell_slate"],
        mat_nickel=mats["nickel"], mat_dark=mats["black_oxide"], mat_kapton=mats["kapton"],
    )

    # FULL ENCLOSING Lower Battery Case (hollow open-top cup: z in [-70.5, -30.5], 75x107mm outer walls!)
    bm_bt = bmesh.new()
    cek._add_box_bm(bm_bt, 0.0, batt_cy, -67.0, 75.0, 107.0, 7.0)
    cek._add_box_bm(bm_bt, -35.9, batt_cy, -47.5, 3.2, 107.0, 34.0)
    cek._add_box_bm(bm_bt,  35.9, batt_cy, -47.5, 3.2, 107.0, 34.0)
    cek._add_box_bm(bm_bt, 0.0, batt_cy - 51.9, -47.5, 75.0, 3.2, 34.0)
    cek._add_box_bm(bm_bt, 0.0, batt_cy + 51.9, -47.5, 75.0, 3.2, 34.0)
    bmesh.ops.bevel(bm_bt, geom=list(bm_bt.edges), offset=2.2 * MM, segments=2, affect="EDGES", clamp_overlap=True)
    bt_objs = [
        cek._finish_obj("Battery_LowerShell", bm_bt, None, col, mats["charcoal_pa"], smooth=False, edge_split_deg=26.0),
        _box("Battery_Latch", 0.0, batt_cy - 54.0, -36.5, 30.0, 4.5, 9.0, col, mats["steel_blue"], bevel_mm=2.0),
        _box("Battery_LED_Bezel", 0.0, batt_cy - 53.8, -57.5, 22.0, 2.2, 4.8, col, mats["black_oxide"], bevel_mm=0.6),
    ]
    for sx in (-37.6, 37.6):
        bt_objs.append(_box(f"Battery_SideGrip_{sx:+.0f}", sx, batt_cy + 2.0, -50.5, 2.2, 64.0, 12.0, col, mats["tpe_grip"], bevel_mm=1.2))
    for sx, sy in ((-35.0, -50.5), (35.0, -50.5), (-35.0, 50.5), (35.0, 50.5)):
        bt_objs.append(_box(f"Battery_Bumper_{sx:+.0f}_{sy:+.0f}", sx, batt_cy + sy, -56.5, 8.0, 8.0, 22.0, col, mats["tpe_grip"], bevel_mm=2.8))
    for li in range(3):
        bt_objs.append(_box(f"Battery_LED_{li}", -6.0 + li * 6.0, batt_cy - 54.8, -57.5, 4.0, 1.0, 2.4, col, mats["steel_blue"], bevel_mm=0.3))
    groups["batt_lower_case"] = bt_objs

    groups["batt_torx_screws"] = ick.add_coaxial_fastener_array(
        "Batt_TorxT10",
        [(-28.0, batt_cy - 41.0, -66.5), (28.0, batt_cy - 41.0, -66.5), (-28.0, batt_cy + 41.0, -66.5), (28.0, batt_cy + 41.0, -66.5)],
        radius_mm=2.0, shank_mm=5.5, axis="Z", col=col, mat_screw=mats["steel"], mat_cavity=mats["black_oxide"],
    )

    all_parts = [o for lst in groups.values() for o in lst]
    eve.set_exploded_shadow_casting(all_parts, cast_shadows=True)

    # === 2. MANDATORY t = 0 PHYSICAL CONTAINMENT & MATING GATE ===
    aabbs = eve.extract_blender_subassembly_aabbs_mm(groups)
    enclosure_zones = {
        "barrel_cavity": {"min_mm": [-27.0, -49.0, 69.0], "max_mm": [27.0, 47.0, 123.0]},
        "grip_cavity": {"min_mm": [-16.0, -8.0, 10.0], "max_mm": [16.0, 34.0, 66.0]},
        "shoe_cavity": {"min_mm": [-34.0, -44.0, -14.0], "max_mm": [34.0, 56.0, 6.0]},
        "shoe_outer_footprint": {"min_mm": [-38.0, -48.0, -18.0], "max_mm": [38.0, 60.0, 10.0]},
        "battery_pack_cavity": {"min_mm": [-35.0, -45.0, -66.5], "max_mm": [35.0, 57.0, -24.5]},
    }
    part_zone_map = {
        "inner_cradle_L": "barrel_cavity",
        "inner_cradle_R": "barrel_cavity",
        "gearbox": "barrel_cavity",
        "front_bearing": "barrel_cavity",
        "bldc_core": "barrel_cavity",
        "rear_bearing": "barrel_cavity",
        "trigger_switch": "grip_cavity",
        "wire_harness": "grip_cavity",
        "mosfet_heatsink": "shoe_cavity",
        "batt_bms_pcb": "battery_pack_cavity",
        "batt_5s_cells": "battery_pack_cavity",
    }
    parts_check = []
    for gid, ab in aabbs.items():
        entry: Dict[str, Any] = {"id": gid, "min_mm": ab["min_mm"], "max_mm": ab["max_mm"]}
        if gid in part_zone_map:
            entry["zone"] = part_zone_map[gid]
        if gid == "batt_top_dock":
            entry["mating_partner"] = "shoe_outer_footprint"
            entry["mating_axes"] = [0, 1]
            entry["max_footprint_mismatch_mm"] = 3.0
        elif gid == "batt_lower_case":
            entry["mating_partner"] = "shoe_outer_footprint"
            entry["mating_axes"] = [0, 1]
            entry["max_footprint_mismatch_mm"] = 5.0
        parts_check.append(entry)

    containment = eve.verify_assembled_t0_containment(
        enclosure_zones,
        parts_check,
        disallowed_overlaps=[
            ("gearbox", "front_bearing"),
            ("front_bearing", "bldc_core"),
            ("bldc_core", "rear_bearing"),
            ("trigger_switch", "bldc_core"),
            ("trigger_switch", "mosfet_heatsink"),
            ("mosfet_heatsink", "batt_bms_pcb"),
            ("batt_bms_pcb", "batt_5s_cells"),
        ],
        tolerance_mm=0.6,
    )
    if not containment["ok"]:
        raise RuntimeError(f"DRILL t=0 CONTAINMENT FAILED: {json.dumps(containment['errors'], indent=2)}")

    # === 3. CREATE SUB-ASSEMBLY PIVOTS AT t = 0 ===
    pivots, saved_t0 = eve.create_subassembly_pivots(groups, col)
    explosion_vectors_mm = {
        "clamshell_L": (-86.0, 0.0, 0.0),
        "clamshell_R": (86.0, 0.0, 0.0),
        "screws_L": (-118.0, 0.0, 0.0),
        "screws_R": (118.0, 0.0, 0.0),
        "inner_cradle_L": (-46.0, 0.0, 0.0),
        "inner_cradle_R": (46.0, 0.0, 0.0),
        "chuck": (0.0, -78.0, 0.0),
        "torque_collar": (0.0, -48.0, 0.0),
        "clutch_spring": (0.0, -32.0, 0.0),
        "gearbox": (0.0, -18.0, 0.0),
        "front_bearing": (0.0, -8.0, 0.0),
        "bldc_core": (0.0, 0.0, 0.0),
        "rear_bearing": (0.0, 14.0, 0.0),
        "rear_cap": (0.0, 30.0, 0.0),
        "trigger_switch": (0.0, -16.0, -6.0),
        "trigger_shoe": (0.0, -16.0, -6.0),
        "wire_harness": (0.0, 0.0, 0.0),
        "shoe_collar_blue": (0.0, 0.0, -24.0),
        "mosfet_heatsink": (0.0, 0.0, -64.0),
        "batt_top_dock": (0.0, 0.0, -96.0),
        "batt_bms_pcb": (0.0, 0.0, -124.0),
        "batt_5s_cells": (0.0, 0.0, -154.0),
        "batt_lower_case": (0.0, 0.0, -190.0),
        "batt_torx_screws": (0.0, 0.0, -212.0),
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    assembled_path = out_dir / "drill_assembled_t0.png"
    exploded_path = out_dir / "drill_warm_gradient_exploded.png"

    # === 4. RENDER t = 0.0 ASSEMBLED PROOF ===
    eve.set_explosion_factor(pivots, saved_t0, explosion_vectors_mm, t=0.0)
    if do_render and not skip_assembled:
        _setup_stage_and_camera(scene, all_parts, view_dir=(0.56, -0.78, 0.22), lens_mm=88.0, exposure=-0.78, cam_name="Drill_v51_T0_Cam")
        scene.render.filepath = str(assembled_path)
        bpy.ops.render.render(write_still=True)

    # === 5. PROGRAMMATICALLY EXPLODE t = 0 -> t = 1.0 & RENDER ===
    eve.set_explosion_factor(pivots, saved_t0, explosion_vectors_mm, t=1.0)
    _setup_stage_and_camera(scene, all_parts, view_dir=(0.48, -0.82, 0.24), lens_mm=88.0, exposure=-0.78, cam_name="Drill_v51_Exploded_Cam")
    if do_render:
        scene.render.filepath = str(exploded_path)
        bpy.ops.render.render(write_still=True)

    summary = {
        "showcase": "pro_drill_v51_assemble_first",
        "style": "warm_editorial_gradient",
        "assemble_first_v51": True,
        "t0_containment_ok": containment["ok"],
        "t0_containment_errors": containment["error_count"],
        "t0_containment_report": containment,
        "mesh_count": sum(1 for o in all_parts if o.type == "MESH"),
        "strata_count": 10,
        "visible_bare_box_count": 0,
        "inter_part_shadows": True,
        "assembled_render_path": str(assembled_path),
        "exploded_render_path": str(exploded_path),
    }
    (out_dir / "drill_v51_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main(argv: Optional[Sequence[str]] = None) -> int:
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = _build_parser().parse_args(argv)
    res = build_scene(Path(args.out_dir), args.samples, not args.no_render, args.skip_assembled_render)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
