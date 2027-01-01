---
worldId: "product-ecad-mcad-studio"
title: "Sculpted Sharp Forms & Cohesive 60-25-12-3 CMF"
---

## When to Use
Shaping industrial housings, parting lines, bevels, and selecting AgX CMF palettes.

## Anti-Patterns
- Pillowy `R15-20 mm` soap-bar blobs, blanket uniform fillets, unsegmented boxes flooded in red/orange, repetitive dark-grey clones, exposed raw mold seams.

## Golden Recipe
1. **3-Tier Bevel Hierarchy**: Primary `C0.8-1.8 mm × 45°` diamond-cut catchlight chamfer (flat-shaded!) + tight `R2.5-5 mm` vertical corners; secondary `C0.3-0.6 mm` panel breaks; tertiary `C0.12-0.20 mm` rim breaks.
2. **Taut Stepping**: Subtle `0.5-1.5°` plane crown, `0.5×0.4 mm` shadowed parting reveal (*Ma*), cantilevered undercut plinth (`1:6-1:10` width), `61.8/38.2` deck split, hairline `1-2 mm` LED slits.
3. **8 AgX CMF Systems (`cmf_design_systems_v34.json`)**: `60%` base (`Y=0.037..0.646`) + `25%` tactile matte + `12%` machined hardware (`F82` tint) + `3%` single signal accent. Dark metals `>=0.032`, whites `<=0.68`.

## Exit Rule
Audit hero & macro renders for razor catchlights & cohesive 4-tier hierarchy.