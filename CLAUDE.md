# SCA (Structural CAD Analyzer) — oturum rehberi

Yeni oturumda önce bunu, sonra `docs/teknik_denetim_20261206.md` §0, §10, §11'i oku.
`TASKS.md` (158 KB) tarihsel günlüktür; bütünüyle okuma, yalnız ilgili başlığı `grep` ile bul.

## Güncel durum (2026-12-06, 2. tur sonu)
- Branch `development/devralma-20261206` (push yok). main'e dokunulmadı.
- Test: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q` → 692 passed (~10 s).
  Gerçek pafta metamorfik regresyonu: `... -m gercek` (≈6 dk, yalnız yerel veriyle).
- Yapılanlar ve açık kalanlar: `docs/teknik_denetim_20261206.md` §13.
- İlk GT ölçümü (H01, dikey): TP 38 / FP 0 / FN 5 (5 FN muhtemel yanlış tıklama) → §14.
  SIRADAKİ: kullanıcı 5 FN'i doğrulasın; perde ayrımı (GTP) ve kirişler (GTB) işaretlensin;
  farklı ofisten ikinci holdout. Bellek: H01'de tepe RSS 3.2 GB.
- Yeni sezgi eklemeden önce: metamorfik testler + benchmark etkisini ölç.

## Kurallar
- Kaynak DWG/DXF'e yazma; çıktılar ayrı dosyaya. Analiz öncesi/sonrası SHA-256 karşılaştır.
- `test_verileri/` ve `dogrulama/` özel müşteri verisidir (git dışı). Public dosyalarda
  gerçek dosya/kişi adı kullanma; `G01…` kodları + `dogrulama/claude_denetim_20261206/dosya_eslemesi.json`.
- Repo dışındaki kişisel klasörlere (holdout adayı H01: `dogrulama/claude_denetim_20261206/holdout_adayi.txt`) onaysız dokunma.
- Gerçek pafta komutu: `dogrulama/claude_denetim_20261206/probe_one.py <dosya> <cikis_dizini> [birim]`
  (repo venv ile, `-I`). DWG için ACadSharp yan süreci derlidir.
- Ground truth olmadan doğruluk yüzdesi yazma. Yeni sezgi eklemeden önce benchmark etkisini ölç.
- Uzun sonuçları `docs/` (anonim) veya `dogrulama/` (özel) altına yaz; konuşmaya yalnız özet.
