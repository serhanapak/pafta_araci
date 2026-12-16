"""Scale and column-layer *suggestion* from section labels written next to shapes.

Structural plans label columns with their section, e.g. ``SB21 70/30``. When a
closed shape on some layer measures 0.014 x 0.006 drawing units and the label
next to it says 70/30 cm, the drawing holds 5000 cm per unit (a 1/50 sheet
drawn in paper metres). One such pair proves nothing; many pairs on the same
layer that agree on one *standard* scale are the drawing's own statement of
its scale.

This module only suggests. It never selects a unit, never opens the physical
prescreen and never changes analysis input; the caller must show the
suggestion and the user must accept it. Accepted suggestions become ordinary
calibration references (``kalibrasyon_referanslari``) plus a column-layer
choice, so every downstream warning about unverified calibration still applies.

Measured on 128 real sheets (private, dogrulama/tum_paftalar_20261206): a
suggestion was produced for 71 and in every one it agreed with the scale known
independently (geometry range or the sheet's title block); no wrong scale.
Shapes on view/section/detail layers (``katman.kesit_detay_katmani_mi``) are not
evidence: details have their own scale (Spanish sheet E04, docs §31).
Known limits: modelspace shapes only (labels inside blocks are not read), and
labels must use the ``a/b`` or ``axb`` form with two- or three-digit cm values.

Closed shapes (polylines, hatches) and four-LINE rectangles are two
representations. Only one of them suggests: closed shapes, or LINE rectangles
when closed shapes give nothing. The other one can never suggest, outvote or
reinforce; it can only stop a suggestion (``_capraz_temsil_celiskisi``): a
second standard scale that reaches ``MIN_ESLESME`` distinct positions when both
representations are counted together is a conflict. LINE rectangles drawn
larger than a closed-shape suggestion and labelled like one of its shapes are
that element's enlarged detail and are not counted (docs §37, §58). Measured
on synthetic drawings only; the effect on real sheets is not measured.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
import math
import re

from ezdxf.math import Matrix44

from pafta.kalibrasyon import KalibrasyonReferansi
from pafta.katman import _siniflandir, kesit_detay_katmani_mi
from pafta.kolon import _dikdortgen_line_donguleri, _hatch_kolon_olculeri
from pafta.geometri import (
    dikdortgen_koselerini_normalize_et, dikdortgen_kenar_olculeri,
    metin_wcs_noktasi,
)
from pafta.dil import _m, _mf
from pafta import iz as _iz
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata

_BOYUT = re.compile(r"(?<![\d.,])(\d{2,3})\s*[/xX×]\s*(\d{2,3})(?![\d.,])")
# Physical section sizes a column label plausibly states, in cm.
_KESIT_CM = (15, 300)
# cm per drawing unit for model units (mm, cm, m) times common sheet scales.
_SAYFA_OLCEKLERI = (1, 20, 25, 50, 75, 100, 200)
STANDART_OLCEKLER = tuple(sorted({u * s for u in (0.1, 1.0, 100.0) for s in _SAYFA_OLCEKLERI}))
# A label rounds to whole cm; 2 % covers a 30 cm side drawn 0.5 cm off.
_ORAN_TOLERANSI = 0.02
MIN_ESLESME = 5
# Labels are searched within this many long-sides of the shape centre.
_ARAMA_KATSAYISI = 8.0
_EN_BOY_SINIRI = 12.0


@dataclass(frozen=True)
class EtiketEslesmesi:
    katman: str
    tur: str  # "pline", "hatch" or "line" (four-LINE rectangle)
    xmin: float
    ymin: float
    xmax: float
    ymax: float
    etiket: str
    uzun_cm: int
    kisa_cm: int
    cm_per_birim: float
    # WCS span and actual section widths; an axis-aligned box is only for location.
    kenarlar: tuple[float, float]
    referans: tuple[tuple[float, float], tuple[float, float]]


@dataclass(frozen=True)
class EtiketOlcekOnerisi:
    durum: str  # "ONERI", "CELISKILI", "YETERSIZ"
    cm_per_birim: float | None = None
    kolon_katmani: str | None = None
    eslesme_adedi: int = 0
    eslesmeler: tuple[EtiketEslesmesi, ...] = field(default_factory=tuple)
    rakip: tuple[tuple[str, float, int], ...] = field(default_factory=tuple)
    # Why a CELISKILI that is not a label count came about, and the evidence: for
    # "COKLU_OLCEK_BASLIGI" the titles and the scale denominators each one states.
    neden: str | None = None
    beyan: tuple[tuple[str, tuple[int, ...]], ...] = field(default_factory=tuple)

    @property
    def olcek_metni(self) -> str | None:
        """Human wording: '1/50 (çizim metre)' or '1:1 cm'."""
        if self.cm_per_birim is None:
            return None
        for birim, cm in (("m", 100.0), ("cm", 1.0), ("mm", 0.1)):
            sayfa = self.cm_per_birim / cm
            if abs(sayfa - round(sayfa)) < 1e-9 and round(sayfa) in _SAYFA_OLCEKLERI:
                sayfa = round(sayfa)
                return f"1:1 {birim}" if sayfa == 1 else _mf("1/{0} (çizim birimi {1})", sayfa, birim)
        return f"{self.cm_per_birim:g} cm/birim"

    def ozet(self) -> dict:
        return {
            "durum": self.durum,
            "cm_per_birim": self.cm_per_birim,
            "olcek": self.olcek_metni,
            "kolon_katmani": self.kolon_katmani,
            "eslesme_adedi": self.eslesme_adedi,
            "ornek_etiketler": [e.etiket for e in self.eslesmeler[:5]],
            "rakip": [list(r) for r in self.rakip],
            **({"neden": self.neden, "beyan": [[metin, list(paydalar)] for metin, paydalar in self.beyan]}
               if self.neden is not None else {}),
        }


def _standart_olcege_oturt(oran: float) -> float | None:
    for olcek in STANDART_OLCEKLER:
        if abs(oran - olcek) / olcek <= _ORAN_TOLERANSI:
            return olcek
    return None


def _sekil(katman, tur, pts, kenarlar):
    xs, ys = zip(*pts)
    # Join opposite edge midpoints along the longer section direction.
    # This stays inside the section and rotates with it.
    i = max(range(4), key=lambda n: math.dist(pts[n], pts[(n + 1) % 4]))
    def orta(a, b):
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    referans = (orta(pts[i], pts[(i - 1) % 4]),
                orta(pts[(i + 1) % 4], pts[(i + 2) % 4]))
    return katman, tur, min(xs), min(ys), max(xs), max(ys), kenarlar, referans


def _sekiller(msp):
    izl = _iz.etkin()
    for e in msp.query("LWPOLYLINE"):
        pts = dikdortgen_koselerini_normalize_et(e)
        if pts is None or tuple(e.dxf.get("extrusion", (0, 0, 1))) not in ((0, 0, 1), (0, 0, -1)):
            continue
        kenarlar = dikdortgen_kenar_olculeri(e)
        ocs = e.ocs()
        pts = [tuple(ocs.to_wcs((x, y, e.dxf.elevation)))[:2] for x, y in pts]
        if izl is not None:
            izl.kaydet("etiket", "sekil", "aday", handles=(e.dxf.handle,), geometri=pts, olculen=kenarlar,
                       ek={"katman": e.dxf.layer, "tur": "pline"})
        yield _sekil(e.dxf.layer, "pline", pts, kenarlar)
    for h in msp.query("HATCH"):
        try:
            olcu = _hatch_kolon_olculeri(h, Matrix44())
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001 - a malformed hatch is just not evidence
            continue
        if olcu is not None:
            if izl is not None:
                izl.kaydet("etiket", "sekil", "aday", handles=(h.dxf.handle,), geometri=olcu[0], olculen=olcu[1],
                           ek={"katman": h.dxf.layer, "tur": "hatch"})
            yield _sekil(h.dxf.layer, "hatch", *olcu)


def _gorunus_katmani_mi(katman, onbellek) -> bool:
    """Section/detail view layer whose name does not itself say column."""
    deger = onbellek.get(katman)
    if deger is None:
        deger = onbellek[katman] = bool(
            kesit_detay_katmani_mi(katman) and "KOLON" not in _siniflandir(katman))
    return deger


# Cell indices beyond this cannot be told apart reliably in double precision.
_IZGARA_INDIS_SINIRI = 2 ** 40


def _etiket_izgarasi(etiketler, hucre):
    """Labels by grid cell, or ``None`` when a grid cannot be built."""
    if not (math.isfinite(hucre) and hucre > 0):
        return None
    izgara = defaultdict(list)
    try:
        for etiket in etiketler:
            izgara[(math.floor(etiket[0] / hucre), math.floor(etiket[1] / hucre))].append(etiket)
    except (OverflowError, ValueError):
        return None
    return izgara


def _yakin_etiketler(izgara, hucre, etiketler, cx, cy, yaricap):
    """Labels that may lie within ``yaricap`` of a point: a superset, never fewer.

    One extra cell on every side covers floating-point rounding of the cell
    index, so the caller's exact distance test sees every label a full scan
    would see. Whenever the grid would not help or cannot be trusted, all
    labels are returned.
    """
    if izgara is None:
        return etiketler
    try:
        gx0 = math.floor((cx - yaricap) / hucre) - 1
        gx1 = math.floor((cx + yaricap) / hucre) + 1
        gy0 = math.floor((cy - yaricap) / hucre) - 1
        gy1 = math.floor((cy + yaricap) / hucre) + 1
    except (OverflowError, ValueError):
        return etiketler
    if (max(abs(gx0), abs(gx1), abs(gy0), abs(gy1)) > _IZGARA_INDIS_SINIRI
            or (gx1 - gx0 + 1) * (gy1 - gy0 + 1) > len(izgara)):
        return etiketler
    yakin = []
    for gx in range(gx0, gx1 + 1):
        for gy in range(gy0, gy1 + 1):
            yakin.extend(izgara.get((gx, gy), ()))
    return yakin


def _desteklenmeyen_kapali_olcek_destegi(msp) -> int:
    """Count independent closed-shape observations at a nonstandard scale.

    Such evidence is never converted into an accepted scale. A repeated,
    independently labelled unsupported scale only blocks a competing global
    suggestion, because the drawing's plan region cannot be identified from
    scale counts alone.
    """
    return _desteklenmeyen_destek(_sekiller(msp), list(_etiketler(msp)))


def _desteklenmeyen_destek(sekiller, etiketler) -> int:
    gorunus = {}
    adaylar = []
    for katman, _tur, x0, y0, x1, y1, kenarlar, _referans in sekiller:
        if _en_boy_siniri_asildi(kenarlar, (x0, y0, x1, y1)):
            continue
        if _gorunus_katmani_mi(katman, gorunus):
            continue
        adaylar.append(((x0 + x1) / 2, (y0 + y1) / 2, max(kenarlar), min(kenarlar)))
    if not adaylar or not etiketler:
        return 0

    # The grid only narrows which labels are tested; the distance and ratio
    # tests are unchanged, so the count equals a scan of every label.
    yaricaplar = sorted(_ARAMA_KATSAYISI * uzun for _cx, _cy, uzun, _kisa in adaylar)
    hucre = yaricaplar[len(yaricaplar) // 2]
    izgara = _etiket_izgarasi(etiketler, hucre)

    gozlemler = {}
    for cx, cy, uzun, kisa in adaylar:
        yaricap = _ARAMA_KATSAYISI * uzun
        en_yakin = None
        for lx, ly, uzun_cm, kisa_cm, metin in _yakin_etiketler(izgara, hucre, etiketler, cx, cy, yaricap):
            uzaklik = math.dist((cx, cy), (lx, ly))
            if uzaklik > yaricap:
                continue
            r1, r2 = uzun_cm / uzun, kisa_cm / kisa
            if abs(r1 - r2) / max(r1, r2) > _ORAN_TOLERANSI:
                continue
            aday = (uzaklik, (r1 + r2) / 2, metin)
            if en_yakin is None or aday < en_yakin:
                en_yakin = aday
        if en_yakin is None:
            continue
        oran = en_yakin[1]
        if _standart_olcege_oturt(oran) is not None:
            continue
        anahtar = (round(cx, 9), round(cy, 9))
        gozlemler.setdefault(anahtar, []).append(oran)

    tekil = []
    for oranlar in gozlemler.values():
        oranlar.sort()
        tekil.append(oranlar[len(oranlar) // 2])
    kumeler = []
    for oran in sorted(tekil):
        for kume in kumeler:
            merkez = sorted(kume)[len(kume) // 2]
            if abs(oran - merkez) / merkez <= _ORAN_TOLERANSI:
                kume.append(oran)
                break
        else:
            kumeler.append([oran])
    return max(map(len, kumeler), default=0)


def _cizgi_sekilleri(msp, hatalar=None):
    """Four separate LINEs closing a rectangle (docs §37).

    Sta4CAD pen-layer sheets (PENC3/PENC4) draw every column this way and have
    no polyline at all. They suggest a scale only when polylines and hatches
    give none: on sheets with both, the LINE rectangles are mostly enlarged
    1/20-1/25 details and would turn a clear plan scale into a conflict.
    Next to a closed-shape suggestion they are read only to detect a second,
    independently labelled scale (``_capraz_temsil_celiskisi``).
    """
    katmanlar = {e.dxf.layer for e in msp.query("LINE")}
    try:
        # The loop search is lazy: it has to be consumed here for a failure
        # to be caught, otherwise it would surface in the caller's loop and
        # take a valid closed-shape suggestion down with it.
        donguler = list(_dikdortgen_line_donguleri(msp, katmanlar))
    except _KRITIK_HATALAR:
        raise
    except Exception as _hata:  # noqa: BLE001 - loop search is optional evidence
        _yutulan_hata("etiket_olcek._cizgi_sekilleri", _hata)
        # Next to a closed-shape suggestion these loops are veto evidence: the
        # caller that decides a scale must know that they are missing.
        if hatalar is not None:
            hatalar.append(type(_hata).__name__)
        donguler = ()
    for pts, kenarlar, _alan, _handles, ents in donguler:
        yield _sekil(ents[0].dxf.layer, "line", pts, kenarlar)


# Words a column or wall label may carry besides its code and size. Any other
# word of four or more letters ("70 x 90 masa", "50/50 KOMODIN": furniture on
# an architectural sheet) means the text is not a structural section label.
_ELEMAN_KELIMELERI = {
    "KOLON", "KOLONU", "PERDE", "PERDESI", "SUTUN", "COLUMN", "PILAR", "PILARES", "PILASTRO",
    "PILASTRI", "STUTZE", "STUETZE", "POTEAU", "POTEAUX", "WALL", "PANTALLA", "MURO",
}
_KELIME = re.compile(r"[^\W\d_]{4,}")


def _eleman_etiketi_gibi(metin, m) -> bool:
    kalan = (metin[:m.start()] + " " + metin[m.end():]).upper()
    kalan = kalan.translate(str.maketrans("ÇĞİÖŞÜ", "CGIOSU"))
    return all(k in _ELEMAN_KELIMELERI for k in _KELIME.findall(kalan))


def _etiketler(msp):
    izl = _iz.etkin()
    for t in msp.query("TEXT MTEXT"):
        try:
            metin = t.plain_text() if t.dxftype() == "MTEXT" else t.dxf.text
            konum = metin_wcs_noktasi(t)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        m = _BOYUT.search(metin or "")
        if not m:
            continue
        if not _eleman_etiketi_gibi(metin, m):
            if izl is not None:
                izl.kaydet("etiket", "etiket", "elendi", handles=(t.dxf.handle,), geometri=(konum.x, konum.y),
                           kosul="olcu disindaki 4+ harfli kelimeler eleman kelimesi", olculen=metin[:60],
                           neden="ELEMAN_ETIKETI_DEGIL")
            continue
        a, b = int(m.group(1)), int(m.group(2))
        if _KESIT_CM[0] <= min(a, b) and max(a, b) <= _KESIT_CM[1]:
            if izl is not None:
                izl.kaydet("etiket", "etiket", "aday", handles=(t.dxf.handle,), geometri=(konum.x, konum.y),
                           olculen=[max(a, b), min(a, b)], ek={"metin": metin.strip()[:40]})
            yield float(konum.x), float(konum.y), max(a, b), min(a, b), metin.strip()[:40]
        elif izl is not None:
            izl.kaydet("etiket", "etiket", "elendi", handles=(t.dxf.handle,), geometri=(konum.x, konum.y),
                       kosul="_KESIT_CM[0] <= kisa ve uzun <= _KESIT_CM[1]", olculen=[a, b], esik=list(_KESIT_CM),
                       neden="KESIT_ARALIK_DISI")


def blok_ici_etiket_adedi(doc) -> int:
    """Section labels that reach model space through block placements: every placement
    of a block counts its labels again (an array placement once per cell), nested blocks
    included; a block that places itself is followed once.

    The label-scale reader uses model-space texts only: a label inside a block is not
    evidence for a scale suggestion (not supported). This count exists so that the
    missing support is said, not hidden: no suggestion is derived from it.
    """
    bellek, yolda = {}, set()

    def yerlesimler(yerlesim):
        toplam = 0
        for ref in yerlesim.query("INSERT"):
            ad = ref.dxf.get("name")
            hucre = max(1, int(ref.dxf.get("row_count", 1) or 1)) * max(1, int(ref.dxf.get("column_count", 1) or 1))
            toplam += hucre * blok_adedi(ad)
        return toplam

    def blok_adedi(ad):
        if ad in bellek:
            return bellek[ad]
        blok = doc.blocks.get(ad) if ad else None
        if blok is None or ad in yolda:
            return 0
        yolda.add(ad)
        try:
            adet = sum(1 for _ in _etiketler(blok)) + yerlesimler(blok)
        finally:
            yolda.discard(ad)
        bellek[ad] = adet
        return adet

    return yerlesimler(doc.modelspace())


# A drawing scale written as 1/50 or 1:50 ("Ö:1/50", "(1/50, 1/25)"): not part of a longer number
# ("11:50", "1/50.5") or of a longer fraction ("1/1/50"). "1/20,1/50" without a space reads as a
# decimal and is not counted: the check then does not stop, as before it existed.
_OLCEK_YAZISI = re.compile(r"(?<![\d/])(?<!\d[.,])1\s*[/:]\s*(\d{1,3})(?!\d|[.,]\d|\s*[/:]\s*\d)")


def coklu_olcek_basliklari(msp) -> list[tuple[str, tuple[int, ...]]]:
    """Drawing titles that state two or more different drawing scales.

    A title such as "KOLON APLİKASYON PLANI (1/50, 1/25)" states that the drawing it
    heads holds parts drawn at different scales (on the measured sheets: column
    sections enlarged twice and placed on the 1/50 plan grid). One scale read from
    the labels then cannot be the scale of the whole sheet, whichever scale the
    labels support. Titles are found as for the plan regions
    (``plan_bolge._basliklar``: text taller than the sheet's usual text that names a
    drawing type or a plan); a drawing-scale denominator counts when the label rule
    can suggest it as a page scale (``_SAYFA_OLCEKLERI`` without 1:1). Only ever
    used to withhold a suggestion; no scale is read from a title.
    """
    from pafta.plan_bolge import _basliklar
    sayfa = set(_SAYFA_OLCEKLERI) - {1}
    sonuc = []
    for _x, _y, _h, metin, _tur in _basliklar(msp):
        paydalar = sorted({int(p) for p in _OLCEK_YAZISI.findall(metin)} & sayfa)
        if len(paydalar) >= 2:
            sonuc.append((metin, tuple(paydalar)))
    return sonuc


def _denetlenemeyen_oneri(oneri) -> EtiketOlcekOnerisi:
    """A suggestion whose safety check could not run is withheld (fails closed).

    A wrong scale is worse than no scale: when a check that can only withhold a
    suggestion raises, the suggestion is not offered as if the check had passed
    (Beta 3 independent audit, O3). The skipped step is still reported
    (``ADIM_HATASI_ATLANDI``) and the stop message says why there is no
    suggestion.
    """
    if oneri.durum != "ONERI":
        return oneri
    return EtiketOlcekOnerisi("CELISKILI", eslesme_adedi=oneri.eslesme_adedi,
                              rakip=((oneri.kolon_katmani, oneri.cm_per_birim, oneri.eslesme_adedi),),
                              neden="OLCEK_DENETIMI_YAPILAMADI")


def _coklu_olcek_basligiyla_durdur(oneri, msp) -> EtiketOlcekOnerisi:
    """ONERI -> CELISKILI when a drawing title states several scales (see above)."""
    if oneri.durum != "ONERI":
        return oneri
    try:
        beyan = coklu_olcek_basliklari(msp)
    except _KRITIK_HATALAR:
        raise
    except Exception as _hata:  # noqa: BLE001 - recorded; the suggestion is withheld, not passed
        _yutulan_hata("etiket_olcek._coklu_olcek_basligiyla_durdur", _hata)
        return _denetlenemeyen_oneri(oneri)
    izl = _iz.etkin()
    if not beyan:
        if izl is not None:
            izl.kaydet("etiket", "coklu_olcek_basligi", "gecti", kosul="hicbir baslik iki ayri olcek yazmiyor")
        return oneri
    if izl is not None:
        izl.kaydet("etiket", "coklu_olcek_basligi", "CELISKILI", neden="COKLU_OLCEK_BASLIGI",
                   kosul="hicbir baslik iki ayri olcek yazmiyor", olculen=[[m, list(p)] for m, p in beyan],
                   ek={"onerilen": oneri.cm_per_birim, "kolon_katmani": oneri.kolon_katmani})
    return EtiketOlcekOnerisi("CELISKILI", eslesme_adedi=oneri.eslesme_adedi,
                              rakip=((oneri.kolon_katmani, oneri.cm_per_birim, oneri.eslesme_adedi),),
                              neden="COKLU_OLCEK_BASLIGI", beyan=tuple(beyan))


def etiket_olcek_onerisi(doc, coklu_olcek_basligi: bool = True) -> EtiketOlcekOnerisi:
    """Return the best-supported (scale, column layer) or why there is none.

    ``coklu_olcek_basligi=False`` skips the multi-scale title check: for a caller that
    reads only the column layer (plan region finding), not the scale. Only a call that
    decides the scale (the default) withholds a suggestion whose safety check could
    not run.
    """
    msp = doc.modelspace()
    etiketler, kapali = list(_etiketler(msp)), list(_sekiller(msp))
    cizgi = []
    cizgi_hatalari = []

    def cizgiler():
        if not cizgi:
            cizgi.append(list(_cizgi_sekilleri(msp, cizgi_hatalari)))
        return cizgi[0]

    izl = _iz.etkin()
    if izl is not None:
        izl.kaydet("etiket", "baglam", "basladi", neden="TUM_CIZIM",
                   olculen={"etiket": len(etiketler), "kapali_sekil": len(kapali)})
    oneri = _kaynaklardan_oneri(etiketler, kapali, cizgiler)
    if oneri.durum == "ONERI":
        try:
            from pafta.cizim_baglam import dusey_gorunus_bolgeleri
            # Level-ladder boxes only: title evidence covers a whole drawing cluster and
            # withdrew correct suggestions on real sheets (docs section 74).
            oneri = _dusey_gorunus_disinda_dogrula(oneri, dusey_gorunus_bolgeleri(doc, baslik=False),
                                                   etiketler, kapali, cizgiler)
        except _KRITIK_HATALAR:
            raise
        except Exception as hata:  # noqa: BLE001 - recorded; a scale decision is withheld below
            _yutulan_hata("etiket_olcek.etiket_olcek_onerisi", hata)
            if izl is not None:
                izl.kaydet("etiket", "dusey_gorunus", "atlandi", neden="BAGLAM_HATASI",
                           ek={"hata": type(hata).__name__})
            if coklu_olcek_basligi:
                oneri = _denetlenemeyen_oneri(oneri)
    if coklu_olcek_basligi and cizgi_hatalari:
        oneri = _denetlenemeyen_oneri(oneri)
    if coklu_olcek_basligi:
        oneri = _coklu_olcek_basligiyla_durdur(oneri, msp)
    if izl is not None:
        izl.kaydet("etiket", "sonuc", oneri.durum, neden=oneri.durum, olculen=oneri.ozet())
    return oneri


def _dusey_gorunus_disinda_dogrula(oneri, bolgeler, etiketler, kapali, cizgiler) -> EtiketOlcekOnerisi:
    """A suggestion must also stand on the evidence outside elevations and sections.

    An opening drawn in an elevation with its tag and size ("P9 90/80") is a
    rectangle with a matching label, exactly like a column in plan; what
    differs is the drawing it stands in (docs section 74). The decision has
    already been taken on all evidence, so every conflict is seen. If any of
    its matches lies in a vertical view, the decision is taken again without
    the labels and shapes of those views; the suggestion is kept only when
    that second decision suggests the same scale, and its matches become the
    calibration references. This can only withhold a suggestion.
    """
    if oneri.durum != "ONERI" or not bolgeler or not oneri.eslesmeler:
        return oneri

    def icinde(x, y):
        return any(b.icinde(x, y) for b in bolgeler)

    if not any(icinde((e.xmin + e.xmax) / 2, (e.ymin + e.ymax) / 2) for e in oneri.eslesmeler):
        return oneri
    izl = _iz.etkin()
    if izl is not None:
        izl.kaydet("etiket", "dusey_gorunus", "yeniden_karar",
                   kosul="oneri eslesmelerinden biri kot merdiveni kutusunda: karar o kutular disinda yeniden",
                   olculen=[[(e.xmin + e.xmax) / 2, (e.ymin + e.ymax) / 2] for e in oneri.eslesmeler
                            if icinde((e.xmin + e.xmax) / 2, (e.ymin + e.ymax) / 2)],
                   ek={"kutu_sayisi": len(bolgeler)})

    def orta(s):
        return (s[2] + s[4]) / 2, (s[3] + s[5]) / 2

    disarida = _kaynaklardan_oneri(
        [e for e in etiketler if not icinde(e[0], e[1])],
        [s for s in kapali if not icinde(*orta(s))],
        lambda: [s for s in cizgiler() if not icinde(*orta(s))])
    if disarida.durum == "ONERI" and disarida.cm_per_birim == oneri.cm_per_birim:
        if izl is not None:
            izl.kaydet("etiket", "dusey_gorunus", "gecti", kosul="disaridaki karar ayni olcegi onerir",
                       olculen=disarida.cm_per_birim, esik=oneri.cm_per_birim)
        return disarida
    if izl is not None:
        izl.kaydet("etiket", "dusey_gorunus", "geri_cekildi", neden="DUSEY_GORUNUS_DISINDA_DESTEK_YOK",
                   kosul="disaridaki karar ayni olcegi onerir",
                   olculen={"durum": disarida.durum, "cm_per_birim": disarida.cm_per_birim},
                   esik=oneri.cm_per_birim)
    return EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=disarida.eslesme_adedi if disarida.durum == "ONERI" else 0)


def _kaynaklardan_oneri(etiketler, kapali_sekiller, cizgi_sekilleri) -> EtiketOlcekOnerisi:
    """The decision of ``etiket_olcek_onerisi`` on given labels and shapes.

    ``cizgi_sekilleri`` is called at most once, only when LINE rectangles are
    needed. Used with a subset to judge one drawing cluster on its own.
    """
    cizgi_onbellek = []

    def cizgiler():
        if not cizgi_onbellek:
            cizgi_onbellek.append(list(cizgi_sekilleri()))
        return cizgi_onbellek[0]

    izl = _iz.etkin()

    def izle(karar, neden, temsil, **alanlar):
        izl.kaydet("etiket", "temsil_karari", karar, neden=neden, ek={"temsil": temsil}, **alanlar)

    if izl is not None:
        izl.kaydet("etiket", "temsil", "basladi", neden="KAPALI")
    kapali_eslesmeler = _eslesmeleri_bul(kapali_sekiller, etiketler)
    kapali = _karar(kapali_eslesmeler)
    if kapali.durum == "CELISKILI":
        if izl is not None:
            izle("CELISKILI", "KAPALI_SEKIL_CELISKISI", "kapali", olculen=[list(r) for r in kapali.rakip])
        return kapali

    destek = _desteklenmeyen_destek(kapali_sekiller, etiketler)
    if kapali.durum == "ONERI":
        if destek >= MIN_ESLESME:
            if izl is not None:
                izle("YETERSIZ", "STANDART_DISI_OLCEK_DESTEGI", "kapali",
                     kosul="standart disi olcek destegi < MIN_ESLESME", olculen=destek, esik=MIN_ESLESME)
            return EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=destek)
        if izl is not None:
            izl.kaydet("etiket", "temsil", "basladi", neden="CIZGI_CAPRAZ")
        cizgi_eslesmeler = _eslesmeleri_bul(cizgiler(), etiketler)
        sonuc = (_capraz_temsil_celiskisi(kapali, kapali_eslesmeler, cizgi_eslesmeler, cizgi_detayi_ayikla=True)
                 or _tekrarlari_tekillestir(kapali))
        if izl is not None:
            izle(sonuc.durum, "KAPALI_SEKIL_ONERISI" if sonuc.durum == "ONERI" else "CAPRAZ_TEMSIL_CELISKISI",
                 "kapali", olculen={"cm_per_birim": sonuc.cm_per_birim, "eslesme": sonuc.eslesme_adedi,
                                    "referans": len(sonuc.eslesmeler), "rakip": [list(r) for r in sonuc.rakip]},
                 esik={"standart_disi_destek": destek, "MIN_ESLESME": MIN_ESLESME})
        return sonuc

    # LINE rectangles remain a fallback: when closed shapes already support a
    # scale, independent LINE groups may be enlarged section details. The
    # fallback cannot override a closed-geometry conflict, and repeated
    # unsupported closed evidence blocks a LINE-derived global suggestion.
    if izl is not None:
        izl.kaydet("etiket", "temsil", "basladi", neden="CIZGI_YEDEK",
                   kosul="kapali sekiller oneri vermedi", olculen=kapali.durum)
    cizgi_eslesmeler = _eslesmeleri_bul(cizgiler(), etiketler)
    cizgi = _karar(cizgi_eslesmeler)
    if cizgi.durum == "ONERI":
        if destek >= MIN_ESLESME:
            if izl is not None:
                izle("YETERSIZ", "STANDART_DISI_OLCEK_DESTEGI", "cizgi",
                     kosul="standart disi olcek destegi < MIN_ESLESME", olculen=destek, esik=MIN_ESLESME)
            return EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=destek)
        sonuc = (_capraz_temsil_celiskisi(cizgi, cizgi_eslesmeler, kapali_eslesmeler, cizgi_detayi_ayikla=False)
                 or _tekrarlari_tekillestir(cizgi))
        if izl is not None:
            izle(sonuc.durum, "CIZGI_ONERISI" if sonuc.durum == "ONERI" else "CAPRAZ_TEMSIL_CELISKISI", "cizgi",
                 olculen={"cm_per_birim": sonuc.cm_per_birim, "eslesme": sonuc.eslesme_adedi,
                          "referans": len(sonuc.eslesmeler), "rakip": [list(r) for r in sonuc.rakip]})
        return sonuc
    sonuc = cizgi if cizgi.durum != "YETERSIZ" else kapali
    if izl is not None:
        izle(sonuc.durum, "CIZGI_" + cizgi.durum if cizgi.durum != "YETERSIZ" else "KAPALI_" + kapali.durum,
             "cizgi" if cizgi.durum != "YETERSIZ" else "kapali",
             olculen={"kapali": kapali.durum, "cizgi": cizgi.durum, "eslesme": sonuc.eslesme_adedi})
    return sonuc


def _konum(eslesme: EtiketEslesmesi) -> tuple[float, float]:
    """Centre used to count one physical position once."""
    return (round((eslesme.xmin + eslesme.xmax) / 2, 9),
            round((eslesme.ymin + eslesme.ymax) / 2, 9))


_KOD_PARCASI = re.compile(r"[^\W_]+")
_TR_SADELESTIR = str.maketrans("ÇĞİÖŞÜ", "CGIOSU")
_OLCU_BIRIMLERI = {"CM", "MM"}


def _etiket_anahtari(eslesme: EtiketEslesmesi) -> tuple[tuple[int, int], frozenset]:
    """Section size and the element-code tokens a label carries besides it.

    ``S12 (30/70)`` and ``KOLON S12 70x30 cm`` both give ((70, 30), {"S12"});
    a size written alone gives an empty code.
    """
    metin = eslesme.etiket
    m = _BOYUT.search(metin)
    kalan = metin if m is None else metin[:m.start()] + " " + metin[m.end():]
    kalan = kalan.upper().translate(_TR_SADELESTIR)
    kod = frozenset(p for p in _KOD_PARCASI.findall(kalan)
                    if p not in _ELEMAN_KELIMELERI and p not in _OLCU_BIRIMLERI)
    return (eslesme.uzun_cm, eslesme.kisa_cm), kod


def _capraz_temsil_celiskisi(lider, lider_eslesmeleri, diger_eslesmeler, *, cizgi_detayi_ayikla):
    """A second scale that is supported only across both representations.

    ``lider`` is the ONERI of one representation; ``diger_eslesmeler`` are the
    label matches of the other. Inside one representation a second standard
    scale at ``MIN_ESLESME`` distinct positions is already a conflict
    (``_karar``). A rival group drawn partly or wholly in the other
    representation was invisible to that test; here both are counted together
    for every scale other than the suggested one. Nothing is added to the
    suggestion itself: the result is either the same ONERI or CELISKILI.

    ``cizgi_detayi_ayikla`` (closed-shape suggestion, LINE rivals): a LINE
    rectangle drawn larger than the suggested scale whose label has the section
    size of a suggested shape and no different element code is that element's
    enlarged detail, not an independent group, and is skipped. Real sheets
    place 1/20-1/25 LINE details next to a 1/50 plan (docs §37). A size
    written without a code cannot contradict; only labels that name another
    element, state another size, or shapes that are not enlarged count.
    """
    olcek = lider.cm_per_birim
    konumlar = defaultdict(set)
    katmanlar = defaultdict(Counter)

    def say(eslesme):
        konumlar[eslesme.cm_per_birim].add(_konum(eslesme))
        katmanlar[eslesme.cm_per_birim][(eslesme.katman, eslesme.tur)] += 1

    lider_etiketleri = defaultdict(set)
    for eslesme in lider_eslesmeleri:
        if eslesme.cm_per_birim != olcek:
            say(eslesme)
        elif cizgi_detayi_ayikla:
            boyut, kod = _etiket_anahtari(eslesme)
            lider_etiketleri[boyut].add(kod)
    izl = _iz.etkin()
    for eslesme in diger_eslesmeler:
        if eslesme.cm_per_birim == olcek:
            continue
        if cizgi_detayi_ayikla and eslesme.cm_per_birim < olcek:
            boyut, kod = _etiket_anahtari(eslesme)
            if any(kod <= diger or diger <= kod for diger in lider_etiketleri.get(boyut, ())):
                if izl is not None:
                    izl.kaydet("etiket", "capraz_temsil", "elendi", neden="BUYUTULMUS_DETAY",
                               geometri=((eslesme.xmin, eslesme.ymin), (eslesme.xmax, eslesme.ymax)),
                               kosul="buyuk cizilmis LINE dikdortgeni onerilen sekille ayni boyut ve kod",
                               olculen=eslesme.cm_per_birim, esik=olcek,
                               ek={"etiket": eslesme.etiket, "katman": eslesme.katman})
                continue
        say(eslesme)

    rakip = sorted(
        ((katmanlar[s].most_common(1)[0][0][0], s, len(k))
         for s, k in konumlar.items() if len(k) >= MIN_ESLESME),
        key=lambda r: (-r[2], r[1], r[0]))
    if izl is not None:
        izl.kaydet("etiket", "capraz_temsil", "CELISKILI" if rakip else "gecti",
                   kosul="onerilen disindaki her olcek iki temsilde birlikte < MIN_ESLESME konum",
                   olculen={str(s): len(k) for s, k in konumlar.items()}, esik=MIN_ESLESME,
                   neden="CAPRAZ_TEMSIL_CELISKISI" if rakip else None,
                   ek={"onerilen": olcek, "cizgi_detayi_ayikla": cizgi_detayi_ayikla})
    if not rakip:
        return None
    return EtiketOlcekOnerisi("CELISKILI", eslesme_adedi=lider.eslesme_adedi, rakip=tuple(rakip))


def _tekrarlari_tekillestir(oneri: EtiketOlcekOnerisi) -> EtiketOlcekOnerisi:
    """Keep one calibration reference per center and suggested scale."""
    benzersiz = {}
    for eslesme in oneri.eslesmeler:
        benzersiz.setdefault((*_konum(eslesme), eslesme.cm_per_birim), eslesme)
    return replace(oneri, eslesmeler=tuple(benzersiz.values()))


def _en_boy_siniri_asildi(kenarlar, koordinatlar) -> bool:
    """12:1 sınırını, koordinatların temsil hatası kadar belirsiz kabul et.

    Döndürme/öteleme/ölçekleme sonrası aynı matematiksel 12:1 kesitin kenar
    oranı, koordinat büyüklüğü kısa kenara göre arttıkça birkaç ULP kayabilir.
    Bir koordinatın en çok yarım ULP temsil hatası vardır; iki uç noktanın
    farkında ve iki eksendeki normda toplam geometrik üst sınır
    ``sqrt(2) * max_ulp`` olur. Oran için kısa ve uzun kenar belirsizliğini
    birleştirip bu sınırı 12:1'e yayar. Bu, çizim koordinatlarının ayırt
    edemediği dar aralığı temsil eder; tolerans sabit veya ölçekten bağımsız
    değildir. Sınırdan daha uzaktaki değerler reddedilir.
    """
    kisa, uzun = sorted(map(float, kenarlar))
    if not (math.isfinite(kisa) and math.isfinite(uzun)) or kisa <= 0:
        return True
    koordinat_ulp = max((math.ulp(float(v)) for v in koordinatlar), default=0.0)
    # Both side lengths have endpoint-subtraction uncertainty. The extra
    # 4*epsilon covers the two hypot evaluations and ratio arithmetic.
    goreli_hata = 2.0 * math.sqrt(2.0) * koordinat_ulp / kisa + 4.0 * math.ulp(1.0)
    en_buyuk_olasi_oran = uzun / kisa - _EN_BOY_SINIRI * goreli_hata
    return en_buyuk_olasi_oran > _EN_BOY_SINIRI


def _oneri(msp, kaynak) -> EtiketOlcekOnerisi:
    """Decision of one representation on its own (``kaynak``: its shapes)."""
    return _karar(_eslesmeleri_bul(kaynak, list(_etiketler(msp))))


def _eslesmeleri_bul(kaynak, etiketler) -> list[EtiketEslesmesi]:
    """Match each eligible shape with its nearest fitting standard-scale label."""
    sekiller = []
    izl = _iz.etkin()
    for katman, tur, x0, y0, x1, y1, kenarlar, referans in kaynak:
        w, h = kenarlar
        if (min(w, h) > 0 and all(map(math.isfinite, (x0, y0, x1, y1)))
                and not _en_boy_siniri_asildi(kenarlar, (x0, y0, x1, y1))):
            sekiller.append((katman, tur, x0, y0, x1, y1, kenarlar, referans))
        elif izl is not None:
            izl.kaydet("etiket", "sekil_uygunlugu", "elendi", geometri=((x0, y0), (x1, y1)),
                       kosul="kisa kenar > 0, sonlu ve uzun/kisa <= 12 (ULP payli)", olculen=list(kenarlar),
                       esik=_EN_BOY_SINIRI, neden="EN_BOY_VEYA_GECERSIZ", ek={"katman": katman, "tur": tur})
    if not sekiller or not etiketler:
        return []

    uzunlar = sorted(max(s[6]) for s in sekiller)
    hucre = uzunlar[len(uzunlar) // 2] * _ARAMA_KATSAYISI
    izgara = defaultdict(list)
    for etiket in etiketler:
        izgara[(math.floor(etiket[0] / hucre), math.floor(etiket[1] / hucre))].append(etiket)

    # Section and detail views are drawn at their own scale and label beam
    # sections too: a shape there is no evidence of the plan scale, unless the
    # layer name itself says column (COLUMN_DET3 holds column outlines). The
    # search cell above still uses every shape, so other matches are unchanged.
    gorunus = {}
    eslesmeler = []
    for katman, tur, x0, y0, x1, y1, kenarlar, referans in sekiller:
        if _gorunus_katmani_mi(katman, gorunus):
            if izl is not None:
                izl.kaydet("etiket", "sekil_uygunlugu", "elendi", geometri=((x0, y0), (x1, y1)),
                           kosul="kesit/detay gorunus katmani degil (adinda KOLON yoksa)", olculen=katman,
                           neden="GORUNUS_KATMANI", ek={"tur": tur})
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        uzun, kisa = max(kenarlar), min(kenarlar)
        gx, gy = math.floor(cx / hucre), math.floor(cy / hucre)
        # A column's own label often sits as close as a beam label ("KZ02
        # (25/60)") next to it; take the nearest label that fits the shape on
        # both sides and snaps to a standard scale, not merely the nearest.
        # CD-06: every fitting label at the nearest distance is kept. Equally
        # near labels that imply different scales are no evidence for either
        # (the file order used to pick the winner); equal ones are ordered by
        # their text so the record does not depend on the file order either.
        uygun = []
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for etiket in izgara.get((gx + i, gy + j), ()):
                    d = math.dist((cx, cy), etiket[:2])
                    if d > _ARAMA_KATSAYISI * uzun:
                        continue
                    _, _, uzun_cm, kisa_cm, metin = etiket
                    r1, r2 = uzun_cm / uzun, kisa_cm / kisa
                    if abs(r1 - r2) / max(r1, r2) > _ORAN_TOLERANSI:
                        continue
                    olcek = _standart_olcege_oturt((r1 + r2) / 2)
                    if olcek is not None:
                        uygun.append((d, metin, uzun_cm, kisa_cm, olcek))
        en_yakin = None
        if uygun:
            dmin = min(u[0] for u in uygun)
            pay = 4.0 * math.ulp(max(abs(cx), abs(cy), dmin, 1.0))
            esit = sorted((u for u in uygun if u[0] - dmin <= pay), key=lambda u: (u[4], u[1], u[2], u[3]))
            if len({u[4] for u in esit}) == 1:
                en_yakin = esit[0]
            elif izl is not None:
                izl.kaydet("etiket", "eslesme", "elendi", geometri=((x0, y0), (x1, y1)),
                           neden="ESIT_UZAKLIKTA_FARKLI_OLCEK",
                           kosul="en yakin uygun etiketler ayni olcegi gosterir",
                           olculen={"uzaklik": dmin, "olcekler": sorted({u[4] for u in esit})},
                           ek={"katman": katman, "tur": tur, "etiketler": [u[1] for u in esit]})
        if en_yakin is not None:
            _, metin, uzun_cm, kisa_cm, olcek = en_yakin
            eslesmeler.append(EtiketEslesmesi(katman, tur, x0, y0, x1, y1, metin, uzun_cm, kisa_cm, olcek, kenarlar, referans))
            if izl is not None:
                izl.kaydet("etiket", "eslesme", "eslesti", geometri=((x0, y0), (x1, y1)),
                           kosul="en yakin etiket, iki yon orani %2 icinde ve standart olcege oturur",
                           olculen={"uzaklik": en_yakin[0], "oran": [uzun_cm / uzun, kisa_cm / kisa]},
                           esik={"arama_yaricapi": _ARAMA_KATSAYISI * uzun, "oran_toleransi": _ORAN_TOLERANSI},
                           ek={"katman": katman, "tur": tur, "etiket": metin, "cm_per_birim": olcek})
        elif izl is not None and not uygun:
            izl.kaydet("etiket", "eslesme", "elendi", geometri=((x0, y0), (x1, y1)), neden="ETIKET_YOK",
                       kosul="arama yaricapinda iki yon orani tutan ve standart olcege oturan etiket",
                       esik={"arama_yaricapi": _ARAMA_KATSAYISI * uzun, "oran_toleransi": _ORAN_TOLERANSI},
                       ek={"katman": katman, "tur": tur})
    return eslesmeler


def _karar(eslesmeler) -> EtiketOlcekOnerisi:
    """ONERI, CELISKILI or YETERSIZ from the label matches of one representation."""
    # A pline and a hatch drawn on the same column are one observation.
    konum_olcek = {}
    for e in eslesmeler:
        konum_olcek.setdefault(_konum(e), set()).add(e.cm_per_birim)
    olcek_sayisi = Counter(s for olcekler in konum_olcek.values() for s in olcekler)
    izl = _iz.etkin()
    if izl is not None:
        izl.kaydet("etiket", "karar", "sayildi", kosul="konum basina bir gozlem, olcek basina konum sayisi",
                   olculen={str(s): n for s, n in olcek_sayisi.most_common()}, esik=MIN_ESLESME,
                   ek={"eslesme": len(eslesmeler)})
    if not olcek_sayisi or olcek_sayisi.most_common(1)[0][1] < MIN_ESLESME:
        if izl is not None:
            izl.kaydet("etiket", "karar", "YETERSIZ", neden="MIN_ESLESME",
                       kosul="en cok desteklenen olcek >= MIN_ESLESME konum",
                       olculen=max(olcek_sayisi.values(), default=0), esik=MIN_ESLESME)
        return EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=max(olcek_sayisi.values(), default=0))
    (en_iyi, adet), *digerleri = olcek_sayisi.most_common()
    katman_sayisi = Counter((e.katman, e.tur) for e in eslesmeler if e.cm_per_birim == en_iyi)
    # A second independently supported scale is a real ambiguity even when
    # its group is smaller. Population majority cannot identify which group
    # is the main plan, so retain the conflict and require the existing user
    # calibration flow to stop until the drawing is disambiguated.
    rakip = tuple(
        (k, s, n) for s, n in digerleri if n >= MIN_ESLESME
        for (k, _t), _n in Counter((e.katman, e.tur) for e in eslesmeler if e.cm_per_birim == s).most_common(1)
    )
    if rakip:
        if izl is not None:
            izl.kaydet("etiket", "karar", "CELISKILI", neden="IKINCI_OLCEK",
                       kosul="ikinci bir standart olcek < MIN_ESLESME konum", olculen=[list(r) for r in rakip],
                       esik=MIN_ESLESME, ek={"en_iyi": en_iyi, "adet": adet})
        return EtiketOlcekOnerisi("CELISKILI", eslesme_adedi=adet, rakip=rakip)

    # The same coded label repeated on many shapes is one statement about one
    # element type, not independent evidence: a door or window tag
    # ("P9 90/80") sits on every opening of its type, while the columns of a
    # plan carry different codes. A suggestion needs MIN_ESLESME distinct
    # element identities; a size written without a code counts by position.
    # This can only withhold a suggestion, it never removes a conflict.
    kimlikler = set()
    for e in eslesmeler:
        if e.cm_per_birim == en_iyi:
            _boyut, kod = _etiket_anahtari(e)
            kimlikler.add(kod or _konum(e))
    if len(kimlikler) < MIN_ESLESME:
        if izl is not None:
            izl.kaydet("etiket", "karar", "YETERSIZ", neden="KIMLIK_SARTI",
                       kosul="farkli eleman kimligi (kod ya da kodsuz konum) >= MIN_ESLESME",
                       olculen=len(kimlikler), esik=MIN_ESLESME,
                       ek={"en_iyi": en_iyi, "konum": adet, "kimlikler": sorted(map(repr, kimlikler))[:20]})
        return EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=len(kimlikler))

    # Prefer a named layer over "0" and outlines over fills when counts tie
    # closely: layer "0" often holds fills of every kind, not only columns.
    def tercih(item):
        (katman, tur), n = item
        return (n * (0.5 if katman == "0" else 1.0), tur == "pline")

    (kolon_katmani, _tur), _ = max(katman_sayisi.items(), key=tercih)
    secilen = tuple(e for e in eslesmeler if e.cm_per_birim == en_iyi and e.katman == kolon_katmani)
    if izl is not None:
        izl.kaydet("etiket", "karar", "ONERI", neden="ONERI",
                   kosul="tek standart olcek >= MIN_ESLESME konum ve kimlik; katman: '0' yarim agirlik, pline tercih",
                   olculen={"cm_per_birim": en_iyi, "konum": adet, "kimlik": len(kimlikler)}, esik=MIN_ESLESME,
                   ek={"kolon_katmani": kolon_katmani,
                       "katman_sayilari": [[k, t, n] for (k, t), n in katman_sayisi.most_common()]})
    return EtiketOlcekOnerisi("ONERI", en_iyi, kolon_katmani, adet, secilen)


def kalibrasyon_referanslari(oneri: EtiketOlcekOnerisi) -> list[KalibrasyonReferansi]:
    """Turn an *accepted* suggestion into explicit calibration references.

    Each matched shape's long side becomes one span whose physical length is
    the label value. Labels are whole centimetres, so each reference carries
    +/-0.5 cm uncertainty. The source type stays ``KULLANICI_GIRISI``: the
    user accepted the reading; nothing was physically verified.
    """
    if oneri.durum != "ONERI":
        raise ValueError(_m("Yalnız ONERI durumundaki etiket ölçeği kalibrasyona çevrilebilir"))
    refs = []
    for i, e in enumerate(oneri.eslesmeler):
        w, h = e.kenarlar
        # Only shapes drawn to the label within its rounding (+/-0.5 cm on
        # both sides) become references; then every reference interval
        # contains the suggested scale and they cannot contradict each other.
        if (abs(max(w, h) * e.cm_per_birim - e.uzun_cm) > 0.5
                or abs(min(w, h) * e.cm_per_birim - e.kisa_cm) > 0.5):
            continue
        a, b = e.referans
        refs.append(KalibrasyonReferansi(
            a, b, float(e.uzun_cm), "cm",
            _mf("Kolon etiketi '{0}' ({1}), kullanıcı onaylı etiket ölçeği", e.etiket, oneri.kolon_katmani),
            belirsizlik=0.5, referans_kimligi=f"etiket-{i}",
        ))
    if len(refs) < 2:
        raise ValueError(_m("Etiketle yarım santim içinde örtüşen en az iki kolon gerekli"))
    return refs


def kume_oneri_bolgesi(kume, oneri) -> tuple[float, float, float, float]:
    """The region to offer for a cluster's suggestion.

    A cluster that holds only the plan is offered whole. One that also holds
    other drawings (titles of another kind inside it: panel edges joined an
    elevation or a detail to the plan, measured on a real sheet) is narrowed
    to the shapes that state the scale, widened like a titled plan region
    (pafta.plan_bolge) and kept inside the cluster. A proposal for the user to
    check, as every region is.
    """
    kutu = (kume.xmin, kume.ymin, kume.xmax, kume.ymax)
    # Only where titles of different kinds prove that the cluster holds several
    # drawings: narrowing a single plan could cut members beyond its outer columns.
    if kume.tur != "KARISIK" or not oneri.eslesmeler:
        return kutu
    from pafta.plan_bolge import _PAY
    x0 = min(e.xmin for e in oneri.eslesmeler)
    y0 = min(e.ymin for e in oneri.eslesmeler)
    x1 = max(e.xmax for e in oneri.eslesmeler)
    y1 = max(e.ymax for e in oneri.eslesmeler)
    pay = _PAY * max(x1 - x0, y1 - y0)
    return (max(kume.xmin, x0 - pay), max(kume.ymin, y0 - pay), min(kume.xmax, x1 + pay), min(kume.ymax, y1 + pay))


def kume_olcek_onerileri(doc, kume_sonucu=None) -> list[tuple]:
    """(cluster, suggestion) for every drawing cluster that has label matches.

    Each cluster is judged with the same rule as the whole drawing, on the
    labels and shapes whose position falls in it. A scale found this way is a
    statement about that cluster only; the whole-drawing decision is
    unchanged.
    """
    from pafta.cizim_kume import cizim_kumelerini_bul
    msp = doc.modelspace()
    sonuc = kume_sonucu or cizim_kumelerini_bul(doc)
    if not sonuc.kumeler:
        return []
    from pafta.cizim_baglam import dusey_gorunus_bolgeleri, yalniz_gorunus_ya_da_kesit
    bolgeler = dusey_gorunus_bolgeleri(doc, sonuc, baslik=False)
    etiketler, kapali, cizgi = {}, {}, {}
    for e in _etiketler(msp):
        etiketler.setdefault(sonuc.kume_no(e[0], e[1]), []).append(e)
    for s in _sekiller(msp):
        kapali.setdefault(sonuc.kume_no((s[2] + s[4]) / 2, (s[3] + s[5]) / 2), []).append(s)
    cizgi_hazir = []
    cizgi_hatalari = []

    def cizgiler(no):
        if not cizgi_hazir:
            for s in _cizgi_sekilleri(msp, cizgi_hatalari):
                cizgi.setdefault(sonuc.kume_no((s[2] + s[4]) / 2, (s[3] + s[5]) / 2), []).append(s)
            cizgi_hazir.append(True)
        return cizgi.get(no, [])

    cikti = []
    izl = _iz.etkin()
    for kume in sonuc.kumeler:
        kutu = ((kume.xmin, kume.ymin), (kume.xmax, kume.ymax))
        if kume.no not in etiketler:
            if izl is not None:
                izl.kaydet("kume", "olcek_onerisi", "atlandi", geometri=kutu, neden="ETIKET_YOK",
                           kosul="kumede olcu etiketi var", ek={"kume": kume.no})
            continue
        if izl is not None:
            izl.kaydet("etiket", "baglam", "basladi", geometri=kutu, neden="KUME", ek={"kume": kume.no})
        oneri = _kaynaklardan_oneri(etiketler[kume.no], kapali.get(kume.no, []), lambda no=kume.no: cizgiler(no))
        # Withdrawn, never replaced: an elevation or section states no column scale.
        if oneri.durum == "ONERI" and yalniz_gorunus_ya_da_kesit(kume):
            if izl is not None:
                izl.kaydet("kume", "olcek_onerisi", "geri_cekildi", geometri=kutu, neden="YALNIZ_GORUNUS_YA_DA_KESIT",
                           kosul="kume yalniz gorunus/kesit basligi tasimiyor", olculen=list(kume.basliklar),
                           ek={"kume": kume.no, "cm_per_birim": oneri.cm_per_birim})
            oneri = EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=oneri.eslesme_adedi)
        oneri = _dusey_gorunus_disinda_dogrula(oneri, bolgeler, etiketler[kume.no], kapali.get(kume.no, []),
                                               lambda no=kume.no: cizgiler(no))
        if izl is not None:
            izl.kaydet("kume", "olcek_onerisi", oneri.durum, geometri=kutu, neden=oneri.durum,
                       olculen=oneri.ozet(), ek={"kume": kume.no, "tur": kume.tur,
                                                 "listede": oneri.durum != "YETERSIZ" or bool(oneri.eslesme_adedi)})
        if oneri.durum != "YETERSIZ" or oneri.eslesme_adedi:
            cikti.append((kume, oneri))
    if cizgi_hatalari:
        cikti = [(kume, _denetlenemeyen_oneri(oneri)) for kume, oneri in cikti]
    return cikti
