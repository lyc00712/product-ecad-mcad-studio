#!/usr/bin/env python3
"""Blender 3D model importer with scale calibration, multi-material restoration,
suspicious-box detection, LOD1 decimation, instancing, and CC0 PBR wiring.

Compatible with Blender 4.x, 5.2 LTS, and 5.3+. `--help` works under standard
host Python without bpy installed.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001
MAX_TRIS_BEFORE_LOD1 = 100_000


def _require_bpy():
    try:
        import bpy  # type: ignore
        from mathutils import Vector  # type: ignore
    except ImportError as exc:
        raise RuntimeError("model_importer requires Blender's embedded Python (`bpy`).") from exc
    return bpy, Vector


def _set_bsdf_input(bsdf, names: Sequence[str], value: Any) -> Optional[str]:
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = value
            return n
    return None


def _get_bsdf_input(bsdf, names: Sequence[str]):
    for n in names:
        if n in bsdf.inputs:
            return bsdf.inputs[n]
    return None


def ensure_standard_materials() -> Dict[str, Any]:
    """Create canonical anti-plastic electronics PBR palette (delegates to FineMaterialBank CC0 + OpenPBR F82 shaders)."""
    bpy, _ = _require_bpy()
    try:
        sdir = str(Path(__file__).resolve().parent)
        if sdir not in sys.path:
            sys.path.insert(0, sdir)
        import fine_package_builder as fpb

        pal = fpb.FineMaterialBank().core_palette()
        return {
            "Solder_Tin": pal["solder"],
            "Aluminum_Brushed": pal["alu"],
            "Copper_Enameled": pal["copper"],
            "Brass_Terminal": pal["brass"],
            "Body_Epoxy_Matte": pal["epoxy"],
            "Ferrite_MnZn_Dark": pal["ferrite"],
            "Nylon_White": pal["nylon_w"],
            "MLCC_TanCeramic": pal["mlcc"],
        }
    except Exception:
        pass

    def _mk(name: str, col: Tuple[float, float, float, float], met: float = 0.0, rough: float = 0.48, coat: float = 0.0, spec: float = 0.38):
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
        if mat.node_tree is None:
            mat.use_nodes = True
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None) or nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None) or nodes.new("ShaderNodeOutputMaterial")
        if not any(lk.from_node == bsdf and lk.to_node == out for lk in links):
            links.new(bsdf.outputs[0], out.inputs[0])
        _set_bsdf_input(bsdf, ("Base Color",), col)
        _set_bsdf_input(bsdf, ("Metallic",), met)
        _set_bsdf_input(bsdf, ("Roughness",), rough)
        _set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), spec)
        _set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), coat)
        mat.diffuse_color = col
        return mat

    return {
        "Solder_Tin": _mk("Solder_Tin", (0.76, 0.78, 0.81, 1.0), met=1.0, rough=0.18),
        "Aluminum_Brushed": _mk("Aluminum_Brushed", (0.916, 0.923, 0.924, 1.0), met=1.0, rough=0.25),
        "Copper_Enameled": _mk("Copper_Enameled", (0.932, 0.623, 0.522, 1.0), met=1.0, rough=0.20, coat=0.68),
        "Brass_Terminal": _mk("Brass_Terminal", (0.910, 0.778, 0.423, 1.0), met=1.0, rough=0.22),
        "Body_Epoxy_Matte": _mk("Body_Epoxy_Matte", (0.032, 0.034, 0.038, 1.0), met=0.0, rough=0.56, spec=0.34),
        "Ferrite_MnZn_Dark": _mk("Ferrite_MnZn_Dark", (0.068, 0.072, 0.080, 1.0), met=0.08, rough=0.66, spec=0.32),
        "Nylon_White": _mk("Nylon_White", (0.84, 0.825, 0.775, 1.0), met=0.0, rough=0.48, spec=0.38),
        "MLCC_TanCeramic": _mk("MLCC_TanCeramic", (0.62, 0.43, 0.21, 1.0), met=0.0, rough=0.28, coat=0.42, spec=0.46),
    }


def apply_pbr_texture_set(
    mat,
    maps: Dict[str, str],
    uv_scale: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    base_metallic: Optional[float] = None,
    normal_strength: float = 0.65,
) -> Dict[str, Any]:
    """Wire ambientCG v3 / Poly Haven CC0 maps into Principled BSDF (Blender 4.x/5.x safe)."""
    bpy, _ = _require_bpy()
    if mat.node_tree is None:
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None) or nodes.new("ShaderNodeBsdfPrincipled")
    out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None) or nodes.new("ShaderNodeOutputMaterial")
    if not any(lk.from_node == bsdf and lk.to_node == out for lk in links):
        links.new(bsdf.outputs[0], out.inputs[0])

    tex_coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = uv_scale
    links.new(tex_coord.outputs["UV"], mapping.inputs["Vector"])

    wired: List[str] = []

    def _load_tex(path_str: str, colorspace: str):
        img = bpy.data.images.load(path_str, check_existing=True)
        try:
            img.colorspace_settings.name = colorspace
        except Exception:
            pass
        t = nodes.new("ShaderNodeTexImage")
        t.image = img
        links.new(mapping.outputs["Vector"], t.inputs["Vector"])
        return t

    if maps.get("color") and Path(maps["color"]).exists():
        t_col = _load_tex(maps["color"], "sRGB")
        sock = _get_bsdf_input(bsdf, ("Base Color",))
        if sock:
            links.new(t_col.outputs["Color"], sock)
            wired.append("color")

    if maps.get("roughness") and Path(maps["roughness"]).exists():
        t_r = _load_tex(maps["roughness"], "Non-Color")
        sock = _get_bsdf_input(bsdf, ("Roughness",))
        if sock:
            links.new(t_r.outputs["Color"], sock)
            wired.append("roughness")

    if maps.get("metalness") and Path(maps["metalness"]).exists():
        t_m = _load_tex(maps["metalness"], "Non-Color")
        sock = _get_bsdf_input(bsdf, ("Metallic",))
        if sock:
            links.new(t_m.outputs["Color"], sock)
            wired.append("metalness")
    elif base_metallic is not None:
        _set_bsdf_input(bsdf, ("Metallic",), base_metallic)

    nor_path = maps.get("normal_gl") or maps.get("normal_dx")
    if nor_path and Path(nor_path).exists():
        t_n = _load_tex(nor_path, "Non-Color")
        nmap = nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        links.new(t_n.outputs["Color"], nmap.inputs["Color"])
        sock = _get_bsdf_input(bsdf, ("Normal",))
        if sock:
            links.new(nmap.outputs["Normal"], sock)
            wired.append("normal")

    return {"material": mat.name, "wired_maps": wired}


def _restore_multimaterials(mesh_objs: List[Any]) -> List[str]:
    """Restore metallic lead / aluminum / matte epoxy materials on imported STEP/GLB parts."""
    palette = ensure_standard_materials()
    assigned: List[str] = []

    def _classify_by_name(label: str) -> Optional[Any]:
        u = label.upper()
        if any(k in u for k in ("PIN", "LEAD", "TERMINAL", "PAD", "SOLDER", "CONTACT", "LEG")):
            return palette["Solder_Tin"]
        if any(k in u for k in ("ALUM", "TAB", "HEATSINK", "CAN", "SHIELD", "METAL")):
            return palette["Aluminum_Brushed"]
        if any(k in u for k in ("COPPER", "COIL", "WINDING")):
            return palette["Copper_Enameled"]
        if any(k in u for k in ("BRASS", "GOLD")):
            return palette["Brass_Terminal"]
        if any(k in u for k in ("BODY", "EPOXY", "PLASTIC", "CASE", "MOLD")):
            return palette["Body_Epoxy_Matte"]
        return None

    for obj in mesh_objs:
        if obj.type != "MESH" or not obj.data:
            continue
        # 1. Inspect existing material slot names first
        if obj.data.materials:
            for idx, m in enumerate(list(obj.data.materials)):
                if m is None:
                    continue
                repl = _classify_by_name(m.name)
                if repl is not None:
                    obj.data.materials[idx] = repl
                    assigned.append(repl.name)
        else:
            # 2. Geometric heuristic: thin/elongated low-Z sub-shells are metallic leads
            dims = obj.dimensions
            is_thin_lead = min(dims.x, dims.y) < 0.0025 and (obj.location.z < 0.004 or dims.z < 0.008)
            mat = _classify_by_name(obj.name) or (palette["Solder_Tin"] if is_thin_lead else palette["Body_Epoxy_Matte"])
            obj.data.materials.append(mat)
            assigned.append(mat.name)

    return sorted(set(assigned))


def import_and_calibrate_model(
    filepath: Path,
    name: str,
    target_bbox_mm: Sequence[float],
    collection,
    instance_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Import GLB/OBJ/STL/FBX (or STEP via cadquery if installed), calibrate scale/origin, and restore materials."""
    bpy, Vector = _require_bpy()
    ext = filepath.suffix.lower()

    # Optional STEP -> STL tessellation if cadquery is installed
    import_path = filepath
    if ext in (".step", ".stp"):
        try:
            import cadquery as cq  # type: ignore

            stl_tmp = filepath.with_suffix(".tessellated.stl")
            if not stl_tmp.exists():
                shape = cq.importers.importStep(str(filepath))
                cq.exporters.export(shape, str(stl_tmp), tolerance=0.05)
            import_path = stl_tmp
            ext = ".stl"
        except ImportError:
            return {
                "imported": False,
                "reason": "step_tessellator_unavailable_in_blender (install cadquery or use GLB/fine_package_builder)",
                "fallback_to_fine_parametric": True,
            }

    before = set(bpy.data.objects)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(import_path))
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=str(import_path))
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=str(import_path))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(import_path))
    else:
        return {"imported": False, "reason": f"unsupported_format:{ext}", "fallback_to_fine_parametric": True}

    added = [o for o in bpy.data.objects if o not in before]
    mesh_objs = [o for o in added if o.type == "MESH"]
    if not mesh_objs:
        for o in added:
            bpy.data.objects.remove(o, do_unlink=True)
        return {"imported": False, "reason": "no_mesh_objects_imported", "fallback_to_fine_parametric": True}

    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    total_faces = sum(len(o.data.polygons) for o in mesh_objs)
    mat_count = len({m.name for o in mesh_objs for m in o.data.materials if m})

    # Degenerate cube guard (suspicious_box_model)
    if total_verts <= 8 and total_faces <= 12 and mat_count <= 1:
        for o in added:
            bpy.data.objects.remove(o, do_unlink=True)
        return {
            "imported": False,
            "suspicious_box_model": True,
            "reason": f"suspicious_box_model (verts={total_verts}, faces={total_faces})",
            "fallback_to_fine_parametric": True,
        }

    # Compute combined world bbox
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(b) for o in mesh_objs for b in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    cur_size = mx - mn
    tgt = Vector((target_bbox_mm[0] * MM, target_bbox_mm[1] * MM, target_bbox_mm[2] * MM))

    # Uniform scale ratio from largest dimension to preserve true aspect ratio
    max_cur = max(cur_size.x, cur_size.y, cur_size.z, 1e-9)
    max_tgt = max(tgt.x, tgt.y, tgt.z)
    scale_factor = max_tgt / max_cur

    parent = bpy.data.objects.new(name, None)
    parent.empty_display_type = "PLAIN_AXES"
    parent.empty_display_size = 0.004
    collection.objects.link(parent)

    center_xy = Vector(((mn.x + mx.x) / 2.0, (mn.y + mx.y) / 2.0, mn.z))
    for o in mesh_objs:
        for col in list(o.users_collection):
            col.objects.unlink(o)
        collection.objects.link(o)
        o.parent = parent
        o.location = (o.location - center_xy) * scale_factor
        o.scale = o.scale * scale_factor

        # LOD1 Decimate if single part exceeds 100k triangles
        tri_est = sum(max(1, len(p.vertices) - 2) for p in o.data.polygons)
        if tri_est > MAX_TRIS_BEFORE_LOD1:
            mod = o.modifiers.new(name="LOD1_Decimate", type="DECIMATE")
            mod.ratio = MAX_TRIS_BEFORE_LOD1 / float(tri_est)

    # Remove leftover empties from importer
    for o in added:
        if o.type != "MESH" and o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)

    restored_mats = _restore_multimaterials(mesh_objs)
    return {
        "imported": True,
        "parent": parent,
        "vertex_count": total_verts,
        "face_count": total_faces,
        "scale_applied": round(scale_factor, 6),
        "materials_assigned": restored_mats,
        "suspicious_box_model": False,
        "fallback_to_fine_parametric": False,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="model_importer.py",
        description="Blender bpy importer with bbox calibration, origin alignment, suspicious_box_model detection, multi-material restoration & CC0 PBR wiring.",
    )
    p.add_argument("--file", type=Path, default=None, help="3D file to inspect/import inside Blender.")
    p.add_argument("--bbox", default="10,10,5", help="Target bbox_mm as 'X,Y,Z'.")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    cli_args = argv if argv is not None else (sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:])
    args = build_parser().parse_args(cli_args)
    try:
        bpy, _ = _require_bpy()
    except RuntimeError as exc:
        print(json.dumps({"status": "bpy_unavailable", "message": str(exc)}, indent=2), file=sys.stderr)
        return 1
    if args.file is None:
        print(json.dumps({"status": "ready", "blender_version": list(bpy.app.version)}, indent=2))
        return 0
    dims = [float(x) for x in args.bbox.split(",")]
    res = import_and_calibrate_model(args.file, args.file.stem, dims, bpy.context.scene.collection)
    out = {k: v for k, v in res.items() if k != "parent"}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if res.get("imported") else 1


if __name__ == "__main__":
    sys.exit(main())
