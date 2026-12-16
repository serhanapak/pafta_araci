# SCA Beta 3 tester değerlendirme formu

Denenen SCA sürümü: 0.2.2-beta.3. Form taslağı, 2026-12-16.

> SCA (Structural CAD Analyzer), betonarme kalıp planları için geometrik ön kontrol ve envanter aracıdır. Yapısal hesap yapmaz ve mühendis onayının yerine geçmez.

## Formun doldurulması

1. Her kişi bir form doldurur. Kurulum, görevler ve anket için yaklaşık 60–90 dakika ayırın (tahmin).
2. Yanınızda bir saat bulunsun. Bir göreve başlarken süreyi başlatın; görev bitince ya da vazgeçince durdurun.
3. Hızlı başlangıç kılavuzunu yalnız gerektiğinde kullanın ve görev tablosunda belirtin.
4. Bu forma ve eklerine hiçbir zaman gerçek proje paftası, pafta ekran görüntüsü, işveren ya da ofis adı, parsel numarası veya dosya yolu koymayın.
5. Doldurduğunuz formu «FORM_TESLIM_ADRESI» adresine gönderin.

## 1. Katılımcı

Ad gerekmez.

| Soru | Yanıt |
|---|---|
| Tester kodu (koordinatör verir) | |
| Görev | ☐ yapı (statik) mühendisi ☐ inşaat mühendisi, başka alan ☐ tekniker ya da teknik ressam ☐ akademisyen ☐ öğrenci ☐ başka: |
| Mesleki deneyim yılı | ☐ 2'den az ☐ 2–5 ☐ 6–10 ☐ 10'dan çok |
| Ayda çizdiğiniz ya da kontrol ettiğiniz betonarme kalıp planı | ☐ 0 ☐ 1–5 ☐ 6–20 ☐ 20'den çok |
| Çalıştığınız ülke | |
| Her gün kullandığınız CAD programı | |
| SCA'yı daha önce kullanma | ☐ hiç ☐ önceki bir beta ☐ SCA'ya katkı verdim (kod, belge, test verisi) |

## 2. Ortam

| Soru | Yanıt |
|---|---|
| Windows sürümü, versiyonu ve derlemesi (Ayarlar → Sistem → Hakkında ya da `winver`) | |
| 64 bit Windows | ☐ evet ☐ hayır |
| Windows görüntü dili | |
| İşlemci | |
| RAM (GB) | |
| Ekran çözünürlüğü ve ölçek (Ayarlar → Sistem → Ekran → Ölçek) | örneğin 1920×1080, %125 |
| Metin boyutu (Ayarlar → Erişilebilirlik → Metin boyutu) | % |
| Monitör sayısı | |
| AutoCAD sürümü (ya da DXF açtığınız program) | |
| Microsoft Defender dışında virüs koruması | |
| BT birimince yönetilen, kısıtlı ofis bilgisayarı | ☐ evet ☐ hayır ☐ bilmiyorum |
| Kurulum sırasında internet bağlantısı | ☐ var ☐ yok |
| SCA'da Yardım → Sistem denetimi… satırları: "Makine sınıfı", "Bellek (toplam / boş)", "Grafik (GPU)" | |

## 3. Kurulum

| Soru | Yanıt |
|---|---|
| İndirilen kurulum dosyasının adı (beklenen SCA-v0.2.2-beta.3-win-x64-setup.exe) | |
| Nereden indirdiğiniz | |
| SHA-256 denetlendi mi? | ☐ denetlenmedi ☐ tutuyor ☐ tutmuyor (durun ve bildirin) |
| İndirmede tarayıcı uyarısı | ☐ yok ☐ var, metni: |
| SmartScreen "Windows bilgisayarınızı korudu" | ☐ çıkmadı ☐ çıktı, Ek bilgi → Yine de çalıştır'ı seçtim |
| Başka güvenlik uyarısı (virüs koruması, "bilinmeyen yayımcı") | |
| Yönetici parolası ya da onayı istendi | ☐ hayır (beklenen) ☐ evet |
| Kurulum süresi: kurulum programına çift tıklamadan kurulumun bitişine (dd:ss) | |
| Kurulum programına çift tıklamadan örnek planın ilk analiz sonucuna kadar geçen süre (dd:ss; 95 belgesi K30 hedefi: en çok 5 dakika) | |
| Gördüğünüz kısayol adları (Başlat menüsü, masaüstü); beklenen SCA · Structural CAD Analyzer | |
| Hata iletileri (metni kopyalayın) | |

## 4. Görevler

Başarı: Evet = sorunsuz tamamlandı; Kısmen = bir geçici çözümle ya da bir hatadan sonra tamamlandı; Hayır = tamamlanamadı.
Kullanılan yardım: yok / hızlı başlangıç kılavuzu / F1 kullanım kılavuzu / başka bir kişi.

| No | Görev | Tamamlanma ölçütü | Başarı | Süre (dd:ss) | Kullanılan yardım | Not |
|---|---|---|---|---|---|---|
| T1 | SCA'yı kurulum programıyla kurun | SCA Başlat menüsünden açılıyor | | | | |
| T2 | Örnek plan `demo_TR.dxf` dosyasını `%LOCALAPPDATA%\Programs\SCA\demo` klasöründen (Başlat → SCA → Örnek paftalar) açın (Dosya → DXF / DWG aç…, Ctrl+O, ya da dosyayı pencereye sürükleyin) | çizim görünüyor | | | | |
| T3 | Analizi çalıştırın: araç çubuğunda "Tüm çizim = tek plan" ya da Analiz → Tüm çizimi tek kat planı olarak analiz et; Birim: "Otomatik (güvenli)" | sonuçlar "Analiz sonuçları" panelinde görünüyor | | | | |
| T4 | Sonuç panelinde kolonları, perdeleri ve kirişleri inceleyin | bir kolon, bir perde adayı ve bir kiriş seçtiniz ve her birini çizimde gördünüz | | | | |
| T5 | Çıktı çizimini ve eleman listesini dışa aktarın: Dosya → Analiz DXF'ini dışa aktar…; Dosya → Eleman listesini dışa aktar (CSV)…; CSV'yi Excel'de açın | iki dosya da var; CSV açılıyor | | | | |
| T6 | Çıktı DXF'ini AutoCAD'de açın; katmanları, renkleri ve konumları özgün dosyayla karşılaştırın (5.3 listesi) | 5.3 listesi dolduruldu | | | | |
| T7 | İsteğe bağlı: kendi tek kat kalıp planlarınızdan birini analiz edin; yalnız ofisinizin izniyle ve bir kopya üzerinde (WBLOCK) | sonuç görünüyor ya da SCA bir iletiyle duruyor | | | | |
| T8 | Süren bir analizi iptal edin: başlattıktan yaklaşık 5 s sonra durum çubuğundaki «Analizi iptal et» düğmesine basın ya da Analiz → Analizi iptal et (Esc analizi durdurmaz) | sonuçlarda "İptal edildi" satırı görünüyor | | | | |
| T9 | Arayüz dilini değiştirin (Görünüm → Dil / Language) ve geri alın | menüler değişiyor; sonuçlar kalıyor | | | | |
| T10 | Kaldırın (Ayarlar → Uygulamalar → Yüklü uygulamalar; Windows 10'da Uygulamalar ve özellikler → SCA · Structural CAD Analyzer 0.2.2-beta.3 → Kaldır) | SCA listede görünmüyor | | | | |

Görev notları:

- T4: "Sonraki belirsiz ▶" düğmesini (F3) kullanın. Örnek planda belirsiz kalem olmamalı. Kendi planınızda (T7) varsa, sonuç panelinden birine ulaşmak için gereken tık sayısını yazın (95 belgesi K26 hedefi: en çok 2 tık). Tık: ____
- T5: Bu sürümde pencereden tam raporu dışa aktarma yoktur; eleman listesi CSV'dir. Çıktı DXF ayrı bir dosyadır; koşudan koşuya bayt bayt aynı değildir, bu beklenen bir durumdur.
- T7: SCA'nın seçtiği birimi ya da size ne sorduğunu yazın. Sorunları yalnız sözle anlatın (örneğin "B-2 ile B-3 aksları arasındaki 25/50 kiriş eksik").
- T8: İptale bastıktan "İptal edildi" satırı görünene kadar geçen saniyeyi yazın: ____ s. Bilinen durum: büyük planlarda yaklaşık 12 s'ye kadar sürebilir. Örnek planda analiz iptal etmeden bitebilir; o zaman "çok hızlı" yazın ve varsa kendi planınızla (T7) deneyin.
- T9: Değişimin kaç saniye sürdüğünü yazın: ____ s.
- T10: Kaldırdıktan sonra denetleyin, evet ya da hayır yazın:
  - Başlat menüsü kısayolu kalktı: ____
  - Kurulum klasörü `%LOCALAPPDATA%\Programs\SCA` kalktı: ____
  - Veri klasörü `%LOCALAPPDATA%\Structural CAD Analyzer` hâlâ duruyor: ____ (beklenen: kaldırma programı bunları silmek isteyip istemediğinizi sorar; varsayılan yanıt Hayır'dır ve veriler saklanır)

## 5. Örnek plan için doğruluk listesi

Beklenen değerler README'den ve örnek planın kendi dosyalarından (`ornek_pafta/demo`) alındı.

### 5.1 SCA'da: `demo_TR.dxf`, yönetmelik TBDY 2018 (varsayılan)

| Denetim | Beklenen | Görülen | Tamam mı? |
|---|---|---|---|
| Birim | cm, otomatik seçilir; durum çubuğu "BİRİM: cm" ile başlar | | |
| Özet satırında düşey eleman | 20 | | |
| Kolon (KOLON) | 18; camgöbeği, sürekli dış hat; 40×40; S1–S18 etiketleri | | |
| Perde adayı (PERDE_ADAYI) | 2; mor, sürekli dış hat; 25×300; P1 ve P2 etiketleri; biri 2/B akslarında X yönünde, biri 4/C akslarında Y yönünde | | |
| Belirsiz düşey eleman | 0 | | |
| Güvenilir (eşlenmiş) kiriş | 31; yeşil, sürekli; 30/60; K101–K131 etiketleri; 16'sı X yönünde, 15'i Y yönünde | | |
| Belirsiz kiriş | 0 | | |
| Ayrıntılar satırı (geliştirme ekran görüntüsü; yalnız bilgi için, kabul değeri değil) | "0 hata, 11 uyarı, 2 not" | | |
| Kaynak dosya değişmedi (isteğe bağlı: önce ve sonra PowerShell'de `Get-FileHash`) | aynı SHA-256 | | |

Örnek planın aksları: 1–5 aksları X = 0, 500, 950, 1450, 1900 cm'de; A–D aksları Y = 0, 450, 900, 1350 cm'de.

### 5.2 İsteğe bağlı: öbür örnek planlar

Analizden önce Analiz → Yönetmelik → "EN 1998-1:2004 (Eurocode 8, deneysel)" seçin. Varsayılan TBDY 2018 ile bu Avrupa planlarının kirişleri eşleştirilmez.

| Dosya | Dosyadaki birim | Beklenen (kolon / perde / güvenilir kiriş / belirsiz) | Görülen |
|---|---|---|---|
| `demo_IT.dxf` | cm | 18 / 2 / 31 / 0 | |
| `demo_ES.dxf` | m | 18 / 2 / 31 / 0 | |
| `demo_SV.dxf` | mm | 18 / 2 / 31 / 0 | |

Örneğin çalıştırma betiği bu sayılara birim zorlamadan ulaştı. Pencerenin bu dosyalarda birimi kendisi seçip seçmediği denetlenmedi; gördüğünüzü yazın.

### 5.3 AutoCAD'de çıktı DXF'i (T6 görevi)

SCA penceresindeki renkler görüntü renkleridir. Çıktı DXF'i aşağıdaki katman renklerini kullanır.

| Denetim | Beklenen | Görülen | Tamam mı? |
|---|---|---|---|
| Özgün katmanlar duruyor: AKS, KIRIS, KOLON, PERDE, YAZI | evet; bir geliştirme sürümünün Kaynak katmanlar panelinde AKS 18, KIRIS 93, KOLON 18, PERDE 2, YAZI 21 nesne görünüyordu | | |
| KIRIS_EKSEN katmanı | eklendi; renk 2 (sarı); kiriş eksenleri; sayı: ____ | | |
| PERDE_EKSEN katmanı | eklendi; renk 4 (camgöbeği); perde eksenleri; sayı: ____ | | |
| AKS_TAHMIN katmanı | yalnız Analiz → Tahmini aksları DXF'e yaz (AKS_TAHMIN) açıksa; renk 3 (yeşil), DASHED | | |
| Konumlar | üç noktada (iki kolon köşesi, bir aks kesişimi) ID komutu özgün dosyada ve çıktıda aynı koordinatı veriyor | | |
| Özgün nesneler | hepsi duruyor; yalnız bulgu olarak listelenenler değişmiş ya da eksik olabilir: kapatılan açık kolon dış hatları (`KOLON_ACIK_KAPATILDI`), kaldırılan geçersiz ya da yinelenen kolon dış hatları (`KOLON_GECERSIZ`, `KOLON_CAKISIK`), üst üste binen kiriş çizgileri (`KIRIS_CAKISIK`) ve sıfır uzunluklu kiriş çizgileri (`KIRIS_SIFIR_BOY`). Bir katmandaki nesne sayısı farkı bu bulguların toplamına eşit mi: ____. Başka her farkı yazın. | | |
| Kaynak dosya | değişmedi; çıktı ayrı bir dosya | | |

## 6. Sistem Kullanılabilirlik Ölçeği (SUS)

Bu ölçek, standart İngilizce SUS maddelerinin bu beta için yapılmış birebir çevirisidir. Geçerliği sınanmış bir Türkçe uyarlama değildir; sonuçlar bu kayıtla raporlanır.

Görevlerden hemen sonra, uzun düşünmeden yanıtlayın. Her ifade için bir kutu işaretleyin. Bir ifadeyi yanıtlayamıyorsanız 3'ü işaretleyin.
1 = kesinlikle katılmıyorum, 5 = kesinlikle katılıyorum. "Bu sistem" SCA'dır.

| No | İfade | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | Bu sistemi sık sık kullanmak isteyeceğimi düşünüyorum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2 | Sistemi gereksiz yere karmaşık buldum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3 | Sistemin kullanımının kolay olduğunu düşündüm. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4 | Bu sistemi kullanabilmek için teknik bir kişinin desteğine ihtiyaç duyacağımı düşünüyorum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 5 | Bu sistemdeki çeşitli işlevlerin iyi bütünleştirildiğini düşündüm. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 6 | Bu sistemde çok fazla tutarsızlık olduğunu düşündüm. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 7 | Çoğu kişinin bu sistemi kullanmayı çok çabuk öğreneceğini tahmin ediyorum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 8 | Sistemi kullanmayı çok zahmetli buldum. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 9 | Sistemi kullanırken kendimden çok emin hissettim. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | Bu sistemle çalışmaya başlamadan önce birçok şey öğrenmem gerekti. | ☐ | ☐ | ☐ | ☐ | ☐ |

Puanlama (koordinatör yapar):

1. Tek numaralı maddeler (1, 3, 5, 7, 9): puan − 1.
2. Çift numaralı maddeler (2, 4, 6, 8, 10): 5 − puan.
3. On değeri toplayın (0–40) ve 2,5 ile çarpın. Sonuç: 0–100.

SUS puanı: ____

95 belgesindeki K25 hedefi: en az 5 mühendisle görev başarısı en az %90 ve SUS puanı en az 80.
Ölçeğin kaynağı: Brooke, J. (1996). SUS: a "quick and dirty" usability scale. P. W. Jordan, B. Thomas, B. A. Weerdmeester ve I. L. McClelland (ed.), Usability Evaluation in Industry, s. 189–194. Londra: Taylor & Francis.

## 7. Puanlamalar ve açık uçlu sorular

| No | Soru | Yanıt |
|---|---|---|
| R1 | Sonuçlar (sonuç paneli ve CSV) işinizde ne kadar kullanılabilir? 1 = kullanılamaz, 5 = olduğu gibi kullanılabilir (95 belgesi K27 hedefi: en az 4) | ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 |
| R2 | Belirsiz işaretleri neyi elle denetleyeceğinize karar vermenize yardım etti mi? 1 = hiç, 5 = çok | ☐ 1 ☐ 2 ☐ 3 ☐ 4 ☐ 5 |
| R3 | Ofisinizde kalıp planlarını denetlerken SCA'yı kullanır mısınız? | ☐ evet ☐ belki ☐ hayır |
| S1 | SCA'nın yapmasını beklediğiniz ama yapmadığı ne oldu? | |
| S2 | En az güvendiğiniz sonuç hangisiydi, neden? | |
| S3 | Arayüzdeki hangi sözcük ya da iletiler anlaşılmazdı? Aynen yazın. | |
| S4 | SCA işinizin hangi adımında yararlı olur, olur mu? | |
| S5 | SCA'yı gerçek projelerde kullanmanız için nesi eksik? | |
| S6 | Eklemek istediğiniz başka bir şey var mı? | |

## 8. Sorun bildirimi

Her sorun için bu tabloyu bir kez kopyalayın.

| Alan | Giriş |
|---|---|
| Sorun numarası | |
| Görev (T1–T10) | |
| Yeniden üretme adımları | 1. … 2. … 3. … |
| Beklenen | |
| Gerçekleşen | |
| Ne sıklıkla | ☐ her zaman ☐ bazen ☐ bir kez |
| Etkisi | ☐ testi durduruyor ☐ yanlış sonuç ☐ görünüş |
| Ekran görüntüsü | yalnız örnek planın ya da kendi çizdiğiniz bir çizimin |
| Günlük dosyası | Yardım → Hata günlüğü klasörünü aç → `hatalar.log` (boş değilse `cokme.log` da). SCA çizim yolunu `<drawing>`, ev klasörünüzü `~` ile değiştirir; yine de göndermeden önce dosyayı okuyun. |
| SCA sürümü (Yardım → SCA hakkında) | |
| Tarih ve saat | |

Herkese açık hata bildirimi: GitHub'daki "Beta feedback" konu şablonu (https://github.com/serhanapak/pafta_araci/issues/new/choose) ya da «GERI_BILDIRIM_KANALI». Orada da aynı kural geçerlidir: gerçek pafta, pafta ekran görüntüsü, ad, parsel numarası ya da dosya yolu yok.

## 9. Onay

| İfade | Evet | Hayır |
|---|---|---|
| Bu form, adım olmadan, SCA projesine iletilebilir ve herkese açık raporlarda adsız olarak alıntılanabilir. | ☐ | ☐ |
| Koordinatör yanıtlarım hakkında benimle iletişime geçebilir. | ☐ | ☐ |
| Hiçbir gerçek proje paftası, pafta ekran görüntüsü, işveren ya da ofis adı, parsel numarası ve dosya yolu eklemedim. | ☐ | ☐ |

Tester kodu: ________ Tarih: ________

---

## Bu belgedeki yer tutucular

| Yer tutucu | Anlamı |
|---|---|
| «FORM_TESLIM_ADRESI» | formun gönderileceği yer |
| «GERI_BILDIRIM_KANALI» | varsa herkese açık olmayan geri bildirim kanalı |
