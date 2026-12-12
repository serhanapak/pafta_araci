"""Lifetime of the engine's working caches (docs section 83.1). Synthetic; no detection rule involved."""
import gc
import threading
import weakref

import ezdxf
import pytest

import pafta.kat as kat_mod
import pafta.kiris as kiris_mod
import pafta.profil as profil_mod
from pafta.hata import AnalizIptalEdildi
from pafta.onbellek import analiz_baglami, etkin_mi, yuva


def _kaynak(tmp_path, ad="a.dxf"):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for i in range(3):
        for j in range(2):
            x, y = i * 500, j * 500
            msp.add_lwpolyline([(x, y), (x + 40, y), (x + 40, y + 40), (x, y + 40)], close=True,
                               dxfattribs={"layer": "KOLON"})
    for j in range(2):
        for i in range(2):
            for dy in (5, 35):
                msp.add_line((i * 500 + 40, j * 500 + dy), ((i + 1) * 500, j * 500 + dy), dxfattribs={"layer": "KIRIS"})
    yol = tmp_path / ad
    doc.saveas(yol)
    return yol


def _modul_onbellekleri_bos():
    return (not kat_mod._KIRIS_KUTU_ONBELLEGI and not kiris_mod._TASIYICI_KONTUR_ONBELLEK
            and not kiris_mod._KAPAK_DIZI_ONBELLEGI and not profil_mod._BOLGE_ONERI_ONBELLEGI
            and profil_mod._KIRIS_KUTU_ONBELLEGI == [None, None])


@pytest.fixture(autouse=True)
def _temiz_modul_onbellekleri():
    kat_mod._KIRIS_KUTU_ONBELLEGI.clear()
    kiris_mod._TASIYICI_KONTUR_ONBELLEK.clear()
    kiris_mod._KAPAK_DIZI_ONBELLEGI.clear()
    profil_mod._BOLGE_ONERI_ONBELLEGI.clear()
    profil_mod._KIRIS_KUTU_ONBELLEGI[:] = [None, None]
    yield


def test_kapatilan_analizin_verisi_bellekte_kalmaz(tmp_path):
    kp = kat_mod.KatPaftasi(_kaynak(tmp_path), birim_zorla="cm")
    rapor = kp.temizle(tmp_path / "cikti.dxf")
    assert rapor.kolon_sayisi == 6 and rapor.kiris_sayisi == 4
    assert kp._onbellek                       # the analysis did use its own store ...
    assert _modul_onbellekleri_bos()          # ... and nothing was left at module level
    iz = weakref.ref(kp.doc)
    kp.close()
    assert not kp._onbellek
    del kp, rapor
    gc.collect()
    assert iz() is None


def test_gecisler_arasinda_ayni_depo_kullanilir_ve_sonuc_degismez(tmp_path):
    """Clean then axes on one object share the store; a second object gives the same report."""
    kaynak = _kaynak(tmp_path)
    with kat_mod.KatPaftasi(kaynak, birim_zorla="cm") as kp:
        r1 = kp.temizle(tmp_path / "c1.dxf")
        depo = kp._onbellek
        kp.aks_uret(tmp_path / "a1.dxf")
        assert kp._onbellek is depo
    assert not depo
    with kat_mod.KatPaftasi(kaynak, birim_zorla="cm") as kp2:
        r2 = kp2.temizle(tmp_path / "c2.dxf")
    assert (r1.kolon_sayisi, r1.kiris_sayisi, r1.perde_sayisi) == (r2.kolon_sayisi, r2.kiris_sayisi, r2.perde_sayisi)
    assert len(r1.kiris_adaylari) == len(r2.kiris_adaylari)


def test_hata_ve_iptalde_baglam_kapanir(tmp_path):
    with pytest.raises(RuntimeError):
        with analiz_baglami():
            yuva("x", {})["k"] = 1
            raise RuntimeError("engine error")
    assert not etkin_mi()

    sayac = {"n": 0}

    def iptal():
        sayac["n"] += 1
        return sayac["n"] > 3

    kp = kat_mod.KatPaftasi(_kaynak(tmp_path), birim_zorla="cm")
    kp.iptal_kontrol = iptal
    sayac["n"] = 0
    with pytest.raises(AnalizIptalEdildi):
        kp.temizle(tmp_path / "cikti.dxf")
    assert not etkin_mi() and _modul_onbellekleri_bos()
    iz = weakref.ref(kp.doc)
    kp.close()
    del kp
    gc.collect()
    assert iz() is None


def test_ic_ice_blok_dis_depoyu_paylasir_ve_sahipsiz_depo_bosalir():
    varsayilan = {}
    assert yuva("x", varsayilan) is varsayilan            # no analysis block: the caller's default
    with analiz_baglami() as dis:
        kap = yuva("x", varsayilan)
        assert kap is not varsayilan
        kap["k"] = 1
        with analiz_baglami() as ic:
            assert ic is dis and yuva("x", varsayilan) is kap
        assert yuva("x", varsayilan) == {"k": 1}          # the inner block did not empty it
        assert yuva("liste", None, lambda: [None, None]) == [None, None]
    assert not dis and not varsayilan and not etkin_mi()
    sahipli = {}
    with analiz_baglami(sahipli):
        yuva("x", varsayilan)["k"] = 2
    assert sahipli == {"x": {"k": 2}}                     # the owner decides when to empty it


def test_eszamanli_analizler_birbirinin_onbellegini_gormez(tmp_path):
    kaynaklar = [_kaynak(tmp_path, f"k{i}.dxf") for i in range(2)]
    bariyer = threading.Barrier(2, timeout=30)
    sonuc, hatalar = {}, []

    def calis(i):
        try:
            with analiz_baglami() as depo:
                yuva("isaret", {})["sahip"] = i
                bariyer.wait()                                     # both stores are open at the same time
                with kat_mod.KatPaftasi(kaynaklar[i], birim_zorla="cm") as kp:
                    r = kp.temizle(tmp_path / f"c{i}.dxf")
                    ic = dict(depo)
                sonuc[i] = (r.kolon_sayisi, r.kiris_sayisi, yuva("isaret", {})["sahip"], id(depo), bool(ic))
        except Exception as exc:  # noqa: BLE001
            hatalar.append(exc)

    isler = [threading.Thread(target=calis, args=(i,)) for i in range(2)]
    for t in isler:
        t.start()
    for t in isler:
        t.join(60)
    assert not hatalar
    assert sonuc[0][:3] == (6, 4, 0) and sonuc[1][:3] == (6, 4, 1)
    assert sonuc[0][3] != sonuc[1][3]
    assert not etkin_mi() and _modul_onbellekleri_bos()
