"""Platform-independent comparison of engine outputs (macOS vs Windows vs Linux).

The golden records hash outputs bit for bit, so they only hold on the platform
that wrote them (testler/altin_platformu.py: libm sin/cos/atan2 differ in the
last bit between platforms). This tool keeps the full outputs and compares
them field by field with rules per KIND of field, never one wide tolerance:

  exact fields   strings, integers, booleans, None: handles, element types,
                 classes, reason codes, unit decisions, list lengths (number of
                 candidates). Any difference is a real difference.
  float fields   coordinates, sizes, angles. Classified by the distance in units
                 in the last place (ULP) of the larger magnitude:
                   <= 64 ULP     representation: a few last-bit libm differences
                                 carried through tens of operations;
                   <= 2^-30 rel. numeric noise beyond that (watched, reported);
                   larger        physical difference.
                 64 ULP is 1.4e-14 relative: at a 1e7 coordinate that is
                 1.4e-7 drawing units, far below any drawing tolerance.

Every non-float difference is a finding: it means a decision (a threshold, a
class, a candidate, a handle, a unit) went the other way on one platform.

  python -m tools.platform_karsilastir dok <out.json> [--sinir N]
  python -m tools.platform_karsilastir kars <a.json> <b.json>

`dok` runs the synthetic corpora of the walker-connection tests (column, array
column, wall, axis; no customer drawings) and writes their complete outputs.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import math
import platform
import random
import sys
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

ULP_SINIRI = 64
GURULTU_SINIRI = 2.0 ** -30


def _duz(deger):
    if isinstance(deger, float):
        return deger if math.isfinite(deger) else repr(deger)
    if deger is None or isinstance(deger, (bool, int, str)):
        return deger
    if isinstance(deger, dict):
        return {str(k): _duz(v) for k, v in deger.items()}
    if isinstance(deger, (list, tuple)):
        return [_duz(v) for v in deger]
    if isinstance(deger, (set, frozenset)):
        return sorted((_duz(v) for v in deger), key=repr)
    if dataclasses.is_dataclass(deger):
        return {f.name: _duz(getattr(deger, f.name)) for f in dataclasses.fields(deger)}
    if hasattr(deger, "x") and hasattr(deger, "y"):
        return [float(deger.x), float(deger.y)] + ([float(deger.z)] if hasattr(deger, "z") else [])
    return repr(deger)


def dok(sinir=None):
    from testler import test_aks_gezgin_baglantisi as A
    from testler import test_kolon_dizi_gezgin as KD
    from testler import test_kolon_gezgin_baglantisi as KG
    from testler import test_perde_gezgin_baglantisi as P

    n = lambda adet: adet if sinir is None else min(adet, sinir)  # noqa: E731
    cikti = {"platform": {"sistem": sys.platform, "makine": platform.machine(), "python": sys.version.split()[0]},
             "kolon": {}, "kolon_dizi": {}, "perde": {}, "aks": {}, "aks_ek": {}}
    for t in range(n(KG.TOHUM_SAYISI)):
        cikti["kolon"][str(t)] = _duz(KG.kos(88000 + t))
    for t in range(n(KD.TOHUM_SAYISI)):
        cikti["kolon_dizi"][str(t)] = _duz(KD.kos(KD.TOHUM_TABANI + t))
    for t in range(n(P.CIZIM_SAYISI)):
        tohum = P.TOHUM_BASI + t
        cikti["perde"][str(tohum)] = [json.loads(P.sonuc_metni(P.cizim(tohum), kosu)[0]) for kosu in P.KOSULAR]
    for anahtar, tohum, adet, uretici in (("aks", A.TOHUM, A.ADET, A._cizim), ("aks_ek", A.EK_TOHUM, A.EK_ADET, A._ek_cizim)):
        rng = random.Random(tohum)
        for i in range(n(adet)):
            doc = uretici(rng)
            cikti[anahtar][str(i)] = _duz(A._sonuc(doc, A._okumalar(rng)))
    return cikti


def _alan_turu(yol):
    son = yol.lower()
    for parca, tur in (("handle", "kimlik"), ("kimlik", "kimlik"), ("zincir", "kimlik"), ("yerlesim", "kimlik"),
                       ("birim", "birim"), ("sinif", "siniflandirma"), ("guven", "siniflandirma"),
                       ("durum", "siniflandirma"), ("kod", "siniflandirma"), ("tur", "siniflandirma"),
                       ("hata", "hata")):
        if parca in son.rsplit("/", 2)[-1] or parca in son.rsplit("/", 1)[-1]:
            return tur
    return "diger_kesin"


def kars(a, b, yol="", sonuc=None):
    sonuc = sonuc if sonuc is not None else {"sayim": Counter(), "ornek": {}}

    def kayit(tur, ayrinti):
        sonuc["sayim"][tur] += 1
        sonuc["ornek"].setdefault(tur, [])
        if len(sonuc["ornek"][tur]) < 12:
            sonuc["ornek"][tur].append({"yol": yol, **ayrinti})

    # The golden helpers write floats as float.hex() text; compare them as floats.
    # The golden helpers write floats as float.hex() or repr() text (numpy
    # values as "np.float64(...)"); compare them as floats.
    if isinstance(a, str) and isinstance(b, str) and a != b:
        def sayi(s):
            s = s.strip()
            if s.startswith("np.float64(") and s.endswith(")"):
                s = s[11:-1]
            try:
                return float.fromhex(s) if "0x" in s else float(s)
            except ValueError:
                return None
        x, y = sayi(a), sayi(b)
        if x is not None and y is not None:
            a, b = x, y
    if isinstance(a, float) and isinstance(b, float):
        if a == b:
            return sonuc
        buyuk = max(abs(a), abs(b))
        ulp = abs(a - b) / math.ulp(buyuk) if buyuk else math.inf
        if ulp <= ULP_SINIRI:
            kayit("gosterim", {"a": a, "b": b, "ulp": round(ulp, 1)})
        elif abs(a - b) <= GURULTU_SINIRI * buyuk:
            kayit("sayisal_gurultu", {"a": a, "b": b, "ulp": round(ulp, 1)})
        else:
            kayit("fiziksel", {"a": a, "b": b, "goreli": abs(a - b) / buyuk if buyuk else None})
        return sonuc
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                kayit("alan_farki", {"anahtar": k})
                continue
            kars(a[k], b[k], f"{yol}/{k}", sonuc)
        return sonuc
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            kayit("aday_sayisi", {"a": len(a), "b": len(b)})
            return sonuc
        for i, (x, y) in enumerate(zip(a, b)):
            kars(x, y, f"{yol}[{i}]", sonuc)
        return sonuc
    if a != b:
        kayit(_alan_turu(yol), {"a": a if not isinstance(a, (dict, list)) else "<yapi>",
                                "b": b if not isinstance(b, (dict, list)) else "<yapi>"})
    return sonuc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = ap.add_subparsers(dest="komut", required=True)
    d = alt.add_parser("dok")
    d.add_argument("cikti")
    d.add_argument("--sinir", type=int)
    k = alt.add_parser("kars")
    k.add_argument("a")
    k.add_argument("b")
    args = ap.parse_args(argv)
    if args.komut == "dok":
        import logging
        logging.disable(logging.CRITICAL)
        Path(args.cikti).write_text(json.dumps(dok(args.sinir), ensure_ascii=False, sort_keys=True), encoding="utf-8")
        return 0
    a = json.loads(Path(args.a).read_text(encoding="utf-8"))
    b = json.loads(Path(args.b).read_text(encoding="utf-8"))
    print("a:", a.pop("platform"), "| b:", b.pop("platform"))
    s = kars(a, b)
    print(json.dumps({"sayim": dict(s["sayim"]), "ornek": s["ornek"]}, ensure_ascii=False, indent=1, default=str))
    kesin = {t: n for t, n in s["sayim"].items() if t not in ("gosterim",)}
    return 1 if kesin else 0


if __name__ == "__main__":
    sys.exit(main())
