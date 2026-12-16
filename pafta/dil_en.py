"""Technical-English catalogue of engine messages (Turkish source text -> English).

Generated from the wrapped literals in pafta/*.py; tests check that every wrapped
message has an entry with the same placeholders.
"""

EN = {
    ' Kolon etiketleri bir ölçek gösteriyor, ancak bu önerinin güvenlik denetimlerinden biri çalıştırılamadı; doğrulanmamış ölçek önerilmedi.':
        ' The column labels indicate a scale, but one of the safety checks of this suggestion could not run; an unverified scale was not suggested.',
    'Aks katmanı adıyla bulunamadı; etiketli aks balonlarından çıkan çizgiler {0} katmanını gösteriyor ({1} balon). Bu katman aks katmanı olarak okundu.':
        'No grid layer was found by name; the lines running out of labelled grid bubbles point at layer {0} ({1} bubbles). That layer was read as the grid layer.',
    'Analiz edilen çizimde mahal adları ({0}) ile yapısal eleman etiketleri birlikte bulunuyor: mimari ve statik çizim üst üste olabilir. Eleman sınıfları değiştirilmedi; adayları kaynak çizimle karşılaştırın.':
        'The analysed drawing holds room names ({0}) together with structural member labels: an architectural and a structural drawing may overlap. Element classes were not changed; compare the candidates with the source drawing.',
    'Mimari plan bağlamı: çizimde mahal adları var, statik plan başlığı ve kaynak eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        'Architectural plan context: the drawing has room names, no structural plan title and no source member label; not verified as a load-bearing element',
    'Analiz edilen çizim mimari plan görünüyor (mahal adları: {0}; statik plan başlığı ve eleman etiketi yok). Bulunan {1} düşey ve {2} kiriş geometrisi belirsiz aday olarak bırakıldı; taşıyıcı eleman sayılmadı. Statik kalıp planını analiz bölgesi olarak seçin.':
        'The analysed drawing looks like an architectural plan (room names: {0}; no structural plan title and no member label). The {1} vertical and {2} beam geometries found were left as uncertain candidates; none was counted as a load-bearing element. Select the structural formwork plan as the analysis region.',
    'Perde etiketleri kolon katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı':
        'Wall labels point at line pairs on the column layer ({0}): {1} labelled pairs counted as wall candidates',
    'Perde etiketleri kiriş katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı, bu çiftlerden çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        'Wall labels point to line pairs on the beam layer ({0}): {1} labelled pairs were counted as wall candidates; the {2} beam candidates formed by these pairs were removed from the beam list',
    'Perde etiketi {0}: iki ölçüsü kiriş katmanındaki bir çizgi çiftiyle eşleşti; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Wall label {0}: both of its dimensions match a line pair on the beam layer; geometric wall candidate only, structural type/code compliance not verified',
    " Aynı aks etiketi kaynak çizimde {0} ayrı kapalı çevrimde tekrar ediyor.":
        " The same grid label repeats in {0} separate closed loops of the source drawing.",
    " Ayrıca paftanın başlıkları bunun bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'); SCA kat kalıp planlarını analiz eder.":
        " The sheet titles also indicate a detail/schedule/setting-out sheet rather than a floor formwork plan (e.g. '{0}'); SCA analyses floor formwork plans.",
    " Kolon etiketleri ölçeği gösteriyor: {0}, kolon katmanı '{1}' ({2} kolon, ör. {3}). Onaylarsanız bu ölçek kalibrasyon olarak kullanılır.":
        " The column labels indicate a scale: {0}, column layer '{1}' ({2} columns, e.g. {3}). If you confirm, this scale is used as the calibration.",
    " Yaklaşık bbox kısa kenarı: {0:.1f} {1}.":
        " Approximate short side of the bounding box: {0:.1f} {1}.",
    " Ölçülen geometri '{0}' birimini gösteriyor; çizimi tanıyorsanız bu birimi seçebilirsiniz.":
        " The measured geometry indicates the unit '{0}'; if you know the drawing, you may select this unit.",
    "(sssetfirst nil {0})":
        "(sssetfirst nil {0})",
    ". Güvenli analiz için kullanıcı birimi açıkça seçmeli.":
        ". For a safe analysis the user must select the unit explicitly.",
    "0–360° dışı dönüş açısı":
        "placements with a rotation angle outside 0–360°",
    "1/{0} (çizim birimi {1})":
        "1/{0} (drawing unit {1})",
    "3 köşeden az polyline analiz dışında bırakıldı ({0} köşe)":
        "polyline with fewer than 3 vertices excluded from the analysis ({0} vertices)",
    "3D POLYLINE kiriş sınırı bu analizde güvenle ölçülmedi; kaynak geometri korundu.":
        "A 3D POLYLINE beam boundary was not measured reliably in this analysis; the source geometry was kept.",
    "4 veya altında (EN 1998-1:2004 5.1.2)":
        "at most 4 (EN 1998-1:2004 5.1.2)",
    "4'ten büyük (EN 1998-1:2004 5.1.2)":
        "greater than 4 (EN 1998-1:2004 5.1.2)",
    "6'nın altında":
        "below 6",
    "ACadSharp DWG dönüştürmesi güvenli biçimde tamamlanmadı (exit={0}).":
        "The ACadSharp DWG conversion did not complete safely (exit={0}).",
    "ACadSharp DXF çıktısı ezdxf tarafından okunamadı: {0}":
        "ezdxf could not read the ACadSharp DXF output: {0}",
    "ACadSharp birim başlığı tutarsız: DWG INSUNITS={0}, üretilen DXF INSUNITS={1}; analiz yapılmadı.":
        "Inconsistent ACadSharp unit header: DWG INSUNITS={0}, generated DXF INSUNITS={1}; no analysis was run.",
    "ACadSharp dönüşüm raporu başarılı olsa da geçerli çıktı dosyası yok":
        "The ACadSharp conversion report indicates success but no valid output file exists",
    "ACadSharp dönüşümünde modelspace geometrik nesne türü sayısı azaldı veya blok geometrik envanteri azaldı; çıktı analiz için reddedildi. Modelspace/blok tür-adet eşleşmesi tam geometrik eşdeğerlik kanıtlamaz. ":
        "In the ACadSharp conversion the count of a modelspace geometric entity type or the block geometric inventory decreased; the output was rejected for analysis. Matching modelspace/block type counts do not prove full geometric equivalence. ",
    "ACadSharp yan süreci DLL olarak bulundu ancak .NET 10 runtime bulunamadı":
        "The ACadSharp sidecar was found as a DLL but the .NET 10 runtime was not found",
    "ACadSharp yan süreci eski veya tutarsız envanter protokolü üretti; tür bazlı kaynak/çıktı karşılaştırması yapılamadığı için dönüşüm reddedildi: ":
        "The ACadSharp sidecar produced an outdated or inconsistent inventory protocol; the per-type source/output comparison could not be made, so the conversion was rejected: ",
    "ACadSharp yan süreci çalıştırılabilir değil: {0}":
        "The ACadSharp sidecar is not executable: {0}",
    "ACadSharp yan süreci çalıştırılamadı: {0}":
        "The ACadSharp sidecar could not be run: {0}",
    "ACadSharp yan süreç sonucu okunamadı: {0}":
        "The ACadSharp sidecar result could not be read: {0}",
    "ACadSharp {0} türünde {1} bildirim üretti; örnek: {2}":
        "ACadSharp issued {1} notices of type {0}; example: {2}",
    "Aday aralığı, aynı analiz katmanında benzer uzunluk/örtüşme taşıyan çoklu paralel kaynak çizgiler arasında tekrarlanıyor. Bu çizim dokusu ana kirişten çok tekrarlı dar geometriyi destekliyor; tek başına nervür veya fiziksel eleman doğrulaması değildir.":
        "The candidate spacing repeats between several parallel source lines of similar length/overlap on the same analysis layer. This drawing texture supports repetitive narrow geometry rather than a main beam; on its own it does not verify a rib or a physical member.",
    "Aday kaynak topolojisiyle aks-balonu sembolü olarak ayrıldı; KZ kiriş etiketi eşleştirmesi uygulanmadı.":
        "The candidate was separated as a grid-bubble symbol by its source topology; KZ beam-label matching was not applied.",
    "Aday sınırlarından biri üç kenarlı HATCH yoluyla çakışıyor/aynı köşeyi paylaşıyor (çevrimin kapalı olup olmadığı ayrıca kaydedildi) ve aynı yerel bölgede birden çok çaplı donatı notu bulunuyor. Bu birleşik kaynak kanıtı ana plan kirişi kararını desteklemiyor; detayın kesin mühendislik alt türü belirsizdir.":
        "One candidate boundary coincides with a three-sided HATCH path or shares its vertex (whether the loop is closed was recorded separately), and several diameter reinforcement notes lie in the same local area. This combined source evidence does not support a main plan beam; the exact engineering subtype of the detail is uncertain.",
    "Aday sınırına düzenli aralıklı, yaklaşık dik riser çizgileri bağlanıyor ve yakın kaynak metin/ölçü merdiven bağlamını destekliyor. Geometri merdivenle ilişkili inceleme adayıdır; taşıyıcı işlevi ve normal kat kirişi olduğu doğrulanmadı.":
        "Regularly spaced, approximately perpendicular riser lines connect to the candidate boundary and nearby source text/dimensions support a stair context. The geometry is a stair-related review candidate; its load-bearing function and that it is a regular floor beam were not verified.",
    "Aday çizgisine paralel ikinci kaynak çizgi yüksek örtüşmeyle devam ediyor; iki çizgi de aynı yönde dönen, birbirine paralel ve aralık boyunca uzayan köşe kollarına bağlanıyor. Bu çoklu çevre konturu kanıtıdır; çizgilerin mimari işlevi veya taşıyıcı kiriş olup olmadığı tek başına belirlenemez.":
        "A second parallel source line continues along the candidate line with high overlap; both lines connect to corner legs that turn in the same direction, are parallel to each other and extend along the span. This is evidence of a multiple outline contour; whether the lines are architectural or a load-bearing beam cannot be determined from it alone.",
    "Adayın kaynak çift geometrisi veya kaynak handle'ları doğrulanamadı; kaynak KZ ilişkisi kurulmadı.":
        "The candidate's source line pair or source handles could not be verified; no source KZ relation was established.",
    "Aks balonu bloğundaki halka/radyal çizgiler anotasyon geometrisi olarak ayrıldı; aks çizgisi sayılmadı.":
        "Rings/radial lines in the grid-bubble block were separated as annotation geometry; they were not counted as grid lines.",
    "Aks etiketi kiriş etiketi olarak kullanılmadı.":
        "The grid label was not used as a beam label.",
    "Aks içerebilecek INSERT bloğu bulunamadı.":
        "No INSERT block that could contain grid lines was found.",
    "Aks içerebilecek INSERT geçersiz veya sıfıra yakın ölçek nedeniyle okunmadı.":
        "An INSERT that could contain grid lines was not read because of an invalid or near-zero scale.",
    "Aks için seçilen kaynak katmanı kolon, kiriş veya perde analizinde de kullanılıyor; bu katmandaki çizgi grupları kaynak aks sayılmadı.":
        "The source layer selected for grid lines is also used in the column, beam or wall analysis; line groups on this layer were not counted as source grid lines.",
    "Aks referansları hazırlanırken analiz iptal edildi":
        "Analysis cancelled while preparing grid references",
    "Aks üretimi için kolon merkezi bulunamadı":
        "No column centre found for generating grid lines",
    "Analiz birimi kullanıcı tarafından seçildi; geometrik aday {0}, DXF başlık birimi {1}. Bu kanıtlar fiziksel birimi bağımsız doğrulamaz.":
        "The analysis unit was selected by the user; geometric candidate {0}, DXF header unit {1}. This evidence does not independently verify the physical unit.",
    "Analiz birimi kullanıcı tarafından seçildi; sıfır olmayan DXF birim başlığı desteklenmediği için başlıkla fiziksel uyum doğrulanamadı.":
        "The analysis unit was selected by the user; because the non-zero DXF unit header is not supported, physical agreement with the header could not be verified.",
    "Analiz bölgesi dört sonlu koordinat içermeli":
        "The analysis region must contain four finite coordinates",
    "Analiz bölgesinde minimum koordinatlar maksimumlardan küçük olmalı":
        "In the analysis region the minimum coordinates must be smaller than the maximum coordinates",
    "Structural CAD Analyzer yalnızca statik kalıp planlarının geometrik kontrolü için geliştirilmiştir. Lütfen mimari projeleri, donatı açılımlarını veya uygulama detaylarını yüklemeyiniz.":
        'Structural CAD Analyzer is designed only for the geometric checking of structural formwork plans. Please do not upload architectural drawings, reinforcement layouts or construction details.',
    "Statik kalıp planı bölgesini analiz bölgesi olarak seçin":
        'Select the structural formwork plan region as the analysis region',
    "Analiz kapsamı doğrulanmadı: bölge seçilmedi ve dosyanın tek bir kat planı olduğu beyan edilmedi. Karma paftada (plan, kesit, detay, mimari çizim) eleman bağlamı bilinmediğinden fiziksel ölçüler ve {0} ön taraması üretilmedi. Bir analiz bölgesi seçin veya dosya tek plansa kapsam_onayli=True / CLI --tek-plan kullanın.":
        "Analysis scope not verified: no region was selected and the file was not declared to be a single floor plan. In a mixed sheet (plan, section, detail, architectural drawing) the element context is unknown, so no physical dimensions or {0} prescreen were produced. Select an analysis region, or if the file is a single plan use kapsam_onayli=True / CLI --tek-plan.",
    "Analiz kullanıcı tarafından iptal edildi":
        "Analysis cancelled by the user",
    'Analiz çıktısı için ayrı bir yol belirtin; kaynak DXF/DWG hiçbir zaman değiştirilmez.':
        'Give a separate output path for the analysis; the source DXF/DWG is never modified.',
    'Çıktı kaynak dosyanın kendisi; kaynak çizim hiçbir zaman değiştirilmez. Farklı bir çıktı yolu verin.':
        'The output is the source file itself; the source drawing is never modified. Give a different output path.',
    "Analiz ölçeği kullanıcı tarafından verilen fiziksel referanslardan kuruldu; bu, çizimin mühendislik doğrulaması değildir.":
        "The analysis scale was set from physical references supplied by the user; this is not an engineering verification of the drawing.",
    "Ayar birimi ile ölçek modelinin fiziksel birimi aynı olmalıdır":
        "The settings unit and the physical unit of the scale model must be the same",
    "Aynı doğrultu/koordinattaki çizgiler arasında geometrik devamlılık kanıtı yok; parçalar bir aks olarak birleştirilmedi.":
        "No geometric continuity evidence between lines on the same direction/coordinate; the segments were not merged into one grid line.",
    "Aynı eleman kodu için kaynak detay başlıkları çelişkili":
        "Source detail titles for the same element code are contradictory",
    "Aynı etiketli iki kapalı, kompakt çokgen balon seçili plan bölgesinin karşılıklı kenarlarında hizalanıyor. Aradaki çizgi kaynak LINE olarak bulunmadı; bu kayıt yalnızca kaynağa dayalı aks referansıdır.":
        "Two closed, compact polygon bubbles with the same label align on opposite edges of the selected plan region. The line between them was not found as a source LINE; this record is only a source-based grid reference.",
    "Aynı katman ve analiz bölgesinde KZ etiketi var; kaynak geometriyle ilişki koşulları doğrulanamadı.":
        "A KZ label exists on the same layer and analysis region; the conditions for a relation to the source geometry could not be verified.",
    "Aynı katmanda üç çizgili, açık U-çevrim topolojisi en az üç kez yineleniyor. Aday koridorunda K etiketi ankrajı ve uçta kolon merkezi yakınlığı bulunmadı. Kaynak çizgi çifti korunarak kesin geometrik kiriş statüsünden belirsiz incelemeye alındı; bu topoloji tek başına kiriş olmadığını kanıtlamaz.":
        "A three-line open U-loop topology repeats at least three times on the same layer. No K label anchor in the candidate corridor and no column centre near the ends were found. The source line pair was kept and moved from definite geometric beam status to uncertain review; this topology alone does not prove that it is not a beam.",
    "Aynı katmandaki bazı KZ metinlerinin ankrajı çözülemedi; analiz bölgesi içinde olup olmadıkları belirlenemedi.":
        "The anchors of some KZ texts on the same layer could not be resolved; whether they lie inside the analysis region could not be determined.",
    "Aynı kaynak etiketi, ortak katman, kesit genişliği ve birleşim aralığı uyumlu iki geometrik adayla ilişkilendirildi; segmentler birleştirilmedi ve fiziksel kiriş sayısı doğrulanmadı.":
        "The same source label was associated with two geometric candidates consistent in shared layer, section width and joint gap; the segments were not merged and the physical beam count was not verified.",
    "Aynı kaynak katmanı başka bir analiz rolüne de verildi; çizgi grubu bu nedenle kaynak aks olarak sayılmadı ve inceleme adayı olarak korundu.":
        "The same source layer was also assigned to another analysis role; therefore the line group was not counted as a source grid line and was kept as a review candidate.",
    "Aynı kaynak modelspace katmanında tekil eşleşme; etiket ankrajı uç aralığı dışında olduğundan döndürülmüş yazı gövdesi örtüşmesi ve kesit ölçüsü mevcut ölçek hipotezi altında destekleyici kanıt olarak kullanıldı. Ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        "Unique match on the same source modelspace layer; because the label anchor lies outside the end range, the rotated text-body overlap and the section dimension were used as supporting evidence under the current scale hypothesis. Scale and physical beam are not considered verified.",
    "Aynı kaynak modelspace katmanında; yön, eksen aralığı ve kesit şeridi koşulları sağlandı, eşleşme tekil. Kesit notu ayrı kanıt olarak sınıflandırıldı.":
        "On the same source modelspace layer; the direction, axis spacing and section-strip conditions were met and the match is unique. The section note was classified as separate evidence.",
    "Aynı kaynak nesne kullanıcı tarafından hem kolon hem perde rolünde seçilmiş":
        "The same source entity was selected by the user in both the column and the wall role",
    "Aynı kaynak yazısı birden fazla aks için olası olduğundan etiket atanmadı.":
        "The same source text is a possible label for more than one grid line, so no label was assigned.",
    "Aynı konumda mükerrer bulgu raporlandı.":
        "A duplicate finding was reported at the same location.",
    "Açık birim seçimi ile kalibrasyon aynı anda kullanılamaz":
        "An explicit unit selection and a calibration cannot be used at the same time",
    "Açık birim seçimi {0}, DXF başlığı {1}; fiziksel birim doğrulanmadı.":
        "Explicit unit selection {0}, DXF header {1}; physical unit not verified.",
    "Açık birim seçimi {0}, {1} bağımsız geometri örneğine dayanan {2} hipoteziyle çelişiyor. Analiz seçilen birim varsayımıyla sürdürüldü; fiziksel birim doğrulanmış sayılmaz.":
        "The explicit unit selection {0} conflicts with the {2} hypothesis based on {1} independent geometry samples. The analysis continued under the selected unit assumption; the physical unit is not considered verified.",
    "Açık kullanıcı birimi için yeterli bağımsız geometrik kanıt yok. Analiz bu birimi yalnızca kullanıcı varsayımı olarak kullanır; fiziksel ölçüler doğrulanmış değildir.":
        "Not enough independent geometric evidence for the explicit user unit. The analysis uses this unit only as a user assumption; physical dimensions are not verified.",
    "Açık kullanıcı birimini destekleyen yeterli ölçek kanıtı yok. Geometrik analiz kullanıcı varsayımıyla sürdü; fiziksel ölçü ve ön kontrol değerlendirilmedi.":
        "Not enough scale evidence supports the explicit user unit. The geometric analysis continued under the user assumption; physical dimensions and the prescreen were not evaluated.",
    "Açıklama yok":
        "No description",
    "Basit, kapalı ve kendini kesmeyen düzlemsel kontur doğrulandı; ortogonal olmayan geometri için fiziksel kesit ölçüsü veya COLUMN/PERDE türü çıkarılmadı":
        "A simple, closed, non-self-intersecting planar contour was verified; no physical section dimension or COLUMN/WALL type was derived for non-orthogonal geometry",
    "Bağlam başlıkları bölgesel profil ve mekânsal bölge önerilerinde kanıt olarak raporlanır. Yakınlık tek başına üyelik veya eleman türü değildir; motor bölgeyi otomatik daraltmaz.":
        "Context titles are reported as evidence in the regional profile and the spatial region proposals. Proximity alone is not membership or an element type; the engine does not narrow the region automatically.",
    "Bağımsız fiziksel doğrulama beyanı kaynak türüyle uyumlu değil":
        "The independent physical verification declaration is not compatible with the source type",
    "Belirsizlik aralığı geçersiz":
        "Invalid uncertainty interval",
    "Belirsizlik negatif olamaz ve fiziksel mesafeden küçük olmalıdır":
        "The uncertainty cannot be negative and must be smaller than the physical distance",
    "Bilinmeyen kategori: {0}":
        "Unknown category: {0}",
    "Birbiriyle yön ve boyuna izdüşüm örtüşmesi gösteren etiketsiz çiftler, taşıyıcı merkezlerinin izdüşüm zarfı dışında kümeleniyor; kesit/detay başlığı küme zarfında. Kaynak geometriler silinmedi; ana plan kirişi oldukları doğrulanmadı.":
        "Unlabelled pairs that overlap each other in direction and longitudinal projection cluster outside the projected envelope of the supporting centres; a section/detail title lies in the cluster envelope. The source geometry was not deleted; it was not verified that they are main plan beams.",
    "Birden fazla etiket/geometri olasılığı var; otomatik ilişki kurulmadı.":
        "There are several label/geometry possibilities; no automatic relation was established.",
    "Birim belirsiz: {0}":
        "Unit ambiguous: {0}",
    "Birim için yeterli ve tutarlı kanıt bulunamadı":
        "No sufficient and consistent evidence for the unit was found",
    "Birim veya kalibrasyon kanıtı seçilen fiziksel ölçekle çelişiyor. Ham geometri analizi sürdü; fiziksel eşikler ve ölçeğe bağlı eşleştirme toleransları doğrulanmış kabul edilemez.":
        "The unit or calibration evidence conflicts with the selected physical scale. The raw-geometry analysis continued; physical thresholds and scale-dependent matching tolerances cannot be considered verified.",
    "Birim, doğrulanmış kesit geometrilerinin boyut aralığı sezgisiyle seçildi; fiziksel birim bağımsız ölçüyle doğrulanmış değildir.":
        "The unit was selected by a heuristic on the size range of verified section geometries; the physical unit is not verified by an independent measurement.",
    "Birim/kalibrasyon çelişkisi":
        "Unit/calibration conflict",
    "Boş insan doğrulama alanları yalnız proje sahibinin incelemesinden sonra doldurulabilir.":
        "Empty human-verification fields may only be filled after the project owner's review.",
    "Bu alan düşey taşıyıcı olma olasılığını kaynak pafta içi kanıtlarla ifade eder; kolon/perde türünü, fiziksel doğrulamayı veya yönetmelik uygunluğunu belirlemez.":
        "This field states the likelihood of a vertical load-bearing member from evidence within the source sheet; it does not determine the column/wall type, physical verification or code compliance.",
    "Bu çizgi çifti, aynı katmandaki daha geniş ve tekil olarak eşleşmiş; yazılı kesit boyutlarından biriyle çizim-içi ölçekte desteklenen bir koridorun içinde ve onunla paralel/örtüşen konumda. Dar çiftin ana kiriş olduğu veya nervür olduğu kanıtlanmadığından geometrisi korunarak belirsiz bırakıldı.":
        "This line pair lies inside, parallel to and overlapping a wider, uniquely matched corridor on the same layer that is supported at drawing scale by one of the written section dimensions. Since it is not proven that the narrow pair is a main beam or a rib, its geometry was kept and it was left uncertain.",
    "Bölge analizi için kaynak dosyadan farklı bir çıktı yolu gerekli":
        "Region analysis requires an output path different from the source file",
    "Bölge dışında, sınırı kesen veya güvenle aktarılamayan nesneler analiz edilmedi.":
        "Entities outside the region, crossing its boundary or not transferable reliably were not analysed.",
    "Bölge içindeki tekil eleman etiketi, aynı kodlu kolon/perde detay başlığıyla eşleşiyor; sınıf pafta içi adaydır":
        "The unique element label in the region matches a column/wall detail title with the same code; the class is a candidate within the sheet",
    "Bölge seçilmedi; kullanıcı dosyanın tek bir kat planı olduğunu beyan etti. Analiz bölgesi tüm çizimin sınırları (%1 pay) olarak alındı.":
        "No region was selected; the user declared that the file is a single floor plan. The analysis region was taken as the extents of the whole drawing (1% margin).",
    "Bölge türü için yeterli bağımsız bağlam kanıtı yok":
        "Not enough independent context evidence for the region type",
    "CADENA/CADENAS katmanının bağ kirişi, zincir veya başka çizim semantiği olduğu ayırt edilemedi":
        "Whether the CADENA/CADENAS layer is a tie beam, a chain or other drawing semantics could not be distinguished",
    "DIMLFAC farkı tek başına fiziksel ölçeği kanıtlamaz; seçili bölgede ayrı ölçü bağlamları bulunabilir.":
        "A DIMLFAC difference alone does not prove a physical scale; separate dimension contexts may exist in the selected region.",
    "DWG analiz çıktısı .dxf olmalıdır; kaynak DWG üzerine yazılmaz":
        "The DWG analysis output must be .dxf; the source DWG is not overwritten",
    "DWG analiz çıktısı kaynak DWG ile aynı dosyaya çözümlenemez":
        "The DWG analysis output cannot resolve to the same file as the source DWG",
    "DWG analizi için kaynak DWG'den ayrı bir DXF çıkış yolu belirtin":
        "For a DWG analysis, specify a DXF output path separate from the source DWG",
    "DWG dosyası bulunamadı: {0}":
        "DWG file not found: {0}",
    "DWG dosyası seçili okuyucu ile geçici DXF formatına dönüştürüldü.":
        "The DWG file was converted to a temporary DXF with the selected reader.",
    "DWG girdisi için okuyucuyu açıkça seçin: dwg_okuyucu='acadsharp'. LibreDWG ile önceden DXF'e dönüştürülen dosyalar mevcut DXF akışında açılabilir.":
        "Select the reader explicitly for DWG input: dwg_okuyucu='acadsharp'. Files converted to DXF beforehand with LibreDWG can be opened in the existing DXF workflow.",
    "DWG okuyucusu desteklenmeyen veya eksik CAD verisi bildirimi üretti; analiz sonucu bu sınırlamayla değerlendirilmelidir.":
        "The DWG reader reported unsupported or missing CAD data; the analysis result must be assessed with this limitation.",
    "DWG, isteğe bağlı ACadSharp yan süreciyle geçici DXF'e dönüştürüldü; birim başlığı ve analiz güvenliği ayrıca değerlendirilir.":
        "The DWG was converted to a temporary DXF with the optional ACadSharp sidecar; the unit header and analysis safety are assessed separately.",
    "DXF $INSUNITS={0} desteklenmiyor; açık kullanıcı birimi {1} ile analiz sürdürüldü, fiziksel birim doğrulanmadı.":
        "DXF $INSUNITS={0} is not supported; the analysis continued with the explicit user unit {1}, the physical unit was not verified.",
    "DXF $INSUNITS={0} desteklenmiyor; geometri mm/cm/m birimine çevrilerek yorumlanmadı":
        "DXF $INSUNITS={0} is not supported; the geometry was not interpreted by converting it to mm/cm/m",
    "DXF $INSUNITS={0} uygulamanın fiziksel birim kapsamı dışında; kalibrasyon geometrik ölçek varsayımı olarak kullanılabilir ancak fiziksel ön kontrolü açmaz.":
        "DXF $INSUNITS={0} is outside the physical unit scope of the application; a calibration can be used as a geometric scale assumption but does not enable the physical prescreen.",
    "DXF başlığı {0}, ancak açık kullanıcı seçimi ve en az {1} bağımsız geometri örneği {2} biriminde uyuşuyor. Fiziksel ön kontrol koşullu ön tarama olarak yapıldı; başlık çelişkisi çözülmüş değil, gözden geçirilmeli.":
        "The DXF header is {0}, but the explicit user selection and at least {1} independent geometry samples agree on the unit {2}. The physical check was run as a conditional prescreen; the header conflict is not resolved and should be reviewed.",
    "DXF başlığı {0}, geometrik aday {1}; kullanıcı seçimi bu çelişkiyi otomatik çözmez.":
        "DXF header {0}, geometric candidate {1}; the user selection does not resolve this conflict automatically.",
    "DXF başlığında {0} birimi var; {1}":
        "The DXF header states the unit {0}; {1}",
    "DXF birim başlığı bilinmiyor; {0}":
        "DXF unit header unknown; {0}",
    "DXF içinde katman bulunamadı: {0}":
        "Layer not found in the DXF: {0}",
    "Daireler düzenli çok-satırlı bir kafes oluşturuyor, kapalı sınırlarla çevrili ve yakındaki kaynak yazı donatı/etriye/çiroz detay bağlamını belirtiyor. Aday kolon sayımından çıkarıldı; kaynak nesneler silinmedi.":
        "The circles form a regular multi-row grid enclosed by closed boundaries, and nearby source text indicates a reinforcement/stirrup/cross-tie detail context. The candidate was removed from the column count; the source entities were not deleted.",
    "Desteklenmeyen aks katmanı geometrisinin analiz bölgesiyle ilişkisi hesaplanamadı.":
        "The relation of unsupported grid-layer geometry to the analysis region could not be computed.",
    "Desteklenmeyen fiziksel birim: {0}":
        "Unsupported physical unit: {0}",
    "Desteklenmeyen hedef birim: {0}":
        "Unsupported target unit: {0}",
    "Desteklenmeyen referans birimi: {0}":
        "Unsupported reference unit: {0}",
    "Desteklenmeyen yapılandırılmış kalibrasyon kaynak türü":
        "Unsupported structured calibration source type",
    "Dikdörtgen kesit, tekil kaynak eleman etiketi ve kiriş ekseni bağlantısı birlikte kolon adayını destekliyor; fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "A rectangular section, a unique source element label and a connection to a beam axis together support a column candidate; the physical type and compliance must be verified separately",
    "Dikdörtgen kesit, tekil yerel eleman etiketi ve geometrik kiriş teması kolon adayını destekliyor; kaynak detay sınıfı bulunmadığından fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "A rectangular section, a unique local element label and geometric beam contact support a column candidate; since no source detail class exists, the physical type and compliance must be verified separately",
    "Dikey elemanın özgün kaynak handle ilişkisi doğrulanamadı; analiz handle kaynak kimliği olarak kullanılmadı.":
        "The original source handle relation of the vertical element could not be verified; the analysis handle was not used as the source identity.",
    "Dosya başarıyla okundu ve ayrıştırıldı.":
        "The file was read and parsed successfully.",
    "Dosya işlenirken kritik hata oluştu.":
        "A critical error occurred while processing the file.",
    "Doğrulanmış kesit oranı {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Verified section ratio {0}; geometric wall candidate only, structural type/code compliance not verified",
    "Doğrulanmış kesit; {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Verified section; {0}; geometric wall candidate only, structural type/code compliance not verified",
    "Doğrulanmış sınırın oranı geometrik perde adaylığı için {0}":
        "The ratio of the verified boundary is {0} for a geometric wall candidate",
    "Döngüsel INSERT zinciri güvenli biçimde sonlandırıldı.":
        "A cyclic INSERT chain was terminated safely.",
    "Dönüştürülen değer sonlu sayı olmalıdır":
        "The converted value must be a finite number",
    "Dönüşüm sonucu sonlu sayı olmalıdır":
        "The conversion result must be a finite number",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır ve en/boy oranı {0}; yalnız geometrik aday":
        "Rectangular boundary verified in the world plane and aspect ratio {0}; geometric candidate only",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır; {0}; yalnız geometrik aday":
        "Rectangular boundary verified in the world plane; {0}; geometric candidate only",
    "Düz XY düzleminde olmayan veya WCS merkezi hesaplanamayan CIRCLE kolon geometrisi dışlandı.":
        "CIRCLE column geometry not in the flat XY plane, or whose WCS centre could not be computed, was excluded.",
    "Düzenli donatı kesiti/etriye geometrisi kolon adayı sayılmadı; kaynak çizim nesneleri korunup bağlam kanıtı kaydedildi.":
        "Regular reinforcement section/stirrup geometry was not counted as a column candidate; the source drawing entities were kept and the context evidence was recorded.",
    "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; esiksiz deneysel inceleme metriği":
        "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; experimental review metric without a threshold",
    "Eksen sonlu ve sıfırdan ayrılabilir bir uzunlukta doğrulanamadı.":
        "The axis could not be verified with a finite length distinguishable from zero.",
    "En yakın aynı katman KZ metninin WCS ankrajı veya yönü çözülemedi; ilişki kurulmadı.":
        "The WCS anchor or direction of the nearest KZ text on the same layer could not be resolved; no relation was established.",
    "Etiket ankrajı kaynak sınır çizgilerinin ortak boy aralığının dışında.":
        "The label anchor lies outside the common length range of the source boundary lines.",
    "Etiket ankrajının kiriş eksenine dik uzaklığı geometrik şerit yarı genişliğini aşıyor.":
        "The perpendicular distance of the label anchor from the beam axis exceeds the half-width of the geometric strip.",
    'Etiket yalnız bir adayın şeridi içinde ve o adayın doğrultusunda yazılmış; bu aday yalnız uç yakınlığıyla ilişkiliydi.':
        'The label lies inside the strip of only one candidate and is written along it; this candidate was related only by end proximity.',
    "Etiket konumundan birden fazla sınır adayı yarışıyordu; yazılı kesit boyutlarından biri yalnız bir adayın geometrik aralığıyla yazım hassasiyetinde uyuştu. Bu çizim-içi ilişki fiziksel kiriş doğrulaması değildir.":
        "Several boundary candidates competed from the label position; one of the written section dimensions agreed, within notation precision, with the geometric spacing of only one candidate. This drawing-internal relation is not a physical beam verification.",
    "Etiket okunamadı; seçili plan rolündeki kapalı kesit, aynı çizimde tekrarlanan çelişkisiz kolon/perde detay kesit ailesiyle uyuşuyor. Eleman kimliği ve fiziksel ölçü doğrulanmış sayılmaz.":
        "Label unreadable; the closed section in the selected plan role matches a non-contradictory column/wall detail section family repeated in the same drawing. Element identity and physical dimensions are not considered verified.",
    "Etiketle yarım santim içinde örtüşen en az iki kolon gerekli":
        "At least two columns overlapping the label within half a centimetre are required",
    "Etiketli balon sembolü kaynak geometridir; tek başına tam aks çizgisi veya fiziksel açıklık değildir.":
        "A labelled bubble symbol is source geometry; on its own it is not a complete grid line or a physical span.",
    "Exploded line/text geometry creates drawing-internal scale hypotheses only. Independent physical references and region verification are still required.":
        "Exploded line/text geometry creates drawing-internal scale hypotheses only. Independent physical references and region verification are still required.",
    "Eğik / açılı kiriş çizgisi ({0:.1f}°)":
        "Skewed / angled beam line ({0:.1f}°)",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığındadır; farkın yuvarlama, çizim hassasiyeti veya farklı ölçüm tanımından kaynaklandığı belirlenemiyor.":
        "The difference is within the half-digit interval derived from the notation precision of the note; whether it results from rounding, drawing precision or a different measurement definition cannot be determined.",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığını aşıyor; bu farkın tasarım uyuşmazlığı olup olmadığı ayrıca doğrulanmadı.":
        "The difference exceeds the half-digit interval derived from the notation precision of the note; whether this is a design inconsistency was not verified separately.",
    "Farklı etiketli iki kaynak kiriş adayı, sınırlarından türetilen yarı genişlik zarfında T/L temas geometrisi gösteriyor. Bu yalnız geometrik bağlantıdır; fiziksel mesnet veya statik yeterlilik değildir.":
        "Two source beam candidates with different labels show a T/L contact geometry within the half-width envelope derived from their boundaries. This is a geometric connection only, not a physical support or structural adequacy.",
    "Fiziksel değerler seçili ölçek varsayımına çevrilmiştir; bu analiz tek başına bağımsız birim doğrulaması değildir.":
        "Physical values are converted under the selected scale assumption; this analysis alone is not an independent unit verification.",
    "Fiziksel doğrulama beyanı boolean olmalıdır":
        "The physical verification declaration must be a boolean",
    "Fiziksel doğrulama beyanı için kaynak kalibrasyon referansları gereklidir.":
        "Source calibration references are required for a physical verification declaration.",
    "Fiziksel mesafe":
        "Physical distance",
    "Fiziksel mesafe hedef birimde temsil edilemiyor":
        "The physical distance cannot be represented in the target unit",
    "Fiziksel mesafe sıfırdan büyük olmalıdır":
        "The physical distance must be greater than zero",
    "Fiziksel minimum kesit ön kontrolü değerlendirilmedi; seçilen ölçek için yeterli ve çelişkisiz kanıt bulunmuyor. Ham geometri analizi bu uyarıdan bağımsızdır.":
        "The physical minimum-section prescreen was not evaluated; there is no sufficient, non-contradictory evidence for the selected scale. The raw-geometry analysis is independent of this warning.",
    "Fiziksel ölçek güvenilir değil":
        "Physical scale not reliable",
    "GUI kaynak görünürlüğü katman görünürlüğü ayarından; analiz girdisi ayrı rol seçimi ve WCS bölge politikasından belirlenir.":
        "GUI source visibility is set by the layer visibility settings; the analysis input is set by the separate role selection and the WCS region policy.",
    "Genel katmandaki nesne kolon için yeterli aks ve tarama kanıtı taşımıyor; değerlendirme dışında bırakıldı.":
        "The entity on the general layer does not carry enough grid and hatch evidence for a column; it was left out of the assessment.",
    "Geometri eşleşmesi aday kanıtıdır; KZ etiketi kaynak pafta ilişkisi, uç desteği ise fiziksel mesnet doğrulaması değildir.":
        "A geometric match is candidate evidence; a KZ label is a relation within the source sheet, and end support is not a physical support verification.",
    "Geometrik aralık yazılı iki kesit boyutundan biriyle sayısal olarak uyuşuyor; çizim yönü ve kesit eksenleri doğrulanmadığı için bunun genişlik olduğu çıkarılamaz.":
        "The geometric spacing numerically matches one of the two written section dimensions; since the drawing direction and the section axes were not verified, it cannot be inferred that this is the width.",
    "Geometrik aralık, yazılı iki kesit boyutundan hiçbiriyle bu sayısal karşılaştırmada uyuşmuyor.":
        "In this numerical comparison the geometric spacing matches neither of the two written section dimensions.",
    "Geometrik eksen uzunluğu doğrulanamadı.":
        "The geometric axis length could not be verified.",
    "Geometrik eşleştirme toleransları seçilen ölçek varsayımından türetilmiştir; birim çelişkisinde ham koordinatlardaki toleranslar fiziksel olarak güvenilir değildir.":
        "Geometric matching tolerances are derived from the selected scale assumption; in a unit conflict the tolerances in raw coordinates are not physically reliable.",
    "Geometrik sınıf adayı ile aynı kodlu kaynak detay başlığı çelişiyor":
        "The geometric class candidate conflicts with the source detail title of the same code",
    "Geometrik ön tarama: doğrulanmış sınır kalınlığı ({0:.1f} {1}) yazılım içi inceleme eşiğinin ({2:.1f} {3}) altında. Kat yüksekliği, fiziksel eleman türü, süneklik ve uygulanabilir yönetmelik koşulları bilinmediğinden bu bir perde sayımı veya yönetmelik ihlali değildir.":
        "Geometric prescreen: the verified boundary thickness ({0:.1f} {1}) is below the software's internal review threshold ({2:.1f} {3}). Since the storey height, the physical member type, the ductility and the applicable code conditions are unknown, this is not a wall count or a code violation.",
    "Gerçek geometrik çakışma tespit edildi.":
        "A real geometric overlap was detected.",
    "Geçersiz veya sayısal olarak ayırt edilemeyen eksen güvenilir geometri olarak raporlanmadı.":
        "An invalid or numerically indistinguishable axis was not reported as reliable geometry.",
    "Geçersiz şiddet: {0}":
        "Invalid severity: {0}",
    "Geçici DXF dosyası oluşturulamadı veya boş.":
        "The temporary DXF file could not be created or is empty.",
    "Geçici DXF doğrulanamadı.":
        "The temporary DXF could not be verified.",
    "Groups use overlapping text-rounding intervals and distinct source geometry. No mean is calculated; grouping is review support only, not calibration.":
        "Groups use overlapping text-rounding intervals and distinct source geometry. No mean is calculated; grouping is review support only, not calibration.",
    "HATCH bileşik geometrisi mevcut ancak katmanı seçili kolon/perde bağlamında değil; aday olarak sınıflandırılmadı":
        "Composite HATCH geometry exists but its layer is not in the selected column/wall context; it was not classified as a candidate",
    "HATCH sınırı seçili kolon/perde katmanında değil; çoklu, eğri veya çözülemeyen sınır geometri adayı olarak kullanılmadı":
        "The HATCH boundary is not on a selected column/wall layer; a multiple, curved or unresolvable boundary was not used as a geometry candidate",
    "HATCH sınırı tek kapalı, düzlemsel ve düz kenarlı ortogonal kontur olarak çözülemedi":
        "The HATCH boundary could not be resolved as a single closed, planar, straight-edged orthogonal contour",
    "HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "The HATCH could not be verified as a single closed planar rectangular boundary",
    "HATCH çoklu path/iç boşluk içeriyor; birleşik kesit sınırı olarak yorumlanmadı":
        "The HATCH contains multiple paths/inner voids; it was not interpreted as a composite section boundary",
    "Ham WCS mesafesi hesaplanamadı":
        "The raw WCS distance could not be computed",
    "Ham WCS mesafesi sonlu ve sıfırdan büyük olmalıdır":
        "The raw WCS distance must be finite and greater than zero",
    "Her aks etiketi profil değeri (balon_katmanı, metin_katmanı) ikilisi olmalıdır":
        "Each grid-label profile value must be a (bubble_layer, text_layer) pair",
    "INSERT içindeki HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "The HATCH inside the INSERT could not be verified as a single closed planar rectangular boundary",
    "INSERT içindeki seçili HATCH tek, kapalı ve düzlemsel dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "The selected HATCH inside the INSERT could not be resolved as a single closed planar rectangular boundary; no column candidate was produced.",
    "INSERT içindeki seçili geometrik nesne desteklenen doğrulanmış kolon sınırına çevrilemedi.":
        "The selected geometric entity inside the INSERT could not be converted into a supported verified column boundary.",
    "INSERT içindeki seçili geometrinin fiziksel kesit ölçüsü doğrulanamadı; kaynak nesne kolon ölçüsü olarak kullanılmadı.":
        "The physical section dimension of the selected geometry inside the INSERT could not be verified; the source entity was not used as a column dimension.",
    "INSERT içindeki seçili katman geometrisi bu analiz yolunda bağımsız kolon sınırı olarak çözümlenmedi.":
        "The selected layer geometry inside the INSERT was not resolved as an independent column boundary in this analysis path.",
    "INSERT içindeki {0} nesnesi güvenle dönüştürülemedi":
        "The {0} entity inside the INSERT could not be transformed reliably",
    "INSERT kırpma durumu belirlenemedi; iç aks geometrisi dışlandı.":
        "The INSERT clipping state could not be determined; the inner grid geometry was excluded.",
    "INSERT kırpma durumu güvenilir biçimde belirlenemedi; iç geometri okunmadı.":
        "The INSERT clipping state could not be determined reliably; the inner geometry was not read.",
    "INSERT çocukları güvenle dönüştürülemedi: {0}":
        "The INSERT children could not be transformed reliably: {0}",
    "INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; iç geometri dışlandı.":
        "The relation of the INSERT to the analysis region could not be computed; the inner geometry was excluded.",
    "INSUNITS is a metadata hypothesis. Candidate comparisons can expose local agreement or conflict, but cannot establish whether the header or the exploded annotation is physically correct.":
        "INSUNITS is a metadata hypothesis. Candidate comparisons can expose local agreement or conflict, but cannot establish whether the header or the exploded annotation is physically correct.",
    "JSON raporunda desteklenmeyen değer türü: {0}":
        "Unsupported value type in the JSON report: {0}",
    "JSON raporunda döngüsel veri yapısı desteklenmiyor":
        "Cyclic data structures are not supported in the JSON report",
    "KOLON : {0} adet geometrik aday ({1} polyline/circle/line-loop + {2} modelspace HATCH + {3} blok) | açık->kapalı {4} | çakışık silinen {5} | geçersiz silinen {6} | çakışık blok (silinmedi) {7}":
        "COLUMN : {0} geometric candidates ({1} polyline/circle/line-loop + {2} modelspace HATCH + {3} block) | open->closed {4} | overlapping removed {5} | invalid removed {6} | overlapping block (not removed) {7}",
    "Kalibrasyon aralığı sonlu değil":
        "The calibration interval is not finite",
    "Kalibrasyon geçersiz veya çelişkili ({0}); analiz yapılmadı. Referansları gözden geçirip kalibrasyonu yeniden hesaplayın.":
        "The calibration is invalid or contradictory ({0}); no analysis was run. Review the references and recompute the calibration.",
    "Kalibrasyon katsayısı sonlu ve pozitif olmalıdır":
        "The calibration factor must be finite and positive",
    "Kalibrasyon referanslarının WCS noktaları seçili analiz bölgesinin dışında; başka plan/detay ölçeği bu bölgeye uygulanmadı. Bölge içinden yeniden kalibre edin.":
        "The WCS points of the calibration references lie outside the selected analysis region; the scale of another plan/detail was not applied to this region. Recalibrate from inside the region.",
    "Kalibrasyon sayısal olarak tutarlı olsa bile referansların tümü birden fazla bağımsız fiziksel kaynakla kullanıcı tarafından doğrulanmış olarak işaretlenmedi; fiziksel ön kontrol yapılmadı.":
        "Even if the calibration is numerically consistent, not all references were marked by the user as verified by more than one independent physical source; no physical prescreen was run.",
    "Kalibrasyon ölçeği 1 {0} = {1:.12g} ham birim; başlık birimi {2}, geometrik hipotez {3}. Kullanıcı kalibrasyonu açıkça seçildi; başlık birim/ölçek çelişkisi gizlenmedi.":
        "Calibration scale 1 {0} = {1:.12g} raw units; header unit {2}, geometric hypothesis {3}. The user calibration was selected explicitly; the header unit/scale conflict is not hidden.",
    "Kalibrasyon özeti kaynak referanslarıyla uyuşmuyor; yeniden hesaplayın.":
        "The calibration summary does not match the source references; recompute it.",
    "Kapalı L kesit, tekil plan etiketi ve aynı bölgedeki açık perde detay başlığıyla eşleşen yön/ayna bağımsız kesit ailesiyle uyuşuyor; fiziksel uygunluk ayrı değerlendirilir":
        "The closed L section matches a direction/mirror-independent section family that matches a unique plan label and an open wall detail title in the same region; physical compliance is assessed separately",
    "Kapalı dikdörtgenin doğrulanmış ham geometri oranı {0}; fiziksel eleman türü belirlenmedi":
        "The verified raw-geometry ratio of the closed rectangle is {0}; the physical member type was not determined",
    "Kapalı dikdörtgenin {0}; fiziksel eleman türü belirlenmedi":
        "Closed rectangle: {0}; the physical member type was not determined",
    "Kapalı ortogonal birleşik kesit geometrisi doğrulandı; COLUMN/PERDE fiziksel türü belirlenmedi":
        "A closed orthogonal composite section geometry was verified; the COLUMN/WALL physical type was not determined",
    "Kapalı, düz kenarlı, basit ortogonal sınır; değerler ham çizim birimindedir":
        "Closed, straight-edged, simple orthogonal boundary; values are in raw drawing units",
    "Kapalı, kompakt LINE döngüsünün içinde birden fazla olası aks etiketi bulundu.":
        "Several possible grid labels were found inside the closed, compact LINE loop.",
    "Kaynak KZ etiketinde kesit ölçüsü notu bulunmuyor.":
        "The source KZ label carries no section-dimension note.",
    "Kaynak LINE uçları kapalı, konveks ve karşılıklı kenarları eşleşen bir çevrim oluşturuyor; tek karakterli/numaralı yazı çevrimin içinde. Bu kayıt sembol çevrimidir, kiriş değildir.":
        "The source LINE ends form a closed, convex loop whose opposite edges match; a single-character/numbered text lies inside the loop. This record is a symbol loop, not a beam.",
    "Kaynak LINE çifti etiketli kapalı aks-balonu çevriminin parçası; kiriş adayı olarak sunulmadı.":
        "The source LINE pair is part of a labelled closed grid-bubble loop; it was not presented as a beam candidate.",
    "Kaynak LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin parçası; kiriş sınıflandırılmadı.":
        "The source LINE pair is part of a closed symbol loop carrying a repeated grid label; it was not classified as a beam.",
    "Kaynak aks blokları okunurken analiz iptal edildi":
        "Analysis cancelled while reading source grid blocks",
    "Kaynak aks bulunamadı; akslar kolon merkezlerinden tahmin edildi.":
        "No source grid lines found; grid lines were estimated from column centres.",
    'Kaynak aks bulunamadı; çizim mimari plan göründüğü için belirsiz adaylardan aks tahmin edilmedi.':
        'No source grid line was found; the drawing looks like an architectural plan, so no grid line was estimated from its uncertain candidates.',
    "Kaynak aks etiketi güvenilir biçimde eşleştirilemedi.":
        "The source grid label could not be matched reliably.",
    "Kaynak aks geometrisi bulunamadı; kolon merkezi referansları kaynak aks sayısına veya açıklık hesabına katılmadı.":
        "No source grid geometry found; column-centre references were not included in the source grid count or in the span calculation.",
    "Kaynak aks katmanındaki çizgi seçilen analiz bölgesinin dışında, fakat aynı plan için türetilen dar bağlam okuma alanında ve plan açıklığı boyunca uzanıyor. Geometri/etiket ilişkisi aday olarak saklandı; komşu planı dışlamak ve gerçek aksı doğrulamak için kaynak balon/etiket veya taşıyıcı hizası ayrıca incelenmeli.":
        "The line on the source grid layer lies outside the selected analysis region, but inside the narrow context reading area derived for the same plan and extends along the plan span. The geometry/label relation was stored as a candidate; to exclude a neighbouring plan and verify the actual grid line, the source bubble/label or the alignment of supporting members must be reviewed separately.",
    "Kaynak aks ve aks tahmini için kolon bulunamadı":
        "No column found for source grid lines and grid estimation",
    "Kaynak akslar okunurken analiz iptal edildi":
        "Analysis cancelled while reading source grid lines",
    "Kaynak geometri etikete göre doğrulanamadı.":
        "The source geometry could not be verified against the label.",
    "Kaynak geometrisinde sonlu olmayan koordinat var":
        "The source geometry contains a non-finite coordinate",
    "Perde rolüne seçilen katmanlardaki kapalı konturlar üzerindeki uç temasıdır; kolon rolü listesiyle aynı geometrik ölçüt kullanılır. Geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Açık çizgilerle çizilmiş perdelerin konturu yoktur ve aranmaz.":
        "End contacts on the closed outlines of the layers selected for the wall role; the same geometric criterion as the column-role list. A geometric observation; it does not verify a physical support or the adequacy of the structural system. Walls drawn as open lines have no outline and are not searched.",
    "Kaynak kapalı düşey kontur üzerindeki uç teması geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Bu liste yalnız kolon rolüne seçilen katmanlardaki konturları arar; perde rolündeki katmanlar aranmaz. Listede perde bulunmaması kiriş ucunun perdeye değmediği anlamına gelmez.":
        "The end contact on the closed vertical source contour is a geometric observation; it does not verify a physical support or the adequacy of the structural system. This list searches only the contours on the layers chosen for the column role; layers of the wall role are not searched. A wall missing from this list does not mean that the beam end does not touch a wall.",
    "Kaynak kesit ölçüleri tek bir standart mm/cm/m hipotezini desteklemiyor. Açık kullanıcı birimi yalnız analiz varsayımıdır; fiziksel ölçek doğrulanmadı.":
        "The source section dimensions do not support a single standard mm/cm/m hypothesis. The explicit user unit is only an analysis assumption; the physical scale was not verified.",
    "Kaynak sınır çizgileri aynı seçili katmanda değil.":
        "The source boundary lines are not on the same selected layer.",
    "Kaynak sınır çizgilerinin tamamı doğrudan modelspace geometrisi değil; INSERT bağlamı çözümlenemedi.":
        "Not all source boundary lines are direct modelspace geometry; the INSERT context could not be resolved.",
    "Kaynak sınırın düzlemsel WCS uçları doğrulanamadı.":
        "The planar WCS ends of the source boundary could not be verified.",
    "Kaynak çevrim içindeki tekrar eden aks etiketi beam etiketi olarak kullanılmadı.":
        "The repeated grid label inside the source loop was not used as a beam label.",
    "Kesit ölçüsü doğrulanamadı":
        "Section dimension could not be verified",
    "Kesit/detay bağlam yazısı var; plan üyeliği ve eleman tekrar ilişkisi doğrulanmadı":
        "Section/detail context text exists; plan membership and the element repetition relation were not verified",
    "Kiriş adayı kaynak handle ile güvenilir biçimde eşleştirilemedi.":
        "The beam candidate could not be matched reliably with a source handle.",
    "Kiriş adayı olarak sınıflandırılmadı.":
        "Not classified as a beam candidate.",
    "Kiriş analizi kullanıcı tarafından iptal edildi":
        "Beam analysis cancelled by the user",
    "Kiriş parçaları işlenirken analiz iptal edildi":
        "Analysis cancelled while processing beam segments",
    "Kiriş ucu kolon merkezine yakalandı (s_fark={0:.2f}, e_fark={1:.2f})":
        "Beam end snapped to the column centre (s_diff={0:.2f}, e_diff={1:.2f})",
    "Kiriş çakışma toleransı sonlu ve pozitif olmalıdır":
        "The beam overlap tolerance must be finite and positive",
    "Kolon etiketi '{0}' ({1}), kullanıcı onaylı etiket ölçeği":
        "Column label '{0}' ({1}), label scale confirmed by the user",
    "Kolon hizalanması ve ek geometrik kayıtlar aday konumunu destekler; yapı aksı olarak bağımsız doğrulanmadı.":
        "Column alignment and additional geometric records support the candidate position; it was not independently verified as a structural grid line.",
    "Kolon ile kiriş veya perde katmanları çakışıyor; blok içindeki bazı adaylar kiriş/perde motoruna aktarılmadı.":
        "The column layers overlap the beam or wall layers; some candidates inside blocks were not passed to the beam/wall engine.",
    "Kolon kısa kenar medyanı {0:.1f}, çizim cm değil (m/mm) olabilir.":
        "Median short side of the columns is {0:.1f}; the drawing may not be in cm (m/mm).",
    "Kolon merkezi mesafesi sınır geometrisi veya birleşim topolojisi değildir; fiziksel uç desteği doğrulanmadı.":
        "The column-centre distance is not boundary geometry or joint topology; physical end support was not verified.",
    "Kolon merkezi yakalama açık polyline sınırını sıfır uzunluğa indirecekti; kaynak WCS uçları analizde korundu.":
        "Snapping to the column centre would have reduced the open polyline boundary to zero length; the source WCS ends were kept in the analysis.",
    "Kolon merkezine analitik uç yakalama çizgiyi sıfır uzunluğa indiriyordu; ham XY uçları analizde korundu.":
        "Analytic end snapping to the column centre reduced the line to zero length; the raw XY ends were kept in the analysis.",
    "Kolon merkezlerinin koordinat grubu; kaynak yapı aksı doğrulaması değildir.":
        "Coordinate group of column centres; not a verification of a source structural grid line.",
    "Kolon ve perde sayıları geometri adaylarıdır, fiziksel eleman adedi değildir; tekil LINE perde sınırı kayıtları perde_sayisi alanına katılmaz":
        "Column and wall counts are geometric candidates, not physical member counts; single-LINE wall boundary records are not included in the perde_sayisi field",
    "Kolon ölçüsü güvenilir biçimde doğrulanamadı; minimum kesit kontrolü yapılamadı.":
        "The column dimension could not be verified reliably; the minimum-section check could not be made.",
    "Kolon ölçüsü {0} olduğundan minimum kesit kontrolü yapılamadı.{1}":
        "The column dimension is {0}, so the minimum-section check could not be made.{1}",
    "Kullanıcı kalibrasyonu: 1 {0} = {1:.12g} ham CAD birimi. {2} farklı WCS referans aralığı; aralıkların kaynakça bağımsızlığı ayrıca doğrulanmadı. Koordinatlar ve motor geometrileri ham WCS biriminde kalır.":
        "User calibration: 1 {0} = {1:.12g} raw CAD units. {2} distinct WCS reference spans; the source independence of the spans was not verified separately. Coordinates and engine geometries remain in raw WCS units.",
    "Kullanımdan kaldırıldı: katman adlandırması yönetmelik konusu değildir; eski raporların okunabilmesi için tutulur.":
        "Deprecated: layer naming is not a code requirement; kept so that older reports can be read.",
    "KİRİŞ : {0} adet aday | çift çizgiden eksen {1} | tek çizgi {2} | uç yakalanan {3} | çakışık silinen {4} | sıfır boy silinen {5} | kolon dışı uç {6}":
        "BEAM : {0} candidates | axis from line pair {1} | single line {2} | end snapped {3} | overlapping removed {4} | zero length removed {5} | end outside column {6}",
    "LINE uzunluğu ({0:.12g} ham birim) uç yakalama toleransından küçük/eşit; sıfır boy kabul edilmedi ve kaynak çizgi korundu.":
        "The LINE length ({0:.12g} raw units) is smaller than or equal to the end-snapping tolerance; zero length was not accepted and the source line was kept.",
    "MEASUREMENT başlığı farklı: DWG={0}, üretilen DXF={1}; fiziksel birim kararı değildir.":
        "The MEASUREMENT header differs: DWG={0}, generated DXF={1}; this is not a physical unit decision.",
    "Mekânsal bileşenler yalnız öneridir; kesişen/uzun geometri, yakın başlıksız çizimler ve blok içi üyelik insan veya açık bölge seçimi gerektirebilir.":
        "Spatial components are proposals only; intersecting/long geometry, nearby untitled drawings and membership inside blocks may require a human or an explicit region selection.",
    "Metin kapsamı birden fazla yakın balonla örtüştüğü için etiket ilişkisi belirsiz bırakıldı.":
        "The label relation was left uncertain because the text extent overlaps several nearby bubbles.",
    "Metin yönü tek başına kullanılmadı; ilişki için eksen içi konum veya ölçüyle desteklenen uç yakınlığı da doğrulanmadı.":
        "The text direction was not used alone; neither an in-axis position nor end proximity supported by a dimension was verified for the relation.",
    "Mevcut geometri tek başına çift sınır kanıtı sağlamadı.":
        "The existing geometry alone did not provide double-boundary evidence.",
    "Mevcut geometrik koşulları sağlayan etiket/geometri ilişkisi tekil değil; kaynak etiketi doğrulanmadı.":
        "The label/geometry relation meeting the current geometric conditions is not unique; the source label was not verified.",
    "Mevcut paralellik, genişlik ve örtüşme eşleştirmesi; fiziksel kiriş doğrulaması değildir.":
        "Current parallelism, width and overlap matching; not a physical beam verification.",
    "Modelspace TEXT; font konturu yaklaşık; INSERT/MTEXT/XCLIP ilişkileri çözümlenmedi.":
        "Modelspace TEXT; font outline approximate; INSERT/MTEXT/XCLIP relations not resolved.",
    "Modelspace dışındaki layout ve çizim yöneticisi metadata'sı kopyalanmaz":
        "Layouts outside modelspace and drawing-manager metadata are not copied",
    "Mükerrer/silinen çizgi geometrik çakışması tespit edildi.":
        "A duplicate/removed line geometric overlap was detected.",
    "Nesne analiz penceresini kesiyor; tam içerme politikası nedeniyle kaynak geometrisi analize kopyalanmadı.":
        "The entity crosses the analysis window; under the full-containment policy its source geometry was not copied into the analysis.",
    "Nested INSERT dönüşümü çözümlenemedi; kaynak nesne aday olarak dışlandı.":
        "The nested INSERT transform could not be resolved; the source entity was excluded as a candidate.",
    "No physical scale is inferred from this observation.":
        "No physical scale is inferred from this observation.",
    "Not değeri ile geometrik genişlik sayısal olarak aynı; bu tek başına fiziksel ölçüyü doğrulamaz.":
        "The note value and the geometric width are numerically equal; this alone does not verify the physical dimension.",
    "Ortak düşey katmandaki sınır açık, eğri, kendini kesen veya düzlemsel ortogonal olmayan geometri olarak çözülemedi":
        "The boundary on the shared vertical layer could not be resolved; it is open, curved, self-intersecting or not a planar orthogonal geometry",
    "Ortak katman INSERT geometrisi dönüştürülemedi: {0}":
        "The shared-layer INSERT geometry could not be transformed: {0}",
    "Ortak katman INSERT içindeki geometri güvenle dönüştürülemedi":
        "The geometry inside the shared-layer INSERT could not be transformed reliably",
    "Ortak katman geometrisi geçersiz INSERT ölçeği nedeniyle değerlendirilmedi":
        "The shared-layer geometry was not assessed because of an invalid INSERT scale",
    "Ortak katman iç içe INSERT geometrisi değerlendirilmedi":
        "The shared-layer nested INSERT geometry was not assessed",
    "PAFTA_ACADSHARP_READER dosyası bulunamadı: {0}":
        "PAFTA_ACADSHARP_READER file not found: {0}",
    "PERDE : {0} kapalı/outline geometri adayı | eksen {1}":
        "WALL : {0} closed/outline geometry candidates | axis {1}",
    "Paftanın başlıkları bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'). Bölge seçilmeden bulunan eleman sayıları detay ve tablo çizimlerini de içerebilir.":
        "The sheet titles indicate a detail/schedule/setting-out sheet rather than a floor formwork plan (e.g. '{0}'). Without a selected region the element counts may also include detail and schedule drawings.",
    "Paylaşılan belgede çizim kapsamı belirlenemedi; analiz durduruldu":
        "The drawing scope could not be determined in the shared document; analysis stopped",
    "Per-type modelspace and aggregate block-definition inventories are compared. A lower count for recognized geometric types blocks conversion. Aggregate counts do not prove per-block identity, coordinate, topology, INSERT-transform, or full DWG/DXF equivalence.":
        "Per-type modelspace and aggregate block-definition inventories are compared. A lower count for recognized geometric types blocks conversion. Aggregate counts do not prove per-block identity, coordinate, topology, INSERT-transform, or full DWG/DXF equivalence.",
    "Perde adayı en/boy oranı (uzun/kalınlık={0:.2f} < {1:.1f}) sınırının altında; eleman türü ek kanıtla belirlenmeli":
        "The aspect ratio of the wall candidate is below the limit (long/thickness={0:.2f} < {1:.1f}); the member type must be determined from further evidence",
    "Perde geometrisi kesin doğrulanamadı":
        "The wall geometry could not be verified definitely",
    "Perde kalınlığı fiziksel eşiğe göre karşılaştırılmadı; ölçek çelişkili veya bağımsız fiziksel doğrulama için yetersiz.":
        "The wall thickness was not compared with the physical threshold; the scale is contradictory or insufficient for an independent physical verification.",
    "Plan bağlamı için analiz bölgesi belirtilmedi; kaynak etiket eşlemesi belirsiz bırakıldı.":
        "No analysis region was given for the plan context; the source label matching was left uncertain.",
    "Plan başlığı veya iki yapısal etiket ailesi yalnız öneri düzeyinde plan kanıtı sağlıyor":
        "A plan title or two structural label families provide plan evidence at proposal level only",
    "Plan başlığı/taşıyıcı etiket aileleri ile kesit/detay başlığı aynı mekânsal bileşende; otomatik üyelik güvenli değil":
        "Plan title/structural label families and a section/detail title lie in the same spatial component; automatic membership is not safe",
    "Plan geometrisi bir taşıyıcı blok (INSERT) içinde; tüm pafta bölge analizindeki kuralla düzleştirilerek analiz edildi. Ölçü (DIMENSION) gibi desteklenmeyen türler eleman motorlarına aktarılmadı, aks ve etiket okuması kaynak paftadan yapıldı.":
        "The plan geometry lies inside a carrier block (INSERT); it was flattened and analysed with the same rule as the whole-sheet region analysis. Unsupported types such as dimensions (DIMENSION) were not passed to the element engines; grid lines and labels were read from the source sheet.",
    "Plan kesit geometrisi, aynı çizimde birden fazla açık kolon/perde detay başlığında tekrarlanan tekil kesit sınıfıyla uyuşuyor; bu pafta içi sınıf kanıtıdır, fiziksel birim veya yönetmelik değerlendirmesi değildir":
        "The plan section geometry matches a unique section class repeated in more than one explicit column/wall detail title of the same drawing; this is class evidence within the sheet, not an assessment of the physical unit or the code",
    "Poligonun kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "It could not be verified that the polygon is a beam; it was kept as a candidate.",
    "Polyline kapalı, düz kenarlı dikdörtgen olarak doğrulanamadı; kiriş adayı üretilmedi.":
        "The polyline could not be verified as a closed, straight-edged rectangle; no beam candidate was produced.",
    "Referans kaynağı boş olamaz":
        "The reference source cannot be empty",
    "Seçili WCS bölgesinde farklı DIMLFAC bağlamları var. Bu değerler fiziksel ölçeği kanıtlamaz; çizim planı ve detay bölgeleri ayrılmadan fiziksel ön kontrol güvenli sayılamaz.":
        "Different DIMLFAC contexts exist in the selected WCS region. These values do not prove the physical scale; the physical prescreen cannot be considered safe until the plan and detail areas are separated.",
    "Seçili aks LINE koordinatları sonlu değil; geometri dışlandı.":
        "The coordinates of the selected grid LINE are not finite; the geometry was excluded.",
    "Seçili aks katmanındaki çizgi dışı geometri aks olarak yorumlanmadı.":
        "Non-line geometry on the selected grid layer was not interpreted as a grid line.",
    "Seçili analiz bağlamında tekil kaynak KZ etiketi eşleşmesi doğrulanamadı; INSERT içi metinler eşleştirilmedi.":
        "No unique source KZ label match could be verified in the selected analysis context; texts inside INSERTs were not matched.",
    'Seçili analiz bağlamında yön, ortak sınır aralığı ve kesit şeridi koşullarını sağlayan tekil kiriş etiketi bulunamadı.':
        'No unique beam label meets the direction, common boundary interval and section strip conditions in the selected analysis context.',
    "Kaynak INSERT zincirinden WCS'ye taşınan etikette yön, katman ve tekil eşleşme koşulları sağlandı; ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        'The label transformed from its source INSERT chain to WCS meets the direction, layer and unique association conditions; the scale and physical beam remain unverified.',
    "Seçili analiz bölgesinde kesit/detay/merdiven/donatı bağlamı başlığı bulundu. Bu geometri otomatik olarak ana plan elemanı veya aynı kalibrasyon alanı sayılmadı; başlık ve WCS bağlamını inceleyip plan ile detayları ayrı analiz edin.":
        "A section/detail/stair/reinforcement context title was found in the selected analysis region. This geometry was not automatically considered a main plan element or the same calibration area; review the title and the WCS context, and analyse the plan and the details separately.",
    "Seçili düşey eleman katmanında LINE uçlarından basit, kapalı ve kendini kesmeyen kontur kuruldu; ortogonal olmayan geometri için fiziksel kesit veya eleman türü çıkarılmadı":
        "A simple, closed, non-self-intersecting contour was built from LINE ends on the selected vertical-member layer; no physical section or member type was derived for non-orthogonal geometry",
    "Seçili düşey eleman katmanında LINE uçlarından topolojik olarak kapalı, düzlemsel ve basit bileşik kontur kuruldu; fiziksel eleman türü ayrıca doğrulanmadı":
        "A topologically closed, planar and simple composite contour was built from LINE ends on the selected vertical-member layer; the physical member type was not verified separately",
    "Seçili katman ve bölgede KZ etiketleri var, ancak hiçbir ilişki doğrulanmadı.":
        "KZ labels exist on the selected layer and region, but no relation was verified.",
    "Seçili katmandaki HATCH tek, kapalı, düzlemsel ve doğrulanmış dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "The HATCH on the selected layer could not be resolved as a single closed, planar, verified rectangular boundary; no column candidate was produced.",
    "Seçili katmandaki eski POLYLINE kapalı, düz kenarlı ve doğrulanmış dikdörtgen 2D kesit olarak çözülemedi.":
        "The legacy POLYLINE on the selected layer could not be resolved as a closed, straight-edged, verified rectangular 2D section.",
    "Seçili katmandaki eğik LINE aks olarak sınıflandırılmadı.":
        "An inclined LINE on the selected layer was not classified as a grid line.",
    "Seçili kaynak katman ve analiz bölgesinde doğrudan modelspace KZ etiketi bulunamadı.":
        "No direct modelspace KZ label was found on the selected source layer and analysis region.",
    "Seçili kiriş katmanında blok içi kaynak geometri bulundu; bu çağrı yolunda blok dönüşüm zinciri kiriş eşleştirmesine aktarılmadı.":
        "Source geometry inside blocks was found on the selected beam layer; in this call path the block transform chain was not passed to the beam matching.",
    "Seçili kiriş katmanındaki HATCH sınırı otomatik olarak kiriş kabul edilmedi; çevrim, boşluk ve sınır ilişkisinin insan incelemesi gerekir.":
        "The HATCH boundary on the selected beam layer was not automatically accepted as a beam; the loop, void and boundary relations require human review.",
    "Seçili kiriş katmanındaki açık polyline iki noktalı, düzlemsel ve düz bir sınır olarak çözülemedi; kaynak geometri korundu.":
        "The open polyline on the selected beam layer could not be resolved as a two-point, planar, straight boundary; the source geometry was kept.",
    "Seçili kolon katmanında doğrulanmış kesit; yapı türü adaydır":
        "Verified section on the selected column layer; the structural type is a candidate",
    "Seçili kolon katmanında iç içe INSERT geometrisi bulundu; dönüşüm zinciri bu analiz yolunda çözümlenmedi.":
        "Nested INSERT geometry was found on the selected column layer; the transform chain was not resolved in this analysis path.",
    "Seçili perde katmanındaki {0} nesnesi motor tarafından desteklenmiyor":
        "The {0} entity on the selected wall layer is not supported by the engine",
    "Seçili planın dışında kalan kaynak aks geometrisi bağlamsal inceleme adayı olarak korundu; kaynak aks sayısına eklenmedi.":
        "Source grid geometry outside the selected plan was kept as a contextual review candidate; it was not added to the source grid count.",
    "Sonlu olmayan koordinat içeren LINE kiriş analizi dışında bırakıldı.":
        "A LINE with a non-finite coordinate was excluded from the beam analysis.",
    "Sonlu olmayan koordinat içeren polyline kolon analizi dışında bırakıldı.":
        "A polyline with a non-finite coordinate was excluded from the column analysis.",
    "Sonlu olmayan yarıçaplı dairesel kolon geometrisi analiz dışında bırakıldı.":
        "Circular column geometry with a non-finite radius was excluded from the analysis.",
    "Sıfır veya geçersiz ölçekli INSERT perde geometrisine dönüştürülmedi":
        "An INSERT with a zero or invalid scale was not converted into wall geometry",
    "Sıfır/negatif yarıçaplı dairesel kolon elendi (r={0})":
        "Circular column with zero/negative radius removed (r={0})",
    "Sıfıra yakın uzunluktaki aks katmanı LINE nesnesi dışlandı.":
        "A grid-layer LINE of near-zero length was excluded.",
    "Sınır doğrulanmadı; perde türü belirlenmedi":
        "Boundary not verified; wall type not determined",
    "Sınır doğrulanmış dikdörtgen değil":
        "The boundary is not a verified rectangle",
    "Taşıyıcı blok düzleştirilerek analiz edildi; çıktı kaynak dosyanın blok yapısını korumaz. Kaynak dosyadan farklı bir çıktı yolu verin.":
        "The carrier block was analysed flattened; the output does not keep the block structure of the source file. Give an output path different from the source file.",
    "Tek etiketli balona bağlı; aynı kaynak bağlamında başka aks çizgisiyle devam/kesişim kanıtı yok.":
        "Attached to a single labelled bubble; no evidence of continuation/intersection with another grid line in the same source context.",
    "Tek etiketli balonla sınırlı çizgi parçası tam kaynak aks sayılmadı; belirsiz geometri adayı olarak korundu.":
        "A line segment bounded by a single labelled bubble was not counted as a complete source grid line; it was kept as an uncertain geometry candidate.",
    "Tek kolon merkezi ve ek geometrik/kaynak kanıtı yok; düşük kanıtlı referanstır.":
        "A single column centre and no further geometric/source evidence; this is a low-evidence reference.",
    "Tek çizgi perde sınır kalınlığını doğrulamıyor":
        "A single line does not verify the wall boundary thickness",
    "Tek çizginin kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "It could not be verified that the single line is a beam; it was kept as a candidate.",
    "Tekil K etiketi gövdesi ve aynı koridorda ölçülen sınır aralığıyla uyumlu ayrı kesit notu bulundu; kaynak çizgi ve metin ilişkisi inceleme adayıdır, fiziksel kiriş doğrulanmadı.":
        "A separate section note was found, consistent with the body of a unique K label and the boundary spacing measured in the same corridor; the source line and text relation is a review candidate, the physical beam was not verified.",
    "Tekil LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin kenarlarıdır; kiriş sınıflandırılmadı.":
        "The unique LINE pair forms the edges of a closed symbol loop carrying a repeated grid label; it was not classified as a beam.",
    "Tekil kaynak KZ etiketi ilişkisi kurulmadığı için kesit notu geometrik genişlikle karşılaştırılmadı.":
        "Since no unique source KZ label relation was established, the section note was not compared with the geometric width.",
    "Tekrarlanan açık kaynak çizim topolojisi nedeniyle aday kesin geometrik kiriş olarak sunulmadı; geometri ve handlelar korundu.":
        "Because of a repeated open source drawing topology, the candidate was not presented as a definite geometric beam; the geometry and handles were kept.",
    "Tekrarlanan paralel çizgi konumlarının bir ucu ortak tabana, diğer uçları yaklaşık doğrusal değişen sınıra oturuyor. Bu, eğik taşıyıcı sınırında farklı boyda nervür/ikincil çizgi örüntüsünü destekler; tek başına nervür veya fiziksel sınıf kanıtı değildir.":
        "One end of the repeated parallel line positions rests on a common base and the other ends on an approximately linearly varying boundary. This supports a rib/secondary-line pattern of varying length at an inclined supporting boundary; on its own it is not evidence of a rib or a physical class.",
    "Tüm dosyadaki geometrik adaylar; kat/plan ayrımı yapılmadı":
        "Geometric candidates in the whole file; no storey/plan separation was made",
    "Tüm kayıtlar KalibrasyonReferansi olmalıdır":
        "All records must be KalibrasyonReferansi",
    "UYARI: seçilen birim {0}, DXF başlığı {1}; birim doğrulanmadı":
        "WARNING: selected unit {0}, DXF header {1}; unit not verified",
    "Uzun dikdörtgen ve kiriş bağlantısı var; tekil kaynak eleman etiketi bulunmadığından kolon/perde türü açık kaldı":
        "Elongated rectangle with a beam connection; since no unique source element label exists, the column/wall type was left open",
    "Uzun kesit: kolon/perde türü için ek kanıt gerekli":
        "Elongated section: further evidence needed for the column/wall type",
    "Uçları uzak ({0:.2f} > {1}) açık kolon polyline'ı kapatılmadı":
        "Open column polyline with distant ends ({0:.2f} > {1}) was not closed",
    "Uçları yakın ({0:.2f} <= {1}) açık kolon polyline'ı kapatıldı":
        "Open column polyline with near ends ({0:.2f} <= {1}) was closed",
    "WCS başlangıç ve bitiş koordinatları aynı olan sıfır boylu LINE elendi.":
        "Zero-length LINE with identical WCS start and end coordinates removed.",
    "WCS koordinatı":
        "WCS coordinate",
    "WCS noktaları aynı boyutta olmalıdır":
        "WCS points must have the same dimension",
    "WCS noktası 2 veya 3 koordinat içermelidir":
        "A WCS point must contain 2 or 3 coordinates",
    "XCLIP içeren INSERT aks geometrisi güvenle çözümlenemedi.":
        "INSERT grid geometry with XCLIP could not be resolved reliably.",
    "XCLIP içeren INSERT bölgede çözülmez; iç içe INSERT en fazla 16 seviye açılır":
        "An INSERT with XCLIP is not resolved in the region; nested INSERTs are expanded up to 16 levels",
    "XCLIP içeren INSERT perde analizi dışında bırakıldı":
        "An INSERT with XCLIP was excluded from the wall analysis",
    "XCLIP içeren ortak katman INSERT geometrisi değerlendirilmedi":
        "Shared-layer INSERT geometry with XCLIP was not assessed",
    "XCLIP sınırı çözümlenemediği için INSERT içindeki aks geometrisi okunmadı.":
        "The grid geometry inside the INSERT was not read because the XCLIP boundary could not be resolved.",
    "XDATA ve özel nesne dictionary ilişkilerinin tamamı garanti edilmez":
        "Not all XDATA and custom object dictionary relations are guaranteed",
    "XY plan izdüşümü sıfır olan fakat WCS uçları farklı LINE kiriş ekseni olarak işlenmedi; kaynak nesne korundu.":
        "A LINE with zero XY plan projection but different WCS ends was not processed as a beam axis; the source entity was kept.",
    "Yakın etiket/ölçü notunun özgün kaynak handle ilişkisi doğrulanamadı.":
        "The original source handle relation of the nearby label/dimension note could not be verified.",
    "Yakın ölçü notu ile doğrulanmış geometri çelişiyor; ilişki doğrulanmadı":
        "The nearby dimension note conflicts with the verified geometry; the relation was not verified",
    "Yalnız ONERI durumundaki etiket ölçeği kalibrasyona çevrilebilir":
        "Only a label scale in ONERI state can be converted into a calibration",
    "Yalnız inceleme metriği; etiket eşleşmesi veya fiziksel kiriş kanıtı değildir.":
        "Review metric only; not a label match or physical beam evidence.",
    "Yalnız kayan nokta yuvarlaması: 8 koordinat ULP'si belirsizlik aralığının alt fiziksel mesafesine bölünür ve 8 katsayı ULP'si eklenir; çizim veya mühendislik toleransı değildir.":
        "Floating-point rounding only: 8 coordinate ULPs are divided by the lower physical distance of the uncertainty interval and 8 coefficient ULPs are added; this is not a drawing or engineering tolerance.",
    "Yalnız kayan-nokta sayısal gürültüsü seviyesindeki koordinatlar gruplandı; CAD yakınlık eşiği kullanılmadı.":
        "Only coordinates at the level of floating-point numerical noise were grouped; no CAD proximity threshold was used.",
    "Yalnızca {0} geometrik örnek var (en az {1} bağımsız kaynak ve bir doğrulanmış dikdörtgen gerekli)":
        "Only {0} geometric samples (at least {1} independent sources and one verified rectangle are required)",
    "Yerel HATIL kesit notu ve paralel sınır genişliği uyumlu; geometrik kayıt hatıl bağlamı adayıdır, normal kat kirişi veya fiziksel eleman doğrulanmadı.":
        "The local HATIL section note and the parallel boundary width agree; the geometric record is a tie-beam (hatıl) context candidate, a regular floor beam or a physical member was not verified.",
    "Yerel plan etiketi geometriyle ilişkilendirildi; kaynak detay başlığı kesin yapı türü vermiyor.":
        "The local plan label was associated with the geometry; the source detail title does not give a definite structural type.",
    "Yerel plan etiketi, aynı kodu taşıyan perde detay başlığıyla eşleşti; bu pafta içi sınıflandırma kanıtıdır, fiziksel doğrulama veya yönetmelik sonucu değildir.":
        "The local plan label matched a wall detail title carrying the same code; this is classification evidence within the sheet, not a physical verification or a code result.",
    "aks tahmini : {0} adet kolon merkezinden türetildi; kaynak aks değildir ve doğrulanmamıştır":
        "grid estimate : derived from {0} column centres; not a source grid line and not verified",
    "analiz bölgesi : {0} | politika: {1}":
        "analysis region : {0} | policy: {1}",
    "aynalanmış (negatif ölçekli) yerleşim":
        "mirrored (negative-scale) placements",
    "birim : {0} | başlık $INSUNITS={1} ({2}) | karar kaynağı: {3} | durum: {4}":
        "unit : {0} | header $INSUNITS={1} ({2}) | decision source: {3} | status: {4}",
    "blockDefinitionCount is missing or invalid":
        "blockDefinitionCount is missing or invalid",
    "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez":
        "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez",
    "doğrulanmış dikdörtgen veya daire çapı örneği yok":
        "no verified rectangle or circle diameter sample",
    "aynı katmanlarda başka CAD gösterimiyle (eski POLYLINE, tarama veya dört çizgi) çizilmiş doğrulanmış kesitler {0} birimini destekliyor, polyline/daire kanıtı ise {1}; otomatik seçim yapılmadı":
        'verified sections drawn in another CAD form on the same layers (legacy POLYLINE, hatch or four lines) support the {0} unit, while the polyline/circle evidence says {1}; no automatic choice was made',
    "doğrulanmış geometrik ölçüler farklı birim aralıklarına düşüyor; otomatik seçim yapılmadı":
        "verified geometric dimensions fall into different unit ranges; no automatic selection was made",
    "doğrulanmış geometrik ölçüler güvenilir aralığa uymuyor (medyan {0:.2f})":
        "verified geometric dimensions do not fit a reliable range (median {0:.2f})",
    "dwg_okuyucu yalnızca .dwg girdisi için kullanılabilir":
        "dwg_okuyucu can only be used for .dwg input",
    "düşey eleman adayları : {0} (kesin yapı türü değildir)":
        "vertical member candidates : {0} (not a definite structural type)",
    "dışlanan nesneler : {0} | nedenler: {1}":
        "excluded entities : {0} | reasons: {1}",
    "en az 6":
        "at least 6",
    "entityCount is missing or invalid":
        "entityCount is missing or invalid",
    "fiziksel ön kontrol: {0}":
        "physical prescreen: {0}",
    "geometri ve WCS koordinatları: ham CAD birimi":
        "geometry and WCS coordinates: raw CAD units",
    "geometrik eşleştirme ölçek uyarısı: {0}":
        "geometric matching scale warning: {0}",
    "geometrik ve belirsiz aday toplamı":
        "total of geometric and uncertain candidates",
    "geometrik ölçüler tutarlı bir birim aralığını desteklemiyor; otomatik seçim yapılmadı":
        "geometric dimensions do not support a consistent unit range; no automatic selection was made",
    "giriş : {0}":
        "input : {0}",
    "kalibrasyon_sonucu KalibrasyonSonucu olmalıdır":
        "kalibrasyon_sonucu must be a KalibrasyonSonucu",
    "katman adı geometri nesnesi varlığını kanıtlamaz":
        "a layer name does not prove that geometry entities exist",
    "kaynak aks geometrisi inceleme adayı: {0}; aks sayısına dahil değildir":
        "source grid geometry review candidate: {0}; not included in the grid count",
    "kaynak akslar: {0} LINE kaynak gözlemi | {1} benzersiz koordinat doğrultusu ({2} düşey, {3} yatay)":
        "source grid lines: {0} LINE source observations | {1} unique coordinate directions ({2} vertical, {3} horizontal)",
    "kaynak_belge yalnızca analiz bölgesi veya tek plan beyanıyla kullanılabilir":
        "kaynak_belge can only be used with an analysis region or a single-plan declaration",
    "kiriş adayları : {0} geometrik eşleşme | {1} belirsiz":
        "beam candidates : {0} geometric matches | {1} uncertain",
    "kiriş kanıtları: geometrik çift={0} | kaynak KZ eşleşmesi={1} | etiket belirsiz={2} | uç desteği belirsiz={3} | fiziksel kiriş doğrulandı={4}":
        "beam evidence: geometric pair={0} | source KZ match={1} | label uncertain={2} | end support uncertain={3} | physical beam verified={4}",
    "missing block or invalid scale":
        "missing block or invalid scale",
    "modelspaceTypeCounts does not reconcile with entityCount":
        "modelspaceTypeCounts does not reconcile with entityCount",
    "motor aday sayaçları: kolon={0} | perde={1} (bağımsız motor sonuçları; tekil eleman sayısı değildir)":
        "engine candidate counters: column={0} | wall={1} (independent engine results; not a unique member count)",
    "not: kiris_sayisi ve guvenilir_kiris_sayisi fiziksel kiriş adedi değildir.":
        "note: kiris_sayisi and guvenilir_kiris_sayisi are not physical beam counts.",
    "olcek_modeli bir OlcekModeli olmalıdır":
        "olcek_modeli must be an OlcekModeli",
    "ortak katman bileşik kesit inceleme adayları: {0} (geometrik şekil kaydı; fiziksel perde türü doğrulanmadı)":
        "shared-layer composite section review candidates: {0} (geometric shape record; physical wall type not verified)",
    "perde sınırı olarak incelenen tekil LINE kaydı: {0} (fiziksel perde sayısına dahil edilmedi; tek/çift sınır çizgileri belirsizdir)":
        "single LINE record reviewed as a wall boundary: {0} (not included in the physical wall count; single/double boundary lines are uncertain)",
    "reader protocolVersion={0!r}; required version is 1":
        "reader protocolVersion={0!r}; required version is 1",
    "source modelspace/block entity type inventories are missing":
        "source modelspace/block entity type inventories are missing",
    "sınır sonlu değil":
        "boundary not finite",
    "sınır yok":
        "no boundary",
    "tekil dikey geometri: {0} aday (kesin yapı elemanı adedi değildir)":
        "unique vertical geometry: {0} candidates (not a definite structural member count)",
    "yan süreç rapor üretmedi":
        "the sidecar produced no report",
    "yeterli geometri {0} birimini destekliyor; başlıkla çelişki otomatik çözülemedi":
        "sufficient geometry supports the unit {0}; the conflict with the header could not be resolved automatically",
    "yönetmelik profili : {0} (deneysel; Avrupa paftasıyla doğrulanmadı)":
        "design code profile : {0} (experimental; not validated on a European sheet)",
    "{0} adet kolonsuz aks kesişimi tespit edildi":
        "{0} grid intersections without a column were detected",
    "{0} adı {1} bağlamına işaret ediyor; otomatik geometri katmanı seçilmedi.":
        "The name {0} points to the {1} context; no geometry layer was selected automatically.",
    "{0} birden fazla kategoriyle eşleşiyor: {1}":
        "{0} matches more than one category: {1}",
    "{0} bloğunda sıfır ölçek bulundu, hayalet kolon oluşturulmadı":
        "Zero scale found in block {0}; no phantom column was created",
    "{0} bloğunda sıfır ölçek bulundu.":
        "Zero scale found in block {0}.",
    "{0} bloğunda {1} {2}; geometri dönüşümle doğru okunur.":
        "Block {0}: {1} {2}; the geometry is read correctly through the transform.",
    "{0} bloğunda çakışık geometri tespit edildi":
        "Overlapping geometry detected in block {0}",
    "{0} contains invalid entity counts":
        "{0} contains invalid entity counts",
    "{0} kategorisinde tanınan katman yok.":
        "No recognised layer in category {0}.",
    "{0} katman otomatik tanınamadı.":
        "{0} layers could not be recognised automatically.",
    "{0} katmanında yalnız metin/ölçülendirme nesneleri var; otomatik geometri katmanı seçilmedi.":
        "Layer {0} contains only text/dimension entities; no geometry layer was selected automatically.",
    "{0} kiriş ucu kolon merkezine bağlanmadı":
        "{0} beam ends were not connected to a column centre",
    "{0} kirişle ilişkili olabilir; katman adı tek başına otomatik seçim için yeterli değil.":
        "{0} may be related to beams; the layer name alone is not sufficient for an automatic selection.",
    "{0} sonlu sayı olmalıdır":
        "{0} must be a finite number",
    "Çakışık dairesel kolon elendi":
        "Overlapping circular column removed",
    "Çakışık kiriş çizgisi elendi":
        "Overlapping beam line removed",
    "Çakışık kolon polyline'ı elendi":
        "Overlapping column polyline removed",
    "Çizim birimi güvenilir biçimde belirlenemedi: {0}{1}. Analiz yapılmadı. DXF $INSUNITS başlığını doğrulayın veya birimi açıkça seçin (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).":
        "The drawing unit could not be determined reliably: {0}{1}. No analysis was run. Check the DXF $INSUNITS header or select the unit explicitly (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).",
    "Çizim içi kesit ölçüleri: kullanıcı doğrulamalı proje ölçeği; bağımsız fiziksel doğrulama ve {0} uygunluk sonucu değildir.":
        "Drawing-internal section dimensions: project scale verified by the user; not an independent physical verification or a {0} compliance result.",
    "Ölçek dönüşümü temsil edilebilir aralığın dışında":
        "The scale conversion is outside the representable range",
    "Ölçek katsayısı analiz aralığında temsil edilebilir olmalıdır":
        "The scale factor must be representable in the analysis range",
    "Ölçek katsayısı analiz eşiklerinde temsil edilebilir olmalıdır":
        "The scale factor must be representable at the analysis thresholds",
    "Ölçek katsayısı sonlu ve pozitif olmalıdır":
        "The scale factor must be finite and positive",
    "Ölçek çelişkisi saptanmadı; boyut bulguları koşullu ön taramadır, fiziksel eleman sınıfı veya yönetmelik uygunluğu doğrulamaz.":
        "No scale conflict detected; dimension findings are a conditional prescreen and do not verify the physical member class or code compliance.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Prescreen: the verified circular boundary diameter ({0:.1f} {1}) is below the value {2:.1f} {3} given in EN 1998-1:2004 5.5.1.2.2 for primary seismic columns of ductility class DCH. The physical member class, the ductility class and the applicability of the clause could not be determined from this sheet; this is not a finding of code non-compliance.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Prescreen: the verified circular boundary diameter ({0:.1f} {1}) is below the value {2:.1f} {3} given in TBDY 2018 7.3.1.1 (Turkish Building Earthquake Code) for columns of high ductility level. The physical member class, the ductility level and the applicability of the clause could not be determined from this sheet; this is not a finding of code non-compliance.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Prescreen: the short side of the verified rectangular boundary ({0:.1f} {1}) is below the value {2:.1f} {3} given in EN 1998-1:2004 5.5.1.2.2 for primary seismic columns of ductility class DCH. The physical member class, the ductility class and the applicability of the clause could not be determined from this sheet; this is not a finding of code non-compliance.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Prescreen: the short side of the verified rectangular boundary ({0:.1f} {1}) is below the value {2:.1f} {3} given in TBDY 2018 7.3.1.1 (Turkish Building Earthquake Code) for columns of high ductility level. The physical member class, the ductility level and the applicability of the clause could not be determined from this sheet; this is not a finding of code non-compliance.",
    "Özel ölçek tek fiziksel referansa dayanıyor; bağımsız ikinci referansla tutarlılık kontrolü yok.":
        "The custom scale relies on a single physical reference; there is no consistency check with an independent second reference.",
    "çıkış : {0}":
        "output : {0}",
    "ölçülen oran 6.0 ±0.001: tam 6 kabul edildi (TBDY 2018 7.6.1.2 \"en az altı\")":
        "measured ratio 6.0 ±0.001: taken as exactly 6 (TBDY 2018 7.6.1.2, Turkish Building Earthquake Code: \"at least six\")",
    "özel ölçek: 1 {0} = {1:.12g} ham CAD birimi | durum: {2} | referans: {3} (farklı WCS aralığı: {4}; kaynakların bağımsızlığı doğrulanmadı)":
        "custom scale: 1 {0} = {1:.12g} raw CAD units | status: {2} | references: {3} (distinct WCS spans: {4}; source independence not verified)",
    "İki kaynak sınır çizgisinin ortak boyuna aralığı ve genişliği doğrulanamadı.":
        "The common longitudinal range and the width of the two source boundary lines could not be verified.",
    "İsteğe bağlı ACadSharp yan süreci bulunamadı. Araç paketini derleyin veya PAFTA_ACADSHARP_READER ile çalıştırılabilir dosya/DLL yolunu belirtin.":
        "The optional ACadSharp sidecar was not found. Build the tool package or give the executable/DLL path with PAFTA_ACADSHARP_READER.",
    "İç içe INSERT geometrisi perde analizine katılmadı":
        "Nested INSERT geometry was not included in the wall analysis",
    "İç içe INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; geometri dışlandı.":
        "The relation of the nested INSERT to the analysis region could not be computed; the geometry was excluded.",
    "… {0} ek okuyucu bildirimi":
        "… {0} further reader notices",
    "kolon katmanlarında yalnız dört ayrı çizgiden oluşan {0} dikdörtgen var (polyline, daire veya tarama yok); kısa kenar medyanı {1:g} çizim birimi: mm ise {2:g} cm, cm ise {3:g} cm, m ise {4:g} cm. Çizgi dikdörtgenleri birimi tek başına belirlemez; kolonlar sembol olarak çizilmiş de olabilir":
        "the column layers hold only {0} rectangles made of four separate lines (no polyline, circle or hatch); median short side {1:g} drawing units: {2:g} cm if mm, {3:g} cm if cm, {4:g} cm if m. Line rectangles alone do not determine the unit; the columns may also be drawn as symbols",
    " (hepsi aynı ölçüde)":
        " (all of the same size)",
    "Aynı katmandaki dikdörtgen kolonların kısa kenar medyanının dörtte birinden küçük {0} daire kolon sayılmadı (işaret noktası veya donatı çizimi gibi); kaynak nesneler korundu.":
        "{0} circles smaller than a quarter of the median short side of the rectangular columns on the same layer were not counted as columns (drawn like marker dots or bars); the source objects were kept.",
    " Seçili bölgede yeterli kolon etiketi yok; ölçek paftanın tamamındaki kolon etiketlerinden okundu, bölgedeki kolonlar aynı ölçeği doğruluyor.":
        " The selected region has too few column labels; the scale was read from the column labels of the whole sheet and the columns in the region confirm it.",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; en/boy oranı {1}; yalnız geometrik aday":
        "Equal-length open parallel line pair on the wall layer; an element label ({0}) with matching spacing in the strip; aspect ratio {1}; geometric candidate only",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; oran geometrik perde adaylığı için {1}":
        "Equal-length open parallel line pair on the wall layer; an element label ({0}) with matching spacing in the strip; ratio for a geometric wall candidate {1}",
    "Perde katmanı perde etiketlerinden seçildi: {0} ({1}/{2} etiket, etiketin iki ölçüsü çizgi çiftiyle eşleşti)":
        "Wall layer chosen from the wall labels: {0} ({1}/{2} labels; both label sizes matched a line pair)",
    "TBDY":
        "TBDY (Turkish Building Earthquake Code)",
    "EN 1998-1":
        "EN 1998-1 (Eurocode 8)",
    'Birim geometriden otomatik {0} seçildi, ancak kolon yazıları başka bir ölçek gösteriyor: {1} ({2} eşleşme). Ölçüler yazılı kesitlerle uyuşmuyor olabilir; bildiğiniz bir ölçüyle doğrulayın.':
        'The unit was chosen automatically from geometry as {0}, but the column labels indicate a different scale: {1} ({2} matches). Sizes may not agree with the written sections; check against a dimension you know.',
    'Kolon yazıları paftada birden çok çizim ölçeği gösteriyor. Birim geometriden otomatik {0} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.':
        'The column labels show more than one drawing scale on this sheet. The unit was chosen automatically from geometry as {0}; parts drawn at another scale are measured wrongly. Select a single plan as the analysis region.',
    'Aday, bütün başlıkları kesit ya da görünüş adı olan bir çizimin içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'The candidate lies inside a drawing whose every title names a section or an elevation; it was not confirmed as a floor plan beam. Source geometry was not removed.',
    'Aday, kot işaretleri yükseklikleriyle orantılı duran bir düşey görünüşün (kesit ya da cephe) içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'The candidate lies inside a vertical view (section or elevation) whose level marks stand at heights proportional to their values; it was not confirmed as a floor plan beam. Source geometry was not removed.',
    '{0} nesnenin uzunluğu sıfır ya da sonlu olmayan ekstrüzyon vektörü (0, 0, 1) kabul edildi; kaynak dosya değiştirilmedi':
        'The zero-length or non-finite extrusion vector of {0} entities was taken as (0, 0, 1); the source file was not changed',
    'Görünmez işaretli {0} nesne analiz dışında bırakıldı ve hiçbir eleman sayımına katılmadı':
        '{0} entities marked invisible were left out of the analysis and took part in no element count',
    'Blok kırpma (XCLIP) sınırının tamamen dışında kalan kolon geometrisi çizimde görünmez; sayılmadı.':
        'Column geometry lying wholly outside the block clip (XCLIP) boundary is not visible in the drawing; it was not counted.',
    'Kolon geometrisi blok kırpma (XCLIP) sınırını kesiyor; görünen kısmı belirsiz olduğundan kolon olarak sayılmadı.':
        'The column geometry crosses the block clip (XCLIP) boundary; its visible part is uncertain, so it was not counted as a column.',
    'Blok kırpma (XCLIP) sınırı güvenilir biçimde çözülemedi; bu bloktaki geometri için kesin kolon sonucu üretilmedi.':
        'The block clip (XCLIP) boundary could not be resolved reliably; no definite column result was produced for the geometry in this block.',
    "Hükmün kaynağı ve sayısı birincil metinden doğrulanmadı; kontrol etkin değil.":
        "The source and the value of the clause were not verified from a primary text; the check is not active.",
    "Profil, deprem tasarım hükümlerinin bu ülkede uygulanmadığını belirtiyor.":
        "The profile states that seismic design rules are not applied in this country.",
    "Hüküm {0} için; eleman sınıfı {1}.":
        "The clause covers {0}; the element class is {1}.",
    "Hüküm bu geometri türü için değil ({0}).":
        "The clause does not cover this geometry type ({0}).",
    "Hüküm {0} = {1} için; verilen değer {2}.":
        "The clause applies for {0} = {1}; the given value is {2}.",
    "Eksik girdi: {0}.":
        "Missing input: {0}.",
    "Plan kesitindeki ölçünün eşikle karşılaştırılmasıdır; yönetmelik uygunluk kararı değildir.":
        "A comparison of the plan-section dimension with the threshold; not a code-compliance decision.",
    "Geometrik ön taramadır: SCA yönetmelik uygunluk kararı vermez, statik hesap yapmaz.":
        "Geometric pre-screen: SCA does not decide code compliance and does not perform structural calculations.",
    "Düşey elemanlar {0} ayrık çizim kümesinde toplanıyor (eleman adetleri: {1}). Sayım bütün kümeleri kapsar; tek bir kat planı bekleniyorsa bölge seçerek yeniden analiz edin.":
        "The vertical elements form {0} separate drawing groups (element counts: {1}). The count covers every group; if a single floor plan is expected, select a region and analyse again.",
    "Küme {0} ile küme {1} aynı eleman düzenini farklı ölçekte gösteriyor (ölçek oranı {2}): bir plan ile büyütülmüş ya da küçültülmüş kopyası olabilir. Eleman silinmedi; iki küme de sayıma dahildir.":
        "Group {0} and group {1} show the same element layout at different scales (scale ratio {2}): possibly a plan and its enlarged or reduced copy. No element was removed; both groups are counted.",
    "Aynı eleman düzeni {0} kümede aynı ölçekte tekrarlanıyor (kümeler: {1}; küme başına {2} eleman). Ayrı çizilmiş kat planları, aynı planın kopyaları ya da tek yapının eş blokları olabilir. Eleman silinmedi; bütün kümeler sayıma dahildir.":
        "The same element layout is repeated at the same scale in {0} groups (groups: {1}; {2} elements each). They may be floor plans drawn separately, copies of one plan, or identical blocks of one building. No element was removed; all groups are counted.",
    "{0} düşey elemanı öbürlerinden ayıran boşluk ayrım eşiğinin tam üstünde (boşluk {1}, eşik {2} çizim birimi): sayısal hata payı içinde karar verilemedi. Elemanlar aynı kümede bırakıldı.":
        "The gap that separates {0} vertical elements from the others is exactly on the separation threshold (gap {1}, threshold {2} drawing units): it could not be decided within the rounding error. The elements were left in the same group.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitin kenar oranıyla ({3}) uyuşmuyor. Etiket ile eleman ilişkisi yakınlığa dayanır; geometri değiştirilmedi.":
        "Section label \"{0}\" ({1}/{2}) does not agree with the side ratio of the drawn section ({3}). The label is linked to the element by proximity; the geometry was not changed.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitle ({3}/{4} çizim birimi) aynı oranda ama farklı büyüklükte: kesit, çizimin uyumlu etiketlerine göre {5} kat çizilmiş. Büyütülmüş ya da küçültülmüş bir detay olabilir; etiket ile eleman ilişkisi yakınlığa dayanır, geometri değiştirilmedi.":
        "Section label \"{0}\" ({1}/{2}) has the same proportions as the drawn section ({3}/{4} drawing units) but another size: the section is drawn {5} times the size implied by the agreeing labels of the drawing. It may be an enlarged or reduced detail; the label is related to the element by proximity, the geometry was not changed.",
    " Çizimde blok içine yazılmış {0} kesit etiketi var; etiketten ölçek önerisi blok içindeki yazıları kullanmaz (desteklenmiyor), bu yüzden etiketlerden ölçek önerilemedi.":
        " The drawing has {0} section labels written inside blocks; the scale suggestion from labels does not use texts inside blocks (not supported), so no scale could be suggested from the labels.",
    "{0} kesit etiketi yanındaki elemanın kesitiyle uyuşmuyor, ancak bu kodların ({1}) tespit edilen elemanlara ait olduğu gösterilemedi: etiketlerin ait olduğu elemanlar tespit edilmemiş olabilir. Hiçbir eleman adlandırılmadı.":
        "{0} section labels do not agree with the section of the element next to them, but it could not be shown that these codes ({1}) belong to detected elements: the elements they describe may not have been detected. No element was named.",
    "{0} kesit etiketi çizilen ölçülerden ortak bir çarpanla ayrılıyor (etiket cm / çizim birimi = {1}; seçili birime göre beklenen {2}). Birim ya da ölçek seçimi ya da etiketler hatalı olabilir.":
        "{0} section labels differ from the drawn sizes by a common factor (label cm per drawing unit = {1}; expected {2} for the selected unit). The unit or scale selection, or the labels, may be wrong.",
    "Aynı düşey eleman konturu birden çok kez çizilmiş: konturlar çizim toleransı içinde çakışıyor. Eleman silinmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "The same vertical-element outline is drawn more than once: the outlines coincide within the drawing tolerance. No element was removed; each outline stays a separate candidate in the count.",
    "Düşey eleman konturları planda üst üste biniyor (kaydırılmış ya da döndürülmüş aynı kontur, iç içe ya da kısmen örtüşen konturlar). Eleman silinmedi ya da birleştirilmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Vertical-element outlines overlap in plan (the same outline shifted or turned, one outline inside another, or outlines that partly overlap). No element was removed or merged; each outline stays a separate candidate in the count.",
    "{0} düşey eleman adayının {1} tanesi {2} grupta üst üste biniyor. Adaylar en az {3}, en çok {0} ayrı elemanı gösterir; sayım satırları aday sayısını verir.":
        "{1} of the {0} vertical-element candidates overlap in {2} groups. The candidates stand for at least {3} and at most {0} separate elements; the count lines give the number of candidates.",
    "{0} düşey eleman çiftinin planda örtüşüp örtüşmediği karara bağlanamadı (konturu doğrulanmayan eleman: {1}; tolerans elemandan büyük: {2}; derinlik belirlenemedi: {3}). Bu çiftler sayım aralığına katılmadı.":
        "For {0} pairs of vertical elements it could not be decided whether they overlap in plan (element without a verified outline: {1}; tolerance larger than the element: {2}; depth not determined: {3}). These pairs are not part of the count interval.",
    'Kolon katmanında ({0}) perde oranında {1} açık çizgi çifti bulundu; etiket okunmadan, yalnız geometriyle perde adayı sayıldı':
        '{1} open line pairs with a wall ratio were found on the column layer ({0}); they were counted as wall candidates by geometry alone, without reading a label',
    'Kolon katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Two parallel face lines on the column layer: their distance is a wall thickness, their common length has a wall ratio and an end stands at a vertical element; no label, a geometric wall candidate only, structure type/code compliance not verified',
    'Kolon kalemiyle çizilmiş kiriş katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Two parallel face lines on a beam layer drawn with the column pen: their distance is a wall thickness, their common length has a wall ratio and an end stands at a vertical element; no label, a geometric wall candidate only, structure type/code compliance not verified',
    'Kiriş katmanı {0} kolon konturlarıyla aynı kalemle (renk ve çizgi kalınlığı) çizilmiş, öbür kiriş katmanı daha ince: bu katmanda perde oranındaki {1} çizgi çifti etiket okunmadan perde adayı sayıldı, bunlardan çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        'Beam layer {0} is drawn with the pen of the column outlines (colour and lineweight) and the other beam layer with a lighter one: {1} line pairs with a wall ratio on this layer were counted as wall candidates without reading a label, and the {2} beam candidates they gave were removed from the beam list',
    'Kolon katmanı adıyla bulunamadı; kesit ölçüsündeki kapalı konturların çoğu {0} katmanında ({1}/{2}). Bu katman kolon katmanı olarak okundu; etiket kullanılmadı.':
        'No column layer was found by name; most closed outlines of section size are on layer {0} ({1}/{2}). That layer was read as the column layer; no label was used.',
    'Kiriş katmanı adıyla bulunamadı; kolonlara dayanan çizgilerin çoğu {0} katmanında ({1}/{2}). Bu katman kiriş katmanı olarak okundu; etiket kullanılmadı.':
        'No beam layer was found by name; most lines ending at the columns are on layer {0} ({1}/{2}). That layer was read as the beam layer; no label was used.',
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığı ve ortak boyu perde oranında; kiriş de perde de olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Two parallel face lines standing at a column: their distance is a wall thickness and their common length is in the wall ratio; this may be a beam or a wall. No evidence tells them apart (beam label, dashed linetype, or a pen different from the columns); no definite role assigned',
    '{0} kiriş adayı kesilmiş düşey eleman biçiminde (kolona dayanan, perde kalınlığında iki paralel yüz) ve kirişi düşey elemandan ayıran kanıt yok: güvenilir kiriş listesinden belirsize alındı, iki yorum da raporda':
        '{0} beam candidates have the shape of a cut vertical element (two parallel faces standing at a column, a wall thickness apart) and nothing separates beam from vertical element: moved from the reliable beam list to uncertain, both readings are in the report',
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığında, ortak boyu perde oranının altında; kiriş de kesilmiş kısa bir düşey eleman da olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Two parallel face lines standing at a column: their distance is a wall thickness, their common length is below the wall ratio; this may be a beam or a short cut vertical element. No evidence tells them apart (beam label, dashed linetype, or a pen different from the columns); no definite role assigned',
    'Yerel mimari plan bağlamı: eleman, mahal adları olan ve statik plan başlığı taşımayan bir plan bölgesinde; kendi eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        'Local architectural plan context: the element lies in a plan region with room names and no structural plan title; it has no member label of its own; not verified as a load-bearing element',
    'Karışık çizimde {0} plan bölgesi mimari plan görünüyor (mahal adları var, statik plan başlığı yok): bu bölgelerdeki etiketsiz {1} düşey ve {2} kiriş adayı belirsiz bırakıldı, silinmedi':
        'In a mixed drawing {0} plan regions look like architectural plans (room names, no structural plan title): {1} unlabelled vertical and {2} beam candidates there were left uncertain, not removed',
    '{0} düşey eleman hiçbir plan bölgesine düşmüyor; bağlamı bilinmiyor, sınıfı değiştirilmedi, kaynak çizimle inceleyin':
        '{0} vertical elements lie in no plan region; their context is unknown, their class is unchanged; review them against the source drawing',
    'Oy {0}/{1}; başka katmanları gösteren balonlar da var ({2}): aksları kaynak çizimle karşılaştırın.':
        'Votes {0}/{1}; some balloons point at other layers ({2}): compare the grid lines with the source drawing.',
    'Aks balonlarından çıkan çizgiler birden çok katmanı gösteriyor ({0}); hiçbiri oyların yeterli payını almadı. Aks katmanı seçilmedi, bilinmiyor.':
        'Lines leaving the grid balloons point at several layers ({0}); none took a sufficient share of the votes. No grid layer was selected; it is unknown.',
    "Aks balonları '{0}' katmanını gösteriyor, ancak çizimin bütün geometrisi bu tek katmanda; aks çizgileri kolon, perde ve kiriş çizgilerinden katman adıyla ayrılamıyor. Aks katmanı seçilmedi, bilinmiyor.":
        "The grid balloons point at layer '{0}', but the whole drawing is on this one layer; grid lines cannot be told apart from column, wall and beam lines by layer name. No grid layer was selected; it is unknown.",
    'Perde katmanı bilinmiyor: rolü adından anlaşılmayan bir katmanda perde kalınlığında ve perde oranında bir geometri var ve bir taşıyıcı çizgiye ya da düşey elemana dayanıyor. Mimari duvar da aynı geometriyi verir; perde sayılmadı, insan denetimi gerekir':
        'Wall layer unknown: on a layer whose name gives no role there is a geometry at a wall thickness and wall ratio that rests on a load-bearing line or a vertical element. An architectural wall gives the same geometry; not counted as a wall, needs human review',
    'Perde katmanı adıyla bulunamadı; {0} katmanında perde geometrisinde {1} çizgi çifti var. Mimari duvardan ayrılamadığı için perde sayılmadı, belirsiz aday olarak listelendi':
        'No wall layer was found by name; layer {0} holds {1} line pairs with wall geometry. They cannot be told apart from architectural walls, so they were not counted as walls and are listed as undecided candidates',
    "Paftada kalıp planı başlığı yok, ancak {0} kiriş etiketi etikette yazan genişlikteki paralel çizgi çiftlerinin arasında duruyor; pafta detaylarla birlikte bir kalıp planı içeriyor olarak değerlendirildi.":
        "The sheet has no formwork plan title, but {0} beam labels sit between parallel line pairs spaced at the width the label states; the sheet was treated as containing a formwork plan together with details.",
    "Kiriş katmanı adıyla bulunamadı; {0} katmanında kolonlara dayanan kiriş yüzü çiftleri var ve {1}/{2} kiriş etiketi bu katmandaki, etikette yazan genişlikteki çizgi çiftlerinin arasında duruyor. İki bağımsız gözlem aynı katmanı gösterdiği için bu katman kiriş katmanı olarak okundu.":
        "No beam layer found by name; layer {0} holds beam face pairs ending at columns, and {1}/{2} beam labels sit between line pairs on this layer spaced at the width the label states. Two independent observations name the same layer, so it was read as the beam layer.",
    "Kolon-kiriş ağı dışında: kiriş ekseni ne bir düşey elemana ne de ona bağlı bir kirişe ulaşıyor; kesit, donatı veya birleşim detayı çizgisi olabilir. Silinmedi, plan kirişi olarak doğrulanmadı":
        "Outside the column-beam network: the beam axis reaches neither a vertical element nor a beam connected to one; it may be a section, rebar or joint detail line. Not removed, not verified as a plan beam",
    "{0} kiriş adayı kolon-kiriş ağının dışında (kiriş ekseni bir düşey elemana ya da ona bağlı bir kirişe ulaşmıyor); bunların {1} tanesi güvenilir sayılmıyordu, artık belirsiz. Kesit ve detay çizgisi olabilirler; silinmedi.":
        "{0} beam candidates are outside the column-beam network (the beam axis reaches no vertical element or beam connected to one); {1} of them were counted as reliable and are now uncertain. They may be section and detail lines; not removed.",
    "Kolon-kiriş ağında, iki ucu da bir düşey elemana veya güvenilir bir ağ kirişine dayanan çift yüzlü aday; detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "In the column-beam network, a paired-face candidate with both ends resting on a vertical element or a reliable network beam; the detail-context heuristic was weighed against this evidence and the candidate was accepted as a geometric beam",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; iki ucu da kolona veya güvenilir bir kirişe dayandığı için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} paired-face beam candidates had been left uncertain by a detail-context heuristic; as both ends rest on a column or a reliable beam they were accepted as geometric beams (the earlier reason is kept in the record).",
    "Kolon-kiriş ağında, her ucu bir düşey elemana, güvenilir bir ağ kirişine veya aynı koşulu sağlayan başka bir çift yüzlü adaya birleşimle dayanan aday; adayların oluşturduğu grup birbirinden ayrı iki mesnet noktasına oturuyor (kolonsuz köşede birbirine dayanan kirişler). Detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "In the column-beam network, a candidate whose every end rests, at a joint, on a vertical element, a reliable network beam or another paired-face candidate meeting the same condition; the group formed by the candidates stands on two separate support points (beams carrying one another at a corner without a column). The detail-context heuristic was weighed against this evidence and the candidate was accepted as a geometric beam",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; kolonsuz köşede birbirine dayandıkları ve grupları birbirinden ayrı iki mesnet noktasına (kolon veya güvenilir kiriş) oturduğu için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} paired-face beam candidates had been left uncertain by a detail-context heuristic; as they carry one another at a corner without a column and their group stands on two separate support points (a column or a reliable beam) they were accepted as geometric beams (the earlier reason is kept in the record).",
    "Kolon katmanı dışında, kolon boyutunda ve bir kiriş çiftinin bittiği {0} daire yuvarlak kolon adayı olarak okundu (katman: {1}). Katman adı ve etiket kullanılmadı.":
        "{0} column-sized circles off the column layer, at which a beam pair ends, were read as round column candidates (layer: {1}). Layer names and labels were not used.",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): perde oranını ({1}) sağlayan kollar kesit alanının yarısından fazlasını oluşturuyor; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Outline measured by its perpendicular arms in its own frame ({0} arms): the arms meeting the wall ratio ({1}) cover more than half of the section area; geometric wall candidate only, structural type/code compliance not verified",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): hiçbir kol ve konturun kendi boyutları uzun kesit oranına ulaşmıyor; kolon adayıdır, yapı türü doğrulanmadı":
        "Outline measured by its perpendicular arms in its own frame ({0} arms): neither an arm nor the outline's own extent reaches the elongated-section ratio; column candidate, structural type not verified",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol), ancak bir kolun kalınlığı ölçülen çizim kaymasından küçük; sınıf verilmedi":
        "Outline measured by its perpendicular arms in its own frame ({0} arms), but an arm is thinner than the measured drawing slip; no class given",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): uzun ya da perde oranına ulaşabilen kol var, ancak perde oranını kesin sağlayan kollar kesitin yarısını oluşturmuyor; kolon/perde türü için ek kanıt gerekli":
        "Outline measured by its perpendicular arms in its own frame ({0} arms): an arm may reach the elongated-section or the wall ratio, but the arms that certainly meet the wall ratio do not cover half of the section; further evidence needed for the column/wall type",
    "Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamaz. Birim geometriden otomatik {1} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.":
        "A drawing title on the sheet states more than one drawing scale ({0}); one scale cannot be applied to the whole sheet. The unit {1} was selected automatically from geometry; dimensions of parts drawn at another scale are read wrongly. Select a single plan as the analysis region.",
    " Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamayacağı için kolon etiketlerinden ölçek önerilmedi.":
        " A drawing title on the sheet states more than one drawing scale ({0}); one scale cannot apply to the whole sheet, so no scale was suggested from the column labels.",
    'Bir veya daha fazla analiz adımı beklenmeyen bir hata nedeniyle atlandı; bu adımlara bağlı uyarılar ve sınıflandırmalar eksik olabilir. Sonuçları elle doğrulayın.':
        'One or more analysis steps were skipped because of an unexpected error; warnings and classifications that depend on these steps may be missing. Verify the results manually.',
}
