"""Country profiles of the design-code check engine (``pafta/yonetmelik_motoru.py``).

Only clauses whose number and value were read from the published text are
active (evidence ``BIRINCIL``); the source of each is named. Nothing here was
taken from memory or a secondary summary without saying so. A requirement the
profile knows of but cannot evaluate from a plan drawing is listed under
``desteklenmeyen`` with the reason, so a reader sees what was NOT checked.

The thresholds of TR and EU are the ones SCA already uses for classification
and pre-screen findings (``pafta/yonetmelik.py``); a test keeps them equal.
"""
from __future__ import annotations

from pafta import yonetmelik as _y
from pafta.yonetmelik_motoru import (
    BIRINCIL, DOGRULANMADI, GIRDI_BIRINCIL_DEPREM_ELEMANI, GIRDI_DEPREM_HUKMU, GIRDI_KAT_YUKSEKLIGI,
    GIRDI_SUNEKLIK_SINIFI, DesteklenmeyenKonu, Kaynak, Kontrol, UlkeProfili)

# ------------------------------------------------------------------ Türkiye
_TBDY_BELGE = ("Türkiye Bina Deprem Yönetmeliği (TBDY 2018), resmî metin; madde ve değerler proje kaydında "
               "resmî metinden okunmuştur (docs/standart_kapsami.md)")
_TBDY_731 = Kaynak("TBDY", "2018", "7.3.1.1", kanit=BIRINCIL, belge=_TBDY_BELGE)

TR_TBDY2018 = UlkeProfili(
    kod="TR-TBDY2018",
    ad="Türkiye — TBDY 2018",
    ulke="TR",
    kontroller=(
        # 7.3 covers columns of high-ductility systems: the clause applies only when the user states it.
        Kontrol("TBDY_KOLON_MIN_DIKDORTGEN", ("KOLON",), "kisa_kenar", _y.TBDY_2018.kolon_min_dikdortgen_cm * 10,
                True, _TBDY_731, gerekli_girdiler=(GIRDI_SUNEKLIK_SINIFI,),
                girdi_kosullari=((GIRDI_SUNEKLIK_SINIFI, ("YUKSEK",)),), disla_geometri_turleri=("CIRCLE",)),
        Kontrol("TBDY_KOLON_MIN_DAIRESEL", ("KOLON",), "kisa_kenar", _y.TBDY_2018.kolon_min_dairesel_cm * 10,
                True, _TBDY_731, gerekli_girdiler=(GIRDI_SUNEKLIK_SINIFI,),
                girdi_kosullari=((GIRDI_SUNEKLIK_SINIFI, ("YUKSEK",)),), geometri_turleri=("CIRCLE",)),
    ),
    desteklenmeyen=(
        DesteklenmeyenKonu("Donatı, malzeme, eksenel yük, kesme, göreli kat ötelemesi, düzensizlikler", None,
                           "Yük ve analiz modeli gerektirir; plan geometrisinden çıkmaz."),
        DesteklenmeyenKonu("Kiriş kesit koşulları", None,
                           "Kiriş yüksekliği planda yalnız etiket olarak bulunur; doğrulanmaz."),
    ),
    deprem_hukumleri_uygulanir=True,
    notlar=("Perde tanımı (7.6.1.2, uzun kenar / kalınlık en az 6) sınıflandırmada kullanılır; bir uygunluk "
            "kontrolü değildir.",),
    deneysel=False,
)

# ------------------------------------------------------------------ generic Eurocode (EN 1998-1:2004)
_EN1998_BELGE = ("BS EN 1998-1:2004 yayımlanmış metni; madde ve değerler proje kaydında bu metinden okunmuştur "
                 "(pafta/yonetmelik.py, docs/standart_kapsami.md); kullanılan maddeler Ulusal olarak "
                 "belirlenen parametre değildir")

EU_EN1998_1_2004 = UlkeProfili(
    kod="EU-EN1998-1-2004",
    ad="Eurocode 8 — EN 1998-1:2004 (genel, Ulusal Ek yok)",
    ulke="EU",
    kontroller=(
        Kontrol("EN1998_DCH_KOLON_MIN_BOYUT", ("KOLON",), "kisa_kenar", _y.EN_1998_1.kolon_min_dikdortgen_cm * 10,
                True, Kaynak("EN 1998-1", "2004", "5.5.1.2.2(1)P", kanit=BIRINCIL, belge=_EN1998_BELGE),
                gerekli_girdiler=(GIRDI_DEPREM_HUKMU, GIRDI_SUNEKLIK_SINIFI, GIRDI_BIRINCIL_DEPREM_ELEMANI),
                girdi_kosullari=((GIRDI_DEPREM_HUKMU, (True,)), (GIRDI_SUNEKLIK_SINIFI, ("DCH",)),
                                 (GIRDI_BIRINCIL_DEPREM_ELEMANI, (True,)))),
    ),
    desteklenmeyen=(
        DesteklenmeyenKonu("DCM kolon boyutu ve perde gövde kalınlığı (b_wo ≥ h_s/20)",
                           Kaynak("EN 1998-1", "2004", "5.4.1.2.2 / 5.4.1.2.3", kanit=BIRINCIL, belge=_EN1998_BELGE),
                           "Kat yüksekliği ve tasarım iç kuvvetleri gerektirir; plan paftasında yok."),
        DesteklenmeyenKonu("EN 1992-1-1 geometrik tanımlar (kolon/perde)", None,
                           "Bu sürümde birincil metinden doğrulanmadı; kontrol olarak etkin değil."),
    ),
    deprem_hukumleri_uygulanir=None,      # depends on the project and the country: an input
    notlar=("Ulusal Ek seçilmedi. Ülkeye özel kullanım için ülke profilini seçin.",),
    deneysel=True,
)

PROFILLER = {p.kod: p for p in (TR_TBDY2018, EU_EN1998_1_2004)}


def profil_al(kod: str) -> UlkeProfili:
    for k, p in PROFILLER.items():
        if str(kod).strip().upper() == k.upper():
            return p
    raise ValueError(f"unknown country profile: {kod!r} (choose {', '.join(PROFILLER)})")


__all__ = ["PROFILLER", "profil_al", "TR_TBDY2018", "EU_EN1998_1_2004", "DOGRULANMADI", "GIRDI_KAT_YUKSEKLIGI"]
