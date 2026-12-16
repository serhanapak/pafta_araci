from collections import Counter
from collections.abc import Callable
import contextlib
import contextvars
import functools
from typing import Any, Concatenate, ParamSpec, TypeVar
from dataclasses import dataclass, field
from enum import Enum
import json
import math
from pafta.dil import _m, _mf


class Kategori(str, Enum):
    ISLEMSEL = "İŞLEMSEL"
    GEOMETRIK = "GEOMETRİK"
    YONETMELIK = "YÖNETMELİK"
    YAPILANDIRMA = "YAPILANDIRMA"
    BELIRSIZ = "BELİRSİZ"


SIDDET = ("BILGI", "UYARI", "HATA")
# Yeni isim, eski SIDDET sabitinin alias'ıdır.
SIDDETLER = SIDDET


class AnalizIptalEdildi(Exception):
    """Cooperative cancellation requested at a safe analysis-loop boundary."""


# Errors a broad ``except Exception`` must never swallow: a cancelled
# analysis must stop, and an out-of-memory step must not quietly yield a
# partial (and therefore possibly wrong) engineering result.
KRITIK_HATALAR = (AnalizIptalEdildi, MemoryError)

_YUTULAN_HATALAR: contextvars.ContextVar[list | None] = contextvars.ContextVar("sca_yutulan_hatalar", default=None)
_P = ParamSpec("_P")
_R = TypeVar("_R")


def yutulan_hata(adim: str, hata: BaseException) -> None:
    """Called from a broad handler of an optional analysis step.

    Re-raises cancellation and ``MemoryError``; otherwise records the step
    name and the exception TYPE (never its text: it may hold paths or project
    data) so the report can say that the step was skipped. Outside an
    analysis (no collector) the call only re-raises critical errors.
    """
    if isinstance(hata, KRITIK_HATALAR):
        raise hata
    liste = _YUTULAN_HATALAR.get()
    if liste is not None:
        kayit = (str(adim), type(hata).__name__)
        if kayit not in liste:
            liste.append(kayit)


@contextlib.contextmanager
def yutulan_hata_toplayici(liste: list):
    """Collect :func:`yutulan_hata` records of the enclosed work into ``liste``."""
    token = _YUTULAN_HATALAR.set(liste)
    try:
        yield liste
    finally:
        _YUTULAN_HATALAR.reset(token)


def yutulan_hatalari_toplayan(yontem: Callable[Concatenate[Any, _P], _R]) -> Callable[Concatenate[Any, _P], _R]:
    """Method decorator: the call runs inside a collector kept on the instance.

    The records gather in ``self._yutulan_hatalar`` across every decorated
    method of one object (construction, cleaning, axis pass). The wrapped
    signature is kept for callers, ``inspect`` and type checkers.
    """
    @functools.wraps(yontem)
    def sarici(self: Any, *args: _P.args, **kwargs: _P.kwargs) -> _R:
        liste = self.__dict__.setdefault("_yutulan_hatalar", [])
        with yutulan_hata_toplayici(liste):
            return yontem(self, *args, **kwargs)
    return sarici


def yutulan_hatalari_aktar(kayitlar) -> None:
    """Forward ``(step, type)`` records gathered by a nested collector to the active one."""
    liste = _YUTULAN_HATALAR.get()
    if liste is None:
        return
    for kayit in kayitlar:
        kayit = (str(kayit[0]), str(kayit[1]))
        if kayit not in liste:
            liste.append(kayit)


class _Kod:
    """(code, category, message): the message is translated when read.

    A module-level ``_m(...)`` would fix the language active at import; a
    later ``dil_ayarla`` or per-analysis language would not reach it.
    """

    def __init__(self, kod, kategori, metin):
        # ``metin`` is ``lambda: _m("...")``: the literal stays visible to the
        # catalogue check, the translation happens on each read.
        self._deger = (kod, kategori, metin)

    def __get__(self, nesne, sahip=None):
        kod, kategori, metin = self._deger
        return (kod, kategori, metin())


class HataKodu:
    DOSYA_OKUNDU = _Kod("DOSYA_OKUNDU", Kategori.ISLEMSEL, lambda: _m("Dosya başarıyla okundu ve ayrıştırıldı."))
    DWG_DONUSTURULDU = _Kod("DWG_DONUSTURULDU", Kategori.ISLEMSEL,
        lambda: _m("DWG dosyası seçili okuyucu ile geçici DXF formatına dönüştürüldü."),
    )
    DWG_OKUYUCU_UYARISI = _Kod("DWG_OKUYUCU_UYARISI", Kategori.ISLEMSEL,
        lambda: _m("DWG okuyucusu desteklenmeyen veya eksik CAD verisi bildirimi üretti; analiz sonucu bu sınırlamayla değerlendirilmelidir."),
    )
    DOSYA_BASARISIZ = _Kod("DOSYA_BASARISIZ", Kategori.ISLEMSEL, lambda: _m("Dosya işlenirken kritik hata oluştu."))
    ADIM_HATASI_ATLANDI = _Kod("ADIM_HATASI_ATLANDI", Kategori.ISLEMSEL,
        lambda: _m("Bir veya daha fazla analiz adımı beklenmeyen bir hata nedeniyle atlandı; bu adımlara bağlı uyarılar ve sınıflandırmalar eksik olabilir. Sonuçları elle doğrulayın."),
    )
    KIRIS_CAKISIK_SILINEN = _Kod("KIRIS_CAKISIK_SILINEN", Kategori.GEOMETRIK,
        lambda: _m("Mükerrer/silinen çizgi geometrik çakışması tespit edildi."),
    )
    KIRIS_CAKISIK_GERCEK = _Kod("KIRIS_CAKISIK_GERCEK", Kategori.GEOMETRIK,
        lambda: _m("Gerçek geometrik çakışma tespit edildi."),
    )
    MUKERRER_BULGU = _Kod("MUKERRER_BULGU", Kategori.GEOMETRIK,
        lambda: _m("Aynı konumda mükerrer bulgu raporlandı."),
    )
    # Deprecated, never emitted. TBDY 2018 contains no CAD layer rules, so the
    # old description invented a regulatory relation. The code is kept only
    # so that previously saved reports still deserialize.
    TBDY_UYUMSUZ_KATMAN = _Kod("TBDY_UYUMSUZ_KATMAN", Kategori.BELIRSIZ,
        lambda: _m("Kullanımdan kaldırıldı: katman adlandırması yönetmelik konusu değildir; "
        "eski raporların okunabilmesi için tutulur."),
    )
    KOLON_KESIT_OLCUSU_DOGRULANAMADI = _Kod("KOLON_KESIT_OLCUSU_DOGRULANAMADI", Kategori.BELIRSIZ,
        lambda: _m("Kolon ölçüsü güvenilir biçimde doğrulanamadı; minimum kesit kontrolü yapılamadı."),
    )


def _json_deger(deger, gorulen=None):
    """Rapor değerlerini JSON uyumlu yapar.

    Sonlu olmayan kayan nokta değerleri JSON standardında temsil edilemediği
    için ``None`` olur. Bu dönüşüm bilgi kaybıdır; sayısal değer 0'a çevrilmez.
    Döngüsel yapılar ve desteklenmeyen nesneler sessizce metne çevrilmez.
    """
    if isinstance(deger, Enum):
        return deger.value
    if deger is None or isinstance(deger, (str, int, bool)):
        return deger
    if isinstance(deger, float):
        return deger if math.isfinite(deger) else None
    if gorulen is None:
        gorulen = set()
    kimlik = id(deger)
    if kimlik in gorulen:
        raise ValueError(_m("JSON raporunda döngüsel veri yapısı desteklenmiyor"))

    # NumPy scalar/array ve rapor nesnelerini dönüştürürken de döngü denetle.
    for method_name in ("item", "tolist", "to_dict"):
        method = getattr(deger, method_name, None)
        if callable(method):
            gorulen.add(kimlik)
            try:
                converted = method()
            except (ValueError, TypeError):
                gorulen.remove(kimlik)
                continue
            try:
                return _json_deger(converted, gorulen)
            finally:
                gorulen.remove(kimlik)

    if isinstance(deger, dict):
        gorulen.add(kimlik)
        try:
            sonuc = {}
            for k, v in deger.items():
                anahtar = str(k)
                if anahtar in sonuc:
                    # 1 and "1" both become "1": keep both entries instead of
                    # silently overwriting the first one.
                    anahtar = f"{anahtar} ({type(k).__name__})"
                    while anahtar in sonuc:
                        anahtar += "'"
                sonuc[anahtar] = _json_deger(v, gorulen)
        finally:
            gorulen.remove(kimlik)
        return sonuc
    if isinstance(deger, (list, tuple, set, frozenset)):
        gorulen.add(kimlik)
        try:
            sonuc = [_json_deger(v, gorulen) for v in deger]
            if isinstance(deger, (set, frozenset)):
                # A set has no order of its own (string hashing changes per
                # run): sort the converted items so reports are reproducible.
                sonuc.sort(key=lambda item: json.dumps(item, sort_keys=True, ensure_ascii=False, default=str))
        finally:
            gorulen.remove(kimlik)
        return sonuc
    if hasattr(deger, "__dict__"):
        gorulen.add(kimlik)
        try:
            sonuc = {k: _json_deger(v, gorulen) for k, v in vars(deger).items()}
        finally:
            gorulen.remove(kimlik)
        return sonuc
    raise TypeError(_mf("JSON raporunda desteklenmeyen değer türü: {0}", type(deger).__name__))


_ISLEMSEL_KODLAR = {
    "BIRIM_AZ_VERI",
    "BIRIM_BELIRSIZ",
    "BIRIM_BASLIK_UYUSMUYOR",
    "BIRIM_BASLIK_DESTEKLENMIYOR",
    "BIRIM_SECIM_GEO_CELISKISI",
    "BIRIM_KANITI_YETERSIZ",
    "BIRIM_SECIM_GEO_KANITI_CELISKILI",
    "BIRIM_OLCEK_UYARISI",
    "KATMAN_BELIRSIZ",
    "KATMAN_TANIMSIZ",
    "KOLON_BULUNAMADI",
    "AKS_KOLON_YOK",
}

_YAPILANDIRMA_KODLAR = {
    # Katman tanıma gereksinimleri yapılandırmada eşleştirilmedi.
    *(f"{ad}_KATMANI_BULUNAMADI" for ad in ("KOLON", "KIRIS", "AKS", "PERDE")),
}

_GEOMETRIK_KODLAR = {
    "KOLON_GECERSIZ",
    "KOLON_ACIK_KAPATILDI",
    "KOLON_ACIK_KAPATILAMADI",
    "KOLON_CAKISIK",
    "DIKEY_KONTUR_TEKRARI",
    "DIKEY_KONTUR_ORTUSUYOR",
    "DIKEY_SAYIM_ARALIGI",
    "DIKEY_ORTUSME_OLCULEMEDI",
    "DIKEY_KUMELER_AYRIK",
    "DIKEY_KUME_OLCEKLI_KOPYA",
    "DIKEY_KUME_DUZEN_TEKRARI",
    "DIKEY_KUME_AYRIMI_BELIRSIZ",
    "KESIT_ETIKETI_UYUSMUYOR",
    "KESIT_ETIKETI_DOGRULANAMADI",
    "KESIT_ETIKETLERI_ORTAK_CARPAN",
    "BLOK_SIFIR_OLCEK",
    "BLOK_NEGATIF_OLCEK",
    "BLOK_DONUS_ACISI",
    "BLOK_CAKISIK",
    "KIRIS_UC_YAKALANDI",
    "KIRIS_SIFIR_BOY",
    "KIRIS_KISA_CIZGI_BELIRSIZ",
    "KIRIS_PLAN_PROJEKSIYONU_SIFIR",
    "KIRIS_UC_YAKALAMA_GEOMETRIYI_COKERTTI",
    "KIRIS_CAKISIK",
    "KIRIS_EGIK",
    "KIRIS_KOLON_DISI_UC",
    "AKS_BOS_KESISIM",
    "PERDE_KALINLIK_YETERSIZ",
    "PERDE_ORAN_YETERSIZ",
}


def _kod_kategorisi(kod):
    for ad in vars(HataKodu):
        deger = getattr(HataKodu, ad)
        if isinstance(deger, tuple) and len(deger) >= 2 and deger[0] == kod:
            return deger[1]
    if kod in _ISLEMSEL_KODLAR:
        return Kategori.ISLEMSEL
    if kod in _YAPILANDIRMA_KODLAR:
        return Kategori.YAPILANDIRMA
    if kod in _GEOMETRIK_KODLAR:
        return Kategori.GEOMETRIK
    # Eşik kontrolü mevcut; ancak model kolonların TBDY'deki süneklik
    # sınıfı ve bu kontrolün uygulanabilirliğini belirlemiyor.
    if kod == "KOLON_MIN_KESIT":
        return Kategori.BELIRSIZ
    return Kategori.BELIRSIZ


@dataclass
class Bulgu:
    # İlk altı alanın sırası eski positional API ile aynıdır.
    kod: str
    siddet: str = "UYARI"
    mesaj: str | None = None
    konum: tuple | None = None
    handle: str | None = None
    kat: str | None = None
    kategori: Kategori | str | None = None
    detay: dict = field(default_factory=dict)

    def __setattr__(self, ad, deger):
        if ad == "siddet" and deger not in SIDDET:
            raise ValueError(_mf("Geçersiz şiddet: {0}", deger))
        super().__setattr__(ad, deger)

    def __post_init__(self):
        kod_bilgisi = self.kod if isinstance(self.kod, tuple) else None
        self.kod = kod_bilgisi[0] if kod_bilgisi else str(self.kod)
        if self.mesaj is None:
            self.mesaj = kod_bilgisi[2] if kod_bilgisi and len(kod_bilgisi) > 2 else self.kod
        if self.kategori is None:
            self.kategori = kod_bilgisi[1] if kod_bilgisi and len(kod_bilgisi) > 1 else _kod_kategorisi(self.kod)
        if self.detay is None:
            self.detay = {}

    def to_dict(self):
        kategori = self.kategori.value if isinstance(self.kategori, Kategori) else self.kategori
        return {
            "kod": self.kod,
            "siddet": self.siddet,
            "mesaj": self.mesaj,
            "konum": _json_deger(self.konum),
            "handle": self.handle,
            "kat": self.kat,
            "kategori": kategori,
            "detay": _json_deger(self.detay),
        }


def ozet(bulgular):
    sayac = Counter(b.siddet for b in bulgular)
    return {s: sayac.get(s, 0) for s in SIDDET}


def kategori_ozeti(bulgular):
    sayac = Counter(
        b.kategori.value if isinstance(b.kategori, Kategori) else b.kategori
        for b in bulgular
    )
    sonuc = {kategori.value: sayac.pop(kategori.value, 0) for kategori in Kategori}
    sonuc.update(sayac)
    return sonuc
