# Anti-Soap-Bar Sculpted Form Grammar & Cohesive CMF Harmony (`v3.4.0`)

Distilled from **Leica, Teenage Engineering, Bang & Olufsen, Sony, Braun, Nothing, Polestar**, **LeManoosh / Core77 / Yanko Design**, and winning industrial design competition boards from the user's shared knowledge base (`设计类竞赛组内知识库`, `NN/G 60-30-10`, pipeline/airport/drone/rescue/harvester award boards). All quantitative palettes live in [`assets/cmf_design_systems_v34.json`](../assets/cmf_design_systems_v34.json).

---

## 1. Anti-Soap-Bar 3-Tier Bevel Hierarchy

Never apply one blanket `R15–R20 mm` fillet across a chassis. Separate vertical plan-view corners from crisp horizontal specular catchlight chamfers:

| Tier | Role | Numeric Spec | Visual Payoff |
| :--- | :--- | :--- | :--- |
| **Primary (Architectural)** | Outer silhouette & slab deck | **`C0.8–C1.8 mm × 45°` flat diamond-cut chamfer** on horizontal perimeter; tight **`R2.5–R5.0 mm`** vertical corners | Crisp specular ribbon separates top, side, and base planes without ballooning volume into a soap bar. |
| **Secondary (Panel Break)** | Sub-deck steps, display bezels, material boundaries | **`C0.3–C0.6 mm`** chamfer (or `0.2 mm` Z step-down) | Hides thermal/adhesive mismatch and visually stacks dissimilar materials cleanly. |
| **Tertiary (Micro-Edge)** | Parting reveal rims, button wells, port collars | **`C0.12–C0.20 mm × 45°`** break chamfer | Eliminates raw `90°` butt-joint glare and fingernail snags. |

**Flat-Shading Rule for Diamond-Cut Chamfers**: Keep `45°` chamfer bands flat-shaded (or split-normal creased) so specular catchlights snap cleanly like MCD/PCD machined aluminum.

---

## 2. Taut Surfacing, Shadow Lines & Floating Plinths

1. **Taut Crowned Planes (`0.5–1.5°`)**: Slightly crown wide molded faces so ambient light reads them rigid rather than optically sagging; use G2 transitions only along the *primary* longitudinal silhouette axis while keeping cross-edges crisp.
2. **Shadowed Stepped Parting Reveal Channels (*Ma*)**:
   - Machined metal-on-metal seam: `0.05–0.10 mm`.
   - Molded plastic shadow line: **`0.3–0.8 mm` wide × `0.3–0.6 mm` deep** (sweet spot `0.5 × 0.4 mm`), burying the actual parting seam inside the vertical inner wall.
   - Structural split / core-to-armor break: **`0.6–1.2 mm`** (or `1.0–2.5 mm` on large equipment/robots observed in award boards).
3. **Cantilevered Undercut Plinth Bases**: Step lower skirts inward (`1:6` to `1:10` of chassis width) so main enclosures float over an intentional dark shadow line, hiding feet/vents and adding architectural lightness.
4. **Golden-Ratio Asymmetric Splits (`61.8% / 38.2%`)**: Divide decks functionally — calm primary field (display/speaker/grille) vs compact tactile cluster (dial, switches, exposed fasteners, ports). Reinforce every split with a physical step or material/texture shift.
5. **Anti-Pattern from Award Boards**: Never flood large unsegmented boxy volumes with a single saturated red/orange color (reads toy-like immediately). Break every large face with stepped ribs, recessed dark service bays, chamfered collars, and grid-aligned fasteners.

---

## 3. Signature Brand Form Archetypes

- **Leica (`M11` / `Q3`)**: Rectilinear Bauhaus brick + crisp `45°` top-plate chamfer + pebbled vulcanite grip wrap + diamond-knurled dials + lone vermilion dot.
- **Teenage Engineering (`TP-7` / `OP-1 Field`)**: Ultra-flat milled anodized slab + tight corner radii + exposed flush countersunk Torx fasteners + color-coded ports/actuators.
- **Bang & Olufsen (`Level` / `Balance`)**: Pearl-blasted matte aluminum + radial micro-grooved rings + warm brass hardware + matte woven charcoal acoustic core.
- **Sony / Braun / Nothing**: Strict mathematical grid alignment, recessed dark control decks, satin stainless collars, hairline LED slits (`1–2 mm`), and single-purpose functional color dots.

---

## 4. 8 AgX-Calibrated `60-25-12-3` CMF Systems

Dominant `60%` surface luminance intentionally spans `0.037` → `0.646` (zero repetitive dark-grey clones!). Dark dielectrics stay `>= 0.020` linear; dark anodized metals `>= 0.032` with `f82_specular_tint`; matte whites capped `<= 0.68`.

| Palette ID | `60%` Dominant | `25%` Secondary | `12%` Machined Hardware | `3%` Signal Accent |
| :--- | :--- | :--- | :--- | :--- |
| **`leica_titanium_champagne`** | Titanium-graphite Al (`0.218`) | Vulcanite pebble `VDI 30` | Champagne-bronze PVD | Signal vermilion enamel |
| **`te_field_silver_signal`** | Raw bead-blasted Al (`0.625`) | Matte slate elastomer `VDI 27` | PVD gunmetal Torx | Safety orange RAL 2004 |
| **`snowpeak_sand_titanium`** | Sand-anodized Ti (`0.268`) | Basalt PA66-GF30 `VDI 30` | Satin dark bronze | Ember amber diffuser |
| **`bo_nordic_olive_brass`** | Nordic olive-slate Al (`0.082`) | Charcoal bouclé `VDI 36` | Warm brushed brass | 3000K warm ivory slit |
| **`sony_obsidian_copper`** | Obsidian hard-anodize (`0.037`) | Carbon-slate grip `VDI 27` | Brushed copper-bronze | 6800K ice-cyan pinpoint |
| **`braun_stone_graphite`** | Warm stone grey `VDI 21` (`0.501`) | Graphite deck `VDI 24` | Satin 304 stainless | Functional red/yellow/green dot |
| **`nothing_alabaster_smoke`** | Alabaster ceramic (`0.646`) | Smoked translucent PC | Bead-blasted 316L steel | Signal red `#D71921` dot |
| **`polestar_slate_gold`** | Swedish slate-blue (`0.128`) | Matte charcoal Al rail | Brushed Swedish Gold | Glacier-white hairline LED |

*(Open references: LeManoosh `https://lemanoosh.com`, Core77 `https://www.core77.com`, Yanko Design `https://www.yankodesign.com`, Das Programm `https://www.dasprogramm.co.uk`, Obsolete Sony `https://www.obsoletesony.com`, `mlightcad/awesome-cad`, `phillipthelen/awesome-build123d`, `SiliconWit/code-based-mechanical-design`, `szubster/build123d-techdraw`.)*
