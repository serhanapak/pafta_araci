"""The label-scale rule never suggests a wrong scale on the targeted risk families (docs §68, §69)."""
import pytest

from pafta import etiket_olcek
from tools import scale_risk_audit as risk

# Openings that each carry their own type code and exact size cannot be told
# from a column plan by labels and rectangles alone; open until sheet regions
# are classified (docs §69).
BILINEN_ACIK = {"pencere_cok_tip"}


@pytest.mark.parametrize("aile", [a for a in risk.AILELER if a not in BILINEN_ACIK])
def test_no_wrong_scale(aile):
    for seed in range(25):
        doc, _p, dogru, _dur = risk.uret(aile, seed)
        sonuc = etiket_olcek.etiket_olcek_onerisi(doc)
        if sonuc.durum == "ONERI":
            assert dogru is not None and abs(sonuc.cm_per_birim - dogru) < 1e-9 * dogru, (aile, seed, sonuc.cm_per_birim)


@pytest.mark.parametrize("aile", ["cok_katli_plan", "kodsuz_plan"])
def test_plain_plans_keep_their_suggestion(aile):
    for seed in range(25):
        doc, _p, dogru, _dur = risk.uret(aile, seed)
        sonuc = etiket_olcek.etiket_olcek_onerisi(doc)
        assert sonuc.durum == "ONERI" and sonuc.cm_per_birim == dogru


def test_known_open_family_is_still_open():
    # Fails on purpose when the family is solved: then move it out of BILINEN_ACIK.
    doc, _p, _dogru, _dur = risk.uret("pencere_cok_tip", 0)
    assert etiket_olcek.etiket_olcek_onerisi(doc).durum == "ONERI"
