"""Static dependency audit of a built Windows package (no third-party modules).

Reads the import tables (normal and delay-load) of every .exe/.dll/.pyd in the
package and splits each imported DLL into: shipped in the package, Windows API
set (``api-ms-win-*``, ``ext-ms-*``), or expected from the operating system.
On Windows, every operating-system DLL must exist in %SystemRoot%\\System32;
none of them may be a Python or Visual C++ runtime DLL (those must be shipped,
so the package runs where neither is installed).

Also prints a manifest digest (SHA-256 over "relative/path<TAB>sha256" lines,
sorted by path) so the audited bytes can be matched to a downloaded artifact.

Usage: python windows_bagimlilik_denetimi.py <package folder> [--json out.json]
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import sys
from pathlib import Path

_PE = (".exe", ".dll", ".pyd")
# Runtimes that must never be expected from the system.
_PAKETTE_OLMALI = ("python", "vcruntime", "msvcp", "ucrtbase", "concrt", "vcomp")


def importlar(yol: Path) -> list[tuple[str, str]]:
    b = yol.read_bytes()
    if b[:2] != b"MZ":
        return []
    pe = struct.unpack_from("<I", b, 0x3C)[0]
    if b[pe:pe + 4] != b"PE\0\0":
        return []
    nsec = struct.unpack_from("<H", b, pe + 6)[0]
    opt_boy = struct.unpack_from("<H", b, pe + 20)[0]
    opt = pe + 24
    dd = opt + (112 if struct.unpack_from("<H", b, opt)[0] == 0x20B else 96)
    bolumler = []
    for i in range(nsec):
        vsz, va, rsz, rp = struct.unpack_from("<IIII", b, opt + opt_boy + 40 * i + 8)
        bolumler.append((va, max(vsz, rsz), rp))

    def ofs(rva):
        for va, sz, rp in bolumler:
            if va <= rva < va + sz:
                return rva - va + rp
        return None

    adlar = []
    for idx, adim, isim, tur in ((1, 20, 12, "normal"), (13, 32, 4, "delay")):
        rva = struct.unpack_from("<I", b, dd + 8 * idx)[0]
        o = ofs(rva) if rva else None
        while o is not None:
            kayit = b[o:o + adim]
            if len(kayit) < adim or not any(kayit):
                break
            n = ofs(struct.unpack_from("<I", kayit, isim)[0] or 0)
            if n is not None:
                adlar.append((b[n:b.index(b"\0", n)].decode("ascii", "replace"), tur))
            o += adim
    return adlar


def manifest(kok: Path) -> tuple[str, int]:
    satirlar = sorted(
        f"{p.relative_to(kok).as_posix()}\t{hashlib.sha256(p.read_bytes()).hexdigest()}\n"
        for p in kok.rglob("*") if p.is_file())
    return hashlib.sha256("".join(satirlar).encode("utf-8")).hexdigest(), len(satirlar)


def denetle(kok: Path) -> dict:
    dosyalar = [p for p in kok.rglob("*") if p.suffix.lower() in _PE]
    paket = {p.name.lower() for p in dosyalar}
    sistem: dict[str, set[str]] = {}
    for p in dosyalar:
        for ad, tur in importlar(p):
            k = ad.lower()
            if k in paket or k.startswith(("api-ms-win-", "ext-ms-")):
                continue
            sistem.setdefault(k, set()).add(p.name + (" (delay)" if tur == "delay" else ""))
    system32 = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32"
    windows = sys.platform == "win32"
    eksik = sorted(k for k in sistem if windows and not (system32 / k).is_file())
    yanlis = sorted(k for k in sistem if k.startswith(_PAKETTE_OLMALI))
    ozet, adet = manifest(kok)
    return {
        "manifest_sha256": ozet, "files": adet, "pe_files": len(dosyalar),
        "system_dlls": {k: sorted(v) for k, v in sorted(sistem.items())},
        "checked_against": str(system32) if windows else None,
        "missing_from_system32": eksik,
        "runtime_expected_from_system": yanlis,
        "status": "passed" if not eksik and not yanlis else "failed",
    }


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cikti = None
    if "--json" in argv:
        i = argv.index("--json")
        cikti = Path(argv[i + 1])
        del argv[i:i + 2]
    sonuc = denetle(Path(argv[0]))
    metin = json.dumps(sonuc, ensure_ascii=False, indent=1)
    if cikti:
        cikti.write_text(metin, encoding="utf-8")
    print(f"manifest {sonuc['manifest_sha256']} ({sonuc['files']} files, {sonuc['pe_files']} PE)")
    print(f"system DLLs expected: {len(sonuc['system_dlls'])}: {', '.join(sonuc['system_dlls'])}")
    print(f"missing from System32: {sonuc['missing_from_system32'] or 'none'}")
    print(f"runtimes expected from the system: {sonuc['runtime_expected_from_system'] or 'none'}")
    return 0 if sonuc["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
