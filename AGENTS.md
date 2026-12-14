# AGENTS.md — SCA (Structural CAD Analyzer) için ajan rehberi

> Devir (Codex/yeni Claude): her oturum başında `PROJECT_STATE.md` dosyasını oku; kısa güncel durumun ortak kaynağı odur. Ayrıntı için `CLAUDE.md` ve geliştirme günlüğüne bak. Kullanıcıyla HEP Türkçe konuş, övgüsüz ve dürüst. Öncelik motor doğruluğu, sonra hız.
> Güncel çalışma dalı `PROJECT_STATE.md` “Paketleme ve Git” bölümünde yazar (2026-12-09: `test/v0.2.1-windows-field-test`; önceki iş dalı `gt/devam`; 2026-12-10'dan beri doğrulanmış motor commit'leri ayrı `gt/motor-dogrulama` dalında, çalışma kopyası alan testi dalında kaldı); kendiliğinden dal değiştirme. Commit/push öncesi özet ve gerçek test çıktısı göster, onay olmadan gönderme. Özel veri `dogrulama/`,
> `test_verileri/` git dışı; public dosyaya gerçek ad yazma. Araçlar: `dogrulama/araclar/OKU.md`.
> Vizyon, hedefler, mühendislik sınırları ve öncelik sırasına göre kalan bütün görevler `PROJECT_STATE.md`'dedir (ilk bölüm ve son iki bölüm); her oturumda oku, burada tekrar edilmez.
> Proje sahibi ve geliştiricisi depo sahibidir (GitHub `serhanapak`). Oturumdaki yapay zekâ hesabı başka bir kişiye ait olabilir: hesap sahibini proje sahibiyle karıştırma; hesaba ait başka sohbet, tercih, bağlayıcı ya da proje bağlamını buraya taşıma. Bağlam yalnız depo belgelerinden alınır.

Bu dosya Codex ve diğer kodlama ajanları içindir. `CLAUDE.md` tamamlayıcı kuralları taşır;
güncel proje durumu çelişirse `PROJECT_STATE.md` geçerlidir. Kullanıcıyla Türkçe konuş; övgü yok, açık ve dürüst eleştiri istenir.

## Son durum (2026-12-14)

- **§98 (2026-12-14; KRİTİK MÜHENDİSLİK TURU, yerel, AŞAMA KAPATILDI):** dal `gelistirme/fable-critical-engineering` (taban `10d8bc0`), GÖNDERİLMEDİ; Astra'nın bağımsız denetimi ve sahibin onayı bekleniyor. A01/A02/A04/A05/A07/A08/A12 + şema 1.1 yerel commit'lerde. Tam takım 5188 passed / 1 xfailed. 128 pafta taban ↔ `77db026`: karar farkı 0, yalnız yeni denetim alanları. AÇIK: `-m gercek` K100 ölçek testi kalıyor (tabanda da; kiriş eşleştirme 0,8 sınırı, DOKUNMA, tolerans kararı); `1a0dd47` (başlık kutusu) davranış değişikliği, onay ve 128 pafta ölçümü bekliyor; performans/bellek ölçülmedi; RC + `bd4fdb2` 11/128 paftada bayt eşit, kalanı karşılaştırılmadı. Özet `PROJECT_STATE.md` → “E.”; kalanlar `docs/yol_haritasi.md` → “Beta.4”; rapor masaüstü `SCA-Fable-Critical-Engineering-20261213/`.
- **§97 (2026-12-13; BETA.3 YAYIN ADAYI NİHAİ DOĞRULAMA, rc + gel GÖNDERİLDİ; merge/etiket/yayın YOK):** rc `rc/v0.2.2-beta.3` uç `091024a` (sürüm 0.2.2b3 `f1a0eb7`; meşgul saati düzeltmesi `24063a7`; Windows temiz açılış CI `6cdac67`/`091024a`); testler 49112444655 4/4; paketler 49108364919 (`24063a7`). Windows CrossOver Qt hatası paket kusuru değil: Wine `icuuc.dll` (Windows sistem ICU'su) sağlamıyor; `windows-temiz-acilis` 49112444596 Server 2025'te Python'suz, Unicode yolda, DWG okuyucu + gerçek pencere geçti. gel uç `f8f3793` (X1/X2, Beta.3 dışı; CI 4/4). İptal gecikmesi kök nedeni kanıtlı (kiriş son işlemesi, aks bölge profili), düzeltme ayrı dalda. Gerçek Windows/Linux masaüstü testi YAPILMADI. Ayrıntı `PROJECT_STATE.md` → “B4”; rapor masaüstü `SCA-Beta3-Nihai-Yayin-Dogrulama/`.
- **§96 (2026-12-13; BETA.3 ADAYI + ULUSLARARASI GELİŞTİRME; sonra GÖNDERİLDİ, bkz. §97):** Codex ikinci denetimi CONDITIONAL GO verdi; kod koşulları karşılandı. Beta.3 adayı dal `rc/v0.2.2-beta.3` (taban `1b42137`): N1 manifest genelinde anonim ad kuralı (Unicode/büyük-küçük harf/Windows yolu) `545dae6`; N2 ölçülen bayt = ön kontrol baytı, değişirse `KAYNAK_DEGISTI` `4d795b5`; belge `61c7d64`; X3 uç listesi kapsamı `kontur_temas_kapsami: KOLON_ROLU` + yedi dil + kılavuz/README `e727b14` (liste mantığı aynı). Tam takım 4685 passed / 4 xfailed; Codex kabul 5/5, ek kabul 2/2, mut 5/5 yakalanıyor; v48 (`sonuclar_v48_beta3_rc.jsonl`) = v47 128/128, kaynak SHA aynı; 127 tam rapor: 51 bayt eşit + 76 yalnız iki X3 alanı, beklenmeyen fark 0. Geliştirme dalı `gelistirme/uluslararasi` (rc üstünde, Beta.3'e GİRMEZ): X1/X2 öneri A `bd4fdb2` (25.200 kâhin senaryosunda 1.330 → 0 hata; 127 gerçek rapor rc ile bayt eşit), doğrulama belgeleri `ccd7115`, yönetmelik motoru `ca6a79e` + İsveç profili `b2fbe48` (beş durum, yalnız BIRINCIL kaynak etkin; İsveç'te EN 1998 uygulanmıyor, etkin kontrol yok; analiz/rapor değişmez); tam takım 4744 passed / 2 xfailed. Performans taban = aday (±%1); hedeflerin hiçbiri tutmuyor (ilk analiz 19,6–26,7 s, tekrar 11,8–14,9 s, dil 4,8–5,0 s, tepe 1,0–1,2 GB, iptal medyan 833 ms / en kötü 5,8 s; iptali geciktiren döngü belirlenmedi). Sahip kararları: push + CI + paket + Windows/Linux elle deneme; X1/X2'nin sürüme alınması; X3 seçeneği (öneri b); oran tam 4 sınırı; İsveç paftasında EN 1998 ön taraması (öneri b). Sonraki koşu v49. Rapor masaüstü `SCA-Profesyonel-Uluslararasi-Gelistirme-20261213/` (00–17); özel kayıtlar `dogrulama/beta3_20261213/`.
- Codex bağımsız denetiminin NO-GO bulguları (B1–B7) giderildi (2026-12-13), yerel `performans/bellek-ux` dalında: ürün ucu `bf1e28a` (taban `94dcc9e`, 13 commit, kusur başına ayrı) + test düzeltmesi `0dfface` + belge commit'leri, 2026-12-13 sahip talimatıyla GÖNDERİLDİ; CI 49094980030 4/4 geçti (ilk koşuda Windows'ta test varsayımı kaldı, düzeltildi). Tam takım 4656 passed / 4 xfailed; v47 = v46; tam rapor 127/127 eşit. Özet `PROJECT_STATE.md` → “C.”; rapor masaüstü `SCA-Codex-Bulgulari-Duzeltme-20261213/`. Merge ve Beta.3 YOK; X1/X2/X3 değiştirilmedi; Codex ikinci denetiminin sonucu bekleniyor; sonraki koşu v48.
- Gece optimizasyon turu (2026-12-13/14) aynı dalda: uç `87f3102` + belge + Windows düğme düzeltmesi `32b0398`; sahip talimatıyla GÖNDERİLDİ, CI 49079306455 4/4 geçti (ilk koşu 49078287307'de Windows'ta 3 arayüz testi kalmıştı); merge/release yok; tam takım 4446 passed / 5 xfailed; 128 pafta v46 ↔ v45 yalnız beklenen perde uyarısı farkı (4 pafta). Özet `PROJECT_STATE.md` → “P.”; rapor masaüstü `SCA-Gece-Profesyonel-Optimizasyon-20261213/` (15_CODEX_DEVIR_TESLIM.md).
- Performans/bellek/arayüz turu (2026-12-13) yerel `performans/bellek-ux` dalında (uç `c10ef15`, taban `main` `b959355`, gönderilmedi; 4431 passed / 6 xfailed; 128 pafta v45 = v44). Özet `PROJECT_STATE.md` → “P.”; rapor masaüstü `SCA-Performans-Bellek-Optimizasyonu/`.

## Güncel Claude Code devri (2026-12-09)

- **v0.2.2-beta.1 (2026-12-10):** aday dal `release-candidate/v0.2.2-beta.1` kuruldu ve gerçek paftada ölçüldü (teknik denetim §66). 128 pafta: önceki kayıtla 125/127 aynı, iki fark SCA-003'ün açıklanmış sonucu. Sürüme alınmayanlar: `pafta/etiket_olcek.py` değişiklikleri (SCA-001/002/§58; 11 paftada ölçek önerisini kaldırıyor) ve SCA-004 zincir kuralı (§61). İkisi çalışma ağacında ve deney dalında durur; nedenleri anlaşılmadan sürüme alma. Yayın sonucu `PROJECT_STATE.md` “0. v0.2.2-beta.1” maddesinde.
- Bu bölüm ve `PROJECT_STATE.md`'deki “Açık problemler ve kalan görevler” listesi, aşağıdaki eski tarihli yol haritası sıralamasından önceliklidir; kullanıcı pafta testlerini bu aşamada atladı.
- **Öncelik güncellemesi (2026-12-09 akşam, proje sahibi):** sıra SCA-002 (deney/ürün farkı ve kalan problem) → SCA-004 → perde motoru doğrulaması. 128 paftalık uzun koşu şimdilik başlatılmaz; tamamlanmış deneyler tekrarlanmaz; mevcut kod değişiklikleri korunur. Aşağıdaki küçük pencere arayüz görevi bu üç işten sonradır.
- Önceki ilk iş, `PROJECT_STATE.md` içindeki “Küçük pencere yerleşimi ve tema” maddesidir: 700×500 mantıksal küçük pencere/1.5× ölçek koşulunda dockların CAD görünümünü daraltması ve başlangıç yönergesinin kötü satırlanmasını düzelt; Guide'ı açık/koyu temada, sonra uygulamanın önemli kontrol durumlarını yedi dilde doğrula. İlgili kod `gui/app.py`, `gui/gorunum.py`, `gui/bicim.py`; mevcut arayüz testleri `testler/test_gui_kilavuz.py` ve `testler/test_gui_dil_degisimi.py`.
- Son GUI doğrulama komutu: `QT_QPA_PLATFORM=offscreen SCA_DIL=en SCA_AYAR_DOSYASI=/tmp/sca-gui-test.ini PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q testler/test_gui_kilavuz.py testler/test_gui_dil_degisimi.py` → son değişiklikte 25 passed (0.82 s). En son tam paket 1795 passed/4 deselected idi, ancak sonuç işareti GUI değişikliğinden önce; bu nedenle bu sayı yeni GUI değişikliğinin tam paketle doğrulandığı anlamına gelmez.
- Kullanıcı bu devir öncesinde pafta testlerini atladı. `-m gercek` koşusu 182.55 s sonra kesildi (2 geçti; tamamlanmadı), 128 pafta koşusu yapılmadı. Bu gerçek pafta koşularını yeni açık kullanıcı talimatı olmadan başlatma. Sentetik doğrulamayı gerçek pafta sonucu gibi yazma.
- SCA-001/SCA-003 düzeltmelerini ve SCA-002 ürün yaklaşımını koru. Tam birleşik LINE+kapalı geometri deneyinin bilinen regresyonu vardır ve ürüne alınmamıştır. SCA-002'nin 500 ve 30.000 senaryoluk sayıları deneye aittir; ürünün aynı seed'lerdeki doğrudan ölçümü teknik denetim §57'dedir (30k aynı, ilk 500'de 101 kaçan çelişki). 2026-12-10'da ürüne çapraz temsil çelişkisi eklendi (§58, commit yok): önerilen ölçek dışındaki standart ölçek kapalı + dört-LINE konumları birlikte sayılarak aranır, 5 konumda `CELISKILI`; aynı etiketli büyütülmüş LINE detayı muaftır; değişiklik yalnız `ONERI → CELISKILI` üretir. Sentetikte 500/500 ve 30k aynı, tam pytest 1918 passed/4 deselected; gerçek paftada ölçülmedi, commit öncesi etiket ölçeği kararının eski/yeni karşılaştırması gerekir. `tools/mixed_scale_audit.py` dosyasını değiştirme (kayıtlı kanıt SHA'ları). `PROJECT_STATE.md` ayrıntılı sonuç, sınırlama ve test durumunu içerir.
- **SCA-004 (2026-12-10, teknik denetim §59 kök neden, §61 düzeltme; çalışma ağacında, commit yok):** proje sahibi yön seçimini ajana bıraktı. `pafta/kiris.py::_tekrarlanan_dar_cizgi_alani_kaniti` artık zincir kuralıdır: çizgi konumları, aralarındaki boşluk `kiris_en_max` + uç toleransını (cm çiziminde 81 cm) aşmadığı sürece aynı alana aittir; daha geniş boşluk iki yanı ayırır; sayı eşikleri, etiket muafiyeti ve gerekçe metni aynı. `tools/parallel_beam_audit.py` 10 aile × 1.000: MODE-3 1.000/1.000 güvenilir (önce 658/342), dişli alan hepsi belirsiz, dokuz kural ailesinde beklentiyle 9.000/9.000. `testler/test_kiris_paralel_baglam.py` (225) yeni kuralı sınar. Gerçek paftada ölçülmedi: kiriş sınıflarının eski/yeni karşılaştırması yapılmadan commit etme. Açık bulgu (tolerans kararı, onaysız dokunma): kiriş genişlik sınırları (10/80 cm) pay bırakılmadan karşılaştırılıyor.
- **Perde motoru doğrulaması (2026-12-10, teknik denetim §60, §62, §63; commit + push, dal `gt/motor-dogrulama`):** `61fec7b` üç kusur düzeltmesi (tam 135°/315° açık çizgi çifti, 180,0'a yuvarlanan yön kovası, ortak katman adayında eksik/çift kaynak ilişkisi) ve `add_candidate` ızgarası; `89618cd` katman önerisinde etiket metninin yer ve yönünün WCS'ten okunması (`geometri.metin_wcs_yonu`); `f0e1560` kalan dört karesel aramanın dizine alınması (çıktı aynı; 4.000 duvar 10,28 → 0,21 s); `c112372` teknik denetim. `tools/perde_audit.py` 8 aile × 500: 3.500/3.500. Dalın temiz kopyasında tam pytest 1917 passed/4 deselected, CI dört işte geçti; çalışma ağacında 2393 passed/4 deselected. Gerçek paftada ölçülmedi. Açık: 5,994–5,999 oran bandı (proje sahibi kararsız; programı deneyecek 2–3 mühendisin geri bildirimini bekliyor, dokunma), perde sınıfı için GT yok. Ayrıntı `PROJECT_STATE.md` “Şimdiki iş” 3. maddede.
- Çalışma ağacında çok sayıda yerel değişiklik vardır. Önce durum/diffleri incele, hiçbir kullanıcı değişikliğini geri alma. Gönderilen sekiz perde/etiket dosyası çalışma kopyasında (alan testi dalı) hâlâ değişmiş/izlenmeyen görünür ama `gt/motor-dogrulama` ucuyla bayt bayt aynıdır: alan testi dalına yeniden commit etme. 2026-12-10 commit/push izni o günle sınırlıdır; yeni onay olmadan commit/push/merge/release yapma; özel çizimleri veya türevlerini dışarı taşıma.

## Önce oku (bu sırayla)
1. `PROJECT_STATE.md`: oturumun mevcut teknik durumu, kanıtı ve sıradaki işler. Her anlamlı aşamadan sonra doğrulanmış sonuçlarla güncelle.
2. `CLAUDE.md`: ek kurallar ve geçmiş bağlam; güncel durum çelişirse `PROJECT_STATE.md` geçerlidir.
3. `docs/yol_haritasi.md`: sıradaki işler, öncelik ve kabul ölçütleri. **İşi buradan seç.**
4. `docs/teknik_denetim_20261206.md`: §0, §10, §11 ve son bölümler (§25–§30). Yapılan her şeyin
   gerekçesi ve ölçümü burada.
5. `docs/kullanima_hazirlik_20261207.md`: GT sonuçları ve bilinen eksikler.
6. `docs/terim_sozlugu.md`: çeviri ve katman terimleri (TR/EN/DE ve Avrupa katman adları).

`TASKS.md` tarihsel günlüktür; bütünüyle okuma, `grep` ile ilgili başlığı bul.

## Ne bu program
Kat kalıp planı DWG/DXF paftasında kolon, perde, kiriş ve aksları geometriden bulan, birimi
doğrulayan ve yönetmelik (TBDY 2018 varsayılan, EN 1998-1 deneysel) ön kontrolleri yapan bir motor
(`pafta/`), CLI (`pafta/cli_temizle.py`, `pafta/cli_aks.py`; kökteki `temizle.py`/`aks.py` yalnız depo içinden çalıştırma kısayolu) ve PySide6 masaüstü arayüzü (`gui/`).
**Temel ilke:** emin olmadığında tahmin etme; dur ve nedenini yaz. Doğrulanmamış sayıyı "kesin"
diye sunma.
**Sınır:** SCA bir çizim inceleme ve geometrik ön tarama aracıdır; yapısal analiz yazılımı değildir. Statik hesap,
yönetmelik uygunluğu ya da taşıyıcı sistem güvenliği kararı vermez; her sonuç mühendis denetimi isteyen bir inceleme
adayıdır (`docs/standart_kapsami.md`). Neden geliştirildiği, hedefler ve kanıt düzeyleri: `PROJECT_STATE.md` →
“Proje vizyonu, hedefler ve sınırlar”.

## Komutlar
```sh
# Tam test (yaklaşık 25 s, 1300+ test). Her değişiklikten sonra.
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q
# Gerçek pafta metamorfik regresyonu (yaklaşık 5,5 dk; özel veriler gerekir)
PAFTA_ACADSHARP_READER=$PWD/pafta/dwg_sidecar/bin/Release/net10.0/PaftaDwgReader.dll \
  PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q -m gercek
# Tek pafta (CLI)
.venv/bin/python temizle.py --dwg-okuyucu acadsharp --etiket-olcegi [--birim cm] [--yonetmelik EN1998-1] girdi.dwg cikti.dxf
# Arayüz
.venv/bin/python -c "from gui.app import main; main()"
```
Testler kullanıcının gerçek ayarlarına asla yazmamalı: `SCA_AYAR_DOSYASI` geçici dosyaya. Arayüz testleri
`QT_QPA_PLATFORM=offscreen` ve `SCA_DIL=en`. Motor dili testlerde `SCA_MOTOR_DILI=tr` (conftest).

## Kesin kurallar
- **Kaynak DWG/DXF'e asla yazma.** Çıktı ayrı dosyaya. Analiz öncesi/sonrası SHA-256 karşılaştır.
- **`test_verileri/` ve `dogrulama/` özel müşteri verisidir** (git dışı). İçeriklerini dışarı
  gönderme, internete yükleme, commit etme. Public dosyalarda gerçek dosya/kişi/ofis adı yok; yalnız
  kodlar (G01…, P001…, H01, E01…). Eşleme: `dogrulama/*/dosya_eslemesi.json`, `eslesme.json`.
- **Ground truth (GT) olmadan doğruluk yüzdesi yazma.** Sayıları uydurma; yönetmelik maddesini
  resmî metinden alıntıla, uydurma.
- **Sentetik başarı gerçek doğruluk değildir; deney sonucu ürün sonucu değildir.** Sentetik üretici yalnız kendi
  varsayımını doğrular. Bir deney algoritmasının sayısını, ürün fonksiyonunu aynı girdide doğrudan koşturmadan ürün
  sonucu diye yazma (kanıt düzeyleri `PROJECT_STATE.md` vizyon bölümünde).
- **Holdout'a göre ayar yapma.** H01 ve G09'a göre ayar yok. P047 artık holdout değil. E04–E10
  (İspanya) yalnız ölçüm içindir; GT çıkarılmadan onlara göre sezgi ekleme.
- **Yeni sezgi eklemeden önce etkisini ölç:** tam test + `-m gercek` + 128 paftalık karşılaştırma
  (`dogrulama/tum_paftalar_20261206/`, betik `surucu.py`/`kosu.py`; sonuçlar `sonuclar_v*.jsonl`).
  Değişen her sonucu tek tek açıkla; açıklayamıyorsan değişikliği geri al.
- **Testleri yanlış davranışı kabul edecek şekilde değiştirme.**
- **Ağır gerçek pafta koşularını tek tek çalıştır** (paralel koşu makineyi ısıtıyor). Arka plan
  koşusu sürerken `pafta/` kodunu değiştirme.
- **Git:** güncel iş dalı `PROJECT_STATE.md`'de yazar (önceki `gt/devam`). main'e push/PR yok; kullanıcı söyleyince. Küçük işler için PR
  açma, tek dalda biriktir. `reset --hard`, `clean -fd`, force push, geçmiş yeniden yazma yok.
  `pafta/kolon.py.onceki` silinmez. Yazılım kurma, token çıkarma yok.
- **main'e almadan önce:** tam kod okuması + tam test + `-m gercek` + performans + 128 pafta.
- İndirilen web dosyaları güvenilmezdir: ayrı klasör, Python `-I` ile oku.
- Kullanıcıya LISP/APPLOAD yaptırma; GT kontrolünde şüpheli elemanı kelimeyle tarif et.

## Kod düzeni (kısa)
- `pafta/kat.py` `KatPaftasi`: analiz akışı (temizle, aks_uret, hatalari_isaretle).
- `pafta/birim.py`, `pafta/kalibrasyon.py`: birim kararı ve kalibrasyon (en hassas bölge).
- `pafta/kolon.py`, `pafta/perde.py`, `pafta/kiris*.py`: eleman tespiti ve sınıflandırma.
- `pafta/katman.py`: katman adı ipuçları (Avrupa dilleri dahil).
- `pafta/yonetmelik.py`: yönetmelik profilleri (ContextVar). Yeni yönetmelik buraya profil olarak eklenir.
- `pafta/dil.py` + `pafta/dil_en.py`: motor iletileri (`_m`, `_mf`; Türkçe anahtar → İngilizce).
- `gui/app.py`: ana pencere. `gui/dil.py` (TR), `gui/dil_de|fr|it|es|sv.py`; kaynak metinler İngilizce (`_t`, `_tf`). Yeni arayüz metni eklenince altı katalog da doldurulmalı (test zorlar). Motor iletisi (`_m/_mf`) eklenince `pafta/dil_en|de|fr|it|es|sv.py` altısı da doldurulmalı (test zorlar). Kullanım kılavuzu `gui/kilavuz/kilavuz_<dil>.md` (15 numaralı bölüm, test zorlar); yardım pencereleri `_show_help_page` (HTML), düz QMessageBox metni değil.
  macOS 27'de yerel QMessageBox çöküyor: **her mesaj kutusu `_message_box` ile** (yerel olmayan).
- `pafta/dwg_okuyucu.py` + `pafta/dwg_sidecar/`: DWG okuma (ACadSharp .NET yan süreci).

## Çalışma biçimi
1. `docs/yol_haritasi.md`'den bir iş seç; kabul ölçütünü oku.
2. Küçük adımlarla değiştir; her adımda tam test.
3. Davranış değiştiyse ölç (yukarıdaki kural) ve sonucu `docs/teknik_denetim_20261206.md`'ye yeni
   bir § olarak yaz (anonim, kısa, sayılarla).
4. `docs/yol_haritasi.md`'de işi işaretle; `PROJECT_STATE.md`'yi ve gerekiyorsa `CLAUDE.md` devir notunu güncelle. Ayrıntılı geçmiş `docs/gece_calisma_raporu.md` içinde tutulur.
5. Önce değişiklik özeti ve gerçek test çıktısını kullanıcıya göster. Onay verirse açıklayıcı commit (İngilizce) ve push. Commit sonunda ajanın kendi
   imza satırı.

## Arayüz kontrol araçları (§39)
- `gui/kontrol.py`: kullanıcının doğru/yanlış işaretleri; anahtar çizim SHA-256 + kategori + handle. Dosya adı/yolu yazma.
- `gui/gunluk.py`: hata günlüğü; yeni günlük satırı eklerken `gizle()` kullan, çizim yolu asla düz yazılmaz.
- Motor aşaması: `KatPaftasi(ilerleme=)`; yeni aşama eklersen `ILERLEME_ASAMALARI`, `gui/app.py _analysis_stage_label` ve altı katalog birlikte.
