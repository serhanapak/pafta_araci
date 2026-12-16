# FABLE MOTOR DEVİR RAPORU — SCA Beta 3 (2026-12-15)

Bu belge, Fable oturumunun motor çalışmasını Opus'un önceki sohbeti okumadan sürdürebilmesi için kaydeder.
Kopyaları: ana depo kökü (izlenmeyen, `PROJECT_STATE.md` yanında) ve `deney/fable-kiris-kose` dalının kökü (commit'li).
Gerçek pafta adı, kişi adı ya da parsel bilgisi içermez; paftalar `P…/G…` kodlarıyla anılır.

Oturum sahibin talimatıyla kullanım sınırının %70'inde durduruldu. **Dokuz görevden biri tamamlandı, biri yarım,
biri için tek ölçüm var, altısına başlanmadı.** Aşağıda hangisinin hangisi olduğu açıkça yazılıdır; başlanmayan
görevler için yazılanlar doğrulanmış sonuç değil, başlangıç notudur.

## 0. Durum özeti

| # | Görev | Durum | Nerede |
|---|---|---|---|
| 3 | Kolonsuz köşede birbirine dayanan kirişler | **Prototip tamam, 128 paftada ölçüldü**, entegrasyon sahibin kararı | `deney/fable-kiris-kose` `bc6ecd6`, §2 |
| 2 | L biçimli ve düzensiz kolonlar | **Yarım**: kök nedenler + ölçüm fonksiyonu + karar kuralı yazıldı ve birim testli; **motora bağlı değil**, gerçek paftada ölçülmedi | `deney/fable-l-kolon` `54c05dd`, §3 |
| 6 | Tek plan hızlı yolu | Tek ölçüm (P014), tasarım yok | §4 |
| 1 | Geometrik algoritmaların incelenmesi | Yalnız 2 ve 3 için gereken bölümler okundu | §2, §3, §6 |
| 4 | Perde denetimi | **Başlanmadı** (yalnız `perde_serit.py` okundu) | §5.1 |
| 5 | `bbox.extents` darboğazı | **Başlanmadı** | §5.2 |
| 7 | Kayıt doğrulama deneyi | **Başlanmadı** | §5.3 |
| 8 | Bölge belgesi kopyası | **Başlanmadı** | §5.4 |
| 9 | Tolerans dayanıklılığı | Başlanmadı; 2 ve 3'ten çıkan üç bulgu var | §5.5 |

Push, uzak merge, release yapılmadı. `duzeltme/beta3-motor` (`3f806d2`) ve `guvenli/v65-yuvarlak-kolon` (`b177538`)
yerinden oynatılmadı. Codex'in metadata/SEO/DOI/dağıtım dallarına dokunulmadı.

## 1. Dallar, commit'ler, çalışma ağaçları

| Ad | Uç | Çalışma ağacı | İçerik |
|---|---|---|---|
| etiket `guvenli/v65-yuvarlak-kolon` | `b177538` | `~/sca-calisma/fable/taban` (ayrık HEAD) | Karşılaştırma tabanı. **Değiştirme.** |
| `deney/fable-kiris-kose` | kod ucu `bc6ecd6` (`083e7e7` prototip + `bc6ecd6` tek satır düzeltme); üstünde yalnız bu raporu ekleyen belge commit'i var | `~/sca-calisma/fable/kose` | Görev 3 prototipi |
| `deney/fable-l-kolon` | `54c05dd` | `~/sca-calisma/fable/lkolon` | Görev 2, bağlanmamış kod + test |
| `duzeltme/beta3-motor` | `3f806d2` | `~/sca-calisma/beta3-motor` | Dokunulmadı |

İki deney dalı da etiketten ayrı ayrı açıldı; birbirini içermez. İkisi de yalnız yereldir.

Regresyon kayıtları (özel, `dogrulama/tum_paftalar_20261206/`): taban `sonuclar_v65_yuvarlak_kolon.jsonl`,
bu oturum `sonuclar_v66_fable_kose.jsonl`. **Sonraki koşu v67.**

## 2. Görev 3 — Kolonsuz köşede birbirine dayanan kirişler (P014 K207/K212)

### 2.1 Kök neden

1. İki kiriş kolonsuz bir köşede buluşunca dört yüz çizgisi iç içe iki "L" oluşturur. `kiris._dis_cevre_kontur_kaniti`
   (`pafta/kiris.py:3256`) bunu çok çizgili çevre konturu sayar (`COKLU_PARALLEL_KONTUR_KOSE_DEVAMI`): her kiriş öbürünün
   "köşe devamı"dır. `_baglamsal_kiris_siniflandir` (`kiris.py:4355`) adayı `DIS_CEVRE_KONTURU_BELIRSIZ` yapar.
2. Kolon–kiriş ağının kurtarma kuralı `KatPaftasi._iki_ucu_dayanan_ag_kirisleri` (`pafta/kat.py`) tek geçişlidir ve
   dayanak olarak yalnız **zaten güvenilir** kirişleri alır. Köşedeki iki aday birbirinin dayanağıdır; ikisi de belirsiz
   olduğu için hiçbiri kabul edilmez. Kilitlenme budur.
3. Etiketli L birleşim kuralı (`kiris._kiris_kirise_baglanti_kanitlari`) bölge yoksa çalışmaz, çünkü etiket eşlemesi
   `ANALIZ_BOLGESI_YOK` ile yapılmaz. Ölçüm: taban motor P014'ü tek plan yoluyla (`kapsam_onayli=True`) çözünce K207 ve
   K212 etiketle `KIRIS_KIRISE_L_GEOMETRIK_BAGLANTI` üzerinden zaten `GEOMETRIK` oluyor. Yani eksik olan **etiketsiz**
   kuraldır (proje hedefi: eleman geometriyle tanınır, etiket yalnız referanstır).

### 2.2 Matematiksel çözüm: zemine bağlı en büyük sabit nokta

Tanımlar (hepsi ham çizim biriminde; `tol = ayar.kiris_en_max`, yani 80 cm'nin ham karşılığı):

- **Zemin G**: (a) ağın düşey eleman kutuları (kontur ∪ merkez karesi, `tol` kadar genişletilmiş; `kiris_ag._kume_kutulari`),
  (b) ağdaki güvenilir (`GEOMETRIK`) kiriş adayları, eski tek geçişin kabul ettikleri dahil.
- **Adaylar C′**: ağda, `GEOMETRIK_CIFT`, güveni `BELIRSIZ`, belirsizliği yalnız tartılabilir bağlamdan gelen
  (`_AGLA_TARTILAN_BAGLAMLAR`: kontur köşe devamı, üçgen tarama + donatı notu), `_AGLA_TARTILMAYAN_KANITLAR`
  (`dusey_gorunus_baglami`, `tekrarlanan_geometri_dokusu`) taşımayan ve eski geçişten sonra hâlâ belirsiz kalanlar.
- **Birleşim yüklemi** `J(i'nin ucu, j)`: uç noktasının j ekseninin doğru parçasına uzaklığı
  `≤ min(tol, h_i + h_j + pay)`; `h` adayın kendi yüz çizgilerinden ölçülen yarı genişliği
  (`kiris._beam_candidate_width / 2`), `pay = ayar.tol_aks` (5 cm). Eksenler paralele yakınsa (`|sin θ| < sin 10°`)
  yalnız aynı doğrultuda devam sayılır: yanal kaçıklık `≤ kiris_en_min / 2` (5 cm). **Yan yana duran paralel kiriş taşımaz.**
  Genişliği ölçülemeyen adayın kiriş birleşimi yoktur.
- **Zemin noktası**: uç genişletilmiş kutunun içindeyse ucun **ham** (genişletilmemiş) kutuya kıstırılmış hâli; zemin
  kirişine dayanıyorsa eksen üzerindeki en yakın nokta.

Algoritma (`kiris_ag.karsilikli_destek`):

1. `S₀ = C′`. Her adımda, bir ucu ne zemine ne de `S` içindeki bir adaya dayanan üye çıkarılır; çıkarılan üyeye yaslananlar
   iş listesiyle yeniden sınanır. Dönüşüm monoton olduğu için sonuç `S*` en büyük sabit noktadır.
2. `S*` karşılıklı bağlarla bileşenlere ayrılır (union-find). Bir bileşen ancak zemin noktaları arasında birbirinden
   `tol`'den uzak iki nokta varsa kabul edilir.

**Önerme.** Sonuç `R`, şu iki koşulu sağlayan en büyük kümedir ve aday sırasından bağımsızdır:
(1) her üyenin iki ucu da zemine ya da `R`'nin bir üyesine dayanır; (2) `R`'nin her bağ bileşeni birbirinden `tol`'den
uzak iki zemin noktasına basar.
*Kanıt taslağı.* (1)'i sağlayan kümelerin birleşimi de (1)'i sağlar, dolayısıyla en büyüğü `S*` tektir. (1)∧(2)'yi
sağlayan herhangi bir `R′ ⊆ S*`; `R′`'nin her bileşeni `S*`'ın bir bileşeninin içindedir ve iki ayrık zemin noktası o
bileşenin de noktasıdır, yani bileşen kabul edilir: `R′ ⊆ R`. `R`'nin kendisi (1)'i sağlar, çünkü bir üyeyi taşıyan
aday onunla aynı bileşendedir. Tanım küme üzerinden olduğu için sıra etkisizdir (test: `test_order_independence…`).

Koşul (2)'nin reddettikleri: zemine hiç değmeyen halka, tek kolona iki ucuyla asılı halka, iki ucu aynı kolonun iki
yanında biten çift (tek dayanak noktası), yan yana ikiz kolonlar (tek nokta).

### 2.3 Uygulama

| Dosya | Yer | Ne |
|---|---|---|
| `pafta/kiris_ag.py` | `_BIRLESIM_SINUSU` (187), `_birlesim_noktasi` (190), `karsilikli_destek` (213) | Birleşim yüklemi ve sabit nokta |
| `pafta/kat.py` | `_perde_bicimli_serit` (925) | Rakip hipotez sınaması, aday başına (eski döngüden ayrıldı, davranış aynı) |
| `pafta/kat.py` | `_iki_ucu_dayanan_ag_kirisleri` (2054) | Eski geçiş + yeni çağrı; perde biçimli aday atlanır |
| `pafta/kat.py` | `_karsilikli_dayanan_ag_kirisleri` (2103) | Zemin/aday kümeleri, yarı genişlikler, kabul ve kanıt |
| `pafta/kat.py` | `_temizle` içinde `self._perde_bicimli_denetimi` (3336, 3350) | Rakip sınamasının girdilerini saklar |
| `pafta/dil_{en,de,fr,it,es,sv}.py` | iki yeni ileti | Çeviri kataloğu |
| `testler/test_kiris_ag.py` | 20 yeni test | 17 birim + 3 elle kurulmuş DXF bütünleşme |

Kabul edilen adaya yazılanlar: `guven = "GEOMETRIK"`, `ag_oncesi_belirsizlik_gerekcesi`,
`kanitlar["kolon_kiris_agi"] = {"durum": "AGDA", "karsilikli_dayanak": True, "grup_aday_sayisi", "grup_zemin_temasi",
"uc_dayanaklari": ["ZEMIN"|"KARSILIKLI", …], "gerekce"}`. Yeni bulgu: `KIRIS_KARSILIKLI_DAYANAKLA_KABUL` (BILGI, `detay.adet`).

### 2.4 Bulunan tutarsızlık: rakip hipotez koruması

`_perde_bicimli_kirisleri_belirsizlestir` (kiriş mi kesilmiş perde mi ayırt edilemeyen çift) yalnız **güvenilir** adaylara
bakıyordu. Bağlam sezgisiyle zaten belirsiz olan aday bu sınamaya hiç girmiyor, sonra ağ kurtarmasıyla güvenilir olabiliyordu;
aynı çizimdeki düz kirişler ise `KIRIS_VEYA_PERDE_AYIRT_EDILEMEDI` ile belirsiz kalıyordu. Düzeltme: ağ kurtarmasının iki
aşaması da aynı sınamayı sorar. Perde biçimli aday komşusunu taşıyabilir (kiriş de olsa perde de olsa taşır) ama kendisi
kabul edilmez. Bu koruma yalnız `"KIRIS" not in self.secimler` iken hesaplanır; etiket onaylı yolda devre dışıdır.
128 paftada bu korumadan dolayı güvenilirden belirsize düşen aday **yok**.

### 2.5 Kanıt

**128 pafta, v66 ↔ v65** (`tam_kars.py`; sürücü `--paralel 4`): 119/128 aynı, kaynak SHA değişen yok, hata yok.
Dokuz paftada toplam 30 aday `BELIRSIZ → GEOMETRIK`; kolon, perde, dikey sınıf sayıları ve öbür bulgular aynı.

| Pafta | Mod | Kiriş güvenilir | Yeni kabul edilenler | Çizimdeki etiket (yalnız referans) |
|---|---|---|---|---|
| P014, P104 | etiket onaylı | 66 → 68 | 500 cm + 175 cm köşe çifti | K207, K212 (25/60) |
| P013 | etiket onaylı | 36 → 38 | 115 cm + 275 cm | K104, K116 (25/60) |
| P075, P082, P089 | etiket onaylı | 131 → 133 | 270 cm + 375 cm | KÇ04, KÇ08 (25/60) |
| P086, P087 | etiket onaylı | 104 → 106 | 270 cm + 375 cm | KÇ04, KÇ08 (25/60) |
| G16 | aday birimle | 84 → 96 | üç kat planında ikişer çift: 285 + 125 cm, 115 + 440 cm | K101, K130, K118, K139 |

Hepsinde grup büyüklüğü 2, her adayın bir ucu zeminde bir ucu öbür adayda. Otuz adayın her birinin yanında çizimde bir
kiriş etiketi var; bu bir referans denetimidir, bağımsız ground truth değildir. P104 için tam rapor farkı alınmadı
(P014 ile aynı çizim ailesi, aynı tutamaklar); yalnız etiketlere bakıldı.

**Testler.** Tam takım `083e7e7` üzerinde: 5560 passed, 1 failed, 3 xfailed, 4 deselected (270,9 s). Kalan tek hata
`test_mutasyon_listesi_guncel…` idi: kayıtlı mutant Q07'nin aradığı satır (`if destek[i] < 2:`) benim birleştirdiğim
koşul yüzünden eşleşmiyordu. `bc6ecd6` koşulu iki satıra ayırır (davranış aynı). Düzeltmeden sonra **yalnız**
`test_mutasyon_bosluklari.py` + `test_kiris_ag.py` koşturuldu: 45 passed. Tam takım `bc6ecd6` üzerinde yeniden
koşturulmadı. Taban: 5541 passed / 3 xfailed (20 yeni test eklendi).

**Elle mutantlar** (`kiris_ag.py`, hepsi yakalandı): ayrışma koşulunun kaldırılması, paralel denetiminin kaldırılması,
birleşim sınırının `tol`'e gevşetilmesi, çıkarmanın yayılmaması, boş başlangıç kuyruğu, zemin noktasının kutuya
kıstırılmaması. Yakalanmayan tek mutant: zemin kirişinde destek noktası olarak eksen izdüşümü yerine ucun kendisi
(pratikte eşdeğer). Bu mutantlar `tools/mutasyon_kos.py` listesine **eklenmedi**.

**Performans.** Yalıtılmış ölçüm yapılmadı. 128 pafta koşusunda pafta sürelerinin toplamı 1021 s (v65) → 1011 s (v66);
en yüksek tepe bellek 2277 → 2308 MB (G02). İkisi de paralel koşunun gürültüsü içindedir; ölçülebilir maliyet görülmedi.

### 2.6 Riskler ve sınırlar

- İki kolon arasında koşan parapet ya da döşeme kenarı çift çizgisi geometrik olarak kirişle aynıdır; bu kural onu ayırmaz
  (eski tek geçişli kural da ayırmaz).
- Zemin kutusu teması ağın gevşek yüklemini kullanır (uç, 80 cm genişletilmiş kutunun içinde). Sıkılaştırılmadı.
- `rakip_hipotez` taşıyan adaylar zemin sayılmaz.
- 128 paftada görülen bütün gruplar 2 üyeli. Üç ve daha çok üyeli zincirler yalnız sentetik testlerde sınandı.
- G16 kapsam bakımından tek kat planı değildir (aynı dosyada üç plan); sonuç oradaki üç planda da tutarlı çıktı.
- Rapor şeması belgesi, arayüz metni ve `docs/` güncellenmedi.

### 2.7 Opus'a kalan (bu görev için)

1. Sahip onayıyla `deney/fable-kiris-kose` → `duzeltme/beta3-motor`. **Kabul:** birleşmiş uçta tam takım yeşil;
   128 pafta koşusu v66 ile 128/128 aynı.
2. Altı elle mutantı `tools/mutasyon_kos.py`'ye ekle (`AG_TEST` grubu), `test_mutasyon_bosluklari` yeşil kalsın.
3. `docs/rapor_semasi_*.json` açıklaması, arayüzde yeni kanıt alanı ve bulgu metni, CHANGELOG.

## 3. Görev 2 — L biçimli ve düzensiz kolonlar (YARIM)

### 3.1 Kök nedenler

| Kod | Kök neden | Yer | Gerçek paftada kanıt |
|---|---|---|---|
| R4 | Dikdörtgen ya da daire olmayan kapalı kontur aday olur ama sınıfı koşulsuz `BELIRSIZ ("Kesit ölçüsü doğrulanamadı")`, ölçüsü `None`. `geometri.ortogonal_poligon_ozellikleri` şekli ve kol kalınlıklarını ölçtüğü hâlde sınıfa girmez | `kat._dikey_siniflandir` (`kat.py:1058`, karar 1120–1136) | 23 paftada 67 L ve 3 U kesit (§3.2) |
| R4b | Tam ortogonallik sınaması (`DIKDORTGEN_BAGIL_TOLERANSI = 2e-4`) 1 mm'lik imleç kaymasında konturu ölçülemez sayar; şekil kodu da `BELIRSIZ` olur | `geometri.py:237`, `kat._dikey_sekil_kodu` | P062 (3 kontur), P091 (25×211 cm perde, sapma 1 mm) |
| R2 | HATCH yalnız tek yollu, kapalı, tam 4 köşeli, yaysız polyline sınırıyla okunur; değilse `KOLON_HATCH_SINIRI_DESTEKLENMIYOR`, aday yok | `kolon._hatch_yerel_dortgeni` (431), `_hatch_kolon_olculeri` (463) | **§3.3: bu paftalarda sorun değil** |
| R1 | LINE ile çizilmiş kontur yalnız 4 çizgili dikdörtgen döngüyse adaydır; 6+ çizgili L konturu aday olmaz ve **bulgu da üretilmez** | `kolon._dikdortgen_line_donguleri` (202) | Ölçülmedi |
| R3 | Eski POLYLINE yalnız dikdörtgen | `kolon._eski_poliline_kolon_geometrisi` (497) | 128 paftada 0 bulgu |
| R5 | Merkez alan merkezidir; içbükey konturda kesitin dışına düşebilir (işaret ve etiket yakınlığı) | `ortak.merkez` (47) | Ölçülmedi |
| R6 | Dikdörtgen olmayan blok çocuğu: `KOLON_INSERT_COCUGU_DESTEKLENMIYOR` | `kolon.py` INSERT yolu | G16'da 1, incelenmedi |
| R7 | İki dikdörtgenden kurulmuş L, ortak kenarlı kesitler | — | İncelenmedi |

### 3.2 Gerçek paftalarda ölçüm (salt okuma; taban motorun tam raporları + yeni ölçüm fonksiyonu)

`KOLON_KESIT_OLCUSU_DOGRULANAMADI` bulgusu olan 23 hafif paftanın ölçüsüz konturları (toplam 75):

| Paftalar | Kontur | Kollar (kalınlık × uzunluk, cm) | En narin kol oranı | Perde kolu alan payı |
|---|---|---|---|---|
| P074–P089 (16 pafta, pafta başına 1–5 adet) | L, 6 köşe | 30×255 + 30×85 | 8,5 | %82 |
| P093, P096, P097 (4'er adet) | L | 30×285 + 30×125; 30–35×365 + 30×125–130 | 9,5–12,2 | %75–89 |
| P094, P103 (4'er adet) | L | 15×142,5 + 15×62,5 vb. (aynı ham ölçü, ölçek iki kat: §6.1) | 9,5–12,2 | aynı |
| P091 | L ×2, yakın dikdörtgen ×1, ölçülemeyen dörtgen ×2 | 40×360 + 64×72 (ve 1,233 kat büyütülmüş kopyası); 25,1×211,2 (sapma 0,1 cm) | 9,0; 8,4 | %87; %100 |
| P062 | L ×1, U ×3, yarıklı kutu ×2 | 15×71 + 40×86; 14×70 + 19×85 + 19×85 | 4,7; 5,0 | 0 |

Okuma: P074–P103 ailesindeki bütün L kesitlerin bir kolu TBDY 2018 7.6.1.2 oranını ("en az altı";
`docs/teknik_denetim_20261206.md:924`'teki resmî metin kaydı) sağlar: bunlar dönüşlü köşe perdeleridir. P062'dekiler
14–19 cm cidarlı baca/şaft benzeri kesitlerdir; perde kolu yoktur ve belirsiz kalmaları doğrudur. Çizimlerde bu L
kesitlerin yanındaki etiketler "S…" (kolon adlandırması) biçimindedir; bu yalnız referanstır ve motor dikdörtgenlerde de
orana göre `PERDE_ADAYI` verir. **G02 (48), G06 (36), G16 (1) ve kapsam dışı G09 (36) konturları incelenmedi** (ağır paftalar).

### 3.3 Reddedilen yaklaşım: HATCH sınırını genellemek

İlk tasarım, tek kapalı yollu her HATCH sınırını (düz ya da yaylı) düşey eleman adayı yapmaktı. Gerçek veride yanlış çıktı:

- P013 (10) ve P014/P104 (9'ar) paftalarındaki desteklenmeyen taramaların çok köşeli olanlarının hepsi aynı paftadaki
  **kesit çizimlerine** aittir (yanlarında "A - A KESITI", "B - B KESITI", "C-C DETAYI" başlıkları ve kot yazıları var):
  12–18 cm döşeme şeridi + 25×60 kiriş dişleri, kademeli kenar detayları. Plan elemanı değildirler.
- P013'teki altı tanesi iki yaylı tam dairedir (Ø40 yuvarlak kolon); bunların dördü v65'in daire yoluyla zaten bulunuyor.
- Bu sınırları aday yapmak, kesit çizimlerine sahte perde adayı ve kiriş ağına sahte dayanak eklerdi.

Sonuç: plan/kesit ayrımı olmadan HATCH okuması genişletilmez. P015'in 5 bulgusu incelenmedi.
Ayrı ve küçük bir temsil boşluğu duruyor: `kolon._hatch_yerel_dortgeni` 5 köşeli (kapanış köşesi yinelenmiş), kolineer
köşeli ya da EdgePath sınırlı **dikdörtgeni** de reddeder; `perde._duz_kapali_noktalari` (`perde.py:176`) bunları okur.
128 paftada bunun örneği görülmedi (bulgu veren 33 taramanın hiçbiri dikdörtgen değil).

### 3.4 Matematiksel çözüm

**Kol ölçümü** (`geometri.ortogonal_kollar`, `geometri.py:704`):

1. *Çerçeve.* Kenar yönleri çeyrek tur moduna indirilir (açının 4 katı), kenar boyuyla ağırlıklı dairesel ortalaması
   konturun kendi eksenini verir. İlk köşeye, dönüş yönüne, aynaya ve tek bir kısa kenara bağlı değildir.
2. *Sapma payı.* `pay = KOL_SAPMA_PAYI × 2A/P` (`A` alan, `P` çevre; `2A/P` şeritte kalınlığın yarısı ile kalınlık
   arasında, karede kenarın yarısıdır). Göreli olduğu için çizim biriminden bağımsızdır. `KOL_SAPMA_PAYI = 0,01`;
   ölçülen paftalardaki en büyük kayma bu ölçeğin %0,5'inin altında.
3. *Çizgiye oturtma.* Her eksende koordinatlar sıralanır; ardışık farkı `pay`'i aşmayanlar tek kenar çizgisidir ve
   aralığın ortasına taşınır (en büyük taşımayı en küçük yapan nokta). Bir kümenin açıklığı `2·pay`'i aşarsa kontur
   reddedilir: küçük adımların toplamı eğimdir, kayma değil. En büyük taşıma `sapma` olarak döner.
4. *Geçerlilik.* Oturtmadan sonra yatay ya da düşey olmayan kenar, basit olmayan çokgen (`basit_poligon_ozellikleri`),
   64'ten çok köşe → `None`.
5. *Kollar.* Kenar çizgilerinin ızgarasında içte kalan hücreler (çift-tek kuralı, eksene paralel kenarlarda kesin)
   toplam tablosuna yazılır; **en büyük iç dikdörtgenler** (dört yöne de bir hücre şeridi büyütülemeyenler) kollardır.
   Dikdörtgende 1, L ve T'de 2, U'da 3, başlıklı perdede gövde + iki başlık. Kollar köşede örtüşür: perde kolunun plan
   boyu köşenin dış yüzüne kadar ölçülür.

Her kol ölçüsü iki oturtulmuş çizginin farkıdır, dolayısıyla `2·sapma` içinde kesindir. Hiçbir ölçü çevreleyen kutudan
türetilmez.

**Sınıf kuralı** (`perde.kollu_kesit_sinifla`, `perde.py:142`; yönetmelik oranı `perde_orani_sinifla` üzerinden, yani
TBDY bandı ve EN 1998-1 profili aynen geçerli). `e = 2·sapma` olsun:

- Kol *kesin perde kolu*: `(kalınlık + e, uzunluk − e)` oranı sağlıyorsa. *Olası perde kolu*: `(kalınlık − e, uzunluk + e)`
  sağlıyorsa. *Olası uzun*: `(uzunluk + e)/(kalınlık − e) ≥ 3` (dikdörtgen kuralındaki "uzun kesit" sınırı, `KOL_UZUN_ORANI`).
- `PERDE_ADAYI` ⇔ kesin perde kollarının **birleşim alanı** kesitin yarısından büyükse (`kutularin_birlesim_alani`).
- `KOLON` ⇔ hiçbir kol olası perde ya da olası uzun değilse ve konturun kendi kutusu da 3 oranına ulaşamıyorsa.
- Aksi hâlde `BELIRSIZ`. Bir kolun kalınlığı `e`'yi aşmıyorsa yine `BELIRSIZ`.

Her karşılaştırma aralığın **verilecek sınıfın aleyhine** olan ucunda yapılır: sapma bir sınıfı ancak geri çektirebilir,
hiçbir zaman verdiremez (test: `test_the_deviation_can_only_withhold_a_class`).

"Yarıdan büyük" koşulunun gerekçesi: kompakt gövdeye yapışık ince bir kanat (50×50 kolonda 2×20 çıkıntı; en büyük iç
dikdörtgeni 2×70, oran 35) gövdeyi perde yapmamalı; dönüşlü perde, üç kollu çekirdek ve iki başlık arasındaki gövde
yapmalı. Ölçülen paftalarda pay ya 0 ya da ≥ %75'tir; 0 ile 0,75 arasındaki her eşik aynı sonucu verir, yani 0,5 bu
paftalara göre ayarlanmış bir sınır değildir. Yine de **yeni bir eşiktir, sahip onayı gerekir.**

### 3.5 Yazılan kod (motora bağlı değil)

`deney/fable-l-kolon` `54c05dd`: `pafta/geometri.py` (+158: `KOL_SAPMA_PAYI`, `ortogonal_kollar`,
`kutularin_birlesim_alani`), `pafta/perde.py` (+52: `KOL_UZUN_ORANI`, `kollu_kesit_sinifla`),
`testler/test_kollu_kesit.py` (27 test: öteleme/dönme/ayna/başlangıç/yön bağımsızlığı, birimden bağımsızlık, kayma ile
eğim ayrımı, basit olmayan kontur reddi, karar tablosu). `kollu_kesit_sinifla` metin yerine **kod** döndürür
(`KOLLU_KESIT_PERDE_KOLU`, `KOLLU_KESIT_KOLLAR_KISA`, `KOLLU_KESIT_EK_KANIT_GEREKLI`, `KOL_OLCUSU_SAPMANIN_ALTINDA`);
böylece çeviri kataloğuna dokunulmadı.

Test: `test_kollu_kesit.py` 27 passed; ilgili dosyalarla birlikte (mutasyon listesi, motor dili, `test_geometri*`,
`test_yonetmelik*`) 650 passed. **Tam takım bu dalda koşturulmadı** (kod yalnız eklemedir, hiçbir yerden çağrılmaz).
**Hiçbir gerçek pafta bu dalın motoruyla koşturulmadı**; §3.2 tablosu fonksiyonun taban raporlarındaki konturlara salt
okuma uygulanmasıdır.

### 3.6 Opus için bağlama adımları ve kabul ölçütleri

1. `kat._dikey_siniflandir` içinde, `not exact` dalında varsayılan gerekçeyi bir değişkende tut. Bütün etiket/detay
   başlığı mantığından **sonra** (`analysis_handle = k.handle or ''` satırından hemen önce, taban `kat.py:1314`),
   gerekçe hâlâ o varsayılansa ve `k.geometri_noktalari` doluysa `ortogonal_kollar` + `kollu_kesit_sinifla` çağır.
   Böylece değişiklik yalnız bugün "Kesit ölçüsü doğrulanamadı" diyen kayıtları etkiler; etiket + detay başlığı kanıtı
   önceliğini korur. (`geometri_noktalari`, dikdörtgen olmayan konturda yalnız plan düzlemindeki, yaysız, basit
   LWPOLYLINE için doludur: `kolon.py:1249`.)
2. Dört kod için Türkçe gerekçe metni + altı dil kataloğu (`testler/test_motor_dil.py` eksik çeviriyi yakalar).
3. Kayda ekle: `kol_olculeri` (kanıt sözlüğü; ölçek güvenliyse fiziksel karşılıklar). `kisa_kenar`/`uzun_kenar` ve
   `olcu_guveni` **değişmesin** (kollu kesit tek dikdörtgen değildir; `tbdy_on_kontrol` en küçük kesit ön kontrolünü
   yalnız dikdörtgen ve daireye uygular, `kural.py:24–47`).
4. Bütünleşme testleri (kolon katmanında kapalı L LWPOLYLINE; kaymış köşe; etiket + detay başlığı önceliği), mutasyon
   girdileri, şema ve arayüz.
5. Ölçüm: 128 pafta v67 ↔ v66 (ya da v65). **Beklenen** (§3.2'den): yalnız `dikey_sinif` sayıları değişir,
   `BELIRSIZ → PERDE_ADAYI`: P074/P075/P082/P089 5'er; P086/P087 4'er; P083/P084/P085 3'er; P076–P081 ve P088 1'er;
   P093/P094/P096/P097/P103 4'er; P091 3 (iki L + bir yakın dikdörtgen); P062 sınıf değişmez (gerekçe değişir).
   G02/G06/G16 için beklenti yok. Sınıf oranla verildiğinden ölçek kararından bağımsızdır.
   **Kabul:** kolon/perde aday sayıları aynı; kiriş sayılarındaki her fark açıklanmış; beklenmeyen `KOLON` ya da
   `PERDE_ADAYI` yok; tam takım yeşil.

### 3.7 Sahibin kararını bekleyenler

- `KOL_SAPMA_PAYI = 0,01` (yeni tolerans) ve "perde kolu alan payı > 0,5" (yeni eşik).
- L kesitte kol oranı ile aynı kodlu detay başlığı çelişirse ne olacağı. Dikdörtgende çelişki `BELIRSIZ` üretir; §3.6
  adım 1 başlığa öncelik verir (en az değişiklik). İkisi tutarlı değildir.
- Dönüşlü perdenin "S…" etiketiyle çizildiği paftalarda `PERDE_ADAYI` gösterimi (dikdörtgenlerde bugün de böyle).

## 4. Görev 6 — Tek plan hızlı yolu (tek ölçüm)

Taban motor, P014, aynı makine, birer koşu (dönüşümlü değil):

| Yol | Süre | Tepe bellek | Kiriş güvenilir / belirsiz |
|---|---|---|---|
| Bölgesiz (otomatik + etiket onayı) | 14,5 s | 551 MB | 66 / 1354 |
| Tek plan (`kapsam_onayli=True`) | 24,5 s | **2017 MB** | 73 / 1435, 45 etiket eşleşti |

Tek plan yolu `kat._tum_cizim_bolgesi` (`kat.py:1499`) ile bütün çizimi bölge yapar ve bölge belgesi kopyasından geçer
(`bolge.bolge_belgesi_olustur`). Bu paftada belleği 3,7 kat, süreyi 1,7 kat artırıyor; karşılığında etiket eşlemesi
çalışıyor. 128 pafta sürücüsü bu yolu **koşturmaz**; ölçmek için özel `prob.py … --tek-plan` var (§9).

Tasarım yapılmadı. Sınanacak hipotez: "bütün çizim tek plan" için belge kopyası gerekmeyebilir; gereken, etiket
eşlemesinin bölgesiz belgede de plan bağlamı kabul etmesidir. Bölge yolunun başka neler sağladığı (blok düzleştirme,
tutamak eşlemesi, görünmez nesne ayrımı) okunmadan bu yola girilmemeli. Görev 8 ile aynı köktür.

## 5. Başlanmayan görevler: başlangıç notları (doğrulanmış sonuç değildir)

### 5.1 Perde denetimi (görev 4)
Okunan: `perde_serit.acik_perde_seritleri` (yüz çiftleri, `_KALINLIK_CM`, `_ORTAK_PAY = 0,9`, `_SAPMA_PAYI = 0,05`,
düşey elemandan erişilebilirlik) ve `perde._duz_kapali_noktalari`. Denetlenmedi. Bakılacaklar:
`PERDE_BILESIK_SINIR_DESTEKLENMIYOR` (yaklaşık 12 analizde) ve `PERDE_HATCH_SINIRI_DESTEKLENMIYOR` (P013 6, P014 8)
bulgularının §3.3'teki kesit taramalarıyla aynı nesneler olup olmadığı; §3.4 kol ölçümünün perde motorundaki bileşik
sınıra uygulanabilirliği. 5,994–5,999 oran bandı sahibin kararını bekler: **dokunma.** Perde sınıfı için ground truth yok.

### 5.2 `bbox.extents` (görev 5)
İncelenmedi. Eldeki profil `dogrulama/gece_20261215/g02_prof.txt` (özel): `bbox.extents` birikimli ~26 s / 236 bin çağrı,
`geometri.ortak_sinir_kutusu` 17,1 s / 326 bin çağrı, `bolge.py:680 add` 16,8 s / 246 bin çağrı (görev metnindeki
164 bin / 23 s ile aynı büyüklükte; hangi koşudan olduğu doğrulanmadı). Önceki başarısız deney (teknik denetim §77):
kaynak çizim sınır kutusu önbelleği kazanç vermedi, çünkü profil analiz kopyasını geziyor. Öneri sırası: önce
çağıranları say (kim, kaç kez, aynı nesne için mi), sonra belge başına tutamak → kutu tablosu; her adımda
`dogrulama/araclar/esit_kos.py` ile rapor SHA eşitliği.

### 5.3 Kayıt doğrulama (görev 7)
`deney/kayit-dogrulama` (`3c09b0e`, etiket `deney/kayit-dogrulama-olculdu`) **okunmadı**. Bilinen: büyük paftada %7
kazanç, tam belge doğrulaması kaybı; mimari denetime göre kayıt sonrası ikinci okuma sürenin ~%14'ü.

### 5.4 Bölge belgesi kopyası (görev 8)
İncelenmedi. §4'teki P014 ölçümü kopyanın bellek maliyetine işaret eder.

### 5.5 Tolerans dayanıklılığı (görev 9)
İncelenmedi. Bu oturumdan çıkan üç bulgu:
1. `DIKDORTGEN_BAGIL_TOLERANSI = 2e-4` gerçek çizimlerdeki 1 mm kaymayı reddediyor (R4b). §3.4'teki kalıp genellenebilir:
   tolerans yalnız *ölçülebilirliği* belirler, ölçülen sapma karara taşınır ve yalnız sınıfı geri çektirebilir.
2. §2.2'deki birleşim yüklemi çıplak mutlak eşik yerine adayların ölçülen yarı genişliklerini kullanır.
3. Kolon ve perde motorları aynı HATCH dikdörtgenini farklı okur (§3.3 son paragraf).
Mevcut kaynaklar: `docs/esik_haritasi.md`, `MOTOR_MIMARI_DENETIMI.md` §4.

## 6. Yan bulgular (doğrulanmadı, incelenmeli)

1. **Ölçek şüphesi, P094 ve P103.** Bu iki paftada kabul edilen ölçek 0,0004 ham/cm; aynı ham ölçülü L kesitler P093,
   P096, P097'de 0,0002 ile 30×285 cm, burada 15×142,5 cm okunuyor. İkisinde de güvenilir kiriş sayısı 0 (P096/P097'de 87).
   İki ölçek kararından biri yanlış olmalı. Yanlış ölçek projenin en ciddi saydığı hata sınıfı olduğu için öne alınmalı.
2. P014 tek plan yolunda 2 GB bellek (§4).
3. P013'te altı yuvarlak kolon taraması var, daire yolu dördünü buluyor; kalan ikisi incelenmedi (kesit/detayda olabilir).
4. `prob.py` etiket onaylı yolu koşturur; o yolda `KIRIS` seçimlerde olduğundan §2.4 koruması çalışmaz. Korumanın
   gerçek paftadaki davranışı yalnız 128 pafta sürücüsünün otomatik modunda görülür.

## 7. Deneyler

**Başarılı**

| Deney | Sonuç | Kanıt |
|---|---|---|
| Karşılıklı köşe desteği (zemine bağlı en büyük sabit nokta) | 9 paftada 30 kiriş kabul, hepsi etiketli kiriş; öbür 119 pafta aynı | §2.5 |
| Rakip hipotez korumasının ağ kurtarmasına taşınması | Sentetik tutarsızlık kapandı; gerçek paftada kayıp yok | §2.4 |
| Kaymaya dayanıklı kol ölçümü | 23 paftadaki 75 ölçüsüz konturun 71'i ölçüldü; ölçülemeyen 4: P062'de 2 yarıklı kutu, P091'de 2 ortogonal olmayan dörtgen | §3.2 |

**Başarısız ya da reddedilen**

| Deney | Neden |
|---|---|
| HATCH sınırını genelleyip aday yapmak | Çok köşeli taramalar kesit çizimleri; sahte perde ve sahte dayanak üretirdi (§3.3). Kod yazılmadı |
| `KOL_SAPMA_PAYI = 0,02` | Gereğinden gevşek (30×60'ta 0,75° eğikliği kabul ediyordu); 0,01'e indirildi |
| Tek geçişli kuralı "belirsiz adayı da dayanak say" diye gevşetmek | Zemine değmeyen halkaları kabul ederdi; yerine ayrışma koşullu sabit nokta yazıldı |

**Önceki oturumlardan, bu oturumda yeniden denenmeyenler:** kiriş etiketi ön elemesi (kazanç yok, geri alındı,
`deney/etiket-on-eleme`), plan ızgarası (`deney/plan-izgara` `2fd5c0f`, başarısız), kayıt doğrulama (kabul edilmedi).

## 8. Test ve ölçüm kayıtları (tek yerde)

| Ne | Sonuç |
|---|---|
| Taban tam takım (`b177538`, önceki kayıt) | 5541 passed / 3 xfailed |
| `deney/fable-kiris-kose` `083e7e7` tam takım | 5560 passed / 1 failed / 3 xfailed / 4 deselected, 270,9 s |
| aynı dal `bc6ecd6` | yalnız iki dosya: 45 passed (tam takım yeniden koşmadı) |
| `deney/fable-l-kolon` `54c05dd` | `test_kollu_kesit.py` 27 passed; ilgili dosyalarla 650 passed (tam takım koşmadı) |
| 128 pafta v66 (`083e7e7`) ↔ v65 | 119 aynı, 9 farklı, hepsi açıklandı; kaynak SHA aynı; hata 0 |
| 128 pafta süre toplamı / en yüksek tepe bellek | v65 1021 s / 2277 MB; v66 1011 s / 2308 MB (paralel 4, yalıtılmış değil) |
| P014 bölgesiz ↔ tek plan (taban) | 14,5 s / 551 MB ↔ 24,5 s / 2017 MB |

Test komutu (çalışma ağacının içinde): `PYTHONDONTWRITEBYTECODE=1 ~/pafta-araci/.venv/bin/python -m pytest -p no:cacheprovider -q`.

## 9. Özel araçlar (`dogrulama/fable_motor_20261215/`, git dışı)

| Araç | Kullanım |
|---|---|
| `prob.py <ağaç> <kod> <çıktı_dizini> [--cm] [--profil] [--aks] [--tek-plan]` | Bir paftayı ürün yoluyla koşturur, tam raporu saklar, tek satır özet basar |
| `kaynak_ac.py` | `yol(kod)`, `pafta(kod, **kw)`; motor `SCA_AGAC` ortam değişkeninden, yoksa tabandan |
| `kose_fark.py <kod>…` | `taban/` ve `kose/` raporları arasında güveni değişen kiriş adayları |
| `hatch_dok.py <kod> <katman>…`, `hatch_sekil.py <kod> <ham/cm> <tutamak>…` | Tarama sınır yapıları ve cm cinsinden köşeleri |
| `yakin_metin.py <kod> <pay_ham> <tutamak>…` | Bir nesnenin kutusu çevresindeki yazılar (yalnız referans) |
| `taban/`, `kose/`, `taban_tekplan/` | Tam raporlar: taban 26 pafta, kose 9 pafta, tek plan 1 pafta |

128 pafta: `dogrulama/rc_20261210/surucu.py <ağaç> <çıktı_adı.jsonl> --paralel 4`, sonra depo kökünden
`dogrulama/araclar/tam_kars.py eski.jsonl yeni.jsonl`. Kabukta (zsh) değişken kelimelere bölünmez; döngüde
`set -- $a` yerine komutları açık yaz.

## 10. Opus için sıralı görevler ve kabul ölçütleri

1. **Köşe kirişi dalının kabulü** (§2.7). Küçük iş, ölçülmüş kazanç. Kabul: birleşmiş uçta tam takım yeşil, 128 pafta = v66.
2. **L kesit sınıfının bağlanması ve ölçümü** (§3.6). Kabul ölçütleri orada; §3.7 kararları sahipten alınmadan birleştirme yok.
3. **P094/P103 ölçek şüphesi** (§6.1). Kabul: hangi kararın yanlış olduğu kanıtla gösterilir; düzeltme ayrı dalda ve
   `tools/scale_risk_audit.py` + 128 pafta eski/yeni ile ölçülür. Eşik gevşetilmez, paftaya özel kural yazılmaz.
4. **Perde denetimi** (§5.1). Kabul: her bulgu için kök neden + sentetik yeniden üretim testi; davranış değişikliği ayrı dalda.
5. **Tek plan yolu ve bölge kopyası** (§4, §5.4; aynı kök). Kabul: 11 paftada bölge yolu ile yeni yolun raporu eşit
   (tutamak eşleme alanları dışında), bellek ve süre dönüşümlü ölçülmüş, iptal yolu sınanmış.
6. **`bbox.extents`** (§5.2). Kabul: her adımda rapor SHA eşitliği, G02/G04/P073/G06'da dönüşümlü süre ve bellek.
7. **Kayıt doğrulama** (§5.3). Kabul: tam belge doğrulamasının yakaladığı her bozulma sınıfı yeni yöntemle de yakalanır
   (bozuk dosya testleriyle gösterilir); yoksa deney reddedilir.
8. **Tolerans haritası** (§5.5) ve kalan temsil boşlukları (R1 için önce salt okuma sayım: seçili kolon katmanlarında
   6+ çizgili kapalı LINE döngüsü var mı; yoksa kod yazma).

Her deney etiketten (`guvenli/v65-yuvarlak-kolon`) ya da kabul edilmiş son uçtan ayrı dalda açılır; 128 pafta farkının
her satırı açıklanır, açıklanamayan geri alınır. Bağımsız ölçüm paftaları (T04–T15, H01) ayar için kullanılmaz.
Sentetik test başarısı gerçek pafta doğruluğu diye yazılmaz.
