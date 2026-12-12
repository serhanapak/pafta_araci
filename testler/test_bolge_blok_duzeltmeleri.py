"""Region builder: constant block labels, one record per label, cells of nested arrays (docs section 85.2-85.3)."""
import math

import ezdxf

from pafta.bolge import bolge_belgesi_olustur
from pafta.kat import KatPaftasi

BIG = (-1e6, -1e6, 1e6, 1e6)
KATMAN = {"KOLON": ["KOLON"], "KIRIS": ["KIRIS"]}


def _kare(layout, x, y, s, layer="KOLON"):
    return layout.add_lwpolyline([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], close=True, dxfattribs={"layer": layer})


def _sabit_etiketli(**ref):
    doc = ezdxf.new()
    b = doc.blocks.new("B")
    _kare(b, 0, 0, 30)
    sabit = b.add_attdef("AD", (0, 40), "S101 30/30", dxfattribs={"height": 5, "flags": 2})
    b.add_attdef("SABLON", (0, 60), "x", dxfattribs={"height": 5})
    return doc, sabit, doc.modelspace().add_blockref("B", (100, 100), dxfattribs={"layer": "KOLON", **ref})


def test_sabit_etiket_okunur_kimligi_ve_zinciri_korunur():
    doc, sabit, ref = _sabit_etiketli()
    hedef, rapor = bolge_belgesi_olustur(doc, BIG, KATMAN)
    (kayit,) = rapor["sabit_blok_etiketleri"]
    assert kayit["metin"] == "S101 30/30" and kayit["kaynak_handle"] == sabit.dxf.handle
    assert kayit["insert_zinciri"] == [ref.dxf.handle] and kayit["konum"][0] > 100 and kayit["konum"][1] > 140
    izler = [x for x in rapor["izlenebilirlik"] if x["tur"] == "ATTDEF"]
    assert [(x["neden"], x["kaynak_handle"]) for x in izler] == [("sabit_blok_etiketi_okundu", sabit.dxf.handle)]
    # the template definition (not constant) is not a label of the drawing
    assert all(x["metin"] != "x" for x in rapor["sabit_blok_etiketleri"])


def test_sabit_etiket_motorlarin_okuma_gorunumune_girmez():
    """Read and reported, but no evidence on its own: not among the texts the engines take labels from."""
    doc, _sabit, _ref = _sabit_etiketli()
    hedef, _rapor = bolge_belgesi_olustur(doc, BIG, KATMAN)
    assert hedef._bolge_ek_metinler == []
    assert not [e for e in hedef.modelspace().query("TEXT MTEXT")]
    assert not [e for b in hedef.blocks for e in b if e.dxftype() in ("TEXT", "MTEXT", "ATTDEF")]


def test_sabit_etiket_her_fiziksel_yerde_bir_kez():
    """1x3 MINSERT: three physical labels, three records with their cells; a nested reference: one."""
    doc, sabit, _ref = _sabit_etiketli(column_count=3, column_spacing=500, row_count=1)
    _, rapor = bolge_belgesi_olustur(doc, BIG, KATMAN)
    kayitlar = rapor["sabit_blok_etiketleri"]
    assert sorted(k["yerlesim_kimligi"] for k in kayitlar) == ["r1:c1", "r1:c2", "r1:c3"]
    assert sorted(round(k["konum"][0] - kayitlar[0]["konum"][0]) for k in kayitlar) == [0, 500, 1000]
    assert {k["kaynak_handle"] for k in kayitlar} == {sabit.dxf.handle}

    doc, sabit, ref = _sabit_etiketli()
    doc.modelspace().delete_entity(ref)
    ic = doc.blocks.new("DIS").add_blockref("B", (0, 0), dxfattribs={"layer": "KOLON"})
    dis = doc.modelspace().add_blockref("DIS", (0, 0), dxfattribs={"xscale": 2, "yscale": 2, "zscale": 2})
    _, rapor = bolge_belgesi_olustur(doc, BIG, KATMAN)
    (kayit,) = rapor["sabit_blok_etiketleri"]
    assert kayit["insert_zinciri"] == [dis.dxf.handle, ic.dxf.handle] and kayit["kaynak_handle"] == sabit.dxf.handle
    assert kayit["konum"][1] > 80                              # y = 40 in the block, scaled by 2


def test_sabit_etiketsiz_cizimde_rapor_anahtari_yok():
    doc = ezdxf.new()
    _kare(doc.blocks.new("B"), 0, 0, 30)
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"layer": "KOLON"})
    _, rapor = bolge_belgesi_olustur(doc, BIG, KATMAN)
    assert "sabit_blok_etiketleri" not in rapor


def test_gorunmez_ve_bolge_disi_sabit_etiket():
    doc, sabit, _ref = _sabit_etiketli()
    sabit.is_invisible = True
    _, rapor = bolge_belgesi_olustur(doc, BIG, KATMAN)
    assert "sabit_blok_etiketleri" not in rapor
    doc, sabit, _ref = _sabit_etiketli()
    _, rapor = bolge_belgesi_olustur(doc, (90, 90, 135, 135), KATMAN)   # the label (y 140..) is outside
    assert "sabit_blok_etiketleri" not in rapor


def test_sabit_etiket_kolon_sayimini_ve_sinifini_degistirmez(tmp_path):
    """Same drawing with and without the constant label: same columns, same classes."""
    def kos(etiketli):
        doc = ezdxf.new()
        doc.header["$INSUNITS"] = 5
        b = doc.blocks.new("PLAN")
        for i in range(5):
            _kare(b, i * 400, 0, 40)
        if etiketli:
            b.add_attdef("AD", (0, 60), "P1 25/150 PERDE", dxfattribs={"height": 8, "flags": 2})
        doc.modelspace().add_blockref("PLAN", (0, 0))
        yol = tmp_path / f"s{int(etiketli)}.dxf"
        doc.saveas(yol)
        with KatPaftasi(yol, birim_zorla="cm") as kp:
            r = kp.temizle(tmp_path / f"c{int(etiketli)}.dxf")
            return r.kolon_sayisi, sorted(b.kod for b in r.bulgular), bool((kp.bolge_bilgisi or {}).get("sabit_blok_etiketleri"))
    yalin, etiketli = kos(False), kos(True)
    assert yalin[:2] == etiketli[:2] and yalin[0] == 5
    assert (yalin[2], etiketli[2]) == (False, True)


def test_her_attrib_icin_tek_kayit():
    doc = ezdxf.new()
    _kare(doc.blocks.new("B"), 0, 0, 30)
    ref = doc.modelspace().add_blockref("B", (100, 100), dxfattribs={"layer": "KOLON"})
    okunan = ref.add_attrib("AD", "S101", (100, 140), dxfattribs={"height": 5})
    gizli = ref.add_attrib("GIZLI", "x", (100, 150), dxfattribs={"height": 5})
    gizli.is_invisible = True
    uzak = ref.add_attrib("UZAK", "S9", (5000, 5000), dxfattribs={"height": 5})
    _, rapor = bolge_belgesi_olustur(doc, (0, 0, 1000, 1000), KATMAN)
    nedenler = {x["kaynak_handle"]: x["neden"] for x in rapor["izlenebilirlik"] if x["tur"] in ("ATTRIB", "TEXT")}
    assert len([x for x in rapor["izlenebilirlik"] if x["tur"] in ("ATTRIB", "TEXT")]) == 3
    assert nedenler == {okunan.dxf.handle: "attrib_etiketi_okuma_gorunumunde",
                        gizli.dxf.handle: "attrib_donusumu_desteklenmiyor",
                        uzak.dxf.handle: "attrib_donusumu_desteklenmiyor"}
    assert rapor["dislanan_turler"].get("ATTRIB") == 2


def test_dizi_hucrelerinde_hizali_etiket_hucresiyle_tasinir():
    doc = ezdxf.new()
    _kare(doc.blocks.new("B"), 0, 0, 30)
    ref = doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"layer": "KOLON", "column_count": 2,
                                                                 "column_spacing": 1000, "row_count": 1})
    a = ref.add_attrib("AD", "S101", (0, 40), dxfattribs={"height": 5})
    a.dxf.halign = 1
    a.dxf.align_point = (15, 40)
    hedef, _ = bolge_belgesi_olustur(doc, BIG, KATMAN)
    assert sorted(round(t.dxf.align_point.x) for t in hedef._bolge_ek_metinler) == [15, 1015]
    assert a.dxf.align_point.x == 15                         # the source is not touched


def test_ic_ice_dizi_ust_blokla_olceklenir_doner_ve_aynalanir():
    """Cell (r, c) of a MINSERT inside a block: offset = parent linear part applied to
    R(child rotation) * (c * column spacing, r * row spacing)."""
    for ozellik in ({"xscale": 2, "yscale": 2, "zscale": 2}, {"xscale": -3, "yscale": 3, "zscale": 3, "rotation": 40},
                    {"xscale": 0.5, "yscale": 0.5, "zscale": 0.5, "rotation": 270}):
        doc = ezdxf.new()
        doc.blocks.new("B").add_line((0, 0), (1, 0), dxfattribs={"layer": "KIRIS"})
        doc.blocks.new("A").add_blockref("B", (4, 1), dxfattribs={"column_count": 3, "column_spacing": 10, "row_count": 2,
                                                                    "row_spacing": 7, "rotation": 15})
        ust = doc.modelspace().add_blockref("A", (50, -20), dxfattribs=ozellik)
        hedef, _ = bolge_belgesi_olustur(doc, BIG, KATMAN)
        bulunan = sorted((round(e.dxf.start.x, 6), round(e.dxf.start.y, 6))
                         for e in hedef.modelspace() if e.dxftype() == "LINE")
        sx, sy, aci = ozellik["xscale"], ozellik["yscale"], math.radians(ozellik.get("rotation", 0))
        beklenen = []
        for r in range(2):
            for c in range(3):
                x, y = c * 10.0, r * 7.0
                x, y = x * math.cos(math.radians(15)) - y * math.sin(math.radians(15)), x * math.sin(math.radians(15)) + y * math.cos(math.radians(15))
                x, y = (x + 4) * sx, (y + 1) * sy
                beklenen.append((round(x * math.cos(aci) - y * math.sin(aci) + 50, 6), round(x * math.sin(aci) + y * math.cos(aci) - 20, 6)))
        assert bulunan == sorted(beklenen), ozellik


def test_esit_olmayan_olcekte_yaylı_cerceve_parcalari_kaynagini_tasir():
    doc = ezdxf.new()
    pl = doc.blocks.new("B").add_lwpolyline([(20, 0, 0, 0, 0.5), (30, 0), (30, 10), (20, 10)], format="xyseb", close=True,
                                            dxfattribs={"layer": "KIRIS"})
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"xscale": 2, "yscale": 1})
    hedef, rapor = bolge_belgesi_olustur(doc, BIG, KATMAN)
    assert rapor["alinan_turler"] == {"LINE": 3}                     # the three straight sides, exact
    # the arc is handed over as the exact ellipse it becomes (not a supported type: discarded, with the outline's identity)
    assert sorted(x["tur"] for x in rapor["izlenebilirlik"]) == ["ELLIPSE", "LINE", "LINE", "LINE"]
    assert {x["kaynak_handle"] for x in rapor["izlenebilirlik"]} == {pl.dxf.handle}
