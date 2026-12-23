# SCA — Bağımsız Teknik Devralma Denetimi (2026-12-06)

Denetleyen: Claude (Opus 5.5), Claude Code oturumu. Önceki AI raporları kanıt olarak
değil iddia olarak ele alındı; aşağıdaki her sayı bu oturumda yeniden üretildi.

Gizlilik: Gerçek proje dosyaları `G01…G21` kodlarıyla anılır. Kod → dosya adı
eşlemesi ve ham sonuçlar git'te yok sayılan
`dogrulama/claude_denetim_20261206/` altındadır (`dosya_eslemesi.json`,
`sonuclar.jsonl`, `blok_deneyi.json`, betikler).

---

## 0. Dürüst özet

1. **Varsayılan kullanımda SCA gerçek statik paftalarda sonuç üretmiyor.** 21 gerçek
   dosyanın 17'si birim kapısında durdu, 1'i DWG dönüşümünde düştü. Otomatik olarak
   sonuna kadar çalışan 3 dosyanın üçünün de adında "MİMARİ"/mimari proje izi var ve
   SCA bunlarda 89 ve 11 adet TBDY kolon ön-tarama uyarısı üretti. Yani güvenlik
   kapısı statik planları reddederken mimari/karma paftaları geçiriyor. Bu ters
   sonuç, kapının çizim **türünü** değil yalnızca **birim tutarlılığını** sorguladığını gösteriyor.
2. **Blok (INSERT) problemi kaynak koddan ve kontrollü deneyle doğrulandı.** Gerçek bir
   planın (G01 zemin) aynı geometrisi tek bloğa sarılınca sonuç değişiyor
   (perde adayı 5→2, geometrik kiriş 25→22); iki seviyeli iç içe blokta **bütün
   elemanlar 0'a düşüyor**, rapor yalnızca diğer rutin uyarılarla aynı seviyede tek bir
   `BOLGE_DISLANAN` UYARI'sı veriyor. Gerçek paftalarda geometrinin %10–%95'i
   blok içinde, iç içe derinlik 3–4'e kadar çıkıyor.
3. **ezdxf'in yerleşik `disassemble.recursive_decompose` fonksiyonu aynı dört varyantta
   birebir aynı 99.524 yaprak entity'yi ~3 s'de doğru dönüşümle veriyor.** Blok problemi
   yeni bağımlılık gerektirmeden çözülebilir; asıl eksik, ortak bir normalizasyon katmanı.
4. **683 test** geçiyordu; bunların 7'si git'te yok sayılan özel klasörden geliyordu.
   Düzeltmeden sonra sürümlü paket: **676 passed (9.4 s)**. Hiçbir pytest testi gerçek
   pafta kullanmıyor (`test_gercek_dxf_ve_sinirlar.py` adına rağmen tamamen sentetik).
5. **Eleman bazında ground truth yok.** 84 insan kaydı var; çoğu motorun ürettiği
   adayların gözden geçirilmesi. Bu yöntem kesinliğe (precision) kısmen ışık tutar,
   kaçırılan elemanları (recall) ölçemez. Bu nedenle hiçbir doğruluk yüzdesi verilemez.
6. **13.285 satırlık iş commit edilmemiş durumda** (29 değişmiş + 30 izlenmeyen dosya).
   `pafta/kiris.py` commit'li hâlinde 268 satır, çalışma kopyasında 5.415 satır. GitHub'daki
   sürüm bugünkü kodu temsil etmiyor ve bu çalışmanın yedeği yok.

Portföy hazırlığı: **Hazır değil.** Kod tabanında ciddi bir mühendislik disiplini
var (kaynak izlenebilirliği, birim kapısı, atomik kayıt, kesin/yaklaşık ölçü ayrımı,
TBDY ön-taramasında temkinli dil). Ancak temel iddia olan "gerçek statik paftada eleman
tespiti" ölçülmüş değil, varsayılan akışta da çalışmıyor.

---

## 1. Başlangıç durumu (Git güvenliği)

| Öğe | Değer |
|---|---|
| Branch | `main` |
| HEAD | `cfc8288be9139cedbf3803c8cdcfebba7004292b` (= `origin/main`) |
| Değişmiş izlenen dosya | 29 (`git diff --stat`: +13.285 / −420) |
| İzlenmeyen dosya/dizin | 30 (`pafta/baglam.py`, `bolge.py`, `profil.py`, `kalibrasyon.py`, `olcu_ipucu.py`, `dwg_okuyucu.py`, `dwg_sidecar/`, `gui/`, 21 test dosyası, `TASKS.md`) |
| Staged silme | 100 DXF (örnek/web kaynaklı paftalar index'ten çıkarılmış, diskte duruyor, `.gitignore:*.dxf`) |
| Stash / worktree | yok |

Bu oturumda: reset/clean/push/commit yapılmadı. Kaynak çizimlerin SHA-256'sı her koşu
öncesi/sonrası karşılaştırıldı; 21/21 dosya değişmedi.

---

## 2. Ortam (doğrudan ölçüldü)

Python 3.14.10 (`.venv`), ezdxf 1.4.5, NumPy 2.5.4, pytest 9.2.0, PySide6-Essentials 6.12.0,
.NET (`/usr/local/share/dotnet/dotnet`), ACadSharp yan süreci derlenmiş
(`pafta/dwg_sidecar/bin/Release/net10.0/`). ODA File Converter yok, AutoCAD uygulaması yok.
Shapely/rtree/scipy kurulu değil (gerekli olduğu da gösterilmedi).

---

## 3. Gerçek mimari (S1–S3)

Giriş noktası: `pafta/kat.py:1064 KatPaftasi`. CLI'lar (`temizle.py`, `aks.py`) ve GUI
(`gui/app.py`, 3.649 satır) bu sınıfı çağırır.

```
DWG ──(isteğe bağlı) ACadSharp .NET yan süreci → geçici DXF   pafta/dwg_okuyucu.py:62
DXF ── ezdxf.readfile                                           pafta/kat.py:1136
   ├─ R12/eksik handle → Importer ile AC1015'e kopya (yalnız modelspace)  kat.py:1137
   ├─ (bölge seçiliyse) bölge belgesi: INSERT'leri TEK seviye açar       bolge.py:25, :182
   ├─ katman_tani  — anahtar kelime/token ile rol önerisi                 katman.py:188
   ├─ birim_tahmin — INSUNITS + KOLON katmanındaki dikdörtgen kesitler    birim.py:325
   │     (kolon katmanı bulunamazsa sabit ["KOLON"] varsayımı)            kat.py:1178
   ├─ kolonlari_isle (duzelt=True)                                        kolon.py:499
   ├─ kirisleri_isle (duzelt=True)                                        kiris.py:4685
   ├─ perdeleri_isle (duzelt=True)                                        perde.py
   ├─ _dikey_siniflandir (kolon/perde adayı/sınırda belirsiz/belirsiz)   kat.py:653
   ├─ tbdy_on_kontrol                                                     kural.py:12
   └─ AnalizRaporu → JSON + çıktı DXF (atomik kayıt, yedek)               rapor.py, duzelt.py:66-126
```

**Ortak bir "entity normalizasyonu" katmanı yok.** Her modül modelspace'i kendi sorgular
ve INSERT'i kendi yorumlar. Birbirinden farklı en az altı INSERT yolu var:

| Modül | INSERT davranışı | Kanıt |
|---|---|---|
| `bolge.py` | Tek seviye `virtual_entities`; iç içe INSERT çözülmez | `bolge.py:182`, `:224` |
| `kolon.py` | Doğrudan çocuklar; iç içe geometri bulunursa yalnız uyarı | `kolon.py:878-935` (`KOLON_IC_ICE_INSERT_DESTEKLENMIYOR`) |
| `kiris.py` | Kiriş çizgileri yalnız `msp.query("LINE")`; blok içi geometri yalnız uyarı | `kiris.py:4740` (`katmandakiler`), `:5042` (`KIRIS_INSERT_TEMSILI_INCELENMEDI`) |
| `perde.py` | İki ayrı yol, her ikisi tek seviye | `perde.py:553/568`, `:923/937` |
| `aks.py` | Özyinelemeli, zincir ve döngü korumalı (en olgun uygulama) | `aks.py:640-770`, `:943` |
| `birim.py`, `baglam.py`, `profil.py` | Kendi kısmi taramaları | `birim.py:257`, `baglam.py:235/283`, `profil.py:81` |

Elemanlar **katman rolü + geometri + etiket** ile sınıflandırılıyor (S3): katman yalnız
aday kümesini belirliyor (`ortak.py:20 katmandakiler` → katman adı eşleşmesi zorunlu),
geometri ölçü/oran (perde oranı ≥6, `kat.py:39-45`), etiketler (`kiris.py:1233`
`_KZ_ETIKETI`: yalnız `K/KZ/KB/NB` biçimi) güven seviyesini etkiliyor.

---

## 4. Test paketinin denetimi (S6, S7)

- Sonuç: **676 passed in 9.40 s** (`pyproject.toml`'a `testpaths` eklendikten sonra).
  Önceki 683'ün 7'si `dogrulama/teknik_devralma_20261202/evidence/test_before_defects.py`
  idi; `dogrulama/` git'te yok sayıldığı için temiz klonda bu sayı tekrar üretilemezdi.
- **Gerçek pafta kullanan pytest testi: 0.** Gerçek paftalar yalnızca `dogrulama/`
  altındaki tek seferlik betiklerle koşulmuş; regresyon paketinin parçası değil.
- `testler/test_gercek_dxf_ve_sinirlar.py` adı yanıltıcı: tüm girdiler `tmp_path`
  içinde üretiliyor.
- `test_kiris_guven.py` (98 test, 391 assert) gibi dosyalar belirli gerçek vakalardan
  türetilmiş mikro senaryoları sabitliyor (`test_ikinci_asama_kz17_gibi_...`). Bunlar
  **sezgilerin mevcut davranışını koruyan regresyon testleri**; mühendislik doğruluğunu
  ölçmüyor. Değerleri var (istenmeyen değişikliği yakalarlar) ama "doğrulama" değil.
- Gerçek davranışı doğrulayan türden testler: birim kapısı (`test_birim_guvenligi*.py`),
  atomik kayıt/yedek (`test_guvenlik.py`, `test_veri_butunlugu_grup_b.py`), döndürülmüş
  kesit ölçümü (`test_kolon_dondurulmus_olculer.py`), L/U/T winding bağımsızlığı
  (`test_geometri_grup_a.py`). Bunlar geometrik invaryantları test ettiği için değerli.
- Eksik: aynı geometrinin farklı CAD temsillerinde (modelspace / blok / iç içe blok /
  döndürülmüş blok / ayna blok) **aynı sonucu verme invaryantı** test edilmiyor. Bölüm 6'daki
  deney bu boşluğun gerçek bir hataya karşılık geldiğini gösteriyor.

---

## 5. Gerçek dosyalarda bağımsız koşu (S4, S5, S12)

Koşul: bölge seçimi yok, otomatik katman ve birim, `KatPaftasi(path).temizle(...)`;
DWG'ler ACadSharp ile geçici DXF'e çevrildi. Betik: `probe_one.py`, `run_all.py`.

| Kod | Ada göre tür (görsel doğrulanmadı) | INSUNITS | MS entity | Blok içi geometri | Maks. INSERT derinliği | Sonuç | Süre / tepe RSS |
|---|---|---|---|---|---|---|---|
| G01 | statik | 4 (mm) | 38.458 | %65 | 3 | Birim durdu: başlık mm ↔ geometri cm | 31 s / 1,4 GB |
| G02 | statik | 4 | 155.232 | %43 | 3 | Birim durdu: başlık ↔ geometri | 27 s / 1,2 GB |
| G03 | belirsiz | 4 | 844 | %78 | 2 | Birim durdu: örnek yok | 1 s |
| G04 | mimari | 5 (cm) | 151.394 | %54 | 4 | **Çalıştı:** 303 dikey aday (177 kolon, 84 perde adayı), 0 kiriş, 981 `BLOK_NEGATIF_OLCEK` | 93 s / 2,4 GB |
| G05 | belirsiz | 4 | 22.140 | %38 | 3 | Birim durdu: örnek yok | 23 s |
| G06 | belirsiz (muhtemelen mimari) | 5 | 77.805 | %67 | 3 | **Çalıştı:** 785 dikey, 702 kiriş, **89 `KOLON_MIN_KESIT`** | 123 s / 2,1 GB |
| G07 | mimari | 4 | 20.637 | %44 | 3 | Birim durdu: başlık ↔ geometri | 6 s |
| G08 | belirsiz | 4 | 843 | %77 | 2 | Birim durdu: örnek yok | 1 s |
| G09 | statik (İspanyolca) | – | – | – | – | **ACadSharp dönüşüm hatası** (DIMSTYLE okunamadı) | 1 s |
| G10 | statik (İspanyolca) | 4 | 9.101 | %10 | 1 | Birim durdu: başlık mm ↔ geometri m | 2 s |
| G11 | detay | 1 (inch) | 36 | %95 | 3 | Birim durdu: inch desteklenmiyor | – |
| G12 | mimari | 4 | 23.163 | %44 | 3 | Birim durdu: başlık ↔ geometri | 32 s / 1,3 GB |
| G13 | statik | 4 | 23.360 | %45 | 3 | Birim durdu: başlık ↔ geometri | 8 s |
| G14 | statik? | 4 | 13.315 | %46 | 3 | Birim durdu: başlık ↔ geometri | 3 s |
| G15 | mimari | 5 | 43.062 | %40 | 3 | **Çalıştı:** 105 kolon, 126 kiriş, **11 `KOLON_MIN_KESIT`** | 19 s / 0,8 GB |
| G16 | mimari | 4 | 22.325 | %63 | 3 | Birim durdu: başlık ↔ geometri | 23 s |
| G17–G19 | web detay paftaları | 4 | 6 | %100 | 1 | Birim durdu: örnek yok (beklenen; detay paftası) | <1 s |
| G20 | belirsiz | 4 | 857 | %82 | 2 | Birim durdu: örnek yok | 1 s |
| G21 | web aks ızgarası | 4 | 1 | %100 | 1 | Birim durdu: tek örnek (aks ızgarası kolon içermiyor) | <1 s |

Çıkarımlar:

- **Türk statik pratiğinde yaygın olan "1 birim = 1 cm, INSUNITS = mm" durumu** varsayılan
  akışta her statik paftayı durduruyor. Durmak güvenli bir tercih; ancak kullanıcının ilk
  deneyimi sıfır sonuç. Önceki bütün başarılı gerçek pafta koşuları elle katman seçimi +
  `birim_zorla='cm'` + elle çizilmiş analiz bölgesi ile yapılmış
  (`dogrulama/standart_plan_20261203/analyze.py`).
- **Kapı ters işliyor:** INSUNITS=cm olan dosyalar (G04, G06, G15) otomatik geçiyor;
  mimari/karma pafta olup olmadığı sorulmuyor ve TBDY ön-tarama uyarıları üretiliyor.
  Bu, yanlış pozitif mühendislik uyarısı riskidir (bu 100 uyarının hangilerinin gerçek
  kolon olduğu ölçülmedi; G06/G15 içerik türü görsel doğrulama bekliyor).
- **Ayna bloklar gürültü üretiyor:** `pafta/blok.py:46-53` negatif ölçeği UYARI sayıyor.
  CAD'de ayna kapı/pencere bloğu normaldir; G04'te 981 uyarı. Dönüş açısı
  `[0,360)` dışı da (`blok.py:55`) normal bir CAD değeri.
- Bellek: 150 bin entity'lik paftada ~2,4 GB tepe RSS, ~90–120 s. 18 GB makinede
  çalışır, ancak darboğaz ölçülmeden optimizasyon önerilmiyor.

İki statik paftanın (G01, G13) `birim_zorla='cm'` ile bölgesiz koşusu ayrıca
`sonuclar_cm.jsonl` dosyasına yazılmıştır (bkz. Ek A).

---

## 6. Kontrollü blok deneyi (S5, en kritik bulgu)

Betik: `blok_deneyi.py`. Kaynak: önceki çalışmanın G01 standart plan kopyası
(`dogrulama/standart_plan_20261203/standard_source.dxf`), aynı ayarlar
(`KOLON=COLUMN4, KIRIS=BEAM3, AKS=AXIS2`, `birim_zorla='cm'`, aynı WCS bölgeleri).
Varyantlar yalnızca scratchpad'e yazıldı. Doğru bir sistemde dört satır aynı olmalı.

| Bölge / varyant | Dikey | Kolon | Perde adayı | Sınırda belirsiz | Geometrik kiriş | Belirsiz kiriş |
|---|---|---|---|---|---|---|
| zemin / A özgün | 17 | 12 | 5 | 0 | 25 | 0 |
| zemin / B tek blok | 17 | 12 | **2** | **3** | **22** | **4** |
| zemin / C iç içe 2 seviye | **0** | **0** | **0** | 0 | **0** | 0 |
| zemin / D tek blok, 90° | 17 | 12 | 2 | 3 | 22 | 4 |
| normal1 / A özgün | 14 | 9 | 5 | 0 | 19 | 0 |
| normal1 / B tek blok | 14 | 9 | **2** | **3** | **17** | **3** |
| normal1 / C iç içe 2 seviye | **0** | **0** | **0** | 0 | **0** | 0 |
| normal1 / D tek blok, 90° | 14 | 9 | 2 | 3 | 17 | 3 |

- B = D → tek seviye dönüşüm (döndürme dahil) tutarlı.
- A ≠ B → aynı geometrinin blok içinde olması sınıflandırmayı değiştiriyor (perde ve kiriş
  yolları bloktaki LINE/HATCH temsillerini modelspace'tekiyle aynı ele almıyor).
- C → tüm plan kayboluyor. Raporda 7 bulgu var; tek ilgili olan
  `UYARI BOLGE_DISLANAN` (`bolge_nesneleri.dislanma_nedenleri = {"desteklenmeyen": 1}`).
  Sonuç "0 kolon, 0 kiriş" diye sunuluyor. Analiz geçersiz olmasına rağmen bu
  **engelleyici bir durum olarak raporlanmıyor**.
- Aynı dosyalarda `ezdxf.disassemble.recursive_decompose(msp)`: dört varyantta da
  99.524 yaprak entity, 78.516 LINE, 449 LWPOLYLINE, 950 HATCH; sınırlayıcı kutu D'de
  doğru 90° dönmüş. Süre 2,1–3,3 s.

---

## 7. Diğer kaynak kod bulguları

1. **Birim kanıtı kolon katmanına bağlı (döngüsel bağımlılık).** `birim_tahmin(doc,
   kolon_katmanlari)` (`kat.py:1186-1202`, `birim.py:325`) birimi kolon kesitlerinin
   15–120 cm aralığına (`birim.py:122`) uymasından çıkarıyor. Kolon katmanı tanınmazsa
   `["KOLON"]` varsayılıyor (`kat.py:1178`). Katman tanıma yanlışsa birim kanıtı da yanlış
   örnekten geliyor.
2. **`temizle` analiz ile çizim değişikliğini birleştiriyor.** `kat.py:1616/1638/1686`
   kolon/kiriş/perde için `duzelt=True` sabit; çıktı DXF'te mükerrer kolon/çizgi siliniyor
   (`kolon.py:630/689/733`, `kiris.py:4763/4836`), açık polyline kapatılıyor (`kolon.py:558`),
   kiriş çizgisi uçları 1 cm içindeki kolon **merkezine** taşınıyor (`kiris.py:4870-4873`).
   Kaynak dosya korunuyor (doğrulandı), fakat "analiz çıktısı" olarak verilen DXF
   kaynaktan farklı geometri içeriyor. Kiriş sınır çizgisinin uçlarını kolon merkezine çekmek
   çift çizgili kiriş temsilinde fiziksel olarak anlamsız (yüz çizgisi kolon yüzünde biter).
3. **Kiriş genişliği üst sınırı 80 cm** (`birim.py:183`, `kiris_en_max = 80*c`). Türk
   pratiğindeki geniş yassı kirişler (ör. 100/32) bu sınırın dışında kalır; davranışı
   gerçek paftada ölçülmedi.
4. **Kiriş etiketi yalnız Türkçe `K/KZ/KB/NB` biçimi** (`kiris.py:1233`). Uluslararası
   hedef için sınırlama; README'de açıkça yazılmalı.
5. **`kiris.py` 268 → 5.415 satır** (commit edilmemiş). Günlükteki değişikliklerin çoğu
   tek bir gerçek vakadan türetilmiş dar kurallar (ör. `_ortak_aks_siniri_adaylari`,
   `kiris.py:4570`, G01 KZ25 için). Bağımsız test seti olmadan bu büyüme aşırı uyum
   (overfitting) riskini ölçülemez hâle getiriyor. Fonksiyon `kirisleri_isle` tek başına
   ~730 satır.
6. **Yanıltıcı yönetmelik kodu:** `hata.py:47 TBDY_UYUMSUZ_KATMAN` — "TBDY 2018
   standartlarına uymayan katman". TBDY katman adı standardı tanımlamaz. Kod üretimde
   kullanılmıyor, yalnız testlerde (`test_rapor_uyumluluk.py:99,154,159`). Kaldırılmalı veya
   yeniden adlandırılmalı.
7. **TBDY ön-taraması dili temkinli ve doğru kurgulanmış** (`kural.py:12-110`): yalnız
   `KESIN` ölçülü dikdörtgen/daire, "uygunluk sonucu değildir" ifadesi, süneklik düzeyi
   `BILINMIYOR`. Madde numaraları (7.3.1.1 kolon, `kat.py:39` 7.6.1.2 perde oranı) resmi
   metinle bu oturumda karşılaştırılmadı; doğrulanması gerekiyor. Perde 25 cm eşiği doğru
   biçimde "yazılım içi inceleme eşiği" olarak sunuluyor (`perde.py:970-974`).
8. **Rapor şemasında sürüm alanı yok** (`rapor.py`). Şiddetler `BILGI/UYARI/HATA` +
   `Kategori` (`hata.py:7-15`); "UNSUPPORTED/UNCERTAIN" karşılığı yalnız kategori olarak var,
   şiddet olarak yok. "Analiz geçersiz" durumunu taşıyacak bir seviye yok.
9. **README genel olarak dürüst**: iç içe INSERT ve XCLIP desteklenmediğini
   (`README.md:73-74, 113`) ve DWG'nin isteğe bağlı ACadSharp ile okunduğunu söylüyor.
   Eksik: varsayılan akışın Türk statik paftalarında birim kapısında durduğu bilgisi.
10. **Depo hijyeni:** `kolon.py.onceki`, `pafta_araci.zip` (2,4 MB), `build/`, `testler/boz.py`,
    `scripts/legacy/incele.py`, `scripts/legacy/testle.py`, `uret_*.py` kökte. `TASKS.md` 158 KB; yeni bir oturumun
    okuyabileceği boyutta değil.

---

## 8. Önceki doğrulamaların güvenilirliği (S14)

- Kayıtlar dikkatli ve kendi sınırlarını belirtiyor (bu takdir edilecek bir taraf).
  Ancak:
- **Bağımsız holdout yok.** `TASKS.md` görev 31 "Bekliyor". G01 bile 2026-12-03'te
  geliştirmede kullanıldığı için holdout statüsünü kaybetmiş (kayıt bunu kendisi söylüyor).
- 84 insan kaydının dağılımı: pafta A: 57, B: 9, C: 7, D: 5, E: 5, G01: 1 (kod eşlemesi `dogrulama/manuel_inceleme/insan_referanslari_v1.json` içinde).
  Çoğu **motor adayının onayı**; tam envanter değil. Recall ölçülemez.
- Doğrulama DXF kopyaları daha önce `/private/tmp/...` altında tutulmuş (silinmiş).
  Kopyalar artık `dogrulama/teknik_devralma_20261202/sources/` altında; tekrar üretim
  mümkün ama betikler tek seferlik ve pytest'e bağlı değil.
- Holdout adayı: repo dışındaki kişisel bir klasörde **H01** kodlu bir statik DWG
  olan bir DWG var; geliştirme kayıtlarında geçmiyor. **Bu oturumda açılmadı**
  (repo dışındaki kişisel klasöre dokunulmadı); kullanım için onay gerekiyor.

---

## 9. 15 soruya kısa cevaplar

1. **Mimari:** Bölüm 3. Tek orkestratör (`KatPaftasi`), ortak normalizasyon yok, her eleman
   modülü kendi entity okumasını yapıyor.
2. **DXF'in geçtiği aşamalar:** okuma → (R12 yükseltme) → (bölge kopyası, tek seviye blok
   açma) → katman rolü → birim kapısı → kolon → kiriş → perde → dikey sınıflandırma →
   TBDY ön-tarama → rapor + çıktı DXF.
3. **Sınıflandırma:** katman rolü zorunlu ön filtre; geometri (kapalı dikdörtgen/daire/L-U-T,
   oran ≥6), etiket ve temas ilişkileri güveni belirliyor.
4. **Gerçekten çalışan (kanıtlı):** birim kapısı (21/21 dosyada güvenli durdu veya ilerledi;
   ama bkz. 5.), kaynak dosya korunması (21/21 SHA aynı), tek seviye blok dönüşümü (B=D),
   atomik kayıt yolu, ACadSharp ile 20/21 DWG dönüşümü.
5. **Yalnız sentetikte/elle ayarlanmış koşulda çalışan:** iç içe bloklu paftalarda kolon/
   kiriş/perde tespiti; otomatik katman tanıma (gerçek başarılı koşuların hepsi elle seçim);
   bölgesiz karma pafta analizi.
6. **Gerçek davranışı doğrulayan testler:** birim kapısı, atomik kayıt, döndürülmüş kesit,
   L/U/T winding invaryantı (Bölüm 4).
7. **Mevcut davranışı tekrar eden testler:** vaka türevi kiriş/etiket mikro senaryoları
   (`test_kiris_guven.py`, `test_kolon_perde_sinif.py`'nin büyük kısmı).
8. **En kritik beş problem:** Bölüm 10 tablosunun ilk beş satırı.
9. **Teknik borç:** dağınık INSERT yolları; 5.415 satırlık `kiris.py`; commit edilmemiş 13 bin
   satır; gerçek veri regresyon paketinin yokluğu; 158 KB'lık görev günlüğü.
10. **Yeniden tasarım gerekebilecek:** entity okuma (ortak katmana), `kiris.py` sezgi
    zinciri (benchmark sonrası sadeleştirme), `blok.py` uyarı politikası, `temizle`'nin
    analiz/düzeltme ayrımı.
11. **Korunmalı:** `birim.py`/`kalibrasyon.py` birim kapısı, `duzelt.py` atomik kayıt,
    `geometri.py` kesit ölçümü, `kural.py` temkinli TBDY dili, `aks.py`'nin özyinelemeli
    INSERT yolu (ortak katmana model olabilir), ACadSharp yan süreci (MIT).
12. **Başarısız olduğu gerçek senaryolar:** cm ile çizilip başlığı mm olan Türk statik
    paftaları (varsayılan akış); iç içe blok içindeki planlar; karma/mimari paftada bölgesiz
    analiz; ACadSharp'ın okuyamadığı DIMSTYLE içeren DWG (G09); inch başlıklı dosyalar.
13. **Sınırlar:** Doğrudan DWG desteği yok (ACadSharp ile DXF'e dönüşüm var); XCLIP, iç içe
    INSERT, dinamik blok, XREF yok; yalnız Türkçe kiriş etiketleri; yapısal analiz/taşıma
    gücü yok (ve olmamalı).
14. **Önceki doğrulamaların güvenilirliği:** Bölüm 8 — titiz ama holdout'suz ve recall'suz.
15. **Portföye hazır mı:** Hayır. Önce Bölüm 11'deki üç iş.

---

## 10. Problem tablosu

| # | Problem | Kanıt | Mühendislik etkisi | Öncelik | Önerilen çözüm | Doğrulama yöntemi |
|---|---|---|---|---|---|---|
| 1 | Ortak entity normalizasyonu yok; iç içe blokta plan tamamen kayboluyor | Bölüm 6 (C=0); `bolge.py:224`, `kolon.py:933`, `kiris.py:5042`, `perde.py:568` | Sessiz yanlış negatif: "0 kolon" geçerli sonuç gibi görünüyor | P0 | Tek bir okuma katmanı: özyinelemeli INSERT açma (MINSERT, layer 0/BYBLOCK, döngü koruması), her yaprakta `insert_zinciri` + dönüşüm matrisi + etkin katman; XCLIP/XREF açıkça UNSUPPORTED | A=B=C=D invaryant testi (gerçek + sentetik); bölüm 6 deneyi tekrar |
| 2 | Aynı geometri blok içinde farklı sınıflanıyor | Bölüm 6 (A≠B: perde 5→2, kiriş 25→22) | Sonuç çizim alışkanlığına bağlı, geometriye değil | P0 | #1 sonrası eleman modülleri yalnız normalize edilmiş yaprakları okusun | Aynı invaryant testi |
| 3 | Kapı çizim türünü sorgulamıyor; mimari paftada TBDY uyarıları | G04/G06/G15 (Bölüm 5), `kural.py:12` | Yanlış pozitif mühendislik uyarısı | P0 | Bölgesiz tam paftada TBDY ön-taramasını kapat veya "kapsam doğrulanmadı" statüsüyle bastır; bölge/plan sınıfı onaylanmadan eleman sayısı "aday" olarak raporlansın | G04/G06/G15'te 0 `KOLON_MIN_KESIT`; onaylı bölgede eski sonuç korunur |
| 4 | Eleman bazında ground truth ve holdout yok | Bölüm 8; `TASKS.md` görev 31 | Doğruluk iddiası yapılamıyor | P0 | 2 plan (G01 zemin/normal1) için tam insan envanteri + 1 dokunulmamış holdout; merkez uzaklığı/IoU ile eşleştirme, P/R/F1 | Benchmark betiği pytest dışı ama tekrarlanabilir; sonuçlar sürümlü |
| 5 | 13 bin satır commit edilmemiş, yedeksiz | Bölüm 1 | Disk arızası/yanlış komutla tüm çalışma kaybı | P0 (operasyonel) | Ayrı branch'e commit (onay gerekli); push ayrıca onaylı | `git log` + `git status` temiz |
| 6 | "Analiz geçersiz" seviyesi yok | Bölüm 6 bulgu listesi; `hata.py:15` | Tüm plan atılsa bile rapor normal görünüyor | P1 | Rapora `analiz_durumu: GECERLI/KISMI/GECERSIZ` + atılan geometri oranı | Bölüm 6 C varyantında `GECERSIZ` |
| 7 | Ayna/negatif açılı bloklar UYARI | G04: 981 uyarı; `blok.py:46-62` | Rapor gürültüsü önemli uyarıları gömüyor | P1 | BILGI'ye indir; yalnız sıfır ölçek HATA kalsın | G04 uyarı sayısı; mevcut testler |
| 8 | `temizle` geometriyi değiştiriyor (uç yakalama, silme, kapatma) | `kat.py:1616-1686`, `kiris.py:4870` | Analiz çıktısı kaynakla aynı değil; denetlenebilirlik azalıyor | P1 | Varsayılan salt-analiz; düzeltmeler ayrı, açık bayrakla ve ayrı katmanda öneri olarak | Çıktı DXF'te kaynak entity'lerin geometri karşılaştırması |
| 9 | Birim kanıtı kolon katmanına bağlı | `birim.py:325`, `kat.py:1178` | Katman yanlışsa birim kanıtı yanlış örnekten | P2 | Kanıt kaynakları: DIMENSION ölçü/geometri oranı (mevcut `olcu_ipucu.py`) + kolon; çelişki raporu | Mevcut birim testleri + G01/G13 |
| 10 | `kiris.py` 5.415 satır, vaka türevi kurallar | Bölüm 7.5 | Aşırı uyum; bakım zorluğu | P2 | Benchmark kurulmadan yeni kiriş sezgisi ekleme dondurulsun; sonra kural bazında ablation | Holdout F1 karşılaştırması |
| 11 | Pytest gerçek paftaları kapsamıyor | Bölüm 4 | Regresyonlar fark edilmeden geçer | P2 | Gerçek pafta regresyonu yerel opsiyonel işaretle (`-m gercek`), veri yoksa skip | Yerelde koşar, CI'da skip |
| 12 | `TBDY_UYUMSUZ_KATMAN` uydurma ilişki | `hata.py:47` | İnceleyen mühendise güven kaybı | P3 | Kaldır/yeniden adlandır (API kırılmasın diye alias) | `grep` + rapor testleri |
| 13 | ACadSharp DIMSTYLE hatası | G09 | Bazı DWG'ler okunamıyor | P3 | Hata mesajını kullanıcıya "AutoCAD/ODA ile DXF'e çevirin" yönlendirmesiyle ver | G09 mesajı |

---

## 11. En yüksek etkili üç görev (önerilen sıra)

**Görev 1 — Ortak CAD okuma/normalizasyon katmanı (P0 #1, #2, #6).**
Yeni modül (ör. `pafta/okuma.py`), yeni bağımlılık yok. Girdi: ezdxf belgesi (+ isteğe
bağlı bölge). Çıktı: yaprak geometri kayıtları — entity kopyası (WCS'de), `kaynak_handle`,
`insert_zinciri`, etkin katman (layer 0 → üst INSERT; BYBLOCK), dönüşüm matrisi,
ayna/eşit-olmayan ölçek bayrağı; ayrıca atılanların sayımı/nedeni. `aks.py:640-770`'teki
mevcut özyinelemeli yol ve `bolge.py`'nin izlenebilirlik alanları model alınır. Eleman modülleri
kademeli olarak bu kayıtları okumaya geçer (önce kolon ve perde, sonra kiriş).
Kabul: Bölüm 6 deneyinde A=B=C=D; 676 test geçer; eski sonuçtan sapma her biri gerekçeli.
**Bu bir mimari değişikliktir; onayın gerekiyor.**

**Görev 2 — Eleman bazında benchmark (P0 #4).**
`dogrulama/` altında (özel) insan envanteri şeması: eleman türü, WCS poligon/merkez,
kesit, etiket. G01 zemin + normal1 için tam envanter (motor çıktısını göstermeden, AutoCAD
LISP seçim yardımıyla), H01 holdout. Eşleştirme: merkez uzaklığı ≤ yarım
kısa kenar + IoU; açgözlü atama yeterli (eleman sayısı yüzlerde; scipy gereksiz).
Metrikler: TP/FP/FN, P/R/F1, konum ve kesit hatası, süre, bellek.
Sonuçlar Görev 1'den **önce** ölçülmeli ki iyileşme gösterilebilsin.

**Görev 3 — Kapsam kapısı ve rapor dürüstlüğü (P0 #3, P1 #6, #7).**
Bölgesiz/karma pafta için TBDY ön-taramasını bastırma, "analiz geçerliliği" alanı, ayna
blok uyarılarını BILGI'ye indirme, rapora şema sürümü. Küçük ve düşük riskli; gerçek
paftalarda ölçülebilir etkisi var (G04/G06/G15).

Bunlardan önce (Adım 0): mevcut çalışmanın ayrı bir branch'e commit edilmesi.

---

## 12. Bu oturumda yapılan değişiklikler

| Dosya | Değişiklik | Gerekçe | Doğrulama |
|---|---|---|---|
| `pyproject.toml` | `[tool.pytest.ini_options] testpaths` eklendi | Git dışı `dogrulama/` testleri sayıma karışıyordu; sonuç tekrar üretilemezdi | 676 passed / 9.40 s |
| `docs/teknik_denetim_20261206.md` | Bu rapor | — | — |
| `CLAUDE.md` | Kısa durum + çalışma kuralları | Yeni oturumların 158 KB'lık `TASKS.md`'yi okumadan devam edebilmesi | — |
| `dogrulama/claude_denetim_20261206/` (git dışı) | Betikler, ham sonuçlar, dosya eşlemesi | Tekrar üretilebilirlik, gizlilik | — |

Üretim kodu değiştirilmedi.

---

## Ek A — `birim_zorla='cm'` ile bölgesiz statik pafta koşusu

Ham sonuç: `dogrulama/claude_denetim_20261206/sonuclar_cm.jsonl`. Otomatik katman, bölge yok.

| Kod | Dikey aday (kolon / perde adayı / sınırda / belirsiz) | Kiriş geometrik / belirsiz | TBDY ön-tarama | Süre / RSS |
|---|---|---|---|---|
| G01 | 101 (70 / 31 / 0 / 0) | 154 / **922** | 101× `FIZIKSEL_ON_KONTROL_BIRIM_CELISKISI` (doğru: değerlendirilmedi) | 49 s / 2,3 GB |
| G13 | 107 (69 / 0 / 25 / 13) | 145 / 48 | 98× aynı | 11 s / 0,8 GB |

- Elle birim seçimi INSUNITS ile çelişince fiziksel kapı **doğru biçimde kapalı kalıyor**;
  TBDY uyarısı üretilmiyor. Bu, birim güvenliğinin korunması gereken bir başarısı.
- G01'de elle seçilmiş iki kat bölgesinde toplam 31 dikey eleman vardı (Bölüm 6, A).
  Bölgesiz tam paftada 101 dikey ve 1.076 kiriş adayı çıkıyor: aynı paftadaki diğer kat
  planları, kesitler ve detaylar ayrılmadan sayılıyor. **Bölgesiz eleman sayıları mühendislik
  anlamı taşımıyor**; rapor bunu sayıların yanında açıkça söylemeli (P0 #3).

---

## 13. İkinci tur (aynı gün): gerçek pafta metamorfik testleri ve düzeltmeler

Ground truth gerektirmeyen yöntem: gerçek bir planın bölge içeriği alınır ve aynı
geometri taşınır, döndürülür (90°, 30°), aynalanır, ×10 ölçeklenir (cm→mm), tek/iç içe
bloğa sarılır. Doğru bir program aynı elemanları bulmalıdır. Vakalar: G01 zemin, G01
normal1, K100 (kalibrasyonlu). Betik: `dogrulama/claude_denetim_20261206/metamorfik.py`;
kalıcı regresyon: `pytest -m gercek` (yerel veri yoksa atlanır).

### Bulunan ve düzeltilen hatalar

| # | Hata (gerçek paftada) | Kök neden | Düzeltme | Kanıt |
|---|---|---|---|---|
| 1 | İç içe blokta 0 eleman; tek blokta K100'ün 18 kolonu kayıp, etiketler görülmüyor | `bolge.py` tek seviye açıyor; kolon katmanı ve yazılar anonim blokta kalıyor | Özyinelemeli açma (zincir, katman-0 mirası, döngü/derinlik koruması); ≥2 ayrık kolon ayak izi taşıyan blok = plan kabı → modelspace; açılan yazılar etiket aramasına salt-okunur görünümle verildi | `test_blok_temsil_invaryansi.py` (eski kodda 4/4 başarısız) |
| 2 | Aynı kiriş cm paftada etiketle eşleşiyor, mm paftada eşleşmiyor (KZ25) | Yazılı kesit notu analiz biriminde yorumlanıyordu (4 yer) | `KESIT_NOTU_BIRIMI = "cm"` | `test_yazili_kesit_notu_...` |
| 3 | K100 90° döndürülünce B-B kesit çizgisi çiftleri ana plan kirişi oldu (yanlış pozitif) | Kesit kümesinde her aday kendi p→q yönüyle çerçeveleniyordu; düşeye yakın çizgilerde sıra gürültüyle değişiyor | Antiparalel adaylar tohum çerçevesine çevriliyor | `test_kesit_kumesi_aday_yonunden_bagimsiz` (eski kodda 2/4 başarısız) |
| 4 | Aynalanınca tüm kiriş etiketleri kayboldu | (0,0,−1) normalli yazılar reddediliyor; MTEXT noktası 6 yerde yanlışlıkla OCS'den geçiriliyordu | `geometri.metin_wcs_noktasi`; ±Z kabul; −Z'de açı 180°−θ | `test_ayna_metin_wcs_noktasi_ve_acisi` |
| 5 | Mimari paftalarda 89 ve 11 TBDY uyarısı | Kapı yalnız birim tutarlılığına bakıyordu | `kapsam_onayli` / bölge olmadan fiziksel ön tarama yok, `KAPSAM_DOGRULANMADI`; CLI `--tek-plan` | `test_kapsam_dogrulanmadan_...`; 21 dosyada G06 89→0, G15 11→0 |
| 6 | Ayna bloklar 981 UYARI | Normal CAD işlemi uyarı sayılıyordu | BILGI, blok adı başına tek kayıt | G04 981→40 kayıt |

Reddedilen yaklaşım: kapsamı "bölge önerisi sayısı ≥2" ile otomatik belirlemek. Ölçüm:
sentetik tek plan 8 öneri, gerçek çok planlı G01 4 öneri → güvenilmez sinyal, kullanılmadı.

### Metamorfik sonuç (son durum)

| Vaka | taşıma | 90° | 30° | ×10 | ayna | tek blok | iç içe blok |
|---|---|---|---|---|---|---|---|
| G01 zemin | = | = | = | = | dikey 2 sınıf farkı, kiriş 2 imza | dikey =, kiriş 2 imza, kiriş etiketi yok | tek blokla = |
| G01 normal1 | = | = | = | = | dikey 2 sınıf farkı | dikey =, kiriş =, kiriş etiketi yok | tek blokla = |
| K100 | = | = | = | **3 belirsiz kiriş imzası** | = | = (kiriş etiketi yok) | = |

"=" : dikey eleman kaynak handle + sınıf imzası ve kiriş sayıları tabanla aynı.

### Açık kalanlar
- K100 ×10: iki tekil belirsiz çizgi (20 cm aralıklı) ölçekli varyantta bir çifte dönüşüyor;
  çok küçük koordinatlı pafta (1 cm = 0,0002 birim). Kök neden bulunamadı.
- Blok içinden gelen kiriş sınırlarına kiriş etiketi eşleşmiyor: etiket kuralı kaynak
  handle'dan blok tanımı koordinatına gidiyor; WCS kopyası kullanılmalı.
- LINE ile çizilmiş K100 kolonlarında kesit ölçüsü raporlanmıyor (`kisa_kenar = 0`).
- Bölgesiz tam pafta analizinde plan kabı blokları açılmıyor (yalnız bölge yolunda).
- Hâlâ **eleman bazında ground truth yok**: `tools/benchmark.py` + `docs/ground_truth_rehberi.md`
  hazır; H01 holdout kopyası `test_verileri/holdout/H01.dwg` (SCA bu dosyada çalıştırılmadı).

Test paketi: 692 passed (varsayılan), `-m gercek` 3 passed.

## 14. İlk ground truth ölçümü: H01 holdout (dikey elemanlar)

H01, SCA geliştirilirken hiç çalıştırılmamış bir statik pafta. Bir kat planının kolon ve
perdeleri kullanıcı (inşaat mühendisliği öğrencisi) tarafından SCA çıktısı görülmeden
`GT_DIKEY` noktalarıyla işaretlendi. Perdeler de kolon olarak işaretlendi, kirişler
işaretlenmedi. Rol seçimi: kolon `COLUMN4`, kiriş `BEAM3`, aks `AXIS2`; birim cm
(INSUNITS mm, plan ölçüsü cm ile tutarlı).

| Ölçüt | Değer |
|---|---|
| GT noktası | 43 |
| SCA dikey eleman (bölgede) | 38 |
| TP / FP / FN | 38 / 0 / 5 |
| Precision / Recall / F1 | 1.000 / 0.884 / 0.938 |
| Ortalama merkez farkı | 8.7 cm (GT noktaları elle, merkez yakalaması olmadan konuldu) |
| Süre / tepe RSS | 44 s / 3.2 GB (DWG dönüşümü dahil, tüm dosya belleğe alınıyor) |

**5 FN'in incelenmesi:** 2 nokta aynı koordinatta, aks balonunun içinde; 3 nokta döşeme
içinde ve 60 cm çevrede yalnızca donatı/kiriş yazısı var. Hiçbirinde kolon geometrisi yok;
büyük olasılıkla yanlış tıklama. Kullanıcı doğrularsa düzeltilmiş GT ile sonuç 38/38 olur.
GT'yi sonuca göre düzeltmek yanlılık üretir; bu yüzden ham sonuç yukarıda olduğu gibi duruyor.

**Kullanıcı onayı (2026-12-06):** Kullanıcı 5 noktanın her birine AutoCAD'de `GTFN` komutuyla tek tek baktı. Sonuç:
- 2 nokta yanlış tıklama;
- 3 nokta kirişe tıklanmış; orada kolon ya da perde yok.

Hiçbiri dikey eleman değil. GT dosyasından silinmediler; kayıt `dogrulama/benchmark/H01_fn_onayi.json` dosyasında (özel).

Onaylanmış GT ile dikey eleman sonucu: 38 gerçek eleman, TP 38 / FP 0 / FN 0. Ham sonuç (38/0/5) da yukarıdaki tabloda olduğu gibi duruyor. Kapsam sınırları değişmedi: tek pafta, tek plan, geliştirmede kullanılan G01 ile aynı katman standardı.

**Kapsam sınırları:**
- Tek pafta, tek plan, 38 eleman. Bu genel bir doğruluk oranı değildir.
- Kolon/perde sınıf doğruluğu ölçülmedi: SCA 15 KOLON + 23 PERDE_ADAYI dedi, GT tür ayırmadı.
- Kiriş doğruluğu ölçülmedi (SCA bölgede 75 geometrik, 99 toplam kiriş adayı buldu).
- Bu pafta, geliştirmede kullanılan G01 ile aynı katman standardını kullanıyor; farklı bir
  çizim ofisinden holdout gerekli.

## 15. Üçüncü tur (kullanıcı uyurken, otonom): gerçek paftada değişmezlik

Yöntem §13 ile aynı (G01 zemin, G01 normal1, K100; taşıma, 90°, 30°, ayna, ×10,
tek/iç içe blok, blok+30°). Bu turda imzaya iki ölçüt eklendi: kiriş **etiketi**
sayısı ve geri dönüştürülmüş kolon **merkezi**. Handle imzası tek başına yanlış
konumda raporlanan bir kolonu yakalamıyordu.

| # | Gerçek paftada bulunan hata | Kök neden | Düzeltme |
|---|---|---|---|
| 7 | Plan bloğa sarılınca kiriş etiketleri 0 (G01 zemin 25, normal1 19, K100 24 → 0) | Kiriş sınır çizgisi blok tanımı (blok koordinatı) üzerinden okunuyordu | `_WcsKaynakCozucu`: bölge belgesindeki **tekil** WCS kopyası; çok kez yerleştirilmiş blok belirsiz kalır |
| 8 | Yalnız taşıma bir kiriş etiketini düşürüyordu | Kolon merkezi eksenden tam `tol_eksen` (10 cm) uzakta; çizim gürültüsü (~1e-4) kararı WCS konumuna bağlıyordu | `eksen_uzat`: toleransa 1e-4 bağıl eşitlik bandı |
| 9 | 30° döndürmede 3 etiket kayıp | Yazı gövdesi bitişiklik kuralı WCS AABB kullanıyordu (döndürülmüş yazıda şişer) | Yazının kendi yönündeki kutu (`_text_yonlu_kutu_wcs`; döndürülmemiş yazıda AABB ile birebir) |
| 10 | **Aynalanmış kolon planın öbür tarafında raporlanıyordu** (x işareti ters) | `kose_listesi` OCS köşesi döndürüyor; (0,0,−1) polyline'da OCS x = −WCS x | `kose_listesi_wcs` (kolon, perde segmenti, kolon merkezleri); +Z girdide değişiklik yok |
| 11 | Taşımada kolon merkezi 7e-4 kayıyordu | Shoelace terimleri mutlak koordinatla (x≈370000) → sayısal iptal | Terimler ilk köşeye göre |
| 12 | G09 (yabancı ofis, İspanyolca statik pafta) hiç açılamıyordu | ACadSharp tek bir DIMSTYLE'ı okuyamıyor, yan süreç tüm dosyayı reddediyordu | Yalnız bu bildirim `DegradedStyle` (engellemeyen, raporda görünür); diğer okuyucu hataları engelleyici |
| 13 | `TBDY_UYUMSUZ_KATMAN` uydurma yönetmelik ilişkisi | — | Açıklama "kullanımdan kaldırıldı"; kod eski raporlar için korundu |

Her düzeltmenin testi var ve eski kodda başarısız olduğu ayrıca doğrulandı
(`test_eksen_uzat_tasima.py`, `test_ayna_poliline_wcs.py`, `test_kiris_yon_invaryansi.py`,
`test_dwg_okuyucu.py`). Gerçek pafta regresyonu (`pytest -m gercek`) artık ayna ve
blok+30° dahil 9 varyantı, kolon merkezini ve etiket sayısını kontrol ediyor.

### Metamorfik sonuç (son durum)

G01 zemin ve G01 normal1: **8 varyantın hepsinde** dikey eleman/sınıf/merkez, kiriş imzası
ve kiriş etiketi tabanla aynı. K100: ×10 hariç hepsi aynı.

### Ölçüm, performans
- H01 GT (gerileme kontrolü, H01'e göre ayar yapılmadı): TP 38 / FP 0 / FN 5 — değişmedi.
  Benchmark tepe belleği 3.2 → 2.2 GB (GT kopyası SCA'dan önce serbest bırakılıyor).
- G01 bölge analizi 67 s: ≈30 s ezdxf'in 81 MB DXF'i ayrıştırması (kütüphane), 19 s bölge
  profili (≈11 s tüm paftada bölge önerileri). Önbellek denendi, kazanç yok (çağrılar her
  seferinde yeni sanal INSERT varlıkları üzerinde); geri alındı.
- K100 "0x0" kesitleri test aracının görüntüleme hatasıydı (kalibrasyonlu ham birim
  yuvarlanıyordu); gerçek kesitler 25×60 (10), 30×30 (6), 25×120, 25×95.

### Açık kalanlar
- K100 ×10: iki tekil belirsiz çizgi (0.004 birim aralık) yalnız ×10'da çift oluyor. Kök neden yok.
- Bölgesiz tam pafta analizinde plan kabı bloklar açılmıyor.
- `temizle` komutunun kiriş uçlarını kolon merkezine yakalaması ve çakışık çizgi silmesi
  çıktı dosyasını değiştiren bir ürün kararıdır; isteğe bağlı yapılması kullanıcı kararı.
- G09 ikinci (farklı ofis) holdout adayı: ayar için kullanılmadı; GT işaretlenmeli.
- 21 gerçek dosya (varsayılan akış, bölgesiz) tur öncesi/sonrası: yalnız G09 değişti
  (dönüşüm hatası → analiz edildi). Diğer 20 dosyada sonuç aynı; SHA-256 ile kaynakların
  hiçbiri değişmedi. Not: bu akışta 21 dosyanın yalnız 4'ü birim kapısını geçiyor; bu
  karşılaştırma çöküş/gerileme kontrolüdür, doğruluk ölçümü değildir.

Test paketi: 719 passed (varsayılan), `-m gercek` 3 passed.

## 16. Dördüncü tur (otonom): bölgesiz analizde blok, tek-plan beyanı, ölçek sınırı

Yöntem önceki turla aynı: gerçek plan (G01 zemin, K100) metamorfik varyantları ve 21 gerçek
dosyanın varsayılan akışta önce/sonra karşılaştırması. Her düzeltmenin testi eski kodda
başarısız, yeni kodda başarılı olduğu ayrı bir kopyada doğrulandı.

| # | Hata | Gerçek kanıt | Düzeltme | Test |
|---|---|---|---|---|
| 1 | Bölgesiz tam pafta analizinde blok içindeki plan kayboluyor | G01 zemin bölgesiz: düz 17 dikey/24 kiriş; tek blokta 0 kiriş; iç içe blokta 0 eleman | Modelspace'te taşıyıcı INSERT (≥2 ayrık kolon ayak izi, bölge yoluyla aynı kural) varsa tüm pafta sınırsız bölge olarak düzleştirilir; `TASIYICI_BLOK_DUZLESTIRILDI` (BILGI); aks/etiket kaynak paftadan; kaynak üzerine yazma reddedilir | `test_bolgesiz_tam_paftada_bloga_sarili_plan_kaybolmaz`, `test_tasiyici_duzlestirmede_kaynak_uzerine_yazilmaz` |
| 2 | Düzleştirilmiş HATCH kolonlar birim kanıtı vermiyor | Sentetik 18 HATCH kolonlu taşıyıcı blok | Bölge/düzleştirme belgesinde INSERT'ten gelen HATCH'ler `insert` kökenli kanıt (tek bağımsız kaynak politikası korunur) | `test_sentetik_hatch_kolonlariyla_otomatik_birim_ve_analiz` (kolonların INSERT kökeni doğrulanır) |
| 3 | `--tek-plan` beyanında kiriş etiketi hiç eşlenmiyor (`ANALIZ_BOLGESI_YOK`) | G01 zemin: bölgeyle 25 etiket, beyanla 0 | Beyan = tüm çizim sınırları (%1 pay) bölge olarak; `TEK_PLAN_TUM_CIZIM_BOLGESI` (BILGI) | `test_tek_plan_beyani_tum_cizimi_bolge_olarak_analiz_eder` |
| 4 | K100 ×10 ölçekte kiriş çifti değişiyor (3. turda kök neden yok) | İki ray 20 cm aralıklı, uçları tam 20 cm kaydırılmış; uç kayması = sınır. ×1'de eşit, ×10'da 4,4e-14 bağıl fazla → tekil | Uç kapağı sınırına `eksen_uzat` ile aynı bağıl pay (1e-4 + ulp) | `test_kiris_cift_olcek_siniri.py` (gerçek koordinatlar) |

### Gerçek paftada sonuç
- Metamorfik: G01 zemin ve K100'ün 9 varyantının hepsinde dikey imza, kiriş imzası, etiket
  sayısı ve merkezler tabanla aynı (merkez sapması ≤ 3e-11). K100 ×10 istisnası testten kaldırıldı.
- G01 zemin (bölgesiz, cm): düz / tek blok / iç içe blok → 17 dikey, 24 güvenilir, 1 belirsiz kiriş;
  dikey ve kiriş imzaları aynı. Fark: kolon sembol bloklarındaki 2 HATCH düzleştirmede
  modelspace'e çıktığı için 2 ek `PERDE_HATCH_KATMANI_SECILMEDI` uyarısı (bölge yoluyla aynı davranış).
- G01 zemin: `--tek-plan` ile bölge seçimi aynı sonuç (17 dikey, 25 kiriş, 25 etiket).
- 21 dosya varsayılan akış (bölgesiz, birim otomatik) önce/sonra: 17 dosya aynı; 4 dosya değişti,
  hepsi gerçek taşıyıcı blok içeriyor (mimari/karma paftalar; plan 600–32 000 yapraklı bir
  INSERT içinde). G06: 1101 `KOLON_INSERT_COCUGU_DESTEKLENMIYOR` kayboldu, dikey 785→813.
  G04 ve G15: blok içinde gizli kalan geometri birim kanıtıyla çelişti → artık `BIRIM_DURDU`
  (önce yanlış kapsamda "cm" ile TAMAM). G07: yalnız durdurma mesajı değişti. Kaynakların
  SHA-256'sı değişmedi.
- G01 (cm zorlamalı, bölgesiz): çatı planı bir blokta (49 035 yaprak, LINE kolonlar); kolon
  101→103, güvenilir kiriş 154→155, belirsiz 922→947.
- Maliyet: taşıyıcı bloklu paftalarda düzleştirme süresi eklenir (G01 varsayılan 10→19 s).

### Açık kalanlar
- G02 (cm zorlamalı) eski ve yeni kodda 30 dk'yı aşıyor; performans incelenmeli.

### Bulgu handle'ları (aynı tur, ikinci commit)
Bölge/düzleştirme belgesinin handle'ları 1'den başlıyordu; bulgulardaki analiz handle'ı
kaynak paftada başka bir nesneye denk geliyordu (G01 zemin bölge analizi: 30 bulgudan 17'si,
hepsi `FIZIKSEL_ON_KONTROL_BIRIM_CELISKISI`). Düzeltme: analiz belgesi handle'ları kaynağın en
büyük handle'ının üstünden başlar (çakışma imkânsız); rapor sonunda kopyadan gelen handle kaynak
handle'a çevrilir (`detay.analiz_handle` korunur, blok içinden gelenlerde `kaynak_insert_handle`),
analizde üretilen nesneler için kaynak handle iddia edilmez (`ANALIZ_KOPYASINDA_URETILDI`).
Sonra: G01 zemin'de handle'lı 22 bulgunun 22'si kaynakta var. Testler: `test_bulgu_handle_kaynak.py`.
Doğruluk kontrolü (gerçek pafta): 22 bulgunun 22'si kaynakta COLUMN4 katmanındaki, raporlanan
dikey elemanın kendi kaynak konturuna (LWPOLYLINE) işaret ediyor.

Test paketi: 727 passed (varsayılan).

### Performans ve tekrarlanabilirlik (aynı tur, gerçek pafta G02 profili)
G02 (cm zorlamalı, bölgesiz) 30 dk'yı aşıyordu. cProfile (5–9 dk pencere) ile sırayla bulunan ve
giderilen darboğazlar; hepsi sonucu değiştirmeyen ön süzme/önbellek (asıl testler aynen):

| Fonksiyon | Sorun | Önce | Düzeltme |
|---|---|---|---|
| `ayri_kiris_etiketi_olan_parcalar` | Her parça çifti için tüm kiriş etiketleri tarandı, aynı parça tekrar tekrar | 174 / 197 s | Katman başına x-sıralı etiket indeksi + parça başına önbellek |
| `t_birlesim_kapagi_destekli` | Her uç için tüm destek çizgisi çiftleri (N²) | 13,5 s / çağrı | Yalnız uç noktalarına √2·tol içindeki çizgiler çiftlenir |
| `_kesit_baglam_kumesi` | Gruplar her kesit başlığı için yeniden kuruldu | 137 s | Gruplar bir kez; başlık yalnız zarf testinde |
| `_tasiyici_kontur_temas_kaniti` | 10 340 aday × tüm kontur | 106 s | Kontur kutusu + toleransı bir kez; kutu dışındakiler atlanır |
| `_dis_cevre_kontur_kaniti` | Her ray tüm kaynak çizgilerini taradı | 63 s (öz) | 3 ray boyu içindeki çizgiler, özgün sırayla |

Doğrulama: G01 zemin bölge raporu (868 KB JSON) bit düzeyinde aynı; G01 tam pafta (cm) özeti aynı,
süre 48 → 38 s.

**Tekrarlanabilirlik hatası (bu sırada bulundu):** K100 bölge raporu aynı girdiyle iki farklı
sonuç verebiliyordu (merdiven kanıtında seçilen basamak/sınır çizgisi farklı). Neden: aday
handle'ları bir `set` üzerinden geziliyordu; metin kümelerinin sırası Python'da çalıştırmadan
çalıştırmaya değişir. Üç kanıt fonksiyonunda gezinme adayın kendi handle sırasına sabitlendi.
Sonra: 13 çalıştırmada (sabit tohum 1–7, rastgele tohumlu yalıtılmış kip, tek/çok vaka) tek rapor.

**Sonuç:** G02 (cm, bölgesiz) önce 58 dk'da bitmemişti; şimdi 409 s'de tamamlanıyor (tepe bellek
2,4 GB, kaynak SHA-256 aynı). Kalan en büyük maliyetler: ezdxf ayrıştırma (~100 s, bizim kodumuz
dışında), taşıyıcı blok düzleştirme (~40 s), `_kesit_baglam_kumesi` içindeki aday×aday gruplama.
Not: bu paftada 9 014 belirsiz kiriş ve 4 351 eğik kiriş uyarısı çıkıyor; tam pafta (plan+kesit+detay)
için beklenen gürültü; doğruluk iddiası değildir, bölge seçimi gerekir.
`_kesit_baglam_kumesi` ikinci adım: adaylar 1°'lik yön kovalarına ayrıldı (tohum yalnız ±2 kovaya
bakar) ve aynı üyelerden oluşan gruplar bir kez bileşenlere ayrılır. G02 tam rapor (58 MB JSON)
önceki commit ile aynı (tek fark DWG dönüşüm geçici dosyasının bayt sayısı, analiz dışı);
416 → 382 s. G01 zemin ve K100 bölge raporları bit düzeyinde aynı.

### Birim kuralı ve eşik gürültüsü (proje sahibi kararı)
- Proje sahibinin (inşaat mühendisi) kararı: kullanıcı birimi açıkça seçmişse ve sıkı geometrik hipotez
  (≥5 bağımsız örnek, hepsi aynı birim aralığında) aynı birimi gösteriyorsa, tek çelişki başlık
  olduğunda fiziksel ön kontrol `KOSULLU_ON_TARAMA` olarak yapılır; `BIRIM_SECIM_BASLIK_CELISKISI`
  raporda kalır, ek olarak `BIRIM_BASLIK_SECIM_VE_GEOMETRIYLE_ASILDI` uyarısı yazılır.
  Önce: G01 zemin `--birim cm` ile ön kontrol hiç çalışmıyordu (21 dosyanın 17'si bu durumda).
- İlk çalıştırmada ortaya çıkan yanlış alarm: 30 cm kolon 29,99991 cm ölçüldü ve "TBDY 30 cm
  altında" uyarısı aldı. Eşikler sabit 1e-6 ham birim yerine sınırın %0,1'i (30 cm'de 0,3 mm)
  payla karşılaştırılıyor (kolon dikdörtgen/dairesel, perde kalınlığı ve oranı).
  Testler: `test_esik_toleransi.py`, `test_gercek_birim_kurali.py` (gerçek G01).

### GUI: tek ayrıştırma ve ezdxf Importer kaynak yazımı
- GUI paftayı görüntü için bir kez ayrıştırıyordu, analiz aynı dosyayı yeniden ayrıştırıyordu.
  G01 zemin (64 MB DXF, 2 409 blok tanımının yalnız 3'ü kullanılıyor) için ikinci ayrıştırma
  ≈660 MB ve 5,6 s. Artık bölge analizi GUI'nin yüklediği belgeyi okuyor (`kaynak_belge`, yalnız
  bölge yolu; bölgesiz kullanım reddedilir).
- Ölçüm (GUI offscreen, gerçek pafta): G01 DXF bölge analizi 8,2 s → 1,1 s, tepe bellek
  1369 → 953 MB. G01 DWG bölge analizi 34,1 s → 11,9 s. Rapor ayrı ayrıştırmayla aynı
  (DWG'de yalnız geçici DXF `output_bytes` farkı, önceden bilinen).
- Bunu denerken ezdxf 1.4.5 hatası bulundu: `Importer._duplicate_table_entry` kopyaya değil
  KAYNAK katman/çizgi tipi/stil kaydına `doc=hedef`, plotstyle ve malzeme handle'ı yazıyor.
  Önceden kaynak belge atıldığı için görünmüyordu; paylaşılan belgede ikinci analiz farklı
  sonuç veriyordu. `bolge._kaynak_tablolari_korunur` bu alanları içe aktarmadan sonra geri yazar.
  Test: `test_kaynak_belge_paylasimi.py` (düzeltme olmadan başarısız). `-m gercek` 4/4 geçti.
- GUI okunabilirlik: analiz sonrası kaynak çizim soluklaşır (Görünüm menüsünden kapatılabilir),
  görünüm bölgeye yaklaşır, en üstte düz dilde özet satırı, yükleme sonrası "sıradaki adım" ipucu.

### DWG: dönüşüm doğrulamasındaki okumayı yeniden kullanma
- ACadSharp çıktısı doğrulama için `ezdxf.readfile` ile okunuyor, ardından motor ve GUI aynı DXF'i
  ikinci kez okuyordu. `acadsharp_belge_hazirla` doğrulamada okunan (yalnız okunmuş) belgeyi döndürür.
- G01 DWG bölge analizi (eski/yeni, iki sıra, tek süreç): 43,4/43,3 s → 33,8/33,7 s; rapor ve aks
  raporu özetleri aynı (`59a9bf22…`, `bafdee61…`). Tepe bellek değişmedi (≈1,38 GB): iki okuma
  ardışık olduğu için zirve tek belge kadardı.
- Sonraki aday uygulandı: aşağıdaki bölüm.

### Kullanılmayan blok tanımlarını okumadan ayıklama (`pafta/dxf_onfiltre.py`)
- Ofis paftaları binlerce kütüphane bloğu taşıyor; G01'de 2 409 tanımdan 20'si çizimden erişiliyor.
  ezdxf hepsini belleğe alıyordu. Filtre DXF etiket metninde çalışır, kaynağı yalnız okur:
  isim (kod 2; başlıkta kod 1) ve işaretçi (320–369 hariç 330, 390, 480/481, 1005) ile hiçbir
  kökten erişilemeyen tanımları ve BLOCK_RECORD kayıtlarını ayrı geçici kopyadan çıkarır.
  Bir bloğa sahiplik zinciriyle (330) bağlı nesneler (SORTENTSTABLE, dinamik blok grafikleri)
  o bloğun parçası sayılır. Eşleşmeler etiket hizasıyla doğrulanır (koordinat "320" kod sanılmaz).
- Davranış korunur: otomatik katman tanıma ve kalibrasyon boyut sayımı çıkarılan içeriği
  ayrıca alır (`_ayiklanan_*`); DWG doğrulaması blok tür sayılarını etiket düzeyinde tüm
  tanımlardan sayar (ezdxf sayımıyla 17 dosyada aynı; VERTEX/SEQEND/ATTRIB ana nesneye ait).
- Kazanç %10'un altındaysa (isimle erişime dayalı üst sınır) filtre erken çıkar. Filtre alt
  süreçte çalışır: aynı süreçte boşaltılan ≈200 MB okuma sırasında yerleşik kalıyordu.
- Ölçüm, 17 gerçek DWG (eski/yeni, tek süreç): dönüşüm raporu, durum, otomatik katmanlar,
  çizilen içerik (katman×tür) ve blok içi boyut sayısı 17/17 aynı. Tepe bellek: G01 838→342,
  G04 1008→638, G05 540→173, G12 755→180, G16 570→195 MB; hiçbir dosyada artmadı. Süre çoğunda
  düştü (G12 12,8→7,6 s); en kötü G02 10,3→11,8 s (%11 ayıklanabilir, tarama maliyeti).
- Tam analiz raporu (G01 zemin DXF, G01 DWG bölge): analiz kopyası handle numaraları dışında
  aynı (numaralar görünüş sırasıyla normalleştirilince birebir). Eski taban, ezdxf'in okurken
  handle'sız SEQEND'lere verdiği numaralarla şişiyordu; yeni taban yine gerçek en yüksek kaynak
  handle'ının üstünde (DWG 501E8D < 502128). `-m gercek` 4/4 (505 → 326 s).
- GUI, G01 zemin: açılış 6,2 s / 765 MB → 2,0 s / 201 MB; analiz dahil tepe 953 → 399 MB.


## 17. Beşinci tur: makinedeki tüm gerçek paftalar (128 dosya) ve birim kapısı

Kullanıcının bilgisayarındaki 128 benzersiz gerçek dosya (118 DWG, 10 DXF; kodlar özel
`dogrulama/tum_paftalar_20261206/eslesme.json`) yeni bir kullanıcının yapacağı gibi tam pafta,
otomatik modda tek tek koşturuldu (`kosu.py`/`surucu.py`, sıralı, `nice`).

**İlk durum:** 0 çökme, 0 kaynak değişikliği; ama 128'in 126'sında analiz birim kapısında durdu.
Teşhis (`birim_teshis.py`):
- 96 dosyada `$INSUNITS=1` (inch) — AutoCAD imperial şablon kalıntısı; desteklenmeyen başlık
  geometri hipotezini hiç değerlendirmeden durduruyordu.
- 50 dosya Sta4CAD çıktısı: 1/50 kağıt ölçeğinde metre (30/70 kolon = 0,006 × 0,014 birim).
  Kullanıcı bir örneği ekranda doğruladı (antet 1/50, etiket "SB21 70/30"). Durmak doğru;
  ölçeği önermemek yanlıştı.
- 46 dosyada kolon katmanı adı tanınmıyor (ör. kalem katmanları PENC2/3/4, kolonlar "TER"
  katmanında tarama).

**Değişiklikler:**
- `birim.py`: desteklenmeyen başlıkta da aynı katı geometrik kurallar değerlendirilip
  `geometrik_birim_adayi` raporlanır; otomatik analiz yine durur. `kat.py`: açık kullanıcı
  biriminde geometri bulguları başlık türünden bağımsız; desteklenmeyen başlık, yalnız başlık
  kaynaklı çelişki sayılır (geometri + kullanıcı seçimi uyuşursa koşullu ön tarama).
- Yeni `etiket_olcek.py`: kapalı şekil (LWPOLYLINE/tek yollu HATCH) yanındaki "a/b" kesit
  yazısı ile ölçülen boyut, her iki kenarda %2 içinde ve **standart bir ölçeğe** (mm/cm/m ×
  1, 1/20…1/200) oturuyorsa eşleşme sayılır; ≥5 konumda tek ölçek ve rakipsiz → öneri
  (ölçek + kolon katmanı). Otomatik uygulanmaz: birim hatası öneriyi taşır, GUI sorar;
  kabul edilirse etiketle ±0,5 cm örtüşen kolonlar kalibrasyon referansı olur
  (`KULLANICI_GIRISI`, fiziksel doğrulama değil). Kiriş etiketinin (25/60) yanlış ölçek
  (4166–4285) üretmesi standart-ölçek şartıyla elenir.

**Ölçüm (128 dosya, önce → sonra):** analiz edilebilen 13 → 76 (2 otomatik, 70 etiket
önerisi, 4 geometri önerisi). Etiket önerisi çıkan her dosyada ölçek, bağımsız bilinen ölçekle
(geometri aralığı / antet) aynı; **yanlış ölçek önerisi 0**. Gerileme 0; aynı birimle koşan
dosyalarda kolon/perde/kiriş/aks sayıları birebir aynı. 70 etiketli analizin hepsinde fiziksel
ön kontrol `DEGERLENDIRILEMEDI` (ölçek çizimden okundu). `-m gercek` 4/4. Kaynak SHA 128/128 aynı.
Bu sayılar doğruluk değildir (GT yok); yalnız "analiz yapılabildi" ve tutarlılık ölçüsüdür.

**Açık:** 51 dosyada öneri yok (etiket uzak/farklı biçim, kolon şekli yok, hazır plan/detay
paftaları). Tam-proje dosyaları (G02: 7 kat + drenaj + detaylar + tablolar) tek plan sanılıyor:
788 s, 2,7 GB → plan bulucu ve çekirdek bellek işi (sonraki bölüm).

## §18 GUI performansı ve plan bulucu (2026-12-06, 5. tur)

**GUI (commit 82db958).** Ölçümler ekran dışı Qt, retina piksel haritası, kare süresi:
- Bütün projeyi taşıyan G02 için yakın zoom 16 → 4,4 ms, medyan 16 → 4,5 ms, uzak görünüm 23 ms.
- G01 ve P013'te gerileme yok.
- Kullanıcı ekranında P013'te 598 karenin hiçbiri 16 ms'yi geçmedi.
- G02 açılış belleği 1680 → 1439 MB.

Ne yapıldı:
- Ekranda 2 pikselden küçük yazılar çizilmiyor.
- Katman geometrisi uzamsal kutu piramidinde tutuluyor (kenar başına 64/16/4 hücre).
- Kalibrasyon yakalama dizini ilk kullanımda kuruluyor.
- Etiket ölçeği önerisi için onay penceresi eklendi.
- Katman listesine görünür onay kutusu eklendi.

G02 açılış süresinin dökümü:
- DWG→DXF dönüşümü 3,9 s;
- ezdxf okuma 5,4 s;
- sahne kurulumu yaklaşık 5,5 s.

Açık işler:
- G02 sahnesi hâlâ yaklaşık 700 MB tutuyor. Bunun bir kısmı, kayıtların içinde canlı tutulan sanal ezdxf varlıkları.
- Nesne rengi ve tarama dolgusu çizilmiyor.

**Plan bulucu (`pafta/plan_bolge.py`).** Bütün projeyi tek modelspace'te tutan dosyalarda her başlıklı çizim için bir bölge önerir. Kat planları çoğu zaman iki kopya halinde yan yana durur; drenaj, makine dairesi, tablolar ve kesitler de aynı dosyadadır. Yöntem:
- Başlıklar, medyandan büyük ve çizim türü adı içeren yazılardır.
- İlk geçişte yalnız "KALIP PLANI" başlıkları kolonları alır: her kolon, altında yatayda en yakın olan başlığa gider. Kaba kutu, x aks adımında 2,5 kattan büyük boşlukta bölünüp başlığa en yakın parçaya indirgenir.
- Kaba kutunun içindeki kolonlar o plana aittir. İçindeki "A-A kesiti" gibi yazılar kesit işaretidir, başlık sayılmaz.
- Plan sayılmak için en az 4 kolon gerekir.

Sonuç yalnız bir öneridir. GUI'de dosyada 2 veya daha fazla plan bulunursa "Plan" listesi görünür; seçilen planın bölgesi turuncu çerçeveyle gösterilir.

128 gerçek pafta üzerinde (özel; `dogrulama/tum_paftalar_20261206/plan_tara_v3.jsonl`):
- dağılım: 59 dosyada plan bulunmadı, 34 dosyada 1 plan, 35 dosyada 2–18 plan;
- hata 0, kaynak değişikliği 0, süre en çok 0,84 s.

G01 (5 plan) ve G02 (8 plan) çerçeveleri gözle incelendi:
- her kalıp planını kapsıyorlar;
- aplikasyon planlarını, tabloları ve detayları dışarıda bırakıyorlar.

Diğer dosyalar gözle denetlenmedi; ground truth yok, bu yüzden doğruluk oranı yazılmadı.

Bilinen sınırlar:
- Mimari "KAT PLANI" başlıkları da plan sayılıyor (G05, G14, G15).
- Başlığı olmayan dosyada öneri çıkmıyor.

**Seçili tek planın analizi (commit 9d06e7b, 80fbbf8).** G02'den bir kat planı cm ile analiz edildi: süre 34,6 → 19,2 s, tepe bellek 1509 → 1429 MB.

Yapılanlar:
- Bölgenin kesin dışındaki nesneler ucuz ve muhafazakâr kutularla eleniyor. OCS'deki (aynalı) yazı ve yaylı polyline gibi şüpheli durumlar tam yola düşüyor.
- Bölge dışındaki INSERT'ler patlatılmıyor.
- Bileşen boşluk aramasında, sonucu değiştiremeyecek kutu grupları atlanıyor.
- Kaynak notlar dikey sınıflandırmada bir kez okunuyor.
- LINE sınır kutusu doğrudan hesaplanıyor; G02'deki 226.896 çizgide ezdxf ile bit düzeyinde aynı.

Doğrulama:
- HEAD ile tam rapor karşılaştırması: geometri, sınıflar, sayılar ve kaynak handle'lar aynı.
- Farklar: dahili analiz-kopyası handle numaraları kaydı. Bölgenin tamamen dışındaki bir bloktan gelen "taşıyıcı blok/katman çakışması" uyarısı artık çıkmıyor; bu uyarı o bölge için yanlış alarmdı.
- İlk sürümdeki aynalı yazı hatasını `-m gercek` ayna varyantı yakaladı. Hata düzeltildi ve birim testiyle sabitlendi.

Kalan maliyetler (profilli ölçüm):
- tüm kaynak belge üzerinde bölge profili (`_extent`, diğer türler) yaklaşık 15 s;
- kiriş etiket eşleşmesi (`_text_kontrol_zarfi_wcs`) yaklaşık 6,5 s;
- dışarıdaki büyük blokların sınırları 3,6 s.

Tüm dosyanın tek plan olarak analizi (788 s, 2,7 GB) ölçülmedi. Plan seçici geldiği için o yol artık önerilmiyor.

## §19 Nesne rengi ve dolu tarama (GUI)

Ölçüm (6 gerçek pafta): varlıkların %48–94'ü kendi açık ACI rengini taşıyor (G06'da %14). GUI hepsini katman rengiyle çiziyordu ve AutoCAD görüntüsünden ayrışıyordu.

Artık:
- ACI ve true color doğrudan kullanılıyor; BYBLOCK, üst INSERT'in rengini alıyor; BYLAYER eskisi gibi katman rengini kullanıyor.
- SOLID taramalar dolu çiziliyor. Desenli taramalar eskisi gibi yalnız sınır olarak gösteriliyor.
- Yazılar da kendi renklerini alıyor.
- Renkler, arka planda okunur kalacak biçimde aynı kontrast ayarından geçiyor.
- Katman öğesi tek kaldığı için görünürlük kutucukları değişmedi; her hücre renk başına ayrı yol tutuyor.

Ek düzeltme: sahnenin en dış kenarındaki geometri (örneğin pafta çerçevesi) yarı açık hücre kırpması yüzünden kaybolabiliyordu. Katman sınırına %0,5 pay eklendi.

Maliyet: kare süresi G02 medyan 4,5 → 5,2 ms, G01 ve P013 değişmedi; G02 açılış belleği değişmedi.

P045 çıktısı kullanıcının AutoCAD tarifiyle karşılaştırıldı ve uyumlu: kirişler gri, aks üstündeki kısımları kırmızı, aks balonları sarı.

## §20 Etiket ölçeği: kolonun kendi etiketi, daha yakındaki kiriş etiketinin arkasında

Analiz edilemeyen 51 dosyanın içeriği okundu (en büyük yazılar ve katman adları; `ne_bu.py`).

Bunların çoğu kat kalıp planı değil:
- perde ve kiriş donatı detayları;
- metraj ve malzeme tabloları;
- kolon ve temel aplikasyon planları;
- mimari paftalar;
- çelik detaylar;
- boş bir dosya.

Bu dosyalarda durmak doğru.

Gerçek kayıp 7 Sta4CAD kalıp planıydı ("ZEMIN KAT KALIP PLANI (1/50)", katmanlar `COLUMN` ve `BEAM`). Bu planlarda kiriş etiketi `KZ02 (25/60)`, kolonun kendi `(70/30)` etiketi kadar ya da ondan daha yakındaydı. Eşleştirici yalnız en yakın yazıya baktığı için oran tutmuyor ve eşleşme kayboluyordu.

Değişiklik: arama yarıçapındaki yazılardan, iki kenarda da %2 içinde tutan ve standart ölçeğe oturan en yakın yazı alınıyor. Diğer kurallar aynı: en az 5 konum, rakipsiz ölçek, kullanıcı onayı.

128 dosyada eski ve yeni kod aynı belge üzerinde karşılaştırıldı (`etiket_karsilastir.py`):
- öneri sayısı 72 → 79;
- yeni öneri alan 7 dosyanın hepsi 1/50 metre; bu, kendi başlıklarındaki "(1/50)" ile ve 50 cm kolon geometrisiyle uyumlu;
- var olan önerilerden hiçbiri kaybolmadı ve hiçbirinin ölçeği değişmedi;
- yeni çelişki çıkmadı.

G16'da ölçek aynı kaldı, kolon katmanı `CAM`'dan `COLUMN4`'e geçti. `CAM` şekilleri iç içe 55×260 ve 49×254 cm dikdörtgenler, yani pencere çerçeveleri; bu katman önceden 122 sahte "kolon" veriyordu. `COLUMN4` 35×80 ve 50×50 kolonlar ile 30×180 perdelerden oluşuyor; şimdi 18 eleman çıkıyor ve bu sayı plan bulucunun saydığıyla aynı.

Uçtan uca: 8 dosyanın hepsi onaylı etiket ölçeğiyle analiz edildi (25–33 kolon), kaynaklar değişmedi.

Analiz edilebilen dosya sayısı 77 → 84 / 128. Bu bir doğruluk ölçüsü değildir.

Not: toplu koşunun "kaynak aks 0" değeri bir ölçüm yanılgısıydı. `benzersiz_kaynak_aks_sayisi` yalnız `aks_uret()` içinde doluyor, koşu ise yalnız `temizle()` çağırıyordu. `aks_uret()` ile kontrol edildi: P048'de 16, P045'te 14 kaynak aks çıkıyor; P045 görüntüsündeki balon sayısıyla uyumlu.

## §21 Pafta türü ipucu: kat kalıp planı olmayan paftalar

Analiz edilemeyen paftaların çoğu detay, tablo ya da aplikasyon paftası (§20). Bu paftalarda kullanıcı yalnız "birim belirlenemedi" mesajını görüyordu. Ayrıca bölge seçmeden analiz edilen 12 dosya da aslında kalıp planı değildi: kolon aplikasyon planları ve detay paftaları. Örneğin P054'te 141 "kolon" raporlanıyordu; kolon donatı detayları da kolon sayılıyordu.

`plan_bolge.pafta_turu_ipucu` paftanın kendi başlıklarına bakıyor (medyandan büyük, çizim türü adı içeren yazılar). Hiç kalıp planı başlığı yoksa ve detay, kesit, tablo, aplikasyon ya da metraj başlıkları varsa ipucu üretiyor. Kullanıldığı iki yer:
- **Birim kapısı durduğunda** ve etiket önerisi yoksa, mesaja "bu bir kat kalıp planı değil gibi görünüyor (ör. '…')" ekleniyor (`hata.pafta_turu_ipucu`).
- **Bölge seçilmeden ya da tek-plan beyanıyla tüm dosya analiz edildiğinde** rapora `PAFTA_TURU_KAT_PLANI_DEGIL_GIBI` uyarısı ekleniyor. Bölge seçilmişse eklenmiyor.

Analizin kendisi değişmiyor; bu yalnız açıklama.

128 dosyadaki etki (`tur_ipucu.py`):
- analiz edilemeyen 44 dosyanın 28'i ipucu alıyor; başlıklar perde ve kolon detayları, kesitler, aplikasyon planları ve donatı tabloları;
- analiz edilebilen dosyalardan 12'si uyarı alıyor; hepsi elle kontrol edildi ve gerçekten aplikasyon ya da detay paftası;
- "KALIP PLANI" başlığı olan hiçbir pafta ipucu almıyor;
- ipucu almayan 16 dosya başlıksız ya da başka biçimde (mimari, yabancı dilde detay, boş dosya).

## §22 GUI açılışı: görüntü geometrisi yükleyici iş parçacığında, yüklemede GC duraklatılıyor

G02 açılışının ölçümü (DWG, 205 494 nesne + 44 459 yazı, `nice`):
- DWG → DXF dönüşümü 4,0 s;
- ön filtre 2,2 s (G02'de 87 erişilemeyen blok tanımını, 7,2 MB / %11 çıkarıyor);
- ezdxf ayrıştırması 5,3 s;
- plan bulucu 0,8 s;
- sahne kurulumu 4,8 s. Sahne kurulumu ana iş parçacığındaydı ve pencere bu süre boyunca donuyordu.

Değişiklikler:
- **Görüntü geometrisi yükleyici iş parçacığında.** Nesne gezintisi, INSERT açma, yolların ve sınır kutularının hesabı ile yazıların konum, yön ve hizalama parametreleri artık `_collect_display` içinde, yükleyici iş parçacığında hazırlanıyor. Burada yalnız Qt değer türleri kullanılıyor (`QPainterPath`, `QRectF`). Sahne öğeleri ana iş parçacığında kuruluyor.
- **Yükleme süresince GC duraklatılıyor** (`_gc_paused`). Ayrıştırma milyonlarca uzun ömürlü nesne üretiyor ve her tam GC taraması bunların hepsini yeniden tarıyor; G02'de bunun maliyeti 1,7 s'ydi. Yüklemenin bıraktığı döngüsel çöp az (~80 bin nesne). Tek bir tam tarama, sahne kurulmadan önce yükleyici iş parçacığında yapılıyor; bu tarama sahne kurulumuna kalınca pencere ~1 s daha donuyordu. Koruma iç içe çağrılarda doğru çalışıyor ve GC'nin önceki durumunu, hata çıksa bile her zaman geri yüklüyor.

G02'de eski ve yeni kod karşılaştırması:

| | Eski | Yeni |
|---|---|---|
| Toplam açılış | 17,5 s | ~16 s |
| En uzun pencere donması | 4,8 s | 1,4 s |
| 0,2 s'yi aşan donmaların toplamı | 7,2–8,0 s | ~4 s |
| Tepe bellek | 1645 MB | 1652 MB |

Eşdeğerlik: G01, G02, G16 ve P045'te eski ve yeni sahne aynı. Kayıtların karması, yazıların konum, dönüşüm ve renk karması, katman ve desteklenmeyen nesne sayıları ve tam ekran görüntüsü piksel piksel karşılaştırıldı.

Kalan duraklamalar 0,3–0,7 s. Bunlar ezdxf'in büyük dosyayı tek C çağrısında çözmesinden ve tek tam GC taramasından geliyor.

Ön filtre: G02'de çıkarma ayrıştırmayı 5,0 s'den 4,6 s'ye indiriyor ve çıkarılan blokları belleğe hiç almıyor. Analizin 2,1 s'lik maliyeti çıkarma kararından önce ödendiği için, eşiği değiştirmek süre kazandırmaz, yalnız bellek kaybettirir. Kazanç ancak analizin kendisi hızlandırılırsa gelir; bu açık bir iş. Erişilebilirlik mantığı korunarak yapılmalı, çünkü yanlış bir hızlandırma kullanılan bir bloğu silebilir.

## §23 Analiz: yazı harf yolları her farklı metin için bir kez

Tek plan seçilmiş G02 analizinde (profilsiz ölçüm) en büyük aşamalar şunlardı:
- bölge önerileri: 5,6 s;
- kiriş etiket eşleştirme: 4,2 s; bunun 3,0 s'i yazı zarfı hesabı (`_text_kontrol_zarfi_wcs`, her TEXT'in harf şekilleri yola çevriliyor);
- `KatPaftasi.__init__`: 3,8 s;
- kesit notu bağlama: 2,6 s.

Yazı zarfı 12 977 kez isteniyordu. Bunlarda yalnız 9 618 farklı nesne ve 2 864 farklı (metin, font, boy, hizalama, uzunluk) birleşimi var.

Değişiklik: yerleştirilmemiş harf yolu bu birleşimle önbelleğe alınıyor, yerleşim matrisi her nesneye ayrıca uygulanıyor. Bu, `text2path.make_path_from_entity`'nin iki adımının aynısı. `transform` yeni bir yol döndürdüğü için önbellekteki yol hiç değişmiyor. Önbellek en çok 50 000 kayıt tutuyor.

Doğrulama:
- G01, G02, G16 ve P045'teki 48 236 TEXT'in zarfı ezdxf'in kendi hesabıyla birebir aynı.
- G02 tam plan raporu da aynı; tek farklar geçici klasör yolu ve DWG çeviricisinin çıktı boyutu (çevirici her koşuda birkaç bayt farklı dosya yazıyor).
- `-m gercek` geçiyor.
- Süre 18,9 s'den 17,2 s'ye indi.

Bırakılanlar:
- **INSERT sınırları:** 47 INSERT, 2,3 s. Blok kutusundan dönüşümle türetilen kutu, ezdxf'in dönüştürülmüş yaprak nesnelerden bulduğu kutuyla bit düzeyinde aynı değil (yay ve daire kontrol noktaları farklı aritmetikle çıkıyor).
- **GC duraklatma:** analizde yalnız %3 kazandırıyor, bellek riskine değmez.

## §24 Güncel kodla 128 dosya yeniden; ön filtre taraması; CI

**Toplu koşu (`sonuclar_v3.jsonl`)**
- Güncel `main` ile 128 dosyanın tamamı tek tek koşturuldu.
- Hata 0, kaynak değişikliği 0.
- Analiz edilebilen dosya sayısı 77 → 84:
  - etiket ölçeği onayıyla 78;
  - geometrik aday birimle 4;
  - otomatik 2.
- Durumu değişen dosyalar yalnızca §20'deki 7 Sta4CAD kalıp planı.
- README'de 76 yazıyordu. Bunun nedeni, özet betiğinin sonuçları dosya koduna göre toplamasıydı: eşleme dosyasında iki farklı dosya (SHA'ları farklı) aynı `G04` koduyla kayıtlı ve biri ötekinin üstüne yazılıyordu. Sayılar artık satır bazında hesaplanıyor. Eşleme dosyası değiştirilmedi.

**Ön filtre taraması**
- Kod satırı düzenli ifadeleri `(?m)^` yerine düz bir `\n` ile başlıyor; regex motoru artık satır sonları arasında atlayarak ilerliyor.
- 128 dosyada (DWG'ler yan süreçle dönüştürülerek) sonuç özetleri ve filtrelenmiş çıktılar eskisiyle bayt bayt aynı.
- Ön filtrenin toplam süresi 42,1 s'den 32,2 s'ye indi.
- Yeni testler: CRLF satır sonlu dosyalar ve grup koduna benzeyen değer satırları. İkisi de eski kodda da geçiyor.

**CI** (`.github/workflows/testler.yml`)
- Her push'ta Linux, Windows ve macOS'ta Python 3.14 ile, ayrıca Linux'ta Python 3.11 ile birim ve sentetik testler çalışıyor.
- Windows'ta ilk kez çalıştırıldı. İki taşınabilirlik sorunu çıktı ve düzeltildi:
  - `tools/benchmark.py` Unix'e özgü `resource` modülünü koşulsuz yüklüyordu;
  - bir test Unix dosya izni değeri (0o640) bekliyordu.
- Programın kendisinde Windows'a özgü bir hata çıkmadı. Gerçek paftalar CI'a gitmiyor.

## §25 H01 holdout: dikey sınıf ve kiriş ölçümü (kullanıcı GT'si, 2026-12-06)

**Kapsam:**
- Tek pafta, tek plan bölgesi.
- Geliştirmede kullanılan G01 ile aynı katman standardı.
- H01'e göre hiçbir ayar yapılmadı.
- Ham ölçüm: `dogrulama/benchmark/H01_v3.json`.
- Sınıflı GT kopyası ve ölçümü: `dogrulama/benchmark/H01_gt_tbdy2018.dxf`, `dogrulama/benchmark/H01_v3_tbdy2018.json`. Kullanıcının GT dosyası değişmedi.

**Dikey elemanlar**
- 5 FN noktası kullanıcı onayıyla dikey eleman değil (§14 notu).
- Bu düzeltmeyle 38 gerçek elemanın 38'i bulundu; yanlış tespit yok.
- Ortalama merkez hatası 8,7 cm.

**Kolon/perde sınıfı**
- GT türü, paftanın kendi kesit yazılarından okundu (her `SZnn` etiketinin yanındaki `(a/b)`). Programın kararından okunmadı.
- Ölçüt TBDY 2018 7.6.1.2: "Perdeler, planda uzun kenarının kalınlığına oranı en az altı olan düşey taşıyıcı sistem elemanlarıdır." Kaynak: Resmî Gazete 18.03.2018 sayı 30364 mükerrer, PDF s.147.
- Bu ölçütle 23 perde, 15 kolon çıkıyor:
  - 15 eleman 30/180 kesitli, oranı tam 6, "en az altı" olduğu için perde;
  - 8 eleman 260/30–497/30, açıkça perde;
  - 15 eleman 60/60–110/40, kolon.
- Programın sınıfı 38/38 eşleşmede doğru.
- Sınır durumu: 30/180'ler eşik değerinde. Ölçüt "altıdan büyük" olsaydı 15'i yanlış olurdu.
- Ekim 2026'da yeni bir Bina Deprem Yönetmeliği yayımlandığına dair haber var, ama metne ulaşılamadı. Bu ölçüm yalnız 2018 metnine göre.

**Kirişler** (GT: kullanıcının açıklık başına çizdiği 54 eksen çizgisi)
- Geometrik kirişler: 77 tespit, TP 53 / FP 24 / FN 1 (P 0,69, R 0,98).
- Bütün adaylar: 97 tespit, TP 53 / FP 44 / FN 1.
- Kiriş tespitinin zayıf yanı fazla tespit; kaçırma neredeyse yok.
- FP'lerin türü henüz incelenmedi. H01'e göre ayar yapılmayacak; inceleme yalnız tanı amaçlı olabilir.

**Kiriş FP ön tanısı** (tanı amaçlı, ayar yapılmadı; `dogrulama/benchmark/H01_kiris_fp.json`)

24 FP'nin uç ve konum dökümü:
- **13 konsol şeklinde:** bir ucu mesnette, öbürü boşta.
  - 12'sinin 120 cm yakınında `KZnn` kiriş etiketi var.
  - Kullanıcı GT'yi "mesnetten mesnede" işaretlediği için konsolları büyük ihtimalle işaretlemedi.
- **9 iki ucu da mesnette:** kolon veya perde. En yakın GT kirişten 4–9 m uzaktalar.
  - 4'ünün yanında `KZnn` etiketi var.
  - Bunlar GT'de atlanmış kirişler olabilir.
- **2 iki ucu da boşta:** GT kirişe 145 cm paralel, yanlarında `DZ` (döşeme) etiketi var. Muhtemel gerçek FP.

**Kullanıcı kararı (2026-12-06):** Kullanıcı 24 tespitin her birine AutoCAD'de `GTFP` komutuyla baktı. Cevaplar `dogrulama/benchmark/H01_fp_cevap.txt` dosyasında. Sonuç:
- 18'i gerçek kiriş, işaretlemede atlanmış;
- 6'sı konsol kiriş;
- yanlış tespit yok.

Ön tanıda "muhtemel gerçek FP" dediğim 2 tespit de gerçek kiriş çıktı (1 kiriş, 1 konsol). Etiket ve uç dökümüne dayanan tahmin bu ikisinde yanılmıştı.

Düzeltilmiş GT (54 + 24 = 78 kiriş açıklığı) ile geometrik kirişler: 77 tespit, TP 77 / FP 0 / FN 1.

**Yanlılık notu:** GT'ye sonradan eklenen 24 kiriş, kullanıcının programın tespitlerini görerek verdiği kararlardır. Kullanıcı programın bulmadığı kirişleri ayrıca aramadı. Bu yüzden FN sayısı (1) yalnız ilk, bağımsız işaretlemeye göre geçerli. Programın da GT'nin de atladığı kirişler bu ölçümde görünmez.

Ham sonuç (53/24/1) yukarıda olduğu gibi duruyor. `BELIRSIZ` güvenle verilen 20 ek aday incelenmedi.

## §26 G09 holdout (farklı ofis): ilk ölçüm (kullanıcı GT'si, 2026-12-06)

**Pafta:** İspanyolca statik pafta, metre birimli. 3.–7. kat kalıp planı işaretlendi. Bu paftaya göre hiçbir ayar yapılmadı. Sonuçlar `dogrulama/benchmark/G09_v1.json`, sınıflı GT kopyası `G09_gt_tbdy2018.dxf` (ikisi de özel).

**GT'nin hazırlanışı:**
- Kullanıcı 25 dikey eleman ve 57 kiriş işaretledi. Konsollar bu sefer işaretlendi; balkon konsolları "çık–git–dön" diye üç parça çizildi.
- Ham çizimden çıkan kontrol 6 işaretsiz kiriş çifti ve 1 şüpheli nokta gösterdi. Kullanıcı `GTKONTROL` komutuyla baktı:
  - 6 kirişi ekledi; toplam 63 kiriş.
  - Şüpheli nokta C şeklindeki asansör perdesi çıktı; yerinde kaldı.
- **Sınıflar:** 1 perde (C asansör perdesi) ve 24 kolon. Kolon kesitlerinin dış ölçüsü 50/50 ile 141/52 arası, oran en fazla 2,7. Sınıflama TBDY 2018 7.6.1.2 ölçütüyle yapıldı.

**Programa verilen katmanlar:**
- **Kolon:** `_E-Acotación`. Bu paftada kolonlar ölçülendirme katmanına çizilmiş; ayrı kolon katmanı yok.
- **Kiriş:** `VIGAS`.
- **Aks:** `Layer1`.

**Sonuç:**

| | GT | Tespit | TP | FP | FN |
|---|---|---|---|---|---|
| Dikey eleman | 25 | 26 | 25 | 1 | 0 |
| Kiriş (geometrik) | 63 | 46 | 46 | 0 | 17 |
| Kiriş (tüm adaylar) | 63 | 54 | 50 | 4 | 13 |

- **Dikey elemanlar:** Hepsi bulundu, 1 fazla tespit var. Ortalama merkez hatası 7,4 cm.
- **Sınıf:** Yalnız 8/25 doğru. 17 eleman `BELIRSIZ` kaldı; program sınıf vermedi.
- **Kiriş:** Yanlış geometrik kiriş yok, ama 63 kirişin 17'si kaçırıldı. H01'den farklı bir tablo: orada sorun fazla tespitti, burada kaçırma.
- **Genelleme:** Farklı ofisin paftasında dikey eleman bulma tutuyor. Sınıflama ve kiriş bulma zayıflıyor.

**Sıradaki iş:** 17 `BELIRSIZ` ile 17 kaçan kirişin nedenini tanı amaçlı incelemek. Düzeltme yapılırsa G09'a göre ayar sayılır. Bu yüzden düzeltmeden sonra G09 artık holdout olarak raporlanamaz; ya yeni bir holdout gerekir ya da bu açıkça yazılır.

**Kapsam kararı (kullanıcı, 2026-12-06):** Hedef Türkiye ve Avrupa paftalarıdır.
- G09 bu kapsamın dışında: farklı ülkenin çizim alışkanlıklarıyla hazırlanmış, kolonları ölçülendirme katmanında, Peru tarzı etiketler kullanıyor. Bu yüzden G09'daki uyumsuzluk bir hata sayılmıyor ve ona göre düzeltme yapılmıyor.
- G09 sonucu yalnız "kapsam dışı pafta" bilgisi olarak duruyor.
- Bundan sonraki holdout, farklı bir ofisten bir Türkiye veya Avrupa paftası olmalı.

## §27 P047 holdout (farklı Türk ofisi, `COLUMN`/`BEAM` standardı): inceleme modu (2026-12-07)

**Yöntem:**
- Paftada tek kalıp planı var: 3. Normal Kat, kağıt ölçeğinde 1/50. Ölçek etiket önerisinden alındı: 21 eşleşme, 1/50.
- **İnceleme modu:** Programın tespitleri DWG kopyasına AutoCAD LISP ile GT katmanlarına çizildi. Kullanıcı yanlışları silebiliyor, eksikleri ekleyebiliyordu.
- Kullanıcı hiçbir şeyi silmedi ve hiçbir şey eklemedi. Programın emin olmadığı 6 kiriş adayının 6'sına da "kiriş" dedi.
- **Bağımsız kontrol** (ham çizimden):
  - kolon katmanındaki 25 şeklin hepsinde nokta var, fazla nokta yok;
  - işaretsiz kiriş yüzü çifti yok;
  - 42 çizginin 3'ünün iki yanında kiriş yüzü bulunamadı. Bunlar yan yana iki çizgi olarak görünüyor. Kullanıcı resim ve AutoCAD üzerinde bakıp 3'ünün de gerçek kiriş olduğuna karar verdi; GT 42 kiriş.
- GT sınıfı kolon şeklinin kendi ölçüsünden çıkarıldı, ölçüt TBDY 2018 7.6.1.2. Sonuç 25 kolon, perde yok: 30/70 ×20, 34/72 ×4, 30/135 ×1.

**Sonuç** (`dogrulama/benchmark/P047_v1.json`):

| | GT | Tespit | TP | FP | FN |
|---|---|---|---|---|---|
| Dikey eleman | 25 | 25 | 25 | 0 | 0 |
| Kiriş (geometrik) | 42 | 36 | 36 | 0 | 6 |
| Kiriş (tüm adaylar) | 42 | 42 | 42 | 0 | 0 |

- **Sınıf:** 21/25 doğru. 4 kolon (34/72) `BELIRSIZ` kaldı; yanlış sınıf verilmedi.
- **Programın emin olmadığı adaylar:** 6 kiriş `BELIRSIZ` güvenle verildi ve kullanıcıya göre hepsi gerçek kiriş. Program burada fazla temkinli davranıyor.
- **Merkez hatası:** Anlamsız (~0). GT noktaları programın kendi noktaları olduğu için ölçülemiyor.

**Yanlılık:** İnceleme modunda GT programın çıktısından başlar. Program ile kullanıcının birlikte kaçırdığı bir eleman bu ölçümde görünmez; bunu ham çizim taraması kısmen kapatıyor. Bu sonuç körlemesine işaretlenmiş bir GT ile aynı ağırlıkta sayılmamalı.

## §28 P047'den çıkan iki düzeltme (2026-12-07)

P047 bu iki düzeltmede kullanıldığı için **artık holdout değil**. Sonuçları "düzeltme sonrası aynı pafta" diye okunmalı. Bağımsız doğruluk için yeni bir pafta gerekir.

**1. T birleşiminde üst üste binen karşı kiriş yüzü** (`pafta/kiris.py`)
- **Durum:** Bir kirişe yandan başka bir kiriş bağlanıyor.
  - Yakın yüz birleşim genişliği kadar kesik; program bunu zaten birleştiriyordu.
  - Karşı yüz iki LINE olarak çizilmiş ve parçalar birleşim genişliği (25 cm) kadar üst üste biniyor. Ortak uçları yok.
  - Bu parçalar birleştirme adayına hiç girmiyordu. Sonuç olarak kiriş tek çift olmadı; yüzleri 3 ayrı "belirsiz" tek çizgi adayı olarak çıktı.
- **Değişiklik:** Aynı katmanda ve aynı hatta olup en fazla bir kiriş genişliği kadar üst üste binen parçalar aynı yüz sayılıyor. Daha uzun örtüşmeler ve farklı katmanlar eskisi gibi ayrı kalıyor.
- **Testler:** 3 yeni test. Asıl test eski kodda düşüyor; iki koruma testi ikisinde de geçiyor.
- **Etki:**
  - P047: geometrik kiriş 36 → 38, belirsiz 6 → 0.
  - H01: geometrik kirişler aynı. Bir kirişin 3 tek yüz adayı, yüzlerin tam ortasında tek bir (yine belirsiz) adaya indi; toplam aday 97 → 95.

**2. Döndürülmüş dikdörtgen kolonlar** (`pafta/geometri.py`)
- **Durum:** P047'nin eğik kenarındaki 4 adet 30/70 kolon, köşe koordinatları DWG'de yuvarlandığı için kesin dikdörtgenden 10⁻⁵ bağıl (4 mikron) sapıyor. "Kesit ölçüsü doğrulanamadı" deniyordu.
- **Değişiklik:** Dikdörtgen toleransı 10⁻⁹'dan 10⁻⁴'e çekildi: 70 cm'de 0,07 mm, yaklaşık 0,006°.
- **Değişen test:** Mevcut eğik dörtgen testi 1 mikronluk bir kaymayı reddettiğini doğruluyordu. Bu değer çizim hassasiyetinin altında olduğu için test 0,1 mm'lik çizilmiş bir eğiklikle güncellendi; amacı (eğik dörtgeni reddetmek) korunuyor.
- **Yeni test:** P047'deki köşe değerleriyle döndürülmüş kolon testi. Eski kodda düşüyor.
- **Etki:** P047'de sınıf 21/25 → 25/25. H01 değişmedi.

**P047 ölçümü** (`dogrulama/benchmark/P047_v2_*.json`)
- **Kullanıcı GT'si (42 çizgi):** kiriş 38/0/4.
- **Düzeltilmiş GT kopyası** (`P047_gt_duzeltilmis.dxf`, kullanıcı dosyası değişmedi):
  - kullanıcının "kiriş" dediği 6 çizgi iki kirişin yüz çizgileriydi (aralarında 25 cm); bunlar 2 orta çizgiyle değiştirildi;
  - sonuç: dikey 25/25, sınıf 25/25, kiriş 38/0/0.
- Yanlılık notu §27 geçerli: GT inceleme modunda oluşturuldu.

## §29 Tam kod okuması ve ardından gelen düzeltmeler (2026-12-07)

**Kod okuması:** 25,5 bin satırın tamamı okundu. Kiriş bağlam yardımcıları (yaklaşık 2 bin satır) satır satır değil, karar noktaları üzerinden okundu. Ayrıntılı notlar özel `dogrulama/` altında. Bulunan hatalar aşağıda; her biri, eski kodda düşen bir testle doğrulandı.

**1. DWG köşe yuvarlaması bütün şekil yardımcılarında** (`pafta/geometri.py`, `pafta/perde.py`)
- §28'deki düzeltme yalnız dikdörtgen ölçüsünü kapsıyordu. Aşağıdakiler hâlâ 10⁻⁹–10⁻¹² sınırları kullanıyor ve yuvarlanmış döndürülmüş şekilleri reddediyordu:
  - L/U/T kesit okuyucusu; dikdörtgen kiriş poligonları da bundan geçiyor;
  - doğrusal ara köşe ayıklama;
  - perde ekseni.
- Ölçüm: 1/50 kağıt metresinde, 6 ondalığa yuvarlanmış, her açıda döndürülmüş 25/25, 30/70 ve L kesitlerde sapma boyutun 1,5·10⁻⁴'üne kadar çıkıyor (P047'nin kendisinde 5·10⁻⁵). Bu nedenle tek bir tolerans, boyutun 2·10⁻⁴'ü (70 cm'de 0,14 mm), artık hepsine uygulanıyor.
- Yerel eksen tek kenardan değil, kenar uzunluğuyla ağırlıklı ortalama yönden alınıyor. Yerel koordinatlar ortak kenar çizgisine oturtuluyor.
- Eğiklik testi 0,5 mm'ye çıkarıldı. 0,1 mm'lik bir eğiklik bu yuvarlamadan ayırt edilemiyor; bu bir ölçüm sonucudur, testi gevşetmek değildir.

**2. Aks açıklıkları ham birimdeydi** (`pafta/kat.py`)
- Açıklıklar ham koordinat farkının 0,1'e yuvarlanmasıyla hesaplanıyordu. Kağıt metresindeki 1/50 paftada her açıklık "0.1" çıkıyordu.
- Artık analiz biriminde (cm) raporlanıyor.

**3. Hata işaretlerinin birleşmesi** (`pafta/kural.py`)
- Çift işaret ayıklaması ham koordinatı 0,01'e yuvarlıyordu; kağıt ölçeğinde 50 cm'ye kadar ayrı işaretler tek işaret oluyordu.
- Artık 0,01 cm hücre kullanılıyor.

**4. Blok içindeki kolonlar** (`pafta/kolon.py`)
- Kapanış köşesi tekrarlanmış ya da kenarında ara köşe bulunan dikdörtgen, model alanında ölçülüyor ama blok içinde BELIRSIZ kalıyordu. Artık blok içinde de ölçülüyor.

**5. Komut satırı** (`temizle.py`, `aks.py`, `cli_olcek.py`)
- Kağıt ölçekli pafta komut satırında birim belirsiz diye duruyordu ve ilerlemenin yolu yoktu.
- Durma mesajı artık etiketten okunan ölçek önerisini gösteriyor. `--etiket-olcegi` bu öneriyi kullanıcı kalibrasyonu olarak kabul ediyor; bu fiziksel doğrulama değildir.
- `pafta-aks` açıklıkları cm yazıyor.

**Yanlış alarm:** "Kolon dışı kiriş ucu" sayacının yanlış saydığını düşünmüştüm. Denemede doğru çıktı: eksenler kolon merkezine kadar uzatıldığı için yalnız gerçekten boşta biten uç sayılıyor.

**Ölçüm (değişiklik sonrası)**
- Test takımı: 812 test geçti.
- Gerçek pafta metamorfik regresyonu (`-m gercek`): 4/4.
- H01: değişmedi (dikey 38/0/5, sınıf 23 PERDE + 15 KOLON, kiriş 53/24/1).
- P047 düzeltilmiş GT: dikey 25/25, kiriş 38/0/0.

**128 pafta, v3 → v4 (§28 düzeltmeleri)**
- Hiçbir kaynak dosya değişmedi. Yeni hata ya da durma yok.
- 54 paftada sayılar değişti, hepsi beklenen yönde:
  - 28 paftada BELIRSIZ olan elemanlar KOLON oldu;
  - 30 paftada tek çizgi kiriş adayı azaldı, geometrik kiriş arttı.

**Analiz yapılamayan 44 pafta**
- 44'ünde de etiket ölçek önerisi çıkmıyor ve plan bulucu yapısal kat planı bulmuyor.
- Başlık ve katmanlara göre hiçbiri yapısal kalıp planı değil:
  - detay, kesit ya da donatı paftası: 31;
  - merdiven detayı: 4;
  - mimari pafta: 3;
  - tek bloklu kalıp detayı: 6.
- Birim kapısının bunlarda durması doğru davranış.
- Kalıp planı olup da analiz edilemeyen pafta bulunmadı. Analiz edilen 84 paftanın 78'i etiket ölçeği kabulüyle, 4'ü aday birim seçimiyle, 2'si otomatik çalışıyor.

## §30 Avrupa katman sözlüğü ve İspanya paftaları (2026-12-07)

Kaynak: kamuya açık, ücretsiz İspanyol mühendislik sitesinden 7 gerçek DWG (E04–E10; eşleme
`dogrulama/eurocode_aday_20261207/`). İspanya EHE + CYPECAD; kolon katmanı `PILAR_RECT`.
Ayrıca E01 (Orta Doğu, döşeme donatısı), E02 (Vietnam, TCVN), E03 (ACadSharp exit=3) elendi.

**Değişiklik:** `pafta/katman.py` ESLESMELER'e es/pt/it/de/fr yapı terimleri (PILAR, PILASTRO, STUTZE,
POTEAUX; VIGA, TRAVE, BALKEN, UNTERZUG, POUTRES; PANTALLA, SETTO, VOILES; ACHSE, ASSE, EIXO) ve
it/de/fr görünüş sözcükleri (SEZIONE, SCHNITT, COUPE, ARMATURA…). Sözlük: `docs/terim_sozlugu.md`.
MURO (es) ve WAND (de) eklenmedi: 128 pafta karşılaştırmasında `MUROS`/`AR-MUROS` mimari duvardı.

**128 pafta etkisi:** tüm paftaların katman adları çıkarıldı (7205 katman), eski/yeni sözlük
kararları karşılaştırıldı → son sözlükle **0 değişiklik**; 128 kaynak SHA-256 aynı.

**İspanya paftaları (ayar yok, `--etiket-olcegi --yonetmelik EN1998-1`):**

| Kod | Önce | Sonra | Not |
|---|---|---|---|
| E04 | koştu (kolon katmanı SEC_CONTORNOS, yanlış) | aynı | etiket ölçeği kesit konturlarını seçiyor → açık sorun |
| E05, E06 | BIRIM_BELIRSIZ | BIRIM_BELIRSIZ; `--birim m` ile E05: 44 kolon + 8 belirsiz, E06: 13 kolon | başlık mm, geometri m: durmak doğru |
| E07, E09 | BIRIM_BELIRSIZ | BIRIM_BELIRSIZ | kolonlar 100×100 sembol kare, gerçek ölçü tabloda: durmak doğru |
| E08, E10 | BIRIM_BELIRSIZ | 16 kolon | kolon tablosu (cuadro de pilares), kat planı değil |

GT yok → doğruluk yüzdesi yazılmadı. Açık: E04–E10 için GT; E04'te etiket ölçeğinin kesit detayı
katmanını seçmesi; tablo paftasının kat planı olmadığını söyleyen ipucunun İspanyolca başlıklarla
(CUADRO DE PILARES, PLANTA) çalışması.

## §31 Etiket ölçeği: kesit/detay katmanları kanıt sayılmaz (2026-12-07)

E04'te etiket ölçeği kolon katmanı olarak `SEC_CONTORNOS`'u (CYPECAD kesit konturları) önerdi:
kiriş kesitlerinin "30x45" yazıları kesit dikdörtgenleriyle eşleşiyordu. Detaylar planla aynı
ölçekte çizilmek zorunda değil; bu eşleşmeler planın ölçeği için kanıt değil.

**Değişiklik:** `katman.kesit_detay_katmani_mi` (SEC/KESIT/DETAY/SECTION/CORTE/SEZIONE/SCHNITT/COUPE…;
`GORUNUS_EKLERI`'nden bilerek dar: Türk ofislerinde "GOR 02" kalem katmanları plan geometrisi
taşıyor). `etiket_olcek_onerisi` bu katmanlardaki şekilleri eşleştirmede atlar; adı kolon diyen
katman (`COLUMN_DET3`) atlanmaz. Arama hücresi yine bütün şekillerden hesaplanır.

**Ölçüm (128 + E04–E10, eski/yeni öneri bayt bayt):** üç deneme yapıldı.
1. Görünüş katmanlarının hepsini dışlamak: 14 fark. P051–P057'de kolon katmanı `COLUMN_DET3` → `0`
   (kötüleşme); G03/G06/G08/G09/G15/G16/G20'de hücre boyu değiştiği için sayılar oynadı.
2. Adı kolon diyen katman korunup hücre tüm şekillerden hesaplanınca: 3 fark (G06 416→400,
   G16 31→28: "GOR" kalem katmanları doğru ölçeği destekliyordu).
3. Yalnız kesit/detay sözcükleri: **1 fark, E04 ONERI(SEC_CONTORNOS) → YETERSIZ**; 134 paftada
   öneri aynı. E04 artık güvenli biçimde durur (birim seçilirse analiz edilir).

## §32 Pafta türü ipucu ve plan bölgeleri: Avrupa dillerindeki başlıklar (2026-12-07)

`plan_bolge._TUR_KELIMELERI` es/it/de/fr başlık sözcükleriyle genişletildi. Tablolar yalnız kolon
tablosu adıyla tanınır ("CUADRO DE PILARES", "Stützentabelle", "tableau des poteaux"…), çünkü
"CUADRO DE CARACTERISTICAS" plan paftalarındaki malzeme tablosudur. Plan sözcüğü PLANTA/PIANTA/
…PLAN/GRUNDRISS'i de kabul eder; `_sade` diğer aksanları atar (SECCIÓN → SECCION). Türkçe davranış
aynı (test).

**Ölçüm (128 + E04–E10, ipucu ve plan bölgeleri eski/yeni):** 5 fark.
- E08, E10: "kat planı değil gibi (CUADRO DE PILARES)" — doğru; önceden tablo kesitleri 16 kolon diye
  sessizce raporlanıyordu, şimdi raporda `PAFTA_TURU_KAT_PLANI_DEGIL_GIBI` uyarısı var.
- E04: tek başlık "Despiece de vigas" (kiriş açılımı) → ipucu; doğru.
- G10: "PLANTA DE CIMENTACION" artık plan bölgesi önerisi; iyileşme.
- G09 (kapsam dışı): tek tanınan başlık "DETALLE DE ALIGERADO" → ipucu. Pafta karma: kiriş donatı
  detayları + Latin Amerika başlıklı planlar ("LOSA ALIGERADO", "CIMENTACION", plan sözcüğü yok).
  İpucu yarı doğru (bölge seçilmeden sayım detayları da içerir). G09'a göre ayar yapılmadı; yalnız
  uyarı metni, analiz değişmedi.

## §33 Bulgu: birim kapısı LINE döngüsü kolonları kanıt saymıyor (2026-12-07, düzeltilmedi)

`birim._birim_kanitlari` yalnız LWPOLYLINE dikdörtgen, CIRCLE ve blok HATCH'ini sayar; kolon tespiti
(`kolon._dikdortgen_line_donguleri`) ise dört LINE'lık dikdörtgenleri de kolon adayı yapar.
Ölçüm (128 + E04–E10, otomatik KOLON katmanlarında; kanıt / LINE döngüsü):
- TR: 23 paftada LINE döngüsü var, hepsinde polyline kanıtı da var (1–15 döngü; 6–696 kanıt);
  istisna G05: kanıt 0, döngü 3.
- İspanya CYPECAD: E04 0/22, E05 0/44, E06 0/13, E07 0/16, E09 0/16 → birim kapısı her zaman durur.
Risk: döngüleri kanıta katmak E07/E09'daki 100×100 sembol kareleri mm kabul edip 10 cm kolon
raporlatabilir. Ayrıca `SEC_DIM_PILAR` (kesit ölçü katmanı) otomatik KOLON seçiliyor
(`_katman_baglam` SEC kısaltmasını bilmiyor). Uygulama planı `docs/yol_haritasi.md` P0.

## §34 Birim kapısı: yalnız çizgi dikdörtgeni olan kolon katmanları (2026-12-07; §33'ün çözümü)

**Deneme 1 (geri alındı):** LINE dikdörtgenlerini her zaman birim kanıtına katmak. 135 paftada 28 fark:
E07'nin 100×100 kareleri cm kabul edildi (1 m kolon raporu riski); G15 doğru "cm" kararını kaybetti;
P036/P073/P105/P106/G07/G12/G16'da kolon katmanındaki çizgi dikdörtgenleri (etiket kutuları, detay
parçaları) ölçümü kirletip geometrik adayı sildi.

**Deneme 2 (uygulandı):** `birim._cizgi_dongusu_sonucu` yalnız kolon katmanlarında başka hiçbir kanıt
(polyline/daire/blok taraması) yoksa çalışır; birim SEÇMEZ ve aday VERMEZ; `BIRIM_YALNIZ_CIZGI_KOLON`
koduyla durur ve ölçülen kısa kenarı üç yorumla söyler ("mm ise 10 cm, cm ise 100 cm, m ise 10000 cm";
"kolonlar sembol de olabilir"). "Hepsi aynı ölçüde" sembol kanıtı sayılmadı: E05'te 44 özdeş kare
gerçek 0,3 m kolon, E07/E09'da 100'lük kareler sembol; geometri ikisini ayıramaz.
Ölçüm: 135 paftada 6 fark — G05 (3 döngü, yine durur), E04–E07, E09: yalnız durma nedeni değişti;
**hiçbir paftada birim kararı değişmedi**. Kolon katmanı bilinmiyorsa çizgiler taranmaz.

**Kesit katmanları:** `_katman_baglam` SEC/SECC/SECT'i görünüş sayar (`SEC_DIM_PILAR`, `SEC_DIM_VIGA`
artık otomatik kolon/kiriş katmanı değil); 128 paftanın 7205 katmanında 0 değişiklik.

**İspanya sonuçları (`--birim m`, EN1998-1):** E04 22 kolon + 4 belirsiz (önce `SEC_CONTORNOS`'tan 41
sahte), E05 44 + 8, E06 13. GT yok. Testler 1348; `-m gercek` 4/4 (313 s); kaynak SHA-256 aynı.

## §35 İspanya paftalarında kolon ölçümü: yazarın kolon etiketleriyle (2026-12-07)

Referans: çizen mühendisin plandaki kolon etiketleri (`PILAR_REF` katmanı, P1…Pn); motordan bağımsız.
Eşleştirme: her etiket en yakın motor dikey elemanına (≤ 6 × medyan kolon boyu), bire bir.
`REF_REFERENCIA` etiketleri kiriş açılımlarındaki çapraz referanslar olduğu için dışarıda.
Birim kullanıcı seçimi (E04/E06 m; E07/E09 cm, kolonlar sembol kare — yalnız konum ölçüldü).

| Pafta | Etiket | Motor KOLON | Eşleşen | Kaçan | Etiketsiz fazla |
|---|---|---|---|---|---|
| E04 | 24 | 22 | 22 KOLON + 2 BELIRSIZ | 0 | 2 BELIRSIZ |
| E06 | 13 | 13 | 13 | 0 | 0 |
| E07 | 16 | 16 | 16 | 0 | 0 |
| E09 | 16 | 16 | 16 | 0 | 0 |

E04'teki P14/P25 betonarme değil çelik kolon: her biri iki 80×45 profil (UPN 80; paftada "Acero en
perfiles: A42"). Motor ikisini de "kesit ölçüsü doğrulanamadı" ile BELIRSIZ bırakıyor (doğru), ama
her profili ayrı eleman sayıyor (4 BELIRSIZ = 2 çelik kolon). E05 kolon detay paftası (plan etiketi
yok; P3/P14 başlıkları ve "Pilares que terminan en"), 52 aday kat planı değil; başlıkları ipucu
sözlüğüne takılmıyor.

**Dürüstlük notu:** E04–E10 §30–§34'teki genel düzeltmelerde gözlem kaynağıydı (her değişiklik
128 paftada ölçüldü, bu paftalara özel eşik yok), ama artık saf holdout değiller. Betonarme kolon
tespiti bu 4 planda 67/67, yanlış kolon 0; doğruluk iddiası için yeni bir AB paftası gerekir.
Açık: (1) çok profilli çelik kolonun tek eleman sayılması, (2) E05 gibi kolon detay paftasının
tanınması, (3) kiriş ölçümü (VIGAS katmanı, kiriş etiketleri).

## §36 Yeni TR holdout T01–T18: ilk ölçüm ve iki düzeltme (2026-12-07)
Kaynak: internette eğitim amaçlı paylaşılan 18 TR statik pafta (özel, `dogrulama/tr_holdout_20261207/`,
kodlarla). Motor 7c9d920'da donduruldu, kod değiştirilmeden önce ölçüldü. Kaynak SHA 18/18 aynı.

**Bulgular (ayar yapılmadan):**
1. **Kalem katmanlı paftalar.** 18 paftanın çoğunda katmanlar eleman adı değil kalem adı (PENC2,
   PENC3, PENC4, OLCU, DONATI). `katman_tani` KOLON/KIRIS bulamıyor; plan bölgesi bulucu kolon
   katmanı olmadan plan çıkaramıyor (17/18 paftada 0 plan). **Kiriş tüm TR holdout'ta 0**: kiriş
   katmanı yok. En büyük açık budur; geometri/etiket temelli katman önerisi gerekir (P0'a eklendi).
2. **inch başlıklı kağıt ölçeği** (INSUNITS=1): T07, T16, T17, T18 bütün pafta koşusunda durur; etiket
   ölçeği önerisi yok (T16: kolon etiketi değil yalnız kiriş etiketi "K301 (25/50)").
3. T09 (adlandırılmış katmanlar): yazarın S etiketleriyle ilk planda 28 etiketin 9'u eşleşti;
   kolonların çoğu COLUMN4 katmanında dört LINE, etiket ölçeği ise PENC4'ü seçiyor. Ölçüldü, ayar yok.
4. **Hata (düzeltildi):** T05 (mimari pafta) etiket ölçeği "70 x 90 masa", "50/50 KOMODIN"
   yazılarını kolon etiketi sayıp `tefriş` katmanını önerdi; kabul edilince 323 "KOLON".
   Düzeltme: ölçü dışında dört harften uzun ve yapı elemanı sözlüğünde olmayan kelime içeren yazı
   etiket sayılmaz (`etiket_olcek._eleman_etiketi_gibi`). 128 + E04–E10 + T01–T18'de değişen 4
   pafta: T05 ONERI→YETERSIZ; G10/T04/T07 zaten YETERSIZ, eşleşme sayısı düştü. Başka değişim 0.
5. T01 (detay paftası) etiket ölçeği "K102 (25/60)" kiriş kesit taramalarını kolon sandı; pafta türü
   ipucu "kat planı değil" diyor, düzeltme yapılmadı (ölçüldü, açık).

**Diğer düzeltme:** CYPECAD `ARM_DENTRO_VIGA` (kiriş donatısı) E06'da KIRIS katmanı seçiliyordu;
`ARM` görünüş/donatı bağlamına eklendi. 7205 katmanda etki 0.
**Denenip geri alınan:** plan bulucuya etiket ölçeğinin kolon katmanını eklemek. Kalem katmanlı
T03/T16'da plan çıkarmadı, yalnız holdout T09'da plan sayısını 1→4 yaptı → holdout'a ayar olurdu, geri alındı.
Testler 1350 geçti, `-m gercek` geçti.

## §37 Kalem katmanlı Sta4CAD paftaları: LINE kolonları, işaret noktaları, kiriş katmanı (2026-12-07)
**Önemli düzeltme (§36'ya):** T01, T02, T03, T16, T17 ve T18, 128'lik setteki P013, P014, P015, P008, P006
ve P001 ile bayt bayt aynı (SHA-256). Bağımsız TR holdout yalnız **T04–T15** (12 dosya; T11–T14 tek
proje). Bu bölümdeki geliştirmeler 128'lik setteki paftalarla yapıldı; T04–T15'e göre ayar yok.

**Sorun.** 128 paftanın 54'ünde kolon ya da kiriş adlı katman yok. Bunların çoğu Sta4CAD kalem katmanlı
çıktı (PENC2/PENC3/PENC4, OLCU, DONATI). Kolonlar dört ayrı LINE (kalıp planında PENC4, aplikasyonda
PENC3/COLUMN_DET3); kirişler PENC3'te iki paralel çizgi; kağıt ölçeğinde metre + inch başlık. Etiket
ölçeği yalnız polyline/tarama okuduğu için öneri yoktu → analiz hiç yapılmıyordu.

**Değişiklikler.**
1. `etiket_olcek`: dört LINE dikdörtgeni şekil sayılır, **yalnız** polyline/tarama öneri vermezse
   (ilk denemede her zaman eklemek 11 paftada geçerli öneriyi 1/20–1/25 detaylarla CELISKILI yaptı;
   geri alındı). 153 dosyada: 21 YETERSIZ→ONERI, başka değişim 0.
2. `kolon._kucuk_daireleri_ayir`: aynı katmandaki dikdörtgen kolonların kısa kenar medyanının dörtte
   birinden küçük daire kolon sayılmaz (BILGI `KOLON_KUCUK_DAIRE`; kaynak nesne korunur). Neden:
   aplikasyon planlarında kolon katmanında 0,6 mm işaret noktaları (1/50'de 3 cm) "KOLON" raporlanıyordu
   (P050: 33 nokta + 16 gerçek kolon). Birimden bağımsız; en az 3 dikdörtgen örnek ister.
3. `kiris_etiket.kiris_katmani_onerisi` (yeni): kabul edilen ölçekte "K301 (25/50)" etiketinin yanında,
   etikete paralel ve etiket genişliği kadar aralıklı iki çizgi taşıyan katmana oy; ≥5 oy ve ≥%60 pay →
   öneri. Yalnız kiriş adlı katman yoksa ve kullanıcı seçmediyse; ölçekle birlikte kullanıcıya gösterilir
   (GUI sorusu, CLI `--etiket-olcegi`). P008: 30 etiketten 28'i PENC3.
4. `plan_bolge`: plan bulucu dört LINE dikdörtgenini kolon sayar; kolon adlı katmanda hiç şekil yoksa
   etiket ölçeğinin kolon katmanını kullanır (adlı katmanın yerine asla geçmez). 153 dosyada 63 fark:
   kalem katmanlı P001/P007/P008/T16/T18 ilk kez plan buldu; adlı katmanlı paftalarda plan sayısı aynı,
   plan başına kolon biraz arttı (LINE ile çizilmiş kolonlar; motor bunları zaten sayıyordu; ör. P063
   44→48); G12'de bir kalıp planı daha bulundu; GT paftaları (H01, P047) değişmedi.
5. `plan_bolge`: "*", "NOT", "NOTA", "NOTE", "HINWEIS" ile başlayan metin başlık değildir. Etki: E06'da
   "* El forjado lleva los negativos…" notu plan sanılıyordu (kalktı); diğer 8 farkı yalnız DIGER bölge sayısı.
6. `kat`: bölgede kolon etiketi 5'ten azsa ölçek paftanın tamamındaki etiketlerden alınır, kalibrasyon
   referansı yalnız bölge içindeki (en az 2) aynı ölçekli kolonlardır; başka çizimin ölçeği bölgeye
   uygulanmaz (mevcut güvenlik kuralı korunur). P007'nin 4 kolonlu planı artık analiz ediliyor.

**Ölçüm (yazarın etiketleriyle; plan bölgesi seçili, ölçek etiketten kabul):**

| Pafta / plan | S etiketi → eşleşen kolon | Etiketsiz fazla | K etiketi → etiketle eşleşen kiriş | Belirsiz kiriş |
|---|---|---|---|---|
| P001 bodrum | 22 → 22 | 0 | 27 → 17 | 236 |
| P007 1. kat (a) | 12 → 12 | 0 | 3 (katman önerisi için az) | 0 |
| P007 1. kat (b) | 4 → 4 | 0 | 0 | 0 |
| P008 3. normal | 12 → 12 | 0 | 18 → 15 | 8 |
| P008 1. normal | 12 → 12 | 1 PERDE_ADAYI | 12 → 12 | 14 |

Kolon: bu 5 planda 62/62, yanlış kolon 0 (bu paftalar geliştirmede kullanıldı; holdout değil).
Kiriş: etiket eşleşmesi 44/60; P001'deki 236 belirsiz aday gürültü. **Açık:** (a) P001 kiriş gürültüsü
ve eşleşmeyen 10 etiket; (b) P008'deki etiketsiz PERDE_ADAYI; (c) aplikasyon paftalarında (P003, P050…)
1/50 plan ile 1/25 detay aynı katmanda, bölgesiz analizde kolonlar iki kez sayılıyor; (d) PANEL_DET
katmanlarındaki perdeler açık çizgi çifti (çizgi aralığı 24 cm, etiket 30 cm), perde bulunmuyor; PANEL
katman sözlüğüne eklenmedi. 128 pafta toplu koşu v7: 19 fark (hepsi yukarıda), kaynak değişimi 0,
toplam süre 32,0 → 28,7 dk. Testler 1357 geçti, `-m gercek` geçti.

## §38 Hız 1. adım, kiriş etiketi gövde ortası, yedi dilde motor iletileri ve kılavuz (2026-12-07)

**Hız (kullanıcı: "optimizasyon programın en önemli yanlarından biri olmalı").** G02 profili (cProfile, 1082 s):
`_dikey_siniflandir` 483 s; `_dikey_sekil_kodu` 2,97 milyon kez çağrılıyordu (her etiket × her aday), kiriş–dış
hat mesafesi (`segment_poligon_mesafesi`) 8,9 milyon kez.
- `kat.py`: dış hat şekil kodu aday başına bir kez hesaplanıyor (önbellek). Kiriş–dış hat bağında, dış hattın
  sınırlayıcı kutusuna raporlama sınırı + pay kadar yaklaşmayan kiriş parçası atlanıyor (Liang–Barsky,
  `baglam.line_intersects_box`). Kutuya uzaklık, poligona uzaklığın alt sınırı olduğu için hiçbir bağ kaybolmaz.
- `profil.py` `_beam_polygon_links`: aynı ön eleme; ölçek ve tolerans döngü dışına alındı.
- Doğrulama:
  - P073 eski/yeni: 218 s → 122 s, `ozet` aynı. Çıktı DXF'in 5,3 milyon satırından yalnız 5'i farklı
    (zaman damgası, GUID).
  - Tam test ve `-m gercek` geçti.
  - 128 pafta v8 → v9: **0 fark, 0 kaynak değişimi**. Toplam süre 1950 s → 1299 s.
    G02 697 → 376 s; P105 195 → 109 s; P073 192 → 109 s; P106 184 → 94 s.
- Sıradaki pahalı adımlar (G02): `_merdiven_baglam_kaniti` 95 s (9.599 çağrı × tüm kaynak çizgiler),
  `_parcalari_ve_ciftleri_bul` 99 s, `section_supported_fragment_continuation` 54 s,
  `link_hatch_and_carrier_evidence` 158 s, ezdxf okuma 43 s, kayıt 35 s.

**Kiriş etiketi gövde ortası (`kiris.py`).** Hizalamasız TEXT ve alt hizalı MTEXT'te ekleme noktası yazının
tabanındadır. Kiriş bandının içine yazılmış etiketin tabanı bandın dışına düşebiliyordu. Artık metin
yüksekliğinin yarısı kadar yukarıdaki gövde ortası da deneniyor.
- P001 bodrum: etiketle eşleşen kiriş 17 → 19 / 27 (KB17, KB26).
- 128 pafta v7 → v8: 0 fark.

**Diller.**
- Motor iletileri de/fr/it/es/sv (425/425) yazıldı. Testler: kapsam, yer tutucu, sabit terim (kolon, perde,
  kiriş, katman karşılıkları), Türkçe harf kalmaması.
- Arayüz dili motor dilini de seçiyor.
- "bağ kirişi" çevirisi genel kiriş sözcüğünü içerecek biçimde düzeltildi: poutre de chaînage /
  trave di collegamento (cordolo) / viga de atado (zuncho).
- Qt'nin kendi metinleri (standart düğmeler, dosya penceresi) `qtbase_<dil>.qm` ile çevriliyor. Önce yalnız
  İngilizceydi.
- Terim kaynakları `docs/terim_sozlugu.md`:
  - İsveççe pelare/vägg/balk: Chalmers tezi;
  - İtalyanca: NTC 2018 kararnamesi;
  - Fransızca EC8 perde tanımı "lw/bw supérieur à 4": ULiège.

**Kılavuz.**
- Yardım → Kullanım kılavuzu (F1): yedi dilde 15 bölümlük kılavuz, `gui/kilavuz/`. Menü adları kataloglardan,
  CLI seçenekleri `temizle.py`'den, eşikler `pafta/yonetmelik.py`'den alındı (test eşikleri profillerle
  karşılaştırıyor).
- Kısayol penceresi iki sütunlu tablo; hızlı başlangıç numaralı adım + not kutusu, arayüz adları kalın.
- Açık: İsveççe katman adları (PELARE/BALK/VÄGG) katman sözlüğünde yok. Ana dili konuşan mühendis incelemesi yok.

## §39 Hız 2. adım, arayüz kontrol araçları, hata günlüğü, nervürlü döşeme kirişleri (2026-12-07)

**Hız 2. adım (`kiris.py`).**
- `_hatil_baglam_kaniti`: belgede "HATIL" bağlamlı yazı yoksa erken çıkış; çözülmüş handle → çizgi
  haritası bir kez kuruluyor (her çağrıda tüm çizgiler taranıyordu).
- `_merdiven_baglam_kaniti`: uç noktaları sıralı dizin (bisect); yalnız aday kutusuna değen çizgiler.
- `section_supported_fragment_continuation`: tanık ray adayları ızgaradan; tanık sayısı sıradan bağımsız.
- Doğrulama: P001, P073, G06, P105, P106, G02 eski/yeni `ozet` aynı; çıktı DXF'te yalnız 6 satır farklı
  (zaman damgası, GUID). 128 pafta v9 → v10: **0 fark, 0 kaynak değişimi**, toplam 1299 s → 1110 s;
  G02 376 → 238 s, P105 109 → 93 s, P106 94 → 79 s.

**Arayüz.**
- Durum çubuğu motor aşamasını gösteriyor (okuma, kolon, kiriş, perde, sınıflandırma, kayıt, aks) ve
  süreyi dk/sn yazıyor. Motor: `KatPaftasi(ilerleme=...)`, `ILERLEME_ASAMALARI`; geri çağrı hatası
  analizi etkilemez (test).
- F3 / Shift+F3 ve iki düğme: görünür belirsiz satırlar arasında sırayla gezinme, sonda başa döner.
- "Kontrol" sütunu: doğru (✓) / yanlış (✗), Ctrl+1/2/0 ve sağ tık. `gui/kontrol.py`, çizimin
  SHA-256'sı + kategori + handle; dosya adı ve içerik yazılmaz; atomik kayıt; bozuk dosya yok sayılır.
- Hata günlüğü `gui/gunluk.py`: yakalanmamış istisna (ana ve iş parçacıkları) `hatalar.log`, sert
  çökme `faulthandler` ile `cokme.log`. Açık çizimin yolu/adı `<drawing>`, ev klasörü `~`.
- Yedek veri klasörü platforma göre (APPDATA / Application Support / XDG).
- CI: 2120f33'te Windows, Linux 3.11 ve 3.14 geçti; macOS işi GitHub kapasitesi nedeniyle hiç
  başlamadı ("job was not acquired by Runner"), test hatası değil.

**Nervürlü döşeme kirişleri (P001 bodrum, geliştirme paftası).** 27 KB etiketinden 19'u eşleşiyordu.
Eşleşmeyenlerin çoğu (KB04, KB10–KB15) dişli döşemede 50/32 kirişler: bir kenar sürekli çizgi, öbür
kenar cep uçlarından oluşan 40 cm parçalar + 10 cm nervür boşlukları. Parça birleştirme yalnız etiketin
yanındaki boşluğu kabul ediyordu (etiket, birleştirilen iki parçanın aralığı ± genişlik içinde olmalıydı).
- Değişiklik: etiket, boşluğu kapatan **tanık rayın** boyu içinde olabilir; tek kesit kimliği şartı
  korunur (iki etiketli kirişi geçen ray birleştirmez). Yazı gövde ortası da denenir.
  P001: etiketle eşleşen 19 → 20, geometrik aday 25 → 26.
- Denenip geri alınan: eşleme aşamasında kısa kenarın uzun kenardan bir genişlik taşmasına izin.
  Kazanç 0, geometrik aday 26 → 24; geri alındı.
- Kalan neden: karşı kenar birden çok kirişi geçen uzun ray (705 cm), cep zinciri 365 cm; oran 0,5 ve
  eşleme kısmi örtüşmeyi reddediyor. Gereken: uzun rayı etiket/kolon sınırlarında bölmek (açık iş).

**Perde: açık çizgi çifti (`perde.py`, P054 PANEL_DET3).** Perde katmanı seçildiğinde 42 tek çizginin hepsi
BELIRSIZ çıkıyordu (perde yüzleri uç kapağı olmadan iki LINE). Yeni kural (`_acik_cizgi_ciftleri`):
- aynı perde katmanında, model uzayında, paralel (≤ 0,25°), iki ucu ± uç toleransında hizalı, aralığı
  10–80 cm, her çizginin tek eşi var ve arada başka paralel çizgi yok;
- **ve** yanında ya da arasında iki ölçüsü de eşleşen eleman etiketi (kalınlık = aralık, boy = çizgi boyu,
  ±%3; yanal pencere yüzlerden 3 kalınlık). Etiketsiz çift eskisi gibi iki tek çizgi kalır (eski güvenlik
  testi `test_tek_ve_cift_perde_sinir_line_kaydi_fiziksel_perde_sayilmaz` değişmedi).
- Bulunan iki hata: (1) neredeyse dikey çizgide x bileşeninin işareti bir yüzü ters çeviriyordu (yön artık
  baskın bileşene göre); (2) kolon etiket okuyucusu 300 cm'den uzun ölçüyü atıyordu, perde için ayrı okuyucu
  (`_perde_etiketleri`, boy ≤ 20 m).
- P054 (tüm pafta, PERDE = PANEL_DET3): perde adayı 0 → 17, tek çizgi 42 → 6; 21 PB etiketinden 18'i çift.
  PB43 (30/150, oran 5) perde dışı sınıflandı (TBDY 7.6.1.2 oranı 6). Kalan 3: L köşede yüz boyu farkı 2–28 cm.

**Perde katmanı etiketlerden (`pafta/perde_etiket.py`).** Adı perde demeyen katmandaki perdeler (P054
PANEL_DET3) için kiriş katmanı önerisinin (§37) perde karşılığı. Yalnız otomatik perde katmanı bulunamadığında
ve kullanıcı seçmediğinde çalışır.
- Oy veren etiket: `PB|P|SW|PD|PERDE` + numara + iki ölçü; uzun/kısa ≥ 4 ("P1 30x30" İspanyolca pilar,
  oy vermez).
- Oy şartı: etiketin yanında (yüzden ≤ 4 kalınlık), etiket yönüne paralel aynı katmanda iki çizgi; aralığı
  kalınlık ±%3, boyu etiketin uzun ölçüsü ±%3. Kolon ve kiriş katmanları hariç.
- Karar: ≥ 5 oy ve oyların ≥ %60'ı; rapora `perde_katmani_onerisi` ve `PERDE_KATMANI_ETIKETLERDEN` bulgusu.
- Katman adında "DET" olması engel değil (bu ofiste plan katmanları COLUMN_DET3 / PANEL_DET3). Başka ölçekte
  çizilmiş detay oy alamaz, çünkü iki ölçü de plan ölçeğinde tutmalı.
- P054, katman seçmeden: PANEL_DET3, 21/21 etiket, rakip yok; 17 perde adayı (elle seçimle aynı).
- G06 (v13): öneri "0ZG - CAM-PER" (cam cephe) katmanını 84 perde etiketinin 6'sıyla seçti; BELIRSIZ 71 → 181.
  Kural: kazanan katman perde etiketlerinin en az yarısını açıklamalı (`MIN_ETIKET_PAYI = 0.5`).
- L köşe: bir uç hizalı, öbür uçta yüz en fazla bir kalınlık uzun (köşede birleşen perdeye devam eden dış
  yüz) → çift; dikdörtgen iki yüzün örtüşen kısmı; etiket boyu yüzlerden birine eşit olabilir.
- 128 pafta v12 → v14: 3 fark, hepsi aynı ofis: P050 / P054 / P056 perde adayı 0 → 20 (perde katmanı
  PANEL_DET3 etiketlerden). Kaynak değişimi 0. P054'te 21 PB'nin 20'si perde adayı, PB43 (30/150) oran 5.
- İsveççe katman adları: PELARE → kolon, BALK/BALKAR → kiriş (BALKONG eşleşmez). "Vägg" her duvar için
  kullanıldığından perde katmanı sözlüğüne eklenmedi (İspanyolca MURO gibi).

## §40 Nervürlü döşeme gizli kirişleri: ortak ray ve etiket sahipliği (2026-12-07)

Kaynak: kullanıcının P001 için gönderdiği dört AutoCAD ekran resmi (elle kontrol listesinin cevabı).
- KB etiketleri x/32: yükseklik dişli döşemeyle aynı, yani döşeme içi gizli kirişler. NB (10/32) nervürdür.
- Kirişin bir yüzü sürekli çizgi, öbür yüzü cep dikdörtgenlerinin uçlarından oluşan kesikli hat (araları
  10 cm nervür). Aynı doğrultudaki iki kiriş (KB10/KB11) tek uzun ortak rayı paylaşıyor.

**Ortak ray (`_shared_rail_pairs`).** Eşleştirmede her yüz grubu tek eş alıyordu; KB10+KB11'in ortak üst
rayı KB11'in alt parçalarıyla eşleşince KB10'un alt zinciri eşsiz kalıyordu. Eşsiz kalan grup, aynı katmanda
paralel bir rayın boş kısmıyla eşleşebilir. Şartlar:
- Aralık 10–80 cm (kiriş genişliği sınırları).
- Grup kendi boyunun en az %80'inde rayın üstünde.
- Rayın mevcut eşleri bu aralıkla örtüşmüyor.
- Aradaki şeritte, aralığa uyan kesit genişliğiyle tam bir etiket kimliği var.
- Bu şartları sağlayan tam bir ray var. Arama mekânsal ızgarayla yapılır (tüm gruplar taranmaz).

**Etiket sahipliği (`aligned_edges`).** KB10 etiketi eskiden iki cep duvarına (dikey, 50 cm arayla, ucu kiriş
yüzünde) "kesit genişliği destekli uç yakınlığı" yoluyla bağlanıyordu: yanlış eşleşme. Bir etiket şeridi içinde
olduğu ve doğrultusunda yazıldığı tek bir adaya da bağlıysa, yalnız uç yakınlığı veya gövde örtüşmesiyle
bağlanan rakipler geri çekilir (`ETIKET_YONU_VE_SERIDI_RAKIBI_AYIRDI`).

P001 (BODRUM KAT KALIP PLANI): geometrik aday 26 → 28; etikete doğru bağlanan aday 19 → 21 (KB10, KB12).
Açık: KB11 (iki yüzü de kesikli; parçalar atlamalı birleşiyor), KB04, KB13–KB15 (eğik), KB22/23/25/34.

128 pafta v14 → v15 (kaynak değişimi 0; dikey sınıflar değişmedi). Yalnız kiriş sayıları değişti:

| Pafta | Geometrik | Belirsiz | Açıklama |
|---|---|---|---|
| P095 | 85 → 87 | 3 → 0 | KB08 / KB09 (30/60) aynı hizada, arada kolon; üst yüzler tek ray, alt yüzler ayrı → iki çift |
| G06 | 702 → 708 | 9 → 0 | Aynı KB08 / KB09 deseni, üç katta |
| G02 | 1310 → 1314 | 9029 → 9023 | 2 ortak ray, 4 çift |
| P073, P106 | 1317 → 1339 | 2826 → 2782 | Her katta (KZ/K1/K2) KZ08, KZ29/KZ35, KZ32/KZ38, KB41; genişlik etiketle tutuyor |
| P105 | 1318 → 1340 | 2875 → 2831 | P073 ile aynı proje |

Her yeni çift iki eşsiz grubu (ya da ortak rayla üç grubu) bire indirir. Örnekler elle
incelendi (P095 koordinatları, P073 etiket/boy listesi); hepsi etiketin kendi şeridinde, aynı hizadaki kirişler.
Sonradan eklenen kural: aynı rayın aynı kısmı iki yeni eşe verilmez (sayıları değiştirmedi).

## §41 Donanıma göre bellek, yönetmelik adları, KB23 (2026-12-08)

**Bellek ölçümü (G04, 25,6 MB DWG, aşama aşama süreç belleği):** okuma sonrası 1206 MB; kolon/kiriş/perde/
dikey aşamaları +220 MB; çıktı DXF kaydı +360 MB; tepe 1747 MB. Bellek motorun hesaplarında değil, ezdxf
belgesinin kendisinde. DWG boyutu belleği öngörmüyor (G02 8 MB → 2,7 GB; G04 25 MB → 1,75 GB), bu yüzden
açmadan önce tahmin yapılmaz. Belgeyi daha az bellekle tutmak motorun okuma yapısını değiştirir (onay gerekir).

**Donanım uyarlaması (`gui/donanim.py`, motor değişmez, sonuç değişmez):**
- Bellek/çekirdek/GPU okuma: Linux `/proc`, macOS `sysctl`/`vm_stat`, Windows `GlobalMemoryStatusEx` /
  `GetProcessMemoryInfo` (Windows'ta önceden bellek ölçümü hiç yoktu: `resource` modülü yok).
- Sınıf: DÜŞÜK (< 8,5 GiB veya ≤ 2 çekirdek), ORTA, YÜKSEK (≥ 15,5 GiB ve ≥ 6 çekirdek).
- Bellek darsa (DÜŞÜK sınıf veya boş bellek < programın belleği) yeni çizim okunmadan önce eskisi bırakılır;
  okuma başarısız/iptal olursa eskisi yeniden açılır (iki çizim aynı anda bellekte durmaz).
- Analizden önce: beklenen ek bellek = okumanın eklediği × 0,5 (G04 ölçümü); boş bellek yetmezse uyarı.
- ≤ 4 çekirdekte analiz iş parçacığı düşük öncelikte (yalnız zamanlama; sonuç aynı).
- DÜŞÜK sınıfta analiz sonunda `gc` + Linux `malloc_trim` / macOS `malloc_zone_pressure_relief`.
  macOS ölçümü: 40 MB DXF belgesi silinince `gc` zaten 153 MB'ı geri verdi; ek kazanç ölçülmedi.
- Yardım → Sistem denetimi: işletim sistemi, bellek, çekirdek, tek çekirdek hız puanı, GPU (OpenGL), sınıf,
  etkin uyarlamalar. GPU çizimde kullanılmıyor (Qt raster); analiz sonucu ekran kartına bağlı değil.

**Yönetmelik adları:** arayüz ve motor iletileri TBDY'yi her dilde açıklıyor ("TBDY 2018 7.3.1.1 (Turkiets
jordbävningsföreskrifter för byggnader)"); Eurocode yerel adıyla (Eurocodice 8, Eurocódigo 8, Eurokod 8).
Türkçe metin değişmedi (P095/P054 eski/yeni özet aynı). Kılavuza ulusal yayın adları (SS-EN, DIN EN, …).

**KB23 (P001):** ad ve ölçü iki ayrı dikey TEXT ("KB23" ve "(50/32)", okuma yönünde aynı başlangıç, 16 cm
alt satır). Ama etiketin yakınında hiç çift çizgili aday yok (yalnız tek çizgiler 150/350 cm) → sorun
geometri; etiket birleştirmek tek başına bir şey kazandırmaz. Geometri değişikliği onay bekliyor.

**Avrupa paftası araması:** IT/DE/FR/PT aramalarında ücretsiz gerçek kalıp planı DWG bulunamadı (sonuçlar PDF
veya tek detay bloğu). Kullanıcıdan üyelikli sitelerden veya ofislerden 2–3 gerçek pafta istendi.

**Hız (§41 devamı):** `_tekrarlanan_dar_cizgi_alani_kaniti` her aday için bütün kaynak çizgileri tarıyordu
(G02: 9 597 aday, 19,4 s). Katman başına numpy ön eleme (`_paralel_cizgi_on_elemesi`), 1e-6 göreli pay ile
kesin başarısız çizgileri ayıklar; geçenler eski Python koşullarıyla aynen denetlenir. G02: 130,8 → 105,2 s,
özet aynı; çıktı DXF'indeki 10 farklı satırın hepsi kayıt zamanı / GUID / ezdxf yazım damgası.

**Yazı tipi yokken çökme:** TrueType yazı tipi olmayan makinede (yalın Wine şişesi, en küçük Linux sunucusu)
ezdxf `FontNotFoundError` fırlatıyor, `Exception`'dan türediği için yakalanmıyor ve tüm analiz duruyordu.
Artık o yazının zarfı "ölçülemedi" sayılır (yazı tipi varken davranış aynı).

**Windows (CrossOver, ayrı `SCA-Test` şişesi, Windows Python 3.12.10, VC++ 2015–2022 çalışma zamanı):**
Qt dışı 1378 test geçti (Windows bellek okuması dahil; ilk denemede 64 bit HANDLE ctypes'ta 32 bite
kırpılıyordu, `restype`/`argtypes` eklendi). PySide6 6.12 Qt DLL'leri Wine içinde yüklenmiyor; Qt testleri
gerçek Windows'ta GitHub CI'da koşar.

**Demo paftalar (`ornek_pafta/demo/`):** TR/IT/ES/SV ofis alışkanlıklarıyla üretilmiş 4 kat planı, bilinen
cevap (18 kolon, 2 perde, 31 kiriş). TR ve IT tam; ES ve SV'de kolon/kiriş tam, perde 0/2 (MUROS-HA,
K-BETONGVAGG katmanı ve M/V etiketleri tanınmıyor; MURO bilerek sözlükte yok). Üretilmiş veri olduğu için
doğruluk ölçüsü değildir; testte bilinen eksik `xfail(strict)` olarak duruyor.

## §42 Stres testi (2026-12-08)

Makine: M3 Pro. Her durum ayrı süreçte; kaynak dosyanın SHA-256 değeri önce ve sonra karşılaştırıldı (hepsinde aynı).

| Durum | Sonuç | Süre | Tepe bellek |
|---|---|---|---|
| Boş çizim | TAMAM, 0 eleman | 0,5 s | 66 MB |
| UTM benzeri koordinat (4,5e7) | TAMAM, 100/100 kolon | 0,5 s | 67 MB |
| Çöp bayt / yarıda kesik DXF / sahte DWG | Kontrollü durma (OSError, DXFStructureError, DwgDonusumHatasi); çökme yok | <0,5 s | 65 MB |
| 60 seviye iç içe blok | TAMAM; 16 seviye sınırı bilinçli (`AZAMI_INSERT_DERINLIGI`, döngü/derinlik gerekçesiyle atlanır) | 0,3 s | 66 MB |
| 20 000 kez yerleştirilmiş blok | TAMAM, 20 000/20 000 kolon | 149 s | 491 MB |
| 200 000 karakterlik yazı | TAMAM | 0,5 s | 167 MB |
| 5 000 kiriş etiketi | TAMAM | 4,3 s | 700 MB süreç tepesi; tracemalloc: glif yolu önbelleği 61 MB + font tabloları ~90 MB |
| 20 000 sıfır boy + 40 000 mükerrer çizgi | TAMAM; patolojik yoğunluk | 528 s | 1,9 GB |
| Sentetik 10k / 50k / 100k nesne | TAMAM | 36 → 11 s / 387 s / 960 s | 0,2 / 1,1 / 2,4 GB |
| Demo planın 20×20 kopyası (400 plan, 60 800 nesne) | Bilinen cevapla birebir: 7200 kolon, 800 perde, 12 400 kiriş | 581 s (yük altında) | 2,0 GB |
| 8 eşzamanlı analiz süreci | Hepsi aynı sonuç | ~1 s | — |
| Aynı süreçte 4 iş parçacığı, 4 motor dili | Sayılar aynı, her biri kendi dilinde metin | — | — |
| Arayüz: 100k pafta 5 kez aç/kapat | Hepsi açıldı, 4–5 s; bellek 492 → 693 MB'de dengelendi | — | — |

Bulunan ve düzeltilen: 10k paftada süre T-birleşimi devam kontrolündeydi (`t_birlesiminde_sinir_devami`: 56 milyon tekrar çağrı).
İkinci kola bağlı değerler bir kez hesaplanıyor, ucuz testler önce koşuyor, kesit genişliği önbellekte: 36 s → 11 s.
Tüm testler mantıksal VE (yan etkisiz) olduğundan sıra sonucu değiştirmez; G02/P001/P073/P047'de eski/yeni bayt eşitliğiyle ölçüldü.
Ayrıca `bolge.add` LINE sınırları uç noktalardan (ezdxf ile 20 000 rastgele çizgide 0 fark) ve
`t_birlesim_kapagi_destekli` numpy ön elemesi: G02 123,6 → 106,7 s, P073 83 → 79 s; G02/P054/P095/P050/P073 bayt eşit.
Büyük pafta (100 plan) profilinde karesel döngüler bulundu ve indekslendi (sonuç aynı, yalnız aday kümesi küçülür):
- kiriş çifti tanıklığı `connected_caps` (16,7 milyon çağrı): uç kapaklarının ızgara dizini (hücre = tol; sonlu olmayanlar her zaman aday);
- kolon–kiriş ilişkisi `_dikey_kiris_baglantilari` (1 800 × 3 400): numpy kutu ön elemesi, ardından aynı kesin testler.
100 plan: 23,4 s (bilinen cevapla birebir: 1 800 kolon, 200 perde, 3 100 kiriş). Kalan karesel yerler: `_kaynak_etiket_eslesmeleri`,
`_ayrik_kesit_notu_adaylarini_bagla`, `section_labels_for_support`, `_ayni_fiziksel_geometri` (kolon × kolon).
Açık: glif yolu önbelleği girdi sayısıyla (50 000) sınırlı, bayt ile değil; en kötü durumda ~600 MB.
Regresyon: `testler/test_stres_uc_durumlar.py` (boş, UTM koordinatı, çok INSERT, uzun yazı, bozuk/kesik dosya; kaynak SHA-256 sabit).

## §43 Gece turu: Avrupa kiriş etiketleri, dış inceleme düzeltmeleri, demo metamorfik, şema, paket düzeni (2026-12-08)

**Avrupa kiriş etiketleri (EN 1998-1 profiline bağlı).** `T` (it. trave), `V` (es. viga), `B` (sv. balk) aileleri ve
küçük boyutu ≥ 100 olan kesit notunun mm okunması (`300x600`) yalnız `yonetmelik.aktif().kod == "EN1998-1"` iken.
TBDY profili TR aileleriyle (K/KB/NB/KZ) aynı kaldı: v19 = v18, 127 pafta 0 fark; G02/P073/G04/P105/P106 bayt eşit.
Demo: IT ve SV 31/31 etiket, notlar tam uyum; ES 31/31, notlar yazım hassasiyetinde (metre çizim, kayan nokta).
Gerçek Avrupa paftasında doğrulanmadı (GT'li yok). E04–E10 iki profilde aynı sonucu veriyor (etiket ailesi `PILAR_REF`/kolon,
kiriş etiketi eşleşmesi 0) — bunlara göre ayar yapılmadı.

**Dış inceleme (Gemini, ChatGPT).** Her iddia kodla denendi. Doğru çıkıp düzeltilenler: radyal aks yönü halkadan dışa
(`pafta/aks.py`), sonsuz ölçü değeri (`baglam.py`), JSON anahtar çakışması ve küme sırası (`hata.py`), HATIL/DIŞ ÇEVRE
adaylarında `ana_plan_kirisi_adayi=False`. Yanlış çıkanlar (kesik dosya, var olmayan istisna, iş parçacığı, çeviri
maliyeti, paket bozuk) gerekçesiyle reddedildi; her düzeltmenin testi eski kodda düşüyor.

**Demo metamorfik.** TR ve SV demo planları 37° döndürme, 3,7e5 taşıma, 30° döndürülmüş bloğa sarma altında aynı
cevap (18 kolon, 31 kiriş, 31 etiket). **Bulgu:** tümüyle aynalanmış plan (bütün dış hatlar extrusion 0,0,-1) birim
kapısında duruyor (`pafta/birim.py:246` aynalı dikdörtgeni kanıt saymıyor); birim verilince cevap doğru.
Düzeltme birim algoritması değişikliği → kullanıcı onayı bekliyor (strict xfail).

**Rapor şeması.** `docs/rapor_semasi_1.0.json` (93 alan, 92 zorunlu; çekirdek alanlar null olamaz). Test, demo/boş
paftalarda şemayı doğrular ve yeniden adlandırılmış bir alanın yakalandığını gösterir.

**Paket düzeni.** `ortak`, `cli_olcek`, `temizle`, `aks` kökten `pafta/` altına (`pafta.cli_temizle`, `pafta.cli_aks`);
genel adlı üst düzey modüller artık kurulmuyor. `pafta-temizle`/`pafta-aks` komutları aynı; depodaki `temizle.py`/`aks.py`
ince kısayol. Yalnız içe aktarma yolları değişti (P001/P047/P054 bayt eşit; temiz wheel'de yalnız `pafta/`, `gui/`).

**Glif yolu önbelleği.** Girdi sayısına ek olarak toplam yol komutu bütçesi (4 milyon) ve tek yol sınırı (100 000):
çok uzun bir yazı ölçülür ama saklanmaz. Yalnız önbellek; zarf sonuçları ezdxf ile aynı (test).

**Arayüz.** "Beyaz çalışma alanı" onay kutusu yerine Görünüm → Çalışma alanı → Açık / Koyu (7 dil, kılavuzlar).
Sonuç tablosunda aks kaynağı ve bölge politikası kod yerine sözcükle.

**Hız 3. adım (G02 profili; karesel döngüler).** Profil (cProfile, G02): şüpheli dört karesel fonksiyon toplam ~21 s;
asıl kalemler başka yerdeydi ve düzeltildi (sonuç aynı, yalnız aday kümesi küçülür):
- `profil._attach_region_proposal_observations`: kayıt × öneri küme kesişimi (267 324 çağrı, 21 s) → handle → öneri ters dizini (öneri sırası korunur);
- `profil._beam_polygon_links`: 704 poligon × tüm kirişler → kiriş kutuları bir kez (numpy), poligon kutusuna göre temkinli ön eleme, ardından aynı kesin test;
- `kiris._kesit_baglam_kumesi`: mesnet izdüşümü yöne bağlı → yön (işaretli sıfır dahil) önbelleği;
- `kat._dikey_semantik_etiketleri`: etiket × kolon → eşleşme sınırı ≤ 2·kısa kenar olduğundan kutu ön elemesi; sonlu olmayan satırlar kesin yoldan.

Eşitlik artık **tam rapor JSON'u** ile ölçülüyor (`esit_kos.py` → `rapor_sha`; çıktı yolu ve DWG ara dosya boyutu
`output_bytes` normalize — o alan aynı kodla da koşudan koşuya 2–4 bayt değişiyor). G02, P001, P047, P050, P054, P073,
P095, G04, P105: rapor ve DXF eşit. Süre: G02 93,8 → 76,9 s; P073 70,4 → 61,5 s; P105 70,5 → 61,4 s; G04 69,0 → 65,9 s.

**AB perde katman adları (EN 1998-1 profiline bağlı).** `BETONGVAGG(AR)` (sv. betongvägg) ve `MURO(S)` + `HA`
(es. hormigón armado) yalnız EN profilinde PERDE; tek başına `MUROS`/`VÄGG` (her duvar) eklenmedi. Katman tanıma artık
profil bağlamında koşuyor (`KatPaftasi._katman_tani`). Demo ES/SV: EN'de 2/2 perde, TBDY'de 0 (test). Gerçek İspanya
paftalarında (E04–E06) yalnız `MUROS` var: iki profilde de değişmedi. `MUROS-HA` gerçek paftada görülmüş bir ad DEĞİL,
adlandırma geleneğinden varsayım. TBDY varsayılanında P001/P047/P050/P054/P095/P008 tam rapor eşit.

**`gui/app.py` bölündü (5299 → 3232 satır).** AST ile bağımlılık çıkarılıp dört modüle taşındı: `gui/gorunum.py` (çizim
görüntüleyici, katman karoları, `CadView`), `gui/yukleme.py` (doğrulanmış kaynak kopyası, görüntü toplama, yükleme işçisi),
`gui/bicim.py` (biçimlendirme, motor kodlarının adları, yardım HTML'i), `gui/olcek_penceresi.py` (ölçek kalibrasyonu).
Döngüsel içe aktarma yok (görünüm ← yükleme, biçim). `gui.app` eski adların hepsini yeniden dışa veriyor; testler aynen geçti,
tanımsız ad taraması temiz, arayüz dört dilde açılıp demo analiz etti. `MainWindow` (~2800 satır) henüz bölünmedi.
Görülen: İsveççe aks katmanı `AXLAR` tanınmıyordu (demo SV: "Axlar: ingen"). `AXEL/AXLAR/AXELSYSTEM` AKS sözlüğüne
eklendi: 128 paftanın 7205 katman adında etki 0; demo SV akslar kaynaktan 5/4 (dört demo için test). Gerçek İsveç paftasında doğrulanmadı.

**Fuzz (bozulmuş demo planları) — bulunan ve düzeltilen.** Düzenek: demo planında rastgele 1–6 bozma (sonsuz/NaN/1e300
koordinat, köşesiz polyline, sıfır/devasa yazı boyu, NaN açı, silme, kendini kesen kontur, katman değiştirme); her pafta
kendi sürecinde, 120 s sınırla, birim otomatik ve `cm`. Kabul: TAMAM ya da kontrollü birim durması.
- **Takılma** (`kiris.witness_groups_near`, §42 hız yamam): x = 1e300 bir kiriş çizgisi sorgu payını 1e291'e çıkarıp
  ~1e290 hücrelik döngü açıyordu. Önceki doğrusal kod takılmıyordu. Düzeltme: sorgu > 4096 hücre ya da sonlu değilse
  bütün kutular taranır (son kutu testi aynı). Aynı sınıf, önceden vardı: `olcu_ipucu` (devasa yazı boyu),
  `kiris_etiket`/`perde_etiket` (çok uzun çizgi örneklemesi) → sınırlı.
- **Çökme** `OverflowError` (`kolon._hucre_anahtari`, `kiris._hucre`: `int(inf)`): sonlu olmayan noktanın komşusu yok
  (kolonda yalnız kendi aralarında karşılaştırılır).
Regresyon: `test_huge_coordinate_does_not_hang` (HEAD'de 120 s zaman aşımı, yamayla 1,3 s), `test_non_finite_grid_keys_have_no_neighbours`.
Sonlu girdide sonuç aynı: P001/P047/P050/P054/P095/P008/P013/G01 tam rapor eşit. Not: G01 çıktı DXF'inde LAYOUT ile
PLACEHOLDER nesnelerinin sırası hash tohumuna bağlı (eski kodda da; rapor aynı) — açık, zararsız.

**G02 bellek: öneri (uygulanmadı; 12. madde yalnız öneri).** Ölçüm: G02 tepe ~2,7 GB (§41). Profil (bu tur):
`bolge_belgesi_olustur` her analizde ~246 bin varlığın tamamını `Importer` ile derin kopyalıyor (G02 toplu koşusunda iki
analiz, 1,25 milyon `DXFEntity.copy`, ~46 s profil altında). Bellekte aynı anda üç büyük nesne var: ham ezdxf belgesi,
bölge kopyası, `kaynak_doc` olarak tutulan ham belge. Seçenekler, etki sırasıyla:
1. **Bölge kopyasından sonra ham belgeyi bırakmak.** `kaynak_doc` yalnız TEXT/MTEXT, katman tablosu ve handle haritası için
   kullanılıyor; bunlar küçük bir özet nesnesine çıkarılıp ham belge serbest bırakılırsa tepe bellek tahminen ~%30–40 düşer.
   Risk: `kaynak_doc`'tan varlık okuyan her yerin (kiris/kat/profil) taranması gerekir; rapor eşitliğiyle ölçülür.
2. **Tüm-pafta (TUM_PAFTA) bölgesinde kopya yerine görünüm.** Kırpma yokken her varlık zaten "içeride"; kopya yalnız
   motorun belgeye yazması (çıktı) için. Yazma işi çıktı belgesine taşınırsa kopya gerekmez. Büyük yapısal değişiklik.
3. **Gereksiz varlık türlerini kopyalamamak** (HATCH desen çizgileri, mimari katmanlar): sonuç değişebilir → onay gerekir.
Öneri: önce 1 (davranış değişmez, ölçülebilir). Hız etkisi ayrıca: kopya ~40 s / analiz (profil altında).

**TR holdout T04–T15 ölçümü (2026-12-08, kod eee0996; AYAR YAPILMADI).** Toplu koşu düzeneğiyle (otomatik → etiket
ölçeği önerisi kabul → geometrik birim adayı). GT yok: bunlar doğruluk değil, davranış kaydıdır.
Kaynak 12/12 değişmedi; toplam 346 s; tepe bellek 2,7 GB. Otomatik koşu 12/12 birimde durdu (kağıt ölçeği, inch başlık:
beklenen). Etiket ölçeği önerisi 7/12'de (T08–T13, T15); kabulle analiz tamamlanıyor. Bunlar bütün-pafta koşuları
(çok planlı), sayılar plan toplamı: kolon 52–290; kiriş geometrik/belirsiz 0/0–830/5378. Göze çarpanlar (açık, ayar yok):
- **T05 (mimari pafta):** kullanıcı geometrik birim adayını seçerse 272 "KOLON" — muhtemelen yanlış pozitif; pafta türü
  ipucu bunu durdurmuyor. Tasarım sorusu: mimari pafta uyarısı birim seçiminde de gösterilsin mi?
- **Kiriş belirsizleri çok yüksek** (T11 5378): bütün paftada kesit/detay çizgileri; plan bölgesi seçilince düşer (§24).
- Aks 0 / perde 0 her yerde: kalem katmanlı paftalarda aks/perde katmanı yok (§36–§37).
Ham kayıt: `dogrulama/tr_holdout_20261207/olcum_20261208.jsonl` (özel).

### §43 ek (2026-12-08 sabah): son tur
- v21 = v20 (127 pafta, 0 fark); G02/P073/G04/P105/P106 tam rapor eşit.
- CLI: dosya yok / klasör / izin yok / DXF değil iletileri Türkçe (çıkış kodları aynı).
- GUI: kalibrasyon durumu kelimeyle; çok planlı gerçek DWG'de betikli yolculuk (aç, plan listesi, etiket ölçeği
  önerisini kabul, bir planı analiz) sonuç tablosunun 179 hücresinde ham motor kodu bırakmıyor; kaynak SHA aynı.
- PyInstaller paketi temiz derlendi, paketlenmiş ikilide duman testi (kolon=12) geçti, arayüz 15 s çökmeden açık kaldı.
- Fuzz genişletildi (planı bloğa sarma, INSERT ölçeği/dönmesi 0/−1/NaN/inf, EN profili): 2×200 koşu temiz.
- Hız: kiriş eşleştirmede kaynak etiketleri çağrı başına bir kez ayrıştırılıyor; G02 75,7 → 73,3 s, 7 ağır paftada
  tam rapor eşit. Gerçek pafta metamorfik testleri (`-m gercek`) 4/4 geçti.

## §44 Onaylı bekleyenler (2026-12-08 öğlen; kullanıcı: "hepsine onay, kesin işe yarıyorsa")
**Yapılanlar**
- Aynalı plan birim kapısı (`pafta/birim.py`): (0,0,−1) dikdörtgen/daire birim kanıtı sayılıyor, noktalar WCS'ye
  (x ters). Demo ayna testi (TR, SV) artık geçiyor. 128 pafta: v22 = v21, 0 fark.
- T05 mimari pafta uyarısı: motor ipucu zaten üretiyordu; arayüz artık durma ekranında ve özetin altında ayrı
  "Pafta türü: kat kalıp planı değil mi?" satırı gösteriyor (7 dil, test). T05 bu nedenle ARTIK HOLDOUT DEĞİL.
**Yapılmayanlar (gerekçeli; "kesin işe yarar" şartını karşılamadı)**
- KB23: etiketin yanında çift çizgili aday yok; etiket birleştirmek kiriş kazandırmaz. Geometri sorunu, GT ile ele alınmalı.
- G02 bellek seçenek 1: `kaynak_doc` 14 yerde (aks okuma dahil) ham belgeden LINE/TEXT/blok okuyor; ayrı üçüncü kopya
  yok (kaynak_doc = ham belge). Kazanç tahmini (%30–40) doğrulanmamış, değişiklik geniş. Önce tepe bellek profili gerek.
- MTEXT kesit notu, L-terfi: sonuçları değiştirir, GT olmadan ölçülemez.
- Tolerans merkezileştirme: yalnız yeniden düzenleme; kazanç yok, risk var.
- LICENSE: hukuki tercih kullanıcının. Öneri: CV/iş başvurusu için MIT ya da Apache-2.0 (bağımlılıklarla uyumlu,
  `docs/lisans_ve_bagimliliklar.md`). Seçilince LGPL/GPL metinleri pakete eklenmeli (eksik).
**Sıradaki işler (öncelik):** P001 nervürlü/eğik kirişler; P008 etiketsiz perde ve 1/50+1/25 çift sayım; gerçek
Avrupa paftası (kullanıcıdan); G02 tepe bellek profili (tracemalloc) sonra bellek kararı; LGPL metinleri pakete.
Sonraki koşu v23: `v_kars.py sonuclar_v22.jsonl sonuclar_v23.jsonl`.

## §45 Codex devamı: dış paylaşım, kaynak dosya koruması ve Windows release (2026-12-08)

- İlk Windows release'i `f4ba46a` ile yayımlandı; Windows CI 4 dk 18 s'de başarılı, EXE/DWG okuyuculu ZIP
  95.898.450 bayt. Sonraki aşağıdaki çalışma henüz commit edilmedi ve o ZIP'te yoktur.
- Kaynakla aynı fiziksel hedef üç analiz API'sinde reddedilir; symlink, hardlink, harf farkı,
  bölge ve blok durumları 36 yeni durumla sınandı. Önceki açıkça aynı-yol CLI/API davranışı bilerek
  kaldırılıyor; geçiş ayrı çıktı yolu. Tekrar analiz ve geometri/Z/handle kontrolleri çıktı zinciriyle korunur.
- Geometri, birim, tolerans ve tespit sezgisi değişmedi; yalnız dosya güvenliği, çeviri, belgeler ve paket tarifi.
- Normal test: `1 failed, 1570 passed, 4 deselected in 37.63s`. Tek hata canlı donanım testi:
  sandbox `sysctl`/`ps` erişimini reddediyor; beklenti gevşetilmedi. Gerçek pafta dönüşümleri:
  `4 passed, 1571 deselected in 312.45s`. 128 pafta koşusu tekrarlanmadı.
- Dört demo yeniden çalıştırıldı: her biri 18 kolon, 2 perde adayı, 31 kiriş; kaynak hash'i aynı.
- Paket metadata lisansları hedef platformun gerçek wheel'lerinden toplanıyor; macOS DXF derleme+duman
  testi kolon=12 geçti. Bu yerel derlemede DWG okuyucusu yok; yeni Windows derlemesi yapılmadı.
- 18 kurulu Python paket/sürüm OSV.dev'de sorgulandı, 0 bilinen açık eşleşmesi. pip-audit kurulumu
  ağ/indeks erişiminde başarısız; geçti denmiyor. Etkin net10.0 hedefinde NuGet paketi listelenmedi;
  vendored kaynak ve çalışma zamanı güvenliği bu sonuçla doğrulanmaz.
- Güncel izlenen özel dizin/DWG/kişisel yol 0; önbellek ref taraması eski geçmiş konusunu kapatmadı.
  Kaynak/özel dosya içerikleri dışarı gönderilmedi; OSV'ye yalnız herkese açık paket adları/sürümleri gitti.
- Gerçek Windows ilk denemesi: demo açılışı başarılı; gerçek statikler tekrar denemelerinden sonra açıldı;
  analiz yapılmadı. İlk açılış sorunu açık, arkadaşın Codex raporu bekleniyor.

## §46 Windows saha testi iptal denetimi (2026-12-09)

- R05 saha olayında uzun tam-pafta akışı son görünür “okuma” aşamasında 17:27 sürmüştü. Bu aşama `KatPaftasi.__init__` içindeki kaynak belge hazırlama ve tüm kapsamı izole kopyalama işlerini de kapsar; saha raporu tek tek fonksiyon profili vermiyor.
- Bölge kopyalama, blok yaprağı açma ve aday ayak izi sayımına seyrek iptal kontrolü geçirildi; iptal `AnalizIptalEdildi` olarak yükseltilip worker’ın kısmi sonuç yayımlamasını önler. Geometri/ölçü sonuçları üreten karar dalları değişmedi.
- 10.000 çizgili blokta iptal testi ve ilgili bölge/kaynak-handle regresyonları 15/15; tam test 1673 geçti, 4 deselected, 43,46 s. Gerçek Windows/ R05 üzerinde iptal gecikmesi tekrar ölçülmedi; 100 s sorun çözüldü diye sunulmaz.
- R05 SHA özel Mac test veri kümelerinde bulunmadı; izole edilmiş rapor paketi paftayı içermiyor. Tam R05 CPU profili Windows üzerinde aynı kopya ve kapsamla yapılmalı.

Kapsam ve kanıt: `docs/dis_paylasim_hazirligi_20261208.md`, `docs/guvenlik_taramasi.md`,
`docs/windows_saha_testi_20261208.md`. Commit/push için önce kullanıcıya özet ve gerçek çıktılar gösterilir.

## §47 Yaşam döngüsü ve sentetik ölçek ölçümü (2026-12-09)

- DXF ön filtre alt sürecindeki 600 s bloklayan yol iptal callback'i almıyordu;
  100 ms denetimli süreç toplama ve kısmi çıktı temizliği eklendi. Yükleyici GC
  sonrası ve kuyruğa giren sonuç kapanışında iptal tekrar denetleniyor. Native
  Windows değil; gerçek yardımcı süreç, geç sonuç ve kaynak koruma testleri var.
- Tam regresyon **1688 passed, 4 deselected / 45.77 s**. Geometri/tolerans/birim
  kuralı değişmedi; gerçek pafta/128 pafta bu tur tekrarlanmadı.
- Sentetik 10k/50k/100k iki tekrar: **1.860/1.889**, **12.985/13.304**,
  **34.126/35.049 s**; her boyutta tam normalize rapor SHA eşit ve kaynak korundu.
  500k ilk deneme 300 s timeout; uzun tek tekrar **531.216 s**, **2986.9 MiB**
  tepe RSS, kaynak aynı, beklenen üretici sayıları. 500k tekrar eşitliği ölçülmedi.
- Ayrı 100k cProfile: sınır eşleştirme 3.50 milyon, nokta–segment uzaklığı 8 milyon
  çağrı; dikey sınıflama, kiriş, okuma/güvenli kayıt maliyetleri öne çıktı. İki 50k
  analizin sıralı/paralel toplamı **27.211/14.290 s**; tek sentetik deney, ürün
  özelliği veya genel hız iddiası değil. GPU desteği/optimizasyon eklenmedi.
- 8 tekrarda RSS **175.9→356.0 MiB**; ayrı canlı Python heap **19.946→20.025 MiB**.
  Mevcut allocator relief etkisiz (**174.8→355.9 MiB**); native kök kaynak açık.
  Önceki etkisiz grafik mikro-optimizasyonu tekrar uygulanmadı.
- Ayrıntı/yöntem: `docs/performans_ve_yasam_dongusu_20261209.md`; ham kanıt Git dışı
  `dogrulama/performans_yasam_dongusu_20261209/`. Kullanıcının yeni Kaggle iki testlik
  metin görünürlüğü reproduksiyonu sıradaki iştir. Commit/push yapılmadı.

## §48 Kaggle test sırası bağımlılığı (2026-12-09)

- Kullanıcının ZIP SHA'sı doğrulandı; ilgili test/görünüm/ayar/conftest dosyaları
  arşivle aynıydı. Yerelde Qt 6.12.0 ile verilen çift eski 336. satırda yeniden
  üretildi: 1 passed/1 failed. Ürün sürüm numarası commit eşitliği sayılmadı.
- İlk test aynı süreç INI'sine küçük pencere geometrisi yazıyor. İkinci testte
  pencere 655×480, viewport 70×383, ölçek 0.06712536; metin 1.208 px olduğundan
  2 px LOD eşiği doğru gizliyor. Boş ayarla pencere 760×720 ve metin 2.560 px.
  Yalnız geometri anahtarının silinmesi geçiriyor; yalnız dock state silinmesi
  geçirmiyor. Font/palet/DPI/DPR/style değişmedi. Hata test izolasyonunda.
- Yalnız bu test modülüne her test için ayrı geçici INI fixture'ı eklendi.
  Assertion/eşik/skip/xfail/sleep değiştirilmedi. Minimal çift 10/10 ayrı süreçte,
  ters sıra 2/2, dosya 11/11; tam regresyon **1688 passed, 4 deselected / 45.00 s**.
- Ayrıntı ve Kaggle komutları `docs/kaggle_test_sirasi_20261209.md`; ham kanıt/patch
  Git dışı `dogrulama/kaggle_test_sirasi_20261209/`. Yerelde xdist kurulmadı;
  Kaggle 16 worker doğrulaması açık. Bu hata için tek test dosyasını aktarmak yeterli.

## §49 Birim kanıtı karesel taraması (2026-12-09)

- Kaggle arşivi/yerel `birim.py` başlangıçta bayt eşitti. Eski ayrı N kanıtta
  N² kesin karşılaştırma, profilde 1k için 1 milyon çağrı doğrulandı.
- Nihai tolerans/predicate korunarak minimum x/y hücresinden çağrı yerelinde
  aday ön elemesi eklendi. Hücre tam rasyonel floor, adaylar eski temsilci
  sırasıyla sınanır; sonlu olmayan kayıt eski doğrusal yola gider. Tür/köşe
  sayısı, kaynak bağımsızlığı, MIN_ORNEK, zorlanan birim tanıları ve güvenlik
  kapısı değişmedi. Eski fallback ve kesin predicate AST'si başlangıçla eşit.
- Aynı sentetik DXF/ayarlarla, ayrı sıralı süreçlerde profilsiz eski→yeni toplam:
  1k **0.990→0.420 s**, 5k **16.186→1.907 s**, 10k **62.102→3.908 s**,
  25k **374.491→9.631 s**. Dört tam rapor ve birim sonucu eşit, dört kaynak SHA
  korundu; raporların gerçek baytları ayrıca tekrar hash'lendi. Tek eşli yerel
  ölçüm, farklı pafta/Linux donanımı için genel kazanım iddiası değil.
- Ayrı 1k cProfile kesin çağrı **1.000.000→0** (ayrı konumlu, tekrarsız girdi).
  Yığılmış/çok farklı ölçekli geometrilerde en kötü durum hâlâ karesel olabilir.
- 50 yeni vaka: tolerans/hücre sınırları, köşe sırası, çakışma/tekrar, tür/ölçek,
  model/INSERT, geçişsiz ilk eşleşme, büyük/negatif/UTM koordinatı, döndürme,
  geçersiz veri ve zorlanan birimin tam güvenlik raporu/kaynak koruması.
  Odak **112 passed (2.40 s)**, tam **1738 passed, 4 deselected (46.05 s)**;
  gerçek pafta **4 passed, 1738 deselected (315.48 s)**. Yeni geometrik sezgi yok;
  128 paftalık tam analiz bu tur çalıştırılmadı.
- Ayrıntı `docs/birim_kanit_performansi_20261209.md`; ham kanıt/kod kopyaları
  Git dışı `dogrulama/birim_kanit_performansi_20261209/`. Kaggle tekrar ölçümü açık;
  commit/push/release yapılmadı.

## §50 Birim odak incelemesi: etiket ölçeğinde yön bağımlılığı (2026-12-09)

Kapsam kullanıcı tarafından yalnız birim tespiti ve hedefli testlerle sınırlandı.
Tam motor incelemesi, tam test paketi ve yeni 128 pafta koşusu yapılmadı.

- **126/128 ayrımı:** ilk ve son (`sonuclar_v24_codex.jsonl`) kayıtların otomatik
  aşaması 126 durma/2 tamamlanma. Son kayıtta 91 etiket onaylı + bunlarla
  örtüşmeyen 7 aday birimli + 2 otomatik = 100 satırda analiz tamamlanmış;
  28 satırda bu yollar tamamlanmamış. 128/128 kaynak korunmuş. Bunlar mevcut
  kayıtların yeniden sayımı; yeni analiz veya doğruluk ölçümü değil. Başlık
  tanısındaki 96 inch kaydı, topluca cm kabul etmek için kanıt değildir.
- **Kök neden:** etiket ölçeği gerçek kesit yerine eksene paralel kutuyu
  ölçüyordu. Mevcut referans P047: özgün 21 eşleşme/5000 cm-birim, aynı
  belgenin 30° dönüşü 0/YETERSIZ. Çizimin fiziksel kesiti dönüşle değişmez.
  Yanlış negatif ölçek kanıtı böylece kontrollü olarak yeniden üretildi.
- **Düzeltme:** `etiket_olcek.py`, mevcut dikdörtgen doğrulayıcılarından gerçek
  kenarları alıyor; referans aralığı karşı kenar orta noktalarını birleştirip
  kesitle birlikte dönüyor. Polyline, tarama ve dört LINE aynı ölçü ilkesini
  kullanıyor. WCS konumu korunuyor. Kutu artık konum için; trapezin kutusundan
  ölçek önerme yanlış pozitifi de reddediliyor. Güvenlik eşikleri/onay değişmedi.
- **Gerçek pafta karşılaştırması:** P047 özgün/30°/90° her biri 25 eşleşme,
  5000 cm/ham birim, 25 referans ve tutarlı kalibrasyon; fiziksel doğrulama false.
  Özgün dört ek eşleşme mevcut GT'deki eğik kolonlardır (§27–28). P001 öneri
  özeti aynı (19). P054 28→33: ek beş polyline'ın tümünde gerçek kenar 30/70,
  eski kutu yaklaşık 34,308/71,735 cm. Kaybolan eşleşme yok; ölçek ve katman
  aynı. Kaynak SHA korundu. Ham kanıt Git dışı `dogrulama/birim_odak_20261209/`.
- **Test:** eski kodda yeni vakalar 4 failed/6 passed; yeni kodda etiket,
  CLI, birim güvenliği, çizgi-kolon ve fiziksel kalibrasyon 77 passed (4.31 s);
  kalem katmanı/sözlük tüketicileri 65 passed (0.16 s). Toplam 142 hedefli test.
  Genel pafta doğruluğu veya bütün 126 duruşun çözüldüğü iddia edilmiyor.
  Eski kutu kabulünün kaldırılmasının 128 paftalık etkisi açık; bu aşama durdu.

**Kaggle dış doğrulama (kullanıcının aktarımı):** 2 worker 1722 başarılı,
9 atlanan, 0 hata. 4 worker iptal zamanlaması testi 1,056 s ile sınırı aştı;
izole 10/10 tekrar başarılı, kesin neden kanıtlanmadı. 1k/5k/10k kolon
hızlanması 2,04×/6,88×/12,74×; 25k kullanıcı tarafından durduruldu.
Tamamlanan kıyaslarda rapor/birim sonucu eşit, kaynak SHA aynı. Bu oturumda
yeniden çalıştırılmadı ve gerçek pafta doğruluğu kanıtı sayılmadı.

## §51 SCA-001: iki güçlü ölçek kümesi (2026-12-09)

- **Kök neden:** `_oneri`, rakip ölçeği yalnızca en büyük kümenin en az yarısı kadar
  eşleşmesi varsa `CELISKILI` sayıyordu. Beş ana plan kolonuna karşı on bir detay
  kolonu, tek başına yeterli 5000 cm/birim kümesini bastırıp 2500 cm/birim öneriyordu.
  Kapalı geometri çelişkili olduğunda LINE yedeği de `ONERI` ile onu örtebilirdi.
- **Düzeltme:** ikinci bir ölçek en az `MIN_ESLESME` (5) farklı konumda destekleniyorsa
  çoğunluktan bağımsız olarak `CELISKILI` dönüyor. Aynı konumdaki tekrarlı temsiller
  ölçek sayımını çoğaltmıyor. Kapalı geometri `CELISKILI`/`ONERI` verdiyse LINE yedeği
  sonucu değiştirmiyor; yalnız `YETERSIZ` olduğunda yedek çalışıyor. Kullanıcı onayı ve
  kalibrasyona dönüştürme kapısı aynen duruyor.
- **Sentetik karşılaştırma:** `tools/scale_audit.py`, 450 deterministik sentetik
  kombinasyon (3 geometri temsili, 5 katman, 6 grup sayısı, 5 ölçek) üretti. Önceki kod:
  330 beklenen, 108 yanlış ölçek, 12 beklenmedik yetersiz. Yeni kod: 450/450 beklenen.
  Dar regresyon grubu: önceden 19/35 başarısız; sonrasında 35/35 başarılı. Tek ölçek,
  dışlanan DETAY/KESIT katmanı ve aynı konumda tekrarlı geometri kontrolleri dahil.
  Kayıtlar yalnız sentetik DXF ve kod hash'leriyle Git dışı `dogrulama/sca001_20261209/`.
- Gerçek pafta etkisi bu aşamada ölçülmedi; 128 pafta koşusu yapılmadı. Ana plan bölgesini
  konumdan veya katmandan kesin tanıma yeteneği eklenmedi. İki küme de beş bağımsız
  eşleşmeye ulaştığında güvenli sonuç durmadır; hangi kümenin ana plan olduğunu söylemez.
  Odak tüketici regresyonları 102 passed (5.18 s), tam pytest 1783 passed/4 deselected
  (44.49 s), `git diff --check` temiz. Kaynak DXF/DWG'ler çalışma ağacında yoktu; gerçek
  pafta etkisi ve 128 pafta kıyası yapılmadı. Sentetik doğrulama gerçek GT sayılmaz.

## §52 SCA-003: parçalı kirişte dik uzaklık (2026-12-09)

- **Kök neden kanıtı:** `geometry()` doğrultuyu normalize ediyordu. Örtüşen paralel
  sınırlar için `abs(delta × direction) / length` uygulanınca gerçek dik uzaklık çizgi
  uzunluğuna tekrar bölünüyordu. Seed 86 (30 cm), seed 116 (20 cm) fixture'larında karşılıklı
  ray parçaları bu hatalı mesafe nedeniyle çakışık kabul edilip aynı kaynak grubuna birleşti.
- **Önce/sonra:** her iki eski örnekte dört handle tek ray adayı, `eksenler=[]`, güven
  `BELIRSIZ`; aday ekseni gerçek merkezden sırasıyla 15 cm ve 10 cm kayıktı. Düzeltme sonrası
  tek eksen dört handle'ı içeriyor; merkez ekseni hatası 5.7e-14 ve 5.0e-14 cm, ray aralığı
  30 ve 20 cm, geometri `GEOMETRIK_CIFT`, güven `GEOMETRIK`. Kaynak etiket bağlamı `BELIRSIZ`
  ve fiziksel kiriş doğrulaması false kaldı. SCA-004 sınıflandırması değiştirilmedi.
- **Düzeltme:** `direction` birim vektör olduğundan çapraz çarpım doğrudan uzunluk boyutunda
  dik uzaklığı verir; `/ length` kaldırıldı. Kalıcı üretici `tools/kiris_audit.py`, seed'li
  regresyon `testler/test_kiris_parcali_geometri.py`. Eski kodla odak testi 2/2 düşüyor;
  yeni kodla seed testi 2/2 geçiyor. 5,000 parçalı MODE-1 sentetik senaryo 5,000 PASS,
  7.14 s. Ham önce/sonra kayıt ve yalnız eski sürümün başarısız DXF'leri Git dışı
  `dogrulama/sca003_20261209/` içinde.
- **Sınır:** bu 5,000 koşu tek bir kontrollü MODE-1 üreticisidir; Kaggle'ın 5,000 karmalı
  senaryosunun birebir tekrarı değildir. Gerçek pafta koşusu yapılmadı. Eşdoğrultulu ayrı
  kirişleri, T birleşimlerini, nervürleri ve kısmi ortak sınırları kapsayan mevcut regresyonlar
  ayrı odak paketinde korundu; tüm kiriş testleri 138 passed (1.26 s), tam pytest 1785
  passed/4 deselected (44.93 s). Gerçek pafta girdisi mevcut değildi.

## §53 SCA-002: karma geometri ölçek kanıtı (2026-12-09)

- **Araştırma:** `etiket_olcek_onerisi`, LWPOLYLINE/HATCH sonucunu `YETERSIZ` değilse
  hemen döndürdüğü için dört LINE sınırlarının kanıtı atlanıyor. Bu, LINE ölçeği
  farklıysa çatışmayı gizleyebilir. Öte yandan yalnız kapalı kanıt yetersiz olduğunda
  LINE yedeği devreye girdiği için `COLUMN_DET3` içindeki detay da tek başına öneri
  üretebilir. `_oneri` ölçek sayımında aynı WCS merkezindeki temsilleri tek
  konum/ölçek sayıyor; ancak ONERI'nin `eslesmeler` listesi temsilleri ayrı tuttuğu
  ve `kalibrasyon_referanslari` bunları tek tek tükettiği için mükerrer referans oluşuyor.
- **Kalıcı deney:** `tools/mixed_scale_audit.py`; 500 sabit seed senaryosu, her birinde
  12 ana plan kolonu, aynı fiziksel kolon için iki/üç temsil (LWPOLYLINE, HATCH, dört
  LINE), 5 desteklenen ölçek, ayrıca desteklenmeyen 1000 cm/birim, döndürme ve
  COLUMN_DET3/DETAY grupları. Eski motora ve deneysel birleşik kanıt akışına aynı DXF
  nesneleri verildi. Baseline motor SHA256 `7054fc7c…`, çalışma motoruyla birebir aynı;
  deney üründe değişiklik yapmadı. Tam JSONL, hash, süre ve farklı DXF örnekleri
  `dogrulama/sca002_20261209/run500_final/` altında.
- **Sonuç (beklenen / eski / birleşik deney):** beklenen sınıflar 265 ONERI, 174
  CELISKILI, 61 YETERSIZ. Eski akış: **265 doğru öneri, 116 yanlış ölçek, 73 çelişki,
  46 yetersiz**. Birleşik akış: **265 doğru öneri, 26 yanlış ölçek, 174 çelişki,
  35 yetersiz**. Desteklenen ana ölçekle 5+ COLUMN_DET3 detay kanıtı çelişince yeni
  akış 174 senaryonun tümünde durdu; tek ölçekli doğru ONERI sayısı değişmedi.
  Ancak ana kolonların ölçeği desteklenmeyen 1000 iken LINE-only COLUMN_DET3 grubunun
  5+ destekli eşleşmesi 26 kez yanlış öneri üretti. Dolayısıyla kör birleşim güvenli
  değil; ürün algoritması değiştirilmedi ve kullanıcı koşulu gereği 5.000 senaryoya
  genişletilmedi. Standart ölçek listesi değişmedi.
- **Kapsam/mükerrer:** ONERI referanslarına seçilmiş 12 ana plan etiketi kapsamı eski
  akışta 366/500, deneyde 265/500; deneyin kalan 174 CELISKILI ve 35 YETERSIZ sonucu
  kalibrasyon referansı sunmuyor. Eski seçili referanslarda aynı merkez/ölçek
  mükerrerlerinin toplamı 2.928; deneysel sonradan tekilleştirme 0'a indirdi. Bu,
  geometri kanıtlarının tamamının ayrı fiziksel eleman olduğu anlamına gelmez.
- **Güvenlik/sınır:** SCA-001'in en az beş konumda rakip ölçek için `CELISKILI` kararı ve
  desteklenmeyen ölçek kabul etmeme kuralı korunuyor. Deney, desteklenmeyen kapalı
  geometri kanıtını güvenli biçimde tanıyıp LINE detay önerisini bloke eden bir yöntem
  doğrulamadı. Gerçek pafta karşılaştırması yapılmadı; sentetik sayılar GT/doğruluk oranı
  değildir. Sonraki SCA-002 adımı bu bloklama kanıtını araştırmaktır; SCA-004 başlamadı.

## §54 SCA-002: desteklenmeyen oranı yalnız veto kanıtı olarak kullanma (2026-12-09)

- **Deneysel kural:** kapalı geometri+etiket eşleşmelerinde, en az beş farklı WCS
  merkezinde aynı standart dışı oran bulunduğunda bu oran ölçek olarak önerilmedi;
  birleşik akışın olası ONERI sonucu `YETERSIZ` ile engellendi. İki destekli oran
  kümesi varsa SCA-001 gereği `CELISKILI` korundu. 1000 veya başka standart dışı
  değerler standart listesine eklenmedi, fiziksel birim doğrulaması beyan edilmedi.
- **İlk 500:** eski motor 265 doğru/116 yanlış/73 çelişki/46 yetersiz; veto deneyi
  265 doğru/**0 yanlış**/174 çelişki/61 yetersiz. Beklenen 265 ONERI, 174 CELISKILI,
  61 YETERSIZ sınıfı aynen korundu. Aynı merkezdeki seçili mükerrer referanslar
  2.928'den 0'a indi.
- **Yeni parametre dağılımı, 10.000 senaryo:** seed 300000–309999; kolon sayısı 5–30,
  ölçek, katman, koordinat ve temsil bileşimi değişti. Beklenen: 2618 ONERI, 787
  CELISKILI, 6595 YETERSIZ. Eski: **2611 doğru, 2335 yanlış, 786 çelişki, 4268
  yetersiz**. Veto deneyi: **2611 doğru, 3 yanlış, 786 çelişki, 6600 yetersiz**.
  Beklenen ONERI'lerden 7'si gereksiz durdu; bir çelişki yanlış öneriye dönüştü.
  Üç yanlış önerinin hepsinde grup kanıtı beş farklı eşleşmeye ulaşmamıştı; ilgili
  üretilmiş şekiller 12:1 en-boy sınırının kayan nokta yuvarlamasıyla ötesine düşüp
  mevcut şekil filtresinden elendi. Sınır gevşetilmedi. Dolayısıyla deney 10k kabul
  ölçütünü geçmedi; ürün koduna taşınmadı.
- **Mükerrer/kapsam:** 10k eski ONERI referanslarında 30.175 aynı merkez/ölçek
  mükerreri, deneysel tekilleştirmede 0. Deney yetersiz/çelişkili kararlarda referans
  sunmadığı için seçili ONERI referanslarındaki ana plan etiketi kapsamı eski
  3764/10000'den 2612/10000'e düştü; sentetik kapsam sayısı gerçek pafta doğruluğu
  değildir. Histogram, 12'den fazla kolon içeren senaryolarda önce en yüksek
  kolonların kutularını göstermiyordu; üretici artık tüm gözlenen kolon sayılarını yazar.
- **Kayıt ve doğrulama:** üretici `tools/mixed_scale_audit.py`; ilk 500 ham ölçümü
  `dogrulama/sca002_20261209/veto500_final/`, yeni 10k ölçüm ve farklılık DXF'leri
  `dogrulama/sca002_20261209/extended10k_spaced/`. Ürün/baseline SHA aynı
  (`7054fc7c…`), bu aşamada `pafta/` kodu değiştirilmedi. Etiket ve SCA-001 regresyon
  grubu 50 passed (0.83 s), üretici derlemesi ve `git diff --check` başarılı. Tam
  paket ve gerçek pafta koşusu yapılmadı. Sonuç: mevcut motoru koru; SCA-004'e geçme.

## §55 SCA-002: 12:1 sayısal sınırı ve karma temsil ürünü (2026-12-09)

- **Kök neden:** üç korunan seed'de 12:1 kesitlerin kenar oranları koordinat dönüşümü
  ve kayan nokta yuvarlamasıyla 12'yi 1.3e-11, 4.2e-9 ve 1.9e-10 aştı. Böylece
  ölçek kanıtı filtresi şekilleri reddediyor, güçlü desteklenmeyen kümeyi veto için
  görünmez kılıyordu. Tolerans koordinat ULP'si/kısa kenar oranından türetiliyor;
  sabit bir oran eklenmiyor. Testlerde tolerans bandının hemen dışı reddedildi.
- **Ürün değişikliği:** kapalı geometri ana kanıt; LINE dikdörtgenleri kapalı geometri
  yetersiz kaldığında yedek. Beş bağımsız kapalı gözlem desteklenmeyen oranı gösterirse
  global öneri `YETERSIZ` olur; desteklenmeyen oran hiçbir zaman ölçek kabul edilmez.
  Aynı merkez/ölçekte seçilen temsil tekrarları tek kalibrasyon referansına düşer.
  SCA-001 çelişkisi, standart ölçek listesi, kullanıcı onayı ve birim kapısı korundu.
  Deneysel tam birleştirme mevcut `test_polyline_onerisi_varken_cizgi_dikdortgenleri_karismaz`
  testinde yanlış `CELISKILI` verdiğinden ürüne alınmadı. Ayrı ölçekli LINE grubunun
  kapalı geometri önerisi yanındaki bağımsız çelişkisi için güvenli genel ayrım halen yok.
- **İlk 500 ve üç yeni 10k deney koşusu:** ilk 500 sonuç 265 doğru/0 yanlış/174 çelişki/61
  yetersiz; eski/yeni mükerrer seçili ref 2928/0. Üç ayrı seed aralığı 300000–309999,
  310000–319999 ve 320000–329999 sonuçları sırasıyla (doğru/yanlış/çelişki/yetersiz)
  **2618/0/787/6595**, **2592/0/763/6645**, **2620/0/773/6607**. Her koşuda
  beklenen sınıf ve ölçekle 10.000/10.000 eşleşti; gereksiz duruş ve kaçırılmış
  çelişki sayısı 0, mükerrer seçili ref 0. Bu sayılar tam birleştirme deneyinin
  sentetik oracle doğrulamasıdır; doğrudan ürün 30k koşusu değildir. Saklı her satırın
  kapalı geometri tanılarını ürünün kapalı-öncelikli kararına replay etmek de aynı
  sınıfları verdi; ürün bunu 30k DXF üzerinde doğrudan çalıştırmadı.
- **Tarihsel 10k koşularının sınıflandırması:** `extended10k` (100000–109999) ve
  `extended10k_valid` (200000–209999) eski generator hash'leriyle saklıdır. İlk
  generator 34 yanlış sınıf üretmiş ve o sürümün kesit sınırını aşan geometrileri
  içerdiği önceki incelemede saptanmıştır; ikinci sürümün beş sınıf farkı konum/etiket
  eşleşme ve sınır örnekleri içerir. Bu iki koşunun generator kaynak snapshot'ı
  tutulmadığından tüm senaryolar aynı generator ile yeniden üretilemez; sonuçları yeni
  validasyon toplamına katmadım, kayıtları/DXF'leri silmedim. Önceki `extended10k_spaced`
  koşusundaki üç 12:1 yanlış öneri, yeni 300000–309999 tekrarıyla 0'a indi.
- **Kapsam/limit:** seçilen ana plan etiketi referans kapsamı eski ve yeni algoritmada
  öneri/çelişki/yetersiz statülerine bağlıdır; çelişki ve yetersiz kararlar kalibrasyon
  ref'i vermez. İlk 500'de yeni ONERI kapsamı 265/500, üç 10k'da sırasıyla 2618, 2592,
  2620 durumdur. Fiziksel ölçüm veya gerçek pafta doğruluğu sayılmaz. Tam paket, `-m
  gercek` ve 128 pafta karşılaştırması sonuçları bu yazım anında bekliyor.
- **Kalıcı test/kayıt:** `testler/test_etiket_olcek_sayisal_sinir.py`,
  `tools/mixed_scale_audit.py`; JSONL, özet, SHA256, süre ve farklılık DXF'leri
  `dogrulama/sca002_20261209/boundary500_v2/`, `boundary10k_300000_v2/`,
  `boundary10k_310000/`, `boundary10k_320000/` altında. Odak ölçek grubu **60 passed**.

## §56 SCA-002 takip doğrulaması ve arayüz teması (2026-12-09)

- Tam pytest, son arayüz değişikliğinden önce **1795 passed, 4 deselected (46.48 s)**;
  kiriş/ölçek odak grupları **65 passed**. Sonuç işareti palette fırçası değişikliğinden
  sonra Guide/tema odak grubu **25 passed (0.82 s)**. Gerçek pafta (`-m gercek`) koşusu
  kullanıcı talimatıyla 182.55 s sonra kesildi (**2 passed**, tamamlanmadı); 128 pafta
  karşılaştırması atlandı. Bu nedenle SCA-001/002/003 gerçek çizim etkisi açık.
- Guide Markdown'ı ve Quick Start/kısayol HTML'ı sabit metin renkleri kullanmıyor;
  Guide açık ve koyu paletlerde okunaklıydı. Sonuç tablosundaki ✓/✗ renkleri sabit
  yeşil/kırmızıdan Qt metin paletine alındı; semboller ve tooltip ayrımı korundu.
  Yedi dilde Guide içerik/katalog testleri geçti. İngilizce Guide ve ana pencere
  ekranları 1.5× Qt offscreen'de üretildi; bu native masaüstü teması/DPI testi değildir.
- 700×500 mantıksal ana pencere görüntüsünde iki dock görünürken merkezi çizim alanı
  daralıp boş durum yönergesi kötü satırlandı. Küçük pencere yerleşimi bu aşamada
  düzeltilmedi; sonraki UI görevinde dock uyarlaması ve native Windows/macOS kontrolü
  gerekir. Ekran görüntüleri `/tmp/sca-guide-{light,dark}.png` ve
  `/tmp/sca-window-{light,dark}.png` içindedir; özel çizim kullanılmadı.

## §57 SCA-002: ürünün kayıtlı seed'lerde doğrudan ölçümü (2026-12-09 akşam)

- **Neden:** §53–§55'teki 500 ve 30.000 senaryoluk sayılar `tools/mixed_scale_audit.py::_candidate`
  deneyine aittir; o koşular ürünün `etiket_olcek_onerisi` fonksiyonunu çağırmaz. Kayıtlı
  `candidate_engine` SHA'sı (`5d79a1ce…`) bugünkü ürün dosyasından (`a7c44b98…`) farklıdır; deney o
  dosyanın yalnız yardımcılarını (`_sekiller`, `_cizgi_sekilleri`, `_oneri`) kullanır.
- **Yöntem:** kayıtlı her seed aynı üreticiyle yeniden üretildi (500 + 30.000 senaryonun parametre ve
  beklenen değerleri kayıtla birebir aynı), yalnız ürün fonksiyonu koşturuldu. Deney ve baseline
  sonuçları kayıttan okundu; tekrar edilmedi.
- **30k (seed 300000–329999):** ürün 30.000/30.000 oracle ile ve kayıtlı deney sonucuyla aynı (sınıf,
  ölçek, kolon katmanı, seçili referans sayısı); 102,3 / 100,0 / 103,0 s.
- **İlk 500 (seed 0–499):** ürün **265 doğru / 101 kaçan çelişki / 73 çelişki / 61 yetersiz**; deney
  265 / 0 / 174 / 61. 101 farkın hepsinde ürün ana plan ölçeğini `ONERI` verdi, oracle `CELISKILI`
  bekliyor; rakip `COLUMN_DET3` grubunda 5 ya da 8 etiketli şekil var, kapalı temsilli olanlar 0–4,
  kalanı yalnız LINE. §55'teki “replay aynı sınıfları verdi” cümlesi 30k için doğrudur; 500
  ailesinde aynı replay de 101 fark verir.
- **Yorum:** 10k üreticisinde (`_random_group`) her şeklin en az bir kapalı temsili vardır; LINE
  temsili hep aynı merkezde bir kapalı şekle eşlik eder. Bu ailede iki algoritma aynı konum/ölçek
  kümesini gördüğünden 30k eşleşmesi beklenen sonuçtur ve karma ya da yalnız-LINE gruplar için kanıt
  taşımaz. Ayrım yalnız 500 ailesinde (detay şekli tek temsilli) ortaya çıkar. Ne deney ne ürün,
  yalnız-LINE gruplardaki desteklenmeyen ölçeği veto için sayar; hiçbir üretici bunu sınamaz.
- **Sınır:** ölçüm sentetiktir; oracle üreticinin varsayımıdır. §37'de LINE dikdörtgenlerini her
  zaman eklemenin 11 gerçek paftada geçerli öneriyi `CELISKILI` yaptığı ölçülmüştü; 500 ailesinin
  oracle'ı gerçek paftalardaki “büyütülmüş LINE detayı” durumuyla çelişebilir. Bu ölçümde ürün kodu
  değişmedi; gerçek pafta koşusu yapılmadı.
- **Kayıt:** `dogrulama/sca002_20261209/urun_dogrudan/` (betik, satır bazlı JSONL, `ozet.json`, 30k
  günlüğü).

## §58 SCA-002: çapraz temsil çelişkisi (2026-12-10)

- **Sorun (§57):** ürün, kapalı geometri (polyline/tarama) öneri verdiğinde dört LINE ile çizilmiş
  dikdörtgenlere hiç bakmıyordu. Başka ölçekte, bağımsız etiketli bir grup kısmen ya da tümüyle LINE
  ile çizildiyse kapalı tarafta eşiğin (5 konum) altında kalıyor ve öneri verilmeye devam ediyordu.
  Aynı açık ters yönde de vardı: LINE önerisinin yanındaki rakip grup iki temsile bölünmüşse hiçbir
  akış tek başına 5'e ulaşmıyordu.
- **Kural (`pafta/etiket_olcek.py::_capraz_temsil_celiskisi`):** öneriyi yine tek temsil verir (önce
  kapalı; kapalı `YETERSIZ` ise LINE). Öbür temsil öneri veremez, öneriyi güçlendiremez, yalnız
  durdurabilir: önerilen ölçek dışındaki bir standart ölçek, iki temsilin konumları birlikte
  sayıldığında `MIN_ESLESME` (5) ayrı konuma ulaşıyorsa sonuç `CELISKILI` olur. Aynı konumdaki
  polyline/tarama/LINE tekrarları tek konumdur; kesit/detay katmanı filtresi aynen geçerlidir.
- **Büyütülmüş detay muafiyeti (yalnız kapalı öneri + LINE rakip):** LINE dikdörtgeni önerilen
  ölçekten büyük çizilmişse (cm/birim daha küçük) ve etiketi, öneriyi destekleyen bir kapalı şeklin
  etiketiyle aynı kesit ölçüsünü taşıyıp başka bir eleman kodu söylemiyorsa o elemanın büyütülmüş
  detayı sayılır ve konum sayımına girmez. Eleman kodu, etiketin kesit ölçüsü dışındaki harf/rakam
  parçalarıdır (eleman sözcükleri ve cm/mm hariç); kodu olmayan etiket çelişemez. Bu, §37'de gerçek
  paftalarda görülen “1/50 planın yanında 1/20–1/25 LINE detayı” durumunu ve
  `test_polyline_onerisi_varken_cizgi_dikdortgenleri_karismaz` sözleşmesini korur. Sayılanlar:
  başka eleman kodu, planda olmayan kesit ölçüsü ya da büyütülmemiş (aynı etiketli olsa da daha
  küçük çizilmiş) LINE grubu.
- **Yön:** değişiklik yalnız `ONERI → CELISKILI` üretir. Yeni öneri, başka ölçek, başka kolon
  katmanı ya da ek kalibrasyon referansı üretmez; kullanıcı onayı ve birim kapısı aynıdır.
- **Aynı dosyada iki ek düzeltme (sonuç değiştirmez):** (1) SCA-002 vetosundaki desteklenmeyen
  ölçek sayımı her şekil için bütün etiketleri tarıyordu (şekil × etiket); etiket ızgarasıyla
  daraltıldı, uzaklık/oran sınamaları aynı, sonuç tam taramaya eşit (40 senaryoda regresyon testi).
  (2) `_cizgi_sekilleri` içindeki `try`, tembel üreticiyi sarmadığı için hatayı yakalamıyordu; LINE
  döngü araması artık orada tüketiliyor, arama hata verirse kapalı öneri korunuyor.
- **Ölçüm (hepsi sentetik; ürün fonksiyonu doğrudan koşturuldu):**

  | Senaryo kaynağı | Önceki ürün | Yeni ürün |
  |---|---|---|
  | 500 ailesi (seed 0–499) | 399/500 oracle ile aynı, 101 kaçan çelişki | 500/500 (265 öneri / 174 çelişki / 61 yetersiz) |
  | Üç 10k aralığı (300000–329999) | 30.000/30.000 | 30.000/30.000 (sınıf, ölçek, katman, referans sayısı aynı) |
  | Yeni 3.000 geniş seed (330000–332999) | — | önceki ürünle alan alan birebir aynı |
  | SCA-001 üreticisi (450 durum) | — | önceki ürünle birebir aynı |

  Yeni üretici `tools/cross_representation_audit.py` (seed 400000–410999, aile başına 1.000):

  | Aile | Beklenen | Önceki ürün | Yeni ürün | Tam birleşik deney |
  |---|---|---|---|---|
  | tek ölçek | öneri | 1000 | 1000 | 1000 |
  | bağımsız karma grup (başka kod, ≥5 konum, <5'i kapalı) | çelişki | 0 | 1000 | 1000 |
  | bağımsız LINE grubu (planda olmayan kesit ölçüsü, kodsuz) | çelişki | 0 | 1000 | 1000 |
  | aynı etiketli büyütülmüş LINE detayı | öneri | 1000 | 1000 | 0 |
  | aynı, bir ya da iki tarafta kodsuz etiket | öneri (ürünün kendi kuralı) | 1000 | 1000 | 0 |
  | aynı etiketli küçültülmüş LINE kopyası | çelişki | 0 | 1000 | 1000 |
  | eşik altı rakip (≤4 konum) | öneri | 1000 | 1000 | 1000 |
  | kesit/detay katmanındaki rakip | öneri | 1000 | 1000 | 1000 |
  | LINE planı + karma rakip (1–4 kapalı + 1–4 LINE, toplam ≥5) | çelişki | 0 | 1000 | 1000 |
  | LINE planı + eşik altı rakip | öneri | 1000 | 1000 | 1000 |
  | yalnız-LINE grubu, standart dışı ölçek | tanımsız (yalnız ölçüm) | 1000 öneri | 1000 öneri | 1000 öneri |

  Hücreler beklenenle uyuşan senaryo sayısıdır. Önceki ve yeni ürün arasındaki tek geçiş
  `ONERI → CELISKILI`dir (500 ailesinde 101, yeni üreticinin 3.300'lük ayrı örneğinde 1.200).
- **Hız (sentetik, en iyi 3 tekrar):** 10.000 etiketli kapalı kolon 7,49 → 0,41 s (ızgara); aynı
  pafta pline+tarama+LINE ikizli 14,92 → 1,21 s. Bedel: kapalı öneri veren paftada LINE döngü araması
  artık her zaman çalışıyor; 200 kolon + 500.000 ayrık LINE 0,33 → 2,78 s, 500.000 LINE'ın
  oluşturduğu 125.000 dikdörtgenle 0,33 → 5,21 s (LINE başına yaklaşık 5–10 µs). Gerçek paftalardaki
  net süre etkisi ölçülmedi.
- **Test:** `testler/test_etiket_olcek_capraz_temsil.py` 122 test (kural, muafiyet, eşik, katman
  filtresi, LINE önerisi yönü, 500 ailesinden 8 kaçak seed, üretici aileleri, döndürme/öteleme
  değişmezliği, ızgara = tam tarama, döngü araması hatası). Tam pytest **1918 passed / 4 deselected
  (43.06 s)**.
- **Sınırlar ve açık kalanlar:**
  1. Gerçek pafta etkisi ölçülmedi. §37'deki 11 paftada LINE detaylarının etiketleri plan
     kolonlarının etiketleriyle aynı kesit ölçüsünü taşımıyorsa (ör. kiriş ya da temel kesiti
     detayları) bu paftalarda geçerli öneri yeniden `CELISKILI` olur. Değişiklik commit edilmeden
     önce yalnız etiket ölçeği kararının eski/yeni karşılaştırması gerçek paftalarda yapılmalıdır.
  2. Yalnız-LINE grubun standart dışı ölçeği hâlâ görülmüyor (tabloda son satır); SCA-002 vetosu
     yalnız kapalı şekilleri sayar. Bu oturumda değiştirilmedi: beklenen davranış tanımlı değil.
  3. Kodsuz etiketle, aynı kesit ölçüsünde ve büyütülmüş çizilmiş gerçekten bağımsız bir LINE
     grubu detay sanılır (etiket bunu ayırt edemez).
  4. LINE dikdörtgenleri kapalı öneriyi desteklemez: ana grup iki temsile bölünmüş ve hiçbiri tek
     başına 5 konuma ulaşmıyorsa sonuç `YETERSIZ` kalır (güvenli yön).
  5. Sentetik beklentiler üreticinin varsayımıdır; “kodsuz” ailesi ürünün kendi kuralını sınar,
     bağımsız kanıt değildir.
- **Kayıt (özel):** `dogrulama/sca002_20261209/urun_dogrudan_capraz/` (500 ve 30k, yeni ürün),
  `dogrulama/sca002_20261209/capraz_temsil_11k/` (yeni üretici), değişiklik öncesi ürün kopyası
  `dogrulama/sca002_20261209/etiket_olcek_once_cizgi_kaniti.py`.

## §59 SCA-004: paralel kirişlerin bağlamsal sınıfı (2026-12-10)

Bulgu metni 2026-12-10'da proje sahibinden alındı: Kaggle'da 5.000 sentetik kiriş senaryosunun
“MODE-3” ailesinde (300 cm aralıklı dört bağımsız paralel kiriş, 1.000 senaryo) 673 başarılı / 327
başarısız; 654 kiriş güvenilir yerine belirsiz; sorun 40 cm (151) ve 50 cm (176) genişlikte; fazladan
güvenilir kiriş yok, kaynak handle eşleşmeleri doğru; dıştaki iki kiriş güvenilir, içteki ikisi
`ANA_PLAN_KIRISI_OLARAK_DOGRULANMADI`. Bu oturumda **ürün kodu değiştirilmedi** (`pafta/kiris.py`
SHA `6d3b47616146…`); yapılan iş yeniden üretme, kök neden ve karar için kanıttır.

- **Yeniden üretme (ürün doğrudan, sentetik).** Kaggle üreteci depoda yok; aile yazılı tariften
  yeniden kuruldu (`tools/parallel_beam_audit.py`, `mode3`; seed'ler Kaggle seed'leri değildir).
  1.000 senaryoda 658 tümü güvenilir / 342 karışık sınıf; belirsiz kiriş 684 (= 342 × 2); 40 cm'de
  166/166, 50 cm'de 176/176 senaryo karışık, 20–35 cm'de 0. Yapı bulguyla aynıdır.
- **Kök neden.** Tek kural: `_tekrarlanan_dar_cizgi_alani_kaniti`. Aday çiftin eksenine dik ±16
  çift genişliği içinde, aynı katmanda, boyunun %85'ini örten en az 8 paralel çizgi konumu ve bu
  konumlar arasında çift genişliğine eşit (%8) en az 3 aralık arar. “Çift genişliğine eşit aralık”
  her bağımsız kirişin kendi iki yüzü arasındaki aralıktır; kirişler **arasındaki** boşluk hiç
  sınanmaz. Sonuç: aynı genişlikte dört çiftin sekiz çizgisi pencereye sığarsa kural tetiklenir.
  Bir yanında tek komşusu olan iç kiriş için koşul `eksen aralığı ≤ 7,75 × genişlik`, iki yanında
  ikişer komşusu olan için `≤ 8,25 ×`, dış kiriş için `≤ 5,17 ×` genişliktir. 300 cm aralıkta eşik
  38,7 cm'dir: 35 cm güvenilir, 40 cm belirsiz. Aynı kanıtı taşıyan dört kirişten ikisinin
  belirsiz olması pencerenin konumundan gelir, kanıttan değil.
- **Kapalı-form model.** Bu koşul araçta üründen bağımsız yeniden yazıldı (sabitler kopyalandı).
  5 ailede 5.000 senaryoda (seed 500000–504999) modelin kiriş başına tahmini ürünle **5.000/5.000**
  aynıdır; sınıfı başka bir mekanizma etkilemiyor. Geometri hatası 0: her kiriş bir kez, kendi iki
  yüzüyle, ekseni 1e-6 içinde; fazladan aday yok.

  | Aile (1.000'er senaryo) | Tümü güvenilir | Karışık | Tümü belirsiz | Belirsiz kiriş |
  |---|---:|---:|---:|---:|
  | `mode3`: 4 etiketsiz kiriş, 300 cm | 658 | 342 | 0 | 684 |
  | `spacing`: 4–8 etiketsiz kiriş, 150–600 cm | 702 | 201 | 97 | 1.351 |
  | `few`: 2–3 etiketsiz kiriş | 1.000 | 0 | 0 | 0 |
  | `labelled`: her şeritte eşleşen kiriş etiketi | 1.000 | 0 | 0 | 0 |
  | `one_unlabelled`: bir iç kiriş etiketsiz | 661 | 339 | 0 | 339 |

- **Kuralın kaynağı.** Kural 2026-12-01'de tek bir asmolen bodrum planındaki insan onaylı iki
  nervür çiftinden çıktı (`TASKS.md`); regresyonu 10 cm diş / 40–50 cm eksen aralığıdır. Bilerek
  ölçekten bağımsız yazılmıştır, bu yüzden 10 cm diş / 60 cm aralık ile 50 cm kiriş / 300 cm aralık
  (ikisi de oran 6) ayırt edilemez. Rapora yazılan gerekçe (“tekrarlı dar geometri”) 2,5 m net
  aralıklı 50 cm'lik elemanlar için doğru değildir.
- **Etiket ve mesnet.** Etiketi eşleşen kiriş (`KAYNAKTA_ESLESTI`) bu kuraldan muaftır: etiketli
  ailede 1.000/1.000 güvenilir. Etiket yalnız kiriş katmanında ve şeridin içindeyken eşleşir; ayrı
  yazı katmanındaki etiket eşleşmez. Mesnet merkezleri kuralı etkilemez (denendi).
- **Nervür alanı ölçümü.** 12 çiftlik 10–12 cm diş / 50–77 cm eksen aralığı alanında ürün hiç çift
  kurmadı (24 tek çizgi, belirsiz): net boşluk da geçerli kiriş genişliği olduğundan eşleme
  belirsizdir. Güvenilir ölçekte kural yalnız net boşluk > 80 cm iken devreye girer.
- **Hüküm.** Davranış amaçlanan güvenlik davranışı olarak savunulamaz: (1) özdeş elemanlara konuma
  göre farklı sınıf verir; (2) aynı aralıkta kiriş genişledikçe belirsiz yapar; (3) ayırt etmesi
  gereken iki durumu yalnız oranla ayıramaz. Etiketsiz tekrarlı çiftleri “incelenmeli” saymak ise
  savunulabilir bir tercihtir; hangisinin isteneceği proje sahibinin kararıdır.
- **Seçenekler (uygulanmadı).**
  1. *Tutarlılık:* karar pencereye göre değil grup düzeyinde verilir. Eşik eklemez; MODE-3'te dört
     kirişin dördü de belirsiz olur (güvenli yön, Kaggle ölçütüne göre daha kötü).
  2. *Fiziksel ölçüt (öneri, 1 ile birlikte):* ölçek güvenilirken kural yalnız çiftler arasındaki
     net boşluk bir dişli döşeme sınırını aşmıyorsa uygulanır; ölçek güvenilir değilse bugünkü
     davranış kalır. MODE-3'te dört kiriş güvenilir olur, asmolen regresyonu (net boşluk 30–40 cm)
     korunur. Sınır değeri resmî metinden alınmalıdır: TS 500 dişli döşeme tanımındaki 70 cm
     serbest aralık ikincil kaynakta doğrulandı, **resmî metinle doğrulanmadı**; EN 1992-1-1
     5.3.1(6) metnine ulaşılamadı.
  3. *Olduğu gibi bırakmak* ve gerekçe metnini düzeltmek.
  Her seçenek kiriş sınıflandırma kuralını değiştirir: onay ve gerçek pafta eski/yeni
  karşılaştırması gerekir.
- **Test:** `testler/test_kiris_paralel_baglam.py` 101 test. Geometri testleri sözleşmedir;
  “bugünkü davranış” adlı testler açık bulguyu sabitler, istenen davranışı değil.
- **Sınırlar:** yalnız sentetik; gerçek paftada bu kuralın kaç kirişi etkilediği ölçülmedi.
  Geniş yastık kirişli asmolen planlarda etiketi eşleşmeyen gerçek kirişlerin belirsiz kalması
  olasıdır, ölçülmemiştir.
- **Kayıt (özel):** `dogrulama/sca004_20261210/paralel_kiris/` (`results.jsonl`, `summary.json`).

## §60 Perde motoru doğrulaması (2026-12-10)

`pafta/perde.py` (tamamı okundu) ve `pafta/perde_etiket.py` ürün fonksiyonları sentetik çizimlerde
doğrudan koşturuldu. Beklenen kayıtlar çizimi üreten parametrelerden gelir, motordan değil
(`tools/perde_audit.py`). Commit `61fec7b` (dal `gt/motor-dogrulama`, §64). Değişiklik öncesi kopya
`dogrulama/perde_20261210/perde_once.py` (SHA `e8d980bc236d…`); bu bölümün sonundaki dosyanın
SHA'sı `810f84120012…`, §63 sonrası son dosyanınki `e6c277cf59a3…`.

- **Düzeltilen kusurlar (üçü de tolerans, eşik ya da sınıf kuralı değiştirmez):**
  1. *Köşegen açık çizgi çifti.* `_acik_cizgi_ciftleri` her yüzü baskın bileşene göre yönlendirir.
     Tam 135°/315°'de `|ux| = |uy|` olduğundan yönü yuvarlama belirler; aynı perdenin iki yüzü zıt
     yönlenince uç hizası sınaması düşer ve etiketli perde iki tek çizgi olarak kalır. 1.500
     ötelemede 135°'de 806, 315°'de 805 kaçak; 45°/225°'de ve 135° ± 1e-8°'de 0. Çözüm: eş, bu
     yüzün yönünde okunur.
  2. *Yön kovası.* `% 180.0` sıfırın hemen altındaki açıyı 180,0'a yuvarlar; bu 360 numaralı
     kovaya düşer ve 0 numaralı kovadaki eşiyle karşılaştırılmaz. Bir ucu bir kayan nokta adımı
     aşağıda olan yatay yüz eşini bulamaz. Çözüm: kova numarası `% 360`.
  3. *Kaynak ilişkisi kaydı.* `_ortak_katman_adaylarini_ekle` aynı sınırın ikinci temsilini adaya
     bağlarken ilişkiyi üç yolda farklı yazıyordu: kapalı nesne adayında rapora hiç yazılmıyor,
     LINE döngüsü adayında iki kez yazılıyordu. Çözüm: tek yardımcı, her kaynak bir kez.
- **Hız (çıktı aynı).** `add_candidate` her yeni sınırı önceki bütün sınırlarla
  karşılaştırıyordu; 3.000 LINE'da 14,8 s'nin 13,3 s'si (4,5 milyon karşılaştırma). Sınırlar
  noktalarının ızgara hücrelerine göre dizinlendi; karşılaştırma fonksiyonu ve sırası aynıdır,
  yalnız eşit olamayacak sınırlar atlanır (arama yarıçapı karşılaştırma toleransının en az iki
  katı; sayılamayan nokta ya da çok hücre tam taramaya düşer).

  | Perde katmanı (sentetik) | Önce | Sonra | Çıktı |
  |---|---:|---:|---|
  | 1.000 LINE | 0,50 s | 0,05 s | aynı |
  | 2.000 LINE | 2,00 s | 0,21 s | aynı |
  | 4.000 LINE | 8,05 s | 0,76 s | aynı |
  | 8.000 LINE | 32,16 s | 2,98 s | aynı |
  | 3.000 karışık nesne (tekrarlı) | 2,66 s | 0,14 s | aynı |

- **Denetim (aile başına 500 senaryo, seed 600000+; “önce” = değişiklik öncesi kopya):**

  | Aile | Yeni: beklenenle uyum | Önce: uyum | Önce = yeni çıktı |
  |---|---:|---:|---:|
  | açık çizgi çifti, serbest açı | 500 | 500 | 500 |
  | açık çizgi çifti, tam köşegen | 500 | 412 | 412 |
  | açık çizgi çifti, yataya bir adım | 500 | 274 | 274 |
  | kapalı dikdörtgen, eşik çevresi oranlar | 500 | 500 | 500 |
  | LWPOLYLINE + HATCH aynı sınır; özdeş ikiz | 500 | 500 | 500 |
  | blok: INSERT/MINSERT, döndürme, ölçek, ayna | 500 | 500 | 500 |
  | ortak katman kaynak ilişkileri | 500 | 0 | 0 |
  | kalabalık (beklenti yok) | – | – | 500 |

  Önce/yeni farkı yalnız düzeltilen üç kusurun ailelerindedir.
- **Açık bulgular (değiştirilmedi, karar ya da gerçek pafta ölçümü ister):**
  1. *Gerekçesiz belirsiz bant.* Perde adaylığı `oran ≥ 6 − 0,001` ister; `PERDE_ORAN_YETERSIZ`
     bulgusu `oran < 6 − 0,006` iken yazılır (`esik_altinda`, %0,1). Arada kalan 5,994 ≤ oran <
     5,999 doğrulanmış sınır `BELIRSIZ` olur ve oran bulgusu almaz (kapalı ailede 54/500). İki
     tolerans aynı eşiğe aittir; hangisinin geçerli olacağı tolerans kararıdır.
  2. *Perde katmanı önerisi metni ham okuyor.* `perde_etiket._etiketler` konumu `dxf.insert`,
     yönü yalnız `rotation` alanından okur. Yönü `text_direction` vektörüyle verilen MTEXT'te
     döndürülmüş duvarlar oy alamaz (`ONERI` → `YETERSIZ`); aynalı OCS'li TEXT'in konumu yanlış
     okunur (`YETERSIZ`). Hata güvenli yöndedir (öneri kaçar, yanlış öneri üretmez).
     `kiris_etiket._etiketler` aynı okumayı kullanır. Motorun ortak yardımcısı
     (`metin_wcs_noktasi`) burada kullanılmıyor. Düzeltme gerçek paftalarda katman önerisini
     değiştirebileceği için uygulanmadı. **Sonradan (§62) düzeltildi.**
  3. *Kalan karesel yerler.* Açık çizgi çifti havuzu aynı yöndeki bütün çizgileri tarar (8.000
     LINE'da kalan 2,98 s buradan; 30.000'de yaklaşık 40 s beklenir). Ortak katman aday taraması
     daha pahalıdır: 250 perde oranlı dikdörtgen + 250 tarama 0,53 s, 1.000 + 1.000 8,13 s, 2.000 +
     2.000 32,32 s. Kabul edilen çift başına bütün çizgilerin “arada çizgi” taraması ve çift ×
     etiket döngüsü de doğrusal değildir. Gerçek paftalardaki payları ölçülmedi.
     **Sonradan (§63) dördü de dizine alındı; çıktı aynı.**
  4. Tam köşegen perdede kayıt köşelerinin başlangıç ucu yuvarlamaya bağlıdır (aynı dikdörtgen,
     farklı köşe sırası).
- **Test:** `testler/test_perde_dogrulama.py` 95 test. Köşegen, yatay ve üç kaynak ilişkisi testi
  değişiklik öncesi kopyada kalır; ızgara = tam tarama eşitliği ve arama hücrelerinin üst küme
  olduğu (3.000 rastgele sınır) ayrıca sınanır. Tam pytest **2114 passed / 4 deselected (45,20 s)**.
- **Sınırlar:** yalnız sentetik. Düzeltmelerin gerçek paftalardaki etkisi ölçülmedi: köşegen/yatay
  düzeltmesi yeni `LINE_PAIR` kaydı üretebilir, kaynak ilişkisi düzeltmesi rapor içeriğini
  değiştirir. Perde aşamasının gerçek paftalardaki süre kazancı ölçülmedi. Perde sınıfının
  gerçek doğruluğu için insan GT'si gerekir; bu bölüm onu vermez.
- **Kayıt (özel):** `dogrulama/perde_20261210/denetim/` (`results.jsonl`, `summary.json`), SHA
  kayıtları ve değişiklik öncesi kopyalar aynı klasörde.

## §61 SCA-004 düzeltmesi: tekrarlı çizgi alanı için zincir kuralı (2026-12-10)

Proje sahibi yön seçimini bıraktı (“1 için ne istiyorsan onu yap”). §59'da önerilen yön uygulandı:
grup düzeyinde tutarlılık + elemanlar arası boşluğa bağlı fiziksel ölçüt. Değişiklik çalışma
ağacındadır; **gerçek paftada ölçülmedi, bu yüzden commit edilmedi.** Değişiklik öncesi kopya
`dogrulama/sca004_20261210/kiris_once.py` (SHA `6d3b47616146…`), yeni `pafta/kiris.py` SHA
`9c600deaa778…`.

- **Kural (`_tekrarlanan_dar_cizgi_alani_kaniti`).** Eski kural adayın çevresinde ölçekten bağımsız
  ±16 genişliklik pencerede en az 8 çizgi konumu ve adayın genişliğine eşit en az 3 aralık arıyordu;
  aralıkların hangisinin eleman, hangisinin boşluk olduğuna bakmıyordu. Yeni kural aynı iki sayıyı
  **zincir** üzerinde arar: adayın iki yüzünden dışarı doğru, ardışık konumlar arasındaki boşluk
  motorun kendi en büyük eleman genişliğini (`Ayar.kiris_en_max`, cm çiziminde 80 cm) uç toleransı
  kadar aşmadığı sürece yürünür. Daha geniş ilk boşluk zinciri keser: böyle bir boşluk eleman
  olamaz, iki yanı birbirinden bağımsızdır. Bakılan uzaklık her iki yana altı eleman genişliğidir
  (dört çiftlik en küçük alanın öbür ucuna kenardaki çiftten erişmeye yeter). Sınır yönetmelikten
  değil, çift kurma aşamasının zaten kullandığı genişlik sınırından alınır; TS 500'ün 70 cm serbest
  aralık değeri resmî metinle doğrulanmadığı için kullanılmadı. Uç toleransı payı, 80 cm çizilmiş
  boşluğun yuvarlamayla sınırın iki yanına düşmemesi içindir.
- **Değişmeyenler.** Sayı eşikleri (8 konum, 3 aralık), aralık toleransı (%8), örtüşme (%85),
  paralellik (0,25°), etiketi eşleşen kirişin muafiyeti, gerekçe metni (yedi dil kataloğu aynı
  anahtarı kullanır) ve eğik sınır kanıtının baktığı 16 genişliklik pencere. Sınır verilmeden
  çağrılırsa eski pencere kuralı çalışır (doğrudan çağıran üç regresyon testi bunu kullanır).
  Kanıt kaydına iki alan eklendi: `zincir_en_buyuk_bosluk_ham`, `zincir_bosluk_siniri_ham`.
- **Etkisi (iki yönde):** (a) aralarındaki boşluk bir eleman genişliğinden büyük olan paralel
  kirişler artık belirsiz yapılmaz (SCA-004'teki durum); (b) bir alanın kenarındaki çiftler ve
  genişliğine göre seyrek dizilmiş dar çiftler (eksen aralığı 7,75 genişlikten büyük ama boşluğu
  80 cm'den küçük) artık içtekilerle aynı sınıfı alır. (b) daha önce güvenilir çıkan bazı çiftleri
  belirsize indirir; gerçek paftalardaki sayısı ölçülmedi.
- **Denetim (`tools/parallel_beam_audit.py`, aile başına 1.000 senaryo, seed 500000+).** Beklenen
  sınıf çizim parametrelerinden hesaplanır; kural sabitleri araca kopyalanmıştır.

  | Aile | Sonuç | Kuralla uyum | Önce (§59) |
  |---|---|---:|---|
  | `mode3`: 4 kiriş, 300 cm | 1.000 hepsi güvenilir | 1.000 | 658 güvenilir / 342 karışık |
  | `spacing`: 4–8 kiriş, 150–600 cm | 1.000 hepsi güvenilir | 1.000 | 702 / 201 karışık / 97 hepsi belirsiz |
  | `few`: 2–3 kiriş | 1.000 hepsi güvenilir | 1.000 | 1.000 |
  | `labelled` | 1.000 hepsi güvenilir | 1.000 | 1.000 |
  | `one_unlabelled` | 1.000 hepsi güvenilir | 1.000 | 661 / 339 karışık |
  | `rib_field`: 4–10 diş, boşluk 30–75 cm | 1.000 hepsi belirsiz (6.984 çift) | 1.000 | yeni aile |
  | `rib_field_few`: 2–3 diş | 1.000 hepsi güvenilir | 1.000 | yeni aile |
  | `beams_beside_field`: alan + uzakta 2 kiriş | 1.000: dişler belirsiz, kirişler güvenilir | 1.000 | yeni aile |
  | `mixed_gaps`: boşluklar tek tek 40–120 cm | 4+ dişlik zincirlerde 2.508 çift belirsiz, 1–3 dişlik zincirlerde 7.608 çift güvenilir | 1.000 | yeni aile |

  Dokuz ailede kural 9.000/9.000 senaryoda her elemanın sınıfını açıklar; geometri hatası, eşsiz
  diş, çizilmemiş elemandan güvenilir aday yok. `mixed_gaps` ailesinde 80–81 cm boşluklar zinciri
  sürdürür (uç toleransı), 81 cm üstü keser.
- **Yeni açık bulgu: genişlik sınırı toleranssız.** Çift kurma `kiris_en_min ≤ aralık ≤
  kiris_en_max` karşılaştırmasını pay bırakmadan yapar. Tam 10 cm genişlikte tek çift, rastgele
  açıda 400 çizimin 303'ünde; tam 80 cm'de 331'inde çift olur; 10,000001 ve 79,999999 cm'de
  400/400. Döndürülmüş koordinatın yuvarlaması sonucu belirler. Ölçüm ailesi `min_width_field`
  (2–10 diş, tam 10 cm): 1.000 senaryoda 2.638 diş çift kurulamadı (iki tek çizgi, belirsiz), 11
  senaryoda iki dişin arasındaki boşluk güvenilir aday oldu (13 aday). Eksen hizalı çizimde risk
  küçük ama sıfır değil: koordinatları 0,1 basamaklı 400 çizimde tam 80 cm'lik çiftin 3'ü, tam
  10 cm'lik çiftin 2'si kaçtı (fark 80,00000000000001 gibi hesaplanınca); 79,9 ve 25 cm'de 400/400.
  Bu bir tolerans kararıdır; değiştirilmedi.
- **Hız.** Aday başına tek sorgu; eski/yeni süre sentetikte aynı (1.000 dişlik alan 0,34 → 0,37 s,
  6.000 bağımsız kiriş 3,97 → 4,04 s; fark ölçüm gürültüsü düzeyinde). Dar çiftlerde bakılan
  uzaklık büyüdü (10 cm'de 160 → 491 cm); kübik eğik sınır araması eski penceresinde tutulduğu
  için süre artmadı. Gerçek paftada ölçülmedi.
- **Test:** `testler/test_kiris_paralel_baglam.py` 225 test (eski davranışı sabitleyen testler
  yeni kurala göre yeniden yazıldı): 300 cm aralıklı dört kiriş altı genişlikte güvenilir; alanın
  kenar ve iç dişleri aynı sınıf; sınırın iki yanı (80,9 / 81,1 cm) dört açıda; üç çift alan
  değil, dördüncü çift hepsini alan yapar; geniş boşlukla ayrılan gruplar ayrı değerlendirilir;
  30 dişlik alanda dışarıda kalan yok; farklı genişlikte komşu tekrar sayılmaz; başka katman
  zinciri sürdürmez; mm/cm/m çizimde aynı sınıf; geçersiz sınır eski kurala döner. Kiriş testlerinin
  tamamı 392 geçti.
- **Sınırlar:** yalnız sentetik; dişli alan aileleri bu kural için kurulmuştur, gerçek bir asmolen
  alanının böyle çizildiğinin kanıtı değildir. Eşit boylu çizgilerden oluşan alanda çift kurma
  aşaması hâlâ hiç çift kurmaz (§59), o davranış değişmedi. “Aynı sınıf” güvencesi birbirini
  gören elemanlar içindir: bir eleman, kendi boyunun en az %85'i kadar örtüşen çizgileri sayar.
  Kirişin genişliği dişlerin arasındaki boşluğa eşitse (±%8) ve alana bir eleman genişliğinden
  yakınsa hâlâ belirsiz olur (eski kuralda da böyleydi).
- **Kayıt (özel):** `dogrulama/sca004_20261210/zincir_kurali/` (`results.jsonl`, `summary.json`),
  `kosu_zincir.log`, `sha_zincir.txt`, `sca004_hiz.py`.

## §62 Katman önerisi: etiket metninin konumu ve yönü (2026-12-10)

§60'ın ikinci açık bulgusu. Proje sahibi “programı iyi yönde etkileyecekse yapalım” dedi; okuma
hatası olduğu için düzeltildi. Commit `89618cd` (dal `gt/motor-dogrulama`, §64). Değişiklik öncesi
kopyalar `dogrulama/perde_20261210/` (`perde_etiket_once.py` SHA `db0c23a27734…`,
`kiris_etiket_once.py` SHA `d4d82d94235d…`).

- **Kusur.** `perde_etiket._etiketler` ve `kiris_etiket._etiketler` etiketin yerini ham
  `dxf.insert`, yönünü yalnız `rotation` alanından okuyordu. İki durumda yanlıştır: (1) MTEXT
  yönünü WCS yön vektörüyle (`text_direction`) verir ve bu vektör `rotation`'dan önce gelir;
  (2) aynalı düzlemdeki TEXT (ekstrüzyon (0, 0, −1); aynalı blok patlatılınca oluşur) yerini ve
  açısını o düzlemde tutar: plandaki x işareti ters, açı 180° − θ'dır. Sonuç: döndürülmüş MTEXT
  etiketleri ve aynalı etiketler oy veremiyordu.
- **Düzeltme.** `pafta/geometri.py::metin_wcs_yonu` (yeni) taban çizgisi yönünü planda birim vektör
  olarak verir; yer için motorun mevcut `metin_wcs_noktasi` yardımcısı kullanılır. Olağan metinde
  (ekstrüzyon +Z, yön vektörü yok) eski ifade aynen hesaplanır. Kiriş motorundaki `_etiket_acisi`
  ve görüntüleyici zaten böyle okuyordu; kural, tolerans ve oy eşiği değişmedi.
- **Kütüphane gözlemleri (ezdxf 1.4.5, ölçüldü):** aynalı bloktan patlatılan MTEXT WCS ekleme
  noktası ve WCS yön vektörü taşır, `rotation` taşımaz; `MText.ocs()` ekstrüzyondan bağımsız
  birim dönüşümdür (bu yüzden düzlem ekstrüzyondan kurulur); aynalı TEXT'in noktası ve açısı OCS'tedir;
  `add_mtext` sıfır yön vektörünü (1, 0, 0) ile değiştirir.
- **Kanıt.** Olağan çizimlerde eski = yeni: 3.000 perde + 3.000 kiriş senaryosunda öneri özeti ve
  okunan etiket demetleri bit bit aynı (perde 1.163 `ONERI` / 1.835 `YETERSIZ` / 2 `CELISKILI`;
  kiriş 194 / 2.806). Yeni testler (`testler/test_etiket_metin_okuma.py`, 128 test): altı yazım
  biçimi (TEXT, MTEXT, yön vektörlü MTEXT, yön vektörü + çelişen `rotation`, aynalı TEXT, aynalı
  MTEXT) aynı öneriyi verir; yüzlere dik etiket hiçbir yazımda oy vermez; ters yazılan etiket aynı
  oyu verir; duvarlar blok içinde çizilip blok aynalı yerleştirilir ve patlatılırsa öneri aynı
  kalır; planda uzantısı olmayan yön atlanır. 49 test eski okumada kalır. §60'ta bugünkü davranışı
  sabitleyen test yeni davranışa çevrildi.
- **Sınır:** gerçek paftada ölçülmedi. Etiketleri yön vektörlü MTEXT ya da aynalı metin olan
  paftalarda öneri `YETERSIZ`'den `ONERI`'ye (ya da `CELISKILI`'ye) dönebilir; kaç paftada döneceği
  bilinmiyor.

## §63 Perde aşaması: kalan dört karesel tarama (2026-12-10)

§60'ın üçüncü açık bulgusu. Dört arama da “olası eşleşmelerin üst kümesini dizinden al, değişmemiş
sınamayı her birine uygula” biçimine çevrildi; hiçbir tolerans, eşik ya da kural değişmedi.
Commit `f0e1560` (dal `gt/motor-dogrulama`, §64). Karşılaştırma tabanı §60 sonundaki dosyadır (üç
düzeltmeyi ve nokta ızgarasını içerir; SHA `810f84120012…`, `61fec7b` commit'indeki
`pafta/perde.py` ile bayt bayt aynı; özel kopyası `dogrulama/perde_20261210/perde_hiz2_oncesi.py`),
yeni `pafta/perde.py` SHA `e6c277cf59a3…`.

- **Açık yüzün eşi.** Kabul edilen eşin bir ucu, yüzün bir ucuna boyuna uç toleransı, enine bir
  eleman genişliği (uzak uçta ayrıca 0,25° kayma payı) kadar yakındır. Uçlar ızgarada tutulur;
  yüz başına iki ucun çevresindeki hücreler okunur. Yön kovası koşulu ve bütün sınamalar aynıdır.
- **Arada çizgi.** İki yüz arasında sayılan çizginin bir noktası, yüzün eksenine bir eleman
  genişliği artı kendi boyu × sin 0,25° kadar yakındır (kural çizginin ilk ucundaki enine konumu
  okur; uzaktan gelen çizgi için bu pay gerekir). Çizgiler boyları boyunca örneklenerek ızgaraya
  yazılır; ızgara ilk çift gerektiğinde kurulur. 4.096 örnekten uzun çizgi her çiftle sınanır.
- **Çift × etiket.** Destekleyen etiket duvara en çok dört kalınlık uzaktadır. Etiketler ızgarada
  tutulur; bulunanlar çizimdeki sıralarıyla sınanır (gerekçeye ilk destekleyen yazılır).
- **Ortak katman adayı.** Aynı sayılan iki sınırın sadeleştirilmiş köşelerinin sol alt köşesi de
  karşılaştırma toleransı kadar yakındır. Tutulan sınırlar bu köşenin x değerine göre sıralı
  listede aranır (ölçekten bağımsız); adaylar eklenme sırasıyla denenir, ilk eşleşen kazanır.
  Sadeleştirme her karşılaştırmada yeniden yapılmak yerine sınır başına bir kez yapılır. Karışık
  katmanlı LINE döngülerinin yineleme sınaması da aynı dizini kullanır.
- **Güvenli geri dönüş.** Sayılamayan değer (NaN, sonsuz), sıfır hücre ya da çok fazla hücre
  gerektiren arama tam taramaya düşer. Testler dizinleri bu yoldan kapatıp aynı çıktıyı ister.
- **Süre (sentetik, çıktı aynı):**

  | Çizim | Önce | Sonra |
  |---|---:|---:|
  | 1.000 etiketli duvar (dik) | 0,67 s | 0,04 s |
  | 4.000 etiketli duvar (dik) | 10,28 s | 0,21 s |
  | 4.000 etiketli duvar (rastgele açı) | 5,72 s | 0,22 s |
  | 1.000 kolon + 1.000 tarama (ortak katman) | 2,16 s | 0,09 s |
  | 4.000 kolon + 4.000 tarama (ortak katman) | 33,50 s | 0,39 s |

- **Eşitlik kanıtı (son dosyada):** sınırları zorlayan 60.000 çizgi kümesinde (genişlik, boy, açı
  ve uç hizası eşikleri; L köşesi; arada, sınırda ve uzaktan gelen çizgiler; 20 km'ye kadar
  uzun çizgi; 1e7'ye kadar koordinat; mm/cm/m) dönen çift listeleri aynı (yaklaşık 79.400 çift);
  15.000 karışık çizimde (her temsilde ortak katman sınırı, yinelenen sınır, blok, ayna, etiketli
  açık çift) bütün rapor alanları aynı (yaklaşık 75.500 aday, 15.600'ü çok kaynaklı; 13.600 çift);
  `tools/perde_audit.py` sekiz ailede 4.000/4.000 senaryoda tabanla aynı çıktı, yedi ailede
  beklenenle 3.500/3.500 uyum.
- **Test:** `testler/test_perde_arama_dizinleri.py` 27 test: dizin açık/kapalı eşitliği (480 çizgi
  kümesi, 150 karışık çizim), “aynı sayılan sınır dizinde her zaman bulunur” (1.500 sınır, altı
  sapma düzeyi), eklenme sırası, sayılamayan değerler, uzaktan gelen ve örnek sınırından uzun
  çizgiler, 80 m'lik yüz çifti, destekleyen etiketlerde ilk gelen. Perde testlerinin tamamı 336
  geçti. Tam pytest (çalışma ağacı) **2393 passed / 4 deselected (46,33 s)**.
- **Sınırlar:** yalnız sentetik; gerçek paftada perde aşamasının süre kazancı ölçülmedi. “Arada
  çizgi” kuralının çizginin ilk ucuna bakması (planda yüzler arasından geçip ilk ucu dışarıda
  kalan çok uzun çizgi engel sayılmaz) mevcut davranıştır, değiştirilmedi; testte sabitlendi.
- **Kayıt (özel):** `dogrulama/perde_20261210/` (`esitlik_hiz2.log`, `denetim_hiz2/`,
  `hiz2_sure.log`, `sha_hiz2.txt`, `sha_son.txt`, `perde_esitlik.py`, `perde_hiz2.py`,
  `etiket_eski_yeni.py`).

## §64 Commit ve push: perde düzeltmeleri, etiket okuma, arama dizinleri (2026-12-10)

Proje sahibinin talimatı: “şu an lokalde olup GitHub'da olmayan ve kesin doğru çalışıyor dediğin
yerler varsa push ve commit et.” Bu izin o günkü iş içindir; sonraki commit/push yine onay ister.

- **Ölçüt.** “Kesin” sayılanlar: çıktısı eski sürümle aynı kalan hızlandırmalar, motorun eşdeğer
  girdide zaten verdiği sonucu geri getiren kusur düzeltmeleri (dönmeye/yuvarlamaya bağlı kaçak,
  eksik ya da çift kayıt) ve dosya biçimine uygun okuma düzeltmeleri; hepsi testleri ve denetim
  aracıyla birlikte. Sayılmayanlar: yeni ya da değişen sezgi kuralları. Bu yüzden SCA-004 zincir
  kuralı (§61) ve SCA-002 çapraz temsil çelişkisi (§58) gönderilmedi: ikisi de sınıf/öneri kuralı
  değiştirir ve proje kuralı gereği önce gerçek paftada eski/yeni karşılaştırması ister. 2026-12-08/09
  dönemine ait öbür yerel değişiklikler bu oturumda ayrıştırılıp doğrulanmadığı için dokunulmadı.
- **Dal.** `docs/yayin_hazirlik_v0.2.1.md` v0.2.1 alan testi sürümüne yeni motor davranışı
  girmemesini ister (paketleme `pafta/` klasörünün tamamını alır). Bu yüzden commit'ler
  `test/v0.2.1-windows-field-test` dalına değil, aynı uçtan (`49fbb2c`) açılan yeni
  **`gt/motor-dogrulama`** dalına yapıldı. `main` ve alan testi dalı değişmedi; merge, PR, release yok.
  Çalışma kopyasının dalı değiştirilmedi (commit'ler ayrı bir temiz kopyada kuruldu).

  | Commit | İçerik | Bölüm | Temiz kopyada tam pytest |
  |---|---|---|---:|
  | `49fbb2c` | taban | – | 1667 passed |
  | `89618cd` | etiket metninin yer ve yönü (`geometri`, `perde_etiket`, `kiris_etiket`, test) | §62 | 1795 passed |
  | `61fec7b` | perde: üç kusur düzeltmesi, sınır ızgarası, denetim aracı, test | §60 | 1890 passed |
  | `f0e1560` | perde: dört arama dizini, test | §63 | 1917 passed |
  | `c112372` | teknik denetim §60, §62, §63 | – | 1917 passed |

  Her satırda 4 test seçim dışıdır (`gercek`). `61fec7b` içindeki `pafta/perde.py`, §63'ün
  eşitlik kanıtında taban alınan dosyayla bayt bayt aynıdır (SHA `810f84120012…`); `f0e1560`
  içindeki dosya kanıtların koşturulduğu son dosyadır (SHA `e6c277cf59a3…`). `61fec7b` ayrıca bu
  aşamanın isteğe bağlı iptal geri çağrısını taşır (`iptal_kontrol`, varsayılan `None`; depodaki
  çağıranlar vermez, davranış değişmez).
- **Push öncesi denetim.** Dalın eklediği 1.750 satırda ve dört commit iletisinde: gerçek pafta
  eşleme adı 0, özel çizim/arşiv dosya adı 0, kişisel yol 0, e-posta 0, parsel/adres bilgisi 0;
  izlenen özel klasör dosyası 0; iş akışı dosyası değişmedi. Commit kimliği önceki commit'lerle
  aynıdır.
- **CI.** GitHub Actions `testler` koşusu `c112372` için dört işte geçti: Ubuntu Python 3.11 ve
  3.14, macOS 3.14, Windows 3.14.
- **Çalışma kopyasıyla ilişki.** Çalışma kopyası `test/v0.2.1-windows-field-test` dalında kaldığı
  için gönderilen sekiz kod/test/araç dosyası orada hâlâ “değişmiş” ya da “izlenmeyen” görünür;
  içerikleri dal ucuyla bayt bayt aynıdır. Alan testi dalına yeniden commit edilmemelidir. Bu
  belgenin daldaki sürümü yalnız §60, §62 ve §63'ü içerir; çalışma kopyasındaki sürüm üst kümedir.
- **Kanıt düzeyi.** Gönderilenlerin tamamı sentetik çizimlerde doğrulandı. Gerçek paftalarda §60
  yeni `LINE_PAIR` kaydı üretebilir ve rapor içeriğini değiştirir, §62 katman önerisini
  değiştirebilir, §63 çıktı değiştirmez; hiçbiri ölçülmedi. `main` öncesi tam doğrulama kuralı
  (128 pafta karşılaştırması dahil) bu dal için de geçerlidir.

## §65 Kiriş genişlik sınırında sayısal pay: tasarım (2026-12-10 gece; sonradan uygulandı ve ölçüldü, bkz. §66)

Proje sahibi tam 10 ve 80 cm'deki kayan nokta sorununun incelenmesini ve güvenli bir pay ile sınır
regresyonlarını istedi. Bu oturumda hiçbir komut çalıştırılamadığı için (etkileşimsiz oturum,
yalnız okuma/yazma) kod ve test yazılmadı; aşağıdaki yalnız kod okumasına dayalı tasarımdır.

- **Hatanın büyüklüğü.** Genişlik, iki çizginin koordinat farklarından (döndürülmüş çizimde bir de
  birim yön vektörüyle iç çarpımdan) hesaplanır. Koordinatların büyüklüğü M ise her çıkarma ve
  çarpma en çok yarım `ulp` hata ekler; birkaç işlemden sonra hesaplanan genişlik gerçek değerden
  en çok birkaç `ulp(M)` sapar (`ulp(M) ≈ 2,2e-16 × M`). M = 1e5 için yaklaşık 1e-11, M = 1e7 için
  yaklaşık 1e-9 ham birim. §61'de ölçülen kaçaklar (tam 10 cm 303/400, tam 80 cm 331/400;
  10,000001 ve 79,999999'da 400/400) bu büyüklükle uyumludur: sapma 1e-6'nın çok altındadır.
- **Önerilen pay.** `pay = max(16 × ulp(M), 1e-9 × sınır)`; M, karşılaştırılan iki çizginin uç
  koordinatlarının en büyük mutlak değeri. Karşılaştırma `min − pay ≤ genişlik ≤ max + pay` olur.
  Bu pay çizim hassasiyetinin (CAD'de en az 1e-6 ham birim) ve motorun mevcut köşe yuvarlama
  payının (2e-4) çok altındadır: 9,99 ya da 80,01 cm çizilmiş bir çifti kabul ettirmez, yalnız
  tam sınırda çizilmiş çiftin yuvarlamayla düşmesini önler. SCA-002'deki 12:1 sınırıyla aynı
  yaklaşımdır (§55).
- **Kapsam.** Aynı iki sınır `pafta/kiris.py` içinde on ikiden fazla yerde paysız karşılaştırılır
  (satır 294, 589, 674, 708–709, 1001, 1077, 1125–1127, 1185, 1481, 5596, 5959, 5972) ve
  `pafta/perde.py` açık çizgi çiftinde de kullanılır. Düzeltme tek yardımcı fonksiyonla hepsinde
  aynı yapılmalıdır; yalnız birini değiştirmek aşamalar arasında tutarsızlık üretir.
- **Risk (gerçek pafta).** Sınırdaki çift artık her zaman kurulacağı için tam 10 cm'lik nervür
  boşlukları kararlı biçimde aday olur. P001'de KB11 notu tam bu durumdur (nervür boşluğu 10 cm =
  `kiris_en_min`): bugün yuvarlamaya göre kurulan ya da kaçan çiftler değişir. Bu yüzden değişiklik
  sentetik sınır regresyonlarına ek olarak gerçek paftada eski/yeni kiriş aday karşılaştırması ister;
  ondan önce sürüme alınmaz.
- **Yazılacak regresyonlar.** Tam 10,0 ve 80,0 genişlikte tek çift: 0–360° arası açılar, 0 / 1e3 /
  1e5 / 1e7 öteleme, mm/cm/m, 0,1 basamaklı koordinatlar → her zaman çift; `sınır ∓ 1e-6` dışarıda
  kalan (9,999999 ve 80,000001) → hiçbir zaman çift; payın iki yanında kararlılık; perde açık çizgi
  çiftinde aynı sınırlar; `tools/parallel_beam_audit.py` içindeki `min_width_field` ölçüm ailesinin
  kural ailesine alınması.

## §66 v0.2.2-beta.1 aday sürümü: gerçek pafta ölçümleri ve sürüm kararları (2026-12-10)

Etkileşimli oturumda gece talimatı sürdürüldü. Bütün gerçek pafta koşuları yerelde, salt okunur,
tek tek ve kaynak SHA-256 önce/sonra karşılaştırmasıyla yapıldı; hiçbir kaynak dosya değişmedi.
Pafta adları ve aday dökümleri özel `dogrulama/rc_20261210/` klasöründedir.

**1. SCA-004 zincir kuralı (§61), 128 pafta, kural çağrısı düzeyinde eski/yeni.** Her paftada analiz
bir kez koştu; tekrarlı çizgi kuralının her çağrısı eski fonksiyonla da yanıtlandı. Toplam 16.146
çağrı: 16.143'ünde iki kural aynı (“tekrarlı alan değil”). Fark yalnız G01'de, 3 aday: eski kural
“tekrarlı dar paralel çizgi alanı” (belirsiz) diyordu, zincir kuralı demiyor ve üçü de güvenilir
kalıyor. Üçü 40–50 cm boyunda kısa çiftlerdir; kaynak alanında 8 çizgi konumu ve üç kez yinelenen
80,0002 ham birimlik aralık vardır. Kısa parçaların güvenilir kirişe dönmesi doğru olduğu
gösterilmeden istenen yön değildir. **Karar: SCA-004 sürüme alınmadı.** Gerçek paftada
güvenilir → belirsiz yönünde tek bir değişiklik de görülmedi; yani §59'daki sentetik bulgunun
(300 cm aralıklı dört kiriş) gerçek paftada karşılığı bu 128 paftada yoktur.

**2. SCA-002 çapraz temsil (§58), 128 pafta, öneri düzeyinde eski/yeni.** §58 öncesi ve sonrası
`etiket_olcek.py` aynı belgede art arda koşturuldu: durum, ölçek, katman, eşleşme sayısı ve rakip
listesi 128/128 aynı (79 `ONERI`, 47 `YETERSIZ`, 2 `CELISKILI`). §58 tek başına gerçek paftada
etkisizdir.

**3. Aday motorun tam koşusu (v25) ve etiket ölçeği değişikliklerinin geri çekilmesi.** Aday dalın
ilk bileşimi (SCA-001/002 + §58 dahil) 128 paftada koşturulup son kayıtla (v24) karşılaştırıldı:
116 pafta aynı, **11 paftada önceden verilen etiket ölçeği önerisi yok**. Aynı belgede commit
edilmiş ve aday `etiket_olcek.py` karşılaştırıldı: 10 paftada `ONERI` → `YETERSIZ` (örnek: eşleşme
19 → 7, 31 → 6; bir paftada 548 → 14), 1 paftada `ONERI` → `CELISKILI` (184 eşleşmeli öneri, aynı
katmanda başka ölçekte 7 konum yüzünden durdu). §37'de öngörülen “11 pafta riski” budur ve
SCA-001/002 değişikliklerinden gelir (§58'den değil, bkz. madde 2). Güvenli yöndedir (öneri
vermemek), ama kullanıcının doğruladığı önerileri kaldırır ve nedeni incelenmemiştir. **Karar:
`pafta/etiket_olcek.py` değişikliklerinin tamamı (SCA-001, SCA-002, §58), testleri ve denetim
araçlarıyla birlikte sürüme alınmadı;** sürümde bu dosya commit edilmiş hâliyle kalır.

**4. 10/80 cm sınır payı (§65) uygulandı.** `pafta.geometri.genislik_sinirlari` iki sınırı
`max(16 × ulp(M), 1e-9 × sınır)` kadar genişletir (80 cm'de 0,8 nanometre); `pafta/kiris.py`
içindeki on dört karşılaştırma ve `pafta/perde.py` açık çizgi çifti genişlik sınaması bu yardımcıyı
kullanır. Hücre boyları, arama yarıçapları ve öbür eşikler aynıdır. Regresyon
`testler/test_kiris_genislik_siniri.py` (199): tam 10 ve 80, yedi açı, 3e6'ya kadar dört konum ve
üç birimde her zaman çift; 9,999999 ve 80,000001 hiçbir zaman çift değil; bir koruma testi paysız
karşılaştırmanın gürültüye bağlı olduğunu gösterir. §65'te öngörülen nervür boşluğu riski gerçek
paftada görülmedi (madde 5).

**5. Son aday motorun tam koşusu (v26) ve kalan iki farkın açıklaması.** Son bileşim (perde §60,
§62, §63; birim ön elemesi; iptal aktarımı; SCA-003; sınır payı; `etiket_olcek.py` commit edilmiş
hâliyle) 128 paftada koşturuldu. v24 ile karşılaştırma: **127 pafta özetinin 125'i aynı**; iki
paftada yalnız kiriş sayıları değişti. İkisi paysız motorla da aynı çıktı (pay etkisiz) ve SCA-003
öncesi kiriş koduyla v24 değerlerine döndü; yani fark SCA-003'tendir. Aday aday döküm:
- G04: güvenilir 536 → 534, belirsiz 199 → 205. İki yerde 270 birim boyunda, 30 genişliğinde
  kirişin bir sınırı 0,1 birim arayla iki kez çizilmiş. Eski kod bu iki çizgiyi uzunluğa iki kez
  bölme hatasıyla tek ray sayıp kirişi güvenilir kuruyordu; şimdi sınır çifti tek değildir ve üç
  çizgi belirsiz raporlanır. Kiriş kaybolmaz, belirsize iner.
- P105: belirsiz 2831 → 2834. Üç yerde, aralarında 2,4 ve 14,5 birim yanal kayma olan iki parça
  eski kodda tek çizgi sayılıyordu; şimdi ayrı iki belirsiz çizgidir. Hepsi önce de belirsizdi.
Değişiklikler düzeltmenin doğrudan sonucudur ve temkinli yöndedir; hiçbir aday güvenilire
yükselmedi, hiçbir aday silinmedi. Toplam güvenilir/belirsiz kiriş 11.163/19.234 → 11.161/19.243;
yol dağılımı aynı (otomatik 2, etiket onaylı 91, geometrik aday birimiyle 7, birim kapısında
durdu 28). Toplam süre 1.154 s → 1.059 s (aynı makine, farklı gün; karşılaştırmalı ölçüm değildir).

**Kanıt düzeyi.** Bunlar tutarlılık ölçümüdür: yeni motor önceki kayıtla aynı kararı veriyor mu.
İnsan işaretlemesi (GT) içermez ve doğruluk yüzdesi değildir.

**Sürüm bileşimi.** `release-candidate/v0.2.2-beta.1` = `gt/motor-dogrulama` (`c112372`) + birim ön
elemesi ve iptal aktarımı + arayüz iptal/tema + SCA-003 + küçük pencere yerleşimi + sürüm araçları
+ sınır payı + belgeler. Sürüm dışı bırakılan iki iş ayrı deney dalında tutulur; yerel kopyaları
çalışma ağacında ve `dogrulama/` altındadır.

**Küçük pencere (arayüz).** 900 mantıksal pikselin altında iki yan panel tek sekmeli sütunu
paylaşır: 700×500'de çizim alanı 145 → 384 piksel. Pencere genişleyince ve yerleşim kaydedilmeden
önce geri alınır; kullanıcının kendi yerleşimine dokunulmaz. Yalnız ekransız Qt testiyle doğrulandı.

## §67 Etiket ölçeği: ikinci ölçek kurallarının gerçek paftadaki kök nedeni ve yeni kural (2026-12-10; DENEY DALINDA, sürümde değil)

**Soru.** §66 madde 3: SCA-001/002 değişiklikleri 127 paftanın 11'inde önceden verilen ölçek önerisini neden kaldırıyor?

**Bulgu.** Kod hatası yok; kuralların dayandığı varsayım gerçek paftada tutmuyor. İki kural (“standart dışı ölçekte beş bağımsız gözlem öneriyi durdurur” ve “beş konumda desteklenen ikinci standart ölçek, çoğunluğa bakılmadan çelişkidir”) ikinci ölçeği belirsizlik sayar. Etkilenen paftalardan sekizi şekil şekil izlendi; “ikinci ölçek” kanıtının kaynakları:
- **Büyütülmüş detaylar.** İki paftada şekil etiketin tam iki katı (120×60 şekil, 60/30 etiket; 548 konumlu öneri 8 detay yüzünden durdu), bir paftada 1,5 katı (179 konuma karşı 7).
- **Komşunun etiketi.** 80/40 kolonun yanındaki 60/30 etiketi en-boy oranı aynı (2:1) olduğu için kolona bağlanıyor. Eşleşme “oranı tutan en yakın etiket”i seçer; şeklin kendi etiketinin de yakında olup olmadığına bakılmıyordu.
- **Dev kapalı şekiller.** 3000×2073'lük çerçeve, 3–5 kenar boyu uzaktaki 220/150 etiketiyle eşleşti: arama yarıçapı şekil boyunun 8 katıdır.
- **Tek etiket, çok şekil.** Bir 260/240 etiketi iç içe yedi çerçeveye bağlanıp yedi gözlem sayıldı.
- **Kapı/pencere etiketleri.** Cam, sıva ve tefriş katmanlarındaki kapalı şekiller `P9 90/80`, `K2 130/210` gibi etiketlerle eşleşti; etiket süzgeci yalnız dört harf ve üstü sözcükleri eler.

Sentetik aileler (§51–§58) ikinci grubu her zaman bağımsız bir plan olarak üretiyordu; bu beş örüntünün hiçbiri onlarda yoktu. 500/500 ve 30.000/30.000 sonuçları bu yüzden gerçek paftadaki davranışı öngörmedi.

**Yeni kural (proje sahibinin onayıyla, deney dalında).**
- İkinci grup öneriyi yalnız `MIN_ESLESME` (5) konumda VE önerilen ölçeğin konum sayısının dörtte biri (`_RAKIP_ORANI = 0,25`) kadar destek bulursa durdurur. Daha küçük grup öneriyle birlikte `rakip` alanında bildirilir. Öneri zaten kullanıcı onayı ister; bilgi kaybolmaz.
- İkinci ölçek kanıtı sayılmayanlar: kendi etiketi önerilen ölçeğe uyan şekil; önerilen şekillerin taşıdığı kesit ölçüsünün büyütülmüş detayı; standart dışı ölçek sınamasında ayrıca önerilen ölçekte kesit olamayacak kadar büyük şekil, önerilen ölçekte hiç eşleşme vermeyen katmandaki şekil ve aynı etiketin yinelenen okumaları.
- Dörtte bir eşiği veriyle ayarlanmadı: ölçülen gruplar ya çok küçüktü (%1–%4) ya da aşağıdaki tek paftadaki gibi eşiğin üstünde kaldı.

**Ölçüm (128 pafta, salt okunur, yayımlanan modüle karşı).** Durum, ölçek ve kolon katmanı 127 paftada aynı (91 `ONERI`, 36 `YETERSIZ`). Bir paftada (G16) öneri hâlâ kalkıyor: plan eşleşmesi de veren genel katmanlardaki altı pencere etiketi, on yedi konuma karşı (%35). Üç paftada öneri notla geliyor (8, 7 ve 7+8 konumluk ikinci gruplar). Kaynak dosya değişmedi. Bu bir tutarlılık ölçümüdür; önerilen ölçeğin doğruluğu ayrıca ölçülmedi.

**Sentetik.** `testler/test_etiket_olcek_gercek_oruntuler.py` beş örüntüyü ve kalan güvenlik durdurmasını sabitler (beşi önceki kuralda başarısız, yeni kuralda geçer). Eski “çoğunluğa bakmadan dur” testleri yeni eşiğe göre güncellendi: 5'e karşı 20'ye kadar `CELISKILI`, 21 ve üstünde notlu `ONERI`. Deney dalında tam pytest 2622 passed / 4 deselected.

**Bilinen bedeller ve açıklar.**
- Planın azınlıkta kaldığı paftada (detay konumları planın dört katından fazla) yanlış ölçek notla birlikte önerilir; kullanıcı reddetmek zorundadır. Yayımlanan modül aynı durumda notsuz önerir.
- Önerilen ölçekte eşleşmesi olmayan bir katmandaki standart dışı grup artık görülmez (kayıtlı bir sentetik seed bu yüzden `YETERSIZ` → `ONERI` oldu).
- Arayüz `rakip` notunu henüz göstermiyor; 500/30k denetim araçları yeni kuralla koşturulmadı; G16 için ek kural yazılmadı (aynı metnin altı kez yinelenmesi tür etiketi işaretidir, ama kodsuz kesit etiketlerini de eler).

**SCA-004 (§61), G01'deki üç aday.** Üçü de `BEAM3` katmanında, 80 birim arayla çizilmiş 40–50 birim boyunda iki düşey çizgidir; kolon yazılarının 32–34 birim doğusunda, çevrelerinde donatı yazıları ve kot bulunur. Görünüş kolon detayıdır. Eski kural belirsize indiriyordu, zincir kuralı güvenilir bırakıyor. Proje sahibinin gözle doğrulaması bekleniyor.

## §68 Etiket ölçeği risk denetimi: üç motorun karşılaştırması (2026-12-10 akşam; yerel, sürümde değişiklik yok)

**Amaç.** §67'deki yeni deney kuralının güvenlik bedelini ölçmek. Ölçüt proje sahibinindir: yanlış ölçek önermek, öneri vermemekten daha ciddi bir hatadır; daha çok paftada öneri üretmek için güvenlik eşiği gevşetilmez; paftaya özel kural yazılmaz.

**Karşılaştırılan motorlar.** Yayımlanan (`v0.2.2-beta.1`, `pafta/etiket_olcek.py` @ `c112372`), önceki deney (SCA-001/002/§58, `4944ff2`), yeni deney (§67, `1c62cbd`). Üçü de aynı çizimlerde, ürün işlevi `etiket_olcek_onerisi` ile çağrıldı. Hepsi sentetiktir; gerçek pafta doğruluğu değildir.

**Sınıflar.** *Doğru*: beklenen ölçek önerildi. *Yanlış*: beklenenden başka ölçek önerildi ya da durması gereken yerde plan dışı ölçek önerildi. *Plan ölçeği (oracle: dur)*: üretici durmayı bekliyor, motor planın ölçeğini önerdi. *Çelişkili* / *yetersiz*: öneri yok.

### Kayıtlı aileler (`tools.mixed_scale_audit`)

| Aile | Motor | Doğru | Yanlış | Plan ölçeği (oracle: dur) | Çelişkili | Yetersiz |
|---|---|---:|---:|---:|---:|---:|
| 500 (seed 0–499), döndürülmüş | yayımlanan | 0 | 0 | 0 | 0 | 500 |
| | önceki deney | 265 | 0 | 0 | 174 | 61 |
| | yeni deney | 265 | 15 | 0 | 174 | 46 |
| 500, eksene paralel | yayımlanan | 265 | 15 | 174 | 0 | 46 |
| | önceki deney | 265 | 0 | 0 | 174 | 61 |
| | yeni deney | 265 | 15 | 0 | 174 | 46 |
| 30.000 (seed 300000–329999), döndürülmüş | yayımlanan | 0 | 10 | 0 | 0 | 29.990 |
| | önceki deney | 7.830 | 0 | 0 | 2.323 | 19.847 |
| | yeni deney | 7.830 | 3.529 | 3.127 | 1.756 | 13.758 |
| 30.000, eksene paralel | yayımlanan | 7.811 | 4.361 | 4.110 | 807 | 12.911 |
| | önceki deney | 7.830 | 0 | 0 | 2.323 | 19.847 |
| | yeni deney | 7.830 | 3.530 | 3.121 | 1.756 | 13.763 |

`tools.scale_audit` (450 durum, döndürülmüş): yayımlanan 450 yetersiz; önceki deney 306 doğru / 144 çelişkili; yeni deney 306 doğru / 72 çelişkili / 72 öneri (beş konumluk grubun yanında 30 ve 100 konumluk ikinci grup; üretici burada durmayı bekler).

Yayımlanan motorun döndürülmüş ailelerde hep “yetersiz” demesinin nedeni ölçüldü: döndürülmüş kapalı şekli etiketle eşleştirmez (0° açıda 12/12 eşleşme, 0,3 rad açıda 0). Bu aileler her şekli rastgele döndürür; yayımlanan motor bu yüzden ayrıca eksene paralel hâlde koşturuldu (üretici aynı, yalnız açı 0).

### Yeni kuralın altı gevşetmesi tek tek (30.000, döndürülmüş)

| Açık olan tek gevşetme | Yanlış |
|---|---:|
| Önerilen ölçekte eşleşmesi olmayan katman sayılmaz | 2.664 |
| Önerilen ölçekte kesit olamayacak kadar büyük şekil sayılmaz | 1.183 |
| Dörtte bir eşiği | 1.106 |
| Büyütülmüş detay sayılmaz | 415 |
| Kendi etiketi önerilen ölçeğe uyan şekil sayılmaz | 0 |
| Tek etiketin yinelenen okuması tek gözlemdir | 0 |
| Hiçbiri (= önceki deney) | 0 |

Son ikisinin 0 vermesi ailenin onları sınamamasındandır; aşağıdaki hedefli ailelerde ikisi de yanlış ölçek üretir.

### Hedefli risk aileleri (her biri 1.000 çizim, eksene paralel; `dogrulama/rc_20261210/etiket_risk/risk.py`)

| Aile | Beklenen | Yayımlanan | Önceki deney | Yeni deney |
|---|---|---|---|---|
| Detaylar plandan çok (1,5–8 kat, iki standart ölçek) | plan ölçeği ya da dur | 645 yanlış, 355 çelişkili | 1.000 çelişkili | 311 yanlış, 689 çelişkili |
| İkinci bağımsız plan, birincinin %10–%100'ü | dur | 702 öneri, 298 çelişkili | 1.000 çelişkili | 383 öneri (hepsi notlu), 617 çelişkili |
| Plan standart dışı ölçekte ve kendi katmanında, detay standart | dur | 1.000 yanlış | 1.000 yetersiz | 1.000 yanlış |
| Plan + pencere etiketleri | plan ölçeği | 1.000 doğru | 523 doğru, 477 yetersiz | 818 doğru, 182 yetersiz |
| Yalnız pencere etiketleri (yapısal plan yok) | dur | 476 yanlış | 476 yanlış | 476 yanlış |
| Kolonları ortak tip etiketi paylaşan plan + tek tek etiketli detay | plan ölçeği ya da dur | 295 doğru, 476 yanlış | 524 çelişkili, 476 yetersiz | 18 doğru, 476 yanlış |
| İkinci (standart) ölçekli kolonların yanında plan ölçeğine uyan etiket | dur | 708 öneri | 1.000 çelişkili | 151 öneri |
| Aynısı, ikinci grup standart dışı ölçekte | dur | 1.000 yanlış | 1.000 yetersiz | 958 yanlış |

Araştırılan beş risk için okuma:
1. **Detay çoğunluğu.** Dörtte bir eşiği çoğunluğa güvenir; detay konumları planın dört katını geçtiğinde yeni kural detay ölçeğini (notla) önerir. Not, yanlış öneriyi doğru yapmaz.
2. **%25 eşiği.** Eşik hiçbir veriyle doğrulanmadı. İki bağımsız plan arasında “küçük olan detaydır” varsayımı tutmaz; eşiğin altındaki her oranda öneri çıkar.
3. **Eşleşmesi olmayan katman.** Standart dışı ölçekte çizilmiş gerçek plan başka katmandaysa tamamen görünmez olur; 1.000/1.000 yanlış. Katman süzgeci en riskli gevşetmedir.
4. **Kapı/pencere etiketleri.** Planın yanında yanlış ölçeğe yol açmadı; bedeli öneri kaybıdır. Ama yalnız pencere etiketli çizimde üç motor da pencere katmanını kolon katmanı diye önerir (şekil etiketle tam ölçüde çakışırsa). Etiket süzgeci eleman kodunu sınamıyor.
5. **Tek etiket, çok şekil.** Tekilleştirme, kolonları ortak tip etiketi paylaşan gerçek planı tek gözleme indirir ve vetoyu kaldırır: 476/1.000 yanlış.

**Sonuç.**
- Yeni deney kuralı (`1c62cbd`) proje sahibinin ölçütünü geçmez ve bu hâliyle sürüme aday değildir. Deney dalı korunur; kural geri alınmadı, yalnız bu ölçümle “reddedildi” diye işaretlendi.
- Önceki deney kuralı (`4944ff2`) ölçülen bütün sentetik ailelerde yanlış ölçek önermedi (pencere ailesi hariç, o üç motorda ortaktır). Bedeli gerçek paftada ölçüldü: 127 paftanın 11'inde önceden verilen öneri kalkar; kullanıcı ölçeği elle verir.
- Yayımlanan motor ikinci ölçeği sınamaz ve döndürülmüş kolonu okumaz. 128 gerçek paftada yanlış ölçek önerdiği bir durum ölçülmedi (GT yok); sentetik karışık ölçekli düzenlerde çoğunluğu önerir. Sürüm notlarına bilinen sınır olarak eklenmelidir.
- Hangi kuralın sürüme aday olacağı proje sahibinin kararıdır.

**Görsel inceleme (özel, depo dışı).** `~/Desktop/SCA-Geometri-Dogrulama/` altında 11 görüntü; çizim `dogrulama/rc_20261210/gorsellestir.py` ile salt okunur üretildi, kaynak SHA-256 önce/sonra aynı.
- G01 (SCA-004, §61): üç aday `(30/60)` yazılı kiriş açılımlarında, `S106`/`SZ06` yazılarının yanındaki kısa düşey çizgi çiftleridir; çevrede etriye ve boyuna donatı yazıları, ölçü zincirleri ve `+3.65` kotu var, yanında kesit detayı (`G-G KESITI`). Kat planı kirişi görünümü yoktur.
- G16 (§67): ikinci ölçek grubunu oluşturan `P9 90/80` etiketli şekiller, `ÖN GÖRÜNÜŞ ÖLÇEK : 1/50` ve `ARKA GÖRÜNÜŞ` başlıklı mimari görünüşlerde bodrum katı pencereleridir.

## §69 Ölçek adayı: kimlik şartı, döndürülmüş kolon, öneri kaybı ve bölge karışmasının kök nedeni (2026-12-10 gece; deney dalında, sürümde değil)

**Karar (proje sahibi).** Sürüm adayı önceki deney kuralıdır (§68). Yanlış ölçek önermektense elle ölçek istenir. §67 kuralı deney dalında geri alındı (`5e9a707`).

**1. Kapı/pencere etiketleri.** Öneri için önerilen ölçekte en az `MIN_ESLESME` ayrı eleman kimliği aranır (`35edc2a`). Kimlik, etiketin ölçü dışındaki kod parçalarıdır (`P9`, `S12`); kodsuz ölçü konumuyla sayılır. Gerekçe: aynı kodlu etiketin her açıklıkta yinelenmesi tek bir tip beyanıdır, bağımsız kanıt değildir; bir planın kolonları ayrı kod taşır, aynı planın katlar boyunca yinelenmesi kimlik sayısını azaltmaz. Kural yalnız öneriyi geri çeker; çelişki ve veto sayımı konumla kalır (§68'deki güvensiz “tekilleştirme” veto tarafındaydı).

| Ölçüm | Önce | Sonra |
|---|---|---|
| Yalnız pencere etiketi (1.000) | 476 yanlış | 0 yanlış, 1.000 yetersiz |
| Diğer on risk ailesi | 0 yanlış | aynı |
| 450 / 500 / 30.000 denetimleri | 0 yanlış | sınıf sınıf aynı |
| 128 gerçek pafta (salt okunur) | — | hiçbir paftada değişiklik yok |

Açık kalan: her açıklığın ayrı tip kodu ve tam ölçüsü olan düzen (1.000/1.000). Önerilen ölçek orada doğrudur, yanlış olan kolon katmanıdır; etiket ve dikdörtgenden ayırt edilemez, bölge türü bilgisi gerekir (madde 4).

**2. Döndürülmüş kolon.** Aday kural kenar uzunluklarından okur; 0–333° arası dokuz açı, üç birim, pline ve hatch için aynı öneri testte sabit (`testler/test_etiket_olcek_kimlik_ve_aci.py`). Yayımlanan beta okumaz; belgelere bilinen sınır olarak yazıldı.

**3. Gerçek paftada öneri kaybı.** Aday, 128 kaydın 12'sinde yayımlanan kuralın önerisini vermez (10 yetersiz, 2 çelişkili). Güvenlik eşiği gevşetilmeden azaltma arandı. Ölçülen tek aday bir eşleşme kısıtıdır: etiket yazısı, adlandırdığı şekilden 40 kat küçük olamaz. Gerçek paftalarda önerilen ölçekteki 9.731 eşleşmede şekil boyu / yazı yüksekliği en çok 25,1 (ortanca 5,6); standart dışı ölçek kanıtlarının çoğu 40'ın üstündedir (pafta çerçevesi, oda sınırı). Kısıt bir paftayı (G12) aynı ölçek ve katmanla geri kazandırır, başka pafta değişmez. Ancak kurulan karşı örnekte (etiketi kolonun 1/60'ı boyunda yazılmış standart dışı ölçekli plan + standart detay) 1.000/1.000 yanlış ölçek verir. Kâğıtta okunamayacak yazı gerçekçi değildir, ama ölçüt gereği adaya alınmadı; karar proje sahibinindir.

**4. Görünüş, kesit ve detayın kat planıyla karışması: kök nedenler (128 pafta, salt okunur).**

| Ölçüm | Değer |
|---|---:|
| Başlığı bulunamayan pafta | 13 |
| Bölge bulucunun hiç bölge önermediği pafta | 49 |
| Tek bölge / birden çok bölge | 43 / 36 |
| Başlık türleri: detay / kesit / kalıp planı / donatı / aplikasyon | 1.251 / 908 / 249 / 156 / 83 |
| Önerilen ölçekteki konumlar: kalıp başlığı altında | 3.717 |
| … kesit / aplikasyon / detay / tablo / görünüş başlığı altında | 841 / 335 / 263 / 135 / 46 |

- Ölçek kanıtı (`pafta/etiket_olcek.py`) bölge kullanmaz; model uzayının tamamındaki etiket–şekil eşleşmelerini tek havuzda sayar. Görünüşteki pencere (G16) ve kiriş açılımındaki kolon kütüğü (G01, §61) bu yüzden plan düzeyindeki kararlara girer.
- Bölge bulucu (`pafta/plan_bolge.py`) yalnız başlığa dayanır ve kolon katmanı ister; başlıksız ya da tür sözcüğü taşımayan paftada bölge yoktur.
- Şekil “altındaki, yatayda en yakın başlığa” atanır; uzaklık sınırı ve çizim sınırı yoktur. Bir paftada onlarca kesit/detay başlığı varken plan kolonlarının bir kısmı planın altına yerleştirilmiş kesit başlığına düşer; 841 konumun ne kadarının gerçekten kesitte olduğu bu atamayla ayırt edilemez.
- Tür sözlüğü ikilidir. Kolon aplikasyon planı (kolon etiketlerinin asıl kaynağı) “diğer” sınıfındadır; “KAT PLANI” mimari planı da kalıp planı sayar.

Önerilen yön (başlanmadı; mimari iştir, proje sahibinin onayıyla): başlıktan bağımsız, nesne kutuları arasındaki boşluğa dayalı çizim kümeleme; her kümeye kendi içindeki başlıkla tür; ölçek kanıtının küme başına toplanması; kullanıcıya küme düzeyinde öneri. Doğrulama için kümelerin elle işaretlendiği küçük bir referans seti gerekir.

**5. Bellek (madde 6; sentetik örnek plan, tek süreçte 8 analiz).** Python belleği 147,9 MB'de, canlı nesne sayısı 181.934–181.937'de sabit: analizler arasında sızıntı ölçülmedi. Kalıcı belleğin ~145 MB'si ezdxf'in yazı ölçümü için yüklediği yazı tipi tablolarıdır (fontTools; çağıranlar `kat.py::_tum_cizim_bolgesi` → `bbox.extents` ve `kiris.py::_text_yolu_wcs` → `text2path`). Yazı kutuları kiriş kararlarına girdiğinden değiştirilmedi. RSS 3. turda 319 → 393 MB'ye çıkıp sabitlendi (ayırıcı tutması). Büyük gerçek paftada art arda analiz bu turda ölçülmedi.

**6. Karmaşık CAD geometrisi, ilk ölçüm (madde 7; sentetik örnek plan, yayımlanan motor).** `ornek_pafta/demo/demo_TR.dxf` (bilinen cevap 18 kolon / 2 perde / 31 kiriş) on iki biçimde yeniden yerleştirilip tam analizden geçirildi: yerinde 30° ve 90° döndürme, aynalama, 1e7 birim öteleme; tek blok (dönüşümsüz, 30°, aynalı); iki kat iç içe blok; iç içe + 45° + öteleme; eşit olmayan ölçekli blok (1 × 1,5); iki kat büyütülmüş blok. On iki durumun hepsinde sayılar 18 / 2 / 31, belirsiz 0.
- Bulgu: blok iki kat büyütülünce kolon 80 × 80 ölçülür, planın kendi yazısı 40/40 der; eşit olmayan ölçekte 40 × 60 ölçülür. Birim yine otomatik “cm” seçilir ve yazılı kesit ölçüsü ile ölçülen geometri arasındaki sistematik fark için bulgu üretilmez (`BOLGE_KATMAN_CAKISMASI`, eşit olmayan ölçekte `BOLGE_DISLANAN` dışında). Öneri (yalnız uyarı, karar değiştirmez): otomatik birim seçildiğinde etiketlerden okunan ölçek onunla çelişiyorsa kullanıcıya bildirilsin.
- Bu turda ölçülmeyenler: XCLIP, dinamik blok, OCS/extrusion'lı nesneler, HATCH sınır türleri, UCS'li metin.

## §70 Başlıktan bağımsız çizim kümeleme ve küme başına ölçek kanıtı (2026-12-11; deney dalında, karar akışına bağlı değil)

**Amaç.** §69 madde 4'teki kök nedenler: ölçek kanıtı bütün model uzayından toplanıyor, bölge bulucu yalnız başlığa dayanıyor. Proje sahibinin talimatıyla öncelik bu işe verildi. Koşul: yanlış ölçek riskini artıran hiçbir değişiklik kabul edilmez; 40 katlık okunabilirlik kısıtı adaya alınmadı.

**Yöntem (`pafta/cizim_kume.py`, deney dalı `6872b55`).**
1. Her nesne kare hücrelere işlenir. Hücre kenarı ortanca yazı yüksekliğinin altı katıdır: yazı kâğıtta okunmak için yazıldığından hücre çizim biriminden bağımsız olarak çizim ölçeğini izler (3 mm yazı için yaklaşık 2 cm kâğıt).
2. Birbirine değen hücreler (8 komşuluk) tek bileşendir; iki çizim, aralarında en az bir hücre genişliğinde boş bant varsa ayrıdır.
3. 30 hücreden uzun düz parçalar çizimleri birleştirmez (pafta kenarı, pano bölmesi, zemin çizgisi, aks çizgisi bir çizimden ötekine uzanır).
4. İçinde iki ya da daha çok çizim tutan boş çerçeve pafta çerçevesidir, çizim değildir; yalnız küçük işaret tutan çerçeve çizimdir.
5. Birkaç hücrelik parçalar (başlık, işaret) bitişik çizime katılır.
6. Kümenin içine düşen başlıklar türünü verir (`KALIP`, `DIGER`, `KARISIK`, başlıksız).

`pafta/etiket_olcek.py::kume_olcek_onerileri` her kümeyi, değişmemiş ölçek kuralıyla, yalnız o kümeye düşen etiket ve şekillerle değerlendirir. Tüm çizim kararı (`etiket_olcek_onerisi`) aynıdır; refaktör sonrası tam pytest ve 30.000 denetimi sınıf sınıf aynı kaldı.

**Denenip reddedilen.** “Beyaz alanı tek başına geçen çizgi köprüdür” kuralı: çift çizgili bölmeler kuralı aşar, planlar parçalanır (500 sentetik paftada 1.203 bölünme, bölmeli düzende 700'ün üstünde birleşme). Uzunluk kuralına dönüldü.

**Sentetik ölçüm (`tools/region_audit.py`; boşluk başına 500 pafta, 1.980 çizim; plan, detay grubu ve görünüş, her birinin kendi ölçeği, çerçeve ve pafta boyu çift bölmelerle).**

| Boş bant (hücre) | Tek kümede iki çizim | Bölünen plan | Kendi kümesinden doğru ölçek alan plan | Yanlış küme önerisi | Tüm çizim kuralının öneri verdiği pafta |
|---|---:|---:|---:|---:|---:|
| 2,5 / 4 / 12, bölmesiz | 0 | 0 | 988 / 988 | 0 | 123 / 500 |
| 2,5 / 4 / 12, bölmeli | 0 | 0 | 988 / 988 | 0 | 123 / 500 |
| 2 | 10–17 | 0 | 977 / 988 | 0 | 123 / 500 |
| 1–1,5 | 358–976 | 0 | 334–732 / 988 | 0 (plan içeren kümede) | 123 / 500 |

- Dar bantta (2 hücrenin altı) çizimler birleşir; sonuç bugünkü tüm çizim davranışına iner, yeni bir yanlış üretmez. Plan içermeyen karışık detay kümelerinde 4–6 öneri kalabalık detay grubunun ölçeğidir (katı kuralın beş konum tabanı, değişmedi).
- Detay grupları (her detay ayrı küme) ve büyük açıklıklı görünüşler (çerçeve sanılır) parçalanır. Bu yön korumacıdır: küme daha az kanıt taşır, iki çizimin kanıtını taşımaz.

**Gerçek pafta ölçümü (128 kayıt, salt okunur; kaynak SHA-256 önce/sonra aynı; toplam 35 s, en uzun 5,5 s).**

| Ölçüm | Değer |
|---|---:|
| Yazısı olmadığı için kümelenemeyen pafta | 2 |
| Büyük küme sayısı: ortanca / en çok | 3 / 89 |
| Tek büyük kümesi olan pafta | 12 |
| Kalıp başlığı olan pafta / bir kümede birden çok kalıp başlığı kalan | 73 / 13 |
| Küme önerisi olan pafta | 89 |
| … küme ölçeklerinin hepsi yayımlanan önerinin ölçeği | 86 |
| … yayımlanan ölçeğin yanında başka ölçekli küme de var (1/50 plan + 1/20 ya da 1/25 detay) | 3 |
| … küme ölçeği yayımlanan öneriyle çelişen | 0 |
| Katı kuralın öneriyi geri çektiği 13 kayıttan, öneri veren kümesi olan | 10 |
| Yayımlanan kuralın öneri vermediği 36 paftada küme önerisi | 0 |

Bu bir tutarlılık ölçümüdür; küme sınırlarının ve ölçeklerin doğruluğu için referans işaretleme yoktur. Görsel örnekler `~/Desktop/SCA-Geometri-Dogrulama/G16_kumeler.png` ve `G12_kumeler.png` (özel): G16'da statik plan mimari planlardan ve görünüşlerden ayrı kümededir ve tek öneri veren kümedir; iki mimari plan ile üç görünüş birer kümede birleşik kalmıştır.

**Sınırlar.** Yazısız çizim kümelenmez. 30 hücreden kısa kenar çizgileri (küçük pafta) değdiği çizimleri birleştirir. Tek blok içine alınmış bütün pafta, blok yaprak bütçesi (300.000) aşılırsa tek kutudur. Her açıklığı ayrı tip kodlu görünüş kümesi (§69) kümelemeyle çözülmez; tür bilgisi başlığa bağlıdır.

**Sıradaki adım (yapılmadı).** Küme önerilerini karar akışına bağlamak: tüm çizim kuralı durduğunda kullanıcıya “şu bölgeyi seçerseniz ölçek şu” önerisi (arayüz ve yedi dil metni), bölge bulucunun başlıksız paftada kümeleri önermesi, 128 paftada tam hat karşılaştırması.

## §71 Küme önerilerinin birim kapısına ve arayüze bağlanması; tam hat karşılaştırması (2026-12-11; deney dalında, sürümde değil)

**Yapılanlar (yerel `deney/etiket-olcek-ve-sca004`, uç `6aaf42e`; tam pytest 2723 passed / 4 deselected).** Hiçbiri kendiliğinden birim, ölçek ya da kapsam uygulamaz.

| Değişiklik | Dosya | Davranış |
|---|---|---|
| Durmada küme listesi | `pafta/kat.py` | Birim belirsiz ve tüm çizim için etiket ölçeği önerisi yoksa hata nesnesi, kendi yazıları bir ölçek gösteren kümeleri taşır (kutu, ölçek, kolon katmanı, eşleşme). Durma aynen sürer. |
| CLI ipucu | `pafta/cli_olcek.py` | Kümeleri `--bolge` satırları olarak yazar (en çok beş). |
| Arayüz satırları | `gui/app.py`, yedi dil kataloğu | Sonuç tablosunda “Çizim bölgesi” bilgi satırları (en çok beş, eşleşmesi çok olan önce). Öneri penceresi açılmaz. |
| Görünüş/kesit başlığı | `pafta/etiket_olcek.py` | Bütün başlıkları görünüş ya da kesit adı olan kümenin önerisi geri çekilir (yerine başka öneri konmaz). |
| Birim–etiket çelişkisi uyarısı | `pafta/kat.py`, altı motor kataloğu | Birim geometriden otomatik seçildiyse ve yazılar başka ölçek gösteriyorsa `ETIKET_OLCEGI_BIRIMLE_UYUSMUYOR`, birden çok ölçek varsa `ETIKET_OLCEGI_BIRDEN_COK`. Yalnız uyarı; sayılar değişmez. |
| Karmaşık geometri testleri | `testler/test_cad_geometri_sinirlari.py` | Aşağıdaki tablo. Motor değişmedi. |

**Sentetik doğrulama.**
- 12 risk ailesi × 1.000: tüm çizim ölçek kararı önceki adayla 12.000/12.000 aynı (`pencere_cok_tip` 1.000 yanlışıyla bilinen açık olarak duruyor).
- Küme denetimi (500 pafta × 3 boş bant, bölmeli ve bölmesiz): 988/988 plan kendi kümesinden doğru ölçeği aldı, yanlış küme önerisi 0.
- Görünüş/kesit başlıklı açıklık kümesi (her açıklık ayrı tip kodlu): 5 başlık biçiminde öneri yok. Başlıksız aynı küme hâlâ öneri veriyor; testte bilinen açık olarak sabit.
- 1/50 ve 1/20 çizilmiş iki planlı pafta: durur, iki kümeyi bildirir, her küme bölge seçilince kendi ölçeği ve kendi kolonlarıyla analiz edilir.

**Gerçek pafta, tam hat (128 kayıt, salt okunur, kaynak SHA-256 aynı; aday dal = main + ölçek ve kümeleme commit'leri, SCA-004 YOK).**

| Ölçüm | Sonuç |
|---|---:|
| Yayımlanan motorla (v26) birebir aynı kayıt (eleman sayıları dahil) | 116 / 127 |
| Tüm çizim önerisi geri çekilen kayıt | 11 |
| … bunlardan öneri veren kümesi olan | 10 |
| … küme seçilince dikey eleman sayısı yayımlanan sonuçla aynı (tek planlı paftalar) | 4 (G04, G12, G15, G16) |
| … küme seçilince yalnız o çizimin elemanları sayılan (çok planlı paftalar) | 6 (G02, P015, P073, P091, P105, P106) |
| … öneri veren kümesi olmayan | 1 (P095) |
| Küme listesi ve uyarı eklendikten sonra (v28) v27'ye göre değişen analiz sonucu | 0 / 127 |
| Toplam süre: v27 / v28 (küme seçimli ek koşular hariç) | 720 s / 706 s |

- G04 ve G15'te küme bölge seçilince birim durmadan otomatik `cm` seçildi; kümenin yazılarının gösterdiği ölçekle (1:1 cm) aynı.
- Tek planlı dört paftada kiriş sayısı yayımlanan sonuçtan küçüktür (ör. G15 27 / 126): yayımlanan sonuç bütün paftayı, detay ve kesit çizimleriyle birlikte sayıyordu. Hangisinin doğru olduğu için referans işaretleme yok.
- Yeni uyarı gerçek paftalarda ölçülemedi: 127 kaydın yalnız 2'si birimi otomatik geçiyor; birinde (G06) “birden çok ölçek” uyarısı çıktı. Yanlış alarm oranı bilinmiyor.

**Karmaşık CAD geometrisi (sentetik plan; 15'li listenin 7. maddesi).**

| Durum | Sonuç |
|---|---|
| Yerinde 30° döndürme, ayna, 1e7 öteleme | Aynı sayı |
| Tam ters ekstrüzyon (0, 0, −1) | Aynı sayı |
| Tek blok: düz, 30° döndürülmüş, aynalı | Aynı sayı |
| Yuvarlama kalıntılı ekstrüzyon (1,2e-16, 0, −1) | Birim kapısında durur |
| XCLIP'li blok başvurusu | Blok çözülmez, analiz durur |
| Kesitler yalnız HATCH (polyline ya da kenar sınırı) | Birim kapısında durur |
| Kapalı şekil + üstünde HATCH | Aynı sayı |

Kalıntılı ekstrüzyon bulgusu: `pafta/birim.py` ekstrüzyonu tam eşitlikle, `pafta/bolge.py` 1e-12 payla karşılaştırıyor. Sonuç güvenli yöndedir (durma); pay eklemek tolerans kararıdır, proje sahibine bırakıldı. Dinamik blok ölçülmedi.

**Açık kalanlar.** Başlıksız görünüşte ayrı tip kodlu açıklıklar; P095; arayüzde küme satırının çizimde vurgulanması ve tek tıkla bölge seçimi; bölge bulucunun başlıksız paftada kümeleri plan adayı olarak sunması; uyarının yanlış alarm oranı.

### 71.1 Ek: plan listesi, arayüz yolu düzeltmesi, blok testleri (2026-12-11; deney dalı)

- **Uçtan uca arayüz testi bir eksik buldu.** Arayüz “tüm çizim tek plan” beyanıyla analiz başlatır; küme listesi yalnız beyansız yolda doluyordu, yani arayüzde hiç görünmeyecekti. Düzeltildi: liste beyanlı tüm çizim analizinde de dolar; kullanıcının seçtiği bölgede boştur. İlk düzeltme listeyi kaynak çizimden okuyordu; gerçek pafta ölçümü bunun yanlış olduğunu gösterdi (planı taşıyıcı blok içinde olan paftalarda kümeler değişti, G04'te kayboldu), çünkü yazılar ve kesitler yalnız model uzayından okunur. Liste artık analiz edilen (düzleştirilmiş) çizimden okunur (`d53c2d3`, taşıyıcı blok testiyle). Arayüz yolu, öneri geri çekilen 11 gerçek paftada yeniden ölçüldü: küme listesi 11/11 paftada beyansız yoldaki ile aynı, kaynak dosyalar değişmedi.
- **Plan listesi.** Durmada bildirilen bölgeler, başlıklı plan bulunmadığında araç çubuğundaki mevcut plan listesine konur. Seçim yalnız analiz bölgesini ayarlar; analizi başlatmak ve ölçek sorusunu yanıtlamak kullanıcıdadır. Başlıklı planlar varsa liste onlarda kalır.
- **Test (sentetik iki ölçekli pafta, pencere içinde):** durma → iki bölge satırı → bölge seçimi → o bölgenin kendi ölçeği (1/50 ve 1/20) ayrı ayrı önerilir; hiçbir şey kendiliğinden uygulanmaz.
- **Blok testleri:** anonim (`*U`, dinamik blokların yazıldığı biçim) ve iki kat iç içe blok aynı sayıyı verir. Yarı boyda eklenmiş plan için birim–etiket uyarısı çıkar; iki kat büyütülmüş planda çıkmaz, çünkü 0,5 cm/birim standart ölçek listesinde yoktur (bilinen sınır, testte sabit).
- Deney dalı ucu `d53c2d3`; tam pytest 2735 passed / 4 deselected.

## §72 Büyük paftada bellek: profil ve ilk adım (2026-12-11; deney dalında, sürümde değil)

**Ölçüm.** En ağır gerçek pafta (G02, birim `cm` verilerek, salt okunur, kaynak SHA-256 aynı) `tracemalloc` altında analiz edildi; izleme analizi 71 s'den 530 s'ye uzatır, bellek dağılımını değiştirmez.

| Tepe anındaki Python belleği (izlenen 1.372 MB) | MB | Nesne |
|---|---:|---:|
| `pafta/kiris.py`, tek satır: yazıların harf dış hattı kontrol noktaları (üçlü listesi) | 394 | 10,8 milyon |
| `pafta/kiris.py`, kalan | 90 | 1,2 milyon |
| ezdxf belge nesneleri (`entities`, `lldxf`, `path`, `entitydb`) | ≈ 640 | ≈ 9 milyon |
| fontTools yazı tipi tabloları | ≈ 200 | 0,8 milyon |
| `pafta/bolge.py` | 24 | 0,2 milyon |

İşlem tepe belleği (RSS) izlenen değerin yaklaşık 1,5 katıdır; fark bellek ayırıcının parçalanmasıdır ve bu ölçümle ayrıştırılamaz.

**İlk adım (`pafta/kiris.py::_NoktaDizisi`, deney dalı `f3eac9c`).** Kontrol noktaları aynı değer ve sırayla düz bir `double` dizisinde saklanır; okuyan dört yer yalnız sırayla dolaşır, noktalar rapora yazılmaz. Sentetik: 200 rastgele izdüşümde aralıklar bit bit aynı; tam pytest 2734 passed / 4 deselected.

**Gerçek pafta, eski/yeni (aynı dal, yalnız bu commit farkı; tam rapor JSON'unun SHA-256'sı karşılaştırıldı).**

| Pafta | Rapor | Süre (s) | Tepe RSS (MB) |
|---|---|---:|---:|
| G02 | aynı | 71,4 → 70,8 | 2.156 → 2.030 |
| P073 | aynı | 56,6 → 56,7 | 1.925 → 1.884 |
| G04 | aynı | 63,2 → 63,3 | 1.756 → 1.758 |
| G01 | aynı | 28,9 → 28,7 | 1.107 → 1.103 |
| G06 | aynı | 50,7 → 50,5 | 1.682 → 1.693 |
| G16 | aynı | 15,2 → 15,1 | 924 → 925 |
| P001 | aynı | 1,3 → 1,3 | 282 → 281 |
| P047 | aynı | 0,6 → 0,6 | 270 → 270 |

Kazanç yalnız yazısı çok olan iki paftada görülür (G02 %6, P073 %2); öbürlerinde ölçüm gürültüsü içindedir. Tepe belleğin büyük kısmı ezdxf belgesinin kendisidir; onu küçültmek okuma katmanında değişiklik ister (bu gece başlatılmadı).

**Yan bulgu: çıktı DXF'i koşudan koşuya bayt bayt aynı değil.** G16'da aynı kod art arda çalıştırıldığında çıktı dosyaları 6 satırda (başlıktaki iki zaman damgası ve iki GUID) ayrışır; bazı koşularda nesne sınıfı tablosunun sırası ve buna bağlı tutamaç başvuruları da değişir (482 satır). Altı koşunun ikili karşılaştırması bunun kod sürümüne değil koşuya bağlı olduğunu gösterdi. Rapor JSON'u bütün koşularda aynıdır. Çıktı dosyası için bayt eşitliği ölçütü bu yüzden kullanılamaz; karşılaştırma ölçütü rapor JSON'udur. Kök neden araştırılmadı.

**Açık.** Etiket sözlüklerinde her yazı için zarfın önceden hesaplanması (yalnız danışılan etiketler için tembel hesap); ezdxf belgesinin bölge kopyası; yazı tipi tablolarının (≈ 200 MB) analiz sonunda bırakılması.

## §73 Tek kümede birden çok kalıp başlığı: ölçümün ayrıştırılması ve reddedilen ayar (2026-12-11)

§70'te “73 kalıp başlıklı paftanın 13'ünde bir kümede birden çok kalıp başlığı kalıyor” yazılmıştı. Son kodla 128 kayıt yeniden ölçüldü (salt okunur, kaynaklar aynı, 35 s): küme önerisi sayıları değişmedi (89 pafta; 86'sında yayımlanan ölçekle aynı, 3'ünde ek ölçek, çelişen 0). 13 pafta başlık metinleriyle incelendi:

| Durum | Pafta |
|---|---:|
| Aynı başlık iki kez yazılmış (tek plan; küme doğru) | 5 |
| İki farklı plan başlığı tek kümede (gerçek birleşme) | 7 |
| İncelenmedi | 1 |

Yani ölçüt başlık sayısını sayıyordu, plan sayısını değil; gerçek birleşme 13 değil en az 7 paftadadır. Birleşen planlar yan yana ve aynı ölçektedir; ölçek önerisini etkilemez, bölge seçimini etkiler.

**Denenen ayar: uzun çizgi sınırını düşürmek.** Gerçek paftalarda 15 hücre, 7 birleşmenin 6'sını ayırıyor. Sentetik denetimde (300 pafta × 3 boşluk, bölmeli ve bölmesiz, 1.788 plan):

| Uzun çizgi sınırı (hücre) | Tek kümede iki çizim | Yanlış küme önerisi | Kendi kümesinden doğru ölçek alan plan |
|---:|---:|---:|---:|
| 30 (geçerli) | 0 | 0 | 1.788 |
| 15 | 0 | 0 | 1.173 |
| 8 | 0 | 0 | 465 |

Sınır düştükçe planlar kendi içinde parçalanıyor ve öneri veremiyor. Yanlış öneri üretmediği hâlde ayar DEĞİŞTİRİLMEDİ: kazanç yalnız ölçülen paftalara göre ayar yapmak olurdu, kayıp sentetikte ölçülü ve büyük. Yan yana planları ayırmak için çizgi uzunluğu yerine başka bir kanıt (ör. küme içindeki başlıkların konumu) gerekir; yapılmadı.


## §74 Çizim bağlamı: düşey görünüş (kesit/cephe) kanıtı — ölçek ve kiriş (2026-12-11; deney dalı)

**Girdi: proje sahibinin görsel incelemesi.** Üç pafta için yerelde üretilen görsellere proje sahibi baktı. Bu, bağımsız uzman mühendis doğrulaması DEĞİLDİR; yerel regresyon beklentisi olarak işlendi (özel kayıt ve denetim betiği Git dışında).

| Pafta | Konu | Görsel inceleme sonucu |
|---|---|---|
| G01 | SCA-004 | İşaretlenen üç aday kat planı kirişi değil: betonarme kiriş donatı açılımındaki kolon parçaları (koparma çizgileri, donatı, kat kotları, kolon etiketleri arasında) |
| G16 | Ölçek | İşaretlenen şekiller kolon değil: mimari cephe görünüşündeki bodrum pencereleri (kod + en/boy yazısıyla) |
| G12 | Küme | Öneri veren karışık küme ağırlıklı olarak mimari görünüş ve kesit içeriyor |

Proje sahibinin kısıtları: bütün kısa kirişleri reddeden uzunluk sınırı yok; yalnız bir harfe, katman adına ya da etiket tekrarına dayalı çözüm yok; uluslararası kolon/perde adları korunur.

**Ortak kök neden.** Kat planındaki kısa kiriş ile kiriş açılımındaki kolon parçası aynı geometridir (eleman genişliğinde iki kısa paralel çizgi); plandaki kolon ile cephedeki pencere de aynıdır (etiketi ölçüsüne uyan dikdörtgen). Ayıran şey şeklin kendisi değil, içinde durduğu çizimdir.

**Yöntem (`pafta/cizim_baglam.py`).** Paftada düşey görünüş (kesit ya da cephe) içeren kutular iki bağımsız kanıttan bulunur; katman adı ve eleman kodu kullanılmaz:

1. **Başlık:** çizim kümesinin tanınan bütün başlıkları kesit ya da görünüş adıdır (TR/EN/DE/FR/IT/ES sözcükleri). Eşleme, pafta daha ince bölünerek yapılır (yalnız 8 hücreden kısa parçalar birleştirir); böylece pano kenarıyla plana yapışmış bir kesit, başlığını plana vermez. Kutusunun içinde ya da üç hücre yakınında plan başlığı bulunan çizim “yalnız kesit/görünüş” sayılmaz.
2. **Kot merdiveni:** en az beş farklı kot değeri, değeriyle orantılı yükseklikte tek bir yükselen doğru üzerindedir (plan kotları dağınıktır; görünüşte kot, kâğıttaki yüksekliktir). Koşullar: en az 2 m değer aralığı, en az on yazı yüksekliği açıklık, 0,25 yazı yüksekliği tolerans, doğrunun kapladığı alandaki kot yazılarının en az %70'ini açıklaması. Kutu, kotların arasında kalan alandır. Kotlar ayrıca kendi yazı yönlerinin çerçevesinde de okunur: paftada döndürülmüş görünüş tanınır.

**Kullanım.**

- *Ölçek (`pafta/etiket_olcek.py`):* önerinin eşleşmelerinden biri düşey görünüş içindeyse karar, bu görünüşlerin etiket ve şekilleri çıkarılarak yeniden verilir; öneri yalnız ikinci karar da aynı ölçeği verirse korunur. Çelişkiler önce bütün kanıtla değerlendirildiği için kural yalnız öneriyi geri çekebilir.
- *Kiriş (`pafta/kiris.py`):* etiketi eşleşmemiş ve iki ucu ile ortası aynı kutunun içinde olan aday, kat planı kirişi olarak doğrulanmaz (mevcut `KESIT_BAGLAMI_ADAYI_ANA_PLAN_KIRISI_DEGIL` sınıfı, `BELIRSIZ`). Uzunluk sınırı yoktur; kendi etiketi eşleşen kiriş sınıfını korur; kaynak geometri silinmez.
- *Sunulan bölge:* başka türden başlık da içeren kümede kullanıcıya sunulan bölge kümenin tamamı değil, ölçeği gösteren şekillerin çevresidir (G12 kök nedeni: pano kenarları 30 hücreden kısa olduğu için altı görünüş/kesit planla tek kümede; öneri doğru plandan geliyor, kutu fazla genişti).

**Gerçek paftada görülen ve düzeltilen hatalar (dört tur).** Kural sentetik testleri her turda geçiyordu; hataların hepsini gerçek pafta ölçümü buldu.

| Tur | Ölçüm | Bulunan hata | Düzeltme |
|---|---|---|---|
| 1 | 128 pafta, kaynak çizimde ölçek kararı | Bir paftanın doğru önerisi geri çekildi; 16 paftada gerçek kolon eşleşmeleri görünüş içinde sayıldı (büyük planlardaki yüzlerce döşeme kotundan dördü rastlantıyla tek doğruda; başlıksız plan bitişik kesitin başlığını aldı) | Açıklama payı, kotlar arası kutu, ince bölme |
| 2 | 128 pafta, tam hat | G07'de doğru öneri (19 eşleşme) geri çekildi: plan bir kesit ve bir görünüşle birleşmiş, kendi başlığı birkaç hücre ötede | Yakınında plan başlığı olan çizim görünüş sayılmaz |
| 3 | 128 pafta, tam hat | G06'da 12 plan kirişi tutuldu: planda merdiven çevresindeki döşeme ve sahanlık kotları (iki çift, dört değer) her katın planında tek doğruda | En az beş farklı kot değeri |

Ders: kaynak çizimde yapılan hafif ölçüm tam hattın yerini tutmadı (tam hat blokları açılmış çizimi analiz eder); ölçek kararı da artık tam hat üzerinden karşılaştırılır. Beş değer eşiğinin bedeli: G06'da yalnız dört kotu olan üç gerçek cephe artık kot kanıtıyla tanınmıyor.

**Ölçüm (son kod).**

| Denetim | Sonuç |
|---|---|
| Tam pytest (deney dalı `e7b0871`) | 2879 passed / 4 deselected |
| 12 risk ailesi × 1.000 (`tools.scale_risk_audit`), önceki adayla | 12.000/12.000 aynı karar (beş değer eşiğinden önceki kodla ölçüldü; eşik yalnız kanıtı azaltır) |
| 128 gerçek pafta TAM HAT, bağlam kuralından önceki koşuyla (v28 → v31; salt okunur, kaynaklar aynı, hata yok) | ~~126/127 kayıt birebir aynı; tek fark G01~~ — YANLIŞTI, bkz. §74.1: karşılaştırma aracı kaydın yalnız bir bölümüne bakıyordu; gerçekte 12 kayıt farklıydı |
| G01 | Güvenilir kiriş 157 → 115, belirsiz 913 → 955; kolon/perde aynı. Tutulan adayların hepsi başlık kanıtlı dört kutuda (bütün başlıkları kesit adı olan çizimler); işaretli üç aday bunların içinde |
| Görsel inceleme regresyonu (G01, G16, G12) | 13/13 beklenti |
| Süre (128 kayıt toplamı) | 1.061 s → 1.156 s (+%9; kümeleme kiriş aşamasında yeniden hesaplanıyor, paylaşılmadı) |

Dürüst okuma:

- Ölçek tarafında kural gerçek paftalarda hiçbir kararı değiştirmedi (G16'nın pencere önerisini §68'deki kimlik şartı zaten durduruyordu). Kazanç yalnız sentetikte ölçülüdür: kot merdivenli başlıksız görünüş altı kod/katman bileşimi × beş ölçekte ve sekiz dönüş açısında ölçek önermiyor.
- Kiriş tarafında gerçek etki tek paftadadır (G01). Güvenilirden düşen 42 adaydan yalnız üçü proje sahibince görülmüştür; kalan 39'u aynı kesit çizimlerinin içindedir ama tek tek doğrulanmadı. Kiriş için GT olmadığından bu bir doğruluk ölçümü değildir.

**Sentetik testler (`testler/test_cizim_baglam.py`, `testler/test_kiris_dusey_gorunus.py`).** Aynı kısa çizgi çifti: plan içinde ve bağlamsız çizimin yanında güvenilir (üç boy); dokuz başlık biçimiyle kesit/görünüşte ve kot merdivenli başlıksız görünüşte belirsiz; plandaki kirişlerin hepsi sınıfını koruyor; pafta 90/180/270° döndürülünce iki cevap da aynı. Dağınık döşeme kotlu plan (döndürülmüş dahil) merdiven sayılmıyor.

**Sabitlenen bilinen sınırlar (kabul değil).**

- Hiçbir bağlam kanıtı (başlık, kot) olmayan başlıksız görünüş ayırt edilemiyor; `pencere_cok_tip` risk ailesi hâlâ 1.000/1.000 yanlış öneri.
- Kotları yalnız bir yanında olan başlıksız görünüş: kutu kot şerididir, açıklıkları kapsamaz. Kutuyu kümenin tamamına genişletmek gerçek paftalarda plan kolonlarını yuttu.
- Tanınan tek başlığı görünüş olan çizime yapışmış başlıksız plan öneri alamıyor (temkinli yön).
- Kiriş açılımları G01'de yalnız başlık kanıtıyla tanındı; başlıksız ve kotları aynı değeri tekrarlayan (üst üste kiriş açılımları) çizimde kot merdiveni oluşmaz.

### 74.1 Düzeltme: eksik karşılaştırma, başlık kanıtının sınırlanması, zincir kuralı ölçümü (2026-12-11)

**Yanlış rapor ve nedeni.** §74'teki “126/127 kayıt birebir aynı” cümlesi yanlıştı. `v_kars.py` her kayıtta yalnız otomatik analizi ve etiket önerisi kabul edilmiş analizi karşılaştırıyordu; birim adayıyla ve küme seçilerek yapılan analizlere ve küme önerisi listesine bakmıyordu. Bütün kayıtlı analizleri karşılaştıran yeni araçla (`tam_kars.py`, özel) bağlam kuralı 128 kayıttan 12'sini değiştirmişti:

| Pafta | Fark (v28 → v31) | Değerlendirme |
|---|---|---|
| P091 | Küme önerisi geri çekildi; güvenilir kiriş 59 → 20 | HATA: başlıksız temel planı, başlıklı kesitlerle tek çizim; kural bütününü kesit saydı |
| G02 | Güvenilir kiriş 1.330 → 716 | Kutular uzun kiriş açılımı şeritleri (G01 ile aynı tür); doğrulanmadı |
| G16 | Güvenilir kiriş 98 → 84 | 14 aday 1/200 ölçekli küçük bir kesitin içinde; doğrulanmadı |
| G01 | Güvenilir kiriş 157 → 115 | Üçü proje sahibince görüldü |
| P013, P014, P104 | Öneri aynı, eşleşme sayısı azaldı | Kesit içindeki etiketli kiriş kesitleri dışarıda bırakıldı |
| G12, P015, G02, P073, P105, P106 | Sunulan bölge daraldı | G12'de istenen; tek planlı kümelerde gereksiz ve riskli |

**Düzeltme.** Başlık kanıtı bir çizim kümesinin tamamını kapsar ve gerçek paftalarda üç kez doğru sonucu bozdu (G07, P036, P091); ölçek tarafında gerçek paftada hiçbir kazancı ölçülmedi. Bu yüzden:

- Ölçek: başlık kutuları kullanılmaz; yalnız kot merdiveni kullanılır. §71'deki eski kural (bütün başlıkları kesit/görünüş olan küme öneri sunmaz) geri getirildi.
- Kiriş: başlık kutusunun içinde ölçüsü etiketine standart ölçekte uyan kapalı kesitler varsa (başlıksız planın kolonları ya da etiketli detay kesitleri) kutu içerikle çelişir ve kullanılmaz.
- Sunulan bölge yalnız farklı türde başlıklar içeren kümede daraltılır; tek planı daraltmak dış kolonların ötesindeki elemanları kesebilir.

Hedefli regresyon (14 pafta, tam mod, 706 s; v28'e göre, bütün analizler): P013, P014, P104, G07, G06 birebir aynı; P091'de küme önerisi geri geldi, güvenilir kiriş 59 → 35 (kalan 24 aday 1/25 donatı detayı kesitlerinde); G01, G02, G16 yukarıdaki gibi; kolon/perde her yerde aynı. Bu ölçümden sonra bölge daraltması bir kez daha sınırlandı (yalnız karışık küme) ve yeniden ölçülmedi. Deney dalı ucu `15e028b`, ölçüm dalı `90b6a97`, tam pytest 2880.

Dürüst durum: bağlam kuralı dört paftada yaklaşık 700 kirişi güvenilirden belirsize indiriyor; yalnız üçü görsel olarak doğrulandı. Kiriş için doğrulanmış eleman verisi olmadığından bu bir doğruluk kazancı olarak sunulamaz. Ayrıca kutular çizimin iki temsili (blokları açılmış analiz belgesi ve kaynak) arasında farklı çıkıyor (sekiz paftanın beşinde kaynak, analiz belgesinin kapsamadığı kutu veriyor): başlık kutuları hücre boyuna duyarlı, kararsız bir kanıt.

**SCA-004 zincir kuralı (§61), ilk gerçek pafta ölçümü.** Zincir kuralı olan deney dalı ile olmayan ölçüm dalı 128 kayıtta, kaydedilen bütün analizlerde aynı sayıları verdi (v31 → v32: 0 fark). Kural gerçek paftalarda sayı düzeyinde hiçbir şeyi değiştirmiyor; aday bazında sınıf karşılaştırması yapılmadı.

**Bağlamsız pencere ailesi (`pencere_cok_tip`, 1.000/1.000) kök nedeni.** Sahnede yalnız kod + ölçü yazılı dikdörtgenler vardır. Önerilen ölçek sayısı 300 örneğin 300'ünde çizimin gerçek ölçeğidir; yanlış olan kanıtın türüdür (pencere, kolon sayılıyor ve kolon katmanı olarak pencere katmanı öneriliyor). Geometride bunu bir kolon çizelgesinden ayıran bilgi yoktur; ayırmak eleman kodu, katman adı ya da ölçü istatistiği gerektirir. İlk ikisi proje sahibince yasaklandı, üçüncüsü mühendislik kararıdır; uygulanmadı. Denetim bu aileyi “yanlış ölçek” diye sayıyor; doğrusu “doğru ölçek, yanlış kanıt türü”dür.

## §75 GitHub Actions: macOS iptalleri ve belge commit'leri (2026-12-11)

- Kesin neden: macOS arm64 işleri hiç başlamadı; GitHub 15 dakika içinde barındırılan koşucu ayıramayınca iptal etti (“The job was not acquired by Runner of type hosted even after multiple attempts”). İptal edilen yedi işin hepsinde süre tam 15 dakika, çalışan adım yok.
- Katkımız: her belge commit'i `main` ve sürüm adayı dalına gidiyor, iki iş akışını tetikliyordu (commit başına dört macOS işi); eşzamanlılık grubu ve zaman aşımı yoktu.
- Değişiklik (`1d70963`, `dcad8a0`; yalnız iş akışı dosyaları): `docs/**/*.md` ile kökteki `PROJECT_STATE.md`, `CLAUDE.md`, `AGENTS.md`, `CHANGELOG.md` değişiklikleri test/paket tetiklemez (kılavuzlar, `README.md`, `docs/*.json` tetikler: test ve kurulum bunları okur); aynı dalda yeni commit eski koşuyu iptal eder, etiket derlemeleri iptal edilmez; iş zaman aşımı 20/30 dk; belge commit'leri artık sürüm adayı dalına ayrıca gönderilmez.
- Yan bulgu: Linux paketleme iki kez `Unable to locate package libegl1` ile düştü (koşucu aynası paket listesini boş döndürdü; aynı görüntü yarım saat önce geçmişti). Adıma üç denemeli yeniden deneme eklendi.
- Doğrulama: `dcad8a0` için Linux (3.11, 3.14), Windows, macOS testleri ve üç platform paketlemesi geçti. Test kapsamı değişmedi.

## §76 Performans: tek analiz profili ve regresyon sürücüsü (2026-12-11)

**G02, tek analiz, profilsiz duvar saati (ölçüm dalı): 72,7 s.**

| Adım | Süre | Pay | Not |
|---|---:|---:|---|
| Kiriş motoru | 22,2 s | %31 | bağlam sınıflandırma 11,0 (düşey görünüş kutuları 6,0; kesit bağlamı 3,7), çift bulma 4,6, etiket eşleme 2,6 |
| Bölge/düzleştirme belgesi | 12,3 s | %17 | ~680 bin nesne kopyası ve her nesne için sınır kutusu |
| DWG okuma | 10,8 s | %15 | ezdxf ayrıştırma 6,8 |
| Güvenli kayıt | 10,3 s | %14 | yazma + çıktıyı yeniden açarak doğrulama (ikinci `readfile`) |
| Bölge profili | 9,4 s | %13 | her nesne için sınır kutusu yeniden |
| Perde + kolon | 2,2 s | %3 | |

Tekrar eden işler: (1) aynı nesnelerin sınır kutusu en az üç kez hesaplanıyor (bölge belgesi, bölge profili, çizim kümeleme × iki belge); (2) çizim kümeleme kiriş aşamasında iki belge için ayrı ayrı; (3) çıktı doğrulama için tam yeniden okuma; (4) regresyon sürücüsünde birim durması sonrası her izleme analizi DWG'yi ve düzleştirmeyi baştan yapıyor (128 kayıtta 107 ek analiz). Düşey görünüş adımının yalnız analiz belgesine indirilmesi sonucu değiştirir (kaynak belge farklı kutular veriyor), bu yüzden uygulanmadı.

**Regresyon sürücüsü (özel).** `surucu.py <ağaç> <çıktı> [--hizli] [--paftalar …] [--atla …] [--en-fazla-mb …]`: tam mod eski davranıştır (sürüm kararı ölçütü); hızlı mod birim durmasından sonra en çok bir izleme analizi yapar; pafta süzgeci hedefli koşu içindir. Karşılaştırma `tam_kars.py` (bütün analizler; `--ortak` hızlı/tam karşılaştırması). Ölçülen: 14 ağır pafta tam mod 706 s. Tam regresyon hâlâ ~22 dk; hedef 5–8 dk'ya ulaşılmadı.

### 76.1 Hızlı regresyon ölçümü ve G01'de düşen 42 adayın dökümü (2026-12-11)

**Hızlı regresyon.** 128 pafta, hızlı mod (birim durmasından sonra en çok bir izleme analizi), 3 MB'tan küçük 110 pafta üçer üçer, ağır paftalar tek tek: duvar saati 596 s (yaklaşık 10 dk; tam mod yaklaşık 22 dk). Hedef 5–8 dk'ya ulaşılmadı. Son kuralla (ölçüm dalı `90b6a97`) v28'e göre ortak analizlerde 8 kayıt farklı, 120 aynı; kaynak değişmedi, hata yok:

| Pafta | Fark |
|---|---|
| G01, G02, G16, P091 | Güvenilir kiriş 157 → 115, 1.330 → 716, 98 → 84, 59 → 35 (bağlam kuralı) |
| G12, G02, P073, P105, P106 | Farklı türde başlık içeren kümede sunulan bölge daraldı |

Hızlı mod küme seçilerek yapılan analizi içermez; sürüm kararı için tam mod ölçüttür.

**G01'de güvenilirden belirsize düşen 42 aday (eski ve yeni motorun aday bazında dökümü; görsel doğrulama DEĞİL).** İki motorda aday kümesi aynı (1.070); sınıfı değişen 894 adayın 852'si zaten belirsizdi (yalnız gerekçe değişti), 42'si güvenilirdi. Bu 42 adayın boyları 114 (30 aday), 84 (6), 50 (2) ve 40 (4) çizim birimi. 35'inin en yakın dört yazısından biri kolon etiketi (S…/SZ…); kalan 7'sinin en yakın yazıları yalnız donatı açılımı notları ve kiriş adı. Hiçbirinin çevresinde kat planı içeriği görülmedi. Bu, proje sahibinin üç adayda gördüğü türle (kiriş donatı açılımındaki kolon parçaları) tutarlıdır; ancak 39 aday tek tek görülmedi ve kiriş GT'si yoktur.

## §77 Doğrulanmış elemanla ölçüm, tekrar eden geometri işleri ve kiriş bağlam adımı (2026-12-11)

Yerel deney dalında (`deney/etiket-olcek-ve-sca004`); hiçbiri `main`'de değil, yayımlanmadı.

### 77.1 Doğrulanmış gerçek elemanla eski/yeni motor karşılaştırması

`tools/benchmark.py` iki ekle (deney dalı): `--etiket-olcegi` (ölçeği motorun kendi etiket önerisinden alır; öneri yoksa ölçmeden durur) ve `SCA_AGAC` ortam değişkeni (aynı araçla başka bir çalışma kopyasının motorunu ölçer). Gerekçe: kağıt ölçekli GT paftası yalnız `mm/cm/m` seçeneğiyle ölçülemiyordu; kayıtlı sonuç eldeki araçla yeniden üretilemiyordu (`--birim cm` ile kiriş 0/38).

| GT paftası | Motor | Dikey (GT / TP / FP / FN) | Sınıf | Kiriş, güvenilir (GT / TP / FP / FN) |
|---|---|---|---|---|
| P047 (düzeltilmiş GT, etiket ölçeğiyle) | yayımlanan (v0.2.2-beta.1) | 25 / 25 / 0 / 0 | 25/25 | 38 / 38 / 0 / 0 |
| P047 | aday dalı | 25 / 25 / 0 / 0 | 25/25 | 38 / 38 / 0 / 0 |
| P047 | deney dalı | 25 / 25 / 0 / 0 | 25/25 | 38 / 38 / 0 / 0 |
| H01 (`--birim cm`) | 2026-12-08 motoru (`7da529d`) | 43 / 38 / 0 / 5 | 38/38 | 54 / 53 / 30 / 1 |
| H01 | yayımlanan | 43 / 38 / 0 / 5 | 38/38 | 54 / 53 / 30 / 1 |
| H01 | aday dalı | 43 / 38 / 0 / 5 | 38/38 | 54 / 53 / 30 / 1 |
| H01 | deney dalı | 43 / 38 / 0 / 5 | 38/38 | 54 / 53 / 30 / 1 |

Okuma sınırları:
- Bu iki paftada dört motor aynı sonucu veriyor: ölçek, küme, çizim bağlamı ve zincir kuralı değişiklikleri doğrulanmış elemanlarda ne kazanç ne kayıp üretti. Son haftanın motor değişikliklerinin doğrulanmış elemanla ölçülebilen bir doğruluk kazancı YOKTUR.
- H01'in 5 dikey kaçağı ve kiriş sonucu §25'teki ham GT'dir; kayıtlı eski koşuda güvenilir kiriş FP 24'tü, bugünkü katman seçimiyle (`BEAM4 BEAM3`) 30 çıkıyor. Fark katman seçiminden mi motor değişikliğinden mi geliyor ayrılmadı; `7da529d` de 30 verdiği için son iki günün değişikliklerinden değildir. Proje sahibi 24 FP'yi gerçek kiriş/konsol olarak onaylamıştı (§25); kalan 6 incelenmedi.
- Elde yalnız iki GT paftası var (biri inceleme modunda oluşturuldu, §27). Bu tablo doğruluk oranı değildir; yüzde yazılmaz.

### 77.2 Tekrar eden blok açma, kopyalama ve sınır kutusu (G02, tek analiz 72,7 s)

Özel ölçüm aracı `dogrulama/rc_20261210/tekrar_sure.py` (adım başına çağrı sayısı ve duvar süresi):

| Adım | Toplam | Sınır kutusu | Nesne kopyası | Blok açma |
|---|---|---|---|---|
| Bölge belgesi | 12,4 s | 4,4 s (98.360) | 4,0 s (245.969) | 1,3 s (603) |
| Bölge profili | 10,3 s | 5,3 s (117.447) | – | 1,0 s (603) |
| Düşey görünüş kutuları | 5,8 s | 1,9 s (97.038) | – | 1,1 s (644) |
| Kiriş (diğer) | 22,0 s | 0,4 s | – | – |
| Kayıt | 9,4 s | – | – | – |

**Başarısız yöntem (geri alındı):** kaynak çizimin nesneleri için tutamaç başına sınır kutusu önbelleği (`geometri.kaynak_sinir_kutusu`). Raporlar aynıydı ama G02 74,5 → 74,0 s, G01 31,2 → 30,6 s: ölçüm gürültüsü düzeyinde. Neden: bölge profili kaynak çizimi değil ANALİZ kopyasını gezer; iki adım aynı nesneye değil, nesne ile kopyasına bakar. Kopyanın kutusunu kaynağınkinden devralmak, profil temizlemeden SONRA kurulduğu için (nesneler değişmiş olabilir) güvenli değildir; yapılmadı.

Sonuç: sınır kutusu, kopya ve blok açma toplamı ≈ 19 s'dir ama üç ayrı belge üzerinde çalışır; ortak tablo ancak bölge belgesi kurulurken üretilip sonraki adımlara açıkça devredilirse ve temizleme adımları tabloyu güncellerse işe yarar. Bu, `bolge.py` + `profil.py` + `kat.py` akışını değiştiren mimari bir iştir; yapılmadı.

### 77.3 Kiriş bağlam adımı: kesit bağlam kümesi

`kiris._kesit_baglam_kumesi` G02'de 3,7 s tutuyordu. Kök neden: son döngü her kesit/detay yazısı için her TOHUM adayının bileşen listesini geziyordu; aynı yöndeki tohumlar aynı liste nesnesini paylaştığı hâlde liste tohum sayısı kadar tekrar geziliyordu (yazı × tohum × bileşen). Değişiklik: her ayrı liste bir kez, son geçtiği sırada gezilir (aynı yazı için aynı listeyi yeniden gezmek aynı kanıtı yeniden yazıyordu; son yazılan kanıt yine son yazılır). Ayrıca aralık örtüşmesiyle gruplama, her üye için kalan bütün üyeleri taramak yerine azami-bitiş ağacıyla aranır; gezinme sırası aynıdır (`testler/test_kiris_aralik_bulucu.py`, 300 rastgele aralık kümesinde eski taramayla aynı bileşenler, aynı sırada). Bu ikinci değişiklik G02'de ölçülebilir kazanç vermedi; ikinci dereceden büyümeyi kaldırdığı için bırakıldı.

Ölçüm (G02, aynı makine, tek koşu): `_kesit_baglam_kumesi` 3,71 → 0,04 s; kiriş motoru 22,0 → 18,6 s; tek analiz 72,9 → 69,8 s (≈ %4). Tam rapor yedi gerçek paftada (G02, G01, P073, G06, G16, P001, P091) öncekiyle aynı; tam pytest 3180 passed / 4 deselected; yerel commit `ea0310b`.

### 77.4 Proje sahibinin görsel doğrulaması için hazırlık

Proje sahibi gerçek paftaların görsel doğrulamasını kendisi yapacak. Yerel, özel klasör (depo dışı, GitHub'a gönderilmez): masaüstünde `SCA-Manuel-Dogrulama`. Üretici araçlar özel `dogrulama/manuel_dogrulama_20261211/` altında (`aday_dok.py`, `ciz.py`, `hazirla.py`, `birlestir.py`); kaynak dosyalar yalnız okunur, SHA-256 önce/sonra aynı.

| Pafta | Kalem | Grup | İçerik |
|---|---|---|---|
| H01 | 36 | 5 | GT'de karşılığı olmayan 30 güvenilir kiriş, kaçan 1 kiriş, kaçan 5 düşey eleman |
| G01 | 42 | 9 | çizim bağlamı kuralıyla güvenilirden belirsize inen adaylar |
| G02 | 614 | 62 | aynı; yakın/geniş görseller komşu adayları birlikte gösterir |
| G16 | 14 | 7 | aynı |
| P091 | 24 | 14 | aynı |

Dört paftada sınıfı değişen adayların tamamı GEOMETRIK → BELIRSIZ yönündedir; aday kümesi iki motorda aynıdır (yalnız birinde bulunan aday yok). Her kalem numaralı, kırmızı işaretli yakın ve geniş görsele, grup görseline, kaynak tutamaçlarına ve `degerlendirme_tablosu.csv` içinde doğru/yanlış/belirsiz sütununa sahiptir. Sonuç gelene kadar bu 694 adayın hiçbiri doğrulanmış sayılmaz; görseller hazırlanırken yapılan gözlemler doğrulama değildir.

## §78 Performans: bölge önerisi, düşey görünüş ön koşulu ve hızlı regresyon (2026-12-11)

Yerel deney dalı, uç `27e05b2` (tam pytest 3181 passed / 4 deselected); `main`'de değil.

**Üç ağır paftada aşama süreleri (tek koşu, s):**

| Aşama | G02 | P073 | G06 |
|---|---|---|---|
| DWG okuma (yan süreç + ezdxf) | 11,3 | 15,9 | 12,0 |
| Bölge belgesi | 12,9 | 8,8 | 9,6 |
| Kiriş motoru | 18,9 | 12,2 | 10,0 |
| içinde: düşey görünüş kutuları | 6,0 | 5,0 | 6,9 |
| Bölge profili | 9,7 | 7,2 | 10,1 |
| içinde: bölge önerileri | 5,9 | 4,7 | 6,1 |
| Kayıt + yeniden okuyarak doğrulama | 10,5 | 7,9 | 8,9 |
| Toplam | 71,2 | 59,6 | 57,6 |

Düşey görünüş kutuları (§74 kuralı) her ağır paftada sürenin %8–12'sidir: bu maliyeti çizim bağlamı kuralı getirdi.

**Yapılanlar:**
1. Bölge önerilerinde yazının sınır kutusu yalnız yazı kayda geçecekse hesaplanır (kutu yalnız “atla” kararında kullanılıyordu; okunamayan yazıda eski atlama davranışı korunur). G02'de adım 5,92 → 4,66 s. Yedi gerçek paftada tam rapor aynı.
2. Düşey görünüş araması için ön koşul (`cizim_baglam._kutu_olabilir`): paftada beş farklı kot değeri yoksa ve kesit/görünüş adı taşıyan başlık yoksa kutu çıkamaz; bütün çizim parçalarının okunması ve kümeleme atlanır. Rastgele 60 çizimde tam aramayla aynı sonuç (test).
3. Başarısız: parça okumada üst düzey çizgi için kısa yol (3,74 → 3,71 s), geri alındı; maliyet yay/daire kutuları (≈1,1 s), blok açma ve yazılardadır.

**Hızlı regresyon (128 pafta, `--hizli --paralel 3`), kayıt `sonuclar_v35_deney_hizli.jsonl`:** `tam_kars.py --ortak` ile `v34` kaydına göre 128 kayıtta 0 fark; kaynak dosyalar değişmedi, hata yok. Duvar saati 596 → 584 s; analiz sürelerinin toplamı 969 → 937 s (≈ %3). Bu karşılaştırma aynı zamanda zincir kuralının (deney dalı) aday dalına göre sayı düzeyinde fark üretmediğini yeniden gösterir.

**Hedeflere uzaklık:** tek analiz G02'de 72,9 → ≈ 69 s (hedef ≈ 36 s); hızlı regresyon 584 s (hedef 300–480 s, tam modda); hedefli doğrulama ağır paftada ≈ 70 s (hedef < 60 s). Davranışı koruyan küçük düzeltmelerin her biri ≈ %1–4 veriyor. Kalan büyük kalemler ve neden beklediği:
- Kayıt sonrası çıktının yeniden okunarak doğrulanması (≈ 4–6 s): güvenlik denetimidir; daha hafif bir denetimle değiştirmek proje sahibi kararıdır.
- Bölge belgesi kopyası (9–13 s) ve DWG → DXF → ezdxf okuma zinciri (11–16 s): analiz akışını değiştiren mimari iş.
- Bölge profili (7–10 s): rapora eklenen inceleme yardımcısıdır; isteğe bağlı ya da sonradan hesaplanır yapılması ürün kararıdır.

## §79 Referans denetimi, bölge profili seçeneği ve ortak kaynak geometri tablosu (2026-12-11)

Yerel dallar: `deney/etiket-olcek-ve-sca004` ucu `e79aceb` (tam pytest 3183), yeni ayrı dal `deney/ortak-geometri` ucu `0d5ba02` (tam pytest 3187). Hiçbiri gönderilmedi; `main`'de motor kodu yok.

### 79.1 H01 referans (GT) denetimi

Proje sahibi görsel doğrulamada 31 numaralı kalemin (kaçan kiriş) gerçek kiriş olduğunu AutoCAD'de doğruladı ve 32–33 numaralı kalemlerde (kaçan düşey eleman) referansın hatalı ya da mükerrer olabileceğini belirtti. Denetim sonucu (referans dosyası değiştirilmedi; ayrıntı özel `dogrulama/benchmark/H01_gt_denetim_20261211.md`):

| Kalem | Bulgu |
|---|---|
| 31 | Motor kaçağı DEĞİL. Aynı kiriş referansta iki kez işaretli (eksenler arası 10,9 birim, 455 birim örtüşme). Motor kirişi güvenilir aday olarak buluyor; bire bir eşleştirmede öbür işaretle eşleşiyor |
| 32, 33 | İki işaret aynı noktada (uzaklık 0); 40 birim içinde kolon/perde katmanı geometrisi yok; en yakın motor düşey elemanı 424 birim. Referans hatası görünümünde; son karar proje sahibinde |
| 34–36 | Kesinleşmedi: üçü bir kiriş hattının üzerinde, çevrede kolon/perde geometrisi yok. Motor ya da referans hatası sayılmaz |

Referans düzeltilirse: kiriş 53 tekil işaretin 53'ü bulunur (kaçan 0); düşeyde kesin olan 38 elemanın 38'i bulunur. Fazla sayılan 30 kiriş henüz değerlendirilmedi. §77.1 tablosundaki H01 satırları ham referansla hesaplanmıştır.

`tools/benchmark.py` (deney dalı) artık referans tutarsızlığını uyarı olarak verir ve JSON'a `gt_uyarilari` yazar: 1 cm içindeki iki düşey işaret; aracın kendi kiriş eşleştirme ölçütünü (açı ≤ 5°, eksen kayması ≤ 30 cm, örtüşme ≥ %50) birbirine karşı sağlayan iki kiriş çizgisi. Sonuçlar değiştirilmez. H01'de iki çift bulundu, P047'de uyarı yok. Ders: referans hatasına göre motor değiştirilmez; her “kaçak” önce referans tutarlılığıyla sınanır.

### 79.2 Bölge profili seçeneği

`KatPaftasi(..., bolge_profili=True)`: varsayılan açık; tam regresyonda açık kalır. Kapalıyken rapora bölge profili, profilin eklediği bulgular (analizin kullanmadığı kaynak geometri, karışık çizim bağlamı) ve her elemana yazdığı iki gözlem alanı (`spatial_region_observation`, `role_selection_evidence`) girmez; elle inceleme kuyruğu bu girdiler olmadan kurulur; elemanlar ve sınıfları aynıdır (`testler/test_bolge_profili_secenegi.py`). CLI ve arayüze bağlanmadı. Çıktı doğrulaması (kayıttan sonra yeniden okuma) proje sahibinin kararıyla DEĞİŞTİRİLMEDİ.

### 79.3 Ortak kaynak geometri tablosu (dal `deney/ortak-geometri`)

`pafta/geometri.py`: `KaynakGeometri`, `kaynak_geometrisini_ac`, `blok_olaylari`, `ortak_sinir_kutusu`. Kaynak çizim, analiz yalıtılmış kopyada çalışmaya başladığı andan sonra yalnız okunur; o andan itibaren:
- bir blok referansı bir kez açılır; bölge belgesi (`bolge.py`), bölge profili (`profil.py`) ve çizim kümeleme (`cizim_kume.py`) AYNI çocuk nesneleri alır. ezdxf'in “dönüştürülemedi” bildirimi her tekrar oynatmada aynı yerde verilir; hata veren açılım saklanmaz, çağıran ezdxf'in kendi üretecini alır;
- sınır kutusu paylaşılan nesne için bir kez hesaplanır (ezdxf'in kendi sayıları);
- tablonun tutmadığı sanal nesne (çoklu yerleşimin her tüketicide yeniden üretilen kopyaları) saklanmaz; arayüzün paylaştığı belgede tablo açılmaz. Tüketiciler nesneyi değiştirmez (kopyalayıp kopyayı düzenlerler).

Önceki başarısız denemeden (§77.2) farkı: tutamaç yerine nesne kimliği; maliyetin çoğu blok içi (tutamaçsız) nesnelerdeydi.

Ölçüm (tam rapor SHA'sı, tek koşu, s; önce → sonra):

| Pafta | Süre | Rapor |
|---|---|---|
| G02 | 72,5 → 67,6 | aynı |
| G04 | 75,8 → 66,7 | aynı |
| P073 | 63,0 → 58,0 | aynı |
| P105 | 60,9 → 57,4 | aynı |
| G06 | 58,4 → 53,0 | aynı |
| G01 | 32,0 → 28,7 | aynı |
| G16 | 17,6 → 16,2 | aynı |
| P001, P013, P047, P091 | değişmedi (≤ 3 s) | aynı |

G02 aşamaları: bölge profili 8,5 → 5,9 s; düşey görünüş kutuları 6,0 → 4,0 s; bölge belgesi değişmedi (13 s: kopya ve ilk kutu hesabı burada). Bedel: G02 tepe RSS 2.192 → 2.327 MB (+135 MB; açılmış blok çocukları analiz boyunca tutulur). 128 pafta regresyonu bu dalda henüz koşmadı.

**Hedeflere uzaklık:** G02 tek analiz 72,9 s (oturum başı) → ≈ 66 s (≈ −%9; hedef −%50). Kalan büyük kalemler: bölge belgesi kopyası (9–13 s), DWG okuma zinciri (11–16 s), kayıt + doğrulama (8–10 s, dokunulmayacak), kiriş motoru (10–17 s).

## §80 Dönüşümlü ölçüm, tablo ömrü, DWG dönüşümünün yeniden kullanımı ve tam regresyon (2026-12-11)

Dal `deney/ortak-geometri`, uç `6ad8ddf` (tam pytest 3188 passed / 4 deselected); gönderilmedi, `main`'de motor kodu yok.

### 80.1 Dönüşümlü ölçüm (eski = `deney/etiket-olcek-ve-sca004`, yeni = §79.3 tablosu; her biri 3 koşu, tek tek, medyan)

| Pafta | Analiz süresi (s) | Fark | Tepe RSS (MB) | CPU/duvar | Takasa yazma |
|---|---|---|---|---|---|
| G02 | 72,2 → 67,3 | −%7 | 2.087 → 2.197 | 1,01 / 1,01 | 0 |
| G04 | 75,7 → 67,5 | −%11 | 1.780 → 2.238 | 1,01 / 1,01 | 0 |
| P073 | 62,2 → 57,7 | −%7 | 1.737 → 1.988 | 1,01 / 1,01 | 0 |
| G06 | 58,6 → 52,9 | −%10 | 1.688 → 1.901 | 1,01 / 1,01 | 0 |

Her paftada üç koşunun aralığı < 2 s; rapor SHA'sı 24 koşuda aynı. Tek çekirdek tam dolu; kazanç daha az işten gelir. Araç (özel): `dogrulama/rc_20261210/donusumlu_olc.sh`.

§79.3'ten sonraki hızlı regresyonda (v36) kazancın görünmemesinin nedeni bellek baskısı değildir: hızlı modda ağır paftaların çoğu birim kararında durur ve analiz edilmez; tam analiz edilen ikisinde kazanç vardı (G06 57,6 → 52,1 s; G02 analizi 72,6 → 68,7 s).

### 80.2 Tablonun ömrü

Tablo son okuyucusundan (bölge profili) hemen sonra, çıktı yazılıp doğrulama için yeniden okunmadan önce bırakılır (`geometri.kaynak_geometrisini_kapat`). Tek analizde tepe RSS artışı: G04 +458 → +44 MB, G02 +110 → +72 MB; süre kazancı ve rapor aynı. Çıktı doğrulaması değişmedi.

### 80.3 DWG dönüşümünün yeniden kullanımı

Tek analizde okuma zincirinde tekrar yoktur (bir dönüşüm, bir ayrıştırma). Tekrar, birim kararında duran paftanın kullanıcı seçiminden sonra yeniden analizindedir: regresyon sürücüsünde pafta başına beşe kadar dönüşüm. `dwg_okuyucu.donusum_onbellegini_ac(True)` (varsayılan KAPALI): kaynak dosyanın SHA-256'sı aynıysa yan sürecin son çıktısı yeniden kullanılır; tek kayıt tutulur. Yan süreç raporunun çözümlenmesi, envanter protokolü denetimi, ezdxf ayrıştırması ve kaynak/çıktı tür karşılaştırması HER analizde yeniden çalışır (testte sabit: yeniden kullanılan dönüşümde de kayıp tespiti hata verir; farklı baytta yeniden dönüştürülür). Özel regresyon sürücüsünde açıktır (`SCA_DONUSUM_ONBELLEGI=0` kapatır). CLI ve arayüze bağlanmadı.

Hedefli ölçüm (beş pafta, tam mod, aynı dal, kapalı → açık): kayıtlar aynı; 453 → 390 s.

### 80.4 Aşama sonu tam regresyon (128 pafta, tam mod, `--paralel 3`)

| Kayıt | Dal | Duvar saati | Analiz süreleri toplamı | En yüksek tepe RSS |
|---|---|---|---|---|
| `sonuclar_v38_deney_tam.jsonl` | `deney/etiket-olcek-ve-sca004` (`e79aceb`) | 1.040 s | 1.116 s | 2.504 MB |
| `sonuclar_v37_ortak_tam.jsonl` | `deney/ortak-geometri` (`6ad8ddf`) | 896 s | 953 s | 2.822 MB |

`tam_kars.py` (her analiz): 128 kayıtta 0 fark; kaynak dosyalar değişmedi; hata yok. Tam regresyon −%14. Tepe RSS tam modda +318 MB: aynı süreç bir paftayı birkaç kez analiz eder; düşürülmedi. Yeni kayıt tabanı `sonuclar_v38_deney_tam.jsonl` / `sonuclar_v37_ortak_tam.jsonl` (aynı içerik).

**Hedeflere göre:** tam regresyon ≈ 22 dk (önceki oturumlar) → 17 dk 20 s (deney dalı) → 14 dk 56 s (hedef 5–8 dk); G02 tek analiz 72,9 → 67,3 s (hedef −%50); ağır paftada hedefli doğrulama 53–68 s (hedef < 60 s). Ulaşılmadı.

### 80.5 Ayrı takip: H01 referans verisi

Motor işinden bağımsız açık madde (§79.1): bir çift kiriş işareti, aynı noktada iki düşey işaret (çevrede düşey eleman geometrisi yok), kiriş hattı üzerinde üç düşey işaret (kesinleşmedi), değerlendirilmemiş 30 fazla kiriş. Referans dosyası değiştirilmedi; düzeltilmiş kopya proje sahibinin değerlendirmesinden sonra üretilecek. Bu madde kapanana kadar H01 sonuçları “ham referansla” notuyla okunur ve motor bu referansa göre değiştirilmez.

## §81 Kod incelemesi: kopyalar, bellek, dönüşüm yeniden kullanımı, tekrar eden geometri, blok eksikleri, bakım (2026-12-11)

Makine düşük güçte olduğu için bu bölüm KOD OKUMASINA ve küçük hedefli testlere dayanır; gerçek pafta koşusu yapılmadı. “Okundu” = kod yolu okunarak görüldü, çalıştırılmadı; “şüphe” = doğrulanmadı. Tespit kuralları değiştirilmedi. Dal `deney/ortak-geometri`, uç `746c4dd` (hedefli 87 test geçti; TAM pytest ve gerçek pafta eşitliği BEKLİYOR).

### 81.1 Önem sırasına göre bulgular

**A. Sessiz yanlış koordinat/katman riski taşıyan blok yolları (okundu; sentetik yeniden üretim yapılmadı)**

| # | Yer | Girdi | Bugünkü davranış |
|---|---|---|---|
| A1 | `bolge._yapraklari_ac`, `profil._entity_occurrences.visit`, `aks.py` (iç içe `multi_insert`) | ölçekli blok içinde MINSERT | ezdxf `Insert.transform` satır/sütun aralığını ölçeklemez: 2. hücreden sonrası yanlış konumda |
| A2 | `geometri.blok_olaylari` → ezdxf `explode` | eşit olmayan ölçekli blok içinde 90° katı olmayan dönük INSERT | ezdxf iç INSERT'i kendisi patlatır: “0” katmanı dış INSERT'ten miras alınır, iç XCLIP/MINSERT/ATTRIB ve zincir kaydı atlanır |
| A3 | `bolge.add`, dört motor | görünmez (grup 60) nesne, dinamik blok görünürlük durumları | hiçbir yerde süzülmez; gizli geometri gerçek sayılır (AutoCAD'in bu biçimde sakladığı şüphe) |
| A4 | `perde._bilgi_uret` (yedek LWPOLYLINE yolu) | (0,0,-1) ekstrüzyonlu, dikdörtgen olmayan kapalı çoklu çizgi | ham OCS noktaları: konum x'te aynalı (sınıf `BELIRSIZ`) |
| A5 | `cizim_kume._parcalar` | aynalı blok içindeki TEXT/ATTRIB | mürekkep −x'e konur; küme kutusu ve küme ölçek önerisi etkilenebilir |
| A6 | `kiris._baglamsal_kaynak_indeksi` | ekstrüzyonlu HATCH | yol köşeleri `ocs()` olmadan okunur |
| A7 | `kolon` INSERT döngüsü, `birim._birim_kanitlari`, `profil`, `cizim_kume`, `bolge.tasiyici_insert_var_mi` | XCLIP'li blok, bölge seçilmemiş | kırpılmış geometri bütün okunur; bölge yolu aynı INSERT'i `xclip_desteklenmiyor` diye dışlar (tutarsız) |

Sessiz atlamalar: sabit ATTDEF metni kayıtsız düşer; `bolge` üst düzey ATTRIB'i hem “dışlandı” hem “okuma görünümünde” sayar; sınır kutusu olmayan/bölge dışı ATTRIB kayıtsız atlanır; MINSERT hücrelerinde hizalı ATTRIB'in hizalama noktası kaymaz. Tutarsız sınırlar: iç içe derinlik 16 (`bolge`, raporlu) / 8 (`profil`, sessiz) / 4 (`cizim_kume`, kutuya düşer); ölçek geçerlilik eşiği 1e-6 ↔ 1e-12, tekdüzelik payı 1e-12 ↔ 1e-9; MINSERT ızgarası `tasiyici_insert_var_mi` ve `cizim_kume`'de yalnız ilk hücre. `etiket_olcek._sekiller/_etiketler` yalnız modelspace okur (belgeli sınır).

Bunların hiçbiri bu turda düzeltilmedi: her biri tespit davranışını değiştirir ve sahibin manuel doğrulaması bekleniyor. Önce sentetik yeniden üretim testleri yazılacak (plan 81.3).

**B. Bellek ve nesne ömrü**

- B1 (DÜZELTİLDİ, `kat.KatPaftasi.__init__` birim durması): duran analiz nesnesine çağıran ulaşamaz; istisnanın izlemesi nesneyi, dolayısıyla ortak geometri tablosunu ve DWG'nin geçici dönüşüm dosyasını canlı tutuyordu. Regresyon sürücüsü sonraki 1–3 analizi bu `except` bloğunun içinde yapar. Artık durmadan önce tablo kapatılır, `close()` çağrılır. Tam moddaki +318 MB tepe farkının olası nedeni; GERÇEK PAFTADA ÖLÇÜLMEDİ.
- B2 (açık): aynı izleme kaynak ve bölge belgelerini de canlı tutar (eski dalda da böyle). Çözüm çağıran taraftadır: gerekli alanları alıp `except` bloğundan çıktıktan sonra yeniden analiz.
- B3 (açık): tek gözlü modül önbellekleri son paftanın aday listelerini analiz bitince de tutar, kilitsizdir: `kat._KIRIS_KUTU_ONBELLEGI`, `kiris._TASIYICI_KONTUR_ONBELLEK`, `kiris._KAPAK_DIZI_ONBELLEGI`, `profil._KIRIS_KUTU_ONBELLEGI`.
- B4 (açık): `bolge.add` blok yaprağı başına beş anahtarlı bir sözlük yazar (`_bolge_kaynak_insert`); yerleşim başına paylaşılan kayıt yeter.

**C. Bölge belgesi kopyaları (`bolge.bolge_belgesi_olustur`)**

- C1: blok yaprakları iki kez kopyalanır (ezdxf açarken üretir, `add` yeniden `copy()` eder). Yapraklar artık ortak tabloda paylaşıldığı için doğrudan devralınamaz; devralma ancak tablo yaprağın kendisini değil geometri özetini tutarsa mümkün.
- C2: `copy()` XDATA/uygulama verisini derin kopyalar; sade nesnede 1,6–4,7 µs, G02'de nesne başına ≈16 µs (fark için ek veri şüphe, ölçülmedi).
- C3: LINE dışı türlerde sınır iki kez hesaplanır (`_kesin_disarida`, ardından `ortak_sinir_kutusu`).
- C4: bölge verilmeyen ve taşıyıcı blok olmayan çizimde bölge belgesi hiç kurulmaz (doğru); kurulduğunda her nesne koşulsuz kopyalanır.

**D. DWG dönüşümünün yeniden kullanımı (denetlendi, dört açık kapatıldı)**

Anahtar artık kaynak baytları + okuyucu komutu; saklanan dosyanın SHA-256'sı her kullanımdan önce doğrulanır, uyuşmazsa kayıt silinir ve yeniden dönüştürülür; dönüşüm sırasında kaynak değiştiyse sonuç saklanmaz; kayıt kilitlidir; kapatılınca geçici klasör silinir (testte sabit). Çıktı denetimleri her analizde çalışmayı sürdürür. Kalan sınır: süreç zorla öldürülürse geçici klasör kalır (dönüşümün kendi klasörüyle aynı davranış). Varsayılan kapalı; CLI/arayüze bağlı değil.

**E. Motorlarda tekrar eden geometri (okundu; kazançlar tahmin, ölçülmedi)**

1. TEXT/MTEXT taraması analiz başına 10+ kez (`kiris.kirisleri_isle`, `_kapali_aks_sembolu_cevrimleri`, `_tekrarlanan_acik_cizim_sembolleri`, `_kaynak_etiket_eslesmeleri`, `_ayrik_kesit_notu_adaylarini_bagla`; `kat._dikey_semantik_haritasi` (iki kez), `_geometrik_perde_semantik_bagla`, `_dikey_semantik_etiketleri`; `baglam`, `cizim_baglam`; `perde._perde_etiketleri`, `perde_etiket._etiketler`, `kiris_etiket._etiketler`). Öneri: belgeye bağlı `geometri.metin_tablosu`; her tüketici kendi konum/metin okuma biçimini korumalı (üç farklı çapa kuralı var).
2. Kiriş etiketi kutuları etiket başına 2–4 kez (`_text_aabb_wcs`, `_text_yonlu_kutu_wcs`, `_text_kontrol_zarfi_wcs`); `_WcsKaynakCozucu` iki kez kurulur.
3. Aday sınır çizgileri beş kanıt fonksiyonunda yeniden çözülür (`_donati_detayi_baglam_kaniti`, `_merdiven_baglam_kaniti`, `_dis_cevre_kontur_kaniti`, `_beam_candidate_width`, `_tekrarlanan_dar_cizgi_alani_kaniti`); süzgeçleri farklıdır, yalnız ham okuma ortaklaşabilir.
4. `kat._dikey_semantik_haritasi` aynı kaynakta iki kez (`_geometrik_perde_semantik_bagla`, `_dikey_siniflandir`).
5. Kiriş–düşey kontur yakınlığı iki yerde (`kat._dikey_kiris_baglantilari`, `profil._beam_polygon_links`); `geometri.segment_poligon_mesafesi` her çağrıda halkayı yeniden hazırlar.
6. LINE uç topolojisi dört yerde (`kolon._dikdortgen_line_donguleri`, `perde._line_kapali_donguleri`, kirişteki iki sembol fonksiyonu).
7. Kapalı sınır çıkarımı aynı nesnede 2–4 kez (`perde._duz_kapali_noktalari`, `_hatch_geometry`).
8. `kirisleri_isle` aynı çoklu çizgi sorgusunu art arda iki kez yapar.
9. Bit bit aynı nokta–parça uzaklığı ve içinde-mi yardımcıları üç yerde tanımlı (yalnız bakım).
10. `kolonlari_isle` arayüz yolunda iki kez (`_temizle`, `_aks_uret`); ikincisi düzeltilmiş belgeyi görür, eşitliği kanıtlanmadan birleştirilemez.

**F. Bakım**

- `kiris.py` 6.608 satır (motorun %22'si); `_parcalari_ve_ciftleri_bul` 1.363 satır, 31 iç fonksiyon; `_kaynak_etiket_eslesmeleri` 864; `kirisleri_isle` 743 satır, 14 parametre. `aks.kaynak_akslari_oku` 999, `kolon.kolonlari_isle` 639, `profil._drawing_region_proposals` 615, `kat._dikey_siniflandir` 415, `KatPaftasi.__init__` 289 satır/15 parametre (birim kapısı ve öneriler kurucunun içinde).
- Fonksiyon içi içe aktarmayla gizlenen döngü: `etiket_olcek` ↔ `plan_bolge` ↔ `cizim_baglam` ↔ `cizim_kume`.
- Özel adlar fiilen ortak arayüz: `kolon._hatch_kolon_olculeri`, `kolon._dikdortgen_line_donguleri`, `katman._siniflandir`, `perde._duz_kapali_noktalari`, `plan_bolge._basliklar/_sade/_PAY`.
- Ölçek/durma karar yolunda sessiz geniş istisna yakalama: `kat.py` (öneri blokları), `etiket_olcek.py`, `kiris.py` düşey görünüş bağlamı. Programlama hatası “öneri yok” gibi görünür. Toplam 83 geniş yakalama, 55'i kayıtsız.
- Hiç başvurulmayan adaylar (ad eşleşmesiyle): `cizim_baglam.dusey_gorunuste`, `etiket_olcek._desteklenmeyen_kapali_olcek_destegi`, `kolon.kolon_cakisik_mi`, `ortak.kiris_ciftle`, `profil._point_on_segment/_point_in_ring/_segments_intersect`. Silinmedi.
- `pafta/` → `gui/` bağımlılığı yok; `gui/` özel ad kullanmıyor.

**G. Referans verisi (hafif kontrol)**

P047 düzeltilmiş referansında çift işaret yok. G09 referansında (kapsam dışı pafta) bir olası çift kiriş işareti: 0,60 m ve 0,66 m'lik iki işaret, eksen kayması 5,7 cm. Dosya değiştirilmedi. H01 maddesi §80.5'te.

### 81.2 Bu turda yapılan küçük düzeltmeler (yalnız deney dalı)

B1 ve D. Hedefli testler: `test_kaynak_geometri_tablosu.py`, `test_dwg_okuyucu.py` (iki yeni test) ve ilgili beş dosya, 87 geçti.

### 81.3 Büyük işler için plan (uygulanmadı)

1. Blok eksikleri (A1–A7): her biri için önce beklenen WCS koordinatını elle hesaplayan sentetik test; sonra tek bir ortak blok gezgini (`geometri.blok_olaylari` üstünde: derinlik/döngü, XCLIP, MINSERT, görünmezlik, tekdüzelik kuralları tek yerde). Güvenli yön: bilinmeyen durumda raporlu dışlama. Tespit davranışını değiştirir → manuel doğrulamadan sonra, 128 pafta eski/yeni ile.
2. Metin tablosu (E1, E2, E4): davranış koruyan; ölçüt rapor SHA eşitliği (11 pafta), sonra tam regresyon.
3. Aday sınır çizgisi ve halka hazırlığı (E3, E5): aynı ölçüt.
4. Bölge belgesi (C1–C3, B4): tablo yaprak yerine özet tutacak biçimde değişirse çift kopya kalkar; önce G02 üzerinde ek veri payı ölçülür.
5. Bellek (B2, B3): sürücüde yeniden analizin `except` dışına alınması; analiz sonunda önbellek sıfırlama.
6. Bakım: `_parcalari_ve_ciftleri_bul` iç fonksiyonlarının durum nesnesiyle modül düzeyine çıkarılması; özel ortak adların açık arayüze taşınması; sessiz yakalamaların rapora not düşmesi. Hepsi rapor eşitliğiyle.

## §82 Blok/koordinat bulgularının sentetik kanıtı ve tasarımlar (2026-12-11)

Ağır koşu yok; tespit kuralı değişmedi. Dal `deney/ortak-geometri`, uç `107e18d` (yalnız yeni test dosyaları). Buradaki her sonuç SENTETİK çizimdendir; gerçek paftalarda bu girdilerin ne sıklıkta bulunduğu ÖLÇÜLMEDİ.

### 82.1 Yeniden üretim testleri

`testler/test_blok_koordinat_bulgulari.py`: her durum, doğru cevabı kuruluşundan bilinen küçük bir çizim kurar ve (beklenen, bulunan) döndürür. `test_bugunku_davranis` motorun bugünkü sonucunu sabitler; `test_beklenen_dogru_sonuc` doğru cevabı ister ve motorun yanlış olduğu durumlar katı `xfail`dir (yalnız `AssertionError` sayılır): bir durum düzeldiği gün test, işareti güncellenene kadar kırılır. 18 durum: 17'si yeniden üretildi, 1'i üretilemedi.

| Durum | Sınıf | Beklenen (kuruluştan) | Motorun bugünkü sonucu |
|---|---|---|---|
| a1 ölçekli (2×) blok içinde 1×3 MINSERT, aralık 10 | GERÇEK HATA | hücreler x = 0, 20, 40 | 0, 10, 20 (`bolge`, `profil` aynı) |
| a2 (2, 1) ölçekli blok içinde 30° dönük iç blok, birim çizgi | GERÇEK HATA (ezdxf 1.4.5 hata vermeden yanlış INSERT üretiyor) | uç (1,7321; 0,5) | (1,9215; 0,5547): boy 1,80 yerine 2,00 |
| a3 dört görünür + bir görünmez (grup 60) kolon | GERÇEK HATA | 4 kolon | 5 kolon |
| a4 (0,0,−1) ekstrüzyonlu L biçimli kapalı çoklu çizgi, perde yedek yolu | GERÇEK HATA | kutu x 10…16 | x −16…−10 |
| a5 aynalı TEXT, küme mürekkebi | GERÇEK HATA | çapa x = +100 | x = −100 |
| a6 aynalı HATCH, kiriş bağlam dizini | GERÇEK HATA | x 10…13 | x −13…−10 |
| a7 tek kolonu XCLIP sınırı dışında kalan blok + dört kolon | GERÇEK HATA | 4 kolon ya da kolon bulgusunda bildirim | 5 kolon, kolon bildirimi yok (yalnız perde bulgusu) |
| b1 sabit ATTDEF etiketi | DESTEKLENMEYEN, kayıtsız | izlenebilirlikte kayıt | kayıt yok |
| b2 tek ATTRIB | TUTARSIZLIK | tek kayıt | hem “dışlandı” hem “okuma görünümünde” |
| b3 MINSERT ikinci hücresinde hizalı ATTRIB (ezdxf) | GERÇEK HATA (kütüphane) | hizalama x = 1015 | 15 |
| b4 1×3 MINSERT kolon bloğu, taşıyıcı kararı | TUTARSIZLIK | bölge 3 ayak izi alır → taşıyıcı | `tasiyici_insert_var_mi` = False (yalnız ilk hücre) |
| b5 aynı MINSERT, küme mürekkebi | GERÇEK HATA | en sağ x = 1030 | 30 |
| b6 on seviye iç içe blok | TUTARSIZLIK | bölge 1, envanter 1 | bölge 1, envanter 0 (sessiz) |
| b7 1e-8 ölçek, üst düzey ↔ bir seviye içeride | TUTARSIZLIK | aynı karar | üstte `gecersiz_insert`, içeride alınır |
| b8 eşit olmayan ölçekte yaylı kapalı çoklu çizgi | DESTEKLENMEYEN | parçalar kaynak çizgiyi adlandırır | kaynak kimliği `None`; kontur 3 ayrı LINE + dışlanan ELLIPSE |
| b9 MINSERT hücreleri, envanter | TUTARSIZLIK | 3 ayırt edilebilir kayıt | 3 özdeş kayıt (yerleşim kimliği yok) |
| b10 blok içinde 8 etiketli kolon, etiket ölçeği | DESTEKLENMEYEN (belgeli) | `ONERI` | `YETERSIZ` |
| c1 beş aynalı kolon karesi: birim kanıtı ve kolon motoru | YENİDEN ÜRETİLEMEDİ | 5 ve 5 | 5 ve 5 (§81'deki şüphe bu girdide yok) |

a2 ve b3 kütüphane davranışıdır: SCA `Insert.transform`/`multi_insert` sonucuna güvendiği için hatayı taşır. a3'ün AutoCAD'deki karşılığı (dinamik blok görünürlük durumlarının bu bayrakla saklandığı) doğrulanmadı; bayrağı taşıyan nesnenin çizimde görünmediği kesindir.

### 82.2 Ortak blok gezgini (tasarım; uygulanmadı)

Bugün on ayrı yer blok açar ve kuralları ayrıdır (derinlik 16/8/4/1; XCLIP yedi yerden üçünde; MINSERT iki yerde yalnız ilk hücre; ölçek eşiği 1e-6/1e-12; görünmezlik hiçbirinde). Hedef tek modül, `pafta/blok_gezgini.py`:

- **Çekirdek:** iç INSERT'ler `Insert.transform` ile DEĞİL, blok tanımları üzerinde biriktirilen `Matrix44` ile gezilir; yaprak, birikmiş matrisle bir kez dönüştürülür. MINSERT hücre ötelemesi referansın kendi eksenlerinde hesaplanıp üst matrisle çarpılır (a1, a2, b3 kökten kalkar).
- **Çıktı:** `Yaprak(nesne_wcs, etkin_katman, kaynak_handle, insert_zinciri, yerlesim=(satır, sütun)…, tekduze, matris)` ve `Atlanan(kaynak, neden_kodu, zincir)` olayları. Hiçbir şey sessiz düşmez.
- **Tek politika nesnesi:** derinlik/döngü sınırı (16), ölçek geçerliliği (x, y, z tek eşik), eşit olmayan ölçek (metin okunmaz; yay/çember raporlu dışlanır, kaynak kimliği korunur), XCLIP (raporlu dışlama; kırpma uygulanmaz), görünmez nesne (raporlu dışlama), ATTRIB/sabit ATTDEF (olay olarak verilir), “0” katmanı ve BYBLOCK mirası.
- **Paylaşım:** blok tanımı başına yaprak listesi blok koordinatında bir kez kurulur; referans başına yalnız matris uygulanır. `geometri.KaynakGeometri` bu listeyi tutar (bugün referans başına tutuyor).
- **Tüketiciler ince uyarlayıcı olur:** `bolge` (hedefe kopya + izlenebilirlik), `profil._entity_occurrences` (envanter), `cizim_kume` (mürekkep), `bolge.tasiyici_insert_var_mi`, sonra tek seviye açan `kolon`, `perde`, `kiris`, `birim`, `aks`.
- **Geçiş:** (1) gezgin + 82.1 durumlarının gezgin düzeyinde doğru sonuç testleri; (2) gölge kip: desteklenen girdilerde eski açıcıyla yaprak yaprak eşitlik (rastgele üretici + mevcut testler); (3) tüketiciler birer birer, her biri 11 paftada rapor SHA eşitliği ve aşama sonunda tam regresyon; (4) davranış değiştiren 17 durum tek tek, sahibin manuel doğrulamasından sonra, her biri için 128 pafta eski/yeni farkı açıklanarak.
- **Risk:** (3) adımına kadar rapor aynı kalmalıdır; fark çıkarsa gezgin değil uyarlayıcı düzeltilir. Güvenli yön: emin olunmayan girdi raporlu dışlanır, tahmin edilmez.

### 82.3 Ortak yazı tablosu ve geometri dizini (tasarım; uygulanmadı)

- **`geometri.metin_tablosu(doc)`:** modelspace sırasıyla TEXT/MTEXT başına bir satır: nesne, handle, katman, tür, ham metin; tembel alanlar: düz metin (`plain_text`), üç ayrı çapa (genel WCS, hizalama noktalı, kirişin kendi kuralı: bunlar BİRLEŞTİRİLMEZ, her tüketici bugünkü kuralını seçer), eksen kutusu, yönlü kutu, kontrol zarfı. Çapa üzerinde ızgara dizini. On üç tarama yeri tabloyu okur; kiriş etiketi kutuları etiket başına bir kez hesaplanır.
- **`CizimDizini`:** türe göre sıralı nesne listeleri (birleşik sorgular için modelspace sırası saklanır), LINE uç kayıtları, kapalı sınır belleği, tek ızgara uygulaması.
- **Ömür:** kaynak belge salt okunurdur: tablo analiz başında açılır, sonunda kapatılır (`KaynakGeometri` gibi). Analiz belgesi motorlar arasında değişir (kolon siler/kapatır; kiriş siler, uç yakalar, aks çizgisi ekler): dizin aşama numarası taşır, değiştiren aşama numarayı artırır, eski numaralı okuma yeniden kurar. Kimlik (`id`) anahtarı yalnız tablo nesneyi canlı tutuyorsa kullanılır.
- **Ölçüt:** davranış koruyan; 11 paftada rapor SHA eşitliği, sonra tam regresyon. Kazanç ölçülmeden yazılmaz.

### 82.4 Modül önbelleklerinin yaşam döngüsü

| Önbellek | Anahtar / geçerlilik | Boşaltma | Sorun |
|---|---|---|---|
| `kat._KIRIS_KUTU_ONBELLEGI` | liste kimliği + `is` | yalnız sonraki farklı listede | liste yerinde değişirse fark edilmez; analiz bitince kalır |
| `kiris._TASIYICI_KONTUR_ONBELLEK` | liste `is` + eleman kimlikleri | sonraki farklı listede | elemanın niteliği değişirse fark edilmez; kalır |
| `kiris._KAPAK_DIZI_ONBELLEGI` | liste kimliği + `is` | sonraki listede | kalır |
| `kiris._YEREL_METIN_YOLLARI` | yazı tipi/metin anahtarı | boyut/bütçe sınırında | süreç boyu; sınırlı |
| `profil._BOLGE_ONERI_ONBELLEGI` | (belge kimliği, nesne sayıları) + zayıf başvuru | anahtar değişince | sayıyı değiştirmeyen düzenleme fark edilmez; her okumada derin kopya |
| `profil._KIRIS_KUTU_ONBELLEGI` | liste `is` | profil sonunda sıfırlanır | sorun yok |
| `dwg_okuyucu._DONUSUM_ONBELLEGI` | §81 D | kapatınca | kilitli tek önbellek |

Kanıt (`testler/test_onbellek_yasam_dongusu.py`): kapatılmış ve bırakılmış küçük bir analizin belgesi bellekte kalır (katı `xfail`); beş önbellek boşaltılınca serbest kalır (geçen test): tutan başka bir şey yoktur. Hiçbiri kilitli değildir; aynı süreçte iki analiz aynı anda koşarsa birbirinin girdisini ezer (sonuç doğru kalır, çünkü kimlik denetimi yeniden kurdurur; kazanç kaybolur).

Plan: önbellekler analiz ömürlü tek bir bağlam nesnesine taşınır (`KatPaftasi` kurar, `temizle`/`aks` sonunda ve `close()`'da boşaltır); ara adım olarak `pafta.onbellek.bosalt()` analiz sonunda çağrılır. Davranış koruyan.

### 82.5 `kiris._parcalari_ve_ciftleri_bul` (1.363 satır) sorumlulukları ve bölme planı

Girdi: çizgiler, handle'lar, ayar, kolon merkezleri, destek çizgileri, katmanlar, kaynak kiriş etiketleri. Çıktı: `(axes, sources, remaining, eşleşen parça sayısı, analysis_sources)`. 23 iç fonksiyon doğrudan gövdededir; hiçbiri `nonlocal` kullanmaz (hepsi dış değişkenleri yalnız okur ya da sözlük/küme içeriğini değiştirir): taşıma mekaniktir.

| Aşama | Satırlar | Sorumluluk | İç fonksiyonlar |
|---|---|---|---|
| 0 Kurulum | 53–65 | tolerans, genişlik sınırları, gruplar | `check_cancel` |
| 1 İlkel geometri | 66–96 | doğrultu, iki parça arası ilişki | `geometry`, `relation` |
| 2 Genişlik etiketi kanıtı | 98–160 | etiketin genişliği desteklemesi | `label_supports_width` |
| 3 Doğrusal parça birleştirme | 165–228 | birleşim-bul, uç ızgarası | `find`, `union` |
| 4 Birleştirme vetoları | 230–771 | T birleşiminde sınır devamı, ayrı etiketli parçalar, kesit destekli devam | `section_labels_for_support`, `t_birlesiminde_sinir_devami`, `labels_for_layer`, `labels_near`, `ayri_kiris_etiketi_olan_parcalar`, `witness_groups_near`, `section_supported_fragment_continuation` |
| 5 Boşluk köprüleme | 775–950 | boşluk ızgarası, parça grupları | (gövde) |
| 6 Uç kapakları | 952–1039 | T kapağı, tek kolonla destek | `t_birlesim_kapagi_destekli`, `cap_tek_kolonla_geometrik_destekli` |
| 7 Çift adayları ve kenarlar | 1041–1230 | aday çiftler, kısmi açıklık, içerilen parça | `candidate_group_pairs`, `section_label_supports_partial_span`, `section_supports_contained_fragment_pair` |
| 8 Çakışma çözümü | 1232–1296 | tercih edilen kenarlar | `touching_count`, `endpoint_caps`, `supported_center`, `connected_caps` |
| 9 Tanık kapaklar ve seçim | 1298–1398 | kapak ızgarası, çift seçimi | `cap_candidates` |
| 10 Ortak ray ve çıktı | 1400–1412 | `_shared_rail_pairs`, ölçüm | — |

Bölme yöntemi (davranış değiştirmeden):
1. Önce altın kayıt: rastgele sentetik girdilerde (mevcut `tools/parallel_beam_audit.py` aileleri + etiketli/parçalı kirişler) fonksiyonun beş çıktısının özeti kaydedilir; her adımdan sonra aynı özet istenir.
2. Paylaşılan durum için `_EslestirmeDurumu` (alanlar: girdiler, `tol`, `en_min/en_max`, `groups`, ızgaralar, üç bellek sözlüğü). İç fonksiyonlar `d` parametresi alan modül düzeyi fonksiyonlara tek tek taşınır; sıra: saf olanlar (`geometry`, `relation`, `labels_near`, `connected_caps`), sonra etiket kanıtları, sonra vetolar, en son gövde blokları (aşama 5, 7–9) ayrı fonksiyonlara.
3. Her taşıma ayrı commit; ölçüt: altın kayıt + kiriş testleri + 11 paftada rapor SHA eşitliği; aşama sonunda tam regresyon. Hız farkı ölçülür (iç fonksiyon → nitelik erişimi küçük yavaşlama getirebilir; sıcak döngülerde yerel değişkene alınır).
4. Dosya bölünmesi en son: `kiris_eslestirme.py` (bu fonksiyon), `kiris_etiket_esleme.py` (`_kaynak_etiket_eslesmeleri`), `kiris_baglam.py` (kanıt fonksiyonları); `kiris.py` yalnız `kirisleri_isle` ve dışa açık adları tutar.

### 82.6 Uygulama sırası

| Sıra | İş | Tespit davranışı | Ön koşul |
|---|---|---|---|
| 1 | Tam pytest + 11 paftada eşitlik + tam modda bellek ölçümü (bekleyen doğrulama) | aynı | makine uygun |
| 2 | Önbelleklerin analiz sonunda boşaltılması (82.4) | aynı | 1 |
| 3 | Yazı tablosu, sonra aday çizgi/halka paylaşımı (82.3) | aynı | 1 |
| 4 | Blok gezgini çekirdeği + gölge kip (82.2 adım 1–2) | aynı (bağlı değil) | — |
| 5 | Kiriş fonksiyonu: altın kayıt, sonra taşıma (82.5) | aynı | 1 |
| 6 | Tüketicilerin gezgine bağlanması (82.2 adım 3) | aynı | 4, tam regresyon |
| 7 | 17 durumun düzeltilmesi (82.2 adım 4) | DEĞİŞİR | sahibin manuel doğrulaması + onayı |

## §83 Önbellek deposu, yazı tablosu, blok gezgini çekirdeği, üç koordinat düzeltmesi (2026-12-11)

Dal `deney/ortak-geometri`, uç `c46f4b5`. Yalnız sentetik testler: tam paket 3213 passed / 4 deselected / 14 xfailed (≈ 64 s, tek çekirdek). GERÇEK PAFTA KOŞUSU YOK: 83.1–83.2 için 11 paftada rapor SHA eşitliği, 83.4 için 128 pafta eski/yeni karşılaştırması BEKLİYOR. `main`'de motor kodu yok.

### 83.1 Analiz ömürlü önbellek deposu (`pafta/onbellek.py`; davranış koruyan)

Beş önbellek (`kat._KIRIS_KUTU_ONBELLEGI`, `kiris._TASIYICI_KONTUR_ONBELLEK`, `kiris._KAPAK_DIZI_ONBELLEGI`, `profil._BOLGE_ONERI_ONBELLEGI`, `profil._KIRIS_KUTU_ONBELLEGI`) `yuva(ad, varsayılan)` üzerinden okunur. `KatPaftasi.temizle/aks_uret` kendi deposunu `analiz_baglami(depo)` ile etkinleştirir; depo nesneye aittir (temizle → aks geçişinde bölge önerileri yeniden hesaplanmaz) ve `close()` ile boşalır. Depo `ContextVar`'dadır: aynı anda koşan analizler birbirinin girdisini görmez. Analiz bloğu dışında doğrudan çağrılan motor fonksiyonları eski modül sözlüklerini kullanır (davranış aynı).

`testler/test_onbellek_yasam_dongusu.py` (5 test): kapatılan analizin belgesi bellekten çıkar ve modül düzeyinde hiçbir şey kalmaz; iki geçiş aynı depoyu kullanır; hata ve iptalde bağlam kapanır; iç içe blok dış depoyu paylaşır; iki iş parçacığındaki eşzamanlı analiz ayrı depo kullanır ve aynı sonucu verir. §82.4'teki katı `xfail` kalktı.

### 83.2 Ortak yazı tablosu (`geometri.metin_tablosunu_ac`, `metin_sorgusu`, `mtext_duz_metni`; davranış koruyan)

Tablo, aynı çağrıların sonucunun belleğidir: kayıtlı modelspace için `query("TEXT MTEXT")`/`query("TEXT")` listesi ve MTEXT düz metni bir kez üretilir. Her tüketici kendi süzgecini, metin biçimini (ham/düz) ve çapa kuralını korur; çapalar tabloya ALINMADI. Yalnız analizin değiştirmediği çizim kaydedilir: `KatPaftasi`, analiz bir kopya üzerinde çalışıyorsa (`kaynak_doc is not doc`) kaynak çizimi kaydeder; kopya yoksa analiz belgesi kendi kaynağıdır, motorlar onu değiştirir ve tablo açılmaz. Kayıtsız modelspace ve analiz dışı çağrı doğrudan sorgulanır.

Bağlanan tüketiciler: `kiris` (`_ayrik_kesit_notu_adaylarini_bagla`, `_kaynak_etiket_eslesmeleri`, `_kapali_aks_sembolu_cevrimleri`, `_tekrarlanan_acik_cizim_sembolleri`, `kirisleri_isle`, `_etiket_metni`) ve `kat` (`_dikey_semantik_haritasi`, `_geometrik_perde_semantik_bagla`, `_dikey_semantik_etiketleri`). Bağlanmayanlar (analiz belgesini ya da başka zamanda okuyanlar): `baglam`, `cizim_baglam`, `perde`, etiket modülleri, `etiket_olcek`, `plan_bolge`, `olcu_ipucu`.

`testler/test_metin_tablosu.py` (5 test): aynı nesneler aynı sırada, tarama ve düz metin çözümü bir kez; başka çizim tablodan hiç okunmaz; analiz dışında doğrudan okunur; bölgeli iki sentetik analizde tablo açık/kapalı rapor JSON'u aynı; kopya yokken tablo açılmaz. KAZANÇ ÖLÇÜLMEDİ.

### 83.3 Blok gezgini çekirdeği (`pafta/blok_gezgini.py`; motorlara BAĞLI DEĞİL)

`modelspace_yapraklari(doc)`, `blok_yapraklari(ref)`, `hucre_matrisleri(ref)`, `matris_ozeti(m)`, `Politika`, `Yaprak`, `Atlanan`. İç INSERT nesnesi hiç dönüştürülmez; blok TANIMLARI gezilir ve yol başına tek matris biriktirilir: `M(yol) = M(en içteki) @ … @ M(en üstteki)` (ezdxf satır vektörü kuralı). Yaprak bir kez kopyalanır ve bir kez dönüştürülür. MINSERT hücresi = referans matrisi, ardından referansın OCS'sinde dönmüş ama ölçeklenmemiş hücre ötelemesi; üst matris ondan sonra uygulanır. ATTRIB'in ekleme ve hizalama noktası hücreyle birlikte kayar. Tekdüzelik ve ayna, birikmiş matristen okunur (eksen görüntülerinin boyu ve dikliği, yönelim işareti): dönme + eşit olmayan ölçeğin ürettiği kayma “tekdüze değil” olur.

Hiçbir şey sessiz düşmez: görünmez nesne/referans, XCLIP, okunamayan kırpma, geçersiz ölçek (x, y, z tek eşik), döngü/derinlik (16), çok büyük MINSERT ızgarası, sabit ATTDEF, eşit olmayan ölçekte dönüştürülemeyen yay/çember `Atlanan(neden)` olarak ve kaynak kimliğiyle verilir. Her `Yaprak`: etkin katman (“0” mirası her seviyede), tanımdaki nesnenin handle'ı, üstten içe referans handle zinciri, seviye başına (satır, sütun).

Doğrulama (`testler/test_blok_gezgini.py`, 9 test):
- **Bağımsız hesap:** ezdxf matrisi kullanmayan saf Python karşılaştırıcı, DXF tanımını referans referans uygular (taban noktası, ölçek, Z dönmesi, hücre ötelemesi, ekleme noktası, ±Z ekstrüzyon). 600 rastgele zincir (derinlik 1–4; ölçek 0,01…100, eksi işaretli; eşit ve eşit olmayan; rastgele dönme; (0,0,−1) ekstrüzyon; her seviyede MINSERT olabilir): bütün hücrelerin uç noktaları 1e-9 göreli payla aynı; katman mirası, kimlik zinciri, ayna bayrağı beklenenle aynı.
- **Yan yana (eski altyapı `bolge._yapraklari_ac`):** tekdüze ölçek ve yalnız üst düzey MINSERT içeren 300 rastgele çizimde çizgiler ve katmanlar aynı. Kanıtlı iki hatada (ölçekli blok içi MINSERT; eşit olmayan ölçekte dönük iç blok) yeni gezgin bağımsız hesapla aynı, eski altyapı farklı.
- Politika, derinlik sınırı, MINSERT hücre kuralı, hizalı ATTRIB, matris özeti ayrı testlerde.

Sınır: karşılaştırıcı yalnız ±Z ekstrüzyonu kapsar (eğik düzlem sınanmadı); yan yana karşılaştırma LINE üzerindendir (çoklu çizgi, tarama, yazı yaprakları için eski/yeni eşitliği henüz sınanmadı); gezgin hız için ölçülmedi.

### 83.4 Üç yerel koordinat düzeltmesi (DAVRANIŞ DEĞİŞTİRİR; ayrı commit `c46f4b5`)

Sahibin 2026-12-11 izniyle (matematiksel olarak kanıtlı koordinat hataları; taşıyıcı sınıflandırması değişmez):
- `perde._bilgi_uret` yedek LWPOLYLINE yolu: köşeler OCS'den WCS'ye çevrilir (sınıf yine `BELIRSIZ`).
- `cizim_kume._parcalar`: TEXT/ATTRIB noktası ve yönü OCS'den WCS'ye çevrilir (MTEXT zaten WCS).
- `kiris._baglamsal_kaynak_indeksi`: HATCH sınır köşeleri ve kenar uçları OCS'den WCS'ye çevrilir.

Olağan düzlemdeki (ekstrüzyon (0,0,1)) nesnelerde kod yolu aynı sayıları üretir. Üç durum artık olağan regresyon testidir. Gerçek paftalardaki etkisi ÖLÇÜLMEDİ: aynalı blok içi yazılar küme kutularını, dolayısıyla küme ölçek önerilerini değiştirebilir; 128 pafta karşılaştırmasında her fark açıklanmadan kabul edilmez.

DÜZELTİLMEYEN kanıtlı hatalar: ölçekli blok içi MINSERT, eşit olmayan ölçekte dönük iç blok, hizalı ATTRIB, MINSERT küme mürekkebi: çözümleri gezginin tüketicilere bağlanmasıdır (henüz bağlanmadı). Görünmez kolon ve XCLIP dışındaki kolon: sayımı/sınıfı değiştirir, yoruma açık; sahibin kararı bekleniyor. `testler/test_blok_koordinat_bulgulari.py`: 4 geçen, 14 katı `xfail`; yanlış değeri doğru sayan test kalmadı.

### 83.5 `kiris._parcalari_ve_ciftleri_bul` aşamalı geçiş planı (uygulanmadı)

Kural: her adım tek commit, tek tür değişiklik; hiçbir adımda koşul, eşik, sıra ya da yuvarlama değişmez.

| Adım | İş | Kabul ölçütü |
|---|---|---|
| 0 | Altın kayıt aracı (`tools/` altında): §82.5'teki 11 aşamayı tetikleyen rastgele sentetik girdiler (paralel çift, parçalı ray, T birleşimi, etiketli/etiketsiz, kesit notlu, ortak raylı; tohumlu, ≥ 2.000 girdi) için beş çıktının SHA-256 özeti dosyaya yazılır | araç iki kez koşunca aynı özet |
| 1 | `_EslestirmeDurumu` (`slots`): girdiler, `tol`, `en_min`, `en_max`, `groups`, `origin_x/y`, ızgaralar, üç bellek sözlüğü; fonksiyon yerel değişkenlerini bu nesneden okur | altın kayıt aynı; kiriş testleri |
| 2 | Saf yardımcılar modül düzeyine: `geometry`, `relation(d, …)`, `labels_near`, `connected_caps`, `endpoint_caps` | aynı |
| 3 | Etiket kanıtları: `label_supports_width`, `section_labels_for_support`, `labels_for_layer`, `section_label_supports_partial_span`, `section_supports_contained_fragment_pair` | aynı |
| 4 | Vetolar: `t_birlesiminde_sinir_devami`, `ayri_kiris_etiketi_olan_parcalar`, `witness_groups_near`, `section_supported_fragment_continuation` | aynı |
| 5 | Kapaklar ve adaylar: `t_birlesim_kapagi_destekli`, `cap_tek_kolonla_geometrik_destekli`, `candidate_group_pairs`, `supported_center`, `cap_candidates`, `touching_count` | aynı |
| 6 | Gövde blokları ayrı fonksiyonlara: parça birleştirme (165–228), boşluk köprüleme (775–950), kenar kurma (1115–1230), çakışma çözümü (1232–1296), tanık seçimi (1298–1398) | aynı + 11 paftada rapor SHA + G02 süresi (yavaşlama > %2 ise sıcak döngüde yerel değişkene alınır) |
| 7 | Dosya bölme: `kiris_eslestirme.py`; `kiris.py` eski adları yeniden dışa verir | aynı + tam regresyon (aşama sonu) |

Adım 0–5 yalnız sentetik testle yürütülebilir; adım 6'nın sonu ve adım 7 gerçek pafta ölçümü ister. `check_cancel`, `find`, `union` küçük kapanışlar olarak yerinde kalabilir. `_shared_rail_pairs` zaten modül düzeyindedir ve `relation`, `witness_groups_near` kapanışlarını parametre alır; adım 2 ve 4'te imzası güncellenir.

### 83.6 Ağır doğrulama bekleyen noktalar (burada duruldu)

1. 83.1–83.2 (davranış koruyan, commit `91bd9b4`): 11 paftada `esit_kos.py` rapor SHA eşitliği; tam modda bellek tepesi; yazı tablosunun süre etkisi.
2. 83.4 (davranış değiştiren, commit `c46f4b5`): 128 pafta eski/yeni, her farkın açıklaması; `tools/scale_risk_audit.py` (küme önerileri etkilenebildiği için).
3. Gezginin tüketicilere bağlanması: önce çoklu çizgi/tarama/yazı yaprakları için yan yana eşitlik, sonra 11 pafta + tam regresyon.

## §84 Görünmez nesneler, kırpma sınıflandırması, gezgin uyarlayıcıları ve bekleyen hataların takibi (2026-12-11)

Dal `deney/ortak-geometri`, uç `c6b8a23`. Yalnız sentetik testler: tam paket 3244 passed / 4 deselected / 12 xfailed. GERÇEK PAFTA KOŞUSU YOK. `main`'de motor kodu yok.

### 84.1 Görünmez nesneler (sahip kararı; DAVRANIŞ DEĞİŞTİRİR; commit `d157ea6`)

`pafta/gorunmez.py`: grup 60 değeri tam 1 olan nesneler çizim yüklenir yüklenmez modelspace'ten ve blok tanımlarından AYRILIR (silinmez; belge veritabanında kalır) ve birim kanıtı dahil hiçbir motor tarafından okunmaz. Görünmez blok referansı gösterdiği her şeyle birlikte ayrılır; blok tanımındaki görünmez nesne o bloğun bütün referanslarında sayılmaz; görünür referansın görünmez ATTRIB'i ayrılır. Çıktı yazılmadan önce nesneler geri bağlanır (çıktı, kaynağın tuttuğu her şeyi tutar), sonra yeniden ayrılır (temizle → aks geçişi). İşareti okunamayan ya da 0 olan nesne yerinde kalır; katmanın kapalı/dondurulmuş olması bu mekanizma değildir ve dokunulmadı.

Rapor: `GORUNMEZ_NESNE_DISLANDI` bulgusu (adet, tür sayımı, en çok 1.000 kayıt: tür, handle, katman, yer = `MODEL` ya da `BLOK:<ad>`, blok adı). Görünmez nesnesi olmayan çizimde bulgu yoktur ve rapor aynı kalır.

`testler/test_gorunmez_nesneler.py` (7 test): görünmez kolon sayılmaz ve çıktıda görünmez olarak durur; görünmez referansın alt nesneleri sayılmaz, aynı bloğun görünür referansı sayılır; blok tanımındaki görünmez nesne iki referansta da sayılmaz ve sonuç o nesnenin hiç olmadığı çizimle aynıdır; görünmez TEXT/MTEXT/ATTRIB ayrılır, geri konur, işlem yinelenebilir; yalnız kesin işaret dışlar; iki geçiş ve bölge kopyası yolu.

Sınır: çıktıda geri bağlanan nesneler modelspace sonuna eklenir (sıra değişir). AutoCAD'in dinamik blok görünürlük durumlarını bu işaretle sakladığı doğrulanmadı; kural yalnız işaretin kendisine bakar.

### 84.2 Kırpma (XCLIP) altında blok kolonları (sahip kararı; DAVRANIŞ DEĞİŞTİRİR; commit `d157ea6`)

`pafta/kirpma.py`: `kirpma_siniri(ref)` sınırı WCS çokgeni olarak verir ya da `KIRPMA_YOK` (kırpma yok ya da XCLIP kapalı: referans bütün gösterilir) / `COZULEMEDI` (okunamayan süzgeç, ters kırpma, kırpılmış MINSERT, dejenere sınır). `kutu_durumu(kutu, çokgen)`: sınırın hiçbir kenarı elemanın eksen kutusuna (1e-9 göreli payla genişletilmiş) değmiyorsa kutu tümüyle bir yandadır: merkezi içerideyse `ICERIDE`, değilse `DISARIDA`; değiyorsa `KISMEN`. Hata hep “belirsiz” yönündedir (eğik elemanın kutusu sınırı kesiyorsa `KISMEN`).

`kolon._kirpmaya_gore_ayikla` (blok kolon adayları sayılmadan önce): `ICERIDE` sayılır; `DISARIDA` sayılmaz (`KOLON_XCLIP_DISINDA`); `KISMEN` kolon olarak sayılmaz ve belirsiz bildirilir (`KOLON_XCLIP_KISMEN_BELIRSIZ`); `COZULEMEDI` için kesin kolon üretilmez (`KOLON_XCLIP_COZULEMEDI`). Bulgular çocuk ve referans handle'ını taşır. Dört yeni ileti altı dil kataloğuna eklendi.

`testler/test_kirpma.py` (7 test): dikdörtgen sınıra karşı 5.000 rastgele kutuda aralık aritmetiğiyle aynı sınıf; içbükey sınır, değme, sınırı içeren kutu; sınır dönüşümü (taban noktası, ölçek, dönme) elle hesapla aynı; XCLIP kapalı; ters kırpma; pafta düzeyinde dört senaryo.

Kapsam dışı kalanlar: birden çok ayak izi taşıyan (taşıyıcı) blok bölge yoluna gider ve kırpılmış referans orada bütün olarak dışlanır (`xclip_desteklenmiyor`: kesin sonuç yok, raporlu); perde ve aks yolları kırpılmış referansı bildirip atlar; `birim._birim_kanitlari` kırpılmış bloğun ölçülerini kanıt saymayı sürdürür (ölçü gerçektir, görünürlük ayrı konu): değiştirilmedi.

### 84.3 Blok gezgini: eklenenler

`Politika.azami_yaprak` (bir gezide yaprak bütçesi; aşılınca `butce_asildi` bildirilir ve gezi durur). Uyarlayıcılar (motorlara BAĞLI DEĞİL): `bolge_bicimi(ref)`, `envanter_bicimi(doc)`, `kume_murekkebi(doc)`, `tasiyici_ayak_izleri(ref, kolon_katmanlari)`: her biri gezginin cevabını bir tüketicinin bugünkü biçiminde verir.

### 84.4 Tüketici tüketici eski/yeni karşılaştırma (`testler/test_blok_gezgini_tuketiciler.py`, 11 test)

Rastgele çizimler: 1–3 seviye iç içe blok; tabanda LINE, kapalı LWPOLYLINE, CIRCLE, TEXT, HATCH; tekdüze ölçek (0,5…10, eksi işaretli), rastgele dönme, (0,0,−1) ekstrüzyon, “0” ve adlı katmanlar. Karşılaştırma nesnenin WCS'te ÇİZDİĞİ şey üzerindendir (OCS/ekstrüzyon kodlamasından bağımsız).

| Tüketici | Desteklenen girdide | Bilinen fark (hangi yan doğru) |
|---|---|---|
| Bölge kurucu yaprakları (`bolge._yapraklari_ac`) | 300 çizimde (yarısı üst düzey MINSERT) beş türde aynı; katman, tekdüzelik bayrağı ve iç zincir kimliği aynı | ölçekli blok içi MINSERT, eşit olmayan ölçekte dönük iç blok: yeni doğru (§83.3) |
| Kaynak envanteri (`profil._entity_occurrences`) | 150 çizimde tür, katman, kaynak handle, zincir, tür adı aynı | MINSERT hücreleri: eski 1 kimlik, yeni 3; 10 seviye: eski 0, yeni 1 |
| Küme mürekkebi (`cizim_kume.cizim_parcalari`) | MINSERT'siz 150 çizimde parçalar aynı | 1×3 MINSERT: eski yalnız ilk hücre, yeni üç hücre |
| Taşıyıcı kararı (`bolge.tasiyici_insert_var_mi`) | MINSERT'siz 150 çizimde ayak izi sayısı aynı | 1×3 MINSERT: eski 1, yeni 3 |

Henüz karşılaştırılmayan tüketiciler: `kolon`, `perde`, `kiris`, `birim`, `aks` (tek seviye açarlar; uyarlayıcıları yazılmadı), ATTRIB okuma görünümü. Eşit olmayan ölçekte eski altyapı yayı elipse çevirip `desteklenmeyen` diye dışlar, yeni gezgin `esit_olmayan_olcekte_donusturulemiyor` diye bildirir: neden kodu farklı, sonuç aynı (nesne okunmaz).

### 84.5 Bekleyen 12 beklenen hata (`testler/test_blok_koordinat_bulgulari.py`; beklentiler DEĞİŞTİRİLMEDİ)

Bu turda dördü gerçek çözümle kapandı (katı `xfail` kendi kendine kırıldı, sonra işaret kaldırıldı): a3 görünmez kolon (§84.1), a7 kırpılmış kolon (§84.2); önceki turda a4, a5, a6 (§83.4).

| Durum | Sınıf | Gezgin düzeyinde çözüm kanıtı | Kapanması için gereken |
|---|---|---|---|
| a1 ölçekli blok içi MINSERT | gerçek hata | var (bağımsız hesap + yan yana test) | `bolge` ve `profil`'in gezgine bağlanması |
| a2 eşit olmayan ölçekte dönük iç blok | gerçek hata | var | aynı |
| b3 MINSERT'te hizalı ATTRIB | gerçek hata (kütüphane) | var (`test_hizali_attrib_her_hucrede_kaydirilir`) | ATTRIB okuma görünümünün gezgine bağlanması; durum ezdxf'i doğrudan sınadığı için ayrıca yeniden yazılmalı |
| b5 MINSERT küme mürekkebi | gerçek hata | var | `cizim_kume`'nin gezgine bağlanması (küme önerilerini değiştirebilir) |
| b4 MINSERT taşıyıcı kararı | tutarsızlık | var | `tasiyici_insert_var_mi`'nin gezgine bağlanması (pafta yolunu değiştirir: taşıyıcı ↔ doğrudan) |
| b6 derinlik sınırı 16/8 | tutarsızlık | var | `profil`'in gezgine bağlanması |
| b9 envanterde hücre kimliği | tutarsızlık | var | `profil` + envanter kaydına yerleşim alanı |
| b7 ölçek eşiği üst/iç | tutarsızlık | gezgin tek eşik (1e-12) kullanır | `bolge` bağlanırken eşiğin SAHİP KARARIYLA seçilmesi (1e-6 mı 1e-12 mi) |
| b2 ATTRIB çift kayıt | tutarsızlık | yok (rapor kuralı) | `bolge` izlenebilirlik kaydının tek nedene indirilmesi |
| b1 sabit ATTDEF kayıtsız | desteklenmeyen | gezgin `sabit_attdef_okunmuyor` bildirir | `bolge` bağlanması; okunup okunmayacağı ayrı karar |
| b8 eşit olmayan ölçekte kaynak kimliği | desteklenmeyen | gezgin kaynak handle'ını korur | `bolge` bağlanması |
| b10 blok içi etiket ölçeği | desteklenmeyen (belgeli) | yok | `etiket_olcek`'in blok içini okuması: ÖLÇEK ÖNERİSİ ÜRETİMİNİ ARTIRIR, yanlış ölçek riski taşır; sahip kararı ve risk denetimi olmadan yapılmaz |

### 84.6 Tüketicileri bağlama sırası (hazırlık; bağlanmadı)

1. `profil._entity_occurrences` (envanter; tespit kararına girmez): en düşük risk. Ölçüt: 11 paftada rapor SHA; fark çıkarsa yalnız MINSERT/derin blok içeren paftalarda ve açıklanarak.
2. `bolge` yaprakları ve ATTRIB görünümü: analiz belgesinin içeriğini belirler. Ölçüt: 128 pafta eski/yeni; farklar a1/a2/b1/b8 sınıflarıyla açıklanmalı.
3. `tasiyici_insert_var_mi`: pafta yolunu değiştirebilir; ayrı ölçüm.
4. `cizim_kume`: küme önerilerini etkiler; `tools/scale_risk_audit.py` + 128 pafta.
5. `kolon`, `perde`, `kiris`, `birim`, `aks` tek seviye açıcıları: önce uyarlayıcı ve yan yana test.

Her adım ayrı commit; bir adımın farkları açıklanmadan sonraki başlamaz.

### 84.7 Ağır doğrulama bekleyenler (burada duruldu)

| Commit | İçerik | Gereken |
|---|---|---|
| `91bd9b4` | önbellek deposu, yazı tablosu (davranış koruyan) | 11 paftada rapor SHA eşitliği; tam modda bellek |
| `c46f4b5` | üç aynalı-koordinat düzeltmesi | 128 pafta eski/yeni, ölçek risk denetimi |
| `d157ea6` | görünmez nesneler, kırpılmış blok kolonları | 128 pafta eski/yeni: kaç paftada görünmez/kırpılmış nesne var, hangi sayılar değişti |

## §85 Ortak ölçek geçerlilik kuralı, sabit blok etiketleri, bölge kurucu düzeltmeleri, kırpma tutarlılığı, motor uyarlayıcıları (2026-12-11)

Dal `deney/ortak-geometri`, uç `ab3b985` (§84'ün `c6b8a23` ucu üstüne beş commit). Yalnız sentetik testler: tam paket 3306 passed / 4 deselected / 3 xfailed. GERÇEK PAFTA KOŞUSU YOK; bu bölümdeki her değişiklik §85.8'deki ağır doğrulamayı bekler. `main`'de motor kodu yok.

### 85.1 Ölçek geçerliliği: sabit eşik yerine tek kural (commit `7012e42`; DAVRANIŞ DEĞİŞTİRİR)

Önce: üst düzey referansta |ölçek| ≥ 1e-6 (bölge, kolon, perde, birim, aks), iç referansta ≥ 1e-12 (bölge, perde ortak katman). Aynı geometri bulunduğu seviyeye göre farklı karar alıyordu. Ölçek çarpanı birimsizdir ve doğal alt sınırı yoktur: 7e8 birimlik içerik 1e-8 ile 7 birimlik geçerli bir çizgidir; öte yandan 1e-3 (eski eşiğin çok üstü) 1e9 koordinatındaki 1e-6 birimlik ayrıntıyı yok eder.

`pafta/donusum.py`, BİRİKİMLİ blok→WCS matrisi ve blok içeriğinin kutusu üzerinden dört sınıf verir:

| Sınıf | Ölçüt |
|---|---|
| `SONLU_DEGIL` | matris ya da görüntü koordinatı sonlu değil |
| `TEKIL` | bir eksenin boyu sıfır, ya da iki eksen görüntüsü tutulan duyarlık içinde paralel (düzlem çizgiye çöker); alan çarpanının taşması/alt taşması bu ölçüt değildir (birim vektörlerle hesaplanır) |
| `COZUNURLUK_ALTI` | içeriğin uzandığı bir yönde görüntü boyu ≤ 2¹² × ulp(görüntü koordinat büyüklüğü): şeklin 12 bitten azı sağ kalır |
| `GECERLI` | diğerleri |

Sonuçlar: karar konuma bağlıdır, çarpana değil (orijinde her sonlu ölçek geçerlidir); zincir çarpımıyla değerlendirilir (1e-8 × 1e8 geçerli); içerik yalnız bir yönde uzanıyorsa (yatay çizgi) öbür yöndeki ezilme sayılmaz. İçerik kutusu blok tanımının doğrudan çocuklarından bir kez okunur (analiz ömürlü önbellek).

`testler/test_donusum_gecerliligi.py` (26 test): sınır değerleri (eşiğin 4 katı geçerli, çeyreği değil; 1e3, 1e7, 1e12 uzaklıkta), 4.000 rastgele dönüşümde sınıfın aritmetikle tutarlılığı (geçerli denen yerde iki köşe arasındaki uzunluk hatası < 2⁻⁹; reddedilen yerde yuvarlamanın o kadarını alabildiği gösterilir), 40 halkalı zincir, tekil/paralel eksenler, sonsuz/NaN.

Bağlandığı yerler: gezgin (her seviyede birikimli matrisle), `bolge` üst ve iç referans, `kolon`, `perde` (iki yer), `birim`, `aks`. Kapanan durum: b7.

Davranış farkı: (a) 1e-6'dan küçük ama çözünür ölçekli referans artık okunur (önce `gecersiz_insert`/`BLOK_SIFIR_OLCEK`); (b) ≥ 1e-6 olup konumunda çözünürlük altına düşen referans artık reddedilir. İki eski kolon testi `xscale = 1e-7`yi “sıfıra yakın” sayıyordu; yeni kuralda bu geçerli bir ince şerittir (kolon yine oluşmaz, ayrı testle sabitlendi), testlerin girdisi 1e-20'ye çekildi, beklentileri aynı kaldı. Bilinen sınır: `bolge._blok_yaprak_sayimi` (bölge dışı referansların tür sayımı kısayolu) birikimli matrisi görmez, eski 1e-12 denetimini kullanır.

### 85.2 Sabit blok etiketleri (sahip kararı; commit `213b5e1`)

ezdxf blok açılımı ATTDEF'i hiç vermez; sabit (constant) tanım ise her referansla birlikte çizilen gerçek bir yazıdır. Artık okunur: görünür sabit tanım, referansın (ve dizi hücresinin) matrisiyle WCS'e taşınır.

- Kaynak kimliği tanımın handle'ıdır; yerleşim zinciri ve dizi hücresi kayıtlıdır (`bolge_bilgisi["sabit_blok_etiketleri"]`: metin, kaynak_handle, katman, insert_zinciri, konum, yerleşim; izlenebilirlikte `tur = ATTDEF`, `neden = sabit_blok_etiketi_okundu`).
- Fiziksel yer başına bir kayıt: 1×3 dizide üç, iç içe referansta bir.
- KANIT DEĞİLDİR: motorların etiket aldığı okuma görünümüne (`_bolge_ek_metinler`) ve analiz belgesine konmaz. Etiket ölçeği okuyucusu zaten yalnız modelspace okur. Aynı çizimin etiketli ve etiketsiz hâlinde kolon sayısı ve bulgu kodları aynıdır (test).
- Sabit etiketi olmayan çizimde rapora yeni anahtar eklenmez (rapor aynı kalır).
- Sınır: yalnız bölge belgesi yolunda (bölge seçimi ya da taşıyıcı blok) okunur; doğrudan yolda okunmaz. Destekleyici kanıt olarak kullanımı (ör. zaten bulunmuş bir kolonun adlandırılması) ayrı karar ve gerçek pafta ölçümü ister.

### 85.3 Bölge kurucu düzeltmeleri (commit `213b5e1`; DAVRANIŞ DEĞİŞTİRİR)

| Durum | Kök neden | Çözüm |
|---|---|---|
| a1 | ezdxf, dönüştürülmüş iç MINSERT'in hücre aralığını üst ölçekle çarpmaz | iç MINSERT tanımdan, üst referansın matrisiyle gezgin tarafından açılır (ölçek, dönme, ayna dahil; üç birleşimde bağımsız hesapla doğrulandı) |
| a2 | eşit olmayan ölçek altında iç INSERT yine INSERT'e çevrilir; kayma ifade edilemez, sonuç sessizce yanlıştır | eşit olmayan ölçekli referansın bütün alt ağacı birikimli matrisle gezgin tarafından açılır |
| b8 | ezdxf yaylı çerçeveyi kaynaksız parçalara böler | parçalar çerçevenin handle'ını taşır; düz kenarlar alınır, yay `insert_donusumu_desteklenmiyor` olarak aynı kimlikle bildirilir |
| b2 | her ATTRIB önce dışlandı diye, sonra okundu diye kaydediliyordu | etiket başına tek kayıt: okunduysa okuma kaydı, değilse nedeni |
| b3 | ezdxf dizi hücresinde yalnız ekleme noktasını kaydırır, hizalama noktasını değil | `bolge._hucre_referanslari` hizalama noktasını da kaydırır (kaynak nesneye dokunmaz) |
| b1 | sabit ATTDEF kayıtsızdı | §85.2 |

Eşit ölçekli, dizisiz iç referanslar eski yolda kalır (gerçek paftalardaki olağan durum değişmez). Değişen rapor alanları: eşit olmayan ölçekli referanslarda daire/yay artık `desteklenmeyen (ELLIPSE)` yerine kendi türüyle `insert_donusumu_desteklenmiyor`; ATTRIB'li referanslarda `dislanan_turler["ATTRIB"]` azalır. Eski `test_insert_kiris_perde_ve_attrib_raporu` çift kaydı doğru kabul ediyordu; tek kayıt kuralına göre güncellendi.

Commit `7a743af`: küme mürekkebi dizinin bütün hücrelerini okur (b5; iç içe dizide üst ölçekle); envanter derinlik sınırı bölge kurucununkiyle aynı (b6; 8 → 16).

### 85.4 Kırpma (XCLIP) tutarlılığı (commit `92c1aa2`; DAVRANIŞ DEĞİŞTİRİR)

| Tüketici | Kırpılmış referansta davranış |
|---|---|
| Kolon | içeride sayılır; dışarıda sayılmaz; kesen belirsiz; çözülemeyen kesin sonuç yok (§84.2) |
| Birim kanıtı | YENİ: yalnız kesin içeride olan tarama kanıttır; dışarıda, kesen, çözülemeyen (ters kırpma, kırpılmış dizi) kanıt değildir |
| Küme mürekkebi | YENİ: kesin dışarıda kalan parça mürekkep değildir; kesen parça bütün tutulur; çözülemeyen sınırda hiçbir şey atılmaz (küme yalnız büyüyebilir) |
| Perde, aks | referans bildirilir ve okunmaz (kesin sonuç yok): değişmedi |
| Bölge kurucu | referans bütün olarak dışlanır ve bildirilir: değişmedi |
| Kiriş | bu yolda blok geometrisi okunmaz, bildirilir: değişmedi |

Test: kırpılıp gizlenmiş yirmi küçük kolon bloğu birim kanıtlarını değiştirmez. Açık: iç içe kırpılmış referansın mürekkebi; envanter kırpmayı işaretlemez.

### 85.5 Motor uyarlayıcıları ve motor başına karşılaştırma (commit `92c1aa2`; BAĞLI DEĞİL)

`blok_gezgini`: `tuketici_girdisi` ve `kolon_girdisi`, `perde_girdisi`, `birim_girdisi`, `kiris_girdisi`, `aks_girdisi`; `duzlestirilmis_kopya(doc)`. `testler/test_blok_gezgini_motorlar.py`: aynı rastgele çizim motora iki kez verilir: elemanlar blok içinde (motorun bugün kendi açtığı) ve gezginle düzleştirilmiş.

| Motor | Girdi | Sonuç |
|---|---|---|
| Birim kanıtı | 120 çizim: tarama kolon blokları, dik dönme, ayna, 0,1/1/10 ölçek, dizi | kanıt ölçüleri aynı |
| Kolon | 60 çizim: blok başına bir tarama kolon, dik dönme, ayna, dizi | merkez ve kenarlar aynı |
| Perde | 60 çizim: blok içinde kapalı çerçeve | merkez, uzunluk, kalınlık aynı |
| Kiriş | 40 çizim: iki seviye, katman mirası | motorun bildirdiği kaynak kimliği (handle, tür, katman, zincir) gezgininkiyle aynı |
| Aks | 40 çizim: blok içinde aks çizgileri, dik dönme, ayna | aks yönü ve koordinatları aynı |
| Bilinen fark | iç içe kolon bloğu | motor `KOLON_IC_ICE_INSERT_DESTEKLENMIYOR` bildirir; düzleştirilmiş girdide kolon okunur (uyarlayıcı motorun kuralını korur: iç geometriyi “bildirilen”e koyar) |

Kapsamadığı: eğik dönme ve eşit olmayan ölçek altında motor davranışı, etiket eşleşmesi, gerçek pafta.

### 85.6 Bölge belgesinde gereksiz kopyalama (commit `ab3b985`; rapor değişmemeli)

`add_foreign_entity`, aldığı nesnenin XDATA, uygulama verisi, reaktör ve uzantı sözlüğünü atar. `entity.copy()` bunları önce kopyalıyordu: XDATA taşıyan nesnede ≈15 µs, uygulama verisinde ≈12 µs, uzantı sözlüğünde ≈4 µs (düz nesnede 1,6 µs). Bölge kurucu artık bunları kopyalamaz. `testler/test_bolge_yalin_kopya.py`: 25 rastgele çizimde analiz belgesi (bütün DXF öznitelikleri, köşeler) ve bölge raporu tam kopyayla aynı; kaynak nesnelerin ek verisi yerinde.

Sentetik ölçüm (40.000 çizgi, bölge belgesi): XDATA'sız 0,40 → 0,36 s; yarısı XDATA'lı 0,63 → 0,42 s; hepsi 0,88 → 0,35 s. Gerçek paftadaki kazanç nesnelerin ne kadarının XDATA taşıdığına bağlıdır: ÖLÇÜLMEDİ (§80'deki “G02'de nesne başına ≈16 µs” gözlemiyle uyumlu, ama doğrulanmadı). Kalan en büyük kalemler: `remove_dependencies` + öznitelik atamaları (kütüphane içi), blok çocuklarının paylaşılan tablodan ikinci kez kopyalanması (tablo paylaşıldığı için gerekli).

### 85.7 Beklenen hatalar: 12 → 3 (beklentiler değiştirilmedi)

Kapananlar: a1, a2, b1, b2, b3, b5, b6, b7, b8. b3 durumu ezdxf'in kendi fonksiyonunu ölçüyordu; artık bölge kurucunun hücre okuyucusunu ölçer (beklenen değer aynı).

| Kalan | Neden açık |
|---|---|
| b4 dizi taşıyıcı kararı | Düzeltme pafta yolunu değiştirir (kolon dizisi olan pafta doğrudan yoldan bölge yoluna geçer). Hangisinin doğru olduğu yoruma açık; gerçek pafta ölçümü olmadan değiştirilmedi |
| b9 envanterde hücre kimliği | Envanter kaydına yerleşim alanı eklemek rapor şemasını değiştirir; envanter gezgine bağlanırken yapılacak (`envanter_bicimi` alanı taşıyor) |
| b10 blok içi etiketten ölçek | SAHİP KARARI: risk denetimi tamamlanana kadar kapalı |

### 85.8 Sıraya alınan ağır doğrulama (başlatılmadı)

| Sıra | Commit | Gereken |
|---|---|---|
| 1 | `91bd9b4` | 11 paftada rapor SHA eşitliği; tam modda bellek |
| 2 | `c46f4b5` | 128 pafta eski/yeni + ölçek risk denetimi |
| 3 | `d157ea6` | 128 pafta: görünmez/kırpılmış nesne içeren paftalar ve değişen sayılar |
| 4 | `7012e42` | 128 pafta: ölçek kuralı (beklenen: fark yok ya da yalnız aşırı ölçekli referanslar) |
| 5 | `213b5e1`, `7a743af` | 128 pafta: ATTRIB kayıt sayıları, eşit olmayan ölçekli/dizili iç bloklar, küme önerileri (`tools/scale_risk_audit.py`), sabit etiket listesi |
| 6 | `92c1aa2` | 128 pafta: birim kararı ve küme önerileri (yalnız kırpılmış referanslı paftalarda fark beklenir) |
| 7 | `ab3b985` | 11 paftada rapor SHA eşitliği + bölge belgesi süresi |

Her adım ayrı koşulur; açıklanamayan fark o commit'i geri aldırır.

## §86 Davranış koruyan iki değişikliğin 11 paftada doğrulanması (2026-12-11)

Araç: `esit_kos.py` (tam rapor JSON özeti) + `/usr/bin/time -l` (tepe bellek) + kaynak dosyanın koşu öncesi/sonrası SHA-256'sı; paftalar tek tek, `nice -n 19`, önce eski sonra yeni ağaç. Her ölçüm TEK koşudur: süre ve bellek farkları yön gösterir, kesin değer değildir.

### 86.1 `e79aceb` (eski) ↔ `91bd9b4` (önbellek deposu, yazı tablosu, dönüşüm yeniden kullanımı)

| Pafta | Rapor | Süre eski → yeni (s) | Tepe bellek eski → yeni (MB) | Kaynak |
|---|---|---|---|---|
| P001 | aynı | 1.4 → 1.3 | 261 → 282 | değişmedi |
| P013 | aynı | 2.9 → 3.1 | 474 → 474 | değişmedi |
| G16 | aynı | 17.7 → 16.5 | 905 → 871 | değişmedi |
| P047 | aynı | 0.6 → 0.6 | 250 → 250 | değişmedi |
| P091 | aynı | 3.0 → 2.8 | 684 → 685 | değişmedi |
| G01 | aynı | 32.0 → 28.9 | 1104 → 1109 | değişmedi |
| G06 | aynı | 58.7 → 53.0 | 1689 → 1707 | değişmedi |
| P073 | aynı | 61.9 → 58.8 | 1733 → 1732 | değişmedi |
| G04 | aynı | 75.5 → 68.3 | 1778 → 1817 | değişmedi |
| P105 | aynı | 61.0 → 58.5 | 1818 → 1678 | değişmedi |
| G02 | aynı | 71.3 → 68.3 | 2084 → 1857 | değişmedi |

11/11 rapor aynı, 22/22 koşuda kaynak dosya değişmedi. Analiz süresi toplamı 386,0 → 360,1 s (−%6,7). Tepe bellek en yüksek değer 2.084 → 1.857 MB (G02); G04 ve G06'da biraz arttı.

### 86.2 `92c1aa2` (eski) ↔ `ab3b985` (yalın kopya)

| Pafta | Rapor | Süre eski → yeni (s) | Tepe bellek eski → yeni (MB) | Kaynak |
|---|---|---|---|---|
| P001 | aynı | 1.3 → 1.3 | 282 → 282 | değişmedi |
| P013 | aynı | 2.8 → 2.8 | 477 → 474 | değişmedi |
| G16 | aynı | 16.1 → 15.7 | 898 → 897 | değişmedi |
| P047 | aynı | 0.6 → 0.6 | 253 → 253 | değişmedi |
| P091 | aynı | 2.7 → 2.7 | 686 → 685 | değişmedi |
| G01 | aynı | 28.4 → 26.5 | 1108 → 1105 | değişmedi |
| G06 | aynı | 52.5 → 52.2 | 1622 → 1619 | değişmedi |
| P073 | aynı | 57.0 → 55.0 | 1781 → 1777 | değişmedi |
| G04 | aynı | 67.6 → 66.8 | 2009 → 1826 | değişmedi |
| P105 | aynı | 56.9 → 53.8 | 1711 → 1707 | değişmedi |
| G02 | aynı | 65.9 → 62.3 | 2164 → 2157 | değişmedi |

11/11 rapor aynı, 22/22 koşuda kaynak dosya değişmedi. Analiz süresi toplamı 351,8 → 339,7 s (−%3,4). Tepe bellekte anlamlı fark yok (G04'teki 2.009 → 1.826 MB tek koşudur; G02 2.164 → 2.157 MB).

### 86.3 Yan gözlem

Bu 11 paftada `ab3b985` (bütün davranış değiştiren commit'ler dahil) raporu `e79aceb` raporuyla da AYNIDIR: görünmez nesne, kırpma, ölçek kuralı, bölge kurucu düzeltmeleri bu paftaların sonucunu değiştirmedi. Bu, 128 pafta karşılaştırmasının yerine geçmez (§85.8 adım 2–6 bekliyor); 11 pafta bu değişikliklerin dokunduğu durumları içermiyor olabilir.

G02'nin tepe belleği koşudan koşuya 1.857–2.164 MB arasında değişti; bellek kazancı iddiası için dönüşümlü çok turlu ölçüm gerekir. Performans hedeflerine ulaşılmadı (G02 tek analiz 62–71 s).

## §87 128 pafta doğrulaması, gezginin dört tüketiciye bağlanması, iki gerçek hata (2026-12-11)

### 87.1 128 pafta, tam mod (`e79aceb` ↔ `ab3b985`)

128 kaydın 127'si aynı, hata yok, kaynak dosyaların SHA-256 değeri değişmedi. Tek fark G09: 526 görünmez nesnenin dışlandığını bildiren bir uyarı. Aynı pafta ara commit'lerde koşturuldu: `c46f4b5` raporu eski motorla bayt eşit, `d157ea6` raporu yeni uçla bayt eşit; fark görünmez nesne kararından gelir. Aynalı koordinat, kırpma, ölçek kuralı ve bölge kurucu commit'leri 128 paftanın raporunda fark üretmedi.

Regresyon kaydı sayıları ve özetleri tutar. G09'da eleman sayıları aynı kalırken bölge profili kümeleri ve kiriş adaylarının bölge önerisi değişti; bu yüzden 127 paftanın TAM raporu iki motorla üretilip alan alan karşılaştırıldı: 125 bayt eşit, G09 (yukarıdaki), P036 (87.3).

### 87.2 Ölçek kuralında yanlış dışlama (gerçek hata, düzeltildi)

Eski ve yeni envanter okuyucusu 127 paftada karşılaştırıldı. G09'da yeni okuyucu 125 blok referansını `olcek_gecersiz` diye dışlıyordu. Neden: blok yalnız çocuk referanslardan oluşuyor, yerleşim noktaları tek doğru üzerinde ve aralarında 5e-14 yayılım var (0,2 büyüklüğündeki koordinatlarda). Kural bu yayılımı “içeriğin uzandığı yön” saydı; 1789 konumunda bu yön çözünürlük altında kaldığı için referans geçersiz sayıldı. Düzeltme: bir yön ancak bloğun KENDİ koordinatlarında aynı 12 bit payını aşıyorsa yön sayılır. Düzeltmeden sonra 127 paftanın hepsinde iki okuyucu aynı sayıları verir; hiçbir referans ölçek nedeniyle dışlanmaz. Bu hata `7012e42`'den beri vardı; motorların rapor sayılarına yansımadığı için 128 koşusunda görünmedi.

### 87.3 Koşudan koşuya değişen sıra (gerçek hata, düzeltildi)

P036'da perde katmanı oylamasında iki katman eşit oy alıyor; sıraları aynı motorla koşudan koşuya değişti. Neden: katman adları bir kümeden okunuyordu, küme sırası dize karmasına bağlı. `perde_etiket` ve `kiris_etiket` artık eşit oyda ada göre sıralar. Test altı farklı karma tohumuyla alt süreçte koşar; düzeltmesiz kodda kırılır.

### 87.4 Gezginin bağlanan tüketicileri

| Tüketici | Bağlantı | Eski/yeni ölçümü |
|---|---|---|
| Kaynak envanteri | `blok_gezgini.ortak_olaylar` (kaynak tablosunda paylaşılır) | 300 rastgele çizim + 127 gerçek pafta: sayılar aynı |
| Bölge kurucu | üst düzey referans hücreleri gezgin olaylarından | mevcut bölge testleri + 127 pafta |
| Küme geometrisi | aynı olaylar; her düzeyde kırpma | iç içe kırpma testi + 127 pafta |
| Birim kanıtı | tür süzgeçli gezgin (yalnız tarama kopyalanır) | 600 rastgele çizim eski döngüyle aynı + 127 pafta |

Eklenenler: referans olayı (`Kap`), yaprakta kırpma sınıfı, eşit olmayan ölçekte dairenin tam elipsi, tür süzgeci. b9 (dizi hücresi kimliği) çözüldü: `placement_chain` ve `clip_state` yalnız dizi ya da kırpma varsa kayda eklenir; öbür kayıtların biçimi değişmez.

`ab3b985` ↔ `434fc65`, 127 pafta tam rapor: 120 bayt eşit; G11, P037, G07, G15, G05, G04'te yalnız envanter koordinatlarının son basamağı farklı (birikimli matris ile ezdxf'in adım adım dönüşümü); P036 yalnız 87.3. Eleman, sınıf, sayı farkı yok.

### 87.5 Kiriş eşleştirme fonksiyonunun bölünmesi

§83.5 adım 0–6 uygulandı (adım 7 yapılmadı). Altın kayıt 3.000 tohumlu sentetik girdi; her adımda fark 0. Gerçek paftada: birleşik uç 127 paftada bölme öncesi uçla aynı (yukarıdaki karşılaştırmanın içinde). Kapsam notu: özgün fonksiyonun 24 satırına hiçbir altın girdi ulaşmıyor. Bildirilen, DEĞİŞTİRİLMEYEN gözlemler: `_eslestirme_labels_for_layer` sayısal olmayan etiket yüksekliğinde `ValueError` fırlatır (öbür okuyucular etiketi atlar); sonlu olmayan koordinat `math.floor` hatası verir; ölçüm anahtarı `kirs_eslestirme_s` yazım hatalı.

### 87.6 Süre

128 tam mod: önceki kayıt 1.040 s (tek tek), bugün dört pafta birden 306 s. Bu kazanç paralellikten gelir. Paralel koşuların pafta süreleri ölçüm DEĞİLDİR. Gezgin bağlantısının tek pafta süresine etkisi ölçülmedi; yalıtılmış dönüşümlü ölçüm bekliyor.

## §88 Aşama sonu: gezgin sekiz tüketicide, 128 pafta, yalıtılmış süre ve bellek (2026-12-11)

### 88.1 Doğrulama

| Denetim | Sonuç |
|---|---|
| Tam sentetik paket (`0328fa0`) | 3342 passed, 4 deselected, 2 xfailed |
| Kiriş altın kaydı (3.000 girdi) | fark 0 |
| 128 pafta tam mod, v40 ↔ v39 | 128/128 aynı; hata yok; kaynak SHA-256 değişmedi |
| 128 pafta tam mod, v40 ↔ v38 (eski motor) | 127 aynı; G09: görünmez nesne uyarısı (§87.1) |
| 127 pafta TAM rapor, `434fc65` ↔ `e577301` ↔ `0328fa0` | 127/127 bayt eşit |
| Ölçek risk denetimi (12 aile × 1.000) | eski ve yeni aynı (`etiket_olcek.py` değişmedi); `pencere_cok_tip` ailesi iki motorda da 1.000 yanlış (önceden bilinen) |

Bunlar regresyon eşitliğidir; bağımsız doğruluk ölçümü değildir. 730 adaylık elle değerlendirme bekliyor.

### 88.2 Bağlantıların kapsamı

Tam: envanter, bölge kurucu, küme geometrisi, birim kanıtı. Kısmi (sentetik altın kayıtla birebir; gerisi eski okumada):

| Motor | Gezginden alınan | Eski okumada kalan |
|---|---|---|
| Kolon | dizi olmayan referansın çocukları, etkin katman, matris, dikdörtgen adayın kırpma sınıfı | dizi referansları; ilgililik ön süzgeci; iç içe blok bulgusu; sıfır ölçek bulgusu |
| Perde | yerleşimin çocukları, hücreler, matris, kaynak kimliği | geçerlilik/kırpma ön denetimi; gezginin atladığı ya da parçaladığı yerleşimler; taban noktası sıfır olmayan dizi |
| Aks | hangi nesnenin hangi referansın altında olduğu, sıra, etkin katman, zincir, hücre | koordinat hesabı; dizi hücre matrisleri; üst düzey ön denetimler; eşit olmayan ölçek zinciri |
| Kiriş blok raporu | gezinti, katman, döngü kuralı, zincir, kimlik | gezginin açmadığı referanslar; eşit olmayan ölçek; kopya içeren blok |

Kısmi kalmasının nedeni davranışı korumak: gezginin dizi hücre matrisi ezdxf'inkinden birkaç son basamak farklı, geçerlilik hücre başına, döngü ve denetim sırası motorlarınkinden farklı. Bunları tek kurala indirmek rapor çıktısını değiştirir; ayrı karar ister.

Gezgine eklenenler: tür süzgeci (`turler`), kopyasız yaprak (`kopyasiz`: tanım nesnesi + birikimli matris). Kopyasız seçenek kolon bölümündeki yavaşlamayı +%50'den +%10–18'e indirdi (5.000 referansta ≈ 0,1–0,2 s).

Bilinen gezgin eksiği (düzeltilmedi): eşit olmayan ölçekte, `virtual_entities()` sonucu boş olan tek köşeli yaylı çoklu çizgi için ne yaprak ne atlama olayı üretilir.

### 88.3 Süre ve bellek (yalıtılmış, dönüşümlü, iki tur; `e79aceb` ↔ `0328fa0`)

| Pafta | Analiz eski (s) | Analiz yeni (s) | Değişim | Tepe RSS eski (MB) | Tepe RSS yeni (MB) |
|---|---|---|---|---|---|
| G02 | 72,3 / 72,0 | 62,1 / 62,2 | −%14 | 2.087 | 2.158 |
| G04 | 75,1 / 75,1 | 66,5 / 66,6 | −%11 | 1.780 | 1.830 |
| P073 | 61,4 / 61,6 | 54,3 / 54,4 | −%12 | 1.735 | 1.766 |
| G06 | 58,2 / 58,2 | 52,6 / 52,5 | −%10 | 1.689 | 1.597 |

Rapor özetleri iki turda aynı; takas yok. Tek pafta kazancı %10–14'tür; −%50 hedefine ulaşılmadı. Tepe bellek üç paftada 30–72 MB arttı, birinde 92 MB azaldı: bellek kazancı yok. Toplu koşu: 128 pafta tam mod, tek tek 1.040 s (önceki kayıt) → altı pafta birden 234 s; bu kazanç paralelliktendir.

G02 profilinde (profil yükü altında) pay sırası: kiriş motoru, çıktının yazılıp doğrulanması, DWG dönüşümü ve DXF okuma, bölge belgesi, bölge profili. Sınır kutusu hesabı toplam ≈ 6 s; ayrı bir hızlandırma yapılmadı.

### 88.4 Bildirilen, değiştirilmeyen eski davranışlar

- Tanımı olmayan blok adına referansta perde motoru (`block_relevant`) ve kiriş blok raporu `TypeError` ile çöker.
- Aks okuyucuda iç içe blok okumasını saran genel `except`, iptal isteğini de yakalar; iptal bir sonraki yoklamaya kadar gecikir.
- Kolon motorunda eğik döndürülmüş dairenin kırpma kutusu dört çeyrek noktasından alınır; gerçek kutudan küçüktür, sınırı az geçen daire “içeride” sayılabilir.
- `row_count = 0` olan dizi: motor tek referans okur, gezgin sütunları açar.
- Kiriş eşleştirmede sayısal olmayan etiket yüksekliği `ValueError` fırlatır (§87.5).

Bunlar tespit ya da hata davranışını değiştirir; sahibin kararı olmadan düzeltilmedi.

### 88.5 Kalan

b4 (taşıyıcı blok kararı, dizi): 127 paftada üst düzey dizi referansı yok; gerçek paftada etkisi ölçülemez, değiştirilmedi. b10 sahibin kararıyla kapalı. Performans: −%50 için kiriş motoru, çıktı doğrulaması ve okuma paylarına inmek gerekir; çıktı doğrulaması sahibin kararıyla dokunulmazdır.

## §89 Kapanış aşaması: hata düzeltmeleri, gezgin entegrasyonu, kiriş bölmesi, son ölçümler, sürüm engelleri (2026-12-11)

Deney dalı `deney/ortak-geometri` ucu `16e883c` (yerel, gönderilmedi; `main`'e motor kodu yok, sürüm yok). Tam sentetik paket (macOS arm64, Python 3.14) 3453 passed / 4 deselected / 3 xfailed. Bu bölümdeki her gerçek pafta sonucu salt okunur, yereldir; sentetik sonuçlar gerçek pafta doğruluğu diye yazılmaz.

### 89.1 Commit sırası (`0328fa0` üstüne)

| Commit | İçerik | Davranış |
|---|---|---|
| `d57413d` | gezgin: dizi hücre matrisleri ezdxf `multi_insert()` ile bit bit aynı; hücresiz dizi `donusum_desteklenmiyor`; üst düzeyde birim matrisle çarpılmaz; eşit olmayan ölçekte parçasız yaylı çizgi `Atlanan` | gezgin içi |
| `33322fc` | bellek sızıntısı: modül düzeyi blok kutusu önbelleği analizden sonra iki çizim belgesini tutuyordu (G01: ikinci analizde 942 → 1.326 MB); zayıf başvurulu depo | sonuç aynı |
| `d8c2375` | `kapanis/kolon` birleşmesi (89.3) | kolon |
| `ad793b8` | kod denetiminin sekiz bulgusu (89.2) | bölge, birim, gezgin, geçerlilik |
| `7fbafbe` | `kapanis/perde` birleşmesi (89.3) | perde |
| `2ff2067` | `kapanis/aks` birleşmesi (89.3) | aks |
| `5348a98` | kesin özetli altın kayıt testleri yalnız kayıt platformunda (89.6) | test |
| `69015d3` | `kapanis/kiris` birleşmesi (89.4) | kiriş |
| `16e883c` | DWG dönüşüm önbelleği tek başına analizi düşürmez (denetim bulgusu 11) | hata işleme |

### 89.2 Kod denetimi (`git diff e79aceb 33322fc -- pafta tools`; salt okunur yardımcı ajan) ve düzeltmeler

Her bulgu sentetik çizimle yeniden üretildi; `testler/test_denetim_20261211.py` düzeltilmemiş kodda başarısız, düzeltilmişte geçer.

1. Bölge kurucu, kırpılmış iç içe referansın altını alıyordu (önek karşılaştırması uzunlukları karıştırıyordu; süzgeç hiç eşleşmiyordu). Rapor referansı “dışlandı” diyordu. Düzeltildi.
2. Birim kanıtı, görünür etiketli (ATTRIB) her blokta `AttributeError` ile çöküyordu (gezgin `turler` süzgecine rağmen etiket yaprağı veriyordu). Birim yalnız tarama ölçer; gezgin istenmeyen etiketi üretmez.
3. GUI'nin paylaşılan belgesinde görünmez nesneler ayrılıp geri konmuyordu: aynı dosyanın ikinci analizi `GORUNMEZ_NESNE_DISLANDI` bulgusunu vermiyordu. Analiz kapanırken nesneler özgün sıralarına geri konur.
4. Geçerlilik kuralı ince içeriği (1e-7 genişlikte, 500 boyunda çizgi; ulusal ızgara koordinatında birim yerleşim) `COZUNURLUK_ALTI` sayıp referansı dışlıyordu. Kural artık içeriğin kendi en büyük boyutunun 2^-12'sinden ince yönü yön saymaz (ölçek ve birimden bağımsız, sabit eşik yok). Bir sentetik beklenti (`(0, 0, 0.2, 1e-9)` kutusu 1e9'da) bu yanlış dışlamayı doğru sayıyordu; gerekçesiyle değiştirildi.
5. Gezginin hiç açamadığı üst düzey referans (tanımsız blok, sınırı aşan dizi) bölgede kayıtsız boş blok oluyordu: artık `insert_acilamadi_<neden>` kaydı düşer, küme mürekkebi referansın kutusundan alınır.
6. Ortak açılımın yaprak bütçesi ve hücre sınırı yoktu (1000×1000 dizi 10,8 s, kesilemez). Bütçe ve sınır bağlandı; aşım `butce_asildi` ile bildirilir.
7. Blok içerik kutusu yazı yüksekliğini hiç okumuyordu (TEXT'e `char_height` sorulunca hata, geniş `except` yutuyordu): yalnız yazılı blok nokta kutusu alıyor, çözünürlük kuralından kaçıyordu. Düzeltildi; aks altın kaydının 17. dilimi bu yüzden yeniden yazıldı (1e-7 ölçekli, 4e8'deki yalnız yazılı/SPLINE'lı blok artık öbür bloklar gibi reddedilir; aday −2, bulgu −1).
8. Değişen blok tanımı için önbellekteki kutu yeniden okunmuyordu. Tanımın nesne sayısı kayda girdi.
9. Döngü denetimi blok adının büyük/küçük harfine duyarlıydı. Düzeltildi.
11. DWG dönüşüm önbelleği (isteğe bağlı): kaynağın özeti alınamazsa ham `OSError`; Windows'ta geçici klasör silinemezse hata. Düzeltildi (`16e883c`).

Düzeltilmeyen düşük önem: (10) iç içe etiketlerin bazı atlanma durumları izlenebilirlik kaydı almıyor; (12) ezdxf C uzantısı yoksa saf Python matris sınıfı kullanılır ve son bit platforma göre değişebilir. Ölü kod adayları (`profil._entity_occurrences_eski`, `geometri.blok_olaylari` önbellek yarısı, `bolge._yapraklari_ac` ikinci açılım yolu, yalnız testlerin kullandığı gezgin biçimleyicileri) silinmedi.

Doğrulanmış sağlam bulunanlar: kaynak belge parmak izi dört politikada ve bütün tüketicilerde değişmedi; yeni kodda gerçek dosya/kişi adı, kişisel yol, e-posta yok; iptal yutan yeni geniş `except` yok; önbellek kimlikleri yeniden kullanılamaz.

### 89.3 Gezgin entegrasyonu (yardımcı ajanlar; her biri ayrı dal, ayrı çalışma ağacı)

- **Kolon** (`kapanis/kolon`): eğik döndürülmüş dairenin kırpma kutusu artık tam kutu (`C ± sqrt(A²+B²)`); altın kayıtta 720 çizimin 2'si değişti, ikisinde de bulgu `KOLON_XCLIP_DISINDA` → `KOLON_XCLIP_KISMEN_BELIRSIZ` (daire eğik sınırın tamamen dışında değil; kolon sayısı değişmedi). Dizi referansları gezginden; 720 dizilik ek kayıt aynı; geçersiz hücre kolon üretmez, `BLOK_SIFIR_OLCEK` ile bildirilir. Blok başına bilgi bir kez okunur: 5.000 referansta 0,55–0,69 → 0,22–0,28 s; olumsuz durum (3.000 farklı blok) +%9–10.
- **Perde** (`kapanis/perde`): tanımsız blok çökmesi giderildi (`PERDE_INSERT_DONUSUMU_BASARISIZ`, mevcut ileti); altın kayıtta yalnız önceden çöken 15 çizim değişti (testle kanıtlı). Gereksiz geri dönüşler kaldırıldı (ezdxf okuması 1.815 → 53 yerleşim). Kopyasız yaprak: 4.000 referansta düz 1,93 → 1,79 s (gezgin öncesiyle +%0,4), karışık 2,75 → 1,85 s (gezgin öncesinden −%16). Oran bandına dokunulmadı.
- **Aks** (`kapanis/aks`): iç içe blokta iptal yutulmuyor; dizi hücreleri, eşit olmayan ölçek zinciri, kopya nesneler gezginden (özetler aynı); kendini içeren blok çift sayılıyordu (bir aks çizgisi iki aks), düzeltildi; altın kayıtta 2.160 okumanın 9'u değişti, hepsi döngülü çizim. Koordinat hesabı bilerek eski aritmetikte (birikimli matris 562 okumada son bitte ayrılıyor). 3.000 referansta tüm çizim 1,99 → 1,65 s.
- **Kiriş blok raporu** (`kapanis/kiris`): tanımsız blok çökmesi giderildi.

Gerçek paftada dizi referansı yok (127 paftada üst düzey MINSERT 0): dizi davranışı yalnız sentetikte doğrulandı.

### 89.4 Kiriş yeniden yapılandırması (§83.5 adım 7) ve hız

Eşleştirme `pafta/kiris_eslestirme.py` modülüne taşındı (kiris.py −1.808 satır); hiçbir altın girdinin çalıştırmadığı 28 ifade için 17 hedefli girdi ve ek kayıt (`tools/kiris_altin_kayit_ek.sha256`); üç yinelenen blok kaldırıldı. Kiriş ajanı kullanım sınırına takılıp commit etmeden durdu; yarım kalan hız işi (kolon merkezleri ızgarası, etiket genişliği dizini) ana oturumda incelenip doğrulandı: 3.000 girdi 0 fark, 17 hedefli 0 fark, temiz commit'ten yazılan 200 büyük senaryoluk yeni kayıt (eşleştirme + bütün kiriş motoru) 400/400 aynı. Yalıtılmış ölçüm (iki tur): G02 61,4/61,7 → 59,6/59,7 s, P073 54,0 → 53,0/53,1 s; rapor aynı, bellek aynı.

### 89.5 Gerçek pafta doğrulaması (salt okunur)

- 127 pafta tam rapor: `7fbafbe`, `2ff2067`, `69015d3` her biri öncekiyle (zincir `0328fa0`'dan) 127/127 bayt eşit.
- 128 pafta tam mod **v41** (`69015d3`, 6 paralel, 253 s): v40 ile 128/128 aynı; v38 ile tek fark G09 (görünmez nesne bulgusu). Hata yok, kaynak dosyalar değişmedi.
- G09 görünmez nesne kararı (sahibin koşulu): kaynakta grup 60 = 1 olan tam 526 nesne var, rapor tam bu 526'yı listeler (eksik/fazla 0); 526'sı da çıktıda aynı handle, görünmezlik bayrağı ve geometriyle durur. Tek fark bir WIPEOUT'un öntanımlı katmanının çıktıda açıkça '0' yazılması (geometri değil).
- Bellek bırakma (`16e883c`, G01 iki analiz tek süreçte): analizden sonra canlı çizim nesnesi 0; RSS turlar arası 769 → 777 MB (ezdxf/fontTools yazı tipi tabloları, büyümüyor).

### 89.6 Platform

Yerel Windows şişesinde (CrossOver, Windows Python 3.12.10 x86-64, ezdxf 1.4.5 C uzantılı; özel veri kopyalanmadı) motor paketi: 3320 passed, 7 skipped; kalan başarısızlıkların hepsi Qt DLL'inin Wine altında yüklenememesi (ortam; gerçek Windows CI'da Qt testleri daha önce geçiyordu). Kök neden ölçüldü: Windows UCRT `sin`/`cos`/`atan2` girdilerin ≈ %4'ünde macOS'tan son bitte farklı (sin 17/399, cos 18/399, atan2 7/399; `hypot`, `radians`, Matrix44 çarpımı aynı). Bu yüzden motor çıktısını bit bit özetleyen yedi altın kayıt testi yalnız kayıt platformunda (macOS arm64) karşılaştırılır (`testler/altin_platformu.py`, gerekçeli atlama). Eski yol ile gezgin yolunu aynı süreçte karşılaştıran testler her platformda koşar ve Windows'ta geçti. Linux (glibc) ve Python 3.11 yerelde denenmedi.

### 89.7 Süre ve bellek (yalıtılmış, dönüşümlü, iki tur; `e79aceb` ↔ `16e883c`)

| Pafta | Analiz eski (s) | Analiz yeni (s) | Değişim | Tepe RSS eski (MB) | Tepe RSS yeni (MB) |
|---|---|---|---|---|---|
| G02 | 70,3 / 71,8 | 59,7 / 60,8 | −%15 | 2.085 | 1.855 |
| G04 | 74,3 / 76,0 | 65,7 / 67,5 | −%11 | 1.780 | 1.830 |
| P073 | 60,8 / 61,7 | 53,6 / 54,5 | −%12 | 1.730 | 1.730 |
| G06 | 58,0 / 60,4 | 52,5 / 53,1 | −%11 | 1.689 | 1.467 |

Rapor özetleri turlar arasında aynı; G04'ün eski/yeni özet farkı §87'deki envanter koordinatı son basamak farkıdır. Takas yok. Eski motorun turlar arası oynaması bu kez 2,4 s'ye kadar çıktı. −%50 hedefine ulaşılmadı (sahip: zorunlu değil). Bellek: G02 −230 MB, G06 −222 MB, G04 +50 MB, P073 aynı.

### 89.8 Sahip kararı bekleyen yeni durumlar

- Perde: ezdxf'in parçaladığı iç içe referansın (eğik extrüzyon + eşit olmayan ölçek) parçaları üst referansın katmanını alıyor; ayna durumda iç referans sessiz düşüyor. Katı `xfail` ile kayıtlı; düzeltme tespit davranışını değiştirir.
- Kolon: ilk hücresi geçersiz dizinin geçerli hücreleri hâlâ bütünüyle reddediliyor.
- Gezgin istekleri (yeni özellik sayıldı, yapılmadı): `Atlanan` olayında beklenen/beklenmeyen hata ayrımı; kopya referansın kendi handle'ı.

### 89.9 Gerçekten kalan sürüm engelleri

1. Deney dalı hiç CI'da koşmadı. Ubuntu 3.11/3.14, Windows, macOS işleri ve paket iş akışları için dalın `main` dışı bir uzak dala gönderilmesi gerekir: sahibin onayı.
2. Sahip doğrulamaları: 730 adaylık manuel değerlendirme, H01 çift işaretler, SCA-004 (G01 üç aday), 5,994–5,999 oran bandı (mühendis geri bildirimi), 89.8'deki iki yeni karar.
3. Ölçek kuralı farkı: deney dalı yayımlanan betadan farklı ölçek kuralı taşır (sahibin §69 kararı: önceki deney kuralı + kimlik şartı). `main`'deki README “Known limitations” metni yayımlanan motoru anlatır; birleşmede güncellenmesi gerekir.
4. Gerçek Windows masaüstünde arayüz (küçük pencere, tema, DPI) hâlâ denenmedi; imza yok (Windows Authenticode yok, macOS yalnız ad-hoc, notarize değil).

### 89.10 CI doğrulama planı (onayla)

1. Gönderim öncesi: `gizlilik_tara.py <ağaç> origin/main` (bu uçta: iki bilinen kısaltma, bir yanlış alarm (genel bir fonksiyon adı); commit e-postası `main`'dekiyle aynı), `git diff --name-only origin/main..` içinde `dogrulama/`, `test_verileri/`, çizim veya görsel dosyası yok (bu uçta 0).
2. Dalı `main` dışı bir adla gönder (`deney/ortak-geometri`); `testler.yml` dört işte koşar. Beklenen: macOS'ta yedi altın kayıt testi koşar, Linux/Windows'ta gerekçeli atlanır; Qt testleri offscreen koşar. Python 3.11'de yeni kodun sürüm uyumu ilk kez sınanır.
3. `paket.yml` ve `windows-release.yml` iş akışlarını aynı dalda elle tetikle (paket + duman testleri; yayın adımı yok).
4. Yeşil olursa `main`'e birleştirme ayrı onaydır: önce README/belge çakışmaları, sonra 128 pafta tam mod ile `main` sonrası kayıt (v42).



## Astra K1 — Kiriş sınır çiftlerinde dönüşüm tutarlılığı (yerel deney)

Commit öncesi ölçümler, başlangıç e951350. Önceki genişlik ve kova düzeltmeleri korundu. İlk kenarı
referans almak, uç sapmasını sıra değişince L₂|sin δ| yerine L₁|sin δ|
yapıyordu. Olağan çiftlerde iki yön sınanır, izdüşümler ortak açıortayda
ölçülür. Kısa parçanın uzun kenarı %80 örtemediği durumda referans uzun
kenardır. Örtüşme 5O ile 4L karşılaştırılarak sınanır. Sayısal pay yalnız
ilgili koordinatlara bağlandı. Çakışan ortak ray taleplerine sıra ile öncelik
verilmez. Kapalı kirişlerin boyu yerel eksenlerinde ölçülür.

- Fiziksel sınır deneyinde 22 × 108 gösterimde 268 → 0 sapma. Bunların 53'ü
  iki yönde de uç sınırını arama tercihine bağlı. 2.921 geçerli üretici
  girdisinde kaynak grubu farkı sıra/yön için 28 → 0, bileşik dönüşümde 36 → 0.
  Bu deneylerin doğruluk referansları farklıdır.
- G01 iki bölgede, K100 ve H01'de güvenilir kaynaklar değişmedi. K100'de
  belirsiz sayısı 111 → 79. Çıkan 32 çizgi ham DXF'te sekiz aks balonuna ait.
  H01'de onaylı 77 kiriş bulundu, altı fazla adayın doğruluğu belirsiz.
- Altı yeni test eskide başarısız, adayda başarılı. Altı mevcut kiriş xfail
  işareti kaldırıldı. Tam pakette aynı sonlu olmayan destek ucu için iki hata
  görüldü. Sonlu uç kontrolü sonrası hedefli paket 342 passed, 3 xfailed.
  Tam paket tekrarlanmadı. Gerçek pafta regresyonu istek üzerine durduruldu.
  Bu ilk karşılaştırmalar sonlu uç kontrolünden önce yapıldı.
- İzole eşleştirme ölçümü iki sentetik grupta yaklaşık %13 ve %23 yavaşladı.
  Tam doğrulama ve belirsiz eşleştirme tercihlerinin incelemesi açık.

## §90 İnternetten toplanan gerçek statik pafta veri seti ve buna göre yapılan geliştirmeler (2026-12-20 – 2026-12-21)

Bağlam: geliştiricinin talebi: internetten gerçek DWG/DXF/IFC statik paftaları bul, doğrula, indir; sentetik veri üretme; sonra bu verilere göre aracı geliştir; **push yapma** (gönderimi geliştirici yapacak). Çalışma bir bulut oturumunda yapıldı (Linux x86_64, Python 3.13.18, ezdxf 1.4.5; ACadSharp okuyucusu Ubuntu arşivindeki .NET 10.0.116 ile `linux-x64` için derlendi). Taban: `main` ucu `68466a9` (§89 işleri bunun atası). Değişiklikler commit edilmedi; oturum dalı `claude/determined-tesla-251rnv` uzakta `68466a9`'da duruyor. Bu bölüm yalnız kod (TR-…, INT-…, IFC-…) kullanır; kaynak adresleri ve lisans notları Git dışındaki `pafta_dataset/manifest.json` ile `pafta_dataset/RAPOR.md` içindedir.

**Kanıt düzeyi:** veri setindeki hiçbir dosyanın elle doğrulanmış GT'si yoktur. Aşağıdaki her sayı düzey 2'dir (gerçek pafta tutarlılığı: değişikliğin etkisi ve kararlılığı); doğruluk değildir.

### 90.1 Veri seti

- `pafta_dataset/` (yeni `.gitignore` satırı; ayrıca `*.ifc`, `*.ifczip`, `*.ifcxml`). 77 dosya, 203 MB: TR 16, uluslararası 42, IFC 19. Biçim: DWG 41, DXF 17, IFC 19. Analize giren çizim: 58 (41 DWG + 17 DXF).
- TR: Sta4CAD v12 DWG çıktıları (kalıp planı, kolon aplikasyonu, temel aplikasyonu, tünel kalıp, güçlendirme, mantar döşeme; ayrıca plan olmayan kiriş/nervür açılımları ve perde detayı), bir ruhsat projesinden kırpılmış beş DXF (KM/VM önekli Türkçe katmanlar, 1/100) ve güncel bir Sta4CAD sürümünün başka bir DWG kitaplığıyla yazdığı deneme modeli (gerçek yapı değil; yalnız okuyucu biçimi için tutuldu, raporda işaretli).
- Uluslararası: ABD Revit ihraçları (gerçekten inç birimli), Hindistan (R14 DXF), Mısır, Nijerya, Bangladeş, Kazakistan (Rusça), İspanya, Fransa (LibreCAD), Çin (makale veri eki), Tekla Structural Designer; kat/çatı kalıbı (framing/GA), temel, kolon yerleşimi ve detay paftaları.
- IFC: Revit 2011–2025, Tekla 16.1–2022, ArchiCAD 18 ve iki Japon/Çin aracı; IFC2X3 ve IFC4; biri uluslararası DWG paftalarıyla aynı projenin yapısal modeli.
- Toplama: altı bağımsız arama ajanı (GitHub kod/depo araması, web araması, IFC depoları, veri kümeleri) 104 tekil aday buldu; yedi doğrulama ajanı her adayı indirip sihirli bayt, katman, varlık sayısı ve README/LİSANS ile çürütmeye çalıştı. ezdxf/ezdwg imzalı ya da betikle üretildiği kodundan görülen adaylar alınmadı (talebin "sentetik yok" şartı). Doğrulamadan sonra yedi dosya çıkarıldı: kullanıcı yükleme klasöründe, aynı ağaçta kişisel belgeler bulunan bir web uygulaması çizimi (gizlilik; yerel kopyalar silindi), plan olmayan bir istinat detayı, ahşap çatı planı, iki test fikstürü, oyuncak bir IFC ve kaynağı belirsiz bir IFC.
- Her dosya SHA-256 ile sabitlendi. `kaynaklar.json`'dan boş klasöre yeniden indirme: 77/77 dosyanın SHA-256'sı aynı. Bu oturumun ağı yalnız izinli adreslere çıkabildi (GitHub ve paket depoları); IFC depoları ve CAD paylaşım siteleri bu yüzden denenemedi, `RAPOR.md` bunları ayrı listeler.

### 90.2 Yeni araç `tools/veri_seti.py`

Komutlar: `indir`, `denetle`, `dogrula`, `yenile`, `cikar`, `analiz`, `karsilastir`, `rapor` (`python -m tools.veri_seti <komut>`). İndirilen her dosya güvenilmez sayılır:

- **İndirme:** yalnız https (yönlendirme de https olmak zorunda; https'ten http'ye inen yanıt reddedilir), boyut sınırı (400 MB), Content-Length eksik gelirse yeniden deneme ve red (CPython `read(amt)` erken bitişte hata vermez), SHA-256 denetimi. Bir kaynak önce çalışma klasöründe işlenir ve ancak tamamı başarılıysa yerleştirilir (eski dosyalar yedeklenip hata hâlinde geri konur); bir kaynaktaki herhangi bir istisna yalnız o kaynağı başarısız yapar, sonraki kaynaklar işlenir ve manifest yazılır.
- **Arşiv:** üye yolu yalnız adından denetlenir, dosya sistemine dokunulmaz (Windows'ta UNC adını çözmek o sunucuya bağlanmak demektir): mutlak yol, `//sunucu`, `\\sunucu`, sürücü harfi, `:` ve `..` reddedilir; ters bölüyle biten ya da MS-DOS dizin bitli girdiler dizin sayılır; sembolik bağlantı atlanır; büyük/küçük harf duyarsız aynı ada ikinci üye yazılmaz; açılmış boyut (4 GiB) ve öğe sayısı (20.000) sınırlı; şifreli/desteklenmeyen üye kaynak hatasıdır. RAR/7z yalnız `bsdtar` ile: önce listelenip yollar ve bildirilen boyutlar denetlenir, açma sırasında klasör boyutu izlenir ve sınır aşılınca süreç durdurulur (incelemenin 43.851 baytlık 300 MB'lık 7z bombası diske tek bayt yazılmadan reddedildi). Üye sırası POSIX yol dizgisine göredir (Windows'ta da aynı kod).
- **Biçim tanıma:** baytlardan; ASCII DXF satır satır (düzenli ifade geri izlemesi yok; incelemede 105 baytlık bir girdi eski ifadeyi 11 s kilitliyordu), BOM'lu DXF ayrıca işaretlenir (motor BOM'lu DXF'i okumaz), `ISO-10303-21` dosyası ancak `FILE_SCHEMA` IFC ise IFC'dir, değilse `step`.
- **Envanter:** DXF başlık değerleri, yalnız yapısal desene uyan katman adları (xref ve `$0$`, `$1$`… bind önekleri atılarak; A-/I- disiplin önekli mimari katmanlar ve AKSESUAR gibi sözcük içi eşleşmeler sayılmaz), varlık ve yazı türü sayıları. Kişi adı, kurum, antet yazısı, `$LASTSAVEDBY` ve IFC `FILE_NAME` ad/yazar/kurum/onay alanları kopyalanmaz; `FILE_NAME` tam yedi alana ayrışmazsa hiç okunmaz; çözülemeyen baytlı katman adları kaçış dizisiyle yazılır.
- **Türk eleman etiketi ipucu:** S/SB/SZ, K/KB/KZ, P/PB/PZ + kesit (`K301 (25/50)`). Mimari paftalarda yalın K ve P doğrama işaretidir (`K1 90/210` kapı, `P1 120/150` pencere): yalın K'de ikinci değer ≥ 200, yalın P'de birinci değer > 60 ya da ikinci < 100 sayılmaz; kat/bodrum harfli işaretler (KZ, PB…) hep sayılır. Örnekler veri setindeki gerçek yazılardır (Sta4CAD `K301  (25/50)`, ruhsat projesi `KZ0003  (120/50)`, `PB0900 (40/95)`).
- **Analiz (`analiz`):** her çizim ayrı süreçte ve ayrı süreç grubunda, kendi geçici klasörüyle; zaman aşımında bütün grup (DWG okuyucusu dahil) durdurulur. Masaüstü akışı: `temizle` + `aks_uret`. Üç yol: otomatik; birim durmasında etiket ölçeği önerisinin kabulü; manifestteki `$INSUNITS` mm/cm/m ise başlık biriminin kullanıcı seçimi gibi zorlanması. Uluslararası klasör EN 1998-1 profiliyle, TR klasörü TBDY 2018 ile. Kaynak SHA-256 önce/sonra; kaynak değişirse çıkış kodu 1. Motorun okuyamadığı DXF `DXF_OKUNAMADI`, çökme `COKME`. Tam rapor özeti: yol ve geçici klasörler yer tutucuya, DWG çıktısının bayt sayısı (`output_bytes`, üretilen DXF kendi kayıt zamanını taşır; aynı DWG'nin iki analizinde 498.119 / 498.117) `<degisken>`'e çevrilip SHA-256 alınır. `--rapor-dizini` normalize raporları yazar ve aynı çizimin eski raporlarını siler.
- **Karşılaştırma (`karsilastir`):** durum, neden kodu (`Tür [KOD]`), kaynak değişimi, yol yol sayımlar, katmanlar, kiriş katmanı önerisi, küme önerisi, etiket ölçeği ve tam rapor özeti.
- Testler `testler/test_veri_seti.py` (120; ağ kullanmaz, `file://` ve sahte yanıt nesneleri).

### 90.3 Bağımsız inceleme

Dört inceleme ajanı (araç güvenliği, araç doğruluğu, katman kuralı, DWG köprüsü ve testler) 28 bulgu verdi; dört doğrulama ajanı her bulguyu incelenen sürümün kopyasında yeniden üretip çürütmeye çalıştı: **28'i de doğrulandı**, hiçbiri çürütülmedi. Hepsi düzeltildi ve her biri için test yazıldı (§90.2'deki güvenlik maddelerinin çoğu bu bulgulardır). Önemlileri: RAR/7z sıkıştırma bombası, DXF tanıma ifadesinde üstel geri izleme, UNC adının çözülmesi, https'ten http'ye yönlendirme, eksik gövdenin tam sayılması, tek bozuk kaynağın bütün indirmeyi düşürmesi, `yenile`nin DWG envanterini silmesi, `karsilastir`ın kaynak değişimini ve neden farkını görmemesi, zaman aşımında DWG okuyucusunun öksüz kalması, tablo köprüsünün tür-adet denetimini zayıflatması (§90.4 1b), EN kuralının iki harfli ve xref önekli mimari adları kaçırması, arayüzün plan önerisinin profil dışı kalması ve iki testin hiçbir şeyi sınamaması (Windows yolunu JSON metninde aramak; Program.cs yerine sabit dizgi sınamak).

Ayrıca kendi kontrollerimde iki hata buldum: (a) tablo köprüsünün ikinci sürümü varlık sayısını tablolar çıkarıldıktan **sonra** yazıyordu; Python tarafı tür sayılarıyla tutmadığı için tablo içeren her DWG'yi reddetti. Sahte okuyuculu testler bunu göremez; gerçek dönüşümle yakalandı, kaynak metni sınayan test eklendi. (b) Kapı/pencere işaretlerini dışlamak için etiket ipucundan yalın K/P'yi çıkarmıştım; Sta4CAD kiriş etiketleri (`K301 (25/50)`) de gitti (TR-004 30 → 0). Sayısal ayırt ediciyle geri alındı (§90.2).

### 90.4 Değişiklikler (motor, köprü, arayüz)

1. **DWG köprüsü (`pafta/dwg_sidecar/Program.cs`).** (a) `Could not read LAYOUT with handle` artık engellemeyen `DegradedLayout` bildirimidir: LAYOUT bir sayfanın çizdirme ayarıdır, geometri değildir; DIMSTYLE emsali gibi raporda görünür ve inceleme ister; model uzayı ve blokların tür envanteri Python tarafında yine karşılaştırılır (geometri kaybı yine reddedilir; test). Etkisi: güncel Sta4CAD'in başka bir kitaplıkla yazdığı DWG (TR-001) açılıyor. (b) ACadSharp'ın DXF yazıcısı `ACAD_TABLE` yazamadığı için tablo içeren her DWG reddediliyordu (INT-027, INT-034). Motor DXF girdisinde `ACAD_TABLE`'ı hiç okumaz; tablo artık analize verilen DXF'e yazılmaz ve handle'ı, görüntü bloğu ve öğe sayısıyla engellemeyen `TableNotAnalysed` bildirimi olarak raporlanır (Python raporunda `warning_counts`/`warning_samples`); kaynak envanteri tablo çıkarılmadan önce sabitlenir, kayıp yalnız kritik olmayan `ACAD_TABLE` tür farkı olarak görünür. İlk deneme (tabloyu görüntü bloğunun `INSERT`'i olarak yazmak) inceleme sonucu bırakıldı: fazladan `INSERT` yazıcının düşürdüğü bir `INSERT`'i tür-adet denetiminde gizleyebiliyordu, DWG yolu DXF yolunun okumadığı tablo hücrelerini analiz ediyordu ve yeni `INSERT` kaynakta olmayan bir handle alıyordu. Testler `testler/test_dwg_okuyucu.py` (+6), README güncellendi.
2. **Katman sözlüğü, yalnız EN 1998-1 profilinde (`pafta/katman.py`).** TBDY 2018 (varsayılan) sonucu değişmez: kurallar `_avrupa_profili()` kapılıdır; testler TBDY'de eski kararları sabitler. (a) PERDE sınıfına düşen ve adında yığma/mimari/bölme malzeme sözcüğü (BRICK, MASONRY, CMU, PARTITION, PARAPET, CURTAIN, GLASS, GYPSUM, DRYWALL, STUD, CLADDING, PLASTER…) geçen katman otomatik seçilmez; iki anlamlı sözcükler (BLOCK, LINING, FINISH) ve A-/I-/L- disiplin öneki (xref `|` ve `$n$` bind önekinden sonra, iki harfli belirteçler dahil) yalnız adda yapısal sözcük (SHEAR, STRUCTURAL, RC, CONCRETE, BEARING…) yoksa dışlar. Dışlanan katman `KATMAN_BAGLAMI_BELIRSIZ` (bağlam `MIMARI`) bulgusuyla bildirilir, kullanıcı elle seçebilir. K- (İsveç SB11'de yapı) ve S- önekleri dokunulmaz. (b) Çoğul WALLS yalnız S- öneki ya da yapısal sözcükle PERDE olur; yalın WALLS bir gerçek paftada mimari duvarlardı (ilk sürüm 64 belirsiz eleman ekledi; daraltıldı). (c) Tekla Structural Designer adları: `COLN`/`COLNS` → KOLON, `ANOTGRID` → AKS. Testler `testler/test_katman_mimari_duvar.py` (70).
3. **Arayüz (`gui/yukleme.py`, `gui/app.py`).** Yükleme sırasındaki plan bölgesi önerisi seçili yönetmelik profilini kullanır (önceden her zaman TBDY 2018'le çalışıyordu; EN profilindeki TSD kolon katmanıyla öneri 0 çıkıyordu). Test `testler/test_gui_yukleme.py` (+1).
4. **Hız (`pafta/kiris_eslestirme.py`).** `_eslestirme_ayri_kiris_etiketi_olan_parcalar` içindeki yerel eş grubu hesabı önbelleğe alındı. Eşler yalnız parça listesine, orta nokta ızgarasına ve sabit ayarlara bağlıdır; ikisi de köprüleme ve birleştirme boyunca değişmez (liste yerinde değiştirilmez, işlev birleştirmeden sonra çağrılmaz). Önbellek liste ve ızgaranın kendisini tutar, biri değişirse boşaltılır; ilk sürümdeki `id()` anahtarı, serbest kalan bir listenin adresinde kurulan yeni listeyle eşleşebilirdi (bugünkü çağrı düzeninde olmuyordu; son kontrolde sağlamlaştırıldı). Kiriş altın kaydı (bu makinede değişmemiş kodla yazılıp yeni kodla karşılaştırıldı): 3.000 girdi fark 0 (8,01 → 7,17 s), 17 hedefli girdi fark 0, 400 büyük sahne fark 0 (41,7 → 30,8 s); son kodla üçü de yeniden fark 0.
5. **`.gitignore`**: `/pafta_dataset/`, `*.ifc`, `*.ifczip`, `*.ifcxml`.

### 90.5 Ölçüm: taban ↔ yeni (aynı 58 çizim, aynı koşturucu)

Yöntem: iki koşu da son `tools/veri_seti.py` ile yapıldı (rapor normalizasyonu koşturucudadır); taban için motor ağacı `68466a9` (ayrı çalışma ağacı) ve aynı kaynaktan derlenmiş eski okuyucu (`PAFTA_ACADSHARP_READER`), yeni için çalışma ağacı ve yeni okuyucu. Dört koşu eşzamanlıydı (taban/yeni × 57 çizim / INT-035; 4 çekirdek). Uluslararası klasör EN 1998-1, TR klasörü TBDY 2018 ile. Karşılaştırma: `karsilastir` alanları ve her yolun (otomatik, etiket ölçeği, başlık birimi) tam rapor özeti.

57 çizim (INT-035 hariç):

- 47 çizimde üç yolun da tam rapor özeti aynı. TBDY ile koşan 16 TR paftasının 15'i aynı; farklı olan TR-001 önceden hiç açılmıyordu.
- Çökme 0 / 0; kaynak SHA-256 değişimi 0 / 0. Durum: taban TAMAM 11, `BIRIM_DURDU` 43, `DWG_OKUNAMADI` 3; yeni TAMAM 12, `BIRIM_DURDU` 45, `DWG_OKUNAMADI` 0. Yenideki duruş nedenleri: inç/feet başlığı 25, belirsiz birim 10, başlık–geometri tutarsız 6, başlık uyuşmuyor 4. Etiket ölçeği yolu TAMAM 10 → 11; başlık birimi yolu TAMAM 12 → 11 (INT-004 artık otomatik yolda TAMAM).
- Toplam analiz süresi 286,8 → 281,4 s (eşzamanlı koşu, kaba); en yüksek tepe bellek 629,8 → 628,0 MB.

On farkın hepsi (P = perde + perde adayı, B = dikey belirsiz):

| Kod | Kaynağı | Taban | Yeni |
|---|---|---|---|
| INT-027, INT-034 | köprü, `TableNotAnalysed` | `DWG_OKUNAMADI` | `BIRIM_DURDU` (inç başlığı; motor inç desteklemez) |
| TR-001 | köprü, `DegradedLayout` | `DWG_OKUNAMADI` | otomatik `BIRIM_DURDU` (inç başlığı); etiket ölçeği yolu (1/50) TAMAM: K9 P0, kiriş 10/4, aks 3/2 |
| INT-004 | Tekla `COLN`, `ANOTGRID` | otomatik `BIRIM_DURDU`; başlık mm yolu K0 P6, kiriş 37/4, aks 0/0 | otomatik TAMAM (mm, geometriden): K25 P6, kiriş 37/4, aks 7/7 |
| INT-001 | perde katmanı `Brick Wall` → `S-Walls` (S- öneki, çoğul) | K58 P87 B171 | K58 P126 B192 (kolon, kiriş, aks aynı) |
| INT-036 | `balcony and paraphet wall` çıktı | P6 B103 | P5 B65 (başlık mm yolu) |
| INT-038 | `BRICK WALL`, `PARAPET WALL` çıktı | P7 B227 | P4 B225 (başlık mm yolu) |
| INT-024 | `A-WALL` çıktı | B202 | B197 (başlık mm yolu) |
| INT-006 | `BLOCK WALL` çıktı | sayımlar aynı | yalnız rapor özeti farklı |
| INT-031 | `A-WALL`, `A-WALL-PATT`, `I-WALL`, `L-SITE-WALL` çıktı | sayımlar 0 | yalnız rapor özeti farklı |

Kolon ve kiriş sayısı değişen çizim yok; tek istisna INT-004 (kolon katmanı artık tanınıyor, birim geometriden kanıtlanıyor). Perde ve belirsiz sayısındaki değişim EN profilinde mimari duvar katmanlarının perde katmanı olmaktan çıkmasıdır; bu duvarların taşıyıcı olmadığı yalnız katman adı ve önekiyle söylenebilir, GT ile doğrulanmadı.

INT-035 (48.873 nesne, EN 1998-1): otomatik yol `BIRIM_GEO_TUTARSIZ`'da durur. Yeni kodla başlık mm yolu: K2348 P29 B556, kiriş 4/1703, aks 341/270; perde katmanlarından `AR-wall` (iki harfli mimari belirteç) çıktı. Süre 984 s (dört koşu eşzamanlıyken), tepe bellek 1,71 GB. Değişmemiş kod aynı anda başlatıldı ve 2.600 s'de hâlâ kiriş eşleştirmesinin ilk aşamasındaydı (köprüleme; py-spy yığınının tepesinde bu oturumda önbelleğe alınan `local_peer_groups`); yani bu paftada hızlanma en az 2,6 kattır. Kesin oran ve kiriş sonucunun eski kodla eşitliği bu paftada ölçülmedi; sonucun değişmediği altın kayda ve 47 aynı gerçek paftaya dayanır.

Son kontrol: önbellek sağlamlaştırıldıktan sonra (§90.4 madde 4) yeni motor 58 çizimde yeniden koşturuldu; 57 çizim ve INT-035'in hepsinde `karsilastir` farkı 0, üç yolun rapor özetleri ilk yeni koşuyla aynı (INT-035 1.085 s, daha yoğun yük altında).

### 90.6 Değiştirilmeyen bulgular (sahip kararı ya da ölçüm gerektirir)

1. **İnç/feet birimli gerçek paftalar** (ABD Revit ihraçları): motor yalnız mm/cm/m kabul eder (`BIRIM_BASLIK_DESTEKLENMIYOR`); kullanıcı da inç seçemez (CLI `--birim mm|cm|m`). Altyapı (`OlcekModeli`, kalibrasyon) inç için sabit ölçekle genişletilebilir; birim en hassas alan olduğu için yapılmadı. Ayrıca bazı metrik paftalar varsayılan imperial şablondan inç başlığı taşır.
2. **TR, "VM Kolon İzi" katmanı (TR-015):** otomatik katman seçiminde başka kattaki kolonların izleri (47 kapalı çizgi) de kolon katmanı sayılıyor; etiket ölçeği yolunda (açık seçim) olmuyor. "İZ/İZİ" sözcüğünü görünüş bağlamına almak TR sonucunu değiştirir: 128 paftada ölçülmeden yapılmadı.
3. **EN kapılı katman kurallarının TR'ye açılması:** mimari duvar kuralı TBDY profilinde kapalı. Türkçe karşılıkları (tuğla, bims, bölme duvar katmanları) için ayrı sözcük listesi ve özel 128 pafta ölçümü gerekir; yapılmadı.
4. **Kolon katmanı adı olmayan ya da kolonları 0 katmanında olan paftalar** (INT-026 ve benzerleri): motor ad tahmini yapmaz; kolon bulunmaz. Çince katman adları (柱/梁/轴线) sözlükte yok (kapsam TR + Avrupa).
5. **PDF'ten içe aktarılmış pafta** (INT-025): katman bilgisi yok, analiz anlamsız; motor doğru biçimde birimde duruyor.
6. **Aks sayıları:** bazı paftalarda belirgin dengesizlik (TR-017: 54 düşey / 1 yatay, kırpılmış yarım plan); çok çizimli tek modelde aks sayısı yüksek (INT-002). GT olmadan değerlendirilmedi.
7. **48 bin nesneli pafta (INT-035) süresi:** yeni kodla 984–1.085 s ve 1,71 GB; değişmemiş kod 2.600 s'yi geçti. Kalan sıcak noktalar `_eslestirme_section_supported_fragment_continuation` ve `_eslestirme_t_birlesiminde_sinir_devami` (ikili döngüler); dokunulmadı.
8. **Köprü bildirim politikası:** `DegradedLayout` ve `TableNotAnalysed` engellemeyen ama inceleme isteyen bildirimlerdir; DIMSTYLE emsaline dayanır. Sahibin onayı istenir.

### 90.7 Testler

Tam paket (bu oturumdaki bütün değişikliklerle, Linux, Python 3.13.18): **4585 passed, 16 skipped, 4 deselected, 6 xfailed** (201,5 s; önbellek sağlamlaştırıldıktan sonra yeniden: aynı sayılar). Python 3.11.18 ile (CI'ın en düşük sürümü, geçici ortam) yeni ve değişen üç test dosyası: 218 passed. Taban `68466a9` aynı makinede: 4388 passed, 16 skipped, 4 deselected, 6 xfailed. Yeni: `test_veri_seti.py` 120, `test_katman_mimari_duvar.py` 70, `test_dwg_okuyucu.py` +6, `test_gui_yukleme.py` +1. CI'da koşmadı (gönderim yok); Windows ve macOS'ta denenmedi.

### 90.8 Gönderim

Commit ve push yapılmadı. Değişen ve yeni dosyalar üçüncü taraf adları (veri setindeki kişi/kurum/proje adları, 79 desen) ve kişisel bilgi için tarandı: üçüncü taraf ad desenlerinde 0 eşleşme; e-posta biçimli 16 eklenen satırın hepsi `@pytest.mark` süsleyicisi; yerel yol ve oturum izi 0. Veri seti, analiz çıktıları ve okuyucu derlemesi Git dışındadır.
