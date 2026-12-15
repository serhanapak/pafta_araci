"""A drawing title that states two drawing scales withholds the whole-sheet label scale (proposal A).

Real case (OPUS_BETA3_MOTOR_RAPORU.md §3): "... KOLON APLİKASYON PLANI (1/50, 1/25)" heads a
plan whose column sections are drawn twice enlarged on the 1/50 grid; the LINE rectangles of
those sections suggested 1/25 for the whole sheet and the 1/50 walls were read at half size.
The title is only ever a reason to stop, never a source of a scale.
"""
import ezdxf
import pytest

from pafta.etiket_olcek import _OLCEK_YAZISI, coklu_olcek_basliklari, etiket_olcek_onerisi
from testler.test_etiket_olcek import OLCEK, _pafta


def _baslikli(path, metin, yukseklik=0.006):
    _pafta(path)
    doc = ezdxf.readfile(path)
    doc.modelspace().add_text(metin, height=yukseklik, dxfattribs={"layer": "BASLIK", "insert": (0.0, -0.3)})
    doc.saveas(path)
    return ezdxf.readfile(path)


@pytest.mark.parametrize("metin, beklenen", [
    ("ZEMİN KAT KOLON APLİKASYON PLANI (1/50, 1/25)", ["25", "50"]),
    ("KESİT Ö:1/20 - 1/50", ["20", "50"]),
    ("PLAN 1:50 1:100", ["50", "100"]),
    ("1. KAT KALIP PLANI Ö:1/50", ["50"]),
    ("SAAT 11:50", []),
    ("1/500 VAZİYET PLANI", ["500"]),
    ("A 1/50.5 B", []),
])
def test_olcek_yazisi_desen(metin, beklenen):
    assert sorted(_OLCEK_YAZISI.findall(metin), key=int) == beklenen


def test_iki_olcek_yazan_baslik_tum_pafta_onerisini_durdurur(tmp_path):
    doc = _baslikli(tmp_path / "s.dxf", "ZEMİN KAT KOLON APLİKASYON PLANI (1/50, 1/25)")
    assert coklu_olcek_basliklari(doc.modelspace()) == [("ZEMİN KAT KOLON APLİKASYON PLANI (1/50, 1/25)", (25, 50))]
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "CELISKILI" and oneri.neden == "COKLU_OLCEK_BASLIGI"
    assert oneri.cm_per_birim is None and not oneri.eslesmeler
    assert oneri.rakip == (("TER", OLCEK, 8),)
    assert oneri.ozet()["beyan"] == [["ZEMİN KAT KOLON APLİKASYON PLANI (1/50, 1/25)", [25, 50]]]


@pytest.mark.parametrize("metin, yukseklik", [
    ("1. KAT KALIP PLANI Ö:1/50", 0.006),            # one scale: the plan's own
    ("KOLON APLİKASYON PLANI (1/50, 1/25)", 0.002),  # not taller than the labels: not a title
    ("ÖLÇEK 1/50, 1/25", 0.006),                     # names no drawing type: a title-block line
    ("KALIP PLANI 1/50, 1/500", 0.006),              # 1/500 is no page scale of the label rule
])
def test_tek_olcek_ya_da_baslik_olmayan_yazi_oneriyi_degistirmez(tmp_path, metin, yukseklik):
    doc = _baslikli(tmp_path / "s.dxf", metin, yukseklik)
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI" and oneri.cm_per_birim == OLCEK and oneri.neden is None
    assert "neden" not in oneri.ozet()


def test_bolge_bulucu_yalniz_kolon_katmanini_okur(tmp_path):
    doc = _baslikli(tmp_path / "s.dxf", "ZEMİN KAT KOLON APLİKASYON PLANI (1/50, 1/25)")
    assert etiket_olcek_onerisi(doc, coklu_olcek_basligi=False).durum == "ONERI"
    from pafta.plan_bolge import _etiket_kolon_katmani
    assert _etiket_kolon_katmani(doc) == ("TER",)


def test_yetersiz_ya_da_celiskili_karar_baslikla_degismez(tmp_path):
    _pafta(tmp_path / "s.dxf", n=4)
    doc = ezdxf.readfile(tmp_path / "s.dxf")
    doc.modelspace().add_text("KOLON APLİKASYON PLANI (1/50, 1/25)", height=0.006,
                              dxfattribs={"layer": "BASLIK", "insert": (0.0, -0.3)})
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "YETERSIZ" and oneri.neden is None


def test_durma_iletisi_baslik_nedenini_soyler_blok_ici_etiketi_suclamaz(tmp_path):
    """Measured on a real sheet (G01, v70): the label scale was withheld for a two-scale title,
    but the stop message blamed the labels inside blocks ("that is why no scale"), a wrong cause.
    The message states the titles' scales; the block-label count is kept, its causal claim is not."""
    from pafta.birim import BirimBelirsizHatasi
    from pafta.kat import KatPaftasi

    kaynak = tmp_path / "s.dxf"
    _pafta(kaynak)
    doc = ezdxf.readfile(kaynak)
    msp = doc.modelspace()
    msp.add_text("ZEMİN KAT KOLON APLİKASYON PLANI (1/50, 1/25)", height=0.006,
                 dxfattribs={"layer": "BASLIK", "insert": (0.0, -0.3)})
    blok = doc.blocks.new("DETAY")
    blok.add_text("S99 30/30", dxfattribs={"height": 0.002, "insert": (0, 0), "layer": "YAZI"})
    msp.add_blockref("DETAY", (2.0, -0.2))
    doc.saveas(kaynak)
    once = kaynak.read_bytes()
    with pytest.raises(BirimBelirsizHatasi) as bilgi:
        with KatPaftasi(str(kaynak)) as pafta:
            pafta.temizle(tmp_path / "cikti.dxf")
    assert kaynak.read_bytes() == once
    hata = bilgi.value
    ileti = str(hata)
    assert hata.etiket_olcek_onerisi is None
    assert hata.blok_ici_etiket_adedi == 1
    assert "1/25-1/50" in ileti and "birden çok çizim ölçeği" in ileti
    assert "bu yüzden etiketlerden ölçek önerilemedi" not in ileti


def test_blok_ici_etiket_gerekcesi_baslik_yokken_aynen_kalir(tmp_path):
    """Without a two-scale title nothing changes: a sheet with too few model-space labels and
    labels inside a block keeps the block-label reason (testler/test_blok_ici_etiket_siniri.py)."""
    from pafta.birim import BirimBelirsizHatasi
    from pafta.kat import KatPaftasi

    kaynak = tmp_path / "s.dxf"
    _pafta(kaynak, n=3)
    doc = ezdxf.readfile(kaynak)
    blok = doc.blocks.new("DETAY")
    blok.add_text("S99 30/30", dxfattribs={"height": 0.002, "insert": (0, 0), "layer": "YAZI"})
    doc.modelspace().add_blockref("DETAY", (2.0, -0.2))
    doc.saveas(kaynak)
    with pytest.raises(BirimBelirsizHatasi) as bilgi:
        with KatPaftasi(str(kaynak)) as pafta:
            pafta.temizle(tmp_path / "cikti.dxf")
    ileti = str(bilgi.value)
    assert "bu yüzden etiketlerden ölçek önerilemedi" in ileti
    assert "birden çok çizim ölçeği" not in ileti


def test_olcek_beyani_tekrarlanan_olcek_ciftini_bir_kez_yazar():
    from pafta.kat import _olcek_beyani_metni
    beyan = (("BODRUM KAT KOLON APLİKASYON PLANI (1/50, 1/25)", (25, 50)),
             ("ZEMİN KAT KOLON APLİKASYON PLANI (1/50, 1/25)", (25, 50)),
             ("KESİT Ö:1/20 - 1/50", (20, 50)))
    assert _olcek_beyani_metni(beyan) == "1/25-1/50, 1/20-1/50"


def _iki_plan(baslik_1, baslik_2):
    """Two cm plans far apart, each with its own title inside its own cluster."""
    import random
    from tools import region_audit as ra
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    kutu_1, nokta_1 = ra._plan(msp, random.Random(2), 0.0, 0.0, 1.0, baslik=baslik_1, kirisler_iki_yonde=True)
    kutu_2, nokta_2 = ra._plan(msp, random.Random(3), kutu_1[2] + 4000.0, 0.0, 1.0, baslik=baslik_2,
                               kirisler_iki_yonde=True)
    return doc, (kutu_1, nokta_1), (kutu_2, nokta_2)


def _kume_onerileri(doc, noktalar):
    from pafta.cizim_kume import cizim_kumelerini_bul
    from pafta.etiket_olcek import kume_olcek_onerileri
    sonuc = cizim_kumelerini_bul(doc)
    (no,) = {sonuc.kume_no(x, y) for x, y in noktalar}
    return {k.no: (k, o) for k, o in kume_olcek_onerileri(doc, sonuc)}, no


def test_kume_kendi_iki_olcekli_basligiyla_durur_oteki_kume_degismez():
    """Proposal A at cluster level (option a): the title linked to a cluster by the existing
    title-to-cluster rule stops that cluster's scale; the other cluster keeps its own."""
    iki = "ZEMIN KAT KOLON APLIKASYON PLANI (1/50, 1/25)"
    doc, (_k1, n1), (_k2, n2) = _iki_plan(iki, "1. KAT KALIP PLANI O:1/50")
    oneriler, no_1 = _kume_onerileri(doc, n1)
    _, no_2 = _kume_onerileri(doc, n2)
    assert no_1 != no_2
    kume_1, oneri_1 = oneriler[no_1]
    assert iki in [m for m, _t in kume_1.basliklar]
    assert oneri_1.durum == "CELISKILI" and oneri_1.neden == "COKLU_OLCEK_BASLIGI"
    assert oneri_1.cm_per_birim is None and oneri_1.beyan == ((iki, (25, 50)),)
    assert oneri_1.rakip and oneri_1.rakip[0][1] == 1.0 and oneri_1.eslesme_adedi == len(n1)
    _kume_2, oneri_2 = oneriler[no_2]
    assert oneri_2.durum == "ONERI" and oneri_2.cm_per_birim == 1.0 and oneri_2.neden is None


def test_tek_olcekli_kume_basliklari_kume_onerilerini_degistirmez():
    doc, (_k1, n1), (_k2, n2) = _iki_plan("ZEMIN KAT KALIP PLANI O:1/50", "1. KAT KALIP PLANI O:1/50")
    oneriler, no_1 = _kume_onerileri(doc, n1)
    _, no_2 = _kume_onerileri(doc, n2)
    for no in (no_1, no_2):
        _kume, oneri = oneriler[no]
        assert oneri.durum == "ONERI" and oneri.cm_per_birim == 1.0 and oneri.neden is None


def test_kume_disindaki_iki_olcekli_baslik_kumeyi_durdurmaz():
    """A two-scale title that the existing link does not give to a plan's cluster (placed far
    from every drawing, it is ink of its own cluster) stops the whole-sheet suggestion
    (proposal A) but neither plan cluster: option (a) adds no distance rule."""
    from pafta.cizim_kume import cizim_kumelerini_bul
    doc, (k1, n1), (_k2, n2) = _iki_plan("ZEMIN KAT KALIP PLANI O:1/50", "1. KAT KALIP PLANI O:1/50")
    iki = "BODRUM KAT KOLON APLIKASYON PLANI (1/50, 1/25)"
    doc.modelspace().add_text(iki, dxfattribs={"insert": (k1[0], k1[1] - 6000.0), "height": 24, "layer": "BASLIK"})
    assert coklu_olcek_basliklari(doc.modelspace()) == [(iki, (25, 50))]
    oneriler, no_1 = _kume_onerileri(doc, n1)
    _, no_2 = _kume_onerileri(doc, n2)
    sonuc = cizim_kumelerini_bul(doc)
    for no in (no_1, no_2):
        (kume,) = [k for k in sonuc.kumeler if k.no == no]
        assert iki not in [m for m, _t in kume.basliklar]
        assert oneriler[no][1].durum == "ONERI" and oneriler[no][1].cm_per_birim == 1.0


def test_coklu_olcek_beyani_sirayi_ve_sayfa_olceklerini_korur():
    from pafta.etiket_olcek import _coklu_olcek_beyani
    metinler = ["KESIT O:1/20 - 1/50", "KALIP PLANI 1/50", "PLAN 1/50, 1/500", "PLAN (1/50, 1/25, 1/50)"]
    assert _coklu_olcek_beyani(metinler) == [("KESIT O:1/20 - 1/50", (20, 50)), ("PLAN (1/50, 1/25, 1/50)", (25, 50))]
