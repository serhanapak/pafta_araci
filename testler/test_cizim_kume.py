"""Title-independent drawing clusters and per-cluster scale suggestions (docs §70)."""
import ezdxf
import pytest

from pafta.cizim_kume import HUCRE_YAZI_KATSAYISI, cizim_kumelerini_bul, hucre_boyu
from pafta.etiket_olcek import etiket_olcek_onerisi, kume_olcek_onerileri
from tools import region_audit as ra


def _kumeler(sonuc, cizim):
    return {sonuc.kume_no(x, y) for x, y in cizim["noktalar"]}


@pytest.mark.parametrize("bolmeli", [False, True])
@pytest.mark.parametrize("bosluk", [2.5, 4.0, 12.0])
def test_drawings_separated_by_a_white_band_are_never_joined(bosluk, bolmeli):
    for seed in range(30):
        doc, cizimler, _p = ra.sahne(seed, bosluk, bolmeli)
        sonuc = cizim_kumelerini_bul(doc)
        sahip = {}
        for i, c in enumerate(cizimler):
            ks = _kumeler(sonuc, c) - {None}
            if c["tur"] == "plan":
                assert len(ks) == 1 and None not in _kumeler(sonuc, c), (seed, i)
            for k in ks:
                assert sahip.setdefault(k, i) == i, (seed, "cluster holds two drawings")


@pytest.mark.parametrize("bolmeli", [False, True])
def test_every_plan_gets_its_own_scale_from_its_cluster(bolmeli):
    for seed in range(30):
        doc, cizimler, _p = ra.sahne(seed, 3.0, bolmeli)
        sonuc = cizim_kumelerini_bul(doc)
        oneriler = {k.no: o for k, o in kume_olcek_onerileri(doc, sonuc)}
        for c in cizimler:
            (no,) = _kumeler(sonuc, c) if c["tur"] == "plan" else (None,)
            if c["tur"] == "plan":
                assert oneriler[no].durum == "ONERI" and oneriler[no].cm_per_birim == c["olcek"], seed
        gercek = {}
        for c in cizimler:
            for x, y in c["noktalar"]:
                gercek.setdefault(sonuc.kume_no(x, y), set()).add(c["olcek"])
        for no, o in oneriler.items():
            if o.durum == "ONERI":
                assert gercek[no] == {o.cm_per_birim}, (seed, "a cluster suggested a scale its drawing does not have")


def test_whole_drawing_decision_is_not_changed_by_clustering():
    for seed in range(20):
        doc, _c, _p = ra.sahne(seed, 3.0)
        once = etiket_olcek_onerisi(doc).ozet()
        kume_olcek_onerileri(doc)
        assert etiket_olcek_onerisi(doc).ozet() == once


def test_long_lines_touching_two_drawings_do_not_join_them():
    doc, cizimler, _p = ra.sahne(3, 4.0, True)
    assert len(cizimler) >= 2
    birlesik = cizim_kumelerini_bul(doc, uzun_parca=None)
    ayri = cizim_kumelerini_bul(doc)
    plan = [c for c in cizimler if c["tur"] == "plan"]
    hepsi_ayri = {frozenset(_kumeler(ayri, c)) for c in cizimler}
    assert len({next(iter(_kumeler(birlesik, c))) for c in plan} | {next(iter(_kumeler(birlesik, cizimler[0])))}) <= len(plan)
    assert len(hepsi_ayri) >= 2
    assert len(birlesik.kumeler) < len(ayri.kumeler)


def test_cell_follows_text_height_not_the_drawing_unit():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for h in (2.0, 3.0, 3.0, 3.0, 40.0):
        msp.add_text("S1 30/60", dxfattribs={"insert": (0, 0), "height": h})
    assert hucre_boyu(msp) == HUCRE_YAZI_KATSAYISI * 3.0


def test_drawing_without_text_gives_no_clusters():
    doc = ezdxf.new("R2010")
    doc.modelspace().add_line((0, 0), (10, 0))
    sonuc = cizim_kumelerini_bul(doc)
    assert sonuc.kumeler == [] and sonuc.kume_no(0, 0) is None
    assert kume_olcek_onerileri(doc) == []


def test_result_is_deterministic_and_points_far_away_have_no_cluster():
    doc, _c, _p = ra.sahne(7, 3.0)
    a, b = cizim_kumelerini_bul(doc), cizim_kumelerini_bul(doc)
    assert a.kumeler == b.kumeler
    assert a.kume_no(1e9, -1e9) is None and a.kume_no(float("nan"), 0.0) is None


def test_titles_inside_a_cluster_give_its_kind():
    doc, cizimler, _p = ra.sahne(11, 4.0)
    sonuc = cizim_kumelerini_bul(doc)
    for c in cizimler:
        if c["tur"] == "plan":
            (no,) = _kumeler(sonuc, c)
            assert sonuc.kumeler[no].tur == "KALIP"


def test_known_limit_a_plan_held_together_only_by_long_lines_comes_apart():
    # One-way beams at a large plotting scale: the rows are joined only by axis
    # lines longer than the limit, so each row is its own cluster and none has
    # enough labels. Conservative: no suggestion instead of a merged one.
    import random
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _kutu, noktalar = ra._plan(msp, random.Random(1), 0.0, 0.0, 0.25)
    sonuc = cizim_kumelerini_bul(doc)
    assert len({sonuc.kume_no(x, y) for x, y in noktalar}) > 1
    assert all(o.durum != "ONERI" for _k, o in kume_olcek_onerileri(doc, sonuc))
    doc2 = ezdxf.new("R2010")
    _kutu, noktalar = ra._plan(doc2.modelspace(), random.Random(1), 0.0, 0.0, 0.25, kirisler_iki_yonde=True)
    sonuc2 = cizim_kumelerini_bul(doc2)
    assert len({sonuc2.kume_no(x, y) for x, y in noktalar}) == 1


def _acikliklar(msp, baslik):
    # Every opening has its own type code and its exact size: reads like ten column labels.
    x = -40.0
    for i, (w, h) in enumerate(((90, 80), (130, 150), (180, 260), (70, 45), (200, 260), (90, 210), (100, 220), (120, 140))):
        x += 40.0   # closer than one cell: one drawing
        msp.add_lwpolyline([(x, 0), (x + w, 0), (x + w, h), (x, h)], close=True, dxfattribs={"layer": "CAM"})
        msp.add_text(f"P{i + 1} {w}/{h}", dxfattribs={"insert": (x, h + 15), "height": 10})
        x += w
    if baslik:
        msp.add_text(baslik, dxfattribs={"insert": (0, -60), "height": 20})


@pytest.mark.parametrize("baslik", ["ON GORUNUS", "ARKA GÖRÜNÜŞ ÖLÇEK : 1/50", "A-A KESITI", "SCHNITT B-B", "ALZADO NORTE"])
def test_cluster_titled_as_elevation_or_section_states_no_scale(baslik):
    doc = ezdxf.new("R2010")
    _acikliklar(doc.modelspace(), baslik)
    assert all(o.durum != "ONERI" for _k, o in kume_olcek_onerileri(doc))


def test_known_open_untitled_openings_with_own_type_codes_still_suggest():
    # Without a title nothing tells these from columns (docs section 69). Pinned, not accepted.
    doc = ezdxf.new("R2010")
    _acikliklar(doc.modelspace(), None)
    assert any(o.durum == "ONERI" for _k, o in kume_olcek_onerileri(doc))


def test_detail_and_plan_titles_keep_their_cluster_scale():
    import random
    for baslik in ("ZEMIN KAT KALIP PLANI", "KOLON DETAYLARI"):
        doc = ezdxf.new("R2010")
        ra._plan(doc.modelspace(), random.Random(3), 0.0, 0.0, 1.0, baslik=baslik, kirisler_iki_yonde=True)
        assert any(o.durum == "ONERI" and o.cm_per_birim == 1.0 for _k, o in kume_olcek_onerileri(doc))


def _kume_ozeti(sonuc):
    return sonuc.hucre, sonuc.kumeler, sonuc.cerceveler, sorted(sonuc._hucre_kume.items())


def test_default_path_is_bit_identical_to_the_capped_sampler(monkeypatch):
    """X5 (2026-12-13) changed only pieces above the old 4000-step cap, which the default rule
    (30 cells) and the title rule (8 cells) never reach: on the synthetic sheets the clusters,
    frames, cell map, vertical-view regions and cluster suggestions are the same as with the
    frozen 94dcc9e sampler, and so is the rule-off (None) result when no piece is that long."""
    from pafta import cizim_kume
    from pafta.cizim_baglam import BASLIK_INCE_UZUN_PARCA_HUCRE, dusey_gorunus_bolgeleri
    from testler.test_kahin_dizin import _hucreleri_doldur_94dcc9e

    def eski(_msp, hucre, uzun_sinir=None, parcalar=None):
        return _hucreleri_doldur_94dcc9e(hucre, uzun_sinir, parcalar if parcalar is not None
                                         else cizim_kume.cizim_parcalari(_msp.doc))

    for seed in range(24):
        doc, _c, _p = ra.sahne(seed, (2.5, 4.0, 12.0)[seed % 3], seed % 2 == 1)
        sonuclar = []
        for f in (cizim_kume._hucreleri_doldur, eski):
            monkeypatch.setattr(cizim_kume, "_hucreleri_doldur", f)
            varsayilan = cizim_kumelerini_bul(doc)
            sonuclar.append((_kume_ozeti(varsayilan),
                             _kume_ozeti(cizim_kumelerini_bul(doc, hucre=varsayilan.hucre,
                                                              uzun_parca=BASLIK_INCE_UZUN_PARCA_HUCRE)),
                             _kume_ozeti(cizim_kumelerini_bul(doc, uzun_parca=None)),
                             dusey_gorunus_bolgeleri(doc),
                             [(k, o.ozet()) for k, o in kume_olcek_onerileri(doc)]))
        assert sonuclar[0] == sonuclar[1], seed


def test_rule_off_keeps_a_very_long_line_one_cluster():
    """With the long-piece rule disabled (None) a line 5000 cells long is one stroke of ink and
    one cluster; the 4000-step cap broke it into a cluster per few cells (X5, 2026-12-13)."""
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    msp.add_text("S1 30/60", dxfattribs={"insert": (0, 2), "height": 1.0})
    msp.add_line((0.5, 0.5), (30000.5, 0.5))                       # cell 6: 5000 cells
    sonuc = cizim_kumelerini_bul(doc, uzun_parca=None)
    assert sonuc.hucre == HUCRE_YAZI_KATSAYISI
    assert len(sonuc.kumeler) == 1 and sonuc.kumeler[0].hucre_sayisi >= 5000
