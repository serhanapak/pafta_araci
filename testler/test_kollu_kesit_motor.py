"""The engine reads L/T/U outlines and slipped rectangles by their arms (2026-12-15).

``kat._dikey_siniflandir`` used to leave every closed straight outline that is not an exact
rectangle as BELIRSIZ ("Kesit ölçüsü doğrulanamadı") unless a label and a detail heading
named its class. It now measures such an outline by its arms (``geometri.ortogonal_kollar``)
and reads a class candidate from them (``perde.kollu_kesit_sinifla``); a label or detail
heading that disagrees with that candidate leaves the element BELIRSIZ, as it does for a
rectangle. Geometry only: the layer name and the labels are not the evidence.
"""
import json
import math

import ezdxf
import pytest

from pafta.kat import KatPaftasi

L_PERDE = [(0, 0), (30, 0), (30, 255), (125, 255), (125, 285), (0, 285)]     # 30x285 + 30x125
L_KOLON = [(0, 0), (60, 0), (60, 30), (30, 30), (30, 60), (0, 60)]           # 30x60 + 30x60
U_BACA = [(0, 85), (0, 0), (70, 0), (70, 85), (51, 85), (51, 14), (19, 14), (19, 85)]
KAYMIS_DIKDORTGEN = [(0, 0), (25.1, 0.05), (25.0, 211.2), (0, 211.2)]        # 1 mm slip, 8.4


def _donustur(noktalar, aci_derece, oteleme=(500.0, 300.0), ayna=False):
    c, s = math.cos(math.radians(aci_derece)), math.sin(math.radians(aci_derece))
    sonuc = []
    for x, y in noktalar:
        if ayna:
            x = -x
        sonuc.append((oteleme[0] + x * c - y * s, oteleme[1] + x * s + y * c))
    return sonuc


def _koş(tmp_path, noktalar, metinler=(), bulge=None, ad="kollu", bolge=(-1000, -1000, 6000, 6000)):
    doc = ezdxf.new()
    for layer in ("COLUMN4", "COLUMN3", "DETAIL3"):
        doc.layers.add(layer)
    msp = doc.modelspace()
    if bulge is None:
        kontur = msp.add_lwpolyline(noktalar, close=True, dxfattribs={"layer": "COLUMN4"})
    else:
        kontur = msp.add_lwpolyline([(x, y, 0, 0, b) for (x, y), b in zip(noktalar, bulge)],
                                    format="xyseb", close=True, dxfattribs={"layer": "COLUMN4"})
    yazilar = []
    for metin, konum in metinler:
        t = msp.add_text(metin, dxfattribs={"layer": "DETAIL3" if "DETAY" in metin else "COLUMN3",
                                            "height": 10})
        t.dxf.insert = konum
        yazilar.append(t)
    kaynak = tmp_path / f"{ad}.dxf"
    doc.saveas(kaynak)
    rapor = KatPaftasi(
        kaynak, secimler={"KOLON": ["COLUMN4"]}, birim_zorla="cm",
        analiz_bolgesi=bolge,
    ).temizle(tmp_path / f"{ad}_sonuc.dxf")
    eleman = next(x for x in rapor.dikey_elemanlar if x["kaynak_handle"] == kontur.dxf.handle)
    return rapor, eleman, yazilar


def test_a_corner_wall_with_a_return_is_a_wall_candidate_by_its_arms(tmp_path):
    rapor, e, _ = _koş(tmp_path, L_PERDE)
    assert e["geometrik_sekil"] == "L"
    assert e["sinif"] == "PERDE_ADAYI" and e["sinif_guveni"] == "ADAY"
    kol = e["kol_olculeri"]
    assert kol["kod"] == "KOLLU_KESIT_PERDE_KOLU" and kol["kol_sayisi"] == 2
    assert sorted((round(k["kalinlik"], 6), round(k["uzunluk"], 6)) for k in kol["kollar"]) == [
        (30.0, 125.0), (30.0, 285.0)]
    assert kol["perde_kolu_alan_payi"] == pytest.approx(8550 / 11400)
    assert kol["geometrik_siniflandirma_esikleri"] == {"kol_sapma_payi": 0.01, "perde_kolu_alan_payi_esigi": 0.5,
                                       "uzun_kol_orani": 3.0}
    # The arm set is not one rectangle: the rectangle fields stay empty.
    assert e["kisa_kenar"] is None and e["uzun_kenar"] is None and e["fiziksel_olculer"] is None
    assert e["yonetmelik_uygunlugu"] == "DEGERLENDIRILMEDI"
    # Serialised with the report.
    disa = next(x for x in json.loads(rapor.to_json())["dikey_elemanlar"]
                if x["kaynak_handle"] == e["kaynak_handle"])
    assert disa["kol_olculeri"]["kod"] == "KOLLU_KESIT_PERDE_KOLU"


@pytest.mark.parametrize("aci, ayna", [(0, False), (37, False), (90, True), (213.5, True)])
def test_the_class_and_arms_do_not_depend_on_rotation_mirror_or_position(tmp_path, aci, ayna):
    _, e, _ = _koş(tmp_path, _donustur(L_PERDE, aci, ayna=ayna))
    assert e["sinif"] == "PERDE_ADAYI"
    assert sorted((round(k["kalinlik"], 6), round(k["uzunluk"], 6))
                  for k in e["kol_olculeri"]["kollar"]) == [(30.0, 125.0), (30.0, 285.0)]


def test_an_l_with_compact_arms_is_a_column_candidate(tmp_path):
    _, e, _ = _koş(tmp_path, L_KOLON)
    assert (e["sinif"], e["kol_olculeri"]["kod"]) == ("KOLON", "KOLLU_KESIT_KOLLAR_KISA")


def test_a_thin_walled_shaft_section_stays_open(tmp_path):
    _, e, _ = _koş(tmp_path, U_BACA)
    assert e["geometrik_sekil"] == "U"
    assert (e["sinif"], e["kol_olculeri"]["kod"]) == ("BELIRSIZ", "KOLLU_KESIT_EK_KANIT_GEREKLI")


def test_a_rectangle_drawn_with_a_slip_follows_the_rectangle_rule(tmp_path):
    _, e, _ = _koş(tmp_path, KAYMIS_DIKDORTGEN)
    assert e["kol_olculeri"]["kol_sayisi"] == 1
    assert e["kol_olculeri"]["sapma"] > 0
    assert e["sinif"] == "PERDE_ADAYI"


def test_an_outline_with_an_arc_is_not_measured_by_arms(tmp_path):
    _, e, _ = _koş(tmp_path, L_PERDE, bulge=[0, 0, 0.2, 0, 0, 0])
    assert "kol_olculeri" not in e
    assert e["sinif"] == "BELIRSIZ"


@pytest.mark.parametrize("kontur, etiket_yeri, baslik, sinif, durum", [
    # Arms and the one matching detail heading agree: the heading names the class.
    (L_PERDE, (80, 200), "SZ19 PERDE DETAYI", "PERDE_ADAYI", "TEKIL_DOKUMAN_REFERANSI"),
    (L_KOLON, (45, 45), "SZ19 KOLON DETAYI", "KOLON", "TEKIL_DOKUMAN_REFERANSI"),
    # They disagree: BELIRSIZ, exactly as a rectangle against its detail heading.
    (L_KOLON, (45, 45), "SZ19 PERDE DETAYI", "BELIRSIZ", "GEOMETRI_VE_KAYNAK_CELISKISI"),
    (L_PERDE, (80, 200), "SZ19 KOLON DETAYI", "BELIRSIZ", "GEOMETRI_VE_KAYNAK_CELISKISI"),
    # Arms leave it open: the heading still settles it, as before.
    (U_BACA, (35, 50), "SZ19 PERDE DETAYI", "PERDE_ADAYI", "TEKIL_DOKUMAN_REFERANSI"),
])
def test_a_detail_heading_that_disagrees_with_the_arms_leaves_the_element_open(
        tmp_path, kontur, etiket_yeri, baslik, sinif, durum):
    # As in test_kolon_perde_sinif: the plan label in the selected region, the detail
    # heading elsewhere on the sheet.
    _, e, (etiket, _) = _koş(tmp_path, kontur, metinler=(("SZ19", etiket_yeri), (baslik, (1000, 1000))),
                             bolge=(-10, -10, 400, 400))
    assert e["kaynak_semantik_kaniti"]["etiket_handle"] == etiket.dxf.handle
    assert e["sinif"] == sinif
    assert e["kaynak_semantik_kaniti"]["durum"] == durum


@pytest.mark.parametrize("kontur, etiket_yeri, sinif, durum", [
    # Arms say wall, the family of the same outline says wall.
    (L_PERDE, (80, 200), "PERDE_ADAYI", "L_KONTUR_ESLESMELI_DETAY_AILESI"),
    # Arms say column, the family says wall: open, not inherited.
    (L_KOLON, (45, 45), "BELIRSIZ", "GEOMETRI_VE_KAYNAK_CELISKISI"),
])
def test_an_l_family_from_another_labelled_copy_does_not_override_the_arms(
        tmp_path, kontur, etiket_yeri, sinif, durum):
    # Two copies of the same outline: SZ19 has a wall detail heading, SZ20 none. Before the arms
    # were read SZ20 inherited the wall class of the outline family whatever its arms said.
    doc = ezdxf.new()
    for layer in ("COLUMN4", "COLUMN3", "DETAIL3"):
        doc.layers.add(layer)
    msp = doc.modelspace()
    kopyalar = []
    for dx, kod in ((0, "SZ19"), (2000, "SZ20")):
        kopyalar.append(msp.add_lwpolyline([(x + dx, y) for x, y in kontur], close=True,
                                           dxfattribs={"layer": "COLUMN4"}))
        msp.add_text(kod, dxfattribs={"layer": "COLUMN3", "height": 10}).dxf.insert = (
            etiket_yeri[0] + dx, etiket_yeri[1])
    msp.add_text("SZ19 PERDE DETAYI", dxfattribs={"layer": "DETAIL3", "height": 10}).dxf.insert = (
        1000, 1000)
    kaynak = tmp_path / "aile.dxf"
    doc.saveas(kaynak)
    rapor = KatPaftasi(kaynak, secimler={"KOLON": ["COLUMN4"]}, birim_zorla="cm",
                       analiz_bolgesi=(-10, -10, 2400, 400)).temizle(tmp_path / "aile_sonuc.dxf")
    e = next(x for x in rapor.dikey_elemanlar if x["kaynak_handle"] == kopyalar[1].dxf.handle)
    assert e["kaynak_semantik_kaniti"]["etiket"] == "SZ20"
    assert (e["sinif"], e["kaynak_semantik_kaniti"]["durum"]) == (sinif, durum)


def test_an_outline_with_arcs_is_never_read_as_its_straight_vertices():
    # The column engine keeps no vertices for an arc outline today; the arm reader refuses one
    # on its own too, so a later change there cannot turn bulges into straight arms.
    from types import SimpleNamespace

    from pafta.kat import _kollu_kesit_degerlendir
    duz = SimpleNamespace(geometri_noktalari=tuple(L_PERDE), yayli_kontur=())
    yayli = SimpleNamespace(geometri_noktalari=tuple(L_PERDE),
                            yayli_kontur=tuple((x, y, 0.2 if i == 2 else 0.0) for i, (x, y) in enumerate(L_PERDE)))
    assert _kollu_kesit_degerlendir(duz)[0] == "PERDE_ADAYI"
    assert _kollu_kesit_degerlendir(yayli) is None
