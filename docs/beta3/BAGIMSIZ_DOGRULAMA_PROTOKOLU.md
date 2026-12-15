# SCA bağımsız mühendislik doğrulama protokolü

Proje sahibinin incelemesi için taslak. Dondurulmadı. Protokol sürümü «PROTOKOL_SURUMU». Taslak tarihi 2026-12-16.

> SCA (Structural CAD Analyzer), betonarme kalıp planları için geometrik ön kontrol ve envanter aracıdır. Yapısal hesap yapmaz ve mühendis onayının yerine geçmez. Bu protokol, SCA'nın çizimdeki elemanları ne ölçüde doğru bulup sınıflandırdığını ölçer. Yapıları değerlendirmez.

## 0. Belge bilgileri

| Kalem | Değer |
|---|---|
| Durum | Taslak. Ancak dondurulduktan sonra bağlayıcıdır (§12). |
| Protokol sürümü | «PROTOKOL_SURUMU» |
| Denenen SCA sürümü | 0.2.2-beta.3. Etiket, commit ve arşiv SHA-256 değeri ön kayıtta yazılır. |
| Ön kayıt | «ON_KAYIT_YERI», SHA-256 «ON_KAYIT_SHA256» |
| Koordinatör iletişimi | «KOORDINATOR_ILETISIM» |
| Kaynaklar | `SCA_95_KALITE_HEDEFI_VE_YOL_HARITASI.md` (BH tanımı; K1–K4, K7, K9, K11, K12, K24, K36 kartları; §7 kritik yol); README (girdi standardı, bilinen sınırlar); `docs/gt_formati.md`, `tools/gt_olc.py`, `testler/dogruluk/eslestirici.py` (referans biçimi, puanlayıcı); `gelistirme/uluslararasi` dalındaki `docs/dogrulama/*` (veri seti protokolü, benchmark kılavuzu, değerlendirme formu, zaman karşılaştırması). Bunlardan farklar: §16. |

## 1. Amaç ve sınırlar

Amaç: SCA geliştiricilerinin hiç görmediği planlarda, SCA'nın eleman çıktısının mühendislerin bağımsız olarak hazırladığı referansla ne ölçüde uyuştuğunu ölçmek ve sonucu ölçüldüğü gibi yayımlamak.

| Protokolün gösterebildikleri | Protokolün gösteremedikleri |
|---|---|
| Kolon, perde ve kiriş için, uzlaştırılmış insan referansına göre kesinlik, duyarlılık ve F1; %95 aralıklarıyla | Bir yapının güvenli, yönetmeliğe uygun ya da doğru tasarlanmış olup olmadığı |
| SCA'nın karar vermek yerine elemanı ne sıklıkla belirsiz işaretlediği | Beta 3 girdi standardı dışındaki girdilerde doğruluk (§3) |
| SCA'nın birim ve ölçek kararlarının ve önerilerinin doğru olup olmadığı, ne sıklıkla karar verdiği | Örneklemde bulunmayan ofis, ülke ya da çizim alışkanlıklarında doğruluk |
| Belgelenmiş makinede plan başına SCA süresi; işaretleme emeği | Referansın "gerçek" olduğu. Referans, çizimin çizildiği hâliyle uzlaştırılmış okumasıdır. Çizim hataları bulunmaz. |
| Yalnız dondurulmuş SCA sürümü ve ayarları için sonuç | Başka sürüm ya da ayar için sonuç |

İstatistiksel sınır: bir plandaki elemanlar birbirinden bağımsız değildir. Wilson aralıkları (§11.2) bu yüzden olduğundan dar görünür. Yanlarında plan düzeyinde bootstrap aralığı da verilir.

## 2. Tanımlar

| Terim | Bu protokoldeki anlamı |
|---|---|
| BH (bağımsız holdout) | 95 belgesindeki tanım: en az 10 farklı ofisten en az 30 tek kat betonarme kalıp planı; AB iddiası için ayrıca en az 2 AB ülkesinden en az 10 plan. Geliştirmede hiç görülmez ve motor bu planlara göre ayarlanmaz. Sürüm başına bir kez koşulur; sonuç olduğu gibi yayımlanır. Referansı, motor çıktısını görmeyen en az 3 bağımsız mühendis çıkarır. Her plan iki kişice işaretlenir, Cohen κ ≥ 0,80; uyuşmazlığı üçüncü kişi çözer. Biçim `sca-gt/1`; tür başına P/R/F1 ve Wilson %95 alt sınırı. |
| Plan | Bir katın betonarme kalıp planını içeren tek dosya (§3). |
| Eleman | Bir kolon, bir perde ya da bir kiriş açıklığı (§7.2). |
| Referans (GT) | Bir planın uzlaştırılmış son işaretlemesi; `sca-gt/1` biçiminde. |
| İşaretleyici | Planları işaretleyen bağımsız mühendis (§4). |
| Uzlaştırıcı | İki işaretleyici arasındaki uyuşmazlıkları çözen bağımsız mühendis. |
| Koordinatör | Çalışmayı yürüten ve SCA'yı koşan dış kişi. |
| Geliştirme verisi | Bir geliştiricinin gördüğü ya da kullandığı her çizim; 128 paftalık regresyon derlemi ve P047, H01 gibi kodlu çizimler dahil. |
| `kesin` geçişi | SCA'nın belirsiz çıktısı olmadan puanlama: sınıfında `BELIRSIZ` geçen düşey elemanlar ve güveni `BELIRSIZ` olan kirişler dışarıda kalır. |
| `tum_adaylar` geçişi | SCA'nın bütün çıktısıyla puanlama. |
| TP, FP, FN | Eşleşen çift; referansta karşılığı olmayan SCA elemanı; SCA'da karşılığı olmayan referans elemanı (§10). |

## 3. Beta 3 girdi standardı

README'deki girdi standardı:

- TR: "Lütfen yalnızca tek kata ait betonarme kalıp planını yükleyiniz. Mimari planların, kesitlerin, donatı detaylarının veya karma paftaların yüklenmesi hatalı analiz sonuçlarına neden olabilir."
- EN: "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results."

Bu protokolün kuralları:

1. Bir dosya = bir kat = bir plan (yol haritası D2 ölçütü). Ofis dosyayı kendi çiziminden README'deki adımlarla WBLOCK ile ayırır.
2. Biçimler: DXF R12–R2018 ya da SCA ile gelen okuyucuyla okunan DWG.
3. README, SCA'nın mimari plan, kesit ve detayları güvenilir biçimde tanıyamadığını, ayıramadığını ve engellemediğini söyler (iki sınırlı denetimine güvenilmez). Bu yüzden standart dışı dosyalar koşudan önce çıkarılır (§5.3). Bu protokol SCA'nın bunlara davranışını ölçmez; K8 kartının kapsam dışı pafta derlemi ayrı bir çalışmadır (§17, D12).

## 4. Roller ve bağımsızlık

| Rol | Sayı | Görevler | Bağımsızlık ölçütleri | Görebildikleri |
|---|---|---|---|---|
| Koordinatör | 1 (+ 1 yedek) | işe alır, onayları toplar, planları seçer, işaretleyicileri atar, referansları kilitler, SCA'yı koşar, puanlar, raporu yazar | SCA'ya hiç katkı vermemiş (kod, belge, test verisi, geliştirme için referans işaretleme, tasarım kararı); işaretleyici ya da uzlaştırıcı değil | her şey; kod anahtarını tutar |
| İşaretleyici | toplam en az 3; K24: en az 2 ofisten, ideal olarak en az 1'i AB'den | planları kör işaretler (§7) | SCA'ya hiç katkı vermemiş; örneklemdeki hiçbir planın SCA çıktısını görmemiş; kendi çizdiği ya da mesleki olarak kontrol ettiği planı işaretlemez; önceki SCA kullanımını ve çıkar çatışmasını beyan eder | atanan planlar, işaretleme yönergesi |
| Uzlaştırıcı | en az 1 | uyuşmazlıkları çözer (§8) | işaretleyiciyle aynı; o planın iki işaretleyicisinden biri değil | plan ve iki işaretleme |
| Veri sahibi (ofis) | ofis başına 1 | planları verir, onay formunu imzalar, A ya da B yöntemini seçer (§6) | yok | kendi planları |
| Bağımsız imzacı | 1 | sonuç raporunu imzalar (K1: "projeye katkısı olmayan bir mühendis imzalar") | SCA'ya hiç katkı vermemiş | rapor ve onu denetlemek için gereken veri |
| Proje sahibi dahil geliştiriciler | yok | çalışma süresince görevleri yok | uygulanmaz | yalnız yayımlanmış toplu rapor (§13) |

Her işaretleyici ve uzlaştırıcı bir bağımsızlık beyanı imzalar (Ek B.2).

## 5. Örneklem

### 5.1 Büyüklük ve bileşim

| Nicelik | En az | Kaynak |
|---|---|---|
| Plan | 30 | 95 belgesi (BH) |
| Koşu için ofis | 2 | Beta 3 görev tanımı |
| "BH tamamlanmış" etiketi için ofis | 10 | 95 belgesi (BH, K24) |
| AB iddiası için AB alt kümesi | en az 2 AB ülkesinden 10 plan | 95 belgesi (BH, K36) |
| Ofis başına en çok plan | «OFIS_BASINA_AZAMI_PLAN» (öneri: 3) | bu taslağın önerisi |
| Proje başına en çok plan | 1 | öneri: tekrarlanan normal katlar yeni bilgi katmaz |

10'dan az ofisle yapılan koşu da yürütülür ve yayımlanır; etiketi "BH tamamlanmadı (ofis < 10)" olur. Bu koşudan hiçbir kart hedefi için iddia çıkarılmaz.

Kart hedeflerini değerlendirmek için 95 belgesindeki eleman alt sınırları: 1.000 düşey eleman (K1); dikdörtgen, yuvarlak ve L/T/U kesitlerin her birinden 50 (K1); 1.500 kiriş (K2); 300 perde (K3); 100 düzensiz kesit (K4). Otuz plan bu sayılara çoğunlukla ulaşmaz.

Durma kuralı: planlar, ön kayıttaki rastgele sırayla (§5.4) parti parti eklenir; referanslarda bütün alt sınırlar sağlanınca ya da «AZAMI_PLAN» plan işaretlenince durulur. Sayılar SCA koşusundan önce hazırlanan referanslardan gelir; kural SCA sonuçlarına bağlı değildir. Alt sınırı sağlanmayan hedef "değerlendirilemez" diye raporlanır.

### 5.2 Alma ölçütleri

1. Gerçek uygulamadan, tek kata ait betonarme kalıp planı; test için çizilmemiş, sentetik değil.
2. §3'e uyar. DXF ya da DWG koordinatörün CAD programında açılır.
3. Ofisin yazılı onayı vardır (Ek B.1).
4. Bina Türkiye'de ya da bir Avrupa ülkesindedir. Ülke ISO 3166 koduyla yazılır.
5. İşaretleyiciler gerçek birimi ve ölçeği belirleyebilir (ölçü yazısı ile çizilen boyut karşılaştırılarak).

### 5.3 Dışlama ölçütleri

Her dışlama koduyla kaydedilir.

| Kod | Neden |
|---|---|
| X1 | Tek kat kalıp planı değil: mimari plan, kesit, görünüş, donatı ya da detay paftası, karma pafta, tek dosyada birden çok kat |
| X2 | Temel ya da aplikasyon planı (öneri; §17, D8) |
| X3 | Betonarme değil (çelik, ahşap, yığma) |
| X4 | Geliştirmede görülmüş: 128 paftalık regresyon derleminde, geliştirme kodu var (P…, G…, H…, T…, E…), bir geliştiriciye gönderilmiş ya da böyle bir planı olan projeye ait |
| X5 | Onay yok ya da geri çekildi |
| X6 | Dosya CAD yazılımında okunamıyor ya da gerçek birim ve ölçek belirlenemiyor |
| X7 | Planı düzenlemeden çıkarılamayan kimlik bilgisi (yalnız B yöntemi; §6.3) |

Çizim tekniği dışlama nedeni değildir. XCLIP, dinamik blok, eğrisel ya da çok halkalı tarama sınırı, kalem katmanlı çizim ya da etiketsiz eleman içeren planlar örneklemde kalır. Koordinatör bu özellikleri plan başına kaydeder.

### 5.4 Seçim

1. Ofisler aday planları yalnız koordinatöre gönderir.
2. Koordinatör uygun planları ofis başına listeler (plan kodu, ofis kodu, ülke, dosya türü, boyut). Planlar SCA'da açılmaz.
3. Liste dosya SHA-256 değerine göre sıralanır ve Python `random.Random(«TOHUM»).shuffle` ile karıştırılır. Tohum ön kayıtta yayımlanır.
4. Planlar bu sırayla, ofis ve proje sınırlarına uyularak parti dolana kadar alınır.
5. Seçim listesi (kodlar ve SHA-256 değerleri) işaretleme başlamadan dondurulur.
6. İşaretleme sırasında uygunsuz çıkan plan koduyla dışlanır, yerine sıradaki plan alınır. Kayıt, kod başına sayı olarak yayımlanır.

## 6. Gizlilik ve onay

### 6.1 Yöntemler

| | A yöntemi: yerinde | B yöntemi: anonimleştirilmiş kopya |
|---|---|---|
| Planın kaldığı yer | ofisin makinesi ya da depolaması | koordinatörün şifreli deposu, «SAKLAMA_YERI» |
| Kimin çalıştığı | koordinatör ve işaretleyiciler; yerinde ya da ofisin uzaktan erişimiyle | koordinatör, işaretleyiciler, uzlaştırıcı |
| Ofisten çıkan | plan başına sayı tabloları (TP, FP, FN, kararlar, süreler) | yazılı sözleşmeyle anonimleştirilmiş plan kopyası |
| Ne zaman seçilir | plan ofisten çıkamıyorsa ya da kimlik bilgisi çıkarılamıyorsa | ofis kopya paylaşmayı kabul ediyorsa |

### 6.2 Kodlar

- Planlar B001…, ofisler O01…, işaretleyiciler M1…, uzlaştırıcılar A1…, ülkeler ISO 3166 iki harfli kod.
- Kodlar gerçek adlardan türetilmez.
- Kod ↔ kimlik anahtarını yalnız koordinatör, şifreli olarak tutar. Saklama süresi «SAKLAMA_SURESI» bitince silinir.

### 6.3 Kopyanın anonimleştirilmesi (B yöntemi)

1. Antet, proje adı, adres, parsel numarası, işveren, ofis adı, logo, imza ve kaşeleri WBLOCK'ta seçmeyerek dışarıda bırakın.
2. Katman adlarını değiştirmeyin; etiketleri düzenlemeyin; hiçbir şeyi taşımayın, ölçeklemeyin, döndürmeyin, patlatmayın; birimi değiştirmeyin. SCA katman adlarını, etiketleri ve geometriyi okur; her düzenleme denenen şeyi değiştirir.
3. Planın içinde kimlik bilgisi kalıyorsa (etiket, katman adı, blok adı), A yöntemini kullanın ya da planı dışlayın (X7).

### 6.4 Yayım

| Onay izin veriyorsa yayımlanabilir | Asla yayımlanmaz |
|---|---|
| kodlar, sayılar, ölçütler, aralıklar; cm cinsinden eleman ölçüleri; kaynak handle'ları; protokol ve SCA sürümleri; dışlama sayıları | çizim dosyaları; plan görüntüleri ya da ekran görüntüleri; koordinatlar; çizimden serbest metin; kişi, ofis, proje ya da işveren adları; adresler; parsel numaraları; dosya adları ve yolları |

- Her rapor yayımlanmadan önce bir kişi tarafından okunur.
- Onay geri çekilebilir. Sonuçlar dondurulmadan önce çekilirse plan çıkarılır ve X5 altında sayılır. Yayımdan sonra çekilirse dosyalar silinir, yayımlanmış toplu sonuçlar kalır.
- Onay taslağı (Ek B) GDPR ve KVKK ilkelerini izler. Hukuki görüş değildir; ofisin kendi hukuki danışmanlığı önceliklidir.

## 7. Kör işaretleme

### 7.1 İşaretleyiciye verilenler ve yasaklar

- Verilenler: plan dosyası (ya da yerinde erişim), işaretleme yönergesi (Ek A), işaretleme kaydı ve CSV şablonu.
- Yasaklar: örneklemdeki bir planı SCA'da açmak; örneklemin herhangi bir SCA çıktısına bakmak; planları başka işaretleyicilerle ya da geliştiricilerle konuşmak; planlarla yapay zekâ asistanı ya da başka çevrimiçi hizmet kullanmak.

### 7.2 Eleman sayılanlar

| Eleman | Sayılır | Sayılmaz |
|---|---|---|
| Kolon | bu katın planında kesilen, §7.3'e göre perde olmayan düşey betonarme eleman; her kesit: dikdörtgen, yuvarlak, L, T, U ya da başka | başka katların bilgi için çizilmiş eleman dış hatları; mimari (taşıyıcı olmayan) kolonlar; çelik dikmeler |
| Perde | planda kesilen, §7.3'e göre perde olan düşey betonarme eleman; çekirdek perdeleri dahil | yığma ya da dolgu duvarlar; parapetler; mimari duvarlar |
| Kiriş | bu katın her betonarme kiriş açıklığı: çerçeve kirişleri, tali kirişler, döşeme kalınlığı içindeki gizli (yassı) kirişler, konsol kirişler, eğik kirişler, kenar kirişleri | nervürlü ya da kaset döşemelerin nervürleri; kirişsiz döşeme kenarları; ölçü çizgileri; akslar; kiriş olarak çizilmemiş lentolar |

Eleman sınırları:

1. Düşey elemanlar: kesintisiz tek kesit bir elemandır; çizim onu birbirine değen birkaç dış hattan kursa bile (örneğin uç kolonları ayrı çizilmiş perde). Çizim parçaları ayrı etiketliyorsa da tek eleman işaretlenir ve bütün etiketler yazılır.
2. Kiriş açıklığı: mesnet yüzünden mesnet yüzüne (net açıklık) ya da konsolun serbest ucuna kadar. Mesnetler kolonlar, perdeler ve kirişi taşıyan kirişlerdir. Başka bir kirişin saplandığı yerde kiriş bölünmez (öneri; §17, D5).
3. Ne olduğuna karar verilemeyen kalem "değerlendirme dışı" işaretlenir (GT_DISI katmanı) ve gerekçesi yazılır. Seyrek kullanılır.

### 7.3 Sınıf kuralı: perde mi kolon mu

| Kesit | Kural | `sinif_dayanagi` |
|---|---|---|
| Dikdörtgen | Uzun kenar / kısa kenar. Türkiye planları (TBDY 2018, SCA belgelerinde atıf yapılan 7.6.1.2): oran ≥ 6 → perde, değilse kolon. Avrupa planları (EN 1998-1:2004, 5.1.2): oran > 4 → perde, değilse kolon. Yönetmelik, planın ülkesi için ön kayıtta yazılandır; SCA da aynı profille koşulur. | KOD_ORANI |
| Yuvarlak | kolon | KOD_ORANI |
| L, T, U, başka | çizimden mühendislik yargısı (adlandırma, kol oranları, taşıyıcı rol); gerekçe işaretleme kaydına yazılır | MUHENDIS_YARGISI |

- Çizim dikdörtgen bir elemanı oran kuralından farklı adlandırıyorsa (örneğin oranı 5 olan elemana "P" etiketi), oran kuralı karar verir. Etiket kaydedilir; bu durumlar ayrıca incelenir.
- İşaretleyiciler SCA'nın iç kurallarını (örneğin L/T/U kesitler için kol kuralını ya da sınır bandını) uygulamaz. Yönetmelik tanımını ve kendi yargılarını uygular.

### 7.4 Kayıt yolları

Birinci yol (tercih edilen): AutoCAD'de plan kopyasında katmanlar. İkinci yol: CSV dosyası. İkisi de dönüştürme aracıyla `sca-gt/1` biçimine çevrilir (§17, T1). Adım adım yönerge: Ek A.

Birinci yolun katmanları:

| Katman | Nesne | İçerik |
|---|---|---|
| GT_KOLON | kesiti izleyen kapalı polyline; yuvarlak kesitte CIRCLE | her kolon için bir |
| GT_PERDE | kesiti izleyen kapalı polyline | her perde için bir |
| GT_KIRIS | net açıklık boyunca kiriş ekseninde LINE | her kiriş açıklığı için bir |
| GT_DISI | kalemin çevresinde kapalı polyline | her "değerlendirme dışı" kalem için bir |

Araç her dış hattan şunları hesaplar: merkez (alan ağırlık merkezi); kısa ve uzun kenar (en küçük alanlı çevreleyen dikdörtgenin kenarları; dairede çap); uzun kenarın doğrultusu; kesit biçimi (dikdörtgen, daire, L/T/U, başka); dikdörtgenlerde katmanla karşılaştırmak için oran sınıfı.

İkinci yolun CSV şeması: UTF-8; ayırıcı `;`; ondalık ayırıcı `.` ya da `,`; binlik ayırıcı yok; koordinatlar çizim biriminde, dünya koordinat sisteminde (WCS).

| Sütun | Değerler | Zorunlu olduğu tür | Anlamı |
|---|---|---|---|
| `plan` | metin | hepsi | plan kodu (B001) |
| `isaretleyen` | metin | hepsi | işaretleyici kodu (M1) |
| `id` | metin | hepsi | plan içinde tek (K1, P1, B1, D1) |
| `tur` | KOLON, PERDE, KIRIS, DISI | hepsi | eleman türü; DISI = değerlendirme dışı |
| `kesit_bicimi` | DIKDORTGEN, DAIRE, L, T, U, DIGER | KOLON, PERDE | kesit biçimi |
| `x`, `y` | sayı | KOLON, PERDE, DISI | merkez (alan ağırlık merkezi); DISI'de dairesel bölgenin merkezi |
| `kisa_cm`, `uzun_cm` | sayı | KOLON, PERDE | cm cinsinden kısa ve uzun kenar; yuvarlak kesitte ikisine de çap |
| `yon_derece` | 0–180 | isteğe bağlı | uzun kenarın doğrultusu |
| `x1`, `y1`, `x2`, `y2` | sayı | KIRIS | net açıklık boyunca eksenin uçları |
| `yaricap_cm` | sayı | DISI | bölgenin yarıçapı |
| `sinif_dayanagi` | KOD_ORANI, MUHENDIS_YARGISI | KOLON, PERDE | sınıfın dayanağı |
| `etiket` | metin | isteğe bağlı | çizimdeki etiket(ler); birden çoksa `+` ile ayrılır |
| `gerekce` | metin | DISI | "değerlendirme dışı" gerekçesi |
| `not` | metin | isteğe bağlı | not; ad yazılmaz |

Birim kaydı (işaretleme kaydında, iki yolda da): çizim birimi (mm, cm, m); kâğıt ölçeği (1/1, 1/50, …); `cizim_birimi_per_cm` = gerçek bir santimetreye düşen çizim birimi (cm çizimi 1, mm çizimi 10, m çizimi 0,01; mm cinsinden 1/50 kâğıt ölçekli çizim 0,2); kanıt (iki eleman: etiketteki ölçü ve ölçülen boyut).

### 7.5 Referans dosya biçimi `sca-gt/1`

`tools/gt_olc.py`'nin bugün istediği alanlar:

| Alan | Değer |
|---|---|
| `sema` | `"sca-gt/1"` |
| `pafta_sha256` | SCA'nın analiz ettiği plan dosyasının SHA-256 değeri |
| `cizim_birimi_per_cm` | pozitif sayı |
| `isaretleyen` | `rol` zorunlu (örneğin `"BAGIMSIZ_MUHENDIS"`); `anonim_kimlik` = işaretleyici kodu |
| `dogrulama_durumu` | uzlaştırılmış referansta `"INSAN_DOGRULADI"`; tek işaretlemede `"INSAN_ISARETLEDI_DOGRULANMADI"` |
| `motor_ciktisi_goruldu` | `false`. `true` olan referans kullanılmaz. |
| `kaynak_turu` | `"INSAN"` |
| `elemanlar[]` | `id` (tek) ve `tur` (`KOLON`, `PERDE`, `KIRIS`; `AKS` burada kullanılmaz). KOLON ve PERDE: `merkez` [x, y], `kisa_cm`, `uzun_cm`; isteğe bağlı `yon_derece`, `etiket`. KIRIS: `eksen` [[x0, y0], [x1, y1]]; isteğe bağlı `genislik_cm`. |

Önerilen ekler. `gt_olc.py` bugün bilinmeyen alanları yok sayar; her biri dondurmadan önce araç desteği ister:

| Alan | Değerler | Kullanım |
|---|---|---|
| `kesit_bicimi` (eleman başına) | DIKDORTGEN, DAIRE, L, T, U, DIGER | biçim başına ölçütler (K1, K4) |
| `sinif_dayanagi` (eleman başına) | KOD_ORANI, MUHENDIS_YARGISI | sınıf incelemesi |
| `degerlendirme_disi` (üst düzey) | `gerekce` ile bölge listesi (çokgen ya da daire) | "değerlendirme dışı" işlemi |
| `olcek` (üst düzey) | `birim` (mm, cm, m) ve `kagit_olcegi` (örneğin "1/50") | birim ve ölçek tablosu (K7) |
| `plan_kodu`, `protokol_surumu`, `yonetmelik` (üst düzey) | metin | izlenebilirlik |

## 8. Çift işaretleme ve uzlaştırma

1. Koordinatör her plana iki işaretleyici atar. Çiftler, her işaretleyici diğer her işaretleyiciyle çalışacak biçimde döner. İşaretleyicilere öbür işaretleyicinin kim olduğu söylenmez.
2. İki işaretleme §10'daki eşiklerle eşleştirilir. Düşey elemanlar: merkez uzaklığı ≤ min(10 cm, küçük kısa kenar / 2), türden bağımsız. Kirişler: 2°, 10 cm, %50. Bire bir.
3. Uyum plan başına ve toplu hesaplanır:
   - Tespit: pozitif özgül uyum PSA = 2a / (2a + b + c); düşey elemanlar ve kirişler için ayrı. a = eşleşen çift; b, c = yalnız bir işaretleyicinin işaretlediği elemanlar. Raporlanır, eşik yoktur.
   - Sınıf: eşleşen düşey çiftlerde (kolon ya da perde) Cohen κ = (p_o − p_e) / (1 − p_e). 95 belgesinin κ ≥ 0,80 koşulu burada uygulanır. Perdeler seyrek olduğunda κ düştüğü için gözlenen uyum ve 2×2 tablo κ ile birlikte verilir. Örnek: 200 eşleşen çift, 180'inde ikisi de kolon, 13'ünde ikisi de perde, 7 uyuşmazlık (4 + 3): gözlenen uyum 0,965, κ = 0,77.
   - Biçim: eşleşen düşey çiftlerde κ (dikdörtgen, yuvarlak, L/T/U, başka); raporlanır.
   - Birim ve ölçek: `cizim_birimi_per_cm` eşit olmalıdır.
   - Tespitte κ'nın neden kullanılmadığı: gerçek negatif yoktur ("eleman olmayanlar" listesi yoktur). Tespit, "ikisi de işaretlemedi" hücresi boş bir 2×2 tabloya zorlanırsa 100 işaretin 95'i uyuşsa bile κ negatif çıkar (κ = −0,05). Bu, 95 belgesine bir açıklık getirir ve dondurmada onaylanmalıdır (§17, D2b).
4. Her uyuşmazlık uzlaştırıcıya gider: yalnız bir işaretleyicinin işaretlediği eleman; sınıf farkı; biçim farkı; birim farkı; farklı kiriş bölmesi; 2 cm ya da %5'i aşan ölçü farkı (öneri). Uzlaştırıcı planı ve iki işaretlemeyi görür, SCA çıktısını hiç görmez. Karar: M1, M2, yeni işaret ya da değerlendirme dışı; gerekçe koduyla (Ek C).
5. Son referans: uyuşan elemanda iki konumun ortalaması (merkezler; kiriş uçları sıralandıktan sonra) ve ölçülerin ortalaması alınır. Uzlaştırılan elemanda uzlaştırıcının kararı geçerlidir.
6. Toplu sınıf κ değeri 0,80'in altındaysa: koordinatör işaretleme kurallarına tarihli yazılı açıklama ekler (protokol değişikliği); iki işaretleyici etkilenen elemanların sınıfını yeniden işaretler; iki κ değeri de raporlanır. κ yine 0,80'in altındaysa koşunun etiketi "BH tamamlanmadı (κ)" olur.
7. Referans kilidi: SCA koşulmadan önce koordinatör her son referans dosyasının SHA-256 değerini hesaplar ve listeyi (plan kodu, plan SHA-256, referans SHA-256) ön kayda ek olarak yatırır (§12).
8. Koşudan sonra birincil sonuç için kilitli referans değiştirilmez. İkincil bir "inceleme sonrası" sonuç verilebilir: uzlaştırıcı yalnız SCA ile referans arasındaki uyuşmazlıkları gerekçeleriyle inceler. Araç çıktısını gördükten sonra yapılan inceleme araç lehine kayma eğilimindedir; bu yüzden birincil sonuç birincil kalır.

## 9. SCA koşusu

SCA'yı referans kilidinden sonra koordinatör, SCA geliştirmesinde hiç kullanılmamış bir makinede koşar.

Dondurulmuş yapılandırma (ön kayda yazılır):

| Kalem | Değer |
|---|---|
| SCA | 0.2.2-beta.3 sürümü: etiket, commit, kaynak arşivinin SHA-256 değeri |
| Kurulum | kaynak arşivinden temiz sanal ortam; Python sürümü yazılır |
| Makine | «REFERANS_MAKINE»: işlemci, RAM, işletim sistemi ve derlemesi, güç ayarı |
| Arayüz | komut satırı `pafta-temizle`. Pencerede tam JSON raporunu dışa aktarma yoktur. |
| Yönetmelik profili | Türkiye planlarında `TBDY2018`; Avrupa planlarında `EN1998-1` |
| DWG | `--dwg-okuyucu acadsharp`. Bu kurulum DWG okuyamıyorsa §17, D11. |

Kayan nokta sonuçları platformlar arasında son bitte farklı olabilir; bu yüzden sınırdaki kararlar değişebilir. Platform dondurulmuş yapılandırmanın parçasıdır.

A koşusu (karar koşusu), her plan için (Avrupa planlarında `--yonetmelik EN1998-1`; DWG'de `--dwg-okuyucu acadsharp` eklenir; `--birim` hiç verilmez):

```
pafta-temizle B001.dxf B001.analysis.dxf --tek-plan --json --yonetmelik TBDY2018 > B001.report.json 2> B001.stderr.txt
```

A koşusunun sonucu:

| Sonuç | Anlamı |
|---|---|
| AUTO | rapor yazıldı; SCA birimi ve ölçeği kendisi seçti |
| STOP_SUGGESTION | birim belirsiz olduğu için SCA durdu ve paftanın tamamı için ölçek önerisi yazdı |
| STOP_NO_SUGGESTION | SCA paftanın tamamı için öneri vermeden durdu (bölge önerileri kaydedilir ama kullanılmaz) |
| ERROR | başka her hata. Çökme bir sonuçtur, yeniden koşma nedeni değildir. |

Ayrıca kaydedilir: kapsam içindeki bu planlarda kapsam bulguları (`KAPSAM_STATIK_KALIP_PLANI_DEGIL`, `KAPSAM_DOGRULANMADI`).

B koşusu, yalnız A koşusu durduğunda ya da otomatik ölçeği referanstan farklı olduğunda:

| Durum | B koşusu |
|---|---|
| SCA'nın önerisi referans ölçeğine eşit | A komutu + `--etiket-olcegi` (öneriyi bir kullanıcı gibi kabul eder) |
| Değilse ve referans tam ölçekte düz mm, cm ya da m ise | A komutu + `--birim <referans birimi>` |
| İkisi de değil | B koşusu yok. Bu planın eleman ölçütleri ÖLÇÜLMEDİ (kod SCALE_NOT_SUPPLIABLE); plan ölçek tablosunda kalır. |

Plan başına kaydedilenler (Ek E): komutlar, çıkış kodları, hata metni, rapor ve çıktı DXF'inin SHA-256 değerleri, geçen süre, planın önceki ve sonraki SHA-256 değeri. Planın SHA-256 değeri değişmemelidir; değişiklik kritik bulgudur.

Süre: her koşunun geçen süresi kabukla ölçülür. K12 için A koşusu yalnız süre amacıyla iki kez daha koşulur ve üç ölçümün medyanı alınır. Üç raporun eleman listeleri aynı olmalıdır; fark bulgu olarak raporlanır. Yalnız ilk koşu puanlanır.

Başka tekrar yoktur. SCA'yla ilgisiz bir arıza (elektrik kesintisi, dolu disk) bir kez kayıtlı tekrara izin verir.

## 10. Eşleştirme kuralları (SCA çıktısı ile referans)

Puanlayıcı: dondurulmuş commit'teki `tools/gt_olc.py` ve `testler/dogruluk/eslestirici.py`. Çizim uzaklıkları referansın `cizim_birimi_per_cm` değeriyle santimetreye çevrilir.

| | Düşey elemanlar (kolon, perde) | Kirişler |
|---|---|---|
| Çift kurulabilmesi için | SCA merkezi ile referans merkezi arasındaki uzaklık ≤ min(10 cm, referans kısa kenarı / 2) | doğrultu farkı ≤ 2°; SCA kiriş ekseninin iki ucu da referans eksen doğrusuna dik uzaklıkta 10 cm içinde; SCA ekseni referans net açıklığının ≥ %50'sini örter |
| Ölçüye bağlı kısım | kısa kenarın yarısı; 20 cm'den ince kesitlerde belirleyici olur | örtüşme açıklığa göre ölçülür |
| Maliyet | merkez uzaklığı | ortalama dik sapma |
| Sınıf | Eşleştirme türden bağımsızdır. Çift, ancak SCA'nın sınıfı o türse referans türünün TP'sidir (KOLON → kolon, PERDE_ADAYI → perde). Değilse referans türünün FN'si ve SCA sınıfının FP'sidir. | `tum_adaylar`'da her SCA kiriş adayı tespittir; `kesin`'de güveni `BELIRSIZ` olan adaylar çıkarılır |
| Atama | bire bir, Macar yöntemi: önce en çok çift, sonra en küçük toplam maliyet | aynı |

Sayım:

- TP = bir türe sayılan çiftler; FP = bir TP çiftinde yer almayan SCA elemanları; FN = bir TP çiftinde yer almayan referans elemanları.
- Aynı elemanın ikinci SCA tespiti FP'dir.
- `kesin`, eşleştirmeden önce sınıfında `BELIRSIZ` geçen düşey çıktıyı (`SINIRDA_BELIRSIZ`, `BELIRSIZ`) ve güveni `BELIRSIZ` olan kirişleri çıkarır. `tum_adaylar` hepsini tutar.
- Değerlendirme dışı bölgeler (öneri; araç desteği ister): merkezi (kirişte orta noktası) bir GT_DISI bölgesinde kalan SCA elemanları ve bu bölgedeki referans elemanları eşleştirmeden önce çıkarılır.

`tools/benchmark.py` başka bir puanlayıcıdır (katman referansı, eşleştirme protokolü 2: 5°, max(genişlik, 30 cm), noktanın dış hat içinde ya da 15 cm içinde olması, türden bağımsız). Sonuçları bu protokolün sonuçlarıyla hiçbir zaman karıştırılmaz.

## 11. Ölçütler

### 11.1 Tanımlar

| Ölçüt | Formül | Tanımsızken yazılan |
|---|---|---|
| Kesinlik P | TP / (TP + FP) | `TESPIT_YOK` |
| Duyarlılık R | TP / (TP + FN) | `REFERANS_ELEMANI_YOK` |
| F1 | 2TP / (2TP + FP + FN) | `TESPIT_VE_REFERANS_ELEMANI_YOK` |

Tanımsız değer kendi koduyla yazılır, asla 0 diye yazılmaz. 0 ölçülmüş sıfırdır.

### 11.2 Wilson %95 skor aralığı

n denemede x başarı için (P: x = TP, n = TP + FP; R: x = TP, n = TP + FN):

```
p       = x / n
z       = 1,959964
merkez  = (p + z²/(2n)) / (1 + z²/n)
yarı    = z / (1 + z²/n) × √( p(1 − p)/n + z²/(4n²) )
aralık  = [merkez − yarı, merkez + yarı]
```

Örnekler (bu taslak için hesaplandı): 95/100 → 0,888–0,979; 990/1000 → 0,982–0,995; 1000/1000 → 0,996–1,000; 25/25 → 0,867–1,000.

- F1'in Wilson aralığı yoktur; bootstrap aralığı verilir.
- Plan düzeyinde bootstrap (duyarlılık çözümlemesi, ön kayıtlı): planlardan yerine koyarak 10.000 yeniden örnekleme, tohum «TOHUM», yüzdelik %95 aralığı; P, R ve F1 için.
- Kart karşılaştırmaları 95 belgesinin tanımladığı gibi Wilson alt sınırını kullanır. Bootstrap aralığı yanında gösterilir.

### 11.3 Ölçüt listesi

| No | Ölçüt | Geçiş | Kart (95 belgesi) |
|---|---|---|---|
| M1 | KOLON, PERDE, KIRIS için P, R, F1; katı sınıf | `kesin` (birincil), `tum_adaylar` | K1–K3, K8, K9 |
| M2 | Türden bağımsız düşey tespit P ve R (SCA'nın her düşey sınıfı) | `kesin`, `tum_adaylar` | K1, K8, K9 |
| M3 | Sınıf doğruluğu: SCA sınıfı kesin (KOLON ya da PERDE_ADAYI) olan eşleşmiş düşey çiftlerden sınıfı referansa eşit olanların payı | uygulanmaz | K1 |
| M4 | Perde/kolon karışıklığı: kesin sınıfı öbür tür olan eşleşmiş çiftler / eşleşmiş çiftler | uygulanmaz | K3 |
| M5 | Belirsiz oranı: `BELIRSIZ` sınıflı düşey çıktı / bütün düşey çıktı; güveni `BELIRSIZ` kirişler / bütün kiriş adayları; gerekçe taşıyan belirsiz kalemlerin payı | `tum_adaylar` | K2, K9 |
| M6 | Biçim başına duyarlılık ve doğru sınıf oranı: dikdörtgen, yuvarlak, L/T/U, başka | `kesin` | K1, K4 |
| M7 | Bütün `kesin` çıktının toplu kesinliği | `kesin` | K11 (yorum; §17, D7) |
| M8 | Birim ve ölçek kararları (§11.4) | uygulanmaz | K7 |
| M9 | Plan başına SCA süresi; plan başına işaretleme ve uzlaştırma süresi | uygulanmaz | K12 |
| M10 | `gt_olc.py`'nin yazdığı biçimde TP çiftlerinin cm cinsinden konum ve ölçü hataları | `kesin` | yok |

M1 ayrıca plan, ofis ve ülke başına raporlanır.

### 11.4 Birim ve ölçek kararları

| Sonuç | Tanım | Sayıldığı yer |
|---|---|---|
| AUTO_CORRECT | SCA kendisi karar verdi; ölçek referansa eşit | doğru karar |
| AUTO_WRONG | SCA kendisi karar verdi; ölçek referanstan farklı | yanlış karar (kritik) |
| SUGGESTION_CORRECT | SCA durdu ve referans ölçeğini önerdi | doğru öneri |
| SUGGESTION_WRONG | SCA durdu ve başka bir ölçek önerdi | yanlış öneri |
| STOP_NO_SUGGESTION | SCA paftanın tamamı için öneri vermeden durdu | kapsam yok |
| ERROR | koşu başarısız | kapsam yok |

Raporlananlar:

- sonuç başına sayılar;
- yanlış = AUTO_WRONG + SUGGESTION_WRONG (K7 hedefi: 0);
- karar ya da öneri verilen planlarda doğruluk (K7 hedefi: %100);
- kapsam = (kararlar + öneriler) / planlar (K7: en az %80, ayrıca raporlanır).

İki ölçeğin `cizim_birimi_per_cm` değerleri %0,1 içinde uyuşuyorsa ölçekler eşit sayılır (öneri).

### 11.5 Süre

- SCA: plan başına geçen saniye (A koşusu; K12 için üç ölçümün medyanı); planlar üzerinde medyan, 90. yüzdelik ve en büyük değer; makine «REFERANS_MAKINE».
- İşaretleme: işaretleme kaydından plan ve işaretleyici başına dakika. Uzlaştırma: plan başına dakika.
- Elle kontrol ile SCA süresinin karşılaştırması kendi protokolündedir (`docs/dogrulama/zaman_karsilastirma_protokolu.md`) ve burada ölçülmez.

## 12. Ön kayıt

Plan seçiminden önce koordinatör «ON_KAYIT_YERI» adresine (zaman damgalı; koşudan sonra herkese açık) şunları yatırır:

1. Bu protokolün son metni ve SHA-256 değeri «ON_KAYIT_SHA256».
2. SCA sürümü (etiket, commit, arşiv SHA-256), Python sürümü, makine, komutlar, yönetmelik profilleri.
3. Puanlayıcı ve dönüştürme araçları: her dosyanın commit'i ve SHA-256 değeri; §10'daki eşikler.
4. Çözümleme planı: §11'deki ölçütler, birincil ve ikincil geçişler, bootstrap tohumu, alt gruplar, kart eşlemesi.
5. Örnekleme: uygunluk, sınırlar, tohum «TOHUM», durma kuralı, «AZAMI_PLAN», dışlama kodları.

SCA koşusundan önce: referans kilidini içeren ek (§8, 7. adım).

Kurallar:

1. Sürüm başına tek koşu. Daha iyi sonuç almak için tekrar yok.
2. Bu sürüm içinde, herhangi bir holdout sonucu görüldükten sonra SCA'da, ayarlarda, araçlarda ya da kurallarda değişiklik yok.
3. Koşudan önceki değişiklikler tarihli ve gerekçelidir, koşudan önce yatırılır. Koşudan sonra bu koşu için değişiklik yapılmaz.
4. Her sapma raporda listelenir.

## 13. Sızıntının önlenmesi

1. Holdout dosyaları, referanslar ve plan başına çıktılar hiçbir zaman bir geliştirici makinesinde, herhangi bir depoda (açık ya da özel), hata izleyicide, CI sisteminde, geliştiricilerin kullandığı ortak sürücüde ya da yapay zekâ asistanları dahil herhangi bir çevrimiçi hizmette bulunmaz. Tek istisna onay belgesinde adı geçen depolamadır.
2. SCA'yı koordinatör koşar. Geliştiriciler holdout planlarında SCA'yı hiç koşmaz.
3. Geliştiriciler yalnız yayımlanmış toplu raporu alır.
4. Hata çözümlemesi geliştiricilere yalnız sözle anlatılmış anonim kategoriler ve sayılar olarak ulaşır (örneğin "taramasız, ayrı katmandaki yuvarlak kolon: kaçırıldı, n = 4"). Holdout planlarının dosyaları, koordinatları, görüntüleri ya da handle'ları asla verilmez.
5. Düzeltmeler yalnız geliştirme ya da sentetik veriyle yapılır ve sınanır.
6. Bir holdout kümesi tek sürüme hizmet eder. Sonraki bir sürümde yeniden kullanılırsa "yeniden kullanılan holdout" diye etiketlenir ve K24'ün bağımsız tekrarı sayılmaz.
7. İşaretleyiciler, uzlaştırıcılar ve ofisler yayımdan önce örneklem planlarını geliştiricilerle konuşmaz.
8. Koordinatör depolamanın erişim kaydını tutar.

## 14. Raporlama

Bütün sonuçlar ölçüldüğü gibi yayımlanır; başarısızlıklar ve SCA'nın durduğu ya da çöktüğü planlar dahil. Şablonlar: Ek D.

Rapor içeriği:

1. Özet: SCA sürümü, tarihler, plan, ofis ve ülke sayıları; etiket (BH tamamlanmış ya da nedeniyle birlikte BH tamamlanmadı).
2. Ön kayıttan sapmalar.
3. Örneklem: adaylardan dışlamalara (kod başına) ve puanlanan planlara akış; tür ve biçime göre eleman sayıları; çizim özellikleri.
4. İşaretleyici uyumu: PSA, sınıf ve biçim için κ, birim uyumu, gerekçeye göre uzlaştırmalar.
5. Birim ve ölçek tablosu (§11.4).
6. Eleman ölçütleri (D5–D8 tabloları).
7. Süreler.
8. Kart karşılaştırması (D10 tablosu): ilgili her hedef 95 belgesinden değiştirilmeden kopyalanır; ölçülen değer ve durum yazılır: tuttu, tutmadı ya da değerlendirilemez (eleman alt sınırı sağlanmadı).
9. Sınırlar; en az §1'dekiler.
10. Veri beyanı: ne paylaşılabilir, ne paylaşılamaz (§6.4).
11. İmzalar: koordinatör ve bağımsız imzacı (K1).

## 15. Takvim ve emek

| Adım | Kim | Süre | Emek |
|---|---|---|---|
| 1. Protokolü ve araçları dondurmak (Beta 3) | proje sahibi, koordinatör | 2–4 hafta | T1–T5 araçları (§17) |
| 2. Koordinatör, işaretleyici, uzlaştırıcı bulmak; ofis onayları | proje sahibi, koordinatör | 4–12 hafta | K24: proje sahibi koordinasyonu toplam 3–5 hafta |
| 3. Seçim | koordinatör | 1 hafta | 1–2 gün |
| 4. Çift işaretleme | işaretleyiciler | 2–4 hafta | plan ve işaretleyici başına 30–60 dk (orta büyüklükte plan için benchmark kılavuzu tahmini): 30 plan × 2 işaretleme = 30–60 mühendis-saat |
| 5. Uyum ve uzlaştırma | koordinatör, uzlaştırıcı | 1–2 hafta | varsayım: plan başına 10–20 dk; 30 plan için 5–10 saat |
| 6. Referans kilidi, SCA koşusu, puanlama | koordinatör | 2–3 gün | 1–2 gün |
| 7. Rapor ve imza | koordinatör, imzacı | 2–3 hafta | 3–5 gün |
| Toplam takvim | | 3–6 ay (95 belgesi, K24); değerlendirme belgesinin tahmini 2–4 ay | |

Kritik yol (95 belgesi §7):

1. Protokol dondurulur (Beta 3).
2. Mühendisler bulunur.
3. Kör işaretleme ve uzlaştırma.
4. İlk BH (Beta 4).
5. Hata çözümlemesi; düzeltmeler yalnız geliştirme verisiyle.
6. İkinci BH ve bağımsız tekrar (V1.0).
7. Yöntem makalesi.

## 16. Mevcut taslaklardan farklar

| Mevcut belge | Bu protokol | Neden |
|---|---|---|
| `docs/dogrulama/benchmark_guide_en.md` ve `tools/benchmark.py`: referans GT_DIKEY, GT_PERDE, GT_KIRIS, GT_BOLGE katmanlarında nokta ve çizgi; eşleştirme protokolü 2 (5°, max(genişlik, 30 cm), noktanın dış hat içinde ya da 15 cm içinde olması, türden bağımsız) | `gt_olc`/`eslestirici` eşikleriyle `sca-gt/1` (2°, 10 cm, min(10 cm, kısa kenar / 2), katı sınıf); GT_KOLON, GT_PERDE, GT_KIRIS, GT_DISI üzerinde izlenen dış hatlar | 95 belgesi `sca-gt/1` der; ölçü ve biçim gerekir |
| benchmark manifestindeki `isaretleyen` alanı | yalnız kodlar | gizlilik |
| `docs/ground_truth_rehberi.md`: APPLOAD ile yüklenen işaretleme yardımcısı | yalnız standart AutoCAD komutları | ofisler eklentiye izin vermeyebilir; daha az adım |
| inceleme sonrası referans durumları (`referans_hatasi`, `dogrulanmis_ek`, …) | kilitli referans birincildir; inceleme yalnız ikincil sonuç | SCA çıktısını gördükten sonra yapılan incelemenin yanlılığından kaçınmak |
| 95 belgesi: çift işaretlemede Cohen κ ≥ 0,80 | sınıf uyumu için κ; tespit uyumu için PSA | gerçek negatif olmadan tespitte κ tanımlı değildir |
| Beta 3 görev tanımı: en az 2 ofis | koşu için en az 2; "BH tamamlanmış" için en az 10 | 95 belgesi |
| `docs/dogrulama/veri_seti_protokolu.md` | benimsendi (onay, kodlar, yayım kuralları, yayımdan önce bir kişinin okuması); A yöntemi ve düzenleme yasağı eklendi | uygulanmaz |
| `docs/dogrulama/degerlendirme_formu.md` (Likert maddeli inceleyici formu) | ayrı tester formu (`TESTER_DEGERLENDIRME_FORMU.md`) | uygulanmaz |
| `docs/dogrulama/zaman_karsilastirma_protokolu.md` | ayrı tutuldu | uygulanmaz |
| `docs/dogrulama/bulgu_inceleme_protokolu.md` | bu taslak için incelenmedi | uygulanmaz |

## 17. Dondurmadan önce açık kararlar ve gereken araçlar

Kararlar:

| No | Karar | Öneri |
|---|---|---|
| D1 | Puanlayıcı ve eşikler | §10'daki gibi `gt_olc`/`eslestirici` |
| D2 | Kesintisiz tek kesit = tek eleman | evet |
| D2b | Sınıf uyumu için κ, tespit uyumu için PSA | evet |
| D3 | Sınıf kuralı: dikdörtgende yönetmelik oranı; L/T/U'da yargı | evet |
| D4 | L/T/U kesitlerin merkezi: alan ağırlık merkezi ya da onun yerine "SCA merkezi izlenen dış hattın içinde" koşulu | önce geliştirme verisinde SCA'nın bütün yollarda (polyline, tarama, blok) hangi merkezi kullandığını denetlemek |
| D5 | Bir kirişin başka bir kirişe saplandığı yerde bölme | yalnız mesnetlerde bölmek |
| D6 | Kart karşılaştırmasında kullanılan geçiş | P ve R için `kesin`; yanında `tum_adaylar` |
| D7 | K11 ↔ M7; K4'teki "düzensiz" = L/T/U/başka | onaylamak |
| D8 | Temel ve aplikasyon planları | dışlamak (X2) |
| D9 | AB dışındaki Avrupa ülkelerinin planları AB alt kümesinde | K36 için sayılmaz |
| D10 | Ofis başına sınır; «AZAMI_PLAN»; uzlaştırma için ölçü toleransı; ölçek toleransı | 3; «AZAMI_PLAN»; 2 cm ya da %5; %0,1 |
| D11 | Kurulum DWG okuyamıyorsa DWG planlar | işaretlemeden önce AutoCAD'de DXF 2013 olarak kaydetmek; plan dosyası bu DXF olur |
| D12 | K8 için kapsam dışı pafta derlemi (en az %98'i durdurulur) | ayrı çalışma |
| D13 | K3, perde oran bandı için en az 2 bağımsız mühendisin yazılı görüşünü ister | koşudan sonra işaretleyicilere sormak; ölçülen sonuçların parçası değil |
| D14 | Saklama süresi ve yeri | «SAKLAMA_SURESI», «SAKLAMA_YERI» |

Araçlar. Hiçbiri henüz yok. Her biri geliştirme ya da sentetik veride yazılıp sınanır, sonra commit ve SHA-256 ile dondurulur:

| No | Araç |
|---|---|
| T1 | Dönüştürücü: DXF'teki GT katmanlarını ve CSV'yi `sca-gt/1`'e çevirir; denetimlerle (kapalı dış hat, yinelenen işaret, oran sınıfı ile katman karşılaştırması) |
| T2 | `gt_olc.py` ekleri: `kesit_bicimi`, `degerlendirme_disi`, `sinif_dayanagi`; türden bağımsız düşey geçiş (M2–M4); Wilson aralıkları; biçim başına çıktı; plan düzeyinde bootstrap |
| T3 | İşaretleyiciler arası uyum betiği (§8: eşleştirme, PSA, κ, uzlaştırıcı için uyuşmazlık listesi) |
| T4 | Rapor alanlarından ve durma iletilerinden birim ve ölçek sonucunu çıkaran araç (§11.4) |
| T5 | Koordinatörün koşu betiği: A ve B koşuları, süre, önceki ve sonraki SHA-256, koşu kaydı (Ek E) |

---

## Ek A. Mühendisler için işaretleme yönergesi

Arayüzü yerelleştirilmiş AutoCAD'de İngilizce komut adlarını başına alt çizgi koyarak yazın (örneğin `_BOUNDARY`).

### A.1 Başlamadan önce

1. Size bir plan kodu (örneğin B007), plan dosyası, bu ek, işaretleme kaydı ve CSV şablonu verilir.
2. Plan ve kendi kodunuzla adlandırılmış bir kopyada çalışın, örneğin `B007_M1.dwg`. Aslını hiç değiştirmeyin.
3. Planı SCA'da açmayın. SCA çıktısı aramayın. Planı koordinatör dışında kimseyle konuşmayın.
4. Başlama saatini işaretleme kaydına yazın.

### A.2 Birim ve ölçek

1. Ölçü etiketi taşıyan iki eleman seçin (örneğin "40/40" kolon ve "30/60" kiriş).
2. DIST komutuyla ya da Özellikler paletiyle ölçün.
3. Kayda yazın: çizim birimi, kâğıt ölçeği, `cizim_birimi_per_cm` ve iki ölçüm.

### A.3 Katmanlar (birinci yol)

1. GT_KOLON, GT_PERDE, GT_KIRIS ve GT_DISI katmanlarını (LAYER) kolay görülen renklerle oluşturun.
2. Aks, yazı ya da ölçü çizgileri kesitlerin üstünden geçiyorsa bu katmanları dondurun (LAYFRZ). İş bitince çözün.

### A.4 Kolonlar ve perdeler

1. Sınıfı §7.3'e göre belirleyin. Dikdörtgen: uzun kenar / kısa kenar Türkiye için ≥ 6 ise perde; Avrupa için > 4 ise perde.
2. GT_KOLON ya da GT_PERDE katmanını geçerli yapın.
3. BOUNDARY: nesne türü Polyline; kesitin içinde bir nokta seçin. Tek bir kapalı polyline'ın kesitin tamamını izlediğini denetleyin. Alan bölünürse ya da komut başarısız olursa dış hattı uç nokta yakalamalarıyla PLINE ile çizin ve C ile kapatın.
4. Yuvarlak kesitler: CIRCLE; çizili dairede merkez yakalaması, aynı yarıçap.
5. L, T, U ve başka kesitler: kesintisiz kesitin tamamının çevresinde tek kapalı dış hat. Sınıfın gerekçesini yeriyle birlikte sözle kayda yazın (örneğin "C-4 akslarındaki L kesit").
6. Her eleman için tek dış hat. Başka katların bilgi için çizilmiş elemanlarını izlemeyin.

### A.5 Kirişler

1. GT_KIRIS katmanını geçerli yapın.
2. Her açıklık için, bir mesnet yüzündeki kiriş ucunun orta noktasından öbür mesnet yüzündeki orta noktaya LINE çizin (net açıklık). Konsolda serbest uca kadar çizin.
3. Kolonlarda, perdelerde ve kirişi taşıyan kirişlerde bölün. Başka bir kirişin saplandığı yerde bölmeyin.
4. Nervürlü döşeme nervürleri kiriş değildir.

### A.6 Karar veremediğiniz kalemler

1. GT_DISI katmanını geçerli yapın ve kalemin çevresine kapalı polyline çizin.
2. Gerekçeyi kayda yazın. Seyrek kullanın.

### A.7 Bitiriş

1. Katman başına sayıları (QSELECT ya da katman süzgeci) çizimdeki etiketlerle karşılaştırın.
2. Kopyayı kaydedin.
3. WBLOCK: yalnız dört GT katmanındaki nesneleri seçin; temel nokta 0,0,0; dosya `B007_M1_GT.dwg`. Bu dosyayı açın ve DXF olarak kaydedin (SAVEAS → AutoCAD 2013 DXF). Dosyada çizim içeriği yoktur.
4. İşaretleme kaydını tamamlayın: bitiş saati, birim kaydı, türe göre sayılar, dikdörtgen olmayan kesitlerin sınıf gerekçeleri, belirsiz kalemler, sorunlar.
5. GT dosyasını ve kaydı yalnız koordinatöre gönderin.

İkinci yol (CSV): CSV şablonunu (§7.4) aynı kurallarla doldurun. Koordinatları ID komutuyla ya da Özellikler paletinden okuyun.

### A.8 İşaretleme kaydı

| Alan | Giriş |
|---|---|
| Plan kodu, işaretleyici kodu | |
| Başlama ve bitiş saati; mola dakikası | |
| Birim kaydı (§A.2) | |
| Sayılar: kolon, perde, kiriş açıklığı, değerlendirme dışı kalem | |
| Dikdörtgen olmayan kesitler: sözle yer, sınıf, gerekçe | |
| Belirsiz kalemler: sözle yer, gerekçe | |
| Dosyayla ya da yönergeyle ilgili sorunlar | |
| Beyan | "Bu planın SCA çıktısını görmedim." Tarih: |

## Ek B. Onay taslağı

### B.1 Ofis (veri sahibi)

1. Taraflar: ofis (imzalayanın görevi) ve koordinatör.
2. Amaç: SCA'nın eleman tanımasının bağımsız ölçümü. Ofisin tasarımlarının değerlendirilmesi değildir.
3. Planlar: sayı; A ya da B yöntemi; nasıl anonimleştirildikleri (§6.3).
4. Planları kimler görür: koordinatör, işaretleyiciler ve uzlaştırıcı (rolleriyle). Geliştiriciler görmez.
5. Saklama: «SAKLAMA_YERI», şifreli, erişim kaydıyla; saklama süresi «SAKLAMA_SURESI»; silme yazıyla doğrulanır.
6. Yayım: §6.4'teki gibi. Ofisin adı verilmez.
7. Geri çekme: §6.4'teki gibi.
8. Hukuki dayanak: GDPR ve KVKK ilkeleri. Hukuki görüş değildir; ofisin kendi hukuki danışmanlığı önceliklidir.
9. İmza: görev, tarih.

### B.2 İşaretleyici ve uzlaştırıcı

1. Bağımsızlık beyanı (§4'teki ölçütler); önceki SCA kullanımı (yok, beta tester olarak, başka).
2. Planlar gizlidir; çalışma kopyası dışında kopya yok; çalışma sonunda silinir.
3. Planlarla yapay zekâ asistanı ya da çevrimiçi hizmet kullanılmaz.
4. Varsa ücret: «UCRET».
5. Yalnız rol ve kod yayımlanır. Ad, ayrı yazılı izinle yalnız teşekkür bölümünde yer alır.

## Ek C. Uzlaştırma kaydı

| Plan | No | Tür | Sözle yer | M1 | M2 | Karar | Gerekçe | Not (ad yok) | Uzlaştırıcı | Tarih | Dakika |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B007 | 1 | TESPIT_M1 | B-2 ile B-3 aksları arasındaki kiriş | kiriş açıklığı | yok | M1 | ACIKLIK_KURALI | | A1 | | |

Kodlar (her dilde aynı):

| Alan | Kodlar |
|---|---|
| Tür | TESPIT_M1 (yalnız M1 işaretledi), TESPIT_M2, SINIF, BICIM, BIRIM, KIRIS_BOLME, BOYUT |
| Karar | M1, M2, YENI (yeni işaret), DISI (değerlendirme dışı) |
| Gerekçe | KOD_ORANI (yönetmelik oranı), CIZIM_TANIMI (çizimdeki adlandırma), SUREKLILIK (kesintisiz kesit), ACIKLIK_KURALI (açıklık kuralı), BU_KAT_DEGIL (bu kata ait değil), TASIYICI_DEGIL (taşıyıcı değil), OKUNAKSIZ, DIGER (başka) |

## Ek D. Sonuç tabloları

D1. Örneklem akışı

| Aday | X1 | X2 | X3 | X4 | X5 | X6 | X7 | Seçilen | Puanlanan | ÖLÇÜLMEDİ |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

D2. Örneklem bileşimi

| Ülke | Ofis | Plan | Kolon | Perde | Kiriş açıklığı | Yuvarlak | L/T/U | Başka biçim | DWG / DXF |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

D3. İşaretleyici uyumu

| Grup | Çift | PSA | Sınıf κ (2×2 tablo) | Biçim κ | Birim uyumu | Uzlaştırma |
|---|---|---|---|---|---|---|
| Düşey | | | | | | |
| Kiriş | | | uygulanmaz | uygulanmaz | | |

D4. Birim ve ölçek

| AUTO_CORRECT | AUTO_WRONG | SUGGESTION_CORRECT | SUGGESTION_WRONG | STOP_NO_SUGGESTION | ERROR | Yanlış toplamı | Doğruluk | Kapsam |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

D5. Eleman ölçütleri (M1)

| Tür | Geçiş | Referans n | TP | FP | FN | P [Wilson %95] | R [Wilson %95] | F1 [bootstrap %95] |
|---|---|---|---|---|---|---|---|---|
| KOLON | kesin | | | | | | | |
| KOLON | tum_adaylar | | | | | | | |
| PERDE | kesin | | | | | | | |
| PERDE | tum_adaylar | | | | | | | |
| KIRIS | kesin | | | | | | | |
| KIRIS | tum_adaylar | | | | | | | |

D6. Türden bağımsız düşey (M2–M5)

| Geçiş | Tespit P [Wilson] | Tespit R [Wilson] | Sınıf doğruluğu | Perde/kolon karışıklığı | Belirsiz oranı | Gerekçeli belirsiz kalemler |
|---|---|---|---|---|---|---|
| | | | | | | |

D7. Biçim başına (M6)

| Biçim | Referans n | Duyarlılık [Wilson] | Doğru sınıf [Wilson] |
|---|---|---|---|
| Dikdörtgen | | | |
| Yuvarlak | | | |
| L/T/U | | | |
| Başka | | | |

D8. Ofis ve ülke başına (M1, `kesin`): satırlar = ofis ya da ülke kodu; sütunlar = tür başına TP, FP, FN.

D9. Süre

| Ölçü | Medyan | 90. yüzdelik | En büyük | n |
|---|---|---|---|---|
| Plan başına SCA saniyesi | | | | |
| Plan başına işaretleme dakikası | | | | |
| Plan başına uzlaştırma dakikası | | | | |

D10. Kart karşılaştırması

| Kart | 95 belgesinden değiştirilmeden kopyalanan hedef | Ölçülen değer | Eleman alt sınırı sağlandı mı? | Durum (tuttu / tutmadı / değerlendirilemez) |
|---|---|---|---|---|
| K1 | | | | |

D11. Ön kayıttan sapmalar: tarih, ne, neden, etkisi.

## Ek E. Koşu kaydı (koordinatör)

| Plan | Dosya türü | Profil | A komutu | Sonuç | Öneri | B komutu | Çıkış kodları | Saniye (3 koşu) | Plan SHA-256 önce / sonra | Rapor SHA-256 | Çıktı SHA-256 | Not |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | |

---

## Bu belgedeki yer tutucular

| Yer tutucu | Anlamı |
|---|---|
| «PROTOKOL_SURUMU» | dondurmadaki protokol sürümü |
| «ON_KAYIT_YERI» | ön kaydın yatırılacağı yer |
| «ON_KAYIT_SHA256» | dondurulmuş protokolün SHA-256 değeri |
| «KOORDINATOR_ILETISIM» | koordinatörün iletişim bilgisi |
| «TOHUM» | seçim ve bootstrap için rastgele tohum |
| «OFIS_BASINA_AZAMI_PLAN» | ofis başına en çok plan (öneri 3) |
| «AZAMI_PLAN» | durma kuralındaki en çok plan sayısı |
| «SAKLAMA_YERI» | B yöntemi için şifreli depolama |
| «SAKLAMA_SURESI» | saklama süresi |
| «REFERANS_MAKINE» | SCA koşusu için belgelenmiş makine |
| «UCRET» | varsa işaretleyici ücreti |
