"""Beam layer from two independent observations (2026-12-15).

When no layer name says "beam" but the column layer is known, a layer is
read as the beam layer only when lines ending at the columns pair up at beam
widths on it AND beam section labels sit between its line pairs at their
stated width. Geometry only, no layer word; one observation alone decides nothing.
"""
import pytest

from pafta.kat import KatPaftasi
from testler.dogruluk import uretici as ur


def _rapor(tmp_path, seed, katman_adi, etiketsiz=False):
    doc, truth = ur.cizim_yaz(ur.plan_kur(seed), {"katman": {"KIRIS": katman_adi}})
    if etiketsiz:
        msp = doc.modelspace()
        for e in [e for e in msp.query("TEXT MTEXT") if e.dxf.layer == katman_adi]:
            msp.delete_entity(e)
    tmp_path.mkdir(parents=True, exist_ok=True)
    yol = tmp_path / "g.dxf"
    doc.saveas(yol)
    with KatPaftasi(str(yol), kapsam_onayli=True, birim_zorla="cm") as p:
        return p.temizle(str(tmp_path / "o.dxf")), truth


@pytest.mark.parametrize("seed", (0, 3))
def test_unnamed_beam_layer_is_read_when_geometry_and_labels_agree(seed, tmp_path):
    taban, truth = _rapor(tmp_path / "t", seed, "KIRIS")
    r, _ = _rapor(tmp_path / "v", seed, "PEN3")
    kodlar = {b.kod for b in r.bulgular}
    assert "KIRIS_KATMANI_GEOMETRI_VE_ETIKETTEN" in kodlar
    assert "KIRIS_KATMANI_BULUNAMADI" not in kodlar
    # Same beams as with the named layer.
    assert r.guvenilir_kiris_sayisi == taban.guvenilir_kiris_sayisi > 0


def test_geometry_alone_does_not_name_the_beam_layer(tmp_path):
    r, _ = _rapor(tmp_path, 0, "PEN3", etiketsiz=True)
    assert "KIRIS_KATMANI_GEOMETRI_VE_ETIKETTEN" not in {b.kod for b in r.bulgular}
