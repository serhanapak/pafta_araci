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


# --- beams carrying one another at a corner without a column (karsilikli_destek) ---

from pafta.kiris_ag import karsilikli_destek  # noqa: E402

DIKEY = [_kolon(0, 0), _kolon(300, 400), _kolon(0, 400), _kolon(700, 0)]
H = 12.5


def _karsilikli(adaylar, zemin=(), aday=None, dikey=DIKEY, yari=None, tol=80.0):
    aday = set(range(len(adaylar))) - set(zemin) if aday is None else set(aday)
    yari = {i: H for i in range(len(adaylar))} if yari is None else yari
    return karsilikli_destek(adaylar, dikey, tol, set(zemin), aday, yari, 5.0, 5.0)


# Column (0, 0) -> corner without a column at (300, 0) -> column (300, 400). The axes end at
# the inner corner, half a beam width before the other axis, as the pairing leaves them.
L_KOSE = [_kiris(0, 0, 300 - H, 0), _kiris(300, H, 300, 400)]


def test_two_beams_meeting_at_a_corner_without_a_column_carry_one_another():
    kabul = _karsilikli(L_KOSE)
    assert set(kabul) == {0, 1}
    assert kabul[0] == {"bilesen": 2, "zemin_temasi": 2, "uc_dayanaklari": ["ZEMIN", "KARSILIKLI"]}
    assert kabul[1]["uc_dayanaklari"] == ["KARSILIKLI", "ZEMIN"]
    # The one-pass rule sees one supported end each: this is the deadlock.
    assert desteklenen_uc_sayilari(L_KOSE, DIKEY, 80, dayanak=set()) == [1, 1]


def test_a_cantilever_frame_between_two_columns_is_accepted_as_a_whole():
    # Two cantilever beams from the columns (0, 0) and (700, 0) and the edge beam between their tips.
    u = [_kiris(0, 0, 0, -150 + H), _kiris(H, -150, 700 - H, -150), _kiris(700, -150 + H, 700, 0)]
    kabul = _karsilikli(u)
    assert set(kabul) == {0, 1, 2} and kabul[1]["uc_dayanaklari"] == ["KARSILIKLI", "KARSILIKLI"]
    assert {k["bilesen"] for k in kabul.values()} == {3}


def _halka(x0, y0, x1, y1):
    """Four beams around a rectangle, every corner without a column."""
    return [_kiris(x0 + H, y0, x1 - H, y0), _kiris(x1, y0 + H, x1, y1 - H),
            _kiris(x1 - H, y1, x0 + H, y1), _kiris(x0, y1 - H, x0, y0 + H)]


def test_a_floating_ring_is_not_anchored():
    # Every end is carried by a neighbour and none by the ground.
    assert _karsilikli(_halka(100, 100, 250, 300)) == {}


def test_a_ring_hanging_on_one_column_is_not_anchored():
    # One corner of the ring is the column at (0, 0): two ground contacts, one support point.
    halka = [_kiris(15, 0, 250 - H, 0), _kiris(250, -H, 250, -200 + H),
             _kiris(250 - H, -200, H, -200), _kiris(0, -200 + H, 0, -15)]
    assert desteklenen_uc_sayilari(halka, DIKEY, 80, dayanak=set()) == [1, 0, 0, 1]
    assert _karsilikli(halka) == {}


def test_two_columns_side_by_side_are_one_support_point():
    # An expansion joint: a second column 40 units beside the first one changes nothing.
    halka = [_kiris(15, 0, 250 - H, 0), _kiris(250, -H, 250, -200 + H),
             _kiris(250 - H, -200, H, -200), _kiris(0, -200 + H, 0, -15)]
    assert _karsilikli(halka, dikey=DIKEY + [_kolon(-40, 0)]) == {}


def test_a_beam_beside_a_parallel_beam_is_not_carried_by_it():
    # Two stubs from two columns pass beside one another 30 units apart: no joint.
    yan_yana = [_kiris(0, 0, 400, 0), _kiris(700, 30, 380, 30)]
    assert _karsilikli(yan_yana, dikey=DIKEY + [_kolon(700, 30)]) == {}


def test_a_free_end_removes_the_whole_chain():
    # The second beam ends in the open: it goes, and the first one loses its corner support.
    assert _karsilikli([_kiris(0, 0, 300 - H, 0), _kiris(300, H, 300, 250)]) == {}


def test_a_chain_may_end_on_a_reliable_beam():
    # Column -> corner -> T joint on the near face of a reliable beam between two columns.
    adaylar = [_kiris(0, 0, 150 - H, 0), _kiris(150, H, 150, 400 - H), _kiris(0, 400, 300, 400)]
    assert set(_karsilikli(adaylar, zemin={2})) == {0, 1}
    # The reliable beam is ground only: it is never judged here.
    assert 2 not in _karsilikli(adaylar, zemin={2})
    # Without that beam the second candidate has a free end.
    assert _karsilikli(adaylar[:2]) == {}


def test_two_feet_on_one_long_support_far_apart_are_two_support_points():
    # A frame standing with both feet on one reliable beam, 300 units apart.
    adaylar = [_kiris(200, -H, 200, -150 + H), _kiris(200 + H, -150, 500 - H, -150),
               _kiris(500, -150 + H, 500, -H), _kiris(0, 0, 700, 0)]
    assert set(_karsilikli(adaylar, zemin={3})) == {0, 1, 2}


def test_the_same_strip_in_two_pieces_continues():
    adaylar = [_kiris(0, 0, 150, 0), _kiris(150, 0, 300 - H, 0), _kiris(300, H, 300, 400)]
    assert set(_karsilikli(adaylar)) == {0, 1, 2}


def test_no_joint_without_a_measured_width():
    assert _karsilikli(L_KOSE, yari={0: H}) == {}


def test_a_joint_needs_contact_not_the_network_distance():
    # The corner beams stop 60 units short of one another: inside the network distance (80),
    # outside the two half-widths.
    assert _karsilikli([_kiris(0, 0, 240, 0), _kiris(300, 60, 300, 400)]) == {}


def test_the_result_does_not_depend_on_candidate_order():
    import random
    adaylar = (L_KOSE + _halka(100, 100, 250, 300)
               + [_kiris(0, 0, 0, -150 + H), _kiris(H, -150, 700 - H, -150), _kiris(700, -150 + H, 700, 0)])
    beklenen = {tuple(map(tuple, adaylar[i]["geometri"])) for i in _karsilikli(adaylar)}
    assert len(beklenen) == 5
    for tohum in range(5):
        karisik = adaylar[:]
        random.Random(tohum).shuffle(karisik)
        assert {tuple(map(tuple, karisik[i]["geometri"])) for i in _karsilikli(karisik)} == beklenen


def _kose_plani(halka=False, kiris_rengi=3):
    """Four columns on a grid with their beams, one corner without a column east of the grid
    (column (600, 0) -> corner (1000, 0) -> column (1000, 500)), drawn like a plan: two face
    lines per beam that end on the column faces and turn together at the corner. The beams
    have their own pen unless ``kiris_rengi`` is the column colour (7)."""
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.layers.add("KOLON", color=7)
    doc.layers.add("KIRIS", color=kiris_rengi)
    msp = doc.modelspace()
    for x, y in ((0, 0), (600, 0), (0, 500), (600, 500), (1000, 500)):
        msp.add_lwpolyline([(x - 15, y - 15), (x + 15, y - 15), (x + 15, y + 15), (x - 15, y + 15)],
                           close=True, dxfattribs={"layer": "KOLON"})

    def cizgi(a, b):
        msp.add_line(a, b, dxfattribs={"layer": "KIRIS"})
    for (x0, y0), (x1, y1) in (((0, 0), (600, 0)), ((0, 500), (600, 500)), ((600, 500), (1000, 500))):
        for o in (-H, H):
            cizgi((x0 + 15, y0 + o), (x1 - 15, y1 + o))
    for (x0, y0), (x1, y1) in (((0, 0), (0, 500)), ((600, 0), (600, 500))):
        for o in (-H, H):
            cizgi((x0 + o, y0 + 15), (x1 + o, y1 - 15))
    # The corner without a column: outer faces meet at (1012.5, -12.5), inner at (987.5, 12.5).
    cizgi((615, -H), (1000 + H, -H))
    cizgi((615, H), (1000 - H, H))
    cizgi((1000 + H, -H), (1000 + H, 485))
    cizgi((1000 - H, H), (1000 - H, 485))
    if halka:
        # A closed double-line ring whose one corner is the column at (0, 0): west and south of it.
        cizgi((-15, H), (-400 - H, H))
        cizgi((-15, -H), (-400 + H, -H))
        cizgi((-400 - H, H), (-400 - H, -300 - H))
        cizgi((-400 + H, -H), (-400 + H, -300 + H))
        cizgi((-400 - H, -300 - H), (H, -300 - H))
        cizgi((-400 + H, -300 + H), (-H, -300 + H))
        cizgi((H, -300 - H), (H, -15))
        cizgi((-H, -300 + H), (-H, -15))
    return doc


def _eksen_uzerinde(a, x=None, y=None):
    (x0, y0), (x1, y1) = a["geometri"][0][:2], a["geometri"][-1][:2]
    if x is not None:
        return abs(x0 - x) < 1 and abs(x1 - x) < 1
    return abs(y0 - y) < 1 and abs(y1 - y) < 1


def test_the_engine_accepts_corner_beams_without_a_column_and_no_label(tmp_path):
    r = _rapor(_kose_plani(), tmp_path, "kose")
    kose = [a for a in r.kiris_adaylari
            if (_eksen_uzerinde(a, y=0) and min(a["geometri"][0][0], a["geometri"][-1][0]) > 599)
            or _eksen_uzerinde(a, x=1000)]
    assert len(kose) == 2
    for a in kose:
        ag = a["kanitlar"]["kolon_kiris_agi"]
        assert a["guven"] == "GEOMETRIK" and ag["karsilikli_dayanak"] is True and ag["grup_aday_sayisi"] == 2
        # The context heuristic that held them back is kept in the record.
        assert a["kanitlar"]["baglamsal_geometri"]["durum"] == "COKLU_PARALLEL_KONTUR_KOSE_DEVAMI"
        assert a["ag_oncesi_belirsizlik_gerekcesi"]
    assert [b.detay for b in r.bulgular if b.kod == "KIRIS_KARSILIKLI_DAYANAKLA_KABUL"] == [{"adet": 2}]


def test_the_engine_keeps_a_ring_hanging_on_one_column_uncertain(tmp_path):
    r = _rapor(_kose_plani(halka=True), tmp_path, "halka")
    halka = [a for a in r.kiris_adaylari
             if max(a["geometri"][0][0], a["geometri"][-1][0]) < 20 and max(a["geometri"][0][1], a["geometri"][-1][1]) < 20
             and (a["kanitlar"].get("geometri") or {}).get("durum") == "GEOMETRIK_CIFT"]
    assert len(halka) == 4 and all(a["guven"] == "BELIRSIZ" for a in halka)
    # The corner between two columns in the same drawing is still accepted.
    assert [b.detay for b in r.bulgular if b.kod == "KIRIS_KARSILIKLI_DAYANAKLA_KABUL"] == [{"adet": 2}]


def test_corner_beams_drawn_with_the_column_pen_are_equally_a_cut_wall_and_stay_uncertain(tmp_path):
    # Same geometry, nothing that tells a beam from a wall strip standing at a column: a
    # reliable pair is held back by that rule, so the network must not accept one either.
    r = _rapor(_kose_plani(kiris_rengi=7), tmp_path, "kalem")
    kose = [a for a in r.kiris_adaylari
            if (_eksen_uzerinde(a, y=0) and min(a["geometri"][0][0], a["geometri"][-1][0]) > 599)
            or _eksen_uzerinde(a, x=1000)]
    assert len(kose) == 2 and all(a["guven"] == "BELIRSIZ" for a in kose)
    assert not [b for b in r.bulgular if b.kod == "KIRIS_KARSILIKLI_DAYANAKLA_KABUL"]
    assert [b for b in r.bulgular if b.kod == "KIRIS_PERDE_AYIRT_EDILEMEDI"]


def test_a_member_with_a_free_end_takes_its_dependants_with_it():
    # y: column (0, 0) -> corner (300, 0); x: corner -> open end; z: column (0, 400)... the
    # third beam stands on the middle of y and on another column. Without x, y has a free
    # end and goes, and z loses its support, although {y, z} touch two columns.
    adaylar = [_kiris(0, 0, 300 - H, 0), _kiris(300, H, 300, 250), _kiris(150, H, 150, 400)]
    dikey = [_kolon(0, 0), _kolon(150, 400), _kolon(0, 400), _kolon(700, 0)]
    assert _karsilikli(adaylar, dikey=dikey) == {}
    # With the corner beam reaching a column the three stand.
    adaylar[1] = _kiris(300, H, 300, 400)
    assert set(_karsilikli(adaylar, dikey=dikey + [_kolon(300, 400)])) == {0, 1, 2}


def test_two_ends_stopping_short_of_one_column_from_two_sides_are_one_support_point():
    # The ring passes below the column at (0, 0) and both its ends stop 60 units short of
    # it, 120 units apart: the support is the column itself, one point.
    halka = [_kiris(-60, 0, -300 + H, 0), _kiris(-300, -H, -300, -200 + H), _kiris(-300 + H, -200, 300 - H, -200),
             _kiris(300, -200 + H, 300, -H), _kiris(300 - H, 0, 60, 0)]
    assert desteklenen_uc_sayilari(halka, DIKEY, 80, dayanak=set()) == [1, 0, 0, 0, 1]
    assert _karsilikli(halka) == {}


# ---- Beta 3 independent audit O1: an oversized column box must not fill the grid.
def _ag_kolon(x, y, kenar):
    return {"merkez": [x, y], "kisa_kenar": kenar, "uzun_kenar": kenar}


def _ag_kiris(x0, y0, x1, y1):
    return {"geometri": [[x0, y0], [x1, y1]]}


def _ag_tanimi(adaylar, dikey, tol):
    """The network by its definition, without any grid (reference)."""
    import math as _math
    from pafta import kiris_ag as ka
    kutular = ka._kume_kutulari([k for k in (ka._kutu(e, tol) for e in dikey) if k], tol)
    if len(kutular) < 2:
        return None
    seg = [ka._uclar(a) for a in adaylar]
    ag = {i for i, s in enumerate(seg) if s is not None and any(ka._kutudan_gecer(s, k) for k in kutular)}
    degisti = True
    while degisti:
        degisti = False
        for j, t in enumerate(seg):
            if t is None or j in ag:
                continue
            if any(ka._nokta_seg(t[0], t[1], seg[i]) <= tol or ka._nokta_seg(t[2], t[3], seg[i]) <= tol for i in ag):
                ag.add(j)
                degisti = True
    assert all(_math.isfinite(v) for k in kutular for v in k)
    return ag


def test_dev_kolon_kutusu_izgarayi_doldurmaz():
    import tracemalloc
    from pafta.kiris_ag import kolon_kiris_agi
    dikey = [_ag_kolon(0, 0, 40), _ag_kolon(500, 0, 40), _ag_kolon(1000, 0, 40), _ag_kolon(0, 0, 4.0e5)]
    adaylar = [_ag_kiris(0, 0, 500, 0), _ag_kiris(500, 0, 1000, 0)]
    tracemalloc.start()
    try:
        ag = kolon_kiris_agi(adaylar, dikey, 50.0)
        _, tepe = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert ag == {0, 1}
    # The old grid held one entry per 400-unit cell of the 400 km box: about 10^6 cells.
    assert tepe < 20 * 1024 * 1024, tepe


def test_sonsuz_merkezli_kutu_cokmez():
    from pafta.kiris_ag import kolon_kiris_agi
    dikey = [_ag_kolon(0, 0, 40), _ag_kolon(500, 0, 40), _ag_kolon(1000, 0, 40), _ag_kolon(float("inf"), 0, 40)]
    assert kolon_kiris_agi([_ag_kiris(0, 0, 500, 0)], dikey, 50.0) == {0}


@pytest.mark.parametrize("tohum", range(40))
def test_ag_izgarasiz_tanimla_ayni(tohum):
    """Grid and wide-box list are pre-filters only: the network equals its definition."""
    import random
    from pafta.kiris_ag import kolon_kiris_agi
    r = random.Random(tohum)
    tol = r.choice([25.0, 40.0, 80.0])
    dikey = [_ag_kolon(r.uniform(0, 3000), r.uniform(0, 3000), r.choice([30, 40, 60])) for _ in range(r.randint(3, 12))]
    if tohum % 2:
        dikey.append(_ag_kolon(r.uniform(0, 3000), r.uniform(0, 3000), r.choice([2.0e4, 6.0e4])))  # wide box
    adaylar = []
    for _ in range(r.randint(5, 40)):
        x, y = r.uniform(-500, 3500), r.uniform(-500, 3500)
        if r.random() < 0.5:
            adaylar.append(_ag_kiris(x, y, x + r.uniform(-800, 800), y))
        else:
            adaylar.append(_ag_kiris(x, y, x, y + r.uniform(-800, 800)))
    assert kolon_kiris_agi(adaylar, dikey, tol) == _ag_tanimi(adaylar, dikey, tol)
