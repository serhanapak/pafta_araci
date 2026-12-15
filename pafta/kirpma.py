"""Where an element lies relative to the XCLIP boundary of its block reference (docs section 84.2).

AutoCAD shows only the part of a clipped reference that lies inside its clip
boundary. Three answers are certain enough to act on, the fourth is not:

* ``ICERIDE``     the element's box lies wholly inside the boundary: it is visible as drawn;
* ``DISARIDA``    the box lies wholly outside: the element is not visible at all;
* ``KISMEN``      the box crosses or touches the boundary: only part is visible;
* ``COZULEMEDI``  the boundary could not be read reliably (unreadable filter,
                  inverted clip, clipped MINSERT, non-finite or degenerate
                  boundary): no statement about visibility is made.

The test uses the element's axis-aligned box against the boundary polygon in
WCS, so a slanted element whose box only crosses the boundary is ``KISMEN``
even when its outline does not: the error is always towards "uncertain".
Front/back clip planes act along Z and do not change a plan view.
"""
from __future__ import annotations

import math
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

ICERIDE, DISARIDA, KISMEN, COZULEMEDI, KIRPMA_YOK = "ICERIDE", "DISARIDA", "KISMEN", "COZULEMEDI", "KIRPMA_YOK"


def kirpma_siniri(ref):
    """(state, polygon): ``KIRPMA_YOK``, ``COZULEMEDI`` (polygon None) or ``"SINIR"`` with WCS (x, y) vertices."""
    try:
        from ezdxf.xclip import XClip
        kirpma = XClip(ref)
        if not kirpma.has_clipping_path:
            return KIRPMA_YOK, None
        if not kirpma.is_clipping_enabled:
            return KIRPMA_YOK, None            # XCLIP OFF: the whole reference is displayed
        if kirpma.is_inverted_clip:
            return COZULEMEDI, None
        if int(ref.dxf.get("row_count", 1) or 1) > 1 or int(ref.dxf.get("column_count", 1) or 1) > 1:
            return COZULEMEDI, None
        yol = kirpma.get_wcs_clipping_path()
        if yol.is_inverted_clip or yol.inverted_clip:
            return COZULEMEDI, None
        cokgen = [(float(v.x), float(v.y)) for v in yol.vertices]
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - an unreadable clip is never treated as "no clip"
        return COZULEMEDI, None
    if len(cokgen) < 3 or not all(math.isfinite(c) for p in cokgen for c in p):
        return COZULEMEDI, None
    # shoelace on coordinates relative to the first vertex: at large WCS offsets the absolute
    # products (~1e16 at 1e8) lose the whole area to rounding (the area itself is translation-invariant)
    ox, oy = cokgen[0]
    yerel = [(x - ox, y - oy) for x, y in cokgen]
    alan = 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(yerel, yerel[1:] + yerel[:1]))
    if not math.isfinite(alan) or alan == 0.0:
        return COZULEMEDI, None
    return "SINIR", cokgen


def _icinde(p, cokgen):
    x, y = p
    ic = False
    for (x1, y1), (x2, y2) in zip(cokgen, cokgen[1:] + cokgen[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            ic = not ic
    return ic


def _parca_kutuya_degiyor(a, b, kutu):
    """Does segment a-b touch the closed box? (Liang-Barsky; touching counts.)"""
    x0, y0, x1, y1 = kutu
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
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


def kutu_durumu(kutu, cokgen):
    """``ICERIDE`` / ``DISARIDA`` / ``KISMEN`` for a box (x0, y0, x1, y1) against a simple polygon.

    A box that touches the boundary within a small relative margin is
    ``KISMEN``: the two certain answers are given only with clearance.
    """
    x0, y0, x1, y1 = (float(v) for v in kutu)
    if not all(math.isfinite(v) for v in (x0, y0, x1, y1)) or x1 < x0 or y1 < y0:
        return COZULEMEDI
    buyukluk = max(1.0, abs(x0), abs(y0), abs(x1), abs(y1), *(abs(c) for p in cokgen for c in p))
    pay = 1e-9 * buyukluk
    genis = (x0 - pay, y0 - pay, x1 + pay, y1 + pay)
    kenarlar = list(zip(cokgen, cokgen[1:] + cokgen[:1]))
    if any(_parca_kutuya_degiyor(a, b, genis) for a, b in kenarlar):
        return KISMEN                      # the boundary passes through (or along) the box
    # No boundary edge reaches the box: it is wholly on one side.
    return ICERIDE if _icinde(((x0 + x1) / 2, (y0 + y1) / 2), cokgen) else DISARIDA


def eleman_durumu(ref, noktalar):
    """Visibility class of an element given by its WCS points inside reference ``ref``."""
    durum, cokgen = kirpma_siniri(ref)
    if durum in (KIRPMA_YOK, COZULEMEDI):
        return durum
    try:
        xs = [float(p[0]) for p in noktalar]
        ys = [float(p[1]) for p in noktalar]
    except (TypeError, ValueError, IndexError):
        return COZULEMEDI
    if not xs:
        return COZULEMEDI
    return kutu_durumu((min(xs), min(ys), max(xs), max(ys)), cokgen)
