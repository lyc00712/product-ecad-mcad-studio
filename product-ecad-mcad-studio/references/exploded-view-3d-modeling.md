# 3D Exploded-View Modeling & Decomposition Engineering Guide (`v3.0.0`)

An industrial exploded view is **NOT** "randomly scattering parts upward in Z." It is a disciplined technical & aesthetic blueprint that makes **assembly sequence, mating relationships, sub-assembly hierarchy, and kinematic motion vectors** immediately legible at a single glance.

---

## 1. Six Exploded-View Topology Archetypes

Select the topology matching the product's physical disassembly mechanics:

| Archetype | Best Product Domains | Primary Vectors & Camera Setup |
|---|---|---|
| **1. Coaxial Linear Explode** | Mechanical pencil, flashlight, camera lens, syringe, lotion pump | Single shared centerline axis (`+X`/`-X` or `30°–45°` heroic diagonal); all concentric parts aligned strictly to one axis |
| **2. Vertical Z-Stack Layer Explode** | Smartphone, laptop, induction cooker, watch, vacuum bottle | Primary `+Z` / `-Z` vertical lift from core chassis outward; clean horizontal strata |
| **3. Multi-Axis Sub-Assembly Radial** | Mechanical pencil (axial core + radial pocket clip), flip-top bottle (axial body/lid + radial latch/hinge/lock), GaN power hub | Primary axis for core stack + orthogonal lateral (`±X`/`±Y`) pull-out for clips, buttons, latches, pins, handles, and side plates |
| **4. Isometric / Trimetric Technical** | Manufacturing manuals, patent figures, spare-parts catalogs | `35.264°` elevation / `45°` azimuth with orthographic or `95–125 mm` telephoto lens (zero wide-angle distortion) |
| **5. Cutaway + Partial Explode Hybrid** | Vacuum flask, gearbox, pressure cooker, enclosed PCBA | Keeps main housing sectioned (`50%` cutaway) in place while pulling the internal mechanism out along its axis so housing interfaces stay legible |
| **6. Kinematic Motion-Sequence Explode** | Retractable pen cam, hinge damper, bayonet lid | Combines linear extraction with subtle rotational offset / motion indicators showing twist-to-lock or flip arcs |

---

## 2. Seven Golden Laws of 3D Exploded-View Layout

1. **Physical Disassembly Precedence (Never Pass Through Walls)**: Pull parts strictly in real disassembly order — outer caps/cones exit before inner clutches/springs; fasteners exit before brackets; O-rings sit directly beside their machined gland grooves.
2. **Centerline-First Coaxial Fidelity**: Cylindrical and symmetrical parts (barrels, grips, springs, collets, O-rings, liners, lids) MUST stay locked to their shared physical axis with zero lateral drift.
3. **Hierarchical Sub-Assembly Grouping (`2.0×` Rhythm Law)**: Never space every part equally like beads on a string! Group parts into functional sub-assemblies (`tip_nose`, `clutch_core`, `grip_and_barrel`, `reservoir_and_knock`):
   - **Intra-group gap**: `18–35%` of local part span (tight, visually bonded).
   - **Inter-group gap**: **`1.8× – 2.5×`** intra-group gap (clear breathing space separating functional modules!).
4. **Micro-Part Clustering ("Fastener Kits")**: Tiny components (O-rings, detent balls, springs, washers, grommets, hinge pins, screws) get lost if exploded far away. Keep them hovering at `0.5×–0.7×` gap immediately next to their mating seat.
5. **Guaranteed Zero-Overlap AABB Spacing (`exploded_view_engine.py`)**: Always compute offsets from each part's real 3D bounding-box span along the explosion vector + `min_gap`, rather than hardcoding fragile magic numbers — guaranteeing zero 3D intersection AND zero visual clutter.
6. **ISO-Style Thin 3D Dashed Alignment Trace Lines**: Draw crisp, thin dashed centerlines (`Ø ~0.25–0.45%` of primary product width, matte neutral slate/silver) connecting coaxial and radially-extracted parts directly back to their mating axis/holes. Never create crossing "spaghetti" lines.
7. **Telephoto Compression & Automatic Full-Scene Framing**: Use **`80–120 mm` telephoto** (or orthographic) so distant parts don't shrink awkwardly, and auto-fit camera distance from the full exploded world AABB with **`12–16%` breathing margin** on all 4 edges — **zero cropped parts**!

---

## 3. Using the Bundled `scripts/3d_scripts/exploded_view_engine.py`

Every product builder (electronic or mechanical) can delegate explosion math, optional dashed 3D trace lines, shadow suppression, and zero-crop camera framing directly to `exploded_view_engine.py`:
- **Pure-Python Math Verification**: `compute_collision_free_offsets(parts_spec, intra_gap_mm, inter_group_multiplier)` returns deterministic displacement vectors per part and guarantees `overlap_count == 0` along every axis.
- **Blender Scene Execution**:
  - `apply_exploded_offsets(offsets_map, obj_map)` displaces existing Blender objects/parents non-destructively (storing original coordinates for instant reset back to assembled state!).
  - `set_exploded_shadow_casting(objects, cast_shadows=False)` suppresses messy cast shadows from floating upper shells onto lower PCBs and internals while keeping ONE soft grounded floor shadow under the lowest base plinth.
  - `build_dashed_trace_lines(segments, col, mat, radius_mm, dash_mm, gap_mm)` creates crisp physical 3D dashed alignment centerlines when technical CAD callout lines are desired.
  - `compute_camera_fit_for_objects(objects, view_dir, lens_mm=105.0, margin=0.14)` computes exact projected bounding extents in camera space so the entire exploded assembly sits centered with museum-grade breathing room.

---

## 4. Portfolio-Grade Exploded-View Presentation Standards (10-Case Visual Benchmark)

1. **Implicit Coaxial Alignment First**: In 9/10 award-winning commercial exploded views, **omitting floating dashed lines entirely** yields a far cleaner, gallery-grade presentation—let coaxial screws, O-rings, flanges, and boss rings imply the assembly axis naturally (keep dashed hairlines optional for technical drafting manuals).
2. **2D Projected Clearance (Not Just 3D AABB)**: Wide horizontal discs/shells (kettles, diffusers, speakers) that are non-overlapping in 3D Z can still visually collide at a shallow camera angle! Pair **`20–24°` 3/4 camera pitch** (`22–38°` yaw, `85–135 mm` telephoto, `75–85%` frame fill) with generous **major-zone air gaps (`24–38 mm`)**, while keeping tight coupled sub-layers (`O-ring + PCB + standoffs + M2.5 screws`) clustered at `25–35%` of the major gap.
3. **Upper-Part Shadow Suppression + Rim Lighting**: Set `obj.visible_shadow = False` on elevated floating shells so upper housings never cast distracting grey blotches onto lower PCBs or gaskets; keep only ONE gentle grounded contact shadow beneath the bottom plinth. Light with a **tall vertical side-key softbox + narrow high-output back-rim edge strip + invisible negative-fill flags**.
4. **Authentic DFM Micro-Detail & Adjacent-Layer CMF Contrast**: Always include real `1.5–2.2 mm` wall thickness, `0.3–0.6 mm` bevels, internal screw bosses, knurled brass heat-set inserts, coaxial M2.5/M3 fasteners, silicone O-rings, and populated 3D PCBs. Never stack identical white-on-white shells—insert a **cool mid-gray (`#8E9296`) or matte charcoal (`#2C2E30`) structural carrier frame** between light shells so every stratum separates crisply.

---

## 5. The 3 Master Commercial Exploded-View Visual Styles (`v4.0.0`)

Every complex exploded view MUST pick one of these 3 signature studio presets via `exploded_view_engine.setup_master_exploded_stage(scene, style=...)`, paired with `compression_mode="tight_editorial"` and **`show_trace_lines=False`** (zero cluttered floating dashed spaghetti!).

| Style ID | Visual Inspiration & Backdrop | Lighting & Shadow Setup | Best Product Categories |
|---|---|---|---|
| **`warm_editorial_gradient`** | Maxi-Cosi editorial breakdown — diagonal smooth gradient backdrop from **warm taupe-gray `#9E9388` (upper-left)** to **pearl alabaster `#EFECE9` (bottom-right)** | Sculptural left key softbox + soft cool right fill + razor top-rear rim strip; NO harsh floor clutter | Vertical + symmetric flanking clamshell (`±X`) products: child car seats, cordless power drills, espresso machines, blenders, gaming chairs, robot vacuums, power stations |
| **`surgical_pure_white`** | Sony Cyber-shot teardown — **pure `#FFFFFF` (`254–255`) camera-ray background** via Cycles `Light Path -> Is Camera Ray` (`Strength = 18.0` to beat AgX highlight compression) | High-contrast studio HDRI + shaped softboxes for crisp specular glints on stamped steel, AR glass & amber Kapton FPCs; floating clean zero-shadow background | Tight diagonal coaxial cascades: compact/mirrorless cameras, lenses, smartphones, laptops, smartwatches, mechanical watches, ANC headphones, controllers, PCBs |
| **`white_ghost_radial`** | Automotive coupe cutaway — **pure `#FFFFFF` camera-ray background** + Cycles **`is_shadow_catcher = True`** subtle matte floor plane casting crisp contact shadows | Transparent Fresnel **ghost outer shell** (`make_ghost_shell_material`) framing a hyper-dense dark mechanical core + 4-corner radial wheel/brake/sub-module splits | Vehicles, EVs, e-scooters, folding drones, bicycles, inline skates, roller luggage, large multi-axis enclosures |

### Tight Domino-Nesting Compression & Complexity Red Lines
- **Mandatory Depth Gate**: Hero exploded views MUST achieve **`>= 6` distinct disassembly strata**, **`>= 45` individual parts**, and **`0` visible bare boxes**.
- **Signature Realism Primitives** (`scripts/3d_scripts/complex_exploded_kit.py`):
  1. **Ribbed Injection Clamshells** (`add_ribbed_injection_shell`): `0.55×t` cross-lattice + diagonal X-ribs + gusseted screw bosses + parting lips — NEVER hollow empty shoeboxes.
  2. **Stamped Metal Midframes** (`add_stamped_sheetmetal_midframe`): Thin `0.6–1.0 mm` punched stainless steel with cutout windows, bent 90° flanges, stiffening beads & threaded standoffs.
  3. **Sweeping Amber Kapton FPC Ribbons** (`add_kapton_fpc_ribbon`): Translucent polyimide orange-gold flexible ribbons connecting displays, sensors, PCBs & rear plates.
  4. **Telescoping Optical Barrels & 5-Layer LCD Stacks** (`add_telescoping_optical_barrel`, `add_multi_layer_lcd_display_stack`): Engraved bezels, notched stamped retainer clip rings, champagne cam barrels, helicoid grooves, AR meniscus lenses & stepped diffuser/prism sheets.
  5. **Ghost Shell & Radial Wheel/Brake Assemblies** (`make_ghost_shell_material`, `add_radial_wheel_brake_assembly`): Clearcoat Fresnel shell framing dense cores with 4-corner radial explosions.
- **Domino-Nesting Compression**: Set `compression_mode="tight_editorial"` (`intra_gap_mm * 0.58`, `inter_group_multiplier <= 1.55`) with **`20–32°` 3/4 pitch, `85–115 mm` telephoto**, filling **`75–88%`** of frame cleanly with zero cropped edges.

---

## 6. `v5.1.0` Mandatory Assemble-First (`t = 0 → t = 1`) Containment & Pivot-Explosion Pipeline

**NEVER construct exploded-view parts directly at hardcoded floating coordinates.** Direct-exploded authoring creates physically impossible products (e.g., an 18V `76×108 mm` battery pack mating against a `43×76 mm` handle boot, or a `50×68 mm` MOSFET cradle inside a `34×44 mm` grip).

### Required 5-Step Execution Contract
1. **Build Intact Product at `t = 0`**: Place every outer shell, internal board, motor, lens barrel, battery cell, radiator, wheel, brake, and fastener at its exact closed `t = 0` engineering coordinates inside named `subassembly_groups`.
2. **Run Automated `t = 0` Containment Gate (`exploded_view_engine.py`)**:
   - `extract_blender_subassembly_aabbs_mm(groups)` collects real evaluated world-space AABBs in `mm`.
   - `verify_assembled_t0_containment(enclosure_zones, parts_aabb, disallowed_overlaps, tolerance_mm=0.5)` verifies strict 3-axis cavity containment (`enclosure_overflow`), mating footprint parity (`mating_footprint_mismatch`, e.g. flared battery shoe `76×108 mm` vs slide-on pack `76×108 mm`), and pairwise interference (`internal_collision`).
   - Raise `RuntimeError` immediately if `not containment["ok"]` — never hide collisions or rescale meshes during explosion.
3. **Render Assembled Proof (`*_assembled_t0.png`)**: Call `create_subassembly_pivots(groups, col)` and `set_explosion_factor(..., t=0.0)`. Visually verify closed parting lines, zero pierce-throughs, concentric wheel/lens bores, and proper enclosure coverage.
4. **Programmatically Explode (`t = 0 → t = 1`)**: Shift ONLY `Empty` pivot locations via `set_explosion_factor(..., explosion_vectors_mm, t=1.0)`. Re-fit studio lighting and camera bounds cleanly to `t = 1` and render `*_exploded.png`.
5. **Reassembly Proof**: Because every `t = 1` mesh is mathematically identical to `t = 0` shifted by a pure translation vector, every exploded part reassembles cleanly back into the verified physical product.

### Geometry Reliability Patterns (`v5.1.0`)
- **Flared Battery Shoes**: Use flat-topped superellipse cross-sections at the base of pistol grips so clamshell skirts match rectangular `76×108 mm` slide-on battery docks all the way to the 4 corners, and build lower battery cases as full-height hollow cups enclosing all cells at `t = 0`.
- **Zero-Boolean Radial Camera Faceplates**: Bridge a 64-vertex circular lens bore directly to a 64-vertex ray-cast outer outline with clean quads (zero n-gon boolean wipeouts) and attach ALL generated dial sub-objects (`Mode_Dial_*`) to the owning shell pivot.
- **Manifold-Closed Automotive Ghost Shells**: Cap bottom floors and front/rear ends before running `EXACT` wheel-arch and window booleans, then delete temporary floor faces AND interior wheel-well tub / window-recess side caps afterward so tires never suffer grey translucent veils.
- **Correct Disassembly Order**: Explode outer fascias **farther** than internal heat exchangers (e.g., `front_bumper: -760 mm` ahead of `headlamps: -480 mm` ahead of `radiator_module: -320 mm`) so zero pipes clip bumpers.
