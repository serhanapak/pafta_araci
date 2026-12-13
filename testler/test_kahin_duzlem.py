"""SCA's plane-geometry helpers against the exact oracle (differential, seeded).

Tolerances are forward rounding-error bounds of the float formula being
tested, stated per function; class/boolean answers are compared exactly
wherever the inputs make the float computation exact, and otherwise only
when the exact answer is farther from the decision boundary than the bound.
Synthetic cases only; agreement here is not accuracy on real drawings.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

import ezdxf
import pytest

from pafta import aks, baglam, geometri, kat, kirpma, kolon, olcu_ipucu, profil
from testler.kahin import donusum as kd
from testler.kahin import duzlem as kg
from testler.kahin.uretec import BOYUTLAR, U, buyukluk, ic_fonksiyon, ofset, yildiz

TOHUMLAR = range(0, 400)        # seeds of the random float cases below


def _nokta_parca_float_siniri(p, a, b, d):
    """Bound for |fl(dist(p, segment a-b)) - dist| with the usual projection formula.

    dx, dy, (p - a): one rounding each, absolute <= u M' with M' <= 2M
    (M = largest |coordinate|); the dot product and length^2 add <= 3u
    relative of sums of |products|, so t is off by <= ~6u |p - a| / |b - a|
    and the foot point a + t (b - a) by <= 6u |p - a| + 2u M <= 14u M; the last
    difference and ``hypot``/``dist`` add u M + 2u d. Total < 16u M + 2u d;
    the bound used is twice that (32u M + 4u d) and nothing wider.
    """
    m = buyukluk(p, a, b)
    return 32 * U * m + 4 * U * d


_NOKTA_PARCA = {
    "geometri.segment_poligon_mesafesi.point_segment_distance":
        ic_fonksiyon(geometri.segment_poligon_mesafesi, "point_segment_distance"),
    "kat._geometrik_perde_semantik_bagla.segment_distance":
        ic_fonksiyon(kat._geometrik_perde_semantik_bagla, "segment_distance"),
    "olcu_ipucu._distance_point_segment":
        lambda p, a, b: olcu_ipucu._distance_point_segment(p, {"a": a, "b": b}),
}


def _nokta_parca_durumu(rng):
    ox, oy = ofset(rng)
    s = rng.choice(BOYUTLAR)
    a = (ox + rng.uniform(-s, s), oy + rng.uniform(-s, s))
    tur = rng.random()
    if tur < 0.15:
        b = a                                                     # degenerate segment
    elif tur < 0.3:
        b = (a[0] + s * 1e-9, a[1] + rng.choice((0.0, s * 1e-9)))  # nearly a point
    else:
        b = (ox + rng.uniform(-s, s), oy + rng.uniform(-s, s))
    if rng.random() < 0.3:                                        # on the line through a, b
        t = rng.choice((0.0, 1.0, 0.5, -0.25, 1.25, rng.uniform(0, 1)))
        p = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
    else:
        p = (ox + rng.uniform(-2 * s, 2 * s), oy + rng.uniform(-2 * s, 2 * s))
    return p, a, b


@pytest.mark.parametrize("ad", sorted(_NOKTA_PARCA))
def test_nokta_parca_mesafesi_kahinle_ayni(ad):
    """|SCA - exact| <= 32u M + 4u d (see _nokta_parca_float_siniri); 400 seeds."""
    f = _NOKTA_PARCA[ad]
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        p, a, b = _nokta_parca_durumu(rng)
        kesin = kg.mesafe(kg.nokta_parca_kare(p, a, b))
        sca = f(p, a, b)
        sinir = _nokta_parca_float_siniri(p, a, b, float(kesin))
        assert sca >= 0 and abs(Fraction(sca) - kesin) <= Fraction(sinir), (ad, tohum, p, a, b, sca, float(kesin))
        # property: swapping the segment's ends changes nothing beyond the same bound
        assert abs(f(p, b, a) - sca) <= 2 * sinir, (ad, tohum)


def _bolge_mesafesi_kare(a, b, cokgen):
    """Exact squared distance from a segment to the closed polygon REGION (SCA's documented meaning)."""
    if kg.nokta_cokgen(a, cokgen) != kg.DISARIDA or kg.nokta_cokgen(b, cokgen) != kg.DISARIDA:
        return Fraction(0)
    return min(kg.parca_parca_kare(a, b, c, d) for c, d in kg.kenarlar(cokgen))


def test_segment_poligon_mesafesi_kahinle_ayni():
    """geometri.segment_poligon_mesafesi: distance from a segment to a polygon region.

    SCA treats contacts within eps = max(span 1e-12, 16 ulp(coordinates)) as
    contact, so: exact 0 => SCA 0; SCA 0 => exact <= 4 eps; otherwise
    |SCA - exact| <= 32u M + 4u d. 400 seeds.
    """
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        ox, oy = ofset(rng)
        s = rng.choice(BOYUTLAR)
        cokgen = yildiz(rng, rng.randint(3, 9), (ox, oy), 0.2 * s, s)
        a = (ox + rng.uniform(-3 * s, 3 * s), oy + rng.uniform(-3 * s, 3 * s))
        if rng.random() < 0.3:
            a = cokgen[0]                                        # starts on a vertex
        b = (ox + rng.uniform(-3 * s, 3 * s), oy + rng.uniform(-3 * s, 3 * s))
        if a == b:
            continue
        kesin = kg.mesafe(_bolge_mesafesi_kare(a, b, cokgen))
        sca = geometri.segment_poligon_mesafesi((a, b), cokgen)
        m = buyukluk(a, b, *cokgen)
        span = max(max(p[0] for p in cokgen) - min(p[0] for p in cokgen),
                   max(p[1] for p in cokgen) - min(p[1] for p in cokgen), math.dist(a, b))
        eps = max(span * 1e-12, math.ulp(max(1.0, m)) * 16)
        bilgi = (tohum, a, b, cokgen, sca, float(kesin))
        assert sca is not None, bilgi
        if kesin == 0:
            assert sca <= 32 * U * m, bilgi
        elif sca == 0:
            assert kesin <= Fraction(4 * eps), bilgi
        else:
            assert abs(Fraction(sca) - kesin) <= Fraction(32 * U * m + 4 * U * float(kesin)), bilgi


def test_segment_poligon_mesafesi_sonlu_olmayani_reddeder():
    """Non-finite coordinates are never measured (a NaN distance would compare False everywhere)."""
    kare = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for kotu in (math.nan, math.inf, -math.inf):
        assert geometri.segment_poligon_mesafesi(((kotu, 0), (2, 2)), kare) is None
        assert geometri.segment_poligon_mesafesi(((3, 0), (2, 2)), [(0, 0), (kotu, 0), (1, 1)]) is None


def test_basit_poligon_ozellikleri_kahinle_tutarli():
    """basit_poligon_ozellikleri: accepted => exactly simple; area within the shoelace bound.

    Area bound: SCA shifts by the box minimum (one rounding per coordinate,
    <= u |local|) and sums n cross products; forward error <= (n + 4) 2u
    Sigma |x_i y_{i+1}| + |x_{i+1} y_i| (local, exact) / 2; used with factor 2.
    Simple star polygons are accepted; a self-crossing ring (exact test) never is.
    Every feature size, also below one drawing unit (the crossing test compared
    an orientation with eps * max(1, length) until Codex X1/X2 was fixed).
    """
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        ox, oy = ofset(rng)
        s = rng.choice(BOYUTLAR)
        cokgen = yildiz(rng, rng.randint(3, 10), (ox, oy), 0.3 * s, s)
        if rng.random() < 0.3:                       # swap two vertices: usually self-crossing
            i, j = rng.sample(range(len(cokgen)), 2)
            cokgen[i], cokgen[j] = cokgen[j], cokgen[i]
        sonuc = geometri.basit_poligon_ozellikleri(cokgen)
        basit = kg.basit_mi(cokgen)
        bilgi = (tohum, cokgen)
        if sonuc is None:
            # rejection of a simple ring is allowed only for near-touching rings; star rings
            # with r0 = 0.3 r1 have clearance >> eps, so a plain star must be accepted
            assert not basit or len(set(cokgen)) < len(cokgen) or _yakin_temas(cokgen), bilgi
            continue
        assert basit, bilgi
        n = len(cokgen)
        x0, y0 = min(p[0] for p in cokgen), min(p[1] for p in cokgen)
        yerel = [(Fraction(p[0]) - Fraction(x0), Fraction(p[1]) - Fraction(y0)) for p in cokgen]
        toplam = sum(abs(yerel[i][0] * yerel[(i + 1) % n][1]) + abs(yerel[(i + 1) % n][0] * yerel[i][1])
                     for i in range(n)) / 2
        kesin = abs(kg.alan_isaretli(cokgen))
        assert abs(Fraction(sonuc["alan"]) - kesin) <= 2 * (n + 4) * 2 * Fraction(U) * toplam, bilgi


@pytest.mark.parametrize("o, L", [(1.0, 1e-8), (1e6, 1e-5)])
def test_basit_poligon_birimden_kucuk_kesisen_halka(o, L):
    """Smallest reproduction found (from seed 79 of the random test, then reduced by hand).
    Fixed (Codex X1/X2, proposal A): each orientation is compared with eps times the length of
    its own line, no implicit unit; ``test_basit_poligon_olcek_oteleme_donme_kahin`` covers the
    transformations around it.

    Ring (0,0) (2L,0) (2L,L) (L,L) (L,-L) (0,-L), shifted by (o, o): edge 0
    lies on y = 0 for x in [0, 2L], edge 3 on x = L for y in [-L, L]; they meet
    at (L, 0) (hand proof; the exact oracle agrees), so the ring is not simple.
    SCA accepted it: |orient| = 2 L^2 was below eps * max(1, |edge|) = eps for
    sub-unit edges, and neither end of one edge lies in the other's box, so the
    collinear fallback did not catch it either.
    """
    r = [(o, o), (o + 2 * L, o), (o + 2 * L, o + L), (o + L, o + L), (o + L, o - L), (o, o - L)]
    assert not kg.basit_mi(r)
    assert geometri.basit_poligon_ozellikleri(r) is None, r


def _yakin_temas(cokgen):
    """Non-adjacent edges closer than 1e-9 of the size: SCA may reject such a ring (its eps)."""
    e = kg.kenarlar(cokgen)
    boy = max(max(p[0] for p in cokgen) - min(p[0] for p in cokgen),
              max(p[1] for p in cokgen) - min(p[1] for p in cokgen))
    n = len(e)
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            if kg.parca_parca_kare(*e[i], *e[j]) <= Fraction(boy * 1e-9) ** 2:
                return True
    return False


def test_daire_kutusu_kahin_elipsiyle_ayni():
    """kolon._daire_kutusu: box of an affinely mapped circle from its four quadrant images.

    Oracle: half-extents r sqrt(a11^2 + a12^2), r sqrt(a21^2 + a22^2) of the
    exact map (Cauchy-Schwarz), centre = image of the centre. The quadrant
    points are computed in floats (as the engine receives them), each with
    error <= 3u M; halving, ``hypot`` and the final +- add <= 3u M more.
    Bound per box coordinate: 8u M + 4u h, M = largest |coordinate|. 400 seeds,
    with mirroring, shear, extreme anisotropy and offsets up to 1e8.
    """
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        s = rng.choice(BOYUTLAR)
        A = [[rng.uniform(-3, 3) * rng.choice((1, 1, 1e-4, 1e4)) for _ in range(2)] for _ in range(2)]
        if abs(A[0][0] * A[1][1] - A[0][1] * A[1][0]) < 1e-12:
            continue
        t = ofset(rng)
        c = (rng.uniform(-s, s), rng.uniform(-s, s))
        r = s * rng.uniform(0.01, 1)

        def f(x, y):
            return (A[0][0] * x + A[0][1] * y + t[0], A[1][0] * x + A[1][1] * y + t[1])

        dort = [f(c[0] + r, c[1]), f(c[0], c[1] + r), f(c[0] - r, c[1]), f(c[0], c[1] - r)]
        sca = kolon._daire_kutusu(dort)
        hx2, hy2 = kd.elips_kutusu_yaricap_kare(A, r)
        hx, hy = kg.mesafe(hx2), kg.mesafe(hy2)
        A_f = [[Fraction(v) for v in row] for row in A]
        cx = A_f[0][0] * Fraction(c[0]) + A_f[0][1] * Fraction(c[1]) + Fraction(t[0])
        cy = A_f[1][0] * Fraction(c[0]) + A_f[1][1] * Fraction(c[1]) + Fraction(t[1])
        kesin = (cx - hx, cy - hy, cx + hx, cy + hy)
        m = buyukluk(*dort)
        for v, k, h in zip(sca, kesin, (hx, hy, hx, hy)):
            assert abs(Fraction(v) - k) <= Fraction(8 * U * m + 4 * U * float(h)), (tohum, A, t, c, r, sca)


def _dikdortgen_lw(koseler):
    doc = ezdxf.new()
    return doc.modelspace().add_lwpolyline(koseler, close=True)


def test_dikdortgen_kenar_olculeri_kahinle_ayni():
    """geometri.dikdortgen_kenar_olculeri on rotated rectangles and skewed parallelograms.

    Rectangle w x h turned by an angle and moved: the corners carry the input
    rounding (<= 3u M each); each side is a ``dist`` of two corners (+2u),
    averaged: |SCA - exact| <= 8u M + 4u side. A parallelogram whose corner
    angle differs from 90 degrees by more than the documented 2e-4 relative
    (|cos| > 2e-4 (1 + 1e-6), exact) must be rejected. 400 seeds.
    """
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        ox, oy = ofset(rng)
        s = rng.choice(BOYUTLAR)
        w, h = s * rng.uniform(0.05, 1), s * rng.uniform(0.05, 1)
        a = rng.choice((0.0, 90.0, 45.0, rng.uniform(0, 360)))
        egim = rng.choice((0.0, 0.0, 0.0, 1e-3, 5e-3))           # shear of the second side, radians
        c, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        u = (c * w, si * w)
        v = (-si * h + egim * c * h, c * h + egim * si * h)
        p0 = (ox, oy)
        koseler = [p0, (p0[0] + u[0], p0[1] + u[1]), (p0[0] + u[0] + v[0], p0[1] + u[1] + v[1]),
                   (p0[0] + v[0], p0[1] + v[1])]
        sca = geometri.dikdortgen_kenar_olculeri(_dikdortgen_lw(koseler))
        bilgi = (tohum, koseler, sca)
        e = kg.kenarlar(koseler)
        d0 = kg.fark(e[0][1], e[0][0])
        d1 = kg.fark(e[1][1], e[1][0])
        cos2 = kg.nokta_carpim(d0, d1) ** 2 / (kg.nokta_carpim(d0, d0) * kg.nokta_carpim(d1, d1))
        if cos2 > Fraction(2e-4 * (1 + 1e-6)) ** 2:
            assert sca is None, bilgi
            continue
        if egim:
            continue                                 # inside SCA's documented drafting tolerance
        assert sca is not None, bilgi
        m = buyukluk(*koseler)
        kenar = sorted([kg.mesafe(kg.uzaklik_kare(*e[0])), kg.mesafe(kg.uzaklik_kare(*e[1]))])
        # exact sides of the float corners; opposite sides are equal up to input rounding
        kenar2 = sorted([kg.mesafe(kg.uzaklik_kare(*e[2])), kg.mesafe(kg.uzaklik_kare(*e[3]))])
        for v_sca, k1, k2 in zip(sca, kenar, kenar2):
            k = (k1 + k2) / 2
            assert abs(Fraction(v_sca) - k) <= Fraction(8 * U * m + 4 * U * float(k)), bilgi


# --- Segment/segment and segment/box predicates: exact on small integer coordinates ---
#
# With integer coordinates |x| <= 2**10 every difference and product below is
# exact in binary64 and every quotient is correctly rounded and monotone, so
# a float predicate written as orientation signs or Liang-Barsky parameter
# comparisons must give EXACTLY the oracle's answer, touching and collinear
# cases included. Small ranges make touching/collinear cases frequent.

INT_TOHUMLAR = range(0, 3000)


def _tam_nokta(rng, k):
    return (float(rng.randint(-k, k)), float(rng.randint(-k, k)))


def test_profil_segments_intersect_tam_sayida_kesin():
    """profil._segments_intersect(..., eps=0) == exact closed-segment intersection; 3000 seeds."""
    for tohum in INT_TOHUMLAR:
        rng = random.Random(tohum)
        k = rng.choice((2, 3, 6, 1024))
        a, b, c, d = (_tam_nokta(rng, k) for _ in range(4))
        assert profil._segments_intersect(a, b, c, d, 0.0) == kg.parcalar_kesisir(a, b, c, d), (tohum, a, b, c, d)


def _kutu(rng, k):
    x0, x1 = sorted((rng.randint(-k, k), rng.randint(-k, k)))
    y0, y1 = sorted((rng.randint(-k, k), rng.randint(-k, k)))
    return float(x0), float(y0), float(x1), float(y1)


_PARCA_KUTU = {
    "kirpma._parca_kutuya_degiyor": lambda a, b, kutu: kirpma._parca_kutuya_degiyor(a, b, kutu),
    "aks._segment_intersects_aabb": lambda a, b, kutu: aks._segment_intersects_aabb(a, b, kutu),
    "baglam.line_intersects_box": lambda a, b, kutu: baglam.line_intersects_box([a, b], kutu, 0.0),
}


@pytest.mark.parametrize("ad", sorted(_PARCA_KUTU))
def test_parca_kutu_tam_sayida_kesin(ad):
    """Segment meets closed box (Liang-Barsky) == exact answer, degenerate boxes/segments included."""
    f = _PARCA_KUTU[ad]
    for tohum in INT_TOHUMLAR:
        rng = random.Random(tohum)
        k = rng.choice((2, 3, 6, 1024))
        a, b = _tam_nokta(rng, k), _tam_nokta(rng, k)
        kutu = _kutu(rng, k)
        assert f(a, b, kutu) == kg.parca_kutu_degiyor(a, b, kutu), (ad, tohum, a, b, kutu)


def test_baglam_line_intersects_box_payli_kutu_kesin():
    """With a tolerance the box is widened by it on every side (exact integer tolerance)."""
    for tohum in INT_TOHUMLAR:
        rng = random.Random(tohum)
        a, b = _tam_nokta(rng, 6), _tam_nokta(rng, 6)
        kutu = _kutu(rng, 6)
        t = float(rng.randint(0, 2))
        genis = (kutu[0] - t, kutu[1] - t, kutu[2] + t, kutu[3] + t)
        assert baglam.line_intersects_box([a, b], kutu, t) == kg.parca_kutu_degiyor(a, b, genis), (tohum,)


# --- XCLIP boundary classification of a box ---------------------------------------------

def _kirpma_durumu(rng):
    ox, oy = ofset(rng)
    s = rng.choice(BOYUTLAR)
    tur = rng.random()
    if tur < 0.25:                                  # axis-aligned rectangle boundary: exact touching cases
        cokgen = [(ox, oy), (ox + s, oy), (ox + s, oy + s), (ox, oy + s)]
    else:
        cokgen = yildiz(rng, rng.randint(3, 9), (ox, oy), 0.3 * s, s)
    if rng.random() < 0.5:
        cokgen = cokgen[::-1]                       # clockwise boundary
    if tur < 0.25 and rng.random() < 0.5:           # a box sharing an edge or a corner
        x0 = rng.choice((ox - s / 2, ox, ox + s / 4, ox + s))
        y0 = rng.choice((oy - s / 2, oy, oy + s / 4, oy + s))
        kutu = (x0, y0, x0 + rng.choice((0.0, s / 4, s / 2)), y0 + rng.choice((0.0, s / 4, s / 2)))
    else:
        cx, cy = ox + rng.uniform(-1.5 * s, 1.5 * s), oy + rng.uniform(-1.5 * s, 1.5 * s)
        g, y = s * rng.choice((0.0, 1e-9, 0.01, 0.2, 3.0)), s * rng.choice((0.0, 1e-9, 0.01, 0.2))
        kutu = (cx - g, cy - y, cx + g, cy + y)
    return cokgen, kutu


def test_kutu_durumu_kahinle_tutarli():
    """kirpma.kutu_durumu against the exact box/polygon class (inside / outside / partial).

    Exact facts SCA must never contradict:
      * oracle KISMEN (the boundary touches or crosses the closed box) => SCA KISMEN;
      * SCA ICERIDE => oracle ICERIDE, SCA DISARIDA => oracle DISARIDA.
    SCA widens the box by pay = 1e-9 M (M = largest |coordinate|) towards
    "uncertain"; a boundary at Euclidean clearance > 2 pay is beyond that
    widening (Chebyshev distance >= Euclidean / sqrt 2) plus float noise, so
    there the class must be the exact one. 400 seeds.
    """
    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        cokgen, kutu = _kirpma_durumu(rng)
        sinif, aciklik2 = kg.kutu_cokgen(kutu, cokgen)
        sca = kirpma.kutu_durumu(kutu, cokgen)
        bilgi = (tohum, kutu, cokgen, sca, sinif, float(aciklik2))
        if sinif == kg.KISMEN:
            assert sca == kirpma.KISMEN, bilgi
        if sca in (kirpma.ICERIDE, kirpma.DISARIDA):
            assert sca == sinif, bilgi
        pay = 1e-9 * max(1.0, buyukluk(*cokgen, kutu[:2], kutu[2:]))
        if sinif != kg.KISMEN and aciklik2 > Fraction(2 * pay) ** 2:
            assert sca == sinif, bilgi


def test_kutu_durumu_sonlu_olmayan_kutuyu_cozmez():
    kare = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for kotu in (math.nan, math.inf, -math.inf):
        assert kirpma.kutu_durumu((kotu, 0, 1, 1), kare) == kirpma.COZULEMEDI
        assert kirpma.kutu_durumu((0, 0, kotu, 1), kare) == kirpma.COZULEMEDI


def test_cizgi_acisi_paralellik_kahinle_tutarli():
    """kiris.cizgi_acisi(p, q) = direction of q - p in degrees mod 180. For two segments, the
    circular difference Delta of their angles must satisfy sin^2(Delta) = exact
    cross^2 / (|u|^2 |v|^2) (oracle aci_sinus_kare: sin^2 is the parallelism measure, sign and
    sense free). Error of Delta in radians: the difference vectors carry <= u M per coordinate
    (angle error <= 2u M / |d| each), atan2/degrees/mod/radians add <= 8u pi; sin^2 moves by
    <= 2 e + e^2. Also: result in [0, 180] (see below), and reversing a segment does not change it
    beyond that bound. Seeds 0..399."""
    from pafta import kiris

    for tohum in TOHUMLAR:
        rng = random.Random(tohum)
        ox, oy = ofset(rng)
        s = rng.choice(BOYUTLAR)
        a = (ox + rng.uniform(-s, s), oy + rng.uniform(-s, s))
        t1 = rng.choice((0.0, 90.0, 179.9999, 180.0, 0.25, rng.uniform(0, 360)))
        t2 = t1 + rng.choice((0.0, 180.0, 0.25, -0.25, 1e-7, rng.uniform(-180, 180)))
        u = (s * math.cos(math.radians(t1)), s * math.sin(math.radians(t1)))
        v = (s * math.cos(math.radians(t2)), s * math.sin(math.radians(t2)))
        b, c = (a[0] + u[0], a[1] + u[1]), (a[0] + v[0], a[1] + v[1])
        aci1, aci2 = kiris.cizgi_acisi(a, b), kiris.cizgi_acisi(a, c)
        # [0, 180], not [0, 180): x % 180 of a direction a hair below 0 degrees rounds to 180.0
        # (seed 357: dy = -tiny). Both callers treat 0 and 180 alike, so this is harmless.
        assert 0 <= aci1 <= 180 and 0 <= aci2 <= 180, (tohum, aci1, aci2)
        du, dv = kg.fark(kg.nokta(b), kg.nokta(a)), kg.fark(kg.nokta(c), kg.nokta(a))
        if not (kg.nokta_carpim(du, du) and kg.nokta_carpim(dv, dv)):
            continue
        m = buyukluk(a, b, c)
        e = 2 * U * m / math.hypot(*map(float, du)) + 2 * U * m / math.hypot(*map(float, dv)) + 8 * U * math.pi
        sin2 = math.sin(math.radians(aci1 - aci2)) ** 2
        kesin = kg.aci_sinus_kare(du, dv)
        assert abs(Fraction(sin2) - kesin) <= Fraction(2 * e + e * e + 4 * U), (tohum, t1, t2, aci1, aci2)
        ters = kiris.cizgi_acisi(b, a)
        fark = min(abs(ters - aci1), 180 - abs(ters - aci1))
        assert math.radians(fark) <= 2 * e, (tohum, aci1, ters)


def _x12_halkalar(L, g):
    """Rings of the X1/X2 study (pinned): crossing ones and simple ones with a known clearance."""
    return {
        "codex_halka": ([(0, 0), (2 * L, 0), (2 * L, L), (L, L), (L, -L), (0, -L)], False),
        "papyon": ([(0, 0), (L, L), (L, 0), (0, L)], False),
        "dikdortgen": ([(0, 0), (L, 0), (L, L / 3), (0, L / 3)], True),
        "L_kesit": ([(0, 0), (L, 0), (L, L / 4), (L / 4, L / 4), (L / 4, L), (0, L)], True),
        "centik": ([(0, 0), (L, 0), (L, L), (0.5 * L, L), (0.5 * L, g * L), (0.45 * L, L), (0, L)], True),
        "centik_gecen": ([(0, 0), (L, 0), (L, L), (0.5 * L, L), (0.5 * L, -g * L), (0.45 * L, L), (0, L)], False),
        "uzun_kisa": ([(0, 0), (1000 * L, 0), (1000 * L, L), (2 * L, L), (2 * L, -g * L), (L, -g * L), (L, L),
                       (0, L)], False),
    }


def _x12_eps(pts):
    span = max(max(p[0] for p in pts) - min(p[0] for p in pts), max(p[1] for p in pts) - min(p[1] for p in pts))
    return max(span * 1e-12, math.ulp(max(1.0, *(abs(v) for p in pts for v in p))) * 16)


@pytest.mark.parametrize("L", [1e-9, 1e-5, 1e-3, 0.1, 1.0, 12.0, 1e3, 1e5])
@pytest.mark.parametrize("o", [0.0, 1.0, 1e6, 1e8])
def test_basit_poligon_olcek_oteleme_donme_kahin(L, o):
    """Codex X1/X2: the answer must not depend on the drawing unit. Each ring is scaled
    (0.01-1000), rotated (0, 17, 45, 123.4 degrees), shifted by o and reversed; the exact
    oracle (Fraction arithmetic on the very floats passed in) decides. A crossing ring is
    always rejected; a simple ring whose non-adjacent edges are farther apart than 4 eps (eps
    as the function computes it) and whose edges are longer than 4 eps is always accepted.
    Before the fix 488 crossings were accepted and 842 clear rings rejected over the full
    study grid (25 200 rings, report 02 of the 2026-12-13 development)."""
    for s in (0.01, 1.0, 1000.0):
        for aci in (0.0, 17.0, 45.0, 123.4):
            c, sn = math.cos(math.radians(aci)), math.sin(math.radians(aci))
            for g in (1e-1, 1e-4):
                for ad, (halka, basit_beklenen) in _x12_halkalar(L, g).items():
                    for ters in (False, True):
                        r = [(o + s * (c * x - sn * y), o + s * (sn * x + c * y)) for x, y in halka]
                        r = r[::-1] if ters else r
                        bilgi = (ad, L, o, s, aci, g, ters)
                        if len(set(r)) < len(r):
                            continue                          # rounding merged two vertices
                        if not kg.basit_mi(r):
                            assert geometri.basit_poligon_ozellikleri(r) is None, bilgi
                            continue
                        e = _x12_eps(r)
                        kenar = kg.kenarlar(r)
                        n = len(kenar)
                        yakin = any(kg.parca_parca_kare(*kenar[i], *kenar[j]) <= Fraction(4 * e) ** 2
                                    for i in range(n) for j in range(i + 2, n) if not (i == 0 and j == n - 1))
                        kisa = any((Fraction(b[0]) - Fraction(a[0])) ** 2 + (Fraction(b[1]) - Fraction(a[1])) ** 2
                                   <= Fraction(4 * e) ** 2 for a, b in kenar)
                        if not (yakin or kisa):
                            assert geometri.basit_poligon_ozellikleri(r) is not None, bilgi
