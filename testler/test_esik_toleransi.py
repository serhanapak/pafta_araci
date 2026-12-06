"""Ön tarama eşikleri çizim gürültüsüne karşı kararlı olmalı (gerçek G01 değerleri)."""
from pafta.geometri import esik_altinda


def test_cizim_gurultusu_esik_altinda_sayilmaz():
    # G01 zemin, handle 4CE0F9: 30 cm çizilmiş kolon 29.999911785125732 ölçüldü
    # ve "30 cm altında" diye KOLON_MIN_KESIT üretiyordu.
    assert not esik_altinda(29.999911785125732, 30.0)
    assert not esik_altinda(30.00021, 30.0)


def test_gercekten_kucuk_kesit_esik_altinda_kalir():
    assert esik_altinda(29.9, 30.0)
    assert esik_altinda(25.0, 30.0)


def test_tolerans_birimle_olceklenir():
    assert not esik_altinda(299.99911785125732, 300.0)  # aynı kolon mm
    assert esik_altinda(299.0, 300.0)
