"""Label-free wall candidates when no wall layer is known (schema 1.3).

Owner decision 2026-12-15: walls may be found from geometry, but without
enough evidence they are never decided walls; architectural walls give the
same geometry, so every such candidate is undecided PERDE | MIMARI_DUVAR,
is not counted and never enters the vertical-element list.
"""
import pytest

from pafta.kat import KatPaftasi
from testler.dogruluk import uretici as ur


def _cizim(seed, yeni_ad=None, ek=None):
    doc, truth = ur.cizim_yaz(ur.plan_kur(seed, duzenli=False))
    if yeni_ad:
        for e in doc.modelspace():
            if "PERDE" in e.dxf.layer.upper():
                e.dxf.layer = yeni_ad
    if ek:
        ek(doc)
    return doc, truth


def _rapor(doc, tmp_path):
    tmp_path.mkdir(parents=True, exist_ok=True)
    yol = tmp_path / "g.dxf"
    doc.saveas(yol)
    with KatPaftasi(str(yol), kapsam_onayli=True) as p:
        return p.temizle(str(tmp_path / "o.dxf"))


def _duvar_sayisi(truth):
    return sum(1 for t in truth["elemanlar"] if "PERDE" in str(t))


@pytest.mark.parametrize("seed", (0, 5))
def test_unnamed_wall_layer_gives_undecided_candidates_only(seed, tmp_path):
    taban = _rapor(_cizim(seed)[0], tmp_path / "t")
    doc, truth = _cizim(seed, "X-12")
    r = _rapor(doc, tmp_path / "v")
    adaylar = r.perde_geometrik_belirsiz_adaylari
    assert len(adaylar) == _duvar_sayisi(truth) > 0
    assert all(a["sinif"] == "BELIRSIZ" and a["rakip_hipotez"] == ["PERDE", "MIMARI_DUVAR"] for a in adaylar)
    # Never decided, never counted.
    assert r.perde_sayisi == 0
    assert r.dikey_sinif_sayilari.get("PERDE_ADAYI", 0) == 0
    assert r.kolon_sayisi == taban.kolon_sayisi
    d = r.to_dict()
    girdiler = [g for g in d["belirsiz_envanter"] if "perde_geometrik_belirsiz_adaylari" in g["listeler"]]
    assert len(girdiler) == len(adaylar)
    assert all(not g["kesin_kayitla_cakisan"] and not g["cift_kayit"] for g in girdiler)
    assert d["belirsiz_ozet"]["perde_geometrik_belirsiz_adedi"] == len(adaylar)
    assert any(b.kod == "PERDE_KATMANI_GEOMETRIK_BELIRSIZ" for b in r.bulgular)


def test_named_wall_layer_gives_no_geometric_candidate(tmp_path):
    r = _rapor(_cizim(0)[0], tmp_path)
    assert r.perde_geometrik_belirsiz_adaylari == []
    assert r.perde_sayisi > 0


def _serbest_dikdortgen(doc):
    # Wall-ratio rectangle (20 x 300 cm) far from every element: a window,
    # a stair stringer, furniture. No line of another layer ends on it.
    doc.modelspace().add_lwpolyline([(-5000, -5000), (-4700, -5000), (-4700, -4980), (-5000, -4980)],
                                    close=True, dxfattribs={"layer": "MOBILYA"})


def test_untouched_wall_ratio_rectangle_is_not_a_candidate(tmp_path):
    doc, truth = _cizim(0, "X-12", _serbest_dikdortgen)
    r = _rapor(doc, tmp_path)
    assert len(r.perde_geometrik_belirsiz_adaylari) == _duvar_sayisi(truth)
    assert all(a["katman"] == "X-12" for a in r.perde_geometrik_belirsiz_adaylari)


def test_architectural_layer_name_is_never_a_wall_layer(tmp_path):
    """An architectural wall layer name (any wall: de WAND, es MURO, sv VÄGG)
    still leaves its touched outlines undecided, never walls."""
    for ad in ("A-WAND", "MUROS", "A-VÄGG"):
        doc, truth = _cizim(0, ad)
        r = _rapor(doc, tmp_path / ad)
        assert r.perde_sayisi == 0
        assert len(r.perde_geometrik_belirsiz_adaylari) == _duvar_sayisi(truth)



def _perde_kopyasi(doc):
    msp = doc.modelspace()
    for e in list(msp.query("LWPOLYLINE")):
        if "PERDE" in e.dxf.layer.upper():
            kopya = e.copy()
            kopya.dxf.layer = "X-12"
            msp.add_entity(kopya)


def test_walls_found_by_name_rule_out_geometric_candidates(tmp_path):
    """With walls already found, the same geometry on another layer is not listed again."""
    doc, _truth = _cizim(0, None, _perde_kopyasi)
    r = _rapor(doc, tmp_path)
    assert r.perde_sayisi > 0
    assert r.perde_geometrik_belirsiz_adaylari == []


# A 25 x 500 strip along x (cm drawing); labels are (text, x, y, ux, uy, width_cm).
_SERIT = [[0, 0], [500, 0], [500, 25], [0, 25]]


@pytest.mark.parametrize("etiket, beklenen", [
    (("K101 (25/60)", 250, 12, 1.0, 0.0, 25), "K101 (25/60)"),     # inside, along, same width
    (("K101 (25/60)", 250, 40, -1.0, 0.0, 25), "K101 (25/60)"),    # just beside, reversed text
    (("K101 (30/60)", 250, 12, 1.0, 0.0, 30), None),               # stated width differs
    (("K101 (25/60)", 250, 12, 0.0, 1.0, 25), None),               # runs across the strip
    (("K101 (25/60)", 250, 80, 1.0, 0.0, 25), None),               # too far from the band
    (("K101 (25/60)", 600, 12, 1.0, 0.0, 25), None),               # beyond the strip's end
])
def test_beam_label_hypothesis_is_geometric(etiket, beklenen):
    from pafta.kat import _seridi_adlandiran_kiris_etiketi
    assert _seridi_adlandiran_kiris_etiketi(_SERIT, 25.0, 1.0, [etiket]) == beklenen
    # Same answer with the strip's corners starting on the short side.
    assert _seridi_adlandiran_kiris_etiketi(_SERIT[1:] + _SERIT[:1], 25.0, 1.0, [etiket]) == beklenen


def test_labelled_beam_pair_on_an_unnamed_layer_offers_the_beam_hypothesis(tmp_path):
    def ek(doc):
        msp = doc.modelspace()
        for e in list(msp):
            if e.dxf.layer == "X-12" and e.dxftype() == "LINE":
                a, b = e.dxf.start, e.dxf.end
                if abs(a.y - b.y) < 1e-9 and abs(a.x - b.x) > 50:
                    msp.add_text("K1 (25/60)", height=5, dxfattribs={"insert": ((a.x + b.x) / 2, a.y + 2)})
    doc, truth = _cizim(0, "X-12")
    ek(doc)
    adaylar = _rapor(doc, tmp_path).perde_geometrik_belirsiz_adaylari
    assert adaylar and all(a["sinif"] == "BELIRSIZ" for a in adaylar)
    assert all(a["rakip_hipotez"][:2] == ["PERDE", "MIMARI_DUVAR"] for a in adaylar)


def _kesit_seridi(dx):
    """The plan's drawing copied far beside it under a section title (no plan title there)."""
    def ek(doc):
        msp = doc.modelspace()
        for e in list(msp):
            if e.dxftype() in ("TEXT", "MTEXT", "INSERT"):
                continue
            k = e.copy()
            k.translate(dx, 0, 0)
            msp.add_entity(k)
        msp.add_text("A-A KESITI 1/50", height=40, dxfattribs={"insert": (dx, -300)})
    return ek


def test_wall_candidates_outside_the_floor_plan_regions_are_not_listed(tmp_path):
    ici = _rapor(_cizim(0, "X-12")[0], tmp_path / "a").perde_geometrik_belirsiz_adaylari
    doc, _ = _cizim(0, "X-12", _kesit_seridi(200000))
    disari = _rapor(doc, tmp_path / "b").perde_geometrik_belirsiz_adaylari
    assert ici  # the plan's own unnamed walls are still candidates
    assert all(max(p[0] for p in a["koseler"]) < 150000 for a in disari)
    assert len(disari) == len(ici)


@pytest.mark.parametrize("kapsam_onayli", (False, True))
def test_closed_outline_candidate_handles_name_their_own_drawings(kapsam_onayli, tmp_path):
    """``analiz_handleleri`` name the outline in the analysed drawing (as written out),
    ``kaynak_handleleri`` the same outline in the source drawing. A region copy
    (``kapsam_onayli``) gives the outline a handle of its own; it used to report the
    source handle under both names (2026-12-16)."""
    import ezdxf

    doc, _truth = _cizim(0, "X-12")
    yol, cikti = tmp_path / "g.dxf", tmp_path / "o.dxf"
    doc.saveas(yol)
    with KatPaftasi(str(yol), kapsam_onayli=kapsam_onayli) as p:
        adaylar = [a for a in p.temizle(str(cikti)).perde_geometrik_belirsiz_adaylari
                   if a["tur"] == "KAPALI_KONTUR"]
    assert adaylar
    kaynak, yazilan = ezdxf.readfile(yol), ezdxf.readfile(cikti)

    def kose_kumesi(noktalar):
        return {(round(float(n[0]), 6), round(float(n[1]), 6)) for n in noktalar}

    for aday in adaylar:
        for belge, handlelar in ((yazilan, aday["analiz_handleleri"]), (kaynak, aday["kaynak_handleleri"])):
            assert len(handlelar) == 1
            nesne = belge.entitydb.get(handlelar[0])
            assert nesne is not None and nesne.dxftype() == "LWPOLYLINE" and nesne.dxf.layer == "X-12"
            assert kose_kumesi(nesne.get_points("xy")) == kose_kumesi(aday["koseler"])
