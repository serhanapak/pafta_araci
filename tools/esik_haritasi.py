"""Print the map of SCA's decision thresholds, read from the source itself.

Three kinds of entries:

1. ``Ayar`` fields: built with ``Ayar.olustur`` for mm, cm and m; the raw
   value per unit and the value in physical cm show whether it scales with
   the drawing unit.
2. Module constants: imported and read with ``getattr``; the line number is
   found in the module source.
3. Inline literals (no named constant): located by a source pattern; the
   printed text is the matching source line. A pattern that no longer
   matches is printed as ``NOT FOUND``: the map is out of date there.

For every entry the table gives: file:line, value, kind (``cm``: a
physical length mapped through the scale model, so it scales with the unit;
``ham``: raw drawing units, does NOT scale; ``oran``: unit-free ratio;
``derece``; ``ULP``: a float allowance tied to coordinate magnitude;
``adet``: a count) and the probe of ``tools.esik_kesfi`` that tests it, if
any.

Run: python -m tools.esik_haritasi [--markdown]
"""
from __future__ import annotations

import argparse
import importlib
import inspect
import re
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]

# (module, constant, kind, scales with unit, meaning, probe)
SABITLER = [
    ("pafta.geometri", "DIKDORTGEN_BAGIL_TOLERANSI", "oran", "hayir (eksen hizali kutuya bagli)",
     "dikdortgen dogrulama payi: eksen hizali kapsam x 2e-4", "dikdortgen_carpikligi"),
    ("pafta.geometri", "ESIK_BAGIL_TOLERANSI", "oran", "evet (esikle carpilir)",
     "on tarama esigi altinda sayilma payi (-%0,1)", "kolon_min_kesit"),
    ("pafta.perde", "PERDE_ORAN_BELIRSIZLIK_BANDI", "oran", "birimsiz",
     "perde orani 6,0 +-0,001 bandi (SAHIP KARARI BEKLENIYOR, dokunulmaz)", None),
    ("pafta.kat", "PERDE_ADAY_ORANI_MIN", "oran", "birimsiz", "eski sabit; karar yonetmelik.perde_orani ile", None),
    ("pafta.birim", "KISA_KENAR_CM", "cm", "evet (CM_KARSILIGI ile)",
     "birim penceresi: kisa kenar 15-120 cm, dahil, bant yok", "birim_kisa_kenar_alt/ust"),
    ("pafta.birim", "MIN_ORNEK", "adet", "-", "birim karari icin en az bagimsiz kaynak", None),
    ("pafta.donusum", "COZUNURLUK_BIT", "ULP", "hayir (konuma bagli, tasarim)",
     "blok donusumu: icerik 2^12 ULP'den kucukse kullanilmaz", "blok_cozunurluk"),
    ("pafta.etiket_olcek", "_ORAN_TOLERANSI", "oran", "birimsiz", "etiket/geometri olcek orani payi", None),
    ("pafta.etiket_olcek", "MIN_ESLESME", "adet", "-", "olcek onerisi icin en az farkli konum", None),
    ("pafta.etiket_olcek", "_ARAMA_KATSAYISI", "oran", "yazi yuksekligine bagli", "etiket arama yaricapi", None),
    ("pafta.etiket_olcek", "_EN_BOY_SINIRI", "oran", "birimsiz", "en/boy siniri (12:1)", None),
    ("pafta.kiris_etiket", "_ARALIK_TOLERANSI", "oran", "birimsiz", "etiket genisligi ile cizgi araligi payi", None),
    ("pafta.kiris_etiket", "_PARALEL_COS", "oran", "birimsiz", "paralellik |cos| (~2,56 derece)", None),
    ("pafta.kiris_etiket", "_GENISLIK_CM", "cm", "evet", "etiket genislik araligi", None),
    ("pafta.kiris_etiket", "MIN_OY", "adet", "-", "katman onerisi en az oy", None),
    ("pafta.kiris_etiket", "MIN_PAY", "oran", "-", "kazanan katman oy payi", None),
    ("pafta.perde_etiket", "_MIN_ORAN", "oran", "birimsiz", "perde etiketi uzun/kalinlik en az", None),
    ("pafta.perde_etiket", "_KALINLIK_CM", "cm", "evet", "perde etiketi kalinlik araligi", None),
    ("pafta.perde_etiket", "_TOLERANS", "oran", "birimsiz", "etiket/aralik payi", None),
    ("pafta.perde_etiket", "_PARALEL_COS", "oran", "birimsiz", "paralellik |cos|", None),
    ("pafta.perde_etiket", "MIN_ETIKET_PAYI", "oran", "-", "kazanan katmanin etiket payi", None),
    ("pafta.kolon", "_KUCUK_DAIRE_ORANI", "oran", "birimsiz", "medyanin 1/4'unden kucuk daire isaret sayilir", None),
    ("pafta.kolon", "_KUCUK_DAIRE_MIN_ORNEK", "adet", "-", "bu kurala gereken dikdortgen sayisi", None),
    ("pafta.cizim_kume", "HUCRE_YAZI_KATSAYISI", "oran", "yazi yuksekligine bagli", "kume hucresi = 6 x medyan yazi", None),
    ("pafta.cizim_kume", "UZUN_PARCA_HUCRE", "oran", "hucreye bagli", "cizimleri birlestirmeyen uzun parca (hucre)", None),
    ("pafta.cizim_kume", "_HALKA_PAYI", "oran", "-", "cerceve halkasi kenar payi", None),
    ("pafta.cizim_baglam", "KOT_EN_AZ_DEGER", "adet", "-", "kesit/cephe kot merdiveni en az farkli kot", None),
    ("pafta.cizim_baglam", "BASLIK_PLAN_YAKINLIK_HUCRE", "oran", "hucreye bagli", "baslik-plan yakinligi", None),
    ("pafta.plan_bolge", "_PAY", "oran", "boyuta bagli", "bolge genisletme payi (%12)", None),
    ("pafta.bolge", "AZAMI_INSERT_DERINLIGI", "adet", "-", "blok ic ice derinligi", None),
    ("pafta.kiris", "_DOKU_ZINCIR_ADIMI", "adet", "-",
     "SCA-004 zincir kurali: her yana eleman genisligi adimi (SAHIP/MUHENDIS GERI BILDIRIMI BEKLENIYOR)", None),
    ("pafta.perde", "_AYNI_GEOMETRI_ARAMA_PAYI", "oran", "boyuta bagli", "ayni perde geometrisi arama payi", None),
    ("pafta.dxf_onfiltre", "ASGARI_KAZANC_ORANI", "oran", "-", "on filtre kazanci (performans)", None),
    ("pafta.geometri", "KOL_SAPMA_PAYI", "oran", "birimsiz (konturun kalinlik olcegine gore)",
     "L/T/U kol okumasi: dik kabul edilen kose kaymasi (geometrik siniflama siniri, sahip onayli 2026-12-15)", None),
    ("pafta.perde", "KOLLU_PERDE_ALAN_PAYI", "oran", "birimsiz",
     "L/T/U: perde oranini kesin saglayan kollarin kesit alani payi > 0,5 ise perde adayi (sahip onayli 2026-12-15)", None),
    ("pafta.perde", "KOL_UZUN_ORANI", "oran", "birimsiz", "L/T/U: kolon icin kol/kontur uzun kesit orani < 3", None),
]

# (file, regex, kind, scales, meaning, probe) -- the value is the matching source line
SATIR_ICI = [
    ("pafta/birim.py", r"values = \(1\*c, 5\*c, 10\*c, 80\*c, 60\*c, 10\*c", "cm", "evet",
     "Ayar.olustur: tol_uc 1, tol_aks 5, kiris_en 10-80, yuz_max 60, tol_eksen 10 cm (ortak.py sabitleri kullanilmaz)",
     "kiris_en_min/max"),
    ("pafta/geometri.py", r"noise = 16\.0 \* math\.ulp", "ULP", "konuma bagli",
     "genislik_sinirlari: max(16 ULP, 1e-9 x sinir) payi", "kiris_en_min/max"),
    ("pafta/kiris_eslestirme.py", r"durum\.tol = max\(durum\.ayar\.tol_uc, 1e-9\)", "ham", "hayir (taban)",
     "eslestirme tol = tol_uc, ham 1e-9 taban", None),
    ("pafta/kiris_eslestirme.py", r"angular_sine = math\.sin\(math\.radians\(0\.25\)\)", "derece", "birimsiz",
     "kenar paralelligi 0,25 derece", "kiris_paralellik_kisa"),
    ("pafta/kiris_eslestirme.py", r"math\.sin\(math\.radians\(1\.0\)\),", "derece", "birimsiz",
     "parcali kenar dogrultu tavani 1 derece", None),
    ("pafta/kiris_eslestirme.py", r"if sine \* max\(la, lb\) > tol \+ noise:", "cm", "evet (tol)",
     "iki ucun yanal farki <= tol_uc", "kiris_paralellik_uzun"),
    ("pafta/kiris_eslestirme.py", r"offset_step = max\(ayar\.kiris_en_max \+ 2 \* tol", "cm", "evet",
     "ON ELEME: ortak kova normalinde ofset",
     "kiris_paralellik_uzun"),
    ("pafta/kiris_eslestirme.py", r"if ratio < \.8 and overlap < min\(la, lb\) - tol - noise", "oran", "birimsiz",
     "ortusme orani >= 0,8 (yerel ULP payi)", "kiris_ortusme_orani"),
    ("pafta/kiris_eslestirme.py", r"cap_limit \+= cap_limit \* 1e-4 \+ math\.ulp", "oran", "evet",
     "kap kaymasi <= genislik x (1+1e-4) + 64 ULP", "kiris_kap_kaymasi"),
    ("pafta/kiris_eslestirme.py", r"if abs\(d\) > tol \+ noise or gap > tol \+ noise:", "cm", "evet (tol)",
     "es dogrultulu parca boslugu <= tol_uc (yerel ULP payi)", "kiris_bosluk"),
    ("pafta/kiris_eslestirme.py", r"duplicate_tolerance = max\(tol \* 0\.1, 1e-12\)", "cm", "evet (tol)",
     "ortusen kopya kenar 0,1 tol_uc", None),
    ("pafta/kiris_eslestirme.py", r"and overlap <= ayar\.kiris_en_max \+ tol", "cm", "evet",
     "T birlesiminde ortusme <= kiris_en_max + tol", None),
    ("pafta/kiris_eslestirme.py", r"math\.dist\(joint, c\) <= ayar\.kiris_en_max / 2 \+ tol", "cm", "evet",
     "kolon merkezine kiris_en_max/2 + tol yakin eklem birlestirilmez", None),
    ("pafta/kiris.py", r"tol_cakisma = tol_uc \* 0\.1", "cm", "evet (tol)",
     "cakisik LINE: uc uzakliklari toplami <= 2 x 0,1 tol_uc (yerel ULP payi)", "kiris_cakisik"),
    ("pafta/kiris.py", r"if yatay_fark > 1\.0 and dusey_fark > 1\.0:", "derece", "birimsiz",
     "egik kiris bilgisi 1 derece (yalniz sayim)", None),
    ("pafta/kiris.py", r"if 0\.0 < raw_length <= tol_uc \+ _uzunluk_hatasi", "cm", "evet (tol)",
     "kisa cizgi uyarisi <= tol_uc (yerel ULP payi)", "kiris_kisa_cizgi"),
    ("pafta/kiris.py", r"merkez_boyut = max\(2 \* tol_uc, 1e-3\)", "ham", "taban hayir",
     "kolon yakalama izgarasi (yalniz hiz)", None),
    ("pafta/kiris.py", r"if d <= en_d or \(en_iyi is None and d <= max_mesafe \+ _uzunluk_hatasi", "cm", "evet (tol_uc)",
     "kolon merkezine uc yakalama <= tol_uc (yerel ULP payi)", "kiris_kolon_yakalama"),
    ("pafta/kiris.py", r"and axis_length > max\(numeric_floor, tol_uc \+ _uzunluk_hatasi", "cm", "evet",
     "eksen gecerli: uzunluk > tol_uc", None),
    ("pafta/ortak.py", r"slack = lambda limit: limit \* 1e-4 \+ math\.ulp", "oran", "evet",
     "eksen_uzat: tol_dik/yuz_max/tol_uc + 1e-4 + 64 ULP", "kiris_kolon_yanal/boyuna"),
    ("pafta/geometri.py", r"tolerance = max\(extent \* 1e-10, math\.ulp\(coordinate_scale\) \* 8\)", "ULP", "konuma bagli",
     "ortogonal poligon sayisal payi", None),
    ("pafta/geometri.py", r"if min\(abs\(dy\), abs\(dx\)\) > max\(tolerance, extent \* DIKDORTGEN_BAGIL_TOLERANSI\)",
     "oran", "donuse bagli", "kenar diklik payi eksen hizali kapsamla", "dikdortgen_carpikligi"),
    ("pafta/geometri.py", r"vector_tolerance = scale \* DIKDORTGEN_BAGIL_TOLERANSI", "oran", "donusten bagimsiz",
     "birim kaniti dikdortgeni: en uzun kenar x 2e-4", None),
    ("pafta/geometri.py", r"return deger < esik - max\(abs\(esik\) \* ESIK_BAGIL_TOLERANSI", "oran", "evet",
     "esik_altinda: deger < esik (1 - 1e-3)", "kolon_min_kesit"),
    ("pafta/kural.py", r"esik_altinda\(kb\.kisa_kenar, ayar\.kolon_min_dikdortgen\)", "cm", "evet",
     "kolon on taramasi 30 cm (TBDY) / 25 (EN)", "kolon_min_kesit"),
    ("pafta/perde.py", r"esik_altinda\(item\.kalinlik, ayar\.perde_min_kalinlik\)", "cm", "evet",
     "perde kalinlik on taramasi 25 cm", None),
    ("pafta/perde.py", r"aday = ratio >= profil\.perde_orani - PERDE_ORAN_BELIRSIZLIK_BANDI", "oran", "birimsiz",
     "perde adayi oran >= 5,999 (TBDY; bant SAHIP KARARINDA)", None),
    ("pafta/perde.py", r"return oran < profil\.perde_orani$", "oran", "birimsiz",
     "perde_orani_esik_altinda: oran < 6 (5,994-5,999 bandi buradan dogar; dokunulmaz)", None),
    ("pafta/perde.py", r"sin_lim = math\.sin\(math\.radians\(0\.25\)\)", "derece", "birimsiz",
     "acik perde yuzu paralelligi 0,25 derece", None),
    ("pafta/perde.py", r"if not \(length > hi_w\):", "cm", "evet",
     "acik perde yuzu kiris_en_max'tan (80 cm) kisaysa alinmaz; kalinlik 10-80 cm", None),
    ("pafta/kolon.py", r"tol_cakisma = tol_uc \* 0\.2", "cm", "evet", "kolon cakisma 0,2 tol_uc", None),
    ("pafta/birim.py", r"tol = max\(a\.olcu, b\.olcu\) \* 1e-8 \+ 1e-10", "oran", "ham taban",
     "ayni fiziksel geometri (birim kaniti tekillestirme)", None),
    ("pafta/birim.py", r"if kisa == 0 or d_uc > kisa \* 0\.2:", "oran", "birimsiz",
     "acik polyline kapanabilir sayilir: uc boslugu <= 0,2 kisa kenar", None),
    ("pafta/birim.py", r"if max\(alt - cm, cm - ust\) <= pay_cm:", "cm", "evet",
     "birim penceresi karsilastirmasi (dikdortgende sayisal ULP payi)", "birim_kisa_kenar_alt/ust"),
    ("pafta/geometri.py", r"return max\(math\.ulp\(max\(1\.0, olcek\)\) \* TEMAS_ULP_KATI, TEMAS_MUTLAK_TABAN\)", "ULP",
     "konuma bagli", "kiris ucu / kolon / perde kontur temasi, tek tanim: 32 ULP, en az 1e-12 (yalniz sayisal)", None),
    ("pafta/kiris_eslestirme.py", r"_ORTUSME_GORELI_PAY = 1e-12", "oran", "birimsiz",
     "kiris cifti 4/5 ortusme sinirinda goreli sayisal pay (esik 0,8 degismez)", None),
    ("pafta/kat.py", r"and oran is not None and 3\.0 <= oran", "oran", "birimsiz", "dikey siniflama 3 <= oran", None),
    ("pafta/donusum.py", r"<= math\.ldexp\(1\.0, bit - 52\)", "ULP", "birimsiz", "eksen goruntuleri paralel: TEKIL", None),
    ("pafta/aks.py", r"coor_tol = ayar\.tol_uc \* 5e-3", "cm", "evet", "aks koordinat esitligi 0,005 tol_uc", None),
    ("pafta/aks.py", r"transverse_tol = max\(first\[\"radius\"\], second\[\"radius\"\]\) \* 0\.35", "oran", "balona bagli",
     "aks balonu yanal payi", None),
    ("pafta/aks.py", r"> math\.radians\(3\) for known in directions", "derece", "birimsiz", "aks yon farki 3 derece", None),
]


def _satir_bul(yol, desen):
    rx = re.compile(desen)
    for no, satir in enumerate((KOK / yol).read_text(encoding="utf-8").splitlines(), 1):
        if rx.search(satir):
            return no, satir.strip()
    return None, None


def _sabit_satiri(modul, ad):
    try:
        satirlar, _ = inspect.getsourcelines(modul)
    except (OSError, TypeError):
        return None
    rx = re.compile(rf"^{re.escape(ad)}\s*(:[^=]*)?=")
    for no, satir in enumerate(satirlar, 1):
        if rx.match(satir):
            return no
    return None


def ayar_satirlari():
    from pafta.birim import Ayar
    alanlar = ("tol_uc", "tol_aks", "kiris_en_min", "kiris_en_max", "yuz_max", "tol_eksen",
               "kolon_min_dikdortgen", "kolon_min_dairesel", "perde_min_kalinlik", "perde_min_oran")
    ayarlar = {b: Ayar.olustur(b) for b in ("mm", "cm", "m")}
    no, _ = _satir_bul("pafta/birim.py", r"values = \(1\*c, 5\*c")
    out = []
    for alan in alanlar:
        degerler = {b: getattr(a, alan) for b, a in ayarlar.items()}
        olcekli = degerler["mm"] != degerler["cm"]
        cm = degerler["cm"]
        out.append({
            "yer": f"pafta/birim.py:{no}", "ad": f"Ayar.{alan}",
            "deger": f"mm={degerler['mm']:g} cm={degerler['cm']:g} m={degerler['m']:g}",
            "tur": "cm" if olcekli else "oran", "olceklenir": "evet" if olcekli else "birimsiz",
            "anlam": f"{cm:g} cm" if olcekli else f"{cm:g}", "yoklama": None,
        })
    return out


def sabit_satirlari():
    out = []
    for modul_ad, ad, tur, olcek, anlam, yoklama in SABITLER:
        modul = importlib.import_module(modul_ad)
        deger = getattr(modul, ad, "NOT FOUND")
        no = _sabit_satiri(modul, ad)
        out.append({"yer": f"{modul_ad.replace('.', '/')}.py:{no}", "ad": ad, "deger": repr(deger),
                    "tur": tur, "olceklenir": olcek, "anlam": anlam, "yoklama": yoklama})
    return out


def satir_ici_satirlari():
    out = []
    for yol, desen, tur, olcek, anlam, yoklama in SATIR_ICI:
        no, metin = _satir_bul(yol, desen)
        out.append({"yer": f"{yol}:{no}" if no else yol, "ad": "(satir ici)",
                    "deger": metin if metin is not None else "NOT FOUND",
                    "tur": tur, "olceklenir": olcek, "anlam": anlam, "yoklama": yoklama})
    return out


def harita():
    return ayar_satirlari() + sabit_satirlari() + satir_ici_satirlari()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--markdown", action="store_true", help="print a markdown table")
    args = ap.parse_args(argv)
    satirlar = harita()
    if args.markdown:
        print("| Yer | Ad | Deger | Tur | Birimle olceklenir | Anlam | Yoklama |")
        print("|---|---|---|---|---|---|---|")
        for s in satirlar:
            deger = s["deger"].replace("|", "\\|")
            print(f"| `{s['yer']}` | {s['ad']} | `{deger}` | {s['tur']} | {s['olceklenir']} | "
                  f"{s['anlam']} | {s['yoklama'] or ''} |")
    else:
        for s in satirlar:
            print(f"{s['yer']:34s} {s['ad']:30s} {s['tur']:6s} {s['olceklenir']:24s} {s['deger'][:70]}")
            print(f"{'':34s} -> {s['anlam']}" + (f"  [yoklama: {s['yoklama']}]" if s["yoklama"] else ""))
    eksik = [s for s in satirlar if "NOT FOUND" in s["deger"] or s["yer"].endswith(":None")]
    print(f"\n{len(satirlar)} esik; {sum(s['olceklenir'].startswith('evet') for s in satirlar)} birimle olceklenir; "
          f"{len(eksik)} bulunamadi")
    return 1 if eksik else 0


if __name__ == "__main__":
    raise SystemExit(main())
