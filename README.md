<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="gui/varliklar/sca/logo_dark.svg">
    <img src="gui/varliklar/sca/logo_light.svg" alt="SCA · Structural CAD Analyzer" width="180">
  </picture>
</p>

# Structural CAD Analyzer (SCA)

[![testler](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml/badge.svg)](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml)
[![DOI](https://img.shields.io/badge/DOI-10.6084%2Fm9.figshare.35325967-blue)](https://doi.org/10.6084/m9.figshare.35325967)

English | [Türkçe](README.tr.md)

> **Download for testers — pre-release builds.**
> Packages, SHA-256 files and a generated sample plan are on the
> [releases page](https://github.com/serhanapak/pafta_araci/releases)
> (latest published: v0.2.2-beta.2). Windows and Linux desktop field testing
> is incomplete; the Linux package needs glibc 2.43 or newer.
> Start with the short [tester guide](docs/beta_test_rehberi.md) (English and
> Turkish): installation, first run, known limitations and how to report a
> problem. The packages are not code-signed or notarized.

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
- **Source-file protection.** Current source rejects output paths pointing to
  the source drawing, including symbolic/hard links and case aliases on
  case-insensitive systems. This intentionally removes the older explicit
  in-place CLI/API mode; pass a different output path. SHA-256 checks protect
  source files in validation runs. The first Windows test release predates
  this change: use drawing copies and distinct outputs with that package.

## How it is validated

Software test counts are not accuracy. SCA is validated through the checks below. Real drawings come from practising offices
and are kept private (codes
`G01…`, `H01` are used in public files).

**1. Reference markings (three sheets, none independent).** No independent
engineer has validated SCA yet. All reference markings were made by the project
author, a civil engineering student, who is also the developer. Three kinds of
reference must be kept apart:

| Kind | Meaning | Sheets today |
|---|---|---|
| Independent reference | marked by someone other than the developer, without seeing SCA output | **0** |
| Developer-made reference | marked by the developer without seeing SCA output | H01 (vertical elements and the first 54 beam lines) |
| Output-derived reference | started from, or revised after seeing, SCA output | H01 beams (revised), P047 |

`H01` is a floor plan SCA had not been run on when it was marked; it shares the
layer standard of a development sheet. Measured with
[`tools/benchmark.py`](tools/benchmark.py):

| H01 measurement | Reference | Detected | TP | FP | FN |
|---|---|---|---|---|---|
| Vertical elements, raw marking (2026-12-06) | 43 | 38 | 38 | 0 | 5 |
| Beams, raw marking, engine of 2026-12-06 | 54 | 77 | 53 | 24 | 1 |
| Beams, raw marking, engine of 2026-12-11 | 54 | 83 | 53 | 30 | 1 |

Status of the five missed vertical marks (private record of 2026-12-11): two are
a duplicate mark at one point with no column or wall geometry nearby (reference
errors); **three have not been reviewed** and are counted neither as engine
misses nor as reference errors. The 38 remaining marks are all matched, with
38/38 column/wall classes agreeing with the section sizes written on the sheet.

Beams: the author looked at the 24 extra detections of 2026-12-06 in AutoCAD
and accepted all of them as beams or cantilevers. Counting them as reference
gives 77/0/1 for that engine; this figure is output-derived and cannot reveal
beams missed by both SCA and the marking. The single miss was later found to be
a duplicate reference line. The 2026-12-11 engine, with the layer selection of
that run, detects six more candidates (83); **those six have not been
reviewed**, so no precision is stated for the current engine.

P047, from another Turkish office, has 25/25 vertical and class matches and
beam TP/FP/FN 38/0/0 against its corrected reference (38/0/4 against the first
one). Its reference was started from SCA output and the sheet was used for
development: it is **not independent evidence of accuracy**.
These are results on single plans, not a general accuracy claim.
Original measurements and review bias are preserved in [audit §25–§28](docs/teknik_denetim_20261206.md).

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

**3. Initial regression on 21 real files (historical).** Changes were re-run on 21 drawings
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
shape is fixed by a JSON schema ([`docs/rapor_semasi_1.1.json`](docs/rapor_semasi_1.1.json)).

**5. Regression set of real drawings (128 files).** The set holds 128 files with
128 distinct contents (SHA-256) from about 26 project folders; five folders
hold 98 of them, so the files are not 128 independent samples. Three sheets
have a human reference and none has an independent one. It is a regression
record, not an accuracy test. Run as a new user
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

The table below preserves earlier measurements; it is not a new benchmark of the
current release. Later optimisations and their scope are recorded in audit §38–§44.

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

For the Windows test package and source installation on Windows, macOS or Linux,
see [installation](docs/kurulum.md) and the [tester guide](docs/beta_test_rehberi.md).
The Windows ZIP includes `SCA.exe`, its `_internal` folder, the DWG reader and
synthetic demos; Python and .NET are not needed for that package.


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

The interface, engine messages and user guides support **seven languages**:
Turkish (`tr`), English (`en`), German (`de`), French (`fr`), Italian (`it`),
Spanish (`es`) and Swedish (`sv`). Translations have not all been independently
reviewed by native-speaking engineers. The interface follows the system language;
change it under `View → Language / Dil`, or start with `pafta-gui --dil en`
or `SCA_DIL=de`. Language changes preserve the open drawing, view and region;
run analysis again to refresh results. CLI and JSON messages default to Turkish;
`SCA_MOTOR_DILI=en` (or another supported code) selects their language.
See the [terminology notes](docs/terim_sozlugu.md).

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

- The automatic scale suggestion from section labels (e.g. "S12 30/60") has
  three known weaknesses in this build. It does not read columns drawn at an
  angle, so such a plan gets no suggestion. It does not check for a second
  drawing scale: when enlarged details or a second plan outnumber the main
  plan, the scale of the larger group is suggested. Door and window tags
  written like section sizes ("P9 90/80") can be taken for column labels, and
  the window layer suggested as the column layer. The suggestion is never
  applied silently: check it against a dimension you know before accepting.
- Consistency warnings (development branch, not in a released build): SCA
  warns when the vertical elements form separate drawing groups, when one
  group repeats another at the same or another scale, and when a section
  label ("S12 30/60") disagrees with the drawn section. These are warnings
  only: nothing is removed from the count, and nobody has yet checked them by
  eye on real sheets. The label check stays silent unless most labels of the
  drawing can be read and agree with their sections; overlapping or slightly
  shifted duplicate columns are still counted twice without a warning.
- H01 and P047 were marked by the developer, partly after seeing SCA output
  (see “How it is validated”). No independent engineer has checked any sheet.
  General accuracy is unmeasured.
- European support is experimental: no hand-checked European sheet exists yet.
  Mirrored TR and SV synthetic plans now pass the unit gate with unchanged
  answers; this does not establish accuracy on real European drawings.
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
- The beam end-contact list (`kanitlar.uc_destegi.kontur_temas_adaylari`,
  scope code `kontur_temas_kapsami: "KOLON_ROLU"`) searches only the outlines on
  the layers of the column role; wall-role layers are not searched. A wall
  missing from that list does not mean the beam end does not touch it (the
  wall's own record lists the beams whose axis meets its outline). A contact is
  a geometric observation, never a verified support.
- Unit and synthetic tests run on every push on Linux, Windows and macOS (Python
  3.14; 3.11 on Linux). Real-drawing analysis validation remains local to macOS.
  The first Windows manual check opened demos and, after retries, real drawings;
  real-drawing analysis was not tried and the opening issue remains unresolved.
  The DWG sidecar must be built per platform.

## Tests

Last committed release baseline (`f4ba46a`, 2026-12-08): **1534 passed,
4 deselected** locally. The Windows release build also passed its test and
packaged startup checks ([run](https://github.com/serhanapak/pafta_araci/actions/runs/48064359414)).
Current uncommitted pre-release work: **1660 passed, 1 failed, 4 deselected** (42.93 s);
the failure is the live macOS hardware probe, denied `sysctl`/`ps` access in the
agent sandbox. It was not skipped or weakened. See the [final verification log](docs/yayin_oncesi_son_dogrulama_20261208.md).
The current source also passed all **4 real-drawing metamorphic tests** in 321.70 s (preceding motor verification; no engine changes in this final packaging pass).
Test counts describe software checks, not engineering accuracy.


```bash
pytest              # unit, synthetic, demo, metamorphic and schema tests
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

## Code signing policy

[Code signing policy — preparation draft](CODE_SIGNING_POLICY.md).
SCA has **not been accepted** into the SignPath Foundation programme. The
published Windows prerelease is not signed through this integration; application
preparation must not be mistaken for a certificate or completed signing setup.

## Acknowledgements

- **Elif İlayda Soylu** — A heartfelt thank you for her patience, belief in me, encouragement, and unwavering support throughout this journey.
- **Hasan Yücel** — For his independent Windows testing, detailed performance measurements, bug reports, and valuable technical feedback.
- **Oğuzhan Okur** — For generously providing access to Claude and supporting the development and technical improvement of Structural CAD Analyzer.
