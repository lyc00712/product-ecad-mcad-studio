#!/usr/bin/env python3
"""Photoreal KeyShot Pin-Lighting & 4-Layer Surface Imperfection Shader Kit (v4.1.0).

Pure Python 3.9+ stdlib at import time (`bpy`/`bmesh` imported lazily inside Blender calls).
Supports `--help` and `--self-test` under standard host Python without Blender installed.

Core Photoreal Principles (eliminating sterile CG look):
  1. KeyShot Black-and-White Pin-Lighting Reflection World:
     - Deep near-black reflection base `(0.015, 0.018, 0.022)` — NEVER muddy gray soup!
     - Camera-invisible bright white gradient strip reflection cards + pitch-black negative-fill
       baffles carve razor-sharp black-to-white specular ribbons on metals, chrome & glass.
     - `Light Path -> Is Camera Ray` isolates `#FFFFFF` or smooth warm taupe-to-pearl backdrop.
  2. Real Inter-Part Self-Shadowing:
     - NEVER disable `visible_shadow` globally on exploded assemblies! Keep soft contact/depth
       shadows so bezels shadow barrels, ribs shadow cavities, and midframes shadow PCBs.
  3. 4-Layer Procedural Surface Imperfections on every material:
     - Ambient Occlusion crevice dirt/darkening (`MULTIPLY` Base Color + `ADD` Roughness).
     - Cycles `ShaderNodeBevel` micro-fillet edge catchlights (plus subtle metallic edge wear).
     - Low-frequency fingerprint / oil-smudge / mold-flow roughness breakup (`±0.04–0.07`).
     - High-frequency directional brush / VDI EDM micro-grain / vulcanized pit bump.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001

KEYSHOT_PRESETS: Dict[str, Dict[str, Any]] = {
    "surgical_pure_white": {
        "reflection_base_rgb": [0.015, 0.018, 0.022],
        "camera_white_strength": 28.0,
        "exposure": -0.82,
        "agx_look": "AgX - High Contrast",
        "keep_inter_part_shadows": True,
        "shadow_catcher": False,
    },
    "warm_editorial_gradient": {
        "reflection_base_rgb": [0.018, 0.016, 0.015],
        "taupe_top_left_rgb": [0.23, 0.175, 0.135],
        "stone_mid_rgb": [0.49, 0.43, 0.38],
        "pearl_bottom_rgb": [0.91, 0.87, 0.83],
        "gradient_strength": 1.85,
        "exposure": -0.78,
        "agx_look": "AgX - High Contrast",
        "keep_inter_part_shadows": True,
        "shadow_catcher": False,
    },
    "white_ghost_radial": {
        "reflection_base_rgb": [0.014, 0.017, 0.022],
        "camera_white_strength": 10.0,
        "exposure": -0.80,
        "agx_look": "AgX - High Contrast",
        "keep_inter_part_shadows": True,
        "shadow_catcher": True,
    },
}


def _require_bpy():
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Vector  # type: ignore
    return bpy, bmesh, Matrix, Vector


def _wire_imperfect_core(
    nt,
    bsdf,
    base_color: Tuple[float, float, float, float],
    rough_base: float,
    rough_var: float = 0.055,
    ao_dist_m: float = 0.022,
    ao_dark_fac: float = 0.58,
    ao_rough_add: float = 0.12,
    bevel_r_m: float = 0.0006,
    bump_node=None,
    image_color_node=None,
):
    """Attach AO crevice darkening, fingerprint roughness breakup & Cycles micro-Bevel catchlight."""
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # 1. Crevice Ambient Occlusion (dirt/grime darkening in rib/seam pockets)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = ao_dist_m
    ao_ramp = nt.nodes.new("ShaderNodeValToRGB")
    ao_ramp.color_ramp.elements[0].position = 0.15
    ao_ramp.color_ramp.elements[0].color = (0.18, 0.18, 0.19, 1.0)
    ao_ramp.color_ramp.elements[1].position = 0.88
    ao_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ao_ramp.inputs["Fac"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.blend_type = "MULTIPLY"
    mix_col.inputs["Factor"].default_value = ao_dark_fac
    if image_color_node is not None:
        nt.links.new(image_color_node.outputs["Color"], mix_col.inputs["A"])
    else:
        mix_col.inputs["A"].default_value = base_color
    nt.links.new(ao_ramp.outputs["Color"], mix_col.inputs["B"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    # 2. Fingerprint / oil-smudge low-frequency roughness breakup + dusty AO corner roughness
    smudge = nt.nodes.new("ShaderNodeTexNoise")
    smudge.inputs["Scale"].default_value = 18.0
    smudge.inputs["Detail"].default_value = 5.0
    smudge.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], smudge.inputs["Vector"])

    mr_r = nt.nodes.new("ShaderNodeMapRange")
    mr_r.clamp = True
    mr_r.inputs["From Min"].default_value = 0.25
    mr_r.inputs["From Max"].default_value = 0.78
    mr_r.inputs["To Min"].default_value = max(0.02, rough_base - rough_var)
    mr_r.inputs["To Max"].default_value = min(0.96, rough_base + rough_var)
    nt.links.new(smudge.outputs["Fac"], mr_r.inputs["Value"])

    # Invert AO -> crevices add matte roughness
    inv_ao = nt.nodes.new("ShaderNodeMath")
    inv_ao.operation = "SUBTRACT"
    inv_ao.inputs[0].default_value = 1.0
    nt.links.new(ao.outputs["AO"], inv_ao.inputs[1])
    mul_ao = nt.nodes.new("ShaderNodeMath")
    mul_ao.operation = "MULTIPLY"
    mul_ao.inputs[1].default_value = ao_rough_add
    nt.links.new(inv_ao.outputs["Value"], mul_ao.inputs[0])
    add_r = nt.nodes.new("ShaderNodeMath")
    add_r.operation = "ADD"
    add_r.use_clamp = True
    nt.links.new(mr_r.outputs["Result"], add_r.inputs[0])
    nt.links.new(mul_ao.outputs["Value"], add_r.inputs[1])
    nt.links.new(add_r.outputs["Value"], bsdf.inputs["Roughness"])

    # 3. Cycles ShaderNodeBevel for physical micro-fillet edge catchlights
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.samples = 4
    bev.inputs["Radius"].default_value = bevel_r_m
    if bump_node is not None:
        nt.links.new(bev.outputs["Normal"], bump_node.inputs["Normal"])
        nt.links.new(bump_node.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        nt.links.new(bev.outputs["Normal"], bsdf.inputs["Normal"])
    return tc


def make_imperfect_metal(
    name: str,
    color=(0.60, 0.61, 0.63, 1.0),
    rough: float = 0.24,
    anisotropic: float = 0.60,
    brush_scale: Tuple[float, float, float] = (1.0, 58.0, 1.0),
    bump_strength: float = 0.045,
    ao_dist_m: float = 0.025,
    bevel_r_m: float = 0.0005,
    specular_tint=(0.88, 0.90, 0.94, 1.0),
    metallic: float = 0.96,
):
    """Photoreal anisotropic brushed / micro-scratched metal with crevice AO & edge bevel glints."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Metallic"].default_value = metallic
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = anisotropic
    if "Specular Tint" in bsdf.inputs:
        bsdf.inputs["Specular Tint"].default_value = specular_tint

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = brush_scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    brush = nt.nodes.new("ShaderNodeTexNoise")
    brush.inputs["Scale"].default_value = 95.0
    brush.inputs["Detail"].default_value = 8.0
    brush.inputs["Roughness"].default_value = 0.68
    nt.links.new(mp.outputs["Vector"], brush.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.00025
    nt.links.new(brush.outputs["Fac"], bump.inputs["Height"])

    _wire_imperfect_core(
        nt, bsdf, (*color[:3], 1.0), rough_base=rough, rough_var=0.055,
        ao_dist_m=ao_dist_m, ao_dark_fac=0.55, ao_rough_add=0.14,
        bevel_r_m=bevel_r_m, bump_node=bump,
    )
    return mat


def make_imperfect_polymer(
    name: str,
    color=(0.025, 0.027, 0.031, 1.0),
    rough: float = 0.50,
    spec: float = 0.30,
    coat: float = 0.0,
    grain_scale: float = 340.0,
    bump_strength: float = 0.14,
    ao_dist_m: float = 0.028,
    bevel_r_m: float = 0.0006,
):
    """Injection-molded polymer with VDI-24/27 grain, mold-flow breakup, crevice AO & micro bevels."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.24

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = grain_scale
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = grain_scale * 0.45
    noi.inputs["Detail"].default_value = 8.0
    mix_g = nt.nodes.new("ShaderNodeMix")
    mix_g.data_type = "FLOAT"
    mix_g.inputs["Factor"].default_value = 0.45
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.0003
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], mix_g.inputs["A"])
    nt.links.new(noi.outputs["Fac"], mix_g.inputs["B"])
    nt.links.new(mix_g.outputs["Result"], bump.inputs["Height"])

    _wire_imperfect_core(
        nt, bsdf, (*color[:3], 1.0), rough_base=rough, rough_var=0.065,
        ao_dist_m=ao_dist_m, ao_dark_fac=0.68, ao_rough_add=0.14,
        bevel_r_m=bevel_r_m, bump_node=bump,
    )
    return mat


def make_imperfect_rubber(
    name: str,
    color=(0.011, 0.012, 0.014, 1.0),
    rough: float = 0.78,
    ao_dist_m: float = 0.065,
    bump_strength: float = 0.22,
):
    """Vulcanized matte rubber (tires, grips) with micro-pits & slightly dusty gray groove crevices."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 260.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.0006
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])

    _wire_imperfect_core(
        nt, bsdf, (*color[:3], 1.0), rough_base=rough, rough_var=0.075,
        ao_dist_m=ao_dist_m, ao_dark_fac=0.52, ao_rough_add=0.12,
        bevel_r_m=0.0012, bump_node=bump,
    )
    return mat


def make_imperfect_image_mat(
    name: str,
    img_path: Path,
    metallic: float = 0.0,
    rough: float = 0.30,
    spec: float = 0.38,
    coat: float = 0.0,
    ao_dist_m: float = 0.018,
    bevel_r_m: float = 0.0004,
):
    """UV-mapped 2K graphic/PCB/label material enriched with crevice AO, smudge breakup & edge bevels."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    _wire_imperfect_core(
        nt, bsdf, (0.5, 0.5, 0.5, 1.0), rough_base=rough, rough_var=0.045,
        ao_dist_m=ao_dist_m, ao_dark_fac=0.38, ao_rough_add=0.09,
        bevel_r_m=bevel_r_m, image_color_node=tex,
    )
    return mat


def make_photoreal_kapton_fpc(name: str = "Mat_Photoreal_Kapton_FPC", trace_img_path: Optional[Path] = None):
    """Deep translucent amber-orange polyimide Kapton FPC with fine embedded copper traces & crinkle bump."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    if trace_img_path is not None and trace_img_path.is_file():
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(trace_img_path), check_existing=True)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = "Y"
        wave.inputs["Scale"].default_value = 54.0
        nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (0.30, 0.048, 0.002, 1.0)
        ramp.color_ramp.elements[1].position = 0.68
        ramp.color_ramp.elements[1].color = (0.78, 0.21, 0.008, 1.0)
        nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    crinkle = nt.nodes.new("ShaderNodeTexNoise")
    crinkle.inputs["Scale"].default_value = 26.0
    crinkle.inputs["Detail"].default_value = 4.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.032
    bump.inputs["Distance"].default_value = 0.0002
    nt.links.new(tc.outputs["Object"], crinkle.inputs["Vector"])
    nt.links.new(crinkle.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 0.22
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.56
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.65
        bsdf.inputs["Coat Roughness"].default_value = 0.10
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.12
    return mat


def make_automotive_windshield_glass(name: str = "Mat_Auto_Windshield"):
    """Architectural thin laminated automotive windshield glass (transparent smoked blue-gray, zero milky glare)."""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.76, 0.84, 0.90, 1.0)

    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.90, 0.95, 1.0, 1.0)
    glossy.inputs["Roughness"].default_value = 0.025

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.36
    nt.links.new(lw.outputs["Fresnel"], mul.inputs[0])

    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs["Value"], mix_s.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_s.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_automotive_ghost_shell(name: str = "Mat_Auto_Mirror_Ghost"):
    """Ref-3 automotive mirror-chrome/clearcoat Fresnel ghost shell: crystal-clear center (0.04 alpha)
    revealing full dense powertrain/blue seats, with RAZOR dark-chrome reflective edges!"""
    bpy, _, _, _ = _require_bpy()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.36
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.08
    ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.02, 1.0)
    e1 = ramp.color_ramp.elements.new(0.42)
    e1.color = (0.44, 0.44, 0.44, 1.0)
    ramp.color_ramp.elements[2].position = 0.72
    ramp.color_ramp.elements[2].color = (0.94, 0.94, 0.94, 1.0)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])

    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.996, 0.997, 1.0, 1.0)

    # Ref-3 luminous silver-graphite polycarbonate X-ray edges (NOT ink-black absorption!)
    chrome = nt.nodes.new("ShaderNodeBsdfPrincipled")
    chrome.inputs["Base Color"].default_value = (0.36, 0.40, 0.48, 1.0)
    chrome.inputs["Metallic"].default_value = 0.62
    chrome.inputs["Roughness"].default_value = 0.07
    if "Coat Weight" in chrome.inputs:
        chrome.inputs["Coat Weight"].default_value = 1.0
        chrome.inputs["Coat Roughness"].default_value = 0.02
    if "Specular Tint" in chrome.inputs:
        chrome.inputs["Specular Tint"].default_value = (0.94, 0.96, 1.0, 1.0)

    # Mix front-face Fresnel ghost vs clean transparent backfaces (kills double-wall blackening!)
    mix_front = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Color"], mix_front.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_front.inputs[1])
    nt.links.new(chrome.outputs["BSDF"], mix_front.inputs[2])

    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_s.inputs["Fac"])
    nt.links.new(mix_front.outputs["Shader"], mix_s.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    return mat


def setup_keyshot_pin_lighting_stage(
    scene,
    style: str = "surgical_pure_white",
    center_m: Sequence[float] = (0.0, 0.0, 0.05),
    span_m: float = 0.35,
    exposure: Optional[float] = None,
    floor_z_override: Optional[float] = None,
) -> None:
    """KeyShot-grade black-and-white pin-lighting studio rig with `Is Camera Ray` backdrop isolation,
    pitch-black reflection base + bright white gradient strip reflection cards + negative-fill baffles."""
    bpy, bmesh, _, Vector = _require_bpy()
    st = str(style).strip().lower()
    if st not in KEYSHOT_PRESETS:
        raise ValueError(f"Unknown KeyShot style '{style}'. Valid: {sorted(KEYSHOT_PRESETS.keys())}")
    cfg = KEYSHOT_PRESETS[st]

    old_rig = bpy.data.collections.get("99_Studio_Rig")
    if old_rig is not None:
        for obj in list(old_rig.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old_rig)
    col = bpy.data.collections.new("99_Studio_Rig")
    scene.collection.children.link(col)

    cx, cy, cz = float(center_m[0]), float(center_m[1]), float(center_m[2])
    s = max(0.16, float(span_m))

    # Color management calibrated for AgX High Contrast
    for vn in ("AgX", "Filmic", "Standard"):
        try:
            scene.view_settings.view_transform = vn
            break
        except TypeError:
            continue
    for ln in (cfg["agx_look"], "AgX - Medium High Contrast", "None"):
        try:
            scene.view_settings.look = ln
            break
        except TypeError:
            continue
    scene.view_settings.exposure = float(cfg["exposure"] if exposure is None else exposure)

    if hasattr(scene, "cycles"):
        scene.cycles.max_bounces = 10
        scene.cycles.diffuse_bounces = 4
        scene.cycles.glossy_bounces = 8
        scene.cycles.transmission_bounces = 8
        scene.cycles.transparent_max_bounces = 16

    # World shader: near-black reflection base for razor metallic contrast + Is Camera Ray backdrop!
    world = scene.world or bpy.data.worlds.new("KeyShot_Pin_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    lp = nt.nodes.new("ShaderNodeLightPath")

    bg_refl = nt.nodes.new("ShaderNodeBackground")
    bg_refl.inputs["Color"].default_value = (*cfg["reflection_base_rgb"], 1.0)
    bg_refl.inputs["Strength"].default_value = 1.15 if st == "white_ghost_radial" else 0.85

    if st == "warm_editorial_gradient":
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Window"], sep.inputs["Vector"])
        m_x = nt.nodes.new("ShaderNodeMath")
        m_x.operation = "MULTIPLY"
        m_x.inputs[1].default_value = 0.44
        m_y = nt.nodes.new("ShaderNodeMath")
        m_y.operation = "SUBTRACT"
        m_y.inputs[0].default_value = 1.0
        m_add = nt.nodes.new("ShaderNodeMath")
        m_add.operation = "ADD"
        nt.links.new(sep.outputs["X"], m_x.inputs[0])
        nt.links.new(sep.outputs["Y"], m_y.inputs[1])
        nt.links.new(m_x.outputs["Value"], m_add.inputs[0])
        nt.links.new(m_y.outputs["Value"], m_add.inputs[1])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = 1.48
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "EASE"
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (*cfg["taupe_top_left_rgb"], 1.0)
        em = ramp.color_ramp.elements.new(0.50)
        em.color = (*cfg["stone_mid_rgb"], 1.0)
        ramp.color_ramp.elements[2].position = 1.0
        ramp.color_ramp.elements[2].color = (*cfg["pearl_bottom_rgb"], 1.0)
        nt.links.new(m_add.outputs["Value"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
        bg_cam = nt.nodes.new("ShaderNodeBackground")
        bg_cam.inputs["Strength"].default_value = cfg["gradient_strength"]
        nt.links.new(ramp.outputs["Color"], bg_cam.inputs["Color"])
    else:
        bg_cam = nt.nodes.new("ShaderNodeBackground")
        bg_cam.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bg_cam.inputs["Strength"].default_value = cfg["camera_white_strength"]

    mix_w = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix_w.inputs["Fac"])
    if st == "white_ghost_radial":
        # Separate diffuse ambient (0.08 -> crisp dark floor shadows!) from glossy chrome reflections (0.85)
        bg_diff = nt.nodes.new("ShaderNodeBackground")
        bg_diff.inputs["Color"].default_value = (*cfg["reflection_base_rgb"], 1.0)
        bg_diff.inputs["Strength"].default_value = 0.08
        mix_d = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Diffuse Ray"], mix_d.inputs["Fac"])
        nt.links.new(bg_refl.outputs["Background"], mix_d.inputs[1])
        nt.links.new(bg_diff.outputs["Background"], mix_d.inputs[2])
        nt.links.new(mix_d.outputs["Shader"], mix_w.inputs[1])
    else:
        nt.links.new(bg_refl.outputs["Background"], mix_w.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_w.inputs[2])
    nt.links.new(mix_w.outputs["Shader"], out.inputs["Surface"])

    # Helper: Camera-invisible physical KeyShot pin-light strip softboxes
    def _add_pin_strip(name: str, off_mul: Tuple[float, float, float], w_m: float, h_m: float, energy: float, color=(1.0, 1.0, 1.0), spread_deg: float = 55.0):
        ld = bpy.data.lights.new(name=f"{name}_Data", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = w_m * s
        ld.size_y = h_m * s
        # Fixed physical irradiance scale (was 14.0 -> +2.67 EV blown out!)
        ld.energy = energy * (s * s) * 2.2
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        col.objects.link(lo)
        lo.location = (cx + off_mul[0] * s, cy + off_mul[1] * s, cz + off_mul[2] * s)
        lo.rotation_euler = (Vector((cx, cy, cz)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        if hasattr(lo, "visible_camera"):
            lo.visible_camera = False
        return lo

    # High-contrast narrow white pin strips tuned per style
    if st == "white_ghost_radial":
        _add_pin_strip("KS_KeyStrip_Main",    (1.45, -1.55, 1.35), 0.54, 1.90, 4.5,  (1.00, 0.99, 0.97), spread_deg=40.0)
        fill_lo = _add_pin_strip("KS_FillStrip_Soft",   (-2.05, -1.45, 0.85), 1.40, 1.55, 0.28, (0.90, 0.94, 1.00), spread_deg=72.0)
        if hasattr(fill_lo, "visible_diffuse"):
            fill_lo.visible_diffuse = True
        rim_lo = _add_pin_strip("KS_RimStrip_Back",    (-0.55, 1.60, 1.30),  2.30, 0.36, 11.0, (0.98, 0.99, 1.00), spread_deg=40.0)
        if hasattr(rim_lo, "visible_diffuse"):
            rim_lo.visible_diffuse = False
        ov_lo = _add_pin_strip("KS_Overhead_Ribbon",  (0.10, -0.20, 2.30),  1.70, 0.38, 2.8,  (1.00, 1.00, 1.00), spread_deg=50.0)
        if hasattr(ov_lo, "visible_diffuse"):
            ov_lo.visible_diffuse = False
        # Dominant directional SUN key (>85% floor diffuse!) produces unmistakable Ref-3 contact shadows!
        sun_d = bpy.data.lights.new(name="KS_Shadow_Sun_Data", type="SUN")
        sun_d.energy = 6.5
        sun_d.color = (1.0, 0.99, 0.98)
        sun_d.angle = math.radians(8.0)
        sun_o = bpy.data.objects.new("KS_Shadow_Sun", sun_d)
        col.objects.link(sun_o)
        sun_o.location = (cx + 0.45 * s, cy - 0.42 * s, cz + 2.35 * s)
        sun_o.rotation_euler = (Vector((cx, cy, cz)) - sun_o.location).to_track_quat("-Z", "Y").to_euler()
    elif st == "warm_editorial_gradient":
        _add_pin_strip("KS_KeyStrip_Main",    (1.45, -1.65, 1.35), 0.68, 2.35, 12.2, (1.00, 0.98, 0.94), spread_deg=50.0)
        _add_pin_strip("KS_FillStrip_Soft",   (-1.95, -1.40, 0.78), 1.60, 1.75, 2.15, (0.90, 0.94, 1.00), spread_deg=80.0)
        _add_pin_strip("KS_RimStrip_Back",    (-0.55, 1.55, 1.30),  2.40, 0.40, 12.2, (0.98, 0.99, 1.00), spread_deg=44.0)
        _add_pin_strip("KS_Overhead_Ribbon",  (0.10, -0.25, 2.25),  1.95, 0.44, 5.2,  (1.00, 1.00, 1.00), spread_deg=58.0)
    else:
        _add_pin_strip("KS_KeyStrip_Main",    (1.45, -1.65, 1.40), 0.64, 2.35, 12.0, (1.00, 0.98, 0.94), spread_deg=50.0)
        _add_pin_strip("KS_FillStrip_Soft",   (-1.85, -1.45, 0.85), 1.65, 1.75, 1.95, (0.92, 0.96, 1.00), spread_deg=82.0)
        _add_pin_strip("KS_RimStrip_Back",    (-0.55, 1.55, 1.30),  2.40, 0.42, 12.8, (0.98, 0.99, 1.00), spread_deg=44.0)
        _add_pin_strip("KS_Overhead_Ribbon",  (0.10, -0.25, 2.25),  1.95, 0.46, 5.6,  (1.00, 1.00, 1.00), spread_deg=58.0)

    # Physical pitch-black negative-fill baffles (visible to glossy rays ONLY — razor chrome contrast!)
    bmat = bpy.data.materials.new("Mat_KS_BlackBaffle")
    bmat.use_nodes = True
    bbsdf = next(n for n in bmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bbsdf.inputs["Base Color"].default_value = (0.005, 0.006, 0.008, 1.0)
    bbsdf.inputs["Roughness"].default_value = 0.99
    if st == "surgical_pure_white":
        baffle_specs = (("KS_NegBaffle_L", (-1.92, 0.72, 0.22)), ("KS_NegBaffle_R", (2.05, 0.95, 0.02)))
        bscale = (0.92 * s, 1.50 * s, 1.0)
    else:
        baffle_specs = (("KS_NegBaffle_L", (-1.45, 0.52, 0.18)), ("KS_NegBaffle_R", (1.65, 0.72, -0.04)))
        bscale = (1.15 * s, 1.85 * s, 1.0)
    for bn, om in baffle_specs:
        bm_b = bmesh.new()
        ret = bmesh.ops.create_grid(bm_b, x_segments=1, y_segments=1, size=0.5)
        bmesh.ops.scale(bm_b, vec=bscale, verts=ret["verts"])
        bmsh = bpy.data.meshes.new(f"{bn}_Mesh")
        bm_b.to_mesh(bmsh)
        bm_b.free()
        bo = bpy.data.objects.new(bn, bmsh)
        col.objects.link(bo)
        bo.data.materials.append(bmat)
        bo.location = (cx + om[0] * s, cy + om[1] * s, cz + om[2] * s)
        bo.rotation_euler = (Vector((cx, cy, cz)) - bo.location).to_track_quat("-Z", "Y").to_euler()
        for attr in ("visible_camera", "visible_shadow", "visible_diffuse"):
            if hasattr(bo, attr):
                setattr(bo, attr, False)

    # Cycles Shadow Catcher floor (white_ghost_radial)
    if cfg["shadow_catcher"]:
        fz = float(floor_z_override) if floor_z_override is not None else (cz - s * 0.40)
        bm_f = bmesh.new()
        ret = bmesh.ops.create_grid(bm_f, x_segments=1, y_segments=1, size=s * 5.2)
        bmesh.ops.translate(bm_f, vec=(cx, cy, fz), verts=ret["verts"])
        fm = bpy.data.meshes.new("KS_ShadowCatcher_Mesh")
        bm_f.to_mesh(fm)
        bm_f.free()
        sc = bpy.data.objects.new("KS_Shadow_Catcher", fm)
        col.objects.link(sc)
        sc.is_shadow_catcher = True
        sm = bpy.data.materials.new("Mat_KS_ShadowCatcher")
        sm.use_nodes = True
        sbsdf = next(n for n in sm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        sbsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        sbsdf.inputs["Roughness"].default_value = 0.94
        sc.data.materials.append(sm)


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Photoreal KeyShot pin-lighting & 4-layer surface imperfection shader kit (v4.1.0).")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)
    if args.self_test:
        assert len(KEYSHOT_PRESETS) == 3
        for k, v in KEYSHOT_PRESETS.items():
            assert v["keep_inter_part_shadows"] is True, f"{k} must preserve inter-part shadows"
            assert v["exposure"] <= -0.7, f"{k} exposure too high"
        print(json.dumps({"ok": True, "presets": list(KEYSHOT_PRESETS.keys())}, indent=2))
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
