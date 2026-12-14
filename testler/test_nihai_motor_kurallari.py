"""Rules added after the AutoCAD comparison of 2026-12-14 (KN-3, KN-4, axes, pick width).

Each scenario is the smallest drawing with the property found on a real sheet:
- beam labels on their own annotation layer (P047: edges on BEAM, labels on BEAM3);
- tagged walls drawn as open face pairs on the column layer (P039);
- an architectural floor plan analysed as a structural one (G04, G06, G15);
- an axis balloon stub drawn apart from its axis line (P047 A-H);
- axis lines on a layer no name identifies (P001).
The drawings are also moved, turned by 90 degrees and drawn in metres: the
rules must not depend on the origin, the direction or the unit.
"""
import math

import ezdxf
import pytest

from pafta.kat import KatPaftasi

DONUSUMLER = {
    "ayni": (1.0, 0.0, (0.0, 0.0), "cm"),
    "otelenmis": (1.0, 0.0, (123456.5, -98765.25), "cm"),
    "donuk": (1.0, 90.0, (0.0, 0.0), "cm"),
    "metre": (0.01, 0.0, (40.0, 25.0), "m"),
}


class _Cizim:
    """Drawing helper applying one similarity transform to everything drawn."""

    def __init__(self, olcek, aci, oteleme):
        self.doc = ezdxf.new("R2010")
        self.msp = self.doc.modelspace()
        self.k, self.aci, self.t = olcek, aci, oteleme
        self._c, self._s = math.cos(math.radians(aci)), math.sin(math.radians(aci))

    def p(self, x, y):
        x, y = x * self.k, y * self.k
        return (x * self._c - y * self._s + self.t[0], x * self._s + y * self._c + self.t[1])

    def cizgi(self, a, b, katman):
        self.msp.add_line(self.p(*a), self.p(*b), dxfattribs={"layer": katman})

    def kutu(self, x, y, w, h, katman):
        self.msp.add_lwpolyline([self.p(x, y), self.p(x + w, y), self.p(x + w, y + h), self.p(x, y + h)],
                                close=True, dxfattribs={"layer": katman})

    def yazi(self, metin, x, y, katman, boy=10, aci=0.0):
        self.msp.add_text(metin, dxfattribs={"layer": katman, "height": boy * self.k,
                                             "insert": self.p(x, y), "rotation": aci + self.aci})

    def daire(self, x, y, r, katman):
        self.msp.add_circle(self.p(x, y), r * self.k, dxfattribs={"layer": katman})

    def kaydet(self, yol):
        self.doc.saveas(yol)
        return yol


def _kalip_plani(c, *, etiket_katmani="KIRIS_YAZI", etiketler=True, kolon_etiketi=True):
    """4 x 2 columns 30/30 with a 30 cm beam between neighbours of each row."""
    # The beam layer plots with its own pen, as drawn in practice: the A1
    # rule (pafta/kat.py) needs a separating evidence for a reliable beam.
    ((c.doc.layers.get("KIRIS") if "KIRIS" in c.doc.layers else c.doc.layers.add("KIRIS"))).dxf.color = 2
    for i in range(4):
        for j in range(2):
            c.kutu(i * 600, j * 500, 30, 30, "KOLON")
            if kolon_etiketi:
                c.yazi(f"S{i + 4 * j + 1} (30/30)", i * 600 + 40, j * 500 + 40, "KOLON_YAZI")
    n = 0
    for j in range(2):
        for i in range(3):
            n += 1
            x0, x1, y = i * 600 + 30, (i + 1) * 600, j * 500
            c.cizgi((x0, y), (x1, y), "KIRIS")
            c.cizgi((x0, y + 30), (x1, y + 30), "KIRIS")
            if etiketler:
                c.yazi(f"K{100 + n} (30/60)", x0 + 100, y + 8, etiket_katmani)


def _kos(yol, cikis, birim):
    with KatPaftasi(yol, kapsam_onayli=True, birim_zorla=birim) as pafta:
        return pafta.temizle(str(cikis)).to_dict()


def _etiketli_kirisler(rapor):
    return sorted(a["kanitlar"]["kaynak_etiket"].get("etiket") for a in rapor["kiris_adaylari"]
                  if a["kanitlar"]["kaynak_etiket"].get("durum") == "KAYNAKTA_ESLESTI")


# ---------------------------------------------------------------- KN-4 beam label layer
@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_beam_labels_on_their_own_annotation_layer_are_matched(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, oteleme)
    _kalip_plani(c)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", birim)
    assert rapor["kiris_sayisi"] == 6
    assert len(_etiketli_kirisler(rapor)) == 6


def test_label_layer_with_too_few_beam_labels_is_not_used(tmp_path):
    # Four labels: below the vote threshold of five, the layer proves nothing.
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c, etiketler=False)
    for n in range(4):
        c.yazi(f"K{101 + n} (30/60)", n % 3 * 600 + 130, n // 3 * 500 + 8, "KIRIS_YAZI")
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert _etiketli_kirisler(rapor) == []


def test_mixed_text_layer_is_not_a_beam_label_layer(tmp_path):
    # Six beam labels among thirty other notes on the layer: 17 %, below the 60 % share.
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c, etiket_katmani="YAZI")
    for n in range(30):
        c.yazi(f"NOT {n}", 3000 + n * 50, 3000, "YAZI")
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert _etiketli_kirisler(rapor) == []


def test_label_layer_holding_line_work_is_not_borrowed(tmp_path):
    # The label layer has edges of its own: it is a drawing layer, selected or not by the user.
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c)
    c.cizgi((5000, 5000), (5300, 5000), "KIRIS_YAZI")
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert _etiketli_kirisler(rapor) == []


# ---------------------------------------------------------------- KN-1 walls on the column layer
@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_tagged_wall_face_pairs_on_the_column_layer_are_walls(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, oteleme)
    _kalip_plani(c)
    for k in range(6):
        x0, y0 = 100 + k * 400, 1500
        c.cizgi((x0, y0), (x0 + 300, y0), "KOLON")
        c.cizgi((x0, y0 + 30), (x0 + 300, y0 + 30), "KOLON")
        c.yazi(f"PB{k + 1} (30/300)", x0 + 50, y0 + 40, "KIRIS_YAZI")
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", birim)
    perdeler = [e for e in rapor["dikey_elemanlar"]
                if (e.get("kaynak_semantik_kaniti") or {}).get("durum") == "PERDE_ETIKETI_IKI_OLCUSUYLE_ESLESTI"]
    assert sorted(e["kaynak_semantik_kaniti"]["etiket"] for e in perdeler) == [f"PB{k}" for k in range(1, 7)]
    assert all(e["sinif"] == "PERDE_ADAYI" for e in perdeler)
    assert rapor["kiris_sayisi"] == 6
    assert any(b["kod"] == "PERDE_KOLON_KATMANINDA_ETIKETLI" for b in rapor["bulgular"])


# ---------------------------------------------------------------- KN-3 architectural plan
def _mimari_yazilar(c):
    for n, ad in enumerate(("SALON", "MUTFAK", "BANYO", "YATAK ODASI", "ANTRE")):
        c.yazi(ad, 100 + n * 350, 250, "MAHAL", boy=15)


@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_architectural_plan_yields_only_uncertain_candidates(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, oteleme)
    _kalip_plani(c, etiketler=False, kolon_etiketi=False)
    _mimari_yazilar(c)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", birim)
    assert any(b["kod"] == "KAPSAM_MIMARI_PLAN" for b in rapor["bulgular"])
    assert rapor["guvenilir_kiris_sayisi"] == 0
    assert rapor["belirsiz_kiris_sayisi"] == len(rapor["kiris_adaylari"]) > 0
    assert rapor["dikey_sinif_sayilari"]["KOLON"] == 0 and rapor["dikey_sinif_sayilari"]["PERDE_ADAYI"] == 0
    # Nothing is hidden: every outline is still reported.
    assert rapor["dikey_sinif_sayilari"]["BELIRSIZ"] == 8


def test_same_geometry_without_room_names_is_unchanged(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c, etiketler=False, kolon_etiketi=False)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert not any(b["kod"] in ("KAPSAM_MIMARI_PLAN", "CIZIM_TURU_KARISIK") for b in rapor["bulgular"])
    assert rapor["dikey_sinif_sayilari"]["KOLON"] == 8
    assert rapor["guvenilir_kiris_sayisi"] == 6


def test_two_room_names_are_not_enough(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c, etiketler=False, kolon_etiketi=False)
    c.yazi("BALKON", 100, 250, "MAHAL")
    c.yazi("WC", 500, 250, "MAHAL")
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    assert not any(b["kod"] == "KAPSAM_MIMARI_PLAN" for b in rapor["bulgular"])
    assert rapor["dikey_sinif_sayilari"]["KOLON"] == 8


def test_room_names_over_a_labelled_structural_plan_only_warn(tmp_path):
    # Member labels tie the beams to the source: a mixed drawing, classes kept.
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c)
    _mimari_yazilar(c)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    kodlar = {b["kod"] for b in rapor["bulgular"]}
    assert "CIZIM_TURU_KARISIK" in kodlar and "KAPSAM_MIMARI_PLAN" not in kodlar
    assert rapor["guvenilir_kiris_sayisi"] == 6
    assert rapor["dikey_sinif_sayilari"]["KOLON"] == 8


def test_structural_plan_title_keeps_an_unlabelled_plan_structural(tmp_path):
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _kalip_plani(c, etiketler=False, kolon_etiketi=False)
    _mimari_yazilar(c)
    c.yazi("ZEMIN KAT KALIP PLANI (1/50)", 600, -100, "BASLIK", boy=30)
    rapor = _kos(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    kodlar = {b["kod"] for b in rapor["bulgular"]}
    assert "KAPSAM_MIMARI_PLAN" not in kodlar and "CIZIM_TURU_KARISIK" in kodlar
    assert rapor["dikey_sinif_sayilari"]["KOLON"] == 8


# ---------------------------------------------------------------- axes
def _aks_plani(c, *, aks_katmani, bosluk, balon_katmani="BALON"):
    _kalip_plani(c)
    for i, ad in enumerate("ABCD"):
        x = i * 600 + 15
        c.cizgi((x, -100), (x, 700), aks_katmani)                    # axis line
        c.cizgi((x, 700 + bosluk), (x, 760 + bosluk), aks_katmani)   # balloon stub beyond the dimension gap
        c.daire(x, 790 + bosluk, 30, balon_katmani)
        c.yazi(ad, x - 8, 780 + bosluk, "AKS_YAZI", boy=20)
    for j, ad in enumerate("12"):
        y = j * 500 + 15
        c.cizgi((-100, y), (2000, y), aks_katmani)
        c.cizgi((-160 - bosluk, y), (-100 - bosluk, y), aks_katmani)
        c.daire(-190 - bosluk, y, 30, balon_katmani)
        c.yazi(ad, -198 - bosluk, y - 10, "AKS_YAZI", boy=20)


def _akslar(yol, cikis, birim):
    with KatPaftasi(yol, kapsam_onayli=True, birim_zorla=birim) as pafta:
        pafta.temizle(str(cikis))
        return pafta.aks_uret(str(cikis) + "_aks.dxf", tahmini_aks_uret=True)


@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_balloon_stub_apart_from_its_axis_labels_the_axis(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, oteleme)
    _aks_plani(c, aks_katmani="AKS", bosluk=120)
    sonuc = _akslar(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", birim)
    assert sorted(a["etiket"] for a in sonuc.kaynak_akslar if a.get("etiket")) == ["1", "2", "A", "B", "C", "D"]
    assert len(sonuc.kaynak_akslar) == 6
    assert not any(k.get("durum") == "AKS_BALON_BAGLANTILI_PARCA_BELIRSIZ" for k in sonuc.kaynak_aks_adaylari)


def test_balloon_stub_far_from_any_axis_stays_uncertain(tmp_path):
    # Gap of 5 m against an 8 m axis: beyond half the longer run, not a continuation.
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    _aks_plani(c, aks_katmani="AKS", bosluk=500)
    sonuc = _akslar(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", "cm")
    dusey = [a for a in sonuc.kaynak_akslar if a["yon"] == "D"]
    assert [a.get("etiket") for a in dusey] == [None] * 4
    assert sum(k.get("durum") == "AKS_BALON_BAGLANTILI_PARCA_BELIRSIZ" for k in sonuc.kaynak_aks_adaylari) >= 4


@pytest.mark.parametrize("ad", sorted(DONUSUMLER))
def test_axis_layer_without_a_name_is_found_from_its_balloons(tmp_path, ad):
    olcek, aci, oteleme, birim = DONUSUMLER[ad]
    c = _Cizim(olcek, aci, oteleme)
    _aks_plani(c, aks_katmani="PEND2", bosluk=0, balon_katmani="PENC3")
    sonuc = _akslar(c.kaydet(tmp_path / "a.dxf"), tmp_path / "o.dxf", birim)
    assert sorted(a["etiket"] for a in sonuc.kaynak_akslar if a.get("etiket")) == ["1", "2", "A", "B", "C", "D"]
    assert any(b.kod == "AKS_KATMANI_BALONLARDAN" for b in sonuc.bulgular)


def test_fewer_than_five_balloons_name_no_axis_layer(tmp_path):
    from pafta.aks_etiket import aks_katmani_onerisi
    c = _Cizim(1.0, 0.0, (0.0, 0.0))
    for i, ad in enumerate("ABCD"):
        c.cizgi((i * 600, 0), (i * 600, 700), "PEND2")
        c.daire(i * 600, 730, 30, "PENC3")
        c.yazi(ad, i * 600 - 8, 720, "YAZI", boy=20)
    assert aks_katmani_onerisi(c.doc).durum == "YETERSIZ"


def test_single_precision_coordinates_use_the_single_precision_bound():
    import struct
    from pafta.aks import _tek_duyarlikli
    tek = [struct.unpack("f", struct.pack("f", v))[0] for v in (0.14288044, 3.5, 1234.5678)]
    assert _tek_duyarlikli(tek)
    assert not _tek_duyarlikli([0.1, 3.5])
    assert not _tek_duyarlikli([])
