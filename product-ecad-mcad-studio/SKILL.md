---
name: product-ecad-mcad-studio
description: "End-to-end industrial product design, multi-source 3D electronic component sourcing, deterministic ECAD netlist validation, physical stackup verification, and high-detail parametric 3D MCAD/DCC modeling with metallic leads, PCB silkscreen textures, CC0 PBR materials, cutaway and exploded views. Use whenever users request product design, internal electronic structure, electronic components sourcing or BOM triage, PCB-to-3D enclosure assembly, cutaway or exploded view renders, Blender/blander/Rhino/Maya/3ds Max/SOLIDWORKS/Fusion 360/CATIA modeling, or Chinese equivalents such as 产品外观与内部构造, 元器件选型与建模, 内部电子结构, 电磁炉建模, 爆炸图, 半剖图, PCB渲染, or 机电一体化装配."
license: MIT
compatibility: "Python 3.9+ stdlib for all core scripts. Optional: Pillow (surface & PCB PNG textures), Blender 4.x/5.x (CLI or Blender MCP), KiCad 9+ (kicad-cli / kicad-python), easyeda2kicad (AGPL external CLI), circuit-agent-client, ecadlib, codetocad, PartReel MCP."
metadata:
  author: product-ecad-mcad-studio
  version: "1.4.0"
---

# Product ECAD-MCAD Studio (v1.4.0)

Design and verify industrial hardware products across appearance (ID), multi-source electronics (ECAD), and high-detail 3D structure (MCAD/DCC) with zero forced host-MCP lock-in.

## Core Operating Rules (Highest-Priority Red Lines)

1. **Envelope vs Visual Separation — ZERO Visible Bare Boxes**: Simple `proxy_3d` bounding boxes are permitted ONLY as **invisible collision envelopes** (`hide_viewport=True, hide_render=True`). Unless the user explicitly selects `blockout` draft mode, **`visible_bare_box_count` MUST equal `0`** in every final render.
2. **Strict Visual Resolution Order**: Always resolve every component in order: **(a) verified external multi-material 3D model** (via `scripts/model_sources/asset_resolver.py`) -> **(b) fine parametric multi-part package builder** (`scripts/3d_scripts/fine_package_builder.py` with explicit metallic leads/end-caps/fins/chamfers + marking textures). Never substitute a single-material bare box.
3. **Bundled Reference Gallery & Cache-Only External Asset Policy**: Keep this Skill package strictly portable and lightweight—store ONLY code, JSON schemas/recipes, docs, Cortico `<=350`-token Experience Cards (`assets/experience_cards/`), and curated visually-audited reference images (`assets/reference_gallery/`, indexed by `gallery_index.json`). Save all newly downloaded 3D models (`.step`/`.glb`/`.wrl`), PBR maps, and per-project photos inside project-local gitignored caches (`.ecad_assets/`, `refs/`, `inbox_models/`). Never `git clone` multi-GB upstream model repos into the Skill.
4. **Prefer Active MCP; Always Work Standalone**: Use connected host MCP servers (PartReel MCP, Blender MCP) when available; otherwise execute bundled `scripts/` directly using Python stdlib.
5. **Black-Box Scripts & Zero Fabrication**: Run `python scripts/<tool>.py --help` before invoking any script. Never invent pinouts, LCSC `C` codes, package dimensions, or URLs; mark insufficient provenance `unverified` and ask the user.
6. **Canonical Units, KiCad Y-Flip & Non-Destructive Edits**: Keep all schemas, KB records, and stackup math in **`mm`**. Convert explicitly at API boundaries (`× 0.001` for Blender / SOLIDWORKS / CodeToCAD floats; `× 0.1` for Fusion 360 / Maya). Flip KiCad Y-down to 3D Z-up (`y_3d = -y_kicad`) and flip bottom parts `180°`. Preserve untouched dimensions/orientation when editing user models.

## Progressive Reference Routing

Load ONLY the reference file needed for the active branch:

| Situation / Trigger | Read Reference |
|---|---|
| Licensing, KiCad Exception, PartReel CC-BY-4.0, easyeda2kicad AGPL subprocess rule, Sketchfab NC warnings, GrabCAD `inbox_models/` | `references/asset-licenses.md` |
| Multi-source 3D search order, Host Agent WebSearch backfill protocol, `verify.py` authenticity checks & `suspicious_box_model` fallback | `references/sourcing-playbook.md` |
| 8-domain real hardware visual anatomy (resistors, caps, inductors, crystals, diodes, transistors, ICs, switches/relays, connectors, sensors, audio/vibration, protection, PCB/FPC/shields, displays, enclosures, fans/heatsinks/meshes, cameras/wireless) & OSHWHub design drawings | `references/visual-anatomy-atlas.md` + `assets/experience_cards/index.json` + `assets/reference_gallery/gallery_index.json` |
| Multi-part parametric geometry rules (SMD concave fillets, tantalum, V-chip/radial electrolytics, QFP/SOIC/QFN/SOT-23, USB-C, FPC ZIF, tactile, RF shield, airfoil fans, blowers, honeycomb/wire-guard/louver/perforated meshes) | `references/package-geometry-recipes.md` + `assets/package_recipes/*.json` |
| Track-A reference photo inspection gate, Pillow component/PCB silkscreen generation, ambientCG v3 / Poly Haven CC0 PBR & BSDF sockets | `references/textures-and-reference-images.md` |
| Choosing/bridging Blender, Rhino, Maya, 3ds Max, SOLIDWORKS, Fusion 360, CATIA; dual-track STEP vs GLB; KiCad coordinate transforms | `references/software-adapters.md` |
| PartReel, CircuitAgent, ecadlib, OpenParts disambiguation (`OpenPartsLibrary` vs OpenSCAD vs Seeed OPL), CodeToCAD, KiCad 9+ | `references/ecad-platforms.md` |
| Designing/comparing flagship smartphones, fanless ultrabooks, or active-cooled Pro laptops (envelope, thermal, battery, optics, I/O benchmarks & grounded comparison tables) | `references/consumer-electronics-specs.md` + `assets/electronics_kb/consumer_gadgets_kb.json` + `assets/domain_cards/{smartphone_flagship,laptop_ultrabook}.json` |
| High-density internal electronics integration (functional/physical/interconnect balance, decoupling boundaries, power-tree DAG, stackup/return-path first, 3D double-sided/mezzanine/rigid-flex/slotted-board packing, thermal/DFT/derating/WCCA guardrails) | `references/integration-architecture.md` + `assets/experience_cards/integration-density-and-guardrails.md` |
| Designing/auditing an induction cooker (电磁炉), physics corrections, mandatory 9 subsystems | `references/domain-induction-cooker.md` + `assets/domain_cards/induction_cooker.json` |
| Collision, PCB seating, heatsink/airflow, IPC-2221 HV clearance/creepage, magnetic shielding, harness bend radius | `references/physics-constraints.md` |
| `part.schema.json` / `netlist.schema.json` fields, provenance gate, unit conversions | `references/schemas.md` |

## Bundled Scripts Inventory (Always Run `--help` First)

- **Multi-Source 3D & Sourcing**: `scripts/sourcing_hub.py`, `scripts/model_sources/asset_resolver.py`, `scripts/model_sources/verify.py`, `scripts/model_sources/{local_kicad,kicad_gitlab,lcsc_easyeda,partreel,ultralibrarian,traceparts,sketchfab}.py`, `scripts/search_parts.py` (compat)
- **Visual Reference & CC0 PBR**: `scripts/fetch_reference_images.py` (Track A -> `refs/`), `scripts/fetch_pbr_material.py` (ambientCG v3 & Poly Haven -> `.ecad_assets/materials/`)
- **Data, Comparison, Integration, Netlist & Physical Verification**: `scripts/integration_audit.py` (4-domain tri-state integration gate & 3D packing density metrics), `scripts/compare_specs.py` (grounded consumer-electronics KB lookup & comparison), `scripts/normalize_part.py`, `scripts/kb_store.py`, `scripts/circuit_bridge.py`, `scripts/stackup_check.py`, `scripts/kicad_export.py`
- **3D Fine Craft & Rendering (`scripts/3d_scripts/`)**: `fine_package_builder.py`, `fine_extended_builder.py`, `model_importer.py`, `texture_gen.py`, `pcb_texture_gen.py`, `build_induction_cooker.py`, `build_component_atlas_demo.py`, `export_scene.py`

---

## Execution Workflow (P0 – P6)

### P0 — Scope, Engineering Level & Target Software
1. Confirm **Level A (Concept)**, **Level B (Engineering)**, or **Level C (Manufacturing — declare licensed electrical-safety sign-off required for mains/HV)**. Note whether `blockout` draft mode was explicitly requested (default: fine visual modeling, `visible_bare_box_count = 0`).
2. Normalize tool names (`blander` -> **Blender**) and read `references/software-adapters.md`.

### P1 — Functional Decomposition, Integration Boundaries & Physics Audit
1. Build the `Function -> Subsystem -> Component Category` tree and load matching `assets/domain_cards/*.json`.
2. Balance **Functional, Physical & Interconnect integration** (`references/integration-architecture.md`): freeze HW/SW partition and check the **4 decoupling red lines** (frequent spec churn, mandatory second-source, safety-critical isolation, saturated thermal path) before merging into SoC/SiP/single-PMIC architectures.
3. Audit and correct physics errors immediately before modeling (e.g., induction cooker uses edge-wound flat copper / Litz coil + radial soft-magnetic Mn-Zn ferrite bars, high-temp PBT/Bakelite tray, non-metallic bottom chassis, and all 9 mandatory subsystems).

### P2 — Multi-Source 3D Acquisition, WebSearch Backfill & Reference Inspection
Read `references/sourcing-playbook.md`, `references/asset-licenses.md`, and `references/textures-and-reference-images.md`:
1. Check local KB (`scripts/kb_store.py`) and run `scripts/sourcing_hub.py` / `scripts/model_sources/asset_resolver.py` across `inbox_models/` -> `local_kicad` -> `partreel` -> `kicad_gitlab` -> `lcsc_easyeda` -> optional `ultralibrarian`/`traceparts`/`sketchfab`. Verify every download via `scripts/model_sources/verify.py`.
2. **Host Agent WebSearch Backfill**: If automated APIs return empty or no 3D model, run native WebSearch/WebFetch (e.g., `site:item.szlcsc.com` for real LCSC `C` codes, `<MPN> datasheet` for outline/pitch, Sketchfab/GrabCAD search for model links) and backfill verified results—never invent C-codes or quit to bare boxes.
3. **Track-A Reference Photo & Experience Card Gate**: Before modeling any non-trivial part, load the matching `<=350`-token card from `assets/experience_cards/` and inspect bundled photos/design drawings in `assets/reference_gallery/` (`read_file`). For parts outside the bundled gallery, fetch 1–2 real product photos + datasheet outline into `refs/` via `scripts/fetch_reference_images.py` and visually inspect them to confirm aspect ratio, pin count/pitch, solder fillets, wall thickness, and polarity marks.
4. Normalize every component via `scripts/normalize_part.py` (enforcing `part_domain`, provenance gate, `license`, `commercial_use_allowed`, `resolution_trace`) and persist to local KB.

### P3 — Deterministic Circuit, Power Tree & Integration Gate
1. Invoke `scripts/circuit_bridge.py synthesize`; if `circuit-agent-client` is absent, prompt `pip install circuit-agent-client` and execute **Manufacturer Reference Circuit + Human Confirmation** (never invent wiring).
2. Explicitly separate and report `unmatched` vs `not_requested`, and validate with `scripts/circuit_bridge.py validate <netlist.json>`.
3. For multi-rail or high-density products, run `scripts/integration_audit.py audit <spec.json>` to verify interface baseline (`N1/N2/N3/N7/N5`), power-tree DAG (`PW7/PW8/PW9/PW13/PW14/PW16`), stackup/return-path priority, and DFT/derating/FMEA/WCCA guardrails (`D4/D12/F13/F14/W8/W9/W14/W17`) using tri-state reporting (`missing != pass`, never fill `0`).

### P4 — High-Density 3D Assembly, Surface Textures & Physical Stackup Gate
Read `references/package-geometry-recipes.md`, `references/integration-architecture.md`, `references/textures-and-reference-images.md`, and `references/physics-constraints.md`:
1. Generate component marking textures (`texture_gen.py`), UV-aligned PCB solder-mask/pad/silkscreen maps (`pcb_texture_gen.py`), and fetch CC0 PBR materials (`fetch_pbr_material.py`) into `.ecad_assets/`.
2. Assemble every part via `model_importer.py` (scale/origin calibration, multi-material restoration, `suspicious_box_model` rejection, LOD1 decimate, instancing) or `fine_package_builder.py` (explicit metallic leads/end-caps/fins/holes/wires). Apply product-appropriate **3D co-integration** (double-sided SMT with bottom under-IC decoupling MLCCs, mezzanine/sandwich stacked PCBs, rigid-flex/FPC folds, orthogonal slotted multi-boards, L/U-shaped PCB+battery cavity nesting, EMI-shield-to-midframe thermal bridges, and accessible DFT test-point columns). Keep simple bboxes ONLY in a hidden collision collection.
3. Run `scripts/stackup_check.py <layout.json>` and `scripts/integration_audit.py metrics <layout.json>` to pass all physical & integration gates (`0 errors`): zero collision, PCB seating (`≤ 0.5 mm`), heatsink contact (`≤ 1.0 mm`), electrolytic thermal keep-out (`≥ 15 mm`), thermal-coupling & decoupling-loop proximity, DFT probe-column access, IPC-2221 HV-to-LV keep-out (`≥ 6.0 mm`), coil-to-PCB magnetic Z-clearance (`≥ 16 mm`), and harness bend radius.

### P5 — ECAD↔MCAD Handoff
Run `scripts/kicad_export.py probe` and `export-step` for STEP/BOM integration; when `kicad-cli` is absent, use the proxy board spec and declare that copper traces & ERC/DRC were not generated.

### P6 — Visual Verification, Fidelity Ledger & Delivery
1. Render high-resolution (`≥ 1600×1200`) views: **exterior**, **internal overview**, **PCB macro close-up** (showing silver end-caps, gull-wing leads, TO-220 pins, heatsink fins, and PCB silkscreen), and **exploded view**, plus native `.blend`/CAD + `.glb`/`.step`.
2. **Mandatory Visual Self-Audit**: Open every rendered PNG with your vision tool (`read_file`) to inspect for bare boxes, dull/missing metallic contacts, floating/piercing leads, or misaligned silkscreen. Fix defects and re-render until it reads like real hardware.
3. Deliver the **《元器件精细度对账表》** (ref, model source, metallic lead geometry present, material count, textures used, license & commercial status, `visible_bare_box_count = 0`), traceable BOM, and any unverified/NC/HV disclaimers.
