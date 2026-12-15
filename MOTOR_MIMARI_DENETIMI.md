# SCA motor mimari denetimi (Beta 3, 2026-12-15)

Denetlenen kod: dal `duzeltme/beta3-motor`, uç `3da14b0` (motor kodu `c4e68ab` ile aynı; sonraki commit'ler yalnız arayüz metni). Salt okuma denetimi; kod değiştirilmedi. Gerçek pafta koşturulmadı; süreler `docs/teknik_denetim_20261206.md` içindeki önceki ölçümlerden (bölüm numarasıyla) ve demo paftasında bir cProfile koşusundan gelir.

Bu rapordaki "büyük değişiklik" maddelerinin hiçbiri uygulanmadı; sahip onayı bekler.

## 1. Veri akışı

1. `KatPaftasi.__init__` (`pafta/kat.py:1576`)
   - okuma: DWG → `acadsharp_belge_hazirla`, ardından `dxf_oku_ayiklayarak` (ön filtre);
   - görünmez nesne ayırma, katman tanıma (`_katman_tani`, 3 çağrı: 1740/1750/1773);
   - bölge belgesi ve blok düzleştirme (`bolge.bolge_belgesi_olustur`, 1764);
   - birim kararı (`birim_tahmin`); durma yolunda etiket ölçeği, küme önerileri, kiriş katmanı önerisi;
   - `Ayar.olustur` (1947).
2. `temizle` → `_temizle` (3064/3068)
   - kolon katmanı oylaması → `kolonlari_isle` (3128);
   - perde şeritleri (`acik_perde_seritleri` 3 çağrı: 3194/3217/3262);
   - `kirisleri_isle` (3224; çift bulma, etiket eşleme, bağlam sınıflandırma);
   - `perdeleri_isle` (3322), `_dikey_siniflandir` (3435, ~440 satır);
   - tarama/taşıyıcı kanıtı (3450), kolon–kiriş ağı (3455), tutarlılık (3480), TBDY ön kontrolü (3488);
   - hata çizimi (3495), bölge profili (3521), güvenli kayıt (3539; yazılan dosya yeniden okunarak doğrulanır).
3. Aks yolu `_aks_uret` (3549) kolonları yeniden hesaplar (3571) ve bölge profilini en çok iki kez daha kurar.

## 2. Modüller

| Modül | Satır | Not |
|---|---:|---|
| `kiris.py` | 5.729 | çift bulma + etiket + bağlam tek dosyada |
| `kat.py` | 3.796 | 21 iç modüle bağlı; okuma, birim, bölge, sınıflandırma, rapor ve kayıt tek sınıfta |
| `perde.py` | 2.464 | |
| `kiris_eslestirme.py` | 2.303 | |
| `profil.py` | 2.183 | bölge profili |
| `aks.py` | 2.090 | |
| `kolon.py` | 2.088 | |

- Toplam `pafta/` yaklaşık 43.200 satır; bunun yaklaşık 6.000 satırı altı dil dosyası.
- İçe aktarma döngüsü yok. Ters bağımlılık var: `birim → kolon` (birim katmanı eleman motoruna bağlı).

## 3. Algoritmalar, karmaşıklık, uzamsal dizin

**Izgara/dizin kullanan yerler:** `kiris_eslestirme`, `kiris`, `kolon`, `perde` (§63'te dört karesel arama dizine alındı), `kiris_ag` (ızgara üzerinde BFS), `etiket_olcek`, `katman_geometri`.

**Kanıtlı kalan karesel döngü:** `kiris.py:1327` (`for ci, candidate in enumerate(candidates)`) içinde `kiris.py:1488` (`for li, label in enumerate(labels)`) dönüyor.
- Her aday için her etiket geziliyor; yalnız katman süzgeci var, uzamsal ön eleme yok.
- Maliyet aday × etiket.
- G02'de 2,6 s (§76); demo paftada fonksiyonun birikimli süresi 2,01 s.

**Doğrulanmamış eski adaylar:** §42'de karesel diye listelenen `_ayrik_kesit_notu_adaylarini_bagla` ve `section_labels_for_support` hâlâ karesel mi, ölçülmedi.

## 4. Tolerans sistemi

- Ölçeğe bağlı eşikler `birim.Ayar` üzerinden dağıtılıyor; bu doğru yaklaşım.
- **Düzeltme (ajan raporuna göre):** `pafta/ortak.py` içindeki `TOL_UC=1.0`, `TOL_AKS=5.0`, `TOL_EKSEN=10.0`, `KIRIS_EN_MIN/MAX` mutlak sabitleri motor modüllerince içe aktarılmıyor (grep: 0 kullanım). `aks.py` yalnız çıktı çizimi sabitlerini (balon yarıçapı, yazı yüksekliği) alıyor. Bunlar tespiti etkilemez, ama ölü sabit olarak kafa karıştırır.
- **Kopya sabitler:** `kiris_etiket._ARALIK_TOLERANSI = 0.03` ile `perde_etiket._TOLERANS = 0.03` aynı değer; `MIN_PAY = 0.6` iki dosyada ayrı tanımlı.
- **Kopuk göreli toleranslar** (her biri ayrı modülde):

  | Sabit | Değer |
  |---|---|
  | `geometri.DIKDORTGEN_BAGIL_TOLERANSI` | 2e-4 |
  | `geometri.ESIK_BAGIL_TOLERANSI` | 1e-3 |
  | `perde._AYNI_GEOMETRI_ARAMA_PAYI` | 4e-9 |
  | `kiris_eslestirme._ORTUSME_GORELI_PAY` | 1e-12 |
  | `etiket_olcek._ORAN_TOLERANSI` | 0.02 |

  `docs/esik_haritasi.md` haritası var; kodda tek bir kaynak yok.

## 5. Tekrarlanan iş ve önbellek

**`onbellek.py` kapsadıkları:** yazı tablosu, düşey görünüş bölgeleri, kiriş eşleştirme, profil, dönüşüm.

**Kapsanmayan tekrarlar:**

| Tekrar | Konum / not |
|---|---|
| `_katman_tani` ×3 | `kat.py:1740/1750/1773` |
| `plan_bolgelerini_bul` ≥4 çağrı | önbellek durumu doğrulanmadı |
| `acik_perde_seritleri` ×3 | farklı katman parametreleriyle |
| `kolonlari_isle` aks yolunda yeniden | `kat.py:3571` |
| Kayıt sonrası ikinci `readfile` | G02'de 10,3–10,5 s, yaklaşık %14 (§78) |
| Etiket eşlemede modelspace'in yeniden taranması | `kiris.py:1277` |
| Yazı tipi yüklemesi | `ezdxf.fonts.make_font` → TTF okuma 1,7 s; demo paftada toplam sürenin yaklaşık %45'i. `bbox.extents` (`kat.py:1499`) ve `text2path` (`kiris.py:570/638`) tetikliyor |

## 6. Bellek

- Analiz boyunca bellekte tutulanlar:
  - kaynak belge;
  - düzleştirilmiş bölge belgesi (G02'de yaklaşık 680 bin nesne kopyası);
  - açılmış blok çocukları;
  - tutamaç eşlemeleri;
  - kiriş adaylarının bileşen listeleri.
- G02 ilk analiz tepesi 995 MB (§94).
- Demo paftada tracemalloc tepesi 119 MB; büyük kısmı yazı tipi tabloları.

## 7. Tek kat standardının sadeleştirebileceği yerler

| İşlev | Bilinen maliyet | Öneri | Risk |
|---|---|---|---|
| Küme ölçek önerileri (`etiket_olcek.kume_olcek_onerileri`, `cizim_kume`) | yalnız birim durma yolunda | tek planda atlanabilir | Düşük; yalnız durma ekranındaki "bölge öner" listesi kaybolur |
| Tutarlılık denetiminin "ayrı çizilmiş kat planları" iletisi | ölçülmedi | uyarıya indir | Düşük |
| Bölge profili ve bölge önerileri (`profil.build_region_profile`) | G02/P073/G06'da 9,4–10,1 s (yaklaşık %13); öneriler 4,7–6,1 s | tek planda önerileri atla | Rapor alanı değişir; §79'daki "tam regresyonda açık" kararıyla çelişir. **Onay gerekir** |
| Düşey görünüş/kesit bağlamı (`kiris._dusey_gorunus_bolgelerini_topla`) | %8–12 | kapatma, ancak ölçüm sonrası | WBLOCK'a sızan bir kesit yanlış güvenilir kiriş üretir (§74'te G01 157 → 115). **Onay ve tek plan referansında ölçüm gerekir** |
| Plan bulucu ve pafta türü ipucu | ölçülmedi | tek kapsam denetimine indir | Tamamen silinirse kapsam dışı girdi sessiz kalır. Sahip yeni algoritma istemiyor; mevcut uyarı yolu korunmalı |
| Bölge belgesi kopyası ("tüm çizim" durumunda yerinde düzleştirme) | 8,8–12,9 s ve yüzlerce MB | ayrı dalda deneme | En yüksek risk: kaynak eşlemesi, kırpma, GUI'nin paylaştığı belge (§88–§89'daki hata sınıfları). **Büyük değişiklik** |

**Genel risk:** 128 paftalık regresyonun çoğu karma pafta. Bu sadeleştirmelerin etkisi ancak WBLOCK ile çıkarılmış tek plan referans kümesinde doğru ölçülür.

## 8. Ölçülen profil (demo paftası, temsil edici değil)

Koşu: `demo_TR.dxf` (35 KB), cProfile altında 3,88 s.

| Kalem | Süre |
|---|---|
| `kirisleri_isle` | 2,33 s |
| `_kaynak_etiket_eslesmeleri` | 2,01 s (kendi süresi 0,39 s) |
| Yazı tipi yükleme | 1,70 s |
| `_text_kontrol_zarfi_wcs` | 1,00 s |
| `_tum_cizim_bolgesi` (`bbox.extents`) | 0,91 s |

Küçük planda sabit yazı tipi maliyeti baskın; büyük planda ölçeklenen kalem etiket eşleme.

## 9. Önerilen değişiklikler

**Küçük ve davranış korumalı** (onaysız yapılabilir; eski/yeni rapor eşitliğiyle ölçülür):
1. Kiriş etiket eşlemesine uzamsal ön eleme (`kiris.py:1327/1488`). Sıralama ve eşit sonuçta seçilen kayıt korunmalı; 11 paftada rapor SHA eşitliği ölçülmeli.
2. Yazı tipi yüklemesinin süreç başına bir kez yapılması veya önden yüklenmesi. Glif zarfı kanıtı değişmez.
3. Tekrarlı çağrıların birleştirilmesi: `_katman_tani` ×3, `plan_bolgelerini_bul` çağrıları, aks yolunda `kolonlari_isle`.
4. Ölü `ortak.TOL_*` sabitlerinin ve kopya tolerans sabitlerinin tek kaynağa taşınması (değerler aynı kalır).

**Sahip onayı gerektiren:**

5. Kayıt doğrulamasında ikinci `readfile` yerine hafif doğrulama (%14). Sahip daha önce "çıktı doğrulamasına dokunma" dedi.
6. Beta 3 "tek plan hızlı yolu": bölge önerileri ve küme önerileri atlanır (%10–20).
7. Düşey görünüş/kesit bağlam kuralının tek planda uyarıya indirilmesi (%8–12).
8. `kat.py` ve `kiris.py`'nin aşamalara bölünmesi; `birim → kolon` ters bağımlılığının kaldırılması. Hız kazancı yok; bakım kazancı var. Altın kayıt eşitliği zorunlu.
9. "Tüm çizim" durumunda bölge belgesi kopyasının kaldırılması (9–13 s, yüzlerce MB). En yüksek risk.

**Sıra önerisi:** önce 1–4 (ölçerek, rapor eşitliğiyle). Sonra tek plan referans kümesi büyüdükten sonra 6–7'nin ölçümü. 8–9 ayrı dalda ve yalnız onayla.
