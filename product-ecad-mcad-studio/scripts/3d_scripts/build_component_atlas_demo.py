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


def _setup_studio_scene(bpy, bmesh, cam_loc_mm: Tuple[float, float, float], target_mm: Tuple[float, float, float], lens_mm: float, res_x: int, res_y: int, samples: int, light_scale: float = 1.0, backdrop_rgb=(0.065, 0.075, 0.090, 1.0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass
    scene.view_settings.exposure = -0.30

    world = bpy.data.worlds.new("AtlasStudioWorld")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.14, 0.16, 0.19, 1.0)
        bg.inputs[1].default_value = 0.45

    col_st = bpy.data.collections.new("00_Studio")
    scene.collection.children.link(col_st)

    # Dark neutral studio plinth so silver/aluminum/white nylon/silkscreen pop with crisp PBR contrast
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
    bsdf = next(n for n in fmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = backdrop_rgb
    bsdf.inputs["Roughness"].default_value = 0.62
    floor.data.materials.append(fmat)

    # Calibrated 3-point softbox lighting (zero blow-out!)
    from mathutils import Vector  # type: ignore

    def add_area(name: str, loc_m, look_m, energy: float, size: float, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy * light_scale
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc_m
        direction = Vector(look_m) - Vector(loc_m)
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col_st.objects.link(lo)

    tgt_m = tuple(v * MM for v in target_mm)
    add_area("KeyLight", (tgt_m[0] - 0.24, tgt_m[1] - 0.28, 0.36), tgt_m, 7.5, 0.26, (1.0, 0.98, 0.95))
    add_area("FillLight", (tgt_m[0] + 0.30, tgt_m[1] - 0.20, 0.28), tgt_m, 3.6, 0.34, (0.90, 0.95, 1.0))
    add_area("RimLight", (tgt_m[0] + 0.06, tgt_m[1] + 0.32, 0.24), tgt_m, 5.2, 0.26, (0.98, 0.99, 1.0))

    cam_d = bpy.data.cameras.new("AtlasCam")
    cam_d.lens = lens_mm
    cam_d.clip_start = 0.001
    cam_d.clip_end = 5.0
    cam_o = bpy.data.objects.new("AtlasCam", cam_d)
    cam_o.location = tuple(v * MM for v in cam_loc_mm)
    cam_o.rotation_euler = (Vector(tgt_m) - Vector(cam_o.location)).to_track_quat("-Z", "Y").to_euler()
    col_st.objects.link(cam_o)
    scene.camera = cam_o
    return scene


def build_micro_pcb_atlas(output_dir: Path, assets_dir: Path, res_x: int, res_y: int, samples: int) -> Dict[str, Any]:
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

    pcb_info = {"name": "micro_atlas_pcb", "title_text": "MICRO COMPONENT ATLAS  v1.2.0", "center_mm": [0.0, 0.0, 0.0], "size_mm": [pcb_w, pcb_d, pcb_t]}

    # Generate component & UV-aligned PCB silkscreen/pad textures (auto-delegate to host Python when Blender Python lacks Pillow!)
    tpack = texture_gen.generate_default_pack(tex_dir)
    tex_map = dict(tpack.get("textures") or {})
    pcb_tex = pcb_texture_gen.generate_pcb_textures(pcb_info, components, tex_dir, px_per_mm=14, solder_mask_color="green")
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
                f"rl = texture_gen.generate_mkp_marking_png('SONGLE\\nSRD-05VDC-SL-C\\n10A 250VAC', 'black', td / 'relay_srd.png'); "
                f"tm['relay_srd'] = rl['path'] if rl.get('ok') else ''; "
                f"doc = json.loads(Path({str(layout_json)!r}).read_text(encoding='utf-8')); "
                f"pt = pcb_texture_gen.generate_pcb_textures(doc['pcbs'][0], doc['components'], td, px_per_mm=14, solder_mask_color='green'); "
                f"print(json.dumps({{'tex_map': tm, 'pcb_tex': pt}}))"
            )
            proc = subprocess.run([sys_py, "-B", "-c", helper], capture_output=True, text=True, timeout=30)
            if proc.returncode == 0 and proc.stdout.strip():
                res = json.loads(proc.stdout.strip().splitlines()[-1])
                tex_map = res.get("tex_map") or tex_map
                pcb_tex = res.get("pcb_tex") or pcb_tex
    else:
        relay_res = texture_gen.generate_mkp_marking_png("SONGLE\nSRD-05VDC-SL-C\n10A 250VAC", "black", tex_dir / "relay_srd.png")
        if relay_res.get("ok"):
            tex_map["relay_srd"] = relay_res["path"]

    scene = _setup_studio_scene(bpy, bmesh, cam_loc_mm=(0.0, -158.0, 136.0), target_mm=(0.0, -1.0, 4.0), lens_mm=44.0, res_x=res_x, res_y=res_y, samples=samples, light_scale=0.85)
    col_pcb = bpy.data.collections.new("01_Micro_PCB_Atlas")
    scene.collection.children.link(col_pcb)

    mats = fpb.FineMaterialBank(texture_paths=tex_map)
    recipes = fpb.load_recipes()

    # Build UV-mapped FR-4 board + 4 ENIG corner mounting holes
    bm_p = bmesh.new()
    bmesh.ops.create_cube(bm_p, size=1.0)
    bmesh.ops.scale(bm_p, vec=(pcb_w * MM, pcb_d * MM, pcb_t * MM), verts=bm_p.verts)
    bmesh.ops.translate(bm_p, vec=(0.0, 0.0, (pcb_t / 2.0) * MM), verts=bm_p.verts)
    uv_l = bm_p.loops.layers.uv.new("UVMap")
    for f in bm_p.faces:
        for lp in f.loops:
            u = (lp.vert.co.x / MM + pcb_w / 2.0) / pcb_w
            v = (lp.vert.co.y / MM + pcb_d / 2.0) / pcb_d
            lp[uv_l].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))
    pmesh = bpy.data.meshes.new("MicroAtlasPCB_Mesh")
    bm_p.normal_update()
    bm_p.to_mesh(pmesh)
    bm_p.free()
    pobj = bpy.data.objects.new("MicroAtlas_PCB", pmesh)
    col_pcb.objects.link(pobj)

    pcb_mat = mats.get("Mat_Atlas_PCB", (0.04, 0.25, 0.10, 1.0), metallic=0.0, roughness=0.34, coat=0.04)
    bc_path = pcb_tex.get("basecolor_path") or pcb_tex.get("basecolor")
    rg_path = pcb_tex.get("roughness_path") or pcb_tex.get("roughness")
    if bc_path and Path(bc_path).exists():
        nodes = pcb_mat.node_tree.nodes
        links = pcb_mat.node_tree.links
        bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
        t_bc = nodes.new("ShaderNodeTexImage")
        t_bc.image = bpy.data.images.load(bc_path, check_existing=True)
        links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])
        if rg_path and Path(rg_path).exists():
            t_r = nodes.new("ShaderNodeTexImage")
            t_r.image = bpy.data.images.load(rg_path, check_existing=True)
            t_r.image.colorspace_settings.name = "Non-Color"
            links.new(t_r.outputs["Color"], bsdf.inputs["Roughness"])
    pobj.data.materials.append(pcb_mat)

    # 4 corner ENIG mounting rings
    emp_m = fpb._make_parent("MountingCrowns", (0.0, 0.0, z0), col_pcb)
    gold_m = mats.get("Gold_ENIG_Pin", (0.92, 0.72, 0.22, 1.0), metallic=0.96, roughness=0.16)
    for idx, (mx, my) in enumerate(((-pcb_w / 2 + 4.5, -pcb_d / 2 + 4.5), (pcb_w / 2 - 4.5, -pcb_d / 2 + 4.5), (-pcb_w / 2 + 4.5, pcb_d / 2 - 4.5), (pcb_w / 2 - 4.5, pcb_d / 2 - 4.5))):
        fpb._cring(f"CornerENIG_{idx + 1}", mx, my, 0.0, 3.0, 1.6, 0.12, emp_m, col_pcb, gold_m, segs=24)

    ledger = []
    for comp in components:
        ledger.append(fpb.build_component_fine(comp, col_pcb, mats, recipes))

    output_dir.mkdir(parents=True, exist_ok=True)
    out_png = output_dir / "micro_pcb_atlas.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    return {
        "render": str(out_png),
        "component_count": len(ledger),
        "visible_bare_box_count": sum(1 for x in ledger if x.get("is_bare_box")),
        "object_count": len(bpy.data.objects),
    }


def build_macro_thermal_mesh_atlas(output_dir: Path, assets_dir: Path, res_x: int, res_y: int, samples: int) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import fine_package_builder as fpb

    scene = _setup_studio_scene(bpy, bmesh, cam_loc_mm=(0.0, -370.0, 295.0), target_mm=(0.0, -10.0, 10.0), lens_mm=40.0, res_x=res_x, res_y=res_y, samples=samples, light_scale=2.2, backdrop_rgb=(0.075, 0.085, 0.102, 1.0))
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
        "component_count": len(ledger),
        "visible_bare_box_count": sum(1 for x in ledger if x.get("is_bare_box")),
        "object_count": len(bpy.data.objects),
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="build_component_atlas_demo.py",
        description="Render v1.2.0 micro-PCB and macro thermal/fan/mesh visual verification atlases in Blender.",
    )
    p.add_argument("--output", default="docs/images/v1_2", help="Output directory for PNG renders and JSON report.")
    p.add_argument("--assets-dir", default=".ecad_assets", help="Cache directory for generated PNG textures.")
    p.add_argument("--res-x", type=int, default=1600)
    p.add_argument("--res-y", type=int, default=1200)
    p.add_argument("--samples", type=int, default=36)
    p.add_argument("--only", choices=["all", "micro", "macro"], default="all")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(_extract_cli_args(argv))
    out_dir = Path(args.output).resolve()
    assets_dir = Path(args.assets_dir).resolve()
    summary: Dict[str, Any] = {"ok": True}
    if args.only in ("all", "micro"):
        summary["micro_atlas"] = build_micro_pcb_atlas(out_dir, assets_dir, args.res_x, args.res_y, args.samples)
    if args.only in ("all", "macro"):
        summary["macro_atlas"] = build_macro_thermal_mesh_atlas(out_dir, assets_dir, args.res_x, args.res_y, args.samples)
    (out_dir / "atlas_report.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
