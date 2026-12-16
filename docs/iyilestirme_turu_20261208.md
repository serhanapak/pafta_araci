# macOS paketi, kontrollü motor düzeltmeleri ve performans turu

Kullanıcı onayı: mevcut değişiklikleri koruyarak DWG'li macOS paketini hazırla; çizgi yönüne bağlı
perde önerisini ve INSERT etiketlerini kontrollü regresyonla düzelt; büyük pafta aşamalarını optimize et.
Commit/push onaylı DEĞİL. Windows doğrulanmadan Windows sorunları kapatılmaz.

## Korunan başlangıç

Mevcut çalışma ağacının 1120 dosyası ve HEAD'e göre binary diff'i özel, git dışı doğrulama klasörüne
kopyalandı. Önceki kimlik, dosya koruması ve paketleme işleri korunuyor. Kaynak müşteri çizimleri kopyaya
alınmadı. Birim politikası ve tolerans dosyaları değiştirilmez.

## Finder incelemesi için macOS paketi

- Yeni `.app` 188 MiB; Apple Silicon (ARM64).
- Adı `Structural CAD Analyzer.app`; Qt adı, görünen ad ve bundle adı Structural CAD Analyzer.
- Proje sürümü 0.2.0. SCA ICNS, çok çözünürlüklü ikonlar, tema logoları ve gerçek aşama açılışı dahil.
- DWG Reader + app-local .NET 10.0.14 dahil. Hedef Mac'te .NET/Python kurulumu gerekmiyor.
  SDK pakete konulmadı; kullanılan runtime'ın LICENSE ve ThirdPartyNotices metinleri dahil.
- `paketleme/macos_okuyucu.py`, build Mac'inde kurulu runtime'ı kullanarak offline paket hazırlayabilir;
  CI'ın mevcut self-contained publish yolu ayrıca korunur. Bu yöntem self-contained publish ile aynı
  build modu değildir; manifest'te `app-local-runtime` olarak kaydedilir.
- Sistem PATH'i yalnız `/usr/bin:/bin` ve temiz environment ile hem okuyucu hem paketlenmiş uygulama
  üzerinden gerçek sentetik DWG dönüşümü geçti. 12 LINE, kaynak SHA aynı, kritik tür kaybı yok.
  ACadSharp stil uyarıları korunarak `converted_with_warnings` raporlandı.
- Paket içi marka testi ve `codesign --verify --deep --strict` geçti. İmza ad-hoc; noterleme yok.
- Kullanıcıya Masaüstü'nde ayrı inceleme klasörü, `.app`, sentetik DWG ve ONCE-OKU verildi.
  Bu ilk Finder paketi aşağıdaki motor düzeltmelerinden ÖNCEKİ durumdur. Son motor paketi regresyonlardan
  sonra ayrıca üretilecek. Kullanıcı normal Finder açılışını **"sorunsuz açılıyor"** diyerek doğruladı.
  Dock/menü adı, tema logoları ve splash görünümü için ayrı ayrıntılı kullanıcı sonucu henüz yok;
  bundle adı/ikon/sürüm otomatik paket kontrolünde doğrulandı.

Son motor koduyla ikinci bir Finder paketi hazırlandı:
`~/Desktop/SCA-macOS-Final-20261208-DWG/Structural CAD Analyzer.app` (188 MiB; eski paket korunuyor).
Paket içi kimlik testi geçti: sürüm 0.2.0, uygulama/bundle adı Structural CAD Analyzer, bundle ID
`tr.sca.structural-cad-analyzer`, SCA.icns ve 16–1024 px ikonlar. App-local .NET 10.0.14 ve DWG
Reader dahil; sentetik DWG duman testi 12 entity dönüştürdü, kritik geometri kaybı olmadı ve kaynak SHA
değişmedi. `codesign --verify --deep --strict` geçti. İmza ad-hoc, notarizasyon yok. Yeni paketin
normal Finder/Dock görünümünü kullanıcı henüz doğrulamadı; Windows doğrulaması da bekliyor.

## Perde çizgi yönü

Yeni testler düzeltmeden önce: **16 failed, 19 passed**.
Düzeltmeden sonra mevcut perde testleriyle: **38 passed (0,58 s)**.

Neden: paralellik kontrolü ters yönlü çizgileri kabul ederken işaretli dik uzaklıklar farklı normal
yönleriyle hesaplanıyordu. Bir yüzün uçlarını ters çevirmek genişlik farkını değiştiriyordu.
Düzeltme: uzaklığın işareti etiket yönüne göre aynı normal yarı düzlemine getirilir.
Kalınlık, uzunluk, açı, asgari oy ve tolerans eşikleri değişmedi.

Regresyonlar: aynı/ters yönlü LINE, iki kenarı birlikte ters çevirme, kapalı LWPOLYLINE,
4 açı ve iki koordinat ofseti. Yanlış genişlik, yanlış boy ve farklı katman hâlâ öneri üretmez.
Bu yalnız öneri kusurunu düzeltir; HATCH-only otomatik katman önerisi eklendi diye yorumlanmamalı.

Bu aşamadan sonraki tam test: **1634 passed, 1 failed, 4 deselected (40,89 s)**.
Tek başarısız test aynı sandbox canlı donanım sorgusu; test değiştirilmedi.

## INSERT etiketi

İlk yeni testler: **18 failed, 4 passed**. İlk düzeltmeden sonra: **22 passed (0,69 s)**.
Kaynak provenance ve dikey etiket testi eklendiğinde, motor çevirileriyle: **485 passed (1,19 s)**.

- Taşıyıcı olmayan kiriş/yazı bloklarında zaten güvenli biçimde WCS'ye dönüştürülen, tam içerilen
  TEXT/MTEXT kopyaları artık kaynak etiket okuma görünümüne de veriliyor.
- Attached ATTRIB, ezdxf'nin kaynağı değiştiren `attrib_to_text` fonksiyonuyla dönüştürülmüyor.
  Bağsız metin kopyası yalnız okuma görünümüne ekleniyor. Sembolün geometri sınırları, modelspace
  geometrisi ve birim kanıtı bu etiketle büyütülmüyor.
- Orijinal kaynak TEXT/MTEXT/ATTRIB handle'ı ve INSERT zinciri eşleşme kanıtında korunuyor.
  INSERT kaynağı, doğrudan modelspace etiketi diye anlatılmıyor. Yeni gerekçe altı motor dilinde mevcut.
- İç içe blok, aynalama/dönme ve tek-plan/bölge yolları sınandı; kaynak dosya SHA'sı ve paylaşılan
  ezdxf belge verileri değişmiyor. Eşit olmayan ölçekli metin ve rakip yerleşim tahminle eşleştirilmiyor.
- Yalnız yalın dikey kodları okuma davranışı korundu; ölçü eklenmiş bütün dikey etiket biçimlerini
  genişletmek bu değişikliğin sonucu değildir. Çoklu yerleşimlerde sınır provenance tekil değilse
  ilişki belirsiz kalabilir; bu güvenlik engeli kaldırılmadı.

İlk INSERT aşaması tam test: **1656 passed, 1 failed, 4 deselected (44,90 s)**.
Son provenance/metin değişiklikleri sonrası bütün tur yeniden sınanacak.

## Performans — sürüyor

Fonksiyon ve aşama profili G02 üzerinde başlatıldı. Tracemalloc kullanılmıyor. Kaynak SHA, aşama
süreleri ve tepe RSS (anlık RSS değildir), tam rapor ve cProfile kaydı özel doğrulama klasörüne yazılır.
Ölçüm sürerken motor koduna dokunulmaz. Performans değişikliğinin kabulü: aynı düzeltilmiş motor
temeline karşı tam rapor eşitliği ve ölçülmüş süre kazancı. Adet eşitliği tek başına yeterli değildir.

Kalan: profilden en pahalı aşamaları seçme, küçük değişiklikler, tam regresyon/gerçek pafta testleri,
128 pafta karşılaştırması, açıklanabilir değişiklik incelemesi, son macOS paketinin yeniden üretimi.
Windows EXE/CI doğrulaması bu turda henüz yapılmadı; Windows maddeleri açık.

## Finder onayı ve güncel G02 ölçümü

Kullanıcı yeni DWG okuyuculu macOS `.app` için **"sorunsuz açılıyor"** dedi. Bu, Finder'dan normal
kullanıcı oturumunda açılmayı doğrular. Dock/menü/logo/splash'in görünüşü hakkında ayrı bir gözlem
gelmedi; otomatik marka/bundle denetimi önceki kayıtta.

G02, cm, bölgesiz tam rapor profili cProfile ile çalıştırıldı. Performans-temeli SHA
`d393fd49bc426fe55a303de136be81b2bb2410a319c85989622bff7d6e3652df`; optimize SHA bununla aynıdır.
Kaynak her iki koşuda değişmedi. Aşamalar (ref → optimize): hazırlık/kolon başlangıcı **79.258 →
78.501 s**; kolon sonrası kısa geçiş **3.279 → 3.237 s**; kiriş **47.168 → 46.622 s**; perde/dikey
**12.510 → 12.464 s**; dikey sonrası kayıt başlangıcı **44.720 → 44.724 s**; JSON/rapor üretimi
**35.757 → 35.491 s**; son JSON adımı **3.642 → 3.659 s**; toplam cProfile **226.334 → 224.698 s**.
Tepe RSS **1794.4 → 1793.9 MiB**. Bu profiling süresi normal ~75 s bölgeli koşuyla kıyaslanamaz.

cProfile'da `_kesit_baglam_kumesi` **7.977 → 7.474 s** gördü. Eş yön/taraf adayları için aynı bileşenleri
tekrar hesaplamamak üzere yerel önbellek eklendi; hiçbir tolerans/geometrik karar değişmedi. Tam JSON
rapor SHA'sı birebir aynı. Toplam profil süresi 1.636 s / %0.7 azaldı; bu küçük kazanç normal mod ve
toplu pafta koşularıyla teyit edilmeden büyük hız iyileştirmesi sayılmaz.

INSERT annotation lookup kopyalarının kaynak fiziksel envanterinde tekrar sayılmaması düzeltildi;
odaklı test **24 passed**. Tam motor turu **1659 passed, 1 failed, 4 deselected (42.35 s)**; tek hata
sandbox'ta canlı RAM sorgusunun None dönmesi, test gevşetilmedi.

### Büyük pafta regresyon incelemesi (sürüyor)

128 pafta v23 karşılaştırmasında 127 ortak kayıt için sayım/sınıflandırma farkı **0**; kaynak SHA
değişikliği **0**. Fakat bu koşunun ortak paftalardaki toplam kayıtlı süresi v22'ye göre %10,8 daha
yüksek çıktı (ölçüm koşulları farklı zamanlarda). Bu nedenle yavaşlama sebebi henüz koda bağlanmadı.
İlk tam-aşama profili P073 başlangıç snapshot'ında tamamlandı: toplam **181,184 s**, tepe RSS **1675,3
MiB**, kolon aşaması **75,978 s**, kiriş **79,855 s**, perde **102,898 s**, kayıt **153,032 s**
(aşama sayaçları kümülatiftir). Rapor özeti 731 kolon, 0 perde, 1336 güvenilir ve 2796 belirsiz kiriş;
girdi SHA aynı. Güncel çalışma ağacında eş koşu **181,286 s**, tepe RSS **1659,8 MiB**, kolon **74,840 s**,
kiriş **78,802 s**, perde **101,990 s**, dikey **115,646 s**, kayıt **153,015 s**, rapor JSON **179,655 s**;
sayım özeti aynı ve kaynak SHA yine değişmedi. Bu nedenle P073'te toplu v23 zaman artışını açıklayan bir
aşama yavaşlaması görülmedi. Tam rapor hash'i farklıdır; karşılaştırma eski snapshot ile yapılmıştır ve bu
turda onaylanan perde yönü/INSERT provenance düzeltmeleri rapor bağlam alanlarını etkiler. Büyük pafta
optimizasyonu kabul ölçütü olan **performans-temeli → yalnız performans önbelleği** tam JSON eşitliği G02'de
ayrıca geçti. P073 profil koşusu v23 toplu süresiyle birebir kıyaslanamaz; mevcut kanıt v23'teki %10,8
toplam süre artışının kod regresyonu olduğunu göstermiyor. Daha ileri teşhis için P105 ancak ölçüm ortamı
boş ve stabil olduğunda ayrı iş olarak gerekir.

## SignPath başvuru hazırlığı

Resmî şartlar ve GitHub entegrasyonu incelendi; başvuru gönderilmedi ve kabul alınmadı. Hazırlık
dosyaları: `CODE_SIGNING_POLICY.md`, `docs/signpath_application_en.md`,
`paketleme/signpath/windows-signpath.yml.example`,
`paketleme/signpath/artifact-configuration.xml.example`. Workflow `.github/workflows` dışındadır,
bu nedenle çalıştırılmaz ve mevcut release akışına bağlı değil. YAML/XML parse geçti; serviste
doğrulanmadı. MFA/roller, action SHA pinleri, lisans envanteri, Windows EXE doğrulaması, PyInstaller
entrypoint kapsamı ve self-contained Reader'ın uygunluğu açık. Ayrıntı: `docs/signpath_basvuru_hazirligi_20261208.md`.
