# Tutarlılık bulgularının bağımsız incelenmesi

Bu protokol dört denetimin (düşey kontur örtüşmesi, çizim kümeleri, kesit etiketi, kiriş
ucu–perde teması) gerçek paftada bağımsız bir mühendis tarafından incelenmesi içindir.
Araç: `tools/bulgu_inceleme_formu.py`. Programın ürettiği hiçbir sayı bu inceleme
yapılmadan doğruluk ölçüsü olarak yazılmaz.

## Kim inceler

Paftayı çizmemiş ve programın geliştirilmesinde yer almamış inşaat mühendisi. İki
inceleyen varsa birbirinin formunu görmeden doldurur.

## Sıra (sıra önemlidir)

| Adım | Ne yapılır | Neden |
|---|---|---|
| 1 | İnceleyen paftayı CAD programında açar; program çıktısını GÖRMEDEN kendi listesini yazar: üst üste çizilmiş düşey elemanlar, paftadaki ayrı çizimler (plan, detay, kopya), etiketi kesitiyle uyuşmayan elemanlar, perdeye saplanan kirişler. | Programın kaçırdıkları yalnız bu listeden bulunabilir. |
| 2 | Liste tarih ve adla kaydedilir, sonradan değiştirilmez. | Körlüğün kanıtı. |
| 3 | `python -m tools.bulgu_inceleme_formu form rapor.json form.csv` | Programın bildirdiği her kalem bir satır olur. |
| 4 | İnceleyen her satır için `karar` sütununa DOGRU, YANLIS ya da BELIRSIZ yazar; `handlelar` ve `bakilacak_yer` sütunları elemanı bulmak içindir. | Bildirilenlerin kaçı doğru. |
| 5 | `python -m tools.bulgu_inceleme_formu puanla form.csv [form2.csv]` | Tür başına sayılar; iki form varsa uyuşma. |
| 6 | 1. adımdaki listede olup formda olmayan kalemler “kaçan” olarak ayrıca sayılır. | Kaçırma sayısı. |

## Kararların anlamı

| Tür | DOGRU ne demek |
|---|---|
| ORTUSME | Bu konturlar aynı elemanın birden çok çizimidir ya da bir çizim hatasıdır. Bilinçli çizim (ör. iki dikdörtgenle çizilmiş L perde) ise YANLIS ve açıklama. |
| KUME_TEKRARI | Bu kümeler gerçekten aynı düzenin kopyalarıdır (başka kat planı, aplikasyon, anahtar plan). |
| KUME_AYRIMI | Boşluğun iki yanı gerçekten ayrı çizimlerdir. Tek yapının iki bloğu ise YANLIS. |
| ETIKET | Etiket bu elemana aittir VE yazılan kesit çizilenle uyuşmuyor. Etiket başka elemana aitse YANLIS. |
| KIRIS_PERDE | Kirişin ekseni gerçekten bu perde konturunda bitiyor. Mesnet olup olmadığı SORULMAZ. |

## Raporlama

- Yüzde yazılmaz; sayılar yazılır: bildirilen, doğrulanan, reddedilen, belirsiz, kaçan.
- Boş bırakılan satır varsa sonuç “tamamlanmadı” diye raporlanır.
- İnceleyenin adı, mesleki unvanı, tarihi ve incelediği paftanın SHA-256 değeri yazılır.
- Form ve liste paftanın kendisi kadar özeldir; depoya konmaz.

## Sınırlar

Form yalnız programın bildirdiklerini listeler. İnceleme, programın geometri ölçümlerini
(örtüşme derinliği, benzerlik sapması) değil, bildirimin mühendislik anlamını sınar.
