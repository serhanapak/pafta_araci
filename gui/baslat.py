"""Display real startup status before importing the desktop/analysis modules."""
import sys
import os


def main(argv=None) -> int:
    # argparse owns help/errors without opening an unnecessary startup window.
    if any(arg in ("-h", "--help") for arg in (sys.argv[1:] if argv is None else argv)):
        from gui.app import main as desktop_main
        return desktop_main(argv)
    from PySide6.QtCore import QCoreApplication
    from gui.grafik_oturumu import baslangic_izinli_mi
    QCoreApplication.setApplicationName("Structural CAD Analyzer")
    if not baslangic_izinli_mi():
        return 2
    from PySide6.QtWidgets import QApplication
    from gui import gunluk
    from gui.dil import _t
    from gui.marka import AcilisEkrani, kimligi_kur

    if sys.platform.startswith("linux"):
        os.environ.setdefault("RESOURCE_NAME", "sca")
    app = QApplication.instance() or QApplication(sys.argv[:1])
    kimligi_kur(app)
    gunluk.kur()
    splash = AcilisEkrani()
    splash.show()
    splash.asama(_t("Loading application modules…"))
    try:
        from gui.app import main as desktop_main
        return desktop_main(argv, startup=(app, splash))
    finally:
        splash.close()
