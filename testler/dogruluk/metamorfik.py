"""Metamorphic variants of a ground-truth plan and their stated invariants.

Each variant is the SAME building drawn differently. Before any run, every
variant states what must stay equal, what must transform and what may
change (``VARYANTLAR``). Comparison is per truth element id (the generator
gives the same ids to the same members in every variant), after mapping the
detected geometry back to the plan's local centimetre frame with the
variant's own known map:

- must stay equal: matched or not, detected type/class, label code, the set
  of supports met by each beam (both engine outputs), source-handle identity
  correctness (the handles differ between files; correctness against each
  file's own truth must not), unit decision == the drawing's unit, beam
  confidence (``guven``) where stated;
- must transform: positions and directions by the variant's map; sizes by
  the unit factor. After mapping back, local values agree within
  ``tolerans_cm`` (below);
- may change: listed per variant with the reason.

Tolerance (fixed in advance): ``1e-6 cm + 4096 * 2**-52 * C / k`` where C is
the largest absolute WCS coordinate of the drawing and k the drawing units
per cm: a correct floating-point implementation loses a few units in the
last place of the coordinate magnitude per operation; 4096 ulps leave room
for long operation chains and still detect a 0.01 mm shift at 1e6 cm.
"""
from __future__ import annotations

import math

from testler.dogruluk import uretici
from testler.dogruluk.eslestirici import aci_farki, degerlendir

ULP = 2.0 ** -52

# Reasons for the invariants a variant may break, stated before any run.
EGIK_AKS = ("source grid axes are read only when axis-parallel (pafta/aks.py reports "
            "AKS_EGIK_GEOMETRI_DESTEKLENMIYOR): stated engine scope, not compared")
YON_ALANI = ("the section outline (source_contour_wcs_raw / geometri_noktalari) from which the "
             "direction is read is not reported for this representation; sides and centre still are")
ZINCIR_KESIK = "known failure, see test_dogruluk_bulgular::test_ic_ice_blok_zinciri_tam"
UC_TUTUCU = "known failure, see test_dogruluk_bulgular::test_blok_kolonlu_kiris_uclari_ayirt_edilir"

# Mixed plan (columns and walls). name -> (options, {type or field: reason}).
VARYANTLAR = {
    "taban": ({}, {}),
    "don90": ({"aci": 90.0}, {}),
    "don37": ({"aci": 37.0}, {"AKS": EGIK_AKS}),
    "don_eksi123": ({"aci": -123.4}, {"AKS": EGIK_AKS}),
    "tasi_1e6": ({"oteleme": (1.0e6, -2.5e6)}, {}),
    "tasi_1e7": ({"oteleme": (-7.3e6, 1.1e7)}, {}),
    "ayna": ({"ayna": True}, {}),
    "ayna_don30_tasi": ({"ayna": True, "aci": 30.0, "oteleme": (2.0e5, 3.0e5)}, {"AKS": EGIK_AKS}),
    "mm": ({"birim": "mm"}, {}),
    "m": ({"birim": "m"}, {}),
    "mm_tasi_1e7": ({"birim": "mm", "oteleme": (3.0e7, 4.0e7)}, {}),
    "karistir": ({"karistir": 11}, {}),
    "ters_uc": ({"ters_uc": True}, {}),
    "parcali3": ({"kiris_parca": 3, "temsil_tohumu": 5}, {}),
    "katman_adlari": ({"katman": {"KOLON": "S-COLUMNS", "KIRIS": "S-BEAMS", "PERDE": "S-SHEARWALL",
                                  "AKS": "S-GRID"}}, {}),
    "blok": ({"sarma": "blok"}, {"yon_eksik": YON_ALANI}),
    "ic_ice": ({"sarma": "ic_ice"}, {"yon_eksik": YON_ALANI, "kimlik_dogru": ZINCIR_KESIK}),
}

# Variants whose wall output is known to break (minimal reproducers in
# test_dogruluk_bulgular.py); run by tools/sentetik_dogruluk.py, not by pytest.
BILINEN_HATALI_VARYANTLAR = {
    "blok_donusum37": ({"sarma": "blok_donusum", "aci": 37.0, "oteleme": (5.0e4, -3.0e4)},
                       {"AKS": EGIK_AKS, "yon_eksik": YON_ALANI}),
    "blok_donusum_ayna": ({"sarma": "blok_donusum", "ayna": True, "aci": 90.0, "oteleme": (1000.0, 0.0)},
                          {"yon_eksik": YON_ALANI}),
    "cizgi4": ({"kolon_temsil": "cizgi4"}, {}),
    "polyline": ({"kolon_temsil": "polyline"}, {"yon_eksik": YON_ALANI}),
    "karisik_temsil": ({"kolon_temsil": "karisik", "temsil_tohumu": 3}, {"yon_eksik": YON_ALANI}),
    "kolon_insert": ({"kolon_blok": "insert"}, {"yon_eksik": YON_ALANI, "destekler_kiris_tarafi": UC_TUTUCU}),
    "kolon_insert_don37": ({"kolon_blok": "insert", "aci": 37.0},
                           {"AKS": EGIK_AKS, "yon_eksik": YON_ALANI, "destekler_kiris_tarafi": UC_TUTUCU}),
}

# Regular plan (one column type, no walls): column representations, block
# references and a MINSERT array. The engine may stop for the unit on these
# (allowed, counted); the run is then repeated with the unit confirmed.
DUZENLI_VARYANTLAR = {
    "taban": ({}, {}),
    "cizgi4": ({"kolon_temsil": "cizgi4"}, {}),
    "polyline": ({"kolon_temsil": "polyline"}, {"yon_eksik": YON_ALANI}),
    "karisik_temsil": ({"kolon_temsil": "karisik", "temsil_tohumu": 3}, {"yon_eksik": YON_ALANI}),
    "kolon_insert": ({"kolon_blok": "insert"}, {"yon_eksik": YON_ALANI, "destekler_kiris_tarafi": UC_TUTUCU}),
    "minsert": ({"kolon_blok": "minsert"}, {"yon_eksik": YON_ALANI, "destekler_kiris_tarafi": UC_TUTUCU}),
    "minsert_don37": ({"kolon_blok": "minsert", "aci": 37.0},
                      {"AKS": EGIK_AKS, "yon_eksik": YON_ALANI, "destekler_kiris_tarafi": UC_TUTUCU}),
    "blok_donusum37": ({"sarma": "blok_donusum", "aci": 37.0, "oteleme": (5.0e4, -3.0e4)},
                       {"AKS": EGIK_AKS, "yon_eksik": YON_ALANI}),
    "blok_donusum_ayna": ({"sarma": "blok_donusum", "ayna": True, "aci": 90.0, "oteleme": (1000.0, 0.0)},
                          {"yon_eksik": YON_ALANI}),
    "minsert_blok": ({"kolon_blok": "minsert", "sarma": "blok"},
                     {"yon_eksik": YON_ALANI, "destekler_kiris_tarafi": UC_TUTUCU,
                      "kimlik_dogru": "known failure, see test_dogruluk_bulgular::"
                                      "test_blok_icindeki_minsert_hucreleri_ayirt_edilir"}),
}


def tolerans_cm(truth) -> float:
    C = 0.0
    for e in truth["elemanlar"]:
        for p in [e["merkez"]] + e.get("eksen", []):
            C = max(C, abs(p[0]), abs(p[1]))
    return 1e-6 + 4096 * ULP * C / truth["cizim_birimi_per_cm"]


def imza(sonuc, truth) -> dict:
    """Per truth id: categorical facts and local-frame geometry of the matched detection."""
    h = uretici.harita(truth)
    k = truth["cizim_birimi_per_cm"]
    out = {}
    for el in truth["elemanlar"]:
        r = sonuc["kayit"][el["id"]]
        if not r.get("eslesti"):
            out[el["id"]] = dict(tur=el["tur"], eslesti=False)
            continue
        f = dict(tur=el["tur"], eslesti=True, tespit_turu=r["tespit_turu"], sinif=r.get("sinif"),
                 etiket=r.get("etiket"), kimlik_dogru=r["kimlik_dogru"])
        if el["tur"] in ("KOLON", "PERDE"):
            f["merkez"] = h.geri(*r["merkez"])
            if "kisa_cm" in r:
                f["kisa_cm"], f["uzun_cm"] = r["kisa_cm"], r["uzun_cm"]
            if "yon_derece" in r:
                f["yon"] = h.aci_geri(r["yon_derece"])
        else:
            uc = sorted([h.geri(*r["p"]), h.geri(*r["q"])])
            f["uclar"] = uc
            f["yon"] = h.aci_geri(r["yon_derece"])
            if el["tur"] == "KIRIS":
                f["guven"] = r.get("guven")
                f["destekler_kiris_tarafi"] = r["destekler_kiris_tarafi"]
                f["destekler_dikey_tarafi"] = r["destekler_dikey_tarafi"]
                if "genislik_cm" in r:
                    f["genislik_cm"] = r["genislik_cm"]
        out[el["id"]] = f
    return dict(elemanlar=out, birim=sonuc["birim"], beklenen_birim=sonuc["beklenen_birim"],
                tol=tolerans_cm(truth), k=k)


def farklar(a, b, atla=None) -> list:
    """Differences between two signatures (a = reference). ``atla``: {type: reason}."""
    atla = atla or {}
    tol = max(a["tol"], b["tol"])
    out = []
    # A stop (the engine asks the user for the unit) is always allowed and is
    # counted separately; any other unit than the drawing's is a difference.
    if b["birim"] not in (b["beklenen_birim"], DURDU):
        out.append(("#birim", b["birim"], b["beklenen_birim"]))
    for eid, fa in a["elemanlar"].items():
        if fa["tur"] in atla:
            continue
        fb = b["elemanlar"].get(eid)
        for key in sorted(set(fa) | set(fb)):
            if key in atla:
                continue
            va, vb = fa.get(key), fb.get(key)
            if key == "yon" and (va is None or vb is None) and "yon_eksik" in atla:
                continue
            if key in ("merkez",):
                if va is None or vb is None or math.hypot(va[0] - vb[0], va[1] - vb[1]) > tol:
                    out.append((eid, key, va, vb))
            elif key == "uclar":
                if va is None or vb is None or _uc_farki(va, vb) > tol:
                    out.append((eid, key, va, vb))
            elif key in ("kisa_cm", "uzun_cm", "genislik_cm"):
                if va is None or vb is None or abs(va - vb) > tol:
                    out.append((eid, key, va, vb))
            elif key == "yon":
                if va is None or vb is None or aci_farki(va, vb) > 1e-6:
                    out.append((eid, key, va, vb))
            elif va != vb:
                out.append((eid, key, va, vb))
    return out


def _uc_farki(a, b):
    def d(p, q):
        return math.hypot(p[0] - q[0], p[1] - q[1])
    return min(max(d(a[0], b[0]), d(a[1], b[1])), max(d(a[0], b[1]), d(a[1], b[0])))


DURDU = "DURDU"


def varyant_calistir(plan, secenek, dizin, ad):
    """Draw and analyse one variant through the normal entry.

    If the engine stops for the unit (``BirimBelirsizHatasi``), the analysis is
    repeated with the drawing's unit confirmed, as a user would do in the
    application; the stop is kept in ``sonuc['birim']`` as ``DURDU``."""
    from pafta.birim import BirimBelirsizHatasi
    from testler.dogruluk.kosu import ciz_ve_analiz, analiz

    doc, truth = uretici.cizim_yaz(plan, secenek)
    durdu = False
    try:
        rapor = ciz_ve_analiz(doc, ad, dizin)
    except BirimBelirsizHatasi:
        durdu = True
        rapor = analiz(f"{dizin}/{ad}.dxf", dizin, birim_zorla=truth["birim"])
    sonuc = degerlendir(rapor, truth)
    if durdu:
        sonuc["birim"] = DURDU
    return truth, rapor, sonuc
