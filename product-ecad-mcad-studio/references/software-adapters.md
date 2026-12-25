# Multi-Software MCAD / DCC Adapters & Exchange Matrix

Consult this document during **P0 (Tool Selection)**, **P4 (Modeling & CMF)**, and **P5 (ECAD↔MCAD Handoff)**.

## 1. Canonical Software Names & Auto-Correction

Normalize user tool names immediately during P0:

| User Input Variants | Canonical Name | Primary Role | Native Scripting / API |
|---|---|---|---|
| `blender`, `blander`, `bpy` | **Blender** | Appearance, CMF lookdev, cutaway/exploded renders, rapid internal assembly | `bpy`, `bmesh`, `mathutils` (Python) |
| `rhino`, `rhinoceros`, `rhino3d` | **Rhino** | Industrial design NURBS surfacing, precision Class-A shells, STEP prep | `rhinoscriptsyntax`, `Rhino.Geometry` (RhinoCommon) |
| `maya`, `autodesk maya` | **Maya** | Product visualization, animation, exploded-view staging | `maya.cmds`, `maya.api.OpenMaya` (Python) |
| `3ds max`, `3dsmax`, `max` | **3ds Max** | Commercial lookdev, studio product rendering | `pymxs`, `MAXScript` |
| `solidworks`, `sw` | **SOLIDWORKS** | Parametric mechanical engineering, sheet/molded enclosures, mates & tolerances | Windows COM API (`win32com.client` -> `SldWorks.Application`) |
| `fusion`, `fusion 360`, `fusion360` | **Fusion 360** | Integrated ECAD/MCAD parametric enclosure & assembly | `adsk.core`, `adsk.fusion` (Python Add-In / Script) |
| `catia`, `catia v5`, `catia v6` | **CATIA** | Enterprise automotive/appliance surfacing & top-down assemblies | `pycatia` / Windows COM Automation (`CATIA.Application`) |

If the user specifies `blander`, silently normalize it to **Blender** and proceed without lecturing.

## 2. Dual-Track Modeling Architecture

Separate **appearance/visualization** from **precision engineering**:

- **Track A — Visual / CMF / Exploded Lookdev**: **Blender**, **Maya**, **3ds Max**
  - Best for Level A (Concept) and presentation deliverables of Level B/C (multi-angle exterior stills, half-section cutaways, labeled exploded views, studio lighting, realistic brushed metal / ceramic glass / PBT / copper materials).
  - Mesh-native exchange formats: **GLB (glTF 2.0)** preferred for PBR portability; **FBX** / **OBJ** as fallbacks.
- **Track B — Precision NURBS / Parametric CAD / Manufacturing Tolerances**: **Rhino**, **SOLIDWORKS**, **Fusion 360**, **CATIA**
  - Best for wall-thickness control, draft angles, rib/boss clearances, snap-fits, tolerance stackup, moldability, and direct PCB STEP mating.
  - Solid-native exchange format: **STEP (AP214 / AP242 `.step`/`.stp`)**; Rhino native **`.3dm`**.
- **Cross-Track Exchange Rule**:
  - Pass **exact mechanical solids and PCB assemblies** between tools as **STEP** (never STL/OBJ for mating geometry).
  - Pass **render-ready visual meshes and PBR materials** to DCC / web viewers as **GLB** or **FBX**.

## 3. Software-Specific Connection & Bridge Protocol

### Blender (Three Execution Modes — All Mandatory)
Scripts under `scripts/3d_scripts/` (such as `scripts/3d_scripts/build_induction_cooker.py`) MUST work across all three execution paths:
1. **Headless CLI (Zero Host Dependency)**:
   ```bash
   blender -b --python scripts/3d_scripts/build_induction_cooker.py -- --output ./out
   ```
2. **Live Blender MCP (When Host Exposes Blender MCP)**:
   - Prefer calling the host's Blender MCP tool (e.g. `execute_blender_code`) to build inside the live Blender session, then visually inspect with `look` / viewport screenshots.
   - Always check addon status / scene info first; never hardcode localized shader node names—look up nodes by `node.type == "BSDF_PRINCIPLED"`.
3. **Interactive Script Inside Blender**:
   - Users can open `build_induction_cooker.py` directly in Blender's Scripting workspace and run it without CLI flags (defaults to safe output directory and interactive scene creation).

### Rhino
- Use `rhinoscriptsyntax` for quick procedural geometry and `Rhino.Geometry` (RhinoCommon) for exact B-Rep Booleans, fillets, and STEP/3DM export.
- Native export: `.3dm` (preserves layers, NURBS surfaces, materials) and `.step` for downstream MCAD/ECAD.

### Maya
- Use `maya.cmds` (or `maya.api.OpenMaya` for heavy meshes).
- Exchange via **FBX** (preserves hierarchy, pivots, camera framing) or **OBJ**; note Maya defaults to **Y-up** and **cm**—convert coordinates explicitly when importing Z-up/mm assemblies.

### 3ds Max
- Use `pymxs` (Python wrapper over MAXScript) or `MAXScript`.
- Native Z-up; verify system units (`units.SystemType = #millimeters`) before importing STEP/FBX/GLB.

### SOLIDWORKS
- Windows COM API via `win32com.client.Dispatch("SldWorks.Application")`.
- **Preflight requirement**: Always test live COM connectivity and confirm a SOLIDWORKS instance/license responds before emitting batch rebuild calls. If unavailable, emit clean parametric macro code + STEP specs instead of pretending execution succeeded.
- Internal API length unit is **meters** (`mm * 0.001`).

### Fusion 360
- Python API via `adsk.core` and `adsk.fusion` inside Fusion's Scripts & Add-Ins runtime.
- Internal API length unit is **centimeters** (`mm * 0.1`); always convert explicitly.
- Supports direct STEP export and native PCB-to-3D sync.

### CATIA
- Connect via `pycatia` or Windows COM Automation (`win32com.client.Dispatch("CATIA.Application")`).
- **Preflight requirement**: Verify CATIA session and valid workbench license (Part Design / Assembly Design / GSD) before running automation. Native units default to **mm**.

### Cross-Tool Abstraction: CodeToCAD
- See `references/ecad-platforms.md` for `codetocad` usage. Always probe the target backend first; if alpha/backend support fails, fall back immediately to the native software API above.

## 4. Hard Unit & Coordinate Constraints

1. **Canonical Internal Unit = Millimeters (`mm`)**:
   - Every schema (`part.schema.json`), KB record, domain card, and `stackup_check.py` input operates strictly in **mm**.
   - Convert at API boundaries only:
     - **Blender (`bpy`) / SOLIDWORKS COM / CodeToCAD float**: `value_m = value_mm * 0.001`
     - **Fusion 360 (`adsk.fusion`) / Maya**: `value_cm = value_mm * 0.1`
2. **KiCad 2D PCB -> 3D Z-Up Coordinate Transform**:
   - KiCad `.kicad_pcb` uses **X right (+X)** and **Y down (+Y)** with board top face facing out of the screen.
   - When mapping onto a 3D **Z-up** scene (Blender / Rhino / 3ds Max / CATIA):
     - `x_3d = x_kicad - board_origin_x`
     - `y_3d = -(y_kicad - board_origin_y)` (MANDATORY sign flip!)
     - **Top-side component (`side == "top"`)**: sits on `z_pcb_top = z_pcb_center + pcb_thickness / 2`, oriented upright (`rot_x = 0°`), `rot_z = +rot_kicad`.
     - **Bottom-side component (`side == "bottom"`)**: sits on `z_pcb_bottom = z_pcb_center - pcb_thickness / 2`, flipped `180°` around X (`rot_x = 180°`), extending downward (`-Z`).
   - Copying KiCad `(x, y)` directly without `y_3d = -y_kicad` or side-flipping mirrors the layout or embeds parts inside the PCB substrate.
3. **Preserving Existing User Models**:
   - When modifying a user-provided `.blend`, `.3dm`, `.step`, or CAD assembly, keep all unrequested geometry dimensions, global scale, camera perspective, and world orientation unchanged. Isolate new/modified parts inside a dedicated collection/layer or non-destructive copy.
