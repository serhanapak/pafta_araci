"""Split modelspace into the separate drawings laid out on it, without titles.

A project file usually holds many drawings side by side: floor plans,
sections, elevations, details, schedules. ``plan_bolge`` finds them from
their titles and column layers; a sheet without recognisable titles gets
nothing, and a shape is given to "the nearest title below it" with no limit.

Here the drawings are found from the ink itself:

* every entity is rasterised into square cells; the cell is a fixed number of
  median text heights, so the method follows the plotting scale and needs no
  unit (text is written to be read on paper, whatever the drawing unit is);
* cells that touch (8-neighbourhood) form one component: two drawings are
  separate when an empty band at least one cell wide runs between them;
* a hollow component that encloses others is a sheet frame, not a drawing;
* a few stray cells (a title, a north arrow) join the nearest drawing.

The result is a list of clusters with the titles found inside each. Nothing
here decides scope or scale: clusters are evidence for other modules and
suggestions for the user. Synthetic recovery is not accuracy on real sheets.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
import statistics

from ezdxf import bbox as ezbbox
from pafta.geometri import kaynak_geometrisi, ortak_sinir_kutusu
from pafta import iz as _iz
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

# Cell edge in median text heights. Text of about 3 mm on paper gives a cell
# of about 2 cm: narrower than the white band left between two drawings,
# wider than the gaps inside one (dimension chains, labels next to members).
HUCRE_YAZI_KATSAYISI = 6.0
# Leaf entities taken out of block references before falling back to boxes.
_BLOK_YAPRAK_BUTCESI = 300_000
# A piece is sampled every half cell, so its cells are 8-connected. Pieces
# that need more than _PARCA_ADIM_SINIRI samples (longer than about 2000
# cells: reachable only with the long-piece rule disabled or set above that)
# are still sampled every half cell, never more sparsely (a sparser walk left
# whole cells out and broke one stroke into many components). Their samples
# share _UZUN_PARCA_ORNEK_BUTCESI steps per call (about 500 000 cells); a call that
# needs more raises ParcaOrnekButcesiAsildi instead of leaving gaps. Pieces
# within _PARCA_ADIM_SINIRI are sampled exactly as before.
_PARCA_ADIM_SINIRI = 4_000
_UZUN_PARCA_ORNEK_BUTCESI = 1_000_000
# A straight piece longer than this many cells does not join drawings: sheet
# borders, panel dividers, ground lines and axis lines run from one drawing
# to the next, while the members, labels and dimensions that make up one
# drawing are short and close together. Borders shorter than this (a small
# sheet) still join what they touch; the result is then one cluster, which
# is what the whole-drawing rules already assume. None disables the rule.
# A rule on lone lines crossing white space was tried and rejected: double
# border lines defeat it and it tears plans apart (docs section 70).
UZUN_PARCA_HUCRE = 30.0
# A component this small is a satellite (title, mark), not a drawing.
_UYDU_HUCRE = 4
_UYDU_UZAKLIK = 1
# Outline: at least this many cells across, with this share of its cells on
# the edge of its own box (a ring, whatever its size).
_CERCEVE_EN_AZ = 4
_HALKA_PAYI = 0.8
# A sheet frame holds drawings: two or more components that are not marks.
# An outline holding only marks (an elevation wall with small openings) is a
# drawing and owns them. An elevation with large openings is taken for a
# frame and comes apart into its openings: the conservative direction, since
# a cluster then carries less evidence, never the evidence of two drawings.


class ParcaOrnekButcesiAsildi(ValueError):
    """Pieces longer than ``_PARCA_ADIM_SINIRI`` half cells need more samples than
    ``_UZUN_PARCA_ORNEK_BUTCESI`` (or a non-finite count): the cells are not filled
    rather than filled with gaps. Not reachable with the default long-piece rule."""


@dataclass(frozen=True)
class CizimKumesi:
    no: int
    xmin: float
    ymin: float
    xmax: float
    ymax: float
    hucre_sayisi: int
    basliklar: tuple = ()          # (text, kind) of titles inside
    tur: str | None = None         # "KALIP", "DIGER", "KARISIK" or None

    def icinde(self, x: float, y: float) -> bool:
        return self.xmin <= x <= self.xmax and self.ymin <= y <= self.ymax


@dataclass
class KumeSonucu:
    hucre: float
    kumeler: list = field(default_factory=list)
    cerceveler: list = field(default_factory=list)   # boxes of sheet frames
    _hucre_kume: dict = field(default_factory=dict, repr=False)

    def kume_no(self, x: float, y: float) -> int | None:
        """Cluster of a point: its own cell, else an adjacent cell."""
        if not (math.isfinite(x) and math.isfinite(y)) or self.hucre <= 0:
            return None
        gx, gy = math.floor(x / self.hucre), math.floor(y / self.hucre)
        no = self._hucre_kume.get((gx, gy))
        if no is not None:
            return no
        bulunan = {self._hucre_kume.get((gx + i, gy + j)) for i in (-1, 0, 1) for j in (-1, 0, 1)} - {None}
        return bulunan.pop() if len(bulunan) == 1 else None


def _yazi_yuksekligi(e) -> float:
    try:
        h = float(e.dxf.get("char_height" if e.dxftype() == "MTEXT" else "height", 0) or 0)
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001
        return 0.0
    return h if math.isfinite(h) and h > 0 else 0.0


def _kutu_parcalari(b):
    (x0, y0), (x1, y1) = (b.extmin.x, b.extmin.y), (b.extmax.x, b.extmax.y)
    return [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]


def _kutu_al(e, cache, geo):
    """The entity's fast box; from the shared source table where there is one."""
    if geo is not None:
        return ortak_sinir_kutusu(e, geo)
    return ezbbox.extents([e], fast=True, cache=cache)


def _parcalar(e, cache, butce, derinlik=0, geo=None, ust=None):
    """Line pieces (or single points) that stand for an entity's ink.

    ``ust``: the reference whose expansion produced ``e`` (None at the top).
    """
    t = e.dxftype()
    try:
        if t == "LINE":
            a, b = e.dxf.start, e.dxf.end
            yield (a.x, a.y), (b.x, b.y)
        elif t == "LWPOLYLINE":
            ocs = e.ocs()
            z = e.dxf.elevation
            pts = [tuple(ocs.to_wcs((p[0], p[1], z)))[:2] for p in e.get_points("xy")]
            for a, b in zip(pts, pts[1:] + (pts[:1] if e.closed else [])):
                yield a, b
        elif t in ("TEXT", "MTEXT", "ATTRIB"):
            p = e.dxf.insert
            h = _yazi_yuksekligi(e)
            metin = e.plain_text() if t == "MTEXT" else e.dxf.text
            uzunluk = 0.6 * h * min(len(metin or ""), 60)
            aci = math.radians(float(e.dxf.get("rotation", 0) or 0))
            yon = (math.cos(aci), math.sin(aci), 0.0)
            if t != "MTEXT":
                # TEXT/ATTRIB store the point and the rotation in OCS (mirrored
                # blocks give extrusion (0,0,-1)); MTEXT stores its point in WCS.
                ocs = e.ocs()
                if ocs.transform:
                    p, yon = ocs.to_wcs(p), ocs.to_wcs(yon)
            yield (p.x, p.y), (p.x + uzunluk * yon[0], p.y + uzunluk * yon[1])
        elif t == "INSERT":
            if derinlik == 0 and butce[0] > 0:
                # One expansion by the shared walker (all cells, all levels,
                # accumulated matrices), shared with the region builder and the
                # inventory. A clipped reference at ANY level draws only what
                # lies inside its boundary: ink that is certainly outside is
                # not on the sheet. Ink that crosses the boundary is kept whole
                # and an unresolvable boundary keeps everything (clusters may
                # only grow from it).
                from pafta import blok_gezgini as bg
                from pafta.kirpma import DISARIDA
                izl = _iz.etkin()
                # Whole-sheet pass: read the shared table, never add to it (see
                # blok_gezgini.ortak_olaylar, ``kaydet``).
                for olay in bg.ortak_olaylar(e, geo, kaydet=False):
                    if isinstance(olay, bg.Atlanan) and not olay.yerlesim and olay.neden != "blok_tanimi_yok":
                        # the reference was not opened (grid above the limit, leaf
                        # budget): its ink is not lost, it is taken as one box
                        b = _kutu_al(e, cache, geo)
                        if izl is not None:
                            izl.kaydet("kume", "murekkep", "kutu_olarak", handles=(olay.kaynak_handle,),
                                       neden=olay.neden, kosul="gezgin referansi acti",
                                       geometri=((b.extmin.x, b.extmin.y), (b.extmax.x, b.extmax.y))
                                       if b.has_data else None)
                        if b.has_data:
                            yield from _kutu_parcalari(b)
                        continue
                    if not isinstance(olay, bg.Yaprak) or olay.tur in ("ATTRIB", "ATTDEF"):
                        continue
                    butce[0] -= 1
                    if butce[0] <= 0:
                        if izl is not None:
                            izl.kaydet("kume", "murekkep", "kesildi", handles=(olay.kaynak_handle, *olay.zincir),
                                       neden="BLOK_YAPRAK_BUTCESI", kosul="blok yapragi butcesi > 0",
                                       esik=_BLOK_YAPRAK_BUTCESI)
                        break
                    if olay.kirpma == DISARIDA:
                        if izl is not None:
                            izl.kaydet("kume", "murekkep", "elendi", handles=(olay.kaynak_handle, *olay.zincir),
                                       zincir=olay.zincir, neden="KIRPMA_DISARIDA",
                                       kosul="kirpma sinirinin kesin disindaki murekkep cizimde yok",
                                       olculen=olay.kirpma)
                        continue
                    yield from _parcalar(olay.nesne, cache, butce, 4, geo, None)
            else:
                b = _kutu_al(e, cache, geo)
                if b.has_data:
                    yield from _kutu_parcalari(b)
        elif t == "DIMENSION":
            pts = [e.dxf.get(a) for a in ("defpoint", "defpoint2", "defpoint3", "text_midpoint")]
            pts = [(p.x, p.y) for p in pts if p is not None]
            for a, b in zip(pts, pts[1:]):
                yield a, b
        elif t in ("XLINE", "RAY", "VIEWPORT", "IMAGE", "WIPEOUT"):
            return
        else:
            b = _kutu_al(e, cache, geo)
            if b.has_data:
                yield from _kutu_parcalari(b)
    except _KRITIK_HATALAR:
        raise
    except Exception:  # noqa: BLE001 - an unreadable entity is no ink
        return


def cizim_parcalari(doc):
    """Every finite ink piece of the model space as a flat array (ax, ay, bx, by, ...).

    Reading the pieces is the costly part of clustering; a caller that needs
    two divisions of the same drawing reads them once and passes them on.
    """
    from array import array
    duz = array("d")
    cache = ezbbox.Cache()
    butce = [_BLOK_YAPRAK_BUTCESI]
    geo = kaynak_geometrisi(doc)
    for e in doc.modelspace():
        for (ax, ay), (bx, by) in _parcalar(e, cache, butce, 0, geo):
            if all(map(math.isfinite, (ax, ay, bx, by))):
                duz.extend((ax, ay, bx, by))
    return duz


def _hucreleri_doldur(msp, hucre, uzun_sinir=None, parcalar=None):
    hucreler = set()
    if parcalar is None:
        parcalar = cizim_parcalari(msp.doc)
    izl = _iz.etkin()
    kalan = _UZUN_PARCA_ORNEK_BUTCESI
    for i4 in range(0, len(parcalar), 4):
        ax, ay, bx, by = parcalar[i4:i4 + 4]
        if True:
            boy = math.hypot(bx - ax, by - ay)
            if uzun_sinir is not None and boy > uzun_sinir * hucre:
                if izl is not None:
                    izl.kaydet("kume", "uzun_parca", "elendi", geometri=((ax, ay), (bx, by)),
                               neden="UZUN_PARCA", kosul="parca boyu <= UZUN_PARCA_HUCRE * hucre (cizimleri baglamaz)",
                               olculen=boy, esik=uzun_sinir * hucre)
                continue
            yarim = boy / (hucre * 0.5)
            if yarim < _PARCA_ADIM_SINIRI:
                adim = int(yarim) + 1
            else:
                # Longer than the cap: the same half-cell step, from the shared budget.
                adim = int(yarim) + 1 if math.isfinite(yarim) else None
                if adim is None or adim > kalan:
                    if izl is not None:
                        izl.kaydet("kume", "uzun_parca", "durdu", geometri=((ax, ay), (bx, by)),
                                   neden="PARCA_ORNEK_BUTCESI",
                                   kosul="uzun parcalarin ornek toplami <= _UZUN_PARCA_ORNEK_BUTCESI",
                                   olculen=adim, esik=kalan)
                    raise ParcaOrnekButcesiAsildi(
                        f"piece of {boy!r} drawing units needs {adim} half-cell steps at cell {hucre!r}; "
                        f"{kalan} of {_UZUN_PARCA_ORNEK_BUTCESI} steps left for pieces longer than "
                        f"{_PARCA_ADIM_SINIRI} half cells (cells not filled rather than filled with gaps)")
                kalan -= adim
            for i in range(adim + 1):
                t = i / adim
                hucreler.add((math.floor((ax + (bx - ax) * t) / hucre), math.floor((ay + (by - ay) * t) / hucre)))
    return hucreler


def _bilesenler(hucreler):
    etiket = {}
    bilesenler = []
    for baslangic in hucreler:
        if baslangic in etiket:
            continue
        no = len(bilesenler)
        etiket[baslangic] = no
        yigin, uyeler = [baslangic], []
        while yigin:
            gx, gy = yigin.pop()
            uyeler.append((gx, gy))
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    k = (gx + i, gy + j)
                    if k in hucreler and k not in etiket:
                        etiket[k] = no
                        yigin.append(k)
        bilesenler.append(uyeler)
    return bilesenler


def _kutu(uyeler):
    xs = [g[0] for g in uyeler]
    ys = [g[1] for g in uyeler]
    return min(xs), min(ys), max(xs), max(ys)


def hucre_boyu(msp) -> float:
    """Cell edge: ``HUCRE_YAZI_KATSAYISI`` median text heights, or 0 without text."""
    yukseklikler = [h for h in (_yazi_yuksekligi(e) for e in msp.query("TEXT MTEXT")) if h > 0]
    return HUCRE_YAZI_KATSAYISI * statistics.median(yukseklikler) if yukseklikler else 0.0


def cizim_kumelerini_bul(doc, hucre: float | None = None, uzun_parca: float | None = UZUN_PARCA_HUCRE,
                         parcalar=None) -> KumeSonucu:
    """Clusters of ink separated by empty bands, with the titles inside each."""
    msp = doc.modelspace()
    izl = _iz.etkin()
    verilen = hucre
    hucre = hucre_boyu(msp) if hucre is None else float(hucre)
    if izl is not None:
        izl.kaydet("kume", "hucre", "olculdu", neden="VERILDI" if verilen is not None else "YAZI_YUKSEKLIGI",
                   kosul="hucre = HUCRE_YAZI_KATSAYISI * medyan yazi yuksekligi", olculen=hucre,
                   esik={"HUCRE_YAZI_KATSAYISI": HUCRE_YAZI_KATSAYISI, "UZUN_PARCA_HUCRE": uzun_parca})
    if not (math.isfinite(hucre) and hucre > 0):
        if izl is not None:
            izl.kaydet("kume", "hucre", "durdu", neden="HUCRE_YOK", kosul="hucre sonlu ve > 0", olculen=hucre)
        return KumeSonucu(0.0)
    bilesenler = _bilesenler(_hucreleri_doldur(msp, hucre, uzun_parca, parcalar))
    kutular = [_kutu(u) for u in bilesenler]
    if izl is not None:
        izl.kaydet("kume", "bilesen", "bulundu", kosul="8-komsu dolu hucreler bir bilesen",
                   olculen={"bilesen": len(bilesenler), "dolu_hucre": sum(map(len, bilesenler))})

    # Hollow outlines. One that holds two or more drawings is a sheet frame
    # and is not a drawing itself; one that holds only small marks (the wall
    # outline of an elevation with its openings) is a drawing and owns them.
    def icindekiler(i):
        x0, y0, x1, y1 = kutular[i]
        return [j for j, (a, b, c, d) in enumerate(kutular) if j != i and x0 < a and c < x1 and y0 < b and d < y1]

    bos = {}
    for i, (x0, y0, x1, y1) in enumerate(kutular):
        if min(x1 - x0, y1 - y0) + 1 < _CERCEVE_EN_AZ:
            continue
        kenarda = sum(1 for gx, gy in bilesenler[i] if gx - x0 <= 1 or x1 - gx <= 1 or gy - y0 <= 1 or y1 - gy <= 1)
        if kenarda >= _HALKA_PAYI * len(bilesenler[i]):
            bos[i] = icindekiler(i)
        if izl is not None:
            izl.kaydet("kume", "halka", "halka" if i in bos else "dolu",
                       geometri=((x0 * hucre, y0 * hucre), ((x1 + 1) * hucre, (y1 + 1) * hucre)),
                       kosul="kenar bandindaki hucre payi >= _HALKA_PAYI", olculen=kenarda / len(bilesenler[i]),
                       esik=_HALKA_PAYI, ek={"bilesen": i, "hucre": len(bilesenler[i])})
    cerceve = set()
    for i, ic in bos.items():
        if sum(1 for j in ic if len(bilesenler[j]) >= _UYDU_HUCRE) >= 2:
            cerceve.add(i)
        if izl is not None:
            x0, y0, x1, y1 = kutular[i]
            izl.kaydet("kume", "cerceve", "cerceve_cikarildi" if i in cerceve else "cizim_sahibi",
                       geometri=((x0 * hucre, y0 * hucre), ((x1 + 1) * hucre, (y1 + 1) * hucre)),
                       kosul="icinde uydu olmayan (>= _UYDU_HUCRE) en az iki bilesen: pafta cercevesi",
                       olculen=sum(1 for j in ic if len(bilesenler[j]) >= _UYDU_HUCRE), esik=2,
                       neden="CERCEVE" if i in cerceve else "ICI_YALNIZ_ISARET",
                       ek={"bilesen": i, "icindekiler": len(ic)})

    buyuk = [i for i in range(len(bilesenler)) if i not in cerceve and len(bilesenler[i]) >= _UYDU_HUCRE]
    uydu = [i for i in range(len(bilesenler)) if i not in cerceve and len(bilesenler[i]) < _UYDU_HUCRE]
    sahip = {i: i for i in buyuk}
    for i in uydu:
        x0, y0, x1, y1 = kutular[i]
        en_iyi = None
        for j in buyuk:
            a, b, c, d = kutular[j]
            uzaklik = max(a - x1, x0 - c, b - y1, y0 - d, 0)
            if uzaklik <= _UYDU_UZAKLIK and (en_iyi is None or (uzaklik, len(bilesenler[j])) < en_iyi[:2]):
                en_iyi = (uzaklik, len(bilesenler[j]), j)
        sahip[i] = en_iyi[2] if en_iyi else i
        if izl is not None:
            izl.kaydet("kume", "uydu", "birlesti" if en_iyi else "yalniz",
                       geometri=((x0 * hucre, y0 * hucre), ((x1 + 1) * hucre, (y1 + 1) * hucre)),
                       kosul="uydu (< _UYDU_HUCRE hucre) en yakin buyuk bilesene, uzaklik <= _UYDU_UZAKLIK hucre",
                       olculen=None if en_iyi is None else en_iyi[0], esik=_UYDU_UZAKLIK,
                       ek={"bilesen": i, "hucre": len(bilesenler[i]), "sahip": sahip[i]})
    # The smallest outline that is not a frame owns what lies inside it.
    for i in sorted((i for i in bos if i not in cerceve), key=lambda i: -len(bilesenler[i])):
        for j in bos[i]:
            if j not in cerceve:
                sahip[j] = sahip.get(i, i)
                if izl is not None:
                    izl.kaydet("kume", "halka_sahipligi", "birlesti", kosul="cerceve olmayan en kucuk halka icini sahiplenir",
                               ek={"bilesen": j, "halka": i, "sahip": sahip[j]})

    gruplar: dict[int, list] = {}
    for i, j in sahip.items():
        gruplar.setdefault(j, []).extend(bilesenler[i])
    sonuc = KumeSonucu(hucre)
    sonuc.cerceveler = [tuple(v * hucre for v in (kutular[i][0], kutular[i][1], kutular[i][2] + 1, kutular[i][3] + 1))
                        for i in sorted(cerceve)]
    sirali = sorted(gruplar.values(), key=lambda u: (-len(u), _kutu(u)))

    try:
        from pafta.plan_bolge import _basliklar
        basliklar = _basliklar(msp)
    except _KRITIK_HATALAR:
        raise
    except Exception as _hata:  # noqa: BLE001 - titles are optional evidence
        _yutulan_hata("cizim_kume.cizim_kumelerini_bul", _hata)
        basliklar = []
    for no, uyeler in enumerate(sirali):
        for g in uyeler:
            sonuc._hucre_kume[g] = no
    kume_basliklari: dict[int, list] = {}
    for x, y, _h, metin, tur in basliklar:
        no = sonuc.kume_no(x, y)
        if no is not None:
            kume_basliklari.setdefault(no, []).append((metin, tur))
    for no, uyeler in enumerate(sirali):
        x0, y0, x1, y1 = _kutu(uyeler)
        bs = tuple(kume_basliklari.get(no, ()))
        turler = {t for _m, t in bs if t}
        tur = None if not turler else turler.pop() if len(turler) == 1 else "KARISIK"
        sonuc.kumeler.append(CizimKumesi(no, x0 * hucre, y0 * hucre, (x1 + 1) * hucre, (y1 + 1) * hucre,
                                         len(uyeler), bs, tur))
        if izl is not None:
            izl.kaydet("kume", "kume", "olustu",
                       geometri=((x0 * hucre, y0 * hucre), ((x1 + 1) * hucre, (y1 + 1) * hucre)),
                       neden=tur, olculen=len(uyeler), ek={"kume": no, "basliklar": list(bs)})
    return sonuc
