"""Algorithm tracing in the shared modules: walker, region, unit, label scale, clusters, axes.

Each case builds a small synthetic drawing whose reason is known by
construction, runs the module with and without a tracer and checks that

* the result is the same object value either way (tracing never decides), and
* the trace names the stage, the module's own reason code and, where the
  module has one, the measured value and the threshold.

Synthetic drawings only: a trace here says nothing about accuracy on real sheets.
"""
import json
import random

import ezdxf
import pytest
from ezdxf.xclip import XClip

from pafta import blok_gezgini as bg
from pafta import iz
from pafta.aks import kaynak_akslari_oku
from pafta.birim import Ayar, birim_tahmin
from pafta.bolge import bolge_belgesi_olustur
from pafta.cizim_kume import cizim_kumelerini_bul
from pafta.etiket_olcek import etiket_olcek_onerisi, kume_olcek_onerileri


def _izli(islem, **hedef):
    t = iz.Izleyici(**hedef)
    with iz.izle(t):
        sonuc = islem()
    return sonuc, t


def _kayitlar(t, motor, asama=None, neden=None):
    return [k for k in t.kayitlar if k["motor"] == motor and (asama is None or k["asama"] == asama)
            and (neden is None or k.get("neden") == neden)]


# --- walker -------------------------------------------------------------------------------

def _olaylar(olaylar):
    return [(type(o).__name__, getattr(o, "neden", None), o.tur, o.kaynak_handle, o.zincir, o.yerlesim)
            for o in olaylar]


def _gezgin_cizimi():
    doc = ezdxf.new()
    dongu = doc.blocks.new("DONGU")
    dongu.add_line((0, 0), (1, 0))
    dongu.add_blockref("DONGU", (5, 0))                  # reaches itself
    ic3 = doc.blocks.new("IC3")
    ic3.add_line((0, 0), (1, 0))
    ic2 = doc.blocks.new("IC2")
    ic2.add_blockref("IC3", (0, 0))
    ic1 = doc.blocks.new("IC1")
    ic1.add_blockref("IC2", (0, 0))
    gizli = doc.blocks.new("GIZLI")
    g = gizli.add_line((0, 0), (1, 1))
    g.dxf.invisible = 1
    gizli.add_circle((0, 0), 1)
    msp = doc.modelspace()
    refs = {
        "dongu": msp.add_blockref("DONGU", (0, 0)),
        "derin": msp.add_blockref("IC1", (100, 0)),
        "gizli": msp.add_blockref("GIZLI", (200, 0)),
        "dizi": msp.add_blockref("GIZLI", (300, 0)),
    }
    refs["dizi"].grid(size=(4, 5), spacing=(10, 10))
    return doc, refs, g.dxf.handle


def test_gezgin_dongu_ve_derinlik_ayri_ayri_izlenir_olaylar_ayni():
    doc, refs, _ = _gezgin_cizimi()
    politika = bg.Politika(azami_derinlik=1)
    for ad in ("dongu", "derin"):
        yalin = _olaylar(bg.blok_yapraklari(refs[ad], politika))
        izli, t = _izli(lambda: _olaylar(bg.blok_yapraklari(refs[ad], politika)))
        assert izli == yalin
        (kayit,) = _kayitlar(t, "gezgin", "atlanan", "dongu_veya_derinlik")
        assert kayit["karar"] == "elendi" and kayit["esik"] == 1
        assert kayit["ek"]["ayrim"] == ("dongu" if ad == "dongu" else "derinlik")
        assert kayit["olculen"]["dongu"] is (ad == "dongu")
        assert refs[ad].dxf.handle in kayit["handles"]          # the chain of the skipped reference


def test_gezgin_gorunmez_yaprak_hucre_siniri_ve_butce():
    doc, refs, gizli_handle = _gezgin_cizimi()
    yalin = _olaylar(bg.blok_yapraklari(refs["gizli"]))
    izli, t = _izli(lambda: _olaylar(bg.blok_yapraklari(refs["gizli"])))
    assert izli == yalin
    (kayit,) = _kayitlar(t, "gezgin", "atlanan", "gorunmez")
    assert kayit["handles"][0] == gizli_handle and kayit["ek"]["tur"] == "LINE"
    assert t.ilk_eleme(gizli_handle) is kayit

    kucuk = bg.Politika(azami_hucre=10)
    _, t = _izli(lambda: list(bg.blok_yapraklari(refs["dizi"], kucuk)))
    (kayit,) = _kayitlar(t, "gezgin", "atlanan", "minsert_izgarasi_cok_buyuk")
    assert kayit["olculen"] == 20 and kayit["esik"] == 10

    dar = bg.Politika(azami_yaprak=3)
    yalin = _olaylar(bg.blok_yapraklari(refs["dizi"], dar))
    izli, t = _izli(lambda: _olaylar(bg.blok_yapraklari(refs["dizi"], dar)))
    assert izli == yalin and yalin[-1][1] == "butce_asildi"
    (kayit,) = _kayitlar(t, "gezgin", "butce")
    assert kayit["neden"] == "butce_asildi" and kayit["esik"] == 3


def test_gezgin_kutu_hedefi_referans_konumuna_bakar():
    doc, refs, _ = _gezgin_cizimi()
    politika = bg.Politika(azami_derinlik=1)
    _, t = _izli(lambda: [list(bg.blok_yapraklari(r, politika)) for r in refs.values()], kutu=(90, -5, 110, 5))
    assert {k["neden"] for k in t.kayitlar} == {"dongu_veya_derinlik"}
    assert all(k["ek"]["ayrim"] == "derinlik" for k in t.kayitlar)


def test_gezgin_iz_kapaliyken_kayit_yok_ve_varsayilan_kapali():
    doc, refs, _ = _gezgin_cizimi()
    assert iz.etkin() is None
    list(bg.modelspace_yapraklari(doc))      # no tracer: nothing to record into, nothing raised


# --- region builder -----------------------------------------------------------------------

def _bolge_cizimi():
    doc = ezdxf.new()
    doc.layers.add("KOLON")
    msp = doc.modelspace()
    ic = msp.add_line((10, 10), (20, 10))
    kesen = msp.add_line((90, 50), (150, 50))
    disari = msp.add_circle((500, 500), 5)
    blok = doc.blocks.new("K")
    blok.add_lwpolyline([(0, 0), (3, 0), (3, 5), (0, 5)], close=True, dxfattribs={"layer": "KOLON"})
    # width 3e-9 at x = 1e12: below what the coordinates can resolve (pafta.donusum COZUNURLUK_ALTI)
    gecersiz = msp.add_blockref("K", (1e12, 50), dxfattribs={"xscale": 1e-9})
    kirpik = msp.add_blockref("K", (60, 60))
    XClip(kirpik).set_block_clipping_path([(0, 0), (1, 0), (1, 1), (0, 1)])
    iyi = msp.add_blockref("K", (30, 30))
    return doc, {"ic": ic, "kesen": kesen, "disari": disari, "gecersiz": gecersiz, "kirpik": kirpik, "iyi": iyi}


def _bolge_ozeti(sonuc):
    hedef, bilgi = sonuc
    return json.dumps(bilgi, sort_keys=True, default=str), [(e.dxftype(), e.dxf.layer) for e in hedef.modelspace()]


def test_bolge_alinan_ve_dislanan_nedenleri_izlenir_sonuc_ayni():
    doc, n = _bolge_cizimi()
    bolge = (0, 0, 100, 100)
    yalin = _bolge_ozeti(bolge_belgesi_olustur(doc, bolge))
    sonuc, t = _izli(lambda: bolge_belgesi_olustur(doc, bolge))
    assert _bolge_ozeti(sonuc) == yalin

    def ilk(entity):
        return next(k for k in t.kayitlar if entity.dxf.handle in k["handles"])

    assert ilk(n["ic"])["karar"] == "gecti" and ilk(n["ic"])["asama"] == "kutu"
    kesen = ilk(n["kesen"])
    assert (kesen["neden"], kesen["asama"], kesen["olculen"], kesen["esik"]) == (
        "siniri_kesen", "kutu", [90.0, 50.0, 150.0, 50.0], [0, 0, 100, 100])
    assert ilk(n["disari"])["neden"] == "tamamen_disarida"
    assert ilk(n["gecersiz"])["neden"] == "gecersiz_insert" and ilk(n["gecersiz"])["asama"] == "insert"
    assert ilk(n["kirpik"])["neden"] == "xclip_desteklenmiyor"
    tasiyici = [k for k in _kayitlar(t, "bolge", "tasiyici") if n["iyi"].dxf.handle in k["handles"]]
    assert tasiyici and tasiyici[0]["olculen"] == 1 and tasiyici[0]["esik"] == 2
    # the trace never replaces the report's own record
    assert any(r["neden"] == "siniri_kesen" for r in sonuc[1]["izlenebilirlik"])


def test_bolge_handle_hedefi_yalniz_o_nesneyi_tutar():
    doc, n = _bolge_cizimi()
    _, t = _izli(lambda: bolge_belgesi_olustur(doc, (0, 0, 100, 100)), handles=[n["kesen"].dxf.handle])
    assert [k["neden"] for k in t.kayitlar] == ["siniri_kesen"]
    assert t.ilk_eleme(n["kesen"].dxf.handle)["asama"] == "kutu"


# --- unit ---------------------------------------------------------------------------------

def _birim_cizimi(baslik):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = baslik
    msp = doc.modelspace()
    for i in range(6):
        x = i * 400.0
        msp.add_lwpolyline([(x, 0), (x + 30, 0), (x + 30, 50), (x, 50)], close=True, dxfattribs={"layer": "KOLON"})
    msp.add_lwpolyline([(0, 0), (5, 0), (2, 3)], close=True, dxfattribs={"layer": "KOLON"})   # not a rectangle
    return doc


@pytest.mark.parametrize("baslik, beklenen, neden", [(5, "cm", "cm"), (4, None, "BIRIM_BASLIK_UYUSMUYOR")])
def test_birim_karari_ve_kanitlar_izlenir_sonuc_ayni(baslik, beklenen, neden):
    doc = _birim_cizimi(baslik)
    yalin = birim_tahmin(doc, ["KOLON"])
    sonuc, t = _izli(lambda: birim_tahmin(doc, ["KOLON"]))
    assert repr(sonuc) == repr(yalin) and sonuc.birim == beklenen
    assert len(_kayitlar(t, "birim", "kanit")) == 7
    assert [k["neden"] for k in _kayitlar(t, "birim", "kanit") if k["karar"] == "elendi"] == ["DIKDORTGEN_DEGIL"]
    assert _kayitlar(t, "birim", "baslik")[0]["olculen"] == baslik
    (aday,) = _kayitlar(t, "birim", "aday")
    assert aday["olculen"]["dagilim"] == {"cm": 6}
    (karar,) = _kayitlar(t, "birim", "karar")
    assert karar["neden"] == neden and karar["karar"] == ("secildi" if beklenen else "durdu")


def test_birim_yetersiz_ornek_esigi_kaydedilir():
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 5
    doc.modelspace().add_lwpolyline([(0, 0), (30, 0), (30, 50), (0, 50)], close=True)
    sonuc, t = _izli(lambda: birim_tahmin(doc))
    assert sonuc.birim is None
    (karar,) = _kayitlar(t, "birim", "karar")
    assert karar["neden"] == "BIRIM_BELIRSIZ" and karar["esik"] == {"MIN_ORNEK": 5}
    assert karar["olculen"]["bagimsiz"] == 1


# --- label scale --------------------------------------------------------------------------

OLCEK = 5000.0


def _etiket_cizimi(kodlar):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = 1
    msp = doc.modelspace()
    for i, kod in enumerate(kodlar):
        x, w, h = i * 500 / OLCEK, 30 / OLCEK, 70 / OLCEK
        msp.add_lwpolyline([(x, 0), (x + w, 0), (x + w, h), (x, h)], close=True, dxfattribs={"layer": "COLUMN"})
        msp.add_text(f"{kod} (30/70)", dxfattribs={"insert": (x + w * 1.5, h / 2)})
    msp.add_text("70 x 90 KOMODIN", dxfattribs={"insert": (50, 50)})
    return doc


def test_etiket_olcegi_onerisi_izlenir_sonuc_ayni():
    doc = _etiket_cizimi([f"S{i}" for i in range(6)])
    yalin = etiket_olcek_onerisi(doc)
    sonuc, t = _izli(lambda: etiket_olcek_onerisi(doc))
    assert sonuc == yalin and sonuc.durum == "ONERI" and sonuc.cm_per_birim == OLCEK
    assert len([k for k in _kayitlar(t, "etiket", "eslesme") if k["karar"] == "eslesti"]) == 6
    assert _kayitlar(t, "etiket", "etiket", "ELEMAN_ETIKETI_DEGIL")
    oneri = [k for k in _kayitlar(t, "etiket", "karar") if k["karar"] == "ONERI"]
    assert oneri and oneri[0]["olculen"]["kimlik"] == 6 and oneri[0]["esik"] == 5
    assert _kayitlar(t, "etiket", "capraz_temsil")[0]["karar"] == "gecti"
    assert _kayitlar(t, "etiket", "sonuc")[-1]["neden"] == "ONERI"


def test_etiket_olcegi_kimlik_sarti_izlenir():
    doc = _etiket_cizimi(["P9"] * 6)            # one coded label repeated: one element type
    yalin = etiket_olcek_onerisi(doc)
    sonuc, t = _izli(lambda: etiket_olcek_onerisi(doc))
    assert sonuc == yalin and sonuc.durum == "YETERSIZ"
    (kayit,) = _kayitlar(t, "etiket", "karar", "KIMLIK_SARTI")
    assert kayit["olculen"] == 1 and kayit["esik"] == 5 and kayit["ek"]["konum"] == 6


# --- clusters -----------------------------------------------------------------------------

def _kume_cizimi():
    doc = ezdxf.new()
    msp = doc.modelspace()
    for ox in (0.0, 5000.0):
        for i in range(12):
            msp.add_line((ox + i * 50, 0), (ox + i * 50, 600))
            msp.add_line((ox, i * 50), (ox + 600, i * 50))
        for i in range(5):
            x, w, h = ox + i * 100 + 10, 30 / OLCEK, 70 / OLCEK
            msp.add_text(f"S{i} (30/70)", dxfattribs={"insert": (ox + 20 + i * 100, 620), "height": 10})
    # sheet frame drawn in short pieces (one long side would be left out as a long piece)
    kenar = [(x, -500.0) for x in range(-500, 6100, 300)] + [(6100.0, y) for y in range(-500, 1200, 300)]
    kenar += [(x, 1200.0) for x in range(6100, -500, -300)] + [(-500.0, y) for y in range(1200, -500, -300)]
    msp.add_lwpolyline(kenar, close=True)
    msp.add_line((-300, 900), (5900, 900))                                                    # long panel line
    return doc


def test_kume_olusumu_cerceve_ve_uzun_parca_izlenir_sonuc_ayni():
    doc = _kume_cizimi()
    yalin = cizim_kumelerini_bul(doc)
    sonuc, t = _izli(lambda: cizim_kumelerini_bul(doc))
    assert sonuc.kumeler == yalin.kumeler and sonuc.cerceveler == yalin.cerceveler and len(sonuc.kumeler) == 2
    (hucre,) = _kayitlar(t, "kume", "hucre")
    assert hucre["olculen"] == 60.0 and hucre["neden"] == "YAZI_YUKSEKLIGI"
    assert _kayitlar(t, "kume", "uzun_parca", "UZUN_PARCA")
    assert [k["karar"] for k in _kayitlar(t, "kume", "cerceve")] == ["cerceve_cikarildi"]
    assert len(_kayitlar(t, "kume", "kume")) == 2

    yalin_oneri = kume_olcek_onerileri(doc, yalin)
    oneri, t = _izli(lambda: kume_olcek_onerileri(doc, yalin))
    assert oneri == yalin_oneri
    kume_kayitlari = _kayitlar(t, "kume", "olcek_onerisi")
    assert len(kume_kayitlari) == 2 and {k["neden"] for k in kume_kayitlari} == {"YETERSIZ"}


# --- axes ---------------------------------------------------------------------------------

def _aks_cizimi():
    doc = ezdxf.new()
    doc.layers.add("AKS")
    msp = doc.modelspace()
    for i, ad in enumerate("ABC"):
        x = i * 500.0
        msp.add_line((x, 0), (x, 2000), dxfattribs={"layer": "AKS"})
        msp.add_circle((x, -50), 50, dxfattribs={"layer": "AKS"})
        msp.add_text(ad, dxfattribs={"layer": "AKS", "insert": (x - 10, -60), "height": 20})
    for j in range(3):
        msp.add_line((0, j * 900.0), (1200, j * 900.0), dxfattribs={"layer": "AKS"})
    egik = msp.add_line((0, 0), (300, 400), dxfattribs={"layer": "AKS"})
    return doc, egik


def _aks_ozeti(sonuc):
    from testler.test_aks_gezgin_baglantisi import _kayit
    return json.dumps(_kayit(sonuc), sort_keys=True)


def test_aks_okuma_adaylari_etiket_ve_egik_cizgi_izlenir_sonuc_ayni():
    doc, egik = _aks_cizimi()
    yalin = _aks_ozeti(kaynak_akslari_oku(doc, doc.modelspace(), ["AKS"], Ayar.olustur("cm")))
    sonuc, t = _izli(lambda: kaynak_akslari_oku(doc, doc.modelspace(), ["AKS"], Ayar.olustur("cm")))
    assert _aks_ozeti(sonuc) == yalin
    assert t.ilk_eleme(egik.dxf.handle)["neden"] == "AKS_EGIK_GEOMETRI_DESTEKLENMIYOR"
    assert t.ilk_eleme(egik.dxf.handle)["asama"] == "cizgi"
    assert len([k for k in _kayitlar(t, "aks", "cizgi") if k["karar"] == "aday"]) == 6
    assert len(_kayitlar(t, "aks", "balon")) == 3
    etiketli = [k for k in _kayitlar(t, "aks", "etiket_atama") if k["karar"] == "eslesti"]
    assert sorted(k["olculen"]["etiketler"][0] for k in etiketli) == ["A", "B", "C"]
    assert {a["etiket"] for a in sonuc.kaynak_akslar if a["yon"] == "D"} == {"A", "B", "C"}


def test_aks_bolge_disi_cizgi_ve_tahmin_izlenir():
    doc, _ = _aks_cizimi()
    from pafta.aks import akslari_isle
    bolge = (-100, -200, 600, 2100)
    yalin = _aks_ozeti(kaynak_akslari_oku(doc, doc.modelspace(), ["AKS"], Ayar.olustur("cm"), bolge=bolge))
    sonuc, t = _izli(lambda: kaynak_akslari_oku(doc, doc.modelspace(), ["AKS"], Ayar.olustur("cm"), bolge=bolge))
    assert _aks_ozeti(sonuc) == yalin
    disari = [k for k in _kayitlar(t, "aks", "bolge") if k.get("neden") == "BOLGE_DISI"]
    assert len(disari) == 1 and disari[0]["esik"] == list(bolge)          # the C axis at x = 1000
    ayar = Ayar.olustur("cm")
    merkez = [(0.0, 0.0), (500.0, 0.0), (0.0, 900.0)]
    tahmin_yalin = akslari_isle(doc, doc.modelspace(), merkez, ayar, duzelt=False)
    tahmin, t = _izli(lambda: akslari_isle(doc, doc.modelspace(), merkez, ayar, duzelt=False))
    assert (tahmin.xs, tahmin.ys, tahmin.bos_kesisim) == (tahmin_yalin.xs, tahmin_yalin.ys, tahmin_yalin.bos_kesisim)
    assert _kayitlar(t, "aks", "tahmin")[-1]["olculen"] == {"bos": 1, "dolu": 3}


# --- the recorded walker/axis digests hold with a tracer that keeps everything --------------

def test_aks_altin_kaydi_iz_acikken_de_ayni():
    from testler import test_aks_gezgin_baglantisi as altin
    yalin, _ = altin._ozetler(adet=altin.DILIM * 2, bellek=True)
    t = iz.Izleyici(azami_kayit=10_000_000)
    with iz.izle(t):
        izli, _ = altin._ozetler(adet=altin.DILIM * 2, bellek=True)
    assert izli == yalin and len(t.kayitlar) > 1000 and not t.kesildi


def test_rastgele_cizimlerde_bolge_ve_gezgin_iz_acik_kapali_ayni():
    rng = random.Random(7)
    for _ in range(6):
        doc = ezdxf.new()
        doc.layers.add("KOLON")
        blok = doc.blocks.new("B")
        blok.add_lwpolyline([(0, 0), (4, 0), (4, 6), (0, 6)], close=True, dxfattribs={"layer": "KOLON"})
        blok.add_text("S1 40/60", dxfattribs={"insert": (0, -2), "height": 1})
        g = blok.add_line((0, 0), (1, 0))
        g.dxf.invisible = int(rng.random() < 0.5)
        msp = doc.modelspace()
        for _ in range(40):
            r = msp.add_blockref("B", (rng.uniform(0, 200), rng.uniform(0, 200)),
                                 dxfattribs={"rotation": rng.choice((0, 90, 33)),
                                             "yscale": rng.choice((1.0, 1.0, 2.0, 0.0))})
            if rng.random() < 0.1:
                r.grid(size=(2, 3), spacing=(10, 10))
        bolge = (rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(100, 200), rng.uniform(100, 200))
        yalin = (_bolge_ozeti(bolge_belgesi_olustur(doc, bolge)), _olaylar(bg.modelspace_yapraklari(doc)))
        izli, t = _izli(lambda: (_bolge_ozeti(bolge_belgesi_olustur(doc, bolge)),
                                 _olaylar(bg.modelspace_yapraklari(doc))))
        assert izli == yalin and t.kayitlar
