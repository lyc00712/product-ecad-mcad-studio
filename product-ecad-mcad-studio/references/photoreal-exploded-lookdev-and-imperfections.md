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

---

## 5. Automotive Thin Glass, Luminous Ghost Shell & Grounded Shadows (`v4.2.0`)

- **Thin Smoked Windshield (`make_automotive_windshield_glass`)**: Use `Transparent BSDF` (`(0.76, 0.84, 0.90)`) mixed with `Glossy BSDF` (`Roughness=0.025`) via `LayerWeight.Fresnel × 0.36` — avoids milky solid glare from thick high-IOR dielectric slabs.
- **Luminous Silver-Graphite Ghost Shell (`make_automotive_ghost_shell`)**: Gate `Backfacing` straight to `Transparent BSDF` (eliminates double-wall ink-black absorption!) and blend front-face `LayerWeight.Facing` toward luminous silver-graphite (`(0.36, 0.40, 0.48)`, `Metallic=0.62`, `Coat=1.0`) so interiors pop clearly against pure `#FFFFFF`.
- **Crisp Shadow Catcher (`Is Diffuse Ray` Isolation)**: On `white_ghost_radial`, route `Light Path -> Is Diffuse Ray` to lower diffuse ambient (`0.08`) while keeping glossy reflections bright (`1.15`), disable `visible_diffuse` on rim/overhead reflection cards, and drive floor shadows with a directional `SUN` (`energy=6.5, angle=8°`).

---

## 6. Class-A Real-Product Surfacing Kit (`class_a_surfacing_kit.py`, `v4.2.0`)

Pure-Python-stdlib-at-import toolkit (lazy `bpy`/`bmesh`, `--self-test` PASS) delivering real-product exterior anatomy:
1. `make_wrap_around_camera_shell`: Continuous pill-curved shell with integrated lens bulge, direct planar UV front graphics (zero floating badge cards), disjoint optical cutouts, and flush embedded top deck.
2. `make_asymmetric_stamped_cage`: Custom asymmetric 2D polygon stainless midframes with programmatic pairwise disjoint cutter checking (`_ensure_min_sep`) + safe rollback booleans + post-boolean folded 90° lip tabs.
3. `make_sculpted_drill_clamshell`: Single unified continuous ergonomic half-shell (crowned barrel → concave neck → S-curved grip → flared boot) with `Solidify + Subsurf L2`, diagonal branching internal ribs, flush TPE overmold, and tucked barrel cooling louvers.
4. `make_class_a_sedan_ghost_body`: 15-station fastback coupe body with hood powerdome, fender flares, shoulder beltline, and sequential disjoint wheel-arch + side-window openings yielding genuine A/B/C pillars.
5. `make_sculpted_bucket_seat` & `make_sculpted_rear_bench`: Subsurf L2 bolsters, lumbar curvature, stitched dark center inserts, chrome headrest stalks, and 3-across rear bench with 3 headrests.
6. `make_dense_automotive_engine_bay`: Ribbed cast block, twin angled valve covers w/ bolts, 6 Catmull-Rom swept intake runners + plenum, serpentine belt pulleys, curved coolant hoses, strut domes + cross-brace, brake booster & orange HV conduits.
