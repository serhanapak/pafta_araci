"""Broad handlers of optional analysis steps must not hide errors.

Cancellation and MemoryError always propagate; any other error of an
optional step is reported as ADIM_HATASI_ATLANDI (step + exception type,
never the message text). Without an error the report is unchanged.
"""
import ezdxf
import pytest

import pafta.kiris as kiris
from pafta.hata import (AnalizIptalEdildi, KRITIK_HATALAR, yutulan_hata,
                        yutulan_hata_toplayici)
from pafta.kat import KatPaftasi


def test_yutulan_hata_kritikleri_yeniden_firlatir_digerlerini_turuyle_kaydeder():
    kayit = []
    with yutulan_hata_toplayici(kayit):
        for kritik in (AnalizIptalEdildi(), MemoryError()):
            with pytest.raises(type(kritik)):
                yutulan_hata("adim", kritik)
        yutulan_hata("adim", RuntimeError("/gizli/proje/yolu.dxf"))
        yutulan_hata("adim", RuntimeError("tekrar"))
    assert kayit == [("adim", "RuntimeError")]
    assert MemoryError in KRITIK_HATALAR and AnalizIptalEdildi in KRITIK_HATALAR
    # outside an analysis nothing is collected, nothing is raised
    yutulan_hata("adim", ValueError("x"))


@pytest.mark.parametrize("hata", [AnalizIptalEdildi, MemoryError])
def test_dusey_gorunus_toplama_iptal_ve_bellek_hatasini_yutmaz(monkeypatch, hata):
    def patla(_belge):
        raise hata()
    monkeypatch.setattr(kiris, "dusey_gorunus_bolgeleri", patla)
    msp = ezdxf.new().modelspace()
    with pytest.raises(hata):
        kiris._dusey_gorunus_bolgelerini_topla(msp, None)


def test_dusey_gorunus_toplama_hatasi_sessiz_kalmaz(monkeypatch):
    def patla(_belge):
        raise RuntimeError("beklenmeyen")
    monkeypatch.setattr(kiris, "dusey_gorunus_bolgeleri", patla)
    kayit = []
    with yutulan_hata_toplayici(kayit):
        assert kiris._dusey_gorunus_bolgelerini_topla(ezdxf.new().modelspace(), None) == []
    assert kayit == [("kiris._dusey_gorunus_bolgelerini_topla", "RuntimeError")]


def _pafta(tmp_path):
    doc = ezdxf.new()
    m = doc.modelspace()
    for x in (50, 1050):
        m.add_lwpolyline([(x-20, 30), (x+20, 30), (x+20, 70), (x-20, 70)], close=True, dxfattribs={"layer": "KOLON"})
        m.add_line((x-20, 100), (x+20, 100), dxfattribs={"layer": "KIRIS"})
        m.add_line((x, 0), (x, 200), dxfattribs={"layer": "AKS"})
    kaynak = tmp_path / "girdi.dxf"
    doc.saveas(kaynak)
    return kaynak


def _ozet(rapor):
    return (rapor.kolon_sayisi, rapor.kiris_sayisi, rapor.perde_sayisi,
            sorted((b.kod, b.siddet) for b in rapor.bulgular))


def test_rapor_atlanan_adimi_gorunur_uyari_olarak_bildirir(tmp_path, monkeypatch):
    kaynak = _pafta(tmp_path)
    temiz = KatPaftasi(kaynak, birim_zorla="mm", analiz_bolgesi=(0, 0, 200, 200)).temizle(tmp_path / "a.dxf")
    assert all(b.kod != "ADIM_HATASI_ATLANDI" for b in temiz.bulgular)
    assert temiz.kiris_sayisi >= 1

    def patla(_belge):
        raise RuntimeError("/Users/kisi/ozel proje.dxf")
    monkeypatch.setattr(kiris, "dusey_gorunus_bolgeleri", patla)
    rapor = KatPaftasi(kaynak, birim_zorla="mm", analiz_bolgesi=(0, 0, 200, 200)).temizle(tmp_path / "b.dxf")
    uyarilar = [b for b in rapor.bulgular if b.kod == "ADIM_HATASI_ATLANDI"]
    assert len(uyarilar) == 1 and uyarilar[0].siddet == "UYARI"
    assert {"adim": "kiris._dusey_gorunus_bolgelerini_topla", "hata_turu": "RuntimeError"} in uyarilar[0].detay["adimlar"]
    assert "ozel proje" not in str(uyarilar[0].to_dict())
    # everything else is what the clean run reported
    diger = (rapor.kolon_sayisi, rapor.kiris_sayisi, rapor.perde_sayisi,
             sorted((b.kod, b.siddet) for b in rapor.bulgular if b.kod != "ADIM_HATASI_ATLANDI"))
    assert diger == _ozet(temiz)


def test_analiz_bellek_hatasini_raporsuz_yutmaz(tmp_path, monkeypatch):
    kaynak = _pafta(tmp_path)

    def patla(_belge):
        raise MemoryError()
    monkeypatch.setattr(kiris, "dusey_gorunus_bolgeleri", patla)
    with pytest.raises(MemoryError):
        KatPaftasi(kaynak, birim_zorla="mm", analiz_bolgesi=(0, 0, 200, 200)).temizle(tmp_path / "c.dxf")


def test_kalici_sonuc_hatali_uretimi_saklamaz_ve_her_analizde_bildirir():
    """A read-only document keeps whole-sheet results between analyses
    (pafta.onbellek.belge_kalici_sonuc). A result built while an optional
    step failed must not be kept: the next analysis would reuse it without
    the error and its report would look normal."""
    from pafta.onbellek import belge_kalici_sonuc, salt_okunur_isaretle

    doc = ezdxf.new()
    salt_okunur_isaretle(doc)
    cagri = []

    def uret(_belge):
        cagri.append(1)
        yutulan_hata("deneme.adim", RuntimeError("ozel"))
        return [1]

    for _ in range(2):
        kayit = []
        with yutulan_hata_toplayici(kayit):
            assert belge_kalici_sonuc(doc, "deneme.hatali", uret) == [1]
        assert kayit == [("deneme.adim", "RuntimeError")]
    assert len(cagri) == 2


def test_kalici_sonuc_hatasiz_uretimi_saklar_ve_kopyasini_verir():
    from pafta.onbellek import belge_kalici_sonuc, salt_okunur_isaretle

    doc = ezdxf.new()
    salt_okunur_isaretle(doc)
    cagri = []

    def uret(_belge):
        cagri.append(1)
        return [[1, 2]]

    kayit = []
    with yutulan_hata_toplayici(kayit):
        a = belge_kalici_sonuc(doc, "deneme.temiz", uret)
        b = belge_kalici_sonuc(doc, "deneme.temiz", uret)
    assert a == b == [[1, 2]] and a is not b and len(cagri) == 1 and kayit == []


def test_dusey_gorunus_ic_adim_hatasi_salt_okunur_belgede_her_analizde_gorunur(monkeypatch):
    """The known example: the vertical-view boxes of a read-only source are
    cached; an error inside their search must reach every analysis."""
    from pafta.onbellek import salt_okunur_isaretle

    def ic_adim_hatali(_belge):
        try:
            raise ValueError("bozuk başlık")
        except Exception as hata:  # noqa: BLE001 - mirrors an inner optional step
            yutulan_hata("cizim_baglam.dusey_gorunus_bolgeleri", hata)
        return []

    monkeypatch.setattr(kiris, "dusey_gorunus_bolgeleri", ic_adim_hatali)
    doc = ezdxf.new()
    salt_okunur_isaretle(doc)
    for _ in range(2):
        kayit = []
        with yutulan_hata_toplayici(kayit):
            assert kiris._dusey_gorunus_bolgelerini_topla(doc.modelspace(), None) == []
        assert kayit == [("cizim_baglam.dusey_gorunus_bolgeleri", "ValueError")]


def test_kurucu_adim_hatasi_da_rapora_girer(tmp_path, monkeypatch):
    """Steps that run while the sheet is opened (constructor) are collected
    too: the axis-layer suggestion failing must reach the report."""
    import pafta.aks_etiket as aks_etiket

    doc = ezdxf.new()
    m = doc.modelspace()
    for x in (50, 1050):
        m.add_lwpolyline([(x-20, 30), (x+20, 30), (x+20, 70), (x-20, 70)], close=True, dxfattribs={"layer": "KOLON"})
        m.add_line((x-20, 100), (x+20, 100), dxfattribs={"layer": "KIRIS"})
    kaynak = tmp_path / "aks_yok.dxf"
    doc.saveas(kaynak)
    temiz = KatPaftasi(kaynak, birim_zorla="mm", analiz_bolgesi=(0, 0, 200, 200)).temizle(tmp_path / "a.dxf")
    assert all(b.kod != "ADIM_HATASI_ATLANDI" for b in temiz.bulgular)

    def patla(*_a, **_k):
        raise RuntimeError("ozel")
    monkeypatch.setattr(aks_etiket, "aks_katmani_onerisi", patla)
    kp = KatPaftasi(kaynak, birim_zorla="mm", analiz_bolgesi=(0, 0, 200, 200))
    rapor = kp.temizle(tmp_path / "b.dxf")
    uyari = [b for b in rapor.bulgular if b.kod == "ADIM_HATASI_ATLANDI"]
    assert len(uyari) == 1
    assert uyari[0].detay["adimlar"] == [{"adim": "kat.aks_katmani_onerisi", "hata_turu": "RuntimeError"}]
    assert sorted((b.kod, b.siddet) for b in rapor.bulgular if b.kod != "ADIM_HATASI_ATLANDI") == \
        sorted((b.kod, b.siddet) for b in temiz.bulgular)
