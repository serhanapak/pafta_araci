# SCA User Guide

> **Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.** Preparing the plan as a separate DWG/DXF file in AutoCAD (WBLOCK) is the user's responsibility.

SCA (Structural CAD Analyzer) finds **column**, **wall** and **beam** candidates on reinforced-concrete floor formwork plans in DXF/DWG drawings. It reads the geometry and the texts on the sheet.

The results are **candidates**. Do not use them for design, quantities or code decisions until an engineer has checked them.

## Contents

1. What the program does and does not do
2. Quick start
3. Window layout
4. Opening a drawing
5. Choosing the analysis region
6. Unit and scale
7. Layers
8. Analysis and results
9. What the classes mean
10. Design code profile
11. Export
12. Keyboard and mouse
13. Common situations
14. Command line
15. Privacy and safety

## 1. What the program does and does not do

**It does**
- Find column sections (rectangles, circles, and compound L/T/U sections) on the floor plan you choose, and measure their short and long sides.
- Separate vertical members into **column candidates** and **wall-type candidates**. The split uses the section's long side / short side ratio and the labels on the sheet (S1, P3, SW2, PB…).
- Find beam line pairs and match beam labels (such as K101 25/60) and their widths.
- Read grid lines and grid labels. If the source has no grid, it estimates axes from column centres.
- Check the drawing unit (mm / cm / m) against section sizes and column labels.
- Give the result as a separate DXF (the marked drawing) and as a CSV table.

**It does not**
- **Ever change** the source DWG/DXF. Every output is a separate file.
- Do structural calculations, reinforcement checks or code-compliance decisions.
- Count architectural plans, sections, details and schedules as floor plans. It warns instead.
- Show in the end-contour list whether a beam end touches a wall: that list searches only the layers of the **column** role, not the wall layers. A wall missing from it does not mean there is no contact. A contact is a geometric observation, not a verified support.
- Suggest a scale from labels inside blocks. On such sheets choose the unit by hand or calibrate.
- Measure a mixed sheet (plans and details at different scales) correctly with one scale: when the scale suggestion sees conflicting scales it stops. Limit the analysis region to one floor plan.

## 2. Quick start

1. **File → Open DXF / DWG…** (Ctrl+O), or drag the file onto the window.
2. If the sheet holds several floor plans, pick one in the **Plan list** on the toolbar. If there is no list, use **1 · Select region** and drag a rectangle around one floor plan.
3. Press **2 · Analyze region**.
4. Read the **Summary** row in the results panel first. Double-click a result row to zoom to that member.
5. Save the result with **File → Export element list (CSV)…** or **Export analysis DXF…**.

## 3. Window layout

- **Centre:** the drawing. The mouse wheel zooms at the pointer; dragging with the middle button pans.
- **Left: Source layers**
  - *Analysis layer inputs* at the top sets which layer each role uses (Columns, Beams, Walls, Axes). *Automatic* is enough on most sheets.
  - The layer tree below changes **visibility only**; it does not affect the analysis.
  - Right-click a layer for *Show only this layer* (like LAYISO in AutoCAD).
- **Right: Properties:** details of the selected object or result.
- **Bottom: Analysis results:** summary, element list, findings. Ctrl+F searches the results.
- **Status bar:** pointer coordinates (raw drawing units), unit status, selected region, open file. While a drawing is read or analysed, its progress and elapsed time take the coordinates' place; during an analysis a **Cancel analysis** button appears beside them. Short messages (next step, export result) appear there too.
- **View → Theme:** window colours *Follow the system*, *Light* or *Dark*; the choice is saved. The drawing area background is a separate choice: **View → Work area →** *Light* or *Dark*.
- **First start:** the *Quick start* is shown once when the program first opens; afterwards it is in the *Help* menu.

## 4. Opening a drawing

- **DXF** is read directly.
- **DWG** is converted to a temporary DXF by the bundled ACadSharp reader. Nothing is written to the source DWG. If the reader is missing, the program says so; save the DWG as DXF in AutoCAD and open that.
- **File → Recent files** keeps the last eight files.
- **View → Drawing information…** shows the number of layers, the object types and the unit header ($INSUNITS).

## 5. Choosing the analysis region

A sheet usually holds several floor plans, sections, details and schedules. The program analyses only the objects **inside the region you choose**. Objects that cross the region's edge are left out.

- **Plan list:** if titles such as "… FLOOR FORMWORK PLAN" (or "… KAT KALIP PLANI") and the columns above them are found, the plans are listed on the toolbar. Choosing one marks its frame. Check that the frame covers the whole plan before analysing.
- **1 · Select region:** drag a rectangle on the drawing. Esc cancels.
- **Whole drawing = one plan:** if the file holds only one floor plan, this analyses the whole drawing without a region.

If no region is chosen and the file is not marked as one plan, the program gives no physical sizes. On a mixed sheet, sections and details could otherwise be counted as columns.

## 6. Unit and scale

The **Unit** box on the toolbar:

- **Auto (safe):** the unit comes from the DXF header and the measured sections. If they conflict, or the evidence is not enough, the analysis stops and says what it found.
- **mm / cm / m:** you choose the unit. Results show it as a *user assumption*.

**Paper scale (e.g. 1/50, paper metres):** some sheets are drawn in metres on paper, so at 1/50 a 30 cm column measures 0.006 units. In that case the program reads the column labels (such as S1 30/60) and offers a scale. Accept it **only if it matches the scale in the title block**.

**Calibrate:** pick two points whose distance you know and enter the real length. Endpoint and midpoint snapping are available. The calibration applies only to the selected region and is stored with the file's fingerprint (SHA-256). **Clear calibration** removes the active scale.

## 7. Layers

The program tries to find the column, beam, wall and axis layers from their names and contents (KOLON, COLUMN, PILAR, PERDE, WALL, KIRIS, BEAM, AKS, GRID…).

If the automatic choice is wrong, pick the right layer under *Analysis layer inputs* in the left panel. The choice is used by the next analysis.

Some Sta4CAD sheets name layers by pen number (PENC1, PENC2…). On those sheets the program finds columns from LINE rectangles and marker dots, and takes the beam layer from the layer that carries the beam labels.

## 8. Analysis and results

**2 · Analyze region** runs the analysis in the background. If it takes long, **Cancel analysis** (button in the status bar, or Analysis → Cancel analysis) stops it at a safe point.

In the results panel:
- **Summary:** numbers of column candidates, wall-type candidates, boundary reviews, uncertain items and beams; unit and scale status.
- **Element list:** for each member the label, section (short × long), ratio, class and reason. Double-click a row to go to that member.
- **Next uncertain ▶ / ◀ Previous uncertain** (F3 / Shift+F3): steps through the uncertain and boundary-review items in turn and zooms the drawing to each. Use this order for the manual check.
- **Check column:** right-click a row, or press Ctrl+1 / Ctrl+2, to mark the result **correct (✓)** or **wrong (✗)**; Ctrl+0 clears the mark. Marks are stored on this computer under the drawing's fingerprint (SHA-256) and come back when the same drawing is analysed again. No file name or drawing content is stored.
- **Findings:** warnings such as a unit conflict, an unmatched label or objects drawn on top of each other.
- **Overlays:** column, wall, beam and axis results can be shown or hidden separately. *View → Dim source drawing behind results* brings the results forward.

## 9. What the classes mean

| Class | Meaning |
|---|---|
| Column candidate | The section ratio is within the column limit; a label or the geometry supports a column. |
| Wall-type candidate | The section ratio exceeds the wall limit (≥ 6 in TBDY 2018), or there is a wall label/detail. |
| Boundary review required | The ratio is very close to the limit or the evidence conflicts; check it by hand. |
| Uncertain | The geometry could not be verified as a closed section, or there is not enough evidence. |

For beams:
- **Source drawing label matched:** a beam label was found alone on the same layer and inside the beam's strip.
- **Paired line geometry:** a parallel line pair was found, but no label.

The **reason** column of each row says which evidence the decision rests on.

## 10. Design code profile

Choose it under **Analysis → Design code**. It applies to the next analysis.

**European drawings** (also the sample plans `demo_IT.dxf`, `demo_ES.dxf` and `demo_SV.dxf`): choose **EN 1998-1** here before analysing. European beam labels (families T, V and B) and wall layer names (e.g. BETONGVAGG, Stahlbetonwand, MURO + HA) are recognised only under this profile; under the default such a drawing can show no paired beams.

- **TBDY 2018 (Turkish Building Earthquake Code, 2018)**, the default. Wall definition: long side / thickness **at least 6** (7.6.1.2). A ratio of exactly 6.0 is a wall-type candidate. Column prescreen: short side 300 mm, circular column diameter 350 mm (7.3.1.1).
- **EN 1998-1:2004 (Eurocode 8, experimental).** Wall: lw/bw **greater than 4** (5.1.2). DCH column section prescreen 250 mm (5.5.1.2.2). Not yet validated on European sheets.
  The name *Eurocode* changes with the language; each country publishes the same standard under its national body: TS EN 1998-1 (Türkiye), DIN EN 1998-1 (Germany, "Eurocode 8"), NF EN 1998-1 (France, "Eurocode 8"), UNI EN 1998-1 (Italy, "Eurocodice 8"), UNE-EN 1998-1 (Spain, "Eurocódigo 8"), SS-EN 1998-1 (Sweden, "Eurokod 8"). National Annex (NA) values are not used by this program.

Column size prescreens are *not non-compliance findings*. The member's physical class and ductility level cannot be known from the sheet.

## 11. Export

- **Export analysis DXF…:** the source drawing with the results marked on separate layers on top. The source file is not overwritten.
- **Export element list (CSV)…:** one row per member. Column headers are in the interface language. Opens in Excel, LibreOffice or Numbers.
- **Export check marks (JSON)…:** the results you marked correct or wrong in this drawing, with their row details. No file name is written; the drawing is identified by its fingerprint (SHA-256). Used to measure the program's accuracy.
- **Write estimated axes to DXF (AKS_TAHMIN):** if the source has no grid, adds the axes estimated from column centres on a separate layer.

## 12. Keyboard and mouse

| Key | Action |
|---|---|
| Ctrl+O | Open drawing |
| F | Fit drawing |
| + / − | Zoom in / out |
| Mouse wheel | Zoom at the pointer |
| Middle-button drag | Pan |
| Esc | Cancel the current interaction (region selection, calibration) |
| Ctrl+F | Search results |
| Double-click a row | Zoom to the member |
| F3 / Shift+F3 | Next / previous uncertain item |
| Ctrl+1 / Ctrl+2 / Ctrl+0 | Mark the selected result correct / wrong, clear the mark |
| F1 | This guide |
| Ctrl+Q | Quit |

## 13. Common situations

**"Unit could not be determined"**
The DXF header and the section sizes disagree. Check the scale in the title block, then choose the unit by hand or calibrate.

**Far too many columns**
The region probably also contains a section, a detail or a column schedule. Narrow the region to the floor plan only.

**No beams found**
The beam layer may not have been found automatically. Choose the right layer for *Beams* in the left panel.

**Walls drawn as single lines**
A single line does not verify a wall's thickness. Such records stay uncertain and are not counted as walls.

**The sheet is a detail or schedule sheet**
If the program recognises this from the titles, it warns. SCA analyses floor formwork plans.

**A DWG does not open**
Save the DWG as DXF (2013 or later) in AutoCAD and open that.

## 14. Command line

The analysis also runs without the desktop program:

```
pafta-gui --dil en                                  # open the interface in a given language
pafta-temizle plan.dxf result.dxf --tek-plan        # file with one plan
pafta-temizle sheet.dxf result.dxf --bolge X1 Y1 X2 Y2 --birim cm
pafta-temizle sheet.dwg result.dxf --dwg-okuyucu acadsharp --tek-plan
pafta-temizle plan.dxf result.dxf --tek-plan --yonetmelik EN1998-1 --json
pafta-temizle plan.dxf result.dxf --tek-plan --etiket-olcegi
```

`--bolge` is the analysis region in world coordinates. `--etiket-olcegi` accepts the scale read from the column labels. `--json` writes the report as JSON.

The `SCA_MOTOR_DILI` environment variable selects the language of the engine messages: tr, en, de, fr, it, es, sv.

## 15. Privacy and safety

- Drawings are **not sent** anywhere from your computer. No internet connection is needed.
- The source file is opened read-only. Its fingerprint can be compared before and after the analysis.
- Settings (language, recent files, window layout) are stored on this computer only.
- If an unexpected error or crash happens, its details go to a local **error log** (**Help → Open error log folder**). The drawing's path and name are replaced with `<drawing>` and the user folder with `~`; nothing is sent anywhere. You can attach this file to a bug report.
