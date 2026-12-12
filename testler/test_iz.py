"""Tracing core: off by default, targeted, bounded, detached from CAD objects."""
import gc
import weakref

import ezdxf

from pafta import iz


def test_varsayilan_kapali_ve_kayit_birakmaz():
    assert iz.etkin() is None
    iz.kaydet("kiris", "x", "aday", handles=("1A",))      # no tracer: no effect, no error


def test_hedef_disi_kayit_tutulmaz():
    t = iz.Izleyici(handles=["1a"], kutu=None)
    with iz.izle(t):
        iz.kaydet("kiris", "cift", "elendi", handles=("2B",), neden="X")
        iz.kaydet("kiris", "cift", "elendi", handles=("1A", "2B"), neden="GENIS", olculen=91.0, esik=80.0)
    assert [k["neden"] for k in t.kayitlar] == ["GENIS"]
    assert t.ilk_eleme("1a")["olculen"] == 91.0
    assert iz.etkin() is None


def test_kutu_ve_motor_hedefi():
    t = iz.Izleyici(kutu=(0, 0, 10, 10), motorlar=["kolon"])
    with iz.izle(t):
        iz.kaydet("kolon", "aday", "aday", geometri=((5, 5), (20, 20)))
        iz.kaydet("kolon", "aday", "aday", geometri=((50, 50), (60, 60)))
        iz.kaydet("kiris", "aday", "aday", geometri=((5, 5), (6, 6)))
    assert len(t.kayitlar) == 1


def test_sinir_asilinca_kesildi_der():
    t = iz.Izleyici(azami_kayit=3)
    with iz.izle(t):
        for i in range(10):
            iz.kaydet("kiris", "a", "aday", handles=(str(i),))
    assert len(t.kayitlar) == 3 and t.kesildi


def test_iz_cad_nesnesini_canli_tutmaz():
    doc = ezdxf.new()
    line = doc.modelspace().add_line((0, 0), (1, 0))
    t = iz.Izleyici()
    with iz.izle(t):
        iz.kaydet("kiris", "okuma", "aday", handles=(line.dxf.handle,), ek={"nesne": line, "nokta": line.dxf.start})
    ref = weakref.ref(doc)
    del doc, line
    gc.collect()
    assert ref() is None
    assert t.kayitlar[0]["ek"]["nesne"]["tur"] == "LINE"
    assert t.kayitlar[0]["ek"]["nokta"] == [0.0, 0.0]


def test_sonlu_olmayan_deger_duz_metin_olur():
    t = iz.Izleyici()
    with iz.izle(t):
        iz.kaydet("birim", "olcek", "elendi", olculen=float("nan"), esik=float("inf"))
    assert t.kayitlar[0]["olculen"] == "nan" and t.kayitlar[0]["esik"] == "inf"
