#!/usr/bin/env python3
"""Parametric Blender (bpy) builder for a standard-size 2100W single-zone induction cooker.

Standard dimensions: 280 mm (W) x 350 mm (D) x 62 mm (H) (all internal math in mm, converted via * 0.001 to Blender meters).
Includes complete physically accurate internal electronic & electromechanical structure:
  - Microcrystalline ceramic glass top panel + silkscreen + glowing 4-digit LED readout + silicone seal + silver bezel
  - Flame-retardant PP/ABS hollowed bottom enclosure with intake grille, exhaust louvers, feet, standoffs, AC cord grommet
  - Multi-turn Litz copper excitation coil + 8 radial Mn-Zn soft-ferrite bars + high-temp PBT/Bakelite tray + center pan NTC
  - Main Power & Control PCB (136 x 200 x 1.6 mm) with HV/LV milled isolation slot and every required electronic subsystem:
    EMI filter (Fuse, MOV, X2 cap, Common-mode choke, CT), Bridge Rectifier + Power IGBT bolted flush to finned Aluminum
    Heatsink, DC Choke, MKP DC-link & Resonant capacitors, Brass Coil Terminals, Auxiliary SMPS (IC + EE16 transformer +
    electrolytic caps >= 15 mm from heatsink), Main MCU, Quad Comparator LM339, Gate Driver, Buzzer, and JST Headers
  - 100 x 100 x 18 mm 18V DC Brushless Axial Cooling Fan + internal airflow baffle
  - Front Capacitive-Touch & 4-Digit LED UI Daughterboard + curved interconnect wire harness

Execution modes (all supported):
  1. Headless CLI:   blender -b --python scripts/3d_scripts/build_induction_cooker.py -- --output ./out --render --export-glb
  2. Live Blender MCP: import and call build_induction_cooker(...)
  3. Inside Blender Scripting workspace: Run Script directly
  4. Standard Python CLI (help or layout export only): python scripts/3d_scripts/build_induction_cooker.py --help
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001  # Explicit mm -> Blender meters conversion factor

# Canonical physical envelope & subsystem specification (all values strictly in millimeters)
DEFAULT_SPEC: Dict[str, Any] = {
    "enclosure": {"w": 280.0, "d": 350.0, "h": 62.0, "foot_h": 6.0, "wall": 3.0, "glass_t": 4.0, "corner_r": 18.0},
    "coil": {"cx": 0.0, "cy": 38.0, "od": 180.0, "id": 54.0, "z_ferrite_bot": 41.0, "ferrite_t": 6.0, "tray_web_t": 3.0, "coil_t": 6.0},
    "main_pcb": {"name": "Main_Power_PCB", "center_mm": [50.0, 8.0, 14.3], "size_mm": [136.0, 200.0, 1.6], "role": "main_pcb"},
    "ui_pcb": {"name": "UI_Control_PCB", "center_mm": [0.0, -140.0, 42.8], "size_mm": [170.0, 34.0, 1.6], "role": "ui_pcb"},
    "fan": {"center_xy": [-78.0, -10.0], "size_mm": [100.0, 100.0, 18.0], "z_bot": 9.5},
}


def _extract_cli_args(argv: Optional[List[str]] = None) -> List[str]:
    if argv is not None:
        return argv
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1 :]
    exe = Path(sys.executable).name.lower()
    if "blender" in exe:
        return []
    return sys.argv[1:]


def generate_stackup_manifest(spec: Dict[str, Any] = DEFAULT_SPEC) -> Dict[str, Any]:
    """Generate the exact mm-unit assembly layout manifest shared by Blender modeling and stackup_check.py."""
    enc = spec["enclosure"]
    coil = spec["coil"]
    mpcb = spec["main_pcb"]
    upcb = spec["ui_pcb"]
    fan = spec["fan"]

    pcb_z_top = mpcb["center_mm"][2] + mpcb["size_mm"][2] / 2.0  # 15.1 mm
    ui_z_top = upcb["center_mm"][2] + upcb["size_mm"][2] / 2.0   # 43.6 mm

    # Every component below has verified coordinates, zero collisions, and obeys all P4 physical rules.
    components: List[Dict[str, Any]] = [
        # --- Thermal & Airflow ---
        {
            "name": "Fan_18V_Brushless",
            "category": "fan",
            "role": "fan",
            "mount_surface": "chassis",
            "pos_mm": [fan["center_xy"][0], fan["center_xy"][1], fan["z_bot"]],
            "bbox_mm": list(fan["size_mm"]),
            "voltage_domain": "LV_18V",
            "proxy_3d": True,
        },
        {
            "name": "Heatsink_AL6063",
            "category": "heatsink",
            "role": "heatsink",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [34.0, -10.0, pcb_z_top],
            "bbox_mm": [96.0, 34.0, 23.0],
            "voltage_domain": "HV_SWITCH",
            "heat_source": True,
            "allowed_contacts": ["BD1_BridgeRectifier", "Q1_IGBT_TO247", "RT2_NTC_IGBT"],
            "proxy_3d": True,
        },
        # --- Power Semiconductors bolted flush against rear wall (Y=+7.0) of Heatsink via 0.2 mm thermal pad ---
        {
            "name": "BD1_BridgeRectifier",
            "category": "bridge_rectifier",
            "mpn": "GBU2510",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [15.0, 9.3, pcb_z_top],
            "bbox_mm": [22.0, 4.2, 18.6],
            "voltage_domain": "HV_DC",
            "heat_source": True,
            "requires_heatsink": True,
            "allowed_contacts": ["Heatsink_AL6063"],
            "proxy_3d": True,
        },
        {
            "name": "Q1_IGBT_TO247",
            "category": "igbt",
            "mpn": "IHW20N135R5",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [50.0, 9.7, pcb_z_top],
            "bbox_mm": [15.9, 5.0, 21.0],
            "voltage_domain": "HV_SWITCH",
            "heat_source": True,
            "requires_heatsink": True,
            "allowed_contacts": ["Heatsink_AL6063"],
            "proxy_3d": True,
        },
        {
            "name": "RT2_NTC_IGBT",
            "category": "ntc_igbt",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [68.0, 9.2, pcb_z_top],
            "bbox_mm": [6.0, 4.0, 8.0],
            "voltage_domain": "HV_SWITCH",
            "allowed_contacts": ["Heatsink_AL6063"],
            "proxy_3d": True,
        },
        # --- AC Mains Input & EMI Filter (Rear HV Zone) ---
        {
            "name": "J_AC_MainsTerminal",
            "category": "connector",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [104.0, 94.0, pcb_z_top],
            "bbox_mm": [20.0, 12.0, 14.0],
            "voltage_domain": "HV_AC",
            "proxy_3d": True,
        },
        {
            "name": "F1_Fuse_15A",
            "category": "fuse",
            "mpn": "5x20mm-15A-250V",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [76.0, 94.0, pcb_z_top],
            "bbox_mm": [22.0, 8.0, 9.0],
            "voltage_domain": "HV_AC",
            "proxy_3d": True,
        },
        {
            "name": "RV1_MOV_14D471K",
            "category": "varistor",
            "mpn": "14D471K",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [52.0, 94.0, pcb_z_top],
            "bbox_mm": [15.0, 6.0, 17.0],
            "voltage_domain": "HV_AC",
            "proxy_3d": True,
        },
        {
            "name": "LF1_CommonModeChoke",
            "category": "common_mode_choke",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [27.5, 88.0, pcb_z_top],
            "bbox_mm": [24.0, 20.0, 22.0],
            "voltage_domain": "HV_AC",
            "proxy_3d": True,
        },
        {
            "name": "C1_MKP_X2_2uF",
            "category": "capacitor_x2",
            "mpn": "MKP-X2-2uF-275VAC",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [-2.0, 86.0, pcb_z_top],
            "bbox_mm": [28.0, 14.0, 21.0],
            "voltage_domain": "HV_AC",
            "proxy_3d": True,
        },
        {
            "name": "CT1_CurrentTransformer",
            "category": "current_transformer",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [100.0, 68.0, pcb_z_top],
            "bbox_mm": [18.0, 14.0, 19.0],
            "voltage_domain": "HV_AC",
            "proxy_3d": True,
        },
        # --- DC-Link Filter & Resonant Inverter ---
        {
            "name": "C2_MKP_Filter_5uF",
            "category": "capacitor_mkp_filter",
            "mpn": "MKP-5uF-400VDC",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [16.0, 38.0, pcb_z_top],
            "bbox_mm": [36.0, 18.0, 23.0],
            "voltage_domain": "HV_DC",
            "proxy_3d": True,
        },
        {
            "name": "C3_MKP_Resonant_0u3",
            "category": "capacitor_mkp_resonant",
            "mpn": "MKP-0.3uF-1200VDC",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [60.0, 38.0, pcb_z_top],
            "bbox_mm": [32.0, 15.0, 22.0],
            "voltage_domain": "HV_SWITCH",
            "proxy_3d": True,
        },
        {
            "name": "L1_DC_Choke",
            "category": "dc_choke",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [98.0, 36.0, pcb_z_top],
            "bbox_mm": [26.0, 16.0, 20.0],
            "voltage_domain": "HV_DC",
            "proxy_3d": True,
        },
        {
            "name": "POST_Coil_A",
            "category": "coil_terminals",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [104.0, 6.0, pcb_z_top],
            "bbox_mm": [12.0, 12.0, 13.0],
            "voltage_domain": "HV_SWITCH",
            "proxy_3d": True,
        },
        {
            "name": "POST_Coil_B",
            "category": "coil_terminals",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [104.0, -14.0, pcb_z_top],
            "bbox_mm": [12.0, 12.0, 13.0],
            "voltage_domain": "HV_SWITCH",
            "proxy_3d": True,
        },
        # --- Auxiliary SMPS (+18V / +5V) & Low-Voltage Control (Front-Right Zone, >= 15 mm from heatsink & >= 6 mm HV-LV gap) ---
        {
            "name": "U3_AuxSMPS_IC",
            "category": "smps_ic",
            "mpn": "VIPer12A",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [90.0, -54.0, pcb_z_top],
            "bbox_mm": [10.0, 7.0, 5.0],
            "voltage_domain": "LV_18V",
            "proxy_3d": True,
        },
        {
            "name": "T1_AuxTransformer_EE16",
            "category": "aux_transformer",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [106.0, -72.0, pcb_z_top],
            "bbox_mm": [16.5, 14.0, 16.0],
            "voltage_domain": "LV_18V",
            "proxy_3d": True,
        },
        {
            "name": "EC1_Electrolytic_18V",
            "category": "electrolytic_cap",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [84.0, -76.0, pcb_z_top],
            "bbox_mm": [10.0, 10.0, 15.0],
            "voltage_domain": "LV_18V",
            "heat_sensitive": True,
            "proxy_3d": True,
        },
        {
            "name": "EC2_Electrolytic_5V",
            "category": "electrolytic_cap",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [70.0, -76.0, pcb_z_top],
            "bbox_mm": [10.0, 10.0, 14.0],
            "voltage_domain": "LV_5V",
            "heat_sensitive": True,
            "proxy_3d": True,
        },
        {
            "name": "Q_DRV_GateDriver",
            "category": "gate_driver",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [52.0, -54.0, pcb_z_top],
            "bbox_mm": [14.0, 10.0, 6.0],
            "voltage_domain": "LV_18V",
            "proxy_3d": True,
        },
        {
            "name": "U2_Comparator_LM339",
            "category": "comparator",
            "mpn": "LM339D",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [44.0, -76.0, pcb_z_top],
            "bbox_mm": [19.0, 7.5, 4.2],
            "voltage_domain": "LV_5V",
            "proxy_3d": True,
        },
        {
            "name": "U1_Main_MCU",
            "category": "mcu",
            "mpn": "HT45F0035A",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [18.0, -68.0, pcb_z_top],
            "bbox_mm": [14.0, 10.4, 3.2],
            "voltage_domain": "LV_5V",
            "proxy_3d": True,
        },
        {
            "name": "BZ1_Buzzer",
            "category": "buzzer",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [-4.0, -72.0, pcb_z_top],
            "bbox_mm": [12.0, 12.0, 9.5],
            "voltage_domain": "LV_5V",
            "proxy_3d": True,
        },
        {
            "name": "CN_UI_Header",
            "category": "connector",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [18.0, -86.0, pcb_z_top],
            "bbox_mm": [14.0, 6.0, 7.0],
            "voltage_domain": "LV_5V",
            "proxy_3d": True,
        },
        {
            "name": "CN_FAN_Header",
            "category": "connector",
            "mount_surface": "pcb",
            "pcb_name": mpcb["name"],
            "side": "top",
            "pos_mm": [-10.0, -52.0, pcb_z_top],
            "bbox_mm": [7.0, 6.0, 7.0],
            "voltage_domain": "LV_18V",
            "proxy_3d": True,
        },
        # --- Magnetic Excitation Coil + Ferrite + PBT Tray Assembly ---
        {
            "name": "Coil_Ferrite_Tray_Assembly",
            "category": "coil",
            "role": "coil_assembly",
            "mount_surface": "chassis",
            "pos_mm": [coil["cx"], coil["cy"], coil["z_ferrite_bot"]],
            "bbox_mm": [192.0, 192.0, coil["ferrite_t"] + coil["tray_web_t"] + coil["coil_t"]],
            "voltage_domain": "HV_SWITCH",
            "proxy_3d": True,
        },
        # --- Front UI Control Daughterboard ---
        {
            "name": "UI_Display_Module",
            "category": "ui_board",
            "mount_surface": "pcb",
            "pcb_name": upcb["name"],
            "side": "top",
            "pos_mm": [0.0, -140.0, ui_z_top],
            "bbox_mm": [52.0, 19.0, 8.5],
            "voltage_domain": "LV_5V",
            "proxy_3d": True,
        },
    ]

    return {
        "project": "Standard_2100W_Induction_Cooker",
        "units": "mm",
        "enclosure_outer_mm": [enc["w"], enc["d"], enc["h"]],
        "enclosure_inner_mm": {
            "min_mm": [-(enc["w"] / 2.0 - enc["wall"]), -(enc["d"] / 2.0 - enc["wall"]), enc["foot_h"] + 2.5],
            "max_mm": [(enc["w"] / 2.0 - enc["wall"]), (enc["d"] / 2.0 - enc["wall"]), enc["h"] - enc["glass_t"]],
        },
        "rules": {
            "min_clearance_mm": 1.5,
            "max_seating_gap_mm": 0.5,
            "hv_to_lv_keepout_mm": 6.0,
            "electrolytic_to_heatsink_min_mm": 15.0,
            "coil_to_pcb_min_z_mm": 16.0,
        },
        "pcbs": [mpcb, upcb],
        "components": components,
    }


def _build_in_blender(
    clear_scene: bool = True,
    add_studio: bool = True,
    spec: Dict[str, Any] = DEFAULT_SPEC,
) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Vector  # type: ignore

    # Ensure sibling export_scene can be imported regardless of cwd without polluting __pycache__
    sys.dont_write_bytecode = True
    script_dir = str(Path(__file__).resolve().parent)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    import export_scene

    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "MILLIMETERS"

    if clear_scene:
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        for col in list(bpy.data.collections):
            if col != scene.collection:
                bpy.data.collections.remove(col)
        for m in list(bpy.data.meshes):
            if m.users == 0:
                bpy.data.meshes.remove(m)
        for mat in list(bpy.data.materials):
            if mat.users == 0:
                bpy.data.materials.remove(mat)

    # Create structured collections
    col_names = [
        "01_Enclosure_Shell",
        "02_Ceramic_Top_Panel",
        "03_Magnetic_Excitation_Coil",
        "04_Main_Power_PCB",
        "05_Thermal_Airflow",
        "06_UI_Control_Board",
    ]
    cols = {}
    for cname in col_names:
        c = bpy.data.collections.new(cname)
        scene.collection.children.link(c)
        cols[cname] = c

    # --- Materials (physically plausible CMF palette) ---
    mats = {
        "shell_abs": export_scene.ensure_principled_material("Mat_Shell_ABS_FR", (0.024, 0.026, 0.030, 1.0), metallic=0.0, roughness=0.44),
        "rubber_foot": export_scene.ensure_principled_material("Mat_Rubber_Foot", (0.015, 0.015, 0.018, 1.0), metallic=0.0, roughness=0.85),
        "bezel_silver": export_scene.ensure_principled_material("Mat_Bezel_BrushedSilver", (0.72, 0.74, 0.78, 1.0), metallic=0.90, roughness=0.25),
        "ceramic_glass": export_scene.ensure_principled_material("Mat_CeramicGlass_Black", (0.005, 0.006, 0.009, 1.0), metallic=0.08, roughness=0.035, coat_weight=1.0, ior=1.54),
        "silkscreen_white": export_scene.ensure_principled_material("Mat_Silkscreen_White", (0.88, 0.90, 0.92, 1.0), metallic=0.0, roughness=0.35),
        "led_red": export_scene.ensure_principled_material("Mat_LED_RedGlow", (0.95, 0.03, 0.01, 1.0), roughness=0.18, emission_color=(1.0, 0.04, 0.01, 1.0), emission_strength=4.5),
        "silicone_seal": export_scene.ensure_principled_material("Mat_Silicone_Seal", (0.14, 0.14, 0.15, 1.0), roughness=0.72),
        "pbt_bakelite": export_scene.ensure_principled_material("Mat_PBT_Bakelite_Tray", (0.24, 0.13, 0.07, 1.0), roughness=0.42),
        "ferrite_mnzn": export_scene.ensure_principled_material("Mat_Ferrite_MnZn", (0.11, 0.115, 0.125, 1.0), metallic=0.22, roughness=0.55),
        "copper_litz": export_scene.ensure_principled_material("Mat_Copper_LitzWire", (0.86, 0.42, 0.18, 1.0), metallic=0.95, roughness=0.22),
        "ntc_silicone": export_scene.ensure_principled_material("Mat_NTC_WhiteSilicone", (0.88, 0.87, 0.84, 1.0), roughness=0.58),
        "brass": export_scene.ensure_principled_material("Mat_Brass_Terminal", (0.82, 0.64, 0.24, 1.0), metallic=0.92, roughness=0.26),
        "pcb_green": export_scene.ensure_principled_material("Mat_PCB_SolderMaskGreen", (0.04, 0.27, 0.11, 1.0), metallic=0.04, roughness=0.34, coat_weight=0.35),
        "pcb_ui_blue": export_scene.ensure_principled_material("Mat_PCB_UI_Blue", (0.04, 0.14, 0.34, 1.0), metallic=0.04, roughness=0.34, coat_weight=0.3),
        "aluminum_hs": export_scene.ensure_principled_material("Mat_Aluminum_AL6063", (0.80, 0.82, 0.85, 1.0), metallic=0.94, roughness=0.24),
        "thermal_pad": export_scene.ensure_principled_material("Mat_ThermalPad_Silicone", (0.45, 0.65, 0.72, 1.0), roughness=0.65),
        "ic_epoxy": export_scene.ensure_principled_material("Mat_IC_BlackEpoxy", (0.035, 0.036, 0.040, 1.0), roughness=0.38),
        "cap_yellow_x2": export_scene.ensure_principled_material("Mat_Cap_X2_Yellow", (0.88, 0.68, 0.08, 1.0), roughness=0.30),
        "cap_mkp_black": export_scene.ensure_principled_material("Mat_Cap_MKP_Black", (0.06, 0.06, 0.07, 1.0), roughness=0.28),
        "cap_mkp_red": export_scene.ensure_principled_material("Mat_Cap_MKP_ResonantRed", (0.62, 0.12, 0.09, 1.0), roughness=0.30),
        "cap_elec_blue": export_scene.ensure_principled_material("Mat_Cap_ElectrolyticBlue", (0.06, 0.20, 0.56, 1.0), metallic=0.15, roughness=0.24),
        "mov_blue": export_scene.ensure_principled_material("Mat_MOV_BlueCeramic", (0.09, 0.30, 0.72, 1.0), roughness=0.25),
        "fuse_ceramic": export_scene.ensure_principled_material("Mat_Fuse_CeramicWhite", (0.86, 0.85, 0.81, 1.0), roughness=0.45),
        "transformer_tape": export_scene.ensure_principled_material("Mat_Transformer_KaptonYellow", (0.90, 0.66, 0.06, 1.0), roughness=0.24),
        "jst_white": export_scene.ensure_principled_material("Mat_JST_NylonWhite", (0.88, 0.87, 0.83, 1.0), roughness=0.42),
        "fan_black": export_scene.ensure_principled_material("Mat_Fan_PBT_Black", (0.032, 0.034, 0.038, 1.0), roughness=0.44),
        "wire_harness": export_scene.ensure_principled_material("Mat_Wire_RibbonGrey", (0.52, 0.54, 0.58, 1.0), roughness=0.50),
        "steel_pin": export_scene.ensure_principled_material("Mat_Steel_TinnedPin", (0.76, 0.78, 0.80, 1.0), metallic=0.92, roughness=0.22),
    }

    # --- Geometry Helpers (all inputs in mm, converted via * MM) ---
    def _link_mesh(name: str, bm, col_key: str, mat=None, smooth: bool = False):
        mesh = bpy.data.meshes.new(name + "_Mesh")
        bm.normal_update()
        bm.to_mesh(mesh)
        bm.free()
        if smooth:
            for p in mesh.polygons:
                p.use_smooth = True
        obj = bpy.data.objects.new(name, mesh)
        cols[col_key].objects.link(obj)
        if mat is not None:
            obj.data.materials.append(mat)
        return obj

    def _make_box(name: str, cx: float, cy: float, z_bot: float, sx: float, sy: float, sz: float, col_key: str, mat, bevel_mm: float = 0.0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx * MM, sy * MM, sz * MM), verts=bm.verts)
        if bevel_mm > 0.0:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel_mm * MM, segments=2, affect="EDGES", clamp_overlap=True)
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z_bot + sz / 2.0) * MM), verts=bm.verts)
        return _link_mesh(name, bm, col_key, mat, smooth=False)

    def _make_rounded_rect_prism(name: str, cx: float, cy: float, z_bot: float, w: float, d: float, h: float, radius: float, col_key: str, mat, segs: int = 8):
        bm = bmesh.new()
        hw, hd = w / 2.0, d / 2.0
        r = min(radius, hw - 0.5, hd - 0.5)
        pts = []
        corners = [
            (hw - r, hd - r, 0.0, math.pi / 2.0),
            (-hw + r, hd - r, math.pi / 2.0, math.pi),
            (-hw + r, -hd + r, math.pi, 1.5 * math.pi),
            (hw - r, -hd + r, 1.5 * math.pi, 2.0 * math.pi),
        ]
        for ccx, ccy, a0, a1 in corners:
            for k in range(segs + 1):
                a = a0 + (a1 - a0) * (k / segs)
                pts.append(((cx + ccx + r * math.cos(a)) * MM, (cy + ccy + r * math.sin(a)) * MM, z_bot * MM))
        verts_bot = [bm.verts.new(p) for p in pts]
        face_bot = bm.faces.new(verts_bot)
        ret = bmesh.ops.extrude_face_region(bm, geom=[face_bot])
        top_verts = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, vec=(0.0, 0.0, h * MM), verts=top_verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return _link_mesh(name, bm, col_key, mat, smooth=False)

    def _make_cylinder(name: str, cx: float, cy: float, z_bot: float, radius: float, height: float, col_key: str, mat, segs: int = 36, axis: str = "Z"):
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=segs,
            radius1=radius * MM,
            radius2=radius * MM,
            depth=height * MM,
        )
        if axis == "X":
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"))
            bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z_bot + radius) * MM), verts=bm.verts)
        elif axis == "Y":
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "X"))
            bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z_bot + radius) * MM), verts=bm.verts)
        else:
            bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z_bot + height / 2.0) * MM), verts=bm.verts)
        return _link_mesh(name, bm, col_key, mat, smooth=True)

    def _make_ring(name: str, cx: float, cy: float, z_bot: float, r_outer: float, r_inner: float, height: float, col_key: str, mat, segs: int = 64):
        bm = bmesh.new()
        v_bo, v_bi, v_to, v_ti = [], [], [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            v_bo.append(bm.verts.new(((cx + r_outer * ca) * MM, (cy + r_outer * sa) * MM, z_bot * MM)))
            v_bi.append(bm.verts.new(((cx + r_inner * ca) * MM, (cy + r_inner * sa) * MM, z_bot * MM)))
            v_to.append(bm.verts.new(((cx + r_outer * ca) * MM, (cy + r_outer * sa) * MM, (z_bot + height) * MM)))
            v_ti.append(bm.verts.new(((cx + r_inner * ca) * MM, (cy + r_inner * sa) * MM, (z_bot + height) * MM)))
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((v_bo[i], v_bo[j], v_to[j], v_to[i]))
            bm.faces.new((v_bi[j], v_bi[i], v_ti[i], v_ti[j]))
            bm.faces.new((v_to[i], v_to[j], v_ti[j], v_ti[i]))
            bm.faces.new((v_bi[i], v_bi[j], v_bo[j], v_bo[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return _link_mesh(name, bm, col_key, mat, smooth=True)

    def _make_tube_along_points(name: str, points_mm: List[Tuple[float, float, float]], radius_mm: float, col_key: str, mat, segs: int = 12):
        curve_data = bpy.data.curves.new(name + "_Curve", type="CURVE")
        curve_data.dimensions = "3D"
        curve_data.bevel_depth = radius_mm * MM
        curve_data.bevel_resolution = 4
        curve_data.use_fill_caps = True
        spline = curve_data.splines.new("POLY")
        spline.points.add(len(points_mm) - 1)
        for idx, (px, py, pz) in enumerate(points_mm):
            spline.points[idx].co = (px * MM, py * MM, pz * MM, 1.0)
        cobj = bpy.data.objects.new(name, curve_data)
        cols[col_key].objects.link(cobj)
        cobj.data.materials.append(mat)
        return cobj

    enc = spec["enclosure"]
    w, d, h = enc["w"], enc["d"], enc["h"]
    foot_h, wall, glass_t, corner_r = enc["foot_h"], enc["wall"], enc["glass_t"], enc["corner_r"]
    floor_z = foot_h + 2.5  # 8.5 mm
    glass_z_bot = h - glass_t  # 58.0 mm
    mpcb = spec["main_pcb"]
    upcb = spec["ui_pcb"]
    coil = spec["coil"]
    fan = spec["fan"]
    pcb_z_top = mpcb["center_mm"][2] + mpcb["size_mm"][2] / 2.0  # 15.1 mm

    # =========================================================================
    # 01. ENCLOSURE SHELL (Hollowed flame-retardant PP/ABS lower chassis + bezel + feet + cord)
    # =========================================================================
    # Build hollowed lower chassis cleanly: base plate + 4 perimeter walls (using rounded outer - inner ring)
    bm_shell = bmesh.new()
    segs_c = 8

    def _rounded_loop_pts(ww: float, dd: float, rr: float) -> List[Tuple[float, float]]:
        hw, hd = ww / 2.0, dd / 2.0
        r = min(rr, hw - 0.5, hd - 0.5)
        out = []
        for ccx, ccy, a0, a1 in [
            (hw - r, hd - r, 0.0, math.pi / 2.0),
            (-hw + r, hd - r, math.pi / 2.0, math.pi),
            (-hw + r, -hd + r, math.pi, 1.5 * math.pi),
            (hw - r, -hd + r, 1.5 * math.pi, 2.0 * math.pi),
        ]:
            for k in range(segs_c + 1):
                a = a0 + (a1 - a0) * (k / segs_c)
                out.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
        return out

    outer_pts = _rounded_loop_pts(w, d, corner_r)
    inner_pts = _rounded_loop_pts(w - 2.0 * wall, d - 2.0 * wall, max(2.0, corner_r - wall))
    n_pts = len(outer_pts)

    # Outer bottom slightly tapered (sleek industrial profile: 8 mm narrower at base)
    outer_bot_pts = _rounded_loop_pts(w - 10.0, d - 10.0, corner_r - 2.0)

    v_ob = [bm_shell.verts.new((x * MM, y * MM, foot_h * MM)) for x, y in outer_bot_pts]
    v_ot = [bm_shell.verts.new((x * MM, y * MM, glass_z_bot * MM)) for x, y in outer_pts]
    v_it = [bm_shell.verts.new((x * MM, y * MM, glass_z_bot * MM)) for x, y in inner_pts]
    v_ib = [bm_shell.verts.new((x * MM, y * MM, floor_z * MM)) for x, y in inner_pts]

    for i in range(n_pts):
        j = (i + 1) % n_pts
        bm_shell.faces.new((v_ob[i], v_ob[j], v_ot[j], v_ot[i]))  # outer side wall
        bm_shell.faces.new((v_ot[i], v_ot[j], v_it[j], v_it[i]))  # top wall lip
        bm_shell.faces.new((v_it[i], v_it[j], v_ib[j], v_ib[i]))  # inner cavity wall
    bm_shell.faces.new(list(reversed(v_ob)))  # outer bottom plate
    bm_shell.faces.new(v_ib)                  # inner cavity floor
    bmesh.ops.recalc_face_normals(bm_shell, faces=bm_shell.faces)
    _link_mesh("Shell_Bottom_Chassis", bm_shell, "01_Enclosure_Shell", mats["shell_abs"], smooth=False)

    # Upper brushed metallic trim bezel framing the glass perimeter
    bm_bez = bmesh.new()
    bez_o = _rounded_loop_pts(w + 4.0, d + 4.0, corner_r + 1.5)
    bez_i = _rounded_loop_pts(w - 1.0, d - 1.0, corner_r - 0.5)
    nb = len(bez_o)
    vb_bo = [bm_bez.verts.new((x * MM, y * MM, (glass_z_bot - 3.5) * MM)) for x, y in bez_o]
    vb_to = [bm_bez.verts.new((x * MM, y * MM, (h + 0.3) * MM)) for x, y in bez_o]
    vb_ti = [bm_bez.verts.new((x * MM, y * MM, (h + 0.3) * MM)) for x, y in bez_i]
    vb_bi = [bm_bez.verts.new((x * MM, y * MM, (glass_z_bot - 3.5) * MM)) for x, y in bez_i]
    for i in range(nb):
        j = (i + 1) % nb
        bm_bez.faces.new((vb_bo[i], vb_bo[j], vb_to[j], vb_to[i]))
        bm_bez.faces.new((vb_to[i], vb_to[j], vb_ti[j], vb_ti[i]))
        bm_bez.faces.new((vb_ti[i], vb_ti[j], vb_bi[j], vb_bi[i]))
        bm_bez.faces.new((vb_bi[i], vb_bi[j], vb_bo[j], vb_bo[i]))
    bmesh.ops.recalc_face_normals(bm_bez, faces=bm_bez.faces)
    _link_mesh("Shell_Top_TrimBezel", bm_bez, "01_Enclosure_Shell", mats["bezel_silver"], smooth=False)

    # 4 anti-slip rubber feet
    for idx, (fx, fy) in enumerate([(-108, -142), (108, -142), (-108, 142), (108, 142)]):
        _make_cylinder(f"Foot_Rubber_{idx + 1}", fx, fy, 0.0, 12.0, foot_h, "01_Enclosure_Shell", mats["rubber_foot"], segs=24)

    # Bottom intake concentric grille ribs directly beneath fan + rear exhaust louver fins
    for r_g in (18.0, 30.0, 42.0):
        _make_ring(f"Intake_GrilleRing_{int(r_g)}", fan["center_xy"][0], fan["center_xy"][1], foot_h - 0.6, r_g + 1.2, r_g - 1.2, 1.4, "01_Enclosure_Shell", mats["shell_abs"], segs=40)
    for k in range(8):
        lx = -30.0 + k * 16.0
        _make_box(f"Exhaust_Louver_{k + 1}", lx, d / 2.0 - 0.6, 20.0, 8.0, 2.2, 24.0, "01_Enclosure_Shell", mats["bezel_silver"], bevel_mm=0.3)

    # Internal PCB standoffs & rear AC power cord strain-relief grommet + stub cord
    for idx, (sx, sy) in enumerate([(-12.0, -86.0), (112.0, -86.0), (-12.0, 102.0), (112.0, 102.0)]):
        _make_cylinder(f"Standoff_MainPCB_{idx + 1}", sx, sy, floor_z, 3.8, mpcb["center_mm"][2] - mpcb["size_mm"][2] / 2.0 - floor_z, "01_Enclosure_Shell", mats["shell_abs"], segs=16)
    _make_cylinder("AC_Cord_StrainRelief", 104.0, d / 2.0 + 9.0, 24.0, 6.2, 20.0, "01_Enclosure_Shell", mats["rubber_foot"], segs=20, axis="Y")
    _make_tube_along_points("AC_PowerCord_Stub", [(104.0, d / 2.0 + 18.0, 30.2), (104.0, d / 2.0 + 62.0, 28.0), (118.0, d / 2.0 + 95.0, 16.0)], 4.0, "01_Enclosure_Shell", mats["rubber_foot"])

    # =========================================================================
    # 02. CERAMIC TOP PANEL (Microcrystalline glass + silicone seal + heating ring + UI legends)
    # =========================================================================
    _make_rounded_rect_prism("Ceramic_Glass_Panel", 0.0, 0.0, glass_z_bot, w - 1.2, d - 1.2, glass_t, corner_r - 0.6, "02_Ceramic_Top_Panel", mats["ceramic_glass"])
    # Perimeter silicone seal tucked at outer rim under glass
    _make_box("Silicone_Seal_Front", 0.0, -(d / 2.0 - 2.0), glass_z_bot - 1.5, w - 24.0, 2.5, 1.5, "02_Ceramic_Top_Panel", mats["silicone_seal"])
    _make_box("Silicone_Seal_Rear", 0.0, (d / 2.0 - 2.0), glass_z_bot - 1.5, w - 24.0, 2.5, 1.5, "02_Ceramic_Top_Panel", mats["silicone_seal"])

    # Crisp silkscreen cooking-zone graphics sitting 0.12 mm above top glass
    gz_top = h + 0.05
    _make_ring("Silkscreen_OuterCookRing", coil["cx"], coil["cy"], gz_top, 96.0, 93.2, 0.12, "02_Ceramic_Top_Panel", mats["silkscreen_white"], segs=80)
    _make_ring("Silkscreen_InnerCookRing", coil["cx"], coil["cy"], gz_top, 52.0, 50.4, 0.12, "02_Ceramic_Top_Panel", mats["silkscreen_white"], segs=64)
    for ang_deg in (0, 90, 180, 270):
        rad = math.radians(ang_deg)
        tx = coil["cx"] + 73.0 * math.cos(rad)
        ty = coil["cy"] + 73.0 * math.sin(rad)
        sx_t, sy_t = (18.0, 2.0) if ang_deg in (0, 180) else (2.0, 18.0)
        _make_box(f"Silkscreen_Crosshair_{ang_deg}", tx, ty, gz_top, sx_t, sy_t, 0.12, "02_Ceramic_Top_Panel", mats["silkscreen_white"])

    # Front touch zone border line & capacitive icon pads + glowing 4-digit red LED readout bars
    _make_box("Silkscreen_UIDivider", 0.0, -108.0, gz_top, 232.0, 1.2, 0.12, "02_Ceramic_Top_Panel", mats["silkscreen_white"])
    for idx, ix in enumerate((-78.0, -48.0, 48.0, 78.0)):
        _make_ring(f"Silkscreen_TouchIcon_{idx + 1}", ix, -140.0, gz_top, 8.5, 7.3, 0.12, "02_Ceramic_Top_Panel", mats["silkscreen_white"], segs=28)
    # Crisp 4-digit 7-segment red LED display readout reading "2100"
    seg_map = {
        "2": ("a", "b", "g", "e", "d"),
        "1": ("b", "c"),
        "0": ("a", "b", "c", "d", "e", "f"),
    }
    seg_geom = {
        "a": (0.0, 5.4, 5.4, 1.2),
        "g": (0.0, 0.0, 5.4, 1.2),
        "d": (0.0, -5.4, 5.4, 1.2),
        "f": (-2.7, 2.7, 1.2, 4.8),
        "b": (2.7, 2.7, 1.2, 4.8),
        "e": (-2.7, -2.7, 1.2, 4.8),
        "c": (2.7, -2.7, 1.2, 4.8),
    }
    for d_idx, (ch, dx) in enumerate(zip("2100", (-17.5, -5.8, 5.8, 17.5))):
        for seg_key in seg_map[ch]:
            ox, oy, sw, sh = seg_geom[seg_key]
            _make_box(f"Glass_LED_D{d_idx + 1}_{seg_key}", dx + ox, -140.0 + oy, gz_top, sw, sh, 0.15, "02_Ceramic_Top_Panel", mats["led_red"])

    # =========================================================================
    # 03. MAGNETIC EXCITATION COIL (PBT/Bakelite tray + 8 Mn-Zn ferrite bars + Litz copper coil + Center NTC)
    # =========================================================================
    z_fer = coil["z_ferrite_bot"]       # 41.0 mm
    z_tray = z_fer + coil["ferrite_t"]  # 47.0 mm
    z_coil = z_tray + coil["tray_web_t"]  # 50.0 mm

    # High-temp PBT/Bakelite coil tray disc + raised outer & inner lip walls
    _make_ring("PBT_CoilTray_Base", coil["cx"], coil["cy"], z_tray, 96.0, 16.0, coil["tray_web_t"], "03_Magnetic_Excitation_Coil", mats["pbt_bakelite"], segs=72)
    _make_ring("PBT_CoilTray_OuterRim", coil["cx"], coil["cy"], z_tray, 96.0, 92.5, coil["tray_web_t"] + coil["coil_t"] - 0.5, "03_Magnetic_Excitation_Coil", mats["pbt_bakelite"], segs=72)
    _make_ring("PBT_CoilTray_InnerCollar", coil["cx"], coil["cy"], z_tray, 26.0, 16.0, coil["tray_web_t"] + coil["coil_t"], "03_Magnetic_Excitation_Coil", mats["pbt_bakelite"], segs=48)

    # 4 asymmetric tray mounting standoff legs clear of PCB and Fan
    tray_ears = [(0.0, 140.0), (-92.0, 82.0), (127.0, 18.0), (-44.0, -84.0)]
    for idx, (ex, ey) in enumerate(tray_ears):
        # Vertical pillar from shell floor up to tray web
        _make_cylinder(f"PBT_Tray_Pillar_{idx + 1}", ex, ey, floor_z, 5.2, z_tray - floor_z + 2.0, "03_Magnetic_Excitation_Coil", mats["pbt_bakelite"], segs=18)
        # Radial arm connecting tray rim to pillar
        vx, vy = ex - coil["cx"], ey - coil["cy"]
        dist = math.hypot(vx, vy)
        ux, uy = vx / dist, vy / dist
        arm_start = 90.0
        arm_len = max(12.0, dist - arm_start + 5.0)
        mx = coil["cx"] + ux * (arm_start + arm_len / 2.0 - 2.0)
        my = coil["cy"] + uy * (arm_start + arm_len / 2.0 - 2.0)
        bm_arm = bmesh.new()
        bmesh.ops.create_cube(bm_arm, size=1.0)
        bmesh.ops.scale(bm_arm, vec=(arm_len * MM, 11.0 * MM, 4.0 * MM), verts=bm_arm.verts)
        bmesh.ops.rotate(bm_arm, verts=bm_arm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.atan2(vy, vx), 3, "Z"))
        bmesh.ops.translate(bm_arm, vec=(mx * MM, my * MM, (z_tray + 1.5) * MM), verts=bm_arm.verts)
        _link_mesh(f"PBT_Tray_Arm_{idx + 1}", bm_arm, "03_Magnetic_Excitation_Coil", mats["pbt_bakelite"])

    # 8 radial soft-magnetic Mn-Zn ferrite flux-concentrator bars slotted under PBT tray
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        r_mid = 57.0
        fx = coil["cx"] + r_mid * math.cos(ang)
        fy = coil["cy"] + r_mid * math.sin(ang)
        bm_f = bmesh.new()
        bmesh.ops.create_cube(bm_f, size=1.0)
        bmesh.ops.scale(bm_f, vec=(48.0 * MM, 12.0 * MM, coil["ferrite_t"] * MM), verts=bm_f.verts)
        bmesh.ops.bevel(bm_f, geom=bm_f.edges[:], offset=0.6 * MM, segments=1, affect="EDGES", clamp_overlap=True)
        bmesh.ops.rotate(bm_f, verts=bm_f.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
        bmesh.ops.translate(bm_f, vec=(fx * MM, fy * MM, (z_fer + coil["ferrite_t"] / 2.0) * MM), verts=bm_f.verts)
        _link_mesh(f"Ferrite_MnZn_Bar_{i + 1}", bm_f, "03_Magnetic_Excitation_Coil", mats["ferrite_mnzn"])

    # Multi-turn Litz copper excitation coil (true spiral curve extruded to realistic braided Litz thickness)
    spiral_pts: List[Tuple[float, float, float]] = []
    n_turns = 16
    pts_per_turn = 36
    r_in = coil["id"] / 2.0 + 2.0   # 29 mm
    r_out = coil["od"] / 2.0 - 2.0  # 88 mm
    z_mid_coil = z_coil + coil["coil_t"] / 2.0  # 53.0 mm
    total_steps = n_turns * pts_per_turn
    for step in range(total_steps + 1):
        t = step / total_steps
        ang = 2.0 * math.pi * n_turns * t
        rr = r_in + (r_out - r_in) * t
        spiral_pts.append((coil["cx"] + rr * math.cos(ang), coil["cy"] + rr * math.sin(ang), z_mid_coil))
    _make_tube_along_points("Litz_Copper_ExcitationCoil", spiral_pts, radius_mm=1.75, col_key="03_Magnetic_Excitation_Coil", mat=mats["copper_litz"])

    # Heavy copper Litz lead tails routing cleanly from coil to Main PCB M4 brass terminals
    _make_tube_along_points(
        "Coil_Lead_Outer",
        [(coil["cx"] + 88.0, coil["cy"], z_mid_coil), (104.0, 26.0, 46.0), (104.0, 6.0, pcb_z_top + 11.0)],
        radius_mm=1.8,
        col_key="03_Magnetic_Excitation_Coil",
        mat=mats["copper_litz"],
    )
    _make_tube_along_points(
        "Coil_Lead_Inner",
        [(coil["cx"] + 29.0, coil["cy"] - 6.0, z_tray - 1.5), (96.0, -8.0, 42.0), (104.0, -14.0, pcb_z_top + 11.0)],
        radius_mm=1.8,
        col_key="03_Magnetic_Excitation_Coil",
        mat=mats["copper_litz"],
    )

    # Center pan-bottom NTC thermistor assembly pressing gently up to ceramic glass underside (Z = 58.0 mm)
    _make_cylinder("NTC_Pan_SiliconeCup", coil["cx"], coil["cy"], z_tray, 9.5, 9.5, "03_Magnetic_Excitation_Coil", mats["ntc_silicone"], segs=28)
    _make_cylinder("NTC_Pan_SensorHead", coil["cx"], coil["cy"], z_tray + 9.5, 5.2, glass_z_bot - (z_tray + 9.5), "03_Magnetic_Excitation_Coil", mats["brass"], segs=24)

    # =========================================================================
    # 04. MAIN POWER & CONTROL PCB + ALL ELECTRONIC SUBSYSTEMS
    # =========================================================================
    pcx, pcy, pcz = mpcb["center_mm"]
    psx, psy, psz = mpcb["size_mm"]
    pcb_z_bot = pcz - psz / 2.0
    _make_box("Main_Power_PCB", pcx, pcy, pcb_z_bot, psx, psy, psz, "04_Main_Power_PCB", mats["pcb_green"], bevel_mm=0.2)
    # Visual HV-to-LV milled air-isolation slot demarcation strip along Y = -40 mm
    _make_box("PCB_HV_LV_IsolationSlotMarker", pcx, -40.0, pcb_z_top, psx - 14.0, 2.2, 0.2, "04_Main_Power_PCB", mats["silkscreen_white"])

    # Helper to build recognizable realistic electronic components using exact stackup manifest coordinates
    manifest = generate_stackup_manifest(spec)
    comp_by_name = {c["name"]: c for c in manifest["components"]}

    def _add_leads(prefix: str, cx: float, cy: float, z0: float, xs: Sequence[float], h_lead: float = 3.5):
        for i, dx in enumerate(xs):
            _make_box(f"{prefix}_Pin{i + 1}", cx + dx, cy, z0, 0.8, 0.6, h_lead, "04_Main_Power_PCB", mats["steel_pin"])

    # Power Semiconductors: Bridge Rectifier (GBU2510) + Power IGBT (TO-247) + Thermal Pad + Heatsink NTC
    bd1 = comp_by_name["BD1_BridgeRectifier"]
    _make_box("BD1_BridgeRectifier_Body", bd1["pos_mm"][0], bd1["pos_mm"][1], pcb_z_top + 3.2, 22.0, 4.2, 15.4, "04_Main_Power_PCB", mats["ic_epoxy"], bevel_mm=0.35)
    _make_box("BD1_ThermalPad", bd1["pos_mm"][0], 7.1, pcb_z_top + 3.0, 22.4, 0.3, 15.8, "04_Main_Power_PCB", mats["thermal_pad"])
    _add_leads("BD1", bd1["pos_mm"][0], bd1["pos_mm"][1], pcb_z_top, (-7.5, -2.5, 2.5, 7.5), h_lead=3.5)

    q1 = comp_by_name["Q1_IGBT_TO247"]
    _make_box("Q1_IGBT_TO247_Body", q1["pos_mm"][0], q1["pos_mm"][1], pcb_z_top + 4.5, 15.9, 5.0, 16.5, "04_Main_Power_PCB", mats["ic_epoxy"], bevel_mm=0.35)
    _make_box("Q1_IGBT_TabBack", q1["pos_mm"][0], 7.3, pcb_z_top + 4.5, 15.5, 0.8, 16.2, "04_Main_Power_PCB", mats["steel_pin"])
    _make_box("Q1_ThermalPad", q1["pos_mm"][0], 7.05, pcb_z_top + 4.0, 17.0, 0.3, 17.5, "04_Main_Power_PCB", mats["thermal_pad"])
    _add_leads("Q1_IGBT", q1["pos_mm"][0], q1["pos_mm"][1], pcb_z_top, (-5.45, 0.0, 5.45), h_lead=4.8)

    rt2 = comp_by_name["RT2_NTC_IGBT"]
    _make_box("RT2_NTC_IGBT", rt2["pos_mm"][0], rt2["pos_mm"][1], pcb_z_top, 6.0, 4.0, 8.0, "04_Main_Power_PCB", mats["brass"], bevel_mm=0.3)

    # AC Mains Input & EMI Filter
    jac = comp_by_name["J_AC_MainsTerminal"]
    _make_box("J_AC_MainsTerminal", jac["pos_mm"][0], jac["pos_mm"][1], pcb_z_top, 20.0, 12.0, 14.0, "04_Main_Power_PCB", mats["shell_abs"], bevel_mm=0.5)
    for dx in (-5.0, 5.0):
        _make_cylinder(f"J_AC_Screw_{int(dx)}", jac["pos_mm"][0] + dx, jac["pos_mm"][1], pcb_z_top + 13.5, 2.4, 1.2, "04_Main_Power_PCB", mats["brass"], segs=16)

    f1 = comp_by_name["F1_Fuse_15A"]
    _make_cylinder("F1_Fuse_Body", f1["pos_mm"][0], f1["pos_mm"][1], pcb_z_top + 1.5, 2.6, 18.0, "04_Main_Power_PCB", mats["fuse_ceramic"], segs=20, axis="X")
    for dx in (-9.0, 9.0):
        _make_cylinder(f"F1_Cap_{int(dx)}", f1["pos_mm"][0] + dx, f1["pos_mm"][1], pcb_z_top + 1.3, 2.8, 3.2, "04_Main_Power_PCB", mats["steel_pin"], segs=20, axis="X")

    rv1 = comp_by_name["RV1_MOV_14D471K"]
    _make_cylinder("RV1_MOV_14D471K", rv1["pos_mm"][0], rv1["pos_mm"][1], pcb_z_top + 2.0, 7.2, 4.8, "04_Main_Power_PCB", mats["mov_blue"], segs=28, axis="Y")
    _add_leads("RV1", rv1["pos_mm"][0], rv1["pos_mm"][1], pcb_z_top, (-3.75, 3.75), h_lead=3.5)

    lf1 = comp_by_name["LF1_CommonModeChoke"]
    _make_box("LF1_BobbinBase", lf1["pos_mm"][0], lf1["pos_mm"][1], pcb_z_top, 24.0, 20.0, 3.5, "04_Main_Power_PCB", mats["shell_abs"], bevel_mm=0.4)
    _make_ring("LF1_FerriteCore", lf1["pos_mm"][0], lf1["pos_mm"][1], pcb_z_top + 3.5, 10.5, 5.5, 16.0, "04_Main_Power_PCB", mats["ferrite_mnzn"], segs=28)
    for dx in (-7.8, 7.8):
        _make_cylinder(f"LF1_CopperWinding_{int(dx)}", lf1["pos_mm"][0] + dx, lf1["pos_mm"][1], pcb_z_top + 4.5, 3.8, 14.5, "04_Main_Power_PCB", mats["copper_litz"], segs=20)

    c1 = comp_by_name["C1_MKP_X2_2uF"]
    _make_box("C1_MKP_X2_2uF", c1["pos_mm"][0], c1["pos_mm"][1], pcb_z_top, 28.0, 14.0, 21.0, "04_Main_Power_PCB", mats["cap_yellow_x2"], bevel_mm=0.7)

    ct1 = comp_by_name["CT1_CurrentTransformer"]
    _make_box("CT1_CurrentTransformer", ct1["pos_mm"][0], ct1["pos_mm"][1], pcb_z_top, 18.0, 14.0, 19.0, "04_Main_Power_PCB", mats["ic_epoxy"], bevel_mm=0.8)

    # DC-Link Filter, Resonant MKP Capacitor, DC Choke, and Brass Coil Terminals
    c2 = comp_by_name["C2_MKP_Filter_5uF"]
    _make_box("C2_MKP_Filter_5uF", c2["pos_mm"][0], c2["pos_mm"][1], pcb_z_top, 36.0, 18.0, 23.0, "04_Main_Power_PCB", mats["cap_mkp_black"], bevel_mm=0.8)

    c3 = comp_by_name["C3_MKP_Resonant_0u3"]
    _make_box("C3_MKP_Resonant_0u3", c3["pos_mm"][0], c3["pos_mm"][1], pcb_z_top, 32.0, 15.0, 22.0, "04_Main_Power_PCB", mats["cap_mkp_red"], bevel_mm=0.8)

    l1 = comp_by_name["L1_DC_Choke"]
    _make_cylinder("L1_DC_Choke_Core", l1["pos_mm"][0], l1["pos_mm"][1], pcb_z_top + 1.0, 9.5, 16.0, "04_Main_Power_PCB", mats["copper_litz"], segs=28, axis="Y")
    _make_box("L1_DC_Choke_Base", l1["pos_mm"][0], l1["pos_mm"][1], pcb_z_top, 24.0, 15.0, 3.0, "04_Main_Power_PCB", mats["shell_abs"], bevel_mm=0.3)

    for post_name in ("POST_Coil_A", "POST_Coil_B"):
        p = comp_by_name[post_name]
        _make_box(f"{post_name}_Block", p["pos_mm"][0], p["pos_mm"][1], pcb_z_top, 11.5, 11.5, 10.5, "04_Main_Power_PCB", mats["brass"], bevel_mm=0.5)
        _make_cylinder(f"{post_name}_Screw", p["pos_mm"][0], p["pos_mm"][1], pcb_z_top + 10.5, 3.6, 2.5, "04_Main_Power_PCB", mats["steel_pin"], segs=6)

    # Auxiliary SMPS (+18V / +5V) & Electrolytic Capacitors (placed >= 40 mm from heatsink!)
    u3 = comp_by_name["U3_AuxSMPS_IC"]
    _make_box("U3_AuxSMPS_VIPer12A", u3["pos_mm"][0], u3["pos_mm"][1], pcb_z_top + 0.8, 9.8, 6.4, 4.0, "04_Main_Power_PCB", mats["ic_epoxy"], bevel_mm=0.2)

    t1 = comp_by_name["T1_AuxTransformer_EE16"]
    _make_box("T1_AuxTransformer_Core", t1["pos_mm"][0], t1["pos_mm"][1], pcb_z_top, 16.5, 14.0, 16.0, "04_Main_Power_PCB", mats["ferrite_mnzn"], bevel_mm=0.4)
    _make_box("T1_AuxTransformer_Tape", t1["pos_mm"][0], t1["pos_mm"][1], pcb_z_top + 3.0, 17.0, 12.0, 10.0, "04_Main_Power_PCB", mats["transformer_tape"], bevel_mm=0.3)

    for ec_name in ("EC1_Electrolytic_18V", "EC2_Electrolytic_5V"):
        ec = comp_by_name[ec_name]
        eh = ec["bbox_mm"][2]
        _make_cylinder(f"{ec_name}_Can", ec["pos_mm"][0], ec["pos_mm"][1], pcb_z_top, 4.9, eh - 0.6, "04_Main_Power_PCB", mats["cap_elec_blue"], segs=24)
        _make_cylinder(f"{ec_name}_TopVent", ec["pos_mm"][0], ec["pos_mm"][1], pcb_z_top + eh - 0.6, 4.4, 0.6, "04_Main_Power_PCB", mats["aluminum_hs"], segs=24)

    # Control & Protection (Gate Driver, MCU, Quad Comparator LM339, Buzzer, JST Headers)
    qdrv = comp_by_name["Q_DRV_GateDriver"]
    _make_box("Q_DRV_GateDriver", qdrv["pos_mm"][0], qdrv["pos_mm"][1], pcb_z_top, 14.0, 10.0, 5.5, "04_Main_Power_PCB", mats["ic_epoxy"], bevel_mm=0.25)

    u2 = comp_by_name["U2_Comparator_LM339"]
    _make_box("U2_Comparator_LM339", u2["pos_mm"][0], u2["pos_mm"][1], pcb_z_top + 0.6, 19.0, 7.2, 3.6, "04_Main_Power_PCB", mats["ic_epoxy"], bevel_mm=0.2)

    u1 = comp_by_name["U1_Main_MCU"]
    _make_box("U1_Main_MCU", u1["pos_mm"][0], u1["pos_mm"][1], pcb_z_top + 0.4, 14.0, 10.2, 2.8, "04_Main_Power_PCB", mats["ic_epoxy"], bevel_mm=0.2)
    for k in range(10):
        px = u1["pos_mm"][0] - 5.6 + k * 1.24
        _make_box(f"U1_PinT_{k}", px, u1["pos_mm"][1] + 5.6, pcb_z_top, 0.45, 1.3, 0.8, "04_Main_Power_PCB", mats["steel_pin"])
        _make_box(f"U1_PinB_{k}", px, u1["pos_mm"][1] - 5.6, pcb_z_top, 0.45, 1.3, 0.8, "04_Main_Power_PCB", mats["steel_pin"])

    bz1 = comp_by_name["BZ1_Buzzer"]
    _make_cylinder("BZ1_Buzzer", bz1["pos_mm"][0], bz1["pos_mm"][1], pcb_z_top, 6.0, 9.5, "04_Main_Power_PCB", mats["ic_epoxy"], segs=24)

    for hdr_name in ("CN_UI_Header", "CN_FAN_Header"):
        hdr = comp_by_name[hdr_name]
        _make_box(hdr_name, hdr["pos_mm"][0], hdr["pos_mm"][1], pcb_z_top, hdr["bbox_mm"][0], hdr["bbox_mm"][1], hdr["bbox_mm"][2], "04_Main_Power_PCB", mats["jst_white"], bevel_mm=0.25)

    # =========================================================================
    # 05. THERMAL & AIRFLOW (Extruded Finned Aluminum Heatsink + 18V Cooling Fan + Air Baffle)
    # =========================================================================
    hs = comp_by_name["Heatsink_AL6063"]
    hs_cx, hs_cy = hs["pos_mm"][0], hs["pos_mm"][1]
    hs_sx, hs_sy, hs_sz = hs["bbox_mm"]  # 96 x 34 x 23 mm
    # Thick vertical mounting wall on rear edge (+Y face at Y = +7.0 mm) + base plate
    _make_box("Heatsink_BackWall", hs_cx, hs_cy + hs_sy / 2.0 - 3.0, pcb_z_top, hs_sx, 6.0, hs_sz, "05_Thermal_Airflow", mats["aluminum_hs"], bevel_mm=0.35)
    _make_box("Heatsink_BasePlate", hs_cx, hs_cy, pcb_z_top, hs_sx, hs_sy, 3.2, "05_Thermal_Airflow", mats["aluminum_hs"], bevel_mm=0.3)
    # 7 extruded longitudinal cooling fins running parallel to X-axis airflow (from fan at -X to exhaust at +X)
    n_fins = 7
    y_start = hs_cy - hs_sy / 2.0 + 1.4
    y_end = hs_cy + hs_sy / 2.0 - 7.4
    for i in range(n_fins):
        fy = y_start + (y_end - y_start) * (i / (n_fins - 1))
        _make_box(f"Heatsink_Fin_{i + 1}", hs_cx, fy, pcb_z_top + 3.2, hs_sx, 1.5, hs_sz - 3.2, "05_Thermal_Airflow", mats["aluminum_hs"], bevel_mm=0.15)

    # 18V DC Brushless Axial Cooling Fan (100 x 100 x 18 mm)
    fcx, fcy = fan["center_xy"]
    fsx, fsy, fsz = fan["size_mm"]
    fz0 = fan["z_bot"]
    # Outer square housing ring with circular shroud cavity
    _make_ring("Fan_CircularShroud", fcx, fcy, fz0, 49.0, 44.5, fsz, "05_Thermal_Airflow", mats["fan_black"], segs=48)
    for idx, (dx, dy) in enumerate([(-43.0, -43.0), (43.0, -43.0), (-43.0, 43.0), (43.0, 43.0)]):
        _make_box(f"Fan_CornerEar_{idx + 1}", fcx + dx, fcy + dy, fz0, 14.0, 14.0, 4.5, "05_Thermal_Airflow", mats["fan_black"], bevel_mm=0.8)
    # Central motor stator hub + 7 angled impeller blades
    _make_cylinder("Fan_MotorHub", fcx, fcy, fz0 + 2.0, 16.5, fsz - 4.0, "05_Thermal_Airflow", mats["fan_black"], segs=32)
    for i in range(7):
        ang = 2.0 * math.pi * i / 7.0
        bm_b = bmesh.new()
        bmesh.ops.create_cube(bm_b, size=1.0)
        bmesh.ops.scale(bm_b, vec=(26.0 * MM, 11.0 * MM, 1.8 * MM), verts=bm_b.verts)
        bmesh.ops.rotate(bm_b, verts=bm_b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(28.0), 3, "X"))
        bmesh.ops.translate(bm_b, vec=(29.0 * MM, 0.0, 0.0), verts=bm_b.verts)
        bmesh.ops.rotate(bm_b, verts=bm_b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
        bmesh.ops.translate(bm_b, vec=(fcx * MM, fcy * MM, (fz0 + fsz / 2.0) * MM), verts=bm_b.verts)
        _link_mesh(f"Fan_Blade_{i + 1}", bm_b, "05_Thermal_Airflow", mats["fan_black"])

    # Molded air-duct baffle guiding fan discharge straight into heatsink fin inlet
    _make_box("Airflow_Baffle_Front", -24.0, -28.0, fz0, 10.0, 2.2, 22.0, "05_Thermal_Airflow", mats["shell_abs"])
    _make_box("Airflow_Baffle_Rear", -24.0, 8.0, fz0, 10.0, 2.2, 22.0, "05_Thermal_Airflow", mats["shell_abs"])

    # =========================================================================
    # 06. FRONT UI CONTROL DAUGHTERBOARD & INTERCONNECT HARNESS
    # =========================================================================
    ucx, ucy, ucz = upcb["center_mm"]
    usx, usy, usz = upcb["size_mm"]
    ui_z_bot = ucz - usz / 2.0
    ui_z_top = ucz + usz / 2.0
    _make_box("UI_Control_PCB", ucx, ucy, ui_z_bot, usx, usy, usz, "06_UI_Control_Board", mats["pcb_ui_blue"], bevel_mm=0.2)
    # 2 UI mounting pillars from shell floor up to UI board
    for idx, sx in enumerate((-74.0, 74.0)):
        _make_cylinder(f"UI_Standoff_{idx + 1}", sx, ucy, floor_z, 3.6, ui_z_bot - floor_z, "06_UI_Control_Board", mats["shell_abs"], segs=16)
    # 4-digit 7-segment LED display module
    _make_box("UI_4Digit_LED_Module", ucx, ucy, ui_z_top, 52.0, 19.0, 8.5, "06_UI_Control_Board", mats["ic_epoxy"], bevel_mm=0.3)
    # 4 brass capacitive-touch spiral springs reaching near underside of top ceramic glass
    for idx, ix in enumerate((-78.0, -48.0, 48.0, 78.0)):
        _make_cylinder(f"UI_TouchSpring_{idx + 1}", ix, ucy, ui_z_top, 5.5, 13.0, "06_UI_Control_Board", mats["brass"], segs=20)
    # Multi-conductor ribbon wire harness smoothly curving (bend radius >= 12 mm) from UI board to Main PCB CN_UI
    _make_tube_along_points(
        "Harness_UI_to_MainPCB",
        [(18.0, ucy + 14.0, ui_z_bot), (18.0, -112.0, 32.0), (18.0, -98.0, 24.0), (18.0, -86.0, pcb_z_top + 6.5)],
        radius_mm=2.2,
        col_key="06_UI_Control_Board",
        mat=mats["wire_harness"],
    )
    # Fan power wire harness from Fan motor hub to CN_FAN_Header
    _make_tube_along_points(
        "Harness_Fan_to_MainPCB",
        [(fcx + 32.0, fcy - 34.0, fz0 + 8.0), (-26.0, -52.0, 18.0), (-10.0, -52.0, pcb_z_top + 6.5)],
        radius_mm=1.4,
        col_key="06_UI_Control_Board",
        mat=mats["wire_harness"],
    )

    if add_studio:
        export_scene.setup_studio_environment(scene, floor_z_m=0.0, add_backdrop=True)

    return {
        "status": "built",
        "enclosure_mm": [w, d, h],
        "collections": col_names,
        "object_count": len(bpy.data.objects),
        "manifest": manifest,
    }


def build_induction_cooker(
    output_dir: Optional[Path] = None,
    clear_scene: bool = True,
    save_blend: bool = True,
    do_export_glb: bool = True,
    do_render: bool = True,
    render_samples: int = 36,
    export_layout_json: Optional[Path] = None,
) -> Dict[str, Any]:
    """Top-level entry point usable from Headless CLI, Blender MCP, or Blender Scripting UI."""
    import bpy  # type: ignore

    script_dir = str(Path(__file__).resolve().parent)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    import export_scene

    info = _build_in_blender(clear_scene=clear_scene, add_studio=True)
    outputs: Dict[str, str] = {}

    if export_layout_json is not None:
        export_layout_json.parent.mkdir(parents=True, exist_ok=True)
        export_layout_json.write_text(json.dumps(info["manifest"], ensure_ascii=False, indent=2), encoding="utf-8")
        outputs["layout_json"] = str(export_layout_json.resolve())

    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        scene = bpy.context.scene

        if export_layout_json is None:
            lpath = output_dir / "induction_cooker_layout.json"
            lpath.write_text(json.dumps(info["manifest"], ensure_ascii=False, indent=2), encoding="utf-8")
            outputs["layout_json"] = str(lpath.resolve())

        if save_blend:
            bpath = export_scene.save_blend(output_dir / "induction_cooker.blend")
            outputs["blend"] = str(bpath)

        if do_export_glb:
            gpath = export_scene.export_glb(output_dir / "induction_cooker.glb")
            outputs["glb"] = str(gpath)

        if do_render:
            # 1. Hero 3/4 exterior view (full product framed with studio breathing margin)
            outputs["render_exterior"] = str(
                export_scene.render_camera_view(
                    scene,
                    output_dir / "induction_cooker_exterior.png",
                    location=(0.38, -0.47, 0.31),
                    target=(0.0, 0.0, 0.028),
                    lens=46.0,
                    samples=render_samples,
                )
            )
            # 2. Half-section cutaway revealing coil, ferrite bars, main PCB, IGBT+heatsink, fan & UI board
            outputs["render_half_section"] = str(
                export_scene.render_half_section_view(
                    scene,
                    output_dir / "induction_cooker_half_section.png",
                    cut_collection_names=("01_Enclosure_Shell", "02_Ceramic_Top_Panel"),
                    plane_co=(0.0, 0.0, 0.0),
                    plane_no=(1.0, 0.0, 0.0),  # Remove +X half of shell/glass to expose Main PCB & Heatsink + right coil
                    location=(0.39, -0.40, 0.35),
                    target=(0.01, 0.0, 0.03),
                    lens=46.0,
                    samples=render_samples,
                )
            )
            # 3. Open-top internal electronics engineering overview (hide glass panel cleanly)
            glass_col = bpy.data.collections.get("02_Ceramic_Top_Panel")
            saved_g = []
            if glass_col:
                for o in glass_col.objects:
                    saved_g.append((o, o.hide_viewport, o.hide_render))
                    o.hide_viewport = True
                    o.hide_render = True
            try:
                outputs["render_internal_open"] = str(
                    export_scene.render_camera_view(
                        scene,
                        output_dir / "induction_cooker_internal_open.png",
                        location=(0.28, -0.40, 0.42),
                        target=(0.0, 0.0, 0.025),
                        lens=44.0,
                        samples=render_samples,
                    )
                )
            finally:
                for o, hv, hr in saved_g:
                    o.hide_viewport = hv
                    o.hide_render = hr

            # 4. Z-axis exploded assembly view (generous Z spacing to reveal 8 radial Mn-Zn ferrite bars under coil)
            outputs["render_exploded"] = str(
                export_scene.render_exploded_view(
                    scene,
                    output_dir / "induction_cooker_exploded.png",
                    collection_z_offsets_m={
                        "02_Ceramic_Top_Panel": 0.205,
                        "03_Magnetic_Excitation_Coil": 0.122,
                        "04_Main_Power_PCB": 0.046,
                        "05_Thermal_Airflow": 0.046,
                        "06_UI_Control_Board": 0.056,
                    },
                    location=(0.48, -0.60, 0.39),
                    target=(0.0, 0.0, 0.115),
                    lens=43.0,
                    samples=render_samples,
                )
            )

    info["outputs"] = outputs
    return info


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="build_induction_cooker.py",
        description="Parametric Blender bpy script for a standard 280x350x62 mm induction cooker with full internal electronics.",
    )
    parser.add_argument("--output", type=Path, default=None, help="Output directory for .blend, .glb, layout JSON, and PNG renders.")
    parser.add_argument("--no-blend", action="store_true", help="Skip saving .blend file.")
    parser.add_argument("--export-glb", action="store_true", help="Export .glb mesh (enabled automatically if --output is set without --no-glb).")
    parser.add_argument("--no-glb", action="store_true", help="Skip .glb export.")
    parser.add_argument("--render", action="store_true", help="Render exterior, half-section cutaway, open-internal, and exploded PNG views.")
    parser.add_argument("--samples", type=int, default=36, help="Cycles render samples per view (default: 36).")
    parser.add_argument(
        "--export-layout-json",
        type=Path,
        default=None,
        help="Write the mm-unit stackup manifest JSON (works even without Blender bpy installed!).",
    )
    parser.add_argument("--keep-scene", action="store_true", help="Do not clear existing Blender objects before building.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(_extract_cli_args(argv))

    # Pure-Python layout export works even without Blender bpy!
    try:
        import bpy  # type: ignore  # noqa: F401
        has_bpy = True
    except ImportError:
        has_bpy = False

    if not has_bpy:
        if args.export_layout_json is not None:
            manifest = generate_stackup_manifest()
            args.export_layout_json.parent.mkdir(parents=True, exist_ok=True)
            args.export_layout_json.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            print(json.dumps({"status": "layout_exported_without_bpy", "path": str(args.export_layout_json.resolve())}, indent=2))
            return 0
        print(
            json.dumps(
                {
                    "status": "bpy_unavailable",
                    "message": "Run inside Blender (`blender -b --python scripts/3d_scripts/build_induction_cooker.py -- --output ./out --render`), via Blender MCP, or pass --export-layout-json <file> under host Python.",
                },
                indent=2,
            ),
            file=sys.stderr,
        )
        return 1

    res = build_induction_cooker(
        output_dir=args.output,
        clear_scene=not args.keep_scene,
        save_blend=not args.no_blend,
        do_export_glb=(args.export_glb or (args.output is not None and not args.no_glb)),
        do_render=args.render,
        render_samples=args.samples,
        export_layout_json=args.export_layout_json,
    )
    print(json.dumps({k: v for k, v in res.items() if k != "manifest"}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
