# PyInstaller recipe: one folder with the desktop program, the user guides
# and, when it was built, the self-contained ACadSharp DWG reader.
#   pyinstaller --noconfirm paketleme/sca.spec
# Windows .exe is built on a Windows machine (CI: .github/workflows/paket.yml);
# PyInstaller does not cross-compile.
import platform
import sys
import tomllib
import sysconfig
import json
from importlib.metadata import distribution
from pathlib import Path
from PyInstaller.utils.hooks import copy_metadata

kok = Path(SPECPATH).resolve().parent
sys.path.insert(0, str(kok / "paketleme"))
from veri_gizliligi import dagitim_verisi_mi
marka = kok / "gui" / "varliklar" / "sca"
surum = tomllib.loads((kok / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
build_info = Path(DISTPATH) / "build-info.json"
build_info.parent.mkdir(parents=True, exist_ok=True)
build_info.write_text(json.dumps({"version": surum}), encoding="utf-8")
sistem = {"darwin": "osx", "win32": "win"}.get(sys.platform, "linux")
mimari = {"arm64": "arm64", "aarch64": "arm64", "x86_64": "x64", "amd64": "x64"}.get(platform.machine().lower(), "x64")
rid = f"{sistem}-{mimari}"

veriler = [(str(kok / "gui" / "kilavuz"), "gui/kilavuz")]
veriler.append((str(build_info), "paketleme"))
veriler += [(str(marka), "gui/varliklar/sca")]
if sys.platform == "win32":
    veriler.append((str(kok / "paketleme" / "Kisayollari-Kur.ps1"), "."))
elif sys.platform.startswith("linux"):
    veriler.append((str(kok / "paketleme" / "linux-kur.sh"), "."))
veriler += [(str(kok / "LICENSE"), "."), (str(kok / "lisanslar"), "lisanslar")]
# Preserve the licences shipped by the actual wheels on each build platform,
# including NumPy's bundled libraries (a macOS licence snapshot is not enough
# for the Windows wheel). These directories are not collected by default.
for dagitim in ("pafta-araci", "ezdxf", "numpy", "fonttools", "pyparsing", "typing_extensions",
                "PySide6-Essentials", "shiboken6"):
    veriler += copy_metadata(dagitim)
python_license = Path(sysconfig.get_path("stdlib")) / "LICENSE.txt"
if not python_license.is_file():
    python_license = Path(sys.base_prefix) / "LICENSE.txt"
if not python_license.is_file():
    raise RuntimeError("Python runtime LICENSE.txt missing; do not distribute without it")
veriler.append((str(python_license), "lisanslar/python"))
bootloader_distribution = distribution("pyinstaller")
bootloader_licences = [p for p in bootloader_distribution.files or ()
                       if p.name == "COPYING.txt" and "licenses" in p.parts]
if not bootloader_licences:
    raise RuntimeError("PyInstaller bootloader COPYING.txt missing")
veriler += [(str(bootloader_distribution.locate_file(p)), "lisanslar/pyinstaller")
            for p in bootloader_licences]
okuyucu = kok / "pafta" / "dwg_sidecar" / "publish" / rid
if okuyucu.is_dir():
    veriler.append((str(okuyucu), f"pafta/dwg_sidecar/publish/{rid}"))
else:
    print(f"UYARI: {okuyucu} yok; paket DWG açamaz (DXF açar).")

a = Analysis(
    [str(kok / "paketleme" / "baslat.py")],
    pathex=[str(kok)],
    datas=veriler,
    hiddenimports=["pafta.dil_en", "pafta.dil_de", "pafta.dil_fr", "pafta.dil_it", "pafta.dil_es", "pafta.dil_sv",
                   "gui.dil_de", "gui.dil_fr", "gui.dil_it", "gui.dil_es", "gui.dil_sv"],
    # SCA imports only QtCore, QtGui and QtWidgets and never opens a network connection;
    # QtNetwork (and the tls/networkinformation plugins that come with it) is left out.
    # Size change to be confirmed on a CI build (paket.yml, windows-kurulum.yml).
    excludes=["tkinter", "matplotlib", "pytest", "PySide6.QtNetwork"],
)
# pip direct_url.json may contain the build user's absolute home/repository path.
# RECORD describes the installation, not this rearranged frozen distribution.
a.datas = [entry for entry in a.datas if dagitim_verisi_mi(entry[0])]
# Qt translations: the interface loads only qtbase_<lang>.qm for its own languages
# (gui/app.py); the other catalogues (assistant, designer, linguist, other languages)
# are never read.
_QT_DILLERI = {"tr", "de", "fr", "it", "es", "sv"}


def _qt_cevirisi_gerekli(hedef):
    parca = hedef.replace("\\", "/").split("/")
    if "translations" not in parca or not hedef.endswith(".qm"):
        return True
    ad = parca[-1][:-3]
    return ad.startswith("qtbase_") and ad[len("qtbase_"):] in _QT_DILLERI


a.datas = [entry for entry in a.datas if _qt_cevirisi_gerekli(entry[0])]
pyz = PYZ(a.pure)
version_info = None
if sys.platform == "win32":
    from PyInstaller.utils.win32.versioninfo import (
        VSVersionInfo, FixedFileInfo, StringFileInfo, StringTable, StringStruct, VarFileInfo, VarStruct)
    # Pre-release versions such as 0.2.2b1 keep only the numeric release part here.
    import re
    numeric = tuple(int(part) for part in re.match(r"(\d+)\.(\d+)\.(\d+)", surum).groups()) + (0,)
    version_info = VSVersionInfo(
        ffi=FixedFileInfo(filevers=numeric, prodvers=numeric, mask=0x3f,
                         flags=0, OS=0x40004, fileType=1, subtype=0, date=(0, 0)),
        kids=[StringFileInfo([StringTable("040904B0", [
            StringStruct("FileDescription", "SCA · Structural CAD Analyzer"),
            StringStruct("FileVersion", surum), StringStruct("ProductVersion", surum),
            StringStruct("ProductName", "Structural CAD Analyzer"),
            StringStruct("OriginalFilename", "SCA.exe"),
        ])]), VarFileInfo([VarStruct("Translation", [1033, 1200])])])
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="SCA", console=False,
          icon=str(marka / ("SCA.ico" if sys.platform == "win32" else "SCA.icns"))
               if sys.platform in ("win32", "darwin") else None,
          version=version_info)
coll = COLLECT(exe, a.binaries, a.datas, name="SCA")
if sys.platform == "darwin":
    app = BUNDLE(coll, name="Structural CAD Analyzer.app", bundle_identifier="tr.sca.structural-cad-analyzer",
                 icon=str(marka / "SCA.icns"), version=surum,
                 info_plist={"CFBundleName": "Structural CAD Analyzer",
                             "CFBundleDisplayName": "Structural CAD Analyzer",
                             "CFBundleShortVersionString": surum,
                             "CFBundleVersion": surum,
                             "NSHumanReadableCopyright": "SCA · MIT License"})
