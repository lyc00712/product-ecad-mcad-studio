# Open-Source Code-CAD, Watertight Mesh & ECAD-as-Code CI Ecosystem (v3.3.0)

Bridges `product-ecad-mcad-studio` with the modern open-source programmatic CAD (B-Rep STEP), watertight mesh repair, and declarative ECAD CI ecosystem—keeping **zero mandatory third-party dependencies** while emitting ready-to-run scripts and configs whenever users target manufacturing-grade STEP, FreeCAD, OpenSCAD, or automated KiCad CI.

---

## 1. Programmatic B-Rep STEP & Watertight Mesh Code-CAD Ecosystem

| Tool / GitHub Repo | License | Core Capability | When to Use |
| :--- | :--- | :--- | :--- |
| **`build123d`** (`github.com/build123d/build123d`) + **`bd_warehouse`** (`github.com/build123d/bd_warehouse`) | Apache-2.0 | Modern Python context-manager B-Rep CAD over OpenCASCADE (`BuildPart`, `BuildSketch`, `loft`, `offset` shell, `fillet`, `chamfer`, native `export_step` & `export_gltf`) + parametric ISO/ANSI fasteners, threads, bearings & gears. | **Default Code-CAD choice** when users want exact NURBS/B-Rep `.step` enclosures & parametric hardware directly from Python without proprietary CAD. |
| **`CadQuery`** (`github.com/CadQuery/cadquery`) + **`cq_warehouse`** (`github.com/gumyr/cq_warehouse`) | Apache-2.0 | Fluent `Workplane` Python B-Rep API + mature chain/sprocket/bottle-thread hardware library. | Legacy CadQuery pipelines or specialized `cq_warehouse` parts not yet ported to `bd_warehouse`. |
| **`BOSL2`** (`github.com/BelfrySCAD/BOSL2`) | BSD-2-Clause | OpenSCAD v2 standard library: tolerance-compensated metric screws/nut traps (`screws.scad`), dovetail/snap-fit joiners (`joiners.scad`), living hinges (`hinges.scad`), gears (`gears.scad`). | Lightweight 3D-printed enclosures & mechanical joinery without installing OpenCASCADE. |
| **`Manifold` (`manifold3d`)** (`github.com/elalish/manifold`) + **`trimesh`** (`github.com/mikedh/trimesh`) + **`cascadio`** (`github.com/mikedh/cascadio`) | Apache-2.0 / MIT *(cascadio wraps OCCT LGPL wheels)* | Guaranteed-watertight C++ CSG booleans (`trimesh.boolean.difference(..., engine="manifold")`), `is_watertight`/`fill_holes`/`fix_normals` mesh QA, and headless STEP→GLB tessellation (`cascadio`). | Preventing degenerate Blender boolean failures and verifying watertight `.stl`/`.glb` before 3D printing or web/Blender lookdev. |

### Minimal `build123d` B-Rep Enclosure Pattern (Use `scripts/dfm_audit.py emit-cad --format build123d`)
```python
from build123d import (
    Axis, BuildPart, BuildSketch, Plane, Rectangle,
    chamfer, export_gltf, export_step, extrude, fillet, offset,
)

with BuildPart() as enc:
    with BuildSketch(Plane.XY):
        Rectangle(90.0, 60.0)
    extrude(amount=28.0)
    fillet(enc.edges().filter_by(Axis.Z), radius=4.0)
    chamfer(enc.edges().filter_by(lambda e: e.bounding_box().max.Z < 0.5), length=0.8)
    offset(amount=-2.2, openings=enc.faces().sort_by(Axis.Z)[-1])

export_step(enc.part, "enclosure.step")
export_gltf(enc.part, "enclosure.glb", binary=True, linear_deflection=0.05)
```

### Watertight Mesh Boolean Check (`manifold3d` + `trimesh`)
```python
import trimesh

mesh_a = trimesh.load("enclosure.glb", force="mesh")
mesh_b = trimesh.creation.cylinder(radius=4.0, height=20.0)
cut = trimesh.boolean.difference([mesh_a, mesh_b], engine="manifold")
if not cut.is_watertight:
    cut.fill_holes()
    trimesh.repair.fix_normals(cut)
assert cut.is_watertight and cut.is_volume, "Mesh failed watertight/volume QA"
```

---

## 2. ECAD-as-Code, Bidirectional MCAD & Declarative KiCad CI

| Tool / GitHub Repo | License | Core Capability | Best Fit vs Native KiCad 9 |
| :--- | :--- | :--- | :--- |
| **`KiBot`** (`github.com/INTI-CMNB/KiBot`) | AGPL-3.0 (external CLI/Docker) | Declarative `kibot.yaml` headless KiCad 8/9 CI: ERC/DRC preflights, Gerbers, Excellon, BOM, STEP, Interactive HTML BOM (`ibom`), raytraced `render_3d`, and `blender_export` (`pcb2blender`). | Reproducible multi-fab CI pipelines (`ghcr.io/inti-cmnb/kicad9_auto_full:latest`). Emit config via `scripts/dfm_audit.py emit-cad --format kibot`. |
| **`KiCad StepUp`** (`github.com/easyw/kicadStepUpMod`) | AGPL-3.0 (FreeCAD addon) | **Bidirectional FreeCAD ↔ KiCad** push/pull: import `.kicad_pcb` + STEP components into FreeCAD for enclosure & collision design, then push revised `Edge.Cuts` & mounting holes back to `.kicad_pcb`. | Closing the true bidirectional ECAD↔MCAD revision loop (beyond one-way `kicad-cli` STEP export). |
| **`InteractiveHtmlBom`** (`github.com/openscopeproject/InteractiveHtmlBom`) | MIT | Clickable standalone HTML assembly/soldering guide with pad & pin-1 highlight (`generate_interactive_bom`). | Human prototype assembly & lab bring-up deliverable alongside Gerber/BOM. |
| **`KiKit`** (`github.com/yaqwsx/KiKit`) | MIT | Programmatic & CLI PCB panelization (`kikit panelize`: V-cuts, mouse bites, rails, fiducials, tooling holes) & fab packaging. | Multi-board fabrication panels & automated JLCPCB/PCBWay panel delivery. |
| **`atopile`** (`github.com/atopile/atopile`) | MIT | Code-first `.ato` hardware DSL with typed interfaces, reusable modules, LCSC/JLCPCB selection (`ato build`), targeting KiCad layout. | Git-diffable modular digital/power blocks where AI agents compose typed sub-circuits. |
| **`tscircuit`** (`github.com/tscircuit/tscircuit`) | MIT | TypeScript/React TSX (`<board>`, `<chip>`, `<trace>`) compiling to Circuit JSON, browser 3D/SVG (`tsci dev`), Gerbers & KiCad converters. | Zero-KiCad-install browser/TS hardware prototyping and instant web preview. |
| **`SKiDL`** (`github.com/devbisme/skidl`) | MIT | Python-native netlist scripting reading KiCad v5–v9 symbol libs with PySpice/ngspice simulation hooks. | Algorithmically generated matrices/mux trees or NumPy-computed filter networks. |

### Optional Headless Install Commands (User Opt-In Only)
```bash
pip install build123d bd_warehouse manifold3d trimesh cascadio kibot kikit skidl
npm install -g tscircuit   # provides `tsci` CLI
# Optional KiCad 9 CI Docker:
# docker run --rm -v "$(pwd)":/workdir -w /workdir ghcr.io/inti-cmnb/kicad9_auto_full:latest kibot -c kibot.yaml
```

---

## 3. Optional Open-Source CAD/ECAD MCP Servers & Open Hardware Compliance

- **Optional Live MCP Companions**:
  - `freecad-mcp` (`github.com/neka-nat/freecad-mcp`, MIT, `uvx freecad-mcp`)
  - `KiCAD-MCP-Server` (`github.com/mixelpixx/KiCAD-MCP-Server`, MIT) / `Seeed-Studio/kicad-mcp-server`
  - `build123d-mcp` (`uv tool run --python 3.12 build123d-mcp@latest`) & `CAD Sketcher` (`github.com/hlorus/CAD_Sketcher`, GPL-3.0-or-later, inside Blender)
  - Prefer active host MCPs when connected; otherwise emit standalone scripts cleanly.
- **Open Hardware Registries & STEP Redistribution Red Lines**:
  - **Safe / Cleared Open Sources**: **OSHWA Certification Directory & REST API** (`certification.oshwa.org` — note: certification requires modifiable native CAD `.FCStd`/`.scad`/`.py`/`.kicad_pcb`, not only `.stl`), **Kitspace** (`kitspace.org`), **`bd_warehouse`**, **`BOSL2`**, **KiCad Official 3D**, **ambientCG / Poly Haven (CC0)**, and **Gridfinity** modular mechanical standards.
  - **Redistribution-Restricted (DO NOT Bundle Raw STEP into Public/OSHW Repos)**: **McMaster-Carr STEP** (evaluation/purchase use only — reference part numbers in BOM or generate open replacements via `bd_warehouse`/`BOSL2`) and **TraceParts STEP** (prohibits standalone raw CAD redistribution outside integrated assemblies).
  - **Unverified IP Risk**: **GrabCAD Community Library** uploads frequently lack explicit SPDX licenses or mirror proprietary vendor STEP files — keep in project-local `inbox_models/` only, never bundle into public Skills.
