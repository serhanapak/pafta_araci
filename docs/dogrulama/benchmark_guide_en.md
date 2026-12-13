# SCA accuracy benchmark — guide for reference-sheet makers and benchmark users

Status: protocol 2 (2026-12-13). Turkish protocol, which this guide follows and
which wins if the two differ: `docs/dogruluk_benchmark_protokolu.md`.

SCA (Structural CAD Analyzer) lists columns, wall candidates and beams that it
can establish from the geometry of a structural floor plan. **It is not a
structural analysis program and gives no code-compliance decision.** This guide
explains how an engineer who is not part of the project can measure how well
SCA finds those elements on their own drawings, without sending the drawings
anywhere.

## 1. What is measured, and what is not

| Measured | Not measured |
|---|---|
| Vertical elements (columns and walls) found / missed / extra, per plan region | Structural adequacy, reinforcement, loads, code compliance |
| Column vs wall class among the matched elements | Anything outside the single marked plan region |
| Beams found / missed / extra (geometric beams and all candidates, separately) | Grid axes (not part of the benchmark yet) |
| Centre error of matched vertical elements, in cm | Speed on other hardware (recorded, not compared) |

A figure is an **accuracy figure only when a person marked the reference
without looking at SCA's output** (section 2). SCA's own output is never the
reference. A sheet that was looked at while the engine was being changed is a
*development* sheet; its numbers are reported separately and are never called
independent accuracy.

## 2. Making a human-verified reference sheet

Work on a **copy** of the drawing; the original is never edited.

1. **Do not run SCA on the sheet before marking it.** If you have already seen
   SCA's result on this sheet, say so in the manifest (`kullanim` = `gelistirme`).
2. Choose **one** floor plan. Draw one closed rectangle around it on layer
   `GT_BOLGE` (exactly one; sections, details and schedules stay outside).
3. Mark every element inside the region:

   | Layer | What | How |
   |---|---|---|
   | `GT_DIKEY` | each column | a POINT (or a CIRCLE) at its centre |
   | `GT_PERDE` | each wall (what the drawing and the engineer call a wall) | a POINT (or a CIRCLE) at its centre |
   | `GT_KIRIS` | each beam span | one LINE along the beam axis, support face to face or centre to centre; a continuous beam is one line per span |

4. An element you are not sure about is **not** marked; write its handle and
   the reason into the optional reference-state file (section 4) under
   `inceleme_bekliyor` ("awaiting review").
5. Save as DXF (2013 or later) or DWG. Typical time: 30–60 minutes for a
   medium plan.

A second person checking the marks (or marking independently and comparing)
makes the reference stronger; record it with the marker code (`isaretleyen`).

## 3. Manifest (CSV, UTF-8)

One row per reference sheet. Column names are fixed (Turkish):

| Column | Meaning |
|---|---|
| `kod` | anonymous sheet code, e.g. `B001` (1–32 ASCII letters, digits, `_`, `-`) |
| `gt_dosyasi` | path of the marked copy (stays on your machine, never written out) |
| `birim` | `mm`, `cm`, `m`, or `etiket` (accept SCA's label-scale suggestion) |
| `kolon`, `kiris` | layer names of the column and beam roles, separated by `;` |
| `perde`, `aks` | optional wall and axis layers |
| `referans_durumu` | optional path of the reference-state JSON (section 4) |
| `isaretleyen`, `ofis` | anonymous marker and office codes (`M1`, `O1`) |
| `kullanim` | `holdout` (never looked at while changing SCA) or `gelistirme` |
| `aile` | anonymous project-family code: every sheet of one project gets the same code |
| `not` | free text, never written out |

Create an empty template: `python -m tools.benchmark_toplu --sablon manifest.csv`.

**Anonymity rules the tool enforces before measuring:**

- No anonymous code may contain the file name or any folder name of **any** GT
  or reference-state file in the manifest (not only its own row). Names are
  compared after removing accents and case (`ŞEN` → `sen`, `Åsa` → `asa`), and
  `/` and `\` both separate folders. A violating manifest is refused and the
  message names the row number only.
- The same file or the same content (SHA-256) may not appear in both groups or
  twice in one group; one family code may not appear in both groups.
- A re-saved or re-exported copy of the same sheet has different bytes and
  **cannot** be detected: family codes and a person's review are required.

## 4. Reference-state file (optional)

```json
{"referans_hatasi": {"2F": "marked by mistake"},
 "inceleme_bekliyor": {"3A": "not sure, to be checked"},
 "dogrulanmis_ek": {"1A-2B": "SCA found it, a person confirmed it is real"},
 "dogrulanmis_bos": ["kiris"]}
```

Keys are drawing handles; the free-text reasons are never written out.
`dogrulanmis_bos` declares that a type was checked and the plan really has
none (otherwise an empty type is "not measured", never "zero").

## 5. Running

```
python -m tools.benchmark_toplu manifest.csv --cikti <new folder> [--ozel-gunluk <private file>]
```

- The output folder must not exist; nothing is overwritten.
- Each row's files are read once into a private temporary copy right before
  the row is measured, and their SHA-256 must equal the one taken at the check.
  A file changed after the check is **not measured** (`KAYNAK_DEGISTI`).
- Output: `<folder>/ozet.json` and `<folder>/paftalar/<kod>.json` with codes,
  counts, metrics, cm values and drawing handles only. Error details go only to
  the private log you name.

## 6. Reading the result

- Holdout and development are pooled separately and **never** into one figure.
- Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN). A metric
  whose denominator is zero is `None` (undefined) and listed in `tanimsiz`;
  `0.0` is a real zero.
- Matching (protocol 2): the largest number of one-to-one pairs, then the
  smallest total distance, ties broken by drawing identity. A vertical element
  matches when the marked point is inside SCA's source outline (without an
  outline: within max(half the short side, 15 cm) of SCA's centre). A beam
  matches when the angle is ≤ 5°, the offset of the detection's midpoint from
  the marked axis is ≤ max(beam width, 30 cm) and the overlap is ≥ 50 % of the
  shorter of the two axes (`tools/benchmark.py`).
- The Wilson 95 % interval assumes independent elements. Elements of one sheet
  or office are not independent, so the interval is too narrow and says
  nothing about other offices.

## 7. Sharing results

Share only the output folder, after a person has read it. Do not share the
manifest, the GT files, the private log or screenshots of real drawings.
Report problems with `.github/ISSUE_TEMPLATE/yanlis_sonuc.md` (false positive /
false negative), describing elements in words.
