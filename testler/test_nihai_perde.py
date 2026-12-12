"""Wall boundary equality (CD-14), with analytic expectations.

A boundary is the cyclic sequence of its vertices: the same points visited in
another order outline another region. A different start vertex, the reverse
direction do not change it. An arc is part of
the boundary: one bulged edge of a block wall placed at 0 and 180 degrees
lies on opposite sides (two boundaries); bulges on two opposite edges map
onto each other under the half turn (one boundary).
"""
import ezdxf
import pytest

from pafta.birim import Ayar
from pafta.perde import _geometri_ayni, perdeleri_isle

R = [(0, 0), (320, 0), (320, 40), (0, 40)]


@pytest.mark.parametrize("ikinci, beklenen", [
    (R[::-1], True),
    (R[2:] + R[:2], True),
    ([R[0], (160, 0), *R[1:]], False),   # conservative: not merged
    ([R[0], (80, 10), *R[1:]], False),
    ([(x, y + 2) for x, y in R], False),
    ([(10, 5), (310, 5), (310, 35), (10, 35)], False),
])
def test_sinir_esitligi_cevrimsel(ikinci, beklenen):
    assert _geometri_ayni(R, ikinci) is beklenen


def test_ayni_kose_kumesi_baska_sirayla_ayni_sinir_degil():
    p = [(0, 0), (80, 10), (320, 0), (320, 40), (0, 40)]
    q = [(0, 0), (320, 0), (80, 10), (320, 40), (0, 40)]
    assert _geometri_ayni(p, q) is False


@pytest.mark.parametrize("yaylar, beklenen", [((0,), 2), ((0, 2), 1), ((), 1)])
def test_yayli_blok_perdesi_yarim_donuste(yaylar, beklenen):
    doc = ezdxf.new()
    blok = doc.blocks.new("I")
    p = [(-160, -20), (160, -20), (160, 20), (-160, 20)]
    blok.add_lwpolyline([(x, y, 0.125 if i in yaylar else 0) for i, (x, y) in enumerate(p)],
                        format="xyb", close=True)
    for aci in (0, 180):
        doc.modelspace().add_blockref("I", (200, 400), dxfattribs={"layer": "PERDE", "rotation": aci})
    sonuc = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)
    assert len(sonuc.perdeler) == beklenen
