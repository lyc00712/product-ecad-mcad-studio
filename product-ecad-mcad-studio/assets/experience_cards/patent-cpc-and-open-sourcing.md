---
worldId: "product-ecad-mcad-studio"
title: "3-Layer Patent CPC, Open Sourcing & iFixit Red Line"
---

## When to Use
Before modeling everyday mechanical internals or curating reference photos.

## Anti-Patterns
- Guessing internals from exterior photos alone.
- Scraping iFixit (`CC-BY-NC-SA`) or GrabCAD, or bundling NC/ND/MIME-mismatched files.

## Golden Recipe
1. **Layer 1 (Patents CPC)**: Run `scripts/patent_query_builder.py query "<product>"` over 16 CPC codes (`B25B13/46` ratchet, `B43L9/04` compass, `B43K21/00` pencil, `A47J41/02` flask, `E05B27/00` lock, `G04B15/00` escapement, `G03B9/02` iris, `B05B11/10` pump). Extract numeral BOM & sections.
2. **Layer 2 (Open Media/CAD)**: Wikimedia Commons (`CC0`/`PD`/`CC-BY`/`CC-BY-SA`, zero NC/ND), PartReel, KiCad; GrabCAD manual `inbox_models/` only.
3. **Layer 3 (Mechanics Gate)**: Verify gear center distance, pawl teeth (`>=2`), DIN 82 knurl, shear line, `overlap_count == 0`.
4. **Hygiene**: Verify binary magic bytes match extension; run `check-compliance`.

## Exit Rule
All parts trace to patent/open sources with zero iFixit/NC violations.
