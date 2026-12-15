"""Column and beam layers read from geometry when no layer name, choice or label gives them.

Pen-layer drawings (PENC2, PENC3, ...) carry no role in their layer names.
Until now the roles came from the labels (the layer of the outlines that
match "S12 (30/60)", the layer of the line pair a "K105 (25/60)" sits in), so
a sheet without readable labels gave no element at all (2026-12-14 label-free
check: P001 and P008, 0 columns and 0 beams once the labels were removed).

Geometry says the same without a label:

* the column layer is the layer most of the measured column outlines are on:
  each candidate layer is read by the column stage itself, and an outline
  votes when both its sides are section sizes (20 cm to 320 cm, i.e. twice the
  smallest to four times the largest beam width of the active scale) AND an
  open line of another layer ends on it (a beam face, a wall face). Size alone
  is not enough: window, stair and furniture rectangles have section sizes too
  (2026-12-14, P001 label-free: 37 such outlines on PENC3, 7 of them touched;
  22 column outlines on PENC4, all 22 touched). Axis layers never vote and
  never support: axis lines run through columns;
* the beam layer is the layer most of the lines ending at those columns are
  on: a straight open segment votes when one of its ends lies within the end
  tolerance of a column box and it is longer than the largest beam width.

The same vote thresholds as the label rules: at least ``MIN_OY`` votes and at
least ``MIN_PAY`` of all votes. Otherwise nothing is suggested.
"""
from __future__ import annotations

import math

from pafta.geometri import sekil_kutusu, sekle_isaretli_uzaklik, tasiyici_sekli
from pafta.perde_etiket import MIN_OY, MIN_PAY
from pafta.perde_serit import _acik_cizgiler
from pafta.hata import KRITIK_HATALAR as _KRITIK_HATALAR, yutulan_hata as _yutulan_hata


def _aday_katmanlar(msp, haric):
    say: dict = {}
    haric_adlar = {str(k).casefold() for k in haric}
    for e in msp.query("LINE LWPOLYLINE POLYLINE"):
        try:
            lay = str(e.dxf.layer)
        except _KRITIK_HATALAR:
            raise
        except Exception:  # noqa: BLE001
            continue
        if lay.casefold() in haric_adlar:
            continue
        say[lay] = say.get(lay, 0) + (1 if e.dxftype() == "LINE" else 4)
    return sorted(lay for lay, n in say.items() if n >= 4 * MIN_OY)


def _uc_izgarasi(msp, katmanlar, hucre):
    """Grid cell -> [(layer, x, y, ux, uy, L)] of the open segment ends on ``katmanlar``.

    ``(ux, uy)`` points from the end into its segment.
    """
    izgara: dict = {}
    for _k, lay, x0, y0, dx, dy, L in _acik_cizgiler(msp, katmanlar):
        for x, y, ux, uy in ((x0, y0, dx, dy), (x0 + dx * L, y0 + dy * L, -dx, -dy)):
            izgara.setdefault((math.floor(x / hucre), math.floor(y / hucre)), []).append(
                (str(lay).casefold(), x, y, ux, uy, L))
    return izgara


def _dayanan_var(sekil, katman, izgara, hucre, tol):
    """A line of another layer ends ON the outline (within ``tol`` of its boundary) coming from outside.

    2026-12-14 Astra audit A6: an end anywhere inside the widened box used to
    count, so lines ending inside window rectangles voted for a column layer.
    The end must lie within ``tol`` of the outline's boundary, and the
    segment, a little behind that end, must not be inside the outline. The
    outline is the real polygon (A8: the box of a turned column is larger).
    """
    lay = str(katman).casefold()
    x0, y0, x1, y1 = sekil_kutusu(sekil)
    for gx in range(math.floor((x0 - tol) / hucre), math.floor((x1 + tol) / hucre) + 1):
        for gy in range(math.floor((y0 - tol) / hucre), math.floor((y1 + tol) / hucre) + 1):
            for l, x, y, ux, uy, L in izgara.get((gx, gy), ()):
                if l == lay or not (x0 - tol <= x <= x1 + tol and y0 - tol <= y <= y1 + tol):
                    continue
                if abs(sekle_isaretli_uzaklik((x, y), sekil)) > tol:
                    continue        # not at the boundary (deep inside or away)
                d = min(L / 2, 3 * tol) if tol > 0 else L / 2
                if sekle_isaretli_uzaklik((x + ux * d, y + uy * d), sekil) < 0:
                    continue        # the line runs inside the outline
                return True
    return False


def kolon_katmani_geometriden(doc, msp, ayar, haric=(), iptal_kontrol=None, aks_katmanlari=()):
    """``(layers, votes, total, boxes)`` or ``None``.

    Every layer is judged on its own outlines: at least ``MIN_OY`` of them
    are touched, and the touched ones are at least ``MIN_PAY`` of that layer's
    section-size outlines. Several layers may qualify (P039: COLUMN, COLUMN3,
    COLUMN4); a layer whose rectangles are mostly untouched does not (P001:
    PENC3, 7 of 37).
    """
    from pafta.kolon import kolonlari_isle
    alt, ust = 2 * ayar.kiris_en_min, 4 * ayar.kiris_en_max
    tol = ayar.tol_uc
    hucre = max(ust + 2 * tol, 1e-9)
    aks = list(aks_katmanlari)
    izgara = _uc_izgarasi(msp, _aday_katmanlar(msp, aks), hucre)
    oylar, kutular, toplam = {}, {}, 0
    for lay in _aday_katmanlar(msp, list(haric) + aks):
        try:
            sonuc = kolonlari_isle(doc, msp, [lay], ayar, duzelt=False, iptal_kontrol=iptal_kontrol,
                                   ortusme_denetimi=False)
        except _KRITIK_HATALAR:
            raise
        except Exception as exc:  # noqa: BLE001 - a layer that cannot be read as columns does not vote
            from pafta.hata import AnalizIptalEdildi
            if isinstance(exc, AnalizIptalEdildi):
                raise
            continue
        olculu = [k for k in sonuc.kolonlar
                  if k.tur in ("POLYLINE", "LINE_LOOP") and k.kisa_kenar and k.uzun_kenar and k.kutu
                  and alt <= k.kisa_kenar and k.uzun_kenar <= ust]
        dokunan = [sk for sk in (tasiyici_sekli(k) for k in olculu) if _dayanan_var(sk, lay, izgara, hucre, tol)]
        toplam += len(dokunan)
        if len(dokunan) >= MIN_OY and len(dokunan) >= MIN_PAY * len(olculu):
            oylar[lay], kutular[lay] = len(dokunan), dokunan
    if not oylar:
        return None
    secilen = sorted(oylar, key=lambda k: (-oylar[k], k))
    return secilen, sum(oylar.values()), toplam, [b for lay in secilen for b in kutular[lay]]


def kiris_katmani_geometriden(msp, kolon_kutulari, ayar, haric=()):
    """``(layers, votes, total)`` or ``None``.

    A straight open segment votes for its layer when it is longer than the
    largest beam width, one of its ends lies at a column box, and another
    segment of the same layer ending at the same column runs parallel to it
    at a beam width with a common stretch longer than a beam width (a beam
    face pair). Each distinct pair votes once. Every layer with at least
    ``MIN_OY`` such pairs qualifies: walls and beams on two layers (P016 with renamed
    layers) are both kept, and the wall rules decide between them.
    """
    sekiller = [tasiyici_sekli(k) for k in kolon_kutulari if k]
    if len(sekiller) < 2:
        return None
    kutular = [sekil_kutusu(sk) for sk in sekiller]
    tol = ayar.tol_uc
    hucre = max(max(max(k[2] - k[0], k[3] - k[1]) for k in kutular) + 2 * tol, 1e-9)
    izgara: dict = {}
    for i, k in enumerate(kutular):
        for gx in range(math.floor((k[0] - tol) / hucre), math.floor((k[2] + tol) / hucre) + 1):
            for gy in range(math.floor((k[1] - tol) / hucre), math.floor((k[3] + tol) / hucre) + 1):
                izgara.setdefault((gx, gy), []).append(i)

    def kolon(x, y):
        for i in izgara.get((math.floor(x / hucre), math.floor(y / hucre)), ()):
            k = kutular[i]
            if (k[0] - tol <= x <= k[2] + tol and k[1] - tol <= y <= k[3] + tol
                    and sekle_isaretli_uzaklik((x, y), sekiller[i]) <= tol):
                return i
        return None

    gruplar: dict = {}
    # Every layer may vote: the face-pair count below is the filter (P016: 18
    # beam lines in the region, under the layer pre-filter of the column vote).
    haric_adlar = {str(k).casefold() for k in haric}
    katmanlar = sorted({str(e.dxf.layer) for e in msp.query("LINE LWPOLYLINE")
                        if str(e.dxf.layer).casefold() not in haric_adlar})
    kopya_payi = max(tol * 1e-3, 1e-9)
    for _k, lay, x0, y0, dx, dy, L in _acik_cizgiler(msp, katmanlar):
        if L <= ayar.kiris_en_max:
            continue
        # a face is identified by its end points: copies and reversed copies are one face
        k_ = tuple(sorted(((round(x0 / kopya_payi), round(y0 / kopya_payi)),
                           (round((x0 + dx * L) / kopya_payi), round((y0 + dy * L) / kopya_payi)))))
        for x, y in ((x0, y0), (x0 + dx * L, y0 + dy * L)):
            i = kolon(x, y)
            if i is not None:
                gruplar.setdefault((lay, i), []).append((k_, x0, y0, dx, dy, L))
    # One vote per distinct face pair: the two faces must overlap along their
    # direction by more than a beam width. Two faces leaving the same column
    # in opposite directions, a pair counted again at its second column, or a
    # copied face do not add votes (2026-12-14 Astra audit A5).
    ciftler: dict = {}
    w_min, w_max = ayar.kiris_en_min * (1 - 1e-6), ayar.kiris_en_max * (1 + 1e-6)
    for (lay, _i), cizgiler in gruplar.items():
        for n, (k0, x0, y0, dx, dy, L) in enumerate(cizgiler):
            for k1, x1, y1, ex, ey, M in cizgiler[n + 1:]:
                if k1 == k0 or abs(dx * ex + dy * ey) < 0.999:
                    continue
                if not (w_min <= abs((x1 - x0) * -dy + (y1 - y0) * dx) <= w_max):
                    continue
                a0, a1 = 0.0, L
                b0 = (x1 - x0) * dx + (y1 - y0) * dy
                b1 = b0 + M * (dx * ex + dy * ey)
                if min(a1, max(b0, b1)) - max(a0, min(b0, b1)) <= ayar.kiris_en_max:
                    continue
                ciftler.setdefault(lay, set()).add(tuple(sorted((k0, k1))))
    oylar = {lay: len(c) for lay, c in ciftler.items()}
    toplam = sum(oylar.values())
    secilen = sorted((k for k, v in oylar.items() if v >= MIN_OY), key=lambda k: (-oylar[k], k))
    if not secilen:
        return None
    return secilen, sum(oylar[k] for k in secilen), toplam



def perde_adaylari_geometriden(doc, msp, ayar, cm_per_birim, kolon_sekilleri, haric=(), aks_katmanlari=(),
                               iptal_kontrol=None):
    """``(strips, outlines)``: label-free wall candidates on layers whose name gives no role.

    Used only when no wall layer is known by name, choice, tag or column
    layer. Two shapes, each by an existing wall rule:

    * closed outlines read by the wall stage itself (``perdeleri_isle``,
      ``duzelt=False``) whose ratio class is a wall class, and on whose
      boundary a line of another layer ends (``_dayanan_var``: a beam face,
      as for the column-layer vote). Window and furniture rectangles have
      wall ratios too; the contact keeps them out (P001 lesson);
    * open face pairs (``acik_perde_seritleri``: wall thickness, wall ratio,
      an end at a measured vertical element), only on a layer with at least
      ``MIN_OY`` of them.

    Architectural walls meet every one of these conditions, so nothing here
    is a wall: the caller lists them as undecided candidates with the
    competing hypothesis MIMARI_DUVAR (owner decision 2026-12-15).
    Section/detail/annotation layers and layers whose name gives any role
    are skipped.
    """
    from pafta.katman import _katman_baglam, _siniflandir, kesit_detay_katmani_mi
    from pafta.perde import perdeleri_isle
    from pafta.perde_serit import acik_perde_seritleri
    def rolsuz(lay):
        return not kesit_detay_katmani_mi(lay) and _katman_baglam(lay, ["PERDE"]) is None and not _siniflandir(lay)
    haric_adlar = {str(k).casefold() for k in list(haric) + list(aks_katmanlari)}
    katmanlar = [lay for lay in _aday_katmanlar(msp, list(haric) + list(aks_katmanlari)) if rolsuz(lay)]
    # Closed outlines: every layer that holds one (a small plan has few walls,
    # so no layer size is asked; the contact below is per outline).
    kontur_katmanlari = sorted({str(e.dxf.layer) for e in msp.query("LWPOLYLINE POLYLINE")
                                if str(e.dxf.layer).casefold() not in haric_adlar and rolsuz(str(e.dxf.layer))})
    if not katmanlar and not kontur_katmanlari:
        return [], []
    seritler = (acik_perde_seritleri(doc, cm_per_birim, katmanlar, kolon_sekilleri)
                if kolon_sekilleri and katmanlar else [])
    say: dict = {}
    for s in seritler:
        say[s.katman] = say.get(s.katman, 0) + 1
    seritler = [s for s in seritler if say[s.katman] >= MIN_OY]

    konturlar = []
    try:
        sonuc = (perdeleri_isle(doc, msp, kontur_katmanlari, ayar, duzelt=False, iptal_kontrol=iptal_kontrol)
                 if kontur_katmanlari else None)
    except _KRITIK_HATALAR:
        raise
    except Exception as exc:  # noqa: BLE001 - unreadable layers give no candidate
        from pafta.hata import AnalizIptalEdildi
        if isinstance(exc, AnalizIptalEdildi):
            raise
        sonuc = None
    if sonuc is not None:
        tol = ayar.tol_uc
        adaylar = [w for w in sonuc.perdeler
                   if w.geometri_dogrulandi and w.kutu and w.tur != "LINE"
                   and str(w.sinif) in ("PERDE_ADAYI", "SINIRDA_BELIRSIZ")]
        if adaylar:
            hucre = max(max(max(w.kutu[2] - w.kutu[0], w.kutu[3] - w.kutu[1]) for w in adaylar) + 2 * tol, 1e-9)
            izgara = _uc_izgarasi(msp, _aday_katmanlar(msp, list(aks_katmanlari)), hucre)
            konturlar = [w for w in adaylar if _dayanan_var(tasiyici_sekli(w), w.katman, izgara, hucre, tol)]
    return seritler, konturlar
