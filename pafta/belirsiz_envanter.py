"""Common inventory of undecided elements (report schema 1.2; 1.3 adds the
label-free wall candidates ``perde_geometrik_belirsiz_adaylari``).

Built after the analysis from the report itself; it never changes a class,
a count or an existing field (backward compatible: only new keys).

Why: an undecided element used to live in exactly one type list (e.g. a
P016-like face pair only in ``kiris_adaylari`` with ``guven=BELIRSIZ``),
so a reader of the wall or vertical list never saw it, and the same source
geometry could appear undecided in two lists. Here every undecided record
of every list gets ONE entry keyed by its source handles:

- ``hipotezler``: competing interpretations (engine's own when stated);
- ``kanit_durumlari``: every evidence item with its state;
- ``eksik_kanitlar``: evidence items whose state is not positive;
- ``listeler``: every report list that holds the same source geometry;
  ``cift_kayit`` is true when there is more than one;
- ``kesin_kayitla_cakisan``: lists where the same geometry is ALSO a
  decided element (a possible double count, shown, never resolved here).

Nothing here is ground truth; it only exposes what still needs a human.
"""
from __future__ import annotations

_OLUMLU = ("ESLESTI", "GEOMETRIK_CIFT", "DOGRULANDI", "KESIN", "VAR", "DESTEKLI", "YEREL_ETIKET")
_OLUMSUZ = ("BELIRSIZ", "YOK", "BULUNAMADI", "ESLESMEDI", "YETERSIZ", "DOGRULANMADI", "CELISKI",
            "AYIRT_EDILEMEDI", "DEGERLENDIRILEMEDI")


def _belirsiz_mi(deger) -> bool:
    return isinstance(deger, str) and "BELIRSIZ" in deger


def _handles(kayit: dict) -> tuple:
    hs = set()
    geo = (kayit.get("kanitlar") or {}).get("geometri") or {}
    for h in geo.get("kaynak_handlelar") or ():
        hs.add(str(h))
    for h in kayit.get("kaynak_handleleri") or ():
        hs.add(str(h))
    if not hs and kayit.get("kaynak_handle"):
        hs.add(str(kayit["kaynak_handle"]))
    if not hs and kayit.get("handle"):
        hs.add(str(kayit["handle"]))
    return tuple(sorted(hs))


def _kanitlar(kayit: dict):
    durumlar, eksik = {}, []
    for ad, k in sorted((kayit.get("kanitlar") or {}).items()):
        if not isinstance(k, dict) or ad == "rakip_hipotez":
            continue
        d = k.get("durum")
        if d is None:
            continue
        durumlar[ad] = d
        ds = str(d)
        if any(s in ds for s in _OLUMSUZ) and not any(s in ds for s in _OLUMLU):
            eksik.append(ad)
    return durumlar, eksik


def _kiris_girdisi(a: dict) -> dict:
    rakip = (a.get("kanitlar") or {}).get("rakip_hipotez") or {}
    durumlar, eksik = _kanitlar(a)
    return {
        "hipotezler": list(rakip.get("hipotezler") or ["KIRIS", "KIRIS_DEGIL"]),
        "rakip_durum": rakip.get("durum"),
        "gerekce": a.get("siniflandirma_belirsizlik_gerekcesi") or rakip.get("gerekce"),
        "kanit_durumlari": durumlar,
        "eksik_kanitlar": eksik,
    }


def _perde_geometrik_girdisi(w: dict) -> dict:
    return {"hipotezler": list(w.get("rakip_hipotez") or ["PERDE", "MIMARI_DUVAR"]),
            "rakip_durum": "AYIRT_EDILEMEDI", "gerekce": w.get("gerekce"),
            "kanit_durumlari": {"perde_katmani": "BULUNAMADI", "geometri": "GEOMETRIK_CIFT"},
            "eksik_kanitlar": ["perde_katmani"]}


def _dikey_girdisi(e: dict) -> dict:
    onceki = e.get("mimari_baglam_oncesi_sinif")
    rakip = e.get("rakip_hipotez") or {}
    hip = list(rakip.get("hipotezler") or ([onceki, "TASIYICI_DEGIL"] if onceki and onceki != "BELIRSIZ"
                                           else ["KOLON", "PERDE_ADAYI", "TASIYICI_DEGIL"]))
    durumlar = {}
    for ad in ("sinif_guveni", "olcu_guveni", "kaynak_handle_guveni", "geometrik_sekil_guveni"):
        if e.get(ad) is not None:
            durumlar[ad] = e[ad]
    sem = e.get("kaynak_semantik_kaniti") or {}
    if sem.get("durum"):
        durumlar["kaynak_semantik"] = sem["durum"]
    eksik = [ad for ad, d in durumlar.items()
             if any(s in str(d) for s in _OLUMSUZ) and not any(s in str(d) for s in _OLUMLU)]
    return {"hipotezler": hip, "rakip_durum": rakip.get("durum"), "gerekce": e.get("gerekce"),
            "kanit_durumlari": durumlar, "eksik_kanitlar": eksik}


def envanter_kur(veri: dict) -> tuple[list, dict]:
    """Return ``(belirsiz_envanter, belirsiz_ozet)`` from a report's attributes."""
    kirisler = list(veri.get("kiris_adaylari") or ())
    dikeyler = list(veri.get("dikey_elemanlar") or ())

    kesin = {}          # handles -> lists in which the geometry is decided
    belirsiz = {}       # handles -> entry
    sira = []

    def ekle(liste, kayit, girdi_f, karar_belirsiz):
        hs = _handles(kayit)
        if not hs:
            return
        if not karar_belirsiz:
            kesin.setdefault(hs, set()).add(liste)
            return
        g = belirsiz.get(hs)
        if g is None:
            g = {"kimlik": "B:" + ",".join(hs), "kaynak_handleleri": list(hs), "listeler": [],
                 **girdi_f(kayit)}
            belirsiz[hs] = g
            sira.append(hs)
        else:
            for h in girdi_f(kayit)["hipotezler"]:
                if h not in g["hipotezler"]:
                    g["hipotezler"].append(h)
        if liste not in g["listeler"]:
            g["listeler"].append(liste)

    for a in kirisler:
        ekle("kiris_adaylari", a, _kiris_girdisi, a.get("guven") == "BELIRSIZ")
    for e in dikeyler:
        ekle("dikey_elemanlar", e, _dikey_girdisi, _belirsiz_mi(e.get("sinif")))
    for w in veri.get("perde_geometrik_belirsiz_adaylari") or ():
        ekle("perde_geometrik_belirsiz_adaylari", w, _perde_geometrik_girdisi, True)

    envanter = []
    for hs in sira:
        g = belirsiz[hs]
        g["cift_kayit"] = len(g["listeler"]) > 1
        g["kesin_kayitla_cakisan"] = sorted(kesin.get(hs, ()))
        g["insan_denetimi_gerekli"] = True
        envanter.append(g)

    def oran(n, toplam):
        return None if not toplam else round(n / toplam, 6)
    n_kb = sum(1 for g in envanter if "kiris_adaylari" in g["listeler"])
    n_db = sum(1 for g in envanter if "dikey_elemanlar" in g["listeler"])
    hip = {}
    for g in envanter:
        anahtar = "|".join(g["hipotezler"])
        hip[anahtar] = hip.get(anahtar, 0) + 1
    ozet = {
        "belirsiz_tekil_adedi": len(envanter),
        "cift_kayit_adedi": sum(g["cift_kayit"] for g in envanter),
        "kesin_kayitla_cakisan_adedi": sum(bool(g["kesin_kayitla_cakisan"]) for g in envanter),
        "kiris_belirsizlik_orani": oran(n_kb, len(kirisler)),
        "dikey_belirsizlik_orani": oran(n_db, len(dikeyler)),
        "perde_geometrik_belirsiz_adedi": sum(1 for g in envanter
                                              if "perde_geometrik_belirsiz_adaylari" in g["listeler"]),
        "hipotez_dagilimi": dict(sorted(hip.items())),
        "not": "Belirsiz kayıtlar doğrulanmamıştır; her biri insan denetimi ister.",
    }
    return envanter, ozet
