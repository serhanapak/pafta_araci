# Structural CAD Analyzer 0.2.1 — Stability Update

This update focuses on application identity, DWG Reader error handling, safe source-file handling, and packaged helper-process reliability.

## Changes

- Adds the SCA logo and consistent application identity and version metadata to packaged builds.
- Validates DWG Reader JSON responses before use. Malformed responses now fail with a controlled error and temporary conversion output is cleaned up.
- Prevents writes to the source drawing when the output path resolves to the same file through an alternate path.
- Avoids repeated INSERT source-map scans for empty and already-resolved source chains.
- Improves helper-process startup in frozen desktop builds without requiring a visible console window.

## Important notes

- The analyzer provides preliminary checks and does not replace engineering review.
- EN 1998-1 support remains experimental.
- No general accuracy or performance percentage is claimed.

## Signing status

- SignPath is not configured or approved; a future Windows artifact must not be described as signed.
- The macOS build has only an ad-hoc local signature and has not been notarized by Apple.
- These builds are not production-signed release artifacts.

---

# Structural CAD Analyzer 0.2.1 — Kararlılık Güncellemesi

Bu güncelleme uygulama kimliğine, DWG Reader hata yönetimine, kaynak dosya güvenliğine ve paketlenmiş yardımcı süreçlerin güvenilirliğine odaklanır.

## Değişiklikler

- Paketlenmiş uygulamalara SCA logosu ile tutarlı uygulama kimliği ve sürüm bilgisi ekler.
- DWG Reader JSON yanıtlarını kullanılmadan önce doğrular. Hatalı yanıtlar kontrollü hatayla sonuçlanır ve geçici dönüşüm çıktısı temizlenir.
- Çıktı yolu başka bir yoldan aynı kaynak dosyaya ulaşıyorsa kaynağın üzerine yazılmasını engeller.
- Boş ve önceden çözülmüş INSERT kaynak zincirlerinde yinelenen kaynak eşlemesi taramalarını azaltır.
- Paketlenmiş masaüstü uygulamasındaki yardımcı süreçlerin görünür konsol penceresi gerektirmeden başlatılmasını iyileştirir.

## Önemli notlar

- Analiz ön kontroller sunar; mühendislik incelemesinin yerine geçmez.
- EN 1998-1 desteği deneysel durumdadır.
- Genel doğruluk veya performans yüzdesi iddia edilmemektedir.

## İmza durumu

- SignPath yapılandırılmadı veya onaylanmadı; Windows paketi imzalı olarak tanıtılmamalıdır.
- macOS derlemesinde yalnızca yerel ad-hoc imza vardır; Apple notarizasyonu yapılmamıştır.
- Bu derlemeler üretim için imzalanmış yayın paketleri değildir.
