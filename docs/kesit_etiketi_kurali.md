# Kesit etiketi ile çizilen kesitin karşılaştırılması

Kaynak: `pafta/tutarlilik.py` (bölüm 2), `pafta/kat.py::_tutarlilik_denetimi`.
Testler: `testler/test_kesit_etiketi_kanit.py`, `testler/test_tutarlilik.py`,
`testler/test_blok_ici_etiket_siniri.py`. Mutasyon girdileri: T05–T09, T20–T26, L01–L04.

Bu denetim geometriyi değiştirmez, eleman silmez, sınıf değiştirmez.

## 1. Sorun

Hangi etiketin hangi elemana ait olduğu yalnız konumdan bilinir ve konum zayıf kanıttır:
tespit edilmemiş bir elemanın (açık çizgilerle çizilmiş perde) etiketi, tespit edilmiş
komşu kolonun yanında tıpkı o kolonun etiketi gibi durur.

Önceki kural bunu tek bir pafta geneli oranla çözüyordu: etiketlerin en az %80'i ortak bir
çarpanda uyuşuyorsa ve uyuşmayanlar en çok %20 ise elemanlar adlandırılıyordu. Astra'nın
gösterdiği gibi bu, gerçek uyuşmazlıkları bastırıyordu: 5 etikette 1 yanlış bildirilmiyor,
6'da bildiriliyor; 10'da 2 bildiriliyor, 3 bildirilmiyordu. Bir uyuşmazlık eklemek,
öncekilerin bildirimini kaldırabiliyordu.

## 2. Kural

1. **Eşleştirme.** Etiket ile eleman karşılıklı en yakın olmalı, uzaklık elemanın uzun
   kenarının 1,5 katını aşmamalı, iki yanda da ikinci aday en az 1,5 kat uzakta olmalı.
   Etiketin en yakın elemanı aranırken kesiti karşılaştırılamayan elemanlar da (daire,
   çokgen, ölçüsü doğrulanmamış kontur) adaydır: etiket onlara daha yakınsa komşu
   dikdörtgene bağlanmaz.
2. **Sınıf.** Perde kodlu etiket (P…, W, SW) kolon sınıflı elemanla, kolon kodlu etiket
   perde sınıflı elemanla karşılaştırılmaz.
3. **Çizimin ölçekleri.** Kenar oranı tutan çiftlerin çarpanı (etiket cm / çizim birimi)
   hesaplanır. En az 3 etiketin paylaştığı her çarpan çizimin bir ölçeğidir (plan ve
   büyütülmüş detay ayrı birer ölçektir). Fiziksel ölçek güvenilirse seçili birim (cm ve mm
   yazımı) de ölçektir.
4. **Uyum.** Etiket, iki kenarı da bu ölçeklerden birinde çizilen kenarlara eşitse
   uyumludur (yarım santimetre yuvarlama ya da %2).
5. **Aile.** Aile, kodun harf kısmıdır (S, SZ, PB…). En az 3 etiketi uyumlu olan aile,
   etiketlerinin anlattıkları elemanların yanında durduğunu göstermiştir. O ailenin her
   uyuşmazlığı, kaç tane olursa olsun, elemanıyla bildirilir
   (`KESIT_ETIKETI_UYUSMUYOR`, UYARI).
6. Hiç (ya da üçten az) uyumlu etiketi olan ailenin uyuşmazlıkları sayılır ve tek bir
   bilgi satırıyla verilir (`KESIT_ETIKETI_DOGRULANAMADI`, BİLGİ): eleman adlandırılmaz,
   “etiketlerin ait olduğu elemanlar tespit edilmemiş olabilir” denir.
7. Kenar oranı tutan ama karşılaştırılacak ölçek bulunmayan çift ne uyum ne uyuşmazlıktır.

Pay şartı yoktur. Sonuç tekdüzedir: çizime bir uyuşmazlık eklemek, onsuz var olan bir
bildirimi kaldırmaz (test: on etikette 0…7 yanlış).

### Bildirimin türü ve güveni

| Alan | Değer | Anlam |
|---|---|---|
| `tur` | `KENAR_ORANI` | Yazılan oran çizilen oran olamaz; ölçekten bağımsızdır. |
| | `OLCU` | Biçim aynı, büyüklük farklı: kesit uyumlu etiketlere göre k kat çizilmiş (büyütülmüş detay olabilir; ileti bunu söyler). |
| `guven` | `YUKSEK` | Yazılan kenarlardan biri çizilen kenara eşit: etiketi bu elemana konumdan bağımsız bağlayan kanıt. |
| | `ORTA` | Yalnız aile kanıtı. |
| `gerekce` | `AILE_UYUMLU:u/n`, `BIR_KENAR_UYUMLU` | Kararın dayanakları. |

Tek kenar eşitliği tek başına adlandırmaya yetmez: 25 cm hem yaygın perde kalınlığı hem
yaygın kolon genişliğidir.

### Etiketin okunması

Kod numarası ile ilk ölçü arasında boşluk ya da parantez aranır. Önceden `CMK 120/250`
yazısı “CMK1 elemanı, 20/250 kesit” diye okunuyordu (366 analiz yolunun girdilerinde 242 yazı).

## 3. Gerçek pafta girdilerinde eski ↔ yeni (doğruluk ölçümü DEĞİLDİR)

128 paftanın 366 analiz yolunda yakalanan girdilerle, bağımsız referans olmadan:

| | Eski | Yeni |
|---|---|---|
| Eşleşen çift | 2.353 | 2.259 |
| Adlandırılan uyuşmazlık | 10 (6 rapor) | 12 (7 rapor) |
| Adlandırılmayan aday | 613 (110 rapor) | 546 (106 rapor) |

- Yeni adlandırılan 6 kayıt iki paftadadır (ailede 7/10 ve 6/9 uyum; eski kuralda %80'in
  altında kaldığı için gizliydi). Altısında da yazılan kısa kenar çizilene eşit, uzun kenar
  farklıdır (`YUKSEK`).
- Artık adlandırılmayan 4 kayıt tek paftadadır: dört etiket de aynı çarpanda (iki kat
  büyük çizim) uyuşur; kural bunu çizimin ikinci ölçeği sayar.
- 44 paftalık eski yanlış alarm (PB… kodlu perde etiketlerinin komşu kolona bağlanması)
  geri gelmedi: bu aile hiçbir paftada uyum göstermez, bu yüzden UYARI üretmez; BİLGİ
  satırında sayılır.

Hangi bildirimin gerçek çizim hatası, hangisinin eksik tespit edilmiş eleman olduğu bu
verilerle söylenemez; bunu yalnız çizimi bilen mühendis söyler.

## 4. Sınırlar

- Yalnız model uzayındaki TEXT/MTEXT okunur. Blok içindeki etiketler kesit denetimine ve
  etiketten ölçek önerisine girmez (proje sahibinin kararı). Bu sınır artık sessiz değil:
  birim durmasında blok içi etiket sayısı ve desteklenmediği söylenir
  (`blok_ici_etiket_adedi`; her yerleşim, dizi hücresi ve iç içe blok sayılır).
- Kılavuz çizgisi (LEADER) kanıt olarak kullanılmaz: 366 raporun 18'inde kılavuz çizgisi
  var; etkisi ölçülmedi.
- Üçten az uyumlu etiketi olan çizimde hiçbir eleman adlandırılmaz.
- Üç yanlış etiket aynı yanlış çarpanı paylaşırsa “çizimin ölçeği” sayılır.
- Yalnız ölçüsü kesin dikdörtgenler karşılaştırılır.
- Etiket metninin eleman içinde durması kanıt sayılmaz: gerçek girdilerde içeride duran 8
  etiketin tamamı perde kodludur ve kesitle uyuşmaz.
