"""Beam width exactly on the 10 cm / 80 cm limits: same decision however the pair is placed.

The limits used to be compared without any allowance, so a pair drawn exactly
on a limit was kept or dropped by floating-point noise: a rotated or shifted
copy of the same drawing gave a different answer. Synthetic geometry only.
"""
import math

import pytest

import pafta.kiris as K
from pafta.birim import Ayar
from pafta.geometri import genislik_sinirlari, koordinat_buyuklugu

ACILAR = [0.0, 17.0, 30.0, 45.0, 73.3, 90.0, 123.456]
KONUMLAR = [(0.0, 0.0), (1234.567, -987.654), (250000.3, 410000.7), (-3.1e6, 2.7e6)]


def _cift(genislik, aci, konum, uzunluk=400.0):
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    def nokta(x, y):
        return (konum[0] + x * c - y * s, konum[1] + x * s + y * c)
    return [(nokta(0.0, 0.0), nokta(uzunluk, 0.0)), (nokta(0.0, genislik), nokta(uzunluk, genislik))]


def _eksen_sayisi(genislik, aci, konum, birim="cm", carpan=1.0):
    ayar = Ayar.olustur(birim)
    cizgiler = [tuple((x * carpan, y * carpan) for x, y in cizgi)
                for cizgi in _cift(genislik, aci, konum)]
    return len(K._parcalari_ve_ciftleri_bul(cizgiler, ["A", "B"], ayar, [])[0])


@pytest.mark.parametrize("genislik", [10.0, 80.0])
@pytest.mark.parametrize("aci", ACILAR)
@pytest.mark.parametrize("konum", KONUMLAR)
def test_width_exactly_on_a_limit_is_a_pair_wherever_it_is_drawn(genislik, aci, konum):
    assert _eksen_sayisi(genislik, aci, konum) == 1


@pytest.mark.parametrize("genislik", [9.99, 9.999999, 80.000001, 80.01])
@pytest.mark.parametrize("aci", ACILAR)
@pytest.mark.parametrize("konum", KONUMLAR)
def test_width_clearly_outside_a_limit_is_never_a_pair(genislik, aci, konum):
    assert _eksen_sayisi(genislik, aci, konum) == 0


@pytest.mark.parametrize("birim,carpan", [("mm", 10.0), ("m", 0.01)])
@pytest.mark.parametrize("genislik", [10.0, 80.0])
@pytest.mark.parametrize("aci", ACILAR)
def test_limit_decision_does_not_depend_on_the_drawing_unit(birim, carpan, genislik, aci):
    assert _eksen_sayisi(genislik, aci, (1234.567, -987.654), birim, carpan) == 1


def test_the_unpadded_comparison_really_was_noise_dependent():
    """Guard for the test itself: without the allowance some placements fall outside."""
    outside = 0
    for genislik in (10.0, 80.0):
        for aci in ACILAR:
            for konum in KONUMLAR:
                (p, q), (r, _s) = _cift(genislik, aci, konum)
                length = math.dist(p, q)
                n = (-(q[1] - p[1]) / length, (q[0] - p[0]) / length)
                width = abs((r[0] - p[0]) * n[0] + (r[1] - p[1]) * n[1])
                outside += not 10.0 <= width <= 80.0
    assert outside > 0


def test_allowance_is_noise_sized_and_scales_with_coordinates():
    lo, hi = genislik_sinirlari(10.0, 80.0, 0.0)
    assert 0 < 10.0 - lo <= 1e-7 and 0 < hi - 80.0 <= 1e-7
    lo_far, hi_far = genislik_sinirlari(10.0, 80.0, 1e12)
    assert hi_far - 80.0 == pytest.approx(16.0 * math.ulp(1e12))
    assert 10.0 - lo_far == pytest.approx(16.0 * math.ulp(1e12))
    assert genislik_sinirlari(10.0, 80.0, math.nan) == genislik_sinirlari(10.0, 80.0, 0.0)
    assert genislik_sinirlari(10.0, 80.0, "x") == genislik_sinirlari(10.0, 80.0, 0.0)


def test_coordinate_magnitude_ignores_unusable_values():
    assert koordinat_buyuklugu([(1.0, -7.5), (math.inf, 2.0), ("a", 3.0)]) == 7.5
    assert koordinat_buyuklugu([]) == 0.0
