"""Engine messages, Turkish source text -> sv.

Translated from the technical-English catalogue (pafta/dil_en.py); terms follow
docs/terim_sozlugu.md. Codes and field names stay untranslated. Not yet reviewed
by a native-speaking engineer.
"""

SV = {
    ' Kolon etiketleri bir ölçek gösteriyor, ancak bu önerinin güvenlik denetimlerinden biri çalıştırılamadı; doğrulanmamış ölçek önerilmedi.':
        ' Pelarbeteckningarna anger en skala, men en av säkerhetskontrollerna för detta förslag kunde inte köras; ingen overifierad skala föreslogs.',
    'Aks katmanı adıyla bulunamadı; etiketli aks balonlarından çıkan çizgiler {0} katmanını gösteriyor ({1} balon). Bu katman aks katmanı olarak okundu.':
        'Inget axellager hittades via namnet; linjerna som utgår från märkta axelbubblor pekar på lagret {0} ({1} bubblor). Det lagret lästes som axellager.',
    'Analiz edilen çizimde mahal adları ({0}) ile yapısal eleman etiketleri birlikte bulunuyor: mimari ve statik çizim üst üste olabilir. Eleman sınıfları değiştirilmedi; adayları kaynak çizimle karşılaştırın.':
        'Den analyserade ritningen innehåller rumsnamn ({0}) tillsammans med beteckningar för bärande element: en arkitektritning och en konstruktionsritning kan överlappa. Elementklasserna har inte ändrats; jämför kandidaterna med källritningen.',
    'Mimari plan bağlamı: çizimde mahal adları var, statik plan başlığı ve kaynak eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        'Sammanhang arkitektplan: ritningen har rumsnamn, ingen rubrik för konstruktionsplan och ingen elementbeteckning från källan; inte verifierad som bärande element',
    'Analiz edilen çizim mimari plan görünüyor (mahal adları: {0}; statik plan başlığı ve eleman etiketi yok). Bulunan {1} düşey ve {2} kiriş geometrisi belirsiz aday olarak bırakıldı; taşıyıcı eleman sayılmadı. Statik kalıp planını analiz bölgesi olarak seçin.':
        'Den analyserade ritningen ser ut som en arkitektplan (rumsnamn: {0}; ingen rubrik för konstruktionsplan och ingen elementbeteckning). De {1} vertikala geometrierna och {2} balkgeometrierna som hittades lämnades som osäkra kandidater; ingen räknades som bärande element. Välj formplanen som analysområde.',
    'Perde etiketleri kolon katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı':
        'Väggetiketter pekar på linjepar i pelarlagret ({0}): {1} märkta par räknade som väggkandidater',
    'Perde etiketleri kiriş katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı, bu çiftlerden çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        'Väggbeteckningar pekar på linjepar i balklagret ({0}): {1} märkta par räknades som väggkandidater; de {2} balkkandidater som bildades av dessa par togs bort från balklistan',
    'Perde etiketi {0}: iki ölçüsü kiriş katmanındaki bir çizgi çiftiyle eşleşti; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Väggbeteckning {0}: båda måtten stämmer med ett linjepar i balklagret; endast geometrisk väggkandidat, bärverkstyp/normuppfyllelse inte verifierad',
    " Aynı aks etiketi kaynak çizimde {0} ayrı kapalı çevrimde tekrar ediyor.":
        " Samma axelbeteckning upprepas i {0} olika slutna slingor i källritningen.",
    " Ayrıca paftanın başlıkları bunun bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'); SCA kat kalıp planlarını analiz eder.":
        " Ritningens rubriker tyder också på en detalj-/tabell-/utsättningsritning snarare än en formplan för ett våningsplan (t.ex. '{0}'); SCA analyserar formplaner för våningsplan.",
    " Kolon etiketleri ölçeği gösteriyor: {0}, kolon katmanı '{1}' ({2} kolon, ör. {3}). Onaylarsanız bu ölçek kalibrasyon olarak kullanılır.":
        " Pelarbeteckningarna anger en skala: {0}, pelarlager '{1}' ({2} pelare, t.ex. {3}). Om du bekräftar används denna skala som kalibrering.",
    " Yaklaşık bbox kısa kenarı: {0:.1f} {1}.":
        " Ungefärlig kortsida av den omslutande rektangeln: {0:.1f} {1}.",
    " Ölçülen geometri '{0}' birimini gösteriyor; çizimi tanıyorsanız bu birimi seçebilirsiniz.":
        " Den uppmätta geometrin tyder på enheten '{0}'; om du känner ritningen kan du välja denna enhet.",
    "(sssetfirst nil {0})":
        "(sssetfirst nil {0})",
    ". Güvenli analiz için kullanıcı birimi açıkça seçmeli.":
        ". För en säker analys måste användaren välja enheten uttryckligen.",
    "0–360° dışı dönüş açısı":
        "infogningar med rotationsvinkel utanför 0–360°",
    "1/{0} (çizim birimi {1})":
        "1/{0} (ritningsenhet {1})",
    "3 köşeden az polyline analiz dışında bırakıldı ({0} köşe)":
        "polylinje med färre än 3 hörn utesluten från analysen ({0} hörn)",
    "3D POLYLINE kiriş sınırı bu analizde güvenle ölçülmedi; kaynak geometri korundu.":
        "En balkkontur av typen 3D POLYLINE mättes inte tillförlitligt i denna analys; källgeometrin behölls.",
    "4 veya altında (EN 1998-1:2004 5.1.2)":
        "högst 4 (EN 1998-1:2004 5.1.2)",
    "4'ten büyük (EN 1998-1:2004 5.1.2)":
        "större än 4 (EN 1998-1:2004 5.1.2)",
    "6'nın altında":
        "mindre än 6",
    "ACadSharp DWG dönüştürmesi güvenli biçimde tamamlanmadı (exit={0}).":
        "DWG-konverteringen med ACadSharp avslutades inte säkert (exit={0}).",
    "ACadSharp DXF çıktısı ezdxf tarafından okunamadı: {0}":
        "ezdxf kunde inte läsa ACadSharps DXF-utdata: {0}",
    "ACadSharp birim başlığı tutarsız: DWG INSUNITS={0}, üretilen DXF INSUNITS={1}; analiz yapılmadı.":
        "ACadSharps enhetshuvud är inkonsekvent: DWG INSUNITS={0}, genererad DXF INSUNITS={1}; ingen analys gjordes.",
    "ACadSharp dönüşüm raporu başarılı olsa da geçerli çıktı dosyası yok":
        "ACadSharps konverteringsrapport anger framgång men ingen giltig utdatafil finns",
    "ACadSharp dönüşümünde modelspace geometrik nesne türü sayısı azaldı veya blok geometrik envanteri azaldı; çıktı analiz için reddedildi. Modelspace/blok tür-adet eşleşmesi tam geometrik eşdeğerlik kanıtlamaz. ":
        "Vid ACadSharp-konverteringen minskade antalet av en geometrisk objekttyp i modellrymden eller blockens geometriska inventering; utdata avvisades för analys. Lika antal per typ bevisar inte full geometrisk ekvivalens. ",
    "ACadSharp yan süreci DLL olarak bulundu ancak .NET 10 runtime bulunamadı":
        "Hjälpprogrammet ACadSharp hittades som DLL, men .NET 10-miljön hittades inte",
    "ACadSharp yan süreci eski veya tutarsız envanter protokolü üretti; tür bazlı kaynak/çıktı karşılaştırması yapılamadığı için dönüşüm reddedildi: ":
        "Hjälpprogrammet ACadSharp gav ett föråldrat eller inkonsekvent inventeringsprotokoll; jämförelse av källa och utdata per typ var inte möjlig, så konverteringen avvisades: ",
    "ACadSharp yan süreci çalıştırılabilir değil: {0}":
        "Hjälpprogrammet ACadSharp är inte körbart: {0}",
    "ACadSharp yan süreci çalıştırılamadı: {0}":
        "Hjälpprogrammet ACadSharp kunde inte köras: {0}",
    "ACadSharp yan süreç sonucu okunamadı: {0}":
        "Resultatet från hjälpprogrammet ACadSharp kunde inte läsas: {0}",
    "ACadSharp {0} türünde {1} bildirim üretti; örnek: {2}":
        "ACadSharp gav {1} meddelanden av typen {0}; exempel: {2}",
    "Aday aralığı, aynı analiz katmanında benzer uzunluk/örtüşme taşıyan çoklu paralel kaynak çizgiler arasında tekrarlanıyor. Bu çizim dokusu ana kirişten çok tekrarlı dar geometriyi destekliyor; tek başına nervür veya fiziksel eleman doğrulaması değildir.":
        "Kandidatens avstånd upprepas mellan flera parallella källinjer med liknande längd/överlappning på samma analyslager. Denna ritningstextur tyder på upprepad smal geometri snarare än en huvudbalk; ensam verifierar den varken en ribba eller ett fysiskt element.",
    "Aday kaynak topolojisiyle aks-balonu sembolü olarak ayrıldı; KZ kiriş etiketi eşleştirmesi uygulanmadı.":
        "Kandidaten avskildes som en axelbubbelsymbol utifrån sin källtopologi; matchning mot KZ-balkbeteckningar tillämpades inte.",
    "Aday sınırlarından biri üç kenarlı HATCH yoluyla çakışıyor/aynı köşeyi paylaşıyor (çevrimin kapalı olup olmadığı ayrıca kaydedildi) ve aynı yerel bölgede birden çok çaplı donatı notu bulunuyor. Bu birleşik kaynak kanıtı ana plan kirişi kararını desteklemiyor; detayın kesin mühendislik alt türü belirsizdir.":
        "En kontur av kandidaten sammanfaller med en tresidig HATCH-väg eller delar dess hörn (om slingan är sluten noterades separat), och flera armeringsanteckningar med diameter finns i samma område. Denna kombination av indicier stöder inte en huvudbalk i planen; detaljens exakta tekniska undertyp är osäker.",
    "Aday sınırına düzenli aralıklı, yaklaşık dik riser çizgileri bağlanıyor ve yakın kaynak metin/ölçü merdiven bağlamını destekliyor. Geometri merdivenle ilişkili inceleme adayıdır; taşıyıcı işlevi ve normal kat kirişi olduğu doğrulanmadı.":
        "Regelbundet åtskilda och ungefär vinkelräta sättstegslinjer ansluter till kandidatens kontur, och närliggande källtexter/måttsättning tyder på ett trappsammanhang. Geometrin är en trapprelaterad kandidat att granska; bärande funktion och om det är en vanlig bjälklagsbalk har inte verifierats.",
    "Aday çizgisine paralel ikinci kaynak çizgi yüksek örtüşmeyle devam ediyor; iki çizgi de aynı yönde dönen, birbirine paralel ve aralık boyunca uzayan köşe kollarına bağlanıyor. Bu çoklu çevre konturu kanıtıdır; çizgilerin mimari işlevi veya taşıyıcı kiriş olup olmadığı tek başına belirlenemez.":
        "En andra parallell källinje följer kandidatlinjen med stor överlappning; båda linjerna ansluter till hörnvikningar som pekar åt samma håll, är parallella med varandra och löper längs spannet. Detta är ett indicium på flerfaldig kontur; ensamt kan det inte avgöra om linjerna är arkitektoniska eller en bärande balk.",
    "Adayın kaynak çift geometrisi veya kaynak handle'ları doğrulanamadı; kaynak KZ ilişkisi kurulmadı.":
        "Kandidatens källinjepar eller källhandles kunde inte verifieras; ingen relation till en KZ-källbeteckning upprättades.",
    "Aks balonu bloğundaki halka/radyal çizgiler anotasyon geometrisi olarak ayrıldı; aks çizgisi sayılmadı.":
        "Ringar/radiella linjer i axelbubbelblocket avskildes som annoteringsgeometri; de räknades inte som axlar.",
    "Aks etiketi kiriş etiketi olarak kullanılmadı.":
        "Axelbeteckningen användes inte som balkbeteckning.",
    "Aks içerebilecek INSERT bloğu bulunamadı.":
        "Inget INSERT-block som kan innehålla axlar hittades.",
    "Aks içerebilecek INSERT geçersiz veya sıfıra yakın ölçek nedeniyle okunmadı.":
        "En INSERT som kan innehålla axlar lästes inte på grund av ogiltig eller nästan noll skala.",
    "Aks için seçilen kaynak katmanı kolon, kiriş veya perde analizinde de kullanılıyor; bu katmandaki çizgi grupları kaynak aks sayılmadı.":
        "Det källager som valts för axlar används också i analysen av pelare, balkar eller väggar; linjegrupper på detta lager räknades inte som källaxlar.",
    "Aks referansları hazırlanırken analiz iptal edildi":
        "Analysen avbröts medan axelreferenserna förbereddes",
    "Aks üretimi için kolon merkezi bulunamadı":
        "Inga pelarcentrum hittades för att generera axlar",
    "Analiz birimi kullanıcı tarafından seçildi; geometrik aday {0}, DXF başlık birimi {1}. Bu kanıtlar fiziksel birimi bağımsız doğrulamaz.":
        "Analysenheten valdes av användaren; geometrisk kandidat {0}, DXF-huvudets enhet {1}. Detta indicium verifierar inte den fysiska enheten oberoende.",
    "Analiz birimi kullanıcı tarafından seçildi; sıfır olmayan DXF birim başlığı desteklenmediği için başlıkla fiziksel uyum doğrulanamadı.":
        "Analysenheten valdes av användaren; eftersom DXF-enhetshuvudet som inte är noll inte stöds verifierades inte den fysiska överensstämmelsen med huvudet.",
    "Analiz bölgesi dört sonlu koordinat içermeli":
        "Analysområdet måste innehålla fyra ändliga koordinater",
    "Analiz bölgesinde minimum koordinatlar maksimumlardan küçük olmalı":
        "I analysområdet måste minimikoordinaterna vara mindre än maximikoordinaterna",
    "Structural CAD Analyzer yalnızca statik kalıp planlarının geometrik kontrolü için geliştirilmiştir. Lütfen mimari projeleri, donatı açılımlarını veya uygulama detaylarını yüklemeyiniz.":
        'Structural CAD Analyzer är utvecklat enbart för geometrisk kontroll av konstruktionens formritningar. Ladda inte upp arkitektritningar, armeringsritningar eller utförandedetaljer.',
    "Statik kalıp planı bölgesini analiz bölgesi olarak seçin":
        'Välj formritningens område som analysområde',
    "Analiz kapsamı doğrulanmadı: bölge seçilmedi ve dosyanın tek bir kat planı olduğu beyan edilmedi. Karma paftada (plan, kesit, detay, mimari çizim) eleman bağlamı bilinmediğinden fiziksel ölçüler ve {0} ön taraması üretilmedi. Bir analiz bölgesi seçin veya dosya tek plansa kapsam_onayli=True / CLI --tek-plan kullanın.":
        "Analysens omfattning är inte verifierad: inget område valdes och filen deklarerades inte som en enda plan. På en blandad ritning (plan, sektion, detalj, arkitektritning) är elementens sammanhang okänt, så inga fysiska mått och ingen förgranskning {0} togs fram. Välj ett analysområde eller, om filen är en enda plan, använd kapsam_onayli=True / CLI --tek-plan.",
    "Analiz kullanıcı tarafından iptal edildi":
        "Analysen avbröts av användaren",
    'Analiz çıktısı için ayrı bir yol belirtin; kaynak DXF/DWG hiçbir zaman değiştirilmez.':
        'Ange en separat utdatasökväg för analysen; käll-DXF/DWG ändras aldrig.',
    'Çıktı kaynak dosyanın kendisi; kaynak çizim hiçbir zaman değiştirilmez. Farklı bir çıktı yolu verin.':
        'Utdata är själva källfilen; källritningen ändras aldrig. Ange en annan utdatasökväg.',
    "Analiz ölçeği kullanıcı tarafından verilen fiziksel referanslardan kuruldu; bu, çizimin mühendislik doğrulaması değildir.":
        "Analysskalan fastställdes utifrån fysiska referenser som användaren angett; det är ingen teknisk verifiering av ritningen.",
    "Ayar birimi ile ölçek modelinin fiziksel birimi aynı olmalıdır":
        "Inställningarnas enhet och skalmodellens fysiska enhet måste vara densamma",
    "Aynı doğrultu/koordinattaki çizgiler arasında geometrik devamlılık kanıtı yok; parçalar bir aks olarak birleştirilmedi.":
        "Inget geometriskt indicium på kontinuitet mellan linjer med samma riktning/koordinat; segmenten slogs inte ihop till en axel.",
    "Aynı eleman kodu için kaynak detay başlıkları çelişkili":
        "Källans detaljrubriker för samma elementkod motsäger varandra",
    "Aynı etiketli iki kapalı, kompakt çokgen balon seçili plan bölgesinin karşılıklı kenarlarında hizalanıyor. Aradaki çizgi kaynak LINE olarak bulunmadı; bu kayıt yalnızca kaynağa dayalı aks referansıdır.":
        "Två slutna, kompakta polygonbubblor med samma beteckning ligger i linje på motsatta kanter av det valda planområdet. Linjen mellan dem hittades inte som en LINE i källan; denna post är bara en källbaserad axelreferens.",
    "Aynı katman ve analiz bölgesinde KZ etiketi var; kaynak geometriyle ilişki koşulları doğrulanamadı.":
        "Det finns en KZ-beteckning på samma lager och i analysområdet; villkoren för en relation till källgeometrin kunde inte verifieras.",
    "Aynı katmanda üç çizgili, açık U-çevrim topolojisi en az üç kez yineleniyor. Aday koridorunda K etiketi ankrajı ve uçta kolon merkezi yakınlığı bulunmadı. Kaynak çizgi çifti korunarak kesin geometrik kiriş statüsünden belirsiz incelemeye alındı; bu topoloji tek başına kiriş olmadığını kanıtlamaz.":
        "En öppen U-slingtopologi av tre linjer upprepas minst tre gånger på samma lager. Inget K-beteckningsankare hittades i kandidatens korridor och inget pelarcentrum nära ändpunkterna. Källinjeparet behölls och flyttades från säker geometrisk balk till osäker granskning; denna topologi ensam bevisar inte att det inte är en balk.",
    "Aynı katmandaki bazı KZ metinlerinin ankrajı çözülemedi; analiz bölgesi içinde olup olmadıkları belirlenemedi.":
        "Ankarpunkterna för vissa KZ-texter på samma lager kunde inte bestämmas; det gick inte att avgöra om de ligger i analysområdet.",
    "Aynı kaynak etiketi, ortak katman, kesit genişliği ve birleşim aralığı uyumlu iki geometrik adayla ilişkilendirildi; segmentler birleştirilmedi ve fiziksel kiriş sayısı doğrulanmadı.":
        "Samma källbeteckning kopplades till två geometriska kandidater som stämmer i lager, sektionsbredd och fog; segmenten slogs inte ihop och det fysiska antalet balkar verifierades inte.",
    "Aynı kaynak katmanı başka bir analiz rolüne de verildi; çizgi grubu bu nedenle kaynak aks olarak sayılmadı ve inceleme adayı olarak korundu.":
        "Samma källager tilldelades också en annan analysroll; därför räknades linjegruppen inte som källaxel och förblev en kandidat att granska.",
    "Aynı kaynak modelspace katmanında tekil eşleşme; etiket ankrajı uç aralığı dışında olduğundan döndürülmüş yazı gövdesi örtüşmesi ve kesit ölçüsü mevcut ölçek hipotezi altında destekleyici kanıt olarak kullanıldı. Ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        "Entydig matchning på samma källager i modellrymden; eftersom beteckningens ankare ligger utanför ändpunktsintervallet användes den roterade textkroppens överlappning och sektionsmåttet som stödjande indicier under nuvarande skalantagande. Skalan och den fysiska balken anses inte verifierade.",
    "Aynı kaynak modelspace katmanında; yön, eksen aralığı ve kesit şeridi koşulları sağlandı, eşleşme tekil. Kesit notu ayrı kanıt olarak sınıflandırıldı.":
        "På samma källager i modellrymden; villkoren för riktning, centrumavstånd och sektionsband är uppfyllda och matchningen är entydig. Sektionsanteckningen klassades som ett separat indicium.",
    "Aynı kaynak nesne kullanıcı tarafından hem kolon hem perde rolünde seçilmiş":
        "Samma källobjekt valdes av användaren både i rollen pelare och vägg",
    "Aynı kaynak yazısı birden fazla aks için olası olduğundan etiket atanmadı.":
        "Samma källtext är en möjlig beteckning för flera axlar, så ingen beteckning tilldelades.",
    "Aynı konumda mükerrer bulgu raporlandı.":
        "En dubblerad iakttagelse rapporterades på samma plats.",
    "Açık birim seçimi ile kalibrasyon aynı anda kullanılamaz":
        "Ett uttryckligt enhetsval och en kalibrering kan inte användas samtidigt",
    "Açık birim seçimi {0}, DXF başlığı {1}; fiziksel birim doğrulanmadı.":
        "Uttryckligt enhetsval {0}, DXF-huvud {1}; fysisk enhet inte verifierad.",
    "Açık birim seçimi {0}, {1} bağımsız geometri örneğine dayanan {2} hipoteziyle çelişiyor. Analiz seçilen birim varsayımıyla sürdürüldü; fiziksel birim doğrulanmış sayılmaz.":
        "Det uttryckliga enhetsvalet {0} motsäger antagandet {2} som bygger på {1} oberoende geometriska stickprov. Analysen fortsatte med vald enhet; den fysiska enheten anses inte verifierad.",
    "Açık kullanıcı birimi için yeterli bağımsız geometrik kanıt yok. Analiz bu birimi yalnızca kullanıcı varsayımı olarak kullanır; fiziksel ölçüler doğrulanmış değildir.":
        "Otillräckliga oberoende geometriska indicier för användarens uttryckliga enhet. Analysen använder enheten bara som användarens antagande; fysiska mått är inte verifierade.",
    "Açık kullanıcı birimini destekleyen yeterli ölçek kanıtı yok. Geometrik analiz kullanıcı varsayımıyla sürdü; fiziksel ölçü ve ön kontrol değerlendirilmedi.":
        "Otillräckliga skalindicier för användarens uttryckliga enhet. Den geometriska analysen fortsatte med användarens antagande; fysiska mått och förgranskning bedömdes inte.",
    "Açıklama yok":
        "Ingen beskrivning",
    "Basit, kapalı ve kendini kesmeyen düzlemsel kontur doğrulandı; ortogonal olmayan geometri için fiziksel kesit ölçüsü veya COLUMN/PERDE türü çıkarılmadı":
        "En enkel, sluten och icke självkorsande plan kontur verifierades; för icke ortogonal geometri härleddes varken fysiskt sektionsmått eller typen PELARE/VÄGG",
    "Bağlam başlıkları bölgesel profil ve mekânsal bölge önerilerinde kanıt olarak raporlanır. Yakınlık tek başına üyelik veya eleman türü değildir; motor bölgeyi otomatik daraltmaz.":
        "Sammanhangsrubriker anges som indicier i områdesprofilen och i förslagen till rumsliga områden. Enbart närhet är varken tillhörighet eller elementtyp; motorn begränsar inte området automatiskt.",
    "Bağımsız fiziksel doğrulama beyanı kaynak türüyle uyumlu değil":
        "Deklarationen om oberoende fysisk verifiering är inte förenlig med källtypen",
    "Belirsizlik aralığı geçersiz":
        "Ogiltigt osäkerhetsintervall",
    "Belirsizlik negatif olamaz ve fiziksel mesafeden küçük olmalıdır":
        "Osäkerheten kan inte vara negativ och måste vara mindre än det fysiska avståndet",
    "Bilinmeyen kategori: {0}":
        "Okänd kategori: {0}",
    "Birbiriyle yön ve boyuna izdüşüm örtüşmesi gösteren etiketsiz çiftler, taşıyıcı merkezlerinin izdüşüm zarfı dışında kümeleniyor; kesit/detay başlığı küme zarfında. Kaynak geometriler silinmedi; ana plan kirişi oldukları doğrulanmadı.":
        "Obetecknade par som överlappar i riktning och längdprojektion samlas utanför det projicerade höljet kring stödcentrum; en sektions-/detaljrubrik ligger inom gruppens hölje. Källgeometrin raderades inte; det verifierades inte att det är huvudbalkar i planen.",
    "Birden fazla etiket/geometri olasılığı var; otomatik ilişki kurulmadı.":
        "Det finns flera möjligheter för beteckning/geometri; ingen automatisk relation upprättades.",
    "Birim belirsiz: {0}":
        "Tvetydig enhet: {0}",
    "Birim için yeterli ve tutarlı kanıt bulunamadı":
        "Inget tillräckligt och konsekvent indicium för enheten hittades",
    "Birim veya kalibrasyon kanıtı seçilen fiziksel ölçekle çelişiyor. Ham geometri analizi sürdü; fiziksel eşikler ve ölçeğe bağlı eşleştirme toleransları doğrulanmış kabul edilemez.":
        "Enhets- eller kalibreringsindiciet motsäger den valda fysiska skalan. Analysen av rågeometrin fortsatte; skalberoende fysiska gränsvärden och matchningstoleranser kan inte anses verifierade.",
    "Birim, doğrulanmış kesit geometrilerinin boyut aralığı sezgisiyle seçildi; fiziksel birim bağımsız ölçüyle doğrulanmış değildir.":
        "Enheten valdes med en heuristik utifrån storleksintervallet hos verifierade sektionsgeometrier; den fysiska enheten är inte verifierad med en oberoende mätning.",
    "Birim/kalibrasyon çelişkisi":
        "Konflikt mellan enhet och kalibrering",
    "Boş insan doğrulama alanları yalnız proje sahibinin incelemesinden sonra doldurulabilir.":
        "Tomma fält för mänsklig granskning får fyllas i först efter projektägarens granskning.",
    "Bu alan düşey taşıyıcı olma olasılığını kaynak pafta içi kanıtlarla ifade eder; kolon/perde türünü, fiziksel doğrulamayı veya yönetmelik uygunluğunu belirlemez.":
        "Detta fält visar sannolikheten för ett vertikalt bärande element utifrån källritningens indicier; det avgör inte typen pelare/vägg, fysisk verifiering eller överensstämmelse med regelverk.",
    "Bu çizgi çifti, aynı katmandaki daha geniş ve tekil olarak eşleşmiş; yazılı kesit boyutlarından biriyle çizim-içi ölçekte desteklenen bir koridorun içinde ve onunla paralel/örtüşen konumda. Dar çiftin ana kiriş olduğu veya nervür olduğu kanıtlanmadığından geometrisi korunarak belirsiz bırakıldı.":
        "Detta linjepar ligger inuti en bredare korridor som matchats entydigt på samma lager, är parallell och överlappar; den korridoren stöds i ritningens skala av ett av de skrivna sektionsmåtten. Eftersom det inte är bevisat att det smala paret är en huvudbalk eller en ribba behölls dess geometri och lämnades osäker.",
    "Bölge analizi için kaynak dosyadan farklı bir çıktı yolu gerekli":
        "Områdesanalys kräver en utdatasökväg som skiljer sig från källfilen",
    "Bölge dışında, sınırı kesen veya güvenle aktarılamayan nesneler analiz edilmedi.":
        "Objekt utanför området, på dess gräns eller som inte kan överföras tillförlitligt analyserades inte.",
    "Bölge içindeki tekil eleman etiketi, aynı kodlu kolon/perde detay başlığıyla eşleşiyor; sınıf pafta içi adaydır":
        "Elementets entydiga beteckning i området stämmer med en detaljrubrik för pelare/vägg med samma kod; klassen är en kandidat inom ritningen",
    "Bölge seçilmedi; kullanıcı dosyanın tek bir kat planı olduğunu beyan etti. Analiz bölgesi tüm çizimin sınırları (%1 pay) olarak alındı.":
        "Inget område valdes; användaren deklarerade att filen är en enda plan. Hela ritningens utsträckning (1 % marginal) togs som analysområde.",
    "Bölge türü için yeterli bağımsız bağlam kanıtı yok":
        "Otillräckliga oberoende sammanhangsindicier för områdestypen",
    "CADENA/CADENAS katmanının bağ kirişi, zincir veya başka çizim semantiği olduğu ayırt edilemedi":
        "Det gick inte att avgöra om lagret CADENA/CADENAS är en ringbalk, en kedja eller en annan ritningsbetydelse",
    "DIMLFAC farkı tek başına fiziksel ölçeği kanıtlamaz; seçili bölgede ayrı ölçü bağlamları bulunabilir.":
        "En skillnad i DIMLFAC bevisar ensam inte en fysisk skala; i det valda området kan det finnas olika måttsättningssammanhang.",
    "DWG analiz çıktısı .dxf olmalıdır; kaynak DWG üzerine yazılmaz":
        "Utdata från DWG-analys måste vara .dxf; käll-DWG skrivs inte över",
    "DWG analiz çıktısı kaynak DWG ile aynı dosyaya çözümlenemez":
        "Utdata från DWG-analys får inte peka på samma fil som käll-DWG",
    "DWG analizi için kaynak DWG'den ayrı bir DXF çıkış yolu belirtin":
        "Ange för DWG-analys en DXF-utdatasökväg som skiljer sig från käll-DWG",
    "DWG dosyası bulunamadı: {0}":
        "DWG-filen hittades inte: {0}",
    "DWG dosyası seçili okuyucu ile geçici DXF formatına dönüştürüldü.":
        "DWG-filen konverterades till en tillfällig DXF med den valda läsaren.",
    "DWG girdisi için okuyucuyu açıkça seçin: dwg_okuyucu='acadsharp'. LibreDWG ile önceden DXF'e dönüştürülen dosyalar mevcut DXF akışında açılabilir.":
        "Välj läsare uttryckligen för DWG-indata: dwg_okuyucu='acadsharp'. Filer som redan konverterats till DXF med LibreDWG kan öppnas i det befintliga DXF-flödet.",
    "DWG okuyucusu desteklenmeyen veya eksik CAD verisi bildirimi üretti; analiz sonucu bu sınırlamayla değerlendirilmelidir.":
        "DWG-läsaren rapporterade CAD-data som inte stöds eller saknas; analysresultatet ska bedömas med denna begränsning.",
    "DWG, isteğe bağlı ACadSharp yan süreciyle geçici DXF'e dönüştürüldü; birim başlığı ve analiz güvenliği ayrıca değerlendirilir.":
        "DWG konverterades till en tillfällig DXF med det valfria hjälpprogrammet ACadSharp; enhetshuvud och analysens säkerhet bedöms separat.",
    "DXF $INSUNITS={0} desteklenmiyor; açık kullanıcı birimi {1} ile analiz sürdürüldü, fiziksel birim doğrulanmadı.":
        "DXF $INSUNITS={0} stöds inte; analysen fortsatte med användarens uttryckliga enhet {1}, den fysiska enheten verifierades inte.",
    "DXF $INSUNITS={0} desteklenmiyor; geometri mm/cm/m birimine çevrilerek yorumlanmadı":
        "DXF $INSUNITS={0} stöds inte; geometrin tolkades inte genom omvandling till mm/cm/m",
    "DXF $INSUNITS={0} uygulamanın fiziksel birim kapsamı dışında; kalibrasyon geometrik ölçek varsayımı olarak kullanılabilir ancak fiziksel ön kontrolü açmaz.":
        "DXF $INSUNITS={0} ligger utanför programmets fysiska enhetsområde; en kalibrering kan användas som geometriskt skalantagande men aktiverar inte fysisk förgranskning.",
    "DXF başlığı {0}, ancak açık kullanıcı seçimi ve en az {1} bağımsız geometri örneği {2} biriminde uyuşuyor. Fiziksel ön kontrol koşullu ön tarama olarak yapıldı; başlık çelişkisi çözülmüş değil, gözden geçirilmeli.":
        "DXF-huvudet är {0}, men användarens uttryckliga val och minst {1} oberoende geometriska stickprov stämmer överens om enheten {2}. Den fysiska kontrollen kördes som villkorad förgranskning; konflikten med huvudet är inte löst och ska granskas.",
    "DXF başlığı {0}, geometrik aday {1}; kullanıcı seçimi bu çelişkiyi otomatik çözmez.":
        "DXF-huvud {0}, geometrisk kandidat {1}; användarens val löser inte denna konflikt automatiskt.",
    "DXF başlığında {0} birimi var; {1}":
        "DXF-huvudet anger enheten {0}; {1}",
    "DXF birim başlığı bilinmiyor; {0}":
        "Okänt DXF-enhetshuvud; {0}",
    "DXF içinde katman bulunamadı: {0}":
        "Lagret finns inte i DXF: {0}",
    "Daireler düzenli çok-satırlı bir kafes oluşturuyor, kapalı sınırlarla çevrili ve yakındaki kaynak yazı donatı/etriye/çiroz detay bağlamını belirtiyor. Aday kolon sayımından çıkarıldı; kaynak nesneler silinmedi.":
        "Cirklarna bildar ett regelbundet rutnät i flera rader inom slutna konturer, och närliggande källtexter tyder på ett detaljsammanhang med armering/byglar/S-byglar. Kandidaten togs bort från pelarantalet; källobjekten raderades inte.",
    "Desteklenmeyen aks katmanı geometrisinin analiz bölgesiyle ilişkisi hesaplanamadı.":
        "Relationen mellan axellagrets geometri som inte stöds och analysområdet kunde inte beräknas.",
    "Desteklenmeyen fiziksel birim: {0}":
        "Fysisk enhet som inte stöds: {0}",
    "Desteklenmeyen hedef birim: {0}":
        "Målenhet som inte stöds: {0}",
    "Desteklenmeyen referans birimi: {0}":
        "Referensenhet som inte stöds: {0}",
    "Desteklenmeyen yapılandırılmış kalibrasyon kaynak türü":
        "Typ av strukturerad kalibreringskälla som inte stöds",
    "Dikdörtgen kesit, tekil kaynak eleman etiketi ve kiriş ekseni bağlantısı birlikte kolon adayını destekliyor; fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "En rektangulär sektion, en entydig källbeteckning för elementet och en anslutning till en balkaxel stöder tillsammans en pelarkandidat; fysisk typ och överensstämmelse ska granskas separat",
    "Dikdörtgen kesit, tekil yerel eleman etiketi ve geometrik kiriş teması kolon adayını destekliyor; kaynak detay sınıfı bulunmadığından fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "En rektangulär sektion, en entydig lokal elementbeteckning och geometrisk kontakt med en balk stöder en pelarkandidat; eftersom källan saknar detaljklass ska fysisk typ och överensstämmelse granskas separat",
    "Dikey elemanın özgün kaynak handle ilişkisi doğrulanamadı; analiz handle kaynak kimliği olarak kullanılmadı.":
        "Relationen till det vertikala elementets ursprungliga källhandle kunde inte verifieras; analysens handle användes inte som källidentitet.",
    "Dosya başarıyla okundu ve ayrıştırıldı.":
        "Filen lästes och bearbetades utan fel.",
    "Dosya işlenirken kritik hata oluştu.":
        "Ett kritiskt fel inträffade vid bearbetning av filen.",
    "Doğrulanmış kesit oranı {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Verifierat sektionsförhållande {0}; endast geometrisk väggkandidat, konstruktionstyp/överensstämmelse inte verifierade",
    "Doğrulanmış kesit; {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Verifierad sektion; {0}; endast geometrisk väggkandidat, konstruktionstyp/överensstämmelse inte verifierade",
    "Doğrulanmış sınırın oranı geometrik perde adaylığı için {0}":
        "Den verifierade konturens förhållande är {0} för en geometrisk väggkandidat",
    "Döngüsel INSERT zinciri güvenli biçimde sonlandırıldı.":
        "En cyklisk INSERT-kedja stoppades säkert.",
    "Dönüştürülen değer sonlu sayı olmalıdır":
        "Det omvandlade värdet måste vara ett ändligt tal",
    "Dönüşüm sonucu sonlu sayı olmalıdır":
        "Omvandlingens resultat måste vara ett ändligt tal",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır ve en/boy oranı {0}; yalnız geometrik aday":
        "Verifierad rektangulär kontur i det globala planet och sidförhållande {0}; endast geometrisk kandidat",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır; {0}; yalnız geometrik aday":
        "Verifierad rektangulär kontur i det globala planet; {0}; endast geometrisk kandidat",
    "Düz XY düzleminde olmayan veya WCS merkezi hesaplanamayan CIRCLE kolon geometrisi dışlandı.":
        "CIRCLE-pelargeometri utanför XY-planet eller vars WCS-centrum inte kunde beräknas uteslöts.",
    "Düzenli donatı kesiti/etriye geometrisi kolon adayı sayılmadı; kaynak çizim nesneleri korunup bağlam kanıtı kaydedildi.":
        "En regelbunden sektionsgeometri för armering/byglar räknades inte som pelarkandidat; källritningens objekt behölls och sammanhangsindiciet registrerades.",
    "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; esiksiz deneysel inceleme metriği":
        "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; experimentellt kontrollmått utan gränsvärde",
    "Eksen sonlu ve sıfırdan ayrılabilir bir uzunlukta doğrulanamadı.":
        "Axeln kunde inte verifieras med en ändlig längd som skiljer sig från noll.",
    "En yakın aynı katman KZ metninin WCS ankrajı veya yönü çözülemedi; ilişki kurulmadı.":
        "WCS-ankaret eller riktningen för närmaste KZ-text på samma lager kunde inte bestämmas; ingen relation upprättades.",
    "Etiket ankrajı kaynak sınır çizgilerinin ortak boy aralığının dışında.":
        "Beteckningens ankare ligger utanför källkonturlinjernas gemensamma längdintervall.",
    "Etiket ankrajının kiriş eksenine dik uzaklığı geometrik şerit yarı genişliğini aşıyor.":
        "Det vinkelräta avståndet från beteckningens ankare till balkaxeln överstiger halva bredden av det geometriska bandet.",
    'Etiket yalnız bir adayın şeridi içinde ve o adayın doğrultusunda yazılmış; bu aday yalnız uç yakınlığıyla ilişkiliydi.':
        'Etiketten ligger inom bara en kandidats remsa och är skriven längs den; denna kandidat var kopplad endast genom närhet till änden.',
    "Etiket konumundan birden fazla sınır adayı yarışıyordu; yazılı kesit boyutlarından biri yalnız bir adayın geometrik aralığıyla yazım hassasiyetinde uyuştu. Bu çizim-içi ilişki fiziksel kiriş doğrulaması değildir.":
        "Flera kandidatkonturer konkurrerade från beteckningens position; ett av de skrivna sektionsmåtten stämde, inom skrivprecisionen, med avståndet hos endast en kandidat. Denna relation inom ritningen är ingen fysisk balkverifiering.",
    "Etiket okunamadı; seçili plan rolündeki kapalı kesit, aynı çizimde tekrarlanan çelişkisiz kolon/perde detay kesit ailesiyle uyuşuyor. Eleman kimliği ve fiziksel ölçü doğrulanmış sayılmaz.":
        "Beteckningen är oläslig; den slutna sektionen i vald planroll stämmer med en icke motsägande familj av detaljsektioner för pelare/vägg som upprepas i samma ritning. Elementets identitet och fysiska mått anses inte verifierade.",
    "Etiketle yarım santim içinde örtüşen en az iki kolon gerekli":
        "Det krävs minst två pelare som överlappar beteckningen inom en halv centimeter",
    "Etiketli balon sembolü kaynak geometridir; tek başına tam aks çizgisi veya fiziksel açıklık değildir.":
        "En bubbelsymbol med beteckning är källgeometri; ensam är den varken en fullständig axel eller ett fysiskt spann.",
    "Exploded line/text geometry creates drawing-internal scale hypotheses only. Independent physical references and region verification are still required.":
        "Geometri av upplösta linjer/texter skapar bara skalantaganden inom ritningen. Oberoende fysiska referenser och en granskning av området behövs fortfarande.",
    "Eğik / açılı kiriş çizgisi ({0:.1f}°)":
        "Sned / lutande balklinje ({0:.1f}°)",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığındadır; farkın yuvarlama, çizim hassasiyeti veya farklı ölçüm tanımından kaynaklandığı belirlenemiyor.":
        "Skillnaden ligger inom intervallet på en halv siffra som härleds ur anteckningens skrivprecision; det går inte att avgöra om den beror på avrundning, ritningsprecision eller en annan måttdefinition.",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığını aşıyor; bu farkın tasarım uyuşmazlığı olup olmadığı ayrıca doğrulanmadı.":
        "Skillnaden överstiger intervallet på en halv siffra som härleds ur anteckningens skrivprecision; om det är en inkonsekvens i projekteringen har inte verifierats separat.",
    "Farklı etiketli iki kaynak kiriş adayı, sınırlarından türetilen yarı genişlik zarfında T/L temas geometrisi gösteriyor. Bu yalnız geometrik bağlantıdır; fiziksel mesnet veya statik yeterlilik değildir.":
        "Två balkkandidater i källan med olika beteckningar visar T/L-kontaktgeometri inom halvbreddshöljet som härleds ur deras konturer. Detta är bara en geometrisk anslutning, inte ett fysiskt upplag eller bärförmåga.",
    "Fiziksel değerler seçili ölçek varsayımına çevrilmiştir; bu analiz tek başına bağımsız birim doğrulaması değildir.":
        "Fysiska värden omvandlas med valt skalantagande; denna analys är ensam ingen oberoende enhetsverifiering.",
    "Fiziksel doğrulama beyanı boolean olmalıdır":
        "Deklarationen om fysisk verifiering måste vara ett booleskt värde",
    "Fiziksel doğrulama beyanı için kaynak kalibrasyon referansları gereklidir.":
        "En deklaration om fysisk verifiering kräver kalibreringsreferenser från källan.",
    "Fiziksel mesafe":
        "Fysiskt avstånd",
    "Fiziksel mesafe hedef birimde temsil edilemiyor":
        "Det fysiska avståndet kan inte representeras i målenheten",
    "Fiziksel mesafe sıfırdan büyük olmalıdır":
        "Det fysiska avståndet måste vara större än noll",
    "Fiziksel minimum kesit ön kontrolü değerlendirilmedi; seçilen ölçek için yeterli ve çelişkisiz kanıt bulunmuyor. Ham geometri analizi bu uyarıdan bağımsızdır.":
        "Den fysiska förgranskningen av minsta sektion bedömdes inte; det finns inget tillräckligt och icke motsägande indicium för vald skala. Analysen av rågeometrin är oberoende av denna varning.",
    "Fiziksel ölçek güvenilir değil":
        "Fysisk skala inte tillförlitlig",
    "GUI kaynak görünürlüğü katman görünürlüğü ayarından; analiz girdisi ayrı rol seçimi ve WCS bölge politikasından belirlenir.":
        "Källans synlighet i gränssnittet styrs av lagrens synlighet; analysens indata av det separata rollvalet och WCS-områdesregeln.",
    "Genel katmandaki nesne kolon için yeterli aks ve tarama kanıtı taşımıyor; değerlendirme dışında bırakıldı.":
        "Objektet på det allmänna lagret har inte tillräckliga axel- och skrafferingsindicier för en pelare; det uteslöts från bedömningen.",
    "Geometri eşleşmesi aday kanıtıdır; KZ etiketi kaynak pafta ilişkisi, uç desteği ise fiziksel mesnet doğrulaması değildir.":
        "En geometrisk matchning är ett kandidatindicium; en KZ-beteckning är en relation inom källritningen och ändstöd är ingen verifiering av fysiskt upplag.",
    "Geometrik aralık yazılı iki kesit boyutundan biriyle sayısal olarak uyuşuyor; çizim yönü ve kesit eksenleri doğrulanmadığı için bunun genişlik olduğu çıkarılamaz.":
        "Det geometriska avståndet stämmer numeriskt med ett av de två skrivna sektionsmåtten; eftersom ritningsriktning och sektionsaxlar inte är verifierade kan man inte dra slutsatsen att det är bredden.",
    "Geometrik aralık, yazılı iki kesit boyutundan hiçbiriyle bu sayısal karşılaştırmada uyuşmuyor.":
        "I denna numeriska jämförelse stämmer det geometriska avståndet inte med något av de två skrivna sektionsmåtten.",
    "Geometrik eksen uzunluğu doğrulanamadı.":
        "Axelns geometriska längd kunde inte verifieras.",
    "Geometrik eşleştirme toleransları seçilen ölçek varsayımından türetilmiştir; birim çelişkisinde ham koordinatlardaki toleranslar fiziksel olarak güvenilir değildir.":
        "Toleranserna för geometrisk matchning härleds ur valt skalantagande; vid enhetskonflikt är toleranser i råa koordinater inte fysiskt tillförlitliga.",
    "Geometrik sınıf adayı ile aynı kodlu kaynak detay başlığı çelişiyor":
        "Den geometriska kandidatklassen motsäger källans detaljrubrik med samma kod",
    "Geometrik ön tarama: doğrulanmış sınır kalınlığı ({0:.1f} {1}) yazılım içi inceleme eşiğinin ({2:.1f} {3}) altında. Kat yüksekliği, fiziksel eleman türü, süneklik ve uygulanabilir yönetmelik koşulları bilinmediğinden bu bir perde sayımı veya yönetmelik ihlali değildir.":
        "Geometrisk förgranskning: den verifierade konturens tjocklek ({0:.1f} {1}) ligger under programmets interna kontrollgräns ({2:.1f} {3}). Eftersom våningshöjd, elementets fysiska typ, duktilitet och tillämpliga regelvillkor är okända är detta varken en väggräkning eller en regelöverträdelse.",
    "Gerçek geometrik çakışma tespit edildi.":
        "En verklig geometrisk överlappning upptäcktes.",
    "Geçersiz veya sayısal olarak ayırt edilemeyen eksen güvenilir geometri olarak raporlanmadı.":
        "En ogiltig eller numeriskt oskiljbar axel rapporterades inte som tillförlitlig geometri.",
    "Geçersiz şiddet: {0}":
        "Ogiltig allvarlighetsgrad: {0}",
    "Geçici DXF dosyası oluşturulamadı veya boş.":
        "Den tillfälliga DXF-filen kunde inte skapas eller är tom.",
    "Geçici DXF doğrulanamadı.":
        "Den tillfälliga DXF-filen kunde inte verifieras.",
    "Groups use overlapping text-rounding intervals and distinct source geometry. No mean is calculated; grouping is review support only, not calibration.":
        "Grupperna använder överlappande avrundningsintervall för text och olika källgeometrier. Inget medelvärde beräknas; grupperingen är bara ett granskningsstöd, ingen kalibrering.",
    "HATCH bileşik geometrisi mevcut ancak katmanı seçili kolon/perde bağlamında değil; aday olarak sınıflandırılmadı":
        "Det finns sammansatt HATCH-geometri men dess lager ingår inte i valt pelar-/väggsammanhang; den klassades inte som kandidat",
    "HATCH sınırı seçili kolon/perde katmanında değil; çoklu, eğri veya çözülemeyen sınır geometri adayı olarak kullanılmadı":
        "HATCH-konturen ligger inte på ett valt pelar-/vägglager; flerfaldig, krökt eller olöslig kontur användes inte som geometrisk kandidat",
    "HATCH sınırı tek kapalı, düzlemsel ve düz kenarlı ortogonal kontur olarak çözülemedi":
        "HATCH-konturen kunde inte lösas som en enda sluten, plan, ortogonal kontur med raka sidor",
    "HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "HATCH kunde inte verifieras som en enda plan, sluten rektangulär kontur",
    "HATCH çoklu path/iç boşluk içeriyor; birleşik kesit sınırı olarak yorumlanmadı":
        "HATCH innehåller flera vägar/inre hål; den tolkades inte som en sammansatt sektionskontur",
    "Ham WCS mesafesi hesaplanamadı":
        "Det råa WCS-avståndet kunde inte beräknas",
    "Ham WCS mesafesi sonlu ve sıfırdan büyük olmalıdır":
        "Det råa WCS-avståndet måste vara ändligt och större än noll",
    "Her aks etiketi profil değeri (balon_katmanı, metin_katmanı) ikilisi olmalıdır":
        "Varje värde i axelbeteckningsprofilen måste vara ett par (bubbellager, textlager)",
    "INSERT içindeki HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "HATCH inuti INSERT kunde inte verifieras som en enda plan, sluten rektangulär kontur",
    "INSERT içindeki seçili HATCH tek, kapalı ve düzlemsel dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "Vald HATCH inuti INSERT kunde inte lösas som en enda plan, sluten rektangulär kontur; ingen pelarkandidat togs fram.",
    "INSERT içindeki seçili geometrik nesne desteklenen doğrulanmış kolon sınırına çevrilemedi.":
        "Valt geometriskt objekt inuti INSERT kunde inte omvandlas till en verifierad pelarkontur som stöds.",
    "INSERT içindeki seçili geometrinin fiziksel kesit ölçüsü doğrulanamadı; kaynak nesne kolon ölçüsü olarak kullanılmadı.":
        "Det fysiska sektionsmåttet för vald geometri inuti INSERT kunde inte verifieras; källobjektet användes inte som pelarmått.",
    "INSERT içindeki seçili katman geometrisi bu analiz yolunda bağımsız kolon sınırı olarak çözümlenmedi.":
        "Geometrin på valt lager inuti INSERT löstes inte som en oberoende pelarkontur i denna analysväg.",
    "INSERT içindeki {0} nesnesi güvenle dönüştürülemedi":
        "Objektet {0} inuti INSERT kunde inte transformeras tillförlitligt",
    "INSERT kırpma durumu belirlenemedi; iç aks geometrisi dışlandı.":
        "INSERT:ens beskärningsstatus kunde inte avgöras; den inre axelgeometrin uteslöts.",
    "INSERT kırpma durumu güvenilir biçimde belirlenemedi; iç geometri okunmadı.":
        "INSERT:ens beskärningsstatus kunde inte avgöras tillförlitligt; den inre geometrin lästes inte.",
    "INSERT çocukları güvenle dönüştürülemedi: {0}":
        "INSERT:ens underobjekt kunde inte transformeras tillförlitligt: {0}",
    "INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; iç geometri dışlandı.":
        "INSERT:ens relation till analysområdet kunde inte beräknas; den inre geometrin uteslöts.",
    "INSUNITS is a metadata hypothesis. Candidate comparisons can expose local agreement or conflict, but cannot establish whether the header or the exploded annotation is physically correct.":
        "INSUNITS är ett metadataantagande. Jämförelser av kandidater kan visa lokal överensstämmelse eller konflikt men inte avgöra om huvudet eller den upplösta annoteringen är fysiskt riktig.",
    "JSON raporunda desteklenmeyen değer türü: {0}":
        "Värdetyp som inte stöds i JSON-rapporten: {0}",
    "JSON raporunda döngüsel veri yapısı desteklenmiyor":
        "Cykliska datastrukturer stöds inte i JSON-rapporten",
    "KOLON : {0} adet geometrik aday ({1} polyline/circle/line-loop + {2} modelspace HATCH + {3} blok) | açık->kapalı {4} | çakışık silinen {5} | geçersiz silinen {6} | çakışık blok (silinmedi) {7}":
        "PELARE : {0} geometriska kandidater ({1} polylinje/cirkel/linjeslinga + {2} HATCH i modellrymden + {3} block) | öppen->sluten {4} | överlappande borttagna {5} | ogiltiga borttagna {6} | överlappande block (ej borttagna) {7}",
    "Kalibrasyon aralığı sonlu değil":
        "Kalibreringsintervallet är inte ändligt",
    "Kalibrasyon geçersiz veya çelişkili ({0}); analiz yapılmadı. Referansları gözden geçirip kalibrasyonu yeniden hesaplayın.":
        "Kalibreringen är ogiltig eller motsägande ({0}); ingen analys gjordes. Kontrollera referenserna och beräkna kalibreringen på nytt.",
    "Kalibrasyon katsayısı sonlu ve pozitif olmalıdır":
        "Kalibreringsfaktorn måste vara ändlig och positiv",
    "Kalibrasyon referanslarının WCS noktaları seçili analiz bölgesinin dışında; başka plan/detay ölçeği bu bölgeye uygulanmadı. Bölge içinden yeniden kalibre edin.":
        "Kalibreringsreferensernas WCS-punkter ligger utanför valt analysområde; skalan från en annan plan/detalj tillämpades inte på detta område. Kalibrera om inom området.",
    "Kalibrasyon sayısal olarak tutarlı olsa bile referansların tümü birden fazla bağımsız fiziksel kaynakla kullanıcı tarafından doğrulanmış olarak işaretlenmedi; fiziksel ön kontrol yapılmadı.":
        "Även om kalibreringen är numeriskt konsekvent har användaren inte markerat alla referenser som verifierade av mer än en oberoende fysisk källa; ingen fysisk förgranskning gjordes.",
    "Kalibrasyon ölçeği 1 {0} = {1:.12g} ham birim; başlık birimi {2}, geometrik hipotez {3}. Kullanıcı kalibrasyonu açıkça seçildi; başlık birim/ölçek çelişkisi gizlenmedi.":
        "Kalibreringsskala 1 {0} = {1:.12g} råenheter; huvudets enhet {2}, geometriskt antagande {3}. Användarens kalibrering valdes uttryckligen; konflikten mellan huvudets enhet och skalan döljs inte.",
    "Kalibrasyon özeti kaynak referanslarıyla uyuşmuyor; yeniden hesaplayın.":
        "Kalibreringens sammanfattning stämmer inte med källreferenserna; beräkna den på nytt.",
    "Kapalı L kesit, tekil plan etiketi ve aynı bölgedeki açık perde detay başlığıyla eşleşen yön/ayna bağımsız kesit ailesiyle uyuşuyor; fiziksel uygunluk ayrı değerlendirilir":
        "Den slutna L-sektionen stämmer med en sektionsfamilj som är oberoende av riktning/spegling, kopplad till en entydig planbeteckning och en öppen detaljrubrik för vägg i samma område; fysisk överensstämmelse bedöms separat",
    "Kapalı dikdörtgenin doğrulanmış ham geometri oranı {0}; fiziksel eleman türü belirlenmedi":
        "Den slutna rektangelns verifierade förhållande i rågeometri är {0}; elementets fysiska typ har inte fastställts",
    "Kapalı dikdörtgenin {0}; fiziksel eleman türü belirlenmedi":
        "Sluten rektangel: {0}; elementets fysiska typ har inte fastställts",
    "Kapalı ortogonal birleşik kesit geometrisi doğrulandı; COLUMN/PERDE fiziksel türü belirlenmedi":
        "En sluten ortogonal sammansatt sektionsgeometri verifierades; den fysiska typen PELARE/VÄGG har inte fastställts",
    "Kapalı, düz kenarlı, basit ortogonal sınır; değerler ham çizim birimindedir":
        "Enkel, sluten, ortogonal kontur med raka sidor; värden i ritningens råenheter",
    "Kapalı, kompakt LINE döngüsünün içinde birden fazla olası aks etiketi bulundu.":
        "Flera möjliga axelbeteckningar hittades i den slutna, kompakta LINE-slingan.",
    "Kaynak KZ etiketinde kesit ölçüsü notu bulunmuyor.":
        "KZ-källbeteckningen har ingen anteckning om sektionsmått.",
    "Kaynak LINE uçları kapalı, konveks ve karşılıklı kenarları eşleşen bir çevrim oluşturuyor; tek karakterli/numaralı yazı çevrimin içinde. Bu kayıt sembol çevrimidir, kiriş değildir.":
        "Källans LINE-ändpunkter bildar en sluten, konvex slinga med motsatta sidor som stämmer; i slingan finns en text med ett tecken/nummer. Denna post är en symbolslinga, ingen balk.",
    "Kaynak LINE çifti etiketli kapalı aks-balonu çevriminin parçası; kiriş adayı olarak sunulmadı.":
        "Källans LINE-par ingår i en sluten axelbubbelslinga med beteckning; det presenterades inte som balkkandidat.",
    "Kaynak LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin parçası; kiriş sınıflandırılmadı.":
        "Källans LINE-par ingår i en sluten symbolslinga med upprepad axelbeteckning; det klassades inte som balk.",
    "Kaynak aks blokları okunurken analiz iptal edildi":
        "Analysen avbröts medan källans axelblock lästes",
    "Kaynak aks bulunamadı; akslar kolon merkezlerinden tahmin edildi.":
        "Inga källaxlar hittades; axlarna uppskattades från pelarcentrum.",
    'Kaynak aks bulunamadı; çizim mimari plan göründüğü için belirsiz adaylardan aks tahmin edilmedi.':
        'Ingen källaxel hittades; ritningen ser ut som en arkitektplan, så inga axlar uppskattades från dess osäkra kandidater.',
    "Kaynak aks etiketi güvenilir biçimde eşleştirilemedi.":
        "Källans axelbeteckning kunde inte matchas tillförlitligt.",
    "Kaynak aks geometrisi bulunamadı; kolon merkezi referansları kaynak aks sayısına veya açıklık hesabına katılmadı.":
        "Ingen källaxelgeometri hittades; pelarcentrumreferenser togs inte med i antalet källaxlar eller i spannberäkningen.",
    "Kaynak aks katmanındaki çizgi seçilen analiz bölgesinin dışında, fakat aynı plan için türetilen dar bağlam okuma alanında ve plan açıklığı boyunca uzanıyor. Geometri/etiket ilişkisi aday olarak saklandı; komşu planı dışlamak ve gerçek aksı doğrulamak için kaynak balon/etiket veya taşıyıcı hizası ayrıca incelenmeli.":
        "Linjen på källans axellager ligger utanför valt analysområde, men inom det smala läsområdet för sammanhang som härleds från samma plan, och sträcker sig längs planens spann. Relationen geometri/beteckning registrerades som kandidat; för att utesluta en grannplan och verifiera den verkliga axeln ska källans bubbla/beteckning eller de bärande elementens inriktning granskas separat.",
    "Kaynak aks ve aks tahmini için kolon bulunamadı":
        "Inga pelare hittades för källaxlar och axeluppskattning",
    "Kaynak akslar okunurken analiz iptal edildi":
        "Analysen avbröts medan källaxlarna lästes",
    "Kaynak geometri etikete göre doğrulanamadı.":
        "Källgeometrin kunde inte verifieras mot beteckningen.",
    "Kaynak geometrisinde sonlu olmayan koordinat var":
        "Källgeometrin innehåller en icke ändlig koordinat",
    "Perde rolüne seçilen katmanlardaki kapalı konturlar üzerindeki uç temasıdır; kolon rolü listesiyle aynı geometrik ölçüt kullanılır. Geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Açık çizgilerle çizilmiş perdelerin konturu yoktur ve aranmaz.":
        "Ändkontakter på de slutna konturerna i de lager som valts för väggrollen; samma geometriska kriterium som listan för pelarrollen. En geometrisk observation; den verifierar varken ett fysiskt upplag eller bärsystemets lämplighet. Väggar ritade med öppna linjer har ingen kontur och söks inte.",
    "Kaynak kapalı düşey kontur üzerindeki uç teması geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Bu liste yalnız kolon rolüne seçilen katmanlardaki konturları arar; perde rolündeki katmanlar aranmaz. Listede perde bulunmaması kiriş ucunun perdeye değmediği anlamına gelmez.":
        "Ändkontakten på den slutna vertikala källkonturen är en geometrisk iakttagelse; den verifierar varken fysiskt upplag eller bärverkets tillräcklighet. Listan söker bara konturer på lager som valts för rollen pelare; lager med rollen vägg genomsöks inte. Att en vägg saknas i listan betyder inte att balkänden inte når en vägg.",
    "Kaynak kesit ölçüleri tek bir standart mm/cm/m hipotezini desteklemiyor. Açık kullanıcı birimi yalnız analiz varsayımıdır; fiziksel ölçek doğrulanmadı.":
        "Källans sektionsmått stöder inte ett enda standardantagande mm/cm/m. Användarens uttryckliga enhet är bara ett analysantagande; den fysiska skalan verifierades inte.",
    "Kaynak sınır çizgileri aynı seçili katmanda değil.":
        "Källkonturlinjerna ligger inte på samma valda lager.",
    "Kaynak sınır çizgilerinin tamamı doğrudan modelspace geometrisi değil; INSERT bağlamı çözümlenemedi.":
        "Alla källkonturlinjer är inte direkt geometri i modellrymden; INSERT-sammanhanget löstes inte.",
    "Kaynak sınırın düzlemsel WCS uçları doğrulanamadı.":
        "Källkonturens plana WCS-ändpunkter kunde inte verifieras.",
    "Kaynak çevrim içindeki tekrar eden aks etiketi beam etiketi olarak kullanılmadı.":
        "Den upprepade axelbeteckningen i källslingan användes inte som balkbeteckning.",
    "Kesit ölçüsü doğrulanamadı":
        "Sektionsmått inte verifierat",
    "Kesit/detay bağlam yazısı var; plan üyeliği ve eleman tekrar ilişkisi doğrulanmadı":
        "Det finns en sammanhangstext för sektion/detalj; tillhörighet till planen och elementens upprepningsrelation har inte verifierats",
    "Kiriş adayı kaynak handle ile güvenilir biçimde eşleştirilemedi.":
        "Balkkandidaten kunde inte matchas tillförlitligt mot en källhandle.",
    "Kiriş adayı olarak sınıflandırılmadı.":
        "Inte klassad som balkkandidat.",
    "Kiriş analizi kullanıcı tarafından iptal edildi":
        "Balkanalysen avbröts av användaren",
    "Kiriş parçaları işlenirken analiz iptal edildi":
        "Analysen avbröts medan balksegmenten bearbetades",
    "Kiriş ucu kolon merkezine yakalandı (s_fark={0:.2f}, e_fark={1:.2f})":
        "Balkände fäst mot pelarcentrum (s_diff={0:.2f}, e_diff={1:.2f})",
    "Kiriş çakışma toleransı sonlu ve pozitif olmalıdır":
        "Balköverlappningstoleransen måste vara ändlig och positiv",
    "Kolon etiketi '{0}' ({1}), kullanıcı onaylı etiket ölçeği":
        "Pelarbeteckning '{0}' ({1}), beteckningsskala bekräftad av användaren",
    "Kolon hizalanması ve ek geometrik kayıtlar aday konumunu destekler; yapı aksı olarak bağımsız doğrulanmadı.":
        "Pelarnas inriktning och andra geometriska poster stöder kandidatläget; det har inte verifierats oberoende som konstruktionsaxel.",
    "Kolon ile kiriş veya perde katmanları çakışıyor; blok içindeki bazı adaylar kiriş/perde motoruna aktarılmadı.":
        "Pelarlagren överlappar balk- eller vägglagren; vissa kandidater i block skickades inte till balk-/väggmotorn.",
    "Kolon kısa kenar medyanı {0:.1f}, çizim cm değil (m/mm) olabilir.":
        "Medianen för pelarnas kortsida är {0:.1f}; ritningen är kanske inte i cm (m/mm).",
    "Kolon merkezi mesafesi sınır geometrisi veya birleşim topolojisi değildir; fiziksel uç desteği doğrulanmadı.":
        "Avståndet till pelarcentrum är varken konturgeometri eller knuttopologi; fysiskt ändupplag har inte verifierats.",
    "Kolon merkezi yakalama açık polyline sınırını sıfır uzunluğa indirecekti; kaynak WCS uçları analizde korundu.":
        "Fästning mot pelarcentrum skulle ha krympt den öppna polylinjekonturen till noll längd; källans WCS-ändpunkter behölls i analysen.",
    "Kolon merkezine analitik uç yakalama çizgiyi sıfır uzunluğa indiriyordu; ham XY uçları analizde korundu.":
        "Den analytiska fästningen av änden mot pelarcentrum krympte linjen till noll längd; råa XY-ändpunkter behölls i analysen.",
    "Kolon merkezlerinin koordinat grubu; kaynak yapı aksı doğrulaması değildir.":
        "Grupp av koordinater för pelarcentrum; ingen verifiering av en konstruktionsaxel i källan.",
    "Kolon ve perde sayıları geometri adaylarıdır, fiziksel eleman adedi değildir; tekil LINE perde sınırı kayıtları perde_sayisi alanına katılmaz":
        "Antalet pelare och väggar är geometriska kandidater, inte antal fysiska element; väggkonturer av enstaka LINE ingår inte i fältet perde_sayisi",
    "Kolon ölçüsü güvenilir biçimde doğrulanamadı; minimum kesit kontrolü yapılamadı.":
        "Pelarmåttet kunde inte verifieras tillförlitligt; kontrollen av minsta sektion kunde inte göras.",
    "Kolon ölçüsü {0} olduğundan minimum kesit kontrolü yapılamadı.{1}":
        "Pelarmåttet är {0}, så kontrollen av minsta sektion kunde inte göras.{1}",
    "Kullanıcı kalibrasyonu: 1 {0} = {1:.12g} ham CAD birimi. {2} farklı WCS referans aralığı; aralıkların kaynakça bağımsızlığı ayrıca doğrulanmadı. Koordinatlar ve motor geometrileri ham WCS biriminde kalır.":
        "Användarens kalibrering: 1 {0} = {1:.12g} råa CAD-enheter. {2} olika WCS-referensspann; spannens källoberoende har inte verifierats separat. Motorns koordinater och geometrier förblir i råa WCS-enheter.",
    "Kullanımdan kaldırıldı: katman adlandırması yönetmelik konusu değildir; eski raporların okunabilmesi için tutulur.":
        "Föråldrad: lagernamngivning är inget regelkrav; behålls för att äldre rapporter ska kunna läsas.",
    "KİRİŞ : {0} adet aday | çift çizgiden eksen {1} | tek çizgi {2} | uç yakalanan {3} | çakışık silinen {4} | sıfır boy silinen {5} | kolon dışı uç {6}":
        "BALK : {0} kandidater | axel från linjepar {1} | enstaka linje {2} | fäst ände {3} | överlappande borttagna {4} | noll längd borttagna {5} | ände utanför pelare {6}",
    "LINE uzunluğu ({0:.12g} ham birim) uç yakalama toleransından küçük/eşit; sıfır boy kabul edilmedi ve kaynak çizgi korundu.":
        "LINE:ens längd ({0:.12g} råenheter) är mindre än eller lika med toleransen för ändfästning; noll längd accepterades inte och källinjen behölls.",
    "MEASUREMENT başlığı farklı: DWG={0}, üretilen DXF={1}; fiziksel birim kararı değildir.":
        "MEASUREMENT-huvudet skiljer sig: DWG={0}, genererad DXF={1}; detta är inget beslut om fysisk enhet.",
    "Mekânsal bileşenler yalnız öneridir; kesişen/uzun geometri, yakın başlıksız çizimler ve blok içi üyelik insan veya açık bölge seçimi gerektirebilir.":
        "Rumsliga komponenter är bara förslag; korsande/lång geometri, närliggande ritningar utan rubrik och tillhörighet inuti block kan kräva en person eller ett uttryckligt områdesval.",
    "Metin kapsamı birden fazla yakın balonla örtüştüğü için etiket ilişkisi belirsiz bırakıldı.":
        "Beteckningens relation förblev osäker eftersom textens utsträckning överlappar flera närliggande bubblor.",
    "Metin yönü tek başına kullanılmadı; ilişki için eksen içi konum veya ölçüyle desteklenen uç yakınlığı da doğrulanmadı.":
        "Textriktningen användes inte ensam; för relationen verifierades varken ett läge på axeln eller en närhet till änden som stöds av ett mått.",
    "Mevcut geometri tek başına çift sınır kanıtı sağlamadı.":
        "Den befintliga geometrin gav ensam inget indicium på dubbel kontur.",
    "Mevcut geometrik koşulları sağlayan etiket/geometri ilişkisi tekil değil; kaynak etiketi doğrulanmadı.":
        "Relationen beteckning/geometri som uppfyller nuvarande geometriska villkor är inte entydig; källbeteckningen verifierades inte.",
    "Mevcut paralellik, genişlik ve örtüşme eşleştirmesi; fiziksel kiriş doğrulaması değildir.":
        "Nuvarande matchning genom parallellitet, bredd och överlappning; ingen fysisk balkverifiering.",
    "Modelspace TEXT; font konturu yaklaşık; INSERT/MTEXT/XCLIP ilişkileri çözümlenmedi.":
        "TEXT i modellrymden; ungefärlig teckenkontur; relationer INSERT/MTEXT/XCLIP inte lösta.",
    "Modelspace dışındaki layout ve çizim yöneticisi metadata'sı kopyalanmaz":
        "Layouter utanför modellrymden och ritningshanterarens metadata kopieras inte",
    "Mükerrer/silinen çizgi geometrik çakışması tespit edildi.":
        "En geometrisk överlappning av dubblerade/borttagna linjer upptäcktes.",
    "Nesne analiz penceresini kesiyor; tam içerme politikası nedeniyle kaynak geometrisi analize kopyalanmadı.":
        "Objektet korsar analysfönstret; enligt regeln om fullständigt innehåll kopierades dess källgeometri inte till analysen.",
    "Nested INSERT dönüşümü çözümlenemedi; kaynak nesne aday olarak dışlandı.":
        "Transformationen för en nästlad INSERT kunde inte lösas; källobjektet uteslöts som kandidat.",
    "No physical scale is inferred from this observation.":
        "Ingen fysisk skala härleds ur denna iakttagelse.",
    "Not değeri ile geometrik genişlik sayısal olarak aynı; bu tek başına fiziksel ölçüyü doğrulamaz.":
        "Anteckningens värde och den geometriska bredden är numeriskt lika; detta verifierar ensamt inte det fysiska måttet.",
    "Ortak düşey katmandaki sınır açık, eğri, kendini kesen veya düzlemsel ortogonal olmayan geometri olarak çözülemedi":
        "Konturen på det delade vertikala lagret kunde inte lösas; den är öppen, krökt, självkorsande eller inte plan ortogonal geometri",
    "Ortak katman INSERT geometrisi dönüştürülemedi: {0}":
        "INSERT-geometrin på det delade lagret kunde inte transformeras: {0}",
    "Ortak katman INSERT içindeki geometri güvenle dönüştürülemedi":
        "Geometrin inuti INSERT på det delade lagret kunde inte transformeras tillförlitligt",
    "Ortak katman geometrisi geçersiz INSERT ölçeği nedeniyle değerlendirilmedi":
        "Det delade lagrets geometri bedömdes inte på grund av ogiltig INSERT-skala",
    "Ortak katman iç içe INSERT geometrisi değerlendirilmedi":
        "Det delade lagrets nästlade INSERT-geometri bedömdes inte",
    "PAFTA_ACADSHARP_READER dosyası bulunamadı: {0}":
        "Filen PAFTA_ACADSHARP_READER hittades inte: {0}",
    "PERDE : {0} kapalı/outline geometri adayı | eksen {1}":
        "VÄGG : {0} slutna/kontur geometriska kandidater | axel {1}",
    "Paftanın başlıkları bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'). Bölge seçilmeden bulunan eleman sayıları detay ve tablo çizimlerini de içerebilir.":
        "Ritningens rubriker tyder på en detalj-/tabell-/utsättningsritning snarare än en formplan för ett våningsplan (t.ex. '{0}'). Utan valt område kan elementantalen även omfatta detalj- och tabellritningar.",
    "Paylaşılan belgede çizim kapsamı belirlenemedi; analiz durduruldu":
        "Ritningens omfattning kunde inte avgöras i det delade dokumentet; analysen stoppades",
    "Per-type modelspace and aggregate block-definition inventories are compared. A lower count for recognized geometric types blocks conversion. Aggregate counts do not prove per-block identity, coordinate, topology, INSERT-transform, or full DWG/DXF equivalence.":
        "Modellrymdens inventeringar per typ och de samlade inventeringarna av blockdefinitioner jämförs. Ett lägre antal igenkända geometrityper blockerar konverteringen. Samlade antal bevisar inte identitet per block, koordinater, topologi, INSERT-transformation eller full DWG/DXF-ekvivalens.",
    "Perde adayı en/boy oranı (uzun/kalınlık={0:.2f} < {1:.1f}) sınırının altında; eleman türü ek kanıtla belirlenmeli":
        "Väggkandidatens sidförhållande ligger under gränsen (längd/tjocklek={0:.2f} < {1:.1f}); elementtypen ska avgöras med ytterligare indicier",
    "Perde geometrisi kesin doğrulanamadı":
        "Väggens geometri kunde inte verifieras säkert",
    "Perde kalınlığı fiziksel eşiğe göre karşılaştırılmadı; ölçek çelişkili veya bağımsız fiziksel doğrulama için yetersiz.":
        "Väggtjockleken jämfördes inte med det fysiska gränsvärdet; skalan är motsägande eller otillräcklig för en oberoende fysisk verifiering.",
    "Plan bağlamı için analiz bölgesi belirtilmedi; kaynak etiket eşlemesi belirsiz bırakıldı.":
        "Inget analysområde angavs för planens sammanhang; matchningen av källbeteckningar förblev osäker.",
    "Plan başlığı veya iki yapısal etiket ailesi yalnız öneri düzeyinde plan kanıtı sağlıyor":
        "En planrubrik eller två familjer av konstruktionsbeteckningar ger planindicier endast på förslagsnivå",
    "Plan başlığı/taşıyıcı etiket aileleri ile kesit/detay başlığı aynı mekânsal bileşende; otomatik üyelik güvenli değil":
        "Planrubrik/familjer av konstruktionsbeteckningar och en sektions-/detaljrubrik finns i samma rumsliga komponent; en automatisk tillhörighet är inte säker",
    "Plan geometrisi bir taşıyıcı blok (INSERT) içinde; tüm pafta bölge analizindeki kuralla düzleştirilerek analiz edildi. Ölçü (DIMENSION) gibi desteklenmeyen türler eleman motorlarına aktarılmadı, aks ve etiket okuması kaynak paftadan yapıldı.":
        "Planens geometri ligger i ett bärarblock (INSERT); den löstes upp och analyserades med samma regel som områdesanalysen av hela ritningen. Typer som inte stöds, t.ex. måttsättning (DIMENSION), skickades inte till elementmotorerna; axlar och beteckningar lästes från källritningen.",
    "Plan kesit geometrisi, aynı çizimde birden fazla açık kolon/perde detay başlığında tekrarlanan tekil kesit sınıfıyla uyuşuyor; bu pafta içi sınıf kanıtıdır, fiziksel birim veya yönetmelik değerlendirmesi değildir":
        "Planens sektionsgeometri stämmer med en entydig sektionsklass som upprepas i mer än en uttrycklig detaljrubrik för pelare/vägg i samma ritning; detta är ett klassindicium inom ritningen, ingen bedömning av fysisk enhet eller regelverk",
    "Poligonun kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "Det kunde inte verifieras att polygonen är en balk; den behölls som kandidat.",
    "Polyline kapalı, düz kenarlı dikdörtgen olarak doğrulanamadı; kiriş adayı üretilmedi.":
        "Polylinjen kunde inte verifieras som en sluten rektangel med raka sidor; ingen balkkandidat togs fram.",
    "Referans kaynağı boş olamaz":
        "Referensens källa får inte vara tom",
    "Seçili WCS bölgesinde farklı DIMLFAC bağlamları var. Bu değerler fiziksel ölçeği kanıtlamaz; çizim planı ve detay bölgeleri ayrılmadan fiziksel ön kontrol güvenli sayılamaz.":
        "Det finns olika DIMLFAC-sammanhang i valt WCS-område. Dessa värden bevisar inte den fysiska skalan; fysisk förgranskning kan anses säker först när plan- och detaljområden har separerats.",
    "Seçili aks LINE koordinatları sonlu değil; geometri dışlandı.":
        "Koordinaterna för vald axel-LINE är inte ändliga; geometrin uteslöts.",
    "Seçili aks katmanındaki çizgi dışı geometri aks olarak yorumlanmadı.":
        "Icke linjär geometri på valt axellager tolkades inte som axel.",
    "Seçili analiz bağlamında tekil kaynak KZ etiketi eşleşmesi doğrulanamadı; INSERT içi metinler eşleştirilmedi.":
        "I valt analyssammanhang kunde ingen entydig matchning mot en KZ-källbeteckning verifieras; texter inuti INSERT matchades inte.",
    'Seçili analiz bağlamında yön, ortak sınır aralığı ve kesit şeridi koşullarını sağlayan tekil kiriş etiketi bulunamadı.':
        'Ingen entydig balketikett uppfyller villkoren för riktning, gemensamt kantintervall och tvärsnittsremsa i valt analysområde.',
    "Kaynak INSERT zincirinden WCS'ye taşınan etikette yön, katman ve tekil eşleşme koşulları sağlandı; ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        'Etiketten transformerad från källans INSERT-kedja till WCS uppfyller riktning, lager och entydig koppling; skalan och den fysiska balken är inte verifierade.',
    "Seçili analiz bölgesinde kesit/detay/merdiven/donatı bağlamı başlığı bulundu. Bu geometri otomatik olarak ana plan elemanı veya aynı kalibrasyon alanı sayılmadı; başlık ve WCS bağlamını inceleyip plan ile detayları ayrı analiz edin.":
        "En sammanhangsrubrik för sektion/detalj/trappa/armering hittades i valt analysområde. Denna geometri ansågs inte automatiskt vara ett huvudelement i planen eller samma kalibreringsområde; granska rubriken och WCS-sammanhanget och analysera plan och detaljer separat.",
    "Seçili düşey eleman katmanında LINE uçlarından basit, kapalı ve kendini kesmeyen kontur kuruldu; ortogonal olmayan geometri için fiziksel kesit veya eleman türü çıkarılmadı":
        "På valt lager för vertikala element byggdes en enkel, sluten och icke självkorsande kontur av LINE-ändpunkter; för icke ortogonal geometri härleddes varken fysisk sektion eller elementtyp",
    "Seçili düşey eleman katmanında LINE uçlarından topolojik olarak kapalı, düzlemsel ve basit bileşik kontur kuruldu; fiziksel eleman türü ayrıca doğrulanmadı":
        "På valt lager för vertikala element byggdes en topologiskt sluten, plan och enkel sammansatt kontur av LINE-ändpunkter; elementets fysiska typ verifierades inte separat",
    "Seçili katman ve bölgede KZ etiketleri var, ancak hiçbir ilişki doğrulanmadı.":
        "Det finns KZ-beteckningar på valt lager och område, men ingen relation verifierades.",
    "Seçili katmandaki HATCH tek, kapalı, düzlemsel ve doğrulanmış dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "HATCH på valt lager kunde inte lösas som en enda sluten, plan och verifierad rektangulär kontur; ingen pelarkandidat togs fram.",
    "Seçili katmandaki eski POLYLINE kapalı, düz kenarlı ve doğrulanmış dikdörtgen 2D kesit olarak çözülemedi.":
        "Den äldre POLYLINE på valt lager kunde inte lösas som en sluten, rakkantad och verifierad rektangulär 2D-sektion.",
    "Seçili katmandaki eğik LINE aks olarak sınıflandırılmadı.":
        "En lutande LINE på valt lager klassades inte som axel.",
    "Seçili kaynak katman ve analiz bölgesinde doğrudan modelspace KZ etiketi bulunamadı.":
        "Ingen direkt KZ-beteckning i modellrymden hittades på valt källager och analysområde.",
    "Seçili kiriş katmanında blok içi kaynak geometri bulundu; bu çağrı yolunda blok dönüşüm zinciri kiriş eşleştirmesine aktarılmadı.":
        "Källgeometri i block hittades på valt balklager; i denna anropsväg skickades blockens transformationskedja inte till balkmatchningen.",
    "Seçili kiriş katmanındaki HATCH sınırı otomatik olarak kiriş kabul edilmedi; çevrim, boşluk ve sınır ilişkisinin insan incelemesi gerekir.":
        "HATCH-konturen på valt balklager accepterades inte automatiskt som balk; slinga-, hål- och konturrelationer kräver mänsklig granskning.",
    "Seçili kiriş katmanındaki açık polyline iki noktalı, düzlemsel ve düz bir sınır olarak çözülemedi; kaynak geometri korundu.":
        "Den öppna polylinjen på valt balklager kunde inte lösas som en rak, plan kontur med två punkter; källgeometrin behölls.",
    "Seçili kolon katmanında doğrulanmış kesit; yapı türü adaydır":
        "Verifierad sektion på valt pelarlager; konstruktionstypen är en kandidat",
    "Seçili kolon katmanında iç içe INSERT geometrisi bulundu; dönüşüm zinciri bu analiz yolunda çözümlenmedi.":
        "Nästlad INSERT-geometri hittades på valt pelarlager; transformationskedjan löstes inte i denna analysväg.",
    "Seçili perde katmanındaki {0} nesnesi motor tarafından desteklenmiyor":
        "Objektet {0} på valt vägglager stöds inte av motorn",
    "Seçili planın dışında kalan kaynak aks geometrisi bağlamsal inceleme adayı olarak korundu; kaynak aks sayısına eklenmedi.":
        "Källans axelgeometri utanför vald plan behölls som sammanhangskandidat att granska; den lades inte till antalet källaxlar.",
    "Sonlu olmayan koordinat içeren LINE kiriş analizi dışında bırakıldı.":
        "En LINE med en icke ändlig koordinat uteslöts från balkanalysen.",
    "Sonlu olmayan koordinat içeren polyline kolon analizi dışında bırakıldı.":
        "En polylinje med en icke ändlig koordinat uteslöts från pelaranalysen.",
    "Sonlu olmayan yarıçaplı dairesel kolon geometrisi analiz dışında bırakıldı.":
        "Cirkulär pelargeometri med icke ändlig radie uteslöts från analysen.",
    "Sıfır veya geçersiz ölçekli INSERT perde geometrisine dönüştürülmedi":
        "En INSERT med noll eller ogiltig skala omvandlades inte till väggeometri",
    "Sıfır/negatif yarıçaplı dairesel kolon elendi (r={0})":
        "Cirkulär pelare med noll/negativ radie borttagen (r={0})",
    "Sıfıra yakın uzunluktaki aks katmanı LINE nesnesi dışlandı.":
        "En LINE på axellagret med nästan noll längd uteslöts.",
    "Sınır doğrulanmadı; perde türü belirlenmedi":
        "Konturen är inte verifierad; väggtypen har inte fastställts",
    "Sınır doğrulanmış dikdörtgen değil":
        "Konturen är ingen verifierad rektangel",
    "Taşıyıcı blok düzleştirilerek analiz edildi; çıktı kaynak dosyanın blok yapısını korumaz. Kaynak dosyadan farklı bir çıktı yolu verin.":
        "Bärarblocket analyserades upplöst; utdata behåller inte källfilens blockstruktur. Ange en utdatasökväg som skiljer sig från källfilen.",
    "Tek etiketli balona bağlı; aynı kaynak bağlamında başka aks çizgisiyle devam/kesişim kanıtı yok.":
        "Kopplad till en enda bubbla med beteckning; inget indicium på fortsättning/korsning med en annan axel i samma källsammanhang.",
    "Tek etiketli balonla sınırlı çizgi parçası tam kaynak aks sayılmadı; belirsiz geometri adayı olarak korundu.":
        "Ett linjesegment som begränsas av en enda bubbla med beteckning räknades inte som fullständig källaxel; det behölls som osäker geometrisk kandidat.",
    "Tek kolon merkezi ve ek geometrik/kaynak kanıtı yok; düşük kanıtlı referanstır.":
        "Ett enda pelarcentrum och inget annat geometriskt/källindicium; detta är en referens med svagt indicium.",
    "Tek çizgi perde sınır kalınlığını doğrulamıyor":
        "En enstaka linje verifierar inte väggkonturens tjocklek",
    "Tek çizginin kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "Det kunde inte verifieras att den enstaka linjen är en balk; den behölls som kandidat.",
    "Tekil K etiketi gövdesi ve aynı koridorda ölçülen sınır aralığıyla uyumlu ayrı kesit notu bulundu; kaynak çizgi ve metin ilişkisi inceleme adayıdır, fiziksel kiriş doğrulanmadı.":
        "En separat sektionsanteckning hittades som stämmer med kroppen hos en entydig K-beteckning och med det konturavstånd som mätts i samma korridor; relationen källinje/text är en kandidat att granska, den fysiska balken verifierades inte.",
    "Tekil LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin kenarlarıdır; kiriş sınıflandırılmadı.":
        "Det entydiga LINE-paret bildar sidorna i en sluten symbolslinga med upprepad axelbeteckning; det klassades inte som balk.",
    "Tekil kaynak KZ etiketi ilişkisi kurulmadığı için kesit notu geometrik genişlikle karşılaştırılmadı.":
        "Eftersom ingen entydig relation till en KZ-källbeteckning upprättades jämfördes sektionsanteckningen inte med den geometriska bredden.",
    "Tekrarlanan açık kaynak çizim topolojisi nedeniyle aday kesin geometrik kiriş olarak sunulmadı; geometri ve handlelar korundu.":
        "På grund av upprepad öppen topologi i källritningen presenterades kandidaten inte som säker geometrisk balk; geometri och handles behölls.",
    "Tekrarlanan paralel çizgi konumlarının bir ucu ortak tabana, diğer uçları yaklaşık doğrusal değişen sınıra oturuyor. Bu, eğik taşıyıcı sınırında farklı boyda nervür/ikincil çizgi örüntüsünü destekler; tek başına nervür veya fiziksel sınıf kanıtı değildir.":
        "En ände av de upprepade parallella linjepositionerna ligger på en gemensam bas, de andra på en kontur som varierar ungefär linjärt. Detta tyder på ett mönster av ribbor/sekundära linjer med varierande längd mot en sned upplagskontur; ensamt är det inget indicium på ribba eller fysisk klass.",
    "Tüm dosyadaki geometrik adaylar; kat/plan ayrımı yapılmadı":
        "Geometriska kandidater i hela filen; ingen uppdelning per våning/plan",
    "Tüm kayıtlar KalibrasyonReferansi olmalıdır":
        "Alla poster måste vara KalibrasyonReferansi",
    "UYARI: seçilen birim {0}, DXF başlığı {1}; birim doğrulanmadı":
        "VARNING: vald enhet {0}, DXF-huvud {1}; enheten är inte verifierad",
    "Uzun dikdörtgen ve kiriş bağlantısı var; tekil kaynak eleman etiketi bulunmadığından kolon/perde türü açık kaldı":
        "Långsträckt rektangel ansluten till en balk; utan entydig källbeteckning för elementet förblev typen pelare/vägg öppen",
    "Uzun kesit: kolon/perde türü için ek kanıt gerekli":
        "Långsträckt sektion: ytterligare indicier behövs för typen pelare/vägg",
    "Uçları uzak ({0:.2f} > {1}) açık kolon polyline'ı kapatılmadı":
        "Öppen pelarpolylinje med avlägsna ändar ({0:.2f} > {1}) slöts inte",
    "Uçları yakın ({0:.2f} <= {1}) açık kolon polyline'ı kapatıldı":
        "Öppen pelarpolylinje med närliggande ändar ({0:.2f} <= {1}) slöts",
    "WCS başlangıç ve bitiş koordinatları aynı olan sıfır boylu LINE elendi.":
        "LINE med noll längd och samma WCS-koordinater för start och slut borttagen.",
    "WCS koordinatı":
        "WCS-koordinat",
    "WCS noktaları aynı boyutta olmalıdır":
        "WCS-punkter måste ha samma dimension",
    "WCS noktası 2 veya 3 koordinat içermelidir":
        "En WCS-punkt måste innehålla 2 eller 3 koordinater",
    "XCLIP içeren INSERT aks geometrisi güvenle çözümlenemedi.":
        "Axelgeometri i INSERT med XCLIP kunde inte lösas tillförlitligt.",
    "XCLIP içeren INSERT bölgede çözülmez; iç içe INSERT en fazla 16 seviye açılır":
        "En INSERT med XCLIP löses inte i området; nästlade INSERT expanderas upp till 16 nivåer",
    "XCLIP içeren INSERT perde analizi dışında bırakıldı":
        "En INSERT med XCLIP uteslöts från vägganalysen",
    "XCLIP içeren ortak katman INSERT geometrisi değerlendirilmedi":
        "INSERT-geometri med XCLIP på det delade lagret bedömdes inte",
    "XCLIP sınırı çözümlenemediği için INSERT içindeki aks geometrisi okunmadı.":
        "Axelgeometrin inuti INSERT lästes inte eftersom XCLIP-konturen inte kunde lösas.",
    "XDATA ve özel nesne dictionary ilişkilerinin tamamı garanti edilmez":
        "Alla relationer för XDATA och anpassade objektordlistor garanteras inte",
    "XY plan izdüşümü sıfır olan fakat WCS uçları farklı LINE kiriş ekseni olarak işlenmedi; kaynak nesne korundu.":
        "En LINE med noll XY-planprojektion men olika WCS-ändpunkter behandlades inte som balkaxel; källobjektet behölls.",
    "Yakın etiket/ölçü notunun özgün kaynak handle ilişkisi doğrulanamadı.":
        "Relationen till den närliggande beteckningens/måttanteckningens ursprungliga källhandle kunde inte verifieras.",
    "Yakın ölçü notu ile doğrulanmış geometri çelişiyor; ilişki doğrulanmadı":
        "Den närliggande måttanteckningen motsäger den verifierade geometrin; relationen verifierades inte",
    "Yalnız ONERI durumundaki etiket ölçeği kalibrasyona çevrilebilir":
        "Endast en beteckningsskala i läget ONERI kan omvandlas till kalibrering",
    "Yalnız inceleme metriği; etiket eşleşmesi veya fiziksel kiriş kanıtı değildir.":
        "Endast kontrollmått; ingen beteckningsmatchning eller indicium på fysisk balk.",
    "Yalnız kayan nokta yuvarlaması: 8 koordinat ULP'si belirsizlik aralığının alt fiziksel mesafesine bölünür ve 8 katsayı ULP'si eklenir; çizim veya mühendislik toleransı değildir.":
        "Endast flyttalsavrundning: 8 ULP av koordinaten divideras med osäkerhetsintervallets nedre fysiska avstånd och 8 ULP av koefficienten läggs till; detta är ingen ritnings- eller ingenjörstolerans.",
    "Yalnız kayan-nokta sayısal gürültüsü seviyesindeki koordinatlar gruplandı; CAD yakınlık eşiği kullanılmadı.":
        "Endast koordinater på nivån av numeriskt flyttalsbrus grupperades; ingen CAD-närhetsgräns användes.",
    "Yalnızca {0} geometrik örnek var (en az {1} bağımsız kaynak ve bir doğrulanmış dikdörtgen gerekli)":
        "Endast {0} geometriska stickprov (minst {1} oberoende källor och en verifierad rektangel krävs)",
    "Yerel HATIL kesit notu ve paralel sınır genişliği uyumlu; geometrik kayıt hatıl bağlamı adayıdır, normal kat kirişi veya fiziksel eleman doğrulanmadı.":
        "Den lokala HATIL-sektionsanteckningen och den parallella konturens bredd stämmer; den geometriska posten är en kandidat i ett ringbalkssammanhang (hatıl), en vanlig bjälklagsbalk eller ett fysiskt element har inte verifierats.",
    "Yerel plan etiketi geometriyle ilişkilendirildi; kaynak detay başlığı kesin yapı türü vermiyor.":
        "Den lokala planbeteckningen kopplades till geometrin; källans detaljrubrik ger ingen säker konstruktionstyp.",
    "Yerel plan etiketi, aynı kodu taşıyan perde detay başlığıyla eşleşti; bu pafta içi sınıflandırma kanıtıdır, fiziksel doğrulama veya yönetmelik sonucu değildir.":
        "Den lokala planbeteckningen stämde med en detaljrubrik för vägg med samma kod; detta är ett klassningsindicium inom ritningen, varken fysisk verifiering eller regelresultat.",
    "aks tahmini : {0} adet kolon merkezinden türetildi; kaynak aks değildir ve doğrulanmamıştır":
        "axeluppskattning : härledd från {0} pelarcentrum; ingen källaxel och inte verifierad",
    "analiz bölgesi : {0} | politika: {1}":
        "analysområde : {0} | regel: {1}",
    "aynalanmış (negatif ölçekli) yerleşim":
        "speglade infogningar (negativ skala)",
    "birim : {0} | başlık $INSUNITS={1} ({2}) | karar kaynağı: {3} | durum: {4}":
        "enhet : {0} | huvud $INSUNITS={1} ({2}) | beslutskälla: {3} | status: {4}",
    "blockDefinitionCount is missing or invalid":
        "blockDefinitionCount saknas eller är ogiltig",
    "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez":
        "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez",
    "doğrulanmış dikdörtgen veya daire çapı örneği yok":
        "inga verifierade stickprov av rektangel eller cirkeldiameter",
    "aynı katmanlarda başka CAD gösterimiyle (eski POLYLINE, tarama veya dört çizgi) çizilmiş doğrulanmış kesitler {0} birimini destekliyor, polyline/daire kanıtı ise {1}; otomatik seçim yapılmadı":
        'verifierade sektioner ritade i en annan CAD-form på samma lager (äldre POLYLINE, skraffering eller fyra linjer) stöder enheten {0}, medan polylinje-/cirkelbeläggen anger {1}; inget automatiskt val gjordes',
    "doğrulanmış geometrik ölçüler farklı birim aralıklarına düşüyor; otomatik seçim yapılmadı":
        "verifierade geometriska mått faller i olika enhetsintervall; inget automatiskt val gjordes",
    "doğrulanmış geometrik ölçüler güvenilir aralığa uymuyor (medyan {0:.2f})":
        "verifierade geometriska mått passar inte i något tillförlitligt intervall (median {0:.2f})",
    "dwg_okuyucu yalnızca .dwg girdisi için kullanılabilir":
        "dwg_okuyucu kan bara användas för .dwg-indata",
    "düşey eleman adayları : {0} (kesin yapı türü değildir)":
        "vertikala elementkandidater : {0} (ingen säker konstruktionstyp)",
    "dışlanan nesneler : {0} | nedenler: {1}":
        "uteslutna objekt : {0} | orsaker: {1}",
    "en az 6":
        "minst 6",
    "entityCount is missing or invalid":
        "entityCount saknas eller är ogiltig",
    "fiziksel ön kontrol: {0}":
        "fysisk förgranskning: {0}",
    "geometri ve WCS koordinatları: ham CAD birimi":
        "geometri och WCS-koordinater: råa CAD-enheter",
    "geometrik eşleştirme ölçek uyarısı: {0}":
        "skalvarning för geometrisk matchning: {0}",
    "geometrik ve belirsiz aday toplamı":
        "totalt antal geometriska och osäkra kandidater",
    "geometrik ölçüler tutarlı bir birim aralığını desteklemiyor; otomatik seçim yapılmadı":
        "geometriska mått stöder inget konsekvent enhetsintervall; inget automatiskt val gjordes",
    "giriş : {0}":
        "indata : {0}",
    "kalibrasyon_sonucu KalibrasyonSonucu olmalıdır":
        "kalibrasyon_sonucu måste vara en KalibrasyonSonucu",
    "katman adı geometri nesnesi varlığını kanıtlamaz":
        "ett lagernamn bevisar inte att geometriska objekt finns",
    "kaynak aks geometrisi inceleme adayı: {0}; aks sayısına dahil değildir":
        "kandidat att granska för källaxelgeometri: {0}; inte medräknad i antalet axlar",
    "kaynak akslar: {0} LINE kaynak gözlemi | {1} benzersiz koordinat doğrultusu ({2} düşey, {3} yatay)":
        "källaxlar: {0} LINE-källiakttagelser | {1} unika koordinatriktningar ({2} lodräta, {3} vågräta)",
    "kaynak_belge yalnızca analiz bölgesi veya tek plan beyanıyla kullanılabilir":
        "kaynak_belge kan bara användas med ett analysområde eller en deklaration om enda plan",
    "kiriş adayları : {0} geometrik eşleşme | {1} belirsiz":
        "balkkandidater : {0} geometriska matchningar | {1} osäkra",
    "kiriş kanıtları: geometrik çift={0} | kaynak KZ eşleşmesi={1} | etiket belirsiz={2} | uç desteği belirsiz={3} | fiziksel kiriş doğrulandı={4}":
        "balkindicier: geometriskt par={0} | KZ-källmatchning={1} | osäker beteckning={2} | osäkert ändupplag={3} | verifierad fysisk balk={4}",
    "missing block or invalid scale":
        "block saknas eller ogiltig skala",
    "modelspaceTypeCounts does not reconcile with entityCount":
        "modelspaceTypeCounts stämmer inte med entityCount",
    "motor aday sayaçları: kolon={0} | perde={1} (bağımsız motor sonuçları; tekil eleman sayısı değildir)":
        "motorns kandidaträknare: pelare={0} | vägg={1} (oberoende motorresultat; inget entydigt elementantal)",
    "not: kiris_sayisi ve guvenilir_kiris_sayisi fiziksel kiriş adedi değildir.":
        "obs: kiris_sayisi och guvenilir_kiris_sayisi är inte antal fysiska balkar.",
    "olcek_modeli bir OlcekModeli olmalıdır":
        "olcek_modeli måste vara en OlcekModeli",
    "ortak katman bileşik kesit inceleme adayları: {0} (geometrik şekil kaydı; fiziksel perde türü doğrulanmadı)":
        "kandidater att granska för sammansatt sektion på delat lager: {0} (geometrisk formpost; fysisk väggtyp inte verifierad)",
    "perde sınırı olarak incelenen tekil LINE kaydı: {0} (fiziksel perde sayısına dahil edilmedi; tek/çift sınır çizgileri belirsizdir)":
        "enstaka LINE-post verifierad som väggkontur: {0} (ingår inte i fysiskt väggantal; enkla/dubbla konturlinjer är osäkra)",
    "reader protocolVersion={0!r}; required version is 1":
        "läsarens protocolVersion={0!r}; krävd version är 1",
    "source modelspace/block entity type inventories are missing":
        "inventeringar av objekttyper i källans modellrymd/block saknas",
    "sınır sonlu değil":
        "icke ändlig kontur",
    "sınır yok":
        "ingen kontur",
    "tekil dikey geometri: {0} aday (kesin yapı elemanı adedi değildir)":
        "entydig vertikal geometri: {0} kandidater (inget säkert antal bärande element)",
    "yan süreç rapor üretmedi":
        "hjälpprogrammet gav ingen rapport",
    "yeterli geometri {0} birimini destekliyor; başlıkla çelişki otomatik çözülemedi":
        "tillräcklig geometri stöder enheten {0}; konflikten med huvudet löstes inte automatiskt",
    "yönetmelik profili : {0} (deneysel; Avrupa paftasıyla doğrulanmadı)":
        "regelprofil : {0} (experimentell; inte validerad på en europeisk ritning)",
    "{0} adet kolonsuz aks kesişimi tespit edildi":
        "{0} axelkorsningar utan pelare upptäcktes",
    "{0} adı {1} bağlamına işaret ediyor; otomatik geometri katmanı seçilmedi.":
        "Namnet {0} pekar på sammanhanget {1}; inget geometrilager valdes automatiskt.",
    "{0} birden fazla kategoriyle eşleşiyor: {1}":
        "{0} matchar mer än en kategori: {1}",
    "{0} bloğunda sıfır ölçek bulundu, hayalet kolon oluşturulmadı":
        "Nollskala hittades i blocket {0}; ingen spökpelare skapades",
    "{0} bloğunda sıfır ölçek bulundu.":
        "Nollskala hittades i blocket {0}.",
    "{0} bloğunda {1} {2}; geometri dönüşümle doğru okunur.":
        "Block {0}: {1} {2}; geometrin läses korrekt via transformationen.",
    "{0} bloğunda çakışık geometri tespit edildi":
        "Överlappande geometri upptäcktes i blocket {0}",
    "{0} contains invalid entity counts":
        "{0} innehåller ogiltiga objektantal",
    "{0} kategorisinde tanınan katman yok.":
        "Inget lager i kategorin {0} kändes igen.",
    "{0} katman otomatik tanınamadı.":
        "{0} lager kunde inte kännas igen automatiskt.",
    "{0} katmanında yalnız metin/ölçülendirme nesneleri var; otomatik geometri katmanı seçilmedi.":
        "Lagret {0} innehåller bara texter/måttsättning; inget geometrilager valdes automatiskt.",
    "{0} kiriş ucu kolon merkezine bağlanmadı":
        "{0} balkändar anslöts inte till ett pelarcentrum",
    "{0} kirişle ilişkili olabilir; katman adı tek başına otomatik seçim için yeterli değil.":
        "{0} kan gälla balkar; lagernamnet ensamt räcker inte för ett automatiskt val.",
    "{0} sonlu sayı olmalıdır":
        "{0} måste vara ett ändligt tal",
    "Çakışık dairesel kolon elendi":
        "Överlappande cirkulär pelare borttagen",
    "Çakışık kiriş çizgisi elendi":
        "Överlappande balklinje borttagen",
    "Çakışık kolon polyline'ı elendi":
        "Överlappande pelarpolylinje borttagen",
    "Çizim birimi güvenilir biçimde belirlenemedi: {0}{1}. Analiz yapılmadı. DXF $INSUNITS başlığını doğrulayın veya birimi açıkça seçin (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).":
        "Ritningens enhet kunde inte avgöras tillförlitligt: {0}{1}. Ingen analys gjordes. Kontrollera DXF-huvudet $INSUNITS eller välj enheten uttryckligen (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).",
    "Çizim içi kesit ölçüleri: kullanıcı doğrulamalı proje ölçeği; bağımsız fiziksel doğrulama ve {0} uygunluk sonucu değildir.":
        "Sektionsmått inom ritningen: projektskala verifierad av användaren; varken oberoende fysisk verifiering eller resultat av överensstämmelse {0}.",
    "Ölçek dönüşümü temsil edilebilir aralığın dışında":
        "Skalomvandlingen ligger utanför det representerbara området",
    "Ölçek katsayısı analiz aralığında temsil edilebilir olmalıdır":
        "Skalfaktorn måste kunna representeras i analysområdet",
    "Ölçek katsayısı analiz eşiklerinde temsil edilebilir olmalıdır":
        "Skalfaktorn måste kunna representeras vid analysens gränsvärden",
    "Ölçek katsayısı sonlu ve pozitif olmalıdır":
        "Skalfaktorn måste vara ändlig och positiv",
    "Ölçek çelişkisi saptanmadı; boyut bulguları koşullu ön taramadır, fiziksel eleman sınıfı veya yönetmelik uygunluğu doğrulamaz.":
        "Ingen skalkonflikt upptäcktes; måttiakttagelserna är en villkorad förgranskning och verifierar varken elementets fysiska klass eller överensstämmelse med regelverk.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Förgranskning: den verifierade cirkulära konturens diameter ({0:.1f} {1}) är mindre än värdet {2:.1f} {3} som EN 1998-1:2004 5.5.1.2.2 anger för primära seismiska pelare i duktilitetsklass DCH. Elementets fysiska klass, duktilitetsklass och avsnittets tillämplighet kan inte avgöras från denna ritning; detta är ingen iakttagelse om bristande överensstämmelse.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Förgranskning: den verifierade cirkulära konturens diameter ({0:.1f} {1}) är mindre än värdet {2:.1f} {3} som TBDY 2018 7.3.1.1 (Turkiets jordbävningsföreskrifter för byggnader) anger för pelare med hög duktilitetsnivå. Elementets fysiska klass, duktilitetsnivå och avsnittets tillämplighet kan inte avgöras från denna ritning; detta är ingen iakttagelse om bristande överensstämmelse.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Förgranskning: den verifierade rektangulära konturens kortsida ({0:.1f} {1}) är mindre än värdet {2:.1f} {3} som EN 1998-1:2004 5.5.1.2.2 anger för primära seismiska pelare i duktilitetsklass DCH. Elementets fysiska klass, duktilitetsklass och avsnittets tillämplighet kan inte avgöras från denna ritning; detta är ingen iakttagelse om bristande överensstämmelse.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Förgranskning: den verifierade rektangulära konturens kortsida ({0:.1f} {1}) är mindre än värdet {2:.1f} {3} som TBDY 2018 7.3.1.1 (Turkiets jordbävningsföreskrifter för byggnader) anger för pelare med hög duktilitetsnivå. Elementets fysiska klass, duktilitetsnivå och avsnittets tillämplighet kan inte avgöras från denna ritning; detta är ingen iakttagelse om bristande överensstämmelse.",
    "Özel ölçek tek fiziksel referansa dayanıyor; bağımsız ikinci referansla tutarlılık kontrolü yok.":
        "Den anpassade skalan bygger på en enda fysisk referens; det finns ingen konsekvenskontroll mot en andra oberoende referens.",
    "çıkış : {0}":
        "utdata : {0}",
    "ölçülen oran 6.0 ±0.001: tam 6 kabul edildi (TBDY 2018 7.6.1.2 \"en az altı\")":
        "uppmätt förhållande 6.0 ±0.001: tolkat som exakt 6 (TBDY 2018 7.6.1.2, Turkiets jordbävningsföreskrifter för byggnader: ”minst sex”)",
    "özel ölçek: 1 {0} = {1:.12g} ham CAD birimi | durum: {2} | referans: {3} (farklı WCS aralığı: {4}; kaynakların bağımsızlığı doğrulanmadı)":
        "anpassad skala: 1 {0} = {1:.12g} råa CAD-enheter | status: {2} | referenser: {3} (olika WCS-spann: {4}; källoberoende inte verifierat)",
    "İki kaynak sınır çizgisinin ortak boyuna aralığı ve genişliği doğrulanamadı.":
        "Det gemensamma längdintervallet och bredden för de två källkonturlinjerna kunde inte verifieras.",
    "İsteğe bağlı ACadSharp yan süreci bulunamadı. Araç paketini derleyin veya PAFTA_ACADSHARP_READER ile çalıştırılabilir dosya/DLL yolunu belirtin.":
        "Det valfria hjälpprogrammet ACadSharp hittades inte. Bygg verktygspaketet eller ange sökvägen till den körbara filen/DLL:en med PAFTA_ACADSHARP_READER.",
    "İç içe INSERT geometrisi perde analizine katılmadı":
        "Nästlad INSERT-geometri togs inte med i vägganalysen",
    "İç içe INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; geometri dışlandı.":
        "Den nästlade INSERT:ens relation till analysområdet kunde inte beräknas; geometrin uteslöts.",
    "… {0} ek okuyucu bildirimi":
        "… ytterligare {0} läsarmeddelanden",
    "kolon katmanlarında yalnız dört ayrı çizgiden oluşan {0} dikdörtgen var (polyline, daire veya tarama yok); kısa kenar medyanı {1:g} çizim birimi: mm ise {2:g} cm, cm ise {3:g} cm, m ise {4:g} cm. Çizgi dikdörtgenleri birimi tek başına belirlemez; kolonlar sembol olarak çizilmiş de olabilir":
        "pelarlagren innehåller bara {0} rektanglar av fyra lösa linjer (varken polylinje, cirkel eller skraffering); kortsidans median {1:g} ritningsenheter: {2:g} cm om mm, {3:g} cm om cm, {4:g} cm om m. Linjerektanglar avgör inte enheten på egen hand; pelarna kan också vara ritade som symboler",
    " (hepsi aynı ölçüde)":
        " (alla lika stora)",
    "Aynı katmandaki dikdörtgen kolonların kısa kenar medyanının dörtte birinden küçük {0} daire kolon sayılmadı (işaret noktası veya donatı çizimi gibi); kaynak nesneler korundu.":
        "{0} cirklar mindre än en fjärdedel av medianen av kortsidan hos rektangulära pelare på samma lager räknades inte som pelare (ritade som markeringspunkter eller stänger); källobjekten behölls.",
    " Seçili bölgede yeterli kolon etiketi yok; ölçek paftanın tamamındaki kolon etiketlerinden okundu, bölgedeki kolonlar aynı ölçeği doğruluyor.":
        " Det valda området har för få pelarbeteckningar; skalan lästes från pelarbeteckningarna på hela ritningen och pelarna i området bekräftar den.",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; en/boy oranı {1}; yalnız geometrik aday":
        "Lika långa öppna parallella linjer i väggens lager; elementbeteckning ({0}) med matchande avstånd i remsan; förhållande {1}; endast geometrisk kandidat",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; oran geometrik perde adaylığı için {1}":
        "Lika långa öppna parallella linjer i väggens lager; elementbeteckning ({0}) med matchande avstånd i remsan; förhållande för en geometrisk väggkandidat {1}",
    "Perde katmanı perde etiketlerinden seçildi: {0} ({1}/{2} etiket, etiketin iki ölçüsü çizgi çiftiyle eşleşti)":
        "Väggens lager valt utifrån väggbeteckningarna: {0} ({1}/{2} beteckningar; båda måtten i beteckningen stämde med ett linjepar)",
    "TBDY":
        "TBDY (Turkiets jordbävningsföreskrifter för byggnader)",
    "EN 1998-1":
        "EN 1998-1 (Eurokod 8)",
    'Birim geometriden otomatik {0} seçildi, ancak kolon yazıları başka bir ölçek gösteriyor: {1} ({2} eşleşme). Ölçüler yazılı kesitlerle uyuşmuyor olabilir; bildiğiniz bir ölçüyle doğrulayın.':
        'Enheten valdes automatiskt från geometrin som {0}, men pelarnas etiketter anger en annan skala: {1} ({2} träffar). Måtten kanske inte stämmer med de skrivna tvärsnitten; kontrollera mot ett känt mått.',
    'Kolon yazıları paftada birden çok çizim ölçeği gösteriyor. Birim geometriden otomatik {0} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.':
        'Pelarnas etiketter anger mer än en ritningsskala på den här ritningen. Enheten valdes automatiskt från geometrin som {0}; delar ritade i en annan skala mäts fel. Välj en enda plan som analysområde.',
    'Aday, bütün başlıkları kesit ya da görünüş adı olan bir çizimin içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'Kandidaten ligger i en ritning vars alla rubriker anger sektioner eller fasader; den bekräftades inte som balk i planritningen. Källgeometrin togs inte bort.',
    'Aday, kot işaretleri yükseklikleriyle orantılı duran bir düşey görünüşün (kesit ya da cephe) içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'Kandidaten ligger i en vertikal vy (sektion eller fasad) vars plushöjder står på höjder som är proportionella mot sina värden; den bekräftades inte som balk i planritningen. Källgeometrin togs inte bort.',
    '{0} nesnenin uzunluğu sıfır ya da sonlu olmayan ekstrüzyon vektörü (0, 0, 1) kabul edildi; kaynak dosya değiştirilmedi':
        'Extrusionsvektorn med längden noll eller icke-ändliga värden för {0} objekt antogs vara (0, 0, 1); källfilen ändrades inte',
    'Görünmez işaretli {0} nesne analiz dışında bırakıldı ve hiçbir eleman sayımına katılmadı':
        '{0} objekt markerade som osynliga lämnades utanför analysen och ingår inte i någon elementräkning',
    'Blok kırpma (XCLIP) sınırının tamamen dışında kalan kolon geometrisi çizimde görünmez; sayılmadı.':
        'Pelargeometri som ligger helt utanför blockets beskärningsgräns (XCLIP) syns inte i ritningen; den räknades inte.',
    'Kolon geometrisi blok kırpma (XCLIP) sınırını kesiyor; görünen kısmı belirsiz olduğundan kolon olarak sayılmadı.':
        'Pelargeometrin korsar blockets beskärningsgräns (XCLIP); den synliga delen är osäker och den räknades därför inte som pelare.',
    'Blok kırpma (XCLIP) sınırı güvenilir biçimde çözülemedi; bu bloktaki geometri için kesin kolon sonucu üretilmedi.':
        'Blockets beskärningsgräns (XCLIP) kunde inte lösas tillförlitligt; inget säkert pelarresultat togs fram för geometrin i detta block.',
    "Hükmün kaynağı ve sayısı birincil metinden doğrulanmadı; kontrol etkin değil.":
        "Bestämmelsens källa och värde har inte verifierats i en primärtext; kontrollen är inte aktiv.",
    "Profil, deprem tasarım hükümlerinin bu ülkede uygulanmadığını belirtiyor.":
        "Profilen anger att regler för seismisk dimensionering inte tillämpas i detta land.",
    "Hüküm {0} için; eleman sınıfı {1}.":
        "Bestämmelsen gäller {0}; elementets klass är {1}.",
    "Hüküm bu geometri türü için değil ({0}).":
        "Bestämmelsen gäller inte denna geometrityp ({0}).",
    "Hüküm {0} = {1} için; verilen değer {2}.":
        "Bestämmelsen gäller för {0} = {1}; angivet värde är {2}.",
    "Eksik girdi: {0}.":
        "Indata saknas: {0}.",
    "Plan kesitindeki ölçünün eşikle karşılaştırılmasıdır; yönetmelik uygunluk kararı değildir.":
        "En jämförelse av planmåttet med gränsvärdet; inget beslut om överensstämmelse med regelverk.",
    "Geometrik ön taramadır: SCA yönetmelik uygunluk kararı vermez, statik hesap yapmaz.":
        "Geometrisk förgranskning: SCA beslutar inte om överensstämmelse med regelverk och utför inga bärverksberäkningar.",
    "Düşey elemanlar {0} ayrık çizim kümesinde toplanıyor (eleman adetleri: {1}). Sayım bütün kümeleri kapsar; tek bir kat planı bekleniyorsa bölge seçerek yeniden analiz edin.":
        "De vertikala elementen bildar {0} åtskilda ritningsgrupper (antal element: {1}). Räkningen omfattar alla grupper; om en enda planritning förväntas, välj ett område och analysera igen.",
    "Küme {0} ile küme {1} aynı eleman düzenini farklı ölçekte gösteriyor (ölçek oranı {2}): bir plan ile büyütülmüş ya da küçültülmüş kopyası olabilir. Eleman silinmedi; iki küme de sayıma dahildir.":
        "Grupp {0} och grupp {1} visar samma elementuppställning i olika skala (skalförhållande {2}): möjligen en plan och dess förstorade eller förminskade kopia. Inget element togs bort; båda grupperna räknas.",
    "Aynı eleman düzeni {0} kümede aynı ölçekte tekrarlanıyor (kümeler: {1}; küme başına {2} eleman). Ayrı çizilmiş kat planları, aynı planın kopyaları ya da tek yapının eş blokları olabilir. Eleman silinmedi; bütün kümeler sayıma dahildir.":
        "Samma elementuppställning upprepas i samma skala i {0} grupper (grupper: {1}; {2} element vardera). Det kan vara separat ritade planritningar, kopior av samma plan eller likadana block i en och samma byggnad. Inget element togs bort; alla grupper räknas.",
    "{0} düşey elemanı öbürlerinden ayıran boşluk ayrım eşiğinin tam üstünde (boşluk {1}, eşik {2} çizim birimi): sayısal hata payı içinde karar verilemedi. Elemanlar aynı kümede bırakıldı.":
        "Avståndet som skiljer {0} vertikala element från de övriga ligger exakt på separationströskeln (avstånd {1}, tröskel {2} ritningsenheter): det gick inte att avgöra inom avrundningsfelet. Elementen lämnades i samma grupp.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitin kenar oranıyla ({3}) uyuşmuyor. Etiket ile eleman ilişkisi yakınlığa dayanır; geometri değiştirilmedi.":
        "Tvärsnittsetiketten \"{0}\" ({1}/{2}) stämmer inte med sidförhållandet hos det ritade tvärsnittet ({3}). Etiketten är kopplad till elementet genom närhet; geometrin ändrades inte.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitle ({3}/{4} çizim birimi) aynı oranda ama farklı büyüklükte: kesit, çizimin uyumlu etiketlerine göre {5} kat çizilmiş. Büyütülmüş ya da küçültülmüş bir detay olabilir; etiket ile eleman ilişkisi yakınlığa dayanır, geometri değiştirilmedi.":
        "Tvärsnittsetiketten \"{0}\" ({1}/{2}) har samma proportioner som det ritade tvärsnittet ({3}/{4} ritningsenheter) men en annan storlek: tvärsnittet är ritat {5} gånger den storlek som ritningens överensstämmande etiketter anger. Det kan vara en förstorad eller förminskad detalj; kopplingen mellan etikett och element bygger på närhet, geometrin ändrades inte.",
    " Çizimde blok içine yazılmış {0} kesit etiketi var; etiketten ölçek önerisi blok içindeki yazıları kullanmaz (desteklenmiyor), bu yüzden etiketlerden ölçek önerilemedi.":
        " Ritningen har {0} tvärsnittsetiketter skrivna inuti block; skalförslaget från etiketter använder inte texter inuti block (stöds inte), därför kunde ingen skala föreslås utifrån etiketterna.",
    "{0} kesit etiketi yanındaki elemanın kesitiyle uyuşmuyor, ancak bu kodların ({1}) tespit edilen elemanlara ait olduğu gösterilemedi: etiketlerin ait olduğu elemanlar tespit edilmemiş olabilir. Hiçbir eleman adlandırılmadı.":
        "{0} tvärsnittsetiketter stämmer inte med tvärsnittet hos elementet intill, men det gick inte att visa att dessa koder ({1}) hör till detekterade element: elementen de beskriver kan ha missats. Inget element pekades ut.",
    "{0} kesit etiketi çizilen ölçülerden ortak bir çarpanla ayrılıyor (etiket cm / çizim birimi = {1}; seçili birime göre beklenen {2}). Birim ya da ölçek seçimi ya da etiketler hatalı olabilir.":
        "{0} tvärsnittsetiketter avviker från de ritade måtten med en gemensam faktor (etikett-cm per ritningsenhet = {1}; förväntat {2} för vald enhet). Valet av enhet eller skala, eller etiketterna, kan vara fel.",
    "Aynı düşey eleman konturu birden çok kez çizilmiş: konturlar çizim toleransı içinde çakışıyor. Eleman silinmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Samma kontur för ett vertikalt element är ritad flera gånger: konturerna sammanfaller inom rittoleransen. Inget element togs bort; varje kontur står kvar som en egen kandidat i räkningen.",
    "Düşey eleman konturları planda üst üste biniyor (kaydırılmış ya da döndürülmüş aynı kontur, iç içe ya da kısmen örtüşen konturlar). Eleman silinmedi ya da birleştirilmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Konturer för vertikala element överlappar varandra i plan (samma kontur förskjuten eller vriden, en kontur inuti en annan eller konturer som delvis överlappar). Inget element togs bort eller slogs ihop; varje kontur står kvar som en egen kandidat i räkningen.",
    "{0} düşey eleman adayının {1} tanesi {2} grupta üst üste biniyor. Adaylar en az {3}, en çok {0} ayrı elemanı gösterir; sayım satırları aday sayısını verir.":
        "{1} av de {0} kandidaterna för vertikala element överlappar varandra i {2} grupper. Kandidaterna motsvarar minst {3} och högst {0} separata element; räkneraderna anger antalet kandidater.",
    "{0} düşey eleman çiftinin planda örtüşüp örtüşmediği karara bağlanamadı (konturu doğrulanmayan eleman: {1}; tolerans elemandan büyük: {2}; derinlik belirlenemedi: {3}). Bu çiftler sayım aralığına katılmadı.":
        "För {0} par av vertikala element gick det inte att avgöra om de överlappar varandra i plan (element utan verifierad kontur: {1}; tolerans större än elementet: {2}; djup inte bestämt: {3}). Dessa par ingår inte i räkneintervallet.",
    'Kolon katmanında ({0}) perde oranında {1} açık çizgi çifti bulundu; etiket okunmadan, yalnız geometriyle perde adayı sayıldı':
        'På pelarlagret ({0}) hittades {1} öppna linjepar med väggproportion; de räknades som väggkandidater enbart av geometrin, utan att någon etikett lästes',
    'Kolon katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Två parallella kantlinjer på pelarlagret: avståndet är en väggtjocklek, den gemensamma längden har väggproportion och en ände står mot ett vertikalt element; utan etikett, endast geometrisk väggkandidat, byggnadstyp/normuppfyllelse ej verifierad',
    'Kolon kalemiyle çizilmiş kiriş katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Två parallella kantlinjer på ett balklager ritat med pelarnas penna: avståndet är en väggtjocklek, den gemensamma längden har väggproportion och en ände står mot ett vertikalt element; utan etikett, endast geometrisk väggkandidat, konstruktionstyp/normöverensstämmelse ej verifierad',
    'Kiriş katmanı {0} kolon konturlarıyla aynı kalemle (renk ve çizgi kalınlığı) çizilmiş, öbür kiriş katmanı daha ince: bu katmanda perde oranındaki {1} çizgi çifti etiket okunmadan perde adayı sayıldı, bunlardan çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        'Balklagret {0} är ritat med pelarkonturernas penna (färg och linjetjocklek) och det andra balklagret med en tunnare: {1} linjepar med väggproportion på detta lager räknades som väggkandidater utan att etiketter lästes, och de {2} balkkandidater de gav togs bort ur balklistan',
    'Kolon katmanı adıyla bulunamadı; kesit ölçüsündeki kapalı konturların çoğu {0} katmanında ({1}/{2}). Bu katman kolon katmanı olarak okundu; etiket kullanılmadı.':
        'Inget pelarlager hittades efter namn; de flesta slutna konturer i tvärsnittsstorlek ligger på lager {0} ({1}/{2}). Det lagret lästes som pelarlager; ingen etikett användes.',
    'Kiriş katmanı adıyla bulunamadı; kolonlara dayanan çizgilerin çoğu {0} katmanında ({1}/{2}). Bu katman kiriş katmanı olarak okundu; etiket kullanılmadı.':
        'Inget balklager hittades efter namn; de flesta linjer som slutar vid pelarna ligger på lager {0} ({1}/{2}). Det lagret lästes som balklager; ingen etikett användes.',
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığı ve ortak boyu perde oranında; kiriş de perde de olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Två parallella ytlinjer som står mot en pelare: avståndet är en väggtjocklek och den gemensamma längden ligger i väggförhållandet; det kan vara en balk eller en vägg. Inget belägg skiljer dem åt (balkbeteckning, streckad linjetyp eller annan penna än pelarna); ingen bestämd roll tilldelad',
    '{0} kiriş adayı kesilmiş düşey eleman biçiminde (kolona dayanan, perde kalınlığında iki paralel yüz) ve kirişi düşey elemandan ayıran kanıt yok: güvenilir kiriş listesinden belirsize alındı, iki yorum da raporda':
        '{0} balkkandidater har formen av ett snittat vertikalt element (två parallella ytor mot en pelare, en väggtjocklek isär) och inget skiljer balk från vertikalt element: flyttade från listan över tillförlitliga balkar till osäker, båda tolkningarna finns i rapporten',
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığında, ortak boyu perde oranının altında; kiriş de kesilmiş kısa bir düşey eleman da olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Två parallella ytlinjer som står mot en pelare: avståndet är en väggtjocklek, den gemensamma längden ligger under väggförhållandet; det kan vara en balk eller ett kort snittat vertikalt element. Inget belägg skiljer dem åt (balkbeteckning, streckad linjetyp eller annan penna än pelarna); ingen bestämd roll tilldelad',
    'Yerel mimari plan bağlamı: eleman, mahal adları olan ve statik plan başlığı taşımayan bir plan bölgesinde; kendi eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        'Lokal arkitektplankontext: elementet ligger i ett planområde med rumsnamn och utan konstruktionsplanrubrik; det har ingen egen elementbeteckning; inte verifierat som bärande element',
    'Karışık çizimde {0} plan bölgesi mimari plan görünüyor (mahal adları var, statik plan başlığı yok): bu bölgelerdeki etiketsiz {1} düşey ve {2} kiriş adayı belirsiz bırakıldı, silinmedi':
        'I en blandad ritning ser {0} planområden ut som arkitektplaner (rumsnamn, ingen konstruktionsplanrubrik): {1} obeteckande vertikala element och {2} balkkandidater där lämnades osäkra, inte borttagna',
    '{0} düşey eleman hiçbir plan bölgesine düşmüyor; bağlamı bilinmiyor, sınıfı değiştirilmedi, kaynak çizimle inceleyin':
        '{0} vertikala element ligger inte i något planområde; deras sammanhang är okänt, klassen är oförändrad; granska dem mot källritningen',
    'Oy {0}/{1}; başka katmanları gösteren balonlar da var ({2}): aksları kaynak çizimle karşılaştırın.':
        'Röster {0}/{1}; vissa bubblor pekar på andra lager ({2}): jämför axlarna med källritningen.',
    'Aks balonlarından çıkan çizgiler birden çok katmanı gösteriyor ({0}); hiçbiri oyların yeterli payını almadı. Aks katmanı seçilmedi, bilinmiyor.':
        'Linjerna från axelbubblorna pekar på flera lager ({0}); inget fick en tillräcklig andel av rösterna. Inget axellager valdes, det är okänt.',
    "Aks balonları '{0}' katmanını gösteriyor, ancak çizimin bütün geometrisi bu tek katmanda; aks çizgileri kolon, perde ve kiriş çizgilerinden katman adıyla ayrılamıyor. Aks katmanı seçilmedi, bilinmiyor.":
        "Axelbubblorna pekar på lagret '{0}', men hela ritningen ligger på detta enda lager; axellinjer kan inte skiljas från pelar-, vägg- och balklinjer med lagernamnet. Inget axellager valdes; det är okänt.",
    'Perde katmanı bilinmiyor: rolü adından anlaşılmayan bir katmanda perde kalınlığında ve perde oranında bir geometri var ve bir taşıyıcı çizgiye ya da düşey elemana dayanıyor. Mimari duvar da aynı geometriyi verir; perde sayılmadı, insan denetimi gerekir':
        'Lagret för bärande väggar okänt: på ett lager vars namn inte anger någon roll finns en geometri med väggtjocklek och väggförhållande som vilar mot en bärande linje eller ett vertikalt element. En arkitektvägg ger samma geometri; räknades inte som vägg, kräver mänsklig granskning',
    'Perde katmanı adıyla bulunamadı; {0} katmanında perde geometrisinde {1} çizgi çifti var. Mimari duvardan ayrılamadığı için perde sayılmadı, belirsiz aday olarak listelendi':
        'Inget lager för bärande väggar hittades via namnet; lagret {0} innehåller {1} linjepar med vägggeometri. De kan inte skiljas från arkitektväggar och räknades därför inte som väggar utan listas som obestämda kandidater',
    "Paftada kalıp planı başlığı yok, ancak {0} kiriş etiketi etikette yazan genişlikteki paralel çizgi çiftlerinin arasında duruyor; pafta detaylarla birlikte bir kalıp planı içeriyor olarak değerlendirildi.":
        "Ritningen saknar rubrik för formplan, men {0} balketiketter ligger mellan parallella linjepar på det avstånd som etiketten anger; ritningen bedömdes innehålla en formplan tillsammans med detaljer.",
    "Kiriş katmanı adıyla bulunamadı; {0} katmanında kolonlara dayanan kiriş yüzü çiftleri var ve {1}/{2} kiriş etiketi bu katmandaki, etikette yazan genişlikteki çizgi çiftlerinin arasında duruyor. İki bağımsız gözlem aynı katmanı gösterdiği için bu katman kiriş katmanı olarak okundu.":
        "Inget balklager hittades via namnet; lagret {0} innehåller balkkantpar som slutar vid pelare, och {1}/{2} balketiketter ligger mellan linjepar i detta lager på det avstånd som etiketten anger. Två oberoende observationer pekar på samma lager, så det lästes som balklager.",
    "Kolon-kiriş ağı dışında: kiriş ekseni ne bir düşey elemana ne de ona bağlı bir kirişe ulaşıyor; kesit, donatı veya birleşim detayı çizgisi olabilir. Silinmedi, plan kirişi olarak doğrulanmadı":
        "Utanför pelar-balknätet: balkaxeln når varken ett vertikalt element eller en balk som är ansluten till ett; det kan vara en linje i en sektion, armerings- eller knutpunktsdetalj. Inte borttagen, inte verifierad som planbalk",
    "{0} kiriş adayı kolon-kiriş ağının dışında (kiriş ekseni bir düşey elemana ya da ona bağlı bir kirişe ulaşmıyor); bunların {1} tanesi güvenilir sayılmıyordu, artık belirsiz. Kesit ve detay çizgisi olabilirler; silinmedi.":
        "{0} balkkandidater ligger utanför pelar-balknätet (axeln når inget vertikalt element eller ansluten balk); {1} av dem räknades som tillförlitliga och är nu osäkra. De kan vara sektions- och detaljlinjer; inte borttagna.",
    "Kolon-kiriş ağında, iki ucu da bir düşey elemana veya güvenilir bir ağ kirişine dayanan çift yüzlü aday; detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "I pelar-balknätet, en kandidat med kantpar vars båda ändar vilar på ett vertikalt element eller en tillförlitlig nätbalk; detaljkontextheuristiken vägdes mot detta och kandidaten godtogs som geometrisk balk",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; iki ucu da kolona veya güvenilir bir kirişe dayandığı için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} balkkandidater med kantpar hade lämnats osäkra av en detaljkontextheuristik; eftersom båda ändarna vilar på en pelare eller en tillförlitlig balk godtogs de som geometriska balkar (det tidigare skälet finns kvar i posten).",
    "Kolon-kiriş ağında, her ucu bir düşey elemana, güvenilir bir ağ kirişine veya aynı koşulu sağlayan başka bir çift yüzlü adaya birleşimle dayanan aday; adayların oluşturduğu grup birbirinden ayrı iki mesnet noktasına oturuyor (kolonsuz köşede birbirine dayanan kirişler). Detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "I pelar-balknätet, en kandidat där varje ände via en knutpunkt vilar på ett vertikalt element, en tillförlitlig nätbalk eller en annan kandidat med kantpar som uppfyller samma villkor; gruppen som kandidaterna bildar står på två skilda stödpunkter (balkar som bär varandra i ett hörn utan pelare). Detaljkontextheuristiken vägdes mot detta och kandidaten godtogs som geometrisk balk",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; kolonsuz köşede birbirine dayandıkları ve grupları birbirinden ayrı iki mesnet noktasına (kolon veya güvenilir kiriş) oturduğu için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} balkkandidater med kantpar hade lämnats osäkra av en detaljkontextheuristik; eftersom de bär varandra i ett hörn utan pelare och deras grupp står på två skilda stödpunkter (pelare eller tillförlitlig balk) godtogs de som geometriska balkar (det tidigare skälet finns kvar i posten).",
    "Kolon katmanı dışında, kolon boyutunda ve bir kiriş çiftinin bittiği {0} daire yuvarlak kolon adayı olarak okundu (katman: {1}). Katman adı ve etiket kullanılmadı.":
        "{0} pelarstora cirklar utanför pelarlagret, där ett balkkantpar slutar, lästes som kandidater till runda pelare (lager: {1}). Lagernamn och etiketter användes inte.",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): perde oranını ({1}) sağlayan kollar kesit alanının yarısından fazlasını oluşturuyor; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Konturen mätt genom sina vinkelräta skänklar i sitt eget koordinatsystem ({0} skänklar): skänklarna som uppfyller väggförhållandet ({1}) täcker mer än halva sektionsytan; endast geometrisk väggkandidat, konstruktionstyp/överensstämmelse inte verifierade",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): hiçbir kol ve konturun kendi boyutları uzun kesit oranına ulaşmıyor; kolon adayıdır, yapı türü doğrulanmadı":
        "Konturen mätt genom sina vinkelräta skänklar i sitt eget koordinatsystem ({0} skänklar): varken någon skänkel eller konturens egen utsträckning når förhållandet för en långsträckt sektion; pelarkandidat, konstruktionstyp inte verifierad",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol), ancak bir kolun kalınlığı ölçülen çizim kaymasından küçük; sınıf verilmedi":
        "Konturen mätt genom sina vinkelräta skänklar i sitt eget koordinatsystem ({0} skänklar), men en skänkel är tunnare än den uppmätta ritavvikelsen; ingen klass tilldelad",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): uzun ya da perde oranına ulaşabilen kol var, ancak perde oranını kesin sağlayan kollar kesitin yarısını oluşturmuyor; kolon/perde türü için ek kanıt gerekli":
        "Konturen mätt genom sina vinkelräta skänklar i sitt eget koordinatsystem ({0} skänklar): en skänkel kan nå förhållandet för en långsträckt sektion eller en vägg, men skänklarna som säkert uppfyller väggförhållandet täcker inte halva sektionen; ytterligare indicier behövs för typen pelare/vägg",
    "Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamaz. Birim geometriden otomatik {1} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.":
        "En ritningsrubrik på bladet anger mer än en ritningsskala ({0}); en enda skala kan inte tillämpas på hela bladet. Enheten {1} valdes automatiskt från geometrin; mått på delar ritade i en annan skala läses fel. Välj en enda plan som analysområde.",
    " Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamayacağı için kolon etiketlerinden ölçek önerilmedi.":
        " En ritningsrubrik på bladet anger mer än en ritningsskala ({0}); en enda skala kan inte gälla hela bladet, därför föreslogs ingen skala utifrån pelaretiketterna.",
    'Bir veya daha fazla analiz adımı beklenmeyen bir hata nedeniyle atlandı; bu adımlara bağlı uyarılar ve sınıflandırmalar eksik olabilir. Sonuçları elle doğrulayın.':
        'Ett eller flera analyssteg hoppades över på grund av ett oväntat fel; varningar och klassificeringar som beror på dessa steg kan saknas. Kontrollera resultaten manuellt.',
}
