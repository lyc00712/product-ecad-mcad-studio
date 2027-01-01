#!/usr/bin/env python3
"""Comprehensive v2.0.0 functional, aesthetic, Apple-ID, vessel-craft, CMF/color, containment, 4-map PCB, alpha-stencil, PBR/HDRI, integration & live-API test suite."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = WORKSPACE_ROOT / "product-ecad-mcad-studio"
SCRIPTS_DIR = SKILL_DIR / "scripts"
TESTS_OUT = WORKSPACE_ROOT / "dev_tests" / "test_artifacts"


def run_script(script_rel: str, args: List[str], env_extra: Dict[str, str] | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if env_extra:
        env.update(env_extra)
    cmd = [sys.executable, "-B", str(SCRIPTS_DIR / script_rel), *args]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=45, env=env)


def test_verify_gate(tmp: Path) -> List[Dict[str, Any]]:
    cases = []

    # 1. HTML 404 renamed to .step MUST be rejected!
    fake_step = tmp / "fake_part.step"
    fake_step.write_text("<!DOCTYPE html><html><head><title>404 Not Found</title></head><body>Not found</body></html>", encoding="utf-8")
    p1 = run_script("model_sources/verify.py", [str(fake_step)])
    r1 = json.loads(p1.stdout)
    cases.append(
        {
            "test": "verify_blocks_html_disguised_as_step",
            "passed": p1.returncode == 1 and r1["valid"] is False and "html" in r1["reason"],
            "reason": r1["reason"],
        }
    )

    # 2. Valid STEP header passes; valid GLB magic passes; bad GLB rejected
    real_step = tmp / "ok.step"
    real_step.write_text("ISO-10303-21;\nHEADER;\nENDSEC;\nDATA;\nENDSEC;\nEND-ISO-10303-21;\n", encoding="utf-8")
    p2 = run_script("model_sources/verify.py", [str(real_step)])
    r2 = json.loads(p2.stdout)
    cases.append({"test": "verify_accepts_valid_step", "passed": p2.returncode == 0 and r2["valid"] is True})

    fake_glb = tmp / "bad.glb"
    fake_glb.write_bytes(b"NOT_A_GLB_HEADER_1234567890")
    p3 = run_script("model_sources/verify.py", [str(fake_glb)])
    cases.append({"test": "verify_rejects_bad_glb_magic", "passed": p3.returncode == 1})

    return cases


def test_normalize_and_stackup(tmp: Path) -> List[Dict[str, Any]]:
    cases = []

    # 1. Provenance interception + v1.1.0 extra fields passthrough
    p_unv = tmp / "unv.json"
    p_unv.write_text(
        json.dumps(
            {
                "part_id": "guessed_igbt",
                "mpn": "FAKE-IGBT",
                "name": "Unverified IGBT",
                "category": "igbt",
                "part_domain": "electronic",
                "bbox_local_mm": {"x": 10.2, "y": 4.5, "z": 21.0},
                "provenance": {"source_type": "datasheet", "source_urls": ["https://example.com/blog"]},
            }
        ),
        encoding="utf-8",
    )
    pu = run_script("normalize_part.py", ["--input", str(p_unv), "--strict"])
    ru = json.loads(pu.stdout)
    cases.append({"test": "normalize_provenance_interception", "passed": pu.returncode == 1 and ru["confidence"] == "unverified"})

    # 2. v1.1.0 schema validation with new fields
    p_v11 = tmp / "v11_part.json"
    p_v11.write_text(
        json.dumps(
            {
                "part_id": "ihw20n135r5_to220",
                "mpn": "IHW20N135R5",
                "name": "1350V IGBT",
                "category": "igbt",
                "part_domain": "electronic",
                "bbox_local_mm": {"x": 0.0104, "y": "4.6mm", "z": 0.0211},
                "provenance": {
                    "source_type": "kicad_gitlab",
                    "source_urls": ["https://gitlab.com/kicad/libraries/kicad-packages3D/-/raw/master/Package_TO_SOT_THT.3dshapes/TO-220-3_Vertical.step"],
                },
                "asset_source": "kicad_gitlab",
                "lead_geometry_present": True,
                "materials_assigned": ["Body_Epoxy_Matte", "Aluminum_Brushed", "Solder_Tin"],
                "license": "CC-BY-SA-4.0-KiCad-Exception",
                "commercial_use_allowed": True,
                "resolution_trace": [{"source": "kicad_gitlab", "status": "hit"}],
            }
        ),
        encoding="utf-8",
    )
    pv11 = run_script("normalize_part.py", ["--input", str(p_v11), "--input-unit", "m", "--export-unit", "m", "--strict"])
    rv11 = json.loads(pv11.stdout)
    ok_v11 = (
        pv11.returncode == 0
        and abs(rv11["bbox_local_mm"]["x"] - 10.4) < 0.01
        and rv11.get("asset_source") == "kicad_gitlab"
        and rv11.get("lead_geometry_present") is True
        and rv11.get("commercial_use_allowed") is True
    )
    cases.append({"test": "normalize_v11_fields_and_mm_conversion", "passed": ok_v11})

    # 3. Stackup: overlap caught + KiCad Y-flip accurate + full 35-component v1.1 induction cooker passes 0 errors!
    overlap = tmp / "overlap.json"
    overlap.write_text(
        json.dumps(
            {
                "pcb": {"name": "P", "center_mm": [0, 0, 10], "size_mm": [100, 100, 1.6]},
                "components": [
                    {"name": "A", "mount_surface": "pcb", "pcb_name": "P", "side": "top", "pos_mm": [0, 0, 10.8], "bbox_mm": [20, 20, 10]},
                    {"name": "B", "mount_surface": "pcb", "pcb_name": "P", "side": "top", "pos_mm": [5, 0, 10.8], "bbox_mm": [20, 20, 10]},
                ],
            }
        ),
        encoding="utf-8",
    )
    po = run_script("stackup_check.py", [str(overlap)])
    cases.append({"test": "stackup_detects_overlap", "passed": po.returncode == 1 and any(e["type"] == "interference" for e in json.loads(po.stdout)["errors"])})

    kicad_ok = tmp / "kicad_ok.json"
    kicad_ok.write_text(
        json.dumps(
            {
                "pcb": {"name": "P", "center_mm": [0, 0, 10.0], "size_mm": [100, 100, 1.6]},
                "components": [
                    {"name": "TopU", "pcb_name": "P", "kicad_pos_mm": [10.0, 25.0], "side": "top", "bbox_mm": [10, 10, 4], "voltage_domain": "LV_5V"},
                    {"name": "BotR", "pcb_name": "P", "kicad_pos_mm": [10.0, -25.0], "side": "bottom", "bbox_mm": [6, 4, 2], "voltage_domain": "LV_5V"},
                ],
            }
        ),
        encoding="utf-8",
    )
    pk = run_script("stackup_check.py", [str(kicad_ok)])
    rk = json.loads(pk.stdout)
    rmap = {c["name"]: c for c in rk["resolved_components"]}
    ok_k = pk.returncode == 0 and abs(rmap["TopU"]["center_3d_mm"][1] - (-25.0)) < 1e-4 and abs(rmap["BotR"]["rot_3d_deg"][0] - 180.0) < 1e-4
    cases.append({"test": "stackup_kicad_y_flip_and_top_bottom", "passed": ok_k})

    ic_layout = tmp / "ic_v11_layout.json"
    p_exp = run_script("3d_scripts/build_induction_cooker.py", ["--export-layout-json", str(ic_layout)])
    p_st = run_script("stackup_check.py", [str(ic_layout)])
    r_st = json.loads(p_st.stdout)
    cases.append(
        {
            "test": "stackup_v11_induction_cooker_35_components_clean",
            "passed": p_exp.returncode == 0 and p_st.returncode == 0 and r_st["summary"]["error_count"] == 0,
            "summary": r_st["summary"],
            "errors": r_st["errors"],
            "warnings": r_st["warnings"],
        }
    )

    return cases


def test_textures_and_bridges(tmp: Path) -> List[Dict[str, Any]]:
    cases = []

    # 1. Texture pack (RGBA alpha stencils + OLED) & 4-map PBR PCB generation (v1.6.0)
    tex_dir = tmp / "textures"
    pt1 = run_script("3d_scripts/texture_gen.py", ["pack", "--output-dir", str(tex_dir)])
    pt2 = run_script(
        "3d_scripts/pcb_texture_gen.py",
        ["--domain-card", str(SKILL_DIR / "assets" / "domain_cards" / "induction_cooker.json"), "--output-dir", str(tex_dir), "--px-per-mm", "8"],
    )
    ok_4map = (
        pt1.returncode == 0
        and pt2.returncode == 0
        and all((tex_dir / f"main_power_pcb_{m}.png").exists() for m in ("basecolor", "metallic", "roughness", "bump"))
        and (tex_dir / "oled_140w.png").exists()
    )
    ok_alpha = False
    try:
        from PIL import Image  # type: ignore

        stencil_names = ("ic_HT45F0035.png", "relay_srd.png", "ind_150.png", "mov_14D471K.png")
        ok_alpha = all(
            (tex_dir / nm).exists()
            and Image.open(tex_dir / nm).mode == "RGBA"
            and Image.open(tex_dir / nm).getpixel((0, 0))[3] == 0
            for nm in stencil_names
        )
    except Exception:
        ok_alpha = False
    cases.append({"test": "pillow_4map_pcb_and_rgba_alpha_stencils", "passed": ok_4map and ok_alpha, "ok_4map": ok_4map, "ok_alpha": ok_alpha})

    # 2. CircuitAgent & LCSC easyeda2kicad graceful degradation
    pca = run_script("circuit_bridge.py", ["synthesize", "--prompt", "2100W induction cooker"])
    plc = run_script("model_sources/lcsc_easyeda.py", ["probe"])
    cases.append({"test": "circuit_and_lcsc_graceful_probe", "passed": pca.returncode in (0, 2) and plc.returncode == 0})

    # 3. Optional API-key sources skip gracefully when tokens unset
    pul = run_script("model_sources/ultralibrarian.py", ["IHW20N135R5"], env_extra={"ULTRALIB_TOKEN": ""})
    ptp = run_script("model_sources/traceparts.py", ["search", "TO-220"], env_extra={"TRACEPARTS_TENANT_UID": "", "TRACEPARTS_API_KEY": ""})
    ok_opt = json.loads(pul.stdout)["status"] == "skipped_no_credentials" and json.loads(ptp.stdout)["status"] == "skipped_no_credentials"
    cases.append({"test": "optional_credentialed_sources_skip_cleanly", "passed": ok_opt})

    # 4. Grounded consumer-electronics KB lookup, Markdown comparison & unverified guard (GadgetGuide_AI- MIT)
    p_ls = run_script("compare_specs.py", ["list"])
    p_cmp = run_script("compare_specs.py", ["compare", "iPhone 15 Pro", "iPhone 16 Pro"])
    p_miss = run_script("compare_specs.py", ["lookup", "QuantumPhone 9000"])
    ok_kb = (
        p_ls.returncode == 0
        and json.loads(p_ls.stdout).get("product_count", 0) >= 6
        and p_cmp.returncode == 0
        and "| **Dimensions (mm)** |" in p_cmp.stdout
        and "149.6" in p_cmp.stdout
        and p_miss.returncode != 0
        and json.loads(p_miss.stdout).get("status") == "unverified_not_in_kb"
    )
    cases.append({"test": "consumer_electronics_kb_compare_and_unverified_guard", "passed": ok_kb})

    # 5. v1.4.0 Integration Audit: clean tri-state pass + empty insufficient-input block
    clean_spec = tmp / "clean_integration.json"
    clean_spec.write_text(
        json.dumps(
            {
                "proposed_path": "board",
                "modules": ["MCU", "PMIC", "SENSOR"],
                "interfaces": [
                    {
                        "id": "IF_I2C_SDA",
                        "voltage_domain": "VDD_1V8",
                        "endpoints": [
                            {"module": "MCU", "direction": "open_drain"},
                            {"module": "SENSOR", "direction": "open_drain"},
                        ],
                    },
                    {
                        "id": "IF_PMIC_EN",
                        "voltage_domain": "VDD_3V3",
                        "endpoints": [
                            {"module": "MCU", "direction": "output"},
                            {"module": "PMIC", "direction": "input"},
                        ],
                    },
                ],
                "power_tree": {
                    "rails": [
                        {"id": "VBUS_5V", "role": "source", "v_out_v": 5.0, "sequence_order": 0},
                        {"id": "VDD_3V3", "upstream": "VBUS_5V", "v_in_min_v": 4.2, "v_in_max_v": 5.5, "v_out_v": 3.3, "sequence_order": 1, "loads": ["MCU"]},
                        {"id": "VDD_1V8", "upstream": "VDD_3V3", "v_in_min_v": 2.5, "v_in_max_v": 3.6, "v_out_v": 1.8, "sequence_order": 2, "loads": ["SENSOR"]},
                    ]
                },
                "interconnect": {
                    "pcb_layers": 6,
                    "hdi_microvia": True,
                    "stackup_defined_before_routing": True,
                    "continuous_reference_planes": True,
                    "assembly_path": "board",
                },
                "reliability": {
                    "derating": [
                        {"ref": "C_BULK", "parameter": "voltage", "table_limit": 0.7, "declared_limit": 0.65, "actual_stress": 5.0, "rated_value": 10.0}
                    ],
                    "fmea": [
                        {"id": "FM_PMIC", "S": 9, "single_point": True, "mitigation": "OVP + thermal shutdown + backup reset supervisor", "verification": "Fault-injection bench test"}
                    ],
                    "wcca": [
                        {
                            "id": "WC_VREF",
                            "extremes_aligned": True,
                            "dimensions_covered": ["eol_aging", "self_heating_temp_drift", "dc_ac_transient", "parasitic_mechanical"],
                            "margin_reference": "spec",
                            "result_within_spec": True,
                        }
                    ],
                    "dft": {"test_points_reserved": True, "fault_isolation_partitioned": True},
                },
                "decoupling_triggers": {"frequent_req_change": False, "mandatory_second_source": False, "safety_critical_isolation": False, "thermal_path_saturated": False},
            }
        ),
        encoding="utf-8",
    )
    p_ic_ok = run_script("integration_audit.py", ["audit", str(clean_spec), "--strict"])
    r_ic_ok = json.loads(p_ic_ok.stdout) if p_ic_ok.stdout.strip() else {}
    empty_spec = tmp / "empty_integration.json"
    empty_spec.write_text("{}", encoding="utf-8")
    p_ic_empty = run_script("integration_audit.py", ["audit", str(empty_spec)])
    r_ic_empty = json.loads(p_ic_empty.stdout) if p_ic_empty.stdout.strip() else {}
    cases.append(
        {
            "test": "integration_audit_clean_and_tristate_guard",
            "passed": p_ic_ok.returncode == 0
            and r_ic_ok.get("decision") == "freeze_integration"
            and p_ic_empty.returncode == 1
            and r_ic_empty.get("decision") == "insufficient_input_not_evaluated",
        }
    )

    # 6. v1.4.0 Integration Audit catches N1/N2/N3/N7, PW7/PW8/PW14/PW16, SI/PI, D4/D12/F13/F14/W8/W9/W14/W17 & decoupling conflict
    bad_spec = tmp / "bad_integration.json"
    bad_spec.write_text(
        json.dumps(
            {
                "proposed_path": "sip",
                "modules": ["MCU"],
                "interfaces": [
                    {"id": "SIG1", "endpoints": [{"module": "MCU", "direction": "output"}, {"module": "GHOST", "direction": "output"}]},
                    {"id": "SIG1", "endpoints": [{"module": "MCU", "direction": "bogus_dir"}]},
                ],
                "power_tree": {
                    "rails": [
                        {"id": "RA", "upstream": "RB", "sequence_order": 2, "v_out_v": 1.2},
                        {"id": "RB", "upstream": "RA", "sequence_order": 1, "v_out_v": 5.0, "v_in_min_v": 3.0, "v_in_max_v": 4.0},
                        {"id": "RC", "upstream": "NO_SUCH_RAIL", "sequence_order": 1},
                    ]
                },
                "interconnect": {"hdi_microvia": True, "stackup_defined_before_routing": False, "continuous_reference_planes": False},
                "reliability": {
                    "derating": [
                        {"ref": "R1", "parameter": "power"},
                        {"ref": "C1", "parameter": "voltage", "table_limit": 0.7, "declared_limit": 0.85, "actual_stress": None, "rated_value": 16.0},
                    ],
                    "fmea": [{"id": "FM1", "S": 9, "single_point": True, "mitigation": "", "verification": ""}],
                    "wcca": [{"id": "WC1", "extremes_aligned": False, "dimensions_covered": ["eol_aging"], "margin_reference": "", "result_within_spec": False}],
                },
                "decoupling_triggers": {"safety_critical_isolation": True, "thermal_path_saturated": True},
            }
        ),
        encoding="utf-8",
    )
    p_ic_bad = run_script("integration_audit.py", ["audit", str(bad_spec)])
    r_ic_bad = json.loads(p_ic_bad.stdout) if p_ic_bad.stdout.strip() else {}
    caught_rules = {
        b["rule"]
        for dom in ("interfaces", "power_tree", "interconnect", "reliability")
        for b in (r_ic_bad.get(dom, {}).get("blocking") or [])
    }
    expected_rules = {"N1", "N2", "N3", "N7", "PW7", "PW8", "PW14", "PW16", "SI_PI_STACKUP", "SI_PI_RETURN", "D4", "D12", "F13", "F14", "W8", "W9", "W14", "W17"}
    cases.append(
        {
            "test": "integration_audit_catches_all_4domain_rules_and_decoupling",
            "passed": p_ic_bad.returncode == 1
            and expected_rules.issubset(caught_rules)
            and r_ic_bad.get("decoupling_boundaries", {}).get("high_integration_conflict") is True,
            "missing_rules": sorted(expected_rules - caught_rules),
        }
    )

    # 7. v1.4.0 High-density stackup checks (double-sided SMT, thermal coupling, decoupling loop, DFT access) + metrics CLI
    hd_layout = tmp / "hd_layout.json"
    hd_layout.write_text(
        json.dumps(
            {
                "enclosure_inner_mm": {"min_mm": [-40, -40, 0], "max_mm": [40, 40, 20]},
                "pcb": {"name": "Main", "center_mm": [0, 0, 5.0], "size_mm": [60, 60, 1.6]},
                "components": [
                    {"name": "U_SOC", "pcb_name": "Main", "kicad_pos_mm": [0, 0], "side": "top", "bbox_mm": [12, 12, 2.0], "heat_source": True, "power_dissipation_w": 2.5},
                    {"name": "U_PMIC", "pcb_name": "Main", "kicad_pos_mm": [11.5, 0], "side": "top", "bbox_mm": [6, 6, 1.5], "heat_source": True, "power_dissipation_w": 1.1},
                    {"name": "C_UNDER", "pcb_name": "Main", "kicad_pos_mm": [0, 0], "side": "bottom", "bbox_mm": [2, 1, 0.8], "decouples_ref": "U_SOC"},
                    {"name": "C_FAR", "pcb_name": "Main", "kicad_pos_mm": [-20, 0], "side": "top", "bbox_mm": [2, 1, 0.8], "decouples_ref": "U_SOC"},
                    {"name": "TP_SWD", "pcb_name": "Main", "kicad_pos_mm": [0, 20], "side": "top", "bbox_mm": [2, 2, 0.5], "role": "test_point"},
                    {"name": "SHIELD_COVER", "mount_surface": "chassis", "pos_mm": [0, -20, 8.0], "bbox_mm": [8, 8, 2.0]},
                ],
            }
        ),
        encoding="utf-8",
    )
    p_hd = run_script("stackup_check.py", [str(hd_layout)])
    r_hd = json.loads(p_hd.stdout)
    hd_err_types = {e["type"] for e in r_hd.get("errors", [])}
    hd_warn_types = {w["type"] for w in r_hd.get("warnings", [])}
    far_warn_parts = [w["parts"] for w in r_hd.get("warnings", []) if w["type"] == "decoupling_distance"]
    p_met = run_script("integration_audit.py", ["metrics", str(hd_layout)])
    r_met = json.loads(p_met.stdout) if p_met.returncode == 0 else {}
    ok_hd = (
        p_hd.returncode == 1
        and "dft_access_blocked" in hd_err_types
        and "thermal_coupling" in hd_warn_types
        and "decoupling_distance" in hd_warn_types
        and all("C_UNDER" not in p for p in far_warn_parts)
        and r_hd.get("integration_metrics", {}).get("double_sided_smt") is True
        and p_met.returncode == 0
        and r_met.get("double_sided_smt") is True
        and isinstance(r_met.get("volumetric_packing_ratio"), float)
        and isinstance(r_met.get("pcb_power_density_w_per_cm2"), float)
    )
    cases.append({"test": "high_density_stackup_and_integration_metrics", "passed": ok_hd, "errs": sorted(hd_err_types), "warns": sorted(hd_warn_types)})

    # 8. v1.5.0 CC0 physically-based-api PBR table & OpenPBR F82 preset integrity
    pbr_tbl_path = SKILL_DIR / "assets" / "pbr_physical_table.json"
    pbr_doc = json.loads(pbr_tbl_path.read_text(encoding="utf-8")) if pbr_tbl_path.is_file() else {}
    metals = pbr_doc.get("metals") or {}
    dielectrics = pbr_doc.get("dielectrics") or {}
    presets = pbr_doc.get("electronics_presets") or {}
    ok_pbr_tbl = (
        pbr_doc.get("provenance", {}).get("license") == "CC0-1.0"
        and len(metals) >= 18
        and len(dielectrics) >= 15
        and len(presets) >= 12
        and all("f82_specular_tint_linear" in metals[k] for k in ("Aluminum", "Copper", "Gold", "Nickel", "Stainless Steel", "Titanium"))
        and abs(dielectrics.get("Glass (Borosilicate)", {}).get("ior", 0.0) - 1.52) < 1e-3
        and presets.get("Body_Epoxy_Matte", {}).get("specular_ior_level", 1.0) <= 0.36
    )
    cases.append({"test": "pbr_physical_table_cc0_f82_and_anti_plastic_presets", "passed": ok_pbr_tbl})

    # 9. v1.6.0 Hard enclosure containment, PCB standoff, structural ribs & port cutout alignment gates
    bad_enc = tmp / "bad_enclosure.json"
    bad_enc.write_text(
        json.dumps(
            {
                "enclosure_outer_mm": {"min_mm": [-50, -30, 0], "max_mm": [50, 30, 20]},
                "wall_thickness_mm": 2.0,
                "enclosure_structures": [{"name": "Center_Rib", "min_mm": [-2, -25, 2], "max_mm": [2, 25, 10]}],
                "port_openings": [{"id": "PO_USB", "wall": "-Y", "window_min_mm": [10.0, 4.0], "window_max_mm": [20.0, 9.0], "max_protrusion_mm": 0.5}],
                "pcbs": [{"name": "Low_Wide_PCB", "center_mm": [0, 0, 3.0], "size_mm": [98.0, 50.0, 1.6]}],
                "components": [
                    {"name": "RibClipper", "pcb_name": "Low_Wide_PCB", "mount_surface": "pcb", "side": "top", "pos_mm": [0, 0, 3.8], "bbox_mm": [8, 8, 5]},
                    {"name": "WallClipper", "pcb_name": "Low_Wide_PCB", "mount_surface": "pcb", "side": "top", "pos_mm": [45, 0, 3.8], "bbox_mm": [12, 8, 5]},
                    {"name": "BadPort", "pcb_name": "Low_Wide_PCB", "mount_surface": "pcb", "side": "top", "port_opening": "PO_USB", "pos_mm": [25, -24, 3.8], "bbox_mm": [9, 7, 3.3]},
                ],
            }
        ),
        encoding="utf-8",
    )
    p_be = run_script("stackup_check.py", [str(bad_enc)])
    r_be = json.loads(p_be.stdout)
    be_types = {e["type"] for e in r_be.get("errors", [])}
    ok_be = p_be.returncode == 1 and {"enclosure_wall_clipping", "pcb_underside_clipping", "enclosure_overflow", "port_cutout_misaligned"}.issubset(be_types)
    cases.append({"test": "v16_hard_enclosure_containment_and_port_cutout_gates", "passed": ok_be, "caught": sorted(be_types)})

    # 10. v1.6.0 Complete 140W GaN Smart Power Hub (38 parts, 2 PCBs, CNC cutouts, double-sided SMT) passes 0 errors & 0 warnings!
    hub_layout = tmp / "smart_hub_v16.json"
    p_he = run_script("3d_scripts/build_smart_power_hub.py", ["--export-layout-json", str(hub_layout)])
    p_hs = run_script("stackup_check.py", [str(hub_layout)])
    r_hs = json.loads(p_hs.stdout) if p_hs.stdout.strip() else {}
    p_hm = run_script("integration_audit.py", ["metrics", str(hub_layout)])
    r_hm = json.loads(p_hm.stdout) if p_hm.stdout.strip() else {}
    ok_hub = (
        p_he.returncode == 0
        and p_hs.returncode == 0
        and r_hs.get("summary", {}).get("error_count") == 0
        and r_hs.get("summary", {}).get("warning_count") == 0
        and r_hs.get("integration_metrics", {}).get("double_sided_smt") is True
        and p_hm.returncode == 0
        and r_hm.get("pcb_count") == 2
    )
    cases.append({"test": "v16_smart_power_hub_38_parts_zero_errors_zero_warnings", "passed": ok_hub, "summary": r_hs.get("summary")})

    # 11. v1.7.0 CMF RAL/OKLCH palette table, authentic electronics colorimetry & storytelling lighting presets
    cmf_path = SKILL_DIR / "assets" / "cmf_ral_palettes.json"
    cmf_doc = json.loads(cmf_path.read_text(encoding="utf-8")) if cmf_path.is_file() else {}
    elec_c = cmf_doc.get("authentic_electronics_colors") or {}
    taiyo = elec_c.get("pcb_solder_mask_taiyo_green") or {}
    lights = cmf_doc.get("storytelling_lighting_presets") or {}
    ok_cmf = (
        len(cmf_doc.get("industrial_chassis_palettes") or {}) >= 6
        and len(elec_c) >= 10
        and taiyo.get("bare_srgb") == [8, 30, 17]
        and taiyo.get("subsurface_weight", 0.0) > 0.0
        and "cinematic_dark_industrial" in lights
        and lights["cinematic_dark_industrial"].get("key_cct_k") == 4500
        and lights["cinematic_dark_industrial"].get("rim_cct_k") == 7200
    )
    cases.append({"test": "v17_cmf_ral_palettes_and_storytelling_lighting_presets", "passed": ok_cmf})

    # 12. v2.0.0 Design aesthetics rules (G2/G3, Japanese masters, Apple ID/M4, vessels) + Apple Hub 0-error stackup + Vessels manifest
    aes_path = SKILL_DIR / "assets" / "design_aesthetics_rules.json"
    aes_doc = json.loads(aes_path.read_text(encoding="utf-8")) if aes_path.is_file() else {}
    masters = aes_doc.get("japanese_masters_canon") or {}
    vessels_cfg = aes_doc.get("everyday_vessel_families") or {}
    apple_lay = tmp / "apple_hub_v20.json"
    p_ae = run_script("3d_scripts/build_apple_style_compute_hub.py", ["--export-layout-json", str(apple_lay)])
    p_as = run_script("stackup_check.py", [str(apple_lay)])
    r_as = json.loads(p_as.stdout) if p_as.stdout.strip() else {}
    v_man = tmp / "vessels_v20.json"
    p_vm = run_script("3d_scripts/build_everyday_vessels.py", ["--export-manifest", str(v_man)])
    r_vm = json.loads(v_man.read_text(encoding="utf-8")) if v_man.is_file() else {}
    ok_v20 = (
        {"sori_yanagi", "kenya_hara", "naoto_fukasawa", "oki_sato_nendo"}.issubset(masters.keys())
        and len(vessels_cfg) >= 5
        and p_ae.returncode == 0
        and p_as.returncode == 0
        and r_as.get("summary", {}).get("error_count") == 0
        and r_as.get("summary", {}).get("warning_count") == 0
        and p_vm.returncode == 0
        and len(r_vm.get("vessels") or []) == 5
    )
    cases.append({"test": "v20_aesthetics_apple_hub_zero_errors_and_everyday_vessels", "passed": ok_v20, "apple_summary": r_as.get("summary")})

    # 13. v2.1.0 Granular matte IC/PCB surfaces & 6-tier anti-convergence reflectance stratification
    pbr_v21 = json.loads((SKILL_DIR / "assets" / "pbr_physical_table.json").read_text(encoding="utf-8"))
    cmf_v21 = json.loads((SKILL_DIR / "assets" / "cmf_ral_palettes.json").read_text(encoding="utf-8"))
    tiers = pbr_v21.get("reflectance_tiers") or {}
    ep = pbr_v21.get("electronics_presets") or {}
    ae = cmf_v21.get("authentic_electronics_colors") or {}
    # Verify wide roughness & specular spread across presets (anti-convergence!)
    diel_specs = [v["specular_ior_level"] for v in ep.values() if "specular_ior_level" in v]
    all_r_lo = [v["roughness_range"][0] for v in ep.values() if "roughness_range" in v]
    all_r_hi = [v["roughness_range"][1] for v in ep.values() if "roughness_range" in v]
    ok_v21 = (
        len([k for k in tiers if k.startswith("tier_")]) == 6
        and ep.get("Body_Epoxy_Matte", {}).get("specular_ior_level", 1.0) <= 0.16
        and ep.get("Body_Epoxy_Matte", {}).get("roughness_range", [0, 0])[0] >= 0.64
        and ep.get("Body_Epoxy_Matte", {}).get("coat_weight", 1.0) == 0.0
        and ep.get("PCB_SolderMask_Matte", {}).get("coat_weight", 1.0) == 0.0
        and ep.get("PCB_SolderMask_Matte", {}).get("roughness_range", [0, 0])[0] >= 0.56
        and ae.get("pcb_solder_mask_matte_black", {}).get("coat_weight", 1.0) == 0.0
        and ae.get("pcb_solder_mask_taiyo_green", {}).get("coat_weight", 1.0) == 0.0
        and (max(all_r_hi) - min(all_r_lo)) >= 0.75
        and (max(diel_specs) - min(diel_specs)) >= 0.38
    )
    cases.append({
        "test": "v21_granular_matte_ic_pcb_and_6tier_reflectance_stratification",
        "passed": ok_v21,
        "roughness_span": round(max(all_r_hi) - min(all_r_lo), 3) if all_r_hi else 0.0,
        "specular_span": round(max(diel_specs) - min(diel_specs), 3) if diel_specs else 0.0,
    })

    # 14. v3.0.0 Non-electronic mechanical kinematics KB & multi-axis zero-overlap exploded_view_engine
    mech_path = SKILL_DIR / "assets" / "mechanical_mechanisms_kb.json"
    mech_doc = json.loads(mech_path.read_text(encoding="utf-8")) if mech_path.is_file() else {}
    fams = mech_doc.get("mechanism_families") or {}
    p_pen_plan = tmp / "pencil_plan.json"
    p_bot_plan = tmp / "bottle_plan.json"
    r_pp = run_script("3d_scripts/build_mechanical_pencil.py", ["--export-explode-plan", str(p_pen_plan)])
    r_bp = run_script("3d_scripts/build_insulated_bottle.py", ["--export-explode-plan", str(p_bot_plan)])
    r_pe = run_script("3d_scripts/exploded_view_engine.py", ["--plan", str(p_pen_plan), "--intra-gap-mm", "7.0", "--inter-mult", "2.0"])
    r_be = run_script("3d_scripts/exploded_view_engine.py", ["--plan", str(p_bot_plan), "--intra-gap-mm", "12.0", "--inter-mult", "1.9"])
    d_pe = json.loads(r_pe.stdout) if r_pe.stdout.strip() else {}
    d_be = json.loads(r_be.stdout) if r_be.stdout.strip() else {}
    ok_v30 = (
        len(fams) >= 10
        and {"drafting_mechanical_pencil", "insulated_flip_top_bottle", "lotion_dispenser_pump", "manual_conical_burr_coffee_grinder"}.issubset(fams.keys())
        and r_pp.returncode == 0
        and r_bp.returncode == 0
        and r_pe.returncode == 0
        and r_be.returncode == 0
        and d_pe.get("ok") is True
        and d_pe.get("summary", {}).get("part_count") == 17
        and d_pe.get("summary", {}).get("overlap_count") == 0
        and d_be.get("ok") is True
        and d_be.get("summary", {}).get("part_count") == 16
        and d_be.get("summary", {}).get("overlap_count") == 0
    )
    cases.append({
        "test": "v30_mechanical_kinematics_kb_and_exploded_view_engine",
        "passed": ok_v30,
        "families": len(fams),
        "pencil_summary": d_pe.get("summary"),
        "bottle_summary": d_be.get("summary"),
    })

    # 15. v3.1.0 3-Layer Patent CPC Sourcing, iFixit Red Line, 14 Mechanical Families, Curated Galleries & Ratchet/Compass Exploded Engine
    cpc_doc = json.loads((SKILL_DIR / "assets" / "patent_cpc_recipes.json").read_text(encoding="utf-8"))
    p_pl = run_script("patent_query_builder.py", ["list"])
    p_pq = run_script("patent_query_builder.py", ["query", "ratchet", "--limit", "2"])
    p_pc = run_script("patent_query_builder.py", ["query", "圆规", "--limit", "2"])
    p_ifx = run_script("patent_query_builder.py", ["check-compliance", "https://www.ifixit.com/Teardown/Sample"])
    r_pl = json.loads(p_pl.stdout) if p_pl.stdout.strip() else {}
    r_pq = json.loads(p_pq.stdout) if p_pq.stdout.strip() else {}
    r_pc = json.loads(p_pc.stdout) if p_pc.stdout.strip() else {}
    r_ifx = json.loads(p_ifx.stdout) if p_ifx.stdout.strip() else {}

    g_idx = json.loads((SKILL_DIR / "assets" / "reference_gallery" / "gallery_index.json").read_text(encoding="utf-8"))
    g_imgs = g_idx.get("images") or []
    g_mech = [it for it in g_imgs if "08_mechanical_internals" in it.get("path", "")]
    g_aes = [it for it in g_imgs if "09_industrial_design_aesthetics" in it.get("path", "")]
    bad_lic = [it["id"] for it in g_mech + g_aes if ("ifixit" in it.get("source_url", "").lower() or "nc" in it.get("license", "").lower() or "nd" in it.get("license", "").lower())]

    p_rat_plan = tmp / "ratchet_plan.json"
    p_cmp_plan = tmp / "compass_plan.json"
    r_rp = run_script("3d_scripts/build_ratchet_wrench.py", ["--export-explode-plan", str(p_rat_plan)])
    r_cp = run_script("3d_scripts/build_drawing_compass.py", ["--export-explode-plan", str(p_cmp_plan)])
    r_re = run_script("3d_scripts/exploded_view_engine.py", ["--plan", str(p_rat_plan), "--intra-gap-mm", "7.5", "--inter-mult", "1.65"])
    r_ce = run_script("3d_scripts/exploded_view_engine.py", ["--plan", str(p_cmp_plan), "--intra-gap-mm", "8.0", "--inter-mult", "1.65"])
    d_re = json.loads(r_re.stdout) if r_re.stdout.strip() else {}
    d_ce = json.loads(r_ce.stdout) if r_ce.stdout.strip() else {}

    ok_v31 = (
        len(cpc_doc.get("recipes") or []) >= 16
        and p_pl.returncode == 0
        and r_pl.get("recipe_count", 0) >= 16
        and p_pq.returncode == 0
        and (r_pq.get("matches") or [{}])[0].get("id") == "reversible_ratchet_wrench"
        and (r_pq.get("matches") or [{}])[0].get("primary_cpc") == "B25B13/46"
        and p_pc.returncode == 0
        and (r_pc.get("matches") or [{}])[0].get("id") == "geared_head_drawing_compass"
        and p_ifx.returncode == 2
        and r_ifx.get("verdict") == "BLOCKED_RED_LINE"
        and len(fams) >= 14
        and {"reversible_ratchet_wrench", "geared_head_drawing_compass", "pin_tumbler_cylinder_lock", "rotary_dial_mechanical_timer_and_watch_escapement"}.issubset(fams.keys())
        and len(g_mech) >= 7
        and len(g_aes) >= 6
        and not bad_lic
        and r_rp.returncode == 0
        and r_cp.returncode == 0
        and d_re.get("ok") is True
        and d_re.get("summary", {}).get("part_count") == 14
        and d_re.get("summary", {}).get("overlap_count") == 0
        and d_ce.get("ok") is True
        and d_ce.get("summary", {}).get("part_count") == 14
        and d_ce.get("summary", {}).get("overlap_count") == 0
    )
    cases.append({
        "test": "v31_patent_cpc_sourcing_14_mechanisms_galleries_and_ratchet_compass",
        "passed": ok_v31,
        "cpc_recipes": len(cpc_doc.get("recipes") or []),
        "mechanism_families": len(fams),
        "new_gallery_images": len(g_mech) + len(g_aes),
        "ratchet_summary": d_re.get("summary"),
        "compass_summary": d_ce.get("summary"),
    })

    # 16. v3.2.0 Japanese Industrial Design Books, Kurokawa 8 Aesthetics, 10_japanese_design_craft & Shimizu Bunkaizu Demos
    jp_doc = json.loads((SKILL_DIR / "assets" / "japanese_design_grammar.json").read_text(encoding="utf-8"))
    g_jp = [it for it in g_imgs if "10_japanese_design_craft" in it.get("path", "")]
    bad_jp_lic = [it["id"] for it in g_jp if ("ifixit" in it.get("source_url", "").lower() or "nc" in it.get("license", "").lower() or "nd" in it.get("license", "").lower())]
    p_ket_plan = tmp / "jp_kettle_plan.json"
    p_dif_plan = tmp / "jp_diffuser_plan.json"
    r_kp = run_script("3d_scripts/build_jp_pour_over_kettle.py", ["--export-explode-plan", str(p_ket_plan)])
    r_dp = run_script("3d_scripts/build_jp_aroma_diffuser_lamp.py", ["--export-explode-plan", str(p_dif_plan)])
    r_ke = run_script("3d_scripts/exploded_view_engine.py", ["--plan", str(p_ket_plan), "--intra-gap-mm", "12.0", "--inter-mult", "1.45"])
    r_de = run_script("3d_scripts/exploded_view_engine.py", ["--plan", str(p_dif_plan), "--intra-gap-mm", "10.5", "--inter-mult", "1.45"])
    d_ke = json.loads(r_ke.stdout) if r_ke.stdout.strip() else {}
    d_de = json.loads(r_de.stdout) if r_de.stdout.strip() else {}
    ok_v32 = (
        len(jp_doc.get("canonical_books") or []) >= 7
        and len(jp_doc.get("kurokawa_8_aesthetics_3d_map") or {}) == 8
        and len(jp_doc.get("japanese_cmf_palettes") or {}) >= 4
        and len(g_jp) >= 8
        and not bad_jp_lic
        and r_kp.returncode == 0
        and r_dp.returncode == 0
        and d_ke.get("ok") is True
        and d_ke.get("summary", {}).get("part_count") == 14
        and d_ke.get("summary", {}).get("overlap_count") == 0
        and d_de.get("ok") is True
        and d_de.get("summary", {}).get("part_count") == 14
        and d_de.get("summary", {}).get("overlap_count") == 0
    )
    cases.append({
        "test": "v32_japanese_design_books_grammar_gallery_and_bunkaizu_demos",
        "passed": ok_v32,
        "japanese_books": len(jp_doc.get("canonical_books") or []),
        "jp_gallery_images": len(g_jp),
        "kettle_summary": d_ke.get("summary"),
        "diffuser_summary": d_de.get("summary"),
    })

    # 17. v3.3.0 DFM Engineering Rules, NASA/VDI 3400 Ergonomics, Parker O-Ring, EMC/Thermal & Code-CAD Emitter
    dfm_doc = json.loads((SKILL_DIR / "assets" / "dfm_engineering_rules.json").read_text(encoding="utf-8"))
    ergo_doc = json.loads((SKILL_DIR / "assets" / "ergonomics_and_vdi_textures.json").read_text(encoding="utf-8"))
    p_rib_ok = run_script("dfm_audit.py", ["im-rib", "--wall", "2.0", "--rib-t", "1.1", "--rib-h", "5.0", "--spacing", "5.0", "--fillet", "0.7", "--draft-deg", "0.8"])
    p_rib_bad = run_script("dfm_audit.py", ["im-rib", "--wall", "2.0", "--rib-t", "1.7", "--rib-h", "5.0"])
    p_snap_bad = run_script("dfm_audit.py", ["snap-fit", "--resin", "ABS", "--length", "12.0", "--root-h", "1.8", "--width", "4.0", "--undercut", "1.5", "--taper", "uniform"])
    p_snap_ok = run_script("dfm_audit.py", ["snap-fit", "--resin", "ABS", "--length", "12.0", "--root-h", "1.8", "--width", "4.0", "--undercut", "1.5", "--taper", "linear_thickness"])
    p_or_ok = run_script("dfm_audit.py", ["oring-gland", "--cs", "2.0", "--groove-depth", "1.55", "--groove-width", "2.65"])
    p_or_bad = run_script("dfm_audit.py", ["oring-gland", "--cs", "2.0", "--groove-depth", "1.55", "--groove-width", "2.10"])
    p_sm_bad = run_script("dfm_audit.py", ["sheet-metal", "--alloy", "AL_6061_T6", "--thickness", "2.0", "--bend-radius", "2.0", "--angle-deg", "90"])
    p_sm_ok = run_script("dfm_audit.py", ["sheet-metal", "--alloy", "AL_5052_H32", "--thickness", "2.0", "--bend-radius", "2.0", "--angle-deg", "90", "--leg1", "30", "--leg2", "40", "--hole-to-bend", "8", "--flange", "10", "--pem", "S_M3", "--pem-edge", "5.0"])
    p_et_bad = run_script("dfm_audit.py", ["emc-thermal", "--freq-ghz", "2.4", "--slot-mm", "12.0"])
    p_et_ok = run_script("dfm_audit.py", ["emc-thermal", "--freq-ghz", "2.4", "--slot-mm", "3.0", "--grille-hole-mm", "2.0", "--grille-pitch-mm", "2.8", "--grille-pattern", "60deg", "--via-count", "9", "--via-drill-mm", "0.3", "--pcb-t-mm", "1.6"])
    p_vdi = run_script("dfm_audit.py", ["vdi-lookup", "--grade", "VDI27"])
    p_cad_b = run_script("dfm_audit.py", ["emit-cad", "--format", "build123d", "--pcb-w", "80", "--pcb-d", "50", "--pcb-h", "26", "--out", str(tmp / "enc.py")])
    p_cad_k = run_script("dfm_audit.py", ["emit-cad", "--format", "kibot", "--out", str(tmp / "kibot.yaml")])
    d_or_ok = json.loads(p_or_ok.stdout) if p_or_ok.stdout.strip() else {}
    d_sm_ok = json.loads(p_sm_ok.stdout) if p_sm_ok.stdout.strip() else {}
    d_et_ok = json.loads(p_et_ok.stdout) if p_et_ok.stdout.strip() else {}
    d_vdi = json.loads(p_vdi.stdout) if p_vdi.stdout.strip() else {}
    d_cad_b = json.loads(p_cad_b.stdout) if p_cad_b.stdout.strip() else {}
    d_cad_k = json.loads(p_cad_k.stdout) if p_cad_k.stdout.strip() else {}
    ok_v33 = (
        len((dfm_doc.get("injection_molding") or {}).get("resins") or {}) >= 8
        and len((dfm_doc.get("injection_molding") or {}).get("heat_set_inserts") or {}) >= 6
        and len((dfm_doc.get("sheet_metal") or {}).get("alloys") or {}) >= 4
        and len((dfm_doc.get("oring_static_glands") or {}).get("sizes") or []) >= 6
        and len(ergo_doc.get("vdi_3400_grades") or {}) == 12
        and len(ergo_doc.get("mold_tech_grades") or {}) >= 8
        and p_rib_ok.returncode == 0
        and p_rib_bad.returncode == 1
        and p_snap_bad.returncode == 1
        and p_snap_ok.returncode == 0
        and p_or_ok.returncode == 0
        and 22.0 <= d_or_ok.get("metrics", {}).get("squeeze_pct", 0) <= 23.0
        and 75.0 <= d_or_ok.get("metrics", {}).get("fill_pct", 0) <= 78.0
        and p_or_bad.returncode == 1
        and p_sm_bad.returncode == 1
        and p_sm_ok.returncode == 0
        and d_sm_ok.get("metrics", {}).get("bd_mm", 0) > 3.0
        and p_et_bad.returncode == 1
        and p_et_ok.returncode == 0
        and d_et_ok.get("metrics", {}).get("max_slot_lambda20_mm") == 6.25
        and d_et_ok.get("metrics", {}).get("grille_oar_pct", 0) > 40.0
        and 19.0 <= d_et_ok.get("metrics", {}).get("thermal_via_r_array_c_w", 0) <= 22.0
        and p_vdi.returncode == 0
        and d_vdi.get("ra_um") == 2.24
        and d_vdi.get("blender_roughness") == [0.58, 0.65]
        and p_cad_b.returncode == 0
        and "export_step" in d_cad_b.get("code", "")
        and "extrude" in d_cad_b.get("code", "")
        and (tmp / "enc.py").is_file()
        and p_cad_k.returncode == 0
        and "kibot:" in d_cad_k.get("code", "")
        and (tmp / "kibot.yaml").is_file()
    )
    cases.append({
        "test": "v33_dfm_audit_ergonomics_vdi_oring_emc_and_code_cad",
        "passed": ok_v33,
        "oring_ok": d_or_ok.get("metrics"),
        "emc_ok": d_et_ok.get("metrics"),
        "vdi27": d_vdi.get("ra_um"),
    })

    # v3.4.0 Precision Detail Kit (ISO 60° threads + Torx) & 8 AgX-calibrated CMF systems
    p_pdk = run_script("3d_scripts/precision_detail_kit.py", ["--self-test"])
    d_pdk = json.loads(p_pdk.stdout) if p_pdk.returncode == 0 and p_pdk.stdout.strip() else {}
    m3 = (d_pdk.get("threads") or {}).get("M3") or {}
    cmf_v34_path = SKILL_DIR / "assets" / "cmf_design_systems_v34.json"
    cmf_v34 = json.loads(cmf_v34_path.read_text(encoding="utf-8")) if cmf_v34_path.is_file() else {}
    palettes = cmf_v34.get("palettes") or {}
    agx_ok = True
    req_tiers = ("dominant_60pct", "secondary_25pct", "hardware_12pct", "accent_3pct")
    if len(palettes) != 8:
        agx_ok = False
    for pname, pdata in palettes.items():
        tiers = pdata.get("tiers") or {}
        if not all(t in tiers for t in req_tiers):
            agx_ok = False
            break
        for tname, tinfo in tiers.items():
            rgb = tinfo.get("linear_rgb") or [0.0, 0.0, 0.0]
            met = float(tinfo.get("metallic", 0.0))
            mx = max(rgb)
            if met >= 0.80 and mx < 0.032:
                agx_ok = False
            elif met < 0.80 and mx < 0.020:
                agx_ok = False
            if tname == "dominant_60pct" and met < 0.50 and mx > 0.68:
                agx_ok = False
    m3_json = (cmf_v34.get("iso_metric_threads_mm") or {}).get("M3") or {}
    ec_idx = json.loads((SKILL_DIR / "assets" / "experience_cards" / "index.json").read_text(encoding="utf-8"))
    ec_files = {c.get("file") for c in ec_idx.get("cards", [])}
    v34_cards = (
        "precision-threads-fasteners-and-microdetails.md",
        "sculpted-sharp-forms-and-cmf-cohesion.md",
    )
    cards_ok = (
        len(ec_idx.get("cards", [])) >= 23
        and all(f in ec_files and (SKILL_DIR / "assets" / "experience_cards" / f).is_file() for f in v34_cards)
    )
    cases.append({
        "test": "v34_precision_detail_kit_and_cmf_systems",
        "passed": (
            p_pdk.returncode == 0
            and d_pdk.get("ok") is True
            and m3.get("torx") == "T10"
            and abs(float(m3.get("minor_d1_mm", 0.0)) - 2.4587) < 0.002
            and m3.get("ext_crest_flat_mm") == 0.0625
            and m3.get("int_crest_flat_mm") == 0.125
            and cmf_v34.get("schema_version") == "3.4.0"
            and agx_ok
            and m3_json.get("d1") == 2.459
            and m3_json.get("din76_dg") == 2.20
            and cards_ok
        ),
        "palettes": len(palettes),
        "cards": len(ec_idx.get("cards", [])),
    })

    # v4.0.0 Master Complex Exploded-View Engine, 3 Studio Styles & 24 Universal Product Architectures
    p_cek = run_script("3d_scripts/complex_exploded_kit.py", ["--self-test"])
    d_cek = json.loads(p_cek.stdout) if p_cek.returncode == 0 and p_cek.stdout.strip() else {}
    p_eb_list = run_script("exploded_blueprint.py", ["list"])
    d_eb_list = json.loads(p_eb_list.stdout) if p_eb_list.returncode == 0 and p_eb_list.stdout.strip() else {}
    p_eb_plan = run_script("exploded_blueprint.py", ["plan", "compact_digital_camera", "--style", "surgical_pure_white"])
    d_eb_plan = json.loads(p_eb_plan.stdout) if p_eb_plan.returncode == 0 and p_eb_plan.stdout.strip() else {}
    audit_sample = tmp / "v40_audit_sample.json"
    audit_sample.write_text(json.dumps({
        "strata_count": 8,
        "part_count": 62,
        "overlap_count": 0,
        "visible_bare_box_count": 0,
        "style": "surgical_pure_white",
        "realism_features": ["interior_ribs", "metal_midframe", "fasteners_and_seals", "pcb_or_gear_train", "fpc_harness_linkages"],
    }), encoding="utf-8")
    p_eb_aud = run_script("exploded_blueprint.py", ["audit", str(audit_sample)])
    d_eb_aud = json.loads(p_eb_aud.stdout) if p_eb_aud.returncode == 0 and p_eb_aud.stdout.strip() else {}
    sys.path.insert(0, str(SKILL_DIR / "scripts" / "3d_scripts"))
    import exploded_view_engine as _eve
    tight = _eve.compute_collision_free_offsets([
        {"id": "core", "group": "g0", "axis": [0, 0, 0], "order": 0, "center_mm": [0, 0, 0], "span_mm": 10},
        {"id": "p1", "group": "g0", "axis": [0, 1, 0], "order": 1, "center_mm": [0, 6, 0], "span_mm": 4},
        {"id": "p2", "group": "g1", "axis": [0, 1, 0], "order": 2, "center_mm": [0, 12, 0], "span_mm": 4},
    ], intra_gap_mm=10.0, inter_group_multiplier=2.1, compression_mode="tight_editorial")
    v40_card = SKILL_DIR / "assets" / "experience_cards" / "master-complex-exploded-views.md"
    cases.append({
        "test": "v40_master_exploded_engine_and_24_architectures",
        "passed": (
            p_cek.returncode == 0
            and d_cek.get("ok") is True
            and d_eb_list.get("total_archetypes") == 24
            and set(d_eb_list.get("master_styles") or []) == {"surgical_pure_white", "warm_editorial_gradient", "white_ghost_radial"}
            and d_eb_plan.get("compression_mode") == "tight_editorial"
            and d_eb_aud.get("ok") is True
            and tight["ok"] is True
            and tight["summary"]["compression_mode"] == "tight_editorial"
            and tight["summary"]["intra_gap_mm"] <= 6.0
            and v40_card.is_file()
        ),
        "archetypes": d_eb_list.get("total_archetypes"),
        "tight_gap_mm": tight["summary"]["intra_gap_mm"],
    })

    # v4.1.0 Photoreal KeyShot Pin-Lighting & 4-Layer Surface Imperfections Kit
    p_plk = run_script("3d_scripts/photoreal_lookdev_kit.py", ["--self-test"])
    d_plk = json.loads(p_plk.stdout) if p_plk.returncode == 0 and p_plk.stdout.strip() else {}
    v41_card = SKILL_DIR / "assets" / "experience_cards" / "photoreal-imperfections-and-keyshot-lighting.md"
    cases.append({
        "test": "v41_photoreal_lookdev_and_imperfections",
        "passed": (
            p_plk.returncode == 0
            and d_plk.get("ok") is True
            and set(d_plk.get("presets") or []) == {"surgical_pure_white", "warm_editorial_gradient", "white_ghost_radial"}
            and v41_card.is_file()
        ),
        "presets": d_plk.get("presets"),
    })

    # v4.2.0 Class-A Real-Product Surfacing Kit & Grounded Studio Shadows
    p_cask = run_script("3d_scripts/class_a_surfacing_kit.py", ["--self-test"])
    d_cask = json.loads(p_cask.stdout) if p_cask.returncode == 0 and p_cask.stdout.strip() else {}
    plk_src = (SKILL_DIR / "scripts" / "3d_scripts" / "photoreal_lookdev_kit.py").read_text(encoding="utf-8")
    cases.append({
        "test": "v42_class_a_surfacing_kit_and_grounded_shadows",
        "passed": (
            p_cask.returncode == 0
            and d_cask.get("ok") is True
            and "def make_automotive_windshield_glass" in plk_src
            and "Is Diffuse Ray" in plk_src
            and "Backfacing" in plk_src
        ),
        "camera_outline_pts": d_cask.get("camera_outline_pts"),
        "disjoint_filter_skipped": d_cask.get("disjoint_filter_skipped"),
    })

    # v5.0.0 Industrial-Grade OEM Disassembly Kit & 7 Realism Layers
    p_ick = run_script("3d_scripts/industrial_cad_kit.py", ["--self-test"])
    d_ick = json.loads(p_ick.stdout) if p_ick.returncode == 0 and p_ick.stdout.strip() else {}
    v50_ref = SKILL_DIR / "references" / "industrial-grade-disassembly-standards.md"
    v50_card = SKILL_DIR / "assets" / "experience_cards" / "industrial-grade-exploded-cad.md"
    cases.append({
        "test": "v50_industrial_cad_kit_and_7_realism_layers",
        "passed": (
            p_ick.returncode == 0
            and d_ick.get("ok") is True
            and (d_ick.get("spec") or {}).get("brake_cooling_vanes") == 20
            and v50_ref.is_file()
            and v50_card.is_file()
        ),
        "spec": d_ick.get("spec"),
    })

    # v5.1.0 Mandatory Assemble-First (t=0) Containment Gate & Kinematic Explosion
    p_eve = run_script("3d_scripts/exploded_view_engine.py", ["--self-test"])
    d_eve = json.loads(p_eve.stdout) if p_eve.returncode == 0 and p_eve.stdout.strip() else {}
    v51_card = SKILL_DIR / "assets" / "experience_cards" / "assemble-first-t0-to-exploded.md"
    flagship_scripts = [
        SKILL_DIR / "scripts" / "3d_scripts" / "build_pro_drill_exploded_v40.py",
        SKILL_DIR / "scripts" / "3d_scripts" / "build_compact_camera_exploded_v40.py",
        SKILL_DIR / "scripts" / "3d_scripts" / "build_ev_chassis_ghost_exploded_v40.py",
    ]
    flagships_use_t0 = all(
        ("verify_assembled_t0_containment" in s.read_text(encoding="utf-8") and "set_explosion_factor" in s.read_text(encoding="utf-8"))
        for s in flagship_scripts
    )
    cases.append({
        "test": "v51_assemble_first_containment_gate",
        "passed": (
            p_eve.returncode == 0
            and d_eve.get("ok") is True
            and {"enclosure_overflow", "mating_footprint_mismatch"}.issubset(set(d_eve.get("broken_drill_caught_types") or []))
            and d_eve.get("flared_shoe_drill_ok") is True
            and v51_card.is_file()
            and flagships_use_t0
        ),
        "broken_drill_caught_types": d_eve.get("broken_drill_caught_types"),
        "flagships_use_t0": flagships_use_t0,
    })

    return cases


def test_live_network_pipelines(artifacts_dir: Path) -> List[Dict[str, Any]]:
    cases = []

    # 1. Live PartReel fetch + cache
    pr_cache = artifacts_dir / "partreel_cache"
    p_pr = run_script("search_parts.py", ["--cache-dir", str(pr_cache), "get", "usb_c_16p"])
    r_pr = json.loads(p_pr.stdout) if p_pr.returncode == 0 else {}
    cases.append({"test": "live_partreel_usb_c_16p", "passed": p_pr.returncode == 0 and r_pr.get("summary", {}).get("has_step_3d") is True})

    # 2. Live KiCad GitLab STEP search & verified single-file download
    kg_cache = artifacts_dir / "kicad_gitlab"
    p_kgs = run_script("model_sources/kicad_gitlab.py", ["search", "TO-220-3", "--limit", "5"])
    r_kgs = json.loads(p_kgs.stdout) if p_kgs.returncode == 0 else {}
    p_kgd = run_script(
        "model_sources/kicad_gitlab.py",
        ["download", "--lib", "Package_TO_SOT_THT.3dshapes", "--file", "TO-220-3_Vertical.step", "--cache-dir", str(kg_cache)],
    )
    r_kgd = json.loads(p_kgd.stdout) if p_kgd.returncode == 0 else {}
    cases.append(
        {
            "test": "live_kicad_gitlab_step_download_verified",
            "passed": p_kgd.returncode == 0 and r_kgd.get("verification", {}).get("valid") is True and len(r_kgs.get("candidates") or []) > 0,
            "path": r_kgd.get("path"),
            "size": r_kgd.get("verification", {}).get("size"),
        }
    )

    # 3. Live CC0 PBR material download & map extraction (ambientCG v3 first, real Poly Haven CC0 fallback on CI datacenter IPs)
    pbr_cache = artifacts_dir / "pbr_materials"
    p_pbr = run_script("fetch_pbr_material.py", ["--source", "auto", "--cache-dir", str(pbr_cache), "download", "metal", "--resolution", "1K-JPG"])
    r_pbr = json.loads(p_pbr.stdout) if p_pbr.returncode == 0 else {}
    maps = r_pbr.get("maps") or {}
    cases.append(
        {
            "test": "live_cc0_pbr_download_extracted",
            "passed": p_pbr.returncode == 0 and r_pbr.get("ok") is True and "color" in maps and ("roughness" in maps or "normal_gl" in maps),
            "source": r_pbr.get("source"),
            "asset_id": r_pbr.get("asset_id"),
            "maps_keys": sorted(maps.keys()),
        }
    )

    # 4. Live sourcing_hub.py Candidate Matrix (bounded timeout)
    p_hub = run_script("sourcing_hub.py", ["TO-220-3", "--package", "TO-220-3", "--cache-dir", str(artifacts_dir / "hub_cache")])
    r_hub = json.loads(p_hub.stdout) if p_hub.returncode == 0 else {}
    cases.append(
        {
            "test": "live_sourcing_hub_candidate_matrix",
            "passed": p_hub.returncode == 0 and r_hub.get("total_candidates", 0) > 0,
            "total_candidates": r_hub.get("total_candidates"),
        }
    )

    # 5. Live Poly Haven CC0 studio HDRI download & EXR/HDR magic verification (v1.5.0)
    hdri_cache = artifacts_dir / "hdris"
    p_hdri = run_script("fetch_pbr_material.py", ["--source", "polyhaven", "--type", "hdri", "--cache-dir", str(hdri_cache), "download", "studio_small_09", "--resolution", "1k"])
    r_hdri = json.loads(p_hdri.stdout) if p_hdri.returncode == 0 and p_hdri.stdout.strip() else {}
    hdri_file = Path(r_hdri["path"]) if r_hdri.get("path") else None
    cases.append(
        {
            "test": "live_polyhaven_cc0_studio_hdri_download",
            "passed": p_hdri.returncode == 0
            and r_hdri.get("ok") is True
            and r_hdri.get("license") == "CC0-1.0"
            and hdri_file is not None
            and hdri_file.is_file()
            and hdri_file.stat().st_size > 100_000,
            "asset_id": r_hdri.get("asset_id"),
            "size_bytes": r_hdri.get("size_bytes"),
        }
    )

    return cases


def main() -> int:
    TESTS_OUT.mkdir(parents=True, exist_ok=True)
    all_cases: List[Dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="skill_v11_test_") as td:
        tmp = Path(td)
        all_cases.extend(test_verify_gate(tmp))
        all_cases.extend(test_normalize_and_stackup(tmp))
        all_cases.extend(test_textures_and_bridges(tmp))

    all_cases.extend(test_live_network_pipelines(TESTS_OUT))

    passed = sum(1 for c in all_cases if c["passed"])
    failed = len(all_cases) - passed
    summary = {"total": len(all_cases), "passed": passed, "failed": failed, "all_passed": failed == 0, "cases": all_cases}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
