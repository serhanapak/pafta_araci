"""Physical centimetre fixtures. All expectations refer to the untransformed drawing."""
import itertools
import math

import ezdxf
import pytest

from pafta.birim import Ayar
from pafta.kiris import _parcalari_ve_ciftleri_bul, kirisleri_isle
from tools.kiris_altin_kayit import EK_GIRDILER


def _karar(lines, unit, degrees, shift, mirror, kind):
    factor = {"mm": 10, "cm": 1, "m": .01}[unit]
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))

    def wcs(x, y):
        if mirror:
            x = -x
        return factor * (shift + x*c - y*s), factor * (x*s + y*c - shift)

    doc = ezdxf.new()
    msp = doc.modelspace()
    attrs = {"layer": "KIRIS"}
    sources = set()
    for line in lines:
        points = [wcs(*p) for p in line]
        if kind == "LINE":
            item = msp.add_line(*points, dxfattribs=attrs)
        elif kind == "POLYLINE":
            item = msp.add_polyline2d(points, dxfattribs=attrs)
        else:
            item = msp.add_lwpolyline(points, dxfattribs=attrs)
        sources.add(item.dxf.handle)
    result = kirisleri_isle(doc, msp, ["KIRIS"], [], Ayar.olustur(unit), duzelt=False)
    g, b = result.guvenilir_adaylar, result.belirsiz_adaylar
    assert {h for row in g + b for h in row["kaynak_handle"]} == sources
    return len(g), len(b), len(result.tek_cizgiler)


def test_inclusive_pair_boundaries_and_both_sides():
    # (200 - 40)/200 = 4/5. For the two angular cases the limiting
    # quantity is respectively the relative angle and the 1 cm end rise.
    for delta in (-.00001, 0, .00001):
        angle = math.radians(.25 + delta)
        rise = 1 + delta
        cases = [
            (((0, 0), (200, 0)), ((40+delta, 50), (240+delta, 50))),
            (((0, 0), (100, 0)), ((0, 30), (100*math.cos(angle), 30+100*math.sin(angle)))),
            (((0, 0), (500, 0)), ((0, 30), (math.sqrt(500**2-rise**2), 30+rise))),
        ]
        for a, b in cases:
            for args in (("cm", 0, 0, False, "LINE"), ("mm", 2, 0, False, "POLYLINE"),
                         ("m", 45, 3.1e6, True, "LWPOLYLINE"), ("mm", 179.75, 1e6, True, "LINE")):
                expected = (1, 0, 0) if delta <= 0 else (0, 2, 2)
                assert _karar([a, b], *args) == expected
                assert _karar([b[::-1], a], *args) == expected


def test_one_sided_end_spread_cannot_confirm_a_pair():
    # 0.95 cm across the short face but 500 * .95 / hypot(450, .95) > 1
    # across the other. No reinforcement by an arbitrary input order.
    lines = [((0, 0), (500, 0)), ((0, 60), (450, 60.95))]
    for a, b in itertools.permutations(lines):
        for i, j in itertools.product((1, -1), repeat=2):
            assert _karar([a[::i], b[::j]], "cm", 30, 1e6, True, "LINE") == (0, 2, 2)


def test_partial_labelled_span_is_measured_on_the_long_rail_in_both_orders():
    args, kwargs, _ = EK_GIRDILER["ortak_ray_esin_iliskisi_yok"]()
    lines, handles, settings, centres = args
    for order in itertools.permutations(range(3)):
        axes, sources = _parcalari_ve_ciftleri_bul(
            [lines[k] for k in order], [handles[k] for k in order], settings, centres, **kwargs)[:2]
        assert list(map(set, sources)) == [{"A", "B"}]
        assert sorted(p[0] for p in axes[0]) == pytest.approx([0, 100*math.cos(math.radians(.2))])


def test_distant_unrelated_object_cannot_widen_a_local_pair():
    lines = [((0, 0), (500, 0)), ((0, 80.001), (500, 80.001)),
             ((1e12, 0), (1e12, 500))]
    assert not _parcalari_ve_ciftleri_bul(lines, ["A", "B", "C"], Ayar.olustur("cm"), [])[0]


def test_shared_rail_cannot_choose_by_file_order():
    # Two labelled spans both cover the same part of the common rail.
    # No unique allocation exists. Reversing order must not pick a winner.
    lines = [((0, 0), (590, 0)), ((15, 20), (565, 20)), ((15, 55), (590, 55))]
    labels = [dict(identity=str(y), wcs=(220, y), layer="B", height=8, section_width_ham=w)
              for y, w in [(10, 20), (37.5, 35)]]
    for order in itertools.permutations(range(3)):
        axes = _parcalari_ve_ciftleri_bul(
            [lines[k] for k in order], [["ABC"[k]] for k in order], Ayar.olustur("cm"), [],
            cizgi_katmanlari=["B"]*3, kaynak_kiris_etiketleri=labels)[0]
        assert not axes


def test_duplicate_observations_do_not_choose_the_width_by_file_order():
    # The same duplicate class at y=0 and y=.1 has mean .05, so the
    # opposite face at y=10 is only 9.95 cm away.
    for order in itertools.permutations([((0, 0), (500, 0)), ((500, .1), (0, .1)), ((0, 10), (500, 10))]):
        assert _karar(order, "mm", 30, 1e6, False, "LINE") == (0, 2, 2)
