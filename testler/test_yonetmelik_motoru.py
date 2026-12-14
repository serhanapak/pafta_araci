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


def _gecici(**ek):
    k = ym.Kontrol("W", ("PERDE_ADAYI",), "kisa_kenar", 150.0, True, ym.Kaynak("T", "1", "1", kanit=ym.BIRINCIL,
                   belge="deneme"), geometrik_sekiller=("DIKDORTGEN",),
                   girdiye_bagli_esik=("net_kat_yuksekligi_mm", 20.0), **ek)
    return ym.UlkeProfili("T", "deneme", "XX", (k,))


@pytest.mark.parametrize("kisa,h,beklenen", [
    (14.0, None, "UYGUN_DEGIL"),      # below the fixed part: fails without the storey height
    (15.0, None, "YETERSIZ_VERI"),    # meets the fixed part only: never UYGUN without h_s
    (15.0, 3000.0, "UYGUN"),          # max(150, 150) = 150
    (15.0, 3200.0, "UYGUN_DEGIL"),    # max(150, 160) = 160
    (20.0, 3200.0, "UYGUN"),
])
def test_girdiye_bagli_esik_gerekli_kosul(kisa, h, beklenen):
    girdi = {} if h is None else {"net_kat_yuksekligi_mm": h}
    out = ym.degerlendir(_gecici(), {"dikey_elemanlar": [_eleman("PERDE_ADAYI", kisa=kisa, uzun=300.0,
                                                                  tur="POLYLINE") | {"geometrik_sekil": "DIKDORTGEN"}]},
                         girdi)
    s = out["sonuclar"][0]
    assert s["durum"] == beklenen, s
    if beklenen == "YETERSIZ_VERI":
        assert s["eksik_girdiler"] == ["net_kat_yuksekligi_mm"]


def test_sekil_disi_eleman_uygulanamaz():
    out = ym.degerlendir(_gecici(), {"dikey_elemanlar": [_eleman("PERDE_ADAYI", kisa=10.0) | {"geometrik_sekil": "L"}]})
    assert out["sonuclar"][0]["durum"] == "UYGULANAMAZ"


def test_isvec_profili_deprem_hukmu_uygulanmaz_ve_etkin_kontrol_yok():
    p = profil_al("SE-BFS2024-6")
    assert p.deprem_hukumleri_uygulanir is False and not any(k.etkin for k in p.kontroller)
    assert p.desteklenmeyen and all("1998" not in (d.kaynak.standart if d.kaynak else "") for d in p.desteklenmeyen)
    eu = profil_al("EU-EN1998-1-2004")
    sismik = ym.UlkeProfili("SE-deneme", "x", "SE", eu.kontroller, deprem_hukumleri_uygulanir=False)
    out = ym.degerlendir(sismik, {"dikey_elemanlar": [_eleman(kisa=20.0)]},
                         {"suneklik_sinifi": "DCH", "birincil_deprem_elemani": True, "deprem_hukmu_uygulanir": True})
    assert {s["kontrol"]: s["durum"] for s in out["sonuclar"]}["EN1998_DCH_KOLON_MIN_BOYUT"] == "UYGULANAMAZ"


def test_dogrulanmamis_perde_govde_kontrolu_etkin_degil():
    k = {x.kod: x for x in profil_al("EU-EN1998-1-2004").kontroller}["EN1998_SUNEK_PERDE_GOVDE_MIN"]
    assert not k.etkin


# --- Astra B07: TBDY 2018 7.7.1 carries the 7.3.1.1 dimensions to limited-ductility columns
def _kolon(kisa, uzun, tur="LWPOLYLINE"):
    e = _eleman(kisa=kisa, uzun=uzun, tur=tur)
    e["geometrik_sekil"] = "DAIRE" if tur == "CIRCLE" else "DIKDORTGEN"
    return e


@pytest.mark.parametrize("suneklik", ["YUKSEK", "SINIRLI"])
@pytest.mark.parametrize("tur,kod,sinir_cm", [("LWPOLYLINE", "TBDY_KOLON_MIN_DIKDORTGEN", 30.0),
                                             ("CIRCLE", "TBDY_KOLON_MIN_DAIRESEL", 35.0)])
def test_tbdy_sinirli_suneklik_7_7_1_ayni_boyut_kosulu(suneklik, tur, kod, sinir_cm):
    for kisa, beklenen in ((sinir_cm - 0.001, "UYGUN_DEGIL"), (sinir_cm, "UYGUN"), (sinir_cm + 0.001, "UYGUN")):
        uzun = kisa if tur == "CIRCLE" else 60.0
        s, _ = _sonuc("TR-TBDY2018", _kolon(kisa, uzun, tur), suneklik_sinifi=suneklik)
        assert s[kod]["durum"] == beklenen, (suneklik, kisa)
        assert "7.7.1" in s[kod]["atif"]


def test_tbdy_bilinmeyen_suneklik_uygulanamaz_kalir():
    s, _ = _sonuc("TR-TBDY2018", _kolon(20.0, 60.0), suneklik_sinifi="KARMA")
    assert s["TBDY_KOLON_MIN_DIKDORTGEN"]["durum"] == "UYGULANAMAZ"


# --- Astra B08: an invalid dimension never passes a check; the output stays strict JSON
@pytest.mark.parametrize("kisa,uzun", [("Infinity", "Infinity"), (1e308, 1e308), (40.0, 20.0), (40.0, "Infinity"),
                                       ("NaN", 60.0), (float("nan"), 60.0), (float("-inf"), 60.0), (40.0, None),
                                       (0.0, 40.0), (-5.0, 45.0), (40.0, "abc")])
def test_gecersiz_olcu_hicbir_kontrolden_gecmez(kisa, uzun):
    import json
    for profil, girdiler in (("TR-TBDY2018", {"suneklik_sinifi": "YUKSEK"}),
                             ("TR-TBDY2018", {"suneklik_sinifi": "SINIRLI"})):
        s, out = _sonuc(profil, _kolon(kisa, uzun), **girdiler)
        assert s["TBDY_KOLON_MIN_DIKDORTGEN"]["durum"] == "YETERSIZ_VERI", (kisa, uzun)
        json.dumps(out, allow_nan=False)


def test_kare_kesitte_yuvarlama_farki_gecerli_kalir():
    s, _ = _sonuc("TR-TBDY2018", _kolon(40.0 + 1e-12, 40.0), suneklik_sinifi="YUKSEK")
    assert s["TBDY_KOLON_MIN_DIKDORTGEN"]["durum"] == "UYGUN"


@pytest.mark.parametrize("hs", [float("inf"), float("nan"), -3000.0, 0.0, "abc"])
def test_gecersiz_kat_yuksekligi_eksik_girdi_sayilir(hs):
    assert ym._sonlu_pozitif(hs) is None
