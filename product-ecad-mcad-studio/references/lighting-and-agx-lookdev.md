# Natural Studio Lighting, CC0 HDRI & AgX Lookdev Checklist

> **Origin & License**: 100% original MIT lookdev guide grounded in **AgX** scene-referred color management (`sobotka/AgX`), real studio light CCTs from `AntonPalmqvist/physically-based-api` (**CC0-1.0**), Blender 5.x AgX/measurement conventions from `gokayfem/video-to-blender` (**MIT**), and Poly Haven **CC0-1.0** studio HDRIs.

---

## 1. Why Flat Studio Lighting Kills Realism

Three-point `AREA` lights inside a uniform grey world (`RGB = 0.09`) create two immediate CG defects:
- **Dead, Flat Metals**: Conductors (`Metallic = 1.0`) reflect their surrounding 360° environment; reflecting uniform grey makes brushed aluminum, gold pins, and solder tin read as painted grey plastic.
- **Washed-Out Shadows**: Unshaped `180°` area lights flood every cavity equally, destroying contact shadows and micro-depth between PCB components.

---

## 2. Hybrid Natural Studio Lighting Architecture (CC0 HDRI + Shaped Softboxes)

`scripts/3d_scripts/export_scene.py` (`setup_studio_environment`) and `scripts/3d_scripts/build_component_atlas_demo.py` implement a two-tier physical lighting rig:

1. **Tier 1 — Real CC0 Studio HDRI (Preferred)**:
   - Fetch a clean studio HDRI (`studio_small_09`, `studio_small_08`, `ferndale_studio_01`) into project-local `.ecad_assets/hdris/` via:
     `python scripts/fetch_pbr_material.py --source polyhaven --type hdri download studio_small_09 --resolution 1k`
   - Wire into World via `ShaderNodeTexCoord (Generated)` -> `ShaderNodeMapping (Rotation Z)` -> `ShaderNodeTexEnvironment` -> `Background (Strength = 0.65–0.90)`.
   - Rotate `Mapping.Rotation.Z` to place bright softbox reflections along cylindrical electrolytic cans, gull-wing leads, and heatsink bevels while keeping **dark negative-fill bands** adjacent to reflections for crisp metallic contrast.
2. **Tier 2 — High-Dynamic-Range Procedural Studio Softbox Dome (Automatic Offline Fallback)**:
   - When no `.exr`/`.hdr` file is cached, build a procedural HDR studio dome in the World node tree (`Generated` spherical coordinates -> dark studio floor/walls `0.025–0.05` + crisp warm key softbox strip `intensity ~4.5` + cool side fill strip `intensity ~2.2` + overhead cyclorama strip `intensity ~2.8` + dark negative-fill gaps).
   - Guarantees rich, realistic specular reflection bands on solder, gold, copper, glass, and aluminum even completely offline.
3. **Shaped Physical Area Lights (`spread` Control + Real CCTs)**:
   - **Key Light** (`5600 K`, linear `(1.0, 0.965, 0.915)`, `shape = 'RECTANGLE'`, **`spread = 65°–75°`**): Positioned `35°–50°` off-camera and `40°–55°` elevated to sculpt component silhouettes and cast soft grounded shadows across the PCB.
   - **Rim / Kicker Light** (`6500 K`, linear `(0.92, 0.96, 1.0)`, `shape = 'RECTANGLE'`, **`spread = 55°–68°`**): Grazing rear-top angle catching beveled IC edges, gull-wing lead knees, heatsink fins, and fan airfoils.
   - **Subtle Cool Fill / Negative Fill (`3:1` to `4:1` Key:Fill ratio)**: Keep fill gentle (`25%–33%` of key energy, larger soft size) and NEVER place a bright frontal lamp on the camera axis—preserve shadow floor depth.
4. **Grounded Cyclorama / Studio Bench Floor**:
   - Give the studio surface subtle matte micro-grain (`Roughness = 0.66–0.78`, `Specular IOR Level = 0.30`) instead of a mirror or pure flat diffuse plane so soft contact shadows anchor the PCB and enclosure cleanly.

---

## 3. AgX Color Management & Cycles Realism Iron Laws

| Setting | Recommended Value (Blender 4.x / 5.x) | Physical Purpose |
|---|---|---|
| `scene.view_settings.view_transform` | `"AgX"` | Natural highlight roll-off & desaturation (no neon-yellow/clipped highlights on bright metals/LEDs) |
| `scene.view_settings.look` | `"AgX - Medium High Contrast"` (or `"AgX - Base Contrast"` for technical flat reads; `"AgX - Punchy"` for dark hero shots) | Always use the full `"AgX - ..."` prefix in Blender 5.x |
| `scene.view_settings.exposure` | `-0.25` to `+0.15` (calibrate **first**, before editing material colors!) | Controls global scene luminance without distorting physical albedo ratios |
| `scene.cycles.max_bounces` / `glossy_bounces` | `8` total / `4` diffuse / `6` glossy / `6` transmission | Eliminates dark dead patches in inter-fin heatsink & glass reflections |
| `scene.cycles.sample_clamp_indirect` | `8.0` (keep `sample_clamp_direct = 0.0`) | Suppresses indirect fireflies while keeping crisp specular metal peaks |
| `scene.cycles.use_denoising` | `True` (OpenImageDenoise, `samples >= 48–64` for final macro) | Clean shadow transitions without smearing silkscreen or micro-grain |

---

## 4. Goal-Driven Lighting Plan & Pre-Delivery Calibration Order

Before rendering, define a concise 5-field Lighting Plan (`Goal`, `HDRI + Rotation`, `Key/Fill Ratio`, `AgX Look + Exposure`, `Target Highlights & Grounding`) and tune strictly in this order:
1. **Exposure First**: Adjust `view_settings.exposure` until midtones (`luma p50`) sit cleanly and highlights (`luma p90–p99`) do not clip white silkscreen or brushed aluminum.
2. **HDRI Rotation & Key/Fill Balance**: Rotate the studio dome so specular bands sweep across curved aluminum cans, copper coils, and solder fillets; keep shadows grounded (`luma p10` readable, neither crushed dead black nor washed grey).
3. **AgX Contrast Look**: Switch between `"AgX - Base Contrast"` and `"AgX - Medium High Contrast"` to match desired contrast ratio (`p90 - p10`) rather than artificially cranking roughness or darkening albedos.
4. **Material Micro-Detail Last**: Only after lighting and exposure are balanced, fine-tune per-material roughness bands, `Specular IOR Level`, and micro-bump strength.

### Pre-Delivery Photorealism Visual Checklist
- [ ] Zero flat-plastic dielectrics: IC epoxy shows matte micro-grain (`Specular IOR Level <= 0.36`); nylon/PBT shows soft EDM sheen, never glossy toy plastic.
- [ ] Real metallic separation: Aluminum (neutral bright), Nickel/Steel (warm champagne), Copper (pinkish-orange/enameled amber), Gold (rich warm), Solder (bright rippled silver) are immediately distinguishable by color + grazing F82 sheen.
- [ ] Crisp reflections & micro-bevel glints: Studio softbox reflections + dark negative-fill bands sweep across metallic leads, USB-C shells, and heatsink fins.
- [ ] Natural shadow grounding: Components cast soft contact shadows onto the PCB and crevices darken via AO—zero floating/pasted-on look.
- [ ] Highlight integrity under AgX: Silkscreen labels, LEDs, and silver pads stay crisp with zero blown-out white clipping.
