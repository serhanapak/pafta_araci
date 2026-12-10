# İlk gerçek Windows denemesi — 2026-12-08

Kaynak: proje sahibinin başka bir Windows bilgisayarındaki denemeyi aktarması.
Sürüm: ilk Windows test release'i `v0.2.0-windows-rc.1`. Bu kayıt otomatik CI sonucundan ayrıdır.

## Kullanıcı tarafından bildirilenler

- Windows güvenlik uyarısı gösterdi; kullanıcı devam etmeyi seçti. Uyarının tam metni yok:
  imzasız/itibar uyarısı mı, belirli bir tehdit tespiti mi olduğu henüz doğrulanmadı.
- Arayüz ve sentetik demo paftaları açıldı.
- Gerçek statik çizimler ilk denemelerde açılmadı; 2–3 denemeden sonra açıldı.
  Bu durum açık hata olarak tutuluyor; başarılı son deneme ilk başarısızlıkları kapatmaz.
- Açılan gerçek çizimde `Hide all` gibi görünürlük işlemleri çalıştı.
- Analiz yapılmadı; Windows'ta gerçek pafta analizinin veya sayılarının doğrulandığı söylenemez.
- Kullanıcı, çökme günlüğüne kayıt düşmediğini bildirdi. Hangi günlük dosyasının incelendiği ve
  başarısız açılışlarda sürecin kapanıp kapanmadığı rapordan doğrulanacak.

## Sınırlar ve sonraki adım

`cokme.log` faulthandler ile sert çökmeleri kaydeder; boş olması yakalanmış dosya-açılış hatalarını,
durmuş iş parçacığını veya arayüzde bir beklemeyi dışlamaz. Yakalanmayan Python istisnaları ayrı
`hatalar.log` dosyasına yazılır; işçi tarafından yakalanan hata bu iki dosyada görünmeyebilir.

Arkadaşın bilgisayarında Codex ile test başlatıldığı, raporun paylaşılacağı bildirildi.
Rapor gelmeden bu davranışa özel geometri/birim/tolerans veya DWG okuyucu değişikliği yapılmadı.
İncelemede aynı dosya ve ayarlarla ilk açılış/tekrar açılış, hata iletisi, işlem durumu ve DXF/DWG
ayrımı kullanılmalı. Paylaşılan raporda gerçek pafta/müşteri adı, yol veya çizim görüntüsü bulunmamalı.
