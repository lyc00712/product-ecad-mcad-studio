#!/usr/bin/env python3
"""Functional, edge-case, and live-API verification suite for product-ecad-mcad-studio."""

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


def run_script(script_rel: str, args: List[str], check_env: Dict[str, str] | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if check_env:
        env.update(check_env)
    cmd = [sys.executable, "-B", str(SCRIPTS_DIR / script_rel), *args]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=45, env=env)


def test_normalize_part(tmp: Path) -> List[Dict[str, Any]]:
    cases = []

    # 1. Provenance interception: missing URLs/datasheet_page must downgrade to 'unverified' & fail --strict
    p_unverified = tmp / "unverified.json"
    p_unverified.write_text(
        json.dumps(
            {
                "part_id": "guessed_igbt",
                "mpn": "FAKE-IGBT-1200",
                "name": "Unverified IGBT",
                "category": "igbt",
                "part_domain": "electronic",
                "bbox_local_mm": {"x": 15.9, "y": 5.0, "z": 21.0},
                "provenance": {"source_type": "datasheet", "source_urls": ["https://example.com/single-blog"]},
            }
        ),
        encoding="utf-8",
    )
    proc = run_script("normalize_part.py", ["--input", str(p_unverified), "--strict"])
    out = json.loads(proc.stdout)
    ok = (
        proc.returncode == 1
        and out["confidence"] == "unverified"
        and out["model_3d"]["proxy_3d"] is True
        and "PROVENANCE_GATE" in out["provenance"]["notes"]
    )
    cases.append({"test": "normalize_provenance_interception", "passed": ok, "rc": proc.returncode, "confidence": out["confidence"]})

    # 2. Unit conversion: meters -> mm + export to meters + datasheet+page provenance passes
    p_meters = tmp / "meters_part.json"
    p_meters.write_text(
        json.dumps(
            {
                "part_id": "ihw20n135r5_to247",
                "mpn": "IHW20N135R5",
                "manufacturer": "Infineon",
                "name": "1350V 20A TrenchStop IGBT",
                "category": "igbt",
                "part_domain": "electronic",
                "package": "TO-247-3",
                "bbox_local_mm": {"x": 0.0159, "y": "5mm", "z": 0.021},
                "provenance": {
                    "source_type": "datasheet",
                    "source_urls": ["https://www.infineon.com/dgdl/Infineon-IHW20N135R5-DataSheet-v02_02-EN.pdf"],
                    "datasheet_url": "https://www.infineon.com/dgdl/Infineon-IHW20N135R5-DataSheet-v02_02-EN.pdf",
                    "datasheet_page": "p.13 (Package Outline PG-TO247-3)",
                },
            }
        ),
        encoding="utf-8",
    )
    proc2 = run_script(
        "normalize_part.py",
        ["--input", str(p_meters), "--input-unit", "m", "--export-unit", "m", "--strict"],
    )
    out2 = json.loads(proc2.stdout)
    b = out2["bbox_local_mm"]
    eb = out2["_export_bbox"]
    ok2 = (
        proc2.returncode == 0
        and out2["confidence"] == "high"
        and abs(b["x"] - 15.9) < 1e-4
        and abs(b["y"] - 5.0) < 1e-4
        and abs(b["z"] - 21.0) < 1e-4
        and abs(eb["x"] - 0.0159) < 1e-6
        and abs(eb["z"] - 0.021) < 1e-6
    )
    cases.append({"test": "normalize_unit_conversion_and_datasheet_gate", "passed": ok2, "bbox_mm": b, "export_m": eb})

    # 3. Two independent sources pass gate
    proc3 = run_script(
        "normalize_part.py",
        [
            "--part-id", "gbu2510_bridge",
            "--mpn", "GBU2510",
            "--name", "25A 1000V Bridge Rectifier",
            "--category", "bridge_rectifier",
            "--domain", "electronic",
            "--bbox", "0.866in,4.2mm,18.6mm",
            "--source-type", "manual_verified",
            "--source-url", "https://www.vishay.com/docs/88656/gbu25.pdf",
            "--source-url", "https://www.digikey.com/en/products/detail/vishay/GBU2510",
            "--strict",
        ],
    )
    out3 = json.loads(proc3.stdout)
    ok3 = (
        proc3.returncode == 0
        and out3["confidence"] == "high"
        and out3["provenance"]["independent_source_count"] == 2
        and abs(out3["bbox_local_mm"]["x"] - 21.9964) < 0.05
    )
    cases.append({"test": "normalize_two_independent_sources_and_inch", "passed": ok3, "bbox_mm": out3["bbox_local_mm"]})

    return cases


def test_stackup_check(tmp: Path) -> List[Dict[str, Any]]:
    cases = []

    # 1. Intentional 3D collision MUST report error and exit 1
    bad_overlap = tmp / "overlap.json"
    bad_overlap.write_text(
        json.dumps(
            {
                "pcb": {"name": "MainPCB", "center_mm": [0, 0, 10.0], "size_mm": [100, 100, 1.6]},
                "components": [
                    {"name": "C1", "mount_surface": "pcb", "pcb_name": "MainPCB", "side": "top", "pos_mm": [0, 0, 10.8], "bbox_mm": [20, 20, 15]},
                    {"name": "C2", "mount_surface": "pcb", "pcb_name": "MainPCB", "side": "top", "pos_mm": [5, 0, 10.8], "bbox_mm": [20, 20, 15]},
                ],
            }
        ),
        encoding="utf-8",
    )
    p1 = run_script("stackup_check.py", [str(bad_overlap)])
    r1 = json.loads(p1.stdout)
    ok1 = p1.returncode == 1 and r1["passed"] is False and any(e["type"] == "interference" for e in r1["errors"])
    cases.append({"test": "stackup_detects_overlap", "passed": ok1, "errors": [e["type"] for e in r1["errors"]]})

    # 2. Clean top & bottom KiCad-mapped components MUST pass with Y-flip verified & zero false positives
    kicad_ok = tmp / "kicad_ok.json"
    kicad_ok.write_text(
        json.dumps(
            {
                "pcb": {"name": "MainPCB", "center_mm": [0, 0, 10.0], "size_mm": [120, 100, 1.6]},
                "components": [
                    {
                        "name": "U_Top",
                        "pcb_name": "MainPCB",
                        "kicad_pos_mm": [10.0, 25.0],
                        "side": "top",
                        "bbox_mm": [14.0, 10.0, 4.0],
                        "voltage_domain": "LV_5V",
                    },
                    {
                        "name": "R_Bottom",
                        "pcb_name": "MainPCB",
                        "kicad_pos_mm": [10.0, -25.0],
                        "side": "bottom",
                        "bbox_mm": [8.0, 6.0, 2.0],
                        "voltage_domain": "LV_5V",
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    p2 = run_script("stackup_check.py", [str(kicad_ok)])
    r2 = json.loads(p2.stdout)
    res_by_name = {c["name"]: c for c in r2["resolved_components"]}
    u_top = res_by_name["U_Top"]
    r_bot = res_by_name["R_Bottom"]
    ok2 = (
        p2.returncode == 0
        and r2["passed"] is True
        and r2["summary"]["error_count"] == 0
        and abs(u_top["center_3d_mm"][1] - (-25.0)) < 1e-4   # KiCad Y=+25 -> 3D Y=-25
        and abs(u_top["min_mm"][2] - 10.8) < 1e-4             # Top sits flush on pcb_z_top=10.8
        and abs(r_bot["center_3d_mm"][1] - 25.0) < 1e-4       # KiCad Y=-25 -> 3D Y=+25
        and abs(r_bot["max_mm"][2] - 9.2) < 1e-4              # Bottom sits flush against pcb_z_bot=9.2
        and abs(r_bot["rot_3d_deg"][0] - 180.0) < 1e-4        # Bottom flipped 180 deg around X
    )
    cases.append({"test": "stackup_kicad_y_flip_and_top_bottom_seating", "passed": ok2, "u_top": u_top, "r_bot": r_bot})

    # 3. Floating part, HV-LV violation, and thermal keep-out violation MUST all be caught
    bad_rules = tmp / "bad_rules.json"
    bad_rules.write_text(
        json.dumps(
            {
                "pcb": {"name": "MainPCB", "center_mm": [0, 0, 10.0], "size_mm": [120, 100, 1.6]},
                "components": [
                    {"name": "HS", "role": "heatsink", "mount_surface": "pcb", "side": "top", "pos_mm": [0, 0, 10.8], "bbox_mm": [40, 20, 20], "voltage_domain": "HV_SWITCH", "heat_source": True},
                    {"name": "EC_Close", "mount_surface": "pcb", "side": "top", "pos_mm": [25, 0, 13.0], "bbox_mm": [6, 6, 12], "voltage_domain": "LV_5V", "heat_sensitive": True},
                ],
            }
        ),
        encoding="utf-8",
    )
    p3 = run_script("stackup_check.py", [str(bad_rules)])
    r3 = json.loads(p3.stdout)
    err_types = {e["type"] for e in r3["errors"]}
    ok3 = (
        p3.returncode == 1
        and {"pcb_floating", "hv_lv_clearance", "thermal_keepout"}.issubset(err_types)
    )
    cases.append({"test": "stackup_catches_floating_hv_and_thermal", "passed": ok3, "error_types": sorted(err_types)})

    # 4. Real induction cooker manifest exported from build_induction_cooker.py MUST pass with 0 errors!
    ic_layout = tmp / "induction_cooker_layout.json"
    p_exp = run_script("3d_scripts/build_induction_cooker.py", ["--export-layout-json", str(ic_layout)])
    p4 = run_script("stackup_check.py", [str(ic_layout)])
    r4 = json.loads(p4.stdout)
    ok4 = p_exp.returncode == 0 and p4.returncode == 0 and r4["passed"] is True and r4["summary"]["error_count"] == 0
    cases.append(
        {
            "test": "stackup_induction_cooker_full_assembly_clean",
            "passed": ok4,
            "summary": r4["summary"],
            "errors": r4["errors"],
            "warnings": r4["warnings"],
        }
    )

    return cases


def test_circuit_kb_kicad(tmp: Path) -> List[Dict[str, Any]]:
    cases = []

    # 1. CircuitAgent graceful degradation when circuit-agent-client is not installed
    p_ca = run_script("circuit_bridge.py", ["synthesize", "--prompt", "2100W induction cooker"])
    r_ca = json.loads(p_ca.stdout)
    ok_ca = (p_ca.returncode == 2 and "pip install circuit-agent-client" in r_ca.get("install_hint", "")) or (p_ca.returncode == 0)
    cases.append({"test": "circuit_bridge_graceful_degradation", "passed": ok_ca, "rc": p_ca.returncode, "status": r_ca.get("status")})

    # 2. Netlist validation: valid reference netlist passes; dangling pin + missing GND fails
    valid_nl = tmp / "valid_netlist.json"
    valid_nl.write_text(
        json.dumps(
            {
                "schema_version": "1.0.0",
                "project_name": "Induction_Cooker_Ref",
                "design_level": "B_engineering",
                "source": {
                    "generator": "reference_design_confirmed",
                    "reference_urls": ["https://www.infineon.com/induction-ref"],
                    "unmatched": ["custom_wifi_module"],
                    "not_requested": ["ble_beacon"],
                    "human_confirmed": True,
                },
                "power_domains": [
                    {"name": "HV_DC", "voltage_v": 310, "domain_type": "HV_DC_bus", "min_clearance_mm": 4.0, "min_creepage_mm": 6.4},
                    {"name": "LV_5V", "voltage_v": 5, "domain_type": "LV_non_isolated"},
                ],
                "components": [
                    {
                        "ref": "U1",
                        "part_id": "ht45f0035a",
                        "mpn": "HT45F0035A",
                        "value": "MCU",
                        "package": "SOP-20",
                        "pins": [
                            {"pin": "1", "name": "VDD", "type": "power_in"},
                            {"pin": "2", "name": "VSS", "type": "gnd"},
                            {"pin": "3", "name": "PPG_OUT", "type": "output"},
                        ],
                    },
                    {
                        "ref": "Q1",
                        "part_id": "ihw20n135r5",
                        "mpn": "IHW20N135R5",
                        "value": "IGBT",
                        "package": "TO-247-3",
                        "pins": [
                            {"pin": "1", "name": "G", "type": "input"},
                            {"pin": "2", "name": "C", "type": "passive"},
                            {"pin": "3", "name": "E", "type": "gnd"},
                        ],
                    },
                ],
                "nets": [
                    {"name": "GND_COM", "net_class": "GND", "is_ground": True, "nodes": [{"ref": "U1", "pin": "2"}, {"ref": "Q1", "pin": "3"}]},
                    {"name": "IGBT_GATE", "net_class": "GATE_DRIVE", "voltage_peak_v": 18, "is_ground": False, "nodes": [{"ref": "U1", "pin": "3"}, {"ref": "Q1", "pin": "1"}]},
                ],
            }
        ),
        encoding="utf-8",
    )
    pv = run_script("circuit_bridge.py", ["validate", str(valid_nl)])
    rv = json.loads(pv.stdout)
    ok_v = pv.returncode == 0 and rv["valid"] is True and rv["unmatched"] == ["custom_wifi_module"] and rv["not_requested"] == ["ble_beacon"]
    cases.append({"test": "circuit_bridge_valid_netlist_and_unmatched_distinction", "passed": ok_v, "warnings": rv["warnings"]})

    bad_nl = tmp / "bad_netlist.json"
    bad_data = json.loads(valid_nl.read_text(encoding="utf-8"))
    bad_data["nets"][1]["nodes"][1]["pin"] = "99"  # nonexistent pin
    bad_data["nets"][0]["is_ground"] = False
    bad_data["nets"][0]["net_class"] = "SIGNAL"   # no ground net
    bad_nl.write_text(json.dumps(bad_data), encoding="utf-8")
    pb = run_script("circuit_bridge.py", ["validate", str(bad_nl)])
    rb = json.loads(pb.stdout)
    ok_b = pb.returncode == 1 and rb["valid"] is False and len(rb["errors"]) >= 2
    cases.append({"test": "circuit_bridge_rejects_bad_pin_and_missing_gnd", "passed": ok_b, "errors": rb["errors"]})

    # 3. kb_store.py CRUD & BOM export
    kb_dir = tmp / "kb"
    part_file = tmp / "norm_part.json"
    run_script(
        "normalize_part.py",
        [
            "--part-id", "ihw20n135r5",
            "--mpn", "IHW20N135R5",
            "--name", "IGBT 1350V",
            "--category", "igbt",
            "--domain", "electronic",
            "--bbox", "15.9,5.0,21.0",
            "--source-type", "datasheet",
            "--datasheet-url", "https://www.infineon.com/ihw20n135r5.pdf",
            "--datasheet-page", "p.13",
            "--output", str(part_file),
        ],
    )
    p_put = run_script("kb_store.py", ["--dir", str(kb_dir), "put", str(part_file)])
    p_search = run_script("kb_store.py", ["--dir", str(kb_dir), "search", "IHW20N135R5", "--domain", "electronic"])
    p_bom = run_script("kb_store.py", ["--dir", str(kb_dir), "export-bom", "--format", "md"])
    ok_kb = (
        p_put.returncode == 0
        and p_search.returncode == 0
        and json.loads(p_search.stdout)["count"] == 1
        and "IHW20N135R5" in p_bom.stdout
        and "proxy_3d" in p_bom.stdout
    )
    cases.append({"test": "kb_store_crud_and_bom", "passed": ok_kb})

    # 4. kicad_export.py probe + proxy fallback
    p_kp = run_script("kicad_export.py", ["probe"])
    p_ks = run_script("kicad_export.py", ["export-step", "--output", str(tmp / "board.step")])
    r_ks = json.loads(p_ks.stdout)
    ok_k = p_kp.returncode == 0 and p_ks.returncode == 0 and r_ks["status"] in ("degraded_proxy_generated", "exported_step")
    cases.append({"test": "kicad_export_probe_and_fallback", "passed": ok_k, "status": r_ks["status"]})

    return cases


def test_live_partreel(cache_dir: Path) -> List[Dict[str, Any]]:
    cases = []
    if cache_dir.exists():
        shutil.rmtree(cache_dir)

    # 1. Live PartReel fetch for usb_c_16p + disk cache verification
    p_get1 = run_script("search_parts.py", ["--cache-dir", str(cache_dir), "get", "usb_c_16p", "--raw"])
    if p_get1.returncode != 0:
        cases.append(
            {
                "test": "partreel_live_get_usb_c_16p",
                "passed": False,
                "network_error": p_get1.stderr.strip(),
            }
        )
        return cases

    r1 = json.loads(p_get1.stdout)
    cache_file = Path(r1["cache_file"])
    ok1 = (
        r1["cache_status"] == "live_fetched_and_cached"
        and cache_file.exists()
        and r1["summary"]["id"] == "usb_c_16p"
        and r1["summary"]["has_step_3d"] is True
        and r1["summary"]["has_glb_3d"] is True
        and r1["summary"]["attribution"] == "PartReel (CC-BY-4.0)"
    )
    cases.append({"test": "partreel_live_get_usb_c_16p", "passed": ok1, "cache_status": r1["cache_status"], "cache_file": str(cache_file)})

    # 2. Second call hits local disk cache cleanly
    p_get2 = run_script("search_parts.py", ["--cache-dir", str(cache_dir), "get", "usb_c_16p"])
    r2 = json.loads(p_get2.stdout)
    ok2 = p_get2.returncode == 0 and r2["cache_status"] == "cache_hit"
    cases.append({"test": "partreel_disk_cache_hit", "passed": ok2, "cache_status": r2["cache_status"]})

    # 3. Live search across catalog index
    p_srch = run_script("search_parts.py", ["--cache-dir", str(cache_dir), "search", "usb_c_16p", "--limit", "5"])
    rs = json.loads(p_srch.stdout)
    ok_s = p_srch.returncode == 0 and rs["catalog_total_parts"] > 1000 and any(x["id"] == "usb_c_16p" for x in rs["results"])
    cases.append({"test": "partreel_live_catalog_search", "passed": ok_s, "catalog_total": rs["catalog_total_parts"], "top_hit": rs["results"][0]["id"] if rs["results"] else None})

    # 4. Normalize live PartReel payload directly through normalize_part.py
    raw_file = cache_dir / "parts" / "usb_c_16p.json"
    p_norm = run_script("normalize_part.py", ["--input", str(raw_file), "--source-format", "partreel", "--bbox", "8.94,7.3,3.26", "--strict"])
    rn = json.loads(p_norm.stdout)
    ok_n = (
        p_norm.returncode == 0
        and rn["confidence"] == "verified"
        and rn["model_3d"]["proxy_3d"] is False
        and rn["model_3d"]["attribution"] == "PartReel (CC-BY-4.0)"
    )
    cases.append({"test": "partreel_to_normalize_pipeline", "passed": ok_n, "confidence": rn["confidence"], "proxy_3d": rn["model_3d"]["proxy_3d"]})

    # 5. Real error on nonexistent part ID (must NOT fabricate!)
    p_404 = run_script("search_parts.py", ["--cache-dir", str(cache_dir), "get", "nonexistent_fake_part_999999"])
    ok_404 = p_404.returncode == 1 and "error" in p_404.stderr.lower()
    cases.append({"test": "partreel_no_fabrication_on_404", "passed": ok_404, "rc": p_404.returncode})

    return cases


def main() -> int:
    TESTS_OUT.mkdir(parents=True, exist_ok=True)
    all_cases: List[Dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="skill_test_") as td:
        tmp = Path(td)
        all_cases.extend(test_normalize_part(tmp))
        all_cases.extend(test_stackup_check(tmp))
        all_cases.extend(test_circuit_kb_kicad(tmp))

    all_cases.extend(test_live_partreel(TESTS_OUT / "partreel_cache"))

    passed = sum(1 for c in all_cases if c["passed"])
    failed = len(all_cases) - passed
    summary = {
        "total": len(all_cases),
        "passed": passed,
        "failed": failed,
        "all_passed": failed == 0,
        "cases": all_cases,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
