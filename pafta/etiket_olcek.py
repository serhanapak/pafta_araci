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
    for e in msp.query("LWPOLYLINE"):
        pts = dikdortgen_koselerini_normalize_et(e)
        if pts is None or tuple(e.dxf.get("extrusion", (0, 0, 1))) not in ((0, 0, 1), (0, 0, -1)):
            continue
        kenarlar = dikdortgen_kenar_olculeri(e)
        ocs = e.ocs()
        pts = [tuple(ocs.to_wcs((x, y, e.dxf.elevation)))[:2] for x, y in pts]
        yield _sekil(e.dxf.layer, "pline", pts, kenarlar)
    for h in msp.query("HATCH"):
        try:
            olcu = _hatch_kolon_olculeri(h, Matrix44())
        except Exception:  # noqa: BLE001 - a malformed hatch is just not evidence
            continue
        if olcu is not None:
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


def _cizgi_sekilleri(msp):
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
    except Exception:  # noqa: BLE001 - loop search is optional evidence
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
    for t in msp.query("TEXT MTEXT"):
        try:
            metin = t.plain_text() if t.dxftype() == "MTEXT" else t.dxf.text
            konum = metin_wcs_noktasi(t)
        except Exception:  # noqa: BLE001
            continue
        m = _BOYUT.search(metin or "")
        if not m:
            continue
        if not _eleman_etiketi_gibi(metin, m):
            continue
        a, b = int(m.group(1)), int(m.group(2))
        if _KESIT_CM[0] <= min(a, b) and max(a, b) <= _KESIT_CM[1]:
            yield float(konum.x), float(konum.y), max(a, b), min(a, b), metin.strip()[:40]


def etiket_olcek_onerisi(doc) -> EtiketOlcekOnerisi:
    """Return the best-supported (scale, column layer) or why there is none."""
    msp = doc.modelspace()
    etiketler, kapali = list(_etiketler(msp)), list(_sekiller(msp))
    cizgi = []

    def cizgiler():
        if not cizgi:
            cizgi.append(list(_cizgi_sekilleri(msp)))
        return cizgi[0]

    oneri = _kaynaklardan_oneri(etiketler, kapali, cizgiler)
    if oneri.durum == "ONERI":
        try:
            from pafta.cizim_baglam import dusey_gorunus_bolgeleri
            # Level-ladder boxes only: title evidence covers a whole drawing cluster and
            # withdrew correct suggestions on real sheets (docs section 74).
            oneri = _dusey_gorunus_disinda_dogrula(oneri, dusey_gorunus_bolgeleri(doc, baslik=False),
                                                   etiketler, kapali, cizgiler)
        except Exception:  # noqa: BLE001 - context is extra caution; without it the decision stands
            pass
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

    def orta(s):
        return (s[2] + s[4]) / 2, (s[3] + s[5]) / 2

    disarida = _kaynaklardan_oneri(
        [e for e in etiketler if not icinde(e[0], e[1])],
        [s for s in kapali if not icinde(*orta(s))],
        lambda: [s for s in cizgiler() if not icinde(*orta(s))])
    if disarida.durum == "ONERI" and disarida.cm_per_birim == oneri.cm_per_birim:
        return disarida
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

    kapali_eslesmeler = _eslesmeleri_bul(kapali_sekiller, etiketler)
    kapali = _karar(kapali_eslesmeler)
    if kapali.durum == "CELISKILI":
        return kapali

    destek = _desteklenmeyen_destek(kapali_sekiller, etiketler)
    if kapali.durum == "ONERI":
        if destek >= MIN_ESLESME:
            return EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=destek)
        cizgi_eslesmeler = _eslesmeleri_bul(cizgiler(), etiketler)
        return (_capraz_temsil_celiskisi(kapali, kapali_eslesmeler, cizgi_eslesmeler, cizgi_detayi_ayikla=True)
                or _tekrarlari_tekillestir(kapali))

    # LINE rectangles remain a fallback: when closed shapes already support a
    # scale, independent LINE groups may be enlarged section details. The
    # fallback cannot override a closed-geometry conflict, and repeated
    # unsupported closed evidence blocks a LINE-derived global suggestion.
    cizgi_eslesmeler = _eslesmeleri_bul(cizgiler(), etiketler)
    cizgi = _karar(cizgi_eslesmeler)
    if cizgi.durum == "ONERI":
        if destek >= MIN_ESLESME:
            return EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=destek)
        return (_capraz_temsil_celiskisi(cizgi, cizgi_eslesmeler, kapali_eslesmeler, cizgi_detayi_ayikla=False)
                or _tekrarlari_tekillestir(cizgi))
    return cizgi if cizgi.durum != "YETERSIZ" else kapali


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
    for eslesme in diger_eslesmeler:
        if eslesme.cm_per_birim == olcek:
            continue
        if cizgi_detayi_ayikla and eslesme.cm_per_birim < olcek:
            boyut, kod = _etiket_anahtari(eslesme)
            if any(kod <= diger or diger <= kod for diger in lider_etiketleri.get(boyut, ())):
                continue
        say(eslesme)

    rakip = sorted(
        ((katmanlar[s].most_common(1)[0][0][0], s, len(k))
         for s, k in konumlar.items() if len(k) >= MIN_ESLESME),
        key=lambda r: (-r[2], r[1], r[0]))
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
    for katman, tur, x0, y0, x1, y1, kenarlar, referans in kaynak:
        w, h = kenarlar
        if (min(w, h) > 0 and all(map(math.isfinite, (x0, y0, x1, y1)))
                and not _en_boy_siniri_asildi(kenarlar, (x0, y0, x1, y1))):
            sekiller.append((katman, tur, x0, y0, x1, y1, kenarlar, referans))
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
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        uzun, kisa = max(kenarlar), min(kenarlar)
        gx, gy = math.floor(cx / hucre), math.floor(cy / hucre)
        # A column's own label often sits as close as a beam label ("KZ02
        # (25/60)") next to it; take the nearest label that fits the shape on
        # both sides and snaps to a standard scale, not merely the nearest.
        en_yakin = None
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for etiket in izgara.get((gx + i, gy + j), ()):
                    d = math.dist((cx, cy), etiket[:2])
                    if d > _ARAMA_KATSAYISI * uzun or (en_yakin is not None and d >= en_yakin[0]):
                        continue
                    _, _, uzun_cm, kisa_cm, metin = etiket
                    r1, r2 = uzun_cm / uzun, kisa_cm / kisa
                    if abs(r1 - r2) / max(r1, r2) > _ORAN_TOLERANSI:
                        continue
                    olcek = _standart_olcege_oturt((r1 + r2) / 2)
                    if olcek is not None:
                        en_yakin = (d, metin, uzun_cm, kisa_cm, olcek)
        if en_yakin is not None:
            _, metin, uzun_cm, kisa_cm, olcek = en_yakin
            eslesmeler.append(EtiketEslesmesi(katman, tur, x0, y0, x1, y1, metin, uzun_cm, kisa_cm, olcek, kenarlar, referans))
    return eslesmeler


def _karar(eslesmeler) -> EtiketOlcekOnerisi:
    """ONERI, CELISKILI or YETERSIZ from the label matches of one representation."""
    # A pline and a hatch drawn on the same column are one observation.
    konum_olcek = {}
    for e in eslesmeler:
        konum_olcek.setdefault(_konum(e), set()).add(e.cm_per_birim)
    olcek_sayisi = Counter(s for olcekler in konum_olcek.values() for s in olcekler)
    if not olcek_sayisi or olcek_sayisi.most_common(1)[0][1] < MIN_ESLESME:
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
        return EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=len(kimlikler))

    # Prefer a named layer over "0" and outlines over fills when counts tie
    # closely: layer "0" often holds fills of every kind, not only columns.
    def tercih(item):
        (katman, tur), n = item
        return (n * (0.5 if katman == "0" else 1.0), tur == "pline")

    (kolon_katmani, _tur), _ = max(katman_sayisi.items(), key=tercih)
    secilen = tuple(e for e in eslesmeler if e.cm_per_birim == en_iyi and e.katman == kolon_katmani)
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

    def cizgiler(no):
        if not cizgi_hazir:
            for s in _cizgi_sekilleri(msp):
                cizgi.setdefault(sonuc.kume_no((s[2] + s[4]) / 2, (s[3] + s[5]) / 2), []).append(s)
            cizgi_hazir.append(True)
        return cizgi.get(no, [])

    cikti = []
    for kume in sonuc.kumeler:
        if kume.no not in etiketler:
            continue
        oneri = _kaynaklardan_oneri(etiketler[kume.no], kapali.get(kume.no, []), lambda no=kume.no: cizgiler(no))
        # Withdrawn, never replaced: an elevation or section states no column scale.
        if oneri.durum == "ONERI" and yalniz_gorunus_ya_da_kesit(kume):
            oneri = EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=oneri.eslesme_adedi)
        oneri = _dusey_gorunus_disinda_dogrula(oneri, bolgeler, etiketler[kume.no], kapali.get(kume.no, []),
                                               lambda no=kume.no: cizgiler(no))
        if oneri.durum != "YETERSIZ" or oneri.eslesme_adedi:
            cikti.append((kume, oneri))
    return cikti
