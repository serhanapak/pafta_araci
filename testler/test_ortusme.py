"""Plan overlap measurement (pafta/ortusme.py) against independent computations.

Three kinds of reference are used, none of which shares code with the module:

* exact rational areas (``testler/kahin/alan.py``: ear clipping and half-plane clipping
  on ``Fraction``; the module cuts the plane into vertical slabs),
* dense grids with a Lipschitz bound (the distance to a boundary changes by at most the
  distance moved, so the largest value on a grid brackets the largest value anywhere),
* closed-form values of hand-built cases.

The metamorphic tests then move, turn, mirror, rescale and re-order the same drawing and
require the same measurements and the same decision.
"""
import math
import random
import types

import numpy as np
import pytest

from pafta import ortusme as o
from testler.kahin import alan as kahin_alan
from testler.kahin.uretec import yildiz

T = 1.0


# --- shapes ----------------------------------------------------------------------------------

def kare(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def don(noktalar, derece, merkez=(0.0, 0.0)):
    c, s = math.cos(math.radians(derece)), math.sin(math.radians(derece))
    return [(merkez[0] + c * (x - merkez[0]) - s * (y - merkez[1]),
             merkez[1] + s * (x - merkez[0]) + c * (y - merkez[1])) for x, y in noktalar]


def otele(noktalar, dx, dy):
    return [(x + dx, y + dy) for x, y in noktalar]


def olcekle(noktalar, k):
    return [(x * k, y * k) for x, y in noktalar]


def kuant(noktalar, q=64):
    """Coordinates on a binary grid: exact in floats, cheap as fractions."""
    return [(round(x * q) / q, round(y * q) / q) for x, y in noktalar]


L_KESIT = [(0, 0), (100, 0), (100, 30), (30, 30), (30, 100), (0, 100)]          # equal legs
L_YAMUK = [(0, 0), (120, 0), (120, 25), (40, 25), (40, 70), (0, 70)]            # no mirror symmetry
U_KESIT = [(0, 0), (100, 0), (100, 80), (70, 80), (70, 30), (30, 30), (30, 80), (0, 80)]
T_KESIT = [(0, 0), (90, 0), (90, 25), (60, 25), (60, 90), (30, 90), (30, 25), (0, 25)]


def B(noktalar):
    bolge = o.poligon_bolgesi(noktalar)
    assert bolge is not None
    return bolge


def olc(a, b, t=T):
    return o.ortusme_olc(a, b, t)


def karar(a, b, t=T):
    olcum = o.ortusme_olc(a, b, t)
    return None if olcum is None else o.sinifla(olcum, t)


def disbukey_rastgele(rng, merkez, r0, r1, n):
    """Convex polygon: points on a circle of varying radius kept only if the ring stays convex."""
    while True:
        acilar = sorted(rng.uniform(0, 2 * math.pi) for _ in range(n))
        r = rng.uniform(r0, r1)
        halka = [(merkez[0] + r * math.cos(a), merkez[1] + r * rng.uniform(0.6, 1.0) * math.sin(a)) for a in acilar]
        if o._disbukey(halka) and abs(o._isaretli_alan(halka)) > r0 * r0 * 0.2:
            return halka


# --- brute force (numpy; shares nothing with the module) -------------------------------------

class Kaba:
    """A region for the grid references: a ring or a circle."""

    def __init__(self, halka=None, daire=None):
        self.halka, self.daire = halka, daire
        if daire:
            cx, cy, r = daire
            self.kutu = (cx - r, cy - r, cx + r, cy + r)
        else:
            xs, ys = [p[0] for p in halka], [p[1] for p in halka]
            self.kutu = (min(xs), min(ys), max(xs), max(ys))

    def sinir(self, P):
        if self.daire:
            cx, cy, r = self.daire
            return np.abs(np.hypot(P[:, 0] - cx, P[:, 1] - cy) - r)
        d = np.full(len(P), np.inf)
        h = self.halka
        for (ax, ay), (bx, by) in zip(h, h[1:] + h[:1]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((P[:, 0] - ax) * dx + (P[:, 1] - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
            d = np.minimum(d, np.hypot(P[:, 0] - (ax + t * dx), P[:, 1] - (ay + t * dy)))
        return d

    def icinde(self, P):
        if self.daire:
            cx, cy, r = self.daire
            return np.hypot(P[:, 0] - cx, P[:, 1] - cy) < r
        w = np.zeros(len(P), dtype=int)                  # winding number, not a crossing count
        h = self.halka
        for (ax, ay), (bx, by) in zip(h, h[1:] + h[:1]):
            sol = (bx - ax) * (P[:, 1] - ay) - (by - ay) * (P[:, 0] - ax)
            w += ((ay <= P[:, 1]) & (by > P[:, 1]) & (sol > 0)).astype(int)
            w -= ((ay > P[:, 1]) & (by <= P[:, 1]) & (sol < 0)).astype(int)
        return w != 0

    def uzaklik(self, P):
        """Distance to the filled region."""
        return np.where(self.icinde(P), 0.0, self.sinir(P))


def _izgara(kutu, n):
    xs = np.linspace(kutu[0], kutu[2], n)
    ys = np.linspace(kutu[1], kutu[3], n)
    X, Y = np.meshgrid(xs, ys)
    delta = math.hypot(xs[1] - xs[0], ys[1] - ys[0]) / 2.0     # no point is farther from the grid
    return np.column_stack([X.ravel(), Y.ravel()]), delta


def kaba_derinlik(ka: Kaba, kb: Kaba, n=240):
    """(a diameter that certainly fits, a diameter nothing can exceed) for the common region."""
    kutu = (max(ka.kutu[0], kb.kutu[0]), max(ka.kutu[1], kb.kutu[1]),
            min(ka.kutu[2], kb.kutu[2]), min(ka.kutu[3], kb.kutu[3]))
    P, delta = _izgara(kutu, n)
    ic = ka.icinde(P) & kb.icinde(P)
    acik = np.where(ic, np.minimum(ka.sinir(P), kb.sinir(P)), 0.0)
    en = int(np.argmax(acik))
    alt, p = float(acik[en]), P[en].copy()

    def f(q):
        Q = np.array([q])
        return float(min(ka.sinir(Q)[0], kb.sinir(Q)[0])) if (ka.icinde(Q)[0] and kb.icinde(Q)[0]) else 0.0

    adim = delta
    while adim > 1e-10 and alt > 0.0:                    # compass search from the best grid point
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            q = (p[0] + dx * adim, p[1] + dy * adim)
            deger = f(q)
            if deger > alt:
                alt, p = deger, np.array(q)
                break
        else:
            adim /= 2.0
    return 2.0 * alt, 2.0 * (float(acik.max()) + delta)


def kaba_tasma(ka: Kaba, kb: Kaba, n=240):
    """(a distance some point of A certainly has from B, a distance no point of A exceeds)."""
    pay = 0.02 * max(ka.kutu[2] - ka.kutu[0], ka.kutu[3] - ka.kutu[1])
    P, delta = _izgara((ka.kutu[0] - pay, ka.kutu[1] - pay, ka.kutu[2] + pay, ka.kutu[3] + pay), n)
    f = kb.uzaklik(P)
    ic = ka.icinde(P)
    yakin = ic | (ka.sinir(P) <= delta)
    alt = float(f[ic].max()) if ic.any() else 0.0
    if ka.halka:
        alt = max(alt, float(kb.uzaklik(np.array(ka.halka)).max()))
    return alt, float(f[yakin].max()) + delta


def _kaba(bolge):
    return Kaba(daire=bolge.daire) if bolge.tur == "DAIRE" else Kaba(halka=list(bolge.noktalar))


# --- the references check themselves ---------------------------------------------------------

def test_kahin_alani_bilinen_degerleri_verir():
    assert kahin_alan.kesisim_alani(kare(0, 0, 40, 40), kare(5, 0, 40, 40)) == 1400
    assert kahin_alan.kesisim_alani(kare(0, 0, 40, 40), kare(40, 0, 40, 40)) == 0
    assert kahin_alan.kesisim_alani(L_KESIT, L_KESIT) == 5100
    assert kahin_alan.kesisim_alani(L_KESIT, kare(20, 20, 40, 40)) == 700
    assert kahin_alan.kesisim_alani(U_KESIT, kare(20, 10, 60, 60)) == 2000
    # triangle in a square, clockwise input
    assert kahin_alan.kesisim_alani([(0, 0), (0, 10), (10, 0)], kare(0, 0, 4, 4)) == 16


def test_kahin_ucgenlemesi_alani_korur():
    rng = random.Random(11)
    for _ in range(60):
        halka = kuant(yildiz(rng, rng.randint(3, 11), r0=2.0, r1=20.0))
        assert sum(abs(kahin_alan.alan_isaretli(u)) for u in kahin_alan.ucgenle(halka)) == abs(kahin_alan.alan_isaretli(halka))


def test_kaba_referans_bilinen_degerleri_sarar():
    alt, ust = kaba_derinlik(Kaba(kare(0, 0, 40, 40)), Kaba(kare(5, 0, 40, 40)))
    assert alt <= 35.0 <= ust and ust - alt < 0.5
    alt, ust = kaba_tasma(Kaba(kare(0, 0, 40, 40)), Kaba(kare(5, 0, 40, 40)))
    assert alt <= 5.0 <= ust and ust - alt < 0.5
    alt, ust = kaba_derinlik(Kaba(daire=(0, 0, 25)), Kaba(L_KESIT))
    assert alt <= 50.0 / (1.0 + math.sqrt(2.0)) <= ust


# --- area ------------------------------------------------------------------------------------

@pytest.mark.parametrize("tohum", range(6))
def test_alan_kesin_kahinle_ayni(tohum):
    rng = random.Random(1000 + tohum)
    for _ in range(40):
        na, nb = rng.randint(3, 9), rng.randint(3, 9)
        a = kuant(yildiz(rng, na, merkez=(0.0, 0.0), r0=10.0, r1=60.0))
        b = kuant(yildiz(rng, nb, merkez=(rng.uniform(-50, 50), rng.uniform(-50, 50)), r0=10.0, r1=60.0))
        kesin = float(kahin_alan.kesisim_alani(a, b))
        olcum = olc(B(a), B(b))
        bulunan = 0.0 if olcum is None else olcum["alan"]
        assert bulunan == pytest.approx(kesin, rel=1e-9, abs=1e-7), (tohum, a, b)


def test_alan_kenar_paylasan_ve_ic_ice_durumlar():
    durumlar = [
        (kare(0, 0, 40, 40), kare(0, 0, 40, 40), 1600),            # the same ring
        (kare(0, 0, 40, 40), kare(10, 0, 20, 40), 800),            # shared edges
        (kare(0, 0, 40, 40), kare(10, 10, 20, 20), 400),           # inside
        (kare(0, 0, 40, 40), kare(40, 0, 40, 40), 0),              # edge contact
        (kare(0, 0, 40, 40), kare(40, 40, 40, 40), 0),             # corner contact
        (L_KESIT, U_KESIT, 4500),
        (T_KESIT, U_KESIT, None),
        (list(reversed(L_KESIT)), U_KESIT, 4500),                  # clockwise
    ]
    for a, b, beklenen in durumlar:
        kesin = kahin_alan.kesisim_alani(a, b)
        if beklenen is not None:
            assert kesin == beklenen
        olcum = olc(B(a), B(b))
        assert (0.0 if olcum is None else olcum["alan"]) == pytest.approx(float(kesin), rel=1e-12, abs=1e-9)


def test_daire_daire_alani_poligonla_sarilir():
    rng = random.Random(5)
    for _ in range(8):
        ra, rb = rng.uniform(10, 40), rng.uniform(10, 40)
        d = rng.uniform(abs(ra - rb) * 0.5, (ra + rb) * 0.95)
        aci = rng.uniform(0, 2 * math.pi)
        a, b = o.daire_bolgesi(3.0, -2.0, ra), o.daire_bolgesi(3.0 + d * math.cos(aci), -2.0 + d * math.sin(aci), rb)
        olcum = olc(a, b)
        n = 180

        def cokgen(daire, k):
            return [(daire[0] + daire[2] * k * math.cos(2 * math.pi * i / n),
                     daire[1] + daire[2] * k * math.sin(2 * math.pi * i / n)) for i in range(n)]

        dis = 1.0 / math.cos(math.pi / n)                           # circumscribed polygon
        ic_alan = olc(B(cokgen(a.daire, 1.0)), B(cokgen(b.daire, 1.0)))
        dis_alan = olc(B(cokgen(a.daire, dis)), B(cokgen(b.daire, dis)))
        ic_alan = ic_alan["alan"] if ic_alan else 0.0
        assert ic_alan - 1e-9 <= (olcum["alan"] if olcum else 0.0) <= dis_alan["alan"] + 1e-9
        assert dis_alan["alan"] - ic_alan < 0.02 * math.pi * min(ra, rb) ** 2


def test_daire_poligon_alani_kapali_bicimler():
    D = o.daire_bolgesi(0.0, 0.0, 25.0)
    tam = math.pi * 625.0
    assert olc(D, B(kare(-100, -100, 200, 200)))["alan"] == pytest.approx(tam, rel=1e-13)       # disc inside
    assert olc(D, B(kare(-5, -5, 10, 10)))["alan"] == pytest.approx(100.0, rel=1e-13)            # square inside
    assert olc(D, B(kare(0, -100, 100, 200)))["alan"] == pytest.approx(tam / 2.0, rel=1e-13)     # half
    assert olc(D, B(L_KESIT))["alan"] == pytest.approx(tam / 4.0, rel=1e-13)                     # quarter
    assert olc(D, B(kare(25, -10, 20, 20))) is None                                              # tangent
    # A chord at distance h cuts off the segment r^2 acos(h/r) - h sqrt(r^2 - h^2).
    h = 10.0
    assert olc(D, B(kare(h, -100, 100, 200)))["alan"] == pytest.approx(
        625.0 * math.acos(h / 25.0) - h * math.sqrt(625.0 - h * h), rel=1e-13)


def test_daire_poligon_alani_poligonla_sarilir():
    rng = random.Random(6)
    n = 180
    for _ in range(8):
        r = rng.uniform(15, 40)
        halka = yildiz(rng, rng.randint(3, 8), merkez=(rng.uniform(-30, 30), rng.uniform(-30, 30)), r0=10.0, r1=60.0)
        olcum = olc(o.daire_bolgesi(0.0, 0.0, r), B(halka))
        dis = 1.0 / math.cos(math.pi / n)
        ic = olc(B([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]), B(halka))
        cevre = olc(B([(r * dis * math.cos(2 * math.pi * i / n), r * dis * math.sin(2 * math.pi * i / n)) for i in range(n)]), B(halka))
        alan = olcum["alan"] if olcum else 0.0
        assert (ic["alan"] if ic else 0.0) - 1e-9 <= alan <= (cevre["alan"] if cevre else 0.0) + 1e-9


# --- depth -----------------------------------------------------------------------------------

def test_derinlik_kapali_bicimler():
    assert olc(B(kare(0, 0, 40, 40)), B(kare(5, 0, 40, 40)))["derinlik"] == pytest.approx(35.0, rel=1e-12)
    assert olc(B(kare(0, 0, 40, 40)), B(kare(0, 0, 40, 40)))["derinlik"] == pytest.approx(40.0, rel=1e-12)
    assert olc(B(kare(0, 0, 60, 20)), B(kare(20, -20, 20, 60)))["derinlik"] == pytest.approx(20.0, rel=1e-12)
    # L and a square over its inner corner: the disc touches two outer edges and the corner.
    olcum = olc(B(L_KESIT), B(kare(20, 20, 40, 40)))
    assert olcum["derinlik_kesin"] and olcum["derinlik"] == pytest.approx(40.0 - 20.0 * math.sqrt(2.0), rel=1e-12)
    # A quarter disc of radius R holds a disc of radius R / (1 + sqrt 2).
    olcum = olc(o.daire_bolgesi(0, 0, 25), B(kare(0, 0, 100, 100)))
    assert olcum["derinlik_kesin"] and olcum["derinlik"] == pytest.approx(50.0 / (1.0 + math.sqrt(2.0)), rel=1e-12)
    # Two discs: the lens is as deep as the rims overlap.
    olcum = olc(o.daire_bolgesi(0, 0, 25), o.daire_bolgesi(40, 0, 25))
    assert olcum["derinlik"] == pytest.approx(10.0, rel=1e-12)
    # Triangle with sides 30, 40, 50: inradius 10.
    assert olc(B([(0, 0), (40, 0), (0, 30)]), B(kare(-10, -10, 100, 100)))["derinlik"] == pytest.approx(20.0, rel=1e-12)


@pytest.mark.parametrize("tohum", range(4))
def test_derinlik_izgara_referansinin_arasinda(tohum):
    rng = random.Random(2000 + tohum)
    kesin = 0
    for _ in range(14):
        tur = rng.choice(["yildiz", "disbukey", "L", "U", "daire"])
        if tur == "yildiz":
            a = yildiz(rng, rng.randint(4, 8), r0=20.0, r1=60.0)
        elif tur == "disbukey":
            a = disbukey_rastgele(rng, (0.0, 0.0), 20.0, 60.0, rng.randint(3, 7))
        elif tur == "L":
            a = don(L_KESIT, rng.uniform(0, 360), (50, 50))
        elif tur == "U":
            a = don(U_KESIT, rng.uniform(0, 360), (50, 40))
        else:
            a = None
        A = o.daire_bolgesi(rng.uniform(0, 30), rng.uniform(0, 30), rng.uniform(20, 45)) if a is None else B(a)
        b = (disbukey_rastgele(rng, (rng.uniform(-20, 60), rng.uniform(-20, 60)), 20.0, 60.0, rng.randint(3, 7))
             if rng.random() < 0.5 else yildiz(rng, rng.randint(4, 7), merkez=(rng.uniform(-20, 60), rng.uniform(-20, 60)), r0=20.0, r1=55.0))
        Bb = B(b)
        olcum = olc(A, Bb)
        if olcum is None:
            continue
        alt, ust = kaba_derinlik(_kaba(A), _kaba(Bb))
        # Whatever the module reports really fits; what it calls exact is the largest.
        assert olcum["derinlik"] <= ust + 1e-9, (tohum, tur)
        assert olcum["derinlik_ust"] >= alt - 1e-7, (tohum, tur)
        if olcum["derinlik_kesin"]:
            kesin += 1
            assert olcum["derinlik"] >= alt - 1e-7, (tohum, tur, olcum["derinlik"], alt)
            assert olcum["derinlik_ust"] == olcum["derinlik"]
        # The reported centre is a real disc: inside both, clear of both boundaries.
        if olcum["derinlik_merkezi"] is not None:
            P = np.array([olcum["derinlik_merkezi"]])
            ka, kb = _kaba(A), _kaba(Bb)
            assert ka.icinde(P)[0] and kb.icinde(P)[0]
            assert min(ka.sinir(P)[0], kb.sinir(P)[0]) == pytest.approx(olcum["derinlik"] / 2.0, rel=1e-9, abs=1e-9)
    assert kesin >= 3


def test_derinlik_arama_yolu_kesin_degeri_asmaz_ve_ust_sinir_tutar(monkeypatch):
    rng = random.Random(77)
    ciftler = []
    for _ in range(40):
        a = disbukey_rastgele(rng, (0.0, 0.0), 20.0, 60.0, rng.randint(3, 7))
        b = (don(L_YAMUK, rng.uniform(0, 360), (60, 35)) if rng.random() < 0.4
             else disbukey_rastgele(rng, (rng.uniform(-30, 30), rng.uniform(-30, 30)), 20.0, 60.0, rng.randint(3, 7)))
        ciftler.append((B(a), B(otele(b, rng.uniform(-20, 20), rng.uniform(-20, 20)))))
    kesinler = [olc(a, b) for a, b in ciftler]
    monkeypatch.setattr(o, "_KESIN_OZELLIK_SINIRI", 0)          # force the search everywhere
    yakin = 0
    for (a, b), kesin in zip(ciftler, kesinler):
        arama = olc(a, b)
        if kesin is None:
            assert arama is None
            continue
        assert kesin["derinlik_kesin"] and not arama["derinlik_kesin"]
        assert arama["derinlik"] <= kesin["derinlik"] * (1 + 1e-9) + 1e-12       # a disc that fits
        assert arama["derinlik_ust"] >= kesin["derinlik"] * (1 - 1e-9)           # a bound that holds
        assert arama["tasma_a"] <= kesin["tasma_a"] + 1e-9 and arama["tasma_b"] <= kesin["tasma_b"] + 1e-9
        for ust, deger in ((arama["tasma_a_ust"], kesin["tasma_a"]), (arama["tasma_b_ust"], kesin["tasma_b"])):
            assert ust is None or ust >= deger - 1e-9
        yakin += arama["derinlik"] >= 0.999 * kesin["derinlik"]
    assert yakin >= 0.9 * sum(k is not None for k in kesinler)                    # the search is not idle


# --- how far one outline reaches outside the other -------------------------------------------

def test_tasma_kapali_bicimler():
    olcum = olc(B(kare(0, 0, 40, 40)), B(kare(5, 0, 40, 40)))
    assert olcum["tasma_a"] == pytest.approx(5.0) and olcum["tasma_b"] == pytest.approx(5.0)
    olcum = olc(B(kare(10, 10, 20, 20)), B(kare(0, 0, 40, 40)))
    assert olcum["tasma_a"] == 0.0 and olcum["tasma_b"] == pytest.approx(10.0 * math.sqrt(2.0))
    # A square over the notch of a U: the farthest point from the U is in the middle of
    # the notch, 20 from both arms; no corner of the square is that far.
    olcum = olc(B(kare(20, 10, 60, 60)), B(U_KESIT))
    assert olcum["tasma_kesin"] and olcum["tasma_a"] == pytest.approx(20.0, rel=1e-12)
    # Disc and square, same centre: the rim passes the edges by r - a/2, the corners
    # pass the rim by a/sqrt 2 - r.
    olcum = olc(o.daire_bolgesi(0, 0, 25), B(kare(-20, -20, 40, 40)))
    assert olcum["tasma_a"] == pytest.approx(5.0) and olcum["tasma_b"] == pytest.approx(20.0 * math.sqrt(2.0) - 25.0)
    olcum = olc(o.daire_bolgesi(0, 0, 25), o.daire_bolgesi(10, 0, 30))
    assert olcum["tasma_a"] == pytest.approx(5.0) and olcum["tasma_b"] == pytest.approx(15.0)


@pytest.mark.parametrize("tohum", range(4))
def test_tasma_izgara_referansinin_arasinda(tohum):
    rng = random.Random(3000 + tohum)
    kesin_icbukey = 0
    for _ in range(14):
        a = (yildiz(rng, rng.randint(4, 8), r0=20.0, r1=60.0) if rng.random() < 0.5
             else disbukey_rastgele(rng, (0.0, 0.0), 20.0, 60.0, rng.randint(3, 7)))
        secim = rng.choice(["L", "U", "T", "yildiz", "disbukey", "daire"])
        m = (rng.uniform(-30, 30), rng.uniform(-30, 30))
        if secim == "daire":
            Bb = o.daire_bolgesi(m[0], m[1], rng.uniform(20, 50))
        else:
            b = {"L": L_KESIT, "U": U_KESIT, "T": T_KESIT}.get(secim)
            b = (otele(don(b, rng.uniform(0, 360), (50, 45)), m[0] - 50, m[1] - 45) if b
                 else yildiz(rng, rng.randint(4, 8), merkez=m, r0=20.0, r1=60.0) if secim == "yildiz"
                 else disbukey_rastgele(rng, m, 20.0, 60.0, rng.randint(3, 7)))
            Bb = B(b)
        A = B(a)
        olcum = olc(A, Bb)
        if olcum is None:
            continue
        for ad, x, y in (("tasma_a", A, Bb), ("tasma_b", Bb, A)):
            alt, ust = kaba_tasma(_kaba(x), _kaba(y))
            assert olcum[ad] <= ust + 1e-9, (tohum, secim, ad)
            if olcum[ad + "_ust"] is not None:
                assert olcum[ad + "_ust"] >= alt - 1e-7, (tohum, secim, ad)
        if olcum["tasma_kesin"]:
            for ad, x, y in (("tasma_a", A, Bb), ("tasma_b", Bb, A)):
                alt, _ust = kaba_tasma(_kaba(x), _kaba(y))
                assert olcum[ad] >= alt - 1e-7, (tohum, secim, ad, olcum[ad], alt)
            kesin_icbukey += secim in ("L", "U", "T", "yildiz")
    assert kesin_icbukey >= 2


def test_ayni_koseli_halkalarda_yerinde_fark_tasmayi_sinirlar():
    rng = random.Random(9)
    for _ in range(30):
        a = yildiz(rng, rng.randint(4, 9), r0=20.0, r1=60.0)
        b = [(x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6)) for x, y in a]
        b = b[3 % len(b):] + b[:3 % len(b)]
        kesit = o.kesit_karsilastir(B(a), B(b))
        olcum = olc(B(a), B(b))
        assert kesit["yerinde_fark"] <= 0.6 * math.sqrt(2.0) + 1e-12
        alt_a, _ = kaba_tasma(Kaba(a), Kaba(b), n=160)
        alt_b, _ = kaba_tasma(Kaba(b), Kaba(a), n=160)
        assert max(alt_a, alt_b) <= kesit["yerinde_fark"] + 1e-9
        assert olcum["tasma_a"] <= kesit["yerinde_fark"] + 1e-9 and olcum["tasma_b"] <= kesit["yerinde_fark"] + 1e-9


# --- the same section elsewhere --------------------------------------------------------------

def test_kesit_karsilastir_donme_ve_ayna():
    R = kare(0, 0, 60, 25)
    k = o.kesit_karsilastir(B(R), B(otele(don(R, 30, (30, 12.5)), 7, -3)), T)
    assert k["sekil_farki"] == pytest.approx(0.0, abs=1e-9) and k["aynali"] is False
    assert abs(k["donme"]) == pytest.approx(30.0, abs=1e-9)
    assert k["kayma"] == pytest.approx(math.hypot(7, 3), rel=1e-12)
    # Moved without turning: a symmetric section must read 0 degrees, not 90 or 180.
    for sekil in (kare(0, 0, 40, 40), R, L_KESIT, [(40 * math.cos(i * math.pi / 3), 40 * math.sin(i * math.pi / 3)) for i in range(6)]):
        k = o.kesit_karsilastir(B(sekil), B(otele(sekil, 3, 4)), T)
        assert k["sekil_farki"] == pytest.approx(0.0, abs=1e-9)
        assert k["donme"] == pytest.approx(0.0, abs=1e-9) and k["aynali"] is False
        assert k["kayma"] == pytest.approx(5.0, rel=1e-12) and k["yerinde_fark"] == pytest.approx(5.0, rel=1e-12)
    # An L without mirror symmetry: its mirror image needs the mirror, a turned copy does not.
    aynali = [(-x, y) for x, y in L_YAMUK]
    k = o.kesit_karsilastir(B(L_YAMUK), B(otele(don(aynali, 50), 10, 10)), T)
    assert k["sekil_farki"] == pytest.approx(0.0, abs=1e-9) and k["aynali"] is True
    k = o.kesit_karsilastir(B(L_YAMUK), B(otele(don(L_YAMUK, 50), 10, 10)), T)
    assert k["sekil_farki"] == pytest.approx(0.0, abs=1e-9) and k["aynali"] is False
    assert k["donme"] == pytest.approx(-50.0, abs=1e-9)
    # Start corner, direction and extra vertices on straight edges do not matter.
    ekli = [(0, 0), (60, 0), (120, 0), (120, 25), (40, 25), (40, 70), (0, 70), (0, 30)]
    for b in (L_YAMUK[2:] + L_YAMUK[:2], list(reversed(L_YAMUK)), ekli):
        k = o.kesit_karsilastir(B(L_YAMUK), B(b), T)
        assert k["sekil_farki"] == pytest.approx(0.0, abs=1e-9) and k["donme"] == pytest.approx(0.0, abs=1e-9)
        assert k["yerinde_fark"] == pytest.approx(0.0, abs=1e-9)
    # Different sections, different kinds.
    assert o.kesit_karsilastir(B(kare(0, 0, 40, 40)), B(kare(0, 0, 40, 60)), T)["sekil_farki"] > 5.0
    assert o.kesit_karsilastir(B(kare(0, 0, 40, 40)), B(L_KESIT), T)["sekil_farki"] is None
    assert o.kesit_karsilastir(B(kare(0, 0, 40, 40)), o.daire_bolgesi(20, 20, 20), T)["sekil_farki"] is None
    assert o.kesit_karsilastir(o.daire_bolgesi(0, 0, 20), o.daire_bolgesi(3, 4, 22), T) == {
        "sekil_farki": pytest.approx(2.0), "donme": None, "aynali": None, "kayma": pytest.approx(5.0), "yerinde_fark": None}


def test_cok_koseli_halkada_es_kesit_bulunur():
    # More corners than the full search covers: candidates come from the first edge length.
    rng = random.Random(4)
    halka = yildiz(rng, 90, r0=40.0, r1=60.0)
    kopya = otele(don(halka, 17.0), 5, 5)
    kopya = kopya[31:] + kopya[:31]
    k = o.kesit_karsilastir(B(halka), B(kopya), T)
    assert k["sekil_farki"] == pytest.approx(0.0, abs=1e-8) and k["aynali"] is False
    assert k["donme"] == pytest.approx(-17.0, abs=1e-8)


# --- the decision ----------------------------------------------------------------------------

def test_astra_kayma_dizisi():
    """A01: the same 40 x 40 column drawn twice, the copy shifted."""
    a = B(kare(0, 0, 40, 40))
    for kayma, beklenen in ((0.0, "AYNI_KONTUR"), (0.001, "AYNI_KONTUR"), (0.1, "AYNI_KONTUR"), (1.0, "AYNI_KONTUR"),
                            (1.001, "KAYMIS_KOPYA"), (5.0, "KAYMIS_KOPYA"), (20.0, "KAYMIS_KOPYA"), (38.9, "KAYMIS_KOPYA"),
                            (39.0, o.TEMAS), (39.5, o.TEMAS), (39.999, o.TEMAS), (40.0, None), (45.0, None)):
        assert karar(a, B(kare(kayma, 0, 40, 40))) == beklenen, kayma


def test_siniflar():
    assert karar(B(kare(0, 0, 50, 50)), B(kare(10, 10, 30, 30))) == "IC_ICE"
    assert karar(B(kare(10, 10, 30, 30)), B(kare(0, 0, 50, 50))) == "IC_ICE"
    assert karar(B(kare(0, 0, 60, 40)), B(kare(10, -10, 40, 70))) == "KISMI_ORTUSME"
    assert karar(B(kare(0, 0, 60, 40)), B(kare(10, -10, 40, 60))) == "KAYMIS_KOPYA"            # the same, turned 90
    assert karar(B(kare(0, 0, 60, 25)), B(don(kare(0, 0, 60, 25), 30, (30, 12.5)))) == "KAYMIS_KOPYA"
    assert karar(B(L_YAMUK), B(otele([(-x, y) for x, y in L_YAMUK], 110, 0))) == "KAYMIS_KOPYA"
    assert karar(o.daire_bolgesi(0, 0, 25), o.daire_bolgesi(0.3, 0.2, 25)) == "AYNI_KONTUR"
    assert karar(o.daire_bolgesi(0, 0, 25), o.daire_bolgesi(10, 0, 25)) == "KAYMIS_KOPYA"
    assert karar(o.daire_bolgesi(0, 0, 10), o.daire_bolgesi(3, 0, 25)) == "IC_ICE"
    assert karar(o.daire_bolgesi(0, 0, 24), B(kare(-20, -30, 40, 60))) == "KISMI_ORTUSME"      # round in rectangular
    assert karar(o.daire_bolgesi(0, 0, 10), B(kare(-20, -30, 40, 60))) == "IC_ICE"
    # A 1 cm line drawn around a column: one inside the other, not the same outline.
    assert karar(B(kare(0, 0, 30, 70)), B(kare(-1.5, -1.5, 33, 73))) == "IC_ICE"
    # Within the tolerance all round: the same outline.
    assert karar(B(kare(0, 0, 30, 70)), B(kare(-0.5, -0.5, 31, 71))) == "AYNI_KONTUR"


def test_gercekten_farkli_yakin_elemanlar_bulgu_degildir():
    a = B(kare(0, 0, 40, 40))
    assert karar(a, B(kare(40.5, 0, 40, 40))) is None                 # 0.5 apart
    assert karar(a, B(kare(40, 0, 40, 40))) is None                   # shared edge
    assert karar(a, B(kare(40, 40, 40, 40))) is None                  # shared corner
    assert karar(a, B(kare(39.5, 0, 40, 40))) == o.TEMAS              # drawn 0.5 into each other
    assert karar(a, B(kare(39.5, 39.5, 40, 40))) == o.TEMAS
    # A wall end drawn 0.8 into a column, and a column standing in the corner of two walls.
    assert karar(a, B(kare(39.2, 10, 300, 20))) == o.TEMAS
    assert karar(B(kare(0, 0, 300, 20)), B(kare(299.4, -200, 20, 220.5))) == o.TEMAS
    # Turned 45 degrees and touching at a corner.
    assert karar(a, B(don(kare(40, 0, 40, 40), -45, (40, 0)))) is None


def test_tolerans_elemani_ayirt_etmiyorsa_temas_denmez():
    """A tolerance larger than the element itself (a wrong unit, say) cannot tell a contact
    from a complete copy: such a pair is reported as not decidable."""
    a, kopya = B(kare(0, 0, 0.4, 0.4)), B(kare(0.001, 0, 0.4, 0.4))            # 40 cm drawn in metres
    assert karar(a, kopya, 1.0) == o.COZUNURLUK_YOK
    assert karar(a, kopya, 0.01) == "AYNI_KONTUR"
    assert karar(B(kare(0, 0, 0.4, 0.4)), B(kare(0.39, 0, 0.4, 0.4)), 1.0) == o.COZUNURLUK_YOK
    # The thinner outline decides: a thin strip against a thick element.
    assert karar(B(kare(0, 0, 200, 0.8)), B(kare(50, -20, 40, 40)), 1.0) == o.COZUNURLUK_YOK
    assert karar(B(kare(0, 0, 200, 1.2)), B(kare(50, -20, 40, 40)), 1.0) == "KISMI_ORTUSME"


def test_sinifla_sinir_degerleri_yalniz_karar_tarafinda_kullanir():
    taban = {"derinlik": 5.0, "derinlik_ust": 5.0, "tasma_a": 0.0, "tasma_b": 0.0, "tasma_a_ust": 0.0, "tasma_b_ust": 0.0,
             "sekil_farki": None, "sayisal_pay": 0.0, "yaklasiklik_payi": 0.0, "kalinlik_a": 40.0, "kalinlik_b": 40.0}
    assert o.sinifla(taban, 1.0) == "AYNI_KONTUR"
    # Lower bound below t, upper bound above: not decided, and not a contact.
    assert o.sinifla({**taban, "derinlik": 0.4, "derinlik_ust": 1.6}, 1.0) == o.BELIRLENEMEDI
    assert o.sinifla({**taban, "derinlik": 0.4, "derinlik_ust": 0.9}, 1.0) == o.TEMAS
    assert o.sinifla({**taban, "derinlik": 1.2, "derinlik_ust": 9.0}, 1.0) == "AYNI_KONTUR"
    # Containment that is only "not found" does not count as containment.
    assert o.sinifla({**taban, "tasma_a": 0.2, "tasma_a_ust": None}, 1.0) == "IC_ICE"
    assert o.sinifla({**taban, "tasma_a": 0.2, "tasma_a_ust": None, "tasma_b": 0.2, "tasma_b_ust": None}, 1.0) == "KISMI_ORTUSME"
    assert o.sinifla({**taban, "tasma_a": 0.2, "tasma_a_ust": 3.0, "sekil_farki": 0.5}, 1.0) == "KAYMIS_KOPYA"
    # Chords instead of arcs: the allowance widens the undecided band on both sides.
    assert o.sinifla({**taban, "derinlik": 1.03, "derinlik_ust": 1.03, "yaklasiklik_payi": 0.04}, 1.0) == o.BELIRLENEMEDI
    assert o.sinifla({**taban, "derinlik": 0.97, "derinlik_ust": 0.97, "yaklasiklik_payi": 0.04}, 1.0) == o.BELIRLENEMEDI
    assert o.sinifla({**taban, "derinlik": 0.95, "derinlik_ust": 0.95, "yaklasiklik_payi": 0.04}, 1.0) == o.TEMAS
    # The thinner element must be thicker than the tolerance for "contact" to mean anything.
    assert o.sinifla({**taban, "derinlik": 0.4, "derinlik_ust": 0.4, "kalinlik_b": 0.9}, 1.0) == o.COZUNURLUK_YOK
    assert set(o.KARARSIZLAR) == {o.BELIRLENEMEDI, o.COZUNURLUK_YOK, o.KONTUR_YOK}


@pytest.mark.parametrize("kayma,beklenen", [(39.0, "TOLERANS_ICI_TEMAS"), (38.999, "KAYMIS_KOPYA"), (1.0, "AYNI_KONTUR"),
                                            (1.001, "KAYMIS_KOPYA")])
def test_esik_ustune_cizilen_deger_donmede_ayni_karari_verir(kayma, beklenen):
    """A value drawn exactly at the tolerance must not flip when the drawing is turned or moved."""
    for aci in range(0, 360, 7):
        for oteleme in ((0.0, 0.0), (12345.678, -9876.543), (2.5e6, -7.25e6)):
            a = otele(don(kare(0, 0, 40, 40), aci), *oteleme)
            b = otele(don(kare(kayma, 0, 40, 40), aci), *oteleme)
            assert karar(B(a), B(b)) == beklenen, (kayma, aci, oteleme)


def test_buyuk_koordinatta_ince_fark_korunur():
    # 0.001 beyond the tolerance stays a finding at coordinates of a few million: the
    # rounding allowance there is 64 ulp(7e6) = 6e-8, far below 0.001.
    for aci in (0, 30, 45, 61):
        a = otele(don(kare(0, 0, 40, 40), aci), 2.5e6, -7.25e6)
        assert karar(B(a), B(otele(don(kare(38.999, 0, 40, 40), aci), 2.5e6, -7.25e6))) == "KAYMIS_KOPYA"
        assert karar(B(a), B(otele(don(kare(1.001, 0, 40, 40), aci), 2.5e6, -7.25e6))) == "KAYMIS_KOPYA"
    olcum = olc(B(otele(kare(0, 0, 40, 40), 2.5e6, -7.25e6)), B(otele(kare(5, 0, 40, 40), 2.5e6, -7.25e6)))
    assert olcum["sayisal_pay"] == pytest.approx(64 * math.ulp(7.25e6))
    assert olcum["alan"] == pytest.approx(1400.0, rel=1e-9) and olcum["derinlik"] == pytest.approx(35.0, rel=1e-9)


# --- metamorphic: the same drawing, presented differently -----------------------------------

def _rastgele_cift(rng):
    def sekil():
        tur = rng.choice(["kare", "dikdortgen", "L", "U", "T", "yildiz", "disbukey", "daire"])
        m = (rng.uniform(-15, 15), rng.uniform(-15, 15))
        if tur == "daire":
            return ("daire", (m[0], m[1], rng.uniform(15, 35)))
        taban = {"kare": kare(-20, -20, 40, 40), "dikdortgen": kare(-30, -12, 60, 24), "L": otele(L_YAMUK, -50, -30),
                 "U": otele(U_KESIT, -50, -40), "T": otele(T_KESIT, -45, -40)}.get(tur)
        if taban is None:
            taban = (yildiz(rng, rng.randint(4, 8), r0=15.0, r1=45.0) if tur == "yildiz"
                     else disbukey_rastgele(rng, (0.0, 0.0), 15.0, 45.0, rng.randint(3, 7)))
        return ("halka", otele(don(taban, rng.uniform(0, 360)), *m))
    return sekil(), sekil()


def _donustur(sekil, f, olcek=1.0, ters=False, bas=0):
    tur, veri = sekil
    if tur == "daire":
        cx, cy = f((veri[0], veri[1]))
        return o.daire_bolgesi(cx, cy, veri[2] * olcek)
    halka = [f(p) for p in veri]
    halka = halka[bas % len(halka):] + halka[:bas % len(halka)]
    return B(list(reversed(halka)) if ters else halka)


_OLCULER = ("alan", "derinlik", "tasma_a", "tasma_b", "kayma", "sekil_farki", "kalinlik_a", "kalinlik_b")


def _ayni(olcum, referans, olcek=1.0, hata=1e-7, takas=False):
    if referans is None or olcum is None:
        assert referans is None and olcum is None
        return
    for bayrak in ("derinlik_kesin", "tasma_kesin", "kalinlik_kesin"):
        assert olcum[bayrak] == referans[bayrak], bayrak
    for ad in _OLCULER:
        beklenen = referans[ad]
        if takas and ad[-2:] in ("_a", "_b"):
            beklenen = referans[ad[:-1] + ("b" if ad.endswith("a") else "a")]
        if beklenen is None:
            assert olcum[ad] is None, ad
            continue
        carpan = olcek * olcek if ad == "alan" else olcek
        kesin = referans.get(ad.split("_")[0] + "_kesin", True)
        if kesin:
            assert olcum[ad] == pytest.approx(beklenen * carpan, rel=hata, abs=hata * carpan), ad
        else:
            # A value that is only a bound may differ between presentations, but both
            # presentations bound the same quantity from the same side.
            ust = referans.get(ad + "_ust") if not takas else referans.get(ad[:-1] + ("b" if ad.endswith("a") else "a") + "_ust")
            if ad == "derinlik":
                ust = referans["derinlik_ust"]
            if ust is not None:
                assert olcum[ad] <= ust * carpan * (1 + hata) + hata * carpan, ad


@pytest.mark.parametrize("tohum", range(5))
def test_metamorfik_ayni_cizim_ayni_olcum(tohum):
    rng = random.Random(4000 + tohum)
    sayilan = 0
    for _ in range(24):
        sa, sb = _rastgele_cift(rng)
        kimlik = lambda p: p                                                   # noqa: E731
        referans = olc(_donustur(sa, kimlik), _donustur(sb, kimlik))
        ref_karar = None if referans is None else o.sinifla(referans, T)
        if referans is not None:
            sayilan += 1
            # Not a threshold case: the decision must then survive every presentation.
            kenarda = any(abs(referans[ad] - T) < 1e-3 for ad in ("derinlik", "tasma_a", "tasma_b")) or (
                referans["sekil_farki"] is not None and abs(referans["sekil_farki"] - T) < 1e-3)
        aci = rng.uniform(0, 360)
        c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
        dx, dy = rng.uniform(-500, 500), rng.uniform(-500, 500)
        sunumlar = {
            "oteleme": (lambda p: (p[0] + dx, p[1] + dy), 1.0, False),
            "donme": (lambda p: (c * p[0] - s * p[1], s * p[0] + c * p[1]), 1.0, False),
            "ayna": (lambda p: (-p[0], p[1]), 1.0, False),
            "donme+ayna+oteleme": (lambda p: (-(c * p[0] - s * p[1]) + dx, s * p[0] + c * p[1] + dy), 1.0, False),
            "ters yon": (kimlik, 1.0, True),
            "mm": (lambda p: (p[0] * 10.0, p[1] * 10.0), 10.0, False),
            "m": (lambda p: (p[0] * 0.01, p[1] * 0.01), 0.01, False),
            "inc": (lambda p: (p[0] / 2.54, p[1] / 2.54), 1.0 / 2.54, False),
        }
        for ad, (f, olcek, ters) in sunumlar.items():
            bas = rng.randint(0, 7)
            olcum = o.ortusme_olc(_donustur(sa, f, olcek, ters, bas), _donustur(sb, f, olcek, ters, bas + 3), T * olcek)
            _ayni(olcum, referans, olcek)
            if referans is not None and not kenarda and referans["derinlik_kesin"]:
                assert o.sinifla(olcum, T * olcek) == ref_karar, (tohum, ad)
        # Asking the other way round swaps the two directed quantities, nothing else.
        takas = olc(_donustur(sb, kimlik), _donustur(sa, kimlik))
        _ayni(takas, referans, takas=True)
        if referans is not None and not kenarda and referans["derinlik_kesin"]:
            assert o.sinifla(takas, T) == ref_karar
    assert sayilan >= 12


def test_metamorfik_buyuk_koordinat():
    rng = random.Random(4100)
    for _ in range(40):
        sa, sb = _rastgele_cift(rng)
        referans = olc(_donustur(sa, lambda p: p), _donustur(sb, lambda p: p))
        for dx, dy in ((1e5, -2.5e5), (1e7, -7e6), (-1e8, 1e8)):
            f = lambda p, dx=dx, dy=dy: (p[0] + dx, p[1] + dy)                     # noqa: E731
            olcum = olc(_donustur(sa, f), _donustur(sb, f))
            # Coordinates near 1e8 are stored in steps of 1.5e-8: the shapes themselves move.
            hata = 64 * math.ulp(max(abs(dx), abs(dy))) + 1e-9
            if referans is None or olcum is None:
                if not (referans is None and olcum is None):
                    var = referans or olcum
                    assert var["alan"] < 200 * hata and var["derinlik"] < 10 * hata
                continue
            for ad in ("derinlik", "tasma_a", "tasma_b", "kayma"):
                assert olcum[ad] == pytest.approx(referans[ad], abs=20 * hata), (ad, dx)
            assert olcum["alan"] == pytest.approx(referans["alan"], abs=2000 * hata), dx


# --- arcs ------------------------------------------------------------------------------------

def test_yayli_bolge_daireyi_ve_sapmayi_tutar():
    r, sapma = 25.0, 0.01
    bolge = o.yayli_bolge([(-r, 0.0, 1.0), (r, 0.0, 1.0)], sapma)            # two half circles
    assert bolge.yaklasik and bolge.sapma == sapma
    assert math.pi * r * r - 2 * math.pi * r * sapma <= bolge.alan <= math.pi * r * r
    noktalar = bolge.noktalar
    for i in range(len(noktalar)):
        (x0, y0), (x1, y1) = noktalar[i], noktalar[(i + 1) % len(noktalar)]
        assert math.hypot(x0, y0) == pytest.approx(r, rel=1e-12)
        assert r - math.hypot((x0 + x1) / 2, (y0 + y1) / 2) <= sapma * (1 + 1e-9)
    # Clockwise drawing: negative bulges, the same disc.
    ters = o.yayli_bolge([(-r, 0.0, -1.0), (r, 0.0, -1.0)], sapma)
    assert ters.alan == pytest.approx(bolge.alan, rel=1e-12)
    # A "D": half disc on a diameter; a notch instead when the arc bends inwards.
    assert o.yayli_bolge([(0.0, -r, 1.0), (0.0, r, 0.0)], sapma).alan == pytest.approx(math.pi * r * r / 2, rel=1e-3)
    # A quarter-circle arc over a chord of 20: the segment is 100 (pi/2 - 1). A positive bulge
    # is a counter-clockwise arc, which lies on the right of the chord: outside this ring.
    dilim = 100.0 * (math.pi / 2.0 - 1.0)
    cikinti = o.yayli_bolge([(0, 0, 0), (60, 0, 0), (60, 40, 0), (40, 40, 0.41421356237), (20, 40, 0), (0, 40, 0)], sapma)
    centik = o.yayli_bolge([(0, 0, 0), (60, 0, 0), (60, 40, 0), (40, 40, -0.41421356237), (20, 40, 0), (0, 40, 0)], sapma)
    assert cikinti.alan == pytest.approx(2400.0 + dilim, abs=20 * sapma) and cikinti.alan <= 2400.0 + dilim
    assert centik.alan == pytest.approx(2400.0 - dilim, abs=20 * sapma) and centik.alan >= 2400.0 - dilim
    # No arc at all: an ordinary polygon, exact.
    duz = o.yayli_bolge([(0, 0, 0), (40, 0, 0), (40, 40, 0), (0, 40, 0)], sapma)
    assert not duz.yaklasik and duz.alan == 1600.0
    assert o.yayli_bolge([(0, 0, 0), (40, 0, 0)], sapma) is None and o.yayli_bolge([(0, 0, 1.0), (40, 0, 1.0)], 0.0) is None


def test_yayli_kontur_kopyasi_ayni_kontur_olarak_kanitlanir():
    q = 0.41421356237                                    # quarter-circle corners of radius 5
    kose = [(5, 0, 0), (35, 0, q), (40, 5, 0), (40, 35, q), (35, 40, 0), (5, 40, q), (0, 35, 0), (0, 5, q)]
    a = o.yayli_bolge(kose, 0.01)
    assert len(a.noktalar) > o._KESIN_OZELLIK_SINIRI and a.yaklasik
    olcum = olc(a, o.yayli_bolge([(x + 0.3, y, bulge) for x, y, bulge in kose], 0.01))
    assert not olcum["derinlik_kesin"] and olcum["yaklasiklik_payi"] == pytest.approx(0.04)
    assert o.sinifla(olcum, T) == "AYNI_KONTUR"
    assert karar(a, o.yayli_bolge([(x + 6.0, y, bulge) for x, y, bulge in kose], 0.01)) == "KAYMIS_KOPYA"
    # Its thickness is the side, within the chord allowance.
    assert olc(a, a)["derinlik"] == pytest.approx(40.0, abs=0.05)
    assert o.bolge_kalinligi(a)[0] == pytest.approx(40.0, abs=0.05)
    # A rounded L is not convex and has more features than the exact enumeration takes:
    # that its copy 0.3 away coincides with it is proved corner by corner.
    L = [(0, 5, 0), (0, 0, 0), (100, 0, 0), (100, 25, q), (95, 30, 0), (35, 30, -q), (30, 35, 0), (30, 95, q),
         (25, 100, 0), (5, 100, q), (0, 95, 0)]
    a = o.yayli_bolge(L, 0.01)
    assert not o._disbukey(list(a.noktalar)) and len(a.noktalar) > o._KESIN_OZELLIK_SINIRI
    olcum = olc(a, o.yayli_bolge([(x + 0.3, y, bulge) for x, y, bulge in L], 0.01))
    assert not olcum["tasma_kesin"] and olcum["tasma_a_ust"] == pytest.approx(0.3, rel=1e-9)
    assert olcum["tasma_a"] <= 0.3 + 1e-9 and o.sinifla(olcum, T) == "AYNI_KONTUR"
    assert karar(a, o.yayli_bolge([(x + 6.0, y, bulge) for x, y, bulge in L], 0.01)) == "KAYMIS_KOPYA"


# --- every pair of a drawing -----------------------------------------------------------------

def test_kutu_ciftleri_kaba_kuvvetle_ayni():
    rng = random.Random(8)
    for _ in range(30):
        kutular = []
        for i in range(rng.randint(0, 60)):
            x, y = rng.uniform(0, 400), rng.uniform(0, 400)
            w, h = rng.choice([(40, 40), (20, 300), (300, 20), (5, 5), (0, 30)])
            kutular.append((i, (x, y, x + w, y + h)))
        beklenen = {(i, j) for (i, a), (j, b) in ((p, q) for p in kutular for q in kutular) if i < j
                    and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]}
        bulunan = list(o._kutu_ciftleri(kutular))
        assert len(bulunan) == len(set(bulunan)) and set(bulunan) == beklenen


def test_denetim_gruplar_ve_sayim_araligi():
    elemanlar = [
        {"bolge": B(kare(0, 0, 40, 40))}, {"bolge": B(kare(0.001, 0, 40, 40))},            # 0, 1: a copy
        {"bolge": B(kare(200, 0, 40, 40))}, {"bolge": B(kare(220, 10, 40, 40))},
        {"bolge": B(kare(240, 20, 40, 40))},                                               # 2-3-4: a chain
        {"bolge": B(kare(400, 0, 40, 40))},                                                # 5: alone
        {"bolge": B(kare(439.5, 0, 40, 40))},                                              # 6: contact with 5
        {"bolge": None, "kutu": (390, -10, 410, 10)},                                      # 7: no outline, over 5
        {"bolge": o.daire_bolgesi(600, 0, 25)}, {"bolge": B(kare(580, -30, 40, 60))},      # 8, 9: round in rectangular
        {"bolge": None, "kutu": None},                                                     # 10: nothing known
    ]
    sonuc = o.ortusme_denetimi(elemanlar, T)
    assert sonuc["gruplar"] == [[0, 1], [2, 3, 4], [8, 9]]
    # The chain 2-3-4 is at least two elements: its ends only touch, so they cannot be one.
    assert sonuc["grup_sayimi"] == [(1, 1, True), (2, 2, True), (1, 1, True)]
    assert sonuc["sayim"] == {"aday": 11, "en_az": 8, "en_az_ust": 8, "en_az_kesin": True, "en_cok": 11,
                              "ortusen_eleman": 7, "grup": 3}
    assert {(c["a"], c["b"]): c["sinif"] for c in sonuc["ciftler"]} == {
        (0, 1): "AYNI_KONTUR", (2, 3): "KAYMIS_KOPYA", (3, 4): "KAYMIS_KOPYA", (8, 9): "KISMI_ORTUSME"}
    assert sonuc["tolerans_ici_temas"] == 1
    assert [(c["a"], c["b"], c["neden"]) for c in sonuc["olculemeyen"]] == [(5, 7, o.KONTUR_YOK)]
    assert sonuc["konturu_dogrulanmayan"] == 2 and sonuc["incelenen_eleman"] == 11
    assert sonuc["sinif_sayilari"] == {"AYNI_KONTUR": 1, "KAYMIS_KOPYA": 2, "IC_ICE": 0, "KISMI_ORTUSME": 1}
    # Order of the elements does not change what is found.
    rng = random.Random(3)
    sira = list(range(len(elemanlar)))
    rng.shuffle(sira)
    karisik = o.ortusme_denetimi([elemanlar[i] for i in sira], T)
    assert sorted(sorted(sira[i] for i in g) for g in karisik["gruplar"]) == sonuc["gruplar"]
    assert karisik["sayim"] == sonuc["sayim"]
    bos = o.ortusme_denetimi([], T)
    assert bos["ciftler"] == [] and bos["sayim"] == {"aday": 0, "en_az": 0, "en_az_ust": 0, "en_az_kesin": True,
                                                     "en_cok": 0, "ortusen_eleman": 0, "grup": 0}


# --- the smallest number of separate elements ------------------------------------------------

def _kaba_klik_bolunmesi(n, kenarlar):
    """Clique partition number by dynamic programming over every subset (independent of the
    module: no bounds, no maximal cliques, no branch and bound)."""
    komsu = [0] * n
    for a, b in kenarlar:
        komsu[a] |= 1 << b
        komsu[b] |= 1 << a
    klik = [False] * (1 << n)
    klik[0] = True
    for m in range(1, 1 << n):
        dusuk = (m & -m).bit_length() - 1
        geri = m & (m - 1)
        klik[m] = klik[geri] and (komsu[dusuk] & geri) == geri
    en_az = [0] + [n] * ((1 << n) - 1)
    for m in range(1, 1 << n):
        dusuk = m & -m
        alt = m
        while alt:
            if alt & dusuk and klik[alt]:
                en_az[m] = min(en_az[m], 1 + en_az[m ^ alt])
            alt = (alt - 1) & m
    return en_az[-1]


def _komsuluk(n, kenarlar):
    komsu = {i: set() for i in range(n)}
    for a, b in kenarlar:
        komsu[a].add(b)
        komsu[b].add(a)
    return komsu


def _halka(n):
    return [(i, (i + 1) % n) for i in range(n)]


@pytest.mark.parametrize("n, kenarlar, beklenen", [
    (1, [], 1),
    (2, [(0, 1)], 1),
    (3, [(0, 1), (1, 2), (0, 2)], 1),                         # every pair overlaps: may be one element
    (3, [(0, 1), (1, 2)], 2),                                 # chain: the ends are separate
    (4, [(0, 1), (1, 2), (2, 3)], 2),
    (5, [(0, 1), (1, 2), (2, 3), (3, 4)], 3),
    (6, [(0, i) for i in range(1, 6)], 5),                    # a frame around five columns
    (7, [(0, 1)] + [(f, i) for f in (0, 1) for i in range(2, 7)], 5),      # a double frame around five
    (5, _halka(5), 3),                                        # odd ring: 2 separate at most, yet 3 cliques
    (7, _halka(7), 4),
    (9, _halka(9), 5),
    (6, _halka(6), 3),
])
def test_en_az_eleman_bilinen_cizgeler(n, kenarlar, beklenen):
    assert _kaba_klik_bolunmesi(n, kenarlar) == beklenen
    assert o.en_az_eleman(range(n), _komsuluk(n, kenarlar)) == (beklenen, beklenen, True)


@pytest.mark.parametrize("tohum", range(8))
def test_en_az_eleman_rastgele_cizgelerde_kaba_kuvvetle_ayni(tohum):
    rng = random.Random(tohum)
    for _ in range(60):
        n = rng.randint(2, 10)
        yogunluk = rng.choice([0.15, 0.3, 0.5, 0.7, 0.9])
        kenarlar = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < yogunluk]
        beklenen = _kaba_klik_bolunmesi(n, kenarlar)
        komsu = _komsuluk(n, kenarlar)
        assert o.en_az_eleman(range(n), komsu) == (beklenen, beklenen, True)
        # Other names for the same outlines, and a group that is only part of the graph.
        ad = list(range(100, 100 + n))
        rng.shuffle(ad)
        baska = {ad[i]: {ad[j] for j in komsu[i]} for i in range(n)}
        baska[999] = {ad[0]}
        baska[ad[0]] = baska[ad[0]] | {999}
        assert o.en_az_eleman(ad, baska) == (beklenen, beklenen, True)
        # Out of steps: the two proven bounds bracket the value and say that they are bounds.
        alt, ust, kesin = o.en_az_eleman(range(n), komsu, adim_siniri=0)
        assert alt <= beklenen <= ust and kesin == (alt == ust)


def test_en_az_eleman_arama_gerektiren_cizgede_sinirlar_durur():
    komsu = _komsuluk(5, _halka(5))
    assert o.en_az_eleman(range(5), komsu, adim_siniri=0) == (2, 3, False)
    assert o.en_az_eleman(range(5), komsu) == (3, 3, True)


def test_cerceve_icindeki_kolonlar_tek_eleman_sayilmaz():
    """A frame on the column layer around every column joins them into one connected group.
    The columns do not overlap one another, so they stay separate elements: the interval
    does not collapse to one."""
    kolonlar = [B(kare(100 + 300 * i, 100 + 300 * j, 40, 40)) for i in range(4) for j in range(3)]
    cerceveler = [B(kare(0, 0, 1200, 900)), B(kare(-10, -10, 1220, 920))]
    sonuc = o.ortusme_denetimi([{"bolge": b} for b in cerceveler + kolonlar], T)
    assert sonuc["gruplar"] == [list(range(14))]
    assert sonuc["sinif_sayilari"] == {"AYNI_KONTUR": 0, "KAYMIS_KOPYA": 0, "IC_ICE": 25, "KISMI_ORTUSME": 0}
    assert sonuc["grup_sayimi"] == [(12, 12, True)]
    assert sonuc["sayim"] == {"aday": 14, "en_az": 12, "en_az_ust": 12, "en_az_kesin": True, "en_cok": 14,
                              "ortusen_eleman": 14, "grup": 1}


def test_bes_halkali_ortusme_uc_elemandan_az_olamaz():
    """Five bars laid as a ring, each overlapping only its two neighbours: no three of them
    overlap pairwise, so they are at least three elements although only two of them can be
    chosen without an overlap."""
    cubuk = kare(-60, -10, 120, 20)
    r = 60.0 / math.tan(math.radians(36.0)) * 0.9
    bolgeler = []
    for k in range(5):
        aci = 72.0 * k
        merkez = (r * math.cos(math.radians(aci)), r * math.sin(math.radians(aci)))
        bolgeler.append(B(otele(don(cubuk, aci + 90.0), *merkez)))
    sonuc = o.ortusme_denetimi([{"bolge": b} for b in bolgeler], T)
    assert sorted((c["a"], c["b"]) for c in sonuc["ciftler"]) == [(0, 1), (0, 4), (1, 2), (2, 3), (3, 4)]
    assert sonuc["grup_sayimi"] == [(3, 3, True)]
    assert sonuc["sayim"]["en_az"] == 3 and sonuc["sayim"]["en_cok"] == 5


def test_denetim_iptali_yoklar():
    sayac = {"n": 0}

    def iptal():
        sayac["n"] += 1
        if sayac["n"] > 3:
            raise KeyboardInterrupt

    elemanlar = [{"bolge": B(kare(i * 0.5, 0, 40, 40))} for i in range(40)]
    with pytest.raises(KeyboardInterrupt):
        o.ortusme_denetimi(elemanlar, T, iptal_kontrol=iptal)


def test_dusey_eleman_bolgesi_yalniz_dogrulanmis_konturu_kullanir():
    ns = types.SimpleNamespace
    assert o.dusey_eleman_bolgesi(ns(tur="POLYLINE", geometri_noktalari=tuple(kare(0, 0, 40, 40))), 0.01).alan == 1600.0
    assert o.dusey_eleman_bolgesi(ns(tur="CIRCLE", geometri_noktalari=(), daire_wcs=((1.0, 2.0), 20.0)), 0.01).daire == (1.0, 2.0, 20.0)
    yayli = o.dusey_eleman_bolgesi(ns(tur="POLYLINE", geometri_noktalari=(), daire_wcs=None,
                                      yayli_kontur=((-20.0, 0.0, 1.0), (20.0, 0.0, 1.0))), 0.01)
    assert yayli.yaklasik and yayli.alan == pytest.approx(math.pi * 400.0, rel=1e-3)
    # A wall known by its line pair, an unverified outline, a box alone: no region.
    assert o.dusey_eleman_bolgesi(ns(tur="LINE_PAIR", geometri_noktalari=tuple(kare(0, 0, 40, 40))), 0.01) is None
    assert o.dusey_eleman_bolgesi(ns(tur="POLYLINE", geometri_dogrulandi=False, geometri_noktalari=tuple(kare(0, 0, 40, 40))), 0.01) is None
    assert o.dusey_eleman_bolgesi(ns(tur="INSERT", geometri_noktalari=(), daire_wcs=None, kutu=(0, 0, 40, 40)), 0.01) is None
    assert o.dusey_eleman_bolgesi(ns(tur="CIRCLE", geometri_noktalari=(), daire_wcs=("bozuk",)), 0.01) is None


# --- thickness -------------------------------------------------------------------------------

def test_bolge_kalinligi():
    assert o.bolge_kalinligi(B(kare(0, 0, 300, 20))) == (pytest.approx(20.0), True)
    assert o.bolge_kalinligi(B(don(kare(5e6, -3e6, 300, 20), 33, (5e6, -3e6)))) == (pytest.approx(20.0, rel=1e-9), True)
    assert o.bolge_kalinligi(o.daire_bolgesi(0, 0, 25)) == (50.0, True)
    # An L with 30-wide legs: the widest disc sits in the corner, against the inner corner.
    cap, kesin = o.bolge_kalinligi(B(L_KESIT))
    assert kesin and cap == pytest.approx(2.0 * 30.0 * (2.0 - math.sqrt(2.0)), rel=1e-12)
    alt, ust = kaba_derinlik(Kaba(L_KESIT), Kaba(L_KESIT))
    assert alt - 1e-7 <= cap <= ust
    rng = random.Random(21)
    for _ in range(20):
        halka = yildiz(rng, rng.randint(4, 9), r0=15.0, r1=50.0)
        cap, kesin = o.bolge_kalinligi(B(halka))
        alt, ust = kaba_derinlik(Kaba(halka), Kaba(halka), n=200)
        assert cap <= ust + 1e-9
        if kesin:
            assert cap >= alt - 1e-7


# --- inputs that are not outlines ------------------------------------------------------------

def test_bozuk_girdi_bolge_vermez_ve_cokertmez():
    assert o.poligon_bolgesi([]) is None and o.poligon_bolgesi([(0, 0), (1, 1)]) is None
    assert o.poligon_bolgesi([(0, 0), (1, 1), (2, 2)]) is None                       # no area
    assert o.poligon_bolgesi([(0, 0), (float("nan"), 1), (2, 2)]) is None
    assert o.poligon_bolgesi([(0, 0), (float("inf"), 1), (2, 0)]) is None
    assert o.poligon_bolgesi([(0, 0), ("x", 1), (2, 0)]) is None
    assert o.poligon_bolgesi(None) is None
    assert o.daire_bolgesi(0, 0, 0) is None and o.daire_bolgesi(0, 0, -1) is None
    assert o.daire_bolgesi(float("nan"), 0, 1) is None and o.daire_bolgesi("a", 0, 1) is None
    kapali = o.poligon_bolgesi([(0, 0), (40, 0), (40, 0), (40, 40), (0, 40), (0, 0)])     # repeats, closing vertex
    assert kapali.noktalar == ((0.0, 0.0), (40.0, 0.0), (40.0, 40.0), (0.0, 40.0))


def test_kendini_kesen_ve_rastgele_halkalar_cokertmez():
    rng = random.Random(13)
    papyon = o.poligon_bolgesi([(0, 0), (40, 40), (40, 0), (0, 41)])
    assert papyon is not None
    for _ in range(300):
        halkalar = []
        for _k in range(2):
            n = rng.randint(3, 9)
            halkalar.append(o.poligon_bolgesi([(rng.choice([0.0, 10.0, 20.0, rng.uniform(-30, 30)]),
                                                rng.choice([0.0, 10.0, 20.0, rng.uniform(-30, 30)])) for _ in range(n)]))
        a, b = halkalar
        if a is None or b is None:
            continue
        for x, y in ((a, b), (a, papyon), (papyon, b), (a, o.daire_bolgesi(0, 0, 15))):
            olcum = o.ortusme_olc(x, y, T)
            if olcum is not None:
                assert all(math.isfinite(v) for v in olcum.values() if isinstance(v, float))
                assert o.sinifla(olcum, T) in o.SINIFLAR + (o.TEMAS,) + o.KARARSIZLAR


# --- a circle wholly inside the other outline -------------------------------------------------

@pytest.mark.parametrize("halka", [
    kare(-20.0, -30.0, 40.0, 60.0),                                              # convex
    [(-25.0, -25.0), (60.0, -25.0), (60.0, 0.0), (25.0, 25.0), (25.0, 60.0), (-25.0, 60.0)],   # re-entrant corner
    don(kare(-40.0, -22.0, 80.0, 44.0), 31.0),
], ids=["dikdortgen", "girintili", "donuk"])
def test_daire_tumuyle_icerideyse_en_genis_disk_dairenin_kendisidir(halka):
    """The widest disc of circle ∩ polygon is then the circle: its centre has to be among the
    candidates (no boundary feature of the polygon touches that disc)."""
    daire = o.daire_bolgesi(3.0, -2.0, 15.0)
    for a, b in ((daire, B(halka)), (B(halka), daire)):
        olcum = o.ortusme_olc(a, b, 1.0)
        assert olcum["derinlik"] == pytest.approx(30.0, rel=1e-12) and olcum["derinlik_kesin"]
        assert olcum["derinlik_ust"] == olcum["derinlik"]
        assert olcum["alan"] == pytest.approx(math.pi * 225.0, rel=1e-12)
        assert olcum["derinlik_merkezi"] == pytest.approx((3.0, -2.0), abs=1e-9)
    olcum = o.ortusme_olc(daire, B(halka), 1.0)
    assert olcum["tasma_a"] == 0.0 and olcum["tasma_a_ust"] == 0.0 and olcum["tasma_b"] > 1.0
    assert o.sinifla(olcum, 1.0) == "IC_ICE"
