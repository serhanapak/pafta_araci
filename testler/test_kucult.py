"""Delta-debugging reducer (tools/kucult.py) on synthetic drawings only."""
from __future__ import annotations

import json
import math
import random

import ezdxf
import pytest
from ezdxf import xclip

from tools import kucult as K


def _cizim(path, n=240, seed=7):
    """Noise scattered over a 10 000 x 10 000 sheet, one anchored situation in the middle.

    Anchor: closed polyline on KOLON at (5000, 5000); its label "S1 40/40"
    40 units away; an INSERT of block DIS (nests IC, which holds a circle)
    next to it; a far decoy label; an invisible line and an XCLIPped insert
    near the anchor; unused blocks, layers and a text style.
    """
    rnd = random.Random(seed)
    doc = ezdxf.new("R2013")
    doc.header["$INSUNITS"] = 5
    for ad in ("KOLON", "YAZI", "N1", "N2", "N3", "BOS_KATMAN"):
        doc.layers.add(ad)
    doc.styles.add("EKSTRA", font="arial.ttf")
    ic = doc.blocks.new("IC")
    ic.add_circle((0, 0), 5)
    dis = doc.blocks.new("DIS")
    dis.add_blockref("IC", (10, 0))
    dis.add_line((0, 0), (20, 0))
    for ad in ("BOS1", "BOS2"):
        doc.blocks.new(ad).add_line((0, 0), (1, 1))
    klip = doc.blocks.new("KLIP")
    klip.add_line((0, 0), (100, 100))
    msp = doc.modelspace()
    for i in range(n):
        x, y = rnd.uniform(0, 10000), rnd.uniform(0, 10000)
        if math.dist((x, y), (5000, 5000)) < 300:
            continue
        msp.add_line((x, y), (x + rnd.uniform(-50, 50), y + rnd.uniform(-50, 50)),
                     dxfattribs={"layer": f"N{i % 3 + 1}"})
    msp.add_text("S9 30/30", dxfattribs={"layer": "YAZI", "insert": (900, 900), "height": 10})
    kolon = msp.add_lwpolyline([(4980, 4980), (5020, 4980), (5020, 5020), (4980, 5020)], close=True,
                               dxfattribs={"layer": "KOLON"})
    etiket = msp.add_text("S1 40/40", dxfattribs={"layer": "YAZI", "insert": (5030, 5030), "height": 10})
    ins = msp.add_blockref("DIS", (5100, 4900), dxfattribs={"layer": "N1"})
    gizli = msp.add_line((4900, 5100), (4950, 5150), dxfattribs={"layer": "N2"})
    gizli.dxf.invisible = 1
    kl = msp.add_blockref("KLIP", (5100, 5100), dxfattribs={"layer": "N3"})
    xclip.XClip(kl).set_block_clipping_path([(0, 0), (50, 50)])
    doc.saveas(path)
    return {"kolon": kolon.dxf.handle, "etiket": etiket.dxf.handle, "insert": ins.dxf.handle,
            "gizli": gizli.dxf.handle, "klip": kl.dxf.handle}


class _SayanKosul:
    """Pure geometric condition (no analysis): fast and deterministic."""

    def __init__(self, fn, korunan=()):
        self.fn = fn
        self.korunan_handlelar = tuple(korunan)
        self.aciklama = "synthetic"
        self.cagri = 0

    def __call__(self, path):
        self.cagri += 1
        return self.fn(ezdxf.readfile(path))


def _kolon_etiket_ic_ice(h):
    def fn(doc):
        msp = doc.modelspace()
        kolon = doc.entitydb.get(h["kolon"])
        if kolon is None or not kolon.is_alive or kolon.dxf.owner != msp.layout_key:
            return False
        c = (5000, 5000)
        etiket = any(t.dxf.text.startswith("S") and math.dist((t.dxf.insert.x, t.dxf.insert.y), c) < 60
                     for t in msp.query("TEXT"))
        ic_ice = False
        for ins in msp.query("INSERT"):
            for v in ins.virtual_entities():
                if v.dxftype() == "INSERT" and any(w.dxftype() == "CIRCLE" for w in v.virtual_entities()):
                    ic_ice = True
        return etiket and ic_ice
    return fn


def _msp_handles(path):
    return {e.dxf.handle for e in ezdxf.readfile(path).modelspace()}


def test_reduces_to_anchor_label_and_nested_block(tmp_path):
    girdi = tmp_path / "girdi" / "pafta.dxf"
    girdi.parent.mkdir()
    h = _cizim(girdi)
    once = K.sha256(girdi)
    kosul = _SayanKosul(_kolon_etiket_ic_ice(h), korunan=[h["kolon"]])
    sonuc = K.kucult(girdi, tmp_path / "out", kosul, log=lambda s: None)
    oz = sonuc.ozet
    assert K.sha256(girdi) == once and oz["girdi_degismedi"]
    # minimal: exactly the anchor, its label and the insert; handles unchanged
    assert _msp_handles(sonuc.cikti) == {h["kolon"], h["etiket"], h["insert"]}
    doc = ezdxf.readfile(sonuc.cikti)
    bloklar = {b.name for b in doc.blocks if not b.is_any_layout}
    assert bloklar == {"DIS", "IC"}  # referenced recursively; unused ones gone
    assert doc.header["$INSUNITS"] == 5
    assert "BOS_KATMAN" not in doc.layers and "N2" not in doc.layers
    assert "N1" in doc.layers and "KOLON" in doc.layers
    assert "EKSTRA" not in doc.styles
    assert oz["bir_minimal"] and oz["hata_hala_var"] and oz["bitis_varlik"] == 3
    assert oz["baslangic_varlik"] > 200
    # every condition run is logged; the cache absorbs repeats
    kayitlar = [json.loads(s) for s in (tmp_path / "out" / "kucultme.jsonl").read_text().splitlines()]
    assert sum(1 for k in kayitlar if k.get("onbellek") is False) == oz["kosul_calistirma"]
    assert kosul.cagri == oz["kosul_calistirma"] + 2  # + untouched copy + final check
    assert oz["kosul_calistirma"] < 120
    assert not (tmp_path / "out" / "denemeler").exists()


def test_invisible_flag_and_xclip_survive(tmp_path):
    girdi = tmp_path / "g" / "p.dxf"
    girdi.parent.mkdir()
    h = _cizim(girdi, n=120)

    def fn(doc):
        gizli = doc.entitydb.get(h["gizli"])
        kl = doc.entitydb.get(h["klip"])
        if gizli is None or kl is None or not gizli.is_alive or not kl.is_alive:
            return False
        if gizli.dxf.owner != doc.modelspace().layout_key or kl.dxf.owner != doc.modelspace().layout_key:
            return False
        return gizli.dxf.get("invisible", 0) == 1 and xclip.XClip(kl).has_clipping_path
    sonuc = K.kucult(girdi, tmp_path / "o", _SayanKosul(fn), log=lambda s: None)
    assert _msp_handles(sonuc.cikti) == {h["gizli"], h["klip"]}
    doc = ezdxf.readfile(sonuc.cikti)
    assert doc.entitydb[h["gizli"]].dxf.invisible == 1
    assert xclip.XClip(doc.entitydb[h["klip"]]).has_clipping_path
    assert {b.name for b in doc.blocks if not b.is_any_layout} == {"KLIP"}


def test_refuses_out_dir_that_contains_input_or_is_not_empty(tmp_path):
    girdi = tmp_path / "p.dxf"
    _cizim(girdi, n=20)
    once = K.sha256(girdi)
    kosul = _SayanKosul(lambda d: True)
    with pytest.raises(K.KucultmeHatasi, match="contains the input"):
        K.kucult(girdi, tmp_path, kosul)
    dolu = tmp_path / "dolu"
    dolu.mkdir()
    (dolu / "x.txt").write_text("x")
    with pytest.raises(K.KucultmeHatasi, match="not empty"):
        K.kucult(girdi, dolu, kosul)
    assert kosul.cagri == 0
    assert K.sha256(girdi) == once
    assert sorted(p.name for p in tmp_path.iterdir()) == ["dolu", "p.dxf"]


def test_refuses_when_failure_not_reproduced(tmp_path):
    girdi = tmp_path / "g" / "p.dxf"
    girdi.parent.mkdir()
    _cizim(girdi, n=20)
    with pytest.raises(K.KucultmeHatasi, match="not reproduced"):
        K.kucult(girdi, tmp_path / "o", _SayanKosul(lambda d: False))


def test_global_context_condition_gives_correct_non_minimal_result(tmp_path):
    girdi = tmp_path / "g" / "p.dxf"
    girdi.parent.mkdir()
    h = _cizim(girdi, n=120)
    toplam = len(ezdxf.readfile(girdi).modelspace().query("LINE"))
    esik = math.ceil(0.6 * toplam)

    def fn(doc):
        k = doc.entitydb.get(h["kolon"])
        return (k is not None and k.is_alive and k.dxf.owner == doc.modelspace().layout_key
                and len(doc.modelspace().query("LINE")) >= esik)
    sonuc = K.kucult(girdi, tmp_path / "o", _SayanKosul(fn), log=lambda s: None)
    oz = sonuc.ozet
    assert oz["hata_hala_var"]
    doc = ezdxf.readfile(sonuc.cikti)
    assert len(doc.modelspace().query("LINE")) == esik  # correct, as small as the context allows
    assert oz["bitis_varlik"] > 50 or oz["bitis_varlik"] > oz["baslangic_varlik"] // 2
    assert any("global context" in n for n in oz["notlar"])


def test_zero_budget_returns_unreduced_copy_honestly(tmp_path):
    girdi = tmp_path / "g" / "p.dxf"
    girdi.parent.mkdir()
    _cizim(girdi, n=40)
    sonuc = K.kucult(girdi, tmp_path / "o", _SayanKosul(lambda d: True), butce_s=0, log=lambda s: None)
    assert sonuc.ozet["butce_asildi"] and not sonuc.ozet["bir_minimal"]
    assert sonuc.ozet["bitis_varlik"] == sonuc.ozet["baslangic_varlik"]
    assert sonuc.ozet["hata_hala_var"]


def test_cli_with_real_analysis_condition(tmp_path, monkeypatch):
    """Normal analysis entry on a synthetic demo plan: a beam detection with a
    matched source label reduces to its two lines and the label."""
    from ornek_pafta.demo.uret import pafta
    kaynak = tmp_path / "kaynak"
    kaynak.mkdir()
    pafta("TR", kaynak)
    girdi = kaynak / "demo_TR.dxf"
    doc = ezdxf.readfile(girdi)
    hat = [e.dxf.handle for e in doc.modelspace().query('LINE[layer=="KIRIS"]')][5]
    (tmp_path / "kosul_dosyasi.py").write_text(
        "from tools.kucult import kosul_yap, handle_sinifi, Yuklem, tespitler, tespit_handlelari\n"
        f"H = {hat!r}\n"
        "def etiketli(r):\n"
        "    return any(H in tespit_handlelari(t) and (t.get('kanitlar') or {}).get('kaynak_etiket', {})"
        ".get('durum') == 'KAYNAKTA_ESLESTI' for _, t in tespitler(r, 'kiris'))\n"
        "kosul = kosul_yap(handle_sinifi(H, 'GEOMETRIK', 'kiris'), Yuklem('label matched', etiketli))\n")
    once = K.sha256(girdi)
    cikis = tmp_path / "o"
    monkeypatch.setattr(K, "ANALIZ_AYARLARI", {"birim_zorla": None})
    kod = K.main([str(girdi), str(cikis), "--kosul", f"{tmp_path / 'kosul_dosyasi.py'}:kosul",
                  "--birim", "cm", "--kod"])
    assert kod == 0
    assert K.sha256(girdi) == once
    oz = json.loads((cikis / "ozet.json").read_text())
    son = ezdxf.readfile(cikis / "kucuk.dxf").modelspace()
    assert oz["hata_hala_var"] and oz["bitis_varlik"] == 3
    assert hat in {e.dxf.handle for e in son}
    assert sorted(e.dxftype() for e in son) == ["LINE", "LINE", "TEXT"]
    assert all(e.dxf.layer == "KIRIS" for e in son)
    # the analysis outputs stayed inside out_dir
    assert sorted(p.name for p in kaynak.iterdir()) == ["demo_TR.dxf"]
    kod_metni = (cikis / "kucuk_kod.py").read_text()
    assert "KIRIS" not in kod_metni and "'L1'" in kod_metni


def test_snippet_rebuilds_geometry_with_neutral_names(tmp_path):
    girdi = tmp_path / "g" / "p.dxf"
    girdi.parent.mkdir()
    h = _cizim(girdi, n=30)
    sonuc = K.kucult(girdi, tmp_path / "o", _SayanKosul(_kolon_etiket_ic_ice(h), [h["kolon"]]),
                     log=lambda s: None)
    kod = K.kod_uret(sonuc.cikti)
    assert "KOLON" not in kod and "'DIS'" not in kod and h["kolon"] not in kod.replace("handle", "")
    alan: dict = {}
    exec(compile(kod, "<snippet>", "exec"), alan)
    msp = alan["doc"].modelspace()
    assert sorted(e.dxftype() for e in msp) == ["INSERT", "LWPOLYLINE", "TEXT"]
    poly = msp.query("LWPOLYLINE")[0]
    assert [tuple(p) for p in poly.get_points("xy")] == [(4980, 4980), (5020, 4980), (5020, 5020), (4980, 5020)]
    ins = msp.query("INSERT")[0]
    assert any(v.dxftype() == "INSERT" for v in ins.virtual_entities())
    assert alan["doc"].header["$INSUNITS"] == 5


def test_predicates_on_report_dicts():
    rapor = {
        "birim": "cm",
        "dikey_elemanlar": [{"kaynak_handleleri": ["1A"], "sinif": "KOLON", "merkez": [0, 0]}],
        "kiris_adaylari": [{"kaynak_handle": ["2B", "2C"], "guven": "BELIRSIZ",
                            "geometri": [[100, 0], [500, 0]]}],
        "bulgular": [{"kod": "X", "handle": "1a"}],
    }
    assert K.handle_sinifi("1a", "KOLON").sina(rapor)
    assert not K.handle_sinifi("1A", "PERDE_ADAYI").sina(rapor)
    assert K.handle_sinifi("2C", "BELIRSIZ", "kiris").sina(rapor)
    assert K.handle_tespitte("2B").sina(rapor) and not K.handle_tespitte("2B", "dikey").sina(rapor)
    assert K.segment_yakininda_tespit_yok((0, 50), (500, 50), 40, "kiris").sina(rapor)
    assert not K.segment_yakininda_tespit_yok((0, 50), (500, 50), 60, "kiris").sina(rapor)
    assert not K.segment_yakininda_tespit_yok((300, -10), (300, 10), 1).sina(rapor)  # crossing
    assert K.birim_karari("cm").sina(rapor) and not K.birim_karari("DURMA").sina(rapor)
    durma = {"_hata": {"tur": "BirimBelirsizHatasi", "mesaj": "birim yok"}}
    assert K.birim_karari("DURMA").sina(durma) and K.analiz_hatasi("BirimBelirsizHatasi", "birim").sina(durma)
    assert not K.segment_yakininda_tespit_yok((0, 0), (1, 1), 1).sina(durma)
    assert K.bulgu_var("X", "1A").sina(rapor) and K.degil(K.bulgu_var("Y")).sina(rapor)
    k = K.kosul_yap(K.handle_sinifi("1A", "KOLON"), K.segment_yakininda_tespit_yok((0, 0), (10, 0), 1))
    assert k.korunan_handlelar == ("1A",) and len(k.capa_noktalari) == 3
