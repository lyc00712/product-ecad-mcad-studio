# Enclosure Containment, Zero-Clipping Constraints & 3D Self-Architecting Layout Guide

Every electronic component, solder lead, heatsink fin, connector housing, cooling fan, and wire harness MUST reside strictly **inside the product's physical inner shell cavity** with zero wall clipping, zero mesh penetration, and verified mechanical anchoring.

---

## 1. Hard Enclosure Containment & Zero-Clipping Red Lines (`stackup_check.py`)

Before rendering or exporting ANY product assembly, construct the full `enclosure_outer_mm` + `wall_thickness_mm` + `port_openings` + `enclosure_structures` layout JSON and run `python scripts/stackup_check.py <layout.json>` until **`error_count == 0`**:

1. **Strict Inner-Wall Containment (`enclosure_overflow` / `enclosure_wall_clipping`)**:
   - Derive `enclosure_inner_mm = enclosure_outer_mm inset by wall_thickness_mm` (typically `1.8–2.5 mm` for CNC/extruded aluminum, `2.0–3.0 mm` for injection-molded ABS/PC/PP).
   - EVERY PCB and EVERY non-port component MUST satisfy `inner_min <= comp_min` and `comp_max <= inner_max` across all three axes (`X, Y, Z`) with `>= 0.5–1.5 mm` assembly clearance (`0.05 mm` hard collision tolerance).
2. **Controlled Port-Cutout Alignment (`port_cutout_misaligned`)**:
   - Edge-facing interfaces (USB-C, USB-A, AC C8/C14 inlet, OLED window, tactile buttons, exhaust vents) MUST declare a matching `port_opening` (`wall`, `window_min_mm`, `window_max_mm`, `max_protrusion_mm`).
   - Standard CNC cutout clearance (verified from OSHWHub/JLC aluminum drawings):
     - **USB-C 16P (`9.0 × 3.3 mm` shell)**: Endplate cutout `9.6 × 3.9 mm` (`0.30 mm` clearance/side), mouth recessed `0.3–0.6 mm` inside outer face.
     - **USB-A (`12.5 × 5.1 mm` shell)**: Endplate cutout `13.0 × 6.1 mm` (`0.25–0.50 mm` clearance/side).
     - **AC C8 Inlet (`16.0 × 9.0 mm`)**: Flush/recessed snap-in bezel aligned to rear wall cutout.
     - **OLED / Display Window**: Sealed behind `0.8–1.2 mm` flush optical bezel/acrylic lens; NEVER let the display glass clip outside the front face.
3. **PCB Underside Standoff Clearance (`pcb_underside_clipping`)**:
   - Elevate every PCB on molded standoffs, brass PEM spacers, or extruded aluminum slide-in guide rails (`>= 3.0–4.0 mm` underside clearance for THT solder pins; `>= 1.5–2.0 mm` minimum for pure double-sided SMT) so leads never clip or short against the chassis floor or stiffening ribs.
4. **Internal Structural Rib / Boss / Rail Non-Interference (`enclosure_structures`)**:
   - Model screw bosses, floor stiffening ribs, partition baffles, and aluminum PCB slide ledges explicitly in `enclosure_structures` and verify zero overlap with components. Keep a `1.5–2.0 mm` component keep-out strip along PCB edges that slide into extruded aluminum channels.

---

## 2. Volumetric 3D Internal Layout Architecture (Think in 3D, Not Flat 2D)

When designing a product from scratch (or porting to another AI agent), organize the internal volume into **five coupled 3D architectural zones** before placing a single part:

| 3D Zone | Spatial Placement Rule | Mechanical & Thermal Anchoring |
|---|---|---|
| **Z1 — Outer Shell & Load-Bearing Frame** | Define outer ID envelope -> hollow with real wall thickness -> add endplates, corner screw channels, rubber feet, and ventilation grilles | All internal boards and heavy parts bolt or slide onto this frame; nothing ever floats in mid-air |
| **Z2 — Primary Power / HV Zone** | Anchor near rear/bottom AC inlet; isolate from LV logic via `>= 6.4 mm` creepage & milled PCB air slot | Tall parts (MKP X2, electrolytic caps, EE16 transformer, choke, relay) sit under the highest Z-headroom region of the shell |
| **Z3 — Digital Control & Dense SMT Zone** | Place MCU/PD controller + QFN/SOIC + dense `0603`/`0402` decoupling MLCCs + RF shield can on clean LV ground pour | Use double-sided SMT (bottom under-IC decoupling MLCCs) and 4-map PBR PCBs (copper pours, 45° traces, stitched vias, FR-4 tan cut edges) |
| **Z4 — Orthogonal / Stacked User-Interface Plane** | Mount front-facing USB-C/A ports, OLED telemetry screen, and tactile controls on a **vertical orthogonal slotted daughterboard** or front-edge mezzanine | Align every port connector directly to its CNC endplate cutout; lock daughterboard into main PCB slots or B2B headers |
| **Z5 — Thermal Extraction & Airflow Corridor** | Couple hot GaN/IGBT/SoC dies via silicone thermal pads to extruded aluminum fin bridges or chassis walls; route air cleanly from intake -> fins -> exhaust | Keep heat-sensitive electrolytics `>= 15 mm` away from hot sinks (or behind thermal baffles); never block intake/exhaust meshes |

---

## 3. Self-Architecting Product Design Blueprint Protocol (For Cross-Agent Autonomy)

Whenever an Agent is asked to design a product (even an unfamiliar category without an existing domain card), execute this deterministic **5-Step Self-Design Loop** before writing 3D code:

1. **Real-World Teardown & Reference Research**:
   - Load matching `assets/domain_cards/*.json` + `assets/experience_cards/*.md` + `assets/reference_gallery/gallery_index.json`.
   - For any unfamiliar product or component, actively search real teardowns, mechanical drawings, and macro photos (via host browser/WebSearch + `scripts/fetch_reference_images.py` into `refs/`) and inspect them visually to confirm true part anatomy, proportions, and materials.
2. **Subsystem & 3D Spatial Budget Blueprint**:
   - Decompose `Product -> Mandatory Subsystems -> Exact Component List (BOM)` with real millimeter envelopes (`L × W × H`).
   - Sketch the X/Y/Z spatial allocation table proving: `sum(Z_layers) <= inner_Z`, `port_positions == endplate_cutouts`, `HV/LV creepage >= 6.4 mm`, and `thermal_path_continuous == true`.
3. **Zero-Clipping Pre-Verification (`stackup_check.py` + `integration_audit.py`)**:
   - Export the complete placement JSON (`enclosure_outer_mm`, `wall_thickness_mm`, `port_openings`, `enclosure_structures`, `pcbs`, `components`) and pass BOTH `stackup_check.py` (`0 errors`) and `integration_audit.py metrics` BEFORE final rendering.
4. **Industrial-Grade 3D Construction (Zero Stickers, Zero Bare Boxes, 4-Map PCBs)**:
   - Build every PCB with `build_realistic_pcb_board` + `pcb_texture_gen.py` (4-map `basecolor` / `metallic` / `roughness` / `bump` + woven tan FR-4 fiberglass edges + auto-routed 45° copper traces & stitched vias).
   - Build every component with `fine_package_builder.py` + `texture_gen.py` RGBA alpha-transparent markings (ZERO rectangular sticker edges!), CC0 `pbr_physical_table.json` + OpenPBR F82 metals, and matte mineral/EDM dielectrics.
5. **Multi-Angle Visual Self-Critique (Exterior + Internal Open + Half-Section Cutaway + PCB Macro)**:
   - Render all 4 angles in Cycles under Poly Haven CC0 studio HDRI + AgX.
   - Visually audit the **Half-Section Cutaway** to prove with your own eyes that NO component clips through walls, lid, or floor, every connector aligns inside its cutout, the PCB reads like real multi-layer hardware (never a green plastic slab), and zero components look distorted or toy-like. Fix every defect and re-render until industrial grade.
