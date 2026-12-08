"""Cancellation: the analysis stops, writes no output and leaves the source intact."""
import hashlib

import ezdxf
import pytest

from pafta.hata import AnalizIptalEdildi
from pafta.kat import KatPaftasi


def _plan(yol):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    m = doc.modelspace()
    for x in (0, 400):
        m.add_lwpolyline([(x, 0), (x + 40, 0), (x + 40, 40), (x, 40)], close=True,
                         dxfattribs={"layer": "KOLON"})
    m.add_line((40, 0), (400, 0), dxfattribs={"layer": "KIRIS"})
    m.add_line((40, 30), (400, 30), dxfattribs={"layer": "KIRIS"})
    doc.saveas(yol)


def _ozet(yol):
    return hashlib.sha256(yol.read_bytes()).hexdigest()


@pytest.mark.parametrize("kacinci", [1, 2, 3, 5, 8])
def test_cancel_at_any_check_stops_without_output(tmp_path, kacinci):
    kaynak = tmp_path / "p.dxf"
    _plan(kaynak)
    once = _ozet(kaynak)
    cikis = tmp_path / "o.dxf"
    sayac = {"n": 0}

    def iptal():
        sayac["n"] += 1
        return sayac["n"] >= kacinci

    with pytest.raises(AnalizIptalEdildi):
        with KatPaftasi(kaynak, birim_zorla="cm", kapsam_onayli=True, iptal_kontrol=iptal) as pafta:
            pafta.temizle(cikis)
    assert not cikis.exists()
    assert _ozet(kaynak) == once


def test_no_cancel_runs_to_the_end(tmp_path):
    kaynak = tmp_path / "p.dxf"
    _plan(kaynak)
    with KatPaftasi(kaynak, birim_zorla="cm", kapsam_onayli=True, iptal_kontrol=lambda: False) as pafta:
        rapor = pafta.temizle(tmp_path / "o.dxf")
    assert rapor.kolon_sayisi == 2 and (tmp_path / "o.dxf").exists()
