"""The count interval and the overlap findings in the results panel (Astra A01)."""
import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import ezdxf
import pytest
from PySide6.QtWidgets import QApplication

from testler.test_gui_ux_duzeltmeleri import _bekle


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def _plan(path, kopya):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for i in range(4):
        x = i * 500.0
        msp.add_lwpolyline([(x, 0), (x + 40, 0), (x + 40, 60), (x, 60)], close=True, dxfattribs={"layer": "KOLON"})
    if kopya:      # the first column once more, 0.3 to the right, and the second one turned by 20 degrees
        msp.add_lwpolyline([(0.3, 0), (40.3, 0), (40.3, 60), (0.3, 60)], close=True, dxfattribs={"layer": "KOLON"})
        c, s = math.cos(math.radians(20.0)), math.sin(math.radians(20.0))
        msp.add_lwpolyline([(520 + (x - 520) * c - (y - 30) * s, 30 + (x - 520) * s + (y - 30) * c)
                            for x, y in ((500, 0), (540, 0), (540, 60), (500, 60))],
                           close=True, dxfattribs={"layer": "KOLON"})
    doc.saveas(path)


def _analiz(qapp, tmp_path, monkeypatch, kopya):
    from gui.app import MainWindow
    path = tmp_path / "plan.dxf"
    _plan(path, kopya)
    win = MainWindow()
    monkeypatch.setattr(win, "_confirm_memory_for_analysis", lambda: True)
    win.resize(1200, 800)
    win.show()
    win.open_drawing(str(path))
    _bekle(qapp, lambda: win._load_worker is None and bool(win.records))
    win.unit_combo.setCurrentIndex(win.unit_combo.findData("cm"))
    win._start_analysis(whole_plan=True)
    _bekle(qapp, lambda: win._analysis_worker is None)
    assert win._last_report is not None
    return win


def _satirlar(win, kategori):
    table = win.results_table
    return [[table.item(r, c).text() for c in range(5)] for r in range(table.rowCount())
            if table.item(r, 0).text() == kategori]


def test_sayim_araligi_ve_bulgular_sonuc_panelinde(qapp, tmp_path, monkeypatch):
    win = _analiz(qapp, tmp_path, monkeypatch, kopya=True)
    try:
        report = win._last_report
        assert report.kolon_sayisi == 6
        assert report.dikey_ortusme_denetimi["sayim"] == {"aday": 6, "en_az": 4, "en_az_ust": 4, "en_az_kesin": True,
                                                          "en_cok": 6, "ortusen_eleman": 4, "grup": 2}
        (sayac,) = _satirlar(win, "Counters")
        assert "Vertical classes: columns 6" in sayac[1]
        assert "overlapping outlines: 4 to 6 separate elements" in sayac[1]
        gruplar = {satir[1] for satir in _satirlar(win, "Finding group")}
        assert {"Same vertical outline drawn more than once", "Vertical outlines overlap in plan",
                "Vertical-element count is an interval"} <= gruplar
        bulgular = _satirlar(win, "Finding")
        kodlar = [b.kod for b in report.bulgular]
        assert len(bulgular) == len(kodlar)
        assert kodlar.count("DIKEY_KONTUR_TEKRARI") == 1 and kodlar.count("DIKEY_KONTUR_ORTUSUYOR") == 1
    finally:
        win._analysis_worker = None
        win.close()
        qapp.processEvents()


def test_ortusme_yoksa_sayac_satiri_degismez(qapp, tmp_path, monkeypatch):
    win = _analiz(qapp, tmp_path, monkeypatch, kopya=False)
    try:
        (sayac,) = _satirlar(win, "Counters")
        assert "Vertical classes: columns 4" in sayac[1] and "overlapping" not in sayac[1]
        assert not any("outline" in satir[1] for satir in _satirlar(win, "Finding group"))
    finally:
        win._analysis_worker = None
        win.close()
        qapp.processEvents()
