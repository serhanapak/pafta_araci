"""The two relation outputs of one drawing agree (Astra A04).

A vertical element lists the beams near its outline (``tasiyici_baglanti_kanitlari``);
a beam lists the outlines its axis ends on (``uc_destegi.kontur_temas_adaylari``). The
beam engine runs before the walls exist, so its list used to hold column-role outlines
only: a beam ending on a wall face named the column at one end and nothing at the other.

Expectations are geometric and known by construction: an axis end on the face of a closed
outline touches that outline, whatever the role of its layer. Nothing here is a structural
statement (every record keeps ``physical_support_verified: False``).
"""
import math
import random

import ezdxf
import pytest

from testler.dogruluk.kosu import ciz_ve_analiz


def _belge():
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 5
    for ad in ("KOLON", "KIRIS", "PERDE"):
        doc.layers.add(ad)
    return doc


def _kutu(kap, cx, cy, en, boy, katman):
    pts = [(cx - en / 2, cy - boy / 2), (cx + en / 2, cy - boy / 2), (cx + en / 2, cy + boy / 2), (cx - en / 2, cy + boy / 2)]
    return kap.add_lwpolyline(pts, close=True, dxfattribs={"layer": katman}).dxf.handle


def _kiris(kap, p, q, w=30.0):
    if p[1] == q[1]:
        a = kap.add_line((p[0], p[1] - w / 2), (q[0], q[1] - w / 2), dxfattribs={"layer": "KIRIS"})
        b = kap.add_line((p[0], p[1] + w / 2), (q[0], q[1] + w / 2), dxfattribs={"layer": "KIRIS"})
    else:
        a = kap.add_line((p[0] - w / 2, p[1]), (q[0] - w / 2, q[1]), dxfattribs={"layer": "KIRIS"})
        b = kap.add_line((p[0] + w / 2, p[1]), (q[0] + w / 2, q[1]), dxfattribs={"layer": "KIRIS"})
    return frozenset({a.dxf.handle, b.dxf.handle})


def _kiris_adayi(rapor, handles):
    for a in rapor.kiris_adaylari:
        if frozenset(map(str, a["kaynak_handle"])) == handles:
            return a
    raise AssertionError(f"no beam candidate with sources {sorted(handles)}")


def _temaslar(aday):
    """{end name: set of carrier handles} from the beam side."""
    cikti = {"START": set(), "END": set()}
    uc = aday["kanitlar"]["uc_destegi"]
    for t in uc["kontur_temas_adaylari"] + uc["perde_kontur_temas_adaylari"]:
        cikti[t["beam_axis_endpoint"]].update(t["carrier_source_handles"])
    return cikti


def _dikey(rapor, handle):
    (kayit,) = [x for x in rapor.dikey_elemanlar if handle in set(map(str, x.get("kaynak_handleleri") or [x["kaynak_handle"]]))]
    return kayit


def _listeledigi_kirisler(kayit):
    return {frozenset(map(str, b["kaynak_handleleri"])) for b in kayit.get("tasiyici_baglanti_kanitlari", [])}


def test_kolondan_perdeye_kiris_iki_ucunu_da_adlandirir(tmp_path):
    doc = _belge()
    msp = doc.modelspace()
    kolon = _kutu(msp, 0, 0, 40, 40, "KOLON")
    perde = _kutu(msp, 600, 0, 25, 250, "PERDE")
    kiris = _kiris(msp, (20, 0), (587.5, 0))
    rapor = ciz_ve_analiz(doc, "a", tmp_path, birim_zorla="cm")
    aday = _kiris_adayi(rapor, kiris)
    uc = aday["kanitlar"]["uc_destegi"]
    assert uc["kontur_temas_kapsami"] == "KOLON_ROLU" and uc["perde_kontur_temas_kapsami"] == "PERDE_ROLU_KAPALI_KONTUR"
    assert [t["carrier_source_handles"] for t in uc["kontur_temas_adaylari"]] == [[kolon]]
    assert [(t["carrier_role"], t["carrier_source_handles"]) for t in uc["perde_kontur_temas_adaylari"]] == [("PERDE", [perde])]
    assert all(t["physical_support_verified"] is False and t["endpoint_inside_or_on_outline"]
               for t in uc["kontur_temas_adaylari"] + uc["perde_kontur_temas_adaylari"])
    # Both directions name the same pair.
    assert kiris in _listeledigi_kirisler(_dikey(rapor, perde))
    assert kiris in _listeledigi_kirisler(_dikey(rapor, kolon))


def test_perdeye_ulasmayan_kiris_perdeyi_adlandirmaz(tmp_path):
    """The axis stops 40 short of the wall face (more than half the beam width): neither
    side reports a relation."""
    doc = _belge()
    msp = doc.modelspace()
    _kutu(msp, 0, 0, 40, 40, "KOLON")
    perde = _kutu(msp, 600, 0, 25, 250, "PERDE")
    kiris = _kiris(msp, (20, 0), (547.5, 0))
    rapor = ciz_ve_analiz(doc, "b", tmp_path, birim_zorla="cm")
    aday = _kiris_adayi(rapor, kiris)
    assert perde not in set().union(*_temaslar(aday).values())
    assert kiris not in _listeledigi_kirisler(_dikey(rapor, perde))


def test_iki_perde_arasindaki_kiris_iki_perdeyi_de_adlandirir(tmp_path):
    doc = _belge()
    msp = doc.modelspace()
    for i in range(3):                                  # columns elsewhere so that the drawing is a plan
        _kutu(msp, i * 500.0, 900.0, 40, 40, "KOLON")
    sol = _kutu(msp, 0, 0, 25, 250, "PERDE")
    sag = _kutu(msp, 700, 0, 25, 250, "PERDE")
    kiris = _kiris(msp, (12.5, 0), (687.5, 0))
    rapor = ciz_ve_analiz(doc, "c", tmp_path, birim_zorla="cm")
    temas = _temaslar(_kiris_adayi(rapor, kiris))
    assert {frozenset(temas["START"]), frozenset(temas["END"])} == {frozenset({sol}), frozenset({sag})}
    assert kiris in _listeledigi_kirisler(_dikey(rapor, sol)) and kiris in _listeledigi_kirisler(_dikey(rapor, sag))


@pytest.mark.parametrize("tohum", range(6))
def test_rastgele_cercevede_iki_cikti_ayni_ciftleri_verir(tmp_path, tohum):
    """A grid of supports, each a column or a wall at random; beams between neighbours
    end on the faces, some stop short. For every beam and every support:

    * the beam names the support at an end exactly when that end was drawn on its face;
    * a support named by the beam names the beam (contact implies the support-side
      relation; the converse need not hold: that relation also covers nearness)."""
    rng = random.Random(tohum)
    doc = _belge()
    msp = doc.modelspace()
    adim = 600.0
    destek, yari = {}, {}
    for i in range(4):
        for j in range(3):
            if rng.random() < 0.5:
                h, en, boy = None, 40.0, 40.0
                h = _kutu(msp, i * adim, j * adim, en, boy, "KOLON")
            else:
                en, boy = (25.0, 200.0) if rng.random() < 0.5 else (200.0, 25.0)
                h = _kutu(msp, i * adim, j * adim, en, boy, "PERDE")
            destek[(i, j)], yari[(i, j)] = h, (en / 2, boy / 2)
    beklenen = {}
    for i in range(4):
        for j in range(3):
            for di, dj in ((1, 0), (0, 1)):
                k = (i + di, j + dj)
                if k not in destek:
                    continue
                if di:
                    p = (i * adim + yari[(i, j)][0], j * adim)
                    q = (k[0] * adim - yari[k][0], j * adim)
                    kisa = rng.random() < 0.3
                    if kisa:
                        q = (q[0] - 60.0, q[1])
                else:
                    p = (i * adim, j * adim + yari[(i, j)][1])
                    q = (i * adim, k[1] * adim - yari[k][1])
                    kisa = rng.random() < 0.3
                    if kisa:
                        q = (q[0], q[1] - 60.0)
                beklenen[_kiris(msp, p, q)] = {destek[(i, j)]} | (set() if kisa else {destek[k]})
    rapor = ciz_ve_analiz(doc, f"r{tohum}", tmp_path, birim_zorla="cm")
    bulunan_kiris = 0
    for handles, dokunulan in beklenen.items():
        try:
            aday = _kiris_adayi(rapor, handles)
        except AssertionError:
            continue                                     # the pairing of faces is not what is tested here
        bulunan_kiris += 1
        temas = _temaslar(aday)
        assert temas["START"] | temas["END"] == dokunulan
        for h in dokunulan:
            assert handles in _listeledigi_kirisler(_dikey(rapor, h))
    assert bulunan_kiris >= len(beklenen) // 2


def test_kolon_katmanindaki_perde_konturu_iki_listede_birden_yer_almaz(tmp_path):
    """A 25x250 outline drawn on the column layer is read by both engines. The beam end
    on its face is one contact, not two."""
    doc = _belge()
    msp = doc.modelspace()
    _kutu(msp, 0, 0, 40, 40, "KOLON")
    uzun = _kutu(msp, 600, 0, 25, 250, "KOLON")
    kiris = _kiris(msp, (20, 0), (587.5, 0))
    rapor = ciz_ve_analiz(doc, "o", tmp_path, birim_zorla="cm")
    uc = _kiris_adayi(rapor, kiris)["kanitlar"]["uc_destegi"]
    hepsi = [(t["beam_axis_endpoint"], tuple(t["carrier_source_handles"]))
             for t in uc["kontur_temas_adaylari"] + uc["perde_kontur_temas_adaylari"]]
    assert len(hepsi) == len(set(hepsi))
    assert sum(1 for _, h in hepsi if uzun in h) == 1


def test_cok_sayida_perdede_her_uc_yalniz_kendi_perdesini_bulur(tmp_path):
    """Forty walls in a row and one very large outline on the wall layer (a frame around
    them): the grid lookup returns exactly the outlines an end lies on or in."""
    doc = _belge()
    msp = doc.modelspace()
    for i in range(3):
        _kutu(msp, i * 500.0, 4000.0, 40, 40, "KOLON")
    perdeler = [_kutu(msp, i * 700.0, 0.0, 25, 250, "PERDE") for i in range(40)]
    cerceve = _kutu(msp, 13650.0, 0.0, 29000.0, 1000.0, "PERDE")
    kirisler = [_kiris(msp, (i * 700.0 + 12.5, 0.0), ((i + 1) * 700.0 - 12.5, 0.0)) for i in range(0, 39, 2)]
    rapor = ciz_ve_analiz(doc, "g", tmp_path, birim_zorla="cm")
    sayilan = 0
    for sira, kiris in zip(range(0, 39, 2), kirisler):
        try:
            aday = _kiris_adayi(rapor, kiris)
        except AssertionError:
            continue
        sayilan += 1
        temas = _temaslar(aday)
        assert {frozenset(temas["START"]), frozenset(temas["END"])} == {
            frozenset({perdeler[sira], cerceve}), frozenset({perdeler[sira + 1], cerceve})}
    assert sayilan >= 10


# ---- the post-pass itself, on plain records -------------------------------------------------------

def _kontur(noktalar, handle, katman="PERDE"):
    from types import SimpleNamespace
    xs, ys = [p[0] for p in noktalar], [p[1] for p in noktalar]
    return SimpleNamespace(geometri_noktalari=tuple(noktalar), kutu=(min(xs), min(ys), max(xs), max(ys)),
                           kaynak_handle=handle, kaynak_handleleri=(handle,), katman=katman, tur="LWPOLYLINE")


def _aday(p, q, mevcut=()):
    return {"geometri": (p, q), "kanitlar": {"uc_destegi": {"kontur_temas_adaylari": list(mevcut)}}}


def _dikdortgen(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def test_kutusunun_icinde_ama_konturun_disinda_kalan_uc_temas_degildir():
    """An L-shaped wall: the end lies in the notch, 30 from both inner faces. Inside the
    bounding box, outside the outline, not within the numeric tolerance of it."""
    from pafta.kiris import perde_kontur_temaslarini_ekle
    L = _kontur([(0, 0), (200, 0), (200, 25), (25, 25), (25, 200), (0, 200)], "L1")
    aday = _aday((500.0, 55.0), (55.0, 55.0))
    assert perde_kontur_temaslarini_ekle([aday], [L]) == 0
    assert aday["kanitlar"]["uc_destegi"]["perde_kontur_temas_adaylari"] == []
    yuzde = _aday((500.0, 12.5), (200.0, 12.5))
    assert perde_kontur_temaslarini_ekle([yuzde], [L]) == 1
    (t,) = yuzde["kanitlar"]["uc_destegi"]["perde_kontur_temas_adaylari"]
    assert (t["beam_axis_endpoint"], t["carrier_source_handles"], t["outline_distance_raw"]) == ("END", ["L1"], 0.0)


def test_kolon_listesindeki_kontur_perde_listesinde_yinelenmez():
    from pafta.kiris import _kontur_hazirla, _kontur_temas_kaydi, perde_kontur_temaslarini_ekle
    ortak = _kontur(_dikdortgen(587.5, -125, 612.5, 125), "ORTAK", katman="KOLON")
    baska = _kontur(_dikdortgen(-12.5, -125, 12.5, 125), "P2")
    kolon_listesi = [_kontur_temas_kaydi("END", (587.5, 0.0), _kontur_hazirla([ortak], {})[0], None, None)]
    aday = _aday((12.5, 0.0), (587.5, 0.0), kolon_listesi)
    assert perde_kontur_temaslarini_ekle([aday], [ortak, baska]) == 1
    uc = aday["kanitlar"]["uc_destegi"]
    assert [t["carrier_source_handles"] for t in uc["perde_kontur_temas_adaylari"]] == [["P2"]]
    assert len(uc["kontur_temas_adaylari"]) == 1 and "carrier_role" not in uc["kontur_temas_adaylari"][0]


def test_cok_hucre_kaplayan_kontur_her_uc_icin_aranir():
    """One outline thousands of times larger than the others (a frame on the wall layer)
    is not entered cell by cell; it is still found for an end anywhere inside it."""
    from pafta.kiris import _KONTUR_IZGARA_HUCRE_SINIRI, perde_kontur_temaslarini_ekle
    kucukler = [_kontur(_dikdortgen(i * 100.0, 0.0, i * 100.0 + 10.0, 10.0), f"K{i}") for i in range(9)]
    dev = _kontur(_dikdortgen(-1e5, -1e5, 1e5, 1e5), "DEV")
    assert (2e5 / 10.0) ** 2 > _KONTUR_IZGARA_HUCRE_SINIRI
    aday = _aday((77777.0, -31234.5), (205.0, 5.0))
    assert perde_kontur_temaslarini_ekle([aday], kucukler + [dev]) == 3
    bulunan = sorted((t["beam_axis_endpoint"], t["carrier_source_handles"][0])
                     for t in aday["kanitlar"]["uc_destegi"]["perde_kontur_temas_adaylari"])
    assert bulunan == [("END", "DEV"), ("END", "K2"), ("START", "DEV")]


def test_izgara_aramasi_kaba_kuvvetle_ayni_sonucu_verir():
    from pafta.kiris import _cokgen_icinde, _cokgen_kenar_uzakligi, perde_kontur_temaslarini_ekle
    rng = random.Random(21)
    konturlar = []
    for i in range(120):
        x, y, en, boy = rng.uniform(-5000, 5000), rng.uniform(-5000, 5000), rng.choice([25, 200, 900]), rng.choice([25, 250, 3000])
        konturlar.append(_kontur(_dikdortgen(x, y, x + en, y + boy), f"H{i}"))
    adaylar = []
    for _ in range(300):
        k = rng.choice(konturlar)
        (x0, y0), (x1, y1) = k.geometri_noktalari[0], k.geometri_noktalari[2]
        p = (x0, rng.uniform(y0, y1)) if rng.random() < 0.5 else (rng.uniform(-6000, 6000), rng.uniform(-6000, 6000))
        adaylar.append(_aday(p, (rng.uniform(-6000, 6000), rng.uniform(-6000, 6000))))
    perde_kontur_temaslarini_ekle(adaylar, konturlar)
    toplam = 0
    for aday in adaylar:
        beklenen = set()
        for ad, nokta in zip(("START", "END"), aday["geometri"]):
            for k in konturlar:
                cokgen = list(k.geometri_noktalari)
                if _cokgen_icinde(nokta, cokgen) or _cokgen_kenar_uzakligi(nokta, cokgen) <= 1e-9:
                    beklenen.add((ad, k.kaynak_handle))
        bulunan = {(t["beam_axis_endpoint"], t["carrier_source_handles"][0])
                   for t in aday["kanitlar"]["uc_destegi"]["perde_kontur_temas_adaylari"]}
        assert bulunan == beklenen
        toplam += len(bulunan)
    assert toplam > 150


def test_gecis_iptal_yoklamasini_cagirir_ve_iptal_gecisi_durdurur():
    from pafta.kiris import perde_kontur_temaslarini_ekle

    class Iptal(Exception):
        pass
    adaylar = [_aday((float(i), 0.0), (float(i), 5.0)) for i in range(1500)]
    perde = [_kontur(_dikdortgen(0, 0, 10, 10), "P")]
    cagri = []
    perde_kontur_temaslarini_ekle(adaylar, perde, iptal_kontrol=lambda: cagri.append(1))
    assert len(cagri) == 3                                # candidates 0, 512 and 1024

    def dur():
        cagri.append(1)
        if len(cagri) == 5:
            raise Iptal
    with pytest.raises(Iptal):
        perde_kontur_temaslarini_ekle([_aday((1.0, 1.0), (2.0, 2.0)) for _ in range(1500)], perde, iptal_kontrol=dur)
