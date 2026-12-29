---
worldId: "product-ecad-mcad-studio"
title: "Granular Matte IC/PCB & 6-Tier Reflectance"
---

## When to Use
Any PCBA, IC, or matte housing lookdev to kill plastic sheen and uniform gloss.

## Anti-Patterns
- Uniform `R 0.3-0.45` / `Spec 0.4-0.5` across parts (reflectance convergence).
- `Coat>0` on matte PCB mask; single Noise on ICs; unmapped profile aliases.

## Golden Recipe
1. **6-Tier Reflectance**:
   - T0 Ultra-Matte (`R 0.76-0.94, Spec 0.08-0.12, Coat 0`): ferrite, rubber, clay, FR-4 edge.
   - T1 Matte Granular (`R 0.56-0.82, Spec 0.14-0.22, Coat 0`): IC EMC (`R 0.74, Spec 0.14`), matte PCB (`R 0.66, Spec 0.18`), VDI-27 nylon/PBT/MKP.
   - T2 Bead-Blast (`R 0.34-0.50`): anodized alu, matte glaze.
   - T3 Brushed (`M 1, R 0.22-0.34, Aniso 0.65`): steel, fins, shields, copper.
   - T4 Bright Reflow (`M 1, R 0.10-0.19`): 3D brass traces, ENIG, solder.
   - T5 Specular (`R 0.03-0.24, Coat 0.45-0.85`): silicon die, glass, Kapton, PET, MOV.
2. **Grain**: 60% `Voronoi F1` + 40% `Noise` -> `Bump (0.18-0.38)` + speckle; mask PCB grain by `(1-Metallic)`.

## Exit Rule
Chips/PCB read powdery granular; tiers show distinct reflectivity.
