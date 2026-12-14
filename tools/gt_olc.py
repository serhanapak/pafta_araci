"""Score an SCA JSON report against a HUMAN ground-truth file (format ``sca-gt/1``).

    .venv/bin/python -m tools.gt_olc --rapor <report.json> --gt <gt.json> [--cikti <out.json>]

Format (docs/gt_formati.md): one JSON per analysed drawing::

    {"sema": "sca-gt/1",
     "pafta_sha256": "<source SHA-256>",
     "cizim_birimi_per_cm": 1.0,
     "isaretleyen": {"rol": "BAGIMSIZ_MUHENDIS", "anonim_kimlik": "M1"},
     "dogrulama_durumu": "INSAN_DOGRULADI" | "INSAN_ISARETLEDI_DOGRULANMADI",
     "motor_ciktisi_goruldu": false,
     "kaynak_turu": "INSAN",
     "elemanlar": [
        {"id": "K1", "tur": "KOLON", "merkez": [x, y], "kisa_cm": 30, "uzun_cm": 60},
        {"id": "P1", "tur": "PERDE", "merkez": [x, y], "kisa_cm": 25, "uzun_cm": 300},
        {"id": "B1", "tur": "KIRIS", "eksen": [[x0, y0], [x1, y1]], "genislik_cm": 25},
        {"id": "A1", "tur": "AKS", "eksen": [[x0, y0], [x1, y1]]}]}

Rules enforced in code, not by convention:
- a file whose ``kaynak_turu`` is not ``INSAN`` (e.g. the engine's own
  output copied as truth) is REFUSED;
- an unverified file is scored but every number is labelled
  ``DOGRULANMAMIS_REFERANS`` and never as accuracy;
- ``motor_ciktisi_goruldu`` is carried into the result (review bias).

Matching and gates are those of ``testler/dogruluk/eslestirici.py`` (fixed
before measurement). Two passes: every detection (``tum``) and decided
detections only (``kesin``: undecided beams and vertical elements removed).
Their difference is reported as undecided candidates (``belirsiz``), never as TP.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from testler.dogruluk import eslestirici as es  # noqa: E402

SEMA = "sca-gt/1"
DURUMLAR = ("INSAN_DOGRULADI", "INSAN_ISARETLEDI_DOGRULANMADI")


class GtReddi(ValueError):
    pass


def gt_dogrula(gt: dict) -> None:
    if gt.get("sema") != SEMA:
        raise GtReddi(f"sema must be {SEMA}")
    if gt.get("kaynak_turu") not in ("INSAN", "SENTETIK_URETICI"):
        raise GtReddi("ground truth must be marked by a human (kaynak_turu=INSAN) or come from the "
                      "independent synthetic generator (SENTETIK_URETICI); engine output is never truth")
    if gt["kaynak_turu"] == "SENTETIK_URETICI":
        if gt.get("dogrulama_durumu") != "SENTETIK":
            raise GtReddi("synthetic truth must say dogrulama_durumu=SENTETIK")
    elif gt.get("dogrulama_durumu") not in DURUMLAR:
        raise GtReddi(f"dogrulama_durumu must be one of {DURUMLAR}")
    if not isinstance(gt.get("motor_ciktisi_goruldu"), bool):
        raise GtReddi("motor_ciktisi_goruldu must be true or false")
    if not (gt.get("isaretleyen") or {}).get("rol"):
        raise GtReddi("isaretleyen.rol is required")
    k = gt.get("cizim_birimi_per_cm")
    if not (isinstance(k, (int, float)) and math.isfinite(k) and k > 0):
        raise GtReddi("cizim_birimi_per_cm must be a positive number")
    ids = set()
    for e in gt.get("elemanlar") or ():
        if e.get("tur") not in es.TURLER:
            raise GtReddi(f"unknown element type: {e.get('tur')}")
        if e.get("id") in ids or not e.get("id"):
            raise GtReddi(f"missing or duplicate id: {e.get('id')}")
        ids.add(e["id"])
        if e["tur"] in ("KOLON", "PERDE"):
            if not (e.get("merkez") and e.get("kisa_cm") and e.get("uzun_cm")):
                raise GtReddi(f"{e['id']}: merkez, kisa_cm, uzun_cm required")
        elif not e.get("eksen") or len(e["eksen"]) != 2:
            raise GtReddi(f"{e['id']}: eksen [[x0,y0],[x1,y1]] required")


def truth_kur(gt: dict) -> dict:
    """Human GT -> the truth record ``eslestirici.degerlendir`` reads."""
    el = []
    for e in gt["elemanlar"]:
        g = {"id": e["id"], "tur": e["tur"], "kaynak": [], "etiket": {"kod": e.get("etiket")}}
        if e["tur"] in ("KOLON", "PERDE"):
            g.update(merkez=tuple(map(float, e["merkez"])), kisa_cm=float(e["kisa_cm"]),
                     uzun_cm=float(e["uzun_cm"]), yon_derece=e.get("yon_derece"))
        else:
            (x0, y0), (x1, y1) = e["eksen"]
            g.update(eksen=((float(x0), float(y0)), (float(x1), float(y1))),
                     yon_derece=math.degrees(math.atan2(y1 - y0, x1 - x0)) % 180.0,
                     genislik_cm=e.get("genislik_cm"), baglanti={"bas": None, "son": None})
        el.append(g)
    return {"cizim_birimi_per_cm": float(gt["cizim_birimi_per_cm"]), "birim": gt.get("birim"), "elemanlar": el}


def _rapor_nesnesi(rapor: dict, yalniz_kesin: bool):
    r = copy.deepcopy(rapor)
    dikey = r.get("dikey_elemanlar") or []
    kiris = r.get("kiris_adaylari") or []
    if yalniz_kesin:
        dikey = [x for x in dikey if "BELIRSIZ" not in str(x.get("sinif"))]
        kiris = [a for a in kiris if a.get("guven") != "BELIRSIZ"]
    return SimpleNamespace(dikey_elemanlar=dikey, kiris_adaylari=kiris,
                           kaynak_akslar=r.get("kaynak_akslar") or [], birim=r.get("birim"))


def olc(rapor: dict, gt: dict) -> dict:
    gt_dogrula(gt)
    truth = truth_kur(gt)
    tum = es.degerlendir(_rapor_nesnesi(rapor, False), truth)
    kesin = es.degerlendir(_rapor_nesnesi(rapor, True), truth)
    sonuc = {}
    for t in es.TURLER:
        a, b = es.ozetle(tum["sayac"][t]), es.ozetle(kesin["sayac"][t])
        sonuc[t] = {
            "gt_adedi": sum(1 for e in truth["elemanlar"] if e["tur"] == t),
            "kesin": {k: b[k] for k in ("TP", "FP", "FN", "kesinlik", "duyarlilik", "F1")},
            "tum_adaylar": {k: a[k] for k in ("TP", "FP", "FN", "kesinlik", "duyarlilik", "F1")},
            "belirsiz_dogru_aday": a["TP"] - b["TP"],
            "belirsiz_yanlis_aday": a["FP"] - b["FP"],
            "konum_hatasi_cm": b["konum_hatasi_cm"],
            "boyut_hatasi_cm": b["boyut_hatasi_cm"],
        }
    dogrulanmis = gt["dogrulama_durumu"] == "INSAN_DOGRULADI"
    durum = {"INSAN_DOGRULADI": "INSAN_DOGRULADI", "SENTETIK": "SENTETIK_YALNIZ_URETICI_VARSAYIMLARI"}
    return {
        "referans_durumu": durum.get(gt["dogrulama_durumu"], "DOGRULANMAMIS_REFERANS"),
        "dogruluk_olarak_sunulabilir": dogrulanmis,
        "motor_ciktisi_goruldu": gt["motor_ciktisi_goruldu"],
        "isaretleyen_rolu": gt["isaretleyen"]["rol"],
        "esikler": es.ESIK,
        "turler": sonuc,
        "ek_yanlis_pozitif_siniflari": kesin.get("ek_fp"),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rapor", required=True, type=Path)
    ap.add_argument("--gt", required=True, type=Path)
    ap.add_argument("--cikti", type=Path)
    a = ap.parse_args(argv)
    try:
        s = olc(json.loads(a.rapor.read_text(encoding="utf-8")), json.loads(a.gt.read_text(encoding="utf-8")))
    except GtReddi as exc:
        print("GT REDDEDILDI:", exc, file=sys.stderr)
        return 2
    metin = json.dumps(s, ensure_ascii=False, indent=1, default=str)
    if a.cikti:
        a.cikti.write_text(metin, encoding="utf-8")
    print(metin)
    return 0


if __name__ == "__main__":
    sys.exit(main())
