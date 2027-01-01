#!/usr/bin/env python3
"""Industrial-Grade OEM Exploded-View CAD Kit (v5.0.0).

Pure Python 3.9+ stdlib at import time (`bpy`/`bmesh` imported lazily inside Blender calls).
Supports `--help` and `--self-test` under standard host Python without Blender installed.

10 Reusable OEM Mechanical / Optical / Automotive Generators:
  1. `add_deep_groove_ball_bearing`: Machined inner/outer race rings, chrome steel balls & brass cage.
  2. `add_iris_aperture_ring`: Blackened actuation ring + 7 overlapping curved shutter/iris leaves.
  3. `add_cmos_sensor_module`: LCC ceramic carrier, 24 gold wire-bond pads, iridescent die & glass.
  4. `add_deep_drawn_sheet_metal_cage`: True 3D bent U-channel stamped steel chassis w/ embossed rings.
  5. `add_coaxial_fastener_array`: Coaxial Torx/Phillips micro-screws w/ recess & split washers.
  6. `add_swept_wire_harness`: Multi-strand colored Catmull-Rom wires + shrink boots + JST housings.
  7. `add_industrial_drill_shell`: Faceted power-tool shell w/ 2-speed slot, trigger guard, 7-groove
     TPE grip, 5 countersunk exterior screw wells, tucked louver frame & stamped steel belt hook.
  8. `add_molded_5cell_battery_cradle`: Real molded 5-cell cylindrical holder + H-shaped nickel tabs.
  9. `add_automotive_front_bumper_headlamps_and_steering`: Curved U-wrap bumper fascia, LED projector
     headlamps w/ DRL blades, radiator end-tanks/hoses, steering rack + corrugated boots + tie rods.
 10. `add_automotive_oem_cockpit` & `add_ventilated_brake_assembly`: Multi-tier dash/binnacle/vents/
     touchscreen/3-spoke wheel/shifter console + dual-disc 20-vane cross-drilled Brembo brakes.
"""

from __future__ import annotations

import argparse
import json
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

MM = 0.001

DEFAULT_INDUSTRIAL_SPEC = {
    "bearing_balls": 8,
    "iris_blades": 7,
    "cmos_gold_pads": 24,
    "brake_cooling_vanes": 20,
    "grip_grooves": 7,
    "battery_cells": 5,
}


def _require_bpy():
    import bpy  # type: ignore
    import bmesh  # type: ignore
    from mathutils import Matrix, Vector  # type: ignore
    return bpy, bmesh, Matrix, Vector


def _hollow_ring_bm(bm, cx, cy, cz, r_in, r_out, depth, segs=36, axis="Y"):
    import bmesh  # type: ignore
    from mathutils import Matrix  # type: ignore
    hd = depth * 0.5 * MM
    ri, ro = r_in * MM, r_out * MM
    fi, fo, bi, bo = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        fi.append(bm.verts.new((ri * ca, ri * sa, -hd)))
        fo.append(bm.verts.new((ro * ca, ro * sa, -hd)))
        bi.append(bm.verts.new((ri * ca, ri * sa, hd)))
        bo.append(bm.verts.new((ro * ca, ro * sa, hd)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((fi[i], fo[i], fo[j], fi[j]))
        bm.faces.new((bo[i], bi[i], bi[j], bo[j]))
        bm.faces.new((fo[i], bo[i], bo[j], fo[j]))
        bm.faces.new((bi[i], fi[i], fi[j], bi[j]))
    new_v = fi + fo + bi + bo
    if axis == "Y":
        bmesh.ops.rotate(bm, verts=new_v, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi * 0.5, 3, "X"))
    elif axis == "X":
        bmesh.ops.rotate(bm, verts=new_v, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi * 0.5, 3, "Y"))
    bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=new_v)


def _offset_on_axis(pos_mm: Tuple[float, float, float], axis: str, r: float, ang: float) -> Tuple[float, float, float]:
    px, py, pz = pos_mm
    ca, sa = math.cos(ang) * r, math.sin(ang) * r
    if axis == "Y":
        return (px + ca, py, pz + sa)
    if axis == "X":
        return (px, py + ca, pz + sa)
    return (px + ca, py + sa, pz)


def add_deep_groove_ball_bearing(
    name: str,
    pos_mm: Tuple[float, float, float],
    r_in_mm: float,
    r_out_mm: float,
    width_mm: float,
    balls: int = 8,
    axis: str = "Y",
    col=None,
    mat_race=None,
    mat_ball=None,
    mat_cage=None,
):
    """Real deep-groove ball bearing (608ZZ style): inner/outer races, chrome balls & brass cage."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, _, _ = _require_bpy()
    cx, cy, cz = pos_mm
    t_race = (r_out_mm - r_in_mm) * 0.24
    r_pitch = 0.5 * (r_in_mm + r_out_mm)
    r_ball = (r_out_mm - r_in_mm) * 0.255

    bm_r = bmesh.new()
    _hollow_ring_bm(bm_r, cx, cy, cz, r_in_mm, r_in_mm + t_race, width_mm, segs=40, axis=axis)
    _hollow_ring_bm(bm_r, cx, cy, cz, r_out_mm - t_race, r_out_mm, width_mm, segs=40, axis=axis)
    race = cask._finish_mesh(f"{name}_Races", bm_r, col, mat_race, smooth=True, edge_split_deg=36.0)

    bm_b = bmesh.new()
    for i in range(balls):
        a = 2.0 * math.pi * i / balls
        bx, by, bz = _offset_on_axis(pos_mm, axis, r_pitch, a)
        ret = bmesh.ops.create_uvsphere(bm_b, u_segments=14, v_segments=10, radius=r_ball * MM)
        bmesh.ops.translate(bm_b, vec=(bx * MM, by * MM, bz * MM), verts=ret["verts"])
    ball_obj = cask._finish_mesh(f"{name}_Balls", bm_b, col, mat_ball, smooth=True)

    bm_c = bmesh.new()
    _hollow_ring_bm(bm_c, cx, cy, cz, r_pitch - t_race * 0.35, r_pitch + t_race * 0.35, width_mm * 0.55, segs=36, axis=axis)
    cage = cask._finish_mesh(f"{name}_Cage", bm_c, col, mat_cage, smooth=True, edge_split_deg=36.0)
    return [race, ball_obj, cage]


def add_iris_aperture_ring(
    name: str,
    pos_mm: Tuple[float, float, float],
    r_in_mm: float,
    r_out_mm: float,
    blades: int = 7,
    axis: str = "Y",
    col=None,
    mat_blade=None,
    mat_ring=None,
):
    """Blackened iris/shutter actuation ring with overlapping curved matte-black blades."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, Matrix, _ = _require_bpy()
    cx, cy, cz = pos_mm
    bm_r = bmesh.new()
    _hollow_ring_bm(bm_r, cx, cy, cz, r_out_mm - 2.0, r_out_mm, 1.8, segs=48, axis=axis)
    ring_o = cask._finish_mesh(f"{name}_Ring", bm_r, col, mat_ring, smooth=True, edge_split_deg=36.0)

    bm_bl = bmesh.new()
    r_mid = 0.5 * (r_in_mm + r_out_mm - 2.0)
    bw = (r_out_mm - r_in_mm) * 0.62
    bl = (2.0 * math.pi * r_mid / blades) * 1.18
    for i in range(blades):
        a = 2.0 * math.pi * i / blades
        bx, by, bz = _offset_on_axis(pos_mm, axis, r_mid, a)
        rm = Matrix.Rotation(-a + 0.38, 3, axis)
        cask._add_box_bm(bm_bl, bx, by + (i * 0.08 if axis == "Y" else 0.0), bz, bl, 0.28, bw, rot_mat=rm)
    blade_o = cask._finish_mesh(f"{name}_Blades", bm_bl, col, mat_blade, smooth=False)
    return [ring_o, blade_o]


def add_cmos_sensor_module(
    name: str,
    pos_mm: Tuple[float, float, float],
    w_mm: float = 16.0,
    h_mm: float = 12.0,
    col=None,
    mat_ceramic=None,
    mat_silicon=None,
    mat_gold=None,
    mat_glass=None,
):
    """Iridescent CMOS silicon image sensor on notched ceramic LCC carrier w/ 24 gold bond pads."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, _, _ = _require_bpy()
    cx, cy, cz = pos_mm
    bm_c = bmesh.new()
    cask._add_box_bm(bm_c, cx, cy, cz, w_mm + 4.4, 2.2, h_mm + 4.4)
    bmesh.ops.bevel(bm_c, geom=list(bm_c.edges), offset=0.45 * MM, segments=2, affect="EDGES", clamp_overlap=True)
    cer = cask._finish_mesh(f"{name}_Carrier", bm_c, col, mat_ceramic, smooth=False, edge_split_deg=35.0)

    bm_s = bmesh.new()
    cask._add_box_bm(bm_s, cx, cy - 1.25, cz, w_mm * 0.72, 0.45, h_mm * 0.72)
    die = cask._finish_mesh(f"{name}_SiliconDie", bm_s, col, mat_silicon, smooth=False)

    bm_g = bmesh.new()
    for i in range(6):
        off = -w_mm * 0.44 + i * (w_mm * 0.88 / 5.0)
        cask._add_box_bm(bm_g, cx + off, cy - 1.18, cz + h_mm * 0.56, 1.1, 0.35, 1.5)
        cask._add_box_bm(bm_g, cx + off, cy - 1.18, cz - h_mm * 0.56, 1.1, 0.35, 1.5)
        v_off = -h_mm * 0.40 + i * (h_mm * 0.80 / 5.0)
        cask._add_box_bm(bm_g, cx + w_mm * 0.56, cy - 1.18, cz + v_off, 1.5, 0.35, 1.1)
        cask._add_box_bm(bm_g, cx - w_mm * 0.56, cy - 1.18, cz + v_off, 1.5, 0.35, 1.1)
    pads = cask._finish_mesh(f"{name}_GoldPads", bm_g, col, mat_gold, smooth=False)

    bm_gl = bmesh.new()
    cask._add_box_bm(bm_gl, cx, cy - 1.85, cz, w_mm * 0.86, 0.42, h_mm * 0.86)
    glass = cask._finish_mesh(f"{name}_IRGlass", bm_gl, col, mat_glass, smooth=False)
    return [cer, die, pads, glass]


def add_deep_drawn_sheet_metal_cage(
    name: str,
    cx_mm: float,
    cy_mm: float,
    cz_mm: float,
    outline_2d_mm: Sequence[Tuple[float, float]],
    thickness_mm: float,
    wall_depth_mm: float,
    holes_xyr: Sequence[Tuple[float, float, float]],
    rect_cuts: Sequence[Tuple[float, float, float, float]],
    dimples_xy: Sequence[Tuple[float, float]] = (),
    extra_tabs: Sequence[Tuple[float, float, float, float, float]] = (),
    col=None,
    mat=None,
):
    """True 3D deep-drawn U-channel stamped stainless chassis cage:
    asymmetric punched web + continuous bent perimeter flange walls + embossed stiffening rings."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, _, _ = _require_bpy()
    parts = cask.make_asymmetric_stamped_cage(
        name, cx_mm, cy_mm, cz_mm, outline_2d_mm, thickness_mm,
        holes_xyr, rect_cuts, extra_tabs, col, mat,
    )
    # Continuous bent 3D perimeter U-channel wall strip hugging outer polygon edges!
    bm_w = bmesh.new()
    n = len(outline_2d_mm)
    yf = cy_mm * MM
    yb = (cy_mm + wall_depth_mm) * MM
    ht = thickness_mm * MM
    for i in range(n):
        j = (i + 1) % n
        x0, z0 = outline_2d_mm[i]
        x1, z1 = outline_2d_mm[j]
        seg_len = math.hypot(x1 - x0, z1 - z0)
        if seg_len < 4.0:
            continue
        nx, nz = -(z1 - z0) / seg_len, (x1 - x0) / seg_len
        p0o = bm_w.verts.new(((cx_mm + x0) * MM, yf, (cz_mm + z0) * MM))
        p1o = bm_w.verts.new(((cx_mm + x1) * MM, yf, (cz_mm + z1) * MM))
        p1b = bm_w.verts.new(((cx_mm + x1) * MM, yb, (cz_mm + z1) * MM))
        p0b = bm_w.verts.new(((cx_mm + x0) * MM, yb, (cz_mm + z0) * MM))
        p0i = bm_w.verts.new(((cx_mm + x0) * MM + nx * ht, yf, (cz_mm + z0) * MM + nz * ht))
        p1i = bm_w.verts.new(((cx_mm + x1) * MM + nx * ht, yf, (cz_mm + z1) * MM + nz * ht))
        p1ib = bm_w.verts.new(((cx_mm + x1) * MM + nx * ht, yb, (cz_mm + z1) * MM + nz * ht))
        p0ib = bm_w.verts.new(((cx_mm + x0) * MM + nx * ht, yb, (cz_mm + z0) * MM + nz * ht))
        bm_w.faces.new((p0o, p1o, p1b, p0b))
        bm_w.faces.new((p1i, p0i, p0ib, p1ib))
        bm_w.faces.new((p0b, p1b, p1ib, p0ib))
    parts.append(cask._finish_mesh(f"{name}_DrawnWalls", bm_w, col, mat, smooth=False, edge_split_deg=28.0))

    if dimples_xy:
        bm_d = bmesh.new()
        for dx, dz in dimples_xy:
            _hollow_ring_bm(bm_d, cx_mm + dx, cy_mm - thickness_mm * 0.65, cz_mm + dz, 2.2, 3.8, 0.75, segs=18, axis="Y")
        parts.append(cask._finish_mesh(f"{name}_Emboss", bm_d, col, mat, smooth=True, edge_split_deg=35.0))
    return parts


def add_coaxial_fastener_array(
    prefix: str,
    positions_mm: Sequence[Tuple[float, float, float]],
    radius_mm: float = 1.6,
    shank_mm: float = 5.5,
    axis: str = "Y",
    col=None,
    mat_screw=None,
    mat_cavity=None,
    include_washer: bool = True,
):
    """Crisp coaxial Torx/Phillips micro-screws w/ drive recess, shank & optional split washer."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, _, _ = _require_bpy()
    parts: List[Any] = []
    bm_s = bmesh.new()
    bm_c = bmesh.new()
    bm_w = bmesh.new()
    for px, py, pz in positions_mm:
        cask._add_cyl_bm(bm_s, px, py, pz, radius_mm, radius_mm * 0.92, radius_mm * 0.85, segs=16, axis=axis)
        sx, sy, sz = (
            (px, py + shank_mm * 0.5, pz) if axis == "Y"
            else ((px + shank_mm * 0.5, py, pz) if axis == "X" else (px, py, pz - shank_mm * 0.5))
        )
        cask._add_cyl_bm(bm_s, sx, sy, sz, radius_mm * 0.48, radius_mm * 0.42, shank_mm, segs=12, axis=axis)
        cx, cy, cz = (
            (px, py - radius_mm * 0.44, pz) if axis == "Y"
            else ((px - radius_mm * 0.44, py, pz) if axis == "X" else (px, py, pz + radius_mm * 0.44))
        )
        cask._add_cyl_bm(bm_c, cx, cy, cz, radius_mm * 0.46, radius_mm * 0.36, 0.45, segs=6, axis=axis)
        if include_washer:
            wx, wy, wz = (
                (px, py + radius_mm * 0.58, pz) if axis == "Y"
                else ((px + radius_mm * 0.58, py, pz) if axis == "X" else (px, py, pz - radius_mm * 0.58))
            )
            _hollow_ring_bm(bm_w, wx, wy, wz, radius_mm * 0.56, radius_mm * 1.18, 0.55, segs=18, axis=axis)
    parts.append(cask._finish_mesh(f"{prefix}_Screws", bm_s, col, mat_screw, smooth=True, edge_split_deg=34.0))
    parts.append(cask._finish_mesh(f"{prefix}_Cavities", bm_c, col, mat_cavity, smooth=False))
    if include_washer:
        parts.append(cask._finish_mesh(f"{prefix}_Washers", bm_w, col, mat_screw, smooth=True, edge_split_deg=34.0))
    return parts


def add_swept_wire_harness(
    name: str,
    wire_specs: Sequence[Tuple[str, Sequence[Tuple[float, float, float]], float]],
    jst_start_mm: Optional[Tuple[float, float, float]] = None,
    jst_end_mm: Optional[Tuple[float, float, float]] = None,
    col=None,
    mats_by_color: Optional[Dict[str, Any]] = None,
    mat_housing=None,
    mat_boot=None,
):
    """Multi-strand colored Catmull-Rom wire harness w/ black heat-shrink collars & white JST plugs."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, _, _ = _require_bpy()
    parts: List[Any] = []
    mats_by_color = mats_by_color or {}
    for idx, (cname, wps, rad_mm) in enumerate(wire_specs):
        bm = bmesh.new()
        cask._swept_tube_bm(bm, wps, radius_mm=rad_mm, segs=10, subdiv=7)
        parts.append(cask._finish_mesh(f"{name}_Wire_{idx}_{cname}", bm, col, mats_by_color.get(cname, mat_boot), smooth=True))
    if jst_start_mm is not None:
        bm_j = bmesh.new()
        cask._add_box_bm(bm_j, jst_start_mm[0], jst_start_mm[1], jst_start_mm[2], 12.0, 6.2, 5.2)
        bmesh.ops.bevel(bm_j, geom=list(bm_j.edges), offset=0.6 * MM, segments=2, affect="EDGES", clamp_overlap=True)
        parts.append(cask._finish_mesh(f"{name}_JST_Start", bm_j, col, mat_housing, smooth=False))
    if jst_end_mm is not None:
        bm_e = bmesh.new()
        cask._add_box_bm(bm_e, jst_end_mm[0], jst_end_mm[1], jst_end_mm[2], 12.0, 6.2, 5.2)
        bmesh.ops.bevel(bm_e, geom=list(bm_e.edges), offset=0.6 * MM, segments=2, affect="EDGES", clamp_overlap=True)
        parts.append(cask._finish_mesh(f"{name}_JST_End", bm_e, col, mat_housing, smooth=False))
        bm_bk = bmesh.new()
        cask._add_cyl_bm(bm_bk, jst_end_mm[0], jst_end_mm[1], jst_end_mm[2] + 4.8, 3.8, 3.2, 4.8, segs=14, axis="Z")
        parts.append(cask._finish_mesh(f"{name}_ShrinkBoot", bm_bk, col, mat_boot, smooth=True))
    return parts


def add_industrial_drill_shell(
    name: str,
    x_off_mm: float,
    open_sign: float,
    col,
    mat_shell,
    mat_grip,
    mat_dark,
    mat_steel,
    barrel_z: float = 96.0,
):
    """Smooth Class-A Festool/Makita industrial clamshell matching v5.1 R3 flared-shoe contour
    (zero exterior pierce-throughs, flush mid-barrel louvers, open curved trigger-guard loop)."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, _, _ = _require_bpy()
    parts = cask.make_sculpted_drill_clamshell(name, x_off_mm, open_sign, col, mat_shell, mat_grip, barrel_z=barrel_z)

    # Flush cooling louver slots hugged neatly onto mid-barrel flat flank
    bm_lv = bmesh.new()
    for vi in range(4):
        cask._add_box_bm(bm_lv, x_off_mm - open_sign * 29.8, -6.0 + vi * 4.5, barrel_z + 1.0, 0.6, 1.5, 11.0)
    parts.append(cask._finish_mesh(f"{name}_FlushLouvers", bm_lv, col, mat_dark, smooth=False))

    # Single centered closed curved trigger-guard arch framing Trigger_Shoe cleanly (zero vertical tangent singularity!)
    if open_sign > 0:
        bm_tg = bmesh.new()
        cask._swept_tube_bm(
            bm_tg,
            [(x_off_mm, -32.0, barrel_z - 25.0), (x_off_mm, -35.5, 48.0), (x_off_mm, -30.0, 22.0), (x_off_mm, -10.0, 22.0)],
            radius_mm=3.2, segs=12, subdiv=6,
        )
        parts.append(cask._finish_mesh(f"{name}_TriggerGuard", bm_tg, col, mat_shell, smooth=True))

    # Compact flush-mounted stainless belt-hook clip tucked cleanly on flared shoe flank
    if open_sign > 0:
        bm_bh = bmesh.new()
        cask._add_box_bm(bm_bh, x_off_mm - 34.5, 4.0, -8.0, 1.4, 8.0, 14.0)
        cask._add_box_bm(bm_bh, x_off_mm - 36.5, 4.0, -1.5, 4.2, 8.0, 1.2)
        cask._add_box_bm(bm_bh, x_off_mm - 38.0, 4.0, -10.5, 1.2, 7.2, 18.0)
        parts.append(cask._finish_mesh(f"{name}_BeltClip", bm_bh, col, mat_steel, smooth=False))
    return parts


def add_molded_5cell_battery_cradle(
    name: str,
    cz_mm: float,
    col,
    mat_holder,
    mat_cell,
    mat_nickel,
    mat_dark,
    mat_kapton=None,
    cy_mm: float = 0.0,
):
    """Real Makita/DeWalt-style molded 5-cell cylindrical holder holding 5 18650 cells + H-shaped
    spot-welded nickel collector tabs + top Kapton insulation strip. Outer AABB:
    x in [-34, +34], y in [cy_mm-49, cy_mm+49], z in [cz_mm-11.2, cz_mm+11.4]."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, _, _ = _require_bpy()
    parts: List[Any] = []
    bm_h = bmesh.new()
    for sx in (-28.5, 28.5):
        for i in range(5):
            cy = cy_mm - 38.0 + i * 19.0
            _hollow_ring_bm(bm_h, sx, cy, cz_mm, 9.3, 10.6, 7.2, segs=24, axis="X")
    for sx in (-28.5, 28.5):
        cask._add_box_bm(bm_h, sx, cy_mm, cz_mm + 9.6, 7.2, 95.0, 2.0)
        cask._add_box_bm(bm_h, sx, cy_mm, cz_mm - 9.6, 7.2, 95.0, 2.0)
    parts.append(cask._finish_mesh(f"{name}_CellHolder", bm_h, col, mat_holder, smooth=True, edge_split_deg=34.0))

    for i in range(5):
        cy = cy_mm - 38.0 + i * 19.0
        bm_c = bmesh.new()
        cask._add_cyl_bm(bm_c, 0.0, cy, cz_mm, 9.0, 9.0, 64.0, segs=28, axis="X")
        parts.append(cask._finish_mesh(f"{name}_Cell_{i}", bm_c, col, mat_cell, smooth=True))
        bm_p = bmesh.new()
        cask._add_cyl_bm(bm_p, 32.3, cy, cz_mm, 4.5, 4.5, 1.4, segs=18, axis="X")
        parts.append(cask._finish_mesh(f"{name}_Cap_{i}", bm_p, col, mat_nickel, smooth=True))
        bm_cr = bmesh.new()
        cask._add_cyl_bm(bm_cr, -31.5, cy, cz_mm, 9.15, 9.15, 2.0, segs=22, axis="X")
        parts.append(cask._finish_mesh(f"{name}_Crimp_{i}", bm_cr, col, mat_dark, smooth=True))

    bm_n = bmesh.new()
    for sx in (-33.0, 33.0):
        cask._add_box_bm(bm_n, sx, cy_mm, cz_mm, 0.85, 84.0, 4.6)
        for i in range(5):
            cask._add_box_bm(bm_n, sx, cy_mm - 38.0 + i * 19.0, cz_mm, 0.95, 7.0, 12.0)
    parts.append(cask._finish_mesh(f"{name}_NickelBusbars", bm_n, col, mat_nickel, smooth=False))

    if mat_kapton is not None:
        bm_k = bmesh.new()
        cask._add_box_bm(bm_k, 0.0, cy_mm, cz_mm + 10.9, 46.0, 82.0, 0.25)
        parts.append(cask._finish_mesh(f"{name}_KaptonInsulator", bm_k, col, mat_kapton, smooth=False))
    return parts


def add_automotive_front_bumper_headlamps_and_steering(col, mats, return_groups: bool = False, rad_y_mm: float = -2560.0):
    """Curved wrap-around front bumper fascia, twin LED projector headlamps w/ DRLs, radiator end-tanks
    w/ upper/lower coolant hoses & aluminum steering rack w/ corrugated boots & tie rods.
    When `return_groups=True`, returns dict {'bumper': [...], 'headlamps': [...], 'radiator_tanks': [...], 'steering': [...]}."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, Matrix, _ = _require_bpy()
    bumper_parts: List[Any] = []
    headlamp_parts: List[Any] = []
    rad_parts: List[Any] = []
    steer_parts: List[Any] = []

    # 1. Full-width curved wrap-around U-bumper fascia hugging front coupe corners cleanly!
    bm_fb = bmesh.new()
    pts_u = []
    for i in range(17):
        t = (i / 16.0) * 2.0 - 1.0
        px = t * 885.0
        py = -2165.0 + 345.0 * (t * t)
        pts_u.append((px, py))
    rings = []
    for px, py in pts_u:
        rings.append([
            bm_fb.verts.new((px * MM, (py - 20.0) * MM, 175.0 * MM)),
            bm_fb.verts.new((px * MM, (py - 56.0) * MM, 290.0 * MM)),
            bm_fb.verts.new((px * MM, (py - 28.0) * MM, 535.0 * MM)),
            bm_fb.verts.new((px * MM, (py + 120.0) * MM, 535.0 * MM)),
            bm_fb.verts.new((px * MM, (py + 135.0) * MM, 185.0 * MM)),
        ])
    for i in range(len(rings) - 1):
        for k in range(len(rings[i])):
            kn = (k + 1) % len(rings[i])
            bm_fb.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][kn], rings[i][kn]))
    bm_fb.faces.new(tuple(reversed(rings[0])))
    bm_fb.faces.new(tuple(rings[-1]))
    bumper_parts.append(cask._finish_mesh("Front_AeroBumper_Wrap", bm_fb, col, mats["blue_roof"], smooth=True))

    bm_sp = bmesh.new()
    cask._swept_tube_bm(bm_sp, [(px, py - 38.0, 172.0) for px, py in pts_u], radius_mm=22.0, segs=10, subdiv=3)
    bumper_parts.append(cask._finish_mesh("Front_AeroSplitter_Curved", bm_sp, col, mats["dark_core"], smooth=True))

    # 2. Twin clear-lens LED projector headlamps tucked cleanly inside front fender pockets
    drl_mat = mats.get("drl_white", mats["alloy"])
    for sx in (-1.0, 1.0):
        hx, hy, hz = sx * 545.0, -1910.0, 585.0
        bm_h = bmesh.new()
        cask._add_box_bm(bm_h, 0.0, 0.0, 0.0, 270.0, 140.0, 96.0, rot_mat=Matrix.Rotation(sx * -0.28, 3, "Z"))
        bmesh.ops.bevel(bm_h, geom=list(bm_h.edges), offset=18.0 * MM, segments=3, affect="EDGES", clamp_overlap=True)
        bmesh.ops.translate(bm_h, vec=(hx * MM, hy * MM, hz * MM), verts=bm_h.verts)
        headlamp_parts.append(cask._finish_mesh(f"Headlamp_Housing_{sx:+.0f}", bm_h, col, mats["dark_core"], smooth=True))
        bm_pr = bmesh.new()
        for ox in (-54.0, 50.0):
            cask._add_cyl_bm(bm_pr, hx + ox, hy - 56.0, hz + 6.0, 34.0, 26.0, 42.0, segs=22, axis="Y")
        headlamp_parts.append(cask._finish_mesh(f"Headlamp_Projectors_{sx:+.0f}", bm_pr, col, mats["alloy"], smooth=True))
        bm_dr = bmesh.new()
        cask._add_box_bm(bm_dr, hx, hy - 74.0, hz - 30.0, 230.0, 18.0, 14.0, rot_mat=Matrix.Rotation(sx * -0.28, 3, "Z"))
        headlamp_parts.append(cask._finish_mesh(f"Headlamp_DRL_{sx:+.0f}", bm_dr, col, drl_mat, smooth=False))

    # 3. Radiator upper/lower end tanks + compact swept coolant hoses attached to rad_y_mm
    for tz in (175.0, 705.0):
        bm_tk = bmesh.new()
        cask._add_box_bm(bm_tk, 0.0, rad_y_mm, tz, 900.0, 100.0, 46.0)
        bmesh.ops.bevel(bm_tk, geom=list(bm_tk.edges), offset=12.0 * MM, segments=2, affect="EDGES", clamp_overlap=True)
        rad_parts.append(cask._finish_mesh(f"Rad_EndTank_{tz:.0f}", bm_tk, col, mats["cast_dark"], smooth=True))
    for sx, z_start in ((-360.0, 665.0), (360.0, 240.0)):
        bm_hs = bmesh.new()
        cask._swept_tube_bm(
            bm_hs,
            [(sx, rad_y_mm + 45.0, z_start), (sx * 1.02, rad_y_mm + 160.0, z_start + (25 if z_start < 400 else -40)), (sx * 0.85, rad_y_mm + 275.0, 500.0), (sx * 0.72, -1620.0 if rad_y_mm > -2100.0 else rad_y_mm + 340.0, 480.0)],
            radius_mm=22.0, segs=12, subdiv=6,
        )
        rad_parts.append(cask._finish_mesh(f"Rad_CoolantHose_{sx:+.0f}", bm_hs, col, mats["dark_core"], smooth=True))

    # 4. Aluminum steering rack + corrugated rubber boots + steel tie rods to front uprights
    bm_sr = bmesh.new()
    cask._add_cyl_bm(bm_sr, 0.0, -1240.0, 320.0, 28.0, 28.0, 960.0, segs=20, axis="X")
    steer_parts.append(cask._finish_mesh("Steering_RackHousing", bm_sr, col, mats["alloy"], smooth=True))
    for sx in (-1.0, 1.0):
        bm_bt = bmesh.new()
        for bi in range(4):
            cask._add_cyl_bm(bm_bt, sx * (495.0 + bi * 22.0), -1240.0, 320.0, 34.0 if bi % 2 == 0 else 22.0, 22.0 if bi % 2 == 0 else 34.0, 22.0, segs=16, axis="X")
        steer_parts.append(cask._finish_mesh(f"Steering_Boot_{sx:+.0f}", bm_bt, col, mats["dark_core"], smooth=True))
        bm_tr = bmesh.new()
        cask._add_cyl_bm(bm_tr, sx * 685.0, -1240.0, 320.0, 12.0, 12.0, 240.0, segs=12, axis="X")
        steer_parts.append(cask._finish_mesh(f"Steering_TieRod_{sx:+.0f}", bm_tr, col, mats["rotor"], smooth=True))
    if return_groups:
        return {"bumper": bumper_parts, "headlamps": headlamp_parts, "radiator_tanks": rad_parts, "steering": steer_parts}
    return bumper_parts + headlamp_parts + rad_parts + steer_parts


def add_automotive_oem_cockpit(col, mats):
    """Multi-tier curved cockpit dashboard: hooded dual-dial binnacle, floating glossy touchscreen,
    4 slatted silver-rimmed HVAC vents, sculpted 3-spoke steering wheel & shifter console."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, Matrix, _ = _require_bpy()
    parts: List[Any] = []
    def _bx(tag, cx, cy, cz, sx, sy, sz, mat, bev=14.0, rx=0.0):
        bm = bmesh.new()
        rm = Matrix.Rotation(rx, 3, "X") if abs(rx) > 1e-4 else None
        cask._add_box_bm(bm, 0.0, 0.0, 0.0, sx, sy, sz, rot_mat=rm)
        if bev > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev * MM, segments=3, affect="EDGES", clamp_overlap=True)
        bmesh.ops.translate(bm, vec=(cx * MM, cy * MM, cz * MM), verts=bm.verts)
        return cask._finish_mesh(tag, bm, col, mat, smooth=True)

    # Curved multi-tier dash deck + hooded instrument binnacle
    parts.append(_bx("Dash_UpperDeck", 0.0, -700.0, 885.0, 1340.0, 310.0, 105.0, mats["dark_core"], bev=32.0))
    parts.append(_bx("Dash_LowerKnee", 0.0, -640.0, 745.0, 1290.0, 240.0, 175.0, mats["cast_dark"], bev=28.0))
    parts.append(_bx("Dash_BinnacleHood", -340.0, -685.0, 965.0, 380.0, 185.0, 92.0, mats["dark_core"], bev=26.0))
    for gx in (-415.0, -265.0):
        bm_g = bmesh.new()
        _hollow_ring_bm(bm_g, gx, -588.0, 955.0, 44.0, 56.0, 18.0, segs=28, axis="Y")
        parts.append(cask._finish_mesh(f"Dash_GaugeRing_{gx:+.0f}", bm_g, col, mats["alloy"], smooth=True))

    # Floating center infotainment touchscreen w/ glossy screen face
    parts.append(_bx("Dash_ScreenBezel", 0.0, -565.0, 925.0, 285.0, 22.0, 165.0, mats["alloy"], bev=8.0, rx=-0.16))
    parts.append(_bx("Dash_ScreenGlass", 0.0, -552.0, 925.0, 268.0, 12.0, 148.0, mats["sunroof_tint"], bev=4.0, rx=-0.16))

    # 4 slatted silver-rimmed HVAC air vents
    for vx in (-555.0, -145.0, 145.0, 555.0):
        parts.append(_bx(f"Dash_Vent_{vx:+.0f}", vx, -545.0, 825.0, 108.0, 24.0, 48.0, mats["alloy"], bev=6.0))

    # 3-spoke sculpted sports steering wheel (torus rim + 3 spokes + central boss + column)
    bm_sw = bmesh.new()
    segs_r, segs_p = 36, 12
    R, r = 165.0 * MM, 18.0 * MM
    rings = []
    for i in range(segs_r):
        a = 2.0 * math.pi * i / segs_r
        ca, sa = math.cos(a), math.sin(a)
        rings.append([
            bm_sw.verts.new(((-340.0 * MM) + (R + r * math.cos(2 * math.pi * k / segs_p)) * ca, -490.0 * MM + r * math.sin(2 * math.pi * k / segs_p), 905.0 * MM + (R + r * math.cos(2 * math.pi * k / segs_p)) * sa))
            for k in range(segs_p)
        ])
    for i in range(segs_r):
        j = (i + 1) % segs_r
        for k in range(segs_p):
            kn = (k + 1) % segs_p
            bm_sw.faces.new((rings[i][k], rings[j][k], rings[j][kn], rings[i][kn]))
    parts.append(cask._finish_mesh("Steering_Rim", bm_sw, col, mats["dark_core"], smooth=True))
    bm_hb = bmesh.new()
    cask._add_cyl_bm(bm_hb, -340.0, -495.0, 905.0, 58.0, 54.0, 48.0, segs=24, axis="Y")
    for sa in (0.0, math.pi, -math.pi * 0.5):
        rm = Matrix.Rotation(sa, 3, "Y")
        cask._add_box_bm(bm_hb, -340.0 + math.cos(sa) * 98.0, -492.0, 905.0 + math.sin(sa) * 98.0, 118.0, 18.0, 32.0, rot_mat=rm)
    cask._add_cyl_bm(bm_hb, -340.0, -565.0, 885.0, 26.0, 26.0, 160.0, segs=16, axis="Y")
    parts.append(cask._finish_mesh("Steering_SpokesHub", bm_hb, col, mats["cast_dark"], smooth=True))

    # Sculpted center tunnel console + brushed trim bezel + metallic gear selector
    parts.append(_bx("Center_Console", 0.0, -100.0, 520.0, 240.0, 1080.0, 265.0, mats["dark_core"], bev=34.0))
    parts.append(_bx("Console_Trim", 0.0, -180.0, 654.0, 165.0, 560.0, 14.0, mats["alloy"], bev=5.0))
    bm_gs = bmesh.new()
    cask._add_cyl_bm(bm_gs, 0.0, -290.0, 695.0, 18.0, 22.0, 84.0, segs=16, axis="Z")
    parts.append(cask._finish_mesh("Console_Shifter", bm_gs, col, mats["alloy"], smooth=True))
    return parts


def add_ventilated_brake_assembly(prefix: str, hx, hy, hz, ssign: float, col, mats, rotor_x_offset_mm: float = 215.0):
    """Dual-disc ventilated cross-drilled/slotted brake rotor w/ 20 internal radial cooling vanes
    + multi-piston crimson Brembo caliper w/ metallic bridge bolts."""
    import class_a_surfacing_kit as cask  # type: ignore
    _, bmesh, Matrix, _ = _require_bpy()
    rx = hx + ssign * rotor_x_offset_mm
    out: List[Any] = []
    bm_r = bmesh.new()
    _hollow_ring_bm(bm_r, rx - ssign * 10.5, hy, hz, 74.0, 188.0, 8.5, segs=56, axis="X")
    _hollow_ring_bm(bm_r, rx + ssign * 10.5, hy, hz, 74.0, 188.0, 8.5, segs=56, axis="X")
    _hollow_ring_bm(bm_r, rx, hy, hz, 36.0, 78.0, 44.0, segs=28, axis="X")
    for v in range(20):
        va = 2.0 * math.pi * v / 20.0
        rm = Matrix.Rotation(-va, 3, "X")
        cask._add_box_bm(bm_r, rx, hy + math.cos(va) * 130.0, hz + math.sin(va) * 130.0, 14.0, 96.0, 7.0, rot_mat=rm)
    out.append(cask._finish_mesh(f"{prefix}_VentRotor", bm_r, col, mats["rotor"], smooth=True, edge_split_deg=34.0))

    bm_dh = bmesh.new()
    for d in range(12):
        da = 2.0 * math.pi * d / 12.0
        for rr in (108.0, 152.0):
            cask._add_cyl_bm(bm_dh, rx, hy + math.cos(da) * rr, hz + math.sin(da) * rr, 8.5, 8.5, 34.0, segs=10, axis="X")
    out.append(cask._finish_mesh(f"{prefix}_RotorHoles", bm_dh, col, mats["dark_core"], smooth=False))

    bm_cal = bmesh.new()
    cask._add_box_bm(bm_cal, 0.0, 0.0, 0.0, 62.0, 92.0, 162.0)
    bmesh.ops.bevel(bm_cal, geom=list(bm_cal.edges), offset=16.0 * MM, segments=3, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm_cal, vec=((rx + ssign * 14.0) * MM, (hy - 134.0) * MM, (hz + 64.0) * MM), verts=bm_cal.verts)
    out.append(cask._finish_mesh(f"{prefix}_Caliper", bm_cal, col, mats["crimson"], smooth=True))
    bm_cb = bmesh.new()
    for bz_o in (-38.0, 38.0):
        cask._add_cyl_bm(bm_cb, rx + ssign * 46.0, hy - 142.0, hz + 64.0 + bz_o, 8.0, 8.0, 12.0, segs=6, axis="X")
    out.append(cask._finish_mesh(f"{prefix}_CaliperBolts", bm_cb, col, mats["alloy"], smooth=False))
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Industrial-grade OEM exploded-view CAD kit (v5.0.0).")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)
    if args.self_test:
        assert DEFAULT_INDUSTRIAL_SPEC["brake_cooling_vanes"] == 20
        assert DEFAULT_INDUSTRIAL_SPEC["iris_blades"] == 7
        assert _offset_on_axis((10.0, 20.0, 30.0), "Y", 5.0, 0.0) == (15.0, 20.0, 30.0)
        print(json.dumps({"ok": True, "spec": DEFAULT_INDUSTRIAL_SPEC}, indent=2))
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
