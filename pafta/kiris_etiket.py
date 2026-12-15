"""Beam layer named by the author's own beam labels (docs §37).

Sheets drawn with pen layers (Sta4CAD PENC2/PENC3/PENC4) have no layer called
beam. Their beam labels still say where the beams are: "K301 (25/50)" sits
between the two edge lines of a 25 cm wide beam. At a known scale the layer
holding such a pair, parallel to the label and spaced by its width, is the
beam layer. Only a suggestion: it is applied together with the label scale
the user accepts, and the report names the layer and the vote.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field

from pafta.geometri import metin_wcs_noktasi, metin_wcs_yonu
from pafta.katman import _siniflandir, kesit_detay_katmani_mi
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

# "K301 (25/50)", "KB12 25/60", "K-104 (30x60)": code, then width/depth in cm.
_KIRIS_ETIKETI = re.compile(r"^\s*K[A-Z]?[-\s]?\d{1,4}[A-Z']?\s*\(?\s*(\d{2,3})\s*[/xX×]\s*(\d{2,3})\s*\)?")
# Beam widths a label plausibly states, in cm.
_GENISLIK_CM = (15, 150)
# Line spacing must equal width/scale within this fraction (+/-0.5 cm rounding
# of a 25 cm beam is 2 %; 3 % allows for drafting).
_ARALIK_TOLERANSI = 0.03
# Parallel means |cos| above this (about 2.5 degrees).
_PARALEL_COS = 0.999
MIN_OY = 5
# The winning layer must hold at least this share of all votes.
MIN_PAY = 0.6


@dataclass(frozen=True)
class KirisKatmaniOnerisi:
    durum: str  # ONERI, YETERSIZ, CELISKILI
    katman: str | None = None
    oy: int = 0
    etiket_adedi: int = 0
    dagilim: tuple = field(default_factory=tuple)

    def ozet(self) -> dict:
        return {"durum": self.durum, "katman": self.katman, "oy": self.oy,
                "etiket_adedi": self.etiket_adedi, "dagilim": [list(x) for x in self.dagilim]}


def _metin(e):
    try:
        return e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001
        return ""


def _etiketler(msp):
    for e in msp.query("TEXT MTEXT"):
        m = _KIRIS_ETIKETI.match(_metin(e) or "")
        if not m:
            continue
        a, b = int(m.group(1)), int(m.group(2))
        genislik = a  # TR convention b/h: the first number is the width ("(60/25)" is a flat beam)
        if not (_GENISLIK_CM[0] <= genislik <= _GENISLIK_CM[1]):
            continue
        # Where the tag stands and which way it runs in the plan: an MTEXT
        # direction vector and a TEXT on a mirrored plane are read as drawn.
        try:
            p = metin_wcs_noktasi(e)
            yon = metin_wcs_yonu(e)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        if yon is None:
            continue
        yield _metin(e) or "", (float(p.x), float(p.y), yon[0], yon[1], genislik)


def _cizgiler(msp):
    """Straight plan segments as (layer, x0, y0, dx, dy, L) in WCS.

    LINE points are WCS. LWPOLYLINE vertices are OCS: a mirrored outline
    (extrusion (0,0,-1)) has its x negated (CD-09), so they are taken to WCS
    through the entity's OCS; an outline on any other plane is skipped. A
    bulged segment is an arc, not a face (CD-04): only straight segments of a
    polyline are yielded.
    """
    for e in msp.query("LINE"):
        try:
            a, b = e.dxf.start, e.dxf.end
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        L = math.hypot(b.x - a.x, b.y - a.y)
        if L > 0 and math.isfinite(L):
            yield e.dxf.layer, float(a.x), float(a.y), (b.x - a.x) / L, (b.y - a.y) / L, L
    for e in msp.query("LWPOLYLINE"):
        try:
            ext = tuple(float(v) for v in e.dxf.get("extrusion", (0, 0, 1)))
            if ext not in ((0.0, 0.0, 1.0), (0.0, 0.0, -1.0)):
                continue
            raw = list(e.get_points("xyb"))
            ocs = e.ocs()
            elev = float(e.dxf.get("elevation", 0.0))
            pts = [ocs.to_wcs((float(p[0]), float(p[1]), elev)) for p in raw]
            pts = [(float(p.x), float(p.y)) for p in pts]
            bulges = [float(p[2]) for p in raw]
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        if e.closed and pts:
            pts.append(pts[0])
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
            if abs(bulges[i]) > 1e-12:
                continue
            L = math.hypot(x1 - x0, y1 - y0)
            if L > 0 and math.isfinite(L):
                yield e.dxf.layer, x0, y0, (x1 - x0) / L, (y1 - y0) / L, L


def _boyuna_aralik(x0, y0, dx, dy, L, ux, uy):
    """Interval a segment covers along the label direction (ux, uy)."""
    a = x0 * ux + y0 * uy
    b = a + L * (dx * ux + dy * uy)
    return (a, b) if a <= b else (b, a)


def _boyuna_ortusur(i1, i2):
    """CD-10: two faces of one element share a positive stretch along it."""
    return min(i1[1], i2[1]) - max(i1[0], i2[0]) > 0.0


def _tekil_etiketler(etiketler):
    """CD-11: identical copies of one tag at one place are one observation.

    The key is the normalised tag text and its exact plan position and
    direction; different tags at one place, and one tag at different places,
    stay separate observations.
    """
    gorulen = {}
    for metin, kayit in etiketler:
        gorulen.setdefault((" ".join(metin.upper().split()), kayit), kayit)
    return list(gorulen.values())


def _komsu_cizgiler(izgara, genis, gx, gy):
    """Segments indexed in the 3x3 cells around (gx, gy), then the long ones."""
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            yield from izgara.get((gx + i, gy + j), ())
    yield from genis


def kiris_katmani_onerisi(doc, cm_per_birim: float) -> KirisKatmaniOnerisi:
    """Vote per beam label for the layer whose parallel line pair it sits between."""
    if not (cm_per_birim and math.isfinite(cm_per_birim) and cm_per_birim > 0):
        return KirisKatmaniOnerisi("YETERSIZ")
    msp = doc.modelspace()
    etiketler = _tekil_etiketler(_etiketler(msp))
    if len(etiketler) < MIN_OY:
        return KirisKatmaniOnerisi("YETERSIZ", etiket_adedi=len(etiketler))
    genislikler = sorted(g for *_r, g in etiketler)
    hucre = 4 * genislikler[-1] / cm_per_birim
    izgara: dict = {}
    genis: list = []
    for c in _cizgiler(msp):
        _lay, x0, y0, dx, dy, L = c
        # Index every cell the segment passes through (sampled at cell size).
        adim = max(1, int(L / hucre) + 1)
        if adim > 4096:  # longer than 4096 cells: kept aside, checked for every label
            genis.append(c)
            continue
        anahtarlar = {(math.floor((x0 + dx * L * i / adim) / hucre), math.floor((y0 + dy * L * i / adim) / hucre))
                      for i in range(adim + 1)}
        for k in anahtarlar:
            izgara.setdefault(k, []).append(c)
    oylar: Counter = Counter()
    gorunus: dict = {}
    for x, y, ux, uy, genislik in etiketler:
        aralik = genislik / cm_per_birim
        gx, gy = math.floor(x / hucre), math.floor(y / hucre)
        yakin = []
        gorulen = set()
        for c in _komsu_cizgiler(izgara, genis, gx, gy):
                    if id(c) in gorulen:
                        continue
                    gorulen.add(id(c))
                    lay, x0, y0, dx, dy, L = c
                    alignment = dx * ux + dy * uy
                    if abs(alignment) < _PARALEL_COS:
                        continue
                    s = (x - x0) * dx + (y - y0) * dy
                    if not (-aralik <= s <= L + aralik):
                        continue
                    d = (x - x0) * (-dy) + (y - y0) * dx
                    # CD-08: offsets against one common normal. A reversed
                    # face used to flip the sign of only its own offset.
                    if alignment < 0:
                        d = -d
                    if abs(d) <= 3 * aralik:
                        yakin.append((lay, d, _boyuna_aralik(x0, y0, dx, dy, L, ux, uy)))
        katmanlar = set()
        for a in range(len(yakin)):
            for b in range(a + 1, len(yakin)):
                (l1, d1, i1), (l2, d2, i2) = yakin[a], yakin[b]
                if (l1 == l2 and abs(abs(d1 - d2) - aralik) <= _ARALIK_TOLERANSI * aralik
                        and _boyuna_ortusur(i1, i2)):
                    katmanlar.add(l1)
        for lay in sorted(katmanlar):      # set order differs from run to run (string hashing)
            if gorunus.setdefault(lay, kesit_detay_katmani_mi(lay) and "KIRIS" not in _siniflandir(lay)):
                continue
            oylar[lay] += 1
    if not oylar:
        return KirisKatmaniOnerisi("YETERSIZ", etiket_adedi=len(etiketler))
    # Ties are ordered by layer name: the report must not depend on the run.
    sirali = sorted(oylar.items(), key=lambda kv: (-kv[1], kv[0]))
    dagilim = tuple(sirali[:4])
    katman, oy = sirali[0]
    if oy < MIN_OY:
        return KirisKatmaniOnerisi("YETERSIZ", oy=oy, etiket_adedi=len(etiketler), dagilim=dagilim)
    if oy < MIN_PAY * sum(oylar.values()):
        return KirisKatmaniOnerisi("CELISKILI", oy=oy, etiket_adedi=len(etiketler), dagilim=dagilim)
    return KirisKatmaniOnerisi("ONERI", katman, oy, len(etiketler), dagilim)
