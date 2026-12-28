#!/usr/bin/env python3
"""Studio Blender 4.x/5.x generator for the v1.2.0 Visual Anatomy Component Atlases:
1) micro_pcb_atlas.png — High-detail macro PCB showcasing 20+ micro electronic components
   (SMD 0805/1206 resistors & MLCCs with concave solder fillets, tantalum, V-chip & radial
   electrolytics, 3225 crystal, molded power inductor, SOT-23, QFN-24, SOIC-14, LQFP-32,
   USB-C 16P, FPC ZIF, 2.54mm gold pin header, JST-XH, SMD tactile switch, SONGLE relay,
   RF EMI shield can, reflowed copper busbar, TO-220 + heatsink).
2) macro_thermal_mesh_atlas.png — Studio showcase of cambered twisted-airfoil axial fan,
   36-blade centrifugal blower + copper fins, hexagonal honeycomb mesh, concentric wire
   fan guard, 35-deg angled louver grille, perforated speaker/dust mesh, copper heat-pipe
   fin-stack cooler, multi-lens VCM camera module + FPC, Qi flat spiral wireless coil,
   coin vibration motor, and split-extruded aluminum enclosure section.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.dont_write_bytecode = True
MM = 0.001
SCRIPT_DIR = Path(__file__).resolve().parent


def _extract_cli_args(argv: Optional[List[str]] = None) -> List[str]:
    if argv is not None:
        return argv
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1 :]
    return sys.argv[1:]


def _resolve_studio_hdri(assets_dir: Path, explicit_hdri: Optional[str] = None) -> Optional[Path]:
    if explicit_hdri:
        p = Path(explicit_hdri)
        if p.is_file():
            return p.resolve()
    hdri_root = assets_dir / "hdris"
    if hdri_root.is_dir():
        for ext in ("*.exr", "*.hdr"):
            hits = sorted(hdri_root.rglob(ext))
            if hits:
                return hits[0].resolve()
    return None


def _setup_studio_scene(
    bpy,
    bmesh,
    cam_loc_mm: Tuple[float, float, float],
    target_mm: Tuple[float, float, float],
    lens_mm: float,
    res_x: int,
    res_y: int,
    samples: int,
    light_scale: float = 1.0,
    backdrop_rgb=(0.055, 0.062, 0.074, 1.0),
    hdri_path: Optional[Path] = None,
    hdri_rotation_deg: float = 35.0,
):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 6
    scene.cycles.transmission_bounces = 6
    if hasattr(scene.cycles, "sample_clamp_indirect"):
        scene.cycles.sample_clamp_indirect = 8.0
    if hasattr(scene.cycles, "sample_clamp_direct"):
        scene.cycles.sample_clamp_direct = 0.0

    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass
    for look_name in ("AgX - Medium High Contrast", "AgX - Base Contrast", "None"):
        try:
            scene.view_settings.look = look_name
            break
        except TypeError:
            continue
    scene.view_settings.exposure = -0.76

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import export_scene as es
    # Calibrate 32-bit studio EXR strength (0.20) + 24-deg X-tilt so horizontal copper/shield/coil tops show rich metal color without ceiling glare
    env_mode = es.setup_world_studio_hdri(scene, hdri_path=hdri_path, strength=0.20 if hdri_path else 0.52, rotation_z_deg=hdri_rotation_deg, rotation_x_deg=24.0)

    col_st = bpy.data.collections.new("00_Studio")
    scene.collection.children.link(col_st)

    # Matte micro-grained studio slate plinth so contact shadows ground naturally without plastic reflection
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(1.6, 1.6, 0.01), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0.0, 0.0, -0.005), verts=bm.verts)
    m = bpy.data.meshes.new("StudioFloor_Mesh")
    bm.to_mesh(m)
    bm.free()
    floor = bpy.data.objects.new("StudioFloor", m)
    col_st.objects.link(floor)
    fmat = bpy.data.materials.new("StudioBackdrop")
    if fmat.node_tree is None:
        fmat.use_nodes = True
    fnodes = fmat.node_tree.nodes
    flinks = fmat.node_tree.links
    bsdf = next(n for n in fnodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = backdrop_rgb
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28
    tc = fnodes.new("ShaderNodeTexCoord")
    ns = fnodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 480.0
    ns.inputs["Detail"].default_value = 8.0
    mr = fnodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = 0.66
    mr.inputs["To Max"].default_value = 0.80
    bmp = fnodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.035
    bmp.inputs["Distance"].default_value = 0.0005
    flinks.new(tc.outputs["Object"], ns.inputs["Vector"])
    flinks.new(ns.outputs["Fac"], mr.inputs["Value"])
    flinks.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    flinks.new(ns.outputs["Fac"], bmp.inputs["Height"])
    flinks.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    floor.data.materials.append(fmat)

    # Shaped RECTANGLE softboxes with physical beam spread & 3.5:1 Key:Fill ratio (5600K Key + 6500K Rim)
    from mathutils import Vector  # type: ignore

    def add_area(name: str, loc_m, look_m, energy: float, sx: float, sy: float, color=(1.0, 1.0, 1.0), spread_deg: float = 70.0):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.energy = energy * light_scale
        ld.size = sx
        ld.size_y = sy
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc_m
        direction = Vector(look_m) - Vector(loc_m)
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col_st.objects.link(lo)

    tgt_m = tuple(v * MM for v in target_mm)
    k_mul = 0.48 if hdri_path else 1.0
    add_area("KeyLight", (tgt_m[0] - 0.24, tgt_m[1] - 0.26, 0.34), tgt_m, 5.2 * k_mul, 0.28, 0.20, (1.0, 0.965, 0.915), spread_deg=64.0)
    add_area("FillLight", (tgt_m[0] + 0.32, tgt_m[1] - 0.18, 0.26), tgt_m, 1.1 * k_mul, 0.38, 0.30, (0.90, 0.95, 1.0), spread_deg=92.0)
    # Offset RimLight asymmetrically off the dead-center +Y mirror vector so horizontal copper/shield/coil tops never clip
    add_area("RimLight", (tgt_m[0] + 0.30, tgt_m[1] + 0.24, 0.26), tgt_m, 3.6 * k_mul, 0.30, 0.14, (0.92, 0.96, 1.0), spread_deg=54.0)

    cam_d = bpy.data.cameras.new("AtlasCam")
    cam_d.lens = lens_mm
    cam_d.clip_start = 0.001
    cam_d.clip_end = 5.0
    cam_o = bpy.data.objects.new("AtlasCam", cam_d)
    cam_o.location = tuple(v * MM for v in cam_loc_mm)
    cam_o.rotation_euler = (Vector(tgt_m) - Vector(cam_o.location)).to_track_quat("-Z", "Y").to_euler()
    col_st.objects.link(cam_o)
    scene.camera = cam_o
    return scene, env_mode


def build_micro_pcb_atlas(output_dir: Path, assets_dir: Path, res_x: int, res_y: int, samples: int, hdri_path: Optional[Path] = None) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import fine_package_builder as fpb
    import texture_gen
    import pcb_texture_gen

    tex_dir = assets_dir / "textures" / "atlas_v1_2"
    tex_dir.mkdir(parents=True, exist_ok=True)
    pcb_w, pcb_d, pcb_t = 142.0, 94.0, 1.6
    z0 = pcb_t

    components: List[Dict[str, Any]] = [
        # Row 1 (front -Y, low/medium edge connectors — zero occlusion of Row 2!)
        {"ref": "J1", "name": "USB_C_16P_Port", "recipe_kind": "usb_c_16p", "package": "USB_C_16P", "pos_mm": [-54.0, -36.0, z0], "bbox_mm": [9.0, 7.4, 3.3]},
        {"ref": "J2", "name": "FPC_ZIF_12P_Conn", "recipe_kind": "fpc_zif", "package": "FPC_ZIF_12P", "pos_mm": [-33.0, -36.0, z0], "bbox_mm": [10.0, 4.6, 2.0]},
        {"ref": "SW1", "name": "SW1_Tactile_6x6", "recipe_kind": "tactile_switch", "package": "Tactile_SMD_6x6", "pos_mm": [-12.0, -35.0, z0], "bbox_mm": [6.0, 6.0, 4.0]},
        {"ref": "J3", "name": "PinHeader_1x6_Gold", "recipe_kind": "pin_header", "package": "PinHeader_2.54_1x6", "pos_mm": [14.0, -35.0, z0], "bbox_mm": [15.3, 2.6, 8.5]},
        {"ref": "CN1", "name": "JST_XH_5P", "recipe_kind": "jst_header", "package": "JST_XH_5P", "pos_mm": [44.0, -35.0, z0], "bbox_mm": [15.0, 5.8, 7.0]},

        # Row 2 (mid-front, 100% unobstructed SMD & IC lineup!)
        {"ref": "R1", "name": "R1_1206_10R0", "recipe_kind": "smd_resistor", "package": "1206", "marking": "10R0", "pos_mm": [-56.0, -15.0, z0], "bbox_mm": [3.2, 1.6, 0.6]},
        {"ref": "R2", "name": "R2_0805_103", "recipe_kind": "smd_resistor", "package": "0805", "marking": "103", "pos_mm": [-48.0, -15.0, z0], "bbox_mm": [2.0, 1.25, 0.55]},
        {"ref": "C1", "name": "C1_1206_105_MLCC", "recipe_kind": "smd_capacitor", "package": "1206", "marking": "105", "pos_mm": [-40.0, -15.0, z0], "bbox_mm": [3.2, 1.6, 1.1]},
        {"ref": "C2", "name": "C2_0805_104_MLCC", "recipe_kind": "smd_capacitor", "package": "0805", "marking": "104", "pos_mm": [-32.0, -15.0, z0], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C3", "name": "C3_Tantalum_Yellow", "recipe_kind": "tantalum_cap", "package": "Tantalum_CaseB", "pos_mm": [-22.0, -15.0, z0], "bbox_mm": [3.5, 2.8, 1.9]},
        {"ref": "C4", "name": "C4_Tantalum_Black", "recipe_kind": "tantalum_cap", "package": "Tantalum_CaseD", "pos_mm": [-11.0, -15.0, z0], "bbox_mm": [7.3, 4.3, 2.8]},
        {"ref": "Q2", "name": "Q2_SOT23_Transistor", "recipe_kind": "sot23", "package": "SOT-23-3", "pos_mm": [0.0, -15.0, z0], "bbox_mm": [2.9, 2.4, 1.1]},
        {"ref": "Y1", "name": "Y1_Crystal_3225", "recipe_kind": "crystal_smd", "package": "Crystal_SMD_3225", "pos_mm": [10.0, -15.0, z0], "bbox_mm": [3.2, 2.5, 0.9]},
        {"ref": "U5", "name": "U5_QFN24_Sensor", "recipe_kind": "qfn", "package": "QFN-24", "pos_mm": [21.0, -15.0, z0], "bbox_mm": [4.0, 4.0, 0.9]},
        {"ref": "U2", "name": "U2_SOIC14_LM339", "recipe_kind": "soic", "package": "SOIC-14", "marking": "LM339D", "pos_mm": [36.0, -15.0, z0], "bbox_mm": [8.7, 6.0, 1.7]},
        {"ref": "U1", "name": "U1_LQFP32_MCU", "recipe_kind": "qfp", "package": "LQFP-32", "marking": "HT45F0035", "pos_mm": [54.0, -14.0, z0], "bbox_mm": [9.0, 9.0, 1.6]},

        # Row 2b: Dense 0603/0805 decoupling & pull-up SMD network around ICs & connectors (realistic industrial PCBA density!)
        {"ref": "C6", "name": "C6_0603_Decouple_U1A", "recipe_kind": "smd_capacitor", "package": "0603", "pos_mm": [45.0, -23.0, z0], "bbox_mm": [1.6, 0.8, 0.8]},
        {"ref": "C7", "name": "C7_0603_Decouple_U1B", "recipe_kind": "smd_capacitor", "package": "0603", "pos_mm": [49.0, -23.0, z0], "bbox_mm": [1.6, 0.8, 0.8]},
        {"ref": "R3", "name": "R3_0603_Pullup_U2", "recipe_kind": "smd_resistor", "package": "0603", "pos_mm": [30.0, -23.0, z0], "bbox_mm": [1.6, 0.8, 0.45]},
        {"ref": "C8", "name": "C8_0603_Decouple_U5", "recipe_kind": "smd_capacitor", "package": "0603", "pos_mm": [16.5, -23.0, z0], "bbox_mm": [1.6, 0.8, 0.8]},
        {"ref": "R4", "name": "R4_0603_CC1_USBC", "recipe_kind": "smd_resistor", "package": "0603", "pos_mm": [-45.5, -27.5, z0], "bbox_mm": [1.6, 0.8, 0.45]},
        {"ref": "R5", "name": "R5_0603_CC2_USBC", "recipe_kind": "smd_resistor", "package": "0603", "pos_mm": [-41.5, -27.5, z0], "bbox_mm": [1.6, 0.8, 0.45]},
        {"ref": "C9", "name": "C9_0805_Bypass_L1", "recipe_kind": "smd_capacitor", "package": "0805", "marking": "104", "pos_mm": [-24.5, 5.0, z0], "bbox_mm": [2.0, 1.25, 0.9]},
        {"ref": "C10", "name": "C10_0805_Bypass_SH1", "recipe_kind": "smd_capacitor", "package": "0805", "marking": "104", "pos_mm": [-4.5, 5.5, z0], "bbox_mm": [2.0, 1.25, 0.9]},

        # Row 3 (mid-back): V-Chip SMD Electrolytic, Radial Electrolytic (clear of relay!), Molded Power Inductor, RF EMI Shield Can, Reflowed Copper Busbar, Piezo Buzzer
        {"ref": "EC1", "name": "EC1_SMD_VChip_Cap", "recipe_kind": "smd_vchip_electrolytic", "package": "SMD_VChip_6.3x7.7", "pos_mm": [-54.0, 4.0, z0], "bbox_mm": [6.6, 6.6, 7.7]},
        {"ref": "EC2", "name": "EC2_Radial_470uF", "recipe_kind": "electrolytic_cap", "package": "Radial_10x16", "marking": "470uF 25V", "pos_mm": [-35.0, 2.0, z0], "bbox_mm": [10.0, 10.0, 16.0]},
        {"ref": "L1", "name": "L1_Shielded_Inductor_150", "recipe_kind": "shielded_smd_inductor", "package": "Inductor_Molded_10x10", "pos_mm": [-16.0, 5.0, z0], "bbox_mm": [10.0, 10.0, 4.8]},
        {"ref": "SH1", "name": "RF_EMI_Shield_Can", "recipe_kind": "rf_shield_can", "package": "RF_Shield_Can_18x15", "pos_mm": [7.0, 6.0, z0], "bbox_mm": [18.0, 15.0, 3.2]},
        {"ref": "BUS1", "name": "Copper_Busbar_100A", "recipe_kind": "copper_busbar", "package": "Busbar", "pos_mm": [34.0, 6.0, z0], "bbox_mm": [24.0, 8.0, 1.8]},
        {"ref": "BZ1", "name": "BZ1_Piezo_Buzzer", "recipe_kind": "buzzer", "package": "Buzzer_12x9", "pos_mm": [57.0, 6.0, z0], "bbox_mm": [12.0, 12.0, 9.5]},

        # Row 4 (rear +Y, all tall THT/power parts cleanly spaced): SONGLE Relay, MKP X2 Yellow Cap, TO-220 Holed Tab, MOV Varistor, 5x20 Fuse, AC Screw Terminal
        {"ref": "K1", "name": "K1_SONGLE_Relay_5V", "recipe_kind": "em_relay", "package": "Relay_SRD_5V", "pos_mm": [-54.0, 31.0, z0], "bbox_mm": [19.0, 15.5, 15.8]},
        {"ref": "C5", "name": "C5_MKP_X2_Yellow", "recipe_kind": "mkp_cap", "package": "MKP_X2_2uF", "pos_mm": [-24.0, 31.0, z0], "bbox_mm": [26.0, 11.0, 18.0]},
        {"ref": "Q1", "name": "Q1_IGBT_TO220_Holed", "recipe_kind": "to_tab", "package": "TO-220-3", "marking": "H20R1355", "with_screw": False, "pos_mm": [0.0, 31.0, z0], "bbox_mm": [10.5, 4.6, 22.0]},
        {"ref": "RV1", "name": "RV1_MOV_Varistor", "recipe_kind": "mov_disc", "package": "MOV_14D471K", "pos_mm": [17.0, 31.0, z0], "bbox_mm": [14.0, 5.0, 17.0]},
        {"ref": "F1", "name": "F1_Fuse_5x20_Clips", "recipe_kind": "fuse_clips", "package": "Fuse_5x20", "pos_mm": [37.0, 31.0, z0], "bbox_mm": [22.0, 7.0, 8.5]},
        {"ref": "J4", "name": "AC_Screw_Terminal", "recipe_kind": "screw_terminal", "package": "Terminal_2P_9.5mm", "pos_mm": [58.0, 31.0, z0], "bbox_mm": [16.0, 12.0, 13.0]},
    ]
    for c in components:
        c["pcb_name"] = "micro_atlas_pcb"

    pcb_info = {"name": "micro_atlas_pcb", "title_text": "INDUSTRIAL PCBA ATLAS  v1.6.0  ENIG", "center_mm": [0.0, 0.0, 0.0], "size_mm": [pcb_w, pcb_d, pcb_t]}

    # Generate RGBA alpha-stencil component & 4-map PBR PCB textures (auto-delegate to host Python when Blender Python lacks Pillow!)
    tex_dir = assets_dir / "textures" / "atlas_v1_6"
    tex_dir.mkdir(parents=True, exist_ok=True)
    tpack = texture_gen.generate_default_pack(tex_dir)
    tex_map = dict(tpack.get("textures") or {})
    pcb_tex = pcb_texture_gen.generate_pcb_textures(pcb_info, components, tex_dir, px_per_mm=16, solder_mask_color="green", pad_finish="enig")
    if not tpack.get("ok") or not pcb_tex.get("ok"):
        sys_py = shutil.which("python") or shutil.which("python3")
        if sys_py:
            layout_json = tex_dir / "_micro_atlas_layout.json"
            layout_json.write_text(json.dumps({"pcbs": [pcb_info], "components": components}, indent=2), encoding="utf-8")
            helper = (
                f"import json, sys; sys.path.insert(0, {str(SCRIPT_DIR)!r}); "
                f"import texture_gen, pcb_texture_gen; from pathlib import Path; "
                f"td = Path({str(tex_dir)!r}); "
                f"tp = texture_gen.generate_default_pack(td); "
                f"tm = dict(tp.get('textures') or {{}}); "
                f"doc = json.loads(Path({str(layout_json)!r}).read_text(encoding='utf-8')); "
                f"pt = pcb_texture_gen.generate_pcb_textures(doc['pcbs'][0], doc['components'], td, px_per_mm=16, solder_mask_color='green', pad_finish='enig'); "
                f"print(json.dumps({{'tex_map': tm, 'pcb_tex': pt}}))"
            )
            proc = subprocess.run([sys_py, "-B", "-c", helper], capture_output=True, text=True, timeout=30)
            if proc.returncode == 0 and proc.stdout.strip():
                res = json.loads(proc.stdout.strip().splitlines()[-1])
                tex_map = res.get("tex_map") or tex_map
                pcb_tex = res.get("pcb_tex") or pcb_tex

    scene, env_mode = _setup_studio_scene(bpy, bmesh, cam_loc_mm=(0.0, -158.0, 136.0), target_mm=(0.0, -1.0, 4.0), lens_mm=44.0, res_x=res_x, res_y=res_y, samples=samples, light_scale=0.85, backdrop_rgb=(0.032, 0.036, 0.044, 1.0), hdri_path=hdri_path, hdri_rotation_deg=55.0)
    col_pcb = bpy.data.collections.new("01_Micro_PCB_Atlas")
    scene.collection.children.link(col_pcb)

    mats = fpb.FineMaterialBank(texture_paths=tex_map)
    recipes = fpb.load_recipes()

    # Build industrial 4-map PBR FR-4 PCB (metallic ENIG pads + 35um copper trace bump + woven tan FR-4 cut edges!)
    fpb.build_realistic_pcb_board(
        "MicroAtlas_PCB",
        pcb_w=pcb_w,
        pcb_d=pcb_d,
        pcb_t=pcb_t,
        center_mm=(0.0, 0.0, pcb_t / 2.0),
        col=col_pcb,
        mats=mats,
        pcb_tex=pcb_tex,
        solder_mask_color="green",
        corner_chamfer_mm=1.0,
    )

    # 4 corner ENIG mounting rings (CC0 Gold + F82)
    emp_m = fpb._make_parent("MountingCrowns", (0.0, 0.0, z0), col_pcb)
    gold_m = mats.get("Gold_ENIG_Pin", (1.0, 0.773, 0.307, 1.0), metallic=1.0, roughness=0.16, f82_tint=(0.971, 1.0, 0.994, 1.0), anisotropic=0.20, surface_profile="gold_plated")
    for idx, (mx, my) in enumerate(((-pcb_w / 2 + 6.0, -pcb_d / 2 + 6.0), (pcb_w / 2 - 6.0, -pcb_d / 2 + 6.0), (-pcb_w / 2 + 6.0, pcb_d / 2 - 6.0), (pcb_w / 2 - 6.0, pcb_d / 2 - 6.0))):
        fpb._cring(f"CornerENIG_{idx + 1}", mx, my, 0.0, 2.8, 1.5, 0.12, emp_m, col_pcb, gold_m, segs=24)

    ledger = []
    for comp in components:
        ledger.append(fpb.build_component_fine(comp, col_pcb, mats, recipes))

    output_dir.mkdir(parents=True, exist_ok=True)
    out_png = output_dir / "micro_pcb_atlas.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    return {
        "render": str(out_png),
        "environment_mode": env_mode,
        "component_count": len(ledger),
        "visible_bare_box_count": sum(1 for x in ledger if x.get("is_bare_box")),
        "object_count": len(bpy.data.objects),
    }


def build_macro_thermal_mesh_atlas(output_dir: Path, assets_dir: Path, res_x: int, res_y: int, samples: int, hdri_path: Optional[Path] = None) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import fine_package_builder as fpb

    scene, env_mode = _setup_studio_scene(bpy, bmesh, cam_loc_mm=(0.0, -370.0, 295.0), target_mm=(0.0, -10.0, 10.0), lens_mm=40.0, res_x=res_x, res_y=res_y, samples=samples, light_scale=1.6, backdrop_rgb=(0.032, 0.036, 0.044, 1.0), hdri_path=hdri_path, hdri_rotation_deg=48.0)
    col_m = bpy.data.collections.new("02_Macro_Thermal_Mesh_Atlas")
    scene.collection.children.link(col_m)

    mats = fpb.FineMaterialBank()
    recipes = fpb.load_recipes()

    items: List[Dict[str, Any]] = [
        # Back row (+Y): Airfoil Axial Fan, Concentric Fan Wire Guard, Hexagonal Honeycomb Mesh, Angled Louver Grille
        {"ref": "M1", "name": "Axial_Fan_9Blade_Airfoil", "recipe_kind": "axial_fan_airfoil", "package": "Axial_Fan_Airfoil_80", "pos_mm": [-120.0, 54.0, 0.0], "bbox_mm": [80, 80, 25]},
        {"ref": "M2", "name": "Fan_Wire_Guard_Concentric", "recipe_kind": "mesh_grille", "mesh_mode": "wire_guard", "pos_mm": [-28.0, 54.0, 0.0], "bbox_mm": [80, 80, 3]},
        {"ref": "M3", "name": "Mesh_Honeycomb_Hex", "recipe_kind": "mesh_grille", "mesh_mode": "honeycomb", "pos_mm": [56.0, 54.0, 0.0], "bbox_mm": [64, 64, 3]},
        {"ref": "M4", "name": "Mesh_Louver_Angled", "recipe_kind": "mesh_grille", "mesh_mode": "louver", "pos_mm": [132.0, 54.0, 0.0], "bbox_mm": [64, 44, 5]},

        # Middle row (-Y): Centrifugal 36-Blade Blower (angled so copper exhaust fins face camera!), Perforated Speaker/Dust Mesh, Heatpipe + Stamped Fin Stack, Qi Spiral Copper Coil
        {"ref": "M5", "name": "Centrifugal_Blower_36Blade", "recipe_kind": "blower_fan", "package": "Blower_Fan_60", "rot_z_deg": -125.0, "pos_mm": [-120.0, -32.0, 0.0], "bbox_mm": [60, 66, 12]},
        {"ref": "M6", "name": "Mesh_Perforated_Speaker", "recipe_kind": "mesh_grille", "mesh_mode": "perforated", "pos_mm": [-42.0, -34.0, 0.0], "bbox_mm": [64, 44, 2]},
        {"ref": "M7", "name": "Heatpipe_FinStack_Cooler", "recipe_kind": "heatpipe_heatsink", "package": "Heatpipe_FinStack_70", "pos_mm": [36.0, -34.0, 0.0], "bbox_mm": [70, 32, 24]},
        {"ref": "M8", "name": "Qi_Wireless_Spiral_Coil", "recipe_kind": "wireless_coil", "package": "Qi_Wireless_Coil_44", "pos_mm": [116.0, -32.0, 0.0], "bbox_mm": [46, 46, 2]},

        # Front foreground accents: Multi-lens VCM Camera + Amber FPC, Coin Vibration Motor, Extruded Aluminum Enclosure Cutaway (angled 35 deg to show slide slots & slid-in PCB!)
        {"ref": "M9", "name": "Camera_VCM_Lens_FPC", "recipe_kind": "camera_module", "package": "Camera_Module_Pro", "pos_mm": [-84.0, -92.0, 0.0], "bbox_mm": [32, 16, 10]},
        {"ref": "M10", "name": "Coin_ERM_Vibration_Motor", "recipe_kind": "vibration_motor", "package": "Coin_Motor_10mm", "pos_mm": [-18.0, -92.0, 0.0], "bbox_mm": [18, 10, 3]},
        {"ref": "M11", "name": "Extruded_Alu_Enclosure_Slots", "recipe_kind": "extruded_alu_section", "package": "Extruded_Alu", "rot_z_deg": 35.0, "pos_mm": [52.0, -92.0, 0.0], "bbox_mm": [46, 35, 14]},
    ]

    ledger = []
    for item in items:
        ledger.append(fpb.build_component_fine(item, col_m, mats, recipes))

    output_dir.mkdir(parents=True, exist_ok=True)
    out_png = output_dir / "macro_thermal_mesh_atlas.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    return {
        "render": str(out_png),
        "environment_mode": env_mode,
        "component_count": len(ledger),
        "visible_bare_box_count": sum(1 for x in ledger if x.get("is_bare_box")),
        "object_count": len(bpy.data.objects),
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="build_component_atlas_demo.py",
        description="Render photorealistic micro-PCB and macro thermal/fan/mesh visual verification atlases in Blender.",
    )
    p.add_argument("--output", default="docs/images/v1_2", help="Output directory for PNG renders and JSON report.")
    p.add_argument("--assets-dir", default=".ecad_assets", help="Cache directory for generated PNG textures & studio HDRIs.")
    p.add_argument("--hdri", default=None, help="Optional explicit CC0 .exr/.hdr studio HDRI path (auto-detected under <assets-dir>/hdris/ if omitted).")
    p.add_argument("--res-x", type=int, default=1600)
    p.add_argument("--res-y", type=int, default=1200)
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--only", choices=["all", "micro", "macro"], default="all")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(_extract_cli_args(argv))
    out_dir = Path(args.output).resolve()
    assets_dir = Path(args.assets_dir).resolve()
    hdri_path = _resolve_studio_hdri(assets_dir, args.hdri)
    summary: Dict[str, Any] = {"ok": True, "hdri_used": str(hdri_path) if hdri_path else "procedural_hdr_studio_dome"}
    if args.only in ("all", "micro"):
        summary["micro_atlas"] = build_micro_pcb_atlas(out_dir, assets_dir, args.res_x, args.res_y, args.samples, hdri_path=hdri_path)
    if args.only in ("all", "macro"):
        summary["macro_atlas"] = build_macro_thermal_mesh_atlas(out_dir, assets_dir, args.res_x, args.res_y, args.samples, hdri_path=hdri_path)
    (out_dir / "atlas_report.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
