"""Common undecided-element inventory (schema 1.2): additive, one entry per source geometry."""
from pafta.belirsiz_envanter import envanter_kur


def _kiris(hs, guven="BELIRSIZ", rakip=None):
    k = {"geometri": {"durum": "GEOMETRIK_CIFT", "kaynak_handlelar": hs},
         "kaynak_etiket": {"durum": "BULUNAMADI"}}
    if rakip:
        k["rakip_hipotez"] = {"durum": "KIRIS_VEYA_PERDE_AYIRT_EDILEMEDI", "hipotezler": rakip}
    return {"guven": guven, "kaynak_handle": hs[0], "kanitlar": k,
            "siniflandirma_belirsizlik_gerekcesi": "kanıt yok"}


def _dikey(hs, sinif):
    return {"handle": hs[0], "kaynak_handleleri": hs, "sinif": sinif, "sinif_guveni": "BELIRSIZ"}


def test_p016_tipi_cift_envanterde_iki_hipotez_ve_eksik_kanitla_gorunur():
    env, oz = envanter_kur({"kiris_adaylari": [_kiris(["A", "B"], rakip=["KIRIS", "PERDE_ADAYI"])]})
    assert len(env) == 1
    g = env[0]
    assert g["hipotezler"] == ["KIRIS", "PERDE_ADAYI"]
    assert g["eksik_kanitlar"] == ["kaynak_etiket"]
    assert "geometri" not in g["eksik_kanitlar"]
    assert g["insan_denetimi_gerekli"] is True
    assert oz["kiris_belirsizlik_orani"] == 1.0


def test_ayni_geometri_iki_listede_bir_kez_sayilir():
    env, oz = envanter_kur({"kiris_adaylari": [_kiris(["B", "A"], rakip=["KIRIS", "PERDE_ADAYI"])],
                            "dikey_elemanlar": [_dikey(["A", "B"], "BELIRSIZ")]})
    assert len(env) == 1 and env[0]["cift_kayit"] is True
    assert env[0]["listeler"] == ["kiris_adaylari", "dikey_elemanlar"]
    assert oz["belirsiz_tekil_adedi"] == 1 and oz["cift_kayit_adedi"] == 1


def test_kesin_elemanla_ayni_geometri_isaretlenir_ama_degistirilmez():
    d = _dikey(["A", "B"], "PERDE_ADAYI")
    veri = {"kiris_adaylari": [_kiris(["A", "B"])], "dikey_elemanlar": [d]}
    env, oz = envanter_kur(veri)
    assert env[0]["kesin_kayitla_cakisan"] == ["dikey_elemanlar"]
    assert d["sinif"] == "PERDE_ADAYI" and oz["kesin_kayitla_cakisan_adedi"] == 1


def test_kesin_kayitlar_envantere_girmez():
    env, oz = envanter_kur({"kiris_adaylari": [_kiris(["A", "B"], guven="GEOMETRIK")],
                            "dikey_elemanlar": [_dikey(["C"], "KOLON")]})
    assert env == [] and oz["belirsiz_tekil_adedi"] == 0
    assert oz["kiris_belirsizlik_orani"] == 0.0 and oz["dikey_belirsizlik_orani"] == 0.0


def test_bos_rapor():
    env, oz = envanter_kur({})
    assert env == [] and oz["kiris_belirsizlik_orani"] is None


def test_mevcut_alanlar_degismez():
    from pafta.rapor import AnalizRaporu
    r = AnalizRaporu()
    r.kiris_adaylari = [_kiris(["A", "B"], rakip=["KIRIS", "PERDE_ADAYI"])]
    d = r.to_dict()
    assert d["kiris_adaylari"][0]["guven"] == "BELIRSIZ"
    assert d["belirsiz_ozet"]["belirsiz_tekil_adedi"] == 1
