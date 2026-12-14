"""Write the shareable synthetic benchmark: DXF drawings + sca-gt/1 truth files.

    .venv/bin/python -m tools.sentetik_benchmark --output <new dir> [--tohum 0] [--adet 20]

Everything is produced by ``testler/dogruluk/uretici.py`` (no SCA code, no
real drawing, no personal data) and may be shared under the project's MIT
licence. Variants: base, m/mm units, rotation, far translation, mirror,
shuffled order, English layer names, unlabelled, coloured. The truth files
say ``kaynak_turu=SENTETIK_URETICI``: scores on them measure the engine on
this generator's drawings only, never real-sheet accuracy.
``manifest.json`` lists seeds, options and the SHA-256 of each truth file
(the DXF bytes carry timestamps and are not byte-reproducible; the truth is).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from testler.dogruluk import uretici as ur  # noqa: E402
from tools import stil_bagimsizligi as sb  # noqa: E402

VARYANTLAR = {
    "taban": ({}, []), "m": ({"birim": "m"}, []), "mm": ({"birim": "mm"}, []),
    "don37": ({"aci": 37.0}, []), "tasi_1e6": ({"oteleme": (1.0e6, -2.5e6)}, []),
    "ayna": ({"ayna": True}, []), "karistir": ({"karistir": 11}, []),
    "katman_en": ({"katman": sb.KATMAN_DILLERI["en"]}, []),
    "etiketsiz": ({}, [sb._etiketsiz]), "renk": ({}, [sb._renk]),
}


def gt_dosyasi(truth: dict) -> dict:
    el = []
    for e in truth["elemanlar"]:
        g = {"id": e["id"], "tur": e["tur"]}
        if e["tur"] in ("KOLON", "PERDE"):
            g.update(merkez=list(e["merkez"]), kisa_cm=e["kisa_cm"], uzun_cm=e["uzun_cm"])
        else:
            g.update(eksen=[list(p) for p in e["eksen"]], genislik_cm=e.get("genislik_cm"))
        el.append(g)
    return {"sema": "sca-gt/1", "cizim_birimi_per_cm": truth["cizim_birimi_per_cm"], "birim": truth["birim"],
            "isaretleyen": {"rol": "SENTETIK_URETICI"}, "dogrulama_durumu": "SENTETIK",
            "motor_ciktisi_goruldu": False, "kaynak_turu": "SENTETIK_URETICI", "elemanlar": el}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--tohum", type=int, default=0)
    ap.add_argument("--adet", type=int, default=20)
    a = ap.parse_args(argv)
    if a.output.exists() and any(a.output.iterdir()):
        ap.error("output directory must be new or empty")
    a.output.mkdir(parents=True, exist_ok=True)
    manifest = {"lisans": "MIT", "kaynak": "testler/dogruluk/uretici.py", "uyari": "SENTETIK; gerçek pafta doğruluğu değildir",
                "dosyalar": []}
    for seed in range(a.tohum, a.tohum + a.adet):
        plan = ur.plan_kur(seed, duzenli=False)
        for ad, (secenek, islemler) in VARYANTLAR.items():
            doc, truth = ur.cizim_yaz(plan, secenek)
            rng = random.Random(seed)
            for f in islemler:
                f(doc, rng)
            kok = f"s{seed:03d}_{ad}"
            doc.saveas(a.output / f"{kok}.dxf")
            metin = json.dumps(gt_dosyasi(truth), ensure_ascii=False, indent=1, sort_keys=True, default=list)
            (a.output / f"{kok}.gt.json").write_text(metin, encoding="utf-8")
            manifest["dosyalar"].append({"ad": kok, "tohum": seed, "varyant": ad, "secenek": repr(secenek),
                                         "gt_sha256": hashlib.sha256(metin.encode()).hexdigest()})
    (a.output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(manifest["dosyalar"]), "drawings ->", a.output)


if __name__ == "__main__":
    main()
