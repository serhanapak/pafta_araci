# Otonom gece çalışması — 2026-12-09

Başlangıç: 2026-12-09T02:31:42.694821+03:00

## Durum ve güvenli başlangıç

Dal `gt/devam`, HEAD `f4ba46a`. Bilinen yerel uzak dal kaydına göre bir commit ileride; ağdan fetch yapılmadı, canlı uzak durum doğrulanmadı. Önceki staged/unstaged/untracked çalışmalar korunuyor. Kaynak ve yeni dosyaların hash manifesti, iki Git diff ve dosya yedeği yerel olarak alındı. Özel kayıtlar `dogrulama/gece_20261209/`, başlangıç kopyası `/tmp/sca-gece-20261209-baslangic/`.

Önceki 1659 passed/1 failed ve 4 gerçek test sonucu henüz bu tur tekrarlanmadı. 128/127 farkı ve v22/v23 süre artışı kayıtlar üzerinden araştırılıyor.

## İş sırası

1. Başlangıç testleri, kaynak güvenliği ve 128/127 kayıt uzlaştırması — devam ediyor.
2. Büyük pafta aşama/bellek profili ve yalnız kanıtlanan eşdeğer optimizasyon — bekliyor.
3. Windows ikinci paket, macOS paketi ve SignPath hazırlığı — bekliyor.
4. GUI/çeviri/hata yönetimi ve belge tutarlılığı — bekliyor.
5. Son regresyon ve kalan riskler — bekliyor.

Commit, push, release, başvuru veya izin aşımı yapılmayacak. Native grafik oturumu yoksa Cocoa yeniden başlatılarak çökme üretilmeyecek.

## Başlangıç doğrulaması

- Tam koşu: **1660 passed, 1 failed, 4 deselected — 43,46 s**. Tek hata `test_donanim.py::test_live_probe_on_this_system`: sandbox altında toplam RAM sorgusu `None`. Test değiştirilmedi/atlanmadı. Önceki 1659 sayısı bu koşuyu temsil etmiyor.
- v22/v23: 128 satırın tamamının süre/RSS dışındaki **bütün özet alanları eşit**. Eski araç `aday_birimle` dalını karşılaştırmıyor ve G04 kodunun ilk kaydını örtüyordu. G04 aynı SHA değil: 25,12 ve 25,59 MB iki kaynak dosyası aynı koda sahip. Dolayısıyla 127 kod, 128 farklı kayıt var; bir pafta koşudan eksilmemiş.
- Tam 128 satır süre toplamı 1062,4 → 1178,9 s (**%10,97 artış**). Bu tarihsel koşular donanım yükü kontrol edilmiş deney olmadığından neden veya kod regresyonu kanıtlamaz. Tam rapor/koordinat eşitliği de bu özet kayıtlarından çıkarılamaz.
- Eski kaynak manifestine karşı 128 dosya okundu: 127 eşit; **P105 mevcut SHA eski manifestten farklı**. Bu fark bu oturumun başlangıcında, kaynak yazımı olmadan bulundu. Güncel SHA ayrı kaydedildi; eski hız ölçümüyle doğrudan eşdeğer girdi sayılmayacak. Eski manifest değiştirilmedi.
- G02 aynı kod/ayar ile sınırlı süreli başlangıç profili sürüyor. Bu sırada motor dosyaları değiştirilmiyor.

Özel kanıtlar: `baseline-tests.log`, `all_rows_comparison.json`, `source_hashes.json`, `record_reconciliation.json` (`dogrulama/gece_20261209/`).

## Dosya güvenliği, paket ve yayın hazırlığı

- Sentetik ENOSPC ve `os.replace` izin hatası enjeksiyonları: mevcut çıktı baytları korundu, geçici DXF temizlendi. Gerçek kaynaklara deney yapılmadı. Kanıt: `save_failures.json`.
- Güncel Git indeksinde `dogrulama/`, `test_verileri/`, `.local-audit/` veya DWG/DXF yok (`tracked_data_audit.json`). Bu, eski Git geçmişinin veya uzak ref'lerin sızıntı denetimi değildir.
- Mevcut macOS uygulaması salt okunur incelendi: sürüm 0.2.0, bundle `tr.sca.structural-cad-analyzer`, ARM64, 195.873.436 bayt (symlink hariç dosya toplamı). `codesign --verify --deep --strict` exit 0. İmza **ad-hoc**, TeamIdentifier yok; Developer ID/notarization değil. Finder, Dock, gerçek pan/zoom ve kullanıcı kapanışı denenmedi. Paket değiştirilmedi.
- Windows ikinci test tarifi ve yardımcı süreç CI taslağı okundu. CREATE_NO_WINDOW, stdout/stderr/exit code ve timeout kontrolleri mevcut. Windows frozen EXE, antivirüs, kısayol ve Türkçe yol davranışı bu Mac üzerinde doğrulanmadı. Workflow çalıştırılmadı/push yapılmadı. Test belgesindeki ekran kaydı isteği kaldırılıp yazılı gözlem istendi.
- SignPath başvurusu **gönderilmedi/kabul edilmedi**. Mevcut politika ve örnek artifact/workflow dosyaları hazırlık niteliğinde. MFA/onaylayıcı seçimi, gerçek Windows DLL lisans envanteri, artifact kapsamının kabulü ve imza sonrası Windows doğrulaması açık. Sertifika/servis etkinleştirilmedi.
- Linux, düşük RAM'li Windows ve harici GPU için gerçek çalışma ortamı yok. CPU analizini GPU görünürlüğüyle ilişkilendiren yeni bir düğme/backend eklenmedi. Offscreen sonuçlardan native akıcılık çıkarılmıyor.
- Önceki OSV sonucu tarihsel; bu tur yeni çevrimiçi güvenlik taraması yapılmadı. Güvenlik veya lisans uygunluğu sertifikası iddiası yok.

## Üretim değişiklikleri — doğrulama sürüyor

1. `pafta/kat.py::_kaynak_zinciri_coz`: boş veya doğrudan çözülen INSERT zincirleri için tüm kaynak eşlemesini yeniden tarama kaldırıldı. Ters arama yalnız izole belgede çözülemeyen kaynak kimliği için, çağrı yerelinde yapılır; kalıcı cache yok. Kaynak kimliği sırası ve tekrarsızlaştırma aynı. 20.000 eski/yeni karşılaştırması eşit; G02 büyük pafta performans sonucu ve rapor eşitliği aşağıda.
2. DWG yan süreç JSON şekil hatası yeniden üretildi: `null`, liste, `notices:[null]` -> kontrolsüz AttributeError. Şekil doğrulaması eklendi; odak regresyon testleri aşağıda. Bu gerçek DWG dönüşüm başarısı testi değildir.

## Son doğrulama ve öncelikli üç açık iş

- DWG Reader JSON protokolü ve kaynak zinciri regresyon grubu: **45 passed (1,13 s)**. Testler bozuk kök JSON tipleri ve bozuk `notices` değerlerinde kontrollü `DwgDonusumHatasi`, geçici klasör temizliği ve kaynak baytlarının aynı kalmasını doğruladı. Gerçek DWG dönüşüm kalitesi bu testin kapsamı değil.
- G02 gerçek büyük pafta, eski/yeni kaynak koşusu: her iki ölçümde kaynak değişmedi; analiz raporu SHA-256 aynı (`d393fd49…3652df`), kolon/kiriş/eksen sayaçları aynı. Tam süre 216,489 s → 214,094 s (**%1,1 daha kısa**, tek koşu; toplam fark gürültüden ayrılamaz). cProfile'da `_kaynak_zinciri_coz`, 579 çağrı: 5,977 s → 0,082 s (**%98,6 daha az işlev süresi**). Bu, optimizasyonun büyük paftada çalıştığını gösterir; toplam analizde darboğaz değildir. 20.000 zincir / 10.000 sabit tohumlu sentetik karşılaştırma da eşit (`resolver_equivalence.json`).
- Yol haritasındaki ilk üç iş, yalnız tanı ölçümüne ilerletildi; geometri/birim/tolerans kuralı veya motor kodu değiştirilmedi:
  1. **P001 nervürlü/eğik kirişler:** bodrum planında 27 etiket, 32 geometrik ve 203 belirsiz aday; 23 etiket eşleşmesi. KB04, KB11 ve KB34 en yakın adaylarda sırasıyla 185, 163 ve 57 cm uzakta/belirsiz kaldı. Bu çıktı `_shared_rail_pairs` koşullarının hangisinde elendiklerini vermiyor; değişiklik için henüz yeterli tanı yok. Kullanıcı GT kontrol listesi mevcut.
  2. **P008 perde/aplikasyon çift sayımı:** tam pafta yeniden ölçümü 24 kolon + 1 etiketsiz `PERDE_ADAYI`; perde katmanı önerisi yetersiz. Plan-bölgesi bazlı elle sayımla eşleme yapılmadı; bu nedenle çift sayım düzeltmesi denenmedi.
  3. **G02 tepe bellek:** bu tur bölge analizi tepe RSS 1777,6 MiB; tepe `perde` aşamasında (aşama zamanında 125,719 s). Bu mevcut yöntemin ölçümüdür, tracemalloc nesne dökümü değildir; bellek tutan nesne belirlenmedi, optimizasyon uygulanmadı.
- Ölçüm dosyaları `dogrulama/gece_20261209/G02_before|after/`, test sonucu yukarıdaki odak grubudur. Önceki özel dosyalar korunmuştur.

## G02 perde aşaması bellek kaynağı (2026-12-09)

- `perdeleri_isle` ortak kolon katmanları için `_ortak_katman_adaylarini_ekle` → `_line_kapali_donguleri` yolunu çağırıyor. Bu yol bütün uygun LINE uçlarını kenar kayıtlarına alıyor; düğüm-komşuluk setleri, derece tablosu, aktif/kalan kenar kümeleri ve bileşen kümeleri kuruyor. Yalnız bu fonksiyon çevresindeki tracemalloc ölçümü **131,2 MiB geçici Python heap tepesi**, 2,014 s çalışma ve 4 çevrim verdi. Kaynak SHA `2f3bc077…14a7e48f`, rapor SHA `d393fd49…3652df`; kaynak değişmedi.
- Güvenli aday olarak komşuluk setlerini listeye indirme ve ikinci kenar kümesini kaldırma denendi. Önce/sonra rapor ve kaynak SHA aynı kaldı. Tek ölçümde RSS 2031,4 → 2029,5 MiB, süre 73,184 → 73,023 s; tracemalloc tepesi iki sürümde de 131,2 MiB. Fark gürültüden ayrılamadığı için bu mikro-optimizasyon **geri alındı**. Önceki 1777,6 MiB koşusuyla bu yeni RSS ölçümleri doğrudan kıyaslanmıyor.
- Sonuç: geçici grafik yapıları bellek baskısına katkı yapıyor; ölçülen aday değişiklik toplam tepe RSS'yi güvenilir biçimde düşürmedi. Kopya belge veya entity-listesi azaltımı denenmedi; geometrik davranış aynı kaldı.

Bu saf performans değişikliği için geometri, tolerans veya fiziksel güvenlik kapısı değiştirilmedi. Kaynak ve rapor SHA karşılaştırması tamamlandı; küçük toplam süre farkı kesin performans kazancı olarak sunulmuyor.

## v0.2.1 yayın doğrulaması (2026-12-09)

- 128 gerçek pafta v23 → v24: **0 analiz özeti/geometri farkı, 0 hata, 0 kaynak SHA değişimi**. Manifestte aynı anonim kodlu iki farklı kaynak bulunduğundan her satır ayrı sıralı çalıştırıldı. Süre 1178,9 s → 1153,6 s; tek koşu farkından performans iddiası çıkarılmadı. Ham v24 sonuçları özel dizinde, Git dışı.
- `pytest -m gercek`: **4 geçti, 1667 deselected (312,75 s)**. Dikey imzalar ve geri dönüştürülmüş merkezler, kiriş imzaları/sayıları ve etiketler eşit.
- Donanım testi sandbox'ta `sysctl` izni yüzünden toplam belleği okuyamadı; tekil test sandbox dışında **1 geçti (0,04 s)**. Test gevşetilmedi.
- macOS ARM64 paketinde sentetik DWG (12 LINE) Reader içinden dönüştü, kaynak SHA değişmedi; `open -a` ile uygulama açıldı ve süreç çalışır bulundu. Bundle ad-hoc imzalı; Developer ID, SignPath ve Apple notarizasyonu yok.
- Paket içindeki aynı macOS Reader ile özel kümeden anonim P004 DWG de çevrildi: 332 modelspace entity, 18 uyarı, 0 kritik geometri kaybı (`converted_with_warnings`); kaynak SHA değişmedi. Dosya yolu ve SHA rapora alınmadı.
- Windows/PyInstaller CI iş akışlarının YAML sözdizimi geçti; Windows runner/paket testi tetiklenmedi. Yayın raporu ve release metinleri güncellendi. Commit/push/release yapılmadı.
- Geometriyle ilgili kaynakların SHA-256: `bolge.py` `54d11141…18aff70`; `kiris.py` `80d3bf74…265f4911`; `profil.py` `3b1f8108…8602fde`; `perde_etiket.py` `db0c23a2…6d1841`.

## Bağımsız Windows saha testi — ilk iptal düzeltmesi (2026-12-09)

- Masaüstündeki `SCA-v0.2.1-Windows-Test-Raporu.zip` tam envanterlendi ve yalnız `/tmp` altına açıldı; hiçbir özel rapor/ek Git'e veya ağa gönderilmedi. RAPOR, HATALAR, JSON/CSV, olay kayıtları ve ilgili yeni GUI ekranları birlikte incelendi. Eski/yeni performans satırları farklı kapsam olduğundan hız karşılaştırması sayılmadı; R06–R09 yeni GUI kontrolleri ve tam pafta motor koşuları tamamlanmamış.
- H02'de iptal mesajı anında gösteriliyordu fakat kolon ve perde entity taramaları, perde geometrisi birleştirmesi ve paralel çizgi eşleme döngüsü iptal callback'i almıyordu. Ana entity taramalarına 32–64 öğede, daha ağır çizgi/yerleşim taramalarına 128–256 öğede kontrol eklendi. Geometrik formüller, birimler ve toleranslar değişmedi. Katman rolü henüz değiştirilmedi.
- 10.000 sentetik entity içeren kolon ve perde taramalarında önceden istenmiş iptal ilk kontrol noktasında **0,5 s altında** `AnalizIptalEdildi` üretti. Odak regresyon: **152 passed (3,05 s)** (`test_gui_worker_safety`, kolon/perde, açık çizgi çifti, geometri grubu, DWG Reader ve alt süreç testleri). Kaynak geometri eşdeğerliği gerçek Windows paftasında henüz ölçülmedi.
- Ekran okuyucu kayıtlarında iptal isteği sonrası durum çubuğu sonraki saniyede tekrar genel “analiz çalışıyor” sayacına dönüyordu. İptal isteği boyunca teyit ve geçen süreyi koruyacak durum eklendi. DWG yükleme sırasında çalışan ACadSharp süreci için 100 ms aralıklı event denetimi, terminate/wait/kill kapanışı ve temp klasör temizliği eklendi; `cp1254` bağımlılığı yerine UTF-8 replacement decoding kullanılıyor. Süreç iptal regresyonu gerçek kısa ömürlü yardımcı süreçle sınanıyor.
- Genişletilmiş odak regresyon, iptal teyidi ve kapatma bekleyişi görünürlüğü dahil: **154 passed (3,54 s)**. Windows alt-süreç/GUI davranışı Mac'teki sentetik süreç testiyle kanıtlanmış sayılmaz; Windows'ta gerçek DWG yükleme iptali tekrar edilmeli.
- Geometri/kayıt sonundaki iptal yarışı da kapatıldı: kaynak SHA doğrulamasından sonra ve sonuç sinyalinden önce bir son kontrol yapılıyor. Aşama sonrasında gelen iptalde worker sonuç yayınlamıyor ve kendi geçici DXF sahipliğini almıyor. Genişletilmiş regresyon: **155 passed (3,64 s)**.
- Tam test ilk koşusu **1670 passed, 2 failed, 4 deselected (44,62 s)**: beklenen sandbox donanım sorgu hatasına ek olarak yeni motor iletisi İngilizce kataloğa eksikti; ileti mevcut çevrilmiş iptal anahtarıyla eşlendi. Motor dili + GUI worker + DWG Reader/alt-süreç doğrulaması: **512 passed (2,23 s)**. Tam test son düzeltmeden sonra tekrar çalıştırılacak.
- H02'nin tam kök darboğazı bu raporla belirlenemiyor: iptal bekleyen 100 s oturumda aşama profili yok; >20 dakika tam pafta koşusu test aracı tarafından durdurulmuş. Ölçümde GUI süreç tepe çalışma kümesi 2,39 GB, private bytes 2,88 GB; CPU tepesi yaklaşık 2,13 mantıksal çekirdek. R05 seçili bölge tanı koşusu 60 s sınırında kesildi. Eski/yeni akış eşdeğer olmadığı için performans veya bellek gerilemesi/kazancı çıkarılmadı.
- Kapanışı erteleme mevcut; yeni zamanlı testler motor döngüsü iptalini kapsar, kapanış davranışının Windows native GUI tekrarı değildir. DWG sidecar iptal kodu eklendi, ancak R05 iptal gecikmesinin sebebi yükleme değil analiz döngüleri olduğundan bu kod R05 olayını tek başına açıklamaz. Raporun R05 DXF üzerine yazma testi geçerli değil (yanlış DWG okuyucu parametresiyle kurucuda duruyor); doğrulanmış koruma iddiası olarak alınmadı.
- H05 günlük klasörü açma bildirimi otomasyonla tekrar edilmedi; H06 COM kaydı ürün hatası kanıtı değil; H07 gerçek DWG duman anahtarı sentetik fixture geçişinden ayrı; H08 cp1254 hata kaynağının satırı kaydedilmemiş. Açık tema ekranında beyaz katman metin/ikon ve koyu çizim alanı görüldü; R05 analiz başlangıcı ekranında seçili plan yerine boş alan görünüyor. Bunlar için arayüz düzeltme aşaması henüz yapılmadı.

## Windows ikinci saha raporu tekrar incelemesi (2026-12-09)

- Kullanıcının düzelttiği tam adla `SCA-v0.2.1-Windows-Test-Raporu.zip` incelendi. RAPOR/HATALAR, performans ölçümleri, olay ve CSV kayıtları birlikte okundu; arşiv dışarı çıkarılmadı.
- R05 tam GUI oturumunda iptalden sonra yaklaşık 100 s bekleme ve 20 dakikayı aşan analiz bildiriliyor. Ölçüm dosyasında bu oturumun süreç tepesi 2.39 GB Working Set / 2.88 GB private bytes ve CPU tepesi 212.65% (tek mantıksal çekirdek=100); uzun analiz için aşama bazlı profil yok. R05 seçili kapsam tanısı ise farklı/ sınırlı akışta 60 s sürücü sınırında kesilmiş, 1.01 GiB Working Set görmüş. Bu verilerden tek bir geometri fonksiyonunu darboğaz diye atamak mümkün değil.
- GUI iptal/kapanış, 10.000 sentetik kolon/perde varlığında motor iptali, worker sonuç atma ve DWG yardımcı sürecini sonlandırma regresyonları odak kümesinde **32 geçti (1.86 s)**. Windows yerel EXE ile doğrulama hâlâ gerekli.
- Tam test yeniden başlatıldı ancak kullanıcı README yönlendirmesi sırasında durduruldu: o ana kadar **991 geçti**, bilinen donanım probu hatası `toplam_bellek is None` olarak tekrar görüldü; süreç tamamlanmadı ve tam regresyon sonucu sayılmaz. Test değiştirilmedi.
- README teşekkür metinlerinin güncel üç maddeli sürümü `5183b49` commit’iyle yalnız README.md ve README.tr.md olarak doğrudan `main` dalına push edildi. Bu commit saha testi çalışma ağacındaki diğer değişiklikleri içermiyor.
- Kullanıcının sıralama düzeltmesi ayrı `e7da4e9` commit’iyle yalnız iki README’de yapıldı ve `main`’e push edildi; Elif İlayda ilk sırada.
- “Okuma” aşamasında iptal boşluğu için bütün-pafta/bölge kopyalaması ve INSERT yaprak/yerleşim taramalarına periyodik callback eklendi. Geometri seçimi, koordinat ve tolerans kodu değişmedi. 10.000 elemanlı INSERT iptal regresyonu ve bölge/handle testleri **15 geçti (1.06 s)**; tam paket **1673 geçti, 4 seçili değil (43.46 s)**.
- R05’nin Windows DWG SHA-256 özeti yerel `test_verileri/` ve `dogrulama/` CAD dosyalarıyla eşleşmedi. Bu nedenle yerel tam R05 profil sonucu yoktur. Rapor verisi yalnızca bu oturumda “çizim okunuyor” durumunun 17:27’de görüldüğünü, GUI tepesinin 2.39 GB Working Set / 2.88 GB private bytes ve 212.65% tek-çekirdek normalize CPU olduğunu gösteriyor. Bölge/INSERT kopyası olası uzun aşamadır; kesin kök fonksiyon ve Windows sonrası iptal gecikmesi henüz ölçülmedi.
- README sıralama push’u dışında motor ve rapor değişiklikleri commit/push edilmedi. Diğer H01/H03–H08 ve Windows tekrarı açık.

## İkinci Windows saha raporu — güvenli düzeltmeler ve doğrulama (2026-12-09)

- H02 için bölge/bütün pafta kopyalama ve INSERT block yaprakları, MINSERT yerleşimleri, kolon ayak izi taramaları ve etiket ekleme döngülerine periyodik iptal kontrolü eklendi. Önceki iptal kanıtı dahil kolon/perde/bölge/INSERT sentetik taramalarında hızlı iptal testleri var. Kaynak koordinatları, eşik/toleranslar ve sınıflandırma kararları değiştirilmedi.
- R05 dosyası yerel özel CAD kümelerinde bulunmadığı için aynı çizimde önce/sonra süre, RAM, rapor SHA ve kaynak SHA karşılaştırması yapılamadı. Raporun 2.39 GB Working Set / 2.88 GB private bytes ve 212.65% CPU verileri süreç ölçümüdür; tek bir fonksiyon profili değildir. Bölge/INSERT tarama süresi olası adaydır, kesin darboğaz kanıtı yoktur.
- H05 hata günlüğü klasörü açılamazsa yol gösteren, panoya kopyalama düğmeli ileti eklendi. H07 sentetik DWG smoke testi genel DWG doğrulamasından açıkça ayrıldı; yanlış entity sayısı ve kritik geometri kayıpları başarısız sonuç üretir. H08 için donanım alt sürecinde UTF-8 + `errors="replace"` sabitlendi; cp1254 hatasının raporda satır kaynağı olmadığından kök kaynağın aynı subprocess olduğu kanıtlanmış değildir.
- Arayüzde açık paletle katman adı ve toolbar simgeleri için kontrast, sonuç paneli açıldığında kamera kadrajını koruma ve kayıtlı pencereyi görünür ekrana sığdırma eklendi. Hata günlüğü ileti test edildi. Açık palet/pencere grubu **3 passed (0.64 s)**; native Windows ve küçük ekran/DPI çeşitleri ayrıca doğrulanmadı.
- H01 otomatik perde rolü değiştirilmedi: R04 CSV’de 26 adayın hiçbiri kaynak etiketi taşımıyor, ölçüleri varsayılan ölçekten geliyor; GT olmadan gerçek perde sayılamaz. Genel “Panel” sezgisi ve otomatik rol kabulü eklenmedi. H06 COM kaydı için ürün hatası kanıtı yok; yeniden üretim yok.
- DXF kaynak üstüne yazma güvenliği doğru `KatPaftasi` API parametreleriyle 36 alias/kapsam/işlem senaryosunda, INSERT/TEXT/MTEXT/ATTRIB kaynak zinciri testleri ve değişmeyen kaynak SHA kontrolleriyle doğrulandı. ATTDEF ve SB/PB/KZ örneklerinin tüm bağımsız gerçek-Windows doğrulaması hâlâ açık.
- Odaklı yeni/doğrudan regresyon grubu **68 passed (3.59 s)**. Alt süreç kwargs beklentisi UTF-8/replacement parametrelerini denetleyecek biçimde güncellendi. Son tam regresyon **1681 passed, 4 deselected (43.97 s)**. Testler gevşetilmedi.
- R05 Windows DWG ile iptal gecikmesinin ve performansın gerçek önce/sonra ölçümü, GUI kapanışı, Windows helper/COM davranışı ve yeni macOS/Windows paket smoke testi yalnız Windows/macOS native ortamında tamamlanabilir. Bu pass için tam 128 pafta ve geometri regresyonu tekrarlanmadı; geometri karar kodu değiştirilmedi.

## Yaşam döngüsü ve sentetik performans devamı (2026-12-09)

DXF ön filtre iptal aktarımı, süreç toplama, kısmi çıktı temizliği ve yükleme GC/kuyruk kapanış yarışı düzeltildi. Tam test 1688 passed, 4 deselected (45.77 s). 10k/50k/100k rapor eşitliği, 500k tek tam koşu (531.216 s / 2986.9 MiB), 8 bellek tekrarı, ayrı profiler ve iki süreç deneyi tamamlandı. Python heap yaklaşık sabit; native RSS artışı ve etkisiz allocator relief açık kaydedildi. Ayrıntı docs/performans_ve_yasam_dongusu_20261209.md ve teknik denetim §47; ham kanıt dogrulama/performans_yasam_dongusu_20261209/ içinde. Geometri optimizasyonu, GPU/paralel ürün desteği veya commit/push yok. Sıradaki kullanıcı işi Kaggle iki testlik görünürlük reproduksiyonu.

## Kaggle iki testlik sıra bağımlılığı (2026-12-09)

ZIP SHA doğrulandı; ilgili dosyalar karşılaştırıldı. Qt 6.12.0 yerel minimal çift aynı assertion ile düştü. Ortak SCA_AYAR_DOSYASI INI geometri aktarımı kontrollü olarak ayrıştırıldı: küçük pencerede metin 1.208 px, eşik 2 px; geometri anahtarını silmek geçirdi, dock state silmek geçirmedi. Tek test modülüne test başına geçici INI fixture'ı eklendi; ürün/assertion/eşik değişmedi. Minimal çift 10/10 ayrı süreç, ters sıra 2 passed, dosya 11 passed, tam regresyon 1688 passed/4 deselected (45.00 s). Kanıt docs/kaggle_test_sirasi_20261209.md ve teknik denetim §48; ham log/JSON/patch dogrulama/kaggle_test_sirasi_20261209/ altında. Kaggle 16 worker tekrar doğrulaması açık; yerelde xdist kurulmadı. Commit/push yok.

## Birim kanıtı sayımı performansı (2026-12-09; §49)

Kaggle birim.py ile yerel başlangıç bayt eşitti. Eski N² any/next taraması, kesin tolerans/predicate korunarak konum hash adayıyla sınırlandı; ilk temsilci sırası ve kaynak/karar/güvenlik kapısı aynı. Eski fonksiyon ve predicate AST eşitliği doğrulandı. 1k/5k/10k/25k eski→yeni toplam 0.990→0.420 / 16.186→1.907 / 62.102→3.908 / 374.491→9.631 s. Tek eşli yerel koşullar; tam rapor/birim/kaynak SHA 4/4 eşit. Ayrı 1k profil kesin çağrı 1 milyon→0 (tekrarsız ayrı konumlar). 50 yeni vaka; odak112 passed, tam1738 passed/4 deselected (46.05 s), gerçek4 passed/1738 deselected (315.48 s). Detay docs/birim_kanit_performansi_20261209.md; kanıt/kod kopyaları dogrulama/birim_kanit_performansi_20261209/ içinde. Yığılmış veride en kötü durum karesel kalabilir. Kaggle tekrar ölçümü bekleniyor. Commit/push/release yok.

## Devir belgelerine vizyon ve SCA-002 doğrudan ürün ölçümü (2026-12-09 akşam; §57)

Proje sahibinin isteğiyle `PROJECT_STATE.md` başına kalıcı “Proje vizyonu, hedefler ve sınırlar” bölümü, sonuna “Tamamlanan çalışmalar (özet)” ile “Açık problemler ve kalan görevler (öncelik sırasıyla)” bölümleri eklendi; `CLAUDE.md` ve `AGENTS.md` yalnız işaret ve üç kısa kural taşıyor (yapısal analiz yazılımı değil; proje sahibi ile yapay zekâ hesabı sahibi ayrı; sentetik/deney sonucu gerçek/ürün sonucu değil). Öncelik sırası SCA-002 → SCA-004 → perde motoru doğrulaması oldu; SCA-004 bulgu metni depoda yok, proje sahibinden beklenir. Ürünün `etiket_olcek_onerisi` fonksiyonu kayıtlı seed'lerde ilk kez doğrudan koşturuldu: 30k'da 30.000/30.000, ilk 500'de 265 doğru / 101 kaçan çelişki / 73 çelişki / 61 yetersiz (deney 265/0/174/61). 10k üreticisi iki algoritmayı ayırt edemiyor. Ürün kodu değişmedi; gerçek pafta koşusu yok.

## SCA-002 çapraz temsil çelişkisi (2026-12-10; §58)

`pafta/etiket_olcek.py`: önerilen ölçek dışındaki standart ölçek kapalı şekil ve dört-LINE dikdörtgeni konumları birlikte sayılarak aranıyor; 5 konumda `CELISKILI`. Aynı kesit ölçülü, başka eleman kodu söylemeyen ve daha büyük çizilmiş LINE dikdörtgeni büyütülmüş detay sayılıp dışarıda tutuluyor (mevcut regresyon). Yalnız `ONERI → CELISKILI` geçişi var. Desteklenmeyen ölçek sayımındaki şekil × etiket taraması etiket ızgarasına indirildi (sonuç tam taramaya eşit); LINE döngü araması hatası kapalı öneriyi düşürmüyor. Ürün doğrudan: 500 ailesi 500/500, üç 10k aralığı 30.000/30.000, yeni 3.000 geniş seed ve SCA-001'in 450 durumu önceki ürünle alan alan aynı; yeni `tools/cross_representation_audit.py` 11.000 senaryoda sınanan 10 ailede 10.000/10.000 (önceki ürün dört çelişki ailesinde 0/4.000). 122 yeni test; tam pytest 1918 passed, 4 deselected (43.06 s). Hız: 10.000 etiketli kolon 7,49 → 0,41 s; kapalı öneri veren paftada LINE döngü araması artık her zaman çalışıyor (500.000 LINE için +2,5 ila +5 s). Gerçek pafta koşusu, commit, push yok. Açık: gerçek paftada etiket ölçeği kararının eski/yeni karşılaştırması (§37'deki 11 pafta), yalnız-LINE standart dışı ölçek grubu, kodsuz etiketli bağımsız büyütülmüş grup.

## SCA-004 kök nedeni (2026-12-10; §59)

Proje sahibi bulgu metnini verdi. Ürün kodu değiştirilmedi. `tools/parallel_beam_audit.py` ile MODE-3 ailesi tariften yeniden kuruldu: 1.000 senaryoda 658 tümü güvenilir / 342 karışık (40 cm 166/166, 50 cm 176/176), belirsiz kiriş 684. Kök neden `_tekrarlanan_dar_cizgi_alani_kaniti`: ±16 genişlik penceresine aynı genişlikte dört çiftin sekiz çizgisi sığınca tetikleniyor; iç kiriş koşulu eksen aralığı ≤ 7,75 × genişlik. Kapalı-form model beş ailede 5.000/5.000 senaryoda ürünle aynı; geometri hatası 0; etiketi eşleşen kirişler muaf. Düzeltme için üç seçenek §59'da; karar bekliyor. Kayıt `dogrulama/sca004_20261210/`. Yeni test dosyası 101 test.

## Perde motoru doğrulaması, ilk tur (2026-12-10; §60)

`pafta/perde.py` tamamı okundu; şüpheler ürün fonksiyonlarıyla sentetik çizimlerde denendi. Doğrulanıp düzeltilen: tam 135°/315° açık çizgi çiftinde yuvarlamaya bağlı zıt yönlenme (1.500 ötelemede 806 ve 805 kaçak), 180,0'a yuvarlanan açının ayrı yön kovasına düşmesi, ortak katman adayında ikinci temsilin kaynak ilişkisinin eksik ya da çift yazılması. `add_candidate` bütün-sınırlar taraması nokta ızgarasına alındı: 8.000 LINE 32,16 → 2,98 s, çıktı alan alan aynı. `tools/perde_audit.py` 8 aile × 500 senaryo (değişiklik öncesi kopyayla karşılaştırmalı): yeni motor 3.500/3.500, eski kopya köşegende 412, yatayda 274, ortak katmanda 0. Doğrulanıp değiştirilmeyen: 5,994–5,999 oran bandı gerekçesiz `BELIRSIZ`; katman önerisi MTEXT yön vektörünü ve aynalı TEXT konumunu okumuyor; açık çift havuzu ve ortak katman aday taraması karesel (2.000 + 2.000 nesnede 32,3 s). Tam pytest 2114 passed / 4 deselected (45,20 s). Gerçek pafta koşusu yapılmadı. Kayıt `dogrulama/perde_20261210/`.

## SCA-004 düzeltmesi: zincir kuralı (2026-12-10; §61)

Proje sahibi yön seçimini ajana bıraktı. `_tekrarlanan_dar_cizgi_alani_kaniti` ±16 genişlik penceresi yerine zincir üzerinde sayıyor: ardışık çizgi konumları arasındaki boşluk `kiris_en_max` + uç toleransını aşmadıkça aynı alan, aşınca ayrı. Sayı eşikleri, toleranslar, etiket muafiyeti ve gerekçe metni aynı; sınır verilmeden çağrılınca eski kural. İlk yazımdaki büyüyen pencere döngüsü tek sınırlı sorguya çevrildi (maliyet ve uzak çiftlerin kararı etkilemesi); kübik eğik sınır araması eski penceresinde bırakıldı. `tools/parallel_beam_audit.py` yeniden yazıldı (10 aile × 1.000): MODE-3 1.000/1.000 güvenilir, dişli alan 1.000/1.000 hepsi belirsiz, dokuz kural ailesinde parametrelerden hesaplanan beklentiyle 9.000/9.000. Denetim sırasında bulunan ve dokunulmayan kusur: kiriş genişlik sınırları pay bırakılmadan karşılaştırılıyor (tam 10 cm 303/400, tam 80 cm 331/400 çift); bu yüzden tam 10 cm'lik dişler ayrı ölçüm ailesine alındı. Test 225; kiriş testleri 392 passed. Çalışma ağacında, commit yok; gerçek paftada ölçülmedi.

## Katman önerisinde etiket metni okuma (2026-12-10; §62)

`perde_etiket` ve `kiris_etiket` etiket yerini ham `insert`, yönünü yalnız `rotation` alanından okuyordu. Yeni `geometri.metin_wcs_yonu`: MTEXT yön vektörü `rotation`'dan önce gelir; aynalı düzlemdeki TEXT'in açısı ve noktası o düzlemdedir. ezdxf 1.4.5 gözlemleri: `MText.ocs()` ekstrüzyondan bağımsız birim dönüşümdür (düzlem ekstrüzyondan kuruldu); patlatılan aynalı MTEXT WCS yön vektörü taşır; `add_mtext` sıfır yön vektörünü (1, 0, 0) yapar (test sahte nesneyle yazıldı). Olağan çizimde 3.000 + 3.000 senaryo bit bit aynı; 128 yeni test, 49'u eski okumada kalır. Gerçek paftada ölçülmedi.

## Perde aşaması arama dizinleri (2026-12-10; §63)

Kalan dört karesel arama (açık yüzün eşi, arada çizgi, çift × etiket, ortak katman adayı) üst küme veren dizinlere alındı; sınamalar ve sıraları aynı. Yanlış beklentim: yüzler arasından geçen ama ilk ucu dışarıda olan uzun çizginin engel sayılacağını varsaydım; mevcut kural çizginin ilk ucundaki enine konumu okuyor, test iki yönü de sabitliyor. Kalabalık küçük çizimlerde ızgara kurmak ek yük getirdi (500 çizimde 3,74 → 4,03 s); çizgi ızgarası ilk çift gerektiğinde kurulacak biçimde tembelleştirildi, dosya SHA'sı değiştiği için eşitlik kanıtı son dosyada yeniden koşturuldu: 60.000 çizgi kümesi ve 15.000 karışık çizimde fark 0, `tools/perde_audit.py` 4.000/4.000 aynı çıktı. Süre: 4.000 duvar 10,28 → 0,21 s; 4.000 kolon + 4.000 tarama 33,50 → 0,39 s. Tam pytest (çalışma ağacı) 2393 passed / 4 deselected.

## Commit ve push (2026-12-10; §64)

Proje sahibinin talimatıyla “kesin” sayılan üç iş (§62, §60, §63) `49fbb2c` üzerinde yeni `gt/motor-dogrulama` dalına ayrı commit'ler olarak kuruldu ve gönderildi; v0.2.1 alan testi dalına yeni motor davranışı girmesin diye o dala yazılmadı. Commit'ler ayrı bir temiz kopyada kuruldu, her adımda tam pytest koşturuldu (1667 → 1795 → 1890 → 1917), push öncesi eklenen satırlar ve commit iletileri özel ad/yol/e-posta için tarandı (0). CI dört işte geçti. SCA-004 (§61) ve SCA-002 çapraz temsil (§58) sezgi kuralı değiştirdiği için gerçek pafta karşılaştırmasını bekliyor, yerelde. Çalışma kopyasının dalı değiştirilmedi.

## v0.2.2-beta.1 aday sürümü (2026-12-10; §66)

Gece talimatı etkileşimli oturumda sürdürüldü. Sıra: uzak etiket denetimi (çakışma yok) → SCA-004 ve §58 için 128 paftada hafif eski/yeni karşılaştırma → aday dalın temiz kopyada grup grup kurulması (her grupta tam pytest) → aday motorla 128 pafta (v25) → 11 paftada ölçek önerisinin kaybolduğunun görülmesi ve etiket ölçeği değişikliklerinin aday daldan çıkarılması → sınır payı → son motorla 128 pafta (v26) → kalan iki farkın SCA-003'e bağlanması ve aday aday açıklanması.

Yanlış beklentim: §58 karşılaştırması 128/128 aynı çıkınca etiket ölçeği grubunu güvenli saydım ve commit ettim; oysa o karşılaştırma yalnız son adımı ölçüyordu, önceki adımlar (SCA-001/002) hiç ölçülmemişti. Tam koşu bunu yakaladı. Ders: bir dosyadaki değişiklik zincirinin yalnız son halkasını ölçmek, dosyanın tamamını doğrulamaz; sürüm kapısı her zaman commit edilmiş son kayıtla tam karşılaştırmadır.


# Otonom gece çalışması — 2026-12-13/14 (performans, bellek, kararlılık)

Dal `performans/bellek-ux`, gece başı `4e96b29`, taban `main` `b959355`. Yerel commit'ler (gönderilmedi): `e0e1b09` ortak geometri tablosu tüm-pafta geçişlerinde yazılmıyor (G04 bellek gerilemesi), `5ba4189` perde ortak katman tarama uyarısı, `1534b08` dil değişiminde belge devri, `3848055` çok paftalı anonim benchmark, `8edde23` disk dolu/izin/Unicode testleri, `87f3102` atomik dışa aktarım. Ayrıntılı rapor proje sahibinin masaüstünde (`SCA-Gece-Profesyonel-Optimizasyon-20261213/`, 00–16); özel ölçüm kayıtları `dogrulama/gece_20261213/`.

- Ölçüm yöntemi düzeltmeleri: analiz tepesi 10 ms örnekleyiciyle yalnız analiz penceresinde (önceki `ru_maxrss` JSON çevrimini de sayıyordu); GUI süreleri gerçek `QEventLoop` beklemesiyle (20 ms `processEvents`/`qWait` döngüsü GIL yüzünden arka plan işini 3 kat yavaşlatıyordu).
- Sonuçlar: ilk analiz tepesi G04 1.183 → 995 MB, G02 1.138 → 1.096, P073 1.102 → 1.065 (taban 1.040 / 1.154 / 1.133); ilk analiz +1–3 s; dil değişimi G02 16 → 4,9 s. Bellek (−%30–50) ve yükleme (−%20–40) hedeflerine ulaşılmadı.
- Reddedilenler: spekülatif paralel ayrıştırma, sanal kayıtların tembel üretimi, `gc.freeze()`, .NET sunucu GC'si (sahip kararına bırakıldı).
- Doğrulama: tam takım 4446 passed / 5 xfailed; 128 pafta v46 ↔ v45 yalnız beklenen perde uyarısı farkı (4 pafta); GUI yolu 5 pafta rapor SHA aynı; 40 yeni tohum × 34 metamorfik varyant fark 0 (sentetik); dayanıklılık koşusunda Python belleğinde birikim yok.

## Codex bağımsız denetimi NO-GO bulgularının giderilmesi (2026-12-13; §95)

- Girdi: Codex'in Beta.3 NO-GO kararı (yedi kusur B1–B7, ek kanıt istekleri). Dal `performans/bellek-ux`, taban `94dcc9e`, ürün ucu `bf1e28a` (13 commit, kusur başına ayrı) + test düzeltmesi `0dfface`; 2026-12-13 sahip talimatıyla gönderildi.
- Yöntem: dört iş dalında uygulama + bağımsız ters denetim; sahip talimatıyla ajan döngüsü ikinci denetimden sonra durduruldu, kalan bulgular elle düzeltildi (normal olmayan GT yolu, okunamaz kaynakta yanlış durum metni, aynı turda iki dil seçimi). Her kusurun regresyon testi eski kodda kalıyor.
- Benchmark: tek metrik tanımı ve tanımsız neden kodları; eksik referans ölçülmez; eşleştirme protokolü 2 (en çok eşleşme, en küçük maliyet, kanonik kimlik); güvenli kod ve ayrı kayıt klasörü; holdout/geliştirme kopya reddi (içerik, yol takma adı, sabit bağlantı, aile kodu); anonim çıktıda yol/ad/hata metni yok.
- GUI: dil değişiminde sonuçlar doğrulanmış kaynak sürümüne bağlı (worker'da yeniden hash, GUI'de O(1) stat, dışa aktarmada SHA denetimi); düğmeler yazı tipi/stil değişiminde yeniden uyar; atomik yazım umask'ı değiştirmez. Motor: X5 hücre doldurma boşluksuz (varsayılan yol bit bit aynı).
- Doğrulama: tam takım 4656 passed / 4 xfailed; v47 = v46 (128/128); tam rapor 127/127 bayt eşit; H01/P047 GT eski = yeni; gerçek GT'de sıra bağımsızlığı (200 permütasyon, fark 0); GUI bölge yolu 5 pafta rapor SHA aynı; G02 dil değişimi süresi değişmedi. Windows/Linux/CI doğrulanmadı.
- Push ve CI: CI 49093638956: Ubuntu 3.11/3.14 ve macOS geçti, Windows'ta 13 test kaldı: `test_gui_dar_dugme` başlangıç denetimi 195 px sabitini varsayıyordu; Windows yazı tipinde tam etiket sığmıyor, düğme doğru olarak ok gösteriyordu (ürün kusuru değil). `0dfface` genişliği max(195, tam etiketin ölçülen genişliği) yapar; bütün doğrulamalar aynı, eski `_DarDugme` ile her yazı tipi ölçeğinde 14/14 kalıyor. CI 49094980030 4/4 GEÇTİ (Windows 4644, macOS 4656, Ubuntu 3.14 4640, Ubuntu 3.11 4623 passed; hepsi 4 xfailed).
- Temizlik: eski koddan kalan 1.949 `sca-bench-*` geçici klasörü sahip talimatıyla denetlenip silindi (hepsi `tools/benchmark.py` kalıbı, çıktılarda `PAFTA_ARACI` işareti; açık tanıtıcı, süreç, sembolik bağlantı yok; 1,76 GB; 128 kaynak paftanın SHA'sı önce = sonra).
- X1/X2 (`basit_poligon` tolerans uygulanışı) ve X3 (kiriş uç listesi sözleşmesi) değiştirilmedi, Codex ikinci bağımsız denetimine bırakıldı. Merge ve Beta.3 yok.

## 2026-12-13/14 — Kritik mühendislik turu (dal `gelistirme/fable-critical-engineering`, yerel)
- Astra bulguları: A01, A02, A04, A05, A07, A08, A12 için yerel düzeltmeler; A11 açıklandı; A14 kök nedeni (RC'de `bd4fdb2` yok) yalıtılmış kopyada kanıtlandı; A03, A06, A09, A10 açık.
- Tur içi hatalar: A04 geçişi iptali yok sayıyordu (test yakaladı, düzeltildi); mutasyon kimlikleri çakıştı (yeniden adlandırıldı); senaryo kâhini komşu kenarı sınamıyordu (bant eklendi).
- `-m gercek`: K100 ölçek varyantı kalıyor (tabanda da). Başlık kutusu nedeni düzeltildi (`1a0dd47`), kiriş eşleştirme sınırı değiştirilmedi.
- Sahip talimatıyla durdurulan/başlatılmayan: RC + `bd4fdb2` 128 pafta (11'de durdu), `1a0dd47` 128 pafta, performans ölçümü.
- Push/merge/etiket/yayın yok.
