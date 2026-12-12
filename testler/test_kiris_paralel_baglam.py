"""Independent parallel beams and the repeated-line context rule (SCA-004).

Synthetic drawings only. Since docs §61 an unlabelled pair is held back as a
repeated narrow line field only when the chain of line positions around it,
in which every gap could itself be a member, has at least eight positions and
three gaps of the pair's own width. A gap wider than any member ends the
chain, so independent beams are not a field, and equal members of one field
get the same class at its edge and inside it.

The drawings are built for this rule: agreement here is not evidence that a
real rib field or a real beam layout looks like them.
"""
import math

import ezdxf
import pytest

from pafta.birim import Ayar
from pafta.kiris import (
    _baglamsal_kaynak_indeksi,
    _tekrarlanan_dar_cizgi_alani_kaniti,
    kirisleri_isle,
)
from tools.parallel_beam_audit import (
    FAMILIES,
    MEASUREMENT_FAMILIES,
    MEMBER_LIMIT_CM,
    analyze,
    expected_uncertain,
    parameters,
)

KURAL_AILELERI = sorted(set(FAMILIES) - set(MEASUREMENT_FAMILIES))


def _siniflar(sonuc):
    return [kiris["status"] for kiris in sonuc["beams"]]


@pytest.mark.parametrize("aile", KURAL_AILELERI)
@pytest.mark.parametrize("tekrar", range(6))
def test_paralel_elemanlarin_eksenleri_ve_kaynaklari_dogru(aile, tekrar):
    """Every member is found once, with its own two faces and its own axis."""
    sonuc = analyze(510000 + 100 * KURAL_AILELERI.index(aile) + tekrar, aile)
    assert sonuc["category"] != "GEOMETRY_FAILURE"
    assert sonuc["foreign_reliable"] == 0
    assert sonuc["unpaired_ribs"] == 0
    assert all(kiris["axis_error"] <= 1e-6 for kiris in sonuc["beams"])


@pytest.mark.parametrize("aile", KURAL_AILELERI)
@pytest.mark.parametrize("tekrar", range(8))
def test_zincir_kurali_her_elemanin_sinifini_aciklar(aile, tekrar):
    """The rule, computed from the drawing parameters, predicts every class."""
    sonuc = analyze(513000 + 100 * KURAL_AILELERI.index(aile) + tekrar, aile)
    assert sonuc["rule_agrees"]


@pytest.mark.parametrize("tekrar", range(12))
def test_etiketi_eslesen_paralel_kirisler_belirsiz_yapilmaz(tekrar):
    sonuc = analyze(511000 + tekrar, "labelled")
    assert _siniflar(sonuc) == ["RELIABLE"] * 4
    assert {kiris["label_status"] for kiris in sonuc["beams"]} == {"KAYNAKTA_ESLESTI"}


@pytest.mark.parametrize("tekrar", range(12))
def test_iki_veya_uc_paralel_kiris_belirsiz_yapilmaz(tekrar):
    sonuc = analyze(512000 + tekrar, "few")
    assert set(_siniflar(sonuc)) == {"RELIABLE"}


def _mode3(genislik):
    for seed in range(514000, 514400):
        if parameters(seed, "mode3")["beams"][0]["width"] == genislik:
            return analyze(seed, "mode3")
    raise AssertionError("no seed for this width")


@pytest.mark.parametrize("genislik", [20.0, 25.0, 30.0, 35.0, 40.0, 50.0])
def test_sca004_300_cm_aralikli_dort_kiris_genislikten_bagimsiz_guvenilir(genislik):
    """SCA-004: the 40 and 50 cm inner beams used to be held back."""
    sonuc = _mode3(genislik)
    assert _siniflar(sonuc) == ["RELIABLE"] * 4
    assert {kiris["contextual_class"] for kiris in sonuc["beams"]} == {None}


@pytest.mark.parametrize("tekrar", range(12))
def test_dis_alaninda_kenardaki_ve_icteki_disler_ayni_sinifi_alir(tekrar):
    sonuc = analyze(515000 + tekrar, "rib_field")
    assert set(_siniflar(sonuc)) == {"UNCERTAIN"}
    # The stepped lengths of this family also read as a sloped field boundary.
    assert {kiris["contextual_class"] for kiris in sonuc["beams"]} == {
        "NERVUR_GRUBU_ADAYI_ANA_PLAN_KIRISI_DEGIL"}


def test_esit_boylu_alan_uctan_uca_ayni_sinifi_alir():
    """Equal lengths, pairs given to the classifier: one class, no rib claim."""
    from pafta.kiris import _baglamsal_kiris_siniflandir

    konumlar = _ciftler(12.0, 45.0, 6)
    _doc, msp, handles = _dizi(konumlar)
    adaylar = []
    for sira in range(6):
        orta = (konumlar[2 * sira] + konumlar[2 * sira + 1]) / 2.0
        adaylar.append({
            "geometri": ((0.0, orta), (400.0, orta)), "guven": "YUKSEK",
            "kaynak_handle": [handles[2 * sira], handles[2 * sira + 1]],
            "analiz_handle": [handles[2 * sira], handles[2 * sira + 1]],
        })
    belirsiz = []
    _baglamsal_kiris_siniflandir(msp, adaylar, belirsiz, ["BEAM"], 1.0, {},
                                 en_buyuk_eleman_genisligi=MEMBER_LIMIT_CM)
    assert adaylar == []
    assert len(belirsiz) == 6
    assert {aday["baglamsal_sinif"] for aday in belirsiz} == {
        "ANA_PLAN_KIRISI_OLARAK_DOGRULANMADI"}


@pytest.mark.parametrize("tekrar", range(12))
def test_dis_alaninin_yanindaki_genis_kirisler_alana_katilmaz(tekrar):
    sonuc = analyze(516000 + tekrar, "beams_beside_field")
    for kiris in sonuc["beams"]:
        assert kiris["status"] == ("UNCERTAIN" if kiris["kind"] == "rib" else "RELIABLE")


def _dizi(konumlar, boy=400.0, aci=0.0, katman="BEAM"):
    """Parallel lines at the given lateral positions; returns (doc, msp, handles)."""
    ux, uy = math.cos(aci), math.sin(aci)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    handles = []
    for konum in konumlar:
        a = (-uy * konum, ux * konum)
        b = (ux * boy - uy * konum, uy * boy + ux * konum)
        handles.append(msp.add_line(a, b, dxfattribs={"layer": katman}).dxf.handle)
    return doc, msp, handles


def _ciftler(genislik, net, adet):
    konumlar = []
    for sira in range(adet):
        konumlar += [sira * (genislik + net), sira * (genislik + net) + genislik]
    return konumlar


def _kanit(msp, handles, sira, konumlar, sinir=MEMBER_LIMIT_CM, tolerans=1.0, boy=400.0, aci=0.0):
    ux, uy = math.cos(aci), math.sin(aci)
    orta = (konumlar[2 * sira] + konumlar[2 * sira + 1]) / 2.0
    aday = {
        "geometri": ((-uy * orta, ux * orta), (ux * boy - uy * orta, uy * boy + ux * orta)),
        "analiz_handle": [handles[2 * sira], handles[2 * sira + 1]],
    }
    indeks = _baglamsal_kaynak_indeksi(msp, ["BEAM"], tolerans)
    return _tekrarlanan_dar_cizgi_alani_kaniti(aday, indeks, msp, tolerans, sinir)


@pytest.mark.parametrize("net,alan", [(30.0, True), (79.0, True), (80.0, True), (80.9, True),
                                      (81.1, False), (120.0, False), (280.0, False)])
@pytest.mark.parametrize("aci", [0.0, 0.3, math.pi / 2, 2.1])
def test_zincir_eleman_genisligi_sinirini_asan_boslukta_kesilir(net, alan, aci):
    """Five 12 cm pairs: a field up to the member limit plus the end tolerance."""
    konumlar = _ciftler(12.0, net, 5)
    _doc, msp, handles = _dizi(konumlar, aci=aci)
    sonuclar = [_kanit(msp, handles, sira, konumlar, aci=aci) is not None for sira in range(5)]
    assert sonuclar == [alan] * 5


def test_zincir_kaniti_en_buyuk_boslugu_ve_siniri_yazar():
    konumlar = _ciftler(12.0, 45.0, 5)
    _doc, msp, handles = _dizi(konumlar)
    kanit = _kanit(msp, handles, 0, konumlar)
    assert kanit["durum"] == "TEKRARLI_DAR_PARALLEL_CIZGI_ALANI"
    assert kanit["kaynak_cizgi_konum_sayisi"] == 10
    assert kanit["tekrarlanan_aralik_adedi"] == 5
    assert kanit["zincir_en_buyuk_bosluk_ham"] == pytest.approx(45.0)
    assert kanit["zincir_bosluk_siniri_ham"] == pytest.approx(MEMBER_LIMIT_CM + 1.0)
    assert kanit["prediction_is_ground_truth"] is False


def test_uc_cift_alan_sayilmaz_dorduncu_cift_hepsini_alan_yapar():
    for adet, alan in ((3, False), (4, True)):
        konumlar = _ciftler(15.0, 50.0, adet)
        _doc, msp, handles = _dizi(konumlar)
        assert [_kanit(msp, handles, sira, konumlar) is not None
                for sira in range(adet)] == [alan] * adet


def test_genis_boslukla_ayrilan_iki_uclu_grup_ayri_ayri_degerlendirilir():
    """Three pairs, a 2 m gap, five pairs: only the group of five is a field."""
    sol = _ciftler(12.0, 40.0, 3)
    sag = [konum + sol[-1] + 200.0 for konum in _ciftler(12.0, 40.0, 5)]
    konumlar = sol + sag
    _doc, msp, handles = _dizi(konumlar)
    assert [_kanit(msp, handles, sira, konumlar) is not None for sira in range(8)] == (
        [False] * 3 + [True] * 5)


def test_uzun_alanda_her_cift_ayni_sonucu_alir():
    """A field wider than the look-around distance: no member is left out."""
    konumlar = _ciftler(10.0, 70.0, 30)
    _doc, msp, handles = _dizi(konumlar)
    assert all(_kanit(msp, handles, sira, konumlar) is not None for sira in range(30))


def test_ayni_genislikte_olmayan_komsular_tekrar_sayilmaz():
    """A 30 cm pair among 12 cm pairs: the chain is there, the pitch is not."""
    konumlar = [0.0, 30.0] + [konum + 75.0 for konum in _ciftler(12.0, 45.0, 4)]
    _doc, msp, handles = _dizi(konumlar)
    assert _kanit(msp, handles, 0, konumlar) is None
    assert all(_kanit(msp, handles, sira, konumlar) is not None for sira in range(1, 5))


def test_baska_katmandaki_cizgiler_zinciri_surdurmez():
    konumlar = _ciftler(12.0, 45.0, 5)
    doc, msp, handles = _dizi(konumlar)
    for handle in handles[4:]:
        doc.entitydb[handle].dxf.layer = "OTHER"
    assert _kanit(msp, handles, 0, konumlar) is None
    assert _kanit(msp, handles, 1, konumlar) is None


@pytest.mark.parametrize("sinir", [None, float("nan"), float("inf"), 0.0, -5.0, "80"])
def test_gecersiz_sinir_olcekten_bagimsiz_pencere_kuralina_doner(sinir):
    """Without a usable member width the older 16-width window still answers."""
    konumlar = _ciftler(50.0, 250.0, 4)        # the SCA-004 drawing
    _doc, msp, handles = _dizi(konumlar)
    kanitlar = [_kanit(msp, handles, sira, konumlar, sinir=sinir) for sira in range(4)]
    if sinir == "80":
        # A numeric string is a usable number.
        assert kanitlar == [None] * 4
        return
    assert [kanit is not None for kanit in kanitlar] == [False, True, True, False]
    assert kanitlar[1]["zincir_bosluk_siniri_ham"] is None
    assert kanitlar[1]["zincir_en_buyuk_bosluk_ham"] is None


@pytest.mark.parametrize("birim,carpan", [("cm", 1.0), ("mm", 10.0), ("m", 0.01)])
def test_zincir_siniri_cizim_birimine_gore_olceklenir(birim, carpan):
    """The same drawing in mm, cm and m gets the same classes end to end."""
    for net, beklenen in ((250.0, "G"), (45.0, "B")):
        doc = ezdxf.new("R2010")
        msp = doc.modelspace()
        for sira in range(5):
            boy = (400.0 + 8.0 * sira) * carpan
            for konum in (sira * (12.0 + net), sira * (12.0 + net) + 12.0):
                msp.add_line((0.0, konum * carpan), (boy, konum * carpan),
                             dxfattribs={"layer": "BEAM"})
        sonuc = kirisleri_isle(doc, msp, ["BEAM"], [], Ayar.olustur(birim), duzelt=False)
        assert len(sonuc.guvenilir_adaylar) == (5 if beklenen == "G" else 0)
        assert len(sonuc.belirsiz_adaylar) == (0 if beklenen == "G" else 5)


def test_kuralin_parametreden_hesabi_sinirin_iki_yaninda_ayrisir():
    def dort_dis(net):
        kirisler = [{"offset": sira * (12.0 + net), "width": 12.0, "start": 0.0,
                     "length": 400.0, "labelled": False, "kind": "rib"} for sira in range(4)]
        return [expected_uncertain({"beams": kirisler}, sira, 1.0) for sira in range(4)]

    assert dort_dis(80.9) == [True] * 4
    assert dort_dis(81.1) == [False] * 4
