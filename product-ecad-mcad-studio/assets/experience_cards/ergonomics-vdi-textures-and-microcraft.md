---
worldId: "product-ecad-mcad-studio"
title: "Ergonomics, VDI 3400 / Mold-Tech & Micro-Craft"
---

## When to Use
Sizing handles, knobs, buttons, grilles, light-pipes, boots, feet, or EDM textures.

## Anti-Patterns
- Boxy grips, knobs `<20 mm` apart, muffled grilles (`<25%` OAR), LED bleed, glossy plastic without VDI calibration, un-pocketed feet.

## Golden Recipe
1. **Human Factors (NASA/MIL-1472)**: Power grip `Ø30-45` (`34-38`); pinch `Ø8-14`; handle `>=35×95 mm` (`50` gloved); knob `Ø16-45`, gap `>=20`, torque `10-40 mN·m`; button `18-19 mm` pitch, `1.5-4 N`, `0.25-0.8 mm`; tilt `15-35°`; CoG at palm (`<=1.4 kg`).
2. **VDI 3400**: `18` (`Ra 0.8µm`, `R 0.38-0.45`), `24` (`1.6µm`, `0.52-0.58`), `27` (`2.24µm`, `0.58-0.65`, ABS `1.5°`), `30` (`3.15µm`, `0.65-0.72`).
3. **Micro-Craft**: 60° grille `OAR=0.9069(d/p)²` (`40-60%`, web `>=0.5-1`); dead-front `0.6-0.8 mm` / `Ø20-50 µm`; boot `>=4-5×OD`; feet pocketed `25-50%` (`40-70A`).

## Exit Rule
Verify via `dfm_audit.py vdi-lookup` & `emc-thermal` (`OAR>=30%`).
