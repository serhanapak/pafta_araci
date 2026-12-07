"""European structural layer vocabulary (docs/terim_sozlugu.md, "Katman adı sözlüğü")."""
import pytest

from pafta.katman import _katman_baglam, _siniflandir


@pytest.mark.parametrize(("ad", "beklenen"), [
    ("PILAR_RECT", ["KOLON"]),          # CYPECAD, Spain
    ("Pilares", ["KOLON"]),
    ("PILASTRI_CA", ["KOLON"]),
    ("Stützen", ["KOLON"]),
    ("POTEAUX", ["KOLON"]),
    ("VIGAS", ["KIRIS"]),
    ("TRAVI", ["KIRIS"]),
    ("Unterzüge", ["KIRIS"]),
    ("BALKEN", ["KIRIS"]),
    ("POUTRES", ["KIRIS"]),
    ("PANTALLAS", ["PERDE"]),
    ("SETTI", ["PERDE"]),
    ("VOILES", ["PERDE"]),
    ("Achsen", ["AKS"]),
    ("ASSI", ["AKS"]),
])
def test_avrupa_katman_adlari(ad, beklenen):
    assert _siniflandir(ad) == beklenen
    assert _katman_baglam(ad, beklenen) is None


@pytest.mark.parametrize("ad", ["MUROS", "AR-MUROS", "Wände", "PILARIN", "TRAVERTINO", "WANDERWEG", "ASSEMBLY", "BALKENDETAIL_X", "SETTORE"])
def test_parca_eslesmesi_yok(ad):
    # whole tokens only: no prefix matches
    assert _siniflandir(ad) == []


@pytest.mark.parametrize(("ad", "anahtar"), [
    ("PILASTRI SEZIONE", "SEZIONE"),
    ("Stützen Schnitt", "SCHNITT"),
    ("POTEAUX_COUPE", "COUPE"),
    ("VIGAS_ARMATURA", "ARMATURA"),
])
def test_gorunus_katmanlari_otomatik_secilmez(ad, anahtar):
    baglam = _katman_baglam(ad, _siniflandir(ad))
    assert baglam is not None and anahtar in baglam[1]


@pytest.mark.parametrize(("ad", "beklenen"), [
    ("SEC_CONTORNOS", True), ("SEC_DIM_VIGA", True), ("KOLON_DETAY", True), ("A-SECTION", True),
    ("Kesitler", True), ("SCHNITT_A", True), ("COUPE AA", True),
    ("GOR 02", False), ("GOR-025", False),        # Turkish pen layers carry plan geometry
    ("COLUMN4", False), ("PILAR_RECT", False), ("0", False), ("SECIM", False),
])
def test_kesit_detay_katmani(ad, beklenen):
    from pafta.katman import kesit_detay_katmani_mi
    assert kesit_detay_katmani_mi(ad) is beklenen


def _etiketli_pafta(katman):
    import ezdxf
    doc = ezdxf.new()
    for i in range(6):                       # 30/60 cm sections drawn in metres
        x = i * 5.0
        doc.modelspace().add_lwpolyline([(x, 0), (x + 0.6, 0), (x + 0.6, 0.3), (x, 0.3)], close=True,
                                         dxfattribs={"layer": katman})
        doc.modelspace().add_text("S%d 30/60" % i, dxfattribs={"insert": (x, 0.5), "height": 0.1})
    return doc


def test_etiket_olcegi_kesit_detay_katmanini_kanit_saymaz():
    from pafta.etiket_olcek import etiket_olcek_onerisi
    assert etiket_olcek_onerisi(_etiketli_pafta("SEC_CONTORNOS")).durum == "YETERSIZ"
    oneri = etiket_olcek_onerisi(_etiketli_pafta("PILAR_RECT"))
    assert (oneri.durum, oneri.kolon_katmani) == ("ONERI", "PILAR_RECT")
    # a layer named as a column keeps counting even with a detail suffix
    assert etiket_olcek_onerisi(_etiketli_pafta("COLUMN_DET3")).durum == "ONERI"


@pytest.mark.parametrize(("baslik", "tur"), [
    ("CUADRO DE PILARES", "DIGER"),
    ("CUADRO DE CARACTERISTICAS E.H.E.", None),     # material table on plan sheets
    ("PLANTA DE FORJADO", "KALIP"),
    ("PLANTA DE CIMENTACIÓN", "KALIP"),
    ("SECCIÓN A-A", "DIGER"),
    ("Despiece de vigas", "DIGER"),
    ("Pianta carpenteria piano primo", "KALIP"),
    ("Schalplan Decke über EG", "KALIP"),
    ("Stützentabelle", "DIGER"),
    ("PLAN DE COFFRAGE R+1", "KALIP"),
    ("Tableau des poteaux", "DIGER"),
    ("1. KAT KALIP PLANI", "KALIP"),                # Turkish unchanged
    ("A-A TEMEL KESITI", "DIGER"),
    ("KALIP DIKMELERININ SOKULMESI", None),
])
def test_pafta_basligi_avrupa_dilleri(baslik, tur):
    from pafta.plan_bolge import baslik_turu
    assert baslik_turu(baslik) == tur


@pytest.mark.parametrize("ad", ["SEC_DIM_PILAR", "SEC_DIM_VIGA"])
def test_cype_kesit_katmanlari_otomatik_secilmez(ad):
    baglam = _katman_baglam(ad, _siniflandir(ad))
    assert baglam is not None and baglam[0] == "GORUNUS"


def test_cype_donati_katmani_kiris_secilmez():
    baglam = _katman_baglam("ARM_DENTRO_VIGA", _siniflandir("ARM_DENTRO_VIGA"))
    assert baglam is not None and baglam[0] == "GORUNUS"


def test_mobilya_olcu_yazisi_kolon_etiketi_sayilmaz():
    from pafta.etiket_olcek import _BOYUT, _eleman_etiketi_gibi
    for metin in ("70 x 90 masa", "50/50 KOMODIN"):
        assert not _eleman_etiketi_gibi(metin, _BOYUT.search(metin))
    for metin in ("S12 (35/70)", "P1 30x30", "KOLON 40/40", "CMK 100/230+110"):
        assert _eleman_etiketi_gibi(metin, _BOYUT.search(metin))
