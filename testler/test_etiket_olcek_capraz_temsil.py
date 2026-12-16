"""SCA-002: a second scale hidden in the other representation (closed vs four-LINE).

The product suggests from closed shapes, or from LINE rectangles when closed
shapes give nothing. These tests fix what the other representation may do: it
never suggests, it only turns the suggestion into a conflict when a second
standard scale reaches five positions over both representations, and a LINE
rectangle that is the enlarged detail of a suggested element does not count.
Synthetic drawings only.
"""
import math

import ezdxf
import pytest
from ezdxf.math import Matrix44

from pafta import etiket_olcek
from pafta.etiket_olcek import (
    EtiketEslesmesi, _desteklenmeyen_destek, _etiket_anahtari, _etiketler,
    _sekiller, etiket_olcek_onerisi, kalibrasyon_referanslari,
)
from tools import cross_representation_audit as denetim
from tools.mixed_scale_audit import scenario as karma_senaryo, scenario_extended

OLCEK = 5000.0  # 1/50 sheet drawn in paper metres
ADIM = 500 / OLCEK


def _kapali(msp, x, y, olcek, katman, boyut=(30, 70)):
    w, h = boyut[0] / olcek, boyut[1] / olcek
    msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True,
                       dxfattribs={"layer": katman})


def _cizgi(msp, x, y, olcek, katman, boyut=(30, 70)):
    w, h = boyut[0] / olcek, boyut[1] / olcek
    koseler = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    for a, b in zip(koseler, koseler[1:] + koseler[:1]):
        msp.add_line(a, b, dxfattribs={"layer": katman})


def _grup(msp, adet, *, olcek, cizim, etiket, y=0.0, katman="TER", boyut=(30, 70), ilk=0):
    """``adet`` labelled sections in a row; ``cizim`` draws one representation."""
    for i in range(ilk, ilk + adet):
        x = i * ADIM
        for ciz in (cizim if isinstance(cizim, tuple) else (cizim,)):
            ciz(msp, x, y, olcek, katman, boyut)
        w, h = boyut[0] / olcek, boyut[1] / olcek
        msp.add_text(etiket(i), height=0.002, dxfattribs={"insert": (x + w * 1.5, y + h / 2)})


def _plan(adet=6, etiket=lambda i: f"S{i} (30/70)", cizim=_kapali, katman="TER"):
    doc = ezdxf.new("R2010")
    _grup(doc.modelspace(), adet, olcek=OLCEK, cizim=cizim, etiket=etiket, katman=katman)
    return doc


def _d(i):
    return f"D{i} (30/70)"


def test_baska_eleman_kodlu_cizgi_grubu_kapali_oneriyi_celiskiye_cevirir():
    doc = _plan()
    _grup(doc.modelspace(), 5, olcek=2500, cizim=_cizgi, etiket=_d, y=1.0, katman="PENC3")
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "CELISKILI" and oneri.cm_per_birim is None
    assert oneri.rakip == (("PENC3", 2500, 5),)
    assert oneri.eslesme_adedi == 6
    with pytest.raises(ValueError):
        kalibrasyon_referanslari(oneri)


def test_dort_cizgi_dikdortgeni_esigin_altinda_kalir():
    doc = _plan()
    _grup(doc.modelspace(), 4, olcek=2500, cizim=_cizgi, etiket=_d, y=1.0, katman="PENC3")
    oneri = etiket_olcek_onerisi(doc)
    assert (oneri.durum, oneri.cm_per_birim, oneri.kolon_katmani) == ("ONERI", 5000, "TER")


@pytest.mark.parametrize("kapali,cizgi,beklenen", [(3, 2, "CELISKILI"), (1, 4, "CELISKILI"),
                                                  (4, 1, "CELISKILI"), (2, 2, "ONERI")])
def test_karma_temsilli_rakip_grubun_konumlari_birlikte_sayilir(kapali, cizgi, beklenen):
    doc = _plan()
    msp = doc.modelspace()
    _grup(msp, kapali, olcek=2500, cizim=_kapali, etiket=_d, y=1.0, katman="COLUMN_DET3")
    _grup(msp, cizgi, olcek=2500, cizim=_cizgi, etiket=_d, y=1.0, katman="COLUMN_DET3", ilk=kapali)
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == beklenen
    if beklenen == "CELISKILI":
        assert oneri.rakip == (("COLUMN_DET3", 2500, kapali + cizgi),)


def test_ayni_konumdaki_kapali_ve_cizgi_temsili_tek_gozlemdir():
    doc = _plan()
    _grup(doc.modelspace(), 4, olcek=2500, cizim=(_kapali, _cizgi), etiket=_d, y=1.0, katman="COLUMN_DET3")
    assert etiket_olcek_onerisi(doc).durum == "ONERI"


@pytest.mark.parametrize("plan_etiketi,detay_etiketi", [
    (lambda i: f"S{i} (30/70)", lambda i: f"S{i} (30/70)"),       # the same label twice (docs §37)
    (lambda i: "(30/70)", lambda i: "(30/70)"),                   # size written alone on both
    (lambda i: f"S{i} (30/70)", lambda i: "30/70"),               # detail states only the size
    (lambda i: "(30/70)", lambda i: f"S{i} 70x30 cm"),            # plan states only the size
    (lambda i: f"S{i} (30/70)", lambda i: f"KOLON S{i} 30/70"),   # element word is not a code
])
def test_ayni_elemanin_buyutulmus_cizgi_detayi_celiski_degildir(plan_etiketi, detay_etiketi):
    doc = _plan(etiket=plan_etiketi)
    _grup(doc.modelspace(), 6, olcek=2500, cizim=_cizgi, etiket=detay_etiketi, y=1.0, katman="PENC3")
    oneri = etiket_olcek_onerisi(doc)
    assert (oneri.durum, oneri.cm_per_birim, oneri.kolon_katmani) == ("ONERI", 5000, "TER")
    assert len(kalibrasyon_referanslari(oneri)) == 6


def test_ayni_etiketli_ama_kucultulmus_cizgi_kopyasi_celiskidir():
    doc = _plan()
    _grup(doc.modelspace(), 6, olcek=10000, cizim=_cizgi, etiket=lambda i: f"S{i} (30/70)", y=1.0, katman="PENC3")
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "CELISKILI" and oneri.rakip == (("PENC3", 10000, 6),)


def test_planda_olmayan_kesit_olcusu_yazan_kodsuz_cizgi_grubu_celiskidir():
    doc = _plan(etiket=lambda i: "(30/70)")
    _grup(doc.modelspace(), 5, olcek=2500, cizim=_cizgi, etiket=lambda i: "(40/80)", y=1.0,
          katman="PENC3", boyut=(40, 80))
    assert etiket_olcek_onerisi(doc).durum == "CELISKILI"


def test_kesit_detay_katmanindaki_cizgi_grubu_kanit_sayilmaz():
    doc = _plan()
    _grup(doc.modelspace(), 12, olcek=2500, cizim=_cizgi, etiket=_d, y=1.0, katman="DETAY")
    assert etiket_olcek_onerisi(doc).durum == "ONERI"


@pytest.mark.parametrize("kapali,cizgi,beklenen", [(3, 2, "CELISKILI"), (1, 4, "CELISKILI"), (2, 2, "ONERI")])
def test_cizgi_onerisinin_yanindaki_karma_rakip_grup_da_sayilir(kapali, cizgi, beklenen):
    doc = _plan(cizim=_cizgi, katman="PENC4")
    msp = doc.modelspace()
    _grup(msp, kapali, olcek=2500, cizim=_kapali, etiket=_d, y=1.0, katman="COLUMN_DET3")
    _grup(msp, cizgi, olcek=2500, cizim=_cizgi, etiket=_d, y=1.0, katman="COLUMN_DET3", ilk=kapali)
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == beklenen
    if beklenen == "ONERI":
        assert (oneri.cm_per_birim, oneri.kolon_katmani) == (5000, "PENC4")


def test_cizgi_dongusu_aramasi_hata_verirse_kapali_oneri_durdurulur(monkeypatch):
    """Next to a closed-shape suggestion the LINE loops are veto evidence only.

    Until 2026-12-16 a failed loop search kept the suggestion (robustness). Beta 3
    independent audit O3: a check that can only withhold a suggestion must not let
    it through when it cannot run; a wrong scale is worse than none. The failure is
    still caught (no crash) and reported as a skipped step.
    """
    def bozuk(_msp, _katmanlar):
        yield from ()
        raise RuntimeError("loop search failed")

    monkeypatch.setattr(etiket_olcek, "_dikdortgen_line_donguleri", bozuk)
    doc = _plan()
    _grup(doc.modelspace(), 5, olcek=2500, cizim=_cizgi, etiket=_d, y=1.0, katman="PENC3")
    oneri = etiket_olcek_onerisi(doc)
    assert (oneri.durum, oneri.neden) == ("CELISKILI", "OLCEK_DENETIMI_YAPILAMADI")


@pytest.mark.parametrize("metin,beklenen", [
    ("S12 (30/70)", ((70, 30), {"S12"})),
    ("KOLON S12 70x30 cm", ((70, 30), {"S12"})),
    ("(30/70)", ((70, 30), set())),
    ("Perde P3 25/300", ((300, 25), {"P3"})),
])
def test_etiket_anahtari_kesit_olcusu_ve_eleman_kodudur(metin, beklenen):
    doc = ezdxf.new("R2010")
    doc.modelspace().add_text(metin, dxfattribs={"insert": (0, 0)})
    (_x, _y, uzun, kisa, okunan), = _etiketler(doc.modelspace())
    eslesme = EtiketEslesmesi("K", "line", 0, 0, 1, 1, okunan, uzun, kisa, 5000.0, (1, 1), ((0, 0), (1, 1)))
    assert _etiket_anahtari(eslesme) == beklenen


@pytest.mark.parametrize("seed", [0, 1, 5, 15, 41, 50, 91, 120])
def test_500_ailesinde_urunun_kacirdigi_celiskiler_artik_bulunur(seed):
    # Seeds where the product suggested the plan scale although 5 or 8
    # independently labelled COLUMN_DET3 sections sat at another scale, 0-4 of
    # them closed and the rest drawn with LINEs (docs §57).
    doc, _params, beklenen, _ana = karma_senaryo(seed)
    assert beklenen["durum"] == "CELISKILI"
    assert etiket_olcek_onerisi(doc).durum == "CELISKILI"


def _sinanan_aileler():
    return [aile for aile, (_ne, tur) in denetim.FAMILIES.items() if tur != "measurement"]


@pytest.mark.parametrize("aile", _sinanan_aileler())
@pytest.mark.parametrize("tekrar", range(4))
def test_capraz_temsil_ureticisinde_urun_beklenen_sonucu_verir(aile, tekrar):
    doc, _params, beklenen = denetim.scenario(410000 + tekrar, aile)
    oneri = etiket_olcek_onerisi(doc)
    assert dict(durum=oneri.durum, cm_per_birim=oneri.cm_per_birim) == beklenen


@pytest.mark.parametrize("aile", _sinanan_aileler())
def test_karar_dondurme_ve_otelemeden_etkilenmez(aile):
    doc, _params, beklenen = denetim.scenario(420000, aile)
    donusum = Matrix44.z_rotate(math.radians(37.0)) @ Matrix44.translate(1234.5, -987.25, 0.0)
    for varlik in doc.modelspace():
        varlik.transform(donusum)
    oneri = etiket_olcek_onerisi(doc)
    assert dict(durum=oneri.durum, cm_per_birim=oneri.cm_per_birim) == beklenen


def test_olcu_disi_aile_yalniz_olcum_icindir():
    # A LINE-only group at a nonstandard scale is still not seen (open limit,
    # docs §58). The test states today's behaviour so a change is noticed.
    doc, _params, beklenen = denetim.scenario(430000, "line_only_unsupported")
    assert beklenen is None
    assert etiket_olcek_onerisi(doc).durum == "ONERI"


def _tam_tarama_destegi(sekiller, etiketler):
    """Reference for ``_desteklenmeyen_destek``: every label against every shape."""
    gozlemler = {}
    for katman, _tur, x0, y0, x1, y1, kenarlar, _referans in sekiller:
        if etiket_olcek._en_boy_siniri_asildi(kenarlar, (x0, y0, x1, y1)):
            continue
        if etiket_olcek.kesit_detay_katmani_mi(katman) and "KOLON" not in etiket_olcek._siniflandir(katman):
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        uzun, kisa = max(kenarlar), min(kenarlar)
        adaylar = []
        for lx, ly, uzun_cm, kisa_cm, metin in etiketler:
            uzaklik = math.dist((cx, cy), (lx, ly))
            if uzaklik > etiket_olcek._ARAMA_KATSAYISI * uzun:
                continue
            r1, r2 = uzun_cm / uzun, kisa_cm / kisa
            if abs(r1 - r2) / max(r1, r2) > etiket_olcek._ORAN_TOLERANSI:
                continue
            adaylar.append((uzaklik, (r1 + r2) / 2, metin))
        if not adaylar:
            continue
        oran = min(adaylar)[1]
        if etiket_olcek._standart_olcege_oturt(oran) is None:
            gozlemler.setdefault((round(cx, 9), round(cy, 9)), []).append(oran)
    tekil = sorted(sorted(o)[len(o) // 2] for o in gozlemler.values())
    kumeler = []
    for oran in tekil:
        for kume in kumeler:
            merkez = sorted(kume)[len(kume) // 2]
            if abs(oran - merkez) / merkez <= etiket_olcek._ORAN_TOLERANSI:
                kume.append(oran)
                break
        else:
            kumeler.append([oran])
    return max(map(len, kumeler), default=0)


@pytest.mark.parametrize("seed", range(300000, 300040))
def test_izgarali_desteklenmeyen_olcek_sayimi_tam_taramaya_esittir(seed):
    doc, *_ = scenario_extended(seed)
    msp = doc.modelspace()
    sekiller, etiketler = list(_sekiller(msp)), list(_etiketler(msp))
    assert _desteklenmeyen_destek(sekiller, etiketler) == _tam_tarama_destegi(sekiller, etiketler)
