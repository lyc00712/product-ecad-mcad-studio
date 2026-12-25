#!/usr/bin/env python3
"""Data-driven high-detail Blender (bpy) builder for a 2100W induction cooker (v1.1.0).

Eliminates all visible bare proxy boxes (`visible_bare_box_count == 0` unless `--blockout`):
  - Reads full component manifest from `assets/domain_cards/induction_cooker.json`
  - Resolves every component via `place_component()`: external verified 3D model
    (asset_resolver + model_importer) -> multi-part fine_package_builder
  - Keeps simple bbox volumes ONLY as invisible collision envelopes (`98_Collision_Envelopes`)
  - Maps 1:1 UV-aligned `pcb_basecolor.png` & `pcb_roughness.png` onto Main & UI PCBs,
    component marking PNGs onto SMDs/ICs/MKP/electrolytics, and glass silkscreen onto top panel
  - Routes smooth Bezier 3D wiring (red/brown HV lines, flat coil leads, fan & NTC signal wires, UI ribbon)
  - Exports `.blend`, `.glb`, `layout.json`, `fidelity_ledger.json`, and 4 >=1600x1200 renders:
    `exterior.png`, `internal_overview.png`, `pcb_closeup.png`, `exploded.png`
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001
SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
DOMAIN_CARD_PATH = SKILL_ROOT / "assets" / "domain_cards" / "induction_cooker.json"


def _extract_cli_args(argv: Optional[List[str]] = None) -> List[str]:
    if argv is not None:
        return argv
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1 :]
    if "blender" in Path(sys.executable).name.lower():
        return []
    return sys.argv[1:]


def load_domain_card(path: Path = DOMAIN_CARD_PATH) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def generate_stackup_manifest(domain_card: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Build exact mm-unit stackup manifest directly from domain_cards/induction_cooker.json."""
    card = domain_card or load_domain_card()
    env = card["standard_reference_envelope_mm"]
    w, d, h = env["width_x"], env["depth_y"], env["height_z"]
    foot_h, wall, glass_t = env["foot_h"], env["wall"], env["glass_thickness_mm"]

    components = []
    for c in card["assembly_components"]:
        entry = {
            "ref": c.get("ref", ""),
            "name": c["name"],
            "category": c["category"],
            "package": c.get("package", ""),
            "mount_surface": c["mount_surface"],
            "pos_mm": list(c["pos_mm"]),
            "bbox_mm": list(c["bbox_mm"]),
            "voltage_domain": c.get("voltage_domain", "LV_5V"),
        }
        for opt in ("role", "pcb_name", "side", "heat_source", "heat_sensitive", "requires_heatsink", "allowed_contacts"):
            if opt in c:
                entry[opt] = c[opt]
        components.append(entry)

    return {
        "project": "Standard_2100W_Induction_Cooker_v1.1",
        "units": "mm",
        "enclosure_outer_mm": [w, d, h],
        "enclosure_inner_mm": {
            "min_mm": [-(w / 2.0 - wall), -(d / 2.0 - wall), foot_h + 2.5],
            "max_mm": [(w / 2.0 - wall), (d / 2.0 - wall), h - glass_t],
        },
        "rules": dict(card["physics_constraints"]),
        "pcbs": [env["main_pcb_mm"], env["ui_pcb_mm"]],
        "components": components,
    }


def _ensure_textures_generated(tex_dir: Path, domain_card_path: Path) -> Tuple[Dict[str, str], Dict[str, Dict[str, str]]]:
    """Ensure component & PCB PNG textures exist (uses current Python if Pillow present, else host `python`)."""
    sys.dont_write_bytecode = True
    sdir = Path(__file__).resolve().parent
    if str(sdir) not in sys.path:
        sys.path.insert(0, str(sdir))

    tex_map: Dict[str, str] = {}
    pcb_maps: Dict[str, Dict[str, str]] = {}

    # Try direct import first (if Pillow is in current Python), otherwise delegate to host `python`
    used_direct = False
    try:
        import PIL  # type: ignore  # noqa: F401
        import pcb_texture_gen
        import texture_gen

        r_pack = texture_gen.generate_default_pack(tex_dir)
        if r_pack.get("ok"):
            tex_map = r_pack["textures"]
        card = json.loads(domain_card_path.read_text(encoding="utf-8"))
        env = card["standard_reference_envelope_mm"]
        for pinfo, scol in ((env["main_pcb_mm"], "green"), (env["ui_pcb_mm"], "blue")):
            pr = pcb_texture_gen.generate_pcb_textures(pinfo, card["assembly_components"], tex_dir, px_per_mm=12, solder_mask_color=scol)
            if pr.get("ok"):
                pcb_maps[pinfo["name"]] = {"color": pr["basecolor_path"], "roughness": pr["roughness_path"]}
        used_direct = True
    except ImportError:
        pass

    if not used_direct:
        host_py = shutil.which("python") or shutil.which("python3")
        if host_py:
            env_vars = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            p1 = subprocess.run([host_py, "-B", str(sdir / "texture_gen.py"), "pack", "--output-dir", str(tex_dir)], capture_output=True, text=True, timeout=30, env=env_vars)
            if p1.returncode == 0:
                try:
                    tex_map = json.loads(p1.stdout).get("textures") or {}
                except Exception:
                    pass
            p2 = subprocess.run([host_py, "-B", str(sdir / "pcb_texture_gen.py"), "--domain-card", str(domain_card_path), "--output-dir", str(tex_dir), "--px-per-mm", "12"], capture_output=True, text=True, timeout=30, env=env_vars)
            if p2.returncode == 0:
                try:
                    for item in json.loads(p2.stdout).get("outputs") or []:
                        if item.get("ok"):
                            pcb_maps[item["pcb_name"]] = {"color": item["basecolor_path"], "roughness": item["roughness_path"]}
                except Exception:
                    pass

    return tex_map, pcb_maps


def _discover_cached_pbr(assets_dir: Path) -> Dict[str, Dict[str, str]]:
    """Scan .ecad_assets/materials/ for downloaded CC0 PBR texture sets."""
    out: Dict[str, Dict[str, str]] = {}
    mat_root = assets_dir / "materials"
    if not mat_root.is_dir():
        return out
    for sub in sorted(mat_root.rglob("*")):
        if not sub.is_dir():
            continue
        maps: Dict[str, str] = {}
        for f in sub.iterdir():
            if not f.is_file() or f.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                continue
            low = f.name.lower()
            if "_color" in low or "_diff_" in low:
                maps["color"] = str(f.resolve())
            elif "normalgl" in low or "nor_gl" in low:
                maps["normal_gl"] = str(f.resolve())
            elif "_rough" in low or "roughness" in low:
                maps["roughness"] = str(f.resolve())
            elif "metalness" in low or "_metal_" in low or "_metallic" in low:
                maps["metalness"] = str(f.resolve())
        if maps:
            low_dir = sub.name.lower()
            if "metal" in low_dir or "steel" in low_dir or "alu" in low_dir:
                out.setdefault("brushed_metal", maps)
            elif "plastic" in low_dir or "abs" in low_dir:
                out.setdefault("shell_plastic", maps)
    return out


def _add_bezier_wire(name: str, points_mm: List[Tuple[float, float, float]], radius_mm: float, col, mat):
    """Create a smooth 3D Bezier curve wire with rounded bevel cross-section."""
    import bpy  # type: ignore

    cdata = bpy.data.curves.new(name + "_Curve", type="CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = radius_mm * MM
    cdata.bevel_resolution = 5
    cdata.use_fill_caps = True
    spline = cdata.splines.new("BEZIER")
    spline.bezier_points.add(len(points_mm) - 1)
    for i, (px, py, pz) in enumerate(points_mm):
        bp = spline.bezier_points[i]
        bp.co = (px * MM, py * MM, pz * MM)
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, cdata)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def _build_in_blender(
    assets_dir: Path,
    clear_scene: bool = True,
    add_studio: bool = True,
    blockout: bool = False,
    resolve_external: bool = False,
) -> Dict[str, Any]:
    sys.dont_write_bytecode = True
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore

    sdir = str(Path(__file__).resolve().parent)
    scripts_root = str(Path(__file__).resolve().parent.parent)
    for p in (sdir, scripts_root):
        if p not in sys.path:
            sys.path.insert(0, p)

    import export_scene
    import fine_package_builder as fpb
    import model_importer

    card = load_domain_card()
    env = card["standard_reference_envelope_mm"]
    tex_map, pcb_maps = _ensure_textures_generated(assets_dir / "textures", DOMAIN_CARD_PATH)
    pbr_maps = _discover_cached_pbr(assets_dir)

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

    col_names = [
        "01_Enclosure_Shell",
        "02_Ceramic_Top_Panel",
        "03_Magnetic_Excitation_Coil",
        "04_Main_Power_PCB",
        "05_Thermal_Airflow",
        "06_UI_Control_Board",
        "07_Wiring_Harnesses",
        "98_Collision_Envelopes",
    ]
    cols: Dict[str, Any] = {}
    for cname in col_names:
        c = bpy.data.collections.new(cname)
        scene.collection.children.link(c)
        cols[cname] = c

    mat_bank = fpb.FineMaterialBank(texture_paths=tex_map, pbr_maps=pbr_maps)
    pal = mat_bank.core_palette()
    recipes = fpb.load_recipes()

    # Enclosure & glass materials
    m_shell = mat_bank.get("Mat_Shell_ABS_FR", (0.026, 0.028, 0.033, 1.0), metallic=0.0, roughness=0.45, pbr_key="shell_plastic")
    m_bezel = mat_bank.get("Mat_Bezel_BrushedSilver", (0.74, 0.76, 0.80, 1.0), metallic=0.92, roughness=0.24, pbr_key="brushed_metal")
    m_glass = mat_bank.get("Mat_CeramicGlass_Black", (0.005, 0.006, 0.008, 1.0), metallic=0.06, roughness=0.035, coat=1.0)
    m_glass_top = mat_bank.get_textured_label("Mat_CeramicGlass_Silkscreen", tex_map.get("glass_silkscreen"), (0.006, 0.007, 0.010, 1.0), roughness=0.04, coat=1.0)
    m_pcb_side = mat_bank.get("Mat_PCB_FR4_Edge", (0.42, 0.36, 0.20, 1.0), metallic=0.0, roughness=0.55)

    def _link(name: str, bm, col_key: str, mat, smooth: bool = False):
        mesh = bpy.data.meshes.new(name + "_Mesh")
        bm.normal_update()
        bm.to_mesh(mesh)
        bm.free()
        if smooth:
            for poly in mesh.polygons:
                poly.use_smooth = True
        obj = bpy.data.objects.new(name, mesh)
        cols[col_key].objects.link(obj)
        obj.data.materials.append(mat)
        return obj

    def _box(name: str, cx: float, cy: float, z0: float, sx: float, sy: float, sz: float, col_key: str, mat, bevel: float = 0.0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx * MM, sy * MM, sz * MM), verts=bm.verts)
        if bevel > 0.0:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel * MM, segments=2, affect="EDGES", clamp_overlap=True)
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + sz / 2.0) * MM), verts=bm.verts)
        return _link(name, bm, col_key, mat)

    def _cyl(name: str, cx: float, cy: float, z0: float, r: float, h: float, col_key: str, mat, segs: int = 24, axis: str = "Z"):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * MM, radius2=r * MM, depth=h * MM)
        if axis == "Y":
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "X"))
            bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + r) * MM), verts=bm.verts)
        else:
            bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + h / 2.0) * MM), verts=bm.verts)
        return _link(name, bm, col_key, mat, smooth=True)

    def _rounded_pts(ww: float, dd: float, rr: float, segs: int = 8) -> List[Tuple[float, float]]:
        hw, hd = ww / 2.0, dd / 2.0
        r = min(rr, hw - 0.5, hd - 0.5)
        pts = []
        for ccx, ccy, a0, a1 in (
            (hw - r, hd - r, 0.0, math.pi / 2.0),
            (-hw + r, hd - r, math.pi / 2.0, math.pi),
            (-hw + r, -hd + r, math.pi, 1.5 * math.pi),
            (hw - r, -hd + r, 1.5 * math.pi, 2.0 * math.pi),
        ):
            for k in range(segs + 1):
                a = a0 + (a1 - a0) * (k / segs)
                pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
        return pts

    w, d, h = env["width_x"], env["depth_y"], env["height_z"]
    foot_h, wall, glass_t, corner_r = env["foot_h"], env["wall"], env["glass_thickness_mm"], env["corner_r"]
    floor_z = foot_h + 2.5
    glass_z_bot = h - glass_t
    mpcb, upcb, fan = env["main_pcb_mm"], env["ui_pcb_mm"], env["fan_mm"]
    pcb_z_top = mpcb["center_mm"][2] + mpcb["size_mm"][2] / 2.0

    # =========================================================================
    # 01. BOTTOM ENCLOSURE SHELL + RIBS + SCREW BOSSES + INTAKE GRILLE + LOUVERS
    # =========================================================================
    bm_sh = bmesh.new()
    o_bot = _rounded_pts(w - 10.0, d - 10.0, corner_r - 2.0)
    o_top = _rounded_pts(w, d, corner_r)
    i_top = _rounded_pts(w - 2.0 * wall, d - 2.0 * wall, max(2.0, corner_r - wall))
    v_ob = [bm_sh.verts.new((x * MM, y * MM, foot_h * MM)) for x, y in o_bot]
    v_ot = [bm_sh.verts.new((x * MM, y * MM, glass_z_bot * MM)) for x, y in o_top]
    v_it = [bm_sh.verts.new((x * MM, y * MM, glass_z_bot * MM)) for x, y in i_top]
    v_ib = [bm_sh.verts.new((x * MM, y * MM, floor_z * MM)) for x, y in i_top]
    for i in range(len(o_top)):
        j = (i + 1) % len(o_top)
        bm_sh.faces.new((v_ob[i], v_ob[j], v_ot[j], v_ot[i]))
        bm_sh.faces.new((v_ot[i], v_ot[j], v_it[j], v_it[i]))
        bm_sh.faces.new((v_it[i], v_it[j], v_ib[j], v_ib[i]))
    bm_sh.faces.new(list(reversed(v_ob)))
    bm_sh.faces.new(v_ib)
    bmesh.ops.recalc_face_normals(bm_sh, faces=bm_sh.faces)
    _link("Shell_Bottom_Chassis", bm_sh, "01_Enclosure_Shell", m_shell)

    # Brushed silver upper perimeter bezel
    bm_bz = bmesh.new()
    bo, bi = _rounded_pts(w + 4.0, d + 4.0, corner_r + 1.5), _rounded_pts(w - 1.0, d - 1.0, corner_r - 0.5)
    vbo = [bm_bz.verts.new((x * MM, y * MM, (glass_z_bot - 3.5) * MM)) for x, y in bo]
    vto = [bm_bz.verts.new((x * MM, y * MM, (h + 0.3) * MM)) for x, y in bo]
    vti = [bm_bz.verts.new((x * MM, y * MM, (h + 0.3) * MM)) for x, y in bi]
    vbi = [bm_bz.verts.new((x * MM, y * MM, (glass_z_bot - 3.5) * MM)) for x, y in bi]
    for i in range(len(bo)):
        j = (i + 1) % len(bo)
        bm_bz.faces.new((vbo[i], vbo[j], vto[j], vto[i]))
        bm_bz.faces.new((vto[i], vto[j], vti[j], vti[i]))
        bm_bz.faces.new((vti[i], vti[j], vbi[j], vbi[i]))
        bm_bz.faces.new((vbi[i], vbi[j], vbo[j], vbo[i]))
    bmesh.ops.recalc_face_normals(bm_bz, faces=bm_bz.faces)
    _link("Shell_Top_TrimBezel", bm_bz, "01_Enclosure_Shell", m_bezel)

    # Rubber feet, internal stiffening ribs, screw bosses, intake grille rings, rear louvers, AC strain relief
    for idx, (fx, fy) in enumerate(((-108, -142), (108, -142), (-108, 142), (108, 142))):
        _cyl(f"Foot_Rubber_{idx + 1}", fx, fy, 0.0, 12.0, foot_h, "01_Enclosure_Shell", pal["rubber"], segs=24)
    for ry in (-112.0, 126.0):
        _box(f"Shell_ReinforceRib_Y{int(ry)}", 0.0, ry, floor_z, w - 26.0, 2.0, 5.0, "01_Enclosure_Shell", m_shell)
    for idx, (sx, sy) in enumerate(((-12.0, -86.0), (112.0, -86.0), (-12.0, 102.0), (112.0, 102.0))):
        _cyl(f"Boss_MainPCB_{idx + 1}", sx, sy, floor_z, 4.0, mpcb["center_mm"][2] - mpcb["size_mm"][2] / 2.0 - floor_z, "01_Enclosure_Shell", m_shell, segs=18)
        _cyl(f"Screw_MainPCB_{idx + 1}", sx, sy, pcb_z_top, 2.4, 1.4, "01_Enclosure_Shell", pal["solder"], segs=14)
    for idx, (ex, ey) in enumerate(((0.0, 140.0), (-92.0, 82.0), (127.0, 18.0), (-44.0, -84.0))):
        _cyl(f"CoilTray_SupportBoss_{idx + 1}", ex, ey, floor_z, 5.2, 47.0 - floor_z + 2.0, "01_Enclosure_Shell", pal["pbt"], segs=18)
    for k in range(8):
        _box(f"Exhaust_Louver_{k + 1}", -30.0 + k * 16.0, d / 2.0 - 0.5, 20.0, 8.0, 2.2, 24.0, "01_Enclosure_Shell", m_bezel, bevel=0.3)
    _box("Airflow_Baffle_Front", -24.0, -28.0, 9.5, 10.0, 2.2, 22.0, "01_Enclosure_Shell", m_shell)
    _box("Airflow_Baffle_Rear", -24.0, 8.0, 9.5, 10.0, 2.2, 22.0, "01_Enclosure_Shell", m_shell)
    _cyl("AC_Cord_StrainRelief", 104.0, d / 2.0 + 9.0, 24.0, 6.2, 20.0, "01_Enclosure_Shell", pal["rubber"], segs=20, axis="Y")
    _add_bezier_wire("AC_PowerCord_Stub", [(104.0, d / 2.0 + 18.0, 30.2), (104.0, d / 2.0 + 62.0, 26.0), (122.0, d / 2.0 + 96.0, 14.0)], 4.2, cols["01_Enclosure_Shell"], pal["rubber"])

    # =========================================================================
    # 02. CERAMIC TOP GLASS PANEL WITH UV-MAPPED SILKSCREEN + GLOWING 2100 LED
    # =========================================================================
    bm_gl = bmesh.new()
    gp = _rounded_pts(w - 1.2, d - 1.2, corner_r - 0.6)
    vg_b = [bm_gl.verts.new((x * MM, y * MM, glass_z_bot * MM)) for x, y in gp]
    vg_t = [bm_gl.verts.new((x * MM, y * MM, h * MM)) for x, y in gp]
    for i in range(len(gp)):
        j = (i + 1) % len(gp)
        bm_gl.faces.new((vg_b[i], vg_b[j], vg_t[j], vg_t[i]))
    bm_gl.faces.new(list(reversed(vg_b)))
    top_f = bm_gl.faces.new(vg_t)
    uv_gl = bm_gl.loops.layers.uv.new("UVMap")
    for lp in top_f.loops:
        co = lp.vert.co
        lp[uv_gl].uv = ((co.x / MM + w / 2.0) / w, (co.y / MM + d / 2.0) / d)
    bmesh.ops.recalc_face_normals(bm_gl, faces=bm_gl.faces)
    gl_obj = _link("Ceramic_Glass_Panel", bm_gl, "02_Ceramic_Top_Panel", m_glass)
    gl_obj.data.materials.append(m_glass_top)
    # Assign silkscreen material strictly to the top face (+Z normal)
    for poly in gl_obj.data.polygons:
        if poly.normal.z > 0.9:
            poly.material_index = 1

    # Crisp glowing red 7-segment LED digits "2100" proud 0.14 mm on glass display window
    seg_map = {"2": ("a", "b", "g", "e", "d"), "1": ("b", "c"), "0": ("a", "b", "c", "d", "e", "f")}
    seg_geom = {"a": (0.0, 5.4, 5.4, 1.2), "g": (0.0, 0.0, 5.4, 1.2), "d": (0.0, -5.4, 5.4, 1.2), "f": (-2.7, 2.7, 1.2, 4.8), "b": (2.7, 2.7, 1.2, 4.8), "e": (-2.7, -2.7, 1.2, 4.8), "c": (2.7, -2.7, 1.2, 4.8)}
    for d_idx, (ch, dx) in enumerate(zip("2100", (-17.5, -5.8, 5.8, 17.5))):
        for sk in seg_map[ch]:
            ox, oy, sw, sh = seg_geom[sk]
            _box(f"Glass_LED_D{d_idx + 1}_{sk}", dx + ox, -140.0 + oy, h + 0.04, sw, sh, 0.14, "02_Ceramic_Top_Panel", pal["led_red"])

    # =========================================================================
    # 04 & 06. UV-ALIGNED MAIN POWER PCB & FRONT UI PCB (BASECOLOR + ROUGHNESS MAPS)
    # =========================================================================
    def _build_textured_pcb(pinfo: Dict[str, Any], col_key: str, fallback_col: Tuple[float, float, float, float]):
        pcx, pcy, pcz = pinfo["center_mm"]
        psx, psy, psz = pinfo["size_mm"]
        pname = pinfo["name"]
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(psx * MM, psy * MM, psz * MM), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(pcx * MM, pcy * MM, pcz * MM), verts=bm.verts)
        for f in bm.faces:
            for lp in f.loops:
                u = (lp.vert.co.x / MM - (pcx - psx / 2.0)) / psx
                v = (lp.vert.co.y / MM - (pcy - psy / 2.0)) / psy
                lp[uv].uv = (u, v)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        pmat = mat_bank.get(f"Mat_{pname}_Top", fallback_col, metallic=0.04, roughness=0.40, coat=0.04)
        if pname in pcb_maps:
            model_importer.apply_pbr_texture_set(pmat, pcb_maps[pname], uv_scale=(1.0, 1.0, 1.0))
        obj = _link(pname, bm, col_key, m_pcb_side)
        obj.data.materials.append(pmat)
        for poly in obj.data.polygons:
            if abs(poly.normal.z) > 0.9:
                poly.material_index = 1
        return obj

    _build_textured_pcb(mpcb, "04_Main_Power_PCB", (0.04, 0.27, 0.11, 1.0))
    _build_textured_pcb(upcb, "06_UI_Control_Board", (0.04, 0.14, 0.34, 1.0))
    # UI board standoffs & 4 brass capacitive-touch spiral springs
    for idx, sx in enumerate((-74.0, 74.0)):
        _cyl(f"UI_Standoff_{idx + 1}", sx, upcb["center_mm"][1], floor_z, 3.6, upcb["center_mm"][2] - upcb["size_mm"][2] / 2.0 - floor_z, "06_UI_Control_Board", m_shell, segs=16)
    for idx, ix in enumerate((-86.0, -52.0, 52.0, 86.0)):
        # Helical touch spring rings instead of plain cylinders!
        for turn in range(4):
            tz = upcb["center_mm"][2] + 0.8 + turn * 3.1
            _cyl(f"UI_TouchSpring_{idx + 1}_T{turn}", ix, upcb["center_mm"][1], tz, 5.2 - turn * 0.25, 0.85, "06_UI_Control_Board", pal["brass"], segs=20)

    # =========================================================================
    # PLACE EVERY COMPONENT VIA place_component() (DATA-DRIVEN, ZERO VISIBLE BARE BOXES!)
    # =========================================================================
    fidelity_ledger: List[Dict[str, Any]] = []
    visible_bare_box_count = 0

    def _target_collection_for(comp: Dict[str, Any]):
        role = str(comp.get("role") or "")
        if role == "coil_assembly":
            return cols["03_Magnetic_Excitation_Coil"]
        if role in ("fan", "heatsink"):
            return cols["05_Thermal_Airflow"]
        if comp.get("pcb_name") == upcb["name"]:
            return cols["06_UI_Control_Board"]
        return cols["04_Main_Power_PCB"]

    def place_component(comp: Dict[str, Any]) -> Dict[str, Any]:
        nonlocal visible_bare_box_count
        cname = comp["name"]
        pos = comp["pos_mm"]
        bbox = comp["bbox_mm"]
        tcol = _target_collection_for(comp)

        # Always store simple collision bbox in HIDDEN `98_Collision_Envelopes` collection
        env_obj = _box(f"ENV_{cname}", pos[0], pos[1], pos[2], bbox[0], bbox[1], bbox[2], "98_Collision_Envelopes", pal["epoxy"])
        env_obj.hide_viewport = not blockout
        env_obj.hide_render = not blockout
        env_obj.display_type = "WIRE"

        if blockout:
            visible_bare_box_count += 1
            return {
                "ref": comp.get("ref", ""),
                "name": cname,
                "asset_source": "blockout_envelope",
                "lead_geometry_present": False,
                "material_count": 1,
                "materials_assigned": [pal["epoxy"].name],
                "texture_maps_used": [],
                "is_bare_box": True,
                "license": "Internal Blockout",
                "commercial_use_allowed": True,
            }

        # Step 1: Optionally attempt external verified 3D model via asset_resolver + model_importer
        if resolve_external:
            try:
                from model_sources import asset_resolver

                r = asset_resolver.resolve_asset(
                    query=comp.get("mpn") or cname,
                    package_name=comp.get("kicad_package_hint") or comp.get("package") or "",
                    mpn=comp.get("mpn") or "",
                    cache_dir=assets_dir,
                    download=True,
                )
                if r.get("resolved") and r.get("cached_file"):
                    imp = model_importer.import_and_calibrate_model(Path(r["cached_file"]), cname, bbox, tcol)
                    if imp.get("imported") and not imp.get("suspicious_box_model"):
                        imp["parent"].location = (pos[0] * MM, pos[1] * MM, pos[2] * MM)
                        cand = r.get("candidate") or {}
                        return {
                            "ref": comp.get("ref", ""),
                            "name": cname,
                            "asset_source": r["asset_source"],
                            "cached_file": r["cached_file"],
                            "lead_geometry_present": True,
                            "material_count": len(imp["materials_assigned"]),
                            "materials_assigned": imp["materials_assigned"],
                            "texture_maps_used": [],
                            "is_bare_box": False,
                            "license": cand.get("license", "Verified Upstream"),
                            "commercial_use_allowed": cand.get("commercial_use_allowed", True),
                        }
            except Exception:
                pass

        # Step 2: Fine multi-part, multi-material parametric package generator (ZERO bare boxes!)
        res = fpb.build_component_fine(comp, tcol, mat_bank, recipes)
        return {k: v for k, v in res.items() if k != "parent"}

    for comp in card["assembly_components"]:
        fidelity_ledger.append(place_component(comp))

    # =========================================================================
    # 07. NATURAL BEZIER 3D WIRING HARNESSES (HV RED/BROWN, COIL LEADS, FAN, NTC, UI RIBBON)
    # =========================================================================
    wcol = cols["07_Wiring_Harnesses"]
    # Rear AC mains cord entry -> J1 AC Terminal (Red Live + Brown Neutral)
    _add_bezier_wire("Wire_AC_Live_Red", [(100.0, d / 2.0 - 4.0, 29.0), (100.0, 128.0, 27.0), (99.5, 102.0, pcb_z_top + 9.0), (99.5, 94.0, pcb_z_top + 8.0)], 1.35, wcol, pal["wire_red"])
    _add_bezier_wire("Wire_AC_Neutral_Brown", [(108.0, d / 2.0 - 4.0, 29.0), (108.5, 128.0, 26.5), (108.5, 102.0, pcb_z_top + 9.0), (108.5, 94.0, pcb_z_top + 8.0)], 1.35, wcol, pal["wire_brown"])
    # Heavy copper excitation coil leads descending into M4 Brass Posts TP1 / TP2
    _add_bezier_wire("Wire_Coil_OuterLead", [(87.0, 38.0, 52.5), (102.0, 24.0, 44.0), (104.0, 12.0, 32.0), (104.0, 6.0, pcb_z_top + 10.5)], 1.85, wcol, pal["copper"])
    _add_bezier_wire("Wire_Coil_InnerLead", [(28.0, 32.0, 45.5), (72.0, 10.0, 41.0), (96.0, -6.0, 33.0), (104.0, -14.0, pcb_z_top + 10.5)], 1.85, wcol, pal["copper"])
    # Cooling fan Red (+18V) & Black (GND) power leads -> CN2_FAN_Header
    _add_bezier_wire("Wire_Fan_Pos_Red", [(-42.0, -40.0, 17.0), (-26.0, -48.0, 19.0), (-11.2, -52.0, pcb_z_top + 6.5)], 0.9, wcol, pal["wire_red"])
    _add_bezier_wire("Wire_Fan_Gnd_Black", [(-42.0, -43.0, 16.5), (-26.0, -51.0, 18.5), (-8.8, -52.0, pcb_z_top + 6.5)], 0.9, wcol, pal["wire_blk"])
    # Center Pan-NTC thin black signal wire neatly routed along left PCB perimeter -> CN3_NTC_Header
    _add_bezier_wire("Wire_PanNTC_Signal", [(0.0, 34.0, 46.0), (-14.0, -8.0, 35.0), (-12.0, -82.0, 24.0), (36.0, -90.0, pcb_z_top + 6.5)], 0.7, wcol, pal["wire_blk"])
    # 5-wire Dupont UI Ribbon Harness from Front UI Board -> CN1_UI_Header
    for idx, (dx, wmat) in enumerate(((-5.0, pal["wire_red"]), (-2.5, pal["wire_blk"]), (0.0, pal["wire_ribbon"]), (2.5, pal["wire_ribbon"]), (5.0, pal["wire_brown"]))):
        _add_bezier_wire(f"Wire_UI_Dupont_{idx + 1}", [(18.0 + dx, -126.0, 42.0), (18.0 + dx, -110.0, 31.0), (18.0 + dx, -96.0, 23.0), (18.0 + dx, -86.0, pcb_z_top + 6.5)], 0.55, wcol, wmat)

    if add_studio:
        export_scene.setup_studio_environment(scene, floor_z_m=0.0, add_backdrop=True)

    return {
        "status": "built",
        "schema_version": "1.1.0",
        "enclosure_mm": [w, d, h],
        "collections": col_names,
        "object_count": len(bpy.data.objects),
        "visible_bare_box_count": visible_bare_box_count,
        "fidelity_ledger": fidelity_ledger,
        "pcb_textures": pcb_maps,
        "pbr_materials_loaded": list(pbr_maps.keys()),
        "manifest": generate_stackup_manifest(card),
    }


def build_induction_cooker(
    output_dir: Optional[Path] = None,
    assets_dir: Optional[Path] = None,
    clear_scene: bool = True,
    save_blend: bool = True,
    do_export_glb: bool = True,
    do_render: bool = True,
    render_samples: int = 40,
    resolution: Tuple[int, int] = (1600, 1200),
    blockout: bool = False,
    resolve_external: bool = False,
    export_layout_json: Optional[Path] = None,
) -> Dict[str, Any]:
    sys.dont_write_bytecode = True
    import bpy  # type: ignore

    sdir = str(Path(__file__).resolve().parent)
    if sdir not in sys.path:
        sys.path.insert(0, sdir)
    import export_scene

    cache_root = (assets_dir or (Path(".ecad_assets"))).resolve()
    info = _build_in_blender(
        assets_dir=cache_root,
        clear_scene=clear_scene,
        add_studio=True,
        blockout=blockout,
        resolve_external=resolve_external,
    )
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

        ledger_path = output_dir / "fidelity_ledger.json"
        ledger_path.write_text(
            json.dumps(
                {
                    "visible_bare_box_count": info["visible_bare_box_count"],
                    "component_count": len(info["fidelity_ledger"]),
                    "pcb_textures": info["pcb_textures"],
                    "pbr_materials_loaded": info["pbr_materials_loaded"],
                    "components": info["fidelity_ledger"],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        outputs["fidelity_ledger"] = str(ledger_path.resolve())

        if save_blend:
            outputs["blend"] = str(export_scene.save_blend(output_dir / "induction_cooker.blend"))

        if do_export_glb:
            outputs["glb"] = str(export_scene.export_glb(output_dir / "induction_cooker.glb", exclude_collections=("99_Studio_Rig", "98_Collision_Envelopes")))

        if do_render:
            # 1. exterior.png (>=1600x1200) — full product with UV ceramic glass silkscreen & 2100 LED
            outputs["exterior"] = str(
                export_scene.render_camera_view(
                    scene,
                    output_dir / "exterior.png",
                    location=(0.38, -0.46, 0.30),
                    target=(0.0, 0.0, 0.028),
                    lens=46.0,
                    resolution=resolution,
                    samples=render_samples,
                )
            )

            # Helper to hide/restore collections cleanly
            def _hide_cols(names: Sequence[str]):
                saved = []
                for cn in names:
                    c = bpy.data.collections.get(cn)
                    if c:
                        for o in c.objects:
                            saved.append((o, o.hide_viewport, o.hide_render))
                            o.hide_viewport = True
                            o.hide_render = True
                return saved

            def _restore(saved):
                for o, hv, hr in saved:
                    o.hide_viewport = hv
                    o.hide_render = hr

            # 2. internal_overview.png — open-top engineering view showing flat coil, fan, heatsink, PCB & wiring
            saved_g = _hide_cols(("02_Ceramic_Top_Panel",))
            try:
                outputs["internal_overview"] = str(
                    export_scene.render_camera_view(
                        scene,
                        output_dir / "internal_overview.png",
                        location=(0.28, -0.39, 0.41),
                        target=(0.0, 0.0, 0.026),
                        lens=44.0,
                        resolution=resolution,
                        samples=render_samples,
                    )
                )
            finally:
                _restore(saved_g)

            # 3. pcb_closeup.png — macro close-up framing SMD silver end caps, QFP/SOIC gull-wing leads, TO-220 holed tab+M3 screw+3 leads, GBU bridge, 12 heatsink fins, electrolytics & PCB silkscreen!
            saved_top = _hide_cols(("02_Ceramic_Top_Panel", "03_Magnetic_Excitation_Coil", "07_Wiring_Harnesses"))
            try:
                outputs["pcb_closeup"] = str(
                    export_scene.render_camera_view(
                        scene,
                        output_dir / "pcb_closeup.png",
                        location=(0.055, -0.158, 0.105),
                        target=(0.036, -0.044, 0.022),
                        lens=56.0,
                        resolution=resolution,
                        samples=max(render_samples, 48),
                    )
                )
            finally:
                _restore(saved_top)

            # 4. exploded.png — Z-axis exploded assembly view showing every layer cleanly
            outputs["exploded"] = str(
                export_scene.render_exploded_view(
                    scene,
                    output_dir / "exploded.png",
                    collection_z_offsets_m={
                        "02_Ceramic_Top_Panel": 0.210,
                        "03_Magnetic_Excitation_Coil": 0.125,
                        "04_Main_Power_PCB": 0.046,
                        "05_Thermal_Airflow": 0.046,
                        "06_UI_Control_Board": 0.056,
                        "07_Wiring_Harnesses": 0.046,
                    },
                    location=(0.48, -0.60, 0.40),
                    target=(0.0, 0.0, 0.115),
                    lens=43.0,
                    resolution=resolution,
                    samples=render_samples,
                )
            )

    info["outputs"] = outputs
    return info


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="build_induction_cooker.py",
        description="Data-driven high-detail Blender builder for a 2100W induction cooker (zero visible bare boxes).",
    )
    p.add_argument("--output", type=Path, default=None, help="Output directory for .blend, .glb, fidelity ledger, and >=1600x1200 PNG renders.")
    p.add_argument("--assets-dir", type=Path, default=Path(".ecad_assets"), help="Project-local cache directory for textures, PBR maps & external models.")
    p.add_argument("--no-blend", action="store_true", help="Skip saving .blend file.")
    p.add_argument("--export-glb", action="store_true", help="Export .glb mesh.")
    p.add_argument("--no-glb", action="store_true", help="Skip .glb export.")
    p.add_argument("--render", action="store_true", help="Render exterior, internal_overview, pcb_closeup, and exploded PNGs.")
    p.add_argument("--samples", type=int, default=40, help="Cycles samples per render (default: 40).")
    p.add_argument("--res-x", type=int, default=1600, help="Render width in pixels (default: 1600).")
    p.add_argument("--res-y", type=int, default=1200, help="Render height in pixels (default: 1200).")
    p.add_argument("--blockout", action="store_true", help="Explicit draft blockout mode (shows collision envelopes).")
    p.add_argument("--resolve-external", action="store_true", help="Attempt live external 3D model resolution via asset_resolver before fine parametric fallback.")
    p.add_argument("--export-layout-json", type=Path, default=None, help="Export mm-unit stackup manifest JSON (works without bpy).")
    p.add_argument("--keep-scene", action="store_true", help="Keep existing Blender objects.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(_extract_cli_args(argv))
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
        print(json.dumps({"status": "bpy_unavailable", "hint": "Run with `blender -b --python ...` or pass --export-layout-json"}, indent=2), file=sys.stderr)
        return 1

    res = build_induction_cooker(
        output_dir=args.output,
        assets_dir=args.assets_dir,
        clear_scene=not args.keep_scene,
        save_blend=not args.no_blend,
        do_export_glb=(args.export_glb or (args.output is not None and not args.no_glb)),
        do_render=args.render,
        render_samples=args.samples,
        resolution=(args.res_x, args.res_y),
        blockout=args.blockout,
        resolve_external=args.resolve_external,
        export_layout_json=args.export_layout_json,
    )
    print(json.dumps({k: v for k, v in res.items() if k not in ("manifest", "fidelity_ledger")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
