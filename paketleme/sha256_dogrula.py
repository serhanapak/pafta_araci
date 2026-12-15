"""SHA-256 list for release files: write SHA256SUMS.txt, or check files against it.

    python paketleme/sha256_dogrula.py olustur SHA256SUMS.txt dosya1 [dosya2 ...]
    python paketleme/sha256_dogrula.py dogrula SHA256SUMS.txt [klasor]

The list uses the format of GNU ``sha256sum`` / ``shasum -a 256`` (``<hex>  <name>``),
so ``shasum -a 256 -c SHA256SUMS.txt`` works too. Only bare file names are written and
accepted: an entry with a folder part is refused instead of being resolved elsewhere.
Exit code 0 = every listed file is present and matches; 1 = mismatch or missing file;
2 = usage or format error. Standard library only.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

_SATIR = re.compile(r"^([0-9a-fA-F]{64}) [ *](.+)$")


def ozet(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def _guvenli_ad(ad: str) -> bool:
    return bool(ad) and ad not in (".", "..") and "/" not in ad and "\\" not in ad and ":" not in ad


def olustur(liste: Path, dosyalar: list[Path]) -> str:
    satirlar = []
    for d in sorted(dosyalar, key=lambda p: p.name):
        if not d.is_file():
            raise FileNotFoundError(d)
        if not _guvenli_ad(d.name):
            raise ValueError(f"unsupported file name: {d.name!r}")
        satirlar.append(f"{ozet(d)}  {d.name}\n")
    adlar = [s.split("  ", 1)[1] for s in satirlar]
    if len(set(adlar)) != len(adlar):
        raise ValueError("two files with the same name")
    metin = "".join(satirlar)
    liste.write_text(metin, encoding="ascii", newline="\n")
    return metin


def oku(liste: Path) -> list[tuple[str, str]]:
    girdiler = []
    for no, satir in enumerate(liste.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not satir.strip():
            continue
        m = _SATIR.match(satir.rstrip("\r"))
        if not m or not _guvenli_ad(m.group(2)):
            raise ValueError(f"line {no}: not '<sha256>  <file name>'")
        girdiler.append((m.group(1).lower(), m.group(2)))
    if not girdiler:
        raise ValueError("empty list")
    return girdiler


def dogrula(liste: Path, klasor: Path | None = None) -> list[tuple[str, str]]:
    """Returns (name, 'OK' | 'FAILED' | 'MISSING') for every entry."""
    klasor = klasor or liste.parent
    sonuc = []
    for beklenen, ad in oku(liste):
        yol = klasor / ad
        if not yol.is_file():
            sonuc.append((ad, "MISSING"))
        else:
            sonuc.append((ad, "OK" if ozet(yol) == beklenen else "FAILED"))
    return sonuc


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[0] == "olustur":
        try:
            print(olustur(Path(argv[1]), [Path(a) for a in argv[2:]]), end="")
        except (OSError, ValueError) as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        return 0
    if len(argv) in (2, 3) and argv[0] == "dogrula":
        try:
            sonuc = dogrula(Path(argv[1]), Path(argv[2]) if len(argv) == 3 else None)
        except (OSError, ValueError) as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        for ad, durum in sonuc:
            print(f"{ad}: {durum}")
        return 0 if all(d == "OK" for _, d in sonuc) else 1
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
