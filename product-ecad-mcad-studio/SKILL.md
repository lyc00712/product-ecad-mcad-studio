---
name: product-ecad-mcad-studio
description: "End-to-end industrial product design, electronic component selection, deterministic ECAD netlist validation, physical stackup verification, and parametric 3D MCAD/DCC modeling with CMF rendering and exploded views. Use whenever users request product design, internal electronic structure, electronic components sourcing or BOM triage, PCB-to-3D enclosure assembly, cutaway or exploded view renders, Blender/blander/Rhino/Maya/3ds Max/SOLIDWORKS/Fusion 360/CATIA modeling, or Chinese equivalents such as 产品外观与内部构造, 元器件选型与建模, 内部电子结构, 电磁炉建模, 爆炸图, 半剖图, or 机电一体化装配."
license: MIT
compatibility: "Python 3.9+ stdlib for all bundled scripts; optional Blender 4.x/5.x (CLI or Blender MCP), KiCad 9+ (kicad-cli / kicad-python), PartReel MCP, circuit-agent-client, ecadlib, and codetocad."
metadata:
  author: product-ecad-mcad-studio
  version: "1.0.0"
---

# Product ECAD-MCAD Studio

Design and verify industrial hardware products across appearance (ID), electronics (ECAD), and parametric 3D structure (MCAD/DCC) with zero forced host-MCP lock-in.

## Core Operating Rules

1. **Prefer available MCP; always work standalone**: If the host exposes an active MCP server (e.g., PartReel MCP or Blender MCP), use it for live lookups or live viewport inspection. Otherwise invoke the bundled Python scripts under `scripts/` directly using Python stdlib (`python scripts/<tool>.py`).
2. **Treat bundled scripts as black boxes**: Before invoking any script in `scripts/` or `scripts/3d_scripts/`, run `python scripts/<name>.py --help` to inspect exact subcommands and flags instead of guessing arguments.
3. **Never fabricate hardware facts**: Never invent pin connections, package dimensions, electrical ratings, or URLs. When data lacks verifiable provenance, mark `confidence: "unverified"` and stop to ask the user.
4. **Canonical units & coordinates**: Keep all schemas, KB records, and stackup checks in **millimeters (mm)**. Convert explicitly at software boundaries (`* 0.001` for Blender `bpy` / SOLIDWORKS / CodeToCAD floats; `* 0.1` for Fusion 360 / Maya). Flip KiCad Y-down coordinates to 3D Z-up (`y_3d = -y_kicad`) and flip bottom-side parts 180°.
5. **Preserve existing user assets**: When editing a user-provided 3D model or CAD assembly, leave all unrequested dimensions, scale, camera perspective, and orientation untouched.

## Progressive Reference Routing

Load only the reference file required by the active branch:

| Situation / Trigger | Read Reference |
|---|---|
| Choosing or bridging Blender, Rhino, Maya, 3ds Max, SOLIDWORKS, Fusion 360, or CATIA; dual-track STEP vs GLB exchange; unit/KiCad coordinate transforms | `references/software-adapters.md` |
| Querying PartReel, CircuitAgent, ecadlib, OpenParts (disambiguation!), CodeToCAD, or KiCad (`kicad-python` vs legacy `pcbnew` / `kicad-cli`) | `references/ecad-platforms.md` |
| Designing or auditing an induction cooker (电磁炉), correcting magnetic/thermal misconceptions, or checking mandatory subsystems | `references/domain-induction-cooker.md` + `assets/domain_cards/induction_cooker.json` |
| Checking collision, PCB seating, heatsink/airflow, IPC-2221 HV clearance/creepage, magnetic shielding, or harness bend radius | `references/physics-constraints.md` |
| Inspecting `part.schema.json` / `netlist.schema.json` rules, provenance gating, or unit conversion formulas | `references/schemas.md` |

## Bundled Scripts Inventory

Run `--help` on each script before first use:

- `python scripts/kb_store.py --help` — Read/write local component KB (defaults to `./.part_kb/`, override with `--dir`) and export traceable BOMs.
- `python scripts/search_parts.py --help` — Query live PartReel REST API (`parts.json` / `parts/{id}.json`), manage disk cache, verify 3D URL availability, and download `.kicad_sym`/`.kicad_mod`/`.step`/`.glb`.
- `python scripts/normalize_part.py --help` — Normalize multi-source part specs into `assets/part.schema.json`, convert units to `mm`, enforce provenance/confidence gating, and set `proxy_3d` & CC-BY-4.0 attribution.
- `python scripts/circuit_bridge.py --help` — Probe/invoke `circuit-agent-client` (`synthesize_from_prompt`) with safe degradation, and validate netlists against `assets/netlist.schema.json`.
- `python scripts/stackup_check.py --help` — Pure-Python geometric verifier for 3D AABB interference, KiCad Y-flip mapping, PCB seating, thermal keep-outs, HV/LV clearance, and coil-to-PCB clearance.
- `python scripts/kicad_export.py --help` — Probe `kicad-cli` via `shutil.which` and export PCB STEP / schematic BOM, or generate a proxy 3D board spec when KiCad is absent.
- `python scripts/3d_scripts/build_induction_cooker.py --help` — Parametric Blender `bpy` induction cooker builder (supports headless CLI, live Blender MCP, interactive Scripting UI, and `--export-layout-json`).
- `python scripts/3d_scripts/export_scene.py --help` — Reusable Blender `bpy` helpers for GLB export, studio lighting, multi-angle renders, half-section cutaways, and exploded views.

---

## Execution Workflow (P0 – P6)

Complete each phase in order and satisfy its completion criterion before advancing.

### P0 — Confirm Scope, Engineering Level & Target Software

1. Confirm target delivery level with the user (state a clear default if the user asks to proceed immediately):
   - **Level A (Concept)**: Realistic CMF exterior + physically accurate schematic internal layout (ideal for industrial design reviews, competitions, portfolios).
   - **Level B (Engineering)**: Verified component packages, assemblable cavity stackup, collision-checked layout, and traceable BOM.
   - **Level C (Manufacturing)**: Full KiCad `.kicad_sch`/`.kicad_pcb` + ERC/DRC + STEP/Gerber deliverables. For mains or high-voltage products, explicitly declare that electrical safety, creepage/clearance, and compliance MUST receive final sign-off from a licensed safety engineer.
2. Normalize software names (silently fix typos such as `blander` -> **Blender**) and read `references/software-adapters.md`. If unspecified, default to **Blender** (Track A visual/CMF/exploded) and **STEP** exchange for Track B CAD (Rhino / Fusion 360 / SOLIDWORKS / CATIA).

**Done when**: Engineering level (A/B/C), target software(s), and any safety disclaimer are stated.

### P1 — Functional Decomposition & Physics Audit

1. Build a `Function -> Subsystem -> Component Category` tree before choosing parts or modeling shells.
2. Load matching domain cards under `assets/domain_cards/` and `references/domain-*.md`. For an **induction cooker**, load `references/domain-induction-cooker.md` and `assets/domain_cards/induction_cooker.json`.
3. Audit user-provided component lists against physical principles and correct errors immediately before modeling:
   - Induction cookers heat ferromagnetic cookware via 20–30 kHz alternating **eddy currents** from a Litz copper excitation coil; beneath the coil sit radial **soft-magnetic Mn-Zn ferrite flux-concentrator bars** (NOT NdFeB permanent magnets / "高磁通磁体"), held in a **high-temp PBT/Bakelite tray** (NOT plain ABS/PLA), with a non-metallic bottom shell to avoid eddy-current chassis heating.
   - Ensure all mandatory induction cooker subsystems are present: microcrystalline ceramic glass panel, EMI filter (fuse/MOV/X2 cap/common-mode choke/CT), bridge rectifier + DC choke + MKP filter cap, MKP resonant cap + IGBT inverter & gate drive, auxiliary SMPS (+18V/+5V), main MCU + pan-detect/zero-cross/protection + buzzer, finned heatsink + 18V cooling fan + airflow duct, pan & IGBT NTC thermistors, and front UI touch/display board + harness.

**Done when**: Every required subsystem is listed and all physics misconceptions are explicitly corrected.

### P2 — Component Acquisition, Disambiguation & Normalization

Follow this strict lookup order and read `references/ecad-platforms.md` + `references/schemas.md` when querying upstream sources:

1. **Local KB first**: Check existing verified parts via `python scripts/kb_store.py search <query>`.
2. **Structured registries / tools**:
   - Query PartReel via PartReel MCP (if available) or `python scripts/search_parts.py search/get`. Always inspect `has_step_3d` / `has_glb_3d` before downloading; record `"PartReel (CC-BY-4.0)"` attribution.
   - Check `ecadlib` (`python scripts/circuit_bridge.py check-env`) for IPC-7351B footprints, pin conventions (inputs left, outputs right, power top, ground bottom), and lifecycle triage; mark uncertain parts `hold_for_review`.
   - **OpenParts disambiguation**: If the user mentions "OpenParts", distinguish **OpenPartsLibrary** (FreeCAD mechanical), **openparts.nexiondev.com** (OpenSCAD), and **Seeed OPL** (PCBA electronic) — ask if ambiguous and isolate via `part_domain`.
3. **Manufacturer datasheet fallback**: When a part is absent from registries, gather manufacturer datasheets or distributor specs. Require **>= 2 independent corroborating sources** OR an explicit **`datasheet_url` + `datasheet_page`** citation.
4. **Normalize & store**: Pipe every component through `python scripts/normalize_part.py` into `assets/part.schema.json`. Parts without official 3D files MUST set `model_3d.proxy_3d: true`. If `normalize_part.py` downgrades a component to `confidence: "unverified"`, stop and ask the user for confirmation before using those numbers. Save verified records via `python scripts/kb_store.py put`.

**Done when**: Every modeled/BOM part exists as a normalized JSON record with provenance, `part_domain`, `bbox_local_mm`, `proxy_3d`, and `confidence` (zero silent guesses).

### P3 — Deterministic Circuit & Netlist Verification

1. Run `python scripts/circuit_bridge.py synthesize --prompt "<spec>"` (or invoke CircuitAgent directly if present).
2. If `circuit-agent-client` is not installed, report `pip install circuit-agent-client` and execute the **Manufacturer Reference Circuit + Human Confirmation** branch (`source.generator: "reference_design_confirmed"`). Never invent pin numbers or net wiring by guesswork.
3. Explicitly report any `unmatched` features (unsupported by CircuitBlocks) to the user; keep them strictly separate from `not_requested`.
4. Validate the netlist with `python scripts/circuit_bridge.py validate <netlist.json>` to confirm unique `ref` designators, valid `{ref, pin}` endpoints, and complete ground connectivity. Output a concise summary of power domains and HV/LV signal flow.

**Done when**: Netlist validation exits 0 (or Level A explicitly logs that a confirmed reference block diagram is used without manufacturing netlist) and all `unmatched` items are reported.

### P4 — Appearance, Cavity Layout & Physical Stackup Verification

Read `references/software-adapters.md` and `references/physics-constraints.md` before building geometry:

1. Model enclosure shells as separate components with realistic CMF materials (e.g., black microcrystalline glass, brushed metallic bezel, matte flame-retardant PP/ABS chassis, copper Litz wire, Mn-Zn ferrite, PBT/Bakelite, AL6063 finned aluminum, solder-mask PCB).
2. Derive PCB board outline and internal component placement from inner cavity geometry, applying KiCad Y-flip (`y_3d = -y_kicad`) and top/bottom orientation for board-mounted parts.
3. Run `python scripts/stackup_check.py <layout.json>` and verify all 6 physical gates pass with zero errors:
   - Zero 3D bounding-box interference / collision
   - PCB surface seating flush within tolerance (`<= 0.5 mm`, zero board penetration)
   - Heatsink contact for power devices (`<= 1.0 mm`), heat-sensitive electrolytic caps `>= 15 mm` from heat sources, unobstructed fan-to-heatsink-to-exhaust airflow
   - HV-to-LV electrical clearance/creepage keep-out (IPC-2221 baseline `>= 6.0 mm`)
   - Coil/ferrite vertical clearance above main PCB (`>= 16 mm`) and non-metallic anti-eddy bottom chassis
   - Connector plug/unplug clearance and harness bend radius (`>= 5 × OD`)
4. For Blender builds, verify visual geometry and shading via headless render (`blender -b --python ... -- --render`) or live Blender MCP (`execute_blender_code` + `look`).

**Done when**: `stackup_check.py` exits 0 (`passed: true`) and rendered/viewport inspection confirms clean geometry and readable internals.

### P5 — ECAD↔MCAD Handoff

1. Run `python scripts/kicad_export.py probe` and `export-step` to transfer KiCad `.kicad_pcb` assemblies into MCAD/DCC as **STEP** (and export schematic BOM when `.kicad_sch` exists).
2. When `kicad-cli` is absent, use the generated `.proxy_pcb.json` board outline + verified component coordinates to complete 3D assembly, and explicitly state that copper traces, Gerbers, and ERC/DRC were NOT generated.

**Done when**: STEP or clearly flagged proxy 3D board assembly is integrated into the 3D scene.

### P6 — Delivery Package & Traceability Audit

Deliver all applicable artifacts for the agreed engineering level:
1. **3D / CAD files**: Native scene (`.blend` / `.3dm` / `.f3d` / `.sldasm`), exact solid **STEP** (for CAD track / KiCad export), and PBR visual **GLB** (or FBX).
2. **Visual verification set**: Multi-angle exterior render(s), internal **half-section cutaway**, open-top internal layout view, and **exploded view** identifying subsystems/components.
3. **Traceable BOM & Disclaimers**: Generate BOM via `python scripts/kb_store.py export-bom --format md` listing MPN, package, `part_domain`, source URLs, `confidence`, `proxy_3d` flag, and `"PartReel (CC-BY-4.0)"` attribution where applicable. List every unverified item, degraded fallback, and Level C high-voltage certification disclaimer explicitly.

**Done when**: All files exist on disk, every verification command exited cleanly, visual renders have been inspected, and all disclaimers are presented.
