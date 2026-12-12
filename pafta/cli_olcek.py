"""Command-line acceptance of the scale a drawing states in its own labels.

Many sheets are drawn at paper scale (a 1/50 plan in paper metres with an
inch header); the analysis then stops with ``BirimBelirsizHatasi`` and offers
a label-derived scale suggestion. The desktop interface asks the user; on the
command line the user accepts it explicitly with ``--etiket-olcegi``. The
accepted scale is an ordinary user calibration: nothing is physically
verified and every downstream warning about unverified calibration remains.
"""
from __future__ import annotations

import sys

from pafta.birim import BirimBelirsizHatasi
from pafta.etiket_olcek import kalibrasyon_referanslari
from pafta.kalibrasyon import kalibrasyon_hesapla
from pafta.kat import KatPaftasi

ETIKET_OLCEGI_YARDIM = (
    "Birim belirsizse paftanın kolon kesit yazılarından okunan ölçek önerisini kabul et "
    "(ör. kağıt metresinde 1/50). Kullanıcı kalibrasyonu sayılır; fiziksel doğrulama değildir."
)


def hata_metni(exc: BaseException) -> str:
    """Plain Turkish text for the file errors a user meets first; others as raised."""
    import ezdxf
    ad = getattr(exc, "filename", None)
    if isinstance(exc, FileNotFoundError):
        return f"Dosya bulunamadı: {ad}"
    if isinstance(exc, IsADirectoryError):
        return f"Bu bir klasör, çizim dosyası değil: {ad}"
    if isinstance(exc, PermissionError):
        return f"Dosyaya erişim izni yok: {ad}"
    if isinstance(exc, ezdxf.DXFError) or (isinstance(exc, OSError) and "not a DXF file" in str(exc)):
        return (f"Dosya bozuk ya da bir DXF çizimi değil ({exc}). CAD programında AUDIT/RECOVER ile "
                f"onarıp yeniden kaydedin.")
    return str(exc)


def oneri_ipucu(exc: BaseException) -> str:
    """One line telling the user how to accept a suggestion, if there is one."""
    oneri = getattr(exc, "etiket_olcek_onerisi", None)
    if oneri is None or getattr(oneri, "durum", None) != "ONERI":
        kumeler = getattr(exc, "kume_olcek_onerileri", None) or []
        if not kumeler:
            return ""
        satirlar = [
            f"\n  --bolge {k['bolge'][0]:.6g} {k['bolge'][1]:.6g} {k['bolge'][2]:.6g} {k['bolge'][3]:.6g}"
            f"  ölçek {k['olcek']}, kolon katmanı {k['kolon_katmani']}, {k['eslesme_adedi']} eşleşme"
            for k in sorted(kumeler, key=lambda k: -k["eslesme_adedi"])[:5]]
        return ("\nPaftanın tamamı için ölçek önerilemedi; şu çizim bölgelerinde kolon yazıları bir ölçek gösteriyor. "
                "Bir bölgeyi seçip --etiket-olcegi ile yeniden çalıştırın (öneri yalnız o bölge içindir):"
                + "".join(satirlar)
                + (f"\n  (+{len(kumeler) - 5} bölge daha)" if len(kumeler) > 5 else ""))
    return (f"\nÖneri: kolon yazılarına göre ölçek {oneri.olcek_metni}, kolon katmanı "
            f"{oneri.kolon_katmani} ({oneri.eslesme_adedi} eşleşme). Kabul etmek için "
            f"komutu --etiket-olcegi ile yeniden çalıştırın.")


def pafta_ile(islem, giris, *, etiket_olcegi=False, secimler=None, **kwargs):
    """Run ``islem(pafta)``; on a unit stop, optionally accept the label scale."""
    try:
        return islem(KatPaftasi(giris, secimler=secimler, **kwargs))
    except BirimBelirsizHatasi as exc:
        kiris_hata = exc
        oneri = getattr(exc, "etiket_olcek_onerisi", None)
        if not etiket_olcegi or oneri is None or oneri.durum != "ONERI":
            raise
    kalibrasyon = kalibrasyon_hesapla(kalibrasyon_referanslari(oneri), "cm")
    secimler = dict(secimler or {})
    secimler.setdefault("KOLON", [oneri.kolon_katmani])
    # Pen-layer sheets: the beam labels name the beam layer at this scale
    # (docs §37). Only offered when no beam layer was chosen or named.
    kiris = getattr(kiris_hata, "kiris_katmani_onerisi", None)
    if kiris is not None and kiris.durum == "ONERI" and "KIRIS" not in secimler:
        secimler["KIRIS"] = [kiris.katman]
        print(f"kiriş katmanı kiriş etiketlerinden: {kiris.katman} ({kiris.oy}/{kiris.etiket_adedi} etiket)",
              file=sys.stderr)
    print(f"etiket ölçeği kabul edildi: {oneri.olcek_metni}, kolon katmanı {oneri.kolon_katmani}, "
          f"{oneri.eslesme_adedi} eşleşme; kalibrasyon {kalibrasyon.durum} "
          f"(kullanıcı kabulü, fiziksel doğrulama değil)", file=sys.stderr)
    kwargs.pop("birim_zorla", None)
    return islem(KatPaftasi(giris, secimler=secimler, kalibrasyon_sonucu=kalibrasyon, **kwargs))
