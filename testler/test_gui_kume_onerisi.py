"""A unit stop lists drawing regions whose own labels state a scale, as information only (docs §70)."""
from types import SimpleNamespace


def _kume(n, olcek="1/50 (çizim birimi m)"):
    return {"bolge": (0.0, 0.0, 10.0 + n, 5.0), "tur": "KALIP", "cm_per_birim": 5000.0, "olcek": olcek,
            "kolon_katmani": "KOLON", "eslesme_adedi": n}


def test_unit_stop_lists_cluster_scales_without_offering_anything(monkeypatch):
    from PySide6.QtWidgets import QApplication

    from gui.app import MainWindow, _t
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    sorulan = []
    monkeypatch.setattr(window, "_offer_label_scale", lambda *a, **k: sorulan.append(a))
    try:
        window._analysis_worker = SimpleNamespace(
            label_scale_suggestion=None, beam_layer_suggestion=None, sheet_type_hint=None,
            cluster_scale_suggestions=[_kume(n) for n in (6, 18, 7, 9, 12, 5, 30)])
        window._analysis_failed("BirimBelirsizHatasi: birim belirlenemedi")
        tablo = window.results_table
        satirlar = [i for i in range(tablo.rowCount()) if tablo.item(i, 0).text() == _t("Drawing region")]
        assert len(satirlar) == 5                      # the five with most matches
        assert "30" in tablo.item(satirlar[0], 4).text() and "1/50" in tablo.item(satirlar[0], 4).text()
        assert sorulan == []                           # nothing is offered or applied
        window._analysis_worker = SimpleNamespace(label_scale_suggestion=None, beam_layer_suggestion=None,
                                                  sheet_type_hint=None)
        window._analysis_failed("BirimBelirsizHatasi: birim belirlenemedi")
        assert all(tablo.item(i, 0).text() != _t("Drawing region") for i in range(tablo.rowCount()))
    finally:
        window._analysis_worker = None
        window.close()
        app.processEvents()
