# Precision Micro-Details, True 3D Threaded Bores & Fastener Standards (`v3.4.0`)

Eliminates "smooth cylinder hole" and "rivet sphere" toy defects by encoding exact **ISO 261/262**, **ISO 68-1**, **ISO 10664 / 14581 / 14583**, **DIN 912**, **ISO 10642**, **DIN 76-1**, and **Ruthex / CNC Kitchen** dimensions — implemented in pure `bmesh` by [`scripts/3d_scripts/precision_detail_kit.py`](../scripts/3d_scripts/precision_detail_kit.py) and stored in [`assets/cmf_design_systems_v34.json`](../assets/cmf_design_systems_v34.json).

---

## 1. ISO 68-1 60° Metric Thread Equations & `bmesh` Profile Ratios

- Triangle height: `H = (sqrt(3)/2) * P = 0.866025 * P`
- Pitch diameter: `d2 = D2 = D - 0.649519 * P`
- Basic minor diameter (`D1` internal, `d1` external): `d1 = D - 1.082532 * P`
- External rounded-root min diameter (`H/6`): `d3 = D - 1.226869 * P`
- Working engagement depth: `5H/8 = 0.541266 * P`
- **External (male) flat ratios**: crest flat = **`P/8` (12.5%)**, root flat = **`P/4` (25%)**.
- **Internal (female) flat ratios**: crest (minor bore) flat = **`P/4` (25%)**, root flat = **`P/8` (12.5%)**.
- **Mandatory `45°` lead-in chamfers (`BOSL2` `blunt_start` convention)**:
  - **External male**: taper first/last `0.5–1.0 * P` down to `d1` so screw tips never create razor triangles.
  - **Internal female**: widen bore mouth via `45°` chamfer from `D1` out to **`D + 0.35 * P`** (min `1.05 * D`) so internal threads catch clean specular rim highlights into the tapped hole.

| Size | Major `D` | Pitch `P` | `H` | Minor `d1` | Pitch `d2` | Tap Drill (~75% eng.) | Torx | `A` / `B` (mm) | `DIN 912` `dk`/`k`/`s` | `ISO 14581` `dk`/`k` | `DIN 76-1` `dg`/`g2_B` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **M1.6** | 1.60 | 0.35 | 0.303 | 1.221 | 1.373 | 1.25 | T5 | 1.50 / 1.10 | 3.0 / 1.6 / 1.5 | 3.20 / 0.95 | 1.04 / 0.88 |
| **M2** | 2.00 | 0.40 | 0.346 | 1.567 | 1.740 | 1.60 | **T6** | 1.75 / 1.27 | 3.8 / 2.0 / 1.5 | 3.80 / 1.20 | 1.30 / 1.00 |
| **M2.5** | 2.50 | 0.45 | 0.390 | 2.013 | 2.208 | 2.05 | **T8** | 2.40 / 1.75 | 4.5 / 2.5 / 2.0 | 4.70 / 1.50 | 1.78 / 1.12 |
| **M3** | 3.00 | 0.50 | 0.433 | 2.459 | 2.675 | 2.50 | **T10** | 2.80 / 2.05 | 5.5 / 3.0 / 2.5 | 5.50 / 1.65 | 2.20 / 1.25 |
| **M4** | 4.00 | 0.70 | 0.606 | 3.242 | 3.545 | 3.30 | **T20** | 3.95 / 2.85 | 7.0 / 4.0 / 3.0 | 8.40 / 2.70 | 2.88 / 1.75 |
| **M5** | 5.00 | 0.80 | 0.693 | 4.134 | 4.480 | 4.20 | **T25** | 4.50 / 3.25 | 8.5 / 5.0 / 4.0 | 9.30 / 2.70 | 3.72 / 2.00 |
| **M6** | 6.00 | 1.00 | 0.866 | 4.917 | 5.350 | 5.00 | **T30** | 5.60 / 4.05 | 10.0 / 6.0 / 5.0 | 11.30 / 3.30 | 4.30 / 2.50 |

---

## 2. Knurled Brass Heat-Set Inserts (Internal + External Realism)

| Part | Thread | Length `L` | OD `d1` | Pilot `d2` | Rec. Hole `d3` | Min. Wall | Int. Minor `D1` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RX-M2x4** | M2 | 4.0 | 3.6 | 3.1 | 3.2 | 1.3 | 1.567 |
| **RX-M2.5x5.7** | M2.5 | 5.7 | 4.6 | 3.9 | 4.0 | 1.6 | 2.013 |
| **RX-M3x5.7** | M3 | 5.7 | 4.6 | 3.9 | 4.0 | 1.6 | 2.459 |
| **CK-M3-Voron** | M3 | 4.0 | 5.0 | 4.25 | 4.4 | 1.3 | 2.459 |
| **RX-M4x8.1** | M4 | 8.1 | 6.3 | 5.5 | 5.6 | 2.1 | 3.242 |

**Critical rule**: Never model a screw bore as a bare smooth cylinder. Every visible tapped hole or heat-set insert MUST invoke `add_internal_threaded_boss(...)` so real helical female ridges + `45°` golden mouth chamfer appear in macro renders and cutaways.

---

## 3. CNC Micro-Detail Separation Checklist

1. **Undercut thread relief groove (`DIN 76-1`)** right below every screw head (`dg = d - 1.6 * P`) for crisp dark neck shadowing.
2. **True 6-lobe Torx (`ISO 10664`) drive recess** via `r(θ) = (A+B)/4 + ((A-B)/4) * cos(6θ)` with darkened inner cavity material.
3. **Chamfered recessed port bezels**:
   - **USB-C**: shell OD `8.94 × 3.16 mm`, panel clearance `+0.15 mm/side`, framed by `0.3–0.6 mm × 45°` chamfered metallic collar + recessed tongue.
   - **3.5 mm TRS**: `Ø6.1–8.2 mm` bezel collar, stepped inner dark bore, gold ring hint.
   - **4.4 mm Pentaconn balanced (`JEITA RC-8141C`)**: PCB-mount milled circular stepped collar (never generic nut), recessed dark cavity + gold sleeve hint.
4. **Engraved radial dial ticks & `±45°` 4-facet diamond knurling** with stepped dark neck relief & `C0.6` top chamfer lip.
5. **De-burred O-ring gland edge breaks**: `0.13–0.25 mm` rim chamfers so gasket grooves catch subtle machined specular lines.

---

## 4. Open-Source Precision Hardware References

- `BelfrySCAD/BOSL2` (`BSD-2-Clause`): https://github.com/BelfrySCAD/BOSL2 (`threading.scad`, `screws.scad`)
- `build123d/bd_warehouse` (`Apache-2.0`): https://github.com/build123d/bd_warehouse
- `shaise/FreeCAD_FastenersWB` (`LGPL-2.0+`): https://github.com/shaise/FreeCAD_FastenersWB

*(Use GrabCAD/Printables user models strictly as silhouette reference unless explicitly CC0/MIT/BSD.)*
