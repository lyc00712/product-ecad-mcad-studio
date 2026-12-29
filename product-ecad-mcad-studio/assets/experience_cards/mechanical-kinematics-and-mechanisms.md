---
worldId: "product-ecad-mcad-studio"
title: "Non-Electronic Mechanical Kinematics & Internal Structures"
---

## When to Use
Pure-mechanical products (pens, bottles, pumps, grinders, tools, lenses, valves, hinges) with zero electronics.

## Anti-Patterns
- Hollow shell lacking real springs, clutches, seals, threads, or linkages.
- Faking springs as stacked rings or omitting O-ring glands, wall thickness, and vacuum gaps.

## Golden Recipe
1. **Motion Families** (`assets/mechanical_mechanisms_kb.json`):
   - **Drafting Pencil**: 3-jaw split brass collet + chuck ring + helical spring + silicone grommet + lead tube + DIN 82 knurled grip + hex barrel + punched clip + eraser/pin.
   - **Vacuum Bottle**: double-wall 304/316 liner + copper wrap + getter + base pad + threads + neck O-ring + spout plug + vent valve + latch/spring + torsion hinge + lock bail.
   - **8 More**: cam pen, helical lipstick, dual-valve pump, burr grinder, lever clipper, helicoid iris, bayonet valve, damped hinge.
2. **True `bmesh`**: Swept 3D springs, diamond knurling, threads, 15-25% O-ring glands.

## Exit Rule
Passes cutaway and exploded inspection with zero fake shells.
