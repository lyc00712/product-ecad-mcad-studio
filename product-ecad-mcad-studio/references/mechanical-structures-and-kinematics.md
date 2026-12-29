# Non-Electronic Mechanical Structures & Everyday Kinematics Guide (`v3.0.0`)

Many iconic industrial products contain **zero electronics** yet rely on intricate **push-pull, rotary-to-linear, ratchet, friction-clutch, sealing, valving, detent, and multi-bar linkage kinematics**. Never model a mechanical product as a hollow decorative shell—always decompose its real physical subassemblies so it can pass **longitudinal cutaway** and **exploded-view** engineering inspection.

---

## 1. Ten Core Non-Electronic Mechanical Archetypes (`assets/mechanical_mechanisms_kb.json`)

### A. Drafting Mechanical Pencil (Split-Collet Linear Indexing — rOtring 600 / Metal Drafting Class)
- **Motion Chain**: Rear axial knock push -> inner reservoir tube advances -> **3-jaw split brass collet** exits **clamping chuck ring** -> jaws spring radially open -> graphite lead advances `0.5–0.7 mm` -> release -> **helical compression return spring** pulls collet back into chuck ring -> jaws clamp lead tightly while **silicone lead-retainer grommet** inside the nose cone prevents lead from retracting back during the return stroke!
- **Mandatory 16–18 Parts** (front to rear):
  1. Fixed Ø `0.70–0.80 mm` stainless drafting lead sleeve (`4.0 mm` ruler clearance).
  2. Stepped conical nose cone with internal male/female M6.5×0.5 threads.
  3. **Silicone anti-retract grommet** seated inside cone neck (`0.05 mm` friction grip on Ø `0.5 mm` lead).
  4. **3-jaw split brass collet clutch** (machined brass cylinder with 3×120° axial expansion slits & external conical wedge head).
  5. **Brass clamping chuck ring** (floating collar surrounding the collet taper).
  6. **Helical compression return spring** (8–11 coils, wire Ø `0.32–0.40 mm`, stainless spring steel).
  7. Threaded brass front coupler uniting nose cone, knurled grip & hexagonal barrel.
  8. Lower knurled trim ring + **DIN 82 diamond-knurled cylindrical metal grip** (`0.65 mm` cross-hatched pyramids).
  9. **Hexagonal bead-blasted aluminum barrel** (`8.4 mm` across-flats, anti-roll drafting geometry).
  10. **Stamped spring-steel pocket clip** with 3 punched lightening/visual holes & collar ring.
  11. Inner plastic/brass **lead reservoir tube** + spare `0.5 mm` graphite leads.
  12. Rotary **lead hardness indicator collar** (`2H / H / HB / B / 2B`) + rear **rubber eraser in crimped aluminum ferrule** + **wire cleaning pin** + brushed **rear push cap**.

### B. Vacuum Insulated Flip-Top Water Bottle (Thermal Isolation + Spring Latch + Multi-Seal)
- **Motion Chain**: Multi-start helical lid thread compresses **neck silicone O-ring** (`15–25%` squeeze) -> **sliding/pivoting safety lock bail** blocks accidental trigger depression -> pressing **rocking trigger button** against its **return spring** releases the cap hook -> **hinge-mounted torsion spring** pops the **flip-top dome cap** open `>105°` -> **primary silicone spout plug** & **secondary air-vent pressure-equalizer gasket** unseal cleanly without vacuum lock.
- **Mandatory 16 Parts**: Anti-slip silicone base pad, laser-welded bottom vacuum seal cap, barium/zirconium **vacuum getter disc**, reflective **copper radiation foil wrap** around the **316 inner liner**, evacuated `2.0–2.8 mm` **vacuum gap**, **304 outer stainless shell**, threaded neck collar, **neck O-ring**, threaded matte PP lid chassis, secondary air-vent valve, rocking push-button latch + helical return spring, stainless safety lock bail, stainless hinge pin + **wound torsion spring**, primary silicone spout plug, and flip-top dome cap.

### C. Click Ballpoint Pen (Bistable Dual-Cam Rotary Ratchet)
- **Mechanism**: Linear push forces angled `45°` saw-teeth on a **slotted rotary cam** against fixed **internal barrel guide ribs**; on release, the tip return spring seats the cam alternately into a **deep stop (extended)** or **shallow stop (retracted)** groove.

### D. Twist-Up Lipstick / Glue Stick (Nested Helical Spiral Cam Inverter)
- **Mechanism**: **3 concentric nested tubes** convert rotation to straight lift: (1) inner **cosmetic cup** with twin radial **guide lugs**, (2) stationary **inner guide sleeve** with straight vertical keyway slots blocking rotation, (3) rotating **outer helical cam sleeve** with spiral grooves driven by the base shell.

### E. Lotion Dispenser Pump & Trigger Sprayer (Dual Check-Valve Piston Pump)
- **Mechanism**: Downstroke closes **lower glass/steel ball check valve** (blocking backflow down the dip tube) and pushes viscous fluid past **upper sliding piston seal** out the nozzle; spring upstroke pulls upper seal shut and sucks lower ball off its `45°` seat to refill the cylinder.

### F. Manual Conical-Burr Coffee Grinder (Eccentric Burrs + Ball-Detent Micrometric Dial)
- **Mechanism**: Hand crank drives a **central hex shaft** stabilized by **dual 688 deep-groove ball bearings**; rotating **inner conical steel burr** shears beans against stationary **outer ring burr**; a **notched click dial** with a **spring-loaded steel detent ball** shifts the shaft axially in `~0.025 mm/click` precision increments.

### G. Compound Lever & Slider-Lock Hand Tools (Nail Clipper & Utility Knife)
- **Nail Clipper**: Twin joined **spring-steel jaws** + **slotted pivot post** + **180°-flip eccentric cam-heel lever** (class-3 compound force multiplier).
- **Retractable Utility Knife**: Split handle scales + **notched trapezoidal blade** + thumb slider carrying a **leaf-spring locking dog** that drops into spine notches on release.

### H. Camera Lens Helicoid & Iris Diaphragm
- **Mechanism**: Nested **multi-start (4–6 start) helicoid tubes** translate focus-ring twist into non-rotating axial lens travel; **5–9 overlapping curved iris blades** each ride on one fixed pivot pin and one slotted actuation pin to open/close the circular aperture symmetrically.

### I. Pressure Cooker Bayonet Lid & Fail-Safe Relief Valves
- **Mechanism**: Interlocking pot-rim and lid **bayonet lugs** engage in a `30°–60°` quarter-turn, clamping a heavy radial **silicone gasket**; steam lifts a **float interlock pin** (mechanically locking handles under pressure) while a calibrated **weighted/spring jiggler valve** regulates pressure and a **fusible plug** guards against over-pressure.

### J. Soft-Close Hydraulic Hinge & Folding Umbrella Truss Linkage
- **Cabinet Hinge**: `35 mm` recessed cup + **4-bar articulated link arms** + integrated **linear hydraulic oil damper cylinder** decelerating the last `15°` of closure.
- **Folding Umbrella**: Central shaft + **sliding runner collar** + spring catch + radial **diagonal stretcher struts** hinged to U-channel **canopy ribs**.

---

## 2. Mechanical Geometry Authoring Rules (Blender `bmesh` Craft Standards)

1. **True 3D Helical Springs (Compression & Torsion)**: NEVER fake a spring with stacked torus rings! Sweep a true circular cross-section along a continuous 3D helix `(R·cos(θ), R·sin(θ), z_pitch·θ/(2π))` with flattened ground end coils (compression) or tangential radial legs (torsion).
2. **True 3D Diamond Knurling (DIN 82)**: Generate real raised diamond pyramids on cylindrical grips (`(u + v)` and `(u - v)` intersecting `45°` helical ridges with flat diamond peaks) — never rely solely on flat bump maps for close-up knurled metal grips!
3. **True 3D External/Internal Threads**: Model real stepped helical thread ridges (triangular ISO metric `60°` or rounded bottle ACME/buttress profile) on exposed neck/coupler interfaces so cutaways and exploded views immediately read as screw-fastened joints.
4. **True Split Collets, Wall Thickness & Vacuum Gaps**: Always model real wall thickness (`0.5–2.2 mm`), visible 3-slot `120°` collet expansion kerfs, real recessed O-ring glands, and true separated inner/outer vacuum flask walls in half-section cutaways.
5. **Reflectance Stratification on Mechanical Parts**: Apply the `v2.1.0` 6-tier reflectance hierarchy — matte bead-blasted aluminum barrels (`T2`), bright diamond-cut/knurled stainless & machined brass collets/threads (`T3–T4`), coiled spring steel (`T3`), powdery matte PP/PBT housings (`T1`), and light-absorbing ultra-matte silicone gaskets & rubber erasers (`T0`).
