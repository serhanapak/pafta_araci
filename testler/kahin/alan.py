"""Exact area of the common region of two simple polygons (rationals; no pafta, no ezdxf).

The method is deliberately different from ``pafta/ortusme.py``, which cuts the plane into
vertical slabs. Here each polygon is cut into triangles by ear clipping with exact
orientation tests, every triangle of one polygon is clipped by every triangle of the other
with the Sutherland-Hodgman half-plane algorithm (exact intersection points), and the areas
are added. The triangles of one triangulation have disjoint interiors, so no area is counted
twice. The triangulation checks itself: its triangle areas must add up to the polygon's.
"""
from __future__ import annotations

from fractions import Fraction

from testler.kahin.duzlem import alan_isaretli, capraz, fark, nokta, nokta_parca_kare, nokta_cokgen, DISARIDA


def _yon(a, b, c):
    return capraz(fark(b, a), fark(c, a))


def ucgenle(cokgen):
    """Triangles (counter-clockwise) of a simple polygon, by exact ear clipping."""
    p = [nokta(q) for q in cokgen]
    if alan_isaretli(p) < 0:
        p.reverse()
    hedef = alan_isaretli(p)
    ucgenler = []
    while len(p) > 3:
        n = len(p)
        kesildi = False
        for gevsek in (False, True):
            for i in range(n):
                a, b, c = p[i - 1], p[i], p[(i + 1) % n]
                donus = _yon(a, b, c)
                if donus == 0:
                    del p[i]                    # a vertex on the line between its neighbours
                    kesildi = True
                    break
                if donus < 0:
                    continue
                # An ear holds no other vertex (strictly inside in the relaxed pass).
                dolu = False
                for q in p:
                    if q in (a, b, c):
                        continue
                    o1, o2, o3 = _yon(a, b, q), _yon(b, c, q), _yon(c, a, q)
                    if (o1 > 0 and o2 > 0 and o3 > 0) if gevsek else (o1 >= 0 and o2 >= 0 and o3 >= 0):
                        dolu = True
                        break
                if not dolu:
                    ucgenler.append((a, b, c))
                    del p[i]
                    kesildi = True
                    break
            if kesildi:
                break
        if not kesildi:
            raise ValueError("no ear found: the ring is not simple")
    if len(p) == 3 and _yon(*p) != 0:
        ucgenler.append(tuple(p))
    if sum((alan_isaretli(t) for t in ucgenler), Fraction(0)) != hedef:
        raise ValueError("triangulation does not cover the polygon exactly")
    return ucgenler


def _kirp(cokgen, a, b):
    """Part of a convex polygon on the left of (or on) the directed line a->b."""
    sonuc = []
    for i in range(len(cokgen)):
        p, q = cokgen[i], cokgen[(i + 1) % len(cokgen)]
        sp, sq = _yon(a, b, p), _yon(a, b, q)
        if sp >= 0:
            sonuc.append(p)
        if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
            t = sp / (sp - sq)
            sonuc.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return sonuc


def kesisim_alani(p, q) -> Fraction:
    """Exact area of the common region of two simple polygons."""
    toplam = Fraction(0)
    for tp in ucgenle(p):
        for tq in ucgenle(q):
            parca = list(tp)
            for i in range(3):
                parca = _kirp(parca, tq[i], tq[(i + 1) % 3])
                if len(parca) < 3:
                    break
            else:
                toplam += abs(alan_isaretli(parca))
    return toplam


def sinira_uzaklik_kare(p, cokgen) -> Fraction:
    """Exact squared distance of a point to a polygon's boundary."""
    k = [nokta(q) for q in cokgen]
    return min(nokta_parca_kare(p, k[i], k[(i + 1) % len(k)]) for i in range(len(k)))


def bolgeye_uzaklik_kare(p, cokgen) -> Fraction:
    """Exact squared distance of a point to the filled polygon (0 inside or on the boundary)."""
    return sinira_uzaklik_kare(p, cokgen) if nokta_cokgen(p, cokgen) == DISARIDA else Fraction(0)
