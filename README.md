<div align="center">

# Product ECAD-MCAD Studio

**An Open-Standard, Cross-Agent Skill for End-to-End Industrial Product Design (ID), Electronics Sourcing & Netlist Validation (ECAD), and Parametric 3D Modeling (MCAD / DCC)**

[![Agent Skills Spec](https://img.shields.io/badge/Agent%20Skills-Open%20Spec-2563EB?style=flat-square)](https://agentskills.io/specification)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B%20stdlib-3776AB?style=flat-square)](https://www.python.org/)
[![Blender 4.x / 5.x](https://img.shields.io/badge/Blender-4.x%20%2F%205.3%20Verified-F5792A?style=flat-square)](product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py)
[![Release v5.1.0](https://img.shields.io/badge/Release-v5.1.0-6366F1?style=flat-square)](https://github.com/lyc00712/product-ecad-mcad-studio/releases)
[![Validate Skill](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml/badge.svg)](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml)

**English** | [简体中文](README_CN.md) · [📦 Download Packages (`v5.1.0`)](#-download-packages--quick-install) · [Installation Guide](INSTALL.md) · [Validation Report](VALIDATION_REPORT.md)

</div>

---

## Table of Contents

- [Overview & Problems Solved](#-overview--problems-solved)
- [Reference Showcase: 2100W Standard Induction Cooker](#-reference-showcase-2100w-standard-induction-cooker)
- [Download Packages & Quick Install](#-download-packages--quick-install)
- [End-to-End Engineering Workflow (P0 – P6)](#-end-to-end-engineering-workflow-p0--p6)
- [Bundled Standalone Scripts (Zero Third-Party Dependencies)](#-bundled-standalone-scripts-zero-third-party-dependencies)
- [Verified ECAD Platforms & Disambiguation](#-verified-ecad-platforms--disambiguation)
- [Multi-Software 3D MCAD / DCC Adapters](#-multi-software-3d-mcad--dcc-adapters)
- [Physics & Safety Guardrails](#-physics--safety-guardrails)
- [Repository Layout & Automated Verification](#-repository-layout--automated-verification)
- [License, Attribution & Safety Notice](#-license-attribution--safety-notice)

---

## 🎯 Overview & Problems Solved

AI coding agents are increasingly used for hardware product concepts, BOM selection, PCB integration, and 3D modeling—but generic prompting fails in four predictable ways:

1. **Hallucinated Engineering Data**: Models invent component dimensions, pinouts, or schematic wiring without verifiable provenance.
2. **Physically Impossible Internals**: Informal designs violate real physics (e.g., putting permanent NdFeB magnets or plain ABS coil trays inside an induction cooker, floating parts above a PCB, or placing electrolytic capacitors directly against a hot IGBT heatsink).
3. **Coordinate & Unit Corruption**: Copying KiCad 2D coordinates (`+Y` down) straight into 3D Z-up tools (Blender/Rhino) mirrors layouts or embeds bottom-side components inside the FR-4 substrate; mixing `mm` and `m` explodes scale by `1000×`.
4. **Client / MCP Lock-In**: Skills built around proprietary client manifests or mandatory MCP servers break as soon as you switch from one coding agent to another.

**`product-ecad-mcad-studio`** solves all four in a single **pure [Agent Skills Open Specification](https://agentskills.io/specification)** package:

- **100% Cross-Agent Portable**: Zero client-private manifests (`plugin.json`, `.agents/workflows/`). Runs identically in **Google Antigravity**, **Claude Code**, **Codex**, **Gemini CLI**, **Cursor**, and any compatible agent.
- **MCP-Optional, Stdlib-First**: Automatically prefers active host MCPs (PartReel MCP, Blender MCP) when available, and executes **100% standalone** via bundled Python 3.9+ standard-library scripts when no MCP is configured.
- **Deterministic Validation Gates**: Automated JSON Schema normalization, provenance/confidence gating, CircuitAgent netlist verification, and a 6-gate pure-Python 3D physical stackup checker.

---

## 🔒 New in `v5.1.0` — Mandatory Assemble-First (`t = 0`) Physical Containment Gate → Programmatic Explosion (`t = 0 → t = 1`)

Eliminates the direct-exploded hardcoding anti-pattern (e.g., oversized `72×106 mm` battery packs/cradles that could never physically fit inside a `43×76 mm` handle boot) by enforcing a permanent **Assemble-First → Verify Fit → Render Assembled Proof → Kinematic Pivot Explosion** contract across the entire skill:
- **Pure-Python `t = 0` Containment & Mating Gate** ([`exploded_view_engine.py`](product-ecad-mcad-studio/scripts/3d_scripts/exploded_view_engine.py)):
  - `verify_assembled_t0_containment(enclosure_zones, parts_aabb, disallowed_overlaps, tolerance_mm=0.5)`: Checks strict 3-axis cavity containment (`enclosure_overflow`), mating footprint parity (`mating_footprint_mismatch`), and pairwise interference (`internal_collision`). Verified by `--self-test` (old broken drill fails with `5` errors; flared-shoe drill passes with `0` errors).
  - `extract_blender_subassembly_aabbs_mm`, `create_subassembly_pivots`, `set_explosion_factor(..., t=0.0 -> 1.0)`: Pure pivot translation with **zero mesh rescaling or swapping** — every exploded part mathematically reassembles back into its verified `t = 0` product.
- **27th Cortico Experience Card** ([`assemble-first-t0-to-exploded.md`](product-ecad-mcad-studio/assets/experience_cards/assemble-first-t0-to-exploded.md), `320/350` tokens), strengthened **Core Operating Rule #2** in `SKILL.md` (`23,315` B), and upgraded all 3 flagship showcase builders:
  - **Pro Brushless Drill (`174` meshes, `0` errors)**: Flared `76×108 mm` battery shoe matching the fully enclosed 5-cell 18V pack `1:1`; closed `0.4 mm` parting seam (`Subsurf(PRESERVE_CORNERS)` before `Solidify`); recessed rear cap, smooth trigger guard, and visible aluminum MOSFET fins at `t = 1`.
  - **Compact Digital Camera (`0` errors)**: Closed `94×56×26 mm` brushed-silver front + rear shell; **zero-boolean 64-quad radial lens faceplate** (crisp circular bore + `KAIRO / Optik-Tessar` UV graphics + framed flash/VF windows), retracted coaxial lens optics, dedicated left battery bay & rear-shell-anchored mode dial.
  - **EV Sports Fastback Coupe (`239` meshes, `0` errors)**: Manifold-closed ghost shell booleans, seated cobalt roof on A/B/C pillars, **100% EV front dual-motor e-axle + finned SiC inverter + 800V orange HV cables**, and physically ordered nose explosion (`front_bumper -760` → `headlamps -480` → `radiator -320`).

| Product | Assembled Physical-Fit Proof (`t = 0`, `0` Containment Errors) | Programmatic Exploded View (`t = 1`, Pure Pivot Translation) |
| :--- | :---: | :---: |
| **Pro Brushless Drill** (`warm_editorial_gradient`) | ![v5.1.0 Drill Assembled t=0](docs/images/v5_1/drill_assembled_t0.png) | ![v5.1.0 Drill Exploded t=1](docs/images/v5_1/drill_warm_gradient_exploded.png) |
| **Compact Digital Camera** (`surgical_pure_white`) | ![v5.1.0 Camera Assembled t=0](docs/images/v5_1/camera_assembled_t0.png) | ![v5.1.0 Camera Exploded t=1](docs/images/v5_1/camera_surgical_white_exploded.png) |
| **EV Fastback Coupe** (`white_ghost_radial`) | ![v5.1.0 EV Assembled t=0](docs/images/v5_1/ev_assembled_t0.png) | ![v5.1.0 EV Exploded t=1](docs/images/v5_1/ev_ghost_radial_exploded.png) |

---

## 🏭 Also Included Since `v5.0.0` — True Industrial-Grade OEM Disassembly Architecture (7 Mandatory Realism Layers)

Upgrades all three flagship exploded-view benchmarks from clean CG mockups to **OEM industrial-grade mechanical teardowns** (**mean visual quality lifted `v4.1-R1 3.4` → `v4.1-R6 7.8` → `v4.2 8.5` → `v5.0 ~8.8/10`**):
- **Industrial-Grade OEM Disassembly Kit** ([`scripts/3d_scripts/industrial_cad_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/industrial_cad_kit.py) + [`references/industrial-grade-disassembly-standards.md`](product-ecad-mcad-studio/references/industrial-grade-disassembly-standards.md) + **26th Experience Card** [`industrial-grade-exploded-cad.md`](product-ecad-mcad-studio/assets/experience_cards/industrial-grade-exploded-cad.md), `292/350` tokens):
  1. **Bearings & Kinematics**: `608ZZ` deep-groove ball bearings (races, chrome steel balls, brass cage), 7-blade iris aperture rings, clutch detent balls, and 12-layer laminated silicon-steel BLDC stator stacks.
  2. **3D Deep-Drawn Sheet Metal**: Authentic `0.48–0.55 mm` stamped stainless chassis cages with continuous bent perimeter U-channel flange walls (`2.0–2.4 mm`), embossed dimple rings, and post-boolean folded 90° tabs.
  3. **Coaxial Fastener Arrays**: Torx/Phillips micro-screws with recessed drive cavities, threaded shanks, and split washers along exact boss axes.
  4. **Swept Multi-Strand Harnesses & Flex SMDs**: Colored Catmull-Rom insulated wire bundles, shrink boots, white JST plugs, and tiny SMD passives soldered onto amber Kapton FPC ribbons.
  5. **Domain Optical & Automotive Sub-Assemblies**: Iridescent CMOS silicon sensor on LCC ceramic carrier w/ 24 gold wire-bond pads; full-width curved U-wrap sapphire aero bumper fascia + twin LED projector headlamps + DRL blades + radiator end-tanks/hoses + aluminum steering rack/corrugated boots/tie rods + OEM multi-tier cockpit dashboard/touchscreen/3-spoke wheel/shifter + dual-disc 20-vane cross-drilled ventilated Brembo brakes.
  6. **Crisp Industrial Exteriors & Molded Cell Holders**: Faceted power-tool clamshells w/ flush 7-band TPE grip, 5 recessed screw rings, flush louvers, trigger-guard arch, boot belt clip & real Makita-style molded 5-cell cylindrical holder w/ H-shaped nickel busbars & flat amber Kapton insulator.
  7. **Grounded KeyShot Lookdev**: `Backfacing`-culled luminous silver-graphite ghost shells + `Is Diffuse Ray` world ambient isolation + directional `SUN` contact shadows on pure `#FFFFFF`.

| `surgical_pure_white`: Compact Camera (`141` meshes, `10` strata, `~9.0/10`) | `warm_editorial_gradient`: Pro Drill (`185` meshes, `10` strata, `~8.7/10`) | `white_ghost_radial`: EV Coupe (`243` meshes, `9` strata, `~8.8/10`) |
| :---: | :---: | :---: |
| ![v5.0.0 Compact Camera Pure White Exploded](docs/images/v5_0/camera_surgical_white_exploded.png) | ![v5.0.0 Pro Drill Warm Gradient Exploded](docs/images/v5_0/drill_warm_gradient_exploded.png) | ![v5.0.0 EV Coupe Ghost Radial Exploded](docs/images/v5_0/ev_ghost_radial_exploded.png) |

---

## 🏆 Also Included Since `v4.2.0` — Class-A Real-Product Exteriors, Die-Cut Stamped Cages, 5-Seat Ghost Coupe & Grounded Studio Shadows

Pushes exterior realism and disassembly layout tightly toward real physical hardware and all 3 reference teardowns (mean visual fidelity lifted **`v4.1-R1 3.4` → `v4.1-R6 7.8` → `v4.2 ~8.5/10`**):
- **Reusable Class-A Real-Product Surfacing Kit** ([`scripts/3d_scripts/class_a_surfacing_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/class_a_surfacing_kit.py), `--self-test` PASS):
  - **Wrap-Around Pill Camera Shell (`make_wrap_around_camera_shell`)**: Continuous brushed-metal Sony Cyber-shot shell with integrated lens bulge, direct planar UV front graphics (zero floating badge cards!), disjoint cutouts, and flush embedded top shutter/power deck.
  - **Crash-Proof Die-Cut Stamped Cages (`make_asymmetric_stamped_cage`)**: Custom asymmetric 2D polygon stainless midframes with programmatic pairwise disjoint cutter checking (`_ensure_min_sep`), auto-rollback `EXACT` booleans, and post-boolean folded 90° lip tabs.
  - **Unified Ergonomic Drill Clamshell (`make_sculpted_drill_clamshell`)**: One continuous curved half-shell (crowned barrel → concave neck → S-curved grip → flared boot, `Solidify + Subsurf L2`) with diagonal internal ribs, flush TPE overmold, tucked barrel cooling louvers, and dark inner motor half-cradles (zero duplicate handles).
  - **15-Station Ghost Fastback Coupe (`make_class_a_sedan_ghost_body`), 5-Seat Cabin & Dense Engine Bay**: Hood powerdome, fender flares, carved wheel arches & front/rear side windows forming genuine A/B/C pillars; Subsurf L2 sport buckets + 3-across rear bench with chrome headrest posts; ribbed cast block, twin valve covers, **6 swept intake runners + plenum**, pulleys, coolant hoses, strut domes/cross-brace, and orange HV conduits.
- **Luminous Silver-Graphite Ghost Shell & Grounded Floor Shadows** ([`scripts/3d_scripts/photoreal_lookdev_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/photoreal_lookdev_kit.py)):
  - Routes `Backfacing` straight to `Transparent BSDF` so double-wall ghost shells never black out interiors; isolates `Is Diffuse Ray` ambient (`0.08` diffuse / `1.15` glossy) with directional `SUN` (`energy=6.5, angle=8°`) so all 4 wheels, rims, bumper, and chassis cast crisp Ref-3 soft gray contact shadows onto pure `#FFFFFF`.

| `surgical_pure_white`: Compact Camera (`116` meshes, `9` strata, `~8.6/10`) | `warm_editorial_gradient`: Pro Drill (`158` meshes, `8` strata, `~8.4/10`) | `white_ghost_radial`: EV Coupe (`196` meshes, `7` strata, `~8.5/10`) |
| :---: | :---: | :---: |
| ![v4.2.0 Compact Camera Pure White Exploded](docs/images/v4_2/camera_surgical_white_exploded.png) | ![v4.2.0 Pro Drill Warm Gradient Exploded](docs/images/v4_2/drill_warm_gradient_exploded.png) | ![v4.2.0 EV Coupe Ghost Radial Exploded](docs/images/v4_2/ev_ghost_radial_exploded.png) |

---

## 📸 Also Included Since `v4.1.0` — Photoreal KeyShot Pin-Lighting, 4-Layer Surface Imperfections, 2K Printed Textures & Class-A CAD Rebuilds

Directly addresses the photorealism gap across **6 dimensions (realism, material separation, surface imperfections, lighting/shadows, sculptural form, and CMF color restraint)** by upgrading from sterile CG renders to commercial KeyShot-style studio lookdev:
- **KeyShot Black-and-White Pin-Lighting & 4-Layer Surface Imperfection Engine** ([`scripts/3d_scripts/photoreal_lookdev_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/photoreal_lookdev_kit.py) + [`references/photoreal-exploded-lookdev-and-imperfections.md`](product-ecad-mcad-studio/references/photoreal-exploded-lookdev-and-imperfections.md) + **25th Experience Card** [`photoreal-imperfections-and-keyshot-lighting.md`](product-ecad-mcad-studio/assets/experience_cards/photoreal-imperfections-and-keyshot-lighting.md), `305/350` tokens):
  - **Pin-Lighting World**: Near-black reflection base + camera-invisible narrow white gradient strip cards + pitch-black negative-fill baffles (`visible_camera=False`, `visible_shadow=False`, `visible_diffuse=False`) + `Light Path -> Is Camera Ray` pure `#FFFFFF` / warm taupe-to-pearl backdrop isolation; real inter-part self-shadowing preserved (`visible_shadow=True`).
  - **4-Layer Imperfections**: Crevice AO dirt/darkening (`MULTIPLY` Base Color + `ADD` Roughness), Cycles `ShaderNodeBevel` micro-fillet edge catchlights, low-frequency oil-smudge/mold-flow roughness breakup, and directional brushed/VDI/rubber-pit/Kapton-trace micro-bump.
  - **Automotive Shaders**: Thin smoked blue-gray transparent windshield shader (`make_automotive_windshield_glass`) and sharpened dark-chrome Fresnel mirror ghost shell (`make_automotive_ghost_shell`) paired with a directional `SUN` key for clean wheel/chassis shadows on `KS_Shadow_Catcher`.
- **Class-A Flagship Rebuilds (Blender 5.3.1 Cycles, `96 spp`, R1 → R6 Visual Progression)**:
  - Fixed R1 irradiance blowout (`14.0 -> 2.2`, `-2.67 EV`), resolved R2 shadow/material/contrast gaps, replaced thick teal windshield and flat sunroof poke-through with thin transparent glass and curved arch-matched quad-grid sunroof, fixed R4/R5 Camera boolean midframe regression, and added diagonal drill ribs, 18650 caps/crimp rings, seated heatsink carrier, coupe A/C pillars, mirrors, cobalt rocker sills, bucket-seat headrest posts, and wheel lug nuts (**mean visual score improved `R1 3.4 -> R2 5.5 -> R6 ~7.8/10`** — honest note: procedural `bpy` geometry still trails 500k-tri manufacturer STEP CAD on fine sculpted fillets, but material/lighting/layout fidelity improved substantially).

| `surgical_pure_white`: Compact Camera (`110` meshes, `9` strata) | `warm_editorial_gradient`: Pro Drill (`154` meshes, `8` strata) | `white_ghost_radial`: EV Coupe (`177` meshes, `7` strata) |
| :---: | :---: | :---: |
| ![v4.1.0 Compact Camera Pure White Exploded](docs/images/v4_1/camera_surgical_white_exploded.png) | ![v4.1.0 Pro Drill Warm Gradient Exploded](docs/images/v4_1/drill_warm_gradient_exploded.png) | ![v4.1.0 EV Coupe Ghost Radial Exploded](docs/images/v4_1/ev_ghost_radial_exploded.png) |

---

## 💥 Also Included Since `v4.0.0` — Master Complex Exploded-View Engine, 3 AgX Studio Styles & 24-Category Product Architectures

Trained on **25 visually verified IMA Competition KB exploded-view diagrams** (catching 5 mislabeled KB filenames) + **10 full mass-market teardown BOM architectures** to guarantee dense, museum-grade, multi-strata commercial exploded views across every product category:
- **24-Category Universal Internal Architecture KB & Auditor** ([`assets/universal_product_exploded_architectures.json`](product-ecad-mcad-studio/assets/universal_product_exploded_architectures.json) + [`references/universal-product-exploded-architectures.md`](product-ecad-mcad-studio/references/universal-product-exploded-architectures.md) + [`scripts/exploded_blueprint.py`](product-ecad-mcad-studio/scripts/exploded_blueprint.py) + **24th Experience Card** [`master-complex-exploded-views.md`](product-ecad-mcad-studio/assets/experience_cards/master-complex-exploded-views.md), `311/350` tokens):
  - Mandatory hero complexity gate: **`>= 6` disassembly strata**, **`>= 42` real parts**, **`0` visible bare boxes**, **`show_trace_lines=False`** (0/25 master references use cluttered dashed lines), plus 5 required realism layers (`interior_ribs`, `metal_midframe`, `fasteners_and_seals`, `pcb_or_gear_train`, `fpc_harness_linkages`).
- **High-Complexity `bmesh` Kit & 3 AgX Master Studio Styles** ([`scripts/3d_scripts/complex_exploded_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/complex_exploded_kit.py) + upgraded [`scripts/3d_scripts/exploded_view_engine.py`](product-ecad-mcad-studio/scripts/3d_scripts/exploded_view_engine.py)):
  - **`surgical_pure_white`**: Pure `#FFFFFF` camera-ray background (`Light Path -> Is Camera Ray`, `Strength=32.0` beating AgX `-1.1 EV`), dark-contrasty studio HDRI + invisible negative-fill cards, tight diagonal cascade (`compression_mode="tight_editorial"`).
  - **`warm_editorial_gradient`**: Smooth diagonal warm taupe (`#9C8B7D`) → pearl alabaster (`#EFEAE5`) gradient backdrop, vertical strata + symmetric `±X` hollow curved ribbed clamshell peels.
  - **`white_ghost_radial`**: Pure `#FFFFFF` + Cycles `is_shadow_catcher=True` floor + Fresnel clearcoat ghost outer shell + 4-corner radial wheel/brake/rim splits.
- **Triple Flagship Blender 5.3.1 Cycles Showcases (`3 / 3 Visual QA PASS`, R1 → R4)**:

| `surgical_pure_white`: Compact Camera (`88` meshes, `9` strata) | `warm_editorial_gradient`: Pro Drill (`117` meshes, `8` strata) | `white_ghost_radial`: EV Coupe (`100` meshes, `7` strata) |
| :---: | :---: | :---: |
| ![v4.0.0 Compact Camera Pure White Exploded](docs/images/v4_0/camera_surgical_white_exploded.png) | ![v4.0.0 Pro Drill Warm Gradient Exploded](docs/images/v4_0/drill_warm_gradient_exploded.png) | ![v4.0.0 EV Coupe Ghost Radial Exploded](docs/images/v4_0/ev_ghost_radial_exploded.png) |

---

## 🔩 Also Included Since `v3.4.0` — True 3D ISO Internal Threads, Torx Micro-Details, Anti-Soap-Bar Sculpted Forms & 8 AgX-Calibrated CMF Systems

Directly addresses micro-detail realism, silhouette sharpness, and industrial CMF cohesion — informed by **8 competition-winning design boards from the shared IMA Knowledge Base**, **ISO 261/262/68-1 / ISO 10664 / ISO 14581 / DIN 912 / DIN 76-1 standards**, **open-source 3D CAD libraries (`BOSL2`, `bd_warehouse`, `FreeCAD_FastenersWB`)**, and **Leica / Teenage Engineering / B&O / Sony / Braun / Nothing surfacing rules**:
- **True 3D ISO 60° Internal Female Threads & Torx T10 Micro-Details** ([`references/precision-micro-details-and-threaded-fasteners.md`](product-ecad-mcad-studio/references/precision-micro-details-and-threaded-fasteners.md) + [`scripts/3d_scripts/precision_detail_kit.py`](product-ecad-mcad-studio/scripts/3d_scripts/precision_detail_kit.py) + **22nd Experience Card** [`precision-threads-fasteners-and-microdetails.md`](product-ecad-mcad-studio/assets/experience_cards/precision-threads-fasteners-and-microdetails.md), `328/350` tokens):
  - Pure-`bmesh` `add_internal_threaded_boss` carves true helical 60° female threads (`H=0.866025P`, `d1=D-1.082532P`, `P/4` crest flat) with a `45°` lead-in chamfer and `EdgeSplit` inside brass inserts & tapped bores.
  - Pure-`bmesh` `add_iso_precision_screw` generates ISO 14581 / DIN 912 male helical threads (`P/8` crest flat), DIN 76-1 undercut neck relief (`dg=d-1.6P`), and crisp 6-lobe Torx star cavities (`T5–T30`).
- **Anti-Soap-Bar Sharp Sculpted Form Grammar** ([`references/sculpted-form-grammar-and-cmf-harmony.md`](product-ecad-mcad-studio/references/sculpted-form-grammar-and-cmf-harmony.md) + **23rd Experience Card** [`sculpted-sharp-forms-and-cmf-cohesion.md`](product-ecad-mcad-studio/assets/experience_cards/sculpted-sharp-forms-and-cmf-cohesion.md), `336/350` tokens):
  - 3-tier bevel hierarchy (`C0.8–1.8 mm × 45°` primary diamond-cut catchlight chamfers, tight `R2.5–5.0 mm` vertical corners, `C0.3–0.6 mm` secondary panel bevels, `C0.12–0.20 mm` tertiary edges), `0.5–1.5°` crowned planes, `0.5×0.4 mm` *Ma* shadow reveal seams, cantilevered undercut plinths (`1:6–1:10`), and `61.8/38.2` golden-ratio splits.
- **8 AgX-Calibrated `60-25-12-3` CMF Design Systems** ([`assets/cmf_design_systems_v34.json`](product-ecad-mcad-studio/assets/cmf_design_systems_v34.json)): Dominant/Secondary/Hardware/Accent linear-sRGB palettes calibrated for Blender AgX Medium High Contrast (dark dielectrics `≥0.020`, dark metals `≥0.032` with F82 specular tint, matte whites `≤0.68`) covering *Leica Titanium-Champagne*, *TE Field Silver-Signal*, *Snow Peak Sand-Titanium*, *B&O Nordic Olive-Brass*, *Sony Obsidian-Copper*, *Braun Stone-Graphite*, *Nothing Alabaster-Smoke*, and *Polestar Slate-Gold*.
- **Flagship Blender 5.3.1 Cycles Showcase ([`build_pro_field_dac_v34.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_pro_field_dac_v34.py), `3/3` Visual QA PASS)**: **Leica × TE × B&O Sculpted Field Audio DAC & Monitor (`132 × 68 × 26 mm`, `86` meshes, `min_z = 0.0 mm`, `visible_bare_box_count = 0`)** — R1 `0/3` → R2 `1/3` → R3 **`3/3 PASS`**.

| `v3.4.0` Hero: Sharp `C1.5 mm` Chamfer, Leica CMF & Knurled Dial | `v3.4.0` Macro: True 3D ISO 60° Internal Threads & Torx T10 Screw | `v3.4.0` 6-Axis Exploded: Black-Gold PCB (`18` SMDs) & Cutouts |
| :---: | :---: | :---: |
| ![v3.4.0 Field DAC Hero](docs/images/v3_4/field_dac_hero.png) | ![v3.4.0 Field DAC Macro Internal Threads & Torx T10](docs/images/v3_4/field_dac_macro_threads_torx.png) | ![v3.4.0 Field DAC 6-Axis Exploded](docs/images/v3_4/field_dac_exploded_6axis.png) |

---

## 🛠️ Also Included Since `v3.3.0` — Open-Source Code-CAD / ECAD-CI, Manufacturing DFM, NASA/VDI 3400 Ergonomics & Parker IP/Thermal/EMC Co-Design

Synthesizes non-duplicate engineering knowledge from **GitHub open-source CAD/ECAD ecosystems**, **Protolabs / Xometry / BASF / MIT 2.008**, **NASA-STD-3001 / MIL-STD-1472 / VDI 3400 / Mold-Tech**, and **Parker ORD 5700 / TI / IEC 62368-1 / Henry Ott EMC** — with **zero mandatory third-party dependencies**:
- **Open-Source Code-CAD & ECAD-as-Code CI** ([`references/code-cad-and-ecad-ci-ecosystem.md`](product-ecad-mcad-studio/references/code-cad-and-ecad-ci-ecosystem.md)): Maps `build123d` + `bd_warehouse` (Apache-2.0 B-Rep STEP), `CadQuery`, `BOSL2`, `manifold3d`/`trimesh`/`cascadio` watertight booleans, `KiBot` headless KiCad 9 CI, `kicadStepUpMod` bidirectional FreeCAD↔KiCad push/pull, `InteractiveHtmlBom`, `KiKit`, `atopile`/`tscircuit`/`SKiDL`, optional MCP bridges, and OSHWA vs McMaster-Carr/TraceParts raw STEP redistribution red lines.
- **Manufacturing DFM & Tolerances** ([`references/manufacturing-dfm-and-tolerances.md`](product-ecad-mcad-studio/references/manufacturing-dfm-and-tolerances.md) + [`assets/dfm_engineering_rules.json`](product-ecad-mcad-studio/assets/dfm_engineering_rules.json) + **19th Experience Card** [`dfm-molding-cnc-sheetmetal-3dp.md`](product-ecad-mcad-studio/assets/experience_cards/dfm-molding-cnc-sheetmetal-3dp.md)): 9 injection-molding resins, rib sink-mark rules (`0.50–0.60×t`), draft+texture depth rules, Ruthex/CNC Kitchen heat-set inserts, BASF cantilever snap-fit equations (`1.635×`/`2.0×` taper gain), CNC (`R_corner ≥ depth/3`, ISO 286-2), Sheet Metal (`BA`/`OSSB`/`BD`, 5052 vs 6061-T6 cracking trap, PEM edge distances), and FDM/SLA/SLS/MJF print tolerances.
- **Ergonomics, VDI 3400 / Mold-Tech PBR Mapping & Micro-Craft** ([`references/ergonomics-and-vdi-cmf-standards.md`](product-ecad-mcad-studio/references/ergonomics-and-vdi-cmf-standards.md) + [`assets/ergonomics_and_vdi_textures.json`](product-ecad-mcad-studio/assets/ergonomics_and_vdi_textures.json) + **20th Experience Card** [`ergonomics-vdi-textures-and-microcraft.md`](product-ecad-mcad-studio/assets/experience_cards/ergonomics-vdi-textures-and-microcraft.md)): Adult hand anthropometrics, power/pinch grip & Alps EC11 knob torque, complete `VDI 12–45` (`Ra`/`Rz`/draft/Blender Roughness & Bump) & `MT-11000..MT-11500` tables, `60°` speaker grille `OAR = 0.9069*(d/p)²`, dead-front micro-perforations (`0.6–0.8 mm` / `Ø20–50 µm`), UL 817 flex boots & pocketed Shore A feet.
- **IP Waterproofing, Thermal & EMC/ESD Co-Design** ([`references/ip-sealing-thermal-and-emc-codesign.md`](product-ecad-mcad-studio/references/ip-sealing-thermal-and-emc-codesign.md) + **21st Experience Card** [`ip-sealing-thermal-emc-and-code-cad.md`](product-ecad-mcad-studio/assets/experience_cards/ip-sealing-thermal-emc-and-code-cad.md)): Parker ORD 5700 static O-ring gland formulas (`20–25%` squeeze, `70–80%` fill, `<90%` limit) + 6 Metric/AS568 sizes, ePTFE Gore vents, natural (`6–12 mm`) vs forced (`1.5–3.5 mm`) fins, TIM gap pads, TI thermal vias (`~185 °C/W` each), IEC 62368-1 Table 38 touch limits (`48°C` sustained), EMC `λ/20` slot limit (`6.25 mm` @ `2.4 GHz`), ESD labyrinth seams, and 2.4 GHz RF antenna keep-outs.
- **Deterministic Stdlib CLI [`scripts/dfm_audit.py`](product-ecad-mcad-studio/scripts/dfm_audit.py)**: 7 zero-dependency subcommands (`im-rib`, `snap-fit`, `oring-gland`, `sheet-metal`, `emc-thermal`, `vdi-lookup`, `emit-cad`).
- **Live Blender 5.3.1 MCP Flagship Showcase ([`build_ip67_field_speaker.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_ip67_field_speaker.py), `4/4` + `6-Axis` Visual QA PASS)**: IP67 Rugged Portable Acoustic Field Speaker (`148 × 54 × 72 mm`, `223` meshes, `min_z = 0.0 mm`, `visible_bare_box_count = 0`, `2112×1280` 4-map routed PCB with flush ENIG 2.4 GHz IFA antenna, UV laser-etched `TAS5825M`/`QCC5171`, `60°` true-bmesh perforated grille `OAR = 46.27%`, Parker ORD 5700 O-ring gland `22.5%` squeeze / `76.48%` fill, `VDI 27` vs `VDI 15` contrast, and 6-axis orthogonal exploded view).

| `v3.3.0` Hero: `VDI 27` / `VDI 15` CMF, `60°` Grille & Knurled Knob | `v3.3.0` Cutaway: Parker O-Ring, 4-Map PCB & `TAS5825M`/`QCC5171` |
| :---: | :---: |
| ![v3.3.0 IP67 Speaker Hero](docs/images/v3_3/ip67_speaker_hero.png) | ![v3.3.0 IP67 Speaker Cutaway](docs/images/v3_3/ip67_speaker_cutaway.png) |
| **`v3.3.0` Macro: `VDI 27` Grain, Hollow USB-C & Planar IFA** | **`v3.3.0` 6-Axis Orthogonal Exploded View (`+Z/-Z/+Y/-Y/-X/+X`)** |
| ![v3.3.0 IP67 Speaker Macro](docs/images/v3_3/ip67_speaker_closeup.png) | ![v3.3.0 IP67 Speaker 6-Axis Exploded](docs/images/v3_3/ip67_speaker_exploded_6axis.png) |

---

## 🏯 Also Included Since `v3.2.0` — Japanese Industrial Design Book Mastery, IMA CMF-to-Form & Portfolio *Bunkaizu* / *Danmenzu* Standards (6/6 Visual QA PASS)

Trains `product-ecad-mcad-studio` directly on **7 authoritative Japanese industrial design books & masters** (*Sori Yanagi*, *Naoto Fukasawa*, *Kenya Hara*, *Masayuki Kurokawa*, *Kenji Ekuan*, *Oki Sato / nendo*, *Koji Shimizu*) plus **portfolio-grade exploded-view & CMF-to-Form craft laws** distilled from 22 curated industrial design & exploded-view benchmarks:
- **Japanese Design Books, Kurokawa 8 Aesthetics & CMF-to-Form Grammar** ([`references/japanese-industrial-design-mastery.md`](product-ecad-mcad-studio/references/japanese-industrial-design-mastery.md) + [`assets/japanese_design_grammar.json`](product-ecad-mcad-studio/assets/japanese_design_grammar.json) + **18th Cortico Experience Card** [`japanese-design-books-and-form-craft.md`](product-ecad-mcad-studio/assets/experience_cards/japanese-design-books-and-form-craft.md), `<=350` tokens):
  - **Form & Craft Laws**: Continuous Catmull-Rom organic silhouettes & flared meniscus spout roots (Yanagi), stepped metallic ferrule collars, truly flush recessed micro-buttons (`0.5–0.8 mm` shadow bezel, Fukasawa), crisp `1.5–4.0 mm` `Ma` floating reveals, straight-grain natural oiled walnut / precision-lathed hinoki wood (`Coat = 0.0`), and warm `2700K` bottom-to-top glowing frosted porcelain lanterns (Hara).
  - **Portfolio *Bunkaizu* (分解図) & *Danmenzu* (断面図) Engine Upgrades** ([`references/exploded-view-3d-modeling.md`](product-ecad-mcad-studio/references/exploded-view-3d-modeling.md) + [`scripts/3d_scripts/exploded_view_engine.py`](product-ecad-mcad-studio/scripts/3d_scripts/exploded_view_engine.py)): Value-matched `setup_japanese_studio_stage(product_tone="dark"|"light")` (luminous `#F1EFEA` alabaster for dark/sumi products vs warm `#CFCBC3` stone + Fresnel back-rim + invisible negative-fill flags for glowing white porcelain), implicit-coaxial `14°` telephoto (`105–112 mm`) zero-2D-overlap exploded spacing, `set_exploded_shadow_casting(..., False)` to eliminate upper-part cast shadow blotches, and unified `180°` `Y=0` flat-poché architectural cutaways.
  - **Curated Open-Licensed Japanese Craft Gallery (`10_japanese_design_craft`)**: Added **8** verified open-licensed Wikimedia Commons reference photos (Sony Walkman TPS-L2 teardown/internals, Japanese Kyusu clay teapots, Olympus OM-1 Maitani minimalism, Kanawa-tsugi joinery & exploded joinery, gooseneck pour-over craft) — bringing the bundled gallery to **61 verified images**.
- **Two Flagship Blender 5.3.1 Japanese Product Showcases (`docs/images/v3_2/`, 5-Round Visual QA = 6/6 PASS)**:
  - [`build_jp_pour_over_kettle.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_jp_pour_over_kettle.py): **14-part BALMUDA / Yanagi gooseneck pour-over electric kettle** (`4` groups, `4` axes, `0` overlap) — Assembled Hero (deep matte sumi, oiled dark walnut handle & finial with satin-brass/sumi ferrules, flush beveled base rocker tab & 2400K amber pin), Unified `180°` *Danmenzu* Cutaway (7-hole spout strainer, connected steam tube, symmetric copper-core ring heater, dark-PPS Strix 360° thermostat with gleaming concentric brass contact rings & central copper pin), and Implicit-Coaxial *Bunkaizu* Exploded View.
  - [`build_jp_aroma_diffuser_lamp.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_jp_aroma_diffuser_lamp.py): **14-part MUJI / Hara / Fukasawa ultrasonic aroma diffuser lamp** (`6` groups, `3` axes, `0` overlap) — Assembled Hero (warm 2700K bottom-to-top glowing frosted porcelain Shiro dome, silky straight-grain turned hinoki cypress plinth, flush recessed brass micro-discs), Unified `180°` *Danmenzu* Cutaway (cool-gray architectural section poché, ice-aqua translucent water volume, rib-anchored splash baffle, dark-slate warm-LED shoulders, hollow dark-charcoal radial blower volute with visible curved impeller blades & brass hub), and Implicit-Coaxial *Bunkaizu* Exploded View.

---

## 🏛️ Also Included Since `v3.1.0` — 3-Layer Patent CPC Sourcing, iFixit Compliance Red Line, 14 Mechanical Families, 53-Photo Open Gallery & Dieter Rams / Apple / Japanese Master Aesthetics

Grounds everyday mechanical & industrial design modeling in **public-domain patent disclosures**, **open-licensed Wikimedia Commons photography**, and **museum-grade Dieter Rams / Apple / Japanese master aesthetics**:
- **3-Layer Patent CPC Sourcing & Compliance Gate** ([`references/patent-and-open-sourcing-guide.md`](product-ecad-mcad-studio/references/patent-and-open-sourcing-guide.md) + [`assets/patent_cpc_recipes.json`](product-ecad-mcad-studio/assets/patent_cpc_recipes.json) + [`scripts/patent_query_builder.py`](product-ecad-mcad-studio/scripts/patent_query_builder.py) + **16th Cortico Experience Card** [`patent-cpc-and-open-sourcing.md`](product-ecad-mcad-studio/assets/experience_cards/patent-cpc-and-open-sourcing.md), `334/350` tokens):
  - **16 Verified CPC Classification Recipes** (`B25B13/46` ratchet wrench, `B43L9/04` geared compass, `B43K21/00` mechanical pencil, `A47J41/02` vacuum flask, `E05B27/00` pin-tumbler lock, `B05B11/10` lotion pump, `A47J42/00` burr grinder, `G03B9/02` camera iris, `G04B15/00` escapement, `H05B6/12` induction coil, plus 6 more) generating deterministic Google Patents, Espacenet, Lens.org, WIPO Patentscope, and Wikimedia Commons queries.
  - **Strict iFixit (`CC-BY-NC-SA`) Red Line**: `patent_query_builder.py check-compliance` blocks automated iFixit scraping (`BLOCKED_RED_LINE`, exit `2`) and enforces zero NC/ND bundling and strict binary magic-byte MIME verification.
- **Expanded 14-Family Mechanical KB & Deepened Master Aesthetics** ([`assets/mechanical_mechanisms_kb.json`](product-ecad-mcad-studio/assets/mechanical_mechanisms_kb.json) + [`references/industrial-design-aesthetics-and-apple-id.md`](product-ecad-mcad-studio/references/industrial-design-aesthetics-and-apple-id.md) + **17th Cortico Experience Card** [`rams-apple-japanese-aesthetics.md`](product-ecad-mcad-studio/assets/experience_cards/rams-apple-japanese-aesthetics.md), `343/350` tokens):
  - Expanded from 10 to **14 everyday mechanical families** (+72T Reversible Ratchet Wrench, Geared-Head Drafting Compass, Pin-Tumbler Cylinder Lock, Rotary Mechanical Timer & Watch Escapement).
  - Curated **15 new strictly open-licensed (`CC0` / `Public Domain` / `CC-BY` / `CC-BY-SA`, zero NC/ND) reference photos** across `08_mechanical_internals` (8) and `09_industrial_design_aesthetics` (7: Braun SK 4, ET66, T1000, T3, Mac mini unibody, Sori Yanagi Butterfly Stool, Naoto Fukasawa INFOBAR 2) — bringing the bundled gallery to **53 verified images**.
- **Two Flagship Blender 5.3.1 Precision Tool Showcases (`docs/images/v3_1/`, 6/6 Visual Critic PASS)**:
  - [`build_ratchet_wrench.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_ratchet_wrench.py): **14-part 72-tooth reversible ratchet wrench** (`4` groups, `4` axes, `0` overlap) — Assembled Hero, Pure-`bmesh` Top-Open Cutaway (rich satin gold-brass 72T gear & hub, dark DLC dual-tooth pawl, chrome detent ball & helical spring, `0.337%` clip), and Multi-Axis ISO Exploded View.
  - [`build_drawing_compass.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_drawing_compass.py): **14-part geared-head precision drafting compass** (`4` groups, `4` axes, `0` overlap) — Assembled Hero (smooth satin yoke, deep Dieter Rams crimson collar, darkened hardened needle), Pure-`bmesh` Cutaway (twin meshed 18T flat-crested brass sector gears + center wheel & spindle), and Multi-Axis ISO Exploded View.

---

## ⚙️ Also Included Since `v3.0.0` — Non-Electronic Mechanical Kinematics KB (10 Motion Families) & Reusable Multi-Axis 3D Exploded-View Decomposition Skill

Expands `product-ecad-mcad-studio` into **pure-mechanical physical product engineering** (zero electronics: push-pull, twist, ratchet, split-collet clutch, O-ring vacuum seal, spring latch, dual check-valve pump, burr detent, bayonet relief valve, 4-bar hydraulic hinge) and adds a dedicated, reusable **3D Exploded-View Modeling & Decomposition Engine** (`exploded_view_engine.py`):
- **10-Family Pure-Mechanical Kinematics Knowledge Base** ([`assets/mechanical_mechanisms_kb.json`](product-ecad-mcad-studio/assets/mechanical_mechanisms_kb.json) + [`references/mechanical-structures-and-kinematics.md`](product-ecad-mcad-studio/references/mechanical-structures-and-kinematics.md) + **14th Cortico Experience Card** [`mechanical-kinematics-and-mechanisms.md`](product-ecad-mcad-studio/assets/experience_cards/mechanical-kinematics-and-mechanisms.md), `349/350` tokens):
  - Covers *Drafting Mechanical Pencils* (3-jaw split brass collet + chuck ring + helical return spring + silicone grommet + DIN 82 diamond knurling), *Vacuum Flip-Top Insulated Bottles* (double-wall 304/316 evacuated liner + copper radiation wrap + getter disc + multi-start threads + O-ring/spout/vent seals + rocking latch + torsion hinge), *Click Ballpoint Pen Cam Ratchets*, *3-Tube Helical Lipstick Inverters*, *Dual Check-Valve Lotion Pumps*, *Ball-Detent Conical-Burr Coffee Grinders*, *Compound Class-3 Lever Clippers & Slider Knives*, *Camera Lens Helicoid & Iris Diaphragms*, *Pressure Cooker Bayonet & Relief Valves*, and *Soft-Close Hydraulic Hinges & Umbrella Linkages*.
- **Dedicated 3D Exploded-View Decomposition Engine** ([`references/exploded-view-3d-modeling.md`](product-ecad-mcad-studio/references/exploded-view-3d-modeling.md) + [`scripts/3d_scripts/exploded_view_engine.py`](product-ecad-mcad-studio/scripts/3d_scripts/exploded_view_engine.py) + **15th Cortico Experience Card** [`exploded-view-3d-decomposition.md`](product-ecad-mcad-studio/assets/experience_cards/exploded-view-3d-decomposition.md), `349/350` tokens):
  - Deterministic zero-overlap multi-axis AABB spacing (`inter_group_gap = 1.6–2.1× intra_group_gap`), ISO thin 3D dashed alignment trace lines (`build_dashed_trace_lines`), automatic full-assembly telephoto camera framing (`compute_camera_fit_for_objects`), scale-adaptive seamless L-sweep studio cyclorama (`setup_exploded_studio_stage`), and true `bmesh` mechanical primitives (swept 3D helical compression & torsion springs, DIN 82 3D diamond knurling, stepped threads, elastomer O-rings).
- **Two Flagship Blender 5.3.1 Verification Showcases (`docs/images/v3_0/`, 6/6 Visual Critic PASS)**:
  - [`build_mechanical_pencil.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_mechanical_pencil.py): **17-part hexagonal diamond-knurled drafting mechanical pencil** (`4` sub-assemblies, `3` explosion axes, `0` overlap) — Assembled, Cutaway (exposed 3-jaw split brass collet, continuous graphite lead & drive stem through helical spring & coupler), and Multi-Axis ISO Exploded View.
  - [`build_insulated_bottle.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_insulated_bottle.py): **16-part vacuum insulated flip-top stainless bottle** (`5` sub-assemblies, `4` explosion axes, `0` overlap) — Assembled, Pure-`bmesh` 270° Cutaway (2.4 mm vacuum gap, copper wrap, getter disc, sectioned O-ring & spout/vent seals), and Multi-Axis ISO Exploded View.

---

## 🔬 Also Included Since `v2.1.0` — Granular Matte Silica-EMC Chips, Matte Granular PCB Surface & 6-Tier Anti-Convergence Reflectance Stratification

Eliminates residual CG plastic sheen and uniform reflectivity across adjacent materials by introducing a **Dual-Layer `Voronoi F1` + `Noise` Granular Surface Engine**, **true matte dry-film LPI PCB surfaces (`Coat = 0.0`)**, and a **6-Tier Material Reflectance Stratification Matrix** (`roughness_span = 0.82`, `specular_span = 0.44`):
- **Granular Matte IC EMC & Electronic Housings** (`fine_package_builder.py` + `fine_extended_builder.py` + `assets/pbr_physical_table.json` + **13th Cortico Experience Card** [`matte-granular-and-reflectance-tiers.md`](product-ecad-mcad-studio/assets/experience_cards/matte-granular-and-reflectance-tiers.md), `347/350` tokens):
  - Blends **60% `Voronoi F1` discrete mineral grit + 40% high-detail `Noise`** in Object-space into `Bump (0.18–0.38)` + `±10%` silica micro-albedo speckle, driving `Roughness 0.64–0.82`, `Specular IOR Level = 0.11–0.14`, `Coat = 0.0` (eliminating Blender 5.x white default `Sheen Tint` washout on dark charcoal ICs/NANDs/LPDDR5/inductors).
- **Matte Granular PCB Solder Mask vs Bright Metallic Contacts** (`pcb_texture_gen.py` + `build_realistic_pcb_board`):
  - Replaced glossy PCB clearcoat (`Coat = 0.24`, `R = 0.30`) with genuine **powdery matte granular dry-film LPI** (`Coat = 0.0`, `Roughness = 0.58–0.74`, `Specular = 0.17–0.21`), masking procedural Voronoi+Noise grain by `(1 - Metallic)` so **exposed 3D brass traces, ENIG gold pads, and SAC305 solder fillets (`M = 1.0, R = 0.13–0.16`)** pop crisply off the matte board.
- **6-Tier Anti-Convergence Reflectance Separation (`Tier 0` -> `Tier 5`)**:
  - `T0 Ultra-Matte Absorbers` (sintered Mn-Zn ferrite `R=0.84, Spec=0.09`, rubber `R=0.86`, FR-4 cut edge `R=0.82`) -> `T1 Matte Granular` (IC silica EMC `R=0.74, Spec=0.14`, matte PCB `R=0.66, Spec=0.18`, VDI-27 MKP/PBT/relays) -> `T2 Bead-Blasted Satin` (isotropic Apple/Space-Black anodized aluminum `R=0.35–0.44`, fixed radial top-cap pinch & profile-alias bypass) -> `T3 Directional Brushed Metals` (steel/heatsink fins/shields `M=1, R=0.24–0.28, Aniso=0.65`) -> `T4 Bright Reflow/ENIG` (3D brass traces/ENIG/solder `M=1, R=0.11–0.16`) -> `T5 Specular Optical Accents` (mirror Silicon Compute Die `R=0.05` with crisp gunmetal-to-silver gradient, glossy cobalt MOV, Nichicon PET sleeve, deep translucent amber Kapton tape).
- **Blender 5.3.1 4-Round VIGA Visual Critic QA (`docs/images/v2_1/`, `1600×1200` Cycles)**: All target renders **PASS** (`hub_pcb_closeup` contrast `216.6`, `apple_hub_exterior` `0.608%` clip with zero radial pinch, `apple_hub_pcb_brass_macro` contrast `205.4` & `tex_energy 3.91`).

| `v2.1.0` Macro: Granular Matte Black PCB, Deep Charcoal Granular LPDDR5/NAND vs Mirror Silicon Die & 3D Brass Traces | `v2.1.0` Macro: Granular Matte `U1` IC & Matte Olive-Green PCB vs Sintered Ferrite, Glossy MOV/PET/Kapton & Copper Busbar |
| :---: | :---: |
| ![v2.1.0 Apple PCB Granular & Mirror Die Macro](docs/images/v2_1/apple_hub_pcb_brass_macro.png) | ![v2.1.0 140W GaN Hub 6-Tier Reflectance Macro](docs/images/v2_1/hub_pcb_closeup.png) |
| **`v2.1.0` Isotropic Bead-Blasted Aluminum Unibody (`0.608%` clip, Zero Top Pinch)** | **`v2.1.0` M4-Class Open Internal Assembly (6-Tier Reflectance Separation)** |
| ![v2.1.0 Apple Unibody Exterior](docs/images/v2_1/apple_hub_exterior.png) | ![v2.1.0 Apple Internal Open](docs/images/v2_1/apple_hub_internal_open.png) |

---

## ✨ Also Included Since `v2.0.0` — Design Aesthetics Cognition, Apple Unibody & M4 Internals, 3D Exposed Brass PCB Traces & Everyday Craft Vessels

Elevates `product-ecad-mcad-studio` from pure mechanical correctness into **refined, poetic industrial design aesthetics** across both consumer electronics and non-electronic everyday craft objects:
- **Design Masters & Industrial Form Cognition** ([`assets/design_aesthetics_rules.json`](product-ecad-mcad-studio/assets/design_aesthetics_rules.json), [`references/industrial-design-aesthetics-and-apple-id.md`](product-ecad-mcad-studio/references/industrial-design-aesthetics-and-apple-id.md), [`references/everyday-objects-and-vessel-craft.md`](product-ecad-mcad-studio/references/everyday-objects-and-vessel-craft.md) & **12th Cortico Experience Card** [`design-aesthetics-apple-and-vessels.md`](product-ecad-mcad-studio/assets/experience_cards/design-aesthetics-apple-and-vessels.md), `348/350` tokens):
  - **Eliminating "Stiff Boxy Straight-Line" Forms**: Integrates **G2/G3 squircle curvature continuity** (`|x/a|^n + |y/b|^n = 1`, `n = 4.2–5.0`), 3-tier chamfer hierarchy (`R1` primary silhouette -> `R2` secondary bezel -> `R3` tactile micro-bevel), continuous highlight flow, Golden Ratio / $\sqrt{2}$ proportions, and the design philosophies of **Sori Yanagi (柳宗理)**, **Kenya Hara (原研哉)**, **Naoto Fukasawa (深泽直人)**, **Oki Sato / nendo (佐藤大)**, and Dieter Rams.
  - **Apple Design Language & Mac mini M4-Class Internal Architecture** ([`scripts/3d_scripts/build_apple_style_compute_hub.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_apple_style_compute_hub.py)): Seamless single-billet `127 × 127 × 48 mm` bead-blasted silver aluminum G2/G3 squircle unibody (zero exposed front screws, 360° recessed matte-black floating thermal shadow plinth, flush pill USB-C cutouts, 3.5 mm audio jack, pinpoint white LED) housing a symmetric matte-black rounded PCB, multi-die Silicon SoC + LPDDR5 dies, central 36-blade centrifugal blower, bare-copper fin-stack heatsink, removable screwed NVMe SSD with 10 gold edge fingers, and black folded FPC + stainless B2B bracket (`stackup_check.py`: **`0 errors / 0 warnings`**, `0` bare boxes).
  - **Macro PCB Exposed 3D Brass/Copper Surface Traces & ENIG Contacts** (`pcb_texture_gen.py` + `fine_package_builder.py`): Adds physical `0.055 mm` 3D raised beveled metallic brass/ENIG surface traces (`Metallic = 1.0`, teardrop end-caps, solder-mask clearance moats) and physical 3D raised ENIG contact/test pads on matte-black PCBs.
  - **Non-Electronic Everyday Vessels Craft Suite** ([`scripts/3d_scripts/build_everyday_vessels.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_everyday_vessels.py)): 5 variable-thickness Catmull-Rom spline-lathed everyday objects — **Cup (水杯)** celadon-sage matte ceramic + spun titanium lip, **Pot (锅)** tri-ply brushed 304 steel + copper belly + domed lid + turned brass finial, **Bowl (碗)** Wabi-Sabi iron-speckled cream stoneware glaze + unglazed terracotta *kodai* foot, **Ladle (瓢)** Yanagi brushed steel/copper scoop + oiled American walnut handle, and **Basin (盆)** ribbed charcoal-basalt stoneware basin — verified 100% uncropped with zero collision.
- **Blender 5.3.1 Two-Round VIGA Critic QA (`docs/images/v2_0/`, `1600×1200` Cycles)**: All 5 renders verified (`apple_hub_exterior` contrast `187.1` / `0.728%` clip; `apple_hub_pcb_brass_macro` contrast `150.9` / `0.014%` clip; `vessels_family_hero` contrast `193.8` / `1.703%` clip).

| `v2.0.0` Apple-Class Unibody Monolith (G2/G3 Squircle & 360° Floating Plinth) | `v2.0.0` M4-Class Internal Architecture (Symmetric Matte-Black PCB, Blower & Copper Fins) |
| :---: | :---: |
| ![Apple-Class Unibody Exterior v2.0.0](docs/images/v2_0/apple_hub_exterior.png) | ![Apple-Class Internal Architecture v2.0.0](docs/images/v2_0/apple_hub_internal_open.png) |
| **`v2.0.0` Macro PCB 3D Raised Brass Traces, Teardrop Pads & Multi-Die SoC (`0.014%` clip)** | **`v2.0.0` Everyday Craft Vessels Family (`水杯 · 锅 · 碗 · 瓢 · 盆`, Zero Collision)** |
| ![PCB 3D Brass Traces Macro v2.0.0](docs/images/v2_0/apple_hub_pcb_brass_macro.png) | ![Everyday Vessels Family Hero v2.0.0](docs/images/v2_0/vessels_family_hero.png) |

| `v2.0.0` Vessels Craft Material Close-Up (Wabi-Sabi Iron-Speckled Glaze, Raw Clay Foot & Spun Steel/Copper) |
| :---: |
| ![Everyday Vessels Craft Close-Up v2.0.0](docs/images/v2_0/vessels_craft_closeup.png) |

---

## 🎬 Also Included Since `v1.7.0` — Heavy Industrial CMF Weight, Authentic Electronics Color Science & Chiaroscuro Storytelling Lighting

Trained with **RAL / OKLCH 60-30-10 CMF standards**, **Taiyo LPI solder-mask optical translucency**, **precision machining catchlights**, and **VIGA / BlenderGym closed-loop visual self-critique** to elevate hardware renders from flat CG catalogs into heavy, moody, Leica/Apple-grade industrial photography:
- **Industrial CMF & Authentic Electronics Color Database** ([`assets/cmf_ral_palettes.json`](product-ecad-mcad-studio/assets/cmf_ral_palettes.json)) + [`references/cmf-color-and-cinematic-lookdev.md`](product-ecad-mcad-studio/references/cmf-color-and-cinematic-lookdev.md) + **11th Cortico Experience Card** ([`cmf-weight-and-storytelling-light.md`](product-ecad-mcad-studio/assets/experience_cards/cmf-weight-and-storytelling-light.md), `335/350` tokens):
  - **Authentic Electronics Hues**: Replaced candy-green PCBs & pastel polymers with deep **Taiyo olive-emerald FR-4** (`bare 8,30,17` / `pour 15,48,26` / `trace 26,70,36`, `Subsurface Weight = 0.05`), deep cobalt MOV (`14D471K`), muted industrial ochre MKP-X2, Nichicon midnight-navy electrolytics, rich amber Kapton tape, heavy reddish-amber C1100 copper, and matte charcoal IC epoxy (`Specular IOR Level = 0.25`).
  - **Heavy CNC Tactile Weight**: Space-Black bead-blasted hard-anodized chassis (`RAL 7021`), `0.5 mm` recessed shadow parting-line grooves, `C0.35 mm` diamond-cut raw-silver perimeter catchlight bevels, countersunk M2.5 hex-socket screws, deep machined side flutes, and signature `RAL 2004` functional orange button collar (`60-30-10` accent).
  - **Storytelling Chiaroscuro Rig (`export_scene.py` `mood="cinematic_dark"`)**: Low grazing `4500K` warm raking strip key (`spread 44°`) + physical **Black Negative-Fill Flag** (`Studio_NegFill_Flag`, invisible to camera) + dual-angle anti-glare `7200K` cool steel-blue rim kicker + dark matte basalt slate bench + `70–82 mm` telephoto compression + physical camera Depth of Field (`f/7.1–f/11`).
- **Blender 5.3.1 Visual & Quantitative QA (`docs/images/v1_7/`, 3 VIGA Critic Rounds, `1600×1200` Cycles)**: All 6 renders `0.009%–0.179%` highlight clip (`0` bare boxes, `0` wall clipping), `hub_pcb_closeup` contrast `175.6`, `hub_half_section` contrast `129.0` (`0.009%` clip).

| `v1.7.0` Space-Black 140W GaN Hub (82mm Telephoto · `0.011%` clip) | `v1.7.0` Open Internal PCBA (Taiyo Olive-Emerald · `0.179%` clip) |
| :---: | :---: |
| ![140W GaN Hub Exterior v1.7.0](docs/images/v1_7/hub_exterior.png) | ![140W GaN Hub Internal Open v1.7.0](docs/images/v1_7/hub_internal_open.png) |
| **`v1.7.0` Leica Macro Close-Up (78mm DoF · Contrast `175.6` · `0.011%` clip)** | **`v1.7.0` Chiaroscuro Half-Section Cutaway (FR-4 Edges · `0.009%` clip)** |
| ![140W GaN Hub PCB Macro v1.7.0](docs/images/v1_7/hub_pcb_closeup.png) | ![140W GaN Hub Half Section v1.7.0](docs/images/v1_7/hub_half_section.png) |
| **`v1.7.0` Authentic-Color Micro PCB Atlas (`36` Parts · `0.013%` clip)** | **`v1.7.0` Moody Macro Thermal, Fan & Populated Shell Atlas (`0.014%` clip)** |
| ![Micro PCB Atlas v1.7.0](docs/images/v1_7/micro_pcb_atlas.png) | ![Macro Thermal & Mesh Atlas v1.7.0](docs/images/v1_7/macro_thermal_mesh_atlas.png) |

---

## 🏆 Also Included Since `v1.6.0` — Industrial 4-Map PBR PCBs, Zero-Clipping Hard Containment, Zero-Sticker Alpha Stencils & 140W GaN Smart Hub Showcase

Upgrades electronic realism from "green board + plastic blocks" to **production-grade industrial PCBA + zero-clipping enclosed product engineering**:
- **4-Map PBR Industrial PCB Generator (`pcb_texture_gen.py` + `build_realistic_pcb_board`)**: Generates UV-aligned `basecolor` + `metallic` (`Metallic=1.0` ENIG/HASL pads, stitched gold vias & fiducials) + `roughness` + `bump` (35 µm raised copper trace & FR-4 fiberglass weave relief) maps with partitioned copper pours and 45° Manhattan traces for *any* board, paired with authentic **woven tan-amber FR-4 fiberglass cut perimeter edges**.
- **RGBA Alpha-Stencil Markings & Component Geometry Overhaul**: Eliminated all pasted rectangular sticker borders via transparent-background RGBA stencils (`texture_gen.py` + `FineMaterialBank.get_textured_label(alpha_stencil=True)`). Rebuilt `mov_disc` (true flat beveled pancake disc + dipped leg boots + `14D471K`), `buzzer` (sharp matte drum + recessed brass piezo disc), `em_relay` (deep Songle blue PBT + direct white silkscreen), `fuse_clips` (transparent borosilicate glass tube revealing internal filament + forked brass spring clips), `shielded_smd_inductor` (carbonyl-iron `150` body), `screw_terminal` (recessed Phillips slots), `fpc_zif`, and `extruded_alu_section` (real populated PCB inside extruded shell). Fixed curved-wall-only auto-smooth and enforced strict `bbox_mm` scaling in `heatsink`, `cm_choke`, and `transformer_ee16` so compact products never clip walls.
- **Hard Enclosure Containment & 3D Self-Architecture (`stackup_check.py` + `enclosure-containment-and-3d-layout.md` + 10th Cortico Card `342/350` tokens)**: Automatically derives inner cavity bounds from `enclosure_outer_mm` + `wall_thickness_mm`, blocks `enclosure_wall_clipping`, `pcb_underside_clipping` (`>=1.5 mm` standoff), `enclosure_overflow`, `port_cutout_misaligned`, and `enclosure_structures` (ribs/rails/bosses) interference.
- **Complete Enclosed Reference Product (`scripts/3d_scripts/build_smart_power_hub.py`)**: `114 × 74 × 32 mm` **140W GaN Smart Desktop Power & USB-C Hub** (`38` components, `2` PCBs with double-sided SMT & orthogonal OLED UI daughterboard, CNC anodized extruded chassis + machined front/rear cutouts) verified `0 errors / 0 warnings / 0 bare boxes / 0 wall clipping` in Blender 5.3.1 (`1600×1200` Cycles).

| 140W GaN Hub Exterior (CNC Cutouts & OLED · `0.004%` clip) | Open Internal Assembly (38 Parts · `0` Bare Boxes · `0` Clipping) |
| :---: | :---: |
| ![140W GaN Hub Exterior v1.6.0](docs/images/v1_6/hub_exterior.png) | ![140W GaN Hub Internal Open v1.6.0](docs/images/v1_6/hub_internal_open.png) |
| **4-Map ENIG PCB Macro (Copper Traces, Vias, Toroid, EE16 & Fins)** | **Half-Section Cutaway (FR-4 Cut Edges & Zero Wall Clipping)** |
| ![140W GaN Hub PCB Macro v1.6.0](docs/images/v1_6/hub_pcb_closeup.png) | ![140W GaN Hub Half Section v1.6.0](docs/images/v1_6/hub_half_section.png) |
| **`v1.6.0` Upgraded Micro PCB Atlas (`36` Parts · FR-4 Edges · Zero Stickers)** | **`v1.6.0` Upgraded Macro Thermal, Fan & Populated Extruded Shell Atlas** |
| ![Micro PCB Atlas v1.6.0](docs/images/v1_6/micro_pcb_atlas.png) | ![Macro Thermal & Mesh Atlas v1.6.0](docs/images/v1_6/macro_thermal_mesh_atlas.png) |

---

## 💎 Also Included Since `v1.5.0` — Anti-Plastic Physically Based Electronics Shaders, OpenPBR F82 & CC0 Studio HDRI + AgX Lighting

Eliminates flat CG "plastic look" and washed-out lighting by integrating measured physical constants (`AntonPalmqvist/physically-based-api`, **CC0-1.0**), **OpenPBR Surface** (`Apache-2.0`) layered energy conservation, **ShaderAgent** & **video-to-blender** (**MIT**) procedural shader/AgX calibration rules, and **Poly Haven CC0** studio HDRIs:
- **CC0 Physical Material & Light Database** ([`assets/pbr_physical_table.json`](product-ecad-mcad-studio/assets/pbr_physical_table.json), 20 metals with linear sRGB + OpenPBR F82 grazing tint, 18 dielectrics with measured IOR, 14 electronics shader presets, 5 studio CCT presets) + [`references/pbr-materials-and-shaders.md`](product-ecad-mcad-studio/references/pbr-materials-and-shaders.md) + [`references/lighting-and-agx-lookdev.md`](product-ecad-mcad-studio/references/lighting-and-agx-lookdev.md) + **9th Cortico Experience Card** ([`photoreal-pbr-and-agx-lighting.md`](product-ecad-mcad-studio/assets/experience_cards/photoreal-pbr-and-agx-lighting.md), `342/350` tokens).
- **Procedural Anti-Plastic Shader Engine (`FineMaterialBank`)**: Replaces all flat scalar BSDFs with Object-space multi-scale `Noise` micro-roughness & micro-`Bump`, OpenPBR F82 metallic `Specular Tint` (warm-champagne Nickel/Steel, pinkish-orange bare & amber-coated enameled Copper, anisotropic brushed Aluminum, rippled SAC305 Solder, true ENIG Gold), attenuated `Specular IOR Level` (`0.28–0.36`) + mineral sandblast grain on matte IC epoxy/ferrite/rubber, Cycles crevice `Ambient Occlusion`, and `ShaderNodeBevel` micro-edge glints.
- **CC0 Studio HDRI + Natural AgX Lighting Rig**: Extended [`scripts/fetch_pbr_material.py`](product-ecad-mcad-studio/scripts/fetch_pbr_material.py) with `--type hdri` (Poly Haven CC0 `.exr`/`.hdr` download & magic validation) and upgraded `export_scene.py` + `build_component_atlas_demo.py` with tilted studio HDRI reflection control (plus offline procedural HDR softbox dome fallback), off-axis shaped `RECTANGLE` `AREA` lights (`spread 54°–68°`), `"AgX - Medium High Contrast"`, and `glossy_bounces = 6`.
- **Blender 5.3.1 Visual & Quantitative QA (`1600×1200` Cycles 56 spp, 3 Critic rounds)**: `micro_pcb_atlas.png` clipped white `0.138%` / contrast `94.9`; `macro_thermal_mesh_atlas.png` clipped white `0.112%` / contrast `130.7` (more than `2×` v1.2.0).

| `v1.5.0` Photoreal Micro PCB Atlas (CC0 HDRI + OpenPBR F82 + Micro-Grain) | `v1.5.0` Photoreal Macro Thermal, Fan & 4 True Mesh Atlas |
| :---: | :---: |
| ![Micro PCB Atlas v1.5.0](docs/images/v1_5/micro_pcb_atlas.png) | ![Macro Thermal & Mesh Atlas v1.5.0](docs/images/v1_5/macro_thermal_mesh_atlas.png) |

---

## 🚀 Also Included in `v1.4.0` — 4-Domain Electronics Integration Architecture, Deterministic `integration_audit.py` & High-Density 3D Co-Integration

- **4-Domain Integration Principles & 3D Co-Integration Guide** ([`references/integration-architecture.md`](product-ecad-mcad-studio/references/integration-architecture.md)) + **8th Cortico `<=350`-Token Experience Card** ([`integration-density-and-guardrails.md`](product-ecad-mcad-studio/assets/experience_cards/integration-density-and-guardrails.md), `330/350` tokens):
  - **Architecture & Decoupling Red Lines**: Balances **Functional × Physical × Interconnect** integration across 4 quantifiable metrics, enforces HW/SW partition & interface baseline freeze (`N1` duplicate ID, `N2` direction conflict, `N3` illegal direction, `N5` missing voltage domain, `N7` phantom ref), and defines the **4 stop-integrating decoupling boundaries** (frequent spec churn, mandatory 2nd-source, safety-critical isolation per ISO 26262 / IPC-2221 HV-LV, saturated thermal paths).
  - **Power Tree DAG & Interconnect Priority**: Audits power trees as a Directed Acyclic Graph (`PW7` phantom upstream, `PW8` power/enable cycle, `PW9` dangling rail, `PW13/PW14` sequencing conflicts, `PW16` voltage-chain mismatch), locks stackup & continuous return planes *before* routing density (IPC-2141 / IPC-2226), and compares Board / SoC / SiP / 2.5D / 3D thermal & rework trade-offs.
  - **7 High-Density 3D Co-Integration Patterns**: Actionable MCAD/Blender modeling recipes for **double-sided SMT** (bottom under-BGA MLCC decoupling), **stacked sandwich/mezzanine B2B PCBs**, **rigid-flex & origami FPC folds**, **orthogonal slotted multi-boards**, **L/U-shaped PCB & L-battery macro-island nesting**, **EMI-shield-to-midframe thermal bridges**, and **front-loaded DFT test-point columns**.
  - **Thermal, DFT, Derating & WCCA Iron Rules**: Strict **tri-state audit** (`pass` / `fail` / `warn` / `not_evaluated` — missing input != pass, never fill `0`), `D4/D12` derating guards, `S>=8` mandatory FMEA closure (`F13/F14`), and `W8/W9/W14/W17` WCCA checks.
- **Zero-Dependency Auditor & High-Density Stackup Upgrades**:
  - New [`scripts/integration_audit.py`](product-ecad-mcad-studio/scripts/integration_audit.py) (`audit` & `metrics` CLI) executing all 4-domain gates + volumetric packing ratio & PCB fill metrics.
  - Enhanced [`scripts/stackup_check.py`](product-ecad-mcad-studio/scripts/stackup_check.py) with `integration_metrics`, `thermal_coupling`, `decoupling_distance` (supporting under-IC bottom MLCCs), and `dft_access_blocked` vertical probe-column checks.

## 📱 Also Included Since `v1.3.0` — Consumer Electronics KB, 3 Domain Cards & `compare_specs.py`

- **Verified Consumer Electronics Hardware KB** ([`consumer_gadgets_kb.json`](product-ecad-mcad-studio/assets/electronics_kb/consumer_gadgets_kb.json), safely extracted via static read-only `pickletools` from `zyovo-0829/GadgetGuide_AI-`, MIT) covering 6 flagship smartphone & laptop envelopes (`iPhone 15 Pro / 16 Pro / 16 Pro Max`, `MacBook Air 13" M3 / M4`, `MacBook Pro 14" M4`), paired with 2 new domain cards ([`smartphone_flagship.json`](product-ecad-mcad-studio/assets/domain_cards/smartphone_flagship.json), [`laptop_ultrabook.json`](product-ecad-mcad-studio/assets/domain_cards/laptop_ultrabook.json)), [`references/consumer-electronics-specs.md`](product-ecad-mcad-studio/references/consumer-electronics-specs.md), 7th Cortico Experience Card (`326/350` tokens), and stdlib [`scripts/compare_specs.py`](product-ecad-mcad-studio/scripts/compare_specs.py) with `unverified_not_in_kb` anti-hallucination guard.

---

## ✨ New in `v1.2.0` — 8-Domain Visual Anatomy Atlas, Bundled OSHWHub Gallery & Micro/Macro/Mesh Builders

Distilled from **52 visually audited real hardware photos & engineering design drawings** ([OSHWHub / 立创开源硬件平台](https://oshwhub.com/) + Wikimedia Commons open-license macros) using Cortico Self-Evolution (`evo` ledger + `<=350`-token Experience Cards):
- **38 Curated Reference Photos & OSHWHub Design Drawings Bundled Inside Skill** (`assets/reference_gallery/`, `3.61 MB`, indexed by `gallery_index.json`): covers all 8 hardware domains (13 electronic component sub-families, PCB/FPC/shield cans, displays/SIM trays, extruded aluminum enclosures & `13.0×6.1 mm` cutout tolerances, fans/heatsinks/meshes, multi-lens cameras, and modular OSHWHub schematics/PCB/CAD drawings).
- **6 Cortico `<=350`-Token Visual Experience Cards** (`assets/experience_cards/`, `291–344` tokens each) + [`references/visual-anatomy-atlas.md`](product-ecad-mcad-studio/references/visual-anatomy-atlas.md).
- **21 New Micro + Macro + True Through-Cut Mesh Builders** (`fine_extended_builder.py` + `build_component_atlas_demo.py`): concave SMD solder menisci, white-alumina resistors, tantalum, V-chip electrolytics, SOT-23, QFN-24, 3225 crystal, USB-C 16P hollow shell, FPC ZIF, tactile switch, SONGLE relay, 6-hole flat RF EMI shield can, 2-hole copper busbar, **9-blade cambered twisted-airfoil axial fan**, **36-blade centrifugal blower + copper fins**, **4 true through-cut mesh topologies** (honeycomb, concentric wire guard, `-42°` angled louver, 60° staggered circular speaker mesh), copper heatpipe fin-stack, VCM camera + amber FPC, Qi spiral coil, coin motor, and split-extruded aluminum cutaway.

| Micro PCB Component Atlas (`28` parts · `301` objects · `0` bare boxes) | Macro Thermal, Airfoil Fan & 4 True Mesh Atlas (`11` assemblies · `145` objects) |
| :---: | :---: |
| ![Micro PCB Atlas v1.2.0](docs/images/v1_2/micro_pcb_atlas.png) | ![Macro Thermal & Mesh Atlas v1.2.0](docs/images/v1_2/macro_thermal_mesh_atlas.png) |

---

## 🔥 Reference Showcase (v1.1.0): 2100W Standard Induction Cooker (`visible_bare_box_count = 0`)

Built end-to-end by [`build_induction_cooker.py`](product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py) in **Blender 5.3.1** (`280 × 350 × 62 mm`, **487 objects** across 8 collections, **1600×1200** Cycles renders) and verified by [`stackup_check.py`](product-ecad-mcad-studio/scripts/stackup_check.py) (**35 components + 2 PCBs · 0 collisions · 0 warnings · 0 visible bare boxes**):

| Exterior CMF Studio Render | Open-Top Internal Engineering View |
| :---: | :---: |
| ![Exterior Render](docs/images/v1_1/exterior.png) | ![Internal Overview](docs/images/v1_1/internal_overview.png) |
| **PCB Macro Close-Up (SMD Silver Caps, QFP/SOIC/TO-220 Leads, 12 Fins & Silkscreen)** | **Z-Axis Exploded Assembly View** |
| ![PCB Macro Close-Up](docs/images/v1_1/pcb_closeup.png) | ![Exploded Assembly View](docs/images/v1_1/exploded.png) |

<details>
<summary><b>Inspect all 6 modeled collections & 9 mandatory internal subsystems</b></summary>

1. **`01_Enclosure_Shell`**: Hollowed flame-retardant PP/ABS lower chassis (non-metallic to prevent stray eddy-current heating), brushed metallic perimeter bezel, 4 rubber anti-slip feet, concentric bottom fan intake grille, rear exhaust louvers, internal PCB standoffs, and AC cord strain-relief grommet.
2. **`02_Ceramic_Top_Panel`**: `280 × 350 × 4 mm` black microcrystalline ceramic glass plate, perimeter silicone seal, silk-screened cooking-zone rings & crosshairs, capacitive touch icons, and glowing red 7-segment `2100` LED display readout.
3. **`03_Magnetic_Excitation_Coil`**: 16-turn multi-strand Litz copper excitation coil + twin copper lead tails, high-temperature PBT/Bakelite coil tray (`HDT > 180 °C`, UL94 V-0) with 4 collision-free pillars, **8 radial soft-magnetic Mn-Zn ferrite flux-concentrator bars** (replacing the common NdFeB permanent-magnet misconception), and a spring-loaded central pan-bottom NTC thermistor touching the ceramic glass underside.
4. **`04_Main_Power_PCB`** (`136 × 200 × 1.6 mm`): Divided by an HV/LV isolation boundary carrying AC terminal (`J_AC`), 15A ceramic fuse (`F1`), MOV surge varistor (`RV1`), X2 safety film capacitor (`C1`), common-mode EMI choke (`LF1`), current transformer (`CT1`), GBU2510 bridge rectifier (`BD1`) & TO-247 IGBT (`Q1`) bolted flush to the heatsink via thermal pads, DC choke (`L1`), 5µF/400V DC-link MKP cap (`C2`), 0.3µF/1200V resonant MKP cap (`C3`), M4 brass coil posts, auxiliary SMPS (`VIPer12A` + EE16 transformer + electrolytic caps placed `42 mm` away from the heatsink), Main MCU (`U1`), LM339 quad comparator (`U2`), gate driver, piezo buzzer (`BZ1`), and JST headers.
5. **`05_Thermal_Airflow`**: `96 × 34 × 23 mm` AL6063 extruded 7-fin aluminum heatsink aligned parallel to airflow, `100 × 100 × 18 mm` 7-blade 18V DC brushless axial cooling fan, and dual airflow guide baffles.
6. **`06_UI_Control_Board`**: `170 × 34 × 1.6 mm` front capacitive-touch & 4-digit LED display daughterboard, 4 brass touch springs, and smooth-bend UI & fan wire harnesses.

</details>

---

## 📦 Download Packages & Quick Install

### 1. Pre-Packaged Distribution Releases (`v3.0.0`)

Both packages contain the exact same **129 pure open-standard files** inside `product-ecad-mcad-studio/` (including 20 progressive references, 10-family mechanical kinematics KB, industrial design aesthetics rules, RAL/OKLCH CMF palette table, 6-tier reflectance CC0 physical PBR table, 3 domain cards, verified consumer electronics KB, 38 curated visually-audited reference images & OSHWHub design drawings, 15 Cortico `<=350`-token Experience Cards, and 35 stdlib/Blender scripts including `exploded_view_engine.py`; zero `__pycache__`, zero client-private manifests, verified `✅ Skill is valid!` by `skill-creator`):

| Package | Format & Best Use | Direct Download | Size & SHA-256 |
|---|---|---|---|
| **`product-ecad-mcad-studio.skill`** | Standard `.skill` archive for direct import in Agent Skills-compatible tools | [Download `.skill`](https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio.skill) | `4,121,097 B` (`3.93 MB`) · `17de1db3...ea84` |
| **`product-ecad-mcad-studio.zip`** | Universal `.zip` mirror for instant extraction on Windows / macOS / Linux | [Download `.zip`](https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio.zip) | `4,121,097 B` (`3.93 MB`) · `17de1db3...ea84` |
| **`product-ecad-mcad-studio-v3.0.0-renders.zip`** | Full `1600×1200` Cycles `v3.0.0` mechanical & exploded-view render pack (`6` PNGs) | [Download Renders `.zip`](https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio-v3.0.0-renders.zip) | `11,493,198 B` (`10.96 MB`) · `a988715c...3a21` |

Full SHA-256 checksum (identical for `.skill` and `.zip`):
```text
17de1db38397b8af441989fe9af7b71d7762efe8533087771bc0d3f5ed63ea84
```

### 2. One-Line Quick Install

#### Option A — Install into Google Antigravity

- **Windows (PowerShell — Global User Scope)**:
  ```powershell
  Invoke-WebRequest "https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio.zip" -OutFile "$env:TEMP\product-ecad-mcad-studio.zip"
  Expand-Archive "$env:TEMP\product-ecad-mcad-studio.zip" -DestinationPath "$env:USERPROFILE\.gemini\config\skills" -Force
  ```
- **Windows (PowerShell — Current Workspace Scope)**:
  ```powershell
  Expand-Archive "$env:TEMP\product-ecad-mcad-studio.zip" -DestinationPath ".\.agents\skills" -Force
  ```
- **macOS / Linux (Bash — Global User Scope)**:
  ```bash
  curl -fsSL -o /tmp/product-ecad-mcad-studio.zip \
    "https://github.com/lyc00712/product-ecad-mcad-studio/releases/download/v3.0.0/product-ecad-mcad-studio.zip"
  mkdir -p ~/.gemini/config/skills && unzip -o /tmp/product-ecad-mcad-studio.zip -d ~/.gemini/config/skills
  ```

#### Option B — Install into Claude Code / Codex / Gemini CLI / Cursor

Extract `product-ecad-mcad-studio.zip` directly into your agent's skills root (so `SKILL.md` sits at `<skills-root>/product-ecad-mcad-studio/SKILL.md`):

| Coding Agent / Runtime | User Global Skills Directory | Project / Workspace Directory |
|---|---|---|
| **Google Antigravity** | `~/.gemini/config/skills/` | `<workspace>/.agents/skills/` |
| **Cross-runtime standard** (Codex, Gemini CLI, Copilot CLI) | `~/.agents/skills/` | `<repo>/.agents/skills/` |
| **Claude Code** | `~/.claude/skills/` | `<repo>/.claude/skills/` |
| **Cursor** | `~/.cursor/skills/` | `<repo>/.cursor/skills/` |

```bash
# Example: Install into cross-runtime ~/.agents/skills/ and Claude Code ~/.claude/skills/
mkdir -p ~/.agents/skills ~/.claude/skills
unzip -o /tmp/product-ecad-mcad-studio.zip -d ~/.agents/skills
unzip -o /tmp/product-ecad-mcad-studio.zip -d ~/.claude/skills
```

#### Option C — Install from Source (`git clone`)

```bash
git clone https://github.com/lyc00712/product-ecad-mcad-studio.git
cp -r product-ecad-mcad-studio/product-ecad-mcad-studio ~/.gemini/config/skills/
```

### 3. Verify Installation & Optional Enhancements

```bash
# Zero third-party Python dependencies required for core scripts:
python ~/.gemini/config/skills/product-ecad-mcad-studio/scripts/search_parts.py --help
python ~/.gemini/config/skills/product-ecad-mcad-studio/scripts/stackup_check.py --help
```

- **Optional Python integrations** (skill degrades safely when absent):
  ```bash
  pip install circuit-agent-client ecadlib codetocad kicad-python jsonschema
  ```
- **Optional MCP servers** (used automatically when connected in host client):
  - **PartReel MCP**: `https://mcp.partreel.com/mcp` (no API key)
  - **MCP for Blender**: `uvx mcp-for-blender install-addon` -> enable `Interface: MCP for Blender` in Blender -> Sidebar (`N`) -> **Start MCP Server**
- **Optional Desktop CLIs**: Blender 4.x / 5.2 LTS / 5.3+ (`blender -b --python ...`), KiCad 9+ (`kicad-cli`).

See [INSTALL.md](INSTALL.md) for complete setup instructions.

---

## 🔄 End-to-End Engineering Workflow (`P0 – P6`)

```text
P0 Scope & Software      Confirm Level A (Concept) / B (Engineering) / C (Manufacturing) & MCAD/DCC targets
        │                Auto-corrects software typos (e.g. "blander" → Blender)
        ▼
P1 Function & Physics    Build Function → Subsystem → Component Category tree; load assets/domain_cards/*.json
        │                Audit and immediately correct physics violations before modeling
        ▼
P2 Sourcing & Provenance Local KB (kb_store.py) → PartReel API (search_parts.py) / ecadlib → Datasheet fallback
        │                Normalize via normalize_part.py (mm units, part_domain isolation, provenance gate)
        ▼
P3 Deterministic Circuit Synthesize via CircuitAgent (circuit_bridge.py) or confirmed manufacturer reference
        │                Validate netlist.schema.json (unique refs, valid endpoints, complete GND, unmatched split)
        ▼
P4 Cavity & Stackup Gate Split CMF enclosures, apply KiCad Y-flip & side orientation, run stackup_check.py (6 gates)
        │
        ▼
P5 ECAD ↔ MCAD Handoff   Run kicad_export.py for STEP/BOM (or explicit proxy 3D board spec when KiCad is absent)
        │
        ▼
P6 Verified Delivery     Native (.blend/.3dm/.step) + GLB + Exterior / Cutaway / Open / Exploded renders + BOM
```

---

## 🛠️ Bundled Standalone Scripts (Zero Third-Party Dependencies)

Every script under `product-ecad-mcad-studio/scripts/` supports `--help` and runs purely on Python 3.9+ stdlib (`3d_scripts/` uses Blender's bundled `bpy` when executed inside Blender, while `--help` and `--export-layout-json` also work under standard host Python):

| Script | Purpose | Quick Example |
|---|---|---|
| `scripts/search_parts.py` | Live PartReel REST API (`parts.json` / `parts/{id}.json`), local disk cache, 3D URL presence check, asset download (`CC-BY-4.0`) | `python scripts/search_parts.py get usb_c_16p` |
| `scripts/normalize_part.py` | Multi-source normalization to `part.schema.json`, `mm/cm/m/mil/in` conversion, provenance gate, `proxy_3d` & attribution tagging | `python scripts/normalize_part.py --input raw.json --export-unit m --strict` |
| `scripts/kb_store.py` | Local component KB (`./.part_kb/` default, `--dir` configurable) CRUD, domain-filtered search, traceable BOM export (MD/CSV/JSON) | `python scripts/kb_store.py export-bom --format md` |
| `scripts/circuit_bridge.py` | `circuit-agent-client` wrapper with safe degradation + strict `netlist.schema.json` & semantic validator (`unmatched` vs `not_requested`) | `python scripts/circuit_bridge.py validate netlist.json` |
| `scripts/integration_audit.py` | Tri-state 4-domain integration gate (Interface N1–N7, Power Tree DAG PW7–PW16, SI/PI stackup, Derating/FMEA/WCCA, decoupling red lines) + 3D packing metrics | `python scripts/integration_audit.py audit spec.json --strict` |
| `scripts/compare_specs.py` | Grounded consumer-electronics KB lookup & multi-product Markdown table comparison with `unverified_not_in_kb` anti-hallucination guard | `python scripts/compare_specs.py compare "iPhone 15 Pro" "iPhone 16 Pro"` |
| `scripts/stackup_check.py` | Pure-Python physical & high-density verifier: 3D AABB collision, KiCad Y-flip (`y_3d = -y_kicad`), PCB seating, thermal keep-out/coupling, decoupling proximity, DFT probe-column access, HV/LV gap, coil Z-clearance & packing metrics | `python scripts/stackup_check.py layout.json` |
| `scripts/kicad_export.py` | Probes `kicad-cli` via `shutil.which` + checks `kicad-python` IPC API; exports STEP/BOM or emits explicit proxy 3D board spec | `python scripts/kicad_export.py probe` |
| `scripts/3d_scripts/build_induction_cooker.py` | Parametric Blender `bpy` builder for standard `280×350×62 mm` induction cooker (runs via headless CLI, live Blender MCP, or Blender UI) | `blender -b --python scripts/3d_scripts/build_induction_cooker.py -- --output ./out --render --export-glb` |
| `scripts/3d_scripts/export_scene.py` | Blender 4.x / 5.x compatible GLB export, studio lighting, non-destructive half-section cutaway, and exploded-view rendering helpers | `blender -b --python scripts/3d_scripts/export_scene.py -- --help` |

---

## 🔌 Verified ECAD Platforms & Disambiguation

| Platform / Ecosystem | Verified Behavior & Rules |
|---|---|
| **PartReel** | Public key-free REST API (`https://partreel.com/api/v1/parts.json` & `/parts/{id}.json`, `21,668+` parts); optional MCP `https://mcp.partreel.com/mcp`. Checks for 2D-only items before downloading; records mandatory `"PartReel"` (`CC-BY-4.0`) attribution. |
| **CircuitAgent** | GitHub `mo9652962-ai/circuit-agent` / PyPI `circuit-agent-client` (alpha). LLM picks verified CircuitBlocks & parameters only; deterministic code builds netlists. Clearly separates `unmatched` (reported to user as gaps) from `not_requested`. |
| **ecadlib** | PyPI `ecadlib` (MIT): BOM triage, IPC-7351B land patterns, symbol pin conventions (inputs left / outputs right / power top / ground bottom), STEP augmentation, lifecycle checks; uncertain parts flagged `hold_for_review`. |
| **OpenParts Disambiguation** | Strictly isolates **OpenPartsLibrary** (FreeCAD *mechanical* fasteners), **openparts.nexiondev.com** (OpenSCAD directory), and **Seeed OPL** (PCBA *electronic* library) via `part_domain` (`electronic` / `electromechanical` / `mechanical`). |
| **CodeToCAD** | PyPI `codetocad`: single Python script dispatched to Blender/Fusion/Onshape; probes backend first and falls back to native APIs. Raw float units default to meters/radians (supports `"5mm"`). |
| **KiCad 9+** | Prioritizes official `kicad-python` (**IPC API**) and headless `kicad-cli` (`.kicad_sch`/`.kicad_pcb`/`.kicad_sym`/`.kicad_mod`); legacy SWIG `pcbnew` is deprecated since KiCad 9.0. |

---

## 🖥️ Multi-Software 3D MCAD / DCC Adapters

| Modeling Track | Supported Software | Native API / Bridge | Cross-Tool Format |
|---|---|---|---|
| **Track A — Visual, CMF & Exploded Views** | **Blender** (auto-fixes `blander`), **Maya**, **3ds Max** | `bpy`, `maya.cmds`, `pymxs` / MAXScript | **GLB** (glTF 2.0), FBX |
| **Track B — Precision Solids & Tolerances** | **Rhino**, **SOLIDWORKS**, **Fusion 360**, **CATIA** | RhinoCommon / `rhinoscriptsyntax`, COM (`win32com.client`), `adsk.core`/`adsk.fusion`, `pycatia` / COM | **STEP** (AP214 / AP242), `.3dm` |

- **Hard Unit Contract**: Canonical internal unit = **`mm`**. Convert explicitly at API boundaries (`× 0.001` for Blender / SOLIDWORKS / CodeToCAD floats; `× 0.1` for Fusion 360 / Maya).
- **Hard KiCad Coordinate Transform**: `y_3d = -(y_kicad - board_origin_y)`; top components sit on `z_pcb_top` (`rot_x = 0°`), bottom components sit on `z_pcb_bottom` (`rot_x = 180°`).
- **Non-Destructive Editing**: Modifications to existing user CAD/3D files preserve all unrequested geometry, dimensions, scale, perspective, and orientation.

---

## 🛡️ Physics & Safety Guardrails

1. **Zero 3D Interference**: Pairwise AABB collision check with explicit `allowed_contacts` for thermal-pad mounting (e.g., IGBT/Bridge Rectifier against aluminum heatsink).
2. **PCB Seating Flushness**: Top/bottom components must seat within `≤ 0.5 mm` with zero FR-4 penetration.
3. **Thermal & Airflow**: Power semiconductors (`requires_heatsink: true`) within `≤ 1.0 mm` of heatsink; heat-sensitive electrolytic capacitors `≥ 15.0 mm` from heat sources; unobstructed fan -> finned heatsink -> exhaust path.
4. **High-Voltage Clearance & Creepage (IPC-2221 Baseline)**: Automated `≥ 6.0 mm` HV-to-LV keep-out check (`HV_AC`/`HV_DC`/`HV_SWITCH` vs `LV_*`).
5. **Magnetic Shielding & Anti-Eddy**: Excitation coil/ferrite assembly `≥ 16.0 mm` above main PCB; radial Mn-Zn ferrite flux guides; non-metallic bottom shell.
6. **Serviceability & Harness Routing**: Connector withdrawal clearance (`≥ 8–12 mm`) and wire bend radius (`≥ 5 × OD`).

---

## 📂 Repository Layout & Automated Verification

```text
.
├── product-ecad-mcad-studio/        # Pure, install-ready Open-Standard Skill package (17 files)
│   ├── SKILL.md                     # 128 lines (<500), 13.5 KB (<24 KB), open-standard YAML only
│   ├── assets/                      # part.schema.json, netlist.schema.json, domain_cards/induction_cooker.json
│   ├── references/                  # 5 progressive-disclosure reference guides
│   └── scripts/                     # 6 stdlib Python scripts + 2 Blender bpy scripts
├── dev_tests/
│   ├── validate_skill.py            # 33-check Open-Spec & package purity validator
│   └── test_scripts.py              # 17-case unit, physics, KiCad Y-flip & live PartReel API test suite
├── docs/images/                     # Rendered Blender 5.3.1 showcase PNGs
├── .github/workflows/validate.yml   # GitHub Actions CI running validate_skill.py & test_scripts.py
├── INSTALL.md                       # Detailed multi-agent installation guide
├── VALIDATION_REPORT.md             # Full benchmark & Blender verification report
└── LICENSE                          # MIT License
```

| Verification Suite | Status | Coverage |
|---|---|---|
| `python -B dev_tests/validate_skill.py` | **157 / 157 PASS** | Open-Spec frontmatter (`v5.0.0`), 103 lines / 22.9 KB, 31 references, 26 JSON schemas/KBs (incl. 24-category exploded architectures & v3.4 CMF systems), 61 curated gallery images (`<512 KB`), 26 Cortico `<=350`-token Experience Cards, 10 `<350`-line `model_sources` modules, all 52 scripts `py_compile` & `--help` exit `0` |
| `python -B dev_tests/test_scripts.py` | **35 / 35 PASS** | `v5.0.0` `industrial_cad_kit.py` & 7 realism layers, `v4.2.0` `class_a_surfacing_kit.py` & grounded shadow/Backfacing ghost shell, `v4.1.0` KeyShot pin-lighting & 4-layer imperfection kit (`photoreal_lookdev_kit.py`), `v4.0.0` 24-category exploded KB / `exploded_blueprint.py` / `complex_exploded_kit.py` / `tight_editorial`, `v3.4.0` ISO 60° internal/external threads & Torx T10, `v3.3.0` DFM/VDI/O-ring/EMC CLI, `v3.2.0` Japanese *Bunkaizu*, `v3.1.0` patent CPC sourcing, `v3.0.0` kinematics, `v2.1.0` 6-tier reflectance, `v2.0.0` aesthetics/vessels, live KiCad/PartReel/ambientCG/Poly Haven/`sourcing_hub` |
| GitHub Actions CI (`ubuntu-latest`) | **Passing** | Automatically verifies every push & pull request |
| Blender 5.3.1 Visual QA Verification | **100% PASS (`0` bare boxes, `0` wall clipping)** | `v5.0.0` Industrial-Grade OEM Exploded Views (`v4.1-R1 3.4` → `v4.1-R6 7.8` → `v4.2 8.5` → `v5.0 ~8.8/10`: Camera `141` meshes / `10` strata, Drill `185` meshes / `10` strata, EV Coupe `243` meshes / `9` strata; `96 spp`) + `v4.2`/`v4.1`/`v4.0` baselines + `v3.4.0` Field DAC (3/3 PASS) + `v3.3.0` IP67 Speaker (4/4 + 6-axis PASS) + `v3.2.0` kettle & diffuser (6/6 PASS) + `v3.1.0` ratchet & compass (6/6 PASS) |

---

## 📄 License, Attribution & Safety Notice

- **License**: Released under the **[MIT License](LICENSE)**.
- **Upstream Asset Attribution**: Electronic CAD files retrieved from [PartReel](https://partreel.com) are licensed under **CC-BY-4.0** and require attribution to `"PartReel"`.
- **High-Voltage Safety Notice**: Mains-powered and high-voltage designs (such as 220V AC / 1000V+ resonant induction cookers) at Concept or Engineering levels are intended for prototyping and structural validation only. Any Level C manufacturing release MUST undergo final creepage, clearance, dielectric isolation, and EMC certification review by a licensed electrical safety engineer (e.g., IEC 60335-2-9 / GB 4706.29 / IPC-2221).
