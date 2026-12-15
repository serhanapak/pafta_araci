"""Arms of straight outlines that are not exact rectangles, and the class they point to.

The outlines are the shapes measured on real sheets (dimensions only): corner walls with a
return, shaft-like U sections with thin walls, outlines with a corner a millimetre off.
``kollu_kesit_sinifla`` is not wired into the engine; these tests fix its decision table.
"""
import math

import pytest

from pafta.geometri import KOL_SAPMA_PAYI, kutularin_birlesim_alani, ortogonal_kollar
from pafta.perde import kollu_kesit_sinifla

L_PERDE = [(0, 255), (0, 0), (85, 0), (85, 30), (30, 30), (30, 255)]          # 30 x 255 + 30 x 85
U_BACA = [(0, 85), (0, 0), (70, 0), (70, 85), (51, 85), (51, 14), (19, 14), (19, 85)]
L_KAYMIS = [(0, 15.1), (0, 0), (71, 0), (71, 86), (31, 86), (31, 15.0)]       # one corner 1 mm off


def _kollar(noktalar, **kw):
    olcum = ortogonal_kollar(noktalar, **kw)
    return None if olcum is None else [tuple(round(v, 6) for v in kol) for kol in olcum["kollar"]]


def _donustur(noktalar, aci, oteleme=(0.0, 0.0), ayna=False):
    c, s = math.cos(aci), math.sin(aci)
    sonuc = []
    for x, y in noktalar:
        if ayna:
            x = -x
        sonuc.append((oteleme[0] + x * c - y * s, oteleme[1] + x * s + y * c))
    return sonuc


def test_a_rectangle_has_one_arm_and_an_l_two():
    assert _kollar([(0, 0), (30, 0), (30, 60), (0, 60)]) == [(30.0, 60.0)]
    assert _kollar(L_PERDE) == [(30.0, 255.0), (30.0, 85.0)]


def test_arms_overlap_at_the_corner_and_are_measured_to_the_outer_face():
    olcum = ortogonal_kollar(L_PERDE)
    assert olcum["alan"] == pytest.approx(30 * 255 + 55 * 30)
    assert kutularin_birlesim_alani(olcum["kutular"]) == pytest.approx(olcum["alan"])
    assert olcum["kutu"] == (85.0, 255.0)


def test_u_t_and_a_web_between_end_thickenings():
    assert _kollar(U_BACA) == [(14.0, 70.0), (19.0, 85.0), (19.0, 85.0)]
    assert _kollar([(0, 0), (100, 0), (100, 20), (65, 20), (65, 80), (35, 80), (35, 20), (0, 20)]) == [
        (20.0, 100.0), (30.0, 80.0)]
    baslikli = [(0, 0), (40, 0), (40, 10), (440, 10), (440, 0), (480, 0), (480, 40), (440, 40),
                (440, 30), (40, 30), (40, 40), (0, 40)]
    assert _kollar(baslikli) == [(20.0, 480.0), (40.0, 40.0), (40.0, 40.0)]


@pytest.mark.parametrize("aci", [0.0, 0.3, math.pi / 4, 1.0, 2.2, -0.7])
@pytest.mark.parametrize("ayna", [False, True])
def test_the_measurement_does_not_depend_on_position_rotation_mirror_start_or_winding(aci, ayna):
    donmus = _donustur(L_PERDE, aci, (370000.0, -42000.0), ayna)
    for kaydir in range(len(donmus)):
        halka = donmus[kaydir:] + donmus[:kaydir]
        for sira in (halka, halka[::-1]):
            olcum = ortogonal_kollar(sira)
            assert [tuple(round(v, 5) for v in kol) for kol in olcum["kollar"]] == [(30.0, 255.0), (30.0, 85.0)]
            assert olcum["sapma"] < 1e-6


def test_a_slip_of_the_pointer_is_measured_and_reported_as_the_deviation():
    olcum = ortogonal_kollar(L_KAYMIS)
    (t1, l1), (t2, l2) = olcum["kollar"]
    assert 0.04 < olcum["sapma"] < 0.06                       # the 1 mm slip, split over two lines
    assert abs(t1 - 15.0) <= 2 * olcum["sapma"] and abs(l1 - 71.0) <= 2 * olcum["sapma"]
    assert abs(t2 - 40.0) <= 2 * olcum["sapma"] and abs(l2 - 86.0) <= 2 * olcum["sapma"]


def test_the_allowance_is_relative_to_the_outline_not_to_the_drawing_unit():
    for olcek in (1.0, 0.0002, 10.0, 1000.0):                 # cm, paper metres at 1/50, mm, ...
        olcum = ortogonal_kollar([(x * olcek, y * olcek) for x, y in L_KAYMIS])
        assert olcum is not None and olcum["sapma"] / olcek == pytest.approx(0.045, abs=0.01)


def test_a_slope_is_not_a_slip():
    assert ortogonal_kollar([(0, 0), (30, 0), (33, 60), (0, 60)]) is None        # trapezoid
    assert ortogonal_kollar([(0, 0), (30, 0), (0, 60)]) is None                  # triangle
    # A skew just above the allowance: 30 x 60, the top pushed 1 cm sideways (0.95 degrees).
    assert ortogonal_kollar([(0, 0), (30, 0), (31, 60), (1, 60)]) is None
    # Many small steps that add up to a slope are not one edge line either.
    adim = [(0, 0), (30, 0)] + [(30 + 0.15 * i, 6 * i) for i in range(1, 11)] + [(0, 60)]
    assert ortogonal_kollar(adim) is None
    assert KOL_SAPMA_PAYI == 0.01


def test_outlines_that_are_not_simple_or_not_measurable_are_refused():
    anahtar_deligi = [(0, 100), (0, 0), (60, 0), (60, 100), (14, 100), (14, 86), (46, 86), (46, 14),
                      (14, 14), (14, 100)]                    # a box drawn with a slit: edges touch
    assert ortogonal_kollar(anahtar_deligi) is None
    assert ortogonal_kollar([(0, 0), (1, 0), (1, float("nan")), (0, 1)]) is None
    assert ortogonal_kollar([(0, 0), (1, 0), (1, 1)]) is None
    testere = [(0, 0)] + [p for i in range(40) for p in ((i + 1, i % 2), (i + 1, (i + 1) % 2))] + [(40, 50), (0, 50)]
    assert len(testere) > 64 and ortogonal_kollar(testere) is None


def test_union_area_counts_overlaps_once():
    assert kutularin_birlesim_alani([(0, 0, 30, 255), (0, 0, 85, 30)]) == pytest.approx(9300.0)
    assert kutularin_birlesim_alani([]) == 0.0
    assert kutularin_birlesim_alani([(0, 0, 1, 1), (2, 2, 3, 3), (0, 0, 1, 1)]) == pytest.approx(2.0)


def _sinif(noktalar):
    sinif, kod, kanit = kollu_kesit_sinifla(ortogonal_kollar(noktalar))
    return sinif, kod, kanit


def test_a_wall_with_a_return_is_a_wall_candidate():
    sinif, kod, kanit = _sinif(L_PERDE)
    assert (sinif, kod) == ("PERDE_ADAYI", "KOLLU_KESIT_PERDE_KOLU")
    assert [kol["perde_kolu"] for kol in kanit["kollar"]] == [True, False]      # 8.5 and 2.83
    assert kanit["perde_kolu_alan_payi"] == pytest.approx(7650 / 9300)


def test_thin_walled_shaft_sections_stay_open():
    # Arms of ratio 5 and 4.5: no wall arm under TBDY (at least 6), but not compact either.
    assert _sinif(U_BACA)[:2] == ("BELIRSIZ", "KOLLU_KESIT_EK_KANIT_GEREKLI")
    assert _sinif(L_KAYMIS)[:2] == ("BELIRSIZ", "KOLLU_KESIT_EK_KANIT_GEREKLI")


def test_an_l_with_compact_arms_is_a_column_candidate():
    assert _sinif([(0, 0), (60, 0), (60, 30), (30, 30), (30, 60), (0, 60)])[:2] == (
        "KOLON", "KOLLU_KESIT_KOLLAR_KISA")


def test_a_slender_fin_on_a_compact_body_is_neither():
    # 50 x 50 with a 2 x 20 fin: the fin's maximal rectangle is 2 x 70 (ratio 35) but it is
    # 5 % of the section, so no wall; and a slender arm exists, so no column either.
    kanatli = [(0, 0), (70, 0), (70, 2), (50, 2), (50, 50), (0, 50)]
    sinif, kod, kanit = _sinif(kanatli)
    assert (sinif, kod) == ("BELIRSIZ", "KOLLU_KESIT_EK_KANIT_GEREKLI")
    assert kanit["perde_kolu_alan_payi"] < 0.1


def test_a_core_with_three_wall_arms_and_a_web_between_thickenings_are_wall_candidates():
    cekirdek = [(0, 0), (300, 0), (300, 250), (275, 250), (275, 25), (25, 25), (25, 250), (0, 250)]
    sinif, _, kanit = _sinif(cekirdek)
    assert sinif == "PERDE_ADAYI" and kanit["perde_kolu_alan_payi"] == pytest.approx(1.0)
    baslikli = [(0, 0), (40, 0), (40, 10), (440, 10), (440, 0), (480, 0), (480, 40), (440, 40),
                (440, 30), (40, 30), (40, 40), (0, 40)]
    assert _sinif(baslikli)[0] == "PERDE_ADAYI"


def test_a_rectangle_within_the_deviation_follows_the_rectangle_rule():
    assert _sinif([(0, 0), (25.1, 0.05), (25.0, 211.2), (0, 211.2)])[0] == "PERDE_ADAYI"   # 8.4
    assert _sinif([(0, 0), (30.05, 0), (30, 60), (0, 60)])[0] == "KOLON"                   # 2.0
    assert _sinif([(0, 0), (30.05, 0), (30, 120), (0, 120)])[0] == "BELIRSIZ"              # 4.0


def test_the_deviation_can_only_withhold_a_class():
    # 30 x 180.1 is a wall by 0.1 cm; with a 1 mm slip in the outline that is not certain.
    assert _sinif([(0, 0), (30, 0), (30, 180.1), (0, 180.1)])[0] == "PERDE_ADAYI"
    assert _sinif([(0, 0), (30.1, 0), (30, 180.1), (0, 180.1)])[0] == "BELIRSIZ"
    # 30 x 89.9 is compact by 0.1 cm; the same slip leaves it open.
    assert _sinif([(0, 0), (30, 0), (30, 89.9), (0, 89.9)])[0] == "KOLON"
    assert _sinif([(0, 0), (30.1, 0), (30, 89.9), (0, 89.9)])[0] == "BELIRSIZ"
