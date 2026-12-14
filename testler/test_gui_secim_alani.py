"""Pick area and plan list of the results view (2026-12-14 audit: K-ARY-01, K-ARY-04).

A paper-scale drawing in metres draws a 50 cm column 0.01 units wide. The pick
area of an overlay was a fixed 10 scene units, so its bounding box was a
thousand times the element: zoom-to-row showed the whole sheet and a click
selected whatever axis lay on top.
"""
from types import SimpleNamespace

import pytest


def _window():
    from PySide6.QtWidgets import QApplication

    from gui.app import MainWindow
    app = QApplication.instance() or QApplication([])
    return app, MainWindow()


def _kare(x, y, a):
    from PySide6.QtGui import QPainterPath
    path = QPainterPath()
    path.addRect(x, y, a, a)
    return path


@pytest.mark.parametrize("birim, ham_birim, kenar", [
    ("cm", 1.0, 50.0),          # drawn in cm
    ("cm", 0.0002, 0.01),       # 1/50 paper scale in metres (P047)
    ("m", 1.0, 0.5),            # drawn in metres
    ("mm", 1.0, 500.0),         # drawn in mm
])
def test_pick_area_follows_the_drawing_scale(birim, ham_birim, kenar):
    app, window = _window()
    try:
        window._set_analysis_hit_width(SimpleNamespace(birim=birim, olcek_ham_birim_per_birim=ham_birim))
        window._append_result_row("k", "kolon", "", "h1", "", overlay_path=_kare(0.0, 0.0, kenar),
                                  overlay_category="columns")
        window._append_result_row("k", "kolon", "", "h2", "", overlay_path=_kare(3 * kenar, 0.0, kenar),
                                  overlay_category="columns")
        g1 = window._analysis_graphics["analysis-row-0"]
        g2 = window._analysis_graphics["analysis-row-1"]
        kutu = g1.sceneBoundingRect()
        # The box an element is zoomed to is the element plus 10 cm, not a fixed 10 units.
        assert kutu.width() <= 1.25 * kenar and kutu.height() <= 1.25 * kenar
        # A point between two columns two widths apart picks neither.
        from PySide6.QtCore import QPointF
        ara = QPointF(2 * kenar, kenar / 2)
        assert not g1.shape().contains(ara) and not g2.shape().contains(ara)
        # A point on the outline picks its own element only.
        assert g1.shape().contains(QPointF(0.0, kenar / 2)) and not g2.shape().contains(QPointF(0.0, kenar / 2))
    finally:
        window.close()
        app.processEvents()


def test_pick_area_without_a_scale_is_bounded_by_the_drawing_extent():
    from PySide6.QtCore import QRectF
    app, window = _window()
    try:
        window._drawing_bounds = QRectF(0.0, 0.0, 1.2, 0.85)        # a sheet 1.2 units wide
        window._set_analysis_hit_width(SimpleNamespace(birim="cm", olcek_ham_birim_per_birim=None))
        assert 0 < window._analysis_hit_width <= 1.2 / 2000 + 1e-12
        window._drawing_bounds = QRectF(0.0, 0.0, 250000.0, 90000.0)  # a cm sheet: the old 10 units
        window._set_analysis_hit_width(SimpleNamespace(birim="cm", olcek_ham_birim_per_birim=None))
        assert window._analysis_hit_width == 10.0
    finally:
        window.close()
        app.processEvents()


def test_plans_sharing_a_title_are_told_apart():
    app, window = _window()
    try:
        plan = lambda x, kolon, baslik="BODRUM KAT KALIP PLANI (1/50)": SimpleNamespace(
            bolge=(x, 0.0, x + 100.0, 80.0), baslik=baslik, kolon_adedi=kolon, baska_cizim_basligi=False)
        window._set_plan_choices([plan(500.0, 54), plan(0.0, 54), plan(900.0, 30, "ZEMIN KAT KALIP PLANI")])
        metinler = [window.plan_combo.itemText(i) for i in range(1, window.plan_combo.count())]
        assert len(set(metinler)) == 3                    # no two entries read the same
        assert metinler[0].startswith("1. ") and metinler[1].startswith("2. ") and metinler[2].startswith("3. ")
        # The left one of the two is "1 of 2", whatever its place in the list.
        assert "2" in metinler[0].split("·")[-1] and "1" in metinler[1].split("·")[-1]
        assert metinler[2].count("·") == 1                # a unique title gets no position note
    finally:
        window.close()
        app.processEvents()


def test_estimated_axes_and_uncertain_elements_differ_in_colour_and_dash():
    from PySide6.QtCore import Qt

    from gui.bicim import _analysis_color
    from gui.gorunum import AnalysisGraphic
    app, window = _window()
    try:
        renkler = {k: _analysis_color(k).name() for k in ("columns", "beams", "walls", "source_axes",
                                                          "estimated_axes", "uncertain")}
        assert len(set(renkler.values())) == 6

        def fark(a, b):
            ca, cb = _analysis_color(a), _analysis_color(b)
            return abs(ca.red() - cb.red()) + abs(ca.green() - cb.green()) + abs(ca.blue() - cb.blue())
        assert fark("source_axes", "columns") > 114       # 114 before: an axis on a column face could not be told apart
        aks = AnalysisGraphic(_kare(0, 0, 1), "a", "estimated_axes", _analysis_color("estimated_axes"))
        belirsiz = AnalysisGraphic(_kare(0, 0, 1), "b", "uncertain", _analysis_color("uncertain"))
        assert aks.pen().style() == Qt.PenStyle.DashDotLine and belirsiz.pen().style() == Qt.PenStyle.DashLine
    finally:
        window.close()
        app.processEvents()

