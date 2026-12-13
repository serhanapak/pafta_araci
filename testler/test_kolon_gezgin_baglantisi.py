"""Column engine reads block geometry through the shared walker (connected 2026-12-11).

The reference is the engine as it was BEFORE the connection (commit 2971586):
the digests in ``veri/kolon_gezgin_altin.json`` were written by running this
file as a script against an untouched checkout of that commit

    cd <checkout of 2971586> && PYTHONPATH=. SCA_MOTOR_DILI=tr python \
        <this file> --yaz <path of the json>

and the tests assert that today's engine reproduces every one of them. A
digest covers the complete column result at full float precision: candidates
(centre, box, sides, class, layer, handles, array cell, source relations),
findings (code, severity, handle, position, details), counters, and the order
of all of them.

Two digests (drawings 369 and 472) were replaced after the circle clip box fix
(``pafta.kolon._daire_kutusu``): in both a circle under an obliquely rotated,
clipped reference lies wholly outside a slanted boundary; the box of its four
quadrant points cleared the boundary (``DISARIDA``) while its exact box
crosses it (``KISMEN`` by the box rule of ``pafta.kirpma``). No column is
produced either way; only the finding code changes. The reference digests of
the two drawings are kept in the file and are still reproduced with the
four-point box (``test_daire_kutusu_duzeltmesi_yalniz_iki_cizimi_degistirir``).
"""
from testler.altin_platformu import yalniz_kayit_platformunda
import hashlib
import json
import math
import os
import random
import sys

import ezdxf
from ezdxf.xclip import XClip

ALTIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "veri", "kolon_gezgin_altin.json")
TOHUM_SAYISI = 720
ACILAR = (0, 0, 0, 17, 30, 45, 90, 137.5, 180, 270)


def _dortgen(x, y, w, h, aci=0.0):
    a = math.radians(aci)
    return [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a))
            for px, py in ((0, 0), (w, 0), (w, h), (0, h))]


def _blok_icerigi(rng, doc, blok, ic_ice_adlari):
    for _ in range(rng.randint(1, 4)):
        tur = rng.choice(("HATCH", "HATCH", "LWPOLYLINE", "LWPOLYLINE", "POLYLINE", "CIRCLE", "LINE", "BOZUK"))
        katman = rng.choice(("0", "KOLON", "KOLON", "DIGER", "GENEL"))
        x, y = rng.uniform(-200, 200), rng.uniform(-200, 200)
        w, h = rng.choice((25, 30, 40, 60)), rng.choice((30, 50, 80, 120))
        kose = _dortgen(x, y, w, h, rng.choice((0, 0, 0, 17, 45, 90)))
        if tur == "HATCH":
            hatch = blok.add_hatch(dxfattribs={"layer": katman})
            if rng.random() < 0.1:
                kose = kose[:3]
            hatch.paths.add_polyline_path(kose, is_closed=rng.random() > 0.05)
            if rng.random() < 0.05:
                hatch.paths.add_polyline_path(_dortgen(x + 5, y + 5, 5, 5), is_closed=True)
            if rng.random() < 0.1:
                hatch.dxf.elevation = (0, 0, rng.choice((10.0, -3.0)))
        elif tur == "LWPOLYLINE":
            bicim = rng.random()
            noktalar = list(kose)
            if bicim < 0.15:
                noktalar.append(noktalar[0])                      # stored closing vertex
            elif bicim < 0.3:
                noktalar.insert(1, ((kose[0][0] + kose[1][0]) / 2, (kose[0][1] + kose[1][1]) / 2))  # mid-edge vertex
            elif bicim < 0.4:
                noktalar = [(px, py, 0.4) for px, py in kose]     # bulged
            elif bicim < 0.5:
                noktalar = kose[:3]
            ek = {"layer": katman}
            if rng.random() < 0.1:
                ek["elevation"] = rng.choice((5.0, -2.0))
            pl = blok.add_lwpolyline(noktalar, format="xyb" if len(noktalar[0]) == 3 else "xy",
                                     close=rng.random() > 0.07, dxfattribs=ek)
            if rng.random() < 0.08:
                pl.dxf.extrusion = (0, 0, -1)
        elif tur == "POLYLINE":
            blok.add_polyline2d(kose if rng.random() > 0.15 else kose[:3], close=rng.random() > 0.1,
                                dxfattribs={"layer": katman})
        elif tur == "CIRCLE":
            blok.add_circle((x, y), rng.choice((15, 20, 30)), dxfattribs={"layer": katman})
        elif tur == "LINE":
            blok.add_line((x, y), (x + w, y + h), dxfattribs={"layer": katman})
        else:
            blok.add_polyline3d([(x, y, 0), (x + w, y, 5), (x + w, y + h, 0)], dxfattribs={"layer": katman})
    if rng.random() < 0.3:
        blok.add_text("ETIKET", dxfattribs={"layer": "YAZI"})
    if ic_ice_adlari and rng.random() < 0.3:
        blok.add_blockref(rng.choice(ic_ice_adlari), (rng.uniform(-100, 100), rng.uniform(-100, 100)),
                          dxfattribs={"layer": rng.choice(("0", "KOLON", "DIGER")),
                                      "xscale": rng.choice((1.0, 2.0, 0.0))})
    if rng.random() < 0.15:
        blok.block.dxf.base_point = (rng.uniform(-50, 50), rng.uniform(-50, 50), 0)


def _plan_blogu(rng, doc, ad):
    """A general-layer outline with axis and inner-hatch evidence, and one without."""
    blok = doc.blocks.new(ad)
    blok.add_text("KOLON APLIKASYON PLANI", dxfattribs={"layer": "YAZI"})
    for x in (0, 500):
        blok.add_line((x, -100), (x, 600), dxfattribs={"layer": "AKS"})
    for y in (0, 500):
        blok.add_line((-100, y), (600, y), dxfattribs={"layer": "AKS"})
    blok.add_lwpolyline(_dortgen(-20, -30, 40, 60), close=True, dxfattribs={"layer": "GENEL"})
    for k in range(rng.randint(2, 4)):
        blok.add_line((-18 + 6 * k, -28), (-8 + 6 * k, -10), dxfattribs={"layer": "KOLON-HATCH"})
    blok.add_lwpolyline(_dortgen(300, 300, 40, 60), close=True, dxfattribs={"layer": "GENEL"})
    if rng.random() < 0.5:
        blok.add_circle((500, 500), 20, dxfattribs={"layer": "GENEL"})


def cizim(tohum):
    """One seeded drawing and the column layers to analyse it with."""
    rng = random.Random(tohum)
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    ic = []
    for i in range(rng.randint(0, 2)):
        ad = f"IC{i}"
        _blok_icerigi(rng, doc, doc.blocks.new(ad), ic[:])
        ic.append(ad)
    adlar = []
    for i in range(rng.randint(1, 4)):
        ad = f"B{i}"
        _blok_icerigi(rng, doc, doc.blocks.new(ad), ic)
        adlar.append(ad)
    if rng.random() < 0.2:
        _plan_blogu(rng, doc, "PLAN")
        adlar.append("PLAN")
    if rng.random() < 0.1:
        doc.blocks.new("BOS")
        adlar.append("BOS")
    for _ in range(rng.randint(2, 8)):
        s = rng.choice((1.0, 1.0, 0.5, 2.0, 100.0, 1e-3))
        ek = {"rotation": rng.choice(ACILAR), "layer": rng.choice(("KOLON", "KOLON", "DIGER", "0", "GENEL")),
              "xscale": s * rng.choice((1, 1, -1)),
              "yscale": s * rng.choice((1.0, 1.0, 1.0, 1.7, -1.0)), "zscale": s}
        secim = rng.random()
        if secim < 0.25:
            ek.update(column_count=rng.randint(1, 3), row_count=rng.randint(1, 3),
                      column_spacing=rng.choice((300, 500, 0, 123.456)), row_spacing=rng.choice((300, 400, 0)))
        konum = (rng.uniform(-5e3, 5e3), rng.uniform(-5e3, 5e3)) if rng.random() > 0.15 else (1000.0, 2000.0)
        ad = rng.choice(adlar)
        ref = msp.add_blockref(ad, konum, dxfattribs=ek)
        if rng.random() < 0.15:
            msp.add_blockref(ad, konum, dxfattribs=dict(ek, layer=rng.choice((ek["layer"], "KOLON"))))  # coincident
        ozel = rng.random()
        if ozel < 0.06:
            ref.dxf.__dict__["xscale"] = rng.choice((1e-20, 0.0, float("nan")))
        elif ozel < 0.10:
            ref.dxf.extrusion = (0, 0, -1)
        elif ozel < 0.13:
            ref.dxf.invisible = 1
        elif ozel < 0.15:
            ref.dxf.row_count = 0
            ref.dxf.column_count = 3
            ref.dxf.column_spacing = 200
        if rng.random() < 0.3:
            x0, y0 = rng.uniform(-250, 50), rng.uniform(-250, 50)
            kirpma = XClip(ref)
            kirpma.set_block_clipping_path([(x0, y0), (x0 + rng.uniform(40, 500), y0 + rng.uniform(40, 500))])
            if rng.random() < 0.1:
                kirpma.disable_clipping()
            elif rng.random() < 0.1:
                kirpma.invert_clipping_path()
    for _ in range(rng.randint(0, 2)):
        msp.add_lwpolyline(_dortgen(rng.uniform(-5e3, 5e3), rng.uniform(-5e3, 5e3), 40, 60), close=True,
                           dxfattribs={"layer": "KOLON"})
    katmanlar = ["KOLON", "GENEL"] + (["0"] if rng.random() < 0.1 else [])
    return doc, katmanlar


def _duz(deger):
    if isinstance(deger, float):
        return repr(deger)
    if isinstance(deger, (list, tuple)):
        return [_duz(v) for v in deger]
    if isinstance(deger, dict):
        return {str(k): _duz(v) for k, v in sorted(deger.items(), key=lambda kv: str(kv[0]))}
    if isinstance(deger, (str, int, bool)) or deger is None:
        return deger
    return str(deger)


def ozet(sonuc):
    """Everything the column result holds, in order, at full precision."""
    kolonlar = [{
        "merkez": k.merkez, "alan": k.alan, "kutu": k.kutu, "tur": k.tur, "handle": k.handle,
        "entity": str(k.entity.dxf.get("handle", "")) if k.entity is not None else None,
        "katman": k.katman, "kose": k.kose_sayisi, "kisa": k.kisa_kenar, "uzun": k.uzun_kenar,
        "durum": str(k.olcu_durumu.value), "noktalar": k.geometri_noktalari, "kaynak": k.kaynak_handle,
        "kaynaklar": k.kaynak_handleleri, "insert": k.kaynak_insert_handle, "zincir": k.insert_zinciri,
        "yerlesim": (k.yerlesim_kimligi, k.yerlesim_satir, k.yerlesim_sutun), "iliskiler": k.kaynak_iliskileri,
    } for k in sonuc.kolonlar]
    bulgular = [{"kod": b.kod, "siddet": b.siddet, "mesaj": b.mesaj, "konum": b.konum, "handle": b.handle,
                 "detay": b.detay} for b in sonuc.bulgular]
    return _duz({"kolonlar": kolonlar, "bulgular": bulgular, "merkezler": sonuc.merkezler,
                 "kisa": sonuc.kisa_kenarlar, "sayilar": (sonuc.acik_kapatilan, sonuc.cakisik_kolon_sayisi,
                                                          sonuc.gecersiz_sayisi, sonuc.cakisik_blok_sayisi,
                                                          sonuc.sifir_olcek_sayisi)})


def kos(tohum, ortusme_denetimi=False):
    """The golden record is of the column detection itself. The overlap pass (pafta.ortusme)
    came later and only appends findings; it is switched off here and its "appends only"
    property is tested on the same drawings below."""
    from pafta.birim import Ayar
    from pafta.kolon import kolonlari_isle

    doc, katmanlar = cizim(tohum)
    return ozet(kolonlari_isle(doc, doc.modelspace(), katmanlar, Ayar.olustur("cm"), duzelt=False,
                               ortusme_denetimi=ortusme_denetimi))


ORTUSME_KODLARI = {"DIKEY_KONTUR_TEKRARI", "DIKEY_KONTUR_ORTUSUYOR", "DIKEY_SAYIM_ARALIGI",
                   "DIKEY_ORTUSME_OLCULEMEDI"}


def test_ortusme_gecisi_yalniz_bulgu_ekler():
    """With the overlap pass on, columns, counters and every earlier finding are unchanged and
    in the same order; the new findings come after them."""
    eklenen = 0
    for t in range(0, TOHUM_SAYISI, 5):
        kapali, acik = kos(88000 + t), kos(88000 + t, ortusme_denetimi=True)
        assert {k: v for k, v in acik.items() if k != "bulgular"} == {k: v for k, v in kapali.items() if k != "bulgular"}
        n = len(kapali["bulgular"])
        assert acik["bulgular"][:n] == kapali["bulgular"]
        assert all(b["kod"] in ORTUSME_KODLARI and b["siddet"] == "UYARI" for b in acik["bulgular"][n:])
        eklenen += len(acik["bulgular"]) - n
    assert eklenen > 0, "the random block drawings do contain overlapping columns"


def parmak_izi(tohum):
    metin = json.dumps(kos(tohum), sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(metin.encode()).hexdigest()[:20]


def _altin():
    with open(ALTIN, encoding="utf-8") as dosya:
        return json.load(dosya)


def test_altin_kayit_baslangic_commitinden():
    kayit = _altin()
    assert kayit["commit"] == "2971586" and len(kayit["ozetler"]) == TOHUM_SAYISI


@yalniz_kayit_platformunda
def test_blok_kolonlari_baglantidan_onceki_motorla_ayni():
    kayit = _altin()
    farkli = [t for t in range(TOHUM_SAYISI) if parmak_izi(88000 + t) != kayit["ozetler"][t]]
    assert farkli == []


@yalniz_kayit_platformunda
def test_daire_kutusu_duzeltmesi_yalniz_iki_cizimi_degistirir(monkeypatch):
    """With the four-point box put back, the reference engine's digests of the two replaced
    drawings come out again: the circle box is the only difference to commit 2971586."""
    from pafta import kolon

    kayit = _altin()
    onceki = kayit["daire_kutusu_duzeltmesi"]["onceki_ozetler"]
    assert sorted(onceki) == ["369", "472"]
    for t, eski_ozet in onceki.items():
        assert kayit["ozetler"][int(t)] != eski_ozet
        yeni = kos(88000 + int(t))
        monkeypatch.setattr(kolon, "_daire_kutusu", lambda n: (
            min(p[0] for p in n), min(p[1] for p in n), max(p[0] for p in n), max(p[1] for p in n)))
        assert parmak_izi(88000 + int(t)) == eski_ozet
        eski = kos(88000 + int(t))
        monkeypatch.undo()
        assert yeni["kolonlar"] == eski["kolonlar"]
        farkli = [(a, b) for a, b in zip(eski["bulgular"], yeni["bulgular"]) if a != b]
        assert len(eski["bulgular"]) == len(yeni["bulgular"]) and len(farkli) == 1
        a, b = farkli[0]
        assert (a["kod"], b["kod"]) == ("KOLON_XCLIP_DISINDA", "KOLON_XCLIP_KISMEN_BELIRSIZ")
        assert a["handle"] == b["handle"] and a["detay"]["cocuk_handle"] == b["detay"]["cocuk_handle"]
        doc, _ = cizim(88000 + int(t))
        assert doc.entitydb[b["detay"]["cocuk_handle"]].dxftype() == "CIRCLE"


def test_altin_kayit_bos_degil():
    """The reference drawings do exercise the block paths (counts taken from the reference engine)."""
    sayac = {}
    kolon = 0
    for t in range(0, TOHUM_SAYISI, 6):
        o = kos(88000 + t)
        kolon += sum(1 for k in o["kolonlar"] if k["tur"] == "INSERT")
        for b in o["bulgular"]:
            sayac[b["kod"]] = sayac.get(b["kod"], 0) + 1
    assert kolon > 150
    for kod in ("KOLON_IC_ICE_INSERT_DESTEKLENMIYOR", "BLOK_SIFIR_OLCEK", "KOLON_HATCH_SINIRI_DESTEKLENMIYOR",
                "KOLON_INSERT_COCUGU_DESTEKLENMIYOR", "KOLON_XCLIP_DISINDA", "KOLON_XCLIP_KISMEN_BELIRSIZ",
                "KOLON_XCLIP_COZULEMEDI", "KOLON_ADAYI_BELIRSIZ", "BLOK_CAKISIK"):
        assert sayac.get(kod, 0) >= 3, kod


def _yollar(monkeypatch, doc, katmanlar):
    """(result through the walker, result with every reference read the previous way, references per path)."""
    from pafta import kolon
    from pafta.birim import Ayar
    from pafta.donusum import referans_gecerli

    asil, sayac = kolon._gezgin_hucreleri, {"gezgin": 0, "onceki": 0}

    def say(ins, *a):
        hucreler = asil(ins, *a)
        # The engine asks the walker before its own validity test; a reference
        # it then refuses is not read on either path and is not counted.
        if hucreler is not None or referans_gecerli(ins):
            sayac["onceki" if hucreler is None else "gezgin"] += 1
        return hucreler

    monkeypatch.setattr(kolon, "_gezgin_hucreleri", say)
    yeni = ozet(kolon.kolonlari_isle(doc, doc.modelspace(), katmanlar, Ayar.olustur("cm"), duzelt=False))
    monkeypatch.setattr(kolon, "_gezgin_hucreleri", lambda *a: None)
    eski = ozet(kolon.kolonlari_isle(doc, doc.modelspace(), katmanlar, Ayar.olustur("cm"), duzelt=False))
    monkeypatch.setattr(kolon, "_gezgin_hucreleri", asil)
    return yeni, eski, sayac


def test_tek_ve_dizi_referanslar_gezginden(monkeypatch):
    """Which references the walker serves: the plain ones and, since the walker's array cells
    are the floats of ezdxf ``multi_insert()``, the arrays as well (until then the arrays of
    this corpus, more than 100 in this sample, kept the previous reading)."""
    toplam = {"gezgin": 0, "onceki": 0}
    for t in range(0, TOHUM_SAYISI, 4):
        doc, katmanlar = cizim(88000 + t)
        yeni, eski, sayac = _yollar(monkeypatch, doc, katmanlar)
        assert yeni == eski
        diziler = sum(1 for r in doc.modelspace().query("INSERT")
                      if r.dxf.get("row_count", 1) != 1 or r.dxf.get("column_count", 1) != 1)
        assert sayac["onceki"] <= diziler
        for ad in toplam:
            toplam[ad] += sayac[ad]
    assert toplam["gezgin"] > 600 and toplam["onceki"] == 0


def test_kopya_olan_blok_cocuklari(monkeypatch):
    """A definition entity that is an in-memory copy is named by its source in the walker's
    leaves: one copy is still matched, two copies of one source fall back to the previous reading."""
    for kopya_sayisi, beklenen_yol in ((1, "gezgin"), (2, "onceki")):
        doc = ezdxf.new("R2010")
        kaynak = doc.blocks.new("KAYNAK").add_hatch(dxfattribs={"layer": "KOLON"})
        kaynak.paths.add_polyline_path(_dortgen(0, 0, 30, 60), is_closed=True)
        blok = doc.blocks.new("B")
        for k in range(kopya_sayisi):
            kopya = kaynak.copy()
            blok.add_entity(kopya)
            kopya.translate(100.0 * k, 0, 0)
        doc.modelspace().add_blockref("B", (500, 700), dxfattribs={"rotation": 30, "layer": "KOLON"})
        yeni, eski, sayac = _yollar(monkeypatch, doc, ["KOLON"])
        assert yeni == eski and len(yeni["kolonlar"]) == kopya_sayisi
        assert sayac[beklenen_yol] == 1
        assert all(k["kaynak"] != kaynak.dxf.handle for k in yeni["kolonlar"])   # the block's own child is named


def test_kirpma_sinifi_gezginin_yapragindan(monkeypatch):
    """Clipped plain references: the walker's leaf class decides for rectangles, and it is the
    class the engine computed from the measured points before the connection."""
    from pafta import kirpma, kolon
    from pafta.birim import Ayar

    asil, sayac = kolon._kirpmaya_gore_ayikla, {}

    def denetle(ins, adaylar, sonuc, handle, siniflar=None):
        if kirpma.kirpma_siniri(ins)[0] != kirpma.KIRPMA_YOK:
            assert len(siniflar) == len(adaylar)
            for aday, sinif in zip(adaylar, siniflar):
                noktalar = (aday[4][1] if aday[4] is not None else None) or aday[1]
                onceki = kirpma.eleman_durumu(ins, noktalar) if noktalar else kirpma.COZULEMEDI
                if sinif is not None:
                    assert sinif == onceki
                    sayac[sinif] = sayac.get(sinif, 0) + 1
        return asil(ins, adaylar, sonuc, handle, siniflar)

    monkeypatch.setattr(kolon, "_kirpmaya_gore_ayikla", denetle)
    rng = random.Random(88900)
    for _ in range(400):
        doc = ezdxf.new("R2010")
        blok = doc.blocks.new("B")
        kose = _dortgen(rng.uniform(-100, 100), rng.uniform(-100, 100), 30, 60, rng.choice((0, 0, 17, 90)))
        if rng.random() < 0.5:
            blok.add_hatch(dxfattribs={"layer": "KOLON"}).paths.add_polyline_path(kose, is_closed=True)
        else:
            blok.add_lwpolyline(kose, close=True, dxfattribs={"layer": "0"})
        xs, ys = [p[0] for p in kose], [p[1] for p in kose]
        for _ in range(3):
            s = rng.choice((1.0, 0.5, 100.0))
            ref = doc.modelspace().add_blockref("B", (rng.uniform(-5e3, 5e3), rng.uniform(-5e3, 5e3)), dxfattribs={
                "layer": "KOLON", "rotation": rng.choice(ACILAR), "xscale": s * rng.choice((1, -1)),
                "yscale": s * rng.choice((1.0, 1.7)), "zscale": s})
            pay = rng.choice((0.0, 1e-9, -1e-9, 1e-6, 5.0, -5.0, 200.0))     # on, a hair off, across, around the box
            x0 = min(xs) - pay + (rng.choice((0, 300)) if pay == 200.0 else 0)
            XClip(ref).set_block_clipping_path([(x0, min(ys) - pay), (max(xs) + pay, max(ys) + pay)])
        kolon.kolonlari_isle(doc, doc.modelspace(), ["KOLON"], Ayar.olustur("cm"), duzelt=False)
    assert all(sayac.get(sinif, 0) > 50 for sinif in (kirpma.ICERIDE, kirpma.DISARIDA, kirpma.KISMEN)), sayac


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--yaz":
        ozetler = [parmak_izi(88000 + t) for t in range(TOHUM_SAYISI)]
        with open(sys.argv[2], "w", encoding="utf-8") as cikti:
            json.dump({"commit": "2971586", "tohum_tabani": 88000, "ozetler": ozetler}, cikti, indent=0)
        print(len(ozetler), "digests written")
    else:
        raise SystemExit("usage: --yaz <json path>")
