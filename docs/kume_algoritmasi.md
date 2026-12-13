# Düşey eleman kümeleri: ayrım ve tekrar kuralı

Kaynak: `pafta/tutarlilik.py` (bölüm 1). Testler: `testler/test_kume_ayrimi.py`,
`testler/test_tutarlilik.py`. Mutasyon girdileri: `tools/mutasyon_kos.py` T01–T04, T10–T19.

Bu denetim eleman silmez, sayımı değiştirmez ve hiçbir kümeye “plan” ya da “detay” demez.
Yalnız iki şey bildirir: düşey elemanların birbirinden ayrı çizim kümelerinde durduğunu ve
iki kümenin aynı düzeni tekrarladığını. Kararı mühendis verir.

## 1. Ayrım kuralı

1. Eleman merkezleri en kısa kapsayan ağaçla bağlanır; bağlar kısadan uzuna işlenir.
2. Aynı noktaya çizilmiş elemanlar (uzaklık sayısal payın altında) tek **yer** sayılır.
3. Bir grubun **tipik aralığı**, kendi bağlarının dörtte üçünün aşmadığı uzunluktur
   (sıra istatistiği: m bağda ⌈0,75·m⌉ sıradaki bağ).
4. Uzunluğu L olan bağ A ve B gruplarını birleştirecekken
   `L > 2 · max(aralık(A), aralık(B))` ise **boşluktur**, bağ kurulmaz.
5. Altıdan az yeri olan grubun kendi aralığı yoktur: iki küçük grup koşulsuz birleşir;
   küçük grup büyük grubun yanında yalnız büyük grubun aralığıyla ölçülür.
6. İki küçük grup birleşip altı yere ulaştığı anda, yargısız kurulmuş bağlar yeni grubun
   aralığıyla sınanır; aralığın iki katını aşanlar boşluk olur.
7. Aynı uzunluktaki bağlar birlikte, düzey başlamadan önceki gruplara göre kararlaştırılır.
8. Son bağdan sonra her boşluk, iki yanındaki son gruplarla yeniden sınanır; artık boşluk
   değilse kapatılır (değişiklik kalmayana kadar).
9. Sıra kuralı: aralarındaki boşluğa dik duran iki tek sıra birlikte tutulur (bir sıranın
   kendi doğrultusuna dik bağı yoktur; iki sıra arasındaki uzaklık o doğrultudaki tek
   aralıktır).

Kuralda eksen, orijin ya da eleman sırası geçmez; her karşılaştırma uzunluk/uzunluktur.
Öteleme, dönme, aynalama, eş ölçekleme ve sıralama sonucu yalnız yuvarlama yoluyla
etkileyebilir.

### Eşikte karar

Uzaklıkların yuvarlama hatası en büyük koordinatın 64 ulp'siyle sınırlanır. Karşılaştırmanın
iki yanı bu sınırın içinde eşitse bağ kurulur (ayrım yapılmaz) ve durum
`DIKEY_KUME_AYRIMI_BELIRSIZ` bulgusuyla bildirilir. Böylece tam eşikteki çizim bir dönüşte
iki, öbüründe tek küme çıkmaz: test on üç dönüşüm altında aynı kararı ve aynı bildirimi
doğrular.

### Neden 2

Bir aksı çizilmemiş düzenli ızgarada açıklık tipik aralığın tam iki katıdır. 2, böyle bir
açıklığı hiçbir zaman boşluk saymayan en küçük orandır. Bunun ötesinde oran bir ölçüm
değil, bir tercihtir; aşağıdaki duyarlılık tablosu tercihin sonuca etkisini gösterir.

### Neden pafta geneli tek aralık değil

Önceki kural bütün paftanın bağlarında tek bir sıçrama arıyordu. 1:50 plan, 1:20 detay ve
anahtar planı birlikte taşıyan paftada tek aralık yoktur: sıralı bağlarda sıçrama oluşmaz
(üç gerçek paftada 731 eleman tek küme kalıyordu) ya da yoğun çizim sayıca baskın olunca
seyrek plan tek tek elemanlara bölünür. Yeni kural boşluğu yalnız iki yanındaki gruplarla
karşılaştırır.

## 2. Tekrar kuralı

İki küme ancak şu koşullarla ilişkilendirilir:

- eleman adetleri eşit ve en az 3;
- bir benzerlik dönüşümü (öteleme, dönme, eş ölçek, isteğe bağlı ayna) altında elemanlar
  **bire bir** eşleşir ve en büyük sapma kümenin RMS yarıçapının binde birini aşmaz;
- ölçekli kopyada eşleşen elemanların kesitleri de aynı çarpanla ölçeklenmiştir.

Adet, kesit dağılımı ya da kaba benzerlik ilişki kurmaz. Astra'nın karşı örneği (aynı
adet ve kesitle, eş olmayan iki 62 elemanlı düzen) ilişkisizdir; aynı düzenin dönmüş ve
aynalanmış gerçek kopyası yuvarlama düzeyinde sapmayla bulunur (59, 60, 61, 62, 200
elemanla sınanır).

Birbirini aynı ölçekte tekrarlayan kümeler tek sınıfta toplanır: aynı planın on kopyası 45
ikili uyarı değil tek `DIKEY_KUME_DUZEN_TEKRARI` bulgusudur. Bulgu metni üç olasılığı
birlikte söyler: ayrı çizilmiş kat planları, aynı planın kopyaları, tek yapının eş blokları.

## 3. Gerçek paftalarda duyarlılık (doğruluk ölçümü DEĞİLDİR)

128 paftanın düşey eleman çıktıları üzerinde, “bütün çizim tek plan” yolunda (en az altı
elemanlı 81 pafta), prototiple ölçüldü. “Tam tekrar” = bire bir eşleşen başka bir kümesi
olan küme. Bağımsız referans yoktur; tablo kuralın parametrelere ne kadar duyarlı
olduğunu gösterir, hangi değerin doğru olduğunu göstermez.

| Değişen | Değer | Tam tekrar kümesi / pafta |
|---|---|---|
| Çeyrek | 0,50 | 199 / 29 |
| | 0,67 | 162 / 27 |
| | **0,75** | **162 / 27** |
| | 0,80 | 154 / 26 |
| | 0,90 | 134 / 19 |
| | 1,00 (en uzun bağ) | 37 / 9 |
| Oran | 1,5 | 218 / 29 (98 küçük küme) |
| | 1,75 | 177 / 30 |
| | **2,0** | **162 / 27** |
| | 2,25 | 139 / 22 |
| | 2,5 | 112 / 18 |
| | 3,0 | 67 / 11 |
| En az yer | 3 … 12 | 162–166 / 27 |

Ürün koduyla aynı yolda: 33 pafta bölünüyor, 257 küme, 32'si altıdan az elemanlı, 27
paftada 163 tam tekrar kümesi (4.031 eleman). Önceki kuralda 9 paftada 37 idi.

Denenip bırakılanlar: kiriş adaylarını birleştirme kanıtı saymak (kiriş adayları 120 m
arayla duran kopya planları birbirine bağlıyordu); grubun aralığına zorunlu bağlarla taban
koymak (gerçek veride çok kümeli bir paftayı iki kümeye çökertti); nokta düzeyinde en yakın
komşu oranı (79 / 14).

## 4. Kuralın göremedikleri

- Altıdan az yer hiç bölünmez.
- Tipik aralığının iki katından yakına yerleştirilmiş iki çizim tek kümedir (iki gerçek
  paftada yan yana iki plan bu yüzden birleşik kalır).
- Kısa sıralı (3–5 eleman), sıra aralığı eleman aralığının iki katını aşan ve sıraları
  eşit aralıklı olmayan ızgara, sıra kuralının yakalayamadığı durumda bölünebilir.
- Tek yapının geniş, kolonsuz bir bölgeyle ayrılmış iki bloğu yan yana çizilmiş iki plandan
  geometrik olarak ayırt edilemez. Bu yüzden bulgu “ayrık küme” der, “ayrı plan” demez.
- Yoğun bir planın yanındaki küçük, seyrek bir grup ayrı küme olarak listelenir.
- Tekrar kuralı elemanları eksik ya da fazla olan kopyayı (bir kolonu silinmiş kat planı)
  tekrar saymaz; bu bilinçli bir seçimdir (yanlış “aynı” demek, dememekten ciddidir).

## 5. Rapor alanları

`dikey_kume_denetimi`: `kumeler`, `iliskiler`, `tekrar_siniflari`, `esikte`, `kararlar`
(her boşluk için uzunluk, iki yanın tipik aralığı ve yer sayısı, oran), `olcutler`
(`bosluk_aralik_orani`, `aralik_ceyregi`, `en_az_grup`, `benzerlik_toleransi`,
`olcek_ayni_toleransi`).

Sözleşme değişikliği: kesiti ölçülemeyen eleman artık merkeziyle kümelemeye girer
(`kesiti_olculmeyen_adedi` ile sayılır); önceden dışarıda bırakılıyordu.
