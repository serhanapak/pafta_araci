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
