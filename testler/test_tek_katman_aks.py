"""Single-layer drawing: the axis balloons must not make every line an axis.

2026-12-15 style study: with every entity on layer "0" the balloon vote took
"0" as the axis layer and read column, wall and beam faces as axes (218
false axes over 8 seeds). The layer is now refused and reported; the
single-layer drawing stays a known gap (no role separation), recorded as a
strict xfail in test_stil_bagimsizligi.py.
"""
import random

from pafta.kat import KatPaftasi
from testler.dogruluk import uretici as ur
from tools import stil_bagimsizligi as sb


def _tek_katman(tmp_path, seed=0):
    doc, _truth = ur.cizim_yaz(ur.plan_kur(seed, duzenli=False))
    for f in sb.varyantlar()["tek_katman"][1]:
        f(doc, random.Random(seed))
    yol = tmp_path / "g.dxf"
    doc.saveas(yol)
    return yol


def test_single_layer_gives_no_axis_and_says_why(tmp_path):
    with KatPaftasi(str(_tek_katman(tmp_path)), kapsam_onayli=True, birim_zorla="cm") as p:
        rapor = p.temizle(str(tmp_path / "o.dxf"))
        aks = p.aks_uret(str(tmp_path / "a.dxf"))
        assert "0" not in p.aks_katmanlari
    assert aks.dusey_aks_sayisi == 0 and aks.yatay_aks_sayisi == 0
    assert any(b.kod == "AKS_KATMANI_TEK_KATMAN" for b in aks.bulgular + rapor.bulgular)


def test_layered_drawing_keeps_the_balloon_vote(tmp_path):
    """A second drawn layer is enough: the guard only refuses a single-layer drawing."""
    doc, _truth = ur.cizim_yaz(ur.plan_kur(0, duzenli=False))
    for e in doc.modelspace():
        if e.dxf.layer not in ("KOLON",):
            e.dxf.layer = "0"
    yol = tmp_path / "g.dxf"
    doc.saveas(yol)
    with KatPaftasi(str(yol), kapsam_onayli=True, birim_zorla="cm") as p:
        assert getattr(p, "aks_katmani_tek_katman", None) is None
