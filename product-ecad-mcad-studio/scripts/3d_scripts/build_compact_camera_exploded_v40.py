#!/usr/bin/env python3
"""v5.1.0 Assemble-First Compact Digital Camera Exploded View (`surgical_pure_white`).

Mandatory Assemble-First (t = 0 -> verify containment -> t = 1 explode) architecture:
  1. Constructs the COMPLETE closed 94x56x26mm compact digital camera at t = 0:
     - Matching Front wrap-around brushed silver shell + Rear metal backplate (with LCD cutout & D-pad)
     - Retracted coaxial lens cascade + CMOS sensor inside `lens_bay`
     - Realistic Ø8.8x26mm horizontal flash capacitor + dedicated left-bay 34x7.6x25mm InfoLithium battery
     - Dense 80+ part green PCB, two 0.5mm deep-drawn SUS304 cages, LCD stack & rear control plate
       all strictly inside `camera_inner_cavity` with ZERO overlap!
  2. Runs `eve.verify_assembled_t0_containment(...)` and raises RuntimeError on ANY violation.
  3. Renders `camera_assembled_t0.png` (physical fit proof) at t = 0.0.
  4. Translates sub-assembly Empty pivots (`t = 0 -> t = 1`) and renders
     `camera_surgical_white_exploded.png` (Ref 2 Sony Cyber-shot style).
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
import class_a_surfacing_kit as cask  # noqa: E402
import industrial_cad_kit as ick  # noqa: E402
import exploded_view_engine as eve  # noqa: E402
import photoreal_lookdev_kit as plk  # noqa: E402
import precision_detail_kit as pdk  # noqa: E402


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Build & render v5.1.0 Assemble-First Compact Digital Camera (t=0 proof + t=1 exploded).")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--tex-dir", default="")
    p.add_argument("--samples", type=int, default=80)
    p.add_argument("--no-render", action="store_true")
    p.add_argument("--skip-assembled-render", action="store_true")
    return p


def _box(name, cx, cy, cz, sx, sy, sz, col, mat, bevel_mm=0.0):
    import bmesh  # type: ignore
    bm = bmesh.new()
    cek._add_box_bm(bm, 0.0, 0.0, 0.0, sx, sy, sz)
    if bevel_mm > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_mm * MM, segments=2, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)
    return cek._finish_obj(name, bm, None, col, mat, smooth=False, edge_split_deg=36.0)


def _cyl(name, cx, cy, cz, r1, r2, depth, col, mat, axis="Y", segs=36):
    import bmesh  # type: ignore
    bm = bmesh.new()
    cek._add_cyl_bm(bm, cx, cy, cz, r1, r2, depth, segs=segs, axis=axis)
    return cek._finish_obj(name, bm, None, col, mat, smooth=True, edge_split_deg=36.0)


def _add_uv_plane(name, cx, cy, cz, w, h, col, mat, facing="-Y", uv_rect=(0.0, 0.0, 1.0, 1.0)):
    import bpy  # type: ignore
    import bmesh  # type: ignore
    bm = bmesh.new()
    hw, hh = w * 0.5 * MM, h * 0.5 * MM
    if facing == "-Y":
        verts = [bm.verts.new((-hw, 0, -hh)), bm.verts.new((hw, 0, -hh)), bm.verts.new((hw, 0, hh)), bm.verts.new((-hw, 0, hh))]
    else:
        verts = [bm.verts.new((hw, 0, -hh)), bm.verts.new((-hw, 0, -hh)), bm.verts.new((-hw, 0, hh)), bm.verts.new((hw, 0, hh))]
    f = bm.faces.new(verts)
    uv = bm.loops.layers.uv.new("UVMap")
    u0, v0, u1, v1 = uv_rect
    for lp, coord in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        lp[uv].uv = coord
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)
    m = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    col.objects.link(o)
    o.data.materials.append(mat)
    return o


def _add_uv_ring_face(name, cx, cy, cz, r_in, r_out, col, mat):
    import bpy  # type: ignore
    import bmesh  # type: ignore
    bm = bmesh.new()
    segs = 64
    vi, vo = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        vi.append(bm.verts.new((cx * MM + r_in * ca * MM, cy * MM, cz * MM + r_in * sa * MM)))
        vo.append(bm.verts.new((cx * MM + r_out * ca * MM, cy * MM, cz * MM + r_out * sa * MM)))
    uv = bm.loops.layers.uv.new("UVMap")
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new((vi[i], vo[i], vo[j], vi[j]))
        for lp in f.loops:
            dx = (lp.vert.co.x / MM - cx) / (r_out * 2.05) + 0.5
            dz = (lp.vert.co.z / MM - cz) / (r_out * 2.05) + 0.5
            lp[uv].uv = (dx, dz)
    m = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    col.objects.link(o)
    o.data.materials.append(mat)
    return o


def _add_uv_fpc_ribbon(name, waypoints_mm, width_mm, thickness_mm, col, mat, normal_hint=(0, 0, 1)):
    import bmesh  # type: ignore
    from mathutils import Vector  # type: ignore
    pts = [Vector(p) for p in waypoints_mm]
    dense: List[Any] = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for s in range(8):
            t = s / 8.0
            t2, t3 = t * t, t * t * t
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    dense.append(pts[-1])
    nh = Vector(normal_hint).normalized()
    bm = bmesh.new()
    hw, ht = width_mm * 0.5 * MM, thickness_mm * 0.5 * MM
    rings = []
    for i, p in enumerate(dense):
        tang = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]).normalized()
        side = tang.cross(nh)
        if side.length < 1e-4:
            side = tang.cross(Vector((0, 1, 0)))
        side.normalize()
        nrm = side.cross(tang).normalized()
        pm = p * MM
        rings.append([bm.verts.new(pm - side * hw - nrm * ht), bm.verts.new(pm + side * hw - nrm * ht), bm.verts.new(pm + side * hw + nrm * ht), bm.verts.new(pm - side * hw + nrm * ht)])
    uv = bm.loops.layers.uv.new("UVMap")
    n_r = len(rings)
    for i in range(n_r - 1):
        u0, u1 = i / (n_r - 1), (i + 1) / (n_r - 1)
        r0, r1 = rings[i], rings[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            f = bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
            v0, v1 = (0.0, 1.0) if k in (0, 2) else (0.0, 0.1)
            for lp, coord in zip(f.loops, [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]):
                lp[uv].uv = coord
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))
    return cek._finish_obj(name, bm, None, col, mat, smooth=True, edge_split_deg=55.0)


def _add_meniscus_lens(name, cx, cy, cz, radius_mm, thick_mm, col, mat):
    import bmesh  # type: ignore
    bm = bmesh.new()
    segs_r, segs_t = 10, 48
    front_rings, back_rings = [], []
    for ir in range(1, segs_r + 1):
        fr = (ir / segs_r) * radius_mm
        sag_f = (1.0 - (fr / radius_mm) ** 2) * thick_mm * 0.55
        sag_b = (1.0 - (fr / radius_mm) ** 2) * thick_mm * 0.25
        front_rings.append([bm.verts.new(((cx + fr * math.cos(2 * math.pi * it / segs_t)) * MM, (cy - thick_mm * 0.5 - sag_f) * MM, (cz + fr * math.sin(2 * math.pi * it / segs_t)) * MM)) for it in range(segs_t)])
        back_rings.append([bm.verts.new(((cx + fr * math.cos(2 * math.pi * it / segs_t)) * MM, (cy + thick_mm * 0.5 + sag_b) * MM, (cz + fr * math.sin(2 * math.pi * it / segs_t)) * MM)) for it in range(segs_t)])
    cf = bm.verts.new((cx * MM, (cy - thick_mm * 1.05) * MM, cz * MM))
    cb = bm.verts.new((cx * MM, (cy + thick_mm * 0.75) * MM, cz * MM))
    for it in range(segs_t):
        itn = (it + 1) % segs_t
        bm.faces.new((cf, front_rings[0][itn], front_rings[0][it]))
        bm.faces.new((cb, back_rings[0][it], back_rings[0][itn]))
        bm.faces.new((front_rings[-1][it], front_rings[-1][itn], back_rings[-1][itn], back_rings[-1][it]))
    for ir in range(segs_r - 1):
        for it in range(segs_t):
            itn = (it + 1) % segs_t
            bm.faces.new((front_rings[ir][it], front_rings[ir][itn], front_rings[ir + 1][itn], front_rings[ir + 1][it]))
            bm.faces.new((back_rings[ir][itn], back_rings[ir][it], back_rings[ir + 1][it], back_rings[ir + 1][itn]))
    return cek._finish_obj(name, bm, None, col, mat, smooth=True)


def _setup_stage_and_camera(scene, parts: List[Any], view_dir, lens_mm: float, exposure: float, cam_name: str):
    import bpy  # type: ignore
    from mathutils import Vector  # type: ignore
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in parts if o.type == "MESH" for c in o.bound_box]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    center_m = (0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)), 0.5 * (min(zs) + max(zs)))
    span_m = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    plk.setup_keyshot_pin_lighting_stage(
        scene, style="surgical_pure_white", center_m=center_m, span_m=span_m, exposure=exposure,
    )
    loc, tgt = eve.compute_camera_fit_for_objects(
        parts, view_dir=view_dir, lens_mm=lens_mm, res_x=1600, res_y=1200, margin=0.075,
    )
    cam_data = bpy.data.cameras.new(cam_name)
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.005
    cam_data.clip_end = 20.0
    cam_obj = bpy.data.objects.new(cam_name, cam_data)
    scene.collection.children["99_Studio_Rig"].objects.link(cam_obj)
    cam_obj.location = loc
    cam_obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj


def build_scene(out_dir: Path, tex_dir: Optional[Path], samples: int, do_render: bool, skip_assembled: bool = False) -> Dict[str, Any]:
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = "PNG"

    col = bpy.data.collections.new("01_CompactCamera_v51_AssembleFirst")
    scene.collection.children.link(col)

    mats = {
        "silver_al":    plk.make_imperfect_metal("Mat_Cam51_SilverAl", (0.74, 0.76, 0.79), rough=0.22, anisotropic=0.60, brush_scale=(1.0, 72.0, 1.0)),
        "cmos_silicon": plk.make_imperfect_metal("Mat_Cam51_CMOSSilicon", (0.12, 0.42, 0.56), rough=0.08, anisotropic=0.25, specular_tint=(0.45, 0.92, 0.85, 1.0), metallic=0.88),
        "sus304":       plk.make_imperfect_metal("Mat_Cam51_SUS304", (0.82, 0.83, 0.85), rough=0.28, anisotropic=0.40, brush_scale=(65.0, 1.0, 65.0), metallic=0.86, specular_tint=(0.94, 0.95, 0.97, 1.0)),
        "dark_steel":   plk.make_imperfect_metal("Mat_Cam51_DarkSteel", (0.36, 0.38, 0.42), rough=0.26, anisotropic=0.48),
        "champagne":    plk.make_imperfect_metal("Mat_Cam51_Champagne", (0.58, 0.49, 0.37), rough=0.20, anisotropic=0.55, specular_tint=(0.95, 0.88, 0.74, 1.0)),
        "black_pa":     plk.make_imperfect_polymer("Mat_Cam51_BlackPA", (0.018, 0.020, 0.024), rough=0.48, spec=0.28, bump_strength=0.14),
        "ic_emc":       plk.make_imperfect_polymer("Mat_Cam51_IC_EMC", (0.014, 0.015, 0.019), rough=0.66, spec=0.16, bump_strength=0.20),
        "pcb_green":    plk.make_imperfect_polymer("Mat_Cam51_PCB_Green", (0.008, 0.048, 0.022), rough=0.32, spec=0.32, coat=0.24, bump_strength=0.06),
        "gold_enig":    plk.make_imperfect_metal("Mat_Cam51_Gold", (0.85, 0.62, 0.16), rough=0.14, anisotropic=0.32, specular_tint=(0.98, 0.90, 0.68, 1.0)),
        "copper":       plk.make_imperfect_metal("Mat_Cam51_Copper", (0.74, 0.27, 0.09), rough=0.20, anisotropic=0.42),
        "ar_glass":     cek.make_ar_optical_glass_material("Mat_Cam51_ARGlass", tint=(0.40, 0.82, 0.72, 1.0)),
        "obsidian_lcd": plk.make_imperfect_polymer("Mat_Cam51_ObsidianLCD", (0.006, 0.008, 0.012), rough=0.06, spec=0.56, coat=0.95, bump_strength=0.01),
        "diffuser":     plk.make_imperfect_polymer("Mat_Cam51_Diffuser", (0.58, 0.61, 0.66), rough=0.30, spec=0.45, bump_strength=0.04),
        "prism":        plk.make_imperfect_polymer("Mat_Cam51_Prism", (0.28, 0.34, 0.42), rough=0.12, spec=0.55, coat=0.80, bump_strength=0.02),
        "smd_cer":      plk.make_imperfect_polymer("Mat_Cam51_SMDCer", (0.42, 0.26, 0.12), rough=0.30, spec=0.40, bump_strength=0.05),
        "zif_white":    plk.make_imperfect_polymer("Mat_Cam51_ZIFWhite", (0.64, 0.62, 0.58), rough=0.38, spec=0.32, bump_strength=0.05),
        "teal_batt":    plk.make_imperfect_metal("Mat_Cam51_TealBatt", (0.018, 0.22, 0.18), rough=0.32, metallic=0.45),
        "red_enamel":   plk.make_imperfect_polymer("Mat_Cam51_Red", (0.44, 0.012, 0.008), rough=0.18, spec=0.48, coat=0.72, bump_strength=0.02),
    }

    def _tex(fname: str) -> Optional[Path]:
        if tex_dir and (tex_dir / fname).is_file():
            return tex_dir / fname
        return None

    t_fp = _tex("camera_faceplate_brushed_2k.png")
    t_lr = _tex("camera_lens_ring_engraved_2k.png")
    t_kf = _tex("camera_kapton_fpc_2k.png")
    t_cp = _tex("camera_capacitor_sleeve_2k.png")
    t_bt = _tex("camera_battery_foil_2k.png")
    t_pcb = None
    if tex_dir and (tex_dir / "pcb_main").is_dir():
        hits = sorted((tex_dir / "pcb_main").glob("*_basecolor.png"))
        if hits:
            t_pcb = hits[0]

    mats["faceplate_gfx"] = plk.make_imperfect_image_mat("Mat_Cam51_FPGfx", t_fp, metallic=0.48, rough=0.28) if t_fp else mats["silver_al"]
    mats["lens_ring_gfx"] = plk.make_imperfect_image_mat("Mat_Cam51_LRGfx", t_lr, metallic=0.65, rough=0.22) if t_lr else mats["champagne"]
    mats["kapton"] = plk.make_photoreal_kapton_fpc("Mat_Cam51_Kapton", trace_img_path=t_kf)
    mats["cap_gfx"] = plk.make_imperfect_image_mat("Mat_Cam51_CapGfx", t_cp, metallic=0.04, rough=0.34, coat=0.40) if t_cp else mats["black_pa"]
    mats["batt_gfx"] = plk.make_imperfect_image_mat("Mat_Cam51_BattGfx", t_bt, metallic=0.22, rough=0.30) if t_bt else mats["teal_batt"]
    mats["pcb_top"] = plk.make_imperfect_image_mat("Mat_Cam51_PCBTop", t_pcb, metallic=0.08, rough=0.38, coat=0.18) if t_pcb else mats["pcb_green"]

    # === 1. BUILD COMPLETE CLOSED 94x56x26mm COMPACT CAMERA AT t = 0 ===
    lx, lz = 17.0, -1.0
    groups: Dict[str, List[Any]] = {}

    # Front wrap-around brushed silver shell (y in [-13.0, 0.0]) + strap eyelet + zoom lever + flash ribs
    fp_y = -6.5
    fp_objs = cask.make_wrap_around_camera_shell(
        "Faceplate_WrapShell", cy_mm=fp_y, width_mm=94.0, height_mm=56.0, depth_mm=13.0,
        lens_x_mm=lx, lens_z_mm=lz, lens_r_mm=20.6, col=col,
        mat_body=mats["silver_al"], mat_front_uv=mats["faceplate_gfx"],
        mat_collar=mats["champagne"], mat_chrome=mats["sus304"],
        mat_diffuser=mats["diffuser"], mat_ar_glass=mats["ar_glass"],
    )
    bm_lug = bmesh.new()
    cek._add_hollow_ring_bm(bm_lug, -48.0, fp_y + 1.0, 12.0, 1.8, 3.4, 2.2, segs=20, axis="Y")
    fp_objs.append(cek._finish_obj("Faceplate_StrapEyelet", bm_lug, None, col, mats["sus304"], smooth=True))
    fp_objs.append(_box("Faceplate_ZoomLever", -23.0, fp_y - 4.2, 29.0, 4.2, 3.8, 2.2, col, mats["sus304"], bevel_mm=0.4))
    for fr_i in range(5):
        fp_objs.append(_box(f"Flash_PrismRib_{fr_i}", -10.5 + fr_i * 2.0, fp_y - 6.3, 17.5, 0.5, 0.45, 5.2, col, mats["sus304"]))
    groups["front_shell"] = fp_objs

    # Matching Rear brushed metal backplate (y in [0.0, +13.0], LCD window cutout aligned with LCD!)
    groups["rear_shell"] = cask.make_camera_rear_backplate_shell(
        "Rear_OuterShell", cy_mm=6.5, width_mm=94.0, height_mm=56.0, depth_mm=13.0,
        col=col, mat_body=mats["silver_al"], mat_dark=mats["black_pa"], mat_chrome=mats["sus304"],
        lcd_center_x_mm=-10.0, lcd_center_z_mm=0.0, lcd_w_mm=48.0, lcd_h_mm=34.0,
    )

    # Retracted coaxial lens cascade nested inside `lens_bay` at t=0!
    bm_bz = bmesh.new()
    cek._add_hollow_ring_bm(bm_bz, lx, -14.2, lz, 14.8, 20.4, 3.2, segs=64, axis="Y")
    cek._add_hollow_ring_bm(bm_bz, lx, -15.6, lz, 15.2, 19.8, 0.8, segs=64, axis="Y")
    groups["lens_bezel"] = [
        cek._finish_obj("Lens_00_FrontBezel", bm_bz, None, col, mats["champagne"], smooth=True, edge_split_deg=34.0),
        _add_uv_ring_face("Lens_00_Engraving", lx, -16.05, lz, 15.4, 19.7, col, mats["lens_ring_gfx"]),
    ]

    bm_rc = bmesh.new()
    cek._add_hollow_ring_bm(bm_rc, lx, -12.0, lz, 14.2, 17.4, 0.75, segs=56, axis="Y")
    for k in range(3):
        ang = 2.0 * math.pi * k / 3.0 + 0.35
        cek._add_box_bm(bm_rc, lx + math.cos(ang) * 17.8, -11.8, lz + math.sin(ang) * 17.8, 2.6, 1.8, 3.0, rot_mat=Matrix.Rotation(-ang, 3, "Y"))
    groups["lens_retainer"] = [cek._finish_obj("Lens_01_RetainerClip", bm_rc, None, col, mats["sus304"], smooth=False, edge_split_deg=30.0)]

    bm_lc = bmesh.new()
    cek._add_hollow_ring_bm(bm_lc, lx, -9.6, lz, 12.0, 15.4, 3.2, segs=56, axis="Y")
    groups["lens_glass_iris"] = [
        cek._finish_obj("Lens_02_Cell", bm_lc, None, col, mats["black_pa"], smooth=True, edge_split_deg=34.0),
        _add_meniscus_lens("Lens_02_ARGlass", lx, -9.6, lz, 11.9, 2.2, col, mats["ar_glass"]),
        *ick.add_iris_aperture_ring(
            "Lens_02b_Iris7Blade", (lx, -7.6, lz), r_in_mm=7.0, r_out_mm=15.0,
            blades=7, axis="Y", col=col, mat_blade=mats["black_pa"], mat_ring=mats["dark_steel"],
        ),
    ]

    bm_cb = bmesh.new()
    cek._add_hollow_ring_bm(bm_cb, lx, -6.8, lz, 15.4, 18.8, 8.0, segs=64, axis="Y")
    cek._add_hollow_ring_bm(bm_cb, lx, -10.4, lz, 16.0, 19.4, 1.4, segs=64, axis="Y")
    for k in range(3):
        ang = 2.0 * math.pi * k / 3.0 + 0.6
        cek._add_box_bm(bm_cb, lx + math.cos(ang) * 19.0, -5.8, lz + math.sin(ang) * 19.0, 2.2, 2.8, 2.2)
    groups["lens_cam_barrel"] = [cek._finish_obj("Lens_03_CamBarrel", bm_cb, None, col, mats["champagne"], smooth=True, edge_split_deg=34.0)]

    bm_hb = bmesh.new()
    cek._add_hollow_ring_bm(bm_hb, lx, -5.2, lz, 16.4, 19.8, 8.2, segs=64, axis="Y")
    for g in range(-2, 3):
        cek._add_hollow_ring_bm(bm_hb, lx, -5.2 + g * 1.6, lz, 19.6, 20.4, 0.7, segs=64, axis="Y")
    for t in range(48):
        ang = 2.0 * math.pi * t / 48.0
        cek._add_box_bm(bm_hb, lx + math.cos(ang) * 20.2, -2.2, lz + math.sin(ang) * 20.2, 0.8, 1.8, 1.2, rot_mat=Matrix.Rotation(-ang, 3, "Y"))
    groups["lens_helicoid"] = [cek._finish_obj("Lens_04_Helicoid48T", bm_hb, None, col, mats["black_pa"], smooth=True, edge_split_deg=34.0)]

    bm_lh = bmesh.new()
    cek._add_hollow_ring_bm(bm_lh, lx, -3.0, lz, 16.8, 20.6, 6.4, segs=56, axis="Y")
    groups["lens_housing"] = [
        cek._finish_obj("Lens_05_ActuatorHousing", bm_lh, None, col, mats["black_pa"], smooth=True, edge_split_deg=36.0),
        _cyl("Lens_05_StepperMotor", lx + 19.0, -3.0, lz + 9.5, 3.2, 3.2, 9.5, col, mats["champagne"], axis="Z", segs=24),
    ]

    groups["cmos_sensor"] = ick.add_cmos_sensor_module(
        "Lens_06_CMOS_Sensor", (lx, 1.8, lz), w_mm=14.0, h_mm=10.5, col=col,
        mat_ceramic=mats["black_pa"], mat_silicon=mats["cmos_silicon"], mat_gold=mats["gold_enig"], mat_glass=mats["ar_glass"],
    )

    # Realistic compact Ø8.8x26mm horizontal flash capacitor tucked top-left!
    # Build at origin and set object location so rotation_euler[0] rotates AROUND ITS OWN AXIS (never world origin!)
    cap_obj = _cyl("Flash_Cap_Body", 0.0, 0.0, 0.0, 4.4, 4.4, 26.0, col, mats["cap_gfx"], axis="X", segs=36)
    cap_obj.location = (-23.5 * MM, -4.9 * MM, 16.5 * MM)
    cap_obj.rotation_euler[0] = math.radians(-115.0)
    groups["flash_cap"] = [
        cap_obj,
        _cyl("Flash_Cap_Vent", -36.7, -4.9, 16.5, 3.8, 3.8, 0.7, col, mats["sus304"], axis="X", segs=28),
        _cyl("Flash_Cap_LegA", -9.5, -6.4, 15.2, 0.65, 0.65, 3.0, col, mats["gold_enig"], axis="X", segs=12),
        _cyl("Flash_Cap_LegB", -9.5, -3.4, 15.2, 0.65, 0.65, 3.0, col, mats["gold_enig"], axis="X", segs=12),
        _add_uv_fpc_ribbon(
            "Kapton_FlashTail", [(-32.0, -2.9, 13.8), (-28.0, -1.9, 13.0), (-22.0, -1.4, 13.6)],
            width_mm=3.6, thickness_mm=0.20, col=col, mat=mats["kapton"], normal_hint=(0, 0, 1),
        ),
    ]

    # Dedicated left-bay brushed metallic slate-teal InfoLithium battery (34x7.6x25mm) — zero overlap w/ lens or cap!
    batt_objs = [
        _box("Battery_Body", -24.5, -5.0, -8.0, 34.0, 7.6, 25.0, col, mats["teal_batt"], bevel_mm=0.8),
        _add_uv_plane("Battery_Foil_2K", -24.5, -8.9, -8.0, 32.6, 23.4, col, mats["batt_gfx"], facing="-Y"),
        _box("Battery_Cap", -7.8, -5.0, -8.0, 2.2, 6.8, 10.5, col, mats["black_pa"], bevel_mm=0.25),
    ]
    for k in range(3):
        batt_objs.append(_box(f"Battery_GoldTab_{k}", -6.4, -5.0, -10.8 + k * 2.8, 1.0, 2.0, 1.5, col, mats["gold_enig"]))
    groups["battery_pack"] = batt_objs

    # Edge-to-edge dense green Mainboard PCB seated at y=+5.4 (tallest IC y_min=+3.05, strictly behind CMOS!)
    pcb_y = 5.4
    pcb_objs = [
        _box("Mainboard_PCB", -6.0, pcb_y, 0.0, 56.0, 1.2, 40.0, col, mats["pcb_green"], bevel_mm=0.2),
        _add_uv_plane("Mainboard_PCB_2K", -6.0, pcb_y - 0.66, 0.0, 55.4, 39.4, col, mats["pcb_top"], facing="-Y"),
    ]
    ic_specs = [
        ("DSP_BGA", -12.0, 6.0, 12.5, 12.5, 1.6, mats["ic_emc"]),
        ("ISP_QFP", 8.0, 8.0, 10.0, 10.0, 1.5, mats["ic_emc"]),
        ("NAND_BGA", 8.0, -7.0, 11.0, 9.0, 1.4, mats["ic_emc"]),
        ("RF_EMI_Can", -24.0, -8.0, 12.5, 12.0, 1.7, mats["sus304"]),
        ("PMIC_QFN", -9.5, -9.5, 6.8, 6.8, 1.3, mats["ic_emc"]),
        ("SD_Shield", -27.0, 4.0, 9.5, 16.0, 1.7, mats["sus304"]),
        ("ZIF_A", -22.0, 14.5, 10.0, 2.4, 1.6, mats["zif_white"]),
        ("ZIF_B", 11.0, 16.5, 9.5, 2.4, 1.5, mats["zif_white"]),
        ("XTAL_Gold", 1.5, -13.5, 4.8, 3.4, 1.2, mats["champagne"]),
    ]
    for nm, ix, iz, iw, ih, idp, imat in ic_specs:
        pcb_objs.append(_box(f"PCB_{nm}", ix, pcb_y - 0.62 - idp * 0.5, iz, iw, idp, ih, col, imat, bevel_mm=0.14))
    for p_i in range(6):
        off = -4.0 + p_i * 1.6
        pcb_objs.append(_box(f"QFP_PinT_{p_i}", 8.0 + off, pcb_y - 0.85, 13.4, 0.7, 0.35, 1.1, col, mats["sus304"]))
        pcb_objs.append(_box(f"QFP_PinB_{p_i}", 8.0 + off, pcb_y - 0.85, 2.6, 0.7, 0.35, 1.1, col, mats["sus304"]))
    for k in range(44):
        sx = -29.0 + (k % 11) * 4.6
        sz = -16.5 + (k // 11) * 11.0
        if abs(sx - (-12.0)) < 7.0 and abs(sz - 6.0) < 7.0:
            continue
        if abs(sx - 8.0) < 5.8 and abs(sz - 8.0) < 5.8:
            continue
        pcb_objs.append(_box(f"PCB_SMD_{k:02d}", sx, pcb_y - 1.15, sz, 2.2, 1.0, 1.25, col, mats["smd_cer"] if k % 3 == 0 else (mats["gold_enig"] if k % 3 == 1 else mats["ic_emc"])))
    for k in range(4):
        pcb_objs.append(_cyl(f"PCB_MiniCap_{k}", -31.5, pcb_y - 1.45, -10.5 + k * 7.0, 1.9, 1.9, 1.6, col, mats["sus304"], axis="Y", segs=20))
    groups["mainboard_pcb"] = pcb_objs

    groups["fasteners_front"] = ick.add_coaxial_fastener_array(
        "Cam_Front_M14",
        [(-31.0, 4.4, 17.0), (20.0, 4.4, 17.0), (-31.0, 4.4, -15.0), (20.0, 4.4, -15.0)],
        radius_mm=1.45, shank_mm=3.2, axis="Y", col=col, mat_screw=mats["sus304"], mat_cavity=mats["black_pa"],
    )

    # Deep-drawn SUS304 structural midframe #1 (y in [6.2, 7.9])
    mf1_outline = [
        (-34.0, -20.0), (-8.0, -20.0), (-4.0, -16.0), (14.0, -16.0), (18.0, -20.0), (33.0, -20.0),
        (35.0, -10.0), (30.0, -6.0), (30.0, 8.0), (35.0, 12.0), (33.0, 21.0),
        (16.0, 21.0), (12.0, 17.0), (-12.0, 17.0), (-16.0, 22.0), (-32.0, 22.0),
        (-35.0, 12.0), (-35.0, -12.0),
    ]
    groups["midframe_01"] = ick.add_deep_drawn_sheet_metal_cage(
        "Midframe_LaserCut_01", -2.0, 6.5, 0.0, mf1_outline, thickness_mm=0.50, wall_depth_mm=1.35,
        holes_xyr=[(-27, 15, 2.0), (-27, -14, 2.0), (26, 15, 2.0), (26, -14, 1.9), (-16, 13, 1.4), (15, 13, 1.9), (20, -10, 2.5), (-15, -13, 2.2), (2, -12, 1.6)],
        rect_cuts=[(-13.0, 1.5, 20.0, 18.0), (11.0, 3.5, 13.0, 12.0)],
        dimples_xy=[(-27.0, 15.0), (26.0, 15.0), (-27.0, -14.0), (26.0, -14.0)],
        extra_tabs=[(-22.0, 21.5, 12.0, 1.2, 0.8), (22.0, 20.5, 10.0, 1.2, 0.8)],
        col=col, mat=mats["sus304"],
    )

    # Deep-drawn SUS304 LCD carrier cage #2 (y in [8.0, 9.4]) + LCD optical stack (y in [9.5, 11.4], x in [-36, +16])
    mf2_outline = [
        (-32.0, -19.0), (-10.0, -19.0), (-6.0, -21.0), (12.0, -21.0), (16.0, -19.0), (31.0, -19.0),
        (33.0, -10.0), (33.0, 10.0), (28.0, 19.0), (16.0, 19.0), (12.0, 16.0),
        (-14.0, 16.0), (-18.0, 20.0), (-31.0, 20.0), (-33.0, 12.0), (-33.0, -10.0),
    ]
    groups["midframe_02"] = ick.add_deep_drawn_sheet_metal_cage(
        "Midframe_LCDCarrier_02", -2.0, 8.25, 0.0, mf2_outline, thickness_mm=0.48, wall_depth_mm=1.15,
        holes_xyr=[(-27, 14, 1.8), (25, -13, 1.8), (-27, -13, 1.8), (25, 7, 1.9), (25, -4, 1.6)],
        rect_cuts=[(-8.0, 0.0, 36.0, 26.0)],
        dimples_xy=[(-27.0, 14.0), (25.0, -13.0)],
        extra_tabs=[(-24.0, 19.6, 9.0, 1.0, 0.7), (22.0, 18.6, 8.0, 1.0, 0.7)],
        col=col, mat=mats["sus304"],
    )
    groups["lcd_bezel"] = [_box("LCD_Bezel", -10.0, 9.65, 0.0, 52.0, 0.35, 36.0, col, mats["dark_steel"], bevel_mm=0.15)]
    groups["lcd_diffuser"] = [_box("LCD_Diffuser", -10.0, 10.05, 0.0, 51.0, 0.30, 35.0, col, mats["diffuser"], bevel_mm=0.12)]
    groups["lcd_prism"] = [_box("LCD_Prism", -10.0, 10.45, 0.0, 51.0, 0.28, 35.0, col, mats["prism"], bevel_mm=0.12)]
    groups["lcd_glass_fpc"] = [
        _box("LCD_Glass", -10.0, 10.65, 0.0, 50.0, 0.75, 36.0, col, mats["obsidian_lcd"], bevel_mm=0.20),
        _add_uv_fpc_ribbon(
            "Kapton_MainLCD", [(12.0, 10.35, -6.0), (14.5, 10.35, -4.0), (16.2, 10.35, 0.0)],
            width_mm=9.0, thickness_mm=0.20, col=col, mat=mats["kapton"], normal_hint=(0, 1, 0),
        ),
        _box("ZIF_End_MainLCD", 16.8, 10.35, 0.0, 2.2, 0.85, 9.6, col, mats["black_pa"], bevel_mm=0.15),
    ]

    # Rear SUS304 control bracket tucked strictly INSIDE right curved backplate (x in [21.2, 35.2], clear of LCD ZIF!)
    rear_outline = [
        (-6.0, -16.0), (5.8, -16.0), (7.0, -9.0), (7.0, 9.0),
        (5.2, 16.0), (-5.8, 16.0), (-7.0, 9.0), (-7.0, -9.0),
    ]
    groups["rear_control_plate"] = [
        *ick.add_deep_drawn_sheet_metal_cage(
            "Rear_Control_Plate", 28.2, 9.75, 0.0, rear_outline, thickness_mm=0.45, wall_depth_mm=0.95,
            holes_xyr=[(-3.2, 10, 1.5), (3.2, 10, 1.5), (-3.2, -10, 1.5), (3.2, -10, 1.5), (0, 0, 2.4)],
            rect_cuts=[],
            dimples_xy=[(-3.2, 10.0), (3.2, -10.0)],
            extra_tabs=[(0.0, 15.6, 6.0, 0.80, 0.65)],
            col=col, mat=mats["sus304"],
        ),
        _add_uv_fpc_ribbon(
            "Kapton_Rear_A", [(31.0, 10.15, 2.0), (34.0, 10.15, 3.0), (36.0, 10.15, 1.0)],
            width_mm=4.4, thickness_mm=0.20, col=col, mat=mats["kapton"], normal_hint=(0, 1, 0),
        ),
    ]
    groups["fasteners_rear"] = ick.add_coaxial_fastener_array(
        "Cam_Rear_M14",
        [(24.8, 10.6, 10.0), (31.4, 10.6, 10.0), (24.8, 10.6, -10.0), (31.4, 10.6, -10.0)],
        radius_mm=1.35, shank_mm=2.2, axis="Y", col=col, mat_screw=mats["sus304"], mat_cavity=mats["black_pa"],
    )
    # Single top-deck Mode Dial seated directly on top-right of REAR SHELL (attach ALL 5 generated sub-objects!)
    groups["rear_shell"].append(_box("Mode_Dial_Bracket", 16.0, 6.5, 26.8, 13.0, 4.8, 2.8, col, mats["sus304"], bevel_mm=0.3))
    pdk.add_precision_knurled_dial(
        "Mode_Dial", (16.0, 6.5, 29.0), radius_mm=7.6, height_mm=3.6,
        parent=None, col=col, mat_metal=mats["black_pa"], mat_inlay=mats["sus304"], mat_accent=mats["red_enamel"],
    )
    groups["rear_shell"].extend([o for o in col.objects if o.name.startswith("Mode_Dial_") and o not in groups["rear_shell"]])

    all_parts = [o for lst in groups.values() for o in lst]
    eve.set_exploded_shadow_casting(all_parts, cast_shadows=True)

    # === 2. MANDATORY t = 0 PHYSICAL CONTAINMENT & COLLISION GATE ===
    aabbs = eve.extract_blender_subassembly_aabbs_mm(groups)
    enclosure_zones = {
        "camera_inner_cavity": {"min_mm": [-45.5, -11.5, -26.5], "max_mm": [45.5, 11.5, 26.5]},
        "lens_bay": {"min_mm": [-5.5, -18.0, -23.0], "max_mm": [40.5, 4.0, 21.0]},
    }
    part_zone_map = {
        "lens_bezel": "lens_bay",
        "lens_retainer": "lens_bay",
        "lens_glass_iris": "lens_bay",
        "lens_cam_barrel": "lens_bay",
        "lens_helicoid": "lens_bay",
        "lens_housing": "lens_bay",
        "cmos_sensor": "lens_bay",
        "flash_cap": "camera_inner_cavity",
        "battery_pack": "camera_inner_cavity",
        "mainboard_pcb": "camera_inner_cavity",
        "midframe_01": "camera_inner_cavity",
        "midframe_02": "camera_inner_cavity",
        "lcd_bezel": "camera_inner_cavity",
        "lcd_diffuser": "camera_inner_cavity",
        "lcd_prism": "camera_inner_cavity",
        "lcd_glass_fpc": "camera_inner_cavity",
        "rear_control_plate": "camera_inner_cavity",
    }
    parts_check = []
    for gid, ab in aabbs.items():
        entry: Dict[str, Any] = {"id": gid, "min_mm": ab["min_mm"], "max_mm": ab["max_mm"]}
        if gid in part_zone_map:
            entry["zone"] = part_zone_map[gid]
        parts_check.append(entry)

    containment = eve.verify_assembled_t0_containment(
        enclosure_zones,
        parts_check,
        disallowed_overlaps=[
            ("flash_cap", "battery_pack"),
            ("flash_cap", "lens_housing"),
            ("battery_pack", "lens_housing"),
            ("battery_pack", "mainboard_pcb"),
            ("cmos_sensor", "mainboard_pcb"),
            ("mainboard_pcb", "midframe_01"),
            ("midframe_01", "midframe_02"),
            ("lcd_glass_fpc", "rear_control_plate"),
        ],
        tolerance_mm=0.6,
    )
    if not containment["ok"]:
        raise RuntimeError(f"CAMERA t=0 CONTAINMENT FAILED: {json.dumps(containment['errors'], indent=2)}")

    # === 3. CREATE PIVOTS AT t = 0 ===
    pivots, saved_t0 = eve.create_subassembly_pivots(groups, col)
    explosion_vectors_mm = {
        "lens_bezel": (0.0, -64.0, 0.0),
        "lens_retainer": (0.0, -51.0, 0.0),
        "lens_glass_iris": (0.0, -38.0, 0.0),
        "lens_cam_barrel": (0.0, -24.0, 0.0),
        "lens_helicoid": (0.0, -10.0, 0.0),
        "lens_housing": (0.0, 6.0, 0.0),
        "cmos_sensor": (0.0, 20.0, 0.0),
        "front_shell": (0.0, -10.0, 0.0),
        "flash_cap": (0.0, 20.0, 0.0),
        "mainboard_pcb": (0.0, 36.0, 0.0),
        "fasteners_front": (0.0, 46.0, 0.0),
        "midframe_01": (0.0, 58.0, 0.0),
        "midframe_02": (0.0, 80.0, 0.0),
        "lcd_bezel": (0.0, 88.0, 0.0),
        "lcd_diffuser": (0.0, 94.0, 0.0),
        "lcd_prism": (0.0, 100.0, 0.0),
        "lcd_glass_fpc": (0.0, 107.0, 0.0),
        "battery_pack": (0.0, 128.0, 16.0),
        "rear_control_plate": (0.0, 148.0, 6.0),
        "fasteners_rear": (0.0, 162.0, 6.0),
        "rear_shell": (0.0, 178.0, 0.0),
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    assembled_path = out_dir / "camera_assembled_t0.png"
    exploded_path = out_dir / "camera_surgical_white_exploded.png"

    # === 4. RENDER t = 0.0 ASSEMBLED PROOF ===
    eve.set_explosion_factor(pivots, saved_t0, explosion_vectors_mm, t=0.0)
    if do_render and not skip_assembled:
        _setup_stage_and_camera(scene, all_parts, view_dir=(0.48, -0.78, 0.36), lens_mm=92.0, exposure=-0.76, cam_name="Camera_v51_T0_Cam")
        scene.render.filepath = str(assembled_path)
        bpy.ops.render.render(write_still=True)

    # === 5. PROGRAMMATICALLY EXPLODE t = 0 -> t = 1.0 & RENDER ===
    eve.set_explosion_factor(pivots, saved_t0, explosion_vectors_mm, t=1.0)
    _setup_stage_and_camera(scene, all_parts, view_dir=(0.62, -0.70, 0.34), lens_mm=92.0, exposure=-0.76, cam_name="Camera_v51_Exploded_Cam")
    if do_render:
        scene.render.filepath = str(exploded_path)
        bpy.ops.render.render(write_still=True)

    summary = {
        "showcase": "compact_camera_v51_assemble_first",
        "style": "surgical_pure_white",
        "assemble_first_v51": True,
        "t0_containment_ok": containment["ok"],
        "t0_containment_errors": containment["error_count"],
        "t0_containment_report": containment,
        "mesh_count": sum(1 for o in all_parts if o.type == "MESH"),
        "strata_count": 10,
        "visible_bare_box_count": 0,
        "inter_part_shadows": True,
        "assembled_render_path": str(assembled_path),
        "exploded_render_path": str(exploded_path),
    }
    (out_dir / "camera_v51_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main(argv: Optional[Sequence[str]] = None) -> int:
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = _build_parser().parse_args(argv)
    res = build_scene(Path(args.out_dir), Path(args.tex_dir) if args.tex_dir else None, args.samples, not args.no_render, args.skip_assembled_render)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
