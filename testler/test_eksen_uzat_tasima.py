"""Gerçek pafta bulgusu (koordinatlar sabit, tam ötelemeyle anonimleştirildi): kolon merkezi kiriş ekseninden tam tolerans
kadar (10 cm) uzaktaydı. Kayan nokta hatası koordinat büyüklüğüyle değiştiği için
yalnızca taşıma, ekseni kolona uzatıp uzatmamayı ve kiriş etiketini değiştiriyordu.
Sınırda eşit uzaklık, koordinat ofsetinden bağımsız aynı kararı vermeli.
"""
import pytest

from pafta.ortak import eksen_uzat

# Shape of a real case, moved by an exact power-of-two offset (same binade, so
# every difference is bit-identical): the centre sits exactly at the 10 cm
# tolerance; a translated run put it 1.07e-4 further (10.0000529 vs 9.9999458).
KOLON = (-11036.55104985943, -22307.338264517897)
P = (-11251.45142428133, -22317.338210298796)
Q = (-11061.651161830157, -22317.338210298796)


@pytest.mark.parametrize("dy", [0.0, -1.07e-4, 1.07e-4])
@pytest.mark.parametrize("ofset", [(0, 0), (370000, -210000), (1e6, 1e6), (-123456.789, 98765.4321),
                                   (0.1, 0.2), (777777.7, -333333.3)])
def test_sinirdaki_kolon_merkezi_tasimadan_bagimsiz(ofset, dy):
    ox, oy = ofset
    kolon = (KOLON[0], KOLON[1] - dy)
    t = lambda pt: (pt[0] + ox, pt[1] + oy)
    sonuc = eksen_uzat(t(P), t(Q), [t(kolon)], 60.0, 10.0, 1.0)
    assert sonuc is not None
    assert sonuc[1][0] - ox == pytest.approx(KOLON[0], abs=1e-6)


def test_tolerans_disindaki_merkez_yine_reddedilir():
    kolon = (KOLON[0], KOLON[1] + 0.01)  # 10.01 cm > 10 cm
    sonuc = eksen_uzat(P, Q, [kolon], 60.0, 10.0, 1.0)
    assert sonuc[1][0] == pytest.approx(Q[0])


@pytest.mark.parametrize("ofset", [(370000.0, -210000.0), (1e6, -1e6), (-5e5, 2.5e5)])
def test_kolon_merkezi_ve_alani_tasimada_kaymaz(ofset):
    from pafta.ortak import merkez
    from pafta.kolon import poligon_alani
    kare = [(-11061.65, -22332.34), (-11011.65, -22332.34), (-11011.65, -22282.34), (-11061.65, -22282.34)]
    tasinmis = [(x + ofset[0], y + ofset[1]) for x, y in kare]
    m0, m1 = merkez(kare), merkez(tasinmis)
    assert m1[0] - ofset[0] == pytest.approx(m0[0], abs=1e-7)
    assert m1[1] - ofset[1] == pytest.approx(m0[1], abs=1e-7)
    assert poligon_alani(tasinmis) == pytest.approx(2500.0, abs=1e-6)
