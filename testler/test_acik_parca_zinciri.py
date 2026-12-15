"""Sections drawn as several open pieces joined end to end (experiment, 2026-12-15).

``kolon._acik_parca_zincirleri`` closes a section only when the pieces' ends coincide
(floating-point allowance, no drawing gap), every joint joins exactly two pieces, all pieces
lie on one selected layer and one plane without arcs, at least one piece is an open
polyline, and the outline is a simple polygon that is an exact rectangle or that the arm
reading measures. Anything else (a branch, a dangling end, a stair section, an arc, a
second layer) gives no candidate. Synthetic drawings only.
"""
import math

import ezdxf
import pytest

from pafta.geometri import acik_parca_zincirleri
from pafta.kat import KatPaftasi

L_PERDE = [(0, 0), (30, 0), (30, 255), (125, 255), (125, 285), (0, 285)]     # 30x285 + 30x125


# --- topology alone -------------------------------------------------------------------------

def test_iki_acik_parca_tek_kapali_halka_olur_yon_ve_sira_fark_etmez():
    a = [(0, 0, 0), (10, 0, 0), (10, 2, 0)]
    b = [(10, 2, 0), (0, 2, 0), (0, 0, 0)]
    for parcalar in ([a, b], [b, a], [a, b[::-1]], [a[::-1], b]):
        [(durum, siralar, noktalar)] = acik_parca_zincirleri(parcalar, 1e-9)
        assert durum == "KAPALI" and len(siralar) == 2
        assert {(x, y) for x, y, _z in noktalar} == {(0, 0), (10, 0), (10, 2), (0, 2)}
        assert len(noktalar) == 4


def test_sarkan_uc_acik_ucuncu_parca_dallanma():
    a = [(0, 0, 0), (10, 0, 0), (10, 2, 0)]
    b = [(10, 2, 0), (0, 2, 0), (0, 0, 0)]
    assert acik_parca_zincirleri([a], 1e-9)[0][0] == "ACIK"
    assert acik_parca_zincirleri([a, b, [(0, 0, 0), (-5, 0, 0)]], 1e-9)[0][0] == "DALLANIYOR"
    # The same piece twice is a branch, not a thicker outline.
    assert acik_parca_zincirleri([a, b, list(b)], 1e-9)[0][0] == "DALLANIYOR"


def test_gorunur_bosluk_birlesmez_yuvarlama_ici_birlesir_arada_kalan_belirsizdir():
    a = [(0, 0, 0), (10, 0, 0), (10, 2, 0)]
    b = [(10, 2, 0), (0, 2, 0), (0, 0.001, 0)]                       # 0.001 gap: two ends
    assert acik_parca_zincirleri([a, b], 1e-9)[0][0] == "ACIK"
    b = [(10, 2, 0), (0, 2, 0), (0, 4e-10, 0)]                       # rounding: one node
    assert acik_parca_zincirleri([a, b], 1e-9)[0][0] == "KAPALI"
    b = [(10, 2, 0), (0, 2, 0), (0, 1.5e-9, 0)]                      # between: ambiguous
    assert acik_parca_zincirleri([a, b], 1e-9)[0][0] == "DALLANIYOR"


# --- the engine -------------------------------------------------------------------------------

def _donustur(noktalar, aci_derece, oteleme=(500.0, 300.0), ayna=False):
    c, s = math.cos(math.radians(aci_derece)), math.sin(math.radians(aci_derece))
    out = []
    for x, y in noktalar:
        if ayna:
            x = -x
        out.append((oteleme[0] + x * c - y * s, oteleme[1] + x * s + y * c))
    return out


def _koş(tmp_path, ciz, ad="zincir"):
    doc = ezdxf.new()
    for layer in ("COLUMN4", "COLUMN5", "WALL"):
        doc.layers.add(layer)
    msp = doc.modelspace()
    ciz(msp)
    kaynak = tmp_path / f"{ad}.dxf"
    doc.saveas(kaynak)
    return KatPaftasi(kaynak, secimler={"KOLON": ["COLUMN4", "COLUMN5"]}, birim_zorla="cm",
                      analiz_bolgesi=(-1000, -1000, 6000, 6000)).temizle(tmp_path / f"{ad}_sonuc.dxf")


def _zincirler(rapor):
    return [e for e in rapor.dikey_elemanlar if e.get("geometri_turu") == "ZINCIR_KONTUR"]


@pytest.mark.parametrize("aci, ayna", [(0, False), (37, False), (90, True), (213.5, True)])
def test_iki_acik_parcayla_cizilen_l_perde_kollariyla_perde_adayi(tmp_path, aci, ayna):
    p = _donustur(L_PERDE, aci, ayna=ayna)

    def ciz(msp):
        msp.add_lwpolyline(p[:4], dxfattribs={"layer": "COLUMN4"})
        msp.add_lwpolyline(p[3:] + [p[0]], dxfattribs={"layer": "COLUMN4"})

    rapor = _koş(tmp_path, ciz, f"l_{aci}_{ayna}")
    [e] = _zincirler(rapor)
    assert e["geometrik_sekil"] == "L" and e["sinif"] == "PERDE_ADAYI"
    assert e["kol_olculeri"]["kod"] == "KOLLU_KESIT_PERDE_KOLU"
    assert len(e["kaynak_handleleri"]) == 2 and len(e["geometri_noktalari"]) == 6
    assert {r["iliski_turu"] for r in e["kaynak_iliskileri"]} == {"ZINCIR_PARCASI"}


def test_acik_u_ve_kapatan_line_dikdortgen_kolon(tmp_path):
    def ciz(msp):
        msp.add_lwpolyline([(0, 0), (40, 0), (40, 60), (0, 60)], dxfattribs={"layer": "COLUMN4"})
        msp.add_line((0, 60), (0, 0), dxfattribs={"layer": "COLUMN4"})

    [e] = _zincirler(_koş(tmp_path, ciz))
    assert e["sinif"] == "KOLON" and e["geometrik_sekil"] == "DIKDORTGEN"
    assert (e["kisa_kenar"], e["uzun_kenar"]) == pytest.approx((40, 60))
    assert len(e["geometri_noktalari"]) == 4


def test_parca_kopyasi_tek_aday_kapali_kontur_varken_ikinci_aday_yok(tmp_path):
    def ciz(msp):
        msp.add_lwpolyline(L_PERDE, close=True, dxfattribs={"layer": "COLUMN4"})
        msp.add_lwpolyline(L_PERDE[:4], dxfattribs={"layer": "COLUMN4"})
        msp.add_lwpolyline(L_PERDE[3:] + [L_PERDE[0]], dxfattribs={"layer": "COLUMN4"})

    rapor = _koş(tmp_path, ciz)
    assert not _zincirler(rapor)
    [e] = [x for x in rapor.dikey_elemanlar if x["geometrik_sekil"] == "L"]
    assert len(e["kaynak_handleleri"]) == 3       # the pieces joined the closed outline


@pytest.mark.parametrize("durum", ["dallanma", "sarkan_uc", "bosluk", "farkli_katman", "yay",
                                   "yalniz_line", "merdiven", "basamakli", "secilmemis_katman"])
def test_kapanmayan_ya_da_kesit_olmayan_zincir_aday_uretmez(tmp_path, durum):
    def ciz(msp):
        if durum == "dallanma":          # a wall face meets the joint: column or wall end unknown
            msp.add_lwpolyline([(0, 0), (40, 0), (40, 60), (0, 60)], dxfattribs={"layer": "COLUMN4"})
            msp.add_line((0, 60), (0, 0), dxfattribs={"layer": "COLUMN4"})
            msp.add_line((0, 0), (-300, 0), dxfattribs={"layer": "COLUMN4"})
        elif durum == "sarkan_uc":
            msp.add_lwpolyline([(0, 0), (40, 0), (40, 60), (0, 60)], dxfattribs={"layer": "COLUMN4"})
        elif durum == "bosluk":          # 1 mm short: the ends do not coincide
            msp.add_lwpolyline([(0, 0), (40, 0), (40, 60), (0, 60)], dxfattribs={"layer": "COLUMN4"})
            msp.add_line((0, 60), (0, 0.1), dxfattribs={"layer": "COLUMN4"})
        elif durum == "farkli_katman":
            msp.add_lwpolyline([(0, 0), (40, 0), (40, 60), (0, 60)], dxfattribs={"layer": "COLUMN4"})
            msp.add_line((0, 60), (0, 0), dxfattribs={"layer": "COLUMN5"})
        elif durum == "yay":
            msp.add_lwpolyline([(0, 0, 0, 0, 0), (40, 0, 0, 0, 0.4), (40, 60, 0, 0, 0), (0, 60, 0, 0, 0)],
                               format="xyseb", dxfattribs={"layer": "COLUMN4"})
            msp.add_line((0, 60), (0, 0), dxfattribs={"layer": "COLUMN4"})
        elif durum == "yalniz_line":     # LINE loops are read by the four-LINE step and the wall engine
            for a, b in zip(L_PERDE, L_PERDE[1:] + L_PERDE[:1]):
                msp.add_line(a, b, dxfattribs={"layer": "COLUMN4"})
        elif durum == "merdiven":        # steps and an inclined soffit (a stair section)
            basamak = [(0, 0)]
            for i in range(8):
                x, y = basamak[-1]
                basamak += [(x, y + 17), (x + 27, y + 17)]
            msp.add_lwpolyline(basamak, dxfattribs={"layer": "COLUMN4"})
            x, y = basamak[-1]
            msp.add_lwpolyline([(x, y), (x, y - 30), (0, -30), (0, 0)], dxfattribs={"layer": "COLUMN4"})
        elif durum == "basamakli":       # an orthogonal run of small steps closed below
            basamak = [(0, 0)]
            for i in range(8):
                x, y = basamak[-1]
                basamak += [(x, y + 17), (x + 27, y + 17)]
            msp.add_lwpolyline(basamak, dxfattribs={"layer": "COLUMN4"})
            x, y = basamak[-1]
            msp.add_lwpolyline([(x, y), (x, 0), (0, 0)], dxfattribs={"layer": "COLUMN4"})
        elif durum == "secilmemis_katman":
            msp.add_lwpolyline(L_PERDE[:4], dxfattribs={"layer": "WALL"})
            msp.add_lwpolyline(L_PERDE[3:] + [L_PERDE[0]], dxfattribs={"layer": "WALL"})

    rapor = _koş(tmp_path, ciz, durum)
    assert not _zincirler(rapor)
    if durum != "yalniz_line":
        assert not [e for e in rapor.dikey_elemanlar if e.get("geometri_turu") == "LINE_LOOP"]
