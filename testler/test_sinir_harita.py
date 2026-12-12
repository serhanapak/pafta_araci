"""The threshold map (tools/esik_haritasi.py) still finds every entry in the source."""
from tools import esik_haritasi as eh


def test_haritadaki_her_esik_kaynakta_bulunur():
    satirlar = eh.harita()
    eksik = [s for s in satirlar if "NOT FOUND" in s["deger"] or s["yer"].endswith(":None")]
    assert not eksik, eksik


def test_ayar_uzunluklari_birimle_olceklenir_oran_olceklenmez():
    satirlar = {s["ad"]: s for s in eh.ayar_satirlari()}
    for ad in ("tol_uc", "kiris_en_min", "kiris_en_max", "yuz_max", "tol_eksen", "kolon_min_dikdortgen"):
        assert satirlar[f"Ayar.{ad}"]["olceklenir"] == "evet"
    assert satirlar["Ayar.perde_min_oran"]["olceklenir"] == "birimsiz"
