"""Engine messages, Turkish source text -> de.

Translated from the technical-English catalogue (pafta/dil_en.py); terms follow
docs/terim_sozlugu.md. Codes and field names stay untranslated. Not yet reviewed
by a native-speaking engineer.
"""

DE = {
    ' Kolon etiketleri bir ölçek gösteriyor, ancak bu önerinin güvenlik denetimlerinden biri çalıştırılamadı; doğrulanmamış ölçek önerilmedi.':
        ' Die Stützenbeschriftungen zeigen einen Maßstab an, aber eine der Sicherheitsprüfungen dieses Vorschlags konnte nicht ausgeführt werden; ein ungeprüfter Maßstab wurde nicht vorgeschlagen.',
    'Aks katmanı adıyla bulunamadı; etiketli aks balonlarından çıkan çizgiler {0} katmanını gösteriyor ({1} balon). Bu katman aks katmanı olarak okundu.':
        'Kein Achsenlayer über den Namen gefunden; die Linien, die von beschrifteten Achsblasen ausgehen, verweisen auf Layer {0} ({1} Blasen). Dieser Layer wurde als Achsenlayer gelesen.',
    'Analiz edilen çizimde mahal adları ({0}) ile yapısal eleman etiketleri birlikte bulunuyor: mimari ve statik çizim üst üste olabilir. Eleman sınıfları değiştirilmedi; adayları kaynak çizimle karşılaştırın.':
        'Die analysierte Zeichnung enthält Raumnamen ({0}) zusammen mit Beschriftungen tragender Bauteile: Architektur- und Tragwerkszeichnung können sich überlagern. Die Bauteilklassen wurden nicht geändert; vergleichen Sie die Kandidaten mit der Quellzeichnung.',
    'Mimari plan bağlamı: çizimde mahal adları var, statik plan başlığı ve kaynak eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        'Kontext Architekturgrundriss: Die Zeichnung enthält Raumnamen, keinen Titel eines Tragwerksplans und keine Bauteilbeschriftung der Quelle; nicht als tragendes Bauteil bestätigt',
    'Analiz edilen çizim mimari plan görünüyor (mahal adları: {0}; statik plan başlığı ve eleman etiketi yok). Bulunan {1} düşey ve {2} kiriş geometrisi belirsiz aday olarak bırakıldı; taşıyıcı eleman sayılmadı. Statik kalıp planını analiz bölgesi olarak seçin.':
        'Die analysierte Zeichnung sieht wie ein Architekturgrundriss aus (Raumnamen: {0}; kein Titel eines Tragwerksplans und keine Bauteilbeschriftung). Die gefundenen {1} vertikalen Geometrien und {2} Balkengeometrien bleiben unsichere Kandidaten; keine wurde als tragendes Bauteil gezählt. Wählen Sie den Schalplan als Analysebereich.',
    'Perde etiketleri kolon katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı':
        'Wandbeschriftungen zeigen auf Linienpaare im Stützenlayer ({0}): {1} beschriftete Paare als Wandkandidaten gezählt',
    'Perde etiketleri kiriş katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı, bu çiftlerden çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        'Wandbeschriftungen verweisen auf Linienpaare im Balkenlayer ({0}): {1} beschriftete Paare wurden als Wandkandidaten gezählt; die {2} aus diesen Paaren gebildeten Balkenkandidaten wurden aus der Balkenliste entfernt',
    'Perde etiketi {0}: iki ölçüsü kiriş katmanındaki bir çizgi çiftiyle eşleşti; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Wandbeschriftung {0}: beide Abmessungen stimmen mit einem Linienpaar im Balkenlayer überein; nur geometrischer Wandkandidat, Tragwerkstyp/Normkonformität nicht geprüft',
    " Aynı aks etiketi kaynak çizimde {0} ayrı kapalı çevrimde tekrar ediyor.":
        " Dieselbe Achsbeschriftung wiederholt sich in {0} getrennten geschlossenen Schleifen der Quellzeichnung.",
    " Ayrıca paftanın başlıkları bunun bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'); SCA kat kalıp planlarını analiz eder.":
        " Die Blatttitel weisen zudem auf ein Detail-/Tabellen-/Absteckblatt statt auf einen Schalplan hin (z. B. '{0}'); SCA analysiert Schalpläne von Geschossen.",
    " Kolon etiketleri ölçeği gösteriyor: {0}, kolon katmanı '{1}' ({2} kolon, ör. {3}). Onaylarsanız bu ölçek kalibrasyon olarak kullanılır.":
        " Die Stützenbeschriftungen zeigen einen Maßstab an: {0}, Stützen-Layer '{1}' ({2} Stützen, z. B. {3}). Wenn Sie bestätigen, wird dieser Maßstab als Kalibrierung verwendet.",
    " Yaklaşık bbox kısa kenarı: {0:.1f} {1}.":
        " Ungefähre kurze Seite des Begrenzungsrahmens: {0:.1f} {1}.",
    " Ölçülen geometri '{0}' birimini gösteriyor; çizimi tanıyorsanız bu birimi seçebilirsiniz.":
        " Die gemessene Geometrie deutet auf die Einheit '{0}' hin; wenn Sie die Zeichnung kennen, können Sie diese Einheit wählen.",
    "(sssetfirst nil {0})":
        "(sssetfirst nil {0})",
    ". Güvenli analiz için kullanıcı birimi açıkça seçmeli.":
        ". Für eine sichere Analyse muss der Benutzer die Einheit ausdrücklich wählen.",
    "0–360° dışı dönüş açısı":
        "Platzierungen mit einem Drehwinkel außerhalb 0–360°",
    "1/{0} (çizim birimi {1})":
        "1/{0} (Zeichnungseinheit {1})",
    "3 köşeden az polyline analiz dışında bırakıldı ({0} köşe)":
        "Polylinie mit weniger als 3 Scheitelpunkten von der Analyse ausgeschlossen ({0} Scheitelpunkte)",
    "3D POLYLINE kiriş sınırı bu analizde güvenle ölçülmedi; kaynak geometri korundu.":
        "Eine 3D-POLYLINE-Balkenbegrenzung wurde in dieser Analyse nicht zuverlässig gemessen; die Quellgeometrie wurde beibehalten.",
    "4 veya altında (EN 1998-1:2004 5.1.2)":
        "höchstens 4 (EN 1998-1:2004 5.1.2)",
    "4'ten büyük (EN 1998-1:2004 5.1.2)":
        "größer als 4 (EN 1998-1:2004 5.1.2)",
    "6'nın altında":
        "unter 6",
    "ACadSharp DWG dönüştürmesi güvenli biçimde tamamlanmadı (exit={0}).":
        "Die ACadSharp-DWG-Konvertierung wurde nicht sicher abgeschlossen (exit={0}).",
    "ACadSharp DXF çıktısı ezdxf tarafından okunamadı: {0}":
        "ezdxf konnte die DXF-Ausgabe von ACadSharp nicht lesen: {0}",
    "ACadSharp birim başlığı tutarsız: DWG INSUNITS={0}, üretilen DXF INSUNITS={1}; analiz yapılmadı.":
        "Widersprüchlicher ACadSharp-Einheitenkopf: DWG INSUNITS={0}, erzeugte DXF INSUNITS={1}; es wurde keine Analyse ausgeführt.",
    "ACadSharp dönüşüm raporu başarılı olsa da geçerli çıktı dosyası yok":
        "Der ACadSharp-Konvertierungsbericht meldet Erfolg, aber es gibt keine gültige Ausgabedatei",
    "ACadSharp dönüşümünde modelspace geometrik nesne türü sayısı azaldı veya blok geometrik envanteri azaldı; çıktı analiz için reddedildi. Modelspace/blok tür-adet eşleşmesi tam geometrik eşdeğerlik kanıtlamaz. ":
        "Bei der ACadSharp-Konvertierung ist die Anzahl eines geometrischen Objekttyps im Modellbereich oder das geometrische Blockinventar gesunken; die Ausgabe wurde für die Analyse abgelehnt. Gleiche Typanzahlen in Modellbereich/Blöcken beweisen keine vollständige geometrische Gleichwertigkeit. ",
    "ACadSharp yan süreci DLL olarak bulundu ancak .NET 10 runtime bulunamadı":
        "Das ACadSharp-Hilfsprogramm wurde als DLL gefunden, aber die .NET-10-Laufzeit wurde nicht gefunden",
    "ACadSharp yan süreci eski veya tutarsız envanter protokolü üretti; tür bazlı kaynak/çıktı karşılaştırması yapılamadığı için dönüşüm reddedildi: ":
        "Das ACadSharp-Hilfsprogramm lieferte ein veraltetes oder widersprüchliches Inventarprotokoll; der typweise Vergleich von Quelle und Ausgabe war nicht möglich, daher wurde die Konvertierung abgelehnt: ",
    "ACadSharp yan süreci çalıştırılabilir değil: {0}":
        "Das ACadSharp-Hilfsprogramm ist nicht ausführbar: {0}",
    "ACadSharp yan süreci çalıştırılamadı: {0}":
        "Das ACadSharp-Hilfsprogramm konnte nicht ausgeführt werden: {0}",
    "ACadSharp yan süreç sonucu okunamadı: {0}":
        "Das Ergebnis des ACadSharp-Hilfsprogramms konnte nicht gelesen werden: {0}",
    "ACadSharp {0} türünde {1} bildirim üretti; örnek: {2}":
        "ACadSharp meldete {1} Hinweise vom Typ {0}; Beispiel: {2}",
    "Aday aralığı, aynı analiz katmanında benzer uzunluk/örtüşme taşıyan çoklu paralel kaynak çizgiler arasında tekrarlanıyor. Bu çizim dokusu ana kirişten çok tekrarlı dar geometriyi destekliyor; tek başına nervür veya fiziksel eleman doğrulaması değildir.":
        "Der Abstand des Kandidaten wiederholt sich zwischen mehreren parallelen Quelllinien ähnlicher Länge/Überdeckung auf demselben Analyse-Layer. Diese Zeichnungsstruktur spricht eher für eine sich wiederholende schmale Geometrie als für einen Hauptbalken; allein bestätigt sie weder eine Rippe noch ein physisches Bauteil.",
    "Aday kaynak topolojisiyle aks-balonu sembolü olarak ayrıldı; KZ kiriş etiketi eşleştirmesi uygulanmadı.":
        "Der Kandidat wurde anhand seiner Quelltopologie als Achskreis-Symbol abgetrennt; die KZ-Balkenbeschriftungszuordnung wurde nicht angewendet.",
    "Aday sınırlarından biri üç kenarlı HATCH yoluyla çakışıyor/aynı köşeyi paylaşıyor (çevrimin kapalı olup olmadığı ayrıca kaydedildi) ve aynı yerel bölgede birden çok çaplı donatı notu bulunuyor. Bu birleşik kaynak kanıtı ana plan kirişi kararını desteklemiyor; detayın kesin mühendislik alt türü belirsizdir.":
        "Eine Begrenzung des Kandidaten fällt mit einem dreiseitigen HATCH-Pfad zusammen oder teilt dessen Eckpunkt (ob die Schleife geschlossen ist, wurde getrennt erfasst), und im selben örtlichen Bereich liegen mehrere Bewehrungsangaben mit Durchmesser. Dieser kombinierte Quellnachweis stützt keinen Hauptbalken des Grundrisses; die genaue ingenieurtechnische Art des Details ist unsicher.",
    "Aday sınırına düzenli aralıklı, yaklaşık dik riser çizgileri bağlanıyor ve yakın kaynak metin/ölçü merdiven bağlamını destekliyor. Geometri merdivenle ilişkili inceleme adayıdır; taşıyıcı işlevi ve normal kat kirişi olduğu doğrulanmadı.":
        "Regelmäßig beabstandete, annähernd senkrechte Steigungslinien schließen an die Begrenzung des Kandidaten an, und nahe Quelltexte/Maße stützen einen Treppenzusammenhang. Die Geometrie ist ein treppenbezogener Prüfkandidat; ihre Tragfunktion und dass sie ein regulärer Deckenbalken ist, wurden nicht bestätigt.",
    "Aday çizgisine paralel ikinci kaynak çizgi yüksek örtüşmeyle devam ediyor; iki çizgi de aynı yönde dönen, birbirine paralel ve aralık boyunca uzayan köşe kollarına bağlanıyor. Bu çoklu çevre konturu kanıtıdır; çizgilerin mimari işlevi veya taşıyıcı kiriş olup olmadığı tek başına belirlenemez.":
        "Eine zweite parallele Quelllinie verläuft mit großer Überdeckung entlang der Kandidatenlinie; beide Linien schließen an Eckschenkel an, die in dieselbe Richtung abbiegen, zueinander parallel sind und sich entlang der Spannweite erstrecken. Das ist ein Hinweis auf eine mehrfache Umrisskontur; ob die Linien architektonisch oder ein tragender Balken sind, lässt sich daraus allein nicht bestimmen.",
    "Adayın kaynak çift geometrisi veya kaynak handle'ları doğrulanamadı; kaynak KZ ilişkisi kurulmadı.":
        "Das Quelllinienpaar oder die Quell-Handles des Kandidaten konnten nicht bestätigt werden; es wurde keine Beziehung zu einer KZ-Quellbeschriftung hergestellt.",
    "Aks balonu bloğundaki halka/radyal çizgiler anotasyon geometrisi olarak ayrıldı; aks çizgisi sayılmadı.":
        "Ringe/radiale Linien im Achskreis-Block wurden als Beschriftungsgeometrie abgetrennt; sie wurden nicht als Achslinien gezählt.",
    "Aks etiketi kiriş etiketi olarak kullanılmadı.":
        "Die Achsbeschriftung wurde nicht als Balkenbeschriftung verwendet.",
    "Aks içerebilecek INSERT bloğu bulunamadı.":
        "Es wurde kein INSERT-Block gefunden, der Achslinien enthalten könnte.",
    "Aks içerebilecek INSERT geçersiz veya sıfıra yakın ölçek nedeniyle okunmadı.":
        "Ein INSERT, der Achslinien enthalten könnte, wurde wegen eines ungültigen oder nahezu null betragenden Maßstabs nicht gelesen.",
    "Aks için seçilen kaynak katmanı kolon, kiriş veya perde analizinde de kullanılıyor; bu katmandaki çizgi grupları kaynak aks sayılmadı.":
        "Der für Achslinien gewählte Quell-Layer wird auch in der Stützen-, Balken- oder Wandanalyse verwendet; Liniengruppen auf diesem Layer wurden nicht als Quell-Achslinien gezählt.",
    "Aks referansları hazırlanırken analiz iptal edildi":
        "Analyse beim Vorbereiten der Achsreferenzen abgebrochen",
    "Aks üretimi için kolon merkezi bulunamadı":
        "Für die Erzeugung von Achslinien wurde kein Stützenmittelpunkt gefunden",
    "Analiz birimi kullanıcı tarafından seçildi; geometrik aday {0}, DXF başlık birimi {1}. Bu kanıtlar fiziksel birimi bağımsız doğrulamaz.":
        "Die Analyseeinheit wurde vom Benutzer gewählt; geometrischer Kandidat {0}, DXF-Kopfeinheit {1}. Dieser Nachweis bestätigt die physische Einheit nicht unabhängig.",
    "Analiz birimi kullanıcı tarafından seçildi; sıfır olmayan DXF birim başlığı desteklenmediği için başlıkla fiziksel uyum doğrulanamadı.":
        "Die Analyseeinheit wurde vom Benutzer gewählt; da der von null verschiedene DXF-Einheitenkopf nicht unterstützt wird, konnte die physische Übereinstimmung mit dem Kopf nicht bestätigt werden.",
    "Analiz bölgesi dört sonlu koordinat içermeli":
        "Der Analysebereich muss vier endliche Koordinaten enthalten",
    "Analiz bölgesinde minimum koordinatlar maksimumlardan küçük olmalı":
        "Im Analysebereich müssen die Minimalkoordinaten kleiner als die Maximalkoordinaten sein",
    "Structural CAD Analyzer yalnızca statik kalıp planlarının geometrik kontrolü için geliştirilmiştir. Lütfen mimari projeleri, donatı açılımlarını veya uygulama detaylarını yüklemeyiniz.":
        'Structural CAD Analyzer ist ausschließlich für die geometrische Prüfung von Schalplänen des Tragwerks entwickelt. Bitte laden Sie keine Architekturpläne, Bewehrungspläne oder Ausführungsdetails hoch.',
    "Statik kalıp planı bölgesini analiz bölgesi olarak seçin":
        'Wählen Sie den Bereich des Schalplans als Analysebereich',
    "Analiz kapsamı doğrulanmadı: bölge seçilmedi ve dosyanın tek bir kat planı olduğu beyan edilmedi. Karma paftada (plan, kesit, detay, mimari çizim) eleman bağlamı bilinmediğinden fiziksel ölçüler ve {0} ön taraması üretilmedi. Bir analiz bölgesi seçin veya dosya tek plansa kapsam_onayli=True / CLI --tek-plan kullanın.":
        "Analyseumfang nicht bestätigt: Es wurde kein Bereich gewählt und die Datei wurde nicht als einzelner Grundriss erklärt. In einem gemischten Blatt (Grundriss, Schnitt, Detail, Architekturzeichnung) ist der Bauteilzusammenhang unbekannt, daher wurden keine physischen Maße und keine {0}-Vorprüfung erzeugt. Wählen Sie einen Analysebereich oder verwenden Sie bei einem einzelnen Grundriss kapsam_onayli=True / CLI --tek-plan.",
    "Analiz kullanıcı tarafından iptal edildi":
        "Analyse vom Benutzer abgebrochen",
    'Analiz çıktısı için ayrı bir yol belirtin; kaynak DXF/DWG hiçbir zaman değiştirilmez.':
        'Geben Sie einen eigenen Ausgabepfad für die Analyse an; die Quell-DXF/DWG wird nie verändert.',
    'Çıktı kaynak dosyanın kendisi; kaynak çizim hiçbir zaman değiştirilmez. Farklı bir çıktı yolu verin.':
        'Die Ausgabe ist die Quelldatei selbst; die Quellzeichnung wird nie verändert. Geben Sie einen anderen Ausgabepfad an.',
    "Analiz ölçeği kullanıcı tarafından verilen fiziksel referanslardan kuruldu; bu, çizimin mühendislik doğrulaması değildir.":
        "Der Analysemaßstab wurde aus vom Benutzer angegebenen physischen Referenzen festgelegt; dies ist keine ingenieurtechnische Prüfung der Zeichnung.",
    "Ayar birimi ile ölçek modelinin fiziksel birimi aynı olmalıdır":
        "Die Einheit der Einstellungen und die physische Einheit des Maßstabsmodells müssen gleich sein",
    "Aynı doğrultu/koordinattaki çizgiler arasında geometrik devamlılık kanıtı yok; parçalar bir aks olarak birleştirilmedi.":
        "Kein geometrischer Kontinuitätsnachweis zwischen Linien gleicher Richtung/Koordinate; die Abschnitte wurden nicht zu einer Achslinie zusammengeführt.",
    "Aynı eleman kodu için kaynak detay başlıkları çelişkili":
        "Die Detailtitel der Quelle für denselben Bauteilcode widersprechen sich",
    "Aynı etiketli iki kapalı, kompakt çokgen balon seçili plan bölgesinin karşılıklı kenarlarında hizalanıyor. Aradaki çizgi kaynak LINE olarak bulunmadı; bu kayıt yalnızca kaynağa dayalı aks referansıdır.":
        "Zwei geschlossene, kompakte Polygon-Achskreise mit derselben Beschriftung liegen an gegenüberliegenden Rändern des gewählten Grundrissbereichs in einer Flucht. Die Linie dazwischen wurde nicht als Quell-LINE gefunden; dieser Eintrag ist nur eine quellbasierte Achsreferenz.",
    "Aynı katman ve analiz bölgesinde KZ etiketi var; kaynak geometriyle ilişki koşulları doğrulanamadı.":
        "Auf demselben Layer und im Analysebereich gibt es eine KZ-Beschriftung; die Bedingungen für eine Beziehung zur Quellgeometrie konnten nicht bestätigt werden.",
    "Aynı katmanda üç çizgili, açık U-çevrim topolojisi en az üç kez yineleniyor. Aday koridorunda K etiketi ankrajı ve uçta kolon merkezi yakınlığı bulunmadı. Kaynak çizgi çifti korunarak kesin geometrik kiriş statüsünden belirsiz incelemeye alındı; bu topoloji tek başına kiriş olmadığını kanıtlamaz.":
        "Eine offene U-Schleifen-Topologie aus drei Linien wiederholt sich mindestens dreimal auf demselben Layer. Im Kandidatenkorridor wurde kein K-Beschriftungsanker und an den Enden kein Stützenmittelpunkt gefunden. Das Quelllinienpaar wurde beibehalten und vom eindeutigen geometrischen Balkenstatus in die unsichere Prüfung verschoben; diese Topologie allein beweist nicht, dass es kein Balken ist.",
    "Aynı katmandaki bazı KZ metinlerinin ankrajı çözülemedi; analiz bölgesi içinde olup olmadıkları belirlenemedi.":
        "Die Anker einiger KZ-Texte auf demselben Layer konnten nicht aufgelöst werden; ob sie im Analysebereich liegen, ließ sich nicht bestimmen.",
    "Aynı kaynak etiketi, ortak katman, kesit genişliği ve birleşim aralığı uyumlu iki geometrik adayla ilişkilendirildi; segmentler birleştirilmedi ve fiziksel kiriş sayısı doğrulanmadı.":
        "Dieselbe Quellbeschriftung wurde zwei geometrischen Kandidaten zugeordnet, die in gemeinsamem Layer, Querschnittsbreite und Fugenabstand übereinstimmen; die Abschnitte wurden nicht zusammengeführt und die physische Balkenanzahl wurde nicht bestätigt.",
    "Aynı kaynak katmanı başka bir analiz rolüne de verildi; çizgi grubu bu nedenle kaynak aks olarak sayılmadı ve inceleme adayı olarak korundu.":
        "Derselbe Quell-Layer wurde auch einer anderen Analyserolle zugewiesen; daher wurde die Liniengruppe nicht als Quell-Achslinie gezählt, sondern als Prüfkandidat behalten.",
    "Aynı kaynak modelspace katmanında tekil eşleşme; etiket ankrajı uç aralığı dışında olduğundan döndürülmüş yazı gövdesi örtüşmesi ve kesit ölçüsü mevcut ölçek hipotezi altında destekleyici kanıt olarak kullanıldı. Ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        "Eindeutige Zuordnung auf demselben Quell-Layer im Modellbereich; da der Beschriftungsanker außerhalb des Endbereichs liegt, wurden die Überdeckung mit dem gedrehten Textkörper und das Querschnittsmaß unter der aktuellen Maßstabshypothese als stützender Nachweis verwendet. Maßstab und physischer Balken gelten nicht als bestätigt.",
    "Aynı kaynak modelspace katmanında; yön, eksen aralığı ve kesit şeridi koşulları sağlandı, eşleşme tekil. Kesit notu ayrı kanıt olarak sınıflandırıldı.":
        "Auf demselben Quell-Layer im Modellbereich; die Bedingungen für Richtung, Achsabstand und Querschnittsstreifen sind erfüllt, die Zuordnung ist eindeutig. Die Querschnittsangabe wurde als getrennter Nachweis eingestuft.",
    "Aynı kaynak nesne kullanıcı tarafından hem kolon hem perde rolünde seçilmiş":
        "Dasselbe Quellobjekt wurde vom Benutzer sowohl in der Stützen- als auch in der Wandrolle gewählt",
    "Aynı kaynak yazısı birden fazla aks için olası olduğundan etiket atanmadı.":
        "Derselbe Quelltext ist eine mögliche Beschriftung für mehr als eine Achslinie, daher wurde keine Beschriftung zugewiesen.",
    "Aynı konumda mükerrer bulgu raporlandı.":
        "An derselben Stelle wurde ein doppelter Befund gemeldet.",
    "Açık birim seçimi ile kalibrasyon aynı anda kullanılamaz":
        "Eine ausdrückliche Einheitenwahl und eine Kalibrierung können nicht gleichzeitig verwendet werden",
    "Açık birim seçimi {0}, DXF başlığı {1}; fiziksel birim doğrulanmadı.":
        "Ausdrückliche Einheitenwahl {0}, DXF-Kopf {1}; physische Einheit nicht bestätigt.",
    "Açık birim seçimi {0}, {1} bağımsız geometri örneğine dayanan {2} hipoteziyle çelişiyor. Analiz seçilen birim varsayımıyla sürdürüldü; fiziksel birim doğrulanmış sayılmaz.":
        "Die ausdrückliche Einheitenwahl {0} widerspricht der {2}-Hypothese aus {1} unabhängigen Geometrieproben. Die Analyse wurde unter der gewählten Einheitenannahme fortgesetzt; die physische Einheit gilt nicht als bestätigt.",
    "Açık kullanıcı birimi için yeterli bağımsız geometrik kanıt yok. Analiz bu birimi yalnızca kullanıcı varsayımı olarak kullanır; fiziksel ölçüler doğrulanmış değildir.":
        "Nicht genug unabhängige geometrische Nachweise für die ausdrückliche Benutzereinheit. Die Analyse verwendet diese Einheit nur als Benutzerannahme; physische Maße sind nicht bestätigt.",
    "Açık kullanıcı birimini destekleyen yeterli ölçek kanıtı yok. Geometrik analiz kullanıcı varsayımıyla sürdü; fiziksel ölçü ve ön kontrol değerlendirilmedi.":
        "Nicht genug Maßstabsnachweise stützen die ausdrückliche Benutzereinheit. Die geometrische Analyse wurde unter der Benutzerannahme fortgesetzt; physische Maße und die Vorprüfung wurden nicht bewertet.",
    "Açıklama yok":
        "Keine Beschreibung",
    "Basit, kapalı ve kendini kesmeyen düzlemsel kontur doğrulandı; ortogonal olmayan geometri için fiziksel kesit ölçüsü veya COLUMN/PERDE türü çıkarılmadı":
        "Eine einfache, geschlossene, sich nicht selbst schneidende ebene Kontur wurde bestätigt; für nicht orthogonale Geometrie wurden kein physisches Querschnittsmaß und kein STÜTZE/WAND-Typ abgeleitet",
    "Bağlam başlıkları bölgesel profil ve mekânsal bölge önerilerinde kanıt olarak raporlanır. Yakınlık tek başına üyelik veya eleman türü değildir; motor bölgeyi otomatik daraltmaz.":
        "Kontexttitel werden im Bereichsprofil und in den räumlichen Bereichsvorschlägen als Nachweis gemeldet. Nähe allein bedeutet weder Zugehörigkeit noch Bauteiltyp; die Engine verkleinert den Bereich nicht automatisch.",
    "Bağımsız fiziksel doğrulama beyanı kaynak türüyle uyumlu değil":
        "Die Erklärung zur unabhängigen physischen Prüfung ist mit dem Quelltyp nicht vereinbar",
    "Belirsizlik aralığı geçersiz":
        "Ungültiges Unsicherheitsintervall",
    "Belirsizlik negatif olamaz ve fiziksel mesafeden küçük olmalıdır":
        "Die Unsicherheit darf nicht negativ sein und muss kleiner als der physische Abstand sein",
    "Bilinmeyen kategori: {0}":
        "Unbekannte Kategorie: {0}",
    "Birbiriyle yön ve boyuna izdüşüm örtüşmesi gösteren etiketsiz çiftler, taşıyıcı merkezlerinin izdüşüm zarfı dışında kümeleniyor; kesit/detay başlığı küme zarfında. Kaynak geometriler silinmedi; ana plan kirişi oldukları doğrulanmadı.":
        "Unbeschriftete Paare, die sich in Richtung und Längsprojektion überdecken, häufen sich außerhalb der projizierten Hülle der stützenden Mittelpunkte; in der Hülle der Häufung liegt ein Schnitt-/Detailtitel. Die Quellgeometrie wurde nicht gelöscht; dass es sich um Hauptbalken des Grundrisses handelt, wurde nicht bestätigt.",
    "Birden fazla etiket/geometri olasılığı var; otomatik ilişki kurulmadı.":
        "Es gibt mehrere Möglichkeiten für Beschriftung/Geometrie; es wurde keine automatische Beziehung hergestellt.",
    "Birim belirsiz: {0}":
        "Einheit mehrdeutig: {0}",
    "Birim için yeterli ve tutarlı kanıt bulunamadı":
        "Es wurde kein ausreichender und widerspruchsfreier Nachweis für die Einheit gefunden",
    "Birim veya kalibrasyon kanıtı seçilen fiziksel ölçekle çelişiyor. Ham geometri analizi sürdü; fiziksel eşikler ve ölçeğe bağlı eşleştirme toleransları doğrulanmış kabul edilemez.":
        "Der Einheiten- oder Kalibriernachweis widerspricht dem gewählten physischen Maßstab. Die Rohgeometrie-Analyse wurde fortgesetzt; physische Schwellenwerte und maßstabsabhängige Zuordnungstoleranzen gelten nicht als bestätigt.",
    "Birim, doğrulanmış kesit geometrilerinin boyut aralığı sezgisiyle seçildi; fiziksel birim bağımsız ölçüyle doğrulanmış değildir.":
        "Die Einheit wurde heuristisch anhand des Größenbereichs bestätigter Querschnittsgeometrien gewählt; die physische Einheit ist nicht durch eine unabhängige Messung bestätigt.",
    "Birim/kalibrasyon çelişkisi":
        "Konflikt Einheit/Kalibrierung",
    "Boş insan doğrulama alanları yalnız proje sahibinin incelemesinden sonra doldurulabilir.":
        "Leere Felder für die menschliche Prüfung dürfen erst nach der Prüfung durch den Projektinhaber ausgefüllt werden.",
    "Bu alan düşey taşıyıcı olma olasılığını kaynak pafta içi kanıtlarla ifade eder; kolon/perde türünü, fiziksel doğrulamayı veya yönetmelik uygunluğunu belirlemez.":
        "Dieses Feld gibt die Wahrscheinlichkeit eines vertikal tragenden Bauteils anhand von Nachweisen im Quellblatt an; es bestimmt weder den Stützen-/Wandtyp noch die physische Prüfung oder die Normkonformität.",
    "Bu çizgi çifti, aynı katmandaki daha geniş ve tekil olarak eşleşmiş; yazılı kesit boyutlarından biriyle çizim-içi ölçekte desteklenen bir koridorun içinde ve onunla paralel/örtüşen konumda. Dar çiftin ana kiriş olduğu veya nervür olduğu kanıtlanmadığından geometrisi korunarak belirsiz bırakıldı.":
        "Dieses Linienpaar liegt innerhalb eines breiteren, eindeutig zugeordneten Korridors auf demselben Layer, parallel und überlappend; dieser wird im Zeichnungsmaßstab durch eines der angegebenen Querschnittsmaße gestützt. Da nicht bewiesen ist, dass das schmale Paar ein Hauptbalken oder eine Rippe ist, wurde seine Geometrie beibehalten und als unsicher belassen.",
    "Bölge analizi için kaynak dosyadan farklı bir çıktı yolu gerekli":
        "Die Bereichsanalyse erfordert einen Ausgabepfad, der sich von der Quelldatei unterscheidet",
    "Bölge dışında, sınırı kesen veya güvenle aktarılamayan nesneler analiz edilmedi.":
        "Objekte außerhalb des Bereichs, auf seiner Grenze oder nicht zuverlässig übertragbar wurden nicht analysiert.",
    "Bölge içindeki tekil eleman etiketi, aynı kodlu kolon/perde detay başlığıyla eşleşiyor; sınıf pafta içi adaydır":
        "Die eindeutige Bauteilbeschriftung im Bereich passt zu einem Stützen-/Wanddetailtitel mit demselben Code; die Klasse ist ein Kandidat innerhalb des Blatts",
    "Bölge seçilmedi; kullanıcı dosyanın tek bir kat planı olduğunu beyan etti. Analiz bölgesi tüm çizimin sınırları (%1 pay) olarak alındı.":
        "Es wurde kein Bereich gewählt; der Benutzer hat erklärt, dass die Datei ein einzelner Grundriss ist. Als Analysebereich wurden die Ausdehnungen der ganzen Zeichnung (1 % Rand) genommen.",
    "Bölge türü için yeterli bağımsız bağlam kanıtı yok":
        "Nicht genug unabhängige Kontextnachweise für den Bereichstyp",
    "CADENA/CADENAS katmanının bağ kirişi, zincir veya başka çizim semantiği olduğu ayırt edilemedi":
        "Ob der Layer CADENA/CADENAS ein Ringbalken, eine Kette oder eine andere Zeichnungsbedeutung ist, ließ sich nicht unterscheiden",
    "DIMLFAC farkı tek başına fiziksel ölçeği kanıtlamaz; seçili bölgede ayrı ölçü bağlamları bulunabilir.":
        "Ein DIMLFAC-Unterschied allein beweist keinen physischen Maßstab; im gewählten Bereich können getrennte Bemaßungskontexte bestehen.",
    "DWG analiz çıktısı .dxf olmalıdır; kaynak DWG üzerine yazılmaz":
        "Die DWG-Analyseausgabe muss .dxf sein; die Quell-DWG wird nicht überschrieben",
    "DWG analiz çıktısı kaynak DWG ile aynı dosyaya çözümlenemez":
        "Die DWG-Analyseausgabe darf nicht auf dieselbe Datei wie die Quell-DWG verweisen",
    "DWG analizi için kaynak DWG'den ayrı bir DXF çıkış yolu belirtin":
        "Geben Sie für eine DWG-Analyse einen DXF-Ausgabepfad getrennt von der Quell-DWG an",
    "DWG dosyası bulunamadı: {0}":
        "DWG-Datei nicht gefunden: {0}",
    "DWG dosyası seçili okuyucu ile geçici DXF formatına dönüştürüldü.":
        "Die DWG-Datei wurde mit dem gewählten Leser in eine temporäre DXF umgewandelt.",
    "DWG girdisi için okuyucuyu açıkça seçin: dwg_okuyucu='acadsharp'. LibreDWG ile önceden DXF'e dönüştürülen dosyalar mevcut DXF akışında açılabilir.":
        "Wählen Sie den Leser für DWG-Eingaben ausdrücklich: dwg_okuyucu='acadsharp'. Vorher mit LibreDWG in DXF umgewandelte Dateien können im vorhandenen DXF-Ablauf geöffnet werden.",
    "DWG okuyucusu desteklenmeyen veya eksik CAD verisi bildirimi üretti; analiz sonucu bu sınırlamayla değerlendirilmelidir.":
        "Der DWG-Leser meldete nicht unterstützte oder fehlende CAD-Daten; das Analyseergebnis ist mit dieser Einschränkung zu bewerten.",
    "DWG, isteğe bağlı ACadSharp yan süreciyle geçici DXF'e dönüştürüldü; birim başlığı ve analiz güvenliği ayrıca değerlendirilir.":
        "Die DWG wurde mit dem optionalen ACadSharp-Hilfsprogramm in eine temporäre DXF umgewandelt; Einheitenkopf und Analysesicherheit werden getrennt bewertet.",
    "DXF $INSUNITS={0} desteklenmiyor; açık kullanıcı birimi {1} ile analiz sürdürüldü, fiziksel birim doğrulanmadı.":
        "DXF $INSUNITS={0} wird nicht unterstützt; die Analyse wurde mit der ausdrücklichen Benutzereinheit {1} fortgesetzt, die physische Einheit wurde nicht bestätigt.",
    "DXF $INSUNITS={0} desteklenmiyor; geometri mm/cm/m birimine çevrilerek yorumlanmadı":
        "DXF $INSUNITS={0} wird nicht unterstützt; die Geometrie wurde nicht durch Umrechnung in mm/cm/m interpretiert",
    "DXF $INSUNITS={0} uygulamanın fiziksel birim kapsamı dışında; kalibrasyon geometrik ölçek varsayımı olarak kullanılabilir ancak fiziksel ön kontrolü açmaz.":
        "DXF $INSUNITS={0} liegt außerhalb des physischen Einheitenbereichs der Anwendung; eine Kalibrierung kann als geometrische Maßstabsannahme verwendet werden, schaltet aber die physische Vorprüfung nicht frei.",
    "DXF başlığı {0}, ancak açık kullanıcı seçimi ve en az {1} bağımsız geometri örneği {2} biriminde uyuşuyor. Fiziksel ön kontrol koşullu ön tarama olarak yapıldı; başlık çelişkisi çözülmüş değil, gözden geçirilmeli.":
        "Der DXF-Kopf ist {0}, aber die ausdrückliche Benutzerwahl und mindestens {1} unabhängige Geometrieproben stimmen in der Einheit {2} überein. Die physische Prüfung lief als bedingte Vorprüfung; der Konflikt mit dem Kopf ist nicht gelöst und sollte geprüft werden.",
    "DXF başlığı {0}, geometrik aday {1}; kullanıcı seçimi bu çelişkiyi otomatik çözmez.":
        "DXF-Kopf {0}, geometrischer Kandidat {1}; die Benutzerwahl löst diesen Konflikt nicht automatisch.",
    "DXF başlığında {0} birimi var; {1}":
        "Der DXF-Kopf gibt die Einheit {0} an; {1}",
    "DXF birim başlığı bilinmiyor; {0}":
        "DXF-Einheitenkopf unbekannt; {0}",
    "DXF içinde katman bulunamadı: {0}":
        "Layer in der DXF nicht gefunden: {0}",
    "Daireler düzenli çok-satırlı bir kafes oluşturuyor, kapalı sınırlarla çevrili ve yakındaki kaynak yazı donatı/etriye/çiroz detay bağlamını belirtiyor. Aday kolon sayımından çıkarıldı; kaynak nesneler silinmedi.":
        "Die Kreise bilden ein regelmäßiges mehrzeiliges Raster innerhalb geschlossener Begrenzungen, und nahe Quelltexte deuten auf einen Bewehrungs-/Bügel-/Querhaken-Detailzusammenhang hin. Der Kandidat wurde aus der Stützenzählung entfernt; die Quellobjekte wurden nicht gelöscht.",
    "Desteklenmeyen aks katmanı geometrisinin analiz bölgesiyle ilişkisi hesaplanamadı.":
        "Die Beziehung nicht unterstützter Achs-Layer-Geometrie zum Analysebereich konnte nicht berechnet werden.",
    "Desteklenmeyen fiziksel birim: {0}":
        "Nicht unterstützte physische Einheit: {0}",
    "Desteklenmeyen hedef birim: {0}":
        "Nicht unterstützte Zieleinheit: {0}",
    "Desteklenmeyen referans birimi: {0}":
        "Nicht unterstützte Referenzeinheit: {0}",
    "Desteklenmeyen yapılandırılmış kalibrasyon kaynak türü":
        "Nicht unterstützter strukturierter Kalibrierquelltyp",
    "Dikdörtgen kesit, tekil kaynak eleman etiketi ve kiriş ekseni bağlantısı birlikte kolon adayını destekliyor; fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "Ein Rechteckquerschnitt, eine eindeutige Quellbeschriftung des Bauteils und eine Verbindung zu einer Balkenachse stützen zusammen einen Stützenkandidaten; physischer Typ und Konformität sind getrennt zu prüfen",
    "Dikdörtgen kesit, tekil yerel eleman etiketi ve geometrik kiriş teması kolon adayını destekliyor; kaynak detay sınıfı bulunmadığından fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "Ein Rechteckquerschnitt, eine eindeutige örtliche Bauteilbeschriftung und ein geometrischer Balkenkontakt stützen einen Stützenkandidaten; da keine Detailklasse in der Quelle vorliegt, sind physischer Typ und Konformität getrennt zu prüfen",
    "Dikey elemanın özgün kaynak handle ilişkisi doğrulanamadı; analiz handle kaynak kimliği olarak kullanılmadı.":
        "Die ursprüngliche Quell-Handle-Beziehung des vertikalen Bauteils konnte nicht bestätigt werden; das Analyse-Handle wurde nicht als Quellidentität verwendet.",
    "Dosya başarıyla okundu ve ayrıştırıldı.":
        "Die Datei wurde erfolgreich gelesen und verarbeitet.",
    "Dosya işlenirken kritik hata oluştu.":
        "Bei der Verarbeitung der Datei ist ein kritischer Fehler aufgetreten.",
    "Doğrulanmış kesit oranı {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Bestätigtes Querschnittsverhältnis {0}; nur geometrischer Wandkandidat, Tragwerkstyp/Normkonformität nicht bestätigt",
    "Doğrulanmış kesit; {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Bestätigter Querschnitt; {0}; nur geometrischer Wandkandidat, Tragwerkstyp/Normkonformität nicht bestätigt",
    "Doğrulanmış sınırın oranı geometrik perde adaylığı için {0}":
        "Das Verhältnis der bestätigten Begrenzung ist für einen geometrischen Wandkandidaten {0}",
    "Döngüsel INSERT zinciri güvenli biçimde sonlandırıldı.":
        "Eine zyklische INSERT-Kette wurde sicher beendet.",
    "Dönüştürülen değer sonlu sayı olmalıdır":
        "Der umgerechnete Wert muss eine endliche Zahl sein",
    "Dönüşüm sonucu sonlu sayı olmalıdır":
        "Das Umrechnungsergebnis muss eine endliche Zahl sein",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır ve en/boy oranı {0}; yalnız geometrik aday":
        "In der Weltebene bestätigte Rechteckbegrenzung und Seitenverhältnis {0}; nur geometrischer Kandidat",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır; {0}; yalnız geometrik aday":
        "In der Weltebene bestätigte Rechteckbegrenzung; {0}; nur geometrischer Kandidat",
    "Düz XY düzleminde olmayan veya WCS merkezi hesaplanamayan CIRCLE kolon geometrisi dışlandı.":
        "CIRCLE-Stützengeometrie außerhalb der flachen XY-Ebene oder ohne berechenbaren WCS-Mittelpunkt wurde ausgeschlossen.",
    "Düzenli donatı kesiti/etriye geometrisi kolon adayı sayılmadı; kaynak çizim nesneleri korunup bağlam kanıtı kaydedildi.":
        "Regelmäßige Bewehrungsschnitt-/Bügelgeometrie wurde nicht als Stützenkandidat gezählt; die Objekte der Quellzeichnung wurden beibehalten und der Kontextnachweis erfasst.",
    "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; esiksiz deneysel inceleme metriği":
        "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; experimentelle Prüfgröße ohne Schwellenwert",
    "Eksen sonlu ve sıfırdan ayrılabilir bir uzunlukta doğrulanamadı.":
        "Die Achse konnte nicht mit einer endlichen, von null unterscheidbaren Länge bestätigt werden.",
    "En yakın aynı katman KZ metninin WCS ankrajı veya yönü çözülemedi; ilişki kurulmadı.":
        "Der WCS-Anker oder die Richtung des nächsten KZ-Texts auf demselben Layer konnte nicht aufgelöst werden; es wurde keine Beziehung hergestellt.",
    "Etiket ankrajı kaynak sınır çizgilerinin ortak boy aralığının dışında.":
        "Der Beschriftungsanker liegt außerhalb des gemeinsamen Längenbereichs der Quellbegrenzungslinien.",
    "Etiket ankrajının kiriş eksenine dik uzaklığı geometrik şerit yarı genişliğini aşıyor.":
        "Der senkrechte Abstand des Beschriftungsankers von der Balkenachse überschreitet die halbe Breite des geometrischen Streifens.",
    'Etiket yalnız bir adayın şeridi içinde ve o adayın doğrultusunda yazılmış; bu aday yalnız uç yakınlığıyla ilişkiliydi.':
        'Die Beschriftung liegt nur im Streifen eines Kandidaten und ist in dessen Richtung geschrieben; dieser Kandidat war nur über die Endnähe verbunden.',
    "Etiket konumundan birden fazla sınır adayı yarışıyordu; yazılı kesit boyutlarından biri yalnız bir adayın geometrik aralığıyla yazım hassasiyetinde uyuştu. Bu çizim-içi ilişki fiziksel kiriş doğrulaması değildir.":
        "Von der Beschriftungsposition aus konkurrierten mehrere Begrenzungskandidaten; eines der angegebenen Querschnittsmaße stimmte innerhalb der Angabegenauigkeit nur mit dem geometrischen Abstand eines Kandidaten überein. Diese zeichnungsinterne Beziehung ist keine physische Balkenprüfung.",
    "Etiket okunamadı; seçili plan rolündeki kapalı kesit, aynı çizimde tekrarlanan çelişkisiz kolon/perde detay kesit ailesiyle uyuşuyor. Eleman kimliği ve fiziksel ölçü doğrulanmış sayılmaz.":
        "Beschriftung unlesbar; der geschlossene Querschnitt in der gewählten Grundrissrolle passt zu einer widerspruchsfreien Stützen-/Wanddetail-Querschnittsfamilie, die sich in derselben Zeichnung wiederholt. Bauteilidentität und physische Maße gelten nicht als bestätigt.",
    "Etiketle yarım santim içinde örtüşen en az iki kolon gerekli":
        "Mindestens zwei Stützen, die die Beschriftung innerhalb eines halben Zentimeters überdecken, sind erforderlich",
    "Etiketli balon sembolü kaynak geometridir; tek başına tam aks çizgisi veya fiziksel açıklık değildir.":
        "Ein beschriftetes Achskreis-Symbol ist Quellgeometrie; allein ist es weder eine vollständige Achslinie noch eine physische Spannweite.",
    "Exploded line/text geometry creates drawing-internal scale hypotheses only. Independent physical references and region verification are still required.":
        "Aufgelöste Linien-/Textgeometrie erzeugt nur zeichnungsinterne Maßstabshypothesen. Unabhängige physische Referenzen und eine Bereichsprüfung sind weiterhin erforderlich.",
    "Eğik / açılı kiriş çizgisi ({0:.1f}°)":
        "Schräge / gewinkelte Balkenlinie ({0:.1f}°)",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığındadır; farkın yuvarlama, çizim hassasiyeti veya farklı ölçüm tanımından kaynaklandığı belirlenemiyor.":
        "Die Abweichung liegt innerhalb des halben Ziffernintervalls aus der Angabegenauigkeit der Notiz; ob sie aus Rundung, Zeichengenauigkeit oder einer anderen Messdefinition stammt, lässt sich nicht bestimmen.",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığını aşıyor; bu farkın tasarım uyuşmazlığı olup olmadığı ayrıca doğrulanmadı.":
        "Die Abweichung überschreitet das halbe Ziffernintervall aus der Angabegenauigkeit der Notiz; ob dies eine Planungsunstimmigkeit ist, wurde nicht getrennt geprüft.",
    "Farklı etiketli iki kaynak kiriş adayı, sınırlarından türetilen yarı genişlik zarfında T/L temas geometrisi gösteriyor. Bu yalnız geometrik bağlantıdır; fiziksel mesnet veya statik yeterlilik değildir.":
        "Zwei Quell-Balkenkandidaten mit unterschiedlichen Beschriftungen zeigen innerhalb der aus ihren Begrenzungen abgeleiteten Halbbreiten-Hülle eine T/L-Kontaktgeometrie. Dies ist nur eine geometrische Verbindung, keine physische Auflagerung und keine Tragfähigkeit.",
    "Fiziksel değerler seçili ölçek varsayımına çevrilmiştir; bu analiz tek başına bağımsız birim doğrulaması değildir.":
        "Physische Werte werden unter der gewählten Maßstabsannahme umgerechnet; diese Analyse allein ist keine unabhängige Einheitenprüfung.",
    "Fiziksel doğrulama beyanı boolean olmalıdır":
        "Die Erklärung zur physischen Prüfung muss ein Wahrheitswert sein",
    "Fiziksel doğrulama beyanı için kaynak kalibrasyon referansları gereklidir.":
        "Für eine Erklärung zur physischen Prüfung sind Quell-Kalibrierreferenzen erforderlich.",
    "Fiziksel mesafe":
        "Physischer Abstand",
    "Fiziksel mesafe hedef birimde temsil edilemiyor":
        "Der physische Abstand kann in der Zieleinheit nicht dargestellt werden",
    "Fiziksel mesafe sıfırdan büyük olmalıdır":
        "Der physische Abstand muss größer als null sein",
    "Fiziksel minimum kesit ön kontrolü değerlendirilmedi; seçilen ölçek için yeterli ve çelişkisiz kanıt bulunmuyor. Ham geometri analizi bu uyarıdan bağımsızdır.":
        "Die physische Mindestquerschnitts-Vorprüfung wurde nicht bewertet; für den gewählten Maßstab gibt es keinen ausreichenden, widerspruchsfreien Nachweis. Die Rohgeometrie-Analyse ist von dieser Warnung unabhängig.",
    "Fiziksel ölçek güvenilir değil":
        "Physischer Maßstab nicht zuverlässig",
    "GUI kaynak görünürlüğü katman görünürlüğü ayarından; analiz girdisi ayrı rol seçimi ve WCS bölge politikasından belirlenir.":
        "Die Sichtbarkeit der Quelle in der Oberfläche wird über die Layer-Sichtbarkeit eingestellt; die Analyseeingabe über die getrennte Rollenwahl und die WCS-Bereichsregel.",
    "Genel katmandaki nesne kolon için yeterli aks ve tarama kanıtı taşımıyor; değerlendirme dışında bırakıldı.":
        "Das Objekt auf dem allgemeinen Layer trägt nicht genug Achs- und Schraffurnachweise für eine Stütze; es wurde von der Bewertung ausgenommen.",
    "Geometri eşleşmesi aday kanıtıdır; KZ etiketi kaynak pafta ilişkisi, uç desteği ise fiziksel mesnet doğrulaması değildir.":
        "Eine geometrische Zuordnung ist ein Kandidatennachweis; eine KZ-Beschriftung ist eine Beziehung innerhalb des Quellblatts, und eine Endauflagerung ist keine physische Auflagerprüfung.",
    "Geometrik aralık yazılı iki kesit boyutundan biriyle sayısal olarak uyuşuyor; çizim yönü ve kesit eksenleri doğrulanmadığı için bunun genişlik olduğu çıkarılamaz.":
        "Der geometrische Abstand stimmt zahlenmäßig mit einem der beiden angegebenen Querschnittsmaße überein; da Zeichenrichtung und Querschnittsachsen nicht bestätigt sind, kann nicht geschlossen werden, dass dies die Breite ist.",
    "Geometrik aralık, yazılı iki kesit boyutundan hiçbiriyle bu sayısal karşılaştırmada uyuşmuyor.":
        "In diesem Zahlenvergleich stimmt der geometrische Abstand mit keinem der beiden angegebenen Querschnittsmaße überein.",
    "Geometrik eksen uzunluğu doğrulanamadı.":
        "Die geometrische Achslänge konnte nicht bestätigt werden.",
    "Geometrik eşleştirme toleransları seçilen ölçek varsayımından türetilmiştir; birim çelişkisinde ham koordinatlardaki toleranslar fiziksel olarak güvenilir değildir.":
        "Geometrische Zuordnungstoleranzen werden aus der gewählten Maßstabsannahme abgeleitet; bei einem Einheitenkonflikt sind die Toleranzen in Rohkoordinaten physisch nicht zuverlässig.",
    "Geometrik sınıf adayı ile aynı kodlu kaynak detay başlığı çelişiyor":
        "Der geometrische Klassenkandidat widerspricht dem Quell-Detailtitel mit demselben Code",
    "Geometrik ön tarama: doğrulanmış sınır kalınlığı ({0:.1f} {1}) yazılım içi inceleme eşiğinin ({2:.1f} {3}) altında. Kat yüksekliği, fiziksel eleman türü, süneklik ve uygulanabilir yönetmelik koşulları bilinmediğinden bu bir perde sayımı veya yönetmelik ihlali değildir.":
        "Geometrische Vorprüfung: Die bestätigte Begrenzungsdicke ({0:.1f} {1}) liegt unter der internen Prüfschwelle der Software ({2:.1f} {3}). Da Geschosshöhe, physischer Bauteiltyp, Duktilität und anzuwendende Normbedingungen unbekannt sind, ist dies weder eine Wandzählung noch ein Normverstoß.",
    "Gerçek geometrik çakışma tespit edildi.":
        "Eine echte geometrische Überlappung wurde erkannt.",
    "Geçersiz veya sayısal olarak ayırt edilemeyen eksen güvenilir geometri olarak raporlanmadı.":
        "Eine ungültige oder numerisch nicht unterscheidbare Achse wurde nicht als zuverlässige Geometrie gemeldet.",
    "Geçersiz şiddet: {0}":
        "Ungültiger Schweregrad: {0}",
    "Geçici DXF dosyası oluşturulamadı veya boş.":
        "Die temporäre DXF-Datei konnte nicht erstellt werden oder ist leer.",
    "Geçici DXF doğrulanamadı.":
        "Die temporäre DXF konnte nicht überprüft werden.",
    "Groups use overlapping text-rounding intervals and distinct source geometry. No mean is calculated; grouping is review support only, not calibration.":
        "Gruppen verwenden sich überlappende Rundungsintervalle der Texte und getrennte Quellgeometrie. Es wird kein Mittelwert gebildet; die Gruppierung ist nur Prüfhilfe, keine Kalibrierung.",
    "HATCH bileşik geometrisi mevcut ancak katmanı seçili kolon/perde bağlamında değil; aday olarak sınıflandırılmadı":
        "Zusammengesetzte HATCH-Geometrie liegt vor, ihr Layer gehört aber nicht zum gewählten Stützen-/Wandkontext; sie wurde nicht als Kandidat eingestuft",
    "HATCH sınırı seçili kolon/perde katmanında değil; çoklu, eğri veya çözülemeyen sınır geometri adayı olarak kullanılmadı":
        "Die HATCH-Begrenzung liegt auf keinem gewählten Stützen-/Wand-Layer; eine mehrfache, gekrümmte oder nicht auflösbare Begrenzung wurde nicht als Geometriekandidat verwendet",
    "HATCH sınırı tek kapalı, düzlemsel ve düz kenarlı ortogonal kontur olarak çözülemedi":
        "Die HATCH-Begrenzung konnte nicht als einzelne geschlossene, ebene, geradlinige orthogonale Kontur aufgelöst werden",
    "HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "Die HATCH konnte nicht als einzelne geschlossene ebene Rechteckbegrenzung bestätigt werden",
    "HATCH çoklu path/iç boşluk içeriyor; birleşik kesit sınırı olarak yorumlanmadı":
        "Die HATCH enthält mehrere Pfade/innere Aussparungen; sie wurde nicht als zusammengesetzte Querschnittsbegrenzung interpretiert",
    "Ham WCS mesafesi hesaplanamadı":
        "Der rohe WCS-Abstand konnte nicht berechnet werden",
    "Ham WCS mesafesi sonlu ve sıfırdan büyük olmalıdır":
        "Der rohe WCS-Abstand muss endlich und größer als null sein",
    "Her aks etiketi profil değeri (balon_katmanı, metin_katmanı) ikilisi olmalıdır":
        "Jeder Profilwert der Achsbeschriftung muss ein Paar (Kreis-Layer, Text-Layer) sein",
    "INSERT içindeki HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "Die HATCH innerhalb des INSERT konnte nicht als einzelne geschlossene ebene Rechteckbegrenzung bestätigt werden",
    "INSERT içindeki seçili HATCH tek, kapalı ve düzlemsel dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "Die gewählte HATCH innerhalb des INSERT konnte nicht als einzelne geschlossene ebene Rechteckbegrenzung aufgelöst werden; es wurde kein Stützenkandidat erzeugt.",
    "INSERT içindeki seçili geometrik nesne desteklenen doğrulanmış kolon sınırına çevrilemedi.":
        "Das gewählte geometrische Objekt innerhalb des INSERT konnte nicht in eine unterstützte bestätigte Stützenbegrenzung umgewandelt werden.",
    "INSERT içindeki seçili geometrinin fiziksel kesit ölçüsü doğrulanamadı; kaynak nesne kolon ölçüsü olarak kullanılmadı.":
        "Das physische Querschnittsmaß der gewählten Geometrie innerhalb des INSERT konnte nicht bestätigt werden; das Quellobjekt wurde nicht als Stützenmaß verwendet.",
    "INSERT içindeki seçili katman geometrisi bu analiz yolunda bağımsız kolon sınırı olarak çözümlenmedi.":
        "Die Geometrie des gewählten Layers innerhalb des INSERT wurde in diesem Analysepfad nicht als eigenständige Stützenbegrenzung aufgelöst.",
    "INSERT içindeki {0} nesnesi güvenle dönüştürülemedi":
        "Das Objekt {0} innerhalb des INSERT konnte nicht zuverlässig transformiert werden",
    "INSERT kırpma durumu belirlenemedi; iç aks geometrisi dışlandı.":
        "Der Zuschnittszustand des INSERT konnte nicht bestimmt werden; die innere Achsgeometrie wurde ausgeschlossen.",
    "INSERT kırpma durumu güvenilir biçimde belirlenemedi; iç geometri okunmadı.":
        "Der Zuschnittszustand des INSERT konnte nicht zuverlässig bestimmt werden; die innere Geometrie wurde nicht gelesen.",
    "INSERT çocukları güvenle dönüştürülemedi: {0}":
        "Die Unterobjekte des INSERT konnten nicht zuverlässig transformiert werden: {0}",
    "INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; iç geometri dışlandı.":
        "Die Beziehung des INSERT zum Analysebereich konnte nicht berechnet werden; die innere Geometrie wurde ausgeschlossen.",
    "INSUNITS is a metadata hypothesis. Candidate comparisons can expose local agreement or conflict, but cannot establish whether the header or the exploded annotation is physically correct.":
        "INSUNITS ist eine Metadaten-Hypothese. Kandidatenvergleiche können örtliche Übereinstimmung oder Widersprüche aufzeigen, aber nicht feststellen, ob der Kopf oder die aufgelöste Beschriftung physisch richtig ist.",
    "JSON raporunda desteklenmeyen değer türü: {0}":
        "Nicht unterstützter Werttyp im JSON-Bericht: {0}",
    "JSON raporunda döngüsel veri yapısı desteklenmiyor":
        "Zyklische Datenstrukturen werden im JSON-Bericht nicht unterstützt",
    "KOLON : {0} adet geometrik aday ({1} polyline/circle/line-loop + {2} modelspace HATCH + {3} blok) | açık->kapalı {4} | çakışık silinen {5} | geçersiz silinen {6} | çakışık blok (silinmedi) {7}":
        "STÜTZE : {0} geometrische Kandidaten ({1} Polylinie/Kreis/Linienschleife + {2} HATCH im Modellbereich + {3} Block) | offen->geschlossen {4} | überlappend entfernt {5} | ungültig entfernt {6} | überlappender Block (nicht entfernt) {7}",
    "Kalibrasyon aralığı sonlu değil":
        "Das Kalibrierintervall ist nicht endlich",
    "Kalibrasyon geçersiz veya çelişkili ({0}); analiz yapılmadı. Referansları gözden geçirip kalibrasyonu yeniden hesaplayın.":
        "Die Kalibrierung ist ungültig oder widersprüchlich ({0}); es wurde keine Analyse ausgeführt. Prüfen Sie die Referenzen und berechnen Sie die Kalibrierung neu.",
    "Kalibrasyon katsayısı sonlu ve pozitif olmalıdır":
        "Der Kalibrierfaktor muss endlich und positiv sein",
    "Kalibrasyon referanslarının WCS noktaları seçili analiz bölgesinin dışında; başka plan/detay ölçeği bu bölgeye uygulanmadı. Bölge içinden yeniden kalibre edin.":
        "Die WCS-Punkte der Kalibrierreferenzen liegen außerhalb des gewählten Analysebereichs; der Maßstab eines anderen Grundrisses/Details wurde nicht auf diesen Bereich angewendet. Kalibrieren Sie innerhalb des Bereichs neu.",
    "Kalibrasyon sayısal olarak tutarlı olsa bile referansların tümü birden fazla bağımsız fiziksel kaynakla kullanıcı tarafından doğrulanmış olarak işaretlenmedi; fiziksel ön kontrol yapılmadı.":
        "Auch wenn die Kalibrierung numerisch widerspruchsfrei ist, wurden nicht alle Referenzen vom Benutzer als durch mehr als eine unabhängige physische Quelle bestätigt markiert; es wurde keine physische Vorprüfung ausgeführt.",
    "Kalibrasyon ölçeği 1 {0} = {1:.12g} ham birim; başlık birimi {2}, geometrik hipotez {3}. Kullanıcı kalibrasyonu açıkça seçildi; başlık birim/ölçek çelişkisi gizlenmedi.":
        "Kalibriermaßstab 1 {0} = {1:.12g} Rohwerte; Kopfeinheit {2}, geometrische Hypothese {3}. Die Benutzerkalibrierung wurde ausdrücklich gewählt; der Konflikt zwischen Kopfeinheit und Maßstab wird nicht verborgen.",
    "Kalibrasyon özeti kaynak referanslarıyla uyuşmuyor; yeniden hesaplayın.":
        "Die Kalibrierzusammenfassung passt nicht zu den Quellreferenzen; berechnen Sie sie neu.",
    "Kapalı L kesit, tekil plan etiketi ve aynı bölgedeki açık perde detay başlığıyla eşleşen yön/ayna bağımsız kesit ailesiyle uyuşuyor; fiziksel uygunluk ayrı değerlendirilir":
        "Der geschlossene L-Querschnitt passt zu einer richtungs-/spiegelunabhängigen Querschnittsfamilie, die zu einer eindeutigen Grundrissbeschriftung und einem offenen Wanddetailtitel im selben Bereich passt; die physische Konformität wird getrennt bewertet",
    "Kapalı dikdörtgenin doğrulanmış ham geometri oranı {0}; fiziksel eleman türü belirlenmedi":
        "Das bestätigte Rohgeometrie-Verhältnis des geschlossenen Rechtecks ist {0}; der physische Bauteiltyp wurde nicht bestimmt",
    "Kapalı dikdörtgenin {0}; fiziksel eleman türü belirlenmedi":
        "Geschlossenes Rechteck: {0}; der physische Bauteiltyp wurde nicht bestimmt",
    "Kapalı ortogonal birleşik kesit geometrisi doğrulandı; COLUMN/PERDE fiziksel türü belirlenmedi":
        "Eine geschlossene orthogonale zusammengesetzte Querschnittsgeometrie wurde bestätigt; der physische Typ STÜTZE/WAND wurde nicht bestimmt",
    "Kapalı, düz kenarlı, basit ortogonal sınır; değerler ham çizim birimindedir":
        "Geschlossene, geradlinige, einfache orthogonale Begrenzung; Werte in rohen Zeichnungseinheiten",
    "Kapalı, kompakt LINE döngüsünün içinde birden fazla olası aks etiketi bulundu.":
        "Innerhalb der geschlossenen, kompakten LINE-Schleife wurden mehrere mögliche Achsbeschriftungen gefunden.",
    "Kaynak KZ etiketinde kesit ölçüsü notu bulunmuyor.":
        "Die KZ-Quellbeschriftung trägt keine Querschnittsangabe.",
    "Kaynak LINE uçları kapalı, konveks ve karşılıklı kenarları eşleşen bir çevrim oluşturuyor; tek karakterli/numaralı yazı çevrimin içinde. Bu kayıt sembol çevrimidir, kiriş değildir.":
        "Die Enden der Quell-LINEs bilden eine geschlossene, konvexe Schleife mit übereinstimmenden Gegenkanten; in der Schleife liegt ein Text aus einem Zeichen/einer Nummer. Dieser Eintrag ist eine Symbolschleife, kein Balken.",
    "Kaynak LINE çifti etiketli kapalı aks-balonu çevriminin parçası; kiriş adayı olarak sunulmadı.":
        "Das Quell-LINE-Paar ist Teil einer beschrifteten geschlossenen Achskreis-Schleife; es wurde nicht als Balkenkandidat dargestellt.",
    "Kaynak LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin parçası; kiriş sınıflandırılmadı.":
        "Das Quell-LINE-Paar ist Teil einer geschlossenen Symbolschleife mit wiederholter Achsbeschriftung; es wurde nicht als Balken eingestuft.",
    "Kaynak aks blokları okunurken analiz iptal edildi":
        "Analyse beim Lesen der Quell-Achsblöcke abgebrochen",
    "Kaynak aks bulunamadı; akslar kolon merkezlerinden tahmin edildi.":
        "Keine Quell-Achslinien gefunden; Achslinien wurden aus den Stützenmittelpunkten geschätzt.",
    'Kaynak aks bulunamadı; çizim mimari plan göründüğü için belirsiz adaylardan aks tahmin edilmedi.':
        'Keine Quellachse gefunden; die Zeichnung sieht wie ein Architekturgrundriss aus, daher wurden aus ihren unsicheren Kandidaten keine Achsen geschätzt.',
    "Kaynak aks etiketi güvenilir biçimde eşleştirilemedi.":
        "Die Quell-Achsbeschriftung konnte nicht zuverlässig zugeordnet werden.",
    "Kaynak aks geometrisi bulunamadı; kolon merkezi referansları kaynak aks sayısına veya açıklık hesabına katılmadı.":
        "Keine Quell-Achsgeometrie gefunden; Stützenmittelpunkt-Referenzen wurden weder in die Quell-Achszählung noch in die Spannweitenberechnung aufgenommen.",
    "Kaynak aks katmanındaki çizgi seçilen analiz bölgesinin dışında, fakat aynı plan için türetilen dar bağlam okuma alanında ve plan açıklığı boyunca uzanıyor. Geometri/etiket ilişkisi aday olarak saklandı; komşu planı dışlamak ve gerçek aksı doğrulamak için kaynak balon/etiket veya taşıyıcı hizası ayrıca incelenmeli.":
        "Die Linie auf dem Quell-Achs-Layer liegt außerhalb des gewählten Analysebereichs, aber innerhalb des für denselben Grundriss abgeleiteten schmalen Kontext-Lesebereichs und erstreckt sich entlang der Grundrissspannweite. Die Beziehung Geometrie/Beschriftung wurde als Kandidat gespeichert; um einen benachbarten Grundriss auszuschließen und die tatsächliche Achslinie zu bestätigen, müssen Achskreis/Beschriftung der Quelle oder die Flucht der stützenden Bauteile getrennt geprüft werden.",
    "Kaynak aks ve aks tahmini için kolon bulunamadı":
        "Für Quell-Achslinien und die Achsschätzung wurde keine Stütze gefunden",
    "Kaynak akslar okunurken analiz iptal edildi":
        "Analyse beim Lesen der Quell-Achslinien abgebrochen",
    "Kaynak geometri etikete göre doğrulanamadı.":
        "Die Quellgeometrie konnte nicht gegen die Beschriftung bestätigt werden.",
    "Kaynak geometrisinde sonlu olmayan koordinat var":
        "Die Quellgeometrie enthält eine nicht endliche Koordinate",
    "Perde rolüne seçilen katmanlardaki kapalı konturlar üzerindeki uç temasıdır; kolon rolü listesiyle aynı geometrik ölçüt kullanılır. Geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Açık çizgilerle çizilmiş perdelerin konturu yoktur ve aranmaz.":
        "Endkontakte auf den geschlossenen Konturen der für die Wandrolle gewählten Layer; dasselbe geometrische Kriterium wie bei der Liste der Stützenrolle. Eine geometrische Beobachtung; sie bestätigt weder ein physisches Auflager noch die Eignung des Tragsystems. Mit offenen Linien gezeichnete Wände haben keine Kontur und werden nicht durchsucht.",
    "Kaynak kapalı düşey kontur üzerindeki uç teması geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Bu liste yalnız kolon rolüne seçilen katmanlardaki konturları arar; perde rolündeki katmanlar aranmaz. Listede perde bulunmaması kiriş ucunun perdeye değmediği anlamına gelmez.":
        "Der Endkontakt an der geschlossenen vertikalen Quellkontur ist eine geometrische Beobachtung; er bestätigt weder eine physische Auflagerung noch die Tragfähigkeit des Tragwerks. Diese Liste durchsucht nur die Konturen auf den für die Rolle Stütze gewählten Layern; Layer der Rolle Wand werden nicht durchsucht. Fehlt eine Wand in dieser Liste, heißt das nicht, dass das Balkenende keine Wand berührt.",
    "Kaynak kesit ölçüleri tek bir standart mm/cm/m hipotezini desteklemiyor. Açık kullanıcı birimi yalnız analiz varsayımıdır; fiziksel ölçek doğrulanmadı.":
        "Die Quell-Querschnittsmaße stützen keine einzelne Standardhypothese mm/cm/m. Die ausdrückliche Benutzereinheit ist nur eine Analyseannahme; der physische Maßstab wurde nicht bestätigt.",
    "Kaynak sınır çizgileri aynı seçili katmanda değil.":
        "Die Quellbegrenzungslinien liegen nicht auf demselben gewählten Layer.",
    "Kaynak sınır çizgilerinin tamamı doğrudan modelspace geometrisi değil; INSERT bağlamı çözümlenemedi.":
        "Nicht alle Quellbegrenzungslinien sind direkte Modellbereichsgeometrie; der INSERT-Kontext konnte nicht aufgelöst werden.",
    "Kaynak sınırın düzlemsel WCS uçları doğrulanamadı.":
        "Die ebenen WCS-Enden der Quellbegrenzung konnten nicht bestätigt werden.",
    "Kaynak çevrim içindeki tekrar eden aks etiketi beam etiketi olarak kullanılmadı.":
        "Die wiederholte Achsbeschriftung in der Quellschleife wurde nicht als Balkenbeschriftung verwendet.",
    "Kesit ölçüsü doğrulanamadı":
        "Querschnittsmaß konnte nicht bestätigt werden",
    "Kesit/detay bağlam yazısı var; plan üyeliği ve eleman tekrar ilişkisi doğrulanmadı":
        "Schnitt-/Detailkontexttext liegt vor; Grundrisszugehörigkeit und Wiederholungsbeziehung der Bauteile wurden nicht bestätigt",
    "Kiriş adayı kaynak handle ile güvenilir biçimde eşleştirilemedi.":
        "Der Balkenkandidat konnte nicht zuverlässig einem Quell-Handle zugeordnet werden.",
    "Kiriş adayı olarak sınıflandırılmadı.":
        "Nicht als Balkenkandidat eingestuft.",
    "Kiriş analizi kullanıcı tarafından iptal edildi":
        "Balkenanalyse vom Benutzer abgebrochen",
    "Kiriş parçaları işlenirken analiz iptal edildi":
        "Analyse beim Verarbeiten der Balkenabschnitte abgebrochen",
    "Kiriş ucu kolon merkezine yakalandı (s_fark={0:.2f}, e_fark={1:.2f})":
        "Balkenende auf den Stützenmittelpunkt gefangen (s_diff={0:.2f}, e_diff={1:.2f})",
    "Kiriş çakışma toleransı sonlu ve pozitif olmalıdır":
        "Die Überlappungstoleranz für Balken muss endlich und positiv sein",
    "Kolon etiketi '{0}' ({1}), kullanıcı onaylı etiket ölçeği":
        "Stützenbeschriftung '{0}' ({1}), Beschriftungsmaßstab vom Benutzer bestätigt",
    "Kolon hizalanması ve ek geometrik kayıtlar aday konumunu destekler; yapı aksı olarak bağımsız doğrulanmadı.":
        "Die Stützenflucht und zusätzliche geometrische Einträge stützen die Kandidatenposition; sie wurde nicht unabhängig als Tragwerksachse bestätigt.",
    "Kolon ile kiriş veya perde katmanları çakışıyor; blok içindeki bazı adaylar kiriş/perde motoruna aktarılmadı.":
        "Die Stützen-Layer überschneiden sich mit den Balken- oder Wand-Layern; einige Kandidaten innerhalb von Blöcken wurden nicht an die Balken-/Wand-Engine übergeben.",
    "Kolon kısa kenar medyanı {0:.1f}, çizim cm değil (m/mm) olabilir.":
        "Der Median der kurzen Stützenseite ist {0:.1f}; die Zeichnung ist möglicherweise nicht in cm (m/mm).",
    "Kolon merkezi mesafesi sınır geometrisi veya birleşim topolojisi değildir; fiziksel uç desteği doğrulanmadı.":
        "Der Abstand zum Stützenmittelpunkt ist keine Begrenzungsgeometrie und keine Knotentopologie; die physische Endauflagerung wurde nicht bestätigt.",
    "Kolon merkezi yakalama açık polyline sınırını sıfır uzunluğa indirecekti; kaynak WCS uçları analizde korundu.":
        "Das Fangen auf den Stützenmittelpunkt hätte die offene Polylinienbegrenzung auf die Länge null verkürzt; die WCS-Enden der Quelle wurden in der Analyse beibehalten.",
    "Kolon merkezine analitik uç yakalama çizgiyi sıfır uzunluğa indiriyordu; ham XY uçları analizde korundu.":
        "Das analytische Fangen des Endes auf den Stützenmittelpunkt hat die Linie auf die Länge null verkürzt; die rohen XY-Enden wurden in der Analyse beibehalten.",
    "Kolon merkezlerinin koordinat grubu; kaynak yapı aksı doğrulaması değildir.":
        "Koordinatengruppe von Stützenmittelpunkten; keine Bestätigung einer Tragwerksachse der Quelle.",
    "Kolon ve perde sayıları geometri adaylarıdır, fiziksel eleman adedi değildir; tekil LINE perde sınırı kayıtları perde_sayisi alanına katılmaz":
        "Stützen- und Wandanzahlen sind geometrische Kandidaten, keine physischen Bauteilanzahlen; Wandbegrenzungen aus einer einzelnen LINE sind im Feld perde_sayisi nicht enthalten",
    "Kolon ölçüsü güvenilir biçimde doğrulanamadı; minimum kesit kontrolü yapılamadı.":
        "Das Stützenmaß konnte nicht zuverlässig bestätigt werden; die Mindestquerschnittsprüfung war nicht möglich.",
    "Kolon ölçüsü {0} olduğundan minimum kesit kontrolü yapılamadı.{1}":
        "Das Stützenmaß ist {0}, daher war die Mindestquerschnittsprüfung nicht möglich.{1}",
    "Kullanıcı kalibrasyonu: 1 {0} = {1:.12g} ham CAD birimi. {2} farklı WCS referans aralığı; aralıkların kaynakça bağımsızlığı ayrıca doğrulanmadı. Koordinatlar ve motor geometrileri ham WCS biriminde kalır.":
        "Benutzerkalibrierung: 1 {0} = {1:.12g} CAD-Rohwerte. {2} unterschiedliche WCS-Referenzspannen; die Unabhängigkeit der Quellen der Spannen wurde nicht getrennt geprüft. Koordinaten und Engine-Geometrien bleiben in rohen WCS-Einheiten.",
    "Kullanımdan kaldırıldı: katman adlandırması yönetmelik konusu değildir; eski raporların okunabilmesi için tutulur.":
        "Veraltet: Layer-Benennung ist keine Normanforderung; beibehalten, damit ältere Berichte lesbar bleiben.",
    "KİRİŞ : {0} adet aday | çift çizgiden eksen {1} | tek çizgi {2} | uç yakalanan {3} | çakışık silinen {4} | sıfır boy silinen {5} | kolon dışı uç {6}":
        "BALKEN : {0} Kandidaten | Achse aus Linienpaar {1} | Einzellinie {2} | Ende gefangen {3} | überlappend entfernt {4} | Länge null entfernt {5} | Ende außerhalb der Stütze {6}",
    "LINE uzunluğu ({0:.12g} ham birim) uç yakalama toleransından küçük/eşit; sıfır boy kabul edilmedi ve kaynak çizgi korundu.":
        "Die LINE-Länge ({0:.12g} Rohwerte) ist kleiner oder gleich der Fangtoleranz für Enden; die Länge null wurde nicht akzeptiert und die Quelllinie beibehalten.",
    "MEASUREMENT başlığı farklı: DWG={0}, üretilen DXF={1}; fiziksel birim kararı değildir.":
        "Der Kopf MEASUREMENT unterscheidet sich: DWG={0}, erzeugte DXF={1}; dies ist keine Entscheidung über die physische Einheit.",
    "Mekânsal bileşenler yalnız öneridir; kesişen/uzun geometri, yakın başlıksız çizimler ve blok içi üyelik insan veya açık bölge seçimi gerektirebilir.":
        "Räumliche Komponenten sind nur Vorschläge; sich schneidende/lange Geometrie, nahe Zeichnungen ohne Titel und Zugehörigkeit innerhalb von Blöcken können einen Menschen oder eine ausdrückliche Bereichswahl erfordern.",
    "Metin kapsamı birden fazla yakın balonla örtüştüğü için etiket ilişkisi belirsiz bırakıldı.":
        "Die Beschriftungsbeziehung blieb unsicher, weil die Textausdehnung mehrere nahe Achskreise überdeckt.",
    "Metin yönü tek başına kullanılmadı; ilişki için eksen içi konum veya ölçüyle desteklenen uç yakınlığı da doğrulanmadı.":
        "Die Textrichtung wurde nicht allein verwendet; weder eine Lage in der Achse noch eine durch ein Maß gestützte Nähe zum Ende wurde für die Beziehung bestätigt.",
    "Mevcut geometri tek başına çift sınır kanıtı sağlamadı.":
        "Die vorhandene Geometrie allein lieferte keinen Nachweis einer doppelten Begrenzung.",
    "Mevcut geometrik koşulları sağlayan etiket/geometri ilişkisi tekil değil; kaynak etiketi doğrulanmadı.":
        "Die Beziehung Beschriftung/Geometrie, die die aktuellen geometrischen Bedingungen erfüllt, ist nicht eindeutig; die Quellbeschriftung wurde nicht bestätigt.",
    "Mevcut paralellik, genişlik ve örtüşme eşleştirmesi; fiziksel kiriş doğrulaması değildir.":
        "Aktuelle Zuordnung nach Parallelität, Breite und Überdeckung; keine physische Balkenprüfung.",
    "Modelspace TEXT; font konturu yaklaşık; INSERT/MTEXT/XCLIP ilişkileri çözümlenmedi.":
        "Modelspace-TEXT; Schriftumriss angenähert; Beziehungen INSERT/MTEXT/XCLIP nicht aufgelöst.",
    "Modelspace dışındaki layout ve çizim yöneticisi metadata'sı kopyalanmaz":
        "Layouts außerhalb des Modellbereichs und Metadaten der Zeichnungsverwaltung werden nicht kopiert",
    "Mükerrer/silinen çizgi geometrik çakışması tespit edildi.":
        "Eine geometrische Überlappung doppelter/entfernter Linien wurde erkannt.",
    "Nesne analiz penceresini kesiyor; tam içerme politikası nedeniyle kaynak geometrisi analize kopyalanmadı.":
        "Das Objekt überquert das Analysefenster; nach der Regel vollständiger Enthaltung wurde seine Quellgeometrie nicht in die Analyse kopiert.",
    "Nested INSERT dönüşümü çözümlenemedi; kaynak nesne aday olarak dışlandı.":
        "Die verschachtelte INSERT-Transformation konnte nicht aufgelöst werden; das Quellobjekt wurde als Kandidat ausgeschlossen.",
    "No physical scale is inferred from this observation.":
        "Aus dieser Beobachtung wird kein physischer Maßstab abgeleitet.",
    "Not değeri ile geometrik genişlik sayısal olarak aynı; bu tek başına fiziksel ölçüyü doğrulamaz.":
        "Notizwert und geometrische Breite sind zahlenmäßig gleich; allein bestätigt dies das physische Maß nicht.",
    "Ortak düşey katmandaki sınır açık, eğri, kendini kesen veya düzlemsel ortogonal olmayan geometri olarak çözülemedi":
        "Die Begrenzung auf dem gemeinsamen vertikalen Layer konnte nicht aufgelöst werden; sie ist offen, gekrümmt, selbstschneidend oder keine ebene orthogonale Geometrie",
    "Ortak katman INSERT geometrisi dönüştürülemedi: {0}":
        "Die INSERT-Geometrie des gemeinsamen Layers konnte nicht transformiert werden: {0}",
    "Ortak katman INSERT içindeki geometri güvenle dönüştürülemedi":
        "Die Geometrie innerhalb des INSERT des gemeinsamen Layers konnte nicht zuverlässig transformiert werden",
    "Ortak katman geometrisi geçersiz INSERT ölçeği nedeniyle değerlendirilmedi":
        "Die Geometrie des gemeinsamen Layers wurde wegen eines ungültigen INSERT-Maßstabs nicht bewertet",
    "Ortak katman iç içe INSERT geometrisi değerlendirilmedi":
        "Die verschachtelte INSERT-Geometrie des gemeinsamen Layers wurde nicht bewertet",
    "PAFTA_ACADSHARP_READER dosyası bulunamadı: {0}":
        "PAFTA_ACADSHARP_READER-Datei nicht gefunden: {0}",
    "PERDE : {0} kapalı/outline geometri adayı | eksen {1}":
        "WAND : {0} geschlossene/Umriss-Geometriekandidaten | Achse {1}",
    "Paftanın başlıkları bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'). Bölge seçilmeden bulunan eleman sayıları detay ve tablo çizimlerini de içerebilir.":
        "Die Blatttitel weisen auf ein Detail-/Tabellen-/Absteckblatt statt auf einen Schalplan hin (z. B. '{0}'). Ohne gewählten Bereich können die Bauteilanzahlen auch Detail- und Tabellenzeichnungen enthalten.",
    "Paylaşılan belgede çizim kapsamı belirlenemedi; analiz durduruldu":
        "Der Zeichnungsumfang im gemeinsamen Dokument konnte nicht bestimmt werden; Analyse gestoppt",
    "Per-type modelspace and aggregate block-definition inventories are compared. A lower count for recognized geometric types blocks conversion. Aggregate counts do not prove per-block identity, coordinate, topology, INSERT-transform, or full DWG/DXF equivalence.":
        "Typweise Inventare des Modellbereichs und gesamte Inventare der Blockdefinitionen werden verglichen. Eine geringere Anzahl erkannter geometrischer Typen sperrt die Konvertierung. Gesamtanzahlen beweisen weder Identität je Block noch Koordinaten, Topologie, INSERT-Transformation oder vollständige DWG/DXF-Gleichwertigkeit.",
    "Perde adayı en/boy oranı (uzun/kalınlık={0:.2f} < {1:.1f}) sınırının altında; eleman türü ek kanıtla belirlenmeli":
        "Das Seitenverhältnis des Wandkandidaten liegt unter dem Grenzwert (Länge/Dicke={0:.2f} < {1:.1f}); der Bauteiltyp ist aus weiteren Nachweisen zu bestimmen",
    "Perde geometrisi kesin doğrulanamadı":
        "Die Wandgeometrie konnte nicht eindeutig bestätigt werden",
    "Perde kalınlığı fiziksel eşiğe göre karşılaştırılmadı; ölçek çelişkili veya bağımsız fiziksel doğrulama için yetersiz.":
        "Die Wanddicke wurde nicht mit dem physischen Schwellenwert verglichen; der Maßstab ist für eine unabhängige physische Prüfung widersprüchlich oder unzureichend.",
    "Plan bağlamı için analiz bölgesi belirtilmedi; kaynak etiket eşlemesi belirsiz bırakıldı.":
        "Für den Grundrisskontext wurde kein Analysebereich angegeben; die Zuordnung der Quellbeschriftung blieb unsicher.",
    "Plan başlığı veya iki yapısal etiket ailesi yalnız öneri düzeyinde plan kanıtı sağlıyor":
        "Ein Grundrisstitel oder zwei tragende Beschriftungsfamilien liefern Grundrissnachweise nur auf Vorschlagsebene",
    "Plan başlığı/taşıyıcı etiket aileleri ile kesit/detay başlığı aynı mekânsal bileşende; otomatik üyelik güvenli değil":
        "Grundrisstitel/tragende Beschriftungsfamilien und ein Schnitt-/Detailtitel liegen in derselben räumlichen Komponente; eine automatische Zugehörigkeit ist nicht sicher",
    "Plan geometrisi bir taşıyıcı blok (INSERT) içinde; tüm pafta bölge analizindeki kuralla düzleştirilerek analiz edildi. Ölçü (DIMENSION) gibi desteklenmeyen türler eleman motorlarına aktarılmadı, aks ve etiket okuması kaynak paftadan yapıldı.":
        "Die Grundrissgeometrie liegt in einem Trägerblock (INSERT); sie wurde aufgelöst und mit derselben Regel wie die Bereichsanalyse des ganzen Blatts analysiert. Nicht unterstützte Typen wie Bemaßungen (DIMENSION) wurden nicht an die Bauteil-Engines übergeben; Achslinien und Beschriftungen wurden aus dem Quellblatt gelesen.",
    "Plan kesit geometrisi, aynı çizimde birden fazla açık kolon/perde detay başlığında tekrarlanan tekil kesit sınıfıyla uyuşuyor; bu pafta içi sınıf kanıtıdır, fiziksel birim veya yönetmelik değerlendirmesi değildir":
        "Die Querschnittsgeometrie des Grundrisses passt zu einer eindeutigen Querschnittsklasse, die sich in mehr als einem ausdrücklichen Stützen-/Wanddetailtitel derselben Zeichnung wiederholt; dies ist ein Klassennachweis innerhalb des Blatts, keine Bewertung der physischen Einheit oder der Norm",
    "Poligonun kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "Es konnte nicht bestätigt werden, dass das Polygon ein Balken ist; es wurde als Kandidat beibehalten.",
    "Polyline kapalı, düz kenarlı dikdörtgen olarak doğrulanamadı; kiriş adayı üretilmedi.":
        "Die Polylinie konnte nicht als geschlossenes, geradliniges Rechteck bestätigt werden; es wurde kein Balkenkandidat erzeugt.",
    "Referans kaynağı boş olamaz":
        "Die Referenzquelle darf nicht leer sein",
    "Seçili WCS bölgesinde farklı DIMLFAC bağlamları var. Bu değerler fiziksel ölçeği kanıtlamaz; çizim planı ve detay bölgeleri ayrılmadan fiziksel ön kontrol güvenli sayılamaz.":
        "Im gewählten WCS-Bereich gibt es verschiedene DIMLFAC-Kontexte. Diese Werte beweisen den physischen Maßstab nicht; die physische Vorprüfung kann erst als sicher gelten, wenn Grundriss- und Detailbereiche getrennt sind.",
    "Seçili aks LINE koordinatları sonlu değil; geometri dışlandı.":
        "Die Koordinaten der gewählten Achs-LINE sind nicht endlich; die Geometrie wurde ausgeschlossen.",
    "Seçili aks katmanındaki çizgi dışı geometri aks olarak yorumlanmadı.":
        "Nicht linienförmige Geometrie auf dem gewählten Achs-Layer wurde nicht als Achslinie interpretiert.",
    "Seçili analiz bağlamında tekil kaynak KZ etiketi eşleşmesi doğrulanamadı; INSERT içi metinler eşleştirilmedi.":
        "Im gewählten Analysekontext konnte keine eindeutige Zuordnung einer KZ-Quellbeschriftung bestätigt werden; Texte innerhalb von INSERTs wurden nicht zugeordnet.",
    'Seçili analiz bağlamında yön, ortak sınır aralığı ve kesit şeridi koşullarını sağlayan tekil kiriş etiketi bulunamadı.':
        'Im gewählten Analysekontext wurde keine eindeutige Balkenbeschriftung gefunden, die Richtung, gemeinsamen Randbereich und Querschnittsstreifen erfüllt.',
    "Kaynak INSERT zincirinden WCS'ye taşınan etikette yön, katman ve tekil eşleşme koşulları sağlandı; ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        'Die aus der Quell-INSERT-Kette nach WCS transformierte Beschriftung erfüllt Richtung, Layer und eindeutige Zuordnung; Maßstab und physischer Balken bleiben ungeprüft.',
    "Seçili analiz bölgesinde kesit/detay/merdiven/donatı bağlamı başlığı bulundu. Bu geometri otomatik olarak ana plan elemanı veya aynı kalibrasyon alanı sayılmadı; başlık ve WCS bağlamını inceleyip plan ile detayları ayrı analiz edin.":
        "Im gewählten Analysebereich wurde ein Schnitt-/Detail-/Treppen-/Bewehrungs-Kontexttitel gefunden. Diese Geometrie wurde nicht automatisch als Hauptbauteil des Grundrisses oder als derselbe Kalibrierbereich angesehen; prüfen Sie Titel und WCS-Kontext und analysieren Sie Grundriss und Details getrennt.",
    "Seçili düşey eleman katmanında LINE uçlarından basit, kapalı ve kendini kesmeyen kontur kuruldu; ortogonal olmayan geometri için fiziksel kesit veya eleman türü çıkarılmadı":
        "Auf dem gewählten Layer für vertikale Bauteile wurde aus LINE-Enden eine einfache, geschlossene, sich nicht selbst schneidende Kontur gebildet; für nicht orthogonale Geometrie wurden kein physischer Querschnitt und kein Bauteiltyp abgeleitet",
    "Seçili düşey eleman katmanında LINE uçlarından topolojik olarak kapalı, düzlemsel ve basit bileşik kontur kuruldu; fiziksel eleman türü ayrıca doğrulanmadı":
        "Auf dem gewählten Layer für vertikale Bauteile wurde aus LINE-Enden eine topologisch geschlossene, ebene und einfache zusammengesetzte Kontur gebildet; der physische Bauteiltyp wurde nicht getrennt bestätigt",
    "Seçili katman ve bölgede KZ etiketleri var, ancak hiçbir ilişki doğrulanmadı.":
        "Auf dem gewählten Layer und im Bereich gibt es KZ-Beschriftungen, aber keine Beziehung wurde bestätigt.",
    "Seçili katmandaki HATCH tek, kapalı, düzlemsel ve doğrulanmış dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "Die HATCH auf dem gewählten Layer konnte nicht als einzelne geschlossene, ebene, bestätigte Rechteckbegrenzung aufgelöst werden; es wurde kein Stützenkandidat erzeugt.",
    "Seçili katmandaki eski POLYLINE kapalı, düz kenarlı ve doğrulanmış dikdörtgen 2D kesit olarak çözülemedi.":
        "Die alte POLYLINE auf dem gewählten Layer konnte nicht als geschlossener, geradliniger, bestätigter rechteckiger 2D-Querschnitt aufgelöst werden.",
    "Seçili katmandaki eğik LINE aks olarak sınıflandırılmadı.":
        "Eine schräge LINE auf dem gewählten Layer wurde nicht als Achslinie eingestuft.",
    "Seçili kaynak katman ve analiz bölgesinde doğrudan modelspace KZ etiketi bulunamadı.":
        "Auf dem gewählten Quell-Layer und im Analysebereich wurde keine direkte KZ-Beschriftung im Modellbereich gefunden.",
    "Seçili kiriş katmanında blok içi kaynak geometri bulundu; bu çağrı yolunda blok dönüşüm zinciri kiriş eşleştirmesine aktarılmadı.":
        "Auf dem gewählten Balken-Layer wurde Quellgeometrie innerhalb von Blöcken gefunden; in diesem Aufrufpfad wurde die Block-Transformationskette nicht an die Balkenzuordnung übergeben.",
    "Seçili kiriş katmanındaki HATCH sınırı otomatik olarak kiriş kabul edilmedi; çevrim, boşluk ve sınır ilişkisinin insan incelemesi gerekir.":
        "Die HATCH-Begrenzung auf dem gewählten Balken-Layer wurde nicht automatisch als Balken akzeptiert; Schleifen-, Aussparungs- und Begrenzungsbeziehungen erfordern eine menschliche Prüfung.",
    "Seçili kiriş katmanındaki açık polyline iki noktalı, düzlemsel ve düz bir sınır olarak çözülemedi; kaynak geometri korundu.":
        "Die offene Polylinie auf dem gewählten Balken-Layer konnte nicht als zweipunktige, ebene, gerade Begrenzung aufgelöst werden; die Quellgeometrie wurde beibehalten.",
    "Seçili kolon katmanında doğrulanmış kesit; yapı türü adaydır":
        "Bestätigter Querschnitt auf dem gewählten Stützen-Layer; der Tragwerkstyp ist ein Kandidat",
    "Seçili kolon katmanında iç içe INSERT geometrisi bulundu; dönüşüm zinciri bu analiz yolunda çözümlenmedi.":
        "Auf dem gewählten Stützen-Layer wurde verschachtelte INSERT-Geometrie gefunden; die Transformationskette wurde in diesem Analysepfad nicht aufgelöst.",
    "Seçili perde katmanındaki {0} nesnesi motor tarafından desteklenmiyor":
        "Das Objekt {0} auf dem gewählten Wand-Layer wird von der Engine nicht unterstützt",
    "Seçili planın dışında kalan kaynak aks geometrisi bağlamsal inceleme adayı olarak korundu; kaynak aks sayısına eklenmedi.":
        "Quell-Achsgeometrie außerhalb des gewählten Grundrisses wurde als Kontext-Prüfkandidat beibehalten; sie wurde nicht zur Quell-Achszählung hinzugefügt.",
    "Sonlu olmayan koordinat içeren LINE kiriş analizi dışında bırakıldı.":
        "Eine LINE mit nicht endlicher Koordinate wurde von der Balkenanalyse ausgeschlossen.",
    "Sonlu olmayan koordinat içeren polyline kolon analizi dışında bırakıldı.":
        "Eine Polylinie mit nicht endlicher Koordinate wurde von der Stützenanalyse ausgeschlossen.",
    "Sonlu olmayan yarıçaplı dairesel kolon geometrisi analiz dışında bırakıldı.":
        "Kreisförmige Stützengeometrie mit nicht endlichem Radius wurde von der Analyse ausgeschlossen.",
    "Sıfır veya geçersiz ölçekli INSERT perde geometrisine dönüştürülmedi":
        "Ein INSERT mit Maßstab null oder ungültigem Maßstab wurde nicht in Wandgeometrie umgewandelt",
    "Sıfır/negatif yarıçaplı dairesel kolon elendi (r={0})":
        "Kreisstütze mit Radius null/negativ entfernt (r={0})",
    "Sıfıra yakın uzunluktaki aks katmanı LINE nesnesi dışlandı.":
        "Eine Achs-Layer-LINE mit nahezu null Länge wurde ausgeschlossen.",
    "Sınır doğrulanmadı; perde türü belirlenmedi":
        "Begrenzung nicht bestätigt; Wandtyp nicht bestimmt",
    "Sınır doğrulanmış dikdörtgen değil":
        "Die Begrenzung ist kein bestätigtes Rechteck",
    "Taşıyıcı blok düzleştirilerek analiz edildi; çıktı kaynak dosyanın blok yapısını korumaz. Kaynak dosyadan farklı bir çıktı yolu verin.":
        "Der Trägerblock wurde aufgelöst analysiert; die Ausgabe behält die Blockstruktur der Quelldatei nicht bei. Geben Sie einen Ausgabepfad an, der sich von der Quelldatei unterscheidet.",
    "Tek etiketli balona bağlı; aynı kaynak bağlamında başka aks çizgisiyle devam/kesişim kanıtı yok.":
        "An einen einzelnen beschrifteten Achskreis angeschlossen; kein Nachweis einer Fortsetzung/Kreuzung mit einer anderen Achslinie im selben Quellkontext.",
    "Tek etiketli balonla sınırlı çizgi parçası tam kaynak aks sayılmadı; belirsiz geometri adayı olarak korundu.":
        "Ein von einem einzelnen beschrifteten Achskreis begrenzter Linienabschnitt wurde nicht als vollständige Quell-Achslinie gezählt; er wurde als unsicherer Geometriekandidat beibehalten.",
    "Tek kolon merkezi ve ek geometrik/kaynak kanıtı yok; düşük kanıtlı referanstır.":
        "Ein einzelner Stützenmittelpunkt und keine weiteren geometrischen/Quell-Nachweise; dies ist eine Referenz mit schwachem Nachweis.",
    "Tek çizgi perde sınır kalınlığını doğrulamıyor":
        "Eine einzelne Linie bestätigt die Dicke der Wandbegrenzung nicht",
    "Tek çizginin kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "Es konnte nicht bestätigt werden, dass die einzelne Linie ein Balken ist; sie wurde als Kandidat beibehalten.",
    "Tekil K etiketi gövdesi ve aynı koridorda ölçülen sınır aralığıyla uyumlu ayrı kesit notu bulundu; kaynak çizgi ve metin ilişkisi inceleme adayıdır, fiziksel kiriş doğrulanmadı.":
        "Eine getrennte Querschnittsangabe wurde gefunden, die zum Körper einer eindeutigen K-Beschriftung und zum im selben Korridor gemessenen Begrenzungsabstand passt; die Beziehung zwischen Quelllinie und Text ist ein Prüfkandidat, der physische Balken wurde nicht bestätigt.",
    "Tekil LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin kenarlarıdır; kiriş sınıflandırılmadı.":
        "Das eindeutige LINE-Paar bildet die Kanten einer geschlossenen Symbolschleife mit wiederholter Achsbeschriftung; es wurde nicht als Balken eingestuft.",
    "Tekil kaynak KZ etiketi ilişkisi kurulmadığı için kesit notu geometrik genişlikle karşılaştırılmadı.":
        "Da keine eindeutige Beziehung zu einer KZ-Quellbeschriftung hergestellt wurde, wurde die Querschnittsangabe nicht mit der geometrischen Breite verglichen.",
    "Tekrarlanan açık kaynak çizim topolojisi nedeniyle aday kesin geometrik kiriş olarak sunulmadı; geometri ve handlelar korundu.":
        "Wegen einer sich wiederholenden offenen Quell-Zeichnungstopologie wurde der Kandidat nicht als eindeutiger geometrischer Balken dargestellt; Geometrie und Handles wurden beibehalten.",
    "Tekrarlanan paralel çizgi konumlarının bir ucu ortak tabana, diğer uçları yaklaşık doğrusal değişen sınıra oturuyor. Bu, eğik taşıyıcı sınırında farklı boyda nervür/ikincil çizgi örüntüsünü destekler; tek başına nervür veya fiziksel sınıf kanıtı değildir.":
        "Ein Ende der wiederholten parallelen Linienpositionen liegt auf einer gemeinsamen Basis, die anderen Enden auf einer annähernd linear veränderlichen Begrenzung. Das stützt ein Rippen-/Nebenlinienmuster veränderlicher Länge an einer geneigten Auflagerbegrenzung; allein ist es kein Nachweis einer Rippe oder einer physischen Klasse.",
    "Tüm dosyadaki geometrik adaylar; kat/plan ayrımı yapılmadı":
        "Geometrische Kandidaten in der ganzen Datei; keine Trennung nach Geschoss/Grundriss",
    "Tüm kayıtlar KalibrasyonReferansi olmalıdır":
        "Alle Einträge müssen KalibrasyonReferansi sein",
    "UYARI: seçilen birim {0}, DXF başlığı {1}; birim doğrulanmadı":
        "WARNUNG: gewählte Einheit {0}, DXF-Kopf {1}; Einheit nicht bestätigt",
    "Uzun dikdörtgen ve kiriş bağlantısı var; tekil kaynak eleman etiketi bulunmadığından kolon/perde türü açık kaldı":
        "Langgestrecktes Rechteck mit Balkenanschluss; da keine eindeutige Quellbeschriftung des Bauteils vorliegt, blieb der Stützen-/Wandtyp offen",
    "Uzun kesit: kolon/perde türü için ek kanıt gerekli":
        "Langgestreckter Querschnitt: für den Stützen-/Wandtyp sind weitere Nachweise nötig",
    "Uçları uzak ({0:.2f} > {1}) açık kolon polyline'ı kapatılmadı":
        "Offene Stützen-Polylinie mit entfernten Enden ({0:.2f} > {1}) wurde nicht geschlossen",
    "Uçları yakın ({0:.2f} <= {1}) açık kolon polyline'ı kapatıldı":
        "Offene Stützen-Polylinie mit nahen Enden ({0:.2f} <= {1}) wurde geschlossen",
    "WCS başlangıç ve bitiş koordinatları aynı olan sıfır boylu LINE elendi.":
        "LINE der Länge null mit gleichen WCS-Start- und Endkoordinaten entfernt.",
    "WCS koordinatı":
        "WCS-Koordinate",
    "WCS noktaları aynı boyutta olmalıdır":
        "WCS-Punkte müssen dieselbe Dimension haben",
    "WCS noktası 2 veya 3 koordinat içermelidir":
        "Ein WCS-Punkt muss 2 oder 3 Koordinaten enthalten",
    "XCLIP içeren INSERT aks geometrisi güvenle çözümlenemedi.":
        "INSERT-Achsgeometrie mit XCLIP konnte nicht zuverlässig aufgelöst werden.",
    "XCLIP içeren INSERT bölgede çözülmez; iç içe INSERT en fazla 16 seviye açılır":
        "Ein INSERT mit XCLIP wird im Bereich nicht aufgelöst; verschachtelte INSERTs werden bis zu 16 Ebenen aufgelöst",
    "XCLIP içeren INSERT perde analizi dışında bırakıldı":
        "Ein INSERT mit XCLIP wurde von der Wandanalyse ausgeschlossen",
    "XCLIP içeren ortak katman INSERT geometrisi değerlendirilmedi":
        "INSERT-Geometrie des gemeinsamen Layers mit XCLIP wurde nicht bewertet",
    "XCLIP sınırı çözümlenemediği için INSERT içindeki aks geometrisi okunmadı.":
        "Die Achsgeometrie innerhalb des INSERT wurde nicht gelesen, weil die XCLIP-Begrenzung nicht aufgelöst werden konnte.",
    "XDATA ve özel nesne dictionary ilişkilerinin tamamı garanti edilmez":
        "Nicht alle XDATA- und benutzerdefinierten Objektwörterbuch-Beziehungen sind gewährleistet",
    "XY plan izdüşümü sıfır olan fakat WCS uçları farklı LINE kiriş ekseni olarak işlenmedi; kaynak nesne korundu.":
        "Eine LINE mit null XY-Grundrissprojektion, aber unterschiedlichen WCS-Enden wurde nicht als Balkenachse verarbeitet; das Quellobjekt wurde beibehalten.",
    "Yakın etiket/ölçü notunun özgün kaynak handle ilişkisi doğrulanamadı.":
        "Die ursprüngliche Quell-Handle-Beziehung der nahen Beschriftung/Maßangabe konnte nicht bestätigt werden.",
    "Yakın ölçü notu ile doğrulanmış geometri çelişiyor; ilişki doğrulanmadı":
        "Die nahe Maßangabe widerspricht der bestätigten Geometrie; die Beziehung wurde nicht bestätigt",
    "Yalnız ONERI durumundaki etiket ölçeği kalibrasyona çevrilebilir":
        "Nur ein Beschriftungsmaßstab im Zustand ONERI kann in eine Kalibrierung umgewandelt werden",
    "Yalnız inceleme metriği; etiket eşleşmesi veya fiziksel kiriş kanıtı değildir.":
        "Nur Prüfgröße; keine Beschriftungszuordnung und kein Nachweis eines physischen Balkens.",
    "Yalnız kayan nokta yuvarlaması: 8 koordinat ULP'si belirsizlik aralığının alt fiziksel mesafesine bölünür ve 8 katsayı ULP'si eklenir; çizim veya mühendislik toleransı değildir.":
        "Nur Gleitkomma-Rundung: 8 Koordinaten-ULPs werden durch den unteren physischen Abstand des Unsicherheitsintervalls geteilt und 8 Koeffizienten-ULPs addiert; dies ist keine Zeichen- oder Ingenieurtoleranz.",
    "Yalnız kayan-nokta sayısal gürültüsü seviyesindeki koordinatlar gruplandı; CAD yakınlık eşiği kullanılmadı.":
        "Nur Koordinaten auf der Ebene des numerischen Gleitkommarauschens wurden gruppiert; es wurde kein CAD-Näheschwellenwert verwendet.",
    "Yalnızca {0} geometrik örnek var (en az {1} bağımsız kaynak ve bir doğrulanmış dikdörtgen gerekli)":
        "Nur {0} geometrische Proben (mindestens {1} unabhängige Quellen und ein bestätigtes Rechteck sind erforderlich)",
    "Yerel HATIL kesit notu ve paralel sınır genişliği uyumlu; geometrik kayıt hatıl bağlamı adayıdır, normal kat kirişi veya fiziksel eleman doğrulanmadı.":
        "Die örtliche HATIL-Querschnittsangabe und die Breite der parallelen Begrenzung stimmen überein; der geometrische Eintrag ist ein Kandidat im Ringbalken-Kontext (hatıl), ein regulärer Deckenbalken oder ein physisches Bauteil wurde nicht bestätigt.",
    "Yerel plan etiketi geometriyle ilişkilendirildi; kaynak detay başlığı kesin yapı türü vermiyor.":
        "Die örtliche Grundrissbeschriftung wurde der Geometrie zugeordnet; der Quell-Detailtitel gibt keinen eindeutigen Tragwerkstyp an.",
    "Yerel plan etiketi, aynı kodu taşıyan perde detay başlığıyla eşleşti; bu pafta içi sınıflandırma kanıtıdır, fiziksel doğrulama veya yönetmelik sonucu değildir.":
        "Die örtliche Grundrissbeschriftung passte zu einem Wanddetailtitel mit demselben Code; dies ist ein Klassifizierungsnachweis innerhalb des Blatts, keine physische Prüfung und kein Normergebnis.",
    "aks tahmini : {0} adet kolon merkezinden türetildi; kaynak aks değildir ve doğrulanmamıştır":
        "Achsschätzung : aus {0} Stützenmittelpunkten abgeleitet; keine Quell-Achslinie und nicht bestätigt",
    "analiz bölgesi : {0} | politika: {1}":
        "Analysebereich : {0} | Regel: {1}",
    "aynalanmış (negatif ölçekli) yerleşim":
        "gespiegelte Platzierungen (negativer Maßstab)",
    "birim : {0} | başlık $INSUNITS={1} ({2}) | karar kaynağı: {3} | durum: {4}":
        "Einheit : {0} | Kopf $INSUNITS={1} ({2}) | Entscheidungsquelle: {3} | Status: {4}",
    "blockDefinitionCount is missing or invalid":
        "blockDefinitionCount fehlt oder ist ungültig",
    "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez":
        "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez",
    "doğrulanmış dikdörtgen veya daire çapı örneği yok":
        "keine Probe eines bestätigten Rechtecks oder Kreisdurchmessers",
    "aynı katmanlarda başka CAD gösterimiyle (eski POLYLINE, tarama veya dört çizgi) çizilmiş doğrulanmış kesitler {0} birimini destekliyor, polyline/daire kanıtı ise {1}; otomatik seçim yapılmadı":
        'auf denselben Layern in anderer CAD-Darstellung (alte POLYLINE, Schraffur oder vier Linien) gezeichnete, geprüfte Querschnitte stützen die Einheit {0}, die Polylinien-/Kreisbelege dagegen {1}; keine automatische Auswahl',
    "doğrulanmış geometrik ölçüler farklı birim aralıklarına düşüyor; otomatik seçim yapılmadı":
        "bestätigte geometrische Maße fallen in verschiedene Einheitenbereiche; es wurde keine automatische Wahl getroffen",
    "doğrulanmış geometrik ölçüler güvenilir aralığa uymuyor (medyan {0:.2f})":
        "bestätigte geometrische Maße passen in keinen zuverlässigen Bereich (Median {0:.2f})",
    "dwg_okuyucu yalnızca .dwg girdisi için kullanılabilir":
        "dwg_okuyucu kann nur für .dwg-Eingaben verwendet werden",
    "düşey eleman adayları : {0} (kesin yapı türü değildir)":
        "Kandidaten vertikaler Bauteile : {0} (kein eindeutiger Tragwerkstyp)",
    "dışlanan nesneler : {0} | nedenler: {1}":
        "ausgeschlossene Objekte : {0} | Gründe: {1}",
    "en az 6":
        "mindestens 6",
    "entityCount is missing or invalid":
        "entityCount fehlt oder ist ungültig",
    "fiziksel ön kontrol: {0}":
        "physische Vorprüfung: {0}",
    "geometri ve WCS koordinatları: ham CAD birimi":
        "Geometrie und WCS-Koordinaten: CAD-Rohwerte",
    "geometrik eşleştirme ölçek uyarısı: {0}":
        "Maßstabswarnung der geometrischen Zuordnung: {0}",
    "geometrik ve belirsiz aday toplamı":
        "Summe der geometrischen und unsicheren Kandidaten",
    "geometrik ölçüler tutarlı bir birim aralığını desteklemiyor; otomatik seçim yapılmadı":
        "geometrische Maße stützen keinen widerspruchsfreien Einheitenbereich; es wurde keine automatische Wahl getroffen",
    "giriş : {0}":
        "Eingabe : {0}",
    "kalibrasyon_sonucu KalibrasyonSonucu olmalıdır":
        "kalibrasyon_sonucu muss ein KalibrasyonSonucu sein",
    "katman adı geometri nesnesi varlığını kanıtlamaz":
        "ein Layer-Name beweist nicht, dass Geometrieobjekte vorhanden sind",
    "kaynak aks geometrisi inceleme adayı: {0}; aks sayısına dahil değildir":
        "Prüfkandidat der Quell-Achsgeometrie: {0}; nicht in der Achszählung enthalten",
    "kaynak akslar: {0} LINE kaynak gözlemi | {1} benzersiz koordinat doğrultusu ({2} düşey, {3} yatay)":
        "Quell-Achslinien: {0} LINE-Quellbeobachtungen | {1} eindeutige Koordinatenrichtungen ({2} vertikal, {3} horizontal)",
    "kaynak_belge yalnızca analiz bölgesi veya tek plan beyanıyla kullanılabilir":
        "kaynak_belge kann nur mit einem Analysebereich oder einer Einzelgrundriss-Erklärung verwendet werden",
    "kiriş adayları : {0} geometrik eşleşme | {1} belirsiz":
        "Balkenkandidaten : {0} geometrische Zuordnungen | {1} unsicher",
    "kiriş kanıtları: geometrik çift={0} | kaynak KZ eşleşmesi={1} | etiket belirsiz={2} | uç desteği belirsiz={3} | fiziksel kiriş doğrulandı={4}":
        "Balkennachweis: geometrisches Paar={0} | KZ-Quellzuordnung={1} | Beschriftung unsicher={2} | Endauflagerung unsicher={3} | physischer Balken bestätigt={4}",
    "missing block or invalid scale":
        "Block fehlt oder ungültiger Maßstab",
    "modelspaceTypeCounts does not reconcile with entityCount":
        "modelspaceTypeCounts stimmt nicht mit entityCount überein",
    "motor aday sayaçları: kolon={0} | perde={1} (bağımsız motor sonuçları; tekil eleman sayısı değildir)":
        "Kandidatenzähler der Engine: Stütze={0} | Wand={1} (unabhängige Engine-Ergebnisse; keine eindeutige Bauteilanzahl)",
    "not: kiris_sayisi ve guvenilir_kiris_sayisi fiziksel kiriş adedi değildir.":
        "Hinweis: kiris_sayisi und guvenilir_kiris_sayisi sind keine physischen Balkenanzahlen.",
    "olcek_modeli bir OlcekModeli olmalıdır":
        "olcek_modeli muss ein OlcekModeli sein",
    "ortak katman bileşik kesit inceleme adayları: {0} (geometrik şekil kaydı; fiziksel perde türü doğrulanmadı)":
        "Prüfkandidaten zusammengesetzter Querschnitte auf gemeinsamem Layer: {0} (geometrischer Formeintrag; physischer Wandtyp nicht bestätigt)",
    "perde sınırı olarak incelenen tekil LINE kaydı: {0} (fiziksel perde sayısına dahil edilmedi; tek/çift sınır çizgileri belirsizdir)":
        "als Wandbegrenzung geprüfter Einzel-LINE-Eintrag: {0} (nicht in der physischen Wandanzahl; einfache/doppelte Begrenzungslinien sind unsicher)",
    "reader protocolVersion={0!r}; required version is 1":
        "Leser-protocolVersion={0!r}; erforderlich ist Version 1",
    "source modelspace/block entity type inventories are missing":
        "Inventare der Objekttypen in Modellbereich/Blöcken der Quelle fehlen",
    "sınır sonlu değil":
        "Begrenzung nicht endlich",
    "sınır yok":
        "keine Begrenzung",
    "tekil dikey geometri: {0} aday (kesin yapı elemanı adedi değildir)":
        "eindeutige vertikale Geometrie: {0} Kandidaten (keine eindeutige Anzahl tragender Bauteile)",
    "yan süreç rapor üretmedi":
        "das Hilfsprogramm hat keinen Bericht erzeugt",
    "yeterli geometri {0} birimini destekliyor; başlıkla çelişki otomatik çözülemedi":
        "ausreichend Geometrie stützt die Einheit {0}; der Konflikt mit dem Kopf konnte nicht automatisch gelöst werden",
    "yönetmelik profili : {0} (deneysel; Avrupa paftasıyla doğrulanmadı)":
        "Normprofil : {0} (experimentell; nicht an einem europäischen Blatt validiert)",
    "{0} adet kolonsuz aks kesişimi tespit edildi":
        "{0} Achsschnittpunkte ohne Stütze wurden erkannt",
    "{0} adı {1} bağlamına işaret ediyor; otomatik geometri katmanı seçilmedi.":
        "Der Name {0} verweist auf den Kontext {1}; es wurde kein Geometrie-Layer automatisch gewählt.",
    "{0} birden fazla kategoriyle eşleşiyor: {1}":
        "{0} passt zu mehr als einer Kategorie: {1}",
    "{0} bloğunda sıfır ölçek bulundu, hayalet kolon oluşturulmadı":
        "In Block {0} wurde Maßstab null gefunden; es wurde keine Phantomstütze erzeugt",
    "{0} bloğunda sıfır ölçek bulundu.":
        "In Block {0} wurde Maßstab null gefunden.",
    "{0} bloğunda {1} {2}; geometri dönüşümle doğru okunur.":
        "Block {0}: {1} {2}; die Geometrie wird über die Transformation richtig gelesen.",
    "{0} bloğunda çakışık geometri tespit edildi":
        "In Block {0} wurde überlappende Geometrie erkannt",
    "{0} contains invalid entity counts":
        "{0} enthält ungültige Objektanzahlen",
    "{0} kategorisinde tanınan katman yok.":
        "Kein erkannter Layer in der Kategorie {0}.",
    "{0} katman otomatik tanınamadı.":
        "{0} Layer konnten nicht automatisch erkannt werden.",
    "{0} katmanında yalnız metin/ölçülendirme nesneleri var; otomatik geometri katmanı seçilmedi.":
        "Layer {0} enthält nur Text-/Bemaßungsobjekte; es wurde kein Geometrie-Layer automatisch gewählt.",
    "{0} kiriş ucu kolon merkezine bağlanmadı":
        "{0} Balkenenden wurden nicht mit einem Stützenmittelpunkt verbunden",
    "{0} kirişle ilişkili olabilir; katman adı tek başına otomatik seçim için yeterli değil.":
        "{0} kann mit Balken zusammenhängen; der Layer-Name allein reicht für eine automatische Wahl nicht aus.",
    "{0} sonlu sayı olmalıdır":
        "{0} muss eine endliche Zahl sein",
    "Çakışık dairesel kolon elendi":
        "Überlappende Kreisstütze entfernt",
    "Çakışık kiriş çizgisi elendi":
        "Überlappende Balkenlinie entfernt",
    "Çakışık kolon polyline'ı elendi":
        "Überlappende Stützen-Polylinie entfernt",
    "Çizim birimi güvenilir biçimde belirlenemedi: {0}{1}. Analiz yapılmadı. DXF $INSUNITS başlığını doğrulayın veya birimi açıkça seçin (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).":
        "Die Zeichnungseinheit konnte nicht zuverlässig bestimmt werden: {0}{1}. Es wurde keine Analyse ausgeführt. Prüfen Sie den DXF-Kopf $INSUNITS oder wählen Sie die Einheit ausdrücklich (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).",
    "Çizim içi kesit ölçüleri: kullanıcı doğrulamalı proje ölçeği; bağımsız fiziksel doğrulama ve {0} uygunluk sonucu değildir.":
        "Zeichnungsinterne Querschnittsmaße: Projektmaßstab vom Benutzer bestätigt; keine unabhängige physische Prüfung und kein {0}-Konformitätsergebnis.",
    "Ölçek dönüşümü temsil edilebilir aralığın dışında":
        "Die Maßstabsumrechnung liegt außerhalb des darstellbaren Bereichs",
    "Ölçek katsayısı analiz aralığında temsil edilebilir olmalıdır":
        "Der Maßstabsfaktor muss im Analysebereich darstellbar sein",
    "Ölçek katsayısı analiz eşiklerinde temsil edilebilir olmalıdır":
        "Der Maßstabsfaktor muss bei den Analyseschwellen darstellbar sein",
    "Ölçek katsayısı sonlu ve pozitif olmalıdır":
        "Der Maßstabsfaktor muss endlich und positiv sein",
    "Ölçek çelişkisi saptanmadı; boyut bulguları koşullu ön taramadır, fiziksel eleman sınıfı veya yönetmelik uygunluğu doğrulamaz.":
        "Kein Maßstabskonflikt erkannt; Maßbefunde sind eine bedingte Vorprüfung und bestätigen weder die physische Bauteilklasse noch die Normkonformität.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Vorprüfung: Der Durchmesser der bestätigten Kreisbegrenzung ({0:.1f} {1}) liegt unter dem Wert {2:.1f} {3}, den EN 1998-1:2004 5.5.1.2.2 für primäre seismische Stützen der Duktilitätsklasse DCH angibt. Physische Bauteilklasse, Duktilitätsklasse und Anwendbarkeit der Klausel ließen sich aus diesem Blatt nicht bestimmen; dies ist keine Feststellung eines Normverstoßes.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Vorprüfung: Der Durchmesser der bestätigten Kreisbegrenzung ({0:.1f} {1}) liegt unter dem Wert {2:.1f} {3}, den TBDY 2018 7.3.1.1 (Türkische Erdbebenvorschrift für Gebäude) für Stützen hoher Duktilität angibt. Physische Bauteilklasse, Duktilitätsniveau und Anwendbarkeit der Klausel ließen sich aus diesem Blatt nicht bestimmen; dies ist keine Feststellung eines Normverstoßes.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Vorprüfung: Die kurze Seite der bestätigten Rechteckbegrenzung ({0:.1f} {1}) liegt unter dem Wert {2:.1f} {3}, den EN 1998-1:2004 5.5.1.2.2 für primäre seismische Stützen der Duktilitätsklasse DCH angibt. Physische Bauteilklasse, Duktilitätsklasse und Anwendbarkeit der Klausel ließen sich aus diesem Blatt nicht bestimmen; dies ist keine Feststellung eines Normverstoßes.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Vorprüfung: Die kurze Seite der bestätigten Rechteckbegrenzung ({0:.1f} {1}) liegt unter dem Wert {2:.1f} {3}, den TBDY 2018 7.3.1.1 (Türkische Erdbebenvorschrift für Gebäude) für Stützen hoher Duktilität angibt. Physische Bauteilklasse, Duktilitätsniveau und Anwendbarkeit der Klausel ließen sich aus diesem Blatt nicht bestimmen; dies ist keine Feststellung eines Normverstoßes.",
    "Özel ölçek tek fiziksel referansa dayanıyor; bağımsız ikinci referansla tutarlılık kontrolü yok.":
        "Der benutzerdefinierte Maßstab beruht auf einer einzigen physischen Referenz; es gibt keine Konsistenzprüfung mit einer unabhängigen zweiten Referenz.",
    "çıkış : {0}":
        "Ausgabe : {0}",
    "ölçülen oran 6.0 ±0.001: tam 6 kabul edildi (TBDY 2018 7.6.1.2 \"en az altı\")":
        "gemessenes Verhältnis 6.0 ±0.001: als genau 6 angenommen (TBDY 2018 7.6.1.2, Türkische Erdbebenvorschrift für Gebäude: \"mindestens sechs\")",
    "özel ölçek: 1 {0} = {1:.12g} ham CAD birimi | durum: {2} | referans: {3} (farklı WCS aralığı: {4}; kaynakların bağımsızlığı doğrulanmadı)":
        "benutzerdefinierter Maßstab: 1 {0} = {1:.12g} CAD-Rohwerte | Status: {2} | Referenzen: {3} (unterschiedliche WCS-Spannen: {4}; Unabhängigkeit der Quellen nicht bestätigt)",
    "İki kaynak sınır çizgisinin ortak boyuna aralığı ve genişliği doğrulanamadı.":
        "Der gemeinsame Längsbereich und die Breite der beiden Quellbegrenzungslinien konnten nicht bestätigt werden.",
    "İsteğe bağlı ACadSharp yan süreci bulunamadı. Araç paketini derleyin veya PAFTA_ACADSHARP_READER ile çalıştırılabilir dosya/DLL yolunu belirtin.":
        "Das optionale ACadSharp-Hilfsprogramm wurde nicht gefunden. Erstellen Sie das Werkzeugpaket oder geben Sie den Pfad der ausführbaren Datei/DLL mit PAFTA_ACADSHARP_READER an.",
    "İç içe INSERT geometrisi perde analizine katılmadı":
        "Verschachtelte INSERT-Geometrie wurde nicht in die Wandanalyse aufgenommen",
    "İç içe INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; geometri dışlandı.":
        "Die Beziehung des verschachtelten INSERT zum Analysebereich konnte nicht berechnet werden; die Geometrie wurde ausgeschlossen.",
    "… {0} ek okuyucu bildirimi":
        "… {0} weitere Hinweise des Lesers",
    "kolon katmanlarında yalnız dört ayrı çizgiden oluşan {0} dikdörtgen var (polyline, daire veya tarama yok); kısa kenar medyanı {1:g} çizim birimi: mm ise {2:g} cm, cm ise {3:g} cm, m ise {4:g} cm. Çizgi dikdörtgenleri birimi tek başına belirlemez; kolonlar sembol olarak çizilmiş de olabilir":
        "die Stützen-Layer enthalten nur {0} Rechtecke aus vier getrennten Linien (keine Polylinie, kein Kreis, keine Schraffur); Median der kurzen Seite {1:g} Zeichnungseinheiten: {2:g} cm bei mm, {3:g} cm bei cm, {4:g} cm bei m. Linienrechtecke allein bestimmen die Einheit nicht; die Stützen können auch als Symbole gezeichnet sein",
    " (hepsi aynı ölçüde)":
        " (alle gleich groß)",
    "Aynı katmandaki dikdörtgen kolonların kısa kenar medyanının dörtte birinden küçük {0} daire kolon sayılmadı (işaret noktası veya donatı çizimi gibi); kaynak nesneler korundu.":
        "{0} Kreise, die kleiner als ein Viertel des Medians der kurzen Seite der Rechteckstützen auf demselben Layer sind, wurden nicht als Stützen gezählt (wie Markierungspunkte oder Stäbe gezeichnet); die Quellobjekte wurden beibehalten.",
    " Seçili bölgede yeterli kolon etiketi yok; ölçek paftanın tamamındaki kolon etiketlerinden okundu, bölgedeki kolonlar aynı ölçeği doğruluyor.":
        " Im gewählten Bereich gibt es zu wenige Stützenbeschriftungen; der Maßstab wurde aus den Stützenbeschriftungen des ganzen Blatts gelesen, und die Stützen im Bereich bestätigen ihn.",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; en/boy oranı {1}; yalnız geometrik aday":
        "Gleich langes, offenes paralleles Linienpaar auf der Wand-Ebene; Bauteilbezeichnung ({0}) mit passendem Abstand im Streifen; Seitenverhältnis {1}; nur geometrischer Kandidat",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; oran geometrik perde adaylığı için {1}":
        "Gleich langes, offenes paralleles Linienpaar auf der Wand-Ebene; Bauteilbezeichnung ({0}) mit passendem Abstand im Streifen; Verhältnis für einen geometrischen Wandkandidaten {1}",
    "Perde katmanı perde etiketlerinden seçildi: {0} ({1}/{2} etiket, etiketin iki ölçüsü çizgi çiftiyle eşleşti)":
        "Wandebene aus den Wandbezeichnungen gewählt: {0} ({1}/{2} Bezeichnungen; beide Maße der Bezeichnung passten zu einem Linienpaar)",
    "TBDY":
        "TBDY (Türkische Erdbebenvorschrift für Gebäude)",
    "EN 1998-1":
        "EN 1998-1 (Eurocode 8)",
    'Birim geometriden otomatik {0} seçildi, ancak kolon yazıları başka bir ölçek gösteriyor: {1} ({2} eşleşme). Ölçüler yazılı kesitlerle uyuşmuyor olabilir; bildiğiniz bir ölçüyle doğrulayın.':
        'Die Einheit wurde automatisch aus der Geometrie als {0} gewählt, die Stützenbeschriftungen zeigen jedoch einen anderen Maßstab: {1} ({2} Treffer). Die Maße stimmen möglicherweise nicht mit den beschrifteten Querschnitten überein; prüfen Sie sie an einem bekannten Maß.',
    'Kolon yazıları paftada birden çok çizim ölçeği gösteriyor. Birim geometriden otomatik {0} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.':
        'Die Stützenbeschriftungen zeigen auf diesem Blatt mehr als einen Zeichnungsmaßstab. Die Einheit wurde automatisch aus der Geometrie als {0} gewählt; in einem anderen Maßstab gezeichnete Teile werden falsch gemessen. Wählen Sie einen einzelnen Grundriss als Analysebereich.',
    'Aday, bütün başlıkları kesit ya da görünüş adı olan bir çizimin içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'Der Kandidat liegt in einer Zeichnung, deren Titel ausschließlich Schnitte oder Ansichten benennen; er wurde nicht als Balken des Grundrisses bestätigt. Die Quellgeometrie wurde nicht entfernt.',
    'Aday, kot işaretleri yükseklikleriyle orantılı duran bir düşey görünüşün (kesit ya da cephe) içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'Der Kandidat liegt in einer vertikalen Darstellung (Schnitt oder Ansicht), deren Höhenkoten proportional zu ihren Werten stehen; er wurde nicht als Balken des Grundrisses bestätigt. Die Quellgeometrie wurde nicht entfernt.',
    '{0} nesnenin uzunluğu sıfır ya da sonlu olmayan ekstrüzyon vektörü (0, 0, 1) kabul edildi; kaynak dosya değiştirilmedi':
        'Der Extrusionsvektor von {0} Objekten mit Länge null oder nicht endlichen Werten wurde als (0, 0, 1) angenommen; die Quelldatei wurde nicht geändert',
    'Görünmez işaretli {0} nesne analiz dışında bırakıldı ve hiçbir eleman sayımına katılmadı':
        '{0} als unsichtbar markierte Objekte wurden von der Analyse ausgeschlossen und in keiner Bauteilzählung berücksichtigt',
    'Blok kırpma (XCLIP) sınırının tamamen dışında kalan kolon geometrisi çizimde görünmez; sayılmadı.':
        'Stützengeometrie, die vollständig außerhalb der Blockzuschneidegrenze (XCLIP) liegt, ist in der Zeichnung nicht sichtbar; sie wurde nicht gezählt.',
    'Kolon geometrisi blok kırpma (XCLIP) sınırını kesiyor; görünen kısmı belirsiz olduğundan kolon olarak sayılmadı.':
        'Die Stützengeometrie schneidet die Blockzuschneidegrenze (XCLIP); ihr sichtbarer Teil ist ungewiss, daher wurde sie nicht als Stütze gezählt.',
    'Blok kırpma (XCLIP) sınırı güvenilir biçimde çözülemedi; bu bloktaki geometri için kesin kolon sonucu üretilmedi.':
        'Die Blockzuschneidegrenze (XCLIP) konnte nicht zuverlässig aufgelöst werden; für die Geometrie in diesem Block wurde kein eindeutiges Stützenergebnis erzeugt.',
    "Hükmün kaynağı ve sayısı birincil metinden doğrulanmadı; kontrol etkin değil.":
        "Quelle und Wert der Bestimmung wurden nicht aus einem Primärtext verifiziert; die Prüfung ist nicht aktiv.",
    "Profil, deprem tasarım hükümlerinin bu ülkede uygulanmadığını belirtiyor.":
        "Das Profil gibt an, dass Erdbebenbemessungsregeln in diesem Land nicht angewendet werden.",
    "Hüküm {0} için; eleman sınıfı {1}.":
        "Die Bestimmung gilt für {0}; die Elementklasse ist {1}.",
    "Hüküm bu geometri türü için değil ({0}).":
        "Die Bestimmung gilt nicht für diesen Geometrietyp ({0}).",
    "Hüküm {0} = {1} için; verilen değer {2}.":
        "Die Bestimmung gilt für {0} = {1}; der angegebene Wert ist {2}.",
    "Eksik girdi: {0}.":
        "Fehlende Eingabe: {0}.",
    "Plan kesitindeki ölçünün eşikle karşılaştırılmasıdır; yönetmelik uygunluk kararı değildir.":
        "Ein Vergleich des Grundrissquerschnittsmaßes mit dem Grenzwert; keine Entscheidung über die Normkonformität.",
    "Geometrik ön taramadır: SCA yönetmelik uygunluk kararı vermez, statik hesap yapmaz.":
        "Geometrische Vorprüfung: SCA entscheidet nicht über die Normkonformität und führt keine statischen Berechnungen durch.",
    "Düşey elemanlar {0} ayrık çizim kümesinde toplanıyor (eleman adetleri: {1}). Sayım bütün kümeleri kapsar; tek bir kat planı bekleniyorsa bölge seçerek yeniden analiz edin.":
        "Die vertikalen Bauteile bilden {0} getrennte Zeichnungsgruppen (Bauteilanzahl: {1}). Die Zählung umfasst alle Gruppen; wird ein einzelner Grundriss erwartet, einen Bereich wählen und erneut analysieren.",
    "Küme {0} ile küme {1} aynı eleman düzenini farklı ölçekte gösteriyor (ölçek oranı {2}): bir plan ile büyütülmüş ya da küçültülmüş kopyası olabilir. Eleman silinmedi; iki küme de sayıma dahildir.":
        "Gruppe {0} und Gruppe {1} zeigen dieselbe Bauteilanordnung in unterschiedlichem Maßstab (Maßstabsverhältnis {2}): möglicherweise ein Grundriss und seine vergrößerte oder verkleinerte Kopie. Kein Bauteil wurde entfernt; beide Gruppen werden gezählt.",
    "Aynı eleman düzeni {0} kümede aynı ölçekte tekrarlanıyor (kümeler: {1}; küme başına {2} eleman). Ayrı çizilmiş kat planları, aynı planın kopyaları ya da tek yapının eş blokları olabilir. Eleman silinmedi; bütün kümeler sayıma dahildir.":
        "Dieselbe Bauteilanordnung wiederholt sich im selben Maßstab in {0} Gruppen (Gruppen: {1}; je {2} Bauteile). Es können getrennt gezeichnete Grundrisse, Kopien eines Grundrisses oder gleiche Blöcke eines Bauwerks sein. Kein Bauteil wurde entfernt; alle Gruppen werden gezählt.",
    "{0} düşey elemanı öbürlerinden ayıran boşluk ayrım eşiğinin tam üstünde (boşluk {1}, eşik {2} çizim birimi): sayısal hata payı içinde karar verilemedi. Elemanlar aynı kümede bırakıldı.":
        "Der Abstand, der {0} vertikale Bauteile von den übrigen trennt, liegt genau auf der Trennschwelle (Abstand {1}, Schwelle {2} Zeichnungseinheiten): innerhalb des Rundungsfehlers war keine Entscheidung möglich. Die Bauteile blieben in derselben Gruppe.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitin kenar oranıyla ({3}) uyuşmuyor. Etiket ile eleman ilişkisi yakınlığa dayanır; geometri değiştirilmedi.":
        "Querschnittsbeschriftung \"{0}\" ({1}/{2}) stimmt nicht mit dem Seitenverhältnis des gezeichneten Querschnitts ({3}) überein. Die Beschriftung ist dem Bauteil über die Nähe zugeordnet; die Geometrie wurde nicht geändert.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitle ({3}/{4} çizim birimi) aynı oranda ama farklı büyüklükte: kesit, çizimin uyumlu etiketlerine göre {5} kat çizilmiş. Büyütülmüş ya da küçültülmüş bir detay olabilir; etiket ile eleman ilişkisi yakınlığa dayanır, geometri değiştirilmedi.":
        "Die Querschnittsbeschriftung \"{0}\" ({1}/{2}) hat dasselbe Seitenverhältnis wie der gezeichnete Querschnitt ({3}/{4} Zeichnungseinheiten), aber eine andere Größe: Der Querschnitt ist {5}-mal so groß gezeichnet, wie es die übereinstimmenden Beschriftungen der Zeichnung ergeben. Es kann ein vergrößertes oder verkleinertes Detail sein; die Zuordnung von Beschriftung und Bauteil beruht auf Nähe, die Geometrie wurde nicht geändert.",
    " Çizimde blok içine yazılmış {0} kesit etiketi var; etiketten ölçek önerisi blok içindeki yazıları kullanmaz (desteklenmiyor), bu yüzden etiketlerden ölçek önerilemedi.":
        " Die Zeichnung enthält {0} Querschnittsbeschriftungen innerhalb von Blöcken; der Maßstabsvorschlag aus Beschriftungen verwendet keine Texte in Blöcken (nicht unterstützt), daher konnte aus den Beschriftungen kein Maßstab vorgeschlagen werden.",
    "{0} kesit etiketi yanındaki elemanın kesitiyle uyuşmuyor, ancak bu kodların ({1}) tespit edilen elemanlara ait olduğu gösterilemedi: etiketlerin ait olduğu elemanlar tespit edilmemiş olabilir. Hiçbir eleman adlandırılmadı.":
        "{0} Querschnittsbeschriftungen stimmen nicht mit dem Querschnitt des benachbarten Bauteils überein, es ließ sich jedoch nicht zeigen, dass diese Kürzel ({1}) zu erkannten Bauteilen gehören: Die beschriebenen Bauteile wurden möglicherweise nicht erkannt. Kein Bauteil wurde benannt.",
    "{0} kesit etiketi çizilen ölçülerden ortak bir çarpanla ayrılıyor (etiket cm / çizim birimi = {1}; seçili birime göre beklenen {2}). Birim ya da ölçek seçimi ya da etiketler hatalı olabilir.":
        "{0} Querschnittsbeschriftungen weichen um einen gemeinsamen Faktor von den gezeichneten Maßen ab (Beschriftung cm je Zeichnungseinheit = {1}; erwartet {2} für die gewählte Einheit). Die Einheiten- oder Maßstabswahl oder die Beschriftungen können falsch sein.",
    "Aynı düşey eleman konturu birden çok kez çizilmiş: konturlar çizim toleransı içinde çakışıyor. Eleman silinmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Derselbe Umriss eines vertikalen Bauteils ist mehrfach gezeichnet: Die Umrisse decken sich innerhalb der Zeichentoleranz. Es wurde kein Bauteil entfernt; jeder Umriss bleibt in der Zählung ein eigener Kandidat.",
    "Düşey eleman konturları planda üst üste biniyor (kaydırılmış ya da döndürülmüş aynı kontur, iç içe ya da kısmen örtüşen konturlar). Eleman silinmedi ya da birleştirilmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Umrisse vertikaler Bauteile überlappen sich im Grundriss (derselbe Umriss verschoben oder gedreht, ein Umriss in einem anderen oder teilweise überlappende Umrisse). Es wurde kein Bauteil entfernt oder zusammengefasst; jeder Umriss bleibt in der Zählung ein eigener Kandidat.",
    "{0} düşey eleman adayının {1} tanesi {2} grupta üst üste biniyor. Adaylar en az {3}, en çok {0} ayrı elemanı gösterir; sayım satırları aday sayısını verir.":
        "{1} der {0} Kandidaten für vertikale Bauteile überlappen sich in {2} Gruppen. Die Kandidaten stehen für mindestens {3} und höchstens {0} getrennte Bauteile; die Zählzeilen geben die Anzahl der Kandidaten an.",
    "{0} düşey eleman çiftinin planda örtüşüp örtüşmediği karara bağlanamadı (konturu doğrulanmayan eleman: {1}; tolerans elemandan büyük: {2}; derinlik belirlenemedi: {3}). Bu çiftler sayım aralığına katılmadı.":
        "Für {0} Paare vertikaler Bauteile konnte nicht entschieden werden, ob sie sich im Grundriss überlappen (Bauteil ohne geprüften Umriss: {1}; Toleranz größer als das Bauteil: {2}; Tiefe nicht bestimmt: {3}). Diese Paare gehen nicht in das Zählintervall ein.",
    'Kolon katmanında ({0}) perde oranında {1} açık çizgi çifti bulundu; etiket okunmadan, yalnız geometriyle perde adayı sayıldı':
        'Auf dem Stützen-Layer ({0}) wurden {1} offene Linienpaare im Wandverhältnis gefunden; sie wurden allein nach der Geometrie, ohne Beschriftung, als Wandkandidaten gezählt',
    'Kolon katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Zwei parallele Kantenlinien auf dem Stützen-Layer: Abstand in Wanddicke, gemeinsame Länge im Wandverhältnis, ein Ende steht an einem vertikalen Bauteil; ohne Beschriftung, nur geometrischer Wandkandidat, Bauwerksart/Normkonformität nicht geprüft',
    'Kolon kalemiyle çizilmiş kiriş katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Zwei parallele Kantenlinien auf einem Balken-Layer mit dem Stift der Stützen: Abstand in Wanddicke, gemeinsame Länge im Wandverhältnis, ein Ende steht an einem vertikalen Bauteil; ohne Beschriftung, nur geometrischer Wandkandidat, Tragwerksart/Normkonformität nicht geprüft',
    'Kiriş katmanı {0} kolon konturlarıyla aynı kalemle (renk ve çizgi kalınlığı) çizilmiş, öbür kiriş katmanı daha ince: bu katmanda perde oranındaki {1} çizgi çifti etiket okunmadan perde adayı sayıldı, bunlardan çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        'Balken-Layer {0} ist mit dem Stift der Stützenumrisse (Farbe und Linienstärke) gezeichnet, der andere Balken-Layer mit einem dünneren: {1} Linienpaare im Wandverhältnis auf diesem Layer wurden ohne Beschriftung als Wandkandidaten gezählt, die {2} daraus entstandenen Balkenkandidaten wurden aus der Balkenliste entfernt',
    'Kolon katmanı adıyla bulunamadı; kesit ölçüsündeki kapalı konturların çoğu {0} katmanında ({1}/{2}). Bu katman kolon katmanı olarak okundu; etiket kullanılmadı.':
        'Kein Stützen-Layer nach Namen gefunden; die meisten geschlossenen Konturen in Querschnittsgröße liegen auf Layer {0} ({1}/{2}). Dieser Layer wurde als Stützen-Layer gelesen; keine Beschriftung wurde verwendet.',
    'Kiriş katmanı adıyla bulunamadı; kolonlara dayanan çizgilerin çoğu {0} katmanında ({1}/{2}). Bu katman kiriş katmanı olarak okundu; etiket kullanılmadı.':
        'Kein Balken-Layer nach Namen gefunden; die meisten an den Stützen endenden Linien liegen auf Layer {0} ({1}/{2}). Dieser Layer wurde als Balken-Layer gelesen; keine Beschriftung wurde verwendet.',
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığı ve ortak boyu perde oranında; kiriş de perde de olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Zwei parallele Kantenlinien an einer Stütze: Abstand in Wanddicke, gemeinsame Länge im Wandverhältnis; dies kann ein Balken oder eine Wand sein. Kein unterscheidender Nachweis (Balkenbeschriftung, gestrichelter Linientyp oder anderer Stift als die Stützen); keine eindeutige Rolle zugewiesen',
    '{0} kiriş adayı kesilmiş düşey eleman biçiminde (kolona dayanan, perde kalınlığında iki paralel yüz) ve kirişi düşey elemandan ayıran kanıt yok: güvenilir kiriş listesinden belirsize alındı, iki yorum da raporda':
        '{0} Balkenkandidaten haben die Form eines geschnittenen vertikalen Bauteils (zwei parallele Kanten an einer Stütze, im Abstand einer Wanddicke) und nichts unterscheidet Balken von vertikalem Bauteil: aus der Liste zuverlässiger Balken nach unsicher verschoben, beide Deutungen stehen im Bericht',
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığında, ortak boyu perde oranının altında; kiriş de kesilmiş kısa bir düşey eleman da olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Zwei parallele Kantenlinien an einer Stütze: Abstand in Wanddicke, gemeinsame Länge unter dem Wandverhältnis; dies kann ein Balken oder ein kurzes geschnittenes vertikales Bauteil sein. Kein unterscheidender Nachweis (Balkenbeschriftung, gestrichelter Linientyp oder anderer Stift als die Stützen); keine eindeutige Rolle zugewiesen',
    'Yerel mimari plan bağlamı: eleman, mahal adları olan ve statik plan başlığı taşımayan bir plan bölgesinde; kendi eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        'Lokaler Architekturplan-Kontext: das Bauteil liegt in einem Planbereich mit Raumnamen und ohne Tragwerksplan-Titel; es hat keine eigene Bauteilbeschriftung; nicht als tragendes Bauteil bestätigt',
    'Karışık çizimde {0} plan bölgesi mimari plan görünüyor (mahal adları var, statik plan başlığı yok): bu bölgelerdeki etiketsiz {1} düşey ve {2} kiriş adayı belirsiz bırakıldı, silinmedi':
        'In einer gemischten Zeichnung sehen {0} Planbereiche wie Architekturpläne aus (Raumnamen, kein Tragwerksplan-Titel): {1} unbeschriftete vertikale und {2} Balkenkandidaten dort wurden als unsicher belassen, nicht entfernt',
    '{0} düşey eleman hiçbir plan bölgesine düşmüyor; bağlamı bilinmiyor, sınıfı değiştirilmedi, kaynak çizimle inceleyin':
        '{0} vertikale Bauteile liegen in keinem Planbereich; ihr Kontext ist unbekannt, ihre Klasse bleibt unverändert; mit der Quellzeichnung prüfen',
    'Oy {0}/{1}; başka katmanları gösteren balonlar da var ({2}): aksları kaynak çizimle karşılaştırın.':
        'Stimmen {0}/{1}; einige Kreise zeigen auf andere Layer ({2}): Achsen mit der Quellzeichnung vergleichen.',
    'Aks balonlarından çıkan çizgiler birden çok katmanı gösteriyor ({0}); hiçbiri oyların yeterli payını almadı. Aks katmanı seçilmedi, bilinmiyor.':
        'Die Linien aus den Achskreisen zeigen auf mehrere Layer ({0}); keiner erhielt einen ausreichenden Stimmenanteil. Kein Achsen-Layer gewählt, er ist unbekannt.',
    "Aks balonları '{0}' katmanını gösteriyor, ancak çizimin bütün geometrisi bu tek katmanda; aks çizgileri kolon, perde ve kiriş çizgilerinden katman adıyla ayrılamıyor. Aks katmanı seçilmedi, bilinmiyor.":
        "Die Achsblasen zeigen auf den Layer '{0}', aber die gesamte Zeichnung liegt auf diesem einen Layer; Achslinien lassen sich nicht über den Layernamen von Stützen-, Wand- und Balkenlinien unterscheiden. Kein Achslayer gewählt; er ist unbekannt.",
    'Perde katmanı bilinmiyor: rolü adından anlaşılmayan bir katmanda perde kalınlığında ve perde oranında bir geometri var ve bir taşıyıcı çizgiye ya da düşey elemana dayanıyor. Mimari duvar da aynı geometriyi verir; perde sayılmadı, insan denetimi gerekir':
        'Wandlayer unbekannt: auf einem Layer ohne Rolle im Namen liegt eine Geometrie mit Wanddicke und Wandverhältnis, die an einer tragenden Linie oder einem vertikalen Bauteil anliegt. Eine Architekturwand ergibt dieselbe Geometrie; nicht als Wand gezählt, menschliche Prüfung nötig',
    'Perde katmanı adıyla bulunamadı; {0} katmanında perde geometrisinde {1} çizgi çifti var. Mimari duvardan ayrılamadığı için perde sayılmadı, belirsiz aday olarak listelendi':
        'Kein Wandlayer über den Namen gefunden; Layer {0} enthält {1} Linienpaare mit Wandgeometrie. Sie lassen sich nicht von Architekturwänden unterscheiden, wurden daher nicht als Wand gezählt und als unentschiedene Kandidaten aufgeführt',
    "Paftada kalıp planı başlığı yok, ancak {0} kiriş etiketi etikette yazan genişlikteki paralel çizgi çiftlerinin arasında duruyor; pafta detaylarla birlikte bir kalıp planı içeriyor olarak değerlendirildi.":
        "Das Blatt hat keinen Titel eines Schalplans, aber {0} Balkenbeschriftungen liegen zwischen parallelen Linienpaaren im Abstand der angegebenen Breite; das Blatt wurde als Schalplan mit Details gewertet.",
    "Kiriş katmanı adıyla bulunamadı; {0} katmanında kolonlara dayanan kiriş yüzü çiftleri var ve {1}/{2} kiriş etiketi bu katmandaki, etikette yazan genişlikteki çizgi çiftlerinin arasında duruyor. İki bağımsız gözlem aynı katmanı gösterdiği için bu katman kiriş katmanı olarak okundu.":
        "Kein Balkenlayer über den Namen gefunden; Layer {0} enthält an Stützen endende Balkenkantenpaare, und {1}/{2} Balkenbeschriftungen liegen zwischen Linienpaaren dieses Layers im Abstand der angegebenen Breite. Zwei unabhängige Beobachtungen nennen denselben Layer, daher wurde er als Balkenlayer gelesen.",
    "Kolon-kiriş ağı dışında: kiriş ekseni ne bir düşey elemana ne de ona bağlı bir kirişe ulaşıyor; kesit, donatı veya birleşim detayı çizgisi olabilir. Silinmedi, plan kirişi olarak doğrulanmadı":
        "Außerhalb des Stützen-Balken-Netzes: die Balkenachse erreicht weder ein vertikales Bauteil noch einen damit verbundenen Balken; es kann eine Linie eines Schnitts, Bewehrungs- oder Knotendetails sein. Nicht entfernt, nicht als Grundrissbalken bestätigt",
    "{0} kiriş adayı kolon-kiriş ağının dışında (kiriş ekseni bir düşey elemana ya da ona bağlı bir kirişe ulaşmıyor); bunların {1} tanesi güvenilir sayılmıyordu, artık belirsiz. Kesit ve detay çizgisi olabilirler; silinmedi.":
        "{0} Balkenkandidaten liegen außerhalb des Stützen-Balken-Netzes (die Achse erreicht kein vertikales Bauteil und keinen damit verbundenen Balken); {1} davon galten als zuverlässig und sind jetzt unsicher. Es können Schnitt- und Detaillinien sein; nicht entfernt.",
    "Kolon-kiriş ağında, iki ucu da bir düşey elemana veya güvenilir bir ağ kirişine dayanan çift yüzlü aday; detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "Im Stützen-Balken-Netz, ein Kandidat mit Kantenpaar, dessen beide Enden auf einem vertikalen Bauteil oder einem zuverlässigen Netzbalken aufliegen; die Detailkontext-Heuristik wurde gegen diesen Nachweis abgewogen und der Kandidat als geometrischer Balken angenommen",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; iki ucu da kolona veya güvenilir bir kirişe dayandığı için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} Balkenkandidaten mit Kantenpaar waren durch eine Detailkontext-Heuristik unsicher; da beide Enden auf einer Stütze oder einem zuverlässigen Balken aufliegen, wurden sie als geometrische Balken angenommen (der frühere Grund bleibt im Datensatz).",
    "Kolon-kiriş ağında, her ucu bir düşey elemana, güvenilir bir ağ kirişine veya aynı koşulu sağlayan başka bir çift yüzlü adaya birleşimle dayanan aday; adayların oluşturduğu grup birbirinden ayrı iki mesnet noktasına oturuyor (kolonsuz köşede birbirine dayanan kirişler). Detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "Im Stützen-Balken-Netz, ein Kandidat, dessen beide Enden über einen Anschluss auf einem vertikalen Bauteil, einem zuverlässigen Netzbalken oder einem weiteren Kandidaten mit Kantenpaar aufliegen, der dieselbe Bedingung erfüllt; die von den Kandidaten gebildete Gruppe ruht auf zwei getrennten Auflagerpunkten (Balken, die sich an einer Ecke ohne Stütze gegenseitig tragen). Die Detailkontext-Heuristik wurde gegen diesen Nachweis abgewogen und der Kandidat als geometrischer Balken angenommen",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; kolonsuz köşede birbirine dayandıkları ve grupları birbirinden ayrı iki mesnet noktasına (kolon veya güvenilir kiriş) oturduğu için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} Balkenkandidaten mit Kantenpaar waren durch eine Detailkontext-Heuristik unsicher; da sie sich an einer Ecke ohne Stütze gegenseitig tragen und ihre Gruppe auf zwei getrennten Auflagerpunkten (Stütze oder zuverlässiger Balken) ruht, wurden sie als geometrische Balken angenommen (der frühere Grund bleibt im Datensatz).",
    "Kolon katmanı dışında, kolon boyutunda ve bir kiriş çiftinin bittiği {0} daire yuvarlak kolon adayı olarak okundu (katman: {1}). Katman adı ve etiket kullanılmadı.":
        "{0} stützengroße Kreise außerhalb der Stützenebene, an denen ein Balkenkantenpaar endet, wurden als Rundstützen-Kandidaten gelesen (Layer: {1}). Layernamen und Beschriftungen wurden nicht verwendet.",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): perde oranını ({1}) sağlayan kollar kesit alanının yarısından fazlasını oluşturuyor; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Kontur in ihrem eigenen Achsensystem in rechtwinklige Schenkel zerlegt gemessen ({0} Schenkel): die Schenkel, die das Wandverhältnis ({1}) erfüllen, bedecken mehr als die Hälfte der Querschnittsfläche; nur geometrischer Wandkandidat, Tragwerkstyp/Normkonformität nicht bestätigt",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): hiçbir kol ve konturun kendi boyutları uzun kesit oranına ulaşmıyor; kolon adayıdır, yapı türü doğrulanmadı":
        "Kontur in ihrem eigenen Achsensystem in rechtwinklige Schenkel zerlegt gemessen ({0} Schenkel): weder ein Schenkel noch die Ausdehnung der Kontur erreicht das Verhältnis eines langgestreckten Querschnitts; Stützenkandidat, Tragwerkstyp nicht bestätigt",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol), ancak bir kolun kalınlığı ölçülen çizim kaymasından küçük; sınıf verilmedi":
        "Kontur in ihrem eigenen Achsensystem in rechtwinklige Schenkel zerlegt gemessen ({0} Schenkel), aber ein Schenkel ist dünner als die gemessene Zeichenabweichung; keine Klasse vergeben",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): uzun ya da perde oranına ulaşabilen kol var, ancak perde oranını kesin sağlayan kollar kesitin yarısını oluşturmuyor; kolon/perde türü için ek kanıt gerekli":
        "Kontur in ihrem eigenen Achsensystem in rechtwinklige Schenkel zerlegt gemessen ({0} Schenkel): ein Schenkel kann das Verhältnis eines langgestreckten Querschnitts oder einer Wand erreichen, aber die Schenkel, die das Wandverhältnis sicher erfüllen, bedecken nicht die Hälfte des Querschnitts; für den Stützen-/Wandtyp sind weitere Nachweise nötig",
    "Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamaz. Birim geometriden otomatik {1} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.":
        "Ein Zeichnungstitel auf dem Blatt nennt mehr als einen Zeichnungsmaßstab ({0}); ein einziger Maßstab kann nicht auf das ganze Blatt angewendet werden. Die Einheit {1} wurde automatisch aus der Geometrie gewählt; Maße von Teilen in einem anderen Maßstab werden falsch gelesen. Wählen Sie einen einzelnen Plan als Analysebereich.",
    " Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamayacağı için kolon etiketlerinden ölçek önerilmedi.":
        " Ein Zeichnungstitel auf dem Blatt nennt mehr als einen Zeichnungsmaßstab ({0}); ein einziger Maßstab gilt nicht für das ganze Blatt, daher wurde aus den Stützenbeschriftungen kein Maßstab vorgeschlagen.",
    'Bir veya daha fazla analiz adımı beklenmeyen bir hata nedeniyle atlandı; bu adımlara bağlı uyarılar ve sınıflandırmalar eksik olabilir. Sonuçları elle doğrulayın.':
        'Ein oder mehrere Analyseschritte wurden wegen eines unerwarteten Fehlers übersprungen; von diesen Schritten abhängige Warnungen und Klassifizierungen können fehlen. Prüfen Sie die Ergebnisse manuell.',
}
