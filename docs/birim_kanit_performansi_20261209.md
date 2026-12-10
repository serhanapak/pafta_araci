# Birim kanıt sayımı — eşdeğerlik ve performans (2026-12-09)

## Başlangıç kanıtı

Kullanıcı Kaggle'da 1.000 kapalı LWPOLYLINE kolon için profilli toplam 7.918 s,
`_kanit_sayilari` 5.255 s, `_ayni_fiziksel_geometri` 1.000.000 çağrı/4.799 s
bildirdi. Profilsiz 1k/5k/10k süreleri 3.067/53.331/201.154 s, 25k 300 s timeout.
Bunlar kullanıcı tarafından sağlanan harici ölçümlerdir.

`SCA-Kaggle-Test.zip` SHA-256 tekrar doğrulandı:
`2d1cd2bbefdc05be8dad85ecc5e3165cf2f364328b813a62921e6c2a6a4f55f2`.
Arşivdeki `pafta/birim.py` başlangıç yerel dosyasıyla bayt eşit:
`c9e928c2fe95e25573f3c93a5fa238344555b0886077ff471e651b4ccbd7e960`.
Bu karşılaştırma bir Git commit eşitliği varsaymıyor.

Eski algoritma her kanıt için önce `any`, sonra `next` ile temsilcileri tarıyor.
Ayrı N geometride iki taramanın toplamı tam N² kesin eşitlik çağrısıdır. Bu,
Kaggle'daki 1.000.000 çağrıyı açıklar.

## Birim zorlandığında kontroller neden gerekli?

`KatPaftasi` açık birimi analiz ayarı olarak alırken `birim_tahmin` sonucunu da
tutuyor. Ölçüm/fiziksel gözlem/bağımsız kaynak sayıları ve geometrik aday rapora
yazılıyor. Başlıkla aynı seçimin geometriyle çelişmesi, bağımsız kanıt yetersizliği
ve desteklenmeyen başlık sessizce geçerli fiziksel ölçek sayılamıyor. Çelişki veya
yetersizlik fiziksel ön kontrolü kapatabiliyor; yalnız başlık çelişkisi ve kullanıcı
ile yeterli geometrinin uyuşması mevcut koşullu ön tarama kuralını koruyor.

Bu dallar, kanıt toplama, MIN_ORNEK, birim aralıkları ve tolerans değiştirilmedi.
Açık birim verilince sayımı atlayan bir kısa yol eklenmedi.

## Seçilen yöntem ve güvenlik gerekçesi

- Çağrı yerelinde, tür ve köşe sayısına ayrılmış iki boyutlu hash kullanılıyor.
  Anahtar, köşelerin minimum x/y koordinatlarının hücresidir; köşe sırasına bağlı
  değildir. Önbellek çağrılar arasında çizim veya kanıt tutmaz.
- Eski eşitlik doğruysa iki nokta kümesinin minimum x/y değerleri de en çok çiftin
  toleransı kadar ayrılabilir. Hücre genişliği bütün kanıtlar için mümkün en büyük
  toleransın iki katıdır; bu yalnız aday arama genişliğidir. Kayan nokta farkları
  için de pay bırakır. Komşu 3×3 hücredeki temsilciler kesin teste gider.
- Hücre koordinatı `as_integer_ratio` ve tamsayı bölmeyle tam floor olarak
  hesaplanır. Çok büyük WCS koordinatlarında kayan nokta bölümünün hücreyi
  kaydırması ve negatif sınırların yanlış yuvarlanması önlenir.
- `_ayni_fiziksel_geometri` aynen çalışır: tür/köşe sayısı ve
  `max(a.olcu,b.olcu)*1e-8+1e-10` toleransıyla karşılıklı bütün köşeler.
- Adaylar eski grup oluşturma sırasına göre sınanır. Yaklaşık eşitlik geçişli
  olmayabileceğinden bağlı bileşen veya son eşleşme seçimi yapılmaz. Temsilci ve
  model/INSERT kaynak birleştirme davranışı korunur.
- Sonlu olmayan, pozitif olmayan veya indekslenemeyen kayıtlar eski doğrusal
  yola gider. Eski fonksiyon bu adla saklandı; yalnız adı değiştirilince AST'si
  eski dosyayla eşit. Kesin eşitlik fonksiyonu AST'si de aynı.

Sabit yuvarlanmış koordinat anahtarını nihai eşitlik saymak tolerans sınırında
grup kaçırabilir. Bu nedenle hash yalnız aday filtresidir. Dış indeks kütüphanesi,
geometri sadeleştirme veya daha geniş bir nihai tolerans eklenmedi. Aynı hücreye
yığılan farklı geometriler ve çok büyük ölçü aykırıları hâlâ karesel aday taraması
üretebilir; genel bir doğrusal en kötü durum garantisi yok.

## Kontrollü önce/sonra yöntemi

Araç `tools/birim_benchmark.py`: 40×40 cm kapalı LWPOLYLINE, KOLON katmanı,
600 birim aralıklı ızgara, INSUNITS=5. Her boyutun tek DXF'si iki algoritmada da
kullanılır. Ayrı, sıralı ve taze süreçler; `KatPaftasi` kurucu + `temizle`,
`birim_zorla='cm'`, `kapsam_onayli=True`; aks üretimi yok. İçe aktarma ve çizim
üretimi analiz süresinin dışında. Eski/yeni arasında değişen tek algoritma kanıt
sayımıdır; bütün programı farklı tarihsel commit'lerle karşılaştırmaz.
Zamanlama aşama bildirimlerini ve işlem sonundaki kaynak SHA kontrolünü de içerir.

Yerel macOS ARM64/Python 3.14.10; Kaggle süreleriyle doğrudan hız oranı çıkarılmaz.
Her boyutta bir eski/yeni eşli koşu; profilli koşu ayrı. Tam rapor JSON'unun hiçbir
alanı çıkarılmadan SHA karşılaştırılır; kaynak ve çıktı yolları aynı olduğundan
yol normalizasyonu da yapılmaz. Kaynak SHA her işlemden önce/sonra kontrol edilir.
Tepe RSS yalnız analiz sürecidir; alt süreçler dahil değildir.

| Kolon | Toplam eski → yeni (s) | Yalnız sayım eski → yeni (s) | Tam rapor / birim / kaynak |
|---:|---:|---:|---|
| 1.000 | 0.990 → 0.420 | 0.576 → 0.003 | Eşit / eşit / korundu |
| 5.000 | 16.186 → 1.907 | 14.335 → 0.030 | Eşit / eşit / korundu |
| 10.000 | 62.102 → 3.908 | 58.307 → 0.032 | Eşit / eşit / korundu |
| 25.000 | 374.491 → 9.631 | 364.971 → 0.078 | Eşit / eşit / korundu |

Bu eşli koşuda toplam süre oranları sırasıyla 2.36 / 8.49 / 15.89 / 38.89 kattır;
farklı çizimlere veya Kaggle donanımına genellenmez. Tepe analiz RSS eski/yeni
1k: 102.6/102.5, 5k: 185.9/186.2, 10k: 276.1/276.2, 25k: 578.0/577.7 MiB;
bu farklardan bellek kazanımı çıkarılmıyor.

Ayrı 1k cProfile koşusunda kesin eşitlik çağrıları **1.000.000 → 0**. Girdi
tekrarsız ve konumlar ayrı olduğundan tüm eski temsilciler hash ile eleniyor;
çakışma olduğunda nihai eşitlik kontrolü çalışmaya devam eder. Profilli toplam
3.285→1.221 s, sayım 2.069→0.010 s; bunlar profilsiz tabloyla birleştirilmiyor.

## Regresyon

Son odak grubu **112 passed (2.40 s)**. Toleransın altı/üstü, negatif ve pozitif hücre
sınırları, bütün köşe permütasyonları, çakışan/tekrarlı kayıtlar, farklı ölçü/tür,
model/INSERT kaynakları, geçişsiz ilk grup seçimi ve sabit tohumlu geniş koordinat
aralığı kapsanıyor. Bütün birim sonucu alanları eski algoritmayla karşılaştırılıyor.
UTM/döndürülmüş ve zorlanan birimin tam güvenlik raporu/source SHA testleri de
geçti. Başlıkla uyumlu ama geometriyle çelişkili seçim ve yetersiz kanıt hâlâ
fiziksel ön kontrolü `DEGERLENDIRILEMEDI` olarak kapatıyor; bütün rapor alanları
eski algoritmayla eşit.

Tam regresyon **1738 passed, 4 deselected (46.05 s)**. Gerçek pafta grubu
**4 passed, 1738 deselected (315.48 s)**: üç metamorfik vaka ve gerçek paftada
zorlanan birimin koşullu ön tarama kontrolü. Yeni geometrik sezgi olmadığı için
128 paftalık tam analiz turu başlatılmadı; nihai eşitlik ve birim güvenliği değişmedi.

Worker kayıtlarından bağımsız olarak dört girdinin ve rapor dosyalarının gerçek
baytları yeniden hash'lendi: 4/4 kaynak korundu, 4/4 tam rapor eşit ve bütün birim
sonuçları eşit. Ham JSON/rapor/log/pstats ve önce/sonra kaynak kodu Git dışı
`dogrulama/birim_kanit_performansi_20261209/` altında arşivlendi; DXF'ler kopyalanmadı.

Kaggle için gerekli motor dosyası `pafta/birim.py`; regresyonlar
`testler/test_birim_uzamsal_kanit.py`, yeniden ölçüm aracı `tools/birim_benchmark.py`.
Örnek: `python tools/birim_benchmark.py --output /kaggle/working/birim-kosu`.
Yeni ve boş bir çıktı dizini gerekir. Her algoritma için varsayılan sınır 1800 s;
`--profile --sizes 1000` ayrı bir çıktı dizininde profiler karşılaştırması yapar.
Yerel ölçümler Kaggle hız kazanımı sayılmaz.

Geometri/tolerans sezgisi eklenmedi. Commit, push veya release yapılmadı.
