# SCA (Structural CAD Analyzer) — oturum rehberi

Yeni oturumda önce bunu, sonra `docs/teknik_denetim_20261206.md` §0, §10, §11'i oku.
`TASKS.md` (158 KB) tarihsel günlüktür; bütünüyle okuma, yalnız ilgili başlığı `grep` ile bul.

## Güncel durum (2026-12-06)
- HEAD `cfc8288` = origin/main. ~13 bin satır iş commit edilmemiş (29 M + 30 ??). Kullanıcı
  onayı olmadan commit/push/reset/clean yapma.
- Test: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q` → 676 passed (~9 s).
  Pytest gerçek pafta içermez; sayı doğruluk ölçüsü değildir.
- Doğrulanmış en kritik sorun: ortak INSERT normalizasyonu yok; iç içe blokta plan tamamen
  kayboluyor (deney: `dogrulama/claude_denetim_20261206/blok_deneyi.py`).
- Önerilen sıradaki işler (kullanıcı onayı bekliyor): 0) branch'e commit, 1) ortak okuma
  katmanı, 2) eleman bazında benchmark, 3) kapsam kapısı + rapor seviyeleri.

## Kurallar
- Kaynak DWG/DXF'e yazma; çıktılar ayrı dosyaya. Analiz öncesi/sonrası SHA-256 karşılaştır.
- `test_verileri/` ve `dogrulama/` özel müşteri verisidir (git dışı). Public dosyalarda
  gerçek dosya/kişi adı kullanma; `G01…` kodları + `dogrulama/claude_denetim_20261206/dosya_eslemesi.json`.
- Repo dışındaki kişisel klasörlere (holdout adayı H01: `dogrulama/claude_denetim_20261206/holdout_adayi.txt`) onaysız dokunma.
- Gerçek pafta komutu: `dogrulama/claude_denetim_20261206/probe_one.py <dosya> <cikis_dizini> [birim]`
  (repo venv ile, `-I`). DWG için ACadSharp yan süreci derlidir.
- Ground truth olmadan doğruluk yüzdesi yazma. Yeni sezgi eklemeden önce benchmark etkisini ölç.
- Uzun sonuçları `docs/` (anonim) veya `dogrulama/` (özel) altına yaz; konuşmaya yalnız özet.
