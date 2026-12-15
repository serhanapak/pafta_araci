"""Wall strips drawn as open face pairs on the column layer, read without any label.

Some offices draw a basement wall as two parallel lines on the layer of the
vertical elements, running from column to column, and write its tag beside it
(2026-12-14 audit, P039: 21 walls). The column stage reads closed outlines
only, so these walls were found only when their tags could be read. The tag is
not needed: the layer says "vertical element", the two faces give thickness
and length, and the wall definition of the active code profile decides.

A strip is reported only when all of these hold:

* both faces are straight open segments (LINE, or a segment of an open
  LWPOLYLINE) on the same given layer, parallel, nothing of that layer between
  them over their common stretch;
* their distance is a wall thickness (the range of the tagged rule) and the
  common stretch covers the shorter face;
* thickness and common stretch satisfy the active profile's wall ratio
  (``perde.perde_orani_sinifla``); a shorter pair is not a wall by that
  definition and is left alone;
* the two faces' distance, measured at both ends of the common stretch,
  is the same within 5 % (crossing or diverging faces have no thickness);
* at least one end of the strip stands at a measured vertical element, or at
  the end of a strip that itself reaches one; strips that only stand at each
  other are stray line pairs, not walls. Exact copies of a face count once.

Raw WCS units. The result uses the tagged rule's record with an empty tag.
"""
from __future__ import annotations

import math

from pafta.geometri import (genislik_sinirlari, koordinat_buyuklugu, sekil_kutusu, sekle_isaretli_uzaklik,
                            tasiyici_sekli)
from pafta.perde import perde_orani_sinifla
from pafta.perde_etiket import _KALINLIK_CM, _PARALEL_COS, EtiketliPerdeSeridi
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

_ORTAK_PAY = 0.9          # the common stretch covers at least this share of the shorter face
_UC_PAYI = 1.0            # an end "stands at" an element within one wall thickness
_AZAMI_HUCRE = 2000       # longest face, in grid cells of the largest wall thickness
_SAPMA_PAYI = 0.05        # the two faces' distance may differ by this share of the thickness along the strip


def _acik_cizgiler(msp, katmanlar):
    """(handle, layer, x0, y0, dx, dy, L) of open straight segments on ``katmanlar``."""
    istenen = {str(k).casefold() for k in katmanlar}
    for e in msp.query("LINE LWPOLYLINE"):
        try:
            lay = e.dxf.layer
            if str(lay).casefold() not in istenen:
                continue
            h = str(e.dxf.handle)
            if e.dxftype() == "LINE":
                a, b = e.dxf.start, e.dxf.end
                pts = [(float(a.x), float(a.y)), (float(b.x), float(b.y))]
                bulges = [0.0]
            else:
                if e.closed:
                    continue
                ext = tuple(float(v) for v in e.dxf.get("extrusion", (0, 0, 1)))
                if ext not in ((0.0, 0.0, 1.0), (0.0, 0.0, -1.0)):
                    continue
                raw = list(e.get_points("xyb"))
                ocs = e.ocs()
                elev = float(e.dxf.get("elevation", 0.0))
                wcs = [ocs.to_wcs((float(p[0]), float(p[1]), elev)) for p in raw]
                pts = [(float(p.x), float(p.y)) for p in wcs]
                # a polyline that returns to its start is a closed outline
                if len(pts) >= 4 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) == 0.0:
                    continue
                bulges = [float(p[2]) for p in raw]
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - an unreadable entity is not a wall face
            continue
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
            if abs(bulges[i]) > 1e-12:
                continue
            L = math.hypot(x1 - x0, y1 - y0)
            if L > 0 and math.isfinite(L):
                yield (h, i), lay, x0, y0, (x1 - x0) / L, (y1 - y0) / L, L


def acik_perde_seritleri(doc, cm_per_birim: float, katmanlar, kutular=(), oran_sarti=True) -> list[EtiketliPerdeSeridi]:
    """Label-free wall strips on ``katmanlar``; ``kutular`` are measured vertical element boxes.

    ``oran_sarti=False`` drops the wall-ratio condition (any face pair longer
    than its thickness): used only to ask whether a beam is equally a cut
    vertical element, never to make a wall.
    """
    if not (cm_per_birim and math.isfinite(cm_per_birim) and cm_per_birim > 0) or not katmanlar:
        return []
    t_min, t_max = _KALINLIK_CM[0] / cm_per_birim, _KALINLIK_CM[1] / cm_per_birim
    # An exact copy of a face (same layer, same two end points within
    # float noise) is one face: copies must not pair with each other or add
    # strips between themselves (2026-12-14 Astra audit A3).
    kopya_payi = 1e-6 * t_max
    tekil: dict = {}
    for c in _acik_cizgiler(doc.modelspace(), katmanlar):
        _k, lay, x0, y0, dx, dy, L = c
        a, b = (x0, y0), (x0 + dx * L, y0 + dy * L)
        a, b = sorted((a, b))
        if not all(math.isfinite(v) for v in (*a, *b)):
            continue
        anahtar = (str(lay).casefold(), round(a[0] / kopya_payi), round(a[1] / kopya_payi),
                   round(b[0] / kopya_payi), round(b[1] / kopya_payi))
        if anahtar not in tekil or c[0] < tekil[anahtar][0]:
            tekil[anahtar] = c
    # A face longer than _AZAMI_HUCRE grid cells (2 km at a 1 m maximum
    # thickness) is no wall face; dropping it bounds the grid cost (Astra A8).
    cizgiler = [tekil[k] for k in sorted(tekil, key=lambda k: tekil[k][0])
                if all(math.isfinite(v) for v in tekil[k][2:]) and tekil[k][6] / t_max <= _AZAMI_HUCRE]
    # A thickness drawn exactly on a limit (10 cm, 100 cm) is a difference of
    # projections: far from the origin it lands a few ULPs either side of the
    # limit (2026-12-14 Astra audit A8: 10 x 100 cm at 1e9 in metres was
    # lost). The limits are widened by floating-point noise only
    # (``genislik_sinirlari``), not by any drawing tolerance.
    buyukluk = koordinat_buyuklugu([(c[2], c[3]) for c in cizgiler]
                                   + [(c[2] + c[4] * c[6], c[3] + c[5] * c[6]) for c in cizgiler])
    t_min, t_max = genislik_sinirlari(t_min, t_max, buyukluk)
    if len(cizgiler) < 2:
        return []
    hucre = t_max
    izgara: dict = {}
    for n, c in enumerate(cizgiler):
        _k, _lay, x0, y0, dx, dy, L = c
        adim = max(1, int(L / hucre) + 1)
        for k in {(math.floor((x0 + dx * L * i / adim) / hucre), math.floor((y0 + dy * L * i / adim) / hucre))
                  for i in range(adim + 1)}:
            izgara.setdefault(k, []).append(n)

    def komsular(n):
        _k, _lay, x0, y0, dx, dy, L = cizgiler[n]
        adim = max(1, int(L / hucre) + 1)
        out = set()
        for i in range(adim + 1):
            gx = math.floor((x0 + dx * L * i / adim) / hucre)
            gy = math.floor((y0 + dy * L * i / adim) / hucre)
            for ix in (gx - 1, gx, gx + 1):
                for iy in (gy - 1, gy, gy + 1):
                    out.update(izgara.get((ix, iy), ()))
        out.discard(n)
        return sorted(out)

    adaylar: dict = {}
    for n, (k1, l1, x1, y1, dx1, dy1, L1) in enumerate(cizgiler):
        ux, uy = dx1, dy1
        nx, ny = -uy, ux
        o1 = x1 * nx + y1 * ny
        a1 = (x1 * ux + y1 * uy, x1 * ux + y1 * uy + L1)
        en_iyi = None
        paraleller = []
        for m in komsular(n):
            k2, l2, x2, y2, dx2, dy2, L2 = cizgiler[m]
            if l1 != l2 or abs(dx1 * dx2 + dy1 * dy2) < _PARALEL_COS:
                continue
            a2 = sorted((x2 * ux + y2 * uy, (x2 + dx2 * L2) * ux + (y2 + dy2 * L2) * uy))
            s0, s1 = max(a1[0], a2[0]), min(a1[1], a2[1])
            if s1 - s0 <= 0:
                continue
            # The partner's offset is measured at both ends of the common
            # stretch, not at its midpoint: a slightly tilted or crossing face
            # has no single thickness (2026-12-14 Astra audit A2).
            boy = dx2 * ux + dy2 * uy
            egim = (dx2 * nx + dy2 * ny) / boy
            o_a = x2 * nx + y2 * ny - o1
            s_a = x2 * ux + y2 * uy
            f0, f1 = o_a + egim * (s0 - s_a), o_a + egim * (s1 - s_a)
            paraleller.append(((f0 + f1) / 2, s0, s1, m, f0, f1))
        for fark, s0, s1, m, f0, f1 in paraleller:
            t = abs(fark)
            L2 = cizgiler[m][6]
            if not (t_min <= t <= t_max) or L1 > L2 * (1 + 1e-9):
                continue          # the shorter face looks for its partner
            if f0 * f1 <= 0 or abs(f0 - f1) > _SAPMA_PAYI * t or not (
                    t_min <= min(abs(f0), abs(f1)) and max(abs(f0), abs(f1)) <= t_max):
                continue          # faces cross or diverge: no measured thickness
            if s1 - s0 < _ORTAK_PAY * L1 or (
                    perde_orani_sinifla(t, s1 - s0) != "PERDE_ADAYI" if oran_sarti else s1 - s0 <= t):
                continue
            # nothing of the layer between the two faces over the common stretch
            if any(0 < f * (1 if fark > 0 else -1) < t * (1 - 1e-9) and min(e1, s1) - max(e0, s0) > 0
                   for f, e0, e1, _m, _f0, _f1 in paraleller):
                continue
            if en_iyi is None or t < en_iyi[0]:
                en_iyi = (t, m, o1 + fark, s0, s1)
        if en_iyi is None:
            continue
        t, m, o2, s0, s1 = en_iyi
        nokta = lambda s, o: (s * ux + o * nx, s * uy + o * ny)  # noqa: E731
        om = (o1 + o2) / 2
        anahtar = tuple(sorted((k1, cizgiler[m][0])))
        adaylar.setdefault(anahtar, (l1, (nokta(s0, o1), nokta(s1, o1), nokta(s1, o2), nokta(s0, o2)),
                                     t, s1 - s0, (nokta(s0, om), nokta(s1, om))))

    # A vertical element is its outline (a box given as four numbers is its
    # rectangle); its box only pre-filters (2026-12-14 Astra audit A8: the box
    # of a turned column made support depend on the drawing's rotation).
    sekiller = [s for s in (tasiyici_sekli(k) for k in kutular) if len(s) >= 3]
    sekil_kutulari = [sekil_kutusu(s) for s in sekiller]

    def kutuda(p, pay):
        return any(k[0] - pay <= p[0] <= k[2] + pay and k[1] - pay <= p[1] <= k[3] + pay
                   and sekle_isaretli_uzaklik(p, s) <= pay
                   for s, k in zip(sekiller, sekil_kutulari))

    # Support is reachability from a measured vertical element: a strip
    # stands at a box, or at the end of a strip that itself (through any
    # chain) stands at a box. Strips that only stand at each other support
    # nothing (2026-12-14 Astra audit A3: no circular support).
    dayali = {a for a, v in adaylar.items() if any(kutuda(p, _UC_PAYI * v[2]) for p in v[4])}
    kuyruk = sorted(dayali)
    while kuyruk:
        b = kuyruk.pop()
        for a, v in adaylar.items():
            if a in dayali:
                continue
            pay = _UC_PAYI * v[2] + v[2]
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) <= pay for q in adaylar[b][4] for p in v[4]):
                dayali.add(a)
                kuyruk.append(a)
    sonuc = []
    for anahtar in sorted(adaylar):
        lay, koseler, t, uzunluk, eksen = adaylar[anahtar]
        if anahtar not in dayali:
            continue
        handles = tuple(sorted({anahtar[0][0], anahtar[1][0]}))
        if len(handles) < 2:
            continue              # both faces from one polyline: an outline, not a wall between elements
        sonuc.append(EtiketliPerdeSeridi("", lay, handles, koseler, t, uzunluk, eksen,
                                         segmentler=tuple(sorted(anahtar))))
    return sonuc


def _etkin_kalem(doc, katman):
    """Dominant (colour, lineweight) of the open and closed lines on ``katman``, BYLAYER resolved.

    ``None`` when the layer has no lines or its lineweight is not explicit.
    """
    try:
        lay = doc.layers.get(katman)
        l_renk, l_kal = int(lay.dxf.get("color", 7)), int(lay.dxf.get("lineweight", -3))
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - a layer missing from the table has AutoCAD's defaults
        l_renk, l_kal = 7, -3
    sayim: dict = {}
    for e in doc.modelspace().query("LINE LWPOLYLINE"):
        try:
            if str(e.dxf.layer).casefold() != str(katman).casefold():
                continue
            renk = int(e.dxf.get("color", 256))
            kal = int(e.dxf.get("lineweight", -1))
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        renk = l_renk if renk in (0, 256) else renk
        kal = l_kal if kal == -1 else kal
        sayim[(abs(renk), kal)] = sayim.get((abs(renk), kal), 0) + 1
    if not sayim:
        return None
    kalem = max(sorted(sayim), key=lambda k: sayim[k])
    return kalem if kalem[1] >= 0 else None


def kesit_kalemli_kiris_katmanlari(doc, kiris_katmanlari, kolon_katmanlari) -> list:
    """Beam-role layers drawn with the pen of the measured column outlines.

    In a plan, the elements the plan cuts (columns, walls) are drawn with a
    heavier pen than the beams below the slab. Some offices put the walls on a
    second beam layer (2026-12-14 audit: P016/P026/G13 "BEAM4", colour 3,
    0.50 mm, the pen of the column outlines on "COLUMN4"; beams on "BEAM3",
    colour 2, 0.30 mm). Plan geometry alone does not separate a 25 cm wall
    from a 25 cm beam between the same columns; the pen group does, and it
    survives renamed layers.

    A beam layer is returned only when all of these hold: its pen (colour and
    explicit lineweight) equals the pen of a layer holding column outlines;
    another beam layer has lines with an explicit, strictly lighter
    lineweight. One beam layer, no explicit lineweights, or no lighter beam
    layer: nothing is returned.
    """
    kiris = [k for k in dict.fromkeys(kiris_katmanlari)]
    if len(kiris) < 2 or not kolon_katmanlari:
        return []
    kolon_kalemleri = {k for k in (_etkin_kalem(doc, lay) for lay in kolon_katmanlari) if k is not None}
    if not kolon_kalemleri:
        return []
    kalemler = {lay: _etkin_kalem(doc, lay) for lay in kiris}
    out = []
    for lay, kalem in kalemler.items():
        if kalem is None or kalem not in kolon_kalemleri:
            continue
        if any(k is not None and o != lay and k != kalem and k[1] < kalem[1] for o, k in kalemler.items()):
            out.append(lay)
    return out
