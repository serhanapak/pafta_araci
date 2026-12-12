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
