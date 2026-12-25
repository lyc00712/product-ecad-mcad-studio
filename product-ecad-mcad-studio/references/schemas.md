# Schemas, Coordinate Transforms & Provenance Rules

Machine-readable JSON Schemas live in `assets/part.schema.json` and `assets/netlist.schema.json`. Use `scripts/normalize_part.py` and `scripts/circuit_bridge.py` to enforce them deterministically.

## 1. Unified Part Schema (`assets/part.schema.json`)

Every component persisted to the local KB (`scripts/kb_store.py`) or passed into 3D layout (`scripts/stackup_check.py`) must conform to `assets/part.schema.json`.

### Key Required Fields
- `part_id`: Lowercase slug (`^[a-z0-9][a-z0-9._-]{1,127}$`), e.g. `usb_c_16p`, `ihw20n135r5_to247`.
- `mpn`: Manufacturer part number (`IHW20N135R5`, `GBU2510`, `TYPE-C-31-M-12`).
- `part_domain`: Strictly one of `"electronic"`, `"electromechanical"`, `"mechanical"`. Prevents mechanical libraries (OpenPartsLibrary) from mixing into PCB BOMs.
- `bbox_local_mm`: `{ "x": >0, "y": >0, "z": >0, "origin": "bottom_center" | "centroid" | "pin1" | "mounting_plane" }`. ALWAYS stored in **millimeters**.
- `model_3d`:
  - `proxy_3d` (`bool`): `false` ONLY when backed by a verified vendor/PartReel STEP or GLB file (`step_url`, `glb_url`, or `local_path` non-empty). `true` whenever a package-dimension proxy solid is generated instead.
  - `unit`: `"mm"` (default) or `"m"`.
  - `attribution`: Mandatory `"PartReel (CC-BY-4.0)"` for any PartReel asset.
- `provenance`:
  - `source_type`: `partreel` | `ecadlib` | `datasheet` | `circuit_agent` | `kicad_official` | `manual_verified` | `unverified`
  - `source_urls`: List of verifiable upstream URLs.
  - `datasheet_page`: Exact page/section string (e.g. `"p.14"`) when citing a manufacturer datasheet.
  - `independent_source_count`: Count of independent corroborating sources.
- `confidence`: `verified` | `high` | `medium` | `unverified` | `hold_for_review`.

### Provenance & Anti-Hallucination Gate (`normalize_part.py`)
`scripts/normalize_part.py` automatically enforces these evidence rules:
1. **Verified Registry Source** (`partreel`, `kicad_official`, `ecadlib`, `circuit_agent` with non-empty `source_urls`): allowed `verified` or `high`.
2. **Datasheet / Web Fallback**: requires **EITHER** `independent_source_count >= 2` (two distinct independent URLs/domains) **OR** a valid manufacturer `datasheet_url` paired with an explicit `datasheet_page` citation.
3. **Insufficient Provenance**: If neither rule is met, `normalize_part.py` automatically downgrades `confidence` to `"unverified"` (and refuses `--strict` validation with non-zero exit code). The agent MUST pause and ask the user for confirmation instead of fabricating numbers.
4. **Missing 3D URL**: If both `step_url`, `glb_url`, and `local_path` are empty/null, `normalize_part.py` forces `model_3d.proxy_3d = true`.

## 2. Deterministic Netlist Schema (`assets/netlist.schema.json`)

Validated by `scripts/circuit_bridge.py --validate <netlist.json>`:
- **Unique Reference Designators**: Every `component.ref` (`^[A-Z]+[0-9]+$`) must be unique.
- **Endpoint Existence**: Every `{ref, pin}` referenced inside `nets[*].nodes` must exist in `components[*]` and in that component's `pins[*]` list.
- **Ground Continuity**: At least one net must declare `is_ground: true` (or `net_class == "GND"`) and connect to >= 2 valid component ground pins, and no `gnd`-typed component pin may be left floating unless explicitly marked `nc`.
- **CircuitAgent Gap Transparency**: `source.unmatched` and `source.not_requested` must remain separate arrays; any non-empty `unmatched` item triggers a mandatory user warning.

## 3. Unit Conversion Table

| Source Unit | Convert to Canonical `mm` | Export to Blender `bpy` / SOLIDWORKS / CodeToCAD (`m`) | Export to Fusion 360 / Maya (`cm`) |
|---|---|---|---|
| `mm` | `× 1.0` | `× 0.001` | `× 0.1` |
| `cm` | `× 10.0` | `× 0.01` | `× 1.0` |
| `m` | `× 1000.0` | `× 1.0` | `× 100.0` |
| `mil` (0.001 in) | `× 0.0254` | `× 0.0000254` | `× 0.00254` |
| `in` (inch) | `× 25.4` | `× 0.0254` | `× 2.54` |

`normalize_part.py` supports numeric values with `--input-unit` as well as explicit string dimensions (`"15.9mm"`, `"0.0159m"`, `"625mil"`, `"0.626in"`).

## 4. Coordinate Frame Mapping (KiCad 2D -> 3D Z-Up)

Given a PCB centered at `(pcb_cx, pcb_cy, pcb_cz)` in 3D world space (mm) with thickness `T` (e.g. `1.6 mm`), and a KiCad component at board-local `(x_k, y_k)` (mm, relative to board center, KiCad Y-down) with KiCad rotation `theta_k` (deg) and `side` in `{"top", "bottom"}`:

```text
x_3d = pcb_cx + x_k
y_3d = pcb_cy - y_k          # Mandatory Y-axis flip!

If side == "top":
    z_mount_3d = pcb_cz + T / 2
    z_min = z_mount_3d
    z_max = z_mount_3d + bbox_z
    rot_x_deg = 0
    rot_z_deg = theta_k

If side == "bottom":
    z_mount_3d = pcb_cz - T / 2
    z_max = z_mount_3d
    z_min = z_mount_3d - bbox_z
    rot_x_deg = 180
    rot_z_deg = -theta_k
```

For **Y-up** DCC tools (Maya): apply an additional `+90°` X-axis remap `(x_yup, y_yup, z_yup) = (x_3d, z_3d, -y_3d)`.
