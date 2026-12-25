# Verified ECAD / MCAD Platforms, APIs & Disambiguation

All facts below are verified against upstream specifications. Do not alter endpoints, licenses, deprecation rules, or disambiguation boundaries.

## 1. PartReel (Electronic Component Registry)

- **Public REST API (No API Key Required)**:
  - Catalog index: `GET https://partreel.com/api/v1/parts.json`
  - Part detail: `GET https://partreel.com/api/v1/parts/{id}.json`
- **Optional MCP Endpoint**: `https://mcp.partreel.com/mcp`
  - If the host client already has PartReel MCP connected, you may query it directly; otherwise run `python scripts/search_parts.py` (which hits the public REST JSON API directly via Python stdlib `urllib.request` with local disk caching).
- **Available Artifacts**:
  - `.kicad_sym` (`files.symbol`), `.kicad_mod` (`files.footprint`), `.step` (`files.model_3d`), `.glb` (`files.preview`), plus SVG previews.
  - **2D-Only Check**: Some catalog items (e.g., certain Antmicro or footprint-only parts) provide `.kicad_sym` / `.kicad_mod` / `.glb` without a `.step` URL, or have no 3D file at all. ALWAYS verify `files.get("model_3d")` or `files.get("preview")` is non-empty before downloading; if absent, mark `model_3d.proxy_3d = true` and fall back to verified package dimensions.
- **License & Attribution**:
  - PartReel assets are licensed under **CC-BY-4.0**. Record `"PartReel"` attribution in `model_3d.attribution`, `provenance.license = "CC-BY-4.0"`, and delivery BOM/credits.
- **No Fabrication Rule**:
  - `scripts/search_parts.py` must perform live HTTP queries and persist real responses to disk cache. Never mock or invent PartReel IDs or URLs if the network is unreachable.

## 2. CircuitAgent (Deterministic Circuit Synthesis)

- **Repository**: GitHub `mo9652962-ai/circuit-agent`
- **Package**: PyPI `circuit-agent-client` (alpha release)
- **Core Architectural Rule**:
  - The LLM selects pre-validated **CircuitBlocks** and component parameters ONLY. Deterministic code + strict schema validation generate the actual netlist and pin connectivity.
  - **Prohibition**: Never let the LLM freehand-invent pin numbers, net connections, or schematic wiring for production/engineering circuits.
- **Python Invocation**:
  - `scripts/circuit_bridge.py` attempts:
    ```python
    from client.synthesizer import synthesize_from_prompt
    ```
  - **Graceful Degradation**: If `circuit-agent-client` is not installed, print an explicit install hint (`pip install circuit-agent-client`) and route to the **Manufacturer Reference Circuit + Human Confirmation** branch (`source.generator = "reference_design_confirmed"`). Never hallucinate a replacement netlist.
- **Strict Output Distinction**:
  - `unmatched`: Features the user explicitly requested that CircuitBlocks do NOT support. **MUST be surfaced prominently to the user** as gaps requiring manual engineering or reference-design supplementation.
  - `not_requested`: Library blocks that exist in CircuitAgent but were NOT asked for by the user. Do NOT confuse `not_requested` with `unmatched` or report them as errors.

## 3. ecadlib (BOM Triage, Footprints & Lifecycle)

- **Package**: PyPI `ecadlib` (MIT License)
- **Capabilities**:
  - BOM triage and part-number hygiene
  - IPC-7351B compliant land-pattern (footprint) generation
  - Schematic symbol pin placement convention: **Inputs on Left, Outputs on Right, Power on Top, Ground on Bottom**
  - Augmenting missing STEP 3D models
  - Lifecycle / obsolescence / NRND screening
- **Graceful Degradation**:
  - If `ecadlib` is unavailable in the environment, instruct the user (`pip install ecadlib`) and flag any uncertain, unverified, or potentially obsolete component with `confidence: "hold_for_review"` and `lifecycle_status: "hold_for_review"`.

## 4. OpenParts Name Disambiguation (Mandatory Isolation)

The name "OpenParts" refers to **three completely different ecosystems**. NEVER conflate them:

| Name / Source | What It Actually Is | `part_domain` | When To Use |
|---|---|---|---|
| **OpenPartsLibrary** (`pip install openpartslibrary`) | **FreeCAD mechanical standard parts library** (bolts, nuts, bearings, structural fasteners — NOT electronic components!) | `mechanical` | Enclosures, fasteners, standoffs, mechanical hardware |
| **openparts.nexiondev.com** | **OpenSCAD parametric parts directory** | `mechanical` / `electromechanical` | Parametric OpenSCAD mechanical mounts or brackets |
| **Seeed OPL** (Open Parts Library) | **PCBA surface-mount / through-hole electronic component library** for Seeed Fusion assembly | `electronic` | Electronic BOM selection & SMD/THT PCB sourcing |

**Protocol**:
1. Whenever a user says "OpenParts", determine from context whether they mean mechanical fasteners (FreeCAD/OpenSCAD) or electronic PCB parts (Seeed OPL); if ambiguous, ask the user before querying.
2. Enforce `part_domain` (`electronic` | `electromechanical` | `mechanical`) in every JSON record (`assets/part.schema.json`) so mechanical libraries never pollute electronic BOMs or PCB footprints.

## 5. CodeToCAD (Multi-CAD Python Abstraction)

- **Package**: PyPI `codetocad`
- **Role**: Write one Python parametric script and dispatch to Blender, Fusion 360, or Onshape.
- **Constraints**:
  - Several adapters remain **alpha**; always probe environment availability and backend version first. If import or backend adapter fails, fall back immediately to native APIs (`bpy`, `adsk.fusion`, RhinoCommon, etc.).
  - **Units**: Raw float arguments default to **meters** and **radians**. String literals with explicit units (e.g. `"5mm"`, `"90deg"`) are supported—when converting from internal `mm` floats, multiply by `0.001` or pass explicit `"<val>mm"` strings.
  - Supports exporting **STEP** and **STL**.

## 6. KiCad (ECAD Native & Headless CLI)

- **Programmatic API Priority**:
  1. **Preferred**: Official `kicad-python` (**IPC API**) for live KiCad 9+ session automation.
  2. **Legacy Fallback ONLY**: Old SWIG `pcbnew` module — deprecated starting in **KiCad 9.0**; use only when maintaining legacy KiCad 7/8 environments and note the deprecation explicitly.
- **Headless CLI (`kicad-cli`)**:
  - Detect via `shutil.which("kicad-cli")` in `scripts/kicad_export.py`.
  - Used for deterministic STEP 3D board export (`kicad-cli pcb export step`), BOM extraction (`kicad-cli sch export bom`), and ERC/DRC reports.
  - **Standard File Extensions**:
    - Schematic: `.kicad_sch`
    - PCB Layout: `.kicad_pcb`
    - Symbol Library: `.kicad_sym`
    - Footprint: `.kicad_mod`
- **Degradation**: When `kicad-cli` is not installed, `scripts/kicad_export.py` reports its absence clearly and generates a coordinate-verified proxy PCB 3D specification (explicitly flagging that copper traces / ERC / DRC were NOT generated).
