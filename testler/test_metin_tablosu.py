"""Shared text table of the source drawing (docs section 83.2): a cache of the same calls, nothing else."""
import json

import ezdxf
import pytest

import pafta.geometri as geo
import pafta.kat as kat_mod
from pafta.onbellek import analiz_baglami


def _cizim():
    doc = ezdxf.new()
    msp = doc.modelspace()
    msp.add_text("K101 25/50", dxfattribs={"insert": (0, 0), "height": 10})
    msp.add_line((0, 0), (5, 5))
    msp.add_mtext("KZ12\\P(30/60)", dxfattribs={"insert": (10, 0), "char_height": 10})
    msp.add_text("S3", dxfattribs={"insert": (20, 0), "height": 10})
    return doc


def _sayac(monkeypatch, msp):
    sayim = {"query": 0, "plain": 0}
    asil_query = type(msp).query

    def query(self, *a, **k):
        sayim["query"] += 1
        return asil_query(self, *a, **k)
    monkeypatch.setattr(type(msp), "query", query)
    mtext = next(e for e in msp if e.dxftype() == "MTEXT")
    asil_plain = type(mtext).plain_text

    def plain(self, *a, **k):
        sayim["plain"] += 1
        return asil_plain(self, *a, **k)
    monkeypatch.setattr(type(mtext), "plain_text", plain)
    return sayim, mtext


def test_kayitli_modelspace_bir_kez_taranir_ve_ayni_sonucu_verir(monkeypatch):
    doc = _cizim()
    msp = doc.modelspace()
    beklenen = {s: [e.dxf.handle for e in msp.query(s)] for s in ("TEXT MTEXT", "TEXT")}
    sayim, mtext = _sayac(monkeypatch, msp)
    with analiz_baglami():
        geo.metin_tablosunu_ac(doc)
        for _ in range(3):
            for sorgu in ("TEXT MTEXT", "TEXT"):
                assert [e.dxf.handle for e in geo.metin_sorgusu(msp, sorgu)] == beklenen[sorgu]
            assert geo.mtext_duz_metni(mtext) == "KZ12\n(30/60)"
        assert sayim == {"query": 2, "plain": 1}
        # another drawing's model space is never served from the table
        baska = _cizim().modelspace()
        assert [e.dxf.handle for e in geo.metin_sorgusu(baska)] == [e.dxf.handle for e in baska.query("TEXT MTEXT")]
        assert sayim["query"] == 4


def test_kayit_yoksa_ve_analiz_disinda_dogrudan_okunur(monkeypatch):
    doc = _cizim()
    msp = doc.modelspace()
    sayim, mtext = _sayac(monkeypatch, msp)
    geo.metin_tablosunu_ac(doc)                       # outside an analysis: no table is created
    for _ in range(2):
        assert len(list(geo.metin_sorgusu(msp))) == 3
        assert geo.mtext_duz_metni(mtext) == "KZ12\n(30/60)"
    assert sayim == {"query": 2, "plain": 2}
    with analiz_baglami():                            # inside one, but this drawing was not registered
        for _ in range(2):
            assert len(list(geo.metin_sorgusu(msp))) == 3
            geo.mtext_duz_metni(mtext)
    assert sayim == {"query": 4, "plain": 4}


def _etiketli_plan(tmp_path):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    msp = doc.modelspace()
    for i in range(3):
        for j in range(2):
            x, y = i * 500, j * 500
            msp.add_lwpolyline([(x, y), (x + 40, y), (x + 40, y + 40), (x, y + 40)], close=True,
                               dxfattribs={"layer": "KOLON"})
            msp.add_text(f"S{i}{j} 40/40", dxfattribs={"insert": (x, y + 50), "height": 8, "layer": "YAZI"})
    for j in range(2):
        for i in range(2):
            for dy in (5, 35):
                msp.add_line((i * 500 + 40, j * 500 + dy), ((i + 1) * 500, j * 500 + dy), dxfattribs={"layer": "KIRIS"})
            msp.add_mtext(f"K{i}{j}\\P(30/60)", dxfattribs={"insert": (i * 500 + 200, j * 500 + 45), "char_height": 8,
                                                             "layer": "KIRIS"})
    msp.add_text("DETAY 1/20", dxfattribs={"insert": (5000, 5000), "height": 20})
    yol = tmp_path / "plan.dxf"
    doc.saveas(yol)
    return yol


@pytest.mark.parametrize("bolge", [(-100, -100, 1200, 700), (-100, -100, 700, 700)])
def test_tablo_acik_ve_kapali_ayni_raporu_verir(tmp_path, monkeypatch, bolge):
    """With a region the analysis works on a copy, so the table is open: the report must not change."""
    kaynak = _etiketli_plan(tmp_path)

    def rapor(ad):
        with kat_mod.KatPaftasi(kaynak, birim_zorla="cm", analiz_bolgesi=bolge) as kp:
            assert kp.kaynak_doc is not kp.doc
            r = kp.temizle(tmp_path / f"{ad}.dxf")
            acik = bool(kp._onbellek.get("geometri.metin_tablosu"))
            veri = json.loads(r.to_json())
        veri.pop("cikis_dosyasi", None)
        return json.dumps(veri, sort_keys=True, default=str), acik, r

    acik_json, acikti, r = rapor("acik")
    assert acikti and r.kolon_sayisi >= 4
    monkeypatch.setattr(kat_mod, "metin_tablosunu_ac", lambda doc: None)
    kapali_json, kapaliydi, _ = rapor("kapali")
    assert not kapaliydi
    assert acik_json == kapali_json


def test_kopya_yoksa_tablo_acilmaz(tmp_path):
    with kat_mod.KatPaftasi(_etiketli_plan(tmp_path), birim_zorla="cm") as kp:
        assert kp.kaynak_doc is kp.doc
        kp.temizle(tmp_path / "c.dxf")
        assert not kp._onbellek.get("geometri.metin_tablosu")
