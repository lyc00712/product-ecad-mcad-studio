# IP Waterproofing (Parker ORD 5700), Enclosure Thermal Co-Design & EMC/ESD Engineering (v3.3.0)

Quantitative electro-mechanical enclosure co-design standards grounded in **Parker O-Ring Handbook (ORD 5700)**, **IEC 60529**, **ISO 3601-2**, **W. L. Gore ePTFE Vents**, **Bar-Cohen & Rohsenow**, **TI SNVA419**, **IEC 62368-1**, **Henry Ott EMC**, **IEC 61000-4-2**, and **TI/Espressif RF Antenna Guidelines**. Deterministic calculations are automated in `scripts/dfm_audit.py` (`oring-gland` and `emc-thermal`).

---

## 1. IP54 / IP65 / IP67 / IP68 Enclosure Sealing & Parker O-Ring Gland Design

- **IEC 60529 Thresholds**: `IP6X` = zero talcum ingress under `2 kPa` vacuum; `IPX5` = `Ø 6.3 mm` jet at `12.5 L/min`; `IPX7` = `1.0 m` immersion for `30 min`; hydrostatic load `P_hydro = 9.81 kPa/m` (`0.098 bar/m`).
- **Parker ORD 5700 Static Gland Equations** (`CS` = cross-section Ø, `L` = groove depth, `G` = groove width):
  - **Squeeze (%)**: `squeeze = (CS - L) / CS * 100%` -> **target `20–25%`** (allowable `15–30%`; axial depth `L = 0.75–0.80 × CS`, radial `L_r = 0.78–0.84 × CS`).
  - **Gland Volume Fill (%)**: `fill = 78.54% / ((L/CS) * (G/CS))` -> **target `70–80%`** (acceptable `65–85%`; **NEVER `> 90%`** at MMC + swell or elastomer hydraulically cracks plastic bosses!). Width `G = 1.25–1.40 × CS`.
  - **Pressure Direction**: Size groove by **ID** (`+1%`, stretch `≤ 5%`) for external pressure / IP67–IP68 immersion; by **OD** (`-1%`) for internal pressure.
  - **Surface Finish & Radii**: Sealing land `Ra ≤ 0.8 µm` liquids (`≤ 0.4 µm` gas), zero mold parting lines/ejector pins across sealing land; groove bottom fillet `R1 = 0.15–0.40 mm`, top break-edge `R2 = 0.10–0.15 mm`, draft `0°–3°`.

| Series | `CS` (mm) | Axial Depth `L` (mm) | Radial `L_r` (mm) | Width `G` Liq / Gas (mm) | Nom. Squeeze / Fill |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Metric 1.0 | `1.00` | `0.75–0.80` | `0.80–0.84` | `1.30–1.40` / `1.45–1.55` | `20–25%` / `72–78%` |
| Metric 1.5 | `1.50` | `1.12–1.20` | `1.20–1.26` | `1.95–2.10` / `2.15–2.30` | `20–25%` / `73–78%` |
| AS568 `-0xx` | `1.78` | `1.27–1.37` | `1.40–1.45` | `2.13–2.26` / `2.57–2.72` | `25%` / `81–86%` liq |
| Metric 2.0 | `2.00` | `1.50–1.60` | `1.62–1.70` | `2.55–2.75` / `2.85–3.05` | `20–25%` / `74–79%` |
| AS568 `-1xx` | `2.62` | `1.88–2.03` | `2.08–2.16` | `3.05–3.18` / `3.45–3.61` | `25%` / `85–88%` liq |
| Metric 3.0 | `3.00` | `2.25–2.40` | `2.42–2.55` | `3.85–4.15` / `4.25–4.50` | `20–25%` / `74–79%` |

- **Elastomer, Fastener Pitch & Compression Limiters**: Use **Silicone VMQ `50A–60A`** (`0.5–2.5 N/mm` closure load) for plastic enclosures, **EPDM `60A–70A`** outdoors, **FKM `70A`** for fuels/oils. Space perimeter screws **`≤ 6–10×` wall thickness (`25–45 mm`)** and insert **metal compression limiters** (height = exact `L`) in bolted plastic IP67/IP68 flanges to prevent plastic cold-flow creep.
- **ePTFE Waterproof Membrane Vents (Gore-Tex)**: Sealed enclosures cooling `ΔT = 40 K` (`60°C → 20°C`) pull **`12.2 kPa`** (`1.24 m` water column) internal vacuum, pumping water past gaskets. Select ePTFE vent WEP `≥ 2× P_hydro,max` (`30–60 kPa` for IP68; acoustic vents `< 0.1–2.0 dB` loss at `1 kHz`), mounted on a vertical/downward baffled wall.

---

## 2. Enclosure Thermal Co-Design & IEC 62368-1 Skin-Temperature Limits

- **Heatsink Fin Pitch**:
  - **Natural Convection** (Bar-Cohen & Rohsenow): **`6–12 mm`** vertical channels (`< 6 mm` merges boundary layers and chokes buoyancy).
  - **Forced Convection**: **`1.5–3.5 mm`** (`3.0–4.0 mm` at `1 m/s`, `2.0–2.5 mm` at `3 m/s`, `1.5–2.0 mm` at `≥ 5 m/s`), MUST be shrouded so air cannot bypass the fin core.
- **Chimney Venting & Fan Plenums**: Align fins vertically; intakes low, exhausts high; net open **`A_exhaust ≥ 1.2 × A_intake`** (account for grille open area ratio!). Keep **`≥ 0.25–0.50 × D_fan`** axial intake/exhaust plenum clearance to avoid blade-pass whine and stall.
- **TIM Gap Pads & PCB Thermal Vias**:
  - Silicone gap pads (`0.5–3.0 mm`, `1.5–12 W/m·K`, `≤ 30 Shore 00` over BGAs): design nominal compression **`20–30%`** (`15%` min, **`≤ 35%` max** on unsupported PCBs to prevent BGA fatigue).
  - Thermal vias (`0.3 mm` drill, `25 µm` plating, `1.6 mm` PCB): **`θ_via ≈ 185 °C/W`** -> `3×3` array `≈ 20.5 °C/W`, `4×4` array `≈ 11.6 °C/W` at **`1.0–1.2 mm` pitch** (MUST be tented or IPC-4761 Type VII VIPPO plugged to prevent solder wicking).
- **IEC 62368-1 Table 38 Accessible Surface Touch Limits (TS1, Ordinary Person)**:
  - `> 8 h` (wearable): **`43°C`** all materials · `> 1 min – 8 h` (sustained grip): **`48°C`** metal/glass/plastic · `10 s – 1 min` (brief hold): **`51°C` metal / `60°C` plastic** · `1 s – 10 s` (touch/press): **`60°C` metal / `77°C` plastic** · `< 1 s`: **`70°C` metal / `94°C` plastic**.

---

## 3. EMC / ESD Enclosure & 2.4 GHz RF Antenna Co-Design

- **EMC Aperture & Gasket Pitch (`λ = 300 / f_GHz` mm)**:
  - Single thin-wall slot shielding effectiveness: **`SE = 20 * log10(λ / (2 * L))`** dB (governed by longest linear dimension `L`, NOT area!).
  - **Standard limit `L_max < λ / 20`** (`SE ≥ 20 dB`): **`15.0 mm`** @ `1 GHz`, **`6.25 mm`** @ `2.4 GHz`, **`2.58 mm`** @ `5.8 GHz`, **`1.50 mm`** @ `10 GHz`. Always prefer staggered circular/hex hole arrays over long cooling slots!
  - **Waveguide-Below-Cutoff (Honeycomb Metal Vents)**: `SE_WBC ≈ 27.3 * (t / d)` dB (`t/d = 3–4` yields `80–100+ dB`).
  - **EMI Spring-Fingers / Conductive Foam**: Contact pitch `≤ λ/20`; fabric-over-foam compression `30–50%`.
- **Plastic Enclosure ESD Guardrails (IEC 61000-4-2 `±8 kV` Contact / `±15 kV` Air)**:
  - Unbaffled `±15 kV` air discharge requires `≥ 8–10 mm` direct air clearance. Always mold a **labyrinth tongue-and-groove stepped overlap (`≥ 3–5 mm` overlap -> `≥ 8 mm` surface creepage)** around shell seams, button bezels, and I/O cutouts; space clips/screws `15–25 mm` apart; recess metal screw heads `≥ 5–8 mm` from internal copper; bond USB-C/RJ45 metallic shells 360° to shield ground.
- **2.4 GHz RF Antenna Keep-Out & Dielectric Detuning (TI AN058 / Espressif / Nordic)**:
  - Strip **100% copper on ALL PCB layers** under IFA/MIFA/chip antenna keep-out; keep unfilled plastic wall `≥ 3–5 mm` (`15 mm` ideal), metal brackets/shields/connectors `≥ 6–10 mm`, and **batteries `≥ 5–10 mm` radially (NEVER under/behind antenna)**.
  - **Material Suitability**: Pure **PC** (`ε_r 2.9–3.0, tanδ 0.005–0.010`) best; pure **ABS** (`2.7–3.2`) good; **PA6/Nylon** hygroscopic (caution); **30% Glass-Filled** (`ε_r 3.3–5.7`) high detuning (`≥ 5–10 mm` + VNA retune); **Carbon-filled / Metallic-painted plastics = FORBIDDEN** over internal antennas. Always include a **3-element 0402 π-matching network** at feed point.
