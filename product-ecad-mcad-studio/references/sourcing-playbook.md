# Multi-Source 3D Model Sourcing Playbook & Agent Backfill Protocol

Use this playbook during **P2 (Component Sourcing)** to maximize real 3D CAD model hit rates before falling back to `fine_package_builder.py`—and NEVER fall back to bare single-material boxes.

## 1. Multi-Source Resolution Order (`scripts/model_sources/asset_resolver.py`)

Every query runs with a strict per-source timeout (`≤ 15 s`) and records each attempt into `resolution_trace`:

1. **`inbox_models/` (User-supplied GrabCAD / Vendor Files)**: Scan project-local `inbox_models/` first for user-downloaded `.step`/`.glb`/`.obj`/`.stl`/`.wrl` files matching MPN or package.
2. **`local_kicad.py` (Zero-Download Local Library)**: Check `KICAD9_3DMODEL_DIR`..`KICAD6_3DMODEL_DIR` and standard OS install paths (`C:\Program Files\KiCad\*\share\kicad\3dmodels\`, `/usr/share/kicad/3dmodels/`). Match by **package name** (e.g., `TO-220-3`, `C_0805`, `LQFP-32`), never by MPN guess.
3. **`partreel.py` (PartReel REST API / Optional MCP)**: Live search `https://partreel.com/api/v1/parts.json` + `/parts/{id}.json` (both `.step` and Blender-ready `.glb`, CC-BY-4.0).
4. **`kicad_gitlab.py` (KiCad Official GitLab Tree API)**: Query live `.3dshapes` folder tree (`GET https://gitlab.com/api/v4/projects/kicad%2Flibraries%2Fkicad-packages3D/repository/tree?path=<encoded>&per_page=100&ref=master`) to discover REAL filenames first—never guess paths—then single-file download from `/-/raw/master/<Lib>.3dshapes/<Model>.step`.
5. **`lcsc_easyeda.py` (LCSC via External `easyeda2kicad` CLI)**: Subprocess-only wrapper (`AGPL-3.0` compliant; zero source copied). Runs `easyeda2kicad --3d --lcsc_id=<C...> --output <cache>` when a real verified LCSC `C` code is supplied.
6. **`ultralibrarian.py` (Optional, requires `ULTRALIB_TOKEN`)**: Queries `GET https://api.ultralibrarian.com/api/v1/cip/keywordsearch?keyword=...&requires_3d=true`; also yields `datasheet_url` and `image_url` (usable as Track-A reference photo!).
7. **`traceparts.py` (Optional, requires `TRACEPARTS_TENANT_UID` + `TRACEPARTS_API_KEY`)**: API Gateway Bearer token -> `Product/cadRequest` -> polls `Product/cadFileUrl` on HTTP `204` every 3 s (max 20 polls) for STEP AP214.
8. **`sketchfab.py` (Non-Standard Assemblies: Fans, Heatsinks, Motors, Enclosures)**: Public search `GET https://api.sketchfab.com/v3/search?type=models&q=<term>&downloadable=true&count=12`. Downloading requires `SKETCHFAB_API_TOKEN`; extract the 300-second expiring zip immediately and **never cache the temporary download URL**. Flag `NonCommercial` (`NC`) models in BOM.
9. **Fine Parametric Fallback (`fine_package_builder.py`)**: If no authentic external model can be imported, build a multi-part, multi-material parametric package with explicit metallic contacts/leads and surface markings.

## 2. Mandatory Host Agent WebSearch / WebFetch Backfill Protocol

When `scripts/sourcing_hub.py` returns empty candidates or `has_3d == false` for a part, **DO NOT immediately give up or drop to a placeholder**. Execute this backfill loop using the host agent's native `search_web` / web browsing tools:

1. **LCSC C-Code Discovery**: Search `site:item.szlcsc.com <component name / voltage / value / package>` (e.g., `site:item.szlcsc.com 电解电容 400V 4.7uF` or `site:item.szlcsc.com IHW20N135R5`) to obtain a **real verified `C` code** (never fabricate a C-code!). Pass the real `--lcsc-id` back to `lcsc_easyeda.py` / `asset_resolver.py`.
2. **Datasheet Outline & Pin Pitch Backfill**: Search `<MPN> datasheet pdf package outline` to extract exact `L × W × H`, lead pitch, tab hole diameter, and pin count, recording `provenance.source_urls` and `datasheet_page`.
3. **3D Model Page Discovery (Sketchfab / GrabCAD / Vendor)**: Search `<part name> sketchfab OR grabcad free 3d model step`:
   - For **Sketchfab**: pass the discovered `uid` to `sketchfab.py`.
   - For **GrabCAD**: NEVER scrape or bypass login—present the verified GrabCAD page links to the user so they can download the STEP/STL into `inbox_models/`, then re-run `asset_resolver.py`.
4. **Track-A Reference Photo Backfill**: Save at least 1–2 real photos via `scripts/fetch_reference_images.py` into `refs/` and inspect visually before parametric generation.

## 3. Download Authenticity & Geometry Sanity Gate (`scripts/model_sources/verify.py`)

Every downloaded file MUST pass `verify.py` before caching or importing:
- **`.step` / `.stp`**: Header MUST contain `ISO-10303-21` (immediately blocks HTML 404/login pages renamed to `.step`!).
- **`.glb`**: First 4 bytes MUST equal `b"glTF"`.
- **`.zip`**: Must pass `zipfile.is_zipfile()`.
- **`.obj` / `.stl` / `.wrl`**: Must contain valid geometry tokens (`v `, `solid`/valid binary triangle count, `#VRML`).
- **Blender Import Sanity (`suspicious_box_model`)**: If an imported "detailed" 3D model contains `<= 8` vertices and `<= 6` faces (a degenerate cube), mark `suspicious_box_model: true` in `resolution_trace`, reject it for visual rendering, and automatically route to `fine_package_builder.py`.
