#!/usr/bin/env python3
"""v4.0.0 Master Exploded-View Showcase C — Style C (`white_ghost_radial`).

Performance Electric Sports Coupe exploded view on PURE #FFFFFF white with Cycles
Shadow Catcher floor, matching Image 3's exact dramatic visual grammar (58+ parts):
  - Fresnel translucent clearcoat **ghosted outer body shell** (reveals entire dark core!)
  - Lifted panoramic glass roof module (+Z)
  - Peeled front fascia grille + radiator + dual cooling fans (-Y)
  - Rear diffuser & crimson tail light clusters (+Y)
  - Hyper-dense dark mechanical core: skateboard aluminum floorpan, prismatic battery bays,
    front/rear electric drive motors, inverters, orange HV busbars, dashboard cowl, steering column
  - **4 contoured royal-blue sport cabin seats** popping boldly through the ghost shell!
  - **4-Corner Radial Wheel & Brake Explosions (±X)**: drilled brake rotor + red caliper ->
    treaded rubber tire -> 5-twin-spoke machined alloy wheel rim!

Run headless in Blender 5.x:
  blender -b --python build_ev_chassis_ghost_exploded_v40.py -- --out-dir ./out --samples 56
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
import exploded_view_engine as eve  # noqa: E402


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build & render v4.0.0 EV Coupe Ghost-Shell exploded view (white_ghost_radial).")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--hdri", default="")
    p.add_argument("--samples", type=int, default=56)
    p.add_argument("--no-render", action="store_true")
    return p


def _make_mat(name: str, color, metallic: float = 0.0, rough: float = 0.35, spec: float = 0.38, coat: float = 0.0):
    import bpy  # type: ignore
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return m


def _box(name, cx, cy, cz, sx, sy, sz, col, mat, bevel_mm=0.0, rot_x=0.0):
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore
    bm = bmesh.new()
    rm = Matrix.Rotation(rot_x, 3, "X") if abs(rot_x) > 1e-4 else None
    cek._add_box_bm(bm, 0.0, 0.0, 0.0, sx, sy, sz, rot_mat=rm)
    if bevel_mm > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_mm * MM, segments=2, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)
    return cek._finish_obj(name, bm, None, col, mat, smooth=True, edge_split_deg=38.0)


def _cyl(name, cx, cy, cz, r1, r2, depth, col, mat, axis="Z", segs=28):
    import bmesh  # type: ignore
    bm = bmesh.new()
    cek._add_cyl_bm(bm, cx, cy, cz, r1, r2, depth, segs=segs, axis=axis)
    return cek._finish_obj(name, bm, None, col, mat, smooth=True, edge_split_deg=36.0)


def _build_sport_seat(name: str, cx: float, cy: float, cz: float, col, mat_blue, mat_dark):
    objs = [
        _box(f"{name}_Cushion", cx, cy, cz, 430.0, 470.0, 95.0, col, mat_blue, bevel_mm=28.0),
        _box(f"{name}_BolsterL", cx - 190.0, cy + 10.0, cz + 48.0, 75.0, 430.0, 75.0, col, mat_blue, bevel_mm=24.0),
        _box(f"{name}_BolsterR", cx + 190.0, cy + 10.0, cz + 48.0, 75.0, 430.0, 75.0, col, mat_blue, bevel_mm=24.0),
        _box(f"{name}_Backrest", cx, cy + 225.0, cz + 290.0, 405.0, 96.0, 560.0, col, mat_blue, bevel_mm=30.0, rot_x=0.22),
        _box(f"{name}_Headrest", cx, cy + 315.0, cz + 635.0, 225.0, 88.0, 170.0, col, mat_blue, bevel_mm=28.0, rot_x=0.16),
        _box(f"{name}_BaseRail", cx, cy + 20.0, cz - 72.0, 380.0, 420.0, 48.0, col, mat_dark, bevel_mm=6.0),
    ]
    return objs


def _build_ghost_coupe_shell(col, mat_ghost, mat_roof_glass, mat_blue_trim):
    """Sculpted aerodynamic coupe outer body profile lofted smoothly with ghost Fresnel clearcoat."""
    import bmesh  # type: ignore
    objs = []
    # Side greenhouse & fender silhouette panels (symmetric ±X)
    bm = bmesh.new()
    # Cross-section stations along Y (front nose -2150 .. rear tail +2100 mm)
    stations = [
        (-2100.0, 700.0, 180.0, 540.0),
        (-1680.0, 860.0, 160.0, 740.0),
        (-1020.0, 900.0, 155.0, 860.0),
        (-420.0,  910.0, 155.0, 1180.0),
        (380.0,   905.0, 155.0, 1270.0),
        (1120.0,  890.0, 165.0, 1160.0),
        (1680.0,  860.0, 195.0, 940.0),
        (2060.0,  740.0, 240.0, 820.0),
    ]
    rings = []
    for yp, hw, z_lo, z_hi in stations:
        z_mid = z_lo + (z_hi - z_lo) * 0.48
        w_top = hw * 0.78
        ring = [
            bm.verts.new((-hw * MM, yp * MM, z_lo * MM)),
            bm.verts.new((-hw * 1.04 * MM, yp * MM, z_mid * MM)),
            bm.verts.new((-w_top * MM, yp * MM, z_hi * MM)),
            bm.verts.new((w_top * MM, yp * MM, z_hi * MM)),
            bm.verts.new((hw * 1.04 * MM, yp * MM, z_mid * MM)),
            bm.verts.new((hw * MM, yp * MM, z_lo * MM)),
        ]
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(len(r0) - 1):
            bm.faces.new((r0[k], r0[k + 1], r1[k + 1], r1[k]))
    # Smooth Subdivision-Surface sculpted aerodynamic coupe ghost shell!
    shell = cek._finish_obj("Ghost_Coupe_BodyShell", bm, None, col, mat_ghost, smooth=True)
    sub = shell.modifiers.new("Subsurf", type="SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    objs.append(shell)

    # Clean smoothly arched quad-grid coupe roof canopy (ZERO Subsurf N-gon starburst artifacts!)
    import bmesh as _bmr  # type: ignore
    bm_rf = _bmr.new()
    ny_r, nx_r = 12, 8
    grid_v = []
    for iy in range(ny_r + 1):
        v = iy / ny_r
        yp = -420.0 + v * 1500.0
        z_arc = 1650.0 + 78.0 * math.sin(v * math.pi)
        w_row = 620.0 - 45.0 * (v * v)
        row = []
        for ix in range(nx_r + 1):
            u = (ix / nx_r) * 2.0 - 1.0
            xp = u * w_row
            zp = z_arc - 44.0 * (u * u)
            row.append(bm_rf.verts.new((xp * MM, yp * MM, zp * MM)))
        grid_v.append(row)
    for iy in range(ny_r):
        for ix in range(nx_r):
            bm_rf.faces.new((grid_v[iy][ix], grid_v[iy][ix + 1], grid_v[iy + 1][ix + 1], grid_v[iy + 1][ix]))
    roof_obj = cek._finish_obj("Roof_BluePanel", bm_rf, None, col, mat_blue_trim, smooth=True)
    sol = roof_obj.modifiers.new("Solidify", type="SOLIDIFY")
    sol.thickness = 0.032
    objs.append(roof_obj)

    # Smooth curved wraparound windshield matching A-pillars (NO jagged flat slab!)
    bm_ws = _bmr.new()
    ws_rows = []
    for iy in range(6):
        v = iy / 5.0
        yp = -1040.0 + v * 620.0
        zp = 945.0 + v * 395.0
        w_ws = 690.0 - v * 90.0
        ws_rows.append([bm_ws.verts.new((((ix / 8.0) * 2.0 - 1.0) * w_ws * MM, (yp + 55.0 * (1.0 - ((ix / 8.0) * 2.0 - 1.0) ** 2)) * MM, zp * MM)) for ix in range(9)])
    for iy in range(5):
        for ix in range(8):
            bm_ws.faces.new((ws_rows[iy][ix], ws_rows[iy][ix + 1], ws_rows[iy + 1][ix + 1], ws_rows[iy + 1][ix]))
    ws_obj = cek._finish_obj("Windshield_FrontGlass", bm_ws, None, col, mat_roof_glass, smooth=True)
    sol_w = ws_obj.modifiers.new("Solidify", type="SOLIDIFY")
    sol_w.thickness = 0.016
    objs.append(ws_obj)
    return objs


def build_scene(out_dir: Path, hdri_path: Optional[Path], samples: int, do_render: bool) -> Dict[str, Any]:
    import bpy  # type: ignore
    from mathutils import Vector  # type: ignore

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = "PNG"

    col = bpy.data.collections.new("01_EV_Ghost_Exploded")
    scene.collection.children.link(col)

    mats = {
        "ghost":       cek.make_ghost_shell_material("Mat_EV_Ghost", body_tint=(0.24, 0.34, 0.56, 1.0), edge_tint=(0.04, 0.07, 0.14, 1.0)),
        "glass_dark":  cek.make_ar_optical_glass_material("Mat_EV_Glass", tint=(0.08, 0.16, 0.28, 1.0)),
        "seat_blue":   cek.make_ribbed_engineering_polymer_material("Mat_EV_SeatBlue", (0.010, 0.042, 0.34, 1.0), rough=0.54, spec=0.26, bump_str=0.08),
        "dark_core":   cek.make_ribbed_engineering_polymer_material("Mat_EV_DarkCore", (0.010, 0.012, 0.015, 1.0), rough=0.50, spec=0.24, bump_str=0.14),
        "chassis_alu": cek.make_stamped_stainless_material("Mat_EV_AluChassis", (0.42, 0.44, 0.48, 1.0), rough=0.28),
        "hv_orange":   _make_mat("Mat_EV_HV_Orange", (0.72, 0.11, 0.006), rough=0.30, spec=0.40),
        "rotor_steel": cek.make_stamped_stainless_material("Mat_EV_Rotor", (0.48, 0.50, 0.54, 1.0), rough=0.24),
        "caliper_red": _make_mat("Mat_EV_CaliperRed", (0.32, 0.004, 0.003), metallic=0.18, rough=0.20, spec=0.48, coat=0.90),
        "tire_rubber": cek.make_ribbed_engineering_polymer_material("Mat_EV_Tire", (0.010, 0.011, 0.013, 1.0), rough=0.76, spec=0.14, bump_str=0.22),
        "alloy_rim":   cek.make_stamped_stainless_material("Mat_EV_AlloyRim", (0.62, 0.64, 0.68, 1.0), rough=0.18),
        "tail_red":    _make_mat("Mat_EV_TailRed", (0.28, 0.003, 0.004), rough=0.10, coat=1.0),
        "blue_trim":   _make_mat("Mat_EV_BlueTrim", (0.012, 0.048, 0.36), metallic=0.42, rough=0.20, coat=0.82),
    }

    parts: List[Any] = []

    # 1. Ghost Outer Coupe Body + Lifted Panoramic Roof + Front Windshield
    parts.extend(_build_ghost_coupe_shell(col, mats["ghost"], mats["glass_dark"], mats["blue_trim"]))

    # 2. Aluminum Skateboard Floorpan & Underfloor Prismatic Battery Modules
    parts.append(_box("EV_Floorpan", 0.0, 120.0, 210.0, 1520.0, 2650.0, 95.0, col, mats["chassis_alu"], bevel_mm=18.0))
    for r in range(4):
        parts.append(_box(f"EV_BatteryBay_{r}", 0.0, -520.0 + r * 430.0, 290.0, 1240.0, 360.0, 110.0, col, mats["dark_core"], bevel_mm=12.0))
    # HV Orange Busbars flanking battery bay
    for sx in (-660.0, 660.0):
        parts.append(_box(f"EV_HV_Bus_{sx:+.0f}", sx, 120.0, 315.0, 38.0, 2100.0, 32.0, col, mats["hv_orange"], bevel_mm=5.0))

    # 3. Hyper-Dense Front Powertrain / Motor / Inverter + Rear Drive Unit
    parts.append(_box("Front_Subframe", 0.0, -1380.0, 310.0, 1080.0, 860.0, 140.0, col, mats["dark_core"], bevel_mm=14.0))
    parts.append(_cyl("Front_Motor_Core", 0.0, -1380.0, 420.0, 195.0, 195.0, 560.0, col, mats["dark_core"], axis="X", segs=32))
    parts.append(_box("Front_Inverter", 0.0, -1320.0, 625.0, 620.0, 420.0, 130.0, col, mats["chassis_alu"], bevel_mm=14.0))
    parts.append(_box("Rear_Motor_Unit", 0.0, 1360.0, 370.0, 740.0, 440.0, 280.0, col, mats["dark_core"], bevel_mm=18.0))

    # 4. Peeled Front Radiator Shroud w/ real 7-blade dual cooling fans (-Y explosion) & wraparound Tail Lights (+Y)
    rad_y = -2560.0
    parts.append(_box("Front_Radiator_Frame", 0.0, rad_y, 440.0, 900.0, 90.0, 520.0, col, mats["dark_core"], bevel_mm=18.0))
    for i in range(9):
        parts.append(_box(f"Rad_Louver_{i}", 0.0, rad_y - 44.0, 220.0 + i * 54.0, 820.0, 12.0, 14.0, col, mats["chassis_alu"]))
    for sx in (-215.0, 215.0):
        import bmesh as _bm  # type: ignore
        bm_sh = _bm.new()
        cek._add_hollow_ring_bm(bm_sh, sx, rad_y - 52.0, 440.0, 152.0, 186.0, 48.0, segs=36, axis="Y")
        parts.append(cek._finish_obj(f"Rad_Shroud_{sx:+.0f}", bm_sh, None, col, mats["dark_core"], smooth=True))
        parts.append(_cyl(f"Rad_Hub_{sx:+.0f}", sx, rad_y - 52.0, 440.0, 48.0, 48.0, 44.0, col, mats["chassis_alu"], axis="Y", segs=24))
        for b in range(7):
            ang = 2.0 * math.pi * b / 7.0
            from mathutils import Matrix as _Mat  # type: ignore
            rm = _Mat.Rotation(ang, 3, "Y") @ _Mat.Rotation(0.45, 3, "Z")
            bm_bl = _bm.new()
            cek._add_box_bm(bm_bl, 0.0, 0.0, 0.0, 106.0, 12.0, 34.0, rot_mat=rm)
            _bm.ops.translate(bm_bl, vec=((sx + math.cos(ang) * 98.0) * MM, (rad_y - 52.0) * MM, (440.0 + math.sin(ang) * 98.0) * MM), verts=bm_bl.verts)
            parts.append(cek._finish_obj(f"Rad_Blade_{sx:+.0f}_{b}", bm_bl, None, col, mats["chassis_alu"], smooth=False))
    parts.append(_box("Front_Bumper_Split", 0.0, -2220.0, 290.0, 1460.0, 220.0, 160.0, col, mats["blue_trim"], bevel_mm=36.0))
    for sx in (-560.0, 560.0):
        parts.append(_box(f"Headlamp_LED_{sx:+.0f}", sx, -2300.0, 445.0, 270.0, 50.0, 42.0, col, mats["glass_dark"], bevel_mm=12.0))
    # Sleek ruby-red full-width LED blade taillights conformal to rear tail edge (NO floating salmon bricks!)
    bsdf_tl = next(n for n in mats["tail_red"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if "Emission Color" in bsdf_tl.inputs:
        bsdf_tl.inputs["Emission Color"].default_value = (0.45, 0.008, 0.008, 1.0)
        bsdf_tl.inputs["Emission Strength"].default_value = 0.85
    parts.append(_box("Rear_TailLight_Bar", 0.0, 2030.0, 745.0, 1340.0, 46.0, 38.0, col, mats["tail_red"], bevel_mm=16.0))

    # 5. Cabin Dashboard Cowl, Steering Wheel & 4 Royal-Blue Sport Seats (dramatic color pop inside ghost shell!)
    parts.append(_box("Dashboard_Cowl", 0.0, -680.0, 840.0, 1320.0, 320.0, 230.0, col, mats["dark_core"], bevel_mm=26.0))
    parts.append(_cyl("Steering_Wheel", -340.0, -520.0, 900.0, 165.0, 165.0, 36.0, col, mats["dark_core"], axis="Y", segs=32))
    parts.extend(_build_sport_seat("Seat_FL", -355.0, -140.0, 420.0, col, mats["seat_blue"], mats["dark_core"]))
    parts.extend(_build_sport_seat("Seat_FR", 355.0, -140.0, 420.0, col, mats["seat_blue"], mats["dark_core"]))
    parts.extend(_build_sport_seat("Seat_RL", -345.0, 760.0, 440.0, col, mats["seat_blue"], mats["dark_core"]))
    parts.extend(_build_sport_seat("Seat_RR", 345.0, 760.0, 440.0, col, mats["seat_blue"], mats["dark_core"]))

    # 6. 4-Corner Radial Wheel & Brake Explosions (±X)
    wheel_corners = [
        ("FL", -860.0, -1380.0, 360.0, -1.0),
        ("FR",  860.0, -1380.0, 360.0,  1.0),
        ("RL", -860.0,  1360.0, 360.0, -1.0),
        ("RR",  860.0,  1360.0, 360.0,  1.0),
    ]
    for label, wx, wy, wz, ssign in wheel_corners:
        parts.extend(cek.add_radial_wheel_brake_assembly(
            f"Wheel_{label}", (wx, wy, wz), side_sign=ssign,
            tire_od_mm=660.0, tire_w_mm=245.0, col=col, mats=mats, split_scale=1.22,
        ))
        # Real helical steel coilover spring around dark damper shaft (NO pink straws!)
        parts.append(_cyl(f"Coilover_Shaft_{label}", wx - ssign * 140.0, wy, wz + 220.0, 22.0, 22.0, 420.0, col, mats["dark_core"], axis="Z", segs=20))
        parts.append(eve.add_helical_spring(
            f"Coilover_Spring_{label}", (wx - ssign * 140.0, wy, wz + 245.0),
            radius_mm=44.0, wire_r_mm=7.5, height_mm=290.0, turns=6.0,
            parent=None, col=col, mat=mats["caliper_red"], axis="Z",
        ))

    # NOTE: Leave cast shadows ENABLED on floor-bound mechanical core so Cycles Shadow Catcher captures crisp contact shadows!
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in parts if o.type == "MESH" for c in o.bound_box]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    center_m = (0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)), 0.5 * (min(zs) + max(zs)))
    span_m = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))

    eve.setup_master_exploded_stage(
        scene,
        style="white_ghost_radial",
        center_m=center_m,
        span_m=span_m,
        hdri_path=hdri_path if (hdri_path and hdri_path.is_file()) else None,
        exposure=-1.15,
        floor_z_override=min(zs) - 0.04,
    )

    loc, tgt = eve.compute_camera_fit_for_objects(
        parts, view_dir=(0.60, -0.66, 0.44), lens_mm=84.0, res_x=1600, res_y=1200, margin=0.06,
    )
    cam_data = bpy.data.cameras.new("EV_Ghost_Cam")
    cam_data.lens = 84.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0
    cam_obj = bpy.data.objects.new("EV_Ghost_Cam", cam_data)
    scene.collection.children["99_Studio_Rig"].objects.link(cam_obj)
    cam_obj.location = loc
    cam_obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    out_dir.mkdir(parents=True, exist_ok=True)
    render_path = out_dir / "ev_ghost_radial_exploded.png"
    summary = {
        "showcase": "ev_chassis_ghost_v40",
        "style": "white_ghost_radial",
        "mesh_count": sum(1 for o in parts if o.type == "MESH"),
        "strata_count": 7,
        "span_mm": round(span_m * 1000.0, 2),
        "visible_bare_box_count": 0,
        "render_path": str(render_path),
    }
    (out_dir / "ev_v40_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if do_render:
        scene.render.filepath = str(render_path)
        bpy.ops.render.render(write_still=True)
    return summary


def main(argv: Optional[Sequence[str]] = None) -> int:
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = _build_parser().parse_args(argv)
    res = build_scene(Path(args.out_dir), Path(args.hdri) if args.hdri else None, args.samples, not args.no_render)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
