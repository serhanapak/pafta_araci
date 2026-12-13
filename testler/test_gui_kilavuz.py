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


def test_shortcut_keys_and_mouse_actions_are_told_apart():
    from gui.app import _shortcuts_html

    sayfa = _shortcuts_html("F3 / Shift+F3  next\nMausrad  zoom\n+ / −  zoom")
    satirlar = sayfa.split("<tr>")[1:]
    assert "<i>" not in satirlar[0] and satirlar[0].count("<span") == 2
    assert "<i>Mausrad</i>" in satirlar[1]
    assert "<i>" not in satirlar[2]


def test_next_uncertain_walks_uncertain_rows_and_wraps(qapp):
    from PySide6.QtGui import QPainterPath

    window = MainWindow()
    try:
        yol = QPainterPath()
        yol.addRect(0, 0, 10, 10)
        for kategori in ("columns", "uncertain", "beams", "walls_uncertain", "uncertain"):
            window._append_result_row("k", "r", "s", "h", "d", overlay_path=yol, overlay_category=kategori)
        gidilen = []
        for _ in range(4):
            window._go_to_uncertain(1)
            gidilen.append(window.results_table.currentRow())
        assert gidilen == [1, 3, 4, 1]
        window._go_to_uncertain(-1)
        assert window.results_table.currentRow() == 4
        window.results_table.setRowHidden(3, True)
        window.results_table.setCurrentCell(1, 0)
        window._go_to_uncertain(1)
        assert window.results_table.currentRow() == 4
    finally:
        window.close()


def test_status_bar_names_the_engine_stage(qapp):
    window = MainWindow()
    try:
        window._busy_start("Analysis running in background…")
        window._busy_started -= 75
        window._analysis_stage("kiris")
        mesaj = window.statusBar().currentMessage()
        assert "beams" in mesaj and "1 min 15 s" in mesaj
        window._analysis_stage("bilinmeyen")
        assert "beams" in window.statusBar().currentMessage()
        window._busy_stop()
    finally:
        window.close()


def test_check_marks_are_saved_per_drawing_and_restored(qapp, tmp_path):
    from gui import kontrol

    window = MainWindow()
    try:
        window._kontrol_deposu = kontrol.KontrolDeposu(tmp_path / "k.json")
        window._source_sha256 = "a" * 64
        window._append_result_row("k", "r", "s", "1F2", "d", overlay_category="columns")
        window._append_result_row("k", "r", "s", "", "d", overlay_category="columns")
        window.results_table.setCurrentCell(0, 0)
        window._mark_current_result(kontrol.YANLIS)
        assert window.results_table.item(0, 5).text() == "✗"
        window.results_table.setCurrentCell(1, 0)
        window._mark_current_result(kontrol.DOGRU)  # no handle: not saved
        assert window.results_table.item(1, 5).text() == ""
        yeniden = kontrol.KontrolDeposu(tmp_path / "k.json")
        assert yeniden.isaretler("a" * 64) == {"columns|1F2": kontrol.YANLIS}
        assert yeniden.isaretler("b" * 64) == {}
        window.results_table.setRowCount(0)
        window._check_cache = None
        window._append_result_row("k", "r", "s", "1F2", "d", overlay_category="columns")
        assert window.results_table.item(0, 5).text() == "✗"
        window.results_table.setCurrentCell(0, 0)
        window._mark_current_result(None)
        assert kontrol.KontrolDeposu(tmp_path / "k.json").isaretler("a" * 64) == {}
    finally:
        window.close()


def test_check_store_ignores_a_damaged_file(tmp_path):
    from gui import kontrol

    yol = tmp_path / "k.json"
    yol.write_text("{bozuk", encoding="utf-8")
    depo = kontrol.KontrolDeposu(yol)
    assert depo.isaretler("x") == {}
    depo.isaretle("x", "beams", "AB", kontrol.DOGRU)
    assert kontrol.KontrolDeposu(yol).isaretler("x") == {"beams|AB": kontrol.DOGRU}


def test_fallback_data_folder_follows_the_platform(monkeypatch, tmp_path):
    import sys
    from gui import kontrol

    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
    assert kontrol.yedek_veri_dizini() == tmp_path / "Roaming" / "Structural CAD Analyzer"
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg"))
    assert kontrol.yedek_veri_dizini() == tmp_path / "xdg" / "Structural CAD Analyzer"


def test_check_marks_export_without_file_names(qapp, tmp_path, monkeypatch):
    import json
    from gui import kontrol
    from gui import app as app_modul

    window = MainWindow()
    try:
        window._kontrol_deposu = kontrol.KontrolDeposu(tmp_path / "k.json")
        # The marks are keyed by the drawing's digest; export checks that the
        # file on disk still has it (Codex B2), so the file exists here.
        kaynak = tmp_path / "GIZLI MUSTERI.dwg"
        kaynak.write_bytes(b"synthetic drawing bytes")
        window._source_sha256 = "d" * 64
        monkeypatch.setattr("gui.kaynak_surumu.source_sha256",
                            lambda yol: "d" * 64 if Path(yol) == kaynak else pytest.fail(str(yol)))
        window._file_path = str(kaynak)
        window._append_result_row("Kolon", "S1 30/60", "kanıt", "1F2", "ayrıntı", overlay_category="columns")
        window.results_table.setCurrentCell(0, 0)
        window._mark_current_result(kontrol.DOGRU)
        hedef = tmp_path / "cikti.json"
        monkeypatch.setattr(app_modul.QFileDialog, "getSaveFileName", lambda *a, **k: (str(hedef), ""))
        window._export_check_marks()
        veri = json.loads(hedef.read_text(encoding="utf-8"))
        assert veri["cizim_sha256"] == "d" * 64
        assert veri["kayitlar"][0]["durum"] == "dogru" and veri["kayitlar"][0]["satir"]["sonuc"] == "S1 30/60"
        assert "GIZLI" not in hedef.read_text(encoding="utf-8")
    finally:
        window.close()
