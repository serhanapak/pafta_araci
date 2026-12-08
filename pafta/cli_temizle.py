import sys
import argparse

import ezdxf

from pafta.birim import BirimBelirsizHatasi
from pafta.dwg_okuyucu import DwgDonusumHatasi
from pafta.rapor import AnalizRaporu
from pafta.cli_olcek import ETIKET_OLCEGI_YARDIM, hata_metni, oneri_ipucu, pafta_ile


def temizle(
    giris: str = "bozuk_kat.dxf",
    cikis: str = "temiz_kat.dxf",
    json_cikti: bool = False,
    katman_secimleri: dict | None = None,
    birim: str | None = None,
    analiz_bolgesi=None,
    dwg_okuyucu: str | None = None,
    kapsam_onayli: bool = False,
    etiket_olcegi: bool = False,
    yonetmelik: str | None = None,
) -> AnalizRaporu:
    """
    DXF dosyasındaki kolon ve kiriş katmanlarını inceler, açık kolonları kapatır,
    çakışık elemanları birim duyarlı yöntemle ayıklar, kiriş eksenlerini türetir
    ve güvenli biçimde kaydeder.
    """
    rapor = pafta_ile(lambda pafta: pafta.temizle(cikis), giris, etiket_olcegi=etiket_olcegi,
                      secimler=katman_secimleri, birim_zorla=birim, analiz_bolgesi=analiz_bolgesi,
                      dwg_okuyucu=dwg_okuyucu, kapsam_onayli=kapsam_onayli, yonetmelik=yonetmelik)

    if json_cikti:
        print(rapor.to_json())
    else:
        print(rapor.konsol_raporu())

    return rapor


def main():
    parser = argparse.ArgumentParser(description="Structural CAD Analyzer - DXF Temizleme ve Eksen Çıkarma")
    parser.add_argument("giris", nargs="?", default="bozuk_kat.dxf", help="Giriş DXF dosyası")
    parser.add_argument("cikis", nargs="?", default="temiz_kat.dxf", help="Çıkış DXF dosyası")
    parser.add_argument("--json", action="store_true", help="Çıktıyı JSON formatında ver")
    parser.add_argument("--birim", choices=["mm", "cm", "m"], help="Çizim birimini zorla (mm, cm, m)")
    parser.add_argument("--dwg-okuyucu", choices=["acadsharp"], help="DWG için isteğe bağlı okuyucuyu açıkça seç")

    parser.add_argument("--tek-plan", action="store_true",
                        help="Dosyanın tek bir kat planı olduğunu beyan et; tüm çizim analiz bölgesi sayılır (fiziksel ön tarama ve kiriş etiketi eşleme açılır)")
    parser.add_argument("--etiket-olcegi", action="store_true", help=ETIKET_OLCEGI_YARDIM)
    parser.add_argument("--yonetmelik", choices=["TBDY2018", "EN1998-1"], default=None, help="Ön taramanın yönetmelik profili: TBDY2018 (varsayılan) ya da EN1998-1 (deneysel; perde tanımı uzun/kalınlık > 4, DCH kolon en az 250 mm)")
    parser.add_argument("--bolge", nargs=4, type=float, metavar=("XMIN", "YMIN", "XMAX", "YMAX"), help="Dünya koordinatlarında analiz bölgesi")
    args = parser.parse_args()
    try:
        temizle(args.giris, args.cikis, json_cikti=args.json, birim=args.birim, analiz_bolgesi=args.bolge,
                dwg_okuyucu=args.dwg_okuyucu, kapsam_onayli=args.tek_plan, etiket_olcegi=args.etiket_olcegi, yonetmelik=args.yonetmelik)
    except (BirimBelirsizHatasi, DwgDonusumHatasi, ezdxf.DXFError, OSError, UnicodeError, ValueError) as e:
        sys.exit(f"HATA: {hata_metni(e)}{oneri_ipucu(e)}")


if __name__ == "__main__":
    main()
