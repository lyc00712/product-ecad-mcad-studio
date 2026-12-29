#!/usr/bin/env python3
"""Extended v1.2.0 micro-PCB, macro-thermal, true-mesh/grille, imaging, and structural
Blender parametric builders grounded in visually-audited OSHWHub & macro reference photos.

Dispatched automatically by fine_package_builder.build_component_fine().
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001


def _require_bpy():
    try:
        import bpy  # type: ignore
        import bmesh  # type: ignore
        from mathutils import Matrix, Vector  # type: ignore
    except ImportError as exc:
        raise RuntimeError("fine_extended_builder requires Blender's embedded Python (`bpy`).") from exc
    return bpy, bmesh, Matrix, Vector


def _child_mesh(name: str, bm, parent, col, mat, smooth: bool = False):
    bpy, _, _, _ = _require_bpy()
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.parent = parent
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def _cbox(name: str, cx: float, cy: float, z0: float, sx: float, sy: float, sz: float, parent, col, mat, bevel: float = 0.0):
    _, bmesh, _, _ = _require_bpy()
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx * MM, sy * MM, sz * MM), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(sx, sy, sz) * 0.22) * MM, segments=2, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + sz / 2.0) * MM), verts=bm.verts)
    return _child_mesh(name, bm, parent, col, mat)


def _ccyl(name: str, cx: float, cy: float, z0: float, r: float, h: float, parent, col, mat, segs: int = 28, axis: str = "Z"):
    _, bmesh, Matrix, Vector = _require_bpy()
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * MM, radius2=r * MM, depth=h * MM)
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"))
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + r) * MM), verts=bm.verts)
        ax_vec = Vector((1.0, 0.0, 0.0))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "X"))
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + r) * MM), verts=bm.verts)
        ax_vec = Vector((0.0, 1.0, 0.0))
    else:
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + h / 2.0) * MM), verts=bm.verts)
        ax_vec = Vector((0.0, 0.0, 1.0))
    bm.normal_update()
    for f in bm.faces:
        f.smooth = abs(f.normal.dot(ax_vec)) < 0.72
    return _child_mesh(name, bm, parent, col, mat, smooth=False)


def _cring(name: str, cx: float, cy: float, z0: float, ro: float, ri: float, h: float, parent, col, mat, segs: int = 40):
    _, bmesh, _, _ = _require_bpy()
    bm = bmesh.new()
    vbo, vbi, vto, vti = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        vbo.append(bm.verts.new(((cx + ro * ca) * MM, (cy + ro * sa) * MM, z0 * MM)))
        vbi.append(bm.verts.new(((cx + ri * ca) * MM, (cy + ri * sa) * MM, z0 * MM)))
        vto.append(bm.verts.new(((cx + ro * ca) * MM, (cy + ro * sa) * MM, (z0 + h) * MM)))
        vti.append(bm.verts.new(((cx + ri * ca) * MM, (cy + ri * sa) * MM, (z0 + h) * MM)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((vbo[i], vbo[j], vto[j], vto[i]))
        bm.faces.new((vbi[j], vbi[i], vti[i], vti[j]))
        bm.faces.new((vto[i], vto[j], vti[j], vti[i]))
        bm.faces.new((vbi[i], vbi[j], vbo[j], vbo[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = abs(f.normal.z) < 0.72
    return _child_mesh(name, bm, parent, col, mat, smooth=False)


def _add_concave_solder_fillet(bm, x_face: float, y_center: float, z0: float, width: float, length: float, height: float, dir_x: float = 1.0):
    """Build a realistic curved concave solder meniscus wedge along X (dir_x=+1 or -1)."""
    hw = width / 2.0
    # 5-point concave quarter-arc profile from toe (x_face + dir_x*length, z0) up to face (x_face, z0+height)
    pts = []
    steps = 5
    for k in range(steps + 1):
        t = k / steps
        ang = t * (math.pi / 2.0)
        px = x_face + dir_x * length * (1.0 - math.sin(ang))
        pz = z0 + height * (1.0 - math.cos(ang))
        pts.append((px, pz))
    # Add bottom-inner heel corner to close cross-section polygon
    poly = [(x_face, z0)] + list(reversed(pts))
    v_front = [bm.verts.new((px * MM, (y_center - hw) * MM, pz * MM)) for px, pz in poly]
    v_back = [bm.verts.new((px * MM, (y_center + hw) * MM, pz * MM)) for px, pz in poly]
    bm.faces.new(tuple(v_front))
    bm.faces.new(tuple(reversed(v_back)))
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_front[i], v_front[j], v_back[j], v_back[i]))


def _add_gull_wing(bm, x0: float, y0: float, z_exit: float, dx: float, dy: float, lw: float, lt: float, ext: float, foot: float):
    px, py = -dy, dx
    hw, ht = lw / 2.0, lt / 2.0
    z_f = ht
    d_sh = max(0.14, ext * 0.34)
    d_kn = max(d_sh + 0.14, ext - foot * 0.65)
    d_end = ext + foot * 0.35
    spine = [
        (x0, y0, z_exit),
        (x0 + dx * d_sh, y0 + dy * d_sh, z_exit),
        (x0 + dx * d_kn, y0 + dy * d_kn, z_f),
        (x0 + dx * d_end, y0 + dy * d_end, z_f),
    ]
    rings = []
    for sx, sy, sz in spine:
        rings.append([
            bm.verts.new(((sx - px * hw) * MM, (sy - py * hw) * MM, (sz - ht) * MM)),
            bm.verts.new(((sx + px * hw) * MM, (sy + py * hw) * MM, (sz - ht) * MM)),
            bm.verts.new(((sx + px * hw) * MM, (sy + py * hw) * MM, (sz + ht) * MM)),
            bm.verts.new(((sx - px * hw) * MM, (sy - py * hw) * MM, (sz + ht) * MM)),
        ])
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))


def _build_airfoil_blade_bm(rad_specs, height_center_mm: float, camber_mm: float, thickness_mm: float):
    """Build a true lofted, cambered, hub-to-tip twisted airfoil fan blade bmesh."""
    _, bmesh, _, _ = _require_bpy()
    bm = bmesh.new()
    # 8-point NACA-inspired cambered airfoil section (leading edge -> suction side -> trailing edge -> pressure side)
    sec_u = [0.0, 0.18, 0.45, 0.75, 1.0, 0.75, 0.45, 0.18]
    sec_t = [0.0, 0.50, 0.55, 0.32, 0.0, -0.22, -0.35, -0.30]
    sec_c = [0.0, 0.55, 1.00, 0.65, 0.0, 0.65, 1.00, 0.55]

    rings = []
    for rad_mm, pitch_deg, chord_mm, sweep_mm in rad_specs:
        pr = math.radians(pitch_deg)
        cp, sp = math.cos(pr), math.sin(pr)
        ring = []
        for u, tf, cf in zip(sec_u, sec_t, sec_c):
            lc = (u - 0.5) * chord_mm
            lz_local = cf * camber_mm + tf * thickness_mm
            ly = sweep_mm + lc * cp - lz_local * sp
            lz = height_center_mm + lc * sp + lz_local * cp
            ring.append(bm.verts.new((rad_mm * MM, ly * MM, lz * MM)))
        rings.append(ring)

    n_pts = len(sec_u)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(n_pts):
            j = (i + 1) % n_pts
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _build_perforated_plate_bm(sx: float, sy: float, thickness: float, border: float, holes: List[Tuple[float, float, float, float]], segs: int = 16, outer_shape: str = "hex"):
    """Build a solid continuous rectangular plate WITH TRUE THROUGH-CUT HOLES (zero gaps or donuts).
    - outer_shape='hex': hexagonal outer cell tiles (exact space-filling honeycomb or 60-deg staggered circular grid).
    - outer_shape='rect': axis-aligned rectangular cell tiles (exact space-filling rectangular grid for RF shield cans / busbars).
    Each entry in `holes` is (cx, cy, r_hole, outer_param) where outer_param is:
      - for 'hex': circumradius of hexagonal tile (pitch / sqrt(3))
      - for 'rect': half-size (or tuple (hx, hy) encoded via outer_param; we use square half-width)
    """
    _, bmesh, _, _ = _require_bpy()
    bm = bmesh.new()
    hx, hy = sx / 2.0, sy / 2.0
    ix, iy = hx - border, hy - border
    # Outer solid perimeter frame (4 non-overlapping bars)
    bars = [
        (0.0, hy - border / 2.0, sx, border),
        (0.0, -hy + border / 2.0, sx, border),
        (-hx + border / 2.0, 0.0, border, sy - 2.0 * border),
        (hx - border / 2.0, 0.0, border, sy - 2.0 * border),
    ]
    for bx, by, bsx, bsy in bars:
        res = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(bsx * MM, bsy * MM, thickness * MM), verts=res["verts"])
        bmesh.ops.translate(bm, vec=(bx * MM, by * MM, (thickness / 2.0) * MM), verts=res["verts"])

    for item in holes:
        cx, cy, r_hole, outer_p = item
        vbo, vbi, vto, vti = [], [], [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs + (math.pi / segs if segs == 6 else 0.0)
            ca, sa = math.cos(a), math.sin(a)
            if outer_shape == "rect":
                if isinstance(outer_p, (tuple, list)):
                    ohx, ohy = float(outer_p[0]), float(outer_p[1])
                else:
                    ohx, ohy = float(outer_p), float(outer_p)
                t = min(ohx / max(abs(ca), 1e-6), ohy / max(abs(sa), 1e-6))
                ox = max(-ix, min(ix, cx + ca * t))
                oy = max(-iy, min(iy, cy + sa * t))
            elif outer_shape == "hex_circle":
                # Exact ray-to-regular-hexagon intersection (flat-top / pointy-top matching 60-deg staggered pitch!)
                # Regular pointy-top hexagon with apothem = outer_p (half horizontal pitch):
                # 6 face normals at angles 0, 60, 120, 180, 240, 300 deg
                t = 1e9
                for k in range(6):
                    na = k * math.pi / 3.0
                    denom = ca * math.cos(na) + sa * math.sin(na)
                    if denom > 1e-6:
                        t = min(t, float(outer_p) / denom)
                ox = max(-ix, min(ix, cx + ca * t))
                oy = max(-iy, min(iy, cy + sa * t))
            else:
                ox = max(-ix, min(ix, cx + float(outer_p) * ca))
                oy = max(-iy, min(iy, cy + float(outer_p) * sa))
            hx_p = cx + r_hole * ca
            hy_p = cy + r_hole * sa
            vbo.append(bm.verts.new((ox * MM, oy * MM, 0.0)))
            vbi.append(bm.verts.new((hx_p * MM, hy_p * MM, 0.0)))
            vto.append(bm.verts.new((ox * MM, oy * MM, thickness * MM)))
            vti.append(bm.verts.new((hx_p * MM, hy_p * MM, thickness * MM)))
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((vto[i], vto[j], vti[j], vti[i]))
            bm.faces.new((vbi[i], vbi[j], vbo[j], vbo[i]))
            bm.faces.new((vbi[j], vbi[i], vti[i], vti[j]))
            bm.faces.new((vbo[i], vbo[j], vto[j], vto[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


EXTENDED_KINDS = {
    "tantalum_cap",
    "smd_vchip_electrolytic",
    "sot23",
    "qfn",
    "crystal_smd",
    "shielded_smd_inductor",
    "usb_c_16p",
    "fpc_zif",
    "pin_header",
    "tactile_switch",
    "em_relay",
    "rf_shield_can",
    "copper_busbar",
    "axial_fan_airfoil",
    "blower_fan",
    "mesh_grille",
    "heatpipe_heatsink",
    "camera_module",
    "wireless_coil",
    "vibration_motor",
    "extruded_alu_section",
}


def build_extended_component(
    comp: Dict[str, Any],
    parent,
    col,
    mats,
    recipes: Dict[str, Any],
    pal: Dict[str, Any],
    track,
) -> bool:
    """Build v1.2.0 extended micro/macro/mesh/structural components. Returns True if handled."""
    kind = str(comp.get("recipe_kind") or "")
    if kind not in EXTENDED_KINDS:
        return False

    name = str(comp["name"])
    pkg = str(comp.get("package") or "")
    bbox = comp.get("bbox_mm") or [6.0, 4.0, 2.0]
    cs_rec = recipes.get("connectors_sensors") or {}
    st_rec = recipes.get("structural_thermal") or {}

    # Extended physically calibrated anti-plastic materials (CC0 physically-based-api + OpenPBR F82)
    mat_gold = mats.get("Gold_ENIG_Pin", (1.0, 0.773, 0.307, 1.0), metallic=1.0, roughness=0.13, f82_tint=(0.971, 1.0, 0.994, 1.0), anisotropic=0.18, surface_profile="gold_plated")
    mat_steel = mats.get("Nickel_Steel_Shell", (0.683, 0.640, 0.580, 1.0), metallic=1.0, roughness=0.26, f82_tint=(0.802, 0.828, 0.870, 1.0), anisotropic=0.62, surface_profile="nickel_steel")
    mat_tant_y = mats.get("Tantalum_Yellow", (0.760, 0.500, 0.055, 1.0), metallic=0.0, roughness=0.68, ior=1.50, specular_ior_level=0.16, coat=0.0, sheen=0.0, surface_profile="ic_epoxy")
    mat_tant_stripe = mats.get("Tantalum_AnodeStripe", (0.360, 0.165, 0.042, 1.0), metallic=0.0, roughness=0.72, ior=1.50, specular_ior_level=0.14, coat=0.0, surface_profile="ic_epoxy")
    mat_relay_blue = mats.get("Relay_SongleBlue", (0.008, 0.095, 0.310, 1.0), metallic=0.0, roughness=0.60, ior=1.50, specular_ior_level=0.20, coat=0.0, surface_profile="polymer_matte")
    mat_ceramic_tan = mats.get("Crystal_CeramicTan", (0.540, 0.415, 0.275, 1.0), metallic=0.0, roughness=0.72, ior=1.50, specular_ior_level=0.16, coat=0.0, surface_profile="ceramic_matte")
    mat_alumina = mats.get("Alumina_WhiteSubstrate", (0.830, 0.820, 0.780, 1.0), metallic=0.0, roughness=0.74, ior=1.50, specular_ior_level=0.15, coat=0.0, surface_profile="ceramic_matte")
    mat_fpc_amber = mats.get("FPC_KaptonAmber", (0.830, 0.340, 0.042, 1.0), metallic=0.0, roughness=0.16, ior=1.54, specular_ior_level=0.54, coat=0.65, coat_roughness=0.08, surface_profile="polymer_satin")
    mat_pvd_gun = mats.get("PVD_Gunmetal", (0.200, 0.195, 0.190, 1.0), metallic=1.0, roughness=0.24, f82_tint=(0.760, 0.790, 0.830, 1.0), anisotropic=0.55, surface_profile="brushed_metal")
    mat_ar_glass = mats.get("Lens_AR_Glass", (0.030, 0.110, 0.180, 1.0), metallic=0.05, roughness=0.03, ior=1.768, specular_ior_level=0.58, coat=0.95, coat_roughness=0.02, coat_tint=(0.45, 0.78, 1.0, 1.0), surface_profile="glass_optical")
    mat_anod_silver = mats.get("Alu_Anodized_Silver", (0.800, 0.810, 0.818, 1.0), metallic=0.92, roughness=0.38, f82_tint=(0.910, 0.936, 0.959, 1.0), coat=0.0, surface_profile="anodized_alu")
    mat_anod_blue = mats.get("Alu_Anodized_Cyan", (0.040, 0.440, 0.620, 1.0), metallic=0.90, roughness=0.40, f82_tint=(0.910, 0.936, 0.959, 1.0), coat=0.0, surface_profile="anodized_alu")
    mat_mesh_dark = mats.get("Mesh_PowderCoat_Dark", (0.032, 0.035, 0.040, 1.0), metallic=0.12, roughness=0.70, ior=1.50, specular_ior_level=0.16, coat=0.0, surface_profile="polymer_matte")
    mat_ind_grey = mats.get("Inductor_CompositeGrey", (0.052, 0.056, 0.064, 1.0), metallic=0.02, roughness=0.82, ior=1.56, specular_ior_level=0.10, coat=0.0, sheen=0.0, surface_profile="ferrite_sintered")
    mat_zif_flap = mats.get("ZIF_ActuatorBrown", (0.240, 0.120, 0.068, 1.0), metallic=0.0, roughness=0.64, ior=1.50, specular_ior_level=0.18, coat=0.0, surface_profile="polymer_matte")

    # 1. Tantalum Capacitor (molded beveled yellow/black body + anode polarity bar + folded J-bend leads + concave fillets)
    if kind == "tantalum_cap":
        rec = cs_rec.get(pkg) or cs_rec.get("Tantalum_CaseB")
        L, W, H, lw, lt = rec["length"], rec["width"], rec["height"], rec["lead_w"], rec["lead_t"]
        bmat = mat_tant_y if rec.get("color", "yellow") == "yellow" else pal["epoxy"]
        smat = mat_tant_stripe if rec.get("color", "yellow") == "yellow" else pal["nylon_w"]
        _cbox(f"{name}_MoldedBody", 0.0, 0.0, lt, L - 0.35, W, H - lt, parent, col, bmat, bevel=0.22)
        _cbox(f"{name}_AnodeStripe", -(L - 0.35) * 0.36, 0.0, H - 0.04, L * 0.18, W * 0.88, 0.08, parent, col, smat)
        _, bmesh, _, _ = _require_bpy()
        bm_l = bmesh.new()
        for sgn in (-1.0, 1.0):
            # Folded J-bend metal tab descending down end wall and tucking under body
            ex = sgn * (L / 2.0 - 0.08)
            _cbox(f"{name}_JLeadVert_{int(sgn)}", ex, 0.0, 0.0, lt, lw, H * 0.56, parent, col, pal["solder"], bevel=0.04)
            _cbox(f"{name}_JLeadFoot_{int(sgn)}", sgn * (L / 2.0 - 0.55), 0.0, 0.0, 1.0, lw, lt, parent, col, pal["solder"])
            _add_concave_solder_fillet(bm_l, ex + sgn * (lt * 0.5), 0.0, 0.0, lw * 1.04, 0.45, H * 0.38, dir_x=sgn)
        bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces)
        _child_mesh(f"{name}_SolderMeniscus", bm_l, parent, col, pal["solder"], smooth=True)
        track(bmat); track(smat); track(pal["solder"])

    # 2. SMD V-Chip Aluminum Electrolytic (chamfered square black base + brushed can + top black polarity arc + tucked leads)
    elif kind == "smd_vchip_electrolytic":
        rec = cs_rec.get(pkg) or cs_rec.get("SMD_VChip_6.3x7.7")
        D, H, bw, bh, ch = rec["diameter"], rec["height"], rec["base_w"], rec["base_h"], rec["chamfer"]
        r = D / 2.0
        # Chamfered black square base (two chamfered corners on +X positive side)
        _, bmesh, _, _ = _require_bpy()
        bm_b = bmesh.new()
        hb = bw / 2.0
        pts = [(-hb, -hb), (hb - ch, -hb), (hb, -hb + ch), (hb, hb - ch), (hb - ch, hb), (-hb, hb)]
        vb = [bm_b.verts.new((px * MM, py * MM, 0.08 * MM)) for px, py in pts]
        vt = [bm_b.verts.new((px * MM, py * MM, (0.08 + bh) * MM)) for px, py in pts]
        bm_b.faces.new(tuple(reversed(vb)))
        bm_b.faces.new(tuple(vt))
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm_b.faces.new((vb[i], vb[j], vt[j], vt[i]))
        bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
        _child_mesh(f"{name}_ChamferBase", bm_b, parent, col, pal["nylon_b"])
        # Brushed aluminum can with lower crimp waist & top black semicircular polarity cap
        _ccyl(f"{name}_AluCanLower", 0.0, 0.0, bh, r * 0.94, 0.9, parent, col, pal["alu"], segs=32)
        _ccyl(f"{name}_AluCanMain", 0.0, 0.0, bh + 0.7, r, H - bh - 0.7, parent, col, pal["alu"], segs=36)
        _cbox(f"{name}_TopPolarityBand", -r * 0.42, 0.0, H - 0.03, r * 0.72, D * 0.72, 0.07, parent, col, pal["epoxy"], bevel=0.15)
        for sgn in (-1.0, 1.0):
            _cbox(f"{name}_FootLead_{int(sgn)}", sgn * (bw * 0.44), 0.0, 0.0, 1.4, 1.1, 0.22, parent, col, pal["solder"])
        track(pal["nylon_b"]); track(pal["alu"]); track(pal["epoxy"]); track(pal["solder"])

    # 3. SOT-23-3 Transistor (tapered black epoxy + 3-segment gull-wing leads 2+1 + concave fillets)
    elif kind == "sot23":
        rec = cs_rec.get(pkg) or cs_rec.get("SOT-23-3")
        bx, by, bz, st = rec["body_x"], rec["body_y"], rec["body_z"], rec["standoff"]
        _cbox(f"{name}_EpoxyBody", 0.0, 0.0, st, bx, by, bz, parent, col, pal["epoxy"], bevel=0.12)
        _, bmesh, _, _ = _require_bpy()
        bm_l = bmesh.new()
        z_ex = st + bz * 0.45
        _add_gull_wing(bm_l, -0.95, -by / 2.0, z_ex, 0.0, -1.0, rec["lead_w"], rec["lead_t"], rec["lead_ext"], 0.40)
        _add_gull_wing(bm_l, 0.95, -by / 2.0, z_ex, 0.0, -1.0, rec["lead_w"], rec["lead_t"], rec["lead_ext"], 0.40)
        _add_gull_wing(bm_l, 0.0, by / 2.0, z_ex, 0.0, 1.0, rec["lead_w"], rec["lead_t"], rec["lead_ext"], 0.40)
        bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces)
        _child_mesh(f"{name}_GullWingLeads_3P", bm_l, parent, col, pal["solder"])
        track(pal["epoxy"]); track(pal["solder"])

    # 4. QFN-24 (matte epoxy + Pin-1 dimple + 24 wettable-flank side tin lands + exposed underside pad)
    elif kind == "qfn":
        rec = cs_rec.get(pkg) or cs_rec.get("QFN-24")
        bx, by, bz, n_side, pitch, pw = rec["body_x"], rec["body_y"], rec["body_z"], rec["pins_per_side"], rec["pitch"], rec["pad_w"]
        _cbox(f"{name}_EpoxyBody", 0.0, 0.0, 0.05, bx, by, bz, parent, col, pal["epoxy"], bevel=0.10)
        _ccyl(f"{name}_Pin1Dimple", -bx / 2.0 + 0.65, by / 2.0 - 0.65, bz + 0.03, 0.25, 0.06, parent, col, pal["nylon_w"], segs=12)
        _cbox(f"{name}_ThermalPad", 0.0, 0.0, 0.0, bx * 0.56, by * 0.56, 0.07, parent, col, pal["solder"])
        for i in range(n_side):
            off = (i - (n_side - 1) / 2.0) * pitch
            for sy_s in (-1.0, 1.0):
                _cbox(f"{name}_LandY_{i}_{int(sy_s)}", off, sy_s * (by / 2.0 - 0.08), 0.0, pw, 0.42, 0.28, parent, col, pal["solder"])
            for sx_s in (-1.0, 1.0):
                _cbox(f"{name}_LandX_{i}_{int(sx_s)}", sx_s * (bx / 2.0 - 0.08), off, 0.0, 0.42, pw, 0.28, parent, col, pal["solder"])
        track(pal["epoxy"]); track(pal["solder"]); track(pal["nylon_w"])

    # 5. SMD 4-Pad 3225 Quartz Crystal (ceramic base + stepped beveled seam-welded metal lid + 4 gold corner castellations)
    elif kind == "crystal_smd":
        rec = cs_rec.get(pkg) or cs_rec.get("Crystal_SMD_3225")
        sx, sy, bh, lh = rec["sx"], rec["sy"], rec["base_h"], rec["lid_h"]
        _cbox(f"{name}_CeramicBase", 0.0, 0.0, 0.05, sx, sy, bh, parent, col, mat_ceramic_tan, bevel=0.06)
        _cbox(f"{name}_SeamLid", 0.0, 0.0, 0.05 + bh, sx - 0.28, sy - 0.28, lh, parent, col, mat_steel, bevel=0.14)
        for sx_s in (-1.0, 1.0):
            for sy_s in (-1.0, 1.0):
                _cbox(f"{name}_GoldCastellation_{int(sx_s)}_{int(sy_s)}", sx_s * (sx / 2.0 - 0.22), sy_s * (sy / 2.0 - 0.22), 0.0, 0.55, 0.50, bh * 0.72, parent, col, mat_gold)
        track(mat_ceramic_tan); track(mat_steel); track(mat_gold)

    # 6. Shielded Molded SMD Power Inductor (dark carbonyl-iron core + wrap-around recessed side metal brackets + alpha-transparent '150' laser mark!)
    elif kind == "shielded_smd_inductor":
        rec = cs_rec.get(pkg) or cs_rec.get("Inductor_Molded_10x10")
        sx, sy, sz, bv, tw = rec["sx"], rec["sy"], rec["sz"], rec["bevel"], rec["term_w"]
        _cbox(f"{name}_MoldedCore", 0.0, 0.0, 0.24, sx, sy, sz - 0.24, parent, col, mat_ind_grey, bevel=bv)
        for sgn in (-1.0, 1.0):
            _cbox(f"{name}_EndBracket_{int(sgn)}", sgn * (sx / 2.0 + 0.04), 0.0, 0.0, 0.42, tw * 1.12, sz * 0.56, parent, col, pal["solder"], bevel=0.08)
            _cbox(f"{name}_BottomPad_{int(sgn)}", sgn * (sx / 2.0 - 1.25), 0.0, 0.0, 2.6, tw * 1.12, 0.26, parent, col, pal["solder"])
        tex_path = mats.textures.get("ind_150")
        if tex_path:
            import fine_package_builder as _fpb
            lmat = mats.get_textured_label(f"Mat_Ind_{name}", tex_path, (0.085, 0.090, 0.102, 1.0), roughness=0.58, coat=0.0, alpha_stencil=True)
            _fpb._uv_label_quad(f"{name}_TopCode", 0.0, 0.0, sz + 0.03, sx * 0.72, sy * 0.62, parent, col, lmat)
            track(lmat, tex_path)
        track(mat_ind_grey); track(pal["solder"])

    # 7. USB Type-C 16P Receptacle (true hollow stadium stainless shell + spring dimples + black tongue + gold pins + 4 shell tabs)
    elif kind == "usb_c_16p":
        rec = cs_rec.get(pkg) or cs_rec.get("USB_C_16P")
        sw, sd, sh, wt = rec["shell_w"], rec["shell_d"], rec["shell_h"], rec["wall_t"]
        # Hollow stadium shell tube along Y (mouth faces -Y)
        _, bmesh, _, _ = _require_bpy()
        bm_sh = bmesh.new()
        r_out = sh / 2.0
        r_in = max(0.4, r_out - wt)
        flat_half = max(0.5, sw / 2.0 - r_out)
        segs_arc = 10
        prof_o, prof_i = [], []
        for s in range(segs_arc + 1):
            a = -math.pi / 2.0 + math.pi * (s / segs_arc)
            prof_o.append((flat_half + r_out * math.cos(a), r_out + r_out * math.sin(a)))
            prof_i.append((flat_half + r_in * math.cos(a), r_out + r_in * math.sin(a)))
        for s in range(segs_arc + 1):
            a = math.pi / 2.0 + math.pi * (s / segs_arc)
            prof_o.append((-flat_half + r_out * math.cos(a), r_out + r_out * math.sin(a)))
            prof_i.append((-flat_half + r_in * math.cos(a), r_out + r_in * math.sin(a)))
        y0, y1 = -sd / 2.0, sd / 2.0
        vfo = [bm_sh.verts.new((px * MM, y0 * MM, pz * MM)) for px, pz in prof_o]
        vbo = [bm_sh.verts.new((px * MM, y1 * MM, pz * MM)) for px, pz in prof_o]
        vfi = [bm_sh.verts.new((px * MM, y0 * MM, pz * MM)) for px, pz in prof_i]
        vbi = [bm_sh.verts.new((px * MM, y1 * MM, pz * MM)) for px, pz in prof_i]
        n = len(prof_o)
        for i in range(n):
            j = (i + 1) % n
            bm_sh.faces.new((vfo[i], vfo[j], vbo[j], vbo[i]))  # outer shell
            bm_sh.faces.new((vbi[i], vbi[j], vfi[j], vfi[i]))  # inner cavity
            bm_sh.faces.new((vfi[i], vfi[j], vfo[j], vfo[i]))  # front mouth rim
            bm_sh.faces.new((vbo[i], vbo[j], vbi[j], vbi[i]))  # back rim
        bmesh.ops.recalc_face_normals(bm_sh, faces=bm_sh.faces)
        _child_mesh(f"{name}_HollowStainlessShell", bm_sh, parent, col, mat_steel, smooth=True)
        # Rear plastic insulator block + recessed black mid-plate tongue + 12 gold contacts inside mouth!
        _cbox(f"{name}_RearInsulator", 0.0, y1 - 0.9, 0.32, sw - 0.9, 1.8, sh - 0.64, parent, col, pal["nylon_b"])
        _cbox(f"{name}_MidTongue", 0.0, -0.35, sh / 2.0 - rec["tongue_t"] / 2.0, rec["tongue_w"], sd - 2.1, rec["tongue_t"], parent, col, pal["nylon_b"], bevel=0.08)
        n_pins = rec["pins"]
        for i in range(n_pins):
            px = (i - (n_pins - 1) / 2.0) * 0.50
            _cbox(f"{name}_GoldContact_{i + 1}", px, -0.6, sh / 2.0 + rec["tongue_t"] / 2.0 - 0.02, 0.24, sd - 2.6, 0.08, parent, col, mat_gold)
            _cbox(f"{name}_RearTail_{i + 1}", px, y1 + 0.55, 0.0, 0.22, 1.15, 0.22, parent, col, pal["solder"])
        # Top spring-retention dimples & 4 vertical PCB shield tabs
        for sx_d in (-2.1, 2.1):
            _cbox(f"{name}_SpringDimple_{sx_d:.1f}", sx_d, -1.2, sh - 0.06, 1.2, 0.9, 0.14, parent, col, mat_steel)
        for sx_t in (-sw / 2.0 - 0.15, sw / 2.0 + 0.15):
            for sy_t in (-sd * 0.25, sd * 0.28):
                _cbox(f"{name}_ShieldTab_{sx_t:.1f}_{sy_t:.1f}", sx_t, sy_t, -0.2, 0.35, 1.4, 1.8, parent, col, pal["solder"])
        track(mat_steel); track(pal["nylon_b"]); track(mat_gold); track(pal["solder"])

    # 8. FPC / FFC ZIF Flip-Lock Connector (low white LCP frame + front cable entry slot + dark brown hinged flip-lock + fine gold pins)
    elif kind == "fpc_zif":
        rec = cs_rec.get(pkg) or cs_rec.get("FPC_ZIF_12P")
        n_pins, pitch, bd, bh = rec["pins"], rec["pitch"], rec["body_d"], rec["body_h"]
        span = (n_pins - 1) * pitch + 4.4
        _cbox(f"{name}_LCP_Base", 0.0, 0.0, 0.06, span, bd, bh * 0.48, parent, col, pal["nylon_w"], bevel=0.08)
        _cbox(f"{name}_LCP_TopRoof", 0.0, bd * 0.12, bh * 0.62, span, bd * 0.72, bh * 0.38, parent, col, pal["nylon_w"], bevel=0.08)
        for sx_e in (-span / 2.0 + 0.9, span / 2.0 - 0.9):
            _cbox(f"{name}_SideWall_{sx_e:.1f}", sx_e, 0.0, 0.06, 1.8, bd, bh, parent, col, pal["nylon_w"], bevel=0.08)
        _cbox(f"{name}_RibbonThroat", 0.0, -bd * 0.34, bh * 0.38, span - 3.6, bd * 0.32, 0.42, parent, col, pal["epoxy"])
        _cbox(f"{name}_FlipLockFlap", 0.0, bd * 0.24, bh - 0.20, span - 2.6, bd * 0.46, 0.62, parent, col, mat_zif_flap, bevel=0.08)
        for i in range(n_pins):
            px = (i - (n_pins - 1) / 2.0) * pitch
            _cbox(f"{name}_GoldLead_{i + 1}", px, -bd / 2.0 - 0.45, 0.0, 0.22, 1.0, 0.22, parent, col, mat_gold)
        for sx_h in (-span / 2.0 - 0.25, span / 2.0 + 0.25):
            _cbox(f"{name}_HoldDown_{sx_h:.1f}", sx_h, 0.0, 0.0, 0.75, bd * 0.55, 0.75, parent, col, pal["solder"])
        track(pal["nylon_w"]); track(mat_zif_flap); track(mat_gold); track(pal["solder"])

    # 9. 2.54mm Gold Pin Header (notched black plastic blocks + chamfered bright gold square pins)
    elif kind == "pin_header":
        rec = cs_rec.get(pkg) or cs_rec.get("PinHeader_2.54_1x6")
        rows, cols, pitch, bh, ph, psq = rec["rows"], rec["cols"], rec["pitch"], rec["base_h"], rec["pin_h"], rec["pin_sq"]
        for r_i in range(rows):
            for c_i in range(cols):
                px = (c_i - (cols - 1) / 2.0) * pitch
                py = (r_i - (rows - 1) / 2.0) * pitch
                _cbox(f"{name}_Block_{r_i}_{c_i}", px, py, 0.0, pitch - 0.08, pitch - 0.08, bh, parent, col, pal["nylon_b"], bevel=0.16)
                _cbox(f"{name}_GoldPin_{r_i}_{c_i}", px, py, 0.0, psq, psq, ph, parent, col, mat_gold, bevel=0.08)
                _ccyl(f"{name}_SolderRing_{r_i}_{c_i}", px, py, 0.0, 0.68, 0.22, parent, col, pal["solder"], segs=12)
        track(pal["nylon_b"]); track(mat_gold); track(pal["solder"])

    # 10. 4-Pin SMD Tactile Pushbutton Switch (45-deg beveled nickel-steel frame + 4 corner stakes + rolled collar + actuator + 4 gull-wing legs)
    elif kind == "tactile_switch":
        rec = cs_rec.get(pkg) or cs_rec.get("Tactile_SMD_6x6")
        sx, sy, bh, br, btnh = rec["sx"], rec["sy"], rec["base_h"], rec["btn_r"], rec["btn_h"]
        _cbox(f"{name}_NylonBase", 0.0, 0.0, 0.1, sx, sy, bh - 0.3, parent, col, pal["nylon_b"], bevel=0.18)
        _cbox(f"{name}_NickelSteelCover", 0.0, 0.0, bh - 0.25, sx - 0.2, sy - 0.2, 0.45, parent, col, mat_steel, bevel=0.22)
        _cring(f"{name}_RolledBezel", 0.0, 0.0, bh + 0.15, br + 0.45, br + 0.05, 0.55, parent, col, mat_steel, segs=24)
        _ccyl(f"{name}_PlungerButton", 0.0, 0.0, bh + 0.15, br, btnh, parent, col, pal["epoxy"], segs=24)
        for sx_s in (-1.0, 1.0):
            for sy_s in (-1.0, 1.0):
                _ccyl(f"{name}_MeltStake_{int(sx_s)}_{int(sy_s)}", sx_s * (sx * 0.36), sy_s * (sy * 0.36), bh + 0.16, 0.42, 0.28, parent, col, pal["epoxy"], segs=12)
        _, bmesh, _, _ = _require_bpy()
        bm_l = bmesh.new()
        for sy_s in (-sy * 0.32, sy * 0.32):
            _add_gull_wing(bm_l, -sx / 2.0, sy_s, 0.55, -1.0, 0.0, 0.72, 0.22, 1.05, 0.65)
            _add_gull_wing(bm_l, sx / 2.0, sy_s, 0.55, 1.0, 0.0, 0.72, 0.22, 1.05, 0.65)
        bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces)
        _child_mesh(f"{name}_GullWingLegs_4P", bm_l, parent, col, pal["solder"])
        track(pal["nylon_b"]); track(mat_steel); track(pal["epoxy"]); track(pal["solder"])

    # 11. Electromagnetic Relay (SONGLE deep blue PBT cube + stepped black skirt + transparent-alpha white silkscreen directly on blue shell + 5 THT pins)
    elif kind == "em_relay":
        rec = cs_rec.get(pkg) or cs_rec.get("Relay_SRD_5V")
        sx, sy, sz = rec["sx"], rec["sy"], rec["sz"]
        _cbox(f"{name}_BaseStep", 0.0, 0.0, 0.2, sx - 0.6, sy - 0.6, 1.8, parent, col, pal["nylon_b"], bevel=0.15)
        _cbox(f"{name}_PartingSeam", 0.0, 0.0, 1.85, sx + 0.12, sy + 0.12, 0.30, parent, col, pal["epoxy"])
        _cbox(f"{name}_BlueShell", 0.0, 0.0, 2.0, sx, sy, sz - 2.0, parent, col, mat_relay_blue, bevel=0.65)
        tex_path = mats.textures.get("relay_srd")
        if tex_path:
            import fine_package_builder as _fpb
            rmat = mats.get_textured_label(f"Mat_Relay_{name}", tex_path, (0.018, 0.245, 0.640, 1.0), roughness=0.30, coat=0.35, alpha_stencil=True)
            _fpb._uv_label_quad(f"{name}_TopSpecLabel", 0.0, 0.0, sz + 0.04, sx - 2.0, sy - 2.0, parent, col, rmat)
            track(rmat, tex_path)
        for idx, (lx, ly) in enumerate(((-6.0, -5.0), (-6.0, 5.0), (-8.0, 0.0), (6.0, -3.5), (6.0, 3.5))):
            _ccyl(f"{name}_Pin_{idx + 1}", lx, ly, 0.0, 0.55, 1.8, parent, col, pal["solder"], segs=10)
            _ccyl(f"{name}_Fillet_{idx + 1}", lx, ly, 0.0, 1.0, 0.35, parent, col, pal["solder"], segs=12)
        track(mat_relay_blue); track(pal["nylon_b"]); track(pal["solder"])

    # 12. RF EMI Shielding Can (stamped nickel-silver fence + seamless perforated flat sheet-metal lid + corner relief notches)
    elif kind == "rf_shield_can":
        rec = cs_rec.get(pkg) or cs_rec.get("RF_Shield_Can_18x15")
        sx, sy, sz, wt, hr = rec["sx"], rec["sy"], rec["sz"], rec["wall_t"], rec["hole_r"]
        # 4 perimeter walls with authentic corner relief notches + soldered bottom mounting feet
        _cbox(f"{name}_WallN", 0.0, sy / 2.0 - wt / 2.0, 0.0, sx - 1.4, wt, sz, parent, col, mat_steel)
        _cbox(f"{name}_WallS", 0.0, -sy / 2.0 + wt / 2.0, 0.0, sx - 1.4, wt, sz, parent, col, mat_steel)
        _cbox(f"{name}_WallW", -sx / 2.0 + wt / 2.0, 0.0, 0.0, wt, sy - 1.4, sz, parent, col, mat_steel)
        _cbox(f"{name}_WallE", sx / 2.0 - wt / 2.0, 0.0, 0.0, wt, sy - 1.4, sz, parent, col, mat_steel)
        # Seamless solid flat top lid with 3x2 circular punched vent holes using exact space-filling rectangular tiles!
        brd = 2.0
        inner_x, inner_y = sx - 2.0 * brd, sy - 2.0 * brd
        nx, ny = 3, 2
        cell_hx, cell_hy = inner_x / (2.0 * nx), inner_y / (2.0 * ny)
        holes = []
        for ix in range(nx):
            for iy in range(ny):
                cx = -inner_x / 2.0 + (ix + 0.5) * (inner_x / nx)
                cy = -inner_y / 2.0 + (iy + 0.5) * (inner_y / ny)
                holes.append((cx, cy, hr, (cell_hx + 0.02, cell_hy + 0.02)))
        bm_top = _build_perforated_plate_bm(sx, sy, wt, brd, holes, segs=16, outer_shape="rect")
        _, bmesh, _, _ = _require_bpy()
        bmesh.ops.translate(bm_top, vec=(0.0, 0.0, (sz - wt) * MM), verts=bm_top.verts)
        _child_mesh(f"{name}_PerforatedSheetLid", bm_top, parent, col, mat_steel)
        track(mat_steel)

    # 13. Solid Bare Reflowed Copper Busbar with 2 M4 Mounting Holes & Brass Studs (from OSHWHub 100V ESC!)
    elif kind == "copper_busbar":
        sx, sy, sz = bbox[0], bbox[1], max(1.6, bbox[2])
        _cbox(f"{name}_SolderBed", 0.0, 0.0, 0.0, sx + 1.0, sy + 1.0, 0.25, parent, col, pal["solder"])
        # Continuous bare copper bar with 2 real punched circular mounting holes!
        brd = 1.6
        inner_x = sx - 2.0 * brd
        inner_y = sy - 2.0 * brd
        holes = [
            (-inner_x * 0.25, 0.0, 1.5, (inner_x * 0.25 + 0.02, inner_y * 0.5 + 0.02)),
            (inner_x * 0.25, 0.0, 1.5, (inner_x * 0.25 + 0.02, inner_y * 0.5 + 0.02)),
        ]
        bm_bus = _build_perforated_plate_bm(sx, sy, sz, brd, holes, segs=18, outer_shape="rect")
        _, bmesh, _, _ = _require_bpy()
        bmesh.ops.translate(bm_bus, vec=(0.0, 0.0, 0.22 * MM), verts=bm_bus.verts)
        _child_mesh(f"{name}_CopperBarHoled", bm_bus, parent, col, pal["copper"])
        for hx_s in (-inner_x * 0.25, inner_x * 0.25):
            _cring(f"{name}_Washer_{hx_s:.1f}", hx_s, 0.0, 0.22 + sz, 2.6, 1.55, 0.45, parent, col, pal["solder"], segs=18)
        track(pal["copper"]); track(pal["solder"])

    # 14. True Cambered Twisted-Airfoil Axial Cooling Fan (square chamfered frame + corner mount holes + swept struts + lofted airfoil blades!)
    elif kind == "axial_fan_airfoil":
        rec = st_rec.get(pkg) or st_rec.get("Axial_Fan_Airfoil_80")
        fw, fh, br, hr, nb = rec["frame_w"], rec["frame_h"], rec["bore_r"], rec["hub_r"], rec["blades"]
        mo, mhr = rec["mount_offset"], rec["mount_hole_r"]
        # Outer square housing ring with circular bore (using radial ray-box quad mesh!)
        _, bmesh, Matrix, _ = _require_bpy()
        bm_fr = bmesh.new()
        segs = 48
        hf = fw / 2.0
        vbo, vbi, vto, vti = [], [], [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            t = min(hf / max(abs(ca), 1e-6), hf / max(abs(sa), 1e-6))
            ox = max(-hf, min(hf, ca * t))
            oy = max(-hf, min(hf, sa * t))
            # Soften outer corners
            if abs(ox) > hf - 3.5 and abs(oy) > hf - 3.5:
                ox *= 0.96
                oy *= 0.96
            ix, iy = br * ca, br * sa
            vbo.append(bm_fr.verts.new((ox * MM, oy * MM, 0.0)))
            vbi.append(bm_fr.verts.new((ix * MM, iy * MM, 0.0)))
            vto.append(bm_fr.verts.new((ox * MM, oy * MM, fh * MM)))
            vti.append(bm_fr.verts.new((ix * MM, iy * MM, fh * MM)))
        for i in range(segs):
            j = (i + 1) % segs
            bm_fr.faces.new((vbo[i], vbo[j], vto[j], vto[i]))
            bm_fr.faces.new((vbi[j], vbi[i], vti[i], vti[j]))
            bm_fr.faces.new((vto[i], vto[j], vti[j], vti[i]))
            bm_fr.faces.new((vbi[i], vbi[j], vbo[j], vbo[i]))
        bmesh.ops.recalc_face_normals(bm_fr, faces=bm_fr.faces)
        _child_mesh(f"{name}_SquareBellmouthFrame", bm_fr, parent, col, pal["nylon_b"], smooth=False)
        # 4 corner mounting hole collars + 4 curved swept exhaust struts
        for idx, (ex, ey) in enumerate(((-mo, -mo), (mo, -mo), (-mo, mo), (mo, mo))):
            _cring(f"{name}_MountCollar_{idx + 1}", ex, ey, fh - 0.1, 4.2, mhr, 0.5, parent, col, pal["alu"], segs=18)
        for idx, ang_d in enumerate((45, 135, 225, 315)):
            bm_s = bmesh.new()
            pts = [(hr * 0.9, 0.0), (hr + (br - hr) * 0.35, 3.5), (hr + (br - hr) * 0.72, 5.2), (br + 0.5, 4.0)]
            rings = []
            for sx_p, sy_p in pts:
                rings.append([
                    bm_s.verts.new((sx_p * MM, (sy_p - 1.3) * MM, 0.4 * MM)),
                    bm_s.verts.new((sx_p * MM, (sy_p + 1.3) * MM, 0.4 * MM)),
                    bm_s.verts.new((sx_p * MM, (sy_p + 1.1) * MM, 2.8 * MM)),
                    bm_s.verts.new((sx_p * MM, (sy_p - 1.1) * MM, 2.8 * MM)),
                ])
            for k in range(len(rings) - 1):
                for vi in range(4):
                    vj = (vi + 1) % 4
                    bm_s.faces.new((rings[k][vi], rings[k][vj], rings[k + 1][vj], rings[k + 1][vi]))
            bmesh.ops.rotate(bm_s, verts=bm_s.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(ang_d), 3, "Z"))
            bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
            _child_mesh(f"{name}_SweptStrut_{idx + 1}", bm_s, parent, col, pal["nylon_b"], smooth=True)
        # Stepped hub + brushed center badge + N lofted cambered twisted airfoil blades!
        _ccyl(f"{name}_MotorHub", 0.0, 0.0, 3.0, hr, fh - 5.2, parent, col, pal["nylon_b"], segs=36)
        _ccyl(f"{name}_HubBadge", 0.0, 0.0, fh - 2.2, hr * 0.68, 0.35, parent, col, pal["alu"], segs=32)
        rad_specs = [
            (hr - 0.6, 42.0, 12.0, 0.0),
            (hr + (br - hr) * 0.32, 34.0, 15.2, 2.8),
            (hr + (br - hr) * 0.68, 25.0, 16.4, 5.8),
            (br - 1.2, 18.0, 14.0, 7.6),
        ]
        for i in range(nb):
            bm_b = _build_airfoil_blade_bm(rad_specs, fh * 0.54, camber_mm=1.6, thickness_mm=1.25)
            bmesh.ops.rotate(bm_b, verts=bm_b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(2.0 * math.pi * i / nb, 3, "Z"))
            _child_mesh(f"{name}_AirfoilBlade_{i + 1:02d}", bm_b, parent, col, pal["nylon_b"], smooth=True)
        track(pal["nylon_b"]); track(pal["alu"])

    # 15. Centrifugal Blower Fan — strictly scales inside comp["bbox_mm"] (zero compact-enclosure clipping!)
    elif kind == "blower_fan":
        rec = st_rec.get(pkg) or st_rec.get("Blower_Fan_60")
        ro = min(float(rec["outer_r"]), min(float(bbox[0]), float(bbox[1])) * 0.45)
        sc = ro / float(rec["outer_r"])
        ht = min(float(rec["height"]), float(bbox[2])) if bbox[2] > 0 else float(rec["height"])
        hr = float(rec["hub_r"]) * sc
        nb = int(rec["blades"])
        bh = min(float(rec["blade_h"]), max(3.0, ht - 2.6))
        _ccyl(f"{name}_BottomBase", 0.0, 0.0, 0.0, ro, 1.0, parent, col, pal["nylon_b"], segs=44)
        _cring(f"{name}_VoluteWall", 0.0, 0.0, 1.0, ro, ro - max(1.4, 2.2 * sc), ht - 1.8, parent, col, mat_mesh_dark, segs=44)
        _cring(f"{name}_TopIntakeShroud", 0.0, 0.0, ht - 0.8, ro, ro * 0.68, 0.8, parent, col, mat_mesh_dark, segs=44)
        _ccyl(f"{name}_ImpellerHub", 0.0, 0.0, 1.4, hr, bh, parent, col, pal["nylon_b"], segs=36)
        _ccyl(f"{name}_HubLabel", 0.0, 0.0, 1.4 + bh, hr * 0.66, 0.25, parent, col, pal["alu"], segs=30)
        # 36 thin forward-curved centrifugal impeller blades (directly modeled after audited Delta blower!)
        _, bmesh, Matrix, _ = _require_bpy()
        bm_imp = bmesh.new()
        for i in range(nb):
            ang = 2.0 * math.pi * i / nb
            r0, r1, r2 = hr - 0.2 * sc, hr + (ro - 3.2 * sc - hr) * 0.55, ro - 3.2 * sc
            c0, c1, c2 = 0.0, 1.2 * sc, 3.0 * sc
            pts = [(r0, c0), (r1, c1), (r2, c2)]
            thick = max(0.30, 0.45 * sc)
            rings = []
            for rx, cy_b in pts:
                rings.append([
                    bm_imp.verts.new((rx * MM, (cy_b - thick / 2.0) * MM, 1.5 * MM)),
                    bm_imp.verts.new((rx * MM, (cy_b + thick / 2.0) * MM, 1.5 * MM)),
                    bm_imp.verts.new((rx * MM, (cy_b + thick / 2.0) * MM, (1.5 + bh) * MM)),
                    bm_imp.verts.new((rx * MM, (cy_b - thick / 2.0) * MM, (1.5 + bh) * MM)),
                ])
            blade_verts = [v for r in rings for v in r]
            for k in range(len(rings) - 1):
                for vi in range(4):
                    vj = (vi + 1) % 4
                    bm_imp.faces.new((rings[k][vi], rings[k][vj], rings[k + 1][vj], rings[k + 1][vi]))
            bm_imp.faces.new(tuple(reversed(rings[0])))
            bm_imp.faces.new(tuple(rings[-1]))
            bmesh.ops.rotate(bm_imp, verts=blade_verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
        bmesh.ops.recalc_face_normals(bm_imp, faces=bm_imp.faces)
        _child_mesh(f"{name}_CentrifugalBlades_{nb}", bm_imp, parent, col, pal["nylon_b"], smooth=True)
        # Exhaust nozzle + dense bare copper fin stack scaled inside bbox
        n_efins = max(8, int(14 * sc))
        fin_span = ro * 0.72
        for fi in range(n_efins):
            fx = -fin_span / 2.0 + fin_span * (fi / max(1, n_efins - 1))
            _cbox(f"{name}_CopperExhaustFin_{fi + 1:02d}", fx, ro + 2.0 * sc, 1.2, 0.40, 5.2 * sc, max(2.0, ht - 2.2), parent, col, pal["copper"])
        track(pal["nylon_b"]); track(mat_mesh_dark); track(pal["alu"]); track(pal["copper"])

    # 16. True Through-Cut Mesh / Grille Generator (4 modes: honeycomb | wire_guard | louver | perforated)
    elif kind == "mesh_grille":
        mode = str(comp.get("mesh_mode") or "honeycomb")
        if mode == "honeycomb":
            rec = st_rec.get("Mesh_Honeycomb_64")
            sx, sy, th, brd, cr, wt = rec["sx"], rec["sy"], rec["thickness"], rec["border"], rec["cell_r"], rec["web_t"]
            outer_r = cr + wt * 0.55
            dx = outer_r * math.sqrt(3.0)
            dy = outer_r * 1.5
            holes = []
            row = 0
            y = -sy / 2.0 + brd + outer_r
            while y <= sy / 2.0 - brd - outer_r + 0.5:
                x_off = (dx / 2.0) if (row % 2 == 1) else 0.0
                x = -sx / 2.0 + brd + outer_r + x_off
                while x <= sx / 2.0 - brd - outer_r + 0.5:
                    holes.append((x, y, cr, outer_r * 1.03))
                    x += dx
                y += dy
                row += 1
            bm_h = _build_perforated_plate_bm(sx, sy, th, brd, holes, segs=6)
            _child_mesh(f"{name}_HoneycombMesh", bm_h, parent, col, mat_mesh_dark)
            track(mat_mesh_dark)
        elif mode == "wire_guard":
            rec = st_rec.get("Mesh_WireGuard_80")
            sx, sy, th, nr, ns, mr = rec["sx"], rec["sy"], rec["thickness"], rec["rings"], rec["spokes"], rec["medallion_r"]
            # Outer square ring frame + center medallion + 6 concentric rings + 8 radial spokes!
            hx, hy = sx / 2.0, sy / 2.0
            for bx, by, bsx, bsy in ((0, hy - 2.0, sx, 4.0), (0, -hy + 2.0, sx, 4.0), (-hx + 2.0, 0, 4.0, sy - 8.0), (hx - 2.0, 0, 4.0, sy - 8.0)):
                _cbox(f"{name}_Frame_{bx:.0f}_{by:.0f}", bx, by, 0.0, bsx, bsy, th, parent, col, pal["nylon_b"], bevel=0.35)
            _ccyl(f"{name}_CenterMedallion", 0.0, 0.0, 0.0, mr, th, parent, col, pal["nylon_b"], segs=32)
            for ri in range(nr):
                r_mid = mr + 3.8 + ri * ((hx - 5.5 - mr - 3.8) / max(1, nr - 1))
                _cring(f"{name}_GuardRing_{ri + 1}", 0.0, 0.0, 0.2, r_mid + 0.9, r_mid - 0.9, th - 0.4, parent, col, mat_steel, segs=44)
            _, bmesh, Matrix, _ = _require_bpy()
            for si in range(ns):
                bm_sp = bmesh.new()
                bmesh.ops.create_cube(bm_sp, size=1.0)
                bmesh.ops.scale(bm_sp, vec=((hx - 3.0) * MM, 2.0 * MM, (th - 0.2) * MM), verts=bm_sp.verts)
                bmesh.ops.translate(bm_sp, vec=((hx - 3.0) * 0.5 * MM, 0.0, (th / 2.0) * MM), verts=bm_sp.verts)
                bmesh.ops.rotate(bm_sp, verts=bm_sp.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(2.0 * math.pi * si / ns, 3, "Z"))
                _child_mesh(f"{name}_RadialSpoke_{si + 1}", bm_sp, parent, col, mat_steel)
            track(pal["nylon_b"]); track(mat_steel)
        elif mode == "louver":
            rec = st_rec.get("Mesh_Louver_64")
            sx, sy, th, brd, n_sl = rec["sx"], rec["sy"], rec["thickness"], rec["border"], 6
            hx, hy = sx / 2.0, sy / 2.0
            for bx, by, bsx, bsy in ((0, hy - brd / 2.0, sx, brd), (0, -hy + brd / 2.0, sx, brd), (-hx + brd / 2.0, 0, brd, sy - 2 * brd), (hx - brd / 2.0, 0, brd, sy - 2 * brd)):
                _cbox(f"{name}_Frame_{bx:.0f}_{by:.0f}", bx, by, 0.0, bsx, bsy, th, parent, col, mat_mesh_dark, bevel=0.30)
            _, bmesh, Matrix, _ = _require_bpy()
            inner_y = sy - 2.0 * brd - 4.0
            for i in range(n_sl):
                ly = -inner_y / 2.0 + inner_y * (i / max(1, n_sl - 1))
                bm_sl = bmesh.new()
                bmesh.ops.create_cube(bm_sl, size=1.0)
                bmesh.ops.scale(bm_sl, vec=((sx - 2.0 * brd + 0.4) * MM, 3.2 * MM, 0.9 * MM), verts=bm_sl.verts)
                bmesh.ops.rotate(bm_sl, verts=bm_sl.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-42.0), 3, "X"))
                bmesh.ops.translate(bm_sl, vec=(0.0, ly * MM, (th / 2.0) * MM), verts=bm_sl.verts)
                _child_mesh(f"{name}_LouverSlat_{i + 1}", bm_sl, parent, col, mat_anod_silver)
            track(mat_mesh_dark); track(mat_anod_silver)
        else:  # perforated circular-hole speaker/dust mesh (exact 60-deg hexagonal web tile with hole_dia = 58% of pitch!)
            rec = st_rec.get("Mesh_Perforated_64")
            sx, sy, th, brd, pitch = rec["sx"], rec["sy"], rec["thickness"], rec["border"], rec["pitch"]
            hr = pitch * 0.29  # diameter = 58% of pitch -> thick continuous solid web around every hole!
            dy = pitch * 0.8660254
            holes = []
            row = 0
            y = -sy / 2.0 + brd + pitch * 0.55
            while y <= sy / 2.0 - brd - pitch * 0.45:
                x_off = (pitch * 0.5) if (row % 2 == 1) else 0.0
                x = -sx / 2.0 + brd + pitch * 0.55 + x_off
                while x <= sx / 2.0 - brd - pitch * 0.45:
                    holes.append((x, y, hr, pitch * 0.505))
                    x += pitch
                y += dy
                row += 1
            bm_p = _build_perforated_plate_bm(sx, sy, th, brd, holes, segs=16, outer_shape="hex_circle")
            _child_mesh(f"{name}_PerforatedSpeakerMesh", bm_p, parent, col, mat_mesh_dark)
            track(mat_mesh_dark)

    # 17. Copper Heat Pipe + Dense Stamped Fin Stack Cooler — strictly honors comp["bbox_mm"]!
    elif kind == "heatpipe_heatsink":
        rec = st_rec.get(pkg) or st_rec.get("Heatpipe_FinStack_70")
        sx = float(bbox[0]) if bbox[0] > 0 else 70.0
        sy = float(bbox[1]) if bbox[1] > 0 else float(rec["fin_y"])
        sz = float(bbox[2]) if bbox[2] > 0 else 23.0
        sc_x = min(1.0, sx / 70.0)
        sc_y = min(1.0, sy / float(rec["fin_y"]))
        bx = float(rec["base_x"]) * sc_x
        by = float(rec["base_y"]) * sc_y
        bz = min(float(rec["base_z"]) + 2.0, sz * 0.45)
        pr = max(1.4, float(rec["pipe_r"]) * min(sc_x, sc_y))
        pipe_len = sx * 0.86
        _cbox(f"{name}_AluBaseBlock", -sx * 0.25, 0.0, 0.0, bx, by, bz, parent, col, pal["copper"] if sx < 50.0 else mat_anod_blue, bevel=0.40 * sc_x)
        for py in (-by * 0.28, by * 0.28):
            _ccyl(f"{name}_CopperHeatpipe_{py:.1f}", 0.0, py, max(1.0, bz * 0.35), pr, pipe_len, parent, col, pal["copper"], segs=24, axis="X")
            _ccyl(f"{name}_PipeCapL_{py:.1f}", -pipe_len / 2.0, py, max(1.1, bz * 0.35 + 0.15), pr * 0.88, 1.0, parent, col, pal["copper"], segs=20, axis="X")
            _ccyl(f"{name}_PipeCapR_{py:.1f}", pipe_len / 2.0, py, max(1.1, bz * 0.35 + 0.15), pr * 0.88, 1.0, parent, col, pal["copper"], segs=20, axis="X")
        nf = max(10, int(round(int(rec["fin_count"]) * sc_x)))
        fin_start = -sx * 0.04
        fin_end = sx * 0.46
        fin_mat = pal["copper"] if sx < 50.0 else pal["alu"]
        for i in range(nf):
            fx = fin_start + (fin_end - fin_start) * (i / max(1, nf - 1))
            _cbox(f"{name}_StampedFin_{i + 1:02d}", fx, 0.0, 0.8, max(0.35, float(rec["fin_t"]) * sc_x), sy * 0.94, max(4.0, sz - 0.9), parent, col, fin_mat, bevel=0.05)
        track(fin_mat); track(pal["copper"]); track(pal["alu"])

    # 18. Multi-Lens Camera Module (VCM metal housing + PVD bezel ring + stepped matte lens baffles + AR glass + amber FPC)
    elif kind == "camera_module":
        rec = st_rec.get(pkg) or st_rec.get("Camera_Module_Pro")
        hw, hh, bod, bid = rec["housing_w"], rec["housing_h"], rec["bezel_od"], rec["bezel_id"]
        _cbox(f"{name}_VCM_MetalCan", 0.0, 0.0, 0.0, hw, hw, hh, parent, col, mat_pvd_gun, bevel=0.45)
        _cring(f"{name}_PVD_BezelRing", 0.0, 0.0, hh, bod / 2.0, bid / 2.0, 2.2, parent, col, mat_pvd_gun, segs=40)
        _cring(f"{name}_LensBaffleOuter", 0.0, 0.0, hh - 0.2, bid / 2.0, bid * 0.34, 1.5, parent, col, pal["epoxy"], segs=36)
        _cring(f"{name}_LensBaffleInner", 0.0, 0.0, hh - 0.5, bid * 0.34, bid * 0.20, 1.2, parent, col, pal["epoxy"], segs=32)
        _ccyl(f"{name}_ConvexARLens", 0.0, 0.0, hh + 0.3, bid * 0.34, 1.0, parent, col, mat_ar_glass, segs=32)
        # Translucent amber Kapton FPC flex tail + gold B2B plug end
        _cbox(f"{name}_AmberFPC_Tail", hw / 2.0 + rec["fpc_len"] / 2.0 - 0.5, 0.0, 0.3, rec["fpc_len"], 8.5, 0.28, parent, col, mat_fpc_amber)
        _cbox(f"{name}_FPC_GoldConnector", hw / 2.0 + rec["fpc_len"] - 1.5, 0.0, 0.1, 3.6, 8.8, 0.85, parent, col, mat_gold)
        track(mat_pvd_gun); track(pal["epoxy"]); track(mat_ar_glass); track(mat_fpc_amber); track(mat_gold)

    # 19. Qi / NFC Flat Spiral Copper Wireless Charging Coil + Ferrite Shield Sheet
    elif kind == "wireless_coil":
        rec = st_rec.get(pkg) or st_rec.get("Qi_Wireless_Coil_44")
        _ccyl(f"{name}_FerriteShieldSheet", 0.0, 0.0, 0.0, rec["ferrite_d"] / 2.0, rec["ferrite_t"], parent, col, pal["ferrite"], segs=48)
        _, bmesh, _, _ = _require_bpy()
        bm_sp = bmesh.new()
        turns, r_in, r_out, wd = rec["turns"], rec["coil_id"] / 2.0, rec["coil_od"] / 2.0, rec["wire_d"]
        steps = turns * 32
        z0, z1 = rec["ferrite_t"], rec["ferrite_t"] + wd
        rings = []
        for s in range(steps + 1):
            t = s / steps
            ang = 2.0 * math.pi * turns * t
            rr = r_in + (r_out - r_in) * t
            ca, sa = math.cos(ang), math.sin(ang)
            rings.append([
                bm_sp.verts.new(((rr - wd * 0.45) * ca * MM, (rr - wd * 0.45) * sa * MM, z0 * MM)),
                bm_sp.verts.new(((rr + wd * 0.45) * ca * MM, (rr + wd * 0.45) * sa * MM, z0 * MM)),
                bm_sp.verts.new(((rr + wd * 0.45) * ca * MM, (rr + wd * 0.45) * sa * MM, z1 * MM)),
                bm_sp.verts.new(((rr - wd * 0.45) * ca * MM, (rr - wd * 0.45) * sa * MM, z1 * MM)),
            ])
        for k in range(len(rings) - 1):
            for vi in range(4):
                vj = (vi + 1) % 4
                bm_sp.faces.new((rings[k][vi], rings[k][vj], rings[k + 1][vj], rings[k + 1][vi]))
        bmesh.ops.recalc_face_normals(bm_sp, faces=bm_sp.faces)
        _child_mesh(f"{name}_CopperSpiralCoil", bm_sp, parent, col, pal["copper"])
        track(pal["ferrite"]); track(pal["copper"])

    # 20. Coin ERM Vibration Motor
    elif kind == "vibration_motor":
        rec = st_rec.get(pkg) or st_rec.get("Coin_Motor_10mm")
        r, h = rec["diameter"] / 2.0, rec["height"]
        _ccyl(f"{name}_StainlessDisc", 0.0, 0.0, 0.15, r, h - 0.15, parent, col, mat_steel, segs=32)
        _cbox(f"{name}_LeadBoot", r + 0.8, 0.0, 0.2, 2.2, 3.2, 1.4, parent, col, pal["nylon_b"])
        _ccyl(f"{name}_WireRed", r + 5.0, -0.7, 0.5, 0.35, 7.0, parent, col, pal["wire_red"], segs=10, axis="X")
        _ccyl(f"{name}_WireBlk", r + 5.0, 0.7, 0.5, 0.35, 7.0, parent, col, pal["wire_blk"], segs=10, axis="X")
        track(mat_steel); track(pal["nylon_b"]); track(pal["wire_red"]); track(pal["wire_blk"])

    # 21. Split-Extruded Aluminum Enclosure Cutaway Section + Real Populated Green PCB (FR-4 edge + QFN + SMDs + USB-C edge port!)
    elif kind == "extruded_alu_section":
        sx, sy, sz = 46.0, 35.0, 14.0
        mat_champagne = mats.get("Alu_Champagne_Extrusion", (0.58, 0.53, 0.45, 1.0), metallic=0.92, roughness=0.38, f82_tint=(0.910, 0.936, 0.959, 1.0), coat=0.0, surface_profile="anodized_alu")
        mat_mini_pcb = mats.get("Mini_PCB_Green", (0.014, 0.072, 0.028, 1.0), metallic=0.0, roughness=0.66, specular_ior_level=0.20, coat=0.0, surface_profile="pcb_soldermask")
        mat_fr4_edge = mats.get("FR4_Fiberglass_Edge", (0.340, 0.285, 0.145, 1.0), metallic=0.0, roughness=0.82, specular_ior_level=0.12, coat=0.0, surface_profile="ceramic_matte")
        _cbox(f"{name}_BaseWall", 0.0, 0.0, 0.0, sx, sy, 1.8, parent, col, mat_champagne, bevel=0.20)
        for ry in (-7.5, 7.5):
            _cbox(f"{name}_FloorClearanceRib_{ry:.1f}", 0.0, ry, 1.8, sx, 2.2, 1.8, parent, col, mat_champagne)
        for sgn in (-1.0, 1.0):
            wy = sgn * (sy / 2.0 - 1.0)
            _cbox(f"{name}_SideWall_{int(sgn)}", 0.0, wy, 0.0, sx, 2.0, sz, parent, col, mat_champagne, bevel=0.18)
            _cbox(f"{name}_SlotLowerLedge_{int(sgn)}", 0.0, sgn * (sy / 2.0 - 2.6), 3.8, sx, 1.6, 1.4, parent, col, mat_champagne)
            _cbox(f"{name}_SlotUpperLedge_{int(sgn)}", 0.0, sgn * (sy / 2.0 - 2.6), 7.1, sx, 1.6, 1.4, parent, col, mat_champagne)
            for fz in (3.2, 6.4, 9.6):
                _cbox(f"{name}_ExtFlute_{int(sgn)}_{fz:.1f}", 0.0, sgn * (sy / 2.0 + 0.15), fz, sx, 0.45, 0.9, parent, col, mat_champagne)
            _cring(f"{name}_CornerScrewBoss_{int(sgn)}", 0.0, sgn * (sy / 2.0 - 3.6), 1.8, 2.2, 1.25, 2.4, parent, col, mat_champagne, segs=16)
        _cbox(f"{name}_SlidInPCB_FR4", 8.0, 0.0, 5.35, 36.0, sy - 4.4, 1.48, parent, col, mat_fr4_edge, bevel=0.05)
        _cbox(f"{name}_SlidInPCB_TopMask", 8.0, 0.0, 6.80, 35.6, sy - 4.8, 0.16, parent, col, mat_mini_pcb)
        z_p = 6.96
        _cbox(f"{name}_MiniIC", 6.0, 0.0, z_p, 6.0, 6.0, 0.9, parent, col, pal["epoxy"], bevel=0.10)
        _cbox(f"{name}_MiniInductor", 16.5, 4.5, z_p, 5.2, 5.2, 2.4, parent, col, mat_ind_grey, bevel=0.35)
        _cbox(f"{name}_MiniUSBC", 22.0, -3.5, z_p, 7.2, 8.8, 3.1, parent, col, mat_steel, bevel=0.45)
        for k, (px, py) in enumerate(((-2.0, -5.0), (-2.0, 0.0), (-2.0, 5.0), (13.0, -6.0), (13.0, -3.0), (6.0, 6.5))):
            _cbox(f"{name}_MiniMLCC_{k}", px, py, z_p, 2.0, 1.2, 0.85, parent, col, pal["mlcc"], bevel=0.05)
            _cbox(f"{name}_MiniCapL_{k}", px - 0.85, py, z_p, 0.45, 1.24, 0.90, parent, col, pal["solder"])
            _cbox(f"{name}_MiniCapR_{k}", px + 0.85, py, z_p, 0.45, 1.24, 0.90, parent, col, pal["solder"])
        for gi in range(4):
            _cring(f"{name}_MiniVia_{gi}", -6.0 + gi * 9.0, -9.5, z_p, 0.65, 0.30, 0.08, parent, col, mat_gold, segs=12)
        track(mat_champagne); track(mat_mini_pcb); track(mat_fr4_edge); track(pal["epoxy"]); track(mat_steel)

    return True


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="fine_extended_builder.py",
        description="Extended v1.2.0 micro-PCB, airfoil fan, centrifugal blower, true mesh/grille, camera & wireless coil Blender builders.",
    )
    p.add_argument("--list-kinds", action="store_true", help="Print all supported extended recipe_kind names.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    cli_args = argv if argv is not None else (sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:])
    args = build_parser().parse_args(cli_args)
    if args.list_kinds:
        print("\n".join(sorted(EXTENDED_KINDS)))
        return 0
    print(f"fine_extended_builder: {len(EXTENDED_KINDS)} extended component/mesh/thermal builders ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
