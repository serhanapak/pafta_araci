# SCA (Structural CAD Analyzer) — oturum rehberi

Yeni oturumda çalışmaya başlamadan önce `PROJECT_STATE.md` dosyasını oku. Güncel teknik durum, test kanıtı ve sıradaki işler için ortak ve öncelikli kaynak odur; bu dosya Codex ve Claude Code için zorunludur. Ardından bu dosyanın ek kurallarını ve `docs/yol_haritasi.md` kabul ölçütlerini oku.
Codex/diğer ajanlar için aynı kurallar `AGENTS.md`'de.
`TASKS.md` (158 KB) tarihsel günlüktür; bütünüyle okuma, yalnız ilgili başlığı `grep` ile bul.

Anlamlı her geliştirme aşamasından sonra `PROJECT_STATE.md`'yi doğrulanmış kısa sonuçlarla güncelle; ayrıntılı geçmişi `docs/gece_calisma_raporu.md` içinde tut. Doğrulanmamış sonuçları başarılı yazma, özel pafta/kişisel veri ekleme. Eski oturum notlarıyla çelişirse `PROJECT_STATE.md` geçerlidir.

## Vizyon ve kimlik (özet)
Tam metin `PROJECT_STATE.md` → “Proje vizyonu, hedefler ve sınırlar” bölümündedir (neden geliştirildiği, kısa/orta/uzun vadeli hedefler, ürün amacı, platform ve dil önceliği, alan hedefleri, kanıt düzeyleri, mühendislik sınırları). Her oturumda oku; burada tekrar edilmez, yalnız unutulmaması gereken üç nokta vardır:
- SCA, gerçek statik paftalarda güvenilir geometrik envanter ve kalite kontrol için geliştirilen açık kaynak bir çizim inceleme aracıdır. Yapısal analiz yazılımı değildir; mühendislik kararı vermez.
- Proje sahibi ve geliştiricisi depo sahibidir (GitHub `serhanapak`). Oturumdaki yapay zekâ hesabı başka bir kişiye ait olabilir: hesap sahibini proje sahibiyle karıştırma; hesaba ait başka sohbet, tercih, bağlayıcı ya da proje bağlamını buraya taşıma. Bağlam yalnız depo belgelerinden alınır.
- Sentetik test ya da deney başarısı, gerçek mühendislik doğruluğu veya ürün sonucu diye yazılmaz.

## KALDIĞIMIZ YER
Güncel durum, test kanıtı ve sıradaki işler için `PROJECT_STATE.md` tek ortak kaynaktır. Ayrıntılı tarihçe
`docs/gece_calisma_raporu.md` ve ilgili denetim belgelerinde tutulur. Tamamlananların dizini ve öncelik sırasına göre
kalan bütün görevler aynı dosyanın son iki bölümündedir.

## GÜNCEL DEVİR — 2026-12-10
- **Çizim bağlamı (2026-12-11, teknik denetim §74):** yerel deney dalı ucu `e7b0871` (tam pytest 2879), ölçüm dalı `aday/olcek-ve-kume` ucu `71d4617`; kayıt tabanı `sonuclar_v31_aday.jsonl`. `pafta/cizim_baglam.py` kesit/cephe kutularını başlıktan ve kot merdiveninden (≥5 farklı kot) bulur; içindeki eşleşmeler ölçek önerisini desteklemez, içindeki etiketsiz kiriş adayı doğrulanmaz (uzunluk sınırı yok). G01/G16/G12 proje sahibinin görsel incelemesidir, bağımsız uzman doğrulaması değil; yerel regresyon `dogrulama/gorsel_dogrulama_20261211/regresyon.py <worktree>`. 128 pafta tam hat: 126/127 aynı, tek fark G01 kiriş 157 → 115. DERS: kural üç kez yalnız TAM HAT koşusuyla yakalanan hatalarla düzeltildi (G07 önerisi, G06 merdiven kotları); hafif kaynak-çizim ölçümüne güvenme. Hiçbiri main'de değil.
- **Bellek ve arayüz yolu (2026-12-11, teknik denetim §71.1, §72):** yerel deney dalı ucu `d53c2d3` (tam pytest 2735), ölçüm dalı `aday/olcek-ve-kume` ucu `7ddf8a4`. Küme listesi ANALİZ EDİLEN çizimden okunur (kaynak çizimden okumak taşıyıcı bloklu paftalarda kümeleri bozdu; 11 gerçek paftada arayüz yolu = beyansız yol). Küme listesi artık arayüzün “tüm çizim tek plan” yolunda da doluyor; bölgeler plan listesinden seçilebiliyor. `kiris._NoktaDizisi`: G02 tepe RSS 2.156 → 2.030 MB, sekiz paftada rapor JSON'u aynı. Çıktı DXF'i koşudan koşuya bayt eşit DEĞİL (zaman damgası/GUID/nesne tablosu sırası): eski/yeni ölçütü rapor JSON'udur. Hiçbiri main'de değil.
- **Küme önerileri bağlandı (2026-12-11, teknik denetim §71):** yerel deney dalı ucu `6aaf42e` (tam pytest 2723); ölçüm dalı yerel `aday/olcek-ve-kume` (SCA-004'süz; worktree `scratchpad/aday`). Durmada küme listesi + CLI/arayüz bilgi satırları + görünüş/kesit başlıklı kümede öneri yok + birim–etiket çelişkisi uyarısı. 128 pafta tam hat: 116 aynı, 11 öneri geri çekildi, 10'unda küme önerisi var. Gerçek pafta kayıt tabanı `sonuclar_v28_aday.jsonl`. Bekleyen karar: ekstrüzyon karşılaştırma payı (`birim.py`). Hiçbiri main'de değil.
- **Bölge kümeleme (2026-12-11, teknik denetim §70):** yerel deney dalı ucu `6872b55` (gönderilmedi; tam pytest 2695). `pafta/cizim_kume.py` + `etiket_olcek.kume_olcek_onerileri` + `tools/region_audit.py`; karar akışına ve arayüze BAĞLI DEĞİL. Proje sahibi: okunabilirlik (40 kat) kısıtı adaya alınmaz; yanlış ölçek riskini artıran hiçbir değişiklik kabul edilmez; onaysız main'e kod ve yeni sürüm yok. Sıradaki: küme önerilerini birim kapısına/arayüze bağlamak, sonra 15 maddelik liste.
- **Ölçek adayı (2026-12-10 gece, teknik denetim §68–§69):** proje sahibinin kararıyla sürüm adayı önceki deney kuralı + kimlik şartıdır (yerel `deney/etiket-olcek-ve-sca004`, uç `35edc2a`, gönderilmedi; tam pytest 2681). §67'nin gevşek kuralı REDDEDİLDİ (30k'da 3.529 yanlış ölçek). Ölçüt: yanlış ölçek önermek öneri vermemekten ciddidir; eşik gevşetilmez; paftaya/katman adına özel kural yazılmaz. Her ölçek değişikliği `tools/scale_risk_audit.py` + 450/500/30k üç motor karşılaştırması + 128 pafta eski/yeni ile ölçülür (araçlar `dogrulama/rc_20261210/etiket_risk/`). Bekleyen proje sahibi kararları: G01/G16 görselleri (`~/Desktop/SCA-Geometri-Dogrulama/`), SCA-004, okunabilirlik sınırı seçeneği. Sıradaki büyük iş: başlıktan bağımsız bölge kümeleme (§69 madde 4). 15 maddelik öncelik listesi `PROJECT_STATE.md`'de.
- **v0.2.2-beta.1 YAYIMLANDI (2026-12-10; teknik denetim §66, §67).** `main` = yayın commit'i `8f09a71` + belge commit'i; ön sürüm sayfası, CI numaraları ve paket SHA-256 değerleri `PROJECT_STATE.md` “0. v0.2.2-beta.1” maddesinde. Sürümde: `gt/motor-dogrulama` + birim ön elemesi/iptal + arayüz + SCA-003 + küçük pencere + 10/80 cm sınır payı. **Sürümde olmayanlar (yerel `deney/etiket-olcek-ve-sca004` dalı, gönderilmedi):** etiket ölçeği kuralları (yeni kural: ikinci ölçek ancak önerinin dörtte biri kadar destekliyse durdurur, yoksa notla bildirilir; 128 paftada 127 aynı, G16 açık, arayüz notu yazılmadı) ve SCA-004 zincir kuralı (G01'de üç kolon detayı parçasını güvenilir bırakıyor; proje sahibinin doğrulaması bekleniyor). Gerçek pafta kayıt tabanı artık `sonuclar_v26_rc.jsonl`; sonraki koşu v27. Yeni commit/push/yayın yine onay ister.
- **Öncelik güncellemesi (2026-12-09 akşam, proje sahibi):** sıra SCA-002 (deney/ürün farkı ve kalan problem) → SCA-004 → perde motoru doğrulaması. 128 paftalık uzun koşu şimdilik başlatılmaz; tamamlanmış deneyler tekrarlanmaz; mevcut kod değişiklikleri korunur; commit/push/release yalnız onayla. Aşağıdaki küçük pencere arayüz görevi artık bu üç işten sonradır.
- Bu devir güncel oturumda okundu. Önceki ilk teknik görev `PROJECT_STATE.md` içindeki “Küçük pencere yerleşimi ve tema” maddesidir (eski adı “Claude Code için doğrudan sıradaki teknik görev”): 700×500 mantıksal küçük pencerede iki dock'un çizim görünümünü daraltması ve boş durum metninin sarmalanması sorununu düzelt; açık/koyu temayı Guide önceliğiyle, sonra ilgili uygulama kontrolleriyle doğrula. `gui/app.py`, `gui/gorunum.py`, `gui/bicim.py`, yedi Guide/katalog ve `testler/test_gui_kilavuz.py`, `testler/test_gui_dil_degisimi.py` kapsamda.
- **SCA-002 çapraz temsil çelişkisi (2026-12-10, teknik denetim §58; çalışma ağacında, commit yok):** `pafta/etiket_olcek.py` önerilen ölçek dışındaki standart ölçeği kapalı şekil + dört-LINE dikdörtgeni konumlarını birlikte sayarak arar; 5 konumda `CELISKILI`. Aynı etiketli (aynı kesit ölçüsü, başka eleman kodu yok) ve daha büyük çizilmiş LINE dikdörtgeni büyütülmüş detaydır, sayılmaz. Değişiklik yalnız `ONERI → CELISKILI` üretir. Sentetik: 500 ailesi 500/500 (101 kaçak → 0), 30k aynı, yeni üretici `tools/cross_representation_audit.py` 10.000/10.000; tam pytest 1918 passed/4 deselected. GERÇEK PAFTADA ÖLÇÜLMEDİ: commit öncesi yalnız etiket ölçeği kararının eski/yeni karşılaştırması gerekir (§37'deki 11 pafta riski). Açık: yalnız-LINE standart dışı ölçek grubu hâlâ görülmüyor. Değişiklik öncesi ürün kopyası `dogrulama/sca002_20261209/etiket_olcek_once_cizgi_kaniti.py`.
- Korunacak motor değişiklikleri: SCA-001 detay ölçeği veto/çelişki koruması; SCA-002 ULP tabanlı 12:1 sınırı, desteklenmeyen kapalı ölçek için güvenli veto, kalibrasyon referansı tekilleştirme ve çapraz temsil çelişkisi (§58); SCA-003 normalize doğrultu için dik uzaklık hesabı; SCA-004 zincir kuralı (§61). Perde düzeltmeleri (§60): açık çizgi çiftinde eşin yüz yönünde okunması, yön kovası `% 360`, ortak katman `link` yardımcısı, `add_candidate` nokta ızgarası; katman önerisinde etiket metninin WCS'ten okunması (§62, `geometri.metin_wcs_yonu`); perde arama dizinleri (§63, güvenli geri dönüşleriyle).
- **SCA-004 (2026-12-10, teknik denetim §59 kök neden, §61 düzeltme; ÇALIŞMA AĞACINDA, commit yok):** bulgu: 300 cm aralıklı dört kirişte 40/50 cm genişlikte içteki ikisi `ANA_PLAN_KIRISI_OLARAK_DOGRULANMADI` oluyordu (ölçekten bağımsız ±16 genişlik penceresi; kirişler arası boşluk sınanmıyordu). Proje sahibi yönü ajana bıraktı. `pafta/kiris.py::_tekrarlanan_dar_cizgi_alani_kaniti` artık zincir kuralıdır: çizgi konumları, aralarındaki boşluk `kiris_en_max` + uç toleransını (cm çiziminde 81 cm) aşmadığı sürece aynı alandır (her yana altı eleman genişliği bakılır); daha geniş boşluk iki yanı ayırır. Eşikler (8 konum, 3 aralık, %8, %85, 0,25°), etiketi eşleşen kirişin muafiyeti ve gerekçe metni aynı; sınır verilmeden çağrılınca eski pencere kuralı çalışır. `tools/parallel_beam_audit.py` 10 aile × 1.000: MODE-3 1.000/1.000 güvenilir (önce 658/342), dişli alan 1.000/1.000 hepsi belirsiz, dokuz kural ailesinde beklentiyle 9.000/9.000. Test `testler/test_kiris_paralel_baglam.py` 225. Yan etki: alan kenarındaki ve seyrek dizilmiş dar çiftler de belirsize iner. GERÇEK PAFTADA ÖLÇÜLMEDİ: kiriş sınıflarının eski/yeni karşılaştırması yapılmadan commit etme. Yeni açık bulgu (tolerans kararı, onaysız dokunma): kiriş genişlik sınırları (10/80 cm) pay bırakılmadan karşılaştırılıyor; tam sınırdaki çift yuvarlamaya göre kurulur ya da kaçar. TS 500'ün 70 cm değeri resmî metinle doğrulanmadı ve kuralda kullanılmadı. Değişiklik öncesi kopya `dogrulama/sca004_20261210/kiris_once.py`.
- **Perde motoru doğrulaması (2026-12-10, teknik denetim §60, §62, §63; COMMIT + PUSH, dal `gt/motor-dogrulama`):** §60 (`61fec7b`): `pafta/perde.py` üç kusur (tam 135°/315° açık çizgi çifti kaçağı, 180,0'a yuvarlanan yön kovası, ortak katman adayında eksik/çift kaynak ilişkisi) ve `add_candidate` ızgarası. §62 (`89618cd`): `perde_etiket`/`kiris_etiket` etiketin yer ve yönünü WCS'ten okur (yön vektörlü MTEXT, aynalı TEXT); olağan çizimde 6.000/6.000 senaryo bit bit aynı. §63 (`f0e1560`): kalan dört karesel arama dizine alındı; 60.000 çizgi kümesi + 15.000 karışık çizimde fark 0; 4.000 duvar 10,28 → 0,21 s, 4.000 kolon + 4.000 tarama 33,50 → 0,39 s. `tools/perde_audit.py` 8 aile × 500: 3.500/3.500. GERÇEK PAFTADA ÖLÇÜLMEDİ. Açık: 5,994–5,999 oran bandı gerekçesiz `BELIRSIZ` (PROJE SAHİBİ KARARSIZ: programı 2–3 mühendis deneyip geri bildirim verecek; o zamana kadar dokunma); “arada çizgi” kuralı çizginin ilk ucuna bakar (testte sabit); perde sınıfı için GT yok. Değişiklik öncesi kopyalar `dogrulama/perde_20261210/`.
- **Commit/push durumu (2026-12-10, teknik denetim §64):** proje sahibi “kesin doğru çalışıyor dediğin yerler varsa push ve commit et” dedi. Yeni dal `gt/motor-dogrulama` = `49fbb2c` + `89618cd`, `61fec7b`, `f0e1560`, `c112372` (belge); GitHub'da; CI dört işte geçti (Ubuntu 3.11/3.14, macOS, Windows); temiz kopyada tam pytest 1917 passed/4 deselected. Alan testi dalı ve main değişmedi (v0.2.1'e yeni motor davranışı girmesin diye ayrı dal). ÇALIŞMA KOPYASI HÂLÂ `test/v0.2.1-windows-field-test` DALINDA: gönderilen sekiz dosya burada değişmiş/izlenmeyen görünür ama dal ucuyla bayt bayt aynıdır; alan testi dalına yeniden commit etme. Yerelde kalan ve gerçek pafta karşılaştırması bekleyen: SCA-004 (§61), SCA-002 çapraz temsil (§58). Bu izin o günle sınırlıdır; sonraki commit/push yine onay ister.
- SCA-002 tam birleştirilmiş LINE+kapalı-geometri deneyi `test_polyline_onerisi_varken_cizgi_dikdortgenleri_karismaz` regresyonunda yanlış `CELISKILI` verdi; deney ürün koduna taşınmadı. Ürün kapalı geometriyi ana kanıt, LINE'ı yalnız kapalı kanıt `YETERSIZ` ise öneri için yedek kullanır; 2026-12-10'dan beri öbür temsil öneriyi yalnız durdurabilir (§58). `tools/mixed_scale_audit.py` dosyasını değiştirme: kayıtlı kanıtların SHA'sı ona bağlı.
- Son kanıt: SCA-002 500 senaryo ve üç yeni 10.000'lik koşu DENEY algoritmasına aittir. Ürün 2026-12-09 akşamı aynı seed'lerde doğrudan koşturuldu (teknik denetim §57): 30k'da 30.000/30.000 (bu aile iki algoritmayı ayırt edemez), ilk 500'de 265 doğru / 101 kaçan çelişki / 73 çelişki / 61 yetersiz. Bu 101 kaçak §58 değişikliğiyle sentetikte kapandı; kalan açıklar `PROJECT_STATE.md`'de. Son tam pytest (2026-12-10, §61–§63 sonrası, çalışma ağacı) 2393 passed/4 deselected. `-m gercek` kullanıcı talimatıyla 182.55 s sonra kesildi: 2 passed, koşu tamamlanmadı; 128 pafta karşılaştırması atlandı. Kullanıcı pafta testlerini atladı; açık bir yeni istek olmadan bu gerçek pafta testlerini yeniden başlatma.
- UI son değişikliği sonuç tablosu ✓/✗ sabit yeşil/kırmızı fırçaları yerine Qt metin paletini kullanır. Guide açık/koyu offscreen paletlerde okunaklıydı. 700×500 @1.5× ana pencere görüntüsü dock kaynaklı sıkışmayı gösterdi; native macOS/Windows tema ve DPI henüz doğrulanmadı. Test komutu ve kalan iş PROJECT_STATE.md'de.
- Çalışma ağacında çok sayıda mevcut yerel değişiklik var; `git status`/ilgili diffleri dikkatle incele ve kullanıcı değişikliklerini koru. 2026-12-10'da yalnız `gt/motor-dogrulama` dalına dört commit gönderildi (yukarıdaki madde); merge, PR, release yok. Özel `dogrulama/` ve `test_verileri/` verilerini dışarı çıkarma veya Git'e ekleme.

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
