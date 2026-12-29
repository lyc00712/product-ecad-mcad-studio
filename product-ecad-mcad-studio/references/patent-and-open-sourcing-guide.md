# 3-Layer Patent CPC, Open-CAD & Mechanics Verification Guide (v3.1.0)

Before modeling any everyday mechanical or electromechanical product, **never guess internal mechanisms from exterior photos alone**. Run this verified **3-Layer Sourcing & Verification Pipeline** via `scripts/patent_query_builder.py` and `assets/patent_cpc_recipes.json`.

---

## 1. Layer 1 — Patent Classification (CPC) & Engineering Drawings (Primary Structural Truth)

Patents are the single richest **public-domain** source of exact internal sub-part geometry, cross-sections, kinematic exploded views, and tolerance relationships.

1. **Query by Verified CPC Code First** (16 pre-verified everyday & electronics codes in `assets/patent_cpc_recipes.json`):
   - Run `python scripts/patent_query_builder.py query "<product or Chinese name>"` to retrieve exact CPC classes and ready-to-open search URLs across:
     - **Google Patents** (`patents.google.com`) — fastest full-text + multi-figure PDF/PNG browsing (`CPC + "exploded" + "cross-section"`).
     - **Espacenet (EPO)** (`worldwide.espacenet.com`) — authoritative European/global CPC tree & family drawings.
     - **Lens.org** (`lens.org/lens/search/patent/list`) — clean CPC filtering + citation graphs to trace classic prior-art designs (where foundational mechanisms are clearest).
     - **WIPO Patentscope** (`patentscope.wipo.int`) — PCT filings & multilingual Chinese/Japanese/German equivalents.
2. **Core Everyday CPC Quick Index (16 Families)**:
   - `B25B 13/46` Ratchet wrenches · `B43L 9/04` Geared drawing compasses · `B43K 21/00` Mechanical pencils · `A47J 41/02` Vacuum flasks
   - `E05B 27/00` Pin-tumbler locks · `B05B 11/10` Dispenser pumps · `A47J 42/00` Conical burr grinders · `G03B 9/02` Camera iris & helicoid
   - `B43K 7/12` Retractable ballpoint pens · `A45D 40/06` Twist lipstick tubes · `A45D 29/02` Nail clippers · `B26B 1/08` Sliding utility knives
   - `A47J 27/08` Pressure cooker bayonet lids · `E05D 3/06` 4-bar damped concealed hinges · `G04B 15/00` Watch/timer escapements · `H05B 6/12` Induction coils
3. **Reading Patent Figures for 3D CAD**:
   - Extract the **numeral callout BOM** (every numbered component = one distinct part in `exploded_view_engine.py`), identify fixed vs translating vs rotating members, and check **wall thickness, spring pockets, shear lines, and fastener seats**.

---

## 2. Layer 2 — Open-Licensed Visuals & Open CAD Repositories

Ground material finish, proportion, surface knurling, and industrial design aesthetics with strictly open-licensed sources:

- **Wikimedia Commons API** (`commons.wikimedia.org/w/api.php`, `CC0` / `Public Domain` / `CC-BY` / `CC-BY-SA` ONLY — strictly filter out `NC` and `ND`). Record `author`, `license`, `source_url`, and verify real magic bytes (`fetch_reference_images.py` or Pillow).
- **Openverse / Smithsonian Open Access / Museum Collections** — `CC0` / `PD` reference photography for historical Dieter Rams, Braun, and Japanese industrial craft objects.
- **Open CAD & Hardware**: `local_kicad` / `PartReel (CC-BY-4.0)` / `KiCad GitLab` / `FreeCAD` / `OpenSCAD` / `Printables` (check per-model license).
- **GrabCAD (Manual Inbox Only)**: Never scrape or bypass GrabCAD login—present candidate links to the user for manual download into project-local `inbox_models/`.

---

## 3. Layer 3 — Mechanics & Kinematics Verification Gate

Never stop at visual resemblance—validate physical feasibility before rendering:

1. **Kinematic Closure & Interference**: Check gear center distances (`a = m(z1 + z2)/2`), pawl engagement (`>= 2` teeth for high-torque 72T ratchets), shear-line clearance (`~0.05 mm` lock plug), O-ring compression (`15–25%`), and spring solid-height clearance.
2. **Standard Machine Elements**: Anchor threads to ISO metric pitch, knurls to **DIN 82**, bearings to ISO 600/680 series (`688` = `8×16×5 mm`), retaining clips to DIN 471/472, and hinges to standard `Ø35 mm` cup bores.
3. **Cross-Reference Classical Kinematics**: Verify linkage inversions and motion primitives against **507 Mechanical Movements** / Cornell **KMODDL** kinematic models and `assets/mechanical_mechanisms_kb.json`.
4. **Dual Visual Verification**: Always render and audit **both** a longitudinal/transverse **pure-`bmesh` cutaway** (confirming internal parts mate with zero floating gaps or interpenetration) AND a **collision-free multi-axis ISO exploded view** (`exploded_view_engine.py`, `overlap_count == 0`).

---

## 4. Mandatory Compliance Red Lines (iFixit & Copyright Hygiene)

- **iFixit Red Line (`CC-BY-NC-SA-3.0`)**:
  - **STRICT PROHIBITION**: NEVER run automated scrapers against `ifixit.com`, and NEVER bundle iFixit photographs or teardown diagrams inside this MIT Skill (`assets/reference_gallery/`) or commercial deliverables.
  - Run `python scripts/patent_query_builder.py check-compliance "<url>"` whenever uncertain: `ifixit.com` returns `BLOCKED_RED_LINE` (`exit 2`).
  - Human designers may read iFixit guides manually for non-commercial educational orientation (with full CC-BY-NC-SA attribution), while all bundled visual assets and automated research pipelines MUST use **Layer-1 Patent Disclosures** and **Layer-2 CC0/PD/CC-BY/CC-BY-SA** media.
- **Image Format Hygiene (Zero MIME Mismatch)**: Always verify downloaded images' true binary magic bytes (`JPEG` `FF D8 FF`, `PNG` `89 50 4E 47`, `WEBP` `RIFF....WEBP`) match their filename extension before storing or calling `read_file` (prevents `HTTP 400 INVALID_MEDIA` errors).
