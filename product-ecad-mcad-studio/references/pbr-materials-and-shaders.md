# Physically Based Electronics Materials & Anti-Plastic Shader Guide

> **Upstream Provenance & Licenses**: Measured linear sRGB albedos, OpenPBR F82 metallic edge tints, dielectric IORs, and light CCTs are extracted from [`AntonPalmqvist/physically-based-api`](https://github.com/AntonPalmqvist/physically-based-api) (**CC0-1.0**, stored in `assets/pbr_physical_table.json`). Layered energy-conservation rules follow [`AcademySoftwareFoundation/OpenPBR`](https://github.com/AcademySoftwareFoundation/OpenPBR) (**Apache-2.0**). Procedural shader graph architecture and `PROCEDURAL` vs `TEXTURE` routing are adapted from [`VAST-AI-Research/ShaderAgent`](https://github.com/VAST-AI-Research/ShaderAgent) (**MIT**) and [`gokayfem/video-to-blender`](https://github.com/gokayfem/video-to-blender) (**MIT**).

---

## 1. Why Electronics Renders Look "Plastic" (and the 5 Mandatory Fixes)

A flat scalar `Principled BSDF` (`Base Color = constant`, `Roughness = constant`, default `Specular IOR Level = 0.5`) turns every metal, ceramic, silica-filled IC epoxy, and injection-molded polymer into cheap CG plastic. Eliminate the plastic look with five physical rules:

1. **Measured Linear Albedo + OpenPBR F82 Grazing Tint**: Real conductors NEVER use arbitrary grey guesses—nickel and stainless steel carry subtle warm-champagne tints (`(0.697, 0.641, 0.563)`), bare copper is pinkish-orange (`(0.932, 0.623, 0.522)`), and grazing angles shift via **F82 `Specular Tint`** (Blender 4.x/5.x Principled BSDF `Specular Tint` color socket at `Metallic = 1.0`).
2. **Never Leave `Roughness` Scalar**: Drive `Roughness` through an **Object-space** (`ShaderNodeTexCoord.Object`, independent of missing UVs) multi-frequency procedural `Noise` / stretched `Wave` mapped into a narrow physical band (`Map Range`), so highlights break up organically across micro-scratches, EDM mold grain, and solder ripples.
3. **Kill Fake Dielectric Plastic Sheen (`Specular IOR Level` & Real `IOR`)**: Default `Specular IOR Level = 0.5` (`IOR = 1.5`) makes matte silica-filled IC epoxy, sintered Mn-Zn ferrite, rubber, and matte nylon look oily. Lower `Specular IOR Level` to `0.28–0.38` on matte/porous dielectrics and assign measured polymer/glass `IOR` (`PP 1.492`, `PC 1.585`, `Glass 1.52`, `Sapphire 1.768`).
4. **Micro-Structure Relief, Crevice AO & Micro-Bevel Edge Glints**:
   - Feed fine Object-space procedural height into `ShaderNodeBump` (`Strength = 0.03–0.09`, `Distance = 0.0002–0.0008 m`) for IC sandblast grain, brushed aluminum streaks, reflow solder ripples, and sintered ferrite pores.
   - Multiply subtle `ShaderNodeAmbientOcclusion` (`Distance = 0.004–0.010 m`) into `Base Color` so pin roots, heatsink fin channels, and connector cavities have grounded micro-shadows.
   - Wire `ShaderNodeBevel` (`Radius = 0.00010–0.00025 m`, `Samples = 4`, Cycles) into `Bump.Normal` / `BSDF.Normal` so hard mechanical corners catch razor-thin physical specular glints instead of CG knife-edges.
5. **High-Dynamic-Range Reflections**: Conductors (`Metallic = 1.0`) derive >80% of their realism from environment reflections—pair with a CC0 studio HDRI or high-contrast procedural softbox dome (`references/lighting-and-agx-lookdev.md`).

---

## 2. Measured Physical Electronics Reference Table (`CC0-1.0`, `assets/pbr_physical_table.json`)

### Conductors (Set `Metallic = 1.0` & Wire `F82` into `Specular Tint`)

| Electronics Material | Linear sRGB Albedo (`Base Color`) | OpenPBR `F82` Grazing Tint (`Specular Tint`) | Realistic `Roughness` Band | `Anisotropic` / Layer Notes |
|---|---|---|---|---|
| **Aluminum (Extruded / CNC Heatsink)** | `(0.916, 0.923, 0.924)` | `(0.910, 0.936, 0.959)` | `0.19 – 0.31` | `Anisotropic = 0.55`, directional stretched brushed noise |
| **Aluminum (Anodized Black / Bead-Blast)** | `(0.050, 0.050, 0.050)` | `(0.910, 0.936, 0.959)` | `0.26 – 0.36` | `Metallic = 0.92`, fine isotropic bead-blast + subtle oxide `Coat = 0.18` |
| **Copper (Busbar / Heatpipe / Trace)** | `(0.932, 0.623, 0.522)` | `(0.982, 0.947, 0.945)` | `0.16 – 0.27` | `Anisotropic = 0.38`; enameled wire adds amber `Coat Weight = 0.68`, `Coat IOR = 1.56` |
| **Gold (ENIG Pads / Pin Headers)** | `(1.000, 0.773, 0.307)` | `(0.971, 1.000, 0.994)` | `0.12 – 0.20` | `Anisotropic = 0.20`, crisp mirror-satin reflections |
| **Brass (Terminals / Standoffs / Lug)** | `(0.910, 0.778, 0.423)` | `(0.952, 0.979, 1.000)` | `0.17 – 0.28` | `Anisotropic = 0.30`, machined lathe/stamped micro-grain |
| **Nickel (USB-C Shell / RF Shield Can)** | `(0.697, 0.641, 0.563)` | `(0.815, 0.834, 0.871)` | `0.18 – 0.30` | Warm-champagne hue (NOT cold white aluminum); `Anisotropic = 0.32` |
| **Stainless Steel (Shield / Fasteners)** | `(0.669, 0.639, 0.598)` | `(0.789, 0.823, 0.870)` | `0.19 – 0.32` | Stamped grain + crisp micro-bevel edges |
| **Solder Tin / SAC305 (Fillets / Leads)** | `(0.760, 0.780, 0.810)` | `(0.860, 0.880, 0.910)` | `0.13 – 0.24` | Dual-scale molten reflow ripple bump (`Strength = 0.04`) |
| **Titanium (Flagship Midframe)** | `(0.441, 0.400, 0.361)` | `(0.865, 0.906, 0.946)` | `0.22 – 0.34` | Fine brushed PVD/raw grade-5 grain, `Anisotropic = 0.48` |
| **Silicon Die** | `(0.345, 0.369, 0.426)` | `(0.720, 0.701, 0.663)` | `0.04 – 0.08` | Mirror-flat wafer sheen |

### Dielectrics, Ceramics, Ferrites & Polymers (`Metallic = 0.0` Unless Sintered Composite)

| Electronics Material | Linear sRGB Albedo | Measured `IOR` | `Specular IOR Level` | `Roughness` Band | OpenPBR Layer / Micro-Surface |
|---|---|---|---|---|---|
| **IC Transfer-Mold Epoxy** | `(0.032, 0.034, 0.038)` | `1.54` | `0.34` | `0.48 – 0.64` | High-freq silica micro-grain bump (`Scale ~2200`, `Strength ~0.07`) + AO |
| **Sintered Mn-Zn Ferrite** | `(0.068, 0.072, 0.080)` | `1.65` | `0.32` | `0.58 – 0.74` | `Metallic = 0.08`, porous ceramic-powder dual noise bump |
| **MLCC Ceramic (BaTiO3)** | `(0.620, 0.430, 0.210)` | `1.50` | `0.46` | `0.22 – 0.34` | Glazed `Coat Weight = 0.42`, `Coat Roughness = 0.14` |
| **Alumina Substrate ($Al_2O_3$)** | `(0.860, 0.850, 0.810)` | `1.50` | `0.36` | `0.52 – 0.66` | Chalky micro-ceramic bump, zero glossy plastic coat |
| **Nylon PA66 / PBT / PC / PP** | Part color | `PP 1.492` / `PC 1.585` / `PVC 1.542` | `0.38 – 0.42` | `0.42 – 0.58` | Injection-mold EDM micro-grain (VDI-27), never mirror-smooth |
| **Rubber / Silicone Elastomer** | `(0.023, 0.023, 0.025)` | `1.50` | `0.28` | `0.72 – 0.86` | `Sheen Weight = 0.18` (dust micro-scatter), fine matte grain |
| **PCB Solder Mask (FR-4 Resin)** | Deep green/black | `1.52` | `0.48` | `0.26 – 0.38` | `Coat Weight = 0.32`, `Coat Roughness = 0.18` + faint fiberglass weave bump |
| **Borosilicate Glass / Sapphire** | `(0.988, 0.992, 0.985)` | `1.52` / `1.768` | `0.50` | `0.02 – 0.06` | `Transmission Weight = 0.95–1.0` (or tinted AR `Coat = 0.90` on camera lenses) |
| **Polyimide Kapton / FPC** | `(0.830, 0.288, 0.036)` | `1.50` | `0.48` | `0.18 – 0.28` | Translucent amber coat (`Coat Weight = 0.45`, `Coat Roughness = 0.12`) |

---

## 3. OpenPBR Layered Material Decision Tree (`Apache-2.0`)

Follow the physical energy-conserving layer stack from bottom to top—activate ONLY layers physically present on the real part:
1. **Conductor vs Dielectric (`Metallic`)**: Binary `1.0` for bare/plated metals, `0.0` for dielectrics (`0.05–0.15` only for sintered ferrite/metallic-flake composite). Never use `0.5` metallic to "make plastic look metallic".
2. **Base Surface (`Base Color` + `Roughness` + `Anisotropic`)**: Use measured linear sRGB albedo (`>= 0.02` linear—never pure `(0,0,0)` dead black, `<= 0.90` on dielectrics—never pure `(1,1,1)` clipped white). Modulate roughness procedurally.
3. **Dielectric Fresnel (`IOR` + `Specular IOR Level`)**: Set real `IOR` and attenuate `Specular IOR Level` (`0.28–0.38`) on micro-rough matte materials (IC epoxy, ferrite, rubber, matte powder coat) to remove oily specular washout.
4. **Clear Dielectric Overcoat (`Coat Weight` / `Coat Roughness` / `Coat IOR` / `Coat Tint`)**: Use ONLY when a physical top film exists—enameled copper wire, PCB solder-mask resin, glazed MLCC/MOV ceramic, anodized aluminum oxide, glossy relay shell, or camera AR glass. Never slap Coat onto matte IC epoxy or nylon!
5. **Transmission & Subsurface**: Enable `Transmission Weight` for ceramic glass/LED lenses/acrylic light pipes; keep `Subsurface` minimal (`<= 0.08`) only for translucent white nylon/silicone seals.
6. **Fuzz / Sheen**: Subtle `Sheen Weight` (`0.12–0.22`) on matte silicone/rubber/acoustic ePTFE mesh to mimic grazing micro-scatter.

---

## 4. Procedural vs Image Texture Routing & Shader Graph Discipline (`ShaderAgent` + `video-to-blender`)

- **The Lighting Test (`PROCEDURAL` vs `TEXTURE`)**: Ask *"If the light moves, do the surface pattern's highlights, shadows, or brushed streaks shift with the light?"*
  - **YES -> `PROCEDURAL`**: Brushed aluminum, sandblasted IC epoxy, sintered ferrite, reflow solder ripple, woven FR-4 substrate, EDM molded plastics, anodized bead-blast -> author via Object-space procedural nodes (`Noise`, `Voronoi`, `Wave`, `Bump`, `Ambient Occlusion`, `Bevel`, `Map Range`).
  - **NO -> `TEXTURE`**: Silkscreen typography, EIA resistor codes (`103`/`10R0`), IC laser markings, capacitor sleeves, PCB pad/trace masks -> author via Pillow `texture_gen.py` / `pcb_texture_gen.py` and combine ON TOP of procedural micro-roughness/bump so printed text still obeys physical light!
- **Color-Space Iron Law**: Albedo/silkscreen PNGs = **`sRGB`**; Roughness, Metalness, Normal, Bump, AO maps = **`Non-Color`**.
- **Object-Space Scale Hygiene**: Use `ShaderNodeTexCoord.Object` (in meters, matching Blender scene scale) when UVs are absent or heterogeneous so grain frequency stays physically consistent across `0805` SMD parts and `280 mm` chassis panels.
- **Iterative Visual Critic Loop**: After rendering, audit 5 dimensions—(1) *plastic sheen / over-smoothness*, (2) *metallic reflection richness & warm/cool tint accuracy*, (3) *edge readability (bevel catchlights & AO crevices)*, (4) *text/silkscreen legibility without blow-out*, (5) *shadow grounding*—adjust parameters and re-render before sign-off.
