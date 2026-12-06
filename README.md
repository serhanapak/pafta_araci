# Structural CAD Analyzer (SCA)

English | [Türkçe](README.tr.md)

SCA reads structural floor-plan drawings (DXF, and DWG through an optional
reader) and turns raw CAD linework into a reviewable inventory of columns,
shear walls, beams and grid axes, with every result traced back to the source
entity that produced it.

It is written for the drawings that structural offices actually exchange:
mixed sheets with plans, sections and details on one page; plans pasted into
blocks; mirrored and rotated blocks; headers that say `mm` while the geometry
is in `cm`. Instead of guessing, SCA reports what it cannot establish.

> SCA is a drawing-review aid. It is **not** structural analysis software and
> does not check code compliance or structural safety. Its TBDY 2018 (Turkish
> seismic code) checks are conditional pre-screens on drawn geometry only.

## What it does

- **Reads real CAD structure.** Nested `INSERT`s up to 16 levels, `MINSERT`
  arrays, mirrored (negative-scale) blocks and OCS/WCS transforms. A plan that
  arrives wrapped in a block is flattened and analysed like modelspace
  geometry; each result keeps its full `INSERT` chain.
- **Columns and walls** from closed polylines, `CIRCLE`s, line loops, hatch
  boundaries and block symbols; classified as column / wall candidate /
  borderline by section ratio, with the measured section.
- **Beams** from parallel boundary-line pairs, with the source beam label
  (e.g. `K108 30/60`) attached when it can be uniquely associated, and the
  written section width cross-checked against the drawn width.
- **Grid axes** read from the source drawing; column-centre estimates are
  reported separately and never presented as source axes.
- **Units are a decision, not an assumption.** The `$INSUNITS` header and
  measured geometry are compared; if they disagree or the evidence is thin,
  the analysis stops and asks for an explicit unit or a two-point calibration.
- **Source drawings are never modified.** Output goes to a separate file;
  SHA-256 of the source is compared before and after in all validation runs.

## How it is validated

Software test counts are not accuracy. SCA is validated in three separate ways,
all on real engineering drawings from practising offices (kept private; codes
`G01…`, `H01` are used in public files).

**1. Ground truth (holdout).** A civil engineer marked every column and wall
centre on a floor plan SCA had never been run on (`H01`, marked without seeing
SCA output). Measured with [`tools/benchmark.py`](tools/benchmark.py):

| Plan | Elements | Ground truth | Detected | TP | FP | FN | Precision | Recall |
|---|---|---|---|---|---|---|---|---|
| H01 (holdout) | columns + walls | 43 | 38 | 38 | 0 | 5 | 1.000 | 0.884 |

Mean centre error of matched elements: 8.7 cm. None of the 5 misses lies on a
drawn column (2 are a duplicate click in an axis bubble, 3 in slab areas); they
are likely marking errors but are counted as misses until the marker confirms.
**This is one plan from one office.** Beam and wall-class accuracy are not yet
measured, and no accuracy figure is claimed for them.

**2. Metamorphic tests on real plans.** The same real plan must give the same
result when it is translated, rotated 90° and 30°, mirrored, scaled ×10,
wrapped in one or two block levels, or rotated inside a block. Compared:
source handles and class of every vertical element, element centres mapped
back to the original frame, every beam candidate and its label.

| Plan | Variants | Result |
|---|---|---|
| G01 ground floor, G01 typical floor, K100 | 8 transformations each | identical (centre drift ≤ 3e-11) |

These tests found real defects that unit tests had missed, for example
mirrored columns reported on the opposite side of the plan (OCS x-sign), and
beam pairs decided by floating-point noise on a tolerance boundary.
Run locally with `pytest -m gercek` (needs the private drawings; skipped
otherwise).

**3. Regression on 21 real files.** Every change is re-run on 21 drawings
(structural and architectural sheets, Turkish and foreign offices, DWG and
DXF) and compared file by file. Region reports are checked to be identical
across runs and Python hash seeds (a set-ordering defect was found and fixed
this way).

Full audit trail, including what failed and how it was fixed:
[`docs/teknik_denetim_20261206.md`](docs/teknik_denetim_20261206.md) (Turkish).

## Performance

| Drawing | Size | Time |
|---|---|---|
| Single floor plan (region) | 500–1,000 entities | 1–12 s |
| Full structural sheet G01 | 38k entities + 59k inside blocks | 38 s |
| Full mixed sheet G02 | 155k entities + 91k inside blocks | 382 s (was > 58 min) |

About a quarter of the G02 time is DXF parsing in `ezdxf`.
In the desktop interface the drawing is parsed once: region analysis reuses
the loaded document (G01 region: 8.2 s → 1.1 s; DWG 34 s → 12 s), with an
identical report.

Office drawings often carry thousands of unused library block definitions
(G01: 2,409, of which 20 are reachable). SCA drops unreachable definitions
before parsing while keeping layer detection and DWG validation inputs
unchanged. On 17 real DWGs, peak memory fell on every file (G05 540 → 173 MB,
G12 755 → 180 MB) with identical validation, layers and drawn content; opening
G01 in the GUI went from 6.2 s / 765 MB to 2.0 s / 201 MB.

## Quick start

```bash
git clone https://github.com/serhanapak/pafta_araci.git
cd pafta_araci
pip install -e ".[dev]"

# Analyse a plan region (drawing units) with an explicit unit
pafta-temizle plan.dxf result.dxf --birim cm --bolge 0 0 3000 2000 --json

# The file is a single floor plan: analyse the whole drawing
pafta-temizle plan.dxf result.dxf --birim cm --tek-plan

# DWG through the optional ACadSharp reader (.NET 10 sidecar)
pafta-temizle plan.dwg result.dxf --dwg-okuyucu acadsharp --birim mm
```

```python
from pafta.kat import KatPaftasi

with KatPaftasi("plan.dxf", birim_zorla="cm", analiz_bolgesi=(0, 0, 3000, 2000)) as sheet:
    report = sheet.temizle("result.dxf")

for element in report.dikey_elemanlar:          # columns and walls
    print(element["sinif"], element["kisa_kenar"], element["uzun_kenar"], element["kaynak_handleleri"])
print(report.guvenilir_kiris_sayisi, "paired beam candidates")
```

A Qt desktop interface is available with `pip install -e ".[gui]"` and
`pafta-gui`: select a region around one floor plan (or declare that the whole
file is one plan), choose the unit or calibrate with two points, analyse.

Measuring accuracy on your own drawing: mark ground truth in AutoCAD with
[`tools/gt_isaretle.lsp`](tools/gt_isaretle.lsp), then run
`tools/benchmark.py` ([guide](docs/ground_truth_rehberi.md), Turkish).

## Design

```
DXF / DWG ──► reader (ezdxf; ACadSharp sidecar for DWG)
          ──► unit decision (header vs. measured geometry; stop on conflict)
          ──► region / container-block flattening (full-containment policy,
              source-handle and INSERT-chain map, disjoint handle space)
          ──► columns & walls ─► beams (pairs, labels, context) ─► axes
          ──► report (JSON) + annotated copy (separate DXF)
```

| Module | Role |
|---|---|
| `pafta/kat.py` | Orchestration, unit and scope gates, report assembly |
| `pafta/bolge.py` | Region documents, nested-block flattening, handle provenance |
| `pafta/kolon.py`, `pafta/perde.py` | Vertical elements and wall candidates |
| `pafta/kiris.py` | Beam pairing, label association, contextual evidence |
| `pafta/aks.py` | Source grid axes and labels |
| `pafta/birim.py`, `pafta/kalibrasyon.py` | Unit evidence and explicit calibration |
| `tools/benchmark.py` | Ground-truth matching (one-to-one, greedy by distance) |

Principles applied throughout: every reported element carries its source
handle(s); an analysis copy never claims a source handle it cannot verify;
uncertain geometry is reported as uncertain rather than dropped or promoted;
physical checks run only when the unit and the drawing scope are established.

## Known limitations

- Accuracy is measured on one holdout plan, columns and walls only. Beam
  accuracy is unmeasured.
- Full mixed sheets without a region produce many uncertain beam candidates
  (sections and details are not plans); select a region or declare a single
  plan for per-floor results.
- Many Turkish drawings have an `mm` header with `cm` geometry; SCA stops and
  asks for the unit instead of choosing. When the user then selects the unit
  and the strict geometric hypothesis (at least 5 independent samples, all in
  one unit range) agrees, physical pre-screens run as conditional pre-screens
  and the header conflict stays in the report.
- Not supported: XCLIP-clipped blocks, dynamic-block parameters, curved or
  multi-loop hatch boundaries as element outlines.
- Beam-pairing rules in `pafta/kiris.py` are heuristic and large; new rules are
  accepted only with metamorphic and benchmark evidence.
- Validated on macOS, Python 3.11+. The DWG sidecar must be built per platform.

## Tests

```bash
pytest              # 737 unit and synthetic regression tests (~11 s)
pytest -m gercek    # metamorphic tests on private real drawings (~8 min)
```

## License

No distribution license has been chosen for the project code yet. ACadSharp
and CSUtilities (MIT) notices are kept under `pafta/dwg_sidecar/vendor/`.
