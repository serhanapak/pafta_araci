"""Beta.3 engine contracts from the 2026-12-14 independent audit (A1, A2, A3, A5).

Every case changes one condition at a time and pairs a firing case with a
guard case, so that removing the condition from the engine fails a test:

* A1: two parallel faces a wall thickness apart, standing at columns, are a
  beam or a wall. Without a beam tag, a hidden linetype or a pen different
  from the column outlines nothing separates them: the pair stays in the beam
  list as BELIRSIZ with both hypotheses, never a reliable beam. A style change
  (renamed layers, one pen for everything) must not move a pair into a
  reliable role.
* A2: the faces' distance is measured at both ends of the common stretch;
  crossing or diverging faces give no strip.
* A3: support comes from a measured vertical element only (through any chain
  of strips); an exact copy of a face counts once.
* A5: a beam-layer vote is one distinct face pair whose faces overlap.
"""
from __future__ import annotations

import math

import ezdxf
import pytest

from pafta.kat import KatPaftasi
from pafta.perde_serit import acik_perde_seritleri
from testler.test_nihai_motor_kurallari import DONUSUMLER, _Cizim


def _kos(yol, cikis, birim):
    with KatPaftasi(yol, kapsam_onayli=True, birim_zorla=birim) as pafta:
        return pafta.temizle(str(cikis)).to_dict()


def _plan(c, *, kiris_rengi=None, kiris_tipi=None, kiris_kalinligi=None, kolon_katmani="KOLON",
          kiris_katmani="KIRIS"):
    """4 x 2 columns 30 x 30, six 30 cm face pairs 570 cm long between them."""
    for i in range(4):
        for j in range(2):
            c.kutu(i * 600, j * 500, 30, 30, kolon_katmani)
    for j in range(2):
        for i in range(3):
            x0, x1, y = i * 600 + 30, (i + 1) * 600, j * 500
            c.cizgi((x0, y), (x1, y), kiris_katmani)
            c.cizgi((x0, y + 30), (x1, y + 30), kiris_katmani)
    if kiris_tipi:
        c.doc.linetypes.add(kiris_tipi, pattern=[10.0, 6.0, -4.0])
    for e in c.msp.query("LINE"):
        if kiris_rengi is not None:
            e.dxf.color = kiris_rengi
        if kiris_tipi:
            e.dxf.linetype = kiris_tipi
        if kiris_kalinligi is not None:
            e.dxf.lineweight = kiris_kalinligi


def _rakipli(rapor):
    return [a for a in rapor["kiris_adaylari"] if a.get("kanitlar", {}).get("rakip_hipotez")]


# ---------------------------------------------------------------- A1
@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_wall_shaped_pairs_without_beam_evidence_are_uncertain_with_both_hypotheses(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, oteleme)
    _plan(c)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", birim)
    assert rapor["guvenilir_kiris_sayisi"] == 0
    rakip = _rakipli(rapor)
    assert len(rakip) == 6
    assert all(a["guven"] == "BELIRSIZ" for a in rakip)
    assert all(a["kanitlar"]["rakip_hipotez"]["hipotezler"] == ["KIRIS", "PERDE_ADAYI"] for a in rakip)
    assert "KIRIS_PERDE_AYIRT_EDILEMEDI" in {b["kod"] for b in rapor["bulgular"]}


@pytest.mark.parametrize("degisiklik", [
    {"kiris_rengi": 2},                      # colour alone differs
    {"kiris_kalinligi": 18},                 # lineweight alone differs
    {"kiris_tipi": "GIZLI"},                 # hidden linetype alone
])
def test_one_separating_evidence_keeps_the_reliable_beam(tmp_path, degisiklik):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _plan(c, **degisiklik)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert rapor["guvenilir_kiris_sayisi"] == 6
    assert not _rakipli(rapor)


def test_renamed_layers_do_not_move_a_pair_into_a_reliable_role(tmp_path):
    """Same geometry, meaningless layer names: no pair becomes a reliable beam."""
    for n, (kolon, kiris) in enumerate((("KOLON", "KIRIS"), ("ZZQ1", "ZZQ2"))):
        c = _Cizim(1.0, 0.0, (0.0, 0.0))
        _plan(c, kolon_katmani=kolon, kiris_katmani=kiris)
        rapor = _kos(c.kaydet(tmp_path / f"a{n}.dxf"), tmp_path / f"o{n}.dxf", "cm")
        assert rapor["guvenilir_kiris_sayisi"] == 0
        assert not [e for e in rapor["dikey_elemanlar"] if e.get("katman") == kiris]


def _kisa_plan(c, renk=None):
    """30 cm pairs 150 cm long (ratio 5, below the wall ratio) between columns."""
    for i in range(6):
        for j in range(2):
            c.kutu(i * 180, j * 500, 30, 30, "KOLON")
    for j in range(2):
        for i in range(5):
            x0, x1, y = i * 180 + 30, (i + 1) * 180, j * 500
            c.cizgi((x0, y), (x1, y), "KIRIS")
            c.cizgi((x0, y + 30), (x1, y + 30), "KIRIS")
    if renk is not None:
        for e in c.msp.query("LINE"):
            e.dxf.color = renk


def test_short_pair_without_evidence_is_beam_or_vertical_element(tmp_path):
    """Below the wall ratio the pair is no wall, but still a beam or a cut short vertical element."""
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kisa_plan(c)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    rakip = _rakipli(rapor)
    assert rapor["guvenilir_kiris_sayisi"] == 0 and len(rakip) == 10
    assert {a["kanitlar"]["rakip_hipotez"]["hipotezler"][1] for a in rakip} == {"DUSEY_ELEMAN"}
    # no wall is made from it
    assert not [e for e in rapor["dikey_elemanlar"] if e.get("katman") == "KIRIS"]


def test_short_pair_with_its_own_pen_stays_a_beam(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kisa_plan(c, renk=2)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert not _rakipli(rapor)
    assert rapor["guvenilir_kiris_sayisi"] == 10


# ---------------------------------------------------------------- A2, A3 (strip geometry)
def _belge(cizgiler, kutular=()):
    doc = ezdxf.new()
    msp = doc.modelspace()
    for a, b in cizgiler:
        msp.add_line(a, b, dxfattribs={"layer": "W"})
    return doc, [tuple(k) for k in kutular]


_KUTU = (-30.0, -5.0, 0.0, 35.0)


def test_parallel_faces_measured_at_both_ends_make_a_strip():
    doc, k = _belge([((0, 0), (500, 0)), ((0, 25), (500, 25))], [_KUTU])
    s = acik_perde_seritleri(doc, 1.0, ["W"], k)
    assert len(s) == 1 and math.isclose(s[0].kalinlik, 25.0)


@pytest.mark.parametrize("ikinci", [
    ((0, 25), (500, 10)),     # diverging: 25 at one end, 10 at the other (still within cos 0.999)
    ((0, -10), (500, 12)),    # crossing faces
])
def test_crossing_or_diverging_faces_have_no_thickness(ikinci):
    doc, k = _belge([((0, 0), (500, 0)), ikinci], [_KUTU])
    assert acik_perde_seritleri(doc, 1.0, ["W"], k) == []
    # every reported corner lies on a source face (guard: the parallel case above)


def test_strips_standing_only_at_each_other_are_not_walls():
    # y = 0, 30, 60 faces 1000 long, no vertical element anywhere
    doc, k = _belge([((0, y), (1000, y)) for y in (0, 30, 60)])
    assert acik_perde_seritleri(doc, 1.0, ["W"], k) == []


def test_a_chain_reaching_a_column_is_supported():
    # strip 1 stands at the box, strip 2 continues from strip 1's far end
    doc, k = _belge([((0, 0), (500, 0)), ((0, 25), (500, 25)),
                     ((500, 0), (1000, 0)), ((500, 25), (1000, 25))], [_KUTU])
    assert len(acik_perde_seritleri(doc, 1.0, ["W"], k)) == 2


def test_exact_copies_of_faces_do_not_change_the_strips():
    yuzler = [((0, 0), (500, 0)), ((0, 25), (500, 25))]
    doc, k = _belge(yuzler, [_KUTU])
    once = [(s.kalinlik, s.uzunluk) for s in acik_perde_seritleri(doc, 1.0, ["W"], k)]
    doc2, k2 = _belge(yuzler + yuzler + [((500, 25), (0, 25))], [_KUTU])
    sonra = [(s.kalinlik, s.uzunluk) for s in acik_perde_seritleri(doc2, 1.0, ["W"], k2)]
    assert once == sonra == [(25.0, 500.0)]


# ---------------------------------------------------------------- A5 (beam layer vote)
def _oy(cizgiler, kutular):
    from types import SimpleNamespace

    from pafta.katman_geometri import kiris_katmani_geometriden
    doc = ezdxf.new()
    msp = doc.modelspace()
    for lay, a, b in cizgiler:
        msp.add_line(a, b, dxfattribs={"layer": lay})
    ayar = SimpleNamespace(tol_uc=1.0, kiris_en_min=10.0, kiris_en_max=80.0)
    return kiris_katmani_geometriden(msp, kutular, ayar)


def _kutular(n):
    return [(i * 1000.0, 0.0, i * 1000.0 + 20.0, 40.0) for i in range(n)]


def test_faces_leaving_a_column_in_opposite_directions_do_not_vote():
    # one face goes left from the box's bottom, the other right from its top: no common stretch
    cizgiler = []
    for i, (x0, y0, x1, y1) in enumerate(_kutular(6)):
        cizgiler.append(("Z", (x0, y0), (x0 - 200, y0)))
        cizgiler.append(("Z", (x1, y0 + 25), (x1 + 200, y0 + 25)))
    assert _oy(cizgiler, _kutular(6)) is None


def test_one_pair_between_two_columns_votes_once():
    k = _kutular(6)
    tek = [("Z", (k[i][2], 5.0), (k[i + 1][0], 5.0)) for i in range(5)] + \
          [("Z", (k[i][2], 30.0), (k[i + 1][0], 30.0)) for i in range(5)]
    sonuc = _oy(tek, k)
    assert sonuc is not None and sonuc[1] == 5
    # copies and reversed duplicates add nothing
    kopya = tek + [(lay, b, a) for lay, a, b in tek]
    assert _oy(kopya, k)[1] == 5
    # four pairs are under the vote threshold
    assert _oy(tek[:4] + tek[5:9], k) is None


def test_two_valid_beam_layers_are_both_kept():
    k = _kutular(6)
    cizgiler = []
    for lay, y0 in (("A", 0.0), ("B", 0.0)):
        for i in range(5):
            dy = 0.0 if lay == "A" else 10.0
            cizgiler.append((lay, (k[i][2], y0 + 5.0 + dy), (k[i + 1][0], y0 + 5.0 + dy)))
            cizgiler.append((lay, (k[i][2], y0 + 30.0 + dy), (k[i + 1][0], y0 + 30.0 + dy)))
    assert sorted(_oy(cizgiler, k)[0]) == ["A", "B"]


def test_a_face_at_a_beam_width_but_not_parallel_does_not_vote():
    k = _kutular(6)
    cizgiler = []
    for i in range(5):
        cizgiler.append(("Z", (k[i][2], 5.0), (k[i + 1][0], 5.0)))
        # second face leaves the same column 25 above, at 45 degrees
        cizgiler.append(("Z", (k[i][2], 30.0), (k[i][2] + 400.0, 430.0)))
    assert _oy(cizgiler, k) is None


# ---------------------------------------------------------------- A7 (source type)
def test_open_polyline_faces_keep_their_type_and_segment():
    from pafta.kat import _serit_iliskileri
    doc = ezdxf.new()
    msp = doc.modelspace()
    # the second segment of each open polyline is a wall face
    a = msp.add_lwpolyline([(0, -200), (0, 0), (500, 0)], dxfattribs={"layer": "W"})
    b = msp.add_lwpolyline([(-50, 25), (0, 25), (500, 25)], dxfattribs={"layer": "W"})
    s = acik_perde_seritleri(doc, 1.0, ["W"], [_KUTU])
    assert len(s) == 1
    iliski = {r["cocuk_handle"]: r for r in _serit_iliskileri(s[0], doc)}
    assert {r["entity_turu"] for r in iliski.values()} == {"LWPOLYLINE"}
    assert {r["temsil"] for r in iliski.values()} == {"ACIK_CIZGI_CIFTI"}
    assert iliski[a.dxf.handle]["segment_indeksi"] == 1 and iliski[b.dxf.handle]["segment_indeksi"] == 1


def test_line_faces_stay_lines():
    from pafta.kat import _serit_iliskileri
    doc, k = _belge([((0, 0), (500, 0)), ((0, 25), (500, 25))], [_KUTU])
    s = acik_perde_seritleri(doc, 1.0, ["W"], k)
    assert {r["entity_turu"] for r in _serit_iliskileri(s[0], doc)} == {"LINE"}


# ---------------------------------------------------------------- A4 (plan-local drawing kind)
def _karma_pafta(c, *, mimari_etiketli=False):
    """A labelled formwork plan (left) beside an architectural floor plan (right, x + 4000)."""
    from testler.test_nihai_motor_kurallari import _kalip_plani
    _kalip_plani(c)
    c.yazi("1. KAT KALIP PLANI 1/50", 300, -200, "BASLIK", boy=40)
    dx = 4000
    for i in range(4):
        for j in range(2):
            c.kutu(dx + i * 600, j * 500, 30, 30, "KOLON")
    # an open face pair on the column layer between two columns of the architectural plan
    c.cizgi((dx + 30, 0), (dx + 600, 0), "KOLON")
    c.cizgi((dx + 30, 25), (dx + 600, 25), "KOLON")
    for n, ad in enumerate(("SALON", "MUTFAK", "BANYO", "YATAK ODASI", "ANTRE")):
        c.yazi(ad, dx + 100 + n * 350, 250, "MAHAL", boy=15)
    c.yazi("ZEMIN KAT PLANI 1/50", dx + 300, -200, "BASLIK", boy=40)
    if mimari_etiketli:
        c.yazi("P1 (25/570)", dx + 200, 40, "KOLON_YAZI")


def test_architectural_region_of_a_mixed_sheet_is_uncertain_and_the_formwork_plan_is_kept(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _karma_pafta(c)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    kodlar = {b["kod"] for b in rapor["bulgular"]}
    assert {"CIZIM_TURU_KARISIK", "YEREL_MIMARI_PLAN_BAGLAMI"} <= kodlar
    sol = [e for e in rapor["dikey_elemanlar"] if e["merkez"][0] < 3000]
    sag = [e for e in rapor["dikey_elemanlar"] if e["merkez"][0] > 3000]
    assert len(sol) == 8 and all(e["sinif"] == "KOLON" for e in sol)
    assert len(sag) >= 8
    assert all(e["sinif"] == "BELIRSIZ" and e.get("baglam_durumu") == "YEREL_MIMARI_PLAN" for e in sag)
    # nothing removed: the previous class is kept on the record
    assert {e["mimari_baglam_oncesi_sinif"] for e in sag} >= {"KOLON"}
    # the formwork plan's labelled beams stay reliable
    assert rapor["guvenilir_kiris_sayisi"] == 6


def test_without_room_names_the_second_plan_keeps_its_classes(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _karma_pafta(c)
    for e in list(c.msp.query("TEXT")):
        if e.dxf.layer == "MAHAL":
            c.msp.delete_entity(e)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert "YEREL_MIMARI_PLAN_BAGLAMI" not in {b["kod"] for b in rapor["bulgular"]}
    assert not [e for e in rapor["dikey_elemanlar"] if e.get("baglam_durumu") == "YEREL_MIMARI_PLAN"]


# ---------------------------------------------------------------- A6 (contact is at the outline's boundary)
def _kutular_ve_cizgiler(c, uc, derinlik=0.0):
    """Six 80 x 30 rectangles on W; four lines of layer X end at each, from its four sides.

    ``uc="sinir"``: the ends are on the rectangle's sides; ``"ic"``: the same
    lines run on to the rectangle's centre (a window box nothing stands at).
    """
    for n in range(6):
        x = n * 400
        c.kutu(x, 0, 80, 30, "W")
        mx, my = x + 40, 15.0
        for (sx, sy), (dx, dy) in (((mx, 0), (0, -1)), ((mx, 30), (0, 1)),
                                   ((x, my), (-1, 0)), ((x + 80, my), (1, 0))):
            if uc == "sinir":
                bas = (sx, sy)
            elif uc == "sig":      # ends a little inside the side it comes from
                bas = (sx - dx * derinlik, sy - dy * derinlik)
            elif uc == "gecen":    # comes in through the opposite side and stops on this side
                bas, son = (sx, sy), (sx - dx * 300, sy - dy * 300)
                c.cizgi(bas, son, "X")
                continue
            else:
                bas = (mx, my)
            c.cizgi(bas, (sx + 150 * dx, sy + 150 * dy), "X")


def _kolon_oyu(tmp_path, uc, derinlik_tol=0.0):
    from pafta.katman_geometri import kolon_katmani_geometriden
    with KatPaftasi(_Cizim(1.0, 0.0, (0.0, 0.0)).kaydet(tmp_path / "bos.dxf"), birim_zorla="cm") as p:
        tol = p.ayar.tol_uc
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kutular_ve_cizgiler(c, uc, derinlik_tol * tol)
    yol = c.kaydet(tmp_path / f"{uc}.dxf")
    with KatPaftasi(yol, kapsam_onayli=True, birim_zorla="cm") as pafta:
        return kolon_katmani_geometriden(pafta.doc, pafta.msp, pafta.ayar)


def test_a_line_crossing_the_rectangle_to_its_far_side_does_not_vote(tmp_path):
    assert _kolon_oyu(tmp_path, "gecen") is None


def test_an_end_two_tolerances_inside_the_side_does_not_vote(tmp_path):
    assert _kolon_oyu(tmp_path, "sig", derinlik_tol=2.0) is None


def test_lines_ending_inside_rectangles_do_not_vote_for_a_column_layer(tmp_path):
    assert _kolon_oyu(tmp_path, "ic") is None


def test_lines_ending_on_the_rectangle_boundary_vote_for_its_layer(tmp_path):
    sonuc = _kolon_oyu(tmp_path, "sinir")
    assert sonuc is not None and sonuc[0] == ["W"] and sonuc[1] == 6


# ---------------------------------------------------------------- A9 (axis balloon vote)
def _balonlar(c, dagilim):
    """Labelled balloons; each sends one radial line on the layer it is given."""
    n = 0
    for katman, adet in dagilim:
        for _ in range(adet):
            x = n * 300.0
            c.daire(x, 2000.0, 30, "BALON")
            c.yazi("ABCDEFGHIJKLMN"[n], x - 8, 1990.0, "BALON_YAZI", boy=20)
            c.cizgi((x, 1970.0), (x, 1000.0), katman)
            n += 1


@pytest.mark.parametrize("dagilim, durum", [
    ((("L1", 6), ("L2", 4)), "ONERI"),        # 60 %: taken, rivals visible
    ((("L1", 5), ("L2", 4)), "CELISKILI"),    # 55 %: no layer
])
def test_balloon_vote_share(dagilim, durum):
    from pafta.aks_etiket import aks_katmani_onerisi
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _balonlar(c, dagilim)
    oneri = aks_katmani_onerisi(c.doc)
    assert oneri.durum == durum
    assert dict(oneri.dagilim) == dict(dagilim)


@pytest.mark.parametrize("dagilim, kod, seviye", [
    ((("L1", 6), ("L2", 4)), "AKS_KATMANI_BALONLARDAN", "UYARI"),
    ((("L1", 6),), "AKS_KATMANI_BALONLARDAN", "BILGI"),
    ((("L1", 5), ("L2", 4)), "AKS_KATMANI_BALON_CELISKILI", "UYARI"),
])
def test_balloon_vote_is_reported_with_its_rivals(tmp_path, dagilim, kod, seviye):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _plan(c, kiris_rengi=2)
    _balonlar(c, dagilim)
    with KatPaftasi(c.kaydet(tmp_path / "a.dxf"), kapsam_onayli=True, birim_zorla="cm") as pafta:
        pafta.temizle(str(tmp_path / "o.dxf"))
        rapor = pafta.aks_uret(str(tmp_path / "a_o.dxf")).to_dict()
    bulgu = [b for b in rapor["bulgular"] if b["kod"] == kod]
    assert len(bulgu) == 1 and bulgu[0]["siddet"] == seviye
    if kod == "AKS_KATMANI_BALON_CELISKILI":
        assert rapor["katmanlar"].get("AKS") in (None, [])
        assert "AKS_KATMANI_BALONLARDAN" not in {b["kod"] for b in rapor["bulgular"]}
