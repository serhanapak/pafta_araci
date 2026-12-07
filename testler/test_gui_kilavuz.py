"""User guide: a file per language, same sections, opened from Help (F1)."""
import os
import re
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication, QTextBrowser

from gui import dil
from gui.app import MainWindow, kullanim_kilavuzu

KLASOR = Path(__file__).resolve().parents[1] / "gui" / "kilavuz"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def _bolumler(metin):
    return re.findall(r"^## (\d+)\.", metin, re.M)


def test_every_guide_file_has_the_same_numbered_sections():
    ingilizce = _bolumler(kullanim_kilavuzu("en"))
    assert len(ingilizce) == 15
    for yol in sorted(KLASOR.glob("kilavuz_*.md")):
        kod = yol.stem.split("_", 1)[1]
        assert kod in dil.DILLER, yol.name
        assert _bolumler(yol.read_text(encoding="utf-8")) == ingilizce, yol.name


def test_guide_falls_back_to_english():
    assert kullanim_kilavuzu("tr").startswith("# SCA Kullanım Kılavuzu")
    for kod in dil.DILLER:
        assert kullanim_kilavuzu(kod).strip()
    assert kullanim_kilavuzu("xx") == kullanim_kilavuzu("en")


def test_guide_states_code_thresholds_from_the_profiles():
    from pafta.yonetmelik import PROFILLER

    tbdy, en = PROFILLER["TBDY2018"], PROFILLER["EN1998-1"]
    metin = kullanim_kilavuzu("en")
    assert f"{tbdy.kolon_min_dikdortgen_cm * 10:.0f} mm" in metin
    assert f"{tbdy.kolon_min_dairesel_cm * 10:.0f} mm" in metin
    assert f"{en.kolon_min_dikdortgen_cm * 10:.0f} mm" in metin


def test_help_menu_opens_the_guide(qapp):
    window = MainWindow()
    try:
        eylem = next(a for a in window.findChildren(type(window.menuBar().actions()[0]))
                     if a.shortcut().toString() == "F1")
        eylem.trigger()
        qapp.processEvents()
        tarayici = window._guide_dialog.findChild(QTextBrowser)
        assert "Quick start" in tarayici.toPlainText()
        window._guide_dialog.close()
    finally:
        window.close()


def test_shortcuts_page_is_a_two_column_table():
    from gui.app import _shortcuts_html

    sayfa = _shortcuts_html("Ctrl+O  open drawing\nMouse wheel  zoom at the pointer")
    assert sayfa.count("<tr>") == 2
    assert "Open drawing" in sayfa and "Zoom at the pointer" in sayfa
    assert "Ctrl+O</span>" in sayfa.replace("&nbsp;", "")


def test_quick_start_page_has_numbered_steps_and_a_note():
    from gui.app import _quick_start_html

    sayfa = _quick_start_html("1. Press 2 · Analyze region.\n2. Read it.\n\nA note.",
                              ("2 · Analyze region",))
    assert sayfa.count("<li") == 2
    assert "<b>2 · Analyze region</b>" in sayfa
    assert "A note." in sayfa.split("</ol>", 1)[1]


@pytest.mark.parametrize("kod,iptal", [("tr", "İptal"), ("de", "Abbrechen"), ("fr", "Annuler"),
                                       ("it", "Annulla"), ("es", "Cancelar"), ("sv", "Avbryt")])
def test_qt_standard_buttons_follow_the_interface_language(qapp, kod, iptal):
    from PySide6.QtWidgets import QDialogButtonBox

    from gui.app import _install_qt_translation

    try:
        assert _install_qt_translation(kod)
        kutu = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        assert kutu.button(QDialogButtonBox.StandardButton.Cancel).text() == iptal
    finally:
        _install_qt_translation("en")
