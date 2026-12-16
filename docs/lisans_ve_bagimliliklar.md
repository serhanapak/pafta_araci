# Üçüncü taraf lisansları ve bağımlılık güvenliği (2026-12-08)

Proje sahibi **MIT** lisansını seçti; kökteki `LICENSE` geçerlidir. Üçüncü taraflar kendi
lisanslarıyla dağıtılır; [bildirimler](../lisanslar/THIRD_PARTY_NOTICES.md) wheel ve masaüstü paketine eklenir.
Bu belge hukuki görüş veya eksiksiz lisans uygunluğu sertifikası değildir.

## Bağımlılıklar ve lisansları

Sürümler geliştirme ortamındaki kurulu paket meta verisinden okundu (`importlib.metadata`).

| Bileşen | Sürüm | Lisans | Rolü | Dağıtımdaki yükümlülük |
|---|---|---|---|---|
| ezdxf | 1.4.5 | MIT | DXF okuma/yazma (çekirdek) | Telif ve lisans metnini koru |
| PySide6-Essentials, shiboken6 | 6.12.0 | LGPL-3.0 (veya GPL-2.0/3.0) | Masaüstü arayüz | Aşağıya bkz. |
| ACadSharp (kaynak, commit `d7fd6b0`) | 3.8.37 meta | MIT | DWG okuyucu yan süreci | `pafta/dwg_sidecar/vendor/ACadSharp/LICENSE` |
| CSUtilities (kaynak) | `a6505ab` | MIT | ACadSharp'ın bağımlılığı | `pafta/dwg_sidecar/vendor/CSUtilities/LICENSE` |
| System.Memory (koşullu NuGet referansı) | 4.6.3 | MIT | Eski hedeflere ait; etkin net10.0 hedefinde yok | Eski hedefler ayrıca incelenmeli |
| .NET 10 çalışma zamanı | — | MIT | Yan süreç | Self-contained Windows paketine girer; yalnız DLL kullanımında kullanıcı kurar |
| PyInstaller | 6.22.3 | GPL-2.0+ önyükleyici istisnalı | Yalnız paketleme aracı | İstisna sayesinde paketlenen uygulamaya lisans dayatmaz |
| numpy | 2.5.4 | BSD ve beraberindeki bileşen lisansları | Çalışma zamanı; ezdxf ve doğrudan numpy kullanan motor | Paket lisans envanterine dahil edilmeli |
| pytest ve diğer geliştirme araçları | — | Bileşene göre değişir | Test/geliştirme | Paketleme araçlarından ayrı değerlendirilir |

**PySide6 (LGPL-3.0) koşulları.** Paket (`paketleme/sca.spec`) tek dosya değil, klasör (`COLLECT`) üretiyor.
Qt kütüphaneleri ayrı dosyalar olarak durduğu için kullanıcı onları değiştirebilir; LGPL'nin "kütüphaneyi
değiştirebilme" koşulu için doğru yapı bu. Dağıtımda ayrıca:
- LGPL-3.0 ve GPL-3.0 metinleri, Qt/PySide6 bildirimleri ve kaynak bağlantıları `lisanslar/` ile pakete ekleniyor.
- Kullanılan Qt sürümünün kaynağına nasıl ulaşılacağı yazılmalı.
- Qt kütüphaneleri değiştirilmemeli (değiştirilmiyor).

## Bağımlılık güvenliği: durum ve eksikler

- `pyproject.toml` alt sınır veriyor (`ezdxf>=1.2.0`, `PySide6-Essentials>=6.8,<7`), kilit dosyası yok.
  Aynı kurulumun tekrar üretilebilmesi ve güvenlik denetimi için sürümleri sabitleyen bir kilit dosyası
  (`requirements.lock` gibi) önerilir.
- **2026-12-08 Python taraması:** geliştirme ortamındaki 18 kurulu üçüncü taraf paket/sürüm
  [OSV.dev](https://osv.dev) üzerinden sorgulandı; eşleşen bilinen açık **0**. Sorgular, sürümler,
  veri kaynağı ve gözlem zamanı [JSON raporunda](bagimlilik_guvenligi_20261208.json).
  Veri OSV.dev ve topladığı kaynak veritabanlarından gelir; kaynakların lisansları geçerlidir.
  Bu sonuç henüz bilinmeyen açıkları veya derlenmiş Windows paketinin farklı çözülmüş sürümlerini kapsamaz.
- **pip-audit çalıştırılmadı:** araç kurulu değildi; ayrı geçici ortamda kurulum denemesi ağ/indeks
  erişimi olmadan başarısız oldu. OSV sorgusu gerçek bir veritabanı kontrolüdür; `pip-audit geçti` denmiyor.
- **.NET:** `dotnet list ... package --vulnerable --include-transitive --format json` çıkış kodu 0;
  paket bulgusu döndürmedi. `dotnet package list --project ... --no-restore --include-transitive --format json`
  etkin `net10.0` hedefinde paket listesi olmadığını doğruladı. ACadSharp/CSUtilities proje/kaynak
  referansıdır; bu tarama onların kaynak kodunu veya .NET/Qt çalışma zamanını denetlemez.
- Tekrarlama komutları ve sınırlar: [güvenlik tarama notu](guvenlik_taramasi.md).
- ACadSharp kaynak olarak, sabit commit'te depoya alınmış (`VERSION.md`): yukarı akış güncellemeleri
  kendiliğinden gelmez; güvenlik düzeltmeleri elle izlenmeli.
- DWG okuyucu ayrı süreçte çalışır, kaynak dosyayı değiştirmez; analiz öncesi/sonrası SHA-256 karşılaştırılır.

## Tarihsel lisans seçenekleri (karar öncesi değerlendirme)

| Seçenek | Ne sağlar | Bu proje için not |
|---|---|---|
| MIT veya BSD-3 | En serbest; kapalı kaynak kullanım dahil | Bütün bağımlılıklarla uyumlu |
| Apache-2.0 | MIT gibi serbest + açık patent lisansı | Bağımlılıklarla uyumlu |
| GPL-3.0 | Türev çalışmalar da açık kaynak kalmak zorunda | PySide6 GPL seçeneğiyle uyumlu |
| AGPL-3.0 | GPL + ağ üzerinden sunulan sürümler de kaynak açmak zorunda | Ticari ürünleştirmeyi zorlaştırır |
| Kaynak görünür / tescilli (ör. ticari lisans) | Kullanım koşullarını sahip belirler | LGPL koşulları (yukarıda) yine geçerli |

Bu seçenek tablosu karar öncesi bağlamı korur; güncel proje lisansı MIT olarak seçilmiştir.
Bir seçeneğin listelenmesi bağımlılıklar için tek başına hukuki uyumluluk değerlendirmesi sayılmaz.
