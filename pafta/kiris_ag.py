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
    if not (math.isfinite(x) and math.isfinite(y)):
        return k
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
    # A box spanning more cells than a segment walk ever visits is tested directly by
    # every query instead of filling the grid: a 10 km circle on the column layer of a
    # cm drawing filled about 10^7 cells (2.4 GB) and a larger one never finished
    # (Beta 3 independent audit, O1). The grid is only a pre-filter and the exact test
    # below decides, so the network is the same.
    genis_kutular: list[int] = []
    for j, k in enumerate(kutular):
        if not all(map(math.isfinite, k)):
            genis_kutular.append(j)
            continue
        gx0, gx1 = math.floor(k[0] / hucre), math.floor(k[2] / hucre)
        gy0, gy1 = math.floor(k[1] / hucre), math.floor(k[3] / hucre)
        if (gx1 - gx0 + 1) * (gy1 - gy0 + 1) > _EN_COK_HUCRE:
            genis_kutular.append(j)
            continue
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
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
        adaylar_k.update(genis_kutular)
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


# Two beam axes meet at a joint (L or T) from this angle on: the limit of the labelled
# beam-to-beam contact evidence (pafta.kiris._kiris_kirise_baglanti_kanitlari).
_BIRLESIM_SINUSU = math.sin(math.radians(10.0))


def _birlesim_noktasi(x, y, yon, s, sinir, yan_pay):
    """Point of beam axis ``s`` that carries the beam end (x, y), or None without a joint.

    ``yon`` is the unit direction of the beam the end belongs to. The end must lie within
    ``sinir`` of the axis. A beam beside a parallel one is not carried by it: for parallel
    axes only the continuation of the same strip counts (the end within ``yan_pay`` of the
    other axis line).
    """
    x0, y0, x1, y1 = s
    dx, dy = x1 - x0, y1 - y0
    boy = math.hypot(dx, dy)
    if not boy > 0.0:
        return None
    t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (boy * boy)))
    nx, ny = x0 + t * dx, y0 + t * dy
    if math.hypot(x - nx, y - ny) > sinir:
        return None
    if abs(yon[0] * dy - yon[1] * dx) / boy < _BIRLESIM_SINUSU:
        if abs((x - x0) * dy - (y - y0) * dx) / boy > yan_pay:
            return None
    return nx, ny


def karsilikli_destek(adaylar, dikey_elemanlar, tol: float, zemin: set[int], aday: set[int],
                      yari_genislik: dict, pay: float, yan_pay: float) -> dict[int, dict]:
    """Candidates that hold one another up and are anchored on the ground, with their evidence.

    ``desteklenen_uc_sayilari`` accepts a candidate whose two ends rest on ground: a vertical
    element or a beam already reliable (``zemin``). Two beams meeting at a corner without a
    column each rest on a column at one end and on the other beam at the corner: neither is
    ground yet, so each waits for the other for ever. Here the undecided candidates
    (``aday``) may carry one another:

    1. S is the largest subset of ``aday`` in which every member has both ends on ground or
       on another member of S at a joint (greatest fixed point: members with a free end are
       taken out until none is left).
    2. S falls into components linked by those joints. A component is accepted when its
       ground contacts hold two support points farther apart than ``tol``. A closed ring that
       floats, or hangs on a single column, has every end carried and no second support: it
       stays undecided.

    The result is the largest subset of ``aday`` with both properties (a set with both lies
    in S, and each of its components inside one accepted component), so it does not depend
    on the order of the candidates.

    Contact with a vertical element is the predicate of the one-pass rule (the end inside
    the element box widened by ``tol``); the support point is the nearest point of the box
    itself. Contact with a beam is a joint (``_birlesim_noktasi``): the end within the two
    half-widths plus ``pay`` of the other axis, never farther than ``tol``; a candidate
    whose half-width is not in ``yari_genislik`` has no beam joints. Geometry only.

    Returns ``{index: {"bilesen": size, "zemin_temasi": contacts, "uc_dayanaklari": [...]}}``.
    """
    if not aday or not (tol > 0 and math.isfinite(tol)):
        return {}
    kutular = _kume_kutulari([k for k in (_kutu(e, tol) for e in dikey_elemanlar or ()) if k], tol)
    seg = [_uclar(a) for a in adaylar]
    hucre = max(tol * 8.0, 1e-12)
    izgara: dict = {}
    for j in set(zemin) | set(aday):
        s = seg[j] if 0 <= j < len(seg) else None
        if s is None or yari_genislik.get(j) is None:
            continue
        x0, y0, x1, y1 = s
        n = max(1, int(min(math.hypot(x1 - x0, y1 - y0) / hucre, _EN_COK_HUCRE)) + 1)
        for i in range(n + 1):
            t = i / n
            izgara.setdefault((math.floor((x0 + (x1 - x0) * t) / hucre),
                               math.floor((y0 + (y1 - y0) * t) / hucre)), set()).add(j)

    zemin_noktasi: dict = {}      # (i, end) -> support points on ground
    bag: dict = {}                # (i, end) -> undecided candidates that carry the end
    ters: dict = {}               # j -> candidates with an end carried by j
    for i in sorted(aday):
        s = seg[i] if 0 <= i < len(seg) else None
        h_i = yari_genislik.get(i)
        boy = math.hypot(s[2] - s[0], s[3] - s[1]) if s is not None else 0.0
        for uc, (x, y) in enumerate(((s[0], s[1]), (s[2], s[3])) if s is not None else ()):
            noktalar = zemin_noktasi.setdefault((i, uc), [])
            baglar = bag.setdefault((i, uc), set())
            for k in kutular:
                if k[0] <= x <= k[2] and k[1] <= y <= k[3]:
                    noktalar.append((min(max(x, k[0] + tol), k[2] - tol), min(max(y, k[1] + tol), k[3] - tol)))
            if h_i is None or not boy > 0.0:
                continue
            yon = ((s[2] - s[0]) / boy, (s[3] - s[1]) / boy)
            gx, gy = math.floor(x / hucre), math.floor(y / hucre)
            for j in sorted({j for ox in (-1, 0, 1) for oy in (-1, 0, 1) for j in izgara.get((gx + ox, gy + oy), ())}):
                if j == i:
                    continue
                nokta = _birlesim_noktasi(x, y, yon, seg[j], min(tol, h_i + yari_genislik[j] + pay), yan_pay)
                if nokta is None:
                    continue
                if j in zemin:
                    noktalar.append(nokta)
                else:
                    baglar.add(j)
                    ters.setdefault(j, set()).add(i)

    def serbest(i, kume):
        return any(not zemin_noktasi.get((i, uc)) and not (bag.get((i, uc), set()) & kume) for uc in (0, 1))

    kalan = {i for i in aday if 0 <= i < len(seg) and seg[i] is not None}
    kuyruk = [i for i in sorted(kalan) if serbest(i, kalan)]
    while kuyruk:
        i = kuyruk.pop()
        if i not in kalan:
            continue
        kalan.discard(i)
        kuyruk.extend(k for k in ters.get(i, ()) if k in kalan and serbest(k, kalan))

    ata = {i: i for i in kalan}

    def bul(i):
        while ata[i] != i:
            ata[i] = ata[ata[i]]
            i = ata[i]
        return i
    for i in kalan:
        for uc in (0, 1):
            for j in bag[(i, uc)] & kalan:
                ata[bul(i)] = bul(j)
    bilesenler: dict = {}
    for i in sorted(kalan):
        bilesenler.setdefault(bul(i), []).append(i)

    sonuc = {}
    for uyeler in bilesenler.values():
        noktalar = [n for i in uyeler for uc in (0, 1) for n in zemin_noktasi[(i, uc)]]
        if not any(math.hypot(a[0] - b[0], a[1] - b[1]) > tol
                   for k, a in enumerate(noktalar) for b in noktalar[k + 1:]):
            continue
        for i in uyeler:
            sonuc[i] = {
                "bilesen": len(uyeler), "zemin_temasi": len(noktalar),
                "uc_dayanaklari": [
                    "ZEMIN" if zemin_noktasi[(i, uc)] else "KARSILIKLI" for uc in (0, 1)],
            }
    return sonuc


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
