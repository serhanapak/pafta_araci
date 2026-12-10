# Performans ve yaşam döngüsü denetimi — 2026-12-09

Bu kayıt yerel macOS ARM64/Python 3.14.10 ölçümlerini ve kod denetimini içerir.
Windows R05 çizimi bu ortamda bulunmuyor. Windows saha sorununun kapandığını
veya gerçek pafta doğruluğunu kanıtlamaz. Önceki yerel değişiklikler korundu;
commit, push, merge veya release yapılmadı.

## İkinci Windows saha testinin durumu

| Madde | Kodda mevcut durum | Kapanması için eksik kanıt |
|---|---|---|
| H01 perde rolü | Açık; Panel sözcüğü otomatik perde seçmiyor | Kullanıcı onaylı kanıt akışı ve GT/regresyon |
| H02 iptal | Bölge/INSERT ve eleman taramaları, geç analiz sonucu iptali önceki oturumda eklendi; bu tur DXF ön filtre alt süreci ve geç yükleme sonucu ele alındı | R05 aynı kaynak/kapsam/ayarla native iptal gecikmesi, kapanış ve yan süreç/temp kontrolü |
| H03/H04 görünüm | Kontrast, ekran sınırları, sonuç paneli/kamera düzeltmeleri mevcut | Uzun Türkçe metin, küçük ekran/DPI/native tema |
| H05 günlük klasörü | Açma başarısızsa kopyalanabilir yol sunuluyor; yerel test mevcut | Windows kabuk tekrarı |
| H06 COM | Ürünle ilişki doğrulanmadı | Yeniden üretim ve çağrı yığını |
| H07 DWG smoke | Sentetik fixture beklentisi genel dönüşüm durumundan ayrıldı | Gerçek Windows paketi ve DWG tekrarı |
| H08 cp1254 | Donanım sorgusunda UTF-8 replacement decoding var | Saha hatasının asıl satırı ve yeniden üretimi |

ATTDEF/SB/PB/KZ bağımsız Windows fixture kontrolleri de açık. Eski yol haritasında
aynı maddeleri açık gösteren tekrarlar bu tablonun kanıt düzeyini değiştirmez.

## Yaşam döngüsü ve kaynak güvenliği

- DXF ön filtre alt süreci iptal callback'ini almıyordu; bloklama sınırı 600 s idi.
  Callback varsa artık 100 ms aralıklı denetleniyor; iptal veya hata durumunda süreç
  öldürülüp `communicate` ile toplanıyor. İptal, senkron filtreye geri düşmüyor;
  kısmi filtre çıktısı siliniyor. Callback vermeyen çağrıların mevcut akışı korunuyor.
- Yükleyici GC sonrasında iptali tekrar denetliyor. Sonuç sinyali kuyruğa girdikten
  sonra gelen pencere kapatma/iptal isteği, büyük sahne kurulmadan sonucu bırakıyor.
- Pencere kapatma çalışan QThread'i zorla sonlandırmıyor; iptal isteyip kapanışı
  erteliyor. Önceki DWG Reader yolu terminate/3 s bekleme/kill/communicate içeriyor.
- Kaynak kopya/SHA denetimi, `KatPaftasi` kaynak hedefi/alias engeli ve ayrı atomik
  çıktı kaydı mevcut. Doğrudan `guvenli_kaydet` yardımcı fonksiyonu bir genel kayıt
  API'sidir; kaynak üzerine yazmama ürün garantisinin giriş kapısı `KatPaftasi`dir.
- Kalan sınırlamalar: ezdxf parse ve kayıt içindeki tek çağrı, plan bulucu ve bazı
  hazırlık çağrıları anında kesilemez. Alt süreç başlatma hatasındaki senkron ön filtre
  fallback'i de döngü içi iptal almaz. `KatPaftasi`nin doğrudan DWG kurucu yolu
  callback'i Reader'a geçirmiyor; GUI DWG yükleyicisi event geçiriyor. Bu nedenle
  bütün yollar için üst sınırlandırılmış iptal gecikmesi iddiası yok.

Odak doğrulama: ilk grup 57 geçti (2.69 s); DWG/yükleyici/worker/alt süreç grubu
63 geçti (3.56 s); geç yükleme sonucu korumasını içeren grup 45 geçti (1.98 s).
Gerçek kısa ömürlü test alt süreçlerinde iptal ve timeout sonrası süreç toplanması,
stderr/exit code/bozuk UTF-8 aktarımı ve kaynak baytlarının korunması sınandı.

## Sentetik ölçüm yöntemi

Araç: `tools/stress_audit.py`. Harici pafta girdisi kabul eden kullanıcı arayüzü yok;
kendi sentetik DXF'lerini yeni koşu dizininde üretir. Her boyut yeni analiz sürecinde,
tekrarlar aynı süreçte çalışır. Üretici ayrı süreçtedir.

Her 100 modelspace nesnesi: 2 kolon poligonu, 1 perde poligonu, 2 kiriş yüz çizgisi,
1 iç içe INSERT ve 94 ilgisiz AUX LINE. INSERT bir kolon yaprağı açar. Hücreler
uzaysal olarak ayrıdır; etiket yoktur, birim cm olarak açıkça seçilir. Bu dağılım,
yoğun taşıyıcı/etiket/hatch veya aynı yerde örtüşen çizgi stresini temsil etmez.

Süre `temizle` + `aks_uret` akışını, CPU süreç ortalamasını (bir çekirdek %100),
RSS yalnız analiz sürecini kapsar. Yardımcı süreç CPU zamanı ayrıca raporlanır.
Unix tepe RSS işletim sistemi yaşam boyu yüksek su işaretidir; tekrar başına bağımsız
tepe veya aynı anda tüm süreç ağacının toplamı değildir. Güncel RSS GC sonrasında da
ölçülür; RSS artışı tek başına nesne sızıntısı kanıtı sayılmaz. Belgelerin weakref
erişilebilirliği ayrıca kaydedilir. Windows'ta Unix `resource` tepesi yoksa `null` yazılır.

Tam rapor JSON'unda yalnız kaynak/çıktı dizini normalize edilerek SHA-256 karşılaştırılır;
sayaç eşitliğiyle yetinilmez. Girdi SHA önce/sonra kontrol edilir. cProfile ayrı koşuda
çalıştırılır; profilli sürelerden hız kazanımı çıkarılmaz. Zaman aşımı sürecin ve POSIX
alt süreç grubunun toplanmasıyla raporlanır. Ham sonuçlar `/tmp/sca-stress-20261209-*`
altındadır; özet sonuçlar bu belgeye aktarılır.

### İlk sıralı ölçüm (profiler kapalı)

| Modelspace nesnesi | Toplam süre 1 / 2 (s) | Yaşam boyu tepe RSS 1 / 2 (MiB) | Ortalama CPU 1 / 2 (%) | Tam rapor SHA |
|---|---:|---:|---:|---|
| 10.000 | 1.860 / 1.889 | 184.6 / 209.7 | 95.9 / 95.8 | Eşit |
| 50.000 | 12.985 / 13.304 | 450.4 / 549.0 | 98.4 / 98.7 | Eşit |
| 100.000 | 34.126 / 35.049 | 762.0 / 901.7 | 99.2 / 99.1 | Eşit |
| 500.000 | 531.216 / ölçülmedi | 2986.9 / ölçülmedi | 99.75 / ölçülmedi | Tek koşu; tekrar eşitliği ölçülmedi |

Bu üç boyutun kaynak SHA'ları korundu. Nesne sayısı açılan blok yaprağını içermez;
100.000 girdide sonuç 3.000 kolon, 1.000 kiriş ve 1.000 perde adayıdır. Bunlar bu
basit üreticinin beklenen sayılarıdır; gerçek pafta GT ölçümü değildir.

100.000 nesnede ilk tekrarın aşama süreleri: okuma/hazırlık 7.479 s, kolon 0.286 s,
kiriş 7.153 s, perde 1.423 s, dikey sınıflama 7.915 s, kayıt 4.140 s, aks 5.717 s.
İkinci tekrar sırasıyla 8.313 / 0.298 / 7.134 / 1.666 / 7.721 / 4.121 / 5.783 s.
Blok çözümleme okuma/hazırlık içinde yer alır; cProfile ayrımı ayrıca yapılır.

500.000 nesnede tamamlanan uzun koşu: okuma/hazırlık 84.524 s, kolon 1.516 s,
kiriş 161.758 s, perde 20.649 s, dikey sınıflama 209.937 s, kayıt 20.812 s,
aks 31.978 s. Kaynak SHA korundu; üreticinin 15.000 kolon, 5.000 kiriş ve 5.000
perde sayıları elde edildi. İkinci tam koşu yapılmadı. Araçtaki ilk sürümün tek
gözlemde verdiği `consistent=true` yalnız boş bir mantıksal eşitlikti; tekrar
kanıtı olarak kullanılmadı. Araç artık tek gözlemde bu alanı `null` kaydediyor.

### Ayrı cProfile koşusu — 100.000 nesne

Profil açıkken toplam 106.359 s; bu değer yukarıdaki profilersız sürelerle hız
karşılaştırması değildir. Aşağıdaki süreler kapsayıcıdır ve birbirleriyle örtüşür:

| İşlev | Çağrı | Kapsayıcı süre (s) |
|---|---:|---:|
| `kolonlari_isle` | 2 | 2.224 |
| `kirisleri_isle` | 1 | 18.403 |
| `perdeleri_isle` | 1 | 4.556 |
| `blok_tani` | 1 | 0.080 |
| `bolge_belgesi_olustur` | 1 | 4.918 |
| `_kolon_ayak_izi_sayisi` | 1.000 | 0.072 |
| `_dikey_siniflandir` | 1 | 18.790 |
| `_geometri_ayni` | 3.499.500 | 16.255 |
| `_ayni_fiziksel_geometri` | 4.000.000 | 7.582 |
| `_nokta_dogru_parcasi_mesafe` | 8.000.000 | 6.994 |
| `guvenli_kaydet` | 2 | 25.977 |
| ezdxf `readfile` | 3 | 20.539 |

Kolon fonksiyonu birim/aday hazırlığında da çalıştığından iki çağrı sayıldı.
Kaynak okumaya ek olarak iki güvenli çıktı doğrulaması DXF'yi yeniden parse ediyor;
bu güvenlik adımı kaldırılmadı. Modül bazlı yalnız kendi süreleri: ezdxf 40.198 s,
kiriş 10.842 s, perde 7.545 s, blok/bölge 0.831 s, kolon 0.190 s. Bunlar modül
işlerinin başka modüllerde harcadığı süreyi içermez.

Kodla eşlenen karesel yollar: `kat.py` perde/kolon sınırlarının çapraz eşlemesi,
`kiris.py` kiriş uçlarının bütün perde segmentlerine uzaklığı ve `birim.py`
fiziksel geometri karşılaştırması. İlk aday çözüm ölçülü bir uzamsal ön elemedir;
aynı toleransla nihai karşılaştırma ve kaynak/rapor eşdeğerliği korunmalı. Bu tur
bu alanlarda optimizasyon veya yeni geometrik sezgi uygulanmadı.

### Tekrarlı analiz ve bellek

10.000 nesnede 8 tekrar: süreler 1.91–2.04 s, tüm normalize rapor SHA'ları eşit.
GC sonrası RSS sırasıyla **175.9, 208.1, 233.2, 258.6, 283.7, 307.8, 331.9,
356.0 MiB**. İzlenen giriş/analiz belgelerinden her tur son iki belge erişilebilir;
önceki turların izlenen belgeleri bırakılıyor. “Bütün belgeler GC sonrası sıfır
olur” varsayımı ölçümde doğrulanmadı. Modül önbellekleri son taşıyıcı/kiriş
listelerini tutabiliyor. Bu gözlem, diğer Python veya native nesnelerde sızıntıyı
dışlamaz.

Ayrı 8 tekrarlı tracemalloc koşusunda GC sonrası canlı Python heap'i
**19.946 → 20.025 MiB** oldu; artış yaklaşık 81 KiB (ölçüm geçmişi de bu heap'te).
Raporlar yine eşit. İlk RSS koşusundaki yaklaşık 180 MiB artış böyle bir Python
heap büyümesiyle açıklanmadı. Son iki izlenen belge tutulmaya devam ediyor.

Mevcut `gui.donanim.bellegi_birak()` yardımcısıyla ayrı deney: her tekrarda GC ve
macOS allocator relief çağrısı sonrası RSS **174.8, 208.0, 234.1, 258.5, 283.6,
307.7, 331.8, 355.9 MiB**. Bu yöntem artışı gidermedi; çözüm diye önerilmiyor.
Canlı Python heap'i sızıntısı bu sentetik koşuda görülmedi; native allocator
tutulumu ile native sızıntı henüz ayrıştırılamadı. Genel “bellek sızıntısı yok”
sonucu çıkarılamaz. Windows ve gerçek GUI tekrarları ayrıca açık.

### Başarısız veya sonuçsuz denemeler

- İlk 500.000 nesne koşusu 300 s sınırında dikey sınıflamada toplandı. Öncesinde
  okuma 83.988 s, kolon 1.445 s ve kiriş 167.696 s tamamlandı. Tam sonuç/tutarlılık
  veya toplam süre olarak sunulmaz; kaynak SHA korundu. Tek tekrar için daha uzun
  sınırla yeniden ölçüm başlatıldı.
- Sandbox içindeki ilk koşuda güncel RSS sorgusu `None` döndü; bellek sızıntısı
  değerlendirmesinde kullanılmadı. Güncel RSS erişimi olan ortamda tekrarlandı.
- Önceki oturumdaki grafik komşuluk listesi/ikinci kenar kümesi değişikliği RSS'yi
  gürültüden ayrılabilir azaltmadığı için geri alınmıştı; yeniden uygulanmadı.
- macOS allocator relief tekrarlı RSS artışını gidermedi; motor/GUI varsayılanına
  yeni bir bellek bırakma çağrısı eklenmedi.

### Paralel pafta uygulanabilirliği

Aynı üretici dağılımıyla iki ayrı 50.000 nesnelik analiz, her biri taze süreç ve
ayrı çıktı dizini kullanarak karşılaştırıldı. Yerel sistem 11 mantıksal CPU bildiriyor.
İki süreci sıralı çalıştırma toplamı **27.211 s**, eşzamanlı iki süreç toplamı
**14.290 s** (bu tek deneyde 1.904 kat toplam iş hızı). Tekil analiz süreleri
sıralı 12.828/12.749 s, paralel 13.358/13.370 s. Dört raporun normalize SHA'sı
aynı; kaynak SHA korundu. Üretim zamanı bu toplamlara dahil değil.

Tek süreç tepe RSS'leri yaklaşık 450.5–450.8 MiB. Paralel süreçlerin ayrı tepelerinin
toplamı yaklaşık 901.5 MiB'dir; aynı anda ölçülen süreç ağacı tepesi değildir.
Bir paftanın gecikmesi bu deneyde kısalmadı; iki paftalık işin bitişi erkene geldi.
Gerçek büyük pafta, düşük RAM ve Windows/frozen testleri yapılmadan ürün özelliği
sayılmaz. Uygulamada paralellik eklenmedi.

Süreç izolasyonu ilk adaydır: ezdxf belgeleri değiştiriliyor, modül önbellekleri ve
GUI yüklemesindeki süreç geneli GC durumu paylaşılıyor. Thread'ler aynı belgeleri
ve bu durumu paylaşmamalı. Her worker'ın kendi girdisi/çıktı dizini, yönetmelik/dil
ayarları, iptal kanalı ve bellek bütçesi olmalı; Qt ana süreçte kalmalı. Bu mimari
değerlendirme, mevcut thread güvenliği veya gerçek pafta paralellik kanıtı değildir.

### GPU değerlendirmesi

Bu CPU profilinden çıkarım: nokta–segment uzaklığı ve sayısal kutu ön elemeleri,
çok büyük diziler halinde gruplanabilirse GPU deneyi için aday olabilir. Ancak
mevcut çağrılar küçük ve dallanmalı; önce karesel aday sayısını uzamsal indeksle
azaltmanın etkisi ölçülmeli. `_geometri_ayni` dört köşe, göreli tolerans ve kısa
devreli karşılaştırma yapıyor; GPU'ya taşımak eşdeğerlik ve aktarım maliyeti sorunu
yaratır. Bazı kutu/segment ön elemeleri zaten NumPy kullanıyor.

DXF parse/export, etiket/dictionary ilişkileri ve INSERT kopyalama şu profilde
GPU'ya hazır yoğun matris işi değil. Güvenli çıktı doğrulamasını atlamak kabul
edilmez. GPU deneyi, aktarım+hesap+geri aktarım toplamını ve aynı rapor/kaynak
SHA'sını ölçmeli; GPU donanım koşusu yapılmadı ve kazanç iddiası yok. Görüntüleyici
GPU çizimi motor analizi hızından ayrı bir çalışmadır.

Yaşam döngüsü değişiklikleri sonrası tam regresyon: **1688 passed, 4 deselected,
45.77 s** (Qt offscreen, geçici ayarlar, yerel macOS). Gerçek pafta metamorfik ve
128 pafta bu tur tekrarlanmadı; yeni geometrik sezgi veya tolerans uygulanmadı.
Native bellek artışının kök kaynağı açık. Ham JSON/log/pstats, DXF üretim çıktıları
kopyalanmadan `dogrulama/performans_yasam_dongusu_20261209/` altında Git dışında
arşivlendi. Bu aşama tamamlandı; sonraki iş kullanıcı tarafından verilen Kaggle
iki testlik metin görünürlüğü reproduksiyonudur.
