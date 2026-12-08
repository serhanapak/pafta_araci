from dataclasses import dataclass, field
from collections import Counter

from pafta.hata import Bulgu
from pafta.dil import _m, _mf


@dataclass
class BlokSonuc:
    adet: int = 0
    isimler: dict = field(default_factory=dict)
    bulgular: list = field(default_factory=list)


def blok_tani(doc):
    sonuc = BlokSonuc()
    msp = doc.modelspace()

    bloklar = list(msp.query("INSERT"))
    sonuc.adet = len(bloklar)

    sayac = Counter()
    ayna = {}
    aci = {}

    for ins in bloklar:
        ad = ins.dxf.name
        sayac[ad] += 1

        handle = ins.dxf.handle

        x = ins.dxf.xscale
        y = ins.dxf.yscale
        z = ins.dxf.zscale

        donus = ins.dxf.rotation

        if x == 0 or y == 0 or z == 0:
            sonuc.bulgular.append(
                Bulgu(
                    "BLOK_SIFIR_OLCEK",
                    "HATA",
                    _mf("{0} bloğunda sıfır ölçek bulundu.", ad),
                    handle=handle
                )
            )

        # Mirrored (negative scale) and out-of-range rotation INSERTs are
        # ordinary CAD practice and are transformed correctly downstream. They
        # are reported once per block name as information, not as warnings:
        # one architectural sheet produced 981 per-insert warnings (audit).
        if x < 0 or y < 0 or z < 0:
            ayna.setdefault(ad, []).append(handle)
        if not (0 <= donus < 360):
            aci.setdefault(ad, []).append(handle)

    for kod, grup, metin in (
        ("BLOK_NEGATIF_OLCEK", ayna, _m("aynalanmış (negatif ölçekli) yerleşim")),
        ("BLOK_DONUS_ACISI", aci, _m("0–360° dışı dönüş açısı")),
    ):
        for ad, handles in grup.items():
            sonuc.bulgular.append(Bulgu(
                kod, "BILGI",
                _mf("{0} bloğunda {1} {2}; geometri dönüşümle doğru okunur.", ad, len(handles), metin),
                handle=handles[0],
                detay={"adet": len(handles), "handlelar": handles[:50]},
            ))

    sonuc.isimler = dict(sayac)

    return sonuc
