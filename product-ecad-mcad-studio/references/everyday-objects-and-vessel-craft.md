# Non-Electronic Everyday Objects & Vessel Craft Guide (v2.0.0)

`product-ecad-mcad-studio` extends its precision CAD, CMF, and photographic rendering standards beyond electronics into **everyday industrial & craft objects**—including **cups/tumblers (水杯), pots/cookware (锅), bowls (碗), ladles/spoons (瓢), and basins (盆)**.

---

## 1. Core Form Grammar for Vessels (Zero Stiff Cylinders!)

Never model a cup, bowl, pot, or basin as a straight cylinder or sharp frustum. Real vessels are **continuous variable-thickness surfaces of revolution** (or swept organic splines):
1. **Smooth Multi-Point Spline Lathe**: Construct outer and inner wall profiles with `>= 48` radial segments and `>= 24` vertical spline stations (Catmull-Rom / cubic interpolation) with **real wall thickness (`2.0–4.5 mm`)**, subtle belly swell, and gently flared or rolled mouth rims.
2. **Elevated *Kodai* Foot Ring (高台 / 底足)**: Give bowls, basins, and ceramic cups a slightly recessed foot ring (`52–66%` of rim diameter, `4–8 mm` tall) with a crisp shadow undercut so the vessel appears poised and weightless rather than stuck flat onto the table.
3. **Sori Yanagi Functional Curves**:
   - **Pots (锅)**: Gently curved lower belly for convection & cleaning, subtle flared anti-drip pouring lip, domed brushed lid catching soft radial highlights, turned solid brass finial knob, and riveted ergonomic stainless loop handles.
   - **Ladles (瓢)**: Asymmetrical elliptical pouring bowl smoothly sweeping through a tapered metal neck into a sculpted warm American walnut handle with a subtle thumb depression (*Without Thought* grip).
   - **Tumblers / Cups (水杯)**: Subtle concave waist taper (`76 mm` rim -> `70 mm` grip waist -> `64 mm` base) that seats naturally in the palm, topped by a thin spun raw titanium drinking lip (`C0.4 mm` rounded comfort edge) and recessed silicone quiet-set foot.
   - **Basins (盆)**: Serene wide Golden-Ratio silhouette (`Ø 260 × 88 mm`) with delicate exterior horizontal lathe turning ribs (`0.4 mm` micro-grooves) that catch raking light like hand-thrown pottery.

---

## 2. Tactile Vessel CMF & Authentic Material Shaders

- **Wabi-Sabi Matte Stoneware Glaze (碗 / 盆)**: Warm off-white/celadon (`linear 0.62, 0.59, 0.53`) or charcoal-basalt (`0.045, 0.048, 0.052`) with procedural **multi-scale iron-fleck speckles** (`Voronoi` + `Noise` color-ramped into subtle dark mineral specks), satin glaze coat (`Coat Weight = 0.25`, `Roughness = 0.34–0.48`), paired with an **unglazed raw terracotta/stoneware foot rim** (`Roughness = 0.84`, gritty micro-bump) on the bottom `4 mm`!
- **Tri-Ply Cookware Metal (锅)**: Anisotropic spun brushed 304 stainless steel (`Anisotropic = 0.65`, radial UV/Object tangent roughness `0.18–0.28`), exposed warm **copper thermal band** (`(0.78, 0.34, 0.16)`, `Metallic = 1.0`), or matte cast-iron micro-pebble (`Voronoi` orange-peel bump, `Roughness = 0.56`) + turned solid brass finial (`(0.84, 0.66, 0.30)`).
- **Ceramic Powder-Coated Tumbler (水杯)**: Soft muted Sage/Slate-Taupe matte ceramic coat (`Roughness = 0.48`, `Specular IOR Level = 0.30`, ultra-fine sandblast bump) contrasting with a raw spun titanium lip (`Metallic = 1.0`, `Roughness = 0.20`).
- **Oiled American Walnut / Hinoki Wood (瓢柄)**: Procedural anisotropic wood-grain wave + noise bands (`linear 0.18..0.06` rich warm walnut brown), soft satin oil sheen (`Roughness = 0.38`, `Coat Weight = 0.15`).

---

## 3. Poetic Natural-Light Staging (Harmonious & Serene)

For everyday vessels, shift from stark technical dark-room lighting to **poetic warm architectural window-light chiaroscuro**:
- **Surface**: Warm travertine stone / pale oak / honed dark limestone tabletop with subtle organic mineral variation.
- **Lighting**: Large soft warm-daylight window key (`4800K`, oblique `32°` elevation, `spread 52°`) casting long gentle velvety shadows across the vessels + soft cool sky bounce (`6800K`, `5:1` ratio) + physical negative-fill flag to preserve delicate form gradients across curved ceramic & copper bellies.
- **Composition**: Arrange a harmonious asymmetric family (varying heights, diameters, and matte-vs-metal textures: tall tumbler, medium domed pot, wide low basin, nested stoneware bowl, diagonal walnut-handled ladle) shot with an **`85 mm` telephoto lens (`f/5.6` subtle DoF)** under `"AgX - Medium High Contrast"`.
