"""Demo floor plans with a known answer (ground truth), for demos and regression.

Four drafting conventions of the target region, one formwork plan each:
  TR  Turkish office, cm, KOLON / KIRIS / PERDE, labels "S1 40/40", "K101 30/60"
  IT  Italian office, cm, PILASTRI / TRAVI / SETTI, labels "P1 40x40", "T101 30x60"
  ES  Spanish office, m,  PILARES / VIGAS / MUROS-HA, labels "P1 40x40", "V-101 30x60"
  SV  Swedish office, mm, PELARE / BALK / K-BETONGVAGG, labels "P1 400x400", "B101 300x600"

The drawings are made by this script, so the expected counts are known by
construction (gt.json). They show what the program does on clean, consistent
drafting; they are NOT evidence of accuracy on real sheets, which is measured
only on hand-checked real drawings (docs/teknik_denetim_20261206.md §25-§28).

Usage: python ornek_pafta/demo/uret.py   (writes the .dxf files and gt.json here)
"""
from __future__ import annotations

import json
from pathlib import Path

import ezdxf

KLASOR = Path(__file__).resolve().parent

# Plan geometry in cm: 4 x 3 bays.
AKS_X = [0, 500, 950, 1450, 1900]
AKS_Y = [0, 450, 900, 1350]
KOLON = 40          # square columns
PERDE_KALINLIK = 25
PERDE_BOY = 300
KIRIS_EN = 30
KIRIS_YUKSEKLIK = 60

# Two walls replace the columns at these grid points (stair core edges).
PERDE_NOKTALARI = {(1, 1): "x", (3, 2): "y"}

STILLER = {
    "TR": dict(birim="cm", insunits=5, olcek=1.0,
               kolon="KOLON", kiris="KIRIS", perde="PERDE", aks="AKS", yazi="YAZI",
               kolon_etiket="S{n} {a}/{b}", kiris_etiket="K{n} {a}/{b}", perde_etiket="P{n} {a}/{b}",
               baslik="NORMAL KAT KALIP PLANI  1/50"),
    "IT": dict(birim="cm", insunits=5, olcek=1.0,
               kolon="PILASTRI", kiris="TRAVI", perde="SETTI", aks="ASSI", yazi="TESTI",
               kolon_etiket="P{n} {a}x{b}", kiris_etiket="T{n} {a}x{b}", perde_etiket="S{n} {a}x{b}",
               baslik="PIANTA CARPENTERIA PIANO TIPO  1:50"),
    "ES": dict(birim="m", insunits=6, olcek=0.01,
               kolon="PILARES", kiris="VIGAS", perde="MUROS-HA", aks="EJES", yazi="TEXTOS",
               kolon_etiket="P{n} {a}x{b}", kiris_etiket="V-{n} {a}x{b}", perde_etiket="M{n} {a}x{b}",
               baslik="PLANTA DE ESTRUCTURA FORJADO TIPO  E 1:50"),
    "SV": dict(birim="mm", insunits=4, olcek=10.0,
               kolon="PELARE", kiris="BALK", perde="K-BETONGVAGG", aks="AXLAR", yazi="TEXT",
               kolon_etiket="P{n} {a}x{b}", kiris_etiket="B{n} {a}x{b}", perde_etiket="V{n} {a}x{b}",
               baslik="PLAN BJALKLAG PLAN 2  1:50"),
}


def _boyut(stil, cm):
    """Section size written in the label's own unit (mm in Sweden)."""
    deger = cm * (10 if stil["birim"] == "mm" else 1)
    return int(round(deger))


def _dikdortgen(msp, x0, y0, x1, y1, katman, k):
    msp.add_lwpolyline([(x0 * k, y0 * k), (x1 * k, y0 * k), (x1 * k, y1 * k), (x0 * k, y1 * k)],
                       close=True, dxfattribs={"layer": katman})


def _yazi(msp, metin, x, y, k, katman, aci=0.0, yukseklik=12.0):
    msp.add_text(metin, height=yukseklik * k,
                 dxfattribs={"layer": katman, "rotation": aci, "insert": (x * k, y * k)})


def pafta(kod: str, klasor: Path = KLASOR) -> dict:
    stil = STILLER[kod]
    k = stil["olcek"]
    doc = ezdxf.new("R2013")
    doc.header["$INSUNITS"] = stil["insunits"]
    for ad in (stil["kolon"], stil["kiris"], stil["perde"], stil["aks"], stil["yazi"]):
        doc.layers.add(ad)
    msp = doc.modelspace()
    yarim = KOLON / 2

    # Grid axes with bubbles' text.
    for i, x in enumerate(AKS_X):
        msp.add_line((x * k, -150 * k), (x * k, (AKS_Y[-1] + 150) * k), dxfattribs={"layer": stil["aks"]})
        _yazi(msp, str(i + 1), x - 6, -200, k, stil["aks"], yukseklik=20)
    for j, y in enumerate(AKS_Y):
        msp.add_line((-150 * k, y * k), ((AKS_X[-1] + 150) * k, y * k), dxfattribs={"layer": stil["aks"]})
        _yazi(msp, "ABCD"[j], -210, y - 8, k, stil["aks"], yukseklik=20)

    kolon_sayisi = perde_sayisi = 0
    # Half extent of the support at each grid point along x and y.
    destek = {}
    for i, x in enumerate(AKS_X):
        for j, y in enumerate(AKS_Y):
            yon = PERDE_NOKTALARI.get((i, j))
            if yon is None:
                kolon_sayisi += 1
                _dikdortgen(msp, x - yarim, y - yarim, x + yarim, y + yarim, stil["kolon"], k)
                a = _boyut(stil, KOLON)
                _yazi(msp, stil["kolon_etiket"].format(n=kolon_sayisi, a=a, b=a), x + yarim + 5, y + yarim + 5,
                      k, stil["yazi"])
                destek[(i, j)] = (yarim, yarim)
            else:
                perde_sayisi += 1
                hx, hy = ((PERDE_BOY / 2, PERDE_KALINLIK / 2) if yon == "x"
                          else (PERDE_KALINLIK / 2, PERDE_BOY / 2))
                _dikdortgen(msp, x - hx, y - hy, x + hx, y + hy, stil["perde"], k)
                a, b = _boyut(stil, PERDE_KALINLIK), _boyut(stil, PERDE_BOY)
                _yazi(msp, stil["perde_etiket"].format(n=perde_sayisi, a=a, b=b), x + hx + 5, y + hy + 5,
                      k, stil["yazi"])
                destek[(i, j)] = (hx, hy)

    # Beams on every axis between neighbouring supports, cut at the faces.
    # Beam labels sit on the beam layer, as on the real sheets the engine
    # was measured on (a label on a text layer is not read as a beam tag).
    kiris_sayisi = 0
    e = KIRIS_EN / 2
    a, b = _boyut(stil, KIRIS_EN), _boyut(stil, KIRIS_YUKSEKLIK)
    for j, y in enumerate(AKS_Y):
        for i in range(len(AKS_X) - 1):
            x0 = AKS_X[i] + destek[(i, j)][0]
            x1 = AKS_X[i + 1] - destek[(i + 1, j)][0]
            for dy in (-e, e):
                msp.add_line((x0 * k, (y + dy) * k), (x1 * k, (y + dy) * k), dxfattribs={"layer": stil["kiris"]})
            kiris_sayisi += 1
            _yazi(msp, stil["kiris_etiket"].format(n=100 + kiris_sayisi, a=a, b=b),
                  (x0 + x1) / 2 - 40, y + e + 4, k, stil["kiris"], yukseklik=10)
    for i, x in enumerate(AKS_X):
        for j in range(len(AKS_Y) - 1):
            y0 = AKS_Y[j] + destek[(i, j)][1]
            y1 = AKS_Y[j + 1] - destek[(i, j + 1)][1]
            for dx in (-e, e):
                msp.add_line(((x + dx) * k, y0 * k), ((x + dx) * k, y1 * k), dxfattribs={"layer": stil["kiris"]})
            kiris_sayisi += 1
            _yazi(msp, stil["kiris_etiket"].format(n=100 + kiris_sayisi, a=a, b=b),
                  x - e - 4, (y0 + y1) / 2 - 40, k, stil["kiris"], aci=90, yukseklik=10)

    _yazi(msp, stil["baslik"], AKS_X[0], AKS_Y[-1] + 260, k, stil["yazi"], yukseklik=30)
    yol = Path(klasor) / f"demo_{kod}.dxf"
    doc.saveas(yol)
    return {"dosya": yol.name, "birim": stil["birim"], "kolon": kolon_sayisi, "perde": perde_sayisi,
            "kiris": kiris_sayisi, "kolon_katmani": stil["kolon"], "kiris_katmani": stil["kiris"],
            "perde_katmani": stil["perde"]}


def main() -> None:
    gt = {kod: pafta(kod) for kod in STILLER}
    (KLASOR / "gt.json").write_text(json.dumps(gt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for kod, satir in gt.items():
        print(kod, satir)


if __name__ == "__main__":
    main()
