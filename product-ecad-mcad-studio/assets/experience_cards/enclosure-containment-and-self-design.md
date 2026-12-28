---
worldId: enclosure-containment-and-self-design
title: Enclosure Containment, 3D Layout & PCBA Self-Design
---
## When to Use
Architecting complete 3D electronic products, hollowing shells, aligning port cutouts, or auditing zero wall-clipping and PCBA realism.
## Hard Containment (`stackup_check.py`)
- **Inside Shell**: Set `enclosure_outer_mm`, `wall_thickness_mm`, `enclosure_structures` (ribs/rails/bosses). Every PCB & part MUST stay inside inner walls (`0` `enclosure_wall_clipping`, `>=1.5 mm` PCB standoff).
- **Port Cutouts**: Declare `port_openings` (USB-C `9.6x3.9`, USB-A `13.0x6.1 mm`, OLED); seat connectors cleanly inside cutouts (`0.25-0.5 mm` gap/side).
## 3D Spatial & PCBA Fidelity
- Build in 3D volumes: shell -> HV power zone -> LV digital + `0603` decoupling -> orthogonal UI board -> chassis thermal bridge.
- Use 4-map PBR PCBs (`basecolor/metallic/roughness/bump`: copper pours, 45-deg traces, stitched vias, `Metallic=1.0` ENIG pads) + tan FR-4 edges; use RGBA alpha stencils (zero sticker seams).
## Exit Rule
Pass `stackup_check.py` (`0` errors) + visually audit exterior, open, cutaway & macro renders.
