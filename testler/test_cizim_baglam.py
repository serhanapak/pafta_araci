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


def test_ladder_on_one_side_covers_the_untitled_drawing():
    doc = ezdxf.new("R2010")
    _gorunus(doc.modelspace(), 1.0, iki_yan=False)
    assert etiket_olcek_onerisi(doc).durum != "ONERI"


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


def test_three_levels_are_not_enough():
    doc = ezdxf.new("R2010")
    _gorunus(doc.modelspace(), 1.0, kotlar=(0.0, 3.2, 6.4))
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
