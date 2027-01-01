# Industrial-Grade OEM Disassembly Standards (`v5.0.0`)

Elevates exploded-view product assemblies from "clean CG mockups" to **OEM industrial-grade mechanical teardowns** via **7 mandatory realism layers** implemented in `scripts/3d_scripts/industrial_cad_kit.py`.

---

## 1. The 7 Mandatory Industrial-Grade Realism Layers

1. **Rolling Bearings & Precision Kinematics** (`add_deep_groove_ball_bearing`): Replace plain axle cylinders with machined inner/outer races, chrome steel balls (`8–10`), and stamped brass retainer cages (`608ZZ` style); add clutch cam detent balls and laminated silicon-steel stator plates (`0.9 mm` pitch gaps visible).
2. **True 3D Deep-Drawn U-Channel Sheet Metal** (`add_deep_drawn_sheet_metal_cage`): Never ship flat 2D plates as structural midframes. Keep sheet-metal gauge authentic (`0.48–0.55 mm` for compact consumer electronics), add continuous bent perimeter U-channel flange walls (`2.0–2.4 mm`), embossed circular stiffening dimple rings, and post-boolean folded 90° tabs with disjoint cutter validation.
3. **Coaxial Fastener Arrays** (`add_coaxial_fastener_array`): Place Torx/Phillips micro-screws (head + recessed drive cavity + threaded shank + optional split washer) coaxially along the exact boss axes connecting housing halves, midframes, PCBs, and battery boots.
4. **Swept Multi-Strand Wire Harnesses & Flex SMDs** (`add_swept_wire_harness`): Replace straight copper stick connections with curved colored Catmull-Rom insulated wire bundles, black heat-shrink boots, and white molded JST/Molex plugs. Solder tiny SMD passives directly onto curved amber Kapton FPC ribbons.
5. **Domain-Authentic Optical & Powertrain Sub-Assemblies**:
   - *Optics*: Add 7-blade overlapping matte-black iris/shutter ring (`add_iris_aperture_ring`), helical cam-track ribs, and iridescent CMOS silicon image sensor on LCC ceramic carrier with 24 gold wire-bond pads (`add_cmos_sensor_module`).
   - *Automotive*: Add curved U-wrap aerodynamic front bumper fascia + twin LED projector headlamps w/ luminous DRL blades, aluminum steering rack w/ corrugated boots & tie rods, radiator end-tanks w/ swept coolant hoses, multi-tier OEM cockpit dashboard/binnacle/touchscreen/HVAC vents/3-spoke wheel/shifter console (`add_automotive_oem_cockpit`), and dual-disc 20-vane cross-drilled ventilated Brembo brakes (`add_ventilated_brake_assembly`).
6. **Crisp Industrial Exteriors & Molded Cell Holders**:
   - *Power Tools* (`add_industrial_drill_shell`): Unified continuous clamshell (`Solidify + Subsurf L2`) with integrated shoulder crease, 7 flush low-profile tactile TPE grip bands, 5 recessed screw-head rings, flush barrel louver slits, curved trigger-guard arch, and compact flush boot belt clip.
   - *Energy Packs* (`add_molded_5cell_battery_cradle`): Real molded cylindrical cell-holder frame linking 5 slate-teal 18650 cells with nickel button caps, end crimp rings, H-shaped spot-welded nickel collector busbars, and flat thin amber Kapton top insulator.
7. **Grounded KeyShot Pin-Lighting & Luminous Ghost Shells** (`photoreal_lookdev_kit.py`): Pair `Backfacing`-culled silver-graphite Fresnel ghost shells with `Is Diffuse Ray` world ambient isolation (`0.08` diffuse / `1.15` glossy) and directional `SUN` (`energy=6.5, angle=8°`) so wheels, rims, bumpers, and chassis cast crisp studio contact shadows onto pure `#FFFFFF`.

---

## 2. Reusable Builders (`scripts/3d_scripts/industrial_cad_kit.py`)

All builders import `bpy`/`bmesh` lazily and pass `python industrial_cad_kit.py --self-test` under standard Python 3.9+ stdlib:
- `add_deep_groove_ball_bearing`
- `add_iris_aperture_ring`
- `add_cmos_sensor_module`
- `add_deep_drawn_sheet_metal_cage`
- `add_coaxial_fastener_array`
- `add_swept_wire_harness`
- `add_industrial_drill_shell`
- `add_molded_5cell_battery_cradle`
- `add_automotive_front_bumper_headlamps_and_steering`
- `add_automotive_oem_cockpit`
- `add_ventilated_brake_assembly`

---

## 3. Placement & Visual QA Guardrails

- **Zero Protruding Fastener/Grip Spikes**: Always measure radial/lateral offsets against the inner loft station bulge so TPE grip bands, screw wells, louver slits, and belt clips sit **flush inside** shell curvature.
- **Keep Sheet-Metal Gauge Thin**: Deep-drawn consumer-electronics chassis cages should stay `0.48–0.60 mm` thick with `2.0–2.6 mm` flange depth so they read as stamped steel rather than CNC billet slabs.
- **Seat Headlamps & Bumpers Outside Ghost Shells**: High-contrast opaque parts (LED projector headlamps, DRL blades, side mirrors) must clear transparent Fresnel edges cleanly without double-wall dimming.

---

## 4. `v5.1.0` Mandatory Assemble-First (`t = 0 → t = 1`) Physical Fit Gate

Every industrial-grade exploded view MUST pass the pure-Python `verify_assembled_t0_containment(...)` gate in `scripts/3d_scripts/exploded_view_engine.py` **before** any pivot is displaced to `t = 1`:
- **Zero Direct-Exploded Authoring**: Always assemble closed clamshells (`0.4 mm` parting seam, `Subsurf(PRESERVE_CORNERS)` before `Solidify`), retracted optics, enclosed 5-cell battery cups, EV dual-motor/inverter bays, seated roofs, and arch-centered wheels at `t = 0`.
- **Two-Render Proof Contract**: Ship paired `*_assembled_t0.png` + `*_exploded.png` renders produced from the **exact same meshes** via `create_subassembly_pivots` + `set_explosion_factor(t=0.0 -> 1.0)`.
- **Mating Footprint Rule**: Slide-on accessories (e.g., 18V battery packs) must match their flared housing shoe footprint `1:1` (`<= 3–5 mm` tolerance along mating axes) and internal assemblies (motor, trigger switch, MOSFET heatsink, BMS, cells) must maintain positive wall clearance inside declared cavities (`0` overflow, `0` illegal overlap).
- **Automated Regression Test**: Run `python scripts/3d_scripts/exploded_view_engine.py --self-test` to verify the gate rejects oversized batteries/cradles (`enclosure_overflow` + `mating_footprint_mismatch`) and accepts properly proportioned flared-shoe designs (`0 errors`).
