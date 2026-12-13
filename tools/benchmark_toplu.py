"""Multi-sheet accuracy benchmark against human ground truth, anonymised.

Runs ``tools/benchmark.py`` on every sheet listed in a manifest and pools the
counts. Protocol (who marks, how, what is reported): docs/dogruluk_benchmark_protokolu.md.

    python -m tools.benchmark_toplu --sablon manifest.csv          # empty template
    python -m tools.benchmark_toplu manifest.csv --cikti <new dir>  # run
        [--ozel-gunluk <private file outside the output folder>]    # detailed diagnostics

Manifest columns (CSV, UTF-8, one row per sheet; empty optional cells allowed):

  kod              anonymous sheet code (e.g. B001); the only name written out. It becomes a
                   file name, so it must be 1-32 ASCII letters, digits, "_" or "-", starting
                   with a letter or digit (no dots, slashes, spaces); reserved names (ozet and
                   the Windows device names CON PRN AUX NUL COM1-9 LPT1-9) are refused in any
                   letter case, and two codes that are equal after NFKC + casefold collide
  gt_dosyasi       path of the GT copy (stays private; never written out)
  birim            mm | cm | m | etiket   (etiket = the engine's label-scale suggestion)
  kolon kiris      layer names, separated by ';'
  perde aks        optional, separated by ';'
  referans_durumu  optional JSON of reference states (tools/benchmark.py docstring)
  isaretleyen      anonymous marker code (e.g. M1); marker identity stays private
  ofis             anonymous office/source code (e.g. O3)
                   kod, isaretleyen, ofis and aile follow the kod pattern and may not contain
                   the name (stem) or any folder name of ANY GT file or reference-state file
                   of the manifest (not only their own row's: a code copied from another row,
                   or a table shifted by one row, would otherwise publish that row's file
                   name): after NFKD, removing accents and casefold (İ, Ş, Ä, Å, Ö, ı, Ø... are
                   compared as their ASCII letters), being equal to one, containing one of 3
                   or more characters, or sharing 4 or more consecutive characters with one
                   refuses the manifest; "/" and "\\" both separate folders
  kullanim         holdout | gelistirme
                   holdout: never looked at while changing the engine
                   gelistirme: used to find or fix defects (its numbers are biased)
  not              free text (kept out of the summary)
  aile             optional anonymous project-family code (e.g. A3), same pattern as kod: every
                   sheet of one project or source drawing set gets the same family code; one
                   family may not appear in both holdout and gelistirme

Before anything is measured, every readable GT file is hashed (SHA-256) and
path aliases are resolved (os.path.realpath, (st_dev, st_ino)). The manifest
is refused when the same file or the same content appears in both groups, or
twice in one group (it would be counted twice), and when one family code is
in both groups; messages name row numbers and codes only. A missing or
unreadable file is not a manifest error: that row is reported with an error
code and the others are measured. A content hash cannot catch an equivalent
sheet saved or exported again (different bytes: another program version, a
re-saved copy, another GT copy of the same sheet), so family codes and a
person's review are required; without family codes the summary says so.

The bytes measured are the bytes checked (Codex N2: a file replaced after the
check by a copy of another group's sheet was counted in both groups). Right
before a row is measured, its GT file and its reference-state file are read
once into a private temporary folder (``sca-bench-gt-*``, removed on every
exit, also on an error or Ctrl+C) while their SHA-256 is computed; the
measurement reads only that copy. A digest that differs from the check's, a
file that was missing at the check and exists now, or a path that is no longer
a regular file makes the row OLCULMEDI KAYNAK_DEGISTI: it enters no pool.
Comparing digests before and after the measurement would miss a file that
changes and changes back; reading the measured bytes once does not. Files are
opened without blocking and checked to be regular on the open handle, so a
path swapped for a named pipe or a device cannot hang the run.

Output (``--cikti``, a folder that must not exist yet; nothing is ever
overwritten, every file is created exclusively):

  <cikti>/ozet.json             pooled summary
  <cikti>/paftalar/<kod>.json   one record per manifest row

Anonymity: records, summary and console carry anonymous codes, counts, cm
values and drawing handles only. A sheet that was not measured is written
as {"durum": "HATA" | "OLCULMEDI", "kod": <code>}: HATA codes DOSYA_YOK,
IZIN_YOK, OKUMA_HATASI, BEKLENMEYEN (exception category only, never its
text); OLCULMEDI codes are tools/benchmark.py's own refusals (OlcumReddi:
GT_BOLGE_SAYISI, ETIKET_OLCEGI_YOK, REFERANS_DURUMU_HATALI,
REFERANS_DURUMU_CELISKILI) and KAYNAK_DEGISTI (above). The full exception text and traceback go only
into ``--ozel-gunluk`` when the user names such a file (refused inside the
output folder; no detailed log by default). Results are whitelisted field
by field (``anonim``): no GT file name, no drawing coordinates (the region
is given as its width and height in cm), no free-text reasons of the
reference states and only handle-shaped keys (tools/benchmark.py refuses any
other key); the ``not`` column is never written. Manifest messages name row
numbers, and codes and groups only when the cell passed every rule (a code
that is a path, or carries the GT file's name or a folder name, is never
repeated). An output folder or private log that cannot be written stops the
run with a code (DOSYA_YOK, IZIN_YOK, YAZMA_HATASI), never with the
exception text or traceback.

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
import hashlib
import json
import math
import os
import re
import shutil
import stat
import sys
import tempfile
import time
import traceback
import unicodedata
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from tools.benchmark import (  # noqa: E402  (one metric definition, one reference-state format)
    DOGRULANMIS_BOS_TURLERI, DURUM_DESENLERI, ESLESTIRME_PROTOKOLU, metrik_hesapla)

SUTUNLAR = ("kod", "gt_dosyasi", "birim", "kolon", "kiris", "perde", "aks", "referans_durumu",
            "isaretleyen", "ofis", "kullanim", "not", "aile")
AILE_UYARISI = ("Aile kodu verilmeyen satır var: içerik özeti (SHA-256) yalnız bayt bayt aynı dosyayı "
                "yakalar; yeniden kaydedilmiş ya da başka biçimde dışa aktarılmış eşdeğer bir pafta, ya da "
                "aynı paftanın başka bir GT kopyası holdout ve geliştirme gruplarına birlikte girmiş olabilir. "
                "Aile kodu ve insan denetimi gerekir.")
ANONIM_ALANLAR = ("kod", "isaretleyen", "ofis", "aile")
# Fields of a tools/benchmark.py result that may leave the private machine (anonim()).
SONUC_ALANLARI = ("eslestirme_protokolu", "birim", "bolge_boyutu_cm", "sure_s", "tepe_rss_mb")
OLCUM_ALANLARI = ("dikey", "dikey_durumlu", "kiris_geometrik", "kiris_tum_adaylar",
                  "kiris_geometrik_durumlu", "kiris_tum_adaylar_durumlu")
METRIK_ALANLARI = ("olculmedi", "gt", "tespit", "TP", "FP", "FN", "precision", "recall", "f1", "tanimsiz",
                   "dogrulanmis_bos_referans", "sinif_dogru_eslesen_icinde", "eslesen_sca_sinif_dagilimi",
                   "eslesen_gt_tur_dagilimi", "ortalama_merkez_hatasi_cm", "FN_gt_handle", "FP_sca_handle",
                   "hatalar", "sahip_onayli_ek_eleman", "degerlendirilmemis_fazla_tespit")
KULLANIMLAR = ("holdout", "gelistirme")
OLCUMLER = ("dikey", "kiris_geometrik", "kiris_tum_adaylar")
Z95 = 1.959963984540054
# kod becomes a file name (paftalar/<kod>.json): a safe anonymous pattern, no reserved names.
KOD_DESENI = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,31}", re.ASCII)
AYRILMIS_KODLAR = frozenset({"ozet", "con", "prn", "aux", "nul",
                             *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))})
PAFTA_KLASORU = "paftalar"
# Private keys a checked manifest row carries (never written out): the SHA-256 of the GT file and
# of the reference-state file at the check, or None when it could not be read then.
ON_OZET = "_on_ozet_gt"
ON_OZET_DURUM = "_on_ozet_durum"
KAYNAK_DEGISTI = "KAYNAK_DEGISTI"
OZET_DOSYASI = "ozet.json"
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
                         "aile": sorted({s.get("aile") or "?" for s in grup}),
                         "cift_isaretli_pafta": {tur: cift[tur] for tur in sorted(cift)},
                         "olcumler": olcumler}
    return out


def _liste(hucre: str) -> list[str]:
    return [p.strip() for p in (hucre or "").split(";") if p.strip()]


def kod_anahtari(kod: str) -> str:
    """Comparison form of a code: two codes with the same key would name the same file."""
    return unicodedata.normalize("NFKC", kod).casefold()


def kod_hatasi(kod: str) -> str | None:
    """Why ``kod`` cannot name an output file, or None. Never echoes the code itself."""
    if not KOD_DESENI.fullmatch(kod):
        return ("kod güvenli anonim kod değil (1–32 karakter; harf ya da rakamla başlar; "
                "yalnız A–Z, a–z, 0–9, _ ve -; nokta, eğik çizgi, boşluk yok)")
    if kod_anahtari(kod) in AYRILMIS_KODLAR:
        return "kod ayrılmış bir ad (ozet ya da Windows aygıt adı: CON, PRN, AUX, NUL, COM1–9, LPT1–9)"
    return None


class KaynakDegisti(Exception):
    """The file is not the one the manifest check read (changed, appeared, or no longer regular)."""


def _ac_normal(yol) -> int:
    """Open ``yol`` for reading without blocking; refuse anything but a regular file.

    The check is made on the open handle (fstat), not on the path: a path
    checked with stat and opened afterwards can be swapped for a named pipe in
    between, and opening a pipe waits for a writer. O_NONBLOCK makes that open
    return at once; regular files ignore the flag.
    """
    fd = os.open(yol, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0))
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise KaynakDegisti("normal bir dosya değil")
    except BaseException:
        os.close(fd)
        raise
    return fd


def _sha256(yol: Path, kopya: Path | None = None) -> str:
    """SHA-256 of a regular file, read once; with ``kopya`` the same bytes are written there
    (exclusive create) so that what is hashed is what is measured."""
    ozet = hashlib.sha256()
    with open(_ac_normal(yol), "rb") as f, (open(kopya, "xb") if kopya is not None else _Bos()) as hedef:
        for parca in iter(lambda: f.read(1 << 20), b""):
            ozet.update(parca)
            hedef.write(parca)
    return ozet.hexdigest()


class _Bos:
    """A sink that drops what it is given (no copy wanted)."""
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def write(self, _):
        pass


def _normal_dosya_degil(gt: str) -> bool:
    """True when the path exists but is not a regular file (device, folder, named pipe).

    Such a path is refused before it is hashed or opened: /dev/zero never ends
    and opening a named pipe waits for a writer, so the check would hang.
    """
    try:
        return not stat.S_ISREG(os.stat(gt).st_mode)
    except (OSError, ValueError):
        return False                               # missing: reported when measured


def _satir_etiketi(no: int, s: dict, yasak: set[str] | None) -> str:
    """"satır N (kod, kullanim)" for messages, with only values that passed the manifest rules.

    A code that is not a safe anonymous code (it may be a file name or a whole
    path), a code that carries the name or a folder name of any file of the
    manifest (``yasak``, from ``yasak_adlar``; None when a path could not be
    resolved) and an unknown group are left out: those cells are refused with
    their own message, which never repeats them either.
    """
    kod = (s.get("kod") or "").strip()
    kullanim = (s.get("kullanim") or "").strip()
    guvenli = bool(kod) and kod_hatasi(kod) is None and yasak is not None and not yol_adi_iceriyor(kod, yasak)
    parcalar = [kod] if guvenli else []
    if kullanim in KULLANIMLAR:
        parcalar.append(kullanim)
    return f"satır {no}" + (f" ({', '.join(parcalar)})" if parcalar else "")


def kopya_denetimi(satirlar: list[dict], yasak: set[str] | None = None) -> list[str]:
    """Same sheet twice: by file identity and content (SHA-256), and by family code.

    ``satirlar``: manifest rows (row number = position + 2). Returns error
    lines naming row numbers and validated codes only (``_satir_etiketi``;
    ``yasak`` defaults to the names of every file of ``satirlar``).
    Unreadable or missing files are skipped here (they are reported per row
    when measured).
    """
    if yasak is None:
        yasak = yasak_adlar(satirlar)
    hatalar: list[str] = []
    okunan = []                                    # (row label, kullanim, sha, file id, real path)
    for no, s in enumerate(satirlar, start=2):
        s[ON_OZET] = s[ON_OZET_DURUM] = None       # None: not read at the check (measured only if
        durum = (s.get("referans_durumu") or "").strip()   # still unreadable: KAYNAK_DEGISTI otherwise)
        if durum:
            try:
                s[ON_OZET_DURUM] = _sha256(Path(durum))
            except (OSError, ValueError, KaynakDegisti):
                pass
        gt = (s.get("gt_dosyasi") or "").strip()
        if not gt:
            continue
        try:
            st = os.stat(gt)
            if not stat.S_ISREG(st.st_mode):
                continue                           # refused in manifest_oku, never opened
            s[ON_OZET] = _sha256(Path(gt))
            okunan.append((_satir_etiketi(no, s, yasak), (s.get("kullanim") or "").strip(),
                           s[ON_OZET], (st.st_dev, st.st_ino), os.path.realpath(gt)))
        except (OSError, ValueError, KaynakDegisti):
            continue
    gruplar: dict[str, list] = {}
    for kayit in okunan:
        gruplar.setdefault(kayit[2], []).append(kayit)
    for ayni in gruplar.values():
        for k, a in enumerate(ayni):
            for b in ayni[k + 1:]:
                ne = "aynı dosya" if a[3] == b[3] or a[4] == b[4] else "aynı içerik (SHA-256)"
                yer = f"{a[0]} ve {b[0]}"
                if a[1] not in KULLANIMLAR or b[1] not in KULLANIMLAR:
                    # the group itself is refused separately; the copy is an error in any group
                    hatalar.append(f"{yer}: {ne} iki satırda; iki kez sayılırdı")
                elif a[1] != b[1]:
                    hatalar.append(f"{yer}: {ne} hem holdout hem gelistirme grubunda")
                else:
                    hatalar.append(f"{yer}: {ne} aynı grupta iki kez; iki kez sayılırdı")
    aileler: dict[str, dict[str, list[int]]] = {}
    for no, s in enumerate(satirlar, start=2):
        aile = (s.get("aile") or "").strip()
        if aile and not KOD_DESENI.fullmatch(aile):
            continue                               # reported by manifest_oku
        if aile:
            aileler.setdefault(kod_anahtari(aile), {}).setdefault((s.get("kullanim") or "").strip(), []).append(no)
    for aile, kullanimlar in aileler.items():
        if len(set(kullanimlar) & set(KULLANIMLAR)) > 1:
            satir = ", ".join(str(n) for k in KULLANIMLAR for n in kullanimlar.get(k, []))
            hatalar.append(f"satırlar {satir}: aynı aile kodu hem holdout hem gelistirme grubunda")
    return hatalar


# Letters that NFKD does not decompose, compared as the ASCII a code could spell them with.
_ASCII_ESI = str.maketrans({"ı": "i", "ø": "o", "æ": "ae", "œ": "oe", "đ": "d", "ð": "d", "ł": "l",
                            "þ": "th", "ŋ": "n", "ħ": "h"})


def ad_anahtari(ad: str) -> str:
    """Comparison form of a name against an anonymous code (codes are ASCII): NFKD, accents
    removed, casefold, and the few letters NFKD keeps mapped to ASCII. "İSTANBUL", "ŞANTİYE",
    "Göteborg", "Ørsted" and "ıspanak" compare as "istanbul", "santiye", "goteborg", "orsted"
    and "ispanak"; without this a folder "İSTANBUL" casefolds to "i̇stanbul" (i + combining
    dot) and the code "ISTANBUL" passed. File systems that store decomposed names (macOS) and
    composed ones give the same key."""
    ayrik = unicodedata.normalize("NFKD", ad)
    return "".join(c for c in ayrik if not unicodedata.combining(c)).casefold().translate(_ASCII_ESI)


def _yol_adlari(gt: str) -> set[str]:
    """The file's stem, the dot-separated pieces of the stem and every folder name of its path,
    as written, absolute and resolved (a link's target), in ``ad_anahtari`` form. Both "/" and
    "\\" separate folders on every system: a manifest written on Windows and read elsewhere
    keeps its folder names apart."""
    adlar = set()
    for yol in {gt, os.path.abspath(gt), os.path.realpath(gt)}:
        parcalar = [p for p in re.split(r"[\\/]+", yol) if p]
        if not parcalar:
            continue
        ad = parcalar[-1]
        kok = ad.rsplit(".", 1)[0] if "." in ad.strip(".") else ad
        adlar.add(kok)
        adlar.update(kok.split("."))
        adlar.update(p for p in parcalar[:-1] if not re.fullmatch(r"[A-Za-z]:", p))   # drive letter "C:"
    return {ad_anahtari(a).strip() for a in adlar if a.strip()} - {""}


def yasak_adlar(satirlar: list[dict]) -> set[str] | None:
    """Names no anonymous code of the manifest may carry: those of every row's GT file and
    reference-state file (``_yol_adlari``). None when a path cannot be resolved (then no code
    is repeated in any message)."""
    adlar: set[str] = set()
    try:
        for s in satirlar:
            for alan in ("gt_dosyasi", "referans_durumu"):
                yol = (s.get(alan) or "").strip()
                if yol:
                    adlar |= _yol_adlari(yol)
    except (OSError, ValueError):
        return None
    return adlar


def yol_adi_iceriyor(deger: str, adlar: set[str]) -> bool:
    """True when an anonymous code could carry a private name (both in ``ad_anahtari`` form):
    equal to a file stem or a folder name, containing one that has 3 or more characters (a
    short person name such as a three-letter folder), or sharing 4 or more consecutive
    characters with one. Names of 1-2 characters are compared for equality only: as substrings
    they would refuse nearly every code (a folder "T" or "B" against B001)."""
    v = ad_anahtari(deger)
    dortlu = {v[i:i + 4] for i in range(len(v) - 3)}
    return any(v == ad or (len(ad) >= 3 and ad in v) or any(d in ad for d in dortlu) for ad in adlar)


def manifest_oku(yol: Path) -> list[dict]:
    try:
        with open(yol, encoding="utf-8-sig", newline="") as f:
            satirlar = list(csv.DictReader(f))
    except OSError as exc:
        raise SystemExit(f"Manifest okunamadı ({hata_kodu(exc)}).") from None
    except (UnicodeDecodeError, csv.Error):
        raise SystemExit("Manifest okunamadı (OKUMA_HATASI): UTF-8 CSV olmalı.") from None
    hatalar, kodlar = [], {}
    for no, s in enumerate(satirlar, start=2):
        eksik = [k for k in ("kod", "gt_dosyasi", "birim", "kolon", "kiris", "kullanim") if not (s.get(k) or "").strip()]
        if eksik:
            hatalar.append(f"satır {no}: boş sütun {', '.join(eksik)}")
        if (s.get("kullanim") or "").strip() not in KULLANIMLAR:
            hatalar.append(f"satır {no}: kullanim holdout ya da gelistirme olmalı")
        if (s.get("birim") or "").strip() not in ("mm", "cm", "m", "etiket"):
            hatalar.append(f"satır {no}: birim mm, cm, m ya da etiket olmalı")
        kod = (s.get("kod") or "").strip()
        if not kod:
            continue
        neden = kod_hatasi(kod)
        if neden:
            hatalar.append(f"satır {no}: {neden}")
            continue
        anahtar = kod_anahtari(kod)
        if anahtar in kodlar:
            hatalar.append(f"satır {no}: kod satır {kodlar[anahtar]} ile aynı dosyayı adlandırır "
                           "(büyük/küçük harf ve Unicode eşdeğerliği dahil): iki kez")
        else:
            kodlar[anahtar] = no
    # Every file name of the manifest, not only the row's own (Codex N1: a code equal to another
    # row's GT file name was published). Messages name the row, never the other row or the name.
    yasak = yasak_adlar(satirlar)
    for no, s in enumerate(satirlar, start=2):
        for alan in ANONIM_ALANLAR[1:]:
            deger = (s.get(alan) or "").strip()
            if deger and not KOD_DESENI.fullmatch(deger):
                hatalar.append(f"satır {no}: {alan} güvenli anonim kod değil (kod ile aynı kural)")
        gt = (s.get("gt_dosyasi") or "").strip()
        if gt and _normal_dosya_degil(gt):
            hatalar.append(f"satır {no}: GT dosyası normal bir dosya değil (aygıt, klasör ya da adlandırılmış boru)")
        durum = (s.get("referans_durumu") or "").strip()
        if durum and _normal_dosya_degil(durum):
            hatalar.append(f"satır {no}: referans_durumu normal bir dosya değil (aygıt, klasör ya da adlandırılmış boru)")
        for alan in ANONIM_ALANLAR:
            deger = (s.get(alan) or "").strip()
            if not deger or not KOD_DESENI.fullmatch(deger):
                continue
            if yasak is None:
                hatalar.append(f"satır {no}: {alan} denetlenemedi (manifestteki bir dosya yolu çözülemedi)")
            elif yol_adi_iceriyor(deger, yasak):
                hatalar.append(f"satır {no}: {alan} GT dosyasının adını ya da bir klasör adını içeriyor; "
                               "anonim kod kullanın")
    hatalar.extend(kopya_denetimi(satirlar, yasak))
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
    """Per-sheet result, whitelisted field by field: counts, metrics, cm values and drawing
    handles (they name drawing objects, not people). No GT file name (``dosya`` becomes the
    code), no region corners in drawing coordinates (only ``bolge_boyutu_cm``), no free-text
    reasons of the reference states (only their handles), nothing a later field adds."""
    temiz: dict = {"dosya": kod}
    for alan in SONUC_ALANLARI:
        if alan in sonuc:
            temiz[alan] = sonuc[alan]
    temiz["gt_uyarilari"] = [{"tur": u.get("tur"), "handle": u.get("handle")} for u in sonuc.get("gt_uyarilari") or []]
    for alan in OLCUM_ALANLARI:
        if isinstance(sonuc.get(alan), dict):
            temiz[alan] = {a: sonuc[alan][a] for a in METRIK_ALANLARI if a in sonuc[alan]}
    if isinstance(sonuc.get("referans_durumu"), dict):
        # tools/benchmark.py refuses keys that are not handles; a result built elsewhere keeps
        # only handle-shaped keys and the known empty-reference types, never free text
        temiz["referans_durumu"] = {}
        for durum, degerler in sonuc["referans_durumu"].items():
            if durum in DURUM_DESENLERI:
                temiz["referans_durumu"][durum] = sorted(
                    str(h) for h in degerler if DURUM_DESENLERI[durum].fullmatch(str(h)))
            elif durum == "dogrulanmis_bos":
                temiz["referans_durumu"][durum] = sorted(str(t) for t in degerler if t in DOGRULANMIS_BOS_TURLERI)
    return temiz


def hata_kodu(exc: BaseException) -> str:
    """Category of an exception for anonymous output; its text (paths) never leaves."""
    if isinstance(exc, FileNotFoundError):
        return "DOSYA_YOK"
    if isinstance(exc, PermissionError):
        return "IZIN_YOK"
    if isinstance(exc, (OSError, UnicodeError)):
        return "OKUMA_HATASI"
    try:
        from ezdxf.lldxf.const import DXFError
        if isinstance(exc, DXFError):
            return "OKUMA_HATASI"
    except ImportError:
        pass
    if any(t.__name__ == "DwgDonusumHatasi" for t in type(exc).__mro__):
        return "OKUMA_HATASI"
    return "BEKLENMEYEN"


def yazma_kodu(exc: OSError) -> str:
    """Category of a failed output write (DOSYA_YOK, IZIN_YOK, YAZMA_HATASI); never its text."""
    kod = hata_kodu(exc)
    return "YAZMA_HATASI" if kod == "OKUMA_HATASI" else kod


def _icinde(yol: Path, klasor: Path) -> bool:
    a, b = os.path.realpath(yol), os.path.realpath(klasor)
    return a == b or a.startswith(b.rstrip(os.sep) + os.sep)


def _yeni_dosya(yol: Path, veri) -> None:
    """Write JSON into a file that must not exist yet (exclusive create: never overwrites)."""
    with open(yol, "x", encoding="utf-8") as f:
        f.write(json.dumps(veri, ensure_ascii=False, indent=2, default=str))


def calistir(manifest: Path, cikti: Path, ozel_gunluk: Path | None = None) -> dict:
    """Measure every manifest row; write anonymous records and the summary (module docstring).

    ``ozel_gunluk``: optional private file (must not exist, may not be inside
    ``cikti``) that receives the full exception text and traceback of every
    row that failed; nothing detailed is written anywhere else.
    """
    from tools import benchmark
    satirlar = manifest_oku(manifest)
    # checked before anything is measured; an existing folder is never written into
    if cikti.exists() or cikti.is_symlink():
        raise SystemExit("Çıktı klasörü zaten var; üzerine yazılmaz (yeni bir klasör adı verin).")
    if ozel_gunluk is not None and _icinde(ozel_gunluk, cikti):
        raise SystemExit("Özel günlük çıktı klasörünün içinde olamaz: çıktı paylaşılabilir, günlük özeldir.")
    gunluk = None
    if ozel_gunluk is not None:
        try:
            gunluk = open(ozel_gunluk, "x", encoding="utf-8")
        except OSError as exc:
            raise SystemExit(f"Özel günlük açılamadı ({yazma_kodu(exc)}); var olan dosyanın üzerine yazılmaz.") from None
    try:
        cikti.mkdir(parents=True, exist_ok=False)
        paftalar = cikti / PAFTA_KLASORU
        paftalar.mkdir()
        kayitlar = [_olc_satir(benchmark, s, paftalar, gunluk) for s in satirlar]
        ozet = {"aciklama": "Gerçek paftalarda insan işaretli referansa göre; holdout ve geliştirme ayrı. "
                            "Geliştirme paftalarının sayıları bağımsız doğruluk değildir.",
                "eslestirme_protokolu": ESLESTIRME_PROTOKOLU,
                "metrik_tanimi": METRIK_TANIMI,
                "wilson_notu": WILSON_NOTU,
                "kopya_denetimi": {
                    "yontem": "Ölçümden önce: aynı dosya (gerçek yol, aygıt+düğüm) ve aynı içerik (SHA-256) iki "
                              "grupta ya da bir grupta iki kez reddedildi; aynı aile kodu iki grupta reddedildi. "
                              "Ölçülen baytlar denetlenen baytlardır: her satır ölçümden hemen önce özel bir "
                              "geçici kopyaya bir kez okunup özeti karşılaştırıldı; değişen satır ölçülmedi "
                              "(KAYNAK_DEGISTI).",
                    "aile_kodu_olmayan_satir": sum(1 for s in satirlar if not (s.get("aile") or "").strip()),
                    **({"uyari": AILE_UYARISI} if any(not (s.get("aile") or "").strip() for s in satirlar) else {})},
                "toplam": topla(kayitlar),
                "olculmeyen": {k["kod"]: {"durum": k["durum"], "kod": k["neden_kodu"]}
                               for k in kayitlar if k["durum"] != "TAMAM"}}
        _yeni_dosya(cikti / OZET_DOSYASI, ozet)
    except OSError as exc:
        # The output folder or the private log cannot be written (no right, disk full): the
        # exception text and its traceback name the folder, so only the category is printed.
        try:
            _gunluge_yaz(gunluk, {"kod": "-", "durum": "HATA", "neden_kodu": "CIKTI_YAZILAMADI"}, exc)
        except OSError:
            pass
        raise SystemExit(f"Çıktı yazılamadı ({yazma_kodu(exc)}); ölçüm durduruldu, çıktı klasörü eksik "
                         "kalmış olabilir. Ayrıntı yalnız özel günlükte.") from None
    finally:
        if gunluk is not None:
            gunluk.close()
    return ozet


def _olc_satir(benchmark, s: dict, paftalar: Path, gunluk) -> dict:
    """One manifest row -> its anonymous record (written at once); a failure never stops the others."""
    kod = s["kod"].strip()
    kayit = {"kod": kod, "kullanim": s["kullanim"].strip(), "isaretleyen": (s.get("isaretleyen") or "").strip(),
             "ofis": (s.get("ofis") or "").strip(), "aile": (s.get("aile") or "").strip()}
    t0 = time.perf_counter()
    dondurulmus = None
    try:
        args = _args(s)
        dondurulmus = Path(tempfile.mkdtemp(prefix="sca-bench-gt-"))
        _dondur(s, args, dondurulmus)
        kayit["sonuc"] = anonim(benchmark.calistir(args), kod)
        kayit["durum"] = "TAMAM"
    except KaynakDegisti as exc:
        kayit["durum"], kayit["neden_kodu"] = "OLCULMEDI", KAYNAK_DEGISTI
        _gunluge_yaz(gunluk, kayit, exc)
    except SystemExit as exc:
        red = getattr(exc, "kod", None)    # the tool's own refusals carry a stable code
        kayit["durum"], kayit["neden_kodu"] = ("OLCULMEDI", red) if red else ("HATA", "BEKLENMEYEN")
        _gunluge_yaz(gunluk, kayit, exc)
    except Exception as exc:               # one sheet's failure must not hide the others
        kayit["durum"], kayit["neden_kodu"] = "HATA", hata_kodu(exc)
        _gunluge_yaz(gunluk, kayit, exc)
    finally:
        if dondurulmus is not None:        # also on Ctrl+C: the private copies never stay behind
            shutil.rmtree(dondurulmus, ignore_errors=True)
    kayit["sure_s"] = round(time.perf_counter() - t0, 2)
    _yeni_dosya(paftalar / f"{kod}.json", kayit)
    print(f"{kod}: {'tamam' if kayit['durum'] == 'TAMAM' else kayit['durum'] + ' ' + kayit['neden_kodu']}", flush=True)
    return kayit


def _dondur(s: dict, args, klasor: Path) -> None:
    """Point ``args`` at private copies of the row's GT and reference-state files whose bytes are
    the bytes the manifest check hashed (module docstring); raise KaynakDegisti otherwise.

    A row with no GT path (a test double) is left as it is. An OSError while reading (the file
    is gone, no right) propagates and is reported with its category, as before.
    """
    for alan, ozellik, on_anahtar, ad in (("gt_dosyasi", "gt", ON_OZET, "gt"),
                                          ("referans_durumu", "referans_durumu", ON_OZET_DURUM, "durum")):
        yol = (s.get(alan) or "").strip()
        if not yol:
            continue
        uzanti = re.fullmatch(r"\.[A-Za-z0-9]{1,8}", Path(yol.replace("\\", "/")).suffix)
        kopya = klasor / (ad + (uzanti.group(0).lower() if uzanti else ""))
        ozet = _sha256(Path(yol), kopya)
        if ozet != s.get(on_anahtar):
            raise KaynakDegisti(f"{alan} ön kontrolden sonra değişti ya da o sırada okunamamıştı")
        setattr(args, ozellik, str(kopya))


def _gunluge_yaz(gunluk, kayit: dict, exc: BaseException) -> None:
    """Full diagnostics, only into the private log the user chose (none by default)."""
    if gunluk is None:
        return
    gunluk.write(f"== {kayit['kod']}: {kayit['durum']} {kayit['neden_kodu']}\n")
    gunluk.write("".join(traceback.format_exception(exc)))
    gunluk.write("\n")
    gunluk.flush()


def sablon_yaz(yol: Path) -> None:
    try:
        f = open(yol, "x", encoding="utf-8", newline="")
    except FileExistsError:
        raise SystemExit("Şablon dosyası zaten var; üzerine yazılmaz.") from None
    with f:
        w = csv.writer(f)
        w.writerow(SUTUNLAR)
        # the GT file is not named after the code: the code check cannot tell a file named after an
        # anonymous code from a code derived from a private file name, and refuses both
        w.writerow(["B001", "/özel/klasör/pafta_gt.dwg", "cm", "KOLON", "KIRIS", "PERDE", "AKS", "",
                    "M1", "O1", "holdout", "örnek satır: silin", "A1"])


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
    if ozet.get("kopya_denetimi", {}).get("uyari"):
        print(f"\nUYARI: {ozet['kopya_denetimi']['uyari']}")
    if ozet["olculmeyen"]:
        print("\nölçülmeyen: " + ", ".join(f"{k} {v['durum']} {v['kod']}" for k, v in ozet["olculmeyen"].items()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("manifest", type=Path, nargs="?")
    ap.add_argument("--cikti", type=Path, help="new directory (must not exist): ozet.json and paftalar/<kod>.json")
    ap.add_argument("--sablon", type=Path, help="write an empty manifest template and stop")
    ap.add_argument("--ozel-gunluk", type=Path,
                    help="new private file for full error texts and tracebacks (never inside --cikti)")
    args = ap.parse_args(argv)
    if args.sablon:
        sablon_yaz(args.sablon)
        return
    if args.manifest is None or args.cikti is None:
        ap.error("manifest and --cikti are required")
    _yazdir(calistir(args.manifest, args.cikti, args.ozel_gunluk))


if __name__ == "__main__":
    main()
