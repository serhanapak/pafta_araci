"""The common undecided-element inventory is shown in the result view (7 languages)."""
import os
from types import SimpleNamespace

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from gui import app  # noqa: E402
from gui import dil  # noqa: E402

_ANAHTARLAR = (
    "{0} undecided geometries: beams {1}, vertical elements {2}, label-free wall candidates {3}; in two lists {4}; also decided elsewhere {5}",
    "Uncertain inventory", "Competing hypotheses", "Beam uncertainty rate", "Vertical uncertainty rate",
    "Each record needs human review; none is a verified member or a decided non-member",
    "One record per source geometry across every result list (report keys belirsiz_envanter, belirsiz_ozet)",
)


def _rapor():
    return SimpleNamespace(
        kiris_adaylari=[{"guven": "BELIRSIZ", "kaynak_handleleri": ["A", "B"]},
                        {"guven": "GUVENILIR", "kaynak_handleleri": ["C", "D"]}],
        dikey_elemanlar=[{"sinif": "SINIRDA_BELIRSIZ", "kaynak_handle": "E"}, {"sinif": "KOLON", "kaynak_handle": "F"}],
        perde_geometrik_belirsiz_adaylari=[{"kaynak_handleleri": ["G", "H"], "rakip_hipotez": ["PERDE", "MIMARI_DUVAR"]}],
    )


def test_summary_counts_each_list_once():
    text, props = app._uncertain_inventory_summary(_rapor())
    assert text.startswith("3 ")
    assert props["Competing hypotheses"]["PERDE|MIMARI_DUVAR"] == 1
    assert ": beams 1, vertical elements 1, label-free wall candidates 1; in two lists 0; also decided elsewhere 0" in text


def test_no_row_without_undecided_records():
    r = SimpleNamespace(kiris_adaylari=[], dikey_elemanlar=[{"sinif": "KOLON", "kaynak_handle": "F"}],
                        perde_geometrik_belirsiz_adaylari=[])
    assert app._uncertain_inventory_summary(r) is None


@pytest.mark.parametrize("kod", ["tr", "de", "fr", "it", "es", "sv"])
def test_every_language_has_the_inventory_texts(kod):
    for k in _ANAHTARLAR:
        assert dil._t(k, dil=kod) != k, (kod, k)
