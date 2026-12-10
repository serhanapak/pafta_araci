"""Complex CAD geometry: what is read the same, and where the engine stops instead of guessing (docs §71).

Synthetic plan only. A stop is the accepted behaviour for the unsupported
cases; the tests pin it so that a change is noticed, not to call it final.
"""
import math
import random

import ezdxf
import pytest
from ezdxf.math import Matrix44

from pafta.kat import BirimBelirsizHatasi, KatPaftasi
from tools import region_audit as ra


def _plan():
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    _kutu, noktalar = ra._plan(doc.modelspace(), random.Random(4), 0.0, 0.0, 1.0, kirisler_iki_yonde=True)
    return doc, len(noktalar)


def _dikey(doc, tmp_path):
    yol = tmp_path / "p.dxf"
    doc.saveas(yol)
    with KatPaftasi(str(yol), kapsam_onayli=True) as p:
        rapor = p.temizle(str(tmp_path / "o.dxf"))
    return sum((rapor.dikey_sinif_sayilari or {}).values())


def _donustur(doc, m):
    for e in list(doc.modelspace()):
        e.transform(m)
    return doc


def _bloga_al(doc, **ins):
    msp = doc.modelspace()
    blk = doc.blocks.new("PLAN")
    for e in list(msp):
        msp.unlink_entity(e)
        blk.add_entity(e)
    return msp.add_blockref("PLAN", (0, 0), dxfattribs=ins)


def test_reference_plan_is_counted(tmp_path):
    doc, n = _plan()
    assert _dikey(doc, tmp_path) == n


@pytest.mark.parametrize("m", [
    Matrix44.z_rotate(math.radians(30)), Matrix44.scale(-1, 1, 1), Matrix44.translate(1e7, -1e7, 0),
    Matrix44.scale(-1, 1, -1),   # exact (0, 0, -1) extrusion
], ids=["rotated 30", "mirrored", "far from origin", "flipped extrusion"])
def test_transformed_in_place_gives_the_same_count(tmp_path, m):
    doc, n = _plan()
    assert _dikey(_donustur(doc, m), tmp_path) == n


@pytest.mark.parametrize("ins", [{}, {"rotation": 30}, {"xscale": -1}], ids=["plain", "rotated", "mirrored"])
def test_plan_inside_one_block_gives_the_same_count(tmp_path, ins):
    doc, n = _plan()
    _bloga_al(doc, **ins)
    assert _dikey(doc, tmp_path) == n


def test_known_limit_extrusion_with_rounding_residue_stops(tmp_path):
    # A half turn about the Y axis leaves (1.2e-16, 0, -1): the unit gate compares the
    # extrusion exactly and finds no verified section. Safe direction; tolerance is the owner's decision.
    doc, _n = _plan()
    _donustur(doc, Matrix44.y_rotate(math.pi))
    assert any(abs(e.dxf.extrusion.x) > 0 for e in doc.modelspace() if e.dxf.hasattr("extrusion"))
    with pytest.raises(BirimBelirsizHatasi):
        _dikey(doc, tmp_path)


def test_clipped_block_reference_is_not_analysed(tmp_path):
    # XCLIP is not resolved: the block is left out and the analysis stops, never counts hidden parts.
    from ezdxf.xclip import XClip
    doc, _n = _plan()
    ins = _bloga_al(doc)
    XClip(ins).set_block_clipping_path([(-1e6, -1e6), (1e6, 1e6)])
    with pytest.raises(BirimBelirsizHatasi):
        _dikey(doc, tmp_path)


def test_sections_drawn_only_as_hatch_do_not_set_the_unit(tmp_path):
    doc, _n = _plan()
    msp = doc.modelspace()
    for e in list(msp.query('LWPOLYLINE[layer=="KOLON"]')):
        msp.add_hatch(dxfattribs={"layer": "KOLON"}).paths.add_polyline_path(
            [(p[0], p[1]) for p in e.get_points("xy")], is_closed=True)
        msp.delete_entity(e)
    with pytest.raises(BirimBelirsizHatasi):
        _dikey(doc, tmp_path)


def _rapor(doc, tmp_path):
    yol = tmp_path / "p.dxf"
    doc.saveas(yol)
    with KatPaftasi(str(yol), kapsam_onayli=True) as p:
        return p.temizle(str(tmp_path / "o.dxf"))


def test_anonymous_block_as_written_for_dynamic_blocks_gives_the_same_count(tmp_path):
    # A dynamic block reference is stored as an anonymous *U block holding the resolved geometry.
    doc, n = _plan()
    msp = doc.modelspace()
    blk = doc.blocks.new_anonymous_block(type_char="U")
    for e in list(msp):
        msp.unlink_entity(e)
        blk.add_entity(e)
    msp.add_blockref(blk.name, (0, 0))
    assert _dikey(doc, tmp_path) == n


def test_two_level_nested_block_gives_the_same_count(tmp_path):
    doc, n = _plan()
    _bloga_al(doc)
    msp = doc.modelspace()
    ic = msp.query("INSERT").first
    ust = doc.blocks.new("UST")
    msp.unlink_entity(ic)
    ust.add_entity(ic)
    msp.add_blockref("UST", (5000, 3000), dxfattribs={"rotation": 45})
    assert _dikey(doc, tmp_path) == n


def test_block_inserted_at_half_size_is_warned_about(tmp_path):
    # Sizes alone still look like sections; the labels say every section is twice as large.
    doc, _n = _plan()
    _bloga_al(doc, xscale=0.5, yscale=0.5, zscale=0.5)
    rapor = _rapor(doc, tmp_path)
    assert "ETIKET_OLCEGI_BIRIMLE_UYUSMUYOR" in {b.kod for b in rapor.bulgular}


def test_known_limit_block_inserted_at_double_size_is_not_warned_about(tmp_path):
    # 0.5 cm per unit is not a standard scale: the label rule has no suggestion, so no warning.
    doc, _n = _plan()
    _bloga_al(doc, xscale=2, yscale=2, zscale=2)
    rapor = _rapor(doc, tmp_path)
    assert not {b.kod for b in rapor.bulgular} & {"ETIKET_OLCEGI_BIRIMLE_UYUSMUYOR", "ETIKET_OLCEGI_BIRDEN_COK"}
