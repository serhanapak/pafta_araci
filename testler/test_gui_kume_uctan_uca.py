"""End to end in the window: a two-scale sheet stops, lists its drawing regions, and a picked region gets its own scale offer."""
import os
import random
import time

import ezdxf

from tools import region_audit as ra


def _bekle(app, kosul, sure=60):
    from PySide6.QtTest import QTest
    son = time.monotonic() + sure
    while not kosul() and time.monotonic() < son:
        app.processEvents()
        QTest.qWait(10)
    assert kosul()


def test_two_scale_sheet_from_stop_to_region_scale_offer(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QApplication

    from gui.app import MainWindow, _t
    monkeypatch.setattr(ra, "YAZI", 0.004)
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 0
    x = 0.0
    for i, olcek in enumerate((5000.0, 2000.0)):   # paper metres, 1/50 and 1/20
        kutu, _n = ra._plan(doc.modelspace(), random.Random(i), x, 0.0, olcek, kirisler_iki_yonde=True)
        x = kutu[2] + 1.0
    yol = tmp_path / "iki_olcek.dxf"
    doc.saveas(yol)

    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    teklifler = []
    monkeypatch.setattr(window, "_confirm_memory_for_analysis", lambda: True)
    monkeypatch.setattr(window, "_offer_label_scale", lambda oneri, kiris=None: teklifler.append(oneri))
    try:
        window.resize(1400, 800)
        window.show()
        window.open_drawing(str(yol))
        _bekle(app, lambda: window._load_worker is None and bool(window.records))
        window._start_analysis(whole_plan=True)
        _bekle(app, lambda: window._analysis_worker is None)
        tablo = window.results_table
        satirlar = [i for i in range(tablo.rowCount()) if tablo.item(i, 0).text() == _t("Drawing region")]
        dokum = [[tablo.item(i, c).text()[:140] for c in (0, 1, 2, 4)] for i in range(tablo.rowCount())]
        assert len(satirlar) == 2 and teklifler == [], dokum
        assert window._plan_combo_action.isVisible() and window.plan_combo.count() == 3
        hedef = os.environ.get("SCA_TEST_EKRAN")
        if hedef:
            app.processEvents()
            window.grab().save(hedef)
        olcekler = set()
        for secim in (1, 2):
            window._plan_chosen(secim)
            assert window._region_bounds == window._plan_regions[secim - 1].bolge
            window._start_analysis()
            _bekle(app, lambda: window._analysis_worker is None)
            assert len(teklifler) == secim                 # the region's own scale is offered, not applied
            olcekler.add(teklifler[-1].cm_per_birim)
        assert olcekler == {5000.0, 2000.0}
    finally:
        window._analysis_worker = None
        window.close()
        app.processEvents()
