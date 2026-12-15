<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="gui/varliklar/sca/logo_dark.svg">
    <img src="gui/varliklar/sca/logo_light.svg" alt="SCA · Structural CAD Analyzer" width="180">
  </picture>
</p>

# Structural CAD Analyzer (SCA)

[![testler](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml/badge.svg)](https://github.com/serhanapak/pafta_araci/actions/workflows/testler.yml)
[![DOI](https://img.shields.io/badge/DOI-10.6084%2Fm9.figshare.35325967-blue)](https://doi.org/10.6084/m9.figshare.35325967)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

English | [Türkçe](README.tr.md)

SCA is an open-source desktop and command-line tool that reads a reinforced-concrete
**formwork plan** (DXF, or DWG through an optional reader) and turns its raw CAD
linework into a reviewable inventory of **columns, shear-wall candidates, beams and
grid axes**. Every result is traced back to the source entity that produced it, and
whatever the tool cannot establish is reported as uncertain instead of guessed.

> **SCA is a geometric pre-check, not structural design software.** It does not
> perform structural analysis, check code compliance or structural safety, and it
> does not replace the review and approval of a qualified engineer. Its TBDY 2018 /
> EN 1998-1 checks are conditional pre-screens on drawn geometry only.

**Contents:** [Problem](#the-engineering-problem) · [Features](#features) ·
[Screenshots](#screenshots) · [Input standard](#input-standard-beta-3) ·
[Requirements](#system-requirements) · [Installation](#installation) ·
[Quick start](#quick-start) · [Example](#example-plan-and-expected-output) ·
[WBLOCK guide](#preparing-a-file-in-autocad-wblock) · [Supported drawings](#supported-and-unsupported-drawings) ·
[Architecture](#engine-architecture) · [Benchmarks](#benchmarks) ·
[Limitations](#known-issues-and-limitations) · [Roadmap](#roadmap) ·
[Contributing](#contributing-and-reporting-bugs) · [Citation](#citation-and-academic-records) ·
[License](#license)

## The engineering problem

Structural offices exchange formwork plans as CAD files whose meaning lives in
conventions, not in data: a column is "a closed shape on a layer someone named
`KOLON`, `PEN3` or `PILARES`", a beam is "two parallel lines with a label such as
`K108 30/60` nearby". Checking such a drawing (how many columns, which beams frame
into which columns, whether a written section matches the drawn one) is done by eye
and is slow and error-prone. SCA reads the geometry, proposes the members with the
evidence behind each one, and leaves the decision to the engineer.

## Features

- **Columns and walls** from closed polylines, circles, line loops, hatch boundaries
  and block symbols, classified as column / wall candidate / borderline by section
  ratio, with the measured section.
- **Beams** from parallel boundary-line pairs; the source label (e.g. `K108 30/60`) is
  attached when it can be uniquely associated and its written width is cross-checked
  against the drawn width.
- **Column–beam network.** A beam candidate whose axis reaches no column cluster,
  directly or through other beams, is reported as uncertain (typical of section,
  rebar or joint-detail lines left in the file).
- **Grid axes** read from the source drawing; column-centre estimates are reported
  separately and never presented as source axes.
- **Units are a decision, not an assumption.** The `$INSUNITS` header and measured
  geometry are compared; on conflict or thin evidence the analysis stops and asks for
  an explicit unit, a two-point calibration, or confirmation of a scale read from the
  drawing's own section labels.
- **Real CAD structure:** nested `INSERT`s (up to 16 levels), `MINSERT` arrays,
  mirrored and rotated blocks, OCS/WCS transforms; each result keeps its `INSERT` chain.
- **Source protection.** The source drawing is never written; outputs go to a separate
  file, and output paths that resolve to the source (links, case aliases) are refused.
- **Seven interface languages** (en, tr, de, fr, it, es, sv); light and dark themes.
  Translations have not all been reviewed by native-speaking engineers.

## Screenshots

Real screenshots of the Beta 3 development build (offscreen Qt render, generated demo
plan, no private data).

![Empty window stating the Beta 3 input scope](docs/gorseller/beta3_kapsam_en.png)

*Before a file is opened, the window shows the upload warning: only one floor's
formwork plan.*

![Analysis of the generated Turkish demo formwork plan](docs/gorseller/beta3_demo_en.png)

*The generated demo plan `demo_TR.dxf` analysed as one plan: 18 columns, 2 wall
candidates and 31 beams, each row traced to its source entity.*

## Input standard (Beta 3)

> **Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.**

Preparing the input is the user's responsibility: export the floor you want to check from
AutoCAD into its own DWG/DXF file ([WBLOCK guide](#preparing-a-file-in-autocad-wblock)).
SCA cannot reliably recognise or separate architectural plans, sections or details and
does not block them. Two limited checks exist and must not be relied on: a drawing with
room names and no structural member labels has all its candidates marked uncertain
(nothing is hidden), and a whole-drawing analysis that does not look like a formwork plan
stops with the scope warning `KAPSAM_STATIK_KALIP_PLANI_DEGIL`. The same input warning is shown on the program's opening screen in all seven languages and at
the start of the user guide. Automatic separation of mixed sheets is not part of Beta 3.

## Supported file formats

| Format | Support |
|---|---|
| DXF (R12–R2018, ASCII/binary) | Read through [ezdxf](https://ezdxf.readthedocs.io/) |
| DWG | Read through the optional ACadSharp sidecar (bundled in the release packages; needs .NET 10 for source installs) |
| Output | Annotated copy (separate DXF) and a JSON report ([schema](docs/rapor_semasi_1.0.json)) |

## System requirements

| | Release package | From source |
|---|---|---|
| OS | Windows 10/11 x64, macOS on Apple Silicon, Linux x64 (glibc ≥ 2.43) | Windows, macOS, Linux |
| Python | not needed | 3.11 or newer (CI tests 3.14, and 3.11 on Linux) |
| .NET | not needed | .NET 10 SDK, only to build the DWG reader |
| Memory | Large DWG files (about 150k entities) peaked near 2 GB in local measurements; single-floor plans need far less | same |

The packages are **not code-signed** (Windows: no Authenticode; macOS: ad-hoc only, not
notarized). Verify the published SHA-256 before running them.

## Installation

**Release package.** Download the package for your system from the
[releases page](https://github.com/serhanapak/pafta_araci/releases) (the latest
pre-release is `v0.2.2-beta.2`; Beta 3 is in preparation), check its `.sha256` file,
unzip and run `SCA`. See the [tester guide](docs/beta_test_rehberi.md).

**From source (macOS / Linux):**

```sh
git clone https://github.com/serhanapak/pafta_araci.git
cd pafta_araci
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e '.[gui]'
.venv/bin/pafta-gui
```

**From source (Windows PowerShell):**

```powershell
git clone https://github.com/serhanapak/pafta_araci.git
cd pafta_araci
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -e ".[gui]"
.venv\Scripts\pafta-gui.exe
```

Linux may need the Qt system libraries
`libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3`. Building the DWG reader
from source is described in [installation](docs/kurulum.md) (Turkish).

## Quick start

**Desktop:** open a single-floor formwork plan (File → Open, or drag the file onto the
window), press **Whole drawing = one plan**, then accept or set the unit when asked.
Results appear in the table; **Next uncertain** (F3) steps through what needs review.

**Command line:**

```sh
# The file is one floor's formwork plan, geometry in centimetres
pafta-temizle plan.dxf result.dxf --birim cm --tek-plan --json

# DWG through the ACadSharp reader
pafta-temizle plan.dwg result.dxf --dwg-okuyucu acadsharp --birim cm --tek-plan

# Paper-scale drawing (e.g. a 1/50 plan drawn in metres): the run stops and names the
# scale stated by the drawing's own section labels; accept it explicitly
pafta-temizle plan.dwg result.dxf --dwg-okuyucu acadsharp --tek-plan --etiket-olcegi
```

**Python:**

```python
from pafta.kat import KatPaftasi

with KatPaftasi("plan.dxf", birim_zorla="cm", kapsam_onayli=True) as sheet:
    report = sheet.temizle("result.dxf")

for element in report.dikey_elemanlar:          # columns and walls
    print(element["sinif"], element["kisa_kenar"], element["uzun_kenar"], element["kaynak_handleleri"])
print(report.guvenilir_kiris_sayisi, "reliable beams,", report.belirsiz_kiris_sayisi, "uncertain")
```

## Example plan and expected output

Four generated formwork plans (Turkish, Italian, Spanish and Swedish drafting
conventions) ship with a known answer:

```sh
python ornek_pafta/demo/uret.py   # writes demo_TR.dxf, demo_IT.dxf, demo_ES.dxf, demo_SV.dxf
python ornek_pafta/demo/kos.py    # runs the engine and prints each result next to the known answer
```

Expected output (one line per plan; abridged):

```text
TR GT {'kolon': 18, 'perde': 2, 'kiris': 31} -> {'durum': 'TAMAM', 'kolon': 18, 'perde': 2, 'belirsiz_dikey': 0, 'kiris_guvenilir': 31, 'kiris_belirsiz': 0, ...}
IT GT {'kolon': 18, 'perde': 2, 'kiris': 31} -> {'durum': 'TAMAM', 'kolon': 18, 'perde': 2, 'belirsiz_dikey': 0, 'kiris_guvenilir': 31, 'kiris_belirsiz': 0, ...}
ES ... SV ...  (same counts)
```

`kolon` = columns, `perde` = wall candidates, `kiris_guvenilir` / `kiris_belirsiz` =
reliable / uncertain beams. The plans are clean generated drawings: they show
behaviour, not accuracy on real sheets.

## Preparing a file in AutoCAD (WBLOCK)

Work on a **copy** of the project file; SCA never changes its input, but the copy
keeps your original safe from accidental edits in AutoCAD.

1. Open the copy and zoom to the floor's formwork plan you want to check.
2. Type `WBLOCK` (or `W`) and press Enter. The **Write Block** dialog opens.
3. Under **Source**, choose **Objects**.
4. Under **Base point**, keep `0, 0, 0` so the plan keeps its original coordinates.
5. Under **Objects**, click **Select objects**, draw a window around the whole floor
   plan (columns, walls, beams, their labels and the grid axes; leave out sections,
   details, tables and the title block), press Enter, and keep **Retain** selected.
6. Under **Destination**, set the file name and folder; set **Insert units** to the
   unit the plan is drawn in (often centimetres in Turkish practice).
7. Press **OK**. Open the new file in SCA. To hand SCA a DXF instead, open the new file
   and use `SAVEAS` → *AutoCAD DXF*.

Labels drawn inside blocks and layer names are kept by WBLOCK; nothing needs renaming.

## Supported and unsupported drawings

| Supported in Beta 3 | Not supported in Beta 3 |
|---|---|
| One floor's reinforced-concrete formwork plan per file | Architectural floor plans |
| Columns as closed polylines, circles, line loops, hatches or blocks | Sections, elevations, rebar and joint details |
| Beams as parallel line pairs, with or without labels | Sheets holding several floors or several drawings |
| Model-space geometry, nested and mirrored blocks | XCLIP-clipped blocks, dynamic-block parameters |
| cm, mm, m geometry; paper-scale drawings with section labels | Curved or multi-loop hatch boundaries as element outlines |
| TR drafting conventions (validated); EN conventions (experimental) | Steel, timber or masonry structures |

## Engine architecture

```
DXF / DWG ──► reader (ezdxf; ACadSharp sidecar for DWG)
          ──► unit decision (header vs. measured geometry; stop on conflict)
          ──► region / container-block flattening (source-handle and INSERT-chain map)
          ──► columns & walls ──► beams (pairs, labels, context, column–beam network) ──► axes
          ──► report (JSON) + annotated copy (separate DXF)
```

| Module | Role |
|---|---|
| `pafta/kat.py` | Orchestration, unit and scope gates, report assembly |
| `pafta/bolge.py` | Region documents, nested-block flattening, handle provenance |
| `pafta/kolon.py`, `pafta/perde.py` | Vertical elements and wall candidates |
| `pafta/kiris.py`, `pafta/kiris_ag.py` | Beam pairing, label association, column–beam network |
| `pafta/aks.py` | Source grid axes and labels |
| `pafta/birim.py`, `pafta/kalibrasyon.py`, `pafta/etiket_olcek.py` | Unit evidence, calibration, scale from section labels |
| `gui/` | Desktop interface (PySide6) |
| `tools/benchmark.py` | Ground-truth matching: TP / FP / FN per element type |

Working principles: every reported element carries its source handle(s); uncertain
geometry is reported as uncertain rather than dropped or promoted; physical checks
run only when the unit and the drawing scope are established; no rule is tuned to a
particular drawing.

## Benchmarks

Software test counts are not accuracy. Three kinds of evidence are kept apart.

**1. Reproducible by anyone (generated plans).** `python ornek_pafta/demo/kos.py`:
4 plans × (18 columns, 2 walls, 31 beams), all found with 0 uncertain (output above).

**2. Real plans with a hand-marked reference (private drawings, numbers only).**
Measured with [`tools/benchmark.py`](tools/benchmark.py) on the current engine. Both
plans were also used during development, so these are **not** independent holdout
results and not a general accuracy figure.

| Plan | Element | Reference | TP | FP | FN |
|---|---|---|---|---|---|
| P047 (corrected reference) | columns + walls | 25 | 25 | 0 | 0 |
| P047 | reliable beams | 38 | 38 | 0 | 0 |
| H01 (raw reference) | columns + walls | 43 | 38 | 0 | 5 |
| H01 (raw reference) | reliable beams | 54 | 53 | 30 | 1 |

On H01 a later review found that the 5 missed marks are not vertical elements, and the
engineer accepted 24 of the beam "false positives" as real beams or cantilevers. That
review was informed by SCA output, so the raw figures are shown.

**3. Regression on 128 real drawings** (private, run one file at a time as a new user
would): 0 crashes, 0 source-file changes; every difference between engine versions is
inspected and explained before a change is kept. These are consistency checks, not
accuracy.

A separate benchmark built only from single-floor formwork plans with verified
references is being prepared for Beta 3; until it exists, no accuracy percentage is
published.

## Known issues and limitations

- **Accuracy on real drawings is not established in general.** Only two real plans
  have element-level references, both used during development.
- **Round columns drawn on another layer** than the rectangular columns, without a
  hatch, are missed (seen on a real Sta4CAD plan).
- **Beams at a column-less corner** (two beams meeting each other at the slab edge)
  can stay uncertain.
- **Mixed sheets** (plans with sections and details) produce many uncertain beam
  candidates and may count section shapes as columns; use one plan per file.
- **Scale suggestion from section labels** does not read columns drawn at an angle;
  door and window tags written like section sizes ("P9 90/80") can mislead it. It is
  never applied silently: confirm it against a known dimension.
- **European support is experimental**: no hand-checked European sheet exists.
- **Not supported:** XCLIP-clipped blocks, dynamic-block parameters, curved or
  multi-loop hatch boundaries as outlines.
- **Desktop packages** are tested by CI on Linux, Windows and macOS; real-drawing
  validation runs on macOS. Independent desktop field tests on Windows and Linux are
  still pending.

## Roadmap

| Release | Focus |
|---|---|
| v0.2.2-beta.3 (in preparation) | One-plan input standard; column, round/L-shaped column, beam and wall accuracy; column–beam and beam–beam connections; verified single-floor benchmark; documentation |
| Later | Automatic separation of mixed sheets; European reference drawings; performance and memory on very large DWG files; signed packages |

Detailed plan: [`docs/yol_haritasi.md`](docs/yol_haritasi.md) (Turkish).

## Contributing and reporting bugs

- **Bugs:** open an [issue](https://github.com/serhanapak/pafta_araci/issues) with the
  SCA version, operating system, what you expected and what you got. Attach the JSON
  report or a screenshot; **do not attach real project drawings** unless you own them
  and may share them. A minimal synthetic DXF that reproduces the problem is best.
- **Code:** fork, create a branch, run `pytest` (all tests must pass; tests are never
  weakened to make a change pass), and open a pull request describing the change and
  its evidence. Detection changes need a synthetic test and, where possible, a
  before/after comparison on real drawings.
- **Accuracy data:** if you can share a formwork plan with a hand-marked reference,
  see the [ground-truth guide](docs/ground_truth_rehberi.md) (Turkish).

## Citation and academic records

| Record | Link |
|---|---|
| DOI (Figshare software record) | [10.6084/m9.figshare.35325967](https://doi.org/10.6084/m9.figshare.35325967) |
| Author ORCID | [0009-0004-6143-4635](https://orcid.org/0009-0004-6143-4635) |
| Software Heritage archive | [swh:1:snp:9753581c6099ed0f675db4465e29d482586c62f7](https://archive.softwareheritage.org/swh:1:snp:9753581c6099ed0f675db4465e29d482586c62f7) |
| Citation metadata | [`CITATION.cff`](CITATION.cff), [`codemeta.json`](codemeta.json) |
| Project site | <https://serhanapak.github.io/pafta_araci/> |

Listed in (merged entries, verified): [awesome-digital-civil-engineering](https://github.com/Ayberkrk/awesome-digital-civil-engineering),
[Awesome-AECO](https://github.com/awesome-aeco/Awesome-AECO).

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
