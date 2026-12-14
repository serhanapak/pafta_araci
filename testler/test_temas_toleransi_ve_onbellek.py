"""Astra B04-B06: one numeric contact tolerance, malformed points, outline cache key."""
import math
from types import SimpleNamespace as NS

import pytest

from pafta import kiris
from pafta.geometri import TEMAS_ULP_KATI, segment_poligon_mesafesi, temas_sayisal_toleransi
from pafta.kat import _dikey_kiris_baglantilari
from pafta.profil import _beam_polygon_links


def _kare(o):
    return [(o, 0.0), (o + 40.0, 0.0), (o + 40.0, 40.0), (o, 40.0)]


@pytest.mark.parametrize("o", [0.0, 1e3, 2.0 ** 28, 1e9, 2.0 ** 40, 1e12])
# Up to the shared tolerance (32 ULP) all three predicates agree, and far beyond it.
# Between 32 ULP and 1e-12 of the segment length the segment/outline distance still
# reports an intersection (its own crossing allowance); that band is documented, not
# closed here.
@pytest.mark.parametrize("adim", [0, 1, 16, 17, 24, 32, 10 ** 6])
def test_uc_ve_tasiyici_temasi_ayni_aciklikta_ayni_karari_verir(o, adim):
    p = _kare(o)
    u = math.ulp(o + 40.0)
    bas = o + 40.0 + adim * u
    seg = [(bas, 20.0), (bas + 100.0, 20.0)]
    uc = bool(kiris._tasiyici_kontur_temas_kaniti(seg[0], seg[1], [NS(geometri_noktalari=p, kaynak_handle="a",
                                                                       kutu=(o, 0, o + 40, 40))]))
    aday = [dict(geometri=seg, kaynak_handle=["b"], kanitlar={"kesit_notu": {"geometrik_genislik_ham": 30}})]
    kolon = _dikey_kiris_baglantilari(NS(kutu=(o, 0.0, o + 40.0, 40.0), geometri_noktalari=p, kaynak_handle="a"), aday)
    perde = _beam_polygon_links(p, aday)

    def eksen(z):
        return bool(z) and z[0]["relation"].startswith("CENTERLINE_TOUCHES")

    assert uc == eksen(kolon) == eksen(perde), (o, adim, uc, kolon, perde)


def test_temas_toleransi_tek_tanim():
    assert temas_sayisal_toleransi(0.0) == 1e-12
    assert temas_sayisal_toleransi(2.0 ** 40) == math.ulp(2.0 ** 40) * TEMAS_ULP_KATI
    assert temas_sayisal_toleransi(float("inf")) == 1e-12


@pytest.mark.parametrize("seg", [[(2,), (4, 3)], [(4, 3), ()], [None, (1, 1)], [{"x": 1}, (1, 1)]])
def test_eksik_koordinatli_uc_veri_hatasi_degil_none(seg):
    assert segment_poligon_mesafesi(seg, [(0, 0), (3, 0), (2, 2)]) is None


def test_konturu_degisen_tasiyici_onbellekten_okunmaz():
    t = [NS(geometri_noktalari=[(0, 0), (20, 0), (20, 20), (0, 20)], kaynak_handle="A", handle="A")]

    def temas():
        return bool(kiris._tasiyici_kontur_temas_kaniti((1, 1), (200, 1), t))

    assert temas() is True
    t[0].geometri_noktalari = [(u + 50, v) for u, v in t[0].geometri_noktalari]
    assert temas() is False
