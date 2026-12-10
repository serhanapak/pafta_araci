# SignPath Foundation — hesap ve başvuru adımları

**Henüz başvurulmadı, kabul edilmedik ve imzalama etkin değil.** Aşağıdakiler sahibin yapacağı
adımlardır. Ücretli plan, sahte sertifika veya güvenlik korumasını kapatma gerekmez.

1. GitHub hesabınızda profil → Settings → Password and authentication → Enable two-factor
   authentication yoluyla bir doğrulayıcı uygulama (TOTP) kurun. Kodu doğrulayın, kurtarma kodlarını
   indirip çevrimdışı güvenli saklayın. Mümkünse ikinci doğrulama yöntemi ekleyin. QR, parola,
   kurtarma kodu veya token'ı bana ya da depoya göndermeyin.
   [GitHub resmî MFA adımları](https://docs.github.com/en/authentication/securing-your-account-with-two-factor-authentication-2fa/configuring-two-factor-authentication)
2. Depoya ve derleme/imzalama sürecine erişen herkeste MFA etkinliğini doğrulayın. Politika
   taslağındaki yazar, gözden geçiren ve imza onaylayan rollerini gerçek kişilerle netleştirin.
   [Foundation şartları](https://signpath.org/terms.html) kaynak ve SignPath erişimi için MFA,
   doğrulanmış derleme ve her imza isteğine insan onayı ister.
3. Yerel `CODE_SIGNING_POLICY.md` ve İngilizce başvuru metnini okuyup onaylayın. Yeni Windows
   paketinin lisans/metadata ve bağımsız test eksikleri kapatılmadan tamamlanmış diye beyan etmeyin.
   Bu belgeleri yayımlamak için ayrıca commit/push onayınız gerekir; şu an public oldukları varsayılmaz.
4. [Foundation başvuru sayfasını](https://signpath.org/apply) normal tarayıcıda açın. Gömülü formun
   alanları otomatik sayfa okumasında görünmedi; alan isimlerini veya hesap zorunluluğunu uydurmuyoruz.
   Proje URL'si `https://github.com/serhanapak/pafta_araci`, proje adı Structural CAD Analyzer (SCA),
   lisans MIT. Açıklama için [hazır İngilizce metni](signpath_application_en.md) kullanın.
   İletişim adresini kendiniz girin; müşteri dosyası, pafta ve özel test verisi yüklemeyin.
5. Python/PyInstaller EXE'sinin ve self-contained .NET Reader'ın upstream bileşen içerdiğini
   açıklayın. Hangi ikililerin imzalanmasına izin verileceğini Foundation'dan netleştirin.
   Taslak yalnız SCA.exe'yi seçiyor; Qt/Python/.NET DLL'lerini topluca yeniden imzalamıyor.
6. Başvuruyu kendiniz gönderin ve yanıtı bekleyin. Hesap/davet adımında Foundation'ın verdiği
   resmî bağlantıyı izleyin; ücretsiz Foundation programı yerine ücretli abonelik almayın.
   SignPath hesabında MFA'yı etkinleştirin. Bu hesaba erişmediğimiz için güncel menü adları
   doğrulanmış değildir; hesap güvenlik bölümünde ve davet yönergesinde ilerleyin.
7. Kabulden SONRA organization/project, artifact configuration, manual-approval policy ve
   yetkili onaylayıcılar ayarlanır. GitHub environment secret'ları yalnız sağlayıcının verdiği
   gerçek değerlerle oluşturulur; token sohbete veya kaynak koda yazılmaz. Action commit SHA'ları,
   Windows bağımlılık sürümleri, metadata kısıtları ve güvenilen derleme kimliği sabitlenir.
   [SignPath GitHub entegrasyonu](https://docs.signpath.io/trusted-build-systems/github)
8. Önce yayımlanmayan deneme artifact'ında imza, sertifika, timestamp, diğer dosyaların hash'leri,
   DWG ve GUI test edilir. `.example` taslağı ancak kabul, kapsam kararı ve ayrıca onayınızdan sonra
   etkin workflow'a çevrilir. Üretim release'i için yeniden yayın onayı gerekir.

Foundation kabulü Windows analiz doğruluğu sertifikası değildir. Authenticode imzası SmartScreen
uyarısının kesin kaybolacağını garanti etmez. macOS notarizasyonu ayrı bir süreçtir.
