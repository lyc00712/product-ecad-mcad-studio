# Domain Knowledge Card: Countertop Induction Cooker (电磁炉)

Load this reference alongside `assets/domain_cards/induction_cooker.json` whenever designing, auditing, or modeling an induction cooker (电磁炉 / 电磁灶).

## 1. Operating Principle & Mandatory Physics Corrections

When a user supplies an informal component list or incorrect mental model, **correct the physics before modeling**:

| Common Misconception | Physical Reality & Mandatory Correction |
|---|---|
| "高磁通磁体" / 钕铁硼永磁铁放在线圈下面 | **WRONG.** Induction cooking does NOT use permanent magnets. It drives a **20–30 kHz alternating current** through a copper excitation coil to create an oscillating magnetic field that induces **eddy currents (涡流)** and hysteresis heat directly in ferromagnetic cookware. Beneath the coil sit **6–8 radial soft-magnetic Mn-Zn ferrite flux-concentrator bars (铁氧体导磁磁条)** that guide high-frequency AC flux upward toward the pot and shield the PCB below. NdFeB permanent magnets demagnetize at cooktop temperatures (80–150 °C) and introduce eddy-current losses instead of guiding AC flux. |
| 普通塑料（ABS/PLA）做线盘支架 | **WRONG.** Heat conducts back through the 4 mm ceramic glass plate; the coil tray routinely sees 120–160 °C. Specify **high-temperature glass-filled PBT (PBT-GF30) or phenolic/Bakelite (电木)** rated UL94 V-0 with HDT > 180 °C. |
| "电热丝发热" / 电阻丝加热盘 | **WRONG.** Use a multi-strand insulated **Litz copper wire excitation coil (多股利兹线励磁线圈)** (~85–105 µH, OD ~180 mm, ID ~54 mm) to minimize high-frequency skin and proximity losses. |
| 金属底壳直接装在线盘下方 | **WRONG.** Stray AC magnetic flux induces eddy currents and overheating in conductive bottom shells. Use **flame-retardant PP/ABS non-metallic housing**, radial ferrite shielding bars, and ≥ 16–25 mm vertical separation between coil and main PCB. |

## 2. Standard Single-Zone Mechanical Envelope (2100W Class)

Use these realistic industrial dimensions as defaults when the user asks for a "standard-size induction cooker" (标准大小家用单灶电磁炉):

- **Overall Footprint**: `280 mm (W, X) × 350 mm (D, Y) × 62 mm (H, Z)` (including ~6 mm anti-slip feet)
- **Top Panel**: Black microcrystalline ceramic glass (`280 × 350 × 4 mm`), flush-mounted into upper trim bezel with high-temp silicone perimeter seal.
- **Coil Assembly**: Centered in the rear/upper cooking zone (`Y ≈ +35 mm` toward rear), coil OD `180 mm`, ID `54 mm`, thickness `7 mm`, supported by a `192 mm` PBT/Bakelite tray with 8 radial Mn-Zn ferrite bars (`46 × 12 × 6 mm`) slotted into the underside and a spring-loaded **central pan-bottom NTC thermistor** touching the underside of the ceramic glass.
- **Main Power & Control PCB**: `190 × 135 × 1.6 mm` single/double-sided phenolic/FR-4 board seated on bottom housing standoffs (`Z_top ≈ 14 mm`), positioned clear of the cooling fan footprint while leaving direct airflow across the heatsink.
- **Cooling Fan**: `105 × 105 × 20 mm` 18V DC brushless axial fan mounted over bottom intake louvers, blowing directly through the extruded aluminum heatsink fins and exiting via rear/side exhaust slots.
- **Front UI Board**: `170 × 36 × 1.6 mm` capacitive-touch / tactile switch & 4-digit 7-segment LED daughterboard positioned at the front edge (`Y ≈ -138 mm`) beneath the front touch zone of the glass, connected to the main PCB via a 4–6 pin wire harness.

## 3. Complete Mandatory Subsystem Checklist

Even if a user only mentions "glass, coil, PCB, fan", a complete engineering-faithful induction cooker MUST account for all 9 subsystems:

1. **Microcrystalline Ceramic Glass Panel (微晶玻璃面板)** + perimeter silicone gasket.
2. **Excitation Coil & Magnetic Circuit (励磁线圈 + 铁氧体导磁磁条 + PBT/电木耐高温支架)** + **Central Pan-Bottom NTC Thermistor (锅底测温 NTC)**.
3. **AC Mains Input & EMI Filter**: Power cord with strain relief, 15A/250V fuse (`F1`), MOV surge varistor (`RV1`, 14D471K), **X2 safety film capacitor** (`C1`, 2 µF/275VAC), **Common-Mode EMI Choke** (`LF1`), and AC Current Transformer (`CT1`).
4. **Bridge Rectifier & DC-Link Filter**: 25A/1000V **Bridge Rectifier** (`BD1`, e.g., GBU2510 mounted on heatsink), high-current **DC Choke Inductor** (`L1`), and **5 µF / 400V DC MKP Filter Capacitor** (`C2`).
5. **Resonant Inverter & Gate Drive**: **0.27–0.33 µF / 1200V DC MKP Resonant Capacitor** (`C3`), **1200–1350V Power IGBT** (`Q1`, TO-247 mounted on heatsink with electrically insulating thermal pad), **18V Totem-Pole Gate Driver** (`Q2/Q3` or driver IC), and **IGBT Heatsink NTC** (`RT2`).
6. **Auxiliary SMPS Power Supply (辅助电源)**: Offline buck/flyback IC (e.g., VIPer12A / LNK306) + EE16 transformer/inductor + diodes + electrolytic caps generating **+18V** (fan + IGBT gate drive) and **+5V** (MCU + UI).
7. **Main Control MCU & Protection (主控 MCU 与检锅/过零保护)**: MCU (`U1`), quad comparator (`U2`, LM339) or integrated comparators for **pan detection (检锅脉冲计数)**, **AC zero-crossing synchronization (过零检测)**, surge/over-voltage & over-current lockout, plus **buzzer (`BZ1`)**.
8. **Thermal Management (散热系统)**: Extruded aluminum **fin heatsink** (carrying both `BD1` Bridge Rectifier and `Q1` IGBT, fins aligned parallel to airflow), **18V DC brushless cooling fan**, bottom intake grille, internal air baffle, rear/side exhaust louvers.
9. **User Interface & Harness (按键显示与线束)**: Front touch/key + 4-digit LED display daughterboard, heavy-duty M4 brass screw posts for Litz coil termination, 2-pin fan header, 2-pin pan-NTC header, 4–6 pin UI harness.

## 4. Induction-Cooker-Specific Spatial & Thermal Layout Rules

- **Airflow Axis**: Fan intake (bottom) -> fan outlet -> longitudinal heatsink fins (`BD1` + `Q1` attached on vertical wall) -> under-coil thermal sweep -> rear exhaust vents. Never place tall film capacitors directly blocking the heatsink fin inlet.
- **Thermal Isolation**: Place auxiliary **electrolytic capacitors ≥ 15 mm away** from the aluminum heatsink, IGBT, and bridge rectifier to prevent electrolyte dry-out.
- **High-Voltage Zoning**: Keep the 220V AC / 310V DC / 1100V peak IGBT collector resonant loop compact on one side of the main PCB, separated from the +5V MCU/UI low-voltage control region with IPC-2221 / IEC 60335 clearances (≥ 3.0 mm clearance, ≥ 6.4 mm creepage or isolation routing slots).
- **Magnetic Clearance**: Maintain ≥ 16–20 mm Z-clearance between the underside of the ferrite bars / coil tray and the main PCB top copper; keep MCU and analog sense traces out from directly under the highest-flux coil winding band where practical.
- **High-Voltage Safety Notice**: Mains-powered appliances (220–240V AC, > 1000V resonant collector spikes) are life-safety hardware. For Level C manufacturing deliveries, explicitly state that creepage, clearance, hi-pot insulation, and EMC compliance MUST undergo final sign-off by a certified electrical safety engineer (IEC 60335-2-9 / GB 4706.29).
