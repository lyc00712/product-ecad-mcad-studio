#!/usr/bin/env python3
"""Deterministic DFM, Ergonomics/VDI, Parker O-Ring, EMC/Thermal & Code-CAD CLI (v3.3.0).

Pure Python 3.9+ standard library only — zero mandatory third-party dependencies.
Reads `assets/dfm_engineering_rules.json` and `assets/ergonomics_and_vdi_textures.json`.

Subcommands:
  im-rib       Check injection-molded rib thickness/height/spacing/fillet/draft against sink marks.
  snap-fit     Check BASF/MIT 2.008 cantilever snap-fit strain, deflection & mating force.
  oring-gland  Check Parker ORD 5700 static O-ring squeeze (%) and gland volume fill (%).
  sheet-metal  Compute BA/OSSB/BD/flat length and check alloy bend radius, clearances & PEM edge.
  emc-thermal  Compute λ/20 EMC slot SE, 60°/90° grille OAR (%), and PCB thermal-via resistance.
  vdi-lookup   Look up VDI 3400 or Mold-Tech grade -> Ra/Rz, draft angles & Blender PBR values.
  emit-cad     Emit ready-to-run `build123d` B-Rep STEP/GLB script or KiCad 9 `kibot.yaml`.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

SKILL_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = SKILL_ROOT / "assets"
DFM_RULES_PATH = ASSETS_DIR / "dfm_engineering_rules.json"
ERGO_RULES_PATH = ASSETS_DIR / "ergonomics_and_vdi_textures.json"


def _load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _print_json(obj: Dict[str, Any]) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def cmd_im_rib(args: argparse.Namespace) -> int:
    rules = _load_json(DFM_RULES_PATH)["injection_molding"]["ribs"]
    t = float(args.wall)
    t_rib = float(args.rib_t)
    h_rib = float(args.rib_h)
    r_t = t_rib / t
    r_h = h_rib / t

    status = "pass"
    issues: List[Dict[str, str]] = []

    t_lo, t_hi = rules["thickness_ratio_range"]
    if r_t > rules["thickness_ratio_fail"]:
        status = "fail"
        issues.append({"severity": "fail", "rule": "rib_thickness_ratio", "detail": f"{r_t:.3f}x > {rules['thickness_ratio_fail']}x (high sink-mark risk)"})
    elif r_t > t_hi:
        if status == "pass":
            status = "warn"
        issues.append({"severity": "warn", "rule": "rib_thickness_ratio", "detail": f"{r_t:.3f}x above recommended {t_hi}x"})
    elif r_t < t_lo:
        if status == "pass":
            status = "warn"
        issues.append({"severity": "warn", "rule": "rib_thickness_ratio", "detail": f"{r_t:.3f}x below recommended {t_lo}x (fill risk)"})

    if r_h > rules["max_height_ratio"]:
        status = "fail"
        issues.append({"severity": "fail", "rule": "rib_height_ratio", "detail": f"{r_h:.2f}x > max {rules['max_height_ratio']}x"})

    ratios: Dict[str, Any] = {"thickness_ratio": round(r_t, 4), "height_ratio": round(r_h, 4)}

    if args.spacing is not None:
        r_s = float(args.spacing) / t
        ratios["spacing_ratio"] = round(r_s, 4)
        if r_s < rules["min_spacing_ratio"]:
            status = "fail"
            issues.append({"severity": "fail", "rule": "rib_spacing_ratio", "detail": f"{r_s:.2f}x < min {rules['min_spacing_ratio']}x"})

    if args.fillet is not None:
        r_f = float(args.fillet) / t
        ratios["fillet_ratio"] = round(r_f, 4)
        f_lo, f_hi = rules["base_fillet_ratio_range"]
        if r_f < f_lo or r_f > f_hi:
            if status == "pass":
                status = "warn"
            issues.append({"severity": "warn", "rule": "rib_base_fillet_ratio", "detail": f"{r_f:.3f}x outside [{f_lo}, {f_hi}]"})

    if args.draft_deg is not None:
        ratios["draft_deg"] = float(args.draft_deg)
        if float(args.draft_deg) < rules["min_draft_deg"]:
            status = "fail"
            issues.append({"severity": "fail", "rule": "rib_draft_deg", "detail": f"{args.draft_deg} deg < min {rules['min_draft_deg']} deg"})

    ok = status != "fail"
    _print_json({"ok": ok, "status": status, "ratios": ratios, "issues": issues})
    return 0 if ok else 1


def cmd_snap_fit(args: argparse.Namespace) -> int:
    im = _load_json(DFM_RULES_PATH)["injection_molding"]
    resins = im["resins"]
    tapers = im["snap_fit_taper_constants"]
    resin_key = args.resin.upper().replace("+", "_")
    if resin_key not in resins:
        _print_json({"ok": False, "status": "fail", "error": f"Unknown resin '{args.resin}'. Valid: {sorted(resins.keys())}"})
        return 2
    r = resins[resin_key]
    eps_max = r["snap_strain_repeated"] if args.repeated else r["snap_strain_single"]
    if eps_max is None:
        _print_json({"ok": False, "status": "fail", "error": f"Resin '{resin_key}' is elastomeric; cantilever snap-fit formula N/A."})
        return 2

    tc = tapers[args.taper]
    L = float(args.length)
    h = float(args.root_h)
    b = float(args.width)
    y = float(args.undercut)
    Q = float(args.q_factor)
    alpha_deg = float(args.lead_angle)
    alpha_rad = math.radians(alpha_deg)
    mu = float(r["friction_mu"])
    E = float(r["flex_modulus_mpa"])

    eps_actual = tc["eps_coeff"] * h * y / (L * L * Q)
    y_max = tc["y_coeff"] * (eps_max * L * L / h) * Q
    P = (E * b * (h ** 3) * y) / (tc["p_denom"] * (L ** 3))
    denom = 1.0 - mu * math.tan(alpha_rad)
    mating_force = P * (mu + math.tan(alpha_rad)) / denom if denom > 0 else float("inf")
    self_lock_deg = math.degrees(math.atan(1.0 / mu))
    slenderness = L / h

    status = "pass"
    issues: List[Dict[str, str]] = []
    if eps_actual > eps_max:
        status = "fail"
        issues.append({"severity": "fail", "rule": "snap_strain", "detail": f"epsilon {eps_actual*100:.2f}% > max {eps_max*100:.2f}% (try taper=linear_thickness or increase L)"})
    if denom <= 0.15:
        status = "fail"
        issues.append({"severity": "fail", "rule": "self_locking_lead_angle", "detail": f"lead_angle {alpha_deg} deg approaches self-lock {self_lock_deg:.1f} deg"})
    if slenderness < 5.0:
        if status == "pass":
            status = "warn"
        issues.append({"severity": "warn", "rule": "slenderness_ratio", "detail": f"L/h={slenderness:.2f} < 5.0 (shear & wall bending dominate)"})
    if alpha_deg > 35.0:
        if status == "pass":
            status = "warn"
        issues.append({"severity": "warn", "rule": "lead_angle", "detail": f"lead_angle {alpha_deg} deg > recommended 25-35 deg"})

    ok = status != "fail"
    _print_json({
        "ok": ok,
        "status": status,
        "resin": resin_key,
        "taper": args.taper,
        "metrics": {
            "epsilon_actual_pct": round(eps_actual * 100.0, 4),
            "epsilon_max_pct": round(eps_max * 100.0, 4),
            "y_max_mm": round(y_max, 4),
            "undercut_mm": round(y, 4),
            "deflection_force_n": round(P, 3),
            "mating_force_n": round(mating_force, 3) if math.isfinite(mating_force) else None,
            "self_lock_angle_deg": round(self_lock_deg, 2),
            "slenderness_ratio": round(slenderness, 3),
        },
        "issues": issues,
    })
    return 0 if ok else 1


def cmd_oring_gland(args: argparse.Namespace) -> int:
    og = _load_json(DFM_RULES_PATH)["oring_static_glands"]
    cs = float(args.cs)
    L = float(args.groove_depth)
    G = float(args.groove_width)
    squeeze_pct = ((cs - L) / cs) * 100.0
    fill_pct = (math.pi * (cs * 0.5) ** 2) / (L * G) * 100.0

    rec_depth = [round(cs * 0.75, 2), round(cs * 0.80, 2)] if args.mode == "axial" else [round(cs * 0.78, 2), round(cs * 0.84, 2)]
    rec_width = [round(cs * 1.25, 2), round(cs * 1.40, 2)]

    status = "pass"
    issues: List[Dict[str, str]] = []
    sq_lo, sq_hi = og["squeeze_allow_pct"]
    fl_lo, fl_hi = og["fill_allow_pct"]
    if squeeze_pct < sq_lo or squeeze_pct > sq_hi:
        status = "fail"
        issues.append({"severity": "fail", "rule": "oring_squeeze_pct", "detail": f"squeeze {squeeze_pct:.2f}% outside allowable [{sq_lo}, {sq_hi}]%"})
    if fill_pct > og["fill_fail_pct"]:
        status = "fail"
        issues.append({"severity": "fail", "rule": "oring_fill_pct", "detail": f"fill {fill_pct:.2f}% > {og['fill_fail_pct']}% (hydraulic lock / cracked plastic boss risk!)"})
    elif fill_pct < fl_lo or fill_pct > fl_hi:
        if status == "pass":
            status = "warn"
        issues.append({"severity": "warn", "rule": "oring_fill_pct", "detail": f"fill {fill_pct:.2f}% outside recommended [{fl_lo}, {fl_hi}]%"})

    ok = status != "fail"
    _print_json({
        "ok": ok,
        "status": status,
        "mode": args.mode,
        "metrics": {
            "cs_mm": cs,
            "groove_depth_mm": L,
            "groove_width_mm": G,
            "squeeze_pct": round(squeeze_pct, 2),
            "fill_pct": round(fill_pct, 2),
            "recommended_depth_mm": rec_depth,
            "recommended_width_mm": rec_width,
        },
        "issues": issues,
    })
    return 0 if ok else 1


def cmd_sheet_metal(args: argparse.Namespace) -> int:
    sm = _load_json(DFM_RULES_PATH)["sheet_metal"]
    alloy_key = args.alloy.upper()
    if alloy_key not in sm["alloys"]:
        _print_json({"ok": False, "status": "fail", "error": f"Unknown alloy '{args.alloy}'. Valid: {sorted(sm['alloys'].keys())}"})
        return 2
    al = sm["alloys"][alloy_key]
    t = float(args.thickness)
    R = float(args.bend_radius)
    A = float(args.angle_deg)
    K = float(args.k_factor) if args.k_factor is not None else float(al["k_factor_default"])

    ba = (math.pi / 180.0) * A * (R + K * t)
    ossb = (R + t) * math.tan(math.radians(A * 0.5))
    bd = 2.0 * ossb - ba
    flat_len = (float(args.leg1) + float(args.leg2) - bd) if (args.leg1 is not None and args.leg2 is not None) else None

    r_min = al["min_bend_radius_mult_across"] * t
    status = "pass"
    issues: List[Dict[str, str]] = []
    if R + 1e-9 < r_min:
        status = "fail"
        issues.append({"severity": "fail", "rule": "min_bend_radius", "detail": f"R={R:.2f} mm < min {r_min:.2f} mm ({al['min_bend_radius_mult_across']}x t) for {alloy_key} (cracking risk!)"})

    if args.hole_to_bend is not None:
        h_min = 2.5 * t + R
        if float(args.hole_to_bend) + 1e-9 < h_min:
            status = "fail"
            issues.append({"severity": "fail", "rule": "hole_to_bend", "detail": f"{args.hole_to_bend} mm < min {h_min:.2f} mm (2.5t + R)"})

    if args.flange is not None:
        f_min = sm["clearances"]["min_flange_mult_t"] * t
        if float(args.flange) + 1e-9 < f_min:
            status = "fail"
            issues.append({"severity": "fail", "rule": "min_flange", "detail": f"{args.flange} mm < min {f_min:.2f} mm (4t)"})

    if args.pem is not None:
        pem_tbl = sm["pem_edge_min_mm"]
        if args.pem not in pem_tbl:
            _print_json({"ok": False, "status": "fail", "error": f"Unknown PEM key '{args.pem}'. Valid: {sorted(pem_tbl.keys())}"})
            return 2
        if args.pem_edge is not None:
            p_min = pem_tbl[args.pem]["min_edge_mm"]
            if float(args.pem_edge) + 1e-9 < p_min:
                status = "fail"
                issues.append({"severity": "fail", "rule": "pem_min_edge", "detail": f"{args.pem_edge} mm < min {p_min} mm for {args.pem}"})

    ok = status != "fail"
    _print_json({
        "ok": ok,
        "status": status,
        "alloy": alloy_key,
        "metrics": {
            "k_factor": K,
            "min_bend_radius_mm": round(r_min, 3),
            "ba_mm": round(ba, 4),
            "ossb_mm": round(ossb, 4),
            "bd_mm": round(bd, 4),
            "flat_length_mm": round(flat_len, 4) if flat_len is not None else None,
        },
        "issues": issues,
    })
    return 0 if ok else 1


def cmd_emc_thermal(args: argparse.Namespace) -> int:
    rules = _load_json(DFM_RULES_PATH)["thermal_and_emc"]
    ergo = _load_json(ERGO_RULES_PATH)["micro_craft"]["grille_oar"]
    status = "pass"
    issues: List[Dict[str, str]] = []
    metrics: Dict[str, Any] = {}

    if args.freq_ghz is not None:
        f = float(args.freq_ghz)
        lam = 300.0 / f
        l20 = lam / rules["emc_slot_lambda_div"]
        l50 = lam / rules["emc_slot_strict_lambda_div"]
        metrics.update({"freq_ghz": f, "lambda_mm": round(lam, 3), "max_slot_lambda20_mm": round(l20, 3), "max_slot_lambda50_mm": round(l50, 3)})
        if args.slot_mm is not None:
            L = float(args.slot_mm)
            se = 20.0 * math.log10(lam / (2.0 * L)) if L > 0 else 999.0
            metrics["slot_mm"] = L
            metrics["se_single_db"] = round(se, 2)
            if L > l20:
                status = "fail"
                issues.append({"severity": "fail", "rule": "emc_slot_lambda20", "detail": f"slot {L} mm > lambda/20 ({l20:.2f} mm) at {f} GHz; switch to circular/hex hole array"})

    if args.grille_hole_mm is not None and args.grille_pitch_mm is not None:
        d = float(args.grille_hole_mm)
        p = float(args.grille_pitch_mm)
        coeff = ergo["staggered_60deg_coeff"] if args.grille_pattern == "60deg" else ergo["inline_90deg_coeff"]
        oar_pct = coeff * ((d / p) ** 2) * 100.0
        web = p - d
        metrics["grille_oar_pct"] = round(oar_pct, 2)
        metrics["grille_web_mm"] = round(web, 3)
        if oar_pct < ergo["muffle_below_pct"]:
            status = "fail"
            issues.append({"severity": "fail", "rule": "grille_oar_muffle", "detail": f"OAR {oar_pct:.1f}% < {ergo['muffle_below_pct']}% (acoustic muffling / choked airflow)"})
        elif oar_pct < ergo["consumer_audio_pct"][0]:
            if status == "pass":
                status = "warn"
            issues.append({"severity": "warn", "rule": "grille_oar_low", "detail": f"OAR {oar_pct:.1f}% below consumer target {ergo['consumer_audio_pct'][0]}%"})
        if web < ergo["min_web_mm"][0]:
            if status == "pass":
                status = "warn"
            issues.append({"severity": "warn", "rule": "grille_web_thin", "detail": f"web {web:.2f} mm < {ergo['min_web_mm'][0]} mm"})

    if args.via_count is not None:
        r_drill = float(args.via_drill_mm) * 0.5
        t_plate = 0.025  # 25 um Cu plating
        a_cu_m2 = math.pi * ((r_drill ** 2) - ((r_drill - t_plate) ** 2)) * 1e-6
        l_pcb_m = float(args.pcb_t_mm) * 1e-3
        r_single = l_pcb_m / (400.0 * a_cu_m2)
        r_array = r_single / max(1, int(args.via_count))
        metrics["thermal_via_r_single_c_w"] = round(r_single, 2)
        metrics["thermal_via_r_array_c_w"] = round(r_array, 2)
        metrics["via_count"] = int(args.via_count)

    ok = status != "fail"
    _print_json({"ok": ok, "status": status, "metrics": metrics, "issues": issues})
    return 0 if ok else 1


def cmd_vdi_lookup(args: argparse.Namespace) -> int:
    ergo = _load_json(ERGO_RULES_PATH)
    raw = str(args.grade).strip().upper().replace(" ", "")
    if raw.startswith("MT"):
        key = raw if "-" in raw else f"MT-{raw[2:]}"
        mt = ergo["mold_tech_grades"]
        if key not in mt:
            _print_json({"ok": False, "error": f"Unknown Mold-Tech grade '{args.grade}'. Valid: {sorted(mt.keys())}"})
            return 2
        row = mt[key]
        _print_json({"ok": True, "standard": "Mold-Tech", "grade": key, **row})
        return 0

    vkey = raw.replace("VDI", "").replace("-", "")
    vdi = ergo["vdi_3400_grades"]
    if vkey not in vdi:
        _print_json({"ok": False, "error": f"Unknown VDI 3400 grade '{args.grade}'. Valid: {sorted(vdi.keys(), key=int)}"})
        return 2
    row = vdi[vkey]
    _print_json({
        "ok": True,
        "standard": "VDI 3400",
        "grade": f"VDI {vkey}",
        **row,
        "blender_bump_dist_m": [round(v * 0.001, 6) for v in row["blender_bump_dist_mm"]],
    })
    return 0


def cmd_emit_cad(args: argparse.Namespace) -> int:
    w, d, h = float(args.pcb_w), float(args.pcb_d), float(args.pcb_h)
    wall, fil = float(args.wall), float(args.fillet)
    if args.format == "build123d":
        code = (
            '"""Generated parametric B-Rep enclosure (build123d, Apache-2.0)."""\n'
            "from build123d import (\n"
            "    Axis, BuildPart, BuildSketch, Plane, Rectangle,\n"
            "    chamfer, export_gltf, export_step, extrude, fillet, offset,\n"
            ")\n\n"
            f"OUTER_W, OUTER_D, OUTER_H = {w + 2*wall + 2.0:.2f}, {d + 2*wall + 2.0:.2f}, {h:.2f}\n"
            f"WALL, FILLET_R = {wall:.2f}, {fil:.2f}\n\n"
            "with BuildPart() as enclosure:\n"
            "    with BuildSketch(Plane.XY):\n"
            "        Rectangle(OUTER_W, OUTER_D)\n"
            "    extrude(amount=OUTER_H)\n"
            "    fillet(enclosure.edges().filter_by(Axis.Z), radius=FILLET_R)\n"
            "    chamfer(enclosure.edges().filter_by(lambda e: e.bounding_box().max.Z < 0.5), length=0.6)\n"
            "    offset(amount=-WALL, openings=enclosure.faces().sort_by(Axis.Z)[-1])\n\n"
            'export_step(enclosure.part, "enclosure.step")\n'
            'export_gltf(enclosure.part, "enclosure.glb", binary=True, linear_deflection=0.05)\n'
        )
    else:
        code = (
            "# Generated headless KiCad 9 CI config (KiBot, AGPL-3.0 external CLI/Docker)\n"
            "# Run: docker run --rm -v \"$(pwd)\":/workdir -w /workdir ghcr.io/inti-cmnb/kicad9_auto_full:latest kibot -c kibot.yaml\n"
            "kibot:\n"
            "  version: 1\n"
            "preflight:\n"
            "  run_erc: true\n"
            "  run_drc: true\n"
            "outputs:\n"
            "  - name: fab_gerbers\n"
            "    type: gerber\n"
            "    dir: outputs/gerbers\n"
            "  - name: fab_drills\n"
            "    type: excellon\n"
            "    dir: outputs/gerbers\n"
            "  - name: board_step\n"
            "    type: step\n"
            "    dir: outputs/3d\n"
            "    options:\n"
            "      metric_units: true\n"
            "  - name: interactive_bom\n"
            "    type: ibom\n"
            "    dir: outputs/docs\n"
            "  - name: board_render_3d\n"
            "    type: render_3d\n"
            "    dir: outputs/renders\n"
            "    options:\n"
            "      ray_tracing: true\n"
            "      width: 1920\n"
            "      height: 1080\n"
        )

    out_path = str(args.out) if args.out else None
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(code, encoding="utf-8")
    _print_json({"ok": True, "format": args.format, "out": out_path, "code": code})
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="dfm_audit.py",
        description="Deterministic DFM, Ergonomics/VDI 3400, Parker O-Ring, EMC/Thermal & Code-CAD emitter (stdlib only).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    p_rib = sub.add_parser("im-rib", help="Check injection-molded rib proportions.")
    p_rib.add_argument("--wall", type=float, required=True)
    p_rib.add_argument("--rib-t", type=float, required=True)
    p_rib.add_argument("--rib-h", type=float, required=True)
    p_rib.add_argument("--spacing", type=float, default=None)
    p_rib.add_argument("--fillet", type=float, default=None)
    p_rib.add_argument("--draft-deg", type=float, default=None)
    p_rib.set_defaults(func=cmd_im_rib)

    p_snap = sub.add_parser("snap-fit", help="Check BASF/MIT 2.008 cantilever snap-fit.")
    p_snap.add_argument("--resin", required=True)
    p_snap.add_argument("--length", type=float, required=True)
    p_snap.add_argument("--root-h", type=float, required=True)
    p_snap.add_argument("--width", type=float, required=True)
    p_snap.add_argument("--undercut", type=float, required=True)
    p_snap.add_argument("--taper", choices=["uniform", "linear_thickness", "parabolic", "linear_width"], default="uniform")
    p_snap.add_argument("--lead-angle", type=float, default=30.0)
    p_snap.add_argument("--repeated", action="store_true")
    p_snap.add_argument("--q-factor", type=float, default=1.0)
    p_snap.set_defaults(func=cmd_snap_fit)

    p_or = sub.add_parser("oring-gland", help="Check Parker ORD 5700 static O-ring gland.")
    p_or.add_argument("--cs", type=float, required=True)
    p_or.add_argument("--groove-depth", type=float, required=True)
    p_or.add_argument("--groove-width", type=float, required=True)
    p_or.add_argument("--mode", choices=["axial", "radial"], default="axial")
    p_or.set_defaults(func=cmd_oring_gland)

    p_sm = sub.add_parser("sheet-metal", help="Compute BA/OSSB/BD and check alloy bend/PEM rules.")
    p_sm.add_argument("--alloy", required=True)
    p_sm.add_argument("--thickness", type=float, required=True)
    p_sm.add_argument("--bend-radius", type=float, required=True)
    p_sm.add_argument("--angle-deg", type=float, default=90.0)
    p_sm.add_argument("--k-factor", type=float, default=None)
    p_sm.add_argument("--leg1", type=float, default=None)
    p_sm.add_argument("--leg2", type=float, default=None)
    p_sm.add_argument("--hole-to-bend", type=float, default=None)
    p_sm.add_argument("--flange", type=float, default=None)
    p_sm.add_argument("--pem", default=None)
    p_sm.add_argument("--pem-edge", type=float, default=None)
    p_sm.set_defaults(func=cmd_sheet_metal)

    p_et = sub.add_parser("emc-thermal", help="Check EMC lambda/20 slot SE, grille OAR & PCB thermal vias.")
    p_et.add_argument("--freq-ghz", type=float, default=None)
    p_et.add_argument("--slot-mm", type=float, default=None)
    p_et.add_argument("--grille-hole-mm", type=float, default=None)
    p_et.add_argument("--grille-pitch-mm", type=float, default=None)
    p_et.add_argument("--grille-pattern", choices=["60deg", "90deg"], default="60deg")
    p_et.add_argument("--via-count", type=int, default=None)
    p_et.add_argument("--via-drill-mm", type=float, default=0.3)
    p_et.add_argument("--pcb-t-mm", type=float, default=1.6)
    p_et.set_defaults(func=cmd_emc_thermal)

    p_vdi = sub.add_parser("vdi-lookup", help="Look up VDI 3400 or Mold-Tech grade.")
    p_vdi.add_argument("--grade", required=True)
    p_vdi.set_defaults(func=cmd_vdi_lookup)

    p_cad = sub.add_parser("emit-cad", help="Emit parameterized build123d Python script or KiBot YAML.")
    p_cad.add_argument("--format", choices=["build123d", "kibot"], required=True)
    p_cad.add_argument("--pcb-w", type=float, default=80.0)
    p_cad.add_argument("--pcb-d", type=float, default=50.0)
    p_cad.add_argument("--pcb-h", type=float, default=26.0)
    p_cad.add_argument("--wall", type=float, default=2.2)
    p_cad.add_argument("--fillet", type=float, default=4.0)
    p_cad.add_argument("--out", type=Path, default=None)
    p_cad.set_defaults(func=cmd_emit_cad)

    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
