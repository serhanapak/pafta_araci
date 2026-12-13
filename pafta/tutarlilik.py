"""Result-level consistency checks on the detected vertical elements.

Two questions are answered from the finished list of vertical elements, never
by changing it:

1. Do the elements form separate drawing groups, and is one group a scaled
   copy or a repeat of another?  A sheet declared as one floor plan that holds
   a plan and its enlarged detail, or two plans, counts every column twice.
2. Does a section label written next to an element ("S12 30/60") agree with
   the drawn section?

Nothing is deleted or reclassified here.  Every function is pure: it takes
plain numbers and returns plain records, so the checks are invariant under
translation, rotation, mirroring and element order, and independent of the
drawing unit except where a declared unit is compared on purpose.

Quantities and their dimensions
-------------------------------
* centre distances, sides, extents: drawing units (length)
* ``carpan``: label centimetres per drawing unit (length ratio)
* every tolerance below is a dimensionless ratio, except ``_YUVARLAMA_CM``
  (a length in the label's own centimetres: labels are whole centimetres).
"""
from __future__ import annotations

import math
import re
from statistics import median

import numpy as np

# A group is split off only when the gap to it exceeds both its own extent
# and twice the longest spacing found inside the group being split.  Both
# comparisons are length against length; there is no fixed distance.
BOSLUK_ARALIK_ORANI = 2.0       # gap / longest spacing inside the group (ratio)
EN_AZ_KUME_UYESI = 3            # members needed before two groups are compared
BENZERLIK_TOLERANSI = 1e-3      # relative: a copy made with SCALE is exact
OLCEK_AYNI_TOLERANSI = 1e-3     # |s - 1| below this: a repeat, not a scaled copy
IKILI_UZAKLIK_SINIRI = 60       # pairwise distance profile up to this many members

# Labels are written in whole centimetres (or millimetres); a drawn side may
# be half a centimetre off before rounding, plus the 2 % allowance the label
# scale module already uses for the same comparison.
_YUVARLAMA_CM = 0.5
_ORAN_TOLERANSI = 0.02
ETIKET_ARAMA_KATSAYISI = 1.5    # label within this many long sides of the centre
ETIKET_BELIRSIZLIK_ORANI = 1.5  # runner-up must be this much farther away
ORTAK_CARPAN_EN_AZ = 5
ORTAK_CARPAN_PAYI = 0.8

# Code + section size: "S12 30/60", "SZ01 (70/70)", "P3 25x300", "C4 500×500".
_KESIT_ETIKETI = re.compile(
    r"^\s*([A-ZÇĞİÖŞÜ]{1,5})\s*-?\s*(\d{1,5}[A-Z']?)\s*\(?\s*"
    r"(\d{2,4}(?:[.,]\d+)?)\s*[/xX×]\s*(\d{2,4}(?:[.,]\d+)?)\s*\)?\s*$"
)
# Codes that name columns and walls.  Beam (K...), slab (D...) and rib (N...)
# tags also carry a section size and must never be compared with a column.
_DIKEY_KOD = re.compile(r"^(S[A-Z]{0,2}|P[A-Z]{0,2}|C[A-Z]{0,3}|W|SW)$")


# --------------------------------------------------------------------------
# 1. Separate groups, scaled copies and repeats
# --------------------------------------------------------------------------

def _en_kisa_agac(noktalar):
    """Minimum spanning tree (Prim, O(n^2) with vector rows) as (length, i, j).

    Ties are broken by the lowest index, so the tree is a function of the
    (canonically ordered) points alone.
    """
    n = len(noktalar)
    if n < 2:
        return []
    xy = np.asarray(noktalar, dtype=float)
    uzak = np.full(n, np.inf)
    ebeveyn = np.full(n, -1, dtype=np.int64)
    disarida = np.ones(n, dtype=bool)
    kenarlar = []
    u = 0
    for _ in range(n - 1):
        disarida[u] = False
        d = np.hypot(xy[:, 0] - xy[u, 0], xy[:, 1] - xy[u, 1])
        yakin = disarida & (d < uzak)
        uzak[yakin] = d[yakin]
        ebeveyn[yakin] = u
        aday = np.where(disarida, uzak, np.inf)
        u = int(np.argmin(aday))
        kenarlar.append((float(aday[u]), int(ebeveyn[u]), u))
    return kenarlar


def _yayilim(uyeler, noktalar, uzunlar):
    """Rotation-invariant extent of a group: twice the largest distance from
    its centroid, plus the largest member (a single element has its own size)."""
    cx = sum(noktalar[i][0] for i in uyeler) / len(uyeler)
    cy = sum(noktalar[i][1] for i in uyeler) / len(uyeler)
    yaricap = max(math.hypot(noktalar[i][0] - cx, noktalar[i][1] - cy) for i in uyeler)
    return 2.0 * yaricap + max(uzunlar[i] for i in uyeler)


def _bilesenler(uyeler, kenarlar):
    komsu = {i: [] for i in uyeler}
    for _, a, b in kenarlar:
        komsu[a].append(b)
        komsu[b].append(a)
    gorulen, sonuc = set(), []
    for baslangic in sorted(uyeler):
        if baslangic in gorulen:
            continue
        yigin, grup = [baslangic], []
        gorulen.add(baslangic)
        while yigin:
            u = yigin.pop()
            grup.append(u)
            for v in komsu[u]:
                if v not in gorulen:
                    gorulen.add(v)
                    yigin.append(v)
        sonuc.append(sorted(grup))
    return sonuc


def ayrik_kumeler(noktalar, uzunlar):
    """Partition element centres into separate drawing groups.

    The longest tree edge of a group is cut when its length exceeds both the
    extent of the smaller side and ``BOSLUK_ARALIK_ORANI`` times the longest
    spacing left inside the group (so an irregular bay, a corridor or an
    outlying column of the same building is not a gap); the two sides are
    then examined the same way.  A group whose
    longest edge does not qualify is final.  Returns sorted index lists,
    ordered by their smallest index (deterministic for any input order of
    equal-length edges because ties are broken by index).
    """
    n = len(noktalar)
    if n == 0:
        return []
    if n == 1:
        return [[0]]
    agac = _en_kisa_agac(noktalar)

    kesin, bekleyen = [], [(list(range(n)), agac)]
    while bekleyen:
        uyeler, kenarlar = bekleyen.pop()
        if len(uyeler) < 2 or not kenarlar:
            kesin.append(sorted(uyeler))
            continue
        en_uzun = max(kenarlar, key=lambda k: (k[0], -min(k[1], k[2]), -max(k[1], k[2])))
        kalan = [k for k in kenarlar if k is not en_uzun]
        yanlar = _bilesenler(uyeler, kalan)
        if len(yanlar) != 2:
            kesin.append(sorted(uyeler))
            continue
        kucuk_yayilim = min(_yayilim(yan, noktalar, uzunlar) for yan in yanlar)
        ic_aralik = max((k[0] for k in kalan), default=None)
        if (ic_aralik is not None and en_uzun[0] > kucuk_yayilim
                and en_uzun[0] > BOSLUK_ARALIK_ORANI * ic_aralik):
            for yan in yanlar:
                kume = set(yan)
                bekleyen.append((yan, [k for k in kalan if k[1] in kume]))
        else:
            kesin.append(sorted(uyeler))
    return sorted(kesin, key=lambda grup: grup[0])


def _yaricap_profili(uyeler, noktalar):
    cx = sum(noktalar[i][0] for i in uyeler) / len(uyeler)
    cy = sum(noktalar[i][1] for i in uyeler) / len(uyeler)
    return sorted(math.hypot(noktalar[i][0] - cx, noktalar[i][1] - cy) for i in uyeler)


def _ikili_profil(uyeler, noktalar):
    return sorted(math.hypot(noktalar[a][0] - noktalar[b][0], noktalar[a][1] - noktalar[b][1])
                  for k, a in enumerate(uyeler) for b in uyeler[k + 1:])


def _orantili(ilk, ikinci):
    """Scale s with ``ikinci == s * ilk`` element by element, or None."""
    toplam = sum(ilk)
    if len(ilk) != len(ikinci) or not toplam > 0 or not all(map(math.isfinite, ilk + ikinci)):
        return None
    s = sum(ikinci) / toplam
    if not (s > 0 and math.isfinite(s)):
        return None
    sinir = BENZERLIK_TOLERANSI * s * max(ilk)
    if all(abs(b - s * a) <= sinir for a, b in zip(ilk, ikinci)):
        return s
    return None


def kume_iliskisi(ilk, ikinci, noktalar, kisalar, uzunlar):
    """Relation between two groups of equal size, or None.

    ``("DUZEN_TEKRARI", 1.0)``: the centres form the same figure at the same
    size (two plans of one building; sections may differ floor by floor).
    ``("OLCEKLI_KOPYA", s)``: the centres form the same figure at scale ``s``
    and every section is scaled by the same ``s`` (a plan and its detail).
    The figure is compared through distances only, so rotation, mirroring and
    translation do not matter.  Centres scaled without the sections, or the
    reverse, are not a copy and give None.
    """
    if len(ilk) != len(ikinci) or len(ilk) < EN_AZ_KUME_UYESI:
        return None
    s = _orantili(_yaricap_profili(ilk, noktalar), _yaricap_profili(ikinci, noktalar))
    if s is None:
        return None
    if len(ilk) <= IKILI_UZAKLIK_SINIRI:
        s_ikili = _orantili(_ikili_profil(ilk, noktalar), _ikili_profil(ikinci, noktalar))
        if s_ikili is None or abs(s_ikili - s) > BENZERLIK_TOLERANSI * s:
            return None
    if abs(s - 1.0) <= OLCEK_AYNI_TOLERANSI:
        return ("DUZEN_TEKRARI", 1.0)
    kenar_ilk = sorted(kisalar[i] for i in ilk) + sorted(uzunlar[i] for i in ilk)
    kenar_ikinci = sorted(kisalar[i] for i in ikinci) + sorted(uzunlar[i] for i in ikinci)
    s_kenar = _orantili(kenar_ilk, kenar_ikinci)
    if s_kenar is None or abs(s_kenar - s) > BENZERLIK_TOLERANSI * s:
        return None
    return ("OLCEKLI_KOPYA", s)


def _olculebilir(eleman):
    merkez = eleman.get("merkez")
    kisa, uzun = eleman.get("kisa_kenar"), eleman.get("uzun_kenar")
    try:
        x, y = float(merkez[0]), float(merkez[1])
        kisa, uzun = float(kisa), float(uzun)
    except (TypeError, ValueError, IndexError):
        return None
    if not all(map(math.isfinite, (x, y, kisa, uzun))) or not 0 < kisa <= uzun:
        return None
    return x, y, kisa, uzun


def dikey_kume_denetimi(dikey_elemanlar):
    """Groups of the vertical elements and the relations between them.

    Returns ``{"kumeler": [...], "iliskiler": [...]}``; ``kumeler`` is empty
    when everything forms one group.  Elements without a verified section are
    left out (their size cannot take part in a scale comparison).
    """
    kayit = [(e, _olculebilir(e)) for e in dikey_elemanlar]
    kayit = [(e, o) for e, o in kayit if o is not None]
    # Canonical order: the answer must not depend on the order of the list.
    kayit.sort(key=lambda item: (item[1], str(item[0].get("handle") or "")))
    noktalar = [(o[0], o[1]) for _, o in kayit]
    kisalar = [o[2] for _, o in kayit]
    uzunlar = [o[3] for _, o in kayit]
    gruplar = ayrik_kumeler(noktalar, uzunlar)
    if len(gruplar) < 2:
        return {"kumeler": [], "iliskiler": []}
    kumeler = []
    for sira, grup in enumerate(gruplar, 1):
        cx = sum(noktalar[i][0] for i in grup) / len(grup)
        cy = sum(noktalar[i][1] for i in grup) / len(grup)
        kumeler.append({
            "kume": sira,
            "eleman_adedi": len(grup),
            "agirlik_merkezi": [cx, cy],
            "yayilim": _yayilim(grup, noktalar, uzunlar),
            "ortanca_kisa_kenar": median(kisalar[i] for i in grup),
            "ortanca_uzun_kenar": median(uzunlar[i] for i in grup),
            "handlelar": [str(kayit[i][0].get("handle") or "") for i in grup],
        })
    iliskiler = []
    for a in range(len(gruplar)):
        for b in range(a + 1, len(gruplar)):
            iliski = kume_iliskisi(gruplar[a], gruplar[b], noktalar, kisalar, uzunlar)
            if iliski is not None:
                iliskiler.append({"kume_a": a + 1, "kume_b": b + 1, "tur": iliski[0],
                                  "olcek_b_bolu_a": iliski[1]})
    return {"kumeler": kumeler, "iliskiler": iliskiler}


# --------------------------------------------------------------------------
# 2. Section label against drawn section
# --------------------------------------------------------------------------

def kesit_etiketi_coz(metin):
    """``(code, long, short)`` of a vertical-element section label, else None.

    Sizes are returned as written (centimetres or millimetres are decided
    later, against the geometry).  Beam, slab and free texts give None.
    """
    m = _KESIT_ETIKETI.match((metin or "").upper().replace("\n", " "))
    if not m or not _DIKEY_KOD.match(m.group(1)):
        return None
    a, b = (float(v.replace(",", ".")) for v in m.group(3, 4))
    if not (a > 0 and b > 0):
        return None
    return f"{m.group(1)}{m.group(2)}", max(a, b), min(a, b)


def _kenar_uyumlu(yazilan, cizilen):
    return abs(yazilan - cizilen) <= max(_YUVARLAMA_CM, _ORAN_TOLERANSI * cizilen)


def _oran_uyumlu(yazilan_uzun, yazilan_kisa, uzun, kisa):
    """Unit-free: can the written ratio be the drawn ratio after rounding?"""
    pay = max(_YUVARLAMA_CM, _ORAN_TOLERANSI * yazilan_kisa)
    alt = max(yazilan_uzun - pay, 0.0) / (yazilan_kisa + pay)
    ust = (yazilan_uzun + pay) / max(yazilan_kisa - pay, 1e-12)
    return alt <= uzun / kisa <= ust


def _eslestir(elemanlar, etiketler):
    """Mutually nearest element/label pairs with an unambiguous runner-up.

    ``elemanlar``: (x, y, long side); ``etiketler``: (x, y).  A pair is kept
    only when the label is the element's nearest label, the element is the
    label's nearest element, the distance is within the search radius and,
    on both sides, the runner-up is clearly farther.  Returns index pairs.
    """
    def en_yakin_iki(nokta, adaylar):
        d = np.hypot(adaylar[:, 0] - nokta[0], adaylar[:, 1] - nokta[1])
        sira = np.lexsort((np.arange(len(d)), d))[:2]
        return [(float(d[i]), int(i)) for i in sira]

    eleman_xy = np.asarray([(x, y) for x, y, _ in elemanlar], dtype=float)
    etiket_xy = np.asarray(etiketler, dtype=float)
    ciftler = []
    for ei, (ex, ey, uzun) in enumerate(elemanlar):
        yakin = en_yakin_iki((ex, ey), etiket_xy)
        if not yakin or yakin[0][0] > ETIKET_ARAMA_KATSAYISI * uzun:
            continue
        if len(yakin) > 1 and yakin[1][0] <= ETIKET_BELIRSIZLIK_ORANI * yakin[0][0]:
            continue
        li = yakin[0][1]
        geri = en_yakin_iki(etiketler[li], eleman_xy)
        if geri[0][1] != ei:
            continue
        if len(geri) > 1 and geri[1][0] <= ETIKET_BELIRSIZLIK_ORANI * geri[0][0]:
            continue
        ciftler.append((ei, li))
    return ciftler


def kesit_etiketi_denetimi(dikey_elemanlar, etiketler, cm_per_birim=None):
    """Compare section labels with the drawn sections they sit on.

    ``etiketler``: iterable of ``(x, y, text, handle)`` in the elements'
    coordinates.  ``cm_per_birim``: centimetres per drawing unit when the
    physical scale is trusted, else None (then only the unit-free ratio and a
    common factor can speak).

    Returns ``{"uyusmazliklar": [...], "ortak_carpan": {...} | None,
    "eslesen": n, "bildirilmeyen_aday": n}``.  Only verified rectangles take
    part; an ambiguous association produces nothing, and elements are named
    only when most labels of the drawing agree with their sections.
    """
    elemanlar, kaynak = [], []
    for e in dikey_elemanlar:
        o = _olculebilir(e)
        if o is None or e.get("geometrik_sekil") != "DIKDORTGEN" or e.get("olcu_guveni") != "KESIN":
            continue
        elemanlar.append((o[0], o[1], o[3]))
        kaynak.append((e, o[2], o[3]))
    cozulen = []
    for x, y, metin, handle in etiketler:
        c = kesit_etiketi_coz(metin)
        if c is not None and all(map(math.isfinite, (x, y))):
            cozulen.append((float(x), float(y), c, str(metin).strip()[:60], handle))
    cozulen.sort(key=lambda item: (item[0], item[1], item[3], str(item[4])))
    if not elemanlar or not cozulen:
        return {"uyusmazliklar": [], "ortak_carpan": None, "eslesen": 0, "bildirilmeyen_aday": 0}

    ciftler = _eslestir(elemanlar, [(c[0], c[1]) for c in cozulen])
    kayitlar, carpanlar = [], []
    for ei, li in ciftler:
        eleman, kisa, uzun = kaynak[ei]
        _, _, (kod, y_uzun, y_kisa), metin, etiket_handle = cozulen[li]
        perde_etiketi = kod.startswith(("P", "W", "SW"))
        perde_sinifi = "PERDE" in str(eleman.get("sinif") or "")
        if eleman.get("sinif") is not None and perde_etiketi != perde_sinifi:
            continue  # a wall label beside a column (or the reverse) is another element's label
        kayit = {
            "handle": eleman.get("handle"), "merkez": [elemanlar[ei][0], elemanlar[ei][1]],
            "etiket_handle": etiket_handle, "etiket_metni": metin, "etiket_kodu": kod,
            "yazilan_olculer": [y_kisa, y_uzun], "cizilen_olculer_ham": [kisa, uzun],
        }
        if not _oran_uyumlu(y_uzun, y_kisa, uzun, kisa):
            kayit["tur"] = "KENAR_ORANI"
            kayitlar.append(kayit)
            continue
        kayit["carpan"] = (y_uzun + y_kisa) / (uzun + kisa)
        kayitlar.append(kayit)
        carpanlar.append(kayit["carpan"])

    # A factor shared by most labels is a property of the drawing (its unit or
    # scale), not a fault of each element.
    ortak = None
    if len(carpanlar) >= ORTAK_CARPAN_EN_AZ:
        orta = median(carpanlar)
        uyanlar = [c for c in carpanlar if abs(c - orta) <= _ORAN_TOLERANSI * orta]
        if len(uyanlar) >= ORTAK_CARPAN_PAYI * len(carpanlar):
            ortak = sum(uyanlar) / len(uyanlar)

    def beklenenle_uyumlu(carpan):
        # Labels in centimetres or in millimetres are both ordinary.
        return cm_per_birim is not None and any(
            abs(carpan - k * cm_per_birim) <= _ORAN_TOLERANSI * k * cm_per_birim for k in (1.0, 10.0))

    adaylar = []
    for kayit in kayitlar:
        if kayit.get("tur") == "KENAR_ORANI":
            adaylar.append(kayit)
        elif ortak is not None and abs(kayit["carpan"] - ortak) > _ORAN_TOLERANSI * ortak:
            # Sides compared at the drawing's own label factor.
            kisa, uzun = kayit["cizilen_olculer_ham"]
            y_kisa, y_uzun = kayit["yazilan_olculer"]
            if not (_kenar_uyumlu(y_uzun, uzun * ortak) and _kenar_uyumlu(y_kisa, kisa * ortak)):
                adaylar.append({**kayit, "tur": "OLCU", "beklenen_carpan": ortak})

    # Proximity is weak evidence: a label may belong to an element that was
    # not detected (a wall drawn as open lines beside a column).  An element
    # is named only where the drawing itself shows that proximity works:
    # enough labels agree with their sections at one common factor, and the
    # disagreeing ones are the exception.  Otherwise only the count is kept.
    iliski_guvenilir = (ortak is not None
                        and len(adaylar) <= (1.0 - ORTAK_CARPAN_PAYI) * len(kayitlar) + 1e-9)
    uyusmazliklar = adaylar if iliski_guvenilir else []

    ortak_kaydi = None
    if ortak is not None and cm_per_birim is not None and not beklenenle_uyumlu(ortak):
        ortak_kaydi = {"carpan": ortak, "beklenen_carpan": cm_per_birim,
                       "etiket_adedi": len(carpanlar)}
    return {"uyusmazliklar": uyusmazliklar, "ortak_carpan": ortak_kaydi, "eslesen": len(ciftler),
            "bildirilmeyen_aday": 0 if iliski_guvenilir else len(adaylar)}
