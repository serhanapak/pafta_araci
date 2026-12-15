"""The packaged sample-plan check (``SCA.exe --ornek-testi``) promises what gt.json records,
passes on the generated demo plans and fails loudly when a plan is missing or wrong."""
import importlib.util
import json
from pathlib import Path

from paketleme import ornek_duman_testi as ornek

KOK = Path(__file__).resolve().parents[1]


def _uretici():
    spec = importlib.util.spec_from_file_location("demo_uret", KOK / "ornek_pafta" / "demo" / "uret.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def test_beklenen_sayilar_gt_ile_ayni(tmp_path):
    uret = _uretici()
    for kod in ornek.PAFTALAR:
        gt = uret.pafta(kod, tmp_path)
        assert {k: gt[k] for k in ornek.BEKLENEN} == ornek.BEKLENEN, kod


def test_dort_ornek_pafta_gecer_ve_kaynak_degismez(tmp_path):
    uret = _uretici()
    demo = tmp_path / "demo"
    demo.mkdir()
    for kod in ornek.PAFTALAR:
        uret.pafta(kod, demo)
    assert ornek.kontrol(str(demo), str(tmp_path / "sonuc")) == 0
    kanit = json.loads((tmp_path / "sonuc" / "ornek.json").read_text(encoding="utf-8"))
    assert kanit["status"] == "passed"
    for kod, p in kanit["paftalar"].items():
        assert p["durum"] == "GECTI" and p["kaynak_degismedi"] and p["cikti_acildi"], kod
        assert (p["kolon"], p["perde"], p["kiris"]) == (18, 2, 31), kod


def test_eksik_ya_da_bozuk_pafta_kalir(tmp_path):
    uret = _uretici()
    demo = tmp_path / "demo"
    demo.mkdir()
    uret.pafta("TR", demo)
    uret.pafta("IT", demo)
    (demo / "demo_ES.dxf").write_text("0\nSECTION\n2\nBOZUK\n", encoding="ascii")
    assert ornek.kontrol(str(demo), str(tmp_path / "sonuc")) == 1
    kanit = json.loads((tmp_path / "sonuc" / "ornek.json").read_text(encoding="utf-8"))
    assert kanit["status"] == "failed"
    assert kanit["paftalar"]["TR"]["durum"] == "GECTI"
    assert kanit["paftalar"]["ES"]["durum"] == "HATA" and kanit["paftalar"]["ES"]["kaynak_degismedi"]
    assert kanit["paftalar"]["SV"]["durum"] == "DOSYA_YOK"

