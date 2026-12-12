"""CD-07 / CD-07b: no automatic unit when contradicting evidence is drawn in another CAD form.

The generator follows the independent audit (Codex, Birim-Guvenligi-Derin-
Denetim/betikler/uret.py): four 300 x 500 mm and one 200 x 500 mm column, five
30 x 50 mm auxiliary marks, a 250 x 2500 mm wall and two beam faces. The
physical truth is the generator's, fixed before running the engine:

* auxiliary marks on the column layer ("ortak") with the real columns drawn in
  any CAD form  -> automatic unit must STOP (the marks alone say cm);
* auxiliary marks on their own layer ("ayri") and matching header -> the true
  unit is selected, including a column stored with a collinear mid-edge vertex.
"""
from __future__ import annotations

import math

import ezdxf
import pytest

from pafta.birim import BirimBelirsizHatasi, birim_tahmin
from pafta.kat import KatPaftasi

OLCEK = {"mm": 1.0, "cm": 0.1, "m": 0.001}
BASLIK = {"mm": 4, "cm": 5, "m": 6}


def _pafta(tur="M", yardimci="ortak", baslik=0, birim="mm", ters=False, etiket=0, aci=0.0):
    d = ezdxf.new()
    d.header["$INSUNITS"] = baslik
    m = d.modelspace()
    for layer in ("KOLON", "AUX", "PERDE", "KIRIS"):
        d.layers.add(layer)
    s = OLCEK[birim]
    c, sn = math.cos(math.radians(aci)), math.sin(math.radians(aci))

    def tr(x, y):
        return ((x * c - y * sn) * s, (x * sn + y * c) * s)

    def rect(x, y, b, h, kind, layer):
        p = [(x, y), (x + b, y), (x + b, y + h), (x, y + h)]
        if kind == "M":
            p.insert(1, (x + b / 2, y))
        p = [tr(*q) for q in p]
        at = {"layer": layer}
        if kind == "P":
            m.add_polyline2d(p, close=True, dxfattribs=at)
        elif kind == "H":
            m.add_hatch(dxfattribs=at).paths.add_polyline_path(p, is_closed=True)
        elif kind == "L":
            for a, b2 in zip(p, p[1:] + p[:1]):
                m.add_line(a, b2, dxfattribs=at)
        else:
            m.add_lwpolyline(p, close=True, dxfattribs=at)

    for j in (list(range(10))[::-1] if ters else range(10)):
        x = (j % 5) * 4500
        if j >= 5:
            rect(0 if yardimci == "kopya" else x, 6000, 30, 50, "W", "AUX" if yardimci == "ayri" else "KOLON")
        else:
            b = 200 if j == 4 else 300
            rect(x, 0, b, 500, tur[j % len(tur)], "KOLON")
            if etiket:
                m.add_text(f"S{j + 1} {b // 10 * etiket}/{50 * etiket}",
                           dxfattribs={"insert": tr(x + b / 2, 250), "height": 30 * s})
    rect(8000, 2000, 250, 2500, "W", "PERDE")
    for y in (100, 400):
        m.add_line(tr(300, y), tr(4500, y), dxfattribs={"layer": "KIRIS"})
    return d


@pytest.mark.parametrize("tur", ["M", "P", "L", "H", "MPLHH", "MPLHW"])
@pytest.mark.parametrize("ters", [False, True])
def test_karsi_kanit_baska_gosterimde_otomatik_secimi_durdurur(tur, ters):
    sonuc = birim_tahmin(_pafta(tur, ters=ters), ["KOLON"])
    assert sonuc.birim is None
    assert "BIRIM_GEO_TUTARSIZ" in {b.kod for b in sonuc.bulgular}


@pytest.mark.parametrize("baslik", [4, 5])
def test_baslik_kayip_kaniti_ortmez(baslik):
    # B1/B2: neither a matching nor a wrong header may hide the lost section.
    assert birim_tahmin(_pafta("M", baslik=baslik), ["KOLON"]).birim is None


@pytest.mark.parametrize("birim", ["mm", "cm", "m"])
@pytest.mark.parametrize("aci", [0.0, 33.0])
def test_dogrusal_ara_noktali_kolon_tam_kanit(birim, aci):
    # D0-D2: four plain and one mid-edge-vertex rectangle are five sections.
    sonuc = birim_tahmin(_pafta("WWWWM", "ayri", BASLIK[birim], birim, aci=aci), ["KOLON"])
    assert sonuc.birim == birim
    assert sonuc.bagimsiz_kaynak_adedi == 5


@pytest.mark.parametrize("tur", ["W", "M", "WWWWM", "MWMWM"])
def test_ayni_fiziksel_geometri_ayni_karar(tur):
    kararlar = {birim_tahmin(_pafta(tur, "ayri", 4, "mm", ters=t), ["KOLON"]).birim for t in (False, True)}
    assert kararlar == {"mm"}


def test_aynali_ara_noktali_kolon_kanit_sayilir():
    d = _pafta("WWWWM", "ayri", 4, "mm")
    for e in d.modelspace().query("LWPOLYLINE"):
        pts = [(-p[0], p[1]) for p in e.get_points("xy")]  # OCS x of a (0,0,-1) outline
        e.set_points(pts, format="xy")
        e.dxf.extrusion = (0, 0, -1)
    assert birim_tahmin(d, ["KOLON"]).birim == "mm"


def test_tek_basina_yeni_gosterim_yetki_vermez():
    # Legacy POLYLINE / LINE / HATCH alone never select a unit (first stage).
    for tur in ("P", "L", "H"):
        assert birim_tahmin(_pafta(tur, "ayri", 4, "mm"), ["KOLON"]).birim is None


def _kos(tmp_path, doc, **kw):
    p = tmp_path / "girdi.dxf"
    doc.saveas(p)
    with KatPaftasi(p, secimler={k: [k] for k in ("KOLON", "PERDE", "KIRIS")}, **kw) as k:
        return k, k.temizle(tmp_path / "cikti.dxf")


def test_tam_akis_ara_noktali_kolonda_min_kesit_kaybolmaz(tmp_path):
    k, z = _kos(tmp_path, _pafta("WWWWM", "ayri", 4, "mm"), kapsam_onayli=True)
    assert k.ayar.birim == "mm"
    assert z.fiziksel_on_kontrol_durumu == "KOSULLU_ON_TARAMA"
    # one 200 mm (20 cm) column is below the 30 cm screening value
    assert sum(b.kod == "KOLON_MIN_KESIT" for b in z.bulgular) == 1


@pytest.mark.parametrize("kapsam", [True, False])
def test_tam_akis_kapsam_onayi_celiskiyi_kaldirmaz(tmp_path, kapsam):
    with pytest.raises(BirimBelirsizHatasi):
        _kos(tmp_path, _pafta("M"), kapsam_onayli=kapsam)


def test_elle_secimde_celiski_fiziksel_kapiyi_kapatir(tmp_path):
    k, z = _kos(tmp_path, _pafta("M"), kapsam_onayli=True, birim_zorla="mm")
    assert k.ayar.birim == "mm"
    assert z.fiziksel_on_kontrol_durumu == "DEGERLENDIRILEMEDI"
    assert all(x.get("fiziksel_olculer") is None for x in z.dikey_elemanlar)


def test_etiket_olcegi_celiskisi_fiziksel_kapiyi_kapatir(tmp_path):
    # E4: true cm geometry, labels written at twice the size; warning AND closed gate.
    k, z = _kos(tmp_path, _pafta("W", "ayri", 5, "cm", etiket=2), kapsam_onayli=True)
    kodlar = {b.kod for b in z.bulgular}
    assert k.ayar.birim == "cm"
    assert "ETIKET_OLCEGI_BIRIMLE_UYUSMUYOR" in kodlar
    assert z.fiziksel_on_kontrol_durumu == "DEGERLENDIRILEMEDI"
    assert "KOLON_MIN_KESIT" not in kodlar


@pytest.mark.parametrize("tur", ["L", "P", "H"])
@pytest.mark.parametrize("olcek", [1.0, 10.0, 0.01])
def test_desteksiz_karsi_olcu_de_durdurur(tur, olcek):
    # Codex T3 "denge": five 42 x 74 LW sections and five 10x larger sections in
    # another CAD form. In mm (x10) the large ones fit no unit range at all;
    # as LWPOLYLINE they would stop the vote, so as LINE/POLYLINE/HATCH too.
    d = ezdxf.new()
    d.header["$INSUNITS"] = 0
    m = d.modelspace()
    for j in range(5):
        for w, h, x, kind in ((42, 74, j * 2000, "W"), (420, 740, j * 2000 + 700, tur)):
            p = [(x * olcek, 0), ((x + w) * olcek, 0), ((x + w) * olcek, h * olcek), (x * olcek, h * olcek)]
            if kind == "P":
                m.add_polyline2d(p, close=True, dxfattribs={"layer": "KOLON"})
            elif kind == "H":
                m.add_hatch(dxfattribs={"layer": "KOLON"}).paths.add_polyline_path(p, is_closed=True)
            elif kind == "L":
                for a, b in zip(p, p[1:] + p[:1]):
                    m.add_line(a, b, dxfattribs={"layer": "KOLON"})
            else:
                m.add_lwpolyline(p, close=True, dxfattribs={"layer": "KOLON"})
    assert birim_tahmin(d, ["KOLON"]).birim is None
