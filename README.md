<div align="center">

# Product ECAD-MCAD Studio

**A Cross-Agent Open-Standard Skill for End-to-End Industrial Product Design (ID), Electronics Sourcing & Netlist Validation (ECAD), and Parametric 3D Modeling (MCAD/DCC)**

[![Agent Skills Spec](https://img.shields.io/badge/Agent%20Skills-Open%20Spec-2563EB?style=flat-square)](https://agentskills.io/specification)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B%20stdlib-3776AB?style=flat-square)](https://www.python.org/)
[![Blender 4.x / 5.x](https://img.shields.io/badge/Blender-4.x%20%2F%205.3%20Verified-F5792A?style=flat-square)](product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py)
[![Validate Skill](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml/badge.svg)](https://github.com/lyc00712/product-ecad-mcad-studio/actions/workflows/validate.yml)

**English** | [简体中文](README_CN.md) · [Installation Guide](INSTALL.md) · [Validation Report](VALIDATION_REPORT.md) · [Releases (`v1.0.0`)](https://github.com/lyc00712/product-ecad-mcad-studio/releases)

</div>

---

## Showcase: Parametric 2100W Countertop Induction Cooker (`280 × 350 × 62 mm`)

Generated end-to-end by the bundled Blender script (`build_induction_cooker.py`) and verified mathematically by `stackup_check.py` (**28 components, 2 PCBs, 0 collisions, 0 seating errors, 0 thermal/HV keep-out violations**):

| Exterior CMF Render | Half-Section Internal Cutaway |
| :---: | :---: |
| ![Exterior Render](docs/images/induction_cooker_exterior.png) | ![Half-Section Cutaway](docs/images/induction_cooker_half_section.png) |
| **Open-Top Internal Engineering View** | **Z-Axis Exploded Assembly View** |
| ![Open-Top Internal View](docs/images/induction_cooker_internal_open.png) | ![Exploded Assembly View](docs/images/induction_cooker_exploded.png) |

---

## Why This Skill Exists

Most AI hardware workflows fail in three predictable ways: hallucinated pinouts/dimensions, physics-defying internals (e.g., placing permanent NdFeB magnets or plain ABS brackets inside an induction cooker), and client-locked MCP dependencies that break when moved to another coding agent.

**`product-ecad-mcad-studio`** solves all three with a **pure [Agent Skills Open Specification](https://agentskills.io/specification) package**:

- **Zero Host Lock-In**: No client-private manifests (`plugin.json` / `.agents/workflows/`). Works identically in **Google Antigravity**, **Claude Code**, **Codex**, **Gemini CLI**, **Cursor**, and any Agent Skills-compatible runtime.
- **MCP-Optional, Stdlib-First**: Uses live MCP servers (PartReel MCP, Blender MCP) whenever present, and runs **100% standalone** via Python 3.9+ standard-library scripts when no MCP is configured.
- **Anti-Hallucination Provenance Gate**: Every component is normalized into `part.schema.json` with `part_domain` isolation, canonical `mm` dimensions, `proxy_3d` flags, and automated provenance enforcement (`>= 2` independent sources or manufacturer datasheet URL + page citation; otherwise downgraded to `unverified`).
- **Deterministic Physics & ECAD Validation**: Pure-Python checks for 3D bounding-box interference, KiCad Y-down -> 3D Z-up coordinate flipping (`y_3d = -y_kicad`), top/bottom PCB seating, heatsink contact, electrolytic thermal keep-out (`>= 15 mm`), IPC-2221 HV-to-LV clearance (`>= 6.0 mm`), and coil-to-PCB magnetic separation (`>= 16 mm`).

---

## Architecture & Workflow (`P0 – P6`)

```text
P0 Scope & Tooling       Confirm Level A (Concept) / B (Engineering) / C (Manufacturing) & MCAD/DCC software
        │
P1 Functional & Physics  Build Function → Subsystem → Component tree; correct physical misconceptions via domain cards
        │
P2 Sourcing & Provenance Local KB (kb_store.py) → PartReel API (search_parts.py) / ecadlib → Datasheet fallback → normalize_part.py
        │
P3 Deterministic Circuit CircuitAgent CircuitBlocks (circuit_bridge.py) or confirmed reference design → netlist.schema.json check
        │
P4 Cavity & Stackup Gate Split CMF shells, KiCad Y-flip placement, run stackup_check.py (6 physical gates)
        │
P5 ECAD ↔ MCAD Handoff   kicad_export.py (kicad-cli STEP/BOM or explicit proxy 3D board spec)
        │
P6 Verified Delivery     Native (.blend/.3dm/.step) + GLB + Exterior / Cutaway / Open / Exploded renders + Traceable BOM
```

### Supported ECAD Platforms & Disambiguation

| Platform | Role in Workflow | Integration Mode |
|---|---|---|
| **PartReel** | Live electronic catalog (`21,668+` parts: `.kicad_sym`, `.kicad_mod`, `.step`, `.glb`, CC-BY-4.0) | Live HTTPS REST via `scripts/search_parts.py` + disk cache (or optional `https://mcp.partreel.com/mcp`) |
| **CircuitAgent** | Deterministic CircuitBlocks synthesis (LLM picks blocks/params; code builds netlist) | `scripts/circuit_bridge.py` (`circuit-agent-client`, degrades safely to confirmed reference design) |
| **ecadlib** | BOM triage, IPC-7351B footprints, pin rules, STEP augmentation & lifecycle checks | Optional `pip install ecadlib`; flags uncertain parts `hold_for_review` |
| **OpenParts Disambiguation** | Strict separation of **OpenPartsLibrary** (FreeCAD mechanical), **openparts.nexiondev.com** (OpenSCAD), and **Seeed OPL** (PCBA electronic) | Enforced via `part_domain` (`electronic` / `electromechanical` / `mechanical`) |
| **CodeToCAD** | Single-script multi-CAD dispatch (Blender / Fusion 360 / Onshape) | Probe-first with automatic fallback to native APIs |
| **KiCad 9+** | Official `kicad-python` IPC API (legacy SWIG `pcbnew` deprecated since 9.0) + headless `kicad-cli` | `scripts/kicad_export.py` (`shutil.which("kicad-cli")`) |

### Supported 3D MCAD / DCC Software

| Track | Software | Native API / Bridge | Exchange Format |
|---|---|---|---|
| **Track A — Visual, CMF & Exploded Renders** | **Blender** (auto-corrects `blander`), **Maya**, **3ds Max** | `bpy`, `maya.cmds`, `pymxs` / MAXScript | **GLB** (glTF 2.0), FBX |
| **Track B — Precision Solids & Tolerances** | **Rhino**, **SOLIDWORKS**, **Fusion 360**, **CATIA** | RhinoCommon / `rhinoscriptsyntax`, COM `win32com`, `adsk.fusion`, `pycatia` | **STEP** (AP214/AP242), `.3dm` |

---

## Repository Structure

```text
.
├── product-ecad-mcad-studio/        # Pure, ready-to-install Open-Standard Skill package (17 files)
│   ├── SKILL.md                     # 128 lines (<500), 13.5 KB (<24 KB), open-standard frontmatter only
│   ├── assets/
│   │   ├── part.schema.json
│   │   ├── netlist.schema.json
│   │   └── domain_cards/induction_cooker.json
│   ├── references/
│   │   ├── software-adapters.md
│   │   ├── ecad-platforms.md
│   │   ├── domain-induction-cooker.md
│   │   ├── physics-constraints.md
│   │   └── schemas.md
│   └── scripts/
│       ├── search_parts.py
│       ├── circuit_bridge.py
│       ├── normalize_part.py
│       ├── kb_store.py
│       ├── stackup_check.py
│       ├── kicad_export.py
│       └── 3d_scripts/
│           ├── build_induction_cooker.py
│           └── export_scene.py
├── dev_tests/
│   ├── validate_skill.py            # Open-spec & package purity validator (33 checks)
│   └── test_scripts.py              # Unit, physics & live PartReel API test suite (17 cases)
├── docs/images/                     # Rendered Blender 5.3.1 showcase visuals
├── INSTALL.md                       # Multi-agent installation & optional dependencies
├── VALIDATION_REPORT.md             # Full verification results
└── LICENSE                          # MIT License
```

---

## Quick Installation

Download the pre-packaged **`product-ecad-mcad-studio.skill`** or **`product-ecad-mcad-studio.zip`** from [Releases](https://github.com/lyc00712/product-ecad-mcad-studio/releases), or clone this repository and copy `product-ecad-mcad-studio/` into your agent's skills directory:

| Agent / Runtime | User Global Path | Project / Workspace Path |
|---|---|---|
| **Google Antigravity** | `~/.gemini/config/skills/product-ecad-mcad-studio/` | `<workspace>/.agents/skills/product-ecad-mcad-studio/` |
| **Cross-runtime standard** (Codex, Gemini CLI, Copilot CLI) | `~/.agents/skills/product-ecad-mcad-studio/` | `<repo>/.agents/skills/product-ecad-mcad-studio/` |
| **Claude Code** | `~/.claude/skills/product-ecad-mcad-studio/` | `<repo>/.claude/skills/product-ecad-mcad-studio/` |
| **Cursor** | `~/.cursor/skills/product-ecad-mcad-studio/` | `<repo>/.cursor/skills/product-ecad-mcad-studio/` |

See [INSTALL.md](INSTALL.md) for optional `pip` packages (`circuit-agent-client`, `ecadlib`, `codetocad`, `kicad-python`) and MCP setup (PartReel MCP / Blender MCP).

---

## CLI Quickstart (Standalone Python)

Every script supports `--help` and runs on Python 3.9+ standard library alone:

```bash
# 1. Search the live PartReel API (21,668+ components, auto-cached locally)
python product-ecad-mcad-studio/scripts/search_parts.py search usb_c_16p --limit 5
python product-ecad-mcad-studio/scripts/search_parts.py get usb_c_16p

# 2. Normalize a component with unit conversion and strict provenance gating
python product-ecad-mcad-studio/scripts/normalize_part.py \
  --part-id ihw20n135r5 --mpn IHW20N135R5 --name "1350V 20A IGBT" \
  --category igbt --domain electronic --bbox 0.0159,0.005,0.021 --input-unit m \
  --source-type datasheet --datasheet-url https://www.infineon.com/ihw20n135r5.pdf \
  --datasheet-page "p.13" --export-unit m --strict

# 3. Export the induction cooker mm-unit layout & run all 6 physical stackup checks
python product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py --export-layout-json layout.json
python product-ecad-mcad-studio/scripts/stackup_check.py layout.json

# 4. Build the complete 190-object induction cooker in Blender (headless CLI)
blender -b --python product-ecad-mcad-studio/scripts/3d_scripts/build_induction_cooker.py -- \
  --output ./out --render --export-glb --samples 32

# 5. Run the automated open-spec & functional test suites
python dev_tests/validate_skill.py
python dev_tests/test_scripts.py
```

---

## Verification Summary

| Suite | Result | Highlights |
|---|---|---|
| `dev_tests/validate_skill.py` | **33 / 33 PASS** | Open-spec YAML frontmatter, `128 lines / 13.5 KB`, valid Draft 2020-12 JSON schemas, zero private files, all 8 scripts pass `py_compile` & `--help` |
| `dev_tests/test_scripts.py` | **17 / 17 PASS** | Provenance blocking, mm/m/in conversion, KiCad Y-flip & top/bottom seating, overlap/HV/thermal rejection, live PartReel fetch + disk cache hit, 404 anti-fabrication |
| Blender 5.3.1 Headless Run | **PASS (0 errors)** | Built 190 objects across 6 collections (`280×350×62 mm`), exported `.blend` + `.glb`, rendered & visually inspected 4 studio Cycles views |

Full details in [VALIDATION_REPORT.md](VALIDATION_REPORT.md).

---

## License & Attribution

- Skill code, schemas, scripts, and documentation are licensed under the **[MIT License](LICENSE)**.
- Electronic CAD assets fetched from [PartReel](https://partreel.com) are licensed under **CC-BY-4.0** and require attribution to `"PartReel"`.
- **Electrical Safety Notice**: Mains-powered and high-voltage designs generated at Concept/Engineering levels are for design exploration and structural prototyping; Level C manufacturing deliveries require final creepage, clearance, isolation, and EMC sign-off by a licensed safety engineer (e.g., IEC 60335 / IPC-2221).
