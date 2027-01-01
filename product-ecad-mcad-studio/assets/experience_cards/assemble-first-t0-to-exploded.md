---
worldId: assemble-first-t0-to-exploded
title: "Assemble-First (t=0) Containment Gate -> Exploded View"
---

## When to Use
Every 3D exploded view across electronics, tools, optics, appliances, and vehicles.

## Anti-Patterns
- Building parts directly at floating exploded positions before proving fit at `t=0`.
- Oversized packs/cradles vs grip/boot (`72x106` vs `43x76`).
- Rescaling/swapping meshes; open spines, bare cells, or radiator clipping bumper.

## Golden Recipe
1. Build ALL parts closed/seated at `t=0` in `subassembly_groups`.
2. Run `extract_blender_subassembly_aabbs_mm` + `verify_assembled_t0_containment` (`0` errors: no overflow, mismatch, or collision).
3. Create `Empty` pivots (`create_subassembly_pivots`); render `*_assembled_t0.png`.
4. Call `set_explosion_factor(..., t=1.0)` pure translation; render `*_exploded.png`.
5. Match flared shoes `1:1` to packs; radial quad-rings for lens faceplates; close ghost shells before booleans.

## Exit Rule
Ship only with `t0_containment_ok=True` (`0` errors) and both `t=0`/`t=1` visual QA pass.
