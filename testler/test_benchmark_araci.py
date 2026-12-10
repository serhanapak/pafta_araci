"""Benchmark aracının kendisi doğru saymalı; aksi halde bütün doğruluk metrikleri yanıltır.

Bilinen cevaplı sentetik plan: 6 kolon, 4 kiriş. GT'ye kasıtlı olarak bir sahte
kolon (FN beklenir) eklenir ve bir kolon GT'den çıkarılır (FP beklenir).
"""
import sys
from pathlib import Path

import ezdxf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmark  # noqa: E402
from test_blok_temsil_invaryansi import _belge  # noqa: E402


def _gt_belgesi(tmp_path, eksik_kolon=None, sahte_kolon=None):
    doc = _belge(0)
    msp = doc.modelspace()
    msp.add_lwpolyline([(-100, -100), (1300, -100), (1300, 900), (-100, 900)], close=True,
                       dxfattribs={"layer": "GT_BOLGE"})
    for x in (0, 600, 1200):
        for y in (0, 800):
            if (x, y) != eksik_kolon:
                msp.add_point((x, y), dxfattribs={"layer": "GT_DIKEY"})
    if sahte_kolon:
        msp.add_point(sahte_kolon, dxfattribs={"layer": "GT_DIKEY"})
    for y in (0, 800):
        msp.add_line((20, y), (580, y), dxfattribs={"layer": "GT_KIRIS"})
        msp.add_line((620, y), (1180, y), dxfattribs={"layer": "GT_KIRIS"})
    path = tmp_path / "gt.dxf"
    doc.saveas(path)
    return path


def _args(path):
    return type("A", (), {"gt": str(path), "birim": "cm", "kolon": ["KOLON"], "kiris": ["KIRIS"],
                          "perde": [], "aks": []})()


def test_kusursuz_gt_ile_tam_skor(tmp_path):
    s = benchmark.calistir(_args(_gt_belgesi(tmp_path)))
    assert (s["dikey"]["TP"], s["dikey"]["FP"], s["dikey"]["FN"]) == (6, 0, 0)
    assert s["dikey"]["f1"] == pytest.approx(1.0)
    assert (s["kiris_geometrik"]["TP"], s["kiris_geometrik"]["FN"]) == (4, 0)


def test_eksik_ve_sahte_gt_fp_fn_olarak_sayilir(tmp_path):
    s = benchmark.calistir(_args(_gt_belgesi(tmp_path, eksik_kolon=(600, 0), sahte_kolon=(300, 400))))
    d = s["dikey"]
    assert (d["gt"], d["tespit"], d["TP"], d["FP"], d["FN"]) == (6, 6, 5, 1, 1)
    assert d["precision"] == pytest.approx(5 / 6) and d["recall"] == pytest.approx(5 / 6)


def test_gt_katmanlari_analize_kanit_olarak_girmez(tmp_path):
    path = _gt_belgesi(tmp_path)
    doc = ezdxf.readfile(path)
    # GT katmanına kolon gibi görünen kapalı dikdörtgen: analizde görülmemeli.
    doc.modelspace().add_lwpolyline([(300, 380), (340, 380), (340, 440), (300, 440)], close=True,
                                    dxfattribs={"layer": "GT_DIKEY"})
    doc.saveas(path)
    s = benchmark.calistir(_args(path))
    assert s["dikey"]["tespit"] == 6


def test_kiris_gt_yoksa_kesinlik_sifir_raporlanmaz(tmp_path):
    path = _gt_belgesi(tmp_path)
    doc = ezdxf.readfile(path)
    for e in [e for e in doc.modelspace() if e.dxf.layer == "GT_KIRIS"]:
        doc.modelspace().delete_entity(e)
    doc.saveas(path)
    s = benchmark.calistir(_args(path))
    assert "precision" not in s["kiris_geometrik"] and s["kiris_geometrik"]["olculmedi"]
    assert s["dikey"]["eslesen_sca_sinif_dagilimi"] == {"KOLON": 6}


def test_referans_tutarlilik_uyarilari():
    """Marks placed twice are reported; separate elements are not (docs §79)."""
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("bench_tutarlilik", Path(__file__).resolve().parents[1] / "tools" / "benchmark.py")
    bench = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bench)
    dikey = [{"xy": (0.0, 0.0), "tur": "KOLON", "handle": "A"}, {"xy": (0.0, 0.5), "tur": "KOLON", "handle": "B"},
             {"xy": (400.0, 0.0), "tur": "KOLON", "handle": "C"}]
    kiris = [{"p": (0.0, 0.0), "q": (0.0, 470.0), "handle": "K1"}, {"p": (11.0, 9.0), "q": (11.0, 464.0), "handle": "K2"},
             {"p": (300.0, 0.0), "q": (300.0, 470.0), "handle": "K3"}, {"p": (0.0, 480.0), "q": (0.0, 900.0), "handle": "K4"},
             {"p": (0.0, 0.0), "q": (470.0, 0.0), "handle": "K5"}]
    u = bench.gt_tutarlilik_uyarilari(dikey, kiris, 1.0)
    assert [(x["tur"], x["handle"]) for x in u] == [("CIFT_DIKEY_ISARET", ["A", "B"]), ("CIFT_KIRIS_ISARETI", ["K1", "K2"])]
    assert bench.gt_tutarlilik_uyarilari(dikey[1:], kiris[1:], 1.0) == []
