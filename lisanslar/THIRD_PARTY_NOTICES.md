# Third-party notices

SCA itself is MIT licensed (see `LICENSE`). The packaged program also contains:

| Component | License | Text |
|---|---|---|
| Qt 6 / PySide6 / shiboken6 6.12 (The Qt Company Ltd. and other contributors) | LGPL-3.0-only (chosen of LGPL-3.0 / GPL-2.0 / GPL-3.0) | `LGPL-3.0.txt`, `GPL-3.0.txt` |
| ezdxf 1.4.5 (Manfred Moitzi) | MIT | `ezdxf-MIT.txt` |
| ACadSharp (DomCR) | MIT | `ACadSharp-MIT.txt` |
| CSUtilities (DomCR) | MIT | `CSUtilities-MIT.txt` |
| NumPy and bundled libraries | BSD and component-specific licences | `numpy-*.dist-info/licenses/` in the built package |
| fontTools and bundled components | MIT and component-specific licences | `fonttools-*.dist-info/licenses/` in the built package |
| pyparsing | MIT | `pyparsing-*.dist-info/licenses/` in the built package |
| typing_extensions | PSF-2.0 | `typing_extensions-*.dist-info/licenses/` in the built package |
| CPython runtime | PSF licence and included notices | `lisanslar/python/LICENSE.txt` |
| Libraries bundled with the CPython build (OpenSSL 3 `libssl`/`libcrypto`: Apache-2.0; zstd: BSD; zlib, libffi, expat, mpdecimal, bzip2, xz and others as present on the build platform) | Component licences | The CPython `LICENSE.txt` above lists the components of the official builds; OpenSSL 3 is Apache-2.0: text in `Apache-2.0.txt` (https://www.openssl.org/source/license.html). The macOS Python.framework licence file does not list OpenSSL, hence this entry. The list differs per platform build and must be re-checked when the Python version changes. |
| PyInstaller bootloader | GPL with bootloader exception | `lisanslar/pyinstaller/COPYING.txt` |
| .NET runtime (bundled DWG reader) | MIT and component-specific notices | Reader runtime `LICENSE.txt` / `ThirdPartyNotices.txt`, or `runtime-notices/` in the Windows build |

The build recipe copies the installed distributions' metadata and licence files
on the target platform. The first Windows test release (`v0.2.0-windows-rc.1`)
predates this explicit metadata collection; do not infer its full licence inventory
from the updated recipe. System.Memory is a conditional reference for legacy
ACadSharp targets and is not a NuGet dependency of the active net10.0 target.

**LGPL-3.0 (Qt/PySide6).** The package keeps the Qt and PySide6 libraries as separate, unmodified
shared libraries in its folder, so you may replace them with your own compatible build. Qt and
PySide6 sources: https://code.qt.io/ and https://download.qt.io/official_releases/QtForPython/.
The LGPL-3.0 text refers to and incorporates the GPL-3.0, so both texts are included.
