"""Uçları tam kiriş genişliği kadar kaydırılmış iki ray, ölçekten bağımsız aynı karar.

Gerçek pafta K100 (metamorfik ×10 varyantı): iki LINE 20 cm aralıklı, uçları da
tam 20 cm kaydırılmış. Uç kayması = sınır olduğu için ×1'de çift, ×10'da 4e-14
bağıl kayan nokta gürültüsüyle tekil çizgi oluyordu. Koordinatlar gerçek değerlerdir.
"""
import pytest

import pafta.kiris as K
from pafta.birim import Ayar, OlcekModeli

HAM_CM = 0.00020000000000000017
CIZGILER = {
    1: [((-0.8270851718214782, 0.7695582485769774), (-0.8270851718214782, 0.9355582485771448)),
        ((-0.8230851718214782, 0.7735582485769774), (-0.8230851718214782, 0.9315582485771448))],
    10: [((-2.228326527306054, -0.49726930413692294), (-2.228326527306054, 1.1627306958647505)),
         ((-2.188326527306055, -0.4572693041369238), (-2.188326527306055, 1.1227306958647496))],
}


@pytest.mark.parametrize("olcek", [1, 10])
def test_uc_kaymasi_genislige_esit_raylar_olcekten_bagimsiz_cift_olur(olcek):
    ayar = Ayar.olustur("cm", OlcekModeli.acik_kalibrasyon("cm", HAM_CM * olcek))
    sonuc = K._parcalari_ve_ciftleri_bul(CIZGILER[olcek], ["A", "B"], ayar, [])
    eksenler, _, tekiller = sonuc[0], sonuc[1], sonuc[2]
    assert len(eksenler) == 1 and len(tekiller) == 0
