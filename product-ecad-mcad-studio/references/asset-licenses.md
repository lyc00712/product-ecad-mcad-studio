# 3D Asset Licensing, Attribution & Compliance Matrix

Consult this reference before downloading, importing, or attributing any third-party 3D component model or PBR texture pack. Record `license`, `commercial_use_allowed`, and `source_url` for every component in the delivery BOM and《元器件精细度对账表》.

## 1. Per-Source License & Compliance Rules

| Source | License / Terms | Commercial Product Design | Mandatory Compliance Rules |
|---|---|---|---|
| **KiCad Official 3D Library** (`gitlab.com/kicad/libraries/kicad-packages3D`) | **CC-BY-SA 4.0 + KiCad Library Exception** | **Allowed** (including closed-source commercial products) | Under the KiCad Exception, embedding models inside your own product design/renders does **NOT** trigger ShareAlike and requires no in-product credit. **HOWEVER**, redistributing the library files or modified collections *as a library* voids the exception. **Rule**: Download single `.step`/`.wrl` files on demand into project-local `.ecad_assets/` cache ONLY (gitignored); NEVER bundle KiCad 3D files inside the Skill package or redistribute them as a pack. Record source URL in BOM. |
| **PartReel** (`partreel.com`) | **CC-BY-4.0** | **Allowed** (with attribution) | Preserve `"PartReel"` attribution and upstream part URL in BOM, `model_3d.attribution`, and delivery credits. |
| **LCSC / EasyEDA via `easyeda2kicad`** (`github.com/uPesy/easyeda2kicad.py`) | Tool: **AGPL-3.0**; Models: **EasyEDA Terms** | Check EasyEDA terms per commercial project | **STRICT PROHIBITION**: NEVER copy, vendor, or paste any `easyeda2kicad` Python source code into this Skill or repository. Invoke ONLY as an external user-installed CLI via `subprocess.run(["easyeda2kicad", ...])`. Note in BOM that fetched 3D assets remain subject to EasyEDA's Terms of Service. |
| **Sketchfab** (`api.sketchfab.com`) | **Per-model** (`CC-BY`, `CC-BY-SA`, `CC-BY-NC`, `CC0`, etc.) | **Depends on model license** | Inspect each candidate's exact `license.label` / `license.slug`. Record author, license, and model URL in BOM. Whenever **`NonCommercial` (`NC`)** is detected, set `commercial_use_allowed: false` and emit a prominent BOM warning so users working on commercial products or commercial competitions confirm or replace the asset. **Never cache Sketchfab's 300-second temporary download URL**—download and extract immediately into `.ecad_assets/`. |
| **GrabCAD** | GrabCAD Terms (Account-gated) | Per uploader terms | GrabCAD provides **NO public unauthenticated API**. **STRICT PROHIBITION**: NEVER scrape GrabCAD pages or bypass login walls. Instead, let the host Agent use WebSearch to locate candidate pages, present the candidate links to the user, and have the user download chosen STEP/STL files manually into the project's `inbox_models/` directory for `asset_resolver.py` to scan and import. |
| **Ultra Librarian / TraceParts** | Vendor / Platform API Terms | Per vendor/account agreement | Optional API-key-gated sources (`ULTRALIB_TOKEN`, `TRACEPARTS_TENANT_UID`/`TRACEPARTS_API_KEY`). Record vendor MPN, source URL, and license metadata in BOM. |
| **ambientCG** (`ambientcg.com` v3) | **CC0 1.0 Public Domain** | **Allowed** | Free for commercial and non-commercial use. Include `"Powered by ambientCG (CC0)"` in project credits as good practice. Cache textures in `.ecad_assets/materials/` only. |
| **Poly Haven** (`api.polyhaven.com`) | **CC0 1.0 Public Domain** | **Allowed** | Free for commercial and non-commercial use (PBR textures & studio HDRIs). Send a descriptive custom `User-Agent` header and include `"Powered by Poly Haven (CC0)"` in delivery credits. Cache in `.ecad_assets/materials/` and `.ecad_assets/hdris/`. |
| **Physically Based API** (`github.com/AntonPalmqvist/physically-based-api`) | **CC0 1.0 Public Domain** | **Allowed** | Measured linear sRGB albedos, OpenPBR F82 metallic edge tints, dielectric IORs, and light CCTs curated into `assets/pbr_physical_table.json`. Attribution retained in `provenance`. |
| **OpenPBR Surface / ShaderAgent / video-to-blender** (`AcademySoftwareFoundation/OpenPBR`, `VAST-AI-Research/ShaderAgent`, `gokayfem/video-to-blender`) | **Apache-2.0** / **MIT** | **Allowed** | Layered PBR rules, Blender 5.x AgX look conventions, and procedural shader graph methodology referenced in `references/pbr-materials-and-shaders.md` and `references/lighting-and-agx-lookdev.md`. (Note: ShaderAgent's sample `.blend` assets are CC-BY-NC-SA and are NEVER imported.) |
| **Skill Parametric Fine Builder** (`fine_package_builder.py`) | **MIT License** (this Skill) | **Allowed** | Zero third-party encumbrance; safe fallback for all commercial and open-source deliveries. |

## 2. Skill Package vs Project Cache Boundary

- **Inside `product-ecad-mcad-studio/`**: Store ONLY code, JSON schemas, package recipes (`assets/package_recipes/`), domain cards, and reference docs.
- **Outside Skill Package (Project Working Directory, gitignored)**:
  - `.ecad_assets/` — downloaded STEP/GLB/WRL/OBJ models, extracted Sketchfab glTF bundles, generated PNG textures, and CC0 PBR material maps.
  - `refs/` — Track-A real-world reference photos and datasheet outline screenshots.
  - `inbox_models/` — user-downloaded GrabCAD / vendor CAD files ready for automatic scan & import.
- **Never** `git clone` multi-gigabyte upstream 3D model repositories into the Skill or project repo.
