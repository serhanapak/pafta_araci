"""Beam pairing must not depend on where the drawing lies (translation invariance).

Risk covered: the pairing broad phase filed each face by its offset from the
WCS origin along its OWN normal; two faces d radians apart then differ by about
d x (distance from origin), and a pair the exact test accepts was never
compared far from the origin (missed beams; one beam split into two axes over
the same source lines). The reference here is the same input moved back near
the origin: a translation changes no relative geometry, so the set of paired
source lines and the axes (moved back) must be the same. Seeds are the golden
record's (tools/kiris_altin_kayit.py); the listed indices all failed before
the fix (old engine: far != near), measured on 2026-12-11.
"""
import math
import statistics

import pytest

from pafta import kiris as _kiris
from tools import kiris_altin_kayit as kayit

MOVES = [(250000.3, 410000.7), (-3.1e6, 2.7e6), (1234.567, -987.654)]


def _tasi(args, kwargs, d):
    t = lambda p: (p[0] - d[0], p[1] - d[1])
    lines, handles, ayar, centres = args
    kw = dict(kwargs)
    kw.pop("iptal_kontrol", None)
    kw.pop("_olcum", None)
    if "destek_cizgileri" in kw:
        kw["destek_cizgileri"] = [(t(p), t(q), h, layer) for p, q, h, layer in kw["destek_cizgileri"]]
    if "kaynak_kiris_etiketleri" in kw:
        moved = []
        for item in kw["kaynak_kiris_etiketleri"]:
            item = dict(item)
            item["wcs"] = t(item["wcs"])
            if item.get("wcs_orta") is not None:
                item["wcs_orta"] = t(item["wcs_orta"])
            moved.append(item)
        kw["kaynak_kiris_etiketleri"] = moved
    return ([(t(p), t(q)) for p, q in lines], handles, ayar, [t(c) for c in centres]), kw


def _sonuc(args, kw, d):
    axes, sources = _kiris._parcalari_ve_ciftleri_bul(*args, **kw)[:2]
    # 1e-3 drawing units: far below any tolerance, far above the rounding of a 1e6 coordinate
    return sorted((tuple(sorted(map(str, s))),
                   tuple(sorted((round(a[0] + d[0], 3), round(a[1] + d[1], 3)) for a in ax)))
                  for s, ax in zip(sources, axes))


def _girdi(index, buyuk):
    return kayit.buyuk_girdi(index, 40 + 30 * (index % 5)) if buyuk else kayit.girdi(index)


@pytest.mark.parametrize("index,buyuk", [(85, False), (94, False), (133, False), (152, False),
                                         (201, False), (2108, False), (107, True), (49, True)])
def test_eslestirme_otelemeden_bagimsiz(index, buyuk):
    args, kwargs, _ = _girdi(index, buyuk)
    points = [c for p, q in args[0] for c in (p, q)]
    mx = statistics.median(p[0] for p in points)
    my = statistics.median(p[1] for p in points)
    d = min(MOVES, key=lambda m: math.hypot(m[0] - mx, m[1] - my))
    uzak = _sonuc(*_tasi(args, kwargs, (0.0, 0.0)), (0.0, 0.0))
    yakin = _sonuc(*_tasi(args, kwargs, d), d)
    assert uzak == yakin
