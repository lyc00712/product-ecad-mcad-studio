# Fine Parametric Package Geometry Recipes (Zero Bare Boxes)

Consult this guide alongside `assets/package_recipes/*.json` whenever building components with `scripts/3d_scripts/fine_package_builder.py` or restoring materials on imported STEP/GLB/OBJ meshes with `scripts/3d_scripts/model_importer.py`.

## 1. Visual Craft Standard

Every visible component MUST be a multi-part, multi-material hierarchy (parent `Empty` holding distinct body, metallic contact/lead, and auxiliary detail meshes). A single-material rectangular prism is **STRICTLY FORBIDDEN** in any rendered deliverable (except when the user explicitly requests `blockout` draft mode).

### Mandatory Multi-Material Palette
- **`Solder_Tin`**: Metallic pins, gull-wing leads, SMD end caps, solder fillets (`Base Color ≈ (0.78, 0.80, 0.83)`, `Metallic = 0.95`, `Roughness = 0.22–0.25`).
- **`Body_Epoxy_Matte`**: IC / TO-220 / bridge rectifier epoxy mold compound (`Base Color ≈ (0.035, 0.037, 0.042)`, never pure `0.0` black; `Metallic = 0.0`, `Roughness = 0.36–0.42`).
- **`Aluminum_Brushed`**: Heatsinks, electrolytic cans, TO-220 tabs (`Base Color ≈ (0.80, 0.82, 0.85)`, `Metallic = 0.94`, `Roughness = 0.24`).
- **`Copper_Enameled`**: Edge-wound flat induction coil, choke windings (`Base Color ≈ (0.86, 0.40, 0.16)`, `Metallic = 0.95`, `Roughness = 0.20`).
- **`Ferrite_MnZn_Dark`**: Soft-magnetic radial flux bars & choke cores (`Base Color ≈ (0.09, 0.095, 0.105)`, `Metallic = 0.20`, `Roughness = 0.56`).

## 2. Package-by-Package Construction Rules

| Package Family | Required Sub-Parts | Metallic Contact Geometry | Surface Detail / Marking |
|---|---|---|---|
| **SMD Resistor / MLCC Capacitor** (`0402`/`0603`/`0805`/`1206`) | Chamfered dielectric body (tan ceramic for MLCC, dark coat for resistor) + 2 wrap-around end caps + bottom solder fillets | Both end caps wrap top/sides/bottom and touch PCB flush | Top value marking texture (`103` = 10 kΩ, `105` = 1 µF — verify EIA code!) |
| **Aluminum Electrolytic Cap** (THT / SMD) | Aluminum inner can + colored shrink sleeve + recessed **K / cross pressure-relief vent score** on aluminum top + dark bottom rubber bung + 2 tinned leads (or SMD plastic base + 2 bent solder tabs) | 2 cylindrical tinned leads / SMD flat feet | Cylindrical UV negative-stripe & voltage/capacitance sleeve texture |
| **MKP Film Box Capacitor** (X2 / DC-Link / Resonant) | Chamfered yellow/black/red polypropylene shell + recessed epoxy potted underside + 2 thick tinned copper leads | 2 heavy leads (`Ø0.9–1.0 mm`) touching PCB pads | Crisp top UV spec silkscreen (`MKP-X2 2.0uF 275V~`, `0.30uF 1200V`) |
| **QFP / LQFP MCU** | Chamfered matte epoxy body + recessed **Pin-1 circular dimple** + laser-etched top label | All 4 sides populated at exact pitch (`0.5–0.8 mm`) with **3-segment gull-wing leads** (horizontal shoulder -> angled knee -> flat solder toe resting on PCB) | Laser-etched IC part number texture |
| **SOIC / SOP / DIP / QFN** | Chamfered epoxy body + Pin-1 dimple/notch + laser label | SOIC/SOP: 2-sided gull-wing leads; DIP: 2-sided shouldered vertical pins; QFN: exposed perimeter flat solder lands + bottom thermal pad | Laser-etched marking |
| **TO-220 / TO-247 IGBT & GBU Bridge** | Chamfered epoxy body + **metallic heatsink tab with real circular mounting hole (`Ø3.2–3.6 mm`)** + M3 fastener screw + silicone insulating pad | 3 stepped tinned leads (`2.54 mm` / `5.45 mm` pitch) or 4 bridge leads | Laser-etched MPN on front face |
| **Extruded Aluminum Heatsink** | Solid base plate + thick semiconductor mounting wall + **8–20 thin parallel extruded fins** aligned along fan airflow | Brushed aluminum metallic profile + M3 screw bosses | Optional ambientCG brushed metal PBR roughness/normal |
| **Common-Mode / DC Choke** | Slotted nylon bobbin base + toroidal/drum ferrite core + multi-turn wound copper coils | 2–4 tinned pins exiting bobbin base onto PCB | Distinct copper wire turns over dark ferrite |
| **Terminal Block / JST Header** | Molded nylon housing with real recessed cavities / latch rim | Visible internal brass terminal clamps / steel screws / vertical tinned pin posts inside cavities | Distinct metal-inside-nylon contrast |
| **Axial Cooling Fan** | Chamfered square housing with 4 real corner mounting holes + circular shroud + central motor hub with label disc + **7–11 twisted aerodynamic blades** | Red & black Bezier power lead wires exiting housing | Hub label decal |
| **Piezo Buzzer** | Matte black cylindrical shell + **real recessed circular top acoustic aperture revealing internal brass piezo disc** | 2 bottom tinned pins | `+` polarity indicator |
| **Induction Coil Assembly** | **Rectangular-cross-section flat copper wire edge-wound spiral** + radial-ribbed PBT/Bakelite frame + **6–8 radial Mn-Zn ferrite bars seated in underside slots** + central metal-cap/silicone-boot pan NTC with thin twisted signal wire | Heavy flat copper leads routed down to M4 brass PCB posts | Distinct copper ribbon edges & matte dark ferrite |

## 3. Imported Model Post-Processing (`model_importer.py`)

When an external STEP/GLB/WRL/OBJ model is imported:
1. Check vertex count: if an alleged fine model has only `8` vertices (pure cube), flag `suspicious_box_model` and automatically fall back to `fine_package_builder.py`.
2. Normalize scale against `bbox_mm` (fixing `mm`/`m` or VRML `2.54 mm` KiCad unit mismatches) and shift bottom-center to local `(0, 0, 0)`.
3. Apply non-destructive Decimate LOD1 when a single part exceeds `100,000` triangles; share mesh datablocks across identical repeated SMD packages to conserve RAM (critical on 16 GB machines).
4. Restore multi-materials: match existing material names (`PIN`, `LEAD`, `TERMINAL`, `PAD`, `TAB`, `BODY`, `ALUMINUM`) or classify elongated low-Z metallic protrusions as `Solder_Tin`, metallic tabs/cans as `Aluminum_Brushed`, and main dielectric shells as `Body_Epoxy_Matte`.
