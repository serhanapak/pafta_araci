# SCA independent engineering validation protocol

Draft for the project owner's review. Not frozen. Protocol version «PROTOKOL_SURUMU». Drafted 2026-12-16.

> SCA (Structural CAD Analyzer) is a geometric pre-check and inventory tool for reinforced-concrete (RC) formwork plans. It does not do structural design and does not replace an engineer's approval. This protocol measures how well SCA finds and classifies elements in drawings. It does not assess structures.

## 0. Document control

| Item | Value |
|---|---|
| Status | Draft. Binding only after it is frozen (§12). |
| Protocol version | «PROTOKOL_SURUMU» |
| SCA version under test | 0.2.2-beta.3. The tag, commit and archive SHA-256 are recorded at pre-registration. |
| Pre-registration record | «ON_KAYIT_YERI», SHA-256 «ON_KAYIT_SHA256» |
| Coordinator contact | «KOORDINATOR_ILETISIM» |
| Sources | `SCA_95_KALITE_HEDEFI_VE_YOL_HARITASI.md` (BH definition; cards K1–K4, K7, K9, K11, K12, K24, K36; critical path §7); README (input standard, known limitations); `docs/gt_formati.md`, `tools/gt_olc.py`, `testler/dogruluk/eslestirici.py` (reference format, scorer); `docs/dogrulama/*` on branch `gelistirme/uluslararasi` (data-set protocol, benchmark guide, evaluation form, time comparison). Differences from these: §16. |

## 1. Purpose and limits

Purpose: on plans that SCA's developers have never seen, measure how far SCA's element output agrees with a reference made independently by engineers, then publish the result as measured.

| The protocol can show | The protocol cannot show |
|---|---|
| Precision, recall and F1 for columns, walls and beams against an adjudicated human reference, with 95 % intervals | Whether a structure is safe, code-compliant or correctly designed |
| How often SCA marks an element uncertain instead of deciding | Accuracy on inputs outside the Beta 3 input standard (§3) |
| Whether SCA's unit and scale decisions and suggestions are right, and how often it gives one | Accuracy for offices, countries or drawing habits that are not in the sample |
| SCA run time per plan on a documented machine; marking effort | That the reference is "true". The reference is the adjudicated reading of the drawing as drawn. Drawing errors are not found. |
| Results for the frozen SCA version and settings | Results for any other version or setting |

Statistical limit: elements of one plan are not independent. Wilson intervals (§11.2) therefore look narrower than they really are. A plan-level bootstrap interval is reported beside them.

## 2. Definitions

| Term | Meaning in this protocol |
|---|---|
| BH (independent holdout) | As defined in the 95 document: at least 30 single-floor RC formwork plans from at least 10 different offices; for an EU claim, in addition at least 10 plans from at least 2 EU countries. Never seen in development, and SCA is not tuned on them. Run once per release; the result is published as it is. The reference is made by at least 3 independent engineers who do not see SCA output. Each plan is marked by two people, Cohen's κ ≥ 0.80, and a third person settles disagreements. Format `sca-gt/1`; P/R/F1 per type with the Wilson 95 % lower bound. |
| Plan | One file holding the RC formwork plan of one floor (§3). |
| Element | One column, one wall, or one beam span (§7.2). |
| Reference (GT) | The final, adjudicated marking of a plan in `sca-gt/1` format. |
| Marker | Independent engineer who marks plans (§4). |
| Adjudicator | Independent engineer who settles disagreements between the two markers. |
| Coordinator | External person who runs the study and runs SCA. |
| Development data | Any drawing a developer has seen or used, including the 128-sheet regression set and drawings with codes such as P047 or H01. |
| `kesin` pass | Scoring without SCA's uncertain output: vertical classes containing `BELIRSIZ` and beams with confidence `BELIRSIZ` are left out. |
| `tum_adaylar` pass | Scoring with all SCA output. |
| TP, FP, FN | Matched pair; SCA element with no reference partner; reference element with no SCA partner (§10). |

## 3. Beta 3 input standard

The README states the input standard:

- EN: "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results."
- TR: "Lütfen yalnızca tek kata ait betonarme kalıp planını yükleyiniz. Mimari planların, kesitlerin, donatı detaylarının veya karma paftaların yüklenmesi hatalı analiz sonuçlarına neden olabilir."

Rules for this protocol:

1. One file = one floor = one plan (roadmap criterion D2). The office cuts the file from its drawing with WBLOCK, following the README steps.
2. Formats: DXF R12–R2018, or DWG read through the reader bundled with SCA.
3. The README says SCA cannot reliably recognise or separate architectural plans, sections or details and does not block them (its two limited checks are not to be relied on). Files outside the standard are therefore removed before the run (§5.3). This protocol does not measure how SCA handles them; the out-of-scope corpus of card K8 is a separate study (§17, D12).

## 4. Roles and independence

| Role | Number | Tasks | Independence criteria | May see |
|---|---|---|---|---|
| Coordinator | 1 (+ 1 deputy) | recruits, collects consent, selects plans, assigns markers, locks references, runs SCA, scores, writes the report | has never contributed to SCA (code, documents, test data, reference marking for development, design decisions); is not a marker or adjudicator | everything; keeps the code key |
| Marker | at least 3 in total; K24: from at least 2 offices, ideally at least 1 from the EU | marks plans blind (§7) | has never contributed to SCA; has not seen SCA output for any sample plan; does not mark a plan they drew or checked professionally; declares earlier SCA use and any conflict of interest | assigned plans, marking instructions |
| Adjudicator | at least 1 | settles disagreements (§8) | as for markers; is not one of the two markers of that plan | the plan and both markings |
| Data owner (office) | 1 per office | supplies plans, signs consent, chooses mode A or B (§6) | none | its own plans |
| Independent signer | 1 | signs the result report (K1: "signed by an engineer who has not contributed to the project") | has never contributed to SCA | the report and the data needed to check it |
| Developers, including the project owner | none | no task during the study | not applicable | only the published aggregate report (§13) |

Every marker and adjudicator signs an independence declaration (Appendix B.2).

## 5. Sample

### 5.1 Size and composition

| Quantity | Minimum | Source |
|---|---|---|
| Plans | 30 | 95 document (BH) |
| Offices needed to run | 2 | Beta 3 task definition |
| Offices for the label "BH complete" | 10 | 95 document (BH, K24) |
| EU subset for any EU claim | 10 plans from at least 2 EU countries | 95 document (BH, K36) |
| Plans per office, maximum | «OFIS_BASINA_AZAMI_PLAN» (proposed: 3) | proposal of this draft |
| Plans per project, maximum | 1 | proposal: repeated typical floors add no new information |

A run with fewer than 10 offices is still carried out and published, with the label "BH incomplete (offices < 10)". No card target is claimed from it.

Element minimums from the 95 document for judging card targets: 1,000 vertical elements (K1); 50 each of rectangular, round and L/T/U sections (K1); 1,500 beams (K2); 300 walls (K3); 100 irregular sections (K4). Thirty plans will usually not reach these numbers.

Stopping rule: plans are added in batches, in the pre-registered random order (§5.4), until every minimum is reached in the references or «AZAMI_PLAN» plans have been marked. The counts come from the references, which are made before SCA is run, so the rule does not depend on SCA results. A target whose minimum is not reached is reported as "not evaluable".

### 5.2 Inclusion

1. Single-floor RC formwork plan from real practice, not drawn for the test and not synthetic.
2. Meets §3. The DXF or DWG opens in the coordinator's CAD program.
3. The office has given written consent (Appendix B.1).
4. The building is in Turkey or in a European country. The country is recorded as an ISO 3166 code.
5. The markers can establish the true unit and scale (dimension text compared with drawn size).

### 5.3 Exclusion

Every exclusion is logged with its code.

| Code | Reason |
|---|---|
| X1 | Not a single-floor formwork plan: architectural plan, section, elevation, rebar or detail sheet, mixed sheet, several floors in one file |
| X2 | Foundation or setting-out (aplikasyon) plan (proposal; §17, D8) |
| X3 | Not reinforced concrete (steel, timber, masonry) |
| X4 | Seen in development: part of the 128-sheet regression set, has a development code (P…, G…, H…, T…, E…), was ever sent to a developer, or belongs to a project with such a plan |
| X5 | Consent missing or withdrawn |
| X6 | File cannot be read by CAD software, or true unit and scale cannot be established |
| X7 | Identifying text that cannot be removed without editing the plan (mode B only; §6.3) |

Drawing technique is not a reason to exclude. Plans with XCLIP, dynamic blocks, curved or multi-loop hatch outlines, pen-layer drawing or unlabelled elements stay in. The coordinator records these features per plan.

### 5.4 Selection

1. Offices send candidate plans only to the coordinator.
2. The coordinator lists eligible plans per office (plan code, office code, country, file type, size). Plans are not opened in SCA.
3. The list is sorted by file SHA-256 and shuffled with Python `random.Random(«TOHUM»).shuffle`. The seed is published in the pre-registration.
4. Plans are taken in that order, keeping the per-office and per-project limits, until the batch is full.
5. The selection list (codes and SHA-256 values) is frozen before marking starts.
6. A plan found ineligible during marking is excluded with its code and replaced by the next plan in the order. The log is published as counts per code.

## 6. Privacy and consent

### 6.1 Modes

| | Mode A: on site | Mode B: anonymised copy |
|---|---|---|
| Where the plan stays | on the office's machine or storage | encrypted storage of the coordinator, «SAKLAMA_YERI» |
| Who works on it | coordinator and markers, on site or through the office's remote access | coordinator, markers, adjudicator |
| What leaves the office | per-plan count tables (TP, FP, FN, decisions, times) | an anonymised plan copy, under a written agreement |
| When to choose | the plan may not leave the office, or identifying text cannot be removed | the office agrees to share a copy |

### 6.2 Codes

- Plans B001…, offices O01…, markers M1…, adjudicators A1…, countries ISO 3166 alpha-2.
- Codes are never derived from real names.
- Only the coordinator keeps the key (code ↔ identity), encrypted. It is deleted at the end of the retention period «SAKLAMA_SURESI».

### 6.3 Anonymising a copy (mode B)

1. Leave out the title block, project name, address, parcel number, client, office name, logo, signatures and stamps by not selecting them in WBLOCK.
2. Do not rename layers, edit labels, move, scale, rotate or explode anything, and do not change units. SCA reads layer names, labels and geometry, so any edit changes what is tested.
3. If identifying text remains inside the plan (labels, layer names, block names), use mode A or exclude the plan (X7).

### 6.4 Publication

| May be published, if the consent allows | Never published |
|---|---|
| codes, counts, metrics, intervals; element sizes in cm; source handles; protocol and SCA versions; exclusion counts | drawing files; images or screenshots of plans; coordinates; free text from drawings; names of persons, offices, projects or clients; addresses; parcel numbers; file names and paths |

- A person reads every report before it is published.
- Consent can be withdrawn. Before results are frozen, the plan is removed and counted under X5. After publication, the files are deleted and the published aggregates stay.
- The consent outline (Appendix B) follows GDPR and KVKK principles. It is not legal advice; the office's own legal advice prevails.

## 7. Blind marking

### 7.1 What markers receive and what they must not do

- They receive: the plan file (or on-site access), the marking instructions (Appendix A), the marking log and the CSV template.
- They must not: open any sample plan in SCA; look at any SCA output for the sample; discuss plans with other markers or with developers; use AI assistants or other online services with the plans.

### 7.2 What counts as an element

| Element | Counts | Does not count |
|---|---|---|
| Column | vertical RC member cut by this floor's plan whose section is not a wall under §7.3; any section: rectangular, round, L, T, U or other | outlines of members of other floors drawn for reference; architectural columns; steel posts |
| Wall | vertical RC member cut by the plan whose section is a wall under §7.3; core walls included | masonry or infill walls; parapets; architectural walls |
| Beam | each span of an RC beam of this floor: frame beams, secondary beams, hidden (flat) beams within the slab depth, cantilever beams, inclined beams, edge beams | ribs and joists of ribbed or waffle slabs; slab edges without a beam; dimension lines; axes; lintels not drawn as beams |

Element boundaries:

1. Vertical elements: one connected section is one element, even when the drawing builds it from several touching outlines (for example a wall with its end columns drawn separately). If the drawing labels the parts separately, still mark one element and list all labels.
2. Beam span: from support face to support face (clear span), or to the free end of a cantilever. Supports are columns, walls and beams that carry the beam. A beam is not split where another beam frames into it (proposal; §17, D5).
3. An item whose nature the marker cannot decide is marked "do not score" (layer GT_DISI) with a reason. Use this rarely.

### 7.3 Class rule: wall or column

| Section | Rule | `sinif_dayanagi` |
|---|---|---|
| Rectangular | Long side / short side. Plans from Turkey (TBDY 2018, 7.6.1.2 as cited in the SCA documentation): ratio ≥ 6 → wall, otherwise column. Plans from Europe (EN 1998-1:2004, 5.1.2): ratio > 4 → wall, otherwise column. The code is the one pre-registered for the plan's country, which is also the profile SCA is run with. | KOD_ORANI |
| Round | column | KOD_ORANI |
| L, T, U, other | engineering judgement from the drawing (designation, arm proportions, structural role); the reason is written in the marking log | MUHENDIS_YARGISI |

- If the drawing designates a rectangular element differently from the ratio rule (for example label "P" at ratio 5), the ratio rule decides. The label is recorded, and these cases are analysed separately.
- Markers do not apply SCA's internal rules (for example its arm rule for L/T/U sections or its borderline band). They apply the code definition and their own judgement.

### 7.4 Capture methods

Option 1 (preferred): layers in a copy of the plan in AutoCAD. Option 2: a CSV file. Both are converted to `sca-gt/1` by the conversion tool (§17, T1). Step-by-step instructions: Appendix A.

Option 1 layers:

| Layer | Entity | Content |
|---|---|---|
| GT_KOLON | closed polyline tracing the section; CIRCLE for round sections | one per column |
| GT_PERDE | closed polyline tracing the section | one per wall |
| GT_KIRIS | LINE along the beam centreline over the clear span | one per beam span |
| GT_DISI | closed polyline around the item | one per "do not score" item |

From each outline the tool computes: centre (area centroid); short and long side (sides of the minimum-area enclosing rectangle; diameter for circles); direction of the long side; section shape (rectangle, circle, L/T/U, other); and, for rectangles, the ratio class as a check against the layer.

Option 2 CSV schema: UTF-8; delimiter `;`; decimal separator `.` or `,`; no thousands separator; coordinates in drawing units, world coordinate system (WCS).

| Column | Values | Required for | Meaning |
|---|---|---|---|
| `plan` | text | all | plan code (B001) |
| `isaretleyen` | text | all | marker code (M1) |
| `id` | text | all | unique within the plan (K1, P1, B1, D1) |
| `tur` | KOLON, PERDE, KIRIS, DISI | all | element type; DISI = do not score |
| `kesit_bicimi` | DIKDORTGEN, DAIRE, L, T, U, DIGER | KOLON, PERDE | section shape |
| `x`, `y` | number | KOLON, PERDE, DISI | centre (area centroid); for DISI the centre of a circular region |
| `kisa_cm`, `uzun_cm` | number | KOLON, PERDE | short and long side in cm; diameter in both for round sections |
| `yon_derece` | 0–180 | optional | direction of the long side |
| `x1`, `y1`, `x2`, `y2` | number | KIRIS | ends of the centreline over the clear span |
| `yaricap_cm` | number | DISI | radius of the region |
| `sinif_dayanagi` | KOD_ORANI, MUHENDIS_YARGISI | KOLON, PERDE | basis of the class |
| `etiket` | text | optional | label(s) in the drawing; several separated by `+` |
| `gerekce` | text | DISI | reason for "do not score" |
| `not` | text | optional | note; no names |

Unit record (marking log, both options): drawing unit (mm, cm, m); paper scale (1/1, 1/50, …); `cizim_birimi_per_cm` = drawing units per real centimetre (cm drawing 1, mm drawing 10, m drawing 0.01; a 1/50 paper-scale drawing in mm 0.2); the evidence (two elements: labelled size and measured size).

### 7.5 Reference file format `sca-gt/1`

Fields required by `tools/gt_olc.py` today:

| Field | Value |
|---|---|
| `sema` | `"sca-gt/1"` |
| `pafta_sha256` | SHA-256 of the plan file that SCA analyses |
| `cizim_birimi_per_cm` | positive number |
| `isaretleyen` | `rol` required (for example `"BAGIMSIZ_MUHENDIS"`); `anonim_kimlik` = marker code |
| `dogrulama_durumu` | `"INSAN_DOGRULADI"` for the adjudicated reference; `"INSAN_ISARETLEDI_DOGRULANMADI"` for a single marking |
| `motor_ciktisi_goruldu` | `false`. A reference with `true` is not used. |
| `kaynak_turu` | `"INSAN"` |
| `elemanlar[]` | `id` (unique) and `tur` (`KOLON`, `PERDE`, `KIRIS`; `AKS` is not used here). KOLON and PERDE: `merkez` [x, y], `kisa_cm`, `uzun_cm`; optional `yon_derece`, `etiket`. KIRIS: `eksen` [[x0, y0], [x1, y1]]; optional `genislik_cm`. |

Proposed extensions. `gt_olc.py` ignores unknown fields today, so each one needs tool support before freeze:

| Field | Values | Used for |
|---|---|---|
| `kesit_bicimi` (per element) | DIKDORTGEN, DAIRE, L, T, U, DIGER | per-shape metrics (K1, K4) |
| `sinif_dayanagi` (per element) | KOD_ORANI, MUHENDIS_YARGISI | class analysis |
| `degerlendirme_disi` (top level) | list of regions (polygon or circle) with `gerekce` | "do not score" handling |
| `olcek` (top level) | `birim` (mm, cm, m) and `kagit_olcegi` (for example "1/50") | unit and scale table (K7) |
| `plan_kodu`, `protokol_surumu`, `yonetmelik` (top level) | text | traceability |

## 8. Double marking and adjudication

1. The coordinator assigns two markers to each plan. Pairs rotate so that every marker works with every other marker. Markers are not told who the other marker is.
2. The two markings are matched with the gates of §10. Vertical elements: centre distance ≤ min(10 cm, smaller short side / 2), type-agnostic. Beams: 2°, 10 cm, 50 %. One-to-one.
3. Agreement is computed per plan and pooled:
   - Detection: positive specific agreement PSA = 2a / (2a + b + c), separately for vertical elements and beams. a = matched pairs; b, c = elements marked by only one marker. Reported, no threshold.
   - Class: Cohen's κ on matched vertical pairs (column or wall), κ = (p_o − p_e) / (1 − p_e). The 95 document's κ ≥ 0.80 is applied here. Observed agreement and the 2×2 table are reported with κ, because κ falls when walls are rare. Example: 200 matched pairs, 180 both column, 13 both wall, 7 disagreements (4 + 3): observed agreement 0.965, κ = 0.77.
   - Shape: κ on matched vertical pairs (rectangle, round, L/T/U, other); reported.
   - Unit and scale: `cizim_birimi_per_cm` must be equal.
   - Why κ is not used for detection: there are no true negatives (no list of "non-elements"). If detection is forced into a 2×2 table with an empty "neither" cell, κ is negative even when 95 of 100 marks agree (κ = −0.05). This is a clarification of the 95 document and must be confirmed at freeze (§17, D2b).
4. Every disagreement goes to the adjudicator: element marked by one marker only; class difference; shape difference; unit difference; different beam split; size difference over 2 cm or 5 % (proposal). The adjudicator sees the plan and both markings, never SCA output. Decision: M1, M2, new mark, or do not score, with a reason code (Appendix C).
5. Final reference: an agreed element takes the mean of the two positions (centres; beam end points after ordering) and the mean sizes. An adjudicated element takes the adjudicator's decision.
6. If pooled class κ is below 0.80: the coordinator issues a dated written clarification of the marking rules (protocol amendment); both markers re-mark the class of the affected elements; both κ values are reported. If κ stays below 0.80, the run is labelled "BH incomplete (κ)".
7. Reference lock: before SCA is run, the coordinator computes the SHA-256 of each final reference file and deposits the list (plan code, plan SHA-256, reference SHA-256) as an addendum to the pre-registration (§12).
8. After the run, the locked reference is not changed for the primary result. A secondary "after review" result may be reported: the adjudicator reviews only the disagreements between SCA and the reference, with reasons. Review after seeing tool output tends to favour the tool, so the primary result stays primary.

## 9. Running SCA

The coordinator runs SCA after the reference lock, on a machine that has never been used for SCA development.

Frozen configuration (recorded in the pre-registration):

| Item | Value |
|---|---|
| SCA | release 0.2.2-beta.3: tag, commit hash, SHA-256 of the source archive |
| Installation | clean virtual environment installed from the source archive; Python version recorded |
| Machine | «REFERANS_MAKINE»: processor, RAM, operating system and build, power setting |
| Interface | command line `pafta-temizle`. The window has no export of the full JSON report. |
| Design code profile | `TBDY2018` for plans from Turkey; `EN1998-1` for plans from Europe |
| DWG | `--dwg-okuyucu acadsharp`. If this installation cannot read DWG, see §17, D11. |

Floating-point results can differ in the last bit between platforms, so borderline decisions can differ. The platform is part of the frozen configuration.

Run A, the decision run, for every plan (European plans: `--yonetmelik EN1998-1`; DWG: add `--dwg-okuyucu acadsharp`; never `--birim`):

```
pafta-temizle B001.dxf B001.analysis.dxf --tek-plan --json --yonetmelik TBDY2018 > B001.report.json 2> B001.stderr.txt
```

Outcome of Run A:

| Outcome | Meaning |
|---|---|
| AUTO | report written; SCA chose the unit and scale itself |
| STOP_SUGGESTION | SCA stopped because the unit is uncertain and printed a whole-plan scale suggestion |
| STOP_NO_SUGGESTION | SCA stopped without a whole-plan suggestion (region suggestions are recorded but not used) |
| ERROR | any other failure. A crash is a result, not a reason to run again. |

Also recorded: scope findings on these in-scope plans (`KAPSAM_STATIK_KALIP_PLANI_DEGIL`, `KAPSAM_DOGRULANMADI`).

Run B, only when Run A stopped or its automatic scale differs from the reference:

| Situation | Run B |
|---|---|
| SCA's suggestion equals the reference scale | Run A command plus `--etiket-olcegi` (accepts the suggestion, as a user would) |
| Otherwise, the reference is plain mm, cm or m at full size | Run A command plus `--birim <reference unit>` |
| Neither | no Run B. Element metrics for this plan are NOT MEASURED (code SCALE_NOT_SUPPLIABLE); the plan stays in the scale table. |

Recorded per plan (Appendix E): commands, exit codes, error text, SHA-256 of report and output DXF, wall-clock time, SHA-256 of the plan before and after. The plan SHA-256 must not change; a change is a critical finding.

Timing: wall-clock time of each run, measured by the shell. For K12, Run A is repeated twice more for timing only and the median of three is used. The element lists of the three reports must be identical; a difference is reported as a finding. Only the first run is scored.

No other repeats. A failure unrelated to SCA (power loss, full disk) allows one logged repeat.

## 10. Matching rules (SCA output against the reference)

Scorer: `tools/gt_olc.py` with `testler/dogruluk/eslestirici.py` at the frozen commit. Drawing distances are converted to centimetres with the reference's `cizim_birimi_per_cm`.

| | Vertical elements (columns, walls) | Beams |
|---|---|---|
| A pair is allowed when | the distance between SCA's centre and the reference centre ≤ min(10 cm, reference short side / 2) | direction difference ≤ 2°; both ends of SCA's beam axis lie within 10 cm (perpendicular) of the reference axis line; SCA's axis covers ≥ 50 % of the reference clear span |
| Size-relative part | half the short side, which decides for sections thinner than 20 cm | coverage measured against the span |
| Cost | centre distance | mean perpendicular offset |
| Class | Matching is type-agnostic. A pair is a TP of the reference type only if SCA's class is that type (KOLON → column, PERDE_ADAYI → wall). Otherwise it is an FN of the reference type and an FP of SCA's class. | every SCA beam candidate is a detection in `tum_adaylar`; candidates with confidence `BELIRSIZ` are removed in `kesin` |
| Assignment | one-to-one, Hungarian method: the largest number of pairs, then the smallest total cost | same |

Counting:

- TP = pairs counted for a type; FP = SCA elements not in a TP pair; FN = reference elements not in a TP pair.
- A second SCA detection of the same element is an FP.
- `kesin` removes, before matching, vertical output whose class contains `BELIRSIZ` (`SINIRDA_BELIRSIZ`, `BELIRSIZ`) and beams with confidence `BELIRSIZ`. `tum_adaylar` keeps everything.
- Do-not-score regions (proposal; needs tool support): SCA elements whose centre (beams: midpoint) lies inside a GT_DISI region, and reference elements inside it, are removed before matching.

`tools/benchmark.py` is a different scorer (layer reference, matching protocol 2: 5°, max(width, 30 cm), point inside the outline or within 15 cm, type-agnostic). Its results are never mixed with results of this protocol.

## 11. Metrics

### 11.1 Definitions

| Metric | Formula | Reported when undefined |
|---|---|---|
| Precision P | TP / (TP + FP) | `TESPIT_YOK` |
| Recall R | TP / (TP + FN) | `REFERANS_ELEMANI_YOK` |
| F1 | 2TP / (2TP + FP + FN) | `TESPIT_VE_REFERANS_ELEMANI_YOK` |

An undefined value is reported as its code, never as 0. A 0 is a measured zero.

### 11.2 Wilson 95 % score interval

For x successes in n trials (P: x = TP, n = TP + FP; R: x = TP, n = TP + FN):

```
p        = x / n
z        = 1.959964
centre   = (p + z²/(2n)) / (1 + z²/n)
half     = z / (1 + z²/n) × √( p(1 − p)/n + z²/(4n²) )
interval = [centre − half, centre + half]
```

Examples (computed for this draft): 95/100 → 0.888–0.979; 990/1000 → 0.982–0.995; 1000/1000 → 0.996–1.000; 25/25 → 0.867–1.000.

- F1 has no Wilson interval; its bootstrap interval is reported.
- Plan-level bootstrap (sensitivity analysis, pre-registered): 10,000 resamples of plans with replacement, seed «TOHUM», percentile 95 % interval, for P, R and F1.
- Card comparisons use the Wilson lower bound, as the 95 document defines. The bootstrap interval is shown beside it.

### 11.3 Metric list

| No | Metric | Pass | Card (95 document) |
|---|---|---|---|
| M1 | P, R, F1 for KOLON, PERDE, KIRIS, strict class | `kesin` (primary), `tum_adaylar` | K1–K3, K8, K9 |
| M2 | Vertical detection P and R, type-agnostic (any SCA vertical class) | `kesin`, `tum_adaylar` | K1, K8, K9 |
| M3 | Class accuracy: share of matched vertical pairs with a definite SCA class (KOLON or PERDE_ADAYI) whose class equals the reference | not applicable | K1 |
| M4 | Wall/column confusion: matched pairs whose definite class is the other type / matched pairs | not applicable | K3 |
| M5 | Uncertain rate: vertical output with a `BELIRSIZ` class / all vertical output; beams with confidence `BELIRSIZ` / all beam candidates; share of uncertain items that carry a reason | `tum_adaylar` | K2, K9 |
| M6 | Recall and correct-class rate per shape: rectangle, round, L/T/U, other | `kesin` | K1, K4 |
| M7 | Pooled precision of all `kesin` output | `kesin` | K11 (interpretation; §17, D7) |
| M8 | Unit and scale decisions (§11.4) | not applicable | K7 |
| M9 | SCA time per plan; marking and adjudication time per plan | not applicable | K12 |
| M10 | Position and size errors of TP pairs in cm, as printed by `gt_olc.py` | `kesin` | none |

M1 is also reported per plan, per office and per country.

### 11.4 Unit and scale decisions

| Outcome | Definition | Counts as |
|---|---|---|
| AUTO_CORRECT | SCA decided by itself; scale equals the reference | correct decision |
| AUTO_WRONG | SCA decided by itself; scale differs from the reference | wrong decision (critical) |
| SUGGESTION_CORRECT | SCA stopped and suggested the reference scale | correct suggestion |
| SUGGESTION_WRONG | SCA stopped and suggested another scale | wrong suggestion |
| STOP_NO_SUGGESTION | SCA stopped without a whole-plan suggestion | no coverage |
| ERROR | run failed | no coverage |

Reported:

- counts per outcome;
- wrong = AUTO_WRONG + SUGGESTION_WRONG (K7 target: 0);
- accuracy where a decision or suggestion was given (K7 target: 100 %);
- coverage = (decisions + suggestions) / plans (K7: at least 80 %, reported separately).

Two scales are equal when their `cizim_birimi_per_cm` values agree within 0.1 % (proposal).

### 11.5 Time

- SCA: wall-clock seconds per plan (Run A; median of three for K12); median, 90th percentile and maximum over plans; machine «REFERANS_MAKINE».
- Marking: minutes per plan per marker, from the marking log. Adjudication: minutes per plan.
- Manual-versus-SCA time has its own protocol (`docs/dogrulama/zaman_karsilastirma_protokolu.md`) and is not measured here.

## 12. Pre-registration

Before plan selection, the coordinator deposits in «ON_KAYIT_YERI» (with a time stamp; publicly readable after the run):

1. This protocol in its final text, with its SHA-256 «ON_KAYIT_SHA256».
2. SCA release (tag, commit, archive SHA-256), Python version, machine, commands, design code profiles.
3. Scorer and conversion tools: commit and SHA-256 of each file; the thresholds of §10.
4. Analysis plan: the metrics of §11, primary and secondary passes, bootstrap seed, subgroups, card mapping.
5. Sampling: eligibility, limits, seed «TOHUM», stopping rule, «AZAMI_PLAN», exclusion codes.

Before the SCA run: an addendum with the reference lock (§8, step 7).

Rules:

1. One run per release. No repeat to obtain a better result.
2. Within this release, no change to SCA, settings, tools or rules after any holdout result has been seen.
3. Amendments before the run are dated, give a reason and are deposited before the run. After the run there are no amendments for this run.
4. Every deviation is listed in the report.

## 13. Leakage prevention

1. Holdout files, references and per-plan outputs are never placed on a developer machine, in any repository (public or private), issue tracker, CI system, shared drive used by developers, or online service including AI assistants. The only exception is the storage named in the consent.
2. The coordinator runs SCA. Developers never run SCA on holdout plans.
3. Developers receive only the published aggregate report.
4. Error analysis reaches developers only as anonymised categories in words, with counts (for example "round column on a separate layer without hatch: missed, n = 4"). Never files, coordinates, images or handles of holdout plans.
5. Fixes are made and tested only on development or synthetic data.
6. A holdout set serves one release. Re-use for a later release is labelled "re-used holdout" and does not count as the independent repetition of K24.
7. Markers, adjudicators and offices do not discuss sample plans with developers before publication.
8. The coordinator keeps an access log of the storage.

## 14. Reporting

All results are published as measured, including failures and plans where SCA stopped or crashed. Templates: Appendix D.

The report contains:

1. Summary: SCA version, dates, numbers of plans, offices and countries; label (BH complete, or BH incomplete with the reason).
2. Deviations from the pre-registration.
3. Sample: flow from candidates through exclusions (by code) to scored plans; element counts by type and shape; drawing features.
4. Marker agreement: PSA, κ for class and shape, unit agreement, adjudications by reason.
5. Unit and scale table (§11.4).
6. Element metrics (tables D5–D8).
7. Times.
8. Card comparison (table D10): each relevant target copied unchanged from the 95 document, with the measured value and a status: met, not met, or not evaluable (element minimum not reached).
9. Limitations, at least those in §1.
10. Data statement: what is available and what is not (§6.4).
11. Signatures: coordinator and independent signer (K1).

## 15. Schedule and effort

| Step | Who | Duration | Effort |
|---|---|---|---|
| 1. Freeze protocol and tools (Beta 3) | project owner, coordinator | 2–4 weeks | tools T1–T5 (§17) |
| 2. Recruit coordinator, markers, adjudicator; office consent | project owner, coordinator | 4–12 weeks | K24: project-owner coordination 3–5 weeks in total |
| 3. Selection | coordinator | 1 week | 1–2 days |
| 4. Double marking | markers | 2–4 weeks | 30–60 min per plan per marker (benchmark guide estimate for a medium plan): 30 plans × 2 markings = 30–60 engineer-hours |
| 5. Agreement and adjudication | coordinator, adjudicator | 1–2 weeks | assumption: 10–20 min per plan, 5–10 hours for 30 plans |
| 6. Reference lock, SCA run, scoring | coordinator | 2–3 days | 1–2 days |
| 7. Report and signature | coordinator, signer | 2–3 weeks | 3–5 days |
| Total calendar time | | 3–6 months (95 document, K24); the evaluation document estimates 2–4 months | |

Critical path (95 document §7):

1. Protocol frozen (Beta 3).
2. Engineers found.
3. Blind marking and adjudication.
4. First BH (Beta 4).
5. Error analysis; fixes only with development data.
6. Second BH and independent repetition (V1.0).
7. Method paper.

## 16. Differences from existing drafts

| Existing document | This protocol | Reason |
|---|---|---|
| `docs/dogrulama/benchmark_guide_en.md` and `tools/benchmark.py`: reference as points and lines on GT_DIKEY, GT_PERDE, GT_KIRIS, GT_BOLGE; matching protocol 2 (5°, max(width, 30 cm), point inside the outline or within 15 cm, type-agnostic) | `sca-gt/1` with the `gt_olc`/`eslestirici` gates (2°, 10 cm, min(10 cm, short side / 2), strict class); traced outlines on GT_KOLON, GT_PERDE, GT_KIRIS, GT_DISI | the 95 document names `sca-gt/1`; sizes and shapes are needed |
| benchmark manifest field `isaretleyen` (marker) | codes only | privacy |
| `docs/ground_truth_rehberi.md`: marking helper loaded with APPLOAD | standard AutoCAD commands only | offices may not allow add-ons; fewer steps |
| reference states after review (`referans_hatasi`, `dogrulanmis_ek`, …) | the locked reference is primary; review only as a secondary result | avoids bias from review after seeing SCA output |
| 95 document: Cohen's κ ≥ 0.80 for double marking | κ for class agreement; PSA for detection agreement | κ is not defined for detection without true negatives |
| Beta 3 task definition: at least 2 offices | at least 2 to run; at least 10 for "BH complete" | 95 document |
| `docs/dogrulama/veri_seti_protokolu.md` | adopted (consent, codes, publication rules, reading by a person before publication); adds mode A and the no-editing rule | not applicable |
| `docs/dogrulama/degerlendirme_formu.md` (reviewer form with Likert items) | separate tester form (`TESTER_EVALUATION_FORM.md`) | not applicable |
| `docs/dogrulama/zaman_karsilastirma_protokolu.md` | kept separate | not applicable |
| `docs/dogrulama/bulgu_inceleme_protokolu.md` | not reviewed for this draft | not applicable |

## 17. Open decisions and tools needed before freeze

Decisions:

| No | Decision | Proposal |
|---|---|---|
| D1 | Scorer and gates | `gt_olc`/`eslestirici` as in §10 |
| D2 | One connected section = one element | yes |
| D2b | κ for class agreement, PSA for detection agreement | yes |
| D3 | Class rule: code ratio for rectangles; judgement for L/T/U | yes |
| D4 | Centre of L/T/U sections: area centroid, or instead the gate "SCA centre inside the traced outline" | first check on development data which centre SCA uses in all paths (polyline, hatch, block) |
| D5 | Beam split where one beam frames into another | split only at supports |
| D6 | Pass used for card comparison | `kesin` for P and R; `tum_adaylar` shown beside it |
| D7 | K11 ↔ M7; "irregular" in K4 = L/T/U/other | confirm |
| D8 | Foundation and setting-out plans | exclude (X2) |
| D9 | European plans from non-EU countries in the EU subset | not counted for K36 |
| D10 | Per-office limit; «AZAMI_PLAN»; size tolerance for adjudication; scale tolerance | 3; «AZAMI_PLAN»; 2 cm or 5 %; 0.1 % |
| D11 | DWG plans when the installation cannot read DWG | save as DXF 2013 in AutoCAD before marking; the DXF becomes the plan file |
| D12 | Out-of-scope corpus for K8 (at least 98 % stopped) | separate study |
| D13 | K3 asks for written opinions of at least 2 independent engineers on the wall ratio band | ask the markers after the run; not part of the measured results |
| D14 | Retention period and storage | «SAKLAMA_SURESI», «SAKLAMA_YERI» |

Tools. None of these exists yet. Each is built and tested on development or synthetic data, then frozen by commit and SHA-256:

| No | Tool |
|---|---|
| T1 | Converter: GT layers in DXF, and CSV, to `sca-gt/1`, with checks (closed outlines, duplicates, ratio class against layer) |
| T2 | `gt_olc.py` extensions: `kesit_bicimi`, `degerlendirme_disi`, `sinif_dayanagi`; type-agnostic vertical pass (M2–M4); Wilson intervals; per-shape output; plan-level bootstrap |
| T3 | Inter-marker agreement script (§8: matching, PSA, κ, disagreement list for the adjudicator) |
| T4 | Unit and scale outcome extractor from report fields and stop messages (§11.4) |
| T5 | Coordinator run script: Run A and B, timing, SHA-256 before and after, run log (Appendix E) |

---

## Appendix A. Marking instructions for engineers

In an AutoCAD with a localized interface, type English command names with a leading underscore (for example `_BOUNDARY`).

### A.1 Before you start

1. You receive a plan code (for example B007), the plan file, this appendix, the marking log and the CSV template.
2. Work on a copy named with the plan and your code, for example `B007_M1.dwg`. Never change the original.
3. Do not open the plan in SCA. Do not look for SCA output. Do not discuss the plan with anyone except the coordinator.
4. Write the start time in the marking log.

### A.2 Unit and scale

1. Pick two elements that carry a size label (for example a column "40/40" and a beam "30/60").
2. Measure them with DIST or the Properties palette.
3. Write in the log: drawing unit, paper scale, `cizim_birimi_per_cm` and both measurements.

### A.3 Layers (option 1)

1. Create layers GT_KOLON, GT_PERDE, GT_KIRIS and GT_DISI (LAYER) in colours that are easy to see.
2. If axis, text or dimension lines cross the sections, freeze those layers (LAYFRZ). Thaw them when you finish.

### A.4 Columns and walls

1. Decide the class with §7.3. Rectangles: long side / short side ≥ 6 → wall for Turkey; > 4 → wall for Europe.
2. Make GT_KOLON or GT_PERDE the current layer.
3. BOUNDARY: object type Polyline; pick a point inside the section. Check that one closed polyline follows the whole section. If the area splits or the command fails, draw the outline with PLINE using endpoint snaps and close it with C.
4. Round sections: CIRCLE, centre snap on the drawn circle, same radius.
5. L, T, U and other sections: one closed outline around the whole connected section. Write the reason for the class in the log, with the location in words (for example "L-shaped section at axes C-4").
6. One outline per element. Do not trace members of other floors drawn for reference.

### A.5 Beams

1. Make GT_KIRIS the current layer.
2. For each span, draw a LINE from the midpoint of the beam end at one support face to the midpoint at the other support face (clear span). For a cantilever, draw to the free end.
3. Split at columns, walls and beams that carry the beam. Do not split where another beam frames into it.
4. Ribs and joists of ribbed slabs are not beams.

### A.6 Items you cannot decide

1. Make GT_DISI the current layer and draw a closed polyline around the item.
2. Write the reason in the log. Use this rarely.

### A.7 Finish

1. Check the counts per layer (QSELECT or the layer filter) against the labels in the drawing.
2. Save the copy.
3. WBLOCK: select only the objects on the four GT layers; base point 0,0,0; file `B007_M1_GT.dwg`. Open that file and save it as DXF (SAVEAS → AutoCAD 2013 DXF). It contains no drawing content.
4. Complete the marking log: end time, unit record, counts by type, class reasons for non-rectangular sections, unclear items, problems.
5. Send the GT file and the log to the coordinator only.

Option 2 (CSV): fill in the CSV template (§7.4) with the same rules. Read coordinates with ID or the Properties palette.

### A.8 Marking log

| Field | Entry |
|---|---|
| Plan code, marker code | |
| Start and end time; minutes of breaks | |
| Unit record (§A.2) | |
| Counts: columns, walls, beam spans, do-not-score items | |
| Non-rectangular sections: location in words, class, reason | |
| Unclear items: location in words, reason | |
| Problems with the file or the instructions | |
| Declaration | "I did not see SCA output for this plan." Date: |

## Appendix B. Consent outline

### B.1 Office (data owner)

1. Parties: the office (role of the signatory) and the coordinator.
2. Purpose: independent measurement of SCA's element recognition. Not an assessment of the office's designs.
3. Plans: number; mode A or B; how they are anonymised (§6.3).
4. Who sees the plans: coordinator, markers and adjudicator (by role). Not developers.
5. Storage: «SAKLAMA_YERI», encrypted, with an access log; retention «SAKLAMA_SURESI»; deletion confirmed in writing.
6. Publication: as in §6.4. The office is not named.
7. Withdrawal: as in §6.4.
8. Legal basis: GDPR and KVKK principles. Not legal advice; the office's own legal advice prevails.
9. Signature: role, date.

### B.2 Marker and adjudicator

1. Independence declaration (criteria of §4); earlier SCA use (none, as beta tester, other).
2. Plans are confidential; no copies besides the work copy; deletion at the end of the study.
3. No AI assistants or online services with the plans.
4. Compensation, if any: «UCRET».
5. Only role and code are published. A name appears in acknowledgements only with separate written permission.

## Appendix C. Adjudication log

| Plan | No | Type | Location in words | M1 | M2 | Decision | Reason | Note (no names) | Adjudicator | Date | Minutes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B007 | 1 | TESPIT_M1 | beam between axes B-2 and B-3 | beam span | none | M1 | ACIKLIK_KURALI | | A1 | | |

Codes (the same in all languages):

| Field | Codes |
|---|---|
| Type | TESPIT_M1 (marked by M1 only), TESPIT_M2, SINIF (class), BICIM (shape), BIRIM (unit), KIRIS_BOLME (beam split), BOYUT (size) |
| Decision | M1, M2, YENI (new mark), DISI (do not score) |
| Reason | KOD_ORANI (code ratio), CIZIM_TANIMI (drawing designation), SUREKLILIK (connected section), ACIKLIK_KURALI (span rule), BU_KAT_DEGIL (not this floor), TASIYICI_DEGIL (not structural), OKUNAKSIZ (illegible), DIGER (other) |

## Appendix D. Results tables

D1. Sample flow

| Candidates | X1 | X2 | X3 | X4 | X5 | X6 | X7 | Selected | Scored | NOT MEASURED |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

D2. Sample composition

| Country | Offices | Plans | Columns | Walls | Beam spans | Round | L/T/U | Other shapes | DWG / DXF |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

D3. Marker agreement

| Group | Pairs | PSA | Class κ (2×2 table) | Shape κ | Unit agreement | Adjudications |
|---|---|---|---|---|---|---|
| Vertical | | | | | | |
| Beams | | | not applicable | not applicable | | |

D4. Unit and scale

| AUTO_CORRECT | AUTO_WRONG | SUGGESTION_CORRECT | SUGGESTION_WRONG | STOP_NO_SUGGESTION | ERROR | Wrong total | Accuracy | Coverage |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

D5. Element metrics (M1)

| Type | Pass | Reference n | TP | FP | FN | P [Wilson 95 %] | R [Wilson 95 %] | F1 [bootstrap 95 %] |
|---|---|---|---|---|---|---|---|---|
| KOLON | kesin | | | | | | | |
| KOLON | tum_adaylar | | | | | | | |
| PERDE | kesin | | | | | | | |
| PERDE | tum_adaylar | | | | | | | |
| KIRIS | kesin | | | | | | | |
| KIRIS | tum_adaylar | | | | | | | |

D6. Vertical, type-agnostic (M2–M5)

| Pass | Detection P [Wilson] | Detection R [Wilson] | Class accuracy | Wall/column confusion | Uncertain rate | Uncertain items with a reason |
|---|---|---|---|---|---|---|
| | | | | | | |

D7. Per shape (M6)

| Shape | Reference n | Recall [Wilson] | Correct class [Wilson] |
|---|---|---|---|
| Rectangle | | | |
| Round | | | |
| L/T/U | | | |
| Other | | | |

D8. Per office and country (M1, `kesin`): rows = office or country code; columns = TP, FP, FN per type.

D9. Time

| Measure | Median | 90th percentile | Maximum | n |
|---|---|---|---|---|
| SCA seconds per plan | | | | |
| Marking minutes per plan | | | | |
| Adjudication minutes per plan | | | | |

D10. Card comparison

| Card | Target, copied unchanged from the 95 document | Measured value | Element minimum reached? | Status (met / not met / not evaluable) |
|---|---|---|---|---|
| K1 | | | | |

D11. Deviations from the pre-registration: date, what, why, effect.

## Appendix E. Run log (coordinator)

| Plan | File type | Profile | Run A command | Outcome | Suggestion | Run B command | Exit codes | Seconds (3 runs) | Plan SHA-256 before / after | Report SHA-256 | Output SHA-256 | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | |

---

## Placeholders in this document

| Placeholder | Meaning |
|---|---|
| «PROTOKOL_SURUMU» | protocol version at freeze |
| «ON_KAYIT_YERI» | where the pre-registration is deposited |
| «ON_KAYIT_SHA256» | SHA-256 of the frozen protocol |
| «KOORDINATOR_ILETISIM» | coordinator contact |
| «TOHUM» | random seed for selection and bootstrap |
| «OFIS_BASINA_AZAMI_PLAN» | plans per office, maximum (proposed 3) |
| «AZAMI_PLAN» | maximum number of plans under the stopping rule |
| «SAKLAMA_YERI» | encrypted storage for mode B |
| «SAKLAMA_SURESI» | retention period |
| «REFERANS_MAKINE» | documented machine for the SCA run |
| «UCRET» | compensation for markers, if any |
