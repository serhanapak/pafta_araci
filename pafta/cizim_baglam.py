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
import math
import re
from dataclasses import dataclass, replace

from pafta.cizim_kume import KumeSonucu, cizim_kumelerini_bul
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

# A level mark: an explicit sign and a decimal part; an optional short prefix
# ("KOT", "EL.", "OK") and an optional unit. Plain numbers are dimensions.
_KOT = re.compile(r"^\s*(?:[^\W\d_]{1,6}\.?\s*){0,2}([+\-±]\s?\d{1,3}[.,]\d{1,3})\s*(?:m|M)?\s*$")
# Distinct level values that must lie on one line. Four were not enough on a
# real sheet: around a stair drawn in plan, the slab and landing levels (two
# pairs) lay on a line in every storey's plan (docs section 74).
KOT_EN_AZ_DEGER = 5
# Allowed distance from the line, in text heights of the mark.
KOT_TOLERANSI_YAZI = 0.25
# The marks on the line must span a storey and stand well apart on the sheet:
# a handful of slab levels a few centimetres apart, scattered over a plan,
# can lie near some line by chance; a building height cannot.
KOT_EN_AZ_YUKSEKLIK_M = 2.0
KOT_EN_AZ_ACIKLIK_YAZI = 10.0
# The line must explain the level marks of the area it covers: among hundreds
# of slab levels on a large plan some four lie on a line by chance (measured
# on real sheets), but then most marks between them do not.
KOT_EN_AZ_ACIKLAMA_PAYI = 0.7
# Titles are matched to drawings on a finer division of the sheet, in which
# only pieces shorter than this many cells join: a section merged with an
# untitled plan through panel edges must not lend the plan its title
# (measured on a real sheet, docs section 74).
BASLIK_INCE_UZUN_PARCA_HUCRE = 8.0
# A plan title standing inside the box of a drawing, or within this many cells
# of it, may belong to it even when the title's own cell is not connected to
# the drawing (measured on a real sheet: a plan joined to a section, its own
# title a few cells away). Such a drawing is not "only elevations/sections".
BASLIK_PLAN_YAKINLIK_HUCRE = 3.0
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
    # Degrees by which the view is turned on the sheet (the baseline direction
    # of its level marks). The four limits are then in the view's own frame.
    aci: float = 0.0
    # Title evidence contradicted by content: the box also holds closed shapes
    # whose size labels match them at a standard scale (columns of an untitled
    # plan joined to the titled section, or labelled sections of a detail).
    # Measured on real sheets (docs section 74): such a box is not used.
    celiskili: bool = False

    def icinde(self, x: float, y: float) -> bool:
        if self.aci:
            x, y = _cevir(x, y, -self.aci)
        return self.xmin <= x <= self.xmax and self.ymin <= y <= self.ymax


def _cevir(x: float, y: float, derece: float) -> tuple[float, float]:
    c, s = math.cos(math.radians(derece)), math.sin(math.radians(derece))
    return x * c - y * s, x * s + y * c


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
    from pafta.geometri import metin_wcs_noktasi, metin_wcs_yonu
    for e in msp.query("TEXT MTEXT"):
        try:
            metin = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
            v = kot_degeri(metin)
            if v is None:
                continue
            p = metin_wcs_noktasi(e)
            h = float(e.dxf.get("char_height" if e.dxftype() == "MTEXT" else "height", 0.0) or 0.0)
            if h > 0:
                yon = metin_wcs_yonu(e)
                aci = round(math.degrees(math.atan2(yon[1], yon[0]))) % 360 if yon else 0
                yield v, float(p.x), float(p.y), h, aci
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - one unreadable text never stops the search
            continue


def _dogrular(kotlar):
    """Rising lines y = a·v + b carrying at least KOT_EN_AZ_DEGER distinct values; greedy, best first."""
    kalan = list(kotlar)
    while True:
        if len({round(v, 3) for v, *_ in kalan}) < KOT_EN_AZ_DEGER:
            return
        en_iyi = None
        for (v1, _x1, y1, *_r1), (v2, _x2, y2, *_r2) in itertools.islice(itertools.combinations(kalan, 2), _CIFT_SINIRI):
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
            pay = 6.0 * max(k[3] for k in uyan)   # one cell around the marks, as the box itself
            x0, x1, y0, y1 = min(k[1] for k in uyan) - pay, max(k[1] for k in uyan) + pay, min(ys) - pay, max(ys) + pay
            alandaki = sum(1 for k in kalan if x0 <= k[1] <= x1 and y0 <= k[2] <= y1)
            if len(uyan) < KOT_EN_AZ_ACIKLAMA_PAYI * alandaki:
                continue
            if en_iyi is None or n > en_iyi[0]:
                en_iyi = (n, a, uyan)
        if en_iyi is None or en_iyi[0] < KOT_EN_AZ_DEGER:
            return
        n, a, uyan = en_iyi
        yield n, a, uyan
        secili = set(map(id, uyan))
        kalan = [k for k in kalan if id(k) not in secili]


def dusey_gorunus_bolgeleri(doc, kume_sonucu: KumeSonucu | None = None, baslik: bool = True) -> list[DuseyGorunusBolgesi]:
    """Boxes of the sheet that hold a vertical view, with the evidence for each.

    ``baslik=False`` returns only the level-ladder boxes (no title evidence).
    """
    msp = doc.modelspace()
    parcalar = None
    if kume_sonucu is None and not _kutu_olabilir(msp, baslik):
        return []
    if kume_sonucu is None:
        from pafta.cizim_kume import cizim_parcalari
        parcalar = cizim_parcalari(doc)     # read once for both divisions
    sonuc = kume_sonucu or cizim_kumelerini_bul(doc, parcalar=parcalar)
    bolgeler: list[DuseyGorunusBolgesi] = []
    # TITLE: only where the sheet has such titles at all, on the finer division.
    if baslik and any(yalniz_gorunus_ya_da_kesit(k) or k.tur == "KARISIK" or
           (k.tur == "DIGER" and any(any(w in _sade_guvenli(m) for w in GORUNUS_KESIT_KELIMELERI) for m, _t in k.basliklar))
           for k in sonuc.kumeler):
        ince = cizim_kumelerini_bul(doc, hucre=sonuc.hucre, uzun_parca=BASLIK_INCE_UZUN_PARCA_HUCRE, parcalar=parcalar)
        try:
            from pafta.plan_bolge import _basliklar
            plan_basliklari = [(x, y) for x, y, _h, _metin, tur in _basliklar(msp) if tur not in (None, "DIGER")]
        except _KRITIK_HATALAR:
            raise
        except Exception as _hata:  # noqa: BLE001
            _yutulan_hata("cizim_baglam.dusey_gorunus_bolgeleri", _hata)
            plan_basliklari = []
        yakin = BASLIK_PLAN_YAKINLIK_HUCRE * sonuc.hucre
        for kume in ince.kumeler:
            if yalniz_gorunus_ya_da_kesit(kume) and not any(
                    kume.xmin - yakin <= x <= kume.xmax + yakin and kume.ymin - yakin <= y <= kume.ymax + yakin
                    for x, y in plan_basliklari):
                bolgeler.append(DuseyGorunusBolgesi(kume.xmin, kume.ymin, kume.xmax, kume.ymax, "BASLIK"))
    if bolgeler:
        _baslik_celiskilerini_isaretle(msp, bolgeler)
    # LEVELS: marks grouped by drawing cluster; the box is what lies between the marks.
    kume_kotlari: dict[int, list] = {}
    for k in _kot_yazilari(msp):
        no = sonuc.kume_no(k[1], k[2])
        if no is not None:
            kume_kotlari.setdefault(no, []).append(k)
    pay = sonuc.hucre
    for kotlar in kume_kotlari.values():
        # Upright first, with every mark whatever its direction; then each
        # other direction the marks are written in, in a frame turned so that
        # those marks read upright: a view turned on the sheet carries its
        # level marks with it (docs section 74).
        gruplar = [(0, kotlar)]
        for aci in sorted({k[4] for k in kotlar} - {0}):
            gruplar.append((aci, [(k[0], *_cevir(k[1], k[2], -aci), k[3], k[4]) for k in kotlar if k[4] == aci]))
        for aci, grup in gruplar:
            for n, a, uyan in _dogrular(grup):
                bolgeler.append(DuseyGorunusBolgesi(
                    min(k[1] for k in uyan) - pay, min(k[2] for k in uyan) - pay,
                    max(k[1] for k in uyan) + pay, max(k[2] for k in uyan) + pay, "KOT", n, a, float(aci)))
    return bolgeler


def _kutu_olabilir(msp, baslik: bool) -> bool:
    """False only where no box can come out, whatever the clustering finds.

    A level box needs KOT_EN_AZ_DEGER distinct level values on the sheet; a
    title box needs a title naming an elevation or a section. Both are read
    from the texts alone, so a sheet with neither skips reading and
    clustering every ink piece (5-7 s on the heaviest sheets, docs section 78).
    """
    try:
        if len({round(k[0], 3) for k in _kot_yazilari(msp)}) >= KOT_EN_AZ_DEGER:
            return True
        if not baslik:
            return False
        from pafta.plan_bolge import _basliklar, _sade
        return any(any(w in _sade(metin) for w in GORUNUS_KESIT_KELIMELERI)
                   for _x, _y, _h, metin, _tur in _basliklar(msp))
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - when in doubt, do the full search
        return True


def _baslik_celiskilerini_isaretle(msp, bolgeler) -> None:
    """Mark title boxes that hold closed shapes drawn to the sizes written on their labels.

    The question is whether the box holds plan sections (shapes whose sides are in one
    common proportion to their size labels), not what the drawing unit is. Agreement at
    a standard scale answers it, and so does the same number of positions agreeing at
    one common scale that is not in the standard list: that list is the hypothesis
    space for SUGGESTING a unit and has no bearing here. With the standard list alone
    the mark, and with it the class of every beam in the box, changed when the same
    drawing was scaled by 3 or by 10 (real sheet K100 in the metamorphic test).
    """
    try:
        from pafta import etiket_olcek as A
        etiketler, sekiller = list(A._etiketler(msp)), list(A._sekiller(msp))
        for i, b in enumerate(bolgeler):
            e_ic = [e for e in etiketler if b.icinde(e[0], e[1])]
            if len(e_ic) < A.MIN_ESLESME:
                continue
            s_ic = [s for s in sekiller if b.icinde((s[2] + s[4]) / 2, (s[3] + s[5]) / 2)]
            if s_ic and (A._kaynaklardan_oneri(e_ic, s_ic, lambda: []).durum in ("ONERI", "CELISKILI")
                         or A._desteklenmeyen_destek(s_ic, e_ic) >= A.MIN_ESLESME):
                bolgeler[i] = replace(b, celiskili=True)
    except _KRITIK_HATALAR:
        raise
    except Exception as _hata:  # noqa: BLE001 - without the check the boxes stay as found
        _yutulan_hata("cizim_baglam._baslik_celiskilerini_isaretle", _hata)
        return


def _sade_guvenli(metin) -> str:
    try:
        from pafta.plan_bolge import _sade
        return _sade(metin)
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001
        return ""


def dusey_gorunuste(bolgeler, x: float, y: float) -> bool:
    return any(b.icinde(x, y) for b in bolgeler)
