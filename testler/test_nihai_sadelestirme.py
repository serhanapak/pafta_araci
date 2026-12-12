"""CD-12: vertex simplification must not erase a real deviation.

Expected values come from exact rational geometry (Fraction), never from the
engine. A contour is a rectangle only if every original vertex lies on the
rectangle's boundary within the documented relative allowance; start vertex,
winding and collinear subdivision must not change the decision.
"""
from __future__ import annotations

from fractions import Fraction as F

import ezdxf
import pytest

from pafta.geometri import (DIKDORTGEN_BAGIL_TOLERANSI, dikdortgen_kenar_olculeri,
                            ortogonal_poligon_ozellikleri, sadelestirme_sapmasi_kabul)


def _alan(points):
    pts = [(F(x), F(y)) for x, y in points]
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def _varyantlar(points):
    for start in (0, 1, len(points) // 2, len(points) - 1):
        ring = points[start:] + points[:start]
        yield ring
        yield ring[::-1]


def _cadir(apex, n=50):
    # 600 x 30 outline whose bottom edge rises to (300, apex); right half in n steps.
    right = [(300 + F(300 * j, n), F(apex) * (1 - F(j, n))) for j in range(1, n + 1)]
    return [(F(0), F(0)), (F(300), F(apex)), *right, (F(600), F(30)), (F(0), F(30))]


def _lw(points):
    return ezdxf.new().modelspace().add_lwpolyline([(float(x), float(y)) for x, y in points], close=True)


@pytest.mark.parametrize("apex", [3, 1, F(1, 2)])
def test_gercek_sapma_dikdortgen_sayilmaz(apex):
    pts = _cadir(apex)
    # independent reference: area differs from the rectangle by 600*apex/2
    assert _alan(pts) == 600 * 30 - F(600) * F(apex) / 2
    assert F(apex) > 600 * F(DIKDORTGEN_BAGIL_TOLERANSI)  # deviation exceeds the allowance
    for ring in _varyantlar(pts):
        fl = [(float(x), float(y)) for x, y in ring]
        assert ortogonal_poligon_ozellikleri(fl) is None
        assert dikdortgen_kenar_olculeri(_lw(ring)) is None


@pytest.mark.parametrize("n", [1, 2, 17, 50])
def test_dogrusal_bolme_dikdortgeni_degistirmez(n):
    pts = _cadir(0, n)
    assert _alan(pts) == 600 * 30
    for ring in _varyantlar(pts):
        fl = [(float(x), float(y)) for x, y in ring]
        o = ortogonal_poligon_ozellikleri(fl)
        assert o is not None and o["sekil"] == "DIKDORTGEN"
        assert o["yerel_boyutlar"] == pytest.approx((30.0, 600.0), abs=1e-9)
        assert o["alan"] == pytest.approx(18000.0, abs=1e-6)
        assert dikdortgen_kenar_olculeri(_lw(ring)) == pytest.approx((30.0, 600.0), abs=1e-9)


def test_sehim_ileri_ters_ayni_karar():
    # Codex T4 short flow: 1200 x 40, bottom edge sags 2 cm at the middle (piecewise linear).
    v = [(F(0), F(0))] + [(600 + F(75, 2) * j, 2 - F(j, 8)) for j in range(17)] + [(F(1200), F(40)), (F(0), F(40))]
    kararlar = {ortogonal_poligon_ozellikleri([(float(x), float(y)) for x, y in r]) is None
                for r in _varyantlar(v)}
    assert kararlar == {True}


def test_yardimci_sapma_siniri():
    ring = [(0.0, 0.0), (5.0, 0.2), (10.0, 0.0), (10.0, 1.0), (0.0, 1.0)]
    assert sadelestirme_sapmasi_kabul(ring, [0, 2, 3, 4], 0.25)
    assert not sadelestirme_sapmasi_kabul(ring, [0, 2, 3, 4], 0.1)
