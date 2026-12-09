# Demo kat kalıp planları (doğru cevabı bilinen, üretilmiş)

`uret.py` dört ofis alışkanlığıyla birer kat kalıp planı üretir; `gt.json` doğru sayıları tutar.
Paftalar üretildiği için bunlar **doğruluk ölçümü değildir**: temiz ve tutarlı çizimde programın ne
yaptığını gösterir, demo ve regresyon testi içindir (`testler/test_demo_paftalar.py`).

| Kod | Birim | Kolon / kiriş / perde katmanı | Etiket örneği |
|---|---|---|---|
| TR | cm | KOLON / KIRIS / PERDE | S1 40/40, K101 30/60, P1 25/300 |
| IT | cm | PILASTRI / TRAVI / SETTI | P1 40x40, T101 30x60 |
| ES | m | PILARES / VIGAS / MUROS-HA | P1 40x40, V-101 30x60 |
| SV | mm | PELARE / BALK / K-BETONGVAGG | P1 400x400, B101 300x600 |

Sonuç (2026-12-08, otomatik birim, tek plan onayı; TR: TBDY 2018, diğerleri: EN 1998-1):

| Kod | Kolon (GT 18) | Perde adayı (GT 2) | Kiriş (GT 31) |
|---|---|---|---|
| TR | 18 | 2 | 31 |
| IT | 18 | 2 | 31 |
| ES | 18 | 2 | 31 |
| SV | 18 | 2 | 31 |

2026-12-08 yeniden çalıştırma: dört demoda da 18 kolon, 2 `PERDE_ADAYI`, 31 güvenilir kiriş;
kaynak SHA-256 değişmedi. ES/SV beton perde katmanları yalnız deneysel EN profilinde tanınır;
genel `MURO`/`VÄGG` sözcükleri mimari duvar da olabildiği için yeterli sayılmaz.
Bu sonuç gerçek Avrupa paftalarında doğruluk kanıtı değildir. Çalıştırma: `python ornek_pafta/demo/uret.py` sonra `python ornek_pafta/demo/kos.py`.
