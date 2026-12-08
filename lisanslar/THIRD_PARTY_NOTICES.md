# Third-party notices

SCA itself is MIT licensed (see `LICENSE`). The packaged program also contains:

| Component | License | Text |
|---|---|---|
| Qt 6 / PySide6 / shiboken6 6.12 (The Qt Company Ltd. and other contributors) | LGPL-3.0-only (chosen of LGPL-3.0 / GPL-2.0 / GPL-3.0) | `LGPL-3.0.txt`, `GPL-3.0.txt` |
| ezdxf 1.4.5 (Manfred Moitzi) | MIT | `ezdxf-MIT.txt` |
| ACadSharp (DomCR) | MIT | `ACadSharp-MIT.txt` |
| CSUtilities (DomCR) | MIT | `CSUtilities-MIT.txt` |
| System.Memory (.NET Foundation) | MIT | — |

**LGPL-3.0 (Qt/PySide6).** The package keeps the Qt and PySide6 libraries as separate, unmodified
shared libraries in its folder, so you may replace them with your own compatible build. Qt and
PySide6 sources: https://code.qt.io/ and https://download.qt.io/official_releases/QtForPython/.
The LGPL-3.0 text refers to and incorporates the GPL-3.0, so both texts are included.
