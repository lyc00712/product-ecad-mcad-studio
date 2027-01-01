# Master Complex Exploded Views (`v4.0`)

**Trigger**: Any product exploded view (`爆炸图`/`拆解图`). Never emit sparse flat boxes.

## Complexity Gate (`exploded_blueprint.py audit`)
- **`>=6` strata**, **`>=42` parts**, **`0` bare boxes**, **`show_trace_lines=False`**.
- Craft (`complex_exploded_kit.py`):
  1. Ribbed shells: `0.55×t` lattice + X-ribs + bosses (`add_ribbed_injection_shell`).
  2. Stamped midframe: `0.6–1 mm` cutouts, flanges & standoffs.
  3. Amber Kapton FPC ribbons (`add_kapton_fpc_ribbon`).
  4. Core: 4-map PCB / optical barrel / planetary gears / 5-layer LCD.

## 3 AgX Master Styles (`setup_master_exploded_stage`)
- **`surgical_pure_white`**: Camera-ray white (`Strength=18`), HDRI, 38° diagonal (cameras/phones/watches).
- **`warm_editorial_gradient`**: Taupe `#9E9388`→pearl `#EFECE9`, vertical+`±X` ribs (seats/drills).
- **`white_ghost_radial`**: White+`is_shadow_catcher`+Fresnel ghost shell+4-corner radials (EVs/drones).

## Framing
- `tight_editorial`, `84–92 mm` lens, `75–88%` fill, zero crop.
