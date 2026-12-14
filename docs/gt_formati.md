# Doğrulama referansı (GT) formatı `sca-gt/1`

Bağımsız mühendislerin işaretlediği referans elemanlar için tek JSON dosyası. Ölçüm: `python -m tools.gt_olc --rapor <rapor.json> --gt <gt.json>`.

## Alanlar
| Alan | Değer |
|---|---|
| `sema` | `sca-gt/1` |
| `pafta_sha256` | İşaretlenen kaynak çizimin SHA-256'sı |
| `cizim_birimi_per_cm` | 1 cm kaç çizim birimi (cm çizim 1, mm 10, m 0,01) |
| `isaretleyen.rol` | `BAGIMSIZ_MUHENDIS`, `PROJE_SAHIBI`, … (kişi adı yazılmaz; `anonim_kimlik` isteğe bağlı) |
| `dogrulama_durumu` | `INSAN_DOGRULADI` ya da `INSAN_ISARETLEDI_DOGRULANMADI` |
| `motor_ciktisi_goruldu` | İşaretleyen SCA çıktısını gördü mü (yanlılık notu) |
| `kaynak_turu` | `INSAN`; sentetik üretici için `SENTETIK_URETICI` + `dogrulama_durumu=SENTETIK` |
| `elemanlar[]` | KOLON/PERDE: `merkez`, `kisa_cm`, `uzun_cm`; KIRIS: `eksen` (iki uç), isteğe bağlı `genislik_cm`; AKS: `eksen` |

Koordinatlar kaynak çizimin WCS ham birimidir.

## Kodla uygulanan kurallar
1. `kaynak_turu` INSAN ya da SENTETIK_URETICI değilse dosya reddedilir: motorun kendi çıktısı referans olamaz.
2. Doğrulanmamış ve sentetik referanslarda `dogruluk_olarak_sunulabilir=false` olur.
3. Eşleştirme eşikleri `testler/dogruluk/eslestirici.py` içinde ölçümden önce sabitlenmiştir.
4. Her tür için iki geçiş vardır: `kesin` (belirsiz adaylar çıkarılmış) ve `tum_adaylar`. Aradaki fark `belirsiz_dogru_aday` ve `belirsiz_yanlis_aday` olarak ayrı raporlanır; belirsiz aday doğru sayılmaz.
5. Ölçü hatası (`boyut_hatasi_cm`) ve konum hatası (`konum_hatasi_cm`) yalnız kesin TP'lerde hesaplanır.

## Paylaşılabilir sentetik benchmark
`python -m tools.sentetik_benchmark --output <dizin> --adet 20`: MIT lisanslı, gerçek pafta içermeyen DXF ve `.gt.json` çiftleri ile `manifest.json` (GT SHA-256). Sonuçlar yalnız üreticinin varsayımlarını ölçer; gerçek doğruluk değildir.
