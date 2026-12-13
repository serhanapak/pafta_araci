"""The multi-sheet benchmark must pool correctly and keep holdout and development sheets apart."""
import csv
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tools import benchmark_toplu as bt  # noqa: E402
from test_benchmark_araci import _gt_belgesi  # noqa: E402


def _m(tp, fp, fn):
    return {"TP": tp, "FP": fp, "FN": fn}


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
    d = ozet["toplam"]["holdout"]["olcumler"]["dikey"]
    assert (d["TP"], d["FP"], d["FN"]) == (5, 1, 0)           # one real column left unmarked -> FP
    for dosya in (tmp_path / "cikti").iterdir():
        metin = dosya.read_text(encoding="utf-8")
        assert "gizli_musteri_adi" not in metin and "özel not" not in metin
    assert json.loads((tmp_path / "cikti" / "B001.json").read_text(encoding="utf-8"))["sonuc"]["dosya"] == "B001"
