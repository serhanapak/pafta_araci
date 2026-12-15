# International use: drawing-practice differences and engine risks (Beta 3)

Status: desk study, 2026-12-16. Based on the engine source of this branch and on general,
public knowledge of CAD practice. **No country-specific engineering validation has been
done. SCA makes no compliance claim for Turkey, France, Sweden or any other country.**
The EN 1998-1 profile is experimental and has no European ground truth. Office practice
varies more than national practice; every point below is a risk to test, not a fact
about a given office.

## 1. What the engine does today (from the code)

| Area | Behaviour in Beta 3 | Source |
|---|---|---|
| Layer vocabulary | Whole-token match on the normalised layer name (accents removed, `Ü` also as `UE`). Columns: KOLON, COLUMN(S), COL/COLS (exact), PILAR, COLUMNA, PILASTRO, STÜTZE, POTEAU, STUP, PELARE. Beams: KIRIS, BEAM, VIGA, TRAVE, BALKEN, UNTERZUG, POUTRE, GREDA, BALK. Walls: PERDE, WALL, SHEARWALL, PANTALLA, SETTO, VOILE, ZID, plus RC-only compounds (BETONGVÄGG, STAHLBETONWAND/STB-WAND, MURO+HA). Generic "wall" words (VÄGG, MURO, WAND alone) are deliberately excluded. | `pafta/katman.py` |
| Section/detail views | Layers with view words (SECTION, CORTE, SEZIONE, SCHNITT, COUPE, DETAIL, …) are not used as plan geometry and not as scale evidence. | `pafta/katman.py` |
| Section labels | Sizes read as `dd/dd`, `ddd x ddd`, `×` with 2–3 digit numbers, no decimal point or comma. | `pafta/etiket_olcek.py` `_BOYUT` |
| Scale text | `1/50` and `1:50` (1–3 digit denominator). | `pafta/etiket_olcek.py` `_OLCEK_YAZISI` |
| Units | `$INSUNITS` plus geometric counter-evidence; the program stops and asks rather than guessing. | `pafta/birim.py` |
| Wall rule | TBDY 2018: length/thickness ≥ 6. EN 1998-1 (experimental): > 4. Chosen in Analysis → Design code; it is **not** derived from the drawing's language or country. | `pafta/yonetmelik.py` |
| Sample plans | `demo_TR` (cm, TBDY), `demo_IT` (cm), `demo_ES` (m), `demo_SV` (mm) — all synthetic; the three EU samples need the EN 1998-1 profile, otherwise their beams are not paired. | `ornek_pafta/demo/` |

## 2. Risks by practice difference

| # | Practice difference | Where it occurs (typical, not universal) | Engine risk | Supported? |
|---|---|---|---|---|
| R1 | **Coded layer names** (ISO 13567: e.g. agent/element/presentation fields such as `S-2312-E`; AIA/US NCS `S-COLS`, `S-BEAM`, `S-WALL`; UK Uniclass codes; Swedish BSAB/SB11-style codes) | Large offices in FR, SV, UK, Nordic countries; BIM exports | Codes without a vocabulary word (`S-2312-E`) give no layer hint: the engine falls back to geometry and labels, with more uncertain results. `S-WALL` matches WALL and can include non-RC walls. | Partly: only vocabulary words and COL/COLS. Numeric classification codes are not decoded. |
| R2 | **Layer names in another language or script** (Polish, Czech, Greek, Cyrillic, Nordic beyond Swedish) | Any non-covered country | No hint from layers; geometry-only. | No vocabulary beyond TR/EN/ES/IT/DE/FR/HR-SR/SV. |
| R3 | **Generic wall words** (VÄGG, MUR, MURO, WAND) | SV, FR (`MUR`), ES, DE | Excluded on purpose (they name masonry/architectural walls), so RC walls on such layers are found only from geometry. | By design; no change proposed. |
| R4 | **Millimetre drawings** | SV, other Nordic, DE, UK, much of EU | Unit must be set or proven; section labels with 4-digit sizes (`1200x300`) are not read by the 2–3-digit pattern, so no label-scale evidence. | mm drawings are read; 4-digit labels are not. |
| R5 | **Metre drawings / decimal labels** (`0,30x0,60`, `0.30/0.60`) | ES, FR, IT (some offices) | Decimal labels are not read as sizes; scale suggestion from labels is unavailable. | Not read. Geometry still analysed when the unit is known. |
| R6 | **Decimal comma** in dimensions and levels (`+3,20`) | TR, FR, SV, most of continental EU | Labels with commas are skipped by the size pattern (by design, to avoid misreading). Level texts are not used for sizes. | Safe (skipped), not interpreted. |
| R7 | **Scale notation** `1:50` (EU/ISO), `1/50` (TR), `Échelle 1/50`, `SKALA 1:50` | All | Both separators are read; the word before is ignored. Several scales on one sheet (plan 1:50 + details 1:20) are a known weakness. | Yes for the notation; mixed scales are a known limitation. |
| R8 | **Section label styles**: TR `S12 30/60`; FR `P1 20x20`, beams `30x50` or `ht 50`; IT `30x50`; SV `B1 300x600` (mm) or a schedule reference only | Country and office specific | Labels with height-only (`ht 50`), schedule references or mm 4-digit values do not pair; beams fall back to edge geometry. | Partly. |
| R9 | **Member codes** (TR S/K/P; FR P/PO/V; IT P/T; SV P/B; ES P/V) | All | Letter codes are used only together with sizes; a door tag `P9 90/80` can still look like a column label (known weakness). | Partly. |
| R10 | **Plan conventions**: a formwork plan drawn "looking up" (FR *plan de coffrage* often shows the slab from below) vs. "looking down" | FR and others | Mirrored-looking plans are geometric plans like any other; mirrored block inserts are handled. No orientation semantics is used. | No known risk; not validated. |
| R11 | **Xrefs, paper space layouts, georeferenced coordinates** (national grids such as SWEREF 99, Lambert-93, ITRF-based TR grids) | Common in EU coordination drawings | Large coordinates were tested synthetically for translation invariance; unresolved xrefs are not read (the user must bind or WBLOCK). | Translation: tested synthetically. Xrefs: not read. |
| R12 | **Mixed sheets** (plan + sections + schedule) | Common everywhere | Known limitation; only one floor's formwork plan per file is supported (README input standard). | No. |
| R13 | **Design code selection** | All non-TR plans | Analysing a European plan under the default TBDY 2018 leaves its beams unpaired and applies the TR wall ratio. The user must pick EN 1998-1 (experimental). | Manual choice only. |
| R14 | **Text encoding** (old DXF with code pages, Nordic/Turkish characters) | Older DXF R12–R2004 | Read by ezdxf; non-ASCII layer names are normalised (accents removed). Unusual code pages are not specifically tested. | Partly. |

## 3. What is not claimed

- No statement that SCA follows TS, NF/AFNOR, SS/SIS, BS/BSI, DIN, UNI or any national
  annex, or national CAD layer standard.
- No accuracy figure for any European country: no European plan with human ground truth
  exists. The four sample plans are synthetic and only show that the pipeline runs.
- The wall/column limit under EN 1998-1 (> 4) is the experimental profile's rule, not an
  engineering judgement for a given project.

## 4. Suggested next steps (owner decisions, not done)

1. Collect real, permission-cleared formwork plans from at least FR and SV offices and
   score them with the independent validation protocol (`docs/beta3/INDEPENDENT_VALIDATION_PROTOCOL.md`).
2. Decide whether ISO 13567 / AIA codes should be decoded (R1) — needs real samples first.
3. Decide whether 4-digit mm and decimal-metre section labels (R4, R5) may become scale
   evidence. Any change must be measured with the scale-risk audit; a wrong scale is worse
   than no suggestion.
4. Decide whether the design-code default may follow the interface language or must stay
   an explicit choice (R13). Current recommendation: keep it explicit, but show the
   EN 1998-1 hint in the tester documents (done for Beta 3).
5. Synthetic test families for R1, R4, R5, R6 and R8 (layer names, labels and units per
   language) are a separate engine task and are not part of this document.
