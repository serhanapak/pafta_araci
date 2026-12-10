# SCA kullanıma hazırlık değerlendirmesi — 2026-12-07

> Bu belge 7 Aralık ölçümünün tarihsel kaydıdır. Güncel ek (2026-12-08): arayüz, motor ve
> kılavuz yedi dilde; lisans MIT; tam 6,0 oran politikası uygulanmış durumda. Yeni test çıktıları,
> Windows release ve açık işler [dış paylaşım hazırlığında](dis_paylasim_hazirligi_20261208.md).
> Aşağıdaki v5 süre/sayıları ve eski eksikler o günün durumunu anlatır; güncel iddia olarak okunmamalıdır.

Dal `gt/h01-olcum`. Kaynak: §25–§29 (`teknik_denetim_20261206.md`), 128 paftalık toplu koşu v5,
H01 ve P047 elle doğrulanmış GT. Paftalar yalnız kodla anılır (G…, P…, H01).

## Kısa hüküm
- **Kat planı paftasında kolon/perde tespiti için kullanılabilir. Sonuçlar mühendis denetimi ister.**
  Elle doğrulanmış iki paftada dikey eleman ve sınıf hatasızdı. Bunlardan biri farklı bir TR ofisinden.
- **Kiriş tespiti yardımcı düzeyde.** Programın kaçırdığı kiriş azdır. Önerdiği adayların bir kısmı
  insan onayı gerektirir.
- **Genel bir doğruluk iddiası henüz yapılamaz.** Ayar yapılmamış, bağımsız TR/AB holdout'u kalmadı.
  P047 düzeltmelerde kullanıldı. Yüzde vermek için en az bir yeni ofis paftası gerekir.

## Ground truth sonuçları
| Pafta | Dikey eleman | Sınıf (TBDY 2018 7.6.1.2) | Kiriş (doğru/yanlış/kaçan) | Not |
|---|---|---|---|---|
| H01 (holdout, ayarsız) | 38/38 | 38/38 | ham 53/24/1 → kullanıcı 24 FP'yi gerçek onayladı → 77/0/1 | yanlılık notu §25 |
| P047 (farklı TR ofisi) | 25/25 | 25/25 | 38/0/0 | düzeltmelerde kullanıldı, artık holdout değil |
| G09 (kapsam dışı ülke) | 25/25 | 8/25 | 46/0/17 | ayar yapılmadı |

## 128 pafta kapsamı (v5)
- **Analiz edilen:** 84. Bunların 78'i etiket ölçeği kabulüyle, 4'ü aday birimle, 2'si otomatik.
  Yaygın durum, 1/50 kağıt metresinde çizilmiş paftalar. Bunlar `--etiket-olcegi` ya da GUI onayı ister.
- **Durdurulan:** 44, hepsi kat planı olmayan paftalar (detay/kesit/donatı 31, merdiven 4, mimari 3,
  tek bloklu kalıp detayı 6). Durma doğru davranış.
- **Kaynak dosya değişimi:** 0/128 (SHA-256).
- **Dikey eleman sınıfları:** toplam 7240.
  - KOLON 5198, PERDE_ADAYI 1268.
  - SINIRDA_BELIRSIZ 392 (%5,4).
  - BELIRSIZ 382 (%5,3).
- **Süre:** dosya başına medyan 1 s, p90 22 s, en çok 681 s (tüm pafta, bölgesiz). Tepe bellek 2,6 GB.

### Belirsizlerin kaynağı (ölçüldü)
- **SINIRDA_BELIRSIZ 392:** hepsi ölçülen oranı 6,0 ±0,001 bandında olan kesitler. G06'da 188 adet.
  - Kural: TBDY 7.6.1.2 "en az altı" der, yani tam 6 perdedir.
  - Kod ise 6,0 ±0,001 bandını bilerek insana bırakıyor (`perde.py`, testlerle sabit).
  - **Kullanıcı kararı:** ölçü tam cm'ye oturuyorsa (yuvarlama ≤2e-4) oranı nominal ölçüden hesaplayıp
    tam 6'yı PERDE_ADAYI yapmak. Etkisi 392 eleman. Politika değişikliği olduğu için onaysız yapılmadı.
- **P073/P105/P106'da 45'er BELIRSIZ:** plan kesiti 60/60 ya da 40/80, aynı kodlu detay başlığı ise
  "(30/180) PERDE DETAYI". Program çelişkiyi doğru biçimde açık bırakıyor.
  Etiket kesitin içinde ama komşu perdeye ait olabilir. GT olmadan ayar yapılmadı.
- **G06'da 36 + 24 + 11 BELIRSIZ:**
  - ölçüsü doğrulanamayan kesitler;
  - oranı 3–6 arası uzun kesitler (TBDY'ye göre kolon, ama kod ek kanıt istiyor);
  - kiriş bağlantılı uzun dikdörtgenler.

## Performans (bu makine, tek koşu)
| İş | Süre |
|---|---|
| G01 tam pafta (temizle + aks) | 38,6 + 9,6 s (okuma 9,5 s) |
| G01 tek plan (masaüstü analiz) | 7,1 + 4,1 s |
| G02 tek plan (masaüstü analiz) | 17,7 + 7,0 s (önce 17,7 + 13,0) |

Bu turdaki iyileştirmeler:
- Bölge önerileri aynı belge için bir kez hesaplanıyor.
- Aks okumada her INSERT bölgeyle bir kez sınanıyor.
- Dört rapor JSON'u bayt bayt aynı kaldı (yalnız geçici yol farklı).

Kalan maliyetin yaklaşık yarısı `temizle` içindeki bölge önerileri (ilk hesap). Bunun çoğu 47
INSERT'in sınır kutusu ve 40 bin TEXT'in ölçüsünden geliyor.

## Bilinen eksikler
1. **Bağımsız holdout yok.** Başka ofisten 1–2 TR/AB kat planı gerekli; tek elle GT, yaklaşık 1 saat.
2. **Kiriş adayları:** H01'de 24 aday ilk bakışta FP sayıldı, kullanıcı gerçek kiriş olarak onayladı.
   Kiriş GT'si kullanıcı onayına dayanıyor, yanlılık riski var.
3. **Tam 6,0 oran politikası:** yukarıda; karar kullanıcıda.
4. **GUI yalnız İngilizce.** Karar kullanıcıda.
5. **`temizle` uç yakalama/silme opt-in mi olsun, ölü `isleyici.py` silinsin mi:** karar kullanıcıda.
6. **Yalnız ezdxf + ACadSharp yan süreci ile okunan DWG'ler sınandı.** Çok eski/çok yeni DWG
   sürümleri ayrıca denenmedi.

## Doğrulama komutları
- Birim/entegrasyon:
  `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q`
  → 1445 passed (~28 s; 2026-12-08). Eski sayılar `docs/teknik_denetim` içinde o günün kaydıdır.
- Gerçek pafta metamorfik: `-m gercek` → 4 passed (~5 dk).
- CI: Linux/Windows/macOS yeşil (son push).
