"""Lowest glibc a packaged Linux tree can start on.

  python paketleme/glibc_tabani.py <dist-dir> [--en-fazla 2.39]

Reads the versioned glibc symbols every ELF file in the tree imports
(``objdump -T``) and prints the highest ``GLIBC_x.y`` found, with the file
that needs it. With ``--en-fazla`` the exit code is 1 when the tree needs a
newer glibc than stated: a package built on a newer runner image then fails
in CI instead of on a user's machine ("GLIBC_2.43 not found").

The system C library is never bundled; this only measures the requirement.
"""
import re
import subprocess
import sys
from pathlib import Path

_SURUM = re.compile(rb"GLIBC_(\d+)\.(\d+)(?:\.(\d+))?\b")


def _elf_mi(yol: Path) -> bool:
    try:
        with yol.open("rb") as f:
            return f.read(4) == b"\x7fELF"
    except OSError:
        return False


def glibc_tabani(kok: Path):
    """Return ((major, minor, patch), file) of the newest glibc symbol needed, or (None, None)."""
    en_yuksek, sahibi = None, None
    for yol in sorted(p for p in kok.rglob("*") if p.is_file() and not p.is_symlink()):
        if not _elf_mi(yol):
            continue
        sonuc = subprocess.run(["objdump", "-T", str(yol)], capture_output=True, check=False)
        for satir in sonuc.stdout.splitlines():
            if b"*UND*" not in satir:
                continue  # only imported symbols are a requirement
            for m in _SURUM.finditer(satir):
                surum = (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))
                if en_yuksek is None or surum > en_yuksek:
                    en_yuksek, sahibi = surum, yol
    return en_yuksek, sahibi


def _ayristir(metin: str):
    parcalar = [int(x) for x in metin.split(".")]
    return tuple(parcalar + [0] * (3 - len(parcalar)))


def main(argv) -> int:
    kok = Path(argv[0])
    sinir = _ayristir(argv[argv.index("--en-fazla") + 1]) if "--en-fazla" in argv else None
    surum, sahibi = glibc_tabani(kok)
    if surum is None:
        print("no versioned glibc import found (not a Linux tree, or objdump missing)")
        return 1 if sinir is not None else 0
    metin = ".".join(str(x) for x in (surum if surum[2] else surum[:2]))
    print(f"glibc >= {metin} required by {sahibi.relative_to(kok)}")
    if sinir is not None and surum > sinir:
        print(f"FAILED: the package must start on glibc {argv[argv.index('--en-fazla') + 1]}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
