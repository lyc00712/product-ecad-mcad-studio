---
worldId: photoreal-pbr-and-agx-lighting
title: Anti-Plastic Electronics PBR, OpenPBR F82 & Studio HDRI/AgX Lighting
---
## When to Use
Shading, lighting, or lookdev rendering PCBs, metals, IC epoxy, ceramics, or studio views.
## Anti-Plastic Rules (CC0 + OpenPBR)
- **Measured Albedo + F82**: Use `pbr_physical_table.json` (`Metallic=1.0`, wire `F82` into `Specular Tint`). Nickel/Steel = warm-champagne, Copper = pinkish-orange (+ amber Coat if enameled), Aluminum = `Anisotropic=0.55`.
- **No Flat Scalar**: Drive Object-space `Noise` into `Roughness` & micro-`Bump`, multiply crevice `AO`, wire `Bevel` (`0.10–0.25 mm`) for edge glints.
- **Cut Dielectric Glare**: `Specular IOR Level=0.28–0.36` on matte IC epoxy (`R=0.48–0.64`), ferrite (`R=0.58–0.74`), rubber (`R=0.72–0.86`, `Sheen=0.18`).
## Studio HDRI & AgX
Use Poly Haven CC0 HDRI (`fetch_pbr_material.py --type hdri`) or procedural softbox dome + shaped `AREA` lights (`spread 60–75 deg`, 3.5:1 key:fill), `"AgX - Medium High Contrast"`, `glossy_bounces>=6`.
## Exit Rule
Audit PNGs: zero plastic sheen, distinct metal tints, grounded AO shadows, zero clipped highlights.