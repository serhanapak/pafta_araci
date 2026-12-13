# Kullanım izni alınmış paftalar için veri seti protokolü

Bu protokol, başka ofislerin ya da kişilerin SCA'nın doğruluk ölçümüne
pafta vermesini düzenler. Amaç: izin, gizlilik ve ölçüm bağımsızlığını
yazılı ve denetlenebilir kılmak. Bu belge hukuki danışmanlık değildir; kurumun
kendi hukuk/veri koruma birimi son sözü söyler (AB'de GDPR, Türkiye'de KVKK).

## 1. İzin

- Paftanın **hak sahibinden** (proje sahibi/işveren ya da yetkili ofis) yazılı
  izin alınır. İzin şunları açıkça söyler: amaç (SCA'nın geometrik envanter
  doğruluğunun ölçülmesi), saklama yeri, saklama süresi, kimlerin erişeceği,
  sonuçların hangi biçimde (yalnız anonim sayılar) yayımlanacağı, iznin geri
  alınabileceği.
- İzin metninin kendisi depoya girmez; özel klasörde, pafta kodu ile eşlenmiş
  olarak saklanır.
- İzin “yayımlama” içermiyorsa pafta ve GT dosyası hiçbir zaman Git'e,
  bulut paylaşımına ya da e-postaya konmaz.

## 2. Anonimleştirme

- Paftaya anonim kod (`B001`), ofise (`O1`), işaretleyene (`M1`) ve projeye
  (`aile`, ör. `A1`) kod verilir. Kod gerçek addan türetilmez (baş harf de
  olmaz). Kod–ad eşlemesi yalnız özel klasörde durur.
- Dosya ve klasör adları kod içermez, kod da onları içermez; `tools/benchmark_toplu`
  bunu bütün manifest için denetler (bkz. `docs/dogruluk_benchmark_protokolu.md`).
- Antet, kaşe, imza, parsel/ada, adres, kişi adı gibi bilgiler GT kopyasında
  bulunabilir; çıktıya yazılmaz, ama GT kopyasının kendisi özel veri sayılır.

## 3. Ayrım: holdout ve geliştirme

- Gelen her pafta, motor değiştirilirken bakılıp bakılmadığına göre `holdout`
  ya da `gelistirme` olarak manifestte işaretlenir. Bir kez geliştirmede
  bakılan pafta bir daha holdout olmaz.
- Aynı projeden gelen paftalar aynı `aile` kodunu alır ve tek gruba girer.

## 4. Referans (GT) hazırlama

- `docs/dogrulama/benchmark_guide_en.md` ve `docs/ground_truth_rehberi.md`.
- İşaretleyen kişi SCA çıktısına **bakmadan** işaretler. İkinci kişi denetimi
  önerilir; anlaşmazlık `inceleme_bekliyor` olarak kalır.

## 5. Saklama ve silme

- Dosyalar şifreli diskte, depo dışında tutulur. Yedek alınacaksa aynı koşul.
- İzin süresi bittiğinde ya da geri alındığında pafta, GT kopyası ve türev
  çizimler silinir; yalnız anonim sayılar (ve izin buna izin veriyorsa) kalır.
  Silme tarihi özel kayıtta tutulur.

## 6. Yayımlama

- Yayımlanan: anonim kodlar, sayılar, metrikler, cm değerleri, çizim
  tanıtıcıları (handle), protokol sürümü.
- Yayımlanmayan: dosya, ekran görüntüsü, koordinat, serbest metin not, kişi.
- Her yayında bir insan çıktıyı okur; araç denetimi tek başına yeterli sayılmaz.
- Doğruluk yalnız holdout paftalardan ve “bu paftalarda ölçülen” diye
  söylenir; başka ofislere genellenmez.
