#!/usr/bin/env python3
"""Industrial 140W GaN Smart Desktop Power & USB-C Hub — Complete 3D ECAD/MCAD Showcase Builder.

Demonstrates strict zero-clipping enclosure containment, CNC anodized extruded aluminum chassis
with machined front/rear port cutouts, internal PCB guide rails & floor ribs, 4-map PBR ENIG
Main PCB with HV/LV creepage moat & woven tan FR-4 cut edges, double-sided SMT passives,
orthogonal slotted Front OLED UI daughterboard, and realistic calibrated AgX studio renders.

Usage:
  python build_smart_power_hub.py --export-layout-json layout.json
  blender -b --python build_smart_power_hub.py -- --output ./renders --render --export-glb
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


def build_hub_layout_spec() -> Dict[str, Any]:
    """Single source of truth for outer enclosure, inner cavity, cutouts, ribs, PCBs, and components.

    Every coordinate is in millimeters (mm), right-handed Z-up, resting on floor Z = 0 via 1.6 mm feet.
    Outer CNC aluminum chassis: 114 x 74 x 32 mm -> X[-57, 57], Y[-37, 37], Z[1.6, 33.6].
    Wall thickness: 2.2 mm -> Inner cavity: X[-54.8, 54.8], Y[-34.8, 34.8], Z[3.8, 31.4].
    """
    pcb_t = 1.6
    pcb_z_center = 8.6  # Bottom = 7.8 mm (4.0 mm floor standoff), Top = 9.4 mm
    z_top = pcb_z_center + pcb_t / 2.0  # 9.4 mm
    z_bot = pcb_z_center - pcb_t / 2.0  # 7.8 mm

    enclosure_outer_mm = {
        "min_mm": [-57.0, -37.0, 1.6],
        "max_mm": [57.0, 37.0, 33.6],
    }
    wall_thickness_mm = [2.2, 2.2, 2.2]
    enclosure_inner_mm = {
        "min_mm": [-54.8, -34.8, 3.8],
        "max_mm": [54.8, 34.8, 31.4],
    }

    # Internal structural ribs, PCB slide-in rails, and corner M2.5 screw bosses (zero component intersection!)
    enclosure_structures = [
        {"name": "Rail_Left_PCB_Ledge", "min_mm": [-54.8, -31.0, 5.4], "max_mm": [-52.8, 32.0, 7.8]},
        {"name": "Rail_Right_PCB_Ledge", "min_mm": [52.8, -31.0, 5.4], "max_mm": [54.8, 32.0, 7.8]},
        {"name": "Floor_Stiffening_Rib_1", "min_mm": [-48.0, -18.0, 3.8], "max_mm": [48.0, -16.4, 5.2]},
        {"name": "Floor_Stiffening_Rib_2", "min_mm": [-48.0, 14.0, 3.8], "max_mm": [48.0, 15.6, 5.2]},
        {"name": "Boss_FL_M25", "min_mm": [-54.8, -34.8, 3.8], "max_mm": [-50.8, -31.2, 7.8]},
        {"name": "Boss_FR_M25", "min_mm": [50.8, -34.8, 3.8], "max_mm": [54.8, -31.2, 7.8]},
        {"name": "Boss_RL_M25", "min_mm": [-54.8, 32.2, 3.8], "max_mm": [-50.8, 34.8, 7.8]},
        {"name": "Boss_RR_M25", "min_mm": [50.8, 32.2, 3.8], "max_mm": [54.8, 34.8, 7.8]},
    ]

    # Exact CNC machined cutouts in Front (-Y) and Rear (+Y) anodized aluminum endplates
    port_openings = [
        {
            "id": "PO_OLED_WIN",
            "wall": "-Y",
            "window_min_mm": [-39.5, 12.0],
            "window_max_mm": [-12.5, 26.0],
            "max_protrusion_mm": 0.4,
        },
        {
            "id": "PO_USBC1",
            "wall": "-Y",
            "window_min_mm": [5.1, 9.1],
            "window_max_mm": [14.9, 13.0],
            "max_protrusion_mm": 0.4,
        },
        {
            "id": "PO_USBC2",
            "wall": "-Y",
            "window_min_mm": [21.1, 9.1],
            "window_max_mm": [30.9, 13.0],
            "max_protrusion_mm": 0.4,
        },
        {
            "id": "PO_USBA1",
            "wall": "-Y",
            "window_min_mm": [36.5, 9.1],
            "window_max_mm": [49.5, 15.6],
            "max_protrusion_mm": 0.4,
        },
        {
            "id": "PO_AC_INLET",
            "wall": "+Y",
            "window_min_mm": [-47.0, 9.0],
            "window_max_mm": [-29.0, 22.8],
            "max_protrusion_mm": 0.4,
        },
    ]

    pcbs = [
        {
            "name": "Main_GaN_PCB",
            "title_text": "140W GaN PD3.1 HUB  REV 1.6  ENIG",
            "center_mm": [0.0, 0.6, pcb_z_center],
            "size_mm": [105.0, 62.8, pcb_t],
            "solder_mask_color": "green",
            "pad_finish": "enig",
            "layers": 4,
            "hv_slot_mm": {"cx": -12.0, "cy": 2.2, "sx": 46.0, "sy": 2.0},
        },
        {
            "name": "Front_OLED_UI_PCB",
            "title_text": "OLED UI SUB  REV 1.6",
            "center_mm": [-23.0, -32.8, 19.0],
            "size_mm": [42.0, 1.6, 18.4],
            "solder_mask_color": "black",
            "pad_finish": "enig",
            "layers": 2,
            "orientation": "vertical_xz",
        },
    ]

    # Components strictly verified inside inner cavity, seated on PCB (z_top = 9.4 mm, z_bot = 7.8 mm)
    components: List[Dict[str, Any]] = [
        # --- HV PRIMARY POWER ZONE (Rear +Y >= 6.5 mm, >= 8.5 mm clear of LV zone!) ---
        {
            "ref": "J4",
            "name": "J4_AC_Inlet",
            "recipe_kind": "screw_terminal",
            "package": "Terminal_2P_9.5mm",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "HV",
            "port_opening": "PO_AC_INLET",
            "pos_mm": [-38.0, 24.5, z_top],
            "bbox_mm": [16.0, 12.0, 12.0],
        },
        {
            "ref": "F1",
            "name": "F1_Glass_Fuse",
            "recipe_kind": "fuse_clips",
            "package": "Fuse_5x20",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "HV",
            "pos_mm": [-15.0, 25.5, z_top],
            "bbox_mm": [22.0, 7.0, 8.5],
        },
        {
            "ref": "RV1",
            "name": "RV1_MOV_Varistor",
            "recipe_kind": "mov_disc",
            "package": "MOV_14D471K",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "HV",
            "pos_mm": [-16.0, 14.5, z_top],
            "bbox_mm": [14.0, 5.0, 16.5],
        },
        {
            "ref": "C5",
            "name": "C5_MKP_X2_Safety",
            "recipe_kind": "mkp_cap",
            "package": "MKP_X2_2uF",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "HV",
            "pos_mm": [-37.5, 11.5, z_top],
            "bbox_mm": [24.0, 10.0, 16.5],
        },
        {
            "ref": "EC1",
            "name": "EC1_Primary_Bulk_400V",
            "recipe_kind": "electrolytic_cap",
            "package": "Radial_10x16",
            "marking": "120uF 400V",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "HV",
            "is_electrolytic": True,
            "pos_mm": [-1.0, 12.0, z_top],
            "bbox_mm": [10.0, 10.0, 17.5],
        },
        {
            "ref": "L3",
            "name": "L3_CM_Toroid_Choke",
            "recipe_kind": "cm_choke",
            "package": "Toroid_11mm",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "HV",
            "pos_mm": [8.5, 25.5, z_top],
            "bbox_mm": [11.0, 11.0, 13.0],
        },
        {
            "ref": "T1",
            "name": "T1_GaN_Transformer",
            "recipe_kind": "transformer_ee16",
            "package": "EE16_Planar",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "HV",
            "pos_mm": [25.0, 15.5, z_top],
            "bbox_mm": [16.0, 15.0, 16.0],
        },
        {
            "ref": "Q1",
            "name": "Q1_GaN_FET_TO220",
            "recipe_kind": "to_tab",
            "package": "TO-220-3",
            "marking": "NV6127",
            "with_screw": True,
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "HV",
            "is_heat_source": True,
            "requires_heatsink": True,
            "allowed_contacts": ["HS1_GaN_Thermal_Bridge"],
            "pos_mm": [43.5, 22.0, z_top],
            "bbox_mm": [10.5, 4.6, 19.5],
        },
        {
            "ref": "HS1",
            "name": "HS1_GaN_Thermal_Bridge",
            "recipe_kind": "heatsink",
            "package": "Heatsink_CNC_14x12",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "HV",
            "role": "heatsink",
            "is_heatsink": True,
            "allowed_contacts": ["Q1_GaN_FET_TO220"],
            "pos_mm": [43.5, 13.7, z_top],
            "bbox_mm": [14.0, 12.0, 19.5],
        },

        # --- LV SECONDARY & PD3.1 DIGITAL ZONE (Front -Y <= -2.5 mm, >= 9.0 mm HV-to-LV clearance!) ---
        {
            "ref": "BUS1",
            "name": "BUS1_Copper_28V_Bus",
            "recipe_kind": "copper_busbar",
            "package": "Busbar",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [26.0, -6.5, z_top],
            "bbox_mm": [28.0, 7.0, 2.0],
        },
        {
            "ref": "L1",
            "name": "L1_Buck_Inductor_C1",
            "recipe_kind": "shielded_smd_inductor",
            "package": "Inductor_Molded_10x10",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [10.0, -17.0, z_top],
            "bbox_mm": [10.0, 10.0, 4.8],
        },
        {
            "ref": "L2",
            "name": "L2_Buck_Inductor_C2",
            "recipe_kind": "shielded_smd_inductor",
            "package": "Inductor_Molded_10x10",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [26.0, -17.0, z_top],
            "bbox_mm": [10.0, 10.0, 4.8],
        },
        {
            "ref": "L4",
            "name": "L4_Buck_Inductor_USBA",
            "recipe_kind": "shielded_smd_inductor",
            "package": "Inductor_Molded_10x10",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [42.0, -17.0, z_top],
            "bbox_mm": [10.0, 10.0, 4.8],
        },
        {
            "ref": "SH1",
            "name": "SH1_PD_EMI_Shield_Can",
            "recipe_kind": "rf_shield_can",
            "package": "RF_Shield_Can_18x15",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-11.0, -12.0, z_top],
            "bbox_mm": [18.0, 14.0, 3.2],
        },
        {
            "ref": "U1",
            "name": "U1_PD_MCU_LQFP32",
            "recipe_kind": "qfp",
            "package": "LQFP-32",
            "marking": "HT45F0035",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "is_ic": True,
            "pos_mm": [-31.0, -10.5, z_top],
            "bbox_mm": [9.0, 9.0, 1.6],
        },
        {
            "ref": "Y1",
            "name": "Y1_Crystal_3225",
            "recipe_kind": "crystal_smd",
            "package": "Crystal_SMD_3225",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-23.2, -10.5, z_top],
            "bbox_mm": [3.2, 2.5, 0.9],
        },
        {
            "ref": "U2",
            "name": "U2_PD31_Ctrl_QFN24",
            "recipe_kind": "qfn",
            "package": "QFN-24",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "is_ic": True,
            "pos_mm": [-11.0, -24.5, z_top],
            "bbox_mm": [4.0, 4.0, 0.9],
        },
        {
            "ref": "U3",
            "name": "U3_CurrentSense_SOIC14",
            "recipe_kind": "soic",
            "package": "SOIC-14",
            "marking": "LM339D",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "is_ic": True,
            "pos_mm": [-32.0, -21.0, z_top],
            "bbox_mm": [8.7, 6.0, 1.7],
        },
        {
            "ref": "EC2",
            "name": "EC2_Sec_Solid_Cap_A",
            "recipe_kind": "smd_vchip_electrolytic",
            "package": "SMD_VChip_6.3x7.7",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "is_electrolytic": True,
            "pos_mm": [-45.5, -10.0, z_top],
            "bbox_mm": [6.6, 6.6, 7.7],
        },
        {
            "ref": "EC3",
            "name": "EC3_Sec_Solid_Cap_B",
            "recipe_kind": "smd_vchip_electrolytic",
            "package": "SMD_VChip_6.3x7.7",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "is_electrolytic": True,
            "pos_mm": [-45.5, -21.0, z_top],
            "bbox_mm": [6.6, 6.6, 7.7],
        },
        {
            "ref": "J5",
            "name": "J5_UI_FPC_ZIF",
            "recipe_kind": "fpc_zif",
            "package": "FPC_ZIF_12P",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-21.0, -28.2, z_top],
            "bbox_mm": [10.0, 4.6, 2.0],
        },
        {
            "ref": "SW1",
            "name": "SW1_Mode_Tactile",
            "recipe_kind": "tactile_switch",
            "package": "Tactile_SMD_6x6",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-3.0, -26.5, z_top],
            "bbox_mm": [6.0, 6.0, 4.0],
        },

        # --- FRONT EDGE HIGH-POWER PORTS (Strictly aligned inside CNC front bezel cutouts!) ---
        {
            "ref": "J1",
            "name": "J1_USBC1_140W",
            "recipe_kind": "usb_c_16p",
            "package": "USB_C_16P",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "port_opening": "PO_USBC1",
            "pos_mm": [10.0, -30.8, z_top],
            "bbox_mm": [9.0, 7.4, 3.3],
        },
        {
            "ref": "J2",
            "name": "J2_USBC2_100W",
            "recipe_kind": "usb_c_16p",
            "package": "USB_C_16P",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "port_opening": "PO_USBC2",
            "pos_mm": [26.0, -30.8, z_top],
            "bbox_mm": [9.0, 7.4, 3.3],
        },
        {
            "ref": "J3",
            "name": "J3_USBA1_30W",
            "recipe_kind": "usb_a_port",
            "package": "USB_A_Horizontal",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "port_opening": "PO_USBA1",
            "pos_mm": [43.0, -29.8, z_top],
            "bbox_mm": [12.4, 9.4, 5.8],
        },

        # --- FRONT VERTICAL OLED DISPLAY MODULE (Seated on Front_OLED_UI_PCB inside front window!) ---
        {
            "ref": "DISP1",
            "name": "DISP1_OLED_140W_Status",
            "recipe_kind": "oled_module",
            "package": "OLED_096_25x12",
            "pcb_name": "Front_OLED_UI_PCB",
            "mount_surface": "chassis",
            "domain": "LV",
            "port_opening": "PO_OLED_WIN",
            "pos_mm": [-26.0, -34.15, 13.0],
            "bbox_mm": [25.0, 1.3, 12.0],
        },

        # --- TOP-SIDE SMD DECOUPLING & CURRENT-SENSE NETWORK ---
        {
            "ref": "R1",
            "name": "R1_1206_Sense_C1",
            "recipe_kind": "smd_resistor",
            "package": "1206",
            "marking": "10R0",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [18.0, -17.0, z_top],
            "bbox_mm": [1.6, 3.2, 0.6],
            "rot_z_deg": 90.0,
        },
        {
            "ref": "R2",
            "name": "R2_1206_Sense_C2",
            "recipe_kind": "smd_resistor",
            "package": "1206",
            "marking": "10R0",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [34.0, -17.0, z_top],
            "bbox_mm": [1.6, 3.2, 0.6],
            "rot_z_deg": 90.0,
        },
        {
            "ref": "C1",
            "name": "C1_0805_Decouple_U1",
            "recipe_kind": "smd_capacitor",
            "package": "0805",
            "marking": "104",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-38.5, -10.5, z_top],
            "bbox_mm": [2.0, 1.25, 0.9],
        },
        {
            "ref": "C2",
            "name": "C2_0805_Decouple_U3",
            "recipe_kind": "smd_capacitor",
            "package": "0805",
            "marking": "104",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-39.0, -21.0, z_top],
            "bbox_mm": [2.0, 1.25, 0.9],
        },
        {
            "ref": "C3",
            "name": "C3_0603_Decouple_U2A",
            "recipe_kind": "smd_capacitor",
            "package": "0603",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-16.0, -23.0, z_top],
            "bbox_mm": [1.6, 0.8, 0.8],
        },
        {
            "ref": "C4",
            "name": "C4_0603_Decouple_U2B",
            "recipe_kind": "smd_capacitor",
            "package": "0603",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [-6.5, -21.5, z_top],
            "bbox_mm": [1.6, 0.8, 0.8],
        },
        {
            "ref": "C6",
            "name": "C6_1206_VBUS1_MLCC",
            "recipe_kind": "smd_capacitor",
            "package": "1206",
            "marking": "105",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [10.0, -24.6, z_top],
            "bbox_mm": [3.2, 1.6, 1.1],
        },
        {
            "ref": "C7",
            "name": "C7_1206_VBUS2_MLCC",
            "recipe_kind": "smd_capacitor",
            "package": "1206",
            "marking": "105",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "top",
            "domain": "LV",
            "pos_mm": [26.0, -24.6, z_top],
            "bbox_mm": [3.2, 1.6, 1.1],
        },

        # --- BOTTOM-SIDE DOUBLE-SIDED SMT DECOUPLING MLCCs (Z = 6.9..7.8 mm, 1.7 mm clear of floor ribs!) ---
        {
            "ref": "C11",
            "name": "C11_BOT_0805_U1",
            "recipe_kind": "smd_capacitor",
            "package": "0805",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "bottom",
            "domain": "LV",
            "pos_mm": [-31.0, -10.5, z_bot - 0.9],
            "bbox_mm": [2.0, 1.25, 0.9],
        },
        {
            "ref": "C12",
            "name": "C12_BOT_0805_U2",
            "recipe_kind": "smd_capacitor",
            "package": "0805",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "bottom",
            "domain": "LV",
            "pos_mm": [-11.0, -24.5, z_bot - 0.9],
            "bbox_mm": [2.0, 1.25, 0.9],
        },
        {
            "ref": "C13",
            "name": "C13_BOT_0805_L1",
            "recipe_kind": "smd_capacitor",
            "package": "0805",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "bottom",
            "domain": "LV",
            "pos_mm": [10.0, -17.5, z_bot - 0.9],
            "bbox_mm": [2.0, 1.25, 0.9],
        },
        {
            "ref": "C14",
            "name": "C14_BOT_0805_L2",
            "recipe_kind": "smd_capacitor",
            "package": "0805",
            "pcb_name": "Main_GaN_PCB",
            "mount_surface": "pcb",
            "side": "bottom",
            "domain": "LV",
            "pos_mm": [26.0, -17.5, z_bot - 0.9],
            "bbox_mm": [2.0, 1.25, 0.9],
        },
    ]

    return {
        "product": "140W GaN Smart Desktop Power & USB-C Hub",
        "version": "1.6.0",
        "power_rating_w": 140.0,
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


def _add_plate_with_cutouts(
    name: str,
    y_min: float,
    y_max: float,
    x_bounds: Tuple[float, float],
    z_bounds: Tuple[float, float],
    cutouts: List[Tuple[float, float, float, float]],
    col,
    mat,
):
    """Build a crisp solid CNC machined endplate along Y with exact rectangular through-cutouts."""
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore

    xs = sorted({x_bounds[0], x_bounds[1], *[c[0] for c in cutouts], *[c[1] for c in cutouts]})
    zs = sorted({z_bounds[0], z_bounds[1], *[c[2] for c in cutouts], *[c[3] for c in cutouts]})

    bm = bmesh.new()
    sy = (y_max - y_min) * MM
    yc = 0.5 * (y_min + y_max) * MM
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        xm = 0.5 * (x0 + x1)
        for j in range(len(zs) - 1):
            z0, z1 = zs[j], zs[j + 1]
            zm = 0.5 * (z0 + z1)
            in_cutout = any(c[0] < xm < c[1] and c[2] < zm < c[3] for c in cutouts)
            if in_cutout:
                continue
            sx = (x1 - x0) * MM
            sz = (z1 - z0) * MM
            if sx <= 1e-6 or sz <= 1e-6:
                continue
            m = Matrix.Translation((xm * MM, yc, zm * MM)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
            bmesh.ops.create_cube(bm, size=1.0, matrix=m)

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def _build_usba_port(comp: Dict[str, Any], col, mats, fpb):
    """Build a realistic horizontal stainless-shell USB-A 3.0 (blue tongue + 4 gold contacts) port."""
    cx, cy, z0 = comp["pos_mm"]
    sx, sy, sz = comp["bbox_mm"]
    parent = fpb._make_parent(comp["name"], (cx, cy, z0), col)
    steel = mats.get("Steel_USBA_Shell", (0.64, 0.66, 0.69, 1.0), metallic=1.0, roughness=0.22, f82_tint=(0.86, 0.87, 0.89, 1.0), anisotropic=0.25, surface_profile="metal_brushed")
    blue_pbt = mats.get("USBA_Blue_Tongue", (0.018, 0.240, 0.680, 1.0), metallic=0.0, roughness=0.38, ior=1.53, surface_profile="polymer_matte")
    gold = mats.get("Gold_ENIG_Pin", (1.0, 0.773, 0.307, 1.0), metallic=1.0, roughness=0.16, f82_tint=(0.971, 1.0, 0.994, 1.0), surface_profile="gold_plated")
    dark_cav = mats.get("USBA_Inner_Dark", (0.015, 0.016, 0.018, 1.0), metallic=0.0, roughness=0.70, surface_profile="polymer_matte")
    wt = 0.45
    # Top, bottom, left, right shell walls + back wall (leaving authentic open front cavity!)
    fpb._cbox("TopWall", 0.0, 0.0, sz - wt, sx, sy, wt, parent, col, steel, bevel=0.08)
    fpb._cbox("BotWall", 0.0, 0.0, 0.0, sx, sy, wt, parent, col, steel, bevel=0.08)
    fpb._cbox("LeftWall", -sx / 2.0 + wt / 2.0, 0.0, wt, wt, sy, sz - 2 * wt, parent, col, steel)
    fpb._cbox("RightWall", sx / 2.0 - wt / 2.0, 0.0, wt, wt, sy, sz - 2 * wt, parent, col, steel)
    fpb._cbox("RearWall", 0.0, sy / 2.0 - wt / 2.0, wt, sx - 2 * wt, wt, sz - 2 * wt, parent, col, dark_cav)
    # Blue USB 3.0 tongue + 4 gold front contacts
    fpb._cbox("BlueTongue", 0.0, -0.4, sz - wt - 1.75, sx - 2.0, sy - 1.6, 1.4, parent, col, blue_pbt, bevel=0.06)
    for idx, px in enumerate((-3.5, -1.0, 1.0, 3.5)):
        fpb._cbox(f"GoldContact_{idx + 1}", px, -1.2, sz - wt - 1.85, 0.9, 5.2, 0.25, parent, col, gold)
    return {"name": comp["name"], "recipe_kind": "usb_a_port", "detail_meshes": 10}


def _build_oled_module(comp: Dict[str, Any], col, mats, fpb, oled_tex_path: Optional[str]):
    """Build a crisp 0.96-inch front OLED display module with luminous status telemetry."""
    import bpy  # type: ignore
    import bmesh  # type: ignore

    cx, cy, z0 = comp["pos_mm"]
    sx, sy, sz = comp["bbox_mm"]
    parent = fpb._make_parent(comp["name"], (cx, cy, z0), col)
    bezel_mat = mats.get("OLED_Bezel_Black", (0.015, 0.016, 0.020, 1.0), metallic=0.0, roughness=0.22, coat=0.5, ior=1.52, surface_profile="glass_coated")
    fpb._cbox("OLED_Body", 0.0, 0.0, 0.0, sx, sy, sz, parent, col, bezel_mat, bevel=0.12)

    # Luminous OLED glass plane facing -Y (front bezel cutout!)
    scr_mat = bpy.data.materials.new("OLED_Active_Screen")
    scr_mat.use_nodes = True
    nodes = scr_mat.node_tree.nodes
    links = scr_mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.01, 0.012, 0.016, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.06
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.85
    if oled_tex_path and Path(oled_tex_path).exists():
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(oled_tex_path, check_existing=True)
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if "Emission Color" in bsdf.inputs:
            links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 2.6

    # Front-facing UV quad at y = -sy/2 - 0.08
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    w2, h2 = (sx - 1.6) / 2.0, (sz - 1.4) / 2.0
    yf = (-sy / 2.0 - 0.08) * MM
    zc = (sz / 2.0) * MM
    verts = [
        bm.verts.new((-w2 * MM, yf, zc - h2 * MM)),
        bm.verts.new((w2 * MM, yf, zc - h2 * MM)),
        bm.verts.new((w2 * MM, yf, zc + h2 * MM)),
        bm.verts.new((-w2 * MM, yf, zc + h2 * MM)),
    ]
    f = bm.faces.new(verts)
    for lp, uvc in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        lp[uv].uv = uvc
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("OLED_Screen_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("OLED_Screen", mesh)
    obj.parent = parent
    obj.data.materials.append(scr_mat)
    col.objects.link(obj)
    return {"name": comp["name"], "recipe_kind": "oled_module", "detail_meshes": 2}


def build_and_render_smart_hub(
    output_dir: Path,
    assets_dir: Path,
    hdri_path: Optional[Path] = None,
    do_render: bool = True,
    do_glb: bool = False,
    res_x: int = 1600,
    res_y: int = 1200,
    samples: int = 56,
) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import export_scene
    import fine_package_builder as fpb
    import pcb_texture_gen
    import texture_gen

    spec = build_hub_layout_spec()
    tex_dir = assets_dir / "textures" / "smart_hub_v1_6"
    tex_dir.mkdir(parents=True, exist_ok=True)
    layout_path = tex_dir / "smart_power_hub_layout.json"
    layout_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")

    # Generate alpha stencils, OLED screen graphic, and 4-map PBR Main PCB textures
    tpack = texture_gen.generate_default_pack(tex_dir)
    tex_map = dict(tpack.get("textures") or {})
    main_pcb = spec["pcbs"][0]
    top_main_comps = [c for c in spec["components"] if c.get("pcb_name") == "Main_GaN_PCB" and c.get("side", "top") == "top"]
    pcb_tex = pcb_texture_gen.generate_pcb_textures(main_pcb, top_main_comps, tex_dir, px_per_mm=18, solder_mask_color="green", pad_finish="enig")
    if not tpack.get("ok") or not pcb_tex.get("ok"):
        sys_py = shutil.which("python") or shutil.which("python3")
        if sys_py:
            helper = (
                f"import json, sys; sys.path.insert(0, {str(SCRIPT_DIR)!r}); "
                f"import texture_gen, pcb_texture_gen; from pathlib import Path; "
                f"td = Path({str(tex_dir)!r}); "
                f"tp = texture_gen.generate_default_pack(td); tm = dict(tp.get('textures') or {{}}); "
                f"doc = json.loads(Path({str(layout_path)!r}).read_text(encoding='utf-8')); "
                f"mp = doc['pcbs'][0]; mc = [c for c in doc['components'] if c.get('pcb_name')=='Main_GaN_PCB' and c.get('side','top')=='top']; "
                f"pt = pcb_texture_gen.generate_pcb_textures(mp, mc, td, px_per_mm=18, solder_mask_color='green', pad_finish='enig'); "
                f"print(json.dumps({{'tex_map': tm, 'pcb_tex': pt}}))"
            )
            proc = subprocess.run([sys_py, "-B", "-c", helper], capture_output=True, text=True, timeout=35)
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
        hdri_rotation_deg=48.0,
        exposure=-0.62 if (hdri_path and hdri_path.exists()) else -0.20,
        mood="cinematic_dark",
    )

    col_shell_bot = bpy.data.collections.new("01_Chassis_Lower_And_Endplates")
    col_shell_top = bpy.data.collections.new("02_Chassis_Top_Cover")
    col_pcba = bpy.data.collections.new("03_Main_PCBA_And_UI")
    for c in (col_shell_bot, col_shell_top, col_pcba):
        scene.collection.children.link(c)

    mats = fpb.FineMaterialBank(texture_paths=tex_map)
    recipes = fpb.load_recipes()

    # 6-Tier Reflectance-Stratified Space-Black CMF: Bead-blasted anodized body (T2) vs Diamond-cut silver catchlight (T4) vs Brushed screws (T3) vs Ultra-matte rubber feet (T0)
    alu_body = mats.get("Hub_CNC_Alu_Dark", (0.046, 0.050, 0.057, 1.0), metallic=0.88, roughness=0.40, f82_tint=(0.84, 0.87, 0.92, 1.0), anisotropic=0.18, surface_profile="anodized_alu")
    alu_plate = mats.get("Hub_CNC_Endplate", (0.032, 0.035, 0.041, 1.0), metallic=0.84, roughness=0.44, f82_tint=(0.80, 0.84, 0.90, 1.0), anisotropic=0.14, surface_profile="anodized_alu")
    alu_chamfer = mats.get("Hub_CNC_SilverBevel", (0.76, 0.78, 0.81, 1.0), metallic=1.0, roughness=0.11, f82_tint=(0.95, 0.96, 0.99, 1.0), anisotropic=0.20, surface_profile="gold_plated")
    screw_mat = mats.get("Stainless_M25_Screw", (0.64, 0.66, 0.70, 1.0), metallic=1.0, roughness=0.24, f82_tint=(0.86, 0.88, 0.92, 1.0), anisotropic=0.60, surface_profile="brushed_metal")
    socket_dark = mats.get("HexSocket_Recess", (0.012, 0.013, 0.016, 1.0), metallic=0.0, roughness=0.82, specular_ior_level=0.10, coat=0.0, surface_profile="rubber_matte")
    accent_orange = mats.get("Accent_RAL2004_Collar", (0.64, 0.145, 0.022, 1.0), metallic=0.0, roughness=0.56, ior=1.50, specular_ior_level=0.22, coat=0.0, surface_profile="polymer_matte")
    rubber_mat = mats.get("Silicone_Foot_Black", (0.020, 0.021, 0.024, 1.0), metallic=0.0, roughness=0.88, ior=1.46, specular_ior_level=0.08, coat=0.0, sheen=0.28, surface_profile="rubber_matte")

    # 1. LOWER EXTRUDED ALUMINUM CHASSIS + INTERNAL RAILS + FLOOR RIBS + 4 RUBBER FEET
    p_bot = fpb._make_parent("Chassis_Lower_Root", (0.0, 0.0, 0.0), col_shell_bot)
    # Bottom shell plate (Z = 1.6..3.8 mm, inside front/rear endplates Y = -34.8..+34.8)
    fpb._cbox("Bottom_Plate", 0.0, 0.0, 1.6, 114.0, 69.6, 2.2, p_bot, col_shell_bot, alu_body, bevel=0.30)
    # Left & Right extruded lower side walls (Z = 3.8..27.1 mm, leaving real 0.5 mm parting-line shadow seam below top cover!) with deep machined CNC cooling flutes!
    for sgn, nm in ((-1.0, "Left"), (1.0, "Right")):
        fpb._cbox(f"SideWall_{nm}", sgn * 55.9, 0.0, 3.8, 2.2, 69.6, 23.3, p_bot, col_shell_bot, alu_body, bevel=0.14)
        fpb._cbox(f"PartingSeam_{nm}", sgn * 55.7, 0.0, 27.1, 1.6, 69.2, 0.50, p_bot, col_shell_bot, socket_dark)
        for k in range(5):
            fz = 6.6 + k * 4.1
            fpb._cbox(f"Flute_{nm}_{k + 1}", sgn * 57.28, 0.0, fz, 0.90, 67.2, 1.45, p_bot, col_shell_bot, alu_body, bevel=0.12)
            fpb._cbox(f"FluteLip_{nm}_{k + 1}", sgn * 57.70, 0.0, fz + 0.55, 0.14, 67.0, 0.28, p_bot, col_shell_bot, alu_chamfer)

    # Internal PCB slide-in rails, floor stiffening ribs & corner M2.5 screw bosses (from exact spec!)
    for st in spec["enclosure_structures"]:
        smin, smax = st["min_mm"], st["max_mm"]
        cx = 0.5 * (smin[0] + smax[0])
        cy = 0.5 * (smin[1] + smax[1])
        fpb._cbox(st["name"], cx, cy, smin[2], smax[0] - smin[0], smax[1] - smin[1], smax[2] - smin[2], p_bot, col_shell_bot, alu_body, bevel=0.06)

    # 4 recessed silicone feet resting cleanly on Z = 0.0..1.6 mm
    for idx, (fx, fy) in enumerate(((-44.0, -25.0), (44.0, -25.0), (-44.0, 25.0), (44.0, 25.0))):
        fpb._ccyl(f"Foot_{idx + 1}", fx, fy, 0.0, 5.2, 1.6, p_bot, col_shell_bot, rubber_mat, segs=24)

    # Front CNC Machined Endplate (-Y = -37.0..-34.8 mm) with TRUE physical cutouts!
    front_cutouts = [
        (-39.5, -12.5, 12.0, 26.0),  # OLED Window
        (5.1, 14.9, 9.1, 13.0),      # USB-C1 140W
        (21.1, 30.9, 9.1, 13.0),     # USB-C2 100W
        (36.5, 49.5, 9.1, 15.6),     # USB-A1 30W
        (-5.8, -0.2, 11.4, 15.4),    # Mode button actuator slot
    ]
    _add_plate_with_cutouts("Front_CNC_Faceplate", -37.0, -34.8, (-57.0, 57.0), (1.6, 33.6), front_cutouts, col_shell_bot, alu_plate)
    # Diamond-cut C0.35 mm silver perimeter catchlight bevel rails along Front Faceplate edges!
    fpb._cbox("FrontBevel_Top", 0.0, -37.04, 33.25, 113.8, 0.22, 0.35, p_bot, col_shell_bot, alu_chamfer)
    fpb._cbox("FrontBevel_Bot", 0.0, -37.04, 1.62, 113.8, 0.22, 0.35, p_bot, col_shell_bot, alu_chamfer)
    fpb._cbox("FrontBevel_L", -56.82, -37.04, 1.95, 0.35, 0.22, 31.3, p_bot, col_shell_bot, alu_chamfer)
    fpb._cbox("FrontBevel_R", 56.82, -37.04, 1.95, 0.35, 0.22, 31.3, p_bot, col_shell_bot, alu_chamfer)
    # 4 Countersunk M2.5 stainless hex-socket screws (real recessed dark hex bore!)
    for idx, (sx, sz) in enumerate(((-52.5, 5.6), (52.5, 5.6), (-52.5, 29.6), (52.5, 29.6))):
        fpb._ccyl(f"FrontScrew_{idx + 1}", sx, -37.08, sz, 1.90, 0.45, p_bot, col_shell_bot, screw_mat, segs=22, axis="Y")
        fpb._ccyl(f"FrontScrewHex_{idx + 1}", sx, -37.24, sz, 0.92, 0.30, p_bot, col_shell_bot, socket_dark, segs=6, axis="Y")
    # Knurled aluminum mode button + signature RAL 2004 functional orange accent collar (60-30-10 accent!)
    fpb._ccyl("ModeButton_OrangeCollar", -3.0, -37.12, 13.4, 2.35, 0.70, p_bot, col_shell_bot, accent_orange, segs=24, axis="Y")
    fpb._ccyl("ModeButton_Cap", -3.0, -37.55, 13.4, 1.80, 3.2, p_bot, col_shell_bot, alu_chamfer, segs=24, axis="Y")

    # Rear CNC Machined Endplate (+Y = +34.8..+37.0 mm) with AC inlet cutout + 5 airflow exhaust louvers!
    rear_cutouts = [(-47.0, -29.0, 9.0, 22.8)]
    for k in range(5):
        rz = 11.2 + k * 3.4
        rear_cutouts.append((6.0, 48.0, rz, rz + 1.7))
    _add_plate_with_cutouts("Rear_CNC_Endplate", 34.8, 37.0, (-57.0, 57.0), (1.6, 33.6), rear_cutouts, col_shell_bot, alu_plate)
    for idx, (sx, sz) in enumerate(((-52.5, 5.6), (52.5, 5.6), (-52.5, 29.6), (52.5, 29.6))):
        fpb._ccyl(f"RearScrew_{idx + 1}", sx, 36.85, sz, 1.90, 0.45, p_bot, col_shell_bot, screw_mat, segs=22, axis="Y")
        fpb._ccyl(f"RearScrewHex_{idx + 1}", sx, 37.02, sz, 0.92, 0.30, p_bot, col_shell_bot, socket_dark, segs=6, axis="Y")

    # 2. REMOVABLE TOP ALUMINUM COVER PLATE (Z = 27.6..33.6 mm) — cleanly separated by 0.5 mm shadow parting line!
    p_top = fpb._make_parent("Chassis_Top_Root", (0.0, 0.0, 0.0), col_shell_top)
    fpb._cbox("Top_Lid_Plate", 0.0, 0.0, 31.4, 114.0, 69.6, 2.2, p_top, col_shell_top, alu_body, bevel=0.42)
    for sgn, nm in ((-1.0, "Left"), (1.0, "Right")):
        fpb._cbox(f"Top_Lip_{nm}", sgn * 55.9, 0.0, 27.6, 2.2, 69.6, 3.8, p_top, col_shell_top, alu_body, bevel=0.14)
    # Recessed brushed-silver center badge accent strip + thin chamfer frame on top lid
    fpb._cbox("Top_Accent_Well", 0.0, 0.0, 33.48, 69.0, 6.8, 0.16, p_top, col_shell_top, socket_dark)
    fpb._cbox("Top_Accent_Strip", 0.0, 0.0, 33.54, 67.6, 5.4, 0.22, p_top, col_shell_top, alu_chamfer, bevel=0.06)

    # 3. MAIN 4-MAP PBR ENIG PCB + MILLED HV/LV ISOLATION SLOT + VERTICAL FRONT OLED UI DAUGHTERBOARD
    fpb.build_realistic_pcb_board(
        "Main_GaN_PCB",
        pcb_w=main_pcb["size_mm"][0],
        pcb_d=main_pcb["size_mm"][1],
        pcb_t=main_pcb["size_mm"][2],
        center_mm=main_pcb["center_mm"],
        col=col_pcba,
        mats=mats,
        pcb_tex=pcb_tex,
        solder_mask_color="green",
        corner_chamfer_mm=1.0,
    )
    # Visual milled HV/LV creepage isolation slot dark groove on Main PCB
    p_slot = fpb._make_parent("HV_LV_Creepage_Slot", (0.0, 0.0, 0.0), col_pcba)
    dark_slot = mats.get("HV_Creepage_Void", (0.010, 0.012, 0.015, 1.0), metallic=0.0, roughness=0.85, surface_profile="polymer_matte")
    fpb._cbox("Creepage_Milled_Groove", -12.0, 2.2, 9.38, 44.0, 1.9, 0.08, p_slot, col_pcba, dark_slot)

    # Vertical Front OLED UI Daughterboard (matte black ENIG PCB with tan FR-4 edges!)
    ui_pcb = spec["pcbs"][1]
    p_ui = fpb._make_parent("Front_OLED_UI_PCB", ui_pcb["center_mm"], col_pcba)
    black_pcb = mats.get("UI_PCB_Black_Mask", (0.024, 0.027, 0.032, 1.0), metallic=0.0, roughness=0.34, coat=0.18, ior=1.52, surface_profile="pcb_soldermask")
    fpb._cbox("UI_PCB_Body", 0.0, 0.0, -ui_pcb["size_mm"][2] / 2.0, ui_pcb["size_mm"][0], ui_pcb["size_mm"][1], ui_pcb["size_mm"][2], p_ui, col_pcba, black_pcb, bevel=0.12)
    # Flexible copper-kapton FPC jumper ribbon bridging J5_UI_FPC_ZIF on Main PCB to Front_OLED_UI_PCB!
    fpc_kapton = mats.get("FPC_Kapton_Orange", (0.68, 0.28, 0.04, 1.0), metallic=0.0, roughness=0.30, coat=0.25, ior=1.55, surface_profile="polymer_matte")
    fpb._cbox("FPC_Ribbon_Bridge", 1.5, 2.1, -9.0, 7.6, 4.0, 0.28, p_ui, col_pcba, fpc_kapton)

    # 4. POPULATE ALL 34 INDUSTRIAL COMPONENTS (Top + Bottom SMT!)
    ledger: List[Dict[str, Any]] = []
    for comp in spec["components"]:
        rk = comp.get("recipe_kind")
        if rk == "usb_a_port":
            ledger.append(_build_usba_port(comp, col_pcba, mats, fpb))
        elif rk == "oled_module":
            ledger.append(_build_oled_module(comp, col_pcba, mats, fpb, tex_map.get("oled_140w")))
        else:
            info = fpb.build_component_fine(comp, col_pcba, mats, recipes)
            # Flip bottom-side SMT parts 180 deg around X so they hang neatly under Main PCB!
            if comp.get("side") == "bottom":
                pobj = bpy.data.objects.get(comp["name"])
                if pobj is not None:
                    pobj.location = (comp["pos_mm"][0] * MM, comp["pos_mm"][1] * MM, (main_pcb["center_mm"][2] - main_pcb["size_mm"][2] / 2.0) * MM)
                    pobj.rotation_euler = (math.pi, 0.0, 0.0)
            ledger.append(info)

    output_dir.mkdir(parents=True, exist_ok=True)
    renders: Dict[str, str] = {}

    if do_render:
        # View 1: Heavy Space-Black Exterior Hero (82mm telephoto + crisp f/11 commercial product DoF + raking flutes!)
        p_ext = output_dir / "hub_exterior.png"
        export_scene.render_camera_view(
            scene, p_ext,
            location=(0.180, -0.242, 0.138),
            target=(0.0, -0.004, 0.017),
            lens=82.0, resolution=(res_x, res_y), samples=samples, dof_fstop=11.0,
        )
        renders["exterior"] = str(p_ext)

        # View 2: Internal Open Assembly (70mm telephoto -> deep Taiyo green PCB, copper busbar, toroid, EE16 & zero clipping!)
        col_shell_top.hide_render = True
        col_shell_top.hide_viewport = True
        p_open = output_dir / "hub_internal_open.png"
        export_scene.render_camera_view(
            scene, p_open,
            location=(0.018, -0.198, 0.208),
            target=(0.0, 0.002, 0.014),
            lens=70.0, resolution=(res_x, res_y), samples=samples, dof_fstop=11.0,
        )
        renders["internal_open"] = str(p_open)

        # View 3: Cinema Macro Close-Up (78mm telephoto + balanced f/7.1 DoF -> crisp MCU/Busbar + subtle edge roll-off!)
        p_macro = output_dir / "hub_pcb_closeup.png"
        export_scene.render_camera_view(
            scene, p_macro,
            location=(0.042, -0.108, 0.172),
            target=(0.008, 0.004, 0.013),
            lens=78.0, resolution=(res_x, res_y), samples=samples, dof_fstop=7.1,
        )
        renders["pcb_closeup"] = str(p_macro)

        # View 4: Half-Section Cutaway (76mm telephoto cutaway proving FR-4 cut edges & zero wall clipping!)
        col_shell_top.hide_render = False
        col_shell_top.hide_viewport = False
        p_sec = output_dir / "hub_half_section.png"
        export_scene.render_half_section_view(
            scene, p_sec,
            cut_collection_names=("01_Chassis_Lower_And_Endplates", "02_Chassis_Top_Cover"),
            plane_co=(-0.008, 0.0, 0.0),
            plane_no=(-1.0, 0.0, 0.0),
            location=(-0.208, -0.214, 0.130),
            target=(0.006, 0.002, 0.016),
            lens=76.0, resolution=(res_x, res_y), samples=max(44, samples - 6),
        )
        renders["half_section"] = str(p_sec)

    glb_path = None
    if do_glb:
        glb_path = str(export_scene.export_glb(output_dir / "smart_power_hub.glb"))

    bare_boxes = sum(1 for item in ledger if item.get("fallback_box"))
    return {
        "product": spec["product"],
        "component_count": len(ledger),
        "pcb_count": len(spec["pcbs"]),
        "visible_bare_box_count": bare_boxes,
        "layout_json": str(layout_path),
        "renders": renders,
        "glb": glb_path,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build & render 140W GaN Smart Desktop Power & USB-C Hub (zero-clipping 3D showcase).")
    p.add_argument("--export-layout-json", type=Path, help="Export full enclosure+PCBA layout JSON (pure Python, no bpy needed).")
    p.add_argument("--output", type=Path, default=Path("smart_hub_output"), help="Output directory for renders and GLB.")
    p.add_argument("--assets-dir", type=Path, default=Path(".ecad_assets"), help="Cache directory for generated PCB/stencil textures.")
    p.add_argument("--hdri", type=Path, help="Optional studio HDRI (.exr/.hdr) for physically-based studio reflections.")
    p.add_argument("--render", action="store_true", help="Render exterior, open-internal, macro, and half-section cutaway PNGs.")
    p.add_argument("--export-glb", action="store_true", help="Export clean glTF/GLB of the full assembly.")
    p.add_argument("--res-x", type=int, default=1600)
    p.add_argument("--res-y", type=int, default=1200)
    p.add_argument("--samples", type=int, default=56)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(_extract_cli_args(argv))
    if args.export_layout_json:
        args.export_layout_json.parent.mkdir(parents=True, exist_ok=True)
        args.export_layout_json.write_text(json.dumps(build_hub_layout_spec(), indent=2), encoding="utf-8")
        print(json.dumps({"status": "layout_exported_without_bpy", "path": str(args.export_layout_json)}, indent=2))
        return 0

    res = build_and_render_smart_hub(
        output_dir=args.output,
        assets_dir=args.assets_dir,
        hdri_path=args.hdri,
        do_render=args.render,
        do_glb=args.export_glb,
        res_x=args.res_x,
        res_y=args.res_y,
        samples=args.samples,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
