"""Opt-in algorithm trace of the column and wall engines (pafta.iz, motor "kolon"/"perde").

Each drawing is built so that the reason for its decision is known from the
way it was drawn (too small, wrong ratio, outside the XCLIP, invisible,
duplicate, unusable transform, ...). The tests assert that the trace names
that stage with the measured value and the threshold the engine used, and
that every result is the same with and without tracing (tracing only reads).
"""
import json

import ezdxf
import pytest
from ezdxf.xclip import XClip

from pafta import iz
from pafta.birim import Ayar
from pafta.kolon import kolonlari_isle
from pafta.perde import perdeleri_isle


def _duz(deger):
    if isinstance(deger, float):
        return repr(deger)
    if isinstance(deger, dict):
        return {str(k): _duz(v) for k, v in deger.items()}
    if isinstance(deger, (list, tuple)):
        return [_duz(v) for v in deger]
    if hasattr(deger, "__dataclass_fields__"):
        return {k: _duz(getattr(deger, k)) for k in deger.__dataclass_fields__ if k != "entity"}
    if deger is None or isinstance(deger, (str, int, bool)):
        return deger
    if hasattr(deger, "value"):
        return deger.value
    return repr(deger)


def _kolon_metni(sonuc):
    return json.dumps({"kolonlar": _duz(sonuc.kolonlar), "bulgular": _duz(sonuc.bulgular),
                       "sayaclar": [sonuc.acik_kapatilan, sonuc.cakisik_kolon_sayisi, sonuc.gecersiz_sayisi,
                                    sonuc.cakisik_blok_sayisi, sonuc.sifir_olcek_sayisi]}, sort_keys=True)


def _perde_metni(sonuc):
    return json.dumps({"perdeler": _duz(sonuc.perdeler), "eksenler": _duz(sonuc.eksenler),
                       "bulgular": _duz(sonuc.bulgular), "adaylar": _duz(sonuc.geometrik_adaylar)}, sort_keys=True)


def kolon_izle(cizici, katmanlar=("KOLON",), **hedef):
    """Run the column engine on a fresh drawing without and with tracing; the results must be equal."""
    doc, bilgi = cizici()
    duz = _kolon_metni(kolonlari_isle(doc, doc.modelspace(), list(katmanlar), Ayar.olustur("cm"), duzelt=False))
    doc, bilgi = cizici()
    hedef = {k: (v(bilgi) if callable(v) else v) for k, v in hedef.items()}
    izleyici = iz.Izleyici(motorlar=["kolon"], **hedef)
    with iz.izle(izleyici):
        sonuc = kolonlari_isle(doc, doc.modelspace(), list(katmanlar), Ayar.olustur("cm"), duzelt=False)
    assert _kolon_metni(sonuc) == duz
    assert iz.etkin() is None
    return izleyici, sonuc, bilgi


def perde_izle(cizici, katmanlar=("PERDE",), ortak=None, ayar=None, **hedef):
    doc, bilgi = cizici()
    ayar = ayar or (lambda: Ayar.olustur("cm"))
    duz = _perde_metni(perdeleri_isle(doc, doc.modelspace(), list(katmanlar), ayar(), duzelt=False,
                                      ortak_katmanlar=ortak))
    doc, bilgi = cizici()
    hedef = {k: (v(bilgi) if callable(v) else v) for k, v in hedef.items()}
    izleyici = iz.Izleyici(motorlar=["perde"], **hedef)
    with iz.izle(izleyici):
        sonuc = perdeleri_isle(doc, doc.modelspace(), list(katmanlar), ayar(), duzelt=False,
                               ortak_katmanlar=ortak)
    assert _perde_metni(sonuc) == duz
    return izleyici, sonuc, bilgi


def kayitlar(izleyici, asama=None, karar=None, neden=None):
    return [k for k in izleyici.kayitlar
            if (asama is None or k["asama"] == asama) and (karar is None or k["karar"] == karar)
            and (neden is None or k.get("neden") == neden)]


def _dortgen(msp, x, y, w, h, katman="KOLON", **ek):
    return msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True,
                              dxfattribs={"layer": katman, **ek})


# --------------------------------------------------------------------- kolon

def test_kolon_kucuk_daire_olcu_ve_esikle():
    def ciz():
        doc = ezdxf.new()
        msp = doc.modelspace()
        for i in range(3):
            _dortgen(msp, i * 200, 0, 40, 60)
        daire = msp.add_circle((900, 0), 3, dxfattribs={"layer": "KOLON"})
        return doc, daire.dxf.handle

    izleyici, sonuc, handle = kolon_izle(ciz, handles=lambda h: [h])
    kayit = izleyici.ilk_eleme(handle)
    assert kayit["asama"] == "kucuk_daire" and kayit["neden"] == "KOLON_KUCUK_DAIRE"
    assert kayit["olculen"]["cap"] == 6.0 and kayit["olculen"]["ornek_sayisi"] == 3
    assert kayit["esik"]["cap_alt_siniri"] == pytest.approx(0.25 * 40)
    # Before the size test the circle was read and passed as a candidate.
    assert [k["asama"] for k in izleyici.kayitlar if handle in k["handles"]][:2] == ["kaynak", "daire"]
    assert not any(k.handle == handle for k in sonuc.kolonlar)


def test_kolon_acik_polyline_uc_uzakligi_esikle():
    def ciz():
        doc = ezdxf.new()
        pl = doc.modelspace().add_lwpolyline([(0, 0), (40, 0), (40, 60), (5, 60)], dxfattribs={"layer": "KOLON"})
        return doc, pl.dxf.handle

    izleyici, sonuc, handle = kolon_izle(ciz, handles=lambda h: [h])
    kayit = izleyici.ilk_eleme(handle)
    assert kayit["asama"] == "lwpolyline" and kayit["neden"] == "KOLON_ACIK_KAPATILAMADI"
    assert kayit["olculen"] == pytest.approx(60.2079728939615) and kayit["esik"] == 1.0
    assert not sonuc.kolonlar


def test_kolon_kopya_polyline_tutulan_kayitla():
    def ciz():
        doc = ezdxf.new()
        msp = doc.modelspace()
        ilk = _dortgen(msp, 0, 0, 40, 60)
        ikinci = _dortgen(msp, 0, 0, 40, 60)
        return doc, (ilk.dxf.handle, ikinci.dxf.handle)

    izleyici, sonuc, (ilk, ikinci) = kolon_izle(ciz, handles=lambda h: [h[1]])
    kayit = izleyici.ilk_eleme(ikinci)
    assert kayit["asama"] == "lwpolyline" and kayit["neden"] == "KOLON_CAKISIK"
    assert kayit["ek"]["tutulan_handle"] == ilk
    assert [k.handle for k in sonuc.kolonlar] == [ilk]


def test_kolon_gorunmez_nesne_iste_gorunur_ve_sayilir():
    def ciz():
        doc = ezdxf.new()
        pl = _dortgen(doc.modelspace(), 0, 0, 40, 60, invisible=1)
        return doc, pl.dxf.handle

    izleyici, sonuc, handle = kolon_izle(ciz, handles=lambda h: [h])
    assert kayitlar(izleyici, "kaynak")[0]["ek"]["gorunmez"] is True
    assert kayitlar(izleyici, "lwpolyline", "olculdu")[0]["ek"]["gorunmez"] is True
    # The column engine reads invisible entities (as before the walker); the trace says so.
    assert kayitlar(izleyici, "sonuc", "dahil")
    assert izleyici.ilk_eleme(handle) is None


def _sifir_olcek(ref, ad="xscale"):
    # ezdxf corrects a zero scale on assignment; a file can still carry one.
    ref.dxf.__dict__[ad] = 0.0


def _blok_doc(katman_cocuk="KOLON"):
    doc = ezdxf.new()
    blok = doc.blocks.new("K1")
    cocuk = blok.add_lwpolyline([(0, 0), (40, 0), (40, 60), (0, 60)], close=True,
                                dxfattribs={"layer": katman_cocuk})
    ref = doc.modelspace().add_blockref("K1", (1000, 1000), dxfattribs={"layer": "KOLON"})
    return doc, ref, cocuk


def test_kolon_gecersiz_donusum_durumu_ile():
    def ciz():
        doc, ref, cocuk = _blok_doc()
        _sifir_olcek(ref)
        return doc, (ref.dxf.handle, cocuk.dxf.handle)

    izleyici, sonuc, (ref, cocuk) = kolon_izle(ciz, handles=lambda h: [h[1]])
    kayit = izleyici.ilk_eleme(cocuk)
    assert kayit["asama"] == "blok_donusum" and kayit["neden"] == "BLOK_SIFIR_OLCEK"
    assert kayit["olculen"]["durum"] == "TEKIL" and kayit["olculen"]["xscale"] == 0.0
    assert kayit["esik"]["durum"] == "GECERLI"
    assert not sonuc.kolonlar


def test_kolon_xclip_disinda_kalan_cocuk():
    def ciz():
        doc, ref, cocuk = _blok_doc()
        XClip(ref).set_block_clipping_path([(500, 500), (700, 700)])
        return doc, (ref.dxf.handle, cocuk.dxf.handle)

    izleyici, sonuc, (ref, cocuk) = kolon_izle(ciz, handles=lambda h: [h[1]])
    kayit = izleyici.ilk_eleme(cocuk)
    assert kayit["asama"] == "blok_kirpma" and kayit["neden"] == "KOLON_XCLIP_DISINDA"
    assert kayit["olculen"]["sinif"] == "DISARIDA" and kayit["esik"]["sinif"] == "ICERIDE"
    assert not sonuc.kolonlar
    # The earlier stages say how it got there: walker path, valid transform, measured child.
    sira = [k["asama"] for k in izleyici.kayitlar]
    assert sira.index("blok_okuma_yolu") < sira.index("blok_donusum") < sira.index("blok_cocuk") \
        < sira.index("blok_kirpma")


def test_kolon_katman_0_dis_referanstan_devralinir():
    def ciz():
        doc, ref, cocuk = _blok_doc(katman_cocuk="0")
        return doc, (ref.dxf.handle, cocuk.dxf.handle)

    izleyici, sonuc, (ref, cocuk) = kolon_izle(ciz, handles=lambda h: [h[1]])
    olcum = kayitlar(izleyici, "blok_cocuk", "olculdu")[0]
    assert olcum["ek"]["katman_devralindi"] is True and olcum["ek"]["etkin_katman"] == "KOLON"
    assert olcum["olculen"] == {"kisa_kenar": 40.0, "uzun_kenar": 60.0}
    assert kayitlar(izleyici, "blok_okuma_yolu")[0]["karar"] == "gezgin"
    assert kayitlar(izleyici, "sonuc", "dahil")[0]["olculen"]["olcu_durumu"] == "KESIN"
    assert len(sonuc.kolonlar) == 1


def test_kolon_secili_olmayan_katman_kaynakta_soylenir():
    def ciz():
        doc = ezdxf.new()
        pl = _dortgen(doc.modelspace(), 0, 0, 40, 60, katman="DUVAR")
        return doc, pl.dxf.handle

    izleyici, sonuc, handle = kolon_izle(ciz, handles=lambda h: [h])
    assert [k["asama"] for k in izleyici.kayitlar] == ["kaynak"]
    assert izleyici.kayitlar[0]["neden"] == "KATMAN_SECILI_DEGIL"
    assert izleyici.kayitlar[0]["olculen"]["katman"] == "DUVAR"


def test_kolon_capraz_cizgili_line_dikdortgeni():
    def ciz():
        doc = ezdxf.new()
        msp = doc.modelspace()
        k = [(0, 0), (40, 0), (40, 60), (0, 60)]
        cizgiler = [msp.add_line(k[i], k[(i + 1) % 4], dxfattribs={"layer": "KOLON"}) for i in range(4)]
        kosegen = msp.add_line(k[0], k[2], dxfattribs={"layer": "KOLON"})
        return doc, [c.dxf.handle for c in cizgiler] + [kosegen.dxf.handle]

    izleyici, sonuc, handles = kolon_izle(ciz, handles=lambda h: [h[0]])
    kayit = izleyici.ilk_eleme(handles[0])
    assert kayit["asama"] == "line_dongusu" and kayit["neden"] == "DIS_YOL_KOSELERI_BAGLIYOR"
    assert not sonuc.kolonlar


def test_kolon_kutu_hedefi_baska_elemani_tutmaz():
    def ciz():
        doc = ezdxf.new()
        msp = doc.modelspace()
        _dortgen(msp, 0, 0, 40, 60)
        _dortgen(msp, 5000, 5000, 40, 60)
        return doc, None

    izleyici, sonuc, _ = kolon_izle(ciz, kutu=(-10, -10, 100, 100))
    assert len(sonuc.kolonlar) == 2
    assert {tuple(k["handles"]) for k in kayitlar(izleyici, "sonuc")} and len(kayitlar(izleyici, "sonuc")) == 1


# --------------------------------------------------------------------- perde

def test_perde_oran_esigin_altinda():
    def ciz():
        doc = ezdxf.new()
        pl = _dortgen(doc.modelspace(), 0, 0, 30, 120, katman="PERDE")
        return doc, pl.dxf.handle

    izleyici, sonuc, handle = perde_izle(ciz, handles=lambda h: [h])
    olcum = kayitlar(izleyici, "aday", "olculdu")[0]
    assert olcum["neden"] == "BELIRSIZ" and olcum["olculen"]["oran"] == 4.0
    assert olcum["esik"]["perde_orani"] == 6.0 and olcum["esik"]["esik_dahil"] is True
    son = kayitlar(izleyici, "sonuc", "dahil")[0]
    assert son["neden"] == "BELIRSIZ" and "PERDE_ORAN_YETERSIZ" in son["ek"]["bulgular"]
    assert son["esik"]["perde_min_oran"] == 6.0
    assert [p.sinif for p in sonuc.perdeler] == ["BELIRSIZ"]


def test_perde_ince_kalinlik_esikle():
    def ciz():
        doc = ezdxf.new()
        pl = _dortgen(doc.modelspace(), 0, 0, 15, 300, katman="PERDE")
        return doc, pl.dxf.handle

    izleyici, sonuc, handle = perde_izle(ciz, handles=lambda h: [h])
    son = kayitlar(izleyici, "sonuc", "dahil")[0]
    assert son["neden"] == "PERDE_ADAYI"
    assert son["olculen"]["kalinlik"] == 15.0 and son["esik"]["perde_min_kalinlik"] == 25.0
    assert son["ek"]["bulgular"] == ["PERDE_KALINLIK_YETERSIZ"]


def test_perde_xclip_referansi_cocuk_handle_ile_bulunur():
    def ciz():
        doc = ezdxf.new()
        blok = doc.blocks.new("P1")
        cocuk = blok.add_lwpolyline([(0, 0), (300, 0), (300, 25), (0, 25)], close=True,
                                    dxfattribs={"layer": "PERDE"})
        ref = doc.modelspace().add_blockref("P1", (0, 0), dxfattribs={"layer": "PERDE"})
        XClip(ref).set_block_clipping_path([(0, 0), (100, 100)])
        return doc, cocuk.dxf.handle

    izleyici, sonuc, cocuk = perde_izle(ciz, handles=lambda h: [h])
    kayit = izleyici.ilk_eleme(cocuk)
    assert kayit["asama"] == "blok_kirpma" and kayit["neden"] == "PERDE_INSERT_XCLIP_DESTEKLENMIYOR"
    assert not sonuc.perdeler


def test_perde_gecersiz_donusum():
    def ciz():
        doc = ezdxf.new()
        blok = doc.blocks.new("P1")
        cocuk = blok.add_lwpolyline([(0, 0), (300, 0), (300, 25), (0, 25)], close=True,
                                    dxfattribs={"layer": "PERDE"})
        _sifir_olcek(doc.modelspace().add_blockref("P1", (0, 0), dxfattribs={"layer": "PERDE"}), "yscale")
        return doc, cocuk.dxf.handle

    izleyici, sonuc, cocuk = perde_izle(ciz, handles=lambda h: [h])
    kayit = izleyici.ilk_eleme(cocuk)
    assert kayit["asama"] == "blok_donusum" and kayit["neden"] == "PERDE_INSERT_GECERSIZ"
    assert kayit["olculen"]["durum"] == "TEKIL" and kayit["esik"]["durum"] == "GECERLI"


def test_perde_iki_temsil_birlesir_ayni_tur_ayri_kalir():
    def ciz():
        doc = ezdxf.new()
        msp = doc.modelspace()
        pl = _dortgen(msp, 0, 0, 300, 25, katman="PERDE")
        hatch = msp.add_hatch(dxfattribs={"layer": "PERDE"})
        hatch.paths.add_polyline_path([(0, 0), (300, 0), (300, 25), (0, 25)], is_closed=True)
        ikiz = _dortgen(msp, 0, 0, 300, 25, katman="PERDE")
        return doc, (pl.dxf.handle, hatch.dxf.handle, ikiz.dxf.handle)

    izleyici, sonuc, (pl, hatch, ikiz) = perde_izle(ciz, handles=lambda h: list(h))
    birlesen = kayitlar(izleyici, "cakisma", "birlesti")
    assert [k["neden"] for k in birlesen] == ["BASKA_TEMSIL"] and hatch in birlesen[0]["handles"]
    assert birlesen[0]["ek"]["tutulan_handle"] == pl
    ayri = kayitlar(izleyici, "cakisma", "ayri_tutuldu")
    assert ayri and ikiz in ayri[0]["handles"] and ayri[0]["neden"] == "AYNI_TURDE_BAGIMSIZ_UYE"
    assert len(sonuc.perdeler) == 2


def test_perde_gorunmez_nesne_iste_gorunur():
    def ciz():
        doc = ezdxf.new()
        pl = _dortgen(doc.modelspace(), 0, 0, 300, 25, katman="PERDE", invisible=1)
        return doc, pl.dxf.handle

    izleyici, sonuc, handle = perde_izle(ciz, handles=lambda h: [h])
    assert kayitlar(izleyici, "aday", "olculdu")[0]["ek"]["gorunmez"] is True
    assert kayitlar(izleyici, "sonuc", "dahil")[0]["neden"] == "PERDE_ADAYI"


def _acik_cift(aralik, etiket=None):
    def ciz():
        doc = ezdxf.new()
        msp = doc.modelspace()
        a = msp.add_line((0, 0), (300, 0), dxfattribs={"layer": "PERDE"})
        b = msp.add_line((0, aralik), (300, aralik), dxfattribs={"layer": "PERDE"})
        if etiket:
            msp.add_text(etiket, dxfattribs={"layer": "YAZI", "insert": (100, aralik + 10), "height": 10})
        return doc, (a.dxf.handle, b.dxf.handle)
    return ciz


def test_perde_acik_cift_etiketsiz_kurulmaz():
    izleyici, sonuc, (a, b) = perde_izle(_acik_cift(25), handles=lambda h: [h[0]])
    assert kayitlar(izleyici, "acik_cizgi_cifti", "cift_kuruldu")
    kayit = kayitlar(izleyici, "acik_cizgi_cifti", "elendi", "ETIKET_DESTEGI_YOK")[0]
    assert kayit["olculen"]["kalinlik"] == 25.0 and kayit["esik"]["oran_payi"] == 0.03
    assert {p.tur for p in sonuc.perdeler} == {"LINE"}


def test_perde_acik_cift_etiketle_kurulur():
    izleyici, sonuc, (a, b) = perde_izle(_acik_cift(25, "PB1 (25/300)"), handles=lambda h: [h[0]])
    gecen = kayitlar(izleyici, "acik_cizgi_cifti", "gecti")[0]
    assert gecen["neden"] == "PERDE_ADAYI" and gecen["olculen"]["oran"] == 12.0
    assert b in gecen["handles"]
    assert [p.tur for p in sonuc.perdeler] == ["LINE_PAIR"]


def test_perde_acik_cift_aralik_genislik_disinda():
    izleyici, sonuc, (a, b) = perde_izle(_acik_cift(120), handles=lambda h: [h[0]])
    kayit = izleyici.ilk_eleme(a)
    assert kayit["asama"] == "acik_cizgi_cifti" and kayit["neden"] == "ARALIK_ELEMAN_GENISLIGI_DISINDA"
    assert kayit["olculen"] == 120.0
    lo, hi = kayit["esik"]
    assert lo == pytest.approx(10.0) and hi == pytest.approx(80.0)


def test_perde_ortak_katmanda_kolon_oranli_dikdortgen_kolona_birakilir():
    def ciz():
        doc = ezdxf.new()
        pl = _dortgen(doc.modelspace(), 0, 0, 40, 60, katman="KOLON")
        return doc, pl.dxf.handle

    izleyici, sonuc, handle = perde_izle(ciz, katmanlar=(), ortak=["KOLON"], handles=lambda h: [h])
    kayit = izleyici.ilk_eleme(handle)
    assert kayit["asama"] == "ortak_katman" and kayit["neden"] == "DIKDORTGEN_PERDE_ORANI_ALTINDA"
    assert kayit["olculen"]["oran"] == 1.5 and kayit["esik"]["perde_orani"] == 6.0
    assert sonuc.geometrik_adaylar == []


def test_perde_blok_cocugu_katmani_devralir_ve_okuma_yolu():
    def ciz():
        doc = ezdxf.new()
        blok = doc.blocks.new("P1")
        cocuk = blok.add_lwpolyline([(0, 0), (300, 0), (300, 25), (0, 25)], close=True,
                                    dxfattribs={"layer": "0"})
        doc.modelspace().add_blockref("P1", (50, 50), dxfattribs={"layer": "PERDE"})
        return doc, cocuk.dxf.handle

    izleyici, sonuc, cocuk = perde_izle(ciz, handles=lambda h: [h])
    okundu = kayitlar(izleyici, "blok_cocuk", "okundu")[0]
    assert okundu["ek"]["katman_devralindi"] is True and okundu["ek"]["etkin_katman"] == "PERDE"
    assert [k["karar"] for k in kayitlar(izleyici, "blok_okuma_yolu")] == ["gezgin"]
    assert kayitlar(izleyici, "sonuc", "dahil")[0]["neden"] == "PERDE_ADAYI"


def test_iz_kapaliyken_kayit_yok_ve_sonuclar_ayni():
    doc, _ = _acik_cift(25, "PB1 (25/300)")()
    assert iz.etkin() is None
    sonuc = perdeleri_isle(doc, doc.modelspace(), ["PERDE"], Ayar.olustur("cm"), duzelt=False)
    assert len(sonuc.perdeler) == 1


# ------------------------------------------------------------- fixed bug

# Fixed 2026-12-13 (was a strict xfail): on a shared column/wall layer a valid
# rectangular HATCH below the wall ratio (a column hatch) was reported as
# PERDE_HATCH_SINIRI_DESTEKLENMIYOR; the same rectangle as an LWPOLYLINE got no
# finding. The finding is now kept for boundaries that really are unresolved.
def test_hata_ortak_katmanda_kolon_taramasi_cozulemedi_denmez():
    doc = ezdxf.new()
    msp = doc.modelspace()
    hatch = msp.add_hatch(dxfattribs={"layer": "KOLON"})
    hatch.paths.add_polyline_path([(0, 0), (40, 0), (40, 60), (0, 60)], is_closed=True)
    sonuc = perdeleri_isle(doc, msp, [], Ayar.olustur("cm"), duzelt=False, ortak_katmanlar=["KOLON"])
    assert [b.kod for b in sonuc.bulgular] == []


def test_ortak_katmanda_cozulemeyen_tarama_uyarisi_korunur():
    """The fix above must not silence real cases: a self-crossing boundary and a two-path hatch keep their findings."""
    doc = ezdxf.new()
    msp = doc.modelspace()
    kesisen = msp.add_hatch(dxfattribs={"layer": "KOLON"})
    kesisen.paths.add_polyline_path([(0, 0), (40, 60), (40, 0), (0, 60)], is_closed=True)
    iki = msp.add_hatch(dxfattribs={"layer": "KOLON"})
    iki.paths.add_polyline_path([(100, 0), (140, 0), (140, 60), (100, 60)], is_closed=True)
    iki.paths.add_polyline_path([(110, 10), (120, 10), (120, 20), (110, 20)], is_closed=True)
    sonuc = perdeleri_isle(doc, msp, [], Ayar.olustur("cm"), duzelt=False, ortak_katmanlar=["KOLON"])
    assert sorted(b.kod for b in sonuc.bulgular) == ["PERDE_HATCH_COKLU_SINIR_DESTEKLENMIYOR",
                                                     "PERDE_HATCH_SINIRI_DESTEKLENMIYOR"]
