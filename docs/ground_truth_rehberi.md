# Ground truth işaretleme rehberi

Amaç: SCA'nın gerçek bir kat planında kaç elemanı doğru bulduğunu, kaçını
kaçırdığını (FN) ve kaçını yanlış bulduğunu (FP) ölçmek. Ground truth olmadan
doğruluk yüzdesi verilmez.

## Kurallar
1. **SCA çıktısına bakmadan** işaretle. Önce sonuca bakarsan, kendi kararın
   algoritmanın kararına benzer ve ölçüm anlamsızlaşır.
2. Özgün dosyada değil, **kopyasında** çalış (ör. `H01_gt.dwg`).
3. Bir dosyada **tek bir kat planı** işaretle (bir `GT_BOLGE`). Kesit ve detayları
   bölgenin dışında bırak.
4. Emin olmadığın elemanı işaretleme; adını `GT_NOT.txt` dosyasına yaz.

## Adımlar (AutoCAD)
1. `APPLOAD` → `tools/gt_isaretle.lsp`.
2. `GTR` → planın çevresine dikdörtgen (bölgeye kesit/detay girmesin).
3. `GTK` → her kolonun merkezine tıkla (OSNAP: Geometric Center veya iki köşe orta noktası). Enter ile bitir.
4. `GTP` → her perdenin merkezine tıkla.
5. `GTB` → her kirişi bir eksen çizgisiyle işaretle: mesnetten mesnede, kiriş ortasından.
   Sürekli kirişi her açıklıkta ayrı çiz.
6. Kaydet. Süre: orta büyüklükte bir plan için yaklaşık 30–60 dakika.

## Ölçüm
```
.venv/bin/python tools/benchmark.py test_verileri/holdout/H01_gt.dwg \
    --birim cm --kolon <KOLON_KATMANI> --kiris <KIRIS_KATMANI> [--perde ...] --json sonuc.json
```
Katman adlarını paftadan sen söyle (rol seçimi insan kararıdır). Çıktı: GT/tespit/TP/FP/FN,
precision, recall, F1, merkez hatası (cm), süre ve bellek. FP/FN listesindeki handle'ları
AutoCAD'de `SELECT` ile bulup nedenini inceleyebilirsin.

## Eşleştirme ölçütleri
- Dikey eleman: GT noktası SCA kaynak konturunun içinde (kontur yoksa SCA merkezine en çok max(kısa kenarın yarısı, 15 cm) uzaklıkta).
- Kiriş: açı ≤ 5°, eksen kayması ≤ max(kiriş genişliği, 30 cm), örtüşme ≥ kısa eksenin %50'si.
- Bire bir eşleştirme, protokol 2 (2026-12-13): önce en çok eşleşen çift, sonra en küçük toplam mesafe, eşitlikte çizim kimliği. Eski açgözlü eşleştirmenin (protokol 1) sonuçları protokol 2 ile aynı havuzda toplanmaz. Sınıf (kolon/perde) doğruluğu eşleşenler içinde ayrıca raporlanır.
