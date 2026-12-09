"""SCA's supplied artwork and runtime identity; no analysis dependencies."""
from importlib import metadata
from pathlib import Path
import sys

from PySide6.QtCore import QEvent, QEventLoop, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QSplashScreen

from gui.dil import _t

VARLIKLAR = Path(__file__).resolve().parent / "varliklar" / "sca"
UYGULAMA_KIMLIGI = "SCA.StructuralCADAnalyzer"
UYGULAMA_ADI = "Structural CAD Analyzer"


def surum() -> str:
    # A source checkout uses its project metadata even when the local editable
    # install still has an older dist-info version. Frozen builds omit this
    # file and correctly fall back to the packaged distribution metadata.
    import tomllib
    source = Path(__file__).resolve().parent.parent / "pyproject.toml"
    if source.is_file():
        return str(tomllib.loads(source.read_text(encoding="utf-8"))["project"]["version"])
    if getattr(sys, "frozen", False):
        build_info = Path(getattr(sys, "_MEIPASS", "")) / "paketleme" / "build-info.json"
        if build_info.is_file():
            import json
            return str(json.loads(build_info.read_text(encoding="utf-8"))["version"])
    try:
        return metadata.version("pafta-araci")
    except metadata.PackageNotFoundError:
        # Never invent a release number when package metadata is unavailable.
        return _t("Development build")


def uygulama_ikonu() -> QIcon:
    icon = QIcon()
    for size in (16, 32, 48, 64, 128, 256, 512, 1024):
        icon.addFile(str(VARLIKLAR / f"icon_{size}.png"))
    return icon


def kimligi_kur(app: QApplication) -> None:
    if sys.platform == "win32":
        # Set before creating any native window so taskbar grouping uses SCA.
        import ctypes
        set_id = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
        set_id.argtypes = [ctypes.c_wchar_p]
        set_id.restype = ctypes.c_long
        result = set_id(UYGULAMA_KIMLIGI)
        if result < 0:
            raise OSError(f"SetCurrentProcessExplicitAppUserModelID: HRESULT={result:#x}")
    app.setApplicationName(UYGULAMA_ADI)
    app.setApplicationDisplayName(UYGULAMA_ADI)
    app.setApplicationVersion(surum())
    app.setWindowIcon(uygulama_ikonu())
    app.setDesktopFileName("sca")


def logo_yolu(dark: bool) -> Path:
    return VARLIKLAR / ("logo_dark.png" if dark else "logo_light.png")


class MarkaLogosu(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAccessibleName("SCA · Structural CAD Analyzer")
        self._yenile()

    def _yenile(self):
        dark = self.palette().window().color().lightness() < 128
        self.setPixmap(QPixmap(str(logo_yolu(dark))).scaled(
            200, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange):
            self._yenile()


class AcilisEkrani(QSplashScreen):
    """Shows the operation being executed; no timers or fabricated percentages."""
    def __init__(self):
        pixmap = QPixmap(str(VARLIKLAR / "splash.png")).scaled(
            720, 405, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        super().__init__(pixmap)
        self._asama = ""
        self._surum = surum()

    def asama(self, text: str):
        self._asama = text
        self.repaint()
        QApplication.processEvents(QEventLoop.ProcessEventsFlag.ExcludeUserInputEvents)

    def drawContents(self, painter: QPainter):
        painter.setPen(QColor("#f6fafb"))
        font = QFont(QApplication.font())
        font.setPointSize(10)
        painter.setFont(font)
        painter.drawText(30, self.height() - 37, f"SCA · {self._surum}")
        painter.drawText(30, self.height() - 15, self._asama)

    def mousePressEvent(self, event):
        # A click must not dismiss the only visible startup status.
        event.ignore()
