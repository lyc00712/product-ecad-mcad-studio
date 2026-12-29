---
worldId: smd-passives-and-contacts
title: SMD Passives, Tantalum & Solder Meniscus
---
## When to Use
Modeling 0402–2512 SMD resistors, MLCCs, tantalums, beads, fuses, MOVs, or PTCs.
## Visual Cues (OSHWHub + Macro Audit)
- Never extrude a single-material bare box.
- **MLCC**: Glossy tan/brown ceramic (`R=0.22`) + wrap-around Ni/Sn silver end caps (`M=0.95, R=0.20`) + curved concave solder toe/heel fillets climbing cap end-faces.
- **SMD Resistor**: Matte charcoal resistive top glaze (`R=0.55`) with crisp white EIA code (`103`/`R002`), pale alumina ceramic underside/sides, U-wrapped tin end caps.
- **Tantalum**: Beveled yellow/black epoxy body + contrast anode bar + folded under-body J-bend silver leads.
- **MOV / PTC**: Glossy dipped disc/block (`R=0.18`) with 2–3 mm teardrop epoxy skirts onto leads; PTC uses omega-kinked standoff bends.
## Golden Recipe
Body + dual wrap-around metallic caps + concave solder meniscus wedges seated flush on ENIG/HASL pad (`z0=pcb_top`).
## Exit Rule
Macro close-up must clearly separate ceramic/epoxy body, bright silver end caps, and concave solder fillets with zero floating gap.
