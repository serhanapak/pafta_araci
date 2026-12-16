# Dış paylaşım hazırlığı — 2026-12-08

Kısıtlar: geometri, birim ve tolerans algoritmalarına dokunulmaz; yeni analiz özelliği yok.
Commit/push öncesi özet ve gerçek test çıktısı gösterilir. Bu devam turu **henüz commit/push edilmedi**.

| İş | Güncel durum |
|---|---|
| README EN/TR: yedi dil, MIT, testler, H01/P047 | Güncellendi; eski ölçümler ve yanlılıklar korunuyor |
| TR/IT/ES/SV demoları | Yeniden çalıştırıldı: her biri 18 kolon, 2 perde adayı, 31 kiriş; kaynak SHA aynı |
| Kaynak dosyaya yazma çelişkisi | Üç API'de aynı fiziksel dosya reddediliyor; eski aynı-yol davranışı bilerek kaldırılıyor |
| Paket iş akışı | `.github/workflows/paket.yml` konumuna taşındı; üç platform; YAML doğrulandı |
| Windows/macOS/Linux kurulum | `kurulum.md`, Windows hızlı test ve self-contained DWG açıklaması güncellendi |
| Paket lisansları | Hedef platformun runtime wheel lisans metaverisi tarife eklendi |
| Gizlilik | Güncel izlenen özel veri dizini/DWG/kişisel yol 0; eski geçmiş temizliği açık |
| Bağımlılıklar | 18 Python sürümüne OSV sorgusu, 0 eşleşme; pip-audit yerelde kurulamadı; etkin .NET hedefinde NuGet paketi yok |
| Normal testler | Son kimlik/başlangıç turu: 1599 geçti, 1 canlı donanım sorgusu sandbox nedeniyle başarısız, 4 özel veri testi dışlandı |
| Gerçek pafta dönüşüm testleri | 4/4 geçti (312,45 s) |
| Paket kontrolü | Yerel macOS DXF paketi derlendi; lisanslar bulundu; paketlenmiş motor kolon=12 |

## Kaynak dosyası ve geriye dönük uyumluluk

`temizle`, `aks_uret`, `hatalari_isaretle`: kaynakla aynı fiziksel dosya reddedilir.
`os.path.samefile` ve çözülmüş yol karşılaştırması hardlink, symlink ve harf farkıyla aynı dosyaya
ulaşmayı kapsar. Bölge/blok özel hata iletileri korunur; blokta hardlink açığı da kapanır.

Eski CLI/API açıkça aynı giriş/çıkış verilirse atomik kayıt ve `.bak` ile izin veriyordu.
Bu davranış kaynak değişmez sözüyle çeliştiği için bilerek kaldırıldı. Geçiş: farklı çıktı yolu verin.
Alt düzey kayıt yardımcısının yedek desteği kaldı; analiz API'sinde kaynağa yazma izni vermez.
Farklı mevcut bir çıktının üzerine yazılabilir; otomatik yedeği garanti edilmez.

36 yeni durum: 3 API × tam/bölge/blok × aynı yol/symlink/hardlink/harf farkı.
Platformda desteklenmeyen bağ/harf-alias durumları açıkça skip edilir.
Reddetmede kaynak hash'i, bağ kimliği, yedek/geçici dosya oluşmaması sınanır.
Tekrar analiz testleri ayrı çıktı zincirinde aynı eleman/eksen/Z/handle beklentileriyle korunur.

## Önceki kaynak güvenliği turunun gerçek çıktıları

```text
1 failed, 1570 passed, 4 deselected in 37.63s
FAILED testler/test_donanim.py::test_live_probe_on_this_system

4 passed, 1571 deselected in 312.45s (0:05:12)

Build complete! The results are available in: /tmp/sca-share-dist
Runtime wheel licence files: present
Packaged smoke: 0 kolon=12
```

Canlı donanım hatası tek başına tekrar edildi: `sysctl -n hw.memsize` için **Operation not permitted**;
toplam bellek ve `ps` RSS sorgusu sandbox'ta alınamıyor. Test atlanmadı veya gevşetilmedi.
Temiz release temeli daha önce `1534 passed, 4 deselected in 37.51s` verdi.
Sandbox dışında canlı test tekrar sınanmalı; bütün testler yeşil denmiyor.

Kimlik/yardımcı süreç/macOS başlangıç turu son çıktısı:

```text
1 failed, 1599 passed, 4 deselected in 39.33s
FAILED testler/test_donanim.py::test_live_probe_on_this_system
```

Yerel `.app` kimliği/ikonu, DXF dumanı, kontrollü ekran-yok kapanışı ve kalan Windows/Finder testleri:
[`kimlik_ve_yardimci_surec_20261208.md`](kimlik_ve_yardimci_surec_20261208.md).

Yeni yerel paket macOS arm64 içindir; bu derlemede yayımlanmış DWG yan süreci yok, yalnız DXF sınandı.
128 pafta koşusu bu turda tekrarlanmadı: tespit sezgisi/geometri/birim/tolerans değişmedi;
normal testler, 4 gerçek pafta dönüşüm testi ve 4 demo çalıştırıldı.

## Windows release ve saha denemesi

Kullanıcı `f4ba46a` commit'ini main'e gönderdi.
[Actions koşusu](https://github.com/serhanapak/pafta_araci/actions/runs/48064359414) 4 dk 18 s'de başarılı;
[release](https://github.com/serhanapak/pafta_araci/releases/tag/v0.2.0-windows-rc.1) ve EXE içeren
95.898.450 bayt ZIP GitHub API'dan doğrulandı. SHA-256 release kaydındadır.
Bu ZIP sonraki dosya güvenliği ve lisans metaverisi değişikliklerini içermez.

Windows bilgisayarında demolar açıldı; gerçek statikler birkaç denemeden sonra açıldı.
Görünürlük kontrolleri çalıştı, analiz yapılmadı. Uyarının tam türü ve ilk açılış hatası için
arkadaşın Codex raporu bekleniyor: [saha kaydı](windows_saha_testi_20261208.md).

## Gizlilik ve açık geçmiş konusu

Önceki Claude taraması eski `gt/h01-olcum` dalının iki commit'inde parsel bilgisi bildirmişti.
Dal silme önceki oturumun otomatik onay incelemesinde reddedildi; bu tur silme/geçmiş yeniden yazma yok.
**Tam geçmiş temiz denmiyor.** Bu tur 22 yerel önbellek ref'i tekrar tarandı: geçmişte DWG yolu 0;
parsel ifadesi eşleşmesi olan ref 2. Bunlar aynı eski geçmişi taşıyor olabilir; benzersiz sızıntı sayısı değildir.
Güncel izlenen özel veri dizini 0, DWG 0, kişisel ev yolu eşleşmesi 0.
İki testteki önceki koordinat anonimleştirmesi korundu; testler geçti.
Ayrıntılar yalnız `dogrulama/dis_paylasim_20261208/` altında; gerçek isimler public belgeye yazılmaz.
Uzak ref'ler DNS kısıtı nedeniyle yenilenemedi; bu tekrar kontrol **yerel önbellek kapsamındadır**.
GitHub önbelleği ve kaynakların tamamı için sıfır sızıntı garantisi verilmez.

## Açık kalanlar

- Sandbox dışında canlı donanım testi; arkadaşın Windows ilk açılış/analiz raporu.
- Ağ erişimiyle pip-audit; Windows bağımlılık/çalışma zamanı taraması. [Ayrıntılar](guvenlik_taramasi.md).
- Eski sızıntılı dal/geçmişin izinli temizliği; GitHub önbelleği ayrıca değerlendirilmeli.
- Özet ve çıktılar incelendikten sonra commit/push; ilk Windows release'inin üzerine kendiliğinden yazma yok.
- P001 nervürlü/eğik kirişler, P008 çift sayım ve GT işleri bu turda çözülmedi.
