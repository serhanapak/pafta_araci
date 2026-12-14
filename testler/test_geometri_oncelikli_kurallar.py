"""Label-free rules of the geometry-first engine (2026-12-14/15 final pass).

Each rule is checked under the similarity transforms of
``test_nihai_motor_kurallari`` (identity, far translation, 90° rotation,
metre units) and with a guard case where the rule must not fire.

* Pen-layer drawings: the column layer is the layer of section-size outlines
  that lines of another layer end on (P001: window rectangles outnumbered the
  columns on another pen layer and won the old size-only vote); the axis layer
  is never taken as a column or beam layer (P001: source axes 26 -> 0).
* Walls drawn on a second beam layer with the column pen (P016/P026/G13).
* A named axis layer empty in the analysed region does not block the balloon vote.
* No axis is estimated from the uncertain candidates of an architectural plan.
"""
from __future__ import annotations

import pytest

from pafta.kat import KatPaftasi
from testler.test_nihai_motor_kurallari import DONUSUMLER, _Cizim, _mimari_yazilar, _kalip_plani


def _kos(yol, cikis, birim, **kw):
    with KatPaftasi(yol, kapsam_onayli=kw.pop("kapsam_onayli", True), birim_zorla=birim, **kw) as pafta:
        rapor = pafta.temizle(str(cikis)).to_dict()
        aks = pafta.aks_uret(str(cikis) + "_aks.dxf", tahmini_aks_uret=True)
        return rapor, aks


def _kodlar(rapor):
    return {b["kod"] for b in rapor["bulgular"]}


# ---------------------------------------------------------------- pen layers, no labels
def _kalem_plani(c, *, pencere=True, renkli=True):
    """4 x 2 columns on PENC4, beams on PENC3, 12 window boxes on PENC3, axes on PEND2."""
    for i in range(4):
        for j in range(2):
            c.kutu(i * 600, j * 500, 30, 30, "PENC4")
    for j in range(2):
        for i in range(3):
            x0, x1, y = i * 600 + 30, (i + 1) * 600, j * 500
            c.cizgi((x0, y), (x1, y), "PENC3")
            c.cizgi((x0, y + 30), (x1, y + 30), "PENC3")
    if pencere:
        # Section-size rectangles nothing ends on: more of them than columns.
        for n in range(12):
            c.kutu(80 + n * 150, 250, 100, 30, "PENC3")
    for i, ad in enumerate("ABCD"):
        x = i * 600 + 15
        c.cizgi((x, -100), (x, 700), "PEND2")
        c.cizgi((x, 700), (x, 760), "PEND2")
        c.daire(x, 790, 30, "PENC5")
        c.yazi(ad, x - 8, 780, "PENC1", boy=20)
    for j, ad in enumerate("12"):
        y = j * 500 + 15
        # drawn column to column, as on P001: every piece ends in a column
        c.cizgi((-100, y), (15, y), "PEND2")
        for i in range(3):
            c.cizgi((i * 600 + 15, y), ((i + 1) * 600 + 15, y), "PEND2")
        c.cizgi((1815, y), (2000, y), "PEND2")
        c.cizgi((-160, y), (-100, y), "PEND2")
        c.daire(-190, y, 30, "PENC5")
        c.yazi(ad, -198, y - 10, "PENC1", boy=20)
    if renkli:
        # Pen layers plot with their own colour (Sta4CAD PENCn): the beam pen
        # is not the column pen.
        for e in c.msp:
            if e.dxf.layer.startswith("PENC"):
                e.dxf.color = int(e.dxf.layer[4:])


@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_pen_layer_roles_come_from_touching_lines_not_from_outline_count(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, oteleme)
    _kalem_plani(c)
    rapor, aks = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", birim)
    assert rapor["katmanlar"]["KOLON"] == ["PENC4"]
    assert rapor["katmanlar"]["KIRIS"] == ["PENC3"]
    assert rapor["dikey_sinif_sayilari"]["KOLON"] == 8
    assert rapor["guvenilir_kiris_sayisi"] == 6
    # The axis layer stays the axis layer.
    assert len(aks.kaynak_akslar) == 6
    assert {"KOLON_KATMANI_GEOMETRIDEN", "KIRIS_KATMANI_GEOMETRIDEN"} <= _kodlar(rapor)


def test_outlines_nothing_ends_on_name_no_column_layer(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    for n in range(12):
        c.kutu(80 + n * 150, 250, 100, 30, "PENC3")
    for n in range(6):
        c.cizgi((n * 300, 900), (n * 300 + 250, 900), "PENC2")
    rapor, _aks = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert "KOLON_KATMANI_GEOMETRIDEN" not in _kodlar(rapor)
    assert rapor["katmanlar"]["KOLON"] == []


# ---------------------------------------------------------------- walls on a beam layer with the column pen
def _kalem_perde_plani(c, *, perde_kalemi):
    renk, kalinlik = perde_kalemi
    for i in range(4):
        for j in range(3):
            c.kutu(i * 600, j * 500, 30, 30, "COLUMN4")
    for e in c.msp.query("LWPOLYLINE"):
        e.dxf.color, e.dxf.lineweight = 3, 50
    # beams: rows 0 and 1, thin pen
    for j in range(2):
        for i in range(3):
            x0, x1, y = i * 600 + 30, (i + 1) * 600, j * 500
            for yy in (y, y + 30):
                c.cizgi((x0, yy), (x1, yy), "BEAM3")
    # walls: row 2, on the second beam layer
    for i in range(3):
        x0, x1, y = i * 600 + 30, (i + 1) * 600, 1000
        for yy in (y, y + 30):
            c.cizgi((x0, yy), (x1, yy), "BEAM4")
    for e in c.msp.query("LINE"):
        if e.dxf.layer == "BEAM3":
            e.dxf.color, e.dxf.lineweight = 2, 30
        elif e.dxf.layer == "BEAM4":
            e.dxf.color, e.dxf.lineweight = renk, kalinlik


@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_wall_pairs_on_a_beam_layer_drawn_with_the_column_pen_are_walls(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, oteleme)
    _kalem_perde_plani(c, perde_kalemi=(3, 50))
    rapor, _aks = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", birim)
    assert "PERDE_KIRIS_KATMANINDA_KESIT_KALEMI" in _kodlar(rapor)
    perdeler = [e for e in rapor["dikey_elemanlar"] if e.get("katman") == "BEAM4"]
    assert len(perdeler) == 3 and all(e["sinif"] == "PERDE_ADAYI" for e in perdeler)
    # A wall is not also a beam.
    assert rapor["kiris_sayisi"] == 6
    assert rapor["dikey_sinif_sayilari"]["KOLON"] == 12


def test_second_beam_layer_with_the_beam_pen_stays_beams(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalem_perde_plani(c, perde_kalemi=(2, 30))
    rapor, _aks = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert "PERDE_KIRIS_KATMANINDA_KESIT_KALEMI" not in _kodlar(rapor)
    assert not [e for e in rapor["dikey_elemanlar"] if e.get("katman") == "BEAM4"]
    assert rapor["kiris_sayisi"] == 9


# ---------------------------------------------------------------- named axis layer empty in the region
def test_named_axis_layer_empty_in_the_region_does_not_block_the_balloon_vote(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c)
    c.cizgi((50000, 50000), (51000, 50000), "AKS")   # named axis layer, far outside the region
    for i, ad in enumerate("ABCD"):
        x = i * 600 + 15
        c.cizgi((x, -100), (x, 760), "PEND2")
        c.daire(x, 790, 30, "BALON")
        c.yazi(ad, x - 8, 780, "AKS_YAZI", boy=20)
    for j, ad in enumerate("12"):
        y = j * 500 + 15
        c.cizgi((-160, y), (2000, y), "PEND2")
        c.daire(-190, y, 30, "BALON")
        c.yazi(ad, -198, y - 10, "AKS_YAZI", boy=20)
    _rapor, aks = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm",
                       analiz_bolgesi=(-400, -300, 2100, 900), kapsam_onayli=False)
    assert sorted(a["etiket"] for a in aks.kaynak_akslar if a.get("etiket")) == ["1", "2", "A", "B", "C", "D"]


# ---------------------------------------------------------------- architectural plan: no estimated axes
def test_no_axis_is_estimated_from_an_architectural_plan(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c, etiketler=False, kolon_etiketi=False)
    _mimari_yazilar(c)
    rapor, aks = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert "KAPSAM_MIMARI_PLAN" in _kodlar(rapor)
    assert aks.tahmini_akslar == []
    assert any(b.kod == "AKS_TAHMIN_MIMARI_PLAN" for b in aks.bulgular)


def test_structural_plan_without_axes_still_gets_estimated_axes(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c)
    _rapor, aks = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert aks.tahmini_akslar


# ---------------------------------------------------------------- open face pairs on the column layer, no labels
def _kolon_katmani_perde_plani(c, *, boy=570, dayali=True, tek_cizgi=False):
    _kalip_plani(c, etiketler=False, kolon_etiketi=False)
    for i in range(4):
        c.kutu(i * 600, 1000, 30, 30, "KOLON")
    for i in range(3):
        x0 = i * 600 + 30 if dayali else i * 600 + 130
        x1 = x0 + (boy if dayali else 300)
        if tek_cizgi:
            c.msp.add_lwpolyline([c.p(x0, 1000), c.p(x1, 1000), c.p(x1, 1030), c.p(x0, 1030)],
                                 dxfattribs={"layer": "KOLON"})
        else:
            c.cizgi((x0, 1000), (x1, 1000), "KOLON")
            c.cizgi((x0, 1030), (x1, 1030), "KOLON")


def _kolon_katmani_perdeleri(rapor):
    return [e for e in rapor["dikey_elemanlar"]
            if e.get("katman") == "KOLON" and e["sinif"] == "PERDE_ADAYI"]


@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_untagged_face_pairs_on_the_column_layer_are_walls(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, oteleme)
    _kolon_katmani_perde_plani(c)
    rapor, _aks = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", birim)
    assert len(_kolon_katmani_perdeleri(rapor)) == 3
    assert "PERDE_KOLON_KATMANINDA_CIZGI_CIFTI" in _kodlar(rapor)
    assert rapor["dikey_sinif_sayilari"]["KOLON"] == 12


@pytest.mark.parametrize("kw", [{"boy": 150}, {"dayali": False}, {"tek_cizgi": True}],
                         ids=["oran_perde_degil", "dusey_elemana_dayanmiyor", "tek_acik_cizgi"])
def test_column_layer_pairs_that_are_not_walls_stay_out(tmp_path, kw):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kolon_katmani_perde_plani(c, **kw)
    rapor, _aks = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert _kolon_katmani_perdeleri(rapor) == []
    assert "PERDE_KOLON_KATMANINDA_CIZGI_CIFTI" not in _kodlar(rapor)
