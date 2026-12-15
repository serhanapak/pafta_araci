"""Wall layer named by the author's own wall labels (docs §39).

Some sheets keep the walls on a layer whose name says nothing about walls
(P054: PANEL_DET3). Their wall tags still say where the walls are:
"PB33 (30/260)" is written beside two parallel faces 30 cm apart and 260 cm
long. At a known scale the layer holding such a pair is the wall layer.
Only used when no wall layer was found by name or chosen by the user; the
report names the layer and the vote.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field

from pafta.geometri import metin_wcs_noktasi, metin_wcs_yonu
from pafta.kiris_etiket import (_boyuna_aralik, _boyuna_ortusur, _cizgiler, _komsu_cizgiler, _metin,
                                _tekil_etiketler)
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

# "PB33 (30/260)", "P12 25/400", "SW3 30x250": code, then two sizes in cm.
_PERDE_ETIKETI = re.compile(
    r"^\s*(?:PB|P|SW|PD|PERDE)[-\s]?\d{1,4}[A-Z']?\s*\(?\s*(\d{2,3})\s*[/xX×]\s*(\d{2,4})\s*\)?")
# A wall tag states a long side at least this many times its thickness; a
# column tag ("P1 30x30" is a pilar in Spanish sheets) does not vote.
_MIN_ORAN = 4.0
_KALINLIK_CM = (10, 100)
_TOLERANS = 0.03
_PARALEL_COS = 0.999
MIN_OY = 5
MIN_PAY = 0.6
# The winning layer must explain at least half of all wall tags: G06 chose a
# glass facade layer ("CAM-PER") from 6 of 84 tags.
MIN_ETIKET_PAYI = 0.5


@dataclass(frozen=True)
class PerdeKatmaniOnerisi:
    durum: str  # ONERI, YETERSIZ, CELISKILI
    katman: str | None = None
    oy: int = 0
    etiket_adedi: int = 0
    dagilim: tuple = field(default_factory=tuple)

    def ozet(self) -> dict:
        return {"durum": self.durum, "katman": self.katman, "oy": self.oy,
                "etiket_adedi": self.etiket_adedi, "dagilim": [list(x) for x in self.dagilim]}


def _etiketler(msp):
    for e in msp.query("TEXT MTEXT"):
        m = _PERDE_ETIKETI.match((_metin(e) or "").upper())
        if not m:
            continue
        a, b = int(m.group(1)), int(m.group(2))
        kalinlik, boy = min(a, b), max(a, b)
        if not (_KALINLIK_CM[0] <= kalinlik <= _KALINLIK_CM[1]) or boy < _MIN_ORAN * kalinlik:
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
        yield _metin(e) or "", (float(p.x), float(p.y), yon[0], yon[1], kalinlik, boy)


def perde_katmani_onerisi(doc, cm_per_birim: float, haric=()) -> PerdeKatmaniOnerisi:
    """Vote per wall tag for the layer with a parallel face pair of its two sizes."""
    if not (cm_per_birim and math.isfinite(cm_per_birim) and cm_per_birim > 0):
        return PerdeKatmaniOnerisi("YETERSIZ")
    msp = doc.modelspace()
    etiketler = _tekil_etiketler(_etiketler(msp))
    if len(etiketler) < MIN_OY:
        return PerdeKatmaniOnerisi("YETERSIZ", etiket_adedi=len(etiketler))
    haric = {str(k).casefold() for k in haric}
    hucre = 4 * max(k for *_r, k, _b in etiketler) / cm_per_birim
    izgara: dict = {}
    genis: list = []
    for c in _cizgiler(msp):
        lay, x0, y0, dx, dy, L = c
        if str(lay).casefold() in haric:
            continue
        adim = max(1, int(L / hucre) + 1)
        if adim > 4096:  # longer than 4096 cells: kept aside, checked for every label
            genis.append(c)
            continue
        for k in {(math.floor((x0 + dx * L * i / adim) / hucre), math.floor((y0 + dy * L * i / adim) / hucre))
                  for i in range(adim + 1)}:
            izgara.setdefault(k, []).append(c)
    oylar: Counter = Counter()
    for x, y, ux, uy, kalinlik, boy in etiketler:
        aralik, uzunluk = kalinlik / cm_per_birim, boy / cm_per_birim
        gx, gy = math.floor(x / hucre), math.floor(y / hucre)
        yakin, gorulen = [], set()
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
                    # Both faces must use normals in the same hemisphere.
                    # Reversing LINE endpoints (or traversing opposite sides
                    # of a closed polyline) must not reverse just one offset.
                    if alignment < 0:
                        d = -d
                    if abs(d) <= 4 * aralik:
                        yakin.append((lay, d, L, _boyuna_aralik(x0, y0, dx, dy, L, ux, uy)))
        katmanlar = set()
        for a in range(len(yakin)):
            for b in range(a + 1, len(yakin)):
                (l1, d1, L1, i1), (l2, d2, L2, i2) = yakin[a], yakin[b]
                if (l1 == l2 and abs(abs(d1 - d2) - aralik) <= _TOLERANS * aralik
                        and max(L1, L2) >= (1 - _TOLERANS) * uzunluk
                        and min(L1, L2) <= (1 + _TOLERANS) * uzunluk
                        and _boyuna_ortusur(i1, i2)):
                    katmanlar.add(l1)
        # No layer-name filter for "detail" words: this office names plan
        # layers COLUMN_DET3 / PANEL_DET3 (P054). A real detail drawn at
        # another scale cannot vote, because both tag sizes must match the
        # face pair at the plan scale.
        for lay in sorted(katmanlar):      # set order differs from run to run (string hashing)
            oylar[lay] += 1
    if not oylar:
        return PerdeKatmaniOnerisi("YETERSIZ", etiket_adedi=len(etiketler))
    # Ties are ordered by layer name: the report must not depend on the run.
    sirali = sorted(oylar.items(), key=lambda kv: (-kv[1], kv[0]))
    dagilim = tuple(sirali[:4])
    katman, oy = sirali[0]
    if oy < MIN_OY or oy < MIN_ETIKET_PAYI * len(etiketler):
        return PerdeKatmaniOnerisi("YETERSIZ", oy=oy, etiket_adedi=len(etiketler), dagilim=dagilim)
    if oy < MIN_PAY * sum(oylar.values()):
        return PerdeKatmaniOnerisi("CELISKILI", oy=oy, etiket_adedi=len(etiketler), dagilim=dagilim)
    return PerdeKatmaniOnerisi("ONERI", katman, oy, len(etiketler), dagilim)


@dataclass(frozen=True)
class EtiketliPerdeSeridi:
    """One wall tag and the face pair of its two sizes on a layer shared with beams.

    Some offices draw the walls on the beam layer (G01/G02 audit, 2026-12-14:
    "PD01 (25/580)" beside two BEAM4 lines 25 cm apart and 580 cm long). The
    face pair is then a wall, not a beam. Raw WCS units; ``koseler`` is the
    rectangle between the two faces over their common stretch.
    """
    etiket: str
    katman: str
    handles: tuple
    koseler: tuple
    kalinlik: float
    uzunluk: float
    eksen: tuple
    etiket_handle: str = ""
    etiket_katmani: str = ""
    etiket_konumu: tuple = ()
    # (handle, segment index) of each face when known: a face may be one
    # segment of an open LWPOLYLINE (2026-12-14 Astra audit A7).
    segmentler: tuple = ()


def _cizgi_kayitlari(msp, katmanlar):
    """(handle, layer, x0, y0, dx, dy, L) of the straight LINE/LWPOLYLINE segments on ``katmanlar``."""
    istenen = {str(k).casefold() for k in katmanlar}
    for e in msp.query("LINE LWPOLYLINE"):
        try:
            lay = e.dxf.layer
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        if str(lay).casefold() not in istenen:
            continue
        h = str(e.dxf.handle)
        if e.dxftype() == "LINE":
            try:
                a, b = e.dxf.start, e.dxf.end
            except _KRITIK_HATALAR:
                raise
            except Exception:  # noqa: BLE001
                continue
            L = math.hypot(b.x - a.x, b.y - a.y)
            if L > 0 and math.isfinite(L):
                yield h, lay, float(a.x), float(a.y), (b.x - a.x) / L, (b.y - a.y) / L, L
            continue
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
                yield h, lay, x0, y0, (x1 - x0) / L, (y1 - y0) / L, L


def etiketli_perde_seritleri(doc, cm_per_birim: float, katmanlar) -> list[EtiketliPerdeSeridi]:
    """Face pair of every wall tag on ``katmanlar`` (the same pairing rule as the layer vote).

    A tag yields at most one strip: of the qualifying pairs, the one whose
    centre line is nearest the tag. Identical pairs from repeated tags are
    returned once.
    """
    if not (cm_per_birim and math.isfinite(cm_per_birim) and cm_per_birim > 0) or not katmanlar:
        return []
    msp = doc.modelspace()
    gorulen_etiket = {}
    for e in msp.query("TEXT MTEXT"):
        metin = (_metin(e) or "").upper()
        m = _PERDE_ETIKETI.match(metin)
        if not m:
            continue
        a, b = int(m.group(1)), int(m.group(2))
        kalinlik, boy = min(a, b), max(a, b)
        if not (_KALINLIK_CM[0] <= kalinlik <= _KALINLIK_CM[1]) or boy < _MIN_ORAN * kalinlik:
            continue
        try:
            p = metin_wcs_noktasi(e)
            yon = metin_wcs_yonu(e)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        if yon is None:
            continue
        kod = metin.split("(")[0].split()[0] if metin.split() else metin
        anahtar = (" ".join(metin.split()), float(p.x), float(p.y), yon[0], yon[1])
        gorulen_etiket.setdefault(anahtar, (kod, float(p.x), float(p.y), kalinlik, boy,
                                            str(e.dxf.handle), str(e.dxf.layer)))
    etiketler = list(gorulen_etiket.values())
    if not etiketler:
        return []
    hucre = 4 * max(t[3] for t in etiketler) / cm_per_birim
    izgara: dict = {}
    genis: list = []
    for c in _cizgi_kayitlari(msp, katmanlar):
        _h, _lay, x0, y0, dx, dy, L = c
        adim = max(1, int(L / hucre) + 1)
        if adim > 4096:
            genis.append(c)
            continue
        for k in {(math.floor((x0 + dx * L * i / adim) / hucre), math.floor((y0 + dy * L * i / adim) / hucre))
                  for i in range(adim + 1)}:
            izgara.setdefault(k, []).append(c)
    sonuc: dict = {}
    for kod, x, y, kalinlik, boy, etiket_h, etiket_lay in etiketler:
        aralik, uzunluk = kalinlik / cm_per_birim, boy / cm_per_birim
        gx, gy = math.floor(x / hucre), math.floor(y / hucre)
        yakin, gorulen = [], set()
        for c in _komsu_cizgiler(izgara, genis, gx, gy):
            if id(c) in gorulen:
                continue
            gorulen.add(id(c))
            yakin.append(c)
        en_iyi = None
        for i in range(len(yakin)):
            h1, l1, x1, y1, dx1, dy1, L1 = yakin[i]
            for j in range(i + 1, len(yakin)):
                h2, l2, x2, y2, dx2, dy2, L2 = yakin[j]
                if l1 != l2 or h1 == h2:
                    continue
                hiza = dx1 * dx2 + dy1 * dy2
                if abs(hiza) < _PARALEL_COS:
                    continue
                if not (max(L1, L2) >= (1 - _TOLERANS) * uzunluk and min(L1, L2) <= (1 + _TOLERANS) * uzunluk):
                    continue
                # Common frame: direction of the first face, normal to its left.
                ux, uy = dx1, dy1
                nx, ny = -uy, ux
                o1 = x1 * nx + y1 * ny
                o2 = x2 * nx + y2 * ny
                if abs(abs(o2 - o1) - aralik) > _TOLERANS * aralik:
                    continue
                a1 = sorted((x1 * ux + y1 * uy, (x1 + dx1 * L1) * ux + (y1 + dy1 * L1) * uy))
                a2 = sorted((x2 * ux + y2 * uy, (x2 + dx2 * L2) * ux + (y2 + dy2 * L2) * uy))
                s0, s1 = max(a1[0], a2[0]), min(a1[1], a2[1])
                if s1 - s0 <= 0:
                    continue
                # The tag stands at the wall: within its length and four thicknesses of its centre line.
                st = x * ux + y * uy
                ot = x * nx + y * ny
                if not (s0 - aralik <= st <= s1 + aralik):
                    continue
                uzak = abs(ot - (o1 + o2) / 2)
                if uzak > 4 * aralik:
                    continue
                if en_iyi is None or uzak < en_iyi[0]:
                    en_iyi = (uzak, h1, h2, l1, ux, uy, nx, ny, o1, o2, s0, s1)
        if en_iyi is None:
            continue
        _u, h1, h2, lay, ux, uy, nx, ny, o1, o2, s0, s1 = en_iyi
        nokta = lambda s, o: (s * ux + o * nx, s * uy + o * ny)
        koseler = (nokta(s0, o1), nokta(s1, o1), nokta(s1, o2), nokta(s0, o2))
        om = (o1 + o2) / 2
        anahtar = tuple(sorted((h1, h2)))
        sonuc.setdefault(anahtar, EtiketliPerdeSeridi(
            kod, lay, anahtar, koseler, abs(o2 - o1), s1 - s0, (nokta(s0, om), nokta(s1, om)),
            etiket_h, etiket_lay, (x, y)))
    return [sonuc[k] for k in sorted(sonuc)]
