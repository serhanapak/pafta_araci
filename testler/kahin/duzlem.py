"""Exact plane geometry on rationals (no pafta, no ezdxf).

Every input coordinate is converted to a ``Fraction`` exactly, so every
predicate here is decided without rounding: orientation signs, intersection
and containment are exact, distances are returned SQUARED (exact rationals);
``duzlem.mesafe`` takes the decimal square root when a length is needed.
"""
from __future__ import annotations

from fractions import Fraction

from testler.kahin.sayi import karekok, kesir

ICERIDE, DISARIDA, KISMEN = "ICERIDE", "DISARIDA", "KISMEN"
SINIRDA = "SINIRDA"


def nokta(p):
    return kesir(p[0]), kesir(p[1])


def fark(a, b):
    return a[0] - b[0], a[1] - b[1]


def capraz(u, v):
    return u[0] * v[1] - u[1] * v[0]


def nokta_carpim(u, v):
    return u[0] * v[0] + u[1] * v[1]


def yon(a, b, c) -> int:
    """Sign of the orientation of (a, b, c): +1 left turn, -1 right turn, 0 collinear."""
    a, b, c = nokta(a), nokta(b), nokta(c)
    o = capraz(fark(b, a), fark(c, a))
    return (o > 0) - (o < 0)


def uzaklik_kare(p, q) -> Fraction:
    p, q = nokta(p), nokta(q)
    d = fark(p, q)
    return nokta_carpim(d, d)


def nokta_parca_kare(p, a, b) -> Fraction:
    """Squared distance from point p to the closed segment a-b (a == b allowed).

    The nearest point is a + t (b - a) with t = ((p - a).(b - a)) / |b - a|^2
    clamped to [0, 1]: the squared distance along the segment is a convex
    quadratic in t whose minimum over [0, 1] is at the clamped vertex.
    """
    p, a, b = nokta(p), nokta(a), nokta(b)
    d = fark(b, a)
    l2 = nokta_carpim(d, d)
    if l2 == 0:
        return uzaklik_kare(p, a)
    t = nokta_carpim(fark(p, a), d) / l2
    t = min(Fraction(1), max(Fraction(0), t))
    q = (a[0] + t * d[0], a[1] + t * d[1])
    return uzaklik_kare(p, q)


def _parca_uzerinde(a, b, p) -> bool:
    """p collinear with a-b is on the closed segment."""
    return (min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


def parcalar_kesisir(a, b, c, d) -> bool:
    """Do closed segments a-b and c-d share a point? (Touching and overlap count.)"""
    a, b, c, d = nokta(a), nokta(b), nokta(c), nokta(d)
    o1, o2, o3, o4 = yon(a, b, c), yon(a, b, d), yon(c, d, a), yon(c, d, b)
    if o1 * o2 < 0 and o3 * o4 < 0:
        return True
    return ((o1 == 0 and _parca_uzerinde(a, b, c)) or (o2 == 0 and _parca_uzerinde(a, b, d))
            or (o3 == 0 and _parca_uzerinde(c, d, a)) or (o4 == 0 and _parca_uzerinde(c, d, b)))


def parca_parca_kare(a, b, c, d) -> Fraction:
    """Squared distance between closed segments: 0 if they meet, else the
    smallest of the four endpoint-to-segment distances (for two disjoint
    segments the minimum of the distance over both is attained at an
    endpoint of one of them, since the distance is convex in (s, t) and has no
    interior zero)."""
    if parcalar_kesisir(a, b, c, d):
        return Fraction(0)
    return min(nokta_parca_kare(a, c, d), nokta_parca_kare(b, c, d),
               nokta_parca_kare(c, a, b), nokta_parca_kare(d, a, b))


def dogru_kesisimi(a, b, c, d):
    """Intersection point of the infinite lines a-b and c-d, or None if parallel."""
    a, b, c, d = nokta(a), nokta(b), nokta(c), nokta(d)
    r, s = fark(b, a), fark(d, c)
    payda = capraz(r, s)
    if payda == 0:
        return None
    t = capraz(fark(c, a), s) / payda
    return a[0] + t * r[0], a[1] + t * r[1]


def aci_sinus_kare(u, v) -> Fraction:
    """sin^2 of the angle between directions u and v (exact: cross^2 / (|u|^2 |v|^2))."""
    u, v = nokta(u), nokta(v)
    n = nokta_carpim(u, u) * nokta_carpim(v, v)
    if n == 0:
        raise ValueError("sifir yon")
    return capraz(u, v) ** 2 / n


def paralel_mi(u, v, sinus_siniri) -> bool:
    """Directions u, v parallel (either sense) within |sin angle| <= sinus_siniri (exact)."""
    return aci_sinus_kare(u, v) <= kesir(sinus_siniri) ** 2


def aralik_ortusmesi(a0, a1, b0, b1) -> Fraction:
    """Length of the overlap of closed intervals [a0, a1] and [b0, b1] (ends in any order); < 0: gap."""
    a0, a1, b0, b1 = map(kesir, (a0, a1, b0, b1))
    return min(max(a0, a1), max(b0, b1)) - max(min(a0, a1), min(b0, b1))


def alan_isaretli(cokgen) -> Fraction:
    """Signed area (shoelace); > 0 counter-clockwise."""
    p = [nokta(q) for q in cokgen]
    return sum((capraz(p[i], p[(i + 1) % len(p)]) for i in range(len(p))), Fraction(0)) / 2


def yonelim(cokgen) -> int:
    a = alan_isaretli(cokgen)
    return (a > 0) - (a < 0)


def kenarlar(cokgen):
    p = [nokta(q) for q in cokgen]
    return list(zip(p, p[1:] + p[:1]))


def basit_mi(cokgen) -> bool:
    """Simple ring: no two non-adjacent edges meet, adjacent edges meet only at their shared vertex."""
    e = kenarlar(cokgen)
    n = len(e)
    if n < 3:
        return False
    for i in range(n):
        a, b = e[i]
        if a == b:
            return False
        for j in range(i + 1, n):
            c, d = e[j]
            komsu = j == i + 1 or (i == 0 and j == n - 1)
            if not komsu:
                if parcalar_kesisir(a, b, c, d):
                    return False
            else:
                # adjacent: they share one vertex; they must not overlap along a line
                ortak = b if j == i + 1 else a
                diger_i = a if ortak == b else b
                diger_j = d if ortak == c else c
                if yon(a, b, diger_j) == 0 and nokta_carpim(fark(diger_i, ortak), fark(diger_j, ortak)) > 0:
                    return False
    return True


def nokta_cokgen(p, cokgen) -> str:
    """ICERIDE / DISARIDA / SINIRDA for a point and a simple polygon, exactly.

    Boundary: the point lies on an edge (orientation 0 and within its box).
    Otherwise the crossing number of the ray to +x with the half-open rule
    (an edge counts when exactly one end is strictly above p.y), evaluated
    with an exact comparison instead of a float crossing abscissa.
    """
    p = nokta(p)
    ic = False
    for a, b in kenarlar(cokgen):
        if yon(a, b, p) == 0 and _parca_uzerinde(a, b, p):
            return SINIRDA
        if (a[1] > p[1]) != (b[1] > p[1]):
            # x of the edge at y = p.y, compared exactly
            xk = a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if p[0] < xk:
                ic = not ic
    return ICERIDE if ic else DISARIDA


def sarma_sayisi(p, cokgen) -> int:
    """Winding number (second, independent method for the self-tests)."""
    p = nokta(p)
    w = 0
    for a, b in kenarlar(cokgen):
        if a[1] <= p[1]:
            if b[1] > p[1] and yon(a, b, p) > 0:
                w += 1
        elif b[1] <= p[1] and yon(a, b, p) < 0:
            w -= 1
    return w


def parca_kutu_degiyor(a, b, kutu) -> bool:
    """Does the closed segment a-b meet the closed box (x0, y0, x1, y1)? Exact.

    Either an endpoint lies in the box, or the segment meets one of the four
    box edges (a segment entering a convex region crosses its boundary).
    """
    a, b = nokta(a), nokta(b)
    x0, y0, x1, y1 = map(kesir, kutu)
    for p in (a, b):
        if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
            return True
    koseler = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return any(parcalar_kesisir(a, b, koseler[i], koseler[(i + 1) % 4]) for i in range(4))


def kutu_kenarlari(kutu):
    x0, y0, x1, y1 = map(kesir, kutu)
    k = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return list(zip(k, k[1:] + k[:1]))


def kutu_cokgen(kutu, cokgen):
    """(class, clearance^2) of a closed box against a simple polygon, exactly.

    KISMEN: the polygon boundary meets the closed box (crossing or touching),
    so part of the box may be visible and part not; clearance 0.
    Otherwise the box lies in one face of the boundary: ICERIDE if its centre
    is inside, else DISARIDA; clearance^2 is the squared distance between the
    box and the boundary (smallest segment-segment distance between a box edge
    and a polygon edge, since neither contains a point of the other's boundary).
    A degenerate box (zero width or height) is allowed: it is a segment or a point.
    """
    x0, y0, x1, y1 = map(kesir, kutu)
    for a, b in kenarlar(cokgen):
        if parca_kutu_degiyor(a, b, (x0, y0, x1, y1)):
            return KISMEN, Fraction(0)
    merkez = ((x0 + x1) / 2, (y0 + y1) / 2)
    sinif = nokta_cokgen(merkez, cokgen)
    assert sinif != SINIRDA
    en_az = min(parca_parca_kare(a, b, c, d) for a, b in kenarlar(cokgen) for c, d in kutu_kenarlari(kutu))
    return sinif, en_az


def mesafe(kare) -> Fraction:
    """Length from a squared length (decimal Newton root, ~1e-55 relative)."""
    return Fraction(karekok(kare))
