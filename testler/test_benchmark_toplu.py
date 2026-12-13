"""The multi-sheet benchmark must pool correctly and keep holdout and development sheets apart."""
import csv
import json
import math
import os
import shutil
import sys
import tempfile
import types
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tools import benchmark as bm  # noqa: E402
from tools import benchmark_toplu as bt  # noqa: E402
from test_benchmark_araci import _gt_belgesi  # noqa: E402


def _m(tp, fp, fn):
    return {"TP": tp, "FP": fp, "FN": fn}


def _kesir(a, b):
    """Correctly rounded float of a/b, computed independently of the tool."""
    return float(Fraction(a, b))


def _wilson_kok(basari, n, z=1.959963984540054):
    """Wilson bounds as the roots of n (p - pi)^2 = z^2 pi (1 - pi): a route independent of
    the closed form used by the tool."""
    p, k = basari / n, z * z / n
    a, b, c = 1 + k, -(2 * p + k), p * p
    kok = math.sqrt(b * b - 4 * a * c)
    return (-b - kok) / (2 * a), (-b + kok) / (2 * a)


def _havuz(*sayimlar, olcum="dikey"):
    satirlar = [{"kod": f"S{i}", "kullanim": "holdout", "sonuc": {olcum: bm._metrik(gt, det, tp)}}
                for i, (gt, det, tp) in enumerate(sayimlar)]
    return bt.topla(satirlar)["holdout"]["olcumler"][olcum]


def test_wilson_elle_hesaplanan():
    # 8/10: centre (0.8 + 1.9208/10) / 1.38415 ...; reference values from the closed form
    lo, hi = bt.wilson(8, 10)
    assert lo == pytest.approx(0.4901625, abs=1e-6)
    assert hi == pytest.approx(0.9433178, abs=1e-6)
    assert bt.wilson(0, 0) is None
    lo, hi = bt.wilson(5, 5)
    assert hi == pytest.approx(1.0) and 0.5 < lo < 0.6


def test_holdout_ve_gelistirme_ayri_toplanir_ve_olculmeyen_sifir_sayilmaz():
    satirlar = [
        {"kod": "A", "kullanim": "holdout", "isaretleyen": "M1", "ofis": "O1",
         "sonuc": {"dikey": _m(10, 1, 2), "kiris_geometrik": {"olculmedi": "GT_KIRIS işaretlenmedi"},
                   "kiris_tum_adaylar": {"olculmedi": "GT_KIRIS işaretlenmedi"}}},
        {"kod": "B", "kullanim": "holdout", "isaretleyen": "M2", "ofis": "O2",
         "sonuc": {"dikey": _m(5, 0, 0), "kiris_geometrik": _m(3, 1, 1), "kiris_tum_adaylar": _m(4, 2, 0)}},
        {"kod": "C", "kullanim": "gelistirme", "isaretleyen": "M1", "ofis": "O1",
         "sonuc": {"dikey": _m(100, 0, 0), "kiris_geometrik": _m(50, 0, 0), "kiris_tum_adaylar": _m(50, 0, 0)}},
        {"kod": "D", "kullanim": "holdout", "olculmedi": "Etiket ölçeği önerisi yok"},
    ]
    t = bt.topla(satirlar)
    h = t["holdout"]["olcumler"]
    assert (h["dikey"]["TP"], h["dikey"]["FP"], h["dikey"]["FN"]) == (15, 1, 2)
    assert h["dikey"]["precision"] == pytest.approx(15 / 16)
    assert h["dikey"]["recall"] == pytest.approx(15 / 17)
    # exact pooled values: one metric definition, F1 = 2TP / (2TP + FP + FN)
    assert h["dikey"]["precision"] == _kesir(15, 16) and h["dikey"]["recall"] == _kesir(15, 17)
    assert h["dikey"]["f1"] == _kesir(30, 33) and h["dikey"]["tanimsiz"] == {}
    assert h["kiris_geometrik"]["f1"] == _kesir(6, 8) and h["kiris_tum_adaylar"]["f1"] == _kesir(8, 10)
    assert t["gelistirme"]["olcumler"]["dikey"]["f1"] == 1.0
    for alt, ust in (h["dikey"]["precision_wilson95"], h["dikey"]["recall_wilson95"]):
        assert 0.0 < alt < ust < 1.0
    assert h["dikey"]["precision_wilson95"] == pytest.approx(_wilson_kok(15, 16), abs=1e-12)
    assert h["dikey"]["recall_wilson95"] == pytest.approx(_wilson_kok(15, 17), abs=1e-12)
    assert h["kiris_geometrik"]["pafta"] == ["B"] and h["kiris_geometrik"]["olculmedi"] == ["A"]
    assert (h["kiris_geometrik"]["TP"], h["kiris_geometrik"]["FN"]) == (3, 1)
    assert t["holdout"]["pafta_sayisi"] == 2                  # D has no result
    assert t["gelistirme"]["olcumler"]["dikey"]["TP"] == 100   # never mixed into holdout
    assert t["holdout"]["isaretleyen"] == ["M1", "M2"]


def test_manifest_dogrulanir(tmp_path):
    yol = tmp_path / "m.csv"
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(bt.SUTUNLAR)
        w.writerow(["X1", "a.dxf", "inch", "K", "B", "", "", "", "", "", "belki", ""])
        w.writerow(["X1", "", "cm", "K", "B", "", "", "", "", "", "holdout", ""])
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(yol)
    text = str(e.value)
    assert "birim" in text and "holdout ya da gelistirme" in text and "gt_dosyasi" in text and "iki kez" in text


def test_sablon_uzerine_yazmaz(tmp_path):
    yol = tmp_path / "s.csv"
    bt.sablon_yaz(yol)
    assert next(csv.reader(open(yol, encoding="utf-8"))) == list(bt.SUTUNLAR)
    with pytest.raises(SystemExit):
        bt.sablon_yaz(yol)
    assert len(bt.manifest_oku(yol)) == 1           # the example row passes every code check


def test_uctan_uca_cikti_dosya_adini_icermez(tmp_path):
    gt = _gt_belgesi(tmp_path, eksik_kolon=(600, 0))
    gizli = tmp_path / "gizli_musteri_adi_gt.dxf"
    gt.rename(gizli)
    yol = tmp_path / "m.csv"
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(bt.SUTUNLAR)
        w.writerow(["B001", str(gizli), "cm", "KOLON", "KIRIS", "", "", "", "M1", "O1", "holdout", "özel not"])
    ozet = bt.calistir(yol, tmp_path / "cikti")
    assert ozet["eslestirme_protokolu"] == 2
    d = ozet["toplam"]["holdout"]["olcumler"]["dikey"]
    assert (d["TP"], d["FP"], d["FN"]) == (5, 1, 0)           # one real column left unmarked -> FP
    assert (d["precision"], d["recall"], d["f1"]) == (_kesir(5, 6), 1.0, _kesir(10, 11))
    assert d["precision_wilson95"] == pytest.approx(_wilson_kok(5, 6), abs=1e-12)
    assert d["recall_wilson95"][1] == 1.0 and d["recall_wilson95"][0] == pytest.approx(_wilson_kok(5, 5)[0], abs=1e-12)
    dosyalar = sorted(p for p in (tmp_path / "cikti").rglob("*") if p.is_file())
    assert [p.relative_to(tmp_path / "cikti").as_posix() for p in dosyalar] == ["ozet.json", "paftalar/B001.json"]
    for dosya in dosyalar:
        metin = dosya.read_text(encoding="utf-8")
        assert "gizli_musteri_adi" not in metin and "özel not" not in metin
    assert json.loads((tmp_path / "cikti" / "paftalar" / "B001.json").read_text(encoding="utf-8"))["sonuc"]["dosya"] == "B001"


def test_mikro_havuz_kesin_degerler():
    """(TP, FP, FN) = (0, 1, 1) + (3, 0, 0) pooled is (3, 1, 1): P = R = F1 = 3/4 exactly."""
    d = _havuz((1, 1, 0), (3, 3, 3))
    assert (d["TP"], d["FP"], d["FN"]) == (3, 1, 1)
    assert (d["precision"], d["recall"], d["f1"]) == (0.75, 0.75, 0.75) and d["tanimsiz"] == {}
    assert d["precision_wilson95"] == pytest.approx(_wilson_kok(3, 4), abs=1e-12)
    assert d["recall_wilson95"] == pytest.approx(_wilson_kok(3, 4), abs=1e-12)
    # the roots really satisfy the Wilson equation n (p - pi)^2 = z^2 pi (1 - pi)
    for pi in d["precision_wilson95"]:
        assert 4 * (0.75 - pi) ** 2 == pytest.approx(bt.Z95 ** 2 * pi * (1 - pi), abs=1e-12)


def test_sifir_tp_gercek_sifirdir_tek_pafta_ve_havuzda():
    """One reference element, one detection, no match: P = R = F1 = 0, not undefined (Codex B6)."""
    tek = bm._metrik(1, 1, 0)
    assert (tek["precision"], tek["recall"], tek["f1"]) == (0.0, 0.0, 0.0) and tek["tanimsiz"] == {}
    d = _havuz((1, 1, 0))
    assert (d["TP"], d["FP"], d["FN"]) == (0, 1, 1)
    for ad in ("precision", "recall", "f1"):
        assert d[ad] is not None and d[ad] == 0.0
    assert d["tanimsiz"] == {}
    for aralik in (d["precision_wilson95"], d["recall_wilson95"]):   # 0 of 1 element
        assert aralik[0] == 0.0 and aralik[1] == pytest.approx(_wilson_kok(0, 1)[1], abs=1e-12)


@pytest.mark.parametrize("sayim, beklenen, nedenler", [
    # (gt, tespit, TP) -> (P, R, F1), undefined metrics with their reasons
    ((0, 0, 0), (None, None, None), {"precision": "TESPIT_YOK", "recall": "REFERANS_ELEMANI_YOK",
                                     "f1": "TESPIT_VE_REFERANS_ELEMANI_YOK"}),
    ((0, 2, 0), (0.0, None, 0.0), {"recall": "REFERANS_ELEMANI_YOK"}),        # only false positives
    ((3, 0, 0), (None, 0.0, 0.0), {"precision": "TESPIT_YOK"}),               # only misses
    ((2, 2, 2), (1.0, 1.0, 1.0), {}),
])
def test_tanimsiz_ile_sifir_ayrilir(sayim, beklenen, nedenler):
    for d in (bm._metrik(*sayim), _havuz(sayim)):
        assert (d["precision"], d["recall"], d["f1"]) == beklenen
        for v in (d["precision"], d["recall"], d["f1"]):
            assert v is None or type(v) is float
        assert d["tanimsiz"] == nedenler
    gt, tespit, tp = sayim
    assert bm.metrik_hesapla(tp, tespit - tp, gt - tp) == {
        "precision": beklenen[0], "recall": beklenen[1], "f1": beklenen[2], "tanimsiz": nedenler}


def test_ozet_wilson_bagimsizlik_uyarisini_tasir():
    assert "bağımsız" in bt.WILSON_NOTU and "garanti etmez" in bt.WILSON_NOTU
    assert "bağımsız" in bt.wilson.__doc__ or "independent" in bt.wilson.__doc__


def test_eksik_referans_havuza_girmez_dogrulanmis_bos_girer():
    """Missing reference: listed as not measured. Verified-empty reference: pooled with gt = 0."""
    satirlar = [
        {"kod": "E1", "kullanim": "holdout",
         "sonuc": {"dikey": {"olculmedi": bm.OLCULMEDI_DIKEY, "tespit": 6}, "kiris_geometrik": _m(2, 0, 0)}},
        {"kod": "E2", "kullanim": "holdout",
         "sonuc": {"dikey": {**bm._metrik(0, 3, 0), "dogrulanmis_bos_referans": True}}},
        {"kod": "E3", "kullanim": "holdout", "sonuc": {"dikey": bm._metrik(4, 4, 4)}},
    ]
    d = bt.topla(satirlar)["holdout"]["olcumler"]["dikey"]
    assert d["pafta"] == ["E2", "E3"] and d["olculmedi"] == ["E1"]
    assert (d["TP"], d["FP"], d["FN"]) == (4, 3, 0)
    assert (d["precision"], d["recall"], d["f1"]) == (_kesir(4, 7), 1.0, _kesir(8, 11))


def test_cift_isaretli_paftalar_grup_basina_listelenir():
    uyari = lambda tur: {"tur": tur, "handle": ["A", "B"]}
    satirlar = [
        {"kod": "C1", "kullanim": "holdout", "sonuc": {"dikey": _m(1, 0, 0), "gt_uyarilari": [uyari("CIFT_DIKEY_ISARET")]}},
        {"kod": "C2", "kullanim": "holdout", "sonuc": {"dikey": _m(1, 0, 0), "gt_uyarilari": [
            uyari("CIFT_KIRIS_ISARETI"), uyari("CIFT_KIRIS_ISARETI"), uyari("CIFT_DIKEY_ISARET")]}},
        {"kod": "C3", "kullanim": "holdout", "sonuc": {"dikey": _m(1, 0, 0), "gt_uyarilari": []}},
        {"kod": "C4", "kullanim": "gelistirme", "sonuc": {"dikey": _m(1, 0, 0), "gt_uyarilari": [uyari("CIFT_KIRIS_ISARETI")]}},
    ]
    t = bt.topla(satirlar)
    assert t["holdout"]["cift_isaretli_pafta"] == {"CIFT_DIKEY_ISARET": ["C1", "C2"], "CIFT_KIRIS_ISARETI": ["C2"]}
    assert t["gelistirme"]["cift_isaretli_pafta"] == {"CIFT_KIRIS_ISARETI": ["C4"]}
    assert t["holdout"]["olcumler"]["dikey"]["TP"] == 3        # pooled as marked, but visible


def test_farkli_eslestirme_protokolleri_tek_havuzda_toplanmaz():
    """Protocol 1 results (no field) and protocol 2 results are not comparable (docs section 7)."""
    eski = {"kod": "V1", "kullanim": "holdout", "sonuc": {"dikey": _m(1, 1, 1)}}
    yeni = {"kod": "V2", "kullanim": "holdout", "sonuc": {"dikey": _m(2, 0, 0), "eslestirme_protokolu": 2}}
    with pytest.raises(ValueError):
        bt.topla([eski, yeni])
    assert bt.topla([yeni])["holdout"]["olcumler"]["dikey"]["TP"] == 2
    assert bt.topla([eski])["holdout"]["olcumler"]["dikey"]["TP"] == 1


def _manifest(tmp_path, satirlar, ad="m.csv"):
    yol = tmp_path / ad
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(bt.SUTUNLAR)
        for kod, gt, kullanim, *aile in satirlar:
            w.writerow([kod, gt, "cm", "KOLON", "KIRIS", "", "", "", "M1", "O1", kullanim, "", *aile])
    return yol


@pytest.mark.parametrize("kod", ["ozet", "OZET", "Ozet", "con", "CON", "prn", "Aux", "nul", "COM1", "com9",
                                 "lpt1", "LPT9"])
def test_ayrilmis_kod_reddedilir(tmp_path, kod):
    """Codex B5: kod "ozet" made a sheet record overwrite the summary; device names break Windows."""
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(_manifest(tmp_path, [(kod, "a.dxf", "holdout")]))
    assert str(e.value) == "Manifest hatalı:\n  satır 2: " + bt.kod_hatasi(kod)     # the code is not echoed
    assert "ayrılmış" in bt.kod_hatasi(kod)


@pytest.mark.parametrize("kod", ["../B001", "a/b", "a\\b", "B.001", "B 001", "-B001", "_B001", "Ｂ００１", "B001é",
                                 "x" * 33, "B001.json", "ozet.json", "C:", "~B001"])
def test_guvensiz_kod_reddedilir_ve_metinde_tekrarlanmaz(tmp_path, kod):
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(_manifest(tmp_path, [(kod, "a.dxf", "holdout")]))
    assert str(e.value) == "Manifest hatalı:\n  satır 2: " + bt.kod_hatasi(kod)     # the code is not echoed
    assert "güvenli anonim kod değil" in bt.kod_hatasi(kod) and kod not in str(e.value)


@pytest.mark.parametrize("ikinci", ["B001", "b001", "B001 "])
def test_harf_buyuklugu_ve_unicode_esdegeri_cakisir(tmp_path, ikinci):
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(_manifest(tmp_path, [("B001", "a.dxf", "holdout"), (ikinci, "b.dxf", "holdout")]))
    assert "satır 3: kod satır 2 ile aynı" in str(e.value)
    assert bt.kod_anahtari("ｂ００１") == bt.kod_anahtari("B001")        # NFKC + casefold: same key


def test_n_satir_n_ayri_kayit_ve_bir_ozet(tmp_path):
    kodlar = ["B001", "B002", "b_3", "X-4"]
    yol = _manifest(tmp_path, [(k, str(tmp_path / f"yok_{i}.dxf"), "holdout") for i, k in enumerate(kodlar)])
    bt.calistir(yol, tmp_path / "cikti")
    dosyalar = sorted(p.relative_to(tmp_path / "cikti").as_posix()
                      for p in (tmp_path / "cikti").rglob("*") if p.is_file())
    assert dosyalar == ["ozet.json"] + sorted(f"paftalar/{k}.json" for k in kodlar)
    for k in kodlar:
        assert json.loads((tmp_path / "cikti" / "paftalar" / f"{k}.json").read_text(encoding="utf-8"))["kod"] == k
    ozet = json.loads((tmp_path / "cikti" / "ozet.json").read_text(encoding="utf-8"))
    assert sorted(ozet["olculmeyen"]) == sorted(kodlar)


def test_var_olan_cikti_klasorune_yazilmaz(tmp_path):
    cikti = tmp_path / "cikti"
    cikti.mkdir()
    (cikti / "ozet.json").write_text("kullanıcının dosyası", encoding="utf-8")
    yol = _manifest(tmp_path, [("B001", str(tmp_path / "yok.dxf"), "holdout")])
    with pytest.raises(SystemExit):
        bt.calistir(yol, cikti)
    assert [p.name for p in cikti.iterdir()] == ["ozet.json"]
    assert (cikti / "ozet.json").read_text(encoding="utf-8") == "kullanıcının dosyası"


def _kopya_reddi(tmp_path, satirlar):
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(_manifest(tmp_path, satirlar))
    metin = str(e.value)
    assert str(tmp_path) not in metin and ".dxf" not in metin          # rows and codes only, never paths
    return metin


def test_ayni_icerik_iki_ad_iki_grupta_reddedilir(tmp_path):
    """Codex B4 (kanit/olcut.py): the same bytes under two names in holdout and gelistirme were accepted."""
    for ad in ("sheet_a.dxf", "sheet_b.dxf"):
        (tmp_path / ad).write_bytes(b"ayni")
    metin = _kopya_reddi(tmp_path, [("A1", str(tmp_path / "sheet_a.dxf"), "holdout"),
                                    ("B1", str(tmp_path / "sheet_b.dxf"), "gelistirme")])
    assert "satır 2 (A1, holdout) ve satır 3 (B1, gelistirme): aynı içerik (SHA-256) hem holdout hem gelistirme" in metin


def test_yol_takma_adi_ve_sabit_baglanti_ayni_dosya_sayilir(tmp_path):
    import os
    asil = tmp_path / "asil.dxf"
    asil.write_bytes(b"pafta")
    (tmp_path / "alt").mkdir()
    takma_adlar = [str(tmp_path / "alt" / ".." / "asil.dxf")]
    try:
        os.symlink(asil, tmp_path / "bag.dxf")
        takma_adlar.append(str(tmp_path / "bag.dxf"))
    except (OSError, NotImplementedError):
        pass                                          # no symlink right (Windows): the other aliases remain
    os.link(asil, tmp_path / "sert.dxf")
    takma_adlar.append(str(tmp_path / "sert.dxf"))
    for takma in takma_adlar:
        metin = _kopya_reddi(tmp_path, [("A1", str(asil), "holdout"), ("B1", takma, "gelistirme")])
        assert "aynı dosya hem holdout hem gelistirme" in metin


def test_ayni_grupta_ayni_icerik_iki_kez_reddedilir(tmp_path):
    for ad in ("x1.dxf", "x2.dxf", "x3.dxf"):
        (tmp_path / ad).write_bytes(b"ayni" if ad != "x3.dxf" else b"farkli")
    metin = _kopya_reddi(tmp_path, [("A1", str(tmp_path / "x1.dxf"), "holdout"),
                                    ("A2", str(tmp_path / "x2.dxf"), "holdout"),
                                    ("A3", str(tmp_path / "x3.dxf"), "holdout")])
    assert "satır 2 (A1, holdout) ve satır 3 (A2, holdout): aynı içerik (SHA-256) aynı grupta iki kez" in metin
    assert "A3" not in metin


def test_kopya_iletisi_gecersiz_kodu_ve_grubu_yinelemez(tmp_path):
    """Review of B4: the copy message printed the raw kod and kullanim cells, so a path given as
    the code or as the group reached the console. Only validated values are named, and a row whose
    group is invalid is not described as "holdout and gelistirme"."""
    gizli = tmp_path / "OZEL_KLASOR_R4QX"
    gizli.mkdir()
    asil, kopya = gizli / "Musteri_R4QX_plan.dxf", gizli / "kopya.dxf"
    for yol in (asil, kopya):
        yol.write_bytes(b"ayni")
    durumlar = [
        ([(str(asil), str(asil), "holdout"), ("B002", str(asil), "holdout")],
         "satır 2 (holdout) ve satır 3 (B002, holdout): aynı dosya aynı grupta iki kez"),
        ([("B001", str(asil), str(asil)), ("B002", str(kopya), "holdout")],
         "satır 2 (B001) ve satır 3 (B002, holdout): aynı içerik (SHA-256) iki satırda; iki kez sayılırdı"),
        ([("B001", str(asil), "holdout"), ("B002", str(kopya), "gelistirme")],
         "satır 2 (B001, holdout) ve satır 3 (B002, gelistirme): aynı içerik (SHA-256) hem holdout hem gelistirme"),
    ]
    for satirlar, beklenen in durumlar:
        metin = _kopya_reddi(tmp_path, satirlar)
        assert beklenen in metin
        for iz in (str(gizli), gizli.name, asil.name, asil.stem, "R4QX"):
            assert iz not in metin and iz.casefold() not in metin.casefold(), iz


def test_ayni_aile_iki_grupta_reddedilir_ayni_grupta_kabul(tmp_path):
    for ad in ("y1.dxf", "y2.dxf", "y3.dxf"):
        (tmp_path / ad).write_bytes(ad.encode())     # different bytes: only the family links them
    metin = _kopya_reddi(tmp_path, [("A1", str(tmp_path / "y1.dxf"), "holdout", "F7"),
                                    ("A2", str(tmp_path / "y2.dxf"), "gelistirme", "f7"),
                                    ("A3", str(tmp_path / "y3.dxf"), "holdout", "F8")])
    assert "satırlar 2, 3: aynı aile kodu hem holdout hem gelistirme" in metin
    assert len(bt.manifest_oku(_manifest(tmp_path, [("A1", str(tmp_path / "y1.dxf"), "holdout", "F7"),
                                                    ("A2", str(tmp_path / "y2.dxf"), "holdout", "F7")]))) == 2
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(_manifest(tmp_path, [("A1", str(tmp_path / "y1.dxf"), "holdout", "F 7/x")]))
    assert "aile güvenli anonim kod değil" in str(e.value) and "F 7/x" not in str(e.value)


def test_eksik_dosya_manifesti_reddetmez_digerleri_olculur(tmp_path):
    gt = _gt_belgesi(tmp_path, eksik_kolon=(600, 0))
    yol = _manifest(tmp_path, [("B001", str(gt), "holdout", "F1"), ("B002", str(tmp_path / "yok.dxf"), "holdout", "F2")])
    assert len(bt.manifest_oku(yol)) == 2
    ozet = bt.calistir(yol, tmp_path / "cikti")
    d = ozet["toplam"]["holdout"]["olcumler"]["dikey"]
    assert d["pafta"] == ["B001"] and (d["TP"], d["FP"], d["FN"]) == (5, 1, 0)
    assert list(ozet["olculmeyen"]) == ["B002"]
    assert ozet["kopya_denetimi"]["aile_kodu_olmayan_satir"] == 0 and "uyari" not in ozet["kopya_denetimi"]


def _sinirli_sure(islev, sure=20):
    """Run in a daemon thread; the old code hashed /dev/zero (never ends) or blocked on a pipe."""
    import threading
    sonuc = {}

    def calis():
        try:
            islev()
        except BaseException as exc:                # noqa: BLE001 - the outcome is checked below
            sonuc["hata"] = exc

    t = threading.Thread(target=calis, daemon=True)
    t.start()
    t.join(sure)
    assert not t.is_alive(), "manifest check did not finish (it opened a non-regular file)"
    return sonuc.get("hata")


@pytest.mark.parametrize("tur", ["klasor", "aygit", "boru"])
def test_normal_olmayan_gt_dosyasi_acilmadan_reddedilir(tmp_path, tur):
    if tur == "klasor":
        gt = tmp_path / "klasor"
        gt.mkdir()
    elif tur == "aygit":
        if not os.path.exists("/dev/zero"):
            pytest.skip("no /dev/zero on this platform")
        gt = Path("/dev/zero")
    else:
        if not hasattr(os, "mkfifo"):
            pytest.skip("no named pipes on this platform")
        gt = tmp_path / "boru"
        os.mkfifo(gt)
    yol = _manifest(tmp_path, [("B001", str(gt), "holdout")])
    hata = _sinirli_sure(lambda: bt.manifest_oku(yol))
    assert isinstance(hata, SystemExit)
    assert str(hata) == ("Manifest hatalı:\n  satır 2: GT dosyası normal bir dosya değil "
                         "(aygıt, klasör ya da adlandırılmış boru)")


def test_aile_kodu_yoksa_ozet_icerik_ozetinin_sinirini_soyler(tmp_path):
    yol = _manifest(tmp_path, [("B001", str(tmp_path / "yok.dxf"), "holdout")])
    ozet = bt.calistir(yol, tmp_path / "cikti")
    assert ozet["kopya_denetimi"]["aile_kodu_olmayan_satir"] == 1
    assert ozet["kopya_denetimi"]["uyari"] == bt.AILE_UYARISI and "yeniden kaydedilmiş" in bt.AILE_UYARISI


# --- Codex B1: no private path, file name or exception text in anonymous output ---

def _ozel_paftalar(tmp_path):
    """Synthetic sheets in a folder whose name and file names carry a unique private marker."""
    import ezdxf
    gizli = tmp_path / "OZELKLASOR_Q7ZK"
    gizli.mkdir()
    yollar = {}
    _gt_belgesi(tmp_path).rename(gizli / "MUSTERI_Q7ZK_basari.dxf")
    yollar["basari"] = gizli / "MUSTERI_Q7ZK_basari.dxf"
    iki_bolge = _gt_belgesi(tmp_path, eksik_kolon=(0, 0))
    doc = ezdxf.readfile(iki_bolge)
    doc.modelspace().add_lwpolyline([(2000, 2000), (2100, 2000), (2100, 2100), (2000, 2100)], close=True,
                                    dxfattribs={"layer": "GT_BOLGE"})
    yollar["red"] = gizli / "MUSTERI_Q7ZK_iki_bolge.dxf"
    doc.saveas(yollar["red"])
    iki_bolge.unlink()
    _gt_belgesi(tmp_path, eksik_kolon=(1200, 0)).rename(gizli / "MUSTERI_Q7ZK_etiketsiz.dxf")
    yollar["etiket"] = gizli / "MUSTERI_Q7ZK_etiketsiz.dxf"
    yollar["bozuk"] = gizli / "BOZUK_Q7ZK.dxf"
    yollar["bozuk"].write_bytes(bytes(range(256)) * 12)
    yollar["eksik"] = gizli / "EKSIK_Q7ZK.dxf"
    return gizli, yollar


def _ozel_izler(tmp_path, gizli, yollar):
    izler = {str(tmp_path), str(gizli), gizli.name, "Q7ZK", "gizli not"}
    for yol in yollar.values():
        izler |= {str(yol), yol.name, yol.stem}
    return izler


def test_ozel_yol_hicbir_ciktiya_sizmaz(tmp_path, capfd, monkeypatch):
    """Codex B1 (P1): success, missing, garbage and refused rows; console (file-descriptor level),
    every output file (recursive) and the summary carry no path, folder marker, basename or stem;
    one bad row does not remove the others; the temporary copies are gone; details only in the
    private log the user chose."""
    import tempfile
    gecici = tmp_path / "gecici"
    gecici.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(gecici))
    gizli, yollar = _ozel_paftalar(tmp_path)
    yol = tmp_path / "m.csv"
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(bt.SUTUNLAR)
        for kod, ad, birim, kullanim in (("B001", "basari", "cm", "holdout"), ("B002", "eksik", "cm", "holdout"),
                                         ("B003", "bozuk", "cm", "holdout"), ("B004", "red", "cm", "gelistirme"),
                                         ("B005", "etiket", "etiket", "gelistirme")):
            w.writerow([kod, str(yollar[ad]), birim, "KOLON", "KIRIS", "", "", "", "M1", "O1", kullanim,
                        "gizli not Q7ZK", f"F{kod[-1]}"])
    once = sorted(p.name for p in gecici.iterdir())
    gunluk = tmp_path / "ozel_gunluk.txt"
    bt.main([str(yol), "--cikti", str(tmp_path / "cikti"), "--ozel-gunluk", str(gunluk)])
    konsol = capfd.readouterr()
    dosyalar = [p for p in (tmp_path / "cikti").rglob("*") if p.is_file()]
    metinler = {"stdout": konsol.out, "stderr": konsol.err,
                **{p.relative_to(tmp_path).as_posix(): p.read_text(encoding="utf-8") for p in dosyalar}}
    for iz in _ozel_izler(tmp_path, gizli, yollar):
        for ad, metin in metinler.items():
            assert iz not in metin and iz.casefold() not in metin.casefold(), (iz, ad)
    ozet = json.loads((tmp_path / "cikti" / "ozet.json").read_text(encoding="utf-8"))
    assert ozet["olculmeyen"] == {"B002": {"durum": "HATA", "kod": "DOSYA_YOK"},
                                  "B003": {"durum": "HATA", "kod": "OKUMA_HATASI"},
                                  "B004": {"durum": "OLCULMEDI", "kod": "GT_BOLGE_SAYISI"},
                                  "B005": {"durum": "OLCULMEDI", "kod": "ETIKET_OLCEGI_YOK"}}
    d = ozet["toplam"]["holdout"]["olcumler"]["dikey"]
    assert d["pafta"] == ["B001"] and (d["TP"], d["FP"], d["FN"]) == (6, 0, 0)    # the bad rows took nothing
    assert len(dosyalar) == 6
    kayit = json.loads((tmp_path / "cikti" / "paftalar" / "B001.json").read_text(encoding="utf-8"))
    assert "bolge" not in kayit["sonuc"] and kayit["sonuc"]["bolge_boyutu_cm"] == [1400.0, 1000.0]
    assert "B002: HATA DOSYA_YOK" in konsol.out and "B004: OLCULMEDI GT_BOLGE_SAYISI" in konsol.out
    assert sorted(p.name for p in gecici.iterdir()) == once == []        # no sca-bench-* left behind
    detay = gunluk.read_text(encoding="utf-8")
    assert "EKSIK_Q7ZK.dxf" in detay and "Traceback" in detay and "B001" not in detay


def test_hata_metni_ve_red_metni_kayda_gecmez(tmp_path, capfd):
    """Exception texts with a path, a bare SystemExit and a coded refusal: codes only outside the log."""
    import types
    from tools.benchmark import OlcumReddi
    sir = str(tmp_path / "GIZLI_Q7ZK_proje" / "pafta.dxf")
    hatalar = {"H1": RuntimeError(f"beklenmedik {sir}"), "H2": SystemExit(f"çık {sir}"),
               "H3": OlcumReddi("GT_BOLGE_SAYISI", f"bölge yok {sir}"), "H4": PermissionError(13, "izin", sir),
               "H5": UnicodeDecodeError("utf-8", b"\xff", 0, 1, sir)}

    def calistir(args):
        raise hatalar[args.kod_testi]

    sahte = types.SimpleNamespace(calistir=calistir)
    monkey_args = bt._args
    try:
        bt._args = lambda s: types.SimpleNamespace(kod_testi=s["kod"])
        (tmp_path / "p").mkdir()
        with open(tmp_path / "g.txt", "x", encoding="utf-8") as gunluk:
            kayitlar = [bt._olc_satir(sahte, {"kod": k, "kullanim": "holdout"}, tmp_path / "p", gunluk) for k in hatalar]
    finally:
        bt._args = monkey_args
    assert [(k["durum"], k["neden_kodu"]) for k in kayitlar] == [
        ("HATA", "BEKLENMEYEN"), ("HATA", "BEKLENMEYEN"), ("OLCULMEDI", "GT_BOLGE_SAYISI"),
        ("HATA", "IZIN_YOK"), ("HATA", "OKUMA_HATASI")]
    konsol = capfd.readouterr()
    for metin in [konsol.out, konsol.err] + [p.read_text(encoding="utf-8") for p in (tmp_path / "p").iterdir()]:
        assert "Q7ZK" not in metin and str(tmp_path) not in metin
    assert (tmp_path / "g.txt").read_text(encoding="utf-8").count("GIZLI_Q7ZK_proje") == 5


@pytest.mark.parametrize("exc, kod", [(FileNotFoundError(2, "x"), "DOSYA_YOK"), (PermissionError(13, "x"), "IZIN_YOK"),
                                      (IsADirectoryError(21, "x"), "OKUMA_HATASI"), (OSError("x"), "OKUMA_HATASI"),
                                      (UnicodeDecodeError("utf-8", b"\xff", 0, 1, "x"), "OKUMA_HATASI"),
                                      (ValueError("x"), "BEKLENMEYEN"), (KeyError("x"), "BEKLENMEYEN")])
def test_hata_kodu_siniflari(exc, kod):
    assert bt.hata_kodu(exc) == kod


def test_dxf_yapi_hatasi_okuma_hatasidir():
    from ezdxf.lldxf.const import DXFStructureError
    assert bt.hata_kodu(DXFStructureError("missing ENDSEC")) == "OKUMA_HATASI"


def test_anonim_yalniz_izinli_alanlari_tasir():
    sonuc = {"dosya": "OZEL_Q7ZK.dxf", "bolge": (1234567.0, 4567890.0, 1235967.0, 4568890.0), "birim": "cm",
             "bolge_boyutu_cm": [1400.0, 1000.0], "eslestirme_protokolu": 2, "sure_s": 1.0, "tepe_rss_mb": 10.0,
             "gizli_alan": "Q7ZK", "gt_uyarilari": [{"tur": "CIFT_DIKEY_ISARET", "handle": ["A", "B"], "yol": "Q7ZK"}],
             "dikey": {"gt": 1, "TP": 1, "yol": "/OZEL/Q7ZK", "FN_gt_handle": ["2F"]},
             "referans_durumu": {"referans_hatasi": {"2F": "Q7ZK beyin teyidi"}, "dogrulanmis_bos": ["kiris"]}}
    temiz = bt.anonim(sonuc, "B001")
    metin = json.dumps(temiz, ensure_ascii=False)
    assert "Q7ZK" not in metin and "1234567" not in metin and "4568890" not in metin
    assert temiz["dosya"] == "B001" and temiz["dikey"] == {"gt": 1, "TP": 1, "FN_gt_handle": ["2F"]}
    assert temiz["referans_durumu"] == {"referans_hatasi": ["2F"], "dogrulanmis_bos": ["kiris"]}
    assert temiz["gt_uyarilari"] == [{"tur": "CIFT_DIKEY_ISARET", "handle": ["A", "B"]}]


@pytest.mark.parametrize("alan, deger", [("kod", "ZEPHYRA1"), ("kod", "Plan_Q7ZK"), ("isaretleyen", "ZEPH"),
                                         ("ofis", "projeler"), ("aile", "PROJE7"), ("kod", "pafta"),
                                         ("kod", "B001")])
def test_anonim_kod_alani_dosya_ya_da_klasor_adini_tasiyamaz(tmp_path, alan, deger):
    klasor = tmp_path / "Projeler_Q7ZK" / "ZEPHYRA_ofisi"
    klasor.mkdir(parents=True)
    gt = klasor / ("B001_gt.dxf" if deger == "B001" else "pafta.dxf")   # a file named after the code is refused too
    gt.write_bytes(b"x")
    satir = {"kod": "B001", "gt_dosyasi": str(gt), "birim": "cm", "kolon": "K", "kiris": "B",
             "isaretleyen": "M1", "ofis": "O1", "aile": "F1", "kullanim": "holdout", alan: deger}
    yol = tmp_path / "m.csv"
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=bt.SUTUNLAR)
        w.writeheader()
        w.writerow(satir)
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(yol)
    assert f"satır 2: {alan} GT dosyasının adını ya da bir klasör adını içeriyor" in str(e.value)
    assert deger not in str(e.value) and "Q7ZK" not in str(e.value) and str(tmp_path) not in str(e.value)


@pytest.mark.parametrize("alan", ["isaretleyen", "ofis"])
def test_isaretleyen_ve_ofis_de_anonim_kod_olmali(tmp_path, alan):
    yol = tmp_path / "m.csv"
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=bt.SUTUNLAR)
        w.writeheader()
        w.writerow({"kod": "B001", "gt_dosyasi": "a.dxf", "birim": "cm", "kolon": "K", "kiris": "B",
                    "kullanim": "holdout", alan: "Ad Soyad Mühendislik"})
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(yol)
    assert f"{alan} güvenli anonim kod değil" in str(e.value) and "Soyad" not in str(e.value)


def test_ozel_gunluk_cikti_klasorunde_olamaz_ve_ustune_yazilmaz(tmp_path):
    yol = _manifest(tmp_path, [("B001", str(tmp_path / "yok.dxf"), "holdout")])
    with pytest.raises(SystemExit) as e:
        bt.calistir(yol, tmp_path / "cikti", tmp_path / "cikti" / "gunluk.txt")
    assert "çıktı klasörünün içinde" in str(e.value) and not (tmp_path / "cikti").exists()
    var_olan = tmp_path / "gunluk.txt"
    var_olan.write_text("kullanıcının", encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        bt.calistir(yol, tmp_path / "cikti", var_olan)
    assert str(tmp_path) not in str(e.value) and var_olan.read_text(encoding="utf-8") == "kullanıcının"
    assert not (tmp_path / "cikti").exists()


def test_manifest_okunamazsa_yol_yazilmaz(tmp_path):
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(tmp_path / "OZEL_Q7ZK" / "yok.csv")
    assert str(e.value) == "Manifest okunamadı (DOSYA_YOK)."


def test_kopya_iletisi_dosya_ya_da_klasor_adi_tasiyan_kodu_yinelemez(tmp_path):
    """Review of B1 (g): a code of the safe pattern that is the GT file's stem or a folder name is
    refused, but the copy message still printed it. Such a code is no longer named anywhere."""
    gizli = tmp_path / "Musteri_R4QX"
    gizli.mkdir()
    asil, kopya = gizli / "Zephyra_R4QX_Konut.dxf", gizli / "kopya.dxf"
    for yol in (asil, kopya):
        yol.write_bytes(b"ayni")
    for kod in ("Zephyra_R4QX_Konut", "Musteri_R4QX"):
        metin = _kopya_reddi(tmp_path, [(kod, str(asil), "holdout"), ("B002", str(kopya), "gelistirme")])
        assert "satır 2: kod GT dosyasının adını ya da bir klasör adını içeriyor" in metin
        assert ("satır 2 (holdout) ve satır 3 (B002, gelistirme): aynı içerik (SHA-256) hem holdout hem "
                "gelistirme") in metin
        assert "R4QX" not in metin and "zephyra" not in metin.casefold() and "musteri" not in metin.casefold()


@pytest.mark.parametrize("kod, ret", [("Xyz1", True), ("Qwe2", True), ("B001-Xyz", True), ("AQweA", True),
                                      ("Xyz_", True), ("xYZx", True), ("Bx", True),
                                      ("A1", False), ("B001", False), ("Xy1", False), ("Bx01", False)])
def test_uc_ve_daha_uzun_ad_kodun_icinde_olamaz(tmp_path, kod, ret):
    """Review of B1 (e): a 3-letter folder (a short person name) or file stem inside a code passed,
    because only equality and shared 4-character runs were checked. Names of 3 or more characters
    may not appear inside a code; 1-2 character names are compared for equality only."""
    klasor = tmp_path / "Xyz" / "Bx"
    klasor.mkdir(parents=True)
    gt = klasor / "Qwe.dxf"
    gt.write_bytes(b"x")
    yol = _manifest(tmp_path, [(kod, str(gt), "holdout")])
    if not ret:
        assert len(bt.manifest_oku(yol)) == 1
        return
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(yol)
    assert "satır 2: kod GT dosyasının adını ya da bir klasör adını içeriyor" in str(e.value)
    assert kod not in str(e.value)


def test_anonim_referans_durumunda_handle_olmayan_anahtari_tasimaz():
    """Review of B1 (d): free-text keys of the reference states were copied into the record."""
    sonuc = {"referans_durumu": {"referans_hatasi": {"2F": "a", "OZEL R4QX anahtar": "b"},
                                 "inceleme_bekliyor": {"3a": "c"},
                                 "dogrulanmis_ek": {"1A-2B": "d", "OZEL_R4QX serbest": "e"},
                                 "dogrulanmis_bos": ["kiris", "R4QX"], "R4QX_ek_durum": {"4C": "f"}}}
    temiz = bt.anonim(sonuc, "B001")
    assert temiz["referans_durumu"] == {"referans_hatasi": ["2F"], "inceleme_bekliyor": ["3a"],
                                        "dogrulanmis_ek": ["1A-2B"], "dogrulanmis_bos": ["kiris"]}
    assert "R4QX" not in json.dumps(temiz, ensure_ascii=False)


def test_serbest_metin_referans_durumu_kodla_olculmez_iz_birakmaz(tmp_path, capfd):
    gizli = tmp_path / "OZEL_R4QX"
    gizli.mkdir()
    gt1 = _gt_belgesi(tmp_path).rename(gizli / "R4QX_bir.dxf")
    gt2 = _gt_belgesi(tmp_path, eksik_kolon=(600, 0)).rename(gizli / "R4QX_iki.dxf")
    iyi, kotu = gizli / "R4QX_durum_iyi.json", gizli / "R4QX_durum_kotu.json"
    iyi.write_text(json.dumps({"inceleme_bekliyor": {"ffff": "R4QX gerekçe"}}), encoding="utf-8")
    kotu.write_text(json.dumps({"referans_hatasi": {"R4QX gerekçe anahtarı": "x"},
                                "dogrulanmis_ek": {"R4QX serbest": "y"}}), encoding="utf-8")
    yol = tmp_path / "m.csv"
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(bt.SUTUNLAR)
        for kod, gt, durum in (("B001", gt1, iyi), ("B002", gt2, kotu)):
            w.writerow([kod, str(gt), "cm", "KOLON", "KIRIS", "", "", str(durum), "M1", "O1", "holdout", "", "F1"])
    bt.main([str(yol), "--cikti", str(tmp_path / "cikti")])
    konsol = capfd.readouterr()
    metinler = [konsol.out, konsol.err] + [p.read_text(encoding="utf-8")
                                           for p in (tmp_path / "cikti").rglob("*") if p.is_file()]
    assert not any("R4QX" in m or str(tmp_path) in m for m in metinler)
    ozet = json.loads((tmp_path / "cikti" / "ozet.json").read_text(encoding="utf-8"))
    assert ozet["olculmeyen"] == {"B002": {"durum": "OLCULMEDI", "kod": "REFERANS_DURUMU_HATALI"}}
    kayit = json.loads((tmp_path / "cikti" / "paftalar" / "B001.json").read_text(encoding="utf-8"))
    assert kayit["sonuc"]["referans_durumu"]["inceleme_bekliyor"] == ["ffff"]


def test_cikti_yazilamazsa_yol_yazilmaz_ayrinti_yalniz_ozel_gunlukte(tmp_path, monkeypatch):
    """A failing output write (no right, disk full) raised an OSError whose traceback names the
    output folder; now a coded stop, the text only in the private log the user chose."""
    gizli = tmp_path / "OZEL_R4QX"
    gizli.mkdir()
    yol = _manifest(tmp_path, [("B001", str(gizli / "yok.dxf"), "holdout")])

    def dolu(hedef, veri):
        raise OSError(28, "No space left on device", str(hedef))

    monkeypatch.setattr(bt, "_yeni_dosya", dolu)
    gunluk = tmp_path / "gunluk.txt"
    with pytest.raises(SystemExit) as e:
        bt.calistir(yol, gizli / "cikti", gunluk)
    assert str(e.value).startswith("Çıktı yazılamadı (YAZMA_HATASI)")
    assert "R4QX" not in str(e.value) and str(tmp_path) not in str(e.value)
    assert e.value.__cause__ is None and e.value.__suppress_context__
    assert "OZEL_R4QX" in gunluk.read_text(encoding="utf-8")


# --- Codex second audit N1: a code equal to ANOTHER row's file name was published ---

def _satirlar_dosyasi(tmp_path, satirlar, ad="m.csv"):
    """Manifest from dicts (missing columns empty)."""
    yol = tmp_path / ad
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=bt.SUTUNLAR)
        w.writeheader()
        for s in satirlar:
            w.writerow({"birim": "cm", "kolon": "KOLON", "kiris": "KIRIS", "isaretleyen": "M1", "ofis": "O1", **s})
    return yol


def test_baska_satirin_dosya_adi_kod_olarak_yayimlanmaz(tmp_path, capfd):
    """Codex N1 (kanit/benchmark2.py, ek_kabul.py test_cross_row_name): row 2's code was row 3's
    GT file name; only the row's own path was checked, so EASTSITE reached the console and the
    JSON. The manifest is now refused before anything is measured and the name is not repeated."""
    a = _gt_belgesi(tmp_path).rename(tmp_path / "DELTA99.dxf")
    b = _gt_belgesi(tmp_path, eksik_kolon=(0, 0)).rename(tmp_path / "EASTSITE.dxf")
    yol = _satirlar_dosyasi(tmp_path, [
        {"kod": "EASTSITE", "gt_dosyasi": str(a), "kullanim": "holdout", "aile": "F43"},
        {"kod": "M72", "gt_dosyasi": str(b), "kullanim": "gelistirme", "aile": "F89"}])
    with pytest.raises(SystemExit) as e:
        bt.calistir(yol, tmp_path / "cikti")
    metin = str(e.value) + "".join(capfd.readouterr())
    assert "satır 2: kod GT dosyasının adını ya da bir klasör adını içeriyor" in metin
    assert "eastsite" not in metin.casefold() and "delta99" not in metin.casefold() and str(tmp_path) not in metin
    assert not (tmp_path / "cikti").exists()                      # refused before measuring


@pytest.mark.parametrize("alan", ["kod", "isaretleyen", "ofis", "aile"])
def test_baska_satirin_klasor_adi_hicbir_anonim_alanda_olamaz(tmp_path, alan):
    for klasor in ("Proje_Alfa", "KUNDE_Bravo"):
        (tmp_path / klasor).mkdir()
        (tmp_path / klasor / "plan.dxf").write_bytes(klasor.encode())
    satirlar = [{"kod": "B001", "gt_dosyasi": str(tmp_path / "Proje_Alfa" / "plan.dxf"), "kullanim": "holdout",
                 "aile": "F1"},
                {"kod": "B002", "gt_dosyasi": str(tmp_path / "KUNDE_Bravo" / "plan.dxf"), "kullanim": "holdout",
                 "aile": "F2"}]
    satirlar[0][alan] = "KUNDE7"                  # shares "kunde" with row 3's folder only
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(_satirlar_dosyasi(tmp_path, satirlar))
    assert f"satır 2: {alan} GT dosyasının adını ya da bir klasör adını içeriyor" in str(e.value)
    assert "kunde" not in str(e.value).casefold() and "satır 3:" not in str(e.value)


def test_baska_satirin_referans_durumu_dosya_adi_da_yasaktir(tmp_path):
    durum = tmp_path / "Zorvak_durum.json"
    durum.write_text("{}", encoding="utf-8")
    yol = _satirlar_dosyasi(tmp_path, [
        {"kod": "ZORVAK1", "gt_dosyasi": str(tmp_path / "a.dxf"), "kullanim": "holdout"},
        {"kod": "B002", "gt_dosyasi": str(tmp_path / "b.dxf"), "kullanim": "holdout", "referans_durumu": str(durum)}])
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(yol)
    assert "satır 2: kod GT dosyasının adını" in str(e.value) and "zorvak" not in str(e.value).casefold()


@pytest.mark.parametrize("klasor, kod", [
    ("ŞEN", "SEN01"),                    # 3-letter Turkish name; casefold kept "ş"
    ("Åsa", "ASA1"),                     # Swedish
    ("I\u0307nan", "INAN2"),             # "İnan" decomposed: i + combining dot
    ("Go\u0308ran", "GORAN"),            # NFD (macOS) "Göran"
    ("Øya", "OYA7"),                     # NFKD keeps "ø"
    ("Işık", "ISIK"),                    # dotless ı
])
def test_aksanli_ve_ayrik_unicode_adlar_ascii_koda_karsi_karsilastirilir(tmp_path, klasor, kod):
    """A code spelled with ASCII letters of a private name (İ, Ş, Å, Ö, Ø, ı) passed: NFKC +
    casefold keeps the accents, so "şen" was not inside "sen01"."""
    (tmp_path / klasor).mkdir()
    gt = tmp_path / klasor / "plan.dxf"
    gt.write_bytes(b"x")
    yol = _satirlar_dosyasi(tmp_path, [{"kod": "B001", "gt_dosyasi": str(gt), "kullanim": "holdout"},
                                       {"kod": kod, "gt_dosyasi": str(tmp_path / "b.dxf"), "kullanim": "holdout"}])
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(yol)
    assert "satır 3: kod GT dosyasının adını ya da bir klasör adını içeriyor" in str(e.value)
    assert kod not in str(e.value)


def test_ters_egik_cizgili_windows_yolu_her_sistemde_klasorlere_ayrilir(tmp_path):
    """A manifest written on Windows and read on macOS/Linux: "C:\\Ali\\plan.dxf" was one name, so
    the 3-letter folder "Ali" inside the code ALI7 was not seen."""
    yol = _satirlar_dosyasi(tmp_path, [{"kod": "ALI7", "gt_dosyasi": "C:\\Ali\\plan.dxf", "kullanim": "holdout"}])
    with pytest.raises(SystemExit) as e:
        bt.manifest_oku(yol)
    assert "satır 2: kod GT dosyasının adını" in str(e.value) and "ali" not in str(e.value).casefold()
    assert "c" not in bt._yol_adlari("C:\\Ali\\plan.dxf")          # the drive letter is not a name


def test_gecerli_anonim_kodlar_coklu_satirda_korunur(tmp_path):
    """No new refusal for ordinary codes: 40 rows, 40 folders of realistic project names, codes
    B001-B040, markers M1-M3, offices O1-O4, families F1-F20."""
    adlar = ["Konut_Projesi", "Ofis_Blogu", "Okul_Ek_Bina", "Hastane", "Depo", "Fabrika", "Villa", "Kooperatif",
             "Bostadshus", "Kontorshus", "Skola", "Lager", "Garage", "Vaard", "Butik", "Hotell", "Spor_Salonu",
             "Cami", "Kres", "Yurt"]
    satirlar = []
    for i in range(40):
        klasor = tmp_path / f"{adlar[i % 20]}_{2020 + i % 5}" / ("statik" if i % 2 else "kalip")
        klasor.mkdir(parents=True, exist_ok=True)
        gt = klasor / f"{'zemin' if i % 3 else 'normal'}_kat_plani_{i}.dxf"
        gt.write_bytes(f"pafta {i}".encode())
        satirlar.append({"kod": f"B{i + 1:03d}", "gt_dosyasi": str(gt), "isaretleyen": f"M{i % 3 + 1}",
                         "ofis": f"O{i % 4 + 1}", "kullanim": "holdout" if i < 20 else "gelistirme",
                         "aile": f"F{i // 2 + 1}"})
    assert len(bt.manifest_oku(_satirlar_dosyasi(tmp_path, satirlar))) == 40


def test_ad_anahtari_ascii_karsiliklari():
    assert [bt.ad_anahtari(a) for a in ("İSTANBUL", "ŞANTİYE", "Göteborg", "Ørsted", "ıspanak", "Straße")] == [
        "istanbul", "santiye", "goteborg", "orsted", "ispanak", "strasse"]
    assert bt.ad_anahtari("Go\u0308teborg") == bt.ad_anahtari("Göteborg")


# --- Codex second audit N2: the bytes measured must be the bytes checked ---

def _iki_grup(tmp_path, kod1="M71"):
    a = _gt_belgesi(tmp_path).rename(tmp_path / "hold_a.dxf")                      # 6 columns marked
    b = _gt_belgesi(tmp_path, eksik_kolon=(0, 0)).rename(tmp_path / "dev_b.dxf")   # one left unmarked
    yol = _satirlar_dosyasi(tmp_path, [
        {"kod": kod1, "gt_dosyasi": str(a), "kullanim": "holdout", "aile": "F43"},
        {"kod": "M72", "gt_dosyasi": str(b), "kullanim": "gelistirme", "aile": "F89"}])
    return a, b, yol


def _bos_gecici(monkeypatch, tmp_path):
    gecici = tmp_path / "gecici"
    gecici.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(gecici))
    return gecici


def test_onkontrolden_sonra_degisen_dosya_olculmez(tmp_path, monkeypatch, capfd):
    """Codex N2 (ek_kabul.py test_changed_input): the development file was replaced by a copy of
    the holdout file after the check; both groups counted the same bytes (6 TP each). That row
    is now OLCULMEDI KAYNAK_DEGISTI and enters no pool; the holdout row is measured as before."""
    gecici = _bos_gecici(monkeypatch, tmp_path)
    a, b, yol = _iki_grup(tmp_path)
    asil = bt._olc_satir

    def satirda(mod, s, klasor, gunluk):
        if s["kod"] == "M72":
            shutil.copyfile(a, b)
        return asil(mod, s, klasor, gunluk)

    monkeypatch.setattr(bt, "_olc_satir", satirda)
    gunluk = tmp_path / "gunluk.txt"
    ozet = bt.calistir(yol, tmp_path / "cikti", gunluk)
    assert ozet["olculmeyen"] == {"M72": {"durum": "OLCULMEDI", "kod": "KAYNAK_DEGISTI"}}
    assert "gelistirme" not in ozet["toplam"]
    d = ozet["toplam"]["holdout"]["olcumler"]["dikey"]
    assert d["pafta"] == ["M71"] and (d["TP"], d["FP"], d["FN"]) == (6, 0, 0)
    assert "M72: OLCULMEDI KAYNAK_DEGISTI" in capfd.readouterr().out
    assert "gt_dosyasi ön kontrolden sonra değişti" in gunluk.read_text(encoding="utf-8")
    assert list(gecici.iterdir()) == []


def test_olcum_sirasinda_degisip_geri_donen_dosya_olcumu_etkilemez(tmp_path, monkeypatch):
    """A file that changes while it is measured and changes back would pass a before/after digest
    comparison; the measurement reads the private copy made at the check's digest, so it counts
    the checked bytes (5 TP, 1 FP), not the swapped-in holdout copy (6 TP)."""
    gecici = _bos_gecici(monkeypatch, tmp_path)
    a, b, yol = _iki_grup(tmp_path)
    asil_icerik = b.read_bytes()
    gercek = bm.calistir

    def degistir_olc_geri_al(args):
        shutil.copyfile(a, b)                 # changed while measured...
        try:
            return gercek(args)
        finally:
            b.write_bytes(asil_icerik)        # ...and changed back

    satirlar = bt.manifest_oku(yol)
    monkeypatch.setattr(bm, "calistir", degistir_olc_geri_al)
    kayit = bt._olc_satir(bm, satirlar[1], tmp_path, None)
    assert kayit["durum"] == "TAMAM"
    d = kayit["sonuc"]["dikey"]
    assert (d["TP"], d["FP"], d["FN"]) == (5, 1, 0)
    assert b.read_bytes() == asil_icerik and list(gecici.iterdir()) == []


def test_onkontrolde_olmayan_sonra_beliren_dosya_olculmez(tmp_path, monkeypatch):
    """A file missing at the check took no part in the duplicate check; it must not be measured
    if it appears later (it may be a copy of the other group's sheet)."""
    _bos_gecici(monkeypatch, tmp_path)
    a = _gt_belgesi(tmp_path).rename(tmp_path / "hold_a.dxf")
    sonra = tmp_path / "sonra.dxf"
    yol = _satirlar_dosyasi(tmp_path, [
        {"kod": "M71", "gt_dosyasi": str(a), "kullanim": "holdout", "aile": "F43"},
        {"kod": "M72", "gt_dosyasi": str(sonra), "kullanim": "gelistirme", "aile": "F89"}])
    asil = bt._olc_satir

    def satirda(mod, s, klasor, gunluk):
        if s["kod"] == "M72":
            shutil.copyfile(a, sonra)
        return asil(mod, s, klasor, gunluk)

    monkeypatch.setattr(bt, "_olc_satir", satirda)
    ozet = bt.calistir(yol, tmp_path / "cikti")
    assert ozet["olculmeyen"] == {"M72": {"durum": "OLCULMEDI", "kod": "KAYNAK_DEGISTI"}}
    assert list(ozet["toplam"]) == ["holdout"]


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="no named pipes on this platform")
def test_onkontrolden_sonra_boruya_donusen_yol_takilmaz(tmp_path, monkeypatch):
    """The path passed the regular-file check, then became a named pipe: opening it waited for a
    writer for ever. It is opened without blocking and refused on the handle."""
    _bos_gecici(monkeypatch, tmp_path)
    a, b, yol = _iki_grup(tmp_path)
    satirlar = bt.manifest_oku(yol)
    b.unlink()
    os.mkfifo(b)
    sonuc = {}
    hata = _sinirli_sure(lambda: sonuc.setdefault("k", bt._olc_satir(bm, satirlar[1], tmp_path, None)))
    assert hata is None and (sonuc["k"]["durum"], sonuc["k"]["neden_kodu"]) == ("OLCULMEDI", "KAYNAK_DEGISTI")


def test_referans_durumu_dosyasi_da_dondurulur(tmp_path, monkeypatch):
    _bos_gecici(monkeypatch, tmp_path)
    a = _gt_belgesi(tmp_path).rename(tmp_path / "hold_a.dxf")
    durum = tmp_path / "durum.json"
    durum.write_text(json.dumps({"inceleme_bekliyor": {}}), encoding="utf-8")
    yol = _satirlar_dosyasi(tmp_path, [{"kod": "M71", "gt_dosyasi": str(a), "kullanim": "holdout",
                                        "referans_durumu": str(durum)}])
    satirlar = bt.manifest_oku(yol)
    (tmp_path / "p1").mkdir()
    assert bt._olc_satir(bm, dict(satirlar[0]), tmp_path / "p1", None)["durum"] == "TAMAM"
    durum.write_text(json.dumps({"inceleme_bekliyor": {"ffff": "sonradan"}}), encoding="utf-8")
    (tmp_path / "p2").mkdir()
    kayit = bt._olc_satir(bm, dict(satirlar[0]), tmp_path / "p2", None)
    assert (kayit["durum"], kayit["neden_kodu"]) == ("OLCULMEDI", "KAYNAK_DEGISTI")


def test_referans_durumu_normal_dosya_degilse_acilmadan_reddedilir(tmp_path):
    (tmp_path / "klasor").mkdir()
    yol = _satirlar_dosyasi(tmp_path, [{"kod": "B001", "gt_dosyasi": str(tmp_path / "a.dxf"), "kullanim": "holdout",
                                        "referans_durumu": str(tmp_path / "klasor")}])
    hata = _sinirli_sure(lambda: bt.manifest_oku(yol))
    assert isinstance(hata, SystemExit) and "satır 2: referans_durumu normal bir dosya değil" in str(hata)


def test_ozel_kopyalar_iptalde_de_silinir(tmp_path, monkeypatch):
    """Ctrl+C (KeyboardInterrupt) in the middle of a measurement: the private copy of the GT file
    is removed before the interruption goes on."""
    gecici = _bos_gecici(monkeypatch, tmp_path)
    a, b, yol = _iki_grup(tmp_path)
    satirlar = bt.manifest_oku(yol)
    gorulen = {}

    def kes(args):
        gorulen["gt"] = args.gt
        assert Path(args.gt).read_bytes() == a.read_bytes()
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        bt._olc_satir(types.SimpleNamespace(calistir=kes), satirlar[0], tmp_path, None)
    assert Path(gorulen["gt"]).parent.parent == gecici and not Path(gorulen["gt"]).exists()
    assert list(gecici.iterdir()) == []
