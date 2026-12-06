# SCA (Structural CAD Analyzer) — oturum rehberi

Yeni oturumda önce bunu, sonra `docs/teknik_denetim_20261206.md` §0, §10, §11'i oku.
`TASKS.md` (158 KB) tarihsel günlüktür; bütünüyle okuma, yalnız ilgili başlığı `grep` ile bul.

## Güncel durum (2026-12-06, 4. tur)
- `main` güncel: PR #2 (development/devralma-20261206) 2026-12-06 merge edildi. Yeni iş için main'den dal aç. Push kullanıcı onayıyla.
- Test: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q` → 768 passed (~22 s); CI: Linux/Windows/macOS her push. G02 tam pafta ≈7 dk.
  Gerçek pafta metamorfik regresyonu: `... -m gercek` (≈5,5 dk, 9 varyant, merkez+etiket dahil).
- Yapılanlar/açıklar: `docs/teknik_denetim_20261206.md` §13–§27.
- Ağır gerçek pafta koşularını TEK TEK çalıştır (paralel koşu makineyi aşırı ısıttı). G02 cm bölgesiz >30 dk.
- Arka plan koşusu sürerken `pafta/` kodunu değiştirme/stash'leme (sonuç karışır).
- GT (H01, §25): dikey 38/38, sınıf 38/38 (TBDY 2018 7.6.1.2); kiriş ham 53/24/1; kullanıcı 24 FP’yi gerçek kiriş/konsol onayladı → 77/0/1 (yanlılık notu §25).
- G09 (§26, KAPSAM DIŞI: başka ülke; hedef Türkiye+Avrupa): dikey 25/25, sınıf 8/25, kiriş 46/0/17; buna göre ayar yok. Sıradaki holdout: başka ofisten TR/AB paftası.
- P047 (§27, farklı TR ofisi, inceleme modu): dikey 25/25, sınıf 21/25 (4 BELIRSIZ), kiriş geometrik 36/0/6, tüm adaylar 42/0/0. Yanlılık notu §27.
  Açık karar: `temizle` uç yakalama/silme opt-in.
- Yeni sezgi eklemeden önce: metamorfik testler + benchmark etkisini ölç. H01/G09'a göre ayar yapma.

## Kurallar
- Kaynak DWG/DXF'e yazma; çıktılar ayrı dosyaya. Analiz öncesi/sonrası SHA-256 karşılaştır.
- `test_verileri/` ve `dogrulama/` özel müşteri verisidir (git dışı). Public dosyalarda
  gerçek dosya/kişi adı kullanma; `G01…` kodları + `dogrulama/claude_denetim_20261206/dosya_eslemesi.json`.
- Repo dışındaki kişisel klasörlere (holdout adayı H01: `dogrulama/claude_denetim_20261206/holdout_adayi.txt`) onaysız dokunma.
- Gerçek pafta komutu: `dogrulama/claude_denetim_20261206/probe_one.py <dosya> <cikis_dizini> [birim]`
  (repo venv ile, `-I`). DWG için ACadSharp yan süreci derlidir.
- Ground truth olmadan doğruluk yüzdesi yazma. Yeni sezgi eklemeden önce benchmark etkisini ölç.
- Uzun sonuçları `docs/` (anonim) veya `dogrulama/` (özel) altına yaz; konuşmaya yalnız özet.
