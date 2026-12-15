"""Closed L/T/U outlines read by their arms count as the other representation (proposal B).

They never suggest a scale; next to a suggestion they join the cross-representation count
of a second standard scale, which still needs MIN_ESLESME (5) positions. Synthetic only.
"""
import ezdxf

from pafta.etiket_olcek import MIN_ESLESME, _kollu_sekiller, etiket_olcek_onerisi
from testler.test_etiket_olcek_capraz_temsil import ADIM, _cizgi, _grup, _kapali

PLAN = 5000.0   # 1/50, paper metres
DETAY = 2500.0  # 1/25


def _l_perde(msp, x, y, olcek, kalinlik=30, kol1=285, kol2=125, katman="PERDE", etiket=None, no=0):
    t, a, b = kalinlik / olcek, kol1 / olcek, kol2 / olcek
    msp.add_lwpolyline([(x, y), (x + a, y), (x + a, y + t), (x + t, y + t), (x + t, y + b), (x, y + b)],
                       close=True, dxfattribs={"layer": katman})
    msp.add_text(etiket or f"SZ{no} {kalinlik}/{kol1}", height=0.002,
                 dxfattribs={"insert": (x + a / 2, y - 0.004)})


def _l_grubu(msp, adet, olcek, y=-0.2):
    for i in range(adet):
        _l_perde(msp, i * ADIM * 1.6, y, olcek, no=i)


def test_l_kontur_kollarina_ayrilir_ve_tek_konumda_durur():
    doc = ezdxf.new("R2010")
    _l_perde(doc.modelspace(), 0.0, 0.0, PLAN)
    sekiller = list(_kollu_sekiller(doc.modelspace()))
    assert len(sekiller) == 2
    assert {tuple(round(v * PLAN) for v in s[6]) for s in sekiller} == {(285, 30), (125, 30)}
    assert len({s[2:6] for s in sekiller}) == 1  # one position: the outline's box


def test_cizgi_yedegi_onerisi_bes_l_perdeyle_celiskiye_doner():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _grup(msp, 8, olcek=DETAY, cizim=_cizgi, etiket=lambda i: f"S{i} (30/70)")
    _l_grubu(msp, MIN_ESLESME, PLAN)
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "CELISKILI"
    assert [r[1:] for r in oneri.rakip] == [(PLAN, MIN_ESLESME)]


def test_dort_l_perde_esigin_altinda_kalir():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _grup(msp, 8, olcek=DETAY, cizim=_cizgi, etiket=lambda i: f"S{i} (30/70)")
    _l_grubu(msp, MIN_ESLESME - 1, PLAN)
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI" and oneri.cm_per_birim == DETAY


def test_kapali_sekil_onerisi_baska_olcekteki_l_perdelerle_celiskiye_doner():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _grup(msp, 8, olcek=PLAN, cizim=_kapali, etiket=lambda i: f"S{i} (30/70)")
    _l_grubu(msp, MIN_ESLESME, DETAY)
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "CELISKILI" and [r[1:] for r in oneri.rakip] == [(DETAY, MIN_ESLESME)]


def test_ayni_olcekteki_l_perdeler_oneriyi_degistirmez():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    _grup(msp, 8, olcek=PLAN, cizim=_kapali, etiket=lambda i: f"S{i} (30/70)")
    _l_grubu(msp, 8, PLAN)
    oneri = etiket_olcek_onerisi(doc)
    assert oneri.durum == "ONERI" and oneri.cm_per_birim == PLAN


def test_l_perdeler_tek_basina_olcek_onermez():
    doc = ezdxf.new("R2010")
    _l_grubu(doc.modelspace(), 8, PLAN)
    assert etiket_olcek_onerisi(doc).durum == "YETERSIZ"
