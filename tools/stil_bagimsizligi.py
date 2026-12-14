"""Style-independence experiment: same synthetic building, different drawing style.

    .venv/bin/python -m tools.stil_bagimsizligi --output <new dir> [--tohum 0] [--adet 10]

Ground truth comes from ``testler/dogruluk/uretici.py`` (no SCA code). Each
style variant changes ONLY presentation, never geometry:

- ``renk``: every entity gets a random ACI colour (engine must ignore colour);
- ``tek_katman``: every entity on layer ``0`` (same pen for column, beam, wall, axis);
- ``etiketsiz``: every TEXT/MTEXT removed (geometry-only recognition);
- ``tek_katman_etiketsiz``: both (pure geometry);
- ``katman_<dil>``: layer names in EN/DE/FR/IT/SV office conventions;
- ``karistir``: drawing order shuffled (control).

Per variant and element type it pools TP/FP/FN, precision, recall, F1 with
``testler/dogruluk/eslestirici.py``. A drop against ``taban`` is a
style dependence, reported, never hidden. Numbers are SYNTHETIC.
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import shutil
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from testler.dogruluk import eslestirici as es  # noqa: E402
from testler.dogruluk import metamorfik as mm  # noqa: E402
from testler.dogruluk import uretici as ur  # noqa: E402

KATMAN_DILLERI = {
    "en": {"KOLON": "S-COLS", "KIRIS": "S-BEAM", "PERDE": "S-WALL-CONC", "AKS": "S-GRID", "YAZI": "S-ANNO"},
    "de": {"KOLON": "STUETZEN", "KIRIS": "UNTERZUEGE", "PERDE": "STB-WAENDE", "AKS": "ACHSEN", "YAZI": "TEXT"},
    "fr": {"KOLON": "POTEAUX", "KIRIS": "POUTRES", "PERDE": "VOILES", "AKS": "AXES", "YAZI": "TEXTE"},
    "it": {"KOLON": "PILASTRI", "KIRIS": "TRAVI", "PERDE": "SETTI", "AKS": "ALLINEAMENTI", "YAZI": "TESTI"},
    "sv": {"KOLON": "PELARE", "KIRIS": "BALK", "PERDE": "BETONGVAGG", "AKS": "MODULLINJER", "YAZI": "TEXT"},
}


def _varliklar(doc):
    for e in doc.modelspace():
        yield e
    for b in doc.blocks:
        if not b.name.startswith("*"):
            for e in b:
                yield e


def _renk(doc, rng):
    for e in _varliklar(doc):
        e.dxf.color = rng.randint(1, 255)


def _tek_katman(doc, _rng):
    for e in _varliklar(doc):
        e.dxf.layer = "0"


def _etiketsiz(doc, _rng):
    for blok in [doc.modelspace()] + [b for b in doc.blocks if not b.name.startswith("*")]:
        for e in [e for e in blok if e.dxftype() in ("TEXT", "MTEXT", "ATTRIB", "ATTDEF")]:
            blok.delete_entity(e)


SON_ISLEM = {
    "renk": [_renk],
    "tek_katman": [_tek_katman],
    "etiketsiz": [_etiketsiz],
    "tek_katman_etiketsiz": [_tek_katman, _etiketsiz],
}


def varyantlar():
    v = {"taban": ({}, []), "karistir": ({"karistir": 7}, [])}
    for ad, islem in SON_ISLEM.items():
        v[ad] = ({}, islem)
    for dil, katman in KATMAN_DILLERI.items():
        v[f"katman_{dil}"] = ({"katman": katman}, [])
    return v


def calistir(plan, secenek, islemler, dizin, ad, seed):
    asil = ur.cizim_yaz

    def sarili(p, s=None):
        doc, truth = asil(p, s)
        rng = random.Random(seed)
        for f in islemler:
            f(doc, rng)
        return doc, truth
    ur.cizim_yaz = sarili
    try:
        return mm.varyant_calistir(plan, secenek, dizin, ad)
    finally:
        ur.cizim_yaz = asil


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--tohum", type=int, default=0)
    ap.add_argument("--adet", type=int, default=10)
    args = ap.parse_args(argv)
    if args.output.exists() and any(args.output.iterdir()):
        ap.error("output directory must be new or empty")
    args.output.mkdir(parents=True, exist_ok=True)
    sonuc = collections.defaultdict(list)
    hata = collections.Counter()
    durdu = collections.Counter()
    for seed in range(args.tohum, args.tohum + args.adet):
        plan = ur.plan_kur(seed, duzenli=False)
        for ad, (secenek, islem) in varyantlar().items():
            try:
                _t, _r, s = calistir(plan, secenek, islem, args.output / f"c{seed}", ad, seed)
            except Exception as exc:  # recorded, never hidden
                hata[ad] += 1
                print("HATA", ad, seed, repr(exc)[:200])
                continue
            if s["birim"] == mm.DURDU:
                durdu[ad] += 1
            sonuc[ad].append(s)
        shutil.rmtree(args.output / f"c{seed}", ignore_errors=True)
    ozet = {"aciklama": "SYNTHETIC ONLY", "tohumlar": [args.tohum, args.tohum + args.adet - 1], "varyantlar": {}}
    for ad, liste in sonuc.items():
        m = es.topla(liste)
        ozet["varyantlar"][ad] = {"kosu": len(liste), "hata": hata[ad], "birim_durdu": durdu[ad], "metrik": m}
        satir = " ".join(f"{t}={m[t]['TP']}/{m[t]['FP']}/{m[t]['FN']}" for t in es.TURLER)
        print(f"{ad:24s} n={len(liste):3d} durdu={durdu[ad]:2d} hata={hata[ad]} {satir}")
    (args.output / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1, default=str),
                                           encoding="utf-8")


if __name__ == "__main__":
    main()
