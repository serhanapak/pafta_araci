import ezdxf
import pytest
from pafta.isaret import isaretli_mi, ISARET_PERDE_EKSEN
from pafta.kat import KatPaftasi


def _known_cm_calibration():
    # Physical thresholds are tested under an explicitly known synthetic scale,
    # not under a unit forced on too few, potentially ambiguous columns.
    from pafta.kalibrasyon import KalibrasyonReferansi, kalibrasyon_hesapla
    return kalibrasyon_hesapla([
        KalibrasyonReferansi((0, 0), (600, 0), 600, "cm", "synthetic horizontal reference",
                            kaynak_turu="BAGIMSIZ_FIZIKSEL", fiziksel_olarak_dogrulandigi_beyan_edildi=True),
        KalibrasyonReferansi((0, 0), (0, 400), 400, "cm", "synthetic vertical reference",
                            kaynak_turu="BAGIMSIZ_FIZIKSEL", fiziksel_olarak_dogrulandigi_beyan_edildi=True),
    ], "cm")


def test_perde_oran_ve_kalinlik_kontrolu(tmp_path):
    doc = ezdxf.new("AC1015")
    doc.header["$INSUNITS"] = 5
    doc.layers.add("KOLON")
    doc.layers.add("PERDE")
    msp = doc.modelspace()

    msp.add_lwpolyline([(0, 0), (30, 0), (30, 50), (0, 50)], close=True, dxfattribs={"layer": "KOLON"})
    msp.add_lwpolyline([(600, 0), (630, 0), (630, 50), (600, 50)], close=True, dxfattribs={"layer": "KOLON"})

    # Geçerli perde (30x210 cm), oran yetersiz (30x120 cm), kalınlık yetersiz (20x180 cm)
    msp.add_lwpolyline([(100, 0), (310, 0), (310, 30), (100, 30)], close=True, dxfattribs={"layer": "PERDE"})
    msp.add_lwpolyline([(100, 200), (220, 200), (220, 230), (100, 230)], close=True, dxfattribs={"layer": "PERDE"})
    msp.add_lwpolyline([(100, 400), (280, 400), (280, 420), (100, 420)], close=True, dxfattribs={"layer": "PERDE"})

    giris = tmp_path / "perdeli.dxf"
    cikis = tmp_path / "perdeli_cikis.dxf"
    doc.saveas(giris)

    kp = KatPaftasi(giris, kalibrasyon_sonucu=_known_cm_calibration(), kapsam_onayli=True)
    rapor = kp.temizle(cikis)

    kodlar = [b.kod for b in rapor.bulgular]
    assert rapor.perde_sayisi == 3
    assert rapor.perde_eksen_sayisi == 3
    assert "PERDE_ORAN_YETERSIZ" in kodlar
    assert "PERDE_KALINLIK_YETERSIZ" in kodlar
    thickness = next(item for item in rapor.bulgular if item.kod == "PERDE_KALINLIK_YETERSIZ")
    assert thickness.detay["kontrol_turu"] == "GEOMETRIK_ON_TARAMA"
    assert thickness.detay["kat_yuksekligi"] == "BILINMIYOR"
    assert thickness.detay["uygulanabilirlik"] == "DEGERLENDIRILMEDI"
    assert thickness.detay["uygunluk_sonucu"] == "DEGERLENDIRILMEDI"
    assert "yönetmelik ihlali değildir" in thickness.mesaj


def test_tek_ve_cift_perde_sinir_line_kaydi_fiziksel_perde_sayilmaz(tmp_path):
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.header["$INSUNITS"] = 5
    doc.layers.add("PERDE")
    msp = doc.modelspace()
    first = msp.add_line((0, 0), (0, 300), dxfattribs={"layer": "PERDE"})
    second = msp.add_line((20, 0), (20, 300), dxfattribs={"layer": "PERDE"})
    observations = perdeleri_isle(doc, msp, ["PERDE"], Ayar.olustur("cm"), duzelt=False)
    source = tmp_path / "wall_boundaries.dxf"
    doc.saveas(source)

    report = KatPaftasi(source, birim_zorla="cm").temizle(tmp_path / "wall_boundaries_out.dxf")

    assert report.perde_sayisi == 0
    assert report.perde_cizgi_siniri_kaydi_sayisi == 2
    assert report.perde_eksen_sayisi == 2
    assert {item.kaynak_handle for item in observations.perdeler} == {first.dxf.handle, second.dxf.handle}
    assert all(not item.geometri_dogrulandi for item in observations.perdeler)


def test_min_kolon_kesiti_ve_pafta_hata_katmani(tmp_path):
    doc = ezdxf.new("AC1015")
    doc.header["$INSUNITS"] = 5
    doc.layers.add("KOLON")
    msp = doc.modelspace()

    msp.add_lwpolyline([(0, 0), (25, 0), (25, 50), (0, 50)], close=True, dxfattribs={"layer": "KOLON"})
    msp.add_circle((400, 0), radius=15, dxfattribs={"layer": "KOLON"})

    giris = tmp_path / "kucuk_kolon.dxf"
    cikis = tmp_path / "kucuk_kolon_cikis.dxf"
    doc.saveas(giris)

    kp = KatPaftasi(giris, kalibrasyon_sonucu=_known_cm_calibration(), kapsam_onayli=True)
    rapor = kp.temizle(cikis, gorsel_hata=True)
    adet = kp.hatalari_isaretle(cikis)

    assert len([b for b in rapor.bulgular if b.kod == "KOLON_MIN_KESIT"]) == 2
    assert adet == 2

    sonuc_doc = ezdxf.readfile(cikis)
    hata_daireleri = [e for e in sonuc_doc.modelspace().query("CIRCLE") if e.dxf.layer == "PAFTA_HATA"]
    assert len(hata_daireleri) == 2


def test_perde_analizi_tekrar_calistirildiginda_sayilar_artmaz(tmp_path):
    doc = ezdxf.new("AC1015")
    doc.header["$INSUNITS"] = 5

    doc.layers.add("KOLON")
    doc.layers.add("PERDE")

    msp = doc.modelspace()
    msp.add_lwpolyline(
        [(0, 0), (25, 0), (25, 50), (0, 50)],
        close=True,
        dxfattribs={"layer": "KOLON"},
    )
    msp.add_lwpolyline(
        [(100, 0), (310, 0), (310, 30), (100, 30)],
        close=True,
        dxfattribs={"layer": "PERDE"},
    )

    giris = tmp_path / "perde_giris.dxf"
    cikis1 = tmp_path / "perde_cikis_1.dxf"
    cikis2 = tmp_path / "perde_cikis_2.dxf"
    doc.saveas(giris)

    ilk = KatPaftasi(giris, birim_zorla="cm").temizle(cikis1)
    ikinci = KatPaftasi(cikis1, birim_zorla="cm").temizle(cikis2)

    assert ilk.perde_sayisi == 1
    assert ilk.perde_eksen_sayisi == 1
    assert ikinci.perde_sayisi == 1
    assert ikinci.perde_eksen_sayisi == 1

    sonuc = ezdxf.readfile(cikis2)
    uretilen_eksenler = [
        e for e in sonuc.modelspace().query("LINE")
        if isaretli_mi(e, etiket=ISARET_PERDE_EKSEN)
    ]
    assert len(uretilen_eksenler) == 1


def test_nonorthogonal_closed_vertical_outline_is_retained_without_inferred_section_or_wall_type():
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.layers.add("VERTICAL_STRUCTURAL")
    poly = doc.modelspace().add_lwpolyline(
        [(0, 0), (8, 0), (10, 3), (7, 7), (2, 6), (-1, 3)],
        close=True, dxfattribs={"layer": "VERTICAL_STRUCTURAL"},
    )

    result = perdeleri_isle(
        doc, doc.modelspace(), [], Ayar.olustur("cm"), duzelt=False,
        ortak_katmanlar=["VERTICAL_STRUCTURAL"],
    )

    candidate = next(item for item in result.geometrik_adaylar
                     if poly.dxf.handle == item.get("kaynak_handle"))
    assert candidate["geometrik_sinif"] == "DUZENSIZ"
    assert candidate["sinif"] == "FIZIKSEL_TUR_BELIRSIZ"
    assert candidate["fiziksel_olcu_guveni"] == "YOK"
    assert candidate["kaynak_handle"] == poly.dxf.handle
    assert len(candidate["koseler"]) == 6


def test_self_intersecting_closed_vertical_outline_is_not_promoted_to_geometry_candidate():
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.layers.add("VERTICAL_STRUCTURAL")
    doc.modelspace().add_lwpolyline(
        [(0, 0), (8, 6), (0, 6), (7, 0), (10, 3)],
        close=True, dxfattribs={"layer": "VERTICAL_STRUCTURAL"},
    )

    result = perdeleri_isle(
        doc, doc.modelspace(), [], Ayar.olustur("cm"), duzelt=False,
        ortak_katmanlar=["VERTICAL_STRUCTURAL"],
    )

    assert result.geometrik_adaylar == []


def test_insert_icindeki_line_polyline_ve_hatch_perde_motoruna_ulasir():
    """Doğrudan INSERT çocukları dönüşüm sonrası perde adaylarına aktarılmalı."""
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.layers.add("PERDE")
    block = doc.blocks.new("WALLS")
    poly = block.add_lwpolyline(
        [(0, 0), (30, 0), (30, 180), (0, 180)], close=True,
        dxfattribs={"layer": "0"},
    )
    hatch = block.add_hatch(dxfattribs={"layer": "0"})
    hatch.paths.add_polyline_path(
        [(100, 0), (130, 0), (130, 180), (100, 180)], is_closed=True
    )
    line = block.add_line((200, 0), (200, 180), dxfattribs={"layer": "0"})
    ins = doc.modelspace().add_blockref(
        "WALLS", (1000, 2000), dxfattribs={"layer": "PERDE", "xscale": -1, "yscale": 1, "rotation": 90}
    )

    result = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)

    assert len(result.perdeler) == 3
    assert {p.kaynak_handle for p in result.perdeler} == {poly.dxf.handle, hatch.dxf.handle, line.dxf.handle}
    assert all(p.insert_zinciri == (ins.dxf.handle,) for p in result.perdeler)
    assert all(p.kaynak_insert_handle == ins.dxf.handle for p in result.perdeler)
    assert all(p.yerlesim_kimligi == "" for p in result.perdeler)
    hatch_result = next(p for p in result.perdeler if p.kaynak_handle == hatch.dxf.handle)
    assert hatch_result.geometri_dogrulandi
    assert hatch_result.merkez == pytest.approx((910, 1885))
    assert (hatch_result.kalinlik, hatch_result.uzunluk) == pytest.approx((30, 180))


def test_insert_perde_adayi_ayni_kolon_geometrisini_iki_dikey_kayit_yapmaz(tmp_path):
    doc = ezdxf.new("AC1015")
    doc.layers.add("KOLON")
    doc.layers.add("PERDE")
    boundary = [(0, 0), (30, 0), (30, 180), (0, 180)]
    doc.modelspace().add_lwpolyline(boundary, close=True, dxfattribs={"layer": "KOLON"})
    block = doc.blocks.new("WALL_HATCH")
    hatch = block.add_hatch(dxfattribs={"layer": "PERDE"})
    hatch.paths.add_polyline_path(boundary, is_closed=True)
    doc.modelspace().add_blockref("WALL_HATCH", (0, 0), dxfattribs={"layer": "0"})
    source_handle = hatch.dxf.handle
    path = tmp_path / "same_wall_column.dxf"
    doc.saveas(path)

    report = KatPaftasi(
        path, secimler={"KOLON": ["KOLON"], "PERDE": ["PERDE"]}, birim_zorla="cm"
    ).temizle(tmp_path / "same_wall_column_out.dxf")

    assert report.kolon_sayisi == 1
    assert report.perde_sayisi == 1
    assert len(report.dikey_elemanlar) == 1
    assert report.dikey_elemanlar[0]["sinif"] == "PERDE_ADAYI"  # 30/180: tam 6
    assert report.tekil_dikey_geometri_adedi == 1
    data = report.to_dict()
    assert data["kolon_sayisi"] == 1 and data["perde_sayisi"] == 1
    assert data["tekil_dikey_geometri_adedi"] == 1
    console = report.konsol_raporu()
    assert "motor aday sayaçları: kolon=1 | perde=1" in console
    assert "tekil dikey geometri: 1 aday" in console
    assert "kesin yapı elemanı adedi değildir" in console


def test_ayni_merkezde_farkli_kolon_ve_perde_sinirlari_birlesmez(tmp_path):
    doc = ezdxf.new("AC1015")
    doc.layers.add("KOLON")
    doc.layers.add("PERDE")
    doc.modelspace().add_lwpolyline([(0, 0), (30, 0), (30, 180), (0, 180)], close=True, dxfattribs={"layer": "KOLON"})
    block = doc.blocks.new("DIFFERENT_WALL")
    hatch = block.add_hatch(dxfattribs={"layer": "PERDE"})
    hatch.paths.add_polyline_path([(5, 0), (25, 0), (25, 180), (5, 180)], is_closed=True)
    doc.modelspace().add_blockref("DIFFERENT_WALL", (0, 0), dxfattribs={"layer": "0"})
    path = tmp_path / "different_same_center.dxf"
    doc.saveas(path)

    report = KatPaftasi(
        path, secimler={"KOLON": ["KOLON"], "PERDE": ["PERDE"]}, birim_zorla="cm"
    ).temizle(tmp_path / "different_same_center_out.dxf")

    assert len(report.dikey_elemanlar) == 2
    assert {round(e["kisa_kenar"], 3) for e in report.dikey_elemanlar} == {20, 30}
    assert report.tekil_dikey_geometri_adedi == 2


def test_insert_egik_hatch_geometrisi_sessizce_sayilmaz_uyari_uretir():
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.layers.add("PERDE")
    block = doc.blocks.new("OBLIQUE")
    hatch = block.add_hatch(dxfattribs={"layer": "PERDE", "extrusion": (0, 0.6, 0.8)})
    hatch.paths.add_polyline_path([(0, 0), (30, 0), (30, 180), (0, 180)], is_closed=True)
    doc.modelspace().add_blockref("OBLIQUE", (0, 0), dxfattribs={"layer": "0"})

    result = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)

    assert result.perdeler == []
    assert any(b.kod == "PERDE_HATCH_GECERSIZ" and b.handle == hatch.dxf.handle for b in result.bulgular)


def test_ic_ice_ve_xclipli_perde_insertleri_uyari_ile_disarida_kalir():
    from ezdxf.xclip import XClip
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.layers.add("PERDE")
    leaf = doc.blocks.new("WALL_LEAF")
    leaf.add_lwpolyline([(0, 0), (30, 0), (30, 180), (0, 180)], close=True, dxfattribs={"layer": "PERDE"})
    nested = doc.blocks.new("WALL_NESTED")
    nested.add_blockref("WALL_LEAF", (0, 0), dxfattribs={"layer": "PERDE"})
    doc.modelspace().add_blockref("WALL_NESTED", (0, 0), dxfattribs={"layer": "0"})
    clipped = doc.modelspace().add_blockref("WALL_LEAF", (500, 0), dxfattribs={"layer": "0"})
    XClip(clipped).set_block_clipping_path([(0, 0), (100, 0), (100, 100), (0, 100)])

    result = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)

    assert result.perdeler == []
    codes = {b.kod for b in result.bulgular}
    assert "PERDE_IC_ICE_INSERT_DESTEKLENMIYOR" in codes
    assert "PERDE_INSERT_XCLIP_DESTEKLENMIYOR" in codes


def test_minsert_perde_kaynak_kimligi_her_yerlesimde_ayri():
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.layers.add("PERDE")
    block = doc.blocks.new("M_WALL")
    child = block.add_hatch(dxfattribs={"layer": "PERDE"})
    child.paths.add_polyline_path([(0, 0), (20, 0), (20, 160), (0, 160)], is_closed=True)
    insert = doc.modelspace().add_blockref(
        "M_WALL", (100, 200), dxfattribs={"layer": "0", "row_count": 2,
        "column_count": 3, "row_spacing": 300, "column_spacing": 400},
    )

    result = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)

    assert len(result.perdeler) == 6
    assert {p.kaynak_handle for p in result.perdeler} == {child.dxf.handle}
    assert {p.kaynak_insert_handle for p in result.perdeler} == {insert.dxf.handle}
    assert {p.yerlesim_kimligi for p in result.perdeler} == {
        "r1:c1", "r1:c2", "r1:c3", "r2:c1", "r2:c2", "r2:c3",
    }
    assert all(p.insert_zinciri == (insert.dxf.handle,) for p in result.perdeler)


def test_es_geometri_dedupe_korurken_tum_insert_kaynaklarini_saklar():
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.layers.add("PERDE")
    block = doc.blocks.new("DUP_WALL")
    child = block.add_lwpolyline(
        [(0, 0), (20, 0), (20, 160), (0, 160)], close=True,
        dxfattribs={"layer": "PERDE"},
    )
    first = doc.modelspace().add_blockref("DUP_WALL", (0, 0), dxfattribs={"layer": "0"})
    second = doc.modelspace().add_blockref("DUP_WALL", (0, 0), dxfattribs={"layer": "0"})

    result = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)

    assert len(result.perdeler) == 1
    assert result.perdeler[0].kaynak_handle == child.dxf.handle
    assert {x["ebeveyn_insert_handle"] for x in result.perdeler[0].kaynak_iliskileri} == {
        first.dxf.handle, second.dxf.handle,
    }


def test_ayni_kapali_sinir_hatch_ve_polyline_temsillerini_provenance_ile_birlestirir():
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.layers.add("PERDE")
    boundary = [(0, 0), (30, 0), (30, 180), (0, 180)]
    poly = doc.modelspace().add_lwpolyline(boundary, close=True, dxfattribs={"layer": "PERDE"})
    hatch = doc.modelspace().add_hatch(dxfattribs={"layer": "PERDE"})
    hatch.paths.add_polyline_path(boundary, is_closed=True)

    result = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)

    assert len(result.perdeler) == 1
    assert {relation["cocuk_handle"] for relation in result.perdeler[0].kaynak_iliskileri} == {
        poly.dxf.handle, hatch.dxf.handle,
    }
    assert {relation["entity_turu"] for relation in result.perdeler[0].kaynak_iliskileri} == {
        "LWPOLYLINE", "HATCH",
    }


def test_cakisan_ayni_tur_kapali_konturlar_bagimsiz_kaynaklar_olarak_kalir():
    from pafta.birim import Ayar
    from pafta.perde import perdeleri_isle

    doc = ezdxf.new("AC1015")
    doc.layers.add("PERDE")
    boundary = [(0, 0), (30, 0), (30, 180), (0, 180)]
    first = doc.modelspace().add_lwpolyline(boundary, close=True, dxfattribs={"layer": "PERDE"})
    second = doc.modelspace().add_lwpolyline(boundary, close=True, dxfattribs={"layer": "PERDE"})

    result = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)

    assert len(result.perdeler) == 2
    assert {item.kaynak_handle for item in result.perdeler} == {first.dxf.handle, second.dxf.handle}


def test_bolge_raporu_ozgun_insert_zinciri_ve_json_kimligini_korur(tmp_path):
    import json

    doc = ezdxf.new("AC1015")
    doc.layers.add("PERDE")
    block = doc.blocks.new("REGION_WALL")
    child = block.add_hatch(dxfattribs={"layer": "PERDE"})
    child.paths.add_polyline_path([(0, 0), (20, 0), (20, 160), (0, 160)], is_closed=True)
    insert = doc.modelspace().add_blockref("REGION_WALL", (100, 200), dxfattribs={"layer": "PERDE"})
    source = tmp_path / "region_trace.dxf"
    doc.saveas(source)

    kp = KatPaftasi(
        source, secimler={"PERDE": ["PERDE"]},
        birim_zorla="cm", analiz_bolgesi=(0, 0, 500, 500),
    )
    report = kp.temizle(tmp_path / "region_trace_out.dxf")
    item = report.dikey_elemanlar[0]

    assert report.perde_sayisi == 1
    assert item["handle"] == child.dxf.handle
    assert item["kaynak_handle"] == child.dxf.handle
    assert item["kaynak_insert_handle"] == insert.dxf.handle
    assert item["insert_zinciri"] == [insert.dxf.handle]
    assert item["yerlesim_kimligi"] == ""
    data = json.loads(report.to_json())
    assert data["dikey_elemanlar"][0]["kaynak_insert_handle"] == insert.dxf.handle
    assert "sinif" in data["dikey_elemanlar"][0] and "birim_guveni" in data["dikey_elemanlar"][0]


def test_bolge_izolasyonu_minsert_kaynak_yerlesimlerini_korur(tmp_path):
    doc=ezdxf.new("AC1015"); doc.layers.add("PERDE")
    block=doc.blocks.new("REGION_ARRAY_WALL")
    child=block.add_hatch(dxfattribs={"layer":"PERDE"})
    child.paths.add_polyline_path([(0,0),(20,0),(20,160),(0,160)],is_closed=True)
    insert=doc.modelspace().add_blockref("REGION_ARRAY_WALL",(100,100),dxfattribs={
        "layer":"PERDE","row_count":2,"column_count":3,"row_spacing":300,"column_spacing":300,
    })
    source=tmp_path/"region_array.dxf"; doc.saveas(source)
    report=KatPaftasi(source,secimler={"PERDE":["PERDE"]},birim_zorla="cm",
                      analiz_bolgesi=(0,0,1000,800)).temizle(tmp_path/"region_array_out.dxf")

    assert report.perde_sayisi == 6
    assert report.tekil_dikey_geometri_adedi == 6
    assert {x["handle"] for x in report.dikey_elemanlar} == {child.dxf.handle}
    assert {x["kaynak_insert_handle"] for x in report.dikey_elemanlar} == {insert.dxf.handle}
    assert {x["yerlesim_kimligi"] for x in report.dikey_elemanlar} == {
        "r1:c1","r1:c2","r1:c3","r2:c1","r2:c2","r2:c3",
    }
    assert all(x["insert_zinciri"] == [insert.dxf.handle] for x in report.dikey_elemanlar)
    source_records=[x for x in report.bolge_nesneleri["izlenebilirlik"] if x["kaynak_handle"] == child.dxf.handle]
    assert {x["yerlesim_kimligi"] for x in source_records} == {
        "r1:c1","r1:c2","r1:c3","r2:c1","r2:c2","r2:c3",
    }


def test_kapsam_dogrulanmadan_tbdy_on_taramasi_uretilmez(tmp_path):
    """Risk: bölgesiz karma/mimari paftada TBDY uyarısı (gerçek paftalarda 89 ve 11 adet).

    Aynı geometri: kapsam beyan edilmeden fiziksel ön tarama kapalı ve açık bir
    KAPSAM_DOGRULANMADI bulgusu var; beyan edilince ön tarama eski haliyle çalışır.
    """
    import ezdxf
    giris = tmp_path / "k.dxf"
    doc = ezdxf.new(); doc.header["$INSUNITS"] = 5; doc.layers.add("KOLON")
    for i in range(6):
        doc.modelspace().add_lwpolyline([(i * 500, 0), (i * 500 + 25, 0), (i * 500 + 25, 40), (i * 500, 40)],
                                        close=True, dxfattribs={"layer": "KOLON"})
    doc.saveas(giris)
    kapsamsiz = KatPaftasi(giris, kalibrasyon_sonucu=_known_cm_calibration()).temizle(tmp_path / "a.dxf")
    kodlar = {b.kod for b in kapsamsiz.bulgular}
    assert "KAPSAM_DOGRULANMADI" in kodlar and "KOLON_MIN_KESIT" not in kodlar
    assert kapsamsiz.fiziksel_on_kontrol_durumu == "DEGERLENDIRILEMEDI"
    kapsamli = KatPaftasi(giris, kalibrasyon_sonucu=_known_cm_calibration(), kapsam_onayli=True).temizle(tmp_path / "b.dxf")
    assert sum(b.kod == "KOLON_MIN_KESIT" for b in kapsamli.bulgular) == 6
    assert kapsamsiz.kolon_sayisi == kapsamli.kolon_sayisi == 6
