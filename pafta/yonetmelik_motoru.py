"""Design-code check engine: country profiles, cited clauses, required inputs, five outcomes.

SCA is a drawing review tool. This module never decides code compliance: a
check here compares a plan-section dimension that SCA measured with a
threshold that a cited clause states, under conditions the drawing cannot
show (ductility class, primary/secondary seismic role, whether the clause
applies in the country at all). Every result carries its clause, the
edition, the national annex, the evidence level of the source and the
inputs that were missing.

Outcomes (``DURUMLAR``):

  UYGUN           the measured value meets the cited geometric threshold, and
                  every required input was given (still a pre-screen)
  UYGUN_DEGIL     the measured value does not meet the threshold, every
                  required input was given (still a pre-screen, never a
                  verdict on the structure)
  YETERSIZ_VERI   a required input is missing (the user did not state the
                  ductility class; the physical size is not verified because
                  the unit or the analysis scope is not verified)
  UYGULANAMAZ     the clause does not apply (the element is not of the kind
                  the clause covers, or the profile states that the standard
                  is not applied in that country)
  DESTEKLENMIYOR  the clause exists but this build cannot evaluate it: its
                  source was not verified from a primary text, or it needs
                  data a plan drawing does not hold (storey height, loads,
                  materials, reinforcement)

A check is evaluated only when its source evidence is ``BIRINCIL`` (the clause
and the number were read from the published standard or the official legal
text). Anything else is reported as DESTEKLENMIYOR with the reason: a
number is never invented and an unverified clause is never active.

This module is additive: it reads a report dictionary (``KatPaftasi`` /
``rapor.to_dict()``) and does not change the analysis or the report. The
existing classification thresholds stay in ``pafta/yonetmelik.py``.
"""
from __future__ import annotations

import math

from dataclasses import dataclass, field

from pafta.dil import _m, _mf

UYGUN = "UYGUN"
UYGUN_DEGIL = "UYGUN_DEGIL"
YETERSIZ_VERI = "YETERSIZ_VERI"
UYGULANAMAZ = "UYGULANAMAZ"
DESTEKLENMIYOR = "DESTEKLENMIYOR"
DURUMLAR = (UYGUN, UYGUN_DEGIL, YETERSIZ_VERI, UYGULANAMAZ, DESTEKLENMIYOR)

# Evidence level of a clause and its number.
BIRINCIL = "BIRINCIL"            # read from the published standard / official legal text
IKINCIL = "IKINCIL"              # from a secondary source (guide, commentary, summary)
DOGRULANMADI = "DOGRULANMADI"    # not verified: never evaluated
KANIT_DUZEYLERI = (BIRINCIL, IKINCIL, DOGRULANMADI)

# Inputs a plan drawing does not hold; the user states them, or the check cannot be evaluated.
GIRDI_SUNEKLIK_SINIFI = "suneklik_sinifi"            # e.g. DCH / DCM (EN 1998-1), yüksek/sınırlı (TBDY)
GIRDI_BIRINCIL_DEPREM_ELEMANI = "birincil_deprem_elemani"   # primary seismic member (EN 1998-1 4.2.2)
GIRDI_DEPREM_HUKMU = "deprem_hukmu_uygulanir"         # seismic design applies to this building
GIRDI_NET_KAT_YUKSEKLIGI = "net_kat_yuksekligi_mm"   # clear storey height h_s, mm
BILINEN_GIRDILER = (GIRDI_SUNEKLIK_SINIFI, GIRDI_BIRINCIL_DEPREM_ELEMANI, GIRDI_DEPREM_HUKMU,
                    GIRDI_NET_KAT_YUKSEKLIGI)

_MM = {"mm": 1.0, "cm": 10.0, "m": 1000.0}


@dataclass(frozen=True)
class Kaynak:
    """Where a clause comes from. ``kanit`` says how it was verified."""
    standart: str                 # "EN 1998-1", "TBDY"
    surum: str                    # "2004", "2018"
    madde: str                    # "5.5.1.2.2(1)P"
    kanit: str = DOGRULANMADI
    ulusal_ek: str | None = None  # national annex or national rule that sets / changes the value
    belge: str = ""               # published text it was read from (no copyrighted text copied)

    def atif(self) -> str:
        metin = f"{self.standart}:{self.surum} {self.madde}"
        return metin + (f" + {self.ulusal_ek}" if self.ulusal_ek else "")

    def __post_init__(self):
        if self.kanit not in KANIT_DUZEYLERI:
            raise ValueError(f"unknown evidence level: {self.kanit!r}")


@dataclass(frozen=True)
class Kontrol:
    """One geometric pre-screen tied to one clause.

    ``eleman_siniflari``: SCA classes the clause can cover (``KOLON``,
    ``PERDE_ADAYI``); other classes are UYGULANAMAZ. ``olcu``: which measured
    plan dimension is compared (``kisa_kenar`` = rectangle short side or
    circle diameter, ``oran`` = long side / short side). ``esik`` in mm for
    lengths, plain number for ratios; ``esik_dahil``: the threshold itself
    passes. ``gerekli_girdiler``: inputs the drawing cannot show; each must be
    given, and ``girdi_kosullari`` says which value makes the clause apply
    (any other value: UYGULANAMAZ).
    """
    kod: str
    eleman_siniflari: tuple[str, ...]
    olcu: str
    esik: float
    esik_dahil: bool
    kaynak: Kaynak
    gerekli_girdiler: tuple[str, ...] = ()
    girdi_kosullari: tuple[tuple[str, tuple], ...] = ()
    geometri_turleri: tuple[str, ...] = ()   # restrict to geometry types, e.g. ("CIRCLE",); empty = any
    disla_geometri_turleri: tuple[str, ...] = ()
    geometrik_sekiller: tuple[str, ...] = ()  # restrict to plan shapes, e.g. ("DIKDORTGEN",); empty = any
    # Threshold that grows with an input: max(esik, girdi / bolen), e.g. b_wo >= max(150 mm, h_s/20).
    # Without the input only the fixed part is known: below it the check fails (a necessary
    # condition), at or above it the result is YETERSIZ_VERI, never UYGUN.
    girdiye_bagli_esik: tuple[str, float] | None = None

    @property
    def etkin(self) -> bool:
        return self.kaynak.kanit == BIRINCIL


@dataclass(frozen=True)
class DesteklenmeyenKonu:
    """A requirement the profile knows of but does not evaluate, with the reason."""
    konu: str
    kaynak: Kaynak | None
    neden: str


@dataclass(frozen=True)
class UlkeProfili:
    kod: str                      # "TR-TBDY2018", "EU-EN1998-1-2004", "SE-EKS"
    ad: str
    ulke: str                     # ISO 3166 alpha-2, or "EU" for the generic Eurocode profile
    kontroller: tuple[Kontrol, ...]
    desteklenmeyen: tuple[DesteklenmeyenKonu, ...] = ()
    # False: the profile states that seismic design rules are not applied in the country;
    # every seismic check is then UYGULANAMAZ. None: depends on the project (an input).
    deprem_hukumleri_uygulanir: bool | None = None
    notlar: tuple[str, ...] = ()
    deneysel: bool = True


@dataclass
class KontrolSonucu:
    kontrol: str
    handle: str
    durum: str
    atif: str
    kanit: str
    olculen: float | None = None
    esik: float | None = None
    eksik_girdiler: list[str] = field(default_factory=list)
    gerekce: str = ""

    def to_dict(self) -> dict:
        return {"kontrol": self.kontrol, "handle": self.handle, "durum": self.durum, "atif": self.atif,
                "kanit": self.kanit, "olculen": self.olculen, "esik": self.esik,
                "eksik_girdiler": list(self.eksik_girdiler), "gerekce": self.gerekce,
                "uygunluk_karari_degildir": True}


def _olcu_mm(eleman: dict, olcu: str) -> float | None:
    """The measured plan dimension in mm (or the ratio), or None when SCA did not verify it."""
    fiz = eleman.get("fiziksel_olculer")
    if not isinstance(fiz, dict):
        return None
    try:
        kisa, uzun = float(fiz["kisa_kenar"]), float(fiz["uzun_kenar"])
        carpan = _MM[str(fiz.get("birim"))]
    except (KeyError, TypeError, ValueError, OverflowError):
        return None
    # A dimension that is not a finite positive number, or a short side longer than the long side
    # (beyond rounding), is not a measurement: no check may pass on it (Astra B08).
    if not (math.isfinite(kisa) and math.isfinite(uzun) and kisa > 0 and uzun > 0):
        return None
    if kisa > uzun and not math.isclose(kisa, uzun, rel_tol=1e-9):
        return None
    kisa = min(kisa, uzun)
    if olcu == "kisa_kenar":
        deger = kisa * carpan
    elif olcu == "oran":
        deger = uzun / kisa
    else:
        raise ValueError(f"unknown measured dimension: {olcu!r}")
    return deger if math.isfinite(deger) else None


def _sonlu_pozitif(deger) -> float | None:
    """``deger`` as a finite positive float, or None (a missing or unusable input)."""
    if deger is None or isinstance(deger, bool):
        return None
    try:
        sayi = float(deger)
    except (TypeError, ValueError, OverflowError):
        return None
    return sayi if math.isfinite(sayi) and sayi > 0 else None


def _gecer(olculen: float, esik: float, dahil: bool) -> bool:
    return olculen >= esik if dahil else olculen > esik


def kontrol_et(kontrol: Kontrol, eleman: dict, girdiler: dict, profil: UlkeProfili) -> KontrolSonucu:
    """Evaluate one check on one vertical element of a report (``dikey_elemanlar`` item)."""
    handle = str(eleman.get("kaynak_handle") or eleman.get("handle") or "")
    sonuc = KontrolSonucu(kontrol.kod, handle, DESTEKLENMIYOR, kontrol.kaynak.atif(), kontrol.kaynak.kanit,
                          esik=kontrol.esik)
    if not kontrol.etkin:
        sonuc.gerekce = _m("Hükmün kaynağı ve sayısı birincil metinden doğrulanmadı; kontrol etkin değil.")
        return sonuc
    sismik = GIRDI_SUNEKLIK_SINIFI in kontrol.gerekli_girdiler or GIRDI_DEPREM_HUKMU in kontrol.gerekli_girdiler
    if sismik and profil.deprem_hukumleri_uygulanir is False:
        sonuc.durum = UYGULANAMAZ
        sonuc.gerekce = _m("Profil, deprem tasarım hükümlerinin bu ülkede uygulanmadığını belirtiyor.")
        return sonuc
    if eleman.get("sinif") not in kontrol.eleman_siniflari:
        sonuc.durum = UYGULANAMAZ
        sonuc.gerekce = _mf("Hüküm {0} için; eleman sınıfı {1}.", "/".join(kontrol.eleman_siniflari),
                            eleman.get("sinif"))
        return sonuc
    tur = str(eleman.get("geometri_turu") or "")
    sekil = str(eleman.get("geometrik_sekil") or "")
    if (kontrol.geometri_turleri and tur not in kontrol.geometri_turleri) or tur in kontrol.disla_geometri_turleri:
        sonuc.durum = UYGULANAMAZ
        sonuc.gerekce = _mf("Hüküm bu geometri türü için değil ({0}).", tur)
        return sonuc
    if kontrol.geometrik_sekiller and sekil not in kontrol.geometrik_sekiller:
        sonuc.durum = UYGULANAMAZ
        sonuc.gerekce = _mf("Hüküm bu geometri türü için değil ({0}).", sekil or "-")
        return sonuc
    eksik = [g for g in kontrol.gerekli_girdiler if girdiler.get(g) is None]
    for ad, uygun_degerler in kontrol.girdi_kosullari:
        deger = girdiler.get(ad)
        if deger is not None and deger not in uygun_degerler:
            sonuc.durum = UYGULANAMAZ
            sonuc.gerekce = _mf("Hüküm {0} = {1} için; verilen değer {2}.", ad, "/".join(map(str, uygun_degerler)),
                                deger)
            return sonuc
    olculen = _olcu_mm(eleman, kontrol.olcu)
    sonuc.olculen = olculen
    if olculen is None:
        eksik.append("dogrulanmis_fiziksel_olcu")
    esik = kontrol.esik
    if kontrol.girdiye_bagli_esik is not None:
        ad, bolen = kontrol.girdiye_bagli_esik
        deger = _sonlu_pozitif(girdiler.get(ad))
        if deger is None:
            if olculen is not None and not _gecer(olculen, esik, kontrol.esik_dahil):
                eksik = [g for g in eksik if g != ad]
            else:
                eksik.append(ad)
        else:
            esik = max(esik, deger / bolen)
    sonuc.esik = esik
    if eksik:
        sonuc.durum = YETERSIZ_VERI
        sonuc.eksik_girdiler = eksik
        sonuc.gerekce = _mf("Eksik girdi: {0}.", ", ".join(eksik))
        return sonuc
    gecer = _gecer(olculen, esik, kontrol.esik_dahil)
    sonuc.durum = UYGUN if gecer else UYGUN_DEGIL
    sonuc.gerekce = _m("Plan kesitindeki ölçünün eşikle karşılaştırılmasıdır; yönetmelik uygunluk kararı değildir.")
    return sonuc


def degerlendir(profil: UlkeProfili, rapor: dict, girdiler: dict | None = None) -> dict:
    """Every check of ``profil`` on every vertical element of ``rapor``; plus the unsupported topics.

    ``girdiler``: user-stated project inputs (``BILINEN_GIRDILER``); unknown keys are refused so
    that a misspelt input never silently leaves a check at YETERSIZ_VERI.
    """
    girdiler = dict(girdiler or {})
    bilinmeyen = sorted(set(girdiler) - set(BILINEN_GIRDILER))
    if bilinmeyen:
        raise ValueError(f"unknown inputs: {', '.join(bilinmeyen)} (known: {', '.join(BILINEN_GIRDILER)})")
    if profil.deprem_hukumleri_uygulanir is not None and GIRDI_DEPREM_HUKMU not in girdiler:
        girdiler[GIRDI_DEPREM_HUKMU] = profil.deprem_hukumleri_uygulanir
    sonuclar = [kontrol_et(k, e, girdiler, profil).to_dict()
                for e in rapor.get("dikey_elemanlar") or [] for k in profil.kontroller]
    ozet = {d: sum(1 for s in sonuclar if s["durum"] == d) for d in DURUMLAR}
    return {"profil": profil.kod, "profil_adi": profil.ad, "deneysel": profil.deneysel,
            "girdiler": girdiler, "ozet": ozet, "sonuclar": sonuclar,
            "desteklenmeyen": [{"konu": d.konu, "atif": d.kaynak.atif() if d.kaynak else None,
                                "kanit": d.kaynak.kanit if d.kaynak else None, "neden": d.neden}
                               for d in profil.desteklenmeyen],
            "notlar": list(profil.notlar),
            "aciklama": _m("Geometrik ön taramadır: SCA yönetmelik uygunluk kararı vermez, statik hesap yapmaz.")}
