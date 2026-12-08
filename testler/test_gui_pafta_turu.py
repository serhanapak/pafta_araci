"""A unit stop on a sheet whose titles are not a formwork plan says so in its own row (§44)."""
from types import SimpleNamespace


def _satirlar(window):
    tablo = window.results_table
    return [tablo.item(i, 0).text() for i in range(tablo.rowCount()) if tablo.item(i, 0)]


def test_unit_stop_shows_sheet_type_row():
    from PySide6.QtWidgets import QApplication

    from gui.app import MainWindow, _t
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    try:
        window._analysis_worker = SimpleNamespace(
            label_scale_suggestion=None, beam_layer_suggestion=None,
            sheet_type_hint={"durum": "KAT_PLANI_DEGIL_GIBI", "ornek_basliklar": ["S-S KESITI"]})
        window._analysis_failed("BirimBelirsizHatasi: birim belirlenemedi")
        assert _t("Sheet type") in _satirlar(window)
        window._analysis_worker = SimpleNamespace(label_scale_suggestion=None, beam_layer_suggestion=None,
                                                  sheet_type_hint=None)
        window._analysis_failed("BirimBelirsizHatasi: birim belirlenemedi")
        assert _t("Sheet type") not in _satirlar(window)
    finally:
        window._analysis_worker = None
        window.close()
        app.processEvents()
