---
worldId: "product-ecad-mcad-studio"
title: "DFM: Molding, Snap-Fits, CNC, Sheet & 3DP"
---

## When to Use
Designing enclosures, ribs, bosses, snap-fits, sheet brackets, or 3D-printed shells.

## Anti-Patterns
- Thick ribs (`>0.65×t`), sharp snap roots (`K_t>=2`), 6061-T6 tight bends (`R=1t` cracks!), raw ISO 286 fits on FDM, missing texture draft.

## Golden Recipe
1. **Molding**: Wall `1.5-3 mm`; rib `0.5-0.6×t`, `H<=3×t`, gap `>=2×t`, fillet `0.25-0.5×t`; draft `+1-1.5°/0.025 mm` etch; M3 insert hole `Ø4.0` (`Ø4.2` FDM), boss `OD>=7.2`.
2. **BASF Snap-Fit**: Uniform `y=0.667eL²/h`; linear taper `1.635×`; parabolic `2×`; `alpha=25-35°`, `L/h>=5`, `R>=0.5h`.
3. **CNC/Sheet/3DP**: `R_corner>=depth/3`, pocket `<=4D`; 5052 `R>=1t` (`K=0.42`), **6061-T6 `R>=2-2.5t`**, hole-bend `>=2.5t+R`, flange `>=4t`, PEM M3 edge `>=4.8`; PiP FDM `0.25-0.4`, SLA `0.15-0.25`, SLS `0.2-0.3 mm`.

## Exit Rule
Run `scripts/dfm_audit.py` (`im-rib`, `snap-fit`, `sheet-metal`).
