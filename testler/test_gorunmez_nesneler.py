"""Entities hidden with the invisible flag (group 60 = 1) are excluded and reported (docs section 84.1)."""
import ezdxf
import pytest

from pafta.gorunmez import gorunmezleri_ayir
from pafta.kat import KatPaftasi


def _kare(layout, x, y, s, layer="KOLON", **ek):
    return layout.add_lwpolyline([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], close=True,
                                 dxfattribs={"layer": layer, **ek})


def _taban():
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    for i in range(4):
        _kare(doc.modelspace(), i * 400, 1000, 40)
    return doc


def _analiz(doc, tmp_path, ad="a", **kw):
    kaynak = tmp_path / f"{ad}.dxf"
    doc.saveas(kaynak)
    cikti = tmp_path / f"{ad}_cikti.dxf"
    with KatPaftasi(kaynak, birim_zorla="cm", **kw) as kp:
        rapor = kp.temizle(cikti)
    return rapor, cikti


def _bulgu(rapor):
    b = [x for x in rapor.bulgular if x.kod == "GORUNMEZ_NESNE_DISLANDI"]
    return b[0] if b else None


def test_gorunmez_kolon_sayilmaz_ve_raporlanir(tmp_path):
    doc = _taban()
    gizli = _kare(doc.modelspace(), 0, 0, 50, invisible=1)
    rapor, cikti = _analiz(doc, tmp_path)
    assert rapor.kolon_sayisi == 4
    b = _bulgu(rapor)
    assert b.detay["adet"] == 1 and b.detay["turler"] == {"LWPOLYLINE": 1}
    assert b.detay["kayitlar"] == [{"tur": "LWPOLYLINE", "handle": gizli.dxf.handle, "katman": "KOLON",
                                    "yer": "MODEL", "blok": ""}]
    # the output still holds the hidden entity, still hidden
    geri = [e for e in ezdxf.readfile(cikti).modelspace() if e.dxf.get("invisible", 0) == 1]
    assert len(geri) == 1 and geri[0].dxftype() == "LWPOLYLINE"


def test_gorunmez_olmayan_cizimde_bulgu_yok(tmp_path):
    rapor, _ = _analiz(_taban(), tmp_path)
    assert rapor.kolon_sayisi == 4 and _bulgu(rapor) is None


def test_gorunmez_blok_referansinin_alt_nesneleri_sayilmaz(tmp_path):
    """A hidden reference hides everything it shows; a visible reference of the same block still counts."""
    doc = _taban()
    _kare(doc.blocks.new("KOL"), 0, 0, 40)
    doc.modelspace().add_blockref("KOL", (0, 0), dxfattribs={"layer": "KOLON"})
    gizli = doc.modelspace().add_blockref("KOL", (400, 0), dxfattribs={"layer": "KOLON", "invisible": 1})
    rapor, _ = _analiz(doc, tmp_path)
    assert rapor.kolon_sayisi == 5
    kayit = _bulgu(rapor).detay["kayitlar"]
    assert kayit == [{"tur": "INSERT", "handle": gizli.dxf.handle, "katman": "KOLON", "yer": "MODEL", "blok": "KOL"}]


def test_blok_tanimindaki_gorunmez_nesne_her_referansta_sayilmaz(tmp_path):
    doc = _taban()
    blok = doc.blocks.new("KOL")
    _kare(blok, 0, 0, 40)
    gizli = _kare(blok, 200, 0, 60, invisible=1)
    for i in range(2):
        doc.modelspace().add_blockref("KOL", (i * 800, 0), dxfattribs={"layer": "KOLON"})
    with_hidden, _ = _analiz(doc, tmp_path, "gizli")
    gizli.dxf.invisible = 0
    blok.delete_entity(gizli)
    without, _ = _analiz(doc, tmp_path, "yok")
    assert with_hidden.kolon_sayisi == without.kolon_sayisi == 6
    kayit = _bulgu(with_hidden).detay["kayitlar"]
    assert [(k["tur"], k["yer"]) for k in kayit] == [("LWPOLYLINE", "BLOK:KOL")]
    assert _bulgu(without) is None


def test_gorunmez_etiket_ve_gorunmez_attrib_ayrilir():
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_text("S1 40/40", dxfattribs={"insert": (0, 0)})
    gizli_yazi = msp.add_text("S2 90/90", dxfattribs={"insert": (0, 50), "invisible": 1})
    msp.add_mtext("K1", dxfattribs={"insert": (0, 90), "invisible": 1})
    _kare(doc.blocks.new("KOL"), 0, 0, 40)
    ref = msp.add_blockref("KOL", (0, 0))
    ref.add_attrib("AD", "gorunen", (0, 0))
    gizli_attrib = ref.add_attrib("AD2", "gizli", (0, 5), dxfattribs={"invisible": 1})
    kayit = gorunmezleri_ayir(doc)
    assert [e.dxf.text for e in msp.query("TEXT")] == ["S1 40/40"] and not msp.query("MTEXT")
    assert [a.dxf.text for a in ref.attribs] == ["gorunen"]
    assert kayit.ozet()["turler"] == {"TEXT": 1, "MTEXT": 1, "ATTRIB": 1}
    kayit.geri_koy()
    assert {e.dxf.handle for e in msp.query("TEXT")} >= {gizli_yazi.dxf.handle}
    assert gizli_attrib in ref.attribs and len(msp.query("MTEXT")) == 1
    kayit.geri_koy()                                  # idempotent
    assert len(ref.attribs) == 2
    kayit.ayir()
    assert len(ref.attribs) == 1 and len(msp.query("TEXT")) == 1


def test_yalniz_kesin_isaret_dislar():
    """Flag 0, a missing flag or an unreadable value never excludes."""
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_line((0, 0), (1, 0))
    msp.add_line((0, 1), (1, 1), dxfattribs={"invisible": 0})
    msp.add_line((0, 2), (1, 2), dxfattribs={"layer": "GIZLI"})
    doc.layers.add("GIZLI").off()                     # layer visibility is not this mechanism
    kayit = gorunmezleri_ayir(doc)
    assert not kayit and len(msp) == 3


def test_iki_gecis_ve_bolge_yolu(tmp_path):
    """Clean then axes on one object, and the region copy path: the hidden column never counts."""
    doc = _taban()
    _kare(doc.modelspace(), 0, 0, 50, invisible=1)
    kaynak = tmp_path / "k.dxf"
    doc.saveas(kaynak)
    with KatPaftasi(kaynak, birim_zorla="cm") as kp:
        r1 = kp.temizle(tmp_path / "t.dxf")
        assert sum(1 for e in kp.doc.modelspace() if e.dxf.get("invisible", 0) == 1) == 0
        r2 = kp.aks_uret(tmp_path / "x.dxf")
    assert r1.kolon_sayisi == 4 and r2.kolon_sayisi == 4
    with KatPaftasi(kaynak, birim_zorla="cm", analiz_bolgesi=(-100, -100, 2000, 2000)) as kp:
        r3 = kp.temizle(tmp_path / "b.dxf")
    assert r3.kolon_sayisi == 4 and _bulgu(r3).detay["adet"] == 1
