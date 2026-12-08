"""Gerçek pafta bulgusu (G01 normal1 ayna varyantı): extrusion (0,0,-1) ile
saklanan aynalanmış kolon polyline'ı, OCS köşeleri WCS sanıldığı için planın
öbür tarafında (x işareti ters) raporlanıyordu. Merkez ve kutu WCS olmalı.
"""
import ezdxf
import pytest
from ezdxf.math import Matrix44

from pafta.ortak import kose_listesi_wcs
from pafta.kat import KatPaftasi


def test_aynali_poliline_kosesi_wcs():
    doc = ezdxf.new()
    pl = doc.modelspace().add_lwpolyline([(100, 0), (130, 0), (130, 50), (100, 50)], close=True)
    pl.transform(Matrix44.scale(-1, 1, 1))
    assert tuple(pl.dxf.extrusion) == (0, 0, -1)
    xs = sorted(x for x, _ in kose_listesi_wcs(pl))
    assert xs[0] == pytest.approx(-130) and xs[-1] == pytest.approx(-100)


def test_aynali_plan_kolon_merkezleri_ayna_goruntusu(tmp_path):
    def plan(ayna):
        doc = ezdxf.new(); doc.header["$INSUNITS"] = 5
        msp = doc.modelspace()
        for x in (0, 600, 1200):
            for y in (0, 800):
                msp.add_lwpolyline([(x - 15, y - 25), (x + 15, y - 25), (x + 15, y + 25), (x - 15, y + 25)],
                                   close=True, dxfattribs={"layer": "KOLON"})
        if ayna:
            for e in msp:
                e.transform(Matrix44.scale(-1, 1, 1))
        path = tmp_path / f"p{int(ayna)}.dxf"
        doc.saveas(path)
        return path

    def merkezler(path):
        r = KatPaftasi(path, birim_zorla="cm", secimler={"KOLON": ["KOLON"]}, kapsam_onayli=True).temizle(
            path.with_name(path.stem + "_out.dxf"))
        return sorted((round(e["merkez"][0], 6), round(e["merkez"][1], 6)) for e in r.to_dict()["dikey_elemanlar"])

    duz, ayna = merkezler(plan(False)), merkezler(plan(True))
    assert len(duz) == 6
    assert sorted((-x + 0.0, y) for x, y in duz) == ayna
