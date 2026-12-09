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

> **Bölüm numaraları hakkında (2026-12-10).** §45–§59 ve §61, kodu henüz depoya girmemiş yerel
> çalışmaların kayıtlarıdır; çalışma kopyasında tutulur ve ilgili kod depoya girdiğinde buraya
> eklenecektir. Aşağıdaki §60, §62 ve §63'ün kodu, testleri ve denetim aracı bu belgeyle aynı
> daldadır; üç ayrı commit, şu sırayla: `89618cd` etiket metni okuma (§62), `61fec7b` perde
> düzeltmeleri (§60), `f0e1560` perde arama dizinleri (§63). Üçü de yalnız sentetik çizimlerde
> doğrulandı; gerçek paftalardaki etkileri ölçülmedi.

## §60 Perde motoru doğrulaması (2026-12-10)

`pafta/perde.py` (tamamı okundu) ve `pafta/perde_etiket.py` ürün fonksiyonları sentetik çizimlerde
doğrudan koşturuldu. Beklenen kayıtlar çizimi üreten parametrelerden gelir, motordan değil
(`tools/perde_audit.py`). Değişiklik öncesi kopya özel klasördedir
(`dogrulama/perde_20261210/perde_once.py`, SHA `e8d980bc236d…`); bu bölümün sonundaki ara durumun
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
  olduğu (3.000 rastgele sınır) ayrıca sınanır. Tam pytest sonucu §63'tedir.
- **Sınırlar:** yalnız sentetik. Düzeltmelerin gerçek paftalardaki etkisi ölçülmedi: köşegen/yatay
  düzeltmesi yeni `LINE_PAIR` kaydı üretebilir, kaynak ilişkisi düzeltmesi rapor içeriğini
  değiştirir. Perde aşamasının gerçek paftalardaki süre kazancı ölçülmedi. Perde sınıfının
  gerçek doğruluğu için insan GT'si gerekir; bu bölüm onu vermez.
- **Kayıt (özel):** `dogrulama/perde_20261210/denetim/` (`results.jsonl`, `summary.json`), SHA
  kayıtları ve değişiklik öncesi kopyalar aynı klasörde.

## §62 Katman önerisi: etiket metninin konumu ve yönü (2026-12-10)

§60'ın ikinci açık bulgusu. Proje sahibi “programı iyi yönde etkileyecekse yapalım” dedi; okuma
hatası olduğu için düzeltildi. Değişiklik öncesi kopyalar `dogrulama/perde_20261210/`
(`perde_etiket_once.py` SHA `db0c23a27734…`, `kiris_etiket_once.py` SHA `d4d82d94235d…`).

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
Karşılaştırma tabanı §60 sonundaki dosyadır (üç düzeltmeyi ve nokta ızgarasını içerir; SHA
`810f84120012…`, `61fec7b` commit'indeki `pafta/perde.py` ile bayt bayt aynı; özel kopyası
`dogrulama/perde_20261210/perde_hiz2_oncesi.py`), yeni `pafta/perde.py` SHA `e6c277cf59a3…`.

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
  geçti. Tam pytest dalın temiz kopyasında her commit'te koşturuldu: taban 1667, §62 sonrası
  1795, §60 sonrası 1890, §63 sonrası **1917 passed / 4 deselected**.
- **Sınırlar:** yalnız sentetik; gerçek paftada perde aşamasının süre kazancı ölçülmedi. “Arada
  çizgi” kuralının çizginin ilk ucuna bakması (planda yüzler arasından geçip ilk ucu dışarıda
  kalan çok uzun çizgi engel sayılmaz) mevcut davranıştır, değiştirilmedi; testte sabitlendi.
- **Kayıt (özel):** `dogrulama/perde_20261210/` (`esitlik_hiz2.log`, `denetim_hiz2/`,
  `hiz2_sure.log`, `sha_hiz2.txt`, `sha_son.txt`, `perde_esitlik.py`, `perde_hiz2.py`,
  `etiket_eski_yeni.py`).
