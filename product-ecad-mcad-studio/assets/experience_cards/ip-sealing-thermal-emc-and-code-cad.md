---
worldId: "product-ecad-mcad-studio"
title: "IP Sealing, Thermal, EMC/ESD & Code-CAD"
---

## When to Use
Designing IP65/67 housings, heatsinks, RF/ESD shells, or `build123d`/KiBot Code-CAD.

## Anti-Patterns
- O-ring fill `>90%`, missing IP67 vent, slots `>λ/20`, batteries under Wi-Fi antennas, carbon/metallic paint over RF, bundling McMaster/TraceParts STEP.

## Golden Recipe
1. **Parker O-Ring**: Squeeze `20-25%` (`L=0.75-0.80CS`), fill `70-80%` (`78.54%/((L/CS)(G/CS))`, **never `>90%`**), `Ra<=0.8µm`, bolt pitch `25-45 mm`, limiters + ePTFE vent (`WEP>=2×P_hydro`).
2. **Thermal**: Natural fins `6-12 mm`, forced `1.5-3.5 mm` shrouded; `A_exh>=1.2×A_in`; fan plenum `0.25-0.5D`; TIM `20-30%`; `0.3 mm` thermal via `~185°C/W`; IEC 62368-1 touch `<=48°C`.
3. **EMC/ESD/CAD**: `L<λ/20` (`6.25 mm`@`2.4G`, `2.58`@`5.8G`); ESD labyrinth `3-5 mm`; RF keep-out `>=5-10 mm` + `π`-match. Emit `build123d` / `kibot.yaml` / `BOSL2` + `manifold3d`.

## Exit Rule
Run `dfm_audit.py` (`oring-gland`, `emc-thermal`, `emit-cad`).
