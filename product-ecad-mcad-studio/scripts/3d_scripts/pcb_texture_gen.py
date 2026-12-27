#!/usr/bin/env python3
"""UV-aligned PCB solder-mask, copper trace, pad, silkscreen & roughness map generator.

Reads actual PCB dimensions and component placement JSON to generate 1:1
aligned `pcb_basecolor.png` and `pcb_roughness.png`. Silkscreen reference
designators are placed cleanly outside component footprints so text is never
occluded beneath bodies. Lazy-imports Pillow so `--help` always exits 0.
"""

from __future__ import annotations

import argparse
import json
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
    px_per_mm: int = 12,
    solder_mask_color: str = "green",
) -> Dict[str, Any]:
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil

    pcx, pcy, _ = [float(v) for v in pcb_info["center_mm"]]
    psx, psy, _ = [float(v) for v in pcb_info["size_mm"]]
    pname = str(pcb_info.get("name", "Main_Power_PCB"))
    x_min, y_min = pcx - psx / 2.0, pcy - psy / 2.0

    w = max(256, int(round(psx * px_per_mm)))
    h = max(256, int(round(psy * px_per_mm)))

    mask_rgb = (14, 78, 36, 255) if solder_mask_color == "green" else (14, 42, 92, 255)
    trace_rgb = (24, 112, 54, 255) if solder_mask_color == "green" else (24, 66, 134, 255)
    pad_silver = (212, 218, 224, 255)
    pad_gold = (224, 186, 86, 255)
    silk_white = (238, 242, 245, 255)
    slot_dark = (22, 24, 26, 255)

    # Roughness grayscale values (0=mirror, 255=matte): solder mask=92, metal pad=42, silk=152
    img_c = Image.new("RGBA", (w, h), mask_rgb)
    img_r = Image.new("L", (w, h), 92)
    dc = ImageDraw.Draw(img_c)
    dr = ImageDraw.Draw(img_r)

    def _to_px(x_mm: float, y_mm: float) -> Tuple[int, int]:
        u = (x_mm - x_min) / psx
        v = (y_mm - y_min) / psy
        return int(round(u * w)), int(round((1.0 - v) * h))

    def _rect_mm(cx: float, cy: float, sx: float, sy: float) -> Tuple[int, int, int, int]:
        x0, y0 = _to_px(cx - sx / 2.0, cy + sy / 2.0)
        x1, y1 = _to_px(cx + sx / 2.0, cy - sy / 2.0)
        return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

    # 1. Subtle fiberglass grid & board border silkscreen
    step = int(8 * px_per_mm)
    for gx in range(0, w, step):
        dc.line((gx, 0, gx, h), fill=(mask_rgb[0] + 3, mask_rgb[1] + 5, mask_rgb[2] + 3, 255), width=1)
    for gy in range(0, h, step):
        dc.line((0, gy, w, gy), fill=(mask_rgb[0] + 3, mask_rgb[1] + 5, mask_rgb[2] + 3, 255), width=1)
    dc.rectangle((8, 8, w - 9, h - 9), outline=silk_white, width=3)

    # 2. Routed copper power pours & signal traces under solder mask (induction cooker Main_Power_PCB only)
    board_comps = [c for c in components if (c.get("pcb_name") or c.get("pcb")) == pname]
    if solder_mask_color == "green" and pname == "Main_Power_PCB":
        # High-current power bus traces connecting AC -> EMI -> Bridge -> DC-Link -> IGBT -> Coil Posts
        power_chains = [
            [(104, 94), (76, 94), (52, 94), (27.5, 88), (-2, 86)],
            [(27.5, 88), (15, 62), (15, 9.1)],
            [(15, 9.1), (16, 38), (98, 36), (104, 6)],
            [(50, 9.5), (60, 38), (104, -14)],
        ]
        for chain in power_chains:
            pts = [_to_px(x, y) for x, y in chain]
            dc.line(pts, fill=trace_rgb, width=max(10, int(3.2 * px_per_mm)), joint="curve")

        # Fine LV control traces fanning out around MCU U1, LM339 U2, SMDs, and JST headers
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
            pts = [_to_px(x, y) for x, y in chain]
            dc.line(pts, fill=trace_rgb, width=max(3, int(0.65 * px_per_mm)), joint="curve")

        # Milled HV/LV isolation slot at Y = -40 mm with hazard silkscreen
        sx0, sy0, sx1, sy1 = _rect_mm(pcx, -40.0, psx - 16.0, 2.2)
        dc.rounded_rectangle((sx0, sy0, sx1, sy1), radius=6, fill=slot_dark, outline=(240, 200, 36, 255), width=3)
        dr.rounded_rectangle((sx0, sy0, sx1, sy1), radius=6, fill=210)
        f_warn = _get_font(ImageFont, max(16, int(2.6 * px_per_mm)))
        wx, wy = _to_px(pcx - 42.0, -36.5)
        dc.text((wx, wy), "HV / LV ISOLATION  >= 6.4mm CREEPAGE", fill=(245, 220, 72, 255), font=f_warn)

    # Corner plated mounting holes
    for mx, my in [
        (pcx - psx / 2.0 + 6.0, pcy - psy / 2.0 + 6.0),
        (pcx + psx / 2.0 - 6.0, pcy - psy / 2.0 + 6.0),
        (pcx - psx / 2.0 + 6.0, pcy + psy / 2.0 - 6.0),
        (pcx + psx / 2.0 - 6.0, pcy + psy / 2.0 - 6.0),
    ]:
        px, py = _to_px(mx, my)
        r_out = int(3.0 * px_per_mm)
        r_in = int(1.6 * px_per_mm)
        dc.ellipse((px - r_out, py - r_out, px + r_out, py + r_out), fill=pad_gold)
        dr.ellipse((px - r_out, py - r_out, px + r_out, py + r_out), fill=40)
        dc.ellipse((px - r_in, py - r_in, px + r_in, py + r_in), fill=slot_dark)

    # 3. Component footprints, exposed shiny pads, Pin-1 / '+' marks, and non-occluded ref silkscreen
    font_ref = _get_font(ImageFont, max(16, int(2.6 * px_per_mm)))
    font_sm = _get_font(ImageFont, max(13, int(1.9 * px_per_mm)))

    def _draw_pad(x_mm: float, y_mm: float, pw_mm: float, ph_mm: float, round_pad: bool = False):
        box = _rect_mm(x_mm, y_mm, pw_mm, ph_mm)
        if round_pad:
            dc.ellipse(box, fill=pad_silver)
            dr.ellipse(box, fill=38)
            cxp, cyp = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
            hr = max(2, int(min(pw_mm, ph_mm) * 0.24 * px_per_mm))
            dc.ellipse((cxp - hr, cyp - hr, cxp + hr, cyp + hr), fill=slot_dark)
        else:
            dc.rectangle(box, fill=pad_silver)
            dr.rectangle(box, fill=38)

    for comp in board_comps:
        cx, cy = float(comp["pos_mm"][0]), float(comp["pos_mm"][1])
        sx, sy = float(comp["bbox_mm"][0]), float(comp["bbox_mm"][1])
        ref = str(comp.get("ref") or comp.get("name", "")[:4])
        kind = str(comp.get("recipe_kind") or "")

        # Courtyard silkscreen outline slightly outside body
        pad_box = _rect_mm(cx, cy, sx + 0.9, sy + 0.9)
        dc.rectangle(pad_box, outline=silk_white, width=2)
        dr.rectangle(pad_box, outline=155, width=2)

        # Draw true physical pads per package family
        if kind in ("smd_resistor", "smd_capacitor"):
            _draw_pad(cx - sx * 0.44, cy, sx * 0.36, sy * 1.05)
            _draw_pad(cx + sx * 0.44, cy, sx * 0.36, sy * 1.05)
        elif kind == "qfp":
            # 32-pin 4-sided 0.8mm pitch SMD pads
            for i in range(8):
                off = (i - 3.5) * 0.8
                _draw_pad(cx + off, cy - 4.35, 0.46, 1.35)
                _draw_pad(cx + off, cy + 4.35, 0.46, 1.35)
                _draw_pad(cx - 4.35, cy + off, 1.35, 0.46)
                _draw_pad(cx + 4.35, cy + off, 1.35, 0.46)
            # Pin-1 dot outside corner
            p1x, p1y = _to_px(cx - sx / 2.0 - 1.2, cy + sy / 2.0 + 1.2)
            dc.ellipse((p1x - 5, p1y - 5, p1x + 5, p1y + 5), fill=silk_white)
        elif kind == "soic":
            for i in range(7):
                off = (i - 3.0) * 1.27
                _draw_pad(cx + off, cy - 2.85, 0.62, 1.55)
                _draw_pad(cx + off, cy + 2.85, 0.62, 1.55)
            p1x, p1y = _to_px(cx - sx / 2.0 - 1.0, cy - sy / 2.0 - 1.0)
            dc.ellipse((p1x - 4, p1y - 4, p1x + 4, p1y + 4), fill=silk_white)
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
        elif kind == "electrolytic_cap":
            pitch = 5.0 if sx >= 9.5 else 3.5
            _draw_pad(cx - pitch / 2.0, cy, 2.0, 2.0, round_pad=True)
            _draw_pad(cx + pitch / 2.0, cy, 2.0, 2.0, round_pad=True)
            pxp, pyp = _to_px(cx + sx / 2.0 + 1.8, cy + sy / 2.0 - 1.0)
            dc.text((pxp, pyp), "+", fill=silk_white, font=font_ref)
        elif kind == "mkp_cap":
            pitch = 22.5 if sx < 30.0 else 27.5
            _draw_pad(cx - pitch / 2.0, cy, 2.8, 2.8, round_pad=True)
            _draw_pad(cx + pitch / 2.0, cy, 2.8, 2.8, round_pad=True)
        else:
            _draw_pad(cx - min(sx * 0.3, 6.0), cy, 2.0, 2.0, round_pad=True)
            _draw_pad(cx + min(sx * 0.3, 6.0), cy, 2.0, 2.0, round_pad=True)

        # Place reference designator silkscreen cleanly OUTSIDE footprint with generous margin
        fnt = font_sm if sx < 6.0 else font_ref
        pad_top = 3.5 if sx < 6.0 else 4.2
        label_y_mm = cy + sy / 2.0 + (pad_top if cy < pcy + psy / 2.0 - 12.0 else -sy - 4.4)
        tx, ty = _to_px(cx - min(sx / 2.0, 4.5), label_y_mm)
        tx = max(14, min(w - 90, tx))
        ty = max(14, min(h - 32, ty))
        dc.text((tx, ty), ref, fill=silk_white, font=fnt)
        dr.text((tx, ty), ref, fill=158, font=fnt)

    # Board title block silkscreen in open corner (clear of corner mounting hole!)
    f_title = _get_font(ImageFont, max(18, int(2.6 * px_per_mm)))
    bx, by = _to_px(pcx - psx / 2.0 + 13.0, pcy - psy / 2.0 + 5.0)
    title_str = str(pcb_info.get("title_text") or f"{pname} REV1.1  2100W")
    dc.text((bx, by), title_str, fill=silk_white, font=f_title)

    out_dir.mkdir(parents=True, exist_ok=True)
    slug = pname.lower()
    c_path = out_dir / f"{slug}_basecolor.png"
    r_path = out_dir / f"{slug}_roughness.png"
    img_c.save(c_path)
    img_r.save(r_path)
    return {
        "ok": True,
        "pcb_name": pname,
        "resolution": [w, h],
        "basecolor_path": str(c_path.resolve()),
        "roughness_path": str(r_path.resolve()),
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pcb_texture_gen.py",
        description="Generate UV-aligned pcb_basecolor.png and pcb_roughness.png from a domain card or layout JSON (optional Pillow).",
    )
    p.add_argument("--domain-card", type=Path, required=True, help="Path to domain_cards/induction_cooker.json or layout JSON.")
    p.add_argument("--output-dir", type=Path, default=Path(".ecad_assets") / "textures")
    p.add_argument("--px-per-mm", type=int, default=12, help="Pixels per millimeter resolution (default: 12).")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    doc = json.loads(args.domain_card.read_text(encoding="utf-8"))
    env = doc.get("standard_reference_envelope_mm") or {}
    pcbs = []
    if "main_pcb_mm" in env:
        pcbs.append((env["main_pcb_mm"], "green"))
    if "ui_pcb_mm" in env:
        pcbs.append((env["ui_pcb_mm"], "blue"))
    if not pcbs and "pcbs" in doc:
        pcbs = [(p, "blue" if "ui" in p.get("name", "").lower() else "green") for p in doc["pcbs"]]

    comps = doc.get("assembly_components") or doc.get("components") or []
    outputs = [generate_pcb_textures(p, comps, args.output_dir, px_per_mm=args.px_per_mm, solder_mask_color=col) for p, col in pcbs]
    ok = bool(outputs) and all(o.get("ok") for o in outputs)
    print(json.dumps({"ok": ok, "outputs": outputs}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
