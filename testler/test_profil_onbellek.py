"""Whole-sheet region proposals are computed once per unchanged document."""
import ezdxf

from pafta import profil


def _doc():
    doc = ezdxf.new()
    msp = doc.modelspace()
    for ox in (0, 5000):
        for i in range(6):
            msp.add_lwpolyline([(ox + i * 300, 0), (ox + i * 300 + 30, 0),
                                (ox + i * 300 + 30, 30), (ox + i * 300, 30)], close=True)
    return doc


def test_ayni_belgede_bir_kez_hesaplanir_ve_degisince_yenilenir(monkeypatch):
    calls = []
    original = profil._drawing_region_proposals
    monkeypatch.setattr(profil, "_drawing_region_proposals",
                        lambda doc: calls.append(1) or original(doc))
    profil._BOLGE_ONERI_ONBELLEGI.clear()
    doc = _doc()
    first = profil._onbellekli_bolge_onerileri(doc)
    second = profil._onbellekli_bolge_onerileri(doc)
    assert len(calls) == 1 and first == second == original(doc)

    # A caller mutating its copy does not change the cached value.
    first["proposals"].clear()
    assert profil._onbellekli_bolge_onerileri(doc) == second

    doc.modelspace().add_line((20000, 0), (20100, 0))
    profil._onbellekli_bolge_onerileri(doc)
    assert len(calls) == 2

    other = _doc()
    profil._onbellekli_bolge_onerileri(other)
    assert len(calls) == 3
