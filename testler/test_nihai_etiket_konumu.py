"""CD-05/06/08/09/10/11 and arc faces: label position and layer voting.

Expected values are fixed by the construction (a 32 cm face pair, a 32/64
beam tag or a 32/256 wall tag between the faces); the engine's own output is
never the reference.
"""
from __future__ import annotations

import ezdxf
import pytest
from ezdxf.enums import TextEntityAlignment

from pafta.etiket_olcek import etiket_olcek_onerisi
from pafta.geometri import metin_wcs_noktasi
from pafta.kiris_etiket import kiris_katmani_onerisi
from pafta.perde_etiket import perde_katmani_onerisi

ONERI = {"K": kiris_katmani_onerisi, "P": perde_katmani_onerisi}
YAZI = {"K": "K{0} 32/64", "P": "P{0} 32/256"}


def _plan(mod, tip, adet=5):
    d = ezdxf.new()
    m = d.modelspace()
    for j in range(adet):
        x = 500 + 1000 * j
        for k in (0, 1):
            y = 32 * k
            x0 = (x + 10 if k else x - 266) if mod == "kopuk" else x - 128
            a, b = (x0, y), (x0 + 256, y)
            if k and mod == "ters_yuz":
                a, b = b, a
            if mod == "genis" and k:
                a, b = (x0 + 256, 64), (x0, 64)
            if mod in ("ocs", "yay"):
                pts = [(-a[0], a[1], 0.0), (-b[0], b[1], 0.0)] if mod == "ocs" else [(*a, 1.0), (*b, 0.0)]
                m.add_lwpolyline(pts, format="xyb", dxfattribs={"layer": "Q7",
                                 "extrusion": (0, 0, -1) if mod == "ocs" else (0, 0, 1)})
            else:
                m.add_line(a, b, dxfattribs={"layer": "Q7"})
        kopya = 5 if mod == "kopya" else 1
        for _ in range(kopya):
            yer = (128, 16) if mod == "kopya" else (x, 16)
            t = m.add_text(YAZI[tip].format(1 if mod == "kopya" else j + 1), dxfattribs={"height": 4})
            if mod == "capa":
                # first point far away, the CENTER alignment point at the beam
                t.dxf.insert = (x, 1450)
                t.dxf.halign = 1
                t.dxf.align_point = (x, 16)
            elif mod == "capa_uzak":
                t.dxf.insert = (x, 16)
                t.dxf.halign = 1
                t.dxf.align_point = (x, 1450)
            else:
                t.dxf.insert = yer
        if mod == "kopya":
            break
    return d


@pytest.mark.parametrize("tip", ["K", "P"])
@pytest.mark.parametrize("mod,beklenen", [
    ("normal", "Q7"), ("ters_yuz", "Q7"), ("ocs", "Q7"), ("capa", "Q7"),
    ("genis", None), ("kopuk", None), ("capa_uzak", None), ("yay", None), ("kopya", None),
])
def test_katman_oylamasi_fiziksel_kanit(tip, mod, beklenen):
    if mod == "kopya":
        # five copies of ONE tag at one place over ONE face pair: one observation
        d = ezdxf.new(); m = d.modelspace()
        for y in (0, 32):
            m.add_line((0, y), (256, y), dxfattribs={"layer": "Q7"})
        for _ in range(5):
            m.add_text(YAZI[tip].format(1), dxfattribs={"insert": (128, 16), "height": 4})
    else:
        d = _plan(mod, tip)
    assert ONERI[tip](d, 1.0).katman == beklenen


def test_hizali_metin_gorunur_capa():
    d = ezdxf.new(); m = d.modelspace()
    t = m.add_text("X", dxfattribs={"height": 2})
    t.set_placement((10, 20), align=TextEntityAlignment.MIDDLE_CENTER)
    t.dxf.insert = (9999, 9999)  # stale first point
    p = metin_wcs_noktasi(t)
    assert (p.x, p.y) == (10, 20)
    f = m.add_text("X", dxfattribs={"height": 2})
    f.set_placement((0, 0), (40, 0), align=TextEntityAlignment.FIT)
    q = metin_wcs_noktasi(f)
    assert (q.x, q.y) == (20, 0)
    assert tuple(metin_wcs_noktasi(f, hizalama_noktasi=False))[:2] == (0, 0)


@pytest.mark.parametrize("sira", [0, 1])
def test_esit_uzaklikta_farkli_olcek_tek_kazanan_secmez(sira):
    # CD-06: five 30 x 60 columns; at the same distance "30/60" (scale 1) and
    # "60/120" (scale 2). File order must not pick the scale.
    d = ezdxf.new(); m = d.modelspace()
    for i in range(5):
        x = 300 + 1000 * i
        m.add_lwpolyline([(x - 15, 270), (x + 15, 270), (x + 15, 330), (x - 15, 330)], close=True,
                         dxfattribs={"layer": "KOLON"})
        yazilar = [(f"S{i + 1} 30/60", (x - 5, 300)), (f"S{i + 1} 60/120", (x + 5, 300))]
        for metin, yer in (yazilar if sira == 0 else yazilar[::-1]):
            m.add_text(metin, dxfattribs={"insert": yer, "height": 3})
    sonuc = etiket_olcek_onerisi(d)
    assert sonuc.durum != "ONERI"
