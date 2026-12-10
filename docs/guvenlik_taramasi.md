# Bağımlılık güvenlik taraması — 2026-12-08

Geliştirme ortamındaki 18 üçüncü taraf Python paketinin **adı ve sürümü** OSV.dev'e sorgulandı.
Özel pafta, kaynak kod, dosya yolu veya müşteri verisi gönderilmedi. Sonuç: **18 sorgu, 0 eşleşen bilinen açık**.
[Ham rapor](bagimlilik_guvenligi_20261208.json), gözlem zamanı, sürümler ve kaynak atfını içerir.
Veri OSV.dev ve topladığı kaynak veritabanlarından gelir; kaynakların lisansları geçerlidir.

Bu sonuç bilinmeyen açıkları, Qt/.NET/Python yerel çalışma zamanlarını veya sonradan başka sürümlerle
derlenen release'i kapsamaz. Özellikle Windows release bağımlılıkları kilitlenmemiştir; geliştirme
ortamı taramasının sonucu Windows ZIP'ine birebir aktarılmamalıdır.

## pip-audit

Yerelde `pip-audit` kurulu değildi. Ayrı geçici sanal ortamdaki kurulum girişimi paket indeksine
erişemedi; `No matching distribution found for pip-audit` çıktısı alındı. Bu nedenle **pip-audit geçti denmiyor**.
Sorgulanan 18 sürüm için OSV kontrolü tamamlandı; pip-audit ile tekrar kontrol ağ erişimi olan ortamda yapılmalı.

[PyPA'nın resmî pip-audit belgesi](https://github.com/pypa/pip-audit) uyarınca, kurulmuş ortamı taramak için:

```sh
python -m pip install pip-audit
python -m pip_audit --skip-editable --strict --format json --output pip-audit.json
```

Buradaki Python, taranacak ortamın Python'u olmalıdır. Bu komut burada çalıştırılmış örnek değildir.
Otomatik düzeltme (`--fix`) kullanılmadı; bağımlılık sürümleri değiştirilmedi.
Geçici tarama ortamı proje sanal ortamından ayrıdır.

## .NET

Çalıştırılan komut:

```sh
dotnet list pafta/dwg_sidecar/PaftaDwgReader.csproj package --vulnerable --include-transitive --format json
```

Çıkış kodu 0; JSON'da proje bulundu, paket veya açık listesi dönmedi. Ardından:

```sh
dotnet package list --project pafta/dwg_sidecar/PaftaDwgReader.csproj --no-restore --include-transitive --format json
```

etkin `net10.0` hedefini ve paket listesi bulunmadığını doğruladı. Kaynak kodda `System.Memory`
ve `System.Text.Encoding.CodePages` referansları yalnız eski hedef koşullarına bağlıdır.
ACadSharp/CSUtilities derlemeye kaynak/proje olarak girer; NuGet taraması onları denetlemez.
NuGet sonucu için ağdan güncel veri alındığına dair bağımsız doğrulama yapılamadı.

[Microsoft komut belgesi](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-package-list)
`--vulnerable`, `--include-transitive` ve JSON çıktı seçeneklerini açıklar.

## Açık kalanlar

- Ağ erişimi olan ortamda pip-audit çıktısı; Windows paketinde çözülmüş sürümlerin ayrı taranması.
- ACadSharp/CSUtilities kaynak kodu ile CPython/Qt/.NET çalışma zamanı güvenlik değerlendirmesi.
- Yeniden üretilebilir paket için sürüm kilidi ve hedef platform başına bağımlılık envanteri.

Bu belge bir güvenlik garantisi değildir; ölçülen kapsamı ve eksikleri kaydeder.

## Yayın öncesi yeniden kontrol (8 Aralık, yerel)

Son denetimde kurulu 18 paketin ad/sürümleri yukarıdaki OSV raporuyla karşılaştırıldı: değişiklik 0.
Bu yeni bir çevrimiçi açık taraması değildir. Hedef Windows ortamı aynı sürümleri çözmeyebilir.
`paketleme/windows-yerel-derle.ps1`, gerçek Windows ortamındaki çözülmüş sürümleri kaydeder ve
`pip-audit` başarısız olursa son inceleme ZIP'ini üretmez. Betik bu Mac'te çalıştırılmadı;
bunun sonucu güvenlik taraması geçti olarak sunulamaz. Otomatik bağımlılık yükseltmesi yapılmadı.

Güncel public aday dosyalarda kişisel mutlak yol taraması 0 eşleşme; izlenen özel doğrulama/pafta
klasörü dosyası 0, DWG 0. Bu yalnız mevcut çalışma ağacı taramasıdır. Yerel uzak-dal kayıtlarında
`origin/gt/h01-olcum` hâlâ var; önceki tarihsel gizlilik bulgusunun GitHub'dan tamamen silindiği
teyit edilmedi. Dal silmek tek başına erişilebilir commit/cache kopyalarını kaldırma garantisi vermez.
Onay olmadan geçmiş yeniden yazılmadı, dal silinmedi veya GitHub'a dosya gönderilmedi.
