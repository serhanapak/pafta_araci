"""Title-block outlines on the column layer listed as wall-shape candidates.

Real-sheet finding of the Beta 3 visual audit (2026-12-16, development sheet
P001): a structural program drew the columns, the title-block frame and the
italic logo letters on the same pen layer. Every closed, non-rectangular LINE
loop on the selected vertical layer becomes a ``SECILI_KATMAN_LINE_DONGUSU_
DUZENSIZ_KONTUR`` record, so the frame (corners 0.3-0.4 degrees off square,
drawn by hand) and ten logo letters (61/119 degree parallelograms) were listed
in the interface as wall-shape candidates. They enter no count and no output
drawing; they are review noise inside the title block.

The expectation is fixed by construction (the drawing below contains six
columns, one title-block frame and two logo letters); it does not prescribe the
rule that should remove the noise. That rule is a geometry decision for the
project owner; until then the test is a strict ``xfail``.
"""
import math

import ezdxf
import pytest

from testler.dogruluk.kosu import ciz_ve_analiz

xfail = pytest.mark.xfail(strict=True, raises=AssertionError)


def _dortgen_cizgi(msp, noktalar, katman):
    for p, q in zip(noktalar, noktalar[1:] + noktalar[:1]):
        msp.add_line(p, q, dxfattribs={"layer": katman})


def _antetli_cizim():
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    for ad in ("KOLON", "KIRIS", "YAZI"):
        doc.layers.add(ad)
    msp = doc.modelspace()
    for i in range(3):                      # six 40 x 40 cm columns, four LINEs each
        for j in range(2):
            x, y = i * 500, j * 500
            _dortgen_cizgi(msp, [(x - 20, y - 20), (x + 20, y - 20), (x + 20, y + 20), (x - 20, y + 20)], "KOLON")
    x0, y0 = 1400, -900                     # title-block frame, a few tenths of a degree off square
    _dortgen_cizgi(msp, [(x0, y0), (x0 + 900, y0 + 2.0), (x0 + 902.0, y0 + 400), (x0 + 1.5, y0 + 401.0)], "KOLON")
    msp.add_text("ZEMIN KAT KALIP PLANI (1/50)", height=20, dxfattribs={"layer": "YAZI", "insert": (x0 + 60, y0 + 250)})
    msp.add_text("PROJE MUELLIFI", height=12, dxfattribs={"layer": "YAZI", "insert": (x0 + 60, y0 + 120)})
    kayma = 30 / math.tan(math.radians(61))
    for k in range(2):                      # two italic logo letters
        bx, by = x0 + 600 + k * 40, y0 + 300
        _dortgen_cizgi(msp, [(bx, by), (bx + 25, by), (bx + 25 + kayma, by + 30), (bx + kayma, by + 30)], "KOLON")
    return doc, (x0 - 5, y0 - 5, x0 + 907, y0 + 406)


@pytest.fixture(scope="module")
def antet_raporu(tmp_path_factory):
    doc, kutu = _antetli_cizim()
    return ciz_ve_analiz(doc, "antet_kontur", tmp_path_factory.mktemp("antet"), birim_zorla="cm"), kutu


def test_kolonlar_antetten_etkilenmez(antet_raporu):
    rapor, _ = antet_raporu
    assert rapor.dikey_sinif_sayilari.get("KOLON") == 6, dict(rapor.dikey_sinif_sayilari)


@xfail
def test_antet_cercevesi_ve_logo_perde_bicimi_adayi_degildir(antet_raporu):
    rapor, (x0, y0, x1, y1) = antet_raporu
    antette = [
        (a.get("aday_turu"), a.get("sekil"))
        for a in rapor.geometrik_perde_adaylari
        if all(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for p in a["koseler"])
    ]
    assert antette == [], antette
