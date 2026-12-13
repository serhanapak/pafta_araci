# SCA kullanıcı değerlendirme formu / SCA user evaluation form

Anonim doldurulur. Gerçek pafta, ekran görüntüsü, müşteri/proje adı, parsel
numarası ya da dosya yolu yazmayın. Bu form bir mühendislik onayı değildir;
SCA'nın bir çizim inceleme aracı olarak işe yarayıp yaramadığını ölçer.

Fill in anonymously. Do not include real drawings, screenshots, client or
project names, parcel numbers or file paths. This form is not an engineering
approval; it measures whether SCA is useful as a drawing review tool.

## A. Değerlendiren / Reviewer (kod ile / codes only)

| Alan / Field | Yanıt / Answer |
|---|---|
| Değerlendiren kodu / Reviewer code (ör. M3) | |
| Ülke / Country | |
| Deneyim (yıl) / Experience (years) | |
| Rol / Role (statik tasarım, kontrol, BIM koordinasyonu, öğrenci… / structural design, checking, BIM coordination, student…) | |
| Kullanılan CAD / CAD used (AutoCAD, Revit, Tekla, Sta4CAD, ideCAD…) | |
| SCA sürümü (Yardım → Hakkında) / SCA version | |
| İşletim sistemi / Operating system | |

## B. Pafta / Drawing (ad yok / no names)

| Alan / Field | Yanıt / Answer |
|---|---|
| Pafta kodu / Sheet code (ör. B001) | |
| Tür / Type: kalıp planı / formwork plan · aplikasyon · karma / mixed · diğer / other | |
| Birim / Unit (SCA'nın bulduğu ya da seçtiğiniz) | |
| Bölge / Region: tüm pafta / whole sheet · seçili bölge / selected | |
| Elle sayılan kolon / perde / kiriş / Columns / walls / beams counted by hand | / / |
| SCA'nın bulduğu kolon / perde / kiriş / Found by SCA | / / |

## C. Sonuçlar / Results (1 = hiç / not at all … 5 = tamamen / fully)

| Soru / Question | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Kolonlar doğru bulundu / Columns were found correctly | | | | | |
| Perde ile kolon ayrımı doğruydu / Wall vs column split was right | | | | | |
| Kirişler doğru bulundu / Beams were found correctly | | | | | |
| Belirsiz işaretlenen kayıtlar gerçekten şüpheliydi / Items marked uncertain were really doubtful | | | | | |
| Birim/ölçek kararı doğruydu ya da durması haklıydı / Unit/scale decision was right, or stopping was justified | | | | | |
| Bir sonuca tıklayınca doğru elemana gidildi / Clicking a result went to the right element | | | | | |
| Gerekçe metinleri anlaşılırdı / Explanations were clear | | | | | |
| Rapor (CSV/JSON/DXF) işime yarar / The report would be useful in my work | | | | | |

## D. Zaman / Time (bkz. / see `zaman_karsilastirma_protokolu.md`)

| Ölçüm / Measurement | Dakika / Minutes |
|---|---|
| Elle envanter ve kontrol / Manual inventory and check | |
| SCA ile (açma + analiz + sonuçları gözden geçirme) / With SCA (open + analyse + review) | |

## E. Yanlış sonuçlar / Wrong results

Her yanlış pozitif ve yanlış negatif için ayrı bir kayıt açın:
`.github/ISSUE_TEMPLATE/yanlis_sonuc.md`. Burada yalnız sayıyı yazın.
Open one record per false positive / false negative with the template above;
give only the counts here.

| | Sayı / Count |
|---|---|
| Yanlış pozitif / False positives | |
| Yanlış negatif / False negatives | |

## F. Serbest görüş / Free comments

- En faydalı bulduğunuz özellik / Most useful feature:
- En büyük eksik / Biggest gap:
- Ofisinizde kullanır mıydınız? Hangi koşulla? / Would your office use it? Under what condition?
