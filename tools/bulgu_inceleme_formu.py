"""Review form for the consistency findings of one report (independent validation).

    python -m tools.bulgu_inceleme_formu form   <rapor.json> <form.csv>
    python -m tools.bulgu_inceleme_formu puanla <form.csv> [<form2.csv> ...]

``form`` writes one CSV row for every item the program reported in the four consistency
checks, with the handles and the place to look at in the drawing and three EMPTY columns
the reviewer fills in:

    karar     DOGRU | YANLIS | BELIRSIZ
    inceleyen initials (two reviewers fill in two copies; they are compared by ``puanla``)
    aciklama  free text

Item kinds: ORTUSME (a group of overlapping vertical outlines), KUME_TEKRARI (a class of
drawing groups reported as copies), KUME_AYRIMI (a gap between two drawing groups),
ETIKET (a section label that does not agree with the drawn section), KIRIS_PERDE (a beam
end on a wall outline).

The form measures only one side: of the items the program reported, how many a reviewer
confirms. What the program MISSED is not on the form; the reviewer lists those separately
and BEFORE opening the form (docs/dogrulama/bulgu_inceleme_protokolu.md). ``puanla``
therefore prints counts, never an accuracy figure, and says how many rows are undecided.

The report is read only. The form contains handles, coordinates and label texts of the
drawing: treat it as private as the drawing itself.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

SUTUNLAR = ["kimlik", "tur", "program_ne_dedi", "handlelar", "bakilacak_yer", "ayrinti", "karar", "inceleyen", "aciklama"]
KARARLAR = ("DOGRU", "YANLIS", "BELIRSIZ")


def _yer(nokta):
    return "" if not nokta else f"{float(nokta[0]):.2f}, {float(nokta[1]):.2f}"


def satirlar(rapor: dict) -> list[dict]:
    """Rows of the form, in a fixed order (stable ids for the same report)."""
    cikti = []

    def ekle(tur, ne, handlelar, yer, ayrinti):
        cikti.append({"kimlik": f"{tur}-{sum(s['tur'] == tur for s in cikti) + 1:03d}", "tur": tur,
                      "program_ne_dedi": ne, "handlelar": " ".join(str(h) for h in handlelar if h),
                      "bakilacak_yer": _yer(yer), "ayrinti": ayrinti, "karar": "", "inceleyen": "", "aciklama": ""})

    ortusme = rapor.get("dikey_ortusme_denetimi") or {}
    for grup in ortusme.get("gruplar") or []:
        uyeler = grup.get("elemanlar") or []
        siniflar = {k: v for k, v in (grup.get("sinif_sayilari") or {}).items() if v}
        ekle("ORTUSME", f"{len(uyeler)} outlines share area; at least {grup.get('ayri_eleman_en_az')} separate element(s)",
             [u.get("handle") for u in uyeler], uyeler[0].get("merkez") if uyeler else None,
             json.dumps(siniflar, ensure_ascii=False, sort_keys=True))

    kume = rapor.get("dikey_kume_denetimi") or {}
    kumeler = {k.get("kume"): k for k in kume.get("kumeler") or []}
    for sinif in kume.get("tekrar_siniflari") or []:
        uyeler = [kumeler.get(no, {}) for no in sinif.get("kumeler") or []]
        ekle("KUME_TEKRARI", f"groups {sinif.get('kumeler')} are copies of one layout",
             [(u.get("handlelar") or [""])[0] for u in uyeler], uyeler[0].get("agirlik_merkezi") if uyeler else None,
             "; ".join(f"group {u.get('kume')}: {u.get('eleman_adedi')} elements at {_yer(u.get('agirlik_merkezi'))}" for u in uyeler))
    for karar in kume.get("kararlar") or []:
        ekle("KUME_AYRIMI", f"gap {karar.get('bosluk'):.6g} = {karar.get('oran'):.3g} x the spacing: two separate drawings",
             karar.get("uc_handlelari") or [], None,
             f"places {karar.get('yer_a')} / {karar.get('yer_b')}, spacing {karar.get('aralik_a')} / {karar.get('aralik_b')}")

    for u in (rapor.get("kesit_etiketi_denetimi") or {}).get("uyusmazliklar") or []:
        ekle("ETIKET", f"label {u.get('etiket_metni')!r} written {u.get('yazilan_olculer')} drawn {u.get('cizilen_olculer_ham')} ({u.get('tur')})",
             [u.get("handle"), u.get("etiket_handle")], u.get("merkez"),
             f"confidence {u.get('guven')}; {' '.join(u.get('gerekce') or [])}")

    for aday in rapor.get("kiris_adaylari") or []:
        uc = ((aday.get("kanitlar") or {}).get("uc_destegi") or {})
        for temas in uc.get("perde_kontur_temas_adaylari") or []:
            ekle("KIRIS_PERDE", "the beam axis ends on this wall outline (geometric contact, not a support)",
                 [aday.get("kaynak_handle")] + list(temas.get("carrier_source_handles") or []),
                 temas.get("endpoint_wcs_raw"), f"end {temas.get('beam_axis_endpoint', '')}, layer {temas.get('carrier_layer', '')}")
    return cikti


def form_yaz(rapor_yolu, form_yolu) -> int:
    rapor = json.loads(Path(rapor_yolu).read_text(encoding="utf-8"))
    hedef = Path(form_yolu)
    if hedef.exists():
        raise SystemExit(f"{hedef} exists; a filled-in form is never overwritten")
    kayitlar = satirlar(rapor)
    with hedef.open("w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=SUTUNLAR)
        yazici.writeheader()
        yazici.writerows(kayitlar)
    return len(kayitlar)


def puanla(form_yollari) -> dict:
    """Counts per kind; for two or more forms of the same report also the agreement."""
    formlar = []
    for yol in form_yollari:
        with Path(yol).open(encoding="utf-8-sig", newline="") as f:
            formlar.append({s["kimlik"]: s for s in csv.DictReader(f)})
    sonuc = {"form": len(formlar), "tur": {}, "gecersiz_karar": [], "inceleyenler_arasi": None}
    for kimlik, satir in formlar[0].items():
        karar = (satir.get("karar") or "").strip().upper()
        if karar and karar not in KARARLAR:
            sonuc["gecersiz_karar"].append(kimlik)
            karar = ""
        sayac = sonuc["tur"].setdefault(satir["tur"], Counter())
        sayac[karar or "BOS"] += 1
    sonuc["tur"] = {t: dict(c) for t, c in sorted(sonuc["tur"].items())}
    if len(formlar) > 1:
        ortak = [k for k in formlar[0] if all(k in f and (f[k].get("karar") or "").strip() for f in formlar)]
        ayni = sum(len({(f[k]["karar"]).strip().upper() for f in formlar}) == 1 for k in ortak)
        sonuc["inceleyenler_arasi"] = {"ikisi_de_karar_verdi": len(ortak), "ayni_karar": ayni,
                                       "farkli": sorted(k for k in ortak if len({(f[k]["karar"]).strip().upper() for f in formlar}) > 1)}
    return sonuc


def main(argv=None) -> int:
    arg = list(sys.argv[1:] if argv is None else argv)
    if len(arg) == 3 and arg[0] == "form":
        print(f"{form_yaz(arg[1], arg[2])} rows written")
        return 0
    if len(arg) >= 2 and arg[0] == "puanla":
        sonuc = puanla(arg[1:])
        print(json.dumps(sonuc, ensure_ascii=False, indent=1))
        bos = sum(c.get("BOS", 0) for c in sonuc["tur"].values())
        print(f"undecided rows: {bos}. These are counts of confirmed program findings only; "
              "missed items are not on this form and no accuracy figure follows from it.")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
