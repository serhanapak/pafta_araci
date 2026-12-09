# Windows x64 v0.2.1 bağımsız saha testi

Bu test paketi GitHub Actions `Windows x64 v0.2.1 field-test package` iş akışından alınır;
GitHub Release değildir. Actions sekmesinde başarılı çalışmanın `SCA-win-x64-v0.2.1-field-test`
artefaktını indirin. ZIP ve `.sha256` dosyasını birlikte saklayın. Paket, SignPath/EV imzası
olmadan üretilir; Windows EXE **imzasızdır**. İmza doğrulanmış gibi sunulmaz. Bu oturumda gerçek
Windows runner sonucu henüz alınmadı.

## SHA-256 doğrulaması

ZIP'i açmadan önce PowerShell'de aynı dizinde çalıştırın:

```powershell
$expected = (Get-Content .\SCA-win-x64-v0.2.1-field-test.zip.sha256).Split()[0]
$actual = (Get-FileHash .\SCA-win-x64-v0.2.1-field-test.zip -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actual -ne $expected) { throw 'ZIP SHA-256 mismatch' }
```

Hash uyuşmazsa ZIP'i açmayın veya çalıştırmayın; artefaktı yeniden indirin. `field-test-build.json`
ve `build-info.json` içindeki sürümün `0.2.1` olduğunu ve imzanın geçerli olmadığını kontrol edin.
ZIP'in tamamı gereklidir; tek EXE yeterli değildir. Python ve .NET kurulumu gerekmez.
Paketteki `sentetik_okuma_testi.dwg` yalnız otomatik DWG Reader kontrolü için üretilmiş örnektir.

## Bağımsız test bilgisayarı

1. SHA doğrulamasından sonra ZIP'i tamamen çıkarın; `_internal` klasörünü `SCA.exe` yanında tutun.
   Defender belirli bir tehdit bildirirse tehdit adını kaydedin; korumayı kapatmayın.
2. Otomatik saha kontrolünü çalıştırın: `powershell -File .\windows-ikinci-test.ps1`.
   Yedi dilde kimlik, CMD gizleme, EXE metadata, sentetik DWG okuması ve kaynak SHA'sı kontrol
   edilir. `test-result-*` çıktısını saklayın. Başarısız adımı atlamayın.
3. SCA'yı normal çift tıklayarak açın. Açılış ekranında 0.2.1 görünmeli; uygulama adı, görev
   çubuğu ikonu ve açık/koyu temadaki logo doğru görünmeli.
4. TR/EN/DE/FR/IT/ES/SV dillerini ayarlardan sırayla deneyin; gerekiyorsa yeniden başlatın.
   Ana menü, dosya açma, yükleme ve hata iletilerinin seçilen dili kullandığını kontrol edin.
5. `demo/` içindeki sentetik DXF'leri analiz edin: bilinen demo çıktısı 18 kolon, 2 perde adayı,
   31 kiriş. Bu sonuç gerçek pafta doğruluğu veya oranı değildir.
6. Önceki Windows denemesi `v0.2.0-windows-rc.1` idi: arayüz ve sentetik demolar açılmış,
   bazı gerçek statik çizimler ilk denemede açılmayıp 2–3 denemede açılmış, gerçek analiz
   yapılmamıştı. Aynı izinli çizim kopyalarında ilk açılışı ve tekrar açılışları ayrı ayrı
   kaydedin; v0.2.1 sonucunu bu davranışla karşılaştırın. Dosya başına süreyi, belleği, plan
   listesini, iptal ve yeniden açmayı not edin. Siyah CMD penceresi DWG okuma, ön filtre veya
   diğer yardımcı adımlarda görünmemeli. Görünürse hangi işlemde olduğunu ve zamanı yazın; ekran
   veya ses kaydı almayın.
7. Açılışı ve analizi ayrı ayrı iptal edin; sonra küçük demo açın. Hatalı/eksik DWG'de uygulama
   hata göstermeli ve kullanılabilir kalmalı. Çökme ile uzun yüklemeyi birbirine karıştırmayın.
8. Gerçek paftada plan bölgesi ve birimi kaydedin. API karşılaştırmasında aynı profil, bölge,
   birim/kalibrasyon ve kapsam onayını kullanın. Analizi ayrı çıktı dosyasına kaydedin. Önce/sonra
   kaynak SHA-256 eşit olmalı; kaynak üzerine yazma girişimi reddedilmeli.
9. Kolon/perde/kiriş konumu, uç noktaları, kesiti ve bağlı etiketi elle karşılaştırın. Etiket
   kapsamı geometri doğruluğu değildir; GT olmadan doğruluk yüzdesi vermeyin.

## Geri bildirim

`build-info.json`, `field-test-build.json`, otomatik test klasörü, Windows sürümü, RAM, GPU ve
sürücüsü, manuel adımların başarılı/başarısız listesi, açılış/analiz süreleri ve hata günlüğünü
ekleyin. Gerçek dosya adlarını ve kişisel yolları temizleyin. Pafta, ekran görüntüsü, koordinatlı
JSON/CSV ve özel raporları GitHub issue/release'e yüklemeyin; izinli özel kanalı kullanın. Log
boşsa çıkış kodu ve Windows Olay Görüntüleyicisi uygulama hatası ayrıca gerekir; boş log tek başına
çökme olmadığını kanıtlamaz.

Bu artefakt herkese açık sürüm değildir ve imzasızdır. Windows sorunları; otomatik kontroller,
görünür CMD olmaması, iptal/hata sonrası toparlanma, masaüstü kimliği ve izinli gerçek paftalarda
karşılaştırmalı analiz tamamlanmadan tamamen çözüldü olarak işaretlenmez.
