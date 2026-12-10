"""Synthetic sheets with known drawings, to measure ``pafta.cizim_kume``; no customer data.

Run: .venv/bin/python -m tools.region_audit --count 500

A sheet holds several drawings (floor plans, detail groups, an elevation
with openings) placed in a row or grid with a known white band between them,
optionally inside a sheet frame with a title block. Each drawing may have
its own scale. Recovery means: every drawing lies in exactly one cluster and
no cluster holds two drawings. Synthetic recovery is not accuracy on real
sheets.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter

import ezdxf

from pafta.cizim_kume import HUCRE_YAZI_KATSAYISI, cizim_kumelerini_bul

YAZI = 12.0   # text height in paper-like units; the drawing unit is arbitrary


def _kutu(msp, x, y, w, h, layer):
    msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, dxfattribs={"layer": layer})


def _plan(msp, rng, x0, y0, s, kod="S", baslik="ZEMIN KAT KALIP PLANI", kirisler_iki_yonde=False):
    """Column grid with beams, axes, labels and a title; returns (box, probe points, labelled columns)."""
    nx, ny = rng.randint(3, 6), rng.randint(2, 4)
    ax, ay = rng.choice((400, 500, 600)) / s, rng.choice((400, 500)) / s
    a, b = rng.choice(((30, 60), (40, 40), (25, 50), (50, 50)))
    noktalar = []
    for i in range(nx):
        msp.add_line((x0 + i * ax, y0 - 150 / s), (x0 + i * ax, y0 + (ny - 1) * ay + 150 / s), dxfattribs={"layer": "AKS"})
        for j in range(ny):
            cx, cy = x0 + i * ax, y0 + j * ay
            _kutu(msp, cx - a / (2 * s), cy - b / (2 * s), a / s, b / s, "KOLON")
            msp.add_text(f"{kod}{i * ny + j + 1} {a}/{b}", dxfattribs={"insert": (cx + (a / 2 + 8) / s, cy + 6 / s), "height": YAZI, "layer": "YAZI"})
            noktalar.append((cx, cy))
            if i + 1 < nx:
                for d in (-12.5, 12.5):
                    msp.add_line((cx + a / (2 * s), cy + d / s), (cx + ax - a / (2 * s), cy + d / s), dxfattribs={"layer": "KIRIS"})
            if j + 1 < ny and kirisler_iki_yonde:
                for d in (-12.5, 12.5):
                    msp.add_line((cx + d / s, cy + b / (2 * s)), (cx + d / s, cy + ay - b / (2 * s)), dxfattribs={"layer": "KIRIS"})
    for j in range(ny):
        msp.add_line((x0 - 150 / s, y0 + j * ay), (x0 + (nx - 1) * ax + 150 / s, y0 + j * ay), dxfattribs={"layer": "AKS"})
    msp.add_text(baslik, dxfattribs={"insert": (x0, y0 - 150 / s - 3.5 * YAZI), "height": 2 * YAZI, "layer": "BASLIK"})
    kutu = (x0 - 150 / s, y0 - 150 / s - 3.5 * YAZI, x0 + max((nx - 1) * ax + 150 / s, 2 * YAZI * 0.6 * len(baslik)), y0 + (ny - 1) * ay + 150 / s)
    return kutu, noktalar


def _detaylar(msp, rng, x0, y0, s, kod="D"):
    n = rng.randint(3, 6)
    noktalar = []
    adim = max(260 / s, 14 * YAZI)
    for i in range(n):
        a, b = rng.choice(((30, 60), (40, 80), (50, 50)))
        x = x0 + i * adim
        _kutu(msp, x, y0, a / s, b / s, "DETAY_KOLON")
        _kutu(msp, x + 4 / s, y0 + 4 / s, (a - 8) / s, (b - 8) / s, "ETRIYE")
        msp.add_text(f"{kod}{i + 1} {a}/{b}", dxfattribs={"insert": (x, y0 - 1.6 * YAZI), "height": YAZI, "layer": "YAZI"})
        noktalar.append((x + a / (2 * s), y0 + b / (2 * s)))
    msp.add_text("KOLON DETAYLARI", dxfattribs={"insert": (x0, y0 - 5 * YAZI), "height": 2 * YAZI, "layer": "BASLIK"})
    return (x0, y0 - 5 * YAZI, x0 + max((n - 1) * adim + 80 / s, 2 * YAZI * 0.6 * 15), y0 + 80 / s), noktalar


def _gorunus(msp, rng, x0, y0, s):
    en, boy = rng.randint(900, 1500) / s, rng.randint(600, 900) / s
    _kutu(msp, x0, y0, en, boy, "DUVAR")
    noktalar = []
    n = rng.randint(3, 6)
    for i in range(n):
        w, h = rng.choice(((90, 80), (130, 150), (100, 210)))
        x = x0 + (i + 0.5) * en / (n + 0.5)
        _kutu(msp, x, y0 + boy * 0.3, w / s, h / s, "CAM")
        msp.add_text(f"P{rng.randint(1, 3)} {w}/{h}", dxfattribs={"insert": (x, y0 + boy * 0.3 + h / s + 4 / s), "height": YAZI, "layer": "YAZI"})
        noktalar.append((x + w / (2 * s), y0 + boy * 0.3 + h / (2 * s)))
    msp.add_text("ON GORUNUS", dxfattribs={"insert": (x0, y0 - 3.5 * YAZI), "height": 2 * YAZI, "layer": "BASLIK"})
    return (x0, y0 - 3.5 * YAZI, x0 + en, y0 + boy), noktalar


def sahne(seed: int, bosluk_hucre: float | None = None, bolmeli: bool = False):
    """Returns (doc, drawings); a drawing is dict(tur, olcek, kutu, noktalar)."""
    rng = random.Random(seed)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    hucre = HUCRE_YAZI_KATSAYISI * YAZI
    bosluk = (bosluk_hucre if bosluk_hucre is not None else rng.choice((2.5, 3, 4, 6, 10))) * hucre
    turler = ["plan"] + [rng.choice(("plan", "detay", "gorunus")) for _ in range(rng.randint(1, 5))]
    rng.shuffle(turler)
    cizimler = []
    x, y, satir_yuksekligi = 0.0, 0.0, 0.0
    for i, tur in enumerate(turler):
        s = rng.choice((1.0, 2.0, 0.5, 2.5)) if tur != "plan" else rng.choice((1.0, 2.0))
        uret = {"plan": _plan, "detay": _detaylar, "gorunus": _gorunus}[tur]
        deneme = ezdxf.new("R2010")
        kutu, _n = uret(deneme.modelspace(), random.Random(f"{seed}-{i}"), 0.0, 0.0, s)
        dx, dy = x - kutu[0], y - kutu[1]
        kutu, noktalar = uret(msp, random.Random(f"{seed}-{i}"), dx, dy, s)
        cizimler.append(dict(tur=tur, olcek=s, kutu=kutu, noktalar=noktalar))
        satir_yuksekligi = max(satir_yuksekligi, kutu[3] - kutu[1])
        x = kutu[2] + bosluk
        if i % 3 == 2:
            x, y, satir_yuksekligi = 0.0, y + satir_yuksekligi + bosluk, 0.0
    cerceve = rng.random() < 0.6
    if cerceve:
        x0 = min(c["kutu"][0] for c in cizimler) - bosluk
        y0 = min(c["kutu"][1] for c in cizimler) - bosluk
        x1 = max(c["kutu"][2] for c in cizimler) + bosluk
        y1 = max(c["kutu"][3] for c in cizimler) + bosluk
        _kutu(msp, x0, y0, x1 - x0, y1 - y0, "CERCEVE")
        _kutu(msp, x0 - YAZI, y0 - YAZI, x1 - x0 + 2 * YAZI, y1 - y0 + 2 * YAZI, "CERCEVE")
    if bolmeli:
        # Sheet-wide panel dividers and ground lines that run past the
        # drawings and touch them, as on a full-size sheet.
        uzun = 40 * hucre
        x0 = min(c["kutu"][0] for c in cizimler) - uzun
        x1 = max(c["kutu"][2] for c in cizimler) + uzun
        y0 = min(c["kutu"][1] for c in cizimler) - uzun
        y1 = max(c["kutu"][3] for c in cizimler) + uzun
        for c in cizimler:
            for yy in (c["kutu"][1], c["kutu"][3]):
                msp.add_line((x0, yy), (x1, yy), dxfattribs={"layer": "BOLME"})
            for d in (0.0, YAZI):   # double divider line
                msp.add_line((c["kutu"][2] + bosluk / 2 + d, y0), (c["kutu"][2] + bosluk / 2 + d, y1), dxfattribs={"layer": "BOLME"})
    return doc, cizimler, dict(bosluk_hucre=bosluk / hucre, cerceve=cerceve, adet=len(cizimler))


def degerlendir(doc, cizimler):
    sonuc = cizim_kumelerini_bul(doc)
    kumeler = []
    for c in cizimler:
        kumeler.append({sonuc.kume_no(x, y) for x, y in c["noktalar"]})
    bolunmus = sum(1 for k in kumeler if len(k) != 1 or None in k)
    bolunmus_detay = sum(1 for k, c in zip(kumeler, cizimler) if (len(k) != 1 or None in k) and c["tur"] == "detay")
    tekil = [next(iter(k)) for k in kumeler if len(k) == 1 and None not in k]
    birlesmis = len(tekil) - len(set(tekil))
    return dict(kume_sayisi=len(sonuc.kumeler), cerceve_sayisi=len(sonuc.cerceveler), bolunmus=bolunmus, bolunmus_detay=bolunmus_detay, birlesmis=birlesmis), sonuc


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--count", type=int, default=500)
    parser.add_argument("--gap", type=float, action="append", help="white band in cells; repeatable")
    parser.add_argument("--dividers", action="store_true", help="add panel dividers and ground lines touching the drawings")
    args = parser.parse_args()
    for bosluk in (args.gap or [None]):
        say = Counter()
        for seed in range(args.count):
            doc, cizimler, p = sahne(seed, bosluk, args.dividers)
            r, _s = degerlendir(doc, cizimler)
            say["tam"] += r["bolunmus"] == 0 and r["birlesmis"] == 0
            say["plan_gorunus_tam"] += r["bolunmus"] == r["bolunmus_detay"] and r["birlesmis"] == 0
            say["bolunmus_cizim"] += r["bolunmus"]
            say["bolunmus_detay_grubu"] += r["bolunmus_detay"]
            say["birlesmis_cizim"] += r["birlesmis"]
            say["cizim"] += len(cizimler)
            say["cerceve_var"] += p["cerceve"]
            say["cerceve_bulunan"] += min(r["cerceve_sayisi"], 1) if p["cerceve"] else 0
            say["cerceve_yanlis"] += r["cerceve_sayisi"] if not p["cerceve"] else 0
        print(json.dumps(dict(bosluk_hucre=bosluk or "karisik", sahne=args.count, **say)))


if __name__ == "__main__":
    main()
