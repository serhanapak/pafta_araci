# Gerçek paftada doğruluk ölçümü: protokol

Bu belge, SCA'nın gerçek statik paftalarda ne kadar doğru eleman bulduğunu **bağımsız** biçimde ölçmenin kurallarını tanımlar. Araçlar: tek pafta için `tools/benchmark.py`, çok pafta için `tools/benchmark_toplu.py`.

## 1. Temel kurallar
1. **Referans (ground truth) bir insan tarafından, SCA çıktısına bakmadan çizilir.** Programın kendi çıktısı hiçbir zaman referans değildir; "SCA şunu buldu, doğru mu?" sorusuyla hazırlanan işaretler yanlıdır ve ayrı raporlanır.
2. **Referans yoksa doğruluk yüzdesi yazılmaz.** Eleman sayıları doğruluk değildir.
3. **Holdout ile geliştirme paftaları ayrılır.** Motor değiştirilirken bakılan (hata bulmak ya da düzeltmek için kullanılan) her pafta `gelistirme` sınıfına geçer ve bir daha bağımsız doğruluk olarak raporlanmaz. Araç iki grubu hiçbir zaman tek sayıda birleştirmez. Aynı paftanın iki gruba birden girmesi 5. bölümdeki kopya ve aile denetimiyle engellenir.
4. **Sentetik sonuç gerçek doğruluk diye yazılmaz.** `tools/sentetik_dogruluk.py` motorun bilinen çizimlerde tutarlılığını ölçer; gerçek paftadaki başarıyı değil.

## 2. Referansın hazırlanması (işaretleyen için)
Paftanın **kopyası** açılır (asıl dosyaya yazılmaz). Aşağıdaki katmanlar eklenir:

| Katman | Nesne | Anlamı |
|---|---|---|
| `GT_BOLGE` | Tek kapalı dikdörtgen | Ölçülecek kat planı (analiz bölgesi) |
| `GT_DIKEY` | NOKTA, her kolonun merkezinde | Kolon |
| `GT_PERDE` | NOKTA, her perdenin merkezinde | Perde |
| `GT_KIRIS` | ÇİZGİ, kirişin ekseni boyunca | Kiriş (mesnet yüzünden yüzüne ya da akstan aksa) |

- Bir pafta için yalnız kolonlar işaretlenebilir; işaretlenmeyen tür "ölçülmedi" olur, sıfır sayılmaz. Bu dikey elemanlar (`GT_DIKEY`/`GT_PERDE` hiç yoksa) ve kirişler (`GT_KIRIS` hiç yoksa) için aynıdır: işaretsiz türün tespitleri yanlış pozitif sayılmaz, toplama girmez.
- **Eksik referans ile doğrulanmış boş referans ayrıdır.** Bölgede gerçekten hiç kolon/perde ya da kiriş olmadığı bir kişi tarafından bağımsız olarak doğrulandıysa, bu referans durumu dosyasına `"dogrulanmis_bos": ["dikey", "kiris"]` (yalnız doğrulanan türler) diye yazılır. O tür ancak o zaman gt = 0 ile ölçülür ve her tespit yanlış pozitiftir. Aynı türde işaret varken `dogrulanmis_bos` yazmak çelişkidir; ölçüm durur.
- Emin olunmayan eleman işaretlenmez; ayrı bir not dosyasına "inceleme bekliyor" olarak yazılır.
- İşaretleme süresi ve kullanılan çizim programı not edilir.

## 3. Hakemlik ve referans durumları
- Mümkünse aynı paftayı iki kişi bağımsız işaretler. Ayrıştıkları elemanlar üçüncü kişiye (ya da proje sahibine) sorulur.
- Referansın kendisi yanlış olabilir. Kanıta dayalı düzeltmeler `referans_durumu.json` dosyasına yazılır (`tools/benchmark.py` açıklaması): `referans_hatasi`, `inceleme_bekliyor`, `dogrulanmis_ek`, `dogrulanmis_bos`. İlk üçünün anahtarları çizim handle'ıdır (onaltılık; `dogrulanmis_ek`'te birden çok kaynak handle'ı `-` ya da `,` ile birleşebilir); başka bir anahtar (serbest metin, boşluklu handle) ya da JSON nesnesi olmayan bir durum ölçümü `REFERANS_DURUMU_HATALI` ile durdurur. Sonuçlar iki kez verilir: işaretlendiği gibi ("ham") ve durumlar uygulanmış ("durumlu"). Durumlar uygulanınca bir türün hiç işareti kalmazsa (hepsi hatalı ya da beklemede) o türün "durumlu" sonucu da ölçülmedi olur; tür `dogrulanmis_bos` değilse gerçek sıfır sayılmaz.
- Aynı elemanı iki kez işaretleyen referanslar (`CIFT_DIKEY_ISARET`, `CIFT_KIRIS_ISARETI`) pafta sonucunda `gt_uyarilari` alanında, toplu özette her grup için `cift_isaretli_pafta` altında pafta koduyla listelenir. Sayılar işaretlendiği gibi hesaplanır; uyarı gizlenmez, referans düzeltilene kadar o paftanın sayıları şüphelidir.
- SCA'nın bulup referansta olmayan bir elemanın gerçek olduğu sonradan doğrulanırsa, bu durum `dogrulanmis_ek` ile kaydedilir ve yanlılık notu düşülür: o elemanı bulmak için SCA çıktısına bakılmıştır.

## 4. Anonimlik
- Manifestte pafta yalnız anonim kodla (`B001`), işaretleyen (`M1`), ofis (`O1`) ve aile (`A1`) yalnız kodla geçer. Kod–gerçek ad eşlemesi depo dışındaki özel klasörde tutulur.
- Bu dört alan pafta koduyla aynı deseni izler (5. bölüm) ve manifestteki **herhangi bir** satırın GT dosyasının ya da referans durumu dosyasının adını (uzantısız; noktayla ayrılmış parçaları dahil) ya da yolundaki herhangi bir klasör adını taşıyamaz (yalnız kendi satırınınkini değil: başka satırdan kopyalanan ya da tablo bir satır kaydığında oluşan kod o satırın dosya adını yayımlardı, Codex ikinci denetimi N1). Karşılaştırma NFKD ayrıştırması, aksanların atılması ve harf katlamasından sonra yapılır; İ, Ş, Ğ, Ä, Å, Ö, Ø, ı gibi harfler ASCII karşılıklarıyla karşılaştırılır (ör. `ŞEN` klasörü için `SEN01`, `Åsa` için `ASA1` reddedilir). `/` ve `\` her işletim sisteminde klasör ayırıcıdır (Windows'ta yazılmış manifest macOS'ta okunduğunda klasör adları ayrılır). Eşitse, 3 ya da daha uzun karakterli bir adı içeriyorsa (ör. üç harfli bir kişi adı olan `Xyz` klasörü için `Xyz1`, `B001-Xyz`) ya da 4 veya daha uzun ortak ardışık karakter dizisi varsa manifest reddedilir. 1–2 karakterli adlar yalnız eşitlikle karşılaştırılır (alt dize olarak neredeyse her kodu reddederdi). Kısaltma (ör. proje adının baş harfleri) yakalanamaz; kodu veren kişi gerçek addan türetmemelidir. İleti alan adını ve satır numarasını verir, değeri tekrarlamaz. Araç "koddan adlandırılmış dosya" ile "dosya adından türetilmiş kod"u ayırt edemez; bu yüzden GT dosyası ve klasörleri pafta koduyla da adlandırılmaz (ör. `B001` için `B001_gt.dxf` reddedilir; `pafta_gt.dxf` gibi nötr bir ad kullanılır).
- Çıktı klasörüne (kayıtlar ve özet), konsola ve hata iletilerine dosya adı, yol, istisna metni ve not sütunu yazılmaz. Pafta sonucu alan alan beyaz listeyle aktarılır (`anonim`): sayılar, metrikler, cm değerleri ve nesne tanıtıcıları (handle; kişiyi değil çizim nesnesini adlandırır). GT dosya adı yazılmaz (`dosya` alanı pafta kodudur); `GT_BOLGE` köşeleri çizim koordinatıyla yazılmaz (yer bulmaya yarayabilir), yalnız bölge genişliği/yüksekliği cm olarak (`bolge_boyutu_cm`); referans durumlarının serbest metin gerekçeleri yazılmaz, yalnız handle biçimindeki anahtarlar (başka anahtar `tools/benchmark.py`'de zaten reddedilir; başka yoldan gelen sonuçta da düşürülür).
- Ölçülemeyen satır yalnız durum ve kodla yazılır: `{"durum": "HATA", "kod": ...}` (`DOSYA_YOK`, `IZIN_YOK`, `OKUMA_HATASI`, `BEKLENMEYEN`: yalnız istisnanın sınıfı, metni değil) ya da `{"durum": "OLCULMEDI", "kod": ...}` (aracın kendi retleri: `GT_BOLGE_SAYISI`, `ETIKET_OLCEGI_YOK`, `REFERANS_DURUMU_HATALI`, `REFERANS_DURUMU_CELISKILI`; ön kontrolden sonra değişen kaynak: `KAYNAK_DEGISTI`, aşağıda). Bozuk bir satır diğer satırların sonucunu silmez. Çıktı klasörü ya da özel günlük yazılamazsa (izin, dolu disk) araç yalnız kodla durur (`DOSYA_YOK`, `IZIN_YOK`, `YAZMA_HATASI`); istisna metni ve izi (klasör yolunu içerir) konsola yazılmaz, yalnız özel günlüğe.
- Ayrıntılı teşhis (istisnanın tam metni ve izi) yalnız kullanıcının açıkça verdiği özel günlüğe yazılır: `--ozel-gunluk /özel/klasör/gunluk.txt`. Günlük çıktı klasörünün içinde olamaz ve var olan dosyanın üzerine yazılmaz. Varsayılan: ayrıntılı günlük yok.
- `tools/benchmark.py`, GT katmanları silinmiş özel çizim kopyasını (`sca-bench-*` geçici klasörü) ve DWG dönüşümünü her çıkışta, hata ve ret dahil, siler.
- Çıktı yine de özel klasörde tutulur; depoya yalnız toplam sayılar (pafta adı olmadan) girebilir. Testler: `testler/test_benchmark_toplu.py` (özel işaretli klasör ve dosya adlarıyla başarılı, eksik, bozuk ve reddedilen satırlar; konsol dosya tanımlayıcısı düzeyinde ve bütün çıktı dosyaları özyinelemeli taranır).

## 5. Çalıştırma
```
.venv/bin/python -m tools.benchmark_toplu --sablon /özel/klasör/manifest.csv
# manifesti doldur
.venv/bin/python -m tools.benchmark_toplu /özel/klasör/manifest.csv --cikti /özel/klasör/sonuc_YYYYMMDD \
    [--ozel-gunluk /özel/klasör/gunluk_YYYYMMDD.txt]
```
`birim` sütunu `mm|cm|m` ise birim elle verilir; `etiket` ise motorun etiket ölçeği önerisi kullanılır ve öneri yoksa pafta "ölçülmedi" sayılır (yanlış ya da eksik öneri ölçümün parçasıdır).

**Kopya ve aile denetimi (ölçümden önce).** Araç okunabilen her GT dosyasının SHA-256 özetini alır ve yol takma adlarını çözer (`os.path.realpath`, aygıt + düğüm numarası; sembolik ve sabit bağlantılar, `..` içeren yollar). Şu durumlarda manifest reddedilir ve hiçbir şey ölçülmez:
- aynı dosya ya da aynı içerik hem `holdout` hem `gelistirme` grubunda;
- aynı dosya ya da aynı içerik bir grupta iki kez (iki kez sayılırdı);
- isteğe bağlı `aile` sütunundaki aynı aile kodu iki grupta. `aile`, aynı projeden ya da aynı kaynak çizim setinden gelen paftalara verilen anonim koddur (kod ile aynı kural); aynı aile bir grupta birden çok kez bulunabilir.

**Ölçülen baytlar denetlenen baytlardır (ölçüm sırasında).** Ön kontrol ile ölçüm arasında GT dosyası değiştirilirse (ör. öbür grubun paftasının kopyasıyla), aynı içerik iki grupta sayılırdı (Codex ikinci denetimi N2). Her satır ölçülmeden hemen önce GT dosyası ve referans durumu dosyası özel bir geçici klasöre (`sca-bench-gt-*`) bir kez okunur ve okunurken SHA-256 özeti alınır; ölçüm yalnız bu kopyayı okur. Özet ön kontroldekinden farklıysa, dosya ön kontrolde yokken sonradan belirmişse ya da yol artık normal dosya değilse satır `OLCULMEDI KAYNAK_DEGISTI` olur ve hiçbir havuza girmez. Ölçümden önce ve sonra iki kez özet almak, arada değişip eski haline dönen dosyayı kaçırırdı; ölçülen baytları tek okumayla almak kaçırmaz. Dosyalar bloklamadan açılır ve normal dosya olduğu açılan tanıtıcı üzerinde denetlenir (ön kontrolden sonra adlandırılmış boruya çevrilen yol aracı kilitlemez). Geçici kopyalar her çıkışta, hata ve Ctrl+C dahil, silinir. Maliyet: 47 MB'lık bir GT dosyasında yaklaşık 25 ms ve 2 MB bellek.

Hata iletileri yalnız satır numarası verir; pafta kodu ve grup yalnız bütün kuralları geçtiyse yazılır (yol olan, desene uymayan ya da GT dosyasının/klasörünün adını taşıyan kod hiçbir iletide tekrarlanmaz; grubu geçersiz satır "hem holdout hem gelistirme" diye anılmaz). Yol yazılmaz. Eksik ya da okunamayan dosya manifest hatası değildir: o satır ölçümde hata koduyla raporlanır, diğer satırlar ölçülür.

**Sınır:** içerik özeti yalnız bayt bayt aynı dosyayı yakalar. Başka program sürümüyle yeniden kaydedilmiş, başka biçimde dışa aktarılmış ya da aynı paftanın başka bir GT kopyası olan eşdeğer pafta farklı baytlara sahiptir ve **yakalanamaz**. Bu yüzden aile kodu ve insan denetimi gerekir. Aile kodu verilmeyen satır varsa özet `kopya_denetimi.uyari` alanında bunu açıkça söyler.

**Çıktı düzeni.** `--cikti` henüz var olmayan bir klasör olmalıdır; varsa araç hiçbir şey ölçmeden durur ve klasöre dokunmaz. Her dosya yalnız yeni oluşturulabilir kipte açılır; hiçbir dosyanın üzerine yazılmaz. Tek pafta aracının `tools/benchmark.py --json <dosya>` çıktısı için de aynısı geçerlidir: dosya varsa araç ölçüme başlamadan durur; yeni dosya UTF-8 ile yalnız oluşturma kipinde yazılır.

| Yol | İçerik |
|---|---|
| `<cikti>/ozet.json` | Toplu özet |
| `<cikti>/paftalar/<kod>.json` | Manifestin her satırı için bir kayıt |

**Pafta kodu kuralları.** `kod` dosya adı olduğu için: 1–32 karakter, harf ya da rakamla başlar, yalnız ASCII harf, rakam, `_` ve `-` içerir (nokta, eğik çizgi, boşluk, Unicode harf yok). Ayrılmış adlar her harf büyüklüğünde reddedilir: `ozet` ve Windows aygıt adları `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`. NFKC normalleştirmesi ve harf katlamasından (casefold) sonra eşit olan iki kod (ör. `B001` ve `b001`) aynı dosyayı adlandıracağı için manifest reddedilir. N kabul edilmiş satır N ayrı kayıt ve bir özet üretir. Hata iletileri satır numarası verir, kodu ya da yolu tekrarlamaz.

## 6. Raporlama
- Her tür için TP, FP, FN, kesinlik (precision), duyarlılık (recall), F1 ve **Wilson %95 aralığı** verilir. Aralık, sayının kaç elemana dayandığını gösterir; başka ofislerin paftalarında da geçerli olduğu anlamına gelmez.
- **Metrik tanımı tektir** (`tools/benchmark.py::metrik_hesapla`; pafta başına ve toplamda aynı fonksiyon):

  | Metrik | Formül | Tanımlı olduğu durum | Tanımsızsa `tanimsiz` nedeni |
  |---|---|---|---|
  | Kesinlik (P) | TP / (TP + FP) | TP + FP > 0 | `TESPIT_YOK` |
  | Duyarlılık (R) | TP / (TP + FN) | TP + FN > 0 | `REFERANS_ELEMANI_YOK` |
  | F1 | 2TP / (2TP + FP + FN) | 2TP + FP + FN > 0 | `TESPIT_VE_REFERANS_ELEMANI_YOK` |

  Tanımsız metrik `None` yazılır ve `tanimsiz` alanında nedeniyle adlandırılır; **0.0 her zaman gerçek sıfırdır**. Örnekler: bir referans eleman + bir tespit, eşleşme yok → P = R = F1 = 0 (pafta başına ve toplamda); yalnız yanlış tespit → P = 0, R tanımsız, F1 = 0; yalnız kaçırılan → P tanımsız, R = 0, F1 = 0; ikisi de boş → üçü de tanımsız. F1, P ve R'den değil sayılardan hesaplanır.
- Toplam mikro toplamdır (paftaların TP/FP/FN'si toplanır). Pafta başına sonuçlar ayrı dosyalardadır; büyük bir pafta toplamı domine edebilir, bu yüzden pafta başına dağılım da incelenir.
- **Wilson aralığının sınırı:** aralık eleman düzeyindedir ve elemanları bağımsız denemeler sayar. Aynı paftanın, aynı işaretleyenin ya da aynı ofisin elemanları bağımsız değildir (aynı çizim alışkanlığı, aynı katman düzeni); bu yüzden aralık belirsizliği olduğundan **dar** gösterir ve paftalar ya da ofisler arası hiçbir şeyi garanti etmez. Özet dosyası bu notu `wilson_notu` alanında taşır.
- Rapor, işaretleyen ve ofis sayısını belirtir. Tek ofis/tek işaretleyen sonucu genellenmez.
- Kiriş için iki ölçüm verilir: yalnız `GEOMETRIK` güvenli adaylar ve `BELIRSIZ` dahil tüm adaylar.

## 7. Eşleştirme ölçütleri (sabit, önceden ilan edilmiş)
`tools/benchmark.py` açıklamasındadır. **Uygunluk geometrisi** (bir referans eleman ile bir tespitin eşleşebilmesi): dikey eleman için referans noktası tespit edilen konturun içinde (ya da kontur yoksa kısa kenarın yarısı kadar yakın, en az 15 cm); kiriş için açı ≤ 5°, eksen kayması ≤ max(genişlik, 30 cm), örtüşme ≥ kısa eksenin %50'si. Bu ölçütler sonuç görüldükten sonra değiştirilmez.

**Eşleştirme protokolü 2** (2026-12-13'ten beri; her pafta sonucunda ve özette `eslestirme_protokolu: 2`):
1. Bire birdir: bir referans eleman en çok bir tespitle, bir tespit en çok bir referans elemanla eşleşir.
2. Uygun çiftler arasında **en çok eşleşme sayısı** (en büyük kardinalite) seçilir.
3. Aynı sayıdaki eşleşmeler arasında **toplam maliyeti en küçük** olan seçilir (dikeyde merkez uzaklığı, kirişte eksen kayması).
4. Kalan eşitlikler, elemanların liste sırasıyla değil, sıradan bağımsız kanonik kimlikleriyle çözülür (önce handle, sonra koordinatlar, sonra diğer alanlar). Aynı işaretler ve tespitler hangi sırada verilirse verilsin aynı eşleşmeler ve aynı TP/FP/FN çıkar.
5. Çözüm, uygun çift grafiğinin her bağlı bileşeninde kesin bir algoritmayla yapılır (ardışık en kısa yollar, en küçük maliyetli en büyük akış). Kardinalite maliyetle tek sayıda karıştırılmaz; büyük sabit (big-M) hilesi yoktur. 400 × 400 elemanlı sentetik pafta düzeninde dikey eşleştirme yaklaşık 0,1 s sürer (büyük kısmı uygun çiftlerin hesabı).

**Protokol 1** (bu alanı taşımayan eski sonuçlar): uygun çiftler mesafeye göre sıralanıp açgözlü seçiliyordu. Bu kural en çok eşleşmeyi garanti etmiyor ve sonucu girdi sırasına bağlıyordu: referans x = 0, 20 ve tespit x = 10, −12 (15 cm yarıçap) örneğinde bir sırada 1 TP (F1 0,5), öbür sırada 2 TP (F1 1,0) veriyordu (Codex denetimi B3). Protokol 1 ile üretilmiş skorlar protokol 2 skorlarıyla **karşılaştırılamaz**; eski bir sonuç yeniden koşturulmadan yenisinin yanına yazılmaz ve toplu araç iki protokolün sonuçlarını tek havuzda toplamayı reddeder. Protokol 2'nin TP sayısı aynı referans ve tespitlerde protokol 1'inkinden hiçbir zaman küçük değildir.

## 8. Bugünkü durum (2026-12-13)
- Referanslı gerçek paftalar: P047 (düzeltmelerde kullanıldı: `gelistirme`) ve H01 (motor ona göre ayarlanmadı, ama kiriş referansının bir kısmı SCA çıktısına bakılarak onaylandı ve referansta çift işaretler bulundu; yanlılık notu teknik denetim §25, §79). **Yanlılıksız bağımsız holdout referansı yok.**
- Sıradaki adım: başka ofislerden en az 5–10 paftanın, SCA'yı görmemiş iki kişi tarafından işaretlenmesi.
