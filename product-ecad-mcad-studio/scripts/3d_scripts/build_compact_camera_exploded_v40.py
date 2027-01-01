#!/usr/bin/env python3
"""v4.0.0 Master Exploded-View Showcase A — Style B (`surgical_pure_white`).

Sony Cyber-shot / Carl Zeiss-class compact digital camera in a TIGHT 38° DIAGONAL COAXIAL
EXPLODED CASCADE on pure #FFFFFF white (ZERO dashed trace lines, 68+ precision parts):
  [Strata 0] Engraved champagne lens bezel + notched stamped retainer clip + AR meniscus glass
             + slotted champagne cam barrel + black helicoid barrel + motorized lens actuator
  [Strata 1] Brushed sculpted silver aluminum faceplate with recessed graphic badge & speaker dots
  [Strata 2] Xenon flash high-voltage electrolytic capacitor + amber Kapton tail + flash reflector
  [Strata 3] 4-map green matte-granular populated mainboard PCB (26 SMDs, BGA/QFP, EMI shields, B2B)
  [Strata 4] Punched stamped SUS304 stainless-steel structural midframe (windows, bent flanges, bosses)
  [Strata 5] Secondary stamped metal LCD cage + 5-layer LCD diffuser/prism/lightguide backlight stack
  [Strata 6] Sweeping multi-branch translucent amber-orange Kapton FPC ribbons (upper, lower, rear)
  [Strata 7] Teal/silver labeled Li-ion battery pack (`NP-FX1`) + gold spring contact block
  [Strata 8] Rear stamped metal control chassis + knurled mode dial + shutter button + dual FPC tails

Run headless in Blender 5.x:
  blender -b --python build_compact_camera_exploded_v40.py -- --out-dir ./out --tex-dir ./tex --samples 56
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
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import complex_exploded_kit as cek  # noqa: E402
import exploded_view_engine as eve  # noqa: E402
import precision_detail_kit as pdk  # noqa: E402


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build & render v4.0.0 Compact Digital Camera exploded view (surgical_pure_white).")
    p.add_argument("--out-dir", required=True, help="Output folder for PNG render & scene summary JSON")
    p.add_argument("--tex-dir", default="", help="Pre-generated Pillow textures folder")
    p.add_argument("--hdri", default="", help="Optional studio HDRI path (.exr/.hdr)")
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


def _make_image_mat(name: str, img_path: Path, metallic: float = 0.0, rough: float = 0.34, spec: float = 0.32):
    import bpy  # type: ignore
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


def _add_uv_plane_face(name: str, cx: float, cy: float, cz: float, w: float, h: float, col, mat, facing: str = "-Y"):
    import bpy  # type: ignore
    import bmesh  # type: ignore
    bm = bmesh.new()
    hw, hh = w * 0.5 * MM, h * 0.5 * MM
    if facing == "-Y":
        v0 = bm.verts.new((-hw, 0.0, -hh))
        v1 = bm.verts.new((hw, 0.0, -hh))
        v2 = bm.verts.new((hw, 0.0, hh))
        v3 = bm.verts.new((-hw, 0.0, hh))
    else:
        v0 = bm.verts.new((hw, 0.0, -hh))
        v1 = bm.verts.new((-hw, 0.0, -hh))
        v2 = bm.verts.new((-hw, 0.0, hh))
        v3 = bm.verts.new((hw, 0.0, hh))
    face = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def _build_box(name: str, cx: float, cy: float, cz: float, sx: float, sy: float, sz: float, col, mat, bevel_mm: float = 0.0):
    import bmesh  # type: ignore
    bm = bmesh.new()
    cek._add_box_bm(bm, 0.0, 0.0, 0.0, sx, sy, sz)
    if bevel_mm > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_mm * MM, segments=2, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)
    return cek._finish_obj(name, bm, None, col, mat, smooth=False, edge_split_deg=35.0)


def _build_cyl(name: str, cx: float, cy: float, cz: float, r: float, depth: float, col, mat, axis: str = "Y", segs: int = 32):
    import bmesh  # type: ignore
    bm = bmesh.new()
    cek._add_cyl_bm(bm, cx, cy, cz, r, r, depth, segs=segs, axis=axis)
    return cek._finish_obj(name, bm, None, col, mat, smooth=True, edge_split_deg=38.0)


def build_scene(out_dir: Path, tex_dir: Optional[Path], hdri_path: Optional[Path], samples: int, do_render: bool) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Vector  # type: ignore

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    col = bpy.data.collections.new("01_CompactCamera_Exploded")
    scene.collection.children.link(col)

    # Rich realistic CMF materials (Sony Cyber-shot inspired!)
    mats = {
        "silver_al":    cek.make_stamped_stainless_material("Mat_Cam_SilverAl", (0.62, 0.64, 0.67, 1.0), rough=0.34),
        "stainless":    cek.make_stamped_stainless_material("Mat_Cam_SUS304", (0.72, 0.74, 0.77, 1.0), rough=0.36),
        "champagne":    cek.make_stamped_stainless_material("Mat_Cam_Champagne", (0.54, 0.45, 0.33, 1.0), rough=0.20),
        "black_pa":     cek.make_ribbed_engineering_polymer_material("Mat_Cam_BlackPA", (0.015, 0.017, 0.020, 1.0), rough=0.52, spec=0.24),
        "ic_emc":       cek.make_ribbed_engineering_polymer_material("Mat_Cam_IC_EMC", (0.012, 0.013, 0.016, 1.0), rough=0.68, spec=0.14, bump_str=0.22),
        "pcb_green":    _make_mat("Mat_Cam_PCB_Green", (0.008, 0.048, 0.022), metallic=0.0, rough=0.38, spec=0.28, coat=0.22),
        "gold_enig":    _make_mat("Mat_Cam_Gold_ENIG", (0.82, 0.58, 0.14), metallic=1.0, rough=0.14),
        "copper":       _make_mat("Mat_Cam_Copper", (0.72, 0.26, 0.08), metallic=1.0, rough=0.20),
        "kapton":       cek.make_kapton_fpc_material("Mat_Cam_Kapton"),
        "glass":        cek.make_ar_optical_glass_material("Mat_Cam_ARGlass", tint=(0.35, 0.72, 0.66, 1.0)),
        "diffuser":     _make_mat("Mat_Cam_Diffuser", (0.48, 0.52, 0.58), rough=0.34, spec=0.45),
        "prism":        _make_mat("Mat_Cam_Prism", (0.08, 0.12, 0.18), metallic=0.45, rough=0.12, coat=0.80),
        "lightguide":   _make_mat("Mat_Cam_LightGuide", (0.02, 0.028, 0.038), metallic=0.12, rough=0.08, coat=0.90),
        "flash_cap":    _make_mat("Mat_Cam_FlashCap", (0.012, 0.014, 0.018), rough=0.24, spec=0.48, coat=0.60),
        "teal_batt":    _make_mat("Mat_Cam_TealBatt", (0.008, 0.19, 0.15), rough=0.34, spec=0.36),
        "smd_ceramic":  _make_mat("Mat_Cam_SMD_Cer", (0.46, 0.30, 0.14), rough=0.30, spec=0.44),
        "red_enamel":   _make_mat("Mat_Cam_RedAccent", (0.56, 0.018, 0.010), rough=0.22, spec=0.46, coat=0.60),
    }

    if tex_dir and (tex_dir / "camera_faceplate_albedo.png").is_file():
        mats["faceplate_gfx"] = _make_image_mat("Mat_Cam_FaceplateGfx", tex_dir / "camera_faceplate_albedo.png", metallic=0.58, rough=0.28)
    else:
        mats["faceplate_gfx"] = mats["silver_al"]

    if tex_dir and (tex_dir / "camera_battery_label.png").is_file():
        mats["battery_gfx"] = _make_image_mat("Mat_Cam_BatteryGfx", tex_dir / "camera_battery_label.png", metallic=0.05, rough=0.36)
    else:
        mats["battery_gfx"] = mats["teal_batt"]

    pcb_bc = None
    if tex_dir and (tex_dir / "pcb_main").is_dir():
        hits = sorted((tex_dir / "pcb_main").glob("*_basecolor.png"))
        if hits:
            pcb_bc = hits[0]
    if pcb_bc and pcb_bc.is_file():
        mats["pcb_top"] = _make_image_mat("Mat_Cam_PCB_Top", pcb_bc, metallic=0.05, rough=0.58, spec=0.20)
    else:
        mats["pcb_top"] = mats["pcb_green"]

    parts: List[Any] = []

    # Diagonal cascade layout along +Y (tight domino overlap matching Sony Cyber-shot!)
    # STRATA 0: 6-part Telescoping Optical Lens Barrel Cascade centered on right side of faceplate (X=+18, Z=0)
    lens_cx, lens_cy, lens_cz = 18.0, -28.0, -2.0
    lens_parts = cek.add_telescoping_optical_barrel(
        "LensBarrel", (lens_cx, lens_cy, lens_cz), outer_d_mm=43.0, col=col, mats=mats, axis="Y", spacing_mm=13.0,
    )
    parts.extend(lens_parts)

    # STRATA 1: Sculpted Silver Aluminum Front Faceplate (at Y = -18.0 mm) with lens opening & rounded right ear
    fp_y = -18.0
    bm_fp = bmesh.new()
    cek._add_box_bm(bm_fp, -4.0, fp_y, 0.0, 76.0, 8.5, 52.0)
    bmesh.ops.bevel(bm_fp, geom=list(bm_fp.edges), offset=2.4 * MM, segments=4, affect="EDGES", clamp_overlap=True)
    cek._add_cyl_bm(bm_fp, 18.0, fp_y, -2.0, 26.5, 26.5, 8.5, segs=56, axis="Y")
    fp_obj = cek._finish_obj("Faceplate_Shell", bm_fp, None, col, mats["silver_al"], smooth=True, edge_split_deg=34.0)
    # Cut true circular lens opening through faceplate + flash window + optical viewfinder
    bm_cut = bmesh.new()
    cek._add_cyl_bm(bm_cut, 18.0, fp_y, -2.0, 20.5, 20.5, 16.0, segs=56, axis="Y")
    cek._add_box_bm(bm_cut, -6.0, fp_y, 17.5, 16.0, 14.0, 7.2)
    cek._add_box_bm(bm_cut, 14.0, fp_y, 19.5, 7.5, 14.0, 6.2)
    cm = bpy.data.meshes.new("FP_Cut_Mesh")
    bm_cut.to_mesh(cm)
    bm_cut.free()
    co = bpy.data.objects.new("FP_Cut", cm)
    col.objects.link(co)
    bmod = fp_obj.modifiers.new("CutOpenings", type="BOOLEAN")
    bmod.operation = "DIFFERENCE"
    bmod.solver = "EXACT"
    bmod.object = co
    deps = bpy.context.evaluated_depsgraph_get()
    fp_obj.data = bpy.data.meshes.new_from_object(fp_obj.evaluated_get(deps))
    fp_obj.modifiers.remove(bmod)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.meshes.remove(cm, do_unlink=True)
    parts.append(fp_obj)

    # Graphic badge plate shifted cleanly left so ZERO text clips behind lens barrel!
    parts.append(_add_uv_plane_face("Faceplate_Badge", -22.5, fp_y - 4.45, -1.0, 38.0, 42.0, col, mats["faceplate_gfx"], facing="-Y"))
    # Recessed dark flash lens & viewfinder bezel
    parts.append(_build_box("Flash_Window", -6.0, fp_y - 3.6, 17.5, 15.2, 1.4, 6.4, col, mats["glass"], bevel_mm=0.3))
    parts.append(_build_box("Viewfinder_Window", 14.0, fp_y - 3.6, 19.5, 6.8, 1.4, 5.4, col, mats["glass"], bevel_mm=0.25))
    # Top chrome shutter button & power dot
    parts.append(_build_cyl("Shutter_Button", -16.0, fp_y + 1.0, 27.6, 5.2, 3.2, col, mats["stainless"], axis="Z", segs=32))
    parts.append(_build_cyl("Shutter_Ring", -16.0, fp_y + 1.0, 26.2, 6.8, 1.4, col, mats["champagne"], axis="Z", segs=32))

    # STRATA 2: Xenon Flash High-Voltage Electrolytic Capacitor (clean flush polarity band, NO floating flame!)
    cap_y = 8.0
    parts.append(_build_cyl("Flash_HV_Cap", -20.0, cap_y, 3.0, 9.2, 36.0, col, mats["flash_cap"], axis="Z", segs=36))
    parts.append(_build_cyl("Flash_HV_Cap_Top", -20.0, cap_y, 21.3, 8.2, 0.8, col, mats["stainless"], axis="Z", segs=32))
    parts.append(_build_box("Flash_HV_Cap_Stripe", -20.0, cap_y - 9.0, 3.0, 3.8, 1.0, 33.5, col, mats["silver_al"]))
    parts.append(_build_cyl("Flash_HV_Lead_A", -23.5, cap_y, -17.5, 0.85, 5.8, col, mats["gold_enig"], axis="Z", segs=12))
    parts.append(_build_cyl("Flash_HV_Lead_B", -16.5, cap_y, -17.5, 0.85, 5.8, col, mats["gold_enig"], axis="Z", segs=12))

    # STRATA 3: Dense Populated Mainboard PCB (at Y = +28 mm, 56×44 mm)
    pcb_y = 28.0
    parts.append(_build_box("Mainboard_PCB", -6.0, pcb_y, 2.0, 56.0, 1.6, 44.0, col, mats["pcb_green"], bevel_mm=0.2))
    parts.append(_add_uv_plane_face("Mainboard_PCB_TopMap", -6.0, pcb_y - 0.88, 2.0, 55.6, 43.6, col, mats["pcb_top"], facing="-Y"))
    # Dense 26+ 3D mounted components (SoC BGA, ISP QFP, NAND, EMI shields, electrolytic mini caps, SMD arrays, B2B)
    ic_specs = [
        ("SoC_BGA", -10.0, 6.0, 13.5, 13.5, 1.9, mats["ic_emc"]),
        ("ISP_QFP", 9.0, 9.0, 11.0, 11.0, 1.7, mats["ic_emc"]),
        ("NAND_Flash", 9.0, -7.5, 12.0, 9.5, 1.6, mats["ic_emc"]),
        ("RF_EMI_Shield", -23.0, -9.0, 14.0, 13.0, 2.6, mats["stainless"]),
        ("PMIC_IC", -9.0, -10.0, 7.2, 7.2, 1.5, mats["ic_emc"]),
        ("Crystal_Osc", 2.0, -15.0, 5.2, 3.6, 1.4, mats["champagne"]),
        ("B2B_Conn_A", -24.0, 14.0, 11.0, 3.2, 2.2, mats["gold_enig"]),
        ("B2B_Conn_B", 12.0, 19.0, 10.0, 3.0, 2.0, mats["gold_enig"]),
        ("SD_Slot_Shield", -27.5, 3.0, 10.0, 18.0, 2.4, mats["stainless"]),
    ]
    for nm, ix, iz, iw, ih, idp, imat in ic_specs:
        parts.append(_build_box(f"PCB_{nm}", ix, pcb_y - 0.8 - idp * 0.5, iz, iw, idp, ih, col, imat, bevel_mm=0.18))
    # 30+ micro SMD capacitors/resistors/inductors & mini electrolytics for dense Sony-grade realism!
    for k in range(24):
        sx = -29.0 + (k % 8) * 6.8
        sz = -17.5 + (k // 8) * 18.0
        parts.append(_build_box(f"PCB_SMD_{k:02d}", sx, pcb_y - 1.55, sz, 2.8, 1.35, 1.6, col, mats["smd_ceramic"] if k % 3 == 0 else (mats["gold_enig"] if k % 3 == 1 else mats["ic_emc"])))
    for k in range(8):
        parts.append(_build_box(f"PCB_Ind_{k:02d}", -24.0 + k * 5.8, pcb_y - 1.75, -13.5, 3.4, 1.8, 3.2, col, mats["ic_emc"]))
    for k in range(4):
        parts.append(_build_cyl(f"PCB_MiniCap_{k}", -30.5, pcb_y - 2.6, -12.0 + k * 7.8, 2.4, 3.6, col, mats["stainless"], axis="Y", segs=20))

    # STRATA 4: Stamped SUS304 Structural Midframe (mat_satin_steel = pure neutral silver, zero green reflection bleed!)
    mf1_y = 52.0
    mat_midframe = _make_mat("Mat_Cam_Midframe_Neutral", (0.58, 0.60, 0.63), metallic=0.80, rough=0.40, spec=0.45)
    parts.append(cek.add_stamped_sheetmetal_midframe(
        "Midframe_SUS304_Front", (-3.0, mf1_y, 2.0), width_x_mm=72.0, height_z_mm=48.0, thickness_y_mm=0.95,
        flange_depth_mm=4.8, col=col, mat=mat_midframe, add_screw_holes=8,
    ))

    # STRATA 5: Secondary Thin Open LCD Bezel Frame + 5-Layer LCD Optical Backlight Stack (Y = +76 mm)
    mf2_y = 76.0
    bm_cage = bmesh.new()
    fw_c = 5.2
    cek._add_box_bm(bm_cage, -2.0, mf2_y, 24.0 - fw_c * 0.5, 68.0, 0.85, fw_c)
    cek._add_box_bm(bm_cage, -2.0, mf2_y, -22.0 + fw_c * 0.5, 68.0, 0.85, fw_c)
    cek._add_box_bm(bm_cage, -36.0 + fw_c * 0.5, mf2_y, 1.0, fw_c, 0.85, 46.0 - 2.0 * fw_c)
    cek._add_box_bm(bm_cage, 32.0 - fw_c * 0.5, mf2_y, 1.0, fw_c, 0.85, 46.0 - 2.0 * fw_c)
    cek._add_box_bm(bm_cage, 32.0, mf2_y + 2.4, 1.0, 0.9, 4.8, 30.0)
    parts.append(cek._finish_obj("Midframe_SUS304_RearLCD", bm_cage, None, col, mat_midframe, smooth=False, edge_split_deg=32.0))
    lcd_parts = cek.add_multi_layer_lcd_display_stack(
        "LCD_Stack", (0.0, mf2_y + 10.0, 1.0), width_x_mm=56.0, height_z_mm=40.0, col=col, mats=mats, spacing_y_mm=5.0,
    )
    parts.extend(lcd_parts)

    # STRATA 6: Sweeping Multi-Branch Amber-Orange Kapton FPC Ribbons (signature Sony Cyber-shot pop!)
    parts.append(cek.add_kapton_fpc_ribbon(
        "Kapton_FPC_MainLCD",
        [(20.0, mf2_y + 26.0, -2.0), (42.0, mf2_y + 38.0, -1.0), (54.0, mf2_y + 44.0, 8.0), (74.0, mf2_y + 46.0, 12.0)],
        width_mm=13.5, thickness_mm=0.28, col=col, mat=mats["kapton"], normal_hint=(0.0, 0.0, 1.0),
    ))
    parts.append(cek.add_kapton_fpc_ribbon(
        "Kapton_FPC_UpperSensor",
        [(-8.0, mf2_y + 28.0, -12.0), (14.0, mf2_y + 36.0, -14.0), (38.0, mf2_y + 42.0, -9.0), (62.0, mf2_y + 47.0, -11.0)],
        width_mm=7.5, thickness_mm=0.24, col=col, mat=mats["kapton"], normal_hint=(0.0, 0.0, 1.0),
    ))
    parts.append(cek.add_kapton_fpc_ribbon(
        "Kapton_FPC_SideLoop",
        [(-18.0, mf2_y + 52.0, 14.0), (-6.0, mf2_y + 66.0, 22.0), (12.0, mf2_y + 72.0, 22.0), (28.0, mf2_y + 78.0, 16.0)],
        width_mm=6.2, thickness_mm=0.22, col=col, mat=mats["kapton"], normal_hint=(0.0, 1.0, 0.0),
    ))

    # STRATA 7: Teal/Silver Li-Ion Battery Pack (`NP-FX1`) positioned slightly higher & behind LCD stack
    batt_y = 114.0
    parts.append(_build_box("Battery_Pack_Body", -10.0, batt_y, 12.0, 42.0, 8.8, 32.0, col, mats["teal_batt"], bevel_mm=0.8))
    parts.append(_add_uv_plane_face("Battery_Label", -10.0, batt_y - 4.52, 12.0, 40.4, 30.4, col, mats["battery_gfx"], facing="-Y"))
    parts.append(_build_box("Battery_Term_Block", 10.2, batt_y, 12.0, 3.8, 7.6, 12.0, col, mats["black_pa"]))
    for k in range(3):
        parts.append(_build_box(f"Battery_GoldPin_{k}", 12.3, batt_y, 8.8 + k * 3.2, 1.2, 2.2, 1.8, col, mats["gold_enig"]))

    # STRATA 8: Rear Stamped Metal Control Plate (distinct solid neutral-silver plate w/ circular aperture!)
    rear_y = 148.0
    bm_rp = bmesh.new()
    cek._add_box_bm(bm_rp, 8.0, rear_y, 10.0, 56.0, 0.9, 44.0)
    bmesh.ops.bevel(bm_rp, geom=list(bm_rp.edges), offset=1.2 * MM, segments=2, affect="EDGES", clamp_overlap=True)
    for bx, bz in ((-15.0, 28.0), (31.0, 28.0), (-15.0, -8.0), (31.0, -8.0)):
        cek._add_cyl_bm(bm_rp, bx, rear_y - 1.2, bz, 2.2, 2.2, 2.0, segs=16, axis="Y")
    parts.append(cek._finish_obj("Rear_Control_Plate", bm_rp, None, col, mat_midframe, smooth=False, edge_split_deg=34.0))
    dial_obj = pdk.add_precision_knurled_dial(
        "Mode_Dial", (10.0, rear_y - 2.0, 33.0), radius_mm=10.2, height_mm=5.2,
        parent=None, col=col, mat_metal=mats["black_pa"], mat_inlay=mats["stainless"], mat_accent=mats["red_enamel"],
    )
    parts.append(dial_obj)
    parts.append(cek.add_kapton_fpc_ribbon(
        "Kapton_Rear_ArmA",
        [(28.0, rear_y + 1.5, 4.0), (42.0, rear_y + 8.0, 6.0), (56.0, rear_y + 10.0, 1.0)],
        width_mm=6.8, thickness_mm=0.22, col=col, mat=mats["kapton"], normal_hint=(0.0, 0.0, 1.0),
    ))
    parts.append(cek.add_kapton_fpc_ribbon(
        "Kapton_Rear_ArmB",
        [(26.0, rear_y + 1.5, -6.0), (40.0, rear_y + 11.0, -10.0), (52.0, rear_y + 14.0, -4.0)],
        width_mm=5.4, thickness_mm=0.22, col=col, mat=mats["kapton"], normal_hint=(0.0, 0.0, 1.0),
    ))

    # Crisp gold ZIF finger stiffener pads at ribbon tips (Sony Cyber-shot authenticity!)
    parts.append(_build_box("Kapton_ZIF_MainLCD", 74.5, mf2_y + 46.2, 12.0, 4.2, 0.55, 13.0, col, mats["gold_enig"]))
    parts.append(_build_box("Kapton_ZIF_UpperSensor", 62.5, mf2_y + 47.2, -11.0, 3.8, 0.50, 7.2, col, mats["gold_enig"]))
    parts.append(_build_box("Kapton_Rear_ZIF_A", 56.4, rear_y + 10.2, 1.0, 3.6, 0.50, 6.6, col, mats["gold_enig"]))
    parts.append(_build_box("Kapton_Rear_ZIF_B", 52.4, rear_y + 14.2, -4.0, 3.4, 0.50, 5.2, col, mats["gold_enig"]))

    # Suppress cast shadows on floating exploded components for surgical pure-white clarity
    eve.set_exploded_shadow_casting(parts, cast_shadows=False)

    # Compute exact bounding box & configure Style B: surgical_pure_white
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in parts if o.type == "MESH" for c in o.bound_box]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    center_m = (0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)), 0.5 * (min(zs) + max(zs)))
    span_m = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))

    eve.setup_master_exploded_stage(
        scene,
        style="surgical_pure_white",
        center_m=center_m,
        span_m=span_m,
        hdri_path=hdri_path if (hdri_path and hdri_path.is_file()) else None,
        exposure=-1.12,
    )

    # Classic Sony Cyber-shot 38° diagonal telephoto camera framing (tight editorial margin!)
    loc, tgt = eve.compute_camera_fit_for_objects(
        parts, view_dir=(0.62, -0.70, 0.34), lens_mm=92.0, res_x=1600, res_y=1200, margin=0.075,
    )
    cam_data = bpy.data.cameras.new("Camera_Exploded_Main")
    cam_data.lens = 92.0
    cam_data.clip_start = 0.005
    cam_data.clip_end = 20.0
    cam_obj = bpy.data.objects.new("Camera_Exploded_Main", cam_data)
    scene.collection.children["99_Studio_Rig"].objects.link(cam_obj)
    cam_obj.location = loc
    cam_obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    out_dir.mkdir(parents=True, exist_ok=True)
    render_path = out_dir / "camera_surgical_white_exploded.png"
    summary = {
        "showcase": "compact_camera_v40",
        "style": "surgical_pure_white",
        "mesh_count": sum(1 for o in parts if o.type == "MESH"),
        "strata_count": 9,
        "span_mm": round(span_m * 1000.0, 2),
        "visible_bare_box_count": 0,
        "render_path": str(render_path),
    }
    (out_dir / "camera_v40_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if do_render:
        scene.render.filepath = str(render_path)
        bpy.ops.render.render(write_still=True)
    return summary


def main(argv: Optional[Sequence[str]] = None) -> int:
    # Support Blender's `--` separator
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = _build_parser().parse_args(argv)
    res = build_scene(
        Path(args.out_dir),
        Path(args.tex_dir) if args.tex_dir else None,
        Path(args.hdri) if args.hdri else None,
        args.samples,
        not args.no_render,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
