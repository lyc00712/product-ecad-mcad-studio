---
worldId: ic-packages-and-leads
title: IC Packages, Transistors & Gull-Wing Leads
---
## When to Use
Modeling MCU/CPU/FPGA/OpAmp/driver ICs, SOT-23, TO-92, TO-220/247, D2PAK, or QFN/BGA.
## Visual Cues (OSHWHub + Macro Audit)
- **Epoxy Body**: Micro-pitted matte charcoal (`RGB~0.04, R=0.55`, never pure `0,0,0`), 45 deg corner chamfers, subtle side mold draft, recessed circular Pin-1 dimple + muted laser text.
- **QFP / SOIC / SOT-23**: 3-segment gull-wing leads exiting mid-wall, bending ~78 deg down to a flat PCB foot with bright concave tin fillet (`M=0.95, R=0.18`).
- **QFN / DFN**: Low-profile black body with exposed side wettable-flank tin lands + underside thermal pad.
- **TO-220 / TO-247**: Stepped upper shoulder, top brushed metal tab with true circular mounting hole (or insulated collar on TO-220F), 3 wide-to-narrow 2:1 stepped pins.
## Golden Recipe
Add Pin-1 dimple + exact pitch gull-wing leads touching pads; align TOLL/D2PAK arrays at uniform Z for shared heatsink clamping.
## Exit Rule
Zero bare black blocks; every lead touches its pad without penetrating FR-4.
