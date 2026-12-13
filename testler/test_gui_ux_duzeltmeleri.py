"""Interface defects from the Windows field test (2026-12-13).

Each test reproduces one reported defect on synthetic input.
"""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def window(qapp):
    from gui.app import MainWindow
    win = MainWindow()
    yield win
    win.close()


def test_iptal_eski_birim_durmasini_ekranda_birakmaz(window):
    window._unit_code = 4
    window._set_unit_status("UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred", warning=True)
    window._analysis_cancelled()
    text = window.unit_warning_label.text()
    assert "AMBIGUOUS" not in text
    assert text.startswith("UNIT UNVERIFIED") and "$INSUNITS=4" in text
    assert "AMBIGUOUS" not in window.unit_status_statusbar.text()


def _stop_result(code, header, candidate, sources):
    from pafta.birim import BirimSonuc
    from pafta.rapor import Bulgu
    return BirimSonuc(None, header, 0.4, sources, [Bulgu(code, "HATA", "engine message")],
                      sources, sources, candidate)


@pytest.mark.parametrize("code,header,candidate,sources,needle", [
    ("BIRIM_BELIRSIZ", None, None, 1, "this drawing area gave 1"),
    ("BIRIM_BASLIK_UYUSMUYOR", "mm", "cm", 9, "header says mm, but the measured column sizes indicate cm"),
    ("BIRIM_GEO_TUTARSIZ", "cm", None, 7, "point to different units"),
    ("BIRIM_YALNIZ_CIZGI_KOLON", "cm", None, 0, "only with separate lines"),
])
def test_birim_durmasi_kanitla_aciklanir(window, code, header, candidate, sources, needle):
    from pafta.birim import BirimBelirsizHatasi
    from pafta.birim import MIN_ORNEK

    class Worker:
        sheet_type_hint = None
        label_scale_suggestion = None
        cluster_scale_suggestions = []
        unit_result = _stop_result(code, header, candidate, sources)

    window._analysis_worker = Worker()
    try:
        window._analysis_failed(f"{BirimBelirsizHatasi.__name__}: engine text")
    finally:
        window._analysis_worker = None
    rows = {window.results_table.item(r, 0).text(): r for r in range(window.results_table.rowCount())}
    assert "Unit safety" in rows                       # the stop itself is still reported
    row = rows["Unit evidence"]
    cell = lambda c: window.results_table.item(row, c).text()
    assert f"Sources: {sources}/{MIN_ORNEK}" in cell(1)
    assert cell(2) == code
    assert needle in cell(4) and "Unit list" in cell(4)
    from PySide6.QtCore import Qt
    props = window.results_table.item(row, 0).data(Qt.ItemDataRole.UserRole)
    assert props["Independent column sections"] == f"{sources} / {MIN_ORNEK}"
    assert "AMBIGUOUS" in window.unit_warning_label.text()


def test_birim_kaniti_yoksa_ek_satir_yok(window):
    from gui.app import _unit_stop_explanation
    assert _unit_stop_explanation(None) is None


def test_bulgular_tur_ve_onem_derecesine_gore_gruplanir(window):
    from pafta.hata import Bulgu
    findings = ([Bulgu("KOLON_BOYUT", "UYARI", "m", handle=f"H{i % 40}") for i in range(300)]
                + [Bulgu("BIRIM_X", "HATA", "m", handle="A1")]
                + [Bulgu("NOT_Y", "BILGI", "m") for _ in range(3)])
    axis = [Bulgu("AKS_Z", "UYARI", "m", handle="B") for _ in range(5)]
    window.results_table.setRowCount(0)
    window._append_finding_groups(findings, axis)
    rows = [(window.results_table.item(r, 0).text(), window.results_table.item(r, 2).text(),
             window.results_table.item(r, 4).text()) for r in range(window.results_table.rowCount())]
    assert [r[0] for r in rows] == ["Finding group"] * 4
    from gui.bicim import _friendly_code
    assert [r[1] for r in rows] == [_friendly_code(s) for s in ("HATA", "UYARI", "UYARI", "BILGI")]
    assert rows[1][2].startswith("300 findings · 40 distinct source handles")
    assert rows[2][2].startswith("5 findings · 1 distinct")
    # Double-click lists the group; the group rows never replace the findings' own rows.
    window._zoom_to_result_row(1, 0)
    assert window.results_filter.text() == _friendly_code("KOLON_BOYUT")


def test_tek_bulguda_grup_satiri_yok(window):
    from pafta.hata import Bulgu
    window.results_table.setRowCount(0)
    window._append_finding_groups([Bulgu("A", "UYARI", "m")], [])
    assert window.results_table.rowCount() == 0


def _bekle(app, kosul, sure=60):
    import time
    from PySide6.QtTest import QTest
    son = time.monotonic() + sure
    while not kosul() and time.monotonic() < son:
        app.processEvents()
        QTest.qWait(10)
    assert kosul()


def _plan_dxf(path):
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    for name in ("KOLON", "KIRIS"):
        doc.layers.add(name)
    msp = doc.modelspace()
    for x in (0, 500, 1000):
        for y in (0, 400):
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 50), (x, y + 50)],
                               close=True, dxfattribs={"layer": "KOLON"})
    for y in (10, 40):
        msp.add_line((30, y), (500, y), dxfattribs={"layer": "KIRIS"})
    msp.add_text("K101 30/50", dxfattribs={"layer": "KIRIS", "insert": (200, 60), "height": 10})
    doc.saveas(path)


@pytest.fixture
def analysed(qapp, tmp_path, monkeypatch):
    """A window that has analysed a small synthetic plan (explicit cm, whole drawing)."""
    from gui.app import MainWindow
    path = tmp_path / "plan.dxf"
    _plan_dxf(path)
    win = MainWindow()
    monkeypatch.setattr(win, "_confirm_memory_for_analysis", lambda: True)
    try:
        win.resize(1200, 800)
        win.show()
        win.open_drawing(str(path))
        _bekle(qapp, lambda: win._load_worker is None and bool(win.records))
        win.unit_combo.setCurrentIndex(win.unit_combo.findData("cm"))
        win._start_analysis(whole_plan=True)
        _bekle(qapp, lambda: win._analysis_worker is None)
        assert win._last_report is not None
        yield win
    finally:
        from shiboken6 import isValid
        if isValid(win):                    # a language change replaces (and deletes) the window
            win._analysis_worker = None
            win.close()
        qapp.processEvents()


def test_gruplama_bulgu_satirlarini_korur(analysed):
    table = analysed.results_table
    first = [table.item(r, 0).text() for r in range(table.rowCount())]
    report, axis = analysed._last_report, analysed._last_axis_report
    assert first.count("Finding") == len(report.bulgular)
    assert first.count("Axis finding") == len(axis.bulgular)
    groups = {(b.siddet, b.kod) for b in [*report.bulgular, *axis.bulgular]}
    assert first.count("Finding group") == (len(groups) if len(report.bulgular) + len(axis.bulgular) >= 2 else 0)


@pytest.mark.parametrize("language", ["en", "tr", "de"])
def test_sonuc_paneli_pencereyi_genisletmez_ve_gorunumu_kaydirmaz(qapp, tmp_path, language, monkeypatch):
    from gui import dil
    from gui.app import MainWindow
    monkeypatch.setattr(dil, "DIL", language)
    path = tmp_path / "plan.dxf"
    _plan_dxf(path)
    win = MainWindow()
    try:
        win.resize(780, 600)
        win.show()
        win.open_drawing(str(path))
        _bekle(qapp, lambda: win._load_worker is None and bool(win.records))
        qapp.processEvents()
        view = win.view
        before = view.mapToScene(view.viewport().rect().center())
        width = win.width()
        win._set_unit_status("UNIT: cm · user choice · conflict · DXF $INSUNITS=4 (mm); geometric hypothesis: "
                             "cm; analysis unit: cm; geometry and coordinates remain raw CAD units; "
                             "physical prescreen: conditional", warning=True)
        win.results_dock.show()
        qapp.processEvents()
        after = view.mapToScene(view.viewport().rect().center())
        assert win.width() == width
        assert win.results_dock.minimumSizeHint().width() < 400
        pixel = 1.0 / view.transform().m11()
        assert abs(after.x() - before.x()) <= 2 * pixel and abs(after.y() - before.y()) <= 2 * pixel
    finally:
        win.close()


def _palette(dark):
    from PySide6.QtGui import QColor, QPalette
    pal = QPalette()
    window, text, base = (("#202124", "#f2f2f2", "#2b2b2b") if dark else ("#f3f3f3", "#1a1a1a", "#ffffff"))
    for role, color in ((QPalette.ColorRole.Window, window), (QPalette.ColorRole.Button, window),
                        (QPalette.ColorRole.Base, base), (QPalette.ColorRole.WindowText, text),
                        (QPalette.ColorRole.Text, text), (QPalette.ColorRole.ButtonText, text)):
        pal.setColor(role, QColor(color))
    return pal


def _contrast(a, b):
    def lum(c):
        def ch(v):
            v /= 255.0
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * ch(c.red()) + 0.7152 * ch(c.green()) + 0.0722 * ch(c.blue())
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_tema_degisince_katman_adlari_birim_satiri_ve_simgeler_okunur(qapp, tmp_path):
    from PySide6.QtGui import QColor, QPalette
    from gui.app import MainWindow
    original = qapp.palette()
    path = tmp_path / "plan.dxf"
    _plan_dxf(path)
    qapp.setPalette(_palette(dark=True))
    win = MainWindow()
    try:
        win.show()
        win.open_drawing(str(path))
        _bekle(qapp, lambda: win._load_worker is None and bool(win.records))
        win._set_unit_status("UNIT: cm · user choice · verified", warning=False)
        dark_icon = win.analyze_action.icon().pixmap(18, 18).toImage()
        qapp.setPalette(_palette(dark=False))
        _bekle(qapp, lambda: not getattr(win, "_theme_refresh_pending", False), sure=5)
        qapp.processEvents()
        base = win.layer_tree.palette().color(QPalette.ColorRole.Base)
        for index in range(win.layer_tree.topLevelItemCount()):
            fg = win.layer_tree.topLevelItem(index).foreground(2).color()
            assert _contrast(fg, base) >= 4.5
        window_bg = win.palette().color(QPalette.ColorRole.Window)
        style = win.unit_warning_label.styleSheet()
        color = QColor(style.split("color:")[1].split(";")[0].strip())
        assert _contrast(color, window_bg) >= 4.5
        light_icon = win.analyze_action.icon().pixmap(18, 18).toImage()
        assert light_icon != dark_icon                     # icons redrawn for the light toolbar
    finally:
        win.close()
        qapp.setPalette(original)


def test_dil_degisimi_analiz_sonuclarini_korur(analysed, qapp, monkeypatch):
    from pathlib import Path
    from gui import app as app_module
    from gui import dil
    monkeypatch.setattr(dil, "dili_kaydet", lambda code: None)
    monkeypatch.setattr(app_module, "_install_qt_translation", lambda code: True)
    old = analysed
    report, axis = old._last_report, old._last_axis_report
    output = old._analysis_output_path
    assert output and Path(output).is_file()
    count_before = sum(old.results_table.item(r, 0).text() in ("Finding", "Axis finding")
                       for r in range(old.results_table.rowCount()))
    before = set(app_module._OPEN_WINDOWS)
    try:
        dil.dil_degistir("de")
        old._rebuild_in_language()
        new = next(w for w in app_module._OPEN_WINDOWS if w not in before)
        monkeypatch.setattr(new, "_confirm_memory_for_analysis", lambda: True)
        _bekle(qapp, lambda: new._load_worker is None and new._last_report is not None)
        assert new._last_report is report and new._last_axis_report is axis
        assert new._analysis_output_path == output and Path(output).is_file()   # old window's close kept it
        assert new.unit_combo.currentData() == "cm"
        labels = [new.results_table.item(r, 0).text() for r in range(new.results_table.rowCount())]
        assert sum(label in (dil._t("Finding", "de"), dil._t("Axis finding", "de")) for label in labels) == count_before
        assert dil._t("Language", "de") in labels
        assert new.export_result_action.isEnabled()
        new.close()
        qapp.processEvents()
        assert not Path(output).exists()                  # the new owner cleans up on close
    finally:
        dil.dil_degistir("en")
        for w in list(app_module._OPEN_WINDOWS):
            if w not in before:
                w._analysis_worker = None
                w.close()
                app_module._OPEN_WINDOWS.remove(w)
        qapp.processEvents()


def test_dil_degisiminde_kaynak_degistiyse_sonuclar_atilir(analysed, qapp, monkeypatch):
    from pathlib import Path
    from gui import app as app_module
    from gui import dil
    monkeypatch.setattr(dil, "dili_kaydet", lambda code: None)
    monkeypatch.setattr(app_module, "_install_qt_translation", lambda code: True)
    output = analysed._analysis_output_path
    with open(analysed._file_path, "a", encoding="utf-8") as stream:
        stream.write("999\nchanged\n")
    before = set(app_module._OPEN_WINDOWS)
    try:
        analysed._rebuild_in_language()
        new = next(w for w in app_module._OPEN_WINDOWS if w not in before)
        _bekle(qapp, lambda: new._load_worker is None and getattr(new, "_carried_state", None) is None)
        assert new._last_report is None
        assert not Path(output).exists()
    finally:
        for w in list(app_module._OPEN_WINDOWS):
            if w not in before:
                w.close()
                app_module._OPEN_WINDOWS.remove(w)
        qapp.processEvents()


def test_dil_degisimi_paftayi_diskten_yeniden_okumaz(analysed, qapp, monkeypatch):
    """The new window takes over the read document and its temporary files (no second read)."""
    from pathlib import Path
    from gui import app as app_module
    from gui import dil
    monkeypatch.setattr(dil, "dili_kaydet", lambda code: None)
    monkeypatch.setattr(app_module, "_install_qt_translation", lambda code: True)
    old = analysed
    doc, owner, snapshot = old._doc_for_color, old._reader_tempdir, old._analysis_source_path
    records = len(old.records)
    reads = []
    import pafta.dxf_onfiltre as onfiltre
    original = onfiltre.dxf_oku_ayiklayarak
    monkeypatch.setattr(onfiltre, "dxf_oku_ayiklayarak", lambda *a, **k: (reads.append(a), original(*a, **k))[1])
    before = set(app_module._OPEN_WINDOWS)
    try:
        dil.dil_degistir("de")
        old._rebuild_in_language()
        new = next(w for w in app_module._OPEN_WINDOWS if w not in before)
        monkeypatch.setattr(new, "_confirm_memory_for_analysis", lambda: True)
        _bekle(qapp, lambda: new._load_worker is None and new._last_report is not None)
        assert reads == []                                   # nothing read from disk again
        assert new._doc_for_color is doc and new._reader_tempdir is owner
        assert new._analysis_source_path == snapshot and Path(snapshot).is_file()   # old close kept it
        assert len(new.records) == records
        new._start_analysis(whole_plan=True)                 # the handed-over document still analyses
        _bekle(qapp, lambda: new._analysis_worker is None)
        assert new._last_report is not None
        new.close()
        qapp.processEvents()
        assert not Path(snapshot).exists()                   # the new owner cleans up on close
    finally:
        dil.dil_degistir("en")
        for w in list(app_module._OPEN_WINDOWS):
            if w not in before:
                w._analysis_worker = None
                w.close()
                app_module._OPEN_WINDOWS.remove(w)
        qapp.processEvents()


def test_sonuc_paneli_genis_yazi_tipinde_de_daralir_dugmeler_kisalir(qapp, monkeypatch):
    """Windows CI: with its wider fonts the two "uncertain" buttons alone made
    the results panel 484–544 px wide (labels never shrink below their text).
    A large font stands in for those metrics on every platform."""
    from PySide6.QtGui import QFont
    from gui import dil
    from gui.app import MainWindow
    monkeypatch.setattr(dil, "DIL", "de")
    win = MainWindow()
    try:
        font = QFont(win.font())
        font.setPointSizeF(font.pointSizeF() * 2.5)
        win.setFont(font)
        win.resize(1600, 700)
        win.show()
        win.results_dock.show()
        qapp.processEvents()
        prev, nxt = win.previous_uncertain_button, win.next_uncertain_button
        full = (dil._t("◀ Previous uncertain"), dil._t("Next uncertain ▶"))
        assert (prev.text(), nxt.text()) == full                 # room: full labels
        assert win.results_dock.minimumSizeHint().width() < 400
        wide = prev.width()
        dock = win.results_dock
        dock.setFloating(True)                                  # a panel only as wide as it allows
        dock.setFont(font)                                      # a floating panel is its own window
        dock.resize(dock.minimumSizeHint().width(), 300)
        qapp.processEvents()
        assert dock.width() < 400
        assert (prev.text(), nxt.text()) == ("◀", "▶")          # no room: short labels
        assert prev.toolTip() and nxt.toolTip()                 # meaning kept in the tooltip
        assert prev.sizeHint().width() >= wide                  # still asks for the full label
        dock.resize(1500, 300)
        qapp.processEvents()
        assert (prev.text(), nxt.text()) == full
    finally:
        win.close()
