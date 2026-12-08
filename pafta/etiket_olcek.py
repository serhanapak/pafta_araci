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
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
import math
import re

from ezdxf import bbox

from pafta.kalibrasyon import KalibrasyonReferansi
from pafta.katman import _siniflandir, kesit_detay_katmani_mi
from pafta.kolon import _dikdortgen_line_donguleri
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


def _sekiller(msp):
    for e in msp.query("LWPOLYLINE"):
        pts = [(float(p[0]), float(p[1])) for p in e.get_points("xy")]
        if len(pts) < 4:
            continue
        if not e.closed and math.dist(pts[0], pts[-1]) > 1e-9 * max(1.0, abs(pts[0][0])):
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        yield e.dxf.layer, "pline", min(xs), min(ys), max(xs), max(ys)
    for h in msp.query("HATCH"):
        if len(h.paths) != 1:
            continue
        try:
            b = bbox.extents([h])
        except Exception:  # noqa: BLE001 - a malformed hatch is just not evidence
            continue
        if b.has_data:
            yield h.dxf.layer, "hatch", b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y


def _cizgi_sekilleri(msp):
    """Four separate LINEs closing a rectangle (docs §37).

    Sta4CAD pen-layer sheets (PENC3/PENC4) draw every column this way and have
    no polyline at all. Used only when polylines and hatches give no
    suggestion: on sheets with both, the LINE rectangles are mostly enlarged
    1/20-1/25 details and would turn a clear plan scale into a conflict.
    """
    katmanlar = {e.dxf.layer for e in msp.query("LINE")}
    try:
        donguler = _dikdortgen_line_donguleri(msp, katmanlar)
    except Exception:  # noqa: BLE001 - loop search is optional evidence
        donguler = ()
    for pts, _kenarlar, _alan, _handles, ents in donguler:
        xs = [float(p[0]) for p in pts]
        ys = [float(p[1]) for p in pts]
        yield ents[0].dxf.layer, "line", min(xs), min(ys), max(xs), max(ys)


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
            konum = t.dxf.insert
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
    oneri = _oneri(msp, _sekiller(msp))
    if oneri.durum == "ONERI":
        return oneri
    cizgi = _oneri(msp, _cizgi_sekilleri(msp))
    return cizgi if cizgi.durum == "ONERI" else oneri


def _oneri(msp, kaynak) -> EtiketOlcekOnerisi:
    sekiller = []
    for katman, tur, x0, y0, x1, y1 in kaynak:
        w, h = x1 - x0, y1 - y0
        if min(w, h) > 0 and all(map(math.isfinite, (x0, y0, x1, y1))) and max(w, h) / min(w, h) <= _EN_BOY_SINIRI:
            sekiller.append((katman, tur, x0, y0, x1, y1))
    etiketler = list(_etiketler(msp))
    if not sekiller or not etiketler:
        return EtiketOlcekOnerisi("YETERSIZ")

    uzunlar = sorted(max(s[4] - s[2], s[5] - s[3]) for s in sekiller)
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
    for katman, tur, x0, y0, x1, y1 in sekiller:
        if gorunus.setdefault(katman, kesit_detay_katmani_mi(katman) and "KOLON" not in _siniflandir(katman)):
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        uzun, kisa = max(x1 - x0, y1 - y0), min(x1 - x0, y1 - y0)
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
            eslesmeler.append(EtiketEslesmesi(katman, tur, x0, y0, x1, y1, metin, uzun_cm, kisa_cm, olcek))

    # A pline and a hatch drawn on the same column are one observation.
    konum_olcek = {}
    for e in eslesmeler:
        anahtar = (round((e.xmin + e.xmax) / 2, 9), round((e.ymin + e.ymax) / 2, 9))
        konum_olcek.setdefault(anahtar, set()).add(e.cm_per_birim)
    olcek_sayisi = Counter(s for olcekler in konum_olcek.values() for s in olcekler)
    if not olcek_sayisi or olcek_sayisi.most_common(1)[0][1] < MIN_ESLESME:
        return EtiketOlcekOnerisi("YETERSIZ", eslesme_adedi=max(olcek_sayisi.values(), default=0))
    (en_iyi, adet), *digerleri = olcek_sayisi.most_common()
    katman_sayisi = Counter((e.katman, e.tur) for e in eslesmeler if e.cm_per_birim == en_iyi)
    rakip = tuple(
        (k, s, n) for s, n in digerleri if n >= max(MIN_ESLESME, adet / 2)
        for (k, _t), _n in Counter((e.katman, e.tur) for e in eslesmeler if e.cm_per_birim == s).most_common(1)
    )
    if rakip:
        return EtiketOlcekOnerisi("CELISKILI", eslesme_adedi=adet, rakip=rakip)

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
        w, h = e.xmax - e.xmin, e.ymax - e.ymin
        # Only shapes drawn to the label within its rounding (+/-0.5 cm on
        # both sides) become references; then every reference interval
        # contains the suggested scale and they cannot contradict each other.
        if (abs(max(w, h) * e.cm_per_birim - e.uzun_cm) > 0.5
                or abs(min(w, h) * e.cm_per_birim - e.kisa_cm) > 0.5):
            continue
        cy, cx = (e.ymin + e.ymax) / 2, (e.xmin + e.xmax) / 2
        a, b = (((e.xmin, cy), (e.xmax, cy)) if w >= h else ((cx, e.ymin), (cx, e.ymax)))
        refs.append(KalibrasyonReferansi(
            a, b, float(e.uzun_cm), "cm",
            _mf("Kolon etiketi '{0}' ({1}), kullanıcı onaylı etiket ölçeği", e.etiket, oneri.kolon_katmani),
            belirsizlik=0.5, referans_kimligi=f"etiket-{i}",
        ))
    if len(refs) < 2:
        raise ValueError(_m("Etiketle yarım santim içinde örtüşen en az iki kolon gerekli"))
    return refs
