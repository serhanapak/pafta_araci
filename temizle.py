import sys
import argparse

import ezdxf

from pafta.birim import BirimBelirsizHatasi
from pafta.dwg_okuyucu import DwgDonusumHatasi
from pafta.rapor import AnalizRaporu
from cli_olcek import ETIKET_OLCEGI_YARDIM, oneri_ipucu, pafta_ile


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
) -> AnalizRaporu:
    """
    DXF dosyasındaki kolon ve kiriş katmanlarını inceler, açık kolonları kapatır,
    çakışık elemanları birim duyarlı yöntemle ayıklar, kiriş eksenlerini türetir
    ve güvenli biçimde kaydeder.
    """
    rapor = pafta_ile(lambda pafta: pafta.temizle(cikis), giris, etiket_olcegi=etiket_olcegi,
                      secimler=katman_secimleri, birim_zorla=birim, analiz_bolgesi=analiz_bolgesi,
                      dwg_okuyucu=dwg_okuyucu, kapsam_onayli=kapsam_onayli)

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
    parser.add_argument("--bolge", nargs=4, type=float, metavar=("XMIN", "YMIN", "XMAX", "YMAX"), help="Dünya koordinatlarında analiz bölgesi")
    args = parser.parse_args()
    try:
        temizle(args.giris, args.cikis, json_cikti=args.json, birim=args.birim, analiz_bolgesi=args.bolge,
                dwg_okuyucu=args.dwg_okuyucu, kapsam_onayli=args.tek_plan, etiket_olcegi=args.etiket_olcegi)
    except (BirimBelirsizHatasi, DwgDonusumHatasi, ezdxf.DXFError, OSError, UnicodeError, ValueError) as e:
        sys.exit(f"HATA: {e}{oneri_ipucu(e)}")


if __name__ == "__main__":
    main()
