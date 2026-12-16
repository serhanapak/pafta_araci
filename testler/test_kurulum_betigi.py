"""Static guards for the Windows setup script (paketleme/windows/sca_kurulum.iss).

The script cannot be compiled or run on the development machine; these checks keep the
user-file promises of the Beta 3 setup: per-user install, nothing outside the program
folder deleted without asking, the tester's field-test results kept, and the user-data
question naming everything it removes, in all seven setup languages."""
import re
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
ISS = KOK / "paketleme" / "windows" / "sca_kurulum.iss"
DILLER = ("en", "tr", "de", "fr", "it", "es", "sv")


def _metin():
    ham = ISS.read_bytes()
    assert ham.startswith(b"\xef\xbb\xbf"), "Inno Setup reads non-ASCII text correctly only with a BOM"
    metin = ham.decode("utf-8-sig")
    assert "\r\n" in metin and "\n" not in metin.replace("\r\n", "")
    return metin.replace("\r\n", "\n")


def _bolum(metin, ad):
    m = re.search(rf"^\[{re.escape(ad)}\]\n(.*?)(?=^\[|\Z)", metin, flags=re.M | re.S)
    assert m, ad
    return [s for s in m.group(1).splitlines() if s.strip() and not s.lstrip().startswith(";")]


def test_kullanici_basina_kurulum_yonetici_gerekmez():
    metin = _metin()
    assert re.search(r"^PrivilegesRequired=lowest$", metin, flags=re.M)
    assert "PrivilegesRequiredOverridesAllowed" not in metin
    assert re.search(r"^DefaultDirName=\{autopf\}\\SCA$", metin, flags=re.M)


def test_kurulum_ve_kaldirma_yalniz_program_klasorune_dokunur():
    metin = _metin()
    for satir in _bolum(metin, "InstallDelete") + _bolum(metin, "UninstallDelete"):
        ad = re.search(r'Name:\s*"([^"]+)"', satir).group(1)
        assert ad == "{app}" or ad.startswith("{app}\\"), satir
    # Field-test results (test-result-*) are the tester's evidence: never deleted.
    assert "test-result" not in "\n".join(_bolum(metin, "UninstallDelete"))
    assert _bolum(metin, "UninstallDelete") == ['Type: dirifempty; Name: "{app}"']


def test_kullanici_verisi_yalniz_sorulunca_ve_yalniz_kendi_yerinden_silinir():
    metin = _metin()
    kod = metin[metin.index("[Code]"):]
    silmeler = re.findall(r"^\s*(DelTree|RegDeleteKeyIncludingSubkeys|RegDeleteKeyIfEmpty|DeleteFile)\((.*)\);",
                          kod, flags=re.M)
    assert sorted(a for a, _ in silmeler) == ["DelTree", "DelTree", "RegDeleteKeyIfEmpty",
                                               "RegDeleteKeyIncludingSubkeys"]
    assert "AyarAnahtari = 'Software\\SCA\\Structural CAD Analyzer';" in kod
    assert "VeriKlasoru = 'Structural CAD Analyzer';" in kod
    # Every removal sits inside "if KullaniciVerisiSilinsin() then".
    blok = kod[kod.index("if KullaniciVerisiSilinsin() then"):]
    blok = blok[:blok.index("end;") + 4]
    assert all(f"{a}({b});" in blok for a, b in silmeler)
    # Asked with "No" as the default button; silent only with /PURGEUSERDATA.
    assert "MB_YESNO or MB_DEFBUTTON2" in kod and "'/PURGEUSERDATA'" in kod


def test_veri_silme_sorusu_her_dilde_kontrol_isaretlerini_ve_kalibrasyonlari_sayar():
    metin = _metin()
    for dil in DILLER:
        soru = re.search(rf"^{dil}\.VeriSilSoru=(.*)$", metin, flags=re.M).group(1)
        assert "✓/✗" in soru, dil


def test_kullanici_verisi_konumlari_programin_yazdigi_yerlerle_ayni():
    """The uninstaller removes what the program writes: Qt AppLocalData with no
    organisation name (calibrations, Check marks, logs) and the %APPDATA% fallback."""
    app = (KOK / "gui" / "app.py").read_text(encoding="utf-8")
    kontrol = (KOK / "gui" / "kontrol.py").read_text(encoding="utf-8")
    assert 'app.setApplicationName("Structural CAD Analyzer")' in app
    assert 'ad = "Structural CAD Analyzer"' in kontrol and 'os.environ.get("APPDATA")' in kontrol


def test_eski_moduller_yalniz_onceki_sca_kurulumundan_silinir():
    """Beta 3 independent audit L3: another program's _internal folder is never removed."""
    metin = _metin()
    assert _bolum(metin, "InstallDelete") == [
        'Type: filesandordirs; Name: "{app}\\_internal"; Check: OncekiScaKurulumu']
    kod = metin[metin.index("[Code]"):]
    govde = kod[kod.index("function OncekiScaKurulumu(): Boolean;"):]
    govde = govde[:govde.index("end;") + 4]
    assert "Result := FileExists(ExpandConstant('{app}\\SCA.exe'));" in govde
