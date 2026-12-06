"""Aynı plan geometrisi modelspace'te, tek blokta veya iç içe blokta aynı sonucu vermeli.

Risk: Gerçek paftalarda planlar sıklıkla bir bloğun (veya blok içindeki bloğun)
içinde gelir. Bu durumda elemanların sessizce kaybolması veya etiketlerin
görülmemesi (2026-12-06 metamorfik denetimi: iç içe blokta 0 eleman) engellenir.
"""
import math

import ezdxf
import pytest

from pafta.kat import KatPaftasi

SECIM = {"KOLON": ["KOLON"], "KIRIS": ["KIRIS"], "PERDE": [], "AKS": []}
BOLGE = (-100, -100, 1300, 900)


def _plan(layout):
    # 3x2 kolon ızgarası (40x60 cm), her birinin yanında etiket; LINE çiftleri kiriş.
    for i, x in enumerate((0, 600, 1200)):
        for j, y in enumerate((0, 800)):
            layout.add_lwpolyline([(x - 20, y - 30), (x + 20, y - 30), (x + 20, y + 30), (x - 20, y + 30)],
                                  close=True, dxfattribs={"layer": "KOLON"})
            layout.add_text(f"S{i * 2 + j + 1}", dxfattribs={"layer": "KOLON", "height": 10,
                                                             "insert": (x + 25, y + 35)})
    for y in (0, 800):
        for x0, x1 in ((20, 580), (620, 1180)):
            layout.add_line((x0, y - 15), (x1, y - 15), dxfattribs={"layer": "KIRIS"})
            layout.add_line((x0, y + 15), (x1, y + 15), dxfattribs={"layer": "KIRIS"})


def _belge(seviye, rotation=0.0):
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    for name in ("KOLON", "KIRIS"):
        doc.layers.add(name)
    if seviye == 0:
        _plan(doc.modelspace())
        return doc
    _plan(doc.blocks.new("PLAN_0"))
    name = "PLAN_0"
    for i in range(1, seviye):
        doc.blocks.new(f"PLAN_{i}").add_blockref(name, (0, 0))
        name = f"PLAN_{i}"
    doc.modelspace().add_blockref(name, (0, 0))
    return doc


def _ozet(tmp_path, doc, ad):
    path = tmp_path / f"{ad}.dxf"
    doc.saveas(path)
    with KatPaftasi(path, secimler=SECIM, birim_zorla="cm", analiz_bolgesi=BOLGE) as kp:
        r = kp.temizle(tmp_path / f"{ad}_out.dxf")
    merkezler = sorted((round(float(x["merkez"][0])), round(float(x["merkez"][1])), x["sinif"])
                       for x in r.dikey_elemanlar)
    kesitler = sorted((round(x["kisa_kenar"]), round(x["uzun_kenar"])) for x in r.dikey_elemanlar)
    etiketler = sorted(str((x.get("kaynak_semantik_kaniti") or {}).get("etiket"))
                       for x in r.dikey_elemanlar)
    return merkezler, kesitler, etiketler, r.guvenilir_kiris_sayisi, r.belirsiz_kiris_sayisi


@pytest.mark.parametrize("seviye", [1, 2, 3])
def test_blok_icindeki_plan_modelspace_ile_ayni_sonucu_verir(tmp_path, seviye):
    referans = _ozet(tmp_path, _belge(0), "ms")
    assert len(referans[0]) == 6
    assert _ozet(tmp_path, _belge(seviye), f"blok{seviye}") == referans


def test_dongusel_blok_referansi_sonlanir_ve_raporlanir(tmp_path):
    doc = _belge(1)
    doc.blocks.get("PLAN_0").add_blockref("PLAN_0", (5000, 5000))  # kendi kendine referans
    path = tmp_path / "dongu.dxf"
    doc.saveas(path)
    with KatPaftasi(path, secimler=SECIM, birim_zorla="cm", analiz_bolgesi=BOLGE) as kp:
        r = kp.temizle(tmp_path / "dongu_out.dxf")
    assert len(r.dikey_elemanlar) == 6
    assert kp.bolge_bilgisi["dislanma_nedenleri"].get("ic_ice_insert_dongu_veya_derinlik", 0) >= 1


def _tam_pafta_ozet(tmp_path, doc, ad):
    path = tmp_path / f"{ad}.dxf"
    doc.saveas(path)
    with KatPaftasi(path, secimler=SECIM, birim_zorla="cm") as kp:
        r = kp.temizle(tmp_path / f"{ad}_out.dxf")
        duz = kp.tasiyici_duzlestirildi
    merkezler = sorted((round(float(x["merkez"][0])), round(float(x["merkez"][1])), x["sinif"])
                       for x in r.dikey_elemanlar)
    kodlar = {b.kod for b in r.bulgular}
    return (merkezler, r.guvenilir_kiris_sayisi, r.belirsiz_kiris_sayisi), duz, kodlar


@pytest.mark.parametrize("seviye", [1, 2])
def test_bolgesiz_tam_paftada_bloga_sarili_plan_kaybolmaz(tmp_path, seviye):
    # Gerçek pafta (G01 zemin, bölgesiz): düz 17 dikey/24 kiriş, tek blokta 0 kiriş,
    # iç içe blokta 0 eleman veriyordu. Bölge yolundaki taşıyıcı kuralı tüm paftaya uygulanır.
    referans, duz0, _ = _tam_pafta_ozet(tmp_path, _belge(0), "ms")
    assert len(referans[0]) == 6 and referans[1] > 0 and not duz0
    sonuc, duz, kodlar = _tam_pafta_ozet(tmp_path, _belge(seviye), f"blok{seviye}")
    assert sonuc == referans
    assert duz and "TASIYICI_BLOK_DUZLESTIRILDI" in kodlar


def test_tasiyici_duzlestirmede_kaynak_uzerine_yazilmaz(tmp_path):
    path = tmp_path / "blok.dxf"
    _belge(1).saveas(path)
    with KatPaftasi(path, secimler=SECIM, birim_zorla="cm") as kp:
        with pytest.raises(ValueError, match="Taşıyıcı blok"):
            kp.temizle(path)


def test_tek_plan_beyani_tum_cizimi_bolge_olarak_analiz_eder(tmp_path):
    # "Dosya tek plan" beyanı, tüm çizimi kapsayan bölge ile aynı anlamdadır.
    # Önceden bölgesiz yol kiriş etiketlerini ANALIZ_BOLGESI_YOK ile bırakıyordu
    # (G01 zemin: bölgeyle 25 etiket, beyanla 0).
    path = tmp_path / "plan.dxf"
    _belge(2).saveas(path)
    with KatPaftasi(path, secimler=SECIM, birim_zorla="cm", kapsam_onayli=True) as kp:
        r = kp.temizle(tmp_path / "tek_out.dxf")
    assert r.analiz_bolgesi is not None
    assert "TEK_PLAN_TUM_CIZIM_BOLGESI" in {b.kod for b in r.bulgular}
    for aday in r.kiris_adaylari:
        nedenler = aday["kanitlar"]["kaynak_etiket"].get("ret_nedenleri", [])
        assert all(n.get("alt_neden") != "ANALIZ_BOLGESI_YOK" for n in nedenler)
    merkezler = sorted((round(float(x["merkez"][0])), round(float(x["merkez"][1])), x["sinif"])
                       for x in r.dikey_elemanlar)
    assert merkezler == _ozet(tmp_path, _belge(2), "bolge")[0]
