"""§13 scope safety: only structural formwork plans are analysed as such.

The refusal needs two independent observations: the sheet's own titles name
no formwork plan and do name another drawing kind, and no plan region can be
built from column clusters. One word, a layer name or a single element is
never enough; a sheet without titles is not refused.
"""
import ezdxf
import pytest

from pafta.birim import BirimBelirsizHatasi
from pafta.kat import KAPSAM_UYARISI_METNI, KatPaftasi

METIN = ("Structural CAD Analyzer yalnızca statik kalıp planlarının geometrik kontrolü için "
         "geliştirilmiştir. Lütfen mimari projeleri, donatı açılımlarını veya uygulama detaylarını yüklemeyiniz.")


def _pafta(tmp_path, baslik, kolon_sayisi, notlar=6):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for i in range(kolon_sayisi):
        x = (i % 4) * 500.0
        y = (i // 4) * 500.0
        msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 60), (x, y + 60)], close=True,
                           dxfattribs={"layer": "KOLON"})
    for j in range(notlar):
        msp.add_text(f"not {j}", height=10, dxfattribs={"insert": (j * 100.0, -300.0)})
    if baslik:
        msp.add_text(baslik, height=40, dxfattribs={"insert": (0.0, -600.0)})
    yol = tmp_path / "p.dxf"
    doc.saveas(yol)
    return yol


def _kos(yol, **ek):
    with KatPaftasi(yol, secimler={"KOLON": ["KOLON"]}, kapsam_onayli=True, **ek) as kat:
        rapor = kat.temizle(yol.parent / "c.dxf")
    return rapor, {b.kod for b in rapor.bulgular}


def test_metin_aynen():
    assert KAPSAM_UYARISI_METNI == METIN


@pytest.mark.parametrize("baslik", ["ZEMİN KAT MİMARİ PLANI", "S1 KİRİŞİ DONATI AÇILIMI",
                                    "MERDİVEN UYGULAMA DETAYI"])
def test_kalip_plani_olmayan_pafta_statik_analiz_edilmez(tmp_path, baslik):
    rapor, kodlar = _kos(_pafta(tmp_path, baslik, 2), birim_zorla="cm")
    assert "KAPSAM_STATIK_KALIP_PLANI_DEGIL" in kodlar
    assert rapor.fiziksel_on_kontrol_durumu == "DEGERLENDIRILEMEDI"
    (bulgu,) = [b for b in rapor.bulgular if b.kod == "KAPSAM_STATIK_KALIP_PLANI_DEGIL"]
    assert bulgu.mesaj == METIN


@pytest.mark.parametrize("baslik", ["ZEMİN KAT KALIP PLANI", None])
def test_kalip_plani_ve_basliksiz_plan_reddedilmez(tmp_path, baslik):
    _rapor, kodlar = _kos(_pafta(tmp_path, baslik, 8), birim_zorla="cm")
    assert "KAPSAM_STATIK_KALIP_PLANI_DEGIL" not in kodlar


def test_tek_kelime_yetmez_kolon_kumesi_plan_kurarsa_reddedilmez(tmp_path):
    _rapor, kodlar = _kos(_pafta(tmp_path, "MİMARİ PLAN", 8), birim_zorla="cm")
    assert "KAPSAM_STATIK_KALIP_PLANI_DEGIL" not in kodlar


def test_kapsam_onayi_birim_celiskisini_kaldirmaz(tmp_path):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for i in range(5):
        x = i * 500.0
        msp.add_lwpolyline([(x, 0), (x + 30, 0), (x + 30, 60), (x, 60)], close=True, dxfattribs={"layer": "KOLON"})
    for i in range(5):                                   # the same layer, sections ten times larger, as LINEs
        x = 10000 + i * 5000.0
        for a, b in (((x, 0), (x + 300, 0)), ((x + 300, 0), (x + 300, 600)),
                     ((x + 300, 600), (x, 600)), ((x, 600), (x, 0))):
            msp.add_line(a, b, dxfattribs={"layer": "KOLON"})
    yol = tmp_path / "b.dxf"
    doc.saveas(yol)
    with pytest.raises(BirimBelirsizHatasi):
        _kos(yol)
