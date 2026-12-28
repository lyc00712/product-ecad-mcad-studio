# Consumer Electronics Hardware Benchmarks & Grounded Comparison Guide

> **Provenance & Attribution**: Hardware specification benchmarks and structured product-comparison conventions distilled from **[zyovo-0829/GadgetGuide_AI-](https://github.com/zyovo-0829/GadgetGuide_AI-)** (`MIT License`, 370 verified document chunks covering 6 flagship consumer-electronics devices) and stored locally in `assets/electronics_kb/consumer_gadgets_kb.json`.

## 1. Verified Flagship Smartphone Benchmarks (`8.25 mm` Titanium-Glass Envelope)

| Parameter | iPhone 15 Pro (2023) | iPhone 16 Pro (2024) | iPhone 16 Pro Max (2024) |
|---|---|---|---|
| **Envelope (`H × W × D mm`)** | `146.6 × 70.6 × 8.25 mm` | `149.6 × 71.5 × 8.25 mm` | `163.0 × 77.6 × 8.25 mm` |
| **Mass** | `187 g` | `199 g` | `227 g` |
| **CMF / Structure** | Grade-5 Titanium rail + Ceramic Shield + matte rear glass | Titanium + upgraded recycled-Al thermal substructure | Titanium + 80% recycled steel in Taptic Engine, speakers & display plate |
| **Display** | 6.1" OLED XDR, 120Hz | 6.3" OLED XDR (`2622×1206`, `460 ppi`, `1–2000 nits`) | 6.9" OLED XDR (`2868×1320`, `460 ppi`, `1–2000 nits`) |
| **SoC** | A17 Pro (6C CPU / 6C GPU) | A18 Pro (6C CPU / 6C GPU) | A18 Pro (6C CPU / 6C GPU) |
| **Rear Optics** | 48MP Main + 12MP UW + 12MP 3× Tele (77mm) + LiDAR | 48MP Fusion + 48MP UW + **12MP 5× Tetraprism (120mm, 3D OIS)** + LiDAR | 48MP Fusion + 48MP UW + **12MP 5× Tetraprism (120mm, 7-element)** + LiDAR |
| **Wireless & I/O** | USB-C 10Gb/s, Wi-Fi 6E, BT 5.3, UWB2, Thread, NFC | USB-C 10Gb/s, **Wi-Fi 7 (802.11be)**, 5G sub-6/mmWave, BT 5.3, UWB2 | USB-C 10Gb/s, **Wi-Fi 7**, 5G 4×4 MIMO, BT 5.3, UWB2, Thread, NFC |
| **Charging & IP** | MagSafe 15W / Qi2 15W / IP68 (6m, 30min) | MagSafe up to 25W (15W CN) / Qi2 15W / IP68 | MagSafe up to 25W (15W CN) / Qi2 15W / IP68 |
| **Controls & Audio** | Action Button, Stereo + MEMS mics | **Camera Control** (capacitive + force) + **4-MEMS studio mic array** | **Camera Control** + **4-MEMS studio mic array** |

## 2. Verified Ultrabook & Pro Laptop Benchmarks (`11.3 mm` Fanless vs `15.5 mm` Active-Cooled)

| Parameter | MacBook Air 13" M3 (2024) | MacBook Air 13" M4 (2025) | MacBook Pro 14" M4 (2024) |
|---|---|---|---|
| **Envelope (`W × D × H mm`)** | `304.1 × 215.0 × 11.3 mm` | `304.1 × 215.0 × 11.3 mm` | `312.6 × 221.2 × 15.5 mm` |
| **Mass** | `1,240 g` | `1,240 g` | `1,550 g` |
| **Thermal Architecture** | **100% Fanless passive** (graphite spreader + Al shell) | **100% Fanless passive** | **Active cooling** (centrifugal blower + copper heatpipe + hinge exhaust fin-stack) |
| **Display** | 13.6" IPS (`2560×1664`, `224 ppi`, `500 nits`) | 13.6" IPS (`500 nits`, 2× 6K external w/ lid open) | 14.2" **Mini-LED XDR** (`3024×1964`, `254 ppi`, `120Hz`, `1600 nits` peak) |
| **SoC & Memory BW** | M3 (8C CPU / 8–10C GPU, `100 GB/s`) | M4 (10C CPU / 8–10C GPU, `120 GB/s`) | M4 (10C CPU / 10C GPU, `120 GB/s`; Pro/Max higher + TB5) |
| **Battery & Power** | `52.6 Wh` Li-Po (30W/35W, 70W fast charge) | `53.8 Wh` Li-Po (30W/35W, 70W fast charge) | `72.4 Wh` Li-Po (70W bundled, 96W fast charge) |
| **I/O Ports** | MagSafe 3 + 2× TB/USB4 (40Gb/s) + 3.5mm | MagSafe 3 + 2× TB4 USB-C + 3.5mm | MagSafe 3 + **3× TB4/TB5 + HDMI (4K 144Hz) + SDXC** + 3.5mm |
| **Acoustics & Camera** | 4-speaker + 3-mic beamforming + 1080p cam | 4-speaker + 3-mic + **12MP Center Stage** | **6-speaker force-cancelling woofers** + studio 3-mic + **12MP Center Stage** |

## 3. Grounded Hardware Comparison & Provenance Protocol (Adapted from `GadgetGuide_AI-`)

When users ask to compare consumer electronics products or select baseline envelopes before 3D modeling:
1. **Query the local KB first**: Run `python scripts/compare_specs.py compare "<A>" "<B>"` (or `lookup "<name>"`).
2. **Always output structured Markdown comparison tables** highlighting mechanical envelope, CMF, thermal architecture, battery/power, I/O, and optics differences—directly guiding P0/P1 architecture choices.
3. **Explicit Provenance Tagging (Zero Silent Fabrication)**:
   - Facts found in `assets/electronics_kb/consumer_gadgets_kb.json` or verified datasheets carry `[Verified KB]` provenance.
   - If a requested model is absent from the KB (`status: "unverified_not_in_kb"`), NEVER invent dimensions or wattage; either search/verify from official specs or explicitly label preliminary engineering estimates as `【AI 参考估算，待官方规格核实】`.
