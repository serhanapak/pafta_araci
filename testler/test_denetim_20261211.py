"""Defects found by the code audit of 2026-12-11, each reproduced before it was fixed."""
import ezdxf
from ezdxf.xclip import XClip

from pafta import blok_gezgini as bg
from pafta.bolge import bolge_belgesi_olustur
from pafta.birim import birim_tahmin

BUYUK = (-1e6, -1e6, 1e6, 1e6)


def test_kirpilmis_ic_ice_referansin_altindan_hicbir_sey_alinmaz():
    doc = ezdxf.new()
    ic = doc.blocks.new("IC")
    ic.add_line((0, 0), (10, 0), dxfattribs={"layer": "KIRIS"})
    ic.add_line((500, 0), (510, 0), dxfattribs={"layer": "KIRIS"})
    dis = doc.blocks.new("DIS")
    XClip(dis.add_blockref("IC", (0, 0))).set_block_clipping_path([(-10, -10), (100, 100)])
    dis.add_line((0, 50), (20, 50), dxfattribs={"layer": "KIRIS"})
    doc.modelspace().add_blockref("DIS", (0, 0))
    _, rapor = bolge_belgesi_olustur(doc, BUYUK, {"KIRIS": ["KIRIS"]})
    assert rapor["alinan_turler"].get("LINE") == 1                  # only DIS's own line
    assert rapor["dislanma_nedenleri"].get("ic_ice_insert_xclip_desteklenmiyor") == 1


def test_birim_tahmini_etiketli_blokta_cokmez():
    doc = ezdxf.new()
    b = doc.blocks.new("K")
    b.add_hatch(dxfattribs={"layer": "KOLON"}).paths.add_polyline_path([(0, 0), (30, 0), (30, 60), (0, 60)], is_closed=True)
    b.add_attdef("AD", (0, 70), dxfattribs={"layer": "0"})
    for i in range(6):
        ref = doc.modelspace().add_blockref("K", (i * 500, 0), dxfattribs={"layer": "KOLON"})
        ref.add_attrib("AD", f"S{i}", (i * 500, 70))
    birim_tahmin(doc, ["KOLON"])
    birim_tahmin(doc, None)


def test_acilamayan_ust_referans_kayitsiz_bos_blok_olmaz():
    doc = ezdxf.new()
    doc.modelspace().add_blockref("YOK", (0, 0))
    _, rapor = bolge_belgesi_olustur(doc, BUYUK, {"KOLON": ["KOLON"]})
    assert any(k.startswith("insert_acilamadi_") for k in rapor["dislanma_nedenleri"])


def test_dongu_blok_adinin_buyuk_kucuk_harfinden_bagimsiz():
    doc = ezdxf.new()
    b = doc.blocks.new("Blk")
    b.add_line((0, 0), (1, 0))
    b.add_blockref("BLK", (5, 0))
    b.add_blockref("blk", (9, 0))
    doc.modelspace().add_blockref("Blk", (0, 0))
    yapraklar = [o for o in bg.modelspace_yapraklari(doc) if isinstance(o, bg.Yaprak)]
    assert len(yapraklar) == 1


def test_paylasilan_belge_analizden_sonra_ayni_kalir(tmp_path):
    from pafta.kat import KatPaftasi
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i in range(4):
        for j in range(3):
            x, y = i * 700, j * 600
            msp.add_lwpolyline([(x, y), (x + 30, y), (x + 30, y + 60), (x, y + 60)], close=True, dxfattribs={"layer": "KOLON"})
    gizli = msp.add_line((0, 0), (5000, 0), dxfattribs={"layer": "KIRIS", "invisible": 1})
    blok = doc.blocks.new("B")
    blok.add_line((0, 0), (1, 1))
    blok.add_line((0, 0), (2, 2), dxfattribs={"invisible": 1})
    msp.add_blockref("B", (100, 100))
    yol = tmp_path / "p.dxf"
    doc.saveas(yol)
    paylasilan = ezdxf.readfile(yol)
    once = [e.dxf.handle for e in paylasilan.modelspace()], [e.dxf.handle for e in paylasilan.blocks.get("B")]
    raporlar = []
    for n in range(2):
        with KatPaftasi(yol, kapsam_onayli=True, birim_zorla="cm", kaynak_belge=paylasilan) as pafta:
            raporlar.append(pafta.temizle(tmp_path / f"o{n}.dxf").to_dict())
        assert ([e.dxf.handle for e in paylasilan.modelspace()], [e.dxf.handle for e in paylasilan.blocks.get("B")]) == once
    bulgu = [[b for b in r["bulgular"] if b["kod"] == "GORUNMEZ_NESNE_DISLANDI"] for r in raporlar]
    assert bulgu[0] and bulgu[0] == bulgu[1]
    assert gizli.dxf.handle in [k["handle"] for k in bulgu[0][0]["detay"]["kayitlar"]]


def test_dwg_onbellek_anahtari_okunamazsa_onbelleksiz_donusturulur(monkeypatch, tmp_path):
    """Audit 2026-12-11: an OSError while hashing the source escaped as a raw error and skipped
    the temporary directory's cleanup. Now the conversion simply runs without the cache."""
    from pafta import dwg_okuyucu as d
    kaynak = tmp_path / "a.dwg"
    kaynak.write_bytes(b"x")
    monkeypatch.setitem(d._DONUSUM_ONBELLEGI, "acik", True)
    monkeypatch.setattr(d, "_acadsharp_command", lambda: ["yok-boyle-bir-okuyucu"])

    def patla(*a, **k):
        raise PermissionError("kilitli")
    monkeypatch.setattr(d, "_donusum_anahtari", patla)
    try:
        d.acadsharp_belge_hazirla(kaynak, timeout=5)
    except d.DwgDonusumHatasi:
        pass                      # the reader does not exist: the product's own error, not PermissionError
