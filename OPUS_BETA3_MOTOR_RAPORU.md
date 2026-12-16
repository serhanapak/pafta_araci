# OPUS — SCA Beta 3 motor raporu (2026-12-15)

Fable'ın 2026-12-15 motor oturumunun devamı. Okunan belgeler: `FABLE_MOTOR_DEVIR_RAPORU.md`,
`PROJECT_STATE.md` (S.7), `CLAUDE.md` (§97), `MOTOR_MIMARI_DENETIMI.md`. Fable'ın işi baştan yapılmadı;
prototiplerinden devam edildi. Her şey YEREL: push, uzak merge, release YOK. Codex'in dağıtım/SEO/DOI/yayın
dallarına ve klasörlerine dokunulmadı. Gerçek pafta adı, kişi, parsel yok; paftalar `G../P..` kodlarıyla.
Sentetik test ve gerçek paftada tutarlılık, mühendislik doğruluğu yerine geçmez; GT olmadan yüzde yazılmadı.

## Özet

| Görev | Durum | Kanıt |
|---|---|---|
| 1. Köşe kirişleri | **Motor dalında** (`becace5`) | 28 kabulün geometrik denetimi; tam takım 5563 passed; v67 = v66 (128/128) |
| 2. L/T/U kesitler | **Motor dalında** (`945f3d4`; eşikler sahip onaylı, §10.1) | tam takım 5612 passed; v68: 25 paftada 109 eleman BELIRSIZ → PERDE_ADAYI (+P091 küme yolunda 1), hepsi açıklandı |
| 3. P093/P094/P103 ölçek | **Kök neden bulundu**; öneriler (A)/(B) deney dallarında (§10.7) | 2× büyütülmüş kesitler LINE yedeğiyle 1/25 öneriyor; "kiriş 0" v4'ten beri |
| 4. Perde denetimi | **Kısmi** | dönüşlü perdeler (2. görev); P062 doğru red; G16 teşhisi düzeltildi: merdiven kesiti (§10.8) |
| 5. Performans | **İki iyileştirme motor dalında**: `3f6ba87` ve yakınlık teşhisi O(n²) → O(n) (§10.2, §10.4) | birleşik motor tek plan yolunda P014 −%20, P013 −%24, tam yolda değişim yok (3 tur, §10.9); rapor P014'te 193 → 78 MB; `bbox` 10,8 s (23 s değil) |
| 6. Doğrulama | v67–v73 128 pafta; 3 tur dönüşümlü süre/bellek; kaynak SHA'lar aynı | §6–§7, §10.6–§10.9 |

**İkinci oturum (aynı gün):** Sahip bu raporu değerlendirip dokuz görevi onayladı. Sonuçlar §10'dadır: dallar, v69–v73, testler, üç turlu performans ve bekleyen kararlar. Yukarıdaki tablonun 2–6. satırları buna göre güncellendi.

## 0. Dallar ve güvenli nokta

| Dal / etiket | Uç | Durum |
|---|---|---|
| `guvenli/v65-yuvarlak-kolon` | `b177538` | dokunulmadı (karşılaştırma tabanı) |
| `guvenli/v67-kose` (yeni, yerel etiket) | `becace5` | v67 ile doğrulanan motor kodu |
| `duzeltme/beta3-motor` | `becace5` (+ bu raporun commit'i) | köşe kirişi birleşti (`5945683`), Q17–Q22 mutantları (`becace5`) |
| `deney/opus-l-kolon` | `88e86fb` | L/T/U motora bağlı; iki eşik DENEYSEL, motor dalına birleştirilmedi |
| `deney/opus-performans` | `3f6ba87` | kiriş eşleştirme eş parça önbelleği (davranış aynı); motor dalına birleştirilmedi |
| `deney/fable-kiris-kose`, `deney/fable-l-kolon`, `deney/kayit-dogrulama` | değişmedi | Fable'ın dalları korunuyor |

Koşu ağaçları (ayrık, değiştirilmez): `~/sca-calisma/opus/v67` (= `becace5`), `~/sca-calisma/opus/v68` (= `88e86fb`).
Özel araçlar ve kanıtlar: `dogrulama/opus_motor_20261215/` (`notlar.md` çalışma günlüğü).

## 1. Görev 1 — kolonsuz köşede birbirini taşıyan kirişler (TAMAM, motor dalına birleşti)

**Fable düzeltmesi:** "30 yeni kabul" bir toplama hatası; gerçek sayı **28**: P014 2, P104 2, P013 2, P075 2, P082 2,
P089 2, P086 2, P087 2, G16 12. Pafta ve sınıf farkı listesi doğru.

**Geometrik denetim** (`kose_denetim.py`; her grup için çizim + sayısal kayıt, `kose_denetim/*.png`, `p104/`):
- 28 adayın hepsi L köşe çifti; hepsi 25,0 cm genişlik; uçlar ZEMIN/KARŞILIKLI deseninde.
- Aynı şeritte güvenilir başka aday yok → çift sayım yok.
- Etiketler (yalnız referans, kanıt değil) yerinde: P014/P104 K207(25/60) 500 cm + K212(25/60) 175 cm;
  P013 K116 275 cm + K104 115 cm (25×150 perdeye); P075/P082/P089/P086/P087 KÇ04 + KÇ08 (25/60) 270 + 375 cm;
  G16 K101/K130 (25/45) 285 + 125 cm, K118/K139 115 + 440 cm; G16'nın iki etiketsiz planında aynı geometri.
- Görsel inceleme (P075, P014, P013, G16 ×2): hepsi gerçek plan kirişi.

**Sahte pozitif riski:** kolon zemini gevşek (uç, kolon kutusunun 80 cm genişletilmişinin içinde; temas noktası kutuya
kıstırılıyor). P075 [134] ucu SÇ06'dan 67,5 cm; gerçekte KÇ02'nin aday olmayan konsol devamına dayanıyor. Sıkılaştırmak
5 paftadaki 10 doğru kabulü kaybettirir; aynı gevşeklik tek geçişli kuralda da var → değiştirilmedi, sahibe not.
Diğer sınırlar: parapet/döşeme kenarı çift çizgisi geometrik olarak kirişle aynı; 3+ elemanlı gruplar yalnız sentetikte;
kesitler kapsam dışı.

**Testler:** `bc6ecd6` kodunda tam takım 5561 passed / 3 xfailed (277,9 s). Birleşik motor ucu `becace5`:
**5563 passed / 3 xfailed** (283,3 s). Fable'ın 6 el mutantı listeye eklendi (Q17–Q22): **6/6 yakalandı**.

**128 pafta v67** (`sonuclar_v67_opus_kose.jsonl`, `becace5`, 4 paralel, 960 s): **v67 = v66, 128/128 aynı**,
kaynak değişti [], hata []; v67 ↔ v65: yalnız bilinen 9 pafta (+2 kiriş ×8, G16 +12).

## 2. Görev 2 — L/T/U ve düzensiz kesitler (TAMAM, deney dalında; eşikler sahip onayı bekliyor)

Dal `deney/opus-l-kolon`: `f3f0c72` (Fable `54c05dd` birleşti) + `88e86fb` (bağlama).

**Bağlama (`kat._kollu_kesit_degerlendir`):** tam dikdörtgen olmayan, köşeleri kolon motorunca tutulmuş (kapalı,
düzlemsel, yaysız, basit) kontur kendi ekseninde kollarına ayrılır (`ortogonal_kollar`), sınıf adayı kollardan okunur
(`kollu_kesit_sinifla`). Fable'ın önerdiği "anlamsal bloktan sonra" yerine **eski varsayılanın yerine, anlamsal
bloktan önce** konuldu: böylece etiket/detay başlığı ile kol sınıfı çelişirse dikdörtgendeki kuralın aynısı
(BELIRSIZ, `GEOMETRI_VE_KAYNAK_CELISKISI`) çalışır (Fable'ın §3.7'de işaret ettiği tutarsızlık giderildi).
Aynı kontur imzalı başka etiketli kopyanın perde ailesi, kolları KOLON diyen konturu artık PERDE yapamaz (BELIRSIZ).
`kisa_kenar/uzun_kenar/olcu_guveni` değişmedi (kol kümesi tek dikdörtgen değildir; asgari kesit ön denetimi bunları
okur). Yeni rapor alanı `kol_olculeri`: kollar, sapma, perde kolu alan payı, kod, deneysel eşikler, güvenli ölçekte
fiziksel ölçüler. 4 yeni gerekçe × 6 dil.

**Kolon / dönüşlü perde ayrımı:** perde oranını (TBDY 2018 7.6.1.2 "en az altı"; EN 1998-1 >4) kesin sağlayan
kollar kesitin yarısından fazlasıysa PERDE_ADAYI; hiçbir kol ve kontur uzun kesit oranına (3) ulaşmıyorsa KOLON;
aksi BELIRSIZ. Sapma payı yalnız sınıfı geri tutabilir. Yönetmelik uygunluğu değerlendirilmez.

**Testler:** `test_kollu_kesit_motor.py` 17 (motor yolu, döndürme/ayna/öteleme, yaylı kontur, başlıkla uyum/çelişki,
kontur ailesi); eski bir test parametreli yapıldı (sınıf artık kollardan, etiket tek başına yine sınıf vermiyor).
Mutantlar Q23–Q26: **4/4 yakalandı** (Q26 önce yaşadı: yay koruması fazladan savunma; doğrudan birim testiyle
öldürüldü). Tam takım `88e86fb`: **5612 passed / 3 xfailed** (291,1 s).

**Gerçek paftada etki** (`l_v67/` ↔ `l_v68/`, 24 pafta tam rapor, `dikey_fark.py`): **67 eleman BELIRSIZ →
PERDE_ADAYI**, Fable'ın beklediği listeyle pafta pafta aynı (P074/P075/P082/P089 5; P086/P087 4;
P083/P084/P085 3; P076–P081, P088 1; P093/P094/P096/P097/P103 4; P091 3). P062'de 4 konturun yalnız gerekçesi
değişti (sınıf BELIRSIZ kaldı: ince cidarlı U/baca kesitleri, kol oranı 4,7–5). Kolon, kiriş sayıları ve kaynak
SHA'ları değişmedi. Ölçüler (ham × 5000 cm/birim): P074–P089 L'leri **30×255 + 30×85 cm** (perde kolu oranı 8,5;
kesitin %82'si); P093 30×285 + 30×125 (%75) ve 35×365 + 30×130 (%82); P091 40×360 + 64×72, 49×444 + 79×89 (%88)
ve 1 mm kaymış dikdörtgen 25,06×211,16 (oran 8,4). P094/P103 yanlış ölçekte (Görev 3) yarı boy okunuyor; oranlar
ölçekten bağımsız olduğundan sınıf etkilenmiyor.

**Eşik duyarlılığı** (`l_duyarlilik.py`; 24 paftadaki 75 düz kontur, 71'i %1'de ölçülebilir):
- Perde kolu alan payı eşiği 0,3 / 0,4 / 0,5 / 0,6 / 0,7: **hiçbir sınıf değişmiyor** (gözlenen paylar ya 0 ya ≥ 0,75).
- Kayma payı 0,01 / 0,02 / 0,05: **aynı** (67 PERDE, 4 BELIRSIZ, 4 ölçülemez). 0,005'te P062'den 2 U ölçülemez olur;
  0,0025 ve altında P091'in kaymış dikdörtgeni de ölçülemez (sapma/izin 0,43) → 66 PERDE.
- Bu duyarlılık GELİŞTİRME paftalarında ölçüldü (Fable eşikleri bunlara bakarak yazdı); bağımsız doğrulama değildir.
  **Eşikler kalıcılaştırılmadı**: dal motor dalına birleştirilmedi; karar sahibin.

**v68** (`sonuclar_v68_opus_lkolon.jsonl`): bölüm 7'de.

## 3. Görev 3 — P093 / P094 / P103 ölçek tutarsızlığı (KÖK NEDEN BULUNDU; kod değişmedi)

| Pafta | Başlık (kısaltılmış) | Öneri | Kaynak katman, eşleşme |
|---|---|---|---|
| P093 | RADYE TEMEL APLİKASYON PLANI (1/50) | 5000 cm/birim (1/50, çizim m) | COLUMN4, 50 |
| P094 | BODRUM KAT KOLON APLİKASYON PLANI (1/50, 1/25) | 2500 (1/25) | COLUMN_DET3, 21 |
| P103 | ZEMİN KAT KOLON APLİKASYON PLANI (1/50, 1/25) | 2500 (1/25) | COLUMN_DET3, 49 |

- P094/P103'te COLUMN_DET3 LINE dikdörtgenleri, plan ızgarasının üstüne **yerinde 2× büyütülmüş kolon kesitleri**
  (ör. 0,016×0,032 ham; P093'te aynı kolon 0,008×0,016). L perdeler LWPOLYLINE ve plan ölçeğinde.
- Kod düzeyinde: kapalı şekil temsili L'lerden dikdörtgen bulamıyor → `etiket_olcek._cizgi_sekilleri` LINE
  dikdörtgeni yedeği devreye giriyor → büyütülmüş detaylar 1/25 öneriyor; tek ölçek bütün paftaya uygulanınca plan
  öğeleri yarı boy okunuyor (SZ19 "30/285" → 15×142,5, `KESIT_ETIKETI_UYUSMUYOR`). L sayısı 4 < `MIN_ESLESME` 5 →
  rakip ölçek de kurulamıyor.
- **"Güvenilir kiriş sıfıra düştü" bir düşüş değil:** v4…v67 bütün kayıtlarda bu üç paftada kiriş 0/0 (v7'den beri);
  aplikasyon paftalarında kiriş çizilmemiş, motor zaten `PAFTA_TURU_KAT_PLANI_DEGIL_GIBI` veriyor (kapsam dışı).
- Öneri (uygulanmadı: birim kapısı değişikliği sahip onayı ister; eşik gevşetme, katman adı ya da paftaya özel kural
  yok): (A) tek bir başlık metni ≥2 ölçek beyan ediyorsa (ör. "1/50, 1/25") tüm paftaya tek ölçek önerisi
  ONERI → CELISKILI; (B) etiketli L konturlarının kolları öneri ölçeğinde etiketle çelişip başka standart ölçekte
  birebir uyuyorsa veto. İkisi de yalnız durdurur (yanlış öneri < öneri yok ilkesi); 128 pafta + `scale_risk_audit`
  ile ölçülmeli.

## 4. Görev 4 — perde denetimi (KISMİ: dönüşlü perde çözüldü, kalanlar teşhis + öneri)

**Dönüşlü perdeler:** Görev 2'nin bağlantısıyla kolon katmanında kapalı L/T/U kontur olarak çizilen dönüşlü perdeler
artık sınıf alıyor (24 paftada 67 eleman; bkz. §2). Kiriş/perde ayrımı bu yoldan etkilenmedi (kiriş sayıları aynı).

**Perde bulgularının dağılımı (v67 kaydı = v66, 128 pafta; sürücünün bütün koşu yollarının toplamı, bir eleman birden çok yolda sayılabilir):**

| Bulgu | Adet | Pafta | Teşhis |
|---|---|---|---|
| `PERDE_HATCH_KATMANI_SECILMEDI` | 4.865 | 23 | tarama katmanı seçilmemiş; bilgi niteliğinde |
| `PERDE_BILESIK_SINIR_DESTEKLENMIYOR` | 228 | 14 (en çok G06 67, G02 46) | aşağıda |
| `PERDE_KATMANI_BULUNAMADI` | 47 | 43 | perde katmanı yok/kat planı değil |
| `PERDE_KOLON_KATMANINDA_CIZGI_CIFTI` | 26 | 25 | bilgi |
| `PERDE_KIRIS_KATMANINDA_ETIKETLI` | 24 | 21 | §96 KN-1 ile işleniyor |
| `PERDE_HATCH_SINIRI_DESTEKLENMIYOR` | 22 | 3 (P013/P014/P104) | Fable: bunlar kesit çizimi taramaları; aday yapılmamalı |
| `KIRIS_PERDE_AYIRT_EDILEMEDI` | 6 (3 eleman × 2 yol) | 3 (G01/G13/P090) | rakip hipotez kuralı; aşağıda |

**`PERDE_BILESIK_SINIR_DESTEKLENMIYOR` örneklemi** (`perde_bilesik.py`, `acik_kontur.py`):
- **P062 (2):** 60×100 ve 100×60 cm dış, 14 cm cidarlı **içi boş kutu kesitler**; tek LWPOLYLINE, dış ve iç sınır
  sıfır genişlikli bir yarıkla birleştirilmiş (anahtar deliği). Basit poligon değil → reddedilmesi doğru; aynı
  paftadaki U şaftlarla aynı aile (ince cidarlı şaft; kolon da perde de denemez). Değişiklik gerekmez.
- **G16 (14):** kolon katmanlarında **açık** LWPOLYLINE'lar. İkisi 250 cm'lik tek doğru (2 köşe), biri 91×100 açık
  4 köşe: komşusuz, işaret/çizgi parçası. Kalan 11'i 4–27 köşeli, uçları aynı katmandaki BAŞKA parçalara değen
  zincir parçaları (uç boşluğu 63–475 cm): bir çekirdek/perde konturu birden çok açık parçayla çizilmiş. Motor yalnız
  tek kapalı düz konturu kabul ettiğinden bunlar **kaçırılan perde adayı olabilir** diye yazılmıştı.
  **Bu teşhis yanlıştı (§10.8):** parçalar kolon katmanına çizilmiş merdiven kesiti profilleridir (basamak ve eğik alt
  yüz çizgileri); açık zincir kuralı G16, G06 ve G02'de hiçbir kontur kapatmadı. 128 paftada (v72) yalnız P091'de
  (asansör detayındaki perde) ve G12'de (mimari kesit şeritleri, `e72e84c` ile elendi) kontur kapandı.
- Öneri (uygulanmadı, geometri değişikliği → sahip onayı): aynı düşey katmanda uçları sayısal toleransla (ölçeksiz,
  `temas_sayisal_toleransi`) birebir çakışan açık parçaları zincirleyip kapanan, basit, düz konturu §2'nin kol
  okumasından geçirmek; çatallanan/çakışan zincir BELIRSIZ kalır. 13 paftada önce/sonra + kendi sentetik
  testleriyle ölçülmeli.

**Kiriş/perde ayrımı:** `KIRIS_PERDE_AYIRT_EDILEMEDI` (G01, G13, P090; paftada bir bulgu) iki paralel yüzü perde
kalınlığında olan ve kolona dayanan kiriş adaylarını (G01'de 2 aday) güvenilir listeden belirsize alır, iki yorumu
da raporlar; Fable'ın ek düzeltmesi ağ kurtarmasını da kapattı. Ayırt etmek için tarama, etiket ya da kesit gibi ek
kanıt gerekir; GT olmadan değiştirilmedi. Sahte perde/kiriş yönünde ölçülmüş yeni bir kaçak bulunmadı. 5,994–5,999 oran
bandına dokunulmadı (sahip kararı bekliyor).

## 5. Görev 5 — performans

### 5.1 Nereye gidiyor (ölçüm, kod değişmeden)

- **`bbox.extents` asıl darboğaz değil.** Fable'ın 23–26 s'si cProfile altında (profil yükü ~3×). Profilsiz sayım
  (`bbox_say.py`, G02, çağıran satır × nesne türü): **236.702 çağrı, 10,8 s** (sarmalayıcılı toplam 86,4 s'nin %12'si).
  En büyük kalem `ortak_sinir_kutusu`'nun İLK hesapları (98.023 çağrı / 5,7 s; TEXT 42.417, ARC 32.780, CIRCLE
  13.951): nesne başına zaten bir kez hesaplanıyor. Yinelenen iş küçük: `aks._yerel_sinir` kendi önbelleği
  (18.881 / 0,65 s), `cizim_kume._kutu_al` ortak tablo olmadan (48.504 / 1,0 s), blok tanımı kutuları (13 / 1,5 s).
  TEXT kutuları `kiris`/`kat`'ta `fast=False` ile ayrı değer verir; paylaşılamaz. Kazanılabilecek en çok ~1–2 s
  (%1–2) → bu oturumda değiştirilmedi; bölge belgesi ve kümeleme kopyası da bu yüzden ertelendi.
- **Tek plan yolunun "2017 MB"ı çoğunlukla ölçüm aracı.** P014 `kapsam_onayli` aşama ölçümü (`asama_olc.py`):
  motor tepe RSS **657 MB**, 27,6 s (ilk deneme birim kapısında 4,3 s'de durup etiket ölçeği onayıyla belge yeniden
  okunuyor). 1,9–2,0 GB'ın kalanı ölçüm betiğinin raporu (193 MB JSON) dizgiye çevirip iki kez kopyalamasından.
  Rapor JSON'unun 60 MB'ı tek alan: `kiris_adaylari[].kanitlar.kaynak_etiket.ikinci_asama.yakinlik_diagnostigi`
  (3.176 aday × ~19 kB, `kiris.py` "DENEYSEL_YAKINLIK_DIAGNOSTIGI"); CLI `to_json()` aynı bedeli öder.
  Ürün çıktısı değişikliği olduğundan dokunulmadı (sahip kararı, §8).
- **Tek plan sıcak noktası:** P014 profili: `kirisleri_isle` 31 s'nin ~20 s'si
  `_eslestirme_ayri_kiris_etiketi_olan_parcalar` → iç işlev `local_peer_groups` (62.632 çağrı / 19,7 s); işlev her
  çağrıda aynı parça için en çok 4 kez hesaplanıyordu.
- **Kayıt sonrası doğrulama:** `guvenli_kaydet` geçici dosyaya yazar, `ezdxf.readfile` ile tam yükler, sonra
  yedekleyip `os.replace` eder. G02 profilinde (cProfile şişmesiyle) çıktı başına yazma ~15 s + tam okuma ~20 s;
  aks çıktısı istenirse iki kez.
  Brif gereği **korundu**. Araştırılan güvenli seçenekler (uygulanmadı): (a) doğrulamayı alt süreçte koşup ana
  süreçte rapor hazırlığıyla örtüştürmek (başarı bildirimi doğrulama bitince; kazanç rapor hazırlığı kadar, G02'de
  birkaç s); (b) kaynak geometri tablosunu kayıttan önce bırakmak (zaten yapılıyor: `kaynak_geometrisini_kapat`);
  (c) Fable'ın yapısal doğrulaması (`deney/kayit-dogrulama` `3c09b0e`: G02 −4,8 s, −200 MB) tam yüklemeden
  vazgeçtiği için REDDEDİLDİ.

### 5.2 Uygulanan: kiriş eşleştirmede eş parça önbelleği (`deney/opus-performans`)

`_eslestirme_bridge_gaps` parça listesini (`groups`) ve orta nokta ızgarasını bir kez kurar; köprüleme boyunca
ikisi de değişmez (yalnız ayrık küme birleşimleri yapılır). `local_peer_groups(i)` yalnız bu ikisine ve parçanın
kendisine bağlı → ızgara kurulurken sıfırlanan `durum.peer_groups_cache` ile parça başına bir kez hesaplanıyor.
Davranış değişikliği yok; kanıt:
- Kiriş altın kayıtları (`tools.kiris_altin_kayit`, kayıtlar bu makinede `becace5` ile yeniden yazıldı):
  3.000 rastgele + 17 hedefli + 400 büyük sahne (işlev ve tüm motor), **fark 0**; iptal yoklama sayıları dahil.
  Not: depodaki `tools/kiris_altin_kayit*.sha256` güncel motorla 1.157/3.000 farklı (`becace5`'te de) — kayıt eski
  koddan; güncellenmedi.
- Tam takım **5563 passed / 3 xfailed** (276 s; `becace5` ile aynı).
- Rapor eşitliği: 11/11 paftada tam rapor aynı. Süre: **tek plan yolunda P014 −%18, P013 −%24** (3/3 tur); cm
  zorlanmış tam yolda fark yok; motor tepe belleği aynı (§6).

## 6. Görev 6 — doğrulama

**Testler** (`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q`, her dalın kendi ağacında):

| Ağaç | Sonuç | Süre |
|---|---|---|
| `bc6ecd6` (Fable köşe) | 5561 passed / 3 xfailed | 277,9 s |
| `becace5` (motor dalı) | 5563 passed / 4 deselected / 3 xfailed | 283,3 s |
| `88e86fb` (L deneyi) | 5612 passed / 4 deselected / 3 xfailed | 291,1 s |
| `deney/opus-performans` | 5563 passed / 4 deselected / 3 xfailed | 276,1 s |

Mutantlar (`python -m tools.mutasyon_kos --sadece …`): Q17–Q22 (köşe) 6/6, Q23–Q26 (L) 4/4 yakalandı.

**Kaynak SHA:** v67 ve v68 128/128 kaynak değişmedi; `prob.py` koşularında (l_v67/l_v68, 27 pafta) ve rapor eşitliği
koşularında her paftada önce = sonra.

**Rapor eşitliği (v67 = `becace5` ↔ `deney/opus-performans` `3f6ba87`; `olc11.sh`, cm zorlanmış tam yol, tek
tek):** 11 referans paftada (G01, G02, G04, G06, G16, P001, P013, P047, P073, P091, P105) tam rapor SHA'sı
**11/11 aynı**, kaynak SHA önce = sonra 11/11. Bu yolda süre farkı gürültü düzeyinde (G02 65,8 → 66,2 s, G04 77,1 →
76,9 s): önbelleğin vurduğu iş cm zorlanmış tam yolda küçük, tek plan yolunda büyük (aşağıda).

**Süre ve tepe bellek, gerçek AutoCAD DWG, dönüşümlü 3 tur** (`donusumlu_olc.sh`: her turda eski, sonra yeni;
tek süreç, `/usr/bin/time -l`; analiz süresi ortalaması ve tur aralığı; tepe RSS süreç ağacının en büyüğü, ölçüm
betiğinin rapor dizgisi kopyaları dahil). cm zorlanmış tam yol; 18/18 çiftte rapor SHA aynı:

| Pafta (DWG boyutu) | Eski s | Yeni s | Eski RSS MB | Yeni RSS MB |
|---|---|---|---|---|
| P047 (0,1 MB, küçük) | 0,6 (0,6–0,6) | 0,6 (0,6–0,6) | 210 | 210 |
| P014 (1,2 MB) | 68,7 (68,1–69,3) | 68,5 (68,2–69,1) | 435–437 | 434–435 |
| P001 (2,1 MB, orta) | 1,5 (1,4–1,5) | 1,5 (1,4–1,5) | 222–223 | 222–223 |
| G02 (8,3 MB) | 65,7 (65,6–65,9) | 66,1 (66,0–66,3) | 2.471–2.473 | 1.963–1.967 |
| G06 (12,9 MB, büyük) | 62,2 (62,2–62,3) | 62,1 (62,0–62,3) | 1.369–1.370 | 1.370–1.371 |
| G04 (25,6 MB, en büyük) | 76,9 (76,8–77,1) | 76,8 (76,7–76,9) | 1.771–1.773 | 1.772–1.773 |

- cm zorlanmış tam yolda **kazanç yok** (farklar tur aralığı içinde). G02'de yeni motor 3 turda +0,4 s; ayrı bir
  dönüşümlü ölçümde (`rss_ayir.py`, 2 tur) tersine −1,1 s: gürültü düzeyinde.
- **G02 RSS farkı motorun değil:** `rss_ayir.py` ile motorun kendi tepe belleği (analiz sonunda `RUSAGE_SELF`)
  iki motorda **1.631 / 1.632 MB**, DWG yan süreci ~737 MB. 2.471 ↔ 1.965 MB farkı ölçüm betiğinin 200 MB'lık rapor
  dizgisini kopyaladığı adımda çıkıyor; nedeni doğrulanmadı (bellek parçalanması olası). **Bellek kazancı iddia
  edilmiyor.**

**Tek plan yolu (`kapsam_onayli`, birim kapısı durunca etiket ölçeği onayıyla; `prob.py --tek-plan`), dönüşümlü 3
tur, 6/6 çiftte rapor SHA aynı, kaynak SHA aynı:**

| Pafta | Eski s | Yeni s | Fark | Tepe RSS (eski/yeni) |
|---|---|---|---|---|
| P014 | 23,8 (23,7–23,8) | 19,6 (19,5–19,6) | **−4,2 s (−%18)** | 2.016–2.018 / 2.016–2.019 MB |
| P013 | 17,4 (17,4–17,5) | 13,3 (13,2–13,4) | **−4,2 s (−%24)** | 1.284–1.285 / 1.282–1.283 MB |

**İptal yolu:** önbellek iptal yoklamalarına dokunmuyor; altın kayıtlar iptal yoklama sayısını da karşılaştırıyor
(3.417 girdide fark 0), bu yüzden iptal davranışı aynı. Ayrıca süre ölçülmedi.

Ölçüm ortamı: macOS arm64, 11 çekirdek, 18 GB; masaüstü açık (Finder/WindowServer yükü vardı), ölçümler sırayla,
başka ağır koşu yokken. Ham tablolar `dogrulama/opus_motor_20261215/perf_o11.tsv`, `perf_donusumlu.tsv`,
`perf_tek_plan.tsv`.

## 7. 128 pafta karşılaştırmaları

Sürücü `dogrulama/rc_20261210/surucu.py <ağaç> <çıktı> --paralel 4`; karşılaştırma `dogrulama/araclar/tam_kars.py`
(kaydın tamamı). Her koşuda kaynak SHA önce = sonra (128/128), hata 0.

| Koşu | Ağaç | Süre | ↔ | Sonuç |
|---|---|---|---|---|
| **v67** `sonuclar_v67_opus_kose.jsonl` | `becace5` (motor dalı) | 960 s | v66 | **128/128 aynı** |
| | | | v65 | yalnız Fable'ın 9 köşe paftası (§1) |
| **v68** `sonuclar_v68_opus_lkolon.jsonl` | `88e86fb` (L deneyi) | 941 s | v67 | 25 pafta farklı, hepsi dikey sınıf; aşağıda |

**v68 ↔ v67, eleman eleman:**
- 22 pafta (P074–P089, P091, P093, P094, P096, P097, P103): 67 eleman BELIRSIZ → PERDE_ADAYI, tam rapor
  karşılaştırmasıyla (`l_v67/` ↔ `l_v68/`, `dikey_fark.py`) sayı ve eleman olarak beklenen liste (§2).
- P091 küme onaylı yol: 1 eleman BELIRSIZ → PERDE_ADAYI; aynı paftanın aday birimli yolundaki 3 değişiklikten
  kümenin içine düşeni olmalı (küme yolu tek tek raporlanmadı, eleman düzeyinde doğrulanmadı).
- **Önceden beklenmeyen üç pafta** (Fable'ın listesinde yoktu; tam raporlarla incelendi):
  - G09 (kapsam dışı ülke, m): 2 U kontur → PERDE_ADAYI: kollar 25×225, 25×222, 25×222 cm (oran 8,9; kesitin
    tamamı perde kolu): 225×222 cm, 25 cm cidarlı asansör/merdiven çekirdeği biçimi. Ayrıca 8 T kontur (25×135 +
    25×50 cm, yanında kolon etiketi): sınıf BELIRSIZ kaldı, yalnız gerekçe "ek kanıt gerekli" oldu.
  - G06 (cm, otomatik yol): 36 L kontur kollarına ayrıldı; **32'si BELIRSIZ → PERDE_ADAYI**: kollar
    30×285 + 30×125 cm (pay 0,75) ve 30×365 + 30×125 cm (pay 0,79) — P093 ailesinin aynı dönüşlü perdeleri
    (aynı proje; yanlarındaki etiketler perde etiketi biçiminde, yalnız referans). Kalan 4'ü PERDE_ADAYI
    okunmasına karşın mevcut **yerel mimari plan bağlamı** kuralıyla BELIRSIZ kaldı (`mimari_baglam_oncesi_sinif`
    = PERDE_ADAYI, `baglam_durumu` = YEREL_MIMARI_PLAN): güvenlik kuralı kol okumasından sonra da çalışıyor.
  - G02 (cm, aday birimli yol): 8 L kontur BELIRSIZ → PERDE_ADAYI, aynı iki ölçü (30×285 + 30×125, 30×365 + 30×125
    cm). G02, G06 ve P093 aynı ailenin paftaları: üç paftadaki 44 değişiklik aynı iki dönüşlü perde tipidir.
  - Bu üç pafta + G09 için duyarlılık (`l_duyarlilik.py`, 72 düz kontur): kayma payı 0,005–0,02 ve alan payı eşiği
    0,3–0,7 aralığında sınıf değişmiyor. **Kayma payı 0,05'te** G09'un (kapsam dışı) %1'de ölçülemeyen 26 konturundan
    13'ü ölçülebilir olup 9'u KOLON'a geçiyor: yani pay 0,02'nin üstüne çıkarılırsa eğik/kaymış konturlar da sınıf
    almaya başlar; 0,01 bu paftalarda kararlı bandın içinde.

**Bağımsız TR holdout (T04–T15):** v68'de hiçbiri değişmedi. Bu bir doğruluk ölçümü değildir (GT yok); yalnız
L kuralının bu paftalarda hiçbir sınıfı oynatmadığını gösterir. Eşikler bu paftalara bakılarak ayarlanmadı.

## 8. Sahip kararı bekleyenler

**Durum (ikinci oturum sonu):** 1. madde onaylandı ve birleşti (§10.1). 2. ve 3. madde onaylandı, ayrı deney dallarında uygulandı ve ölçüldü; birleştirme kararı §10.10'da. 5. madde çözüldü (rapor şeması 2.0, §10.4). 6. madde onaylandı ve korunuyor (§10.5). Yeni kararlar §10.10'dadır.

1. **L/T/U eşikleri** (`KOL_SAPMA_PAYI = 0,01`, `KOLLU_PERDE_ALAN_PAYI = 0,5`): kalıcılaştırma ve
   `deney/opus-l-kolon`'un motor dalına birleştirilmesi. Kanıt: §2 duyarlılık (geliştirme paftaları) + v68.
   Bağımsız doğrulama için L/T/U kesitli, GT'li bir TR/AB kat planı gerekiyor.
2. **Ölçek kapısı önerileri (A)/(B)** (§3): birim kapısı değişikliği; uygulanırsa 128 pafta + ölçek risk denetimi.
3. **Açık zincir perde konturu** (§4): geometri değişikliği; uygulanırsa 14 paftada önce/sonra.
4. **Köşe kuralında kolon temasının gevşekliği** (§1): bilerek değiştirilmedi (10 doğru kabul kaybı).
5. **`yakinlik_diagnostigi` rapor şişmesi** (§5): tek plan yolunda rapor JSON'unun üçte biri; ürün çıktısı
   değişikliği olduğundan dokunulmadı.
6. **Kayıt sonrası doğrulama** (§5): tam `ezdxf.readfile` korunuyor; alternatifler yalnız araştırıldı.
7. Fable'dan devreden ve bu oturumda da dokunulmayanlar: 5,994–5,999 oran bandı; KN-3/KN-4; `bbox` dışı
   tolerans haritası.

## 9. Yapılmayanlar / sınırlar

- Push, uzak merge, release YOK. Codex'in dallarına dokunulmadı.
- Hiçbir GT'siz doğruluk yüzdesi yazılmadı; geliştirme paftalarındaki tutarlılık bağımsız doğrulama değildir.
- Gerçek Windows/Linux masaüstünde ölçüm yapılmadı (yalnız macOS arm64).

## 10. İkinci oturum: sahibin onayladığı dokuz görev (2026-12-15)

Sahip bu raporu okuyup dokuz işi onayladı: L/T/U dalını iki eşikle motor dalına birleştirme, performans dalını birleştirme, ölçek kapısı önerilerini ayrı deney dallarında deneme, açık kontur parçalarından kapalı perde geometrisi, 60 MB'lık yakınlık teşhis alanı, 1.157 altın kayıt farkının açıklanması, kayıt sonrası tam DXF doğrulamasının korunması, v69 ile 128 pafta + bütün testler, gerçek DWG'de üç tekrarlı performans ölçümü. Bütün commit'ler yereldir. Push, uzak merge ve release yapılmadı. Codex'in dallarına ve ağaçlarına dokunulmadı.

### 10.0 Dallar

| Dal | Uç | İçerik |
|---|---|---|
| `duzeltme/beta3-motor` | `e94621e` | `945f3d4` L/T/U merge (`88e86fb`) → `096c731` eşiklerin belgesi → `680735a` performans merge (`3f6ba87`) → `548ae32` altın kayıtlar + test → `e94621e` yakınlık merge (`6172678`) |
| `deney/opus-olcek-a-baslik` | `0213f5d` | `3956919` (A) iki ölçek yazan başlık öneriyi durdurur → `f3c14fc` durma iletisi asıl nedeni söyler → `0213f5d` mutasyon listesi |
| `deney/opus-olcek-b-kollu` | `bec8184` | (B) L/T/U kolları çapraz temsil denetimine girer |
| `deney/opus-acik-zincir` | `e72e84c` | `bb8a658` açık parçalardan kapalı kesit (kolon adımı 2d) → `e72e84c` kesit/görünüşe giren zincir aday olmaz |

Güvenli etiketler (`guvenli/v65-yuvarlak-kolon`, `guvenli/v67-kose`) yerinde duruyor. Yeni yerel etiket: `guvenli/v69-birlesik` = `e94621e` (birleşik motorun kod ucu).

### 10.1 Görev 1: L/T/U kesitler motor dalında (`945f3d4`, `096c731`)

`deney/opus-l-kolon` (`88e86fb`) çakışmasız birleşti. İki eşik kodda, `docs/esik_haritasi.md` §7'de ve `tools/esik_haritasi.py`'de "geometrik sınıflama sınırı (yönetmelik değeri değil)" olarak belgelendi. Rapordaki anahtarın adı `deneysel_esikler` iken `geometrik_siniflandirma_esikleri` oldu.

Matematiksel gerekçe:
- **`KOL_SAPMA_PAYI = 0,01`:** Bir köşe, ortak kenar doğrusuna en çok t·0,01 kaydırılabilir. Burada t = 2A/P konturun kalınlık ölçeğidir: ince şeritte kalınlıkla yarısı arasında, karede kenarın yarısıdır. Pay kontura göreli olduğu için çizim biriminden ve konumdan bağımsızdır. Ölçülen kayma s, her kol ölçüsünü ±2s belirsizleştirir. Her karşılaştırma bu aralığın sınıfa **karşı** olan ucunda yapılır, böylece kayma bir sınıf üretemez, yalnız geri tutabilir.
- **`KOLLU_PERDE_ALAN_PAYI = 0,5`:** Perde oranını kesin sağlayan kolların birleşim alanı kesit alanının yarısını **aşarsa** kontur perde adayıdır; çakışan köşe bir kez sayılır. Bu bir çoğunluk tanımıdır. Ölçülen paftalarda bu pay ya 0 ya da ≥ 0,75 çıktı; (0; 0,75) aralığındaki her sınır aynı sınıfları verir. Duyarlılık: kayma payı 0,005–0,02 ve alan payı 0,3–0,7 hiçbir sınıfı değiştirmedi. Bu bir bağımsız doğrulama değildir; L/T/U kesitli, GT'si olan bir pafta yok.

### 10.2 Görev 2: performans dalı birleşti (`680735a`)

Kiriş eşleştirmede eş parça önbelleği (`3f6ba87`), bölüm 5.2'deki ölçümlerle birleşti. Sonuca etkisi sıfırdır: altın kayıtlarda 3.000 + 17 + 400 girdide fark 0, 11 paftada tam rapor aynı. Bu merge'den sonra tam takım **5612 passed / 4 deselected / 3 xfailed** (295,7 s) verdi. Üç turlu gerçek DWG ölçümü §10.9'da.

### 10.3 Görev 6: 1.157 altın kayıt farkının açıklaması (`548ae32`)

Depodaki `tools/kiris_altin_kayit*.sha256` kayıtları, kaydı yazan `d76960a` ile bu makinede **bit bit** yeniden üretildi; platform kayması yok. Farkın kaynağını bulmak için `d76960a..becace5` arası doğrusal ata zinciri (132 adım, 61 farklı motor ağacı) kayıt aracının aynı sürümüyle koşturuldu.

**Ana kayıt (3.000 girdi):** 1.157 farkın **tamamı tek commit'ten** gelir: `682f08a` (2026-12-12, Astra K1 "kiriş yüz eşleştirmesini simetrik yap, kapsayıcı izdüşüm sınırlarını kararlı yap"). Bu commit Beta 2'ye `a6794cc`/`b959355` ile girmişti.

| Girdi | Ne değişti |
|---|---|
| 858 | aynı çiftler ve kaynaklar; eksen koordinatı farkı > 1e-9: 3.890 eksenin 1.405'i değişti, 513 eksenin yönü döndü (461 girdide), uzunluk −0,119…+0,097 cm (500 eksen), yanal kayma medyanı 1e-6, en çok 0,73 cm, açı en çok 0,198° (paralel olmayan yüzlerde açıortay) |
| 142 | ≤ 9,3e-8 cm (yuvarlama) |
| 107 | yalnız `remaining` (eşleşmeyen parça listesi) içeriği; sayısı aynı |
| 1 | `remaining` + `olcum` |
| 1 | yalnız iptal yoklama sayısı (8 → 7) |
| 21 | bir eksen eksik |
| 12 | fazla eksen (11 girdide +1, birinde +2) |
| 15 | sayı aynı, kaynaklar farklı |

**Neden doğru yön (kanıt):** Eşleştirme sonucunun girdi sırasına ve çizgi yönüne bağlı olmaması gerekir: aynı çizimin parçaları dosyada başka sırada ya da ters yönde kayıtlı olabilir. Çiftleri değişen 48 girdinin her biri 36 dönüşümle (6 sıra × 6 uç çevirme kümesi) koşturuldu. Eski motor 48 girdinin 35'inde sıraya/yöne bağlıydı (eksen azalan 21 girdinin 20'si, artan 12'nin 10'u, kaynağı değişen 15'in 5'i). Yeni motor **0/48** girdide bağlı. Kalan 13 girdinin 10'u eğik parça (taban oranı %31), 9'u çerçeve içerir.

**Büyük kayıt (400):** `682f08a` 200 eşleştirme özetini ve 169 motor özetini değiştirdi. Büyük sahnede eşleştirme farkı: 94 girdide yalnız koordinat, 31'inde başka kaynaklar, eksen sayısı 53 girdide −1, 13'ünde −2, 2'sinde −3, 1'inde −4, 5'inde +1, 1'inde +2. Motor yolunda aks, geometri ve kolon merkezi mesafeleri değişti. `e727b14` (2026-12-13, Codex X3) 200 motor özetinin hepsini yalnız yeni alan `kontur_temas_kapsami: "KOLON_ROLU"` ve uzayan `kontur_temas_semantigi` cümlesiyle değiştirdi; eşleştirme aynı kaldı. **Ek kayıt (17):** fark 0.

Kayıtlar ancak bu açıklamadan sonra `680735a` motoruyla yeniden üretildi ve `548ae32` ile commit edildi. Yeni kayıtlar, `becace5` ile ayrıca yazılan kayıtlarla aynıdır. Bundan sonra kaymanın fark edilmemesi olmasın diye `testler/test_kiris_altin_kayit.py` eklendi: üç kayıt, kayıt platformunda (macOS arm64) her tam takımda karşılaştırılır.

### 10.4 Görev 5: 60 MB yakınlık teşhisi (`6172678` → `e94621e`, rapor şeması 2.0)

**Kök neden:** `kiris._ikinci_asama_etiket_kaniti` bir etiketin n adayının her birine öbür n−1 adayın tam kopyasını (`diger_degerlendirilen_adaylar`) yazıyordu. Bu, etiket başına O(n²) kayıt demektir. P014 tek plan yolunda teşhis alanı 94,2 MB sıkıştırılmış JSON'un 58,9 MB'ıydı. Bunun 54,2 MB'ı (%92) bu listeden geliyordu: 34 etiket, 3.176 giriş, giriş başına yaklaşık 97 öğe, toplam 296.840 alt kayıt. P013'te 18,3 MB'ın 16,1 MB'ı aynı listedeydi (85.550 alt kayıt). Otomatik yolda (G02/G06) liste boştur; bölge çapındaki karşılaştırma yalnız tek plan yolunda yapılır.

**Çözüm (O(n²) → O(n), bilgi kaybı yok):** Her girişe etiketin raporundaki sıra numarası `etiket_sira_no` ve `diger_degerlendirilen_aday_sayisi = n−1` yazılır. Liste, `etiket_sira_no` ile gruplanarak **birebir aynı üyelerle** geri kurulur. Eski liste motorun iç aday sırasını izliyordu, yeni kurulum rapor sırasını izler; üyeler aynıdır. `govde_zarfi_kesisen_aday_sayisi` ve `alternatif_aday_kaynak_line_handlelari` (karar kanıtı) aynen duruyor. Alan Beta 1'den beri yayında olduğu için şema **2.0** oldu (kaldırılan alan = MAJOR). `docs/rapor_semasi_2.0.json` eklendi, şema testi önceki şemaları da denetliyor.

| Pafta (tek plan) | Rapor | Analiz tepe RSS | JSON ile tepe | Süre |
|---|---|---|---|---|
| P014 | 193,2 → 78,5 MB | 669 → 590 MB | 1.060 → 697 MB | 20,95 → 19,79 s |
| P013 | 105,3 → 71,2 MB | 521 → 497 MB | 725 → 624 MB | 13,82 → 13,68 s |

Raporun geri kalanı bayt bayt aynı. Geri kurulan liste içeriği 3.176/3.176 ve 1.475/1.475 eşleşti, kaynak SHA değişmedi (`yakinlik_kars.py`). Üç turlu ölçüm §10.9'da.

### 10.5 Görev 7: kayıt sonrası tam DXF doğrulaması korundu

`duzelt.guvenli_kaydet` çıktıyı geçici dosyaya yazar, `ezdxf.readfile` ile **tamamen yeniden okur** ve ancak okuma başarılıysa `os.replace` ile hedefe koyar. Dosya `b959355` (Beta 2) ile `e94621e` arasında değişmedi (`git diff` boş). Bu doğrulamanın süre maliyeti (kayıt sonrası ikinci okuma, mimari denetimde toplam sürenin yaklaşık %14'ü) bilerek ödeniyor.

### 10.6 Görev 8: v69 ve bütün testler

- **v69** (`e94621e`, `sonuclar_v69_opus_birlesik.jsonl`, 4 paralel, 947 s): **v68 ile 128/128 aynı**. Kaynak dosyalardan değişen olmadı, hata yok. Bu beklenen sonuçtur: önbellek sonucu değiştirmez, yakınlık değişikliği sürücü kaydının tutmadığı bir teşhis alanındadır, L/T/U etkisi zaten v68'de ölçülmüştü (25 pafta, hepsi açıklandı).
- **Tam takım** (`e94621e`): **5615 passed / 4 deselected / 3 xfailed** (308 s). Yeni üç test altın kayıt testleridir.

### 10.7 Görev 3: ölçek kapısı önerileri (ayrı deney dalları)

Hedef sorun §3'teki P093/P094/P103 ailesidir. Bu paftaların başlığı "… KOLON APLİKASYON PLANI (1/50, 1/25)" der. Kolon kesitleri 1/50 ızgara üstünde yerinde iki kat büyütülmüş çizilmiştir. LINE yedeği bu büyütülmüş kesitleri okuyup bütün pafta için 1/25 önerir; 1/50 perdeler de yarım boyda okunur. Kapı yanlış ölçeği durduramıyordu.

**(A) `deney/opus-olcek-a-baslik` `3956919`: iki ölçek yazan başlık öneriyi durdurur.**
- Kural: Başlıklar plan bölgelerinin kullandığı okuma ile bulunur (`plan_bolge._basliklar`: medyan yazı yüksekliğinin ≥ 1,2 katı, ≤ 90 karakter, çizim türü ya da PLAN sözcüğü taşır, not değildir). Bir başlık etiket kuralının sayfa ölçeklerinden (1/20, 1/25, 1/50, 1/75, 1/100, 1/200) **iki ya da daha fazlasını** yazıyorsa, etiketlerden okunan öneri `CELISKILI` olur. Neden kodu `COKLU_OLCEK_BASLIGI`'dır; başlık ve geri tutulan ölçek rapora yazılır.
- Gerekçe: Bir çizimin kendi başlığı onun karma ölçekli olduğunu söylüyorsa, etiketlerden okunan **tek** bir ölçek, etiketler hangi ölçeği desteklerse desteklesin, bütün paftanın ölçeği olamaz. Kural yalnız durdurur: başlıktan asla ölçek okunmaz, eşik yoktur, sayı bir sayım değildir (≥ 2 farklı ölçek = karma). Bölge bulucu yalnız kolon katmanını okuduğu için kural orada kapalıdır (`coklu_olcek_basligi=False`), bölgeler değişmez.
- Ölçek yazısı deseni sınırlarla korunur. "11:50", "1/50.5", "1/1/50" sayılmaz. Boşluksuz "1/20,1/50" ondalık sayı gibi okunur ve sayılmaz; o durumda kural durdurmaz, eski davranış korunur.
- Testler: `test_olcek_coklu_baslik.py` (14 test; `0213f5d`'de 17). Tam takım **5630 passed / 4 deselected / 3 xfailed**. Sentetik aileler (`olcek_ab/`): `scale_audit` 450/450 ve `mixed_scale_audit` 500/500 eski ile aynı (fark 0).

**v70 (A `3956919`, `sonuclar_v70_opus_olcek_a.jsonl`, 4 paralel, 963 s): v69'a göre 6 pafta farklı.** Kaynak dosyalardan değişen olmadı, hata yok. Her farkın açıklaması:
- **P032, P058, P067, P094, P103:** hepsi "… KOLON APLİKASYON PLANI (1/50, 1/25)" başlıklı kolon aplikasyon paftaları. v69'da bütün pafta için 1/25 öneriliyordu (kolon detay katmanı, 13–74 eşleşme), v70'te öneri durdu. Bu paftalarda plan ızgarası 1/50, kesitler 1/25'tir. Tek bir 1/25 ölçeği plan konumlarını ve perdeleri yarı boyda okuturdu, yani durma **doğru**. İleti ayrıca paftanın aplikasyon paftası olduğunu söylüyor (mevcut pafta türü ipucu).
- **G01:** v69'daki bütün pafta önerisi (1:1 cm, 107 eşleşme) geometriyle uyumluydu: geometri cm'yi destekliyor. (A) bunu da durdurdu, çünkü G01'de üç başlık "1/25 ve 1/50" yazıyor (karma pafta). Bu **doğru bir önerinin kaybıdır**. Kullanıcıya geometrik birim önerisi ("Ölçülen geometri 'cm' birimini gösteriyor") kalıyor. "Yanlış ölçek önermek öneri vermemekten ciddidir" ilkesine göre kabul edilebilir bir bedel, ama bedel olarak yazılır. G01 çok planlı olduğu için Beta 3 kapsamının (tek kalıp planı) zaten dışında.
- **Küme önerileri:**
  - Bütün pafta önerisi yoksa motor (eskiden beri, §70) küme önerilerini yalnız bilgi olarak listeler; durma kalır. Altı paftada küme önerisi çıktı: aplikasyon paftalarında 1/25 (5–24 eşleşme), G01'de 1:1 cm.
  - Sürücü, en güçlü kümeyi seçip ölçeğini onaylayan kullanıcıyı taklit eder. Bu yolda P032 13, P094 26, P103 6 kolon verdi; G01 34 kolon ve 50 kiriş verdi; P058 ve P067'de bölgede öneri çıkmadı.
  - P094'te bu küme kolon aplikasyon planının kendisidir. Başlık kutunun hemen altında kaldığı için kümeyle ilişkilendirilmemiş. Bu yüzden **küme düzeyinde 1/25 bilgisi hâlâ yanlış ölçek taşıyor**.
  - Bunu kapatmak, başlığı kümeye bağlayan bir yakınlık kuralı ister. Bu yeni bir geometrik eşik olduğu için sahip kararına bırakıldı ve yapılmadı.
- **Bulunan kusur ve düzeltme (`f3c14fc`):**
  - G01'de öneri başlık yüzünden durunca ileti şunu diyordu: "blok içine yazılmış 5 kesit etiketi var … bu yüzden etiketlerden ölçek önerilemedi". Bu yanlış bir nedendi: model uzayındaki etiketler bir ölçek vermişti.
  - Artık ileti başlıkların ölçeklerini söylüyor ("… birden çok çizim ölçeği yazıyor (1/25-1/50) …"). Blok etiket sayısı kayıtta kalıyor, ama neden cümlesi eklenmiyor. Birçok başlığın tekrarladığı ölçek çifti bir kez yazılıyor; bu, bulgu iletisinde de geçerli.
  - Yalnız ileti metni değişti; tespit değişmedi. Altı paftada ileti yeniden okundu (`olcek_ab/durma_iletisi.py`), kaynak SHA değişmedi.
  - Testler: üç yeni test; önce yanlış neden yeniden üretildi. Mutasyon N03 yeni satıra güncellendi, N05 eklendi; ikisi de öldürülüyor (`0213f5d`).
  - Tam takım: `f3c14fc`'de 5633 passed / 1 failed (eskimiş mutasyon girdisi). `0213f5d`'de **5634 passed / 4 deselected / 3 xfailed**.

**(B) `deney/opus-olcek-b-kollu` `bec8184`: L/T/U kolları çapraz temsil denetimine girer.**
- Kural: Dikdörtgen olmayan kapalı düz kontur, düşey sınıflamanın kol okumasıyla (`ortogonal_kollar`) kollarına ayrılır. Her kol kendi kesitiyle (uzunluk, kalınlık) ve **konturun tek kutusuyla** bir şekil olur; böylece bir kontur tek konumda bir kez sayılır. Perde etiketi ("SZ19 30/285") adını taşıdığı kola uyar.
- Bu şekiller **asla ölçek önermez**, yalnız `_capraz_temsil_celiskisi`'ndeki "öbür temsil" sayımına eklenir. İkinci bir standart ölçeğin öneriyi `CELISKILI` yapması için yine `MIN_ESLESME` (5) konum gerekir. Yeni ya da değişen eşik yoktur.
- Testler: `test_olcek_kollu_rakip.py` (6 test; 5 L perde çelişki üretir, 4 L perde üretmez, aynı ölçekte değişiklik yok, tek başına öneri yok). Sentetik aileler 450/450 ve 500/500, fark 0. Tam takım (`bec8184`): **5621 passed / 4 deselected / 3 xfailed**.
- P094/P103 ön ölçümü (analiz çıktısı DXF'i, B kodu): her paftada 8 kol şekli var ama 1/50'de yalnız **2 konumda** etiket eşleşmesi kuruluyor. Bu sayı 5'in altında kaldığı için (B) bu paftalarda **tetiklenmez**. Eşiği düşürmek paftaya göre ayar olurdu, yapılmadı.

**v71 (B `bec8184`, `sonuclar_v71_opus_olcek_b.jsonl`, 4 paralel, 948 s): v69 ile 128/128 aynı.** Kaynak dosyalardan değişen olmadı, hata yok. Ön ölçümün öngördüğü sonuç budur: gerçek paftalarda L/T/U kolları rakip ölçekte en çok 2 konumda eşleşiyor ve 5'e ulaşmıyor. (B) bugünkü derlemde hiçbir kararı değiştirmiyor. Faydası yalnız sentetik ailelerde ve kendi testlerinde görülüyor; gerçek paftada ne faydası ne zararı ölçülebildi. Süre etkisi ihmal edilebilir: duvar saati 948 s, v69'da 947 s.

### 10.8 Görev 4: açık parçalardan kapalı kesit (`deney/opus-acik-zincir` `bb8a658`)

**Önce bir düzeltme (§4'teki G16 teşhisi yanlıştı).** G16'daki 14 açık parçanın 11'ini "bir çekirdek/perde konturunun parçaları" diye yazmıştım. Yeniden inceleyince öyle olmadıkları anlaşıldı. Bunlar kolon katmanına çizilmiş **merdiven kesiti** profilleridir:
- 15 ve 27 köşeli basamak çizgileri (rıht 17,77, basamak 27 birim; biri dört kat küçük ölçekte);
- eğik alt yüz (döşeme altı) çizgileri.

İki 250 birimlik düz parçanın (25 aralıklı) ve 91×100 açık U'nun uçlarına hiçbir şey değmiyor. G02/G06'daki 4 köşeli açık U'lar ise uzun bir duvar yüzü çizgisine kolon çıkıntısıdır. Uçlarında hem duvar yüzü hem kısa bir bağlantı çizgisi biter (bir dallanma). Bu parçaların kolon mu, duvar mı olduğu topolojiden çıkarılamaz.

**Kural** (`kolon._acik_parca_zincirleri`, kolon motoru adım 2d; saf topoloji `geometri.acik_parca_zincirleri`):
1. **Parçalar:** seçili kolon katmanlarındaki bütün LINE'lar ve adım 1'in kendisinin kapatamadığı (uç aralığı > `tol_uc`) açık LWPOLYLINE'lar. Bir eklemde biten her rol parçası sayılır, böylece eklemde biten bir çizgi dallanma olur.
2. **Uç birleşmesi:** İki uç ancak her koordinatı `temas_sayisal_toleransi` (koordinat ölçeğinin 32 ULP'si, en az 1e-12) içinde çakışıyorsa aynı düğümdür. Bu yalnız kayan nokta yuvarlamasıdır, çizim boşluğu değildir: 1 mm açık bırakılmış uç birleşmez, motorun LINE döngüleriyle aynı tutum. Bir düğüme toleransın dışında ama 2×tolerans içinde kalan ya da iki düğüme yakın uç belirsizdir.
3. **Tek kontur koşulu (matematik):** Bağlı bir parça grubunda **her düğümün derecesi tam 2** ise grup tek bir çevrimdir. Bağlı ve 2-düzenli bir graf bir çevrimdir, dolayısıyla kontur **tektir**: hangi parçanın hangisine bağlandığı tartışmasız olur. Derecesi 1 olan düğüm (sarkan uç) grubu açık bırakır. Derecesi ≥ 3 olan düğüm (dallanma) iki konturu, ya da bir kontur ile ona değen çizgiyi topolojiden ayıramaz. İki durumda da aday üretilmez.
4. **Kesit koşulları:**
   - grupta en az bir açık LWPOLYLINE bulunur (yalnız LINE'dan oluşan döngüler adım 2b'nin ve perde motorunun işidir; çift sayım olmaz);
   - bütün parçalar tek katman ve tek düzlemdedir, yay yoktur;
   - sonuç basit çokgendir;
   - kontur **dikdörtgen, L, T ya da U ailesinden** dik bir konturdur (`ortogonal_poligon_ozellikleri`);
   - kontur ya tam dikdörtgendir (`dikdortgen_kenar_olculeri`) ya da L/T/U olarak kol okumasıyla ölçülür.

   Merdiven kesiti (eğik alt yüz) dik değildir. Basamak dizisi ise kol okumasınca çok sayıda kola bölünür ve sınanmış kesit ailelerinden değildir. İkisi de **aday üretmez**. Bu koşul bir sentetik testle bulundu: basamaklı dik kontur önce 8 kollu bir aday olmuştu, aile koşulu bunu kapattı.
5. Aynı katmandaki kapalı bir konturla aynı sınırı veren zincir **yeni aday değildir**; yalnız parçalarını o adayın kaynaklarına ekler. Adayın türü `geometri_turu: ZINCIR_KONTUR`'dur. WCS köşeleri ve her parça `ZINCIR_PARCASI` ilişkisiyle rapora yazılır. Sınıf, mevcut dikdörtgen kuralından ya da kol okumasından gelir. Yeni eşik yoktur.

**Testler:** `test_acik_parca_zinciri.py` 18 test:
- topoloji: sıra/yön bağımsızlığı, sarkan uç, dallanma, aynı parçanın kopyası, görünür boşluk, yuvarlama, belirsiz yakınlık;
- motor: iki açık parçalı L perde 4 dönüşüm/aynada PERDE_ADAYI, açık U + LINE dikdörtgen kolon, kapalı konturun parça kopyasında tek aday;
- 9 olumsuz durum: dallanma, sarkan uç, boşluk, farklı katman, yay, yalnız LINE, merdiven, basamaklı, seçilmemiş katman.

Tam takım (`bb8a658`): **5633 passed / 4 deselected / 3 xfailed**.

**Gerçek paftada ön ölçüm** (analiz çıktısı DXF'leri, kolon katmanları): G16'da 0 kontur kapandı (8 grup açık, 4 grup dallanıyor), G06'da 0 (52 açık), G02'de 0 (41 açık). Parça uçları yuvarlama düzeyinde çakışmıyor; motor yakınlıkla birleştirmediği için hiçbiri kapanmadı.

**v72 (`bb8a658`, `sonuclar_v72_opus_acik_zincir.jsonl`, 4 paralel, 928 s): v69'a göre 2 pafta farklı.** Kaynak dosyalardan değişen olmadı, hata yok. İki fark da "aday birim" yolunda (geometrinin önerdiği cm ile bütün pafta). İki paftayı iki motorla aynı yoldan yeniden koşturdum, yeni elemanları ayıkladım ve çevrelerini çizdim (`zincir_yeni_eleman.py`, resimler `zincir_v72/`):
- **P091 (+1 PERDE_ADAYI):** Paftadaki "ASANSÖR MAKİNA PLATFORMU" detayında, 8. akstaki asansör kuyusu perdesi ve ona bağlanan kısa bir çıkıntı dört açık parçayla (bir açık LWPOLYLINE + üç LINE) çizilmiş. Zincir bunu T biçimli bir kontura kapattı; kolları 38,9 × 365,3 ve 39,2 × 136,7, perde kolu alanın yarısından fazla. Aynı detayda 7. akstaki ikiz perde kapalı polyline olarak çizilmiş; kalınlığı aynı (38,86 × 480,9) ve v69'da zaten PERDE_ADAYI. Okuma geometrik olarak tutarlı. Elemanın bir detayın içinde olması zincirden bağımsız, bilinen bir sorun: bütün pafta analizi detayları da okur; tek plan bölgesi seçilince detay dışarıda kalır.
- **G12 (+5 BELIRSIZ):** G12 mimari bir paftadır: çatı planları, A-A ve B-B kesitleri, ön ve arka görünüş. Ürün kapsamı dışındadır; buradaki sonuç bir doğruluk ölçümü değil, gürültüdür. Pafta yalnız regresyon farkını açıklamak için açıldı.
  - Zincir, kolon katmanındaki iki kesit şeridini kapattı: A-A kesitinde 60 × 1140'lık bir temel/döşeme şeridi, öbür kesitte 15 × 285'lik bir şerit.
  - Perde motoru açık çizgi çiftlerini ancak bir düşey elemana (ya da ona dayanan bir şeride) dayanıyorsa perde sayar (`perde_serit.acik_perde_seritleri`). Temel şeridi aday olunca, üstünde duran üç kesit perdesi (25 × 265 = kat yüksekliği, 25 × 156, 15 × 109) dayanak kazandı ve perde listesine girdi.
  - Beşi de motorun kendi bağlam kuralıyla BELIRSIZ ("yerel mimari plan"); güvenilir eleman değiller. Yine de düşey eleman olmayan geometri aday olmuş ve bir yanlış aday üç yanlış adayı daha sürüklemiş.
  - Beşi de motorun zaten bulduğu düşey görünüş kutularının içinde (`cizim_baglam.dusey_gorunus_bolgeleri`, kot merdiveni kanıtı).

**Düzeltme (`e72e84c`): kesit ya da görünüşe giren zincir aday olmaz.**
- Düşey görünüş kutuları kiriş motorununkilerdir ve aynı kanıtla bulunur: yükseklikleriyle orantılı kot işaretleri ya da kesit/görünüş başlıkları (`kiris._dusey_gorunus_bolgelerini_topla`). Başlıklarıyla çelişen kutu kullanılmaz. Yeni eşik yok.
- **Yüklem:** konturun bir köşesi ya da merkezi bir kutudaysa kontur kesite girmiş sayılır. İlk denemede kiriş kuralının karşılığını kullandım (bütün köşeler tek kutuda). Bu yüklem G12'deki 15 × 285 şeridi eledi ama temel şeridini eleyemedi. Neden yapısaldır: kesitin şeritleri kot işaretlerinin üstünde durur, temel şeridinin üst yüzü en alt kot işaretidir ve alt köşeleri işaretler arasına çizilen kutunun dışında kalır. Bu yüzden "bütün köşeler" yüklemi kesit kenarındaki şeritleri sistemli olarak kaçırır.
- **Güvenlik gerekçesi:** Elenen kontur, zincir adımı hiç yokmuş gibi (v69'daki gibi) okunur. Kural yalnız bu adımın ekleyeceği adayı geri tutar; dolayısıyla bu eleme kuralı hiçbir paftayı v69'dan kötüleştiremez. Zincir adımının kesit dışındaki eklemeleri ise ayrıca ölçülür (v73). Kapalı çizilmiş konturların okunuşu değişmez.
- **Testler:** beş yeni durum: kot yok, kesit içinde, kesit kenarında, kesitin yanında, kesitte kapalı kontur. Kesit içi ve kesit kenarı durumları düzeltmeden önceki uçta (`bb8a658`) kalıyor, düzeltmeyle geçiyor. Öbür üçü koruma testidir: kesit dışındaki zincirin ve kapalı konturun okunuşunun değişmediğini sınar, iki uçta da geçer. El mutantları Q27 (kural kapalı) ve Q28 (bütün köşeler yüklemi) öldürülüyor. Tam takım **5638 passed / 4 deselected / 3 xfailed**.
- **Doğrudan sınama:** G12 raporu v69 ile bayt eşit (`27d187e0…`); P091 perdeyi koruyor (rapor v72 ile aynı). Kaynak SHA'lar değişmedi.

**v73 (`e72e84c`, `sonuclar_v73_opus_zincir_gorunus.jsonl`, 4 paralel, 900 s): v69'a göre yalnız P091 farklı** (asansör detayındaki perde; v72 ile aynı fark). G12 ve öbür 126 pafta v69 ile aynı. Kaynak dosyalardan değişen olmadı, hata yok.

### 10.9 Görev 9: gerçek DWG'de üç tekrarlı performans ölçümü

**Yöntem:**
- Karşılaştırma: `becace5` (v67, bu oturumun başlangıcı) ile `e94621e` (v69, birleşik motor).
- Koşu düzeni: aynı makine (macOS arm64, 11 çekirdek, 18 GB), başka ağır yük yokken; her koşu tek başına; eski ve yeni dönüşümlü sırayla, 3 tur.
- Paftalar: geliştirme paftaları (P047, P014, P001, G06, G02, G04 ve tek plan yolunda P014, P013). Bağımsız doğrulama paftaları (H01, T04–T15) **kullanılmadı**.
- Tam yolda birim cm zorlandı. Tek plan yolu `kapsam_onayli=True` ile ve raporun `to_json` dahil tepe belleğiyle ölçüldü.
- Kaynak SHA-256 denetimi aşağıda: tek plan aracı her koşuda denetler, tam yol betiği denetlemez.
- Süreler: "Analiz s" analizin başından rapor JSON'unun yazılmasına kadardır (tam yol) ya da analiz ve çıktı DXF'inin doğrulanmış kaydıdır (tek plan: birim kapısında duran ilk deneme, etiket ölçeği onayıyla analiz ve çıktı DXF'inin doğrulanmış kaydı; `to_json` hariç). "Duvar s" süreç başlangıcını ve sonunu da içerir.

**Tam yol (cm zorlanmış, `esit_kos.py`), 3 tur, ortanca (en az–en çok):**

| Pafta | Motor | Tur | Analiz s | Duvar s | Tepe RSS MB | Rapor SHA (turlar arası) |
|---|---|---|---|---|---|---|
| P047 | eski | 3 | 0,6 (0,6–0,6) | 0,8 (0,8–0,9) | 210 (210–210) | aynı |
| P047 | yeni | 3 | 0,6 (0,6–0,6) | 0,8 (0,8–0,9) | 210 (210–210) | aynı |
| P047 | değişim | | +%0,0 | +%0,0 | +%0,0 | eski=yeni: hayır |
| P014 | eski | 3 | 68,9 (68,4–69,6) | 69,3 (68,9–70,1) | 434 (434–434) | aynı |
| P014 | yeni | 3 | 69,0 (68,6–69,2) | 69,4 (69,1–69,6) | 435 (434–435) | aynı |
| P014 | değişim | | +%0,1 | +%0,2 | +%0,2 | eski=yeni: hayır |
| P001 | eski | 3 | 1,5 (1,4–1,5) | 1,7 (1,7–1,7) | 223 (223–223) | aynı |
| P001 | yeni | 3 | 1,5 (1,4–1,5) | 1,7 (1,7–1,8) | 222 (222–223) | aynı |
| P001 | değişim | | +%0,0 | +%0,6 | −%0,4 | eski=yeni: hayır |
| G06 | eski | 3 | 62,1 (62,0–62,4) | 62,5 (62,4–62,8) | 1.369 (1.369–1.369) | aynı |
| G06 | yeni | 3 | 61,7 (61,6–62,6) | 62,1 (62,0–63,0) | 1.370 (1.369–1.371) | aynı |
| G06 | değişim | | −%0,6 | −%0,7 | +%0,1 | eski=yeni: hayır |
| G02 | eski | 3 | 65,6 (65,2–65,7) | 67,2 (66,8–67,3) | 2.473 (2.473–2.473) | aynı |
| G02 | yeni | 3 | 65,7 (65,6–66,2) | 66,2 (66,1–66,7) | 1.970 (1.967–1.971) | aynı |
| G02 | değişim | | +%0,2 | −%1,6 | −%20,3 | eski=yeni: hayır |
| G04 | eski | 3 | 76,4 (76,0–77,0) | 76,7 (76,4–77,4) | 1.772 (1.771–1.773) | aynı |
| G04 | yeni | 3 | 76,5 (76,2–76,6) | 76,8 (76,6–77,0) | 1.773 (1.773–1.773) | aynı |
| G04 | değişim | | +%0,1 | +%0,1 | +%0,1 | eski=yeni: hayır |

- **Süre:** altı paftada ortanca değişim −%0,6 ile +%0,2 arasında; hepsi tur aralığının içinde. Tam yolda kazanç yok. İlk oturumda performans dalı için ölçülen de buydu (§6): eş parça önbelleği yalnız tek plan yolunda çalışan bir eşleştirme adımını hızlandırır, yakınlık listesi de yalnız o yolda doludur.
- **Bellek:** G02 dışında aynı. G02'deki 2.473 → 1.970 MB (−%20,3) ilk oturumdaki farkın aynısıdır. Orada motorun kendi tepe belleğinin iki motorda 1.631 / 1.632 MB olduğu, farkın ölçüm betiğinin rapor dizgisini kopyaladığı adımda çıktığı gösterilmişti (§6). **Bellek kazancı iddia edilmiyor.** G02 duvar süresindeki −%1,6 analiz penceresinin dışında (süreç sonu) ve bu farka eşlik ediyor.
- **Belirlenimcilik:** her motorun rapor SHA'sı üç turda da aynı (6 pafta × 2 motor).
- **Eski ≠ yeni rapor beklenen bir sonuç:** P047 ve P001'de iki rapor arasındaki tek fark `sema_surumu` 1.4 → 2.0. P014 ve G04'te de fark yalnız bu alandır. G02 ve G06'daki farklar L/T/U kol okumasından gelir (`dikey_elemanlar/kol_olculeri` ve ona bağlı belirsiz envanter ile inceleme kuyruğu). Bu iki pafta, v68'de değişip açıklanan 25 L/T/U paftasının arasındadır (§2, §7).
- **Bellek baskısı:** hiçbir koşuda swap-out yok. Bellek sıkıştırması yalnız bir koşuda görüldü (G02, eski motor, 1. tur; 11.998 sayfa); o koşunun süresi tur aralığının içinde.

**Tek plan yolu (`kapsam_onayli=True`, `rapor_olc.py`), dönüşümlü 3 tur:** P014 ve P013 birim kapısında durur ve etiket ölçeği onayıyla analiz edilir.

| Pafta (tek plan) | Motor | Tur | Analiz s | Analiz tepe MB | JSON ile tepe MB | Rapor MB | Rapor SHA (turlar arası) | Kaynak |
|---|---|---|---|---|---|---|---|---|
| P014 | eski | 3 | 23,88 (23,74–24,06) | 659 (657–659) | 1.051 (1.049–1.051) | 193,2 (193,2–193,2) | aynı | değişmedi |
| P014 | yeni | 3 | 19,06 (18,93–19,13) | 576 (576–576) | 681 (681–681) | 78,5 (78,5–78,5) | aynı | değişmedi |
| P014 | değişim | | −%20,2 | −%12,6 | −%35,2 | −%59,4 | | |
| P013 | eski | 3 | 17,27 (17,26–17,52) | 522 (520–522) | 726 (724–726) | 105,3 (105,3–105,3) | aynı | değişmedi |
| P013 | yeni | 3 | 13,18 (13,14–13,23) | 498 (497–498) | 626 (625–626) | 71,2 (71,2–71,2) | aynı | değişmedi |
| P013 | değişim | | −%23,7 | −%4,6 | −%13,8 | −%32,4 | | |

- **Süre:** P014 −%20,2 (−4,8 s), P013 −%23,7 (−4,1 s). Tur aralıkları ayrık: en yavaş yeni koşu en hızlı eski koşudan hızlı. Bu, iki değişikliğin birlikte etkisidir. Ayrı ölçümlerde eş parça önbelleği P014 ve P013'te −4,2 s (§6), yakınlık değişikliği P014'te −1,2 s (§10.4) vermişti. Bu etkiler farklı tabanlarda ölçüldüğü için toplanamaz.
- **Bellek:** analiz tepe belleği P014'te −83 MB (−%12,6), P013'te −24 MB (−%4,6). JSON yazımıyla tepe bellek P014'te 1.051 → 681 MB (−%35,2), P013'te 726 → 626 MB (−%13,8). Kaynağı, yakınlık listesinin artık kurulmamasıdır (§10.4).
- **Rapor boyutu:** P014 193,2 → 78,5 MB (−%59,4), P013 105,3 → 71,2 MB (−%32,4). Raporun geri kalanının aynı olduğu §10.4'te denetlendi.
- **Belirlenimcilik ve kaynak:** her motorun rapor SHA'sı üç turda aynı. Kaynak SHA-256 her koşuda önce = sonra (12/12).

**Kaynak dosyalar (tam yol):** Ölçümden sonra yedi paftanın kaynak dosyalarının (G04'ün iki dosyası dahil) SHA-256'sı 2026-12-13 listesiyle (`dogrulama/beta3_20261213/kaynak_sha_once.txt`) karşılaştırıldı: **hepsi aynı**.

**Sonuç:**
- Birleşik motor tam yolda eski motor kadar hızlı; değişim gürültü düzeyinde.
- Tek plan yolunda %20–24 daha hızlı, raporu %32–59 daha küçük.
- Ölçülebilir bellek kazancı yalnız tek plan yolunda var: JSON yazımıyla tepe bellek −%14 ile −%35 arası.
- Ölçüm yalnız bu makinede (macOS arm64) yapıldı; Windows ve Linux ölçülmedi. Bağımsız doğrulama paftaları kullanılmadı.
- Kayıtlar: `dogrulama/opus_motor_20261215/perf_birlesik_donusumlu.tsv`, `perf_birlesik_tek_plan.tsv`; özet aracı `perf_ozet.py`.

### 10.10 Sahip kararı bekleyenler (ikinci oturum sonu)

1. **(A) motor dalına birleştirilsin mi?** (`deney/opus-olcek-a-baslik` `0213f5d`)
   - Lehine: v70'te beş kolon aplikasyon paftasında yanlış sayfa geneli 1/25 önerisi durdu. İleti artık asıl nedeni söylüyor. Sentetik 450/500 fark 0, tam takım 5634.
   - Aleyhine: G01'de geometriyle uyumlu 1:1 cm önerisi kayboldu (geometrik birim önerisi kalıyor).
   - Öneri: birleştir. İlke "yanlış ölçek önermek öneri vermemekten ciddidir"; G01 Beta 3 kapsamı dışında.
2. **Küme düzeyinde iki ölçekli başlık:**
   - Sorun: (A) yalnız bütün pafta önerisini durduruyor. v70'teki altı paftanın küme önerileri hâlâ 1/25 bilgisi veriyor; P094'te bu küme aplikasyon planının kendisidir.
   - Bugünkü başlık–küme bağı (`cizim_kume.KumeSonucu.kume_no`): başlığın ekleme noktası kümenin hücresindeyse ya da komşu hücrelerden yalnız biri bir kümeye aitse başlık o kümenindir.
   - v70 kayıtlarına göre:
     - P058, P032 ve P067'nin iki kümesinde bu bağla bir başlık ilişkilendirilmiş (`tur: DIGER`);
     - P094, P103 ve P067'nin iki kümesinde hiç başlık yok (`tur: None`).
     - Başlık metni kayda yazılmadığı için ilişkilendirilen başlığın iki ölçekli başlık olup olmadığı doğrulanmadı.
   - İki seçenek:
     - (a) (A) kuralını mevcut bağla kümelere uygulamak. Yeni eşik gerekmez, ama P094/P103 kapanmaz.
     - (b) Bağı genişletmek: kutuya en yakın ve başka bir kümeye daha yakın olmayan başlık. Bu yeni bir geometrik eşiktir (komşuluk mesafesi) ve onay gerektirir.
   - Hangisi seçilirse seçilsin ayrı deney dalında 128 paftayla ölçülür. Kullanıcının kümeyi bölge seçip ölçeğini onayladığı yolda bölge, kutunun dışında kalan başlığı görmez; bu yol da ayrıca ölçülmelidir.
3. **(B) birleştirilsin mi?** (`deney/opus-olcek-b-kollu` `bec8184`)
   - Ölçüm: v71 = v69 (128/128); gerçek derlemde etkisi yok. Sentetikte doğru çelişki üretiyor.
   - Risk düşük: kural yalnız durdurur. Bir öneriyi durdurması için L/T/U kollarının **başka** bir standart ölçekte en az 5 konumda etiketle eşleşmesi gerekir; bu da zaten karma ölçek demektir.
   - Öneri: Beta 3 için gerekli değil. Gerçek bir tetiklenme örneği bulunana kadar deney dalında kalabilir. Sahip ek güvenlik katmanı olarak isterse, (A) ile aynı dosyaya dokunduğu için (A)'dan sonra birleştirilir ve yeniden ölçülür.
4. **Açık parça zinciri birleştirilsin mi?** (`deney/opus-acik-zincir` `e72e84c`)
   - Ölçüm: 128 paftanın hiçbirinde ana kalıp planında kontur kapanmadı. v72'de kapananlar bir asansör detayındaki perde (P091) ve mimari kesit şeritleriydi (G12); kesit şeritleri `e72e84c` ile elendi. v73'te (düzeltmeden sonra) v69'a göre yalnız P091 farklı.
   - Kural sentetikte tasarlandığı gibi çalışıyor ve yalnız ekleme yapıyor; elenen kontur adım yokmuş gibi okunur.
   - Öneri: **Beta 3'e birleştirilmesin.** Ürün kapsamındaki paftalarda ölçülmüş bir kazanç yok. v72, bir yanlış adayın perde dayanak kuralıyla başka yanlış adaylar sürükleyebildiğini gösterdi. Perdeleri açık parçalarla çizilmiş gerçek bir kalıp planı ve GT'si bulunduğunda yeniden ölçülmeli.
5. **Devreden ve dokunulmayanlar:** köşe kuralında kolon temasının gevşekliği (§1); 5,994–5,999 oran bandı; KN-3/KN-4.

### 10.11 İkinci oturumun sınırları

- Push, uzak merge ve release yapılmadı. Bütün commit'ler yerel. Codex'in dallarına, ağaçlarına ve klasörlerine dokunulmadı.
- Deney dalları ((A), (B), zincir) motor dalına **birleştirilmedi**. Onay "ayrı deney dallarında uygula ve doğrula" idi; birleştirme sahibin kararıdır (§10.10).
- GT olmadan doğruluk yüzdesi yazılmadı. v70–v73 farkları tek tek açıklandı. Bu açıklamalar geliştirme paftalarında yapılmış geometrik incelemelerdir, bağımsız mühendislik doğrulaması değildir.
- Bağımsız doğrulama paftaları (H01, T04–T15) ne ayar ne performans için kullanıldı.
- Performans yalnız bu makinede ölçüldü (macOS arm64). Windows ve Linux ölçülmedi.
- (A) ucunun (`0213f5d`) 128 pafta koşusu ayrıca yapılmadı. Kural v70'te `3956919` ile ölçüldü. Sonraki iki commit yalnız durma iletisini ve mutasyon listesini değiştiriyor:
  - `f3c14fc` cümleyi iletinin sonuna ekliyor;
  - sürücü kaydı iletiyi 240 karakterde kesiyor ve altı paftanın iletisi zaten 240 karakter, yani ek kayda girmiyor;
  - altı paftanın tam iletisi doğrudan okundu (`olcek_ab/durma_iletisi.py`);
  - tam takım `0213f5d`'de geçti.
- Zincir düzeltmesi (`e72e84c`) G12 gözlendikten sonra seçildi. G12 mimari bir paftadır (kapsam dışı); düzeltme oradaki gürültüyü kaldırır ama bunu bir doğruluk kanıtı saymıyorum. Kural geneldir: kesit ve görünüşler statik paftalarda da bulunur; kiriş motorunun kesit kutuları kullanılır, yeni eşik yoktur. Bağımsız sınama yapılmadı.
