"""Plan overlap between vertical-element outlines: measured and reported, never resolved.

Two solid elements cannot occupy the same plan area. When two candidate
outlines overlap, the drawing therefore shows one element twice (a copy, maybe
shifted or turned), one outline inside another, or two outlines drawn into
each other. The engine removed only bit-identical copies; a copy shifted by
0.001 cm was counted as a second column without a word (Astra A01).

Nothing is deleted or merged here. Every pair whose bounding boxes meet is
measured with real areas, the measurements are kept, and the pair is put in
one of four classes. The element count is then stated as an interval: at most
the number of candidates, and at least the number of groups the candidates
must be split into when only outlines that overlap one another may be the same
element (``en_az_eleman``).

Quantities (all in raw drawing units; they do not depend on where the drawing
is, how it is turned or mirrored, where an outline starts or which way round
it was drawn):

``alan``
    Area of the common region A ∩ B, from a vertical-slab decomposition: the
    x coordinates of every vertex and of every crossing between an edge of A
    and an edge of B cut the plane into slabs in which each ring is a stack
    of trapezoids, so the common region is a set of trapezoids too. A circle
    against a polygon is integrated exactly (triangles and circular sectors).
``derinlik``
    Diameter of the largest disc that fits in the common region. A disc of
    radius r fits in A ∩ B exactly when its centre survives shrinking both A
    and B by r, so ``derinlik > t`` means: the two outlines still overlap
    after each is drawn t/2 smaller. The centre of that disc is equidistant
    from three boundary features (edges, re-entrant corners, the circle), so
    for straight outlines and circles with a moderate number of edges every
    such point is computed and the value is exact (``derinlik_kesin``).
    Otherwise (many edges, or arcs turned into chords) ``derinlik`` is the radius
    of a disc a search really placed (a proven lower bound) and
    ``derinlik_ust`` a proven upper bound (no disc is wider than the region's
    longest vertical or horizontal chord, nor larger than its area).
``tasma_a`` / ``tasma_b``
    How far A reaches outside B: the largest distance from a point of A to B
    (directed Hausdorff distance of the filled regions). ``tasma_a <= t``
    means A lies inside B grown by t. Exact when B is convex (the distance to
    a convex set is a convex function: its maximum over a polygon is at a
    corner, over a disc it is the radius plus the centre's signed distance)
    and for straight outlines with a moderate number of edges (the maximum is
    at a corner of A, where an edge of A crosses a bisector of two features
    of B, or at a point equidistant from three features of B). Otherwise the
    largest value found; ``tasma_a_ust`` is then a proven upper bound when one
    exists (corner-by-corner distance of two rings with the same corners).
``sekil_farki`` / ``donme`` / ``aynali`` / ``kayma``
    Largest corner distance after B is laid on A by the best rigid motion
    (least squares over the corners), tried for every start corner and for
    the mirror image: 0 for the same section wherever and however it is
    placed. With it the rotation of that motion in degrees, whether it needed
    the mirror image, and the distance between the two area centroids. None
    when the outlines have different corner counts or kinds.

Classes, with ``t`` the tolerance the caller passes:

``AYNI_KONTUR``    tasma_a <= t and tasma_b <= t: the outlines coincide within t.
``KAYMIS_KOPYA``   the same section (sekil_farki <= t) at another place or angle.
``IC_ICE``         one outline lies inside the other grown by t.
``KISMI_ORTUSME``  any other overlap deeper than t.

A pair with ``derinlik <= t`` is a contact within tolerance: it is counted but
is not a finding. That reading needs a tolerance that is smaller than the
elements: when the thinner outline is itself no thicker than t (``kalinlik``,
the widest disc that fits in one outline), even a complete copy would read as
a contact, so the pair is reported as not decidable instead. So is a pair
whose depth could not be bounded on one side of t. Comparisons with t carry a
numeric allowance (64 ulp of the largest coordinate) on the tolerant side, so
that a value drawn exactly at t decides the same way after the drawing is
moved or turned.

This is geometry only: it says nothing about which of the candidates is the
real element, and it is not a structural check.
"""
import math
from bisect import bisect_left
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from pafta import iz as _iz
from pafta.dil import _m, _mf
from pafta.hata import Bulgu

SINIFLAR = ("AYNI_KONTUR", "KAYMIS_KOPYA", "IC_ICE", "KISMI_ORTUSME")
TEMAS = "TOLERANS_ICI_TEMAS"
BELIRLENEMEDI = "DERINLIK_BELIRLENEMEDI"
COZUNURLUK_YOK = "TOLERANS_ELEMANI_AYIRT_ETMIYOR"
KONTUR_YOK = "KONTUR_DOGRULANMADI"
KARARSIZLAR = (BELIRLENEMEDI, COZUNURLUK_YOK, KONTUR_YOK)

# Pairs with up to this many boundary features (edges plus corner points) get the exact
# enumerations (triples grow with the cube); larger ones are bounded from both sides.
_KESIN_OZELLIK_SINIRI = 26
# A circle against a polygon is cut into slabs as an inscribed regular polygon whose sagitta
# is this fraction of the tolerance (bounded corner count). That polygon only provides the
# starting points of a search; areas and distances are taken from the circle itself. Arcs of
# an outline become chords with the same sagitta, and the decision allows for it.
_DAIRE_SAPMA_PAYI = 1e-2
_DAIRE_KOSE = (48, 360)
# Rounding allowance of a measured length, in ulps of the largest coordinate involved.
_SAYISAL_ULP = 64.0
# Congruence is searched over every start corner up to this many corners; above it only
# over the start corners whose first edge has the same length.
_TAM_ESLEME_KOSE = 64
# Search steps spent on the exact smallest element count of one overlap group; a group
# that needs more keeps the two bounds that were proven (see ``en_az_eleman``).
_SAYIM_ARAMA_ADIMI = 200_000


@dataclass(frozen=True)
class Bolge:
    """A closed plan region: a simple polygon or a circle."""

    tur: str                      # "POLIGON" | "DAIRE"
    noktalar: tuple = ()          # ring without a repeated closing vertex
    daire: tuple | None = None    # (cx, cy, r)
    kutu: tuple = ()
    alan: float = 0.0
    sapma: float = 0.0            # > 0: arcs were replaced by chords with this sagitta

    @property
    def yaklasik(self):
        return self.sapma > 0.0


def _halka_temizle(noktalar):
    try:
        halka = [(float(p[0]), float(p[1])) for p in noktalar]
    except (TypeError, ValueError, IndexError, OverflowError):
        return None
    if not all(math.isfinite(v) for p in halka for v in p):
        return None
    temiz = []
    for p in halka:
        if not temiz or p != temiz[-1]:
            temiz.append(p)
    if len(temiz) > 1 and temiz[0] == temiz[-1]:
        temiz.pop()
    return temiz if len(temiz) >= 3 else None


def _isaretli_alan(halka):
    ox, oy = halka[0]
    toplam = 0.0
    for i in range(len(halka)):
        x0, y0 = halka[i][0] - ox, halka[i][1] - oy
        x1, y1 = halka[(i + 1) % len(halka)][0] - ox, halka[(i + 1) % len(halka)][1] - oy
        toplam += x0 * y1 - x1 * y0
    return toplam / 2.0


def poligon_bolgesi(noktalar, sapma=0.0):
    """Region of a simple straight-edged ring, or None if it has no area."""
    halka = _halka_temizle(noktalar)
    if halka is None:
        return None
    alan = abs(_isaretli_alan(halka))
    if not math.isfinite(alan) or alan <= 0.0:
        return None
    xs, ys = [p[0] for p in halka], [p[1] for p in halka]
    return Bolge("POLIGON", tuple(halka), None, (min(xs), min(ys), max(xs), max(ys)), alan, float(sapma))


def daire_bolgesi(cx, cy, r):
    try:
        cx, cy, r = float(cx), float(cy), float(r)
    except (TypeError, ValueError, OverflowError):
        return None
    if not all(math.isfinite(v) for v in (cx, cy, r)) or r <= 0.0:
        return None
    return Bolge("DAIRE", (), (cx, cy, r), (cx - r, cy - r, cx + r, cy + r), math.pi * r * r)


def yayli_bolge(kose_bulge, sapma):
    """Region of a ring with DXF bulges: every arc becomes chords whose sagitta is <= sapma.

    ``kose_bulge``: (x, y, bulge) per vertex, the bulge belonging to the segment that leaves
    the vertex, in plan (counter-clockwise positive) orientation.
    """
    try:
        kose = [(float(x), float(y), float(b)) for x, y, b in kose_bulge]
    except (TypeError, ValueError):
        return None
    if len(kose) < 2 or not all(math.isfinite(v) for k in kose for v in k) or not sapma > 0:
        return None
    halka = []
    yay_var = False
    for i, (x0, y0, bulge) in enumerate(kose):
        x1, y1, _ = kose[(i + 1) % len(kose)]
        halka.append((x0, y0))
        kiris = math.hypot(x1 - x0, y1 - y0)
        if bulge == 0.0 or kiris == 0.0:
            continue
        yay_var = True
        aci = 4.0 * math.atan(bulge)                      # signed included angle
        yaricap = kiris / (2.0 * abs(math.sin(aci / 2.0)))
        # Chords of an arc of radius R and angle a deviate by R(1 - cos(a/2)).
        en_cok = 2.0 * math.acos(max(-1.0, 1.0 - min(sapma / yaricap, 2.0)))
        parca = max(1, min(360, math.ceil(abs(aci) / en_cok))) if en_cok > 0 else 360
        # Centre: left of the chord for a counter-clockwise (positive) arc.
        orta_uzaklik = yaricap * math.cos(aci / 2.0)
        yon = 1.0 if bulge > 0 else -1.0
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        nx, ny = -(y1 - y0) / kiris, (x1 - x0) / kiris
        cx, cy = mx + yon * orta_uzaklik * nx, my + yon * orta_uzaklik * ny
        baslangic = math.atan2(y0 - cy, x0 - cx)
        for k in range(1, parca):
            a = baslangic + aci * k / parca
            halka.append((cx + yaricap * math.cos(a), cy + yaricap * math.sin(a)))
    return poligon_bolgesi(halka, sapma=float(sapma) if yay_var else 0.0)


# --- distances -------------------------------------------------------------------------------

def _nokta_parca(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    payda = dx * dx + dy * dy
    t = 0.0 if payda == 0.0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / payda))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _halka_siniri_uzakligi(p, halka):
    px, py = p
    return min(_nokta_parca(px, py, *halka[i], *halka[(i + 1) % len(halka)]) for i in range(len(halka)))


class _SinirOlcer:
    """Distance from a point to a ring's boundary, and the directions away from the edges
    that are nearly that close. Long rings are measured as arrays."""

    def __init__(self, halka):
        self.halka = halka
        self.dizi = None
        if len(halka) > 48:
            a = np.asarray(halka, dtype=float)
            d = np.roll(a, -1, axis=0) - a
            boy2 = (d * d).sum(axis=1)
            boy2[boy2 == 0.0] = 1.0
            self.dizi = (a[:, 0].copy(), a[:, 1].copy(), d[:, 0].copy(), d[:, 1].copy(), boy2)

    def _yakin_noktalar(self, p):
        ax, ay, dx, dy, boy2 = self.dizi
        t = np.clip(((p[0] - ax) * dx + (p[1] - ay) * dy) / boy2, 0.0, 1.0)
        qx, qy = ax + t * dx, ay + t * dy
        return qx, qy, np.hypot(p[0] - qx, p[1] - qy)

    def __call__(self, p):
        if self.dizi is None:
            return _halka_siniri_uzakligi(p, self.halka)
        return float(self._yakin_noktalar(p)[2].min())

    def egimler(self, p, sinir):
        """Unit vectors from the nearest point of every edge within ``sinir`` towards p."""
        if self.dizi is not None:
            qx, qy, uzaklik = self._yakin_noktalar(p)
            sec = (uzaklik <= sinir) & (uzaklik > 0.0)
            return [((p[0] - x) / u, (p[1] - y) / u) for x, y, u in zip(qx[sec], qy[sec], uzaklik[sec])]
        sonuc = []
        px, py = p
        halka = self.halka
        for i in range(len(halka)):
            (ax, ay), (bx, by) = halka[i], halka[(i + 1) % len(halka)]
            dx, dy = bx - ax, by - ay
            payda = dx * dx + dy * dy
            t = 0.0 if payda == 0.0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / payda))
            qx, qy = ax + t * dx, ay + t * dy
            uzaklik = math.hypot(px - qx, py - qy)
            if 0.0 < uzaklik <= sinir:
                sonuc.append(((px - qx) / uzaklik, (py - qy) / uzaklik))
        return sonuc


def _icinde(p, halka):
    x, y = p
    ic = False
    for i in range(len(halka)):
        (x0, y0), (x1, y1) = halka[i], halka[(i + 1) % len(halka)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            ic = not ic
    return ic


def _disbukey(halka):
    isaret = 0
    n = len(halka)
    for i in range(n):
        ax, ay = halka[i]
        bx, by = halka[(i + 1) % n]
        cx, cy = halka[(i + 2) % n]
        capraz = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
        if capraz != 0.0:
            if isaret and (capraz > 0) != (isaret > 0):
                return False
            isaret = 1 if capraz > 0 else -1
    return isaret != 0


def _daire_poligonu(daire, sapma):
    """Inscribed regular polygon of a circle (a subset: it never invents an overlap)."""
    cx, cy, r = daire
    oran = min(max(sapma / r, 1e-12), 1.0)
    kose = math.ceil(math.pi / math.acos(1.0 - oran)) if oran < 1.0 else _DAIRE_KOSE[0]
    kose = max(_DAIRE_KOSE[0], min(_DAIRE_KOSE[1], kose))
    return tuple((cx + r * math.cos(2 * math.pi * i / kose), cy + r * math.sin(2 * math.pi * i / kose))
                 for i in range(kose))


# --- slab decomposition ----------------------------------------------------------------------

def _kenar_y(kenar, x):
    x0, y0, x1, y1 = kenar[:4]
    if x == x0:
        return y0
    if x == x1:
        return y1
    return y0 + (y1 - y0) * ((x - x0) / (x1 - x0))


def dilimle(halka_a, halka_b):
    """Trapezoids of (A and B, A only, B only) as (x0, x1, alt0, alt1, ust0, ust1).

    Inside a slab no edge starts, ends or crosses an edge of the other ring, so sorting the
    edges that span it by their height at mid-slab orders them over the whole slab; going
    up, an edge of ring k switches "inside k" (even-odd rule of a simple ring).
    """
    kenarlar = []
    for kimlik, halka in ((0, halka_a), (1, halka_b)):
        for i in range(len(halka)):
            (x0, y0), (x1, y1) = halka[i], halka[(i + 1) % len(halka)]
            if x0 == x1:
                continue                      # a vertical edge bounds slabs; it spans none
            if x0 > x1:
                x0, y0, x1, y1 = x1, y1, x0, y0
            kenarlar.append((x0, y0, x1, y1, kimlik))
    kenarlar.sort()
    olaylar = {p[0] for halka in (halka_a, halka_b) for p in halka}
    ilk = [k for k in kenarlar if k[4] == 0]
    ikinci = [k for k in kenarlar if k[4] == 1]
    baslangiclar = [k[0] for k in ikinci]
    for a in ilk:
        for b in ikinci[:bisect_left(baslangiclar, a[2])]:        # edges of B that start before a ends
            sol, sag = max(a[0], b[0]), min(a[2], b[2])
            if not sol < sag:
                continue
            fark_sol = _kenar_y(a, sol) - _kenar_y(b, sol)
            fark_sag = _kenar_y(a, sag) - _kenar_y(b, sag)
            if (fark_sol > 0.0 > fark_sag) or (fark_sol < 0.0 < fark_sag):
                x = sol + (sag - sol) * (fark_sol / (fark_sol - fark_sag))
                if sol < x < sag:
                    olaylar.add(x)
    xs = sorted(olaylar)
    ortak, yalniz_a, yalniz_b = [], [], []
    aktif, sira = [], 0
    for x0, x1 in zip(xs, xs[1:]):
        while sira < len(kenarlar) and kenarlar[sira][0] <= x0:
            aktif.append(kenarlar[sira])
            sira += 1
        aktif = [k for k in aktif if k[2] >= x1]                   # the edges that span this slab
        orta = x0 + (x1 - x0) / 2.0
        gecen = sorted((_kenar_y(k, orta), k[4], _kenar_y(k, x0), _kenar_y(k, x1)) for k in aktif)
        ic = [False, False]
        for alt, ust in zip(gecen, gecen[1:]):
            ic[alt[1]] = not ic[alt[1]]
            if ust[0] > alt[0] and (ic[0] or ic[1]):
                hedef = ortak if ic[0] and ic[1] else yalniz_a if ic[0] else yalniz_b
                hedef.append((x0, x1, alt[2], alt[3], ust[2], ust[3]))
    return ortak, yalniz_a, yalniz_b


def _yamuk_alani(y):
    x0, x1, a0, a1, u0, u1 = y
    return (max(u0 - a0, 0.0) + max(u1 - a1, 0.0)) / 2.0 * (x1 - x0)


def _yamuk_merkezi(y):
    x0, x1, a0, a1, u0, u1 = y
    h0, h1 = max(u0 - a0, 0.0), max(u1 - a1, 0.0)
    t = (h0 + 2.0 * h1) / (3.0 * (h0 + h1)) if h0 + h1 > 0.0 else 0.5
    return x0 + (x1 - x0) * t, ((a0 + (a1 - a0) * t) + (u0 + (u1 - u0) * t)) / 2.0


def _en_uzun_dusey_kiris(yamuklar):
    """Longest vertical chord of a set of trapezoids (each is one maximal vertical run)."""
    return max((max(u0 - a0, u1 - a1) for _x0, _x1, a0, a1, u0, u1 in yamuklar), default=0.0)


# --- points equidistant from boundary features -----------------------------------------------

def _ozellikler(halka, dis=False):
    """Boundary features of a simple ring as seen from one side.

    From inside (``dis`` False): the edge lines (nx, ny, c) with the inward unit normal
    (n.p - c is the distance of an inside point from the line) and the re-entrant corners,
    which are the only corners that can be the nearest boundary point of an inside point.
    From outside: the same lines with the outward normal, and the convex corners.
    """
    yon = 1.0 if _isaretli_alan(halka) > 0 else -1.0
    taraf = -1.0 if dis else 1.0
    dogrular, noktalar = [], []
    for i in range(len(halka)):
        (px, py), (ax, ay), (bx, by) = halka[i - 1], halka[i], halka[(i + 1) % len(halka)]
        boy = math.hypot(bx - ax, by - ay)
        if boy > 0.0:
            nx, ny = -taraf * yon * (by - ay) / boy, taraf * yon * (bx - ax) / boy
            dogrular.append((nx, ny, nx * ax + ny * ay))
        if taraf * yon * ((ax - px) * (by - ay) - (ay - py) * (bx - ax)) < 0.0:
            noktalar.append((ax, ay, 0.0, 1.0))
    return dogrular, noktalar


def _ikinci_derece(a, b, c):
    if abs(a) < 1e-14 * max(1.0, abs(b), abs(c)):
        return [-c / b] if b != 0.0 else []
    ayirac = b * b - 4.0 * a * c
    if ayirac < 0.0:
        return []
    kok = math.sqrt(ayirac)
    q = -(b + (kok if b >= 0.0 else -kok)) / 2.0          # the stable pair of roots
    return [q / a] + ([c / q] if q != 0.0 else [])


def _dogru_uzeri_es_uzak(ex, ey, k, ra, rbx, rby, nokta):
    """Points p on the line e.p = k, on which the radius is r = ra + rb.p, that are at
    distance r from a point feature (qx, qy, R, s): |p - q| = R + s r."""
    boy2 = ex * ex + ey * ey
    if boy2 < 1e-24:
        return
    p0x, p0y = ex * k / boy2, ey * k / boy2
    dx, dy = -ey, ex
    r0, rd = ra + rbx * p0x + rby * p0y, rbx * dx + rby * dy
    qx, qy, yaricap, isaret = nokta
    fx, fy = p0x - qx, p0y - qy
    u0, ud = yaricap + isaret * r0, isaret * rd
    for t in _ikinci_derece(dx * dx + dy * dy - ud * ud, 2.0 * (fx * dx + fy * dy - u0 * ud),
                            fx * fx + fy * fy - u0 * u0):
        yield p0x + t * dx, p0y + t * dy


def _es_uzak_noktalar(dogrular, noktasal):
    """Points at one distance r from three boundary features.

    ``dogrular``: (nx, ny, c), at distance r means n.p - c = r. ``noktasal``: (qx, qy, R, s),
    at distance r means |p - q| = R + s r: a corner is (q, 0, +1), a circle the disc must
    stay inside is (centre, radius, -1). The widest disc of a region bounded by such
    features is centred at one of these points (a vertex of its medial axis). Two of the
    three conditions always leave a straight line of centres on which r is linear, so the
    third is a quadratic in one unknown. The systems are solved after squaring, so points
    that are not real solutions can come out too: the caller measures every point with the
    true distance and keeps the best.

    A circle adds cases with fewer contacts, because the distance to its rim falls off in
    every direction from its centre: the centre itself (the disc is the circle), and the
    disc held between the rim and one line or one corner, touching them at opposite ends of
    a diameter. Straight features have no such case: a disc held between two of them can
    always slide along them until it meets a third.
    """
    koseler = [q for q in noktasal if q[3] > 0.0]
    daireler = [q for q in noktasal if q[3] < 0.0]
    for (a1, b1, c1), (a2, b2, c2), (a3, b3, c3) in combinations(dogrular, 3):
        # a x + b y - r = c for the three lines; Cramer's rule.
        det = a1 * (b3 - b2) - b1 * (a3 - a2) - (a2 * b3 - a3 * b2)
        if abs(det) < 1e-12:
            continue
        yield ((c1 * (b3 - b2) - b1 * (c3 - c2) - (c2 * b3 - c3 * b2)) / det,
               (a1 * (c3 - c2) - c1 * (a3 - a2) - (a2 * c3 - a3 * c2)) / det)
    if not noktasal:
        return
    for (a1, b1, c1), (a2, b2, c2) in combinations(dogrular, 2):
        # Equal distance to both lines: (n1 - n2).p = c1 - c2, and r = n1.p - c1.
        for nokta in noktasal:
            yield from _dogru_uzeri_es_uzak(a1 - a2, b1 - b2, c1 - c2, -c1, a1, b1, nokta)
    for q1, q2 in combinations(koseler, 2):
        # Equal distance to both corners: the perpendicular bisector (q2 - q1).p = (|q2|^2 - |q1|^2) / 2.
        ex, ey = q2[0] - q1[0], q2[1] - q1[1]
        k = ((q2[0] * q2[0] + q2[1] * q2[1]) - (q1[0] * q1[0] + q1[1] * q1[1])) / 2.0
        for a1, b1, c1 in dogrular:
            yield from _dogru_uzeri_es_uzak(ex, ey, k, -c1, a1, b1, q1)
    for (ax, ay, _ra, _sa), (bx, by, _rb, _sb), (cx, cy, _rc, _sc) in combinations(koseler, 3):
        d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-18:
            continue
        ka, kb_, kc = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
        yield ((ka * (by - cy) + kb_ * (cy - ay) + kc * (ay - by)) / d,
               (ka * (cx - bx) + kb_ * (ax - cx) + kc * (bx - ax)) / d)
    for mx, my, yaricap, _s in daireler:
        yield mx, my
        for a1, b1, c1 in dogrular:
            # Between the rim and a line: p = m + s n with n.p - c = R - s.
            adim = (yaricap + c1 - (a1 * mx + b1 * my)) / 2.0
            yield mx + adim * a1, my + adim * b1
        # A disc that touches the rim from inside and a corner q has |p - m| = R - r and
        # |p - q| = r; subtracting the squares leaves r = alfa + beta.p.
        dogrusal = []
        for q in koseler:
            uzak = math.hypot(q[0] - mx, q[1] - my)
            if uzak > 0.0:
                # Between the rim and the corner, on the far side of the centre.
                adim = (yaricap - uzak) / 2.0
                yield mx - adim * (q[0] - mx) / uzak, my - adim * (q[1] - my) / uzak
            alfa = (yaricap * yaricap + q[0] * q[0] + q[1] * q[1] - mx * mx - my * my) / (2.0 * yaricap)
            dogrusal.append((q, alfa, -(q[0] - mx) / yaricap, -(q[1] - my) / yaricap))
        for q, alfa, betax, betay in dogrusal:
            for a1, b1, c1 in dogrular:
                yield from _dogru_uzeri_es_uzak(a1 - betax, b1 - betay, c1 + alfa, -c1, a1, b1, q)
        for (q1, alfa1, b1x, b1y), (_q2, alfa2, b2x, b2y) in combinations(dogrusal, 2):
            yield from _dogru_uzeri_es_uzak(b1x - b2x, b1y - b2y, alfa2 - alfa1, alfa1, b1x, b1y, q1)


def _parca_uzeri_es_uzak(ax, ay, bx, by, dogrular, koseler):
    """Points strictly inside segment a-b that are at one distance from two features."""
    dx, dy = bx - ax, by - ay
    for (a1, b1, c1), (a2, b2, c2) in combinations(dogrular, 2):
        payda = (a1 - a2) * dx + (b1 - b2) * dy
        if payda != 0.0:
            t = ((c1 - c2) - (a1 - a2) * ax - (b1 - b2) * ay) / payda
            if 0.0 < t < 1.0:
                yield ax + t * dx, ay + t * dy
    for a1, b1, c1 in dogrular:
        r0, rd = a1 * ax + b1 * ay - c1, a1 * dx + b1 * dy
        for qx, qy, _r, _s in koseler:
            fx, fy = ax - qx, ay - qy
            for t in _ikinci_derece(dx * dx + dy * dy - rd * rd, 2.0 * (fx * dx + fy * dy - r0 * rd),
                                    fx * fx + fy * fy - r0 * r0):
                if 0.0 < t < 1.0:
                    yield ax + t * dx, ay + t * dy
    for (q1x, q1y, _r1, _s1), (q2x, q2y, _r2, _s2) in combinations(koseler, 2):
        ex, ey = q2x - q1x, q2y - q1y
        payda = 2.0 * (dx * ex + dy * ey)
        if payda != 0.0:
            t = ((q2x * q2x + q2y * q2y) - (q1x * q1x + q1y * q1y) - 2.0 * (ax * ex + ay * ey)) / payda
            if 0.0 < t < 1.0:
                yield ax + t * dx, ay + t * dy


# --- the widest disc in the common region ----------------------------------------------------

def _arama_ic_yaricap(adaylar, aciklik, egimler=None):
    """Climb the clearance function from the candidates; returns (clearance, point).

    A disc of radius ``aciklik(p)`` around p meets no boundary, so a step shorter than that
    stays in the same region: every value returned is the radius of a disc that really fits.
    Where no compass direction gains (a ridge between two boundary features can be narrower
    than the compass), the step is tried along the sum of the directions away from the
    features that are about as near as the nearest: on a ridge that is the ridge.
    """
    en_iyi = None
    yonler = [(math.cos(k * math.pi / 8.0), math.sin(k * math.pi / 8.0)) for k in range(16)]
    for p in adaylar:
        deger = aciklik(p)
        if not deger > 0.0:
            continue
        adim = deger / 2.0
        for _ in range(240):
            if adim <= deger * 1e-7:
                break
            ilerledi = False
            for dx, dy in yonler:
                q = (p[0] + dx * adim, p[1] + dy * adim)
                yeni = aciklik(q)
                if yeni > deger * (1.0 + 1e-12):
                    p, deger, ilerledi = q, yeni, True
                    break
            if not ilerledi and egimler is not None:
                gx = gy = 0.0
                for ex, ey in egimler(p, deger + adim):
                    gx, gy = gx + ex, gy + ey
                boy = math.hypot(gx, gy)
                if boy > 1e-9:
                    q = (p[0] + gx / boy * adim, p[1] + gy / boy * adim)
                    yeni = aciklik(q)
                    if yeni > deger * (1.0 + 1e-12):
                        p, deger, ilerledi = q, yeni, True
            if ilerledi:
                adim = min(adim * 2.0, deger / 2.0)
            else:
                adim /= 2.0
        if en_iyi is None or deger > en_iyi[0]:
            en_iyi = (deger, p)
    return en_iyi


def _en_genis_disk(bolgeler, yamuklar):
    """(diameter of the widest disc found in the common region, exact?, its centre).

    ``bolgeler``: one or two (ring, circle) entries; ``circle`` is (cx, cy, r) when that
    region is a circle, and its ring is then only the inscribed polygon used for the slabs:
    distances are taken from the circle itself. ``yamuklar``: trapezoids of the common
    region, the starting points of the search when the enumeration is not complete.
    """
    def icinde(p):
        for halka, daire in bolgeler:
            if daire:
                if not math.hypot(p[0] - daire[0], p[1] - daire[1]) < daire[2]:
                    return False
            elif not _icinde(p, halka):
                return False
        return True

    olcerler = [None if daire else _SinirOlcer(halka) for halka, daire in bolgeler]

    def aciklik(p):
        return min(abs(daire[2] - math.hypot(p[0] - daire[0], p[1] - daire[1])) if daire else olcer(p)
                   for (_halka, daire), olcer in zip(bolgeler, olcerler))

    def egimler(p, sinir):
        sonuc = []
        for (_halka, daire), olcer in zip(bolgeler, olcerler):
            if daire:
                uzak = math.hypot(p[0] - daire[0], p[1] - daire[1])
                if uzak > 0.0 and daire[2] - uzak <= sinir:
                    sonuc.append(((daire[0] - p[0]) / uzak, (daire[1] - p[1]) / uzak))
            else:
                sonuc.extend(olcer.egimler(p, sinir))
        return sonuc

    dogrular, noktasal, tam = [], [], True
    for halka, daire in bolgeler:
        if daire:
            noktasal.append((daire[0], daire[1], daire[2], -1.0))
        else:
            d, t = _ozellikler(halka)
            dogrular += d
            noktasal += t
    en_iyi = None
    if len(dogrular) + len(noktasal) <= _KESIN_OZELLIK_SINIRI:
        for p in _es_uzak_noktalar(dogrular, noktasal):
            if math.isfinite(p[0]) and math.isfinite(p[1]) and icinde(p):
                deger = aciklik(p)
                if en_iyi is None or deger > en_iyi[0]:
                    en_iyi = (deger, p)
    else:
        tam = False
    if en_iyi is None:
        tam = False                     # nothing enumerated lies in the region: search instead
    if not tam:
        buyukler = sorted(yamuklar, key=_yamuk_alani, reverse=True)[:3]
        adaylar = [_yamuk_merkezi(y) for y in buyukler]
        toplam = sum(_yamuk_alani(y) for y in yamuklar)
        if toplam > 0.0:
            gx = sum(_yamuk_merkezi(y)[0] * _yamuk_alani(y) for y in yamuklar) / toplam
            gy = sum(_yamuk_merkezi(y)[1] * _yamuk_alani(y) for y in yamuklar) / toplam
            adaylar.insert(0, (gx, gy))
        adaylar = [p for p in adaylar if icinde(p)]
        if en_iyi is not None:
            adaylar.insert(0, en_iyi[1])
        bulunan = _arama_ic_yaricap(adaylar, aciklik, egimler)
        if bulunan is not None and (en_iyi is None or bulunan[0] > en_iyi[0]):
            en_iyi = bulunan
    if en_iyi is None:
        return 0.0, False, None
    return 2.0 * en_iyi[0], tam, en_iyi[1]


def _tek_halka_yamuklari(halka):
    """Trapezoids of one simple ring (the same slab walk as ``dilimle``, for one ring)."""
    kenarlar = []
    for i in range(len(halka)):
        (x0, y0), (x1, y1) = halka[i], halka[(i + 1) % len(halka)]
        if x0 == x1:
            continue
        if x0 > x1:
            x0, y0, x1, y1 = x1, y1, x0, y0
        kenarlar.append((x0, y0, x1, y1))
    kenarlar.sort()
    xs = sorted({p[0] for p in halka})
    yamuklar = []
    aktif, sira = [], 0
    for x0, x1 in zip(xs, xs[1:]):
        while sira < len(kenarlar) and kenarlar[sira][0] <= x0:
            aktif.append(kenarlar[sira])
            sira += 1
        aktif = [k for k in aktif if k[2] >= x1]
        orta = x0 + (x1 - x0) / 2.0
        gecen = sorted((_kenar_y(k, orta), _kenar_y(k, x0), _kenar_y(k, x1)) for k in aktif)
        for alt, ust in zip(gecen[0::2], gecen[1::2]):
            if ust[0] > alt[0]:
                yamuklar.append((x0, x1, alt[1], alt[2], ust[1], ust[2]))
    return yamuklar


def bolge_kalinligi(bolge: Bolge):
    """(diameter of the widest disc that fits in one region, exact?): its thickness. When not
    exact it is the diameter of a disc that was really placed, a lower bound."""
    if bolge.tur == "DAIRE":
        return 2.0 * bolge.daire[2], True
    ox, oy = (bolge.kutu[0] + bolge.kutu[2]) / 2.0, (bolge.kutu[1] + bolge.kutu[3]) / 2.0
    halka = [(x - ox, y - oy) for x, y in bolge.noktalar]
    cap, kesin, _merkez = _en_genis_disk([(halka, None)], _tek_halka_yamuklari(halka))
    return cap, kesin and not bolge.yaklasik


# --- how far one outline reaches outside the other -------------------------------------------

def _isaretli_uzaklik(p, halka):
    """Distance of p to a ring's boundary: negative inside."""
    uzaklik = _halka_siniri_uzakligi(p, halka)
    return -uzaklik if _icinde(p, halka) else uzaklik


def _tasma(halka_a, halka_b, yalniz_a, daire_a=None, daire_b=None):
    """(largest distance found from a point of A to B, exact?, proven upper bound or None)."""
    if daire_b:
        # B is a disc (convex): the farthest point of A is a corner, or A's own rim.
        if daire_a:
            deger = max(0.0, math.hypot(daire_a[0] - daire_b[0], daire_a[1] - daire_b[1]) + daire_a[2] - daire_b[2])
        else:
            deger = max(0.0, max(math.hypot(x - daire_b[0], y - daire_b[1]) for x, y in halka_a) - daire_b[2])
        return deger, True, deger
    disbukey = _disbukey(halka_b)
    if daire_a:
        # A disc of radius R whose centre is d from B (d < 0: inside, |d| from the boundary):
        # no point of it is farther from B than R + d, and for a convex B one point is.
        ust = max(0.0, daire_a[2] + _isaretli_uzaklik(daire_a[:2], halka_b))
        if disbukey:
            return ust, True, ust
    elif disbukey:
        deger = max((_halka_siniri_uzakligi(p, halka_b) for p in halka_a if not _icinde(p, halka_b)), default=0.0)
        return deger, True, deger
    else:
        ust = None
    adaylar = list(halka_a)
    kesin = False
    if not daire_a and len(halka_a) <= _KESIN_OZELLIK_SINIRI:
        dogrular, koseler = _ozellikler(halka_b, dis=True)
        if len(dogrular) + len(koseler) <= _KESIN_OZELLIK_SINIRI:
            # Outside B the distance to B is, piece by piece, the distance to one edge or one
            # convex corner: a convex function on each piece. Its maximum over A is therefore
            # at a corner of A, where an edge of A leaves one piece for another, or where
            # three pieces meet inside A.
            kesin = True
            for i in range(len(halka_a)):
                adaylar.extend(_parca_uzeri_es_uzak(*halka_a[i], *halka_a[(i + 1) % len(halka_a)], dogrular, koseler))
            adaylar.extend(p for p in _es_uzak_noktalar(dogrular, koseler)
                           if math.isfinite(p[0]) and math.isfinite(p[1]) and _icinde(p, halka_a))
    if not kesin:
        adaylar += [((halka_a[i][0] + halka_a[(i + 1) % len(halka_a)][0]) / 2.0,
                     (halka_a[i][1] + halka_a[(i + 1) % len(halka_a)][1]) / 2.0) for i in range(len(halka_a))]
        adaylar += [_yamuk_merkezi(y) for y in sorted(yalniz_a, key=_yamuk_alani, reverse=True)[:8]]
    en_cok = 0.0
    for p in adaylar:
        if not _icinde(p, halka_b):
            en_cok = max(en_cok, _halka_siniri_uzakligi(p, halka_b))
    if kesin:
        ust = en_cok
    return en_cok, kesin, ust


# --- same section? ---------------------------------------------------------------------------

def _agirlik_merkezi(halka):
    ox, oy = halka[0]
    a2 = sx = sy = 0.0
    for i in range(len(halka)):
        x0, y0 = halka[i][0] - ox, halka[i][1] - oy
        x1, y1 = halka[(i + 1) % len(halka)][0] - ox, halka[(i + 1) % len(halka)][1] - oy
        c = x0 * y1 - x1 * y0
        a2 += c
        sx += (x0 + x1) * c
        sy += (y0 + y1) * c
    return (ox + sx / (3.0 * a2), oy + sy / (3.0 * a2)) if a2 != 0.0 else (ox, oy)


def _koseler(halka):
    """Corners only, counter-clockwise: a vertex on the straight line between its neighbours
    is not a corner."""
    n = len(halka)
    boy = max(math.dist(halka[0], p) for p in halka)
    sonuc = []
    for i in range(n):
        ax, ay = halka[i - 1]
        bx, by = halka[i]
        cx, cy = halka[(i + 1) % n]
        # Distance of b from line ac, against the ring's size (noise only, 1e-9).
        taban = math.hypot(cx - ax, cy - ay)
        sapma = abs((cx - ax) * (by - ay) - (cy - ay) * (bx - ax)) / taban if taban > 0.0 else math.inf
        ic_carpim = (bx - ax) * (cx - bx) + (by - ay) * (cy - by)
        if sapma > boy * 1e-9 or ic_carpim < 0.0:
            sonuc.append((bx, by))
    if len(sonuc) >= 3 and _isaretli_alan(sonuc) < 0.0:
        sonuc.reverse()
    return sonuc


def _baslangic_adaylari(ka, kb, esik):
    """Start corners of kb worth trying against ka[0]: all of them for a moderate ring,
    otherwise those whose leaving edge is as long as ka's first edge (a rigid motion that
    keeps every corner within ``esik`` changes an edge length by at most 2 esik)."""
    n = len(ka)
    if n <= _TAM_ESLEME_KOSE:
        return range(n)
    hedef = math.dist(ka[0], ka[1])
    pay = 2.0 * esik + 1e-9 * hedef
    return [s for s in range(n) if abs(math.dist(kb[s], kb[(s + 1) % n]) - hedef) <= pay][:32]


def kesit_karsilastir(a: Bolge, b: Bolge, esik=0.0):
    """Is B the section A, placed elsewhere? Returns a dict:

    ``sekil_farki``  largest corner distance after the best rigid motion (None: not comparable)
    ``donme``        rotation of that motion in degrees, (-180, 180]
    ``aynali``       True when the mirror image of B was needed
    ``kayma``        distance between the area centroids
    ``yerinde_fark`` largest distance between matching corners where they are drawn

    Among the motions that bring every corner within ``esik`` the unmirrored one with the
    smallest rotation is reported, so a symmetric section moved without turning reads 0.
    """
    if a.tur == "DAIRE" and b.tur == "DAIRE":
        return {"sekil_farki": abs(a.daire[2] - b.daire[2]), "donme": None, "aynali": None,
                "kayma": math.dist(a.daire[:2], b.daire[:2]), "yerinde_fark": None}
    ma = a.daire[:2] if a.tur == "DAIRE" else _agirlik_merkezi(a.noktalar)
    mb = b.daire[:2] if b.tur == "DAIRE" else _agirlik_merkezi(b.noktalar)
    sonuc = {"sekil_farki": None, "donme": None, "aynali": None, "kayma": math.dist(ma, mb), "yerinde_fark": None}
    if a.tur != b.tur:
        return sonuc
    ka, kb = _koseler(a.noktalar), _koseler(b.noktalar)
    n = len(ka)
    if n != len(kb) or n < 3:
        return sonuc
    # Where they are drawn: both rings run counter-clockwise, so only the start corner varies.
    yerinde = math.inf
    for s in (range(n) if n <= _TAM_ESLEME_KOSE else
              sorted(range(n), key=lambda s: math.dist(ka[0], kb[s]))[:8]):
        en_cok = 0.0
        for i in range(n):
            en_cok = max(en_cok, math.dist(ka[i], kb[(i + s) % n]))
            if en_cok >= yerinde:
                break
        yerinde = min(yerinde, en_cok)
    sonuc["yerinde_fark"] = yerinde
    # Rigid motion: corners about their means, rotation from the least-squares fit.
    oax, oay = sum(p[0] for p in ka) / n, sum(p[1] for p in ka) / n
    obx, oby = sum(p[0] for p in kb) / n, sum(p[1] for p in kb) / n
    ca = [(x - oax, y - oay) for x, y in ka]
    duz = [(x - obx, y - oby) for x, y in kb]
    ayna = [(x, -y) for x, y in reversed(duz)]          # mirrored, counter-clockwise again
    en_iyi = None                                        # (uygun degil?, aynali, |aci|, fark, aci)
    for aynali, cb in ((False, duz), (True, ayna)):
        for s in _baslangic_adaylari(ca, cb, esik):
            sc = ss = 0.0
            for i in range(n):
                bx, by = cb[(i + s) % n]
                sc += bx * ca[i][0] + by * ca[i][1]
                ss += bx * ca[i][1] - by * ca[i][0]
            aci = math.atan2(ss, sc) if (sc or ss) else 0.0
            c, d = math.cos(aci), math.sin(aci)
            fark = 0.0
            for i in range(n):
                bx, by = cb[(i + s) % n]
                fark = max(fark, math.hypot(ca[i][0] - (c * bx - d * by), ca[i][1] - (d * bx + c * by)))
            anahtar = ((0, aynali, abs(aci), fark) if fark <= esik else (1, fark, aynali, abs(aci)))
            if en_iyi is None or anahtar < en_iyi[0]:
                en_iyi = (anahtar, fark, aci, aynali)
    if en_iyi is not None:
        sonuc.update(sekil_farki=en_iyi[1], donme=math.degrees(en_iyi[2]), aynali=en_iyi[3])
    return sonuc


# --- one pair --------------------------------------------------------------------------------

def _daire_daire(a: Bolge, b: Bolge):
    (ax, ay, ra), (bx, by, rb) = a.daire, b.daire
    d = math.hypot(bx - ax, by - ay)
    if d >= ra + rb:
        alan = 0.0
    elif d <= abs(ra - rb):
        alan = math.pi * min(ra, rb) ** 2
    else:
        alfa = math.acos(max(-1.0, min(1.0, (d * d + ra * ra - rb * rb) / (2.0 * d * ra))))
        beta = math.acos(max(-1.0, min(1.0, (d * d + rb * rb - ra * ra) / (2.0 * d * rb))))
        alan = (ra * ra * (alfa - math.sin(2.0 * alfa) / 2.0) + rb * rb * (beta - math.sin(2.0 * beta) / 2.0))
    # The widest disc in a lens lies on the line of centres between the two rims.
    derinlik = max(0.0, min(2.0 * ra, 2.0 * rb, ra + rb - d))
    return {
        "alan": alan, "derinlik": derinlik, "derinlik_ust": derinlik, "derinlik_kesin": True,
        "derinlik_merkezi": None,
        "tasma_a": max(0.0, d + ra - rb), "tasma_b": max(0.0, d + rb - ra), "tasma_kesin": True,
    }


def _daire_poligon_alani(daire, halka):
    """Exact area of a disc and a simple ring: per edge, the disc cut by triangle (centre, a, b)."""
    cx, cy, r = daire

    def dilim(ux, uy, vx, vy):
        return r * r * math.atan2(ux * vy - uy * vx, ux * vx + uy * vy) / 2.0

    toplam = 0.0
    for i in range(len(halka)):
        ax, ay = halka[i][0] - cx, halka[i][1] - cy
        bx, by = halka[(i + 1) % len(halka)][0] - cx, halka[(i + 1) % len(halka)][1] - cy
        dx, dy = bx - ax, by - ay
        qa = dx * dx + dy * dy
        if qa == 0.0:
            continue
        qb, qc = 2.0 * (ax * dx + ay * dy), ax * ax + ay * ay - r * r
        ayirac = qb * qb - 4.0 * qa * qc
        if ayirac <= 0.0:
            toplam += dilim(ax, ay, bx, by)            # the edge's line misses the circle
            continue
        kok = math.sqrt(ayirac)
        t1, t2 = (-qb - kok) / (2.0 * qa), (-qb + kok) / (2.0 * qa)
        if t2 <= 0.0 or t1 >= 1.0:
            toplam += dilim(ax, ay, bx, by)            # the edge lies outside the circle
            continue
        t1, t2 = max(t1, 0.0), min(t2, 1.0)
        p1x, p1y, p2x, p2y = ax + t1 * dx, ay + t1 * dy, ax + t2 * dx, ay + t2 * dy
        toplam += (p1x * p2y - p1y * p2x) / 2.0        # the part of the edge inside: a triangle
        if t1 > 0.0:
            toplam += dilim(ax, ay, p1x, p1y)
        if t2 < 1.0:
            toplam += dilim(p2x, p2y, bx, by)
    return abs(toplam)


def ortusme_olc(a: Bolge, b: Bolge, tolerans: float = 0.0, kalinliklar=None):
    """Measurements of one pair, or None when the regions share no area.

    ``tolerans`` does not enter any measured length. It sets how finely a circle is turned
    into a polygon for a search's starting points, and which of several equally good rigid
    motions of a symmetric section is reported. ``kalinliklar``: the two regions' own
    thicknesses when the caller already has them (``bolge_kalinligi`` values).
    """
    if not (a.kutu[0] < b.kutu[2] and b.kutu[0] < a.kutu[2] and a.kutu[1] < b.kutu[3] and b.kutu[1] < a.kutu[3]):
        return None
    tolerans = max(float(tolerans), 0.0)
    sayisal_pay = _SAYISAL_ULP * math.ulp(max(abs(v) for v in a.kutu + b.kutu))
    kesit = kesit_karsilastir(a, b, tolerans + sayisal_pay)
    yaklasiklik = 2.0 * (a.sapma + b.sapma)
    if a.tur == "DAIRE" and b.tur == "DAIRE":
        olcum = _daire_daire(a, b)
        if not olcum["alan"] > 0.0:
            return None
        olcum.update(tasma_a_ust=olcum["tasma_a"], tasma_b_ust=olcum["tasma_b"])
    else:
        # A common local origin keeps the arithmetic small on large coordinates.
        ox = (max(a.kutu[0], b.kutu[0]) + min(a.kutu[2], b.kutu[2])) / 2.0
        oy = (max(a.kutu[1], b.kutu[1]) + min(a.kutu[3], b.kutu[3])) / 2.0
        halkalar, daireler = [], []
        ince = 0.0
        for bolge in (a, b):
            if bolge.tur == "DAIRE":
                daire = (bolge.daire[0] - ox, bolge.daire[1] - oy, bolge.daire[2])
                ince = tolerans * _DAIRE_SAPMA_PAYI or daire[2] * 1e-6
                daireler.append(daire)
                halkalar.append(list(_daire_poligonu(daire, ince)))
            else:
                daireler.append(None)
                halkalar.append([(x - ox, y - oy) for x, y in bolge.noktalar])
        ha, hb = halkalar
        da, db = daireler
        ortak, yalniz_a, yalniz_b = dilimle(ha, hb)
        if da or db:
            alan = _daire_poligon_alani(da or db, hb if da else ha)
        else:
            alan = sum(_yamuk_alani(y) for y in ortak)
        if not alan > 0.0:
            return None
        derinlik, derinlik_kesin, merkez = _en_genis_disk([(ha, da), (hb, db)], ortak)
        if derinlik_kesin:
            derinlik_ust = derinlik
        else:
            # No disc is wider than the longest chord of the region in any one direction,
            # nor larger than the region. The circle's inscribed polygon is short of the
            # circle by at most the sagitta on each side.
            yatay = dilimle([(y, x) for x, y in ha], [(y, x) for x, y in hb])[0]
            derinlik_ust = min(_en_uzun_dusey_kiris(ortak) + 2.0 * ince, _en_uzun_dusey_kiris(yatay) + 2.0 * ince,
                               2.0 * math.sqrt(alan / math.pi))
            derinlik_ust = max(derinlik_ust, derinlik)
        tasma_a, kesin_a, ust_a = _tasma(ha, hb, yalniz_a, da, db)
        tasma_b, kesin_b, ust_b = _tasma(hb, ha, yalniz_b, db, da)
        # Two rings with the same corners, each within d of its partner where it is drawn,
        # lie within d of each other as regions (moving one ring onto the other along the
        # straight lines between partners never crosses a point farther than d from both).
        yerinde = kesit["yerinde_fark"]
        if yerinde is not None:
            ust_a = yerinde if ust_a is None else min(ust_a, yerinde)
            ust_b = yerinde if ust_b is None else min(ust_b, yerinde)
        duz = not (a.yaklasik or b.yaklasik)
        olcum = {
            "alan": alan, "derinlik": derinlik, "derinlik_ust": derinlik_ust, "derinlik_kesin": derinlik_kesin and duz,
            "derinlik_merkezi": (merkez[0] + ox, merkez[1] + oy) if merkez else None,
            "tasma_a": tasma_a, "tasma_b": tasma_b, "tasma_kesin": kesin_a and kesin_b and duz,
            "tasma_a_ust": None if ust_a is None else max(ust_a, tasma_a),
            "tasma_b_ust": None if ust_b is None else max(ust_b, tasma_b),
        }
    kucuk, buyuk = min(a.alan, b.alan), max(a.alan, b.alan)
    (kalin_a, kalin_a_kesin), (kalin_b, kalin_b_kesin) = kalinliklar or (bolge_kalinligi(a), bolge_kalinligi(b))
    en_ince = min(kalin_a, kalin_b)
    olcum.update(
        oran_kucuk=min(1.0, olcum["alan"] / kucuk), oran_buyuk=min(1.0, olcum["alan"] / buyuk),
        iou=min(1.0, olcum["alan"] / max(a.alan + b.alan - olcum["alan"], olcum["alan"])),
        kalinlik_a=kalin_a, kalinlik_b=kalin_b, kalinlik_kesin=kalin_a_kesin and kalin_b_kesin,
        # Depth against the thinner outline: 1 when its widest disc lies in the other outline.
        derinlik_orani=min(1.0, olcum["derinlik"] / en_ince) if en_ince > 0.0 else None,
        sekil_farki=kesit["sekil_farki"], donme=kesit["donme"], aynali=kesit["aynali"], kayma=kesit["kayma"],
        sayisal_pay=sayisal_pay, yaklasiklik_payi=yaklasiklik,
    )
    return olcum


def sinifla(olcum, tolerans):
    """Decision for a measured pair: one of ``SINIFLAR``, ``TEMAS``, ``BELIRLENEMEDI`` or
    ``COZUNURLUK_YOK``.

    Every comparison is made against ``tolerans`` plus the rounding allowance, and a value
    that is only a bound decides only when the bound is on the deciding side.
    """
    esik = float(tolerans) + olcum["sayisal_pay"]
    pay = olcum["yaklasiklik_payi"]
    if olcum["derinlik_ust"] + pay <= esik:
        # "No deeper than the tolerance" says something only if a complete copy of the
        # thinner outline would have been deeper than the tolerance (the thickness is a
        # lower bound when it is not exact, which errs towards "not decidable").
        if not min(olcum["kalinlik_a"], olcum["kalinlik_b"]) - pay > esik:
            return COZUNURLUK_YOK
        return TEMAS
    if not olcum["derinlik"] - pay > esik:
        return BELIRLENEMEDI

    def icinde(ust):
        return ust is not None and ust + pay <= esik

    ic_a, ic_b = icinde(olcum["tasma_a_ust"]), icinde(olcum["tasma_b_ust"])
    if ic_a and ic_b:
        return "AYNI_KONTUR"
    if olcum["sekil_farki"] is not None and olcum["sekil_farki"] + pay <= esik:
        return "KAYMIS_KOPYA"
    if ic_a or ic_b:
        return "IC_ICE"
    return "KISMI_ORTUSME"


# --- how many separate elements a group of overlapping outlines can stand for ----------------

def en_az_eleman(uyeler, komsu, adim_siniri=None):
    """Smallest number of separate elements the outlines ``uyeler`` can stand for.

    Two outlines that do not overlap are two elements, so the outlines of one element
    overlap pairwise: the drawings of the same element form a clique of the overlap graph
    and the number of elements is at least the smallest number of cliques the group can be
    split into (its clique partition number).  A connected group is one element only when
    every pair in it overlaps; a frame around ten columns is at least ten elements, and a
    chain A-B-C whose ends do not overlap is at least two.

    ``komsu[i]`` is the set of outlines overlapping ``i``.  Returns ``(alt, ust, kesin)``
    with ``alt <= that number <= ust``: ``alt`` is the size of a set of pairwise
    non-overlapping outlines (they are certainly separate elements), ``ust`` the size of a
    split into cliques that was really built.  When the two differ, the number is searched
    exactly (branch and bound over the maximal cliques of the lowest outline, which loses
    nothing: any split can be changed so that this clique is maximal without adding a
    clique); ``kesin`` is False only when that search ran out of steps, and the two proven
    bounds are returned as they stand.
    """
    uyeler = sorted(uyeler)
    kume = set(uyeler)
    kom = {i: (set(komsu.get(i, ())) & kume) - {i} for i in uyeler}
    n = len(uyeler)
    if n <= 1:
        return n, n, True
    if all(len(kom[i]) == n - 1 for i in uyeler):
        return 1, 1, True
    # Lower bound: a maximal set of pairwise non-overlapping outlines, fewest neighbours first.
    kalan = set(uyeler)
    alt = 0
    while kalan:
        i = min(kalan, key=lambda v: (len(kom[v] & kalan), v))
        alt += 1
        kalan -= kom[i] | {i}

    def acgozlu(dugumler):
        """Split into cliques, each grown from the outline with the fewest neighbours left."""
        kalan = set(dugumler)
        adet = 0
        while kalan:
            i = min(kalan, key=lambda v: (len(kom[v] & kalan), v))
            aday = kom[i] & kalan
            kalan.discard(i)
            while aday:
                j = max(aday, key=lambda v: (len(kom[v] & aday), -v))
                kalan.discard(j)
                aday &= kom[j]
            adet += 1
        return adet

    ust = acgozlu(uyeler)
    if alt == ust:
        return alt, ust, True
    sinir = _SAYIM_ARAMA_ADIMI if adim_siniri is None else adim_siniri
    durum = {"adim": 0, "en_iyi": ust, "tam": True}

    def en_buyuk_klikler(v, aday):
        """Maximal cliques of ``aday`` (all neighbours of v) as sets, by Bron-Kerbosch."""
        sonuc = []

        def bk(r, p, x):
            if not p and not x:
                sonuc.append(r)
                return
            pivot = max(p | x, key=lambda u: (len(kom[u] & p), -u))
            for u in sorted(p - kom[pivot]):
                bk(r | {u}, p & kom[u], x & kom[u])
                p = p - {u}
                x = x | {u}

        bk({v}, set(aday), set())
        return sonuc

    def ara(kalan, kullanilan):
        if not kalan:
            durum["en_iyi"] = min(durum["en_iyi"], kullanilan)
            return
        if kullanilan + 1 >= durum["en_iyi"] or not durum["tam"]:
            return
        durum["adim"] += 1
        if durum["adim"] > sinir:
            durum["tam"] = False
            return
        v = min(kalan)
        for klik in sorted(en_buyuk_klikler(v, kom[v] & kalan), key=lambda k: (-len(k), sorted(k))):
            ara(kalan - klik, kullanilan + 1)
            if durum["en_iyi"] <= alt:
                return

    try:
        ara(frozenset(uyeler), 0)
    except RecursionError:
        # A group too deep for the search keeps its proven bounds, like one that ran out of steps.
        durum["tam"] = False
    if durum["tam"]:
        return durum["en_iyi"], durum["en_iyi"], True
    return alt, durum["en_iyi"], False


# --- every pair of a drawing -----------------------------------------------------------------

def _kutu_ciftleri(kutular, iptal_kontrol=None):
    """Index pairs (i < j) of boxes that share area: a sweep over x with the open boxes kept
    sorted by nothing more than insertion, so the cost is the number of x-overlapping pairs."""
    sirali = sorted(kutular, key=lambda item: item[1][0])
    acik = []
    for sira, (i, kutu) in enumerate(sirali):
        if iptal_kontrol is not None and sira % 512 == 0:
            iptal_kontrol()
        acik = [(j, diger) for j, diger in acik if diger[2] > kutu[0]]
        for j, diger in acik:
            if kutu[1] < diger[3] and diger[1] < kutu[3] and kutu[0] < diger[2] and diger[0] < kutu[2]:
                yield (i, j) if i < j else (j, i)
        acik.append((i, kutu))


def ortusme_denetimi(elemanlar, tolerans, iptal_kontrol=None):
    """Measure every pair of ``elemanlar`` whose boxes share area.

    ``elemanlar``: sequence of dicts with ``bolge`` (a ``Bolge`` or None when the outline
    is not verified) and ``kutu``; any other keys are the caller's. Returns a dict with

    ``ciftler``      findings: index pair, class and measurements
    ``temaslar``     pairs that share area no deeper than the tolerance: index pair and the
                     depth that was measured (not findings; kept so that every pair that
                     shares area is in exactly one of the three lists)
    ``olculemeyen``  pairs that may overlap but could not be decided, with the reason
    ``gruplar``      connected groups of the findings, each a sorted index list
    ``grup_sayimi``  per group ``(alt, ust, kesin)`` of ``en_az_eleman``
    ``sayim``        the number of candidates and the interval of physically separate
                     elements they can stand for: outlines that overlap pairwise may be one
                     element drawn more than once, outlines that do not overlap are separate
                     (``en_az`` is proven; ``en_az_kesin`` says whether it is also the
                     smallest value that reading allows, ``en_az_ust`` bounds it otherwise)
    """
    tolerans = float(tolerans)
    kutular = []
    for i, eleman in enumerate(elemanlar):
        kutu = eleman.get("kutu") or (eleman["bolge"].kutu if eleman.get("bolge") else None)
        try:
            kutu = tuple(float(v) for v in kutu)
        except (TypeError, ValueError):
            kutu = None
        if kutu and len(kutu) == 4 and all(math.isfinite(v) for v in kutu) and kutu[2] >= kutu[0] and kutu[3] >= kutu[1]:
            kutular.append((i, kutu))
    ciftler, olculemeyen, temaslar = [], [], []
    kalinlik_onbellegi = {}

    def kalinlik(i):
        if i not in kalinlik_onbellegi:
            kalinlik_onbellegi[i] = bolge_kalinligi(elemanlar[i]["bolge"])
        return kalinlik_onbellegi[i]

    for sira, (i, j) in enumerate(sorted(_kutu_ciftleri(kutular, iptal_kontrol))):
        if iptal_kontrol is not None and sira % 64 == 0:
            iptal_kontrol()
        a, b = elemanlar[i].get("bolge"), elemanlar[j].get("bolge")
        if a is None or b is None:
            olculemeyen.append({"a": i, "b": j, "neden": KONTUR_YOK})
            continue
        ka, kb = a.kutu, b.kutu
        if not (ka[0] < kb[2] and kb[0] < ka[2] and ka[1] < kb[3] and kb[1] < ka[3]):
            continue
        olcum = ortusme_olc(a, b, tolerans, (kalinlik(i), kalinlik(j)))
        if olcum is None:
            continue
        sinif = sinifla(olcum, tolerans)
        if sinif == TEMAS:
            temaslar.append({"a": i, "b": j, "alan": olcum["alan"], "derinlik": olcum["derinlik"],
                             "derinlik_ust": olcum["derinlik_ust"]})
        elif sinif in KARARSIZLAR:
            olculemeyen.append({"a": i, "b": j, "neden": sinif, **olcum})
        else:
            ciftler.append({"a": i, "b": j, "sinif": sinif, **olcum})
    # Connected groups of the overlap graph.
    ust = {}

    def kok(x):
        while ust.setdefault(x, x) != x:
            ust[x] = ust[ust[x]]
            x = ust[x]
        return x

    for cift in ciftler:
        ra, rb = kok(cift["a"]), kok(cift["b"])
        if ra != rb:
            ust[max(ra, rb)] = min(ra, rb)
    gruplar = {}
    for x in list(ust):
        gruplar.setdefault(kok(x), []).append(x)
    gruplar = sorted(sorted(g) for g in gruplar.values())
    komsu = {}
    for cift in ciftler:
        komsu.setdefault(cift["a"], set()).add(cift["b"])
        komsu.setdefault(cift["b"], set()).add(cift["a"])
    grup_sayimi = []
    for grup in gruplar:
        if iptal_kontrol is not None:
            iptal_kontrol()
        grup_sayimi.append(en_az_eleman(grup, komsu))
    aday = len(elemanlar)
    ortusen = sum(len(g) for g in gruplar)
    return {
        "tolerans_ham": tolerans,
        "incelenen_eleman": aday,
        "konturu_dogrulanmayan": sum(1 for e in elemanlar if e.get("bolge") is None),
        "ciftler": ciftler,
        "gruplar": gruplar,
        "grup_sayimi": grup_sayimi,
        "tolerans_ici_temas": len(temaslar),
        "temaslar": temaslar,
        "olculemeyen": olculemeyen,
        "sinif_sayilari": {s: sum(1 for c in ciftler if c["sinif"] == s) for s in SINIFLAR},
        # A group is at least as many elements as the cliques it must be split into and at
        # most as many as its candidates; an outline outside every group is one element.
        "sayim": {"aday": aday, "en_az": aday - ortusen + sum(alt for alt, _ust, _kesin in grup_sayimi),
                  "en_az_ust": aday - ortusen + sum(ust for _alt, ust, _kesin in grup_sayimi),
                  "en_az_kesin": all(kesin for _alt, _ust, kesin in grup_sayimi),
                  "en_cok": aday, "ortusen_eleman": ortusen, "grup": len(gruplar)},
    }


# --- the engine's vertical elements ----------------------------------------------------------

def dusey_eleman_bolgesi(kaynak, sapma):
    """Region of a column or wall candidate from its measured outline, or None.

    Only a verified outline is used: straight corners, a circle, or arcs (turned into chords
    whose sagitta is <= sapma). A candidate known by its bounding box alone has no region:
    its overlaps are reported as not measurable, never guessed from the box.
    """
    if getattr(kaynak, "tur", "") == "LINE_PAIR" or getattr(kaynak, "geometri_dogrulandi", True) is False:
        return None
    # An outline with arcs is its arcs: the straight-vertex polygon of the same vertices is
    # a different (smaller or larger) region, so the arc record is read first.
    yayli = getattr(kaynak, "yayli_kontur", None) or ()
    if len(yayli) >= 2:
        return yayli_bolge(yayli, sapma)
    noktalar = getattr(kaynak, "geometri_noktalari", None) or ()
    if len(noktalar) >= 3:
        return poligon_bolgesi(noktalar)
    daire = getattr(kaynak, "daire_wcs", None)
    if daire:
        try:
            (cx, cy), r = daire
        except (TypeError, ValueError):
            return None
        return daire_bolgesi(cx, cy, r)
    return None


def dusey_ortusme_raporu(dikey_geometrileri, tolerans, iptal_kontrol=None):
    """Overlap record of the report: ``dikey_geometrileri`` is [(record, source object)].

    The record list is not changed. Pairs name their elements by ``sira`` (index in the
    report's vertical-element list) and repeat handle, layer and class for the reader.
    """
    sapma = float(tolerans) * _DAIRE_SAPMA_PAYI
    elemanlar = [{"bolge": dusey_eleman_bolgesi(kaynak, sapma), "kutu": getattr(kaynak, "kutu", None)}
                 for _kayit, kaynak in dikey_geometrileri]
    sonuc = ortusme_denetimi(elemanlar, tolerans, iptal_kontrol=iptal_kontrol)

    def kimlik(i):
        kayit, kaynak = dikey_geometrileri[i]
        bolge = elemanlar[i]["bolge"]
        return {"sira": i, "handle": kayit.get("handle", ""), "analiz_handle": kayit.get("analiz_handle", ""),
                "kaynak_handleleri": list(kayit.get("kaynak_handleleri") or ()),
                "katman": kayit.get("katman", ""), "sinif": kayit.get("sinif", ""),
                "geometri_turu": kayit.get("geometri_turu", getattr(kaynak, "tur", "")),
                "merkez": list(kayit.get("merkez") or ()), "alan": bolge.alan if bolge else None,
                "kontur": (bolge.tur + ("_YAYLI" if bolge.yaklasik else "")) if bolge else "DOGRULANMADI"}

    def kisa_kimlik(i):
        kayit = dikey_geometrileri[i][0]
        return {"sira": i, "handle": kayit.get("handle", ""), "katman": kayit.get("katman", "")}

    izl = _iz.etkin()
    if izl is not None:
        # One record per pair that shares area or could not be measured: what was measured,
        # against which threshold, and what was decided. Recording changes nothing.
        esik = {"tolerans": sonuc["tolerans_ham"]}
        for karar, liste in (("bulgu", sonuc["ciftler"]), ("temas", sonuc["temaslar"]),
                             ("karar_yok", sonuc["olculemeyen"])):
            for c in liste:
                ka, kb = dikey_geometrileri[c["a"]][0], dikey_geometrileri[c["b"]][0]
                izl.kaydet("ortusme", "cift", karar,
                           handles=(ka.get("handle", ""), kb.get("handle", ""),
                                    *(ka.get("kaynak_handleleri") or ()), *(kb.get("kaynak_handleleri") or ())),
                           noktalar=tuple(m for m in (ka.get("merkez"), kb.get("merkez")) if m),
                           kosul="derinlik > tolerans + sayisal_pay (ortak alana sığan en geniş dairenin çapı)",
                           olculen={k: c.get(k) for k in ("alan", "derinlik", "derinlik_ust", "tasma_a_ust",
                                                          "tasma_b_ust", "sekil_farki", "kalinlik_a", "kalinlik_b",
                                                          "sayisal_pay", "yaklasiklik_payi") if k in c},
                           esik=esik, neden=c.get("sinif") or c.get("neden") or TEMAS)

    def cift(kayit):
        a, b = kayit["a"], kayit["b"]
        return {**{k: v for k, v in kayit.items() if k not in ("a", "b")}, "a": kimlik(a), "b": kimlik(b),
                "ayni_katman": dikey_geometrileri[a][0].get("katman", "").casefold()
                == dikey_geometrileri[b][0].get("katman", "").casefold()}

    grup_no = {i: no for no, grup in enumerate(sonuc["gruplar"], 1) for i in grup}
    gruplar = []
    for no, grup in enumerate(sonuc["gruplar"], 1):
        uye_ciftleri = [c for c in sonuc["ciftler"] if grup_no[c["a"]] == no]
        en_derin = max(uye_ciftleri, key=lambda c: (c["derinlik"], -c["a"], -c["b"]))
        konum = en_derin["derinlik_merkezi"] or dikey_geometrileri[grup[0]][0].get("merkez")
        alt, ust, kesin = sonuc["grup_sayimi"][no - 1]
        gruplar.append({
            "no": no, "eleman_adedi": len(grup), "elemanlar": [kimlik(i) for i in grup],
            "ayri_eleman_en_az": alt, "ayri_eleman_en_az_ust": ust, "ayri_eleman_en_az_kesin": kesin,
            "sinif_sayilari": {s: sum(1 for c in uye_ciftleri if c["sinif"] == s) for s in SINIFLAR},
            "yalniz_ayni_kontur": all(c["sinif"] == "AYNI_KONTUR" for c in uye_ciftleri),
            "en_buyuk_derinlik": en_derin["derinlik"], "konum": list(konum) if konum else None,
        })
    return {
        "tolerans_ham": sonuc["tolerans_ham"],
        "incelenen_eleman": sonuc["incelenen_eleman"],
        "konturu_dogrulanmayan": sonuc["konturu_dogrulanmayan"],
        "tolerans_ici_temas": sonuc["tolerans_ici_temas"],
        "sinif_sayilari": sonuc["sinif_sayilari"],
        "ciftler": [{**cift(c), "grup": grup_no[c["a"]]} for c in sonuc["ciftler"]],
        "temaslar": [{**c, "a": kisa_kimlik(c["a"]), "b": kisa_kimlik(c["b"])} for c in sonuc["temaslar"]],
        "olculemeyen": [cift(c) for c in sonuc["olculemeyen"]],
        "olculemeyen_nedenleri": {n: sum(1 for c in sonuc["olculemeyen"] if c["neden"] == n) for n in KARARSIZLAR},
        "gruplar": gruplar,
        "sayim": sonuc["sayim"],
    }


def ortusme_bulgulari(sonuc):
    """Findings for a ``dusey_ortusme_raporu`` result: one per overlap group, one for the
    count interval, one for the pairs that could not be decided. Warnings only: the lists
    of candidates and every count stay as they are."""
    bulgular = []
    for grup in sonuc["gruplar"]:
        ozet = {"grup": grup["no"], "eleman_adedi": grup["eleman_adedi"],
                "ayri_eleman_en_az": grup["ayri_eleman_en_az"],
                "ayri_eleman_en_az_kesin": grup["ayri_eleman_en_az_kesin"],
                "sinif_sayilari": {k: v for k, v in grup["sinif_sayilari"].items() if v},
                "en_buyuk_derinlik_ham": grup["en_buyuk_derinlik"],
                "ornek_handlelar": [uye["handle"] for uye in grup["elemanlar"][:5]]}
        if grup["yalniz_ayni_kontur"]:
            kod = "DIKEY_KONTUR_TEKRARI"
            mesaj = _m("Aynı düşey eleman konturu birden çok kez çizilmiş: konturlar çizim toleransı içinde "
                       "çakışıyor. Eleman silinmedi; her kontur sayımda ayrı aday olarak duruyor.")
        else:
            kod = "DIKEY_KONTUR_ORTUSUYOR"
            mesaj = _m("Düşey eleman konturları planda üst üste biniyor (kaydırılmış ya da döndürülmüş aynı "
                       "kontur, iç içe ya da kısmen örtüşen konturlar). Eleman silinmedi ya da birleştirilmedi; "
                       "her kontur sayımda ayrı aday olarak duruyor.")
        bulgular.append(Bulgu(kod, "UYARI", mesaj, konum=tuple(grup["konum"]) if grup["konum"] else None,
                              handle=grup["elemanlar"][0]["handle"], detay=ozet))
    sayim = sonuc["sayim"]
    if sonuc["gruplar"]:
        bulgular.append(Bulgu(
            "DIKEY_SAYIM_ARALIGI", "UYARI",
            _mf("{0} düşey eleman adayının {1} tanesi {2} grupta üst üste biniyor. Adaylar en az {3}, "
                "en çok {0} ayrı elemanı gösterir; sayım satırları aday sayısını verir.",
                sayim["aday"], sayim["ortusen_eleman"], sayim["grup"], sayim["en_az"]),
            detay={**sayim, "sinif_sayilari": dict(sonuc["sinif_sayilari"]), "tolerans_ham": sonuc["tolerans_ham"]},
        ))
    if sonuc["olculemeyen"]:
        nedenler = sonuc["olculemeyen_nedenleri"]
        bulgular.append(Bulgu(
            "DIKEY_ORTUSME_OLCULEMEDI", "UYARI",
            _mf("{0} düşey eleman çiftinin planda örtüşüp örtüşmediği karara bağlanamadı (konturu "
                "doğrulanmayan eleman: {1}; tolerans elemandan büyük: {2}; derinlik belirlenemedi: {3}). "
                "Bu çiftler sayım aralığına katılmadı.",
                len(sonuc["olculemeyen"]), nedenler[KONTUR_YOK], nedenler[COZUNURLUK_YOK], nedenler[BELIRLENEMEDI]),
            handle=sonuc["olculemeyen"][0]["a"]["handle"],
            detay={"nedenler": dict(nedenler), "tolerans_ham": sonuc["tolerans_ham"],
                   "ornek_ciftler": [[c["a"]["handle"], c["b"]["handle"], c["neden"]]
                                     for c in sonuc["olculemeyen"][:10]]},
        ))
    return bulgular
