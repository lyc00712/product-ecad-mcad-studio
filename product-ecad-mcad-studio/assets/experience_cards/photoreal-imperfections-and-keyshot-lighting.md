# Photoreal Lookdev & Imperfections (`v4.1`)

**Trigger**: Any photoreal exploded/product render. Zero sterile CG plastic.

## KeyShot Pin-Lighting (`photoreal_lookdev_kit.py`)
- Near-black reflection world `(0.015,0.018,0.022)` + narrow white strip cards + black negative-fill baffles.
- `Is Camera Ray` isolates `#FFFFFF` (`Strength=28`) or warm taupe→pearl gradient.
- **Keep `visible_shadow=True`** on exploded parts for real depth shadows.

## 4-Layer Imperfection Stack
1. **Crevice AO**: `MULTIPLY` albedo (`0.55`) + `ADD` roughness (`+0.12`).
2. **`ShaderNodeBevel`**: `0.3–1.2 mm` edge catchlights.
3. **Smudge Breakup**: Low-freq Noise `±0.055` roughness.
4. **Micro-Relief**: Stretched brushed metal / VDI Voronoi+Noise / rubber pits / Kapton copper traces.

## Class-A Form & CMF
- Hollow curved lofted clamshells, asymmetric punched plates (NO `#` grids), curved meniscus glass, rounded-sidewall tires.
- Restrained luxury CMF: charcoal, alabaster, muted steel-blue, burnt copper, `<=3%` deep crimson.
