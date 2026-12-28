# Dual-Track Visual System: Reference Photos & Surface Textures

Use both tracks together: **geometry** provides 3D silhouettes, pins, fins, and cavities; **textures** provide typography, PCB solder-mask/pads/silkscreen, polarity stripes, and surface micro-roughness.

## Track A — Real-World Reference Images (For the Agent to Inspect Visually)

**Mandatory Pre-Modeling Gate**: Before writing 3D coordinates for any non-trivial part (connectors, cooling fans, finned heatsinks, unfamiliar ICs, box capacitors, induction coils, custom enclosures):
1. Acquire **at least 1–2 real product photos** AND a **manufacturer datasheet mechanical drawing** via host WebSearch / Ultra Librarian `image_url` / `scripts/fetch_reference_images.py`.
2. Save images into the project-local `refs/` directory (gitignored, NEVER inside the Skill package). `fetch_reference_images.py` enforces `Content-Type: image/*` and verifies PNG/JPEG/WEBP file signatures so HTML error pages are rejected.
3. **Inspect every downloaded image with your vision tool (`read_file`)** and record:
   - Overall aspect ratio (`L : W : H`)
   - Pin/lead count, pitch, bend direction, and terminal protrusion
   - Polarity markings (Pin-1 dimple, `-` stripe, `+` chamfer, silkscreen icons)
   - Fastener holes, mounting tabs, vents, and cable exit side
4. Only write geometry coordinates AFTER confirming visual anatomy—never imagine unfamiliar packages blind.

## Track B — Procedural Typography, PCB Silkscreen & CC0 PBR Materials

### 1. Component Marking & Panel Textures (`scripts/3d_scripts/texture_gen.py`)
Requires optional **Pillow** (`pip install pillow`; degrades cleanly when absent while `--help` always exits `0`):
- **SMD Value Markings**: Strictly verify EIA resistor/capacitor codes before drawing (`103` = `10 kΩ`, `10R0` = `10 Ω`, `104` = `100 nF`, `105` = `1 µF`; never invent random digits).
- **IC Laser Etching**: Subtle low-contrast light-grey markings (`RGB ~ 170–195`) on matte charcoal epoxy.
- **MKP Film Capacitors**: Crisp high-contrast black or white parameter blocks (`MKP-X2 2.0uF 275V~`, `MKPH 1200V 0.30uF ±5%`).
- **Electrolytic Sleeve Wrap**: Cylindrical unwrapped texture with wide light-grey negative stripe, repeated `—` arrows, capacitance/voltage (`470µF 25V 105°C`).
- **Ceramic Glass Touch Panel Silkscreen**: High-res cooking-zone ring, crosshairs, touch icons, and glowing `2100` LED window mask.

### 2. UV-Aligned PCB Surface Maps (`scripts/3d_scripts/pcb_texture_gen.py`)
Generates exact 1:1 physical-scale textures aligned to the PCB top face (`[0, 1] × [0, 1]` UV mapped directly to `[pcb_x_min..pcb_x_max] × [pcb_y_min..pcb_y_max]`):
- **`pcb_basecolor.png`**: Deep solder-mask green (`#0E4A22`) or matte black base, routed copper traces beneath solder mask (slightly lighter tint), exposed bright silver/tinned pads placed at real component pin coordinates, milled HV/LV isolation slot markings, white silkscreen component outlines, `+` polarity marks, and crisp reference designators (`Q1`, `BD1`, `C1`, `C2`, `C3`, `U1`, `U2`, `R1..`) offset cleanly OUTSIDE component footprints so text is never hidden underneath parts.
- **`pcb_roughness.png`**: Low roughness (`~0.18`) on exposed metallic solder pads, medium glossy roughness (`~0.35`) on solder mask, slightly rougher (`~0.55`) on white silkscreen ink.

### 3. Level-of-Detail (LOD) for Small Passives
- **Close-up / Macro shots**: Full chamfered dielectric body + separate wrap-around silver end caps + bottom solder fillets + top value marking texture.
- **Mid-range shots**: Simplified wrap-around silver end-cap geometry + shared UV marking texture.
- **Repeated identical parts**: Share Blender mesh datablocks & image textures to minimize memory footprint.

### 4. CC0 PBR Material & Studio HDRI Fetcher (`scripts/fetch_pbr_material.py`)
Pure Python `urllib` client downloading CC0 textures into `.ecad_assets/materials/` and CC0 studio HDRIs into `.ecad_assets/hdris/`:
- **ambientCG v3** (v2 is deprecated):
  - `GET https://ambientcg.com/api/v3/assets?type=material&q=<query>&limit=5&include=downloads,maps`
  - Selects `1K-JPG` or `2K-JPG` zip download, verifies `zipfile.is_zipfile`, extracts `Color`, `NormalGL`, `Roughness`, and optional `Metalness`.
- **Poly Haven PBR & Studio HDRIs**:
  - Materials: `GET https://api.polyhaven.com/assets?type=textures` and `/files/<id>` (`Diffuse`/`col`, `nor_gl`, `Rough`, `Metal`).
  - Studio HDRIs: `python scripts/fetch_pbr_material.py --source polyhaven --type hdri download studio_small_09 --resolution 1k` validates EXR/HDR magic headers and caches into `.ecad_assets/hdris/polyhaven/` for `export_scene.setup_world_studio_hdri()`.
  - Record `"Powered by Poly Haven / ambientCG (CC0)"` in project credits.

### 5. Blender 4.x / 5.x Safe Anti-Plastic Principled BSDF Wiring
See `references/pbr-materials-and-shaders.md` and `references/lighting-and-agx-lookdev.md` for full CC0 values (`assets/pbr_physical_table.json`), OpenPBR F82 metallic edge tint (`Specular Tint`), `Specular IOR Level` glare reduction, Object-space micro-roughness/bump/AO/Bevel wiring, and `"AgX - Medium High Contrast"` studio lighting. Always look up Principled BSDF by `node.type == "BSDF_PRINCIPLED"` and probe socket names dynamically:
- `"Transmission Weight"` (4.x/5.x) vs `"Transmission"` (3.x)
- `"Coat Weight"` (4.x/5.x) vs `"Clearcoat"` (3.x)
- `"Specular IOR Level"` (4.x/5.x) vs `"Specular"` (3.x)
- Normal maps MUST set `image.colorspace_settings.name = "Non-Color"` and route through a `ShaderNodeNormalMap` node; Roughness and Metallic maps MUST also use `"Non-Color"`.
