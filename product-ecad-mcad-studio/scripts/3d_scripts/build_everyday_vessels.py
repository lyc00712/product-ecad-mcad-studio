#!/usr/bin/env python3
"""Everyday Vessels & Non-Electronic Industrial Craft Showcase (水杯 · 锅 · 碗 · 瓢 · 盆) — v2.0.0.

Embodies Sori Yanagi (用之美 organic curves, rolled rims, asymmetrical pouring lips), Kenya Hara
(Emptiness & five-sense tactility), Naoto Fukasawa (Without Thought ergonomics), and Oki Sato / nendo
(quiet poetic structural harmony). Builds 5 variable-thickness spline-lathed vessels with authentic
Wabi-Sabi stoneware speckle glaze, unglazed raw terracotta foot rings, tri-ply copper/stainless steel,
turned solid brass, powder-coated ceramic sage, spun titanium, and oiled American walnut wood.

Usage:
  python build_everyday_vessels.py --export-manifest vessels.json
  blender -b --python build_everyday_vessels.py -- --output ./renders --render
"""

from __future__ import annotations

import argparse
import json
import math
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


def build_vessels_manifest() -> Dict[str, Any]:
    """Parametric Golden-Ratio / Mingei vessel family manifest (all dimensions in mm)."""
    return {
        "collection": "Japanese Masters Everyday Vessels Aesthetic Suite (v2.0.0)",
        "design_lineage": ["Sori Yanagi (Use-Beauty)", "Kenya Hara (Haptic Emptiness)", "Naoto Fukasawa (Without Thought)", "Oki Sato / nendo"],
        "vessels": [
            {"id": "cup_tumbler", "name": "Insulated_Ceramic_Titanium_Tumbler", "category": "水杯", "pos_mm": [-205.0, 12.0, 0.0], "rim_d_mm": 76.0, "height_mm": 158.0},
            {"id": "dutch_pot", "name": "TriPly_Copper_Stainless_Pot", "category": "锅", "pos_mm": [-18.0, 96.0, 0.0], "rim_d_mm": 192.0, "height_mm": 134.0},
            {"id": "tea_bowl", "name": "WabiSabi_Stoneware_Bowl", "category": "碗", "pos_mm": [-90.0, -108.0, 0.0], "rim_d_mm": 134.0, "height_mm": 74.0},
            {"id": "serving_ladle", "name": "Yanagi_Walnut_Steel_Ladle", "category": "瓢", "pos_mm": [58.0, -148.0, 0.0], "bowl_d_mm": 78.0, "length_mm": 248.0},
            {"id": "ceramic_basin", "name": "Ribbed_Basalt_Ceramic_Basin", "category": "盆", "pos_mm": [248.0, 34.0, 0.0], "rim_d_mm": 242.0, "height_mm": 84.0},
        ],
    }


def _catmull_rom_chain(pts: List[Tuple[float, float]], samples_per_seg: int = 8) -> List[Tuple[float, float]]:
    """Interpolate a smooth G2-continuous 2D (radius_mm, z_mm) curve through control points."""
    if len(pts) < 3:
        return list(pts)
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out: List[Tuple[float, float]] = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(samples_per_seg):
            t = s / samples_per_seg
            t2, t3 = t * t, t * t * t
            r = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            z = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((max(0.0, r), z))
    out.append(pts[-1])
    return out


def _lathe_vessel(
    name: str,
    profile_rz: List[Tuple[float, float]],
    loc_mm: Tuple[float, float, float],
    col,
    mat_primary,
    mat_secondary=None,
    secondary_z_max_mm: Optional[float] = None,
    secondary_z_min_mm: Optional[float] = None,
    segs: int = 72,
    rib_amp_mm: float = 0.0,
    rib_pitch_mm: float = 4.5,
    spout_pull_mm: float = 0.0,
):
    """Build a smooth closed variable-thickness surface-of-revolution vessel from a (r, z) loop."""
    import bpy  # type: ignore
    import bmesh  # type: ignore

    bm = bmesh.new()
    rings = []
    for r_mm, z_mm in profile_rz:
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * (i / segs)
            r_eff = r_mm
            # Optional delicate hand-thrown horizontal lathe turning ribs on outer belly
            if rib_amp_mm > 0.0 and r_mm > 50.0 and 16.0 < z_mm < 76.0:
                r_eff += rib_amp_mm * math.sin(2.0 * math.pi * z_mm / rib_pitch_mm)
            # Optional Sori Yanagi asymmetrical pinched pouring spout near top rim
            if spout_pull_mm > 0.0 and z_mm > 65.0:
                sp_w = max(0.0, math.cos(ang)) ** 10
                r_eff += spout_pull_mm * sp_w * min(1.0, (z_mm - 65.0) / 30.0)
            ring.append(bm.verts.new((r_eff * math.cos(ang) * MM, r_eff * math.sin(ang) * MM, z_mm * MM)))
        rings.append(ring)

    n_rings = len(rings)
    for k in range(n_rings - 1):
        z_avg = 0.5 * (profile_rz[k][1] + profile_rz[k + 1][1])
        use_sec = False
        if mat_secondary is not None:
            if secondary_z_max_mm is not None and z_avg <= secondary_z_max_mm:
                use_sec = True
            if secondary_z_min_mm is not None and z_avg >= secondary_z_min_mm:
                use_sec = True
        for i in range(segs):
            j = (i + 1) % segs
            v0, v1, v2, v3 = rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]
            if len({v0, v1, v2, v3}) == 4:
                try:
                    f = bm.faces.new((v0, v1, v2, v3))
                    f.smooth = True
                    f.material_index = 1 if use_sec else 0
                except ValueError:
                    pass

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00004)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (loc_mm[0] * MM, loc_mm[1] * MM, loc_mm[2] * MM)
    obj.data.materials.append(mat_primary)
    if mat_secondary is not None:
        obj.data.materials.append(mat_secondary)
    col.objects.link(obj)
    return obj


def _make_stoneware_glaze_material(name: str, base_rgb: Tuple[float, float, float], speck_rgb: Tuple[float, float, float], rough_lo: float = 0.34, rough_hi: float = 0.48, coat: float = 0.24):
    """Procedural Wabi-Sabi matte stoneware ceramic glaze with fine mineral iron-fleck speckles."""
    import bpy  # type: ignore

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Metallic"].default_value = 0.0
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.52
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.36
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.22

    tc = nodes.new("ShaderNodeTexCoord")
    # Mineral iron-fleck speckles (Voronoi F1 -> tight threshold ramp)
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 280.0
    cr = nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (*speck_rgb, 1.0)
    cr.color_ramp.elements[1].position = 0.14
    cr.color_ramp.elements[1].color = (*base_rgb, 1.0)
    links.new(tc.outputs["Object"], vor.inputs["Vector"])
    links.new(vor.outputs["Distance"], cr.inputs["Fac"])

    # Soft handmade ceramic glaze undulation + micro-roughness variation
    ns = nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 42.0
    ns.inputs["Detail"].default_value = 7.0
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = rough_lo
    mr.inputs["To Max"].default_value = rough_hi
    bmp = nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.032
    bmp.inputs["Distance"].default_value = 0.0004
    links.new(tc.outputs["Object"], ns.inputs["Vector"])
    links.new(ns.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def _make_oiled_walnut_material(name: str = "Walnut_Oiled_Wood"):
    """Procedural warm American walnut wood grain with satin hand-rubbed oil finish."""
    import bpy  # type: ignore

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.38
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.34
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.16
        bsdf.inputs["Coat Roughness"].default_value = 0.28

    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 2.2, 12.0)
    wv = nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 6.5
    wv.inputs["Distortion"].default_value = 5.2
    wv.inputs["Detail"].default_value = 5.0
    cr = nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.18
    cr.color_ramp.elements[0].color = (0.048, 0.024, 0.012, 1.0)
    cr.color_ramp.elements[1].position = 0.82
    cr.color_ramp.elements[1].color = (0.195, 0.102, 0.048, 1.0)
    bmp = nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.045
    bmp.inputs["Distance"].default_value = 0.0004
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(wv.outputs["Fac"], bmp.inputs["Height"])
    links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _build_curved_handle(name: str, pts_mm: List[Tuple[float, float, float]], radii_mm: List[float], loc_mm: Tuple[float, float, float], col, mat, segs: int = 20):
    """Build a smooth swept organic handle/loop tube along a 3D spline with variable ergonomic radius."""
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Vector  # type: ignore

    bm = bmesh.new()
    rings = []
    for idx, p in enumerate(pts_mm):
        pv = Vector((p[0] * MM, p[1] * MM, p[2] * MM))
        if idx == 0:
            t = (Vector(pts_mm[1]) - Vector(pts_mm[0])).normalized()
        elif idx == len(pts_mm) - 1:
            t = (Vector(pts_mm[-1]) - Vector(pts_mm[-2])).normalized()
        else:
            t = (Vector(pts_mm[idx + 1]) - Vector(pts_mm[idx - 1])).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
        u = t.cross(up).normalized()
        v = t.cross(u).normalized()
        rad = radii_mm[idx] * MM
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * (s / segs)
            # Slightly flattened oval cross-section (1.25:0.78) for natural finger grip!
            off = u * (rad * 1.25 * math.cos(ang)) + v * (rad * 0.78 * math.sin(ang))
            ring.append(bm.verts.new(pv + off))
        rings.append(ring)

    for k in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((rings[k][s], rings[k][sn], rings[k + 1][sn], rings[k + 1][s]))
            f.smooth = True
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (loc_mm[0] * MM, loc_mm[1] * MM, loc_mm[2] * MM)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_and_render_vessels(
    output_dir: Path,
    hdri_path: Optional[Path] = None,
    do_render: bool = True,
    res_x: int = 1600,
    res_y: int = 1200,
    samples: int = 56,
) -> Dict[str, Any]:
    import bpy  # type: ignore
    from mathutils import Vector  # type: ignore

    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import export_scene
    import fine_package_builder as fpb

    manifest = build_vessels_manifest()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    export_scene.set_render_engine(scene)
    # Poetic warm architectural window-light chiaroscuro over honed dark limestone bench (zero blown highlights!)
    export_scene.setup_studio_environment(
        scene,
        floor_z_m=0.0,
        add_backdrop=True,
        hdri_path=hdri_path,
        hdri_rotation_deg=65.0,
        exposure=-0.86 if (hdri_path and hdri_path.exists()) else -0.35,
        mood="cinematic_dark",
    )

    # Adjust studio floor to warm honed dark travertine/limestone tabletop for serene Wabi-Sabi harmony
    floor_obj = bpy.data.objects.get("Studio_Floor")
    if floor_obj and floor_obj.data.materials:
        f_bsdf = next((n for n in floor_obj.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if f_bsdf is not None:
            f_bsdf.inputs["Base Color"].default_value = (0.036, 0.033, 0.030, 1.0)

    # Soften key light into oblique warm morning window light (4600K) with controlled peak energy so ceramic glaze speckles stay crisp!
    key_l = bpy.data.objects.get("Studio_KeyLight")
    if key_l is not None:
        key_l.location = (0.78, -0.52, 0.46)
        key_l.rotation_euler = (Vector((0.02, 0.0, 0.05)) - Vector(key_l.location)).to_track_quat("-Z", "Y").to_euler()
        key_l.data.energy = 19.0 if hdri_path else 32.0
        key_l.data.size = 0.78
        key_l.data.size_y = 0.48
        key_l.data.color = (1.0, 0.905, 0.785)
        if hasattr(key_l.data, "spread"):
            key_l.data.spread = math.radians(54.0)

    col_v = bpy.data.collections.new("01_Everyday_Vessels_Suite")
    scene.collection.children.link(col_v)
    mats = fpb.FineMaterialBank()

    # Curated tactile craft materials (muted Wabi-Sabi hues + silky brushed steel without coarse blotches!)
    mat_celadon_sage = _make_stoneware_glaze_material("Mat_Tumbler_CeladonSage", (0.245, 0.285, 0.255), (0.095, 0.112, 0.100), rough_lo=0.46, rough_hi=0.58, coat=0.14)
    mat_cream_ceramic = _make_stoneware_glaze_material("Mat_Bowl_WabiCream", (0.485, 0.445, 0.375), (0.110, 0.082, 0.060), rough_lo=0.36, rough_hi=0.50, coat=0.22)
    mat_basalt_ceramic = _make_stoneware_glaze_material("Mat_Basin_CharcoalBasalt", (0.044, 0.046, 0.050), (0.016, 0.017, 0.019), rough_lo=0.42, rough_hi=0.56, coat=0.18)
    mat_raw_clay = mats.get("Mat_Unglazed_TerracottaClay", (0.310, 0.200, 0.138, 1.0), metallic=0.0, roughness=0.86, specular_ior_level=0.20, surface_profile="ceramic_matte")
    mat_titanium = mats.get("Mat_Spun_Titanium", (0.560, 0.542, 0.520, 1.0), metallic=1.0, roughness=0.22, f82_tint=(0.86, 0.85, 0.82, 1.0), anisotropic=0.42, surface_profile="metal_anodized")
    mat_steel = mats.get("Mat_Spun_304Steel", (0.640, 0.652, 0.668, 1.0), metallic=1.0, roughness=0.23, f82_tint=(0.88, 0.90, 0.92, 1.0), anisotropic=0.48, surface_profile="metal_anodized")
    mat_copper = mats.get("Mat_TriPly_Copper", (0.760, 0.340, 0.160, 1.0), metallic=1.0, roughness=0.20, f82_tint=(0.99, 0.82, 0.68, 1.0), anisotropic=0.38, surface_profile="metal_anodized")
    mat_brass = mats.get("Mat_Turned_Brass", (0.840, 0.660, 0.295, 1.0), metallic=1.0, roughness=0.19, f82_tint=(0.98, 0.94, 0.84, 1.0), anisotropic=0.32, surface_profile="metal_anodized")
    mat_walnut = _make_oiled_walnut_material("Mat_American_Walnut")

    # 1. INSULATED ARCHITECTURAL TUMBLER / CUP (水杯): G2 tapered waist, spun titanium lip, matte sage ceramic body
    cup_ctrl = [
        (0.0, 2.0), (27.0, 2.0), (31.5, 3.0), (32.2, 8.0),
        (33.4, 38.0), (35.0, 76.0), (37.2, 122.0), (38.0, 154.0),
        (37.6, 158.0), (36.0, 158.0), (35.2, 152.0), (34.4, 122.0),
        (31.8, 72.0), (29.0, 24.0), (26.0, 12.0), (0.0, 11.0),
    ]
    _lathe_vessel(
        "Vessel_01_Insulated_Tumbler",
        _catmull_rom_chain(cup_ctrl, 6),
        (-205.0, 12.0, 0.0),
        col_v,
        mat_celadon_sage,
        mat_secondary=mat_titanium,
        secondary_z_min_mm=142.0,
        segs=72,
    )
    fpb._ccyl("Tumbler_SiliconeFoot", -205.0, 12.0, 0.0, 30.0, 2.4, None, col_v, mat_basalt_ceramic, segs=48)

    # 2. TRI-PLY ARTISANAL DUTCH POT WITH DOMED LID & BRASS KNOB (锅): Sori Yanagi flared rim + spun copper belly band!
    pot_ctrl = [
        (0.0, 0.0), (74.0, 0.0), (80.0, 3.5), (90.0, 18.0),
        (100.0, 48.0), (101.0, 78.0), (96.0, 98.0), (101.5, 105.0),
        (98.0, 106.5), (92.5, 98.0), (96.5, 76.0), (95.0, 46.0),
        (85.0, 18.0), (73.0, 6.0), (0.0, 5.0),
    ]
    _lathe_vessel(
        "Vessel_02_TriPly_PotBody",
        _catmull_rom_chain(pot_ctrl, 6),
        (-18.0, 96.0, 0.0),
        col_v,
        mat_steel,
        mat_secondary=mat_copper,
        secondary_z_max_mm=44.0,
        segs=84,
        spout_pull_mm=4.0,
    )
    lid_ctrl = [
        (0.0, 119.0), (22.0, 118.5), (56.0, 115.5), (84.0, 109.5),
        (97.5, 105.0), (98.5, 102.5), (94.0, 102.0), (82.0, 106.8),
        (54.0, 112.5), (20.0, 115.5), (0.0, 116.0),
    ]
    _lathe_vessel("Vessel_02_PotDomedLid", _catmull_rom_chain(lid_ctrl, 6), (-18.0, 96.0, 0.0), col_v, mat_steel, segs=84)
    knob_ctrl = [
        (0.0, 118.5), (7.5, 118.5), (6.5, 123.5), (12.5, 127.0),
        (15.2, 130.5), (13.8, 134.5), (6.5, 135.5), (0.0, 135.5),
    ]
    _lathe_vessel("Vessel_02_BrassFinial", _catmull_rom_chain(knob_ctrl, 5), (-18.0, 96.0, 0.0), col_v, mat_brass, segs=64)
    for sgn, tag in ((-1.0, "L"), (1.0, "R")):
        h_pts = [
            (sgn * 97.0, -24.0, 80.0),
            (sgn * 118.0, -20.0, 86.0),
            (sgn * 124.0, 0.0, 89.0),
            (sgn * 118.0, 20.0, 86.0),
            (sgn * 97.0, 24.0, 80.0),
        ]
        _build_curved_handle(f"Vessel_02_Handle_{tag}", h_pts, [4.2, 4.5, 4.8, 4.5, 4.2], (-18.0, 96.0, 0.0), col_v, mat_steel, segs=18)

    # 3. HAND-THROWN WABI-SABI STONEWARE TEA BOWL (碗): Elevated kodai foot ring + speckled warm cream glaze + raw terracotta clay rim!
    bowl_ctrl = [
        (0.0, 5.0), (28.0, 4.8), (30.0, 0.0), (34.0, 0.0), (35.5, 8.5),
        (46.0, 15.0), (59.0, 32.0), (65.5, 54.0), (67.0, 72.5),
        (65.0, 74.5), (63.0, 72.0), (61.2, 54.0), (54.0, 34.0),
        (41.0, 18.0), (22.0, 11.5), (0.0, 10.5),
    ]
    _lathe_vessel(
        "Vessel_03_Stoneware_Bowl",
        _catmull_rom_chain(bowl_ctrl, 6),
        (-90.0, -108.0, 0.0),
        col_v,
        mat_cream_ceramic,
        mat_secondary=mat_raw_clay,
        secondary_z_max_mm=9.2,
        segs=84,
    )

    # 4. SCULPTED YANAGI SERVING LADLE (瓢): Curved brushed copper-steel scoop + oiled American walnut handle!
    ladle_loc = (58.0, -148.0, 0.0)
    scoop_ctrl = [
        (0.0, 0.0), (14.0, 1.2), (27.0, 8.5), (36.5, 22.0), (39.5, 34.0),
        (37.2, 35.5), (34.5, 23.0), (25.0, 10.5), (13.0, 3.6), (0.0, 2.6),
    ]
    _lathe_vessel("Vessel_04_LadleScoop", _catmull_rom_chain(scoop_ctrl, 5), ladle_loc, col_v, mat_steel, mat_secondary=mat_copper, secondary_z_max_mm=14.0, segs=64, spout_pull_mm=4.0)
    neck_pts = [(36.0, 0.0, 31.0), (58.0, -4.0, 35.0), (86.0, -9.0, 40.0), (108.0, -14.0, 42.5)]
    _build_curved_handle("Vessel_04_LadleNeck", neck_pts, [3.2, 3.0, 3.3, 4.0], ladle_loc, col_v, mat_steel, segs=18)
    wood_pts = [(104.0, -13.0, 42.0), (136.0, -20.0, 44.5), (172.0, -28.0, 42.0), (196.0, -33.0, 36.0)]
    _build_curved_handle("Vessel_04_WalnutHandle", wood_pts, [5.4, 7.2, 8.0, 6.2], ladle_loc, col_v, mat_walnut, segs=22)

    # 5. MINIMALIST RIBBED BASALT CERAMIC BASIN (盆): Wide serene Golden-Ratio bowl with tactile horizontal lathe ribs!
    basin_ctrl = [
        (0.0, 6.0), (70.0, 5.5), (74.0, 0.0), (79.0, 0.0), (81.5, 11.0),
        (98.0, 22.0), (112.0, 46.0), (119.5, 68.0), (121.0, 82.5),
        (117.5, 84.5), (114.5, 81.5), (112.5, 66.0), (104.5, 44.0),
        (90.0, 24.0), (66.0, 14.0), (0.0, 12.0),
    ]
    _lathe_vessel(
        "Vessel_05_Basalt_Basin",
        _catmull_rom_chain(basin_ctrl, 6),
        (248.0, 34.0, 0.0),
        col_v,
        mat_basalt_ceramic,
        mat_secondary=mat_raw_clay,
        secondary_z_max_mm=10.5,
        segs=96,
        rib_amp_mm=0.45,
        rib_pitch_mm=5.2,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    renders: Dict[str, str] = {}

    if do_render:
        # View 1: Harmonious Editorial Still-Life Hero (all 5 vessels 100% uncropped with generous Ku negative space & zero collision!)
        p_hero = output_dir / "vessels_family_hero.png"
        export_scene.render_camera_view(
            scene, p_hero,
            location=(0.045, -1.120, 0.460),
            target=(0.032, -0.010, 0.058),
            lens=72.0, resolution=(res_x, res_y), samples=samples, dof_fstop=9.0,
        )
        renders["family_hero"] = str(p_hero)

        # View 2: Intimate Material & Craft Macro (Wabi-Sabi speckled bowl, raw clay foot, walnut ladle & spun copper pot belly!)
        p_detail = output_dir / "vessels_craft_closeup.png"
        export_scene.render_camera_view(
            scene, p_detail,
            location=(-0.030, -0.620, 0.240),
            target=(0.015, -0.085, 0.042),
            lens=86.0, resolution=(res_x, res_y), samples=samples, dof_fstop=6.3,
        )
        renders["craft_closeup"] = str(p_detail)

    return {
        "collection": manifest["collection"],
        "vessel_count": len(manifest["vessels"]),
        "renders": renders,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build & render everyday non-electronic vessels suite (水杯/锅/碗/瓢/盆) with Japanese master aesthetics.")
    p.add_argument("--export-manifest", type=Path, help="Export parametric vessel manifest JSON (pure Python, no bpy required).")
    p.add_argument("--output", type=Path, default=Path("vessels_output"))
    p.add_argument("--hdri", type=Path, help="Optional studio HDRI (.exr/.hdr).")
    p.add_argument("--render", action="store_true")
    p.add_argument("--res-x", type=int, default=1600)
    p.add_argument("--res-y", type=int, default=1200)
    p.add_argument("--samples", type=int, default=56)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(_extract_cli_args(argv))
    if args.export_manifest:
        args.export_manifest.parent.mkdir(parents=True, exist_ok=True)
        args.export_manifest.write_text(json.dumps(build_vessels_manifest(), indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({"status": "manifest_exported_without_bpy", "path": str(args.export_manifest)}, indent=2))
        return 0
    res = build_and_render_vessels(
        output_dir=args.output,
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
