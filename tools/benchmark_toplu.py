"""Multi-sheet accuracy benchmark against human ground truth, anonymised.

Runs ``tools/benchmark.py`` on every sheet listed in a manifest and pools the
counts. Protocol (who marks, how, what is reported): docs/dogruluk_benchmark_protokolu.md.

    python -m tools.benchmark_toplu --sablon manifest.csv          # empty template
    python -m tools.benchmark_toplu manifest.csv --cikti <new dir>  # run

Manifest columns (CSV, UTF-8, one row per sheet; empty optional cells allowed):

  kod              anonymous sheet code (e.g. B001); the only name written out
  gt_dosyasi       path of the GT copy (stays private; never written out)
  birim            mm | cm | m | etiket   (etiket = the engine's label-scale suggestion)
  kolon kiris      layer names, separated by ';'
  perde aks        optional, separated by ';'
  referans_durumu  optional JSON of reference states (tools/benchmark.py docstring)
  isaretleyen      anonymous marker code (e.g. M1); marker identity stays private
  ofis             anonymous office/source code (e.g. O3)
  kullanim         holdout | gelistirme
                   holdout: never looked at while changing the engine
                   gelistirme: used to find or fix defects (its numbers are biased)
  not              free text (kept out of the summary)

Rules carried from the project (CLAUDE.md): no accuracy figure without ground
truth; the program's own output is never the reference; a sheet used during
development is never reported as independent accuracy. The summary pools
``holdout`` and ``gelistirme`` rows separately and never into one figure.

Every per-sheet result and the summary carry ``eslestirme_protokolu`` (the
matching rule of tools/benchmark.py; 2 since 2026-12-13, results without it
are protocol 1); results of different protocols are never pooled.

Pooled figures are micro sums (TP, FP, FN summed over sheets); precision,
recall and F1 come from the same function as the per-sheet figures
(``tools.benchmark.metrik_hesapla``): an undefined metric is None and named in
``tanimsiz``, 0.0 is a real zero. Precision and recall carry a Wilson 95 %
interval. It is an element-level interval that assumes independent elements;
the elements of one sheet, one marker or one office are not independent, so
the interval understates the uncertainty and guarantees nothing across sheets
or offices. It says how few elements stand behind a figure, not how good the
engine is on other offices' sheets.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from tools.benchmark import ESLESTIRME_PROTOKOLU, metrik_hesapla  # noqa: E402  (one metric definition)

SUTUNLAR = ("kod", "gt_dosyasi", "birim", "kolon", "kiris", "perde", "aks", "referans_durumu",
            "isaretleyen", "ofis", "kullanim", "not")
KULLANIMLAR = ("holdout", "gelistirme")
OLCUMLER = ("dikey", "kiris_geometrik", "kiris_tum_adaylar")
Z95 = 1.959963984540054
METRIK_TANIMI = ("P = TP/(TP+FP), R = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN); paydası sıfır olan metrik "
                 "None (tanımsız) olur ve 'tanimsiz' alanında nedeniyle yazılır; 0.0 gerçek sıfırdır.")
WILSON_NOTU = ("Wilson %95 aralığı eleman düzeyindedir ve elemanları bağımsız sayar; aynı paftanın ya da "
               "ofisin elemanları bağımsız değildir, bu yüzden aralık belirsizliği olduğundan dar gösterir "
               "ve paftalar ya da ofisler arası hiçbir şeyi garanti etmez.")


def wilson(basari: int, n: int) -> tuple[float, float] | None:
    """Wilson score interval (95 %) for a proportion; None when n == 0.

    Element level: it assumes the n elements are independent trials. Elements
    of one sheet or one office are not (same drafter, same conventions), so
    for pooled benchmark counts the interval is too narrow and says nothing
    about other sheets or offices.
    """
    if n <= 0:
        return None
    p = basari / n
    pay = Z95 * Z95
    merkez = (p + pay / (2 * n)) / (1 + pay / n)
    yari = Z95 * math.sqrt(p * (1 - p) / n + pay / (4 * n * n)) / (1 + pay / n)
    return max(0.0, merkez - yari), min(1.0, merkez + yari)


def topla(satirlar: list[dict]) -> dict:
    """Pool per-sheet metrics: {kullanim: {olcum: counts, P/R/F1, intervals, sheets}}.

    ``satirlar``: [{"kod", "kullanim", "sonuc": tools.benchmark result}]. A
    measurement a sheet did not mark (``olculmedi``) is left out of that pool
    and listed, never counted as zero; a type the reference states declare
    independently verified empty is measured with gt = 0 (tools/benchmark.py).
    Sheets whose reference marks an element twice (``gt_uyarilari``) are
    listed per group under ``cift_isaretli_pafta`` by warning type: their
    counts are pooled as marked, so the warning must stay visible.
    """
    # A result without the field was matched by protocol 1 (greedy); never pool two protocols.
    protokoller = {s["sonuc"].get("eslestirme_protokolu") for s in satirlar if "sonuc" in s}
    if len(protokoller) > 1:
        raise ValueError("Farklı eşleştirme protokolüyle üretilmiş sonuçlar tek havuzda toplanmaz: "
                         + ", ".join(sorted(str(p or 1) for p in protokoller)))
    out: dict = {}
    for kullanim in KULLANIMLAR:
        grup = [s for s in satirlar if s["kullanim"] == kullanim and "sonuc" in s]
        if not grup:
            continue
        olcumler = {}
        for olcum in OLCUMLER:
            tp = fp = fn = 0
            dahil, olculmedi = [], []
            for s in grup:
                m = s["sonuc"].get(olcum)
                if m is None or "olculmedi" in m:
                    olculmedi.append(s["kod"])
                    continue
                tp, fp, fn = tp + m["TP"], fp + m["FP"], fn + m["FN"]
                dahil.append(s["kod"])
            if not dahil:
                olcumler[olcum] = {"olculmedi": olculmedi}
                continue
            olcumler[olcum] = {"pafta": dahil, "olculmedi": olculmedi, "TP": tp, "FP": fp, "FN": fn,
                               **metrik_hesapla(tp, fp, fn),
                               "precision_wilson95": wilson(tp, tp + fp),
                               "recall_wilson95": wilson(tp, tp + fn)}
        cift: dict[str, list[str]] = {}
        for s in grup:
            for uyari in s["sonuc"].get("gt_uyarilari") or []:
                kodlar = cift.setdefault(str(uyari.get("tur")), [])
                if s["kod"] not in kodlar:
                    kodlar.append(s["kod"])
        out[kullanim] = {"pafta_sayisi": len(grup),
                         "isaretleyen": sorted({s.get("isaretleyen") or "?" for s in grup}),
                         "ofis": sorted({s.get("ofis") or "?" for s in grup}),
                         "cift_isaretli_pafta": {tur: cift[tur] for tur in sorted(cift)},
                         "olcumler": olcumler}
    return out


def _liste(hucre: str) -> list[str]:
    return [p.strip() for p in (hucre or "").split(";") if p.strip()]


def manifest_oku(yol: Path) -> list[dict]:
    with open(yol, encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f))
    hatalar, kodlar = [], set()
    for no, s in enumerate(satirlar, start=2):
        eksik = [k for k in ("kod", "gt_dosyasi", "birim", "kolon", "kiris", "kullanim") if not (s.get(k) or "").strip()]
        if eksik:
            hatalar.append(f"satır {no}: boş sütun {', '.join(eksik)}")
        if (s.get("kullanim") or "").strip() not in KULLANIMLAR:
            hatalar.append(f"satır {no}: kullanim holdout ya da gelistirme olmalı")
        if (s.get("birim") or "").strip() not in ("mm", "cm", "m", "etiket"):
            hatalar.append(f"satır {no}: birim mm, cm, m ya da etiket olmalı")
        kod = (s.get("kod") or "").strip()
        if kod in kodlar:
            hatalar.append(f"satır {no}: kod {kod} iki kez")
        kodlar.add(kod)
    if hatalar:
        raise SystemExit("Manifest hatalı:\n  " + "\n  ".join(hatalar))
    return satirlar


def _args(s: dict):
    birim = s["birim"].strip()
    return argparse.Namespace(
        gt=s["gt_dosyasi"].strip(), birim=None if birim == "etiket" else birim,
        etiket_olcegi=birim == "etiket", kolon=_liste(s["kolon"]), kiris=_liste(s["kiris"]),
        perde=_liste(s.get("perde", "")), aks=_liste(s.get("aks", "")),
        referans_durumu=(s.get("referans_durumu") or "").strip() or None)


def anonim(sonuc: dict, kod: str) -> dict:
    """Per-sheet result without the file name (handles stay: they name drawing objects, not people)."""
    temiz = dict(sonuc)
    temiz["dosya"] = kod
    return temiz


def calistir(manifest: Path, cikti: Path) -> dict:
    from tools import benchmark
    satirlar = manifest_oku(manifest)
    cikti.mkdir(parents=True, exist_ok=False)
    kayitlar = []
    for s in satirlar:
        kod = s["kod"].strip()
        kayit = {"kod": kod, "kullanim": s["kullanim"].strip(), "isaretleyen": (s.get("isaretleyen") or "").strip(),
                 "ofis": (s.get("ofis") or "").strip()}
        t0 = time.perf_counter()
        try:
            kayit["sonuc"] = anonim(benchmark.calistir(_args(s)), kod)
        except SystemExit as exc:          # the tool's own refusals (no region, no label scale, ...)
            kayit["olculmedi"] = str(exc)
        except Exception as exc:           # one sheet's failure must not hide the others
            kayit["hata"] = f"{type(exc).__name__}: {exc}"
        kayit["sure_s"] = round(time.perf_counter() - t0, 2)
        (cikti / f"{kod}.json").write_text(json.dumps(kayit, ensure_ascii=False, indent=2, default=str),
                                           encoding="utf-8")
        kayitlar.append(kayit)
        print(f"{kod}: {'tamam' if 'sonuc' in kayit else kayit.get('olculmedi') or kayit.get('hata')}", flush=True)
    ozet = {"aciklama": "Gerçek paftalarda insan işaretli referansa göre; holdout ve geliştirme ayrı. "
                        "Geliştirme paftalarının sayıları bağımsız doğruluk değildir.",
            "eslestirme_protokolu": ESLESTIRME_PROTOKOLU,
            "metrik_tanimi": METRIK_TANIMI,
            "wilson_notu": WILSON_NOTU,
            "toplam": topla(kayitlar),
            "olculmeyen": {k["kod"]: k.get("olculmedi") or k.get("hata") for k in kayitlar if "sonuc" not in k}}
    (cikti / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return ozet


def sablon_yaz(yol: Path) -> None:
    if yol.exists():
        raise SystemExit(f"{yol} zaten var; üzerine yazılmaz")
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(SUTUNLAR)
        w.writerow(["B001", "/özel/klasör/B001_gt.dwg", "cm", "KOLON", "KIRIS", "PERDE", "AKS", "",
                    "M1", "O1", "holdout", "örnek satır: silin"])


def _yazdir(ozet: dict) -> None:
    fmt = lambda v: "-" if v is None else f"{v:.3f}"
    for kullanim, g in ozet["toplam"].items():
        print(f"\n[{kullanim}] {g['pafta_sayisi']} pafta, işaretleyen {g['isaretleyen']}, ofis {g['ofis']}")
        for tur, kodlar in g.get("cift_isaretli_pafta", {}).items():
            print(f"  UYARI referans tutarsız ({tur}), sayılar işaretlendiği gibi: {', '.join(kodlar)}")
        for olcum, m in g["olcumler"].items():
            if "TP" not in m:
                print(f"  {olcum:18s} ölçülmedi: {m['olculmedi']}")
                continue
            pw, rw = m["precision_wilson95"], m["recall_wilson95"]
            print(f"  {olcum:18s} TP={m['TP']} FP={m['FP']} FN={m['FN']} P={fmt(m['precision'])} "
                  f"[{fmt(pw[0]) if pw else '-'}–{fmt(pw[1]) if pw else '-'}] R={fmt(m['recall'])} "
                  f"[{fmt(rw[0]) if rw else '-'}–{fmt(rw[1]) if rw else '-'}] F1={fmt(m['f1'])}")
            if m.get("tanimsiz"):
                print(f"  {'':18s} tanımsız: " + ", ".join(f"{k} ({v})" for k, v in m["tanimsiz"].items()))
    print(f"\n{ozet['wilson_notu']}")
    if ozet["olculmeyen"]:
        print("\nölçülmeyen:", ozet["olculmeyen"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("manifest", type=Path, nargs="?")
    ap.add_argument("--cikti", type=Path, help="new directory for per-sheet JSON and ozet.json")
    ap.add_argument("--sablon", type=Path, help="write an empty manifest template and stop")
    args = ap.parse_args(argv)
    if args.sablon:
        sablon_yaz(args.sablon)
        return
    if args.manifest is None or args.cikti is None:
        ap.error("manifest and --cikti are required")
    _yazdir(calistir(args.manifest, args.cikti))


if __name__ == "__main__":
    main()
