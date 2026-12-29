#!/usr/bin/env python3
"""Apple-Inspired Unibody Aluminum Compact AI Compute & Power Hub (Mac mini M4 Class) — v2.0.0 Showcase.

Demonstrates:
  - True G2/G3 curvature-continuous superellipse (squircle, n=4.6) CNC bead-blasted aluminum unibody (127x127x48 mm)
  - Zero exposed exterior fasteners + iconic 360-degree recessed floating matte-black thermal shadow plinth
  - Flush stadium/pill USB-C cutouts, chamfered 3.5 mm jack & pinpoint laser status LED
  - iFixit M4-class stacked radial internal architecture:
      * Symmetric matte-black G2-squircle Logic PCB with 3D physical raised brass/ENIG surface traces & gold test pads
      * Multi-die Silicon SoC + unified LPDDR5 dies + dense 0603/0805 decoupling + laser-welded EMI shields
      * Centralized 36-blade centrifugal blower + twin copper heatpipe finned heatsink
      * Modular screwed NVMe SSD card + matte-black folded FPC ribbons with stainless B2B brackets
      * Strictly zero-clipping verified by stackup_check.py (0 errors, 0 warnings, 0 bare boxes)

Usage:
  python build_apple_style_compute_hub.py --export-layout-json layout.json
  blender -b --python build_apple_style_compute_hub.py -- --output ./renders --render
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
MM = 0.001


def _extract_cli_args(argv: Optional[List[str]] = None) -> List[str]:
    raw = list(sys.argv[1:] if argv is None else argv)
    if "--" in raw:
        return raw[raw.index("--") + 1 :]
    return raw


def build_apple_hub_layout_spec() -> Dict[str, Any]:
    """Single source of truth for Apple-class 127x127x48 mm unibody chassis & stacked M4-style internals."""
    pcb_t = 1.6
    pcb_zc = 17.2  # Bottom = 16.4 mm (11.4 mm above 5.0 mm base floor), Top = 18.0 mm
    z_top = pcb_zc + pcb_t / 2.0  # 18.0 mm
    z_bot = pcb_zc - pcb_t / 2.0  # 16.4 mm

    enclosure_outer_mm = {"min_mm": [-63.5, -63.5, 4.5], "max_mm": [63.5, 63.5, 48.0]}
    wall_thickness_mm = [2.6, 2.6, 2.5]
    enclosure_inner_mm = {"min_mm": [-60.9, -60.9, 7.0], "max_mm": [60.9, 60.9, 45.5]}

    # Internal standoff pillars & perimeter unibody seating ledges (strictly non-intersecting components)
    enclosure_structures = [
        {"name": "Standoff_FL", "min_mm": [-54.0, -54.0, 7.0], "max_mm": [-48.0, -48.0, 16.4]},
        {"name": "Standoff_FR", "min_mm": [48.0, -54.0, 7.0], "max_mm": [54.0, -48.0, 16.4]},
        {"name": "Standoff_RL", "min_mm": [-54.0, 48.0, 7.0], "max_mm": [-48.0, 54.0, 16.4]},
        {"name": "Standoff_RR", "min_mm": [48.0, 48.0, 7.0], "max_mm": [54.0, 54.0, 16.4]},
    ]

    port_openings = [
        {"id": "PO_FRONT_USBC1", "wall": "-Y", "window_min_mm": [-21.0, 17.4], "window_max_mm": [-9.0, 22.0], "max_protrusion_mm": 0.4},
        {"id": "PO_FRONT_USBC2", "wall": "-Y", "window_min_mm": [-5.0, 17.4], "window_max_mm": [7.0, 22.0], "max_protrusion_mm": 0.4},
    ]

    # Explicit exposed surface brass/ENIG bus traces & gold test pads for macro realism!
    brass_traces = [
        {"points": [[-15.0, -52.0], [-15.0, -35.0], [-9.0, -29.0], [-9.0, -14.0]], "width_mm": 0.85, "exposed_metal": True, "brass_tint": True},
        {"points": [[-13.2, -52.0], [-13.2, -36.5], [-6.5, -29.8], [-6.5, -14.0]], "width_mm": 0.65, "exposed_metal": True, "brass_tint": True},
        {"points": [[1.0, -52.0], [1.0, -34.0], [4.5, -30.5], [4.5, -14.0]], "width_mm": 0.85, "exposed_metal": True, "brass_tint": True},
        {"points": [[2.8, -52.0], [2.8, -35.5], [7.0, -31.3], [7.0, -14.0]], "width_mm": 0.65, "exposed_metal": True, "brass_tint": True},
        {"points": [[16.0, -10.0], [26.0, -10.0], [32.0, -16.0], [32.0, -30.0]], "width_mm": 0.90, "exposed_metal": True, "brass_tint": True},
        {"points": [[16.0, -7.8], [27.5, -7.8], [34.2, -14.5], [34.2, -30.0]], "width_mm": 0.65, "exposed_metal": True, "brass_tint": True},
        {"points": [[-16.0, -10.0], [-28.0, -10.0], [-34.0, -16.0], [-34.0, -28.0]], "width_mm": 0.85, "exposed_metal": True, "brass_tint": True},
        {"points": [[-16.0, -7.8], [-29.5, -7.8], [-36.2, -14.5], [-36.2, -28.0]], "width_mm": 0.65, "exposed_metal": True, "brass_tint": True},
        {"points": [[-14.0, 2.0], [-24.0, 12.0], [-36.0, 12.0]], "width_mm": 0.95, "exposed_metal": True, "brass_tint": False},
        {"points": [[14.0, 2.0], [24.0, 12.0], [36.0, 12.0]], "width_mm": 0.95, "exposed_metal": True, "brass_tint": False},
    ]
    test_pads = [
        [-22.0, -42.0, 1.5], [-25.0, -42.0, 1.5], [-28.0, -42.0, 1.5],
        [14.0, -42.0, 1.5], [17.0, -42.0, 1.5], [20.0, -42.0, 1.5],
        [-22.0, -22.0, 1.4], [22.0, -22.0, 1.4],
        [-42.0, -6.0, 1.6], [42.0, -6.0, 1.6],
    ]

    pcbs = [
        {
            "name": "Apple_Logic_Main_PCB",
            "title_text": "UNIBODY COMPUTE LOGIC  REV 2.0  ENIG",
            "center_mm": [0.0, 0.0, pcb_zc],
            "size_mm": [112.0, 112.0, pcb_t],
            "solder_mask_color": "black",
            "pad_finish": "enig",
            "layers": 10,
            "squircle_n": 4.6,
            "traces": brass_traces,
            "test_pads": test_pads,
        }
    ]

    components: List[Dict[str, Any]] = [
        # --- CENTRAL APPLE SILICON-STYLE MULTI-DIE SOC & UNIFIED MEMORY ---
        {
            "ref": "U_SOC",
            "name": "U_SOC_Unified_Compute",
            "recipe_kind": "apple_soc_package",
            "package": "FCBGA_22x22_MultiDie",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "is_ic": True,
            "pos_mm": [0.0, -8.0, z_top],
            "bbox_mm": [22.0, 22.0, 2.4],
        },
        # --- CENTRALIZED REAR RADIAL BLOWER + COPPER FIN STACK (M4 ARCHITECTURE) ---
        {
            "ref": "FAN1",
            "name": "FAN1_Radial_Blower",
            "recipe_kind": "blower_fan",
            "package": "Blower_Fan_60",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-20.0, 26.0, z_top],
            "bbox_mm": [42.0, 42.0, 12.5],
        },
        {
            "ref": "HS1",
            "name": "HS1_Radial_Copper_FinStack",
            "recipe_kind": "heatpipe_heatsink",
            "package": "Heatpipe_FinStack_70",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "role": "heatsink",
            "pos_mm": [25.0, 26.0, z_top],
            "bbox_mm": [38.0, 24.0, 14.5],
        },
        # --- MODULAR SCREWED NVMe SSD CARD (M4 REMOVABLE MODULE) ---
        {
            "ref": "SSD1",
            "name": "SSD1_Modular_NVMe_Card",
            "recipe_kind": "modular_ssd_card",
            "package": "Apple_Modular_SSD_26x18",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-36.0, -18.0, z_top],
            "bbox_mm": [22.0, 26.0, 3.2],
        },
        # --- LASER-WELDED STAINLESS EMI SHIELDS & PMIC POWER RAIL ---
        {
            "ref": "SH1",
            "name": "SH1_Audio_WiFi_EMICan",
            "recipe_kind": "rf_shield_can",
            "package": "RF_Shield_Can_18x15",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [35.0, -14.0, z_top],
            "bbox_mm": [18.0, 15.0, 3.2],
        },
        {
            "ref": "BUS1",
            "name": "BUS1_Core_Copper_Rail",
            "recipe_kind": "copper_busbar",
            "package": "Busbar",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [36.0, -32.0, z_top],
            "bbox_mm": [22.0, 7.0, 2.0],
        },
        {
            "ref": "L1",
            "name": "L1_VCore_Phase1",
            "recipe_kind": "shielded_smd_inductor",
            "package": "Inductor_Molded_10x10",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [18.0, -25.0, z_top],
            "bbox_mm": [8.0, 8.0, 4.2],
        },
        {
            "ref": "L2",
            "name": "L2_VCore_Phase2",
            "recipe_kind": "shielded_smd_inductor",
            "package": "Inductor_Molded_10x10",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [18.0, -37.0, z_top],
            "bbox_mm": [8.0, 8.0, 4.2],
        },
        {
            "ref": "L3",
            "name": "L3_VCore_Phase3",
            "recipe_kind": "shielded_smd_inductor",
            "package": "Inductor_Molded_10x10",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-21.0, -37.5, z_top],
            "bbox_mm": [8.0, 8.0, 4.2],
        },
        # --- PMIC, THUNDERBOLT RETIMER & PRECISION CLOCK ---
        {
            "ref": "U2",
            "name": "U2_Thunderbolt_Retimer",
            "recipe_kind": "qfp",
            "package": "LQFP-32",
            "marking": "HT45F0035",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "is_ic": True,
            "pos_mm": [-6.0, -35.0, z_top],
            "bbox_mm": [9.0, 9.0, 1.6],
        },
        {
            "ref": "U3",
            "name": "U3_PMIC_QFN24",
            "recipe_kind": "qfn",
            "package": "QFN-24",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "is_ic": True,
            "pos_mm": [6.0, -35.0, z_top],
            "bbox_mm": [4.0, 4.0, 0.9],
        },
        {
            "ref": "Y1",
            "name": "Y1_24MHz_TCXO",
            "recipe_kind": "crystal_smd",
            "package": "Crystal_SMD_3225",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [6.0, -26.0, z_top],
            "bbox_mm": [3.2, 2.5, 0.9],
        },
        {
            "ref": "J_FPC1",
            "name": "J_FPC1_B2B_Bracket",
            "recipe_kind": "fpc_zif",
            "package": "FPC_ZIF_12P",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-36.0, -40.0, z_top],
            "bbox_mm": [10.0, 4.6, 2.0],
        },
        # --- FLUSH FRONT THUNDERBOLT / USB-C PORTS (ALIGNED INSIDE PILL CUTOUTS) ---
        {
            "ref": "J1",
            "name": "J1_Front_USBC_1",
            "recipe_kind": "usb_c_16p",
            "package": "USB_C_16P",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "port_opening": "PO_FRONT_USBC1",
            "pos_mm": [-15.0, -56.0, z_top],
            "bbox_mm": [9.0, 7.4, 3.3],
        },
        {
            "ref": "J2",
            "name": "J2_Front_USBC_2",
            "recipe_kind": "usb_c_16p",
            "package": "USB_C_16P",
            "pcb_name": "Apple_Logic_Main_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "port_opening": "PO_FRONT_USBC2",
            "pos_mm": [1.0, -56.0, z_top],
            "bbox_mm": [9.0, 7.4, 3.3],
        },
        # --- DENSE SYMMETRIC DECOUPLING & SENSE PASSIVES AROUND SOC & RETIMER ---
        {"ref": "C1", "name": "C1_0805_SoC_L1", "recipe_kind": "smd_capacitor", "package": "0805", "marking": "104", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "top", "domain": "LV", "pos_mm": [-16.0, -14.0, z_top], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C2", "name": "C2_0805_SoC_L2", "recipe_kind": "smd_capacitor", "package": "0805", "marking": "104", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "top", "domain": "LV", "pos_mm": [-16.0, -9.0, z_top], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C3", "name": "C3_0805_SoC_L3", "recipe_kind": "smd_capacitor", "package": "0805", "marking": "104", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "top", "domain": "LV", "pos_mm": [-16.0, -4.0, z_top], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C4", "name": "C4_0805_SoC_R1", "recipe_kind": "smd_capacitor", "package": "0805", "marking": "104", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "top", "domain": "LV", "pos_mm": [16.0, -14.0, z_top], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C5", "name": "C5_0805_SoC_R2", "recipe_kind": "smd_capacitor", "package": "0805", "marking": "104", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "top", "domain": "LV", "pos_mm": [16.0, -9.0, z_top], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C6", "name": "C6_0805_SoC_R3", "recipe_kind": "smd_capacitor", "package": "0805", "marking": "104", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "top", "domain": "LV", "pos_mm": [16.0, -4.0, z_top], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "R1", "name": "R1_1206_Sense_A", "recipe_kind": "smd_resistor", "package": "1206", "marking": "10R0", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "top", "domain": "LV", "pos_mm": [-14.0, -45.0, z_top], "bbox_mm": [3.2, 1.6, 0.6]},
        {"ref": "R2", "name": "R2_1206_Sense_B", "recipe_kind": "smd_resistor", "package": "1206", "marking": "10R0", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "top", "domain": "LV", "pos_mm": [2.0, -45.0, z_top], "bbox_mm": [3.2, 1.6, 0.6]},
        # --- BOTTOM-SIDE DOUBLE-SIDED UNDER-SOC MLCC ARRAY ---
        {"ref": "C21", "name": "C21_BOT_SoC_A", "recipe_kind": "smd_capacitor", "package": "0805", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "bottom", "domain": "LV", "pos_mm": [-5.0, -8.0, z_bot - 0.9], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C22", "name": "C22_BOT_SoC_B", "recipe_kind": "smd_capacitor", "package": "0805", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "bottom", "domain": "LV", "pos_mm": [5.0, -8.0, z_bot - 0.9], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C23", "name": "C23_BOT_SoC_C", "recipe_kind": "smd_capacitor", "package": "0805", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "bottom", "domain": "LV", "pos_mm": [0.0, -14.0, z_bot - 0.9], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C24", "name": "C24_BOT_SoC_D", "recipe_kind": "smd_capacitor", "package": "0805", "pcb_name": "Apple_Logic_Main_PCB", "mount_surface": "pcb", "side": "bottom", "domain": "LV", "pos_mm": [0.0, -2.0, z_bot - 0.9], "bbox_mm": [2.0, 1.25, 0.9]},
    ]

    return {
        "product": "Apple-Class Unibody Aluminum Compact AI Compute & Power Hub",
        "version": "2.0.0",
        "power_rating_w": 155.0,
        "enclosure_outer_mm": enclosure_outer_mm,
        "wall_thickness_mm": wall_thickness_mm,
        "enclosure_inner_mm": enclosure_inner_mm,
        "enclosure_structures": enclosure_structures,
        "port_openings": port_openings,
        "rules": {
            "min_clearance_mm": 1.4,
            "max_seating_gap_mm": 0.5,
            "hv_to_lv_keepout_mm": 6.0,
            "electrolytic_to_heatsink_min_mm": 15.0,
            "min_pcb_standoff_mm": 1.5,
        },
        "pcbs": pcbs,
        "components": components,
    }


def _build_squircle_shell_ring(
    name: str,
    outer_hx: float,
    outer_hy: float,
    wall_t: float,
    z0: float,
    z1: float,
    n: float,
    segs: int,
    col,
    mat,
    parent=None,
):
    """Build a smooth G2/G3 curvature-continuous hollow unibody aluminum perimeter wall."""
    import bpy  # type: ignore
    import bmesh  # type: ignore
    import fine_package_builder as fpb

    outer = fpb.create_g2_squircle_points(outer_hx, outer_hy, n=n, segs=segs)
    inner = fpb.create_g2_squircle_points(outer_hx - wall_t, outer_hy - wall_t, n=n, segs=segs)
    bm = bmesh.new()
    # Slight smooth bottom/top edge chamfer rings for organic Apple highlight roll!
    z_rings = [
        (z0, 0.992),
        (z0 + 1.1, 1.0),
        (z1 - 1.1, 1.0),
        (z1, 0.992),
    ]
    out_loops = []
    in_loops = []
    for zr, sc in z_rings:
        out_loops.append([bm.verts.new((px * sc * MM, py * sc * MM, zr * MM)) for px, py in outer])
        in_loops.append([bm.verts.new((px * MM, py * MM, zr * MM)) for px, py in inner])

    for r in range(len(z_rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            f_out = bm.faces.new((out_loops[r][i], out_loops[r][j], out_loops[r + 1][j], out_loops[r + 1][i]))
            f_out.smooth = True
            f_in = bm.faces.new((in_loops[r][j], in_loops[r][i], in_loops[r + 1][i], in_loops[r + 1][j]))
            f_in.smooth = True

    # Bottom and top annular caps
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((out_loops[0][j], out_loops[0][i], in_loops[0][i], in_loops[0][j]))
        bm.faces.new((out_loops[-1][i], out_loops[-1][j], in_loops[-1][j], in_loops[-1][i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    if parent is not None:
        obj.parent = parent
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def _build_squircle_cap_lid(
    name: str,
    hx: float,
    hy: float,
    z_bot: float,
    z_top: float,
    n: float,
    segs: int,
    col,
    mat,
    parent=None,
    crown_mm: float = 0.45,
):
    """Build a seamless CNC unibody top cap with smooth G2 squircle perimeter & subtle R2.2 edge roll."""
    import bpy  # type: ignore
    import bmesh  # type: ignore
    import fine_package_builder as fpb

    pts = fpb.create_g2_squircle_points(hx, hy, n=n, segs=segs)
    bm = bmesh.new()
    # Multi-step smooth top edge roll (zero harsh G0 90-deg edge!)
    profile = [
        (1.000, z_bot),
        (0.999, z_top - 1.6),
        (0.994, z_top - 0.8),
        (0.984, z_top - 0.25),
        (0.970, z_top),
    ]
    loops = []
    for sc, zr in profile:
        loops.append([bm.verts.new((px * sc * MM, py * sc * MM, zr * MM)) for px, py in pts])
    for r in range(len(loops) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((loops[r][i], loops[r][j], loops[r + 1][j], loops[r + 1][i]))
            f.smooth = True
    # Flat-crowned monolithic top face + underside face
    f_top = bm.faces.new(tuple(loops[-1]))
    f_top.smooth = False
    f_bot = bm.faces.new(tuple(reversed(loops[0])))
    f_bot.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    if parent is not None:
        obj.parent = parent
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def _build_apple_soc_package(comp: Dict[str, Any], col, mats, fpb):
    """Multi-die Apple Silicon-style FCBGA package: matte-black substrate, mirror silicon die, 2 LPDDR5 dies & micro SMD perimeter caps."""
    cx, cy, z0 = comp["pos_mm"]
    sx, sy, sz = comp["bbox_mm"]
    parent = fpb._make_parent(comp["name"], (cx, cy, z0), col)
    sub_mat = mats.get("SoC_Substrate_Black", (0.012, 0.014, 0.017, 1.0), metallic=0.0, roughness=0.68, ior=1.48, specular_ior_level=0.16, coat=0.0, surface_profile="pcb_soldermask")
    die_mat = mats.get("Silicon_Mirror_Die", (0.240, 0.270, 0.340, 1.0), metallic=0.96, roughness=0.05, f82_tint=(0.74, 0.78, 0.86, 1.0), coat=0.75, coat_roughness=0.025, surface_profile="silicon_mirror")
    ram_mat = mats.get("LPDDR5_Die_Matte", (0.011, 0.012, 0.014, 1.0), metallic=0.0, roughness=0.78, ior=1.48, specular_ior_level=0.11, coat=0.0, sheen=0.0, surface_profile="ic_epoxy")
    gold_mat = mats.get("Gold_ENIG_Pin", (0.94, 0.75, 0.30, 1.0), metallic=1.0, roughness=0.13, surface_profile="gold_plated")
    solder_mat = mats.get("Solder_Tin", (0.76, 0.78, 0.81, 1.0), metallic=1.0, roughness=0.14, surface_profile="solder_reflow")

    # Gold corner BGA alignment ring + matte-black organic package substrate
    fpb._cbox("Substrate", 0.0, 0.0, 0.25, sx, sy, 1.15, parent, col, sub_mat, bevel=0.15)
    # Mirror-polished central Compute Die (M4 style)
    fpb._cbox("Compute_Silicon_Die", -2.6, 0.0, 1.40, 11.2, 13.5, 0.95, parent, col, die_mat, bevel=0.08)
    # Twin Unified Memory LPDDR5 packages flanking on right
    fpb._cbox("LPDDR5_Die_Top", 6.2, 4.2, 1.40, 5.2, 7.2, 0.85, parent, col, ram_mat, bevel=0.08)
    fpb._cbox("LPDDR5_Die_Bot", 6.2, -4.2, 1.40, 5.2, 7.2, 0.85, parent, col, ram_mat, bevel=0.08)
    # Perimeter micro-0201 package decoupling caps + gold pin-1 triangle
    for idx in range(6):
        px = -8.0 + idx * 3.2
        fpb._cbox(f"PkgCap_N_{idx}", px, 9.2, 1.40, 0.85, 0.45, 0.40, parent, col, solder_mat)
        fpb._cbox(f"PkgCap_S_{idx}", px, -9.2, 1.40, 0.85, 0.45, 0.40, parent, col, solder_mat)
    fpb._ccyl("Pin1_GoldMark", -9.4, -9.4, 1.38, 0.55, 0.06, parent, col, gold_mat, segs=12)
    return {"name": comp["name"], "recipe_kind": "apple_soc_package", "detail_meshes": 17}


def _build_modular_ssd_card(comp: Dict[str, Any], col, mats, fpb):
    """M4-style removable matte-black modular NVMe SSD card with 2 NAND dies, gold edge fingers & single Torx screw."""
    cx, cy, z0 = comp["pos_mm"]
    sx, sy, sz = comp["bbox_mm"]
    parent = fpb._make_parent(comp["name"], (cx, cy, z0), col)
    pcb_blk = mats.get("SSD_PCB_Black", (0.012, 0.014, 0.017, 1.0), metallic=0.0, roughness=0.68, ior=1.48, specular_ior_level=0.16, coat=0.0, surface_profile="pcb_soldermask")
    nand_mat = mats.get("NAND_Epoxy_Matte", (0.011, 0.012, 0.014, 1.0), metallic=0.0, roughness=0.78, ior=1.48, specular_ior_level=0.11, coat=0.0, sheen=0.0, surface_profile="ic_epoxy")
    gold_mat = mats.get("Gold_ENIG_Pin", (0.94, 0.75, 0.30, 1.0), metallic=1.0, roughness=0.13, surface_profile="gold_plated")
    steel_mat = mats.get("Steel_Bracket", (0.68, 0.70, 0.74, 1.0), metallic=1.0, roughness=0.24, anisotropic=0.65, surface_profile="brushed_metal")

    fpb._cbox("SSD_Board", 0.0, 0.0, 1.0, sx, sy, 1.0, parent, col, pcb_blk, bevel=0.12)
    fpb._cbox("NAND_Die_A", 0.0, 4.5, 2.0, 13.5, 10.5, 1.05, parent, col, nand_mat, bevel=0.10)
    fpb._cbox("NAND_Die_B", 0.0, -6.8, 2.0, 13.5, 8.2, 1.05, parent, col, nand_mat, bevel=0.10)
    # 10 gleaming gold edge-finger contacts at connector end
    for i in range(10):
        fx = -7.2 + i * 1.6
        fpb._cbox(f"GoldFinger_{i}", fx, sy / 2.0 - 1.1, 1.98, 0.85, 2.0, 0.08, parent, col, gold_mat)
    # Single precision Torx hold-down screw at opposite end
    fpb._ccyl("SSD_Torx_Screw", 0.0, -sy / 2.0 + 1.8, 2.0, 1.65, 0.75, parent, col, steel_mat, segs=18)
    return {"name": comp["name"], "recipe_kind": "modular_ssd_card", "detail_meshes": 14}


def build_and_render_apple_hub(
    output_dir: Path,
    assets_dir: Path,
    hdri_path: Optional[Path] = None,
    do_render: bool = True,
    res_x: int = 1600,
    res_y: int = 1200,
    samples: int = 52,
) -> Dict[str, Any]:
    import bpy  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import export_scene
    import fine_package_builder as fpb
    import pcb_texture_gen
    import texture_gen

    spec = build_apple_hub_layout_spec()
    tex_dir = assets_dir / "textures" / "apple_hub_v2_0"
    tex_dir.mkdir(parents=True, exist_ok=True)
    layout_path = tex_dir / "apple_compute_hub_layout.json"
    layout_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")

    # Generate alpha stencils & 4-map matte-black ENIG + exposed brass PCB maps
    tpack = texture_gen.generate_default_pack(tex_dir)
    tex_map = dict(tpack.get("textures") or {})
    main_pcb = spec["pcbs"][0]
    top_comps = [c for c in spec["components"] if c.get("side", "top") == "top"]
    pcb_tex = pcb_texture_gen.generate_pcb_textures(main_pcb, top_comps, tex_dir, px_per_mm=16, solder_mask_color="black", pad_finish="enig")
    if not tpack.get("ok") or not pcb_tex.get("ok"):
        sys_py = shutil.which("python") or shutil.which("python3")
        if sys_py:
            helper = (
                f"import json, sys; sys.path.insert(0, {str(SCRIPT_DIR)!r}); "
                f"import texture_gen, pcb_texture_gen; from pathlib import Path; "
                f"td = Path({str(tex_dir)!r}); "
                f"tp = texture_gen.generate_default_pack(td); tm = dict(tp.get('textures') or {{}}); "
                f"doc = json.loads(Path({str(layout_path)!r}).read_text(encoding='utf-8')); "
                f"mp = doc['pcbs'][0]; mc = [c for c in doc['components'] if c.get('side','top')=='top']; "
                f"pt = pcb_texture_gen.generate_pcb_textures(mp, mc, td, px_per_mm=16, solder_mask_color='black', pad_finish='enig'); "
                f"print(json.dumps({{'tex_map': tm, 'pcb_tex': pt}}))"
            )
            proc = subprocess.run([sys_py, "-B", "-c", helper], capture_output=True, text=True, timeout=40)
            if proc.returncode == 0 and proc.stdout.strip():
                res = json.loads(proc.stdout.strip().splitlines()[-1])
                tex_map = res.get("tex_map") or tex_map
                pcb_tex = res.get("pcb_tex") or pcb_tex

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    export_scene.set_render_engine(scene)
    export_scene.setup_studio_environment(
        scene,
        floor_z_m=0.0,
        add_backdrop=True,
        hdri_path=hdri_path,
        hdri_rotation_deg=52.0,
        exposure=-0.94 if (hdri_path and hdri_path.exists()) else -0.42,
        mood="cinematic_dark",
    )
    # Calibrate studio lights for bright bead-blasted silver aluminum + specular-only reflection card (diffuse_factor=0 -> zero PCB blow-out!)
    for lobj in bpy.data.objects:
        if lobj.type == "LIGHT":
            if "Key" in lobj.name:
                lobj.data.energy *= 0.58
            elif "Rim" in lobj.name:
                lobj.data.energy *= 0.70
    spec_ld = bpy.data.lights.new("Silicon_SpecStrip_Data", type="AREA")
    spec_ld.shape = "RECTANGLE"
    spec_ld.size = 0.14
    spec_ld.size_y = 0.055
    spec_ld.energy = 0.40
    spec_ld.color = (0.82, 0.90, 1.0)
    if hasattr(spec_ld, "diffuse_factor"):
        spec_ld.diffuse_factor = 0.0
    if hasattr(spec_ld, "specular_factor"):
        spec_ld.specular_factor = 1.0
    if hasattr(spec_ld, "spread"):
        spec_ld.spread = math.radians(42.0)
    spec_obj = bpy.data.objects.new("Silicon_SpecStrip", spec_ld)
    spec_obj.location = (-0.042, 0.138, 0.275)
    from mathutils import Vector as _Vec  # type: ignore
    spec_obj.rotation_euler = (_Vec((-0.004, -0.018, 0.019)) - spec_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(spec_obj)

    col_unibody = bpy.data.collections.new("01_Unibody_Monolith_And_Plinth")
    col_ext_monolith = bpy.data.collections.new("02_Unibody_Seamless_Exterior")
    col_internals = bpy.data.collections.new("03_M4_Internals_And_PCBA")
    for c in (col_unibody, col_ext_monolith, col_internals):
        scene.collection.children.link(c)

    mats = fpb.FineMaterialBank(texture_paths=tex_map)
    recipes = fpb.load_recipes()

    # 6-Tier Reflectance-Stratified Materials: Isotropic bead-blasted silver (T2, zero radial pinch!) vs Diamond-cut chamfer (T4) vs Matte plinth/FPC (T1) vs Brushed bracket (T3)
    apple_silver = mats.get("Apple_Unibody_Silver", (0.580, 0.600, 0.620, 1.0), metallic=0.94, roughness=0.35, f82_tint=(0.90, 0.92, 0.95, 1.0), anisotropic=0.0, surface_profile="anodized_alu")
    apple_chamfer = mats.get("Apple_Port_Chamfer", (0.800, 0.815, 0.835, 1.0), metallic=1.0, roughness=0.12, f82_tint=(0.95, 0.97, 1.0, 1.0), surface_profile="gold_plated")
    plinth_black = mats.get("Apple_Plinth_MatteBlack", (0.014, 0.015, 0.018, 1.0), metallic=0.0, roughness=0.74, specular_ior_level=0.14, coat=0.0, surface_profile="polymer_matte")
    port_cavity = mats.get("Apple_Port_DarkCavity", (0.008, 0.009, 0.011, 1.0), metallic=0.0, roughness=0.88, specular_ior_level=0.08, coat=0.0, surface_profile="rubber_matte")
    led_white = mats.get("Apple_Pinpoint_LED", (0.98, 0.99, 1.0, 1.0), roughness=0.08, emission=(1.0, 0.98, 0.95, 1.0), emission_strength=5.5, surface_profile="led_emissive")
    fpc_black = mats.get("Apple_FPC_MatteBlack", (0.020, 0.021, 0.025, 1.0), metallic=0.0, roughness=0.58, specular_ior_level=0.20, coat=0.0, surface_profile="polymer_matte")
    bracket_steel = mats.get("Apple_B2B_Bracket", (0.68, 0.70, 0.74, 1.0), metallic=1.0, roughness=0.24, anisotropic=0.65, surface_profile="brushed_metal")

    # 1. RECESSED 360-DEG FLOATING MATTE-BLACK CIRCULAR THERMAL PLINTH (Z = 0.0..7.0 mm, Ø 96 mm -> iconic floating shadow gap!)
    p_base = fpb._make_parent("Unibody_Base_Root", (0.0, 0.0, 0.0), col_unibody)
    fpb._ccyl("Circular_Thermal_Plinth", 0.0, 0.0, 0.0, 47.0, 7.2, p_base, col_unibody, plinth_black, segs=72)
    # 360-deg subtle perimeter intake louver slots recessed around plinth neck
    for k in range(32):
        ang = 2.0 * math.pi * (k / 32.0)
        vx, vy = 47.1 * math.cos(ang), 47.1 * math.sin(ang)
        fpb._ccyl(f"PlinthVent_{k}", vx, vy, 1.6, 0.75, 2.6, p_base, col_unibody, port_cavity, segs=10)
    # Recessed bottom base skirt inside unibody
    _build_squircle_cap_lid("Unibody_BottomSkirt", 63.5, 63.5, 5.2, 7.2, n=4.6, segs=72, col=col_unibody, mat=apple_silver, parent=p_base)
    # Open-internal lower cutaway wall (ONLY shown when seamless exterior monolith is hidden for internal view!)
    col_open_wall = bpy.data.collections.new("02b_Open_CutWall")
    scene.collection.children.link(col_open_wall)
    _build_squircle_shell_ring("Unibody_OpenLowerWall", 63.5, 63.5, 2.6, 5.2, 34.0, n=4.6, segs=72, col=col_open_wall, mat=apple_silver, parent=p_base)

    # 2. ONE-PIECE SEAMLESS G2/G3 SQUIRCLE CNC UNIBODY MONOLITH (Z = 5.2..48.0 mm — ZERO mid-body seam!)
    p_ext_m = fpb._make_parent("Unibody_Monolith_Root", (0.0, 0.0, 0.0), col_ext_monolith)
    _build_squircle_shell_ring("Unibody_FullSeamlessWall", 63.5, 63.5, 2.6, 5.2, 46.2, n=4.6, segs=72, col=col_ext_monolith, mat=apple_silver, parent=p_ext_m)
    _build_squircle_cap_lid("Unibody_TopMonolith", 63.5, 63.5, 45.8, 48.0, n=4.6, segs=72, col=col_ext_monolith, mat=apple_silver, parent=p_ext_m)

    # Surgical Front Face Details (-Y = -63.5 mm): 2 flush pill USB-C bezels + flush 3.5mm jack + pinpoint white LED (ZERO front screws!)
    for idx, px in enumerate((-15.0, 1.0)):
        # Flush diamond-cut pill-bezel surround & dark recessed USB-C port throat
        fpb._cbox(f"Front_USBC_Bezel_{idx + 1}", px, -63.48, 17.95, 9.6, 0.30, 3.6, p_base, col_unibody, apple_chamfer, bevel=0.35)
        fpb._cbox(f"Front_USBC_Throat_{idx + 1}", px, -63.56, 18.25, 8.9, 0.25, 2.95, p_base, col_unibody, port_cavity, bevel=0.28)
        fpb._cbox(f"Front_USBC_Tongue_{idx + 1}", px, -63.60, 19.42, 6.6, 0.22, 0.65, p_base, col_unibody, plinth_black, bevel=0.06)
    # Flush chamfered 3.5 mm audio jack + pinpoint Ø 0.9 mm laser-perforated LED
    fpb._ccyl("Front_AudioJack_Ring", 17.5, -63.50, 19.7, 2.25, 0.26, p_base, col_unibody, apple_chamfer, segs=24, axis="Y")
    fpb._ccyl("Front_AudioJack_Bore", 17.5, -63.58, 19.7, 1.75, 0.26, p_base, col_unibody, port_cavity, segs=24, axis="Y")
    fpb._ccyl("Front_Pinpoint_LED", 31.0, -63.56, 19.7, 0.55, 0.22, p_base, col_unibody, led_white, segs=16, axis="Y")

    # 4 Internal M2.5 aluminum PCB standoffs
    for st in spec["enclosure_structures"]:
        smin, smax = st["min_mm"], st["max_mm"]
        fpb._ccyl(st["name"], 0.5 * (smin[0] + smax[0]), 0.5 * (smin[1] + smax[1]), smin[2], 2.8, smax[2] - smin[2], p_base, col_unibody, apple_silver, segs=18)

    # 3. SYMMETRIC MATTE-BLACK G2-SQUIRCLE LOGIC PCB WITH PHYSICAL 3D RAISED BRASS TRACES & ENIG CONTACT PADS!
    gold_3d_pads = [(tp[0], tp[1], tp[2], tp[2]) for tp in main_pcb["test_pads"]]
    fpb.build_realistic_pcb_board(
        "Apple_Logic_Main_PCB",
        pcb_w=main_pcb["size_mm"][0],
        pcb_d=main_pcb["size_mm"][1],
        pcb_t=main_pcb["size_mm"][2],
        center_mm=main_pcb["center_mm"],
        col=col_internals,
        mats=mats,
        pcb_tex=pcb_tex,
        solder_mask_color="black",
        squircle_n=4.6,
        brass_3d_traces=main_pcb["traces"],
        gold_3d_pads=gold_3d_pads,
    )

    # Matte-black folded Apple FPC interconnect ribbons + stainless B2B hold-down brackets!
    p_fpc = fpb._make_parent("Apple_FPC_Harnesses", (0.0, 0.0, 18.0), col_internals)
    fpb._cbox("FPC_Ribbon_SSD_To_Front", -36.0, -35.5, 0.15, 7.2, 9.0, 0.28, p_fpc, col_internals, fpc_black, bevel=0.05)
    fpb._cbox("FPC_Bracket_Clamp", -36.0, -40.0, 2.05, 11.2, 3.2, 0.45, p_fpc, col_internals, bracket_steel, bevel=0.06)
    fpb._ccyl("FPC_Torx_L", -40.5, -40.0, 2.48, 0.75, 0.35, p_fpc, col_internals, bracket_steel, segs=12)
    fpb._ccyl("FPC_Torx_R", -31.5, -40.0, 2.48, 0.75, 0.35, p_fpc, col_internals, bracket_steel, segs=12)

    # 4. POPULATE ALL 27 M4-CLASS INTERNAL COMPONENTS (0 BARE BOXES!)
    ledger: List[Dict[str, Any]] = []
    for comp in spec["components"]:
        rk = comp.get("recipe_kind")
        if rk == "apple_soc_package":
            ledger.append(_build_apple_soc_package(comp, col_internals, mats, fpb))
        elif rk == "modular_ssd_card":
            ledger.append(_build_modular_ssd_card(comp, col_internals, mats, fpb))
        else:
            info = fpb.build_component_fine(comp, col_internals, mats, recipes)
            if comp.get("side") == "bottom":
                pobj = bpy.data.objects.get(comp["name"])
                if pobj is not None:
                    pobj.location = (comp["pos_mm"][0] * MM, comp["pos_mm"][1] * MM, (main_pcb["center_mm"][2] - main_pcb["size_mm"][2] / 2.0) * MM)
                    pobj.rotation_euler = (math.pi, 0.0, 0.0)
            ledger.append(info)

    output_dir.mkdir(parents=True, exist_ok=True)
    renders: Dict[str, str] = {}

    if do_render:
        # View 1: Seamless Apple Unibody Exterior Hero (80mm telephoto, poised floating 360° shadow plinth + generous Ku negative space!)
        spec_obj.hide_render = True
        col_open_wall.hide_render = True
        col_open_wall.hide_viewport = True
        col_ext_monolith.hide_render = False
        col_ext_monolith.hide_viewport = False
        p_ext = output_dir / "apple_hub_exterior.png"
        export_scene.render_camera_view(
            scene, p_ext,
            location=(0.240, -0.320, 0.132),
            target=(0.0, 0.0, 0.022),
            lens=80.0, resolution=(res_x, res_y), samples=samples, dof_fstop=11.0,
        )
        renders["exterior"] = str(p_ext)

        # View 2: iFixit-Style Open Internal View (seamless shell swapped for open lower wall -> matte-black PCB, blower, copper fin-stack, SoC, SSD & brass traces!)
        spec_obj.hide_render = False
        col_ext_monolith.hide_render = True
        col_ext_monolith.hide_viewport = True
        col_open_wall.hide_render = False
        col_open_wall.hide_viewport = False
        p_open = output_dir / "apple_hub_internal_open.png"
        export_scene.render_camera_view(
            scene, p_open,
            location=(0.015, -0.205, 0.245),
            target=(0.0, 0.002, 0.018),
            lens=68.0, resolution=(res_x, res_y), samples=samples, dof_fstop=11.0,
        )
        renders["internal_open"] = str(p_open)

        # View 3: Extreme Macro Close-Up of Surface Brass/ENIG Traces, Gold Test Pads, Multi-Die Silicon SoC & SMD Solder Fillets!
        p_macro = output_dir / "apple_hub_pcb_brass_macro.png"
        export_scene.render_camera_view(
            scene, p_macro,
            location=(0.036, -0.095, 0.135),
            target=(-0.004, -0.018, 0.019),
            lens=85.0, resolution=(res_x, res_y), samples=samples, dof_fstop=6.3,
        )
        renders["pcb_brass_macro"] = str(p_macro)

    bare_boxes = sum(1 for item in ledger if item.get("fallback_box"))
    return {
        "product": spec["product"],
        "component_count": len(ledger),
        "pcb_count": len(spec["pcbs"]),
        "visible_bare_box_count": bare_boxes,
        "layout_json": str(layout_path),
        "renders": renders,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build & render Apple-class G2/G3 Unibody Aluminum Compact AI Compute Hub (v2.0.0).")
    p.add_argument("--export-layout-json", type=Path, help="Export full layout JSON (pure Python, no bpy required).")
    p.add_argument("--output", type=Path, default=Path("apple_hub_output"))
    p.add_argument("--assets-dir", type=Path, default=Path(".ecad_assets"))
    p.add_argument("--hdri", type=Path, help="Optional studio HDRI (.exr/.hdr).")
    p.add_argument("--render", action="store_true")
    p.add_argument("--res-x", type=int, default=1600)
    p.add_argument("--res-y", type=int, default=1200)
    p.add_argument("--samples", type=int, default=52)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(_extract_cli_args(argv))
    if args.export_layout_json:
        args.export_layout_json.parent.mkdir(parents=True, exist_ok=True)
        args.export_layout_json.write_text(json.dumps(build_apple_hub_layout_spec(), indent=2), encoding="utf-8")
        print(json.dumps({"status": "layout_exported_without_bpy", "path": str(args.export_layout_json)}, indent=2))
        return 0
    res = build_and_render_apple_hub(
        output_dir=args.output,
        assets_dir=args.assets_dir,
        hdri_path=args.hdri,
        do_render=args.render,
        res_x=args.res_x,
        res_y=args.res_y,
        samples=args.samples,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
