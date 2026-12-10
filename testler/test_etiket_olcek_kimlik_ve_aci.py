"""Label-scale suggestion: rotated columns are read; repeated type tags are not column evidence (docs §69)."""
import math

import ezdxf
import pytest

from pafta.etiket_olcek import MIN_ESLESME, etiket_olcek_onerisi


def _kolon(msp, x, y, a, b, olcek, aci=0.0, layer="KOLON", tur="pline"):
    c, s = math.cos(aci), math.sin(aci)
    pts = [(x + (u * c - v * s) / olcek, y + (u * s + v * c) / olcek) for u, v in ((0, 0), (a, 0), (a, b), (0, b))]
    if tur == "pline":
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer})
    else:
        hatch = msp.add_hatch(dxfattribs={"layer": layer})
        hatch.paths.add_polyline_path(pts, is_closed=True)


def _yazi(msp, x, y, metin, olcek):
    msp.add_text(metin, dxfattribs={"insert": (x, y), "height": 10 / olcek})


def _plan(aci, olcek, adet=12, tur="pline"):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(adet):
        x = i * 600.0 / olcek
        _kolon(msp, x, 0.0, 30, 60, olcek, aci, tur=tur)
        _yazi(msp, x + 80.0 / olcek, 30.0 / olcek, f"S{i + 1} 30/60", olcek)
    return doc


@pytest.mark.parametrize("tur", ["pline", "hatch"])
@pytest.mark.parametrize("olcek", [1.0, 100.0, 0.1])
@pytest.mark.parametrize("derece", [0, 7, 30, 45, 60, 90, 135, 211.5, 333])
def test_columns_drawn_at_any_angle_give_the_same_suggestion(derece, olcek, tur):
    sonuc = etiket_olcek_onerisi(_plan(math.radians(derece), olcek, tur=tur))
    assert sonuc.durum == "ONERI"
    assert sonuc.cm_per_birim == olcek
    assert sonuc.kolon_katmani == "KOLON"
    assert sonuc.eslesme_adedi == 12


def test_every_column_at_its_own_angle():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(16):
        _kolon(msp, i * 600.0, 0.0, 40, 80, 1.0, math.radians(i * 23.0))
        _yazi(msp, i * 600.0 + 110.0, 40.0, f"S{i + 1} 40/80", 1.0)
    sonuc = etiket_olcek_onerisi(doc)
    assert (sonuc.durum, sonuc.cm_per_birim, sonuc.eslesme_adedi) == ("ONERI", 1.0, 16)


def _acikliklar(adet, etiketler, boyut=(90, 80)):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(adet):
        _kolon(msp, i * 500.0, 0.0, boyut[0], boyut[1], 1.0, layer="CAM")
        _yazi(msp, i * 500.0, boyut[1] + 15.0, etiketler[i % len(etiketler)], 1.0)
    return doc


@pytest.mark.parametrize("adet", [5, 6, 12, 40])
@pytest.mark.parametrize("etiketler", [("P9 90/80",), ("P9 90/80", "K2 90/80"), ("P1 90/80", "P2 90/80", "P3 90/80", "P4 90/80")])
def test_a_type_tag_repeated_on_many_openings_is_not_column_evidence(adet, etiketler):
    sonuc = etiket_olcek_onerisi(_acikliklar(adet, etiketler))
    assert sonuc.durum == "YETERSIZ"
    assert sonuc.cm_per_birim is None and sonuc.kolon_katmani is None
    assert sonuc.eslesme_adedi == min(adet, len(etiketler))


def test_exactly_min_distinct_codes_are_enough():
    etiketler = tuple(f"S{i + 1} 90/80" for i in range(MIN_ESLESME))
    assert etiket_olcek_onerisi(_acikliklar(MIN_ESLESME * 3, etiketler)).durum == "ONERI"
    assert etiket_olcek_onerisi(_acikliklar(MIN_ESLESME * 3, etiketler[:-1])).durum == "YETERSIZ"


def test_the_same_plan_repeated_for_several_floors_keeps_its_suggestion():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for kat in range(4):
        for i in range(8):
            _kolon(msp, i * 600.0, kat * 30000.0, 30, 60, 1.0)
            _yazi(msp, i * 600.0 + 45.0, kat * 30000.0 + 30.0, f"S{i + 1} 30/60", 1.0)
    sonuc = etiket_olcek_onerisi(doc)
    assert (sonuc.durum, sonuc.cm_per_birim, sonuc.eslesme_adedi) == ("ONERI", 1.0, 32)


def test_sizes_written_without_a_code_count_by_position():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(9):
        _kolon(msp, i * 600.0, 0.0, 30, 60, 1.0)
        _yazi(msp, i * 600.0 + 45.0, 30.0, "30/60", 1.0)
    assert etiket_olcek_onerisi(doc).durum == "ONERI"


def test_repeated_tags_cannot_hide_a_conflict():
    # The identity requirement only withholds a suggestion; a second scale still reports the conflict.
    doc = _acikliklar(12, tuple(f"S{i + 1} 90/80" for i in range(12)))
    msp = doc.modelspace()
    for i in range(6):
        _kolon(msp, i * 300.0, 50000.0, 30, 60, 2.5)
        _yazi(msp, i * 300.0 + 16.0, 50012.0, f"Z{i + 1} 30/60", 2.5)
    assert etiket_olcek_onerisi(doc).durum == "CELISKILI"
