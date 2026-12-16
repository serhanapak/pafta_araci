"""Engine messages, Turkish source text -> it.

Translated from the technical-English catalogue (pafta/dil_en.py); terms follow
docs/terim_sozlugu.md. Codes and field names stay untranslated. Not yet reviewed
by a native-speaking engineer.
"""

IT = {
    ' Kolon etiketleri bir ölçek gösteriyor, ancak bu önerinin güvenlik denetimlerinden biri çalıştırılamadı; doğrulanmamış ölçek önerilmedi.':
        ' Le etichette dei pilastri indicano una scala, ma uno dei controlli di sicurezza di questa proposta non è stato eseguito; non è stata proposta una scala non verificata.',
    'Aks katmanı adıyla bulunamadı; etiketli aks balonlarından çıkan çizgiler {0} katmanını gösteriyor ({1} balon). Bu katman aks katmanı olarak okundu.':
        "Nessun layer degli assi trovato per nome; le linee che partono dai pallini d'asse etichettati indicano il layer {0} ({1} pallini). Questo layer è stato letto come layer degli assi.",
    'Analiz edilen çizimde mahal adları ({0}) ile yapısal eleman etiketleri birlikte bulunuyor: mimari ve statik çizim üst üste olabilir. Eleman sınıfları değiştirilmedi; adayları kaynak çizimle karşılaştırın.':
        'Il disegno analizzato contiene nomi di locali ({0}) insieme a etichette di elementi strutturali: un disegno architettonico e uno strutturale possono sovrapporsi. Le classi degli elementi non sono state modificate; confrontare i candidati con il disegno sorgente.',
    'Mimari plan bağlamı: çizimde mahal adları var, statik plan başlığı ve kaynak eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        'Contesto di pianta architettonica: il disegno contiene nomi di locali, nessun titolo di pianta strutturale e nessuna etichetta di elemento della sorgente; non verificato come elemento portante',
    'Analiz edilen çizim mimari plan görünüyor (mahal adları: {0}; statik plan başlığı ve eleman etiketi yok). Bulunan {1} düşey ve {2} kiriş geometrisi belirsiz aday olarak bırakıldı; taşıyıcı eleman sayılmadı. Statik kalıp planını analiz bölgesi olarak seçin.':
        'Il disegno analizzato sembra una pianta architettonica (nomi di locali: {0}; nessun titolo di pianta strutturale né etichetta di elemento). Le {1} geometrie verticali e le {2} geometrie di trave trovate restano candidati incerti; nessuna è stata contata come elemento portante. Selezionare la pianta di carpenteria come regione di analisi.',
    'Perde etiketleri kolon katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı':
        'Le etichette delle pareti indicano coppie di linee sul layer dei pilastri ({0}): {1} coppie etichettate sono state contate come pareti candidate',
    'Perde etiketleri kiriş katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı, bu çiftlerden çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        "Le etichette delle pareti indicano coppie di linee sul layer delle travi ({0}): {1} coppie etichettate sono state contate come pareti candidate; le {2} travi candidate formate da queste coppie sono state rimosse dall'elenco delle travi",
    'Perde etiketi {0}: iki ölçüsü kiriş katmanındaki bir çizgi çiftiyle eşleşti; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Etichetta parete {0}: entrambe le dimensioni corrispondono a una coppia di linee sul layer delle travi; solo parete candidata geometrica, tipo strutturale/conformità normativa non verificati',
    " Aynı aks etiketi kaynak çizimde {0} ayrı kapalı çevrimde tekrar ediyor.":
        " La stessa etichetta d'asse si ripete in {0} anelli chiusi distinti del disegno sorgente.",
    " Ayrıca paftanın başlıkları bunun bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'); SCA kat kalıp planlarını analiz eder.":
        " Anche i titoli della tavola indicano una tavola di dettaglio/tabella/tracciamento invece di una pianta di carpenteria (ad es. '{0}'); SCA analizza le piante di carpenteria dei piani.",
    " Kolon etiketleri ölçeği gösteriyor: {0}, kolon katmanı '{1}' ({2} kolon, ör. {3}). Onaylarsanız bu ölçek kalibrasyon olarak kullanılır.":
        " Le etichette dei pilastri indicano una scala: {0}, layer dei pilastri '{1}' ({2} pilastri, ad es. {3}). Se confermate, questa scala viene usata come calibrazione.",
    " Yaklaşık bbox kısa kenarı: {0:.1f} {1}.":
        " Lato corto approssimato del riquadro di ingombro: {0:.1f} {1}.",
    " Ölçülen geometri '{0}' birimini gösteriyor; çizimi tanıyorsanız bu birimi seçebilirsiniz.":
        " La geometria misurata indica l'unità '{0}'; se conoscete il disegno, potete scegliere questa unità.",
    "(sssetfirst nil {0})":
        "(sssetfirst nil {0})",
    ". Güvenli analiz için kullanıcı birimi açıkça seçmeli.":
        ". Per un'analisi sicura l'utente deve scegliere l'unità in modo esplicito.",
    "0–360° dışı dönüş açısı":
        "inserimenti con angolo di rotazione fuori da 0–360°",
    "1/{0} (çizim birimi {1})":
        "1/{0} (unità di disegno {1})",
    "3 köşeden az polyline analiz dışında bırakıldı ({0} köşe)":
        "polilinea con meno di 3 vertici esclusa dall'analisi ({0} vertici)",
    "3D POLYLINE kiriş sınırı bu analizde güvenle ölçülmedi; kaynak geometri korundu.":
        "Un contorno di trave POLYLINE 3D non è stato misurato in modo affidabile in questa analisi; la geometria sorgente è stata mantenuta.",
    "4 veya altında (EN 1998-1:2004 5.1.2)":
        "al massimo 4 (EN 1998-1:2004 5.1.2)",
    "4'ten büyük (EN 1998-1:2004 5.1.2)":
        "maggiore di 4 (EN 1998-1:2004 5.1.2)",
    "6'nın altında":
        "inferiore a 6",
    "ACadSharp DWG dönüştürmesi güvenli biçimde tamamlanmadı (exit={0}).":
        "La conversione DWG con ACadSharp non si è conclusa in modo sicuro (exit={0}).",
    "ACadSharp DXF çıktısı ezdxf tarafından okunamadı: {0}":
        "ezdxf non ha potuto leggere l'uscita DXF di ACadSharp: {0}",
    "ACadSharp birim başlığı tutarsız: DWG INSUNITS={0}, üretilen DXF INSUNITS={1}; analiz yapılmadı.":
        "Intestazione delle unità ACadSharp incoerente: DWG INSUNITS={0}, DXF generato INSUNITS={1}; nessuna analisi eseguita.",
    "ACadSharp dönüşüm raporu başarılı olsa da geçerli çıktı dosyası yok":
        "Il rapporto di conversione ACadSharp indica successo ma non esiste un file di uscita valido",
    "ACadSharp dönüşümünde modelspace geometrik nesne türü sayısı azaldı veya blok geometrik envanteri azaldı; çıktı analiz için reddedildi. Modelspace/blok tür-adet eşleşmesi tam geometrik eşdeğerlik kanıtlamaz. ":
        "Nella conversione ACadSharp il numero di un tipo di entità geometrica dello spazio modello o l'inventario geometrico dei blocchi è diminuito; l'uscita è stata respinta per l'analisi. Numeri di tipi uguali non provano un'equivalenza geometrica completa. ",
    "ACadSharp yan süreci DLL olarak bulundu ancak .NET 10 runtime bulunamadı":
        "Il programma ausiliario ACadSharp è stato trovato come DLL, ma l'ambiente .NET 10 non è stato trovato",
    "ACadSharp yan süreci eski veya tutarsız envanter protokolü üretti; tür bazlı kaynak/çıktı karşılaştırması yapılamadığı için dönüşüm reddedildi: ":
        "Il programma ausiliario ACadSharp ha prodotto un protocollo di inventario superato o incoerente; il confronto sorgente/uscita per tipo non era possibile, quindi la conversione è stata respinta: ",
    "ACadSharp yan süreci çalıştırılabilir değil: {0}":
        "Il programma ausiliario ACadSharp non è eseguibile: {0}",
    "ACadSharp yan süreci çalıştırılamadı: {0}":
        "Impossibile eseguire il programma ausiliario ACadSharp: {0}",
    "ACadSharp yan süreç sonucu okunamadı: {0}":
        "Impossibile leggere il risultato del programma ausiliario ACadSharp: {0}",
    "ACadSharp {0} türünde {1} bildirim üretti; örnek: {2}":
        "ACadSharp ha emesso {1} avvisi di tipo {0}; esempio: {2}",
    "Aday aralığı, aynı analiz katmanında benzer uzunluk/örtüşme taşıyan çoklu paralel kaynak çizgiler arasında tekrarlanıyor. Bu çizim dokusu ana kirişten çok tekrarlı dar geometriyi destekliyor; tek başına nervür veya fiziksel eleman doğrulaması değildir.":
        "La spaziatura del candidato si ripete tra più linee sorgente parallele di lunghezza/sovrapposizione simili sullo stesso layer di analisi. Questa trama di disegno indica una geometria stretta ripetitiva più che una trave principale; da sola non verifica né una nervatura né un elemento fisico.",
    "Aday kaynak topolojisiyle aks-balonu sembolü olarak ayrıldı; KZ kiriş etiketi eşleştirmesi uygulanmadı.":
        "Il candidato è stato separato come simbolo di bolla d'asse in base alla sua topologia sorgente; l'abbinamento alle etichette di trave KZ non è stato applicato.",
    "Aday sınırlarından biri üç kenarlı HATCH yoluyla çakışıyor/aynı köşeyi paylaşıyor (çevrimin kapalı olup olmadığı ayrıca kaydedildi) ve aynı yerel bölgede birden çok çaplı donatı notu bulunuyor. Bu birleşik kaynak kanıtı ana plan kirişi kararını desteklemiyor; detayın kesin mühendislik alt türü belirsizdir.":
        "Un contorno del candidato coincide con un percorso HATCH a tre lati o ne condivide il vertice (se l'anello è chiuso è stato registrato a parte), e nella stessa zona ci sono più note di armatura con diametro. Questo insieme di indizi non sostiene una trave principale della pianta; il sottotipo tecnico esatto del dettaglio è incerto.",
    "Aday sınırına düzenli aralıklı, yaklaşık dik riser çizgileri bağlanıyor ve yakın kaynak metin/ölçü merdiven bağlamını destekliyor. Geometri merdivenle ilişkili inceleme adayıdır; taşıyıcı işlevi ve normal kat kirişi olduğu doğrulanmadı.":
        "Linee di alzata regolarmente distanziate e circa perpendicolari si collegano al contorno del candidato, e testi/quote sorgente vicini indicano un contesto di scala. La geometria è un candidato da verificare legato alla scala; la funzione portante e il fatto che sia una normale trave di piano non sono stati verificati.",
    "Aday çizgisine paralel ikinci kaynak çizgi yüksek örtüşmeyle devam ediyor; iki çizgi de aynı yönde dönen, birbirine paralel ve aralık boyunca uzayan köşe kollarına bağlanıyor. Bu çoklu çevre konturu kanıtıdır; çizgilerin mimari işlevi veya taşıyıcı kiriş olup olmadığı tek başına belirlenemez.":
        "Una seconda linea sorgente parallela segue la linea candidata con forte sovrapposizione; entrambe si collegano a risvolti d'angolo rivolti nello stesso verso, paralleli tra loro e lungo la luce. È un indizio di contorno multiplo; da solo non permette di stabilire se le linee siano architettoniche o una trave portante.",
    "Adayın kaynak çift geometrisi veya kaynak handle'ları doğrulanamadı; kaynak KZ ilişkisi kurulmadı.":
        "La coppia di linee sorgente o gli handle sorgente del candidato non sono stati verificati; non è stata stabilita alcuna relazione con un'etichetta KZ sorgente.",
    "Aks balonu bloğundaki halka/radyal çizgiler anotasyon geometrisi olarak ayrıldı; aks çizgisi sayılmadı.":
        "Anelli/linee radiali nel blocco della bolla d'asse sono stati separati come geometria di annotazione; non sono stati contati come assi.",
    "Aks etiketi kiriş etiketi olarak kullanılmadı.":
        "L'etichetta d'asse non è stata usata come etichetta di trave.",
    "Aks içerebilecek INSERT bloğu bulunamadı.":
        "Non è stato trovato alcun blocco INSERT che possa contenere assi.",
    "Aks içerebilecek INSERT geçersiz veya sıfıra yakın ölçek nedeniyle okunmadı.":
        "Un INSERT che potrebbe contenere assi non è stato letto per una scala non valida o quasi nulla.",
    "Aks için seçilen kaynak katmanı kolon, kiriş veya perde analizinde de kullanılıyor; bu katmandaki çizgi grupları kaynak aks sayılmadı.":
        "Il layer sorgente scelto per gli assi è usato anche nell'analisi di pilastri, travi o pareti; i gruppi di linee su questo layer non sono stati contati come assi sorgente.",
    "Aks referansları hazırlanırken analiz iptal edildi":
        "Analisi annullata durante la preparazione dei riferimenti d'asse",
    "Aks üretimi için kolon merkezi bulunamadı":
        "Nessun centro di pilastro trovato per generare gli assi",
    "Analiz birimi kullanıcı tarafından seçildi; geometrik aday {0}, DXF başlık birimi {1}. Bu kanıtlar fiziksel birimi bağımsız doğrulamaz.":
        "L'unità di analisi è stata scelta dall'utente; candidato geometrico {0}, unità dell'intestazione DXF {1}. Questo indizio non verifica l'unità fisica in modo indipendente.",
    "Analiz birimi kullanıcı tarafından seçildi; sıfır olmayan DXF birim başlığı desteklenmediği için başlıkla fiziksel uyum doğrulanamadı.":
        "L'unità di analisi è stata scelta dall'utente; poiché l'intestazione di unità DXF non nulla non è supportata, la concordanza fisica con l'intestazione non è stata verificata.",
    "Analiz bölgesi dört sonlu koordinat içermeli":
        "L'area di analisi deve contenere quattro coordinate finite",
    "Analiz bölgesinde minimum koordinatlar maksimumlardan küçük olmalı":
        "Nell'area di analisi le coordinate minime devono essere minori delle massime",
    "Structural CAD Analyzer yalnızca statik kalıp planlarının geometrik kontrolü için geliştirilmiştir. Lütfen mimari projeleri, donatı açılımlarını veya uygulama detaylarını yüklemeyiniz.":
        'Structural CAD Analyzer è sviluppato solo per il controllo geometrico delle piante di carpenteria strutturale. Non caricare progetti architettonici, distinte delle armature o dettagli esecutivi.',
    "Statik kalıp planı bölgesini analiz bölgesi olarak seçin":
        "Scegliere l'area della pianta di carpenteria come area di analisi",
    "Analiz kapsamı doğrulanmadı: bölge seçilmedi ve dosyanın tek bir kat planı olduğu beyan edilmedi. Karma paftada (plan, kesit, detay, mimari çizim) eleman bağlamı bilinmediğinden fiziksel ölçüler ve {0} ön taraması üretilmedi. Bir analiz bölgesi seçin veya dosya tek plansa kapsam_onayli=True / CLI --tek-plan kullanın.":
        "Ambito dell'analisi non verificato: non è stata scelta alcuna area e il file non è stato dichiarato pianta singola. In una tavola mista (pianta, sezione, dettaglio, disegno architettonico) il contesto degli elementi è ignoto, quindi non sono state prodotte dimensioni fisiche né la preselezione {0}. Scegliere un'area di analisi o, se il file è una pianta singola, usare kapsam_onayli=True / CLI --tek-plan.",
    "Analiz kullanıcı tarafından iptal edildi":
        "Analisi annullata dall'utente",
    'Analiz çıktısı için ayrı bir yol belirtin; kaynak DXF/DWG hiçbir zaman değiştirilmez.':
        "Indicare un percorso di uscita separato per l'analisi; il DXF/DWG sorgente non viene mai modificato.",
    'Çıktı kaynak dosyanın kendisi; kaynak çizim hiçbir zaman değiştirilmez. Farklı bir çıktı yolu verin.':
        "L'uscita è il file sorgente stesso; il disegno sorgente non viene mai modificato. Indicare un altro percorso di uscita.",
    "Analiz ölçeği kullanıcı tarafından verilen fiziksel referanslardan kuruldu; bu, çizimin mühendislik doğrulaması değildir.":
        "La scala di analisi è stata fissata da riferimenti fisici forniti dall'utente; non è una verifica tecnica del disegno.",
    "Ayar birimi ile ölçek modelinin fiziksel birimi aynı olmalıdır":
        "L'unità delle impostazioni e l'unità fisica del modello di scala devono coincidere",
    "Aynı doğrultu/koordinattaki çizgiler arasında geometrik devamlılık kanıtı yok; parçalar bir aks olarak birleştirilmedi.":
        "Nessun indizio geometrico di continuità tra linee con la stessa direzione/coordinata; i segmenti non sono stati uniti in un asse.",
    "Aynı eleman kodu için kaynak detay başlıkları çelişkili":
        "I titoli di dettaglio sorgente per lo stesso codice di elemento si contraddicono",
    "Aynı etiketli iki kapalı, kompakt çokgen balon seçili plan bölgesinin karşılıklı kenarlarında hizalanıyor. Aradaki çizgi kaynak LINE olarak bulunmadı; bu kayıt yalnızca kaynağa dayalı aks referansıdır.":
        "Due bolle poligonali chiuse e compatte con la stessa etichetta sono allineate su bordi opposti dell'area di pianta scelta. La linea tra di esse non è stata trovata come LINE sorgente; questo record è solo un riferimento d'asse basato sulla sorgente.",
    "Aynı katman ve analiz bölgesinde KZ etiketi var; kaynak geometriyle ilişki koşulları doğrulanamadı.":
        "Sullo stesso layer e nell'area di analisi c'è un'etichetta KZ; non è stato possibile verificare le condizioni per una relazione con la geometria sorgente.",
    "Aynı katmanda üç çizgili, açık U-çevrim topolojisi en az üç kez yineleniyor. Aday koridorunda K etiketi ankrajı ve uçta kolon merkezi yakınlığı bulunmadı. Kaynak çizgi çifti korunarak kesin geometrik kiriş statüsünden belirsiz incelemeye alındı; bu topoloji tek başına kiriş olmadığını kanıtlamaz.":
        "Una topologia ad anello a U aperto di tre linee si ripete almeno tre volte sullo stesso layer. Nel corridoio del candidato non è stato trovato alcun ancoraggio di etichetta K e nessun centro di pilastro vicino agli estremi. La coppia di linee sorgente è stata mantenuta e spostata da trave geometrica certa a verifica incerta; questa topologia da sola non prova che non sia una trave.",
    "Aynı katmandaki bazı KZ metinlerinin ankrajı çözülemedi; analiz bölgesi içinde olup olmadıkları belirlenemedi.":
        "Gli ancoraggi di alcuni testi KZ sullo stesso layer non sono stati risolti; non è stato possibile stabilire se si trovino nell'area di analisi.",
    "Aynı kaynak etiketi, ortak katman, kesit genişliği ve birleşim aralığı uyumlu iki geometrik adayla ilişkilendirildi; segmentler birleştirilmedi ve fiziksel kiriş sayısı doğrulanmadı.":
        "La stessa etichetta sorgente è stata associata a due candidati geometrici coerenti per layer, larghezza di sezione e giunto; i segmenti non sono stati uniti e il numero fisico di travi non è stato verificato.",
    "Aynı kaynak katmanı başka bir analiz rolüne de verildi; çizgi grubu bu nedenle kaynak aks olarak sayılmadı ve inceleme adayı olarak korundu.":
        "Lo stesso layer sorgente è stato assegnato anche a un altro ruolo di analisi; perciò il gruppo di linee non è stato contato come asse sorgente ed è rimasto candidato da verificare.",
    "Aynı kaynak modelspace katmanında tekil eşleşme; etiket ankrajı uç aralığı dışında olduğundan döndürülmüş yazı gövdesi örtüşmesi ve kesit ölçüsü mevcut ölçek hipotezi altında destekleyici kanıt olarak kullanıldı. Ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        "Abbinamento univoco sullo stesso layer sorgente dello spazio modello; poiché l'ancoraggio dell'etichetta è fuori dall'intervallo degli estremi, la sovrapposizione del corpo del testo ruotato e la dimensione di sezione sono state usate come indizi di supporto con l'ipotesi di scala attuale. Scala e trave fisica non sono considerate verificate.",
    "Aynı kaynak modelspace katmanında; yön, eksen aralığı ve kesit şeridi koşulları sağlandı, eşleşme tekil. Kesit notu ayrı kanıt olarak sınıflandırıldı.":
        "Sullo stesso layer sorgente dello spazio modello; le condizioni di direzione, interasse e fascia di sezione sono soddisfatte e l'abbinamento è univoco. La nota di sezione è stata classificata come indizio separato.",
    "Aynı kaynak nesne kullanıcı tarafından hem kolon hem perde rolünde seçilmiş":
        "La stessa entità sorgente è stata scelta dall'utente sia nel ruolo di pilastro sia in quello di parete",
    "Aynı kaynak yazısı birden fazla aks için olası olduğundan etiket atanmadı.":
        "Lo stesso testo sorgente è un'etichetta possibile per più assi, quindi non è stata assegnata alcuna etichetta.",
    "Aynı konumda mükerrer bulgu raporlandı.":
        "Nello stesso punto è stato segnalato un rilievo duplicato.",
    "Açık birim seçimi ile kalibrasyon aynı anda kullanılamaz":
        "Una scelta esplicita dell'unità e una calibrazione non possono essere usate insieme",
    "Açık birim seçimi {0}, DXF başlığı {1}; fiziksel birim doğrulanmadı.":
        "Scelta esplicita dell'unità {0}, intestazione DXF {1}; unità fisica non verificata.",
    "Açık birim seçimi {0}, {1} bağımsız geometri örneğine dayanan {2} hipoteziyle çelişiyor. Analiz seçilen birim varsayımıyla sürdürüldü; fiziksel birim doğrulanmış sayılmaz.":
        "La scelta esplicita dell'unità {0} contraddice l'ipotesi {2} basata su {1} campioni geometrici indipendenti. L'analisi è proseguita con l'unità scelta; l'unità fisica non è considerata verificata.",
    "Açık kullanıcı birimi için yeterli bağımsız geometrik kanıt yok. Analiz bu birimi yalnızca kullanıcı varsayımı olarak kullanır; fiziksel ölçüler doğrulanmış değildir.":
        "Indizi geometrici indipendenti insufficienti per l'unità esplicita dell'utente. L'analisi usa questa unità solo come ipotesi dell'utente; le dimensioni fisiche non sono verificate.",
    "Açık kullanıcı birimini destekleyen yeterli ölçek kanıtı yok. Geometrik analiz kullanıcı varsayımıyla sürdü; fiziksel ölçü ve ön kontrol değerlendirilmedi.":
        "Indizi di scala insufficienti per l'unità esplicita dell'utente. L'analisi geometrica è proseguita con l'ipotesi dell'utente; dimensioni fisiche e preselezione non sono state valutate.",
    "Açıklama yok":
        "Nessuna descrizione",
    "Basit, kapalı ve kendini kesmeyen düzlemsel kontur doğrulandı; ortogonal olmayan geometri için fiziksel kesit ölçüsü veya COLUMN/PERDE türü çıkarılmadı":
        "È stato verificato un contorno piano semplice, chiuso e non autointersecante; per una geometria non ortogonale non sono stati ricavati né una dimensione fisica di sezione né il tipo PILASTRO/PARETE",
    "Bağlam başlıkları bölgesel profil ve mekânsal bölge önerilerinde kanıt olarak raporlanır. Yakınlık tek başına üyelik veya eleman türü değildir; motor bölgeyi otomatik daraltmaz.":
        "I titoli di contesto sono riportati come indizi nel profilo di area e nelle proposte di aree spaziali. La sola vicinanza non è appartenenza né tipo di elemento; il motore non restringe l'area automaticamente.",
    "Bağımsız fiziksel doğrulama beyanı kaynak türüyle uyumlu değil":
        "La dichiarazione di verifica fisica indipendente non è compatibile con il tipo di sorgente",
    "Belirsizlik aralığı geçersiz":
        "Intervallo di incertezza non valido",
    "Belirsizlik negatif olamaz ve fiziksel mesafeden küçük olmalıdır":
        "L'incertezza non può essere negativa e deve essere minore della distanza fisica",
    "Bilinmeyen kategori: {0}":
        "Categoria sconosciuta: {0}",
    "Birbiriyle yön ve boyuna izdüşüm örtüşmesi gösteren etiketsiz çiftler, taşıyıcı merkezlerinin izdüşüm zarfı dışında kümeleniyor; kesit/detay başlığı küme zarfında. Kaynak geometriler silinmedi; ana plan kirişi oldukları doğrulanmadı.":
        "Coppie senza etichetta che si sovrappongono in direzione e proiezione longitudinale si raggruppano fuori dall'inviluppo proiettato dei centri di supporto; un titolo di sezione/dettaglio si trova nell'inviluppo del gruppo. La geometria sorgente non è stata cancellata; non è stato verificato che siano travi principali della pianta.",
    "Birden fazla etiket/geometri olasılığı var; otomatik ilişki kurulmadı.":
        "Ci sono più possibilità etichetta/geometria; non è stata stabilita alcuna relazione automatica.",
    "Birim belirsiz: {0}":
        "Unità ambigua: {0}",
    "Birim için yeterli ve tutarlı kanıt bulunamadı":
        "Non è stato trovato alcun indizio sufficiente e coerente per l'unità",
    "Birim veya kalibrasyon kanıtı seçilen fiziksel ölçekle çelişiyor. Ham geometri analizi sürdü; fiziksel eşikler ve ölçeğe bağlı eşleştirme toleransları doğrulanmış kabul edilemez.":
        "L'indizio di unità o di calibrazione contraddice la scala fisica scelta. L'analisi della geometria grezza è proseguita; soglie fisiche e tolleranze di abbinamento dipendenti dalla scala non possono essere considerate verificate.",
    "Birim, doğrulanmış kesit geometrilerinin boyut aralığı sezgisiyle seçildi; fiziksel birim bağımsız ölçüyle doğrulanmış değildir.":
        "L'unità è stata scelta con un'euristica sull'intervallo di dimensione delle geometrie di sezione verificate; l'unità fisica non è verificata da una misura indipendente.",
    "Birim/kalibrasyon çelişkisi":
        "Conflitto unità/calibrazione",
    "Boş insan doğrulama alanları yalnız proje sahibinin incelemesinden sonra doldurulabilir.":
        "I campi vuoti di verifica umana possono essere compilati solo dopo la revisione del proprietario del progetto.",
    "Bu alan düşey taşıyıcı olma olasılığını kaynak pafta içi kanıtlarla ifade eder; kolon/perde türünü, fiziksel doğrulamayı veya yönetmelik uygunluğunu belirlemez.":
        "Questo campo indica la probabilità di un elemento portante verticale in base agli indizi della tavola sorgente; non determina il tipo pilastro/parete, la verifica fisica né la conformità normativa.",
    "Bu çizgi çifti, aynı katmandaki daha geniş ve tekil olarak eşleşmiş; yazılı kesit boyutlarından biriyle çizim-içi ölçekte desteklenen bir koridorun içinde ve onunla paralel/örtüşen konumda. Dar çiftin ana kiriş olduğu veya nervür olduğu kanıtlanmadığından geometrisi korunarak belirsiz bırakıldı.":
        "Questa coppia di linee si trova dentro un corridoio più largo, abbinato in modo univoco sullo stesso layer, parallelo e sovrapposto; tale corridoio è sostenuto alla scala del disegno da una delle dimensioni di sezione scritte. Poiché non è provato che la coppia stretta sia una trave principale o una nervatura, la sua geometria è stata mantenuta e lasciata incerta.",
    "Bölge analizi için kaynak dosyadan farklı bir çıktı yolu gerekli":
        "L'analisi di area richiede un percorso di uscita diverso dal file sorgente",
    "Bölge dışında, sınırı kesen veya güvenle aktarılamayan nesneler analiz edilmedi.":
        "Le entità fuori dall'area, sul suo bordo o non trasferibili in modo affidabile non sono state analizzate.",
    "Bölge içindeki tekil eleman etiketi, aynı kodlu kolon/perde detay başlığıyla eşleşiyor; sınıf pafta içi adaydır":
        "L'etichetta univoca dell'elemento nell'area corrisponde a un titolo di dettaglio pilastro/parete con lo stesso codice; la classe è un candidato interno alla tavola",
    "Bölge seçilmedi; kullanıcı dosyanın tek bir kat planı olduğunu beyan etti. Analiz bölgesi tüm çizimin sınırları (%1 pay) olarak alındı.":
        "Non è stata scelta alcuna area; l'utente ha dichiarato che il file è una pianta singola. Come area di analisi è stata presa l'estensione dell'intero disegno (margine 1%).",
    "Bölge türü için yeterli bağımsız bağlam kanıtı yok":
        "Indizi di contesto indipendenti insufficienti per il tipo di area",
    "CADENA/CADENAS katmanının bağ kirişi, zincir veya başka çizim semantiği olduğu ayırt edilemedi":
        "Non è stato possibile distinguere se il layer CADENA/CADENAS sia una trave di collegamento (cordolo), una catena o un altro significato di disegno",
    "DIMLFAC farkı tek başına fiziksel ölçeği kanıtlamaz; seçili bölgede ayrı ölçü bağlamları bulunabilir.":
        "Una differenza di DIMLFAC da sola non prova una scala fisica; nell'area scelta possono esistere contesti di quotatura distinti.",
    "DWG analiz çıktısı .dxf olmalıdır; kaynak DWG üzerine yazılmaz":
        "L'uscita dell'analisi DWG deve essere .dxf; il DWG sorgente non viene sovrascritto",
    "DWG analiz çıktısı kaynak DWG ile aynı dosyaya çözümlenemez":
        "L'uscita dell'analisi DWG non può riferirsi allo stesso file del DWG sorgente",
    "DWG analizi için kaynak DWG'den ayrı bir DXF çıkış yolu belirtin":
        "Per un'analisi DWG indicare un percorso di uscita DXF separato dal DWG sorgente",
    "DWG dosyası bulunamadı: {0}":
        "File DWG non trovato: {0}",
    "DWG dosyası seçili okuyucu ile geçici DXF formatına dönüştürüldü.":
        "Il file DWG è stato convertito in un DXF temporaneo con il lettore scelto.",
    "DWG girdisi için okuyucuyu açıkça seçin: dwg_okuyucu='acadsharp'. LibreDWG ile önceden DXF'e dönüştürülen dosyalar mevcut DXF akışında açılabilir.":
        "Scegliere esplicitamente il lettore per un ingresso DWG: dwg_okuyucu='acadsharp'. I file già convertiti in DXF con LibreDWG possono essere aperti nel flusso DXF esistente.",
    "DWG okuyucusu desteklenmeyen veya eksik CAD verisi bildirimi üretti; analiz sonucu bu sınırlamayla değerlendirilmelidir.":
        "Il lettore DWG ha segnalato dati CAD non supportati o mancanti; il risultato dell'analisi va valutato con questo limite.",
    "DWG, isteğe bağlı ACadSharp yan süreciyle geçici DXF'e dönüştürüldü; birim başlığı ve analiz güvenliği ayrıca değerlendirilir.":
        "Il DWG è stato convertito in un DXF temporaneo con il programma ausiliario opzionale ACadSharp; intestazione delle unità e sicurezza dell'analisi sono valutate separatamente.",
    "DXF $INSUNITS={0} desteklenmiyor; açık kullanıcı birimi {1} ile analiz sürdürüldü, fiziksel birim doğrulanmadı.":
        "DXF $INSUNITS={0} non è supportato; l'analisi è proseguita con l'unità esplicita dell'utente {1}, l'unità fisica non è stata verificata.",
    "DXF $INSUNITS={0} desteklenmiyor; geometri mm/cm/m birimine çevrilerek yorumlanmadı":
        "DXF $INSUNITS={0} non è supportato; la geometria non è stata interpretata convertendola in mm/cm/m",
    "DXF $INSUNITS={0} uygulamanın fiziksel birim kapsamı dışında; kalibrasyon geometrik ölçek varsayımı olarak kullanılabilir ancak fiziksel ön kontrolü açmaz.":
        "DXF $INSUNITS={0} è fuori dall'ambito delle unità fisiche dell'applicazione; una calibrazione può essere usata come ipotesi di scala geometrica ma non abilita la preselezione fisica.",
    "DXF başlığı {0}, ancak açık kullanıcı seçimi ve en az {1} bağımsız geometri örneği {2} biriminde uyuşuyor. Fiziksel ön kontrol koşullu ön tarama olarak yapıldı; başlık çelişkisi çözülmüş değil, gözden geçirilmeli.":
        "L'intestazione DXF è {0}, ma la scelta esplicita dell'utente e almeno {1} campioni geometrici indipendenti concordano sull'unità {2}. Il controllo fisico è stato eseguito come preselezione condizionata; il conflitto con l'intestazione non è risolto e va verificato.",
    "DXF başlığı {0}, geometrik aday {1}; kullanıcı seçimi bu çelişkiyi otomatik çözmez.":
        "Intestazione DXF {0}, candidato geometrico {1}; la scelta dell'utente non risolve questo conflitto automaticamente.",
    "DXF başlığında {0} birimi var; {1}":
        "L'intestazione DXF indica l'unità {0}; {1}",
    "DXF birim başlığı bilinmiyor; {0}":
        "Intestazione delle unità DXF sconosciuta; {0}",
    "DXF içinde katman bulunamadı: {0}":
        "Layer non trovato nel DXF: {0}",
    "Daireler düzenli çok-satırlı bir kafes oluşturuyor, kapalı sınırlarla çevrili ve yakındaki kaynak yazı donatı/etriye/çiroz detay bağlamını belirtiyor. Aday kolon sayımından çıkarıldı; kaynak nesneler silinmedi.":
        "I cerchi formano una griglia regolare su più file entro contorni chiusi, e testi sorgente vicini indicano un contesto di dettaglio di armature/staffe/legature. Il candidato è stato tolto dal conteggio dei pilastri; le entità sorgente non sono state cancellate.",
    "Desteklenmeyen aks katmanı geometrisinin analiz bölgesiyle ilişkisi hesaplanamadı.":
        "Non è stato possibile calcolare la relazione della geometria non supportata del layer degli assi con l'area di analisi.",
    "Desteklenmeyen fiziksel birim: {0}":
        "Unità fisica non supportata: {0}",
    "Desteklenmeyen hedef birim: {0}":
        "Unità di destinazione non supportata: {0}",
    "Desteklenmeyen referans birimi: {0}":
        "Unità di riferimento non supportata: {0}",
    "Desteklenmeyen yapılandırılmış kalibrasyon kaynak türü":
        "Tipo di sorgente di calibrazione strutturata non supportato",
    "Dikdörtgen kesit, tekil kaynak eleman etiketi ve kiriş ekseni bağlantısı birlikte kolon adayını destekliyor; fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "Una sezione rettangolare, un'etichetta sorgente univoca dell'elemento e un collegamento a un asse di trave sostengono insieme un pilastro candidato; tipo fisico e conformità vanno verificati separatamente",
    "Dikdörtgen kesit, tekil yerel eleman etiketi ve geometrik kiriş teması kolon adayını destekliyor; kaynak detay sınıfı bulunmadığından fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "Una sezione rettangolare, un'etichetta locale univoca dell'elemento e un contatto geometrico con una trave sostengono un pilastro candidato; poiché nella sorgente non c'è una classe di dettaglio, tipo fisico e conformità vanno verificati separatamente",
    "Dikey elemanın özgün kaynak handle ilişkisi doğrulanamadı; analiz handle kaynak kimliği olarak kullanılmadı.":
        "Non è stato possibile verificare la relazione con l'handle sorgente originale dell'elemento verticale; l'handle di analisi non è stato usato come identità sorgente.",
    "Dosya başarıyla okundu ve ayrıştırıldı.":
        "Il file è stato letto ed elaborato correttamente.",
    "Dosya işlenirken kritik hata oluştu.":
        "Si è verificato un errore critico durante l'elaborazione del file.",
    "Doğrulanmış kesit oranı {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Rapporto di sezione verificato {0}; solo parete candidata geometrica, tipo strutturale/conformità non verificati",
    "Doğrulanmış kesit; {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Sezione verificata; {0}; solo parete candidata geometrica, tipo strutturale/conformità non verificati",
    "Doğrulanmış sınırın oranı geometrik perde adaylığı için {0}":
        "Il rapporto del contorno verificato è {0} per una parete candidata geometrica",
    "Döngüsel INSERT zinciri güvenli biçimde sonlandırıldı.":
        "Una catena di INSERT ciclica è stata interrotta in modo sicuro.",
    "Dönüştürülen değer sonlu sayı olmalıdır":
        "Il valore convertito deve essere un numero finito",
    "Dönüşüm sonucu sonlu sayı olmalıdır":
        "Il risultato della conversione deve essere un numero finito",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır ve en/boy oranı {0}; yalnız geometrik aday":
        "Contorno rettangolare verificato nel piano globale e rapporto dei lati {0}; solo candidato geometrico",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır; {0}; yalnız geometrik aday":
        "Contorno rettangolare verificato nel piano globale; {0}; solo candidato geometrico",
    "Düz XY düzleminde olmayan veya WCS merkezi hesaplanamayan CIRCLE kolon geometrisi dışlandı.":
        "La geometria di pilastro CIRCLE fuori dal piano XY o con centro WCS non calcolabile è stata esclusa.",
    "Düzenli donatı kesiti/etriye geometrisi kolon adayı sayılmadı; kaynak çizim nesneleri korunup bağlam kanıtı kaydedildi.":
        "Una geometria regolare di sezione di armatura/staffe non è stata contata come pilastro candidato; le entità del disegno sorgente sono state mantenute e l'indizio di contesto registrato.",
    "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; esiksiz deneysel inceleme metriği":
        "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; metrica di controllo sperimentale senza soglia",
    "Eksen sonlu ve sıfırdan ayrılabilir bir uzunlukta doğrulanamadı.":
        "Non è stato possibile verificare l'asse con una lunghezza finita distinguibile da zero.",
    "En yakın aynı katman KZ metninin WCS ankrajı veya yönü çözülemedi; ilişki kurulmadı.":
        "Non è stato possibile risolvere l'ancoraggio WCS o la direzione del testo KZ più vicino sullo stesso layer; non è stata stabilita alcuna relazione.",
    "Etiket ankrajı kaynak sınır çizgilerinin ortak boy aralığının dışında.":
        "L'ancoraggio dell'etichetta è fuori dall'intervallo di lunghezza comune delle linee di contorno sorgente.",
    "Etiket ankrajının kiriş eksenine dik uzaklığı geometrik şerit yarı genişliğini aşıyor.":
        "La distanza perpendicolare dell'ancoraggio dell'etichetta dall'asse della trave supera la semilarghezza della fascia geometrica.",
    'Etiket yalnız bir adayın şeridi içinde ve o adayın doğrultusunda yazılmış; bu aday yalnız uç yakınlığıyla ilişkiliydi.':
        "L'etichetta si trova nella fascia di un solo candidato ed è scritta nella sua direzione; questo candidato era collegato solo per vicinanza all'estremità.",
    "Etiket konumundan birden fazla sınır adayı yarışıyordu; yazılı kesit boyutlarından biri yalnız bir adayın geometrik aralığıyla yazım hassasiyetinde uyuştu. Bu çizim-içi ilişki fiziksel kiriş doğrulaması değildir.":
        "Dalla posizione dell'etichetta concorrevano più contorni candidati; una delle dimensioni di sezione scritte concordava, entro la precisione di scrittura, con la spaziatura geometrica di un solo candidato. Questa relazione interna al disegno non è una verifica fisica della trave.",
    "Etiket okunamadı; seçili plan rolündeki kapalı kesit, aynı çizimde tekrarlanan çelişkisiz kolon/perde detay kesit ailesiyle uyuşuyor. Eleman kimliği ve fiziksel ölçü doğrulanmış sayılmaz.":
        "Etichetta illeggibile; la sezione chiusa nel ruolo di pianta scelto corrisponde a una famiglia di sezioni di dettaglio pilastro/parete non contraddittoria ripetuta nello stesso disegno. Identità dell'elemento e dimensioni fisiche non sono considerate verificate.",
    "Etiketle yarım santim içinde örtüşen en az iki kolon gerekli":
        "Servono almeno due pilastri che si sovrappongano all'etichetta entro mezzo centimetro",
    "Etiketli balon sembolü kaynak geometridir; tek başına tam aks çizgisi veya fiziksel açıklık değildir.":
        "Un simbolo di bolla con etichetta è geometria sorgente; da solo non è un asse completo né una luce fisica.",
    "Exploded line/text geometry creates drawing-internal scale hypotheses only. Independent physical references and region verification are still required.":
        "La geometria di linee/testi esplosi crea solo ipotesi di scala interne al disegno. Servono comunque riferimenti fisici indipendenti e una verifica dell'area.",
    "Eğik / açılı kiriş çizgisi ({0:.1f}°)":
        "Linea di trave obliqua / inclinata ({0:.1f}°)",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığındadır; farkın yuvarlama, çizim hassasiyeti veya farklı ölçüm tanımından kaynaklandığı belirlenemiyor.":
        "La differenza rientra nell'intervallo di mezza cifra ricavato dalla precisione di scrittura della nota; non si può stabilire se derivi da arrotondamento, precisione del disegno o un'altra definizione di misura.",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığını aşıyor; bu farkın tasarım uyuşmazlığı olup olmadığı ayrıca doğrulanmadı.":
        "La differenza supera l'intervallo di mezza cifra ricavato dalla precisione di scrittura della nota; non è stato verificato separatamente se si tratti di un'incoerenza di progetto.",
    "Farklı etiketli iki kaynak kiriş adayı, sınırlarından türetilen yarı genişlik zarfında T/L temas geometrisi gösteriyor. Bu yalnız geometrik bağlantıdır; fiziksel mesnet veya statik yeterlilik değildir.":
        "Due travi candidate sorgente con etichette diverse mostrano una geometria di contatto a T/L entro l'inviluppo di semilarghezza ricavato dai loro contorni. È solo un collegamento geometrico, non un appoggio fisico né un'adeguatezza strutturale.",
    "Fiziksel değerler seçili ölçek varsayımına çevrilmiştir; bu analiz tek başına bağımsız birim doğrulaması değildir.":
        "I valori fisici sono convertiti con l'ipotesi di scala scelta; questa analisi da sola non è una verifica indipendente dell'unità.",
    "Fiziksel doğrulama beyanı boolean olmalıdır":
        "La dichiarazione di verifica fisica deve essere un booleano",
    "Fiziksel doğrulama beyanı için kaynak kalibrasyon referansları gereklidir.":
        "Per una dichiarazione di verifica fisica servono riferimenti di calibrazione sorgente.",
    "Fiziksel mesafe":
        "Distanza fisica",
    "Fiziksel mesafe hedef birimde temsil edilemiyor":
        "La distanza fisica non può essere rappresentata nell'unità di destinazione",
    "Fiziksel mesafe sıfırdan büyük olmalıdır":
        "La distanza fisica deve essere maggiore di zero",
    "Fiziksel minimum kesit ön kontrolü değerlendirilmedi; seçilen ölçek için yeterli ve çelişkisiz kanıt bulunmuyor. Ham geometri analizi bu uyarıdan bağımsızdır.":
        "La preselezione fisica della sezione minima non è stata valutata; non c'è un indizio sufficiente e non contraddittorio per la scala scelta. L'analisi della geometria grezza è indipendente da questo avviso.",
    "Fiziksel ölçek güvenilir değil":
        "Scala fisica non affidabile",
    "GUI kaynak görünürlüğü katman görünürlüğü ayarından; analiz girdisi ayrı rol seçimi ve WCS bölge politikasından belirlenir.":
        "La visibilità della sorgente nell'interfaccia si imposta con la visibilità dei layer; l'ingresso dell'analisi con la scelta separata dei ruoli e la regola d'area WCS.",
    "Genel katmandaki nesne kolon için yeterli aks ve tarama kanıtı taşımıyor; değerlendirme dışında bırakıldı.":
        "L'entità sul layer generale non porta indizi di assi e campitura sufficienti per un pilastro; è stata esclusa dalla valutazione.",
    "Geometri eşleşmesi aday kanıtıdır; KZ etiketi kaynak pafta ilişkisi, uç desteği ise fiziksel mesnet doğrulaması değildir.":
        "Un abbinamento geometrico è un indizio candidato; un'etichetta KZ è una relazione interna alla tavola sorgente e l'appoggio agli estremi non è una verifica di appoggio fisico.",
    "Geometrik aralık yazılı iki kesit boyutundan biriyle sayısal olarak uyuşuyor; çizim yönü ve kesit eksenleri doğrulanmadığı için bunun genişlik olduğu çıkarılamaz.":
        "La spaziatura geometrica coincide numericamente con una delle due dimensioni di sezione scritte; poiché direzione del disegno e assi di sezione non sono verificati, non si può dedurre che sia la larghezza.",
    "Geometrik aralık, yazılı iki kesit boyutundan hiçbiriyle bu sayısal karşılaştırmada uyuşmuyor.":
        "In questo confronto numerico la spaziatura geometrica non coincide con nessuna delle due dimensioni di sezione scritte.",
    "Geometrik eksen uzunluğu doğrulanamadı.":
        "Non è stato possibile verificare la lunghezza geometrica dell'asse.",
    "Geometrik eşleştirme toleransları seçilen ölçek varsayımından türetilmiştir; birim çelişkisinde ham koordinatlardaki toleranslar fiziksel olarak güvenilir değildir.":
        "Le tolleranze di abbinamento geometrico derivano dall'ipotesi di scala scelta; in caso di conflitto di unità le tolleranze in coordinate grezze non sono fisicamente affidabili.",
    "Geometrik sınıf adayı ile aynı kodlu kaynak detay başlığı çelişiyor":
        "La classe geometrica candidata contraddice il titolo di dettaglio sorgente con lo stesso codice",
    "Geometrik ön tarama: doğrulanmış sınır kalınlığı ({0:.1f} {1}) yazılım içi inceleme eşiğinin ({2:.1f} {3}) altında. Kat yüksekliği, fiziksel eleman türü, süneklik ve uygulanabilir yönetmelik koşulları bilinmediğinden bu bir perde sayımı veya yönetmelik ihlali değildir.":
        "Preselezione geometrica: lo spessore del contorno verificato ({0:.1f} {1}) è sotto la soglia interna di controllo del software ({2:.1f} {3}). Poiché altezza di piano, tipo fisico dell'elemento, duttilità e condizioni normative applicabili sono ignoti, non è né un conteggio di pareti né una violazione normativa.",
    "Gerçek geometrik çakışma tespit edildi.":
        "È stata rilevata una vera sovrapposizione geometrica.",
    "Geçersiz veya sayısal olarak ayırt edilemeyen eksen güvenilir geometri olarak raporlanmadı.":
        "Un asse non valido o numericamente indistinguibile non è stato riportato come geometria affidabile.",
    "Geçersiz şiddet: {0}":
        "Gravità non valida: {0}",
    "Geçici DXF dosyası oluşturulamadı veya boş.":
        "Non è stato possibile creare il file DXF temporaneo oppure è vuoto.",
    "Geçici DXF doğrulanamadı.":
        "Non è stato possibile verificare il DXF temporaneo.",
    "Groups use overlapping text-rounding intervals and distinct source geometry. No mean is calculated; grouping is review support only, not calibration.":
        "I gruppi usano intervalli di arrotondamento dei testi sovrapposti e geometrie sorgente distinte. Non si calcola una media; il raggruppamento è solo un aiuto alla verifica, non una calibrazione.",
    "HATCH bileşik geometrisi mevcut ancak katmanı seçili kolon/perde bağlamında değil; aday olarak sınıflandırılmadı":
        "Esiste una geometria HATCH composta ma il suo layer non rientra nel contesto pilastro/parete scelto; non è stata classificata come candidata",
    "HATCH sınırı seçili kolon/perde katmanında değil; çoklu, eğri veya çözülemeyen sınır geometri adayı olarak kullanılmadı":
        "Il contorno HATCH non è su un layer pilastro/parete scelto; un contorno multiplo, curvo o non risolvibile non è stato usato come candidato geometrico",
    "HATCH sınırı tek kapalı, düzlemsel ve düz kenarlı ortogonal kontur olarak çözülemedi":
        "Non è stato possibile risolvere il contorno HATCH come un unico contorno ortogonale chiuso, piano e a lati rettilinei",
    "HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "Non è stato possibile verificare l'HATCH come un unico contorno rettangolare piano chiuso",
    "HATCH çoklu path/iç boşluk içeriyor; birleşik kesit sınırı olarak yorumlanmadı":
        "L'HATCH contiene più percorsi/vuoti interni; non è stato interpretato come contorno di sezione composta",
    "Ham WCS mesafesi hesaplanamadı":
        "Non è stato possibile calcolare la distanza WCS grezza",
    "Ham WCS mesafesi sonlu ve sıfırdan büyük olmalıdır":
        "La distanza WCS grezza deve essere finita e maggiore di zero",
    "Her aks etiketi profil değeri (balon_katmanı, metin_katmanı) ikilisi olmalıdır":
        "Ogni valore del profilo di etichetta d'asse deve essere una coppia (layer della bolla, layer del testo)",
    "INSERT içindeki HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "Non è stato possibile verificare l'HATCH all'interno dell'INSERT come un unico contorno rettangolare piano chiuso",
    "INSERT içindeki seçili HATCH tek, kapalı ve düzlemsel dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "Non è stato possibile risolvere l'HATCH scelto all'interno dell'INSERT come un unico contorno rettangolare piano chiuso; non è stato prodotto alcun pilastro candidato.",
    "INSERT içindeki seçili geometrik nesne desteklenen doğrulanmış kolon sınırına çevrilemedi.":
        "Non è stato possibile convertire l'entità geometrica scelta all'interno dell'INSERT in un contorno di pilastro verificato supportato.",
    "INSERT içindeki seçili geometrinin fiziksel kesit ölçüsü doğrulanamadı; kaynak nesne kolon ölçüsü olarak kullanılmadı.":
        "Non è stato possibile verificare la dimensione fisica di sezione della geometria scelta all'interno dell'INSERT; l'entità sorgente non è stata usata come dimensione del pilastro.",
    "INSERT içindeki seçili katman geometrisi bu analiz yolunda bağımsız kolon sınırı olarak çözümlenmedi.":
        "La geometria del layer scelto all'interno dell'INSERT non è stata risolta come contorno di pilastro indipendente in questo percorso di analisi.",
    "INSERT içindeki {0} nesnesi güvenle dönüştürülemedi":
        "Non è stato possibile trasformare in modo affidabile l'entità {0} all'interno dell'INSERT",
    "INSERT kırpma durumu belirlenemedi; iç aks geometrisi dışlandı.":
        "Non è stato possibile determinare lo stato di ritaglio dell'INSERT; la geometria degli assi interna è stata esclusa.",
    "INSERT kırpma durumu güvenilir biçimde belirlenemedi; iç geometri okunmadı.":
        "Non è stato possibile determinare in modo affidabile lo stato di ritaglio dell'INSERT; la geometria interna non è stata letta.",
    "INSERT çocukları güvenle dönüştürülemedi: {0}":
        "Non è stato possibile trasformare in modo affidabile i figli dell'INSERT: {0}",
    "INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; iç geometri dışlandı.":
        "Non è stato possibile calcolare la relazione dell'INSERT con l'area di analisi; la geometria interna è stata esclusa.",
    "INSUNITS is a metadata hypothesis. Candidate comparisons can expose local agreement or conflict, but cannot establish whether the header or the exploded annotation is physically correct.":
        "INSUNITS è un'ipotesi di metadati. I confronti tra candidati possono mostrare accordo o conflitto locale, ma non stabilire se l'intestazione o l'annotazione esplosa sia fisicamente corretta.",
    "JSON raporunda desteklenmeyen değer türü: {0}":
        "Tipo di valore non supportato nel rapporto JSON: {0}",
    "JSON raporunda döngüsel veri yapısı desteklenmiyor":
        "Le strutture di dati cicliche non sono supportate nel rapporto JSON",
    "KOLON : {0} adet geometrik aday ({1} polyline/circle/line-loop + {2} modelspace HATCH + {3} blok) | açık->kapalı {4} | çakışık silinen {5} | geçersiz silinen {6} | çakışık blok (silinmedi) {7}":
        "PILASTRO : {0} candidati geometrici ({1} polilinea/cerchio/anello di linee + {2} HATCH dello spazio modello + {3} blocco) | aperto->chiuso {4} | sovrapposti rimossi {5} | non validi rimossi {6} | blocco sovrapposto (non rimosso) {7}",
    "Kalibrasyon aralığı sonlu değil":
        "L'intervallo di calibrazione non è finito",
    "Kalibrasyon geçersiz veya çelişkili ({0}); analiz yapılmadı. Referansları gözden geçirip kalibrasyonu yeniden hesaplayın.":
        "La calibrazione non è valida o è contraddittoria ({0}); nessuna analisi eseguita. Controllare i riferimenti e ricalcolare la calibrazione.",
    "Kalibrasyon katsayısı sonlu ve pozitif olmalıdır":
        "Il fattore di calibrazione deve essere finito e positivo",
    "Kalibrasyon referanslarının WCS noktaları seçili analiz bölgesinin dışında; başka plan/detay ölçeği bu bölgeye uygulanmadı. Bölge içinden yeniden kalibre edin.":
        "I punti WCS dei riferimenti di calibrazione sono fuori dall'area di analisi scelta; la scala di un'altra pianta/dettaglio non è stata applicata a quest'area. Ricalibrare all'interno dell'area.",
    "Kalibrasyon sayısal olarak tutarlı olsa bile referansların tümü birden fazla bağımsız fiziksel kaynakla kullanıcı tarafından doğrulanmış olarak işaretlenmedi; fiziksel ön kontrol yapılmadı.":
        "Anche se la calibrazione è numericamente coerente, non tutti i riferimenti sono stati marcati dall'utente come verificati da più di una fonte fisica indipendente; non è stata eseguita alcuna preselezione fisica.",
    "Kalibrasyon ölçeği 1 {0} = {1:.12g} ham birim; başlık birimi {2}, geometrik hipotez {3}. Kullanıcı kalibrasyonu açıkça seçildi; başlık birim/ölçek çelişkisi gizlenmedi.":
        "Scala di calibrazione 1 {0} = {1:.12g} unità grezze; unità dell'intestazione {2}, ipotesi geometrica {3}. La calibrazione dell'utente è stata scelta esplicitamente; il conflitto unità dell'intestazione/scala non è nascosto.",
    "Kalibrasyon özeti kaynak referanslarıyla uyuşmuyor; yeniden hesaplayın.":
        "Il riepilogo della calibrazione non corrisponde ai riferimenti sorgente; ricalcolarlo.",
    "Kapalı L kesit, tekil plan etiketi ve aynı bölgedeki açık perde detay başlığıyla eşleşen yön/ayna bağımsız kesit ailesiyle uyuşuyor; fiziksel uygunluk ayrı değerlendirilir":
        "La sezione chiusa a L corrisponde a una famiglia di sezioni indipendente da direzione/specchiatura, associata a un'etichetta di pianta univoca e a un titolo di dettaglio di parete aperto nella stessa area; la conformità fisica è valutata separatamente",
    "Kapalı dikdörtgenin doğrulanmış ham geometri oranı {0}; fiziksel eleman türü belirlenmedi":
        "Il rapporto verificato della geometria grezza del rettangolo chiuso è {0}; il tipo fisico dell'elemento non è stato determinato",
    "Kapalı dikdörtgenin {0}; fiziksel eleman türü belirlenmedi":
        "Rettangolo chiuso: {0}; il tipo fisico dell'elemento non è stato determinato",
    "Kapalı ortogonal birleşik kesit geometrisi doğrulandı; COLUMN/PERDE fiziksel türü belirlenmedi":
        "È stata verificata una geometria di sezione composta ortogonale chiusa; il tipo fisico PILASTRO/PARETE non è stato determinato",
    "Kapalı, düz kenarlı, basit ortogonal sınır; değerler ham çizim birimindedir":
        "Contorno ortogonale semplice, chiuso e a lati rettilinei; valori in unità grezze del disegno",
    "Kapalı, kompakt LINE döngüsünün içinde birden fazla olası aks etiketi bulundu.":
        "Nell'anello LINE chiuso e compatto sono state trovate più etichette d'asse possibili.",
    "Kaynak KZ etiketinde kesit ölçüsü notu bulunmuyor.":
        "L'etichetta KZ sorgente non porta una nota di dimensione di sezione.",
    "Kaynak LINE uçları kapalı, konveks ve karşılıklı kenarları eşleşen bir çevrim oluşturuyor; tek karakterli/numaralı yazı çevrimin içinde. Bu kayıt sembol çevrimidir, kiriş değildir.":
        "Gli estremi delle LINE sorgente formano un anello chiuso e convesso con lati opposti coincidenti; nell'anello c'è un testo di un carattere/numero. Questo record è un anello di simbolo, non una trave.",
    "Kaynak LINE çifti etiketli kapalı aks-balonu çevriminin parçası; kiriş adayı olarak sunulmadı.":
        "La coppia di LINE sorgente fa parte di un anello chiuso di bolla d'asse con etichetta; non è stata presentata come trave candidata.",
    "Kaynak LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin parçası; kiriş sınıflandırılmadı.":
        "La coppia di LINE sorgente fa parte di un anello di simbolo chiuso con un'etichetta d'asse ripetuta; non è stata classificata come trave.",
    "Kaynak aks blokları okunurken analiz iptal edildi":
        "Analisi annullata durante la lettura dei blocchi d'asse sorgente",
    "Kaynak aks bulunamadı; akslar kolon merkezlerinden tahmin edildi.":
        "Nessun asse sorgente trovato; gli assi sono stati stimati dai centri dei pilastri.",
    'Kaynak aks bulunamadı; çizim mimari plan göründüğü için belirsiz adaylardan aks tahmin edilmedi.':
        'Nessun asse sorgente trovato; il disegno sembra una pianta architettonica, quindi non è stato stimato alcun asse dai suoi candidati incerti.',
    "Kaynak aks etiketi güvenilir biçimde eşleştirilemedi.":
        "Non è stato possibile abbinare in modo affidabile l'etichetta d'asse sorgente.",
    "Kaynak aks geometrisi bulunamadı; kolon merkezi referansları kaynak aks sayısına veya açıklık hesabına katılmadı.":
        "Nessuna geometria d'asse sorgente trovata; i riferimenti ai centri dei pilastri non sono stati inclusi né nel conteggio degli assi sorgente né nel calcolo delle luci.",
    "Kaynak aks katmanındaki çizgi seçilen analiz bölgesinin dışında, fakat aynı plan için türetilen dar bağlam okuma alanında ve plan açıklığı boyunca uzanıyor. Geometri/etiket ilişkisi aday olarak saklandı; komşu planı dışlamak ve gerçek aksı doğrulamak için kaynak balon/etiket veya taşıyıcı hizası ayrıca incelenmeli.":
        "La linea sul layer degli assi sorgente è fuori dall'area di analisi scelta ma dentro la stretta area di lettura del contesto ricavata per la stessa pianta, e si estende lungo la luce della pianta. La relazione geometria/etichetta è stata registrata come candidata; per escludere una pianta vicina e verificare l'asse reale vanno controllati separatamente bolla/etichetta sorgente o l'allineamento degli elementi portanti.",
    "Kaynak aks ve aks tahmini için kolon bulunamadı":
        "Nessun pilastro trovato per gli assi sorgente e la stima degli assi",
    "Kaynak akslar okunurken analiz iptal edildi":
        "Analisi annullata durante la lettura degli assi sorgente",
    "Kaynak geometri etikete göre doğrulanamadı.":
        "Non è stato possibile verificare la geometria sorgente rispetto all'etichetta.",
    "Kaynak geometrisinde sonlu olmayan koordinat var":
        "La geometria sorgente contiene una coordinata non finita",
    "Perde rolüne seçilen katmanlardaki kapalı konturlar üzerindeki uç temasıdır; kolon rolü listesiyle aynı geometrik ölçüt kullanılır. Geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Açık çizgilerle çizilmiş perdelerin konturu yoktur ve aranmaz.":
        "Contatti di estremità sui contorni chiusi dei layer scelti per il ruolo parete; stesso criterio geometrico dell'elenco del ruolo pilastro. Osservazione geometrica; non verifica un appoggio fisico né l'adeguatezza del sistema portante. Le pareti disegnate con linee aperte non hanno contorno e non vengono cercate.",
    "Kaynak kapalı düşey kontur üzerindeki uç teması geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Bu liste yalnız kolon rolüne seçilen katmanlardaki konturları arar; perde rolündeki katmanlar aranmaz. Listede perde bulunmaması kiriş ucunun perdeye değmediği anlamına gelmez.":
        "Il contatto di estremità sul contorno verticale sorgente chiuso è un'osservazione geometrica; non verifica un appoggio fisico né l'adeguatezza del sistema strutturale. Questo elenco cerca solo i contorni sui layer scelti per il ruolo pilastro; i layer del ruolo parete non vengono esaminati. L'assenza di una parete in questo elenco non significa che l'estremità della trave non tocchi una parete.",
    "Kaynak kesit ölçüleri tek bir standart mm/cm/m hipotezini desteklemiyor. Açık kullanıcı birimi yalnız analiz varsayımıdır; fiziksel ölçek doğrulanmadı.":
        "Le dimensioni di sezione sorgente non sostengono un'unica ipotesi standard mm/cm/m. L'unità esplicita dell'utente è solo un'ipotesi di analisi; la scala fisica non è stata verificata.",
    "Kaynak sınır çizgileri aynı seçili katmanda değil.":
        "Le linee di contorno sorgente non sono sullo stesso layer scelto.",
    "Kaynak sınır çizgilerinin tamamı doğrudan modelspace geometrisi değil; INSERT bağlamı çözümlenemedi.":
        "Non tutte le linee di contorno sorgente sono geometria diretta dello spazio modello; il contesto INSERT non è stato risolto.",
    "Kaynak sınırın düzlemsel WCS uçları doğrulanamadı.":
        "Non è stato possibile verificare gli estremi WCS piani del contorno sorgente.",
    "Kaynak çevrim içindeki tekrar eden aks etiketi beam etiketi olarak kullanılmadı.":
        "L'etichetta d'asse ripetuta nell'anello sorgente non è stata usata come etichetta di trave.",
    "Kesit ölçüsü doğrulanamadı":
        "Dimensione di sezione non verificata",
    "Kesit/detay bağlam yazısı var; plan üyeliği ve eleman tekrar ilişkisi doğrulanmadı":
        "C'è un testo di contesto sezione/dettaglio; appartenenza alla pianta e relazione di ripetizione degli elementi non sono state verificate",
    "Kiriş adayı kaynak handle ile güvenilir biçimde eşleştirilemedi.":
        "Non è stato possibile abbinare in modo affidabile la trave candidata a un handle sorgente.",
    "Kiriş adayı olarak sınıflandırılmadı.":
        "Non classificato come trave candidata.",
    "Kiriş analizi kullanıcı tarafından iptal edildi":
        "Analisi delle travi annullata dall'utente",
    "Kiriş parçaları işlenirken analiz iptal edildi":
        "Analisi annullata durante l'elaborazione dei segmenti di trave",
    "Kiriş ucu kolon merkezine yakalandı (s_fark={0:.2f}, e_fark={1:.2f})":
        "Estremo della trave agganciato al centro del pilastro (s_diff={0:.2f}, e_diff={1:.2f})",
    "Kiriş çakışma toleransı sonlu ve pozitif olmalıdır":
        "La tolleranza di sovrapposizione delle travi deve essere finita e positiva",
    "Kolon etiketi '{0}' ({1}), kullanıcı onaylı etiket ölçeği":
        "Etichetta di pilastro '{0}' ({1}), scala delle etichette confermata dall'utente",
    "Kolon hizalanması ve ek geometrik kayıtlar aday konumunu destekler; yapı aksı olarak bağımsız doğrulanmadı.":
        "L'allineamento dei pilastri e altri record geometrici sostengono la posizione candidata; non è stata verificata in modo indipendente come asse strutturale.",
    "Kolon ile kiriş veya perde katmanları çakışıyor; blok içindeki bazı adaylar kiriş/perde motoruna aktarılmadı.":
        "I layer dei pilastri si sovrappongono a quelli delle travi o delle pareti; alcuni candidati dentro blocchi non sono stati passati al motore delle travi/pareti.",
    "Kolon kısa kenar medyanı {0:.1f}, çizim cm değil (m/mm) olabilir.":
        "La mediana del lato corto dei pilastri è {0:.1f}; il disegno potrebbe non essere in cm (m/mm).",
    "Kolon merkezi mesafesi sınır geometrisi veya birleşim topolojisi değildir; fiziksel uç desteği doğrulanmadı.":
        "La distanza dal centro del pilastro non è geometria di contorno né topologia di nodo; l'appoggio fisico di estremità non è stato verificato.",
    "Kolon merkezi yakalama açık polyline sınırını sıfır uzunluğa indirecekti; kaynak WCS uçları analizde korundu.":
        "L'aggancio al centro del pilastro avrebbe ridotto il contorno di polilinea aperta a lunghezza nulla; gli estremi WCS sorgente sono stati mantenuti nell'analisi.",
    "Kolon merkezine analitik uç yakalama çizgiyi sıfır uzunluğa indiriyordu; ham XY uçları analizde korundu.":
        "L'aggancio analitico dell'estremo al centro del pilastro ha ridotto la linea a lunghezza nulla; gli estremi XY grezzi sono stati mantenuti nell'analisi.",
    "Kolon merkezlerinin koordinat grubu; kaynak yapı aksı doğrulaması değildir.":
        "Gruppo di coordinate dei centri dei pilastri; non è una verifica di un asse strutturale sorgente.",
    "Kolon ve perde sayıları geometri adaylarıdır, fiziksel eleman adedi değildir; tekil LINE perde sınırı kayıtları perde_sayisi alanına katılmaz":
        "I numeri di pilastri e pareti sono candidati geometrici, non numeri di elementi fisici; i contorni di parete a LINE singola non sono inclusi nel campo perde_sayisi",
    "Kolon ölçüsü güvenilir biçimde doğrulanamadı; minimum kesit kontrolü yapılamadı.":
        "Non è stato possibile verificare in modo affidabile la dimensione del pilastro; il controllo della sezione minima non è stato possibile.",
    "Kolon ölçüsü {0} olduğundan minimum kesit kontrolü yapılamadı.{1}":
        "La dimensione del pilastro è {0}, quindi il controllo della sezione minima non è stato possibile.{1}",
    "Kullanıcı kalibrasyonu: 1 {0} = {1:.12g} ham CAD birimi. {2} farklı WCS referans aralığı; aralıkların kaynakça bağımsızlığı ayrıca doğrulanmadı. Koordinatlar ve motor geometrileri ham WCS biriminde kalır.":
        "Calibrazione dell'utente: 1 {0} = {1:.12g} unità CAD grezze. {2} luci di riferimento WCS distinte; l'indipendenza delle fonti delle luci non è stata verificata separatamente. Coordinate e geometrie del motore restano in unità WCS grezze.",
    "Kullanımdan kaldırıldı: katman adlandırması yönetmelik konusu değildir; eski raporların okunabilmesi için tutulur.":
        "Obsoleto: la denominazione dei layer non è un requisito normativo; mantenuto per leggere i rapporti precedenti.",
    "KİRİŞ : {0} adet aday | çift çizgiden eksen {1} | tek çizgi {2} | uç yakalanan {3} | çakışık silinen {4} | sıfır boy silinen {5} | kolon dışı uç {6}":
        "TRAVE : {0} candidati | asse da coppia di linee {1} | linea singola {2} | estremo agganciato {3} | sovrapposti rimossi {4} | lunghezza nulla rimossi {5} | estremo fuori dal pilastro {6}",
    "LINE uzunluğu ({0:.12g} ham birim) uç yakalama toleransından küçük/eşit; sıfır boy kabul edilmedi ve kaynak çizgi korundu.":
        "La lunghezza della LINE ({0:.12g} unità grezze) è minore o uguale alla tolleranza di aggancio degli estremi; la lunghezza nulla non è stata accettata e la linea sorgente è stata mantenuta.",
    "MEASUREMENT başlığı farklı: DWG={0}, üretilen DXF={1}; fiziksel birim kararı değildir.":
        "L'intestazione MEASUREMENT è diversa: DWG={0}, DXF generato={1}; non è una decisione sull'unità fisica.",
    "Mekânsal bileşenler yalnız öneridir; kesişen/uzun geometri, yakın başlıksız çizimler ve blok içi üyelik insan veya açık bölge seçimi gerektirebilir.":
        "Le componenti spaziali sono solo proposte; geometria intersecante/lunga, disegni vicini senza titolo e appartenenza dentro blocchi possono richiedere una persona o una scelta esplicita dell'area.",
    "Metin kapsamı birden fazla yakın balonla örtüştüğü için etiket ilişkisi belirsiz bırakıldı.":
        "La relazione dell'etichetta è rimasta incerta perché l'estensione del testo copre più bolle vicine.",
    "Metin yönü tek başına kullanılmadı; ilişki için eksen içi konum veya ölçüyle desteklenen uç yakınlığı da doğrulanmadı.":
        "La direzione del testo non è stata usata da sola; per la relazione non è stata verificata né una posizione sull'asse né una vicinanza all'estremo sostenuta da una quota.",
    "Mevcut geometri tek başına çift sınır kanıtı sağlamadı.":
        "La geometria esistente da sola non ha fornito un indizio di doppio contorno.",
    "Mevcut geometrik koşulları sağlayan etiket/geometri ilişkisi tekil değil; kaynak etiketi doğrulanmadı.":
        "La relazione etichetta/geometria che soddisfa le condizioni geometriche attuali non è univoca; l'etichetta sorgente non è stata verificata.",
    "Mevcut paralellik, genişlik ve örtüşme eşleştirmesi; fiziksel kiriş doğrulaması değildir.":
        "Abbinamento attuale per parallelismo, larghezza e sovrapposizione; non è una verifica fisica della trave.",
    "Modelspace TEXT; font konturu yaklaşık; INSERT/MTEXT/XCLIP ilişkileri çözümlenmedi.":
        "TEXT dello spazio modello; contorno del carattere approssimato; relazioni INSERT/MTEXT/XCLIP non risolte.",
    "Modelspace dışındaki layout ve çizim yöneticisi metadata'sı kopyalanmaz":
        "I layout fuori dallo spazio modello e i metadati del gestore dei disegni non vengono copiati",
    "Mükerrer/silinen çizgi geometrik çakışması tespit edildi.":
        "È stata rilevata una sovrapposizione geometrica di linee duplicate/rimosse.",
    "Nesne analiz penceresini kesiyor; tam içerme politikası nedeniyle kaynak geometrisi analize kopyalanmadı.":
        "L'entità attraversa la finestra di analisi; secondo la regola di contenimento completo la sua geometria sorgente non è stata copiata nell'analisi.",
    "Nested INSERT dönüşümü çözümlenemedi; kaynak nesne aday olarak dışlandı.":
        "Non è stato possibile risolvere la trasformazione dell'INSERT annidato; l'entità sorgente è stata esclusa come candidata.",
    "No physical scale is inferred from this observation.":
        "Da questa osservazione non si deduce alcuna scala fisica.",
    "Not değeri ile geometrik genişlik sayısal olarak aynı; bu tek başına fiziksel ölçüyü doğrulamaz.":
        "Il valore della nota e la larghezza geometrica sono numericamente uguali; da solo ciò non verifica la dimensione fisica.",
    "Ortak düşey katmandaki sınır açık, eğri, kendini kesen veya düzlemsel ortogonal olmayan geometri olarak çözülemedi":
        "Non è stato possibile risolvere il contorno sul layer verticale condiviso; è aperto, curvo, autointersecante o non è una geometria ortogonale piana",
    "Ortak katman INSERT geometrisi dönüştürülemedi: {0}":
        "Non è stato possibile trasformare la geometria INSERT del layer condiviso: {0}",
    "Ortak katman INSERT içindeki geometri güvenle dönüştürülemedi":
        "Non è stato possibile trasformare in modo affidabile la geometria all'interno dell'INSERT del layer condiviso",
    "Ortak katman geometrisi geçersiz INSERT ölçeği nedeniyle değerlendirilmedi":
        "La geometria del layer condiviso non è stata valutata per una scala INSERT non valida",
    "Ortak katman iç içe INSERT geometrisi değerlendirilmedi":
        "La geometria INSERT annidata del layer condiviso non è stata valutata",
    "PAFTA_ACADSHARP_READER dosyası bulunamadı: {0}":
        "File PAFTA_ACADSHARP_READER non trovato: {0}",
    "PERDE : {0} kapalı/outline geometri adayı | eksen {1}":
        "PARETE : {0} candidati geometrici chiusi/contorno | asse {1}",
    "Paftanın başlıkları bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'). Bölge seçilmeden bulunan eleman sayıları detay ve tablo çizimlerini de içerebilir.":
        "I titoli della tavola indicano una tavola di dettaglio/tabella/tracciamento invece di una pianta di carpenteria (ad es. '{0}'). Senza un'area scelta, i numeri degli elementi possono includere anche disegni di dettaglio e tabelle.",
    "Paylaşılan belgede çizim kapsamı belirlenemedi; analiz durduruldu":
        "Non è stato possibile determinare l'ambito del disegno nel documento condiviso; analisi interrotta",
    "Per-type modelspace and aggregate block-definition inventories are compared. A lower count for recognized geometric types blocks conversion. Aggregate counts do not prove per-block identity, coordinate, topology, INSERT-transform, or full DWG/DXF equivalence.":
        "Si confrontano gli inventari per tipo dello spazio modello e gli inventari complessivi delle definizioni di blocco. Un numero minore di tipi geometrici riconosciuti blocca la conversione. I numeri complessivi non provano identità per blocco, coordinate, topologia, trasformazione INSERT né equivalenza DWG/DXF completa.",
    "Perde adayı en/boy oranı (uzun/kalınlık={0:.2f} < {1:.1f}) sınırının altında; eleman türü ek kanıtla belirlenmeli":
        "Il rapporto dei lati della parete candidata è sotto il limite (lunghezza/spessore={0:.2f} < {1:.1f}); il tipo di elemento va determinato con ulteriori indizi",
    "Perde geometrisi kesin doğrulanamadı":
        "Non è stato possibile verificare con certezza la geometria della parete",
    "Perde kalınlığı fiziksel eşiğe göre karşılaştırılmadı; ölçek çelişkili veya bağımsız fiziksel doğrulama için yetersiz.":
        "Lo spessore della parete non è stato confrontato con la soglia fisica; la scala è contraddittoria o insufficiente per una verifica fisica indipendente.",
    "Plan bağlamı için analiz bölgesi belirtilmedi; kaynak etiket eşlemesi belirsiz bırakıldı.":
        "Non è stata data un'area di analisi per il contesto della pianta; l'abbinamento delle etichette sorgente è rimasto incerto.",
    "Plan başlığı veya iki yapısal etiket ailesi yalnız öneri düzeyinde plan kanıtı sağlıyor":
        "Un titolo di pianta o due famiglie di etichette strutturali forniscono indizi di pianta solo a livello di proposta",
    "Plan başlığı/taşıyıcı etiket aileleri ile kesit/detay başlığı aynı mekânsal bileşende; otomatik üyelik güvenli değil":
        "Titolo di pianta/famiglie di etichette strutturali e un titolo di sezione/dettaglio sono nella stessa componente spaziale; un'appartenenza automatica non è sicura",
    "Plan geometrisi bir taşıyıcı blok (INSERT) içinde; tüm pafta bölge analizindeki kuralla düzleştirilerek analiz edildi. Ölçü (DIMENSION) gibi desteklenmeyen türler eleman motorlarına aktarılmadı, aks ve etiket okuması kaynak paftadan yapıldı.":
        "La geometria della pianta è in un blocco contenitore (INSERT); è stata esplosa e analizzata con la stessa regola dell'analisi d'area di tutta la tavola. Tipi non supportati come le quote (DIMENSION) non sono stati passati ai motori degli elementi; assi ed etichette sono stati letti dalla tavola sorgente.",
    "Plan kesit geometrisi, aynı çizimde birden fazla açık kolon/perde detay başlığında tekrarlanan tekil kesit sınıfıyla uyuşuyor; bu pafta içi sınıf kanıtıdır, fiziksel birim veya yönetmelik değerlendirmesi değildir":
        "La geometria di sezione della pianta corrisponde a una classe di sezione univoca ripetuta in più di un titolo esplicito di dettaglio pilastro/parete dello stesso disegno; è un indizio di classe interno alla tavola, non una valutazione dell'unità fisica o della norma",
    "Poligonun kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "Non è stato possibile verificare che il poligono sia una trave; è stato mantenuto come candidato.",
    "Polyline kapalı, düz kenarlı dikdörtgen olarak doğrulanamadı; kiriş adayı üretilmedi.":
        "Non è stato possibile verificare la polilinea come rettangolo chiuso a lati rettilinei; non è stata prodotta alcuna trave candidata.",
    "Referans kaynağı boş olamaz":
        "La fonte del riferimento non può essere vuota",
    "Seçili WCS bölgesinde farklı DIMLFAC bağlamları var. Bu değerler fiziksel ölçeği kanıtlamaz; çizim planı ve detay bölgeleri ayrılmadan fiziksel ön kontrol güvenli sayılamaz.":
        "Nell'area WCS scelta esistono contesti DIMLFAC diversi. Questi valori non provano la scala fisica; la preselezione fisica non può essere considerata sicura finché le aree di pianta e di dettaglio non sono separate.",
    "Seçili aks LINE koordinatları sonlu değil; geometri dışlandı.":
        "Le coordinate della LINE d'asse scelta non sono finite; la geometria è stata esclusa.",
    "Seçili aks katmanındaki çizgi dışı geometri aks olarak yorumlanmadı.":
        "La geometria non lineare sul layer degli assi scelto non è stata interpretata come asse.",
    "Seçili analiz bağlamında tekil kaynak KZ etiketi eşleşmesi doğrulanamadı; INSERT içi metinler eşleştirilmedi.":
        "Nel contesto di analisi scelto non è stato possibile verificare un abbinamento univoco con un'etichetta KZ sorgente; i testi all'interno degli INSERT non sono stati abbinati.",
    'Seçili analiz bağlamında yön, ortak sınır aralığı ve kesit şeridi koşullarını sağlayan tekil kiriş etiketi bulunamadı.':
        'Nessuna etichetta univoca di trave soddisfa direzione, intervallo comune dei bordi e fascia di sezione nel contesto scelto.',
    "Kaynak INSERT zincirinden WCS'ye taşınan etikette yön, katman ve tekil eşleşme koşulları sağlandı; ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        'L’etichetta trasformata dalla catena INSERT sorgente a WCS soddisfa direzione, layer e associazione univoca; scala e trave fisica non sono verificate.',
    "Seçili analiz bölgesinde kesit/detay/merdiven/donatı bağlamı başlığı bulundu. Bu geometri otomatik olarak ana plan elemanı veya aynı kalibrasyon alanı sayılmadı; başlık ve WCS bağlamını inceleyip plan ile detayları ayrı analiz edin.":
        "Nell'area di analisi scelta è stato trovato un titolo di contesto sezione/dettaglio/scala/armatura. Questa geometria non è stata considerata automaticamente elemento principale della pianta né stessa area di calibrazione; controllare il titolo e il contesto WCS e analizzare pianta e dettagli separatamente.",
    "Seçili düşey eleman katmanında LINE uçlarından basit, kapalı ve kendini kesmeyen kontur kuruldu; ortogonal olmayan geometri için fiziksel kesit veya eleman türü çıkarılmadı":
        "Sul layer degli elementi verticali scelto è stato costruito dagli estremi delle LINE un contorno semplice, chiuso e non autointersecante; per una geometria non ortogonale non sono stati ricavati né sezione fisica né tipo di elemento",
    "Seçili düşey eleman katmanında LINE uçlarından topolojik olarak kapalı, düzlemsel ve basit bileşik kontur kuruldu; fiziksel eleman türü ayrıca doğrulanmadı":
        "Sul layer degli elementi verticali scelto è stato costruito dagli estremi delle LINE un contorno composto topologicamente chiuso, piano e semplice; il tipo fisico dell'elemento non è stato verificato separatamente",
    "Seçili katman ve bölgede KZ etiketleri var, ancak hiçbir ilişki doğrulanmadı.":
        "Sul layer e nell'area scelti ci sono etichette KZ, ma nessuna relazione è stata verificata.",
    "Seçili katmandaki HATCH tek, kapalı, düzlemsel ve doğrulanmış dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "Non è stato possibile risolvere l'HATCH sul layer scelto come un unico contorno rettangolare chiuso, piano e verificato; non è stato prodotto alcun pilastro candidato.",
    "Seçili katmandaki eski POLYLINE kapalı, düz kenarlı ve doğrulanmış dikdörtgen 2D kesit olarak çözülemedi.":
        "Non è stato possibile risolvere la vecchia POLYLINE sul layer scelto come sezione 2D rettangolare chiusa, a lati rettilinei e verificata.",
    "Seçili katmandaki eğik LINE aks olarak sınıflandırılmadı.":
        "Una LINE inclinata sul layer scelto non è stata classificata come asse.",
    "Seçili kaynak katman ve analiz bölgesinde doğrudan modelspace KZ etiketi bulunamadı.":
        "Sul layer sorgente e nell'area di analisi scelti non è stata trovata alcuna etichetta KZ diretta dello spazio modello.",
    "Seçili kiriş katmanında blok içi kaynak geometri bulundu; bu çağrı yolunda blok dönüşüm zinciri kiriş eşleştirmesine aktarılmadı.":
        "Sul layer delle travi scelto è stata trovata geometria sorgente dentro blocchi; in questo percorso di chiamata la catena di trasformazioni dei blocchi non è stata passata all'abbinamento delle travi.",
    "Seçili kiriş katmanındaki HATCH sınırı otomatik olarak kiriş kabul edilmedi; çevrim, boşluk ve sınır ilişkisinin insan incelemesi gerekir.":
        "Il contorno HATCH sul layer delle travi scelto non è stato accettato automaticamente come trave; le relazioni di anello, vuoto e contorno richiedono una verifica umana.",
    "Seçili kiriş katmanındaki açık polyline iki noktalı, düzlemsel ve düz bir sınır olarak çözülemedi; kaynak geometri korundu.":
        "Non è stato possibile risolvere la polilinea aperta sul layer delle travi scelto come contorno rettilineo, piano e a due punti; la geometria sorgente è stata mantenuta.",
    "Seçili kolon katmanında doğrulanmış kesit; yapı türü adaydır":
        "Sezione verificata sul layer dei pilastri scelto; il tipo strutturale è un candidato",
    "Seçili kolon katmanında iç içe INSERT geometrisi bulundu; dönüşüm zinciri bu analiz yolunda çözümlenmedi.":
        "Sul layer dei pilastri scelto è stata trovata geometria INSERT annidata; la catena di trasformazioni non è stata risolta in questo percorso di analisi.",
    "Seçili perde katmanındaki {0} nesnesi motor tarafından desteklenmiyor":
        "L'entità {0} sul layer delle pareti scelto non è supportata dal motore",
    "Seçili planın dışında kalan kaynak aks geometrisi bağlamsal inceleme adayı olarak korundu; kaynak aks sayısına eklenmedi.":
        "La geometria d'asse sorgente fuori dalla pianta scelta è stata mantenuta come candidato di contesto da verificare; non è stata aggiunta al conteggio degli assi sorgente.",
    "Sonlu olmayan koordinat içeren LINE kiriş analizi dışında bırakıldı.":
        "Una LINE con una coordinata non finita è stata esclusa dall'analisi delle travi.",
    "Sonlu olmayan koordinat içeren polyline kolon analizi dışında bırakıldı.":
        "Una polilinea con una coordinata non finita è stata esclusa dall'analisi dei pilastri.",
    "Sonlu olmayan yarıçaplı dairesel kolon geometrisi analiz dışında bırakıldı.":
        "Una geometria di pilastro circolare con raggio non finito è stata esclusa dall'analisi.",
    "Sıfır veya geçersiz ölçekli INSERT perde geometrisine dönüştürülmedi":
        "Un INSERT con scala nulla o non valida non è stato convertito in geometria di parete",
    "Sıfır/negatif yarıçaplı dairesel kolon elendi (r={0})":
        "Pilastro circolare con raggio nullo/negativo rimosso (r={0})",
    "Sıfıra yakın uzunluktaki aks katmanı LINE nesnesi dışlandı.":
        "Una LINE del layer degli assi di lunghezza quasi nulla è stata esclusa.",
    "Sınır doğrulanmadı; perde türü belirlenmedi":
        "Contorno non verificato; tipo di parete non determinato",
    "Sınır doğrulanmış dikdörtgen değil":
        "Il contorno non è un rettangolo verificato",
    "Taşıyıcı blok düzleştirilerek analiz edildi; çıktı kaynak dosyanın blok yapısını korumaz. Kaynak dosyadan farklı bir çıktı yolu verin.":
        "Il blocco contenitore è stato analizzato esploso; l'uscita non mantiene la struttura a blocchi del file sorgente. Indicare un percorso di uscita diverso dal file sorgente.",
    "Tek etiketli balona bağlı; aynı kaynak bağlamında başka aks çizgisiyle devam/kesişim kanıtı yok.":
        "Collegato a una sola bolla con etichetta; nessun indizio di prosecuzione/incrocio con un altro asse nello stesso contesto sorgente.",
    "Tek etiketli balonla sınırlı çizgi parçası tam kaynak aks sayılmadı; belirsiz geometri adayı olarak korundu.":
        "Un segmento di linea delimitato da una sola bolla con etichetta non è stato contato come asse sorgente completo; è stato mantenuto come candidato geometrico incerto.",
    "Tek kolon merkezi ve ek geometrik/kaynak kanıtı yok; düşük kanıtlı referanstır.":
        "Un solo centro di pilastro e nessun altro indizio geometrico/sorgente; è un riferimento con indizio debole.",
    "Tek çizgi perde sınır kalınlığını doğrulamıyor":
        "Una linea singola non verifica lo spessore del contorno della parete",
    "Tek çizginin kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "Non è stato possibile verificare che la linea singola sia una trave; è stata mantenuta come candidata.",
    "Tekil K etiketi gövdesi ve aynı koridorda ölçülen sınır aralığıyla uyumlu ayrı kesit notu bulundu; kaynak çizgi ve metin ilişkisi inceleme adayıdır, fiziksel kiriş doğrulanmadı.":
        "È stata trovata una nota di sezione separata, coerente con il corpo di un'etichetta K univoca e con la spaziatura del contorno misurata nello stesso corridoio; la relazione linea sorgente/testo è un candidato da verificare, la trave fisica non è stata verificata.",
    "Tekil LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin kenarlarıdır; kiriş sınıflandırılmadı.":
        "La coppia di LINE univoca forma i lati di un anello di simbolo chiuso con un'etichetta d'asse ripetuta; non è stata classificata come trave.",
    "Tekil kaynak KZ etiketi ilişkisi kurulmadığı için kesit notu geometrik genişlikle karşılaştırılmadı.":
        "Poiché non è stata stabilita una relazione univoca con un'etichetta KZ sorgente, la nota di sezione non è stata confrontata con la larghezza geometrica.",
    "Tekrarlanan açık kaynak çizim topolojisi nedeniyle aday kesin geometrik kiriş olarak sunulmadı; geometri ve handlelar korundu.":
        "A causa di una topologia di disegno sorgente aperta ripetuta, il candidato non è stato presentato come trave geometrica certa; geometria e handle sono stati mantenuti.",
    "Tekrarlanan paralel çizgi konumlarının bir ucu ortak tabana, diğer uçları yaklaşık doğrusal değişen sınıra oturuyor. Bu, eğik taşıyıcı sınırında farklı boyda nervür/ikincil çizgi örüntüsünü destekler; tek başına nervür veya fiziksel sınıf kanıtı değildir.":
        "Un estremo delle posizioni di linee parallele ripetute poggia su una base comune, gli altri su un contorno che varia in modo circa lineare. Ciò indica un motivo di nervature/linee secondarie di lunghezza variabile su un contorno d'appoggio inclinato; da solo non è un indizio di nervatura né di classe fisica.",
    "Tüm dosyadaki geometrik adaylar; kat/plan ayrımı yapılmadı":
        "Candidati geometrici in tutto il file; nessuna separazione per piano/pianta",
    "Tüm kayıtlar KalibrasyonReferansi olmalıdır":
        "Tutti i record devono essere KalibrasyonReferansi",
    "UYARI: seçilen birim {0}, DXF başlığı {1}; birim doğrulanmadı":
        "AVVISO: unità scelta {0}, intestazione DXF {1}; unità non verificata",
    "Uzun dikdörtgen ve kiriş bağlantısı var; tekil kaynak eleman etiketi bulunmadığından kolon/perde türü açık kaldı":
        "Rettangolo allungato collegato a una trave; in assenza di un'etichetta sorgente univoca dell'elemento, il tipo pilastro/parete è rimasto aperto",
    "Uzun kesit: kolon/perde türü için ek kanıt gerekli":
        "Sezione allungata: servono ulteriori indizi per il tipo pilastro/parete",
    "Uçları uzak ({0:.2f} > {1}) açık kolon polyline'ı kapatılmadı":
        "Polilinea di pilastro aperta con estremi lontani ({0:.2f} > {1}) non chiusa",
    "Uçları yakın ({0:.2f} <= {1}) açık kolon polyline'ı kapatıldı":
        "Polilinea di pilastro aperta con estremi vicini ({0:.2f} <= {1}) chiusa",
    "WCS başlangıç ve bitiş koordinatları aynı olan sıfır boylu LINE elendi.":
        "LINE di lunghezza nulla con coordinate WCS di inizio e fine uguali rimossa.",
    "WCS koordinatı":
        "Coordinata WCS",
    "WCS noktaları aynı boyutta olmalıdır":
        "I punti WCS devono avere la stessa dimensione",
    "WCS noktası 2 veya 3 koordinat içermelidir":
        "Un punto WCS deve contenere 2 o 3 coordinate",
    "XCLIP içeren INSERT aks geometrisi güvenle çözümlenemedi.":
        "Non è stato possibile risolvere in modo affidabile la geometria d'asse INSERT con XCLIP.",
    "XCLIP içeren INSERT bölgede çözülmez; iç içe INSERT en fazla 16 seviye açılır":
        "Un INSERT con XCLIP non viene risolto nell'area; gli INSERT annidati sono espansi fino a 16 livelli",
    "XCLIP içeren INSERT perde analizi dışında bırakıldı":
        "Un INSERT con XCLIP è stato escluso dall'analisi delle pareti",
    "XCLIP içeren ortak katman INSERT geometrisi değerlendirilmedi":
        "La geometria INSERT del layer condiviso con XCLIP non è stata valutata",
    "XCLIP sınırı çözümlenemediği için INSERT içindeki aks geometrisi okunmadı.":
        "La geometria d'asse all'interno dell'INSERT non è stata letta perché il contorno XCLIP non è stato risolto.",
    "XDATA ve özel nesne dictionary ilişkilerinin tamamı garanti edilmez":
        "Non tutte le relazioni XDATA e dei dizionari di oggetti personalizzati sono garantite",
    "XY plan izdüşümü sıfır olan fakat WCS uçları farklı LINE kiriş ekseni olarak işlenmedi; kaynak nesne korundu.":
        "Una LINE con proiezione in pianta XY nulla ma estremi WCS diversi non è stata trattata come asse di trave; l'entità sorgente è stata mantenuta.",
    "Yakın etiket/ölçü notunun özgün kaynak handle ilişkisi doğrulanamadı.":
        "Non è stato possibile verificare la relazione con l'handle sorgente originale dell'etichetta/nota di quota vicina.",
    "Yakın ölçü notu ile doğrulanmış geometri çelişiyor; ilişki doğrulanmadı":
        "La nota di quota vicina contraddice la geometria verificata; la relazione non è stata verificata",
    "Yalnız ONERI durumundaki etiket ölçeği kalibrasyona çevrilebilir":
        "Solo una scala di etichette nello stato ONERI può essere convertita in calibrazione",
    "Yalnız inceleme metriği; etiket eşleşmesi veya fiziksel kiriş kanıtı değildir.":
        "Solo metrica di controllo; non è un abbinamento di etichetta né un indizio di trave fisica.",
    "Yalnız kayan nokta yuvarlaması: 8 koordinat ULP'si belirsizlik aralığının alt fiziksel mesafesine bölünür ve 8 katsayı ULP'si eklenir; çizim veya mühendislik toleransı değildir.":
        "Solo arrotondamento in virgola mobile: 8 ULP di coordinata sono divisi per la distanza fisica inferiore dell'intervallo di incertezza e si aggiungono 8 ULP di coefficiente; non è una tolleranza di disegno né di ingegneria.",
    "Yalnız kayan-nokta sayısal gürültüsü seviyesindeki koordinatlar gruplandı; CAD yakınlık eşiği kullanılmadı.":
        "Sono state raggruppate solo coordinate al livello del rumore numerico in virgola mobile; non è stata usata alcuna soglia di vicinanza CAD.",
    "Yalnızca {0} geometrik örnek var (en az {1} bağımsız kaynak ve bir doğrulanmış dikdörtgen gerekli)":
        "Solo {0} campioni geometrici (servono almeno {1} fonti indipendenti e un rettangolo verificato)",
    "Yerel HATIL kesit notu ve paralel sınır genişliği uyumlu; geometrik kayıt hatıl bağlamı adayıdır, normal kat kirişi veya fiziksel eleman doğrulanmadı.":
        "La nota di sezione HATIL locale e la larghezza del contorno parallelo concordano; il record geometrico è un candidato in contesto di cordolo (hatıl), una normale trave di piano o un elemento fisico non è stato verificato.",
    "Yerel plan etiketi geometriyle ilişkilendirildi; kaynak detay başlığı kesin yapı türü vermiyor.":
        "L'etichetta di pianta locale è stata associata alla geometria; il titolo di dettaglio sorgente non dà un tipo strutturale certo.",
    "Yerel plan etiketi, aynı kodu taşıyan perde detay başlığıyla eşleşti; bu pafta içi sınıflandırma kanıtıdır, fiziksel doğrulama veya yönetmelik sonucu değildir.":
        "L'etichetta di pianta locale corrispondeva a un titolo di dettaglio di parete con lo stesso codice; è un indizio di classificazione interno alla tavola, non una verifica fisica né un risultato normativo.",
    "aks tahmini : {0} adet kolon merkezinden türetildi; kaynak aks değildir ve doğrulanmamıştır":
        "stima degli assi : ricavata da {0} centri di pilastri; non è un asse sorgente e non è verificata",
    "analiz bölgesi : {0} | politika: {1}":
        "area di analisi : {0} | regola: {1}",
    "aynalanmış (negatif ölçekli) yerleşim":
        "inserimenti specchiati (scala negativa)",
    "birim : {0} | başlık $INSUNITS={1} ({2}) | karar kaynağı: {3} | durum: {4}":
        "unità : {0} | intestazione $INSUNITS={1} ({2}) | fonte della decisione: {3} | stato: {4}",
    "blockDefinitionCount is missing or invalid":
        "blockDefinitionCount mancante o non valido",
    "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez":
        "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez",
    "doğrulanmış dikdörtgen veya daire çapı örneği yok":
        "nessun campione di rettangolo o diametro di cerchio verificato",
    "aynı katmanlarda başka CAD gösterimiyle (eski POLYLINE, tarama veya dört çizgi) çizilmiş doğrulanmış kesitler {0} birimini destekliyor, polyline/daire kanıtı ise {1}; otomatik seçim yapılmadı":
        "sezioni verificate disegnate in un'altra forma CAD sugli stessi layer (vecchia POLYLINE, retino o quattro linee) indicano l'unità {0}, mentre polilinee/cerchi indicano {1}; nessuna scelta automatica",
    "doğrulanmış geometrik ölçüler farklı birim aralıklarına düşüyor; otomatik seçim yapılmadı":
        "le dimensioni geometriche verificate cadono in intervalli di unità diversi; nessuna scelta automatica",
    "doğrulanmış geometrik ölçüler güvenilir aralığa uymuyor (medyan {0:.2f})":
        "le dimensioni geometriche verificate non rientrano in un intervallo affidabile (mediana {0:.2f})",
    "dwg_okuyucu yalnızca .dwg girdisi için kullanılabilir":
        "dwg_okuyucu può essere usato solo per ingressi .dwg",
    "düşey eleman adayları : {0} (kesin yapı türü değildir)":
        "elementi verticali candidati : {0} (non è un tipo strutturale certo)",
    "dışlanan nesneler : {0} | nedenler: {1}":
        "entità escluse : {0} | motivi: {1}",
    "en az 6":
        "almeno 6",
    "entityCount is missing or invalid":
        "entityCount mancante o non valido",
    "fiziksel ön kontrol: {0}":
        "preselezione fisica: {0}",
    "geometri ve WCS koordinatları: ham CAD birimi":
        "geometria e coordinate WCS: unità CAD grezze",
    "geometrik eşleştirme ölçek uyarısı: {0}":
        "avviso di scala dell'abbinamento geometrico: {0}",
    "geometrik ve belirsiz aday toplamı":
        "totale dei candidati geometrici e incerti",
    "geometrik ölçüler tutarlı bir birim aralığını desteklemiyor; otomatik seçim yapılmadı":
        "le dimensioni geometriche non sostengono un intervallo di unità coerente; nessuna scelta automatica",
    "giriş : {0}":
        "ingresso : {0}",
    "kalibrasyon_sonucu KalibrasyonSonucu olmalıdır":
        "kalibrasyon_sonucu deve essere un KalibrasyonSonucu",
    "katman adı geometri nesnesi varlığını kanıtlamaz":
        "un nome di layer non prova l'esistenza di entità geometriche",
    "kaynak aks geometrisi inceleme adayı: {0}; aks sayısına dahil değildir":
        "candidato da verificare di geometria d'asse sorgente: {0}; non incluso nel conteggio degli assi",
    "kaynak akslar: {0} LINE kaynak gözlemi | {1} benzersiz koordinat doğrultusu ({2} düşey, {3} yatay)":
        "assi sorgente: {0} osservazioni sorgente LINE | {1} direzioni di coordinata univoche ({2} verticali, {3} orizzontali)",
    "kaynak_belge yalnızca analiz bölgesi veya tek plan beyanıyla kullanılabilir":
        "kaynak_belge può essere usato solo con un'area di analisi o una dichiarazione di pianta singola",
    "kiriş adayları : {0} geometrik eşleşme | {1} belirsiz":
        "travi candidate : {0} abbinamenti geometrici | {1} incerte",
    "kiriş kanıtları: geometrik çift={0} | kaynak KZ eşleşmesi={1} | etiket belirsiz={2} | uç desteği belirsiz={3} | fiziksel kiriş doğrulandı={4}":
        "indizi di trave: coppia geometrica={0} | abbinamento KZ sorgente={1} | etichetta incerta={2} | appoggio d'estremità incerto={3} | trave fisica verificata={4}",
    "missing block or invalid scale":
        "blocco mancante o scala non valida",
    "modelspaceTypeCounts does not reconcile with entityCount":
        "modelspaceTypeCounts non concorda con entityCount",
    "motor aday sayaçları: kolon={0} | perde={1} (bağımsız motor sonuçları; tekil eleman sayısı değildir)":
        "contatori di candidati del motore: pilastro={0} | parete={1} (risultati indipendenti del motore; non è un numero univoco di elementi)",
    "not: kiris_sayisi ve guvenilir_kiris_sayisi fiziksel kiriş adedi değildir.":
        "nota: kiris_sayisi e guvenilir_kiris_sayisi non sono numeri di travi fisiche.",
    "olcek_modeli bir OlcekModeli olmalıdır":
        "olcek_modeli deve essere un OlcekModeli",
    "ortak katman bileşik kesit inceleme adayları: {0} (geometrik şekil kaydı; fiziksel perde türü doğrulanmadı)":
        "candidati da verificare di sezione composta su layer condiviso: {0} (record di forma geometrica; tipo fisico di parete non verificato)",
    "perde sınırı olarak incelenen tekil LINE kaydı: {0} (fiziksel perde sayısına dahil edilmedi; tek/çift sınır çizgileri belirsizdir)":
        "record LINE singolo verificato come contorno di parete: {0} (non incluso nel numero fisico di pareti; le linee di contorno singole/doppie sono incerte)",
    "reader protocolVersion={0!r}; required version is 1":
        "protocolVersion del lettore={0!r}; la versione richiesta è 1",
    "source modelspace/block entity type inventories are missing":
        "mancano gli inventari dei tipi di entità dello spazio modello/dei blocchi sorgente",
    "sınır sonlu değil":
        "contorno non finito",
    "sınır yok":
        "nessun contorno",
    "tekil dikey geometri: {0} aday (kesin yapı elemanı adedi değildir)":
        "geometria verticale univoca: {0} candidati (non è un numero certo di elementi portanti)",
    "yan süreç rapor üretmedi":
        "il programma ausiliario non ha prodotto alcun rapporto",
    "yeterli geometri {0} birimini destekliyor; başlıkla çelişki otomatik çözülemedi":
        "una geometria sufficiente sostiene l'unità {0}; il conflitto con l'intestazione non è stato risolto automaticamente",
    "yönetmelik profili : {0} (deneysel; Avrupa paftasıyla doğrulanmadı)":
        "profilo normativo : {0} (sperimentale; non convalidato su una tavola europea)",
    "{0} adet kolonsuz aks kesişimi tespit edildi":
        "Sono state rilevate {0} intersezioni di assi senza pilastro",
    "{0} adı {1} bağlamına işaret ediyor; otomatik geometri katmanı seçilmedi.":
        "Il nome {0} rimanda al contesto {1}; nessun layer di geometria è stato scelto automaticamente.",
    "{0} birden fazla kategoriyle eşleşiyor: {1}":
        "{0} corrisponde a più di una categoria: {1}",
    "{0} bloğunda sıfır ölçek bulundu, hayalet kolon oluşturulmadı":
        "Scala nulla trovata nel blocco {0}; non è stato creato alcun pilastro fantasma",
    "{0} bloğunda sıfır ölçek bulundu.":
        "Scala nulla trovata nel blocco {0}.",
    "{0} bloğunda {1} {2}; geometri dönüşümle doğru okunur.":
        "Blocco {0}: {1} {2}; la geometria viene letta correttamente tramite la trasformazione.",
    "{0} bloğunda çakışık geometri tespit edildi":
        "Geometria sovrapposta rilevata nel blocco {0}",
    "{0} contains invalid entity counts":
        "{0} contiene numeri di entità non validi",
    "{0} kategorisinde tanınan katman yok.":
        "Nessun layer riconosciuto nella categoria {0}.",
    "{0} katman otomatik tanınamadı.":
        "{0} layer non sono stati riconosciuti automaticamente.",
    "{0} katmanında yalnız metin/ölçülendirme nesneleri var; otomatik geometri katmanı seçilmedi.":
        "Il layer {0} contiene solo testi/quote; nessun layer di geometria è stato scelto automaticamente.",
    "{0} kiriş ucu kolon merkezine bağlanmadı":
        "{0} estremi di trave non sono stati collegati a un centro di pilastro",
    "{0} kirişle ilişkili olabilir; katman adı tek başına otomatik seçim için yeterli değil.":
        "{0} può riguardare le travi; il nome del layer da solo non basta per una scelta automatica.",
    "{0} sonlu sayı olmalıdır":
        "{0} deve essere un numero finito",
    "Çakışık dairesel kolon elendi":
        "Pilastro circolare sovrapposto rimosso",
    "Çakışık kiriş çizgisi elendi":
        "Linea di trave sovrapposta rimossa",
    "Çakışık kolon polyline'ı elendi":
        "Polilinea di pilastro sovrapposta rimossa",
    "Çizim birimi güvenilir biçimde belirlenemedi: {0}{1}. Analiz yapılmadı. DXF $INSUNITS başlığını doğrulayın veya birimi açıkça seçin (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).":
        "Non è stato possibile determinare in modo affidabile l'unità del disegno: {0}{1}. Nessuna analisi eseguita. Controllare l'intestazione DXF $INSUNITS o scegliere l'unità esplicitamente (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).",
    "Çizim içi kesit ölçüleri: kullanıcı doğrulamalı proje ölçeği; bağımsız fiziksel doğrulama ve {0} uygunluk sonucu değildir.":
        "Dimensioni di sezione interne al disegno: scala di progetto verificata dall'utente; non è una verifica fisica indipendente né un risultato di conformità {0}.",
    "Ölçek dönüşümü temsil edilebilir aralığın dışında":
        "La conversione di scala è fuori dall'intervallo rappresentabile",
    "Ölçek katsayısı analiz aralığında temsil edilebilir olmalıdır":
        "Il fattore di scala deve essere rappresentabile nell'intervallo di analisi",
    "Ölçek katsayısı analiz eşiklerinde temsil edilebilir olmalıdır":
        "Il fattore di scala deve essere rappresentabile alle soglie di analisi",
    "Ölçek katsayısı sonlu ve pozitif olmalıdır":
        "Il fattore di scala deve essere finito e positivo",
    "Ölçek çelişkisi saptanmadı; boyut bulguları koşullu ön taramadır, fiziksel eleman sınıfı veya yönetmelik uygunluğu doğrulamaz.":
        "Nessun conflitto di scala rilevato; i rilievi dimensionali sono una preselezione condizionata e non verificano né la classe fisica dell'elemento né la conformità normativa.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Preselezione: il diametro del contorno circolare verificato ({0:.1f} {1}) è inferiore al valore {2:.1f} {3} indicato da EN 1998-1:2004 5.5.1.2.2 per i pilastri sismici primari di classe di duttilità DCH. Classe fisica dell'elemento, classe di duttilità e applicabilità della clausola non sono determinabili da questa tavola; non è un rilievo di non conformità.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Preselezione: il diametro del contorno circolare verificato ({0:.1f} {1}) è inferiore al valore {2:.1f} {3} indicato da TBDY 2018 7.3.1.1 (Normativa sismica turca per gli edifici) per i pilastri ad alta duttilità. Classe fisica dell'elemento, livello di duttilità e applicabilità della clausola non sono determinabili da questa tavola; non è un rilievo di non conformità.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Preselezione: il lato corto del contorno rettangolare verificato ({0:.1f} {1}) è inferiore al valore {2:.1f} {3} indicato da EN 1998-1:2004 5.5.1.2.2 per i pilastri sismici primari di classe di duttilità DCH. Classe fisica dell'elemento, classe di duttilità e applicabilità della clausola non sono determinabili da questa tavola; non è un rilievo di non conformità.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Preselezione: il lato corto del contorno rettangolare verificato ({0:.1f} {1}) è inferiore al valore {2:.1f} {3} indicato da TBDY 2018 7.3.1.1 (Normativa sismica turca per gli edifici) per i pilastri ad alta duttilità. Classe fisica dell'elemento, livello di duttilità e applicabilità della clausola non sono determinabili da questa tavola; non è un rilievo di non conformità.",
    "Özel ölçek tek fiziksel referansa dayanıyor; bağımsız ikinci referansla tutarlılık kontrolü yok.":
        "La scala personalizzata si basa su un solo riferimento fisico; non c'è un controllo di coerenza con un secondo riferimento indipendente.",
    "çıkış : {0}":
        "uscita : {0}",
    "ölçülen oran 6.0 ±0.001: tam 6 kabul edildi (TBDY 2018 7.6.1.2 \"en az altı\")":
        "rapporto misurato 6.0 ±0.001: considerato esattamente 6 (TBDY 2018 7.6.1.2, Normativa sismica turca per gli edifici: \"almeno sei\")",
    "özel ölçek: 1 {0} = {1:.12g} ham CAD birimi | durum: {2} | referans: {3} (farklı WCS aralığı: {4}; kaynakların bağımsızlığı doğrulanmadı)":
        "scala personalizzata: 1 {0} = {1:.12g} unità CAD grezze | stato: {2} | riferimenti: {3} (luci WCS distinte: {4}; indipendenza delle fonti non verificata)",
    "İki kaynak sınır çizgisinin ortak boyuna aralığı ve genişliği doğrulanamadı.":
        "Non è stato possibile verificare l'intervallo longitudinale comune e la larghezza delle due linee di contorno sorgente.",
    "İsteğe bağlı ACadSharp yan süreci bulunamadı. Araç paketini derleyin veya PAFTA_ACADSHARP_READER ile çalıştırılabilir dosya/DLL yolunu belirtin.":
        "Il programma ausiliario opzionale ACadSharp non è stato trovato. Compilare il pacchetto degli strumenti o indicare il percorso dell'eseguibile/DLL con PAFTA_ACADSHARP_READER.",
    "İç içe INSERT geometrisi perde analizine katılmadı":
        "La geometria INSERT annidata non è stata inclusa nell'analisi delle pareti",
    "İç içe INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; geometri dışlandı.":
        "Non è stato possibile calcolare la relazione dell'INSERT annidato con l'area di analisi; la geometria è stata esclusa.",
    "… {0} ek okuyucu bildirimi":
        "… altri {0} avvisi del lettore",
    "kolon katmanlarında yalnız dört ayrı çizgiden oluşan {0} dikdörtgen var (polyline, daire veya tarama yok); kısa kenar medyanı {1:g} çizim birimi: mm ise {2:g} cm, cm ise {3:g} cm, m ise {4:g} cm. Çizgi dikdörtgenleri birimi tek başına belirlemez; kolonlar sembol olarak çizilmiş de olabilir":
        "i layer dei pilastri contengono solo {0} rettangoli fatti di quattro linee separate (nessuna polilinea, cerchio o campitura); mediana del lato corto {1:g} unità di disegno: {2:g} cm se mm, {3:g} cm se cm, {4:g} cm se m. I rettangoli di linee da soli non determinano l'unità; i pilastri potrebbero anche essere disegnati come simboli",
    " (hepsi aynı ölçüde)":
        " (tutti della stessa dimensione)",
    "Aynı katmandaki dikdörtgen kolonların kısa kenar medyanının dörtte birinden küçük {0} daire kolon sayılmadı (işaret noktası veya donatı çizimi gibi); kaynak nesneler korundu.":
        "{0} cerchi più piccoli di un quarto della mediana del lato corto dei pilastri rettangolari sullo stesso layer non sono stati contati come pilastri (disegnati come punti di riferimento o barre); gli oggetti sorgente sono stati mantenuti.",
    " Seçili bölgede yeterli kolon etiketi yok; ölçek paftanın tamamındaki kolon etiketlerinden okundu, bölgedeki kolonlar aynı ölçeği doğruluyor.":
        " L'area scelta ha troppo poche etichette di pilastri; la scala è stata letta dalle etichette dei pilastri dell'intera tavola e i pilastri dell'area la confermano.",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; en/boy oranı {1}; yalnız geometrik aday":
        "Coppia di linee parallele aperte di uguale lunghezza sul layer delle pareti; sigla di elemento ({0}) con interasse corrispondente nella fascia; rapporto {1}; solo candidato geometrico",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; oran geometrik perde adaylığı için {1}":
        "Coppia di linee parallele aperte di uguale lunghezza sul layer delle pareti; sigla di elemento ({0}) con interasse corrispondente nella fascia; rapporto per un candidato parete geometrico {1}",
    "Perde katmanı perde etiketlerinden seçildi: {0} ({1}/{2} etiket, etiketin iki ölçüsü çizgi çiftiyle eşleşti)":
        "Layer delle pareti scelto dalle sigle delle pareti: {0} ({1}/{2} sigle; entrambe le dimensioni della sigla corrispondono a una coppia di linee)",
    "TBDY":
        "TBDY (Normativa sismica turca per gli edifici)",
    "EN 1998-1":
        "EN 1998-1 (Eurocodice 8)",
    'Birim geometriden otomatik {0} seçildi, ancak kolon yazıları başka bir ölçek gösteriyor: {1} ({2} eşleşme). Ölçüler yazılı kesitlerle uyuşmuyor olabilir; bildiğiniz bir ölçüyle doğrulayın.':
        "L'unità è stata scelta automaticamente dalla geometria come {0}, ma le etichette dei pilastri indicano un'altra scala: {1} ({2} corrispondenze). Le misure potrebbero non concordare con le sezioni scritte; verificate con una quota nota.",
    'Kolon yazıları paftada birden çok çizim ölçeği gösteriyor. Birim geometriden otomatik {0} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.':
        "Le etichette dei pilastri indicano più di una scala di disegno in questa tavola. L'unità è stata scelta automaticamente dalla geometria come {0}; le parti disegnate in un'altra scala vengono misurate in modo errato. Selezionate una sola pianta come area di analisi.",
    'Aday, bütün başlıkları kesit ya da görünüş adı olan bir çizimin içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'Il candidato si trova in un disegno i cui titoli indicano solo sezioni o prospetti; non è stato confermato come trave della pianta. La geometria sorgente non è stata rimossa.',
    'Aday, kot işaretleri yükseklikleriyle orantılı duran bir düşey görünüşün (kesit ya da cephe) içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'Il candidato si trova in una vista verticale (sezione o prospetto) le cui quote di livello sono poste ad altezze proporzionali ai loro valori; non è stato confermato come trave della pianta. La geometria sorgente non è stata rimossa.',
    '{0} nesnenin uzunluğu sıfır ya da sonlu olmayan ekstrüzyon vektörü (0, 0, 1) kabul edildi; kaynak dosya değiştirilmedi':
        'Il vettore di estrusione di lunghezza nulla o non finito di {0} entità è stato assunto pari a (0, 0, 1); il file sorgente non è stato modificato',
    'Görünmez işaretli {0} nesne analiz dışında bırakıldı ve hiçbir eleman sayımına katılmadı':
        "{0} oggetti contrassegnati come invisibili sono stati esclusi dall'analisi e non rientrano in alcun conteggio di elementi",
    'Blok kırpma (XCLIP) sınırının tamamen dışında kalan kolon geometrisi çizimde görünmez; sayılmadı.':
        'La geometria del pilastro interamente esterna al contorno di ritaglio del blocco (XCLIP) non è visibile nel disegno; non è stata conteggiata.',
    'Kolon geometrisi blok kırpma (XCLIP) sınırını kesiyor; görünen kısmı belirsiz olduğundan kolon olarak sayılmadı.':
        'La geometria del pilastro interseca il contorno di ritaglio del blocco (XCLIP); la parte visibile è incerta, quindi non è stata conteggiata come pilastro.',
    'Blok kırpma (XCLIP) sınırı güvenilir biçimde çözülemedi; bu bloktaki geometri için kesin kolon sonucu üretilmedi.':
        'Il contorno di ritaglio del blocco (XCLIP) non è stato risolto in modo affidabile; per la geometria di questo blocco non è stato prodotto alcun risultato certo di pilastro.',
    "Hükmün kaynağı ve sayısı birincil metinden doğrulanmadı; kontrol etkin değil.":
        "La fonte e il valore della clausola non sono stati verificati su un testo primario; la verifica non è attiva.",
    "Profil, deprem tasarım hükümlerinin bu ülkede uygulanmadığını belirtiyor.":
        "Il profilo indica che le regole di progettazione sismica non si applicano in questo paese.",
    "Hüküm {0} için; eleman sınıfı {1}.":
        "La clausola riguarda {0}; la classe dell'elemento è {1}.",
    "Hüküm bu geometri türü için değil ({0}).":
        "La clausola non riguarda questo tipo di geometria ({0}).",
    "Hüküm {0} = {1} için; verilen değer {2}.":
        "La clausola si applica per {0} = {1}; il valore dato è {2}.",
    "Eksik girdi: {0}.":
        "Dato mancante: {0}.",
    "Plan kesitindeki ölçünün eşikle karşılaştırılmasıdır; yönetmelik uygunluk kararı değildir.":
        "Confronto della dimensione della sezione in pianta con la soglia; non è una decisione di conformità normativa.",
    "Geometrik ön taramadır: SCA yönetmelik uygunluk kararı vermez, statik hesap yapmaz.":
        "Pre-verifica geometrica: SCA non decide la conformità normativa e non esegue calcoli strutturali.",
    "Düşey elemanlar {0} ayrık çizim kümesinde toplanıyor (eleman adetleri: {1}). Sayım bütün kümeleri kapsar; tek bir kat planı bekleniyorsa bölge seçerek yeniden analiz edin.":
        "Gli elementi verticali formano {0} gruppi di disegno separati (numero di elementi: {1}). Il conteggio comprende tutti i gruppi; se è attesa una sola pianta, selezionare una regione e ripetere l'analisi.",
    "Küme {0} ile küme {1} aynı eleman düzenini farklı ölçekte gösteriyor (ölçek oranı {2}): bir plan ile büyütülmüş ya da küçültülmüş kopyası olabilir. Eleman silinmedi; iki küme de sayıma dahildir.":
        "Il gruppo {0} e il gruppo {1} mostrano la stessa disposizione di elementi a scale diverse (rapporto di scala {2}): forse una pianta e la sua copia ingrandita o ridotta. Nessun elemento è stato rimosso; entrambi i gruppi sono conteggiati.",
    "Aynı eleman düzeni {0} kümede aynı ölçekte tekrarlanıyor (kümeler: {1}; küme başına {2} eleman). Ayrı çizilmiş kat planları, aynı planın kopyaları ya da tek yapının eş blokları olabilir. Eleman silinmedi; bütün kümeler sayıma dahildir.":
        "La stessa disposizione di elementi si ripete alla stessa scala in {0} gruppi (gruppi: {1}; {2} elementi ciascuno). Possono essere piante disegnate separatamente, copie della stessa pianta o blocchi uguali di un unico edificio. Nessun elemento è stato rimosso; tutti i gruppi sono conteggiati.",
    "{0} düşey elemanı öbürlerinden ayıran boşluk ayrım eşiğinin tam üstünde (boşluk {1}, eşik {2} çizim birimi): sayısal hata payı içinde karar verilemedi. Elemanlar aynı kümede bırakıldı.":
        "Il vuoto che separa {0} elementi verticali dagli altri è esattamente sulla soglia di separazione (vuoto {1}, soglia {2} unità di disegno): non è stato possibile decidere entro l'errore di arrotondamento. Gli elementi sono rimasti nello stesso gruppo.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitin kenar oranıyla ({3}) uyuşmuyor. Etiket ile eleman ilişkisi yakınlığa dayanır; geometri değiştirilmedi.":
        "L'etichetta di sezione \"{0}\" ({1}/{2}) non concorda con il rapporto dei lati della sezione disegnata ({3}). L'etichetta è associata all'elemento per vicinanza; la geometria non è stata modificata.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitle ({3}/{4} çizim birimi) aynı oranda ama farklı büyüklükte: kesit, çizimin uyumlu etiketlerine göre {5} kat çizilmiş. Büyütülmüş ya da küçültülmüş bir detay olabilir; etiket ile eleman ilişkisi yakınlığa dayanır, geometri değiştirilmedi.":
        "L'etichetta di sezione \"{0}\" ({1}/{2}) ha le stesse proporzioni della sezione disegnata ({3}/{4} unità di disegno) ma un'altra dimensione: la sezione è disegnata {5} volte la dimensione implicata dalle etichette concordi del disegno. Può essere un dettaglio ingrandito o ridotto; la relazione tra etichetta ed elemento si basa sulla vicinanza, la geometria non è stata modificata.",
    " Çizimde blok içine yazılmış {0} kesit etiketi var; etiketten ölçek önerisi blok içindeki yazıları kullanmaz (desteklenmiyor), bu yüzden etiketlerden ölçek önerilemedi.":
        " Il disegno contiene {0} etichette di sezione scritte dentro blocchi; il suggerimento di scala dalle etichette non usa i testi dentro i blocchi (non supportato), quindi non è stato possibile suggerire una scala dalle etichette.",
    "{0} kesit etiketi yanındaki elemanın kesitiyle uyuşmuyor, ancak bu kodların ({1}) tespit edilen elemanlara ait olduğu gösterilemedi: etiketlerin ait olduğu elemanlar tespit edilmemiş olabilir. Hiçbir eleman adlandırılmadı.":
        "{0} etichette di sezione non concordano con la sezione dell'elemento vicino, ma non è stato possibile mostrare che questi codici ({1}) appartengano a elementi rilevati: gli elementi che descrivono potrebbero non essere stati rilevati. Nessun elemento è stato indicato.",
    "{0} kesit etiketi çizilen ölçülerden ortak bir çarpanla ayrılıyor (etiket cm / çizim birimi = {1}; seçili birime göre beklenen {2}). Birim ya da ölçek seçimi ya da etiketler hatalı olabilir.":
        "{0} etichette di sezione differiscono dalle dimensioni disegnate per un fattore comune (cm di etichetta per unità di disegno = {1}; atteso {2} per l'unità selezionata). La scelta dell'unità o della scala, oppure le etichette, possono essere errate.",
    "Aynı düşey eleman konturu birden çok kez çizilmiş: konturlar çizim toleransı içinde çakışıyor. Eleman silinmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Lo stesso contorno di elemento verticale è disegnato più volte: i contorni coincidono entro la tolleranza di disegno. Nessun elemento è stato rimosso; ogni contorno resta un candidato distinto nel conteggio.",
    "Düşey eleman konturları planda üst üste biniyor (kaydırılmış ya da döndürülmüş aynı kontur, iç içe ya da kısmen örtüşen konturlar). Eleman silinmedi ya da birleştirilmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Contorni di elementi verticali si sovrappongono in pianta (lo stesso contorno spostato o ruotato, un contorno dentro un altro o contorni che si sovrappongono in parte). Nessun elemento è stato rimosso o unito; ogni contorno resta un candidato distinto nel conteggio.",
    "{0} düşey eleman adayının {1} tanesi {2} grupta üst üste biniyor. Adaylar en az {3}, en çok {0} ayrı elemanı gösterir; sayım satırları aday sayısını verir.":
        "{1} dei {0} candidati di elementi verticali si sovrappongono in {2} gruppi. I candidati rappresentano almeno {3} e al massimo {0} elementi distinti; le righe di conteggio riportano il numero di candidati.",
    "{0} düşey eleman çiftinin planda örtüşüp örtüşmediği karara bağlanamadı (konturu doğrulanmayan eleman: {1}; tolerans elemandan büyük: {2}; derinlik belirlenemedi: {3}). Bu çiftler sayım aralığına katılmadı.":
        "Per {0} coppie di elementi verticali non è stato possibile stabilire se si sovrappongono in pianta (elemento senza contorno verificato: {1}; tolleranza maggiore dell'elemento: {2}; profondità non determinata: {3}). Queste coppie non rientrano nell'intervallo di conteggio.",
    'Kolon katmanında ({0}) perde oranında {1} açık çizgi çifti bulundu; etiket okunmadan, yalnız geometriyle perde adayı sayıldı':
        'Sul layer dei pilastri ({0}) sono state trovate {1} coppie di linee aperte con rapporto da pareti; contate come pareti candidate per sola geometria, senza leggere etichette',
    'Kolon katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        "Due linee di faccia parallele sul layer dei pilastri: distanza pari a uno spessore di pareti, lunghezza comune con rapporto da pareti e un'estremità su un elemento verticale; senza etichetta, solo pareti candidate geometriche, tipo di struttura/conformità non verificati",
    'Kolon kalemiyle çizilmiş kiriş katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        "Due linee di faccia parallele su un layer delle travi disegnato con la penna dei pilastri: distanza pari a uno spessore di parete, lunghezza comune con rapporto da parete e un'estremità su un elemento verticale; senza etichetta, solo candidato parete geometrico, tipo strutturale/conformità normativa non verificati",
    'Kiriş katmanı {0} kolon konturlarıyla aynı kalemle (renk ve çizgi kalınlığı) çizilmiş, öbür kiriş katmanı daha ince: bu katmanda perde oranındaki {1} çizgi çifti etiket okunmadan perde adayı sayıldı, bunlardan çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        "Il layer delle travi {0} è disegnato con la penna dei contorni dei pilastri (colore e spessore di linea), l'altro layer delle travi con una più sottile: {1} coppie di linee con rapporto da parete su questo layer sono state contate come candidati pareti senza leggere etichette, e i {2} candidati travi che ne derivavano sono stati tolti dall'elenco delle travi",
    'Kolon katmanı adıyla bulunamadı; kesit ölçüsündeki kapalı konturların çoğu {0} katmanında ({1}/{2}). Bu katman kolon katmanı olarak okundu; etiket kullanılmadı.':
        'Nessun layer di pilastri trovato per nome; la maggior parte dei contorni chiusi di dimensione di sezione è sul layer {0} ({1}/{2}). Questo layer è stato letto come layer dei pilastri; nessuna etichetta usata.',
    'Kiriş katmanı adıyla bulunamadı; kolonlara dayanan çizgilerin çoğu {0} katmanında ({1}/{2}). Bu katman kiriş katmanı olarak okundu; etiket kullanılmadı.':
        'Nessun layer di travi trovato per nome; la maggior parte delle linee che terminano sui pilastri è sul layer {0} ({1}/{2}). Questo layer è stato letto come layer delle travi; nessuna etichetta usata.',
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığı ve ortak boyu perde oranında; kiriş de perde de olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Due linee di faccia parallele appoggiate a un pilastro: la distanza è uno spessore di parete e la lunghezza comune è nel rapporto di una parete; può essere una trave o un setto. Nessuna prova li distingue (etichetta di trave, tipo di linea tratteggiato o penna diversa dai pilastri); nessun ruolo definitivo assegnato',
    '{0} kiriş adayı kesilmiş düşey eleman biçiminde (kolona dayanan, perde kalınlığında iki paralel yüz) ve kirişi düşey elemandan ayıran kanıt yok: güvenilir kiriş listesinden belirsize alındı, iki yorum da raporda':
        "{0} candidati trave hanno la forma di un elemento verticale sezionato (due facce parallele appoggiate a un pilastro, a uno spessore di parete) e nulla distingue trave da elemento verticale: spostati dall'elenco delle travi affidabili a incerto, entrambe le letture sono nel rapporto",
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığında, ortak boyu perde oranının altında; kiriş de kesilmiş kısa bir düşey eleman da olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Due linee di faccia parallele appoggiate a un pilastro: la distanza è uno spessore di parete, la lunghezza comune è sotto il rapporto di una parete; può essere una trave o un breve elemento verticale sezionato. Nessuna prova li distingue (etichetta di trave, tipo di linea tratteggiato o penna diversa dai pilastri); nessun ruolo definitivo assegnato',
    'Yerel mimari plan bağlamı: eleman, mahal adları olan ve statik plan başlığı taşımayan bir plan bölgesinde; kendi eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        "Contesto locale di pianta architettonica: l'elemento si trova in una zona di pianta con nomi di locali e senza titolo di pianta strutturale; non ha un'etichetta propria; non verificato come elemento portante",
    'Karışık çizimde {0} plan bölgesi mimari plan görünüyor (mahal adları var, statik plan başlığı yok): bu bölgelerdeki etiketsiz {1} düşey ve {2} kiriş adayı belirsiz bırakıldı, silinmedi':
        'In un disegno misto {0} zone di pianta sembrano piante architettoniche (nomi di locali, nessun titolo di pianta strutturale): {1} elementi verticali e {2} candidati trave senza etichetta lì sono rimasti incerti, non rimossi',
    '{0} düşey eleman hiçbir plan bölgesine düşmüyor; bağlamı bilinmiyor, sınıfı değiştirilmedi, kaynak çizimle inceleyin':
        '{0} elementi verticali non si trovano in nessuna zona di pianta; il loro contesto è sconosciuto, la classe è invariata; verificarli sul disegno sorgente',
    'Oy {0}/{1}; başka katmanları gösteren balonlar da var ({2}): aksları kaynak çizimle karşılaştırın.':
        'Voti {0}/{1}; alcune bolle indicano altri layer ({2}): confrontare gli assi con il disegno sorgente.',
    'Aks balonlarından çıkan çizgiler birden çok katmanı gösteriyor ({0}); hiçbiri oyların yeterli payını almadı. Aks katmanı seçilmedi, bilinmiyor.':
        'Le linee che escono dalle bolle degli assi indicano più layer ({0}); nessuno ha ottenuto una quota sufficiente dei voti. Nessun layer degli assi scelto, è sconosciuto.',
    "Aks balonları '{0}' katmanını gösteriyor, ancak çizimin bütün geometrisi bu tek katmanda; aks çizgileri kolon, perde ve kiriş çizgilerinden katman adıyla ayrılamıyor. Aks katmanı seçilmedi, bilinmiyor.":
        "Le bolle degli assi indicano il layer '{0}', ma l'intero disegno è su questo unico layer; le linee d'asse non si distinguono dalle linee di pilastri, pareti e travi tramite il nome del layer. Nessun layer degli assi selezionato; è sconosciuto.",
    'Perde katmanı bilinmiyor: rolü adından anlaşılmayan bir katmanda perde kalınlığında ve perde oranında bir geometri var ve bir taşıyıcı çizgiye ya da düşey elemana dayanıyor. Mimari duvar da aynı geometriyi verir; perde sayılmadı, insan denetimi gerekir':
        "Layer delle pareti sconosciuto: su un layer il cui nome non indica un ruolo c'è una geometria con spessore e rapporto di parete appoggiata a una linea portante o a un elemento verticale. Un muro architettonico dà la stessa geometria; non conteggiata come parete, serve un controllo umano",
    'Perde katmanı adıyla bulunamadı; {0} katmanında perde geometrisinde {1} çizgi çifti var. Mimari duvardan ayrılamadığı için perde sayılmadı, belirsiz aday olarak listelendi':
        'Nessun layer delle pareti trovato per nome; il layer {0} contiene {1} coppie di linee con geometria di parete. Non distinguibili da muri architettonici, non sono state conteggiate come pareti e sono elencate come candidati indecisi',
    "Paftada kalıp planı başlığı yok, ancak {0} kiriş etiketi etikette yazan genişlikteki paralel çizgi çiftlerinin arasında duruyor; pafta detaylarla birlikte bir kalıp planı içeriyor olarak değerlendirildi.":
        "La tavola non ha un titolo di pianta di carpenteria, ma {0} etichette di trave si trovano tra coppie di linee parallele distanti quanto la larghezza indicata; la tavola è stata considerata come contenente una pianta di carpenteria insieme a dettagli.",
    "Kiriş katmanı adıyla bulunamadı; {0} katmanında kolonlara dayanan kiriş yüzü çiftleri var ve {1}/{2} kiriş etiketi bu katmandaki, etikette yazan genişlikteki çizgi çiftlerinin arasında duruyor. İki bağımsız gözlem aynı katmanı gösterdiği için bu katman kiriş katmanı olarak okundu.":
        "Nessun layer delle travi trovato dal nome; il layer {0} contiene coppie di facce di trave che terminano sui pilastri, e {1}/{2} etichette di trave si trovano tra coppie di linee di questo layer distanti quanto la larghezza indicata. Due osservazioni indipendenti indicano lo stesso layer, che è stato letto come layer delle travi.",
    "Kolon-kiriş ağı dışında: kiriş ekseni ne bir düşey elemana ne de ona bağlı bir kirişe ulaşıyor; kesit, donatı veya birleşim detayı çizgisi olabilir. Silinmedi, plan kirişi olarak doğrulanmadı":
        "Fuori dalla rete pilastri-travi: l'asse della trave non raggiunge né un elemento verticale né una trave collegata a esso; può essere una linea di sezione, armatura o dettaglio di nodo. Non rimosso, non verificato come trave di pianta",
    "{0} kiriş adayı kolon-kiriş ağının dışında (kiriş ekseni bir düşey elemana ya da ona bağlı bir kirişe ulaşmıyor); bunların {1} tanesi güvenilir sayılmıyordu, artık belirsiz. Kesit ve detay çizgisi olabilirler; silinmedi.":
        "{0} candidati trave sono fuori dalla rete pilastri-travi (l'asse non raggiunge alcun elemento verticale né trave collegata); {1} erano contati come affidabili e ora sono incerti. Possono essere linee di sezione e di dettaglio; non rimossi.",
    "Kolon-kiriş ağında, iki ucu da bir düşey elemana veya güvenilir bir ağ kirişine dayanan çift yüzlü aday; detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "Nella rete pilastri-travi, un candidato a due facce con entrambe le estremità appoggiate su un elemento verticale o su una trave affidabile della rete; l'euristica del contesto di dettaglio è stata pesata contro questa evidenza e il candidato è stato accettato come trave geometrica",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; iki ucu da kolona veya güvenilir bir kirişe dayandığı için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} candidati trave a due facce erano rimasti incerti per un'euristica di contesto di dettaglio; poiché entrambe le estremità appoggiano su un pilastro o una trave affidabile, sono stati accettati come travi geometriche (il motivo precedente resta nel record).",
    "Kolon-kiriş ağında, her ucu bir düşey elemana, güvenilir bir ağ kirişine veya aynı koşulu sağlayan başka bir çift yüzlü adaya birleşimle dayanan aday; adayların oluşturduğu grup birbirinden ayrı iki mesnet noktasına oturuyor (kolonsuz köşede birbirine dayanan kirişler). Detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "Nella rete pilastri-travi, un candidato in cui ogni estremità appoggia, con un nodo, su un elemento verticale, su una trave affidabile della rete o su un altro candidato a due facce che soddisfa la stessa condizione; il gruppo formato dai candidati poggia su due punti di appoggio distinti (travi che si sostengono a vicenda in un angolo senza pilastro). L'euristica del contesto di dettaglio è stata pesata contro questa evidenza e il candidato è stato accettato come trave geometrica",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; kolonsuz köşede birbirine dayandıkları ve grupları birbirinden ayrı iki mesnet noktasına (kolon veya güvenilir kiriş) oturduğu için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} candidati trave a due facce erano rimasti incerti per un'euristica di contesto di dettaglio; poiché si sostengono a vicenda in un angolo senza pilastro e il loro gruppo poggia su due punti di appoggio distinti (pilastro o trave affidabile), sono stati accettati come travi geometriche (il motivo precedente resta nel record).",
    "Kolon katmanı dışında, kolon boyutunda ve bir kiriş çiftinin bittiği {0} daire yuvarlak kolon adayı olarak okundu (katman: {1}). Katman adı ve etiket kullanılmadı.":
        "{0} cerchi di dimensione da pilastro fuori dal layer dei pilastri, in cui termina una coppia di facce di trave, sono stati letti come candidati pilastri circolari (layer: {1}). Nomi dei layer ed etichette non usati.",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): perde oranını ({1}) sağlayan kollar kesit alanının yarısından fazlasını oluşturuyor; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Contorno misurato per bracci perpendicolari nel proprio riferimento ({0} bracci): i bracci che soddisfano il rapporto di parete ({1}) coprono più della metà della sezione; solo parete candidata geometrica, tipo strutturale/conformità non verificati",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): hiçbir kol ve konturun kendi boyutları uzun kesit oranına ulaşmıyor; kolon adayıdır, yapı türü doğrulanmadı":
        "Contorno misurato per bracci perpendicolari nel proprio riferimento ({0} bracci): né un braccio né l'ingombro del contorno raggiunge il rapporto di una sezione allungata; pilastro candidato, tipo strutturale non verificato",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol), ancak bir kolun kalınlığı ölçülen çizim kaymasından küçük; sınıf verilmedi":
        "Contorno misurato per bracci perpendicolari nel proprio riferimento ({0} bracci), ma un braccio è più sottile dello scostamento di disegno misurato; nessuna classe assegnata",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): uzun ya da perde oranına ulaşabilen kol var, ancak perde oranını kesin sağlayan kollar kesitin yarısını oluşturmuyor; kolon/perde türü için ek kanıt gerekli":
        "Contorno misurato per bracci perpendicolari nel proprio riferimento ({0} bracci): un braccio può raggiungere il rapporto di sezione allungata o di parete, ma i bracci che soddisfano con certezza il rapporto di parete non coprono metà della sezione; servono ulteriori indizi per il tipo pilastro/parete",
    "Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamaz. Birim geometriden otomatik {1} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.":
        "Un titolo di disegno della tavola indica più di una scala di disegno ({0}); una sola scala non può essere applicata a tutta la tavola. L'unità {1} è stata scelta automaticamente dalla geometria; le misure delle parti disegnate in un'altra scala vengono lette in modo errato. Selezionare un'unica pianta come area di analisi.",
    " Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamayacağı için kolon etiketlerinden ölçek önerilmedi.":
        " Un titolo di disegno del foglio indica più di una scala di disegno ({0}); una sola scala non può valere per tutto il foglio, quindi non è stata proposta alcuna scala dalle etichette dei pilastri.",
    'Bir veya daha fazla analiz adımı beklenmeyen bir hata nedeniyle atlandı; bu adımlara bağlı uyarılar ve sınıflandırmalar eksik olabilir. Sonuçları elle doğrulayın.':
        "Uno o più passaggi dell'analisi sono stati saltati per un errore imprevisto; possono mancare avvisi e classificazioni che dipendono da questi passaggi. Verificare i risultati manualmente.",
}
