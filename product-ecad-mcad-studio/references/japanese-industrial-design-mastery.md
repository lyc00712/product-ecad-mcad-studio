# Japanese Industrial Design Books, Form Language & Structural Drawing Mastery (v3.2.0)

Never settle for stiff, boxy, or overly technical Western CAD silhouettes. This reference distills **7 authoritative Japanese industrial design books & masters** into concrete **3D spline geometry laws, CMF palettes, *Shoji* daylight staging, and Japanese *Bunkaizu* (分解図) / *Danmenzu* (断面図) structural drawing standards**.

---

## 1. Authoritative Japanese Design Books & Actionable 3D Laws

| Master & Core Books | Philosophy | Direct 3D CAD & Blender Geometry Translation |
|---|---|---|
| **柳宗理 (Sori Yanagi)** — *《柳宗理随笔》*, *《工艺与工业设计》* | **用之美 (*Mingei*)**: Hand-sculpted plaster-model organic forms born from human grip. | **ZERO stiff straight extrusions.** Build vessels, handles, and spouts via continuous Catmull-Rom / cubic Bézier splines with smooth **thick-to-thin ergonomic taper** (`±20–35%` cross-section flow) and **zero abrupt 90° handle-to-body collars**. |
| **深泽直人 (Naoto Fukasawa)** — *《具象设计 (Embodiment)》*, *《无意识设计 (Without Thought)》*, *《Super Normal》* | **无意识设计 & 轮廓溶解**: Objects fit unconscious human touch and dissolve calmly into space. | Replace protruding blocky switches with **flush shallow concave finger dimples** (`0.6–1.2 mm` depth) or subtle stepped rims. Use monolithic calm volumes with continuous **G3 pillow/pebble radii** (`superellipse n = 2.6–4.4`) and single-tone quiet surfaces. |
| **原研哉 (Kenya Hara)** — *《设计中的设计 (Designing Design)》*, *《白 (White)》* | **空 (*Ku*) & 五感触觉 (*Haptic*)**: Emptiness is an active vessel; white holds infinite sensory nuance. | Reserve **≥ 40% clean visual negative space (*Ma*)** on product faces and **18–24% frame margin** in renders. Pair **warm alabaster / unglazed ceramic white** (`sRGB #EFECE4`, `R = 0.62–0.78`) with **tactile natural hinoki/walnut wood** and diffused ***Shoji* paper window light** (`spread 90–115°`). |
| **黑川雅之 (Masayuki Kurokawa)** — *《日本的八个审美意识》*, *《材质的灵魂》* | **微·并·气·间·秘·素·假·破** & **阴翳 (*In'ei*)**: Material soul, quiet shadow intervals, and subtle asymmetry. | See Section 2 exact 8-aesthetic parameter mapping: micro-bevels (**微** `C0.25 mm`), shadow reveal grooves (**间** `1.2–2.5 mm` undercut), hidden fasteners (**秘** `0` exterior screws), unadorned raw materials (**素** raw wood/clay/matte metal), poetic asymmetry (**破** offset spout/cord). |
| **荣久庵宪司 (Kenji Ekuan / GK)** — *《道具的哲学》*, *《幕之内便当美学》* | **道具与幕之内秩序 (*Makunouchi*)**: Compact modular internal nesting + iconic everyday ergonomics. | Pack internals with zero wasted cavities (like a Japanese bento box: nested tank, coaxial heater/thermostat, concentric fan duct) while wrapping the outside in a single poised teardrop/cylindrical silhouette (e.g., Kikkoman dispenser). |
| **佐藤大 (Oki Sato / nendo)** — *《nendo的间距 (50/50)》* | **95% 极致克制 + 5% “!” 诗意结构转折**: Slender edges and quiet visual lightness. | Keep outer rim walls visually slender (`1.2–2.0 mm` chamfered lip), float heavy bases on a recessed shadow plinth (`3–5 mm` reveal), and limit accent detail to **ONE** single warm timber finial, glowing 2700K amber pin, or delicate handle curve. |
| **清水吉治 (Koji Shimizu) & 川崎晃義** — *《プロダクトデザインのための製図》*, *《产品设计草图》* | **日本工业设计制图、分解图 (分解図) 与断面图 (断面図)**: Unifying graceful exterior curves (*High-light lines*) with honest internal wall thickness & assembly economy. | Render structural cutaways and exploded views on **bright warm alabaster drafting paper (`#EDEAE2`)**, using **ultra-fine muted warm-graphite hairline trace lines** (`Ø 0.22–0.32 mm`, NOT chunky saturated yellow bars), clean wall-thickness sections, and calm `105–130 mm` telephoto elevation perspective. |

---

## 2. Kurokawa's Eight Japanese Aesthetics Mapped to 3D Parameters

1. **微 (*Bi* — Micro-Detail)**: `C0.20–0.35 mm` continuous highlight chamfers, subtle `0.4 mm` parting shadow grooves, fine `Voronoi+Noise` stoneware/washi micro-grain.
2. **并 (*Hei* — Coexistence)**: Harmonious two-material pairing (Warm Ceramic White + Natural Hinoki Wood, OR Matte Sumi Charcoal + Oiled Walnut + Muted Brushed Brass). Never use > 3 competing colors.
3. **气 (*Ki* — Atmosphere / Aura)**: Soft directional ***Shoji* window light** (`4600K–5200K` warm daylight key + cool sky indirect fill + warm plaster floor bounce) casting gentle translucent penumbras—never harsh dark theatrical spotlights for everyday domestic products.
4. **间 (*Ma* — Breathing Interval)**: Intentional `1.5–4.0 mm` shadow reveals separating floating bases, lids, and wood/ceramic transitions; `18–24%` quiet frame margin.
5. **秘 (*Hi* — Hidden Engineering)**: **Zero exposed exterior screws or mechanical clutter.** Conceal thermostats, piezoelectric discs, fans, screws, and PCBs inside clean monolithic shells—reveal them ONLY in dedicated *Danmenzu* (断面図) cutaways and *Bunkaizu* (分解図) exploded views.
6. **素 (*So* — Raw Honesty)**: Let materials speak unadorned—matte unglazed porcelain (`R 0.68`, `Spec 0.14`, `Coat 0.0`), satin brushed 304 steel (`R 0.26`), natural matte hinoki/walnut wood (`R 0.56`, subtle wood-grain bump, `Coat 0.0`), translucent frosted opal glass/PP (`Transmission 0.45`, `Roughness 0.42`).
7. **假 (*Ka* — Soft Ephemerality)**: Warm `2700K` internal glow softly diffusing through frosted porcelain/lantern walls or a single subtle mist plume/ambient pin light.
8. **破 (*Ha* — Subtle Asymmetric Balance)**: Gentle organic asymmetry (a graceful sweeping gooseneck spout counterbalanced by an arched handle, or an off-center lid vent) that breaks dead mechanical symmetry into living grace.

---

## 3. Japanese *Bunkaizu* (分解図) & *Danmenzu* (断面図) Presentation Rules

When presenting everyday products in **Japanese Industrial Design style** (via `exploded_view_engine.setup_japanese_studio_stage`):
- **Value-Matched Studio Backdrop (No Gloomy Mid-Grey!)**:
  - **Dark / Sumi / Glass Products**: Luminous warm alabaster / washi paper (`linear (0.86, 0.84, 0.80)`, rendered `#F1EFEA`) with vertical Shoji side-key softbox + crisp back-rim strip light so dark silhouettes have sculptural specular roll-off.
  - **White / Porcelain / Translucent Lantern Products**: Refined warm light-stone gradient sweep (`linear (0.56, 0.54, 0.50)`, rendered `#DBD8D3 → #BEBBB5`) paired with a back-rim Fresnel strip and camera-invisible negative-fill flags so glowing white silhouettes pop crisply instead of washing out.
  - **Mixed Matte-Black + Glowing Diffuser Products**: Neutral mid-gray sweep (`#A5A6A8`) balancing black-ring specular rims against bright opal surfaces.
- **Implicit Coaxial Alignment vs. Technical Hairlines**: 9/10 award-winning commercial *Bunkaizu* renders **omit floating dashed lines entirely**—relying on razor-clean coaxial alignment of screws, O-rings, flanges, and carrier frames. Use ultra-fine muted warm-graphite hairlines (`Ø 0.22–0.32 mm`, never chunky yellow bars) only when explicit technical assembly-manual callout lines are requested.
- **Cutaway (*Danmenzu*) Discipline**: Prefer **pure-`bmesh` 180°–270° radial/longitudinal revolutions** with **flat-shaded (`smooth=False`) planar section caps**, clean quad tank floors (no center triangle-fan pinch), sectioned inner chimneys/baffles, and hidden front-face buttons—zero jagged boolean artifacts.
- **Camera Grammar**: Calm `95–125 mm` telephoto lens with low elevation (`12°–16°` for hero; `18°–22°` 3/4 view for exploded stacks so wide discs never visually overlap in 2D projection), just like MUJI, BALMUDA, and Good Design Award (*G-Mark*) monographs.

---

## 4. CMF-to-Form & Micro-Craft Detail Laws (Distilled from Award-Winning Industrial Design References)

1. **"CMF to Form" Discipline (先定材质工艺，再反推造型)**: Derive silhouette curvature, edge sharpness, and surface relief directly from the chosen material's manufacturing physics (lathed straight-grain hinoki cypress, deep-drawn powder-coated steel, flame-welded borosilicate glass, CNC diamond-cut aluminum). Spread roughness intentionally across three tiers: **dead-matte elastomer/wood (`R 0.55–0.90`)**, **satin bead-blasted/brushed metal (`R 0.24–0.38`)**, and **specular CNC chamfer or dead-front glass (`R 0.04–0.15`)**.
2. **Handle, Spout & Rod Ferrule Transitions**: Never boolean-stick handles, spouts, or slender rods at raw `90°` edges. Use **2–3 mm flared meniscus fillets** at tubular/spout roots, **explicit stepped metallic ferrules/collars** (e.g., satin brushed brass or matte sumi sleeves) at handle-to-body junctions, and **G2 continuous sweeps (`R25–45 mm`)** on molded cantilevers.
3. **Flush Controls, Micro-Buttons & Parting-Line Hierarchy**:
   - **Precision flush seams / button bezels**: `0.5–0.8 mm` width with recessed dark shadow throat (`0.6–1.0 mm` deep); seat flush chamfered brass/aluminum micro-discs or CNC `45°` diamond-cut rotary dials (`1.2–1.8 mm` bevel) cleanly inside recessed pockets—never glue protruding washer rings onto curved walls.
   - **Functional module parting lines**: `1.2–2.0 mm` crisp shadow reveal separating lids, skirts, or control fascias.
   - **Architectural floating `Ma` gaps**: `2–3 mm` concentric gimbal air gap or `3–6 mm` recessed floating shadow plinth under vessels/appliances.
4. **Translucent & Luminous Diffuser Proportions**: Always model real `2.0–3.0 mm` wall thickness with nested internal chambers (water tanks, mist chimneys, infusers). For frosted porcelain or opal PMMA diffusers (`R 0.28–0.45`, `Subsurface/Transmission`), recess the warm `2700–3000K` light core behind a clean `1–2 mm` bezel/lip so glow is velvety and even without raw LED hot spots. Keep upright cylindrical vessels near `H:D ≈ 1.15–1.55` for poised domestic balance.
