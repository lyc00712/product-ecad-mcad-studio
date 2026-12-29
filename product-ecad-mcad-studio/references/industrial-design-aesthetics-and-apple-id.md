# Industrial Design Aesthetics, Japanese Design Masters & Apple ID / Internal Architecture (v2.0.0)

Good engineering alone produces "stiff, boxy hardware." This guide encodes **surface curvature mathematics (G2/G3)**, **Japanese industrial design masters' cognition**, **Apple Unibody exterior & M4-class internal architecture**, and **macro-level PCB copper/brass/solder-pad realism** so any product—electronic or non-electronic—reads as refined, timeless industrial craft.

---

## 1. Breaking the "Boxy Straight-Line" Trap (Industrial Styling Grammar)

1. **G2/G3 Curvature Continuity Over Plain Boxes**:
   - **G0** (sharp 90° box) feels raw and unfinished; **G1** (constant-radius arc fillet) shows an abrupt specular highlight break where flat meets arc.
   - **G2/G3 Superellipse Squircle**: Generate outer plans and cross-sections using `|x/a|^n + |y/b|^n = 1` (`n = 4.2–5.0`) or cubic Bézier/Catmull-Rom splines. Specular reflections accelerate smoothly across corners like liquid light.
2. **Chamfer Hierarchy & Highlight Flow (倒角层级与渐消面)**:
   - Layer 3 distinct radii: **Primary volume curve** (`R_eff = 10–22 mm` squircle/lathe), **Secondary surface crown** (`0.5–1.5 mm` gentle dome or soft edge transition), and **Tertiary catchlight micro-bevel** (`C0.25–0.40 mm` around ports, lids, and rims).
3. **Proportion, Center of Gravity & Negative Space (*Ku* / 留白)**:
   - Anchor volumes to Golden Ratio (`1:1.618`) or Japanese $\sqrt{2}$ (`1:1.414`). Lower the visual mass or undercut the base (`52%–78%` footprint) to create a poised, floating shadow reveal.
   - Leave calm, unornamented negative space; never clutter faces with decorative stripes, fake vents, or exposed front screws.

---

## 2. Japanese Design Masters' Design Cognition

- **柳宗理 (Sori Yanagi — *Use-Beauty / Mingei*)**: Reject stiff straight lines. Sculpt organic curves tuned for human hands—asymmetrical drip-free pouring spouts, rolled sanitary rims, wide thermally efficient bases, and smoothly tapered handles.
- **原研哉 (Kenya Hara — *Designing Design / White*)**: Treat emptiness (*Ku*) as an active vessel of meaning. Design for **five-sense tactility (Haptic)**: the micro-grain of ceramic bead-blasted aluminum, warm unglazed clay vs satin glaze, solid weight in the hand.
- **深泽直人 (Naoto Fukasawa — *Without Thought / Super Normal*)**: Create inevitable silhouettes that fit unconscious human behavior—subtle concave waist grips, soft finger recesses, quiet rounded forms that need zero explanatory labels.
- **佐藤大 (Oki Sato / nendo — *Small "!" Surprise*)**: Keep 95% of the form serene and ultra-minimal, then introduce one disciplined poetic structural twist (a recessed floating plinth, a seamless curved handle-to-rim transition, or nested vessel harmony).

---

## 3. Apple Unibody Design Language & Internal Architecture (Mac mini M4 Reference)

To achieve **85–95% fidelity** to Apple's industrial design and iFixit-verified internal engineering:

### Exterior Unibody Signatures
- **Monolithic CNC Bead-Blasted Aluminum Shell**: Extruded/milled from one seamless billet (`127 × 127 × 48–50 mm`, `G2/G3` squircle `n = 4.6`, fine ceramic bead-blast `Roughness = 0.28–0.32`, Natural Silver `(0.76, 0.78, 0.80)` or Space Black `(0.048, 0.052, 0.059)`).
- **Zero Exposed Exterior Fasteners**: NEVER place visible screws on the front or top faceplate! Fasteners live exclusively underneath a recessed circular matte-black bottom cover plate.
- **360° Floating Shadow Plinth**: Circular recessed lower foot (`Ø ~98 mm`, recessed `4.5 mm` below the chamfered aluminum skirt) creating a dark continuous perimeter shadow that doubles as the hidden thermal air intake & exhaust plenum.
- **Surgical Front I/O Restraint**: Only 2 flush stadium/pill-milled USB-C cutouts (`9.2 × 3.2 mm` with `C0.25 mm` internal shadow chamfer), a flush `Ø 3.5 mm` chamfered audio jack, and one pinpoint `Ø 0.65 mm` micro-perforated white status LED.

### Internal Stacked Radial Architecture (iFixit M4 Blueprint)
1. **Symmetric Matte-Black Custom-Profiled PCB**: Rounded corners matching the inner unibody radius, `0.05 mm` raised **ENIG gold & raw brass/copper pads**, exposed gold test-point arrays, teardrop copper traces, and dense `0402/0603` decoupling arrays.
2. **Centralized Centrifugal Blower + Curved Radial Copper-Fin Heatsink**: A large precision radial blower sits in the lower-central plenum, driving air outward through a curved multi-fin copper/aluminum heatsink stack exhausted through the rear base channel.
3. **Vertically Tiered Power & Logic Separation**: Custom isolated GaN power supply board occupies an upper/rear isolated sub-assembly (with planar transformer, bulk caps, and EMI filter), separated cleanly from the main logic & modular screwed SSD board.
4. **Black Folded FPC Ribbons & Laser-Welded EMI Shields**: Zero messy colorful loose wires—interconnect via matte-black Kapton/polyimide ribbon FPCs clamped under stainless B2B brackets with Torx screws, and flat laser-welded stainless EMI cans with thermal-pad windows.

---

## 4. Macro-Level PCB Brass/Copper Trace & Metal Contact Realism

When rendering close-ups of any PCB (`pcb_texture_gen.py` + `fine_package_builder.py`):
- **True Metallic Copper/Brass Surface Relief**: Expose selected high-current bare copper/brass bus traces, teardrop pad necks, gold edge-finger test pads, and untented gold annular-ring vias (`Metallic = 1.0`, `Roughness = 0.12–0.18`) alongside masked raised copper traces (`35 µm` bump relief).
- **Physical 3D Metallic Pads & Concave Solder Fillets**: Seat component leads on physical raised metallic ENIG pads (`0.05 mm` thick) surrounded by curved concave SAC305 tin-silver solder menisci (`Roughness = 0.24`, subtle crystalline anisotropy) rather than sticking dry pins into flat green paint.
- **Optical Macro Micro-Details**: Add faint flux-ring roughness variation around pads, micro-bevel edge highlights, and shallow macro DoF (`f/4.5–f/5.6`) focused squarely on the IC leads and gold/brass traces.
