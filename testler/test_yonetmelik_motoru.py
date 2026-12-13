"""Design-code check engine: five outcomes, cited sources, required inputs, nothing invented."""
import pytest

from pafta import yonetmelik_motoru as ym
from pafta.yonetmelik_profilleri import PROFILLER, profil_al


def _eleman(sinif="KOLON", kisa=25.0, uzun=60.0, birim="cm", tur="POLYLINE", handle="1A"):
    return {"kaynak_handle": handle, "sinif": sinif, "geometri_turu": tur,
            "fiziksel_olculer": None if kisa is None else {"kisa_kenar": kisa, "uzun_kenar": uzun, "birim": birim}}


def _sonuc(profil, eleman, **girdiler):
    out = ym.degerlendir(profil_al(profil), {"dikey_elemanlar": [eleman]}, girdiler)
    return {s["kontrol"]: s for s in out["sonuclar"]}, out


def test_bes_durum_ve_karar_degildir_isareti():
    assert ym.DURUMLAR == ("UYGUN", "UYGUN_DEGIL", "YETERSIZ_VERI", "UYGULANAMAZ", "DESTEKLENMIYOR")
    s, out = _sonuc("EU-EN1998-1-2004", _eleman(kisa=24.0), suneklik_sinifi="DCH", birincil_deprem_elemani=True,
                    deprem_hukmu_uygulanir=True)
    k = s["EN1998_DCH_KOLON_MIN_BOYUT"]
    assert k["durum"] == "UYGUN_DEGIL" and k["olculen"] == 240.0 and k["esik"] == 250.0
    assert k["uygunluk_karari_degildir"] is True and "5.5.1.2.2" in k["atif"]
    assert "yönetmelik uygunluk kararı vermez" in out["aciklama"]


def test_esik_dahil_ve_birim_donusumu():
    for kisa, birim, beklenen in ((250.0, "mm", "UYGUN"), (0.25, "m", "UYGUN"), (24.99, "cm", "UYGUN_DEGIL")):
        s, _ = _sonuc("EU-EN1998-1-2004", _eleman(kisa=kisa, uzun=1.0e9, birim=birim), suneklik_sinifi="DCH",
                      birincil_deprem_elemani=True, deprem_hukmu_uygulanir=True)
        assert s["EN1998_DCH_KOLON_MIN_BOYUT"]["durum"] == beklenen, (kisa, birim)


def test_eksik_girdi_yetersiz_veri():
    s, _ = _sonuc("EU-EN1998-1-2004", _eleman(kisa=24.0))
    k = s["EN1998_DCH_KOLON_MIN_BOYUT"]
    assert k["durum"] == "YETERSIZ_VERI"
    assert set(k["eksik_girdiler"]) >= {"suneklik_sinifi", "birincil_deprem_elemani", "deprem_hukmu_uygulanir"}


def test_dogrulanmamis_fiziksel_olcu_yetersiz_veri():
    s, _ = _sonuc("EU-EN1998-1-2004", _eleman(kisa=None), suneklik_sinifi="DCH", birincil_deprem_elemani=True,
                  deprem_hukmu_uygulanir=True)
    assert s["EN1998_DCH_KOLON_MIN_BOYUT"]["durum"] == "YETERSIZ_VERI"
    assert s["EN1998_DCH_KOLON_MIN_BOYUT"]["eksik_girdiler"] == ["dogrulanmis_fiziksel_olcu"]


def test_uygulanamaz_sinif_ve_girdi_kosulu():
    s, _ = _sonuc("EU-EN1998-1-2004", _eleman(sinif="PERDE_ADAYI"), suneklik_sinifi="DCH",
                  birincil_deprem_elemani=True, deprem_hukmu_uygulanir=True)
    assert s["EN1998_DCH_KOLON_MIN_BOYUT"]["durum"] == "UYGULANAMAZ"
    s, _ = _sonuc("EU-EN1998-1-2004", _eleman(kisa=20.0), suneklik_sinifi="DCM", birincil_deprem_elemani=True,
                  deprem_hukmu_uygulanir=True)
    assert s["EN1998_DCH_KOLON_MIN_BOYUT"]["durum"] == "UYGULANAMAZ"      # the clause is the DCH one


def test_dogrulanmamis_kaynak_etkinlesmez():
    k = ym.Kontrol("X", ("KOLON",), "kisa_kenar", 100.0, True,
                   ym.Kaynak("EN 9999", "2030", "1.1", kanit=ym.IKINCIL))
    p = ym.UlkeProfili("XX", "deneme", "XX", (k,))
    out = ym.degerlendir(p, {"dikey_elemanlar": [_eleman(kisa=1.0)]})
    assert out["sonuclar"][0]["durum"] == "DESTEKLENMIYOR" and out["ozet"]["DESTEKLENMIYOR"] == 1


def test_bilinmeyen_girdi_reddedilir():
    with pytest.raises(ValueError):
        ym.degerlendir(profil_al("TR-TBDY2018"), {"dikey_elemanlar": []}, {"suneklik": "DCH"})


def test_tbdy_profili_mevcut_esiklerle_ayni():
    from pafta.yonetmelik import TBDY_2018
    k = {x.kod: x for x in profil_al("TR-TBDY2018").kontroller}
    assert k["TBDY_KOLON_MIN_DIKDORTGEN"].esik == TBDY_2018.kolon_min_dikdortgen_cm * 10
    assert k["TBDY_KOLON_MIN_DAIRESEL"].esik == TBDY_2018.kolon_min_dairesel_cm * 10
    s, _ = _sonuc("TR-TBDY2018", _eleman(kisa=34.0, uzun=34.0, tur="CIRCLE"), suneklik_sinifi="YUKSEK")
    assert s["TBDY_KOLON_MIN_DAIRESEL"]["durum"] == "UYGUN_DEGIL"
    assert s["TBDY_KOLON_MIN_DIKDORTGEN"]["durum"] == "UYGULANAMAZ"     # a circle is not a rectangle


def test_her_etkin_kontrolun_birincil_kaynagi_var():
    for profil in PROFILLER.values():
        for k in profil.kontroller:
            if k.etkin:
                assert k.kaynak.kanit == ym.BIRINCIL and k.kaynak.belge and k.kaynak.madde, (profil.kod, k.kod)
