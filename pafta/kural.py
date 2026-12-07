from ezdxf.enums import TextEntityAlignment

from pafta.birim import CARPAN
from pafta.geometri import esik_altinda
from pafta.hata import Bulgu
from pafta.isaret import appid_tanimla, isaretle, uretilenleri_temizle, ISARET_HATA
from pafta.kolon import KolonOlcuDurumu
from pafta.hata import HataKodu
from pafta.dil import _m, _mf
from pafta.yonetmelik import TBDY_2018

HATA_KATMAN = "PAFTA_HATA"


def tbdy_on_kontrol(kolon_sonuc, ayar, *, fiziksel_olcek_guvenli=True, gerekce=None) -> list[Bulgu]:
    bulgular: list[Bulgu] = []
    scale = getattr(ayar, "olcek_modeli", None)
    profil = getattr(ayar, "yonetmelik", None) or TBDY_2018

    def physical(value):
        return scale.uzunluk_hamdan_fiziksele(value) if scale is not None else value

    for kb in kolon_sonuc.kolonlar:
        if kb.olcu_durumu != KolonOlcuDurumu.KESIN:
            durum = KolonOlcuDurumu(kb.olcu_durumu).value
            yakin_olcu = (
                _mf(" Yaklaşık bbox kısa kenarı: {0:.1f} {1}.", physical(kb.kisa_kenar), ayar.birim)
                if fiziksel_olcek_guvenli and durum == KolonOlcuDurumu.YAKLASIK.value and kb.kisa_kenar > 0
                else ""
            )
            bulgular.append(
                Bulgu(
                    HataKodu.KOLON_KESIT_OLCUSU_DOGRULANAMADI,
                    "UYARI",
                    _mf("Kolon ölçüsü {0} olduğundan minimum kesit kontrolü yapılamadı.{1}", durum, yakin_olcu),
                    konum=(float(kb.merkez[0]), float(kb.merkez[1])),
                    handle=kb.handle,
                    detay={
                        "olcu_durumu": durum,
                        "yaklasik_kisa_kenar": kb.kisa_kenar if yakin_olcu else None,
                        "olcu_birimi": "HAM_CAD_BIRIMI",
                        "yaklasik_kisa_kenar_fiziksel": physical(kb.kisa_kenar) if yakin_olcu else None,
                        "fiziksel_birim": ayar.birim if yakin_olcu else None,
                    },
                )
            )
            continue
        if not fiziksel_olcek_guvenli:
            # Keep the source geometry visible, but do not compare it with a
            # physical code threshold when the selected scale conflicts with
            # available unit evidence.
            olcu = None
            if kb.olcu_durumu == KolonOlcuDurumu.KESIN and kb.kisa_kenar > 0:
                olcu = kb.kisa_kenar
            bulgular.append(Bulgu(
                "FIZIKSEL_ON_KONTROL_BIRIM_CELISKISI", "UYARI",
                _m("Fiziksel minimum kesit ön kontrolü değerlendirilmedi; seçilen ölçek için yeterli ve çelişkisiz kanıt bulunmuyor. "
                "Ham geometri analizi bu uyarıdan bağımsızdır."),
                konum=(float(kb.merkez[0]), float(kb.merkez[1])), handle=kb.handle,
                detay={"kontrol_turu": "DEGERLENDIRILEMEDI", "olcu_birimi": "HAM_CAD_BIRIMI",
                       "kisa_kenar_ham": olcu, "fiziksel_birim": None,
                       "gerekce": gerekce or _m("Birim/kalibrasyon çelişkisi")},
            ))
            continue
        if kb.kisa_kenar <= 0:
            continue
        if kb.kose_sayisi == 4 and kb.tur != "CIRCLE" and esik_altinda(kb.kisa_kenar, ayar.kolon_min_dikdortgen):
            bulgular.append(
                Bulgu(
                    "KOLON_MIN_KESIT",
                    "UYARI",
                    (
                        _mf("Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.", physical(kb.kisa_kenar), ayar.birim, physical(ayar.kolon_min_dikdortgen), ayar.birim)
                        if profil is TBDY_2018 else
                        _mf("Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.", physical(kb.kisa_kenar), ayar.birim, physical(ayar.kolon_min_dikdortgen), ayar.birim)
                    ),
                    konum=(float(kb.merkez[0]), float(kb.merkez[1])),
                    handle=kb.handle,
                    detay={"kontrol_turu": "ON_TARAMA", "yonetmelik_referansi": profil.kolon_referansi,
                           "geometrik_temsil": kb.tur, "fiziksel_eleman_sinifi": "DEGERLENDIRILMEDI",
                           "suneklilik_duzeyi": "BILINMIYOR",
                           "uygulanabilirlik": "DEGERLENDIRILMEDI", "uygunluk_sonucu": "DEGERLENDIRILMEDI"},
                )
            )
        elif kb.tur == "CIRCLE" and esik_altinda(kb.kisa_kenar, ayar.kolon_min_dairesel):
            bulgular.append(
                Bulgu(
                    "KOLON_MIN_KESIT",
                    "UYARI",
                    (
                        _mf("Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.", physical(kb.kisa_kenar), ayar.birim, physical(ayar.kolon_min_dairesel), ayar.birim)
                        if profil is TBDY_2018 else
                        _mf("Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.", physical(kb.kisa_kenar), ayar.birim, physical(ayar.kolon_min_dairesel), ayar.birim)
                    ),
                    konum=(float(kb.merkez[0]), float(kb.merkez[1])),
                    handle=kb.handle,
                    detay={"kontrol_turu": "ON_TARAMA", "yonetmelik_referansi": profil.kolon_referansi,
                           "geometrik_temsil": kb.tur, "fiziksel_eleman_sinifi": "DEGERLENDIRILMEDI",
                           "suneklilik_duzeyi": "BILINMIYOR",
                           "uygulanabilirlik": "DEGERLENDIRILMEDI", "uygunluk_sonucu": "DEGERLENDIRILMEDI"},
                )
            )

    return bulgular


def hatalari_ciz(doc, msp, bulgular: list[Bulgu], ayar) -> int:
    uretilenleri_temizle(msp, etiket=ISARET_HATA)
    appid_tanimla(doc)

    hedefler = [
        b for b in bulgular
        if b.siddet in ("HATA", "UYARI") and b.konum is not None
    ]
    if not hedefler:
        return 0

    if HATA_KATMAN not in doc.layers:
        doc.layers.add(HATA_KATMAN, color=1)

    olcek = getattr(ayar, "olcek_modeli", None)
    c = olcek.ham_birim_per_cm if olcek is not None else CARPAN[ayar.birim]
    yaricap = 25.0 * c
    yazi_h = 10.0 * c
    gorulen = set()
    cizilen = 0

    for b in hedefler:
        x, y = float(b.konum[0]), float(b.konum[1])
        # One mark per finding and 0.01 cm cell; raw rounding merged marks
        # up to 50 cm apart on paper-metre sheets.
        anahtar = (b.kod, round(x / (c * 0.01)), round(y / (c * 0.01)))
        if anahtar in gorulen:
            continue
        gorulen.add(anahtar)

        renk = 1 if b.siddet == "HATA" else 2
        daire = msp.add_circle((x, y), yaricap, dxfattribs={"layer": HATA_KATMAN, "color": renk})
        etiket = msp.add_text(b.kod, height=yazi_h, dxfattribs={"layer": HATA_KATMAN, "color": renk})
        etiket.set_placement((x, y + yaricap * 1.2), align=TextEntityAlignment.BOTTOM_CENTER)

        isaretle(daire, ISARET_HATA)
        isaretle(etiket, ISARET_HATA)
        cizilen += 1

    return cizilen
