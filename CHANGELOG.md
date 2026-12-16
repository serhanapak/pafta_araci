# Changelog

## 0.2.1 — Stability Update (unreleased)

### English

- Added the SCA logo and consistent application identity and version metadata for packaged builds.
- Hardened DWG Reader handling: malformed JSON responses now produce a controlled conversion error and clean up temporary output.
- Strengthened source-drawing protection against writing through alternate paths to the same file.
- Reduced repeated INSERT source-map scans for empty and already-resolved source chains. No general performance claim is made.
- Improved frozen-app helper-process startup so background workers do not require a visible console window.

### Türkçe

- Paketlenmiş uygulamalara SCA logosu, tutarlı uygulama kimliği ve sürüm bilgisi eklendi.
- DWG Reader hata yönetimi güçlendirildi: hatalı JSON yanıtları kontrollü dönüşüm hatası üretir ve geçici çıktıları temizler.
- Kaynak çizime alternatif yollar üzerinden aynı dosyaya yazmayı engelleyen koruma güçlendirildi.
- Boş ve önceden çözülmüş INSERT kaynak zincirlerinde yinelenen kaynak eşlemesi taramaları azaltıldı. Genel performans iddiası sunulmuyor.
- Paketlenmiş uygulamadaki yardımcı süreçlerin görünür konsol penceresi gerektirmeden başlatılması iyileştirildi.

> Release readiness is tracked in `docs/yayin_hazirlik_v0.2.1.md`. Historical and experimental geometry changes are not described as validated in this changelog.
