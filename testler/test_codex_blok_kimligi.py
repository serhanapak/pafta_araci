"""Block placement identity (independent Codex audit): copies of one block definition are separate placements."""
import math
from types import SimpleNamespace

import ezdxf

from pafta.birim import Ayar
from pafta.kiris import _ortak_aks_siniri_adaylari, _tasiyici_kontur_temas_kaniti


def _ortak_aks_iki_kopya(zincirler):
    """Labelled beam whose second face is a grid line, between two carriers that share one child handle."""
    doc = ezdxf.new()
    msp = doc.modelspace()
    beam = msp.add_line((0, 0), (600, 0), dxfattribs={"layer": "BEAMS"})
    msp.add_line((-80, 30), (680, 30), dxfattribs={"layer": "GRIDS", "linetype": "CENTER"})
    msp.add_text("K17 (30/45)", dxfattribs={"layer": "BEAMS", "insert": (30, 10), "height": 8})
    carriers = [SimpleNamespace(geometri_noktalari=((x - 20, -10), (x + 20, -10), (x + 20, 40), (x - 20, 40)),
                                kaynak_handle="C1", insert_zinciri=z, yerlesim_kimligi="")
                for x, z in zip((0, 600), zincirler)]
    old = {"geometri": ((0, 0), (600, 0)), "kaynak_handle": [beam.dxf.handle], "guven": "BELIRSIZ"}
    return _ortak_aks_siniri_adaylari([old], [], doc, {"BEAMS"}, {"GRIDS"}, (-2000, -2000, 2000, 2000),
                                      Ayar.olustur("cm"), carriers)


def test_ayni_blogun_iki_kopyasi_iki_ayri_tasiyicidir():
    """Two INSERTs of one column block at the two ends: two carriers, the shared-axis beam is proposed."""
    assert len(_ortak_aks_iki_kopya([("I1",), ("I2",)])) == 1


def test_ayni_yerlesim_iki_uc_ise_tek_tasiyicidir():
    """Control: the same placement at both ends is one carrier (no proposal)."""
    assert _ortak_aks_iki_kopya([("I1",), ("I1",)]) == []


def test_temas_kaydi_yerlesimi_tasir_modelspace_kaydi_degismez():
    kare = ((-20, -20), (20, -20), (20, 20), (-20, 20))
    blok = SimpleNamespace(geometri_noktalari=kare, kaynak_handle="C1", insert_zinciri=("I9",),
                           yerlesim_kimligi="r1:c2")
    model = SimpleNamespace(geometri_noktalari=tuple((x + 600, y) for x, y in kare), kaynak_handle="M1")
    temas = _tasiyici_kontur_temas_kaniti((0, 0), (600, 0), [blok, model])
    assert {(t["carrier_source_handles"][0], tuple(t.get("carrier_insert_chain", ())), t.get("carrier_placement_id"))
            for t in temas} == {("C1", ("I9",), "r1:c2"), ("M1", (), None)}
