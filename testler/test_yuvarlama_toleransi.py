"""Rotated sections whose DWG vertices are rounded must still be recognised.

A DWG stores vertices as rounded decimals. On a 1/50 sheet drawn in paper
metres (1 unit = 5000 cm) a rotated 30/70 column's corners deviate from an
exact rectangle by 5e-5 of its size (P047) and, over all rotations of
25/25, 30/70 and L sections, up to 1.5e-4. These tests pin that rounding for
every shape helper (DIKDORTGEN_BAGIL_TOLERANSI = 2e-4); a drawn skew of
0.5 mm must stay rejected.
"""
import math

import ezdxf
import pytest

from pafta.geometri import dikdortgen_kenar_olculeri, ortogonal_poligon_ozellikleri
from pafta.perde import _dikdortgen_uzun_eksen

OLCEK = 5000.0  # cm per drawing unit (1/50 in paper metres)
P047_KOLON = [(0.604842, 0.683547), (0.61083, 0.683173), (0.609957, 0.6692), (0.603969, 0.669575)]


def _dondur_yuvarla(noktalar, aci, basamak=6, orijin=(0.6, 0.6)):
    """Rotate cm coordinates, convert to paper metres and round like a DWG."""
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    return [(round(orijin[0] + (x * c - y * s) / OLCEK, basamak),
             round(orijin[1] + (x * s + y * c) / OLCEK, basamak)) for x, y in noktalar]


def test_p047_dondurulmus_kolon_ortogonal_dikdortgen_olarak_tanimlanir():
    shape = ortogonal_poligon_ozellikleri(P047_KOLON)
    assert shape is not None and shape["sekil"] == "DIKDORTGEN"
    assert sorted(v * OLCEK for v in shape["yerel_boyutlar"]) == pytest.approx([30.0, 70.0], abs=0.01)


@pytest.mark.parametrize("aci", [3.57, 17.0, 33.0, 71.0])
def test_dondurulmus_yuvarlanmis_l_kesit_tanimlanir(aci):
    l_kesit = [(0, 0), (30, 0), (30, 120), (150, 120), (150, 150), (0, 150)]
    shape = ortogonal_poligon_ozellikleri(_dondur_yuvarla(l_kesit, aci))
    assert shape is not None and shape["sekil"] == "L"
    assert sorted(v * OLCEK for v in shape["yerel_boyutlar"]) == pytest.approx([150.0, 150.0], abs=0.02)


@pytest.mark.parametrize("aci", [3.57, 17.0])
def test_dondurulmus_dikdortgende_ara_kose_olcuyu_bozmaz(aci):
    ara_koseli = [(0, 0), (35, 0), (70, 0), (70, 30), (0, 30)]
    doc = ezdxf.new()
    kolon = doc.modelspace().add_lwpolyline(_dondur_yuvarla(ara_koseli, aci), close=True)
    olcu = dikdortgen_kenar_olculeri(kolon)
    assert olcu is not None
    assert [v * OLCEK for v in olcu] == pytest.approx([30.0, 70.0], abs=0.01)


def test_dondurulmus_yuvarlanmis_perde_eksen_alir():
    perde = _dondur_yuvarla([(0, 0), (300, 0), (300, 25), (0, 25)], 17.0)
    eksen = _dikdortgen_uzun_eksen(perde, 25 / OLCEK, 300 / OLCEK)
    assert eksen is not None
    (x0, y0), (x1, y1) = eksen
    assert math.hypot(x1 - x0, y1 - y0) * OLCEK == pytest.approx(300.0, abs=0.01)
    assert math.degrees(math.atan2(y1 - y0, x1 - x0)) % 180 == pytest.approx(17.0, abs=0.01)


def test_gercek_carpiklik_hala_reddedilir():
    # 0.5 mm skew on a 60 cm side, drawn in cm: a drafting error, not rounding.
    carpik = [(0, 0), (40.05, 0), (40, 60), (0, 60)]
    assert ortogonal_poligon_ozellikleri(carpik) is None
    l_carpik = [(0, 0), (30, 0), (30, 120), (150, 120.1), (150, 150), (0, 150)]
    assert ortogonal_poligon_ozellikleri(l_carpik) is None


@pytest.mark.parametrize("aci", [i * 3.7 for i in range(25)])
def test_her_donuste_yuvarlanmis_kucuk_kare_kolon_olculur(aci):
    """Worst measured case: a 25/25 column, six-decimal rounding."""
    doc = ezdxf.new()
    kolon = doc.modelspace().add_lwpolyline(
        _dondur_yuvarla([(0, 0), (25, 0), (25, 25), (0, 25)], aci), close=True)
    olcu = dikdortgen_kenar_olculeri(kolon)
    assert olcu is not None
    assert [v * OLCEK for v in olcu] == pytest.approx([25.0, 25.0], abs=0.01)
    shape = ortogonal_poligon_ozellikleri(_dondur_yuvarla([(0, 0), (25, 0), (25, 25), (0, 25)], aci))
    assert shape is not None and shape["sekil"] == "DIKDORTGEN"


def test_hata_isaretleri_kagit_olcekte_10_cm_arayla_ayri_cizilir():
    """Marks were deduplicated on raw coordinates rounded to 0.01: on a
    paper-metre 1/50 sheet that merged findings up to 50 cm apart."""
    from types import SimpleNamespace

    from pafta.birim import OlcekModeli
    from pafta.hata import Bulgu
    from pafta.kural import hatalari_ciz

    doc = ezdxf.new()
    ayar = SimpleNamespace(birim="cm", olcek_modeli=OlcekModeli("cm", 1 / OLCEK))
    bulgular = [Bulgu("X", "UYARI", "a", konum=(0.6, 0.6)),
                Bulgu("X", "UYARI", "b", konum=(0.6 + 10 / OLCEK, 0.6)),
                Bulgu("X", "UYARI", "c", konum=(0.6, 0.6))]
    assert hatalari_ciz(doc, doc.modelspace(), bulgular, ayar) == 2


@pytest.mark.parametrize("noktalar", [
    [(0, 0), (30, 0), (30, 70), (0, 70), (0, 0)],   # closing vertex repeated
    [(0, 0), (30, 0), (30, 35), (30, 70), (0, 70)],  # mid-edge vertex
])
def test_blok_icindeki_fazla_koseli_dikdortgen_kolon_olculur(tmp_path, noktalar):
    """The same outline is measured in modelspace; inside a block it was left
    BELIRSIZ because only exactly four stored vertices were accepted."""
    from pafta.kat import KatPaftasi

    doc = ezdxf.new()
    doc.layers.add("KOLON")
    blok = doc.blocks.new("K")
    blok.add_lwpolyline(noktalar, close=True, dxfattribs={"layer": "KOLON"})
    for i in range(3):
        doc.modelspace().add_blockref("K", (i * 500, 0), dxfattribs={"layer": "KOLON"})
    src = tmp_path / "b.dxf"
    doc.saveas(src)
    rapor = KatPaftasi(str(src), birim_zorla="cm", kapsam_onayli=True,
                       secimler={"KOLON": ["KOLON"]}).temizle(tmp_path / "o.dxf")
    assert rapor.dikey_sinif_sayilari["KOLON"] == 3
    assert {(e["kisa_kenar"], e["uzun_kenar"]) for e in rapor.dikey_elemanlar} == {(30.0, 70.0)}
