# SCA v0.2.2-beta.3 — tester guide / test rehberi

Step-by-step tester documents: [quick start](beta3/QUICK_START_GUIDE.md) · [kısa kılavuz](beta3/KISA_KULLANIM_KILAVUZU.md) · [evaluation form](beta3/TESTER_EVALUATION_FORM.md) · [değerlendirme formu](beta3/TESTER_DEGERLENDIRME_FORMU.md) · [SHA-256](beta3/SHA256_DOGRULAMA.md)

[English](#english) · [Türkçe](#türkçe)

## English

> **Beta 3 and later: please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.** Preparing the plan as a separate DWG/DXF file in AutoCAD (WBLOCK) is the user's responsibility; see the README's WBLOCK guide.

SCA (Structural CAD Analyzer) reads a structural floor plan (DXF, or DWG through
the bundled reader) and lists the columns, wall candidates, beams and grid axes
it can establish from the drawn geometry. Every row points back to the source
entity.

**SCA is not structural analysis software.** It does not check code compliance
or structural safety and does not replace engineering review. This is a beta:
results must be checked against the drawing.

### 1. Install and start

| Platform | Package | Start |
|---|---|---|
| Windows 10 (1809+) / 11 x64 | `SCA-v0.2.2-beta.3-win-x64-setup.exe` | Run the setup program. It installs for your Windows user only (no administrator rights) into `%LOCALAPPDATA%\Programs\SCA`. Start from Start → **SCA · Structural CAD Analyzer**. |
| macOS, Apple Silicon | macOS zip, only if the release page offers one | Extract, open `Structural CAD Analyzer.app`. |

Python and .NET are not required. An update installs over the previous Beta 3
installation; settings are kept. To remove SCA: Settings → Apps →
**SCA · Structural CAD Analyzer 0.2.2-beta.3** → Uninstall. The uninstaller
asks whether to delete your settings, check marks and logs; the default is No.

Check the SHA-256 of the file you downloaded against `SHA256SUMS.txt` (or the
`.sha256` file) on the release page ([how](beta3/SHA256_DOGRULAMA.md)):

- Windows (PowerShell): `Get-FileHash .\SCA-v0.2.2-beta.3-win-x64-setup.exe -Algorithm SHA256`
- macOS: `shasum -a 256 -c SHA256SUMS.txt` in the download folder

**Signing status.** The Windows program has no Authenticode signature and the
macOS app is not signed with a Developer ID and not notarized by Apple (it has
only the ad-hoc signature every Apple Silicon binary needs). Both systems will
therefore warn about, or block, the first start. Do not turn off system
protection for this. Verify the SHA-256 first; whether to allow this one
program is your decision. If your office policy forbids unsigned software, run
SCA from source instead ([installation](kurulum.md)).

### 2. First run

1. The setup program installs generated sample plans (no real project data): Start → SCA → **Sample plans** (`%LOCALAPPDATA%\Programs\SCA\demo`).
2. Open `demo_TR.dxf` with **File → Open DXF / DWG…**, then click **Whole drawing = one plan**.
3. Expected: 18 columns, 2 wall candidates, 31 reliable beams, 0 uncertain.
4. **European plans, including `demo_IT.dxf`, `demo_ES.dxf` and `demo_SV.dxf`:** before analysing, choose **Analysis → Design code → EN 1998-1:2004 (Eurocode 8, experimental)**. With the default TBDY 2018 their beams are not paired.

### 3. With your own drawings

1. Work on a **copy** of the drawing. SCA does not write to the source file and
   refuses an output path that points to it; the copy is an extra safeguard.
2. If the sheet holds several plans, sections and details, choose one plan as
   the analysis region.
3. If SCA stops and asks for the unit or the scale, it could not establish it
   from the drawing. Check a known dimension in your CAD program and answer
   from that. Do not guess: a wrong unit makes every size wrong.
4. A label-scale suggestion is only a suggestion; confirm it against a section
   you know.
5. Rows marked uncertain are not errors of the drawing. They are elements SCA
   could not classify from geometry alone; look at them in the drawing.
6. Large sheets take time. The stage indicator shows progress and **Cancel**
   stops the analysis, including the DWG reader.
7. Use **File → Export…** for the analysis DXF, the element list (CSV) and the check marks (JSON); give a new file name.

The interface is available in Turkish, English, German, French, Italian,
Spanish and Swedish. Press **F1** for the guide.

### 4. Known limitations

- The automatic scale suggestion from section labels (e.g. "S12 30/60") has
  three known weaknesses in this build. It does not read columns drawn at an
  angle, so such a plan gets no suggestion. It does not check for a second
  drawing scale: when enlarged details or a second plan outnumber the main
  plan, the scale of the larger group is suggested. Door and window tags
  written like section sizes ("P9 90/80") can be taken for column labels, and
  the window layer suggested as the column layer. The suggestion is never
  applied silently: check it against a dimension you know before accepting.
- Validation on real drawings is a consistency check (the same decisions as the
  previous version on 128 private sheets), not a measured accuracy. Human
  ground truth exists for two plans only; no accuracy percentage is claimed.
- Speed-ups were measured on generated stress drawings. Large real sheets can
  still take minutes and use several GB of memory.
- Beams of ribbed and waffle slabs, inclined beams and beams whose size label
  sits on a separate line can be missed or reported as uncertain.
- Rows of short parallel lines are reported as uncertain rather than as beams.
- A width that sits exactly on the 10 cm or 80 cm beam limit can fall on either
  side because of floating-point rounding in the drawing.
- Wall candidates with a length/thickness ratio just under 6 are reported as
  uncertain.
- EN 1998-1 support is experimental and has no European ground truth.
- DWG reading depends on the bundled reader; unusual DWG content may be
  reported as unsupported. Saving the drawing as DXF is the fallback.
- Small windows (about 700×500) crowd the side panels; light/dark theme and
  high-DPI behaviour were checked only in automated off-screen tests.
- Sheets without a floor plan (details, sections, schedules) stop with a
  message; that is intended.

### 5. Feedback and bug reports

Open an issue with the **Beta feedback** template:
<https://github.com/serhanapak/pafta_araci/issues/new/choose>

Please include: operating system and version, SCA version (Help → About SCA), DWG
or DXF, approximate file size, the unit you chose, what you expected and what
SCA reported (element type, count, the label of a wrong element), the error
text if any, and how long the analysis took.

**Do not attach real project drawings, screenshots of them, client names,
parcel numbers or file paths to a public issue.** Describe the element in
words (for example "the beam between axes B-2 and B-3, 25/50") or reproduce
the problem on a small drawing you made yourself.

---

## Türkçe

> **Beta 3 ve sonrası: lütfen yalnızca tek kata ait betonarme kalıp planını yükleyiniz. Mimari planların, kesitlerin, donatı detaylarının veya karma paftaların yüklenmesi hatalı analiz sonuçlarına neden olabilir.** Kalıp planını AutoCAD'de ayrı bir DWG/DXF dosyasına (WBLOCK) aktarmak kullanıcının sorumluluğundadır; README'deki WBLOCK rehberine bakın.

SCA (Structural CAD Analyzer) bir statik kat planını (DXF ya da paketteki
okuyucuyla DWG) okur; çizilmiş geometriden çıkarabildiği kolonları, perde
adaylarını, kirişleri ve aksları listeler. Her satır kaynak çizim nesnesine
bağlıdır.

**SCA yapısal analiz yazılımı değildir.** Yönetmelik uygunluğu ya da taşıyıcı
sistem güvenliği kontrolü yapmaz; mühendislik incelemesinin yerine geçmez. Bu
bir beta sürümdür: sonuçlar çizimle karşılaştırılmalıdır.

### 1. Kurulum ve açılış

| Platform | Paket | Açılış |
|---|---|---|
| Windows 10 (1809+) / 11 x64 | `SCA-v0.2.2-beta.3-win-x64-setup.exe` | Kurulum programını çalıştırın. Yalnız sizin Windows kullanıcınız için (yönetici izni olmadan) `%LOCALAPPDATA%\Programs\SCA` klasörüne kurar. Başlat → **SCA · Structural CAD Analyzer** ile açın. |
| macOS, Apple Silicon | Yalnız yayın sayfasında varsa macOS zip | Ayıklayın, `Structural CAD Analyzer.app` açın. |

Python ve .NET gerekmez. Güncelleme önceki Beta 3 kurulumunun üzerine kurulur;
ayarlar korunur. Kaldırmak için: Ayarlar → Uygulamalar →
**SCA · Structural CAD Analyzer 0.2.2-beta.3** → Kaldır. Kaldırma programı
ayarlarınızın, kontrol işaretlerinizin ve günlüklerin silinip silinmeyeceğini
sorar; varsayılan yanıt Hayır'dır.

İndirdiğiniz dosyanın SHA-256 değerini yayın sayfasındaki `SHA256SUMS.txt`
(ya da `.sha256`) dosyasıyla karşılaştırın ([nasıl](beta3/SHA256_DOGRULAMA.md)):

- Windows (PowerShell): `Get-FileHash .\SCA-v0.2.2-beta.3-win-x64-setup.exe -Algorithm SHA256`
- macOS: indirme klasöründe `shasum -a 256 -c SHA256SUMS.txt`

**İmza durumu.** Windows programında Authenticode imzası yoktur. macOS
uygulaması Developer ID ile imzalanmamış ve Apple tarafından notarize
edilmemiştir (yalnız her Apple Silicon programında zorunlu olan ad-hoc imza
vardır). Bu yüzden iki sistem de ilk açılışta uyarır ya da engeller. Bunun
için sistem korumasını kapatmayın. Önce SHA-256 değerini doğrulayın; bu tek
programa izin verip vermemek sizin kararınızdır. Ofis kuralınız imzasız
yazılıma izin vermiyorsa SCA'yı kaynak koddan çalıştırın ([kurulum](kurulum.md)).

### 2. İlk deneme

1. Kurulum programı üretilmiş örnek planları kurar (gerçek proje verisi içermez): Başlat → SCA → **Örnek paftalar** (`%LOCALAPPDATA%\Programs\SCA\demo`).
2. `demo_TR.dxf` dosyasını **Dosya → DXF / DWG aç…** ile açın, sonra **Tüm çizim = tek plan** düğmesine basın.
3. Beklenen: 18 kolon, 2 perde adayı, 31 güvenilir kiriş, 0 belirsiz.
4. **Avrupa planları (`demo_IT.dxf`, `demo_ES.dxf`, `demo_SV.dxf` dahil):** analizden önce **Analiz → Yönetmelik → EN 1998-1:2004 (Eurocode 8, deneysel)** seçin. Varsayılan TBDY 2018 ile bu planların kirişleri eşleştirilmez.

### 3. Kendi paftanızla

1. Paftanın **kopyasıyla** çalışın. SCA kaynak dosyaya yazmaz ve kaynağı
   gösteren çıktı yolunu reddeder; kopya ek güvencedir.
2. Paftada birden çok plan, kesit ve detay varsa analiz bölgesi olarak tek bir
   planı seçin.
3. SCA durup birim ya da ölçek sorarsa bunu çizimden çıkaramamış demektir. CAD
   programınızda bilinen bir ölçüyü kontrol edip ona göre yanıtlayın. Tahmin
   etmeyin: yanlış birim bütün ölçüleri yanlış yapar.
4. Etiket ölçeği önerisi yalnız öneridir; bildiğiniz bir kesitle doğrulayın.
5. Belirsiz işaretli satırlar çizim hatası değildir. SCA'nın yalnız geometriden
   sınıflandıramadığı elemanlardır; çizimde bakın.
6. Büyük paftalar zaman alır. Aşama göstergesi ilerlemeyi gösterir; **İptal**
   analizi, DWG okuyucusu dahil, durdurur.
7. Analiz DXF'i, eleman listesi (CSV) ve kontrol işaretleri (JSON) için **Dosya** menüsündeki dışa aktarma komutlarını kullanın; yeni bir dosya adı verin.

Arayüz Türkçe, İngilizce, Almanca, Fransızca, İtalyanca, İspanyolca ve
İsveççedir. Kılavuz için **F1**.

### 4. Bilinen sınırlamalar

- Kesit etiketlerinden (ör. "S12 30/60") üretilen otomatik ölçek önerisinin bu
  sürümde üç bilinen zayıflığı vardır. Açılı çizilmiş kolonları okumaz; böyle
  bir planda öneri çıkmaz. İkinci bir çizim ölçeğini sınamaz: büyütülmüş
  detaylar ya da ikinci bir plan ana plandan kalabalıksa kalabalık grubun
  ölçeği önerilir. Kesit ölçüsü gibi yazılmış kapı/pencere etiketleri
  ("P9 90/80") kolon etiketi sanılabilir ve pencere katmanı kolon katmanı diye
  önerilebilir. Öneri kendiliğinden uygulanmaz: kabul etmeden önce bildiğiniz
  bir ölçüyle karşılaştırın.
- Gerçek paftalardaki doğrulama bir tutarlılık kontrolüdür (128 özel paftada
  önceki sürümle aynı kararlar); ölçülmüş doğruluk değildir. İnsan işaretlemesi
  (ground truth) yalnız iki plan için vardır; doğruluk yüzdesi verilmez.
- Hız kazanımları üretilmiş stres çizimlerinde ölçüldü. Büyük gerçek paftalar
  yine dakikalar sürebilir ve birkaç GB bellek kullanabilir.
- Nervürlü ve kaset döşeme kirişleri, eğik kirişler ve ölçü etiketi ayrı
  satırda olan kirişler kaçabilir ya da belirsiz çıkabilir.
- Kısa paralel çizgi dizileri kiriş yerine belirsiz olarak raporlanır.
- Tam 10 cm ya da 80 cm kiriş genişliği sınırındaki bir ölçü, çizimdeki
  kayan nokta yuvarlamasına göre sınırın iki yanına da düşebilir.
- Uzunluk/kalınlık oranı 6'nın hemen altındaki perde adayları belirsiz çıkar.
- EN 1998-1 desteği deneyseldir; Avrupa için insan işaretlemesi yoktur.
- DWG okuma paketteki okuyucuya bağlıdır; alışılmadık DWG içeriği
  desteklenmiyor diye raporlanabilir. Yedek yol çizimi DXF kaydetmektir.
- Küçük pencerede (yaklaşık 700×500) yan paneller sıkışır; açık/koyu tema ve
  yüksek DPI davranışı yalnız otomatik ekransız testlerde denetlendi.
- Kat planı içermeyen paftalar (detay, kesit, metraj) iletiyle durur; bu
  beklenen davranıştır.

### 5. Geri bildirim ve hata bildirimi

**Beta geri bildirimi** şablonuyla kayıt açın:
<https://github.com/serhanapak/pafta_araci/issues/new/choose>

Şunları yazın: işletim sistemi ve sürümü, SCA sürümü (Yardım → SCA hakkında), DWG
mi DXF mi, yaklaşık dosya boyutu, seçtiğiniz birim, ne beklediğiniz ve SCA'nın
ne raporladığı (eleman türü, adet, yanlış elemanın etiketi), varsa hata metni
ve analizin ne kadar sürdüğü.

**Herkese açık kayda gerçek proje paftası, pafta ekran görüntüsü, müşteri adı,
parsel numarası ya da dosya yolu eklemeyin.** Elemanı sözle tarif edin (örnek:
“B-2 ile B-3 aksları arasındaki 25/50 kiriş”) ya da sorunu kendi çizdiğiniz
küçük bir çizimde yeniden üretin.
