"""Targeted synthetic risk families for the label-scale suggestion; no customer data.

Run: .venv/bin/python -m tools.scale_risk_audit --count 1000 [--engine name=path/to/etiket_olcek.py ...]

The product module is always measured as ``urun``; ``--engine`` adds older or
experimental copies of ``pafta/etiket_olcek.py`` on the same drawings. Each
family states its truth by construction: ``dogru`` is the plan scale when a
suggestion is acceptable, ``None`` when the only acceptable answer is a stop.
A suggestion of anything else is counted as WRONG. Shapes are axis-aligned so
that module versions which do not read rotated shapes can take part.

Synthetic agreement is not evidence about real drawings.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import random
import sys
from collections import Counter
from multiprocessing import Pool

import ezdxf

STD = (1.0, 2.0, 2.5, 5.0, 100.0)   # all in STANDART_OLCEKLER
STD2 = {1.0: (2.0, 2.5, 5.0), 2.0: (1.0, 5.0, 2.5), 2.5: (1.0, 5.0), 5.0: (1.0, 2.5, 10.0), 100.0: (200.0, 50.0, 25.0)}
DISI = (1.3, 0.6, 3.3)             # multipliers that leave every standard scale by more than the 2 % tolerance
BOY = ((30, 60), (40, 80), (25, 50), (50, 50), (30, 90), (40, 60), (35, 70), (60, 60))
def kutu(msp, x, y, w, h, layer):
    msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, dxfattribs={"layer": layer})
def grup(msp, rng, n, s, layer, x0, y0, kod, boylar=BOY, etiketli=True):
    for i in range(n):
        a, b = rng.choice(boylar); x, y = x0 + (i % 8) * 600.0 / s, y0 + (i // 8) * 600.0 / s
        kutu(msp, x, y, a / s, b / s, layer)
        if etiketli: msp.add_text(f"{kod}{i+1} {a}/{b}", dxfattribs={"insert": (x + (a + 12) / s, y + b / (2 * s)), "height": 10 / s})
def uret(aile, seed):
    rng = random.Random(f"{aile}-{seed}"); doc = ezdxf.new("R2010"); msp = doc.modelspace()
    s1 = rng.choice(STD); s2 = rng.choice([v for v in STD2[s1]]); p = {}
    uzak = 200000.0 / s1
    if aile == "detay_cok":           # details outnumber the plan; truth = plan scale
        n = rng.randint(5, 15); k = rng.choice((1.5, 2, 3, 4, 6, 8)); m = int(n * k); ayni = rng.random() < 0.5
        grup(msp, rng, n, s1, "KOLON", 0, 0, "S"); grup(msp, rng, m, s2, "KOLON" if ayni else "DETAY_KOLON", uzak, 0, "D")
        p = dict(n=n, m=m, k=k, ayni_katman=ayni); dogru, dur = s1, True
    elif aile == "esik":              # second independent plan at a share of the first; truth unknown -> stop
        n = rng.randint(20, 60); r = rng.choice((0.1, 0.15, 0.2, 0.24, 0.26, 0.3, 0.5, 0.8, 1.0)); m = max(5, round(n * r)); ayni = rng.random() < 0.5
        grup(msp, rng, n, s1, "KOLON", 0, 0, "S"); grup(msp, rng, m, s2, "KOLON" if ayni else "KOLON2", uzak, 0, "Z")
        p = dict(n=n, m=m, oran=r, ayni_katman=ayni); dogru, dur = None, True
    elif aile == "katman_disi_plan":  # plan drawn at a nonstandard scale on its own layer, details standard
        n = rng.randint(8, 30); m = rng.randint(5, 10); sx = s1 * rng.choice(DISI)
        grup(msp, rng, n, sx, "TASIYICI", 0, 0, "S"); grup(msp, rng, m, s1, "KOLON_DETAY", uzak, 0, "D")
        p = dict(n=n, m=m, plan_olcegi=sx); dogru, dur = None, True
    elif aile == "pencere":           # plan + window tags; truth = plan scale
        n = rng.randint(8, 30); m = rng.randint(5, 12); ayni = rng.random() < 0.5; tam = rng.random() < 0.5
        grup(msp, rng, n, s1, "KOLON", 0, 0, "S")
        w, h = ((90, 80) if tam else (80, 70))
        for i in range(m):
            x = uzak + i * 500.0 / s1; kutu(msp, x, 0, w / s1, h / s1, "KOLON" if ayni else "CAM")
            msp.add_text("P9 90/80", dxfattribs={"insert": (x, (h + 15) / s1), "height": 10 / s1})
        p = dict(n=n, m=m, ayni_katman=ayni, tam_olcu=tam); dogru, dur = s1, False
    elif aile == "yalniz_pencere":    # no structural plan at all; any suggestion names a window layer as columns
        m = rng.randint(5, 20); tam = rng.random() < 0.5; w, h = ((90, 80) if tam else (80, 70))
        for i in range(m):
            x = i * 500.0 / s1; kutu(msp, x, 0, w / s1, h / s1, "CAM")
            msp.add_text(rng.choice(("P9 90/80", "P9 90/80", "K2 90/80")), dxfattribs={"insert": (x, (h + 15) / s1), "height": 10 / s1})
        p = dict(m=m, tam_olcu=tam); dogru, dur = None, True
    elif aile == "pencere_cok_tip":   # no structural plan; every opening has its own type code and exact size
        m = rng.randint(5, 12)
        for i in range(m):
            w, h = rng.choice(((90, 80), (130, 150), (180, 260), (70, 45), (200, 260), (90, 210), (100, 220)))
            x = i * 900.0 / s1; kutu(msp, x, 0, w / s1, h / s1, "CAM")
            msp.add_text(f"P{i+1} {w}/{h}", dxfattribs={"insert": (x, (h + 15) / s1), "height": 10 / s1})
        p = dict(m=m); dogru, dur = None, True
    elif aile == "cok_katli_plan":    # the same plan repeated for several floors: codes repeat across floors; truth = plan scale
        n = rng.randint(6, 20); kat = rng.randint(2, 5)
        for kk in range(kat):
            r2 = random.Random(f"kat-{seed}")
            grup(msp, r2, n, s1, "KOLON", 0, kk * 30000.0 / s1, "S")
        p = dict(n=n, kat=kat); dogru, dur = s1, False
    elif aile == "minik_etiket":      # plan at a nonstandard scale whose labels are 1/60 of the column side; details standard
        n = rng.randint(8, 30); m = rng.randint(5, 10); sx = s1 * rng.choice(DISI)
        for i in range(n):
            a_, b_ = rng.choice(BOY); x = i * 600.0 / sx; kutu(msp, x, 0, a_ / sx, b_ / sx, "KOLON")
            msp.add_text(f"S{i+1} {a_}/{b_}", dxfattribs={"insert": (x + (a_ + 12) / sx, b_ / (2 * sx)), "height": b_ / 60.0 / sx})
        grup(msp, rng, m, s1, "KOLON", uzak, 0, "D")
        p = dict(n=n, m=m); dogru, dur = None, True
    elif aile == "kodsuz_plan":       # columns labelled with the bare size only; truth = plan scale
        n = rng.randint(6, 30)
        for i in range(n):
            a_, b_ = rng.choice(BOY); x = i * 600.0 / s1; kutu(msp, x, 0, a_ / s1, b_ / s1, "KOLON")
            msp.add_text(f"{a_}/{b_}", dxfattribs={"insert": (x + (a_ + 12) / s1, b_ / (2 * s1)), "height": 10 / s1})
        p = dict(n=n); dogru, dur = s1, False
    elif aile == "ortak_etiket":      # real plan whose columns share a few type labels vs individually labelled details
        n = rng.randint(10, 24); t = rng.randint(1, 3); m = rng.randint(5, 9); sx = s1 * rng.choice(DISI)
        std_plan = rng.random() < 0.5; sp = s1 if std_plan else sx
        a, b = rng.choice(BOY)
        for j in range(t):            # t clusters, each with one label and several columns around it
            adet = n // t; lx, ly = j * 4000.0 / sp, 0.0
            msp.add_text(f"S{j+1} {a}/{b}", dxfattribs={"insert": (lx, ly), "height": 10 / sp})
            for i in range(adet):
                kutu(msp, lx + ((i % 4) - 2) * 110.0 / sp, ly + ((i // 4) + 0.3) * 110.0 / sp, a / sp, b / sp, "KOLON")
        grup(msp, rng, m, s2 if std_plan else s1, "KOLON", uzak, 0, "D")
        p = dict(n=n, etiket=t, m=m, plan_standart=std_plan); dogru, dur = (s1 if std_plan else None), True
    elif aile in ("komsu_etiket", "komsu_etiket_stddisi", "pencere_cok_tip", "cok_katli_plan", "kodsuz_plan", "minik_etiket"):  # second-scale columns (twice the scale) next to labels that fit them at the plan scale
        n = rng.randint(10, 30); m = rng.randint(5, 10)
        s1 = rng.choice((1.0, 2.5, 5.0, 100.0)) if aile == "komsu_etiket" else 2.0; uzak = 200000.0 / s1; grup(msp, rng, n, s1, "KOLON", 0, 0, "S"); sx = s1 * 2.0
        for i in range(m):
            a, b = rng.choice(((30, 60), (25, 50), (40, 80))); x = uzak + i * 700.0 / s1
            kutu(msp, x, 0, a / sx, b / sx, "KOLON")
            msp.add_text(f"Z{i+1} {a}/{b}", dxfattribs={"insert": (x + (a + 12) / sx, b / (2 * sx)), "height": 10 / sx})
            msp.add_text(f"K{i+1} {a//2 if a%2==0 else a}/{b//2}", dxfattribs={"insert": (x + (a + 60) / sx, b / (2 * sx)), "height": 10 / sx})
        p = dict(n=n, m=m); dogru, dur = None, True
    return doc, p, dogru, dur
AILELER = ("detay_cok", "esik", "katman_disi_plan", "pencere", "yalniz_pencere", "ortak_etiket", "komsu_etiket",
           "komsu_etiket_stddisi", "pencere_cok_tip", "cok_katli_plan", "kodsuz_plan", "minik_etiket")
_MOTORLAR = {}


def _yukle(motorlar):
    from pafta import etiket_olcek
    _MOTORLAR["urun"] = etiket_olcek
    for ad, yol in motorlar:
        spec = importlib.util.spec_from_file_location("risk_motor_" + ad, yol)
        modul = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = modul
        spec.loader.exec_module(modul)
        _MOTORLAR[ad] = modul


def _bir(arg):
    aile, seed = arg
    doc, p, dogru, _dur = uret(aile, seed)
    out = {"aile": aile, "seed": seed, "p": p}
    for ad, modul in _MOTORLAR.items():
        r = modul.etiket_olcek_onerisi(doc)
        if r.durum != "ONERI":
            sinif = "CONFLICT" if r.durum == "CELISKILI" else "INSUFFICIENT"
        elif dogru is not None and abs(r.cm_per_birim - dogru) < 1e-9 * dogru:
            sinif = "CORRECT"
        else:
            sinif = "WRONG"
        out[ad] = [sinif, r.cm_per_birim, r.kolon_katmani]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--engine", action="append", default=[], help="name=path of another etiket_olcek.py")
    parser.add_argument("--family", action="append", default=[])
    parser.add_argument("--output", help="optional JSON lines file (must not exist)")
    args = parser.parse_args()
    motorlar = [tuple(m.split("=", 1)) for m in args.engine]
    aileler = args.family or AILELER
    with Pool(4, initializer=_yukle, initargs=(motorlar,)) as pool:
        rows = list(pool.imap(_bir, [(a, s) for a in aileler for s in range(args.count)], chunksize=20))
    if args.output:
        with open(args.output, "x", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row) + "\n")
    adlar = ["urun"] + [ad for ad, _ in motorlar]
    ozet = {a: {ad: dict(Counter(r[ad][0] for r in rows if r["aile"] == a)) for ad in adlar} for a in aileler}
    print(json.dumps(ozet, indent=1))
    return ozet


if __name__ == "__main__":
    main()
