# Mühendislik standartları kapsamı: SCA neyi kontrol eder, neyi etmez

SCA bir **çizim okuma ve geometrik ön tarama** aracıdır. Yönetmeliğe uygunluk kararı vermez, statik hesap
yapmaz, betonarme tasarımı doğrulamaz. Aşağıdaki "destekleniyor" satırları da yalnız plan kesitindeki
geometrinin bir eşikle karşılaştırılmasıdır; sonuç "inceleme adayı" olarak raporlanır, uygunluk belgesi
değildir.

Madde numaraları yalnız resmî metinden okunmuş olanlar için verilmiştir (`pafta/yonetmelik.py`). EN 1992-1-1
metnine ulaşılamadı; ondan madde verilmez.

## Desteklenen geometrik ön taramalar

| Kontrol | TBDY 2018 (varsayılan) | EN 1998-1:2004 (deneysel) | Ne ölçülür |
|---|---|---|---|
| Perde tanımı (plan kesitinde uzun kenar / kalınlık) | 7.6.1.2: en az 6 | 5.1.2: 4'ten büyük | Kapalı kesitin ölçülen kenarları |
| Kolon en küçük kesit boyutu | 7.3.1.1: dikdörtgen 30 cm, dairesel 35 cm | 5.5.1.2.2 (DCH): 250 mm | Kapalı kesitin kısa kenarı / çapı |

Koşullar:
- Birim doğrulanmadıysa (başlık–geometri çelişkisi, yetersiz kanıt) fiziksel ön taramalar çalışmaz ya da
  "koşullu" işaretlenir.
- Kağıt ölçeği (ör. 1/50) yalnız kullanıcı onayıyla girer.
- EN 1998-1 profili Avrupa paftasıyla doğrulanmadı (doğru cevabı bilinen Avrupa paftası yok).

## Geometrik okuma (yönetmelik kontrolü değil)

- Kolon / perde adayı / sınırda adaylar: kapalı polyline, daire, çizgi döngüsü, tarama sınırı, blok sembolü.
- Kiriş adayı: paralel sınır çizgisi çiftleri; kaynak etiket (ör. `K108 30/60`) tekil eşleşirse bağlanır ve
  yazılı genişlik çizilen genişlikle karşılaştırılır (yazım hassasiyetinde).
- Akslar: kaynak çizimden okunur; kolon merkezinden tahmin edilen akslar ayrı raporlanır.

## Desteklenmeyen (kontrol EDİLMEZ)

| Konu | Neden |
|---|---|
| Donatı (boyuna, enine, sargı, bindirme, kenetlenme) | Çizimdeki donatı yazıları ve pozlar analiz edilmez |
| Beton / çelik sınıfı, malzeme dayanımı | Plan geometrisinden çıkmaz |
| Eksenel yük, kesme, moment, göreli kat ötelemesi, düzensizlikler | Yük ve analiz modeli yok |
| Kat yüksekliğine bağlı koşullar (ör. EN 1998-1 5.4.1.2.2, 5.4.1.2.3) | Plan paftasında kat yüksekliği yok |
| Kiriş kesit koşulları (en küçük genişlik, yükseklik oranları) | Kiriş yüksekliği yalnız etiketten okunur, doğrulanmaz |
| Döşeme kalınlığı, nervür aralığı, sehim | Hesaplanmaz |
| Temel, merdiven, perde uç bölgesi detayları | Kapsam dışı |
| Yangın, pas payı, dayanıklılık | Kapsam dışı |
| Ulusal Ekler (NA) | Kullanılan iki EN 1998-1 maddesi Ulusal olarak belirlenen parametre değil |
| Türkiye ve Avrupa dışı paftalar | Hedef kapsam dışı; ayar yapılmadı |

## Doğruluk hakkında

Yazılım testlerinin sayısı doğruluk göstergesi değildir. Doğruluk yalnız doğru cevabı elle doğrulanmış
paftalarda ölçülür (`docs/teknik_denetim_20261206.md` §25–§28, `docs/ground_truth_rehberi.md`). Kiriş
doğruluğu tek paftada ve kullanıcı onayıyla ölçülmüştür; genelleştirilemez.
