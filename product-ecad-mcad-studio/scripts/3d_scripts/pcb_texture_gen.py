#!/usr/bin/env python3
"""Industrial-grade 4-map UV-aligned PBR PCB texture generator (optional Pillow).

Generates exact 1:1 physical-scale maps for ANY PCB layout:
  1. `<slug>_basecolor.png` (sRGB)      — solder mask, copper pours, 45-deg traces, ENIG/HASL pads, stitched vias, fiducials, crisp silkscreen
  2. `<slug>_metallic.png`  (Non-Color) — true Metallic=1.0 mask on exposed pads, via rings, fiducials & mounting crowns (0.0 on solder mask)
  3. `<slug>_roughness.png` (Non-Color) — gleaming pads (0.17), smooth copper-backed mask (0.30), FR-4 dielectric gaps (0.42), matte silkscreen (0.64)
  4. `<slug>_bump.png`      (Non-Color) — 35 um raised copper trace/pour relief, fiberglass weave micro-grid, recessed drill bores & milled slots

Lazy-imports Pillow so `--help` always exits 0 even if Pillow is absent.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def _load_pil():
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore
        return Image, ImageDraw, ImageFont
    except ImportError:
        return None


def _get_font(ImageFont, size: int):
    for candidate in (
        "arialbd.ttf",
        "arial.ttf",
        "DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/consolab.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        try:
            return ImageFont.truetype(candidate, size=size)
        except Exception:
            continue
    return ImageFont.load_default()


def generate_pcb_textures(
    pcb_info: Dict[str, Any],
    components: List[Dict[str, Any]],
    out_dir: Path,
    px_per_mm: int = 14,
    solder_mask_color: str = "green",
    pad_finish: str = "enig",
    solder_mask_finish: str = "matte",
) -> Dict[str, Any]:
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil
    from PIL import ImageChops  # type: ignore

    pcx, pcy, _ = [float(v) for v in pcb_info["center_mm"]]
    psx, psy, _ = [float(v) for v in pcb_info["size_mm"]]
    pname = str(pcb_info.get("name", "Main_Power_PCB"))
    x_min, y_min = pcx - psx / 2.0, pcy - psy / 2.0

    w = max(320, int(round(psx * px_per_mm)))
    h = max(320, int(round(psy * px_per_mm)))

    color_key = solder_mask_color.strip().lower()
    if color_key == "black":
        mask_bare = (15, 17, 20, 255)
        pour_rgb = (23, 26, 31, 255)
        trace_rgb = (33, 37, 44, 255)
    elif color_key == "blue":
        mask_bare = (9, 26, 58, 255)
        pour_rgb = (14, 40, 86, 255)
        trace_rgb = (22, 56, 116, 255)
    else:  # authentic industrial Taiyo PSR-4000 deep olive-emerald LPI solder mask (never candy neon green!)
        mask_bare = (8, 30, 17, 255)
        pour_rgb = (15, 48, 26, 255)
        trace_rgb = (26, 70, 36, 255)

    pad_gold = (224, 180, 74, 255)
    pad_silver = (206, 212, 220, 255)
    pad_primary = pad_gold if pad_finish.lower() == "enig" else pad_silver
    silk_white = (224, 228, 232, 255)
    slot_dark = (10, 12, 14, 255)

    # Matte granular dry-film LPI solder mask roughness defaults (v2.1.0 anti-gloss!)
    matte_mask = solder_mask_finish.strip().lower() != "satin"
    r_bare = 184 if matte_mask else 112    # ~0.72 matte bare FR-4 vs 0.44 satin
    r_pour = 158 if matte_mask else 84     # ~0.62 matte copper-backed pour vs 0.33 satin
    r_trace = 148 if matte_mask else 74    # ~0.58 matte covered trace vs 0.29 satin
    r_silk = 204                           # ~0.80 chalky matte white epoxy silkscreen

    # 4 PBR maps: Color (RGBA), Metallic (L), Roughness (L), Bump/Height (L)
    img_c = Image.new("RGBA", (w, h), mask_bare)
    img_m = Image.new("L", (w, h), 0)
    img_r = Image.new("L", (w, h), r_bare)
    img_b = Image.new("L", (w, h), 96)   # base FR-4 height

    dc = ImageDraw.Draw(img_c)
    dm = ImageDraw.Draw(img_m)
    dr = ImageDraw.Draw(img_r)
    db = ImageDraw.Draw(img_b)

    def _to_px(x_mm: float, y_mm: float) -> Tuple[int, int]:
        u = (x_mm - x_min) / psx
        v = (y_mm - y_min) / psy
        return int(round(u * w)), int(round((1.0 - v) * h))

    def _rect_mm(cx: float, cy: float, sx: float, sy: float) -> Tuple[int, int, int, int]:
        x0, y0 = _to_px(cx - sx / 2.0, cy + sy / 2.0)
        x1, y1 = _to_px(cx + sx / 2.0, cy - sy / 2.0)
        return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

    def _draw_copper_trace(
        pts_mm: List[Tuple[float, float]],
        width_mm: float = 0.45,
        exposed_metal: bool = False,
        brass_tint: bool = True,
    ):
        if len(pts_mm) < 2:
            return
        pts = [_to_px(x, y) for x, y in pts_mm]
        pw = max(2, int(round(width_mm * px_per_mm)))
        # Subtle dark isolation moat around trace so it pops cleanly over ground pours
        moat_w = pw + max(2, int(round(0.34 * px_per_mm)))
        dc.line(pts, fill=mask_bare, width=moat_w, joint="curve")
        db.line(pts, fill=84, width=moat_w, joint="curve")
        if exposed_metal:
            # Solder-mask-opened raw brass / ENIG copper surface trace (Tier 4: Metallic=1.0, crisp low roughness!)
            mcol = (218, 174, 78, 255) if brass_tint else (204, 126, 66, 255)
            dc.line(pts, fill=mcol, width=pw, joint="curve")
            dm.line(pts, fill=255, width=pw, joint="curve")
            dr.line(pts, fill=36, width=pw, joint="curve")
            db.line(pts, fill=216, width=pw, joint="curve")
            # Teardrop circular end-caps for realistic PCB copper-to-pad junction
            tr_r = max(2, int(round(pw * 0.68)))
            for ex, ey in (pts[0], pts[-1]):
                dc.ellipse((ex - tr_r, ey - tr_r, ex + tr_r, ey + tr_r), fill=mcol)
                dm.ellipse((ex - tr_r, ey - tr_r, ex + tr_r, ey + tr_r), fill=255)
                dr.ellipse((ex - tr_r, ey - tr_r, ex + tr_r, ey + tr_r), fill=36)
                db.ellipse((ex - tr_r, ey - tr_r, ex + tr_r, ey + tr_r), fill=218)
        else:
            # Raised copper trace underneath matte LPI solder mask
            dc.line(pts, fill=trace_rgb, width=pw, joint="curve")
            dr.line(pts, fill=r_trace, width=pw, joint="curve")
            db.line(pts, fill=182, width=pw, joint="curve")

    def _draw_test_pad(x_mm: float, y_mm: float, d_mm: float = 1.35):
        vx, vy = _to_px(x_mm, y_mm)
        ro = max(3, int(round(d_mm * 0.5 * px_per_mm)))
        rc = ro + max(2, int(round(0.22 * px_per_mm)))
        dc.ellipse((vx - rc, vy - rc, vx + rc, vy + rc), fill=mask_bare)
        dc.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=(224, 180, 74, 255))
        dm.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=255)
        dr.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=36)
        db.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=214)

    def _draw_via(x_mm: float, y_mm: float, od_mm: float = 0.72, drill_mm: float = 0.34, tented: bool = False):
        vx, vy = _to_px(x_mm, y_mm)
        ro = max(2, int(round(od_mm * 0.5 * px_per_mm)))
        ri = max(1, int(round(drill_mm * 0.5 * px_per_mm)))
        if tented:
            dc.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=trace_rgb)
            db.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=168)
        else:
            dc.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=pad_primary)
            dm.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=255)
            dr.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=46)
            db.ellipse((vx - ro, vy - ro, vx + ro, vy + ro), fill=192)
        dc.ellipse((vx - ri, vy - ri, vx + ri, vy + ri), fill=slot_dark)
        dm.ellipse((vx - ri, vy - ri, vx + ri, vy + ri), fill=0)
        dr.ellipse((vx - ri, vy - ri, vx + ri, vy + ri), fill=228)
        db.ellipse((vx - ri, vy - ri, vx + ri, vy + ri), fill=14)

    def _draw_pad(
        x_mm: float,
        y_mm: float,
        pw_mm: float,
        ph_mm: float,
        round_pad: bool = False,
        gold: bool = False,
        oval_slot: bool = False,
    ):
        box = _rect_mm(x_mm, y_mm, pw_mm, ph_mm)
        # Solder-mask expansion clearance dark ring
        moat = (box[0] - 2, box[1] - 2, box[2] + 2, box[3] + 2)
        pcol = pad_gold if gold else pad_primary
        if round_pad:
            dc.ellipse(moat, fill=mask_bare)
            dc.ellipse(box, fill=pcol)
            dm.ellipse(box, fill=255)
            dr.ellipse(box, fill=42)
            db.ellipse(box, fill=198)
            cxp, cyp = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
            hr = max(2, int(min(pw_mm, ph_mm) * 0.25 * px_per_mm))
            dc.ellipse((cxp - hr, cyp - hr, cxp + hr, cyp + hr), fill=slot_dark)
            dm.ellipse((cxp - hr, cyp - hr, cxp + hr, cyp + hr), fill=0)
            dr.ellipse((cxp - hr, cyp - hr, cxp + hr, cyp + hr), fill=228)
            db.ellipse((cxp - hr, cyp - hr, cxp + hr, cyp + hr), fill=14)
        elif oval_slot:
            rad = max(2, min(box[2] - box[0], box[3] - box[1]) // 2)
            dc.rounded_rectangle(moat, radius=rad + 2, fill=mask_bare)
            dc.rounded_rectangle(box, radius=rad, fill=pcol)
            dm.rounded_rectangle(box, radius=rad, fill=255)
            dr.rounded_rectangle(box, radius=rad, fill=42)
            db.rounded_rectangle(box, radius=rad, fill=198)
            inner = (box[0] + max(2, rad // 2), box[1] + max(2, rad // 2), box[2] - max(2, rad // 2), box[3] - max(2, rad // 2))
            if inner[2] > inner[0] and inner[3] > inner[1]:
                dc.rounded_rectangle(inner, radius=max(1, rad // 2), fill=slot_dark)
                dm.rounded_rectangle(inner, radius=max(1, rad // 2), fill=0)
                db.rounded_rectangle(inner, radius=max(1, rad // 2), fill=14)
        else:
            dc.rectangle(moat, fill=mask_bare)
            dc.rectangle(box, fill=pcol)
            dm.rectangle(box, fill=255)
            dr.rectangle(box, fill=42)
            db.rectangle(box, fill=196)

    # 1. Subtle woven fiberglass FR-4 substrate texture in bump map + large copper ground-plane pours
    weave_step = max(3, int(round(0.42 * px_per_mm)))
    for gx in range(0, w, weave_step):
        db.line((gx, 0, gx, h), fill=104, width=1)
    for gy in range(0, h, weave_step):
        db.line((0, gy, w, gy), fill=102, width=1)

    # Ground-plane copper pour zones inset 1.8 mm from board edge (split cleanly if HV slot exists)
    hv_slot_y = pcb_info.get("hv_slot_y_mm")
    if hv_slot_y is None and color_key == "green" and pname == "Main_Power_PCB":
        hv_slot_y = -40.0

    inset = 2.0
    if hv_slot_y is not None:
        # Upper HV copper islands + Lower LV solid GND pour
        pour_zones = [
            (pcx, (pcy + psy / 2.0 - inset + float(hv_slot_y) + 4.5) / 2.0, psx - 2 * inset, max(4.0, (pcy + psy / 2.0 - inset) - (float(hv_slot_y) + 4.5))),
            (pcx, (pcy - psy / 2.0 + inset + float(hv_slot_y) - 4.5) / 2.0, psx - 2 * inset, max(4.0, (float(hv_slot_y) - 4.5) - (pcy - psy / 2.0 + inset))),
        ]
    else:
        # Partitioned copper pour islands (power / digital / RF zones) separated by clean 1.0 mm isolation channels
        pour_zones = [
            (pcx - psx * 0.24, pcy, psx * 0.45, psy - 2 * inset),
            (pcx + psx * 0.25, pcy, psx * 0.44, psy - 2 * inset),
        ]
    for zx, zy, zsx, zsy in pour_zones:
        zb = _rect_mm(zx, zy, zsx, zsy)
        dc.rounded_rectangle(zb, radius=max(4, int(1.2 * px_per_mm)), fill=pour_rgb)
        dr.rounded_rectangle(zb, radius=max(4, int(1.2 * px_per_mm)), fill=r_pour)
        db.rounded_rectangle(zb, radius=max(4, int(1.2 * px_per_mm)), fill=152)

    # 2. Perimeter GND stitching via fence + optical fiducials + corner plated mounting holes
    via_pitch = 6.5
    nx_v = max(4, int((psx - 18.0) / via_pitch))
    ny_v = max(3, int((psy - 18.0) / via_pitch))
    for i in range(nx_v + 1):
        vx_mm = x_min + 9.0 + (psx - 18.0) * (i / nx_v)
        _draw_via(vx_mm, y_min + 2.4, od_mm=0.75, drill_mm=0.35)
        _draw_via(vx_mm, y_min + psy - 2.4, od_mm=0.75, drill_mm=0.35)
    for j in range(1, ny_v):
        vy_mm = y_min + 9.0 + (psy - 18.0) * (j / ny_v)
        _draw_via(x_min + 2.4, vy_mm, od_mm=0.75, drill_mm=0.35)
        _draw_via(x_min + psx - 2.4, vy_mm, od_mm=0.75, drill_mm=0.35)

    # 3 optical alignment fiducial marks (gold circle inside dark clearance ring)
    for fx, fy in [
        (x_min + 10.5, y_min + 5.5),
        (x_min + psx - 10.5, y_min + 5.5),
        (x_min + psx - 10.5, y_min + psy - 5.5),
    ]:
        fpx, fpy = _to_px(fx, fy)
        r_clr = max(4, int(1.1 * px_per_mm))
        r_gld = max(2, int(0.5 * px_per_mm))
        dc.ellipse((fpx - r_clr, fpy - r_clr, fpx + r_clr, fpy + r_clr), fill=mask_bare)
        dc.ellipse((fpx - r_gld, fpy - r_gld, fpx + r_gld, fpy + r_gld), fill=pad_gold)
        dm.ellipse((fpx - r_gld, fpy - r_gld, fpx + r_gld, fpy + r_gld), fill=255)
        dr.ellipse((fpx - r_gld, fpy - r_gld, fpx + r_gld, fpy + r_gld), fill=38)
        db.ellipse((fpx - r_gld, fpy - r_gld, fpx + r_gld, fpy + r_gld), fill=196)

    # 3. Routed copper bus & 45-degree signal traces for ANY board!
    board_comps = [c for c in components if (c.get("pcb_name") or c.get("pcb")) == pname]

    # Explicit board traces if defined on pcb_info (supports exposed brass/copper traces!)
    for tr in (pcb_info.get("traces") or []):
        _draw_copper_trace(
            [(float(p[0]), float(p[1])) for p in tr["points"]],
            width_mm=float(tr.get("width_mm", 0.55)),
            exposed_metal=bool(tr.get("exposed_metal", False)),
            brass_tint=bool(tr.get("brass_tint", True)),
        )
    # Explicit exposed gold/brass test pads if defined on pcb_info
    for tp in (pcb_info.get("test_pads") or []):
        _draw_test_pad(float(tp[0]), float(tp[1]), d_mm=float(tp[2]) if len(tp) > 2 else 1.35)

    if color_key == "green" and pname == "Main_Power_PCB":
        power_chains = [
            [(104, 94), (76, 94), (52, 94), (27.5, 88), (-2, 86)],
            [(27.5, 88), (15, 62), (15, 9.1)],
            [(15, 9.1), (16, 38), (98, 36), (104, 6)],
            [(50, 9.5), (60, 38), (104, -14)],
        ]
        for chain in power_chains:
            _draw_copper_trace(chain, width_mm=3.2)
        lv_chains = [
            [(18, -68), (18, -58), (28, -62), (38, -54), (54, -54)],
            [(18, -68), (28, -68), (44, -76), (70, -76), (84, -76), (106, -72)],
            [(18, -68), (18, -86)],
            [(18, -68), (8, -64), (-4, -74)],
            [(54, -54), (50, -34), (50, 9.5)],
            [(18, -68), (36, -86)],
            [(76, -58), (90, -54), (106, -72)],
        ]
        for chain in lv_chains:
            _draw_copper_trace(chain, width_mm=0.65)
    else:
        # Auto-generate realistic 45-degree Manhattan+chamfer copper traces linking neighboring components!
        sorted_c = sorted(board_comps, key=lambda c: (round(float(c["pos_mm"][1]) / 12.0), float(c["pos_mm"][0])))
        for i in range(len(sorted_c) - 1):
            c0, c1 = sorted_c[i], sorted_c[i + 1]
            x0, y0 = float(c0["pos_mm"][0]), float(c0["pos_mm"][1])
            x1, y1 = float(c1["pos_mm"][0]), float(c1["pos_mm"][1])
            if math.hypot(x1 - x0, y1 - y0) > 48.0:
                continue
            # Draw 2–4 parallel 45-deg traces (signal buses or wide power lanes for power parts)
            k0 = str(c0.get("recipe_kind") or "")
            is_pwr = k0 in ("em_relay", "mkp_cap", "to_tab", "bridge_gbu", "copper_busbar", "shielded_smd_inductor", "screw_terminal", "fuse_clips", "electrolytic_cap")
            n_lanes = 2 if is_pwr else 3
            tw = 1.15 if is_pwr else 0.36
            sp = 2.0 if is_pwr else 0.85
            for lane in range(n_lanes):
                off = (lane - (n_lanes - 1) / 2.0) * sp
                xm = (x0 + x1) * 0.5 + off
                dy = y1 - y0
                # Expose select high-current power traces as gleaming bare brass/ENIG copper rails!
                expose_rail = is_pwr and (lane == 0) and (abs(x1 - x0) > 10.0)
                if abs(dy) < 1.5:
                    _draw_copper_trace([(x0, y0 + off), (x1, y1 + off)], width_mm=tw, exposed_metal=expose_rail, brass_tint=True)
                else:
                    jog = min(abs(x1 - x0) * 0.25, abs(dy) * 0.5)
                    sgn_x = 1.0 if x1 >= x0 else -1.0
                    _draw_copper_trace(
                        [(x0, y0 + off), (xm - sgn_x * jog, y0 + off), (xm + sgn_x * jog, y1 + off), (x1, y1 + off)],
                        width_mm=tw,
                        exposed_metal=expose_rail,
                        brass_tint=True,
                    )
                if lane == 0 and abs(x1 - x0) > 8.0:
                    _draw_via(xm, y0 + off + (1.6 if y0 < pcy else -1.6), od_mm=0.68, drill_mm=0.32)

        # Extra vertical trunk buses & exposed brass calibration test pads so macro views show real metallic PCB contacts!
        for idx_c, c in enumerate(board_comps):
            cx, cy = float(c["pos_mm"][0]), float(c["pos_mm"][1])
            kind = str(c.get("recipe_kind") or "")
            if kind in ("qfp", "soic", "qfn", "usb_c_16p", "fpc_zif"):
                for k in range(-2, 3):
                    ox = cx + k * 1.1
                    _draw_copper_trace([(ox, cy), (ox, cy - 6.5), (ox + k * 0.9, cy - 9.5)], width_mm=0.32, exposed_metal=(k == 0 and color_key == "black"), brass_tint=True)
                    _draw_via(ox + k * 0.9, cy - 10.2, od_mm=0.64, drill_mm=0.30)
                _draw_test_pad(cx + 4.8, cy - 5.2, d_mm=1.25)
            elif idx_c % 5 == 0:
                _draw_test_pad(cx, cy + (4.2 if cy < pcy else -4.2), d_mm=1.15)

    # Optional milled HV/LV isolation slot with yellow hazard silkscreen
    if hv_slot_y is not None:
        sx0, sy0, sx1, sy1 = _rect_mm(pcx, float(hv_slot_y), psx - 16.0, 2.2)
        dc.rounded_rectangle((sx0, sy0, sx1, sy1), radius=6, fill=slot_dark, outline=(240, 200, 36, 255), width=3)
        dm.rounded_rectangle((sx0, sy0, sx1, sy1), radius=6, fill=0)
        dr.rounded_rectangle((sx0, sy0, sx1, sy1), radius=6, fill=225)
        db.rounded_rectangle((sx0, sy0, sx1, sy1), radius=6, fill=8)
        f_warn = _get_font(ImageFont, max(14, int(2.2 * px_per_mm)))
        wx, wy = _to_px(pcx - min(42.0, psx * 0.34), float(hv_slot_y) + 3.6)
        dc.text((wx, wy), "HV / LV ISOLATION >= 6.4mm", fill=(245, 220, 72, 255), font=f_warn)

    # Corner plated ENIG mounting holes with radial via rings
    m_off = float(pcb_info.get("mount_hole_inset_mm", 5.0 if psx < 120 else 6.0))
    for mx, my in [
        (x_min + m_off, y_min + m_off),
        (x_min + psx - m_off, y_min + m_off),
        (x_min + m_off, y_min + psy - m_off),
        (x_min + psx - m_off, y_min + psy - m_off),
    ]:
        _draw_pad(mx, my, 5.4, 5.4, round_pad=True, gold=True)
        for vi in range(6):
            ang = vi * math.pi / 3.0
            _draw_via(mx + 2.1 * math.cos(ang), my + 2.1 * math.sin(ang), od_mm=0.55, drill_mm=0.28)

    # 4. Crisp board perimeter silkscreen (chalky matte epoxy ink)
    b_ins = max(4, int(round(0.6 * px_per_mm)))
    dc.rectangle((b_ins, b_ins, w - b_ins - 1, h - b_ins - 1), outline=silk_white, width=max(2, int(0.18 * px_per_mm)))
    dr.rectangle((b_ins, b_ins, w - b_ins - 1, h - b_ins - 1), outline=r_silk, width=max(2, int(0.18 * px_per_mm)))

    # 5. Component footprints, true metallic pads, Pin-1 / '+' marks, and crisp non-occluded ref silkscreen
    font_ref = _get_font(ImageFont, max(14, int(2.2 * px_per_mm)))
    font_sm = _get_font(ImageFont, max(11, int(1.65 * px_per_mm)))

    for comp in board_comps:
        cx, cy = float(comp["pos_mm"][0]), float(comp["pos_mm"][1])
        sx, sy = float(comp["bbox_mm"][0]), float(comp["bbox_mm"][1])
        ref = str(comp.get("ref") or comp.get("name", "")[:4])
        kind = str(comp.get("recipe_kind") or "")

        # Courtyard silkscreen outline slightly outside body
        pad_box = _rect_mm(cx, cy, sx + 0.85, sy + 0.85)
        dc.rectangle(pad_box, outline=silk_white, width=max(1, int(0.14 * px_per_mm)))
        dr.rectangle(pad_box, outline=r_silk, width=max(1, int(0.14 * px_per_mm)))
        db.rectangle(pad_box, outline=182, width=max(1, int(0.14 * px_per_mm)))

        # Draw true physical metallic pads per package family
        if kind in ("smd_resistor", "smd_capacitor", "tantalum_cap"):
            _draw_pad(cx - sx * 0.44, cy, sx * 0.36, sy * 1.05)
            _draw_pad(cx + sx * 0.44, cy, sx * 0.36, sy * 1.05)
        elif kind == "qfp":
            for i in range(8):
                off = (i - 3.5) * 0.8
                _draw_pad(cx + off, cy - 4.35, 0.46, 1.35)
                _draw_pad(cx + off, cy + 4.35, 0.46, 1.35)
                _draw_pad(cx - 4.35, cy + off, 1.35, 0.46)
                _draw_pad(cx + 4.35, cy + off, 1.35, 0.46)
            p1x, p1y = _to_px(cx - sx / 2.0 - 1.1, cy + sy / 2.0 + 1.1)
            dc.ellipse((p1x - 4, p1y - 4, p1x + 4, p1y + 4), fill=silk_white)
        elif kind == "soic":
            for i in range(7):
                off = (i - 3.0) * 1.27
                _draw_pad(cx + off, cy - 2.85, 0.62, 1.55)
                _draw_pad(cx + off, cy + 2.85, 0.62, 1.55)
            p1x, p1y = _to_px(cx - sx / 2.0 - 1.0, cy - sy / 2.0 - 1.0)
            dc.ellipse((p1x - 4, p1y - 4, p1x + 4, p1y + 4), fill=silk_white)
        elif kind == "qfn":
            for i in range(6):
                off = (i - 2.5) * 0.5
                _draw_pad(cx + off, cy - 2.05, 0.28, 0.65)
                _draw_pad(cx + off, cy + 2.05, 0.28, 0.65)
                _draw_pad(cx - 2.05, cy + off, 0.65, 0.28)
                _draw_pad(cx + 2.05, cy + off, 0.65, 0.28)
            _draw_pad(cx, cy, 2.2, 2.2)
        elif kind == "sot23":
            _draw_pad(cx - 0.95, cy - 1.15, 0.72, 0.95)
            _draw_pad(cx + 0.95, cy - 1.15, 0.72, 0.95)
            _draw_pad(cx, cy + 1.15, 0.72, 0.95)
        elif kind == "crystal_smd":
            for sx_s in (-1.1, 1.1):
                for sy_s in (-0.85, 0.85):
                    _draw_pad(cx + sx_s, cy + sy_s, 1.0, 0.85, gold=True)
        elif kind == "shielded_smd_inductor":
            _draw_pad(cx - sx * 0.42, cy, 2.8, sy * 0.62)
            _draw_pad(cx + sx * 0.42, cy, 2.8, sy * 0.62)
        elif kind == "usb_c_16p":
            for sx_t in (-4.4, 4.4):
                for sy_t in (-1.8, 2.0):
                    _draw_pad(cx + sx_t, cy + sy_t, 1.1, 2.1, oval_slot=True)
            for i in range(12):
                _draw_pad(cx + (i - 5.5) * 0.50, cy + 3.9, 0.30, 1.25)
        elif kind == "fpc_zif":
            for i in range(12):
                _draw_pad(cx + (i - 5.5) * 0.50, cy - 2.4, 0.28, 1.15, gold=True)
            _draw_pad(cx - 4.8, cy, 1.3, 2.2)
            _draw_pad(cx + 4.8, cy, 1.3, 2.2)
        elif kind == "rf_shield_can":
            # Continuous perimeter solder-fence ground pads + via stitching
            for side_y in (-sy / 2.0, sy / 2.0):
                _draw_pad(cx, cy + side_y, sx - 1.2, 1.1)
            for side_x in (-sx / 2.0, sx / 2.0):
                _draw_pad(cx + side_x, cy, 1.1, sy - 1.2)
        elif kind == "copper_busbar":
            _draw_pad(cx, cy, sx + 0.8, sy + 0.8)
        elif kind == "pin_header":
            n_cols = max(2, int(round(sx / 2.54)))
            for i in range(n_cols):
                _draw_pad(cx + (i - (n_cols - 1) / 2.0) * 2.54, cy, 1.75, 1.75, round_pad=True, gold=True)
        elif kind == "tactile_switch":
            for sx_s in (-3.6, 3.6):
                for sy_s in (-2.0, 2.0):
                    _draw_pad(cx + sx_s, cy + sy_s, 1.4, 1.1)
        elif kind == "dip":
            for i in range(4):
                off = (i - 1.5) * 2.54
                _draw_pad(cx + off, cy - 3.81, 1.65, 1.65, round_pad=True)
                _draw_pad(cx + off, cy + 3.81, 1.65, 1.65, round_pad=True)
        elif kind == "to_tab":
            for i in (-1, 0, 1):
                _draw_pad(cx + i * 2.54, cy, 1.9, 2.2, round_pad=True)
        elif kind == "bridge_gbu":
            for i in (-1.5, -0.5, 0.5, 1.5):
                _draw_pad(cx + i * 5.08, cy, 2.2, 2.2, round_pad=True)
        elif kind in ("electrolytic_cap", "smd_vchip_electrolytic"):
            pitch = 5.0 if sx >= 9.5 else 3.5
            _draw_pad(cx - pitch / 2.0, cy, 2.0, 2.0, round_pad=(kind == "electrolytic_cap"))
            _draw_pad(cx + pitch / 2.0, cy, 2.0, 2.0, round_pad=(kind == "electrolytic_cap"))
            pxp, pyp = _to_px(cx + sx / 2.0 + 1.5, cy + sy / 2.0 - 0.8)
            dc.text((pxp, pyp), "+", fill=silk_white, font=font_ref)
        elif kind == "mkp_cap":
            pitch = 22.5 if sx < 30.0 else 27.5
            _draw_pad(cx - pitch / 2.0, cy, 2.8, 2.8, round_pad=True)
            _draw_pad(cx + pitch / 2.0, cy, 2.8, 2.8, round_pad=True)
        else:
            _draw_pad(cx - min(sx * 0.3, 6.0), cy, 2.0, 2.0, round_pad=True)
            _draw_pad(cx + min(sx * 0.3, 6.0), cy, 2.0, 2.0, round_pad=True)

        # Place reference designator cleanly OUTSIDE footprint
        fnt = font_sm if sx < 6.0 else font_ref
        pad_top = 3.2 if sx < 6.0 else 3.8
        label_y_mm = cy + sy / 2.0 + (pad_top if cy < pcy + psy / 2.0 - 11.0 else -sy - 3.8)
        tx, ty = _to_px(cx - min(sx / 2.0, 4.2), label_y_mm)
        tx = max(12, min(w - 86, tx))
        ty = max(12, min(h - 28, ty))
        dc.text((tx, ty), ref, fill=silk_white, font=fnt)
        dr.text((tx, ty), ref, fill=r_silk, font=fnt)
        db.text((tx, ty), ref, fill=186, font=fnt)

    # Board title & revision block
    f_title = _get_font(ImageFont, max(15, int(2.2 * px_per_mm)))
    bx, by = _to_px(x_min + 12.0, y_min + 4.8)
    title_str = str(pcb_info.get("title_text") or f"{pname} REV2.1  FR4-1.6mm MATTE-ENIG")
    dc.text((bx, by), title_str, fill=silk_white, font=f_title)
    dr.text((bx, by), title_str, fill=r_silk, font=f_title)
    db.text((bx, by), title_str, fill=186, font=f_title)

    # 6. Inject high-frequency matte granular micro-texture into non-metallic solder-mask regions only!
    if matte_mask:
        try:
            grain = Image.effect_noise((w, h), 28.0)
            # Zero-centered micro-grain modulation on roughness (±14) and bump (±18) ONLY where Metallic == 0
            r_noisy = ImageChops.blend(img_r, grain, 0.16)
            b_noisy = ImageChops.blend(img_b, grain, 0.24)
            # Composite keeps crisp low-roughness metallic pads/brass traces untouched!
            img_r = Image.composite(img_r, r_noisy, img_m)
            img_b = Image.composite(img_b, b_noisy, img_m)
        except Exception:
            pass

    out_dir.mkdir(parents=True, exist_ok=True)
    slug = pname.lower()
    c_path = out_dir / f"{slug}_basecolor.png"
    m_path = out_dir / f"{slug}_metallic.png"
    r_path = out_dir / f"{slug}_roughness.png"
    b_path = out_dir / f"{slug}_bump.png"
    img_c.save(c_path)
    img_m.save(m_path)
    img_r.save(r_path)
    img_b.save(b_path)
    return {
        "ok": True,
        "pcb_name": pname,
        "resolution": [w, h],
        "basecolor_path": str(c_path.resolve()),
        "metallic_path": str(m_path.resolve()),
        "roughness_path": str(r_path.resolve()),
        "bump_path": str(b_path.resolve()),
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pcb_texture_gen.py",
        description="Generate 4-map UV-aligned PBR PCB maps (basecolor, metallic, roughness, bump) from a domain card or layout JSON (optional Pillow).",
    )
    p.add_argument("--domain-card", type=Path, required=True, help="Path to domain_cards/induction_cooker.json or layout JSON.")
    p.add_argument("--output-dir", type=Path, default=Path(".ecad_assets") / "textures")
    p.add_argument("--px-per-mm", type=int, default=14, help="Pixels per millimeter resolution (default: 14).")
    p.add_argument("--mask-color", choices=["green", "black", "blue"], default="green")
    p.add_argument("--pad-finish", choices=["enig", "hasl"], default="enig")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    doc = json.loads(args.domain_card.read_text(encoding="utf-8"))
    env = doc.get("standard_reference_envelope_mm") or {}
    pcbs = []
    if "main_pcb_mm" in env:
        pcbs.append((env["main_pcb_mm"], args.mask_color))
    if "ui_pcb_mm" in env:
        pcbs.append((env["ui_pcb_mm"], "blue"))
    if not pcbs and "pcbs" in doc:
        pcbs = [(p, "blue" if "ui" in p.get("name", "").lower() else args.mask_color) for p in doc["pcbs"]]

    comps = doc.get("assembly_components") or doc.get("components") or []
    outputs = [
        generate_pcb_textures(p, comps, args.output_dir, px_per_mm=args.px_per_mm, solder_mask_color=col, pad_finish=args.pad_finish)
        for p, col in pcbs
    ]
    ok = bool(outputs) and all(o.get("ok") for o in outputs)
    print(json.dumps({"ok": ok, "outputs": outputs}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
