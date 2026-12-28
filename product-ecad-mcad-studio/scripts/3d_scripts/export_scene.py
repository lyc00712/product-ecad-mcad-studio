#!/usr/bin/env python3
"""Reusable Blender (bpy) scene export, lighting, cutaway, and exploded-view helpers.

Compatible with Blender 4.x, 5.2 LTS, and 5.3+.
Can also be invoked with `--help` under standard host Python without bpy installed.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


def _require_bpy():
    try:
        import bpy  # type: ignore
        import bmesh  # type: ignore
        from mathutils import Vector  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "This operation requires Blender's embedded Python (`bpy`). "
            "Run via `blender -b --python <script.py> -- [args]` or inside Blender / Blender MCP."
        ) from exc
    return bpy, bmesh, Vector


def _extract_cli_args(argv: Optional[List[str]] = None) -> List[str]:
    if argv is not None:
        return argv
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1 :]
    # Detect whether running inside Blender binary (avoid parsing Blender's own flags like -b / --python)
    exe = Path(sys.executable).name.lower()
    if "blender" in exe:
        return []
    return sys.argv[1:]


def set_render_engine(scene, preferred: Sequence[str] = ("CYCLES", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT")) -> str:
    """Safely assign a supported render engine across Blender 4.x and 5.x."""
    for eng in preferred:
        try:
            scene.render.engine = eng
            if eng == "CYCLES":
                scene.cycles.device = "CPU"
                scene.cycles.use_denoising = True
            return eng
        except TypeError:
            continue
    return str(scene.render.engine)


def ensure_principled_material(
    name: str,
    base_color: Tuple[float, float, float, float],
    metallic: float = 0.0,
    roughness: float = 0.45,
    coat_weight: float = 0.0,
    emission_color: Optional[Tuple[float, float, float, float]] = None,
    emission_strength: float = 0.0,
    transmission: float = 0.0,
    ior: float = 1.45,
):
    """Create or update a PBR material using node.type lookup (safe for localized Blender UIs)."""
    bpy, _, _ = _require_bpy()
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    if mat.node_tree is None:
        mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None)
    if bsdf is None:
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    if out is None:
        out = nodes.new("ShaderNodeOutputMaterial")
    if not any(lk.from_node == bsdf and lk.to_node == out for lk in links):
        links.new(bsdf.outputs[0], out.inputs[0])

    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat_weight
    elif "Clearcoat" in bsdf.inputs:
        bsdf.inputs["Clearcoat"].default_value = coat_weight
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = transmission
    if emission_color is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = emission_color
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength

    mat.diffuse_color = base_color
    return mat


def setup_world_studio_hdri(
    scene,
    hdri_path: Optional[Path] = None,
    strength: float = 0.80,
    rotation_z_deg: float = 55.0,
    rotation_x_deg: float = 22.0,
) -> str:
    """Configure a real CC0 studio HDRI (EXR/HDR) or high-contrast procedural HDR softbox dome fallback."""
    bpy, _, _ = _require_bpy()
    if scene.world is None:
        scene.world = bpy.data.worlds.new("StudioWorld")
    world = scene.world
    if world.node_tree is None:
        world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    links.new(bg.outputs["Background"], out.inputs["Surface"])

    if hdri_path is not None and Path(hdri_path).is_file():
        tc = nodes.new("ShaderNodeTexCoord")
        mp = nodes.new("ShaderNodeMapping")
        # Slight X-tilt moves ceiling softbox off the vertical mirror vector of horizontal PCB metal planes
        mp.inputs["Rotation"].default_value = (math.radians(rotation_x_deg), 0.0, math.radians(rotation_z_deg))
        env = nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(Path(hdri_path).resolve()), check_existing=True)
        links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        links.new(mp.outputs["Vector"], env.inputs["Vector"])
        links.new(env.outputs["Color"], bg.inputs["Color"])
        return f"hdri:{Path(hdri_path).name}"

    # Offline HDR procedural studio softbox dome: dark negative-fill walls + bright warm/cool softbox strips
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rotation_z_deg))
    links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(mp.outputs["Vector"], sep.inputs["Vector"])

    # Overhead cyclorama softbox (Z > 0.62)
    top_band = nodes.new("ShaderNodeMapRange")
    top_band.inputs["From Min"].default_value = 0.58
    top_band.inputs["From Max"].default_value = 0.88
    top_band.inputs["To Min"].default_value = 0.0
    top_band.inputs["To Max"].default_value = 1.0
    links.new(sep.outputs["Z"], top_band.inputs["Value"])

    # Left warm key softbox strip (X < -0.45 and 0.15 < Z < 0.72)
    left_x = nodes.new("ShaderNodeMapRange")
    left_x.inputs["From Min"].default_value = -0.35
    left_x.inputs["From Max"].default_value = -0.78
    left_x.inputs["To Min"].default_value = 0.0
    left_x.inputs["To Max"].default_value = 1.0
    links.new(sep.outputs["X"], left_x.inputs["Value"])

    z_mid = nodes.new("ShaderNodeMapRange")
    z_mid.inputs["From Min"].default_value = 0.08
    z_mid.inputs["From Max"].default_value = 0.42
    z_mid.inputs["To Min"].default_value = 0.0
    z_mid.inputs["To Max"].default_value = 1.0
    links.new(sep.outputs["Z"], z_mid.inputs["Value"])

    left_mask = nodes.new("ShaderNodeMath")
    left_mask.operation = "MULTIPLY"
    links.new(left_x.outputs["Result"], left_mask.inputs[0])
    links.new(z_mid.outputs["Result"], left_mask.inputs[1])

    # Right cool fill reflection strip (X > 0.48)
    right_x = nodes.new("ShaderNodeMapRange")
    right_x.inputs["From Min"].default_value = 0.42
    right_x.inputs["From Max"].default_value = 0.82
    right_x.inputs["To Min"].default_value = 0.0
    right_x.inputs["To Max"].default_value = 1.0
    links.new(sep.outputs["X"], right_x.inputs["Value"])

    right_mask = nodes.new("ShaderNodeMath")
    right_mask.operation = "MULTIPLY"
    links.new(right_x.outputs["Result"], right_mask.inputs[0])
    links.new(z_mid.outputs["Result"], right_mask.inputs[1])

    def _rgba_mix(mix_n):
        return (
            mix_n.inputs[0],
            next((s for s in mix_n.inputs if s.name == "A" and s.enabled), mix_n.inputs[6]),
            next((s for s in mix_n.inputs if s.name == "B" and s.enabled), mix_n.inputs[7]),
            next((s for s in mix_n.outputs if s.name == "Result" and s.enabled), mix_n.outputs[2]),
        )

    m1 = nodes.new("ShaderNodeMix")
    m1.data_type = "RGBA"
    f1, a1, b1, r1 = _rgba_mix(m1)
    a1.default_value = (0.045, 0.050, 0.060, 1.0)  # dark negative-fill studio wall
    b1.default_value = (2.60, 2.65, 2.75, 1.0)     # overhead neutral softbox
    links.new(top_band.outputs["Result"], f1)

    m2 = nodes.new("ShaderNodeMix")
    m2.data_type = "RGBA"
    f2, a2, b2, r2 = _rgba_mix(m2)
    b2.default_value = (3.80, 3.60, 3.30, 1.0)     # 5600K warm key reflection strip
    links.new(left_mask.outputs["Value"], f2)
    links.new(r1, a2)

    m3 = nodes.new("ShaderNodeMix")
    m3.data_type = "RGBA"
    f3, a3, b3, r3 = _rgba_mix(m3)
    b3.default_value = (1.75, 1.92, 2.15, 1.0)     # 6500K cool fill reflection strip
    links.new(right_mask.outputs["Value"], f3)
    links.new(r2, a3)

    links.new(r3, bg.inputs["Color"])
    return "procedural_hdr_studio_dome"


def setup_studio_environment(
    scene,
    floor_z_m: float = 0.0,
    add_backdrop: bool = True,
    hdri_path: Optional[Path] = None,
    hdri_rotation_deg: float = 55.0,
    look: str = "AgX - Medium High Contrast",
    exposure: float = -0.58,
    mood: str = "cinematic_dark",
) -> str:
    """Create storytelling chiaroscuro studio lighting, physical negative-fill flag, dark slate ground & AgX look."""
    bpy, _, Vector = _require_bpy()

    is_cinematic = mood.strip().lower() != "clean_studio"
    hdri_str = (0.13 if is_cinematic else 0.22) if hdri_path else (0.32 if is_cinematic else 0.52)
    env_mode = setup_world_studio_hdri(scene, hdri_path=hdri_path, strength=hdri_str, rotation_z_deg=hdri_rotation_deg, rotation_x_deg=24.0)

    # Color management: AgX + calibrated contrast look (Blender 4.x / 5.x prefixed look names)
    for view_name in ("AgX", "Filmic", "Standard"):
        try:
            scene.view_settings.view_transform = view_name
            break
        except TypeError:
            continue
    for look_name in (look, "AgX - Medium High Contrast", "AgX - Base Contrast", "None"):
        try:
            scene.view_settings.look = look_name
            break
        except TypeError:
            continue
    scene.view_settings.exposure = exposure

    # Cycles physical bounce & anti-firefly tuning for rich metallic reflections
    if hasattr(scene, "cycles"):
        scene.cycles.max_bounces = 8
        scene.cycles.diffuse_bounces = 4
        scene.cycles.glossy_bounces = 6
        scene.cycles.transmission_bounces = 6
        if hasattr(scene.cycles, "sample_clamp_indirect"):
            scene.cycles.sample_clamp_indirect = 8.0
        if hasattr(scene.cycles, "sample_clamp_direct"):
            scene.cycles.sample_clamp_direct = 0.0

    # Studio collection
    col = bpy.data.collections.get("99_Studio_Rig")
    if col is None:
        col = bpy.data.collections.new("99_Studio_Rig")
        scene.collection.children.link(col)

    def _add_area_light(
        name: str,
        loc: Tuple[float, float, float],
        target: Tuple[float, float, float],
        energy: float,
        size_x: float,
        size_y: float,
        color: Tuple[float, float, float],
        spread_deg: float = 75.0,
    ):
        old = bpy.data.objects.get(name)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.energy = energy
        ldata.size = size_x
        ldata.size_y = size_y
        ldata.color = color
        if hasattr(ldata, "spread"):
            ldata.spread = math.radians(spread_deg)
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        col.objects.link(lobj)
        lobj.location = loc
        direction = Vector(target) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return lobj

    # Storytelling chiaroscuro rig: warm 4500K low raking strip key + physical Black Negative-Fill Flag + off-axis cool 7200K grazing rim!
    k_mul = 0.60 if hdri_path else 1.0
    if is_cinematic:
        _add_area_light("Studio_KeyLight", (0.50, -0.34, 0.28), (0.0, 0.0, 0.018), energy=18.5 * k_mul, size_x=0.52, size_y=0.14, color=(1.0, 0.895, 0.765), spread_deg=44.0)
        _add_area_light("Studio_FillLight", (-0.58, -0.30, 0.34), (0.0, 0.0, 0.02), energy=2.8 * k_mul, size_x=0.60, size_y=0.45, color=(0.76, 0.88, 1.0), spread_deg=85.0)
        # Keep RimLight low and centered behind +Y so neither (+X,-Y) nor (-X,-Y) hero/cutaway cameras hit flat-lid mirror glare!
        _add_area_light("Studio_RimLight", (0.0, 0.52, 0.19), (0.0, 0.0, 0.022), energy=9.0 * k_mul, size_x=0.46, size_y=0.11, color=(0.70, 0.85, 1.0), spread_deg=38.0)
        # Physical Black Negative-Fill Flag (invisible to camera) to carve deep sculptural shadows on dark metal flanks!
        old_flag = bpy.data.objects.get("Studio_NegFill_Flag")
        if old_flag is not None:
            bpy.data.objects.remove(old_flag, do_unlink=True)
        fm = bpy.data.meshes.new("Studio_NegFill_Mesh")
        fm.from_pydata([(-0.18, 0.0, -0.14), (0.18, 0.0, -0.14), (0.18, 0.0, 0.14), (-0.18, 0.0, 0.14)], [], [(0, 1, 2, 3)])
        fm.update()
        fobj = bpy.data.objects.new("Studio_NegFill_Flag", fm)
        col.objects.link(fobj)
        fobj.location = (-0.28, -0.06, 0.11)
        fobj.rotation_euler = (Vector((0.0, 0.0, 0.02)) - Vector(fobj.location)).to_track_quat("-Y", "Z").to_euler()
        if hasattr(fobj, "visible_camera"):
            fobj.visible_camera = False
        neg_mat = ensure_principled_material("Mat_NegativeFillBlack", (0.004, 0.004, 0.005, 1.0), metallic=0.0, roughness=0.98)
        n_bsdf = next((n for n in neg_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if n_bsdf is not None and "Specular IOR Level" in n_bsdf.inputs:
            n_bsdf.inputs["Specular IOR Level"].default_value = 0.0
        fobj.data.materials.append(neg_mat)
    else:
        _add_area_light("Studio_KeyLight", (0.44, -0.48, 0.52), (0.0, 0.0, 0.03), energy=22.0 * k_mul, size_x=0.46, size_y=0.34, color=(1.0, 0.965, 0.915), spread_deg=66.0)
        _add_area_light("Studio_FillLight", (-0.56, -0.32, 0.36), (0.0, 0.0, 0.03), energy=5.5 * k_mul, size_x=0.65, size_y=0.50, color=(0.90, 0.95, 1.0), spread_deg=95.0)
        _add_area_light("Studio_RimLight", (0.34, 0.44, 0.42), (0.0, 0.0, 0.03), energy=14.0 * k_mul, size_x=0.48, size_y=0.20, color=(0.92, 0.96, 1.0), spread_deg=56.0)
    # Remove legacy overhead flat floodlight if present
    old_top = bpy.data.objects.get("Studio_TopSoftbox")
    if old_top is not None:
        bpy.data.objects.remove(old_top, do_unlink=True)

    if add_backdrop:
        old_floor = bpy.data.objects.get("Studio_Floor")
        if old_floor is not None:
            bpy.data.objects.remove(old_floor, do_unlink=True)
        mesh = bpy.data.meshes.new("Studio_Floor_Mesh")
        s = 1.8
        verts = [(-s, -s, floor_z_m), (s, -s, floor_z_m), (s, s, floor_z_m), (-s, s, floor_z_m)]
        mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
        mesh.update()
        floor = bpy.data.objects.new("Studio_Floor", mesh)
        col.objects.link(floor)
        fl_col = (0.014, 0.016, 0.019, 1.0) if is_cinematic else (0.14, 0.15, 0.17, 1.0)
        fmat = ensure_principled_material("Mat_StudioFloor", fl_col, metallic=0.0, roughness=0.68 if is_cinematic else 0.72)
        fnodes = fmat.node_tree.nodes
        flinks = fmat.node_tree.links
        bsdf = next((n for n in fnodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None:
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.16 if is_cinematic else 0.30
            if is_cinematic:
                tc = fnodes.new("ShaderNodeTexCoord")
                ns = fnodes.new("ShaderNodeTexNoise")
                ns.inputs["Scale"].default_value = 220.0
                ns.inputs["Detail"].default_value = 8.0
                mr = fnodes.new("ShaderNodeMapRange")
                mr.inputs["From Min"].default_value = 0.25
                mr.inputs["From Max"].default_value = 0.75
                mr.inputs["To Min"].default_value = 0.62
                mr.inputs["To Max"].default_value = 0.80
                bmp = fnodes.new("ShaderNodeBump")
                bmp.inputs["Strength"].default_value = 0.032
                bmp.inputs["Distance"].default_value = 0.0005
                flinks.new(tc.outputs["Object"], ns.inputs["Vector"])
                flinks.new(ns.outputs["Fac"], mr.inputs["Value"])
                flinks.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
                flinks.new(ns.outputs["Fac"], bmp.inputs["Height"])
                flinks.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        floor.data.materials.append(fmat)
    return env_mode


def ensure_camera(scene, name: str = "Studio_Camera"):
    bpy, _, _ = _require_bpy()
    cam_obj = bpy.data.objects.get(name)
    if cam_obj is None:
        cam_data = bpy.data.cameras.new(name)
        cam_obj = bpy.data.objects.new(name, cam_data)
        col = bpy.data.collections.get("99_Studio_Rig") or scene.collection
        col.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def aim_camera(cam_obj, location: Sequence[float], target: Sequence[float], lens: float = 48.0) -> None:
    _, _, Vector = _require_bpy()
    cam_obj.location = Vector(location)
    direction = Vector(target) - Vector(location)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.005
    cam_obj.data.clip_end = 50.0


def render_camera_view(
    scene,
    filepath: Path,
    location: Sequence[float],
    target: Sequence[float],
    lens: float = 48.0,
    resolution: Tuple[int, int] = (1280, 960),
    samples: int = 36,
    engine: Optional[str] = None,
    dof_fstop: Optional[float] = None,
) -> Path:
    bpy, _, Vector = _require_bpy()
    if engine:
        set_render_engine(scene, (engine, "CYCLES", "BLENDER_EEVEE"))
    else:
        set_render_engine(scene)

    if scene.render.engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
    elif hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = samples

    scene.render.resolution_x = resolution[0]
    scene.render.resolution_y = resolution[1]
    scene.render.resolution_percentage = 100
    if hasattr(scene.render.image_settings, "media_type"):
        scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"

    cam = ensure_camera(scene)
    aim_camera(cam, location, target, lens=lens)
    if hasattr(cam.data, "dof"):
        if dof_fstop is not None and dof_fstop > 0:
            cam.data.dof.use_dof = True
            cam.data.dof.focus_distance = max(0.02, (Vector(target) - Vector(location)).length)
            cam.data.dof.aperture_fstop = float(dof_fstop)
        else:
            cam.data.dof.use_dof = False

    filepath.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(filepath.resolve())
    bpy.ops.render.render(write_still=True)
    return filepath.resolve()


def _bisect_object_copy(obj, plane_co, plane_no, cap_material=None):
    """Return a bisected mesh copy keeping the negative half of plane_no (clearing positive side)."""
    bpy, bmesh, Vector = _require_bpy()
    dup_mesh = obj.data.copy()
    dup_obj = bpy.data.objects.new(f"{obj.name}_CutawayTmp", dup_mesh)
    dup_obj.matrix_world = obj.matrix_world.copy()
    for m in obj.data.materials:
        if m not in dup_mesh.materials[:]:
            dup_mesh.materials.append(m)

    bm = bmesh.new()
    bm.from_mesh(dup_mesh)
    bm.transform(obj.matrix_world)

    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(
        bm,
        geom=geom,
        plane_co=Vector(plane_co),
        plane_no=Vector(plane_no),
        clear_outer=True,
        clear_inner=False,
        dist=1e-5,
    )
    # Cap cut boundary cleanly when possible
    cut_edges = [e for e in res.get("geom_cut", []) if isinstance(e, bmesh.types.BMEdge)]
    if cut_edges:
        try:
            capped = bmesh.ops.edgeloop_fill(bm, edges=cut_edges)
            if cap_material is not None and capped.get("faces"):
                cap_idx = len(dup_mesh.materials)
                dup_mesh.materials.append(cap_material)
                for f in capped["faces"]:
                    f.material_index = cap_idx
        except Exception:
            pass

    bm.transform(obj.matrix_world.inverted())
    bm.to_mesh(dup_mesh)
    bm.free()
    dup_mesh.update()
    return dup_obj


def render_half_section_view(
    scene,
    filepath: Path,
    cut_collection_names: Iterable[str],
    plane_co: Sequence[float] = (0.0, 0.0, 0.0),
    plane_no: Sequence[float] = (-1.0, 0.0, 0.0),
    location: Sequence[float] = (-0.34, -0.34, 0.34),
    target: Sequence[float] = (0.0, 0.0, 0.03),
    lens: float = 46.0,
    resolution: Tuple[int, int] = (1280, 960),
    samples: int = 40,
) -> Path:
    """Non-destructively slice specified collections to reveal internals, render PNG, and restore scene."""
    bpy, _, Vector = _require_bpy()
    cap_mat = ensure_principled_material("Mat_CutawaySection", (0.78, 0.24, 0.16, 1.0), metallic=0.0, roughness=0.55)

    tmp_col = bpy.data.collections.new("_TempCutaway")
    scene.collection.children.link(tmp_col)
    hidden_originals = []
    created_dups = []

    try:
        pco = Vector(plane_co)
        pno = Vector(plane_no)
        for cname in cut_collection_names:
            col = bpy.data.collections.get(cname)
            if col is None:
                continue
            for obj in list(col.objects):
                if obj.hide_render:
                    continue
                if obj.type == "CURVE":
                    # Hide non-mesh curves (e.g. power cord stub) on the cleared half
                    bbox_pts = [obj.matrix_world @ Vector(b) for b in obj.bound_box]
                    center = sum(bbox_pts, Vector((0.0, 0.0, 0.0))) / max(1, len(bbox_pts))
                    if (center - pco).dot(pno) > 0.0:
                        hidden_originals.append((obj, obj.hide_viewport, obj.hide_render))
                        obj.hide_viewport = True
                        obj.hide_render = True
                    continue
                if obj.type != "MESH":
                    continue
                hidden_originals.append((obj, obj.hide_viewport, obj.hide_render))
                dup = _bisect_object_copy(obj, plane_co=plane_co, plane_no=plane_no, cap_material=cap_mat)
                tmp_col.objects.link(dup)
                created_dups.append(dup)
                obj.hide_viewport = True
                obj.hide_render = True

        return render_camera_view(
            scene,
            filepath=filepath,
            location=location,
            target=target,
            lens=lens,
            resolution=resolution,
            samples=samples,
        )
    finally:
        for obj, hv, hr in hidden_originals:
            obj.hide_viewport = hv
            obj.hide_render = hr
        for dup in created_dups:
            mesh_data = dup.data
            bpy.data.objects.remove(dup, do_unlink=True)
            if mesh_data and mesh_data.users == 0:
                bpy.data.meshes.remove(mesh_data)
        bpy.data.collections.remove(tmp_col)


def render_exploded_view(
    scene,
    filepath: Path,
    collection_z_offsets_m: Dict[str, float],
    location: Sequence[float] = (0.46, -0.56, 0.44),
    target: Sequence[float] = (0.0, 0.0, 0.11),
    lens: float = 42.0,
    resolution: Tuple[int, int] = (1280, 960),
    samples: int = 36,
) -> Path:
    """Temporarily offset collections along Z for an exploded assembly render, then restore exact positions."""
    bpy, _, _ = _require_bpy()
    saved_z: List[Tuple[object, float]] = []
    try:
        for cname, dz in collection_z_offsets_m.items():
            col = bpy.data.collections.get(cname)
            if col is None or abs(dz) < 1e-9:
                continue
            for obj in col.objects:
                if obj.parent is None:
                    saved_z.append((obj, obj.location.z))
                    obj.location.z += dz
        return render_camera_view(
            scene,
            filepath=filepath,
            location=location,
            target=target,
            lens=lens,
            resolution=resolution,
            samples=samples,
        )
    finally:
        for obj, orig_z in saved_z:
            obj.location.z = orig_z


def export_glb(filepath: Path, exclude_collections: Sequence[str] = ("99_Studio_Rig",)) -> Path:
    """Export scene assembly (excluding studio lights/floor) to GLB (glTF 2.0 binary)."""
    bpy, _, _ = _require_bpy()
    filepath.parent.mkdir(parents=True, exist_ok=True)
    saved_vis = []
    try:
        for cname in exclude_collections:
            col = bpy.data.collections.get(cname)
            if col is not None:
                for obj in col.objects:
                    saved_vis.append((obj, obj.hide_viewport, obj.hide_render))
                    obj.hide_viewport = True
                    obj.hide_render = True
        bpy.ops.export_scene.gltf(
            filepath=str(filepath.resolve()),
            export_format="GLB",
            use_visible=True,
            export_materials="EXPORT",
        )
    finally:
        for obj, hv, hr in saved_vis:
            obj.hide_viewport = hv
            obj.hide_render = hr
    return filepath.resolve()


def save_blend(filepath: Path) -> Path:
    bpy, _, _ = _require_bpy()
    filepath.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(filepath.resolve()))
    return filepath.resolve()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="export_scene.py",
        description="Blender bpy helper CLI to export an existing .blend to GLB and render exterior/half-section previews.",
    )
    parser.add_argument("--blend", type=Path, default=None, help="Optional input .blend file to open before exporting.")
    parser.add_argument("--export-glb", type=Path, default=None, help="Output .glb path.")
    parser.add_argument("--render-exterior", type=Path, default=None, help="Output PNG path for 3/4 exterior view.")
    parser.add_argument("--render-section", type=Path, default=None, help="Output PNG path for half-section cutaway view.")
    parser.add_argument(
        "--cut-collections",
        default="01_Enclosure_Shell,02_Ceramic_Top_Panel",
        help="Comma-separated collection names to bisect in half-section render.",
    )
    parser.add_argument("--samples", type=int, default=32, help="Render samples (default: 32)")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(_extract_cli_args(argv))

    bpy, _, _ = _require_bpy()
    if args.blend is not None:
        bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()))

    scene = bpy.context.scene
    setup_studio_environment(scene)

    if args.export_glb is not None:
        out = export_glb(args.export_glb)
        print(f"Exported GLB: {out}")
    if args.render_exterior is not None:
        out = render_camera_view(
            scene,
            args.render_exterior,
            location=(0.34, -0.38, 0.28),
            target=(0.0, 0.0, 0.03),
            samples=args.samples,
        )
        print(f"Rendered exterior: {out}")
    if args.render_section is not None:
        cols = [c.strip() for c in args.cut_collections.split(",") if c.strip()]
        out = render_half_section_view(scene, args.render_section, cut_collection_names=cols, samples=args.samples)
        print(f"Rendered half-section: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
