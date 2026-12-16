# SCA Beta 3 testerler için kısa kullanım kılavuzu

SCA sürümü 0.2.2-beta.3. Taslak, 2026-12-16.

> Geometrik ön kontrol; yapısal hesap ve mühendis onayı yerine geçmez.

## 1. SCA nedir, ne değildir

| SCA | SCA değildir |
|---|---|
| tek bir katın betonarme kalıp planını okur (DXF ya da birlikte gelen okuyucuyla DWG) | yapısal analiz ya da tasarım yazılımı |
| kolonların (dikdörtgen, yuvarlak, L/T/U), perde adaylarının ve kirişlerin envanterini çıkarır | yönetmeliğe uygunluk denetimi ya da mühendis onayı |
| tahmin etmek yerine elemanı belirsiz işaretler | mimari plan, kesit, donatı detayı ya da karma pafta aracı |
| sonuçları ayrı bir DXF'e ve eleman listesine yazar; kaynak çizim hiç değişmez | doğrulanmış eleman kaynağı: programın deyişiyle "Sayılar geometrik adaylardır, doğrulanmış elemanlar değil." |

Girdi standardı (README): "Lütfen yalnızca tek kata ait betonarme kalıp planını yükleyiniz. Mimari planların, kesitlerin, donatı detaylarının veya karma paftaların yüklenmesi hatalı analiz sonuçlarına neden olabilir."

## 2. Sistem gereksinimleri

| Kalem | Gereksinim |
|---|---|
| Windows | Windows 10 (1809 ya da sonrası) veya Windows 11, 64 bit |
| Gerekmeyen | Python, .NET, yönetici hakkı (kurulum programı yalnız sizin kullanıcınıza kurar) |
| Bellek | tek kat planları, README'nin çok büyük bir DWG (yaklaşık 150.000 nesne) için bildirdiği yaklaşık 2 GB tepe değerinden çok daha azını ister |
| Disk alanı | «KURULUM_BOYUTU» |
| Desteklenmeyen | CrossOver ya da Wine altında çalıştırmak |
| Çıktıyı denetlemek için | AutoCAD ya da DXF açan başka bir program |

## 3. Kurulum

1. SCA-v0.2.2-beta.3-win-x64-setup.exe dosyasını ve `.sha256` dosyasını «INDIRME_ADRESI» adresinden indirin. Tarayıcınız dosyanın sık indirilmediği uyarısını verirse, dosyayı yalnız bu adresten geldiyse tutun.
2. SHA-256 değerini denetleyin (önerilir). PowerShell'de:
   `Get-FileHash "$env:USERPROFILE\Downloads\SCA-v0.2.2-beta.3-win-x64-setup.exe" -Algorithm SHA256`
   Hash değeri «SHA256_DEGERI» ile aynı olmalıdır (`.sha256` dosyasında da yazar). Farklıysa dosyayı çalıştırmayın; koordinatöre bildirin. PowerShell kullanmadan: elinizdeki bir özet aracı (örneğin 7-Zip → CRC SHA → SHA-256).
3. Kurulum programına çift tıklayın.
4. Program kod imzalı değildir; Windows "Windows bilgisayarınızı korudu" uyarısını gösterebilir. Yalnız SHA-256 tuttuysa: Ek bilgi → Yine de çalıştır. SmartScreen'i ya da Defender'ı kapatmayın. Ofisiniz imzasız programlara izin vermiyorsa durun ve koordinatöre bildirin.
5. Kurulum adımlarını izleyin. Program yalnız sizin kullanıcınıza kurulur; yönetici parolası gerekmemelidir. Windows parola isterse durun ve tester formuna yazın.
6. SCA'yı Başlat menüsünden açın: SCA · Structural CAD Analyzer.

## 4. İlk açılış

- Boş pencere girdiyi anlatır: bir dosya = bir kat = bir plan; WBLOCK ile hazırlanır, sonra Dosya → DXF / DWG aç… (Ctrl+O).
- Dil: Görünüm → Dil / Language (yedi dil). Tema: Görünüm → Tema.
- Yardım → Kullanım kılavuzu… (F1) tam kılavuzu açar. Yardım → Hızlı başlangıç… kısa sürümü gösterir.

## 5. Örnek planı açma ve analiz

> **Avrupa planları:** Avrupa'dan gelen planlarda, `demo_IT`, `demo_ES` ve `demo_SV` örnekleri dahil, analizden ÖNCE Analiz → Yönetmelik → "EN 1998-1:2004 (Eurocode 8, deneysel)" seçin. Varsayılan TBDY 2018 ile bu planların kirişleri eşleştirilmez. Seçim bir sonraki analizde geçerli olur.

1. Dosya → DXF / DWG aç… (Ctrl+O) → `%LOCALAPPDATA%\Programs\SCA\demo` klasörü → `demo_TR.dxf` (Başlat → SCA → Örnek paftalar aynı klasörü açar). Dosyayı pencereye sürükleyebilirsiniz de.
2. Araç çubuğunda Birim'i "Otomatik (güvenli)" bırakın.
3. "Tüm çizim = tek plan" düğmesine tıklayın (ya da Analiz → Tüm çizimi tek kat planı olarak analiz et).
4. "Analiz sonuçları" panelini bekleyin. `demo_TR.dxf` için beklenen: birim cm (otomatik), 18 kolon, 2 perde adayı, 31 güvenilir kiriş, 0 belirsiz.
5. Yönetmelik: Analiz → Yönetmelik → "TBDY 2018" (varsayılan) ya da "EN 1998-1:2004 (Eurocode 8, deneysel)". `demo_IT`, `demo_ES` ve `demo_SV` örnekleri EN 1998-1 içindir.
6. Kendi planınızda SCA durup birim sorarsa, Birim'den planın gerçekten çizildiği birimi (mm, cm, m) seçin. Tahmin etmeyin. Etiketlerden okunan ölçek önerisi yalnız öneridir. Kâğıt ölçekli çizimlerde Analiz → Özel ölçek kalibrasyonu… kullanın.
7. Süren analizi durdurmak için: durum çubuğundaki **Analizi iptal et** düğmesi ya da Analiz → Analizi iptal et. Esc süren analizi durdurmaz; yalnız bölge seçimini ya da kalibrasyon noktası seçimini iptal eder. Büyük planlarda iptal yaklaşık 12 s'ye kadar sürebilir.

## 6. Sonuçları okuma

Özet satırı düşey eleman, kolon, perde adayı ve eşlenmiş kiriş sayılarını ve kaç kalemin incelenmesi gerektiğini verir.

| Sınıf (rapordaki kod) | Anlamı | Ekranda |
|---|---|---|
| KOLON | kolon: seçilen yönetmeliğe göre perde olmayan düşey eleman | camgöbeği, sürekli |
| PERDE_ADAYI | perde adayı: seçilen yönetmeliğin perde tanımını sağlayan uzun kesit (TBDY 2018: uzunluk/kalınlık ≥ 6; EN 1998-1: > 4) | mor, sürekli |
| SINIRDA_BELIRSIZ | perde/kolon sınırına yakın; elle denetleyin | mor, kesikli |
| BELIRSIZ | kanıt yetersiz; elle denetleyin | turuncu, kesikli |
| Kiriş, güvenilir (GEOMETRIK) | iki kiriş kenarı eşlendi | yeşil, sürekli |
| Kiriş, belirsiz | elle denetleyin | turuncu, kesikli |
| Kaynak akslar / tahmini akslar | çizimdeki akslar / çok kolonlu aks tahminleri | gri-mavi, sürekli / sarı, kesik-noktalı |
| Düşük kanıtlı referanslar (varsayılan kapalı) | zayıf desteklenen referanslar | haki, kesik-noktalı |
| Seçili kalem | seçtiğiniz satır | beyaz, daha kalın |

| Tuş | İşlev |
|---|---|
| F3 / Shift+F3 | sonraki / önceki belirsiz kayıt |
| Ctrl+1 / Ctrl+2 / Ctrl+0 | sonucu doğru / yanlış işaretle / işareti kaldır (Kontrol sütunu) |
| Ctrl+F | sonuçlarda etiket, sınıf ya da handle ile ara |
| F | çizimi sığdır |
| Esc | bölge seçimini ya da kalibrasyon noktası seçimini iptal et (süren analizi durdurmaz) |
| F1 | kullanım kılavuzu |

## 7. Dışa aktarma

| Menü | Varsayılan dosya adı | İçerik |
|---|---|---|
| Dosya → Analiz DXF'ini dışa aktar… | `<ad>.analysis.dxf` | SCA sonuçları eklenmiş katmanlarda çizim; SCA kaynak çizimin üzerine yazmayı reddeder |
| Dosya → Eleman listesini dışa aktar (CSV)… | `<ad>.elements.csv` | eleman başına bir satır: tür, sınıf, etiket, ölçüler, uzunluk, birim, merkez, katman, kaynak handle, gerekçe; `;` ile ayrılmış, UTF-8 |
| Dosya → Kontrol işaretlerini dışa aktar (JSON)… | `kontrol_….json` | doğru/yanlış işaretleriniz |

Tam JSON raporu bu sürümde yalnız komut satırından alınır.

## 8. Sonucu AutoCAD'de denetleme

1. `<ad>.analysis.dxf` dosyasını AutoCAD'de açın.
2. Özgün katmanlar durur. SCA şunları ekler:

| Katman | Renk | İçerik |
|---|---|---|
| KIRIS_EKSEN | 2 (sarı) | kiriş eksenleri |
| PERDE_EKSEN | 4 (camgöbeği) | perde eksenleri |
| AKS_TAHMIN | 3 (yeşil), DASHED | tahmini akslar; yalnız Analiz → Tahmini aksları DXF'e yaz (AKS_TAHMIN) açıksa |

3. Koordinatlar kaydırılmaz. İki ya da üç noktayı iki dosyada da ID komutuyla denetleyin.
4. SCA çıktı kopyasında bazı nesneleri düzeltir ya da kaldırır ve her birini bulgu olarak listeler: açık kolon dış hatlarını kapatır (`KOLON_ACIK_KAPATILDI`); geçersiz ya da yinelenen kolon dış hatlarını (`KOLON_GECERSIZ`, `KOLON_CAKISIK`), üst üste binen kiriş çizgilerini (`KIRIS_CAKISIK`) ve sıfır uzunluklu kiriş çizgilerini (`KIRIS_SIFIR_BOY`) kaldırır. Bu yüzden bir kaynak katmandaki nesne sayısı çıktıda bu bulguların toplamı kadar az olabilir (bir geliştirme paftasında kiriş katmanında 53 + 26 = 79 çizgi). Kaynak dosya hiç değişmez.

## 9. Kendi dosyanızı hazırlama

Gerçek proje paftalarını yalnız ofisinizin izniyle kullanın ve projeye asla göndermeyin.

1. Çiziminizin bir kopyasını AutoCAD'de açın.
2. WBLOCK yazın (Blok Yaz).
3. Kaynak: Nesneler.
4. Temel nokta: 0,0,0.
5. Nesne seç: yalnız bir katın kalıp planı. Kesitleri, detayları, tabloları ve anteti dışarıda bırakın.
6. Koru'yu seçin.
7. Hedef: dosya adı ve klasör. Ekleme birimi: planın çizildiği birim (Türkiye'de çoğunlukla santimetre).
8. Tamam. SCA DWG'yi açamazsa yeni dosyayı açıp DXF olarak kaydedin (SAVEAS → AutoCAD 2013 DXF ya da sonrası).

## 10. Ayarlar, veriler ve günlükler

Yollar program kodundan çıkarıldı; kurulu bir kopyada henüz denetlenmedi.

| Ne | Nerede |
|---|---|
| Ayarlar: dil, son açılanlar, yönetmelik, tema, pencere düzeni | kayıt defteri anahtarı `HKEY_CURRENT_USER\Software\SCA\Structural CAD Analyzer` |
| Kontrol işaretleri ve kalibrasyonlar | `%LOCALAPPDATA%\Structural CAD Analyzer\` (`kontroller.json`, `calibrations.json`) |
| Hata günlükleri | `%LOCALAPPDATA%\Structural CAD Analyzer\gunluk\`: `hatalar.log` (1 MB'ı aşınca eski günlük `hatalar.1.log` olur), çökme günlüğü `cokme.log` |
| Günlüklere en kısa yol | Yardım → Hata günlüğü klasörünü aç |
| Makine bilgisi | Yardım → Sistem denetimi… |

Kullanım kılavuzuna göre SCA internet üzerinden hiçbir şey göndermez.

## 11. Kaldırma

1. Windows 11: Ayarlar → Uygulamalar → Yüklü uygulamalar → SCA · Structural CAD Analyzer 0.2.2-beta.3 → ⋯ → Kaldır. Windows 10: Ayarlar → Uygulamalar → Uygulamalar ve özellikler → SCA · Structural CAD Analyzer 0.2.2-beta.3 → Kaldır.
2. Ayarların, kontrol işaretlerinin ve günlüklerin silinip silinmediği: kaldırma programı bunları silmek isteyip istemediğinizi sorar; varsayılan yanıt Hayır'dır (saklanır). Kendiniz silmek için `%LOCALAPPDATA%\Structural CAD Analyzer` klasörünü silin.

## 12. Sorun bildirme

1. Tester formundaki sorun tablosunu kullanın ya da GitHub'da "Beta feedback" şablonuyla bir konu açın: https://github.com/serhanapak/pafta_araci/issues/new/choose (ya da «GERI_BILDIRIM_KANALI»).
2. Ekleyin: SCA sürümü (Yardım → SCA hakkında), Windows sürümü, adımlar, beklenen ve gerçekleşen sonuç, hata metni, `hatalar.log`.
3. Gerçek pafta, pafta ekran görüntüsü, işveren adı, parsel numarası ya da dosya yolu asla eklemeyin. Elemanı sözle anlatın, örneğin "B-2 ile B-3 aksları arasındaki 25/50 kiriş".

Bilinen sınırlar (README): ayrı katmanda taramasız çizilmiş yuvarlak kolonlar kaçabilir; kolonsuz köşede birleşen kirişler belirsiz kalabilir; karma paftalar yanlış sonuç verir; ölçek önerisinin bilinen zayıflıkları var; EN 1998-1 profili deneyseldir; Windows masaüstü saha testleri henüz tamamlanmadı.

Beta 3 için ayrıca bilinmesi gerekenler:
- **Bölge (küme) ölçek önerisi:** bazı paftalarda büyütülmüş detaylar yüzünden yanlış ölçek (ör. 1/25) önerebilir. Öneriyi kabul etmeden önce plan başlığındaki ölçekle ve çizimdeki bir ölçüyle karşılaştırın.
- **Avrupa planları:** analizden önce EN 1998-1 profilini seçin; varsayılan TBDY 2018 ile `demo_IT`, `demo_ES` ve `demo_SV`'de eşli kiriş çıkmayabilir.
- **Çok sayıda belirsiz kiriş:** kesit, detay ve kiriş açılımı çizgileri bilerek belirsiz bırakılır. Birden çok çizim içeren paftada plan listesinden yalnız planı seçin.
- **Tek katmanlı çizimler:** bütün elemanlar aynı katmandaysa kolon, kiriş ve perde güvenilir biçimde ayrılamaz; sonuçlar çoğunlukla belirsiz kalır.
- **Antet ve logo:** antet çerçevesi ya da logo kolon katmanına çizilmişse "Perde şekli adayı" olarak listelenebilir. Bu satırlar sayılara ve çıktı çizimine girmez; formda not edin.

---

## Bu belgedeki yer tutucular

| Yer tutucu | Anlamı |
|---|---|
| «INDIRME_ADRESI» | testerlerin indirme adresi |
| «SHA256_DEGERI» | kurulum programının SHA-256 değeri |
| «KURULUM_BOYUTU» | gereken disk alanı |
| «GERI_BILDIRIM_KANALI» | varsa herkese açık olmayan geri bildirim kanalı |
