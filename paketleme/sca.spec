# PyInstaller recipe: one folder with the desktop program, the user guides
# and, when it was built, the self-contained ACadSharp DWG reader.
#   pyinstaller --noconfirm paketleme/sca.spec
# Windows .exe is built on a Windows machine (CI: .github/workflows/paket.yml);
# PyInstaller does not cross-compile.
import platform
import sys
from pathlib import Path

kok = Path(SPECPATH).resolve().parent
sistem = {"darwin": "osx", "win32": "win"}.get(sys.platform, "linux")
mimari = {"arm64": "arm64", "aarch64": "arm64", "x86_64": "x64", "amd64": "x64"}.get(platform.machine().lower(), "x64")
rid = f"{sistem}-{mimari}"

veriler = [(str(kok / "gui" / "kilavuz"), "gui/kilavuz")]
veriler += [(str(kok / "LICENSE"), "."), (str(kok / "lisanslar"), "lisanslar")]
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
    excludes=["tkinter", "matplotlib", "pytest"],
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="SCA", console=False)
coll = COLLECT(exe, a.binaries, a.datas, name="SCA")
if sys.platform == "darwin":
    app = BUNDLE(coll, name="SCA.app", bundle_identifier="tr.sca.structural-cad-analyzer")
