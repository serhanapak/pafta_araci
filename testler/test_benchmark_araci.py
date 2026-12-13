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


def _args(path, referans_durumu=None):
    return type("A", (), {"gt": str(path), "birim": "cm", "kolon": ["KOLON"], "kiris": ["KIRIS"],
                          "perde": [], "aks": [], "referans_durumu": referans_durumu})()


def _katmani_sil(path, katman):
    doc = ezdxf.readfile(path)
    for e in [e for e in doc.modelspace() if e.dxf.layer == katman]:
        doc.modelspace().delete_entity(e)
    doc.saveas(path)


def _durum_dosyasi(tmp_path, durum):
    import json
    yol = tmp_path / "referans_durumu.json"
    yol.write_text(json.dumps(durum), encoding="utf-8")
    return str(yol)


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


def test_referans_durumlu_metrik_onaysiz_fazlayi_dogru_saymaz():
    """Reference states: a wrong/unsettled mark leaves the GT; an owner-confirmed extra detection
    becomes a TP of a real element; an unconfirmed extra stays FP (never counted as correct)."""
    from tools.benchmark import _durumlu, _handle_parcalari
    assert _handle_parcalari("a-b") == {"A", "B"} and _handle_parcalari(["x", "Y"]) == {"X", "Y"}
    onay = [frozenset({"A", "B"})]
    s = _durumlu("k", 3, [["A", "B"], ["C", "D"], ["E"], ["F"]], {2, 3}, onay)
    assert (s["gt"], s["tespit"], s["TP"], s["FP"], s["FN"]) == (4, 4, 3, 1, 1)
    assert s["sahip_onayli_ek_eleman"] == 1 and s["degerlendirilmemis_fazla_tespit"] == [["C", "D"]]
    # a confirmation naming only part of a detection's sources is not enough
    s = _durumlu("k", 0, [["A"]], set(), onay)
    assert s["sahip_onayli_ek_eleman"] == 0


def test_kiris_hatalari_elle_hesaplanan():
    """GT beam (0,0)-(100,0) cm; detection (10,3)-(100,3) rotated by nothing: angle 0, offset 3,
    length difference 10, end distances sqrt(10^2+3^2) and 3."""
    import math
    from tools.benchmark import _kiris_hatalari
    gt = [{"p": (0.0, 0.0), "q": (100.0, 0.0)}]
    det = [{"p": (100.0, 3.0), "q": (10.0, 3.0)}]
    h = _kiris_hatalari(gt, det, [(0, 0, 3.0)], 1.0)
    assert h["aci_derece"]["en_buyuk"] == 0.0
    assert h["eksen_kaymasi_cm"]["ortanca"] == 3.0
    assert h["boy_farki_cm"]["ortanca"] == 10.0
    assert h["uc_noktasi_uzakligi_cm"]["en_buyuk"] == round(math.hypot(10, 3), 3)


def test_dikey_referansi_yoksa_olculmedi_gercek_sifir_sayilmaz(tmp_path):
    """No GT_DIKEY / GT_PERDE marks: the six detected columns are not six false positives."""
    path = _gt_belgesi(tmp_path)
    _katmani_sil(path, "GT_DIKEY")
    s = benchmark.calistir(_args(path))
    assert s["dikey"] == {"olculmedi": benchmark.OLCULMEDI_DIKEY, "tespit": 6}
    assert (s["kiris_geometrik"]["TP"], s["kiris_geometrik"]["FN"]) == (4, 0)   # beams still measured


def test_dogrulanmis_bos_referans_gt_sifirla_olculur(tmp_path):
    """A type a person verified empty is measured with gt = 0: every detection is a false positive."""
    path = _gt_belgesi(tmp_path)
    _katmani_sil(path, "GT_DIKEY")
    _katmani_sil(path, "GT_KIRIS")
    s = benchmark.calistir(_args(path, _durum_dosyasi(tmp_path, {"dogrulanmis_bos": ["dikey", "kiris"]})))
    d = s["dikey"]
    assert (d["gt"], d["tespit"], d["TP"], d["FP"], d["FN"]) == (0, 6, 0, 6, 0)
    assert (d["precision"], d["recall"], d["f1"]) == (0.0, None, 0.0)
    assert d["tanimsiz"] == {"recall": "REFERANS_ELEMANI_YOK"} and d["dogrulanmis_bos_referans"] is True
    k = s["kiris_geometrik"]
    assert (k["gt"], k["TP"], k["FP"], k["FN"]) == (0, 0, 4, 0) and k["f1"] == 0.0
    assert s["referans_durumu"]["dogrulanmis_bos"] == ["dikey", "kiris"]
    assert s["dikey_durumlu"]["FP"] == 6


@pytest.mark.parametrize("durum", [{"dogrulanmis_bos": ["dikey"]}, {"dogrulanmis_bos": ["kiris"]},
                                   {"dogrulanmis_bos": ["kolon"]}, {"dogrulanmis_bos": "dikey"}])
def test_dogrulanmis_bos_celiskili_ya_da_gecersizse_olcum_durur(tmp_path, durum):
    """Verified empty while marks of that type exist, or an unknown type: refused, not guessed."""
    path = _gt_belgesi(tmp_path)
    with pytest.raises(SystemExit):
        benchmark.calistir(_args(path, _durum_dosyasi(tmp_path, durum)))


def test_butun_isaretler_beklemedeyse_durumlu_olculmedi(tmp_path):
    """All vertical marks unsettled: the raw figure stays, the state-applied one is not a real zero."""
    path = _gt_belgesi(tmp_path)
    handles = [e.dxf.handle for e in ezdxf.readfile(path).modelspace() if e.dxf.layer == "GT_DIKEY"]
    s = benchmark.calistir(_args(path, _durum_dosyasi(
        tmp_path, {"inceleme_bekliyor": {h: "bekliyor" for h in handles}})))
    assert (s["dikey"]["TP"], s["dikey"]["FP"]) == (6, 0)
    assert s["dikey_durumlu"] == {"olculmedi": benchmark.OLCULMEDI_DURUMLU, "tespit": 6}
    assert s["kiris_geometrik_durumlu"]["TP"] == 4
