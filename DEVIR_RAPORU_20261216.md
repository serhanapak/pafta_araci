# SCA devir raporu: geliştirme arası (2026-12-16)

Proje sahibi 2026-12-16'da geliştirmeye ara verdi. Bu belge, aylar sonra dönüldüğünde işe kaldığı yerden devam edebilmek için yazıldı. Başka bir yapay zekâ ajanı ya da geliştirici de bu belgeyle devralabilir.

Bu belge herkese açık depodadır. Bu yüzden gerçek pafta adı, kişi adı ya da dosya yolu içermez; paftalar `G01…`, `P001…`, `H01`, `T04…` kodlarıyla anılır. Gerçek paftalar ve özel kayıtlar yalnız proje sahibinin makinesindedir (9. bölüm).

---

## 0. Önce bunları okuyun

1. Bu belge.
2. `PROJECT_STATE.md`: "S.10 Beta 3 test sürümü adayı" ve "S.11 Geliştirme arası ve devir".
3. `CLAUDE.md`, "GÜNCEL DEVİR": §101 ve §100.
4. `docs/yol_haritasi.md`: kabul ölçütleri.
5. Yalnız proje sahibinin makinesinde (özel, GitHub'da yok): masaüstü `SCA-Beta3-Test-Surumu-Raporu-20261216/00_SABAH_RAPORU.md` ve `dogrulama/beta3_hazirlik_20261216/notlar.md`.

Bu belgedeki kurallar `CLAUDE.md`'deki kalıcı kuralların yerine geçmez. En önemlileri:
- main'e merge, release, force push ve dal silme sahibin açık onayını ister.
- Geometri, birim ve tolerans değişikliği sahibin onayını ister.
- "Yanlış ölçek önermek, öneri vermemekten daha ciddidir."
- Gerçek paftalar ve kişisel bilgiler GitHub'a konmaz.

---

## 1. Durum özeti

| Konu | Durum |
|---|---|
| Yayımlanmış son sürüm | `v0.2.2-beta.2` (GitHub ön sürümü; etiket `b959355`). Dokunulmadı. |
| `main` | `3b8d81f` (Beta 2 + DOI/arşiv belge düzeltmeleri). Dokunulmadı. |
| Beta 3 test sürümü adayı | Dal **`beta3/test-surumu`** (GitHub'da). Kod ağacı `7496aaa…`. Release yok, etiket yok. Uç commit ve CI sonucu: `PROJECT_STATE.md` S.11. |
| Karar | 5. bölüm |
| Deneysel ve doğrulanmamış işler | `yedek/20261216/…` adlı 21 yedek dal (2.3). Sürüme karışmaz. |
| Eski aday dalı | `rc/v0.2.2-beta.3` (2026-12-13). `beta3/test-surumu`'nun atasıdır; dokunulmadı. |

---

## 2. Dal haritası

### 2.1 Korunanlar (dokunulmadı)

- `main`;
- etiketler `v0.2.0-windows-rc.1`, `v0.2.2-beta.1`, `v0.2.2-beta.2` ve bunların GitHub sürüm sayfaları;
- uzak depodaki öteki bütün dallar.

### 2.2 Beta 3 adayı: `beta3/test-surumu`

Taban `1d3ce15`: motor dalı `duzeltme/beta3-motor` (`5e70065`) ile RC ve README birleşmeleri. Üzerine şu dallar birleşti. Adlar yereldir; uzakta yalnız birleşme geçmişinde görünürler.

| Yerel dal | Uç | İçerik |
|---|---|---|
| `duzeltme/beta3-motor` | `5e70065` | Beta 3 motoru: köşe kirişi, L/T/U kesitler (sahip onaylı eşikler), yuvarlak kolon, kolon–kiriş ağı, rapor şeması 2.0, (A) ölçek düzeltmesi |
| `beta3/kararlilik` | `21cdd9b` | Fuzz çökmeleri D1, D2, D3, D9 |
| `beta3/dagitim` | `29ed88e` | Test eden belgeleri, EN 1998-1 notu, SHA-256 doğrulama, lisans bildirimleri, paket küçültme |
| `beta3/hata-yonetimi` | `16230b8` | Kritik hatalar yeniden fırlatılır; 21 sessiz adım hatası `ADIM_HATASI_ATLANDI` olarak raporlanır |
| `beta3/genis-test` | `b58a018` | 5.500 senaryolu sentetik kampanya aracı, 82 test |
| `beta3/ux` | `d15efaf` | Görünür durum iletileri, İptal düğmesi, 5 tıklamada çıktı, hata ve gizlilik iletileri |
| `beta3/perde-kimlik` | `e73461f` | Bölge kopyasında perde kimliği; ortak nesne çelişkisi her yolda |
| `beta3/denetim-duzeltmeleri` | `8b22cc2` | Bağımsız denetimin bulguları: O1 bellek, O2 kaynak koruması, O3 ölçek vetoları, L2 günlük gizliliği, L3 kurulum |
| `beta3/sayi-bicimi` | `81b3f00` | Sayılar, ondalıklar ve süre birimi her dilde o dilin kuralıyla |
| `docs/readme-beta3` | `8f2eded` | README'deki Beta 3 uyarısı |

Windows kurulumu (`paketleme/windows/sca_kurulum.iss`, Inno Setup): dosya UTF-8 BOM ve CRLF satır sonlarıyla korunmalıdır.

### 2.3 Yedek dallar (`yedek/20261216/…`, GitHub'da)

Bu dallar 2026-12-16'da yalnız yedek amacıyla gönderildi: sürümün parçası değiller, birleştirilmezler.
- Her dalın uç commit'i dosya değiştirmez ve mesajı `[skip ci]` ile başlar, böylece CI çalışmaz.
- Asıl dal ucu, bu commit'in ebeveynidir.
- Geri almak için: `git fetch origin && git branch <ad> origin/yedek/20261216/<ad>^`.

| Yedek | Asıl dal ve uç | Ne |
|---|---|---|
| `beta3-aday-v77-oncesi` | `beta3/test-surumu` `601311f` | Son 128 pafta koşusu bitmeden alınan güvenlik yedeği. Aday dalın kendisiyle aynı içerik. |
| `deney/opus-kume-baslik-a` | `9108822` | Küme düzeyinde eşiksiz (a): kümenin kendi başlığı iki ölçek yazıyorsa öneri durur. v75'te G01 ve G02 doğru cm ipucunu kaybetti. **Önerilmiyor.** |
| `deney/opus-olcek-b-kollu` | `bec8184` | (B) önerisi. Sahip kararıyla Beta 3'e alınmadı. |
| `deney/opus-acik-zincir` | `e72e84c` | Açık kontur zinciri deneyi. Sahip kararıyla Beta 3'e alınmadı. |
| `deney/kayit-dogrulama` | `3c09b0e` | Yazılan DXF'in yapısal doğrulaması (deney) |
| `deney/plan-izgara` | `2fd5c0f` | Başlıksız kolon ızgarası tek plan bölgesi (ertelendi) |
| `aday/olcek-ve-kume` | `90b6a97` | 2026-12-10 ölçek/küme deneyi |
| `duzeltme/perde-insert-kontur`, `duzeltme/ortak-katman-hatch`, `duzeltme/geometri-kahin` | `7d46a07`, `1acce88`, `61f2a22` | 2026-12-11'de kullanım sınırıyla yarım kalan, DOĞRULANMAMIŞ düzeltmeler |
| `duzeltme/codex-benchmark`, `-devir`, `-x5`, `-dugme`, `-atomik` | `9fb3790`, `0f9edc2`, `d97fa32`, `0f55e37`, `6a5211f` | 2026-12-13 denetim bulgularının düzeltme dalları. Gönderilmiş hâlleri `performans/bellek-ux`'tadır; içerikleri farklı olabilir. |
| `yedek/paket-oncesi-011d715` | `011d715` | 2026-12-07 tarihli eski yedek |
| `calisma-kopyasi` | ana çalışma kopyası, `test/v0.2.1-windows-field-test` üstü | Commit edilmemiş değişikliklerin anlık görüntüsü: durum belgeleri, eski çalışma sürümleri, belge taslakları. İki kariyer belgesi bilerek dışarıda (2.4). |
| `astra-birim-geometri-matematik-calisma`, `astra-blok-geometri-matematik-calisma`, `astra-kiris-matematik-calisma`, `astra-perde-matematik-calisma` | `682f08a` üstü | 2026-12-12 ajan çalışma ağaçlarının commit edilmemiş değişiklikleri. Doğrulanmadı. |

Anlık görüntü dallarında (`calisma-kopyasi`, `astra-*`) uç commit'in kendisi değişiklikleri taşır. İçeriğini almak için `^` kullanmayın: `git switch -c <ad> origin/yedek/20261216/<ad>`.

### 2.4 Bilerek yalnız yerelde kalanlar

| Ne | Neden |
|---|---|
| `SCA_95_KALITE_HEDEFI_VE_YOL_HARITASI.md`, `SCA_KAPSAMLI_PROFESYONEL_VE_KARIYER_DEGERLENDIRMESI.md` | Kişisel kariyer değerlendirmesi içerir; yayımlama kararı sahibindir (`docs/yol_haritasi.md`). Yerel yedek dalı: `yedek-yerel/calisma-kopyasi-20261216`. |
| `dogrulama/`, `test_verileri/` | Gerçek paftalar ve özel kayıtlar (`.gitignore`). |
| Masaüstü raporları | Gerçek pafta kodları, ekran görüntüleri ve iç kayıtlar. |

### 2.5 Başkasına ait olduğu için dokunulmayanlar

- Codex'in çalışma ağacı (`~/.codex/worktrees/…`).
- `~/SCA-PyPI-20261214` (`packaging/pypi-prep-20261214`): commit edilmemiş 9 değişiklik var. Sahibi karar versin.

### 2.6 Gönderimden önce yeniden yazılan commit kimlikleri

Gönderilmemiş commit'lerde bir örnek Windows kısa ev yolu, gerçek bir kişinin adını taşıyordu. Bu ad hem bir commit mesajından hem de iki açıklama satırının ilk eklendiği commit'ten çıkarıldı. Dosya ağaçları değişmedi, son ağaç `7496aaa…`. Özel raporlar eski kimlikleri kullanır; eşleme:

| Eski | Yeni |
|---|---|
| `c6c55e3` (L2 günlük gizliliği) | `9cd0f9e` |
| `c508237` (test eden belgeleri) | `6f4ea08` |
| `d4cb51f` (denetim düzeltmeleri birleşmesi) | `66ddb78` |
| `11c013d` (sayı biçimi birleşmesi) | `90677f8` |
| `bf1eec4` (süre boşluğu birleşmesi; tam takım bu ağaçta koştu) | `4d28ebd` |
| `6e0f587` (açıklama satırları; artık dosya değiştirmez) | `8b22cc2` |
| `e005095` (eski son uç; v77 bu ağaçta koştu) | `601311f` |

Kimliği değişmeyenler: `ba4e0db`, `8339e12`, `0d63696`, `f1cde0b`, `3b1c7df`, `d953058`, `81b3f00`.

---

## 3. Beta 3 adayında neler var

Ürün kapsamı değişmedi: bir dosya, bir kat, bir betonarme kalıp planı. Mimari plan, kesit ya da donatı paftası kapsam dışıdır.

**Motor:**
- (A) ölçek düzeltmesi: iki ölçek yazan başlıkta etiket ölçeği önerisi durur. Bilinen bedeli: G01'in doğru 1:1 önerisi de kayboldu.
- Köşe kirişleri; L/T/U kesitli düşey elemanlar; yuvarlak kolonlar; kolon–kiriş ağı.
- Perde kimliği bölge kopyasında da doğru tutamağı taşır.
- Bağımsız denetimden sonra düzeltilenler:
  - O1: dev kolon kutusunun ızgarayı doldurması. Bellek 2.445 MB'tan 89 MB'a indi.
  - O2: dışa aktarma, harf farkıyla kaynağın üzerine yazabiliyordu.
  - O3: çalışamayan ölçek denetiminde öneri artık sunulmuyor. Sahibin onayını bekliyor (6. bölüm).

**Kararlılık ve hata yönetimi:**
- Fuzz çökmeleri D1, D2, D3 ve D9 kapandı.
- Kritik hatalar yutulmuyor.
- Atlanan adımlar raporda görünür.

**Dağıtım:**
- Tek dosyalı Windows kurulumu (Inno Setup), kullanıcı başına kurulum.
- Kaldırmada saha testi sonuçları korunur.
- SHA-256 doğrulama aracı ve belgesi.
- Lisans bildirimleri.

**Arayüz:**
- Durum çubuğu iletileri görünür; İptal düğmesi var.
- Açılıştan çıktıya 5 tıklama.
- Hata iletilerinde gizlilik maskesi.
- 7 dilde tutarlı sayı biçimi.

**Belgeler** (`docs/beta3/`):
- kısa kullanım kılavuzu (TR/EN);
- test eden değerlendirme formu (TR/EN);
- bağımsız doğrulama protokolü (TR/EN);
- dağıtım denetimi, SHA-256 doğrulama, uluslararası riskler.

---

## 4. Test ve doğrulama kanıtı

| Kanıt | Sonuç |
|---|---|
| Tam test takımı | 5.941 geçti, 12 katı xfail, 0 mantık hatası. Koşu `bf1eec4` ağacında yapıldı; son ağaçtan yalnız iki açıklama satırıyla ayrılır. Makineyi ısıtmamak için arka plan önceliğinde koştu. Bu kipte zaman sınırlı 6 arayüz testi düştü; normal öncelikte 6/6 geçti. |
| 128 gerçek pafta (özel) | v77, son ağaçta: v76 ile **128/128 aynı** (durumlar, eleman sayıları, sınıflar); kaynak dosyalar değişmedi, hata 0. G02 toplu koşuda sürücünün 20 dakika sınırına takıldı; tek başına yeniden koşuda 941 s'de bitti ve kaydı v76 ile aynı çıktı. Beta 2 ↔ Beta 3 farkları önceki oturumlarda açıklandı (`PROJECT_STATE.md` S.8–S.10). |
| Sentetik kampanya | 5.500 senaryo, bilinen doğruya karşı: 0 çökme, 0 takılma, 0 kolon↔perde ters sınıf, 0 sessiz yanlış birim. Çizim sırası, döndürme, öteleme ve aynalama sonucu değiştirmedi. |
| GT paftaları (P047, H01) | Beta 2 ile birebir aynı. **Doğruluk yüzdesi iddia edilmez.** |
| Fuzz (motor başına 29 koşu) | Beta 2: 10 çökme. Beta 3: 0 çökme, 6 denetimli durma; 1 bellek taşması bulundu ve düzeltildi (O1). |
| Gizlilik taraması | 2026-12-16'da gönderilen her commit için mesaj, yazar ve eklenen her satır tarandı: yedeklerde 203 commit ve 54 binden fazla satır, ayrıca aday dalın belge commit'i. Pafta adı, kişi adı, e-posta ve parsel bilgisi bulunmadı. |
| CI (GitHub Actions) | Bu belgeyle birlikte gönderilen commit `testler` (4 iş) ve `windows-kurulum` iş akışlarını başlattı. Sonuç: `PROJECT_STATE.md` S.11. Bu belge, CI'yı yeniden tetiklememek için sonradan değiştirilmedi. |

**Yapılmayanlar:**
- AutoCAD'de ekran üzerinde karşılaştırma: ekran denetimi kapalıydı. Yerine ezdxf çizimi ve nesne sayısı karşılaştırması yapıldı.
- Gerçek bir Windows masaüstünde elle deneme.
- `pip-audit` güvenlik açığı taraması: bağımlılık listesi dış servise gider, sahibin onayını ister.
- Yalıtılmış, tam güçte performans ölçümü.

---

## 5. Beta 3 için GO/NO-GO

**Karar (2026-12-16): motor ve otomatik doğrulama açısından GO; mühendislere dağıtım açısından NO-GO.** Dağıtım, aşağıdaki açık koşullar kapandıktan sonra sahibin onayıyla yapılır.

| Koşul | Durum |
|---|---|
| Son ağaçta tam test takımı temiz | Sağlandı: 5.941 geçti, 0 mantık hatası (4. bölüm) |
| Son aday için 128 pafta koşusu; her farkın açıklanması | Sağlandı: v77 (4. bölüm) |
| CI'da tam takım, 4 iş (`testler`) | Gönderimle başladı; sonuç `PROJECT_STATE.md` S.11 |
| Kurulumun derlenmesi; temiz Windows'ta iki kez kur, çalıştır, kaldır (`windows-kurulum`) | Gönderimle başladı; sonuç `PROJECT_STATE.md` S.11 |
| Gerçek bir Windows masaüstünde elle duman testi | AÇIK: test eden ya da sahip |
| İndirme adresi ve SHA-256'nın test eden belgelerine yazılması | AÇIK: release gerektirir; karar sahibin |

- CI işlerinden biri başarısız olursa dağıtım kararı, kusur giderilip CI yeniden geçene kadar NO-GO kalır.
- Bağımsız denetçinin kararı "koşullu GO, bugünkü hâliyle NO-GO" idi; önerdiği ortalama puan 57,8/100. Motorda saha testini tek başına durduracak kritik ya da yüksek önemde kusur bulmadı.
- Denetçinin bulduğu O1, O2, O3, L2 ve L3 düzeltildi; denetçi bu düzeltmeleri yeniden denetlemedi. O3 sahibin onayını bekliyor (6. bölüm).

---

## 6. Proje sahibinin vermesi gereken kararlar

**Motor (onay ister):**
1. **O3** (`8339e12`, uygulandı, tek commit'le geri alınabilir).
   - Ölçek önerisini yalnız durdurabilen bir denetim hata verirse öneri artık sunulmuyor.
   - 2026-12-10'da sabitlenmiş bir testin beklentisi bilerek ters çevrildi.
   - Gerçek paftada etkisi görülmedi.
2. **O4: bölge (küme) yolunda yanlış 1/25 önerisi** (P094; P032 ve P103 doğrulanmadı). Seçenekler:
   - (a) test eden belgesindeki uyarıyla bırakmak (önerilen);
   - (b) `deney/opus-kume-baslik-a`'yı almak (önerilmiyor);
   - (c) küme önerisini tümüyle gizlemek.
3. Antet ve logo konturları "perde şekli adayı" olarak listelenmesin. Önerilen kural: içinde başlık ya da antet yazısı olan kapalı kontur düzensiz kontur adayı sayılmasın. Önce sentetik yeniden üretim testi yazılır; pafta adına özel kural yazılmaz.
4. G1–G6 sentetik kusurları (katı xfail testleriyle kayıtlı):
   - L/T/U perde;
   - yinelenen perde;
   - metre çiziminde blok kolon;
   - örtüşen kiriş parçaları;
   - sıfır alanlı çoklu çizgi;
   - `PERDELER` sözcüğü.
5. P1: FR, IT, NL ve PL katman sözcükleri (PILIER, COLONNA, KOLOM, SŁUP…).
6. Perde oran bandı 5,994–5,999: 2–3 mühendisin geri bildirimine kadar DOKUNULMAZ.

**Dış işlemler (onay ister):**
1. `paket.yml`'i `beta3/test-surumu` üzerinde elle başlatmak: macOS ve Linux paketleri.
2. `pip-audit`/OSV taraması.
3. İsteğe bağlı: CrossOver'da ayrı bir şişeye Inno Setup kurmak. CI kurulumu zaten derliyor.

**Arayüz ve belge:**
- Esc analizi iptal etsin mi? Şu an etmiyor; kılavuzlar da etmediğini söylüyor.
- Yeni bulgu kodları için rapor `sema_surumu` artırılsın mı?
- Ölü kod listesi silinsin mi?
- Kılavuzdaki yer tutucular CI derlemesinden sonra doldurulmalı: «INDIRME_ADRESI», «SHA256_DEGERI», «KURULUM_BOYUTU», «GERI_BILDIRIM_KANALI».
- Bağımsız doğrulama protokolü dondurulmadan önce 11 yer tutucu ve 14 karar (D1–D14) bekliyor. T1–T5 araçları henüz yazılmadı.

---

## 7. Geri dönüşte yapılacaklar (öncelik sırasıyla)

1. **Ortamı kurun.** Kaynaktan çalıştırma README'de anlatılır; geliştirici kurulumu `docs/kurulum.md`'dedir:
   ```
   python3 -m venv .venv
   .venv/bin/python -m pip install --upgrade pip
   .venv/bin/python -m pip install -e '.[gui,dev]'
   ```
   - DWG okuyucusu için .NET SDK gerekir (`docs/kurulum.md`).
   - Bağımlılıklar aylar içinde değişmiş olabilir: önce tam test takımını koşun ve sonucu bu belgedeki sayılarla karşılaştırın.
2. **Dalı alın.** `git fetch origin && git switch beta3/test-surumu`.
3. **CI sonucunu okuyun:** `PROJECT_STATE.md` S.11 ve GitHub Actions, `beta3/test-surumu`.
   - `testler`: tam takım, 4 iş.
   - `windows-kurulum`: kurulumu derler, sonra temiz Windows'ta iki kez kurar, çalıştırır ve kaldırır.
4. **Test eden paketini hazırlayın:**
   - `windows-kurulum` çıktısı `SCA-setup-win-x64` ve `SHA256SUMS.txt`'tir.
   - Kılavuzdaki yer tutucuları doldurun.
   - Release yalnız sahibin onayıyla yapılır.
5. **Gerçek bir Windows masaüstünde elle duman testi** yapın: kur, örnek pafta, çıktı, kaldır.
6. **AutoCAD'de görsel karşılaştırma:** özgün pafta ile SCA çıktısı (gece yapılamadı).
7. **Saha testi:** 2–3 bağımsız mühendis; form `docs/beta3/TESTER_DEGERLENDIRME_FORMU.md`.
8. **6. bölümdeki kararları** verin.
9. **Beta 4 adayları** (yedek dallardan ve raporlardan):
   - fuzz takılma sınıfları D4–D8, D10, D11;
   - G1–G6;
   - antet kuralı;
   - en uzun fonksiyonların bölünmesi;
   - paket küçültme;
   - iptal gecikmesi.
10. **Uzun vadeli hedef:** her ölçütte en az 95/100. Ayrıntılar yerel `SCA_95_KALITE_HEDEFI_VE_YOL_HARITASI.md` belgesindedir. Bağımsız denetimin önerdiği ortalama 57,8'dir, 95'e uzaklık 37,2.

---

## 8. Nasıl çalıştırılır

**Tam test takımı (macOS):**
```
PYTHONDONTWRITEBYTECODE=1 QT_QPA_PLATFORM=offscreen taskpolicy -b .venv/bin/python -m pytest -p no:cacheprovider -q
```
- `taskpolicy -b` makineyi ısıtmamak içindir. Bu kipte, süre sınırlı birkaç arayüz testi düşebilir; o testleri normal öncelikte yeniden koşun.
- Ağır işler sırayla ve tek süreç olarak koşar.

**128 gerçek pafta regresyonu** (yalnız sahibin makinesinde; özel veri gerekir):
```
PYTHONDONTWRITEBYTECODE=1 taskpolicy -b .venv/bin/python dogrulama/rc_20261210/surucu.py <ağaç> sonuclar_v78_<ad>.jsonl --paralel 1
.venv/bin/python dogrulama/araclar/tam_kars.py sonuclar_v77_beta3_son.jsonl sonuclar_v78_<ad>.jsonl
```
- Her farkın nedeni açıklanmalıdır; açıklanamayan fark geri alınır.
- Sürücünün pafta başına 20 dakika sınırı var. Arka plan önceliğinde G02 bu sınıra yaklaşır, makine başka işle meşgulse aşar (`PROJECT_STATE.md` S.11).
- Gerekirse G02'yi `--atla G02` ile dışarıda bırakın, sonra ayrı ve sınırsız koşturun: `taskpolicy -b zsh dogrulama/beta3_hazirlik_20261216/kanit_son/g02_tek.sh <ağaç> <çıktı.jsonl> <zaman.txt>` (özel).
- Sonraki koşu **v78**.

**Gönderimden önce gizlilik taraması:**
- Gönderilecek her commit'in mesajını, yazarını, eklenen her satırını ve dosya yollarını tarayın.
- Arama listesi şunlardan oluşur: özel eşleme dosyalarındaki pafta adları ve yol parçaları, kişi adları, e-posta adresleri, ev klasörü yolları, parsel/ada sözcükleri.
- İkili dosyaları (png vb.) gözle açıp bakın.
- Gönderilmiş geçmiş force push olmadan düzeltilemez; tarama bu yüzden gönderimden ÖNCE yapılır.

---

## 9. Özel veriler ve yedekleme uyarısı

`dogrulama/`, `test_verileri/`, masaüstündeki raporlar ve iki kariyer belgesi yalnız bu makinededir. GitHub'a konmamalıdır.
- Bunlar olmadan 128 pafta regresyonu, GT ölçümü ve görsel denetim yapılamaz.
- Disk arızasına karşı bunları GitHub dışında, özel ve şifreli bir ortama yedekleyin (örneğin şifreli harici disk).
- `/private/tmp` altındaki geçici çalışma ağaçları yeniden başlatmada silinebilir. İçerikleri 2.3'teki yedek dallara alındı.

---

## 10. Bilinen riskler

- Doğruluk yüzdesi ölçülmedi. GT yalnız iki paftada var, H01 de temiz bir holdout değil.
- Kurulum programı yerelde hiç derlenmedi; yalnız CI'da derlenir.
- Gerçek bir Windows masaüstünde elle denenmedi.
- Küme yolunda yanlış 1/25 önerisi (O4): kullanıcıya uyarıyla bildiriliyor.
- Belirsiz kiriş sayısı Beta 2'ye göre arttı: güvenilir/belirsiz 7.079/11.550'den 6.135/16.410'a; P014 tek başına +1.352 belirsiz. Kapsam ve güvenlik tercihidir, GT ile doğrulanmadı.
- Avrupa paftaları: EN 1998-1 profili deneyseldir. Hiçbir ülke için uyumluluk iddiası yoktur.
- Bağımlılık güvenlik açığı taraması yapılmadı.
- Fuzz takılma sınıfları (D4–D8, D10, D11) açık.

---

## 11. Devam için: kalan görevler, çalışan süreçler, SHA'lar, komutlar

Oturum 2026-12-16'da kullanım sınırı nedeniyle kapatıldı. CI ve Windows kurulum testlerinin takibi, sahibin talimatıyla Codex'e bırakıldı.

### 11.1 Commit SHA'ları

| Ne | SHA |
|---|---|
| `beta3/test-surumu` kod ucu (ağaç `7496aaa…`) | `601311f` |
| `beta3/test-surumu` belge ucu | Bu belgenin commit'i: `git rev-parse origin/beta3/test-surumu` |
| `main` | `3b8d81f` |
| Eski aday `rc/v0.2.2-beta.3` | `a9406be` |
| Etiketler | `v0.2.0-windows-rc.1` → `f4ba46a`, `v0.2.2-beta.1` → `8f09a71`, `v0.2.2-beta.2` → `b959355` |
| v76 koşu ağacı (128 pafta karşılaştırma tabanı) | `ca6065e` |
| Yedek dallar | 2.3; liste: `git ls-remote origin 'refs/heads/yedek/20261216/*'` |

### 11.2 Çalışan süreçler ve çalışma ağaçları

| Ne | Durum |
|---|---|
| GitHub Actions `testler` (Ubuntu 3.11, Ubuntu 3.14, macOS, Windows) | Bu belgenin gönderimiyle başladı; izleme 11.4 |
| GitHub Actions `windows-kurulum` (`derle`, sonra `kur-calistir-kaldir`) | Bu belgenin gönderimiyle başladı; izleme 11.4 |
| Yerel süreçler | Yok. 128 pafta v77 ve G02 yeniden koşusu bitti. |
| Yerel çalışma ağaçları (sahibin makinesi) | `~/sca-calisma/beta3-test` (`beta3/test-surumu`); `~/sca-calisma/opus/v76` ve `~/sca-calisma/opus/v77` (koşu ağaçları, değiştirmeyin) |

### 11.3 Kalan görevler (öncelik sırasıyla)

1. **CI sonucunu izleyin ve yazın** (Codex).
   - Sonucu yalnız `PROJECT_STATE.md` S.11'e ve `CLAUDE.md` §101'e yazın. Bu iki dosya iki iş akışında da yok sayılır.
   - Başka bir dosyayı değiştirmek (bu belge dahil) `windows-kurulum`'u yeniden başlatır. `docs/**/*.md` dışındaki bir değişiklik `testler`'i de yeniden başlatır.
   - `testler` iş başına 20 dakikayla sınırlı. Takım 5.941 test; main'in takımı CI'da 4–5 dakika sürüyordu. Zaman aşımı olursa `timeout-minutes` artırmak güvenli bir düzeltmedir: ayrı commit, gerekçesiyle.
   - Başarısızlıkta önce günlüğü okuyun. Yalnız küçük ve güvenli düzeltmeleri ayrı commit'lerle yapın; motor davranışını değiştiren düzeltme sahibin onayını ister.
   - `windows-kurulum` çıktıları: `SCA-setup-win-x64` (kurulum) ve `SHA256SUMS.txt`.
2. **Dağıtım** (sahip): 5. bölümdeki açık koşullar; gerçek Windows masaüstünde elle duman testi; release yalnız sahibin onayıyla.
3. **Sahip kararları:** 6. bölüm.
4. **Sonraki işler:** 7. bölüm, adım 5–10.
5. **İsteğe bağlı:** G02'yi v76 ağacında aynı koşulda koşturmak. O1'in süre ve bellek etkisini ayırır; sahibin talimatıyla yapılmadı.

### 11.4 Komutlar

**Dalı ve yedekleri alma:**
```
git clone https://github.com/serhanapak/pafta_araci.git && cd pafta_araci   # var olan depoda: git fetch origin
git switch -c beta3/test-surumu origin/beta3/test-surumu
git ls-remote origin 'refs/heads/yedek/20261216/*'
git branch <ad> origin/yedek/20261216/<ad>^                             # dal işaretçileri
git switch -c calisma-kopyasi origin/yedek/20261216/calisma-kopyasi    # anlık görüntüler: ^ yok
```

**CI'yı izleme** (`gh` kuruluysa):
```
gh run list --repo serhanapak/pafta_araci --branch beta3/test-surumu
gh run view <RUN_ID> --repo serhanapak/pafta_araci --log-failed
gh run download <RUN_ID> --repo serhanapak/pafta_araci          # kurulum ve SHA256SUMS.txt
```

`gh` yoksa herkese açık API:
```
curl -s "https://api.github.com/repos/serhanapak/pafta_araci/actions/runs?branch=beta3/test-surumu&per_page=10" | python3 -c "import json,sys; [print(r['id'], r['name'], r['status'], r['conclusion'], r['head_sha'][:7]) for r in json.load(sys.stdin)['workflow_runs']]"
curl -s "https://api.github.com/repos/serhanapak/pafta_araci/actions/runs/<RUN_ID>/jobs" | python3 -c "import json,sys; [print(j['name'], j['status'], j['conclusion']) for j in json.load(sys.stdin)['jobs']]"
```

**İş akışını elle yeniden başlatma** (yalnız gerekirse; ya da GitHub → Actions → iş akışı → "Run workflow", dal `beta3/test-surumu`):
```
gh workflow run windows-kurulum.yml --repo serhanapak/pafta_araci --ref beta3/test-surumu
gh workflow run testler.yml --repo serhanapak/pafta_araci --ref beta3/test-surumu
```

**Yerel doğrulama:** 8. bölüm (tam takım, 128 pafta v78, gizlilik taraması).

**Kurallar:**
- Force push yok.
- main'e merge ve release yalnız sahibin açık onayıyla.
- Her gönderimden önce gizlilik taraması.
