"""The region builder's lean entity copy gives the same analysis document (docs section 85.6)."""
import random

import ezdxf
from ezdxf.entities.copy import default_copy

from pafta import bolge


def _cizim(rng):
    doc = ezdxf.new()
    doc.appids.add("UYG")
    msp = doc.modelspace()
    b = doc.blocks.new("B")

    def susle(e):
        secim = rng.random()
        if secim < 0.3:
            e.set_xdata("UYG", [(1000, "not"), (1070, rng.randint(0, 9)), (1040, rng.random()), (1005, "1F")])
        elif secim < 0.5:
            e.set_app_data("UYG", [(1000, "a"), (330, "1F")])
        elif secim < 0.65:
            e.new_extension_dict().add_dictionary("ACAD_FILTER")
        elif secim < 0.75:
            e.set_reactors(["1F"])
        return e

    for layout in (msp, b):
        for _ in range(12):
            x, y = rng.uniform(0, 900), rng.uniform(0, 900)
            susle(layout.add_line((x, y), (x + rng.uniform(1, 50), y + rng.uniform(1, 50)), dxfattribs={"layer": rng.choice(["0", "KIRIS", "KOLON"])}))
            susle(layout.add_lwpolyline([(x, y), (x + 40, y), (x + 40, y + 60), (x, y + 60)], close=True, dxfattribs={"layer": "KOLON"}))
            susle(layout.add_text("S1 30/60", dxfattribs={"insert": (x, y + 70), "height": 8}))
            susle(layout.add_circle((x, y), 12, dxfattribs={"layer": "KOLON"}))
            h = susle(layout.add_hatch(dxfattribs={"layer": "KOLON"}))
            h.paths.add_polyline_path([(x, y), (x + 30, y), (x + 30, y + 30), (x, y + 30)], is_closed=True)
    susle(msp.add_blockref("B", (2000, 0), dxfattribs={"layer": "KIRIS", "rotation": 90}))
    return doc


def _dokum(doc):
    cikti = []
    for layout in [doc.modelspace(), *[b for b in doc.blocks if b.name.startswith("*U")]]:
        for e in layout:
            ozellik = e.dxfattribs()
            ozellik.pop("owner", None)
            cikti.append((layout.name, e.dxftype(), sorted((k, str(v)) for k, v in ozellik.items()),
                          e.xdata is None, e.appdata is None, e.extension_dict is None, e.reactors is None,
                          [list(p.vertices) for p in e.paths] if e.dxftype() == "HATCH" else None,
                          list(e.get_points()) if e.dxftype() == "LWPOLYLINE" else None))
    return cikti


def test_yalin_kopya_ile_tam_kopya_ayni_analiz_belgesini_verir(monkeypatch):
    rng = random.Random(856)
    katman = {"KOLON": ["KOLON"], "KIRIS": ["KIRIS"]}
    for _ in range(25):
        doc = _cizim(rng)
        bolge_kutusu = (-10, -10, rng.choice([600, 5000]), 5000)
        yalin, r1 = bolge.bolge_belgesi_olustur(doc, bolge_kutusu, katman)
        monkeypatch.setattr(bolge, "_YALIN_KOPYA", default_copy)
        tam, r2 = bolge.bolge_belgesi_olustur(doc, bolge_kutusu, katman)
        monkeypatch.undo()
        assert _dokum(yalin) == _dokum(tam) and _dokum(yalin)
        assert r1 == r2
        assert all(x[3] and x[4] and x[5] and x[6] for x in _dokum(tam))     # the full copy drops them as well


def test_kaynak_nesnenin_ek_verisi_yerinde_kalir():
    doc = _cizim(random.Random(1))
    once = [(e.dxf.handle, e.xdata is None, e.appdata is None, e.extension_dict is None, e.reactors is None)
            for e in doc.modelspace()]
    bolge.bolge_belgesi_olustur(doc, (-10, -10, 5000, 5000), {"KOLON": ["KOLON"]})
    assert once == [(e.dxf.handle, e.xdata is None, e.appdata is None, e.extension_dict is None, e.reactors is None)
                    for e in doc.modelspace()]
