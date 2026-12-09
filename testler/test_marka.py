from pathlib import Path
import tomllib

from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication

from gui.marka import AcilisEkrani, VARLIKLAR, kimligi_kur, logo_yolu, surum


def test_identity_uses_project_version_and_supplied_icons():
    app = QApplication.instance() or QApplication([])
    kimligi_kur(app)
    project = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text())
    assert app.applicationName() == app.applicationDisplayName() == "Structural CAD Analyzer"
    assert app.applicationVersion() == surum() == project["project"]["version"]
    assert app.desktopFileName() == "sca"
    assert not app.windowIcon().isNull()
    for size in (16, 32, 48, 64, 128, 256, 512, 1024):
        pixmap = QPixmap(str(VARLIKLAR / f"icon_{size}.png"))
        assert pixmap.width() == pixmap.height() == size
    assert (VARLIKLAR / "SCA.icns").read_bytes().startswith(b"icns")
    assert (VARLIKLAR / "SCA.ico").read_bytes().startswith(b"\x00\x00\x01\x00")
    assert logo_yolu(True).name == "logo_dark.png"
    assert logo_yolu(False).name == "logo_light.png"


def test_startup_displays_actual_operation_until_window_is_ready():
    app = QApplication.instance() or QApplication([])
    splash = AcilisEkrani()
    splash.show()
    try:
        splash.asama("Loading actual modules")
        assert splash.isVisible()
        assert splash._asama == "Loading actual modules"
        assert splash._surum == surum()
        splash.asama("Preparing actual workspace")
        assert splash._asama == "Preparing actual workspace"
    finally:
        splash.close()
