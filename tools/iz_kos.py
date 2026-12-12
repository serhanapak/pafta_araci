"""Run one ordinary analysis with algorithm tracing on and write the trace.

    python -m tools.iz_kos <drawing.dxf> <out.json> [--handle H ...] [--kutu x0 y0 x1 y1]
                           [--motor kiris ...] [--birim cm] [--bolge x0 y0 x1 y1] [--tek-plan]
                           [--gecici-dizin DIR] [--dwg-okuyucu acadsharp]

The analysis is the normal pipeline (``KatPaftasi(...).temizle(...)``, as
the command line runs it) inside ``pafta.iz.izle``. Only the targeted items
are kept: by source handle (``--handle``), by a WCS box (``--kutu``), by
engine (``--motor``: kiris, kolon, perde, aks, birim, bolge, kume, etiket,
gezgin; only engines that have been instrumented produce records). With no
target every record is kept up to the tracer's limit.

The input is only read: its SHA-256 is compared before and after. The
analysis output DXF goes to a fresh temporary folder (``--gecici-dizin``,
by default a new folder created beside ``out.json``), never beside the input.

The JSON holds the trace, for every targeted handle the first record that
discards an item carrying it (``Izleyici.ilk_eleme``) and its path (every
record naming it, in order), and a short summary of the report. A trace
shows the path the engine took; it does not say whether the result is right.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile

from pafta import iz


def _sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as dosya:
        for parca in iter(lambda: dosya.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def yol_ozeti(izleyici: iz.Izleyici, handle) -> list:
    """Every record naming ``handle``, shortened to (sira, motor, asama, karar, neden)."""
    h = str(handle).upper()
    return [{"sira": k["sira"], "motor": k["motor"], "asama": k["asama"], "karar": k["karar"],
             "neden": k.get("neden")}
            for k in izleyici.kayitlar if h in (x.upper() for x in k["handles"])]


def calistir(girdi, cikti, handles=None, kutu=None, motorlar=None, birim=None, bolge=None,
             tek_plan=False, gecici_dizin=None, dwg_okuyucu=None) -> dict:
    """Run the analysis traced; write and return the JSON document."""
    from pafta.kat import KatPaftasi

    girdi, cikti = Path(girdi).resolve(), Path(cikti).resolve()
    if cikti == girdi:
        raise ValueError("çıktı JSON'u girdi dosyasıyla aynı olamaz")
    if gecici_dizin is None:
        if cikti.parent == girdi.parent:
            raise ValueError("çıktı JSON'u girdiyle aynı klasörde; --gecici-dizin ile ayrı bir klasör verin")
        cikti.parent.mkdir(parents=True, exist_ok=True)
        gecici = Path(tempfile.mkdtemp(prefix="iz_kos_", dir=cikti.parent))
    else:
        gecici = Path(gecici_dizin).resolve()
        if gecici == girdi.parent:
            raise ValueError("geçici klasör girdinin klasörü olamaz")
        gecici.mkdir(parents=True, exist_ok=True)
    once = _sha256(girdi)
    izleyici = iz.Izleyici(handles=handles, kutu=kutu, motorlar=motorlar)
    rapor = hata = None
    with iz.izle(izleyici):
        try:
            pafta = KatPaftasi(girdi, birim_zorla=birim, analiz_bolgesi=bolge, kapsam_onayli=tek_plan,
                               dwg_okuyucu=dwg_okuyucu)
            try:
                rapor = pafta.temizle(gecici / "analiz.dxf")
            finally:
                pafta.close()
        except Exception as exc:  # noqa: BLE001 - a stopped analysis still has a trace worth writing
            hata = {"tur": type(exc).__name__, "metin": str(exc)}
    sonra = _sha256(girdi)
    hedef_handles = sorted(izleyici.handles or ())
    belge = {
        "girdi": {"ad": girdi.name, "sha256_once": once, "sha256_sonra": sonra,
                  "degismedi": once == sonra},
        "secenekler": {"handles": hedef_handles, "kutu": list(kutu) if kutu else None,
                       "motorlar": sorted(motorlar) if motorlar else None, "birim": birim,
                       "bolge": list(bolge) if bolge else None, "tek_plan": tek_plan},
        "gecici_dizin": str(gecici),
        "hata": hata,
        "rapor_ozeti": None if rapor is None else {
            "kolon_sayisi": rapor.kolon_sayisi, "kiris_sayisi": rapor.kiris_sayisi,
            "guvenilir_kiris_sayisi": rapor.guvenilir_kiris_sayisi,
            "belirsiz_kiris_sayisi": rapor.belirsiz_kiris_sayisi},
        "ilk_eleme": {h: izleyici.ilk_eleme(h) for h in hedef_handles},
        "yol": {h: yol_ozeti(izleyici, h) for h in hedef_handles},
        "iz": izleyici.ozet(),
    }
    cikti.write_text(json.dumps(belge, ensure_ascii=False, indent=1, default=repr), encoding="utf-8")
    if once != sonra:
        raise RuntimeError("girdi dosyası analiz sırasında değişti")
    return belge


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("girdi", type=Path)
    parser.add_argument("cikti", type=Path)
    parser.add_argument("--handle", nargs="+", default=None)
    parser.add_argument("--kutu", nargs=4, type=float, metavar=("X0", "Y0", "X1", "Y1"))
    parser.add_argument("--motor", nargs="+", default=None)
    parser.add_argument("--birim", choices=["mm", "cm", "m"])
    parser.add_argument("--bolge", nargs=4, type=float, metavar=("X0", "Y0", "X1", "Y1"),
                        help="analysis region (WCS), as the command line's --bolge")
    parser.add_argument("--tek-plan", action="store_true", help="the whole drawing is one floor plan")
    parser.add_argument("--gecici-dizin", type=Path, default=None)
    parser.add_argument("--dwg-okuyucu", choices=["acadsharp"], default=None)
    a = parser.parse_args(argv)
    belge = calistir(a.girdi, a.cikti, handles=a.handle, kutu=a.kutu, motorlar=a.motor, birim=a.birim,
                     bolge=a.bolge, tek_plan=a.tek_plan, gecici_dizin=a.gecici_dizin,
                     dwg_okuyucu=a.dwg_okuyucu)
    iz_ozet = belge["iz"]
    print(f"{iz_ozet['kayit']} kayıt{' (kesildi)' if iz_ozet['kesildi'] else ''}; hata: {belge['hata']}")
    for h, kayit in belge["ilk_eleme"].items():
        if kayit is None:
            print(f"{h}: elenmedi ({len(belge['yol'][h])} kayıt)")
        else:
            print(f"{h}: ilk eleme #{kayit['sira']} {kayit['motor']}/{kayit['asama']} neden={kayit.get('neden')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
