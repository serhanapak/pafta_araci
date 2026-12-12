"""Column outline, duplicate and relation defects (CD-04, CD-13, CD-15), with analytic expectations.

Every expected value is derived by hand from the drawn geometry:
- capsule 60 x 40 rectangle with two r = 20 half-circle caps: area 2400 + 400*pi,
  box x -20..80, centroid (30, 20) by symmetry;
- a circle drawn as four 90 degree arcs (bulge tan(pi/8)) of radius 30: area 900*pi;
- an L outline written from another start vertex or backwards is the same boundary;
- a beam axis at y = 80 from x = 55 to 72 lies in the notch of an L / U column
  (outside the material) and touches nothing; a beam crossing a circle touches it.
"""
import math

import ezdxf
import pytest

from pafta.birim import Ayar
from pafta.geometri import yayli_halka_ozellikleri
from pafta.kat import _dikey_kiris_baglantilari
from pafta.kolon import kolonlari_isle

TAN = math.tan(math.pi / 8)


def _isle(doc, birim="cm"):
    return kolonlari_isle(doc, doc.modelspace(), ["KOLON"], Ayar.olustur(birim), duzelt=False)


def _kapsul(msp, n=1):
    v = [(60 * j / n, 0, 0) for j in range(n)] + [(60, 0, 1), (60, 40, 0), (0, 40, 1)]
    msp.add_lwpolyline(v, format="xyb", close=True, dxfattribs={"layer": "KOLON"})


@pytest.mark.parametrize("n", [1, 2, 3, 5])
def test_kapsul_alani_kutusu_ve_merkezi_yaylardan(n):
    doc = ezdxf.new()
    _kapsul(doc.modelspace(), n)
    (kolon,) = _isle(doc).kolonlar
    assert kolon.alan == pytest.approx(2400 + 400 * math.pi, rel=1e-12)
    assert kolon.kutu == pytest.approx((-20, 0, 80, 40), abs=1e-9)
    assert kolon.merkez == pytest.approx((30, 20), abs=1e-9)


@pytest.mark.parametrize("ters", [False, True])
def test_dort_yayli_daire_halkasi(ters):
    noktalar = [(30, 0), (0, 30), (-30, 0), (0, -30)]
    bulge = [TAN] * 4
    if ters:
        noktalar, bulge = noktalar[::-1], [-TAN] * 4
    alan, merkez, kutu = yayli_halka_ozellikleri(noktalar, bulge)
    assert alan == pytest.approx(900 * math.pi, rel=1e-12)
    assert merkez == pytest.approx((0, 0), abs=1e-9)
    assert kutu == pytest.approx((-30, -30, 30, 30), abs=1e-9)


L = [(0, 0), (80, 0), (80, 20), (20, 20), (20, 60), (0, 60)]
T = [(0, 0), (80, 0), (80, 20), (50, 20), (50, 60), (30, 60), (30, 20), (0, 20)]


@pytest.mark.parametrize("sekil", [L, T])
@pytest.mark.parametrize("kaydir", [1, 2, 3])
@pytest.mark.parametrize("ters", [False, True])
def test_ayni_dik_acili_sinir_baska_baslangicla_tek_kolon(sekil, kaydir, ters):
    doc = ezdxf.new()
    msp = doc.modelspace()
    ikinci = sekil[kaydir:] + sekil[:kaydir]
    if ters:
        ikinci = ikinci[::-1]
    for p in (sekil, ikinci):
        msp.add_lwpolyline(p, close=True, dxfattribs={"layer": "KOLON"})
    assert len(_isle(doc).kolonlar) == 1


def test_dort_yayli_daire_iki_kez_cizilince_tek_kolon():
    doc = ezdxf.new()
    for _ in range(2):
        doc.modelspace().add_lwpolyline([(x, y, TAN) for x, y in [(30, 0), (0, 30), (-30, 0), (0, -30)]],
                                        format="xyb", close=True, dxfattribs={"layer": "KOLON"})
    assert len(_isle(doc).kolonlar) == 1


def test_dogrulanmamis_yamuk_kopyalari_korunur():
    doc = ezdxf.new()
    for _ in range(2):
        doc.modelspace().add_lwpolyline([(0, 0), (100, 0), (80, 100), (0, 100)], close=True,
                                        dxfattribs={"layer": "KOLON"})
    assert len(_isle(doc).kolonlar) == 2


@pytest.mark.parametrize("aci", [0, 33, 90, 137.5])
def test_donmus_blok_dairesi_iki_kez_yerlesince_tek_kolon(aci):
    doc = ezdxf.new()
    blok = doc.blocks.new("D")
    blok.add_circle((50, 50), 50, dxfattribs={"layer": "KOLON"})
    msp = doc.modelspace()
    msp.add_blockref("D", (0, 0), dxfattribs={"layer": "KOLON"})
    # The same circle once more: rotated about its own centre the boundary is unchanged.
    ref = msp.add_blockref("D", (0, 0), dxfattribs={"layer": "KOLON", "rotation": aci})
    c = math.radians(aci)
    ref.dxf.insert = (50 - (50 * math.cos(c) - 50 * math.sin(c)), 50 - (50 * math.sin(c) + 50 * math.cos(c)), 0)
    assert len(_isle(doc).kolonlar) == 1


def _kiris(y, x0, x1):
    return {"geometri": ((x0, y), (x1, y)), "kaynak_handle": ["K"],
            "kanitlar": {"kesit_notu": {"geometrik_genislik_ham": 10}}}


U = [(0, 0), (100, 0), (100, 100), (80, 100), (80, 25), (20, 25), (20, 100), (0, 100)]


@pytest.mark.parametrize("sekil", [[(0, 0), (100, 0), (100, 30), (30, 30), (30, 100), (0, 100)], U])
@pytest.mark.parametrize("ters", [False, True])
def test_l_ve_u_kolon_bosluktaki_kirise_temas_bildirmez(sekil, ters):
    doc = ezdxf.new()
    doc.modelspace().add_lwpolyline(sekil[::-1] if ters else sekil, close=True, dxfattribs={"layer": "KOLON"})
    (kolon,) = _isle(doc).kolonlar
    assert len(_dikey_kiris_baglantilari(kolon, [_kiris(80, 55, 72)])) == 0
    assert len(_dikey_kiris_baglantilari(kolon, [_kiris(50, 5, 15)])) == 1


def test_blok_dairesi_kesen_kirise_temas_bildirir():
    doc = ezdxf.new()
    doc.blocks.new("B").add_circle((50, 50), 50, dxfattribs={"layer": "KOLON"})
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"layer": "KOLON"})
    (kolon,) = _isle(doc).kolonlar
    assert len(_dikey_kiris_baglantilari(kolon, [_kiris(80, 55, 72)])) == 1   # inside the disc
    assert len(_dikey_kiris_baglantilari(kolon, [_kiris(110, 15, 90)])) == 0  # 10 above the top, half width 5


def test_egik_duzlemde_kesin_plan_olcusu_verilmez():
    """CD-03: 40 x 60 on the plane normal (0, 0.8, 0.6) projects to 40 x 36 (area 1440)."""
    from pafta.kolon import KolonOlcuDurumu

    doc = ezdxf.new()
    doc.modelspace().add_lwpolyline([(0, 0), (40, 0), (40, 60), (0, 60)], close=True,
                                    dxfattribs={"layer": "KOLON", "extrusion": (0, 0.8, 0.6)})
    (kolon,) = _isle(doc).kolonlar
    assert kolon.olcu_durumu == KolonOlcuDurumu.BELIRSIZ
    assert kolon.alan == pytest.approx(1440, rel=1e-12)
    assert (kolon.kisa_kenar, kolon.uzun_kenar) == pytest.approx((36, 40), abs=1e-9)


def test_genisligi_bilinmeyen_kiris_kutu_yedegini_kaybetmez():
    """A beam whose width is unknown, axis ending 1.5 outside a circle of r = 25 but inside its box:
    the contact the box fallback reported is kept, as the same unverified relation."""
    import math as _m
    doc = ezdxf.new()
    doc.modelspace().add_circle((0, 0), 25, dxfattribs={"layer": "KOLON"})
    (kolon,) = _isle(doc).kolonlar
    x0 = _m.sqrt(26.5 ** 2 - 17.5 ** 2)
    kiris = {"geometri": ((x0, 17.5), (300, 17.5)), "kaynak_handle": ["K"], "kanitlar": {}}
    (iliski,) = _dikey_kiris_baglantilari(kolon, [kiris])
    assert iliski["relation"] == "CENTERLINE_INTERSECTS_AXIS_ALIGNED_BOX_FALLBACK"
    assert iliski["physical_support_verified"] is False


def test_genisligi_bilinmeyen_kiris_yamuk_kolonda_kutu_yedegini_kaybetmez():
    """A four-corner outline that is not a rectangle (P091 shape): the box fallback is kept."""
    doc = ezdxf.new()
    doc.modelspace().add_lwpolyline([(6, 82), (0, 2), (30, 0), (36, 82)], close=True, dxfattribs={"layer": "KOLON"})
    (kolon,) = _isle(doc).kolonlar
    kiris = {"geometri": ((-300, 81), (2, 81)), "kaynak_handle": ["K"], "kanitlar": {}}   # stops 0.1 + before the slanted face
    (iliski,) = _dikey_kiris_baglantilari(kolon, [kiris])
    assert iliski["relation"] == "CENTERLINE_INTERSECTS_AXIS_ALIGNED_BOX_FALLBACK"
