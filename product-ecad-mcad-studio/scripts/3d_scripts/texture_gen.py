#!/usr/bin/env python3
"""Procedural surface marking, RGBA alpha-transparent stencil & display PNG generator (optional Pillow).

Generates crisp alpha-transparent laser etchings & silkscreen stencils (eliminating visible
rectangular 'pasted sticker' borders on ICs, relays, inductors, MKP capacitors, MOV discs,
and SMD passives) plus cylindrical electrolytic sleeve wraps, ceramic touch panels, and OLED displays.
Lazy-imports Pillow so `--help` always exits 0 even if Pillow is not installed.
"""

from __future__ import annotations

import argparse
import json
import re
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
        "DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/consolab.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        try:
            return ImageFont.truetype(candidate, size=size)
        except Exception:
            continue
    return ImageFont.load_default()


def _safe_slug(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", text.strip()).strip("_") or "tex"


def generate_alpha_stencil_png(
    text: str,
    out_path: Path,
    ink_rgba: Tuple[int, int, int, int] = (210, 214, 220, 230),
    size: Tuple[int, int] = (512, 512),
    font_size: Optional[int] = None,
    pin1_dot: bool = False,
    border: bool = False,
) -> Dict[str, Any]:
    """Generate a transparent-background RGBA stencil so markings never show rectangular sticker seams."""
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if border:
        draw.rectangle((16, 16, w - 17, h - 17), outline=ink_rgba, width=max(3, min(w, h) // 96))
    if pin1_dot:
        r = max(14, min(w, h) // 16)
        draw.ellipse((34, 34, 34 + 2 * r, 34 + 2 * r), fill=ink_rgba)

    lines = [ln.strip() for ln in text.split("\n") if ln.strip()] or ["MARK"]
    fsize = font_size or (max(36, int(min(w, h) * 0.24)) if len(lines) == 1 else max(28, int(min(w, h) * 0.145)))
    font = _get_font(ImageFont, fsize)
    line_step = int(fsize * 1.28)
    total_h = line_step * len(lines)
    y = (h - total_h) // 2
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        tw = bb[2] - bb[0]
        draw.text(((w - tw) // 2, y - bb[1] // 2), ln, fill=ink_rgba, font=font)
        y += line_step

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return {"ok": True, "path": str(out_path.resolve()), "text": text, "alpha_stencil": True}


def generate_smd_marking_png(code: str, kind: str, out_path: Path) -> Dict[str, Any]:
    # Transparent-background crisp ink directly on dark resistor glaze or tan ceramic
    fg = (232, 236, 240, 238) if kind == "smd_resistor" else (78, 54, 28, 215)
    return generate_alpha_stencil_png(code, out_path, ink_rgba=fg, size=(512, 256), font_size=128)


def generate_ic_laser_marking_png(text: str, out_path: Path, pin1_dot: bool = True) -> Dict[str, Any]:
    # Subtle matte laser-etched silver-grey directly on silica-filled epoxy (zero sticker square!)
    return generate_alpha_stencil_png(text, out_path, ink_rgba=(186, 192, 198, 224), size=(512, 512), pin1_dot=pin1_dot)


def generate_mkp_marking_png(text: str, color_key: str, out_path: Path) -> Dict[str, Any]:
    # Transparent-background high-contrast industrial ink (black on yellow, crisp white on blue/black/red)
    fg = (20, 22, 26, 238) if color_key.lower() == "yellow" else (238, 242, 248, 238)
    return generate_alpha_stencil_png(text, out_path, ink_rgba=fg, size=(768, 384), font_size=62, border=True)


def generate_inductor_marking_png(code: str, out_path: Path) -> Dict[str, Any]:
    # Bold light-grey ink printed directly on dark carbonyl-iron molded power inductor
    return generate_alpha_stencil_png(code, out_path, ink_rgba=(215, 220, 226, 232), size=(512, 512), font_size=186)


def generate_mov_marking_png(text: str, out_path: Path) -> Dict[str, Any]:
    # Crisp dark ink printed directly on flat blue dipped-epoxy MOV disc face
    return generate_alpha_stencil_png(text, out_path, ink_rgba=(16, 22, 34, 232), size=(512, 512), font_size=76)


def generate_oled_display_png(
    title: str = "140W GaN PD3.1",
    stats: Tuple[str, str] = ("C1: 28.0V 5.0A", "C2: 20.0V 3.0A"),
    out_path: Path = Path("oled_status.png"),
) -> Dict[str, Any]:
    """Generate a high-contrast 0.96-inch monochrome cyan/white OLED telemetry screen PNG."""
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil
    w, h = 512, 256
    img = Image.new("RGBA", (w, h), (4, 6, 9, 255))
    draw = ImageDraw.Draw(img)
    cyan = (62, 224, 255, 255)
    amber = (255, 198, 56, 255)
    white = (232, 244, 255, 255)
    draw.rounded_rectangle((10, 10, w - 11, h - 11), radius=14, outline=(36, 92, 128, 255), width=3)
    f_hdr = _get_font(ImageFont, 44)
    f_sub = _get_font(ImageFont, 34)
    f_sm = _get_font(ImageFont, 26)
    draw.text((28, 24), title, fill=amber, font=f_hdr)
    draw.line((24, 84, w - 24, 84), fill=(32, 110, 148, 255), width=2)
    draw.text((28, 102), stats[0], fill=cyan, font=f_sub)
    draw.text((28, 152), stats[1], fill=white, font=f_sub)
    draw.text((28, 206), "TEMP 44.2C   EFF 94.1%   OK", fill=(110, 236, 156, 255), font=f_sm)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return {"ok": True, "path": str(out_path.resolve()), "size": [w, h]}


def generate_electrolytic_sleeve_png(text: str, color_key: str, out_path: Path) -> Dict[str, Any]:
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil
    bg = (14, 42, 112, 255) if color_key == "blue" else (22, 24, 30, 255)
    stripe = (202, 210, 218, 255)
    w, h = 1024, 512
    img = Image.new("RGBA", (w, h), bg)
    draw = ImageDraw.Draw(img)

    # Wide light-grey negative polarity stripe band with bold dark '-' bars
    draw.rectangle((64, 0, 220, h), fill=stripe)
    for my in range(56, h - 40, 110):
        draw.rectangle((112, my, 172, my + 24), fill=(22, 24, 30, 255))

    # Capacitance / Voltage / Temperature rating printed along remaining circumference
    font_big = _get_font(ImageFont, 58)
    font_sm = _get_font(ImageFont, 44)
    parts = text.split()
    line1 = " ".join(parts[:2]) if len(parts) >= 2 else text
    line2 = " ".join(parts[2:]) if len(parts) > 2 else "105°C PET"
    for x_off in (310, 680):
        draw.text((x_off, 140), line1, fill=(235, 238, 242, 255), font=font_big)
        draw.text((x_off, 235), line2, fill=(195, 205, 220, 255), font=font_sm)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return {"ok": True, "path": str(out_path.resolve()), "text": text, "color": color_key}


def generate_glass_panel_silkscreen_png(out_path: Path) -> Dict[str, Any]:
    """Generate crisp 1400x1750 obsidian ceramic glass top panel silkscreen PNG."""
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil
    w, h = 1400, 1750  # Exact 280 x 350 mm aspect ratio (5 px/mm)
    img = Image.new("RGBA", (w, h), (10, 11, 14, 255))
    draw = ImageDraw.Draw(img)

    def _mm_to_px(x_mm: float, y_mm: float) -> Tuple[int, int]:
        px = int(round((x_mm + 140.0) * 5.0))
        py = int(round((175.0 - y_mm) * 5.0))
        return px, py

    white = (232, 236, 240, 255)
    soft_white = (170, 176, 184, 255)
    cx, cy = _mm_to_px(0.0, 38.0)

    for r_mm, lw in ((96.0, 12), (52.0, 8)):
        r = int(r_mm * 5.0)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=white, width=lw)

    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p0 = (cx + dx * 290, cy + dy * 290)
        p1 = (cx + dx * 430, cy + dy * 430)
        draw.line((p0, p1), fill=white, width=9)

    font_tag = _get_font(ImageFont, 26)
    draw.text((cx - 118, cy + 498), "CAUTION: HOT SURFACE", fill=soft_white, font=font_tag)

    lx0, ly = _mm_to_px(-116.0, -108.0)
    lx1, _ = _mm_to_px(116.0, -108.0)
    draw.line((lx0, ly, lx1, ly), fill=white, width=5)

    font_btn = _get_font(ImageFont, 24)
    font_sym = _get_font(ImageFont, 44)
    buttons = [(-86.0, "MENU", "M"), (-52.0, "DOWN", "-"), (52.0, "UP", "+"), (86.0, "ON/OFF", "I/O")]
    for bx_mm, label, sym in buttons:
        bx, by = _mm_to_px(bx_mm, -140.0)
        r = 40
        draw.ellipse((bx - r, by - r, bx + r, by + r), outline=white, width=5)
        bb = draw.textbbox((0, 0), sym, font=font_sym)
        draw.text((bx - (bb[2] - bb[0]) // 2, by - (bb[3] - bb[1]) // 2 - bb[1]), sym, fill=white, font=font_sym)
        lb = draw.textbbox((0, 0), label, font=font_btn)
        draw.text((bx - (lb[2] - lb[0]) // 2, by + 50), label, fill=soft_white, font=font_btn)

    dx0, dy0 = _mm_to_px(-30.0, -128.0)
    dx1, dy1 = _mm_to_px(30.0, -152.0)
    draw.rounded_rectangle((dx0, dy0, dx1, dy1), radius=14, fill=(6, 6, 8, 255), outline=(72, 76, 84, 255), width=3)
    draw.text((dx0 + 82, dy1 + 12), "2100W PRO", fill=soft_white, font=font_btn)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return {"ok": True, "path": str(out_path.resolve()), "size": [w, h]}


def generate_default_pack(out_dir: Path) -> Dict[str, Any]:
    """Generate the full alpha-stencil & wrap texture pack for electronics assemblies."""
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow", "textures": {}}

    out_dir.mkdir(parents=True, exist_ok=True)
    generated = {
        "glass_silkscreen": generate_glass_panel_silkscreen_png(out_dir / "glass_panel_silkscreen.png"),
        "smd_10R0": generate_smd_marking_png("10R0", "smd_resistor", out_dir / "smd_10R0.png"),
        "smd_103": generate_smd_marking_png("103", "smd_resistor", out_dir / "smd_103.png"),
        "smd_105": generate_smd_marking_png("105", "smd_capacitor", out_dir / "smd_105.png"),
        "smd_104": generate_smd_marking_png("104", "smd_capacitor", out_dir / "smd_104.png"),
        "ind_150": generate_inductor_marking_png("150", out_dir / "ind_150.png"),
        "mov_14D471K": generate_mov_marking_png("14D471K\n300V~", out_dir / "mov_14D471K.png"),
        "relay_srd": generate_alpha_stencil_png("SONGLE\nSRD-05VDC-SL-C\n10A 250VAC", out_dir / "relay_srd.png", ink_rgba=(238, 244, 252, 238), size=(768, 512), font_size=64),
        "ic_HT45F0035": generate_ic_laser_marking_png("HT45F0035\nMCU 32P", out_dir / "ic_HT45F0035.png"),
        "ic_LM339D": generate_ic_laser_marking_png("LM339D\nTI 26A", out_dir / "ic_LM339D.png"),
        "ic_TC4427A": generate_ic_laser_marking_png("TC4427A\nDRV", out_dir / "ic_TC4427A.png"),
        "ic_VIPer12A": generate_ic_laser_marking_png("VIPer12A\nST", out_dir / "ic_VIPer12A.png"),
        "ic_H20R1355": generate_ic_laser_marking_png("H20R1355\n1350V", out_dir / "ic_H20R1355.png", pin1_dot=False),
        "ic_GBU2510": generate_ic_laser_marking_png("GBU2510\n25A 1000V", out_dir / "ic_GBU2510.png", pin1_dot=False),
        "mkp_x2": generate_mkp_marking_png("MEX MKP-X2\n2.0uF K 275V~", "yellow", out_dir / "mkp_x2.png"),
        "mkp_dc": generate_mkp_marking_png("BM-MKP\n5.0uF 400V", "black", out_dir / "mkp_dc.png"),
        "mkp_res": generate_mkp_marking_png("MKPH 1200V\n0.30uF ±5%", "red", out_dir / "mkp_res.png"),
        "elec_470uF_25V": generate_electrolytic_sleeve_png("470uF 25V 105C", "blue", out_dir / "elec_470uF_25V.png"),
        "elec_220uF_16V": generate_electrolytic_sleeve_png("220uF 16V 105C", "blue", out_dir / "elec_220uF_16V.png"),
        "oled_140w": generate_oled_display_png(out_path=out_dir / "oled_140w.png"),
    }
    return {
        "ok": all(v.get("ok") for v in generated.values()),
        "out_dir": str(out_dir.resolve()),
        "textures": {k: v.get("path") for k, v in generated.items() if v.get("ok")},
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="texture_gen.py",
        description="Generate RGBA alpha-transparent component markings, electrolytic wraps, OLED displays & glass silkscreen (optional Pillow).",
    )
    sub = p.add_subparsers(dest="command", required=True)
    pp = sub.add_parser("pack", help="Generate the complete component & glass texture pack.")
    pp.add_argument("--output-dir", type=Path, default=Path(".ecad_assets") / "textures")

    ps = sub.add_parser("smd", help="Generate a single SMD resistor/capacitor marking PNG.")
    ps.add_argument("--code", required=True, help="Verified EIA marking code (e.g. 103=10kOhm, 105=1uF).")
    ps.add_argument("--kind", choices=["smd_resistor", "smd_capacitor"], default="smd_resistor")
    ps.add_argument("--output", type=Path, required=True)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "pack":
        res = generate_default_pack(args.output_dir)
    elif args.command == "smd":
        res = generate_smd_marking_png(args.code, args.kind, args.output)
    else:
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
