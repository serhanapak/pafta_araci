"""tools/veri_seti.py: third-party dataset download, inventory and analysis runner.

All inputs are tiny files written by the tests; downloads use file:// URLs,
so no network is touched. The checks are about safety (archive paths, size
limits, hash checks, no copied personal fields) and bookkeeping, not about
engine accuracy.
"""
from __future__ import annotations

import json
import os
import sys
import time
import stat
import zipfile
from pathlib import Path

import ezdxf
import pytest

from tools import veri_seti as vs


def _dxf(yol: Path, *, gizli_ad="Gizli Kisi Adi", katmanlar=("KOLON", "PLAN|KIRIS", "MOBILYA")) -> Path:
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    doc.header["$LASTSAVEDBY"] = gizli_ad
    for ad in katmanlar:
        doc.layers.add(ad)
    msp = doc.modelspace()
    msp.add_lwpolyline([(0, 0), (40, 0), (40, 40), (0, 40)], close=True, dxfattribs={"layer": "KOLON"})
    msp.add_text("S1 (40/40)", dxfattribs={"layer": "KOLON"})
    msp.add_text("ZEMIN KAT KALIP PLANI", dxfattribs={"layer": "0"})
    msp.add_mtext(f"Proje sahibi: {gizli_ad}", dxfattribs={"layer": "0"})
    blok = doc.blocks.new("ANTET")
    blok.add_attdef("SAHIP", (0, 0))
    ekle = msp.add_blockref("ANTET", (500, 0))
    ekle.add_attrib("SAHIP", gizli_ad, (500, 0))
    doc.saveas(yol)
    return yol


IFC_METNI = (
    "ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('ViewDefinition [CoordinationView]'),'2;1');\n"
    "FILE_NAME('C:\\\\Users\\\\Gizli\\\\proje.ifc','2020-01-01T00:00:00',('Gizli Yazar'),('Gizli Firma'),"
    "'IfcOpenShell 0.7','Autodesk Revit 2023 (ENU)','Gizli Onay');\n"
    "FILE_SCHEMA(('IFC2X3'));\nENDSEC;\nDATA;\n"
    "#1= IFCPROJECT('x',$,$,$,$,$,$,$,$);\n#2= IFCCOLUMN('a',$,$,$,$,$,$,$);\n"
    "#3= IFCCOLUMN('b',$,$,$,$,$,$,$);\n#4 = IFCBEAM('c',$,$,$,$,$,$,$);\n#5=IFCSLAB('d',$,$,$,$,$,$,$,$);\n"
    "ENDSEC;\nEND-ISO-10303-21;\n"
)


# --------------------------------------------------------------------------- format

@pytest.mark.parametrize("bas, beklenen", [
    (b"AC1032\x00\x00\x00\x00\x00", ("dwg", "2018")),
    (b"AC1015\x00\x00", ("dwg", "2000")),
    (b"AC1009\x00", ("dwg", "R11/R12")),
    (b"AutoCAD Binary DXF\r\n\x1a\x00", ("dxf", None)),
    (b"  0\r\nSECTION\r\n  2\r\nHEADER\r\n", ("dxf", None)),
    (b"999\nyorum\n0\nSECTION\n", ("dxf", None)),
    (b"\xef\xbb\xbfISO-10303-21;\nHEADER;\nFILE_SCHEMA(('IFC2X3'));", ("ifc", None)),
    (b"ISO-10303-21;\nHEADER;\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));", ("step", None)),
    (b"ISO-10303-21;\nHEADER;", ("step", None)),
    (b"\xef\xbb\xbf  0\nSECTION\n", ("dxf", None)),
    (b"PK\x03\x04rest", ("zip", None)),
    (b"Rar!\x1a\x07\x00", ("rar", None)),
    (b"7z\xbc\xaf\x27\x1c\x00", ("7z", None)),
    (b"version https://git-lfs.github.com/spec/v1\noid sha256:ab\n", ("lfs_isaretcisi", None)),
    (b"<!DOCTYPE html><html>", ("html_xml", None)),
    (b"%PDF-1.7", ("pdf", None)),
    (b"merhaba", ("bilinmiyor", None)),
])
def test_bicim_baytlardan_tespit_edilir(tmp_path, bas, beklenen):
    yol = tmp_path / "x.dwg"  # the extension must not matter
    yol.write_bytes(bas)
    bilgi = vs.bicim_tespit(yol)
    assert bilgi["bicim"] == beklenen[0]
    if beklenen[1]:
        assert bilgi["surum"] == beklenen[1]


def test_julyen_tarih_autocad_kurali():
    assert vs._jul_tarih(2451545.0) == "2000-01-01"
    assert vs._jul_tarih(2451545.99) == "2000-01-01"
    assert vs._jul_tarih(0.0) is None
    assert vs._jul_tarih("yok") is None


def test_katman_kok_adi_xref_onekini_atar():
    assert vs._katman_kok_adi("PROJE_ADI|KOLON") == "KOLON"
    assert vs._katman_kok_adi("A|B|S-COLS") == "S-COLS"
    assert vs._katman_kok_adi("BIND$0$KIRIS") == "KIRIS"
    assert vs._katman_kok_adi("PERDE") == "PERDE"


@pytest.mark.parametrize("ad, statik", [
    ("KOLON", True), ("KİRİŞ", True), ("KIRIS_25", True), ("PERDE", True), ("AKS", True), ("S-COLS", True),
    ("S-BEAM", True), ("PILAR_RECT", True), ("POUTRE", True), ("UNTERZUG", True), ("PELARE", True),
    ("BALK", True), ("BALKON", False), ("MOBILYA", False), ("A-DOOR", False), ("0", False),
])
def test_statik_katman_deseni(ad, statik):
    assert bool(vs.STATIK_KATMAN.search(ad)) is statik


# --------------------------------------------------------------------------- inventory

def test_dxf_envanteri_kisisel_alan_kopyalamaz(tmp_path):
    yol = _dxf(tmp_path / "a.dxf")
    kayit = vs.denetle(yol)
    dxf = kayit["dxf"]
    assert dxf["okundu"] is True
    assert dxf["insunits_adi"] == "cm"
    assert dxf["statik_katmanlar"] == ["KIRIS", "KOLON"]  # xref prefix removed, MOBILYA not listed
    assert dxf["xref_katman_sayisi"] == 1
    assert dxf["yazi_isabetleri"]["baslik_tr"] == 1
    assert dxf["yazi_isabetleri"]["eleman_etiketi_tr"] == 1
    metin = json.dumps(kayit, ensure_ascii=False)
    assert "Gizli" not in metin and "PLAN|" not in metin
    assert vs.statik_kanit_ozeti(kayit)["statik_mi"] is True


def test_bozuk_dxf_envanteri_cokmez(tmp_path):
    yol = tmp_path / "bozuk.dxf"
    yol.write_bytes(b"0\nSECTION\n2\nENTITIES\n0\nLINE\n8\n")
    kayit = vs.denetle(yol)
    assert kayit["bicim"] == "dxf"
    assert "okundu" in kayit["dxf"]


def test_ifc_basligindan_yalniz_yazilim_alanlari_kalir(tmp_path):
    yol = tmp_path / "m.ifc"
    yol.write_text(IFC_METNI, encoding="utf-8")
    ifc = vs.ifc_denetle(yol)
    assert ifc["sema"] == ["IFC2X3"]
    assert ifc["kaynak_sistem"] == "Autodesk Revit 2023 (ENU)"
    assert ifc["on_isleyici"] == "IfcOpenShell 0.7"
    assert ifc["secili_varlik_sayilari"] == {"IFCPROJECT": 1, "IFCCOLUMN": 2, "IFCBEAM": 1, "IFCSLAB": 1}
    assert ifc["yapisal_eleman_sayisi"] == 3
    metin = json.dumps(ifc, ensure_ascii=False)
    assert "Gizli" not in metin and "Users" not in metin


@pytest.mark.parametrize("parca", [7, 13, 64, 300, 4096])
def test_ifc_sayimi_parca_sinirinda_tekrarsiz(tmp_path, parca):
    satirlar = [f"#{i}= IFCCOLUMN('{i}',$,$,$,$,$,$,$);\n" for i in range(1, 400)]
    satirlar += [f"#{i}=IFCBEAM('{i}',$,$,$,$,$,$,$);\n" for i in range(400, 650)]
    yol = tmp_path / "b.ifc"
    yol.write_text("ISO-10303-21;\nHEADER;\nFILE_SCHEMA(('IFC4'));\nENDSEC;\nDATA;\n" + "".join(satirlar)
                   + "ENDSEC;\n", encoding="utf-8")
    ifc = vs.ifc_denetle(yol, parca_boyu=parca)
    assert ifc["secili_varlik_sayilari"]["IFCCOLUMN"] == 399
    assert ifc["secili_varlik_sayilari"]["IFCBEAM"] == 250
    assert ifc["sema"] == ["IFC4"]


# --------------------------------------------------------------------------- archives

def _zip(yol: Path, uyeler: dict, baglanti: str | None = None) -> Path:
    with zipfile.ZipFile(yol, "w") as z:
        for ad, veri in uyeler.items():
            z.writestr(ad, veri)
        if baglanti:
            bilgi = zipfile.ZipInfo(baglanti)
            bilgi.external_attr = (stat.S_IFLNK | 0o777) << 16
            z.writestr(bilgi, "/etc/passwd")
    return yol


def test_zip_yol_saldirisi_ve_baglanti_atlanir(tmp_path):
    arsiv = _zip(tmp_path / "a.zip", {"ic/iyi.dxf": "0\nSECTION\n0\nEOF\n", "../kotu.dxf": "x", "/mutlak.dxf": "x",
                                      "C:/surucu.dxf": "x"}, baglanti="bag.dxf")
    dosyalar, atlanan = vs.arsiv_ac(arsiv, tmp_path / "acilan", "zip")
    assert [p.relative_to(tmp_path / "acilan").as_posix() for p in dosyalar] == ["ic/iyi.dxf"]
    assert len(atlanan) == 4
    assert not (tmp_path / "kotu.dxf").exists()


def test_zip_boyut_ve_oge_siniri(tmp_path):
    arsiv = _zip(tmp_path / "b.zip", {"a.dxf": "x" * 5000, "b.dxf": "y" * 5000})
    with pytest.raises(ValueError):
        vs.arsiv_ac(arsiv, tmp_path / "acilan1", "zip", azami_toplam=6000)
    with pytest.raises(ValueError):
        vs.arsiv_ac(arsiv, tmp_path / "acilan2", "zip", azami_oge=1)


def test_arsiv_dizini_bos_olmali(tmp_path):
    arsiv = _zip(tmp_path / "c.zip", {"a.dxf": "x"})
    (tmp_path / "dolu").mkdir()
    with pytest.raises(FileExistsError):
        vs.arsiv_ac(arsiv, tmp_path / "dolu", "zip")


# --------------------------------------------------------------------------- download + manifest

def test_yalniz_https_indirilir(tmp_path):
    with pytest.raises(ValueError):
        vs.indir_url("http://example.invalid/a.dxf", tmp_path / "a")


def test_indirme_boyut_siniri(tmp_path):
    kaynak = tmp_path / "buyuk.bin"
    kaynak.write_bytes(b"0" * 5000)
    with pytest.raises(ValueError):
        vs.indir_url(kaynak.as_uri(), tmp_path / "hedef", azami=1000)
    assert not (tmp_path / "hedef").exists()


def _liste(tmp_path: Path, kaynaklar: list) -> Path:
    yol = tmp_path / "kaynaklar.json"
    yol.write_text(json.dumps({"surum": 1, "kaynaklar": kaynaklar}), encoding="utf-8")
    return yol


def test_indir_manifest_ve_gecici_dizin_temizligi(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    ifc = tmp_path / "model.ifc"
    ifc.write_text(IFC_METNI, encoding="utf-8")
    arsiv = _zip(tmp_path / "paket.zip", {"klasor/plan.dxf": dxf.read_bytes(), "klasor/not.txt": "x",
                                         "klasor/model.ifc": IFC_METNI, "../kacak.dxf": "x"})
    hedef = tmp_path / "ds"
    liste = _liste(tmp_path, [
        {"kod": "TR-001", "kategori": "tr_statik", "url": dxf.as_uri(), "lisans": "MIT",
         "sha256": vs.sha256_dosya(dxf)},
        {"kod": "INT-001", "kategori": "intl_statik", "url": ifc.as_uri()},  # IFC goes to ifc_models
        {"kod": "TR-002", "kategori": "tr_statik", "url": arsiv.as_uri()},
        {"kod": "TR-003", "kategori": "tr_statik", "url": dxf.as_uri(), "sha256": "0" * 64},
    ])
    kod = vs.main(["indir", "--liste", str(liste), "--hedef", str(hedef)])
    assert kod == 1  # one source failed
    manifest = json.loads((hedef / "manifest.json").read_text(encoding="utf-8"))
    kayitlar = {d["kod"]: d for d in manifest["dosyalar"]}
    assert set(kayitlar) == {"TR-001", "INT-001", "TR-002-01", "TR-002-02"}
    assert kayitlar["TR-001"]["dosya"] == "tr_statik/TR-001.dxf"
    assert kayitlar["INT-001"]["dosya"] == "ifc_models/INT-001.ifc"
    arsivden = {kayitlar[k]["arsiv"]["ic_yol"]: kayitlar[k] for k in ("TR-002-01", "TR-002-02")}
    assert arsivden["klasor/model.ifc"]["kategori"] == "ifc_models"  # sorted member order: model < plan
    assert arsivden["klasor/plan.dxf"]["kategori"] == "tr_statik"
    assert arsivden["klasor/plan.dxf"]["arsiv"]["atlanan_oge"] == 1
    assert [b["kod"] for b in manifest["basarisiz"]] == ["TR-003"]
    assert not (hedef / "tr_statik" / "TR-003.dxf").exists()
    assert list((hedef / "archives_tmp").iterdir()) == []
    assert "Gizli" not in (hedef / "manifest.json").read_text(encoding="utf-8")
    assert vs.main(["dogrula", "--hedef", str(hedef)]) == 0
    (hedef / "tr_statik" / "TR-001.dxf").write_bytes(b"degisti")
    assert vs.main(["dogrula", "--hedef", str(hedef)]) == 1


def test_yeniden_indirme_kaydi_gunceller_ve_basarisizi_siler(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    hedef = tmp_path / "ds"
    yanlis = _liste(tmp_path, [{"kod": "TR-001", "kategori": "tr_statik", "url": dxf.as_uri(), "sha256": "1" * 64}])
    assert vs.main(["indir", "--liste", str(yanlis), "--hedef", str(hedef)]) == 1
    dogru = _liste(tmp_path, [{"kod": "TR-001", "kategori": "tr_statik", "url": dxf.as_uri()}])
    assert vs.main(["indir", "--liste", str(dogru), "--hedef", str(hedef)]) == 0
    manifest = json.loads((hedef / "manifest.json").read_text(encoding="utf-8"))
    assert [d["kod"] for d in manifest["dosyalar"]] == ["TR-001"]
    assert manifest["basarisiz"] == []


def test_lfs_isaretcisi_reddedilir(tmp_path):
    lfs = tmp_path / "isaretci.dwg"
    lfs.write_text("version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 10\n")
    hedef = tmp_path / "ds"
    liste = _liste(tmp_path, [{"kod": "TR-001", "kategori": "tr_statik", "url": lfs.as_uri()}])
    assert vs.main(["indir", "--liste", str(liste), "--hedef", str(hedef)]) == 1
    manifest = json.loads((hedef / "manifest.json").read_text(encoding="utf-8"))
    assert "LFS" in manifest["basarisiz"][0]["neden"]


def test_gecersiz_kod_ve_kategori_reddedilir(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    for kaynak in ({"kod": "../x", "kategori": "tr_statik", "url": dxf.as_uri()},
                   {"kod": "TR-1", "kategori": "baska", "url": dxf.as_uri()}):
        with pytest.raises(ValueError):
            vs.kaynagi_isle(kaynak, tmp_path / "ds", {})


# --------------------------------------------------------------------------- analysis runner

def _yol_iceren_degerler(veri, yol: Path) -> list:
    """String values (at any depth) that contain the path, in native or POSIX form.

    Scanning the values, not ``json.dumps`` text, also catches a Windows path
    (JSON escapes its backslashes, so the raw path never appears in the text).
    """
    aranan = {str(yol), yol.as_posix()}
    bulunan = []

    def _gez(deger):
        if isinstance(deger, dict):
            for v in deger.values():
                _gez(v)
        elif isinstance(deger, (list, tuple)):
            for v in deger:
                _gez(v)
        elif isinstance(deger, str) and any(a in deger for a in aranan):
            bulunan.append(deger)

    _gez(veri)
    return bulunan


def test_yol_tarayicisi_windows_yolunu_da_yakalar():
    from pathlib import PureWindowsPath
    yol = PureWindowsPath(r"C:\Users\kisi\test_x0")
    veri = {"neden": [r"BirimBelirsizHatasi: C:\Users\kisi\test_x0\plan.dxf"]}
    assert _yol_iceren_degerler(veri, yol)
    assert not _yol_iceren_degerler({"neden": "<cizim>"}, yol)

def test_tek_analiz_kaynagi_degistirmez_ve_sonuc_yazar(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    once = vs.sha256_dosya(dxf)
    sonuc = vs.tek_analiz(dxf, tmp_path / "sonuc.json")
    assert sonuc["durum"] in {"TAMAM", "BIRIM_DURDU"}
    assert sonuc["kaynak_degismedi"] is True and vs.sha256_dosya(dxf) == once
    assert json.loads((tmp_path / "sonuc.json").read_text(encoding="utf-8"))["durum"] == sonuc["durum"]
    assert not _yol_iceren_degerler(sonuc, tmp_path)


# --------------------------------------------------------------------------- STEP header details

def test_step_yorumlari_ve_kacis_dizileri(tmp_path):
    yol = tmp_path / "yorumlu.ifc"
    yol.write_text(
        "ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('ViewDefinition [CoordinationView_V2.0]'),'2;1');\n"
        "FILE_NAME(\n/* name */ '\\\\\\\\Mac\\\\Home\\\\Gizli\\X2\\30B0\\X0\\.ifc',\n/* time_stamp */ '2026-06-11T14:49:58',\n"
        "/* author */ ('gizli-kisi'),\n/* organization */ ('42F4'),\n/* preprocessor_version */ 'GeometryGym',\n"
        "/* originating_system */ '\\X2\\30DB30FC30E0\\X0\\ EX \\S\\D \\X\\E9',\n/* authorization */ 'None'\n);\n"
        "FILE_SCHEMA(('IFC2X3'));\nENDSEC;\nDATA;\n#1= IFCCOLUMN('a',$,$,$,$,$,$,$);\nENDSEC;\n", encoding="utf-8")
    ifc = vs.ifc_denetle(yol)
    assert ifc["kaynak_sistem"] == "ホーム EX Ä é"
    assert ifc["on_isleyici"] == "GeometryGym"
    assert ifc["zaman_damgasi"] == "2026-06-11T14:49:58"
    metin = json.dumps(ifc, ensure_ascii=False)
    assert "gizli" not in metin.lower() and "42F4" not in metin and "Mac" not in metin


def test_step_file_name_eksik_alanla_okunmaz(tmp_path):
    yol = tmp_path / "eksik.ifc"
    yol.write_text("ISO-10303-21;\nHEADER;\nFILE_NAME('ad','2020-01-01',('Gizli Yazar'),('Gizli Firma'),'x');\n"
                   "FILE_SCHEMA(('IFC4'));\nENDSEC;\nDATA;\nENDSEC;\n", encoding="utf-8")
    ifc = vs.ifc_denetle(yol)
    assert ifc.get("file_name_okunamadi") is True
    assert "kaynak_sistem" not in ifc and "Gizli" not in json.dumps(ifc, ensure_ascii=False)


@pytest.mark.parametrize("ham, beklenen", [
    ("abc", "abc"), ("a\\\\b", "a\\b"), ("\\X2\\00E7\\X0\\", "ç"), ("\\X\\FC", "ü"), ("\\S\\W", "×"),
    ("\\X2\\ZZZZ\\X0\\", "\\X2\\ZZZZ\\X0\\"), ("\\X2\\0041", "\\X2\\0041"),
])
def test_step_metin_coz(ham, beklenen):
    assert vs.step_metin_coz(ham) == beklenen


def test_yenile_kaynak_alanlarini_korur_degisen_dosyayi_atlar(tmp_path):
    ifc = tmp_path / "m.ifc"
    ifc.write_text(IFC_METNI, encoding="utf-8")
    hedef = tmp_path / "ds"
    liste = _liste(tmp_path, [{"kod": "IFC-001", "kategori": "ifc_models", "url": ifc.as_uri(), "lisans": "CC BY 4.0"},
                              {"kod": "IFC-002", "kategori": "ifc_models", "url": ifc.as_uri()}])
    assert vs.main(["indir", "--liste", str(liste), "--hedef", str(hedef)]) == 0
    (hedef / "ifc_models" / "IFC-002.ifc").write_text("degisti", encoding="utf-8")
    assert vs.main(["yenile", "--hedef", str(hedef)]) == 1
    manifest = json.loads((hedef / "manifest.json").read_text(encoding="utf-8"))
    kayit = {d["kod"]: d for d in manifest["dosyalar"]}
    assert kayit["IFC-001"]["lisans"] == "CC BY 4.0" and kayit["IFC-001"]["ifc"]["yapisal_eleman_sayisi"] == 3
    assert kayit["IFC-002"]["ifc"]["yapisal_eleman_sayisi"] == 3  # untouched record


def test_cikar_arsiv_parcalarini_ve_dosyalari_siler(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    arsiv = _zip(tmp_path / "paket.zip", {"a/plan1.dxf": dxf.read_bytes(), "a/plan2.dxf": dxf.read_bytes()})
    hedef = tmp_path / "ds"
    liste = _liste(tmp_path, [{"kod": "INT-001", "kategori": "intl_statik", "url": arsiv.as_uri()},
                              {"kod": "INT-002", "kategori": "intl_statik", "url": dxf.as_uri()}])
    assert vs.main(["indir", "--liste", str(liste), "--hedef", str(hedef)]) == 0
    assert vs.main(["cikar", "INT-001", "--hedef", str(hedef), "--neden", "test"]) == 0
    manifest = json.loads((hedef / "manifest.json").read_text(encoding="utf-8"))
    assert [d["kod"] for d in manifest["dosyalar"]] == ["INT-002"]
    assert sorted(c["kod"] for c in manifest["cikarilan"]) == ["INT-001-01", "INT-001-02"]
    assert sorted(p.name for p in (hedef / "intl_statik").iterdir()) == ["INT-002.dxf"]


# --------------------------------------------------------------------------- comparison

def _jsonl(yol: Path, kayitlar: list) -> Path:
    yol.write_text("".join(json.dumps(k, ensure_ascii=False) + "\n" for k in kayitlar), encoding="utf-8")
    return yol


def test_karsilastir_yol_ve_sayim_farklarini_bulur(tmp_path):
    ortak = {"kod": "A", "durum": "TAMAM", "kolon": 5, "perde": 1, "katmanlar": {"PERDE": ["WALL"]}}
    eski = _jsonl(tmp_path / "eski.jsonl", [
        ortak,
        {"kod": "B", "durum": "BIRIM_DURDU", "etiket_olcegi": {"durum": "ONERI", "olcek": "1/50", "kolon_katmani": "P4"},
         "etiket_yolu": {"durum": "TAMAM", "kolon": 20}},
        {"kod": "C", "durum": "DWG_OKUNAMADI"},
        {"kod": "D", "durum": "TAMAM"},
    ])
    yeni = _jsonl(tmp_path / "yeni.jsonl", [
        ortak,
        {"kod": "B", "durum": "BIRIM_DURDU", "etiket_olcegi": {"durum": "ONERI", "olcek": "1/50", "kolon_katmani": "P4"},
         "etiket_yolu": {"durum": "TAMAM", "kolon": 21}},
        {"kod": "C", "durum": "BIRIM_DURDU"},
        {"kod": "E", "durum": "TAMAM"},
    ])
    farklar = vs.karsilastir(vs._sonuclari_oku(eski), vs._sonuclari_oku(yeni))
    assert "A" not in farklar
    assert farklar["B"] == {"etiket_yolu.kolon": (20, 21)}
    assert farklar["C"]["durum"] == ("DWG_OKUNAMADI", "BIRIM_DURDU")
    assert farklar["D"] == {"_kayit": ("var", "yok")} and farklar["E"] == {"_kayit": ("yok", "var")}
    assert vs.main(["karsilastir", str(eski), str(yeni), "--haric", "B", "C", "D", "E"]) == 0
    assert vs.main(["karsilastir", str(eski), str(yeni)]) == 1


def test_rapor_ozeti_yollardan_bagimsiz_ve_icerige_duyarli(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "baska_yer").mkdir()
    a = _dxf(tmp_path / "a" / "plan.dxf")
    b = tmp_path / "baska_yer" / "plan.dxf"
    b.write_bytes(a.read_bytes())
    # Same bytes in another folder: same report digest (paths are replaced).
    r_a = vs.tek_analiz(a, tmp_path / "s1.json", baslik_birimi_="cm")["baslik_birimi_yolu"]
    r_b = vs.tek_analiz(b, tmp_path / "s2.json", baslik_birimi_="cm")["baslik_birimi_yolu"]
    assert r_a["durum"] == r_b["durum"] == "TAMAM"
    assert r_a["rapor_sha256"] and r_a["rapor_sha256"] == r_b["rapor_sha256"]
    # Different drawing content: different digest.
    c = _dxf(tmp_path / "c.dxf", katmanlar=("KOLON", "KIRIS"))
    r_c = vs.tek_analiz(c, tmp_path / "s3.json", baslik_birimi_="cm")["baslik_birimi_yolu"]
    assert r_c["rapor_sha256"] != r_a["rapor_sha256"]


def test_degisken_rapor_alani_ozeti_bozmaz():
    class _Rapor:
        def __init__(self, bayt, yol):
            self._metin = json.dumps({"dosya_adi": yol, "dwg_okuyucu_ozeti": {"output_bytes": bayt, "entity_count": 7}})

        def to_json(self):
            return self._metin

    cizim = Path("/veri/plan.dwg")
    a = vs.rapor_ozeti_sha256(_Rapor(498119, "/veri/plan.dwg"), cizim)
    b = vs.rapor_ozeti_sha256(_Rapor(498117, "/veri/plan.dwg"), cizim)
    assert a == b
    c = vs.rapor_ozeti_sha256(_Rapor(498119, "/veri/plan.dwg"), cizim)
    assert c == a
    farkli = json.loads(vs.rapor_normal_json(_Rapor(1, "/veri/plan.dwg"), cizim))
    assert farkli["dwg_okuyucu_ozeti"] == {"output_bytes": "<degisken>", "entity_count": 7}
    assert farkli["dosya_adi"] == "<yol>"


def test_rapor_dizini_normal_raporu_yazar(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    sonuc = vs.tek_analiz(dxf, tmp_path / "s.json", baslik_birimi_="cm", rapor_dizini=tmp_path / "raporlar")
    yazilan = sorted(p.name for p in (tmp_path / "raporlar").iterdir())
    assert yazilan == ["baslik.json"]
    import hashlib
    metin = (tmp_path / "raporlar" / "baslik.json").read_text(encoding="utf-8")
    assert hashlib.sha256(metin.encode("utf-8")).hexdigest() == sonuc["baslik_birimi_yolu"]["rapor_sha256"]
    assert str(tmp_path) not in metin


# --------------------------------------------------------------------------- review findings (§90)

def test_bom_dxf_ayri_isaretlenir(tmp_path):
    yol = tmp_path / "bom.dxf"
    yol.write_bytes(b"\xef\xbb\xbf  0\nSECTION\n  2\nENTITIES\n  0\nENDSEC\n  0\nEOF\n")
    assert vs.bicim_tespit(yol) == {"bicim": "dxf", "dxf_kodlama": "ascii_bom"}


def test_dxf_tanima_geri_izlemesiz(tmp_path):
    import time as _t
    yol = tmp_path / "redos.bin"
    yol.write_bytes(b"999\r\nA\r\n" * 400 + b"X")  # 30 groups took minutes with the old pattern
    baslangic = _t.perf_counter()
    assert vs.bicim_tespit(yol)["bicim"] == "bilinmiyor"
    assert _t.perf_counter() - baslangic < 1.0
    yol.write_bytes(b"999\r\nyorum\r\n999\r\nbir daha\r\n  0\r\nSECTION\r\n")
    assert vs.bicim_tespit(yol)["bicim"] == "dxf"


def test_etiket_deseni_uzun_bosluklarda_hizli_ve_kapi_pencereyi_saymaz():
    import time as _t
    desen = vs.YAZI_DESENLERI["eleman_etiketi_tr"]
    baslangic = _t.perf_counter()
    assert not desen.search("S1" + " " * 20000 + "x")
    assert _t.perf_counter() - baslangic < 0.5
    assert desen.search("S12 (35/70)") and desen.search("SB101 (50/50)") and desen.search("KB04 50/32")
    assert not desen.search("K1 90/210") and not desen.search("P1 120/150")  # door / window marks


@pytest.mark.parametrize("metin", ["K301  (25/50)", "K101  (25/60)", "KZ0003  (120/50)", "PZ0897 (40/145)",
                                   "SZ01 (25/60)", "S103 (20/100)", "P1 (25/300)", "P4 25/1200", "kb12 30/60",
                                   "PB0900 (40/95)", "PB1004 (30/97)"])
def test_turk_statik_etiketleri_sayilir(metin):
    # Forms written by real Sta4CAD / permit-project sheets of the dataset (plain K beam, P wall included).
    assert vs.YAZI_DESENLERI["eleman_etiketi_tr"].search(metin)


@pytest.mark.parametrize("metin", ["K1 90/210", "K2 100/200", "KP-3 80/220", "P1 120/150", "P3 60/60",
                                   "P2 (90/140)", "SK101 (25/50)", "K1 25/50000"])
def test_kapi_pencere_isaretleri_eleman_etiketi_sayilmaz(metin):
    assert not vs.YAZI_DESENLERI["eleman_etiketi_tr"].search(metin)


@pytest.mark.parametrize("ad, kok", [("X$1$KOLON", "KOLON"), ("A$12$B$3$KIRIS", "KIRIS"), ("XREF|B$0$PERDE", "PERDE")])
def test_sayili_bind_onekleri_atilir(ad, kok):
    assert vs._katman_kok_adi(ad) == kok


def test_statik_katman_ipucu_mimari_ve_aksesuari_saymaz():
    assert not vs.STATIK_KATMAN.search("AKSESUAR")
    assert vs.STATIK_KATMAN.search("KM Aks") and vs.STATIK_KATMAN.search("AKS")
    assert vs._MIMARI_ONEK.match("A-CLNG-GRID") and not vs._MIMARI_ONEK.match("S-GRID")


@pytest.mark.parametrize("ad", ["//saldirgan/pay/plan.dxf", "\\\\saldirgan\\pay\\plan.dxf", "C:\\plan.dxf",
                                "C:/plan.dxf", "/mutlak.dxf", "a/../b.dxf", "a/b:c.dxf", "./", ""])
def test_guvenli_yol_dosya_sistemine_dokunmadan_reddeder(tmp_path, monkeypatch, ad):
    cagrilar = []
    monkeypatch.setattr(Path, "resolve", lambda self, *a, **k: cagrilar.append(str(self)) or self)
    assert vs._guvenli_yol(tmp_path, ad) is None
    assert cagrilar == []


def test_cift_bolu_ayni_oge_sayilir_ikincisi_atlanir(tmp_path):
    arsiv = _zip(tmp_path / "c.zip", {"a/b.dxf": "ilk", "a//B.DXF": "ikinci"})
    dosyalar, atlanan = vs.arsiv_ac(arsiv, tmp_path / "acilan", "zip")
    assert len(dosyalar) == 1 and dosyalar[0].read_text() == "ilk"
    assert any("aynı adlı" in a for a in atlanan)


def test_ters_bolulu_dizin_girdisi_dosya_sayilmaz(tmp_path):
    arsiv = tmp_path / "w.zip"
    with zipfile.ZipFile(arsiv, "w") as z:
        dizin = zipfile.ZipInfo("KLASOR\\")
        dizin.external_attr = 0x10
        z.writestr(dizin, "")
        z.writestr("KLASOR\\plan.dxf", "0\nSECTION\n0\nEOF\n")
    dosyalar, atlanan = vs.arsiv_ac(arsiv, tmp_path / "acilan", "zip")
    assert [p.relative_to(tmp_path / "acilan").as_posix() for p in dosyalar] == ["KLASOR/plan.dxf"]


def test_arsiv_sirasi_platformdan_bagimsiz(tmp_path):
    arsiv = _zip(tmp_path / "s.zip", {"p/Zemin.dxf": "x", "p/bodrum.dxf": "y", "p/Cati.dxf": "z"})
    dosyalar, _ = vs.arsiv_ac(arsiv, tmp_path / "acilan", "zip")
    assert [p.name for p in dosyalar] == ["Cati.dxf", "Zemin.dxf", "bodrum.dxf"]  # POSIX string order


def test_sifreli_zip_digeri_durdurmaz_ve_manifest_yazilir(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    sifreli = tmp_path / "sifreli.zip"
    # A member flagged as encrypted (general purpose bit 0): zipfile refuses it with RuntimeError.
    with zipfile.ZipFile(sifreli, "w") as z:
        bilgi = zipfile.ZipInfo("plan.dxf")
        bilgi.flag_bits |= 0x1
        z.writestr(bilgi, "gizli")
    hedef = tmp_path / "ds"
    liste = _liste(tmp_path, [{"kod": "INT-901", "kategori": "intl_statik", "url": sifreli.as_uri()},
                              {"kod": "INT-902", "kategori": "intl_statik", "url": dxf.as_uri()}])
    assert vs.main(["indir", "--liste", str(liste), "--hedef", str(hedef)]) == 1
    manifest = json.loads((hedef / "manifest.json").read_text(encoding="utf-8"))
    assert [d["kod"] for d in manifest["dosyalar"]] == ["INT-902"]
    assert [b["kod"] for b in manifest["basarisiz"]] == ["INT-901"]
    assert sorted(p.name for p in (hedef / "intl_statik").iterdir()) == ["INT-902.dxf"]


def test_basarisiz_yeniden_indirme_onceki_dosyayi_korur(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    hedef = tmp_path / "ds"
    ilk = _liste(tmp_path, [{"kod": "TR-001", "kategori": "tr_statik", "url": dxf.as_uri()}])
    assert vs.main(["indir", "--liste", str(ilk), "--hedef", str(hedef)]) == 0
    onceki = vs.sha256_dosya(hedef / "tr_statik" / "TR-001.dxf")
    bozuk = tmp_path / "bozuk.bin"
    bozuk.write_bytes(b"bu bir cizim degil")
    ikinci = _liste(tmp_path, [{"kod": "TR-001", "kategori": "tr_statik", "url": bozuk.as_uri()}])
    assert vs.main(["indir", "--liste", str(ikinci), "--hedef", str(hedef)]) == 1
    assert vs.sha256_dosya(hedef / "tr_statik" / "TR-001.dxf") == onceki
    assert vs.main(["dogrula", "--hedef", str(hedef)]) == 0


def test_kodlanamayan_katman_adi_manifesti_bozmaz(tmp_path):
    yol = tmp_path / "vekil.dxf"
    doc = ezdxf.new("R2010")
    doc.layers.add("KOLONX")
    doc.modelspace().add_line((0, 0), (1, 1), dxfattribs={"layer": "KOLONX"})
    doc.saveas(yol)
    yol.write_bytes(yol.read_bytes().replace(b"KOLONX", b"KOLON\x81"))  # undefined in cp1252
    hedef = tmp_path / "ds"
    liste = _liste(tmp_path, [{"kod": "TR-001", "kategori": "tr_statik", "url": yol.as_uri()}])
    assert vs.main(["indir", "--liste", str(liste), "--hedef", str(hedef)]) == 0
    manifest = json.loads((hedef / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["dosyalar"][0]["kod"] == "TR-001"
    assert manifest["dosyalar"][0]["dxf"]["statik_katmanlar"] == ["KOLON\\udc81"]


class _SahteYanit:
    def __init__(self, govde: bytes, bildirilen: int | None, adres="https://ornek.invalid/a.dxf"):
        import io
        self._akis = io.BytesIO(govde)
        self.headers = {"Content-Length": str(bildirilen)} if bildirilen is not None else {}
        self._adres = adres

    def read(self, n=-1):
        return self._akis.read(n)

    def geturl(self):
        return self._adres

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_eksik_govde_reddedilir_tam_govde_kabul(tmp_path, monkeypatch):
    yanitlar = []

    class _Acici:
        def open(self, istek, timeout=None):
            return yanitlar.pop(0)

    monkeypatch.setattr(vs, "_acici", lambda: _Acici())
    monkeypatch.setattr(vs.time, "sleep", lambda s: None)
    yanitlar.extend(_SahteYanit(b"x" * 10, 100) for _ in range(3))
    with pytest.raises(OSError, match="eksik indirme"):
        vs.indir_url("https://ornek.invalid/a.dxf", tmp_path / "a")
    assert not (tmp_path / "a").exists()
    yanitlar.append(_SahteYanit(b"x" * 10, 10))
    assert vs.indir_url("https://ornek.invalid/a.dxf", tmp_path / "b")[1] == 10


def test_https_disi_yonlendirme_reddedilir():
    import urllib.error
    import urllib.request
    isleyici = vs._YalnizHttpsYonlendirme()
    istek = urllib.request.Request("https://ornek.invalid/a.dxf")
    with pytest.raises(urllib.error.URLError, match="https dışı"):
        isleyici.redirect_request(istek, None, 302, "Found", {}, "http://ornek.invalid/a.dxf")
    assert isleyici.redirect_request(istek, None, 302, "Found", {}, "https://cdn.ornek.invalid/a.dxf") is not None


def test_https_dan_http_ye_yanit_reddedilir(tmp_path, monkeypatch):
    class _Acici:
        def open(self, istek, timeout=None):
            return _SahteYanit(b"x" * 10, 10, adres="http://ornek.invalid/a.dxf")

    monkeypatch.setattr(vs, "_acici", lambda: _Acici())
    with pytest.raises(ValueError, match="https dışı"):
        vs.indir_url("https://ornek.invalid/a.dxf", tmp_path / "a")


def test_yol_temizleyici_yerel_klasorleri_gizler(tmp_path):
    from pathlib import Path as _P
    import tempfile as _tf
    metin = (f"{_P(vs.__file__).resolve().parents[1]}/pafta/kat.py; {_tf.gettempdir()}/x/o.dxf; "
             f"{_P.home()}/belgeler/plan.dxf; {tmp_path / 'plan.dxf'}")
    temiz = vs._yol_temizle(metin, cizim=tmp_path / "plan.dxf")
    assert str(_P.home()) not in temiz and str(tmp_path) not in temiz
    assert "<depo>" in temiz and "<cizim>" in temiz


def test_karsilastir_kaynak_ve_neden_degisimini_yakalar(tmp_path):
    eski = _jsonl(tmp_path / "e.jsonl", [
        {"kod": "A", "durum": "TAMAM", "kolon": 1, "kaynak_sha_once": "aa", "kaynak_degismedi": True},
        {"kod": "B", "durum": "BIRIM_DURDU", "neden": "BirimBelirsizHatasi: ... [BIRIM_BELIRSIZ]", "kaynak_sha_once": "bb"},
        {"kod": "C", "durum": "COKME", "neden": "KeyError: 'x'", "kaynak_sha_once": "cc"},
    ])
    yeni = _jsonl(tmp_path / "y.jsonl", [
        {"kod": "A", "durum": "TAMAM", "kolon": 1, "kaynak_sha_once": "aa", "kaynak_degismedi": False},
        {"kod": "B", "durum": "BIRIM_DURDU", "neden": "BirimBelirsizHatasi: ... [BIRIM_GEO_TUTARSIZ]",
         "kaynak_sha_once": "bb"},
        {"kod": "C", "durum": "COKME", "neden": "ZeroDivisionError: x", "kaynak_sha_once": "cc"},
    ])
    farklar = vs.karsilastir(vs._sonuclari_oku(eski), vs._sonuclari_oku(yeni))
    assert farklar["A"] == {"kaynak_degismedi": (True, False)}
    assert farklar["B"]["neden"] == ("BirimBelirsizHatasi [BIRIM_BELIRSIZ]", "BirimBelirsizHatasi [BIRIM_GEO_TUTARSIZ]")
    assert farklar["C"]["neden"] == ("KeyError", "ZeroDivisionError")


def test_yenile_dwg_okumasini_korur(tmp_path):
    hedef = tmp_path / "ds"
    (hedef / "tr_statik").mkdir(parents=True)
    dwg = hedef / "tr_statik" / "TR-001.dwg"
    dwg.write_bytes(b"AC1015" + b"\x00" * 100)
    onceki = {"surum_kodu": "AC1015", "surum": "2000", "donusum": {"durum": "TAMAM"},
              "dxf": {"okundu": True, "insunits": 4, "statik_katmanlar": ["KOLON"]}}
    manifest = {"sema": vs.SEMA, "basarisiz": [], "dosyalar": [
        {"kod": "TR-001", "kategori": "tr_statik", "dosya": "tr_statik/TR-001.dwg", "bicim": "dwg",
         "sha256": vs.sha256_dosya(dwg), "boyut": dwg.stat().st_size, "dwg": onceki}]}
    (hedef / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    assert vs.main(["yenile", "--hedef", str(hedef)]) == 0
    kayit = json.loads((hedef / "manifest.json").read_text(encoding="utf-8"))["dosyalar"][0]
    assert kayit["dwg"]["dxf"]["insunits"] == 4 and vs.baslik_birimi(kayit) == "mm"


def test_rapor_dizini_eski_raporu_birakmaz(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    dizin = tmp_path / "raporlar"
    dizin.mkdir()
    (dizin / "etiket.json").write_text("onceki koşu", encoding="utf-8")
    vs.tek_analiz(dxf, tmp_path / "s.json", baslik_birimi_="cm", rapor_dizini=dizin)
    assert sorted(p.name for p in dizin.iterdir()) == ["baslik.json"]


def test_rapor_ozeti_girdi_klasorunden_bagimsiz_gecici_disinda(tmp_path, monkeypatch):
    # The input-path rule must hold on its own, also when the drawing is not under the temp folder.
    gecici_baska = tmp_path / "sistem_gecici"
    gecici_baska.mkdir()
    monkeypatch.setattr(vs.tempfile, "gettempdir", lambda: str(gecici_baska))
    (tmp_path / "v1").mkdir()
    (tmp_path / "v2").mkdir()
    a = _dxf(tmp_path / "v1" / "plan.dxf")
    b = tmp_path / "v2" / "plan.dxf"
    b.write_bytes(a.read_bytes())

    class _Rapor:
        def __init__(self, yol):
            self._m = json.dumps({"dosya_adi": str(yol), "kolon": 3})

        def to_json(self):
            return self._m

    assert vs.rapor_ozeti_sha256(_Rapor(a), a) == vs.rapor_ozeti_sha256(_Rapor(b), b)


def test_bom_lu_dxf_analizde_okunamadi_sayilir_cokme_degil(tmp_path):
    dxf = _dxf(tmp_path / "plan.dxf")
    bom = tmp_path / "bom.dxf"
    bom.write_bytes(b"\xef\xbb\xbf" + dxf.read_bytes())
    sonuc = vs.tek_analiz(bom, tmp_path / "s.json")
    assert sonuc["durum"] == "DXF_OKUNAMADI", sonuc
    assert sonuc["kaynak_degismedi"] is True
    assert not _yol_iceren_degerler(sonuc, tmp_path)


@pytest.mark.skipif(os.name != "posix", reason="process groups; Windows stops the tree with taskkill /T")
def test_zaman_asiminda_torun_surecler_de_durur(tmp_path):
    # The child starts a grandchild (stands for the DWG reader) that keeps writing a heartbeat.
    nabiz = tmp_path / "nabiz"
    betik = tmp_path / "cocuk.py"
    betik.write_text(
        "import subprocess, sys, time\n"
        "subprocess.Popen([sys.executable, '-c', "
        "'import time, sys\\nwhile True:\\n    open(sys.argv[1], \"a\").write(\"x\")\\n    time.sleep(0.05)', "
        f"{str(nabiz)!r}])\n"
        "time.sleep(60)\n", encoding="utf-8")
    sonuc = vs._cocugu_kos([sys.executable, str(betik)], tmp_path, dict(os.environ), sure=2)
    assert sonuc is None
    time.sleep(0.5)
    boyut = nabiz.stat().st_size
    assert boyut > 0  # the grandchild did run
    time.sleep(1.0)
    assert nabiz.stat().st_size == boyut  # and it was stopped with its parent
