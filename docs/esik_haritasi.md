# Karar eşikleri haritası ve sınır yoklaması (2026-12-11)

DENEY, yayımlanmadı. Yalnız sentetik çizim; gerçek pafta okunmadı. Buradaki
hiçbir sonuç mühendislik doğruluğu değildir. Hiçbir eşik değiştirilmedi.

Araçlar:

- `python -m tools.esik_haritasi [--markdown]`: eşik tablosunu kaynaktan okur
  (Ayar alanları `Ayar.olustur` ile mm/cm/m için kurulur; modül sabitleri
  `getattr` ile; adsız satır içi değerler kaynak deseniyle bulunur, bulunamazsa
  `NOT FOUND` yazar ve 1 ile çıkar).
- `python -m tools.esik_kesfi [--hizli] [--json ÇIKTI] [--yoklama AD …]`: 17
  yoklama; her biri tek fiziksel parametreyle (cm) çizilen en küçük ezdxf
  çizimini motora verir, kararın döndüğü noktayı float bit deseninde ikiye
  bölmeyle bitişik iki double arasına indirir. Aynı fiziksel durum 54 varyantta
  tekrarlanır: mm/cm/m × konum 0, 1e6, 1e7 (ham) × 0°, 30°, 45°, 89,9°, aynalı
  0° ve 30°. Tam koşu ≈ 61 s.
- Testler: `testler/test_sinir_esik_noktalari.py` (43, amaçlanan kırılma
  noktaları), `testler/test_sinir_tutarsizliklar.py` (12 katı `xfail`),
  `testler/test_sinir_harita.py` (2). Üçü birlikte < 1 s.

Sınıflama (`esik_kesfi._sinifla`): bir varyantın kırılma noktası
referanstan (cm, orijin, döndürülmemiş) hem 1e-9 göreli hem de o varyantın
float gürültüsünden (256 ULP × en büyük ham koordinat, cm'ye çevrilmiş) fazla
ayrılırsa `KIRILMA_NOKTASI_KAYIYOR`; kırılma noktaları gürültü içinde aynı ama
çizilen tam değerde varyantlar farklı karar veriyorsa
`TAM_DEGERDE_GURULTU_KARAR_VERIYOR`.

## 1. Eşik tablosu (özet)

83 kayıt: 10 Ayar alanı, 33 modül sabiti, 40 satır içi değer. 33'ü birimle
ölçeklenir (Ayar'dan türeyen fiziksel cm uzunlukları ve onlarla çarpılan
oranlar); oranlar, açılar ve adetler birimsizdir; ULP payları koordinat
büyüklüğüne bağlıdır (tasarım gereği); `DIKDORTGEN_BAGIL_TOLERANSI` eksen
hizalı kutuya bağlı olduğu için dönüşe bağlıdır (bulgu 2).

Not: `pafta/ortak.py` içindeki `KIRIS_EN_MIN/MAX`, `TOL_UC`, `YUZ_MAX`,
`TOL_EKSEN`, `TOL_AKS` analizde kullanılmaz (yalnız `eksen_uzat`'ın varsayılan
`tol_uc` argümanı). Etkin değerler `Ayar.olustur` içindeki satır içi
`1*c, 5*c, 10*c, 80*c, 60*c, 10*c` çarpımlarıdır: aynı sayı iki yerde yazılı.

Tam tablo (`python -m tools.esik_haritasi --markdown` çıktısı):

| Yer | Ad | Deger | Tur | Birimle olceklenir | Anlam | Yoklama |
|---|---|---|---|---|---|---|
| `pafta/birim.py:191` | Ayar.tol_uc | `mm=10 cm=1 m=0.01` | cm | evet | 1 cm |  |
| `pafta/birim.py:191` | Ayar.tol_aks | `mm=50 cm=5 m=0.05` | cm | evet | 5 cm |  |
| `pafta/birim.py:191` | Ayar.kiris_en_min | `mm=100 cm=10 m=0.1` | cm | evet | 10 cm |  |
| `pafta/birim.py:191` | Ayar.kiris_en_max | `mm=800 cm=80 m=0.8` | cm | evet | 80 cm |  |
| `pafta/birim.py:191` | Ayar.yuz_max | `mm=600 cm=60 m=0.6` | cm | evet | 60 cm |  |
| `pafta/birim.py:191` | Ayar.tol_eksen | `mm=100 cm=10 m=0.1` | cm | evet | 10 cm |  |
| `pafta/birim.py:191` | Ayar.kolon_min_dikdortgen | `mm=300 cm=30 m=0.3` | cm | evet | 30 cm |  |
| `pafta/birim.py:191` | Ayar.kolon_min_dairesel | `mm=350 cm=35 m=0.35` | cm | evet | 35 cm |  |
| `pafta/birim.py:191` | Ayar.perde_min_kalinlik | `mm=250 cm=25 m=0.25` | cm | evet | 25 cm |  |
| `pafta/birim.py:191` | Ayar.perde_min_oran | `mm=6 cm=6 m=6` | oran | birimsiz | 6 |  |
| `pafta/geometri.py:211` | DIKDORTGEN_BAGIL_TOLERANSI | `0.0002` | oran | hayir (eksen hizali kutuya bagli) | dikdortgen dogrulama payi: eksen hizali kapsam x 2e-4 | dikdortgen_carpikligi |
| `pafta/geometri.py:709` | ESIK_BAGIL_TOLERANSI | `0.001` | oran | evet (esikle carpilir) | on tarama esigi altinda sayilma payi (-%0,1) | kolon_min_kesit |
| `pafta/perde.py:37` | PERDE_ORAN_BELIRSIZLIK_BANDI | `0.001` | oran | birimsiz | perde orani 6,0 +-0,001 bandi (SAHIP KARARI BEKLENIYOR, dokunulmaz) |  |
| `pafta/kat.py:57` | PERDE_ADAY_ORANI_MIN | `6.0` | oran | birimsiz | eski sabit; karar yonetmelik.perde_orani ile |  |
| `pafta/birim.py:127` | KISA_KENAR_CM | `(15.0, 120.0)` | cm | evet (CM_KARSILIGI ile) | birim penceresi: kisa kenar 15-120 cm, dahil, bant yok | birim_kisa_kenar_alt/ust |
| `pafta/birim.py:128` | MIN_ORNEK | `5` | adet | - | birim karari icin en az bagimsiz kaynak |  |
| `pafta/donusum.py:33` | COZUNURLUK_BIT | `12` | ULP | hayir (konuma bagli, tasarim) | blok donusumu: icerik 2^12 ULP'den kucukse kullanilmaz | blok_cozunurluk |
| `pafta/etiket_olcek.py:60` | _ORAN_TOLERANSI | `0.02` | oran | birimsiz | etiket/geometri olcek orani payi |  |
| `pafta/etiket_olcek.py:61` | MIN_ESLESME | `5` | adet | - | olcek onerisi icin en az farkli konum |  |
| `pafta/etiket_olcek.py:63` | _ARAMA_KATSAYISI | `8.0` | oran | yazi yuksekligine bagli | etiket arama yaricapi |  |
| `pafta/etiket_olcek.py:64` | _EN_BOY_SINIRI | `12.0` | oran | birimsiz | en/boy siniri (12:1) |  |
| `pafta/kiris_etiket.py:26` | _ARALIK_TOLERANSI | `0.03` | oran | birimsiz | etiket genisligi ile cizgi araligi payi |  |
| `pafta/kiris_etiket.py:28` | _PARALEL_COS | `0.999` | oran | birimsiz | paralellik |cos| (~2,56 derece) |  |
| `pafta/kiris_etiket.py:23` | _GENISLIK_CM | `(15, 150)` | cm | evet | etiket genislik araligi |  |
| `pafta/kiris_etiket.py:29` | MIN_OY | `5` | adet | - | katman onerisi en az oy |  |
| `pafta/kiris_etiket.py:31` | MIN_PAY | `0.6` | oran | - | kazanan katman oy payi |  |
| `pafta/perde_etiket.py:25` | _MIN_ORAN | `4.0` | oran | birimsiz | perde etiketi uzun/kalinlik en az |  |
| `pafta/perde_etiket.py:26` | _KALINLIK_CM | `(10, 100)` | cm | evet | perde etiketi kalinlik araligi |  |
| `pafta/perde_etiket.py:27` | _TOLERANS | `0.03` | oran | birimsiz | etiket/aralik payi |  |
| `pafta/perde_etiket.py:28` | _PARALEL_COS | `0.999` | oran | birimsiz | paralellik |cos| |  |
| `pafta/perde_etiket.py:33` | MIN_ETIKET_PAYI | `0.5` | oran | - | kazanan katmanin etiket payi |  |
| `pafta/kolon.py:1458` | _KUCUK_DAIRE_ORANI | `0.25` | oran | birimsiz | medyanin 1/4'unden kucuk daire isaret sayilir |  |
| `pafta/kolon.py:1459` | _KUCUK_DAIRE_MIN_ORNEK | `3` | adet | - | bu kurala gereken dikdortgen sayisi |  |
| `pafta/cizim_kume.py:35` | HUCRE_YAZI_KATSAYISI | `6.0` | oran | yazi yuksekligine bagli | kume hucresi = 6 x medyan yazi |  |
| `pafta/cizim_kume.py:47` | UZUN_PARCA_HUCRE | `30.0` | oran | hucreye bagli | cizimleri birlestirmeyen uzun parca (hucre) |  |
| `pafta/cizim_kume.py:54` | _HALKA_PAYI | `0.8` | oran | - | cerceve halkasi kenar payi |  |
| `pafta/cizim_baglam.py:35` | KOT_EN_AZ_DEGER | `5` | adet | - | kesit/cephe kot merdiveni en az farkli kot |  |
| `pafta/cizim_baglam.py:56` | BASLIK_PLAN_YAKINLIK_HUCRE | `3.0` | oran | hucreye bagli | baslik-plan yakinligi |  |
| `pafta/plan_bolge.py:55` | _PAY | `0.12` | oran | boyuta bagli | bolge genisletme payi (%12) |  |
| `pafta/bolge.py:17` | AZAMI_INSERT_DERINLIGI | `16` | adet | - | blok ic ice derinligi |  |
| `pafta/kiris.py:3582` | _DOKU_ZINCIR_ADIMI | `6` | adet | - | SCA-004 zincir kurali: her yana eleman genisligi adimi (SAHIP/MUHENDIS GERI BILDIRIMI BEKLENIYOR) |  |
| `pafta/perde.py:846` | _AYNI_GEOMETRI_ARAMA_PAYI | `4e-09` | oran | boyuta bagli | ayni perde geometrisi arama payi |  |
| `pafta/dxf_onfiltre.py:48` | ASGARI_KAZANC_ORANI | `0.1` | oran | - | on filtre kazanci (performans) |  |
| `pafta/birim.py:191` | (satir ici) | `values = (1*c, 5*c, 10*c, 80*c, 60*c, 10*c,` | cm | evet | Ayar.olustur: tol_uc 1, tol_aks 5, kiris_en 10-80, yuz_max 60, tol_eksen 10 cm (ortak.py sabitleri kullanilmaz) | kiris_en_min/max |
| `pafta/geometri.py:24` | (satir ici) | `noise = 16.0 * math.ulp(max(magnitude, 1.0))` | ULP | konuma bagli | genislik_sinirlari: max(16 ULP, 1e-9 x sinir) payi | kiris_en_min/max |
| `pafta/kiris_eslestirme.py:1669` | (satir ici) | `durum.tol = max(durum.ayar.tol_uc, 1e-9)` | ham | hayir (taban) | eslestirme tol = tol_uc, ham 1e-9 taban |  |
| `pafta/kiris_eslestirme.py:108` | (satir ici) | `angular_sine = math.sin(math.radians(0.25))` | derece | birimsiz | kenar paralelligi 0,25 derece | kiris_paralellik_kisa |
| `pafta/kiris_eslestirme.py:111` | (satir ici) | `math.sin(math.radians(1.0)),` | derece | birimsiz | parcali kenar dogrultu tavani 1 derece |  |
| `pafta/kiris_eslestirme.py:118` | (satir ici) | `if abs(d1-d2)>tol:` | cm | evet (tol) | iki ucun yanal farki <= tol_uc | kiris_paralellik_uzun |
| `pafta/kiris_eslestirme.py:1036` | (satir ici) | `offset_step = max(ayar.kiris_en_max + 2 * tol, 1e-9)` | cm | evet | ON ELEME: WCS orijinine gore ofset kovasi (orijinden uzakta paralel olmayan cifti kaybeder) | kiris_paralellik_uzun |
| `pafta/kiris_eslestirme.py:1490` | (satir ici) | `if ratio<.8 and overlap<min(la,lb)-tol: continue` | oran | birimsiz | ortusme orani >= 0,8 (bant yok) | kiris_ortusme_orani |
| `pafta/kiris_eslestirme.py:1469` | (satir ici) | `cap_limit += cap_limit * 1e-4 + math.ulp(coordinate_scale) * 64` | oran | evet | kap kaymasi <= genislik x (1+1e-4) + 64 ULP | kiris_kap_kaymasi |
| `pafta/kiris_eslestirme.py:1382` | (satir ici) | `if abs(d) > tol or gap > tol:` | cm | evet (tol) | es dogrultulu parca boslugu <= tol_uc (bant yok) | kiris_bosluk |
| `pafta/kiris_eslestirme.py:1343` | (satir ici) | `duplicate_tolerance = max(tol * 0.1, 1e-12)` | cm | evet (tol) | ortusen kopya kenar 0,1 tol_uc |  |
| `pafta/kiris_eslestirme.py:1375` | (satir ici) | `and overlap <= ayar.kiris_en_max + tol` | cm | evet | T birlesiminde ortusme <= kiris_en_max + tol |  |
| `pafta/kiris_eslestirme.py:1385` | (satir ici) | `if any(math.dist(joint, c) <= ayar.kiris_en_max / 2 + tol for c in merkezler):` | cm | evet | kolon merkezine kiris_en_max/2 + tol yakin eklem birlestirilmez |  |
| `pafta/kiris.py:4479` | (satir ici) | `tol_cakisma = tol_uc * 0.1` | cm | evet (tol) | cakisik LINE: uc uzakliklari toplami <= 2 x 0,1 tol_uc (bant yok) | kiris_cakisik |
| `pafta/kiris.py:4624` | (satir ici) | `if yatay_fark > 1.0 and dusey_fark > 1.0:` | derece | birimsiz | egik kiris bilgisi 1 derece (yalniz sayim) |  |
| `pafta/kiris.py:4546` | (satir ici) | `if 0.0 < raw_length <= tol_uc:` | cm | evet (tol) | kisa cizgi uyarisi <= tol_uc (bant yok) | kiris_kisa_cizgi |
| `pafta/kiris.py:4483` | (satir ici) | `merkez_boyut = max(tol_uc, 1e-3)` | ham | taban hayir | kolon yakalama izgarasi (yalniz hiz) |  |
| `pafta/kiris.py:2216` | (satir ici) | `if d <= en_d:` | cm | evet (tol_uc) | kolon merkezine uc yakalama <= tol_uc (bant yok) | kiris_kolon_yakalama |
| `pafta/kiris.py:5030` | (satir ici) | `and axis_length > max(numeric_floor, tol_uc))` | cm | evet | eksen gecerli: uzunluk > tol_uc |  |
| `pafta/ortak.py:218` | (satir ici) | `slack = lambda limit: limit * 1e-4 + math.ulp(coordinate_scale) * 64` | oran | evet | eksen_uzat: tol_dik/yuz_max/tol_uc + 1e-4 + 64 ULP | kiris_kolon_yanal/boyuna |
| `pafta/geometri.py:236` | (satir ici) | `tolerance = max(extent * 1e-10, math.ulp(coordinate_scale) * 8)` | ULP | konuma bagli | ortogonal poligon sayisal payi |  |
| `pafta/geometri.py:305` | (satir ici) | `if min(abs(dy), abs(dx)) > max(tolerance, extent * DIKDORTGEN_BAGIL_TOLERANSI):` | oran | donuse bagli | kenar diklik payi eksen hizali kapsamla | dikdortgen_carpikligi |
| `pafta/geometri.py:631` | (satir ici) | `vector_tolerance = scale * DIKDORTGEN_BAGIL_TOLERANSI` | oran | donusten bagimsiz | birim kaniti dikdortgeni: en uzun kenar x 2e-4 |  |
| `pafta/geometri.py:720` | (satir ici) | `return deger < esik - max(abs(esik) * ESIK_BAGIL_TOLERANSI, 1e-12)` | oran | evet | esik_altinda: deger < esik (1 - 1e-3) | kolon_min_kesit |
| `pafta/kural.py:67` | (satir ici) | `if kb.kose_sayisi == 4 and kb.tur != "CIRCLE" and esik_altinda(kb.kisa_kenar, ayar.kolon_min_dikdortgen):` | cm | evet | kolon on taramasi 30 cm (TBDY) / 25 (EN) | kolon_min_kesit |
| `pafta/perde.py:1574` | (satir ici) | `elif item.geometri_dogrulandi and esik_altinda(item.kalinlik, ayar.perde_min_kalinlik):` | cm | evet | perde kalinlik on taramasi 25 cm |  |
| `pafta/perde.py:77` | (satir ici) | `aday = ratio >= profil.perde_orani - PERDE_ORAN_BELIRSIZLIK_BANDI` | oran | birimsiz | perde adayi oran >= 5,999 (TBDY; bant SAHIP KARARINDA) |  |
| `pafta/perde.py:91` | (satir ici) | `return oran < profil.perde_orani` | oran | birimsiz | perde_orani_esik_altinda: oran < 6 (5,994-5,999 bandi buradan dogar; dokunulmaz) |  |
| `pafta/perde.py:1074` | (satir ici) | `sin_lim = math.sin(math.radians(0.25))` | derece | birimsiz | acik perde yuzu paralelligi 0,25 derece |  |
| `pafta/perde.py:1079` | (satir ici) | `if not (length > hi_w):  # shorter than any wall: leave it alone` | cm | evet | acik perde yuzu kiris_en_max'tan (80 cm) kisaysa alinmaz; kalinlik 10-80 cm |  |
| `pafta/kolon.py:741` | (satir ici) | `tol_cakisma = tol_uc * 0.2` | cm | evet | kolon cakisma 0,2 tol_uc |  |
| `pafta/birim.py:235` | (satir ici) | `tol = max(a.olcu, b.olcu) * 1e-8 + 1e-10` | oran | ham taban | ayni fiziksel geometri (birim kaniti tekillestirme) |  |
| `pafta/birim.py:219` | (satir ici) | `if kisa == 0 or d_uc > kisa * 0.2:` | oran | birimsiz | acik polyline kapanabilir sayilir: uc boslugu <= 0,2 kisa kenar |  |
| `pafta/birim.py:381` | (satir ici) | `if KISA_KENAR_CM[0] <= deger * carpan <= KISA_KENAR_CM[1]` | cm | evet | birim penceresi karsilastirmasi (bant yok) | birim_kisa_kenar_alt/ust |
| `pafta/geometri.py` | (satir ici) | `return max(math.ulp(max(1.0, olcek)) * TEMAS_ULP_KATI, TEMAS_MUTLAK_TABAN)` | ULP | konuma bagli | kiris ucu / kolon / perde kontur temasi, tek tanim: 32 ULP, en az 1e-12 (yalniz sayisal) |  |
| `pafta/kiris_eslestirme.py` | (satir ici) | `_ORTUSME_GORELI_PAY = 1e-12` | oran | birimsiz | kiris cifti 4/5 ortusme sinirinda goreli sayisal pay (esik 0,8 degismez) |  |
| `pafta/kat.py:1013` | (satir ici) | `and oran is not None and 3.0 <= oran and perde_orani_esik_altinda(oran)` | oran | birimsiz | dikey siniflama 3 <= oran |  |
| `pafta/donusum.py:152` | (satir ici) | `if abs((ax / lx) * (by / ly) - (ay / lx) * (bx / ly)) <= math.ldexp(1.0, bit - 52):` | ULP | birimsiz | eksen goruntuleri paralel: TEKIL |  |
| `pafta/aks.py:1290` | (satir ici) | `coor_tol = ayar.tol_uc * 5e-3` | cm | evet | aks koordinat esitligi 0,005 tol_uc |  |
| `pafta/aks.py:304` | (satir ici) | `transverse_tol = max(first["radius"], second["radius"]) * 0.35` | oran | balona bagli | aks balonu yanal payi |  |
| `pafta/aks.py:743` | (satir ici) | `> math.radians(3) for known in directions):` | derece | birimsiz | aks yon farki 3 derece |  |

## 2. Kırılma noktaları (54 varyant, tam koşu)

| Yoklama | Çizilen değer | Kırılma noktası (cm) | Sınıf |
|---|---|---|---|
| kiris_en_min | 10 | 9,99999690 … 9,99999999 (alt dahil, pay 1e-9 + 16 ULP) | TUTARLI |
| kiris_en_max | 80 | 80,0000001 … 80,0000030 (üst dahil) | TUTARLI |
| kiris_kap_kaymasi (50 cm, 1000 cm yüz) | 50 | 50,005000 … 50,005012 (× (1+1e-4) + 64 ULP) | TUTARLI |
| kiris_kolon_yanal (`tol_eksen`) | 10 | 10,001000 … 10,001012 | TUTARLI |
| kiris_kolon_boyuna (`yuz_max`) | 60 | 60,006000 … 60,006012 | TUTARLI |
| kolon_min_kesit (`esik_altinda`) | 30 | 29,97 (−%0,1) her varyantta | TUTARLI |
| kiris_ortusme_orani (200 cm, 50 cm aralık) | 40 (oran 0,8) | 39,9999999 … 40,0000000 | TAM DEĞERDE GÜRÜLTÜ |
| kiris_bosluk (`tol_uc`) | 1 | 0,99999997 … 1,00000007 | TAM DEĞERDE GÜRÜLTÜ |
| kiris_cakisik (0,2 `tol_uc` toplam) | 0,1 | 0,0999999 … 0,1000001 | TAM DEĞERDE GÜRÜLTÜ |
| kiris_kisa_cizgi (`tol_uc`) | 1 | 0,99999992 … 1,00000007 | TAM DEĞERDE GÜRÜLTÜ |
| kiris_kolon_yakalama (`tol_uc`) | 1 | 0,99999992 … 1,00000007 | TAM DEĞERDE GÜRÜLTÜ |
| birim_kisa_kenar_alt (`KISA_KENAR_CM`) | 15 | 14,99999994 … 15,00000007 | TAM DEĞERDE GÜRÜLTÜ |
| birim_kisa_kenar_ust | 120 | 119,9999999 … 120,0000001 | TAM DEĞERDE GÜRÜLTÜ |
| kiris_paralellik_uzun (500 cm yüz) | — | 0,11459° (orijin) … 7,6e-6° (1e7) | KIRILMA NOKTASI KAYIYOR |
| kiris_paralellik_kisa (100 cm yüz) | 0,25° | 0,25° (orijin) … 7,6e-6° (1e7) | KIRILMA NOKTASI KAYIYOR |
| dikdortgen_carpikligi (300 × 30 cm) | — | 0,1100 (0°) / 0,1007 (30°) / 0,0856 (45°) | KIRILMA NOKTASI KAYIYOR |
| blok_cozunurluk (2^12 ULP) | — | k = 2^12 ULP(konum)/100; orijinde alt sınır yok | TASARIM GEREĞİ KONUMA BAĞLI |

Birimle ölçeklenen ve payı olan eşikler (genişlik, kap kayması, eksen uzatma,
ön tarama) mm/cm/m, konum, dönüş ve aynada aynı fiziksel noktada döner.

## 3. Tutarsızlıklar (katı `xfail` ile sabitlendi)

### 3.1 Kiriş eşleştirme ön elemesi orijinden uzaklığa bağlı (en ciddi)

En küçük örnek: 500 cm iki LINE yüz, 30 cm arayla; ikinci yüz başlangıcı
etrafında 0,05° döndürülmüş (uç farkı 0,44 cm < `tol_uc` = 1 cm). cm çiziminde
orijinde güvenilir kiriş `(1, 0, 0)`; aynı çizim (1e6, 1e6) cm'ye taşınınca iki
tek çizgi `(0, 2, 2)`. `test_paralel_olmayan_kenar_cifti_orijinden_uzakta_kaybolur`.

Kök neden: `pafta/kiris_eslestirme.py::_eslestirme_candidate_group_pairs`
her yüzü `|orta nokta · normal|` ile, yani doğrusunun WCS ORİJİNİNE uzaklığıyla
`kiris_en_max + 2 tol` (82 cm) adımlı kovaya koyar ve iki yana iki kova bakar.
Doğrultusu d radyan farklı iki yüzün orijine uzaklıkları R mesafede yaklaşık
R·d kadar ayrışır; R·d ≈ 2–3 × 82 cm'yi aşınca çift hiç karşılaştırılmaz, oysa
kesin test (`_eslestirme_relation`) kabul eder. Belgelenen sözleşme “exact
relation tests remain authoritative” bu durumda tutmaz. Ölçülen kırılma
(500 cm yüz): orijin ve 1e5 cm'ye kadar 0,1146° (uç farkı kuralı); 2e5 cm'de
0,056°; 5e5 cm'de 0,027°; 1e6 cm'de 0,0117°; UTM benzeri metre çiziminde
(4,5e6 m) 3,4e-5° (5 m'de 0,03 mm uç farkı). Yön güvenli tarafta (yanlış kiriş
değil, kaçan kiriş) ama aynı fiziksel çift konuma göre farklı sınıflanır.

### 3.2 Dikdörtgen payı dönüşe bağlı

En küçük örnek: köşeleri (0,0) (300,0) (300,30,09) (0,30) olan kapalı sınır
`ortogonal_poligon_ozellikleri` için 0°, 30°, 60°, 90°'de `DIKDORTGEN`, 45°'de
`None`. Motor yolunda (`kiris._kapali_dikdortgen_poliline_ekseni`) 300 × 30
cm kiriş çevresinin bir köşesi 0,0856–0,1100 cm kaydırıldığında karar dönüşe
(ve aynaya) göre değişir; mm/cm/m ve konum değiştirmez.

Kök neden: `pafta/geometri.py::ortogonal_poligon_ozellikleri` payı
`extent × DIKDORTGEN_BAGIL_TOLERANSI` ile kurar; `extent` eksen hizalı kutunun
büyük kenarıdır (300 × 30 için 0°'de 300, 45°'de 233). Belge “2e-4 of its
size” der; boyut dönüşle değişmemelidir. Aynı dosyadaki
`dikdortgen_koselerini_normalize_et` (birim kanıtı) en uzun kenarı kullanır,
dönüşten bağımsızdır. `test_dikdortgen_toleransi_donuse_bagli`,
`test_kiris_dikdortgen_cevresi_donuse_bagli`.

### 3.3 Paysız eşikler: çizilen tam değerde birim/konum/dönüş karar verir

Aşağıdaki karşılaştırmalar `<=`/`<` ile paysız yapılır; tam sınırda çizilen
değer koordinat yuvarlamasıyla bir yana düşer. Proje bu sınıfı genişlik,
kap kayması ve eksen uzatmada kusur sayıp pay eklemişti
(`geometri.genislik_sinirlari` belgesi). Her satır aynı fiziksel çizimin iki
varyantıdır (`test_bantsiz_esik_tam_degerde_yuvarlamaya_kalir`):

| Eşik | Kaynak | Değer | A | B | Sonuç |
|---|---|---|---|---|---|
| Parça boşluğu | `kiris_eslestirme._eslestirme_merge_fragments` `gap > tol` | 1 cm | mm, orijin: birleşir, güvenilir kiriş | mm, 1e6, 30°: birleşmez, 3 belirsiz | kiriş kaybolur |
| Örtüşme oranı | `_eslestirme_build_pair_edges` `ratio<.8` | 0,8 | mm, 0°: eşleşir | mm, 30°: eşleşmez | kiriş kaybolur |
| Çakışık çizgi | `kiris.kirisleri_isle` `<= tol_cakisma*2` | 0,1 cm kaydırma | mm 0°: silinir | mm 30°: kalır | sayım |
| Uç yakalama | `kiris._en_yakin_nokta` `d <= en_d` | 1 cm | mm: yakalanır | cm, 1e6, 30°: yakalanmaz | eksen ucu |
| Kısa çizgi | `kiris.kirisleri_isle` `<= tol_uc` | 1 cm | mm: uyarı | cm, 1e6, 30°: uyarı yok | yalnız uyarı |
| Birim penceresi alt | `birim._geometrik_aday` | 15 cm | cm 0°: `cm` | cm 30°: birim yok (durur) | analiz durur |
| Birim penceresi üst | `birim._geometrik_aday` | 120 cm | cm 0°: `cm` | mm 30°: birim yok (durur) | analiz durur |

Bunlar tam sınırda çizilmiş değerlerde görülür (gerçek paftada ne sıklıkla
olduğu ÖLÇÜLMEDİ). Birim penceresi ve 15 cm durumu güvenli yönde (analiz durur).

## 4. Amaçlanan mühendislik sınırları (hata değil; sonuçları)

- Kiriş genişliği 10–80 cm, iki uç dahil, yalnız float payıyla: 80,0000031 cm
  çizilen kiriş eşleşmez; 80 cm'den geniş kirişler (ör. 100 cm basık kiriş)
  LINE çiftinden kiriş olmaz. Aynı sınır açık LINE perde yüzlerinde de geçerlidir
  (`perde._acik_cizgi_ciftleri`: kalınlık 10–80 cm; 80 cm'den kısa yüz alınmaz).
- Paralellik: uzun yüzlerde uç farkı `tol_uc` (1 cm) önce gelir: 500 cm yüzde
  0,1146°, 100 cm yüzde 0,25° sınırı. Sınır yüz uzunluğuna bağlıdır, birime değil.
- Kap kayması genişlik × (1 + 1e-4); eksen uzatma `tol_eksen` 10 cm ve
  `yuz_max` 60 cm, her biri + %0,01: tutarlı.
- Ön tarama (`esik_altinda`): 30 cm kolon için bulgu ancak 29,97 cm altında;
  29,97–30 cm arası bilerek bulgusuz.
- Örtüşme oranı 0,8: uzunlukları eşit, kaydırılmış yüzlerde kaydırma > %20
  ise çift kurulmaz (kap kaymasından önce gelirse).
- Blok dönüşümü 2^12 ULP kuralı (`donusum.py`): kırılma noktası
  k = 2^12 · ULP(konum) / içerik; konuma kuvvet-iki basamaklarıyla bağlıdır,
  birime ve dönüşe bağlı değildir; orijinde ölçek için alt sınır yoktur.
  Belgelendiği gibi; `test_blok_donusumu_2_uzeri_12_ulp_kurali`.
- Birim kaydı kabul eşitliği `1e-8` göreli + `1e-10` ham taban,
  `kiris_eslestirme` `tol` tabanı 1e-9 ham, yakalama ızgarası tabanı 1e-3 ham:
  çok küçük açık kalibrasyonlarda (ham birim/cm < 1e-3) birimle ölçeklenmez;
  ızgara tabanı yalnız hızı etkiler, sonucu değil (sınanmadı).

## 5. Yalnız betimlenen, dokunulmayan iki kural

- **Perde oranı bandı (5,994–5,999):** `perde_orani_sinifla` TBDY'de
  `oran >= 6 − 0,001` ile aday der; `perde_orani_esik_altinda` ise `oran < 6`
  ile ayırır; arada kalan bant ve `PERDE_ORAN_BELIRSIZLIK_BANDI` sahibin
  mühendis geri bildirimi beklediği karardır. Yoklanmadı, test eklenmedi.
- **SCA-004 paralel kiriş zinciri** (`kiris._tekrarlanan_dar_cizgi_alani_kaniti`,
  `_DOKU_ZINCIR_ADIMI` = 6, 8 konum / 3 aralık / %8 / %85 / 0,25°): betimlendi,
  yoklanmadı.

## 6. Kapsam dışı kalanlar

Etiket ölçeği (`etiket_olcek`), etiketten katman önerisi (`kiris_etiket`,
`perde_etiket`), bölge/küme hücreleri (`cizim_kume`, `plan_bolge`), aks
toleransları tabloya girdi ama yoklanmadı. Açık LINE perde çifti açı yoklaması
denendi; seçilen sentetik çizimde karar dönmedi (yoklama eklenmedi).

## 7. L/T/U kol okuması: geometrik sınıflama sınırları (2026-12-15, sahip onaylı)

Tam dikdörtgen olmayan kapalı düz kontur (`kat._kollu_kesit_degerlendir`) kendi
ekseninde en büyük eksen paralel dikdörtgenlerine (kollar) ayrılır
(`geometri.ortogonal_kollar`), sınıf adayı kollardan okunur
(`perde.kollu_kesit_sinifla`). Üç sınır, üçü de birimsiz; hiçbiri yönetmelik
değeri değildir, yalnız geometrik sınıflama içindir:

| Ad | Değer | Anlamı ve matematiksel gerekçe |
|---|---|---|
| `geometri.KOL_SAPMA_PAYI` | `0.01` | Bir köşe, ortak kenar doğrusuna konturun kalınlık ölçeğinin (t = 2A/P: şeritte kalınlıkla yarısı arası, karede kenarın yarısı) en çok %1'i kadar kaydırılabilir; daha çok kayan kontur dik sayılmaz, ölçülmez (sınıf verilmez). Kontura göreli olduğundan çizim biriminden ve konumdan bağımsızdır. Ölçülen kayma `sapma` her kol ölçüsünü ±2·sapma belirsizleştirir; her karşılaştırma bu aralığın sınıfa KARŞI ucunda yapılır, böylece kayma yalnız sınıfı geri tutar. |
| `perde.KOLLU_PERDE_ALAN_PAYI` | `0.5` | Etkin yönetmeliğin perde oranını (TBDY 2018 7.6.1.2 ≥ 6; EN 1998-1 > 4) KESİN sağlayan kolların birleşim alanı (çakışan köşe bir kez sayılır) kesit alanının yarısından FAZLAYSA perde adayı: perde kolları kesitin çoğunu oluşturur. Tıknaz gövdeye eklenmiş ince kanat gövdeyi perde yapmaz. Ölçülen paftalarda pay ya 0 ya ≥ 0,75; (0; 0,75) aralığındaki her sınır aynı sınıfları verir. |
| `perde.KOL_UZUN_ORANI` | `3.0` | Dikdörtgen kuralındaki 3 ile aynı: hiçbir kol ve konturun kendi boyutları 3'e ulaşmıyorsa kolon adayı; arası belirsiz. |

Duyarlılık (`OPUS_BETA3_MOTOR_RAPORU.md` §2, §7): kayma payı 0,005–0,02 ve alan
payı 0,3–0,7 geliştirme paftalarında hiçbir sınıfı değiştirmez; bu bağımsız
doğrulama değildir (L/T/U kesitli, GT'li bir TR/AB kat planı yok).
