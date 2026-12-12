"""Axis trace grouping is local and order independent (CD-01, CD-02).

CD-01: on x = 0, parts y = [0,100] and [140,240] leave a 40 gap; half the
longer of the two runs it separates is 50, so they are one axis. Splitting a
LINE into two touching halves does not change the runs (the union is the
same), and a part at [2000,2100] is far from both: neither changes the
grouping of the first 240.
CD-02: (x, y0, y1) = (0, 0, 100), (0.004, 100, 200), (0.004, 0, 100). The
third trace overlaps the first lengthwise at 40 micrometres: a separate
parallel line. Mirroring x must give the same handle sets.
"""
import ezdxf
import pytest

from pafta.aks import kaynak_akslari_oku
from pafta.birim import Ayar


def _gruplar(parcalar, isaret=1.0):
    doc = ezdxf.new()
    msp = doc.modelspace()
    adlar = {}
    for ad, (x, y0, y1) in parcalar.items():
        e = msp.add_line((isaret * x, y0), (isaret * x, y1), dxfattribs={"layer": "AKS"})
        adlar[e.dxf.handle] = ad
    sonuc = kaynak_akslari_oku(doc, msp, ["AKS"], Ayar.olustur("cm"))
    return sorted(tuple(sorted(adlar[h] for h in a["kaynak_handlelar"])) for a in sonuc.kaynak_akslar)


TEMEL = {"a": (0, 0, 100), "b": (0, 140, 240)}
BOLUNMUS = {"a1": (0, 0, 50), "a2": (0, 50, 100), "b1": (0, 140, 190), "b2": (0, 190, 240)}


def test_iki_parca_tek_aks():
    assert _gruplar(TEMEL) == [("a", "b")]


def test_parcayi_bolmek_gruplamayi_degistirmez():
    assert _gruplar(BOLUNMUS) == [("a1", "a2", "b1", "b2")]


@pytest.mark.parametrize("taban", [TEMEL, BOLUNMUS])
def test_uzak_parca_yakin_gruplari_degistirmez(taban):
    ilk = _gruplar(taban)
    ekli = _gruplar({**taban, "uzak": (0, 2000, 2100)})
    assert [g for g in ekli if "uzak" not in g] == ilk
    assert ("uzak",) in ekli


@pytest.mark.parametrize("isaret", [1.0, -1.0])
def test_ortusen_kaymis_iz_ayri_ve_aynada_ayni(isaret):
    parcalar = {"p": (0, 0, 100), "q": (0.004, 100, 200), "r": (0.004, 0, 100)}
    gruplar = _gruplar(parcalar, isaret)
    assert ("p", "q", "r") not in gruplar
    assert gruplar == _gruplar(parcalar, -isaret)
