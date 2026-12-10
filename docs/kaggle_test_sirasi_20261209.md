# Kaggle iki testlik sıra bağımlılığı — 2026-12-09

## Kaynak ve yeniden üretim

Kullanıcının `SCA-Kaggle-Test.zip` arşivi salt okunur karşılaştırıldı. SHA-256:
`2d1cd2bbefdc05be8dad85ecc5e3165cf2f364328b813a62921e6c2a6a4f55f2`.
1100 dosyalı arşiv bir Git commit'i sayılmadı; çalışma ağacı içerikleri içeriyor.
Kaggle'a aynı baytlarla `.bin` adıyla yüklendiği ve rapor şemasının ayrıca eklendiği
bilgisi kullanıcıdan geldi.

İncelenen test dosyası, `gui/gorunum.py`, `gui/dil.py` ve iki conftest dosyası
yerel hata üretimi öncesinde arşivle bayt eşitti. `gui/app.py` yalnız önceki aşamanın
yükleme sonucu/kapanış korumasıyla farklıydı; bu yolda da aynı hata üretildi.
Diğer arşiv dosyaları gereksiz yere taranmadı veya çalıştırılmadı.

Yerel ortam macOS ARM64, Python 3.14.10, PySide6/Qt 6.12.0, pytest 9.2.0,
Qt offscreen. Kullanıcının verdiği sıra **1 passed, 1 failed (1.99 s)**;
aynı görünürlük assertion'ı eski 336. satırda başarısız oldu. İkinci test tek
başına **1 passed (2.34 s, tanı koşusu)**. Test dosyası/eşik/assertion değiştirilmeden
aşağıdaki kontrollü deneyler yapıldı.

## Kök neden kanıtı

`testler/conftest.py` her pytest sürecine geçici bir `SCA_AYAR_DOSYASI` INI'si
veriyor; bu dosya o süreçteki testler arasında paylaşılıyor. Pencere kapatılırken
`MainWindow._save_window_state()` geometriyi ve dock durumunu bu dosyaya yazıyor.
İlk testin küçük pencere geometrisi ikinci testte geri yükleniyor. Ayrı XDG
dizinleri bu açıkça seçilmiş INI'yi test başına ayırmıyor.

| Koşul | İkinci testin penceresi | Fit anında viewport | Fit ölçeği | 18 birim metin | Sonuç |
|---|---|---|---:|---:|---|
| İkinci test tek başına | 760×720 | 182×645 | 0.1422418271 | 2.56035 px | Geçti |
| İki test verilen sırada | 655×480 | 88×405 | 0.0671253566 | 1.20826 px | Başarısız |
| İlk testten sonra yalnız geometri anahtarı silindi | 760×720 | 182×645 | 0.1422418271 | 2.56035 px | 2 geçti |
| İlk testten sonra yalnız dock state silindi | 655×480 | 88×405 | 0.0671253566 | 1.20826 px | Aynı assertion başarısız |

Başarısız assertion anında scrollbar yerleşimiyle viewport **70×383**; metin
nesnesi mevcut, kaynak/layer açık, `data(1)` LOD bayrağı true. Sabit eşik
**2.0 px**, ölçülen metin 1.20826 px olduğundan gizleme doğru. Font (Sans Serif 9),
Fusion stili, 96 DPI, DPR=1 ve uygulama paleti test çifti içinde değişmedi.
Görünürlük eşiğinde, metin geometrisinde veya çizim motorunda hata kanıtı yok;
navigation testinin başlangıç geometrisi başka test tarafından değiştiriliyor.

## En küçük düzeltme

Yalnız `testler/test_gui_text_scale.py` içine, `SCA_AYAR_DOSYASI` değerini her
testin kendi `tmp_path/gui-settings.ini` dosyasına yönlendiren autouse fixture
eklendi. Aynı test içindeki pencereler ayar paylaşmaya devam eder; farklı testler
geometri/son dosya/dock tercihlerini devretmez.

Mevcut assertion'lar, metin eşiği, uygulamanın geometri kaydetmesi ve Qt çizimi
değişmedi. Yeni skip/xfail, rastgele sleep veya zorla metin gösterme eklenmedi.
Bu düzeltme için Kaggle'a yalnız bu test dosyasını aktarmak yeterli; bu oturumun
önceki performans/iptal değişiklikleri bu hatanın düzeltmesine dahil değildir.

Düzeltilmiş tanı koşusunda ikinci test yeniden 760×720, fit ölçeği 0.1422418271
ve metin 2.56035 px. Sonraki fit/scrollbar yerleşiminde 2.30144 px; tüm mevcut
zoom/pan/görünürlük/dock assertion'ları geçti. Doğrulama:

- Minimal çift **10/10 ayrı pytest sürecinde geçti** (her koşuda 2 passed; 2.09–2.74 s).
- Ters sıra **2 passed (2.18 s)**.
- Dosya bütünü **11 passed (4.90 s)**.
- Son tam regresyon **1688 passed, 4 deselected (45.00 s)**.
- `git diff --check` temiz. Assertion'lar arşivdekiyle aynı; arşive göre yedi
  satırlık tek ek autouse fixture'dır.

Düzeltilmiş `testler/test_gui_text_scale.py` SHA-256:
`2ef7f4b78842e9aac33dcfdf7d0ff8dbcd65f499a1839661d96e6690067cf460`.
Ham tanı JSON'ları, koşu logları ve yalnız bu dosyayı değiştiren patch
`dogrulama/kaggle_test_sirasi_20261209/` altında Git dışında tutuldu.

## Kaggle tekrar komutları

```sh
python -m pytest -q testler/test_gui_text_scale.py::test_restored_window_is_repositioned_inside_available_screen testler/test_gui_text_scale.py::test_viewport_zoom_anchor_pan_range_and_results_dock_geometry
python -m pytest -q testler/test_gui_text_scale.py
python -m pytest -q
python -m pytest -q -n 16
```

Yerelde pytest-xdist kurulu değil; kurulmadı ve `-n 16` başarısı iddia edilmiyor.
Kaggle doğrulaması kullanıcı ortamında bekleniyor. Gerçek pafta doğruluğu veya
Linux native masaüstü uyumluluğu bu testlerden çıkarılmaz. Commit/push yapılmadı.
