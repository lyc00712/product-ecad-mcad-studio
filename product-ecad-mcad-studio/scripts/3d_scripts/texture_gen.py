#!/usr/bin/env python3
"""Procedural surface marking & silkscreen PNG generator (optional Pillow).

Generates crisp markings for SMD passives, laser-etched ICs, MKP film boxes,
electrolytic capacitor negative-stripe sleeve wraps, and ceramic touch panels.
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


def generate_smd_marking_png(code: str, kind: str, out_path: Path) -> Dict[str, Any]:
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil
    w, h = 512, 256
    bg = (28, 30, 34, 255) if kind == "smd_resistor" else (196, 152, 98, 255)
    fg = (232, 236, 240, 255) if kind == "smd_resistor" else (92, 68, 42, 255)
    img = Image.new("RGBA", (w, h), bg)
    draw = ImageDraw.Draw(img)
    font = _get_font(ImageFont, 118)
    bbox = draw.textbbox((0, 0), code, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((w - tw) // 2, (h - th) // 2 - bbox[1]), code, fill=fg, font=font)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return {"ok": True, "path": str(out_path.resolve()), "code": code, "kind": kind}


def generate_ic_laser_marking_png(text: str, out_path: Path, pin1_dot: bool = True) -> Dict[str, Any]:
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil
    w, h = 512, 512
    img = Image.new("RGBA", (w, h), (30, 32, 36, 255))
    draw = ImageDraw.Draw(img)
    if pin1_dot:
        draw.ellipse((44, 44, 108, 108), fill=(185, 190, 196, 255))
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()] or ["IC"]
    font = _get_font(ImageFont, 64 if len(lines) == 1 else 52)
    y = h // 2 - (len(lines) * 68) // 2
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        tw = bb[2] - bb[0]
        draw.text(((w - tw) // 2, y), ln, fill=(192, 196, 204, 255), font=font)
        y += 74
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return {"ok": True, "path": str(out_path.resolve()), "text": text}


def generate_mkp_marking_png(text: str, color_key: str, out_path: Path) -> Dict[str, Any]:
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil
    palette = {
        "yellow": ((228, 178, 22, 255), (22, 22, 26, 255)),
        "black": ((30, 32, 36, 255), (225, 228, 232, 255)),
        "red": ((156, 34, 26, 255), (242, 238, 228, 255)),
        "blue": ((32, 74, 158, 255), (235, 240, 248, 255)),
    }
    bg, fg = palette.get(color_key.lower(), palette["yellow"])
    w, h = 768, 384
    img = Image.new("RGBA", (w, h), bg)
    draw = ImageDraw.Draw(img)
    draw.rectangle((18, 18, w - 18, h - 18), outline=fg, width=4)
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()] or ["MKP"]
    font = _get_font(ImageFont, 66)
    y = h // 2 - (len(lines) * 86) // 2
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        tw = bb[2] - bb[0]
        draw.text(((w - tw) // 2, y), ln, fill=fg, font=font)
        y += 92
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return {"ok": True, "path": str(out_path.resolve()), "text": text, "color": color_key}


def generate_electrolytic_sleeve_png(text: str, color_key: str, out_path: Path) -> Dict[str, Any]:
    pil = _load_pil()
    if pil is None:
        return {"ok": False, "reason": "pillow_not_installed", "install_hint": "pip install pillow"}
    Image, ImageDraw, ImageFont = pil
    bg = (16, 48, 128, 255) if color_key == "blue" else (26, 28, 34, 255)
    stripe = (205, 212, 220, 255)
    w, h = 1024, 512
    img = Image.new("RGBA", (w, h), bg)
    draw = ImageDraw.Draw(img)

    # Wide light-grey negative polarity stripe band with bold dark '-' bars
    draw.rectangle((64, 0, 220, h), fill=stripe)
    for my in range(56, h - 40, 110):
        draw.rectangle((112, my, 172, my + 24), fill=(26, 28, 34, 255))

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
        # UV (0,0)=bottom-left -> PIL (0,0)=top-left, so +Y (rear) is near top of PIL image
        px = int(round((x_mm + 140.0) * 5.0))
        py = int(round((175.0 - y_mm) * 5.0))
        return px, py

    white = (232, 236, 240, 255)
    soft_white = (170, 176, 184, 255)
    cx, cy = _mm_to_px(0.0, 38.0)

    # Outer & inner cooking rings + 4 radial crosshairs + subtle degree ticks
    for r_mm, lw in ((96.0, 12), (52.0, 8)):
        r = int(r_mm * 5.0)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=white, width=lw)

    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p0 = (cx + dx * 290, cy + dy * 290)
        p1 = (cx + dx * 430, cy + dy * 430)
        draw.line((p0, p1), fill=white, width=9)

    font_tag = _get_font(ImageFont, 26)
    draw.text((cx - 118, cy + 498), "CAUTION: HOT SURFACE", fill=soft_white, font=font_tag)

    # Front control zone divider
    lx0, ly = _mm_to_px(-116.0, -108.0)
    lx1, _ = _mm_to_px(116.0, -108.0)
    draw.line((lx0, ly, lx1, ly), fill=white, width=5)

    # Touch buttons with labels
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

    # Recessed dark window frame around LED readout
    dx0, dy0 = _mm_to_px(-30.0, -128.0)
    dx1, dy1 = _mm_to_px(30.0, -152.0)
    draw.rounded_rectangle((dx0, dy0, dx1, dy1), radius=14, fill=(6, 6, 8, 255), outline=(72, 76, 84, 255), width=3)
    draw.text((dx0 + 82, dy1 + 12), "2100W PRO", fill=soft_white, font=font_btn)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return {"ok": True, "path": str(out_path.resolve()), "size": [w, h]}


def generate_default_pack(out_dir: Path) -> Dict[str, Any]:
    """Generate the full texture set used by the standard induction cooker assembly."""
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
        "ic_HT45F0035": generate_ic_laser_marking_png("HT45F0035\nMCU 32P", out_dir / "ic_HT45F0035.png"),
        "ic_LM339D": generate_ic_laser_marking_png("LM339D\nTI 26A", out_dir / "ic_LM339D.png"),
        "ic_TC4427A": generate_ic_laser_marking_png("TC4427A\nDRV", out_dir / "ic_TC4427A.png"),
        "ic_VIPer12A": generate_ic_laser_marking_png("VIPer12A\nST", out_dir / "ic_VIPer12A.png"),
        "ic_H20R1355": generate_ic_laser_marking_png("H20R1355\n1350V", out_dir / "ic_H20R1355.png", pin1_dot=False),
        "ic_GBU2510": generate_ic_laser_marking_png("GBU2510\n25A 1000V", out_dir / "ic_GBU2510.png", pin1_dot=False),
        "mkp_x2": generate_mkp_marking_png("MKP-X2\n2.0uF 275V~", "yellow", out_dir / "mkp_x2.png"),
        "mkp_dc": generate_mkp_marking_png("BM-MKP\n5.0uF 400V", "black", out_dir / "mkp_dc.png"),
        "mkp_res": generate_mkp_marking_png("MKPH 1200V\n0.30uF ±5%", "red", out_dir / "mkp_res.png"),
        "elec_470uF_25V": generate_electrolytic_sleeve_png("470uF 25V 105C", "blue", out_dir / "elec_470uF_25V.png"),
        "elec_220uF_16V": generate_electrolytic_sleeve_png("220uF 16V 105C", "blue", out_dir / "elec_220uF_16V.png"),
    }
    return {
        "ok": all(v.get("ok") for v in generated.values()),
        "out_dir": str(out_dir.resolve()),
        "textures": {k: v.get("path") for k, v in generated.items() if v.get("ok")},
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="texture_gen.py",
        description="Generate crisp PNG component markings, electrolytic sleeve wraps, and glass silkscreen (optional Pillow).",
    )
    sub = p.add_subparsers(dest="command", required=True)
    pp = sub.add_parser("pack", help="Generate the complete induction cooker component & glass texture pack.")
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
