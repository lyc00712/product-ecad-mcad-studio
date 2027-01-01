---
worldId: "product-ecad-mcad-studio"
title: "Precision 3D Threads, Torx Fasteners & Micro-Details"
---

## When to Use
Modeling screw bores, heat-set inserts, fasteners, ports, or knurled dials.

## Anti-Patterns
- Bare smooth screw holes (no female threads), sphere/rivet screw heads, missing neck relief grooves, raw boolean port cutouts, unchamfered bores.

## Golden Recipe
1. **ISO 68-1 60° Threads**: `H=0.866P`, `d1=D-1.0825P`, ext crest `P/8`, int crest `P/4`. Always build **real helical female threads inside tapped bores & brass inserts** + `45°` mouth lead-in to `D+0.35P`.
2. **Fasteners (`precision_detail_kit.py`)**: M2(`T6`), M2.5(`T8`), M3(`T10`), M4(`T20`). Add `DIN 76-1` neck relief (`dg=d-1.6P`), **6-lobe Torx cavity** (`r=(A+B)/4+(A-B)/4*cos(6θ)`), blunt-start male thread taper.
3. **Ports & Dials**: Chamfered metal bezels around USB-C (`8.94×3.16`), 3.5 mm TRS, 4.4 mm Pentaconn (gold inner collar). Add `±45°` diamond knurl + `C0.6` lip + witness flute.

## Exit Rule
Verify via `precision_detail_kit.py --self-test` & macro close-up showing female bore threads.