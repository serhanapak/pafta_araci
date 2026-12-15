# Changelog

## 0.2.2-beta.3 — release candidate (not published; 2026-12-13)

SCA is a drawing-review aid, not structural analysis software. No engineering
accuracy is claimed; synthetic test results are not real-drawing accuracy.

### English
- Benchmark (`tools/benchmark_toplu.py`): no anonymous field may carry the name
  of any file or folder in the manifest, compared without accents, case or
  path separators; the bytes measured are the bytes checked in the pre-check
  (a changed or non-regular file is reported `KAYNAK_DEGISTI` and not measured).
- Beams: the end-contact list states its scope (`kontur_temas_kapsami:
  KOLON_ROLU`): it searches column-role contours only; a wall missing from it
  does not mean the beam end does not touch a wall. Explained in seven
  languages, the guide and the README. Detection is unchanged.
- The guide lists two further limits: no scale suggestion from labels inside
  blocks, and choose a region on mixed-scale sheets.
- Real drawings: the 128-sheet summary is unchanged from the previous run;
  127 full reports differ only by the two new scope fields.

### Türkçe
- Benchmark: hiçbir anonim alan manifestteki bir dosyanın ya da klasörün adını
  taşıyamaz (aksan, büyük/küçük harf ve yol ayırıcısı fark etmez); ölçülen
  baytlar ön kontrolde denetlenen baytlardır (değişen dosya `KAYNAK_DEGISTI`).
- Kirişler: uç temas listesi yalnız kolon rolündeki konturları arar; listede
  perde olmaması kiriş ucunun perdeye değmediği anlamına gelmez. Yedi dilde,
  kılavuzda ve README'de açıklandı; tespit değişmedi.

## 0.2.2-beta.1 — first beta for independent testers (pre-release, 2026-12-10)

SCA is a drawing-review aid, not structural analysis software. Synthetic test
results below are not real-drawing accuracy.

### English

**Engine**
- Wall engine: three defects fixed (open line pair at exactly 135°/315°, a
  face one floating-point step off horizontal, source links of shared-layer
  candidates). The remaining quadratic searches of the wall stage use spatial
  indexes with unchanged output.
- Layer suggestion reads the position and direction of label text in world
  coordinates (rotated MTEXT, mirrored TEXT).
- Beams: the two boundaries of a segmented beam are no longer merged into one
  group (perpendicular distance was divided by the length twice). Lines that
  are not collinear are no longer joined; on real sheets this moved two beams
  whose boundary was drawn twice from reliable to uncertain.
- Beam and wall-pair widths drawn exactly on the 10 cm / 80 cm limits are
  decided the same way however the drawing is rotated or placed (allowance of
  floating-point noise only, about 1e-9 of the limit).
- Unit evidence: position-hash pre-filter with the same exact tolerance test
  and the same safety gates.

**Responsiveness and safety**
- Cancel reaches the DXF pre-filter and the DWG reader sub-processes; partial
  output is removed and a late result is discarded.
- DWG reader responses are validated; a malformed response ends in a
  controlled error.
- Output paths that resolve to the source drawing are refused.

**Interface**
- In small windows the two side panels share one tabbed column, so the
  drawing keeps its room; the empty-state text adapts to the view size.
- Pass/fail marks in the result table follow the active theme palette.
- Application identity, logo and version metadata in packaged builds.

**Measured**
- Synthetic stress drawings only: unit evidence on 25,000 columns
  374.5 s → 9.6 s; wall stage on 4,000 walls 10.28 s → 0.21 s and on 4,000
  columns + 4,000 hatches 33.50 s → 0.39 s, with identical output. These are
  not measurements of real sheets; large real sheets can still take minutes.
- Real drawings (private, read-only, never published): see the release notes
  for the consistency run of this engine against the previous recorded run.

**Not included, on purpose**
- The label-scale conflict and numeric-limit changes (SCA-001/002 and the
  cross-representation rule): on real sheets they withdrew a previously
  offered scale suggestion on 11 of 127 sheets. They stay out until that is
  understood.
- The repeated-line chain rule for parallel beams (SCA-004): it changed three
  candidates on real sheets, all short stubs that became reliable beams. It
  stays out until reviewed.

**Signing**
- Windows: no Authenticode signature. macOS: ad-hoc signature only, no
  Developer ID, not notarized.

### Türkçe

**Motor**
- Perde motoru: üç kusur düzeltildi (tam 135°/315° açık çizgi çifti, yataya
  bir kayan nokta adımı uzak yüz, ortak katman adayında kaynak ilişkisi).
  Perde aşamasının kalan karesel aramaları, çıktı değişmeden, uzamsal dizin
  kullanır.
- Katman önerisi etiket metninin yerini ve yönünü dünya koordinatlarında okur
  (döndürülmüş MTEXT, aynalı TEXT).
- Kirişler: parçalı çizilmiş kirişin iki sınırı artık tek grupta birleşmez
  (dik uzaklık uzunluğa iki kez bölünüyordu). Aynı doğru üzerinde olmayan
  çizgiler artık birleştirilmez; gerçek paftalarda sınırı iki kez çizilmiş iki
  kiriş güvenilirden belirsize indi.
- Tam 10 cm / 80 cm sınırında çizilmiş kiriş ve perde çifti genişliği, çizim
  nasıl döndürülür ya da konumlanırsa konumlansın aynı karara varır (yalnız
  kayan nokta gürültüsü kadar pay; sınırın yaklaşık 1e-9'u).
- Birim kanıtı: aynı tam tolerans testi ve aynı güvenlik kapılarıyla konum
  karması ön elemesi.

**Yanıt verme ve güvenlik**
- İptal, DXF ön süzgeci ve DWG okuyucusu alt süreçlerine ulaşır; yarım çıktı
  silinir, geç gelen sonuç atılır.
- DWG okuyucusu yanıtları doğrulanır; bozuk yanıt kontrollü hatayla biter.
- Kaynak çizime çözümlenen çıktı yolları reddedilir.

**Arayüz**
- Küçük pencerede iki yan panel tek sekmeli sütunu paylaşır; çizim alanı
  daralmaz. Boş durum metni görünüm boyutuna uyar.
- Sonuç tablosundaki ✓/✗ işaretleri etkin tema paletini izler.
- Paketlerde uygulama kimliği, logo ve sürüm bilgisi.

**Ölçülen**
- Yalnız sentetik stres çizimleri: 25.000 kolonda birim kanıtı 374,5 s → 9,6 s;
  perde aşaması 4.000 duvarda 10,28 s → 0,21 s, 4.000 kolon + 4.000 taramada
  33,50 s → 0,39 s; çıktı aynı. Bunlar gerçek pafta ölçümü değildir; büyük
  gerçek paftalar yine dakikalar sürebilir.
- Gerçek paftalar (özel, salt okunur, yayımlanmaz): bu motorun önceki kayıtlı
  koşuyla tutarlılık sonucu sürüm notlarındadır.

**Bilerek alınmayanlar**
- Yayın sonrası ölçülen bilinen sınırlar (2026-12-10, teknik denetim §68): etiketten
  ölçek önerisi açılı çizilmiş kolonu okumaz, ikinci çizim ölçeğini sınamaz ve
  kesit ölçüsü gibi yazılmış kapı/pencere etiketini kolon etiketi sanabilir.
- Etiket ölçeği çelişki ve sayısal sınır değişiklikleri (SCA-001/002 ve çapraz
  temsil kuralı): gerçek paftalarda 127 paftanın 11'inde önceden verilen ölçek
  önerisini kaldırdı. Nedeni anlaşılana kadar sürüm dışında.
- Paralel kirişlerde tekrarlı çizgi zincir kuralı (SCA-004): gerçek paftalarda
  üç adayı değiştirdi; üçü de güvenilir kirişe dönen kısa parçalar. İncelenene
  kadar sürüm dışında.

**İmza**
- Windows: Authenticode imzası yok. macOS: yalnız ad-hoc imza; Developer ID
  yok, notarize edilmedi.

## 0.2.1 — Stability Update (not released separately; included in 0.2.2-beta.1)

### English

- Added the SCA logo and consistent application identity and version metadata for packaged builds.
- Hardened DWG Reader handling: malformed JSON responses now produce a controlled conversion error and clean up temporary output.
- Strengthened source-drawing protection against writing through alternate paths to the same file.
- Reduced repeated INSERT source-map scans for empty and already-resolved source chains. No general performance claim is made.
- Improved frozen-app helper-process startup so background workers do not require a visible console window.

### Türkçe

- Paketlenmiş uygulamalara SCA logosu, tutarlı uygulama kimliği ve sürüm bilgisi eklendi.
- DWG Reader hata yönetimi güçlendirildi: hatalı JSON yanıtları kontrollü dönüşüm hatası üretir ve geçici çıktıları temizler.
- Kaynak çizime alternatif yollar üzerinden aynı dosyaya yazmayı engelleyen koruma güçlendirildi.
- Boş ve önceden çözülmüş INSERT kaynak zincirlerinde yinelenen kaynak eşlemesi taramaları azaltıldı. Genel performans iddiası sunulmuyor.
- Paketlenmiş uygulamadaki yardımcı süreçlerin görünür konsol penceresi gerektirmeden başlatılması iyileştirildi.

> Release readiness is tracked in `docs/yayin_hazirlik_v0.2.1.md`. Historical and experimental geometry changes are not described as validated in this changelog.
