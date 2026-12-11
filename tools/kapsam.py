"""Bağımlılıksız satır/dal kapsamı (sys.monitoring, Python 3.12+; dal olayları 3.14).

Kullanım:
    python -m tools.kapsam [--cikti kapsam.json] [--kok pafta] -- -q testler/...

pytest'i aynı süreçte çalıştırır; ``--kok`` altındaki (varsayılan ``pafta/``)
dosyalarda çalışan satırları ve alınan dal yönlerini kaydeder, JSON yazar.

``--alt-surec``: testlerin ``subprocess`` ile başlattığı Python betikleri de
ölçülür. Geçici bir dizindeki ``sitecustomize.py`` ``PYTHONPATH`` başına
eklenir; çocuk süreç başlarken ölçümü açar, çıkışta ham kaydını yazar, ana
süreç raporu yazmadan önce birleştirir. ``-I``/``-E`` ile başlatılan ya da
``PYTHONPATH``'i silen çocuklar ölçülmez.

Sınırlar (bilinçli):
- Olası satırlar ``co_lines()``, olası dallar ``co_branches()`` ile derlenmiş
  kaynaktan çıkarılır; ``if __name__ == "__main__"`` gibi yerler de sayılır.
- Dal = bayt kodundaki koşullu atlamanın iki yönü (``and``/``or`` her terim
  ayrı dal, ``for`` döngüsü "bir tur daha / bitti" dalı). ``sol`` sıradaki
  komuttur (``if`` için genelde gövdeye girmek), ``sag`` atlamadır. Bu yüzden
  oran coverage.py'nin yay oranından daha ince taneli ve daha düşüktür.
- Bir konum ilk kez görüldüğünde izleme o konum için kapatılır
  (``sys.monitoring.DISABLE``), bu yüzden yavaşlama küçüktür.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import types
from collections import defaultdict
from pathlib import Path

ARAC_NO = sys.monitoring.COVERAGE_ID
OLAY = sys.monitoring.events


def _kod_nesneleri(kod: types.CodeType):
    yield kod
    for sabit in kod.co_consts:
        if isinstance(sabit, types.CodeType):
            yield from _kod_nesneleri(sabit)


def _ofset_satir(kod: types.CodeType) -> dict[int, int]:
    eslem = {}
    for bas, son, satir in kod.co_lines():
        if satir is None:
            continue
        for ofset in range(bas, son, 2):
            eslem[ofset] = satir
    return eslem


class Kapsam:
    def __init__(self, kok: Path):
        self.kok = str(kok.resolve()) + os.sep
        self.satirlar: dict[str, set[int]] = defaultdict(set)
        self.dallar: dict[str, set[tuple[str, int, int]]] = defaultdict(set)
        self._kodlar: dict[str, set[types.CodeType]] = defaultdict(set)
        self._ilgili: dict[str, bool] = {}

    def _ilgili_mi(self, dosya: str) -> bool:
        sonuc = self._ilgili.get(dosya)
        if sonuc is None:
            try:
                sonuc = os.path.realpath(dosya).startswith(self.kok)
            except (OSError, ValueError):
                sonuc = False
            self._ilgili[dosya] = sonuc
        return sonuc

    def _satir(self, kod, satir):
        if not self._ilgili_mi(kod.co_filename):
            return sys.monitoring.DISABLE
        self.satirlar[os.path.realpath(kod.co_filename)].add(satir)
        return sys.monitoring.DISABLE

    def _dal(self, kod, kaynak, hedef):
        if not self._ilgili_mi(kod.co_filename):
            return sys.monitoring.DISABLE
        dosya = os.path.realpath(kod.co_filename)
        self._kodlar[dosya].add(kod)
        self.dallar[dosya].add((kod.co_qualname, kod.co_firstlineno, kaynak, hedef))
        return sys.monitoring.DISABLE

    def baslat(self):
        sys.monitoring.use_tool_id(ARAC_NO, "sca-kapsam")
        sys.monitoring.register_callback(ARAC_NO, OLAY.LINE, self._satir)
        olaylar = OLAY.LINE
        if hasattr(OLAY, "BRANCH_LEFT"):
            sys.monitoring.register_callback(ARAC_NO, OLAY.BRANCH_LEFT, self._dal)
            sys.monitoring.register_callback(ARAC_NO, OLAY.BRANCH_RIGHT, self._dal)
            olaylar |= OLAY.BRANCH_LEFT | OLAY.BRANCH_RIGHT
        else:  # 3.12/3.13: yön ayrımı yok, hedef ofseti yine kaydedilir
            sys.monitoring.register_callback(ARAC_NO, OLAY.BRANCH, self._dal)
            olaylar |= OLAY.BRANCH
        sys.monitoring.set_events(ARAC_NO, olaylar)

    def durdur(self):
        sys.monitoring.set_events(ARAC_NO, 0)
        sys.monitoring.free_tool_id(ARAC_NO)

    def ham_yaz(self, yol: Path):
        """Raw record of this process (for a parent to merge)."""
        veri = {"satirlar": {k: sorted(v) for k, v in self.satirlar.items()},
                "dallar": {k: sorted(v) for k, v in self.dallar.items()}}
        yol.write_text(json.dumps(veri), encoding="utf-8")

    def ham_birlestir(self, dizin: Path) -> int:
        sayi = 0
        for dosya in sorted(dizin.glob("kapsam-*.json")):
            try:
                veri = json.loads(dosya.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            for k, v in veri["satirlar"].items():
                self.satirlar[k].update(v)
            for k, v in veri["dallar"].items():
                self.dallar[k].update(tuple(x) for x in v)
            sayi += 1
        return sayi

    def rapor(self) -> dict:
        dosyalar = {}
        for yol in sorted(Path(self.kok).rglob("*.py")):
            gercek = os.path.realpath(yol)
            try:
                kaynak = yol.read_text(encoding="utf-8")
                ust = compile(kaynak, gercek, "exec")
            except (OSError, SyntaxError, UnicodeDecodeError):
                continue
            olasi_satir: set[int] = set()
            olasi_dal = []  # (satır, kaynak ofset, sol, sağ, qualname, ilk satır)
            for kod in _kod_nesneleri(ust):
                olasi_satir.update(s for _, _, s in kod.co_lines() if s is not None)
                if not hasattr(kod, "co_branches"):
                    continue
                eslem = _ofset_satir(kod)
                for kay, sol, sag in kod.co_branches():
                    olasi_dal.append((eslem.get(kay), kay, sol, sag,
                                      kod.co_qualname, kod.co_firstlineno))
            # Modül kodunun 0. satırı (RESUME) satır sayılmaz.
            olasi_satir.discard(0)
            calisan = self.satirlar.get(gercek, set()) & olasi_satir
            alinan = {(q, f, k, h) for q, f, k, h in self.dallar.get(gercek, set())}
            dal_kaydi = []
            for satir, kay, sol, sag, q, f in olasi_dal:
                sol_al = (q, f, kay, sol) in alinan
                sag_al = (q, f, kay, sag) in alinan
                dal_kaydi.append({"satir": satir, "islev": q,
                                  "sol": sol_al, "sag": sag_al})
            yon_toplam = 2 * len(dal_kaydi)
            yon_alinan = sum(d["sol"] + d["sag"] for d in dal_kaydi)
            goreli = str(Path(gercek).relative_to(Path(self.kok).parent))
            dosyalar[goreli] = {
                "satir_toplam": len(olasi_satir),
                "satir_calisan": len(calisan),
                "satir_oran": round(len(calisan) / len(olasi_satir), 4) if olasi_satir else None,
                "dal_yon_toplam": yon_toplam,
                "dal_yon_alinan": yon_alinan,
                "dal_oran": round(yon_alinan / yon_toplam, 4) if yon_toplam else None,
                "calismayan_satirlar": sorted(olasi_satir - calisan),
                "eksik_dallar": [d for d in dal_kaydi if not (d["sol"] and d["sag"])],
            }
        return {"surum": sys.version.split()[0], "kok": self.kok, "dosyalar": dosyalar}


_COCUK_KANCASI = '''\
import os as _os
if _os.environ.get("SCA_KAPSAM_HAM") and _os.environ.get("SCA_KAPSAM_KOK"):
    import atexit as _atexit, sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, _os.environ["SCA_KAPSAM_ARAC"])
    from tools.kapsam import Kapsam as _Kapsam
    _k = _Kapsam(_Path(_os.environ["SCA_KAPSAM_KOK"]))
    _k.baslat()
    def _yaz():
        _k.durdur()
        _k.ham_yaz(_Path(_os.environ["SCA_KAPSAM_HAM"]) / f"kapsam-{_os.getpid()}.json")
    _atexit.register(_yaz)
'''


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--" in argv:
        bol = argv.index("--")
        kendi, pytest_arg = argv[:bol], argv[bol + 1:]
    else:
        kendi, pytest_arg = argv, []
    ap = argparse.ArgumentParser(prog="python -m tools.kapsam")
    ap.add_argument("--cikti", default="kapsam.json")
    ap.add_argument("--kok", default="pafta")
    ap.add_argument("--alt-surec", action="store_true",
                    help="measure Python subprocesses started by the tests as well")
    secenek = ap.parse_args(kendi)

    import tempfile

    import pytest

    gecici = None
    if secenek.alt_surec:
        gecici = tempfile.TemporaryDirectory(prefix="sca-kapsam-")
        kanca = Path(gecici.name) / "kanca"
        ham = Path(gecici.name) / "ham"
        kanca.mkdir()
        ham.mkdir()
        (kanca / "sitecustomize.py").write_text(_COCUK_KANCASI, encoding="utf-8")
        arac_koku = str(Path(__file__).resolve().parents[1])
        os.environ.update({
            "SCA_KAPSAM_HAM": str(ham), "SCA_KAPSAM_KOK": str(Path(secenek.kok).resolve()),
            "SCA_KAPSAM_ARAC": arac_koku,
            "PYTHONPATH": os.pathsep.join(filter(None, [str(kanca), os.environ.get("PYTHONPATH")])),
        })

    kapsam = Kapsam(Path(secenek.kok))
    kapsam.baslat()
    try:
        kod = pytest.main(pytest_arg)
    finally:
        kapsam.durdur()
    cocuk = 0
    if gecici is not None:
        cocuk = kapsam.ham_birlestir(Path(gecici.name) / "ham")
        gecici.cleanup()
    rapor = kapsam.rapor()
    rapor["pytest_cikis_kodu"] = int(kod)
    rapor["olculen_alt_surec"] = cocuk
    Path(secenek.cikti).write_text(json.dumps(rapor, ensure_ascii=False, indent=1),
                                   encoding="utf-8")
    print(f"kapsam: {secenek.cikti}")
    for ad, d in sorted(rapor["dosyalar"].items()):
        print(f"  {ad:40s} satır {d['satir_calisan']}/{d['satir_toplam']}"
              f"  dal {d['dal_yon_alinan']}/{d['dal_yon_toplam']}")
    return int(kod)


if __name__ == "__main__":
    raise SystemExit(main())
