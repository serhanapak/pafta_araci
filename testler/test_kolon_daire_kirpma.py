"""Clip class of a circle inside a clipped block reference uses the circle's exact WCS box.

A circle with centre C and radius r in its own plane is C + r (cos t * ux + sin t * uy).
An affine block-to-WCS map takes it to C' + cos t * A + sin t * B, where A and B are
the images of r * ux and r * uy. Along WCS X it reaches C'.x +- sqrt(A.x**2 + B.x**2),
along Y C'.y +- sqrt(A.y**2 + B.y**2). (With the 2x2 linear part [[a, c], [b, d]]:
r * sqrt(a**2 + c**2) and r * sqrt(b**2 + d**2); r in both axes for a rotation.)

The four transformed quadrant points C' +- A, C' +- B span a smaller box as soon as
the map turns the circle's axes away from the WCS axes: at 45 degrees their box
has a half-extent of r / sqrt(2). A boundary between the two boxes cuts the circle.
"""
import math
import random

import ezdxf
import pytest
from ezdxf.math import Matrix44
from ezdxf.xclip import XClip

from pafta import kirpma, kolon
from pafta.birim import Ayar


def _analiz(doc):
    return kolon.kolonlari_isle(doc, doc.modelspace(), ["KOLON"], Ayar.olustur("cm"), duzelt=False)


def _daireli_referans(yaricap=20.0, **ek):
    doc = ezdxf.new("R2010")
    doc.blocks.new("B").add_circle((0, 0), yaricap, dxfattribs={"layer": "KOLON"})
    ref = doc.modelspace().add_blockref("B", (0, 0), dxfattribs=dict({"layer": "KOLON"}, **ek))
    return doc, ref


def _wcs_karesi(ref, yarim_x, yarim_y=None):
    """Clip the reference with a boundary that is the WCS box (+-yarim_x, +-yarim_y)."""
    yarim_y = yarim_x if yarim_y is None else yarim_y
    ters = ref.matrix44()
    ters.inverse()
    koseler = [(-yarim_x, -yarim_y), (yarim_x, -yarim_y), (yarim_x, yarim_y), (-yarim_x, yarim_y)]
    XClip(ref).set_block_clipping_path([ters.transform((x, y, 0)).xy for x, y in koseler])
    durum, cokgen = kirpma.kirpma_siniri(ref)
    assert durum == "SINIR"
    assert sorted((round(x, 6), round(y, 6)) for x, y in cokgen) == sorted(
        (round(x, 6), round(y, 6)) for x, y in koseler)


def _kodlar(sonuc):
    return [b.kod for b in sonuc.bulgular if b.kod.startswith("KOLON_XCLIP")]


def test_45_derece_donuk_daire_siniri_kesiyorsa_iceride_sayilmaz():
    """Boundary at +-17: outside the quadrant-point box (+-14.14), inside the circle (+-20)."""
    doc, ref = _daireli_referans(rotation=45)
    _wcs_karesi(ref, 17.0)
    sonuc = _analiz(doc)
    assert _kodlar(sonuc) == ["KOLON_XCLIP_KISMEN_BELIRSIZ"]
    assert sonuc.kolonlar == []
    bulgu = next(b for b in sonuc.bulgular if b.kod == "KOLON_XCLIP_KISMEN_BELIRSIZ")
    assert bulgu.detay["kirpma_durumu"] == kirpma.KISMEN


@pytest.mark.parametrize("aci", [17, 30, 45, 137.5, 200, 315])
def test_egik_donuk_daire_gercek_kutusuyla_siniflanir(aci):
    """Just inside the true box: crossing. Clear of the circle: visible as before."""
    doc, ref = _daireli_referans(rotation=aci)
    _wcs_karesi(ref, 19.9)
    sonuc = _analiz(doc)
    assert _kodlar(sonuc) == ["KOLON_XCLIP_KISMEN_BELIRSIZ"] and sonuc.kolonlar == []

    doc, ref = _daireli_referans(rotation=aci)
    _wcs_karesi(ref, 20.1)
    sonuc = _analiz(doc)
    assert _kodlar(sonuc) == [] and len(sonuc.kolonlar) == 1


def test_eksenlere_paralel_daire_sinifi_degismez():
    for aci in (0, 90, 180, 270):
        for yarim, kodlar, adet in ((20.1, [], 1), (19.9, ["KOLON_XCLIP_KISMEN_BELIRSIZ"], 0)):
            doc, ref = _daireli_referans(rotation=aci)
            _wcs_karesi(ref, yarim)
            sonuc = _analiz(doc)
            assert _kodlar(sonuc) == kodlar and len(sonuc.kolonlar) == adet


def test_tamamen_disaridaki_daire_disarida_kalir():
    doc, ref = _daireli_referans(rotation=45)
    ters = ref.matrix44()
    ters.inverse()
    XClip(ref).set_block_clipping_path(
        [ters.transform((x, y, 0)).xy for x, y in ((100, 100), (200, 100), (200, 200), (100, 200))])
    sonuc = _analiz(doc)
    assert _kodlar(sonuc) == ["KOLON_XCLIP_DISINDA"] and sonuc.kolonlar == []


def test_esit_olmayan_olcekte_donuk_daire_elips_kutusuyla_siniflanir():
    """xscale 3, rotation 45, r 20: the image is an ellipse with half-axes 60 and 20 at 45
    degrees; its box half-extent is sqrt(60**2 + 20**2) / sqrt(2) = 44.72 in X and Y, the
    quadrant points reach 42.43 only."""
    yarim = math.sqrt(60.0 ** 2 + 20.0 ** 2) / math.sqrt(2.0)
    for sinir, kodlar, adet in ((yarim + 0.1, [], 1), (yarim - 0.1, ["KOLON_XCLIP_KISMEN_BELIRSIZ"], 0),
                                (43.5, ["KOLON_XCLIP_KISMEN_BELIRSIZ"], 0)):
        doc, ref = _daireli_referans(rotation=45, xscale=3.0)
        _wcs_karesi(ref, sinir)
        sonuc = _analiz(doc)
        assert _kodlar(sonuc) == kodlar and len(sonuc.kolonlar) == adet, sinir


def test_daire_kutusu_yogun_ornekleme_ile_ayni():
    """The box formula against 20 000 sampled points of the transformed circle, for random
    affine maps (rotation, non-uniform scale, mirror, tilted circle plane)."""
    rng = random.Random(4711)
    for _ in range(300):
        doc = ezdxf.new("R2010")
        daire = doc.blocks.new("B").add_circle(
            (rng.uniform(-50, 50), rng.uniform(-50, 50)), rng.uniform(1, 40), dxfattribs={"layer": "KOLON"})
        if rng.random() < 0.3:
            daire.dxf.extrusion = (0, 0, -1)
        matris = Matrix44.scale(rng.choice((1, -1)) * rng.uniform(0.2, 5), rng.uniform(0.2, 5), 1.0) \
            @ Matrix44.z_rotate(rng.uniform(0, 2 * math.pi)) \
            @ Matrix44.translate(rng.uniform(-1e3, 1e3), rng.uniform(-1e3, 1e3), 0)
        merkez, bicim = kolon._eski_blok_adayi(daire, matris)
        x0, y0, x1, y1 = kolon._daire_kutusu(bicim[1])
        noktalar = [matris.transform(p) for p in daire.vertices([k * 360.0 / 20000 for k in range(20000)])]
        xs, ys = [p.x for p in noktalar], [p.y for p in noktalar]
        pay = 1e-6 * max(x1 - x0, y1 - y0)
        assert min(xs) >= x0 - 1e-9 and max(xs) <= x1 + 1e-9 and min(ys) >= y0 - 1e-9 and max(ys) <= y1 + 1e-9
        assert min(xs) - x0 <= pay and x1 - max(xs) <= pay and min(ys) - y0 <= pay and y1 - max(ys) <= pay
        assert math.isclose((x0 + x1) / 2, merkez[0], abs_tol=1e-9) and math.isclose((y0 + y1) / 2, merkez[1], abs_tol=1e-9)
