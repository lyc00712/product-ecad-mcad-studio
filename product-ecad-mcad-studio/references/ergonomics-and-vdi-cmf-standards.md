# Human Factors, Anthropometrics, VDI 3400 / Mold-Tech CMF Textures & Micro-Craft (v3.3.0)

Quantitative ergonomics (NASA-STD-3001 / ANSUR / MIL-STD-1472), official injection-molding texture-to-PBR tables (**VDI 3400** & **Mold-Tech**), and physical micro-craft specifications (speaker grilles, light-pipes, dead-front micro-perforations, strain-relief boots, silicone feet). Machine-readable lookup: `assets/ergonomics_and_vdi_textures.json` & `scripts/dfm_audit.py vdi-lookup`.

---

## 1. Public-Domain Anthropometrics & Manual Controls (mm, °, N, mN·m)

- **Adult Hand Envelope (5th → 95th Percentile, NASA-RP-1024 / ANSUR II / Dreyfuss)**:
  - Hand length: `158–221 mm` · Hand breadth (excl. thumb): `69–93 mm` · Thumb breadth: `18.6–26.4 mm` · Inside cylindrical grip Ø: `38–57 mm` · Handheld thumb natural reach arc: **`55–75 mm`** from palm corner.
- **Grips, Handles & Controls (MIL-STD-1472 / NIOSH / Kodak / Alps EC11)**:
  - **Cylindrical Power Grip**: Optimal **`Ø 30–45 mm`** (sweet spot **`34–38 mm`**; max `50 mm`); use oval/chamfered cross-section to resist axial slip.
  - **Precision Pinch Grip**: **`Ø 8–14 mm`** (styluses, probes, fine precision shafts).
  - **Grab / Loop Handle Opening**: Bar `Ø 25–32 mm`; opening height **`≥ 35 mm`** bare (`≥ 50 mm` gloved); width **`≥ 95–110 mm`** bare (`≥ 115–130 mm` gloved); rear knuckle clearance `≥ 50 mm`.
  - **Rotary Knobs & Encoders**: Consumer `Ø 16–45 mm`; edge-to-edge gap **`≥ 20–25 mm`** (`13–19 mm` MIL min); consumer detent torque **`10–40 mN·m`** (Alps EC11 typ. `10 ± 7 mN·m`, smooth `3–10 mN·m`).
  - **Pushbuttons & Tactile Keys**: Standard pitch `18–19 mm`; button `Ø ≥ 8–12 mm` (`≥ 15 mm` keypad); actuation force **`1.5–4.0 N`** (`150–400 gf`); tactile snap travel **`0.25–0.8 mm`** (`0.15–0.3 mm` ultra-low SMT).
  - **Console Tilt & Wrist Torque**: Desktop/appliance control fascia tilt **`15°–35°`**; display off-axis `≤ 35°`. Keep single-hand tools `≤ 1.4 kg` (precision `≤ 0.5 kg`) and align heavy mass (motor/cells) coaxially with the grip palm center so static wrist torque `τ = m·g·d → 0` ("bend the tool, not the wrist").

---

## 2. Official VDI 3400 & Mold-Tech Texture Standards → Draft Angle & Blender PBR

### 2.1 VDI 3400 (EDM Spark-Erosion) Complete Mapping
| VDI Grade | `Ra` (µm) | `Rz` (µm) | Min Draft PA / ABS / PC (°) | Tactile Finish | Blender PBR `Roughness` | Blender `Bump` Dist (mm) |
| :---: | :---: | :---: | :---: | :--- | :---: | :---: |
| **VDI 12** | `0.40` | `1.50` | `0.5 / 0.5 / 1.0` | Light satin smooth matte | `0.28–0.34` | `0.02–0.03` |
| **VDI 15** | `0.56` | `2.40` | `0.5 / 0.5 / 1.0` | Consumer electronics fine matte | `0.33–0.38` | `0.03–0.05` |
| **VDI 18** | `0.80` | `3.30` | `0.5 / 0.5 / 1.0` | Fine scatter matte (hides flow lines) | `0.38–0.45` | `0.06–0.09` |
| **VDI 21** | `1.12` | `4.70` | `0.5 / 0.5 / 1.0` | Appliance / automotive interior matte | `0.45–0.52` | `0.09–0.12` |
| **VDI 24** | `1.60` | `6.50` | `0.5 / 1.0 / 1.5` | Medium-fine enclosure grain | `0.52–0.58` | `0.12–0.16` |
| **VDI 27** | `2.24` | `10.50` | `1.0 / 1.5 / 2.0` | Noticeable fine pebble grain | `0.58–0.65` | `0.18–0.24` |
| **VDI 30** | `3.15` | `12.50` | `1.5 / 2.0 / 2.0` | Non-slip tactile grip texture | `0.65–0.72` | `0.25–0.35` |
| **VDI 33** | `4.50` | `17.50` | `2.0 / 2.5 / 3.0` | Coarse industrial matte | `0.70–0.76` | `0.35–0.45` |
| **VDI 36** | `6.30` | `24.00` | `2.5 / 3.0 / 4.0` | Deep rugged utility grain | `0.75–0.80` | `0.45–0.60` |
| **VDI 39** | `9.00` | `34.00` | `3.0 / 4.0 / 5.0` | Very coarse spark-eroded utility | `0.78–0.84` | `0.60–0.80` |
| **VDI 42** | `12.50` | `48.00` | `4.0 / 5.0 / 6.0` | Heavy cast-like coarse texture | `0.82–0.88` | `0.80–1.10` |
| **VDI 45** | `18.00` | `69.00` | `5.0 / 6.0 / 7.0` | Extreme EDM (use displacement close-up) | `0.85–0.92` | `1.10–1.50` |

*Add `+0.5°–1.5°` draft for glass-filled resins (`PA66-GF30`, `PC-GF20`). Convert `Bump` distance from mm to meters (`× 0.001`) in Blender.*

### 2.2 Representative Mold-Tech (Standex Chemical Etch) Series
- **`MT-11000`** (`10.2 µm` etch, `1.0°` draft) · **`MT-11010`** (`25.4 µm`, `1.5°`, fine electronics stipple) · **`MT-11020`** (`38.1 µm`, `2.25–2.5°`, appliance stipple) · **`MT-11030`** (`50.8 µm`, `3.0°`, tool housing) · **`MT-11040`** (`76.2 µm`, `4.5°`, medium-coarse) · **`MT-11050`** (`114.3 µm`, `6.5–7.0°`, heavy leather-like) · **`MT-11100`** (`152.4 µm`, `9.0°`, extra-heavy rugged) · **`MT-11200`** (`76.2 µm`, `4.5°`, automotive leather) · **`MT-11500`** (`12.7 µm`, `1.0–1.5°`, low-gloss micro-texture). Rule: `+1.0°–1.5°` per `25 µm` (`0.001"`) etch depth.

---

## 3. Product Micro-Craft Details (Acoustic Grilles, Dead-Front LEDs, Flex Boots & Feet)

- **Acoustic / Airflow Grilles**:
  - **60° Staggered Circular Open Area Ratio**: `OAR_60 = 0.9069 * (d / p)²` (`90°` inline: `0.7854 * (d / p)²`).
  - Targets: Hi-Fi / high-airflow **`40–60%`**; standard consumer audio **`30–40%`**; **`< 25%` muffles high frequencies**! Keep injection-molded web `p - d ≥ 0.5–1.0 mm` with `0.5°–1.0°` flared exit draft.
- **Light-Pipes & Dead-Front ("Hidden-Until-Lit") Status LEDs**:
  - Air gap LED → light-pipe **`0.2–0.5 mm`** (`> 1.0 mm` causes severe crosstalk); mixing length `≥ 2–3×` pipe Ø before frosted exit; isolate adjacent LEDs with opaque black housing ribs touching PCB (`≤ 0.2–0.3 mm` gap) or elastomeric foam seals.
  - **Thinned Translucent Dead-Front**: Main wall `1.5–3.0 mm`, local LED window **`0.6–0.8 mm`** (`0.5–1.5 mm` max, VLT `10–30%`).
  - **Laser Micro-Perforation**: **`Ø 20–50 µm`** holes (invisible to naked eye `< 70–100 µm`) at `0.1–0.2 mm` pitch, or blind-thinned `50–150 µm` residual skin preserving IP sealing.
- **Cord Strain-Relief Flex Boots (UL 817 / IEC 60335)**:
  - Minimum bend radius **`≥ 4–5×` Cable OD** (`8–10×` dynamic); graduated wall taper + alternating flex slots; overmolded TPE/TPU/PVC **`Shore 60A–90A`** passing `133–156 N` (`30–35 lbf`) axial pull test.
- **Silicone / TPE Anti-Slip Feet**:
  - Nest **`25–50%`** of foot height inside a drafted (`0.5°–1.0°`) enclosure recess pocket (`H_total = D_recess + H_protrude`) to resist lateral shear peel-off:
    - `< 0.5 kg` audio/hubs: **`40A–50A`**, `H 2–3 mm`, recess `0.8–1.0 mm`.
    - `0.5–2.0 kg` laptops/peripherals: **`50A–60A`**, `H 3–5 mm`, recess `1.0–1.5 mm`.
    - `> 2.0 kg` appliances/bricks: **`60A–70A`**, `H 5–8 mm`, recess `1.5–2.5 mm` (mechanical snap-plug/screw).
