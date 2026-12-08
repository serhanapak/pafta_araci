# SCA (Structural CAD Analyzer) — oturum rehberi

Yeni oturumda önce bunu, sonra `docs/yol_haritasi.md` (sıradaki işler), `docs/teknik_denetim_20261206.md` §0, §10, §11 ve §25–§30'u oku.
Codex/diğer ajanlar için aynı kurallar `AGENTS.md`'de.
`TASKS.md` (158 KB) tarihsel günlüktür; bütünüyle okuma, yalnız ilgili başlığı `grep` ile bul.

## KALDIĞIMIZ YER (devir notu, 2026-12-07 gece; yeni hesap/Codex buradan başlasın)
- Kullanıcıyla HEP TÜRKÇE konuş. Öncelik MOTOR doğruluğu (kolon/perde/kiriş), hedef TÜM paftalarda doğru sonuç;
  CI maili/paketleme ikincil. Kullanıcı AutoCAD'de bakıp yazıyla cevaplar: şüpheli elemanı kelimeyle tarif et (LISP yok).
- Araçlar (özel, git dışı): `dogrulama/araclar/OKU.md`. 128 pafta: `surucu.py sonuclar_vN.jsonl`, sonra
  `dogrulama/araclar/v_kars.py sonuclar_v(N-1).jsonl sonuclar_vN.jsonl`. Her farkı açıkla; açıklanamayanı geri al.
- Önceki ölçüm: v14 = v12 + P050/P054/P056 perde adayı 0→20 (perde katmanı etiketten), başka fark yok; commit f76730f.
  Sonraki koşu v15 olacak; `v_kars.py sonuclar_v14.jsonl sonuclar_v15.jsonl`.
- v15 = ortak ray + etiket sahipliği (§40), commit edildi. Sonraki koşu v16; `v_kars.py sonuclar_v15.jsonl sonuclar_v16.jsonl`.
  P001 kalan: KB11 (iki yüz kesikli, parçalar atlamalı birleşiyor: nervür boşluğu 10 cm = kiris_en_min sınırında),
  KB04, KB13–15 eğik, KB34 eğik (gerçek kiriş), KB23 (ölçü ayrı satırda), KB22/25. Cevaplar kontrol dosyasında.
- KURAL (2026-12-08, kullanıcı): ONAYSIZ COMMIT/PUSH YOK; geometri/birim/tolerans değişikliğinden önce onay.
- 2026-12-08: kullanıcı nervür zinciri (geometri) değişikliğini ve aşağıdakilerin commit/push'unu onayladı:
  nervür zinciri + ortak ray etiket payı (v16 = v15, P001 etiketli 21→23); rapor `sema_surumu`; motor dili
  `dil_baglami`; GUI dil/birim uyarısı/bozuk dosya/tema/ilk açılış; docs/standart_kapsami.md,
  docs/lisans_ve_bagimliliklar.md (lisans SEÇİLMEDİ). Sonraki koşu v17: `v_kars.py sonuclar_v16.jsonl sonuclar_v17.jsonl`.
  Açık: bellek (G02 2,7 GB), pip-audit/.NET taraması (onay), LGPL metinleri pakete, P001 eğik kirişler/KB23.
- 2026-12-08 gece: §41 (donanım uyarlaması `gui/donanim.py`, yönetmelik adları her dilde, demo paftalar
  `ornek_pafta/demo/`) ve §42 (stres testi + hız: kapak ızgarası, kolon–kiriş ön elemesi, T-birleşimi, LINE sınırı)
  commit+push edildi (onaylı). v17 = v16 (127 pafta, 0 fark). Hız yamaları 11 paftada eski/yeni bayt eşit.
  CrossOver: ayrı şişe `SCA-Test` (Windows Python 3.12.10, depo kopyası C:\sca); Steam-2 şişesine dokunma.
  Onay bekleyen: KB23 geometri; ES/SV perde sözlüğü (MUROS-HA, K-BETONGVAGG, M/V etiket); LICENSE seçimi;
  kök `aks/ortak/temizle` modüllerini pafta/ altına taşıma; gui/app.py bölme. Avrupa gerçek paftası kullanıcıdan istendi.
  Kalan karesel yerler (§42): `_kaynak_etiket_eslesmeleri`, `_ayrik_kesit_notu_adaylarini_bagla`, `section_labels_for_support`.
- 2026-12-08 sabaha karşı (gece planı, onaylı; hepsi commit+push, dal gt/h01-olcum): v19=v18, v20=v19 (127 pafta 0 fark).
  AB kiriş etiketleri ve AB perde katmanları (`BETONGVAGG`, `MURO`+`HA`) YALNIZ EN profilinde; İsveççe aks adları;
  `ortak/cli_olcek/temizle/aks` → `pafta/`; `gui/app.py` 4 modüle bölündü; hız (G02 93,8→76,9 s); fuzz bulgusu
  takılma + `int(inf)` çökmeleri düzeltildi (600 fuzz koşusu temiz); CSV ondalık virgül; CLI hata metinleri Türkçe.
  `esdeger.sh` TAM RAPOR JSON'unu karşılaştırır; `ESKI_REF=<commit>` ile eski sürüm seçilir. Holdout T04–T15 ölçüldü
  (ayar yok, §43). v22 = v21 (127 pafta 0 fark). Sonraki koşu v23: `v_kars.py sonuclar_v22.jsonl sonuclar_v23.jsonl`.
  §44: aynalı plan birim kapısı + T05 pafta türü satırı YAPILDI (T05 artık holdout değil). Gerekçeyle YAPILMADI:
  KB23, G02 bellek seçenek 1 (önce tracemalloc profili), MTEXT kesit notu, L-terfi, tolerans merkezileştirme,
  LICENSE (kullanıcı seçecek). Ayrıntı: docs/teknik_denetim_20261206.md §44.
- 2026-12-08 akşam: gece turu main'e SQUASH ile gitti (`7da529d`); çalışma dalı artık `gt/devam`. Lisans MIT.
  Tam durum: `docs/durum_raporu_20261208.md`. Uzak `gt/h01-olcum` silinmedi (izin); parsel no içeriyor, kullanıcı silecek.
  KURAL: GitHub'da hiçbir yerde gerçek pafta/ad/parsel yok; push öncesi `git grep` taraması.
- Yarım iş varsa bu bölüme yaz (commit/push yalnız onayla).
- Açık motor işleri (öncelik sırası):
  1. P001 nervürlü döşeme kirişleri (KB04, KB10–KB15): karşı kenar birden çok kirişi geçen uzun ray; rayı
     etiket/kolon sınırlarında bölmek gerek. CEVAP GELDİ (ekran resimleri, dosyanın sonu
     `dogrulama/manuel_kontrol_20261207/P001_nervurlu_kirisler.md`): KB x/32 = döşeme içi gizli kiriş; bir yüz
     sürekli çizgi, öbür yüz cep (dikdörtgen) uçlarının kesikli hattı; NB = nervür, kiriş değil.
  1b. HIZ (kullanıcı sert istedi): 128 pafta ≈1190 s, yarısı G02/P073/P105/G04×2. G02 profil: kiriş ~100 s,
     ezdxf okuma ~43 s, bölge belgesi ~44 s, kayıt ~36 s. Her hız adımında `dogrulama/araclar/esdeger.sh` ile
     eski/yeni bayt eşitliği.
  2. P008 etiketsiz PERDE_ADAYI; aplikasyon paftasında 1/50 plan + 1/25 detay çift sayımı (§37 c).
  3. İsveççe katman adları: PELARE (kolon), BALK/BALKAR (kiriş) eklenecek; VÄGG eklenmeyecek (her duvar, MURO gibi).
  4. Hız: `link_hatch_and_carrier_evidence`, `_tekrarlanan_dar_cizgi_alani_kaniti`, ezdxf okuma/kayıt.
  5. TR holdout T04–T15 ile bağımsız ölçüm (bunlara göre ayar YAPMA).
- Paketleme: `paketleme/sca.spec` (PyInstaller venv'de kurulu), macOS .app çalışıyor. `paketleme/paket.yml`
  Windows/Linux CI; GitHub token'ında `workflow` izni yok, açılırsa `.github/workflows/`'a taşı.

## Güncel durum (2026-12-07, 5. tur; §30 Avrupa katman sözlüğü + İspanya paftaları E04–E10)
- `main`: PR #2 2026-12-06 merge edildi. Açık iş dalı `gt/h01-olcum` (main'e push/PR yok; kullanıcı söyleyince). Push kullanıcı onayıyla.
- Test: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q` → 1457 passed (~27 s); CI: Linux/Windows/macOS her push. G02 tam pafta ≈4 dk (§39 sonrası 238 s); 128 pafta ≈19 dk.
  Gerçek pafta metamorfik regresyonu: `... -m gercek` (≈5,5 dk, 9 varyant, merkez+etiket dahil).
- Kullanıma hazırlık özeti: `docs/kullanima_hazirlik_20261207.md` (açık kararlar dahil: tam 6,0 oran bandı).
- Yapılanlar/açıklar: `docs/teknik_denetim_20261206.md` §13–§29 (§29: tam kod okuması, yuvarlama toleransı 2e-4, CLI `--etiket-olcegi`, 44 durma = kat planı olmayan paftalar).
- Ağır gerçek pafta koşularını TEK TEK çalıştır (paralel koşu makineyi aşırı ısıttı). G02 cm bölgesiz >30 dk.
- Arka plan koşusu sürerken `pafta/` kodunu değiştirme/stash'leme (sonuç karışır).
- GT (H01, §25): dikey 38/38, sınıf 38/38 (TBDY 2018 7.6.1.2); kiriş ham 53/24/1; kullanıcı 24 FP’yi gerçek kiriş/konsol onayladı → 77/0/1 (yanlılık notu §25).
- G09 (§26, KAPSAM DIŞI: başka ülke; hedef Türkiye+Avrupa): dikey 25/25, sınıf 8/25, kiriş 46/0/17; buna göre ayar yok. Sıradaki holdout: başka ofisten TR/AB paftası.
- P047 (§27–§28, farklı TR ofisi, inceleme modu): düzeltmelerde kullanıldı → ARTIK HOLDOUT DEĞİL. Düzeltilmiş GT: dikey 25/25, sınıf 25/25, kiriş 38/0/0.
  Açık kararlar (kullanıcı): `temizle` uç yakalama/silme opt-in; ölü `isleyici.py` silinsin mi. GUI yedi dilli (gui/dil.py TR, gui/dil_de|fr|it|es|sv.py; testler SCA_DIL=en; kılavuz gui/kilavuz/kilavuz_<dil>.md, F1; Qt düğmeleri qtbase_<dil>.qm). Motor iletileri pafta/dil.py `_m/_mf` + pafta/dil_en|de|fr|it|es|sv.py (425/425; varsayılan tr; SCA_MOTOR_DILI; GUI kendi dilini verir). Terimler docs/terim_sozlugu.md. Yönetmelik profili pafta/yonetmelik.py: TBDY2018 varsayılan, EN1998-1 deneysel (maddeler BS EN 1998-1:2004 metninden okundu; EN 1992-1-1 metnine ulaşılamadı; Avrupa GT yok). Tam 6,0 oran = PERDE_ADAYI (kullanıcı kararı).
- 128 pafta toplu koşu: `$CLAUDE_JOB_DIR` betikleri geçici; sonuçlar `dogrulama/tum_paftalar_20261206/sonuclar_v*.jsonl`.
- Yeni sezgi eklemeden önce: metamorfik testler + benchmark etkisini ölç. H01/G09'a göre ayar yapma.

- §36: TR holdout T01–T18 (`dogrulama/tr_holdout_20261207/`) ölçüldü; çoğu kalem katmanlı (PENC*), kiriş 0 → sıradaki büyük iş. Etiket ölçeği mobilya yazısını reddeder.
- §39: hız 2. adım (v9=v10, 1110 s); GUI: aşama göstergesi, F3 belirsiz gezinme, Kontrol sütunu (`gui/kontrol.py`), hata günlüğü (`gui/gunluk.py`). Nervürlü döşeme kirişleri (P001) açık; elle kontrol listesi `dogrulama/manuel_kontrol_20261207/`.
- §37: Sta4CAD kalem katmanlı paftalar (LINE kolon, işaret noktası dairesi, kiriş katmanı etiketlerden, plan bulucu). T01–T03/T16–T18 = P013–P015/P008/P006/P001 (holdout değil); bağımsız TR holdout T04–T15. Terimler resmî metinden: docs/terim_sozlugu.md sonu.

## Kurallar
- Kaynak DWG/DXF'e yazma; çıktılar ayrı dosyaya. Analiz öncesi/sonrası SHA-256 karşılaştır.
- `test_verileri/` ve `dogrulama/` özel müşteri verisidir (git dışı). Public dosyalarda
  gerçek dosya/kişi adı kullanma; `G01…` kodları + `dogrulama/claude_denetim_20261206/dosya_eslemesi.json`.
- Repo dışındaki kişisel klasörlere (holdout adayı H01: `dogrulama/claude_denetim_20261206/holdout_adayi.txt`) onaysız dokunma.
- Gerçek pafta komutu: `dogrulama/claude_denetim_20261206/probe_one.py <dosya> <cikis_dizini> [birim]`
  (repo venv ile, `-I`). DWG için ACadSharp yan süreci derlidir.
- Ground truth olmadan doğruluk yüzdesi yazma. Yeni sezgi eklemeden önce benchmark etkisini ölç.
- Uzun sonuçları `docs/` (anonim) veya `dogrulama/` (özel) altına yaz; konuşmaya yalnız özet.
