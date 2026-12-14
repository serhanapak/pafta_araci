"""Human ground-truth format sca-gt/1 and per-type scoring (tools/gt_olc.py)."""
import json

import pytest

from tools import gt_olc
from testler.dogruluk import eslestirici as es
from testler.dogruluk import uretici as ur
from testler.dogruluk.kosu import ciz_ve_analiz


def _gt(elemanlar, **kw):
    g = {"sema": "sca-gt/1", "cizim_birimi_per_cm": 1.0, "isaretleyen": {"rol": "BAGIMSIZ_MUHENDIS"},
         "dogrulama_durumu": "INSAN_DOGRULADI", "motor_ciktisi_goruldu": False, "kaynak_turu": "INSAN",
         "elemanlar": elemanlar}
    g.update(kw)
    return g


KOLON = {"id": "K1", "tur": "KOLON", "merkez": [0, 0], "kisa_cm": 40, "uzun_cm": 40}


@pytest.mark.parametrize("bozuk", [
    {"kaynak_turu": "MOTOR"}, {"sema": "x"}, {"dogrulama_durumu": "EVET"},
    {"motor_ciktisi_goruldu": None}, {"isaretleyen": {}}, {"cizim_birimi_per_cm": 0},
])
def test_gecersiz_ya_da_motor_kaynakli_gt_reddedilir(bozuk):
    with pytest.raises(gt_olc.GtReddi):
        gt_olc.olc({}, _gt([KOLON], **bozuk))


def test_cift_kimlik_ve_eksik_alan_reddedilir():
    with pytest.raises(gt_olc.GtReddi):
        gt_olc.olc({}, _gt([KOLON, dict(KOLON)]))
    with pytest.raises(gt_olc.GtReddi):
        gt_olc.olc({}, _gt([{"id": "B", "tur": "KIRIS"}]))


def test_dogrulanmamis_referans_dogruluk_olarak_sunulmaz():
    s = gt_olc.olc({}, _gt([KOLON], dogrulama_durumu="INSAN_ISARETLEDI_DOGRULANMADI"))
    assert s["referans_durumu"] == "DOGRULANMAMIS_REFERANS" and s["dogruluk_olarak_sunulabilir"] is False


def test_belirsiz_aday_dogru_sayilmaz_ayri_raporlanir():
    rapor = {"dikey_elemanlar": [{"merkez": [0, 0], "sinif": "BELIRSIZ", "kisa_kenar": 40, "uzun_kenar": 40,
                                  "kaynak_handleleri": ["1"]}]}
    s = gt_olc.olc(rapor, _gt([KOLON]))["turler"]["KOLON"]
    assert s["kesin"]["TP"] == 0 and s["kesin"]["FN"] == 1


def test_sentetik_planda_dogrudan_eslestirici_ile_ayni(tmp_path):
    plan = ur.plan_kur(3, duzenli=False)
    doc, truth = ur.cizim_yaz(plan, {})
    rapor = ciz_ve_analiz(doc, "p", tmp_path)
    gt = _gt([], cizim_birimi_per_cm=truth["cizim_birimi_per_cm"])
    for e in truth["elemanlar"]:
        if e["tur"] in ("KOLON", "PERDE"):
            gt["elemanlar"].append({"id": e["id"], "tur": e["tur"], "merkez": list(e["merkez"]),
                                    "kisa_cm": e["kisa_cm"], "uzun_cm": e["uzun_cm"]})
        else:
            gt["elemanlar"].append({"id": e["id"], "tur": e["tur"], "eksen": e["eksen"],
                                    "genislik_cm": e.get("genislik_cm")})
    d = json.loads(json.dumps(rapor.to_dict(), default=str))
    s = gt_olc.olc(d, gt)["turler"]
    dogrudan = es.degerlendir(rapor, truth)["sayac"]
    for t in es.TURLER:
        assert s[t]["tum_adaylar"]["TP"] == dogrudan[t]["TP"], t
        assert s[t]["tum_adaylar"]["FN"] == dogrudan[t]["FN"], t
        assert s[t]["gt_adedi"] > 0


def test_sentetik_referans_dogruluk_olarak_sunulmaz():
    g = _gt([KOLON], kaynak_turu="SENTETIK_URETICI", dogrulama_durumu="SENTETIK")
    s = gt_olc.olc({}, g)
    assert s["dogruluk_olarak_sunulabilir"] is False
    assert s["referans_durumu"].startswith("SENTETIK")
    with pytest.raises(gt_olc.GtReddi):
        gt_olc.olc({}, _gt([KOLON], kaynak_turu="SENTETIK_URETICI"))


def test_benchmark_gt_dosyasi_yeniden_uretilebilir(tmp_path):
    from tools import sentetik_benchmark as sbm
    sbm.main(["--output", str(tmp_path / "a"), "--adet", "1"])
    sbm.main(["--output", str(tmp_path / "b"), "--adet", "1"])
    ma = json.loads((tmp_path / "a" / "manifest.json").read_text())
    mb = json.loads((tmp_path / "b" / "manifest.json").read_text())
    assert [d["gt_sha256"] for d in ma["dosyalar"]] == [d["gt_sha256"] for d in mb["dosyalar"]]
    for d in ma["dosyalar"]:
        gt_olc.gt_dogrula(json.loads((tmp_path / "a" / f"{d['ad']}.gt.json").read_text()))
