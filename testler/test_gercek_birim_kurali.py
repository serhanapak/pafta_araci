"""Gerçek pafta: başlık mm, çizim cm, kullanıcı cm seçti (yerel özel veri; `pytest -m gercek`).

Kullanıcı seçimi ve geometri (≥5 bağımsız örnek) aynı birimi gösterdiğinde fiziksel ön
kontrol koşullu ön tarama olarak çalışır; başlık çelişkisi uyarı olarak kalır. Proje sahibi
(inşaat mühendisi) kararı, 2026-12-06. Çizim gürültüsüyle 30 cm altında görünen kolon
uyarı üretmemeli.
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODUL = ROOT / "dogrulama/claude_denetim_20261206/metamorfik.py"
pytestmark = [pytest.mark.gercek,
              pytest.mark.skipif(not MODUL.exists(), reason="yerel gerçek pafta verisi yok")]


def test_g01_zemin_baslik_mm_cizim_cm_on_tarama_calisir(tmp_path):
    spec = importlib.util.spec_from_file_location("metamorfik", MODUL)
    meta = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(meta)
    case = meta._vakalar()["G01_zemin"]
    if not Path(case["src"]).exists():
        pytest.skip("kaynak kopya yok")
    from pafta.kat import KatPaftasi

    _, pad = meta.varyantlar(case)
    region = meta.bolge_donustur(case["region"], meta.Matrix44(), pad)
    with KatPaftasi(case["src"], secimler=case["sec"], birim_zorla="cm", analiz_bolgesi=region) as kp:
        r = kp.temizle(tmp_path / "out.dxf")
    kodlar = [b.kod for b in r.bulgular]
    assert r.fiziksel_on_kontrol_durumu == "KOSULLU_ON_TARAMA"
    assert "BIRIM_BASLIK_SECIM_VE_GEOMETRIYLE_ASILDI" in kodlar
    assert "BIRIM_SECIM_BASLIK_CELISKISI" in kodlar  # çelişki gizlenmez
    assert "KOLON_MIN_KESIT" not in kodlar  # 29.99991 cm gürültüsü uyarı değil
