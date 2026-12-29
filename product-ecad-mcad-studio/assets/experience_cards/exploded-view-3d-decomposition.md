---
worldId: "product-ecad-mcad-studio"
title: "3D Exploded-View Decomposition, Spacing & Trace Lines"
---

## When to Use
Technical, patent, or hero 3D exploded views for mechanical or electronic assemblies.

## Anti-Patterns
- Random Z-scatter ignoring disassembly order or passing parts through walls.
- Equal bead spacing, lost tiny O-rings/springs, overlapping AABBs, wide-angle distortion, or cropped parts.

## Golden Recipe
1. **Archetypes**: Coaxial linear, Z-stack, Multi-axis radial (clips/latches/buttons lateral), Isometric technical, or Cutaway+Explode hybrid.
2. **7 Layout Laws** (`scripts/3d_scripts/exploded_view_engine.py`):
   - Real disassembly precedence along shared centerlines (zero lateral drift).
   - **Hierarchical Grouping**: `inter_group_gap = 1.8-2.5 x intra_group_gap`; keep micro-parts (O-rings/springs/pins) at `0.5-0.7x` beside seats.
   - **Zero-Overlap AABB**: compute offsets from true 3D spans + `min_gap`.
   - **ISO Dashed Trace Lines**: thin neutral centerlines to seats, zero crossings.
   - **Auto-Framing**: `80-120mm` telephoto with `12-16%` margin.

## Exit Rule
Zero overlap, zero cropping, clear assembly order.
