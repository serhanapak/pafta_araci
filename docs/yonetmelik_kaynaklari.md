# Yönetmelik motorunun kaynakları ve kanıt düzeyleri

Tarih: 2026-12-13. Bu belge `pafta/yonetmelik_profilleri.py` içindeki her profilin ve kontrolün nereden geldiğini kaydeder.
Standart metinlerinden **alıntı yapılmaz**; madde numarası ve kısa açıklama verilir. Hiçbir sayı bellekten yazılmadı.

## Kanıt düzeyleri

| Düzey | Anlamı | Motorda |
|---|---|---|
| `BIRINCIL` | Madde ve değer yayımlanmış standarttan ya da resmî hukuk metninden okundu | Kontrol etkin |
| `IKINCIL` | Kılavuz, özet, arama alıntısı ya da lisanssız kopya | Kontrol **etkin değil** (`DESTEKLENMIYOR`) |
| `DOGRULANMADI` | Kaynak bulunamadı | Kontrol etkin değil |

Lisanssız kopyalardan okunan maddeler bilerek `IKINCIL` sayıldı: metin doğru olsa bile, lisanslı baskıyla karşılaştırılmadan üretim kontrolü olmaz.

## Türkiye — `TR-TBDY2018`

| Kontrol | Madde | Değer | Kanıt |
|---|---|---|---|
| Dikdörtgen kolon en küçük kenar | TBDY 2018 7.3.1.1 (7.7.1) | 300 mm | BIRINCIL (resmî metin; `docs/standart_kapsami.md`) |
| Dairesel kolon en küçük çap | TBDY 2018 7.3.1.1 (7.7.1) | 350 mm | BIRINCIL |

Gerekli girdi: süneklik düzeyi, `YUKSEK` ya da `SINIRLI`. 7.3.1.1 yüksek süneklik bölümündedir; 7.7.1
(Denklem 7.23'ten sonra) aynı enkesit boyutu koşullarının süneklik düzeyi sınırlı kolonlar için de geçerli
olduğunu söyler (Resmî Gazete 18.03.2018 eki, PDF s.135 ve s.155; 2026-12-14'te okundu). 7.3.1.2 / Denk.
7.23 eksenel kuvvet koşulu plan geometrisinden çıkmaz ve denetlenmez. Sonlu ve pozitif olmayan, mm'ye
çevrilirken taşan ya da kısa kenarı uzun kenarından büyük ölçü ölçü sayılmaz: sonuç `YETERSIZ_VERI`.
Perde tanımı (7.6.1.2) sınıflandırmadır, kontrol değildir.

## Genel Eurocode — `EU-EN1998-1-2004` (Ulusal Ek yok, deneysel)

| Kontrol | Madde | Değer | Kanıt | Girdiler |
|---|---|---|---|---|
| DCH birincil deprem kolonu en küçük boyut | EN 1998-1:2004 5.5.1.2.2(1)P | 250 mm | BIRINCIL (proje kaydı) | deprem hükmü, DCH, birincil eleman |
| Sünek perde gövde kalınlığı | 5.4.1.2.3(1), 5.4.1.2.4(1), 5.5.1.2.3(2) | max(150 mm, h_s/20) | **IKINCIL**: etkin değil | DCM/DCH, birincil eleman, net kat yüksekliği |

Perde gövde kontrolü etkinleşirse: gövde 150 mm altındaysa kat yüksekliği olmadan da `UYGUN_DEGIL` olur (gerekli koşul); 150 mm ve üstündeyse kat yüksekliği verilmeden `UYGUN` hiçbir zaman verilmez.
Kullanılan maddelerin hiçbiri Ulusal olarak belirlenen parametre (NDP) değildir. Hangi süneklik sınıfının kullanılabileceği (5.2.1(5)P) ise ulusal seçimdir: bu yüzden süneklik sınıfı kullanıcı girdisidir.

İkinci nesil Eurocode 8 (EN 1998-1-1:2024, EN 1998-1-2:2026) DCL/DCM/DCH yerine DC1/DC2/DC3 kullanır; 250 mm kuralının birebir karşılığı **doğrulanmadı**. Birinci nesil 30 Mart 2028'de geri çekilecek ([JRC](https://eurocodes.jrc.ec.europa.eu/second-generation-eurocodes)).

## İsveç — `SE-BFS2024-6` (deneysel, etkin kontrol yok)

**İsveç mevzuatına uygunluk iddiası yoktur.** Profil yalnız hangi hükümlerin uygulanamaz ya da desteklenmez olduğunu kaynaklarıyla söyler; hiçbir İsveç kontrolü etkin değildir.

| Bulgu | Kaynak | Kanıt |
|---|---|---|
| Taşıyıcılık kuralı BFS 2024:6; EKS (BFS 2011:10) yürürlükten kalktı; yeni kurallar 1 Temmuz 2025'ten, geçiş 30 Haziran 2026'ya kadar | [BFS 2024:6](https://rinfo.boverket.se/BFS2024-6/pdf/BFS2024-6.pdf), [Boverket: nya byggregler](https://www.boverket.se/sv/PBL-kunskapsbanken/regler-om-byggande/byggregelsystemet/nya-byggregler) | Arama alıntısı (Boverket sayfaları otomatik okumaya kapalıydı): elle doğrulanmalı |
| Eurokodlar İsveç ulusal ekleriyle kabul edilen uygunluk yolu; ulusal seçimleri artık SIS yayımlıyor | [Boverket: Eurokoder](https://www.boverket.se/sv/PBL-kunskapsbanken/regler-om-byggande/barformaga-stadga-bestandighet/allmanna-krav/eurokoder/) | Arama alıntısı |
| Karşılaştırma tablosu SS-EN 1992–1999 serilerini **SS-EN 1998 hariç** gösteriyor | [Jämförelsetabeller BFS 2024:6](https://boverket.se/globalassets/vagledningar/kunskapsbanken/nya-byggregler/jamforelsetabeller/jamforelsetabeller-bfs-2024-6.pdf) | Arama alıntısı |
| Deprem yükü İsveç koşullarında ilgili sayılmıyor; deprem tasarımı zorunluluğu yok | [SIS: SS-EN 1998 frågor och svar](https://www.sis.se/konstruktionochtillverkning/eurokoder/frgorsvar/ssen1998jordbvningsresistentakonstruktioner/), [Boverket EKS vägledning (arşiv)](https://www.boverket.se/globalassets/publikationer/dokument/2026/boverkets-konstruktionsregler-eks---vagledning-fran-pbl-kunskapsbanken.pdf) | SIS sayfası doğrudan okundu; BFS 2024:6 öncesine ait |

Sonuç: İsveç profilinde deprem hükümleri `UYGULANAMAZ`. EN 1992-1-1 geometri maddeleri (5.3.1(7), 9.5.1(1), 9.6.1(1), 12.9.1(1)) sınıflandırma ya da donatısız beton içindir ve lisanslı metinle doğrulanmadı; profil bunları `desteklenmeyen` olarak listeler. İsveç için doğrulanmış bir en küçük kolon boyutu bulunmadı.

Doğrulanmayanlar: BFS 2024:6'nın sonraki değişiklikleri, geçiş hükmünün tam metni, SS-EN 1992-1-1 İsveç ulusal ekinin içeriği, İsveç'in ikinci nesil ekleri; İsveç katman adları ve çizimde mm alışkanlığı (ilgili standartlar var: SS 32202:2011, SS-EN ISO 13567-2:2017, "CAD-lager med CoClass"; içerikleri okunmadı).

## Sınır durumu: oran tam 4

EN 1992-1-1'de oran 4 hem kolon (5.3.1(7)) hem perde (9.6.1(1)) tanımına girer; EN 1998-1 5.1.2 perdeyi 4'ten büyük oranla tanımlar. SCA'nın EN profili oran 4'ü perde saymaz (`pafta/yonetmelik.py`); bu bir sınır durumu olarak raporlanmalıdır (yol haritası).

## Yeni ülke eklerken

1. Yürürlükteki kural ve sürüm, ulusal ek, uygulanabilirlik (deprem hükmü dahil) yetkili kaynaktan.
2. Her sayı lisanslı/resmî metinden; okunamayan madde `DesteklenmeyenKonu`.
3. Profil testi: eşik, birim, girdi koşulları, `deprem_hukumleri_uygulanir`.
