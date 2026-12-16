"""Where a wall or beam tag stands and which way it runs (docs §62).

The layer suggestions vote with the face pair beside each tag. A tag can say
its direction in three ways: TEXT/MTEXT ``rotation``, the MTEXT direction
vector, or a text on a mirrored plane (extrusion (0, 0, -1), what a mirrored
block leaves when it is exploded). All three describe the same drawing and
must give the same vote. Synthetic drawings only.
"""
import math

import ezdxf
import pytest

from pafta.geometri import metin_wcs_noktasi, metin_wcs_yonu
from pafta.kiris_etiket import kiris_katmani_onerisi
from pafta.perde_etiket import perde_katmani_onerisi


def _text(msp, metin, nokta, aci):
    return msp.add_text(metin, height=8, dxfattribs={"insert": nokta, "rotation": aci})


def _mtext(msp, metin, nokta, aci):
    return msp.add_mtext(metin, dxfattribs={"char_height": 8, "insert": nokta, "rotation": aci})


def _mtext_yon(msp, metin, nokta, aci):
    yon = (math.cos(math.radians(aci)), math.sin(math.radians(aci)), 0.0)
    return msp.add_mtext(metin, dxfattribs={"char_height": 8, "insert": nokta,
                                            "text_direction": yon})


def _mtext_yon_ve_celisen_rotation(msp, metin, nokta, aci):
    """Both are stored: the direction vector wins, as in AutoCAD."""
    yon = (math.cos(math.radians(aci)), math.sin(math.radians(aci)), 0.0)
    return msp.add_mtext(metin, dxfattribs={"char_height": 8, "insert": nokta,
                                            "text_direction": yon, "rotation": aci + 90.0})


def _aynali_text(msp, metin, nokta, aci):
    """The same place and direction in the plan, stored on the mirrored plane."""
    return msp.add_text(metin, height=8, dxfattribs={
        "insert": (-nokta[0], nokta[1]), "rotation": 180.0 - aci, "extrusion": (0, 0, -1)})


def _aynali_mtext(msp, metin, nokta, aci):
    """An MTEXT keeps its point in WCS; only its angle is measured on the plane."""
    return msp.add_mtext(metin, dxfattribs={"char_height": 8, "insert": nokta,
                                            "rotation": 180.0 - aci, "extrusion": (0, 0, -1)})


YAZIMLAR = [_text, _mtext, _mtext_yon, _mtext_yon_ve_celisen_rotation, _aynali_text,
            _aynali_mtext]


@pytest.mark.parametrize("aci", [0.0, 21.0, 90.0, 135.0, -160.0, 300.0])
@pytest.mark.parametrize("yaz", YAZIMLAR)
def test_metin_yonu_ve_noktasi_her_yazimda_plandaki_gibi_okunur(yaz, aci):
    doc = ezdxf.new("R2010")
    metin = yaz(doc.modelspace(), "PB1 (30/300)", (125.0, -40.0), aci)
    yon = metin_wcs_yonu(metin)
    nokta = metin_wcs_noktasi(metin)
    assert yon == pytest.approx((math.cos(math.radians(aci)), math.sin(math.radians(aci))), abs=1e-12)
    assert (nokta.x, nokta.y) == pytest.approx((125.0, -40.0), abs=1e-9)


@pytest.mark.parametrize("aci", [0.0, 21.0, 77.7, 135.0, 250.0])
def test_olagan_metinde_yon_eski_okumayla_bit_bit_ayni(aci):
    doc = ezdxf.new("R2010")
    for yaz in (_text, _mtext):
        metin = yaz(doc.modelspace(), "K1 (25/50)", (3.0, 4.0), aci)
        assert metin_wcs_yonu(metin) == (math.cos(math.radians(aci)), math.sin(math.radians(aci)))


class _SifirYonluMtext:
    """ezdxf replaces a null direction vector on creation; a reader may not."""

    class dxf:  # noqa: N801 - mirrors the entity attribute namespace
        @staticmethod
        def get(ad, varsayilan=None):
            return {"text_direction": (0.0, 0.0, 0.0), "rotation": 30.0}.get(ad, varsayilan)

    @staticmethod
    def dxftype():
        return "MTEXT"


def test_sifir_yon_vektoru_rotation_a_doner():
    assert metin_wcs_yonu(_SifirYonluMtext()) == (
        math.cos(math.radians(30.0)), math.sin(math.radians(30.0)))


def test_plana_dik_yon_okunmaz():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    dik = msp.add_mtext("PB1 (30/300)", dxfattribs={"insert": (0, 0), "text_direction": (0, 0, 1)})
    # A zero projection of the vector falls back to the rotation angle.
    assert metin_wcs_yonu(dik) == (1.0, 0.0)
    yatik = msp.add_text("PB1 (30/300)", height=8, dxfattribs={
        "insert": (0, 0), "rotation": 0.0, "extrusion": (1, 0, 0)})
    # OCS x of a plane facing +X is WCS y: the text runs along y in the plan.
    assert metin_wcs_yonu(yatik) == pytest.approx((0.0, 1.0), abs=1e-12)
    dikine = msp.add_text("PB1 (30/300)", height=8, dxfattribs={
        "insert": (0, 0), "rotation": 90.0, "extrusion": (1, 0, 0)})
    # ... and its OCS y is WCS z: nothing left in the plan.
    assert metin_wcs_yonu(dikine) is None


def _perdeli(yaz, aci=21.0, etiket_sapmasi=0.0, adet=6):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    nokta = lambda x, y: (c * x - s * y, s * x + c * y)
    for n in range(adet):
        for y in (0, 30):
            msp.add_line(nokta(n * 500, y), nokta(n * 500 + 300, y), dxfattribs={"layer": "Panel"})
        yaz(msp, f"PB{n + 1} (30/300)", nokta(n * 500 + 50, 40), aci + etiket_sapmasi)
    return perde_katmani_onerisi(doc, 1.0).ozet()


def _kirisli(yaz, aci=21.0, etiket_sapmasi=0.0, adet=6):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    nokta = lambda x, y: (c * x - s * y, s * x + c * y)
    for n in range(adet):
        for y in (0, 25):
            msp.add_line(nokta(0, n * 600 + y), nokta(500, n * 600 + y), dxfattribs={"layer": "PENC3"})
        yaz(msp, f"K{301 + n} (25/50)", nokta(200, n * 600 + 8), aci + etiket_sapmasi)
    return kiris_katmani_onerisi(doc, 1.0).ozet()


@pytest.mark.parametrize("aci", [0.0, 21.0, 90.0, 135.0, 200.0])
@pytest.mark.parametrize("yaz", YAZIMLAR)
def test_perde_katmani_onerisi_metnin_yazim_bicimine_bagli_degil(yaz, aci):
    beklenen = _perdeli(_text, aci)
    assert beklenen["durum"] == "ONERI" and beklenen["katman"] == "Panel" and beklenen["oy"] == 6
    assert _perdeli(yaz, aci) == beklenen


@pytest.mark.parametrize("aci", [0.0, 21.0, 90.0, 135.0, 200.0])
@pytest.mark.parametrize("yaz", YAZIMLAR)
def test_kiris_katmani_onerisi_metnin_yazim_bicimine_bagli_degil(yaz, aci):
    beklenen = _kirisli(_text, aci)
    assert beklenen["durum"] == "ONERI" and beklenen["katman"] == "PENC3" and beklenen["oy"] == 6
    assert _kirisli(yaz, aci) == beklenen


@pytest.mark.parametrize("yaz", YAZIMLAR)
def test_yuzlere_dik_yazilan_etiket_hicbir_yazimda_oy_vermez(yaz):
    assert _perdeli(yaz, etiket_sapmasi=90.0)["durum"] == "YETERSIZ"
    assert _kirisli(yaz, etiket_sapmasi=90.0)["durum"] == "YETERSIZ"


@pytest.mark.parametrize("yaz", YAZIMLAR)
def test_ters_yonde_yazilan_etiket_ayni_oyu_verir(yaz):
    """A tag written the other way round still lies along the same faces."""
    assert _perdeli(yaz, etiket_sapmasi=180.0) == _perdeli(_text)
    assert _kirisli(yaz, etiket_sapmasi=180.0) == _kirisli(_text)


def test_okunamayan_yonlu_etiket_atlanir_digerleri_oy_verir():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for n in range(6):
        for y in (0, 30):
            msp.add_line((n * 500, y), (n * 500 + 300, y), dxfattribs={"layer": "Panel"})
        _text(msp, f"PB{n + 1} (30/300)", (n * 500 + 50, 40), 0.0)
    msp.add_text("PB9 (30/300)", height=8, dxfattribs={
        "insert": (0, 0), "rotation": 90.0, "extrusion": (1, 0, 0)})
    ozet = perde_katmani_onerisi(doc, 1.0).ozet()
    assert ozet["durum"] == "ONERI" and ozet["oy"] == 6 and ozet["etiket_adedi"] == 6


@pytest.mark.parametrize("tur", ["TEXT", "MTEXT", "MTEXT_YON"])
@pytest.mark.parametrize("aci", [0.0, 21.0, 90.0, 135.0])
def test_aynali_blok_patlatilinca_oneri_ayni_kalir(tur, aci):
    """Draw the walls in a block, insert it mirrored, explode: same suggestion."""
    yaz = {"TEXT": _text, "MTEXT": _mtext, "MTEXT_YON": _mtext_yon}[tur]
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    nokta = lambda x, y: (c * x - s * y, s * x + c * y)

    def ciz(hedef):
        for n in range(6):
            for y in (0, 30):
                hedef.add_line(nokta(n * 500, y), nokta(n * 500 + 300, y),
                               dxfattribs={"layer": "Panel"})
            yaz(hedef, f"PB{n + 1} (30/300)", nokta(n * 500 + 50, 40), aci)

    duz = ezdxf.new("R2010")
    ciz(duz.modelspace())
    beklenen = perde_katmani_onerisi(duz, 1.0).ozet()
    assert beklenen["durum"] == "ONERI" and beklenen["oy"] == 6

    aynali = ezdxf.new("R2010")
    ciz(aynali.blocks.new("KAT"))
    msp = aynali.modelspace()
    yerlesim = msp.add_blockref("KAT", (1000.0, -250.0), dxfattribs={"xscale": -1.0})
    for parca in yerlesim.virtual_entities():
        msp.add_entity(parca)
    msp.delete_entity(yerlesim)
    metinler = list(msp.query("TEXT MTEXT"))
    assert len(metinler) == 6
    assert all(tuple(metin.dxf.extrusion) == (0.0, 0.0, -1.0) for metin in metinler)
    assert perde_katmani_onerisi(aynali, 1.0).ozet() == beklenen
