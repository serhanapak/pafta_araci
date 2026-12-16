# SCA Beta 3 quick start for testers

SCA version 0.2.2-beta.3. Draft of 2026-12-16.

> Geometric pre-check only. SCA does not replace structural calculation or an engineer's approval.

## 1. What SCA is and is not

| SCA is | SCA is not |
|---|---|
| a reader for one floor's reinforced-concrete formwork plan (DXF, or DWG through the bundled reader) | structural analysis or design software |
| an inventory of columns (rectangular, round, L/T/U), wall candidates and beams | a code-compliance check or an engineer's approval |
| a tool that marks elements as uncertain instead of guessing | a tool for architectural plans, sections, rebar details or mixed sheets |
| a tool that writes results to a separate DXF and element list; the source drawing is never changed | a source of verified members: in the program's words, "counts are geometric candidates, not verified members" |

Input standard (README): "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results."

## 2. System requirements

| Item | Requirement |
|---|---|
| Windows | Windows 10 (version 1809 or later) or Windows 11, 64-bit |
| Not needed | Python, .NET, administrator rights (the setup program installs for your user only) |
| Memory | single-floor plans need far less than the peak of about 2 GB that the README reports for a very large DWG (about 150,000 entities) |
| Disk space | «KURULUM_BOYUTU» |
| Not supported | running under CrossOver or Wine |
| For checking the output | AutoCAD or another program that opens DXF |

## 3. Install

1. Download SCA-v0.2.2-beta.3-win-x64-setup.exe and its `.sha256` file from «INDIRME_ADRESI». If your browser warns that the file is not commonly downloaded, keep it only if it came from that address.
2. Check the SHA-256 (recommended). In PowerShell:
   `Get-FileHash "$env:USERPROFILE\Downloads\SCA-v0.2.2-beta.3-win-x64-setup.exe" -Algorithm SHA256`
   The Hash value must equal «SHA256_DEGERI» (also in the `.sha256` file). If it differs, do not run the file; tell the coordinator. Without PowerShell, use a hash tool you already have (for example 7-Zip → CRC SHA → SHA-256).
3. Double-click the setup program.
4. The program is not code-signed, so Windows may show "Windows protected your PC". Only if the SHA-256 matched: click More info → Run anyway. Do not turn off SmartScreen or Defender. If your office does not allow unsigned programs, stop and tell the coordinator.
5. Follow the setup. It installs for your user only; no administrator password should be needed. If Windows asks for one, stop and note it in the tester form.
6. Start SCA from the Start menu: SCA · Structural CAD Analyzer.

## 4. First start

- The empty window explains the input: one file = one floor = one plan, prepared with WBLOCK, then File → Open DXF / DWG… (Ctrl+O).
- Language: View → Language / Dil (seven languages). Theme: View → Theme.
- Help → User guide… (F1) opens the full guide. Help → Quick start… shows a short version.

## 5. Open the sample plan and run the analysis

> **European plans:** for plans from Europe, including the samples `demo_IT`, `demo_ES` and `demo_SV`, choose Analysis → Design code → "EN 1998-1:2004 (Eurocode 8, experimental)" BEFORE analysing. With the default TBDY 2018 their beams are not paired. The choice applies to the next analysis.

1. File → Open DXF / DWG… (Ctrl+O) → folder `%LOCALAPPDATA%\Programs\SCA\demo` → `demo_TR.dxf` (Start → SCA → Sample plans opens the same folder). You can also drag a file into the window.
2. On the toolbar, leave Unit on "Auto (safe)".
3. Click "Whole drawing = one plan" (or Analysis → Analyze whole drawing as one floor plan).
4. Wait for the "Analysis results" panel. Expected for `demo_TR.dxf`: unit cm (automatic), 18 columns, 2 wall candidates, 31 reliable beams, 0 uncertain.
5. Design code: Analysis → Design code → "TBDY 2018" (default) or "EN 1998-1:2004 (Eurocode 8, experimental)". The sample plans `demo_IT`, `demo_ES` and `demo_SV` are meant for EN 1998-1.
6. If SCA stops and asks for the unit on your own plan, choose the unit the plan is really drawn in (mm, cm, m) under Unit. Do not guess. A scale suggestion read from labels is only a suggestion. For paper-scale drawings use Analysis → Calibrate custom scale….
7. To stop a running analysis: the **Cancel analysis** button in the status bar, or Analysis → Cancel analysis. Esc does not stop a running analysis; it only cancels a region selection or a calibration pick. On large plans cancelling can take up to about 12 s.

## 6. Read the results

The summary row gives the numbers of vertical elements, columns, wall candidates and paired beams, and how many need review.

| Class (code in the report) | Meaning | On screen |
|---|---|---|
| KOLON | column: vertical element that is not a wall under the selected code | cyan, solid |
| PERDE_ADAYI | wall candidate: elongated section that meets the wall definition of the selected code (TBDY 2018: length/thickness ≥ 6; EN 1998-1: > 4) | violet, solid |
| SINIRDA_BELIRSIZ | near the wall/column limit; check by hand | violet, dashed |
| BELIRSIZ | not enough evidence; check by hand | orange, dashed |
| Beam, reliable (GEOMETRIK) | two beam edges paired | green, solid |
| Beam, uncertain | check by hand | orange, dashed |
| Source axes / estimated axes | axes in the drawing / multi-column axis estimates | grey-blue, solid / yellow, dash-dot |
| Low-evidence references (off by default) | weakly supported references | khaki, dash-dot |
| Selected item | the row you selected | white, thicker |

| Key | Action |
|---|---|
| F3 / Shift+F3 | next / previous uncertain item |
| Ctrl+1 / Ctrl+2 / Ctrl+0 | mark result correct / wrong / clear the mark (Check column) |
| Ctrl+F | search results by label, class or handle |
| F | fit drawing |
| Esc | cancel a region selection or a calibration pick (does not stop a running analysis) |
| F1 | user guide |

## 7. Export

| Menu | Default file name | Content |
|---|---|---|
| File → Export analysis DXF… | `<name>.analysis.dxf` | the drawing with SCA's results on added layers; SCA refuses to write over the source drawing |
| File → Export element list (CSV)… | `<name>.elements.csv` | one row per element: type, class, label, sizes, length, unit, centre, layer, source handle, reason; `;`-separated, UTF-8 |
| File → Export check marks (JSON)… | `kontrol_….json` | your correct/wrong marks |

The full JSON report is available only from the command line in this version.

## 8. Check the result in AutoCAD

1. Open `<name>.analysis.dxf` in AutoCAD.
2. The original layers stay. SCA adds:

| Layer | Colour | Content |
|---|---|---|
| KIRIS_EKSEN | 2 (yellow) | beam centrelines |
| PERDE_EKSEN | 4 (cyan) | wall axes |
| AKS_TAHMIN | 3 (green), DASHED | estimated axes; only if Analysis → Write estimated axes to DXF (AKS_TAHMIN) is on |

3. Coordinates are not moved. Check two or three points with the ID command in both files.
4. In the output copy SCA fixes or removes some objects and lists each one as a finding: it closes open column outlines (`KOLON_ACIK_KAPATILDI`) and removes invalid or duplicate column outlines (`KOLON_GECERSIZ`, `KOLON_CAKISIK`), overlapping beam lines (`KIRIS_CAKISIK`) and zero-length beam lines (`KIRIS_SIFIR_BOY`). The number of objects on a source layer in the output can therefore be lower by the total of these findings (on one development sheet, 53 + 26 = 79 lines on the beam layer). The source file is never changed.

## 9. Prepare your own file

Use real project drawings only with your office's permission, and never send them to the project.

1. Open a copy of your drawing in AutoCAD.
2. Type WBLOCK (Write Block).
3. Source: Objects.
4. Base point: 0,0,0.
5. Select objects: only one floor's formwork plan. Leave out sections, details, tables and the title block.
6. Choose Retain.
7. Destination: file name and folder. Insert units: the unit the plan is drawn in (in Turkey often centimetres).
8. OK. If SCA cannot open the DWG, open the new file and save it as DXF (SAVEAS → AutoCAD 2013 DXF or later).

## 10. Settings, data and logs

Paths are derived from the program code; they have not yet been checked on an installed copy.

| What | Where |
|---|---|
| Settings: language, recent files, design code, theme, window layout | registry key `HKEY_CURRENT_USER\Software\SCA\Structural CAD Analyzer` |
| Check marks and calibrations | `%LOCALAPPDATA%\Structural CAD Analyzer\` (`kontroller.json`, `calibrations.json`) |
| Error logs | `%LOCALAPPDATA%\Structural CAD Analyzer\gunluk\`: `hatalar.log` (above 1 MB the old log becomes `hatalar.1.log`), crash log `cokme.log` |
| Quickest way to the logs | Help → Open error log folder |
| Machine information | Help → System check… |

According to the user guide, SCA sends nothing over the internet.

## 11. Uninstall

1. Windows 11: Settings → Apps → Installed apps → SCA · Structural CAD Analyzer 0.2.2-beta.3 → ⋯ → Uninstall. Windows 10: Settings → Apps → Apps & features → SCA · Structural CAD Analyzer 0.2.2-beta.3 → Uninstall.
2. Whether settings, check marks and logs are removed: the uninstaller asks whether to remove them; the default answer is No (they are kept). To remove them yourself, delete the folder `%LOCALAPPDATA%\Structural CAD Analyzer`.

## 12. Report a problem

1. Use the problem table in the tester form, or open a GitHub issue with the "Beta feedback" template: https://github.com/serhanapak/pafta_araci/issues/new/choose (or «GERI_BILDIRIM_KANALI»).
2. Include: SCA version (Help → About SCA), Windows version, steps, expected and actual result, error text, `hatalar.log`.
3. Never attach real drawings, screenshots of them, client names, parcel numbers or file paths. Describe the element in words, for example "the beam between axes B-2 and B-3, 25/50".

Known limitations (README): round columns on another layer without hatch can be missed; beams meeting at a corner without a column can stay uncertain; mixed sheets give wrong results; the scale suggestion has known weaknesses; the EN 1998-1 profile is experimental; Windows desktop field tests are still pending.

Also known for Beta 3:
- **Region (cluster) scale suggestion:** on some sheets enlarged details can make it suggest a wrong scale (for example 1/25). Before accepting it, compare it with the scale in the plan title and with one dimension in the drawing.
- **European plans:** choose the EN 1998-1 profile before the analysis; with the default TBDY 2018, `demo_IT`, `demo_ES` and `demo_SV` may show no paired beams.
- **Many uncertain beams:** section, detail and beam-elevation lines are left uncertain on purpose. On a sheet with several drawings, pick only the plan in the Plan list.
- **Single-layer drawings:** when every element is on one layer, columns, beams and walls cannot be told apart reliably; most results stay uncertain.
- **Title block and logo:** a title-block frame or logo drawn on the column layer can be listed as a "Wall-shape candidate". These rows enter no count and no output drawing; note them in the form.

---

## Placeholders in this document

| Placeholder | Meaning |
|---|---|
| «INDIRME_ADRESI» | download address for testers |
| «SHA256_DEGERI» | SHA-256 of the setup program |
| «KURULUM_BOYUTU» | disk space needed |
| «GERI_BILDIRIM_KANALI» | non-public feedback channel, if any |
