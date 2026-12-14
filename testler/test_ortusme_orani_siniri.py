"""The inclusive 4/5 overlap boundary of beam pairing does not depend on scale or position.

Values from real sheet K100 scaled ten times about its region centre: a pair exactly at
the boundary in exact geometry came out as 0.7999999999997868 and was rejected, while the
same pair scaled about the origin was accepted (16 pairs, 40 -> 24 reliable beams).
"""
import math

import pytest

from pafta.kiris_eslestirme import _ORTUSME_GORELI_PAY, _ortusme_orani

ORTUSME, BOY = 0.035777087639979985, 0.0447213595499869


@pytest.mark.parametrize("olcek", [1.0, 3.0, 7.0, 10.0, 100.0, 0.1, 2.0 ** 20, 1e-6])
@pytest.mark.parametrize("koordinat", [2.7, 8.7, 0.0])
def test_sinirdaki_cift_her_olcekte_kabul(olcek, koordinat):
    noise = 16 * math.ulp(max(1e-300, koordinat * olcek))
    assert _ortusme_orani(ORTUSME * olcek, BOY * olcek, noise) == 0.8


@pytest.mark.parametrize("oran", [0.79, 0.7999, 0.79999999])
def test_sinirin_altindaki_cift_reddedilir(oran):
    assert _ortusme_orani(oran * 50.0, 50.0, 16 * math.ulp(1000.0)) < 0.8


def test_pay_boyutsuz_ve_kucuk():
    assert _ORTUSME_GORELI_PAY == 1e-12
