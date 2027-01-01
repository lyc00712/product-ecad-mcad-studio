# Manufacturing DFM, Structural Enclosure Craft & Tolerance Engineering (v3.3.0)

Quantitative Design-for-Manufacturing (DFM) rules across **Injection Molding**, **CNC Machining**, **Sheet Metal**, and **3D Printing (FDM / SLA / SLS / MJF)**. All deterministic checks and formulas are executable via `scripts/dfm_audit.py` and backed by `assets/dfm_engineering_rules.json`.

---

## 1. Injection-Molded Plastic Enclosures (Protolabs / Xometry / BASF / MIT 2.008)

### 1.1 Nominal Wall Thickness, Shrinkage & Snap-Fit Strain by Resin
| Resin | Morphology | Wall Range (mm) | Enclosure Target (mm) | Shrinkage (%) | Flex Modulus `E` (MPa) | Snap `ε_max` Single / Repeated (%) | Typical `μ` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **ABS** | Amorphous | `1.14–3.56` | `1.50–2.50` | `0.4–0.7` | `2100–2900` | `2.0 / 1.2` | `0.45` |
| **PC** | Amorphous | `1.02–3.81` | `1.50–3.00` | `0.5–0.7` | `2000–2400` | `3.5 / 2.0` | `0.50` |
| **PC+ABS** | Amorphous blend | `1.15–3.50` | `1.50–2.80` | `0.4–0.7` | `2200–2600` | `2.5 / 1.5` | `0.45` |
| **PA66** | Semi-crystalline | `0.76–2.92` | `1.20–2.50` | `1.0–2.0` | `2700–3100` | `3.5 / 2.0` | `0.40` |
| **POM (Acetal)** | Semi-crystalline | `0.76–3.05` | `1.20–2.50` | `0.6–2.0` | `2600–2900` | `2.5 / 1.5` | `0.30` |
| **PP** | Semi-crystalline | `0.89–3.81` | `1.50–3.00` | `1.2–2.5` | `1000–1600` | `3.5 / 2.0` | `0.40` |
| **GF30 (PA66/PBT)** | Reinforced | `1.00–3.50` | `1.50–3.00` | `0.2–0.8` | `7500–9500` | `0.8 / 0.4` | `0.40` |
| **TPE** | Elastomer | `2.03–19.05` | `2.00–4.00` | `1.0–3.0` | `10–300` | Elastomeric | `>0.60` |
| **TPU** | Elastomer | `2.03–19.05` | `2.00–4.00` | `0.5–2.0` | `20–500` | Elastomeric | `>0.55` |

- **Wall Uniformity**: Abrupt thickness transitions `≤ 1.25×`; ramp thickness changes over `≥ 3× Δt`.

### 1.2 Ribs, Draft Angles, Screw Bosses & Heat-Set Brass Inserts
- **Ribs (function of nominal wall `t`)**: Base thickness `t_rib = 0.50–0.60 × t` (`0.40–0.50×t` opposite Class-A glossy faces; **FAIL if `> 0.65×t`** due to sink marks); max height `h_rib ≤ 2.5–3.0 × t`; spacing `≥ 2.0–3.0 × t`; base fillet `0.25–0.50 × t`; draft `0.5°–1.0°/side`; min tip width `≥ 0.50 mm`.
- **Draft Angles**: Smooth polished `0.5°–1.0°`; matte EDM (`VDI 18–27`) `1.5°–2.0°`; textured surfaces add **`+1.0° to +1.5°` per `0.025 mm` (`0.001"`) of texture depth** (`+0.5°` per `25 mm` draw depth beyond `50 mm`; metal-on-metal shutoffs `≥ 3.0°`).
- **Screw Bosses (Self-Tapping)**: `OD = 2.0–2.4 × ID`; keep boss wall `≤ 0.60 × t` or add a cored volcano relief at base + `2–4` gussets (`0.5×t`) if height `> 8–10 mm` (`H_boss ≤ 2.5–3.0 × OD`); self-tapping engagement `≥ 2.0 × d`.
  - `M2`: ID `1.60–1.70`, OD `4.0–4.5`, clearance `2.2–2.4` · `M2.5`: ID `2.00–2.20`, OD `5.0–5.5`, clearance `2.7–2.9` · `M3`: ID `2.40–2.50`, OD `6.0–6.5`, clearance `3.2–3.4` · `M4`: ID `3.20–3.40`, OD `8.0–8.5`, clearance `4.3–4.5`.
- **Heat-Set Brass Inserts (Ruthex / CNC Kitchen / McMaster, mm)**:
  - **M2** (`L=3–4`): Molded hole `Ø3.20` (FDM `3.40`), min boss `OD 5.8`, min wall `1.3`, depth `L+0.5`.
  - **M2.5** (`L=4–5.7`): Molded hole `Ø3.60–4.00` (FDM `3.80`), min boss `OD 7.2`, min wall `1.6`, depth `L+0.5`.
  - **M3** (`L=3.0` short / `5.7` std): Molded hole `Ø4.00` (FDM `4.20`), min boss `OD 7.2`, min wall `1.6`, depth `L+0.5..1.0`.
  - **M4** (`L=4.0` short / `8.1` std): Molded hole `Ø5.60` (FDM `5.80`), min boss `OD 9.8`, min wall `2.1`, depth `L+0.5..1.0`.

### 1.3 Cantilever Snap-Fit Formulas (BASF / Bayer / MIT 2.008)
Let `L` = length, `h` = root thickness, `b` = width, `y` = undercut deflection, `E` = flexural modulus (MPa), `ε` = strain, `Q` = wall magnification (`1.0` rigid, `1.5–2.5` thin wall), `α` = lead-in angle, `μ` = friction:
- **Uniform beam**: `y_max = 0.667 * (ε_max * L² / h) * Q` · `ε_actual = 1.5 * h * y / (L² * Q)` · `P = E * b * h³ * y / (4 * L³)`
- **Linear thickness taper (`h_tip = 0.5×h`, `1.635×` deflection gain)**: `y_max = 1.09 * (ε_max * L² / h) * Q` · `ε_actual = 0.917 * h * y / (L² * Q)` · `P = E * b * h³ * y / (6.528 * L³)`
- **Parabolic constant-stress taper (`2.00×` gain)**: `y_max = 1.333 * (ε_max * L² / h) * Q` · `ε_actual = 0.75 * h * y / (L² * Q)` · `P = E * b * h³ * y / (8.0 * L³)`
- **Linear width taper (`b_tip = 0.25×b`)**: `y_max = 0.856 * (ε_max * L² / h) * Q` · `ε_actual = 1.168 * h * y / (L² * Q)` · `P = E * b * h³ * y / (5.136 * L³)`
- **Mating force**: `W = P * (μ + tan α) / (1 - μ * tan α)` (self-locking when `α' ≥ atan(1/μ)`, ~`63°–76°`).
- **Guardrails**: Lead-in `α = 25°–35°`; serviceable retention `35°–45°` (permanent `80°–90°`); root fillet `R_root ≥ 0.50×h` (`≥ 0.38 mm`); slenderness `L/h ≥ 5`; root `h ≤ 0.60×t_wall`.

### 1.4 Parting Joints, Living Hinges & Ultrasonic Welding
- **Lip-and-Groove (止口)**: Lateral clearance `0.15–0.25 mm/side` (`0.10–0.15 mm` precision handheld); engagement depth `1.0–2.0 mm` (small) / `2.0–4.0 mm` (large); lip wall `≥ 0.45×t` (`≥ 0.75 mm`); cosmetic parting groove (美工线) `0.5 mm wide × 0.5 mm deep`.
- **PP Living Hinge**: Web `0.25–0.50 mm` (sweet spot `0.30 mm`), land `1.0–1.5 mm`, gate perpendicular to hinge axis.
- **Ultrasonic Energy Director**: Amorphous (`ABS/PC`) = **`90°`** apex (`A = 0.5×B`, `B = 0.25–0.76 mm`); semi-crystalline (`PP/PA/POM`) = **`60°`** apex (`A = 0.866×B`).

---

## 2. CNC Machining & Sheet Metal DFM

### 2.1 CNC Milling & Turning
- **Min Wall**: Aluminum/Brass `≥ 0.80 mm` (`1.0–1.5 mm` rec.); Steel/Ti `≥ 1.00 mm` (`1.5–2.0 mm` rec.); Plastics `≥ 1.50 mm` (`2.0 mm` rec.).
- **Pockets & Internal Corners**: Vertical internal corner radius **`R_corner ≥ (1/3) × pocket_depth`** (`≥ 0.50 mm` abs., prefer `R_tool + 0.2 mm` to avoid 90° chatter); max pocket depth **`≤ 4 × D_endmill`**.
- **Holes & Threads**: Standard drilled depth `≤ 4×D` (peck max `10×D`); thread engagement `1.0–1.5×D` steel, `1.5–2.0×D` Al/brass, `2.0–3.0×D` plastic; blind tap relief `≥ 2–3× pitch`.
- **Baseline Tolerances & ISO 286-2 (Ø10–18 mm, µm)**: Unstated CNC baseline `±0.125 mm` (`ISO 2768-f` metal / `-m` plastic). Precision hole-basis: **`H7/g6`** sliding (`+6..+35 µm`), **`H7/h6`** location (`0..+29 µm`), **`H7/k6`** transition (`-12..+17 µm`), **`H7/p6`** press (`-29..0 µm`).

### 2.2 Sheet Metal Bending, K-Factor & PEM Self-Clinching Hardware
- **Flat-Pattern Equations**: `BA = (π/180) * A * (R + K*t)` · `OSSB = (R + t) * tan(A/2)` · `BD = 2*OSSB - BA` · `L_flat = L1 + L2 - BD`.
- **Alloy Bend Radii & Air-Bend K-Factor (`V_die = 8×t`)**:
  - **5052-H32 Al**: `R_min = 1.0×t` across grain (`1.0–1.5×t` with grain), `K = 0.42` (preferred enclosure aluminum).
  - **6061-T6 Al**: **`R_min = 2.0–2.5×t`** across grain (`3.5–4.0×t` with grain), `K = 0.45` — **cracks at `1.0×t`!**
  - **CRS Steel**: `R_min = 1.0×t`, `K = 0.44` · **304/316 SS**: `R_min = 1.0–1.5×t`, `K = 0.45`.
- **Feature Clearances**: Hole-to-bend **`≥ 2.5×t + R`**; slot-to-bend `≥ 4.0×t + R`; min flange **`≥ 4.0×t`**; bend relief notch width `≥ t` (`≥ 1.5 mm`), depth `≥ t + R`; min hole/slot `≥ 1.0×t` (`1.5×t` SS); hole-to-edge `≥ 2.0×t`.
- **PEM Self-Clinching Min `C/L`-to-Edge (mm)**:
  - Nuts `S/CLS`: M2–M3 (`Ø4.22` hole, edge **`4.8`**), M4 (`Ø5.41`, **`6.0`**), M5 (`Ø6.35`, **`7.1`**).
  - Studs `FH/FHS`: M2.5 (`Ø2.50`, **`6.4`**), M3 (`Ø3.00`, **`6.4`**), M4 (`Ø4.00`, **`7.2`**), M5 (`Ø5.00`, **`7.9`**).
  - Standoffs `SO/SOS`: M3 std (`Ø4.22`, **`4.8`**) / heavy (`Ø5.41`, **`6.4`**), M4–M5 (`Ø7.14`, **`7.9`**).

---

## 3. 3D Printing (FDM / SLA / SLS / MJF) Functional Tolerances

| Parameter (mm) | **FDM (0.4 mm)** | **SLA (Resin)** | **SLS (PA12)** | **MJF (PA12)** |
| :--- | :---: | :---: | :---: | :---: |
| **General Tolerance** | `±0.20–0.50` | `±0.10–0.15` | `±0.30` | `±0.20–0.30` |
| **Min / Rec. Wall** | `0.80 / ≥1.50` | `0.50 / ≥1.00` | `0.70 / ≥1.50` | `1.00 / ≥1.50` |
| **Snug / Slip Fit (per side)** | `0.10–0.15 / 0.15–0.25` | `0.05–0.10 / 0.10–0.20` | `0.10–0.15 / 0.15–0.25` | `0.10–0.15 / 0.15–0.25` |
| **Print-in-Place Moving Gap** | **`0.25–0.40`** (`0.40` safe) | **`0.15–0.25`** | **`0.20–0.30`** | **`0.20–0.30`** |
| **Embossed Text (H / Stroke)** | `≥0.60 / ≥1.00` | `≥0.50 / ≥0.60` | `≥0.60 / ≥0.80` | `≥0.60 / ≥0.80` |
| **Max Overhang / Drain Holes** | `45°` / N/A | `30°–45°` / `≥2× Ø3.0` | Self-supporting / `≥2× Ø4.5` | Self-supporting / `≥2× Ø4.5` |

*Note: Never print ISO 286 IT6/IT7 fits directly—add `+0.50 mm` stock and post-ream/bore, or use the table clearances above.*

---

**Sources**: Protolabs Design Guides, Xometry Injection Molding / Sheet Metal / CNC Guides, Hubs (Protolabs Network), BASF & Bayer/Covestro Snap-Fit Manuals (MIT 2.008), PennEngineering PEM Bulletins (S/CLS, FH/FHS, SO/SOS), Ruthex & CNC Kitchen heat-set insert specs, Dukane/Branson ultrasonic joint manuals, Formlabs, JLC3DP, ISO 2768 & ISO 286-2.
