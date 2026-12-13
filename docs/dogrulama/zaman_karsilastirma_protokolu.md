# Elle inceleme ile SCA zaman karşılaştırması — protokol

Amaç: bir mühendisin bir kat planındaki kolon/perde/kiriş envanterini elle
çıkarıp denetlemesi ile aynı işi SCA'nın yardımıyla yapması arasındaki süre
farkını **ölçmek**. Tahmin ya da üreticinin iddiası yazılmaz; yalnız ölçülen
dakikalar ve koşulları raporlanır.

## Kurallar

1. **Aynı kişi aynı paftayı iki kez yapmaz** (ikinci tur öğrenmeden hızlanır).
   Ya iki farklı kişi (biri elle, biri SCA ile), ya da aynı kişi iki farklı
   ama benzer büyüklükte pafta kullanır; hangisinin önce yapılacağı yazı-tura
   ile seçilir.
2. Kapsam yazılı olarak sabitlenir: “tek kat planı; kolon, perde, kiriş
   envanteri; her kalemde kesit ölçüsü ve etiket; listedeki şüpheli kalemlerin
   işaretlenmesi”. Statik hesap, donatı ya da yönetmelik kontrolü kapsam dışıdır.
3. Süre kronometreyle tutulur; ara verilirse durdurulur.
4. SCA turunun süresine **dosyayı açma, birim/bölge seçme, analiz, sonuçların
   tamamını gözden geçirme ve yanlışları düzeltme** dahildir. Yalnız analiz
   süresi yazmak yanıltıcıdır.
5. Her iki turun sonunda envanter, bağımsız referansla (insan işaretli GT,
   `docs/dogrulama/benchmark_guide_en.md`) karşılaştırılır; daha hızlı ama
   daha çok hatalı sonuç “kazanç” sayılmaz.

## Kayıt tablosu

| Alan | Değer |
|---|---|
| Pafta kodu / ofis kodu / aile kodu | |
| Pafta büyüklüğü (kolon / perde / kiriş sayısı, referansa göre) | |
| Kişi kodu, deneyim (yıl) | |
| Tur (elle / SCA), sıra (1. / 2.) | |
| Süre (dakika) | |
| Bulunan / kaçırılan / fazladan kalem (referansa göre) | |
| SCA'nın durduğu ya da belirsiz bıraktığı kalem sayısı | |
| Donanım ve işletim sistemi (SCA turu) | |
| Not (kesinti, yazılım sorunu) | |

## Raporlama

- Her pafta ayrı satırdır; ortalama ancak en az 5 pafta ve 3 kişiden sonra,
  dağılımla (en küçük, ortanca, en büyük) verilir.
- Holdout olmayan (geliştirmede bakılmış) pafta ayrı listelenir.
- Sonuç “bu koşullarda ölçülen süre” diye yazılır; genel verim iddiasına
  dönüştürülmez.
