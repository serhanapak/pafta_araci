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
    BIRINCIL, DOGRULANMADI, IKINCIL, GIRDI_BIRINCIL_DEPREM_ELEMANI, GIRDI_DEPREM_HUKMU, GIRDI_NET_KAT_YUKSEKLIGI,
    GIRDI_SUNEKLIK_SINIFI, DesteklenmeyenKonu, Kaynak, Kontrol, UlkeProfili)

# ------------------------------------------------------------------ Türkiye
_TBDY_BELGE = ("Türkiye Bina Deprem Yönetmeliği (TBDY 2018), resmî metin; madde ve değerler proje kaydında "
               "resmî metinden okunmuştur (docs/standart_kapsami.md)")
# 7.3.1.1 sets the column dimensions in the high-ductility section; 7.7.1 (limited ductility, after
# Eq. 7.23) states that the 7.3.1.1 dimension conditions also hold for limited-ductility columns
# (Resmî Gazete 18.03.2018 ek, PDF p.135 and p.155, read 2026-12-14).
_TBDY_731 = Kaynak("TBDY", "2018", "7.3.1.1 (7.7.1)", kanit=BIRINCIL, belge=_TBDY_BELGE)
_TBDY_SUNEKLIK = ("YUKSEK", "SINIRLI")

TR_TBDY2018 = UlkeProfili(
    kod="TR-TBDY2018",
    ad="Türkiye — TBDY 2018",
    ulke="TR",
    kontroller=(
        # The ductility level is a design input the user states; both levels carry the 7.3.1.1 dimensions.
        Kontrol("TBDY_KOLON_MIN_DIKDORTGEN", ("KOLON",), "kisa_kenar", _y.TBDY_2018.kolon_min_dikdortgen_cm * 10,
                True, _TBDY_731, gerekli_girdiler=(GIRDI_SUNEKLIK_SINIFI,),
                girdi_kosullari=((GIRDI_SUNEKLIK_SINIFI, _TBDY_SUNEKLIK),), disla_geometri_turleri=("CIRCLE",),
                geometrik_sekiller=("DIKDORTGEN",)),
        Kontrol("TBDY_KOLON_MIN_DAIRESEL", ("KOLON",), "kisa_kenar", _y.TBDY_2018.kolon_min_dairesel_cm * 10,
                True, _TBDY_731, gerekli_girdiler=(GIRDI_SUNEKLIK_SINIFI,),
                girdi_kosullari=((GIRDI_SUNEKLIK_SINIFI, _TBDY_SUNEKLIK),), geometri_turleri=("CIRCLE",)),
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
        # Web thickness of a primary seismic ductile (or large lightly reinforced) wall in DCM/DCH:
        # b_wo >= max(0.15 m, h_s/20). The 0.15 m part needs no storey height, so a thinner web is
        # reported without it; a thicker one needs h_s. The text of this clause was read only from an
        # unofficial copy of the standard (not the purchased edition): evidence IKINCIL, so the check
        # stays DESTEKLENMIYOR until the clause is read in the licensed text.
        Kontrol("EN1998_SUNEK_PERDE_GOVDE_MIN", ("PERDE_ADAYI",), "kisa_kenar", 150.0, True,
                Kaynak("EN 1998-1", "2004", "5.4.1.2.3(1), 5.4.1.2.4(1), 5.5.1.2.3(2)", kanit=IKINCIL,
                       belge="yetkisiz kopyadan okundu; lisanslı metinle doğrulanmadı"),
                gerekli_girdiler=(GIRDI_DEPREM_HUKMU, GIRDI_SUNEKLIK_SINIFI, GIRDI_BIRINCIL_DEPREM_ELEMANI),
                girdi_kosullari=((GIRDI_DEPREM_HUKMU, (True,)), (GIRDI_SUNEKLIK_SINIFI, ("DCM", "DCH")),
                                 (GIRDI_BIRINCIL_DEPREM_ELEMANI, (True,))),
                geometrik_sekiller=("DIKDORTGEN",), girdiye_bagli_esik=(GIRDI_NET_KAT_YUKSEKLIGI, 20.0)),
    ),
    desteklenmeyen=(
        DesteklenmeyenKonu("DCM kolon boyutu (5.4.1.2.2)",
                           Kaynak("EN 1998-1", "2004", "5.4.1.2.2", kanit=BIRINCIL, belge=_EN1998_BELGE),
                           "Kat yüksekliği ve tasarım iç kuvvetleri gerektirir; plan paftasında yok."),
        DesteklenmeyenKonu("DCH birincil deprem kirişi genişliği ≥ 200 mm (5.5.1.2.1(1)P), kiriş–kolon eksen "
                           "kaçıklığı < b_c/4 (5.4.1.2.1(2))", None,
                           "Kiriş genişliği bu sürümde dikey eleman raporundan ayrı; madde lisanslı metinle doğrulanmadı."),
        DesteklenmeyenKonu("EN 1992-1-1 geometrik tanımlar (kolon/perde)", None,
                           "Bu sürümde birincil metinden doğrulanmadı; kontrol olarak etkin değil."),
    ),
    deprem_hukumleri_uygulanir=None,      # depends on the project and the country: an input
    notlar=("Ulusal Ek seçilmedi. Ülkeye özel kullanım için ülke profilini seçin.",),
    deneysel=True,
)

# ------------------------------------------------------------------ Sweden
# Sources (docs/yonetmelik_kaynaklari.md): the structural rule is BFS 2024:6 (Boverkets föreskrifter och
# allmänna råd om bärförmåga, stadga och beständighet i byggnader m.m.), which replaced EKS (BFS 2011:10);
# the Eurocodes with Swedish national annexes are an accepted way to comply; Boverket's comparison
# table names "SS-EN 1992-1999 serierna utom SS-EN 1998"; SIS and Boverket state that earthquake load is
# not considered relevant for Swedish conditions. Seismic clauses are therefore not applied.
_SE_EN1992 = Kaynak("SS-EN 1992-1-1", "2005 (+A1:2014)", "5.3.1(7), 9.5.1(1), 9.6.1(1), 12.9.1(1)",
                    kanit=IKINCIL, ulusal_ek="svensk nationell bilaga (SIS)",
                    belge="EN 1992-1-1:2004 maddeleri yalnız yetkisiz kopyadan okundu; Svensk nationell bilaga okunmadı")

SE_BFS2024_6 = UlkeProfili(
    kod="SE-BFS2024-6",
    ad="İsveç — BFS 2024:6 + SS-EN 1990–1999 (SS-EN 1998 hariç)",
    ulke="SE",
    kontroller=(),
    desteklenmeyen=(
        DesteklenmeyenKonu("Kolon/perde sınırı (h ≤ 4b; perde uzunluk/kalınlık ≥ 4)", _SE_EN1992,
                           "Sınıflandırmadır, kontrol değil; kolon tanımı serbest yüksekliği de ister. Oran tam 4 sınır "
                           "durumudur (EN 1992-1-1'de hem kolon hem perde)."),
        DesteklenmeyenKonu("Donatısız yerinde dökme perde ≥ 120 mm", _SE_EN1992,
                           "Donatısız beton bilgisi gerekir; madde lisanslı metinle doğrulanmadı."),
        DesteklenmeyenKonu("İkinci nesil SS-EN 1992-1-1:2023", None,
                           "Geçiş 2028-03-30'a kadar sürüyor; tanımlar doğrulanmadı."),
    ),
    deprem_hukumleri_uygulanir=False,
    notlar=("SS-EN 1998 İsveç'te uygulanmıyor (BFS 2024:6 karşılaştırma tablosu; SIS'in SS-EN 1998 soru-cevap "
            "sayfası). Boverket sayfaları yalnız arama alıntısından okundu: elle doğrulanmalı.",
            "Bu sürümde etkin kontrol yok: hiçbir geometrik kural lisanslı metinle doğrulanmadı.",),
    deneysel=True,
)

PROFILLER = {p.kod: p for p in (TR_TBDY2018, EU_EN1998_1_2004, SE_BFS2024_6)}


def profil_al(kod: str) -> UlkeProfili:
    for k, p in PROFILLER.items():
        if str(kod).strip().upper() == k.upper():
            return p
    raise ValueError(f"unknown country profile: {kod!r} (choose {', '.join(PROFILLER)})")


__all__ = ["PROFILLER", "profil_al", "TR_TBDY2018", "EU_EN1998_1_2004", "SE_BFS2024_6", "DOGRULANMADI"]
