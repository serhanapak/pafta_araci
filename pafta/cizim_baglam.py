"""Drawing context: where on the sheet is a vertical view (elevation or section)?

A floor plan and a vertical view of the same building share layers, label
styles and line work: window tags with sizes read like column labels, and the
column stubs of a beam elevation read like short beams. What tells them apart
is the drawing they belong to. Two kinds of evidence, both independent of
layer names and of element codes:

* TITLE: every title inside a drawing cluster names an elevation or a
  section, and none names a plan.
* LEVELS: level marks ("+3.65", "±0.00", "-2,80") whose value is proportional
  to their height on the sheet. In a vertical view a level is a height, so
  four or more distinct values lie on one rising line y = a·v + b. In a plan
  the same marks are slab levels scattered over the floor and fit no line.

The result is a list of boxes. Nothing here decides a unit, a scale or an
element class; callers use the boxes to leave evidence out or to lower
confidence, never to add any (docs section 74).
"""
from __future__ import annotations

import itertools
import re
from dataclasses import dataclass

from pafta.cizim_kume import KumeSonucu, cizim_kumelerini_bul

# A level mark: an explicit sign and a decimal part; an optional short prefix
# ("KOT", "EL.", "OK") and an optional unit. Plain numbers are dimensions.
_KOT = re.compile(r"^\s*(?:[^\W\d_]{1,6}\.?\s*){0,2}([+\-±]\s?\d{1,3}[.,]\d{1,3})\s*(?:m|M)?\s*$")
# Distinct level values that must lie on one line.
KOT_EN_AZ_DEGER = 4
# Allowed distance from the line, in text heights of the mark.
KOT_TOLERANSI_YAZI = 0.25
# The marks on the line must span a storey and stand well apart on the sheet:
# a handful of slab levels a few centimetres apart, scattered over a plan,
# can lie near some line by chance; a building height cannot.
KOT_EN_AZ_YUKSEKLIK_M = 2.0
KOT_EN_AZ_ACIKLIK_YAZI = 10.0
# Pairs tried per cluster when looking for the line.
_CIFT_SINIRI = 4000
# Elevation/section words of the title finder (pafta.plan_bolge vocabulary).
GORUNUS_KESIT_KELIMELERI = ("GORUNUS", "KESIT", "SECTION", "ALZADO", "SECCION", "SEZIONE", "SCHNITT", "COUPE")


@dataclass(frozen=True)
class DuseyGorunusBolgesi:
    xmin: float
    ymin: float
    xmax: float
    ymax: float
    kanit: str            # "BASLIK" or "KOT"
    deger_adedi: int = 0  # distinct level values on the line (KOT)
    egim: float | None = None  # drawing units per metre of level (KOT)

    def icinde(self, x: float, y: float) -> bool:
        return self.xmin <= x <= self.xmax and self.ymin <= y <= self.ymax


def kot_degeri(metin: str) -> float | None:
    m = _KOT.match(metin or "")
    if not m:
        return None
    s = m.group(1).replace(" ", "").replace(",", ".")
    try:
        return 0.0 if s[0] == "±" else float(s)
    except ValueError:
        return None


def yalniz_gorunus_ya_da_kesit(kume) -> bool:
    """Every title inside the cluster names an elevation or a section."""
    from pafta.plan_bolge import _sade
    if kume.tur != "DIGER" or not kume.basliklar:
        return False
    return all(any(k in _sade(metin) for k in GORUNUS_KESIT_KELIMELERI) for metin, _tur in kume.basliklar)


def _kot_yazilari(msp):
    from pafta.geometri import metin_wcs_noktasi
    for e in msp.query("TEXT MTEXT"):
        try:
            metin = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
            v = kot_degeri(metin)
            if v is None:
                continue
            p = metin_wcs_noktasi(e)
            h = float(e.dxf.get("char_height" if e.dxftype() == "MTEXT" else "height", 0.0) or 0.0)
            if h > 0:
                yield v, float(p.x), float(p.y), h
        except Exception:  # noqa: BLE001 - one unreadable text never stops the search
            continue


def _dogrular(kotlar):
    """Rising lines y = a·v + b carrying at least KOT_EN_AZ_DEGER distinct values; greedy, best first."""
    kalan = list(kotlar)
    while True:
        if len({round(v, 3) for v, *_ in kalan}) < KOT_EN_AZ_DEGER:
            return
        en_iyi = None
        for (v1, _x1, y1, _h1), (v2, _x2, y2, _h2) in itertools.islice(itertools.combinations(kalan, 2), _CIFT_SINIRI):
            if abs(v1 - v2) < 0.05:
                continue
            a = (y2 - y1) / (v2 - v1)
            if a <= 0:
                continue
            b = y1 - a * v1
            uyan = [k for k in kalan if abs(k[2] - (a * k[0] + b)) <= KOT_TOLERANSI_YAZI * k[3]]
            n = len({round(k[0], 3) for k in uyan})
            if n < KOT_EN_AZ_DEGER:
                continue
            vs = [k[0] for k in uyan]
            ys = [k[2] for k in uyan]
            if (max(vs) - min(vs) < KOT_EN_AZ_YUKSEKLIK_M
                    or max(ys) - min(ys) < KOT_EN_AZ_ACIKLIK_YAZI * max(k[3] for k in uyan)):
                continue
            if en_iyi is None or n > en_iyi[0]:
                en_iyi = (n, a, uyan)
        if en_iyi is None or en_iyi[0] < KOT_EN_AZ_DEGER:
            return
        n, a, uyan = en_iyi
        yield n, a, uyan
        secili = set(map(id, uyan))
        kalan = [k for k in kalan if id(k) not in secili]


def dusey_gorunus_bolgeleri(doc, kume_sonucu: KumeSonucu | None = None) -> list[DuseyGorunusBolgesi]:
    """Boxes of the sheet that hold a vertical view, with the evidence for each."""
    msp = doc.modelspace()
    sonuc = kume_sonucu or cizim_kumelerini_bul(doc)
    bolgeler: list[DuseyGorunusBolgesi] = []
    kumeler = {k.no: k for k in sonuc.kumeler}
    for kume in sonuc.kumeler:
        if yalniz_gorunus_ya_da_kesit(kume):
            bolgeler.append(DuseyGorunusBolgesi(kume.xmin, kume.ymin, kume.xmax, kume.ymax, "BASLIK"))
    basliktan = {id(b) for b in bolgeler}
    kume_kotlari: dict[int, list] = {}
    for k in _kot_yazilari(msp):
        no = sonuc.kume_no(k[1], k[2])
        if no is not None:
            kume_kotlari.setdefault(no, []).append(k)
    for no, kotlar in kume_kotlari.items():
        kume = kumeler.get(no)
        if kume is None or any(b.kanit == "BASLIK" and b.xmin == kume.xmin and b.ymin == kume.ymin for b in bolgeler if id(b) in basliktan):
            continue
        plan_basligi_var = any(tur == "KALIP" for _m, tur in kume.basliklar)
        for n, a, uyan in _dogrular(kotlar):
            pay = sonuc.hucre
            y0, y1 = min(k[2] for k in uyan) - pay, max(k[2] for k in uyan) + pay
            if plan_basligi_var:
                # A plan shares the cluster: only what lies between the marks is the view.
                x0, x1 = min(k[1] for k in uyan) - pay, max(k[1] for k in uyan) + pay
            else:
                x0, x1 = kume.xmin, kume.xmax
            bolgeler.append(DuseyGorunusBolgesi(x0, y0, x1, y1, "KOT", n, a))
    return bolgeler


def dusey_gorunuste(bolgeler, x: float, y: float) -> bool:
    return any(b.icinde(x, y) for b in bolgeler)
