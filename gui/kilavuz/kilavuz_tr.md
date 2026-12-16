# SCA Kullanım Kılavuzu

> **Lütfen yalnızca tek kata ait betonarme kalıp planını yükleyiniz. Mimari planların, kesitlerin, donatı detaylarının veya karma paftaların yüklenmesi hatalı analiz sonuçlarına neden olabilir.** Kalıp planını AutoCAD'de ayrı bir DWG/DXF dosyasına aktararak (WBLOCK) hazırlamak kullanıcının sorumluluğundadır.

SCA (Structural CAD Analyzer), betonarme kat kalıp planlarında **kolon**, **perde** ve **kiriş** adaylarını DXF/DWG çiziminden bulur. Geometriye ve paftadaki yazılara bakar.

Sonuçlar **adaydır**. Bir mühendis bakmadan proje, metraj veya yönetmelik kararı için kullanmayın.

## İçindekiler

1. Program ne yapar, ne yapmaz
2. Hızlı başlangıç
3. Pencere düzeni
4. Çizim açma
5. Analiz bölgesini seçme
6. Birim ve ölçek
7. Katmanlar
8. Analiz ve sonuçlar
9. Sınıfların anlamı
10. Yönetmelik profili
11. Dışa aktarma
12. Klavye ve fare
13. Sık karşılaşılan durumlar
14. Komut satırı
15. Gizlilik ve güvenlik

## 1. Program ne yapar, ne yapmaz

**Yapar**
- Seçtiğiniz kat planında kolon kesitlerini (dikdörtgen, daire, L/T/U gibi bileşik kesitler) bulur. Kısa ve uzun kenarlarını ölçer.
- Düşey elemanları **kolon adayı** ya da **perde adayı** olarak ayırır. Ayrım, kesitin uzun kenar / kısa kenar oranına ve paftadaki etiketlere (S1, P3, SW2, PB…) dayanır.
- Kiriş çizgi çiftlerini bulur; kiriş etiketlerini (K101 25/60 gibi) ve genişliklerini eşleştirir.
- Aksları ve aks etiketlerini okur. Kaynakta aks yoksa kolon merkezlerinden aks tahmini yapar.
- Çizim birimini (mm / cm / m) kesit ölçülerinden ve kolon etiketlerinden kontrol eder.
- Sonucu ayrı bir DXF olarak (işaretli çizim) ve CSV tablosu olarak verir.

**Yapmaz**
- Kaynak DWG/DXF dosyasını **asla değiştirmez**. Her çıktı ayrı bir dosyadır.
- Statik hesap, donatı kontrolü veya yönetmelik uygunluk kararı vermez.
- Mimari plan, kesit, detay ve tablo paftalarını kat planı gibi saymaz. Uyarı verir.
- Kirişin perdeye değip değmediğini uç kontur listesinde göstermez: bu liste yalnız **kolon** rolündeki katmanları arar, perde katmanlarını aramaz. Listede perde olmaması temas olmadığı anlamına gelmez. Temas geometrik bir gözlemdir, mesnet doğrulaması değildir.
- Blok içindeki etiketlerden ölçek önerisi çıkarmaz. Böyle paftalarda birimi elle seçin ya da kalibre edin.
- Farklı ölçekli plan ve detayların bir arada olduğu (karma) paftayı tek ölçekle doğru ölçmez: ölçek önerisi çelişki görürse durur. Analiz bölgesini tek bir kat planıyla sınırlayın.

## 2. Hızlı başlangıç

1. **Dosya → DXF / DWG aç…** (Ctrl+O). Dosyayı pencereye sürükleyip bırakmak da olur.
2. Paftada birden çok kat planı varsa araç çubuğundaki **Plan listesinden** birini seçin. Liste yoksa **1 · Bölge seç** ile bir kat planının çevresine dikdörtgen çizin.
3. **2 · Bölgeyi analiz et** düğmesine basın.
4. Önce sonuç panelindeki **Özet** satırını okuyun. Bir sonuç satırına çift tıklayınca çizim o elemana yakınlaşır.
5. **Dosya → Eleman listesini dışa aktar (CSV)** veya **Analiz DXF'ini dışa aktar** ile sonucu kaydedin.

## 3. Pencere düzeni

- **Orta alan:** çizim. Tekerlek imlecin olduğu yere yakınlaştırır; orta tuşla sürükleme kaydırır.
- **Sol: Kaynak katmanlar**
  - Üstteki *Analiz katman girdileri* her rol için (Kolonlar, Kirişler, Perdeler, Akslar) hangi katmanın kullanılacağını belirler. *Otomatik* çoğu paftada yeterlidir.
  - Alttaki katman ağacı **yalnızca görünürlüğü** değiştirir; analize etkisi yoktur.
  - Katmana sağ tıklayınca *Yalnız bu katmanı göster* gelir (AutoCAD'deki LAYISO gibi).
- **Sağ: Özellikler**: seçili nesnenin veya sonucun ayrıntıları.
- **Alt: Analiz sonuçları**: özet, eleman listesi, bulgular. Ctrl+F sonuçlarda arama yapar.
- **Durum çubuğu**: imleç koordinatı (ham çizim birimi), birim durumu, seçili bölge, açık dosya. Çizim okunurken ya da analiz edilirken koordinatın yerinde ilerleme ve geçen süre görünür; analiz sürerken yanında **Analizi iptal et** düğmesi çıkar. Kısa iletiler (sıradaki adım, dışa aktarma sonucu) de burada görünür.
- **Görünüm → Tema:** pencere renkleri *Sistemi izle*, *Açık* veya *Koyu*; seçim kaydedilir. Çizim alanının zemini ayrı bir seçenektir: **Görünüm → Çalışma alanı →** *Açık* veya *Koyu*.
- **İlk açılış:** program ilk kez açıldığında *Hızlı başlangıç* bir kez gösterilir; sonra *Yardım* menüsünden açılır.

## 4. Çizim açma

- **DXF** doğrudan okunur.
- **DWG** için programla gelen ACadSharp okuyucusu dosyayı geçici bir DXF'e çevirir. Kaynak DWG'ye yazılmaz. Okuyucu bulunamazsa program bunu söyler; DWG'yi AutoCAD'de DXF olarak kaydedip açabilirsiniz.
- **Dosya → Son açılanlar** son açılan sekiz dosyayı tutar.
- **Görünüm → Çizim bilgisi…** katman sayısını, nesne türlerini ve birim başlığını ($INSUNITS) gösterir.

## 5. Analiz bölgesini seçme

Bir pafta çoğunlukla birkaç kat planı, kesit, detay ve tablo içerir. Program yalnız **seçtiğiniz bölgedeki** nesneleri analiz eder. Bölgenin sınırını kesen nesneler dışarıda kalır.

- **Plan listesi:** "… KAT KALIP PLANI" gibi başlıklar ve üstlerindeki kolonlar bulunursa planlar araç çubuğunda listelenir. Birini seçince çerçevesi işaretlenir. Analizden önce çerçevenin planı tam kapsadığını kontrol edin.
- **1 · Bölge seç:** çizimde bir dikdörtgen sürükleyin. Esc iptal eder.
- **Tüm çizim = tek plan:** dosyada yalnız bir kat planı varsa bölge seçmeden bütün çizimi analiz eder.

Bölge seçilmezse ve dosya tek plan olarak işaretlenmezse program fiziksel ölçü üretmez. Karışık bir paftada kesit ve detay çizimleri kolon gibi sayılabileceği için böyle davranır.

## 6. Birim ve ölçek

Araç çubuğundaki **Birim** kutusu:

- **Otomatik (güvenli):** birim, DXF başlığından ve ölçülen kesitlerden çıkarılır. İkisi çelişirse ya da kanıt yetmezse analiz durur ve ne bulduğunu söyler.
- **mm / cm / m:** birimi siz seçersiniz. Sonuçlarda bu bir *kullanıcı varsayımı* olarak görünür.

**Kâğıt ölçeği (ör. 1/50, kâğıt metresi):** Bazı paftalar kâğıt üzerinde metre biriminde çizilir; 1/50 ölçekte 30 cm'lik kolon 0,006 birim görünür. Program böyle bir durumda kolon etiketlerini (S1 30/60 gibi) okuyarak ölçeği önerir. Öneriyi **yalnızca antetteki ölçekle uyuşuyorsa** kabul edin.

**Kalibre et:** ölçüsünü bildiğiniz iki nokta seçip gerçek uzunluğu girersiniz. Uç nokta ve orta nokta yakalama vardır. Kalibrasyon yalnız seçili bölge için geçerlidir ve dosyanın parmak izine (SHA-256) bağlı saklanır. **Kalibrasyonu temizle** etkin ölçeği kaldırır.

## 7. Katmanlar

Program kolon, kiriş, perde ve aks katmanlarını adlarından ve içeriklerinden kendisi bulmaya çalışır (KOLON, COLUMN, PILAR, PERDE, WALL, KIRIS, BEAM, AKS, GRID…).

Otomatik seçim yanlışsa sol paneldeki *Analiz katman girdileri* bölümünden doğru katmanı seçin. Bu seçim bir sonraki analizde kullanılır.

Bazı Sta4CAD paftalarında katmanlar kalem numarasına göre adlandırılır (PENC1, PENC2…). Program bu paftalarda kolonları LINE dikdörtgenlerinden ve işaret noktalarından bulur; kiriş katmanını kiriş etiketlerinin bulunduğu katmandan çıkarır.

## 8. Analiz ve sonuçlar

**2 · Bölgeyi analiz et** analizi arka planda çalıştırır. Uzun sürerse **Analizi iptal et** (durum çubuğundaki düğme ya da Analiz → Analizi iptal et) güvenli bir noktada durdurur.

Sonuç panelinde:
- **Özet:** kolon adayı, perde adayı, sınırda inceleme, belirsiz ve kiriş sayıları; birim ve ölçek durumu.
- **Eleman listesi:** her eleman için etiket, kesit (kısa × uzun), oran, sınıf ve gerekçe. Satıra çift tıklayınca çizim o elemana gider.
- **Sonraki belirsiz ▶ / ◀ Önceki belirsiz** (F3 / Shift+F3): belirsiz ve sınır incelemesi gereken kayıtlar arasında sırayla gezer, çizimi o kayda yakınlaştırır. Elle kontrol için bu sırayı izleyin.
- **Kontrol sütunu:** satıra sağ tıklayıp ya da Ctrl+1 / Ctrl+2 ile sonucu **doğru (✓)** veya **yanlış (✗)** işaretleyin; Ctrl+0 işareti kaldırır. İşaretler bu bilgisayarda, çizimin parmak iziyle (SHA-256) saklanır; aynı çizim yeniden analiz edildiğinde geri gelir. Dosya adı ya da çizim içeriği kaydedilmez.
- **Bulgular:** birim çelişkisi, eşleşmeyen etiket, aynı yere çizilmiş nesneler gibi uyarılar.
- **Katman kaplamaları:** kolon, perde, kiriş ve aks sonuçlarının görünürlüğü ayrı ayrı açılıp kapanır. *Görünüm → Sonuçların arkasında kaynak çizimi soluklaştır* sonuçları öne çıkarır.

## 9. Sınıfların anlamı

| Sınıf | Anlamı |
|---|---|
| Kolon adayı | Kesit oranı kolon sınırında; etiket veya geometri kolonu destekliyor. |
| Perde türü adayı | Kesit oranı perde sınırını aşıyor (TBDY 2018'de ≥ 6) ya da perde etiketi/detayı var. |
| Sınır incelemesi gerekli | Oran eşiğe çok yakın veya kanıtlar çelişiyor; elle bakın. |
| Belirsiz | Geometri kapalı bir kesit olarak doğrulanamadı ya da yeterli kanıt yok. |

Kirişler için:
- **Kaynak çizim etiketi eşleşti:** kiriş etiketi aynı katmanda ve kirişin bandı içinde tek başına bulundu.
- **Çift çizgi geometrisi:** paralel çizgi çifti bulundu ama etiketi yok.

Her satırın **gerekçe** sütunu, kararın hangi kanıta dayandığını yazar.

## 10. Yönetmelik profili

**Analiz → Yönetmelik** menüsünden seçilir. Bir sonraki analizde geçerli olur.

**Avrupa paftaları** (`demo_IT.dxf`, `demo_ES.dxf` ve `demo_SV.dxf` örnek paftaları dahil): analizden önce burada **EN 1998-1**'i seçin. Avrupa kiriş etiketleri (T, V ve B aileleri) ve perde katman adları (ör. BETONGVAGG, Stahlbetonwand, MURO + HA) yalnız bu profilde tanınır; varsayılan profilde böyle bir paftada hiç eşlenmiş kiriş çıkmayabilir.

- **TBDY 2018 (Türkiye Bina Deprem Yönetmeliği, 2018)**, varsayılan. Perde tanımı: uzun kenar / kalınlık **en az 6** (7.6.1.2). Tam 6,0 oran perde adayıdır. Kolon kısa kenarı ön kontrolü 300 mm, dairesel kolon çapı 350 mm (7.3.1.1).
- **EN 1998-1:2004 (Eurocode 8, deneysel)**. Perde: lw/bw **4'ten büyük** (5.1.2). DCH kolon kesit ön kontrolü 250 mm (5.5.1.2.2). Avrupa paftalarıyla henüz doğrulanmadı.
  *Eurocode* adı dillere göre değişir; standart her ülkede aynı numarayla ulusal kuruluşça yayımlanır: TS EN 1998-1 (Türkiye), DIN EN 1998-1 (Almanya, "Eurocode 8"), NF EN 1998-1 (Fransa, "Eurocode 8"), UNI EN 1998-1 (İtalya, "Eurocodice 8"), UNE-EN 1998-1 (İspanya, "Eurocódigo 8"), SS-EN 1998-1 (İsveç, "Eurokod 8"). Ulusal Ek (NA) değerleri bu programda kullanılmaz.

Kolon boyutu ön kontrolleri *uygunsuzluk kararı değildir*. Elemanın fiziksel sınıfı ve süneklik düzeyi paftadan bilinemez.

## 11. Dışa aktarma

- **Analiz DXF'ini dışa aktar…:** kaynak çizim ve onun üstünde ayrı katmanlarda işaretlenmiş sonuçlar. Kaynak dosyanın üzerine yazılmaz.
- **Eleman listesini dışa aktar (CSV)…:** her eleman bir satır. Sütun başlıkları arayüz dilindedir. Excel, LibreOffice veya Numbers ile açılır.
- **Kontrol işaretlerini dışa aktar (JSON)…:** bu çizimde işaretlediğiniz doğru/yanlış sonuçlar, satır bilgileriyle birlikte. Dosya adı yazılmaz; çizim parmak iziyle (SHA-256) tanınır. Programın doğruluğunu ölçmek için kullanılır.
- **Tahmini aksları DXF'e yaz (AKS_TAHMIN):** kaynakta aks yoksa kolon merkezlerinden tahmin edilen aksları ayrı bir katmana ekler.

## 12. Klavye ve fare

| Tuş | İşlev |
|---|---|
| Ctrl+O | Çizim aç |
| F | Çizimi sığdır |
| + / − | Yakınlaştır / uzaklaştır |
| Tekerlek | İmlecin olduğu yere yakınlaştır |
| Orta tuşla sürükleme | Kaydır |
| Esc | Etkin işlemi (bölge seçimi, kalibrasyon) iptal et |
| Ctrl+F | Sonuçlarda ara |
| Satıra çift tıklama | Elemana yakınlaş |
| F3 / Shift+F3 | Sonraki / önceki belirsiz kayıt |
| Ctrl+1 / Ctrl+2 / Ctrl+0 | Seçili sonucu doğru / yanlış işaretle, işareti kaldır |
| F1 | Bu kılavuz |
| Ctrl+Q | Çık |

## 13. Sık karşılaşılan durumlar

**"Birim belirlenemedi"**
DXF başlığı ile kesit ölçüleri uyuşmuyor. Antetteki ölçeğe bakıp birimi elle seçin ya da kalibre edin.

**Kolon sayısı çok fazla**
Bölge muhtemelen bir kesit, detay veya kolon tablosunu da içeriyor. Bölgeyi yalnız kat planına daraltın.

**Kiriş bulunmadı**
Kiriş katmanı otomatik bulunamamış olabilir. Sol panelden *Kirişler* için doğru katmanı seçin.

**Perde tek çizgi olarak çizilmiş**
Tek çizgi perde kalınlığını doğrulamaz. Böyle kayıtlar belirsiz kalır; perde sayısına katılmaz.

**Pafta bir detay veya tablo paftası**
Program bunu başlıklardan anlarsa uyarır. SCA kat kalıp planlarını analiz eder.

**DWG açılmıyor**
DWG'yi AutoCAD'de DXF (2013 veya sonrası) olarak kaydedip açın.

## 14. Komut satırı

Masaüstü programı olmadan da analiz yapılabilir:

```
pafta-gui --dil tr                                  # arayüzü belirli bir dille aç
pafta-temizle plan.dxf sonuc.dxf --tek-plan         # tek planlı dosya
pafta-temizle pafta.dxf sonuc.dxf --bolge X1 Y1 X2 Y2 --birim cm
pafta-temizle pafta.dwg sonuc.dxf --dwg-okuyucu acadsharp --tek-plan
pafta-temizle plan.dxf sonuc.dxf --tek-plan --yonetmelik EN1998-1 --json
pafta-temizle plan.dxf sonuc.dxf --tek-plan --etiket-olcegi
```

`--bolge` dünya koordinatlarında analiz bölgesidir. `--etiket-olcegi` kolon etiketlerinden okunan ölçeği onaylar. `--json` raporu JSON olarak yazar.

`SCA_MOTOR_DILI` ortam değişkeni motor iletilerinin dilini seçer: tr, en, de, fr, it, es, sv.

## 15. Gizlilik ve güvenlik

- Çizimler bilgisayarınızdan dışarı **gönderilmez**. İnternet bağlantısı gerekmez.
- Kaynak dosya salt okunur açılır. Analizden önce ve sonra dosyanın parmak izi karşılaştırılabilir.
- Ayarlar (dil, son dosyalar, pencere düzeni) yalnız bu bilgisayarda saklanır.
- Beklenmedik bir hata ya da çökme olursa ayrıntısı yerel bir **hata günlüğüne** yazılır (**Yardım → Hata günlüğü klasörünü aç**). Günlükte çizimin yolu ve adı `<drawing>` ile, kullanıcı klasörü `~` ile değiştirilir; hiçbir yere gönderilmez. Hata bildirirken bu dosyayı ekleyebilirsiniz.
