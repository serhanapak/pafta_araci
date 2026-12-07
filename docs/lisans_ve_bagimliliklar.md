# Üçüncü taraf lisansları, bağımlılık güvenliği ve proje lisansı önerisi (2026-12-08)

Bu bir hukuki görüş değildir; dağıtımdan önce bir uzmana danışılmalıdır. Proje lisansı **seçilmedi**:
karar proje sahibinindir.

## Bağımlılıklar ve lisansları

Sürümler geliştirme ortamındaki kurulu paket meta verisinden okundu (`importlib.metadata`).

| Bileşen | Sürüm | Lisans | Rolü | Dağıtımdaki yükümlülük |
|---|---|---|---|---|
| ezdxf | 1.4.5 | MIT | DXF okuma/yazma (çekirdek) | Telif ve lisans metnini koru |
| PySide6-Essentials, shiboken6 | 6.12.0 | LGPL-3.0 (veya GPL-2.0/3.0) | Masaüstü arayüz | Aşağıya bkz. |
| ACadSharp (kaynak, commit `d7fd6b0`) | 3.8.37 meta | MIT | DWG okuyucu yan süreci | `pafta/dwg_sidecar/vendor/ACadSharp/LICENSE` |
| CSUtilities (kaynak) | `a6505ab` | MIT | ACadSharp'ın bağımlılığı | `pafta/dwg_sidecar/vendor/CSUtilities/LICENSE` |
| System.Memory (NuGet) | 4.6.3 | MIT | ACadSharp'ın bağımlılığı | Lisans bildirimi |
| .NET 10 çalışma zamanı | — | MIT | Yan süreç | Kullanıcı kurar; paket içine konmuyor |
| PyInstaller | 6.22.3 | GPL-2.0+ önyükleyici istisnalı | Yalnız paketleme aracı | İstisna sayesinde paketlenen uygulamaya lisans dayatmaz |
| numpy, pytest ve diğer geliştirme araçları | — | BSD / MIT / Apache-2.0 | Yalnız test/geliştirme | Dağıtıma girmez |

**PySide6 (LGPL-3.0) koşulları.** Paket (`paketleme/sca.spec`) tek dosya değil, klasör (`COLLECT`) üretiyor.
Qt kütüphaneleri ayrı dosyalar olarak durduğu için kullanıcı onları değiştirebilir; LGPL'nin "kütüphaneyi
değiştirebilme" koşulu için doğru yapı bu. Dağıtımda ayrıca:
- LGPL-3.0 ve GPL-3.0 metinleri ile Qt/PySide6 telif bildirimleri pakete konmalı (şu an konmuyor: **eksik**).
- Kullanılan Qt sürümünün kaynağına nasıl ulaşılacağı yazılmalı.
- Qt kütüphaneleri değiştirilmemeli (değiştirilmiyor).

## Bağımlılık güvenliği: durum ve eksikler

- `pyproject.toml` alt sınır veriyor (`ezdxf>=1.2.0`, `PySide6-Essentials>=6.8,<7`), kilit dosyası yok.
  Aynı kurulumun tekrar üretilebilmesi ve güvenlik denetimi için sürümleri sabitleyen bir kilit dosyası
  (`requirements.lock` gibi) önerilir.
- Bilinen açık taraması **yapılmadı**: `pip-audit` (Python) kurulu değil; .NET için
  `dotnet list package --vulnerable` NuGet'e ağ bağlantısı ister. İkisi de onay bekliyor.
- ACadSharp kaynak olarak, sabit commit'te depoya alınmış (`VERSION.md`): yukarı akış güncellemeleri
  kendiliğinden gelmez; güvenlik düzeltmeleri elle izlenmeli.
- DWG okuyucu ayrı süreçte çalışır, kaynak dosyayı değiştirmez; analiz öncesi/sonrası SHA-256 karşılaştırılır.

## Proje lisansı seçenekleri (karar sahibine)

| Seçenek | Ne sağlar | Bu proje için not |
|---|---|---|
| MIT veya BSD-3 | En serbest; kapalı kaynak kullanım dahil | Bütün bağımlılıklarla uyumlu |
| Apache-2.0 | MIT gibi serbest + açık patent lisansı | Bağımlılıklarla uyumlu |
| GPL-3.0 | Türev çalışmalar da açık kaynak kalmak zorunda | PySide6 GPL seçeneğiyle uyumlu |
| AGPL-3.0 | GPL + ağ üzerinden sunulan sürümler de kaynak açmak zorunda | Ticari ürünleştirmeyi zorlaştırır |
| Kaynak görünür / tescilli (ör. ticari lisans) | Kullanım koşullarını sahip belirler | LGPL koşulları (yukarıda) yine geçerli |

Karar soruları: kodun başkalarınca kapalı ürünlerde kullanılmasına izin verilecek mi; ileride ticari sürüm
planlanıyor mu; katkıcılardan telif devri istenecek mi.
