# Structural CAD Analyzer GUI

The interface, engine messages and guides support Turkish, English, German,
French, Italian, Spanish and Swedish. Select the language in View → Language
or start with `pafta-gui --dil en`. Translation coverage does not imply
independent native-engineer review. SCA is MIT licensed; bundled Qt/PySide6
licence texts are under `lisanslar/`.

The Qt UI is an optional desktop dependency and is not imported by the analysis
engine. Install it with `pip install -e '.[gui]'`, then launch with
`pafta-gui path/to/drawing.dxf` or `python -m gui path/to/drawing.dxf`.

The GUI opens DXF files read-only and can run the same structural geometry
analysis used by the Python API. It shows raw drawing coordinates and the raw
`$INSUNITS` header value separately. Unit selection and calibration remain
subject to the analysis engine's safety gates; drawing annotations, dimension
metadata, and scale headings are hypotheses, not independent physical proof.
The viewer can show source layers, selected analysis roles, structural
geometry candidates, source-axis references, and uncertain candidates as
separate views. A selected layer is analysis context, not proof that every
entity on it is a physical member. The mouse wheel zooms toward the pointer;
middle-button drag pans and middle-button double-click fits the drawing. On a
trackpad, two-finger scrolling pans and pinch zooms toward the gesture location.
Press `F` to fit, `Esc` to cancel region selection or clear selection, and use
the Layers dock to toggle displayed layers. Double-click an analysis result to
focus its geometry. Select geometry or text to inspect its source handle and
DXF properties.

The display is a review tool, not a CAD editor or lossless renderer. Curves
are tessellated for display, font metrics are approximate, and some annotation,
linetype, lineweight, dynamic block, and XCLIP behavior may differ from CAD
software. The Drawing information command reports unrendered entities and the
load-time/memory measurements for the current process.
