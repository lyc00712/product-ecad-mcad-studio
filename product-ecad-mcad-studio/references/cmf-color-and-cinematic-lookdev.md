# Industrial CMF Color Science, Tactile Weight & Chiaroscuro Storytelling Lookdev (v1.7.0)

This guide translates real manufacturing CMF standards (**RAL / OKLCH / 60-30-10**), precision machining geometry (**catchlight chamfers & parting-line shadow grooves**), authentic PCB/component colorimetry, and **chiaroscuro studio cinematography** into deterministic Blender Cycles rules.

---

## 1. Authentic Industrial CMF & Electronics Color Science (`assets/cmf_ral_palettes.json`)

Why CG electronics look "cheap" or "toy-like" even with correct geometry: **oversaturated pastel polymers, neon-bright green PCBs, and chalky mid-gray enclosures**.

1. **60-30-10 CMF Ratio & Physical Albedo Discipline**:
   - **60% Dominant Chassis**: Low-chroma structural mass (`linear albedo 0.03–0.075` for Space-Black/Anthracite hard-anodized aluminum, or `0.48–0.74` for Braun silk-gray). NEVER use `0.0` pure black or `1.0` pure white.
   - **30% Tactile Contrast**: Brushed/anisotropic metal plates, matte fine-blast polymers, optical smoked glass, or knurled surfaces.
   - **10% Precision Catchlight / Functional Accent**: Diamond-cut raw AL6061 silver micro-chamfers (`C0.35 mm`, `roughness 0.14`), rich bare C1100 copper busbars, safety-orange accents (`RAL 2004`), or self-luminous OLED readouts.
2. **Real-World Electronics Component Colorimetry (No Toy Colors)**:
   - **FR-4 Green Solder Mask (Taiyo LPI)**: Real boards are **deep olive-pine emerald**, NOT bright neon grass-green! Bare fiberglass areas sit dark (`sRGB 8, 30, 17`), copper-pour areas brighten subtly (`sRGB 15, 48, 26`), and raised copper traces shift slightly warmer (`sRGB 26, 70, 36`) with low resin translucency (`Subsurface Weight = 0.05`) and uneven handling micro-roughness (`0.18–0.34`).
   - **MOV Varistor (`14D471K`)**: Deep cobalt-slate dipped epoxy (`linear 0.032, 0.112, 0.345`), never pastel baby blue.
   - **MKP-X2 Safety Film Cap**: Muted industrial warm ochre-ivory (`linear 0.46, 0.385, 0.195`), never bright butter yellow.
   - **Electrolytic Sleeve**: Deep Nichicon/Rubycon midnight-navy (`linear 0.014, 0.042, 0.148`) with glossy PET shrink-wrap coat (`0.32`).
   - **Transformer Kapton Tape**: Rich translucent amber-mustard (`linear 0.56, 0.355, 0.048`, `coat 0.48`), never pale beige.
   - **IC Silica Epoxy & Ferrite**: Deep matte charcoal (`0.020–0.038`), suppressed specular (`Specular IOR Level 0.25–0.26`), micro-sandblast roughness `0.58–0.66`.

---

## 2. Manufacturing Weight & Tactile Density Geometry

Physical "heaviness" in product photography comes from **how light breaks across machined tolerances**:
- **Parting-Line Shadow Grooves**: Cut a real `0.4–0.7 mm` recessed dark shadow seam where top lids meet extruded bodies or bezels meet faceplates.
- **Multi-Stage Chamfers & Catchlights**: Combine outer contour fillets (`R0.3–R1.0 mm`) with `C0.3–C0.45 mm` diamond-cut silver micro-chamfers around port faceplates and OLED windows to catch razor-thin specular lines.
- **True Fastener Recesses**: Use countersunk stainless M2.5 screws with real recessed dark hex/Torx sockets instead of flat blank cylinder caps.
- **Deep Machined Flutes**: Extruded cooling flutes should be `>= 0.85 mm` deep with clean bevel lips so low-angle raking light casts crisp micro-shadows across every rib.

---

## 3. Storytelling Chiaroscuro Lighting & Cinema Camera (`export_scene.py`)

Flat, evenly-lit white/gray washout kills visual weight. Default to `mood="cinematic_dark"` for hero and macro renders:
1. **Warm-Key vs Cool-Rim Chiaroscuro (`6:1` Contrast Ratio)**:
   - **Low Grazing Raking Strip Key (`4500K`, `RGB 1.0, 0.895, 0.765`)**: Long narrow `RECTANGLE` strip (`spread 38°–44°`) at low elevation (`24°–32°`) skimming obliquely across CNC flutes, chamfers, and 35 µm PCB traces.
   - **Physical Negative-Fill Black Flag (`Studio_NegFill_Flag`)**: A pure matte-black card (`albedo 0.004`, `specular 0.0`, `visible_camera=False`) placed on the shadow flank to carve deep sculptural roll-off across metal cylinders and chassis walls.
   - **Cool Steel-Blue Rim Kicker (`7200K`, `RGB 0.70, 0.85, 1.0`)**: Tight rear-opposite strip (`spread 36°–40°`) slicing crisp cool edge separation along top chamfers, heatsink fin tips, and FR-4 cut edges.
   - **Restrained Studio HDRI (`strength 0.12–0.15`)**: Preserves crisp real-world reflections in gold/copper/aluminum without lifting shadow floors.
2. **Grounded Dark Mineral Slate Bench**: Replace bright gray diffuse backdrops with dark micro-textured architectural slate (`linear 0.024, 0.027, 0.032`, procedural roughness `0.38–0.56`) so the chassis casts deep contact shadows and subtle grounded reflections.
3. **Telephoto Compression, Subtle DoF & AgX Polish**:
   - Shoot hero & macro frames at **`75–92 mm` focal length** to eliminate wide-angle distortion and convey dense industrial mass.
   - Enable physical Depth of Field (`f/4.5` hero, `f/5.6` PCB macro, autofocused on hero target) + subtle Cycles Compositor `Fog Glow` (`threshold 2.2`, low mix) so luminous OLED displays and metallic edge catchlights breathe organically under `"AgX - Medium High Contrast"`.

---

## 4. Closed-Loop Visual Self-Training (VIGA / BlenderGym / Cortico Protocol)

After every render batch, act as a strict visual critic across 5 dimensions before accepting:
1. **Weight & Grounding**: Are contact shadows deep and anchored? Does the chassis read as heavy CNC metal rather than hollow gray cardboard?
2. **Color Truth**: Is the PCB deep olive-emerald (not neon)? Are MOV, MKP, relay, Kapton, and copper muted and authentic?
3. **Chiaroscuro & Story**: Is there clear warm-vs-cool directional light falloff with `p10 <= 35`, `contrast >= 105`, and `clipped_white < 1.0%`?
4. **Zero Defects**: `0` bare boxes, `0` wall clipping, `0` sticker borders, `0` floating pins.
5. **Distill**: Record every validated visual upgrade in Cortico `evo` ledger + compact `<=350`-token Experience Cards.
