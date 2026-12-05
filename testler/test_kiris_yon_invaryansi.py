"""Kesit bağlamı kümesi çizim yönünden ve aday p->q sırasından bağımsız olmalı.

Risk: Gerçek K100 paftası 90° döndürüldüğünde "B-B KESİTİ" yanındaki üç kesit
çizgisi çifti, neredeyse düşey eksenlerin p->q sırası koordinat gürültüsüyle
değiştiği için kümelenemedi ve ana plan kirişi (GEOMETRIK) sayıldı.
"""
import ezdxf
import pytest

from pafta.kiris import _kesit_baglam_kumesi


def _girdi(ters_yonlu):
    doc = ezdxf.new()
    msp = doc.modelspace()
    lines, candidates = [], []
    # Destek merkezleri y=0..1000 aralığında; adaylar y>1200'de, düşey eksenli.
    for i, x in enumerate((0.0, 40.0, 80.0)):
        a = msp.add_line((x - 10, 1200), (x - 10, 1400), dxfattribs={"layer": "KIRIS"})
        b = msp.add_line((x + 10, 1200), (x + 10, 1400), dxfattribs={"layer": "KIRIS"})
        for e in (a, b):
            lines.append((e, tuple(e.dxf.start)[:2], tuple(e.dxf.end)[:2], 200.0))
        p, q = (x, 1200.0), (x, 1400.0)
        if i in ters_yonlu:
            p, q = q, p
        candidates.append({"geometri": (p, q), "guven": "GEOMETRIK",
                           "kaynak_handle": [a.dxf.handle, b.dxf.handle],
                           "analiz_handle": [a.dxf.handle, b.dxf.handle], "kanitlar": {}})
    title = msp.add_text("B-B KESITI", dxfattribs={"insert": (40, 1300)})
    index = {"lines": lines, "texts": [(title, (40.0, 1300.0), "B-B KESITI", "KESIT_VEYA_DETAY")]}
    supports = [(0.0, 0.0), (0.0, 1000.0), (80.0, 0.0), (80.0, 1000.0)]
    return candidates, index, supports


@pytest.mark.parametrize("ters_yonlu", [(), (1,), (0, 2), (0, 1, 2)])
def test_kesit_kumesi_aday_yonunden_bagimsiz(ters_yonlu):
    candidates, index, supports = _girdi(set(ters_yonlu))
    sonuc = _kesit_baglam_kumesi(candidates, index, supports, {"KIRIS"})
    assert len(sonuc) == 3


@pytest.mark.parametrize("birim,ham_genislik", [("cm", 30.0), ("mm", 300.0), ("m", 0.30)])
def test_yazili_kesit_notu_cizim_biriminden_bagimsiz_cm_okunur(birim, ham_genislik):
    """Risk: "KZ25 (30/45)" etiketi cm paftada eşleşip aynı mm paftada eşleşmiyordu."""
    from pafta.birim import OlcekModeli
    from pafta.kiris import _etiket_boyutu_geometriyle_uyusuyor
    sonuc = _etiket_boyutu_geometriyle_uyusuyor(
        {"metin": "KZ25 (30/45)"}, ham_genislik, OlcekModeli.standart(birim))
    assert sonuc["matches"] is True
    assert sonuc["dimensions"][0]["matches_at_written_precision"] is True


def test_ayna_metin_wcs_noktasi_ve_acisi():
    """Risk: ayna blok açılınca (0,0,-1) normalli yazılar etiket olarak hiç eşleşmiyordu
    ve MTEXT noktası OCS'den geçirilip simetrik tarafa taşınıyordu."""
    from ezdxf.math import Matrix44
    from pafta.geometri import metin_wcs_noktasi
    from pafta.kiris import _etiket_acisi, _etiket_konumu
    doc = ezdxf.new()
    msp = doc.modelspace()
    t = msp.add_text("KZ25 (30/45)", dxfattribs={"insert": (100, 50), "height": 10, "rotation": 30})
    mt = msp.add_mtext("KZ26", dxfattribs={"insert": (100, 50), "char_height": 10})
    ayna = Matrix44.scale(-1, 1, 1)
    for e in (t, mt):
        e.transform(ayna)
        assert tuple(e.dxf.extrusion)[2] == -1
        assert tuple(metin_wcs_noktasi(e))[:2] == pytest.approx((-100, 50))
        assert _etiket_konumu(e) == pytest.approx((-100, 50))
    assert _etiket_acisi(t) == pytest.approx((180 - 30) % 180)
    assert _etiket_acisi(mt) == pytest.approx(0)
