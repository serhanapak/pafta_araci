"""One rule for "is this block transformation usable?" (docs section 85.1).

A scale factor has no unit and no natural lower bound: a block drawn in
millimetres and inserted at 1e-7 into a drawing in hundreds of kilometres is
legitimate, while a factor of 1e-3 can already destroy a small symbol placed
far from the origin. Fixed thresholds (1e-6 at the top level, 1e-12 below it)
therefore gave different answers to the same geometry. The rule here looks at
what the transformation DOES to the block's content:

* ``SONLU_DEGIL``      a matrix entry or an image coordinate is not finite;
* ``TEKIL``            an axis has length zero, or the images of the two axes
                       are parallel within the precision kept: the plane
                       collapses onto a line or a point;
* ``COZUNURLUK_ALTI``  the image of the content is smaller, along an axis the
                       content extends in, than ``2**COZUNURLUK_BIT`` units in
                       the last place of the image coordinates: fewer than
                       that many bits of the shape survive in a double;
* ``GECERLI``          otherwise.

The matrix is the ACCUMULATED block-to-WCS matrix, so a chain such as
1e-8 x 1e8 is judged by its product, not by its smallest link. Without a
content box (empty block, unreadable content) only the first two tests apply.
"""
from __future__ import annotations

import math

from ezdxf.math import Matrix44

from pafta.onbellek import yuva
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

GECERLI, SONLU_DEGIL, TEKIL, COZUNURLUK_ALTI = "GECERLI", "SONLU_DEGIL", "TEKIL", "COZUNURLUK_ALTI"
COZUNURLUK_BIT = 12
from pafta.onbellek import KimlikDeposu as _KimlikDeposu  # noqa: E402

# Outside an analysis block: weak, so a block (and its drawing) is never kept alive by its box.
_ZAYIF_KUTULAR = _KimlikDeposu()


def _nokta_ekle(kutu, x, y):
    if x < kutu[0]:
        kutu[0] = x
    if x > kutu[2]:
        kutu[2] = x
    if y < kutu[1]:
        kutu[1] = y
    if y > kutu[3]:
        kutu[3] = y


def _icerik_noktalari(entity, kutu):
    """Control points of one direct child, in block coordinates (extrusion is
    ignored: only the SIZE of the content matters here, and mirroring keeps it)."""
    tur = entity.dxftype()
    dxf = entity.dxf
    if tur == "LINE":
        _nokta_ekle(kutu, dxf.start.x, dxf.start.y)
        _nokta_ekle(kutu, dxf.end.x, dxf.end.y)
    elif tur == "LWPOLYLINE":
        for x, y in entity.get_points("xy"):
            _nokta_ekle(kutu, x, y)
    elif tur in ("CIRCLE", "ARC"):
        c, r = dxf.center, abs(float(dxf.radius))
        _nokta_ekle(kutu, c.x - r, c.y - r)
        _nokta_ekle(kutu, c.x + r, c.y + r)
    elif tur in ("TEXT", "MTEXT", "ATTDEF", "INSERT", "POINT"):
        p = dxf.get("location" if tur == "POINT" else "insert")
        if p is not None:
            _nokta_ekle(kutu, p.x, p.y)
            # (asking a TEXT for "char_height" raises: each type has its own attribute)
            h = (float(dxf.get("char_height" if tur == "MTEXT" else "height", 0.0) or 0.0)
                 if tur in ("TEXT", "MTEXT", "ATTDEF") else 0.0)
            if h:
                _nokta_ekle(kutu, p.x + h, p.y + h)
    elif tur == "HATCH":
        for yol in entity.paths:
            for v in getattr(yol, "vertices", ()):
                _nokta_ekle(kutu, v[0], v[1])
            for kenar in getattr(yol, "edges", ()):
                for ad in ("start", "end", "center"):
                    p = getattr(kenar, ad, None)
                    if p is not None:
                        _nokta_ekle(kutu, p[0], p[1])
    elif tur == "POLYLINE":
        for v in entity.vertices:
            _nokta_ekle(kutu, v.dxf.location.x, v.dxf.location.y)
    elif tur in ("SOLID", "TRACE", "3DFACE"):
        for ad in ("vtx0", "vtx1", "vtx2", "vtx3"):
            p = dxf.get(ad)
            if p is not None:
                _nokta_ekle(kutu, p.x, p.y)
    elif tur == "ELLIPSE":
        c, a = dxf.center, dxf.major_axis
        r = math.hypot(a.x, a.y)
        _nokta_ekle(kutu, c.x - r, c.y - r)
        _nokta_ekle(kutu, c.x + r, c.y + r)


def blok_icerik_kutusu(blok):
    """(x0, y0, x1, y1) over the direct children of a block definition, or None.

    Read once per analysis and block definition. A nested reference adds its
    insertion point only: its own content is judged at its own level.
    """
    if blok is None:
        return None
    depo = yuva("donusum.icerik_kutusu", None)
    if depo is None:
        kayit = _ZAYIF_KUTULAR.al(blok)
        if kayit is not None and kayit[1] == len(blok):     # a definition that changed is read again
            return kayit[0]
    else:
        kayit = depo.get(id(blok))
        if kayit is not None and kayit[0] is blok and kayit[2] == len(blok):
            return kayit[1]
    kutu = [math.inf, math.inf, -math.inf, -math.inf]
    try:
        for entity in blok:
            try:
                _icerik_noktalari(entity, kutu)
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001 - one unreadable child does not hide the others
                continue
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001
        kutu = None
    sonuc = tuple(kutu) if kutu is not None and all(math.isfinite(v) for v in kutu) else None
    if depo is None:
        _ZAYIF_KUTULAR.koy(blok, (sonuc, len(blok)))
        return sonuc
    if len(depo) > 4096:
        depo.clear()
    depo[id(blok)] = (blok, sonuc, len(blok))
    return sonuc


def donusum_durumu(m: Matrix44, kutu=None, *, bit: int = COZUNURLUK_BIT, ek_buyukluk: float = 0.0) -> str:
    """Class of the block-to-WCS matrix ``m`` for content with box ``kutu`` (block coordinates).

    ``ek_buyukluk`` adds to the coordinate magnitude (e.g. the span of a MINSERT
    grid whose cells are judged together); ``bit`` raises the required margin.
    """
    r0, r1, r3 = m.get_row(0), m.get_row(1), m.get_row(3)
    ax, ay, bx, by, tx, ty = r0[0], r0[1], r1[0], r1[1], r3[0], r3[1]
    if not all(math.isfinite(v) for v in (ax, ay, bx, by, tx, ty, r0[2], r1[2], r3[2])):
        return SONLU_DEGIL
    lx, ly = math.hypot(ax, ay), math.hypot(bx, by)
    if not (math.isfinite(lx) and math.isfinite(ly)):
        return SONLU_DEGIL
    if lx == 0.0 or ly == 0.0:
        return TEKIL
    # Sine of the angle between the two axis images, from unit vectors so that a
    # very small or very large (but proportionate) scale does not under/overflow.
    if abs((ax / lx) * (by / ly) - (ay / lx) * (bx / ly)) <= math.ldexp(1.0, bit - 52):
        return TEKIL
    if kutu is None:
        return GECERLI
    x0, y0, x1, y1 = kutu
    buyukluk = ek_buyukluk
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        u, v = x * ax + y * bx + tx, x * ay + y * by + ty
        if not (math.isfinite(u) and math.isfinite(v)):
            return SONLU_DEGIL
        buyukluk = max(buyukluk, abs(u), abs(v))
    if buyukluk == 0.0:
        return GECERLI
    esik = math.ldexp(math.ulp(buyukluk), bit)
    if not math.isfinite(esik):
        return SONLU_DEGIL
    # Every direction the content extends in must survive. An extent that is
    # already below the same margin in the block's OWN coordinates is rounding
    # noise, not a direction: child references on one line were stored with a
    # 5e-14 spread at 0.2 on a real sheet, and 125 valid references were
    # excluded because that "height" did not survive at x = 1789.
    # A direction counts only if the content itself resolves it: wider than the
    # rounding margin of its own coordinates AND wider than 2^-bit of its own
    # largest extent. Below that the content is a line (or a point) in that
    # direction before any placement; losing it at a large WCS coordinate is
    # what happens to any thin entity there, not a sign of an unusable
    # transform. (Real sheet: child references on one line with a 5e-14
    # spread; audit 2026-12-11: a nearly vertical line, 1e-7 wide and 500
    # long, placed with the identity at (4e5, 4e6) excluded the reference.)
    # The rule only looks at the content's own proportions: it does not depend
    # on the drawing unit or on the reference's scale.
    en_buyuk = max(x1 - x0, y1 - y0)
    kaynak_esik = max(math.ldexp(math.ulp(max(abs(x0), abs(y0), abs(x1), abs(y1))), bit),
                      math.ldexp(en_buyuk, -bit))
    if ((x1 - x0 > kaynak_esik and (x1 - x0) * lx <= esik)
            or (y1 - y0 > kaynak_esik and (y1 - y0) * ly <= esik)):
        return COZUNURLUK_ALTI
    return GECERLI
    kalan = [ext * l > esik for ext, l in yonler]
    # The whole content collapses: nothing of it can be told apart any more.
    if not any(kalan):
        return COZUNURLUK_ALTI
    # One direction is lost. That is the TRANSFORM's doing only when the same
    # extent would have survived under the other axis's scale (an anisotropic
    # squeeze). A content that is merely thin (a nearly vertical line, 1e-7
    # wide) loses its thinness at any large coordinate under a plain placement:
    # the reference is valid, and was wrongly excluded before (audit 2026-12-11).
    buyuk = max(lx, ly)
    for (ext, l), kaldi in zip(yonler, kalan):
        if not kaldi and ext * buyuk > esik:
            return COZUNURLUK_ALTI
    return GECERLI


def referans_durumu(ref, ust_matris: Matrix44 | None = None, **secenek) -> str:
    """Class of one block reference; ``ust_matris`` is the parents' accumulated matrix."""
    try:
        m = ref.matrix44()
        if ust_matris is not None:
            m = m @ ust_matris
        return donusum_durumu(m, blok_icerik_kutusu(ref.block()), **secenek)
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - an unreadable reference is never treated as usable
        return SONLU_DEGIL


def referans_gecerli(ref, ust_matris: Matrix44 | None = None) -> bool:
    return referans_durumu(ref, ust_matris) == GECERLI
