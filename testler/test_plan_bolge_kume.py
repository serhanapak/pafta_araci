"""A plan region holds only the drawing its title belongs to (2026-12-14 audit).

Real project files (P073, G04, G06; private) lay many drawings out on one
modelspace. A title took the columns of every drawing above it: untitled
architectural plans beside a formwork plan and the row of drawings above it
joined its region (K-BOLGE-01/03). The drawings are told apart by the empty
band between their ink, as ``pafta.cizim_kume`` finds it.
"""
import ezdxf

from pafta.plan_bolge import plan_bolgelerini_bul


def _plan(msp, x0, y0, baslik, nx=4, ny=3, adim=500):
    """Columns 30/60 joined by beam lines into one drawing, title below."""
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * adim, y0 + j * 400
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 60), (x, y + 60)],
                               close=True, dxfattribs={"layer": "KOLON"})
            msp.add_text(f"S{i}{j} 30/60", height=10, dxfattribs={"insert": (x + 40, y)})
            if i + 1 < nx:
                msp.add_line((x + 30, y + 30), (x + adim, y + 30), dxfattribs={"layer": "KIRIS"})
            if j + 1 < ny:
                msp.add_line((x + 15, y + 60), (x + 15, y + 400), dxfattribs={"layer": "KIRIS"})
    if baslik:
        msp.add_text(baslik, height=60, dxfattribs={"insert": (x0 + 300, y0 - 300)})


def _kolonlar_icinde(bolge, x0, x1, y0, y1):
    return bolge.xmin <= x0 and x1 <= bolge.xmax and bolge.ymin <= y0 and y1 <= bolge.ymax


def test_untitled_drawing_beside_a_plan_stays_out_of_its_region():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    # Untitled architectural plan on the left, the formwork plan to its right.
    _plan(msp, 0, 0, None, nx=8)
    _plan(msp, 6000, 0, "BODRUM KAT KALIP PLANI (1/50)")
    planlar = [p for p in plan_bolgelerini_bul(doc, ["KOLON"]) if p.tur == "PLAN"]
    assert len(planlar) == 1
    assert planlar[0].kolon_adedi == 12
    assert planlar[0].xmin > 3500 + 30  # the untitled drawing ends at x = 3530


def test_drawing_in_the_row_above_stays_out_of_a_plan_region():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _plan(msp, 0, 0, "ZEMIN KAT KALIP PLANI (1/50)")
    # A section with columns in the row above, its title far to the right.
    _plan(msp, -400, 2200, None, nx=3, ny=2)
    msp.add_text("B-B kesiti (1/50)", height=60, dxfattribs={"insert": (4000, 2000)})
    planlar = [p for p in plan_bolgelerini_bul(doc, ["KOLON"]) if p.tur == "PLAN"]
    assert len(planlar) == 1
    assert planlar[0].kolon_adedi == 12
    assert planlar[0].ymax < 2200


def test_columns_without_beams_keep_their_region():
    # Sparse ink: every column is its own cluster; nothing is cut.
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(4):
        for j in range(3):
            x, y = i * 500, j * 400
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 60), (x, y + 60)],
                               close=True, dxfattribs={"layer": "KOLON"})
            msp.add_text(f"S{i}{j} 30/60", height=10, dxfattribs={"insert": (x + 40, y)})
    msp.add_text("ZEMIN KAT KALIP PLANI (1/50)", height=60, dxfattribs={"insert": (300, -300)})
    planlar = [p for p in plan_bolgelerini_bul(doc, ["KOLON"]) if p.tur == "PLAN"]
    assert [p.kolon_adedi for p in planlar] == [12]


def test_single_plan_beside_sections_is_marked():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _plan(msp, 0, 0, "BODRUM KAT KALIP PLANI (1/50)")
    msp.add_text("A-A kesiti (1/50)", height=60, dxfattribs={"insert": (3000, -300)})
    planlar = [p for p in plan_bolgelerini_bul(doc, ["KOLON"]) if p.tur == "PLAN"]
    assert len(planlar) == 1 and planlar[0].baska_cizim_basligi


def test_single_plan_alone_is_not_marked():
    doc = ezdxf.new("R2010")
    _plan(doc.modelspace(), 0, 0, "BODRUM KAT KALIP PLANI (1/50)")
    planlar = [p for p in plan_bolgelerini_bul(doc, ["KOLON"]) if p.tur == "PLAN"]
    assert len(planlar) == 1 and not planlar[0].baska_cizim_basligi


def test_gui_offers_a_single_plan_beside_sections(tmp_path):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow
    from testler.test_gui_text_scale import _wait_for_drawing_load

    app = QApplication.instance() or QApplication([])
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _plan(msp, 0, 0, "BODRUM KAT KALIP PLANI (1/50)")
    msp.add_text("A-A kesiti (1/50)", height=60, dxfattribs={"insert": (3000, -300)})
    path = tmp_path / "tek_ve_kesit.dxf"
    doc.saveas(path)
    window = MainWindow(str(path))
    try:
        _wait_for_drawing_load(app, window, path)
        assert window._plan_combo_action.isVisible()
        assert window.plan_combo.count() == 2
    finally:
        window.close()
