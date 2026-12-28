# Physical, Thermal, Electrical & Assembly Constraints (P4 Gate)

Run `python scripts/stackup_check.py` against the assembled component placement JSON during **P4** before generating final renders or CAD exports. Every check category below corresponds to either an automated geometric check or a mandatory design audit.

## 1. Geometric Interference & Collision (`interference`)

- **Hard Rule**: Zero 3D axis-aligned (or oriented) bounding-box penetration between distinct solid components (PCB parts, heatsink, fan, coil tray, enclosure ribs, glass panel).
- **Allowed Controlled Contacts**:
  - Heatsink mounting face <-> IGBT / Bridge Rectifier back face (via thermal interface pad, modeled as touching with tolerance `<= 0.5 mm`, zero solid overlap).
  - Coil tray standoff feet <-> Bottom housing mounting bosses.
  - Center pan-NTC silicone cap <-> Underside of ceramic glass panel (preload contact).
- **Minimum Inter-Part Air Gap**: Default `>= 1.5 mm` between neighboring non-mating PCB components (configurable via `--min-clearance`).

## 2. PCB Surface Seating Accuracy (`pcb_seating`)

- Every board-mounted component MUST sit flush on its assigned PCB surface (`top` or `bottom`) after KiCad-to-3D coordinate transformation:
  - `top` component: `|comp.z_min - pcb.z_max| <= 0.5 mm`
  - `bottom` component: `|comp.z_max - pcb.z_min| <= 0.5 mm`
- Components floating above the PCB (`gap > 0.5 mm`) or penetrating into the FR-4/phenolic board (`penetration > 0.1 mm`) fail the P4 check immediately.
- Chassis-mounted parts (`fan`, `coil_holder`, `ui_board`, `enclosure`) are tagged with `mount_surface: "chassis"` or `"panel"` so they are checked for enclosure clearance rather than main-PCB seating.

## 3. Thermal Contact, Keep-Out & Airflow (`thermal_airflow`)

- **Heatsink Contact**: Power semiconductors (`igbt`, `bridge_rectifier`, high-power regulators with `requires_heatsink: true`) MUST have a lateral distance `<= 1.0 mm` (thermal pad thickness) from the heatsink mounting face.
- **Heat-Sensitive Separation**: Electrolytic capacitors and temperature-sensitive sensors (`heat_sensitive: true`) MUST stay `>= 15.0 mm` away from high-dissipation heat sources and heatsink fins (configurable per domain card).
- **Unobstructed Airflow Channel**:
  - Cooling fan intake opening and exhaust louvers must remain unblocked by internal walls or solid floor surfaces.
  - Heatsink fins MUST align parallel to the dominant airflow vector from fan outlet to exhaust vents.
  - Minimum unobstructed duct height above heatsink / fan plane: `>= 12 mm` (or verified CFD/channel cross-section matching fan outlet area).

## 4. High-Voltage Clearance, Creepage & Keep-Out Zones (`hv_safety`, IPC-2221 Baseline)

Reference **IPC-2221B Table 6-1** (uncoated external conductors, sea level to 3050 m) and appliance reinforced-insulation guidelines (**IEC 60335**):

| Peak Working Voltage (`V_peak`) | IPC-2221 External Uncoated Min Clearance | Reinforced / Mains Appliance Baseline (Creepage / Clearance) |
|---|---|---|
| `0 – 30 V` (LV Logic / +5V / +18V) | `0.10 – 0.15 mm` | Standard signal spacing |
| `101 – 300 V` (220V RMS AC ≈ 311V peak) | `1.25 mm` | L-to-N functional: `>= 2.5–3.0 mm`; Reinforced HV-to-LV: `>= 6.4 mm` creepage / `>= 4.0 mm` clearance |
| `301 – 500 V` (Rectified DC bus + margin) | `2.50 mm` | `>= 4.0 mm` clearance / `>= 6.4–8.0 mm` creepage |
| `501 – 1200 V` (IGBT Collector resonant peak) | `2.50 mm + 0.005 mm/V` (~`6.0 mm` @ 1200V) | `>= 6.0–8.0 mm` HV keep-out + conformal coating or milled PCB slots |

- **Automated Check**: `stackup_check.py` checks horizontal separation between every component tagged `voltage_domain: "HV"` (e.g. `HV_AC`, `HV_DC`, `HV_SWITCH`) and every component tagged `voltage_domain: "LV"` (e.g. `LV_LOGIC`, `UI_TOUCH`), flagging violations below `hv_to_lv_keepout_mm` (default `6.0 mm`).
- **Disclaimer**: Automated geometric checks enforce layout baselines only and NEVER replace formal IEC 60335 / UL / GB safety certification by a licensed engineer.

## 5. Magnetic Circuit, Shielding & EMC (`magnetic_emc`)

- **Coil-to-PCB Vertical Separation**: Maintain `>= 16.0 mm` (preferred `18–25 mm`) between the underside of the excitation coil / ferrite assembly and the main PCB top surface.
- **Ferrite Shielding Coverage**: Radial Mn-Zn ferrite bars MUST sit beneath the copper winding band to return flux upward and reduce stray fields reaching the PCB.
- **Anti-Eddy Enclosure Rule**: Never place conductive metal plates or unslotted metallic bottom enclosures directly beneath the excitation coil. Fasteners near the coil should use non-magnetic stainless steel or stay outside the high-flux radius.
- **EMC Partitioning**: Place EMI X2 cap and common-mode choke immediately at the AC mains entry, keeping high-dI/dt IGBT resonant loops physically short and separated from MCU clock/ADC sense lines.

## 6. Assembly, Serviceability & Harness Routing (`assembly_harness`)

- **Connector Mating Clearance**: Reserve `>= 8–12 mm` withdrawal clearance in front of every wire-to-board plug (`J_FAN`, `J_NTC`, `J_UI`, AC terminals) so harnesses can be plugged/unplugged without colliding with tall capacitors or enclosure walls.
- **Wire Harness Bend Radius**: Maintain `R_bend >= 5 × cable_OD` (typically `>= 10 mm` for PVC-jacketed 22–26 AWG ribbon harnesses, `>= 20 mm` for mains 16 AWG AC cords).
- **Tool Access**: Ensure screw bosses for top bezel, coil tray, heatsink, and PCB have vertical screwdriver clearance from the assembly direction.

## 7. High-Density Integration, Thermal Coupling, Decoupling Proximity & DFT Access (`integration_gate`)

For compact or multi-board assemblies, read `references/integration-architecture.md` and pair `stackup_check.py` with `scripts/integration_audit.py`:

- **Thermal Coupling Cluster Warning (`thermal_coupling`)**: Placing two separate `heat_source: true` components closer than `5.0 mm` (without a shared heatsink/thermal spreader) elevates junction temperature $T_j$ via thermal coupling and erodes derating/WCCA margin. Spread heat sources or bridge them into a common midframe/vapor chamber/extruded heatsink.
- **Transient Decoupling Proximity (`decoupling_distance`)**: High-$di/dt$ decoupling MLCCs tagged `decouples_ref: "<IC>"` MUST sit within `<= 5.0 mm` XY of the target IC pins—or directly on the PCB `bottom` side (`rot_x = 180°`, `0 mm` XY gap) beneath the BGA/QFN via array—to minimize loop inductance.
- **DFT Probe-Column Front-Loading (`dft_access_blocked`)**: Components tagged `role: "test_point"` or `dft_required: true` MUST keep an unobstructed vertical access column on their mounted side (no overhanging capacitors, shields, or stacked daughterboards), and reserve hot-air rework clearance around BGA/SiP/PMIC packages.
- **Volumetric & Area Packing Tracking**: Inspect `integration_metrics` (`pcb_top_fill_ratio`, `pcb_bottom_fill_ratio`, `double_sided_smt`, `volumetric_packing_ratio`, and `pcb_power_density_w_per_cm2` when power is supplied) to confirm physical integration gains do not starve airflow, creepage, or rework access.
