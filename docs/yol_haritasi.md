# SCA yol haritası — "vaat ettiği yerde kusursuz" hedefi

Son güncelleme: 2026-12-08 (dal `gt/h01-olcum`, son commit'e bak). Paftalar yalnız kodla anılır.
Her işi bitirince burada `[x]` yap, tarih ve § numarası ekle. Kurallar: `AGENTS.md`.

**Hedef tanımı.** Program iddia ettiği her şeyi ölçülmüş olarak yapar: GT'li paftalarda dikey
eleman ve sınıf hatasız; emin olmadığı yerde durur ve nedenini söyler; kaynak dosyaya dokunmaz;
TR ve AB paftalarında, yedi dilde, kurulumu tek tıkla çalışır. "Yüzde 100" bir sayı değil, bu
listenin P0 ve P1 maddelerinin kabul ölçütleriyle kapanmasıdır.

## Durum özeti (2026-12-07)
| Alan | Durum | Kanıt |
|---|---|---|
| TR kolon/perde | GT'li 2 paftada hatasız (H01 38/38, P047 25/25) | §25, §27–§28 |
| TR kiriş | yardımcı düzey; H01 ham 53 doğru / 24 yanlış / 1 kaçan | §25 (yanlılık notu) |
| 128 pafta | 84 analiz, 44 doğru durma (kat planı değil), 0 kaynak değişimi | §24, §29 |
| AB paftaları | İspanya 4 kat planında betonarme kolon 67/67, yanlış 0 (yazar etiketleriyle; birim kullanıcıdan); artık saf holdout değil | §30–§35 |
| EN 1998-1 profili | maddeler resmî metinden; Avrupa GT'si yok → deneysel | `pafta/yonetmelik.py` |
| Arayüz | TR/EN/DE/FR/IT/ES/SV, dil anında değişir; canlı çökme taraması temiz | §29, commit b051743 |
| Dağıtım | yok (kaynaktan çalışıyor) | — |

## P0: doğruluk ve ölçüm (bunlar olmadan iddia yok)
- [~] (2026-12-10, §60, §62, §63) **Perde motoru doğrulaması:** köşegen/yatay açık çizgi çifti kaçakları ve ortak katman kaynak ilişkisi kaydı düzeltildi; katman önerisinde etiket metninin yer ve yönü WCS'ten okunuyor (yön vektörlü MTEXT, aynalı TEXT); `add_candidate` ve kalan dört karesel arama dizine alındı (çıktı aynı; 4.000 duvar 10,28 → 0,21 s). Sentetik denetim 8 aile × 500 senaryo, yeni motor beklenenle 3.500/3.500. `gt/motor-dogrulama` dalına commit edilip gönderildi (`89618cd`, `61fec7b`, `f0e1560`, `c112372`; CI dört işte geçti). Kabul için eksik: gerçek pafta eski/yeni karşılaştırması, perde sınıfı için insan GT'si; açık: 5,994–5,999 oran bandı (proje sahibi, programı deneyecek 2–3 mühendisin geri bildirimini bekliyor).
- [~] (2026-12-10, §59, §61) **SCA-004 paralel kirişlerin bağlamsal sınıfı:** kök neden bulundu (tekrarlı dar çizgi kuralı ölçekten bağımsız pencereyle özdeş kirişlere konuma göre farklı sınıf veriyordu). Proje sahibi yönü ajana bıraktı; zincir kuralı çalışma ağacında (commit yok): çizgi konumları, aralarındaki boşluk `kiris_en_max` + uç toleransını aşmadığı sürece aynı alandır. Sentetik: MODE-3 1.000/1.000 güvenilir (önce 658/342), dişli alan 1.000/1.000 hepsi belirsiz, dokuz kural ailesinde beklentiyle 9.000/9.000; test 225. Kabul için eksik: gerçek paftada kiriş sınıflarının eski/yeni karşılaştırması (asmolen nervür alanlarının korunduğu orada görülecek); açık: kiriş genişlik sınırlarında (10/80 cm) tolerans payı yok (tolerans kararı).
- [~] (2026-12-09, §55–56) **SCA-002 sayısal sınır ve karma temsil:** koordinat ULP'sine dayalı 12:1 sınırı, kapalı geometri veto kanıtı ve seçili referans tekilleştirmesi üründe. LINE kanıtı kapalı şekiller yetersizken yedek; tam birleşik temsil deneyi bilinen detay-LINE regresyonunda yanlış çelişki verdiği için ürüne alınmadı. Deney üç yeni 10k seed aralığında beklenen sonuçlarla 30.000/30.000 eşleşti; bu, doğrudan ürün 30k koşusu değildir. Tam paket 1795 passed/4 deselected; odak ölçek grubu 65 passed. Kullanıcı gerçek pafta ve 128 pafta testlerini atladı; `-m gercek` koşusu kesildi ve tamamlanmadı. Küçük pencere UI yerleşimi ve native tema/DPI doğrulaması açık; SCA-004'e geçme. **2026-12-09 akşam (§57):** ürün aynı seed'lerde doğrudan koşturuldu: 30k'da 30.000/30.000 (deneyle aynı; bu aile iki algoritmayı ayırt edemez), ilk 500'de 265 doğru/101 kaçan çelişki/73 çelişki/61 yetersiz. Proje sahibi sırayı SCA-002 → SCA-004 → perde motoru doğrulaması yaptı; **2026-12-10 (§58):** çapraz temsil çelişkisi ürüne eklendi (çalışma ağacı): 500 ailesi 500/500, 30k aynı, yeni üretici `tools/cross_representation_audit.py` 10.000/10.000, tam pytest 1918 passed/4 deselected. Kabul için eksik: gerçek paftalarda yalnız etiket ölçeği kararının eski/yeni karşılaştırması (§37'deki 11 pafta), yalnız-LINE standart dışı ölçek grubu için beklenen davranışın tanımı. Güncel durum `PROJECT_STATE.md`'de.
- [~] (2026-12-09, §52) **SCA-003 parçalı kiriş sınırı:** normalize doğrultu vektörlü dik uzaklık hesabında fazladan uzunluğa bölme kaldırıldı. Seed 86/116 ekseni ve 4 handle eşleşmesi düzeldi; 5,000 deterministik MODE-1 sentetik PASS. Kiriş regresyonları 138, tam paket 1785 geçti. Gerçek pafta etkisi açık.
- [~] (2026-12-09, §51) **SCA-001 ölçek çatışması:** ikinci bağımsız ölçek kümesi 5
  eşleşmede `CELISKILI`; çoğunlukla detay ölçeğini önleme. Sentetik 450/450 beklenen,
  odak testleri geçti. Gerçek pafta etkisi ölçülmedi; analiz bölgesiyle öneri hâlâ açık.
- [~] (2026-12-09, §50) **Birim/etiket ölçeği yön bağımlılığı:** kutu boyu yerine doğrulanmış kesit kenarı ve dönen kalibrasyon aralığı. P047 özgün/30°/90° aynı 1/50 ölçek; P001 sabit, P054 beş eğik kesit kanıtı geri geldi. 142 hedefli test geçti. Kullanıcı bu aşamayı burada durdurdu; geniş 128 pafta etkisi henüz ölçülmedi. Motor doğruluğu birinci öncelik, UI/paketleme/hız ikinci planda.
- [~] (2026-12-07, §35: kolonlar yazar etiketleriyle ölçüldü; kiriş ve yeni AB holdout kaldı) **E04–E10 GT'si.** Her pafta için kat planındaki kolon sayısı ve ölçüleri. Bağımsız kaynaklar:
  plandaki `PILAR_REF` etiketleri (P1…Pn), aynı projenin kolon tablosu (E08/E10, "CUADRO DE
  PILARES"). Kullanıcıya şüpheli yeri kelimeyle tarif et (LISP yok). Kabul: GT dosyası
  `dogrulama/eurocode_aday_20261207/gt_*.json`, sonuç tablosu §'de.
- [x] (2026-12-07, §31) **E04: etiket ölçeği kesit detayı katmanını seçiyor** (`SEC_CONTORNOS`, kesit konturları).
  Kolon katmanı `PILAR_RECT` varken plan katmanı tercih edilmeli ya da öneri reddedilmeli.
  `SEC` kısaltması görünüş eki değil; eklemek 128 paftada ölçülmeli. Kabul: E04 plan kolonlarını
  `PILAR_RECT`'ten okur; 128 pafta etkisi açıklanmış.
- [x] (2026-12-07, §34: açıklar, birim seçmez) **Birim kapısı LINE döngüsü kolonları saymıyor (§33).** CYPECAD (İspanya) paftalarında bütün kolonlar
  dört LINE; kanıt 0 → hep durur. Yapılacak: `_birim_kanitlari`'na `_dikdortgen_line_donguleri`
  dikdörtgenlerini kaynak türü ayrı ("line_loop") olarak ekle; aynı geometrinin polyline'ı varsa çift
  sayma (`_ayni_fiziksel_geometri`). Önce eski/yeni `birim_tahmin` sonucunu 128 + E04–E10'da
  karşılaştır (bkz. `$CLAUDE_JOB_DIR` betik kalıbı: her pafta bir kez okunur, iki modül çağrılır).
  Kabul: TR paftalarında birim kararı değişmez ya da her değişiklik açıklanır; E07/E09 (100 mm sembol
  kare) hâlâ durur ya da "kolonlar sembol gibi" der, 10 cm kolon RAPORLAMAZ; E04/E06 birimi doğru.
  Aynı işte: `SEC_DIM_PILAR` gibi kesit ölçü katmanları otomatik KOLON seçilmesin (SEC'i
  `_katman_baglam`'a eklemenin 128 pafta etkisini ölç).
- [x] (2026-12-07, §34: ileti ölçüyü üç birimle söyler) **Sembol kolonlar (E07/E09):** kolonlar 100×100 mm kare, gerçek ölçüler kolon tablosunda.
  Motor doğru duruyor ama nedeni kullanıcıya açık söylenmeli ("kolonlar sembolik çizilmiş, ölçü
  tablosu …"). Kabul: durma iletisinde bu neden; test.
- [x] (2026-12-07, §32) **Pafta türü ipucu İspanyolca başlıklarla:** "CUADRO DE PILARES", "DESPIECE", "ARMADO" gibi
  başlıklar kat planı olmadığını göstermeli (E08/E10 şu an tablo kesitlerini kolon sayıyor). §21'deki
  mekanizmayı genişlet; it/de/fr karşılıkları ("Stützentabelle", "tableau des poteaux"…) da.
  Kabul: E08/E10 "kat planı değil" uyarısı; 128 pafta etkisi 0 ya da açıklanmış.
- [~] (2026-12-07, §36) **Yeni bağımsız TR holdout** T01–T18 ölçüldü (ayarsız). GT henüz yok: yazarın
  S/K etiketleriyle karşılaştırılacak; kullanıcıdan şüpheli yerler kelimeyle.
- [~] (2026-12-07, §37: kolon 62/62, kiriş etiket eşleşmesi 44/60; açıklar §37 sonunda) **Kalem katmanlı TR paftaları (§36).** Katmanlar PENC2/PENC3/OLCU; KOLON/KIRIS
  katmanı bulunamıyor → plan yok, kiriş 0. Yapılacak: yazarın etiketleri (S12 (35/70), K301 (25/50))
  ve geometriden katman ÖNERİSİ (kullanıcı onaylar). Kabul: 128 pafta etkisi açıklanmış; T holdout'ta
  önce ölçüm, sonra yazar etiketleriyle kolon ve kiriş sayımı.
- [ ] **inch başlıklı kağıt ölçeği, kolon etiketi yok** (T07/T16/T17/T18): kiriş etiketleri
  (K301 (25/50)) ölçek kanıtı olarak kullanılabilir mi, ölç.
- [ ] **Kiriş doğruluğu:** H01'deki ilk 24 yanlış alarmın ortak özelliği ölçülsün (GT'den,
  H01'e göre ayar YAPMADAN yeni holdout'ta doğrula).

- [ ] **Çok profilli çelik kolon** (E04 P14/P25: iki UPN 80) tek BELIRSIZ eleman olarak raporlansın.
- [ ] **Kolon detay paftası** (E05: "Pilares que terminan en", plan etiketi yok) kat planı sanılmasın.

- [~] **Perde: PANEL_DET katmanı, açık çizgi çifti perdeler** (§37 d, §39). YAPILDI: perde katmanında eş boylu,
  tekil, arası boş açık LINE çifti + iki ölçüsü (kalınlık = aralık, boy = çizgi boyu) eşleşen eleman etiketi →
  `LINE_PAIR` perde adayı. P054 (PANEL_DET3): 0 → 17 perde adayı, 18/21 PB. Açık: L köşede yüz boyları farklı
  3 perde (PB39, PB46, PB49); perde katmanını PB etiketlerinden otomatik önerme. Önceki not: Anlaşıldı (2026-12-07): P054'te 21/21 PB
  etiketinde PANEL_DET3'te tam 30,0 cm çift var (perde yüzleri); PANEL_DET2 = 3,2 cm paspaylı donatı çizgileri
  (23,6 = 30 − 2·3,2). PERDE=PANEL_DET3 seçilince 42 tek çizgi BELIRSIZ çıkıyor: `perde.py` açık LINE çiftini
  perdeye eşleştirmiyor. Yapılacak: aynı katmanda eş boylu, tekil, kalınlığı perde aralığında LINE çiftini dikdörtgen
  perde adayı yap; perde katmanını PB etiketlerinden öner (kiris_etiket.py gibi). 128 pafta etkisi ölçülmeli.
- [ ] **Kiriş gürültüsü** (P001: 236 belirsiz aday) ve eşleşmeyen kiriş etiketleri (§37 a).
- [ ] **Aplikasyon paftası: 1/50 plan + 1/25 detay aynı katmanda** (§37 c), bölgesiz analizde çift sayım.
- [x] (2026-12-07) **Arayüz dilleri: Fransızca, İtalyanca, İspanyolca, İsveççe.** `gui/dil_fr|it|es|sv.py`, 549/549 metin,
  yer tutucu ve sabit terim testleri, menüden geçiş testi. Açık: ana dili konuşan mühendis incelemesi.
- [x] (2026-12-07) **Motor iletileri yedi dilde** (`pafta/dil_de|fr|it|es|sv.py`, 425/425; GUI dili motoru da
  çevirir). Terim kaynakları `docs/terim_sozlugu.md` (İsveççe pelare/vägg/balk Chalmers tezinden doğrulandı).
  Qt'nin kendi düğmeleri (Tamam/İptal/Evet/Kapat, dosya penceresi) `qtbase_<dil>.qm` ile çevriliyor.
- [x] (2026-12-07) **Kullanım kılavuzu** 7 dilde (`gui/kilavuz/kilavuz_<dil>.md`, Yardım → Kullanım kılavuzu, F1).
  Kısayollar tablo, hızlı başlangıç numaralı adım + not kutusu (kullanıcı: "resmi dursun").
- [x] (2026-12-08, §43) **İsveççe katman adları:** PELARE, BALK/BALKAR, AXEL/AXLAR; BETONGVAGG yalnız EN profilinde;
  VÄGG eklenmedi (her duvar). 7205 katman adında etki 0. Gerçek İsveç paftasında doğrulanmadı.

- [~] **Hız (kullanıcı: en önemli yanlardan).** 1. adım yapıldı (§38): şekil önbelleği + kutu ön elemesi (`kat.py`,
  `profil.py`). 128 pafta 1950 s → 1299 s, G02 697 s → 376 s, sonuçlar v8 ile aynı (0 fark).
  2. adım (§39, `kiris.py`): HATIL erken çıkışı, merdiven uç noktası dizini, parça tanığı ızgarası.
  128 pafta 1299 s → 1110 s, G02 376 s → 238 s, v9 = v10 (0 fark). Sıradaki:
  `link_hatch_and_carrier_evidence`, `_tekrarlanan_dar_cizgi_alani_kaniti`, `t_birlesim_kapagi_destekli`,
  bölge belgesi kurulumu, ezdxf okuma/kayıt. Kabul: çıktılar eski/yeni aynı, süre raporlanmış.

## P1: ürün (CV'de "çalışan program" göstermek için)
- [x] (§39) **Analiz ilerleme göstergesi:** aşama adı (yüzde yok).
- [x] **Belirsizler arasında gezinme:** F3 / Shift+F3 ve sonuç panelindeki düğmeler (§39).
- [ ] **Katman önerisi perde için:** PB/P etiketlerinden perde katmanı (PANEL_DET3 gibi) öner.
- [ ] **Dağıtım:** macOS `.app` ve Windows `.exe` (PyInstaller ya da benzeri; yazılım kurmak
  kullanıcı onayı ister). ACadSharp yan sürecini pakete dahil et. Kabul: temiz makinede çift tıkla açılır.
- [x] (2026-12-08) **Anonim demo paftası:** `ornek_pafta/demo/` dört dil (TR/IT/ES/SV), bilinen cevap; metamorfik
  testler; README'de ekran görüntüsü (`docs/gorseller/`). Video yok.
- [x] **Çökme günlüğü:** `gui/gunluk.py`: `sys.excepthook`, `threading.excepthook`, `faulthandler`
  (`cokme.log`); Yardım → Hata günlüğü klasörünü aç. Çizim yolu/adı `<drawing>`, ev klasörü `~` (§39).
- [x] **Kullanıcı düzeltmelerini kaydetme:** "Kontrol" sütunu, doğru/yanlış (Ctrl+1/2/0, sağ tık);
  `gui/kontrol.py`, çizimin SHA-256'sı + kategori + handle; dosya adı yazılmaz (§39). Sıradaki: bu
  işaretlerden GT dışa aktarımı (anonim JSON).

- [x] **Analiz ilerleme göstergesi:** motor `ilerleme=` geri çağrısı (ILERLEME_ASAMALARI), durum
  çubuğunda aşama adı ve dk/sn (§39).
- [ ] **Nervürlü (dişli) döşeme kirişleri:** P001 bodrumda KB04, KB10–KB15 gibi 50/32 kirişlerin bir
  kenarı dişli döşeme cep uçlarından (40 cm parça + 10 cm nervür boşluğu) oluşuyor; karşı kenar
  birden çok kirişi geçen uzun çizgi. Parça birleştirme kısmen çalışıyor (§39) ama eşleme aşaması
  ratio < 0,8 kısmi örtüşmeyi kabul etmiyor. Denenen "bir kiriş genişliği taşma payı" kazanç vermedi,
  geometrik aday 26→24 düştü, geri alındı. Gereken: uzun rayı etiket/kolon sınırlarında bölmek.

## P2: kapsam genişletme
- [ ] EN 1998-1 profili için Avrupa GT'si (E04–E10 EHE; saf Eurocode paftası hâlâ aranıyor:
  "Schalplan dwg", "plan de coffrage dwg", "pianta carpenteria dwg").
- [ ] EN 1992-1-1 maddeleri (metne erişilemedi; resmî metinden doğrulanmadan ekleme).
- [ ] Öğrenen öneri modeli: ancak 5+ ofisten binlerce onaylı örnek birikince; kural motorunu ezmez,
  holdout'ta kazanırsa "öneri" olarak açılır.

- [ ] **Open//Structures (OpenCivil-Project/Open-Structures) ile bağlantı.** 3B FEM çözücü (Python,
  PyQt, TBDY 2018 spektrumu), model dosyası `.mf` = JSON (birimler kN, m). Fikir: SCA'nın bulduğu aks,
  kolon, kiriş ve perde → onun modeline aktarım. **Lisans engeli:** depodaki LICENSE "All Rights
  Reserved"; değişiklik, türev çalışma ve ticari kullanım yasak (README'deki MIT rozeti LICENSE ile
  çelişiyor). Kodundan hiçbir şey kopyalanmaz. Yazar yazışmada entegrasyon fikrine olumlu baktı
  (kullanıcı aktardı); SCA tarafı (tarafsız JSON dışa aktarımı) izinsiz yapılabilir, onun API'sini
  çağıran çevirici repoya girmeden önce yazılı izin/LICENSE güncellemesi alınmalı. Kod gerektirmeyen dersler: README'de ölçülmüş doğrulama tablosu, PyInstaller +
  Inno Setup ile Windows kurulumu, kullanım/teori/CLI kılavuzları.

## Kullanıcı kararı bekleyenler
- `temizle` uç yakalama/silme varsayılan mı, opt-in mi?
- Ölü `isleyici.py` silinsin mi?

## Gece turu 2026-12-08 (§43) — yapılan / açık
- [x] AB kiriş etiket aileleri T/V/B ve mm kesit notu (EN profiline bağlı); AB perde katmanları (EN'e bağlı).
- [x] Hız: G02 93,8 → 76,9 s (tam rapor eşit); `esdeger.sh` tam rapor JSON'u karşılaştırır.
- [x] Fuzz: takılma ve `int(inf)` çökmeleri düzeltildi; 600 koşu temiz. `gui/app.py` bölündü. Paket düzeni.
- [x] (§44) Aynalı plan birim kapısı; T05 "kat kalıp planı değil mi?" satırı.
- [ ] (§44, gerekçeyle yapılmadı) KB23, G02 bellek seçenek 1 (önce profil), MTEXT kesit notu, L-terfi,
  tolerans merkezileştirme, LICENSE (kullanıcı seçecek; öneri MIT/Apache-2.0).
- [ ] `MainWindow` (~2800 satır) bölünmedi; demo kolon etiketi "S1 40/40" dikey semantik etikete bağlanmıyor (tam eşleşme ister).

## İleride yapılacaklar (2026-12-08 öğlen, öncelik sırasıyla; her adımda 128 pafta + tam rapor eşitliği)
1. **P001 nervürlü / eğik kirişler (KB04, KB10–KB15, KB13–15, KB34).** Uzun rayı etiket ve kolon sınırlarında böl.
   Kabul: P001 kontrol dosyasındaki cevaplarla birebir; başka paftada açıklanamayan fark 0. Geometri → onay alındı (§44 kapsamı dışında, yeniden sor).
2. **P008: etiketsiz PERDE_ADAYI ve aplikasyon paftasında 1/50 plan + 1/25 detay çift sayımı.** Detay ölçeğindeki
   kopyayı plan bölgesinden ayır. Kabul: P008'de plan sayıları elle sayımla aynı.
3. **G02 tepe bellek.** Önce `tracemalloc` ile hangi nesnenin tuttuğunu ölç (yalnız ölçüm). Sonra en küçük değişikliği
   seç (ör. bölge kopyasında gereksiz HATCH desen çizgileri). Kabul: tepe bellek düşer, tam rapor eşit.
4. **Gerçek Avrupa paftası.** Kullanıcıdan 2–3 gerçek IT/ES/SE kalıp planı; EN profili ilk kez gerçek veride ölçülür.
   Sözlüğe yalnız gerçek paftada görülen ad eklenir.
5. **Bağımsız TR holdout.** T04–T15'ten T05 düştü (§44). Başka ofisten yeni 5+ pafta, elle GT; ayar yapılmadan ölç.
6. **Lisans + paket.** Kullanıcı lisansı seçince LICENSE ekle; LGPL/GPL metinleri ve Qt bildirimlerini pakete koy;
   `paket.yml`'i token `workflow` izni açılınca `.github/workflows/`'a taşı.
7. **Kalan karesel yerler (hız):** `_kaynak_etiket_eslesmeleri`, `_ayrik_kesit_notu_adaylarini_bagla`,
   `section_labels_for_support`. Her biri bayt eşitliğiyle.
8. **GT ile ölçülebilir hâle gelince:** MTEXT kesit notları, L-terfi kuralı, KB23 (etiket ayrı satırda).
9. **Kod sağlığı (düşük öncelik):** `MainWindow` (~2800 satır) bölünmesi; tolerans sabitlerini tek yerde belgelemek (değiştirmeden).

- (2026-12-08) G02 tracemalloc ölçümü başlatıldı (betik `$CLAUDE_JOB_DIR/tmp/bellek.py`, G02, birim cm, acadsharp); 20+ dk sürdü, RSS 3,1 GB. Sonuç gelmezse yeniden koş; tracemalloc analizi ~10 kat yavaşlatır, `tracemalloc.start(1)` ve dosya bazlı istatistik yeterli.
- (2026-12-08) Sonuç: tracemalloc ile G02 tam analizi 57 dk sonunda bitmedi (normal 75 s), durduruldu. Yeni yöntem: tracemalloc YOK; her aşamadan sonra `resource.getrusage(RUSAGE_SELF).ru_maxrss` + `psutil`siz RSS örneği (ör. ayrı iş parçacığında 0,5 s aralıkla `ps -o rss`). Aşamalar: DWG okuma, bölge kopyası (`bolge_belgesi_olustur`), kolon, kiriş, kayıt. Hangi aşamada RSS sıçrıyorsa yalnız onu tracemalloc ile, küçük bir paftada (P001) incele.
- (2026-12-08) **G02 RSS aşama ölçümü** (bölgesiz tam pafta, birim cm, 249 s; toplu koşu bölgeli ~75 s):
  | aşama sonu | süre | RSS | tepe |
  |---|---|---|---|
  | DWG okuma (açılış) | 31 s | 1,22 GB | 1,25 GB |
  | açılış → kolon (bölge/hazırlık + kolon) | +145 s | 1,64 GB | 1,71 GB |
  | kiriş | +43 s | 1,98 GB | **2,34 GB** |
  | perde/dikey/kayıt | +28 s | 2,15 GB | 2,34 GB |
  Sonuç: ham belge ~1,2 GB (yarısı). Tepenin oluştuğu yer KİRİŞ aşaması (+0,63 GB geçici). Ham belgeyi bırakmak (seçenek 1)
  en çok ~1 GB kazandırır ama 14 okuyucuyu değiştirir. Daha ucuz ilk adım: kiriş aşamasındaki geçici yapıları ölçmek
  (P001 gibi küçük paftada tracemalloc ile yalnız `kiris` modülü). Kolon öncesi 145 s bölgesiz koşuya özgü (bölge seçilince yok).

## Kullanıcı kararları (2026-12-08 akşam)
- P001 nervürlü kiriş rayını etiket/kolon yüzü hizasında bölme: **ONAYLI** (geometri). Hata/açıklanamayan fark → geri al.
- Lisans: **MIT** (kullanıcı önerilen seçeneği onayladı). LICENSE + pakete LGPL/GPL ve Qt bildirimleri eklenecek.
- GT: P074–P089 serisinden ka1/ka5/ka9; kullanıcı AutoCAD'de elle sayacak; soru listesi
  `dogrulama/gt_p074/sorular.md` (özel). Bu paftalara göre AYAR YAPILMAZ, yalnız ölçülür.
- KB23: kullanıcı AutoCAD'de bakacak (sonra).
- Gerçek Avrupa / yeni ofis paftası: kullanıcı bulamadı; mevcut 128 paftadan GT çıkarılacak.
- [x] (2026-12-08) LICENSE (MIT) + `lisanslar/` (LGPL/GPL, MIT bildirimleri, THIRD_PARTY_NOTICES) wheel ve pakete giriyor.
- (2026-12-08) GT soru dosyası hazır: `dogrulama/gt_p074/sorular.md` (özel; P074 bodrum + 1. normal, P089 2. normal). Kullanıcı cevap yazınca motor plan bölgesinde koşulur, ayar YAPILMAZ.
- (2026-12-08) **P001 bölme işi — plan (onaylı, başlandı).** Hedef etiketler: KB04, KB10–KB11, KB13–15 (eğik ~21°), KB34 (~45°).
  Adımlar: (1) nervür zinciri kodunu bul (`kiris.py`, v16 "nervür zinciri"), (2) etiketin kesit genişliği (50) kadar
  uzakta, bir yanda sürekli uzun ray, öbür yanda cep uçları zinciri varsa: uzun rayın, etiketin izdüşümünü içeren ve
  kolon yüzleri / dik kirişlerle sınırlanan parçasını yeni ray say, (3) yalnız KAYNAK ETİKETİ OLAN durumda (etiketsiz
  terfi yok), (4) testler + P001 etiketli sayısı (şu an 23) + 128 pafta v23; açıklanamayan fark → geri al.
  Kod konumu: `pafta/kiris.py` `_parcalari_ve_ciftleri_bul` sonu → `_shared_rail_pairs` (§40; koşullar: aynı katman,
  yasal kiriş genişliği, grup rayın üstünde ≥%80, rayın mevcut eşleri o aralığı örtmüyor, şeritte TEK uygun etiket,
  TEK ray). Nervür zinciri: aynı dosya ~730 ve ~803 satırları (T-birleşim cep uçları).
  **Sıradaki somut adım (ölçüm, kod değişmez):** P001 bodrum plan bölgesinde KB04/KB10/KB11/KB13–15/KB34 için
  `_shared_rail_pairs` içinde her koşulun sonucunu yazdıran geçici bir tanı betiği (`$CLAUDE_JOB_DIR/tmp/`), hangi
  koşulda düştüğünü tabloya yaz. Ancak ondan sonra kuralı genişlet (eğik için açı payı, %80 sınırı, çoklu ray).

## GitHub gizlilik denetimi ve main'e gönderim (2026-12-08 akşam)
Kullanıcı kuralı (kesin): **GitHub'da hiçbir dalda, hiçbir commit'te gerçek pafta ya da ondan türeyen bilgi olmaz.**
Denetim (bütün uzak dallar, bütün geçmiş):
- DWG: geçmişte hiç yok (0).
- DXF: yalnız sentetik (`aks_kat`, `gercekci_*`, `ornek_kat`, `temiz_kat`, `bozuk_kat`: yazılar yalnız 1–6/A–D) ve
  internetten herkese açık örnekler (`ornek_pafta/ek_testler`, `two-bay-slab...`, eski dallarda `web_kaynakli/`:
  ezdxf/jscad örnekleri). Müşteri paftası yok. `web_kaynakli` şu an ve main'de izlenmiyor.
- Resim: yalnız `docs/gorseller/arayuz_demo_*.png` (sentetik demo paftanın ekranı).
- Ad/parsel/e-posta/kişisel yol taraması: main ve eski dallar temiz. **Bulgu:** bugün 2 commit'te bir parsel numarası
  yazılmıştı (`gt/h01-olcum` dalı); dosyadan çıkarıldı, GT klasörü `dogrulama/gt_p074/` oldu.
- Açık küçük nokta: `testler/test_eksen_uzat_tasima.py` ve `testler/test_kiris_guven.py` içinde gerçek paftadan
  alınmış birkaç koordinat sayısı var (bina tanınmaz, pafta değil). Kullanıcı isterse kaydırılmış sentetik değerlerle
  değiştirilecek (test geometrisi aynı kalacak şekilde sabit öteleme).
Gönderim: `gt/h01-olcum` → `main` **squash** (tek commit; ağaç dalla birebir aynı, 1534 test geçti); parsel numaralı
commit'ler main geçmişine girmez. Uzak `gt/h01-olcum` dalı silinir (yerel kopya kalır). Sonraki işler main'den açılan
yeni dalda (`gt/devam`). Not: GitHub silinen dalın commit'lerini SHA ile bir süre önbellekte tutabilir; tam silme yalnız
GitHub destek talebiyle olur.

## Codex devamı — Windows ikinci saha raporu (2026-12-09)

- [x] H02: bölge/INSERT kopyalama ve uzun tarama döngülerine periyodik iptal kontrolü; worker son iptal sınırı ve kısmi sonuç atma. Geometri/tolerans değişikliği yok.
- [x] H05: hata günlüğü klasörü açılamazsa kullanıcıya yol ve kopyalama seçeneği.
- [x] H07/H08: synthetic DWG smoke kapsamı açıklandı; donanım alt süreci UTF-8 replacement decoding kullanıyor. Cp1254 rapor kaynağı kesinleşmedi.
- [x] H03/H04 kısmi: layer/toolbar kontrastı, pencereyi görünür alana sığdırma, sonuç paneli açılırken kamera kadrajını koruma.
- [x] Tam regresyon: 1681 passed, 4 deselected (43.97 s); rapor `docs/gece_calisma_raporu.md`.
- [ ] Native Windows R05 önce/sonra iptal süresi, RAM, rapor ve kaynak SHA; uzun analiz profilerı ve GUI kapatma.
- [ ] H01 rol önerisi: R04’te 26 adayda GT/etiket kanıtı yok; “Panel” otomatik perde yapılmayacak. Kullanıcı onaylı, kanıt bileşenli rol akışı ve ülke regresyonları gerekli.
- [ ] H03: soluk toolbar ikonları, uzun Türkçe durum metinleri, DPI/küçük ekran/native tema doğrulaması.
- [ ] H06 COM yeniden üretimi; H08 hata kaynağı; ATTDEF ile SB/PB/KZ bağımsız örnekleri Windows'ta doğrulanacak.
- [ ] macOS/Windows gerçek paket smoke testleri, tam 128 pafta tekrarından ayrı platform engelleridir. R05 yerel ortamda yok; gerçek R05 kıyaslaması yapılmadı.

## Codex devamı — 2026-12-08 (henüz commit edilmedi)

- [x] İlk Windows x64 test release'i yayımlandı (`f4ba46a`, EXE+DWG okuyuculu ZIP).
- [x] Dört demoyu yeniden çalıştır: her biri 18 kolon, 2 perde adayı, 31 kiriş; kaynak SHA aynı.
- [x] README EN/TR ve demo belgesi: yedi dil, MIT, H01/P047, tarihsel ölçüm ve yanlılık notları.
- [x] Kaynakla aynı fiziksel dosyaya yazmayı reddet: üç API, bölge/blok, bağ ve harf farkları.
  Bu güvenlik değişikliği eski aynı-yol CLI/API davranışını kaldırır; ilk Windows ZIP'inde yoktur.
- [x] Windows/macOS/Linux kurulum rehberi ve DWG okuyucusu: `docs/kurulum.md`.
- [x] Paketleme iş akışı `.github/workflows/paket.yml` konumuna taşındı, YAML doğrulandı.
- [x] Hedef platformun Python paket lisans metaverisi tarife eklendi; yerel DXF paketi ve duman testi geçti.
- [x] Python ortamındaki 18 sürüm için OSV sorgusu: 0 eşleşen bilinen açık (güvenlik garantisi değil).
- [~] Tam normal test: 1570 geçti, 1 sandbox donanım sorgusu hatası; gerçek pafta metamorfik 4/4 geçti.
- [ ] Ağ erişimiyle pip-audit; Windows ZIP bağımlılık sürümleri ve çalışma zamanlarını ayrı tarama.
- [ ] Eski sızıntılı dal/geçmiş temizliği hâlâ açık; yerel ref taraması uzak güncellik garantisi vermez.
- [ ] Windows gerçek statik dosyanın ilk açılış sorunu: arkadaşın Codex raporu bekleniyor;
  demolar/katman görünürlüğü denendi, analiz henüz denenmedi. `docs/windows_saha_testi_20261208.md`.
- [ ] Bu turun özeti/testleri kullanıcıya gösterildikten sonra commit/push kararı; main'e kendiliğinden gönderme.

## Windows ikinci saha raporu — devam durumu (2026-12-09)

- [x] Rapor arşivi ve H02 kanıtı incelendi; tam analizdeki son görünen aşamanın “okuma” olması kaydedildi.
- [x] Bölge/INSERT kopyalama döngülerinde güvenli iptal kontrolü; ilgili regresyonlar 15/15, tam test 1673/1673 geçti.
- [ ] Windows R05 gerçek kopyasında aynı kapsam/ayarlarla CPU ve aşama profili, iptal gecikmesi, kapanış ve geçici dosya temizliği tekrar ölçülmeli. R05 paftası Mac'te mevcut değil.
- [ ] H01 Panel rolü için düşük kesinlikte katman+geometri+etiket+ölçü sinyali ve onay UI’si tasarla; otomatik seçim yapma. R04 raporundaki 26 adayın etiketi 0, ölçü kaynağı varsayılan cm; adayların gerçek perde GT'si yok.
- [~] H03/H04: kontrast/ekran sınırı/kamera düzeltmeleri mevcut; uzun metin, küçük ekran/DPI ve native Windows doğrulaması açık.
- [x] H05 günlük klasörü geri bildirimi ve kopyalanabilir yol; H07 sentetik smoke beklentisinin genel dönüşümden ayrılması; DXF kaynak alias engeli yerel testleri. Bunlar native Windows tekrarlarını kapatmaz.
- [ ] H06 COM yeniden üretimi; H08 cp1254 kök kaynağı; gerçek Windows DWG smoke ve INSERT/ATTRIB/ATTDEF/SB/PB/KZ fixture doğrulaması.
- [ ] H02/R05 için tam Windows doğrulama yapılmadan iptal gecikmesi çözüldü kabul edilmesin. Commit/push/release ayrıca kullanıcı onayı gerektirir.

Motorun geometri, birim ve tolerans algoritmaları bu turda değiştirilmedi. P001/P008 doğruluk işleri açık kalır.

## Yaşam döngüsü ve stres ölçümü devamı (2026-12-09)

- [x] DXF ön filtre alt sürecine iptal aktarımı, süreç toplama ve kısmi çıktı temizliği; yükleyici GC ve kuyruğa girmiş sonuç için kapanış kontrolü. Yerel odak testleri geçti; native Windows açık.
- [x] Kaggle Linux x86_64/Python 3.13.18 kullanıcı sonucu PROJECT_STATE'ye harici kanıt olarak kaydedildi; masaüstü/gerçek pafta doğruluğu sayılmadı.
- [x] 10k/50k/100k/500k sentetik aşama, CPU, RSS ve rapor/kaynak SHA ölçümü; tekrarlar, süreç paralelliği ve GPU adayları. 500k tek tam tekrar; native RSS artışının kaynağı açık. Araç `tools/stress_audit.py`; kanıt ve kalan sınırlar `docs/performans_ve_yasam_dongusu_20261209.md`.
- [ ] Tekrarlı analizde native RSS artışını allocator tutulumu/native sızıntı olarak ayrıştır. Python heap 8 tekrarda yaklaşık sabit; mevcut macOS allocator relief etkisiz.
- [x] Kaggle iki test sıra bağımlılığı (§48): paylaşılan INI/pencere geometrisi ölçülerek kanıtlandı, yalnız test modülüne test başına INI fixture'ı eklendi. Minimal 10/10, ters sıra, dosya 11/11 ve tam 1688 test geçti (45.00 s).
- [ ] Kaggle Python 3.12/Qt 6.12 üzerinde düzeltilmiş test dosyasıyla 16 worker dış doğrulaması. Yerelde xdist kurulmadı; native Linux masaüstü/gerçek pafta kanıtı değildir.
- [x] (§49) Birim kanıt sayımı: kesin tolerans/predicate ve ilk temsilci sırası korunarak konum hash ön elemesi. 1k/5k/10k/25k eski/yeni tam rapor + birim + kaynak SHA eşit; 25k 374.491→9.631 s (tek eşli yerel koşu). Odak 112, tam 1738 ve gerçek pafta 4 test geçti.
- [ ] Aynı `tools/birim_benchmark.py` dağılımıyla Kaggle bağımsız önce/sonra ölçümü; yerel hız oranı Linux sonucu sayılmayacak. Yığılmış/aykırı veride karesel en kötü durum ayrıca bilinir.

## v0.2.2-beta.1 (2026-12-10; teknik denetim §66)

- Yapıldı: aday dal, 128 pafta tutarlılık koşusu (125/127 aynı, iki fark açıklandı), 10/80 cm sınır payı ve 199 sınır regresyonu, küçük pencerede sekmeli yan paneller, test mühendisi rehberi ve geri bildirim şablonu, paket iş akışları.
- Sürüme alınmadı, sıradaki motor işleri: (1) etiket ölçeği değişikliklerinin (SCA-001/002/§58) 11 gerçek paftada öneriyi neden kaldırdığını bulmak; (2) SCA-004 zincir kuralının G01'de güvenilire çevirdiği üç kısa çifti proje sahibiyle doğrulamak.
- Açık: yerel Windows/macOS tema ve DPI doğrulaması; kod imzası (Windows) ve notarizasyon (macOS); 5,994–5,999 oran bandı (mühendis geri bildirimi bekleniyor, dokunulmadı).


### Astra K1 — Kiriş eşleştirmesi, yerel deney

- [x] Dönüşüm ve sıra hatalarını yeniden üret, simetrik eşleştirmeyi sınır örneklerinde ve seçilen gerçek bölgelerde karşılaştır (teknik denetim Astra K1).
- [ ] Uzun gerçek pafta regresyonu kullanıcının isteğiyle durduruldu. Seçili bölge karşılaştırmasının durumu PROJECT_STATE.md içinde.

## Sahip kararları ve sonraki işler (2026-12-13; Beta.3 adayı sonrası)

Kabul ölçütü her maddede: davranış değişikliği ayrı dalda, tam takım + 128 pafta + 127 tam rapor karşılaştırması, her fark açıklanır.

| Konu | Karar (2026-12-13) | Sonraki iş |
|---|---|---|
| X3 kiriş ucu–perde teması | Beta.3 davranışı değişmez; uç listesi yalnız kolon rolünü kapsar (`kontur_temas_kapsami: KOLON_ROLU`) | Ayrı alan `perde_kontur_temas_adaylari` (perde rolü konturları, aynı geometrik ölçüt; fiziksel temas, uç konumu ve genişlik zarfı ayrı alanlarda; mesnet doğrulaması iddiası yok). Mevcut tüketiciler için geriye uyumlu. UYGULANDI (2026-12-14, dal `gelistirme/fable-critical-engineering`, yerel): alan perdeler bulunduktan sonra eklenir, hiçbir sınıflama ondan türetilmez; `testler/test_kiris_tasiyici_iki_yon.py`. Sahibin kesin seçimi ve Astra denetimi bekleniyor |
| Kolon/perde oranı tam 4 | Mevcut güvenli politika korunur (EN profili > 4 perde, EN 1998-1 5.1.2) | EN 1992-1-1 (≥ 4 perde, ≤ 4 kolon) ile çelişki lisanslı metinle doğrulanmadan sınıflandırma değişmez; doğrulanırsa tam 4 `SINIRDA_BELIRSIZ` önerisi |
| İsveç profili | Doğrulanmamış kontrol eklenmez; tam uygunluk iddiası yok | Uygulanabilirlik kararları ve kaynakları `docs/yonetmelik_kaynaklari.md`; Boverket sayfalarının elle doğrulanması; lisanslı SS-EN 1992-1-1 + İsveç ulusal eki okunursa kontroller `BIRINCIL` olarak eklenebilir |
| İptal gecikmesi | Beta.3'e performans değişikliği girmez | Kök neden kanıtlandı: kiriş son işlemesi (`_kaynak_etiket_eslesmeleri`, `_baglamsal_kiris_siniflandir` → `cizim_baglam.dusey_gorunus_bolgeleri`) ve aks aşamasındaki `profil.build_region_profile` (`_drawing_region_proposals`, `_extent`) iptal denetimi yapmıyor; G02/G04/P073'te 6,1–11,2 s denetimsiz aralık. Bu döngülere `iptal_kontrol` geçirmek (çıktı değişmez; yalnız erken çıkış) ayrı dalda |
| X1/X2 poligon toleransı | Beta.3'e girmez | Geliştirme dalında (`bd4fdb2`); Codex bağımsız denetimi sonrası sürüm kararı |

## Beta.4 yol haritası (2026-12-14; kritik mühendislik turundan aktarılanlar)

Yayını tek başına engellemeyen, ama kapatılması gereken işler. Yayın engelleri ayrıca
masaüstü raporunun `15_KALAN_ANA_SURUM_ENGELLERI.csv` dosyasındadır.

| No | İş | Kaynak | Not |
|---|---|---|---|
| B4-1 | Kiriş eşleştirme 0,8 örtüşme sınırının ölçek + öteleme altında kararlılığı | `-m gercek` K100 | Tolerans kararı; sahip onayı; altın kayıt + 128 pafta ile ölçülür |
| B4-2 | Bellek bütçesi; okuma ve yazma sırasında iptal; gerçek Qt olay döngüsünde ölçüm | Astra A09 | Taban ↔ dal dönüşümlü ölçüm aracı hazır, koşturulmadı |
| B4-3 | Platformdan bağımsız, toleranslı altın karşılaştırma | Astra A10 | macOS dışında yedi test atlanıyor |
| B4-4 | Açık çizgili perdeye kiriş ucu teması | Astra A04, X3 | Yeni alan 128 gerçek paftada boş |
| B4-5 | Hayatta kalan 10 mutasyon için test ya da eşdeğerlik kanıtı | mutasyon koşusu | C01 C04 L06 P02 P04 P06 S04 S08 S11 X01 |
| B4-6 | `kiris.py` ve `kat.py` davranış koruyan bölme | mimari | Altın kayıt korumasıyla |
| B4-7 | Küme ve etiket kurallarındaki tercih sabitlerinin gerçek veriyle sınanması | Astra A05, A07 | Elle işaretli referans ister |
| B4-8 | Blok içi kesit etiketinden ölçek önerisi | Astra A08, b10 | Sahip kararıyla kapalı; karar değişirse |
| B4-9 | `-m gercek` testlerinin düzenli koşturulması için yerel yordam | bu tur | CI'da seçim dışı; tabanda kalan test fark edilmemişti |

### B4 sektör geri bildirimleri (2026-12-16; uygulama yapılmadı)

Bu maddeler, Beta 3 adayını değiştirmeden, bağımsız sektör görüşü olarak Beta 4
önceliklendirmesine kaydedildi. Öneri mevcut davranışla karşılanıyorsa bu,
kullanıcıya özel bir gereksinimin bütünüyle çözüldüğü anlamına gelmez; ayrı
doğrulama ve kabul ölçütü gerekir.

| Kaynak | Geri bildirim | Mevcut Beta 3 durumu | Beta 4 için kabul ölçütü |
|---|---|---|---|
| Anonim sektör geri bildirimi A | Ofise özel otomatik layer standardizasyonu | **Karşılanmıyor.** Katman adları için sözlük/öneri ve geometrik kanıt yolları var; ofis profili tanımlama, eşleme, önizleme ve güvenli çıktı standardizasyonu yok. | En az iki anonim ofis profiliyle katman eşleme önerisi; kullanıcı onayı olmadan kaynak çizime yazmama; eşleme/çakışma/uygulanmayan satırların raporu; geri alınabilir ayrı dışa aktarma. |
| Anonim sektör geri bildirimi B | Çoklu geometrik kanıt, güven puanlaması, belirsizlik yönetimi, bağımsız etiketli test setleri ve birim kontrolü | **Kısmen karşılanıyor.** Kaynak nesne ilişkileri, birim/ölçek kapıları, `BELIRSIZ` sonuçlar ve sentetik testler mevcut; ancak bağımsız etiketli set kapsamı, kalibre edilmiş güven puanı ve çoklu kanıtın kullanıcıya tutarlı sunumu tamamlanmış değil. | Bağımsız holdout + en az iki mühendis etiketlemesi; kanıt türleri ve çelişkilerin raporda görünmesi; güven puanının doğrulama yöntemi; birim/ölçek belirsizliğinde güvenli durma; test setinin ürün verisinden ayrılması. |

## Uzun vadeli kalite hedefi: her ölçütte ≥ 95 (2026-12-15, sahip)

- **Hedef:** kapsamlı değerlendirmenin bütün ölçütlerinde ayrı ayrı en az 95/100; ağırlıklı ortalamanın 95 olması yetmez. Amaç uluslararası mühendislik kariyeri için profesyonel portföy; yazılım kalitesi profesyonel ürün standardında olmalı.
- **Belgeler:**
  - Ayrıntılı kartlar (37 ölçüt, her biri 9 alan), aşamalar ve kabul kriterleri: `SCA_95_KALITE_HEDEFI_VE_YOL_HARITASI.md`.
  - Mevcut puanlar: `SCA_KAPSAMLI_PROFESYONEL_VE_KARIYER_DEGERLENDIRMESI.md`.
  - İki dosya da depo kökünde yerel olarak duruyor ve Git'e eklenmedi: kariyer değerlendirmesi içerdikleri için yayımlama kararı sahibindir.
- **Yöntem değişikliği:** "Ticari ürün potansiyeli" ölçütü yerine "Profesyonel kullanım potansiyeli" kullanılır; satış ya da gelir zorunlu değildir. Aynı kanıtla puan 28 yerine 45'tir.
- **Kural:**
  - Kanıtsız 95 işaretlenmez.
  - Puanı geliştirmeye katılmamış biri verir.
  - Kapsam daraltması doğruluk artışı sayılmaz.
- **Aşamalar:**
  - *Beta 3:* yerelde doğrulanmış motor güvenle yayımlanır; bağımsız holdout (BH) protokolü yazılır ve mühendis arama başlar.
  - *Beta 4:* ilk BH; kiriş aileleri; perde GT'si; QC kataloğu; imzalı Windows paketi; PyPI; ön baskı.
  - *V1.0:* TR ve AB'de BH hedefleri; 3 ofiste pilot; IFC/CSV köprüsü; yayın; ikinci bakımcı; imzalı ve notarize paketler.
- **Kritik yol:** bağımsız mühendis doğrulaması. 14 ölçüt buna bağlı; mühendis arama Beta 3 sırasında başlamalı.
- **Gerçekçi beklenti (2026-12-15):**
  - V1.0'da 13 ölçütte 95 iç işle olası.
  - 19 ölçüt dış koşula bağlı.
  - 5 ölçüt büyük olasılıkla V1.0'dan sonra gelir: kiriş (ikinci BH), açık kaynak topluluğu, ofis kullanımı, uluslararası rekabet, profesyonel kullanım.
- **Açık sahip kararı:** "Ticari mühendislik yazılımı" ve "Kurumsal ölçek" ürün seviyeleri hedef kümesinde mi? (95 belgesi §5.3)

## Beta 3 yayın kriterleri: README ve dokümantasyon (2026-12-15, sahip talimatı)

Beta 3 yayımlanmadan önce aşağıdakilerin her biri işaretlenir; biri eksikse yayın yapılmaz.

| # | Kriter | Doğrulama |
|---|---|---|
| D1 | `README.md` (İngilizce) ve `README.tr.md` aynı bölümleri taşır | Bölüm başlıkları karşılaştırılır |
| D2 | Kapsam: bir dosya = bir kat = bir betonarme kalıp planı; desteklenmeyen çizimler listelenir | README ve arayüz boş ekran uyarısı (7 dil, `testler/test_kapsam_uyarisi.py`) |
| D3 | “Geometrik ön kontrol; yapısal hesap ve mühendis onayı yerine geçmez” uyarısı ilk ekranda | Okuma |
| D4 | README komutları temiz sanal ortamda çalışır (kurulum, demo, CLI, Python örneği; DWG komutu paketli okuyucuyla) | Temiz klon + yeni venv koşusu, çıktı kaydı |
| D5 | Yerel bağlantılar, bölüm çapaları ve görseller var; dış bağlantılar yanıt verir | Bağlantı denetim betiği + HTTP durum kodları |
| D6 | Ekran görüntüleri yayın adayının gerçek arayüzünden alınır | Görsel dosyaların üretim kaydı |
| D7 | Benchmark tablosu yalnız yeniden üretilebilir ya da referanslı ölçümler içerir; doğrulanmamış yüzde yok; geliştirmede kullanılan paftalar holdout diye sunulmaz | `tools/benchmark.py` çıktısıyla karşılaştırma |
| D8 | Yalnız birleşmiş katalog kayıtları “listelendi” diye yazılır; bekleyen başvurular yazılmaz | Katalog README'lerinde kaydın görülmesi |
| D9 | DOI, ORCID, Software Heritage, `CITATION.cff` ve `codemeta.json` tutarlı ve çalışır | HTTP kontrolü (2026-12-15: `CITATION.cff`/`codemeta.json` içindeki Software Heritage `.../snapshot/<id>/` adresi 404; README SWHID biçimini kullanır; meta veri dosyalarının sahibi ayrı çalışma, düzeltme onay bekler) |
| D10 | Bilinen hatalar ve sınırlamalar güncel motor davranışını yansıtır | `PROJECT_STATE.md` ile karşılaştırma |
