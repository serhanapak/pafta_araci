"""Interface labels follow a language switch; unit warnings in every language."""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from gui import app
from gui import dil as arayuz_dili


def test_friendly_codes_follow_language_switch():
    onceki = arayuz_dili.DIL
    try:
        arayuz_dili.DIL = "en"
        ingilizce = app._friendly_code("KOLON")
        arayuz_dili.DIL = "sv"
        isvecce = app._friendly_code("KOLON")
    finally:
        arayuz_dili.DIL = onceki
    assert ingilizce == "Column candidate"
    assert isvecce == arayuz_dili._t("Column candidate", "sv") != ingilizce


def test_unit_warning_codes_are_language_independent():
    assert "KULLANICI_SECIMI_BASLIK_CELISKILI" in app._UNIT_WARNING_CODES
    assert "KULLANICI_SECIMI" not in app._UNIT_WARNING_CODES


def test_load_error_explains_what_to_do_and_keeps_detail():
    metin = app._load_error_text(OSError("File 'x.dxf' is not a DXF file."))
    assert "AUDIT / RECOVER" in metin and "OSError: File 'x.dxf' is not a DXF file." in metin
    assert app._load_error_text(FileNotFoundError(2, "No such file")).startswith(app._t(
        "The file was not found. It may have been moved, renamed or deleted."))
    # Unknown errors keep the plain technical text.
    assert app._load_error_text(ValueError("x")) == "ValueError: x"


def test_theme_preference_is_saved_and_validated(tmp_path, monkeypatch):
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    assert app._saved_theme() == "system"
    app._choose_theme("dark")
    assert app._saved_theme() == "dark"
    arayuz_dili.ayarlar().setValue(app._THEME_KEY, "neon")
    assert app._saved_theme() == "system"


def test_result_check_marks_follow_palette_and_remain_distinct():
    from types import SimpleNamespace

    from PySide6.QtGui import QBrush
    from PySide6.QtWidgets import QApplication, QTableWidget, QTableWidgetItem

    from gui import kontrol

    application = QApplication.instance() or QApplication([])
    table = QTableWidget(1, 6)
    table.setItem(0, 5, QTableWidgetItem())
    owner = SimpleNamespace(results_table=table)
    app.MainWindow._show_check_mark(owner, 0, kontrol.DOGRU)
    correct = table.item(0, 5)
    assert correct.text() == "✓"
    assert correct.foreground().style() == QBrush().style()
    app.MainWindow._show_check_mark(owner, 0, kontrol.YANLIS)
    assert correct.text() == "✗"
    assert correct.foreground().style() == QBrush().style()
    app.MainWindow._show_check_mark(owner, 0, None)
    assert correct.text() == ""
    assert correct.foreground().style() == QBrush().style()


def test_quick_start_is_offered_only_on_the_first_run(tmp_path, monkeypatch):
    monkeypatch.setenv("SCA_AYAR_DOSYASI", str(tmp_path / "ayar.ini"))
    assert app._first_run_pending() is True
    assert app._first_run_pending() is False
