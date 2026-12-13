"""Section labels inside blocks: no scale suggestion, and the limit is said (Astra A08).

The label-scale reader uses model-space texts only. By the owner's decision no suggestion
is derived from labels inside blocks. What must hold is that the missing support is not
silent: the labels are counted whatever the placement of the block is (rotated, mirrored,
scaled, nested), and the unit stop says why the labels gave no scale.
"""
import ezdxf
import pytest

from pafta import etiket_olcek
from pafta.birim import BirimBelirsizHatasi
from pafta.kat import KatPaftasi


def _plan_blogu(doc, ad="PLAN", adet=8):
    blok = doc.blocks.new(ad)
    for i in range(adet):
        x = i * 400.0
        blok.add_lwpolyline([(x, 0), (x + 30, 0), (x + 30, 30), (x, 30)], close=True, dxfattribs={"layer": "KOLON"})
        blok.add_text(f"S{101 + i} 30/30", dxfattribs={"height": 8, "insert": (x, 40), "layer": "YAZI"})
    return blok


YERLESIMLER = {
    "duz": dict(),
    "donuk": dict(rotation=37.0),
    "aynali": dict(xscale=-1.0),
    "olcekli": dict(xscale=0.02, yscale=0.02),
    "donuk_aynali_olcekli": dict(rotation=211.0, xscale=-0.5, yscale=0.5),
}


@pytest.mark.parametrize("ad", sorted(YERLESIMLER))
def test_blok_icindeki_etiketler_her_yerlesimde_sayilir_ama_oneri_uretmez(ad):
    doc = ezdxf.new()
    _plan_blogu(doc)
    doc.modelspace().add_blockref("PLAN", (1000.0, -500.0), dxfattribs=YERLESIMLER[ad])
    assert etiket_olcek.blok_ici_etiket_adedi(doc) == 8
    assert etiket_olcek.etiket_olcek_onerisi(doc).durum == "YETERSIZ"


def test_ic_ice_ve_tekrarlanan_yerlesimde_her_yerlesim_sayilir():
    doc = ezdxf.new()
    _plan_blogu(doc)
    dis = doc.blocks.new("PAFTA")
    dis.add_blockref("PLAN", (0, 0), dxfattribs={"rotation": 90.0})
    dis.add_blockref("PLAN", (0, 9000.0))
    dis.add_text("S900 40/40", dxfattribs={"height": 8, "insert": (5, 5)})
    doc.modelspace().add_blockref("PAFTA", (0, 0), dxfattribs={"rotation": 15.0, "xscale": -1.0})
    doc.modelspace().add_blockref("PAFTA", (50000.0, 0))
    assert etiket_olcek.blok_ici_etiket_adedi(doc) == 2 * (2 * 8 + 1)


def test_dizi_yerlesimi_hucre_basina_sayilir():
    doc = ezdxf.new()
    _plan_blogu(doc, adet=2)
    doc.modelspace().add_blockref("PLAN", (0, 0), dxfattribs={"row_count": 3, "column_count": 4,
                                                              "row_spacing": 900.0, "column_spacing": 2000.0})
    assert etiket_olcek.blok_ici_etiket_adedi(doc) == 24


def test_kendine_yerlesen_blok_sayimi_sonsuz_donguye_sokmaz():
    doc = ezdxf.new()
    blok = _plan_blogu(doc, adet=3)
    blok.add_blockref("PLAN", (10, 10))
    doc.modelspace().add_blockref("PLAN", (0, 0))
    assert etiket_olcek.blok_ici_etiket_adedi(doc) == 3


def test_model_uzayindaki_etiketler_ve_yerlestirilmemis_bloklar_sayilmaz():
    doc = ezdxf.new()
    _plan_blogu(doc)                                   # defined, never placed
    doc.modelspace().add_text("S1 30/60", dxfattribs={"height": 8, "insert": (0, 0)})
    doc.modelspace().add_text("K101 25/50", dxfattribs={"height": 8, "insert": (0, 50)})
    assert etiket_olcek.blok_ici_etiket_adedi(doc) == 0


def test_birim_durmasi_blok_ici_etiket_sinirini_soyler(tmp_path):
    """Each column is a block that holds its own outline and label, placed eight times
    (turned and mirrored). The labels cannot give a scale; the stop says so."""
    doc = ezdxf.new("R2010")
    blok = doc.blocks.new("KOLON_S")
    blok.add_lwpolyline([(0, 0), (30, 0), (30, 30), (0, 30)], close=True, dxfattribs={"layer": "KOLON"})
    blok.add_text("S1 30/30", dxfattribs={"height": 8, "insert": (0, 40), "layer": "YAZI"})
    for i in range(8):
        doc.modelspace().add_blockref("KOLON_S", (i * 400.0, 0.0), dxfattribs={
            "rotation": 90.0 * (i % 4), "xscale": -1.0 if i % 2 else 1.0})
    kaynak = tmp_path / "blok.dxf"
    doc.saveas(kaynak)
    once = kaynak.read_bytes()
    with pytest.raises(BirimBelirsizHatasi) as bilgi:
        with KatPaftasi(str(kaynak)) as pafta:
            pafta.temizle(tmp_path / "cikti.dxf")
    assert kaynak.read_bytes() == once
    hata = bilgi.value
    assert hata.etiket_olcek_onerisi is None
    assert hata.blok_ici_etiket_adedi == 8
    assert "8" in str(hata) and "blok" in str(hata).lower()


def test_blok_ici_etiket_yoksa_durma_iletisi_degismez(tmp_path):
    doc = ezdxf.new("R2010")
    for i in range(3):
        x = i * 400.0
        doc.modelspace().add_lwpolyline([(x, 0), (x + 30, 0), (x + 30, 30), (x, 30)], close=True,
                                        dxfattribs={"layer": "KOLON"})
    kaynak = tmp_path / "duz.dxf"
    doc.saveas(kaynak)
    with pytest.raises(BirimBelirsizHatasi) as bilgi:
        with KatPaftasi(str(kaynak)) as pafta:
            pafta.temizle(tmp_path / "cikti.dxf")
    assert bilgi.value.blok_ici_etiket_adedi == 0 and "blok içine" not in str(bilgi.value)
