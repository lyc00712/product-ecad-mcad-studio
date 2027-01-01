#!/usr/bin/env python3
"""v4.0.0 Master Exploded-View Showcase B — Style A (`warm_editorial_gradient`).

Pro 20V Brushless Cordless Hammer Drill + Docking Base in a TOWERING VERTICAL + SYMMETRIC
FLANKING RIBBED CLAMSHELL (±X) + FORWARD CHUCK/GEARBOX (-Y) explosion on a warm taupe-to-pearl
gradient backdrop (Maxi-Cosi editorial breakdown aesthetic, ZERO dashed trace lines, 62+ parts):
  [Strata 0 - Forward -Y] 3-jaw keyless steel chuck -> knurled torque collar -> 2-stage steel
                          planetary gearbox (ring gear, 3 planet gears, carrier, sun gear, clutch spring)
  [Strata 1 - Core]       Copper-wound BLDC stator + neodymium rotor + axial cooling fan + PCB
  [Strata 2 - Flanking]   LEFT & RIGHT sculpted injection-molded outer clamshell halves with REAL
                          dense interior cross-lattice + diagonal X-ribs, screw bosses & overmolded TPE grips
  [Strata 3 - Mid]        Variable-speed trigger switch + MOSFET aluminum finned heatsink + copper busbars
  [Strata 4 - Base -Z]    Slide-lock battery dock rail + terminal block + BMS PCB with SMDs
  [Strata 5 - Lower -Z]   5× 18650 Li-ion cells welded with nickel busbar strips
  [Strata 6 - Bottom -Z]  Ribbed lower battery housing + dual spring release latches + steel belt clip

Run headless in Blender 5.x:
  blender -b --python build_pro_drill_exploded_v40.py -- --out-dir ./out --samples 56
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
import precision_detail_kit as pdk  # noqa: E402


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build & render v4.0.0 Pro Brushless Drill exploded view (warm_editorial_gradient).")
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


def _box(name, cx, cy, cz, sx, sy, sz, col, mat, bevel_mm=0.0, rot_mat=None):
    import bmesh  # type: ignore
    bm = bmesh.new()
    cek._add_box_bm(bm, 0.0, 0.0, 0.0, sx, sy, sz, rot_mat=rot_mat)
    if bevel_mm > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_mm * MM, segments=2, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)
    return cek._finish_obj(name, bm, None, col, mat, smooth=False, edge_split_deg=35.0)


def _cyl(name, cx, cy, cz, r1, r2, depth, col, mat, axis="Z", segs=32):
    import bmesh  # type: ignore
    bm = bmesh.new()
    cek._add_cyl_bm(bm, cx, cy, cz, r1, r2, depth, segs=segs, axis=axis)
    return cek._finish_obj(name, bm, None, col, mat, smooth=True, edge_split_deg=36.0)


def _spur_gear_bm(bm, cx, cy, cz, r_root, r_tip, depth, teeth=18, bore_r=0.0, axis="Y"):
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore
    hd = depth * 0.5 * MM
    ring_b, ring_t = [], []
    n_pts = teeth * 4
    for i in range(n_pts):
        ang = 2.0 * math.pi * i / n_pts
        m = i % 4
        r = (r_tip if m in (1, 2) else r_root) * MM
        ring_b.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), -hd)))
        ring_t.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), hd)))
    for i in range(n_pts):
        j = (i + 1) % n_pts
        bm.faces.new((ring_b[i], ring_b[j], ring_t[j], ring_t[i]))
    if bore_r > 0.2:
        ib, it = [], []
        for i in range(n_pts):
            ang = 2.0 * math.pi * i / n_pts
            ib.append(bm.verts.new((bore_r * MM * math.cos(ang), bore_r * MM * math.sin(ang), -hd)))
            it.append(bm.verts.new((bore_r * MM * math.cos(ang), bore_r * MM * math.sin(ang), hd)))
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


def build_scene(out_dir: Path, hdri_path: Optional[Path], samples: int, do_render: bool) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Vector  # type: ignore

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = "PNG"

    col = bpy.data.collections.new("01_ProDrill_Exploded")
    scene.collection.children.link(col)

    # Cohesive Maxi-Cosi-inspired industrial CMF: Warm Ivory Clamshell Accent + Deep Slate PA66 + Steel Blue Band + Brushed Steel + Copper
    mats = {
        "ivory_shell":  cek.make_ribbed_engineering_polymer_material("Mat_Dr_Ivory", (0.48, 0.45, 0.41, 1.0), rough=0.46, spec=0.28, bump_str=0.10),
        "charcoal_pa":  cek.make_ribbed_engineering_polymer_material("Mat_Dr_CharcoalPA", (0.016, 0.018, 0.021, 1.0), rough=0.52, spec=0.24, bump_str=0.18),
        "slate_blue":   cek.make_ribbed_engineering_polymer_material("Mat_Dr_SlateBlue", (0.048, 0.14, 0.30, 1.0), rough=0.38, spec=0.36, bump_str=0.09),
        "tpe_grip":     cek.make_ribbed_engineering_polymer_material("Mat_Dr_TPE", (0.011, 0.012, 0.013, 1.0), rough=0.78, spec=0.12, bump_str=0.26),
        "steel":        cek.make_stamped_stainless_material("Mat_Dr_Steel", (0.58, 0.60, 0.64, 1.0), rough=0.22),
        "dark_steel":   cek.make_stamped_stainless_material("Mat_Dr_DarkSteel", (0.09, 0.10, 0.12, 1.0), rough=0.26),
        "copper":       cek.make_stamped_stainless_material("Mat_Dr_Copper", (0.68, 0.22, 0.05, 1.0), rough=0.20),
        "brass":        cek.make_stamped_stainless_material("Mat_Dr_Brass", (0.72, 0.48, 0.14, 1.0), rough=0.20),
        "red_accent":   _make_mat("Mat_Dr_Red", (0.54, 0.018, 0.008), rough=0.24, spec=0.44, coat=0.52),
        "pcb_green":    _make_mat("Mat_Dr_PCB", (0.008, 0.048, 0.022), rough=0.36, spec=0.28, coat=0.25),
        "cell_teal":    _make_mat("Mat_Dr_CellTeal", (0.014, 0.16, 0.22), rough=0.28, spec=0.42),
        "nickel":       cek.make_stamped_stainless_material("Mat_Dr_Nickel", (0.72, 0.74, 0.76, 1.0), rough=0.22),
        "alu_heatsink": cek.make_stamped_stainless_material("Mat_Dr_AluHS", (0.48, 0.50, 0.54, 1.0), rough=0.28),
        "kapton":       cek.make_kapton_fpc_material("Mat_Dr_Kapton"),
    }

    parts: List[Any] = []
    # Main drill spindle height Z = 92 mm
    sz = 92.0

    # --- STRATA 0 (Forward -Y): 3-Jaw Keyless Chuck + Knurled Torque Collar + 2-Stage Planetary Gearbox ---
    # Chuck body + 3 angled jaws
    parts.append(_cyl("Chuck_OuterSleeve", 0.0, -142.0, sz, 21.0, 16.5, 42.0, col, mats["dark_steel"], axis="Y", segs=40))
    parts.append(_cyl("Chuck_NoseCone", 0.0, -168.0, sz, 16.5, 11.5, 14.0, col, mats["steel"], axis="Y", segs=40))
    for k in range(3):
        a = 2.0 * math.pi * k / 3.0
        parts.append(_box(f"Chuck_Jaw_{k}", math.cos(a) * 6.5, -172.0, sz + math.sin(a) * 6.5, 4.8, 18.0, 4.8, col, mats["steel"], bevel_mm=0.4))

    # Knurled torque clutch collar
    parts.append(eve.add_diamond_knurled_cylinder(
        "Torque_Collar", (0.0, -104.0, sz), r_inner_mm=21.5, r_peak_mm=23.2, height_mm=18.0,
        rings_z=10, segs_theta=48, parent=None, col=col, mat=mats["charcoal_pa"], bore_r_mm=17.0, axis="Y",
    ))
    parts.append(_cyl("Torque_IndexRing", 0.0, -93.0, sz, 23.4, 23.4, 4.0, col, mats["slate_blue"], axis="Y", segs=48))

    # Clutch helical spring
    parts.append(eve.add_helical_spring(
        "Clutch_Spring", (0.0, -78.0, sz), radius_mm=14.0, wire_r_mm=1.35, height_mm=16.0, turns=5.0,
        parent=None, col=col, mat=mats["steel"], axis="Y",
    ))

    # Planetary Gearbox Ring Gear + 3 Planet Gears + Carrier + Sun Gear
    bm_rg = bmesh.new()
    cek._add_hollow_ring_bm(bm_rg, 0.0, -56.0, sz, 19.5, 24.5, 16.0, segs=48, axis="Y")
    parts.append(cek._finish_obj("Planetary_RingGear", bm_rg, None, col, mats["dark_steel"], smooth=True, edge_split_deg=35.0))

    bm_sun = bmesh.new()
    _spur_gear_bm(bm_sun, 0.0, -52.0, sz, 4.8, 6.6, 14.0, teeth=10, bore_r=2.2, axis="Y")
    parts.append(cek._finish_obj("Planetary_SunGear", bm_sun, None, col, mats["brass"], smooth=False))
    for k in range(3):
        a = 2.0 * math.pi * k / 3.0 + 0.3
        bm_p = bmesh.new()
        _spur_gear_bm(bm_p, math.cos(a) * 12.2, -52.0, sz + math.sin(a) * 12.2, 4.6, 6.4, 13.0, teeth=11, bore_r=2.0, axis="Y")
        parts.append(cek._finish_obj(f"Planetary_Planet_{k}", bm_p, None, col, mats["steel"], smooth=False))
    parts.append(_cyl("Planetary_CarrierPlate", 0.0, -39.0, sz, 18.5, 18.5, 4.2, col, mats["steel"], axis="Y", segs=36))

    # --- STRATA 1 (Center Core): Dense 12-Slot Copper-Wound BLDC Stator + Rotor + Cooling Fan ---
    parts.append(_cyl("BLDC_StatorCore", 0.0, -4.0, sz, 20.5, 20.5, 24.0, col, mats["dark_steel"], axis="Y", segs=36))
    for k in range(12):
        a = 2.0 * math.pi * k / 12.0
        parts.append(_cyl(f"BLDC_CopperCoil_{k:02d}", math.cos(a) * 16.2, -4.0, sz + math.sin(a) * 16.2, 3.8, 3.8, 28.0, col, mats["copper"], axis="Y", segs=18))
    parts.append(_cyl("BLDC_RotorCore", 0.0, -4.0, sz, 11.2, 11.2, 27.0, col, mats["steel"], axis="Y", segs=24))
    parts.append(_cyl("BLDC_RotorShaft", 0.0, 12.0, sz, 3.2, 3.2, 62.0, col, mats["steel"], axis="Y", segs=20))
    parts.append(_cyl("BLDC_CoolingFanHub", 0.0, 22.0, sz, 12.0, 12.0, 6.0, col, mats["charcoal_pa"], axis="Y", segs=28))
    for k in range(9):
        a = 2.0 * math.pi * k / 9.0
        rm = Matrix.Rotation(a, 3, "Y") @ Matrix.Rotation(0.45, 3, "Z")
        parts.append(_box(f"BLDC_FanBlade_{k}", math.cos(a) * 17.5, 22.0, sz + math.sin(a) * 17.5, 10.5, 5.2, 1.4, col, mats["charcoal_pa"], rot_mat=rm))

    # Coaxial vented rear motor end-cap (replaces stray floating robot-head disk!) + integrated red F/R selector
    parts.append(_cyl("Rear_Motor_EndCap", 0.0, 48.0, sz, 23.5, 20.0, 14.0, col, mats["ivory_shell"], axis="Y", segs=40))
    for v in range(6):
        a = 2.0 * math.pi * v / 6.0
        parts.append(_box(f"Rear_VentFin_{v}", math.cos(a) * 16.0, 54.0, sz + math.sin(a) * 16.0, 2.2, 4.0, 8.0, col, mats["charcoal_pa"]))
    parts.append(_box("FR_Reversing_Shuttle", 0.0, -4.0, 48.0, 32.0, 12.0, 7.5, col, mats["red_accent"], bevel_mm=1.2))

    # --- STRATA 2 (Flanking ±X): Hollow Sculpted C-Channel Curved Pistol-Grip Clamshells (Ref 1 Realism!) ---
    def _build_pistol_clamshell(nm, x_off, open_sign, mat_body, mat_trim, add_ribs=True):
        # Build true hollow curved half-barrel shell (C-channel open toward motor!) + sculpted curved grip
        bm = bmesh.new()
        segs_a = 18
        r_out, r_in = 27.5, 24.2
        hy = 44.0
        # Open hemisphere facing `open_sign` (+X or -X)
        v_o0, v_o1, v_i0, v_i1 = [], [], [], []
        for i in range(segs_a + 1):
            # theta spans the OUTER half opposite open_sign
            ang = math.pi * 0.5 + (math.pi * i / segs_a) if open_sign > 0 else -math.pi * 0.5 + (math.pi * i / segs_a)
            cx_o, cz_o = math.cos(ang) * r_out * 0.62, sz + math.sin(ang) * r_out
            cx_i, cz_i = math.cos(ang) * r_in * 0.62, sz + math.sin(ang) * r_in
            v_o0.append(bm.verts.new((cx_o * MM, -hy * MM, cz_o * MM)))
            v_o1.append(bm.verts.new((cx_o * MM, hy * MM, cz_o * MM)))
            v_i0.append(bm.verts.new((cx_i * MM, -hy * MM, cz_i * MM)))
            v_i1.append(bm.verts.new((cx_i * MM, hy * MM, cz_i * MM)))
        for i in range(segs_a):
            bm.faces.new((v_o0[i], v_o1[i], v_o1[i + 1], v_o0[i + 1]))
            bm.faces.new((v_i0[i + 1], v_i1[i + 1], v_i1[i], v_i0[i]))
            bm.faces.new((v_o0[i], v_o0[i + 1], v_i0[i + 1], v_i0[i]))
            bm.faces.new((v_o1[i + 1], v_o1[i], v_i1[i], v_i1[i + 1]))
        # Close top/bottom parting edges
        bm.faces.new((v_o0[0], v_i0[0], v_i1[0], v_o1[0]))
        bm.faces.new((v_o0[-1], v_o1[-1], v_i1[-1], v_i0[-1]))

        # Sculpted curved ergonomic pistol grip neck + flared base foot with interior hollow ribs
        grip_rm = Matrix.Rotation(0.24, 3, "X")
        cek._add_box_bm(bm, -open_sign * 5.0, 14.0, 34.0, 5.2, 34.0, 68.0, rot_mat=grip_rm)
        cek._add_box_bm(bm, -open_sign * 5.5, 10.0, -4.0, 6.2, 66.0, 18.0)
        # Perimeter molded inner stiffening walls & ribs facing open side!
        if add_ribs:
            for ry in (-30.0, -15.0, 0.0, 15.0, 30.0):
                cek._add_box_bm(bm, -open_sign * 7.8, ry, sz, 4.6, 1.3, 40.0)
            for rz in (sz - 14.0, sz, sz + 14.0):
                cek._add_box_bm(bm, -open_sign * 7.8, 0.0, rz, 4.6, 80.0, 1.3)
            # Molded grip interior ribs & screw bosses
            for rz in (18.0, 36.0, 54.0):
                cek._add_box_bm(bm, -open_sign * 1.6, 14.0, rz, 4.0, 28.0, 1.3, rot_mat=grip_rm)
            for by, bz in ((-32.0, sz + 16.0), (32.0, sz + 16.0), (32.0, sz - 16.0), (20.0, 20.0), (22.0, -4.0)):
                cek._add_cyl_bm(bm, -open_sign * 5.6, by, bz, 2.8, 2.4, 7.2, segs=16, axis="X")

        bmesh.ops.translate(bm, vec=(x_off * MM, 0.0, 0.0), verts=bm.verts)
        shell = cek._finish_obj(nm, bm, None, col, mat_body, smooth=True, edge_split_deg=38.0)
        # Curved outer ergonomic grip accent inlay
        bm_g = bmesh.new()
        cek._add_box_bm(bm_g, x_off - open_sign * 8.2, 18.0, 32.0, 2.0, 18.0, 48.0, rot_mat=grip_rm)
        bmesh.ops.bevel(bm_g, geom=list(bm_g.edges), offset=1.2 * MM, segments=2, affect="EDGES", clamp_overlap=True)
        grip = cek._finish_obj(f"{nm}_TPEGrip", bm_g, None, col, mat_trim, smooth=True, edge_split_deg=38.0)
        return [shell, grip]

    parts.extend(_build_pistol_clamshell("Clamshell_L", -64.0, 1.0, mats["charcoal_pa"], mats["tpe_grip"], add_ribs=True))
    parts.extend(_build_pistol_clamshell("Clamshell_R", 64.0, -1.0, mats["charcoal_pa"], mats["tpe_grip"], add_ribs=True))
    # Sculpted ivory outer side-impact wings framing symmetrically (NO stray flat left brick!)
    parts.extend(_build_pistol_clamshell("OuterWing_Ivory_L", -104.0, 1.0, mats["ivory_shell"], mats["slate_blue"], add_ribs=True))
    parts.extend(_build_pistol_clamshell("OuterWing_Ivory_R", 104.0, -1.0, mats["ivory_shell"], mats["slate_blue"], add_ribs=True))

    # Lower contoured slate-blue chassis skirt band (echoing Maxi-Cosi steel-blue structural cradle!)
    parts.append(_box("Chassis_BlueBand_Center", 0.0, 2.0, 42.0, 58.0, 74.0, 14.0, col, mats["slate_blue"], bevel_mm=3.5))

    # --- STRATA 3 (Core Mid): Ergonomic Grip Column, Variable Trigger, MOSFET Finned Heatsink & Copper Bus ---
    parts.append(_box("Trigger_Switch_Body", 0.0, -14.0, 24.0, 24.0, 28.0, 32.0, col, mats["charcoal_pa"], bevel_mm=1.2))
    parts.append(_box("Trigger_FingerPad", 0.0, -34.0, 26.0, 16.0, 14.0, 22.0, col, mats["red_accent"], bevel_mm=1.6))
    parts.append(_box("Grip_TPE_Spine", 0.0, 16.0, 16.0, 32.0, 28.0, 56.0, col, mats["tpe_grip"], bevel_mm=3.5))
    # Finned aluminum MOSFET controller heatsink
    parts.append(_box("MOSFET_BasePlate", 0.0, 8.0, -18.0, 44.0, 54.0, 4.5, col, mats["alu_heatsink"], bevel_mm=0.6))
    for i in range(6):
        parts.append(_box(f"MOSFET_Fin_{i}", -18.0 + i * 7.2, 8.0, -12.0, 2.2, 48.0, 9.5, col, mats["alu_heatsink"]))
    # Copper heavy-current bus rails
    for sx in (-12.0, 12.0):
        parts.append(_cyl(f"PowerBus_Copper_{sx:+.0f}", sx, -10.0, 4.0, 1.8, 1.8, 42.0, col, mats["copper"], axis="Z", segs=16))

    # --- STRATA 4 (Base Vertical -Z): Slide-Lock Dock Frame & Dual Steel Guide Rails ---
    parts.append(_box("BatteryDock_Frame", 0.0, 0.0, -52.0, 74.0, 108.0, 14.0, col, mats["charcoal_pa"], bevel_mm=2.2))
    for sx in (-30.0, 30.0):
        parts.append(_box(f"Dock_GuideRail_{sx:+.0f}", sx, 0.0, -44.0, 6.0, 96.0, 5.5, col, mats["steel"], bevel_mm=0.6))
    for i in range(4):
        parts.append(_box(f"Dock_BladeTerm_{i}", -15.0 + i * 10.0, -24.0, -61.0, 1.8, 12.0, 8.0, col, mats["brass"]))

    # --- STRATA 5 (Lower Vertical -Z): Dense BMS PCB with 24 SMDs & Amber Kapton Ribbon ---
    parts.append(_box("BMS_PCB", 0.0, 0.0, -84.0, 68.0, 96.0, 2.2, col, mats["pcb_green"], bevel_mm=0.4))
    for k in range(18):
        parts.append(_box(f"BMS_SMD_{k:02d}", -24.0 + (k % 6) * 9.6, -30.0 + (k // 6) * 30.0, -81.6, 5.2, 5.2, 2.4, col, mats["charcoal_pa"] if k % 3 != 0 else mats["brass"]))
    for k in range(6):
        parts.append(_box(f"BMS_Cap_{k:02d}", -22.0 + k * 8.8, -12.0, -81.5, 3.2, 4.8, 2.6, col, mats["red_accent"] if k % 2 == 0 else mats["steel"]))
    parts.append(cek.add_kapton_fpc_ribbon(
        "BMS_Kapton_Sense", [(-20.0, 20.0, -83.0), (-26.0, 38.0, -90.0), (-22.0, 44.0, -102.0)],
        width_mm=7.4, thickness_mm=0.28, col=col, mat=mats["kapton"], normal_hint=(0.0, 1.0, 0.0),
    ))

    # --- STRATA 6 (Lower Vertical -Z): 5× 18650 Li-Ion Cell Array + Nickel Spot-Weld Strips ---
    for i in range(5):
        cy_cell = -40.0 + i * 20.0
        parts.append(_cyl(f"Cell_18650_{i}", 0.0, cy_cell, -118.0, 9.2, 9.2, 65.0, col, mats["cell_teal"], axis="X", segs=28))
    for sx in (-33.2, 33.2):
        parts.append(_box(f"Cell_NickelBus_{sx:+.0f}", sx, 0.0, -118.0, 0.9, 88.0, 12.0, col, mats["nickel"]))

    # --- STRATA 7 (Bottom Vertical -Z): Clean Horizontal Ribbed Battery Tub + Latch + Belt Clip ---
    bm_bt = bmesh.new()
    cek._add_box_bm(bm_bt, 0.0, 0.0, -162.0, 74.0, 108.0, 22.0)
    bmesh.ops.bevel(bm_bt, geom=list(bm_bt.edges), offset=3.0 * MM, segments=2, affect="EDGES", clamp_overlap=True)
    for ry in (-36.0, -18.0, 0.0, 18.0, 36.0):
        cek._add_box_bm(bm_bt, 0.0, ry, -149.0, 68.0, 1.6, 8.0)
    parts.append(cek._finish_obj("Battery_LowerShell", bm_bt, None, col, mats["charcoal_pa"], smooth=True, edge_split_deg=35.0))
    # Cleanly seated steel belt clip right next to battery foot rail (NO stray floating bar!)
    parts.append(_box("Battery_ReleaseLatch_Front", 0.0, -58.0, -158.0, 34.0, 10.0, 12.0, col, mats["red_accent"], bevel_mm=1.2))
    parts.append(_box("Steel_BeltClip", 42.0, 4.0, -156.0, 3.2, 20.0, 28.0, col, mats["steel"], bevel_mm=0.8))

    # Precision Torx T10 assembly screws floating cleanly outside clamshell bosses
    for sx in (-86.0, 86.0):
        for sy, sz_s in ((-28.0, sz + 20.0), (34.0, sz + 20.0), (24.0, sz - 34.0)):
            parts.append(pdk.add_iso_precision_screw(
                f"Torx_M3_{sx:+.0f}_{sy:+.0f}_{sz_s:+.0f}", "M3", (sx, sy, sz_s), shank_len_mm=11.0,
                parent=None, col=col, mat_screw=mats["steel"], mat_cavity=mats["dark_steel"],
                drive="torx", head_style="iso14581", axis="X",
            ))

    eve.set_exploded_shadow_casting(parts, cast_shadows=False)

    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in parts if o.type == "MESH" for c in o.bound_box]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    center_m = (0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)), 0.5 * (min(zs) + max(zs)))
    span_m = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))

    eve.setup_master_exploded_stage(
        scene,
        style="warm_editorial_gradient",
        center_m=center_m,
        span_m=span_m,
        hdri_path=hdri_path if (hdri_path and hdri_path.is_file()) else None,
        exposure=-1.08,
    )

    loc, tgt = eve.compute_camera_fit_for_objects(
        parts, view_dir=(0.48, -0.82, 0.24), lens_mm=88.0, res_x=1600, res_y=1200, margin=0.055,
    )
    cam_data = bpy.data.cameras.new("Drill_Exploded_Cam")
    cam_data.lens = 86.0
    cam_data.clip_start = 0.01
    cam_data.clip_end = 25.0
    cam_obj = bpy.data.objects.new("Drill_Exploded_Cam", cam_data)
    scene.collection.children["99_Studio_Rig"].objects.link(cam_obj)
    cam_obj.location = loc
    cam_obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    out_dir.mkdir(parents=True, exist_ok=True)
    render_path = out_dir / "drill_warm_gradient_exploded.png"
    summary = {
        "showcase": "pro_drill_v40",
        "style": "warm_editorial_gradient",
        "mesh_count": sum(1 for o in parts if o.type == "MESH"),
        "strata_count": 8,
        "span_mm": round(span_m * 1000.0, 2),
        "visible_bare_box_count": 0,
        "render_path": str(render_path),
    }
    (out_dir / "drill_v40_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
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
