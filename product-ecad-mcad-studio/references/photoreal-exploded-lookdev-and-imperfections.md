# Photoreal Exploded-View Lookdev, Surface Imperfections & KeyShot Pin-Lighting (`v4.1.0`)

Eliminates sterile, flat, toy-like CG exploded renders by codifying the exact lighting, shading, imperfection, and Class-A sculpting disciplines used in commercial KeyShot and Blender Cycles industrial visualization.

---

## 1. KeyShot Black-and-White Pin-Lighting Reflection World

Metallic and clearcoated parts act as curved mirrors — they look real because of **what they reflect**, never because of ambient fill brightness.
- **Reflection Base**: Deep near-black `(0.015, 0.018, 0.022)`, NEVER flat mid-grey!
- **Camera-Invisible Pin Strips**: Tall narrow white `AREA` strip lights (`0.36–0.62×` span, `spread 44–60°`) + pitch-black negative-fill baffles (`visible_camera=False, visible_diffuse=False, visible_shadow=False`) carve razor-sharp black-to-white specular ribbons along bevels and cylinders.
- **`Light Path -> Is Camera Ray` Backdrop Isolation**: Pure `#FFFFFF` (`Strength=28–30` beating AgX `-0.85 EV`) or smooth Window-space warm taupe `#9C8B7D` → pearl `#EFEAE5` gradient is seen ONLY by camera rays — product reflections remain high-contrast dark studio!

---

## 2. Mandatory Inter-Part Self-Shadowing Rule

- **NEVER disable `visible_shadow` globally** on exploded views! Keeping `visible_shadow=True` lets front bezels shadow telescoping barrels, interior ribs shadow clamshell cavities, and stamped midframes drop soft depth shadows onto PCBs.
- Use balanced strip widths (`0.45–0.85×` span) so shadows stay velvety, never harsh ink blobs.

---

## 3. 4-Layer Procedural Surface Imperfection Stack (`photoreal_lookdev_kit.py`)

Every production material routes through `_wire_imperfect_core`:
1. **Crevice Ambient Occlusion Dirt/Darkening**: `ShaderNodeAmbientOcclusion (samples=8)` → `ColorRamp` → `MULTIPLY` into Base Color (`0.45–0.68`) and `ADD` into Roughness (`+0.09–0.14` dusty matte corners).
2. **Micro-Fillet Edge Catchlight (`ShaderNodeBevel`)**: `Radius = 0.3–1.2 mm`, `samples = 4`, feeding normal into Bump so even crisp CAD edges catch specular glints.
3. **Fingerprint / Oil-Smudge / Mold-Flow Breakup**: Low-frequency `Noise (scale=18, detail=5)` modulates Roughness `±0.045–0.075` so flat planes never look uniformly painted.
4. **High-Frequency Physical Micro-Relief**: Directional stretched brush `Mapping(1, 58, 1)` for anisotropic metals, `Voronoi F1 + Noise` for VDI-24/27 polymers, micro-pitted `Voronoi` for vulcanized rubber, and crinkle bump + copper micro-traces for Kapton FPCs.

---

## 4. Class-A Geometry & Restrained CMF Discipline

- **NO Lego Blocks or `#` Tic-Tac-Toe Grids**: Loft compound-curved hollow clamshells (`Solidify` + `Subsurf` + curved inner waffle ribs), laser-cut **asymmetric** punched midframes with real boolean circular holes (`Ø1.6–3.2 mm`), curved spherical meniscus glass lenses, true curved-sidewall torus tires, and carved wheel-arch ghost shells.
- **Restrained Luxury CMF**: Prefer deep satin charcoal (`#16181B`), warm alabaster (`#D6D1C8`), muted dusty steel-blue (`#3A5670`), burnt copper, brushed stainless, and `<=3%` deep crimson accents — NEVER saturated neon cyan, baby-blue, or toy red!
