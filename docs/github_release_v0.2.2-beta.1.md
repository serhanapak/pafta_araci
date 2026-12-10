# Structural CAD Analyzer v0.2.2-beta.1 (pre-release)

First beta for independent tester engineers. **SCA is a drawing-review aid. It
is not structural analysis software and gives no engineering approval;** its
results must be checked against the drawing.

## Downloads

| File | For |
|---|---|
| `SCA-v0.2.2-beta.1-win-x64.zip` | Windows 10/11, 64-bit |
| `SCA-v0.2.2-beta.1-macos-arm64.zip` | macOS, Apple Silicon |
| `*.sha256` | SHA-256 of each package |
| `demo_TR.dxf`, `demo_IT.dxf`, `demo_ES.dxf`, `demo_SV.dxf` | Generated sample plans (no real project data) |
| `BETA-TEST-GUIDE.md` | Short guide, English and Turkish |

GitHub's automatic "Source code" archives do not contain the built program.

**Signing status.** The Windows program has no Authenticode signature. The
macOS app has only an ad-hoc signature: no Developer ID, not notarized by
Apple. Both systems will warn about or block the first start. Do not turn
system protection off; verify the SHA-256 and decide for this one program, or
run from source.

## Quick start

1. Extract the package. Windows: open `SCA\SCA.exe` (keep `_internal` beside
   it). macOS: open `Structural CAD Analyzer.app`.
2. Open `demo_TR.dxf` and run the analysis. Expected: 18 columns, 2 wall
   candidates, 31 beams.
3. Try a **copy** of your own drawing. If SCA asks for the unit or scale,
   check a known dimension in your CAD program and answer from that.
4. Export the results to a new file. The source drawing is never modified.

Full guide: [docs/beta_test_rehberi.md](https://github.com/serhanapak/pafta_araci/blob/main/docs/beta_test_rehberi.md).

## What changed since the Windows test build

- Wall engine fixes and spatial indexes; label text read in world coordinates.
- Segmented beam boundaries are no longer merged into one group.
- Widths exactly on the 10 cm / 80 cm limits are decided the same way however
  the drawing is placed.
- Faster unit evidence on dense drawings.
- Cancel reaches the DXF pre-filter and the DWG reader; safer close.
- Small-window layout, theme-aware result marks, application identity.

Details: [CHANGELOG](https://github.com/serhanapak/pafta_araci/blob/main/CHANGELOG.md).

## How this build was checked

- Automated tests: the full suite (synthetic and unit tests) passes locally
  and on GitHub Actions (Ubuntu, Windows, macOS) for the release commit.
- Packaged programs: start, generated DXF analysis, generated DWG through the
  bundled reader, application identity; package contents checked for private
  data. The packages are built by GitHub Actions from the release commit.
- Real drawings (private, read-only, never uploaded): the release
  engine gives the same per-sheet result summary (unit decision, column and
  wall classes, reliable and uncertain beam counts, beam layers) as the
  previous recorded run on 125 of 127 sheets. On the other two only beam
  counts differ (two beams moved from reliable to uncertain, three more
  uncertain lines); both follow from the segmented-beam fix and were traced
  candidate by candidate. No source file changed. This is a consistency
  check, not an accuracy measurement.
- Speed-ups were measured on generated stress drawings only (for example unit
  evidence on 25,000 columns 374.5 s → 9.6 s). They are not real-sheet
  measurements.

No accuracy percentage is claimed. Human ground truth exists for two plans.

## Known limitations

- Ribbed/waffle slab beams, inclined beams and beams with the size label on a
  separate line can be missed or reported as uncertain.
- Rows of short parallel lines are reported as uncertain rather than as beams.
- Wall candidates with a length/thickness ratio just under 6 are uncertain.
- The automatic scale suggestion from section labels (e.g. "S12 30/60") has
  three known weaknesses in this build. It does not read columns drawn at an
  angle, so such a plan gets no suggestion. It does not check for a second
  drawing scale: when enlarged details or a second plan outnumber the main
  plan, the scale of the larger group is suggested. Door and window tags
  written like section sizes ("P9 90/80") can be taken for column labels, and
  the window layer suggested as the column layer. The suggestion is never
  applied silently: check it against a dimension you know before accepting.
- Large sheets can take minutes and several GB of memory.
- EN 1998-1 profile is experimental; no European ground truth.
- Unusual DWG content may be reported as unsupported; save as DXF instead.
- Native Windows/macOS theme and high-DPI behaviour was checked only by
  automated off-screen tests.
- Two prepared engine changes are deliberately not in this build because
  their effect on real sheets is not yet understood (label-scale conflict
  rules; repeated-line rule for parallel beams). See the changelog.

## Feedback

Use the **Beta feedback** issue template:
<https://github.com/serhanapak/pafta_araci/issues/new/choose>

Do not attach real project drawings, screenshots of them, client names, parcel
numbers or file paths. Describe the element in words.

---

# Structural CAD Analyzer v0.2.2-beta.1 (ön sürüm)

Bağımsız test mühendisleri için ilk beta. **SCA bir çizim inceleme
yardımcısıdır. Yapısal analiz yazılımı değildir ve mühendislik onayı vermez;**
sonuçlar çizimle karşılaştırılmalıdır.

## İndirilecekler

| Dosya | Kimin için |
|---|---|
| `SCA-v0.2.2-beta.1-win-x64.zip` | Windows 10/11, 64 bit |
| `SCA-v0.2.2-beta.1-macos-arm64.zip` | macOS, Apple Silicon |
| `*.sha256` | Her paketin SHA-256 değeri |
| `demo_TR.dxf`, `demo_IT.dxf`, `demo_ES.dxf`, `demo_SV.dxf` | Üretilmiş örnek planlar (gerçek proje verisi yok) |
| `BETA-TEST-GUIDE.md` | Kısa rehber, İngilizce ve Türkçe |

GitHub'ın otomatik “Source code” arşivleri derlenmiş programı içermez.

**İmza durumu.** Windows programında Authenticode imzası yoktur. macOS
uygulamasında yalnız ad-hoc imza vardır: Developer ID yok, Apple notarizasyonu
yapılmadı. İki sistem de ilk açılışta uyarır ya da engeller. Sistem korumasını
kapatmayın; SHA-256 değerini doğrulayıp bu tek program için kararı siz verin ya
da kaynak koddan çalıştırın.

## Hızlı başlangıç

1. Paketi ayıklayın. Windows: `SCA\SCA.exe` (`_internal` yanında kalmalı).
   macOS: `Structural CAD Analyzer.app`.
2. `demo_TR.dxf` dosyasını açıp analiz edin. Beklenen: 18 kolon, 2 perde
   adayı, 31 kiriş.
3. Kendi paftanızın **kopyasını** deneyin. SCA birim ya da ölçek sorarsa CAD
   programınızda bilinen bir ölçüye bakıp ona göre yanıtlayın.
4. Sonuçları yeni bir dosyaya aktarın. Kaynak çizim hiçbir zaman değiştirilmez.

Tam rehber: [docs/beta_test_rehberi.md](https://github.com/serhanapak/pafta_araci/blob/main/docs/beta_test_rehberi.md#türkçe).

## Windows test paketinden bu yana değişenler

- Perde motoru düzeltmeleri ve uzamsal dizinler; etiket metni dünya
  koordinatlarında okunur.
- Parçalı kiriş sınırları artık tek grupta birleşmez.
- Tam 10 cm / 80 cm sınırındaki genişlikler, çizim nasıl konumlanırsa
  konumlansın aynı karara varır.
- Yoğun çizimlerde daha hızlı birim kanıtı.
- İptal, DXF ön süzgecine ve DWG okuyucusuna ulaşır; daha güvenli kapanış.
- Küçük pencere yerleşimi, temaya uyan sonuç işaretleri, uygulama kimliği.

Ayrıntı: [CHANGELOG](https://github.com/serhanapak/pafta_araci/blob/main/CHANGELOG.md).

## Bu derleme nasıl denetlendi

- Otomatik testler: tam paket (sentetik ve birim testleri) yayın commit'i için
  yerelde ve GitHub Actions'ta (Ubuntu, Windows, macOS) geçer.
- Paketlenmiş programlar: açılış, üretilmiş DXF analizi, paketteki okuyucuyla
  üretilmiş DWG, uygulama kimliği; paket içeriği özel veri için denetlendi.
  Paketler GitHub Actions tarafından yayın commit'inden üretilir.
- Gerçek paftalar (özel, salt okunur, hiçbir yere yüklenmez): yayın
  motoru 127 paftanın 125'inde önceki kayıtlı koşuyla aynı pafta özetini verir
  (birim kararı, kolon ve perde sınıfları, güvenilir ve belirsiz kiriş sayıları,
  kiriş katmanları). Öbür ikisinde yalnız kiriş sayıları değişti (iki kiriş
  güvenilirden belirsize indi, üç belirsiz çizgi eklendi); ikisi de parçalı
  kiriş düzeltmesinin sonucudur ve aday aday izlendi. Hiçbir kaynak dosya
  değişmedi. Bu bir tutarlılık kontrolüdür, doğruluk ölçümü değildir.
- Hız kazanımları yalnız üretilmiş stres çizimlerinde ölçüldü (örnek: 25.000
  kolonda birim kanıtı 374,5 s → 9,6 s). Gerçek pafta ölçümü değildir.

Doğruluk yüzdesi verilmez. İnsan işaretlemesi (ground truth) iki plan için vardır.

## Bilinen sınırlamalar

- Nervürlü/kaset döşeme kirişleri, eğik kirişler ve ölçü etiketi ayrı satırda
  olan kirişler kaçabilir ya da belirsiz çıkabilir.
- Kısa paralel çizgi dizileri kiriş yerine belirsiz olarak raporlanır.
- Uzunluk/kalınlık oranı 6'nın hemen altındaki perde adayları belirsiz çıkar.
- Kesit etiketlerinden (ör. "S12 30/60") üretilen otomatik ölçek önerisinin bu
  sürümde üç bilinen zayıflığı vardır. Açılı çizilmiş kolonları okumaz; böyle
  bir planda öneri çıkmaz. İkinci bir çizim ölçeğini sınamaz: büyütülmüş
  detaylar ya da ikinci bir plan ana plandan kalabalıksa kalabalık grubun
  ölçeği önerilir. Kesit ölçüsü gibi yazılmış kapı/pencere etiketleri
  ("P9 90/80") kolon etiketi sanılabilir ve pencere katmanı kolon katmanı diye
  önerilebilir. Öneri kendiliğinden uygulanmaz: kabul etmeden önce bildiğiniz
  bir ölçüyle karşılaştırın.
- Büyük paftalar dakikalar sürebilir ve birkaç GB bellek kullanabilir.
- EN 1998-1 profili deneyseldir; Avrupa için insan işaretlemesi yoktur.
- Alışılmadık DWG içeriği desteklenmiyor diye raporlanabilir; DXF kaydedin.
- Yerel Windows/macOS tema ve yüksek DPI davranışı yalnız otomatik ekransız
  testlerle denetlendi.
- Hazırlanmış iki motor değişikliği, gerçek paftalardaki etkisi henüz
  anlaşılmadığı için bilerek bu derlemede yoktur (etiket ölçeği çelişki
  kuralları; paralel kirişlerde tekrarlı çizgi kuralı). Changelog'a bakın.

## Geri bildirim

**Beta geri bildirimi** kayıt şablonunu kullanın:
<https://github.com/serhanapak/pafta_araci/issues/new/choose>

Gerçek proje paftası, pafta ekran görüntüsü, müşteri adı, parsel numarası ya
da dosya yolu eklemeyin. Elemanı sözle tarif edin.
