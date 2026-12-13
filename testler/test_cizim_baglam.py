"""Vertical views (elevations, sections) are told from plans by titles or by level marks (docs §74)."""
import random

import ezdxf
import pytest

from pafta.cizim_baglam import dusey_gorunus_bolgeleri, kot_degeri
from pafta.etiket_olcek import etiket_olcek_onerisi, kume_olcek_onerileri
from tools import region_audit as ra

BOYLAR = ((90, 80), (130, 150), (180, 260), (70, 45), (200, 260), (90, 210), (100, 220), (120, 140))


@pytest.mark.parametrize("metin,deger", [
    ("+3.65", 3.65), ("±0.00", 0.0), ("-2,80", -2.8), ("KOT +3.65", 3.65), ("EL. +12.30", 12.3),
    ("OK FFB +3.00 m", 3.0), ("+ 6.40", 6.4), ("NIV. -0,15", -0.15),
])
def test_level_marks_are_read(metin, deger):
    assert kot_degeri(metin) == pytest.approx(deger)


@pytest.mark.parametrize("metin", ["30/60", "3.65", "S106", "+3", "K101 25/50", "P9 90/80", "Ø8/15", "1/50", "+3.65 / +7.00 arası", ""])
def test_other_texts_are_not_level_marks(metin):
    assert kot_degeri(metin) is None


def _gorunus(msp, s, kod="P", katman="CAM", kotlar=(-2.6, 0.0, 3.2, 6.4, 9.1), iki_yan=True, x0=0.0, y0=0.0, yazi=None):
    """Untitled elevation: openings with their own type code and exact size, and a level ladder. ``s`` = cm per unit."""
    yazi = yazi or 10 / s
    x = x0
    for i, (w, h) in enumerate(BOYLAR):
        x += 40.0 / s
        msp.add_lwpolyline([(x, y0), (x + w / s, y0), (x + w / s, y0 + h / s), (x, y0 + h / s)], close=True, dxfattribs={"layer": katman})
        msp.add_text(f"{kod}{i + 1} {w}/{h}", dxfattribs={"insert": (x, y0 + (h + 15) / s), "height": yazi, "layer": katman})
        x += w / s
    # Wall edges and storey lines, in pieces as drawn between openings.
    if kotlar:
        alt, ust = y0 + min(kotlar) * 100 / s, y0 + max(kotlar) * 100 / s
        adim = 200 / s
        for kenar in (x0 - 20 / s, x + 20 / s):
            yy = alt
            while yy < ust:
                msp.add_line((kenar, yy), (kenar, min(ust, yy + adim)), dxfattribs={"layer": "DUVAR"})
                yy += adim
        for v in kotlar:
            xx = x0 - 60 / s
            while xx < x + 60 / s:
                msp.add_line((xx, y0 + v * 100 / s), (min(x + 60 / s, xx + adim), y0 + v * 100 / s), dxfattribs={"layer": "DUVAR"})
                xx += adim
    for yan_x in ((x0 - 60 / s, x + 60 / s) if iki_yan else (x0 - 60 / s,)):
        for v in kotlar:
            msp.add_text(f"{v:+.2f}".replace("+0.00", "±0.00"), dxfattribs={"insert": (yan_x, y0 + v * 100 / s), "height": yazi, "layer": "KOT"})
    return x


@pytest.mark.parametrize("s", [1.0, 2.0, 5.0, 0.1, 5000.0])
@pytest.mark.parametrize("kod,katman", [("P", "CAM"), ("W", "A-GLAZ"), ("F", "FENSTER"), ("V", "0"), ("PEN", "KOLON"), ("S", "KOLON")])
def test_untitled_elevation_with_level_ladder_states_no_scale(s, kod, katman):
    doc = ezdxf.new("R2010")
    _gorunus(doc.modelspace(), s, kod, katman)
    bolgeler = dusey_gorunus_bolgeleri(doc)
    assert [b.kanit for b in bolgeler] == ["KOT"] and bolgeler[0].deger_adedi == 5
    assert bolgeler[0].egim == pytest.approx(100 / s, rel=1e-6)
    assert etiket_olcek_onerisi(doc).durum != "ONERI"
    assert all(o.durum != "ONERI" for _k, o in kume_olcek_onerileri(doc))


def test_the_same_openings_without_any_context_still_suggest_known_open():
    # No title and no level marks: nothing on the sheet says this is an elevation. Pinned, not accepted.
    doc = ezdxf.new("R2010")
    _gorunus(doc.modelspace(), 1.0, kotlar=())
    assert dusey_gorunus_bolgeleri(doc) == []
    assert etiket_olcek_onerisi(doc).durum == "ONERI"


def test_known_limit_ladder_on_one_side_only_does_not_cover_the_drawing():
    # The box is what lies between the marks; with marks on one side it is a strip
    # beside the openings. Widening it to the whole cluster swallowed real plan
    # columns on real sheets (docs section 74). Pinned, not accepted.
    doc = ezdxf.new("R2010")
    _gorunus(doc.modelspace(), 1.0, iki_yan=False)
    assert etiket_olcek_onerisi(doc).durum == "ONERI"


def test_a_few_marks_on_a_line_among_many_scattered_ones_are_not_a_ladder():
    rng = random.Random(1)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for v in (-2.6, 0.0, 3.2, 6.4, 9.6):                  # five on a rising line
        msp.add_text(f"{v:+.2f}", dxfattribs={"insert": (500.0, v * 100), "height": 12})
    for _ in range(60):                                   # slab levels all over the same area
        msp.add_text(f"{rng.choice((3.65, 3.5, 0.15, -2.75)):+.2f}",
                     dxfattribs={"insert": (rng.uniform(450, 550), rng.uniform(-260, 640)), "height": 12})
        msp.add_line((rng.uniform(0, 1000), rng.uniform(-260, 640)), (rng.uniform(0, 1000), rng.uniform(-260, 640)))
    assert [b for b in dusey_gorunus_bolgeleri(doc) if b.kanit == "KOT"] == []


@pytest.mark.parametrize("seed", range(8))
@pytest.mark.parametrize("s", [1.0, 2.0, 5000.0])
def test_plan_with_scattered_slab_levels_keeps_its_scale(seed, s, monkeypatch):
    monkeypatch.setattr(ra, "YAZI", 20 / s)
    rng = random.Random(seed)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    kutu, _n = ra._plan(msp, rng, 0.0, 0.0, s, kirisler_iki_yonde=True)
    yazi = ra.YAZI
    for v in (3.65, 3.5, 3.1, 3.35, 3.65, 3.65, 2.95, 3.5):   # slab levels, where the slabs are
        msp.add_text(f"{v:+.2f}", dxfattribs={"insert": (rng.uniform(kutu[0], kutu[2]), rng.uniform(kutu[1], kutu[3])), "height": yazi, "layer": "KOT"})
    assert dusey_gorunus_bolgeleri(doc) == []
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI" and oneri.cm_per_birim == s


def test_levels_listed_downwards_in_a_table_are_not_a_ladder():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i, v in enumerate((0.0, 3.0, 6.0, 9.0, 12.0)):
        msp.add_text(f"{v:+.2f}", dxfattribs={"insert": (0, -i * 40.0), "height": 10})
    assert dusey_gorunus_bolgeleri(doc) == []


def test_four_levels_are_not_enough():
    doc = ezdxf.new("R2010")
    _gorunus(doc.modelspace(), 1.0, kotlar=(0.0, 3.2, 6.4, 9.6))
    assert dusey_gorunus_bolgeleri(doc) == []


def test_plan_beside_an_elevation_keeps_its_own_cluster_scale(monkeypatch):
    monkeypatch.setattr(ra, "YAZI", 20.0)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    kutu, noktalar = ra._plan(msp, random.Random(2), 0.0, 0.0, 1.0, kirisler_iki_yonde=True)
    _gorunus(msp, 1.0, x0=kutu[2] + 3000.0, yazi=ra.YAZI)
    bolgeler = dusey_gorunus_bolgeleri(doc)
    assert len(bolgeler) == 1 and not any(bolgeler[0].icinde(x, y) for x, y in noktalar)
    oneriler = [o for _k, o in kume_olcek_onerileri(doc) if o.durum == "ONERI"]
    assert len(oneriler) == 1 and oneriler[0].cm_per_birim == 1.0 and oneriler[0].eslesme_adedi == len(noktalar)


def _plan_ve_bitisik_gorunus(baslik, plan_basligi="STATIK"):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    kutu, noktalar = ra._plan(msp, random.Random(2), 0.0, 0.0, 1.0, baslik=plan_basligi, kirisler_iki_yonde=True)
    son = _gorunus(msp, 1.0, x0=kutu[2] + 600.0, yazi=20.0)
    msp.add_text(baslik, dxfattribs={"insert": (kutu[2] + 700.0, -330.0), "height": 40, "layer": "BASLIK"})
    x = kutu[2]
    while x < kutu[2] + 700.0:                              # panel edge in pieces joins the two drawings
        msp.add_line((x, 0.0), (x + 200.0, 0.0), dxfattribs={"layer": "PANO"})
        x += 200.0
    return doc, kutu, noktalar, son


def test_region_offered_for_a_cluster_shared_with_another_drawing_is_the_plan_part(monkeypatch):
    # A plan and an elevation joined into one cluster by short panel edges (real sheet, docs section 74).
    # The level marks bound the elevation; the plan's columns alone carry the suggestion.
    from pafta.etiket_olcek import kume_oneri_bolgesi
    monkeypatch.setattr(ra, "YAZI", 20.0)
    doc, kutu, noktalar, son = _plan_ve_bitisik_gorunus("CEPHE DETAYI", plan_basligi="ZEMIN KAT KALIP PLANI")
    oneriler = [(k, o) for k, o in kume_olcek_onerileri(doc) if o.durum == "ONERI"]
    assert len(oneriler) == 1
    kume, oneri = oneriler[0]
    assert oneri.cm_per_birim == 1.0 and oneri.eslesme_adedi == len(noktalar) and oneri.kolon_katmani == "KOLON"
    assert kume.xmax > son - 100                            # the cluster does hold the elevation
    bolge = kume_oneri_bolgesi(kume, oneri)
    assert bolge[2] < kutu[2] + 600.0                       # the offered region does not
    assert all(bolge[0] <= px <= bolge[2] and bolge[1] <= py <= bolge[3] for px, py in noktalar)
    tum = etiket_olcek_onerisi(doc)
    assert tum.durum == "ONERI" and tum.kolon_katmani == "KOLON" and tum.eslesme_adedi == len(noktalar)


def test_untitled_plan_joined_to_a_titled_elevation_keeps_the_whole_drawing_suggestion(monkeypatch):
    # Title evidence covers a whole drawing cluster and withdrew correct suggestions on real
    # sheets; the whole-drawing decision uses the level ladder only. The cluster itself, whose
    # only title names an elevation, still offers nothing (earlier rule, docs section 71).
    monkeypatch.setattr(ra, "YAZI", 20.0)
    doc, _kutu, noktalar, _son = _plan_ve_bitisik_gorunus("ON GORUNUS")
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI" and oneri.kolon_katmani == "KOLON" and oneri.eslesme_adedi == len(noktalar)
    assert all(o.durum != "ONERI" for _k, o in kume_olcek_onerileri(doc))


@pytest.mark.parametrize("aci", [1, 5, 15, 45, 90, 137, 180, 270])
@pytest.mark.parametrize("s", [1.0, 5.0])
def test_untitled_elevation_turned_on_the_sheet_states_no_scale(aci, s):
    # The level marks turn with the view; the ladder is read in their own frame.
    import math
    from ezdxf.math import Matrix44
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _gorunus(msp, s)
    m = Matrix44.z_rotate(math.radians(aci))
    for e in msp:
        e.transform(m)
    assert etiket_olcek_onerisi(doc).durum != "ONERI"
    assert any(b.kanit == "KOT" and b.aci == aci for b in dusey_gorunus_bolgeleri(doc))


@pytest.mark.parametrize("aci", [90, 180, 270, 30])
def test_plan_turned_on_the_sheet_with_slab_levels_has_no_ladder(aci):
    import math
    from ezdxf.math import Matrix44
    rng = random.Random(aci)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    kutu, _n = ra._plan(msp, rng, 0.0, 0.0, 1.0, kirisler_iki_yonde=True)
    for _ in range(12):
        msp.add_text(f"{rng.choice((3.65, 3.5, 3.45, 0.15, 6.85)):+.2f}",
                     dxfattribs={"insert": (rng.uniform(kutu[0], kutu[2]), rng.uniform(kutu[1], kutu[3])), "height": ra.YAZI})
    m = Matrix44.z_rotate(math.radians(aci))
    for e in msp:
        e.transform(m)
    assert [b for b in dusey_gorunus_bolgeleri(doc) if b.kanit == "KOT"] == []


def test_plan_title_beside_a_drawing_joined_to_a_section_keeps_the_suggestion(monkeypatch):
    # Real sheet (docs section 74): a plan joined to a titled elevation, the plan's own
    # title standing apart below it. The drawing is then not "only elevations".
    monkeypatch.setattr(ra, "YAZI", 20.0)
    doc, kutu, noktalar, _son = _plan_ve_bitisik_gorunus("ON GORUNUS")
    doc.modelspace().add_text("ZEMIN KAT KALIP PLANI (1/50)",
                              dxfattribs={"insert": (kutu[0], kutu[1] - 200.0), "height": 40, "layer": "BASLIK"})
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI" and oneri.cm_per_birim == 1.0 and oneri.kolon_katmani == "KOLON"
    assert oneri.eslesme_adedi == len(noktalar)


def test_stair_levels_in_a_plan_are_not_a_ladder():
    # Real sheet: slab top/bottom and landing top/bottom beside a stair in plan, on one line by the
    # building's own geometry, repeated in every storey's plan.
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    ra._plan(msp, random.Random(7), 0.0, 0.0, 1.0, kirisler_iki_yonde=True)
    for v, y in ((1.41, 100.0), (1.56, 115.0), (3.35, 303.0), (3.50, 318.0)):
        msp.add_text(f"{v:+.2f}", dxfattribs={"insert": (300.0, y), "height": ra.YAZI})
    assert [b for b in dusey_gorunus_bolgeleri(doc) if b.kanit == "KOT"] == []


def test_on_kosul_kutu_cikabilecek_cizimi_elemez():
    """The cheap precondition may only say "no box possible" where the full search finds none (docs §78)."""
    import random
    import ezdxf
    from pafta import cizim_baglam as cb
    rng = random.Random(7)
    for deneme in range(60):
        doc = ezdxf.new("R2010")
        msp = doc.modelspace()
        for i in range(rng.randint(0, 8)):       # level marks, sometimes a ladder
            msp.add_text(f"{rng.choice(('+', '-', ''))}{rng.choice((0.0, 3.0, 6.0, 9.0, 12.0, 15.0)):.2f}",
                         dxfattribs={"insert": (rng.uniform(0, 50), 300 * i + rng.uniform(0, 5)), "height": 12})
        for i in range(rng.randint(0, 3)):
            msp.add_text(rng.choice(("A-A KESITI", "ON GORUNUS", "ZEMIN KAT KALIP PLANI", "SECTION B-B", "DETAY 1")),
                         dxfattribs={"insert": (1000 * i, -200), "height": 25})
        for i in range(40):
            x, y = rng.uniform(0, 3000), rng.uniform(0, 3000)
            msp.add_line((x, y), (x + rng.uniform(10, 400), y))
        for baslik in (True, False):
            asil = cb._kutu_olabilir
            cb._kutu_olabilir = lambda *_a: True           # the full search, always
            try:
                tam = cb.dusey_gorunus_bolgeleri(doc, baslik=baslik)
            finally:
                cb._kutu_olabilir = asil
            assert cb.dusey_gorunus_bolgeleri(doc, baslik=baslik) == tam, deneme


@pytest.mark.parametrize("olcek", [1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 0.1, 100.0, 1 / 3, 1234.5])
def test_baslik_kutusundaki_etiketli_kesitler_her_olcekte_ayni_karari_verir(olcek):
    """Eight 30/60 sections with their labels inside a title box: the box holds plan
    sections whatever the drawing unit. The mark must not depend on whether the scale of
    the drawing happens to be in the standard list (1 unit = 1 cm is; 3 units = 1 cm is not)."""
    import ezdxf

    from pafta.cizim_baglam import DuseyGorunusBolgesi, _baslik_celiskilerini_isaretle

    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(8):
        x, y = (i % 4) * 400.0 * olcek, (i // 4) * 500.0 * olcek
        msp.add_lwpolyline([(x, y), (x + 30 * olcek, y), (x + 30 * olcek, y + 60 * olcek), (x, y + 60 * olcek)],
                           close=True, dxfattribs={"layer": "KOLON"})
        msp.add_text(f"S{i + 1} 30/60", dxfattribs={"layer": "KOLON", "height": 12 * olcek}).set_placement(
            (x + 35 * olcek, y + 65 * olcek))
    kutu = [DuseyGorunusBolgesi(-100 * olcek, -100 * olcek, 1500 * olcek, 700 * olcek, "BASLIK")]
    _baslik_celiskilerini_isaretle(msp, kutu)
    assert kutu[0].celiskili is True


@pytest.mark.parametrize("olcek", [1.0, 3.0, 10.0])
def test_baslik_kutusunda_etiketiyle_orantisiz_sekiller_kutuyu_plan_yapmaz(olcek):
    """The same labels beside shapes of unrelated sizes (every one a different proportion):
    no common scale, the box stays a view. Four agreeing positions are not enough either."""
    import ezdxf

    from pafta.cizim_baglam import DuseyGorunusBolgesi, _baslik_celiskilerini_isaretle

    def ciz(boyutlar):
        doc = ezdxf.new("R2010")
        msp = doc.modelspace()
        for i, (w, h) in enumerate(boyutlar):
            x, y = (i % 4) * 400.0 * olcek, (i // 4) * 500.0 * olcek
            msp.add_lwpolyline([(x, y), (x + w * olcek, y), (x + w * olcek, y + h * olcek), (x, y + h * olcek)],
                               close=True, dxfattribs={"layer": "KOLON"})
            msp.add_text(f"S{i + 1} 30/60", dxfattribs={"layer": "KOLON", "height": 12 * olcek}).set_placement(
                (x + 35 * olcek, y + 65 * olcek))
        kutu = [DuseyGorunusBolgesi(-100 * olcek, -100 * olcek, 1500 * olcek, 700 * olcek, "BASLIK")]
        _baslik_celiskilerini_isaretle(msp, kutu)
        return kutu[0].celiskili

    assert ciz([(30 + 7 * i, 60 + 19 * i * i) for i in range(1, 9)]) is False
    assert ciz([(33, 66)] * 4 + [(30 + 7 * i, 60 + 19 * i * i) for i in range(1, 5)]) is False
    assert ciz([(33, 66)] * 5 + [(30 + 7 * i, 60 + 19 * i * i) for i in range(1, 4)]) is True
