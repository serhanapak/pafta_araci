"""Patterns measured on real sheets that must not withdraw a clear scale suggestion (docs §67).

Each drawing is synthetic; it reproduces one pattern seen on the private
sheets: a labelled plan plus something that only looks like a second scale.
"""
import ezdxf
import pytest

from pafta.etiket_olcek import etiket_olcek_onerisi


def _dikdortgen(msp, x, y, w, h, layer="KOLON"):
    msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, dxfattribs={"layer": layer})


def _yazi(msp, x, y, metin, layer="YAZI"):
    msp.add_text(metin, dxfattribs={"layer": layer, "height": 10, "insert": (x, y)})


def _plan(adet=20):
    """``adet`` columns 30/60 drawn 1:1 in cm, each with its own label."""
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(adet):
        x = i * 600.0
        _dikdortgen(msp, x, 0.0, 30.0, 60.0)
        _yazi(msp, x + 40.0, 30.0, f"S{i + 1} 30/60")
    return doc, msp


def _oneri(doc):
    sonuc = etiket_olcek_onerisi(doc)
    assert sonuc.durum == "ONERI", (sonuc.durum, sonuc.rakip)
    assert sonuc.cm_per_birim == 1.0
    assert sonuc.kolon_katmani == "KOLON"
    return sonuc


def test_plan_alone_is_suggested():
    doc, _ = _plan()
    assert _oneri(doc).rakip == ()


def test_sheet_frames_reaching_far_labels_are_not_a_second_scale():
    # Seven copies of a 3000 x 2073 frame whose aspect matches a far "220/150".
    doc, msp = _plan()
    for i in range(7):
        _dikdortgen(msp, i * 3500.0, 2000.0, 3000.0, 2072.86, layer="CERCEVE")
    for i in range(7):
        _yazi(msp, i * 3500.0 + 1500.0, 9000.0, "220/150")
    _oneri(doc)


def test_neighbouring_beam_label_with_the_same_aspect_is_not_a_second_scale():
    # 40/80 columns with their own label; a nearer "30/60" beam label has the same 1:2 aspect.
    doc, msp = _plan()
    for i in range(8):
        x = i * 600.0
        _dikdortgen(msp, x, 1000.0, 40.0, 80.0)
        _yazi(msp, x + 150.0, 1040.0, f"S{i + 30} 40/80")
        _yazi(msp, x + 45.0, 1040.0, "K101 30/60")
    _oneri(doc)


def test_enlarged_details_of_the_same_sections_are_reported_not_fatal():
    # Eight columns redrawn at twice the size with the same section size label.
    doc, msp = _plan()
    for i in range(8):
        x = i * 900.0
        _dikdortgen(msp, x, 3000.0, 60.0, 120.0)
        _yazi(msp, x + 70.0, 3060.0, "30/60")
    _oneri(doc)


def test_one_label_read_against_many_shapes_is_one_statement():
    # Seven nested outlines near a single "260/240" label.
    doc, msp = _plan()
    for i in range(7):
        boy = 195.0 + i * 0.5
        _dikdortgen(msp, 5000.0 + i * 0.25, 5000.0 + i * 0.25, boy, boy * 240.0 / 260.0)
    _yazi(msp, 5400.0, 5100.0, "P1 260/240")
    _oneri(doc)


def test_door_and_window_tags_on_other_layers_are_not_structural_sections():
    # Six glass outlines 128 x 68 tagged "P7 80/150" on a layer without any plan match.
    doc, msp = _plan()
    for i in range(6):
        x = i * 700.0
        _dikdortgen(msp, x, 7000.0, 128.0, 68.0, layer="CAM")
        _yazi(msp, x + 140.0, 7030.0, "P7 80/150")
    _oneri(doc)


@pytest.mark.parametrize("ikinci", [5, 8])
def test_a_comparable_second_group_on_the_plan_layer_still_stops(ikinci):
    # The safety rule itself: a second standard scale at a quarter of the plan or more.
    doc, msp = _plan(adet=20)
    for i in range(ikinci):
        x = i * 300.0
        _dikdortgen(msp, x, 9000.0, 12.0, 24.0)      # 30/60 at 2.5 cm per unit
        _yazi(msp, x + 16.0, 9012.0, f"S{i + 60} 30/60")
    assert etiket_olcek_onerisi(doc).durum == "CELISKILI"
