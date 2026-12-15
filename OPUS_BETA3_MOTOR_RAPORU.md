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
| 2. L/T/U kesitler | **Motora bağlı, deney dalında** (`88e86fb`); eşikler onay bekliyor | tam takım 5612 passed; v68: 25 paftada 109 eleman BELIRSIZ → PERDE_ADAYI (+P091 küme yolunda 1), hepsi açıklandı |
| 3. P093/P094/P103 ölçek | **Kök neden bulundu**, kod yok | 2× büyütülmüş kesitler LINE yedeğiyle 1/25 öneriyor; "kiriş 0" v4'ten beri |
| 4. Perde denetimi | **Kısmi** | dönüşlü perdeler (2. görev); P062 doğru red; G16 açık zincirler kaçan aday olabilir |
| 5. Performans | **1 güvenli iyileştirme** (`3f6ba87`) + darboğaz ölçümleri | tek plan yolunda −%18…−%24, rapor bayt eşit; `bbox` 10,8 s (23 s değil) |
| 6. Doğrulama | v67, v68 128 pafta; 3 tur dönüşümlü süre/bellek; kaynak SHA'lar aynı | §6–§7 |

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
  tek kapalı düz konturu kabul ettiğinden bunlar **kaçırılan perde adayı olabilir**.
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
