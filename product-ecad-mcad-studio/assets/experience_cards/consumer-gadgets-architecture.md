---
worldId: consumer-gadgets-architecture
title: Smartphone & Laptop Envelope, Thermal & I/O Benchmarks
---
## When to Use
Designing or comparing smartphones, fanless ultrabooks, or active-cooled Pro laptops.
## Verified Benchmarks (GadgetGuide_AI- MIT KB)
- **Smartphone (`8.25 mm`)**: Titanium rail + matte rear glass (`149.6x71.5`–`163.0x77.6 mm`, `199–227 g`), IP68 (`6 m`), stacked PCB + RF cans, 5x Tetraprism + LiDAR, L-shaped Li-Po + Qi2 coil w/ ferrite sheet, LRA, 4-MEMS mics, USB-C 10Gb/s.
- **Fanless Ultrabook (`11.3 mm`)**: `304.1x215.0x11.3 mm` (`1.24 kg`), `52.6–53.8 Wh`, 0 fans (graphite + Al), MagSafe 3 + 2x TB4 + 4 speakers.
- **Active Pro Laptop (`15.5 mm`)**: `312.6x221.2x15.5 mm` (`1.55 kg`), `72.4 Wh`, Mini-LED (`1600 nits`), blower + heatpipe + hinge fins, 3x TB4/5 + HDMI + SDXC + 6 force-cancelling speakers.
## Golden Recipe
Run `scripts/compare_specs.py compare` first; load `domain_cards/{smartphone_flagship,laptop_ultrabook}.json`.
## Exit Rule
Never put active blowers into `11.3 mm` fanless envelopes or fabricate missing specs.
