# Structural CAD Analyzer (SCA)

[![testler](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml/badge.svg)](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml)

English | [Türkçe](README.tr.md)

SCA reads structural floor-plan drawings (DXF, and DWG through an optional
reader) and turns raw CAD linework into a reviewable inventory of columns,
shear walls, beams and grid axes, with every result traced back to the source
entity that produced it.

It is written for the drawings that structural offices actually exchange:
mixed sheets with plans, sections and details on one page; plans pasted into
blocks; mirrored and rotated blocks; headers that say `mm` while the geometry
is in `cm`. Instead of guessing, SCA reports what it cannot establish.

![SCA analysing a generated demo formwork plan: columns, walls and beams found, each row traced to its source entity](docs/gorseller/arayuz_demo_acik.png)

*Desktop interface on a generated demo plan (no private data). Seven interface languages; light or dark work area.*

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
- **Scale read from the drawing itself.** Many sheets are drawn at paper
  scale (a 1/50 plan in metres, with a leftover inch header). When section
  labels such as `SB21 70/30` sit next to closed shapes, the measured
  label-to-shape ratio, snapped to a standard scale, gives the drawing's own
  statement of its scale and of the column layer. It is a suggestion: the
  user confirms it, and it then enters as an explicit calibration.
- **Whole-project files.** Offices often keep every floor (sometimes twice),
  drainage and plant-room plans, schedules and details side by side in one
  file. SCA finds each titled formwork plan ("… KALIP PLANI") and the columns
  above its title, and offers them as a list; one click frames that plan as
  the analysis region.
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

**4. Generated plans with a known answer, stress and fuzzing (no private data).**
Four demo formwork plans in Turkish, Italian, Spanish and Swedish drafting styles
(`ornek_pafta/demo/`): the engine must find all 18 columns and 31 beams, and tie
every beam label to its beam with an agreeing section note. The same plans are
rotated (37°), moved to survey coordinates and wrapped in a rotated block; the
answer must not change. Stress cases (100k entities, 20 000 block inserts, 1e7
coordinates, corrupted and truncated files) must end with a result or a
controlled stop, never a crash, and never touch the source file. The report
shape is fixed by a JSON schema ([`docs/rapor_semasi_1.0.json`](docs/rapor_semasi_1.0.json)).

**5. Every real drawing on the machine (128 files).** Run as a new user
would (whole file, automatic), one file at a time. 0 crashes and 0 source
changes. Before the label-scale work 13 files could be analysed; now 84
(78 through a confirmed label-scale suggestion). Most of the other 44 are not
formwork plans (rebar details, schedules, application plans, architectural
sheets); where a sheet's own titles show that, SCA says so instead of only
reporting an unknown unit. Every suggested scale agreed
with the scale known independently (geometry range or title block): no wrong
scale. The plan finder, run on the same 128 files, took at most 0.84 s per
file; its frames were checked by eye on two whole-project files (5 and 8
plans). These are consistency figures, not accuracy.

Full audit trail, including what failed and how it was fixed:
[`docs/teknik_denetim_20261206.md`](docs/teknik_denetim_20261206.md) (Turkish).

## Performance

| Drawing | Size | Time |
|---|---|---|
| Single floor plan (region) | 500–1,000 entities | 1–12 s |
| Full structural sheet G01 | 38k entities + 59k inside blocks | 38 s |
| Full mixed sheet G02 | 155k entities + 91k inside blocks | 382 s (was > 58 min) |
| One plan selected on G02 | same file, one floor region | 17 s (was 35 s) |
| Desktop analysis of that plan (clean + axis pass) | same region | 25 s (was 31 s) |
| Desktop analysis of one G01 plan (clean + axis pass) | one floor region | 11 s (was 14 s) |
| Opening G02 in the viewer | DWG, 205k displayed entities | ~16 s; longest window freeze 1.4 s (was 4.8 s) |

About a quarter of the full-sheet G02 time is DXF parsing in `ezdxf`. With
the plan finder the whole-file path is no longer the recommended one.
In the desktop interface the drawing is parsed once: region analysis reuses
the loaded document (G01 region: 8.2 s → 1.1 s; DWG 34 s → 12 s), with an
identical report.

Office drawings often carry thousands of unused library block definitions
(G01: 2,409, of which 20 are reachable). SCA drops unreachable definitions
before parsing while keeping layer detection and DWG validation inputs
unchanged. On 17 real DWGs, peak memory fell on every file (G05 540 → 173 MB,
G12 755 → 180 MB) with identical validation, layers and drawn content; opening
G01 in the GUI went from 6.2 s / 765 MB to 2.0 s / 201 MB. The pre-scan itself
is 24 % faster than at first (128 files: byte-identical output).

The viewer keeps each layer in a pyramid of spatial bins (like map tiles) and
skips labels smaller than 2 screen pixels. On G02 a close-up frame takes
about 5 ms (was 16 ms); on a user's screen 598 frames of panning and zooming
a sheet had none over 16 ms. Entities are drawn in their own colours
(48–94 % of entities on real sheets carry one) and solid hatches are filled,
as in AutoCAD.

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

# Paper-scale sheet (1/50 in paper metres, inch header): the run stops and
# names the scale its column labels state; accept it explicitly
pafta-temizle sheet.dwg result.dxf --dwg-okuyucu acadsharp --tek-plan --etiket-olcegi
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
`pafta-gui`: pick a floor plan from the Plan list (shown when the file holds
several) or select a region by hand (or declare that the whole file is one
plan), choose the unit, calibrate with two points or accept a label-scale
suggestion, analyse.

Measuring accuracy on your own drawing: mark ground truth in AutoCAD with
[`tools/gt_isaretle.lsp`](tools/gt_isaretle.lsp), then run
`tools/benchmark.py` ([guide](docs/ground_truth_rehberi.md), Turkish).

Design-code profile (`--yonetmelik`, GUI `Analysis → Design code`): `TBDY2018`
(default) or `EN1998-1` (experimental). The profile sets only the wall definition
and the minimum-column prescreen, citing the clause: TBDY 2018 7.6.1.2 (long side
at least 6 × thickness) and 7.3.1.1 (300 mm, circular 350 mm); EN 1998-1:2004
5.1.2 (wall: length/thickness greater than 4) and 5.5.1.2.2 (DCH column at least
250 mm). Clauses that need the storey height or design forces are not evaluated.
EN 1998-1 has not been validated on a European sheet yet.

The desktop interface (`pafta-gui`) is available in Turkish, English and German
(`de`; terms in [docs/terim_sozlugu.md](docs/terim_sozlugu.md), not yet reviewed
by a native-speaking engineer). It follows the system language; change it under
`View → Language / Dil` (applies at once; the open drawing, view and region are kept, analysis results must be re-run) or per run with `pafta-gui --dil en`
or `SCA_DIL=de`. Engine messages (reasons, findings) follow the interface: Turkish
or technical English (German interface: English engine messages for now). The
command line and JSON reports stay Turkish unless `SCA_MOTOR_DILI=en` is set.

### Demo plans (no private data)

```bash
python ornek_pafta/demo/uret.py   # four formwork plans: TR, IT, ES, SV drafting conventions
python ornek_pafta/demo/kos.py    # runs the engine and prints the result next to the known answer
```

The plans are generated, so the answer is known (18 columns, 2 walls, 31 beams each). They show
behaviour on clean drafting, not accuracy on real sheets. Current result: all four complete (TR under the
TBDY profile; IT, ES and SV under the experimental EN 1998-1 profile, which also reads the concrete-wall
layer names `MUROS-HA` and `K-BETONGVAGG`; plain "wall" words such as `MUROS` or `VÄGG` stay out).
Beam labels: Turkish families (`K`, `KB`, `NB`, `KZ`) always; Italian `T`, Spanish `V` and Swedish `B`
labels (with millimetre section notes such as `300x600`) only under the experimental EN 1998-1 profile,
so Turkish results cannot change (128 real sheets: 0 differences).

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
| `pafta/etiket_olcek.py` | Scale and column-layer suggestion from section labels |
| `pafta/plan_bolge.py` | Titled floor plans in whole-project files |
| `gui/app.py` | Main window: menus, analysis runs, results table |
| `gui/gorunum.py`, `gui/yukleme.py` | Drawing viewer (tiled layers, CAD view) and background loading |
| `gui/bicim.py`, `gui/olcek_penceresi.py` | Result formatting and code names; scale calibration dialog |
| `tools/benchmark.py` | Ground-truth matching (one-to-one, greedy by distance) |

Principles applied throughout: every reported element carries its source
handle(s); an analysis copy never claims a source handle it cannot verify;
uncertain geometry is reported as uncertain rather than dropped or promoted;
physical checks run only when the unit and the drawing scope are established.

## Known limitations

- Accuracy is measured on one holdout plan, columns and walls only. Beam
  accuracy is unmeasured.
- European support is experimental: no hand-checked European sheet exists yet.
  A fully mirrored plan (every outline with extrusion 0,0,-1) stops at the unit
  gate unless the unit is given; with the unit the answer is correct.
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
- The plan finder needs drawing titles; architectural "KAT PLANI" titles are
  listed with formwork plans. Its frames were checked by eye on two files only.
- Label-scale suggestions read modelspace shapes only (labels inside blocks
  are not used); 49 of 128 real files got no suggestion.
- Unit and synthetic tests run on every push on Linux, Windows and macOS (Python
  3.14; 3.11 on Linux). Real-drawing validation and the GUI by hand: macOS only.
  The DWG sidecar must be built per platform.

## Tests

```bash
pytest              # unit, synthetic, demo, metamorphic and schema tests (about 1,520, ~35 s)
pytest -m gercek    # metamorphic tests on private real drawings (~5 min)
```

## Project history

SCA grew out of `pafta_araci` ("drawing-sheet tool"), first shared in
November 2026 as a DXF cleaner and grid-axis generator (the `main` branch up
to PR #1). From late November 2026 it was audited and rebuilt as a drawing-review
tool: unit and scope gates, source-handle provenance, nested blocks, DWG
reading, ground truth and real-drawing regression, then the desktop
interface. The repository and the Python package keep the original name;
the CLI commands are still `pafta-temizle` / `pafta-aks`.

[`structural-cad-analyzer-audit`](https://github.com/serhanapak/structural-cad-analyzer-audit)
is a single-commit source snapshot from 28 November 2026, made for an
external code audit. It is kept for reference only and is superseded by this
repository.

## License

MIT (see `LICENSE`). Third-party components and their licenses (Qt/PySide6 under
LGPL-3.0, ezdxf, ACadSharp and CSUtilities under MIT) are listed in
`lisanslar/THIRD_PARTY_NOTICES.md`; the packaged program carries these texts.

## Acknowledgements

- **Elif İlayda Soylu** — A heartfelt thank you for her patience, belief in me, encouragement, and unwavering support throughout this journey.
- **Hasan Yücel** — For his independent Windows testing, detailed performance measurements, bug reports, and valuable technical feedback.
- **Oğuzhan Okur** — For generously providing access to Claude and supporting the development and technical improvement of Structural CAD Analyzer.
