"""Lowest glibc a packaged Linux tree can start on.

  python paketleme/glibc_tabani.py <dist-dir> [--en-fazla 2.39] [--zorunlu REL]... [--json OUT]
  python paketleme/glibc_tabani.py --oz-sinama

For every ELF file in the tree this reads the version requirements the dynamic
loader itself checks before it starts a program ("this file needs GLIBC_2.38
from libc.so.6": the DT_VERNEED table) and prints the highest ``GLIBC_x.y``
with the file that needs it. With ``--en-fazla`` the exit code is 1 when the
tree needs a newer glibc than stated, so a package built on a newer runner
image fails in CI instead of on a user's machine ("GLIBC_2.43 not found").

The check fails closed. Exit code 2 means "could not be determined" and is as
much a failure as 1: no ELF file found, a file that cannot be read, an ELF
file that cannot be parsed, a required file (``--zorunlu``) that is missing or
is not ELF, a component of glibc itself inside the tree (``GLIBC_PRIVATE``),
or a malformed argument. The ELF files are parsed here, in Python: no external
tool whose absence or error could be mistaken for "nothing required".

Two views of each file must agree: the dynamic segment (what the loader reads)
and, when the file still has section headers, the ``.gnu.version_r`` section
(what binutils prints). A difference is reported as a damaged file.

The system C library is never bundled; this only measures the requirement.
It says nothing about whether the program works on a given desktop.
"""
import json
import re
import struct
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ELF_IMZA = b"\x7fELF"
PT_LOAD, PT_DYNAMIC = 1, 2
DT_NULL, DT_NEEDED, DT_STRTAB, DT_STRSZ = 0, 1, 5, 10
DT_VERNEED, DT_VERNEEDNUM = 0x6FFFFFFE, 0x6FFFFFFF
SHT_GNU_VERNEED = 0x6FFFFFFE
VER_FLG_WEAK = 0x2
_GLIBC = re.compile(r"GLIBC_(\d+)\.(\d+)(?:\.(\d+))?\Z")

CIKIS_TAMAM, CIKIS_SINIR_ASILDI, CIKIS_BELIRLENEMEDI = 0, 1, 2


class ElfHatasi(Exception):
    """An ELF file that cannot be read as the loader would read it."""


@dataclass(frozen=True)
class Gereksinim:
    kutuphane: str   # the library the version must come from, e.g. libc.so.6
    surum: str       # the version name, e.g. GLIBC_2.38
    zayif: bool      # VER_FLG_WEAK: every reference to it is weak


@dataclass(frozen=True)
class ElfBilgi:
    bit: int                  # 32 or 64
    makine: int               # e_machine (62 = x86-64, 183 = AArch64)
    dinamik: bool             # has a dynamic segment (a static file needs no library)
    gerekli: tuple            # DT_NEEDED names
    gereksinimler: tuple      # Gereksinim, in file order
    bolum_denetlendi: bool    # .gnu.version_r was present and equal to the loader's view


class _Okur:
    def __init__(self, veri: bytes, kucuk_uclu: bool):
        self.veri = veri
        self.on = "<" if kucuk_uclu else ">"

    def al(self, bicim: str, konum: int):
        bicim = self.on + bicim
        if konum < 0 or konum + struct.calcsize(bicim) > len(self.veri):
            raise ElfHatasi(f"a table points past the end of the file (offset {konum})")
        return struct.unpack_from(bicim, self.veri, konum)

    def dize(self, konum: int, son: int) -> str:
        son = min(son, len(self.veri))
        if konum < 0 or konum >= son:
            raise ElfHatasi(f"a name points outside the string table (offset {konum})")
        bitis = self.veri.find(b"\0", konum, son)
        if bitis < 0:
            raise ElfHatasi("a name in the string table is not terminated")
        return self.veri[konum:bitis].decode("ascii", "backslashreplace")


def _verneed(okur: _Okur, konum: int, adet: int, dize_bas: int, dize_son: int):
    """Entries of one version-requirement table (Elf_Verneed / Elf_Vernaux, 16 bytes each)."""
    sonuc = []
    # Every entry occupies 16 bytes of its own: a table that claims more entries than the
    # file could hold is damaged (and would otherwise be walked for a very long time).
    en_cok = len(okur.veri) // 16
    if adet > en_cok:
        raise ElfHatasi("the version-requirement table claims more entries than the file can hold")
    for sira in range(adet):
        vn_version, vn_cnt, vn_file, vn_aux, vn_next = okur.al("HHIII", konum)
        if vn_version != 1:
            raise ElfHatasi(f"unknown version-requirement revision {vn_version}")
        if len(sonuc) + vn_cnt > en_cok:
            raise ElfHatasi("the version-requirement lists claim more entries than the file can hold")
        kutuphane = okur.dize(dize_bas + vn_file, dize_son)
        yardimci = konum + vn_aux
        for alt in range(vn_cnt):
            _hash, vna_flags, _other, vna_name, vna_next = okur.al("IHHII", yardimci)
            sonuc.append(Gereksinim(kutuphane, okur.dize(dize_bas + vna_name, dize_son),
                                    bool(vna_flags & VER_FLG_WEAK)))
            if alt + 1 < vn_cnt:
                if vna_next == 0:
                    raise ElfHatasi("a version-requirement list ends before its stated count")
                yardimci += vna_next
        if sira + 1 < adet:
            if vn_next == 0:
                raise ElfHatasi("the version-requirement table ends before its stated count")
            konum += vn_next
    return sonuc


def elf_oku(veri: bytes) -> ElfBilgi:
    """Parse the parts of an ELF image the dynamic loader uses to check versions."""
    if len(veri) < 6 or veri[:4] != ELF_IMZA:
        raise ElfHatasi("not an ELF file")
    sinif, kodlama = veri[4], veri[5]
    if sinif not in (1, 2) or kodlama not in (1, 2):
        raise ElfHatasi("unknown ELF class or byte order")
    okur = _Okur(veri, kodlama == 1)
    if sinif == 2:
        (_tur, makine, _surum, _giris, e_phoff, e_shoff, _bayrak, _ehsize,
         e_phentsize, e_phnum, e_shentsize, e_shnum, _shstrndx) = okur.al("HHIQQQIHHHHHH", 16)
        ph_bicim, ph_boy, dyn_bicim, dyn_boy, sh_bicim, sh_boy = "IIQQQQQQ", 56, "qQ", 16, "IIQQQQIIQQ", 64
    else:
        (_tur, makine, _surum, _giris, e_phoff, e_shoff, _bayrak, _ehsize,
         e_phentsize, e_phnum, e_shentsize, e_shnum, _shstrndx) = okur.al("HHIIIIIHHHHHH", 16)
        ph_bicim, ph_boy, dyn_bicim, dyn_boy, sh_bicim, sh_boy = "IIIIIIII", 32, "iI", 8, "IIIIIIIIII", 40
    if e_phnum == 0xFFFF:
        raise ElfHatasi("more program headers than this reader supports")
    if e_phnum and e_phentsize != ph_boy:
        raise ElfHatasi(f"unexpected program-header size {e_phentsize}")

    yukler, dinamik = [], None
    for i in range(e_phnum):
        alan = okur.al(ph_bicim, e_phoff + i * e_phentsize)
        if sinif == 2:
            p_type, _f, p_offset, p_vaddr, _pa, p_filesz = alan[:6]
        else:
            p_type, p_offset, p_vaddr, _pa, p_filesz = alan[:5]
        if p_type == PT_LOAD:
            yukler.append((p_vaddr, p_offset, p_filesz))
        elif p_type == PT_DYNAMIC:
            if dinamik is not None:
                raise ElfHatasi("more than one dynamic segment")
            dinamik = (p_offset, p_filesz)

    def dosya_konumu(adres: int) -> int:
        for vaddr, offset, filesz in yukler:
            if vaddr <= adres < vaddr + filesz:
                return adres - vaddr + offset
        raise ElfHatasi(f"address {adres:#x} is not inside any loaded segment")

    gerekli, gereksinimler = [], []
    if dinamik is not None:
        etiketler = {}
        gerekli_konumlar = []
        konum, son = dinamik[0], dinamik[0] + dinamik[1]
        bitti = False
        while konum + dyn_boy <= son:
            d_tag, d_val = okur.al(dyn_bicim, konum)
            konum += dyn_boy
            if d_tag == DT_NULL:
                bitti = True
                break
            if d_tag == DT_NEEDED:
                gerekli_konumlar.append(d_val)
            elif d_tag in (DT_STRTAB, DT_STRSZ, DT_VERNEED, DT_VERNEEDNUM):
                if d_tag in etiketler:
                    raise ElfHatasi(f"dynamic entry {d_tag:#x} is repeated")
                etiketler[d_tag] = d_val
        if not bitti:
            raise ElfHatasi("the dynamic segment has no end marker")
        if gerekli_konumlar or DT_VERNEED in etiketler:
            if DT_STRTAB not in etiketler or DT_STRSZ not in etiketler:
                raise ElfHatasi("the dynamic segment names libraries but has no string table")
            dize_bas = dosya_konumu(etiketler[DT_STRTAB])
            dize_son = dize_bas + etiketler[DT_STRSZ]
            gerekli = [okur.dize(dize_bas + k, dize_son) for k in gerekli_konumlar]
            if (DT_VERNEED in etiketler) != (DT_VERNEEDNUM in etiketler):
                raise ElfHatasi("the version-requirement table and its count do not come together")
            if DT_VERNEED in etiketler:
                gereksinimler = _verneed(okur, dosya_konumu(etiketler[DT_VERNEED]),
                                         etiketler[DT_VERNEEDNUM], dize_bas, dize_son)

    # Second view: the .gnu.version_r section, when the file kept its section headers.
    bolum_denetlendi = False
    if e_shoff:
        if e_shentsize != sh_boy:
            raise ElfHatasi(f"unexpected section-header size {e_shentsize}")
        adet = e_shnum or okur.al(sh_bicim, e_shoff)[5]  # sh_size of section 0 holds a large count
        bolumler = [okur.al(sh_bicim, e_shoff + i * sh_boy) for i in range(adet)]
        bolum_gereksinimleri = None
        for bolum in bolumler:
            if bolum[1] != SHT_GNU_VERNEED:
                continue
            if bolum_gereksinimleri is not None:
                raise ElfHatasi("more than one version-requirement section")
            sh_offset, sh_link, sh_info = bolum[4], bolum[6], bolum[7]
            if sh_link >= len(bolumler):
                raise ElfHatasi("the version-requirement section names no string table")
            dizeler = bolumler[sh_link]
            bolum_gereksinimleri = _verneed(okur, sh_offset, sh_info, dizeler[4], dizeler[4] + dizeler[5])
        if bolum_gereksinimleri is not None or gereksinimler:
            if sorted(map(repr, bolum_gereksinimleri or [])) != sorted(map(repr, gereksinimler)):
                raise ElfHatasi("the dynamic segment and the .gnu.version_r section state different requirements")
            bolum_denetlendi = True

    return ElfBilgi(32 if sinif == 1 else 64, makine, dinamik is not None, tuple(gerekli),
                    tuple(gereksinimler), bolum_denetlendi)


def glibc_surumu(ad: str):
    """(major, minor, patch) of a ``GLIBC_x.y[.z]`` version name, else None."""
    m = _GLIBC.match(ad)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)) if m else None


def agaci_tara(kok: Path) -> dict:
    """Examine every regular file under ``kok``; nothing is skipped silently."""
    kayit = {"kok": str(kok), "dosya": 0, "elf": [], "hatalar": [], "baglanti": 0, "adlar": []}
    if not kok.is_dir():
        kayit["hatalar"].append({"dosya": ".", "hata": "the directory does not exist"})
        return kayit
    adlar = set()
    for yol in sorted(kok.rglob("*")):
        goreli = yol.relative_to(kok).as_posix()
        if yol.is_symlink():
            kayit["baglanti"] += 1   # its target is examined where it really is
            adlar.add(yol.name)
            continue
        if not yol.is_file():
            continue
        kayit["dosya"] += 1
        adlar.add(yol.name)
        try:
            with yol.open("rb") as f:
                bas = f.read(4)
                if bas != ELF_IMZA:
                    continue
                veri = bas + f.read()
        except OSError as hata:
            kayit["hatalar"].append({"dosya": goreli, "hata": f"cannot be read: {type(hata).__name__}"})
            continue
        try:
            bilgi = elf_oku(veri)
        except ElfHatasi as hata:
            kayit["hatalar"].append({"dosya": goreli, "hata": f"damaged ELF file: {hata}"})
            continue
        kayit["elf"].append({
            "dosya": goreli, "bit": bilgi.bit, "makine": bilgi.makine, "dinamik": bilgi.dinamik,
            "gerekli": list(bilgi.gerekli), "bolum_denetlendi": bilgi.bolum_denetlendi,
            "gereksinimler": [[g.kutuphane, g.surum, g.zayif] for g in bilgi.gereksinimler],
        })
    kayit["adlar"] = sorted(adlar)
    return kayit


def degerlendir(kayit: dict, sinir=None, zorunlu=()) -> dict:
    """Turn a scan into a verdict. Returns the record with ``cikis`` and ``satirlar`` added."""
    satirlar, hatalar = [], list(kayit["hatalar"])
    elfler = kayit["elf"]
    adlar = {e["dosya"] for e in elfler}
    for ad in zorunlu:
        if Path(ad).as_posix() not in adlar:
            hatalar.append({"dosya": ad, "hata": "required file is missing or was not read as ELF"})
    en_yuksek, sahipleri, ozel = None, [], []
    for e in elfler:
        for kutuphane, surum, _zayif in e["gereksinimler"]:
            if surum == "GLIBC_PRIVATE":
                ozel.append(e["dosya"])
                continue
            deger = glibc_surumu(surum)
            if deger is None:
                continue
            if en_yuksek is None or deger > en_yuksek:
                en_yuksek, sahipleri = deger, [(e["dosya"], kutuphane)]
            elif deger == en_yuksek and all(e["dosya"] != dosya for dosya, _k in sahipleri):
                sahipleri.append((e["dosya"], kutuphane))
    for ad in sorted(set(ozel)):
        hatalar.append({"dosya": ad, "hata": "needs GLIBC_PRIVATE: a part of the build machine's own "
                                             "glibc is in the tree and only works with that exact glibc"})
    dinamik = sum(1 for e in elfler if e["dinamik"])
    satirlar.append(f"ELF files examined: {len(elfler)} of {kayit['dosya']} files ({dinamik} dynamic, "
                    f"{len(elfler) - dinamik} without a dynamic segment); "
                    f"unreadable, damaged or missing: {len(hatalar)}")
    for hata in hatalar:
        satirlar.append(f"ERROR: {hata['dosya']}: {hata['hata']}")
    cikis = CIKIS_TAMAM
    if en_yuksek is None:
        satirlar.append("no versioned glibc requirement found (not a Linux tree?)")
        if sinir is not None:
            cikis = CIKIS_BELIRLENEMEDI
    else:
        metin = ".".join(str(x) for x in (en_yuksek if en_yuksek[2] else en_yuksek[:2]))
        satirlar.append(f"glibc >= {metin} required by {sahipleri[0][0]} (from {sahipleri[0][1]}); "
                        f"{len(sahipleri)} file(s) need this version")
        if sinir is not None and en_yuksek > sinir:
            satirlar.append("FAILED: the package must start on glibc "
                            + ".".join(str(x) for x in (sinir if sinir[2] else sinir[:2])))
            cikis = CIKIS_SINIR_ASILDI
    # Libraries the files name (DT_NEEDED) that are not in the tree come from the user's system.
    # Information only: which of them a desktop really has is not something a build can know.
    agactaki = set(kayit.get("adlar", ()))
    paket_disi = sorted({ad for e in elfler for ad in e["gerekli"] if ad not in agactaki})
    if paket_disi:
        satirlar.append(f"libraries expected from the system ({len(paket_disi)}): " + ", ".join(paket_disi))
    if hatalar:
        satirlar.append("FAILED: the requirement could not be determined for every file")
        cikis = CIKIS_BELIRLENEMEDI if cikis == CIKIS_TAMAM else cikis
    if not elfler and cikis == CIKIS_TAMAM and sinir is not None:
        cikis = CIKIS_BELIRLENEMEDI
    return dict(kayit, hatalar=hatalar, glibc=list(en_yuksek) if en_yuksek else None,
                sahipleri=[list(s) for s in sahipleri], paket_disi_kutuphaneler=paket_disi,
                cikis=cikis, satirlar=satirlar)


def _ayristir(metin: str):
    if not re.fullmatch(r"\d+\.\d+(\.\d+)?", metin):
        raise ValueError(metin)
    parcalar = [int(x) for x in metin.split(".")]
    return tuple(parcalar + [0] * (3 - len(parcalar)))


# --- synthetic ELF images: the self-test below and testler/test_glibc_tabani.py use them ---

def ornek_elf(gereksinimler, *, bit=64, kucuk_uclu=True, bolumlu=True, gerekli=None) -> bytes:
    """A minimal shared-object image stating the given requirements.

    ``gereksinimler``: {"libc.so.6": ["GLIBC_2.38", ("GLIBC_2.40", True)], ...}; a tuple marks
    a weak reference. Layout: ELF header, two program headers (PT_LOAD of the whole file at
    address 0, PT_DYNAMIC), string table, version-requirement table, dynamic entries and,
    with ``bolumlu``, four section headers (null, .dynstr, .gnu.version_r, .shstrtab).
    """
    on = "<" if kucuk_uclu else ">"
    dizeler = bytearray(b"\0")

    def ekle(ad: str) -> int:
        konum = len(dizeler)
        dizeler.extend(ad.encode("ascii") + b"\0")
        return konum

    tablo = bytearray()
    kutuphaneler = list(gereksinimler.items())
    for sira, (kutuphane, surumler) in enumerate(kutuphaneler):
        surumler = [s if isinstance(s, tuple) else (s, False) for s in surumler]
        son_mu = sira + 1 == len(kutuphaneler)
        tablo += struct.pack(on + "HHIII", 1, len(surumler), ekle(kutuphane), 16,
                             0 if son_mu else 16 + 16 * len(surumler))
        for alt, (surum, zayif) in enumerate(surumler):
            tablo += struct.pack(on + "IHHII", 0, VER_FLG_WEAK if zayif else 0, 2 + alt, ekle(surum),
                                 0 if alt + 1 == len(surumler) else 16)
    gerekli_konum = [ekle(ad) for ad in (gerekli if gerekli is not None else list(gereksinimler))]
    bolum_adlari = b"\0.dynstr\0.gnu.version_r\0.shstrtab\0"

    eh, ph, dyn = (64, 56, 16) if bit == 64 else (52, 32, 8)
    dize_bas = eh + 2 * ph
    tablo_bas = dize_bas + len(dizeler)
    dyn_bas = tablo_bas + len(tablo)
    girdiler = [(DT_NEEDED, k) for k in gerekli_konum] + [(DT_STRTAB, dize_bas), (DT_STRSZ, len(dizeler))]
    if kutuphaneler:
        girdiler += [(DT_VERNEED, tablo_bas), (DT_VERNEEDNUM, len(kutuphaneler))]
    girdiler.append((DT_NULL, 0))
    dinamik = b"".join(struct.pack(on + ("qQ" if bit == 64 else "iI"), t, v) for t, v in girdiler)
    adlar_bas = dyn_bas + len(dinamik)
    sh_bas = adlar_bas + len(bolum_adlari)
    sh = 64 if bit == 64 else 40
    toplam = sh_bas + (4 * sh if bolumlu else 0)

    govde = bytearray(ELF_IMZA + bytes([2 if bit == 64 else 1, 1 if kucuk_uclu else 2, 1]) + b"\0" * 9)
    if bit == 64:
        govde += struct.pack(on + "HHIQQQIHHHHHH", 3, 62, 1, 0, eh, sh_bas if bolumlu else 0, 0, eh, ph, 2,
                             sh, 4 if bolumlu else 0, 3 if bolumlu else 0)
        govde += struct.pack(on + "IIQQQQQQ", PT_LOAD, 5, 0, 0, 0, toplam, toplam, 0x1000)
        govde += struct.pack(on + "IIQQQQQQ", PT_DYNAMIC, 6, dyn_bas, dyn_bas, dyn_bas, len(dinamik), len(dinamik), 8)
    else:
        govde += struct.pack(on + "HHIIIIIHHHHHH", 3, 3, 1, 0, eh, sh_bas if bolumlu else 0, 0, eh, ph, 2,
                             sh, 4 if bolumlu else 0, 3 if bolumlu else 0)
        govde += struct.pack(on + "IIIIIIII", PT_LOAD, 0, 0, 0, toplam, toplam, 5, 0x1000)
        govde += struct.pack(on + "IIIIIIII", PT_DYNAMIC, dyn_bas, dyn_bas, dyn_bas, len(dinamik), len(dinamik), 6, 4)
    govde += dizeler + tablo + dinamik + bolum_adlari
    if bolumlu:
        def bolum(ad, tur, konum, boy, link=0, info=0):
            if bit == 64:
                return struct.pack(on + "IIQQQQIIQQ", ad, tur, 2, konum, konum, boy, link, info, 1, 0)
            return struct.pack(on + "IIIIIIIIII", ad, tur, 2, konum, konum, boy, link, info, 1, 0)
        govde += bolum(0, 0, 0, 0)
        govde += bolum(1, 3, dize_bas, len(dizeler))                                   # .dynstr (SHT_STRTAB)
        govde += bolum(9, SHT_GNU_VERNEED, tablo_bas, len(tablo), 1, len(kutuphaneler))  # .gnu.version_r
        govde += bolum(24, 3, adlar_bas, len(bolum_adlari))                            # .shstrtab
    assert len(govde) == toplam
    return bytes(govde)


def oz_sinama() -> int:
    """Negative and positive cases on synthetic trees; 0 only if every verdict is the expected one."""
    beklenen = []
    with tempfile.TemporaryDirectory(prefix="sca-glibc-") as gecici:
        kok = Path(gecici)

        def agac(ad, dosyalar):
            dizin = kok / ad
            (dizin / "_internal").mkdir(parents=True)
            for goreli, icerik in dosyalar.items():
                (dizin / goreli).write_bytes(icerik)
            return dizin

        eski = ornek_elf({"libc.so.6": ["GLIBC_2.2.5", "GLIBC_2.38"], "libm.so.6": ["GLIBC_2.29"]})
        durumlar = [
            ("2.38 under a 2.39 limit", agac("uyumlu", {"SCA": eski, "_internal/a.so": ornek_elf({"libc.so.6": ["GLIBC_2.34"]})}), CIKIS_TAMAM),
            ("exactly the limit", agac("sinirda", {"SCA": ornek_elf({"libc.so.6": ["GLIBC_2.39"]})}), CIKIS_TAMAM),
            ("2.40 in a library", agac("yeni240", {"SCA": eski, "_internal/b.so": ornek_elf({"libc.so.6": ["GLIBC_2.40"]})}), CIKIS_SINIR_ASILDI),
            ("2.43 in a library", agac("yeni243", {"SCA": eski, "_internal/libglib-2.0.so.0": ornek_elf({"libc.so.6": ["GLIBC_2.43"]})}), CIKIS_SINIR_ASILDI),
            ("2.43 only as a weak reference", agac("zayif", {"SCA": ornek_elf({"libc.so.6": ["GLIBC_2.17", ("GLIBC_2.43", True)]})}), CIKIS_SINIR_ASILDI),
            ("2.43 in a file without section headers", agac("bolumsuz", {"SCA": ornek_elf({"libc.so.6": ["GLIBC_2.43"]}, bolumlu=False)}), CIKIS_SINIR_ASILDI),
            ("2.43 in a 32-bit big-endian file", agac("buyuk_uclu", {"SCA": ornek_elf({"libc.so.6": ["GLIBC_2.43"]}, bit=32, kucuk_uclu=False)}), CIKIS_SINIR_ASILDI),
            ("truncated library", agac("kesik", {"SCA": eski, "_internal/c.so": eski[:len(eski) // 2]}), CIKIS_BELIRLENEMEDI),
            ("ELF signature only", agac("yalniz_imza", {"SCA": eski, "_internal/d.so": ELF_IMZA}), CIKIS_BELIRLENEMEDI),
            ("no ELF file at all", agac("elfsiz", {"SCA": b"#!/bin/sh\n", "_internal/e.txt": b"text"}), CIKIS_BELIRLENEMEDI),
            ("glibc's own component bundled", agac("ozel", {"SCA": eski, "_internal/libnss.so": ornek_elf({"libc.so.6": ["GLIBC_2.38", "GLIBC_PRIVATE"]})}), CIKIS_BELIRLENEMEDI),
            ("directory missing", kok / "yok", CIKIS_BELIRLENEMEDI),
        ]
        for ad, dizin, cikis in durumlar:
            sonuc = degerlendir(agaci_tara(dizin), _ayristir("2.39"), ("SCA",) if dizin.name != "yok" else ())
            beklenen.append((ad, cikis, sonuc["cikis"]))
        # A required program that is not ELF must be noticed even when the libraries are fine.
        sonuc = degerlendir(agaci_tara(kok / "uyumlu"), _ayristir("2.39"), ("SCA", "_internal/yok.so"))
        beklenen.append(("required file missing", CIKIS_BELIRLENEMEDI, sonuc["cikis"]))
    hatali = [b for b in beklenen if b[1] != b[2]]
    for ad, cikis, bulunan in beklenen:
        print(f"{'ok ' if cikis == bulunan else 'BAD'} {ad}: expected exit {cikis}, got {bulunan}")
    print(f"self-test: {len(beklenen) - len(hatali)}/{len(beklenen)} verdicts as expected")
    return CIKIS_TAMAM if not hatali else CIKIS_BELIRLENEMEDI


def main(argv) -> int:
    if argv == ["--oz-sinama"]:
        return oz_sinama()
    try:
        konumsal, sinir, zorunlu, json_yolu = [], None, [], None
        i = 0
        while i < len(argv):
            if argv[i] == "--en-fazla":
                sinir = _ayristir(argv[i + 1])
                i += 2
            elif argv[i] == "--zorunlu":
                zorunlu.append(argv[i + 1])
                i += 2
            elif argv[i] == "--json":
                json_yolu = Path(argv[i + 1])
                i += 2
            elif argv[i].startswith("--"):
                raise ValueError(argv[i])
            else:
                konumsal.append(argv[i])
                i += 1
        if len(konumsal) != 1:
            raise ValueError("one directory expected")
    except (ValueError, IndexError) as hata:
        print(f"FAILED: bad arguments ({hata}); see the module text for usage")
        return CIKIS_BELIRLENEMEDI
    sonuc = degerlendir(agaci_tara(Path(konumsal[0])), sinir, zorunlu)
    print("\n".join(sonuc["satirlar"]))
    if json_yolu is not None:
        json_yolu.write_text(json.dumps({k: v for k, v in sonuc.items() if k != "satirlar"}, indent=1),
                             encoding="utf-8")
    return sonuc["cikis"]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
