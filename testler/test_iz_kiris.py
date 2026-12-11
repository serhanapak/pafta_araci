"""Algorithm tracing of the beam engine (pafta/iz.py, motor "kiris").

Synthetic drawings in which the reason a candidate is lost is known by
construction; the trace must name that stage, the measured value and the
threshold. Tracing must not change the result: the full engine result and
the full analysis report are compared with and without a tracer.

Synthetic inputs only: nothing here measures accuracy on real sheets.
"""
import json

import ezdxf
import pytest

from pafta import iz
from pafta.birim import Ayar
from pafta.kiris import kirisleri_isle
from tools.kiris_altin_kayit import _motor_kanonik

BOLGE = (-200, -200, 1200, 600)


def _cizim(cizgiler, etiketler=(), katman="KIRIS"):
    doc = ezdxf.new()
    msp = doc.modelspace()
    handles = [msp.add_line(a, b, dxfattribs={"layer": katman}).dxf.handle for a, b in cizgiler]
    for metin, konum in etiketler:
        msp.add_text(metin, dxfattribs={"layer": katman, "height": 8, "insert": konum})
    return doc, handles


def _kos(doc, izleyici=None, **kw):
    kw.setdefault("kaynak_doc", doc)
    kw.setdefault("analiz_bolgesi", BOLGE)
    calis = lambda: kirisleri_isle(doc, doc.modelspace(), ["KIRIS"], kw.pop("merkezler", []),
                                   Ayar.olustur("cm"), duzelt=False, **kw)
    if izleyici is None:
        return calis()
    with iz.izle(izleyici):
        return calis()


def _kayitlar(izleyici, asama=None, karar=None, neden=None):
    return [k for k in izleyici.kayitlar
            if (asama is None or k["asama"] == asama) and (karar is None or k["karar"] == karar)
            and (neden is None or k.get("neden") == neden)]


def test_izleyici_yokken_etkin_none():
    assert iz.etkin() is None


def test_cok_genis_cift_genislik_siniri_olcum_ve_esikle_izlenir():
    doc, (a, b) = _cizim([((0, 0), (400, 0)), ((0, 100), (400, 100))])
    z = iz.Izleyici(handles=[a])
    sonuc = _kos(doc, z)
    assert sonuc.guvenilir_adaylar == []
    red = _kayitlar(z, "cift_kenari", "cift_reddedildi", "GENISLIK_UST_SINIRI_ASILDI")
    assert len(red) == 1 and set(red[0]["handles"]) >= {a, b}
    assert red[0]["olculen"]["uc_ofsetleri"] == [100.0, 100.0]
    assert red[0]["esik"]["en_max"] == pytest.approx(80.0, rel=1e-6)
    ilk = z.ilk_eleme(a)
    assert ilk["asama"] == "eslestirme_sonu" and ilk["neden"] == "KIRIS_TEK_CIZGI_BELIRSIZ"
    assert _kayitlar(z, "nihai_sinif")[0]["neden"] == "BELIRSIZ"


def test_dar_cift_alt_genislik_siniri_izlenir():
    doc, (a, _b) = _cizim([((0, 0), (400, 0)), ((0, 5), (400, 5))])
    z = iz.Izleyici(handles=[a])
    _kos(doc, z)
    red = _kayitlar(z, "cift_kenari", "cift_reddedildi", "GENISLIK_ALT_SINIRIN_ALTINDA")
    assert len(red) == 1
    assert red[0]["olculen"]["genislik"] == pytest.approx(5.0)
    assert red[0]["esik"]["en_min"] == pytest.approx(10.0, rel=1e-6)
    assert red[0]["kosul"].startswith("genislik >= kiris_en_min")


def test_paralel_olmayan_cift_aci_farki_ve_esikle_izlenir():
    import math
    aci = math.radians(0.3)
    doc, (a, _b) = _cizim([((0, 0), (400, 0)), ((0, 30), (400 * math.cos(aci), 30 + 400 * math.sin(aci)))])
    z = iz.Izleyici(handles=[a])
    sonuc = _kos(doc, z)
    assert sonuc.guvenilir_adaylar == []
    red = _kayitlar(z, "cift_kenari", "cift_reddedildi", "PARALEL_DEGIL")
    assert len(red) == 1
    assert red[0]["olculen"]["aci_farki_derece"] == pytest.approx(0.3, abs=1e-6)
    assert red[0]["esik"]["aci_derece"] == 0.25
    assert z.ilk_eleme(a)["asama"] == "eslestirme_sonu"


@pytest.mark.parametrize("ikinci, neden, kaydirma", [
    (((50, 30), (450, 30)), "IKI_UC_KAYDIRILMIS", [50.0, 50.0]),
    (((0, 30), (450, 30)), "KAYDIRILMIS_UC_DESTEKSIZ", [0.0, 50.0]),
])
def test_uclari_kaydirilmis_cift_kapak_siniriyla_izlenir(ikinci, neden, kaydirma):
    doc, (a, _b) = _cizim([((0, 0), (400, 0)), ikinci])
    z = iz.Izleyici(handles=[a])
    _kos(doc, z)
    red = _kayitlar(z, "cift_kenari", "cift_reddedildi", neden)
    assert len(red) == 1
    assert red[0]["olculen"]["uc_kaydirmalari"] == kaydirma
    assert red[0]["esik"]["kapak_siniri"] == pytest.approx(30.0, rel=1e-3)


def test_on_eleme_kapak_sinirini_da_izler():
    doc, (a, _b) = _cizim([((0, 0), (400, 0)), ((100, 30), (500, 30))])
    z = iz.Izleyici(handles=[a])
    _kos(doc, z)
    red = _kayitlar(z, "cift_kenari", "cift_reddedildi", "UCLAR_KAYDIRILMIS")
    assert red[0]["olculen"]["uc_kaydirmalari"] == [100.0, 100.0]
    assert red[0]["esik"]["en_genis_kapak_siniri"] == pytest.approx(80.0, rel=1e-3)


def test_etiketsiz_cift_etiket_eslestirmede_kaynak_ret_nedeniyle_izlenir():
    doc, (a, b) = _cizim([((0, 0), (400, 0)), ((0, 30), (400, 30))])
    z = iz.Izleyici(handles=[a])
    sonuc = _kos(doc, z)
    assert len(sonuc.guvenilir_adaylar) == 1
    kayit = _kayitlar(z, "etiket_eslestirme")
    assert len(kayit) == 1 and kayit[0]["karar"] == "eslesmedi"
    assert kayit[0]["neden"] == sonuc.guvenilir_adaylar[0]["kanitlar"]["kaynak_etiket"]["durum"] == "BELIRSIZ"
    assert kayit[0]["ek"]["ret_nedenleri"] == sonuc.guvenilir_adaylar[0]["kanitlar"]["kaynak_etiket"]["ret_nedenleri"]
    assert z.ilk_eleme(a) is None                 # not lost: a reliable pair without a tag
    eslesti = _kayitlar(z, "cift_secimi", "eslesti")
    assert eslesti and eslesti[0]["neden"] == "TAM_ORTUSEN_TEKIL_CIFT"


def test_etiketli_cift_etiket_handle_ile_izlenir():
    doc, (a, b) = _cizim([((0, 0), (400, 0)), ((0, 30), (400, 30))], [("K101 30/50", (150, 12))])
    etiket = next(iter(doc.modelspace().query("TEXT"))).dxf.handle
    z = iz.Izleyici(handles=[a, etiket])
    sonuc = _kos(doc, z)
    assert sonuc.guvenilir_adaylar[0]["kanitlar"]["kaynak_etiket"]["durum"] == "KAYNAKTA_ESLESTI"
    okuma = _kayitlar(z, "etiket_okuma")
    assert okuma and okuma[0]["handles"] == [etiket] and okuma[0]["olculen"]["kesit_genisligi_ham"] == 30.0
    kayit = _kayitlar(z, "etiket_eslestirme")[0]
    assert kayit["karar"] == "eslesti" and kayit["olculen"]["etiket_handle"] == etiket
    assert kayit["olculen"]["etiket"] == "K101"


def test_uc_paralel_sinirda_rakip_secenekler_izlenir():
    doc, (a, b, c) = _cizim([((0, 0), (400, 0)), ((0, 30), (400, 30)), ((0, 60), (400, 60))])
    z = iz.Izleyici(handles=[b])
    sonuc = _kos(doc, z)
    assert sonuc.guvenilir_adaylar == []
    secilmedi = _kayitlar(z, "cift_secimi", "cift_secilmedi", "BIRDEN_FAZLA_CIFT_SECENEGI")
    assert len(secilmedi) == 1
    assert secilmedi[0]["olculen"]["secenek_sayisi"] == 2
    esler = sorted(h for s in secilmedi[0]["ek"]["secenekler"] for h in s["es_handles"])
    assert esler == sorted([a, c])


def test_tekrarlanan_dar_cizgi_alani_baglamsal_elemesi_kanitiyla_izlenir():
    """Six unlabelled 12 cm ribs, 45 cm apart: the context rule (SCA-004 chain) holds them back."""
    cizgiler = []
    for k in range(6):
        y, boy = k * 57.0, 400 + k * 20
        cizgiler += [((0, y), (boy, y)), ((0, y + 12), (boy, y + 12))]
    doc, hs = _cizim(cizgiler)
    z = iz.Izleyici(handles=[hs[4]])
    sonuc = _kos(doc, z)
    assert sonuc.guvenilir_adaylar == []
    assert _kayitlar(z, "cift_secimi", "eslesti")
    ilk = z.ilk_eleme(hs[4])
    assert ilk["asama"] == "baglamsal_siniflandirma" and ilk["ek"]["kural"] == "tekrarlanan_dar_cizgi_alani"
    assert ilk["ek"]["onceki_guven"] == "GEOMETRIK"
    kanit = ilk["ek"]["kanit"]
    assert kanit["tekrarlanan_aralik_ham"] == 12.0 and kanit["zincir_en_buyuk_bosluk_ham"] == 45.0
    assert kanit["zincir_bosluk_siniri_ham"] == 81.0


def test_cakisik_kopya_cizgi_ve_sifir_boy_okumada_izlenir():
    doc, (a, kopya, sifir) = _cizim([((0, 0), (400, 0)), ((0, 0), (400, 0)), ((50, 50), (50, 50))])
    z = iz.Izleyici(handles=[kopya, sifir])
    _kos(doc, z)
    birlesti = _kayitlar(z, "cizgi_okuma", "birlesti", "KIRIS_CAKISIK")
    assert len(birlesti) == 1 and birlesti[0]["olculen"]["esdeger_cizgi_kaynak_handlelari"] == [a, kopya]
    assert birlesti[0]["esik"]["sinir"] == pytest.approx(0.2)
    assert z.ilk_eleme(sifir)["neden"] == "KIRIS_SIFIR_BOY"


def test_kutu_hedefi_yalniz_kutudaki_adaylari_tutar():
    doc, (a, b, c, d) = _cizim([((0, 0), (400, 0)), ((0, 30), (400, 30)),
                                ((0, 300), (400, 300)), ((0, 330), (400, 330))])
    z = iz.Izleyici(kutu=(-10, -10, 410, 40))
    _kos(doc, z)
    gorulen = {h for k in z.kayitlar for h in k["handles"]}
    assert {a, b} <= gorulen
    assert not {c, d} & {h for k in _kayitlar(z, "cift_secimi") for h in k["handles"]}


def test_baska_motor_hedefi_kiris_kaydi_tutmaz():
    doc, _ = _cizim([((0, 0), (400, 0)), ((0, 30), (400, 30))])
    z = iz.Izleyici(motorlar=["kolon"])
    _kos(doc, z)
    assert z.kayitlar == []


def test_blok_ici_kaynak_zinciriyle_izlenir():
    doc = ezdxf.new()
    blok = doc.blocks.new("KB")
    ic = blok.add_line((0, 0), (400, 0), dxfattribs={"layer": "KIRIS"}).dxf.handle
    insert = doc.modelspace().add_blockref("KB", (100, 100), dxfattribs={"layer": "KIRIS"}).dxf.handle
    z = iz.Izleyici(handles=[ic])
    _kos(doc, z)
    kayit = z.ilk_eleme(ic)
    assert kayit["asama"] == "blok_kaynaklari" and kayit["neden"] == "KIRIS_INSERT_TEMSILI_INCELENMEDI"
    assert kayit["zincir"] == [insert]


SAHNELER = {
    "genis": [((0, 0), (400, 0)), ((0, 100), (400, 100))],
    "cift_ve_uclu": [((0, 0), (400, 0)), ((0, 30), (400, 30)), ((0, 300), (400, 300)),
                     ((0, 330), (400, 330)), ((0, 360), (400, 360))],
    "parcali": [((0, 0), (200, 0)), ((200, 0), (400, 0)), ((0, 25), (400, 25)), ((50, 50), (50, 50)),
                ((0, 0), (400, 0))],
}


@pytest.mark.parametrize("ad", sorted(SAHNELER))
def test_iz_motor_sonucunu_degistirmez(ad):
    def sonuc(izleyici):
        doc, _ = _cizim(SAHNELER[ad], [("K101 30/50", (150, 12))])
        return json.dumps(_motor_kanonik(_kos(doc, izleyici)), sort_keys=True)

    yalin = sonuc(None)
    assert sonuc(iz.Izleyici()) == yalin                    # everything kept
    assert sonuc(iz.Izleyici(handles=["1F"])) == yalin      # targeted
    assert sonuc(iz.Izleyici(azami_kayit=3)) == yalin       # truncated


def test_iz_tam_analiz_raporunu_degistirmez_ve_iz_kos_calisir(tmp_path):
    from pafta.kat import KatPaftasi
    from tools import iz_kos

    girdi_dizin = tmp_path / "girdi"
    girdi_dizin.mkdir()
    doc = ezdxf.new()
    msp = doc.modelspace()
    for x in (0, 500):
        msp.add_lwpolyline([(x - 20, -15), (x + 20, -15), (x + 20, 45), (x - 20, 45)], close=True,
                           dxfattribs={"layer": "KOLON"})
    hedef = msp.add_line((20, 0), (480, 0), dxfattribs={"layer": "KIRIS"}).dxf.handle
    msp.add_line((20, 30), (480, 30), dxfattribs={"layer": "KIRIS"})
    msp.add_text("K101 30/50", dxfattribs={"layer": "KIRIS", "height": 8, "insert": (200, 10)})
    girdi = girdi_dizin / "sahne.dxf"
    doc.saveas(girdi)

    def rapor(izleyici):
        with KatPaftasi(str(girdi), birim_zorla="cm", kapsam_onayli=True) as pafta:
            if izleyici is None:
                return pafta.temizle(str(tmp_path / "o.dxf")).to_json()
            with iz.izle(izleyici):
                return pafta.temizle(str(tmp_path / "o.dxf")).to_json()

    yalin = rapor(None)
    assert rapor(iz.Izleyici()) == yalin
    assert rapor(iz.Izleyici(handles=[hedef])) == yalin

    belge = iz_kos.calistir(girdi, tmp_path / "cikti" / "iz.json", handles=[hedef], motorlar=["kiris"],
                            birim="cm", tek_plan=True)
    assert belge["girdi"]["degismedi"] and belge["hata"] is None
    assert belge["ilk_eleme"][hedef] is None
    asamalar = [k["asama"] for k in belge["yol"][hedef]]
    assert asamalar[0] == "cizgi_okuma" and asamalar[-1] == "nihai_sinif"
    assert "cift_secimi" in asamalar and "etiket_eslestirme" in asamalar
    assert json.loads((tmp_path / "cikti" / "iz.json").read_text(encoding="utf-8"))["iz"]["kayit"] > 0
    assert list(girdi_dizin.iterdir()) == [girdi]            # nothing written beside the input
    with pytest.raises(ValueError):
        iz_kos.calistir(girdi, girdi_dizin / "iz.json")
