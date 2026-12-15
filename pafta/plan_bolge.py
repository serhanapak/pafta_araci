"""Find the separate drawings laid out side by side in one file.

Real project files often hold a whole project in modelspace: every floor
plan (sometimes twice), drainage and plant-room plans, column schedules,
sections and details, each with its title underneath. Analysing that as one
floor plan is meaningless and expensive. This module proposes one region per
titled drawing so the user can pick a plan with a click.

Method, anchored on what the drawing itself says:

* titles are texts naming a drawing type ("... KALIP PLANI", "... KESITI",
  "... DETAYI"), larger than the median text;
* every column shape (closed polyline or hatch on a column layer) goes to the
  title below it that is horizontally nearest - two copies of a floor drawn
  side by side are split by their two titles even when dimensions or notes
  touch between them;
* a region is the box of its columns, widened for beams/axes but never past
  half the gap to a neighbouring region.

These are suggestions shown to the user, never an automatic scope decision.
Without titles nothing is proposed and the user selects a region by hand.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
import math
import re
import statistics
import unicodedata

from ezdxf import bbox as ezbbox

_TUR_KELIMELERI = (
    # Checked first: "A-A TEMEL KESITI" is a section, not a foundation plan.
    ("DIGER", ("DRENAJ", "MAKINE", "TESISAT", "DONATI", "TABLO", "DETAY", "DETAIL", "KESIT",
               "SECTION", "GORUNUS", "SCHEDULE", "MIMARI", "CATI", "MERDIVEN", "APLIKASYON",
               "YIRTIK", "SEHIM", "VAZIYET", "YERLESIM", "ANTET", "METRAJ",
               # es / it / de / fr. Tables only by their column-schedule name:
               # "CUADRO DE CARACTERISTICAS" is a material table on plan sheets.
               "CUADRO DE PILARES", "DESPIECE", "DETALLE", "SECCION", "ALZADO",
               "TABELLA PILASTRI", "DETTAGLI", "SEZIONE", "ARMATURA",
               "STUTZENTABELLE", "SCHNITT", "BEWEHRUNG",
               "TABLEAU DES POTEAUX", "COUPE", "FERRAILLAGE")),
    ("KALIP", ("KALIP", "FORMWORK", "STRUCTURAL PLAN", "KAT PLANI", "TEMEL PLANI",
               "FOUNDATION PLAN", "RADYE",
               "FORJADO", "ENCOFRADO", "CIMENTACION",
               "CARPENTERIA", "FONDAZION",
               "SCHALPLAN", "FUNDAMENTPLAN",
               "COFFRAGE", "FONDATION")),
)
# A title naming a plan: TR PLAN/PLANI, es PLANTA, it PIANTA, de ...PLAN / GRUNDRISS.
_PLAN_KELIMESI = re.compile(r"\bPLANI?\b|\bPLANTA\b|\bPIANTA\b|PLAN\b|\bGRUNDRISS")
# Widening of a region around its columns, as a share of its size.
_PAY = 0.12


@dataclass(frozen=True)
class PlanBolgesi:
    xmin: float
    ymin: float
    xmax: float
    ymax: float
    kolon_adedi: int
    baslik: str | None
    tur: str  # "PLAN" (structural floor plan) or "DIGER" (other drawing)
    tur_kaniti: str = ""  # "BASLIK" (title words) or "KOLON" (column count only)
    # A section/detail/table title lies outside this plan: the file holds
    # other drawings beside it, so "whole drawing = one plan" does not apply.
    baska_cizim_basligi: bool = False

    @property
    def bolge(self) -> tuple[float, float, float, float]:
        return (self.xmin, self.ymin, self.xmax, self.ymax)


def _sade(metin: str) -> str:
    ust = metin.translate(str.maketrans("İIıÇçĞğÖöŞşÜü", "IIICCGGOOSSUU")).upper()
    # Other accents (es SECCIÓN, fr DÉTAIL, de ß stays): drop combining marks.
    return "".join(c for c in unicodedata.normalize("NFKD", ust) if not unicodedata.combining(c))


def baslik_turu(baslik: str | None) -> str | None:
    if not baslik:
        return None
    ust = _sade(baslik)
    for tur, kelimeler in _TUR_KELIMELERI:
        if any(k in ust for k in kelimeler):
            # "KALIP DIKMELERININ SOKULMESI" is a note, not a formwork plan.
            if tur == "KALIP" and not _PLAN_KELIMESI.search(ust):
                return None
            return tur
    return None


def _metin(e) -> str:
    try:
        return e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
    except Exception:  # noqa: BLE001
        return ""


def _yukseklik(e) -> float:
    try:
        if e.dxftype() == "MTEXT":
            return float(e.dxf.get("char_height", 0) or 0)
        return float(e.dxf.get("height", 0) or 0)
    except Exception:  # noqa: BLE001
        return 0.0


_NOT_BASI = re.compile(r"^\s*(\*|NOT\b|NOT:|NOTA\b|NOTE\b|NOTES\b|NOTAS\b|HINWEIS)")


def _basliklar(msp):
    yazilar = []
    for e in msp.query("TEXT MTEXT"):
        metin = (_metin(e) or "").strip()
        h = _yukseklik(e)
        if metin and h > 0 and math.isfinite(h):
            p = e.dxf.insert
            yazilar.append((float(p.x), float(p.y), h, metin))
    if not yazilar:
        return []
    medyan = statistics.median(y[2] for y in yazilar)
    sonuc = []
    for x, y, h, metin in yazilar:
        if h < 1.2 * medyan or len(metin) > 90:
            continue
        # Notes are not titles ("* El forjado lleva los negativos indicados en
        # el plano de planta" on E06, "NOT: ..."), even when they name a plan.
        if _NOT_BASI.match(_sade(metin)):
            continue
        tur = baslik_turu(metin)
        if tur is None and not _PLAN_KELIMESI.search(_sade(metin)):
            continue
        # The insertion point is the text's left end; judge by its middle.
        sonuc.append((x + 0.3 * h * len(metin), y, h, metin, tur))
    return sonuc


def _kolonlar(msp, kolon_katmanlari):
    kat = {k.upper() for k in kolon_katmanlari}
    cache = ezbbox.Cache()
    for e in msp.query("LWPOLYLINE HATCH"):
        if e.dxf.layer.upper() not in kat:
            continue
        try:
            if e.dxftype() == "LWPOLYLINE":
                pts = e.get_points("xy")
                if len(pts) < 3:
                    continue
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                yield min(xs), min(ys), max(xs), max(ys)
            else:
                b = ezbbox.extents([e], cache=cache)
                if b.has_data:
                    yield b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y
        except Exception:  # noqa: BLE001
            continue
    # Four separate LINEs: Sta4CAD pen-layer sheets draw every column this
    # way and have no polyline (docs §37).
    try:
        from pafta.kolon import _dikdortgen_line_donguleri
        katmanlar = {e.dxf.layer for e in msp.query("LINE") if e.dxf.layer.upper() in kat}
        for pts, *_r in _dikdortgen_line_donguleri(msp, katmanlar) if katmanlar else ():
            xs = [float(p[0]) for p in pts]
            ys = [float(p[1]) for p in pts]
            yield min(xs), min(ys), max(xs), max(ys)
    except Exception:  # noqa: BLE001 - optional evidence
        return


def _ata(kolonlar, basliklar, adaylar) -> dict[int, list]:
    """Each column goes to the horizontally nearest candidate title below it."""
    atama: dict[int, list] = {}
    for k in kolonlar:
        cx, cy = (k[0] + k[2]) / 2, (k[1] + k[3]) / 2
        en_iyi = None
        for i in adaylar:
            tx, ty = basliklar[i][0], basliklar[i][1]
            if ty >= cy:
                continue
            # Horizontal nearness decides; vertical distance only separates
            # rows of drawings stacked above each other.
            skor = abs(cx - tx) + 0.25 * (cy - ty)
            if en_iyi is None or skor < en_iyi[0]:
                en_iyi = (skor, i)
        if en_iyi is not None:
            atama.setdefault(en_iyi[1], []).append(k)
    return atama


def _ana_kume(ks, baslik_x):
    """Columns of the plan itself, without a neighbouring drawing's columns.

    Column x positions of one plan step by its axis spacing; a jump well
    beyond the typical step is the gap to another drawing. Keep the run of
    positions nearest the title.
    """
    boyut = statistics.median(max(k[2] - k[0], k[3] - k[1]) for k in ks)
    xs = sorted((k[0] + k[2]) / 2 for k in ks)
    konumlar = [xs[0]]
    for x in xs[1:]:
        if x - konumlar[-1] > boyut:  # same axis line within a column size
            konumlar.append(x)
    adimlar = [b - a for a, b in zip(konumlar, konumlar[1:])]
    if len(adimlar) < 3:
        return ks
    esik = 2.5 * statistics.median(adimlar)
    parcalar, bas = [], konumlar[0]
    for a, b in zip(konumlar, konumlar[1:]):
        if b - a > esik:
            parcalar.append((bas, a))
            bas = b
    parcalar.append((bas, konumlar[-1]))
    x0, x1 = min(parcalar, key=lambda p: 0 if p[0] <= baslik_x <= p[1] else min(abs(baslik_x - p[0]), abs(baslik_x - p[1])))
    pay = boyut
    return [k for k in ks if x0 - pay <= (k[0] + k[2]) / 2 <= x1 + pay]


# A plan region needs at least this many columns (the module's plan threshold).
_KUME_EN_AZ_KOLON = 4


def _cizim_kumesine_kirp(ks, baslik, kume_sonucu):
    """Keep the columns of the drawing the title belongs to.

    A title is assigned the columns nearest to it from any drawing above it,
    so an untitled drawing beside a plan (P073: seven architectural plans
    beside one formwork plan) or the row of drawings above it (P073 p2/p3)
    joined the plan's region (2026-12-14 audit, K-BOLGE-01/03). Drawings are
    told apart by the empty band between their ink (``pafta.cizim_kume``),
    not by column spacing. The plan sits directly above its title: the
    drawing of the column nearest the title is the title's drawing. Columns
    that all lie in one drawing are left as they are.
    """
    if kume_sonucu is None or not kume_sonucu.kumeler:
        return ks
    tx, ty = baslik[0], baslik[1]
    merkez = [((k[0] + k[2]) / 2, (k[1] + k[3]) / 2) for k in ks]
    numara = [kume_sonucu.kume_no(x, y) for x, y in merkez]
    if len(set(numara) - {None}) < 2:
        return ks
    en_yakin = min((math.hypot(x - tx, y - ty), n) for (x, y), n in zip(merkez, numara) if n is not None)[1]
    kume = next((c for c in kume_sonucu.kumeler if c.no == en_yakin), None)
    if kume is None:
        return ks
    kalan = [k for k, (x, y), n in zip(ks, merkez, numara)
             if n == en_yakin or (n is None and kume.icinde(x, y))]
    # Sparse ink (columns without beams between them) breaks one plan into
    # many clusters: a drawing of fewer columns than a plan is not evidence.
    return kalan if len(kalan) >= _KUME_EN_AZ_KOLON else ks


def _cizim_kumeleri(doc):
    try:
        from pafta.cizim_kume import cizim_kumelerini_bul
        return cizim_kumelerini_bul(doc)
    except Exception:  # noqa: BLE001 - optional evidence: without it the regions stay as before
        return None


def _kutu(ks):
    return (min(k[0] for k in ks), min(k[1] for k in ks), max(k[2] for k in ks), max(k[3] for k in ks))


def _etiket_kolon_katmani(doc) -> tuple:
    try:
        from pafta.etiket_olcek import etiket_olcek_onerisi
        oneri = etiket_olcek_onerisi(doc)
    except Exception:  # noqa: BLE001 - a hint must never block region finding
        return ()
    return (oneri.kolon_katmani,) if oneri.durum == "ONERI" and oneri.kolon_katmani else ()


def _sira_sayisi(degerler, ayrim):
    sira, son = 0, None
    for v in sorted(degerler):
        if son is None or v - son > ayrim:
            sira += 1
        son = v
    return sira


def _izgara(ks, boyut):
    """Columns standing in at least two rows and two columns: a floor plan's grid."""
    return (len(ks) >= _KUME_EN_AZ_KOLON
            and _sira_sayisi([(k[1] + k[3]) / 2 for k in ks], boyut) >= 2
            and _sira_sayisi([(k[0] + k[2]) / 2 for k in ks], boyut) >= 2)


def _kolon_gruplari(ks):
    """Columns of one drawing, linked when nearer than 2.5 typical bays.

    The typical bay is the median distance from a column to its nearest
    neighbour; drawings laid out side by side are further apart than that.
    """
    n = len(ks)
    if n < 2:
        return [list(ks)]
    m = [((k[0] + k[2]) / 2, (k[1] + k[3]) / 2) for k in ks]
    yakin = []
    for i, (x, y) in enumerate(m):
        yakin.append(min(math.hypot(x - a, y - b) for j, (a, b) in enumerate(m) if j != i))
    adim = 2.5 * statistics.median(yakin)
    if not (adim > 0 and math.isfinite(adim)):
        return [list(ks)]
    hucre: dict = {}
    for i, (x, y) in enumerate(m):
        hucre.setdefault((math.floor(x / adim), math.floor(y / adim)), []).append(i)
    ata = list(range(n))

    def bul(i):
        while ata[i] != i:
            ata[i] = ata[ata[i]]
            i = ata[i]
        return i
    for i, (x, y) in enumerate(m):
        gx, gy = math.floor(x / adim), math.floor(y / adim)
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                for j in hucre.get((gx + ox, gy + oy), ()):
                    if j > i and math.hypot(m[j][0] - x, m[j][1] - y) <= adim:
                        ata[bul(i)] = bul(j)
    gruplar: dict = {}
    for i in range(n):
        gruplar.setdefault(bul(i), []).append(ks[i])
    return list(gruplar.values())


def _grup_basligi(ks, basliklar, adaylar):
    """The title standing under a column group, within its width; None if none."""
    x0, y0, x1, y1 = _kutu(ks)
    w, h = x1 - x0, y1 - y0
    en_iyi = None
    for i in adaylar:
        tx, ty, th = basliklar[i][0], basliklar[i][1], basliklar[i][2]
        if ty >= y0 or not (x0 - 0.25 * w <= tx <= x1 + 0.25 * w):
            continue
        bosluk = y0 - ty
        if bosluk <= 0.6 * h + 10.0 * th and (en_iyi is None or bosluk < en_iyi[0]):
            en_iyi = (bosluk, i)
    return None if en_iyi is None else en_iyi[1]


def plan_bolgelerini_bul(doc, kolon_katmanlari=()) -> list[PlanBolgesi]:
    """One region per titled drawing that has columns above its title."""
    msp = doc.modelspace()
    basliklar = _basliklar(msp)
    kolonlar = [k for k in _kolonlar(msp, kolon_katmanlari) if all(map(math.isfinite, k))]
    if basliklar and not kolonlar:
        # No shape on a column-named layer (pen-layer sheets): the layer the
        # sheet's own column labels point to. Never replaces a named layer
        # that has shapes (docs §37).
        etiket_katmani = _etiket_kolon_katmani(doc)
        if etiket_katmani:
            kolonlar = [k for k in _kolonlar(msp, etiket_katmani) if all(map(math.isfinite, k))]
    if not basliklar or not kolonlar:
        return []
    # First pass: formwork-plan titles only. A column inside one of those
    # rough plan boxes belongs to that plan; texts inside them ("A-A kesiti"
    # section marks) are labels, and a detail title next to a plan may only
    # claim columns outside every plan.
    kaba = {i: ks for i, ks in _ata(kolonlar, basliklar,
                                    [i for i, b in enumerate(basliklar) if b[4] == "KALIP"]).items()
            if len(ks) >= 4}
    kaba_kutu = {i: _kutu(_ana_kume(ks, basliklar[i][0])) for i, ks in kaba.items()}
    gecerli = [i for i, (tx, ty, _h, _m, tur) in enumerate(basliklar)
               if i in kaba or not any(a < tx < c and b < ty < d for a, b, c, d in kaba_kutu.values())]
    atama: dict[int, list] = {}
    disarida = []
    for k in kolonlar:
        cx, cy = (k[0] + k[2]) / 2, (k[1] + k[3]) / 2
        sahip = next((i for i, (a, b, c, d) in kaba_kutu.items() if a <= cx <= c and b <= cy <= d), None)
        if sahip is None:
            disarida.append(k)
        else:
            atama.setdefault(sahip, []).append(k)
    # Columns outside every formwork-titled plan: a grid of them is one drawing
    # and goes to the title under it as a whole; a grid with no title under it
    # is an untitled plan. Single columns and rows (details, sections) keep the
    # nearest-title rule.
    boyut = statistics.median(max(k[2] - k[0], k[3] - k[1]) for k in kolonlar)
    basliksiz: list[list] = []
    tekil = []
    for grup in _kolon_gruplari(disarida) if disarida else ():
        if boyut > 0 and _izgara(grup, boyut):
            i = _grup_basligi(grup, basliklar, gecerli)
            if i is None:
                basliksiz.append(grup)
            else:
                atama.setdefault(i, []).extend(grup)
        else:
            tekil.extend(grup)
    for i, ks in _ata(tekil, basliklar, gecerli).items():
        atama.setdefault(i, []).extend(ks)
    kume_sonucu = _cizim_kumeleri(doc) if any(len(ks) >= 4 for ks in atama.values()) else None
    kutular = []
    for i, ks in atama.items():
        ks = _cizim_kumesine_kirp(ks, basliklar[i], kume_sonucu)
        if len(ks) < 2:
            continue
        kutular.append([min(k[0] for k in ks), min(k[1] for k in ks),
                        max(k[2] for k in ks), max(k[3] for k in ks), len(ks), i])
    for ks in basliksiz:
        kutular.append([*_kutu(ks), len(ks), None])
    sonuc = []
    for no, (x0, y0, x1, y1, adet, i) in enumerate(kutular):
        pay = _PAY * max(x1 - x0, y1 - y0)
        sol = sag = alt = ust = pay
        for m, (a, b, c, d, _n, _i) in enumerate(kutular):
            if m == no:
                continue
            if b < y1 and d > y0:  # side by side: stop at half the gap
                if c <= x0:
                    sol = min(sol, (x0 - c) / 2)
                elif a >= x1:
                    sag = min(sag, (a - x1) / 2)
            if a < x1 and c > x0:  # stacked
                if d <= y0:
                    alt = min(alt, (y0 - d) / 2)
                elif b >= y1:
                    ust = min(ust, (b - y1) / 2)
        if i is None:
            sonuc.append(PlanBolgesi(x0 - sol, y0 - alt, x1 + sag, y1 + ust, adet, None, "PLAN", "KOLON"))
            continue
        _tx, ty, h, metin, tur_b = basliklar[i]
        if tur_b == "DIGER" and boyut > 0 and _izgara(atama[i], boyut) and _kolon_gruplari(atama[i]) == [atama[i]] and len(atama[i]) >= 3 * _KUME_EN_AZ_KOLON:
            tur, kanit = "PLAN", "KOLON"
        elif tur_b == "DIGER":
            tur, kanit = "DIGER", "BASLIK"
        elif tur_b == "KALIP" and adet >= 4:
            tur, kanit = "PLAN", "BASLIK"
        else:
            tur, kanit = ("PLAN" if adet >= 4 else "DIGER"), "KOLON"
        sonuc.append(PlanBolgesi(x0 - sol, min(y0 - alt, ty - h), x1 + sag, y1 + ust,
                                 adet, metin, tur, kanit))
    diger = [(b[0], b[1]) for b in basliklar if b[4] == "DIGER"]
    sonuc = [dataclasses.replace(p, baska_cizim_basligi=any(
                 not (p.xmin <= x <= p.xmax and p.ymin <= y <= p.ymax) for x, y in diger))
             if p.tur == "PLAN" else p for p in sonuc]
    sonuc.sort(key=lambda p: (p.tur != "PLAN", p.xmin))
    return sonuc


# Words written inside an architectural floor plan (after ``_sade``): room
# names and, for Turkish, finishes and fittings. A formwork plan names
# members, not rooms; three different words in one region are counted as
# architectural evidence, never one word. Stairs and lifts are left out: a
# formwork plan names them too.
_MAHAL_KELIMELERI = frozenset({
    # tr: rooms, then finishes and fittings an architect writes on a plan
    # (ground floors with shops and roof plans name few rooms)
    "SALON", "MUTFAK", "BANYO", "WC", "ODA", "ODASI", "HOL", "ANTRE", "BALKON", "KILER", "DUS", "LAVABO",
    "LVB", "DUKKAN", "DEPO", "OTOPARK", "SIGINAK",
    "KORKULUK", "PARAPET", "SERAMIK", "PARKE", "LAMINANT", "BADANA", "KIREMIT", "MERTEK", "SACAK",
    # en
    "KITCHEN", "BATHROOM", "BEDROOM", "LIVING", "TOILET", "BALCONY", "CORRIDOR", "LOBBY",
    "SHOP", "STORAGE", "PARKING", "RAILING", "CERAMIC", "PARQUET",
    # de
    "KUCHE", "BAD", "SCHLAFZIMMER", "WOHNZIMMER", "FLUR", "DIELE", "ZIMMER",
    # fr
    "CUISINE", "CHAMBRE", "SEJOUR", "BALCON", "DEGAGEMENT",
    # it
    "CUCINA", "BAGNO", "CAMERA", "SOGGIORNO", "BALCONE", "DISIMPEGNO", "RIPOSTIGLIO",
    # es
    "COCINA", "BANO", "DORMITORIO", "ASEO", "PASILLO",
    # sv
    "KOK", "BADRUM", "SOVRUM", "VARDAGSRUM", "BALKONG",
})
# Title words that only a structural drawing carries ("KAT PLANI" is also an
# architectural title and is not listed).
_YAPISAL_BASLIK = ("KALIP", "FORMWORK", "STRUCTURAL", "TEMEL", "RADYE", "FOUNDATION",
                   "FORJADO", "ENCOFRADO", "CIMENTACION", "CARPENTERIA", "FONDAZION",
                   "SCHALPLAN", "FUNDAMENT", "COFFRAGE", "FONDATION")
_KELIME = re.compile(r"[A-Z]{2,}")
MIMARI_EN_AZ_MAHAL = 3


def mimari_plan_metin_kaniti(msp, bolge=None) -> dict:
    """Room names and structural title words among the texts of a region.

    Text evidence only; the caller combines it with the label/geometry
    relations of the analysis before saying anything about the drawing kind.
    The region is widened downwards by 15 % of its height: a plan's title
    stands under it.
    """
    mahaller: dict[str, int] = {}
    yapisal: list[str] = []
    if bolge is not None:
        xmin, ymin, xmax, ymax = bolge
        ymin -= 0.15 * (ymax - ymin)
    for e in msp.query("TEXT MTEXT"):
        metin = _metin(e)
        if not metin:
            continue
        if bolge is not None:
            try:
                nokta = e.dxf.insert
                x, y = float(nokta.x), float(nokta.y)
            except Exception:  # noqa: BLE001
                continue
            if not (xmin <= x <= xmax and ymin <= y <= ymax):
                continue
        ust = _sade(metin)
        if any(k in ust for k in _YAPISAL_BASLIK) and _PLAN_KELIMESI.search(ust):
            yapisal.append(" ".join(metin.split())[:60])
        for kelime in _KELIME.findall(ust):
            if kelime in _MAHAL_KELIMELERI:
                mahaller[kelime] = mahaller.get(kelime, 0) + 1
    return {"mahal_adlari": dict(sorted(mahaller.items())), "yapisal_baslik": yapisal[:3]}


def pafta_turu_ipucu(doc) -> dict | None:
    """Say when a sheet's own titles show it is not a formwork plan.

    Used only to explain a stop (unit gate) to the user: a rebar detail or a
    quantity table has no columns to measure, and "unit unknown" alone hides
    that. Returns None unless the sheet has drawing titles and none of them
    names a formwork/floor plan.
    """
    try:
        basliklar = _basliklar(doc.modelspace())
    except Exception:  # noqa: BLE001
        return None
    if not basliklar or any(tur == "KALIP" for *_r, tur in basliklar):
        return None
    diger = [metin for _x, _y, h, metin, tur in sorted(basliklar, key=lambda b: -b[2]) if tur == "DIGER"]
    if not diger:
        return None
    return {"durum": "KAT_PLANI_DEGIL_GIBI", "ornek_basliklar": list(dict.fromkeys(diger))[:3]}
