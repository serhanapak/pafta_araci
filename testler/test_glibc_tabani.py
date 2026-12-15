"""The Linux package's glibc check fails closed, and the CI steps report a failed check.

Astra A02: the workflow step ``python … | tee -a "$GITHUB_STEP_SUMMARY"`` ran under the
default ``bash -e`` (no pipefail), so the step's status was tee's: a package needing
glibc 2.43 printed FAILED and the job stayed green. The checker itself also failed open
(an ``objdump`` error or an unreadable file meant "nothing required").
"""
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

from paketleme import glibc_tabani as g

KOK = Path(__file__).resolve().parents[1]
IS_AKISLARI = sorted((KOK / ".github" / "workflows").glob("*.yml"))
SINIR = (2, 39, 0)


def _agac(tmp_path, dosyalar):
    for ad, icerik in dosyalar.items():
        yol = tmp_path / ad
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_bytes(icerik)
    return tmp_path


def _karar(tmp_path, dosyalar, zorunlu=("SCA",)):
    return g.degerlendir(g.agaci_tara(_agac(tmp_path, dosyalar)), SINIR, zorunlu)


# --- reading one file -------------------------------------------------------------------------

@pytest.mark.parametrize("bit", [64, 32])
@pytest.mark.parametrize("kucuk_uclu", [True, False])
@pytest.mark.parametrize("bolumlu", [True, False])
def test_gereksinimler_her_bicimde_ayni_okunur(bit, kucuk_uclu, bolumlu):
    istenen = {"libc.so.6": ["GLIBC_2.2.5", "GLIBC_2.38", ("GLIBC_2.34", True)], "libm.so.6": ["GLIBC_2.29"]}
    bilgi = g.elf_oku(g.ornek_elf(istenen, bit=bit, kucuk_uclu=kucuk_uclu, bolumlu=bolumlu))
    assert bilgi.bit == bit and bilgi.dinamik
    assert bilgi.gerekli == ("libc.so.6", "libm.so.6")
    assert [(x.kutuphane, x.surum, x.zayif) for x in bilgi.gereksinimler] == [
        ("libc.so.6", "GLIBC_2.2.5", False), ("libc.so.6", "GLIBC_2.38", False),
        ("libc.so.6", "GLIBC_2.34", True), ("libm.so.6", "GLIBC_2.29", False)]
    # The section view exists only when the file kept its section headers.
    assert bilgi.bolum_denetlendi is bolumlu


def test_surum_adi_ayristirma():
    assert g.glibc_surumu("GLIBC_2.38") == (2, 38, 0)
    assert g.glibc_surumu("GLIBC_2.2.5") == (2, 2, 5)
    assert g.glibc_surumu("GLIBC_2.4") < g.glibc_surumu("GLIBC_2.38")     # numeric, not text order
    for ad in ("GLIBCXX_3.4.30", "GLIBC_PRIVATE", "CXXABI_1.3", "GLIBC_2.38x", "XGLIBC_2.38"):
        assert g.glibc_surumu(ad) is None


def test_kesik_dosya_hicbir_uzunlukta_sessizce_okunmaz():
    """Every proper prefix of a valid image is an error, never a smaller requirement."""
    tam = g.ornek_elf({"libc.so.6": ["GLIBC_2.17", "GLIBC_2.43"]})
    assert g.elf_oku(tam).gereksinimler
    for uzunluk in range(4, len(tam)):
        with pytest.raises(g.ElfHatasi):
            g.elf_oku(tam[:uzunluk])


def test_tek_bayt_bozulmasi_yalniz_elf_hatasi_verir():
    """A flipped byte gives either a parse or ElfHatasi: no other exception, no hang."""
    tam = bytearray(g.ornek_elf({"libc.so.6": ["GLIBC_2.17", "GLIBC_2.38"], "libm.so.6": ["GLIBC_2.29"]}))
    for konum in range(len(tam)):
        for deger in (0x00, 0xFF, tam[konum] ^ 0x01, tam[konum] ^ 0x80):
            bozuk = bytes(tam[:konum]) + bytes([deger]) + bytes(tam[konum + 1:])
            try:
                g.elf_oku(bozuk)
            except g.ElfHatasi:
                pass


def test_iki_gorunum_ayrisirsa_hata():
    """Loader view (dynamic segment) and section view must state the same requirements."""
    tam = bytearray(g.ornek_elf({"libc.so.6": ["GLIBC_2.17", "GLIBC_2.43"]}))
    e_shoff = struct.unpack_from("<Q", tam, 40)[0]
    # .gnu.version_r is section 2; its sh_info (entry count) sits 44 bytes into the header.
    struct.pack_into("<I", tam, e_shoff + 2 * 64 + 44, 0)
    with pytest.raises(g.ElfHatasi, match="different requirements"):
        g.elf_oku(bytes(tam))


def test_asiri_giris_sayisi_reddedilir():
    tam = bytearray(g.ornek_elf({"libc.so.6": ["GLIBC_2.17"]}, bolumlu=False))
    # DT_VERNEEDNUM value: last dynamic entry before DT_NULL.
    dyn_bas = struct.unpack_from("<Q", tam, 64 + 56 + 8)[0]
    konum = dyn_bas
    while struct.unpack_from("<q", tam, konum)[0] != g.DT_VERNEEDNUM:
        konum += 16
    struct.pack_into("<Q", tam, konum + 8, 2**40)
    with pytest.raises(g.ElfHatasi, match="more entries than the file can hold"):
        g.elf_oku(bytes(tam))


# --- verdict on a tree ------------------------------------------------------------------------

def test_uyumlu_agac_gecer(tmp_path):
    sonuc = _karar(tmp_path, {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.14"]}),
                              "_internal/a.so": g.ornek_elf({"libc.so.6": ["GLIBC_2.38"], "libm.so.6": ["GLIBC_2.29"]}),
                              "_internal/metin.txt": b"not ELF"})
    assert sonuc["cikis"] == g.CIKIS_TAMAM and sonuc["glibc"] == [2, 38, 0]
    assert sonuc["sahipleri"] == [["_internal/a.so", "libc.so.6"]]
    assert len(sonuc["elf"]) == 2 and sonuc["dosya"] == 3


def test_sinir_kendisi_gecer_bir_ustu_kalir(tmp_path):
    assert _karar(tmp_path / "a", {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.39"]})})["cikis"] == g.CIKIS_TAMAM
    assert _karar(tmp_path / "b", {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.40"]})})["cikis"] == g.CIKIS_SINIR_ASILDI


@pytest.mark.parametrize("surum", ["GLIBC_2.40", "GLIBC_2.43", "GLIBC_2.100", "GLIBC_3.0"])
def test_yeni_glibc_isteyen_tek_kutuphane_paketi_dusurur(tmp_path, surum):
    sonuc = _karar(tmp_path, {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.14"]}),
                              "_internal/derin/alt/libglib-2.0.so.0": g.ornek_elf({"libm.so.6": [surum]})})
    assert sonuc["cikis"] == g.CIKIS_SINIR_ASILDI
    assert sonuc["sahipleri"][0][0] == "_internal/derin/alt/libglib-2.0.so.0"
    assert any(satir.startswith("FAILED") for satir in sonuc["satirlar"])


def test_zayif_gereksinim_de_sayilir(tmp_path):
    """A weak reference would not stop the loader; the check stays on the safe side."""
    sonuc = _karar(tmp_path, {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.17", ("GLIBC_2.43", True)]})})
    assert sonuc["cikis"] == g.CIKIS_SINIR_ASILDI


@pytest.mark.parametrize("ad, icerik", [
    ("kesik", lambda: g.ornek_elf({"libc.so.6": ["GLIBC_2.17"]})[:90]),
    ("yalniz_imza", lambda: g.ELF_IMZA),
    ("bilinmeyen_sinif", lambda: g.ELF_IMZA + bytes([7, 1, 1]) + b"\0" * 60),
])
def test_bozuk_elf_sessizce_atlanmaz(tmp_path, ad, icerik):
    sonuc = _karar(tmp_path, {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.14"]}), f"_internal/{ad}.so": icerik()})
    assert sonuc["cikis"] == g.CIKIS_BELIRLENEMEDI
    assert [h["dosya"] for h in sonuc["hatalar"]] == [f"_internal/{ad}.so"]


def test_bozuk_dosya_sinir_asimini_gizlemez(tmp_path):
    """Both problems are reported; the exit code is never 0."""
    sonuc = _karar(tmp_path, {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.43"]}), "_internal/b.so": g.ELF_IMZA})
    assert sonuc["cikis"] == g.CIKIS_SINIR_ASILDI and sonuc["hatalar"]


@pytest.mark.skipif(sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0),
                    reason="POSIX izin bitleri gerekir; yönetici her dosyayı okur")
def test_okunamayan_dosya_hatadir(tmp_path):
    agac = _agac(tmp_path, {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.14"]}),
                            "_internal/gizli.so": g.ornek_elf({"libc.so.6": ["GLIBC_2.43"]})})
    gizli = agac / "_internal/gizli.so"
    gizli.chmod(0)
    try:
        sonuc = g.degerlendir(g.agaci_tara(agac), SINIR, ("SCA",))
    finally:
        gizli.chmod(0o644)
    assert sonuc["cikis"] == g.CIKIS_BELIRLENEMEDI
    assert sonuc["hatalar"][0]["dosya"] == "_internal/gizli.so"


def test_elf_olmayan_agac_ve_olmayan_dizin(tmp_path):
    assert _karar(tmp_path / "a", {"SCA": b"#!/bin/sh\n", "x.txt": b"y"})["cikis"] == g.CIKIS_BELIRLENEMEDI
    assert g.degerlendir(g.agaci_tara(tmp_path / "yok"), SINIR)["cikis"] == g.CIKIS_BELIRLENEMEDI


def test_zorunlu_dosya_eksikse_veya_elf_degilse_hata(tmp_path):
    iyi = g.ornek_elf({"libc.so.6": ["GLIBC_2.14"]})
    assert _karar(tmp_path / "a", {"SCA": iyi}, zorunlu=("SCA", "_internal/okuyucu"))["cikis"] == g.CIKIS_BELIRLENEMEDI
    assert _karar(tmp_path / "b", {"SCA": b"MZ\x90\0", "_internal/a.so": iyi})["cikis"] == g.CIKIS_BELIRLENEMEDI
    assert _karar(tmp_path / "c", {"SCA": iyi, "_internal/okuyucu": iyi},
                  zorunlu=("SCA", "_internal/okuyucu"))["cikis"] == g.CIKIS_TAMAM


def test_glibc_nin_kendi_parcasi_pakette_olamaz(tmp_path):
    sonuc = _karar(tmp_path, {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.14"]}),
                              "_internal/libnss_x.so.2": g.ornek_elf({"libc.so.6": ["GLIBC_2.38", "GLIBC_PRIVATE"]})})
    assert sonuc["cikis"] == g.CIKIS_BELIRLENEMEDI
    assert "GLIBC_PRIVATE" in sonuc["hatalar"][0]["hata"]


def test_baglanti_izlenmez_ama_adi_pakette_sayilir(tmp_path):
    if sys.platform == "win32":
        pytest.skip("simgesel bağlantı için yönetici izni gerekir")
    agac = _agac(tmp_path, {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.14"]}, gerekli=["libc.so.6", "libfoo.so.1"]),
                            "_internal/libfoo.so.1.2": g.ornek_elf({"libc.so.6": ["GLIBC_2.30"]})})
    (agac / "_internal/libfoo.so.1").symlink_to("libfoo.so.1.2")
    sonuc = g.degerlendir(g.agaci_tara(agac), SINIR, ("SCA",))
    assert sonuc["cikis"] == g.CIKIS_TAMAM and sonuc["baglanti"] == 1 and len(sonuc["elf"]) == 2
    assert sonuc["paket_disi_kutuphaneler"] == ["libc.so.6"]     # libfoo.so.1 is carried by the tree


# --- command line -----------------------------------------------------------------------------

def test_komut_satiri_cikis_kodlari(tmp_path, capsys):
    iyi = _agac(tmp_path / "iyi", {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.38"]})})
    kotu = _agac(tmp_path / "kotu", {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.43"]})})
    assert g.main([str(iyi), "--en-fazla", "2.39", "--zorunlu", "SCA", "--json", str(tmp_path / "k.json")]) == 0
    assert "glibc >= 2.38 required by SCA" in capsys.readouterr().out
    assert (tmp_path / "k.json").read_text(encoding="utf-8").startswith("{")
    assert g.main([str(kotu), "--en-fazla", "2.39"]) == 1
    assert "FAILED: the package must start on glibc 2.39" in capsys.readouterr().out
    assert g.main([str(kotu)]) == 0                       # measuring only: no limit, no verdict
    for bozuk in ([], [str(iyi), "--en-fazla"], [str(iyi), "--en-fazla", "iki"], [str(iyi), "--bilinmeyen"],
                  [str(iyi), str(kotu)]):
        assert g.main(bozuk) == 2
    capsys.readouterr()


def test_oz_sinama_gecer(capsys):
    assert g.main(["--oz-sinama"]) == 0
    assert "BAD" not in capsys.readouterr().out


# --- the workflow steps -----------------------------------------------------------------------

def _adimlar(metin):
    """Steps of a workflow file as dicts (name, if, shell, run). Small reader for these files:
    a step starts with ``      - `` and its keys are indented by eight spaces."""
    adimlar, adim, blok = [], None, None
    for satir in metin.splitlines():
        if blok is not None:
            if satir.startswith(" " * 10) or not satir.strip():
                blok.append(satir[10:])
                continue
            adim["run"] = "\n".join(blok).rstrip() + "\n"
            blok = None
        m = re.match(r"      - (.*)$", satir)
        if m:
            adim = {}
            adimlar.append(adim)
            satir = "        " + m.group(1)
        m = re.match(r"        (name|if|shell|run|uses): ?(.*)$", satir)
        if m and adim is not None:
            anahtar, deger = m.groups()
            if anahtar == "run" and deger in ("|", "|-", ">"):
                blok = []
            else:
                if len(deger) > 1 and deger[0] == deger[-1] and deger[0] in "'\"":
                    deger = deger[1:-1]
                adim[anahtar] = deger
    if blok is not None:
        adim["run"] = "\n".join(blok).rstrip() + "\n"
    return adimlar


def _calisan_adimlar():
    for yol in IS_AKISLARI:
        metin = yol.read_text(encoding="utf-8")
        adimlar = [a for a in _adimlar(metin) if "run" in a]
        assert len(adimlar) == len(re.findall(r"^\s+run:", metin, flags=re.M)), yol.name
        for adim in adimlar:
            yield yol.name, adim


def _komut_satirlari(betik):
    satirlar, devam = [], False
    for satir in betik.splitlines():
        duz = satir.strip()
        if not duz or duz.startswith("#"):
            continue
        if not devam:
            satirlar.append(duz)
        devam = duz.endswith(("\\", "`", "|", "{"))
    return satirlar


def test_is_akislarinda_adimlar_bulundu():
    adlar = [(dosya, adim.get("name")) for dosya, adim in _calisan_adimlar()]
    # Every workflow file is read: a new one is checked by the step tests below.
    assert {d.name for d in IS_AKISLARI} == {"paket.yml", "testler.yml", "windows-kurulum.yml",
                                             "windows-release.yml", "windows-temiz-acilis.yml"}
    assert len(adlar) >= 25
    assert ("paket.yml", "glibc floor of the package (Linux)") in adlar


def test_hicbir_adimda_cikis_kodu_yutulmaz():
    """Three ways a failed command can leave a step green (GitHub's documented shells).

    * no ``shell:`` on Linux/macOS means ``bash -e``: the status of a pipeline is its LAST
      command's, so a pipe needs ``shell: bash`` (which adds ``-o pipefail``) or its own
      ``set -o pipefail``;
    * ``|| true`` turns any failure into success;
    * no ``shell:`` on Windows means pwsh, which reports only the last native command's exit
      code: a step that can run there without a shell must be one command.
    """
    sorunlar = []
    for dosya, adim in _calisan_adimlar():
        kabuk, kosul = adim.get("shell"), adim.get("if", "")
        # Comment lines explain; only commands can lose an exit code.
        betik = "\n".join(s for s in adim["run"].splitlines() if not s.strip().startswith("#"))
        ad = f"{dosya}: {adim.get('name')}"
        if kabuk != "pwsh":
            boru = [s for s in betik.splitlines()
                    if re.search(r"(?<![|>&])\|(?!\|)", re.sub(r"'[^']*'|\"[^\"]*\"", "", s))]
            if boru and kabuk != "bash" and "pipefail" not in betik:
                sorunlar.append(f"{ad}: pipe without pipefail")
            if re.search(r"\|\|\s*true\b", betik):
                sorunlar.append(f"{ad}: '|| true' hides a failure")
            if "| tee" in betik:
                sorunlar.append(f"{ad}: output piped through tee")
        windowsta_kosar = dosya == "windows-release.yml" or not re.search(
            r"runner\.os\s*(!=\s*'Windows'|==\s*'(Linux|macOS)')", kosul)
        if kabuk is None and windowsta_kosar and len(_komut_satirlari(betik)) > 1:
            sorunlar.append(f"{ad}: several commands under the default Windows shell")
    assert not sorunlar, "\n".join(sorunlar)


def _glibc_adimi():
    for dosya, adim in _calisan_adimlar():
        if dosya == "paket.yml" and adim.get("name") == "glibc floor of the package (Linux)":
            return adim
    raise AssertionError("glibc step not found")


def test_glibc_adimi_linuxta_ve_bash_ile_kosar():
    adim = _glibc_adimi()
    assert adim["if"] == "runner.os == 'Linux'" and adim["shell"] == "bash"
    assert "--zorunlu SCA" in adim["run"] and "--en-fazla" in adim["run"]
    assert adim["run"].rstrip().endswith('exit "$durum"')
    onceki = [a.get("name") for d, a in _calisan_adimlar() if d == "paket.yml"]
    assert onceki.index("glibc checker rejects what it must (Linux)") < onceki.index(adim["name"])
    # The limit the step enforces is the pinned image's glibc and has not been loosened.
    metin = (KOK / ".github/workflows/paket.yml").read_text(encoding="utf-8")
    assert re.search(r'- os: ubuntu-24\.04\n\s+rid: linux-x64\n\s+glibc: "2\.39"', metin)


def _adimi_kos(tmp_path, agac, kabuk_secenekleri):
    """Run the workflow's glibc step script as the runner would, against ``agac`` as dist/SCA."""
    bash = shutil.which("bash")
    calisma = tmp_path / "calisma"
    (calisma / "dist").mkdir(parents=True)
    shutil.copytree(agac, calisma / "dist" / "SCA")
    shutil.copytree(KOK / "paketleme", calisma / "paketleme")
    kutu = tmp_path / "bin"
    kutu.mkdir()
    (kutu / "python").write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
    (kutu / "python").chmod(0o755)
    betik = _glibc_adimi()["run"]
    for ifade, deger in (("${{ matrix.glibc }}", "2.39"), ("${{ matrix.rid }}", "linux-x64"),
                         ("${{ matrix.reader }}", "PaftaDwgReader")):
        betik = betik.replace(ifade, deger)
    assert "${{" not in betik
    (tmp_path / "adim.sh").write_text(betik, encoding="utf-8")
    ozet = tmp_path / "ozet.md"
    ortam = dict(os.environ, PATH=f"{kutu}{os.pathsep}{os.environ['PATH']}", RUNNER_TEMP=str(tmp_path),
                 GITHUB_STEP_SUMMARY=str(ozet), PYTHONDONTWRITEBYTECODE="1")
    sonuc = subprocess.run([bash, "--noprofile", "--norc", *kabuk_secenekleri, str(tmp_path / "adim.sh")],
                           cwd=calisma, env=ortam, capture_output=True, text=True, timeout=120)
    return sonuc, (ozet.read_text(encoding="utf-8") if ozet.exists() else "")


_OKUYUCU = "_internal/pafta/dwg_sidecar/publish/linux-x64/PaftaDwgReader"
bash_gerekir = pytest.mark.skipif(sys.platform == "win32" or shutil.which("bash") is None,
                                  reason="adım yalnız Linux koşucusunda, POSIX kabuğunda çalışır")


@bash_gerekir
@pytest.mark.parametrize("kabuk", [["-eo", "pipefail"], ["-e"]], ids=["shell-bash", "varsayilan-bash-e"])
@pytest.mark.parametrize("durum, beklenen", [
    ("uyumlu", 0), ("yeni_240", 1), ("yeni_243", 1), ("bozuk", 2), ("okuyucu_yok", 2), ("bos", 2)])
def test_glibc_adimi_denetimin_cikis_koduyla_biter(tmp_path, kabuk, durum, beklenen):
    """The step's exit code is the checker's, with or without pipefail (Astra's ci-fault case)."""
    iyi = g.ornek_elf({"libc.so.6": ["GLIBC_2.14", "GLIBC_2.38"]})
    agaclar = {
        "uyumlu": {"SCA": iyi, _OKUYUCU: g.ornek_elf({"libc.so.6": ["GLIBC_2.27"]})},
        "yeni_240": {"SCA": iyi, _OKUYUCU: iyi, "_internal/liblcms2.so.2": g.ornek_elf({"libm.so.6": ["GLIBC_2.40"]})},
        "yeni_243": {"SCA": iyi, _OKUYUCU: iyi, "_internal/libglib-2.0.so.0": g.ornek_elf({"libc.so.6": ["GLIBC_2.43"]})},
        "bozuk": {"SCA": iyi, _OKUYUCU: iyi, "_internal/yarim.so": iyi[:100]},
        "okuyucu_yok": {"SCA": iyi},
        "bos": {"OKU.txt": b"no program here"},
    }
    sonuc, ozet = _adimi_kos(tmp_path, _agac(tmp_path / "agac", agaclar[durum]), kabuk)
    assert sonuc.returncode == beklenen, sonuc.stdout + sonuc.stderr
    assert "ELF files examined" in sonuc.stdout and "ELF files examined" in ozet
    assert ("FAILED" in sonuc.stdout) is (beklenen != 0)
    if durum == "yeni_243":
        assert "glibc >= 2.43 required by _internal/libglib-2.0.so.0" in ozet


@bash_gerekir
def test_eski_adim_kalibi_basarisizligi_gizliyordu(tmp_path):
    """The defect itself, kept as a record: the old one-line step under ``bash -e`` exits 0."""
    agac = _agac(tmp_path / "agac", {"SCA": g.ornek_elf({"libc.so.6": ["GLIBC_2.43"]})})
    eski = f'"{sys.executable}" "{KOK / "paketleme/glibc_tabani.py"}" "{agac}" --en-fazla 2.39 | tee -a "{tmp_path / "ozet"}"\n'
    (tmp_path / "eski.sh").write_text(eski, encoding="utf-8")
    bash = shutil.which("bash")
    varsayilan = subprocess.run([bash, "--noprofile", "--norc", "-e", str(tmp_path / "eski.sh")],
                                capture_output=True, text=True, timeout=120)
    assert varsayilan.returncode == 0 and "FAILED" in varsayilan.stdout       # green although it failed
    boru_korumali = subprocess.run([bash, "--noprofile", "--norc", "-eo", "pipefail", str(tmp_path / "eski.sh")],
                                   capture_output=True, text=True, timeout=120)
    assert boru_korumali.returncode == 1


def test_ci_test_adimi_atlananlari_adiyla_kaydeder():
    """The CI log showed dots only: 62 skips had to be mapped to tests by position (Astra
    A12). The step must print skip/xfail reasons and keep a JUnit file even when it fails."""
    yol = next(y for y in IS_AKISLARI if y.name == "testler.yml")
    adimlar = _adimlar(yol.read_text(encoding="utf-8"))
    test = next(a for a in adimlar if a.get("name") == "Tests")
    assert "-rsx" in test["run"].split() and "--junitxml=pytest-junit.xml" in test["run"].split()
    kayit = adimlar[adimlar.index(test) + 1]
    assert kayit.get("uses", "").startswith("actions/upload-artifact@") and kayit.get("if") == "always()"
