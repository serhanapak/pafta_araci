"""Column-beam network of beam candidates (pafta/kiris_ag.py, 2026-12-15).

A plan beam reaches a column, directly or through other beams; section,
rebar and joint-detail lines drawn beside the plan do not. Geometry only.
"""
import pytest

from pafta.kat import KatPaftasi
from pafta.kiris_ag import desteklenen_uc_sayilari, kolon_kiris_agi
from testler.dogruluk import uretici as ur


def _kolon(x, y, a=30):
    return {"merkez": [x, y], "kisa_kenar": a, "uzun_kenar": a}


def _kiris(x0, y0, x1, y1):
    return {"geometri": [[x0, y0], [x1, y1]]}


KOLONLAR = [_kolon(0, 0), _kolon(500, 0), _kolon(0, 500), _kolon(500, 500)]


def test_network_grows_from_columns_through_beams_only():
    adaylar = [
        _kiris(0, 0, 500, 0),          # column to column
        _kiris(250, 0, 250, 300),      # ends on the first beam (T joint)
        _kiris(250, 300, 400, 300),    # ends on the second beam
        _kiris(3000, 0, 3500, 0),      # far beside the plan: a detail line
        _kiris(3000, 0, 3000, 400),    # touches only the detail line
    ]
    assert kolon_kiris_agi(adaylar, KOLONLAR, 80) == {0, 1, 2}


def test_a_lone_column_in_a_detail_seeds_nothing():
    adaylar = [_kiris(0, 0, 500, 0), _kiris(5000, 0, 5400, 0)]
    dikey = KOLONLAR + [_kolon(5000, 0)]          # a joint detail draws one column
    assert kolon_kiris_agi(adaylar, dikey, 80) == {0}


def test_no_network_without_vertical_elements():
    assert kolon_kiris_agi([_kiris(0, 0, 500, 0)], [], 80) is None
    assert kolon_kiris_agi([_kiris(0, 0, 500, 0)], KOLONLAR, 0) is None


def test_an_l_shaped_column_without_side_lengths_uses_its_contour():
    # Beam ends at the far arm of L-shaped columns, 120 units from their centres.
    def l_kolon(x, y):
        return {"merkez": [x, y], "kisa_kenar": None, "uzun_kenar": None,
                "source_contour_wcs_raw": [[x - 15, y - 15], [x + 15, y - 15], [x + 15, y + 135],
                                           [x - 15, y + 135]]}
    dikey = [l_kolon(0, 0), l_kolon(500, 0), l_kolon(0, 600)]
    assert kolon_kiris_agi([_kiris(0, 120, 500, 120)], dikey, 40) == {0}
    del dikey[0]["source_contour_wcs_raw"], dikey[1]["source_contour_wcs_raw"]
    assert kolon_kiris_agi([_kiris(0, 120, 500, 120)], dikey, 40) is None


def test_supported_ends():
    adaylar = [_kiris(0, 0, 500, 0), _kiris(250, 0, 250, 300), _kiris(0, 0, 0, 500), _kiris(250, 300, 260, 900)]
    destek = desteklenen_uc_sayilari(adaylar, KOLONLAR, 80, dayanak={0})
    assert destek == [2, 1, 2, 0]


def test_huge_coordinates_do_not_hang():
    adaylar = [_kiris(0, 0, 500, 0), _kiris(0, 0, 1e15, 1e15)]
    assert 0 in kolon_kiris_agi(adaylar, KOLONLAR, 80)


def _rapor(doc, tmp_path, ad):
    tmp_path.mkdir(parents=True, exist_ok=True)
    doc.saveas(tmp_path / f"{ad}.dxf")
    with KatPaftasi(str(tmp_path / f"{ad}.dxf"), kapsam_onayli=True, birim_zorla="cm") as p:
        return p.temizle(str(tmp_path / f"{ad}_o.dxf"))


@pytest.mark.parametrize("seed", (0, 3))
def test_beam_lines_copied_beside_the_plan_without_columns_are_held_back(seed, tmp_path):
    taban = _rapor(ur.cizim_yaz(ur.plan_kur(seed))[0], tmp_path, "t")
    doc, _ = ur.cizim_yaz(ur.plan_kur(seed))
    msp = doc.modelspace()
    for e in [e for e in msp if e.dxf.layer == "KIRIS" and e.dxftype() in ("LINE", "LWPOLYLINE")]:
        k = e.copy()
        k.translate(100000, 0, 0)       # the beams again in a "detail" with no column
        msp.add_entity(k)
    r = _rapor(doc, tmp_path, "v")
    assert r.guvenilir_kiris_sayisi == taban.guvenilir_kiris_sayisi > 0
    disari = [a for a in r.kiris_adaylari if a["geometri"][0][0] > 50000]
    assert disari and all(a["guven"] == "BELIRSIZ" and a["kanitlar"]["kolon_kiris_agi"]["durum"] == "AG_DISI"
                          for a in disari)
    assert r.kiris_ag_disi_aday_sayisi >= len(disari)
    assert all(a["kanitlar"]["kolon_kiris_agi"]["durum"] == "AGDA"
               for a in r.kiris_adaylari if a["guven"] == "GEOMETRIK")


def _yukselt(kanit_ek, uclar=(0, 0, 500, 0)):
    from types import SimpleNamespace
    a = {"geometri": [[uclar[0], uclar[1]], [uclar[2], uclar[3]]], "guven": "BELIRSIZ",
         "siniflandirma_belirsizlik_gerekcesi": "eski",
         "kanitlar": {"geometri": {"durum": "GEOMETRIK_CIFT"}, **kanit_ek}}
    rapor = SimpleNamespace(kiris_adaylari=[a], dikey_elemanlar=KOLONLAR, bulgular=[])
    n = KatPaftasi._iki_ucu_dayanan_ag_kirisleri(KatPaftasi, rapor, {0}, 80)
    return n, a


DETAY = {"donati_detayi_baglam": {"durum": "UCGEN_TARAMA_VE_DONATI_NOTLARIYLA_DETAY_BAGLAMI_ADAYI"}}


def test_two_supported_ends_outweigh_a_detail_context_heuristic():
    n, a = _yukselt(DETAY)
    assert n == 1 and a["guven"] == "GEOMETRIK" and a["ag_oncesi_belirsizlik_gerekcesi"] == "eski"


@pytest.mark.parametrize("ek, uclar", [
    (DETAY, (0, 0, 250, 300)),                                                   # one end free
    ({**DETAY, "dusey_gorunus_baglami": {"durum": "X"}}, (0, 0, 500, 0)),        # elevation evidence stays
    ({**DETAY, "tekrarlanan_geometri_dokusu": {"durum": "X"}}, (0, 0, 500, 0)),  # repeated texture stays
    ({"baglamsal_geometri": {"durum": "MERDIVEN_BAGLAMI_GUCLU_TOPOLOJIK_ADAY"}}, (0, 0, 500, 0)),  # stair stays
    ({}, (0, 0, 500, 0)),                                                        # no context heuristic: other reason
])
def test_other_reasons_or_a_free_end_are_not_outweighed(ek, uclar):
    n, a = _yukselt(ek, uclar)
    assert n == 0 and a["guven"] == "BELIRSIZ"
