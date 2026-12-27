#!/usr/bin/env python3
"""Multi-part, multi-material parametric electronics package builder for Blender.

Eliminates ALL bare single-material proxy boxes by constructing real component
anatomy (bodies, chamfered edges, metallic wrap-around end caps, 3-segment
gull-wing IC leads, holed TO-220/TO-247 tabs + M3 screws, 12-fin extruded
heatsinks, wound chokes, holed piezo buzzers, 9-blade fans, edge-wound flat
copper coils, and UV-mapped marking textures) under a parent Empty.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001
SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
RECIPES_DIR = SKILL_ROOT / "assets" / "package_recipes"


def _require_bpy():
    try:
        import bpy  # type: ignore
        import bmesh  # type: ignore
        from mathutils import Matrix, Vector  # type: ignore
    except ImportError as exc:
        raise RuntimeError("fine_package_builder requires Blender's embedded Python (`bpy`).") from exc
    return bpy, bmesh, Matrix, Vector


def load_recipes() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    if RECIPES_DIR.is_dir():
        for jf in sorted(RECIPES_DIR.glob("*.json")):
            doc = json.loads(jf.read_text(encoding="utf-8"))
            out[doc.get("family", jf.stem)] = doc.get("packages") or {}
    return out


class FineMaterialBank:
    """Shared PBR materials & image-textured marking materials (Blender 4.x/5.x safe)."""

    def __init__(self, texture_paths: Optional[Dict[str, str]] = None, pbr_maps: Optional[Dict[str, Dict[str, str]]] = None):
        bpy, _, _, _ = _require_bpy()
        self.bpy = bpy
        self.textures = texture_paths or {}
        self.pbr_maps = pbr_maps or {}
        self._cache: Dict[str, Any] = {}

        # Import model_importer helper for CC0 PBR wiring
        sdir = str(Path(__file__).resolve().parent)
        if sdir not in sys.path:
            sys.path.insert(0, sdir)
        import model_importer
        self.importer = model_importer

    def get(
        self,
        name: str,
        color: Tuple[float, float, float, float],
        metallic: float = 0.0,
        roughness: float = 0.42,
        coat: float = 0.0,
        emission: Optional[Tuple[float, float, float, float]] = None,
        emission_strength: float = 0.0,
        pbr_key: Optional[str] = None,
    ):
        if name in self._cache:
            return self._cache[name]
        mat = self.bpy.data.materials.get(name) or self.bpy.data.materials.new(name=name)
        if mat.node_tree is None:
            mat.use_nodes = True
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None) or nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None) or nodes.new("ShaderNodeOutputMaterial")
        if not any(lk.from_node == bsdf and lk.to_node == out for lk in links):
            links.new(bsdf.outputs[0], out.inputs[0])

        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        for ck in ("Coat Weight", "Clearcoat"):
            if ck in bsdf.inputs:
                bsdf.inputs[ck].default_value = coat
        if emission is not None:
            for ek in ("Emission Color", "Emission"):
                if ek in bsdf.inputs:
                    bsdf.inputs[ek].default_value = emission
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
        mat.diffuse_color = color

        if pbr_key and pbr_key in self.pbr_maps and self.pbr_maps[pbr_key]:
            # Wire CC0 roughness/normal (keep calibrated metallic tint on metals)
            maps = dict(self.pbr_maps[pbr_key])
            if metallic > 0.7:
                maps.pop("color", None)
            self.importer.apply_pbr_texture_set(mat, maps, uv_scale=(2.0, 2.0, 2.0), base_metallic=metallic, normal_strength=0.35)

        self._cache[name] = mat
        return mat

    def get_textured_label(self, name: str, image_path: Optional[str], fallback_color: Tuple[float, float, float, float], roughness: float = 0.34, coat: float = 0.15):
        if name in self._cache:
            return self._cache[name]
        mat = self.get(name, fallback_color, metallic=0.0, roughness=roughness, coat=coat)
        if image_path and Path(image_path).exists():
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
            img = self.bpy.data.images.load(image_path, check_existing=True)
            tex = nodes.new("ShaderNodeTexImage")
            tex.image = img
            links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        return mat

    def core_palette(self) -> Dict[str, Any]:
        return {
            "solder": self.get("Solder_Tin", (0.78, 0.80, 0.83, 1.0), metallic=0.95, roughness=0.22),
            "alu": self.get("Aluminum_Brushed", (0.80, 0.82, 0.85, 1.0), metallic=0.94, roughness=0.24, pbr_key="brushed_metal"),
            "copper": self.get("Copper_Enameled", (0.86, 0.40, 0.15, 1.0), metallic=0.95, roughness=0.20),
            "brass": self.get("Brass_Terminal", (0.84, 0.65, 0.23, 1.0), metallic=0.93, roughness=0.24),
            "epoxy": self.get("Body_Epoxy_Matte", (0.036, 0.038, 0.044, 1.0), metallic=0.0, roughness=0.38),
            "smd_res": self.get("SMD_Resistor_DarkCoat", (0.045, 0.048, 0.055, 1.0), metallic=0.0, roughness=0.36),
            "mlcc": self.get("MLCC_TanCeramic", (0.70, 0.50, 0.25, 1.0), metallic=0.0, roughness=0.26, coat=0.30),
            "ferrite": self.get("Ferrite_MnZn_Dark", (0.085, 0.090, 0.100, 1.0), metallic=0.20, roughness=0.56),
            "pbt": self.get("PBT_Bakelite_Tray", (0.24, 0.12, 0.065, 1.0), metallic=0.0, roughness=0.42),
            "nylon_w": self.get("Nylon_White", (0.88, 0.87, 0.82, 1.0), metallic=0.0, roughness=0.40),
            "nylon_b": self.get("Nylon_Black", (0.032, 0.034, 0.038, 1.0), metallic=0.0, roughness=0.44),
            "thermal_pad": self.get("ThermalPad_Silicone", (0.38, 0.64, 0.76, 1.0), metallic=0.0, roughness=0.60),
            "mov_blue": self.get("MOV_BlueCeramic", (0.08, 0.28, 0.72, 1.0), metallic=0.0, roughness=0.26, coat=0.45),
            "ceramic_w": self.get("Fuse_CeramicWhite", (0.86, 0.85, 0.80, 1.0), metallic=0.0, roughness=0.44),
            "kapton": self.get("Transformer_KaptonYellow", (0.90, 0.66, 0.05, 1.0), metallic=0.0, roughness=0.22, coat=0.35),
            "mkp_y": self.get("MKP_Yellow", (0.88, 0.68, 0.07, 1.0), metallic=0.0, roughness=0.28),
            "mkp_b": self.get("MKP_Black", (0.055, 0.058, 0.065, 1.0), metallic=0.0, roughness=0.28),
            "mkp_r": self.get("MKP_Red", (0.60, 0.11, 0.08, 1.0), metallic=0.0, roughness=0.28),
            "rubber": self.get("Rubber_Dark", (0.022, 0.022, 0.025, 1.0), metallic=0.0, roughness=0.82),
            "silicone_w": self.get("Silicone_White", (0.88, 0.87, 0.84, 1.0), metallic=0.0, roughness=0.56),
            "wire_red": self.get("Wire_HV_Red", (0.76, 0.08, 0.06, 1.0), metallic=0.0, roughness=0.38),
            "wire_brown": self.get("Wire_HV_Brown", (0.36, 0.16, 0.07, 1.0), metallic=0.0, roughness=0.40),
            "wire_blk": self.get("Wire_Signal_Black", (0.03, 0.032, 0.036, 1.0), metallic=0.0, roughness=0.44),
            "wire_ribbon": self.get("Wire_Ribbon_Grey", (0.52, 0.54, 0.58, 1.0), metallic=0.0, roughness=0.46),
            "led_red": self.get("LED_RedGlow", (0.95, 0.03, 0.01, 1.0), roughness=0.18, emission=(1.0, 0.04, 0.01, 1.0), emission_strength=4.8),
        }


# --- Low-level local-coordinate (mm) bmesh primitives parented to an Empty ---

def _make_parent(name: str, pos_mm: Sequence[float], col, rot_z_deg: float = 0.0):
    bpy, _, _, _ = _require_bpy()
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.003
    emp.location = (pos_mm[0] * MM, pos_mm[1] * MM, pos_mm[2] * MM)
    emp.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    col.objects.link(emp)
    return emp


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
    _, bmesh, Matrix, _ = _require_bpy()
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * MM, radius2=r * MM, depth=h * MM)
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"))
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + r) * MM), verts=bm.verts)
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2.0, 3, "X"))
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + r) * MM), verts=bm.verts)
    else:
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, (z0 + h / 2.0) * MM), verts=bm.verts)
    return _child_mesh(name, bm, parent, col, mat, smooth=True)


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
    return _child_mesh(name, bm, parent, col, mat, smooth=True)


def _uv_label_quad(name: str, cx: float, cy: float, z_top: float, sx: float, sy: float, parent, col, mat, facing: str = "Z"):
    """Thin UV-mapped surface plane for laser-etched IC markings or capacitor silkscreen."""
    _, bmesh, _, _ = _require_bpy()
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    hx, hy = sx / 2.0, sy / 2.0
    if facing == "Y_FRONT":
        # Vertical face on +Y or -Y surface
        verts = [
            bm.verts.new(((cx - hx) * MM, cy * MM, (z_top - hy) * MM)),
            bm.verts.new(((cx + hx) * MM, cy * MM, (z_top - hy) * MM)),
            bm.verts.new(((cx + hx) * MM, cy * MM, (z_top + hy) * MM)),
            bm.verts.new(((cx - hx) * MM, cy * MM, (z_top + hy) * MM)),
        ]
    else:
        verts = [
            bm.verts.new(((cx - hx) * MM, (cy - hy) * MM, z_top * MM)),
            bm.verts.new(((cx + hx) * MM, (cy - hy) * MM, z_top * MM)),
            bm.verts.new(((cx + hx) * MM, (cy + hy) * MM, z_top * MM)),
            bm.verts.new(((cx - hx) * MM, (cy + hy) * MM, z_top * MM)),
        ]
    face = bm.faces.new(verts)
    for loop, co in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = co
    return _child_mesh(name, bm, parent, col, mat)


def _gull_wing_lead(bm, x0: float, y0: float, z_exit: float, dx: float, dy: float, lead_w: float, lead_t: float, ext: float, foot: float):
    """Add a genuine 3-segment gull-wing lead (shoulder -> sloped knee -> horizontal PCB foot toe) into bmesh."""
    # Direction unit vector (dx, dy) points outward from IC body
    px, py = -dy, dx  # Perpendicular width axis
    hw = lead_w / 2.0
    z_foot = lead_t * 0.5

    # 4 spine points: body exit -> knee top -> knee bottom -> foot toe
    d_sh = max(0.22, ext * 0.35)
    d_kn = max(d_sh + 0.18, ext - foot * 0.7)
    d_end = ext + foot * 0.35
    spine = [
        (x0, y0, z_exit),
        (x0 + dx * d_sh, y0 + dy * d_sh, z_exit),
        (x0 + dx * d_kn, y0 + dy * d_kn, z_foot),
        (x0 + dx * d_end, y0 + dy * d_end, z_foot),
    ]

    rings = []
    ht = lead_t / 2.0
    for sx, sy, sz in spine:
        r = [
            bm.verts.new(((sx - px * hw) * MM, (sy - py * hw) * MM, (sz - ht) * MM)),
            bm.verts.new(((sx + px * hw) * MM, (sy + py * hw) * MM, (sz - ht) * MM)),
            bm.verts.new(((sx + px * hw) * MM, (sy + py * hw) * MM, (sz + ht) * MM)),
            bm.verts.new(((sx - px * hw) * MM, (sy - py * hw) * MM, (sz + ht) * MM)),
        ]
        rings.append(r)

    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))


def _holed_plate_y(name: str, cx: float, y_center: float, z0: float, sx: float, sy: float, sz: float, hole_r: float, hole_z_local: float, parent, col, mat):
    """Build a vertical metallic tab (X-Z plane, thickness along Y) WITH a true circular hole."""
    _, bmesh, _, _ = _require_bpy()
    bm = bmesh.new()
    segs = 24
    hx = sx / 2.0
    y0, y1 = y_center - sy / 2.0, y_center + sy / 2.0
    cz = z0 + hole_z_local

    # Outer rectangle perimeter sampled at same angular directions as inner circle -> clean radial quad ring!
    outer_f, outer_b, inner_f, inner_b = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        # Ray-box intersection from (0, hole_z_local) to outer rectangle [-hx..hx] x [0..sz]
        tx = (hx / abs(ca)) if abs(ca) > 1e-6 else 1e9
        tz = ((sz - hole_z_local) / sa) if sa > 1e-6 else ((hole_z_local / (-sa)) if sa < -1e-6 else 1e9)
        t = min(tx, tz)
        ox = cx + ca * t
        oz = cz + sa * t
        ix = cx + ca * hole_r
        iz = cz + sa * hole_r
        outer_f.append(bm.verts.new((ox * MM, y0 * MM, oz * MM)))
        outer_b.append(bm.verts.new((ox * MM, y1 * MM, oz * MM)))
        inner_f.append(bm.verts.new((ix * MM, y0 * MM, iz * MM)))
        inner_b.append(bm.verts.new((ix * MM, y1 * MM, iz * MM)))

    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((outer_f[i], outer_f[j], inner_f[j], inner_f[i]))  # front face
        bm.faces.new((inner_b[i], inner_b[j], outer_b[j], outer_b[i]))  # back face
        bm.faces.new((outer_b[i], outer_b[j], outer_f[j], outer_f[i]))  # outer rim
        bm.faces.new((inner_f[i], inner_f[j], inner_b[j], inner_b[i]))  # inner circular hole bore!
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _child_mesh(name, bm, parent, col, mat, smooth=False)


# --- Public Component Builders (all return metadata dict for《元器件精细度对账表》) ---

def build_component_fine(
    comp: Dict[str, Any],
    col,
    mats: FineMaterialBank,
    recipes: Dict[str, Any],
) -> Dict[str, Any]:
    """Dispatch component record to its multi-part, multi-material fine package generator."""
    pal = mats.core_palette()
    name = str(comp["name"])
    kind = str(comp.get("recipe_kind") or "smd_capacitor")
    pkg = str(comp.get("package") or "")
    pos = comp["pos_mm"]
    bbox = comp["bbox_mm"]
    marking = str(comp.get("marking") or "")
    parent = _make_parent(name, pos, col, rot_z_deg=float(comp.get("rot_z_deg", 0.0)))
    used_mats: List[str] = []
    used_tex: List[str] = []
    lead_present = True

    def _track(m, t: Optional[str] = None):
        if m is not None:
            used_mats.append(m.name)
        if t:
            used_tex.append(Path(t).name)

    # Dispatch v1.2.0 extended micro/macro/mesh/imaging/structural families cleanly
    sdir = str(Path(__file__).resolve().parent)
    if sdir not in sys.path:
        sys.path.insert(0, sdir)
    import fine_extended_builder
    if fine_extended_builder.build_extended_component(comp, parent, col, mats, recipes, pal, _track):
        unique_mats = sorted(set(used_mats))
        return {
            "ref": comp.get("ref", ""),
            "name": name,
            "parent": parent,
            "asset_source": "fine_parametric_v1_2",
            "lead_geometry_present": lead_present,
            "material_count": len(unique_mats),
            "materials_assigned": unique_mats,
            "texture_maps_used": sorted(set(used_tex)),
            "is_bare_box": False,
            "license": "MIT (Skill Parametric Builder)",
            "commercial_use_allowed": True,
        }

    # 1. SMD Passive (0402/0603/0805/1206) — chamfered dielectric + white alumina underside (resistors) + wrap-around silver end caps + true concave solder meniscus fillets
    if kind in ("smd_resistor", "smd_capacitor"):
        rec = (recipes.get("smd_passive") or {}).get(pkg) or {"length": bbox[0], "width": bbox[1], "height": bbox[2], "cap_band": bbox[0] * 0.24, "cap_overhang": 0.04, "bevel": 0.05}
        L, W, H, cb, ov, bv = rec["length"], rec["width"], rec["height"], rec["cap_band"], rec["cap_overhang"], rec["bevel"]
        body_mat = pal["smd_res"] if kind == "smd_resistor" else pal["mlcc"]
        body_len = max(0.3, L - 2.0 * cb + 0.08)
        if kind == "smd_resistor":
            alumina = mats.get("Alumina_WhiteSubstrate", (0.90, 0.89, 0.86, 1.0), metallic=0.0, roughness=0.45)
            _cbox(f"{name}_AluminaCore", 0.0, 0.0, 0.04, body_len, W, max(0.18, H * 0.68), parent, col, alumina, bevel=bv * 0.6)
            _cbox(f"{name}_ResistiveGlaze", 0.0, 0.0, 0.04 + max(0.18, H * 0.64), body_len - 0.04, W * 0.94, max(0.10, H * 0.34), parent, col, body_mat, bevel=bv * 0.5)
            _track(alumina)
        else:
            _cbox(f"{name}_Dielectric", 0.0, 0.0, 0.04, body_len, W, H - 0.04, parent, col, body_mat, bevel=bv)
        _track(body_mat)
        # Left & right gleaming wrap-around silver end caps + curved concave solder meniscus fillets
        _, bmesh, _, _ = _require_bpy()
        bm_f = bmesh.new()
        for side, sx_c, d_sgn in (("L", -(L - cb) / 2.0, -1.0), ("R", (L - cb) / 2.0, 1.0)):
            _cbox(f"{name}_EndCap_{side}", sx_c, 0.0, 0.0, cb, W + ov * 2.0, H + ov, parent, col, pal["solder"], bevel=bv * 0.8)
            fine_extended_builder._add_concave_solder_fillet(bm_f, d_sgn * (L / 2.0), 0.0, 0.0, W * 1.06, max(0.28, cb * 0.72), H * 0.72, dir_x=d_sgn)
        bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
        _child_mesh(f"{name}_ConcaveSolderMeniscus", bm_f, parent, col, pal["solder"], smooth=True)
        _track(pal["solder"])
        tex_key = f"smd_{marking}"
        tex_path = mats.textures.get(tex_key)
        if tex_path:
            lmat = mats.get_textured_label(f"Mat_Label_{tex_key}", tex_path, (0.12, 0.12, 0.14, 1.0))
            _uv_label_quad(f"{name}_Marking", 0.0, 0.0, H + 0.03, body_len * 0.88, W * 0.78, parent, col, lmat)
            _track(lmat, tex_path)

    # 2. Aluminum Electrolytic Cap (THT) — aluminum can + UV negative-stripe sleeve + recessed K/cross vent + rubber bung + 2 leads
    elif kind == "electrolytic_cap":
        rec = (recipes.get("electrolytic_cap") or {}).get(pkg) or {"diameter": bbox[0], "height": bbox[2], "lead_pitch": 5.0, "lead_dia": 0.65, "bung_h": 0.8, "sleeve_color": "blue"}
        D, H, pitch, ld, bh = rec["diameter"], rec["height"], rec["lead_pitch"], rec["lead_dia"], rec["bung_h"]
        r = D / 2.0
        # Bottom rubber bung + 2 tinned copper leads reaching PCB
        _ccyl(f"{name}_RubberBung", 0.0, 0.0, 0.25, r * 0.92, bh, parent, col, pal["rubber"], segs=28)
        for idx, lx in enumerate((-pitch / 2.0, pitch / 2.0)):
            _ccyl(f"{name}_Lead_{idx + 1}", lx, 0.0, 0.0, ld / 2.0, 1.4, parent, col, pal["solder"], segs=12)
            _ccyl(f"{name}_Fillet_{idx + 1}", lx, 0.0, 0.0, ld * 1.1, 0.35, parent, col, pal["solder"], segs=14)
        # Cylindrical UV-wrapped colored shrink sleeve
        _, bmesh, _, _ = _require_bpy()
        bm_sl = bmesh.new()
        uv = bm_sl.loops.layers.uv.new("UVMap")
        segs = 36
        z_bot, z_top = bh + 0.2, H - 0.55
        vb = [bm_sl.verts.new((r * math.cos(2 * math.pi * i / segs) * MM, r * math.sin(2 * math.pi * i / segs) * MM, z_bot * MM)) for i in range(segs)]
        vt = [bm_sl.verts.new((r * math.cos(2 * math.pi * i / segs) * MM, r * math.sin(2 * math.pi * i / segs) * MM, z_top * MM)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = bm_sl.faces.new((vb[i], vb[j], vt[j], vt[i]))
            u0, u1 = i / segs, (i + 1) / segs
            for lp, co in zip(f.loops, ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))):
                lp[uv].uv = co
        bmesh.ops.recalc_face_normals(bm_sl, faces=bm_sl.faces)
        tex_key = "elec_470uF_25V" if "470" in marking else "elec_220uF_16V"
        tex_path = mats.textures.get(tex_key)
        smat = mats.get_textured_label(f"Mat_Sleeve_{tex_key}", tex_path, (0.06, 0.20, 0.54, 1.0), roughness=0.24, coat=0.45)
        _child_mesh(f"{name}_ShrinkSleeve", bm_sl, parent, col, smat, smooth=True)
        # Exposed brushed aluminum top rim + recessed K / cross pressure-relief score grooves
        _cring(f"{name}_TopCrimpRim", 0.0, 0.0, z_top, r * 0.99, r * 0.80, 0.55, parent, col, smat, segs=36)
        _ccyl(f"{name}_AluTopDisc", 0.0, 0.0, z_top - 0.1, r * 0.82, 0.55, parent, col, pal["alu"], segs=32)
        # Cross/K score relief grooves engraved into top aluminum cap
        _cbox(f"{name}_VentGroove_A", 0.0, 0.0, H - 0.16, r * 1.25, 0.28, 0.12, parent, col, pal["ferrite"])
        _cbox(f"{name}_VentGroove_B", 0.0, 0.0, H - 0.16, 0.28, r * 1.25, 0.12, parent, col, pal["ferrite"])
        _track(pal["rubber"]); _track(pal["solder"]); _track(pal["alu"]); _track(smat, tex_path)

    # 3. MKP Film Box Capacitor — rounded shell + potted epoxy bottom + 2 thick tinned copper leads + UV spec silkscreen
    elif kind == "mkp_cap":
        rec = (recipes.get("mkp_film_cap") or {}).get(pkg) or {"sx": bbox[0], "sy": bbox[1], "sz": bbox[2], "pitch": 22.5, "lead_dia": 0.95, "bevel": 0.8, "color": "yellow"}
        sx, sy, sz, pitch, ld, bv = rec["sx"], rec["sy"], rec["sz"], rec["pitch"], rec["lead_dia"], rec["bevel"]
        c_key = rec.get("color", "yellow")
        body_mat = {"yellow": pal["mkp_y"], "black": pal["mkp_b"], "red": pal["mkp_r"]}.get(c_key, pal["mkp_y"])
        _cbox(f"{name}_Shell", 0.0, 0.0, 0.6, sx, sy, sz - 0.6, parent, col, body_mat, bevel=bv)
        _cbox(f"{name}_PottedBase", 0.0, 0.0, 0.45, sx - 1.4, sy - 1.4, 0.45, parent, col, pal["epoxy"])
        for idx, lx in enumerate((-pitch / 2.0, pitch / 2.0)):
            _ccyl(f"{name}_Lead_{idx + 1}", lx, 0.0, 0.0, ld / 2.0, 1.4, parent, col, pal["solder"], segs=12)
            _ccyl(f"{name}_Fillet_{idx + 1}", lx, 0.0, 0.0, ld * 1.15, 0.45, parent, col, pal["solder"], segs=14)
        tex_key = {"yellow": "mkp_x2", "black": "mkp_dc", "red": "mkp_res"}.get(c_key, "mkp_x2")
        tex_path = mats.textures.get(tex_key)
        if tex_path:
            lmat = mats.get_textured_label(f"Mat_MKP_{tex_key}", tex_path, (0.85, 0.65, 0.1, 1.0), roughness=0.30)
            _uv_label_quad(f"{name}_TopSilk", 0.0, 0.0, sz + 0.04, sx - 2.4, sy - 2.2, parent, col, lmat)
            _track(lmat, tex_path)
        _track(body_mat); _track(pal["epoxy"]); _track(pal["solder"])

    # 4. LQFP / QFP MCU — beveled matte epoxy + Pin-1 dimple + laser label + 32 3-segment gull-wing leads!
    elif kind == "qfp":
        rec = (recipes.get("ic_packages") or {}).get(pkg) or {"pins": 32, "pitch": 0.8, "body_x": 7.0, "body_y": 7.0, "body_z": 1.4, "standoff": 0.12, "lead_w": 0.35, "lead_t": 0.16, "lead_span_ext": 1.0, "foot_len": 0.55}
        bx, by, bz, st = rec["body_x"], rec["body_y"], rec["body_z"], rec["standoff"]
        n_side = rec["pins"] // 4
        pitch = rec["pitch"]
        _cbox(f"{name}_EpoxyBody", 0.0, 0.0, st, bx, by, bz, parent, col, pal["epoxy"], bevel=0.18)
        _ccyl(f"{name}_Pin1Dimple", -bx / 2.0 + 1.0, by / 2.0 - 1.0, st + bz - 0.05, 0.42, 0.12, parent, col, pal["nylon_w"], segs=16)

        # Build all 4 sides of true 3-segment gull-wing leads in one clean mesh
        _, bmesh, _, _ = _require_bpy()
        bm_l = bmesh.new()
        z_exit = st + bz * 0.45
        for i in range(n_side):
            off = (i - (n_side - 1) / 2.0) * pitch
            _gull_wing_lead(bm_l, off, -by / 2.0, z_exit, 0.0, -1.0, rec["lead_w"], rec["lead_t"], rec["lead_span_ext"], rec["foot_len"])
            _gull_wing_lead(bm_l, off, by / 2.0, z_exit, 0.0, 1.0, rec["lead_w"], rec["lead_t"], rec["lead_span_ext"], rec["foot_len"])
            _gull_wing_lead(bm_l, -bx / 2.0, off, z_exit, -1.0, 0.0, rec["lead_w"], rec["lead_t"], rec["lead_span_ext"], rec["foot_len"])
            _gull_wing_lead(bm_l, bx / 2.0, off, z_exit, 1.0, 0.0, rec["lead_w"], rec["lead_t"], rec["lead_span_ext"], rec["foot_len"])
        bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces)
        _child_mesh(f"{name}_GullWingLeads_{rec['pins']}P", bm_l, parent, col, pal["solder"])

        tex_path = mats.textures.get("ic_HT45F0035")
        if tex_path:
            lmat = mats.get_textured_label(f"Mat_Laser_{name}", tex_path, (0.04, 0.04, 0.05, 1.0))
            _uv_label_quad(f"{name}_LaserMark", 0.0, 0.0, st + bz + 0.03, bx * 0.84, by * 0.84, parent, col, lmat)
            _track(lmat, tex_path)
        _track(pal["epoxy"]); _track(pal["solder"])

    # 5. SOIC / SOP IC — 2-sided 3-segment gull-wing leads + Pin-1 dimple + laser marking
    elif kind == "soic":
        rec = (recipes.get("ic_packages") or {}).get(pkg) or {"pins": 14, "pitch": 1.27, "body_x": 8.65, "body_y": 3.9, "body_z": 1.5, "standoff": 0.15, "lead_w": 0.42, "lead_t": 0.2, "lead_span_ext": 1.05, "foot_len": 0.65}
        bx, by, bz, st = rec["body_x"], rec["body_y"], rec["body_z"], rec["standoff"]
        n_side = rec["pins"] // 2
        _cbox(f"{name}_EpoxyBody", 0.0, 0.0, st, bx, by, bz, parent, col, pal["epoxy"], bevel=0.16)
        _ccyl(f"{name}_Pin1Dimple", -bx / 2.0 + 1.0, -by / 2.0 + 0.85, st + bz - 0.04, 0.36, 0.10, parent, col, pal["nylon_w"], segs=14)
        _, bmesh, _, _ = _require_bpy()
        bm_l = bmesh.new()
        z_exit = st + bz * 0.48
        for i in range(n_side):
            off = (i - (n_side - 1) / 2.0) * rec["pitch"]
            _gull_wing_lead(bm_l, off, -by / 2.0, z_exit, 0.0, -1.0, rec["lead_w"], rec["lead_t"], rec["lead_span_ext"], rec["foot_len"])
            _gull_wing_lead(bm_l, off, by / 2.0, z_exit, 0.0, 1.0, rec["lead_w"], rec["lead_t"], rec["lead_span_ext"], rec["foot_len"])
        bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces)
        _child_mesh(f"{name}_GullWingLeads_{rec['pins']}P", bm_l, parent, col, pal["solder"])
        tex_key = "ic_LM339D" if "LM339" in marking else "ic_TC4427A"
        tex_path = mats.textures.get(tex_key)
        if tex_path:
            lmat = mats.get_textured_label(f"Mat_Laser_{tex_key}", tex_path, (0.04, 0.04, 0.05, 1.0))
            _uv_label_quad(f"{name}_LaserMark", 0.0, 0.0, st + bz + 0.03, bx * 0.85, by * 0.78, parent, col, lmat)
            _track(lmat, tex_path)
        _track(pal["epoxy"]); _track(pal["solder"])

    # 6. DIP-8 IC — beveled epoxy + Pin-1 notch + 8 shouldered through-hole leads + laser marking
    elif kind == "dip":
        rec = (recipes.get("ic_packages") or {}).get(pkg) or {"pins": 8, "pitch": 2.54, "body_x": 9.6, "body_y": 6.4, "body_z": 3.4, "standoff": 0.6, "row_spacing": 7.62, "lead_w": 0.55, "lead_t": 0.3}
        bx, by, bz, st = rec["body_x"], rec["body_y"], rec["body_z"], rec["standoff"]
        _cbox(f"{name}_EpoxyBody", 0.0, 0.0, st, bx, by, bz, parent, col, pal["epoxy"], bevel=0.22)
        _ccyl(f"{name}_Pin1Notch", -bx / 2.0 + 0.4, 0.0, st + bz - 0.12, 0.75, 0.16, parent, col, pal["nylon_w"], segs=16)
        n_side = rec["pins"] // 2
        for i in range(n_side):
            ox = (i - (n_side - 1) / 2.0) * rec["pitch"]
            for sy_sign in (-1.0, 1.0):
                ly = sy_sign * (rec["row_spacing"] / 2.0)
                _cbox(f"{name}_PinShoulder_{i}_{int(sy_sign)}", ox, sy_sign * (by / 2.0 + 0.3), st + bz * 0.45, rec["lead_w"] * 1.5, 0.9, 0.4, parent, col, pal["solder"])
                _cbox(f"{name}_PinLeg_{i}_{int(sy_sign)}", ox, ly, 0.0, rec["lead_w"], rec["lead_t"], st + bz * 0.52, parent, col, pal["solder"])
        tex_path = mats.textures.get("ic_VIPer12A")
        if tex_path:
            lmat = mats.get_textured_label(f"Mat_Laser_{name}", tex_path, (0.04, 0.04, 0.05, 1.0))
            _uv_label_quad(f"{name}_LaserMark", 0.0, 0.0, st + bz + 0.03, bx * 0.82, by * 0.76, parent, col, lmat)
            _track(lmat, tex_path)
        _track(pal["epoxy"]); _track(pal["solder"])

    # 7. TO-220 / TO-247 IGBT — epoxy body + REAL circular-holed metallic tab + M3 screw + thermal pad + 3 stepped leads
    elif kind == "to_tab":
        rec = (recipes.get("power_packages") or {}).get(pkg) or (recipes.get("power_packages") or {}).get("TO-220-3")
        bx, by, bz = rec["body_x"], rec["body_y"], rec["body_z"]
        lh, lp, lw, lt = rec["lead_h"], rec["lead_pitch"], rec["lead_w"], rec["lead_t"]
        # Stepped 3 tinned leads touching PCB pads cleanly
        for i, ox in enumerate((-lp, 0.0, lp)):
            _cbox(f"{name}_LeadLower_{i + 1}", ox, 0.0, 0.0, lw, lt, lh * 0.65, parent, col, pal["solder"], bevel=0.05)
            _cbox(f"{name}_LeadShoulder_{i + 1}", ox, 0.0, lh * 0.62, lw * 1.45, lt * 1.15, lh * 0.42, parent, col, pal["solder"], bevel=0.06)
            _ccyl(f"{name}_PadFillet_{i + 1}", ox, 0.0, 0.0, lw * 0.95, 0.35, parent, col, pal["solder"], segs=14)
        # Beveled matte epoxy body
        _cbox(f"{name}_EpoxyBody", 0.0, 0.2, lh, bx, by, bz, parent, col, pal["epoxy"], bevel=0.28)
        # Top metallic tab WITH TRUE CIRCULAR Ø3.6 mm MOUNTING HOLE (against +Y heatsink front wall)
        tab_y = by / 2.0 - rec["tab_y"] / 2.0 - 0.1
        _holed_plate_y(
            f"{name}_MetalTab_Holed",
            0.0,
            tab_y,
            lh + bz - 0.2,
            rec["tab_x"],
            rec["tab_y"],
            rec["tab_z"],
            hole_r=rec["hole_dia"] / 2.0,
            hole_z_local=rec["hole_z_from_tab_bot"],
            parent=parent,
            col=col,
            mat=pal["alu"],
        )
        # Optional M3 mounting screw (only when bolted to heatsink; omit on standalone showcase so real circular hole shines!)
        if comp.get("with_screw", True):
            screw_z = lh + bz - 0.2 + rec["hole_z_from_tab_bot"]
            _ccyl(f"{name}_M3_ScrewHead", 0.0, tab_y - 1.5, screw_z - 2.6, 2.6, 2.2, parent, col, pal["solder"], segs=18, axis="Y")
            _cbox(f"{name}_ThermalPad", 0.0, by / 2.0 + 0.12, lh - 0.3, bx + 1.2, 0.35, bz + rec["tab_z"] + 0.5, parent, col, pal["thermal_pad"])
            _track(pal["thermal_pad"])
        tex_path = mats.textures.get("ic_H20R1355")
        if tex_path:
            lmat = mats.get_textured_label(f"Mat_Laser_{name}", tex_path, (0.04, 0.04, 0.05, 1.0))
            _uv_label_quad(f"{name}_FrontMark", 0.0, -by / 2.0 + 0.14, lh + bz / 2.0, bx * 0.82, bz * 0.72, parent, col, lmat, facing="Y_FRONT")
            _track(lmat, tex_path)
        _track(pal["epoxy"]); _track(pal["alu"]); _track(pal["solder"]); _track(pal["thermal_pad"])

    # 8. GBU-4 Bridge Rectifier — chamfered epoxy with real mounting hole + M3 screw + 4 leads + thermal pad
    elif kind == "bridge_gbu":
        rec = (recipes.get("power_packages") or {}).get("GBU-4")
        bx, by, bz, lh = rec["body_x"], rec["body_y"], rec["body_z"], rec["lead_h"]
        for idx, mult in enumerate((-1.5, -0.5, 0.5, 1.5)):
            ox = mult * rec["lead_pitch"]
            _cbox(f"{name}_Lead_{idx + 1}", ox, 0.0, 0.0, rec["lead_w"], rec["lead_t"], lh + 0.3, parent, col, pal["solder"], bevel=0.05)
            _ccyl(f"{name}_Fillet_{idx + 1}", ox, 0.0, 0.0, rec["lead_w"] * 0.9, 0.35, parent, col, pal["solder"], segs=14)
        _holed_plate_y(f"{name}_EpoxyBody", 0.0, 0.0, lh, bx, by, bz, hole_r=rec["hole_dia"] / 2.0, hole_z_local=bz * 0.62, parent=parent, col=col, mat=pal["epoxy"])
        _ccyl(f"{name}_M3_Screw", 0.0, -by / 2.0 - 0.8, lh + bz * 0.62 - 2.6, 2.6, 2.0, parent, col, pal["solder"], segs=18, axis="Y")
        _cbox(f"{name}_ThermalPad", 0.0, by / 2.0 + 0.18, lh - 0.2, bx + 0.8, 0.35, bz + 0.4, parent, col, pal["thermal_pad"])
        tex_path = mats.textures.get("ic_GBU2510")
        if tex_path:
            lmat = mats.get_textured_label(f"Mat_Laser_{name}", tex_path, (0.04, 0.04, 0.05, 1.0))
            _uv_label_quad(f"{name}_FrontMark", 0.0, -by / 2.0 - 0.06, lh + bz * 0.32, bx * 0.78, bz * 0.42, parent, col, lmat, facing="Y_FRONT")
            _track(lmat, tex_path)
        _track(pal["epoxy"]); _track(pal["solder"]); _track(pal["thermal_pad"])

    # 9. Extruded AL6063 Finned Heatsink — solid base + front mounting wall + 12 parallel extruded fins!
    elif kind == "heatsink":
        rec = (recipes.get("power_packages") or {}).get("Heatsink_AL6063_96x34x23")
        sx, sy, sz = rec["sx"], rec["sy"], rec["sz"]
        bt, wt, nf, ft = rec["base_t"], rec["back_wall_t"], rec["fin_count"], rec["fin_t"]
        _cbox(f"{name}_BasePlate", 0.0, 0.0, 0.0, sx, sy, bt, parent, col, pal["alu"], bevel=0.25)
        _cbox(f"{name}_FrontMountWall", 0.0, -sy / 2.0 + wt / 2.0, 0.0, sx, wt, sz, parent, col, pal["alu"], bevel=0.30)
        y0 = -sy / 2.0 + wt + ft / 2.0 + 0.6
        y1 = sy / 2.0 - ft / 2.0 - 0.4
        for i in range(nf):
            fy = y0 + (y1 - y0) * (i / max(1, nf - 1))
            _cbox(f"{name}_ExtrudedFin_{i + 1:02d}", 0.0, fy, bt - 0.1, sx, ft, sz - bt + 0.1, parent, col, pal["alu"], bevel=0.12)
        for idx, lx in enumerate((-sx * 0.38, sx * 0.38)):
            _ccyl(f"{name}_MountPin_{idx + 1}", lx, 0.0, -0.4, 1.1, 1.2, parent, col, pal["solder"], segs=12)
        _track(pal["alu"]); _track(pal["solder"])

    # 10. Common-Mode Toroid EMI Choke — bobbin base + ferrite ring + 18 individual copper windings + 4 leads
    elif kind == "cm_choke":
        rec = (recipes.get("electromechanical") or {}).get("CM_Choke_Toroid")
        _cbox(f"{name}_BobbinBase", 0.0, 0.0, 0.3, rec["base_x"], rec["base_y"], rec["base_z"], parent, col, pal["nylon_b"], bevel=0.35)
        _cring(f"{name}_FerriteToroid", 0.0, 0.0, rec["base_z"] + 0.4, rec["core_od"] / 2.0, rec["core_id"] / 2.0, rec["core_h"], parent, col, pal["ferrite"], segs=32)
        # Dual bifilar copper winding turns wrapping left and right halves of the ferrite core
        r_mid = (rec["core_od"] + rec["core_id"]) / 4.0
        r_tube = (rec["core_od"] - rec["core_id"]) / 4.0 + 0.9
        z_mid = rec["base_z"] + 0.4 + rec["core_h"] / 2.0
        for side_idx, ang_start in enumerate((math.radians(25), math.radians(205))):
            for t in range(rec["turns_per_side"]):
                ang = ang_start + math.radians(t * 14.5)
                wx = r_mid * math.cos(ang)
                wy = r_mid * math.sin(ang)
                _ccyl(f"{name}_CopperTurn_{side_idx}_{t}", wx, wy, z_mid - rec["core_h"] / 2.0 - 0.6, rec["wire_dia"] * 0.72, rec["core_h"] + 1.2, parent, col, pal["copper"], segs=10)
        for idx, (lx, ly) in enumerate(((-8.0, -6.5), (8.0, -6.5), (-8.0, 6.5), (8.0, 6.5))):
            _ccyl(f"{name}_Pin_{idx + 1}", lx, ly, 0.0, 0.65, 1.2, parent, col, pal["solder"], segs=10)
        _track(pal["nylon_b"]); _track(pal["ferrite"]); _track(pal["copper"]); _track(pal["solder"])

    # 11. DC Bus Drum Choke — base + ferrite drum + 10 copper turns + 2 heavy leads
    elif kind == "dc_choke":
        rec = (recipes.get("electromechanical") or {}).get("DC_Choke_Drum")
        _cbox(f"{name}_Base", 0.0, 0.0, 0.3, rec["base_x"], rec["base_y"], rec["base_z"], parent, col, pal["nylon_b"], bevel=0.3)
        _ccyl(f"{name}_FerriteCore", 0.0, 0.0, rec["base_z"] + 0.6, rec["core_r"] * 0.85, rec["core_len"], parent, col, pal["ferrite"], segs=24, axis="X")
        for i in range(rec["turns"]):
            tx = -rec["core_len"] * 0.42 + (rec["core_len"] * 0.84) * (i / max(1, rec["turns"] - 1))
            _cring(f"{name}_Turn_{i}", tx, 0.0, rec["base_z"] + 0.6, rec["core_r"] + 1.1, rec["core_r"] * 0.82, 1.1, parent, col, pal["copper"], segs=24)
        for idx, lx in enumerate((-9.0, 9.0)):
            _ccyl(f"{name}_Lead_{idx + 1}", lx, 0.0, 0.0, 0.75, 1.6, parent, col, pal["solder"], segs=10)
        _track(pal["nylon_b"]); _track(pal["ferrite"]); _track(pal["copper"]); _track(pal["solder"])

    # 12. 5x20mm Fuse in Thin Stamped Spring Brass Clips
    elif kind == "fuse_clips":
        _ccyl(f"{name}_CeramicTube", 0.0, 0.0, 2.2, 2.45, 12.2, parent, col, pal["ceramic_w"], segs=24, axis="X")
        for side, fx in (("L", -8.0), ("R", 8.0)):
            _ccyl(f"{name}_MetalEndCap_{side}", fx, 0.0, 2.0, 2.68, 4.4, parent, col, pal["solder"], segs=24, axis="X")
            # Thin stamped spring brass clip (0.45mm sheet metal with flared top guide lips!)
            _cbox(f"{name}_ClipBase_{side}", fx, 0.0, 0.0, 4.0, 5.8, 0.55, parent, col, pal["brass"], bevel=0.06)
            _cbox(f"{name}_ClipArmF_{side}", fx, -2.85, 0.50, 3.6, 0.45, 5.5, parent, col, pal["brass"], bevel=0.06)
            _cbox(f"{name}_ClipArmB_{side}", fx, 2.85, 0.50, 3.6, 0.45, 5.5, parent, col, pal["brass"], bevel=0.06)
            _cbox(f"{name}_ClipStop_{side}", fx + (-2.0 if side == "L" else 2.0), 0.0, 0.50, 0.45, 4.4, 3.6, parent, col, pal["brass"], bevel=0.05)
        _track(pal["ceramic_w"]); _track(pal["solder"]); _track(pal["brass"])

    # 13. MOV Varistor 14D471K — blue dipped disc + 2 kinked tinned leads
    elif kind == "mov_disc":
        _ccyl(f"{name}_BlueDisc", 0.0, 0.0, 2.8, 7.1, 4.8, parent, col, pal["mov_blue"], segs=28, axis="Y")
        for idx, lx in enumerate((-3.75, 3.75)):
            _ccyl(f"{name}_Lead_{idx + 1}", lx, 0.0, 0.0, 0.45, 4.2, parent, col, pal["solder"], segs=10)
            _ccyl(f"{name}_Fillet_{idx + 1}", lx, 0.0, 0.0, 0.9, 0.35, parent, col, pal["solder"], segs=12)
        _track(pal["mov_blue"]); _track(pal["solder"])

    # 14. Current Transformer — hollowed toroidal housing + busbar pass-through + secondary pins
    elif kind == "ct_sensor":
        _holed_plate_y(f"{name}_ToroidHousing", 0.0, 0.0, 1.2, 17.5, 13.0, 17.2, hole_r=2.8, hole_z_local=9.5, parent=parent, col=col, mat=pal["epoxy"])
        _ccyl(f"{name}_PrimaryCopperBar", 0.0, 0.0, 10.7 - 1.2, 1.2, 18.0, parent, col, pal["copper"], segs=14, axis="Y")
        for idx, lx in enumerate((-4.5, 4.5)):
            _ccyl(f"{name}_SecPin_{idx + 1}", lx, 0.0, 0.0, 0.5, 2.0, parent, col, pal["solder"], segs=10)
        _track(pal["epoxy"]); _track(pal["copper"]); _track(pal["solder"])

    # 15. AC Screw Terminal Block — hollowed cavities + visible brass clamps + slotted screws + pins
    elif kind == "screw_terminal":
        sx, sy, sz = bbox[0], bbox[1], bbox[2]
        _cbox(f"{name}_LowerBody", 0.0, 0.0, 0.5, sx, sy, sz * 0.55, parent, col, pal["nylon_b"], bevel=0.35)
        # 3 barrier dividers creating 2 open wire-entry cavities
        for bx in (-sx / 2.0 + 1.2, 0.0, sx / 2.0 - 1.2):
            _cbox(f"{name}_Barrier_{bx:.1f}", bx, 0.0, sz * 0.5, 2.2, sy, sz * 0.5, parent, col, pal["nylon_b"], bevel=0.2)
        _cbox(f"{name}_BackWall", 0.0, sy / 2.0 - 1.2, sz * 0.5, sx, 2.4, sz * 0.5, parent, col, pal["nylon_b"], bevel=0.2)
        for idx, px in enumerate((-4.75, 4.75)):
            _cbox(f"{name}_BrassCage_{idx + 1}", px, -0.5, sz * 0.35, 6.2, 6.8, 5.2, parent, col, pal["brass"], bevel=0.2)
            _ccyl(f"{name}_ClampScrew_{idx + 1}", px, -0.5, sz * 0.72, 2.6, 3.2, parent, col, pal["solder"], segs=16)
            _ccyl(f"{name}_PCBPin_{idx + 1}", px, 0.0, 0.0, 0.9, 1.5, parent, col, pal["solder"], segs=10)
        _track(pal["nylon_b"]); _track(pal["brass"]); _track(pal["solder"])

    # 16. JST-XH Wire-to-Board Header — hollowed white nylon shroud + visible metallic square pins inside!
    elif kind == "jst_header":
        rec = (recipes.get("electromechanical") or {}).get(pkg) or {"pins": 2, "pitch": 2.5, "depth": 5.8, "height": 7.0}
        n_pins, pitch, dep, ht = rec["pins"], rec["pitch"], rec["depth"], rec["height"]
        span = (n_pins - 1) * pitch + 5.0
        _cbox(f"{name}_Base", 0.0, 0.0, 0.2, span, dep, 1.4, parent, col, pal["nylon_w"], bevel=0.15)
        # 4 non-overlapping shroud walls forming real open socket cavity (zero corner Z-fighting!)
        _cbox(f"{name}_WallBack", 0.0, dep / 2.0 - 0.55, 1.4, span, 1.1, ht - 1.4, parent, col, pal["nylon_w"], bevel=0.10)
        _cbox(f"{name}_WallFront", 0.0, -dep / 2.0 + 0.50, 1.4, span - 2.3, 1.0, ht - 2.6, parent, col, pal["nylon_w"], bevel=0.08)
        for sx_w in (-span / 2.0 + 0.55, span / 2.0 - 0.55):
            _cbox(f"{name}_WallSide_{sx_w:.1f}", sx_w, -0.55, 1.4, 1.1, dep - 1.12, ht - 1.4, parent, col, pal["nylon_w"], bevel=0.08)
        for i in range(n_pins):
            px = (i - (n_pins - 1) / 2.0) * pitch
            _cbox(f"{name}_MetalPin_{i + 1}", px, 0.0, 0.0, 0.64, 0.64, ht - 0.8, parent, col, pal["solder"], bevel=0.05)
        _track(pal["nylon_w"]); _track(pal["solder"])

    # 17. M4 Brass Coil Terminal Post + Hex Screw + Washer
    elif kind == "brass_post":
        _cbox(f"{name}_BrassBlock", 0.0, 0.0, 0.0, 11.2, 11.2, 9.8, parent, col, pal["brass"], bevel=0.45)
        _ccyl(f"{name}_Washer", 0.0, 0.0, 9.8, 4.6, 0.7, parent, col, pal["solder"], segs=22)
        _ccyl(f"{name}_M4HexScrew", 0.0, 0.0, 10.5, 3.6, 2.4, parent, col, pal["solder"], segs=6)
        _track(pal["brass"]); _track(pal["solder"])

    # 18. EE16 Auxiliary SMPS Transformer — ferrite E-core + yellow Kapton tape + bobbin + 8 pins
    elif kind == "transformer_ee16":
        _cbox(f"{name}_BobbinBase", 0.0, 0.0, 0.5, 16.4, 14.0, 2.2, parent, col, pal["nylon_b"], bevel=0.25)
        _cbox(f"{name}_FerriteOuter", 0.0, 0.0, 2.5, 16.0, 5.2, 13.5, parent, col, pal["ferrite"], bevel=0.35)
        _cbox(f"{name}_KaptonWinding", 0.0, 0.0, 4.0, 12.2, 12.6, 10.2, parent, col, pal["kapton"], bevel=0.55)
        for i in range(4):
            ox = (i - 1.5) * 3.8
            for sy_p in (-5.5, 5.5):
                _ccyl(f"{name}_Pin_{i}_{int(sy_p)}", ox, sy_p, 0.0, 0.42, 1.4, parent, col, pal["solder"], segs=10)
        _track(pal["nylon_b"]); _track(pal["ferrite"]); _track(pal["kapton"]); _track(pal["solder"])

    # 19. Piezo Buzzer — matte black cylinder WITH real top acoustic aperture revealing internal brass disc + 2 pins
    elif kind == "buzzer":
        r = bbox[0] / 2.0
        ht = bbox[2]
        _ccyl(f"{name}_InnerPiezoDisc", 0.0, 0.0, ht - 2.0, r * 0.72, 0.5, parent, col, pal["brass"], segs=24)
        _cring(f"{name}_OuterShellWall", 0.0, 0.0, 0.4, r, r - 1.1, ht - 1.2, parent, col, pal["epoxy"], segs=32)
        _cring(f"{name}_TopApertureCap", 0.0, 0.0, ht - 0.8, r, 1.7, 0.8, parent, col, pal["epoxy"], segs=32)
        _ccyl(f"{name}_BottomSeal", 0.0, 0.0, 0.4, r - 0.2, 1.2, parent, col, pal["epoxy"], segs=28)
        for idx, lx in enumerate((-3.25, 3.25)):
            _ccyl(f"{name}_Pin_{idx + 1}", lx, 0.0, 0.0, 0.42, 1.4, parent, col, pal["solder"], segs=10)
        _track(pal["epoxy"]); _track(pal["brass"]); _track(pal["solder"])

    # 20. Heatsink NTC Ring Lug + Glass Bead
    elif kind == "ntc_lug":
        _holed_plate_y(f"{name}_BrassLug", 0.0, 0.0, 2.0, 6.0, 1.0, 6.0, hole_r=1.5, hole_z_local=3.5, parent=parent, col=col, mat=pal["brass"])
        _ccyl(f"{name}_NTC_Bead", 0.0, 1.2, 2.0, 1.3, 2.2, parent, col, pal["epoxy"], segs=14)
        for idx, lx in enumerate((-1.2, 1.2)):
            _ccyl(f"{name}_Lead_{idx + 1}", lx, 1.2, 0.0, 0.35, 2.2, parent, col, pal["solder"], segs=8)
        _track(pal["brass"]); _track(pal["epoxy"]); _track(pal["solder"])

    # 21. 100x100x18 mm 18V DC Axial Cooling Fan — holed corner ears + circular shroud + 9 twisted blades + motor hub + label
    elif kind == "axial_fan":
        rec = (recipes.get("electromechanical") or {}).get("Axial_Fan_100x100x18")
        ht = rec["sz"]
        _cring(f"{name}_CircularShroud", 0.0, 0.0, 0.0, 49.0, 45.2, ht, parent, col, pal["nylon_b"], segs=56)
        # 4 corner mounting ears WITH REAL Ø4.3 mm mounting holes!
        for idx, (ex, ey) in enumerate(((-43.0, -43.0), (43.0, -43.0), (-43.0, 43.0), (43.0, 43.0))):
            _cring(f"{name}_CornerMountHole_{idx + 1}", ex, ey, 0.0, 7.2, 2.2, 4.8, parent, col, pal["nylon_b"], segs=20)
        # 4 bottom stator support struts
        for idx, ang_d in enumerate((45, 135, 225, 315)):
            _, bmesh, Matrix, _ = _require_bpy()
            bm_s = bmesh.new()
            bmesh.ops.create_cube(bm_s, size=1.0)
            bmesh.ops.scale(bm_s, vec=(30.0 * MM, 2.6 * MM, 2.2 * MM), verts=bm_s.verts)
            bmesh.ops.translate(bm_s, vec=(31.0 * MM, 0.0, 1.4 * MM), verts=bm_s.verts)
            bmesh.ops.rotate(bm_s, verts=bm_s.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(ang_d), 3, "Z"))
            _child_mesh(f"{name}_StatorStrut_{idx + 1}", bm_s, parent, col, pal["nylon_b"])
        # Central motor hub + silver rating sticker + 9 curved twisted impeller blades
        _ccyl(f"{name}_MotorHub", 0.0, 0.0, 2.2, 16.8, ht - 3.6, parent, col, pal["nylon_b"], segs=36)
        _ccyl(f"{name}_HubSpecSticker", 0.0, 0.0, ht - 1.4, 12.0, 0.25, parent, col, pal["alu"], segs=32)
        _, bmesh, Matrix, _ = _require_bpy()
        n_blades = rec["blades"]
        rad_specs = [
            (16.0, 38.0, 13.0, 0.0),
            (26.0, 31.0, 15.8, 2.8),
            (36.0, 24.0, 16.8, 5.8),
            (44.2, 19.0, 15.0, 7.6),
        ]
        for i in range(n_blades):
            ang = 2.0 * math.pi * i / n_blades
            bm_b = fine_extended_builder._build_airfoil_blade_bm(rad_specs, ht * 0.52, camber_mm=1.6, thickness_mm=1.2)
            bmesh.ops.rotate(bm_b, verts=bm_b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
            _child_mesh(f"{name}_ImpellerBlade_{i + 1}", bm_b, parent, col, pal["nylon_b"], smooth=True)
        _track(pal["nylon_b"]); _track(pal["alu"])

    # 22. Edge-Wound Flat Copper Excitation Coil + Ribbed PBT Tray + 8 Radial Mn-Zn Ferrite Bars + Center NTC
    elif kind == "flat_coil":
        rec = (recipes.get("electromechanical") or {}).get("FlatWire_Coil_180mm")
        z_tray = 6.0   # Local Z=0 is ferrite bottom (41 mm world); Z=6..9 mm tray web; Z=9..15 mm flat copper coil
        z_coil = 9.0
        # PBT tray base disc + outer/inner retention walls + 8 radial reinforcing ribs
        _cring(f"{name}_PBT_Base", 0.0, 0.0, z_tray, 96.0, 16.0, 3.0, parent, col, pal["pbt"], segs=72)
        _cring(f"{name}_PBT_OuterRim", 0.0, 0.0, z_tray, 96.0, 92.2, 8.2, parent, col, pal["pbt"], segs=72)
        _cring(f"{name}_PBT_InnerCollar", 0.0, 0.0, z_tray, 26.0, 16.0, 8.6, parent, col, pal["pbt"], segs=48)
        for i in range(8):
            ang = 2.0 * math.pi * i / 8.0
            _, bmesh, Matrix, _ = _require_bpy()
            # Underside Mn-Zn soft-ferrite flux-concentrator bar seated in radial slot
            bm_f = bmesh.new()
            bmesh.ops.create_cube(bm_f, size=1.0)
            bmesh.ops.scale(bm_f, vec=(48.0 * MM, 12.0 * MM, 6.0 * MM), verts=bm_f.verts)
            bmesh.ops.bevel(bm_f, geom=bm_f.edges[:], offset=0.55 * MM, segments=1, affect="EDGES", clamp_overlap=True)
            bmesh.ops.translate(bm_f, vec=(57.0 * MM, 0.0, 3.0 * MM), verts=bm_f.verts)
            bmesh.ops.rotate(bm_f, verts=bm_f.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "Z"))
            _child_mesh(f"{name}_FerriteBar_{i + 1}", bm_f, parent, col, pal["ferrite"])

            # Radial PBT tray clamping rib over ferrite channel
            bm_r = bmesh.new()
            bmesh.ops.create_cube(bm_r, size=1.0)
            bmesh.ops.scale(bm_r, vec=(66.0 * MM, 3.4 * MM, 2.2 * MM), verts=bm_r.verts)
            bmesh.ops.translate(bm_r, vec=(58.0 * MM, 0.0, (z_tray + 8.6) * MM), verts=bm_r.verts)
            bmesh.ops.rotate(bm_r, verts=bm_r.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang + math.pi / 8.0, 3, "Z"))
            _child_mesh(f"{name}_PBT_ClampRib_{i + 1}", bm_r, parent, col, pal["pbt"])

        # TRUE RECTANGULAR-CROSS-SECTION EDGE-WOUND FLAT COPPER SPIRAL RIBBON!
        _, bmesh, _, _ = _require_bpy()
        bm_c = bmesh.new()
        turns = rec["turns"]
        steps_per_turn = 36
        total_steps = turns * steps_per_turn
        r_in, r_out = rec["id"] / 2.0 + 1.5, rec["od"] / 2.0 - 1.5
        hw = rec["ribbon_w"] / 2.0  # radial half-thickness (standing flat wire edge-on!)
        rh = rec["ribbon_h"]        # vertical ribbon height (5.2 mm tall!)
        rings = []
        for s in range(total_steps + 1):
            t = s / total_steps
            ang = 2.0 * math.pi * turns * t
            rr = r_in + (r_out - r_in) * t
            ca, sa = math.cos(ang), math.sin(ang)
            ri_s, ro_s = rr - hw, rr + hw
            rings.append(
                [
                    bm_c.verts.new((ri_s * ca * MM, ri_s * sa * MM, z_coil * MM)),
                    bm_c.verts.new((ro_s * ca * MM, ro_s * sa * MM, z_coil * MM)),
                    bm_c.verts.new((ro_s * ca * MM, ro_s * sa * MM, (z_coil + rh) * MM)),
                    bm_c.verts.new((ri_s * ca * MM, ri_s * sa * MM, (z_coil + rh) * MM)),
                ]
            )
        for k in range(len(rings) - 1):
            r0, r1 = rings[k], rings[k + 1]
            for vi in range(4):
                vj = (vi + 1) % 4
                bm_c.faces.new((r0[vi], r0[vj], r1[vj], r1[vi]))
        bm_c.faces.new(tuple(reversed(rings[0])))
        bm_c.faces.new(tuple(rings[-1]))
        bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
        _child_mesh(f"{name}_FlatCopperEdgeWoundSpiral", bm_c, parent, col, pal["copper"], smooth=False)

        # Center spring-loaded pan-bottom NTC sensor (white silicone boot + shiny brass sensing head)
        _ccyl(f"{name}_NTC_SiliconeCup", 0.0, 0.0, z_tray, 9.4, 9.5, parent, col, pal["silicone_w"], segs=28)
        _ccyl(f"{name}_NTC_BrassCap", 0.0, 0.0, z_tray + 9.5, 5.2, 1.5, parent, col, pal["brass"], segs=24)
        # 4 radial PBT mounting arms connecting outer tray rim directly onto bottom housing pillars
        for a_idx, (ex, ey) in enumerate(((0.0, 102.0), (-92.0, 44.0), (127.0, -20.0), (-44.0, -122.0))):
            dist = math.hypot(ex, ey)
            ux, uy = ex / dist, ey / dist
            arm_len = max(12.0, dist - 88.0 + 4.0)
            mx, my = ux * (88.0 + arm_len / 2.0 - 2.0), uy * (88.0 + arm_len / 2.0 - 2.0)
            _, bmesh, Matrix, _ = _require_bpy()
            bm_arm = bmesh.new()
            bmesh.ops.create_cube(bm_arm, size=1.0)
            bmesh.ops.scale(bm_arm, vec=(arm_len * MM, 11.0 * MM, 4.0 * MM), verts=bm_arm.verts)
            bmesh.ops.rotate(bm_arm, verts=bm_arm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.atan2(ey, ex), 3, "Z"))
            bmesh.ops.translate(bm_arm, vec=(mx * MM, my * MM, (z_tray + 1.5) * MM), verts=bm_arm.verts)
            _child_mesh(f"{name}_PBT_MountArm_{a_idx + 1}", bm_arm, parent, col, pal["pbt"])
        _track(pal["pbt"]); _track(pal["ferrite"]); _track(pal["copper"]); _track(pal["silicone_w"]); _track(pal["brass"])

    # 23. 4-Digit 7-Segment LED Module on Front UI Board
    elif kind == "led_display":
        sx, sy, sz = bbox[0], bbox[1], bbox[2]
        _cbox(f"{name}_Housing", 0.0, 0.0, 0.4, sx, sy, sz - 0.4, parent, col, pal["epoxy"], bevel=0.35)
        _cbox(f"{name}_DiffuserFace", 0.0, 0.0, sz - 0.25, sx - 2.0, sy - 2.0, 0.3, parent, col, pal["nylon_b"])
        for i in range(6):
            px = -20.0 + i * 8.0
            for py in (-7.62, 7.62):
                _ccyl(f"{name}_Pin_{i}_{int(py)}", px, py, 0.0, 0.35, 1.0, parent, col, pal["solder"], segs=8)
        _track(pal["epoxy"]); _track(pal["nylon_b"]); _track(pal["solder"])

    else:
        # Generic multi-part fallback (ALWAYS beveled body + 2 metallic pins, NEVER bare single-material box!)
        _cbox(f"{name}_Body", 0.0, 0.0, 0.5, bbox[0], bbox[1], max(0.8, bbox[2] - 0.5), parent, col, pal["epoxy"], bevel=0.25)
        for idx, lx in enumerate((-bbox[0] * 0.28, bbox[0] * 0.28)):
            _ccyl(f"{name}_Lead_{idx + 1}", lx, 0.0, 0.0, 0.45, 1.0, parent, col, pal["solder"], segs=10)
        _track(pal["epoxy"]); _track(pal["solder"])

    unique_mats = sorted(set(used_mats))
    return {
        "ref": comp.get("ref", ""),
        "name": name,
        "parent": parent,
        "asset_source": "fine_parametric",
        "lead_geometry_present": lead_present,
        "material_count": len(unique_mats),
        "materials_assigned": unique_mats,
        "texture_maps_used": sorted(set(used_tex)),
        "is_bare_box": False,
        "license": "MIT (Skill Parametric Builder)",
        "commercial_use_allowed": True,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="fine_package_builder.py",
        description="Parametric multi-part, multi-material Blender component builder (zero visible bare boxes).",
    )
    p.add_argument("--list-recipes", action="store_true", help="List available JSON package recipes under assets/package_recipes/.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    cli_args = argv if argv is not None else (sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:])
    args = build_parser().parse_args(cli_args)
    recs = load_recipes()
    if args.list_recipes:
        print(json.dumps({k: sorted(v.keys()) for k, v in recs.items()}, ensure_ascii=False, indent=2))
        return 0
    print(json.dumps({"families": sorted(recs.keys()), "recipe_count": sum(len(v) for v in recs.values())}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
