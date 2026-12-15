"""Short line pairs: a beam in a plan, a column stub in a beam elevation (SCA-004, docs §74).

The same geometry is built in three places. No length limit is involved: the
pair keeps its class in a plan and loses it only inside a drawing that its
titles or its level marks show to be a section or an elevation.
"""
import random
import tempfile
from pathlib import Path

import ezdxf
import pytest

from pafta.kat import KatPaftasi
from tools import region_audit as ra

PLAN_KIRISI = 17   # reliable beams of the reference plan alone


def sahne(baslik, kot=False, yer="uzak", n=4, boy=50.0, en=30.0):
    doc = ezdxf.new("R2010"); doc.header["$INSUNITS"] = 5; msp = doc.modelspace()
    kutu, nokta = ra._plan(msp, random.Random(4), 0.0, 0.0, 1.0, kirisler_iki_yonde=True)
    # The beam layer plots with its own pen, as drawn in practice: the A1
    # rule (pafta/kat.py) needs a separating evidence for a reliable beam.
    ((doc.layers.get("KIRIS") if "KIRIS" in doc.layers else doc.layers.add("KIRIS"))).dxf.color = 2
    x0 = kutu[2] + 1500.0 if yer == "uzak" else kutu[0] + 150.0
    y0 = 0.0 if yer == "uzak" else kutu[1] + 150.0
    for i in range(n):     # stubs: two short parallel vertical lines a member width apart, 3 m from each other
        x = x0 + i * 300.0
        for d in (0.0, en):
            msp.add_line((x + d, y0), (x + d, y0 + boy), dxfattribs={"layer": "KIRIS"})
        msp.add_text(f"S10{i+1}", dxfattribs={"insert": (x + en + 8, y0 + 10), "height": ra.YAZI, "layer": "YAZI"})
        msp.add_line((x - 120, y0 + boy), (x + en + 120, y0 + boy), dxfattribs={"layer": "DONATI"})   # the beam soffit they carry
    if baslik: msp.add_text(baslik, dxfattribs={"insert": (x0, y0 - 45), "height": 2 * ra.YAZI, "layer": "BASLIK"})
    if kot:
        for v in (0.0, 3.2, 6.4, 9.6, 12.8):
            for xx in (x0 - 200, x0 + n * 300.0 + 100):
                msp.add_text(f"{v:+.2f}", dxfattribs={"insert": (xx, y0 + v * 100), "height": ra.YAZI, "layer": "KOT"})
            xx = x0 - 200
            if v:
                for kenar in (x0 - 150, x0 + n * 300.0 + 50):
                    yy = y0 + (v - 3.2) * 100
                    while yy < y0 + v * 100:
                        msp.add_line((kenar, yy), (kenar, yy + 80), dxfattribs={"layer": "DUVAR"}); yy += 80
            while xx < x0 + n * 300 + 100:
                msp.add_line((xx, y0 + v * 100), (xx + 150, y0 + v * 100), dxfattribs={"layer": "DUVAR"}); xx += 150
    return doc, (x0, y0, x0 + n * 300.0, y0 + boy)
def analiz(doc, kutu):
    with tempfile.TemporaryDirectory() as t:
        y = Path(t) / "a.dxf"; doc.saveas(y)
        with KatPaftasi(str(y), kapsam_onayli=True) as p: r = p.temizle(str(Path(t) / "o.dxf"))
    ic = [a for a in r.kiris_adaylari if a.get("geometri") and kutu[0] - 5 <= (a["geometri"][0][0] + a["geometri"][1][0]) / 2 <= kutu[2] + 5 and kutu[1] - 5 <= (a["geometri"][0][1] + a["geometri"][1][1]) / 2 <= kutu[3] + 5]
    return r.guvenilir_kiris_sayisi, r.belirsiz_kiris_sayisi, [(a.get("guven"), a.get("baglamsal_sinif")) for a in ic]


def _ag_disi(doc, kutu):
    """The pairs' column-beam network state (2026-12-15: pairs reaching no column are uncertain)."""
    with tempfile.TemporaryDirectory() as t:
        y = Path(t) / "a.dxf"; doc.saveas(y)
        with KatPaftasi(str(y), kapsam_onayli=True) as p: r = p.temizle(str(Path(t) / "o.dxf"))
    return [a["kanitlar"]["kolon_kiris_agi"]["durum"] for a in r.kiris_adaylari if a.get("geometri") and kutu[0] - 5 <= (a["geometri"][0][0] + a["geometri"][1][0]) / 2 <= kutu[2] + 5 and kutu[1] - 5 <= (a["geometri"][0][1] + a["geometri"][1][1]) / 2 <= kutu[3] + 5]


def _siniflar(**kw):
    doc, kutu = sahne(**kw)
    guvenilir, _belirsiz, icerdekiler = analiz(doc, kutu)
    return guvenilir, [g for g, _s in icerdekiler], [s for _g, s in icerdekiler]


@pytest.mark.parametrize("boy", [25.0, 50.0, 120.0])
def test_short_pairs_beside_an_untitled_drawing_reach_no_column_and_are_uncertain(boy):
    # No title or level context (the open case of docs section 59): the pairs reach no
    # column of the plan, so the column-beam network holds them back (2026-12-15).
    guvenilir, guven, sinif = _siniflar(baslik=None, boy=boy)
    assert guven == ["BELIRSIZ"] * 4 and guvenilir == PLAN_KIRISI
    assert "KESIT_BAGLAMI_ADAYI_ANA_PLAN_KIRISI_DEGIL" not in sinif   # not a title decision
    assert _ag_disi(*sahne(baslik=None, boy=boy)) == ["AG_DISI"] * 4


@pytest.mark.parametrize("boy", [25.0, 50.0, 120.0])
def test_short_beams_inside_a_floor_plan_stay_reliable(boy):
    guvenilir, guven, _sinif = _siniflar(baslik=None, yer="plan", boy=boy)
    assert "BELIRSIZ" not in guven and guvenilir >= PLAN_KIRISI + 4


@pytest.mark.parametrize("baslik", ["A-A KESITI", "G-G KESİTİ", "SECTION B-B", "SCHNITT A-A", "COUPE 1-1", "SEZIONE A-A",
                                    "SECCIÓN 2-2", "ON GORUNUS", "ALZADO SUR"])
@pytest.mark.parametrize("boy", [25.0, 50.0, 120.0])
def test_the_same_pairs_in_a_titled_section_or_elevation_are_not_plan_beams(baslik, boy):
    guvenilir, guven, sinif = _siniflar(baslik=baslik, boy=boy)
    assert guven == ["BELIRSIZ"] * 4 and set(sinif) == {"KESIT_BAGLAMI_ADAYI_ANA_PLAN_KIRISI_DEGIL"}
    assert guvenilir == PLAN_KIRISI          # every beam of the plan beside it keeps its class


@pytest.mark.parametrize("boy", [25.0, 50.0, 120.0])
def test_the_same_pairs_in_an_untitled_view_with_level_marks_are_not_plan_beams(boy):
    guvenilir, guven, _sinif = _siniflar(baslik=None, kot=True, boy=boy)
    assert guven == ["BELIRSIZ"] * 4 and guvenilir == PLAN_KIRISI


def test_a_plan_title_does_not_make_the_pairs_a_section():
    guvenilir, guven, sinif = _siniflar(baslik="1. NORMAL KAT KALIP PLANI")
    assert "KESIT_BAGLAMI_ADAYI_ANA_PLAN_KIRISI_DEGIL" not in sinif
    # ... but no column is reached: held back by the network, not by the title.
    assert guven == ["BELIRSIZ"] * 4 and guvenilir == PLAN_KIRISI


@pytest.mark.parametrize("aci", [90, 180, 270])
def test_the_whole_sheet_turned_keeps_both_answers(aci):
    import math
    from ezdxf.math import Matrix44
    sonuc = {}
    for ad, kw in (("gorunus", dict(baslik=None, kot=True)), ("bos", dict(baslik=None))):
        doc, _kutu = sahne(**kw)
        m = Matrix44.z_rotate(math.radians(aci))
        for e in doc.modelspace():
            e.transform(m)
        sonuc[ad] = analiz(doc, (-1e9, -1e9, 1e9, 1e9))[0]
    assert sonuc["bos"] == PLAN_KIRISI          # no column reached: held back by the network
    assert sonuc["gorunus"] == PLAN_KIRISI      # level marks turned with the view: held back


def test_title_box_that_also_holds_labelled_columns_is_not_used():
    # Real sheet (docs section 74): an untitled plan joined to titled sections. Closed shapes
    # whose size labels match them contradict the title; the short pairs keep their class.
    doc, kutu = sahne(baslik="A-A KESITI")
    msp = doc.modelspace()
    for i, (a, b) in enumerate(((30, 60), (40, 40), (25, 50), (30, 70), (50, 50), (30, 80))):
        x, y = kutu[0] + 150.0 + i * 180.0, kutu[1] + 150.0
        msp.add_lwpolyline([(x, y), (x + a, y), (x + a, y + b), (x, y + b)], close=True, dxfattribs={"layer": "KOLON"})
        msp.add_text(f"S{i + 1} {a}/{b}", dxfattribs={"insert": (x + a + 8, y + b / 2), "height": ra.YAZI, "layer": "YAZI"})
        msp.add_line((x - 60, y - 30), (x + 120, y - 30), dxfattribs={"layer": "DONATI"})
    _guvenilir, _belirsiz, icerdekiler = analiz(doc, kutu)
    # The contradicted title is not used ...
    assert "KESIT_BAGLAMI_ADAYI_ANA_PLAN_KIRISI_DEGIL" not in {s for _g, s in icerdekiler}
    # ... and the stubs, 100 cm below the columns, reach none of them.
    assert [g for g, _s in icerdekiler] == ["BELIRSIZ"] * 4
