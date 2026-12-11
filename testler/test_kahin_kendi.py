"""The oracle checked against itself by second, independent methods and hand cases.

Before the oracle is allowed to judge SCA, each routine is compared with a
different derivation: Newton root vs ``Decimal.sqrt``; Taylor sine/cosine vs
sin^2 + cos^2 = 1 and the addition theorem; crossing-number point-in-polygon
vs the winding number; shoelace area vs fan triangulation; segment distance
vs a dense parametric minimum; INSERT definition vs hand-computed cases and
vs direct composition of elementary maps; ellipse axes vs sampling.
Seeded (``random.Random(seed)``), stdlib only.
"""
from __future__ import annotations

import math
import random
from decimal import Decimal, localcontext
from fractions import Fraction

import pytest

from testler.kahin import donusum as kd
from testler.kahin import duzlem as kg
from testler.kahin import sayi as ks
from testler.kahin.uretec import yildiz

TOHUMLAR = range(0, 40)          # seed range used below


def test_karekok_newton_ile_decimal_sqrt_ayni():
    rng = random.Random(1)
    for _ in range(300):
        x = Fraction(rng.randint(1, 10 ** 12), rng.randint(1, 10 ** 12)) * Fraction(10) ** rng.randint(-40, 40)
        a = ks.karekok(x)
        with localcontext() as ctx:
            ctx.prec = ks.HASSASIYET + 10
            b = ks.ondalik(x).sqrt()
            assert abs(a - b) <= b * Decimal(10) ** -(ks.HASSASIYET - 8), x


def test_pi_bilinen_basamaklar():
    assert str(ks.pi())[:52] == "3.14159265358979323846264338327950288419716939937510"


@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_sin_cos_ozdeslikleri(tohum):
    """sin^2 + cos^2 = 1 and sin(a + b) = sin a cos b + cos a sin b, to 1e-50."""
    rng = random.Random(tohum)
    a, b = rng.uniform(-1e4, 1e4), rng.uniform(-720, 720)
    sa, ca, sb, cb = ks.sin_derece(a), ks.cos_derece(a), ks.sin_derece(b), ks.cos_derece(b)
    assert abs(sa * sa + ca * ca - 1) < Fraction(1, 10 ** 50), (tohum, a)
    s_ab = ks.sin_derece(Fraction(a) + Fraction(b))
    assert abs(s_ab - (sa * cb + ca * sb)) < Fraction(1, 10 ** 50), (tohum, a, b)
    # float math agrees to a few ULP for moderate angles
    assert abs(float(sa) - math.sin(math.radians(a))) < 1e-12


def test_sin_cos_dik_acilar_kesin():
    for d, (s, c) in {0: (0, 1), 90: (1, 0), 180: (0, -1), 270: (-1, 0), -90: (-1, 0), 450: (1, 0)}.items():
        assert ks.sin_derece(d) == s and ks.cos_derece(d) == c


_yildiz = yildiz


@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_nokta_cokgen_sarma_sayisi_ile_ayni(tohum):
    rng = random.Random(tohum)
    cokgen = _yildiz(rng, rng.randint(3, 12))
    assert kg.basit_mi(cokgen)
    for _ in range(60):
        p = (rng.uniform(-12, 12), rng.uniform(-12, 12))
        sinif = kg.nokta_cokgen(p, cokgen)
        w = kg.sarma_sayisi(p, cokgen)
        assert sinif == (kg.ICERIDE if w != 0 else kg.DISARIDA), (tohum, p)
    # every vertex and edge midpoint is on the boundary
    for a, b in kg.kenarlar(cokgen):
        assert kg.nokta_cokgen(a, cokgen) == kg.SINIRDA
        assert kg.nokta_cokgen(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), cokgen) == kg.SINIRDA


@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_alan_ucgen_yelpazesi_ile_ayni(tohum):
    rng = random.Random(tohum)
    cokgen = _yildiz(rng, rng.randint(3, 12), merkez=(rng.uniform(-1e6, 1e6), rng.uniform(-1e6, 1e6)))
    p = [kg.nokta(q) for q in cokgen]
    yelpaze = sum(kg.capraz(kg.fark(p[i], p[0]), kg.fark(p[i + 1], p[0])) for i in range(1, len(p) - 1)) / 2
    assert kg.alan_isaretli(cokgen) == yelpaze
    assert kg.yonelim(cokgen) == 1                                # angles sorted: counter-clockwise
    assert kg.yonelim(cokgen[::-1]) == -1


def test_basit_mi_el_durumlari():
    assert kg.basit_mi([(0, 0), (4, 0), (4, 4), (0, 4)])
    assert not kg.basit_mi([(0, 0), (4, 4), (4, 0), (0, 4)])               # bow tie
    assert not kg.basit_mi([(0, 0), (4, 0), (2, 0), (2, 3)])               # edge folds back
    assert not kg.basit_mi([(0, 0), (4, 0), (4, 4), (2, 0), (0, 4)])       # vertex touches an edge


@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_parca_mesafesi_yogun_ornekleme_ile_tutarli(tohum):
    """Exact distance <= every sampled distance, and the dense minimum is within one sample step."""
    rng = random.Random(tohum)
    a, b, p = [(rng.uniform(-5, 5), rng.uniform(-5, 5)) for _ in range(3)]
    d2 = kg.nokta_parca_kare(p, a, b)
    n = 2000
    ornek = min(kg.uzaklik_kare(p, (Fraction(a[0]) + Fraction(i, n) * (Fraction(b[0]) - Fraction(a[0])),
                                    Fraction(a[1]) + Fraction(i, n) * (Fraction(b[1]) - Fraction(a[1]))))
                for i in range(n + 1))
    assert d2 <= ornek
    adim = math.dist(a, b) / n
    assert math.sqrt(ornek) - math.sqrt(d2) <= adim + 1e-12
    # segment-segment: symmetric and zero for crossing diagonals
    c, d = [(rng.uniform(-5, 5), rng.uniform(-5, 5)) for _ in range(2)]
    assert kg.parca_parca_kare(a, b, c, d) == kg.parca_parca_kare(d, c, b, a)
    assert kg.parca_parca_kare((0, 0), (2, 2), (0, 2), (2, 0)) == 0


def test_dogru_kesisimi_ve_paralellik_el_durumlari():
    assert kg.dogru_kesisimi((0, 0), (1, 1), (0, 1), (1, 0)) == (Fraction(1, 2), Fraction(1, 2))
    assert kg.dogru_kesisimi((0, 0), (1, 1), (0, 1), (2, 3)) is None
    assert kg.paralel_mi((1, 0), (-3, 0), 0)
    s = math.sin(math.radians(0.25))
    assert kg.paralel_mi((1, 0), (math.cos(math.radians(0.2)), math.sin(math.radians(0.2))), s)
    assert not kg.paralel_mi((1, 0), (math.cos(math.radians(0.3)), math.sin(math.radians(0.3))), s)
    assert kg.aralik_ortusmesi(0, 4, 3, 10) == 1 and kg.aralik_ortusmesi(4, 0, 5, 6) == -1
    assert kg.aralik_ortusmesi(0, 4, 4, 6) == 0


def test_kutu_cokgen_el_durumlari():
    kare = [(0, 0), (10, 0), (10, 10), (0, 10)]
    assert kg.kutu_cokgen((2, 2, 3, 3), kare) == (kg.ICERIDE, Fraction(4))
    assert kg.kutu_cokgen((12, 2, 13, 3), kare) == (kg.DISARIDA, Fraction(4))
    assert kg.kutu_cokgen((10, 2, 13, 3), kare)[0] == kg.KISMEN           # touches an edge
    assert kg.kutu_cokgen((-1, -1, 11, 11), kare)[0] == kg.KISMEN         # polygon inside box
    assert kg.kutu_cokgen((5, 5, 5, 5), kare)[0] == kg.ICERIDE            # a point


def test_insert_el_durumlari():
    """Hand cases straight from the definition."""
    # 90 degrees, scale 2, insert (10, 0): (1, 0) -> (10, 2)
    m = kd.insert_donusumu(insert=(10, 0, 0), olcek=(2, 2, 1), donme=90)
    assert m.uygula((1, 0, 0)) == (10, 2, 0)
    # base point is taken off before the scale: base (1, 1), q = (1, 1) lands on the insertion point
    m = kd.insert_donusumu(insert=(5, 7, 0), olcek=(3, -2, 1), donme=30, taban=(1, 1, 0))
    assert m.uygula((1, 1, 0)) == (5, 7, 0)
    # extrusion (0, 0, -1): OCS x axis is -X, y axis +Y (mirror in x)
    m = kd.insert_donusumu(insert=(4, 1, 0), ekstruzyon=(0, 0, -1))
    assert m.uygula((1, 0, 0)) == (-5, 1, 0)
    # MINSERT cell (row 1, column 2), spacing (row 5, column 3), rotated 90, scale 10: offset NOT scaled
    m = kd.insert_donusumu(olcek=(10, 10, 1), donme=90, hucre=(1, 2), aralik=(5, 3))
    assert m.uygula((0, 0, 0)) == (-5, 6, 0)


@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_ocs_eksenleri_dik_birim_sag_el(tohum):
    rng = random.Random(tohum)
    e = rng.choice([(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)),
                    (1e-3, -2e-3, 1.0), (0.01, 0.0, -1.0), (1.0, 0.0, 0.0)])
    Ax, Ay, N = kd.ocs_eksenleri(e)
    kucuk = Fraction(1, 10 ** 50)
    for u in (Ax, Ay, N):
        assert abs(sum(c * c for c in u) - 1) < kucuk
    for u, v in ((Ax, Ay), (Ay, N), (Ax, N)):
        assert abs(sum(a * b for a, b in zip(u, v))) < kucuk
    # right handed: Ax x Ay = N
    capraz = kd._capraz(Ax, Ay)
    assert all(abs(a - b) < kucuk for a, b in zip(capraz, N))


@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_insert_temel_donusumlerin_bilesimine_esit(tohum):
    """Second derivation: translate(-B), scale, rotate, translate(P), OCS, applied one by one."""
    rng = random.Random(tohum)
    P = (rng.uniform(-1e3, 1e3), rng.uniform(-1e3, 1e3), 0.0)
    S = (rng.uniform(-3, 3), rng.uniform(-3, 3), 1.0)
    th = rng.uniform(-400, 400)
    B = (rng.uniform(-9, 9), rng.uniform(-9, 9), 0.0)
    e = (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.1, 1))
    q = (rng.uniform(-50, 50), rng.uniform(-50, 50), 0.0)
    m = kd.insert_donusumu(insert=P, olcek=S, donme=th, ekstruzyon=e, taban=B)
    v = [Fraction(q[i]) - Fraction(B[i]) for i in range(3)]
    v = [v[i] * Fraction(S[i]) for i in range(3)]
    c, s = ks.cos_derece(th), ks.sin_derece(th)
    v = [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]]
    v = [v[i] + Fraction(P[i]) for i in range(3)]
    Ax, Ay, N = kd.ocs_eksenleri(e)
    w = [v[0] * Ax[i] + v[1] * Ay[i] + v[2] * N[i] for i in range(3)]
    assert all(abs(a - b) < Fraction(1, 10 ** 45) for a, b in zip(m.uygula(q), w))


@pytest.mark.parametrize("tohum", TOHUMLAR)
def test_elips_eksenleri_ornekleme_ile_tutarli(tohum):
    rng = random.Random(tohum)
    A = ((rng.uniform(-3, 3), rng.uniform(-3, 3)), (rng.uniform(-3, 3), rng.uniform(-3, 3)))
    r = rng.uniform(0.1, 5)
    buyuk2, kucuk2 = kd.elips_eksenleri_kare(A, r)
    hx2, hy2 = kd.elips_kutusu_yaricap_kare(A, r)
    n = 4000
    uz2, xs, ys = [], [], []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = r * (A[0][0] * math.cos(t) + A[0][1] * math.sin(t))
        y = r * (A[1][0] * math.cos(t) + A[1][1] * math.sin(t))
        uz2.append(x * x + y * y)
        xs.append(abs(x))
        ys.append(abs(y))
    # sampled extremes lie inside the exact ones and approach them to second order in the step
    pay = 1e-5 * float(buyuk2)
    assert max(uz2) <= float(buyuk2) * (1 + 1e-12) and max(uz2) >= float(buyuk2) - pay
    assert min(uz2) >= float(kucuk2) * (1 - 1e-12) - 1e-12 and min(uz2) <= float(kucuk2) + pay
    assert max(xs) <= math.sqrt(float(hx2)) * (1 + 1e-12) and max(xs) >= math.sqrt(float(hx2)) * (1 - 1e-5)
    assert max(ys) <= math.sqrt(float(hy2)) * (1 + 1e-12) and max(ys) >= math.sqrt(float(hy2)) * (1 - 1e-5)
