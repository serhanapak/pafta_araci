"""Result-level consistency checks on the detected vertical elements.

Two questions are answered from the finished list of vertical elements, never
by changing it:

1. Do the elements form separate drawing groups, and is one group a scaled
   copy or a repeat of another?  A sheet declared as one floor plan that holds
   a plan and its enlarged detail, or two plans, counts every column twice.
2. Does a section label written next to an element ("S12 30/60") agree with
   the drawn section?

Nothing is deleted or reclassified here.  Every function is pure: it takes
plain numbers and returns plain records, so the checks are invariant under
translation, rotation, mirroring and element order, and independent of the
drawing unit except where a declared unit is compared on purpose.

Quantities and their dimensions
-------------------------------
* centre distances, sides, extents: drawing units (length)
* ``carpan``: label centimetres per drawing unit (length ratio)
* every tolerance below is a dimensionless ratio, except ``_YUVARLAMA_CM``
  (a length in the label's own centimetres: labels are whole centimetres).
"""
from __future__ import annotations

import math
import re
from statistics import median

import numpy as np

# Every comparison of the partition is length against length; there is no
# fixed distance (the rule and its limits are stated above ``_en_kisa_agac``).
BOSLUK_ARALIK_ORANI = 2.0       # gap / typical spacing of the groups on both sides (ratio)
ARALIK_CEYREGI = 0.75           # typical spacing: this share of a group's links is not longer
EN_AZ_GRUP = 6                  # places a group needs before it has a spacing of its own
EN_AZ_KUME_UYESI = 3            # members needed before two groups are compared
BENZERLIK_TOLERANSI = 1e-3      # of the group's RMS radius: a copy made with COPY/SCALE is exact
OLCEK_AYNI_TOLERANSI = 1e-3     # |s - 1| below this: a repeat, not a scaled copy
_SAYISAL_ULP = 64.0             # rounding bound of a centre distance, in ulp of the largest coordinate

# Labels are written in whole centimetres (or millimetres); a drawn side may
# be half a centimetre off before rounding, plus the 2 % allowance the label
# scale module already uses for the same comparison.
_YUVARLAMA_CM = 0.5
_ORAN_TOLERANSI = 0.02
ETIKET_ARAMA_KATSAYISI = 1.5    # label within this many long sides of the centre
ETIKET_BELIRSIZLIK_ORANI = 1.5  # runner-up must be this much farther away
ORTAK_CARPAN_EN_AZ = 5          # labels behind a statement about the whole drawing
ORTAK_CARPAN_PAYI = 0.8         # share of them that must agree on one factor for that statement
DESTEK_CARPAN_EN_AZ = 3         # labels that must share a factor before it is a scale of the drawing
ETIKET_AILE_EN_AZ = 3           # agreeing labels a code family needs before its disagreements are named

# Code + section size: "S12 30/60", "SZ01 (70/70)", "P3 25x300", "C4 500×500".
# The number of the code and the first size are separated by a space or a
# bracket: "CMK 120/250" is not the element CMK1 with the section 20/250.
_KESIT_ETIKETI = re.compile(
    r"^\s*([A-ZÇĞİÖŞÜ]{1,5})\s*-?\s*(\d{1,5}[A-Z']?)(?:\s+\(?|\s*\()\s*"
    r"(\d{2,4}(?:[.,]\d+)?)\s*[/xX×]\s*(\d{2,4}(?:[.,]\d+)?)\s*\)?\s*$"
)
_KOD_AILESI = re.compile(r"^[A-ZÇĞİÖŞÜ]+")
# Codes that name columns and walls.  Beam (K...), slab (D...) and rib (N...)
# tags also carry a section size and must never be compared with a column.
_DIKEY_KOD = re.compile(r"^(S[A-Z]{0,2}|P[A-Z]{0,2}|C[A-Z]{0,3}|W|SW)$")


# --------------------------------------------------------------------------
# 1. Separate groups, scaled copies and repeats
# --------------------------------------------------------------------------
#
# Partition.  The centres are joined by their minimum spanning tree and its
# links are taken shortest first, so that groups grow from their closest
# elements.  A group has a TYPICAL SPACING: the length that three quarters of
# its own links do not exceed (a rank, so a few long links inside a group, a
# stray element attached to it or a wide bay do not change it).  When a link
# of length L would join two groups A and B it is a GAP, and is not made, when
#
#     L > BOSLUK_ARALIK_ORANI * max(spacing(A), spacing(B))
#
# that is, when the white band between two drawings is more than twice as
# wide as the usual distance between neighbours inside either of them.  The
# comparison is made with the two groups themselves, never with the sheet as
# a whole: a sheet that holds a 1:50 plan, its 1:20 details and a key plan has
# no single spacing, and a rule that looks for one either sees nothing or
# breaks the sparsest drawing into single elements.
#
# A group with fewer than EN_AZ_GRUP places has too few links to have a
# spacing.  Two such groups are always joined (a lattice of column pairs is
# one drawing, not a hundred); against a larger group only the larger group's
# spacing is used, so a stray element or a small detail far from a plan stays
# apart from it and is listed, and does not change the plan it lies next to.
#
# Links of the same length (to within rounding) are decided together, from
# the groups as they were before any of them was made.  After the last link
# every gap is looked at again with the final groups on its two sides and is
# closed when it is no longer a gap for them, until nothing changes.
#
# The moment two small groups together reach EN_AZ_GRUP places, the group
# they would form has a spacing, and the links that were made without a
# judgement (the new one and those inside the two) are judged by it: one that
# is more than twice that spacing is a gap after all.  Two details of four
# elements far from each other are two groups, and the short rows of a wide
# grid are separated here and joined again by the row rule below.
#
#   Rows.  Two groups that are both single rows lying across the gap between
#   them are kept together.  A row has no link in the direction across
#   itself, so for two facing rows the comparison above says nothing: they
#   are the rows of one frame (a hall, a grid with long spans), whose spacing
#   in that direction is the gap itself.  A group is "a row across the gap"
#   when it has at least two elements and one line perpendicular to the gap
#   passes within half the long side of every one of them.
#
# Elements drawn on the same point (copies on top of each other) are one
# place: they are always in the same group and add no link.
#
# Nothing in the rule refers to an axis, an origin or the order of the
# elements, so translation, rotation, mirroring, uniform scaling and
# reordering cannot change the partition except through rounding.
#
# Rounding.  Every length is known to within a few ulp of the largest
# coordinate.  When the two sides of the comparison differ by less than that
# bound the link is made (no gap) and the case is listed under ``esikte``
# (reported as DIKEY_KUME_AYRIMI_BELIRSIZ), whatever the rotation of the
# drawing.
#
# Why 2.  A regular grid with one grid line left out has a bay exactly twice
# the spacing; 2 is the smallest ratio that never calls such a bay a gap.
# docs/kume_algoritmasi.md gives the measured sensitivity to the ratio, the
# quarter and the group size.
#
# What the rule cannot see.  Fewer than six places are never split.  Drawings
# placed closer than twice their typical spacing are one group.  A grid whose
# rows are short (three to five elements) and more than twice as far apart as
# the elements of a row, at unequal distances, can be split after its first
# two rows.  Two blocks of one building on either side of a wide column-free
# zone look exactly like two plans drawn side by side: the finding says
# "separate groups", never "separate plans".

def _en_kisa_agac(xy):
    """Minimum spanning tree (Prim, O(n^2) with vector rows): (lengths, i, j) arrays."""
    n = len(xy)
    if n < 2:
        return np.zeros(0), np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)
    uzak = np.full(n, np.inf)
    ebeveyn = np.zeros(n, dtype=np.int64)
    disarida = np.ones(n, dtype=bool)
    boy = np.empty(n - 1)
    bas = np.empty(n - 1, dtype=np.int64)
    son = np.empty(n - 1, dtype=np.int64)
    u = 0
    for adim in range(n - 1):
        disarida[u] = False
        d = np.hypot(xy[:, 0] - xy[u, 0], xy[:, 1] - xy[u, 1])
        yakin = disarida & (d < uzak)
        uzak[yakin] = d[yakin]
        ebeveyn[yakin] = u
        aday = np.where(disarida, uzak, np.inf)
        u = int(np.argmin(aday))
        boy[adim], bas[adim], son[adim] = aday[u], ebeveyn[u], u
    return boy, bas, son


def _agac_bilesenleri(n, bas, son):
    """Connected components (index arrays, by smallest index) of a forest on ``n`` nodes."""
    kok = list(range(n))

    def bul(a):
        while kok[a] != a:
            kok[a] = kok[kok[a]]
            a = kok[a]
        return a

    for a, b in zip(bas.tolist(), son.tolist()):
        ka, kb = bul(a), bul(b)
        if ka != kb:
            kok[max(ka, kb)] = min(ka, kb)
    gruplar = {}
    for a in range(n):
        gruplar.setdefault(bul(a), []).append(a)
    return [np.asarray(g, dtype=np.int64) for _, g in sorted(gruplar.items())]


def _cap(xy):
    """Largest distance between two points of the set (its diameter)."""
    n = len(xy)
    if n < 2:
        return 0.0
    if n > 64:
        # The diameter is attained on the convex hull (monotone chain).
        sira = np.lexsort((xy[:, 1], xy[:, 0]))
        p = xy[sira]

        def zincir(noktalar):
            yigin = []
            for q in noktalar:
                while len(yigin) >= 2:
                    a, b = yigin[-2], yigin[-1]
                    if (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]) > 0.0:
                        break
                    yigin.pop()
                yigin.append(q)
            return yigin

        kabuk = zincir(p.tolist()) + zincir(p[::-1].tolist())
        xy = np.asarray(kabuk, dtype=float)
    en_cok = 0.0
    for bas in range(0, len(xy), 512):
        parca = xy[bas:bas + 512]
        d = np.hypot(parca[:, None, 0] - xy[None, :, 0], parca[:, None, 1] - xy[None, :, 1])
        en_cok = max(en_cok, float(d.max()))
    return en_cok


def _yayilim(xy, uzunlar):
    """Size of a group: its diameter plus its largest member (reported, not decided on)."""
    return _cap(xy) + float(uzunlar.max())


def _karsilikli_siralar(xa, xb, yari_a, yari_b, pay):
    """Are the two parts single rows lying across the gap between them?

    A part is a row across the direction ``u`` when one line perpendicular to ``u``
    passes within half the long side of every element (the elements can all touch that
    line); one oversized element therefore does not turn a whole plan into a row.  The
    gap direction is taken from every pair of centres that realises the smallest
    distance (two parallel rows have many); the answer is yes when it is yes for one of
    them.  A part of one element has no direction and is never a row.
    """
    if len(xa) < 2 or len(xb) < 2:
        return False
    en_az, ciftler = math.inf, []
    for bas in range(0, len(xa), 256):
        parca = xa[bas:bas + 256]
        d = np.hypot(parca[:, None, 0] - xb[None, :, 0], parca[:, None, 1] - xb[None, :, 1])
        yerel = float(d.min())
        if yerel < en_az - 2.0 * pay:
            ciftler = []
        if yerel <= en_az + 2.0 * pay:
            en_az = min(en_az, yerel)
            ciftler.extend((bas + int(i), int(j), float(d[i, j])) for i, j in np.argwhere(d <= yerel + 2.0 * pay))
    if not en_az > 0.0:
        return False
    denenen = set()
    for i, j, uzak in ciftler:
        if uzak > en_az + 2.0 * pay:
            continue
        ux, uy = (xb[j, 0] - xa[i, 0]) / uzak, (xb[j, 1] - xa[i, 1]) / uzak
        anahtar = (round(ux, 9), round(uy, 9))
        if anahtar in denenen:
            continue
        denenen.add(anahtar)
        ia = xa[:, 0] * ux + xa[:, 1] * uy
        ib = xb[:, 0] * ux + xb[:, 1] * uy
        if (float((ia - yari_a).max() - (ia + yari_a).min()) <= 2.0 * pay
                and float((ib - yari_b).max() - (ib + yari_b).min()) <= 2.0 * pay):
            return True
    return False


def _siralari_birlestir(xy, uzunlar, parcalar, pay):
    """Condition (c): parts joined through pairs of facing rows (connected components)."""
    p = len(parcalar)
    yari = 0.5 * uzunlar
    bas, son = [], []
    for a in range(p):
        if len(parcalar[a]) < 2:
            continue
        for b in range(a + 1, p):
            if len(parcalar[b]) >= 2 and _karsilikli_siralar(
                    xy[parcalar[a]], xy[parcalar[b]], yari[parcalar[a]], yari[parcalar[b]], pay):
                bas.append(a)
                son.append(b)
    if not bas:
        return parcalar, 0
    birlesik = _agac_bilesenleri(p, np.asarray(bas), np.asarray(son))
    return [np.sort(np.concatenate([parcalar[a] for a in grup])) for grup in birlesik], len(bas)


def _sayisal_pay(xy, uzunlar):
    """Bound on the rounding error of a centre distance: a few ulp of the largest coordinate."""
    buyukluk = max(float(np.abs(xy).max()) if len(xy) else 0.0, float(uzunlar.max()) if len(uzunlar) else 0.0)
    return _SAYISAL_ULP * math.ulp(max(buyukluk, 1e-300))


class _Gruplar:
    """Groups under construction: places, links and the typical spacing of each."""

    def __init__(self, n):
        self.kok = list(range(n))
        self.yer = [1] * n            # distinct places (coincident centres count once)
        self.bag = [[] for _ in range(n)]
        self.uye = [[a] for a in range(n)]
        self.kenar = [[] for _ in range(n)]   # (link index, same place?) of the links made
        self._aralik = {}

    def bul(self, a):
        kok = self.kok
        while kok[a] != a:
            kok[a] = kok[kok[a]]
            a = kok[a]
        return a

    def aralik(self, r):
        """Typical spacing: the link at rank ceil(ARALIK_CEYREGI * m) of the m links."""
        deger = self._aralik.get(r)
        if deger is None:
            bag = self.bag[r]
            if not bag:
                deger = 0.0
            else:
                sira = max(0, math.ceil(ARALIK_CEYREGI * len(bag)) - 1)
                deger = float(np.partition(np.asarray(bag), sira)[sira])
            self._aralik[r] = deger
        return deger

    def ayir(self, r):
        """Back to single elements (to rebuild a small group without some of its links)."""
        uyeler, kenarlar = self.uye[r], self.kenar[r]
        for a in uyeler:
            self.kok[a], self.yer[a], self.bag[a], self.uye[a], self.kenar[a] = a, 1, [], [a], []
            self._aralik.pop(a, None)
        return kenarlar

    def birlestir(self, ra, rb, boy, ayni_yer=False, kenar=None):
        if (self.yer[ra], -ra) < (self.yer[rb], -rb):
            ra, rb = rb, ra
        self.kok[rb] = ra
        self.uye[ra].extend(self.uye[rb])
        self.uye[rb] = []
        self.kenar[ra].extend(self.kenar[rb])
        self.kenar[rb] = []
        if kenar is not None:
            self.kenar[ra].append((kenar, ayni_yer))
        self.yer[ra] = self.yer[ra] + self.yer[rb] - (1 if ayni_yer else 0)
        self.bag[ra].extend(self.bag[rb])
        self.bag[rb] = []
        if not ayni_yer:
            self.bag[ra].append(boy)
        self._aralik.pop(ra, None)
        self._aralik.pop(rb, None)
        return ra


def _bosluk_karari(g, ra, rb, boy, pay):
    """``(decision, threshold)`` for a link of length ``boy`` between groups ``ra`` and
    ``rb``: "bag" (joined), "bosluk" (a gap) or "esik" (on the threshold within rounding:
    joined and reported)."""
    kucuk_a, kucuk_b = g.yer[ra] < EN_AZ_GRUP, g.yer[rb] < EN_AZ_GRUP
    if kucuk_a and kucuk_b:
        return "bag", None
    if kucuk_a:
        aralik = g.aralik(rb)
    elif kucuk_b:
        aralik = g.aralik(ra)
    else:
        aralik = max(g.aralik(ra), g.aralik(rb))
    esik = BOSLUK_ARALIK_ORANI * aralik
    hata = (1.0 + BOSLUK_ARALIK_ORANI) * pay
    if boy - esik > hata:
        return "bosluk", esik
    if boy - esik < -hata:
        return "bag", esik
    return "esik", esik


def kume_ayrimi(noktalar, uzunlar):
    """Partition element centres into separate drawing groups, with the reasons.

    Returns ``{"kumeler": [sorted index lists, by smallest index], "kararlar": [...],
    "esikte": [...], "birlesen_sira_cifti": n}``.  ``kararlar`` holds one record per gap
    that separates two of the groups (its length, the typical spacing and the size of the
    group on either side, and the ratio of the length to the larger spacing that was
    used); ``esikte`` one per link whose comparison could not be decided within the
    rounding error (the link was made; ``ayrilan`` is the smaller side it joined).
    """
    n = len(noktalar)
    bos = {"kumeler": [], "kararlar": [], "esikte": [], "birlesen_sira_cifti": 0}
    if n == 0:
        return bos
    xy = np.asarray(noktalar, dtype=float).reshape(n, 2)
    uz = np.asarray(uzunlar, dtype=float)
    pay = _sayisal_pay(xy, uz)
    # Distances are taken from local coordinates: the bound above is on the stored
    # coordinates, the subtraction of a common point adds nothing to it.
    yerel = xy - xy.mean(axis=0)
    boy, bas, son = _en_kisa_agac(yerel)
    sira = np.argsort(boy, kind="stable")
    g = _Gruplar(n)
    bosluklar, reddedilen, zorunlu, esikte = [], set(), set(), {}
    hata = (1.0 + BOSLUK_ARALIK_ORANI) * pay

    def isaretle(e, esik, kucuk_uyeler):
        esikte[e] = {"bosluk": float(boy[e]), "esik": float(esik), "ayrilan": sorted(kucuk_uyeler)}

    def ilk_aralik(ra, rb, e):
        """Two small groups that together reach EN_AZ_GRUP places: the links made without
        a judgement (and the new one) against the spacing of the group they would form.
        Returns the links that are gaps after all and those exactly on the threshold."""
        boylar = np.asarray(g.bag[ra] + g.bag[rb] + [float(boy[e])])
        sirasi = max(0, math.ceil(ARALIK_CEYREGI * len(boylar)) - 1)
        esik = BOSLUK_ARALIK_ORANI * float(np.partition(boylar, sirasi)[sirasi])
        adaylar = [k for k, ayni in g.kenar[ra] + g.kenar[rb] if not ayni and k in zorunlu] + [e]
        return ([k for k in adaylar if boy[k] - esik > hata],
                [k for k in adaylar if abs(boy[k] - esik) <= hata], esik)

    def uygula(e, karar, esik):
        ra, rb = g.bul(int(bas[e])), g.bul(int(son[e]))
        if karar == "bosluk":
            bosluklar.append(e)
            return
        if karar == "esik":
            kucuk = ra if (g.yer[ra], ra) < (g.yer[rb], rb) else rb
            isaretle(e, esik, g.uye[kucuk])
        elif esik is None:
            zorunlu.add(e)
            if g.yer[ra] + g.yer[rb] >= EN_AZ_GRUP:
                kes, sinirda, ilk_esik = ilk_aralik(ra, rb, e)
                if kes:
                    # Rebuild the two small groups without the links that are gaps.
                    kenarlar = g.ayir(ra) + g.ayir(rb) + [(e, False)]
                    for k, ayni in sorted(kenarlar, key=lambda item: (float(boy[item[0]]), item[0])):
                        if k in kes:
                            zorunlu.discard(k)
                            reddedilen.add(k)
                            bosluklar.append(k)
                        else:
                            g.birlestir(g.bul(int(bas[k])), g.bul(int(son[k])), float(boy[k]), ayni_yer=ayni, kenar=k)
                    return
                for k in sinirda:
                    yan = min((g.bul(int(bas[k])), g.bul(int(son[k]))), key=lambda r: (g.yer[r], r))
                    isaretle(k, ilk_esik, g.uye[yan] if k == e else [int(bas[k])])
        g.birlestir(ra, rb, float(boy[e]), kenar=e)

    def yeniden(e):
        ra, rb = g.bul(int(bas[e])), g.bul(int(son[e]))
        if e in reddedilen and g.yer[ra] < EN_AZ_GRUP and g.yer[rb] < EN_AZ_GRUP:
            return "bosluk", None         # judged when the two met; nothing new to judge it by
        return _bosluk_karari(g, ra, rb, float(boy[e]), pay)

    i = 0
    while i < len(sira):
        if boy[sira[i]] <= 2.0 * pay:
            # The same place: one element drawn twice is not a neighbour of itself.
            e = int(sira[i])
            g.birlestir(g.bul(int(bas[e])), g.bul(int(son[e])), 0.0, ayni_yer=True, kenar=e)
            i += 1
            continue
        j = i + 1
        while j < len(sira) and boy[sira[j]] - boy[sira[j - 1]] <= 2.0 * pay:
            j += 1
        duzey = [int(e) for e in sira[i:j]]
        kararlar = [_bosluk_karari(g, g.bul(int(bas[e])), g.bul(int(son[e])), float(boy[e]), pay) for e in duzey]
        for e, (karar, esik) in zip(duzey, kararlar):
            if karar == "bag" and esik is None:
                # Both were small when the level began; they may not be any more.
                karar, esik = _bosluk_karari(g, g.bul(int(bas[e])), g.bul(int(son[e])), float(boy[e]), pay)
            uygula(e, karar, esik)
        i = j
    degisti = True
    while degisti:
        degisti = False
        for e in sorted(bosluklar, key=lambda k: (float(boy[k]), k)):
            if g.bul(int(bas[e])) == g.bul(int(son[e])):
                bosluklar.remove(e)
                continue
            karar, esik = yeniden(e)
            if karar != "bosluk":
                bosluklar.remove(e)
                uygula(e, karar, esik)
                degisti = True
    kesilen = set(bosluklar)
    es = {k for r in set(g.bul(a) for a in range(n)) for k, ayni in g.kenar[r] if ayni}
    tut = np.ones(len(boy), dtype=bool)
    tut[sorted(kesilen)] = False
    parcalar = _agac_bilesenleri(n, bas[tut], son[tut])
    sira_cifti = 0
    if len(parcalar) > 1:
        parcalar, sira_cifti = _siralari_birlestir(yerel, uz, parcalar, pay)
    no = np.empty(n, dtype=np.int64)
    for k, parca in enumerate(parcalar):
        no[parca] = k
    # Places and typical spacing of the final groups, from the links inside them.
    ic = [[] for _ in parcalar]
    yer = [len(parca) for parca in parcalar]
    for e in range(len(boy)):
        a, b = int(bas[e]), int(son[e])
        if no[a] == no[b]:
            if e in es:
                yer[no[a]] -= 1
            else:
                ic[no[a]].append(float(boy[e]))

    def aralik(k):
        if not ic[k]:
            return 0.0
        return sorted(ic[k])[max(0, math.ceil(ARALIK_CEYREGI * len(ic[k])) - 1)]

    kararlar = []
    for e in sorted(kesilen):
        a, b = int(bas[e]), int(son[e])
        if no[a] == no[b]:
            continue                      # closed again by the row rule
        buyuk = max((aralik(no[v]) for v in (a, b) if yer[no[v]] >= EN_AZ_GRUP), default=None)
        if buyuk is None:
            buyuk = max(aralik(no[a]), aralik(no[b]))
        kararlar.append({
            "bosluk": float(boy[e]), "oran": (float(boy[e]) / buyuk) if buyuk > 0.0 else None,
            "aralik_a": aralik(no[a]), "aralik_b": aralik(no[b]), "yer_a": yer[no[a]], "yer_b": yer[no[b]],
            "uclar": [a, b],
        })
    kararlar.sort(key=lambda k: (-k["bosluk"], k["uclar"]))
    belirsiz = [{"bosluk": k["bosluk"], "esik": k["esik"], "ayrilan": k["ayrilan"]}
                for _, k in sorted(esikte.items(), key=lambda item: (-item[1]["bosluk"], item[1]["ayrilan"]))
                if len({int(no[v]) for v in (int(bas[_]), int(son[_]))}) == 1]
    return {"kumeler": sorted((sorted(int(v) for v in parca) for parca in parcalar), key=lambda grup: grup[0]),
            "kararlar": kararlar, "esikte": belirsiz, "birlesen_sira_cifti": sira_cifti}


def ayrik_kumeler(noktalar, uzunlar):
    """Separate drawing groups of the centres: sorted index lists, by smallest index."""
    return kume_ayrimi(noktalar, uzunlar)["kumeler"]


def _acisal_fark(a, b=0.0):
    return (a - b + math.pi) % (2.0 * math.pi) - math.pi


def _tam_eslesme(komsular, n):
    """Perfect matching of a bipartite graph (augmenting paths), or None.

    ``komsular[i]``: partners allowed for left node ``i``, best first.  Returns the partner
    of every left node.  With well-separated centres every list has one entry and the
    answer is immediate; the search only matters where centres coincide within tolerance.
    """
    sahibi = [-1] * n
    for baslangic in range(n):
        # Iterative depth-first search for an augmenting path from ``baslangic``.
        gorulen = set()
        yol = [(baslangic, iter(komsular[baslangic]))]
        secim = {}
        bulundu = False
        while yol and not bulundu:
            i, adaylar = yol[-1]
            for q in adaylar:
                if q in gorulen:
                    continue
                gorulen.add(q)
                secim[i] = q
                if sahibi[q] < 0:
                    bulundu = True
                else:
                    yol.append((sahibi[q], iter(komsular[sahibi[q]])))
                break
            else:
                yol.pop()
        if not bulundu:
            return None
        for i, _ in yol:
            sahibi[secim[i]] = i
    es = [-1] * n
    for q, i in enumerate(sahibi):
        es[i] = q
    return es


def _yakin_komsular(tx, ty, b0, hucre, yaricap, sira):
    """For every moved centre the centres of B within ``yaricap``, nearest first; None as
    soon as one has none (``sira``: the order in which the centres are examined)."""
    komsular = [None] * len(tx)
    for i in sira:
        hx, hy = math.floor(tx[i] / yaricap), math.floor(ty[i] / yaricap)
        yakin = []
        for ex in (hx - 1, hx, hx + 1):
            for ey in (hy - 1, hy, hy + 1):
                for q in hucre.get((ex, ey), ()):
                    uzak = math.hypot(b0[q][0] - tx[i], b0[q][1] - ty[i])
                    if uzak <= yaricap:
                        yakin.append((uzak, q))
        if not yakin:
            return None
        yakin.sort()
        komsular[i] = [q for _, q in yakin]
    return komsular


def kume_kaydi(ilk, ikinci, noktalar):
    """Similarity that lays group ``ilk`` on group ``ikinci`` centre on centre, or None.

    The transformation is fixed by two pairs of points: centroid on centroid, and the
    centre of ``ilk`` farthest from its centroid on a centre of ``ikinci`` at the
    matching distance (every such centre is tried, with and without mirroring).  The
    scale is the ratio of the RMS radii.  A candidate is accepted only when every centre
    of ``ilk`` then has a partner of its own in ``ikinci`` (a one-to-one assignment)
    and, after the rotation is refitted to that assignment by least squares, no centre
    is farther from its partner than ``BENZERLIK_TOLERANSI`` times the RMS radius of
    ``ikinci``.  Among the accepted candidates the one without mirroring and with the
    smallest rotation is reported.

    Returns ``{"olcek", "donme", "aynali", "en_buyuk_sapma", "sapma_orani", "eslesme"}``.
    """
    n = len(ilk)
    if n != len(ikinci) or n < 2:
        return None
    a = np.asarray([noktalar[i] for i in ilk], dtype=float)
    b = np.asarray([noktalar[i] for i in ikinci], dtype=float)
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        return None
    a0, b0 = a - a.mean(axis=0), b - b.mean(axis=0)
    ra2, rb2 = float((a0 * a0).sum()), float((b0 * b0).sum())
    if not (ra2 > 0.0 and rb2 > 0.0):
        return None
    s = math.sqrt(rb2 / ra2)
    olcu = math.sqrt(rb2 / n)                       # RMS radius of the second group
    esik = BENZERLIK_TOLERANSI * olcu
    pay = _SAYISAL_ULP * math.ulp(max(float(np.abs(a).max()), float(np.abs(b).max()), 1e-300))
    arama = 4.0 * esik + pay                        # the first fit goes through one centre only
    ra, rb = np.hypot(a0[:, 0], a0[:, 1]), np.hypot(b0[:, 0], b0[:, 1])
    capa = int(np.argmax(ra))
    if not ra[capa] > 0.0:
        return None
    b_liste = b0.tolist()

    def hucreler(yaricap):
        tablo = {}
        for q, (x, y) in enumerate(b_liste):
            tablo.setdefault((math.floor(x / yaricap), math.floor(y / yaricap)), []).append(q)
        return tablo

    kaba, ince_tablo = hucreler(arama), None
    sira = np.argsort(-ra, kind="stable").tolist()      # far centres tell a wrong rotation first
    adaylar = []
    for j in np.nonzero(np.abs(rb - s * ra[capa]) <= arama)[0].tolist():
        for aynali in (False, True):
            ay = -a0[capa, 1] if aynali else a0[capa, 1]
            aci = _acisal_fark(math.atan2(b0[j, 1], b0[j, 0]) - math.atan2(ay, a0[capa, 0]))
            adaylar.append((aynali, abs(aci), aci < 0.0, j, aci))
    adaylar.sort()
    aci_payi = 4.0 * BENZERLIK_TOLERANSI                # rotations this close are the same answer
    en_iyi = None
    for aynali, _, _, j, aci in adaylar:
        if en_iyi is not None and (aynali, abs(aci) - aci_payi) > (en_iyi["aynali"], abs(en_iyi["aci"])):
            break                                       # nothing better can follow
        ax, ay = a0[:, 0], (-a0[:, 1] if aynali else a0[:, 1])
        c, d = math.cos(aci), math.sin(aci)
        tx, ty = s * (c * ax - d * ay), s * (d * ax + c * ay)
        komsular = _yakin_komsular(tx.tolist(), ty.tolist(), b_liste, kaba, arama, sira)
        if komsular is None:
            continue
        es = _tam_eslesme(komsular, n)
        if es is None:
            continue
        # Rotation refitted to this assignment (least squares), then every centre again.
        bx, by = b0[es, 0], b0[es, 1]
        ince = _acisal_fark(math.atan2(float((ax * by - ay * bx).sum()), float((ax * bx + ay * by).sum())))
        c, d = math.cos(ince), math.sin(ince)
        tx, ty = s * (c * ax - d * ay), s * (d * ax + c * ay)
        if ince_tablo is None:
            ince_tablo = hucreler(esik + pay)
        komsular = _yakin_komsular(tx.tolist(), ty.tolist(), b_liste, ince_tablo, esik + pay, sira)
        if komsular is None:
            continue
        es = _tam_eslesme(komsular, n)
        if es is None:
            continue
        sapma = float(np.hypot(tx - b0[es, 0], ty - b0[es, 1]).max())
        anahtar = (aynali, abs(ince), ince < 0.0, sapma)
        if en_iyi is None or anahtar < en_iyi["anahtar"]:
            en_iyi = {"anahtar": anahtar, "aynali": aynali, "aci": ince, "sapma": sapma, "es": es}
    if en_iyi is None:
        return None
    return {"olcek": s, "donme": math.degrees(en_iyi["aci"]), "aynali": bool(en_iyi["aynali"]),
            "en_buyuk_sapma": en_iyi["sapma"], "sapma_orani": en_iyi["sapma"] / olcu,
            "eslesme": [(ilk[i], ikinci[en_iyi["es"][i]]) for i in range(n)]}


def kume_iliski_kaydi(ilk, ikinci, noktalar, kisalar, uzunlar):
    """Relation between two groups of equal size as a record, or None.

    ``DUZEN_TEKRARI``: the centres of one group lie on the centres of the other at the
    same size (two plans of one building; sections may differ floor by floor, and
    ``farkli_kesit_adedi`` says how many do).  ``OLCEKLI_KOPYA``: the centres lie on each
    other at scale ``s`` AND every element's own section is scaled by the same ``s`` (a
    plan and its detail).  Centres scaled without the sections are not a copy.  An
    element whose section is not measured (None) cannot confirm a scaled copy.
    """
    if len(ilk) != len(ikinci) or len(ilk) < EN_AZ_KUME_UYESI:
        return None
    kayit = kume_kaydi(ilk, ikinci, noktalar)
    if kayit is None:
        return None
    s = kayit["olcek"]
    ayni_olcek = abs(s - 1.0) <= OLCEK_AYNI_TOLERANSI
    carpan = 1.0 if ayni_olcek else s
    farkli = olculmeyen = 0
    for i, j in kayit["eslesme"]:
        if None in (kisalar[i], uzunlar[i], kisalar[j], uzunlar[j]):
            olculmeyen += 1
        elif not (abs(kisalar[j] - carpan * kisalar[i]) <= BENZERLIK_TOLERANSI * carpan * kisalar[i]
                  and abs(uzunlar[j] - carpan * uzunlar[i]) <= BENZERLIK_TOLERANSI * carpan * uzunlar[i]):
            farkli += 1
    if not ayni_olcek and (farkli or olculmeyen):
        return None
    return {"tur": "DUZEN_TEKRARI" if ayni_olcek else "OLCEKLI_KOPYA",
            "olcek_b_bolu_a": 1.0 if ayni_olcek else s, "olculen_olcek": s,
            "donme_derece": kayit["donme"], "aynali": kayit["aynali"],
            "en_buyuk_sapma": kayit["en_buyuk_sapma"], "sapma_orani": kayit["sapma_orani"],
            "farkli_kesit_adedi": farkli, "kesiti_olculmeyen_adedi": olculmeyen}


def kume_iliskisi(ilk, ikinci, noktalar, kisalar, uzunlar):
    """``("DUZEN_TEKRARI", 1.0)``, ``("OLCEKLI_KOPYA", s)`` or None (see kume_iliski_kaydi)."""
    kayit = kume_iliski_kaydi(ilk, ikinci, noktalar, kisalar, uzunlar)
    return None if kayit is None else (kayit["tur"], kayit["olcek_b_bolu_a"])


def _merkezli(eleman):
    """``(x, y, short, long)`` of an element with a finite centre; the sides are None when
    the section is not measured."""
    merkez = eleman.get("merkez")
    try:
        x, y = float(merkez[0]), float(merkez[1])
    except (TypeError, ValueError, IndexError):
        return None
    if not (math.isfinite(x) and math.isfinite(y)):
        return None
    try:
        kisa, uzun = float(eleman.get("kisa_kenar")), float(eleman.get("uzun_kenar"))
    except (TypeError, ValueError):
        return x, y, None, None
    if not (math.isfinite(kisa) and math.isfinite(uzun) and 0 < kisa <= uzun):
        return x, y, None, None
    return x, y, kisa, uzun


def _olculebilir(eleman):
    kayit = _merkezli(eleman)
    return None if kayit is None or kayit[2] is None else kayit


def _tekrar_siniflari(adet, iliskiler):
    """Groups that repeat one another at the same scale, as classes (connected through
    DUZEN_TEKRARI relations): ten copies of a plan are one class, not forty-five pairs.
    Each class: group numbers, whether any relation needed a mirror image or a rotation,
    and the largest residual among its relations."""
    kok = list(range(adet + 1))

    def bul(a):
        while kok[a] != a:
            kok[a] = kok[kok[a]]
            a = kok[a]
        return a

    tekrar = [r for r in iliskiler if r["tur"] == "DUZEN_TEKRARI"]
    for r in tekrar:
        a, b = bul(r["kume_a"]), bul(r["kume_b"])
        if a != b:
            kok[max(a, b)] = min(a, b)
    siniflar = {}
    for r in tekrar:
        sinif = siniflar.setdefault(bul(r["kume_a"]), {"kumeler": set(), "aynali": False, "donmus": False,
                                                       "en_buyuk_sapma_orani": 0.0, "farkli_kesit_adedi": 0})
        sinif["kumeler"].update((r["kume_a"], r["kume_b"]))
        sinif["aynali"] = sinif["aynali"] or bool(r["aynali"])
        sinif["donmus"] = sinif["donmus"] or abs(r["donme_derece"]) > 1e-6
        sinif["en_buyuk_sapma_orani"] = max(sinif["en_buyuk_sapma_orani"], r["sapma_orani"])
        sinif["farkli_kesit_adedi"] = max(sinif["farkli_kesit_adedi"], r.get("farkli_kesit_adedi") or 0)
    return [{**sinif, "kumeler": sorted(sinif["kumeler"])} for _, sinif in sorted(siniflar.items())]


def dikey_kume_denetimi(dikey_elemanlar):
    """Groups of the vertical elements and the relations between them.

    Returns ``{"kumeler": [...], "iliskiler": [...], "tekrar_siniflari": [...], "esikte": [...],
    "kararlar": [...], "olcutler": {...}}``; ``kumeler`` is empty when everything forms one group.  Every
    element with a finite centre takes part (an element whose section is not measured
    counts with size zero and cannot confirm a scaled copy).
    """
    kayit = [(e, _merkezli(e)) for e in dikey_elemanlar]
    kayit = [(e, o) for e, o in kayit if o is not None]
    # Canonical order: the answer must not depend on the order of the list.
    kayit.sort(key=lambda item: (item[1][0], item[1][1], item[1][2] or 0.0, item[1][3] or 0.0,
                                 str(item[0].get("handle") or "")))
    noktalar = [(o[0], o[1]) for _, o in kayit]
    kisalar = [o[2] for _, o in kayit]
    uzunlar = [o[3] for _, o in kayit]
    olcutler = {"bosluk_aralik_orani": BOSLUK_ARALIK_ORANI, "aralik_ceyregi": ARALIK_CEYREGI,
                "en_az_grup": EN_AZ_GRUP,
                "benzerlik_toleransi": BENZERLIK_TOLERANSI, "olcek_ayni_toleransi": OLCEK_AYNI_TOLERANSI}
    bos = {"kumeler": [], "iliskiler": [], "tekrar_siniflari": [], "esikte": [], "kararlar": [],
           "olcutler": olcutler}
    if not kayit:
        return bos
    ayrim = kume_ayrimi(noktalar, [u or 0.0 for u in uzunlar])
    gruplar = ayrim["kumeler"]
    xy = np.asarray(noktalar, dtype=float)
    uz = np.asarray([u or 0.0 for u in uzunlar], dtype=float)

    def handlelar(grup):
        return [str(kayit[i][0].get("handle") or "") for i in grup]

    esikte = [{
        "eleman_adedi": len(b["ayrilan"]), "bosluk": b["bosluk"], "esik": b["esik"],
        "konum": [float(xy[b["ayrilan"], 0].mean()), float(xy[b["ayrilan"], 1].mean())],
        "handlelar": handlelar(b["ayrilan"]),
    } for b in ayrim["esikte"]]
    kararlar = [{**{k: v for k, v in karar.items() if k != "uclar"},
                 "uc_handlelari": handlelar(karar["uclar"])} for karar in ayrim["kararlar"]]
    if len(gruplar) < 2:
        return {**bos, "esikte": esikte}
    kumeler = []
    for sira, grup in enumerate(gruplar, 1):
        olculen_kisa = [kisalar[i] for i in grup if kisalar[i] is not None]
        olculen_uzun = [uzunlar[i] for i in grup if uzunlar[i] is not None]
        kumeler.append({
            "kume": sira,
            "eleman_adedi": len(grup),
            "agirlik_merkezi": [float(xy[grup, 0].mean()), float(xy[grup, 1].mean())],
            "yayilim": _yayilim(xy[grup], uz[grup]),
            "ortanca_kisa_kenar": median(olculen_kisa) if olculen_kisa else None,
            "ortanca_uzun_kenar": median(olculen_uzun) if olculen_uzun else None,
            "kesiti_olculmeyen_adedi": len(grup) - len(olculen_kisa),
            "handlelar": handlelar(grup),
        })
    iliskiler = []
    for a in range(len(gruplar)):
        for b in range(a + 1, len(gruplar)):
            iliski = kume_iliski_kaydi(gruplar[a], gruplar[b], noktalar, kisalar, uzunlar)
            if iliski is not None:
                iliskiler.append({"kume_a": a + 1, "kume_b": b + 1, **iliski})
    return {"kumeler": kumeler, "iliskiler": iliskiler, "tekrar_siniflari": _tekrar_siniflari(len(gruplar), iliskiler),
            "esikte": esikte, "kararlar": kararlar, "olcutler": olcutler}


# --------------------------------------------------------------------------
# 2. Section label against drawn section
# --------------------------------------------------------------------------

def kesit_etiketi_coz(metin):
    """``(code, long, short)`` of a vertical-element section label, else None.

    Sizes are returned as written (centimetres or millimetres are decided
    later, against the geometry).  Beam, slab and free texts give None.
    """
    m = _KESIT_ETIKETI.match((metin or "").upper().replace("\n", " "))
    if not m or not _DIKEY_KOD.match(m.group(1)):
        return None
    a, b = (float(v.replace(",", ".")) for v in m.group(3, 4))
    if not (a > 0 and b > 0):
        return None
    return f"{m.group(1)}{m.group(2)}", max(a, b), min(a, b)


def _kenar_uyumlu(yazilan, cizilen):
    return abs(yazilan - cizilen) <= max(_YUVARLAMA_CM, _ORAN_TOLERANSI * cizilen)


def _oran_uyumlu(yazilan_uzun, yazilan_kisa, uzun, kisa):
    """Unit-free: can the written ratio be the drawn ratio after rounding?"""
    pay = max(_YUVARLAMA_CM, _ORAN_TOLERANSI * yazilan_kisa)
    alt = max(yazilan_uzun - pay, 0.0) / (yazilan_kisa + pay)
    ust = (yazilan_uzun + pay) / max(yazilan_kisa - pay, 1e-12)
    return alt <= uzun / kisa <= ust


def _eslestir(elemanlar, etiketler, rakipler=None, eleman_rolu=None, etiket_rolu=None):
    """Mutually nearest element/label pairs with an unambiguous runner-up.

    ``elemanlar``: (x, y, long side); ``etiketler``: (x, y); ``rakipler``: centres of
    every other detected element a label may belong to instead (elements whose section
    cannot be compared: circles, polygons, unverified outlines).  A pair is kept only
    when the label is the element's nearest label, the element is the label's nearest
    element among ``elemanlar`` and ``rakipler``, the distance is within the search
    radius and, on both sides, the runner-up is clearly farther.  Returns index pairs.

    ``eleman_rolu`` / ``etiket_rolu`` (optional, one value per element / label; None =
    unknown): a label of one role (a wall code) is never a candidate of an element of
    another role (a column), in either direction.  The search is made among the
    candidates of the right role, so a label of another role written on an element
    neither pairs with it nor hides that element's own label (Astra B02).
    """
    def en_yakin_iki(nokta, adaylar, izinli=None):
        d = np.hypot(adaylar[:, 0] - nokta[0], adaylar[:, 1] - nokta[1])
        if izinli is not None:
            d = np.where(izinli, d, np.inf)
        sira = np.lexsort((np.arange(len(d)), d))[:2]
        return [(float(d[i]), int(i)) for i in sira if math.isfinite(d[i])]

    def roller(dizi, n, ek=0):
        if dizi is None:
            return None
        return np.asarray(list(dizi) + [None] * ek, dtype=object).reshape(n + ek)

    eleman_xy = np.asarray([(x, y) for x, y, _ in elemanlar], dtype=float).reshape(-1, 2)
    ek = 0
    if rakipler:
        ek = len(rakipler)
        eleman_xy = np.vstack([eleman_xy, np.asarray(rakipler, dtype=float).reshape(-1, 2)])
    etiket_xy = np.asarray(etiketler, dtype=float)
    e_rol = roller(eleman_rolu, len(elemanlar), ek)
    l_rol = roller(etiket_rolu, len(etiketler))

    def uyar(rol, karsi):
        if rol is None or karsi is None:
            return None
        return np.asarray([k is None or k == rol for k in karsi], dtype=bool)

    ciftler = []
    for ei, (ex, ey, uzun) in enumerate(elemanlar):
        yakin = en_yakin_iki((ex, ey), etiket_xy, uyar(None if e_rol is None else e_rol[ei], l_rol))
        if not yakin or yakin[0][0] > ETIKET_ARAMA_KATSAYISI * uzun:
            continue
        if len(yakin) > 1 and yakin[1][0] <= ETIKET_BELIRSIZLIK_ORANI * yakin[0][0]:
            continue
        li = yakin[0][1]
        geri = en_yakin_iki(etiketler[li], eleman_xy, uyar(None if l_rol is None else l_rol[li], e_rol))
        if not geri or geri[0][1] != ei:
            continue
        if len(geri) > 1 and geri[1][0] <= ETIKET_BELIRSIZLIK_ORANI * geri[0][0]:
            continue
        ciftler.append((ei, li))
    return ciftler


def _desteklenen_carpanlar(carpanlar):
    """Label factors shared by at least ``DESTEK_CARPAN_EN_AZ`` labels: the scales at which
    the drawing shows its sections (a plan and an enlarged detail have one each).

    The best supported value is taken first (most labels within the comparison
    allowance of it; the smaller value on a tie), its labels are removed, and so on.
    The result does not depend on the order of the labels.  Returns ``(mean, count)``.
    """
    kalan = sorted(carpanlar)
    sonuc = []
    while len(kalan) >= DESTEK_CARPAN_EN_AZ:
        en_iyi = None
        for c in kalan:
            uyeler = [v for v in kalan if abs(v - c) <= _ORAN_TOLERANSI * c]
            if en_iyi is None or len(uyeler) > len(en_iyi):
                en_iyi = uyeler
        if len(en_iyi) < DESTEK_CARPAN_EN_AZ:
            break
        sonuc.append((sum(en_iyi) / len(en_iyi), len(en_iyi)))
        for v in en_iyi:
            kalan.remove(v)
    return sorted(sonuc)


def kesit_etiketi_denetimi(dikey_elemanlar, etiketler, cm_per_birim=None):
    """Compare section labels with the drawn sections they sit on.

    ``etiketler``: iterable of ``(x, y, text, handle)`` in the elements'
    coordinates.  ``cm_per_birim``: centimetres per drawing unit when the
    physical scale is trusted, else None.

    Which label belongs to which element is known only from position, and position is
    weak evidence: the label of an element that was not detected (a wall drawn as open
    lines) sits next to a detected column just as its own label would.  The check
    therefore asks the drawing itself, family by family.  A family is the letters of the
    code ("S", "SZ", "PB").  A label AGREES when its sides equal the drawn sides at a
    factor the drawing supports: a factor shared by at least ``DESTEK_CARPAN_EN_AZ``
    labels, or the declared unit when the scale is trusted.  A family in which at least
    ``ETIKET_AILE_EN_AZ`` labels agree has shown that its labels are found next to the
    elements they describe; every disagreement of that family is then reported with its
    element, however many there are.  The disagreements of a family that never agrees
    are counted and reported together, without naming an element.

    No share of agreeing labels is required: a real mismatch is not hidden because
    other labels of the drawing also disagree, and adding a mismatch to a drawing never
    removes a finding that was there without it.

    Returns ``{"uyusmazliklar": [...], "ortak_carpan": {...} | None, "eslesen": n,
    "bildirilmeyen_aday": n, "aileler": [...], "desteklenen_carpanlar": [...]}``.
    Each mismatch: ``tur`` ("KENAR_ORANI": the written ratio cannot be the drawn one,
    whatever the scale; "OLCU": same shape, sides differ), ``guven`` ("YUKSEK" when one
    written side equals the drawn side, a tie between this label and this element that
    does not rest on position; else "ORTA") and ``gerekce``.
    """
    elemanlar, kaynak, rakipler = [], [], []
    for e in dikey_elemanlar:
        o = _olculebilir(e)
        if o is None or e.get("geometrik_sekil") != "DIKDORTGEN" or e.get("olcu_guveni") != "KESIN":
            m = _merkezli(e)
            if m is not None:
                rakipler.append((m[0], m[1]))
            continue
        elemanlar.append((o[0], o[1], o[3]))
        kaynak.append((e, o[2], o[3]))
    cozulen = []
    for x, y, metin, handle in etiketler:
        c = kesit_etiketi_coz(metin)
        if c is not None and all(map(math.isfinite, (x, y))):
            cozulen.append((float(x), float(y), c, str(metin).strip()[:60], handle))
    cozulen.sort(key=lambda item: (item[0], item[1], item[3], str(item[4])))
    bos = {"uyusmazliklar": [], "ortak_carpan": None, "eslesen": 0, "bildirilmeyen_aday": 0,
           "aileler": [], "desteklenen_carpanlar": []}
    if not elemanlar or not cozulen:
        return bos

    def rol(perde):
        return "PERDE" if perde else "KOLON"

    ciftler = _eslestir(elemanlar, [(c[0], c[1]) for c in cozulen], rakipler,
                        eleman_rolu=[None if e.get("sinif") is None else rol("PERDE" in str(e.get("sinif")))
                                     for e, _, _ in kaynak],
                        etiket_rolu=[rol(c[2][0].startswith(("P", "W", "SW"))) for c in cozulen])
    kayitlar, carpanlar = [], []
    for ei, li in ciftler:
        eleman, kisa, uzun = kaynak[ei]
        _, _, (kod, y_uzun, y_kisa), metin, etiket_handle = cozulen[li]
        perde_etiketi = kod.startswith(("P", "W", "SW"))
        perde_sinifi = "PERDE" in str(eleman.get("sinif") or "")
        if eleman.get("sinif") is not None and perde_etiketi != perde_sinifi:
            continue  # a wall label beside a column (or the reverse) is another element's label
        kayit = {
            "handle": eleman.get("handle"), "merkez": [elemanlar[ei][0], elemanlar[ei][1]],
            "etiket_handle": etiket_handle, "etiket_metni": metin, "etiket_kodu": kod,
            "etiket_ailesi": _KOD_AILESI.match(kod).group(0),
            "yazilan_olculer": [y_kisa, y_uzun], "cizilen_olculer_ham": [kisa, uzun],
            "oran_uyumlu": _oran_uyumlu(y_uzun, y_kisa, uzun, kisa),
        }
        if kayit["oran_uyumlu"]:
            kayit["carpan"] = (y_uzun + y_kisa) / (uzun + kisa)
            carpanlar.append(kayit["carpan"])
        kayitlar.append(kayit)

    destek = _desteklenen_carpanlar(carpanlar)
    carpan_listesi = [c for c, _ in destek]
    if cm_per_birim is not None:
        # Labels in centimetres or in millimetres are both ordinary.
        carpan_listesi += [k * cm_per_birim for k in (1.0, 10.0)
                           if not any(abs(c - k * cm_per_birim) <= _ORAN_TOLERANSI * c for c in carpan_listesi)]

    def kenarlar(kayit, carpan):
        kisa, uzun = kayit["cizilen_olculer_ham"]
        y_kisa, y_uzun = kayit["yazilan_olculer"]
        return _kenar_uyumlu(y_kisa, kisa * carpan), _kenar_uyumlu(y_uzun, uzun * carpan)

    aileler = {}
    for kayit in kayitlar:
        durum = [kenarlar(kayit, c) for c in carpan_listesi]
        kayit["uyumlu"] = kayit["oran_uyumlu"] and any(a and b for a, b in durum)
        kayit["bir_kenar_uyumlu"] = any(a != b for a, b in durum)
        # Same shape and no scale to compare the sizes at (no factor shared by three
        # labels, no trusted unit): neither an agreement nor a disagreement.
        kayit["olculemedi"] = kayit["oran_uyumlu"] and not carpan_listesi
        aile = aileler.setdefault(kayit["etiket_ailesi"], {"aile": kayit["etiket_ailesi"], "eslesen": 0,
                                                             "uyumlu": 0, "aday": 0})
        aile["eslesen"] += 1
        if not kayit["olculemedi"]:
            aile["uyumlu" if kayit["uyumlu"] else "aday"] += 1

    uyusmazliklar, bildirilmeyen = [], 0
    for kayit in kayitlar:
        if kayit["uyumlu"] or kayit["olculemedi"]:
            continue
        aile = aileler[kayit["etiket_ailesi"]]
        if aile["uyumlu"] < ETIKET_AILE_EN_AZ:
            bildirilmeyen += 1
            continue
        gerekce = [f"AILE_UYUMLU:{aile['uyumlu']}/{aile['eslesen']}"]
        if kayit["bir_kenar_uyumlu"]:
            gerekce.append("BIR_KENAR_UYUMLU")
        cikti = {k: v for k, v in kayit.items() if k not in ("uyumlu", "oran_uyumlu", "bir_kenar_uyumlu", "olculemedi")}
        cikti.update(tur="OLCU" if kayit["oran_uyumlu"] else "KENAR_ORANI",
                     guven="YUKSEK" if kayit["bir_kenar_uyumlu"] else "ORTA", gerekce=gerekce,
                     desteklenen_carpanlar=list(carpan_listesi))
        uyusmazliklar.append(cikti)
    for aile in aileler.values():
        aile["adlandirildi"] = aile["uyumlu"] >= ETIKET_AILE_EN_AZ

    # A factor shared by most labels is a property of the drawing (its unit or scale).
    # This statement is about the drawing as a whole, so it does need most labels.
    ortak_kaydi = None
    if cm_per_birim is not None and len(carpanlar) >= ORTAK_CARPAN_EN_AZ:
        orta = median(carpanlar)
        uyanlar = [c for c in carpanlar if abs(c - orta) <= _ORAN_TOLERANSI * orta]
        if len(uyanlar) >= ORTAK_CARPAN_PAYI * len(carpanlar):
            ortak = sum(uyanlar) / len(uyanlar)
            if not any(abs(ortak - k * cm_per_birim) <= _ORAN_TOLERANSI * k * cm_per_birim for k in (1.0, 10.0)):
                ortak_kaydi = {"carpan": ortak, "beklenen_carpan": cm_per_birim, "etiket_adedi": len(carpanlar)}
    return {"uyusmazliklar": uyusmazliklar, "ortak_carpan": ortak_kaydi, "eslesen": len(ciftler),
            "bildirilmeyen_aday": bildirilmeyen,
            "aileler": [aileler[ad] for ad in sorted(aileler)],
            "desteklenen_carpanlar": [{"carpan": c, "etiket_adedi": n} for c, n in destek]}
