# Uygulama kimliği, marka paketi ve yardımcı süreçler

Durum: yerel değişiklikler; commit/push yapılmadı. Yayımlanan Windows RC.1 bunları içermez.

## Uygulananlar

- Sağlanan marka paketindeki ICO, ICNS, çok çözünürlüklü PNG, açık/koyu logolar ve açılış görseli
  `gui/varliklar/sca/` altında. Gerçek pafta veya ekran görüntüsü kullanılmadı. Orijinal büyük raster
  pakete alınmadı. SVG'lerin sadeleştirilmiş yeniden çizim olduğu tedarik README'sinde korunuyor.
- Qt applicationName ve applicationDisplayName: **Structural CAD Analyzer**. Sürüm, kurulu proje
  metaverisinden; kurulu olmayan kaynak ağacında `pyproject.toml` üzerinden okunuyor. Üretilmemiş
  sürüm numarası yok. Mevcut proje sürümü **0.2.0**; GitHub RC etiketi ayrı yayın bilgisidir.
- Qt applicationIcon ve her ana pencere aynı çok çözünürlüklü SCA ikonunu kullanıyor.
- Windows AppUserModelID pencere oluşmadan ayarlanıyor. EXE'ye ICO, FileDescription, ProductName,
  FileVersion ve ProductVersion kaynağı ekleniyor. Konsol olmayan ana uygulama korunuyor.
- `Kisayollari-Kur.ps1` mevcut kullanıcı için Başlat menüsü kısayolu kuruyor; `-Desktop` masaüstü
  kısayolunu da ekler. İkisi aynı EXE'yi ve gömülü ikonunu kullanır. Yönetici yetkisi gerekmez.
- macOS çıktısı **Structural CAD Analyzer.app**. CFBundleName, CFBundleDisplayName, CFBundleVersion,
  CFBundleShortVersionString ve ICNS yapılandırıldı. Paket bir `.app` olarak arşivlenir; klasör
  executable'ını tek başına dağıtmak bundle kimliğini sağlamaz.
- Linux desktop file ID `sca`; `RESOURCE_NAME=sca`; masaüstü adı Structural CAD Analyzer.
  `linux-kur.sh` kullanıcı uygulama menüsünü ve hicolor ikonunu kurar. Uygulama kalıcı dizinden çalışır.
- Yardım → SCA hakkında penceresi açık/koyu palete uygun logoyu, gerçek sürümü ve MIT bilgisini gösterir.
- İngilizce ve Türkçe README, GitHub açık/koyu görünümünde uygun logoyu seçen picture kullanır.
- Yeni başlangıç giriş noktası ağır modüller yüklenmeden açılış ekranını gösterir. Durum metinleri
  modül yükleme, tercih geri yükleme ve çalışma alanı kurulumuna bağlıdır. Yüzde veya minimum
  görüntülenme süresi yoktur. Ana pencere hazır olduğunda ekran kapanır; dosya yüklemesi mevcut
  yükleme/iptal göstergesi üzerinden sürer. Yeni metinler altı çeviri kataloğunda tamamlandı.
- PDF başlığı varlığı pakete dahil. Mevcut kodda PDF üretimi bulunmadığı için yeni PDF dışa aktarma
  özelliği bu tur eklenmedi; kullanıcıya kapsam sorusu gönderildi. JSON/CSV/DXF çıktıları korunuyor.

## Yardımcı konsolun kök nedeni ve düzeltme

Windows'ta `console=False` yalnız ana EXE içindir; konsol alt sistemine sahip DWG Reader/piton
yardımcısı ayrı konsol oluşturabilir. Reader ve ön filtre çağrıları bu seçeneği vermiyordu.
`pafta/alt_surec.py` Windows'ta `creationflags=CREATE_NO_WINDOW`, diğer platformlarda boş seçenek
döndürür. Reader, ön filtre ve donanım komut çalıştırıcısı kullanıyor. Donanım sorguları Windows'ta
zaten ctypes kullanır; `sysctl/vm_stat/ps` yalnız diğer platformların yollarındadır.

Pipe, stderr, JSON, exit code, check ve timeout seçenekleri korunur. Shell, detachment veya DEVNULL
eklenmedi. Yükleme iptal işaretleri ve kaynak snapshot/temizleme akışı değiştirilmedi. Mevcut iptal,
çalışan Reader'ı anında kesmez; Reader bitimindeki kontrol ve 600 saniye sınırı eskisi gibidir.
Bu düzeltme yeni bir anlık iptal desteği olarak sunulmamalı.

## Yerel doğrulama

- Son tam test: **1599 passed, 1 failed, 4 deselected (39,33 s)**. Önceki kimlik derlemesinde 1590 geçti.
  Tek hata mevcut
  `test_live_probe_on_this_system`: sandbox `sysctl/ps` sorgusunu engellediği için toplam bellek None.
  Test değiştirilmedi, atlanmadı; bütün testler geçti denemez.
- Reader/ön filtre/yükleme odaklı ilk test grubu: **44 passed (2,42 s)**.
- Çeviri/dil değişimi/yardımcı süreç/yükleme grubu: **78 passed (3,94 s)**.
- Son genişletilmiş kimlik/çeviri/yardımcı süreç/DWG/DXF/yükleme grubu: **101 passed (5,41 s)**.
- macOS başlangıç koruması eklendikten sonra kimlik/çeviri/ekran kontrolü grubu: **61 passed (3,91 s)**.
- Gerçek ACadSharp ile sentetik DWG dönüşümü: 12 LINE korundu, kaynak SHA aynı.
  Sonuç `converted_with_warnings`; tür envanteri kontrolü atlanmadı.
- macOS `.app` PyInstaller ile derlendi. Paket içinden `--marka-testi` exit=0: Qt adı, görünen ad,
  sürüm, 16–1024 PNG boyutları, logo/splash yüklenmesi, bundle metadata ve ICNS SHA eşleşmesi geçti.
  Paket içinden DXF motor duman testi: exit=0, kolon=12. Açılış ekranının paket içi görüntüsü incelendi.
- Son yeniden derlemede paket içi kimlik testi yine geçti. Paketlenmiş ön filtre de fallback olmadan
  çalıştı; sentetik kaynağın SHA'sı değişmedi. Bu, mevcut yerel ön filtre taslağının macOS paketinde
  çalıştığını doğrular; henüz Windows sonucunun yerine geçmez.
- Linux kurulum betiği `sh -n` ve izole kullanıcı veri dizininde çalıştırılarak sınandı; kurulum yolunda
  boşluk ve dolar işareti varken desktop Exec kaçışları ve ikon dosyası doğrulandı.
- YAML sözdizimi doğrulandı; gerçek GitHub Actions çalışması yapılmadı.

## Henüz doğrulanmayanlar ve dağıtım sınırları

- Bu yerel macOS `.app` DXF açar; self-contained DWG okuyucusu içinde YOK. `--no-restore` yayın
  denemesi NETSDK1047 ile durdu: yerelde `net10.0/osx-arm64` runtime restore hedefi yok.
  CI self-contained reader derleyip `.app` içine ekler; bu CI adımı yeni değişikliklerle çalışmadı.
  Bu yerel paket genel kullanıma hazır DWG sürümü diye dağıtılmamalı.
- Finder/Dock/uygulama değiştiricinin canlı işletim sistemi ekranı bu ortamda gözle doğrulanamadı.
  Görünür açılış denemesi Qt Cocoa başlatılırken SIGABRT ile durdu; macOS raporunda
  `_RegisterApplication` / `NSApplication` / `QApplication` ve sistem servisi bağlantı hataları var.
  Önceki paket de aynı ortamda SIGABRT ve `Cannot create window: no screens available` verdi.
  Bu bulgu test ortamının grafik oturumuna erişim sınırına işaret eder; normal Finder açılışını başarılı
  saymak veya bütün macOS kurulumlarında çalıştığını iddia etmek doğru olmaz. Görünür deneme tekrarlanmadı.
  Bundle metaverisi ve paket içi ikon otomatik doğrulandı. `python -m gui` çalıştırmak Python'ın
  native process kimliğini bütünüyle bir `.app` haline getirmez; macOS son kullanıcı başlangıcı `.app` olmalı.
- Kullanıcının ekran erişimi izninden sonra doğrudan executable yerine normal `open` ile hem geçici
  dizindeki hem kullanıcı Applications altına kopyalanan `.app` denendi. İkisi de LaunchServices
  -10827 (`kLSNoExecutableErr`) döndürdü. Executable dosyası mevcut, arm64, çalıştırılabilir;
  `CFBundleExecutable=SCA` doğru ve `codesign --verify --deep --strict` başarılı. Dolayısıyla bu mesaj
  tek başına eksik executable teşhisi değildir. Offscreen ana GUI aynı paketle 3 saniye açık kaldı.
  Finder'dan kullanıcı açılışı sonucu soruldu; sistem korumaları veya Qt platform seçimi değiştirilmedi.
- Kontrollü başlangıç düzeltmesi: CoreGraphics bu süreçte başarı koduyla **0 erişilebilir ekran** döndürdü.
  Yeni `gui/grafik_oturumu.py`, yalnız macOS'un Cocoa başlangıcında bu durumu QApplication'dan önce
  denetler. Yerel paket yeniden derlendi; aynı koşulda SIGABRT yerine exit=2, Türkçe açıklama ve
  `hatalar.log` kaydı oluştu. Offscreen/minimal açıkça seçilmiş test ortamları ve Windows/Linux
  bu macOS kontrolünü kullanmaz. Uygulama otomatik olarak görünmez moda geçirilmez.
  Bu düzeltme erişim vermez veya Finder açılışını doğrulanmış hale getirmez.
- Windows EXE henüz bu değişikliklerle derlenmedi/çalıştırılmadı. Yerel Wine sunucusu sandbox'ta
  `bind: Operation not permitted` ile engellendi. Windows görev çubuğu/masaüstü görsel onayı da bekliyor.
- Elle tetiklenen `windows-helper-check.yml` hazır: gerçek paketlenmiş EXE kimliğini, EXE ikon ve
  sürüm kaynağını, konsol alt süreçte gerçek GetConsoleWindow sonucunun sıfır oluşunu, stdout/stderr/
  exitcode/timeout'u, sentetik DWG dönüşümünü ve Başlat menüsü kısayol hedefini denetler.
  Kimlik ve yardımcı testleri stdout'a bağımlı değildir; JSON kanıtı ve görüntü dosyaları üretir.
- İmzalama/noterleme eklenmedi. Ad ve ikonun düzelmesi SmartScreen/Gatekeeper uyarılarının
  kaybolacağını garanti etmez. Yeni sürümü yayınlamadan önce gerçek Windows/macOS testi gerekli.
- Analiz geometrisi, birim politikası ve toleranslar bu çalışmada değiştirilmedi.

## Yerel kullanım

macOS: `Structural CAD Analyzer.app` Finder'dan açılır; dağıtımda uygulama `/Applications`'a
taşınır. macOS CI `ditto` ile bundle ve çalıştırma izinlerini koruyan ZIP oluşturur.

Windows: ZIP'in tamamını kalıcı bir klasöre çıkar, SCA.exe'yi aç. Kısayol kurmak için o klasörde:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\_internal\Kisayollari-Kur.ps1 -Desktop
```

Bu yalnız bu kurulum betiği çağrısı için çalıştırma politikası seçer; sistemin kalıcı politikası değiştirilmez.

Linux: klasörü kalıcı konuma çıkar, aynı klasörde:

```sh
sh _internal/linux-kur.sh
```

Kısayollar kurulduktan sonra uygulama klasörü taşınırsa betik yeniden çalıştırılmalıdır.
