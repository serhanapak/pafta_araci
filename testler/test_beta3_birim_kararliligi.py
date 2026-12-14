"""A8: the same physical plan in m, cm and mm, far from the origin and turned, gives the same answer.

One plan exercises every geometry-first rule of the 2026-12-14 pass:
columns, beams with their own pen, wall-shaped and short pairs with the
column pen (competing hypothesis), open wall pairs on the column layer, a
slightly tilted face (two-end thickness) and exact copies of faces. The
result is compared in physical terms: classes, confidences, hypotheses and
measured sizes in cm. No tolerance is loosened: sizes must agree to 1e-6 cm.
"""
from __future__ import annotations

import pytest

from pafta.kat import KatPaftasi
from testler.test_nihai_motor_kurallari import _Cizim

# (raw units per cm, angle, offset in cm, unit)
DONUSUMLER = {
    "cm": (1.0, 0.0, (0.0, 0.0), "cm"),
    "m": (0.01, 0.0, (0.0, 0.0), "m"),
    "mm": (10.0, 0.0, (0.0, 0.0), "mm"),
    "cm_uzak": (1.0, 0.0, (2.5e6, -1.75e6), "cm"),
    "m_uzak": (0.01, 0.0, (2.5e6, -1.75e6), "m"),
    "mm_uzak": (10.0, 0.0, (2.5e6, -1.75e6), "mm"),
    "mm_donuk": (10.0, 90.0, (0.0, 0.0), "mm"),
    "m_egik": (0.01, 30.0, (1.0e5, 2.0e5), "m"),
}


def _plan(c):
    for i in range(5):
        for j in range(3):
            c.kutu(i * 600, j * 500, 30, 30, "KOLON")
    for j in range(3):
        for i in range(4):
            x0, x1, y = i * 600 + 30, (i + 1) * 600, j * 500
            lay = "KIRIS" if j < 2 else "KIRIS2"
            c.cizgi((x0, y), (x1, y), lay)
            c.cizgi((x0, y + 30), (x1, y + 30), lay)
    # a copy of one face
    c.cizgi((30, 0), (600, 0), "KIRIS")
    # short pairs (ratio 5) between close columns, column pen
    for j in range(2):
        c.kutu(3030, j * 500, 30, 30, "KOLON")
        c.cizgi((2430, j * 500 + 30), (2430, j * 500 + 30), "KIRIS2")
    # open wall pairs on the column layer, one face slightly tilted (0.1 cm over 570)
    for i in range(3):
        c.kutu(i * 600, 1500, 30, 30, "KOLON")
    c.cizgi((30, 1502), (600, 1502), "KOLON")
    c.cizgi((30, 1527), (600, 1527.1), "KOLON")
    c.cizgi((630, 1502), (1200, 1502), "KOLON")
    c.cizgi((630, 1527), (1200, 1527), "KOLON")
    # near miss: a pair whose end is 28 cm from a column, more than its
    # 25 cm thickness: no support in any orientation (the box of a turned
    # column reaches it, the column does not)
    c.kutu(3000, 2000, 30, 30, "KOLON")
    c.kutu(3000, 2600, 30, 30, "KOLON")
    c.cizgi((3005, 2058), (3575, 2058), "KOLON")
    c.cizgi((3005, 2083), (3575, 2083), "KOLON")
    for e in c.msp:
        if e.dxf.layer == "KIRIS":
            e.dxf.color = 2
        elif e.dxf.layer == "KIRIS2":
            e.dxf.color = 7


def _ozet(rapor, cm_per_ham):
    dikey = sorted((e["sinif"], round(e["kisa_kenar"] * cm_per_ham, 6), round(e["uzun_kenar"] * cm_per_ham, 6))
                   for e in rapor["dikey_elemanlar"] if e.get("kisa_kenar"))
    kiris = sorted((a.get("guven"),
                    tuple((a.get("kanitlar") or {}).get("rakip_hipotez", {}).get("hipotezler", ())))
                   for a in rapor["kiris_adaylari"])
    return {"katman": {k: sorted(v) for k, v in rapor["katmanlar"].items()},
            "dikey": dikey, "kiris": kiris,
            "guvenilir": rapor["guvenilir_kiris_sayisi"],
            "bulgu": sorted(b["kod"] for b in rapor["bulgular"]
                            if b["kod"].startswith(("KIRIS_PERDE", "PERDE_KOLON", "KOLON_KATMANI", "KIRIS_KATMANI")))}


def _kos(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, (oteleme[0] * olcek, oteleme[1] * olcek))
    _plan(c)
    with KatPaftasi(c.kaydet(tmp_path / f"{ad}.dxf"), kapsam_onayli=True, birim_zorla=birim) as p:
        return _ozet(p.temizle(str(tmp_path / f"{ad}_o.dxf")).to_dict(), 1.0 / olcek)


@pytest.fixture(scope="module")
def referans(tmp_path_factory):
    return _kos(tmp_path_factory.mktemp("ref"), "cm")


def test_reference_plan_exercises_the_rules(referans):
    assert referans["guvenilir"] > 0
    assert any(h for _g, h in referans["kiris"])
    assert any(s == "PERDE_ADAYI" for s, _a, _b in referans["dikey"])


@pytest.mark.parametrize("ad", sorted(set(DONUSUMLER) - {"cm"}))
def test_same_plan_in_another_unit_or_place_gives_the_same_answer(tmp_path, referans, ad):
    assert _kos(tmp_path, ad) == referans


# ---------------------------------------------------------------- thickness on a limit, far from the origin
def _serit_sayisi(kalinlik, aci, oteleme, olcek):
    import math

    import ezdxf

    from pafta.perde_serit import acik_perde_seritleri
    d = ezdxf.new()
    m = d.modelspace()
    c, s = math.cos(aci), math.sin(aci)

    def p(x, y):
        return ((x * c - y * s) * olcek + oteleme, (x * s + y * c) * olcek + oteleme)

    for y in (0.0, kalinlik):
        m.add_line(p(0, y), p(100, y), dxfattribs={"layer": "W"})
    kolon = [p(-20, -5), p(0, -5), p(0, kalinlik + 5), p(-20, kalinlik + 5)]
    return len(acik_perde_seritleri(d, 1.0 / olcek, ["W"], [kolon]))


@pytest.mark.parametrize("aci, oteleme, olcek", [
    (0.0, 0.0, 1.0), (0.55, 0.0, 1.0), (0.55, 1e9, 1.0), (0.55, 1e9, 0.01), (0.55, 1e9, 10.0)])
def test_a_thickness_drawn_on_the_lower_limit_survives_any_place_and_unit(aci, oteleme, olcek):
    """10 x 100 cm (Astra A8): the 10 cm limit holds in m, cm and mm at 1e9 and turned."""
    assert _serit_sayisi(10.0, aci, oteleme, olcek) == 1


@pytest.mark.parametrize("kalinlik", [9.99, 100.01])
def test_a_thickness_really_outside_the_limits_stays_outside(kalinlik):
    """The allowance is floating-point noise only: 0.01 cm outside a limit is outside everywhere."""
    for aci, oteleme, olcek in [(0.0, 0.0, 1.0), (0.55, 1e9, 0.01), (0.55, 1e9, 10.0)]:
        assert _serit_sayisi(kalinlik, aci, oteleme, olcek) == 0
