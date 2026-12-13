# Gerçek paftada doğruluk ölçümü: protokol

Bu belge, SCA'nın gerçek statik paftalarda ne kadar doğru eleman bulduğunu **bağımsız** biçimde ölçmenin kurallarını tanımlar. Araçlar: tek pafta için `tools/benchmark.py`, çok pafta için `tools/benchmark_toplu.py`.

## 1. Temel kurallar
1. **Referans (ground truth) bir insan tarafından, SCA çıktısına bakmadan çizilir.** Programın kendi çıktısı hiçbir zaman referans değildir; "SCA şunu buldu, doğru mu?" sorusuyla hazırlanan işaretler yanlıdır ve ayrı raporlanır.
2. **Referans yoksa doğruluk yüzdesi yazılmaz.** Eleman sayıları doğruluk değildir.
3. **Holdout ile geliştirme paftaları ayrılır.** Motor değiştirilirken bakılan (hata bulmak ya da düzeltmek için kullanılan) her pafta `gelistirme` sınıfına geçer ve bir daha bağımsız doğruluk olarak raporlanmaz. Araç iki grubu hiçbir zaman tek sayıda birleştirmez.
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
`tools/benchmark.py` açıklamasındadır: dikey eleman için referans noktası tespit edilen konturun içinde (ya da kontur yoksa kısa kenarın yarısı kadar yakın); kiriş için açı ≤ 5°, eksen kayması ≤ max(genişlik, 30 cm), örtüşme ≥ kısa eksenin %50'si. Eşleştirme bire bir ve mesafeye göre açgözlüdür. Bu ölçütler sonuç görüldükten sonra değiştirilmez.

## 8. Bugünkü durum (2026-12-13)
- Referanslı gerçek paftalar: P047 (düzeltmelerde kullanıldı: `gelistirme`) ve H01 (motor ona göre ayarlanmadı, ama kiriş referansının bir kısmı SCA çıktısına bakılarak onaylandı ve referansta çift işaretler bulundu; yanlılık notu teknik denetim §25, §79). **Yanlılıksız bağımsız holdout referansı yok.**
- Sıradaki adım: başka ofislerden en az 5–10 paftanın, SCA'yı görmemiş iki kişi tarafından işaretlenmesi.
