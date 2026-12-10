# Yayın öncesi son doğrulama — 8 Aralık 2026

Bu çalışma yereldir. Commit, push, release, SignPath başvurusu veya imzalama yapılmadı.
Başlangıç çalışma ağacı ve kaynak hash manifesti özel `dogrulama/yayin_oncesi_20261208/`
altında korundu. Önceki geliştirmeler korunuyor. Bu tur analiz motoru, birim politikası ve
 toleranslar değiştirilmedi; paketleme, test yardımcıları ve belgeler ele alındı.

## Doğrulama durumu

| Alan | Doğrulanan | Açık kalan |
|---|---|---|
| Tam test | 1660 geçti, 1 başarısız, 4 dışlandı; 42,93 s | Canlı RAM sorgusu normal macOS oturumunda tekrar |
| Paket gizliliği/kimliği/alt süreç odak testleri | 21 geçti; 1,66 s | Yeni Windows EXE üzerinde çalışma |
| Gerçek pafta regresyonu | Önceki v23: 128 iş; v22 ile 127 ortak paftada sayım farkı 0; kaynak hash'leri aynı | Bu, bütün paftalarda tam JSON/geometri/GT eşitliği demek değildir |
| Gerçek metamorfik test | Önceki motor doğrulaması 4/4; 321,70 s | Windows'ta aynı veriyle tekrar |
| macOS normal Finder | Önceki önizlemenin açıldığı kullanıcı tarafından bildirildi | Son paketin görünür kimlik/splash/7 dil kontrolü |
| Windows | Kaynak tarifleri ve sentetik test yardımcıları hazırlanmış | Güncel EXE üretimi ve ikinci bağımsız masaüstü testi |
| SignPath | Politika, başvuru metni, etkin olmayan entegrasyon taslağı ve hesap adımları | Başvuru, MFA teyidi, kabul, gerçek imzalı paket |
| Performans | P073 gerçek toplu akışı ABBA, 4 koşu; aşağıda | +%10,8 toplam farkın tüm paftalarda nedenleri |
| GPU | Qt/Apple resmî belgelerine dayalı deney planı | Normal masaüstü ve hedef GPU üzerinde ölçüm |

## Tam test ve donanım hatası

Komut: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q`.
Gerçek son satır: `1 failed, 1660 passed, 4 deselected in 42.93s`.
Hata: `testler/test_donanim.py::test_live_probe_on_this_system`; RAM toplamı `None`.
Bu oturumda `sysctl -n hw.memsize` ve `ps` izin engeli alıyor; `vm_stat` çalışıyor.
Bu, kısıtlı ortamın etkisine somut kanıttır; normal Finder/Terminal oturumunda testin geçtiği
iddia edilmiyor. Test atlanmadı, gevşetilmedi. Yeni bir paket gizliliği testi, önceki 1659 başarılı
kontrole eklendi. Normal oturum adımı: `paketleme/macos-normal-oturum.command` dosyasını Finder'dan
çalıştırın; aynı orijinal testi koşup yerel kanıtı özel doğrulama klasörüne yazar.

## Kontrollü performans sonucu

Önceki toplu ölçüm: 127 ortak paftada toplam 973,5 → 1078,7 saniye (%10,8 artış).
Bu değer tarihsel olarak korunuyor; sebebi kanıtlanmadan kapatılmıyor.

P073 için aynı `kosu.py` akışı kullanıldı: otomatik birim durması → kaynak etiketinden
kalibrasyon önerisini kabul ederek yeniden analiz. Zorlanmış `cm` profili farklı bir akıştır;
önceki 181,184 / 181,286 s profilleri bu toplu regresyonu tek başına açıklamaz.

| Sıra | Kod | Süre (s), ek JSON ölçümü hariç |
|---|---|---:|
| 1 | A: önceki işlev düzeltmeleri öncesi kaynak | 96,882 |
| 2 | B: bu turun başlangıcındaki mevcut kaynak | 96,487 |
| 3 | B | 95,975 |
| 4 | A | 96,985 |

A ortalaması 96,9335; B 96,231 s (~%0,72 daha kısa). İkişer örnek istatistiksel hız iddiası
kurmaya yetmez. Bu paftada %10,8 yavaşlama tekrarlanmadı. İki kod aynı mevcut bağımlılık ortamında,
seri süreçlerde koştu; makinenin ısıl/yük koşulları bütünüyle sabitlenmedi. `nice` öncelik isteği
her koşuda izin engeliyle reddedildi; ikisi de gerçek varsayılan öncelikte çalıştı.

Dört kaynak hash kontrolü geçti. İlk A ile ikinci B arasında tam raporda yalnız DWG dönüşümü
bildirimindeki `output_bytes` farklıydı; üçüncü/dördüncü rapor hash'i ilk A ile eşit. Çıktı yolunu ve
DWG özetinin bayt uzunluğunu normalize ettikten sonra kalan fark da bir bulgu detayındaki aynı
bayt uzunluğuydu. **P073 geometrisi, etiket alanları ve diğer tüm rapor alanları eşit.**

JSON `to_json` süresi 0,571–0,575 s. JSON'u hızlandırmak ana darboğazı çözmez. Önceki cProfile
ölçümünde belge açılışı/hazırlığı ~74,5 s (DWG ~41 s, bölge kopyası ~28,4 s), güvenli kayıt
~26,6 s (DXF yazma ~11,3 s + yeniden okuma), bölge profili ~23,9 s, öneriler ~16 s ve kiriş
~23,2 s idi. İç içe süreler toplanamaz. Önceki `rapor_json` aşama etiketine kadar geçen süre
JSON değil, kayıt işlemini de içeriyordu. Güvenli kaydın yeniden okuma/atomik değiştirme
kontrolünü hız uğruna kaldırmadık. Bu tur yeni motor optimizasyonu eklenmedi.

## Paketleme ve gizlilik

Önceki macOS paketinde pip'in `direct_url.json` dosyası yerel kurulum yolunu içeriyordu.
PyInstaller tarifine yalnız dist-info kurulum kayıtlarını (`direct_url.json`, RECORD,
INSTALLER, REQUESTED) ayıklayan filtre eklendi; sürüm METADATA'sı ve lisanslar korunuyor.
Gerçek Python runtime lisansı ve PyInstaller bootloader lisans/istisna metni de pakete ekleniyor.
Nihai hedef platformdaki bütün native bileşenler için lisans incelemesi yine gereklidir.

Windows hazırlama betiği tam test, DWG publish, paketleme, sentetik ön filtre/alt süreç,
yedi dil/metadata, kaynak güvenliği ve pip-audit kapıları içerir; başarısız adımda ZIP yayımlamaz.
**Bu betik Windows'ta henüz çalıştırılmadı.** CrossOver bu ortamda
`wineserver: bind: Operation not permitted` nedeniyle başlayamadı. Kaynak hazırlığı hazır EXE değildir.
[Test talimatı](windows_ikinci_bagimsiz_test.md).

## Manuel macOS kontrolü

Normal Finder oturumunda yeni uygulamayı açın: Dock/Finder/Cmd-Tab/menüde Structural CAD Analyzer,
SCA ikonu, okunur açık/koyu logo, 0.2.0 sürümü ve gerçek aşamalarla kapanan splash beklenir.
Yedi dilde menü/yükleme/hata durumlarını kontrol edin. Sentetik DWG'yi açın; sonra gerçek paftanın
kopyasında açma, iptal, yeniden açma, bölge/birim seçme ve ayrı çıktıya analiz yapın.
Bu ajan oturumunda ekran sayısı 0; görünür masaüstü doğrulaması yapılamadı.

## SignPath ve GPU

[Hesap/MFA/başvuru adımları](signpath_kullanici_adimlari.md) ve
[resmî şartlara göre hazırlık](signpath_basvuru_hazirligi_20261208.md) yerelde hazırdır.
Başvuru veya kabul gerçekleşmedi; `.example` dosyaları aktif workflow değildir.
[GPU deney planı](goruntuleyici_gpu_plani.md): raster/OpenGL karşılaştırması için somut ölçütler;
Apple Silicon Mac için eGPU önerilmiyor, ölçülmemiş performans düğmesi eklenmiyor.

## Sınırlamalar

Arkadaşın Windows raporundaki 9 özgün DWG bu test paketinde yok; bu bilgisayardaki kaynaklarla
aynı oldukları doğrulanamadı. Onların birebir yeniden testi veya GT doğruluğu tamamlandı denemez.
Bağımsız sayım yokken etiket kapsamı doğruluk yüzdesine dönüştürülemez. EN1998 profili gerçek Avrupa
paftalarıyla yeterli bağımsız doğrulamaya sahip değil. Profesyonel kullanımda mühendis incelemesi gerekir.

## Bu turdaki gerçek plan etiket/geometri deneyi

G01'in iki plan bölgesi ve K100 üzerinde temel, tek INSERT, iç içe INSERT ve bütün LINE
uçlarının ters çevrildiği temsil ayrı ayrı analiz edildi (12 analiz, 9 temel karşılaştırması).
Kaynaklar yalnız okundu; önce/sonra SHA-256 eşitliği kontrol edildi. Kaynak kopyaları ve ayrıntılı
sonuçlar yalnız özel doğrulama klasöründedir; gerçek çizimler dağıtım paketine alınmadı.

| Plan | Dikey eleman | Perde adayı | Kiriş adayları | Etiketli kiriş |
|---|---:|---:|---:|---:|
| G01 zemin | 17 | 3 | 25 | 25 |
| G01 normal | 14 | 3 | 19 | 19 |
| K100 | 18 | 0 | 122 (24 güvenilir + 98 belirsiz) | 24 |

Karşılaştırma kaynak handle grubunu, sınıfı, dikey merkez/konturu/kesit ölçülerini/etiket adayını,
kiriş güven durumunu, uç geometrisini ve eşleşen etiket kimliği/durumunu içerdi; yalnız adetlere
bakılmadı. Sayısal koordinat karşılaştırmaları altı ondalık basamakta yapıldı (motor toleransı
veya test kabul kuralı değiştirilmedi). Her dokuz karşılaştırmada semantik/geometrik fark 0.

Ham sıralı geometri JSON'u ters LINE varyantında G01 zeminde 1, K100'de 88 kirişte farklıydı:
her birinde yalnız iki uç noktasının sırası ters. Etiket ve güven sınıfı aynı; sırasız uç çifti
birebir aynı. Ham farklar silinmedi, özel raporda saklandı. Tek/çift INSERT karşılaştırmalarında
bu sıralama farkı da yoktu. Bu deney mevcut gerçek planların temsil değişiminde korunduğunu
gösterir; 9 Windows paftasının özgün dosyalarının yerini veya bağımsız GT doğruluğunu tutmaz.
