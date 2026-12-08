import sys
import argparse
from collections import Counter

import ezdxf

from pafta.birim import BirimBelirsizHatasi
from pafta.dwg_okuyucu import DwgDonusumHatasi
from pafta.rapor import AnalizRaporu
from pafta.cli_olcek import ETIKET_OLCEGI_YARDIM, hata_metni, oneri_ipucu, pafta_ile


def aks_uret(
    giris: str = "temiz_kat.dxf",
    cikis: str = "aks_kat.dxf",
    json_cikti: bool = False,
    katman_secimleri: dict | None = None,
    birim: str | None = None,
    analiz_bolgesi=None,
    dwg_okuyucu: str | None = None,
    kapsam_onayli: bool = False,
    tahmini_aks_uret: bool = False,
    etiket_olcegi: bool = False,
    yonetmelik: str | None = None,
) -> AnalizRaporu:
    """
    DXF dosyasındaki kolon merkezlerinden düşey ve yatay aks çizgileri,
    balonları ve aks yazılarını türetir.
    """
    rapor = pafta_ile(lambda pafta: pafta.aks_uret(cikis, tahmini_aks_uret=tahmini_aks_uret), giris,
                      etiket_olcegi=etiket_olcegi, secimler=katman_secimleri, birim_zorla=birim,
                      analiz_bolgesi=analiz_bolgesi, dwg_okuyucu=dwg_okuyucu, kapsam_onayli=kapsam_onayli, yonetmelik=yonetmelik)

    if json_cikti:
        print(rapor.to_json())
    else:
        bos = rapor.bos_aks_kesisimi
        dx = rapor.dusey_aks_sayisi
        dy = rapor.yatay_aks_sayisi
        kaynak_akslar = (
            getattr(rapor, "kaynak_akslar", [])
            if getattr(rapor, "aks_kaynagi", "tahmin") == "kaynak"
            else []
        )

        if kaynak_akslar:
            def kaynak_aks_satiri(yon):
                eksenler = sorted(
                    (a for a in kaynak_akslar if a.get("yon") == yon),
                    key=lambda a: a.get("koordinat", 0.0),
                )
                return ", ".join(
                    f"{a.get('etiket') or 'BELIRSIZ'}@{a.get('koordinat', 0.0):.3f}"
                    for a in eksenler
                ) or "yok"

            print(f"aks      : {dx} düşey, {dy} yatay | kaynak geometri")
            print("kaynak düşey akslar:", kaynak_aks_satiri("D"))
            print("kaynak yatay akslar:", kaynak_aks_satiri("Y"))
            # Spans come from the report, in the analysis unit (raw
            # differences read 0.1 for every span on paper-metre sheets).
            print(f"kaynak açıklık X ({rapor.birim}):", rapor.aciklik_x)
            print(f"kaynak açıklık Y ({rapor.birim}):", rapor.aciklik_y)
        else:
            estimates = getattr(rapor, "tahmini_akslar", [])
            estimated_x = sum(axis.get("yon") == "D" for axis in estimates)
            estimated_y = sum(axis.get("yon") == "Y" for axis in estimates)
            print("aks düzeni: kaynak aks bulunamadı; doğrulanmış düzen ve açıklıklar belirlenemedi")
            print(f"kolon merkezi referansları: {estimated_x} düşey, {estimated_y} yatay | kaynak aks değildir")
            print(f"tahmini akslar DXF'ye yazıldı: {'evet (AKS_TAHMIN, kesikli)' if tahmini_aks_uret else 'hayır'}")
        print(f"boş kesişim: {bos}")
        print(f"çıkış    : {cikis}")
        if rapor.birim_secim_kaynagi:
            print(
                f"birim    : {rapor.birim} | başlık $INSUNITS={rapor.birim_insunits_kodu} "
                f"({rapor.birim_baslik or 'tanınmıyor'}) | kaynak: {rapor.birim_secim_kaynagi} "
                f"| durum: {rapor.birim_durumu}"
            )
            for bulgu in rapor.bulgular:
                if bulgu.kod.startswith("BIRIM_") and bulgu.siddet in ("UYARI", "HATA"):
                    print(f"{bulgu.siddet} {bulgu.kod}: {bulgu.mesaj}")
        if rapor.analiz_bolgesi is not None:
            print(f"analiz bölgesi: {rapor.analiz_bolgesi} | politika: {rapor.bolge_politikasi}")
            print(f"dışlanan nesneler: {rapor.bolge_nesneleri['dislanan_turler']} | nedenler: {rapor.bolge_nesneleri['dislanma_nedenleri']}")
        aks_bulgulari = [b for b in rapor.bulgular if b.kod.startswith("AKS_")]
        for kod, adet in sorted(Counter(b.kod for b in aks_bulgulari).items()):
            bulgu = next(b for b in aks_bulgulari if b.kod == kod)
            print(f"{bulgu.siddet} {kod} ({adet}): {bulgu.mesaj}")
        for bulgu in rapor.bulgular:
            if bulgu.kod.startswith("DWG_"):
                print(f"{bulgu.siddet} {bulgu.kod}: {bulgu.mesaj}")
        if rapor.kaynak_aks_adaylari:
            print(f"sınıflandırılmayan kaynak aks geometrisi: {len(rapor.kaynak_aks_adaylari)} | kaynak aks sayısına dahil değil")

    return rapor


def main():
    parser = argparse.ArgumentParser(description="Structural CAD Analyzer - DXF Aks Üretimi")
    parser.add_argument("giris", nargs="?", default="temiz_kat.dxf", help="Giriş DXF dosyası")
    parser.add_argument("cikis", nargs="?", default="aks_kat.dxf", help="Çıkış DXF dosyası")
    parser.add_argument("--json", action="store_true", help="Çıktıyı JSON formatında ver")
    parser.add_argument("--birim", choices=["mm", "cm", "m"], help="Çizim birimini zorla (mm, cm, m)")
    parser.add_argument("--dwg-okuyucu", choices=["acadsharp"], help="DWG için isteğe bağlı okuyucuyu açıkça seç")
    parser.add_argument("--tahmini-akslar", action="store_true",
                        help="Kolon merkezi referanslarını ayrı AKS_TAHMIN katmanına kesikli çizgilerle yazar")

    parser.add_argument("--tek-plan", action="store_true",
                        help="Dosyanın tek bir kat planı olduğunu beyan et; tüm çizim analiz bölgesi sayılır (fiziksel ön tarama ve kiriş etiketi eşleme açılır)")
    parser.add_argument("--etiket-olcegi", action="store_true", help=ETIKET_OLCEGI_YARDIM)
    parser.add_argument("--yonetmelik", choices=["TBDY2018", "EN1998-1"], default=None, help="Ön taramanın yönetmelik profili: TBDY2018 (varsayılan) ya da EN1998-1 (deneysel; perde tanımı uzun/kalınlık > 4, DCH kolon en az 250 mm)")
    parser.add_argument("--bolge", nargs=4, type=float, metavar=("XMIN", "YMIN", "XMAX", "YMAX"), help="Dünya koordinatlarında analiz bölgesi")
    args = parser.parse_args()
    try:
        rapor = aks_uret(args.giris, args.cikis, json_cikti=args.json, birim=args.birim,
                         analiz_bolgesi=args.bolge, dwg_okuyucu=args.dwg_okuyucu,
                         tahmini_aks_uret=args.tahmini_akslar, kapsam_onayli=args.tek_plan,
                         etiket_olcegi=args.etiket_olcegi, yonetmelik=args.yonetmelik)
    except (BirimBelirsizHatasi, DwgDonusumHatasi, ezdxf.DXFError, OSError, UnicodeError, ValueError) as e:
        sys.exit(f"HATA: {hata_metni(e)}{oneri_ipucu(e)}")
    if not (rapor.dusey_aks_sayisi or rapor.yatay_aks_sayisi or rapor.tahmini_akslar):
        sys.exit("kaynak aks düzeni belirlenemedi; kolon merkezi referansı da üretilemedi")


if __name__ == "__main__":
    main()
