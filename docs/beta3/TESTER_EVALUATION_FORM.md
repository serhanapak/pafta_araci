# SCA Beta 3 tester evaluation form

SCA version under test: 0.2.2-beta.3. Form draft of 2026-12-16.

> SCA (Structural CAD Analyzer) is a geometric pre-check and inventory tool for reinforced-concrete formwork plans. It does not do structural design and does not replace an engineer's approval.

## How to fill in this form

1. One form per person. Allow about 60–90 minutes for installation, tasks and questionnaire (estimate).
2. Keep a clock at hand. Start timing a task when you begin it. Stop when it is done or when you give up.
3. Use the quick-start guide only when you need it, and say so in the task table.
4. Never put real project drawings, screenshots of them, client or office names, parcel numbers or file paths in this form or its attachments.
5. Return the completed form to «FORM_TESLIM_ADRESI».

## 1. Participant

No name is needed.

| Question | Answer |
|---|---|
| Tester code (given by the coordinator) | |
| Role | ☐ structural engineer ☐ civil engineer, other field ☐ technician or draughtsperson ☐ academic ☐ student ☐ other: |
| Years of professional experience | ☐ under 2 ☐ 2–5 ☐ 6–10 ☐ over 10 |
| RC formwork plans you draw or check per month | ☐ 0 ☐ 1–5 ☐ 6–20 ☐ over 20 |
| Country where you practise | |
| CAD program you use daily | |
| Earlier use of SCA | ☐ never ☐ an earlier beta ☐ I contributed to SCA (code, documents, test data) |

## 2. Environment

| Question | Answer |
|---|---|
| Windows edition, version and build (Settings → System → About, or run `winver`) | |
| 64-bit Windows | ☐ yes ☐ no |
| Windows display language | |
| Processor | |
| RAM (GB) | |
| Screen resolution and scaling (Settings → System → Display → Scale) | for example 1920×1080, 125 % |
| Text size (Settings → Accessibility → Text size) | % |
| Number of monitors | |
| AutoCAD version (or the program you use to open DXF) | |
| Antivirus other than Microsoft Defender | |
| Office computer managed by IT, with restrictions | ☐ yes ☐ no ☐ don't know |
| Internet connection during installation | ☐ yes ☐ no |
| From SCA, Help → System check…: "Machine class", "Memory (total / free)", "Graphics (GPU)" | |

## 3. Installation

| Question | Answer |
|---|---|
| Setup file name as downloaded (expected SCA-v0.2.2-beta.3-win-x64-setup.exe) | |
| Where you downloaded it from | |
| SHA-256 checked? | ☐ not checked ☐ matches ☐ does not match (stop and report) |
| Browser warning on download | ☐ none ☐ yes, text: |
| SmartScreen "Windows protected your PC" | ☐ no ☐ yes, I chose More info → Run anyway |
| Other security warning (antivirus, "unknown publisher") | |
| Administrator password or approval requested | ☐ no (expected) ☐ yes |
| Installation time, from double-clicking the setup program to the end of setup (mm:ss) | |
| Time from double-clicking the setup program to the first analysis result of the sample plan (mm:ss; 95-document target K30: 5 minutes or less) | |
| Shortcut names you saw (Start menu, desktop); expected SCA · Structural CAD Analyzer | |
| Error messages (copy the text) | |

## 4. Tasks

Success: Yes = done without problems; Partly = done with a workaround or after an error; No = not done.
Help used: none / quick-start guide / F1 user guide / another person.

| No | Task | Done when | Success | Time (mm:ss) | Help used | Notes |
|---|---|---|---|---|---|---|
| T1 | Install SCA with the setup program | SCA opens from the Start menu | | | | |
| T2 | Open the sample plan `demo_TR.dxf` from the folder `%LOCALAPPDATA%\Programs\SCA\demo` (Start → SCA → Sample plans) (File → Open DXF / DWG…, Ctrl+O, or drag the file into the window) | the drawing is shown | | | | |
| T3 | Run the analysis: toolbar "Whole drawing = one plan", or Analysis → Analyze whole drawing as one floor plan; Unit: "Auto (safe)" | results appear in the "Analysis results" panel | | | | |
| T4 | Inspect columns, walls and beams in the result panel | you selected one column, one wall candidate and one beam and saw each in the drawing | | | | |
| T5 | Export the output drawing and the element list: File → Export analysis DXF…; File → Export element list (CSV)…; open the CSV in Excel | both files exist; the CSV opens | | | | |
| T6 | Open the output DXF in AutoCAD and compare layers, colours and positions with the original (checklist 5.3) | checklist 5.3 is filled in | | | | |
| T7 | Optional: analyse one of your own single-floor formwork plans, only with your office's permission and on a copy (WBLOCK) | result appears, or SCA stops with a message | | | | |
| T8 | Cancel a running analysis: about 5 s after starting, press the «Cancel analysis» button in the status bar or use Analysis → Cancel analysis (Esc does not stop an analysis) | a "Cancelled" row appears in the results | | | | |
| T9 | Switch the interface language (View → Language / Dil) to another language and back | menus change; results stay | | | | |
| T10 | Uninstall (Settings → Apps → Installed apps; on Windows 10: Apps & features → SCA · Structural CAD Analyzer 0.2.2-beta.3 → Uninstall) | SCA no longer appears in the list | | | | |

Notes on the tasks:

- T4: Use the "Next uncertain ▶" button (F3). The sample plan should have no uncertain items. If your own plan (T7) has some, count the clicks needed to reach one from the result panel (95-document target K26: 2 clicks or fewer). Clicks: ____
- T5: This version has no export of the full report in the window. The CSV is the element list. The output DXF is a separate file; it is not byte-identical from run to run, which is expected.
- T7: Write the unit SCA chose, or what it asked. Describe problems in words only (for example "the beam between axes B-2 and B-3, 25/50, is missing").
- T8: Write the seconds from pressing cancel to the "Cancelled" row: ____ s. Known: up to about 12 s on large plans. On the sample plan the analysis may finish before you can cancel; then write "too fast" and use your own plan (T7) if you have one.
- T9: Write the seconds the switch took: ____ s.
- T10: After uninstalling, check and write yes or no:
  - Start menu shortcut removed: ____
  - Installation folder `%LOCALAPPDATA%\Programs\SCA` removed: ____
  - Data folder `%LOCALAPPDATA%\Structural CAD Analyzer` still there: ____ (expected: the uninstaller asks whether to remove them; the default answer is No, so the folder is kept)

## 5. Correctness checklist for the sample plan

Expected values come from the README and the sample plan's own files (`ornek_pafta/demo`).

### 5.1 In SCA: `demo_TR.dxf`, design code TBDY 2018 (default)

| Check | Expected | Seen | OK? |
|---|---|---|---|
| Unit | cm, chosen automatically; status bar starts with "UNIT: cm" | | |
| Vertical elements in the summary row | 20 | | |
| Columns (KOLON) | 18; cyan, solid outline; 40×40; labels S1–S18 | | |
| Wall candidates (PERDE_ADAYI) | 2; violet, solid outline; 25×300; labels P1 and P2; one at axes 2/B along X, one at axes 4/C along Y | | |
| Uncertain vertical elements | 0 | | |
| Reliable beams (paired) | 31; green, solid; 30/60; labels K101–K131; 16 along X, 15 along Y | | |
| Uncertain beams | 0 | | |
| Details line (development screenshot; for information only, not an acceptance value) | "0 errors, 11 warnings, 2 notes" | | |
| Source file unchanged (optional: `Get-FileHash` in PowerShell before and after) | same SHA-256 | | |

Grid of the sample plan: axes 1–5 at X = 0, 500, 950, 1450, 1900 cm; axes A–D at Y = 0, 450, 900, 1350 cm.

### 5.2 Optional: the other sample plans

First choose Analysis → Design code → "EN 1998-1:2004 (Eurocode 8, experimental)", before analysing. With the default TBDY 2018 the beams of these European plans are not paired.

| File | Unit in the file | Expected (columns / walls / reliable beams / uncertain) | Seen |
|---|---|---|---|
| `demo_IT.dxf` | cm | 18 / 2 / 31 / 0 | |
| `demo_ES.dxf` | m | 18 / 2 / 31 / 0 | |
| `demo_SV.dxf` | mm | 18 / 2 / 31 / 0 | |

The sample's run script reached these counts without a forced unit. Whether the window chooses the unit by itself for these files has not been checked; write what you see.

### 5.3 Output DXF in AutoCAD (task T6)

Colours in SCA's window are display colours. The output DXF uses the layer colours below.

| Check | Expected | Seen | OK? |
|---|---|---|---|
| Original layers present: AKS, KIRIS, KOLON, PERDE, YAZI | yes; the Source layers panel of a development build listed AKS 18, KIRIS 93, KOLON 18, PERDE 2, YAZI 21 entities | | |
| Layer KIRIS_EKSEN | added; colour 2 (yellow); beam centrelines; count: ____ | | |
| Layer PERDE_EKSEN | added; colour 4 (cyan); wall axes; count: ____ | | |
| Layer AKS_TAHMIN | only if Analysis → Write estimated axes to DXF (AKS_TAHMIN) was on; colour 3 (green), DASHED | | |
| Positions | the ID command at three points (two column corners, one axis intersection) gives the same coordinates in the original and in the output | | |
| Original entities | all still present; only what is listed as a finding may be changed or missing: closed open column outlines (`KOLON_ACIK_KAPATILDI`), removed invalid or duplicate column outlines (`KOLON_GECERSIZ`, `KOLON_CAKISIK`), overlapping beam lines (`KIRIS_CAKISIK`) and zero-length beam lines (`KIRIS_SIFIR_BOY`). Does the object-count difference on a layer equal the total of these findings: ____. Write any other difference. | | |
| Source file | unchanged; the output is a separate file | | |

## 6. System Usability Scale (SUS)

Answer right after the tasks, without long thought. Tick one box per statement. If you cannot answer a statement, tick 3.
1 = strongly disagree, 5 = strongly agree. "This system" means SCA.

| No | Statement | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | I think that I would like to use this system frequently. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2 | I found the system unnecessarily complex. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3 | I thought the system was easy to use. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4 | I think that I would need the support of a technical person to be able to use this system. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 5 | I found the various functions in this system were well integrated. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 6 | I thought there was too much inconsistency in this system. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 7 | I would imagine that most people would learn to use this system very quickly. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 8 | I found the system very cumbersome to use. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 9 | I felt very confident using the system. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | I needed to learn a lot of things before I could get going with this system. | ☐ | ☐ | ☐ | ☐ | ☐ |

Scoring (done by the coordinator):

1. Odd items (1, 3, 5, 7, 9): score − 1.
2. Even items (2, 4, 6, 8, 10): 5 − score.
3. Add the ten values (0–40) and multiply by 2.5. Result: 0–100.

SUS score: ____

The 95 document's target K25: task success of at least 90 % and a SUS score of at least 80, with at least 5 engineers.
Source of the scale: Brooke, J. (1996). SUS: a "quick and dirty" usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester and I. L. McClelland (eds.), Usability Evaluation in Industry, pp. 189–194. London: Taylor & Francis.

## 7. Ratings and open questions

| No | Question | Answer |
|---|---|---|
| R1 | How usable are the results (result panel and CSV) for your work? 1 = not usable, 5 = usable as they are (95-document target K27: 4 or more) | ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 |
| R2 | Did the uncertain markings help you decide what to check by hand? 1 = not at all, 5 = very much | ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 |
| R3 | Would you use SCA when checking formwork plans in your office? | ☐ yes ☐ maybe ☐ no |
| Q1 | What did you expect SCA to do that it did not do? | |
| Q2 | Which result did you trust least, and why? | |
| Q3 | Which words or messages in the interface were unclear? Quote them. | |
| Q4 | For which step of your work would SCA be useful, if any? | |
| Q5 | What would SCA need before you would use it on real projects? | |
| Q6 | Anything else? | |

## 8. Problem report

Copy this table once per problem.

| Field | Entry |
|---|---|
| Problem number | |
| Task (T1–T10) | |
| Steps to reproduce | 1. … 2. … 3. … |
| Expected | |
| Actual | |
| How often | ☐ always ☐ sometimes ☐ once |
| Effect | ☐ blocks the test ☐ wrong result ☐ cosmetic |
| Screenshot | only of the sample plan or of a drawing you made yourself |
| Log file | Help → Open error log folder → `hatalar.log` (and `cokme.log` if it is not empty). SCA replaces the drawing path with `<drawing>` and your home folder with `~`; still read the file before you send it. |
| SCA version (Help → About SCA) | |
| Date and time | |

Public bug reports: GitHub issue template "Beta feedback" (https://github.com/serhanapak/pafta_araci/issues/new/choose) or «GERI_BILDIRIM_KANALI». The same rule applies there: no real drawings, screenshots of them, names, parcel numbers or paths.

## 9. Consent

| Statement | Yes | No |
|---|---|---|
| This form, without my name, may be passed to the SCA project and quoted anonymously in public reports. | ☐ | ☐ |
| The coordinator may contact me about my answers. | ☐ | ☐ |
| I attached no real project drawing, no screenshot of one, no client or office name, no parcel number and no file path. | ☐ | ☐ |

Tester code: ________ Date: ________

---

## Placeholders in this document

| Placeholder | Meaning |
|---|---|
| «FORM_TESLIM_ADRESI» | where testers return the form |
| «GERI_BILDIRIM_KANALI» | non-public feedback channel, if any |
