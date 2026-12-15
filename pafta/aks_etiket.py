"""Axis layer named by the author's own axis balloons.

Sheets drawn with pen layers have no layer called axis (2026-12-14 audit,
P001: axis lines on a pen layer, balloons A-G and 1-10 on another, zero source
axes read). The balloons still say where the axes are: a circle holding one
axis label, with a straight line running radially out of it. The layer that
holds those lines is the axis layer.

Same vote as the beam and wall layer suggestions (``pafta/kiris_etiket.py``):
at least ``MIN_OY`` balloons and at least ``MIN_PAY`` of all votes on one
layer. Only modelspace CIRCLE/TEXT/LINE are read; balloons inside blocks give
no vote, and then nothing is suggested.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field

from pafta.kiris_etiket import MIN_OY, MIN_PAY
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

# A line end lies on the balloon when its distance to the centre equals the
# radius within this fraction (the reader's own balloon/end tolerance).
_YARICAP_PAYI = 0.1


@dataclass(frozen=True)
class AksKatmaniOnerisi:
    durum: str  # ONERI, YETERSIZ, CELISKILI
    katman: str | None = None
    oy: int = 0
    balon_adedi: int = 0
    dagilim: tuple = field(default_factory=tuple)

    def ozet(self) -> dict:
        return {"durum": self.durum, "katman": self.katman, "oy": self.oy,
                "balon_adedi": self.balon_adedi, "dagilim": [list(x) for x in self.dagilim]}


def aks_katmani_onerisi(doc, haric=()) -> AksKatmaniOnerisi:
    """Layer of the lines that run out of labelled axis balloons, or no suggestion."""
    from pafta.aks import _is_axis_label
    haric_adlar = {str(k).casefold() for k in haric}
    msp = doc.modelspace()
    daireler = []
    for e in msp.query("CIRCLE"):
        try:
            c, r = e.dxf.center, float(e.dxf.radius)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        if r > 0 and math.isfinite(r) and math.isfinite(c.x) and math.isfinite(c.y):
            daireler.append((float(c.x), float(c.y), r))
    if len(daireler) < MIN_OY:
        return AksKatmaniOnerisi("YETERSIZ")
    hucre = 2 * max(d[2] for d in daireler)
    izgara: dict = {}
    for i, (x, y, _r) in enumerate(daireler):
        izgara.setdefault((math.floor(x / hucre), math.floor(y / hucre)), []).append(i)

    def yakin(x, y):
        gx, gy = math.floor(x / hucre), math.floor(y / hucre)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                yield from izgara.get((gx + dx, gy + dy), ())

    etiket_sayisi = Counter()
    for e in msp.query("TEXT MTEXT"):
        try:
            metin = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
            if not _is_axis_label((metin or "").strip()):
                continue
            p = e.dxf.insert
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        for i in yakin(float(p.x), float(p.y)):
            x, y, r = daireler[i]
            if math.hypot(p.x - x, p.y - y) <= r:
                etiket_sayisi[i] += 1
    balonlar = {i for i, n in etiket_sayisi.items() if n == 1}
    if len(balonlar) < MIN_OY:
        return AksKatmaniOnerisi("YETERSIZ", balon_adedi=len(balonlar))
    oy_veren: dict[int, set] = {}
    for e in msp.query("LINE"):
        try:
            a, b, katman = e.dxf.start, e.dxf.end, str(e.dxf.layer)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        if katman.casefold() in haric_adlar:
            continue
        for (px, py), (qx, qy) in (((a.x, a.y), (b.x, b.y)), ((b.x, b.y), (a.x, a.y))):
            for i in yakin(px, py):
                if i not in balonlar:
                    continue
                x, y, r = daireler[i]
                d = math.hypot(px - x, py - y)
                boy = math.hypot(qx - px, qy - py)
                if abs(d - r) > _YARICAP_PAYI * r or boy <= 0:
                    continue
                # Radial: the line leaves the balloon along the ray from its centre.
                if ((px - x) * (qx - px) + (py - y) * (qy - py)) < (1 - 1e-6) * d * boy:
                    continue
                oy_veren.setdefault(i, set()).add(katman)
    oylar = Counter()
    for katmanlar in oy_veren.values():
        if len(katmanlar) == 1:
            oylar[next(iter(katmanlar))] += 1
    dagilim = tuple(sorted(oylar.items(), key=lambda kv: (-kv[1], kv[0])))
    if not dagilim or dagilim[0][1] < MIN_OY:
        return AksKatmaniOnerisi("YETERSIZ", balon_adedi=len(balonlar), dagilim=dagilim)
    katman, oy = dagilim[0]
    if oy < MIN_PAY * sum(oylar.values()):
        return AksKatmaniOnerisi("CELISKILI", balon_adedi=len(balonlar), dagilim=dagilim)
    return AksKatmaniOnerisi("ONERI", katman, oy, len(balonlar), dagilim)
