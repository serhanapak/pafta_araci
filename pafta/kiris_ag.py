"""Column-beam network membership of beam candidates (geometry only).

A beam in a floor plan carries load to a column or to another beam: its axis
passes through or ends at a vertical element, or one of its ends meets the axis
of a beam already in the network. Lines of sections, elevations, rebar and
joint details drawn beside the plans reach no column of the plan and stay
outside. No layer name, title word or label is read.

The network is grown from the vertical elements by breadth-first search over a
uniform grid, so the cost is near linear in the number of candidates.
"""
from __future__ import annotations

import math


def _kutu(e, pay):
    # The element's own contour where the engine kept it: an L- or T-shaped column
    # (no short/long side) or a long wall is not a square around its centre.
    kontur = e.get("source_contour_wcs_raw") or ()
    try:
        xs = [float(p[0]) for p in kontur]
        ys = [float(p[1]) for p in kontur]
    except (TypeError, ValueError, IndexError):
        xs = ys = []
    k = None
    if len(xs) >= 3 and all(map(math.isfinite, xs + ys)):
        k = (min(xs) - pay, min(ys) - pay, max(xs) + pay, max(ys) + pay)
    m = e.get("merkez")
    if not m or len(m) < 2:
        return k
    r = max(float(e.get("kisa_kenar") or 0.0), float(e.get("uzun_kenar") or 0.0)) / 2.0
    if not (math.isfinite(r) and r > 0):
        return k
    x, y = float(m[0]), float(m[1])
    kare = (x - r - pay, y - r - pay, x + r + pay, y + r + pay)
    # Never smaller than the centre square used before the contour was read.
    return kare if k is None else (min(k[0], kare[0]), min(k[1], kare[1]), max(k[2], kare[2]), max(k[3], kare[3]))


# A floor plan has a grid of columns; a joint detail or a section shows one or
# two. Only vertical elements in a cluster of at least EN_AZ_KUME members, linked
# when within KUME_ADIMI beam widths (about one long span), seed the network.
EN_AZ_KUME = 3
# A segment crossing more cells than this (far outliers, huge coordinates) is sampled
# at this many points only: the network then misses a contact rather than hang.
_EN_COK_HUCRE = 4096
KUME_ADIMI = 20.0


def _kume_kutulari(kutular, tol):
    n = len(kutular)
    if n == 0:
        return []
    adim = KUME_ADIMI * tol
    merkez = [((k[0] + k[2]) / 2, (k[1] + k[3]) / 2) for k in kutular]
    hucre = max(adim, 1e-12)
    izgara: dict = {}
    for i, (x, y) in enumerate(merkez):
        izgara.setdefault((math.floor(x / hucre), math.floor(y / hucre)), []).append(i)
    ata = list(range(n))

    def bul(i):
        while ata[i] != i:
            ata[i] = ata[ata[i]]
            i = ata[i]
        return i
    for i, (x, y) in enumerate(merkez):
        gx, gy = math.floor(x / hucre), math.floor(y / hucre)
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                for j in izgara.get((gx + ox, gy + oy), ()):
                    if j > i and math.hypot(merkez[j][0] - x, merkez[j][1] - y) <= adim:
                        ata[bul(i)] = bul(j)
    from collections import Counter
    boy = Counter(bul(i) for i in range(n))
    return [k for i, k in enumerate(kutular) if boy[bul(i)] >= EN_AZ_KUME]


def _uclar(a):
    g = a.get("geometri") or []
    if len(g) < 2:
        return None
    (x0, y0), (x1, y1) = g[0][:2], g[-1][:2]
    if not all(map(math.isfinite, (x0, y0, x1, y1))):
        return None
    return float(x0), float(y0), float(x1), float(y1)


def _kutudan_gecer(s, k):
    """Segment s = (x0, y0, x1, y1) meets the axis-aligned box k (Liang-Barsky)."""
    x0, y0, x1, y1 = s
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - k[0]), (dx, k[2] - x0), (-dy, y0 - k[1]), (dy, k[3] - y0)):
        if p == 0.0:
            if q < 0.0:
                return False
            continue
        t = q / p
        if p < 0.0:
            if t > t1:
                return False
            t0 = max(t0, t)
        else:
            if t < t0:
                return False
            t1 = min(t1, t)
    return True


def _nokta_seg(px, py, s):
    x0, y0, x1, y1 = s
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0.0 else max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / L2))
    return math.hypot(px - x0 - t * dx, py - y0 - t * dy)


def kolon_kiris_agi(adaylar, dikey_elemanlar, tol: float) -> set[int] | None:
    """Indices of the candidates in the column-beam network, or None when it cannot be built.

    ``tol`` is the contact distance in drawing units (the largest beam width):
    a column box is widened by it, and an end within it of a network beam's
    axis joins that beam. None when there are fewer than two vertical elements
    with a size, so that nothing is judged without a network.
    """
    if not (tol > 0 and math.isfinite(tol)):
        return None
    kutular = _kume_kutulari([k for k in (_kutu(e, tol) for e in dikey_elemanlar or ()) if k], tol)
    if len(kutular) < 2:
        return None
    seg = [_uclar(a) for a in adaylar]
    # Grid over candidate ends: a network beam looks up the ends near its own axis.
    hucre = max(tol * 8.0, 1e-12)
    uc_izgara: dict = {}
    for i, s in enumerate(seg):
        if s is None:
            continue
        for x, y in ((s[0], s[1]), (s[2], s[3])):
            uc_izgara.setdefault((math.floor(x / hucre), math.floor(y / hucre)), []).append(i)
    kutu_izgara: dict = {}
    for j, k in enumerate(kutular):
        for gx in range(math.floor(k[0] / hucre), math.floor(k[2] / hucre) + 1):
            for gy in range(math.floor(k[1] / hucre), math.floor(k[3] / hucre) + 1):
                kutu_izgara.setdefault((gx, gy), []).append(j)

    def hucreler(s):
        x0, y0, x1, y1 = s
        n = max(1, int(min(math.hypot(x1 - x0, y1 - y0) / hucre, _EN_COK_HUCRE)) + 1)
        gorulen = set()
        for i in range(n + 1):
            t = i / n
            gx, gy = math.floor((x0 + (x1 - x0) * t) / hucre), math.floor((y0 + (y1 - y0) * t) / hucre)
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    c = (gx + ox, gy + oy)
                    if c not in gorulen:
                        gorulen.add(c)
                        yield c

    ag: set[int] = set()
    kuyruk = []
    for i, s in enumerate(seg):
        if s is None:
            continue
        adaylar_k = {j for c in hucreler(s) for j in kutu_izgara.get(c, ())}
        if any(_kutudan_gecer(s, kutular[j]) for j in adaylar_k):
            ag.add(i)
            kuyruk.append(i)
    while kuyruk:
        i = kuyruk.pop()
        s = seg[i]
        for c in hucreler(s):
            for j in uc_izgara.get(c, ()):
                if j in ag:
                    continue
                t = seg[j]
                if _nokta_seg(t[0], t[1], s) <= tol or _nokta_seg(t[2], t[3], s) <= tol:
                    ag.add(j)
                    kuyruk.append(j)
    return ag


def desteklenen_uc_sayilari(adaylar, dikey_elemanlar, tol: float, dayanak: set[int]) -> list[int]:
    """Per candidate, how many of its two axis ends rest on a support.

    A support is a vertical element box widened by ``tol``, or the axis of a
    candidate in ``dayanak`` (another beam), within ``tol``. A candidate is
    never its own support. Geometry only.
    """
    kutular = _kume_kutulari([k for k in (_kutu(e, tol) for e in dikey_elemanlar or ()) if k], tol)
    seg = [_uclar(a) for a in adaylar]
    hucre = max(tol * 8.0, 1e-12)
    izgara: dict = {}
    for j in dayanak:
        s = seg[j]
        if s is None:
            continue
        x0, y0, x1, y1 = s
        n = max(1, int(min(math.hypot(x1 - x0, y1 - y0) / hucre, _EN_COK_HUCRE)) + 1)
        for i in range(n + 1):
            t = i / n
            izgara.setdefault((math.floor((x0 + (x1 - x0) * t) / hucre),
                               math.floor((y0 + (y1 - y0) * t) / hucre)), set()).add(j)
    sonuc = []
    for i, s in enumerate(seg):
        if s is None:
            sonuc.append(0)
            continue
        n = 0
        for x, y in ((s[0], s[1]), (s[2], s[3])):
            if any(k[0] <= x <= k[2] and k[1] <= y <= k[3] for k in kutular):
                n += 1
                continue
            gx, gy = math.floor(x / hucre), math.floor(y / hucre)
            yakin = {j for ox in (-1, 0, 1) for oy in (-1, 0, 1) for j in izgara.get((gx + ox, gy + oy), ())}
            if any(j != i and _nokta_seg(x, y, seg[j]) <= tol for j in yakin):
                n += 1
        sonuc.append(n)
    return sonuc
