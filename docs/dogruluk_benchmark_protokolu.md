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
- Referansın kendisi yanlış olabilir. Kanıta dayalı düzeltmeler `referans_durumu.json` dosyasına yazılır (`tools/benchmark.py` açıklaması): `referans_hatasi`, `inceleme_bekliyor`, `dogrulanmis_ek`, `dogrulanmis_bos`. Sonuçlar iki kez verilir: işaretlendiği gibi ("ham") ve durumlar uygulanmış ("durumlu"). Durumlar uygulanınca bir türün hiç işareti kalmazsa (hepsi hatalı ya da beklemede) o türün "durumlu" sonucu da ölçülmedi olur; tür `dogrulanmis_bos` değilse gerçek sıfır sayılmaz.
- Aynı elemanı iki kez işaretleyen referanslar (`CIFT_DIKEY_ISARET`, `CIFT_KIRIS_ISARETI`) pafta sonucunda `gt_uyarilari` alanında, toplu özette her grup için `cift_isaretli_pafta` altında pafta koduyla listelenir. Sayılar işaretlendiği gibi hesaplanır; uyarı gizlenmez, referans düzeltilene kadar o paftanın sayıları şüphelidir.
- SCA'nın bulup referansta olmayan bir elemanın gerçek olduğu sonradan doğrulanırsa, bu durum `dogrulanmis_ek` ile kaydedilir ve yanlılık notu düşülür: o elemanı bulmak için SCA çıktısına bakılmıştır.

## 4. Anonimlik
- Manifestte pafta yalnız anonim kodla (`B001`), işaretleyen (`M1`) ve ofis (`O1`) yalnız kodla geçer. Kod–gerçek ad eşlemesi depo dışındaki özel klasörde tutulur.
- Çıktı klasörüne dosya adı, yol ve not sütunu yazılmaz (test: `testler/test_benchmark_toplu.py`). Nesne tanıtıcıları (handle) yazılır: kişiyi değil çizim nesnesini adlandırır.
- Çıktı yine de özel klasörde tutulur; depoya yalnız toplam sayılar (pafta adı olmadan) girebilir.

## 5. Çalıştırma
```
.venv/bin/python -m tools.benchmark_toplu --sablon /özel/klasör/manifest.csv
# manifesti doldur
.venv/bin/python -m tools.benchmark_toplu /özel/klasör/manifest.csv --cikti /özel/klasör/sonuc_YYYYMMDD
```
`birim` sütunu `mm|cm|m` ise birim elle verilir; `etiket` ise motorun etiket ölçeği önerisi kullanılır ve öneri yoksa pafta "ölçülmedi" sayılır (yanlış ya da eksik öneri ölçümün parçasıdır).

**Kopya ve aile denetimi (ölçümden önce).** Araç okunabilen her GT dosyasının SHA-256 özetini alır ve yol takma adlarını çözer (`os.path.realpath`, aygıt + düğüm numarası; sembolik ve sabit bağlantılar, `..` içeren yollar). Şu durumlarda manifest reddedilir ve hiçbir şey ölçülmez:
- aynı dosya ya da aynı içerik hem `holdout` hem `gelistirme` grubunda;
- aynı dosya ya da aynı içerik bir grupta iki kez (iki kez sayılırdı);
- isteğe bağlı `aile` sütunundaki aynı aile kodu iki grupta. `aile`, aynı projeden ya da aynı kaynak çizim setinden gelen paftalara verilen anonim koddur (kod ile aynı kural); aynı aile bir grupta birden çok kez bulunabilir.

Hata iletileri yalnız satır numarası ve pafta kodu verir, yol yazmaz. Eksik ya da okunamayan dosya manifest hatası değildir: o satır ölçümde hata koduyla raporlanır, diğer satırlar ölçülür.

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
