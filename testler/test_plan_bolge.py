"""Plan finder on a whole-project layout: plans side by side, titles below.

Mirrors what a real project file (G02, private) holds: two copies of each
floor next to each other, a section drawn between plans with column hatches,
notes with large text. Each title must claim only the columns above it.
"""
import ezdxf
import pytest

from pafta.plan_bolge import baslik_turu, plan_bolgelerini_bul


def _kat(msp, x0, baslik, n=4, layer="KOLON", yazi_h=60):
    for i in range(n):
        for j in range(3):
            x, y = x0 + i * 500, j * 400
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 60), (x, y + 60)],
                               close=True, dxfattribs={"layer": layer})
            msp.add_text(f"S{i}{j} 30/60", height=10, dxfattribs={"insert": (x + 40, y)})
    if baslik:
        msp.add_text(baslik, height=yazi_h, dxfattribs={"insert": (x0 + 300, -300)})


def _proje(path):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _kat(msp, 0, "BODRUM KAT KALIP PLANI (1/50)")
    _kat(msp, 3000, "BODRUM KAT KALIP PLANI (1/50)")
    _kat(msp, 6000, "A-A TEMEL KESITI (1/50)", n=1)
    _kat(msp, 8000, "1. NORMAL KAT KALIP PLANI (1/50)")
    doc.saveas(path)
    return ezdxf.readfile(path)


def test_each_title_claims_the_columns_above_it(tmp_path):
    res = plan_bolgelerini_bul(_proje(tmp_path / "p.dxf"), ["KOLON"])
    planlar = [p for p in res if p.tur == "PLAN"]
    assert [p.baslik for p in planlar] == [
        "BODRUM KAT KALIP PLANI (1/50)", "BODRUM KAT KALIP PLANI (1/50)", "1. NORMAL KAT KALIP PLANI (1/50)"]
    assert all(p.kolon_adedi == 12 and p.tur_kaniti == "BASLIK" for p in planlar)
    # Neighbouring copies never overlap, and every region holds its title.
    for a, b in zip(planlar, planlar[1:]):
        assert a.xmax <= b.xmin
    assert all(p.ymin <= -300 for p in planlar)
    kesit = [p for p in res if p.baslik and "KESITI" in p.baslik]
    assert kesit and kesit[0].tur == "DIGER"


def test_no_titles_no_suggestion(tmp_path):
    doc = ezdxf.new("R2010")
    _kat(doc.modelspace(), 0, None)
    assert plan_bolgelerini_bul(doc, ["KOLON"]) == []


@pytest.mark.parametrize("metin,tur", [
    ("ZEMİN KAT KALIP PLANI", "KALIP"),
    ("A-A TEMEL KESITI (1/50)", "DIGER"),
    ("BODRUM KAT KOLON APLIKASYON PLANI", "DIGER"),
    ("KOLON DONATI TABLOSU", "DIGER"),
    ("RADYE TEMEL PLANI", "KALIP"),
    ("PLAN", None),
    ("KALIP DİKMELERİNİN SÖKÜLMESİ", None),
    ("YERLEŞİM PLANI 1/200", "DIGER"),
])
def test_title_words(metin, tur):
    assert baslik_turu(metin) == tur


def test_gui_offers_found_plans_and_choosing_one_sets_the_region(tmp_path):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow
    from testler.test_gui_text_scale import _wait_for_drawing_load

    app = QApplication.instance() or QApplication([])
    path = tmp_path / "p.dxf"
    _proje(path)
    window = MainWindow(str(path))
    try:
        _wait_for_drawing_load(app, window, path)
        assert window.plan_combo.count() == 4  # prompt + 3 plans
        window._plan_chosen(3)
        plan = window._plan_regions[2]
        assert plan.baslik.startswith("1. NORMAL")
        assert window._region_bounds == plan.bolge
    finally:
        window.close()


def test_gui_hides_plan_list_for_a_single_plan(tmp_path):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from gui.app import MainWindow
    from testler.test_gui_text_scale import _wait_for_drawing_load

    app = QApplication.instance() or QApplication([])
    doc = ezdxf.new("R2010")
    _kat(doc.modelspace(), 0, "ZEMIN KAT KALIP PLANI")
    path = tmp_path / "tek.dxf"
    doc.saveas(path)
    window = MainWindow(str(path))
    try:
        _wait_for_drawing_load(app, window, path)
        assert window.plan_combo.count() == 0
        assert not window._plan_combo_action.isVisible()
    finally:
        window.close()


def test_section_marks_inside_a_plan_do_not_split_it(tmp_path):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _kat(msp, 0, "ZEMIN KAT KALIP PLANI (1/50)")
    # A section cut label written on the plan, left of its title: not a title.
    msp.add_text("A-A kesiti (1/50)", height=60, dxfattribs={"insert": (-100, 500)})
    _kat(msp, 3000, "1. NORMAL KAT KALIP PLANI (1/50)")
    planlar = [p for p in plan_bolgelerini_bul(doc, ["KOLON"]) if p.tur == "PLAN"]
    assert [p.kolon_adedi for p in planlar] == [12, 12]


def _detay_paftasi(path):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 1  # unsupported header: the unit gate stops
    msp = doc.modelspace()
    # Section outlines without size labels: no label-scale suggestion.
    for i in range(6):
        x = i * 300
        msp.add_lwpolyline([(x, 0), (x + 30, 0), (x + 30, 60), (x, 60)], close=True,
                           dxfattribs={"layer": "KOLON"})
    for i, baslik in enumerate(("P803 PERDE DETAYI", "KOLON DONATI TABLOSU")):
        msp.add_text(baslik, height=60, dxfattribs={"insert": (i * 2000, -300)})
    for i in range(10):  # dimensions and notes: real sheets are mostly small text
        msp.add_text(f"not {i}", height=10, dxfattribs={"insert": (i * 100, -600)})
    doc.saveas(path)


def test_unit_stop_on_a_detail_sheet_says_it_is_not_a_plan(tmp_path):
    from pafta.birim import BirimBelirsizHatasi
    from pafta.kat import KatPaftasi
    from pafta.plan_bolge import pafta_turu_ipucu

    src = tmp_path / "detay.dxf"
    _detay_paftasi(src)
    with pytest.raises(BirimBelirsizHatasi) as info:
        with KatPaftasi(str(src)) as sheet:
            sheet.temizle(tmp_path / "o.dxf")
    assert info.value.pafta_turu_ipucu["durum"] == "KAT_PLANI_DEGIL_GIBI"
    assert "kat kalıp planı değil" in str(info.value)
    # A formwork plan never gets the hint.
    assert pafta_turu_ipucu(_proje(tmp_path / "p.dxf")) is None


def test_whole_file_report_warns_but_a_selected_region_does_not(tmp_path):
    from pafta.kat import KatPaftasi

    src = tmp_path / "detay.dxf"
    _detay_paftasi(src)
    with KatPaftasi(str(src), birim_zorla="cm", kapsam_onayli=True) as sheet:
        rapor = sheet.temizle(tmp_path / "o1.dxf")
    assert "PAFTA_TURU_KAT_PLANI_DEGIL_GIBI" in {b.kod for b in rapor.bulgular}
    with KatPaftasi(str(src), birim_zorla="cm", analiz_bolgesi=(-100, -100, 1700, 1000)) as sheet:
        rapor = sheet.temizle(tmp_path / "o2.dxf")
    assert "PAFTA_TURU_KAT_PLANI_DEGIL_GIBI" not in {b.kod for b in rapor.bulgular}


def _detay_basligi_ve_kiris_yerlesimi(path, aralik_cm, etiket_genislik=25):
    """Detail titles only, plus six labelled beams drawn as line pairs on an unnamed layer."""
    _detay_paftasi(path)
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()
    for i in range(6):
        y = 2000 + i * 400
        for dy in (0, aralik_cm):
            msp.add_line((0, y + dy), (500, y + dy), dxfattribs={"layer": "PEN7"})
        msp.add_text(f"K{101 + i} ({etiket_genislik}/60)", height=10,
                     dxfattribs={"insert": (200, y + aralik_cm / 2 - 5)})
    doc.saveas(path)


def test_untitled_formwork_plan_is_not_called_a_detail_sheet(tmp_path):
    from pafta.kat import KatPaftasi

    src = tmp_path / "plan.dxf"
    _detay_basligi_ve_kiris_yerlesimi(src, 25)
    with KatPaftasi(str(src), birim_zorla="cm", kapsam_onayli=True) as sheet:
        rapor = sheet.temizle(tmp_path / "o.dxf")
    kodlar = {b.kod for b in rapor.bulgular}
    assert "PAFTA_TURU_KAT_PLANI_DEGIL_GIBI" not in kodlar
    assert "PAFTA_TURU_BASLIKSIZ_KALIP_PLANI" in kodlar


def test_beam_labels_that_do_not_match_the_line_spacing_are_no_plan_evidence(tmp_path):
    from pafta.kat import KatPaftasi

    src = tmp_path / "detay2.dxf"
    _detay_basligi_ve_kiris_yerlesimi(src, 60, etiket_genislik=25)  # lines 60 apart, labels say 25
    with KatPaftasi(str(src), birim_zorla="cm", kapsam_onayli=True) as sheet:
        rapor = sheet.temizle(tmp_path / "o.dxf")
    kodlar = {b.kod for b in rapor.bulgular}
    assert "PAFTA_TURU_KAT_PLANI_DEGIL_GIBI" in kodlar
    assert "PAFTA_TURU_BASLIKSIZ_KALIP_PLANI" not in kodlar


def _basliksiz_plan_ve_isaretler(path, ic_isaret=True):
    """Two untitled plans; section marks inside them, a detail with one column below."""
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _kat(msp, 0, None)
    _kat(msp, 3000, None)
    if ic_isaret:
        for x0 in (0, 3000):
            msp.add_text("B-B KESITI", height=60, dxfattribs={"insert": (x0 + 900, 380)})
    msp.add_lwpolyline([(1200, -3000), (1230, -3000), (1230, -2940), (1200, -2940)], close=True,
                       dxfattribs={"layer": "KOLON"})
    msp.add_text("S101 KOLON DETAYI", height=60, dxfattribs={"insert": (1000, -3300)})
    doc.saveas(path)
    return ezdxf.readfile(path)


@pytest.mark.parametrize("ic_isaret", [True, False])
def test_an_untitled_plan_is_one_region_whatever_texts_lie_in_or_below_it(tmp_path, ic_isaret):
    res = plan_bolgelerini_bul(_basliksiz_plan_ve_isaretler(tmp_path / "b.dxf", ic_isaret), ["KOLON"])
    planlar = [p for p in res if p.tur == "PLAN"]
    assert [p.kolon_adedi for p in planlar] == [12, 12]
    assert all(p.baslik is None and p.tur_kaniti == "KOLON" for p in planlar)
    assert planlar[0].xmax <= planlar[1].xmin
