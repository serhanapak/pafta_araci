# SignPath Foundation başvuru hazırlığı — 8 Aralık 2026

**Durum: kabul edilmedik. Bu çalışma başvuru göndermedi, hesap/sertifika oluşturmadı ve
imzalama çalıştırmadı.** Hazırlık belgeleri yerelde; henüz commit/push yok. Ücretli hizmet
alınmadı, Windows güvenlik ayarları değiştirilmedi. Bu tur analiz motorunu değiştirmiyor;
önceki, kullanıcı onaylı motor çalışmaları çalışma ağacında korunuyor.

## Hazırlanan dosyalar

- [Code signing policy](../CODE_SIGNING_POLICY.md): İngilizce politika taslağı, dürüst mevcut
  durum, önerilen roller, MFA/elle onay, kapsam, gizlilik ve kabul sonrası kredi metni.
- [İngilizce başvuru metni](signpath_application_en.md): kısa/uzun açıklama, ihtiyaç,
  teknik bileşim açıklaması ve gönderimden önce doğrulanacak beyanlar.
- [GitHub Actions taslağı](../paketleme/signpath/windows-signpath.yml.example): otomatik
  derleme → test → unsigned artifact → SignPath → Windows imza doğrulama → son ZIP.
- [Artifact configuration taslağı](../paketleme/signpath/artifact-configuration.xml.example):
  yalnız `SCA.exe`, ürün/sürüm/dosya adı kısıtları. Server tarafında henüz yüklenmedi/doğrulanmadı.
- [Release metni taslağı](../paketleme/signpath/release-notes.md.example): yalnız kabul ve
  başarılı üretim imzasından sonra uyarlanacak açıklama.

`.example` dosyaları `.github/workflows/` dışında durur; GitHub onları çalıştırmaz.
Mevcut yayımlama akışları imzalama taslağına bağlanmadı. Yanlışlıkla hazır release'i değiştirmez.

## Resmî şartların değerlendirmesi

[Foundation şartları](https://signpath.org/terms.html) incelendi. Sayfanın kendisi koşulları
"Draft" olarak işaretliyor; başvuru anında yeniden kontrol edilmeli. Kabulü Foundation verir.

| Şart | SCA'da bulgu / yapılacak |
|---|---|
| OSI açık kaynak lisansı, tescilli bileşen ve ticari dual-licensing olmaması | Proje MIT. İncelenen bağımlılıklar açık kaynak. Qt için LGPL seçiliyor; Qt'nin alternatif ticari lisansının varlığı, SCA'nın ticari Qt kullandığı anlamına gelmez. Nihai paket bileşimi ayrıca doğrulanmalı; uygunluk kararı bizde değil. |
| Kötücül yazılım/PUP ve hacking-tool kapsamı | Bu bir yerel CAD çizim inceleme aracı; ağ açıklığı taramaz, güvenlik açığı tespit/istismar etmez ve korumaları aşma amacı taşımaz. Bu incelemede davranışın güvenlik sertifikasyonu yapılmadı; Foundation değerlendirmesi gerekir. |
| Bakım, yayımlanmış ikili ve açıklanmış işlev | Kod/test/README ve Windows x64 prerelease var. Mevcut yerel iyileştirmeler yayımlanmış değil. Proje itibarı/kullanıcı tabanı Foundation incelemesine açık; yeni proje olması kabul garantisi sağlamaz. |
| Kaynak ve build sahipliği; yalnız izin verilen kendi ikililerini imzalama | Kendi Python/C# giriş kodlarımız var fakat EXE ve Reader upstream kod taşır. Aşağıdaki kapsam sorusu çözülmeden toplu imzalama yok. |
| Kaynağı doğrulanabilir derleme | GitHub-hosted Windows build mevcut. İmzalama taslağı aynı koşunun yüklediği artifact ID'sini kullanır; yerel EXE yüklemez. |
| Her istekte insan onayı ve tanımlı roller | Politika taslağında `serhanapak` önerildi; kullanıcı rol kabulü, SignPath hesabı ve elle onay politikası doğrulanmadı. İkinci kişi zorunluluğu varsayılmadı; gerekiyorsa Foundation ile netleştirilecek. |
| Repository ve SignPath erişiminde MFA | Hesap ayarlarına erişilmedi; etkin olduğu iddia edilmiyor. Sahip doğrulamalı. |
| Ana sayfa ve release sayfasında Code signing policy bağlantısı | EN/TR README'ye yerel bağlantılar eklendi. Public görünürlük ancak onaylı commit/push sonrası; mevcut GitHub release sayfası değiştirilmedi. |
| Gizlilik ve sistem değişiklikleri | Python uygulama kodunda telemetri/pafta yükleme istemcisi bulunmadı. Log/ayar yerel. Yerel klasör açma çağrısı görüldü; bütün native bileşenlerin ağ davranışı çalıştırılarak denetlenmiş değil. Kısayollar kullanıcı isteğiyle kurulur. |
| Kaldırma yolu | Mevcut hızlı kurulum belgeleri kaldırmayı açık anlatmıyor. Aşağıda somut talimat hazır; release dokümanına alınmalı. |
| Dosya metadata kısıtları | SCA tarifi uygun alanları veriyor. Reader 1.0.0.0 / PaftaDwgReader: ayrı kapsam ve metadata düzeltmesi gerekiyor. Henüz yeni Windows EXE ölçülmedi. |

Foundation özel anahtarı uygulamaya verilmez; sağlayıcıda yönetilir. Sertifika yayıncısı proje
adı olmak zorunda değildir: Foundation programında sertifika Foundation adına olabilir.
İmza, analiz sonucunun doğru veya uygulamanın hatasız olduğunun kanıtı değildir.

## Bağımlılık lisans denetimi

Kaynaklar: `pyproject.toml`, kurulu wheel meta verileri ve lisans dosya listeleri,
`paketleme/sca.spec`, vendored proje referansları, `lisanslar/` ve
[önceki denetim](lisans_ve_bagimliliklar.md). Aşağıdaki sürümler bu Mac'in geliştirme ortamıdır;
Windows runner'ın yeniden çözeceği bağımlılıkların envanteri değildir.

| Bileşen | Gözlenen sürüm / lisans | Değerlendirme |
|---|---|---|
| SCA | 0.2.0 / MIT | `LICENSE` ve proje metaverisi mevcut. |
| ezdxf | 1.4.5 / MIT | Dağıtılmış MIT bildirimi var; güncel tarif wheel metaverisini de toplar. |
| Qt/PySide6-Essentials, shiboken6 | 6.12.0 / LGPL-3.0-only veya GPL alternatifleri | Paket için LGPL yolu seçiliyor; ayrı değiştirilebilir kütüphaneler, LGPL+GPL metni ve kaynak erişimi korunmalı. Kullanılan sürüme ait kaynak/yeniden bağlama koşulları nihai Windows paketiyle gözden geçirilmeli. |
| NumPy | 2.5.4 / BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | Native bileşenler hedef wheel'e göre değişebilir; Windows wheel lisanslarını topla. |
| fontTools | 4.68.0 / MIT | Ana lisansla birlikte beraberindeki bileşen bildirimleri korunmalı. |
| pyparsing | 3.3.3 / MIT | Wheel lisans metaverisi tarifte toplanıyor. |
| typing_extensions | 4.16.0 / PSF-2.0 | Wheel lisans metaverisi tarifte toplanıyor. |
| Python | Hedef Windows build'inde 3.14 | Python ve beraberindeki native bileşenlerin lisansları son pakette tek tek kontrol edilmeli; `copy_metadata` Python runtime lisansını tek başına garanti etmez. |
| ACadSharp / CSUtilities | Vendored kaynak, MIT | Depodaki kaynak ve MIT bildirimleri mevcut. Foundation sertifikasıyla upstream ikilileri yeniden imzalama hakkı bundan çıkmaz. |
| .NET runtime | Yerel macOS paketi 10.0.14; Windows hedefi 10.0.x | MIT ve ThirdPartyNotices bileşime dahil edilmeli; self-contained publish'in nihai Windows çıktısında bulunduğu doğrulanmalı. |
| PyInstaller | 6.22.3 / GPL + bootloader istisnası | Proje koduna GPL dayattığı söylenemez. Dağıtılan bootloader ve uygun bildirimleri ayrıca envantere alınmalı; SignPath kapsam onayı ayrı konu. |
| System.Memory | Koşullu eski target referansı | Etkin net10.0 target'ında NuGet bağımlılığı olarak bulunmadı; varmış gibi dağıtım listesi yapılmamalı. |

Önemli açıklar:

1. `sca.spec` gerekli wheel lisanslarını topluyor; ilk yayımlanan Windows RC bu son tarifi içermiyor.
   Mevcut RC'nin eksiksiz lisans envanteri hazır denemez.
2. Python runtime, PyInstaller bootloader, .NET runtime ve native transitif kitaplıklar için
   Windows çıktı envanteri ve bildirimi gerekli. `lisanslar/THIRD_PARTY_NOTICES.md` runtime kalemleri
   açısından tamamlanmış bir manifest değildir.
3. LGPL kullanımında yalnız bir kaynak sitesine genel bağlantı vermenin bütün yükümlülükleri
   karşıladığı varsayılmamalı. Kesin sürümün kaynak erişimi, değiştirme/yeniden bağlama yöntemi ve
   ilgili bildirimler incelenmeli. Foundation kararı hukuki uygunluk sertifikası değildir.
4. Bağımlılık/build lock dosyası yok. Yerel sürümler, gelecekteki runner sürümleriyle karıştırılmamalı.
5. Önceki OSV kontrolü 18 Python paketinde bilinen eşleşme bulmadı; `pip-audit` kurulumu ağ nedeniyle
   tamamlanmadı. Bu inceleme yeni bir güvenlik taraması veya tam native kod denetimi değildir.

## EXE metadata bulguları

İncelenen `paketleme/sca.spec`:

| Alan | Tarif değeri |
|---|---|
| ProductName | `Structural CAD Analyzer` |
| ProductVersion / FileVersion metni | `pyproject.toml` gerçek sürümü: `0.2.0` |
| Sayısal FileVersion / ProductVersion | `0.2.0.0` |
| FileDescription | `SCA · Structural CAD Analyzer` |
| OriginalFilename | `SCA.exe` |
| CompanyName | Tarifte verilmemiş; bir şirket/yayıncı adı uydurulmadı |

Tarif denetimi, yayımlanan RC'nin bu alanları taşıdığının kanıtı değildir. Yeni Windows EXE üzerinde
VersionInfo, ikon, uygulama kimliği ve imza çalıştırılarak doğrulanmalı. Mevcut yerel marka dumanı
sayısal version resource'u sınar; SignPath taslağı ayrıca metinsel ürün/sürüm/ad alanlarını sınar.

Üretilmiş `PaftaDwgReader.AssemblyInfo.cs` içinde **Product=PaftaDwgReader,
FileVersion=1.0.0.0, AssemblyVersion=1.0.0.0** gözlendi. Root proje sürümünden beslenmiyor.
Reader imzalanacaksa ürün/sürüm alanları tutarlı üretilmeli ve gerçek PE ile doğrulanmalı.
Bu başvuru hazırlığında C# proje/derleme metaverisi değiştirilmedi.

`SCA.exe` Python kodu yanında upstream PyInstaller önyükleyicisi ve modüller içerir. Reader'ın
self-contained/single-file biçimi .NET runtime ve upstream kütüphaneleri birleştirir. Bu nedenle
"ikili bizim entry point'imiz, her parçasını bizim sertifikayla imzalayabiliriz" sonucu çıkarılamaz.
Bu bileşim başvuruda açıkça açıklanır. Reader, taslak artifact seçimine alınmadı.

## GitHub Actions altyapısı

- `testler.yml`: Windows/macOS/Linux genel testleri; özel gerçek paftalar dahil değil.
- `paket.yml`: üç platformun kendi hosted runner'ında paket, sentetik duman ve artifact.
- `windows-release.yml`: Windows derleme/test, self-contained Reader, ZIP ve release oluşturma.
  İmza yok; release etiketi sabit ve aynı etiketi tekrar yayımlamayı reddediyor.
  Job'un `contents: write` izni mevcut yayımlama için; imzalama taslağına aktarılmadı.
- `windows-helper-check.yml`: yeni, henüz yayımlanmamış helper/kimlik doğrulama akışı.
  Çalışmış veya Windows sorunlarını kapatmış sayılmıyor.

Yeni taslak hiçbirine otomatik eklenmez. Aktivasyon sonrası planlanan sıra:

1. Yalnız main'deki gözden geçirilmiş commit; GitHub-hosted Windows runner.
2. Test ve paketli EXE/ön filtre/gerçek sentetik DWG kontrolü. Özel CAD verisi yok.
3. Metadata kontrolü; yalnız `SCA.exe` ayrı unsigned GitHub artifact olarak yüklenir.
4. SignPath resmi action'ına bu koşunun artifact ID'si verilir. API token yalnız environment
   secret'tır; GitHub token'ı `contents: read`, `actions: read`. OIDC destekleniyor diye varsayılmaz.
5. SignPath tarafında manuel onay. GitHub `signpath-production` environment required-reviewer
   kontrolü ek katmandır, servis içi onayın yerine geçmez.
6. Gelen dosyanın Windows Authenticode trust, beklenen sertifika thumbprint'i, timestamp ve
   metadata kontrolü. İmzalanmayan diğer paket dosyalarının hash'leri değişmemeli.
7. Son ZIP ve SHA-256 imzalama SONRASI üretilir. Taslak sadece inceleme artifact'ı oluşturur;
   `gh release create`, `contents: write` veya otomatik yayın yok.

Resmî [v3 action.yml](https://raw.githubusercontent.com/SignPath/github-action-submit-signing-request/v3/action.yml)
girdileri ve [GitHub entegrasyonu](https://docs.signpath.io/trusted-build-systems/github) karşılaştırıldı.
Doküman v3 örneği veriyor; repo ana sayfasının release listesi v2 gösterebildiği için yalnız listeye
güvenilmedi. Action kaynak dosyasında v3 ve kullanılan girdiler mevcut.
Taslak şu an sürüm etiketleri kullanır; etkinleştirmeden önce gerçek upstream commit SHA'larıyla
pinlenmeli. Çözülemeyen SHA uydurulmadı. XML, servisin şemasıyla henüz doğrulanmadı.

## Kaldırma talimatı — release belgesine alınacak

Windows portable paketini kapatıp uygulama klasörünü silmek ikiliyi kaldırır. İsteğe bağlı kurulan
Başlat menüsü ve masaüstündeki **Structural CAD Analyzer** kısayollarını da silin. Ayar/log/inceleme
kararlarını ayrıca kaldırmak istenirse uygulamanın gösterdiği yerel veri klasörünü önce kontrol edin;
kullanıcı çizimlerinin bulunduğu klasörleri silmeyin. Python/.NET'i sistemden kaldırmak gerekmez;
hazır paket kendi çalışma zamanlarını taşır.

macOS'ta `.app` kaldırılır; isteğe bağlı Dock sabitlemesi çözülür. Linux kullanıcı entegrasyonu için
`$XDG_DATA_HOME/applications/sca.desktop` ve `icons/hicolor/256x256/apps/sca.png` kaldırılır;
`XDG_DATA_HOME` tanımlı değilse kök `~/.local/share` olur. Kaynak kurulumunda projeye ait sanal
ortam kaldırılabilir; kullanıcının ortak Python veya CAD yazılımına dokunulmaz.

## Başvurudan / aktivasyondan önce kalanlar

- [ ] Sahip politika ve rol listesini onaylar; MFA ve repo kontrollerini doğrular.
- [ ] Lisans/runtime envanteri, LGPL kaynak erişimi ve kaldırma talimatları nihai pakette tamamlanır.
- [ ] Dokümanlar kullanıcı onayıyla yayımlanır; public policy URL ve release bağlantısı doğrulanır.
- [ ] Gerçek başvuru formu tarayıcıda açılıp alanlar ve özel iletişim e-postası sahibi tarafından doldurulur.
- [ ] Foundation kabulü ve frozen EXE / Reader imzalama kapsamı yazılı olarak netleşir.
- [ ] Servis organization/project/policy/artifact ayarları, insan onayı ve metadata kısıtları kurulur.
- [ ] Windows build bağımlılıkları ve action SHA'ları gözden geçirilip sabitlenir.
- [ ] Restricted environment/reviewers/main koşulu, token ve beklenen sertifika fingerprint'i ayarlanır.
- [ ] XML servis şemasında ve bütün workflow gerçek GitHub-hosted Windows üzerinde denenir.
- [ ] Son üretim imzası, timestamp, paketli DWG ve GUI; signed ZIP SHA-256 doğrulanır.
- [ ] Ancak bundan sonra mevcut durum ve kredi metni güncellenir; ayrıca release onayı alınır.

Başvuru gönderimi ya da kabul gerçekleşmedi. İmza SmartScreen/Defender uyarılarını kesin kaldırır
denmiyor; macOS noterlemesi ve Linux dağıtım imzaları bu Windows Authenticode başvurusunun dışında.

## Yerel doğrulama

- Ruby YAML parser ile workflow taslağı parse edildi.
- XML parser ile artifact configuration parse edildi; tek seçilen PE `SCA.exe`, metadata
  kısıtları ve `authenticode-sign` düğümü mevcut.
- Başvuru/politika metinlerinde kabul edilmediğimiz, başvurunun gönderilmediği ve mevcut
  release'in imzasız olduğu açıkça yazıyor. Gizli müşteri paftası imza girdisi değil.
- Firecrawl üzerinden resmî Foundation şartları, SignPath GitHub trusted-build dokümanı,
  artifact metadata/syntax ve action v3 `action.yml` girişleri incelendi. Başvuru sayfasındaki
  gömülü form alanları sayfa kaydında görünmedi; form doldurulmadı/gönderilmedi.
- Action floating `@v3` taslakta bırakıldı; aktivasyondan önce gerçek upstream immutable SHA ile
  pinlenmesi açık şart olarak yazıldı. SHA internet/yerel kaynakla doğrulanmadı ve uydurulmadı.
- Entegre Windows PowerShell, PE metadata/signature, SignPath hesabı, XML servis şeması ve
  imzalı artifact akışı bu Mac'te çalıştırılmadı. SCA Windows EXE metadata'sı yalnız recipe'den
  incelendi; mevcut yayın ikilisinin kendisi metadata ile doğrulanmadı.

Bu turdaki önceki motor/performance tam test sonucu: **1659 passed, 1 failed,
4 deselected (42,35 s)**. Tek hata sandbox'ın canlı bellek sorgusuna izin vermediği
`test_live_probe_on_this_system`; test gevşetilmedi. Bu sonuç imzalama taslağının çalıştığı anlamına gelmez.

## Resmî kaynaklar

- [Foundation şartları](https://signpath.org/terms.html)
- [Başvuru sayfası](https://signpath.org/apply) — otomatik okumada gömülü form alanları görünmedi.
- [GitHub trusted build entegrasyonu](https://docs.signpath.io/trusted-build-systems/github)
- [Action v3 gerçek giriş şeması](https://raw.githubusercontent.com/SignPath/github-action-submit-signing-request/v3/action.yml)
- [Artifact XML yapısı](https://docs.signpath.io/artifact-configuration/syntax)
- [Dosya metadata kısıtları](https://docs.signpath.io/artifact-configuration/reference#metadata-restrictions)
