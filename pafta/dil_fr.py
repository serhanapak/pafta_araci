"""Engine messages, Turkish source text -> fr.

Translated from the technical-English catalogue (pafta/dil_en.py); terms follow
docs/terim_sozlugu.md. Codes and field names stay untranslated. Not yet reviewed
by a native-speaking engineer.
"""

FR = {
    ' Kolon etiketleri bir ölçek gösteriyor, ancak bu önerinin güvenlik denetimlerinden biri çalıştırılamadı; doğrulanmamış ölçek önerilmedi.':
        " Les étiquettes de poteaux indiquent une échelle, mais l'un des contrôles de sécurité de cette proposition n'a pas pu s'exécuter ; aucune échelle non vérifiée n'a été proposée.",
    'Aks katmanı adıyla bulunamadı; etiketli aks balonlarından çıkan çizgiler {0} katmanını gösteriyor ({1} balon). Bu katman aks katmanı olarak okundu.':
        "Aucun calque d'axes trouvé par son nom ; les lignes partant des bulles d'axe étiquetées désignent le calque {0} ({1} bulles). Ce calque a été lu comme calque des axes.",
    'Analiz edilen çizimde mahal adları ({0}) ile yapısal eleman etiketleri birlikte bulunuyor: mimari ve statik çizim üst üste olabilir. Eleman sınıfları değiştirilmedi; adayları kaynak çizimle karşılaştırın.':
        "Le dessin analysé contient des noms de pièces ({0}) et des étiquettes d'éléments porteurs : un dessin d'architecture et un dessin de structure peuvent se superposer. Les classes des éléments n'ont pas été modifiées ; comparez les candidats au dessin source.",
    'Mimari plan bağlamı: çizimde mahal adları var, statik plan başlığı ve kaynak eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        "Contexte de plan d'architecture : le dessin comporte des noms de pièces, aucun titre de plan de structure et aucune étiquette d'élément de la source ; non confirmé comme élément porteur",
    'Analiz edilen çizim mimari plan görünüyor (mahal adları: {0}; statik plan başlığı ve eleman etiketi yok). Bulunan {1} düşey ve {2} kiriş geometrisi belirsiz aday olarak bırakıldı; taşıyıcı eleman sayılmadı. Statik kalıp planını analiz bölgesi olarak seçin.':
        "Le dessin analysé ressemble à un plan d'architecture (noms de pièces : {0} ; aucun titre de plan de structure ni étiquette d'élément). Les {1} géométries verticales et {2} géométries de poutre trouvées restent des candidats incertains ; aucune n'a été comptée comme élément porteur. Sélectionnez le plan de coffrage comme zone d'analyse.",
    'Perde etiketleri kolon katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı':
        'Les étiquettes de voile désignent des paires de lignes sur le calque des poteaux ({0}) : {1} paires étiquetées comptées comme voiles candidats',
    'Perde etiketleri kiriş katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı, bu çiftlerden çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        'Les étiquettes de voile désignent des paires de lignes du calque des poutres ({0}) : {1} paires étiquetées ont été comptées comme voiles candidats ; les {2} poutres candidates issues de ces paires ont été retirées de la liste des poutres',
    'Perde etiketi {0}: iki ölçüsü kiriş katmanındaki bir çizgi çiftiyle eşleşti; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Étiquette de voile {0} : ses deux dimensions correspondent à une paire de lignes du calque des poutres ; voile candidat géométrique uniquement, type structurel/conformité réglementaire non vérifiés',
    " Aynı aks etiketi kaynak çizimde {0} ayrı kapalı çevrimde tekrar ediyor.":
        " La même étiquette d'axe se répète dans {0} boucles fermées distinctes du dessin source.",
    " Ayrıca paftanın başlıkları bunun bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'); SCA kat kalıp planlarını analiz eder.":
        " Les titres de la planche indiquent aussi une planche de détail/tableau/implantation plutôt qu'un plan de coffrage d'étage (p. ex. '{0}') ; SCA analyse les plans de coffrage d'étage.",
    " Kolon etiketleri ölçeği gösteriyor: {0}, kolon katmanı '{1}' ({2} kolon, ör. {3}). Onaylarsanız bu ölçek kalibrasyon olarak kullanılır.":
        " Les étiquettes de poteaux indiquent une échelle : {0}, calque des poteaux '{1}' ({2} poteaux, p. ex. {3}). Si vous confirmez, cette échelle sert d'étalonnage.",
    " Yaklaşık bbox kısa kenarı: {0:.1f} {1}.":
        " Petit côté approximatif du rectangle englobant : {0:.1f} {1}.",
    " Ölçülen geometri '{0}' birimini gösteriyor; çizimi tanıyorsanız bu birimi seçebilirsiniz.":
        " La géométrie mesurée indique l'unité '{0}' ; si vous connaissez le dessin, vous pouvez choisir cette unité.",
    "(sssetfirst nil {0})":
        "(sssetfirst nil {0})",
    ". Güvenli analiz için kullanıcı birimi açıkça seçmeli.":
        ". Pour une analyse sûre, l'utilisateur doit choisir l'unité explicitement.",
    "0–360° dışı dönüş açısı":
        "insertions avec un angle de rotation hors de 0–360°",
    "1/{0} (çizim birimi {1})":
        "1/{0} (unité du dessin {1})",
    "3 köşeden az polyline analiz dışında bırakıldı ({0} köşe)":
        "polyligne de moins de 3 sommets exclue de l'analyse ({0} sommets)",
    "3D POLYLINE kiriş sınırı bu analizde güvenle ölçülmedi; kaynak geometri korundu.":
        "Un contour de poutre POLYLINE 3D n'a pas été mesuré de façon fiable dans cette analyse ; la géométrie source a été conservée.",
    "4 veya altında (EN 1998-1:2004 5.1.2)":
        "au plus 4 (EN 1998-1:2004 5.1.2)",
    "4'ten büyük (EN 1998-1:2004 5.1.2)":
        "supérieur à 4 (EN 1998-1:2004 5.1.2)",
    "6'nın altında":
        "inférieur à 6",
    "ACadSharp DWG dönüştürmesi güvenli biçimde tamamlanmadı (exit={0}).":
        "La conversion DWG par ACadSharp ne s'est pas terminée de façon sûre (exit={0}).",
    "ACadSharp DXF çıktısı ezdxf tarafından okunamadı: {0}":
        "ezdxf n'a pas pu lire la sortie DXF d'ACadSharp : {0}",
    "ACadSharp birim başlığı tutarsız: DWG INSUNITS={0}, üretilen DXF INSUNITS={1}; analiz yapılmadı.":
        "En-tête d'unité ACadSharp incohérent : DWG INSUNITS={0}, DXF produit INSUNITS={1} ; aucune analyse n'a été lancée.",
    "ACadSharp dönüşüm raporu başarılı olsa da geçerli çıktı dosyası yok":
        "Le rapport de conversion ACadSharp indique un succès mais aucun fichier de sortie valide n'existe",
    "ACadSharp dönüşümünde modelspace geometrik nesne türü sayısı azaldı veya blok geometrik envanteri azaldı; çıktı analiz için reddedildi. Modelspace/blok tür-adet eşleşmesi tam geometrik eşdeğerlik kanıtlamaz. ":
        "Lors de la conversion ACadSharp, le nombre d'un type d'entité géométrique de l'espace objet ou l'inventaire géométrique des blocs a diminué ; la sortie a été refusée pour l'analyse. Des nombres de types égaux ne prouvent pas une équivalence géométrique complète. ",
    "ACadSharp yan süreci DLL olarak bulundu ancak .NET 10 runtime bulunamadı":
        "Le programme auxiliaire ACadSharp a été trouvé sous forme de DLL, mais l'environnement .NET 10 est introuvable",
    "ACadSharp yan süreci eski veya tutarsız envanter protokolü üretti; tür bazlı kaynak/çıktı karşılaştırması yapılamadığı için dönüşüm reddedildi: ":
        "Le programme auxiliaire ACadSharp a produit un protocole d'inventaire périmé ou incohérent ; la comparaison source/sortie par type était impossible, la conversion a donc été refusée : ",
    "ACadSharp yan süreci çalıştırılabilir değil: {0}":
        "Le programme auxiliaire ACadSharp n'est pas exécutable : {0}",
    "ACadSharp yan süreci çalıştırılamadı: {0}":
        "Le programme auxiliaire ACadSharp n'a pas pu être lancé : {0}",
    "ACadSharp yan süreç sonucu okunamadı: {0}":
        "Le résultat du programme auxiliaire ACadSharp n'a pas pu être lu : {0}",
    "ACadSharp {0} türünde {1} bildirim üretti; örnek: {2}":
        "ACadSharp a émis {1} avis de type {0} ; exemple : {2}",
    "Aday aralığı, aynı analiz katmanında benzer uzunluk/örtüşme taşıyan çoklu paralel kaynak çizgiler arasında tekrarlanıyor. Bu çizim dokusu ana kirişten çok tekrarlı dar geometriyi destekliyor; tek başına nervür veya fiziksel eleman doğrulaması değildir.":
        "L'espacement du candidat se répète entre plusieurs lignes source parallèles de longueur/recouvrement semblables sur le même calque d'analyse. Cette texture de dessin évoque une géométrie étroite répétitive plutôt qu'une poutre principale ; à elle seule, elle ne vérifie ni une nervure ni un élément physique.",
    "Aday kaynak topolojisiyle aks-balonu sembolü olarak ayrıldı; KZ kiriş etiketi eşleştirmesi uygulanmadı.":
        "Le candidat a été séparé comme symbole de bulle d'axe d'après sa topologie source ; l'association aux étiquettes de poutres KZ n'a pas été appliquée.",
    "Aday sınırlarından biri üç kenarlı HATCH yoluyla çakışıyor/aynı köşeyi paylaşıyor (çevrimin kapalı olup olmadığı ayrıca kaydedildi) ve aynı yerel bölgede birden çok çaplı donatı notu bulunuyor. Bu birleşik kaynak kanıtı ana plan kirişi kararını desteklemiyor; detayın kesin mühendislik alt türü belirsizdir.":
        "Un contour du candidat coïncide avec un chemin HATCH à trois côtés ou partage son sommet (le caractère fermé de la boucle a été noté à part), et plusieurs notes d'armatures avec diamètre se trouvent dans la même zone. Cet ensemble d'indices ne soutient pas une poutre principale du plan ; le sous-type technique exact du détail est incertain.",
    "Aday sınırına düzenli aralıklı, yaklaşık dik riser çizgileri bağlanıyor ve yakın kaynak metin/ölçü merdiven bağlamını destekliyor. Geometri merdivenle ilişkili inceleme adayıdır; taşıyıcı işlevi ve normal kat kirişi olduğu doğrulanmadı.":
        "Des lignes de contremarches régulièrement espacées et à peu près perpendiculaires rejoignent le contour du candidat, et des textes/cotes source proches indiquent un contexte d'escalier. La géométrie est un candidat à vérifier lié à l'escalier ; sa fonction porteuse et le fait qu'il s'agisse d'une poutre d'étage ordinaire n'ont pas été vérifiés.",
    "Aday çizgisine paralel ikinci kaynak çizgi yüksek örtüşmeyle devam ediyor; iki çizgi de aynı yönde dönen, birbirine paralel ve aralık boyunca uzayan köşe kollarına bağlanıyor. Bu çoklu çevre konturu kanıtıdır; çizgilerin mimari işlevi veya taşıyıcı kiriş olup olmadığı tek başına belirlenemez.":
        "Une deuxième ligne source parallèle suit la ligne candidate avec un fort recouvrement ; les deux lignes rejoignent des retours d'angle tournés dans le même sens, parallèles entre eux et s'étendant le long de la portée. C'est l'indice d'un contour multiple ; on ne peut pas en déduire seul s'il s'agit de lignes architecturales ou d'une poutre porteuse.",
    "Adayın kaynak çift geometrisi veya kaynak handle'ları doğrulanamadı; kaynak KZ ilişkisi kurulmadı.":
        "La paire de lignes source ou les handles source du candidat n'ont pas pu être vérifiés ; aucune relation avec une étiquette KZ source n'a été établie.",
    "Aks balonu bloğundaki halka/radyal çizgiler anotasyon geometrisi olarak ayrıldı; aks çizgisi sayılmadı.":
        "Les anneaux/lignes radiales du bloc de bulle d'axe ont été séparés comme géométrie d'annotation ; ils n'ont pas été comptés comme axes.",
    "Aks etiketi kiriş etiketi olarak kullanılmadı.":
        "L'étiquette d'axe n'a pas été utilisée comme étiquette de poutre.",
    "Aks içerebilecek INSERT bloğu bulunamadı.":
        "Aucun bloc INSERT pouvant contenir des axes n'a été trouvé.",
    "Aks içerebilecek INSERT geçersiz veya sıfıra yakın ölçek nedeniyle okunmadı.":
        "Un INSERT pouvant contenir des axes n'a pas été lu à cause d'une échelle non valide ou presque nulle.",
    "Aks için seçilen kaynak katmanı kolon, kiriş veya perde analizinde de kullanılıyor; bu katmandaki çizgi grupları kaynak aks sayılmadı.":
        "Le calque source choisi pour les axes sert aussi à l'analyse des poteaux, poutres ou voiles ; les groupes de lignes de ce calque n'ont pas été comptés comme axes source.",
    "Aks referansları hazırlanırken analiz iptal edildi":
        "Analyse annulée pendant la préparation des références d'axes",
    "Aks üretimi için kolon merkezi bulunamadı":
        "Aucun centre de poteau trouvé pour générer les axes",
    "Analiz birimi kullanıcı tarafından seçildi; geometrik aday {0}, DXF başlık birimi {1}. Bu kanıtlar fiziksel birimi bağımsız doğrulamaz.":
        "L'unité d'analyse a été choisie par l'utilisateur ; candidat géométrique {0}, unité de l'en-tête DXF {1}. Cet indice ne vérifie pas l'unité physique de façon indépendante.",
    "Analiz birimi kullanıcı tarafından seçildi; sıfır olmayan DXF birim başlığı desteklenmediği için başlıkla fiziksel uyum doğrulanamadı.":
        "L'unité d'analyse a été choisie par l'utilisateur ; l'en-tête d'unité DXF non nul n'étant pas pris en charge, la concordance physique avec l'en-tête n'a pas pu être vérifiée.",
    "Analiz bölgesi dört sonlu koordinat içermeli":
        "La zone d'analyse doit contenir quatre coordonnées finies",
    "Analiz bölgesinde minimum koordinatlar maksimumlardan küçük olmalı":
        "Dans la zone d'analyse, les coordonnées minimales doivent être inférieures aux coordonnées maximales",
    "Structural CAD Analyzer yalnızca statik kalıp planlarının geometrik kontrolü için geliştirilmiştir. Lütfen mimari projeleri, donatı açılımlarını veya uygulama detaylarını yüklemeyiniz.":
        "Structural CAD Analyzer est conçu uniquement pour le contrôle géométrique des plans de coffrage de structure. Veuillez ne pas charger de plans d'architecture, de plans de ferraillage ou de détails d'exécution.",
    "Statik kalıp planı bölgesini analiz bölgesi olarak seçin":
        "Choisissez la zone du plan de coffrage comme zone d'analyse",
    "Analiz kapsamı doğrulanmadı: bölge seçilmedi ve dosyanın tek bir kat planı olduğu beyan edilmedi. Karma paftada (plan, kesit, detay, mimari çizim) eleman bağlamı bilinmediğinden fiziksel ölçüler ve {0} ön taraması üretilmedi. Bir analiz bölgesi seçin veya dosya tek plansa kapsam_onayli=True / CLI --tek-plan kullanın.":
        "Portée de l'analyse non vérifiée : aucune zone n'a été choisie et le fichier n'a pas été déclaré comme plan d'étage unique. Dans une planche mixte (plan, coupe, détail, dessin d'architecture), le contexte des éléments est inconnu ; aucune dimension physique ni présélection {0} n'a donc été produite. Choisissez une zone d'analyse ou, pour un plan unique, utilisez kapsam_onayli=True / CLI --tek-plan.",
    "Analiz kullanıcı tarafından iptal edildi":
        "Analyse annulée par l'utilisateur",
    'Analiz çıktısı için ayrı bir yol belirtin; kaynak DXF/DWG hiçbir zaman değiştirilmez.':
        "Indiquez un chemin de sortie distinct pour l'analyse ; le DXF/DWG source n'est jamais modifié.",
    'Çıktı kaynak dosyanın kendisi; kaynak çizim hiçbir zaman değiştirilmez. Farklı bir çıktı yolu verin.':
        "La sortie est le fichier source lui-même ; le dessin source n'est jamais modifié. Indiquez un autre chemin de sortie.",
    "Analiz ölçeği kullanıcı tarafından verilen fiziksel referanslardan kuruldu; bu, çizimin mühendislik doğrulaması değildir.":
        "L'échelle d'analyse a été fixée à partir de références physiques fournies par l'utilisateur ; ce n'est pas une vérification technique du dessin.",
    "Ayar birimi ile ölçek modelinin fiziksel birimi aynı olmalıdır":
        "L'unité des réglages et l'unité physique du modèle d'échelle doivent être identiques",
    "Aynı doğrultu/koordinattaki çizgiler arasında geometrik devamlılık kanıtı yok; parçalar bir aks olarak birleştirilmedi.":
        "Aucun indice géométrique de continuité entre des lignes de même direction/coordonnée ; les segments n'ont pas été fusionnés en un axe.",
    "Aynı eleman kodu için kaynak detay başlıkları çelişkili":
        "Les titres de détail source pour le même code d'élément se contredisent",
    "Aynı etiketli iki kapalı, kompakt çokgen balon seçili plan bölgesinin karşılıklı kenarlarında hizalanıyor. Aradaki çizgi kaynak LINE olarak bulunmadı; bu kayıt yalnızca kaynağa dayalı aks referansıdır.":
        "Deux bulles polygonales fermées et compactes portant la même étiquette s'alignent sur des bords opposés de la zone de plan choisie. La ligne qui les relie n'a pas été trouvée comme LINE source ; cet enregistrement n'est qu'une référence d'axe fondée sur la source.",
    "Aynı katman ve analiz bölgesinde KZ etiketi var; kaynak geometriyle ilişki koşulları doğrulanamadı.":
        "Une étiquette KZ existe sur le même calque et dans la zone d'analyse ; les conditions d'une relation avec la géométrie source n'ont pas pu être vérifiées.",
    "Aynı katmanda üç çizgili, açık U-çevrim topolojisi en az üç kez yineleniyor. Aday koridorunda K etiketi ankrajı ve uçta kolon merkezi yakınlığı bulunmadı. Kaynak çizgi çifti korunarak kesin geometrik kiriş statüsünden belirsiz incelemeye alındı; bu topoloji tek başına kiriş olmadığını kanıtlamaz.":
        "Une topologie de boucle en U ouverte à trois lignes se répète au moins trois fois sur le même calque. Aucune ancre d'étiquette K dans le couloir du candidat et aucun centre de poteau près des extrémités n'ont été trouvés. La paire de lignes source a été conservée et passée de poutre géométrique certaine à vérification incertaine ; cette topologie seule ne prouve pas qu'il ne s'agit pas d'une poutre.",
    "Aynı katmandaki bazı KZ metinlerinin ankrajı çözülemedi; analiz bölgesi içinde olup olmadıkları belirlenemedi.":
        "Les ancres de certains textes KZ du même calque n'ont pas pu être résolues ; on ne peut pas savoir s'ils sont dans la zone d'analyse.",
    "Aynı kaynak etiketi, ortak katman, kesit genişliği ve birleşim aralığı uyumlu iki geometrik adayla ilişkilendirildi; segmentler birleştirilmedi ve fiziksel kiriş sayısı doğrulanmadı.":
        "La même étiquette source a été associée à deux candidats géométriques cohérents par calque, largeur de section et jeu de joint ; les segments n'ont pas été fusionnés et le nombre physique de poutres n'a pas été vérifié.",
    "Aynı kaynak katmanı başka bir analiz rolüne de verildi; çizgi grubu bu nedenle kaynak aks olarak sayılmadı ve inceleme adayı olarak korundu.":
        "Le même calque source a aussi été affecté à un autre rôle d'analyse ; le groupe de lignes n'a donc pas été compté comme axe source et reste un candidat à vérifier.",
    "Aynı kaynak modelspace katmanında tekil eşleşme; etiket ankrajı uç aralığı dışında olduğundan döndürülmüş yazı gövdesi örtüşmesi ve kesit ölçüsü mevcut ölçek hipotezi altında destekleyici kanıt olarak kullanıldı. Ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        "Association unique sur le même calque source de l'espace objet ; l'ancre de l'étiquette étant hors de la plage des extrémités, le recouvrement du corps de texte tourné et la dimension de section ont servi d'indices d'appui sous l'hypothèse d'échelle actuelle. L'échelle et la poutre physique ne sont pas considérées comme vérifiées.",
    "Aynı kaynak modelspace katmanında; yön, eksen aralığı ve kesit şeridi koşulları sağlandı, eşleşme tekil. Kesit notu ayrı kanıt olarak sınıflandırıldı.":
        "Sur le même calque source de l'espace objet ; les conditions de direction, d'entraxe et de bande de section sont remplies et l'association est unique. La note de section a été classée comme indice séparé.",
    "Aynı kaynak nesne kullanıcı tarafından hem kolon hem perde rolünde seçilmiş":
        "La même entité source a été choisie par l'utilisateur à la fois comme poteau et comme voile",
    "Aynı kaynak yazısı birden fazla aks için olası olduğundan etiket atanmadı.":
        "Le même texte source est une étiquette possible pour plusieurs axes ; aucune étiquette n'a donc été attribuée.",
    "Aynı konumda mükerrer bulgu raporlandı.":
        "Un constat en double a été signalé au même endroit.",
    "Açık birim seçimi ile kalibrasyon aynı anda kullanılamaz":
        "Un choix d'unité explicite et un étalonnage ne peuvent pas être utilisés en même temps",
    "Açık birim seçimi {0}, DXF başlığı {1}; fiziksel birim doğrulanmadı.":
        "Choix d'unité explicite {0}, en-tête DXF {1} ; unité physique non vérifiée.",
    "Açık birim seçimi {0}, {1} bağımsız geometri örneğine dayanan {2} hipoteziyle çelişiyor. Analiz seçilen birim varsayımıyla sürdürüldü; fiziksel birim doğrulanmış sayılmaz.":
        "Le choix d'unité explicite {0} contredit l'hypothèse {2} fondée sur {1} échantillons géométriques indépendants. L'analyse a continué sous l'unité choisie ; l'unité physique n'est pas considérée comme vérifiée.",
    "Açık kullanıcı birimi için yeterli bağımsız geometrik kanıt yok. Analiz bu birimi yalnızca kullanıcı varsayımı olarak kullanır; fiziksel ölçüler doğrulanmış değildir.":
        "Pas assez d'indices géométriques indépendants pour l'unité explicite de l'utilisateur. L'analyse n'utilise cette unité que comme hypothèse de l'utilisateur ; les dimensions physiques ne sont pas vérifiées.",
    "Açık kullanıcı birimini destekleyen yeterli ölçek kanıtı yok. Geometrik analiz kullanıcı varsayımıyla sürdü; fiziksel ölçü ve ön kontrol değerlendirilmedi.":
        "Pas assez d'indices d'échelle pour l'unité explicite de l'utilisateur. L'analyse géométrique a continué sous l'hypothèse de l'utilisateur ; les dimensions physiques et la présélection n'ont pas été évaluées.",
    "Açıklama yok":
        "Aucune description",
    "Basit, kapalı ve kendini kesmeyen düzlemsel kontur doğrulandı; ortogonal olmayan geometri için fiziksel kesit ölçüsü veya COLUMN/PERDE türü çıkarılmadı":
        "Un contour plan simple, fermé et sans auto-intersection a été vérifié ; aucune dimension de section physique ni type POTEAU/VOILE n'a été déduit pour une géométrie non orthogonale",
    "Bağlam başlıkları bölgesel profil ve mekânsal bölge önerilerinde kanıt olarak raporlanır. Yakınlık tek başına üyelik veya eleman türü değildir; motor bölgeyi otomatik daraltmaz.":
        "Les titres de contexte sont signalés comme indices dans le profil de zone et les propositions de zones spatiales. La proximité seule n'est ni une appartenance ni un type d'élément ; le moteur ne réduit pas la zone automatiquement.",
    "Bağımsız fiziksel doğrulama beyanı kaynak türüyle uyumlu değil":
        "La déclaration de vérification physique indépendante n'est pas compatible avec le type de source",
    "Belirsizlik aralığı geçersiz":
        "Intervalle d'incertitude non valide",
    "Belirsizlik negatif olamaz ve fiziksel mesafeden küçük olmalıdır":
        "L'incertitude ne peut pas être négative et doit être inférieure à la distance physique",
    "Bilinmeyen kategori: {0}":
        "Catégorie inconnue : {0}",
    "Birbiriyle yön ve boyuna izdüşüm örtüşmesi gösteren etiketsiz çiftler, taşıyıcı merkezlerinin izdüşüm zarfı dışında kümeleniyor; kesit/detay başlığı küme zarfında. Kaynak geometriler silinmedi; ana plan kirişi oldukları doğrulanmadı.":
        "Des paires non étiquetées qui se recouvrent en direction et en projection longitudinale se regroupent hors de l'enveloppe projetée des centres d'appui ; un titre de coupe/détail se trouve dans l'enveloppe du groupe. La géométrie source n'a pas été supprimée ; il n'a pas été vérifié qu'il s'agit de poutres principales du plan.",
    "Birden fazla etiket/geometri olasılığı var; otomatik ilişki kurulmadı.":
        "Il existe plusieurs possibilités étiquette/géométrie ; aucune relation automatique n'a été établie.",
    "Birim belirsiz: {0}":
        "Unité ambiguë : {0}",
    "Birim için yeterli ve tutarlı kanıt bulunamadı":
        "Aucun indice suffisant et cohérent de l'unité n'a été trouvé",
    "Birim veya kalibrasyon kanıtı seçilen fiziksel ölçekle çelişiyor. Ham geometri analizi sürdü; fiziksel eşikler ve ölçeğe bağlı eşleştirme toleransları doğrulanmış kabul edilemez.":
        "L'indice d'unité ou d'étalonnage contredit l'échelle physique choisie. L'analyse de la géométrie brute a continué ; les seuils physiques et les tolérances d'appariement dépendant de l'échelle ne peuvent pas être considérés comme vérifiés.",
    "Birim, doğrulanmış kesit geometrilerinin boyut aralığı sezgisiyle seçildi; fiziksel birim bağımsız ölçüyle doğrulanmış değildir.":
        "L'unité a été choisie par une heuristique sur la plage de taille des géométries de section vérifiées ; l'unité physique n'est pas vérifiée par une mesure indépendante.",
    "Birim/kalibrasyon çelişkisi":
        "Conflit unité/étalonnage",
    "Boş insan doğrulama alanları yalnız proje sahibinin incelemesinden sonra doldurulabilir.":
        "Les champs de vérification humaine vides ne peuvent être remplis qu'après la revue du propriétaire du projet.",
    "Bu alan düşey taşıyıcı olma olasılığını kaynak pafta içi kanıtlarla ifade eder; kolon/perde türünü, fiziksel doğrulamayı veya yönetmelik uygunluğunu belirlemez.":
        "Ce champ indique la probabilité d'un élément porteur vertical d'après les indices de la planche source ; il ne détermine ni le type poteau/voile, ni la vérification physique, ni la conformité réglementaire.",
    "Bu çizgi çifti, aynı katmandaki daha geniş ve tekil olarak eşleşmiş; yazılı kesit boyutlarından biriyle çizim-içi ölçekte desteklenen bir koridorun içinde ve onunla paralel/örtüşen konumda. Dar çiftin ana kiriş olduğu veya nervür olduğu kanıtlanmadığından geometrisi korunarak belirsiz bırakıldı.":
        "Cette paire de lignes se trouve à l'intérieur d'un couloir plus large, associé de façon unique sur le même calque, parallèle et en recouvrement ; ce couloir est appuyé à l'échelle du dessin par l'une des dimensions de section écrites. Comme il n'est pas prouvé que la paire étroite est une poutre principale ou une nervure, sa géométrie a été conservée et laissée incertaine.",
    "Bölge analizi için kaynak dosyadan farklı bir çıktı yolu gerekli":
        "L'analyse de zone exige un chemin de sortie différent du fichier source",
    "Bölge dışında, sınırı kesen veya güvenle aktarılamayan nesneler analiz edilmedi.":
        "Les entités hors de la zone, sur sa limite ou non transférables de façon fiable n'ont pas été analysées.",
    "Bölge içindeki tekil eleman etiketi, aynı kodlu kolon/perde detay başlığıyla eşleşiyor; sınıf pafta içi adaydır":
        "L'étiquette d'élément unique dans la zone correspond à un titre de détail de poteau/voile de même code ; la classe est un candidat interne à la planche",
    "Bölge seçilmedi; kullanıcı dosyanın tek bir kat planı olduğunu beyan etti. Analiz bölgesi tüm çizimin sınırları (%1 pay) olarak alındı.":
        "Aucune zone n'a été choisie ; l'utilisateur a déclaré que le fichier est un plan d'étage unique. La zone d'analyse est l'étendue de tout le dessin (marge 1 %).",
    "Bölge türü için yeterli bağımsız bağlam kanıtı yok":
        "Pas assez d'indices de contexte indépendants pour le type de zone",
    "CADENA/CADENAS katmanının bağ kirişi, zincir veya başka çizim semantiği olduğu ayırt edilemedi":
        "On ne peut pas distinguer si le calque CADENA/CADENAS est une poutre de chaînage, une chaîne ou une autre signification de dessin",
    "DIMLFAC farkı tek başına fiziksel ölçeği kanıtlamaz; seçili bölgede ayrı ölçü bağlamları bulunabilir.":
        "Une différence de DIMLFAC ne prouve pas à elle seule une échelle physique ; des contextes de cotation distincts peuvent exister dans la zone choisie.",
    "DWG analiz çıktısı .dxf olmalıdır; kaynak DWG üzerine yazılmaz":
        "La sortie de l'analyse DWG doit être un .dxf ; le DWG source n'est pas écrasé",
    "DWG analiz çıktısı kaynak DWG ile aynı dosyaya çözümlenemez":
        "La sortie de l'analyse DWG ne peut pas désigner le même fichier que le DWG source",
    "DWG analizi için kaynak DWG'den ayrı bir DXF çıkış yolu belirtin":
        "Pour une analyse DWG, indiquez un chemin de sortie DXF distinct du DWG source",
    "DWG dosyası bulunamadı: {0}":
        "Fichier DWG introuvable : {0}",
    "DWG dosyası seçili okuyucu ile geçici DXF formatına dönüştürüldü.":
        "Le fichier DWG a été converti en DXF temporaire avec le lecteur choisi.",
    "DWG girdisi için okuyucuyu açıkça seçin: dwg_okuyucu='acadsharp'. LibreDWG ile önceden DXF'e dönüştürülen dosyalar mevcut DXF akışında açılabilir.":
        "Choisissez explicitement le lecteur pour une entrée DWG : dwg_okuyucu='acadsharp'. Les fichiers déjà convertis en DXF avec LibreDWG peuvent être ouverts dans le flux DXF existant.",
    "DWG okuyucusu desteklenmeyen veya eksik CAD verisi bildirimi üretti; analiz sonucu bu sınırlamayla değerlendirilmelidir.":
        "Le lecteur DWG a signalé des données CAO non prises en charge ou manquantes ; le résultat de l'analyse doit être évalué avec cette limite.",
    "DWG, isteğe bağlı ACadSharp yan süreciyle geçici DXF'e dönüştürüldü; birim başlığı ve analiz güvenliği ayrıca değerlendirilir.":
        "Le DWG a été converti en DXF temporaire avec le programme auxiliaire optionnel ACadSharp ; l'en-tête d'unité et la sûreté de l'analyse sont évalués séparément.",
    "DXF $INSUNITS={0} desteklenmiyor; açık kullanıcı birimi {1} ile analiz sürdürüldü, fiziksel birim doğrulanmadı.":
        "DXF $INSUNITS={0} n'est pas pris en charge ; l'analyse a continué avec l'unité explicite de l'utilisateur {1}, l'unité physique n'a pas été vérifiée.",
    "DXF $INSUNITS={0} desteklenmiyor; geometri mm/cm/m birimine çevrilerek yorumlanmadı":
        "DXF $INSUNITS={0} n'est pas pris en charge ; la géométrie n'a pas été interprétée par conversion en mm/cm/m",
    "DXF $INSUNITS={0} uygulamanın fiziksel birim kapsamı dışında; kalibrasyon geometrik ölçek varsayımı olarak kullanılabilir ancak fiziksel ön kontrolü açmaz.":
        "DXF $INSUNITS={0} est hors du domaine d'unités physiques de l'application ; un étalonnage peut servir d'hypothèse d'échelle géométrique mais n'active pas la présélection physique.",
    "DXF başlığı {0}, ancak açık kullanıcı seçimi ve en az {1} bağımsız geometri örneği {2} biriminde uyuşuyor. Fiziksel ön kontrol koşullu ön tarama olarak yapıldı; başlık çelişkisi çözülmüş değil, gözden geçirilmeli.":
        "L'en-tête DXF est {0}, mais le choix explicite de l'utilisateur et au moins {1} échantillons géométriques indépendants s'accordent sur l'unité {2}. Le contrôle physique a été lancé comme présélection conditionnelle ; le conflit avec l'en-tête n'est pas résolu et doit être vérifié.",
    "DXF başlığı {0}, geometrik aday {1}; kullanıcı seçimi bu çelişkiyi otomatik çözmez.":
        "En-tête DXF {0}, candidat géométrique {1} ; le choix de l'utilisateur ne résout pas ce conflit automatiquement.",
    "DXF başlığında {0} birimi var; {1}":
        "L'en-tête DXF indique l'unité {0} ; {1}",
    "DXF birim başlığı bilinmiyor; {0}":
        "En-tête d'unité DXF inconnu ; {0}",
    "DXF içinde katman bulunamadı: {0}":
        "Calque introuvable dans le DXF : {0}",
    "Daireler düzenli çok-satırlı bir kafes oluşturuyor, kapalı sınırlarla çevrili ve yakındaki kaynak yazı donatı/etriye/çiroz detay bağlamını belirtiyor. Aday kolon sayımından çıkarıldı; kaynak nesneler silinmedi.":
        "Les cercles forment un quadrillage régulier sur plusieurs rangées dans des contours fermés, et des textes source proches indiquent un contexte de détail d'armatures/cadres/épingles. Le candidat a été retiré du compte des poteaux ; les entités source n'ont pas été supprimées.",
    "Desteklenmeyen aks katmanı geometrisinin analiz bölgesiyle ilişkisi hesaplanamadı.":
        "La relation de la géométrie non prise en charge du calque d'axes avec la zone d'analyse n'a pas pu être calculée.",
    "Desteklenmeyen fiziksel birim: {0}":
        "Unité physique non prise en charge : {0}",
    "Desteklenmeyen hedef birim: {0}":
        "Unité cible non prise en charge : {0}",
    "Desteklenmeyen referans birimi: {0}":
        "Unité de référence non prise en charge : {0}",
    "Desteklenmeyen yapılandırılmış kalibrasyon kaynak türü":
        "Type de source d'étalonnage structurée non pris en charge",
    "Dikdörtgen kesit, tekil kaynak eleman etiketi ve kiriş ekseni bağlantısı birlikte kolon adayını destekliyor; fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "Une section rectangulaire, une étiquette source unique de l'élément et une liaison à un axe de poutre appuient ensemble un poteau candidat ; le type physique et la conformité doivent être vérifiés séparément",
    "Dikdörtgen kesit, tekil yerel eleman etiketi ve geometrik kiriş teması kolon adayını destekliyor; kaynak detay sınıfı bulunmadığından fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "Une section rectangulaire, une étiquette locale unique de l'élément et un contact géométrique avec une poutre appuient un poteau candidat ; faute de classe de détail dans la source, le type physique et la conformité doivent être vérifiés séparément",
    "Dikey elemanın özgün kaynak handle ilişkisi doğrulanamadı; analiz handle kaynak kimliği olarak kullanılmadı.":
        "La relation de handle source d'origine de l'élément vertical n'a pas pu être vérifiée ; le handle d'analyse n'a pas servi d'identité source.",
    "Dosya başarıyla okundu ve ayrıştırıldı.":
        "Le fichier a été lu et traité avec succès.",
    "Dosya işlenirken kritik hata oluştu.":
        "Une erreur critique s'est produite pendant le traitement du fichier.",
    "Doğrulanmış kesit oranı {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Rapport de section vérifié {0} ; voile candidat géométrique seulement, type structurel/conformité non vérifiés",
    "Doğrulanmış kesit; {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Section vérifiée ; {0} ; voile candidat géométrique seulement, type structurel/conformité non vérifiés",
    "Doğrulanmış sınırın oranı geometrik perde adaylığı için {0}":
        "Le rapport du contour vérifié est {0} pour un voile candidat géométrique",
    "Döngüsel INSERT zinciri güvenli biçimde sonlandırıldı.":
        "Une chaîne d'INSERT cyclique a été arrêtée sans risque.",
    "Dönüştürülen değer sonlu sayı olmalıdır":
        "La valeur convertie doit être un nombre fini",
    "Dönüşüm sonucu sonlu sayı olmalıdır":
        "Le résultat de la conversion doit être un nombre fini",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır ve en/boy oranı {0}; yalnız geometrik aday":
        "Contour rectangulaire vérifié dans le plan général et rapport des côtés {0} ; candidat géométrique seulement",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır; {0}; yalnız geometrik aday":
        "Contour rectangulaire vérifié dans le plan général ; {0} ; candidat géométrique seulement",
    "Düz XY düzleminde olmayan veya WCS merkezi hesaplanamayan CIRCLE kolon geometrisi dışlandı.":
        "La géométrie de poteau CIRCLE hors du plan XY ou dont le centre SCG n'a pas pu être calculé a été exclue.",
    "Düzenli donatı kesiti/etriye geometrisi kolon adayı sayılmadı; kaynak çizim nesneleri korunup bağlam kanıtı kaydedildi.":
        "Une géométrie régulière de section d'armatures/cadres n'a pas été comptée comme poteau candidat ; les entités du dessin source ont été conservées et l'indice de contexte enregistré.",
    "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; esiksiz deneysel inceleme metriği":
        "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI ; mesure de contrôle expérimentale sans seuil",
    "Eksen sonlu ve sıfırdan ayrılabilir bir uzunlukta doğrulanamadı.":
        "L'axe n'a pas pu être vérifié avec une longueur finie distincte de zéro.",
    "En yakın aynı katman KZ metninin WCS ankrajı veya yönü çözülemedi; ilişki kurulmadı.":
        "L'ancre SCG ou la direction du texte KZ le plus proche sur le même calque n'a pas pu être résolue ; aucune relation n'a été établie.",
    "Etiket ankrajı kaynak sınır çizgilerinin ortak boy aralığının dışında.":
        "L'ancre de l'étiquette est hors de la plage de longueur commune des lignes de contour source.",
    "Etiket ankrajının kiriş eksenine dik uzaklığı geometrik şerit yarı genişliğini aşıyor.":
        "La distance perpendiculaire de l'ancre de l'étiquette à l'axe de la poutre dépasse la demi-largeur de la bande géométrique.",
    'Etiket yalnız bir adayın şeridi içinde ve o adayın doğrultusunda yazılmış; bu aday yalnız uç yakınlığıyla ilişkiliydi.':
        "L'étiquette se trouve dans la bande d'un seul candidat et est écrite dans sa direction ; ce candidat n'était lié que par la proximité d'une extrémité.",
    "Etiket konumundan birden fazla sınır adayı yarışıyordu; yazılı kesit boyutlarından biri yalnız bir adayın geometrik aralığıyla yazım hassasiyetinde uyuştu. Bu çizim-içi ilişki fiziksel kiriş doğrulaması değildir.":
        "Plusieurs contours candidats étaient en concurrence depuis la position de l'étiquette ; une des dimensions de section écrites ne concordait, dans la précision de notation, qu'avec l'espacement géométrique d'un seul candidat. Cette relation interne au dessin n'est pas une vérification physique de poutre.",
    "Etiket okunamadı; seçili plan rolündeki kapalı kesit, aynı çizimde tekrarlanan çelişkisiz kolon/perde detay kesit ailesiyle uyuşuyor. Eleman kimliği ve fiziksel ölçü doğrulanmış sayılmaz.":
        "Étiquette illisible ; la section fermée dans le rôle de plan choisi correspond à une famille de sections de détail poteau/voile non contradictoire répétée dans le même dessin. L'identité de l'élément et les dimensions physiques ne sont pas considérées comme vérifiées.",
    "Etiketle yarım santim içinde örtüşen en az iki kolon gerekli":
        "Il faut au moins deux poteaux recouvrant l'étiquette à moins d'un demi-centimètre",
    "Etiketli balon sembolü kaynak geometridir; tek başına tam aks çizgisi veya fiziksel açıklık değildir.":
        "Un symbole de bulle étiqueté est une géométrie source ; seul, il n'est ni un axe complet ni une portée physique.",
    "Exploded line/text geometry creates drawing-internal scale hypotheses only. Independent physical references and region verification are still required.":
        "La géométrie de lignes/textes éclatés ne crée que des hypothèses d'échelle internes au dessin. Des références physiques indépendantes et une vérification de la zone restent nécessaires.",
    "Eğik / açılı kiriş çizgisi ({0:.1f}°)":
        "Ligne de poutre biaise / inclinée ({0:.1f}°)",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığındadır; farkın yuvarlama, çizim hassasiyeti veya farklı ölçüm tanımından kaynaklandığı belirlenemiyor.":
        "L'écart reste dans l'intervalle d'un demi-chiffre tiré de la précision de notation de la note ; on ne peut pas savoir s'il vient de l'arrondi, de la précision du dessin ou d'une autre définition de mesure.",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığını aşıyor; bu farkın tasarım uyuşmazlığı olup olmadığı ayrıca doğrulanmadı.":
        "L'écart dépasse l'intervalle d'un demi-chiffre tiré de la précision de notation de la note ; il n'a pas été vérifié séparément s'il s'agit d'une incohérence de conception.",
    "Farklı etiketli iki kaynak kiriş adayı, sınırlarından türetilen yarı genişlik zarfında T/L temas geometrisi gösteriyor. Bu yalnız geometrik bağlantıdır; fiziksel mesnet veya statik yeterlilik değildir.":
        "Deux poutres candidates source aux étiquettes différentes montrent une géométrie de contact en T/L dans l'enveloppe de demi-largeur tirée de leurs contours. C'est seulement une liaison géométrique, pas un appui physique ni une capacité structurelle.",
    "Fiziksel değerler seçili ölçek varsayımına çevrilmiştir; bu analiz tek başına bağımsız birim doğrulaması değildir.":
        "Les valeurs physiques sont converties sous l'hypothèse d'échelle choisie ; cette analyse seule n'est pas une vérification d'unité indépendante.",
    "Fiziksel doğrulama beyanı boolean olmalıdır":
        "La déclaration de vérification physique doit être un booléen",
    "Fiziksel doğrulama beyanı için kaynak kalibrasyon referansları gereklidir.":
        "Des références d'étalonnage source sont requises pour une déclaration de vérification physique.",
    "Fiziksel mesafe":
        "Distance physique",
    "Fiziksel mesafe hedef birimde temsil edilemiyor":
        "La distance physique ne peut pas être représentée dans l'unité cible",
    "Fiziksel mesafe sıfırdan büyük olmalıdır":
        "La distance physique doit être supérieure à zéro",
    "Fiziksel minimum kesit ön kontrolü değerlendirilmedi; seçilen ölçek için yeterli ve çelişkisiz kanıt bulunmuyor. Ham geometri analizi bu uyarıdan bağımsızdır.":
        "La présélection physique de section minimale n'a pas été évaluée ; il n'existe pas d'indice suffisant et non contradictoire pour l'échelle choisie. L'analyse de la géométrie brute est indépendante de cet avertissement.",
    "Fiziksel ölçek güvenilir değil":
        "Échelle physique non fiable",
    "GUI kaynak görünürlüğü katman görünürlüğü ayarından; analiz girdisi ayrı rol seçimi ve WCS bölge politikasından belirlenir.":
        "La visibilité de la source dans l'interface se règle par la visibilité des calques ; l'entrée de l'analyse par le choix séparé des rôles et la règle de zone SCG.",
    "Genel katmandaki nesne kolon için yeterli aks ve tarama kanıtı taşımıyor; değerlendirme dışında bırakıldı.":
        "L'entité du calque général ne porte pas assez d'indices d'axes et de hachures pour un poteau ; elle a été exclue de l'évaluation.",
    "Geometri eşleşmesi aday kanıtıdır; KZ etiketi kaynak pafta ilişkisi, uç desteği ise fiziksel mesnet doğrulaması değildir.":
        "Une association géométrique est un indice candidat ; une étiquette KZ est une relation interne à la planche source, et l'appui aux extrémités n'est pas une vérification d'appui physique.",
    "Geometrik aralık yazılı iki kesit boyutundan biriyle sayısal olarak uyuşuyor; çizim yönü ve kesit eksenleri doğrulanmadığı için bunun genişlik olduğu çıkarılamaz.":
        "L'espacement géométrique correspond numériquement à l'une des deux dimensions de section écrites ; la direction du dessin et les axes de section n'étant pas vérifiés, on ne peut pas en déduire que c'est la largeur.",
    "Geometrik aralık, yazılı iki kesit boyutundan hiçbiriyle bu sayısal karşılaştırmada uyuşmuyor.":
        "Dans cette comparaison numérique, l'espacement géométrique ne correspond à aucune des deux dimensions de section écrites.",
    "Geometrik eksen uzunluğu doğrulanamadı.":
        "La longueur géométrique de l'axe n'a pas pu être vérifiée.",
    "Geometrik eşleştirme toleransları seçilen ölçek varsayımından türetilmiştir; birim çelişkisinde ham koordinatlardaki toleranslar fiziksel olarak güvenilir değildir.":
        "Les tolérances d'appariement géométrique sont tirées de l'hypothèse d'échelle choisie ; en cas de conflit d'unité, les tolérances en coordonnées brutes ne sont pas physiquement fiables.",
    "Geometrik sınıf adayı ile aynı kodlu kaynak detay başlığı çelişiyor":
        "La classe géométrique candidate contredit le titre de détail source de même code",
    "Geometrik ön tarama: doğrulanmış sınır kalınlığı ({0:.1f} {1}) yazılım içi inceleme eşiğinin ({2:.1f} {3}) altında. Kat yüksekliği, fiziksel eleman türü, süneklik ve uygulanabilir yönetmelik koşulları bilinmediğinden bu bir perde sayımı veya yönetmelik ihlali değildir.":
        "Présélection géométrique : l'épaisseur du contour vérifié ({0:.1f} {1}) est inférieure au seuil interne de contrôle du logiciel ({2:.1f} {3}). La hauteur d'étage, le type physique de l'élément, la ductilité et les conditions réglementaires applicables étant inconnus, ce n'est ni un comptage de voiles ni une non-conformité.",
    "Gerçek geometrik çakışma tespit edildi.":
        "Un vrai recouvrement géométrique a été détecté.",
    "Geçersiz veya sayısal olarak ayırt edilemeyen eksen güvenilir geometri olarak raporlanmadı.":
        "Un axe non valide ou numériquement indiscernable n'a pas été signalé comme géométrie fiable.",
    "Geçersiz şiddet: {0}":
        "Gravité non valide : {0}",
    "Geçici DXF dosyası oluşturulamadı veya boş.":
        "Le fichier DXF temporaire n'a pas pu être créé ou est vide.",
    "Geçici DXF doğrulanamadı.":
        "Le DXF temporaire n'a pas pu être vérifié.",
    "Groups use overlapping text-rounding intervals and distinct source geometry. No mean is calculated; grouping is review support only, not calibration.":
        "Les groupes utilisent des intervalles d'arrondi de texte qui se chevauchent et des géométries source distinctes. Aucune moyenne n'est calculée ; le regroupement n'est qu'une aide à la vérification, pas un étalonnage.",
    "HATCH bileşik geometrisi mevcut ancak katmanı seçili kolon/perde bağlamında değil; aday olarak sınıflandırılmadı":
        "Une géométrie HATCH composée existe, mais son calque n'est pas dans le contexte poteau/voile choisi ; elle n'a pas été classée comme candidat",
    "HATCH sınırı seçili kolon/perde katmanında değil; çoklu, eğri veya çözülemeyen sınır geometri adayı olarak kullanılmadı":
        "Le contour HATCH n'est pas sur un calque poteau/voile choisi ; un contour multiple, courbe ou non résoluble n'a pas servi de candidat géométrique",
    "HATCH sınırı tek kapalı, düzlemsel ve düz kenarlı ortogonal kontur olarak çözülemedi":
        "Le contour HATCH n'a pas pu être résolu comme un seul contour orthogonal fermé, plan et à côtés droits",
    "HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "Le HATCH n'a pas pu être vérifié comme un seul contour rectangulaire plan fermé",
    "HATCH çoklu path/iç boşluk içeriyor; birleşik kesit sınırı olarak yorumlanmadı":
        "Le HATCH contient plusieurs chemins/évidements intérieurs ; il n'a pas été interprété comme contour de section composée",
    "Ham WCS mesafesi hesaplanamadı":
        "La distance SCG brute n'a pas pu être calculée",
    "Ham WCS mesafesi sonlu ve sıfırdan büyük olmalıdır":
        "La distance SCG brute doit être finie et supérieure à zéro",
    "Her aks etiketi profil değeri (balon_katmanı, metin_katmanı) ikilisi olmalıdır":
        "Chaque valeur du profil d'étiquette d'axe doit être une paire (calque de bulle, calque de texte)",
    "INSERT içindeki HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "Le HATCH à l'intérieur de l'INSERT n'a pas pu être vérifié comme un seul contour rectangulaire plan fermé",
    "INSERT içindeki seçili HATCH tek, kapalı ve düzlemsel dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "Le HATCH choisi à l'intérieur de l'INSERT n'a pas pu être résolu comme un seul contour rectangulaire plan fermé ; aucun poteau candidat n'a été produit.",
    "INSERT içindeki seçili geometrik nesne desteklenen doğrulanmış kolon sınırına çevrilemedi.":
        "L'entité géométrique choisie à l'intérieur de l'INSERT n'a pas pu être convertie en contour de poteau vérifié pris en charge.",
    "INSERT içindeki seçili geometrinin fiziksel kesit ölçüsü doğrulanamadı; kaynak nesne kolon ölçüsü olarak kullanılmadı.":
        "La dimension de section physique de la géométrie choisie à l'intérieur de l'INSERT n'a pas pu être vérifiée ; l'entité source n'a pas servi de dimension de poteau.",
    "INSERT içindeki seçili katman geometrisi bu analiz yolunda bağımsız kolon sınırı olarak çözümlenmedi.":
        "La géométrie du calque choisi à l'intérieur de l'INSERT n'a pas été résolue comme contour de poteau indépendant dans ce chemin d'analyse.",
    "INSERT içindeki {0} nesnesi güvenle dönüştürülemedi":
        "L'entité {0} à l'intérieur de l'INSERT n'a pas pu être transformée de façon fiable",
    "INSERT kırpma durumu belirlenemedi; iç aks geometrisi dışlandı.":
        "L'état de découpage de l'INSERT n'a pas pu être déterminé ; la géométrie d'axes intérieure a été exclue.",
    "INSERT kırpma durumu güvenilir biçimde belirlenemedi; iç geometri okunmadı.":
        "L'état de découpage de l'INSERT n'a pas pu être déterminé de façon fiable ; la géométrie intérieure n'a pas été lue.",
    "INSERT çocukları güvenle dönüştürülemedi: {0}":
        "Les enfants de l'INSERT n'ont pas pu être transformés de façon fiable : {0}",
    "INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; iç geometri dışlandı.":
        "La relation de l'INSERT avec la zone d'analyse n'a pas pu être calculée ; la géométrie intérieure a été exclue.",
    "INSUNITS is a metadata hypothesis. Candidate comparisons can expose local agreement or conflict, but cannot establish whether the header or the exploded annotation is physically correct.":
        "INSUNITS est une hypothèse de métadonnées. Les comparaisons de candidats peuvent révéler un accord ou un conflit local, mais pas établir si l'en-tête ou l'annotation éclatée est physiquement juste.",
    "JSON raporunda desteklenmeyen değer türü: {0}":
        "Type de valeur non pris en charge dans le rapport JSON : {0}",
    "JSON raporunda döngüsel veri yapısı desteklenmiyor":
        "Les structures de données cycliques ne sont pas prises en charge dans le rapport JSON",
    "KOLON : {0} adet geometrik aday ({1} polyline/circle/line-loop + {2} modelspace HATCH + {3} blok) | açık->kapalı {4} | çakışık silinen {5} | geçersiz silinen {6} | çakışık blok (silinmedi) {7}":
        "POTEAU : {0} candidats géométriques ({1} polyligne/cercle/boucle de lignes + {2} HATCH de l'espace objet + {3} bloc) | ouvert->fermé {4} | en recouvrement retirés {5} | non valides retirés {6} | bloc en recouvrement (non retiré) {7}",
    "Kalibrasyon aralığı sonlu değil":
        "L'intervalle d'étalonnage n'est pas fini",
    "Kalibrasyon geçersiz veya çelişkili ({0}); analiz yapılmadı. Referansları gözden geçirip kalibrasyonu yeniden hesaplayın.":
        "L'étalonnage est non valide ou contradictoire ({0}) ; aucune analyse n'a été lancée. Vérifiez les références et recalculez l'étalonnage.",
    "Kalibrasyon katsayısı sonlu ve pozitif olmalıdır":
        "Le facteur d'étalonnage doit être fini et positif",
    "Kalibrasyon referanslarının WCS noktaları seçili analiz bölgesinin dışında; başka plan/detay ölçeği bu bölgeye uygulanmadı. Bölge içinden yeniden kalibre edin.":
        "Les points SCG des références d'étalonnage sont hors de la zone d'analyse choisie ; l'échelle d'un autre plan/détail n'a pas été appliquée à cette zone. Étalonnez de nouveau à l'intérieur de la zone.",
    "Kalibrasyon sayısal olarak tutarlı olsa bile referansların tümü birden fazla bağımsız fiziksel kaynakla kullanıcı tarafından doğrulanmış olarak işaretlenmedi; fiziksel ön kontrol yapılmadı.":
        "Même si l'étalonnage est numériquement cohérent, toutes les références n'ont pas été marquées par l'utilisateur comme vérifiées par plus d'une source physique indépendante ; aucune présélection physique n'a été lancée.",
    "Kalibrasyon ölçeği 1 {0} = {1:.12g} ham birim; başlık birimi {2}, geometrik hipotez {3}. Kullanıcı kalibrasyonu açıkça seçildi; başlık birim/ölçek çelişkisi gizlenmedi.":
        "Échelle d'étalonnage 1 {0} = {1:.12g} unités brutes ; unité de l'en-tête {2}, hypothèse géométrique {3}. L'étalonnage de l'utilisateur a été choisi explicitement ; le conflit unité de l'en-tête/échelle n'est pas masqué.",
    "Kalibrasyon özeti kaynak referanslarıyla uyuşmuyor; yeniden hesaplayın.":
        "Le résumé de l'étalonnage ne correspond pas aux références source ; recalculez-le.",
    "Kapalı L kesit, tekil plan etiketi ve aynı bölgedeki açık perde detay başlığıyla eşleşen yön/ayna bağımsız kesit ailesiyle uyuşuyor; fiziksel uygunluk ayrı değerlendirilir":
        "La section fermée en L correspond à une famille de sections indépendante de la direction/symétrie, associée à une étiquette de plan unique et à un titre de détail de voile ouvert dans la même zone ; la conformité physique est évaluée séparément",
    "Kapalı dikdörtgenin doğrulanmış ham geometri oranı {0}; fiziksel eleman türü belirlenmedi":
        "Le rapport vérifié de la géométrie brute du rectangle fermé est {0} ; le type physique de l'élément n'a pas été déterminé",
    "Kapalı dikdörtgenin {0}; fiziksel eleman türü belirlenmedi":
        "Rectangle fermé : {0} ; le type physique de l'élément n'a pas été déterminé",
    "Kapalı ortogonal birleşik kesit geometrisi doğrulandı; COLUMN/PERDE fiziksel türü belirlenmedi":
        "Une géométrie de section composée orthogonale fermée a été vérifiée ; le type physique POTEAU/VOILE n'a pas été déterminé",
    "Kapalı, düz kenarlı, basit ortogonal sınır; değerler ham çizim birimindedir":
        "Contour orthogonal simple, fermé et à côtés droits ; valeurs en unités brutes du dessin",
    "Kapalı, kompakt LINE döngüsünün içinde birden fazla olası aks etiketi bulundu.":
        "Plusieurs étiquettes d'axe possibles ont été trouvées dans la boucle LINE fermée et compacte.",
    "Kaynak KZ etiketinde kesit ölçüsü notu bulunmuyor.":
        "L'étiquette KZ source ne porte pas de note de dimension de section.",
    "Kaynak LINE uçları kapalı, konveks ve karşılıklı kenarları eşleşen bir çevrim oluşturuyor; tek karakterli/numaralı yazı çevrimin içinde. Bu kayıt sembol çevrimidir, kiriş değildir.":
        "Les extrémités des LINE source forment une boucle fermée et convexe dont les côtés opposés concordent ; un texte d'un caractère/numéro se trouve dans la boucle. Cet enregistrement est une boucle de symbole, pas une poutre.",
    "Kaynak LINE çifti etiketli kapalı aks-balonu çevriminin parçası; kiriş adayı olarak sunulmadı.":
        "La paire de LINE source fait partie d'une boucle de bulle d'axe fermée et étiquetée ; elle n'a pas été présentée comme poutre candidate.",
    "Kaynak LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin parçası; kiriş sınıflandırılmadı.":
        "La paire de LINE source fait partie d'une boucle de symbole fermée portant une étiquette d'axe répétée ; elle n'a pas été classée comme poutre.",
    "Kaynak aks blokları okunurken analiz iptal edildi":
        "Analyse annulée pendant la lecture des blocs d'axes source",
    "Kaynak aks bulunamadı; akslar kolon merkezlerinden tahmin edildi.":
        "Aucun axe source trouvé ; les axes ont été estimés à partir des centres de poteaux.",
    'Kaynak aks bulunamadı; çizim mimari plan göründüğü için belirsiz adaylardan aks tahmin edilmedi.':
        "Aucun axe source trouvé ; le dessin ressemble à un plan d'architecture, aucun axe n'a donc été estimé à partir de ses candidats incertains.",
    "Kaynak aks etiketi güvenilir biçimde eşleştirilemedi.":
        "L'étiquette d'axe source n'a pas pu être associée de façon fiable.",
    "Kaynak aks geometrisi bulunamadı; kolon merkezi referansları kaynak aks sayısına veya açıklık hesabına katılmadı.":
        "Aucune géométrie d'axe source trouvée ; les références de centres de poteaux n'ont été incluses ni dans le compte des axes source ni dans le calcul des portées.",
    "Kaynak aks katmanındaki çizgi seçilen analiz bölgesinin dışında, fakat aynı plan için türetilen dar bağlam okuma alanında ve plan açıklığı boyunca uzanıyor. Geometri/etiket ilişkisi aday olarak saklandı; komşu planı dışlamak ve gerçek aksı doğrulamak için kaynak balon/etiket veya taşıyıcı hizası ayrıca incelenmeli.":
        "La ligne du calque d'axes source est hors de la zone d'analyse choisie, mais dans la zone étroite de lecture de contexte tirée du même plan, et s'étend le long de la portée du plan. La relation géométrie/étiquette a été enregistrée comme candidate ; pour exclure un plan voisin et vérifier l'axe réel, la bulle/étiquette source ou l'alignement des éléments porteurs doivent être vérifiés séparément.",
    "Kaynak aks ve aks tahmini için kolon bulunamadı":
        "Aucun poteau trouvé pour les axes source et l'estimation des axes",
    "Kaynak akslar okunurken analiz iptal edildi":
        "Analyse annulée pendant la lecture des axes source",
    "Kaynak geometri etikete göre doğrulanamadı.":
        "La géométrie source n'a pas pu être vérifiée par rapport à l'étiquette.",
    "Kaynak geometrisinde sonlu olmayan koordinat var":
        "La géométrie source contient une coordonnée non finie",
    "Perde rolüne seçilen katmanlardaki kapalı konturlar üzerindeki uç temasıdır; kolon rolü listesiyle aynı geometrik ölçüt kullanılır. Geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Açık çizgilerle çizilmiş perdelerin konturu yoktur ve aranmaz.":
        "Contacts d'extrémité sur les contours fermés des calques choisis pour le rôle voile ; même critère géométrique que la liste du rôle poteau. Observation géométrique ; elle ne vérifie ni un appui physique ni l'adéquation du système porteur. Les voiles dessinés en lignes ouvertes n'ont pas de contour et ne sont pas parcourus.",
    "Kaynak kapalı düşey kontur üzerindeki uç teması geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Bu liste yalnız kolon rolüne seçilen katmanlardaki konturları arar; perde rolündeki katmanlar aranmaz. Listede perde bulunmaması kiriş ucunun perdeye değmediği anlamına gelmez.":
        "Le contact d'extrémité sur le contour vertical source fermé est une observation géométrique ; il ne vérifie ni un appui physique ni la capacité du système porteur. Cette liste ne recherche que les contours des calques choisis pour le rôle poteau ; les calques du rôle voile ne sont pas parcourus. L'absence d'un voile dans cette liste ne signifie pas que l'extrémité de la poutre ne touche pas un voile.",
    "Kaynak kesit ölçüleri tek bir standart mm/cm/m hipotezini desteklemiyor. Açık kullanıcı birimi yalnız analiz varsayımıdır; fiziksel ölçek doğrulanmadı.":
        "Les dimensions de section source n'appuient pas une hypothèse standard unique mm/cm/m. L'unité explicite de l'utilisateur n'est qu'une hypothèse d'analyse ; l'échelle physique n'a pas été vérifiée.",
    "Kaynak sınır çizgileri aynı seçili katmanda değil.":
        "Les lignes de contour source ne sont pas sur le même calque choisi.",
    "Kaynak sınır çizgilerinin tamamı doğrudan modelspace geometrisi değil; INSERT bağlamı çözümlenemedi.":
        "Toutes les lignes de contour source ne sont pas des géométries directes de l'espace objet ; le contexte INSERT n'a pas pu être résolu.",
    "Kaynak sınırın düzlemsel WCS uçları doğrulanamadı.":
        "Les extrémités SCG planes du contour source n'ont pas pu être vérifiées.",
    "Kaynak çevrim içindeki tekrar eden aks etiketi beam etiketi olarak kullanılmadı.":
        "L'étiquette d'axe répétée dans la boucle source n'a pas été utilisée comme étiquette de poutre.",
    "Kesit ölçüsü doğrulanamadı":
        "Dimension de section non vérifiée",
    "Kesit/detay bağlam yazısı var; plan üyeliği ve eleman tekrar ilişkisi doğrulanmadı":
        "Un texte de contexte coupe/détail existe ; l'appartenance au plan et la relation de répétition des éléments n'ont pas été vérifiées",
    "Kiriş adayı kaynak handle ile güvenilir biçimde eşleştirilemedi.":
        "La poutre candidate n'a pas pu être associée de façon fiable à un handle source.",
    "Kiriş adayı olarak sınıflandırılmadı.":
        "Non classé comme poutre candidate.",
    "Kiriş analizi kullanıcı tarafından iptal edildi":
        "Analyse des poutres annulée par l'utilisateur",
    "Kiriş parçaları işlenirken analiz iptal edildi":
        "Analyse annulée pendant le traitement des segments de poutres",
    "Kiriş ucu kolon merkezine yakalandı (s_fark={0:.2f}, e_fark={1:.2f})":
        "Extrémité de poutre accrochée au centre du poteau (s_diff={0:.2f}, e_diff={1:.2f})",
    "Kiriş çakışma toleransı sonlu ve pozitif olmalıdır":
        "La tolérance de recouvrement des poutres doit être finie et positive",
    "Kolon etiketi '{0}' ({1}), kullanıcı onaylı etiket ölçeği":
        "Étiquette de poteau '{0}' ({1}), échelle des étiquettes confirmée par l'utilisateur",
    "Kolon hizalanması ve ek geometrik kayıtlar aday konumunu destekler; yapı aksı olarak bağımsız doğrulanmadı.":
        "L'alignement des poteaux et d'autres enregistrements géométriques appuient la position candidate ; elle n'a pas été vérifiée de façon indépendante comme axe structurel.",
    "Kolon ile kiriş veya perde katmanları çakışıyor; blok içindeki bazı adaylar kiriş/perde motoruna aktarılmadı.":
        "Les calques des poteaux recoupent ceux des poutres ou des voiles ; certains candidats dans des blocs n'ont pas été transmis au moteur des poutres/voiles.",
    "Kolon kısa kenar medyanı {0:.1f}, çizim cm değil (m/mm) olabilir.":
        "La médiane du petit côté des poteaux est {0:.1f} ; le dessin n'est peut-être pas en cm (m/mm).",
    "Kolon merkezi mesafesi sınır geometrisi veya birleşim topolojisi değildir; fiziksel uç desteği doğrulanmadı.":
        "La distance au centre du poteau n'est ni une géométrie de contour ni une topologie de nœud ; l'appui physique d'extrémité n'a pas été vérifié.",
    "Kolon merkezi yakalama açık polyline sınırını sıfır uzunluğa indirecekti; kaynak WCS uçları analizde korundu.":
        "L'accrochage au centre du poteau aurait réduit le contour de polyligne ouverte à une longueur nulle ; les extrémités SCG source ont été conservées dans l'analyse.",
    "Kolon merkezine analitik uç yakalama çizgiyi sıfır uzunluğa indiriyordu; ham XY uçları analizde korundu.":
        "L'accrochage analytique de l'extrémité au centre du poteau a réduit la ligne à une longueur nulle ; les extrémités XY brutes ont été conservées dans l'analyse.",
    "Kolon merkezlerinin koordinat grubu; kaynak yapı aksı doğrulaması değildir.":
        "Groupe de coordonnées de centres de poteaux ; pas une vérification d'un axe structurel source.",
    "Kolon ve perde sayıları geometri adaylarıdır, fiziksel eleman adedi değildir; tekil LINE perde sınırı kayıtları perde_sayisi alanına katılmaz":
        "Les nombres de poteaux et de voiles sont des candidats géométriques, pas des nombres d'éléments physiques ; les contours de voile en LINE unique ne sont pas inclus dans le champ perde_sayisi",
    "Kolon ölçüsü güvenilir biçimde doğrulanamadı; minimum kesit kontrolü yapılamadı.":
        "La dimension du poteau n'a pas pu être vérifiée de façon fiable ; le contrôle de section minimale n'a pas pu être fait.",
    "Kolon ölçüsü {0} olduğundan minimum kesit kontrolü yapılamadı.{1}":
        "La dimension du poteau est {0}, le contrôle de section minimale n'a donc pas pu être fait.{1}",
    "Kullanıcı kalibrasyonu: 1 {0} = {1:.12g} ham CAD birimi. {2} farklı WCS referans aralığı; aralıkların kaynakça bağımsızlığı ayrıca doğrulanmadı. Koordinatlar ve motor geometrileri ham WCS biriminde kalır.":
        "Étalonnage de l'utilisateur : 1 {0} = {1:.12g} unités CAO brutes. {2} portées de référence SCG distinctes ; l'indépendance des sources des portées n'a pas été vérifiée séparément. Les coordonnées et les géométries du moteur restent en unités SCG brutes.",
    "Kullanımdan kaldırıldı: katman adlandırması yönetmelik konusu değildir; eski raporların okunabilmesi için tutulur.":
        "Obsolète : le nommage des calques n'est pas une exigence réglementaire ; conservé pour que les anciens rapports restent lisibles.",
    "KİRİŞ : {0} adet aday | çift çizgiden eksen {1} | tek çizgi {2} | uç yakalanan {3} | çakışık silinen {4} | sıfır boy silinen {5} | kolon dışı uç {6}":
        "POUTRE : {0} candidats | axe tiré d'une paire de lignes {1} | ligne unique {2} | extrémité accrochée {3} | en recouvrement retirés {4} | longueur nulle retirés {5} | extrémité hors poteau {6}",
    "LINE uzunluğu ({0:.12g} ham birim) uç yakalama toleransından küçük/eşit; sıfır boy kabul edilmedi ve kaynak çizgi korundu.":
        "La longueur de la LINE ({0:.12g} unités brutes) est inférieure ou égale à la tolérance d'accrochage des extrémités ; une longueur nulle n'a pas été acceptée et la ligne source a été conservée.",
    "MEASUREMENT başlığı farklı: DWG={0}, üretilen DXF={1}; fiziksel birim kararı değildir.":
        "L'en-tête MEASUREMENT diffère : DWG={0}, DXF produit={1} ; ce n'est pas une décision d'unité physique.",
    "Mekânsal bileşenler yalnız öneridir; kesişen/uzun geometri, yakın başlıksız çizimler ve blok içi üyelik insan veya açık bölge seçimi gerektirebilir.":
        "Les composantes spatiales ne sont que des propositions ; une géométrie sécante/longue, des dessins proches sans titre et l'appartenance dans des blocs peuvent exiger un humain ou un choix de zone explicite.",
    "Metin kapsamı birden fazla yakın balonla örtüştüğü için etiket ilişkisi belirsiz bırakıldı.":
        "La relation d'étiquette est restée incertaine car l'étendue du texte recouvre plusieurs bulles proches.",
    "Metin yönü tek başına kullanılmadı; ilişki için eksen içi konum veya ölçüyle desteklenen uç yakınlığı da doğrulanmadı.":
        "La direction du texte n'a pas été utilisée seule ; ni une position dans l'axe ni une proximité d'extrémité appuyée par une cote n'a été vérifiée pour la relation.",
    "Mevcut geometri tek başına çift sınır kanıtı sağlamadı.":
        "La géométrie existante n'a pas fourni à elle seule d'indice de double contour.",
    "Mevcut geometrik koşulları sağlayan etiket/geometri ilişkisi tekil değil; kaynak etiketi doğrulanmadı.":
        "La relation étiquette/géométrie remplissant les conditions géométriques actuelles n'est pas unique ; l'étiquette source n'a pas été vérifiée.",
    "Mevcut paralellik, genişlik ve örtüşme eşleştirmesi; fiziksel kiriş doğrulaması değildir.":
        "Association actuelle par parallélisme, largeur et recouvrement ; pas une vérification physique de poutre.",
    "Modelspace TEXT; font konturu yaklaşık; INSERT/MTEXT/XCLIP ilişkileri çözümlenmedi.":
        "TEXT de l'espace objet ; contour de police approximatif ; relations INSERT/MTEXT/XCLIP non résolues.",
    "Modelspace dışındaki layout ve çizim yöneticisi metadata'sı kopyalanmaz":
        "Les présentations hors de l'espace objet et les métadonnées du gestionnaire de dessins ne sont pas copiées",
    "Mükerrer/silinen çizgi geometrik çakışması tespit edildi.":
        "Un recouvrement géométrique de lignes en double/retirées a été détecté.",
    "Nesne analiz penceresini kesiyor; tam içerme politikası nedeniyle kaynak geometrisi analize kopyalanmadı.":
        "L'entité traverse la fenêtre d'analyse ; selon la règle d'inclusion complète, sa géométrie source n'a pas été copiée dans l'analyse.",
    "Nested INSERT dönüşümü çözümlenemedi; kaynak nesne aday olarak dışlandı.":
        "La transformation d'INSERT imbriqué n'a pas pu être résolue ; l'entité source a été exclue comme candidat.",
    "No physical scale is inferred from this observation.":
        "Aucune échelle physique n'est déduite de cette observation.",
    "Not değeri ile geometrik genişlik sayısal olarak aynı; bu tek başına fiziksel ölçüyü doğrulamaz.":
        "La valeur de la note et la largeur géométrique sont numériquement égales ; cela seul ne vérifie pas la dimension physique.",
    "Ortak düşey katmandaki sınır açık, eğri, kendini kesen veya düzlemsel ortogonal olmayan geometri olarak çözülemedi":
        "Le contour du calque vertical partagé n'a pas pu être résolu ; il est ouvert, courbe, auto-sécant ou non orthogonal plan",
    "Ortak katman INSERT geometrisi dönüştürülemedi: {0}":
        "La géométrie INSERT du calque partagé n'a pas pu être transformée : {0}",
    "Ortak katman INSERT içindeki geometri güvenle dönüştürülemedi":
        "La géométrie à l'intérieur de l'INSERT du calque partagé n'a pas pu être transformée de façon fiable",
    "Ortak katman geometrisi geçersiz INSERT ölçeği nedeniyle değerlendirilmedi":
        "La géométrie du calque partagé n'a pas été évaluée à cause d'une échelle d'INSERT non valide",
    "Ortak katman iç içe INSERT geometrisi değerlendirilmedi":
        "La géométrie d'INSERT imbriqué du calque partagé n'a pas été évaluée",
    "PAFTA_ACADSHARP_READER dosyası bulunamadı: {0}":
        "Fichier PAFTA_ACADSHARP_READER introuvable : {0}",
    "PERDE : {0} kapalı/outline geometri adayı | eksen {1}":
        "VOILE : {0} candidats géométriques fermés/contour | axe {1}",
    "Paftanın başlıkları bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'). Bölge seçilmeden bulunan eleman sayıları detay ve tablo çizimlerini de içerebilir.":
        "Les titres de la planche indiquent une planche de détail/tableau/implantation plutôt qu'un plan de coffrage d'étage (p. ex. '{0}'). Sans zone choisie, les nombres d'éléments peuvent aussi inclure des dessins de détail et de tableau.",
    "Paylaşılan belgede çizim kapsamı belirlenemedi; analiz durduruldu":
        "La portée du dessin n'a pas pu être déterminée dans le document partagé ; analyse arrêtée",
    "Per-type modelspace and aggregate block-definition inventories are compared. A lower count for recognized geometric types blocks conversion. Aggregate counts do not prove per-block identity, coordinate, topology, INSERT-transform, or full DWG/DXF equivalence.":
        "Les inventaires par type de l'espace objet et les inventaires globaux des définitions de blocs sont comparés. Un nombre inférieur de types géométriques reconnus bloque la conversion. Les nombres globaux ne prouvent ni l'identité par bloc, ni les coordonnées, la topologie, la transformation d'INSERT ou l'équivalence DWG/DXF complète.",
    "Perde adayı en/boy oranı (uzun/kalınlık={0:.2f} < {1:.1f}) sınırının altında; eleman türü ek kanıtla belirlenmeli":
        "Le rapport des côtés du voile candidat est sous la limite (longueur/épaisseur={0:.2f} < {1:.1f}) ; le type d'élément doit être déterminé par d'autres indices",
    "Perde geometrisi kesin doğrulanamadı":
        "La géométrie du voile n'a pas pu être vérifiée de façon certaine",
    "Perde kalınlığı fiziksel eşiğe göre karşılaştırılmadı; ölçek çelişkili veya bağımsız fiziksel doğrulama için yetersiz.":
        "L'épaisseur du voile n'a pas été comparée au seuil physique ; l'échelle est contradictoire ou insuffisante pour une vérification physique indépendante.",
    "Plan bağlamı için analiz bölgesi belirtilmedi; kaynak etiket eşlemesi belirsiz bırakıldı.":
        "Aucune zone d'analyse n'a été donnée pour le contexte du plan ; l'association des étiquettes source est restée incertaine.",
    "Plan başlığı veya iki yapısal etiket ailesi yalnız öneri düzeyinde plan kanıtı sağlıyor":
        "Un titre de plan ou deux familles d'étiquettes structurelles donnent des indices de plan au niveau de proposition seulement",
    "Plan başlığı/taşıyıcı etiket aileleri ile kesit/detay başlığı aynı mekânsal bileşende; otomatik üyelik güvenli değil":
        "Titre de plan/familles d'étiquettes structurelles et un titre de coupe/détail sont dans la même composante spatiale ; une appartenance automatique n'est pas sûre",
    "Plan geometrisi bir taşıyıcı blok (INSERT) içinde; tüm pafta bölge analizindeki kuralla düzleştirilerek analiz edildi. Ölçü (DIMENSION) gibi desteklenmeyen türler eleman motorlarına aktarılmadı, aks ve etiket okuması kaynak paftadan yapıldı.":
        "La géométrie du plan est dans un bloc porteur (INSERT) ; elle a été éclatée et analysée avec la même règle que l'analyse de zone de toute la planche. Les types non pris en charge comme les cotes (DIMENSION) n'ont pas été transmis aux moteurs d'éléments ; les axes et étiquettes ont été lus dans la planche source.",
    "Plan kesit geometrisi, aynı çizimde birden fazla açık kolon/perde detay başlığında tekrarlanan tekil kesit sınıfıyla uyuşuyor; bu pafta içi sınıf kanıtıdır, fiziksel birim veya yönetmelik değerlendirmesi değildir":
        "La géométrie de section du plan correspond à une classe de section unique répétée dans plus d'un titre explicite de détail poteau/voile du même dessin ; c'est un indice de classe interne à la planche, pas une évaluation de l'unité physique ou du règlement",
    "Poligonun kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "Il n'a pas pu être vérifié que le polygone est une poutre ; il a été conservé comme candidat.",
    "Polyline kapalı, düz kenarlı dikdörtgen olarak doğrulanamadı; kiriş adayı üretilmedi.":
        "La polyligne n'a pas pu être vérifiée comme rectangle fermé à côtés droits ; aucune poutre candidate n'a été produite.",
    "Referans kaynağı boş olamaz":
        "La source de la référence ne peut pas être vide",
    "Seçili WCS bölgesinde farklı DIMLFAC bağlamları var. Bu değerler fiziksel ölçeği kanıtlamaz; çizim planı ve detay bölgeleri ayrılmadan fiziksel ön kontrol güvenli sayılamaz.":
        "Il existe différents contextes DIMLFAC dans la zone SCG choisie. Ces valeurs ne prouvent pas l'échelle physique ; la présélection physique ne peut être considérée comme sûre qu'une fois les zones de plan et de détail séparées.",
    "Seçili aks LINE koordinatları sonlu değil; geometri dışlandı.":
        "Les coordonnées de la LINE d'axe choisie ne sont pas finies ; la géométrie a été exclue.",
    "Seçili aks katmanındaki çizgi dışı geometri aks olarak yorumlanmadı.":
        "Une géométrie non linéaire du calque d'axes choisi n'a pas été interprétée comme axe.",
    "Seçili analiz bağlamında tekil kaynak KZ etiketi eşleşmesi doğrulanamadı; INSERT içi metinler eşleştirilmedi.":
        "Aucune association unique à une étiquette KZ source n'a pu être vérifiée dans le contexte d'analyse choisi ; les textes à l'intérieur des INSERT n'ont pas été associés.",
    'Seçili analiz bağlamında yön, ortak sınır aralığı ve kesit şeridi koşullarını sağlayan tekil kiriş etiketi bulunamadı.':
        'Aucune étiquette de poutre unique ne satisfait les conditions de direction, d’intervalle commun des limites et de bande de section dans le contexte choisi.',
    "Kaynak INSERT zincirinden WCS'ye taşınan etikette yön, katman ve tekil eşleşme koşulları sağlandı; ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        'L’étiquette transformée de la chaîne INSERT source vers WCS satisfait la direction, le calque et l’association unique ; l’échelle et la poutre physique ne sont pas vérifiées.',
    "Seçili analiz bölgesinde kesit/detay/merdiven/donatı bağlamı başlığı bulundu. Bu geometri otomatik olarak ana plan elemanı veya aynı kalibrasyon alanı sayılmadı; başlık ve WCS bağlamını inceleyip plan ile detayları ayrı analiz edin.":
        "Un titre de contexte coupe/détail/escalier/armatures a été trouvé dans la zone d'analyse choisie. Cette géométrie n'a pas été considérée automatiquement comme élément principal du plan ni comme la même zone d'étalonnage ; vérifiez le titre et le contexte SCG, et analysez le plan et les détails séparément.",
    "Seçili düşey eleman katmanında LINE uçlarından basit, kapalı ve kendini kesmeyen kontur kuruldu; ortogonal olmayan geometri için fiziksel kesit veya eleman türü çıkarılmadı":
        "Un contour simple, fermé et sans auto-intersection a été construit à partir d'extrémités de LINE sur le calque d'éléments verticaux choisi ; aucune section physique ni type d'élément n'a été déduit pour une géométrie non orthogonale",
    "Seçili düşey eleman katmanında LINE uçlarından topolojik olarak kapalı, düzlemsel ve basit bileşik kontur kuruldu; fiziksel eleman türü ayrıca doğrulanmadı":
        "Un contour composé topologiquement fermé, plan et simple a été construit à partir d'extrémités de LINE sur le calque d'éléments verticaux choisi ; le type physique de l'élément n'a pas été vérifié séparément",
    "Seçili katman ve bölgede KZ etiketleri var, ancak hiçbir ilişki doğrulanmadı.":
        "Des étiquettes KZ existent sur le calque et dans la zone choisis, mais aucune relation n'a été vérifiée.",
    "Seçili katmandaki HATCH tek, kapalı, düzlemsel ve doğrulanmış dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "Le HATCH du calque choisi n'a pas pu être résolu comme un seul contour rectangulaire fermé, plan et vérifié ; aucun poteau candidat n'a été produit.",
    "Seçili katmandaki eski POLYLINE kapalı, düz kenarlı ve doğrulanmış dikdörtgen 2D kesit olarak çözülemedi.":
        "L'ancienne POLYLINE du calque choisi n'a pas pu être résolue comme section 2D rectangulaire fermée, à côtés droits et vérifiée.",
    "Seçili katmandaki eğik LINE aks olarak sınıflandırılmadı.":
        "Une LINE inclinée du calque choisi n'a pas été classée comme axe.",
    "Seçili kaynak katman ve analiz bölgesinde doğrudan modelspace KZ etiketi bulunamadı.":
        "Aucune étiquette KZ directe de l'espace objet n'a été trouvée sur le calque source et dans la zone d'analyse choisis.",
    "Seçili kiriş katmanında blok içi kaynak geometri bulundu; bu çağrı yolunda blok dönüşüm zinciri kiriş eşleştirmesine aktarılmadı.":
        "Une géométrie source dans des blocs a été trouvée sur le calque des poutres choisi ; dans ce chemin d'appel, la chaîne de transformations des blocs n'a pas été transmise à l'association des poutres.",
    "Seçili kiriş katmanındaki HATCH sınırı otomatik olarak kiriş kabul edilmedi; çevrim, boşluk ve sınır ilişkisinin insan incelemesi gerekir.":
        "Le contour HATCH du calque des poutres choisi n'a pas été accepté automatiquement comme poutre ; les relations de boucle, d'évidement et de contour demandent une vérification humaine.",
    "Seçili kiriş katmanındaki açık polyline iki noktalı, düzlemsel ve düz bir sınır olarak çözülemedi; kaynak geometri korundu.":
        "La polyligne ouverte du calque des poutres choisi n'a pas pu être résolue comme contour droit, plan et à deux points ; la géométrie source a été conservée.",
    "Seçili kolon katmanında doğrulanmış kesit; yapı türü adaydır":
        "Section vérifiée sur le calque des poteaux choisi ; le type structurel est un candidat",
    "Seçili kolon katmanında iç içe INSERT geometrisi bulundu; dönüşüm zinciri bu analiz yolunda çözümlenmedi.":
        "Une géométrie d'INSERT imbriqué a été trouvée sur le calque des poteaux choisi ; la chaîne de transformations n'a pas été résolue dans ce chemin d'analyse.",
    "Seçili perde katmanındaki {0} nesnesi motor tarafından desteklenmiyor":
        "L'entité {0} du calque des voiles choisi n'est pas prise en charge par le moteur",
    "Seçili planın dışında kalan kaynak aks geometrisi bağlamsal inceleme adayı olarak korundu; kaynak aks sayısına eklenmedi.":
        "La géométrie d'axe source hors du plan choisi a été conservée comme candidat de contexte à vérifier ; elle n'a pas été ajoutée au compte des axes source.",
    "Sonlu olmayan koordinat içeren LINE kiriş analizi dışında bırakıldı.":
        "Une LINE avec une coordonnée non finie a été exclue de l'analyse des poutres.",
    "Sonlu olmayan koordinat içeren polyline kolon analizi dışında bırakıldı.":
        "Une polyligne avec une coordonnée non finie a été exclue de l'analyse des poteaux.",
    "Sonlu olmayan yarıçaplı dairesel kolon geometrisi analiz dışında bırakıldı.":
        "Une géométrie de poteau circulaire de rayon non fini a été exclue de l'analyse.",
    "Sıfır veya geçersiz ölçekli INSERT perde geometrisine dönüştürülmedi":
        "Un INSERT d'échelle nulle ou non valide n'a pas été converti en géométrie de voile",
    "Sıfır/negatif yarıçaplı dairesel kolon elendi (r={0})":
        "Poteau circulaire de rayon nul/négatif retiré (r={0})",
    "Sıfıra yakın uzunluktaki aks katmanı LINE nesnesi dışlandı.":
        "Une LINE du calque d'axes de longueur presque nulle a été exclue.",
    "Sınır doğrulanmadı; perde türü belirlenmedi":
        "Contour non vérifié ; type de voile non déterminé",
    "Sınır doğrulanmış dikdörtgen değil":
        "Le contour n'est pas un rectangle vérifié",
    "Taşıyıcı blok düzleştirilerek analiz edildi; çıktı kaynak dosyanın blok yapısını korumaz. Kaynak dosyadan farklı bir çıktı yolu verin.":
        "Le bloc porteur a été analysé éclaté ; la sortie ne conserve pas la structure de blocs du fichier source. Indiquez un chemin de sortie différent du fichier source.",
    "Tek etiketli balona bağlı; aynı kaynak bağlamında başka aks çizgisiyle devam/kesişim kanıtı yok.":
        "Rattaché à une seule bulle étiquetée ; aucun indice de prolongement/croisement avec un autre axe dans le même contexte source.",
    "Tek etiketli balonla sınırlı çizgi parçası tam kaynak aks sayılmadı; belirsiz geometri adayı olarak korundu.":
        "Un segment de ligne limité par une seule bulle étiquetée n'a pas été compté comme axe source complet ; il a été conservé comme candidat géométrique incertain.",
    "Tek kolon merkezi ve ek geometrik/kaynak kanıtı yok; düşük kanıtlı referanstır.":
        "Un seul centre de poteau et aucun autre indice géométrique/source ; c'est une référence à indice faible.",
    "Tek çizgi perde sınır kalınlığını doğrulamıyor":
        "Une ligne unique ne vérifie pas l'épaisseur du contour du voile",
    "Tek çizginin kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "Il n'a pas pu être vérifié que la ligne unique est une poutre ; elle a été conservée comme candidat.",
    "Tekil K etiketi gövdesi ve aynı koridorda ölçülen sınır aralığıyla uyumlu ayrı kesit notu bulundu; kaynak çizgi ve metin ilişkisi inceleme adayıdır, fiziksel kiriş doğrulanmadı.":
        "Une note de section séparée a été trouvée, cohérente avec le corps d'une étiquette K unique et l'espacement du contour mesuré dans le même couloir ; la relation ligne source/texte est un candidat à vérifier, la poutre physique n'a pas été vérifiée.",
    "Tekil LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin kenarlarıdır; kiriş sınıflandırılmadı.":
        "La paire de LINE unique forme les côtés d'une boucle de symbole fermée portant une étiquette d'axe répétée ; elle n'a pas été classée comme poutre.",
    "Tekil kaynak KZ etiketi ilişkisi kurulmadığı için kesit notu geometrik genişlikle karşılaştırılmadı.":
        "Aucune relation unique avec une étiquette KZ source n'ayant été établie, la note de section n'a pas été comparée à la largeur géométrique.",
    "Tekrarlanan açık kaynak çizim topolojisi nedeniyle aday kesin geometrik kiriş olarak sunulmadı; geometri ve handlelar korundu.":
        "À cause d'une topologie de dessin source ouverte répétée, le candidat n'a pas été présenté comme poutre géométrique certaine ; la géométrie et les handles ont été conservés.",
    "Tekrarlanan paralel çizgi konumlarının bir ucu ortak tabana, diğer uçları yaklaşık doğrusal değişen sınıra oturuyor. Bu, eğik taşıyıcı sınırında farklı boyda nervür/ikincil çizgi örüntüsünü destekler; tek başına nervür veya fiziksel sınıf kanıtı değildir.":
        "Une extrémité des positions de lignes parallèles répétées repose sur une base commune, les autres sur un contour qui varie à peu près linéairement. Cela évoque un motif de nervures/lignes secondaires de longueur variable sur un contour d'appui incliné ; seul, ce n'est pas un indice de nervure ni de classe physique.",
    "Tüm dosyadaki geometrik adaylar; kat/plan ayrımı yapılmadı":
        "Candidats géométriques dans tout le fichier ; aucune séparation par étage/plan",
    "Tüm kayıtlar KalibrasyonReferansi olmalıdır":
        "Tous les enregistrements doivent être des KalibrasyonReferansi",
    "UYARI: seçilen birim {0}, DXF başlığı {1}; birim doğrulanmadı":
        "AVERTISSEMENT : unité choisie {0}, en-tête DXF {1} ; unité non vérifiée",
    "Uzun dikdörtgen ve kiriş bağlantısı var; tekil kaynak eleman etiketi bulunmadığından kolon/perde türü açık kaldı":
        "Rectangle allongé relié à une poutre ; faute d'étiquette source unique de l'élément, le type poteau/voile est resté ouvert",
    "Uzun kesit: kolon/perde türü için ek kanıt gerekli":
        "Section allongée : d'autres indices sont nécessaires pour le type poteau/voile",
    "Uçları uzak ({0:.2f} > {1}) açık kolon polyline'ı kapatılmadı":
        "Polyligne de poteau ouverte aux extrémités éloignées ({0:.2f} > {1}) non fermée",
    "Uçları yakın ({0:.2f} <= {1}) açık kolon polyline'ı kapatıldı":
        "Polyligne de poteau ouverte aux extrémités proches ({0:.2f} <= {1}) fermée",
    "WCS başlangıç ve bitiş koordinatları aynı olan sıfır boylu LINE elendi.":
        "LINE de longueur nulle avec des coordonnées SCG de début et de fin identiques retirée.",
    "WCS koordinatı":
        "Coordonnée SCG",
    "WCS noktaları aynı boyutta olmalıdır":
        "Les points SCG doivent avoir la même dimension",
    "WCS noktası 2 veya 3 koordinat içermelidir":
        "Un point SCG doit contenir 2 ou 3 coordonnées",
    "XCLIP içeren INSERT aks geometrisi güvenle çözümlenemedi.":
        "La géométrie d'axes d'INSERT avec XCLIP n'a pas pu être résolue de façon fiable.",
    "XCLIP içeren INSERT bölgede çözülmez; iç içe INSERT en fazla 16 seviye açılır":
        "Un INSERT avec XCLIP n'est pas résolu dans la zone ; les INSERT imbriqués sont développés jusqu'à 16 niveaux",
    "XCLIP içeren INSERT perde analizi dışında bırakıldı":
        "Un INSERT avec XCLIP a été exclu de l'analyse des voiles",
    "XCLIP içeren ortak katman INSERT geometrisi değerlendirilmedi":
        "La géométrie INSERT du calque partagé avec XCLIP n'a pas été évaluée",
    "XCLIP sınırı çözümlenemediği için INSERT içindeki aks geometrisi okunmadı.":
        "La géométrie d'axes à l'intérieur de l'INSERT n'a pas été lue car le contour XCLIP n'a pas pu être résolu.",
    "XDATA ve özel nesne dictionary ilişkilerinin tamamı garanti edilmez":
        "Toutes les relations XDATA et des dictionnaires d'objets personnalisés ne sont pas garanties",
    "XY plan izdüşümü sıfır olan fakat WCS uçları farklı LINE kiriş ekseni olarak işlenmedi; kaynak nesne korundu.":
        "Une LINE de projection en plan XY nulle mais aux extrémités SCG différentes n'a pas été traitée comme axe de poutre ; l'entité source a été conservée.",
    "Yakın etiket/ölçü notunun özgün kaynak handle ilişkisi doğrulanamadı.":
        "La relation de handle source d'origine de l'étiquette/note de cote proche n'a pas pu être vérifiée.",
    "Yakın ölçü notu ile doğrulanmış geometri çelişiyor; ilişki doğrulanmadı":
        "La note de cote proche contredit la géométrie vérifiée ; la relation n'a pas été vérifiée",
    "Yalnız ONERI durumundaki etiket ölçeği kalibrasyona çevrilebilir":
        "Seule une échelle d'étiquettes à l'état ONERI peut être convertie en étalonnage",
    "Yalnız inceleme metriği; etiket eşleşmesi veya fiziksel kiriş kanıtı değildir.":
        "Mesure de contrôle seulement ; ni association d'étiquette ni indice de poutre physique.",
    "Yalnız kayan nokta yuvarlaması: 8 koordinat ULP'si belirsizlik aralığının alt fiziksel mesafesine bölünür ve 8 katsayı ULP'si eklenir; çizim veya mühendislik toleransı değildir.":
        "Arrondi en virgule flottante seulement : 8 ULP de coordonnées sont divisés par la distance physique inférieure de l'intervalle d'incertitude et 8 ULP de coefficient sont ajoutés ; ce n'est pas une tolérance de dessin ni d'ingénierie.",
    "Yalnız kayan-nokta sayısal gürültüsü seviyesindeki koordinatlar gruplandı; CAD yakınlık eşiği kullanılmadı.":
        "Seules des coordonnées au niveau du bruit numérique en virgule flottante ont été regroupées ; aucun seuil de proximité CAO n'a été utilisé.",
    "Yalnızca {0} geometrik örnek var (en az {1} bağımsız kaynak ve bir doğrulanmış dikdörtgen gerekli)":
        "Seulement {0} échantillons géométriques (au moins {1} sources indépendantes et un rectangle vérifié sont requis)",
    "Yerel HATIL kesit notu ve paralel sınır genişliği uyumlu; geometrik kayıt hatıl bağlamı adayıdır, normal kat kirişi veya fiziksel eleman doğrulanmadı.":
        "La note de section HATIL locale et la largeur du contour parallèle concordent ; l'enregistrement géométrique est un candidat dans un contexte de chaînage (hatıl), une poutre d'étage ordinaire ou un élément physique n'a pas été vérifié.",
    "Yerel plan etiketi geometriyle ilişkilendirildi; kaynak detay başlığı kesin yapı türü vermiyor.":
        "L'étiquette de plan locale a été associée à la géométrie ; le titre de détail source ne donne pas de type structurel certain.",
    "Yerel plan etiketi, aynı kodu taşıyan perde detay başlığıyla eşleşti; bu pafta içi sınıflandırma kanıtıdır, fiziksel doğrulama veya yönetmelik sonucu değildir.":
        "L'étiquette de plan locale correspondait à un titre de détail de voile portant le même code ; c'est un indice de classement interne à la planche, ni une vérification physique ni un résultat réglementaire.",
    "aks tahmini : {0} adet kolon merkezinden türetildi; kaynak aks değildir ve doğrulanmamıştır":
        "estimation d'axes : tirée de {0} centres de poteaux ; pas un axe source et non vérifiée",
    "analiz bölgesi : {0} | politika: {1}":
        "zone d'analyse : {0} | règle : {1}",
    "aynalanmış (negatif ölçekli) yerleşim":
        "insertions en miroir (échelle négative)",
    "birim : {0} | başlık $INSUNITS={1} ({2}) | karar kaynağı: {3} | durum: {4}":
        "unité : {0} | en-tête $INSUNITS={1} ({2}) | source de la décision : {3} | état : {4}",
    "blockDefinitionCount is missing or invalid":
        "blockDefinitionCount manquant ou non valide",
    "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez":
        "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez",
    "doğrulanmış dikdörtgen veya daire çapı örneği yok":
        "aucun échantillon de rectangle ou de diamètre de cercle vérifié",
    "aynı katmanlarda başka CAD gösterimiyle (eski POLYLINE, tarama veya dört çizgi) çizilmiş doğrulanmış kesitler {0} birimini destekliyor, polyline/daire kanıtı ise {1}; otomatik seçim yapılmadı":
        "des sections vérifiées dessinées sous une autre forme CAO sur les mêmes calques (ancienne POLYLINE, hachure ou quatre lignes) indiquent l'unité {0}, alors que les polylignes/cercles indiquent {1} ; aucun choix automatique",
    "doğrulanmış geometrik ölçüler farklı birim aralıklarına düşüyor; otomatik seçim yapılmadı":
        "les dimensions géométriques vérifiées tombent dans des plages d'unités différentes ; aucun choix automatique n'a été fait",
    "doğrulanmış geometrik ölçüler güvenilir aralığa uymuyor (medyan {0:.2f})":
        "les dimensions géométriques vérifiées n'entrent dans aucune plage fiable (médiane {0:.2f})",
    "dwg_okuyucu yalnızca .dwg girdisi için kullanılabilir":
        "dwg_okuyucu ne peut être utilisé que pour une entrée .dwg",
    "düşey eleman adayları : {0} (kesin yapı türü değildir)":
        "éléments verticaux candidats : {0} (pas un type structurel certain)",
    "dışlanan nesneler : {0} | nedenler: {1}":
        "entités exclues : {0} | motifs : {1}",
    "en az 6":
        "au moins 6",
    "entityCount is missing or invalid":
        "entityCount manquant ou non valide",
    "fiziksel ön kontrol: {0}":
        "présélection physique : {0}",
    "geometri ve WCS koordinatları: ham CAD birimi":
        "géométrie et coordonnées SCG : unités CAO brutes",
    "geometrik eşleştirme ölçek uyarısı: {0}":
        "avertissement d'échelle de l'appariement géométrique : {0}",
    "geometrik ve belirsiz aday toplamı":
        "total des candidats géométriques et incertains",
    "geometrik ölçüler tutarlı bir birim aralığını desteklemiyor; otomatik seçim yapılmadı":
        "les dimensions géométriques n'appuient pas une plage d'unités cohérente ; aucun choix automatique n'a été fait",
    "giriş : {0}":
        "entrée : {0}",
    "kalibrasyon_sonucu KalibrasyonSonucu olmalıdır":
        "kalibrasyon_sonucu doit être un KalibrasyonSonucu",
    "katman adı geometri nesnesi varlığını kanıtlamaz":
        "un nom de calque ne prouve pas l'existence d'entités géométriques",
    "kaynak aks geometrisi inceleme adayı: {0}; aks sayısına dahil değildir":
        "candidat à vérifier de géométrie d'axe source : {0} ; non inclus dans le compte des axes",
    "kaynak akslar: {0} LINE kaynak gözlemi | {1} benzersiz koordinat doğrultusu ({2} düşey, {3} yatay)":
        "axes source : {0} observations source LINE | {1} directions de coordonnées uniques ({2} verticales, {3} horizontales)",
    "kaynak_belge yalnızca analiz bölgesi veya tek plan beyanıyla kullanılabilir":
        "kaynak_belge ne peut être utilisé qu'avec une zone d'analyse ou une déclaration de plan unique",
    "kiriş adayları : {0} geometrik eşleşme | {1} belirsiz":
        "poutres candidates : {0} associations géométriques | {1} incertaines",
    "kiriş kanıtları: geometrik çift={0} | kaynak KZ eşleşmesi={1} | etiket belirsiz={2} | uç desteği belirsiz={3} | fiziksel kiriş doğrulandı={4}":
        "indices de poutre : paire géométrique={0} | association KZ source={1} | étiquette incertaine={2} | appui d'extrémité incertain={3} | poutre physique vérifiée={4}",
    "missing block or invalid scale":
        "bloc manquant ou échelle non valide",
    "modelspaceTypeCounts does not reconcile with entityCount":
        "modelspaceTypeCounts ne concorde pas avec entityCount",
    "motor aday sayaçları: kolon={0} | perde={1} (bağımsız motor sonuçları; tekil eleman sayısı değildir)":
        "compteurs de candidats du moteur : poteau={0} | voile={1} (résultats indépendants du moteur ; pas un nombre d'éléments unique)",
    "not: kiris_sayisi ve guvenilir_kiris_sayisi fiziksel kiriş adedi değildir.":
        "note : kiris_sayisi et guvenilir_kiris_sayisi ne sont pas des nombres de poutres physiques.",
    "olcek_modeli bir OlcekModeli olmalıdır":
        "olcek_modeli doit être un OlcekModeli",
    "ortak katman bileşik kesit inceleme adayları: {0} (geometrik şekil kaydı; fiziksel perde türü doğrulanmadı)":
        "candidats à vérifier de section composée sur calque partagé : {0} (enregistrement de forme géométrique ; type physique de voile non vérifié)",
    "perde sınırı olarak incelenen tekil LINE kaydı: {0} (fiziksel perde sayısına dahil edilmedi; tek/çift sınır çizgileri belirsizdir)":
        "enregistrement LINE unique vérifié comme contour de voile : {0} (non inclus dans le nombre physique de voiles ; les lignes de contour simples/doubles sont incertaines)",
    "reader protocolVersion={0!r}; required version is 1":
        "protocolVersion du lecteur={0!r} ; la version requise est 1",
    "source modelspace/block entity type inventories are missing":
        "les inventaires de types d'entités de l'espace objet/des blocs source sont manquants",
    "sınır sonlu değil":
        "contour non fini",
    "sınır yok":
        "aucun contour",
    "tekil dikey geometri: {0} aday (kesin yapı elemanı adedi değildir)":
        "géométrie verticale unique : {0} candidats (pas un nombre certain d'éléments porteurs)",
    "yan süreç rapor üretmedi":
        "le programme auxiliaire n'a produit aucun rapport",
    "yeterli geometri {0} birimini destekliyor; başlıkla çelişki otomatik çözülemedi":
        "une géométrie suffisante appuie l'unité {0} ; le conflit avec l'en-tête n'a pas pu être résolu automatiquement",
    "yönetmelik profili : {0} (deneysel; Avrupa paftasıyla doğrulanmadı)":
        "profil réglementaire : {0} (expérimental ; non validé sur une planche européenne)",
    "{0} adet kolonsuz aks kesişimi tespit edildi":
        "{0} intersections d'axes sans poteau ont été détectées",
    "{0} adı {1} bağlamına işaret ediyor; otomatik geometri katmanı seçilmedi.":
        "Le nom {0} renvoie au contexte {1} ; aucun calque de géométrie n'a été choisi automatiquement.",
    "{0} birden fazla kategoriyle eşleşiyor: {1}":
        "{0} correspond à plus d'une catégorie : {1}",
    "{0} bloğunda sıfır ölçek bulundu, hayalet kolon oluşturulmadı":
        "Échelle nulle trouvée dans le bloc {0} ; aucun poteau fantôme n'a été créé",
    "{0} bloğunda sıfır ölçek bulundu.":
        "Échelle nulle trouvée dans le bloc {0}.",
    "{0} bloğunda {1} {2}; geometri dönüşümle doğru okunur.":
        "Bloc {0} : {1} {2} ; la géométrie est lue correctement par la transformation.",
    "{0} bloğunda çakışık geometri tespit edildi":
        "Géométrie en recouvrement détectée dans le bloc {0}",
    "{0} contains invalid entity counts":
        "{0} contient des nombres d'entités non valides",
    "{0} kategorisinde tanınan katman yok.":
        "Aucun calque reconnu dans la catégorie {0}.",
    "{0} katman otomatik tanınamadı.":
        "{0} calques n'ont pas pu être reconnus automatiquement.",
    "{0} katmanında yalnız metin/ölçülendirme nesneleri var; otomatik geometri katmanı seçilmedi.":
        "Le calque {0} ne contient que des textes/cotes ; aucun calque de géométrie n'a été choisi automatiquement.",
    "{0} kiriş ucu kolon merkezine bağlanmadı":
        "{0} extrémités de poutres n'ont pas été reliées à un centre de poteau",
    "{0} kirişle ilişkili olabilir; katman adı tek başına otomatik seçim için yeterli değil.":
        "{0} peut concerner des poutres ; le nom du calque seul ne suffit pas pour un choix automatique.",
    "{0} sonlu sayı olmalıdır":
        "{0} doit être un nombre fini",
    "Çakışık dairesel kolon elendi":
        "Poteau circulaire en recouvrement retiré",
    "Çakışık kiriş çizgisi elendi":
        "Ligne de poutre en recouvrement retirée",
    "Çakışık kolon polyline'ı elendi":
        "Polyligne de poteau en recouvrement retirée",
    "Çizim birimi güvenilir biçimde belirlenemedi: {0}{1}. Analiz yapılmadı. DXF $INSUNITS başlığını doğrulayın veya birimi açıkça seçin (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).":
        "L'unité du dessin n'a pas pu être déterminée de façon fiable : {0}{1}. Aucune analyse n'a été lancée. Vérifiez l'en-tête DXF $INSUNITS ou choisissez l'unité explicitement (Python : birim_zorla='mm'/'cm'/'m', CLI : --birim mm|cm|m).",
    "Çizim içi kesit ölçüleri: kullanıcı doğrulamalı proje ölçeği; bağımsız fiziksel doğrulama ve {0} uygunluk sonucu değildir.":
        "Dimensions de section internes au dessin : échelle du projet vérifiée par l'utilisateur ; ni vérification physique indépendante ni résultat de conformité {0}.",
    "Ölçek dönüşümü temsil edilebilir aralığın dışında":
        "La conversion d'échelle est hors du domaine représentable",
    "Ölçek katsayısı analiz aralığında temsil edilebilir olmalıdır":
        "Le facteur d'échelle doit être représentable dans le domaine d'analyse",
    "Ölçek katsayısı analiz eşiklerinde temsil edilebilir olmalıdır":
        "Le facteur d'échelle doit être représentable aux seuils d'analyse",
    "Ölçek katsayısı sonlu ve pozitif olmalıdır":
        "Le facteur d'échelle doit être fini et positif",
    "Ölçek çelişkisi saptanmadı; boyut bulguları koşullu ön taramadır, fiziksel eleman sınıfı veya yönetmelik uygunluğu doğrulamaz.":
        "Aucun conflit d'échelle détecté ; les constats de dimensions sont une présélection conditionnelle et ne vérifient ni la classe physique de l'élément ni la conformité réglementaire.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Présélection : le diamètre du contour circulaire vérifié ({0:.1f} {1}) est inférieur à la valeur {2:.1f} {3} donnée par EN 1998-1:2004 5.5.1.2.2 pour les poteaux sismiques primaires de classe de ductilité DCH. La classe physique de l'élément, la classe de ductilité et l'applicabilité de la clause n'ont pas pu être déterminées à partir de cette planche ; ce n'est pas un constat de non-conformité.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Présélection : le diamètre du contour circulaire vérifié ({0:.1f} {1}) est inférieur à la valeur {2:.1f} {3} donnée par TBDY 2018 7.3.1.1 (Règlement parasismique turc des bâtiments) pour les poteaux de haut niveau de ductilité. La classe physique de l'élément, le niveau de ductilité et l'applicabilité de la clause n'ont pas pu être déterminés à partir de cette planche ; ce n'est pas un constat de non-conformité.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Présélection : le petit côté du contour rectangulaire vérifié ({0:.1f} {1}) est inférieur à la valeur {2:.1f} {3} donnée par EN 1998-1:2004 5.5.1.2.2 pour les poteaux sismiques primaires de classe de ductilité DCH. La classe physique de l'élément, la classe de ductilité et l'applicabilité de la clause n'ont pas pu être déterminées à partir de cette planche ; ce n'est pas un constat de non-conformité.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Présélection : le petit côté du contour rectangulaire vérifié ({0:.1f} {1}) est inférieur à la valeur {2:.1f} {3} donnée par TBDY 2018 7.3.1.1 (Règlement parasismique turc des bâtiments) pour les poteaux de haut niveau de ductilité. La classe physique de l'élément, le niveau de ductilité et l'applicabilité de la clause n'ont pas pu être déterminés à partir de cette planche ; ce n'est pas un constat de non-conformité.",
    "Özel ölçek tek fiziksel referansa dayanıyor; bağımsız ikinci referansla tutarlılık kontrolü yok.":
        "L'échelle personnalisée repose sur une seule référence physique ; il n'y a pas de contrôle de cohérence avec une deuxième référence indépendante.",
    "çıkış : {0}":
        "sortie : {0}",
    "ölçülen oran 6.0 ±0.001: tam 6 kabul edildi (TBDY 2018 7.6.1.2 \"en az altı\")":
        "rapport mesuré 6.0 ±0.001 : pris comme exactement 6 (TBDY 2018 7.6.1.2, Règlement parasismique turc des bâtiments: « au moins six »)",
    "özel ölçek: 1 {0} = {1:.12g} ham CAD birimi | durum: {2} | referans: {3} (farklı WCS aralığı: {4}; kaynakların bağımsızlığı doğrulanmadı)":
        "échelle personnalisée : 1 {0} = {1:.12g} unités CAO brutes | état : {2} | références : {3} (portées SCG distinctes : {4} ; indépendance des sources non vérifiée)",
    "İki kaynak sınır çizgisinin ortak boyuna aralığı ve genişliği doğrulanamadı.":
        "La plage longitudinale commune et la largeur des deux lignes de contour source n'ont pas pu être vérifiées.",
    "İsteğe bağlı ACadSharp yan süreci bulunamadı. Araç paketini derleyin veya PAFTA_ACADSHARP_READER ile çalıştırılabilir dosya/DLL yolunu belirtin.":
        "Le programme auxiliaire optionnel ACadSharp est introuvable. Construisez le paquet d'outils ou indiquez le chemin de l'exécutable/de la DLL avec PAFTA_ACADSHARP_READER.",
    "İç içe INSERT geometrisi perde analizine katılmadı":
        "La géométrie d'INSERT imbriqué n'a pas été incluse dans l'analyse des voiles",
    "İç içe INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; geometri dışlandı.":
        "La relation de l'INSERT imbriqué avec la zone d'analyse n'a pas pu être calculée ; la géométrie a été exclue.",
    "… {0} ek okuyucu bildirimi":
        "… {0} autres avis du lecteur",
    "kolon katmanlarında yalnız dört ayrı çizgiden oluşan {0} dikdörtgen var (polyline, daire veya tarama yok); kısa kenar medyanı {1:g} çizim birimi: mm ise {2:g} cm, cm ise {3:g} cm, m ise {4:g} cm. Çizgi dikdörtgenleri birimi tek başına belirlemez; kolonlar sembol olarak çizilmiş de olabilir":
        "les calques des poteaux ne contiennent que {0} rectangles faits de quatre lignes séparées (ni polyligne, ni cercle, ni hachure) ; médiane du petit côté {1:g} unités de dessin : {2:g} cm si mm, {3:g} cm si cm, {4:g} cm si m. Des rectangles de lignes seuls ne déterminent pas l'unité ; les poteaux peuvent aussi être dessinés comme symboles",
    " (hepsi aynı ölçüde)":
        " (tous de même taille)",
    "Aynı katmandaki dikdörtgen kolonların kısa kenar medyanının dörtte birinden küçük {0} daire kolon sayılmadı (işaret noktası veya donatı çizimi gibi); kaynak nesneler korundu.":
        "{0} cercles plus petits que le quart de la médiane du petit côté des poteaux rectangulaires du même calque n'ont pas été comptés comme poteaux (dessinés comme points de repère ou barres) ; les objets source ont été conservés.",
    " Seçili bölgede yeterli kolon etiketi yok; ölçek paftanın tamamındaki kolon etiketlerinden okundu, bölgedeki kolonlar aynı ölçeği doğruluyor.":
        " La zone choisie contient trop peu d'étiquettes de poteaux ; l'échelle a été lue dans les étiquettes de poteaux de toute la planche et les poteaux de la zone la confirment.",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; en/boy oranı {1}; yalnız geometrik aday":
        "Paire de lignes parallèles ouvertes de même longueur sur le calque des voiles ; repère d'élément ({0}) d'écartement correspondant dans la bande ; rapport {1} ; candidat géométrique seulement",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; oran geometrik perde adaylığı için {1}":
        "Paire de lignes parallèles ouvertes de même longueur sur le calque des voiles ; repère d'élément ({0}) d'écartement correspondant dans la bande ; rapport pour un candidat voile géométrique {1}",
    "Perde katmanı perde etiketlerinden seçildi: {0} ({1}/{2} etiket, etiketin iki ölçüsü çizgi çiftiyle eşleşti)":
        "Calque des voiles choisi d'après les repères de voiles : {0} ({1}/{2} repères ; les deux dimensions du repère correspondent à une paire de lignes)",
    "TBDY":
        "TBDY (Règlement parasismique turc des bâtiments)",
    "EN 1998-1":
        "EN 1998-1 (Eurocode 8)",
    'Birim geometriden otomatik {0} seçildi, ancak kolon yazıları başka bir ölçek gösteriyor: {1} ({2} eşleşme). Ölçüler yazılı kesitlerle uyuşmuyor olabilir; bildiğiniz bir ölçüyle doğrulayın.':
        "L'unité a été choisie automatiquement d'après la géométrie : {0}, mais les étiquettes des poteaux indiquent une autre échelle : {1} ({2} correspondances). Les dimensions peuvent ne pas concorder avec les sections écrites ; vérifiez avec une cote connue.",
    'Kolon yazıları paftada birden çok çizim ölçeği gösteriyor. Birim geometriden otomatik {0} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.':
        "Les étiquettes des poteaux indiquent plusieurs échelles de dessin sur cette feuille. L'unité a été choisie automatiquement d'après la géométrie : {0} ; les parties dessinées à une autre échelle sont mal mesurées. Sélectionnez un seul plan comme zone d'analyse.",
    'Aday, bütün başlıkları kesit ya da görünüş adı olan bir çizimin içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        "Le candidat se trouve dans un dessin dont tous les titres désignent une coupe ou une élévation ; il n'a pas été confirmé comme poutre du plan d'étage. La géométrie source n'a pas été supprimée.",
    'Aday, kot işaretleri yükseklikleriyle orantılı duran bir düşey görünüşün (kesit ya da cephe) içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        "Le candidat se trouve dans une vue verticale (coupe ou élévation) dont les cotes de niveau sont placées à des hauteurs proportionnelles à leurs valeurs ; il n'a pas été confirmé comme poutre du plan d'étage. La géométrie source n'a pas été supprimée.",
    '{0} nesnenin uzunluğu sıfır ya da sonlu olmayan ekstrüzyon vektörü (0, 0, 1) kabul edildi; kaynak dosya değiştirilmedi':
        "Le vecteur d'extrusion de longueur nulle ou non fini de {0} entités a été pris égal à (0, 0, 1) ; le fichier source n'a pas été modifié",
    'Görünmez işaretli {0} nesne analiz dışında bırakıldı ve hiçbir eleman sayımına katılmadı':
        "{0} objets marqués invisibles ont été exclus de l'analyse et n'entrent dans aucun décompte d'éléments",
    'Blok kırpma (XCLIP) sınırının tamamen dışında kalan kolon geometrisi çizimde görünmez; sayılmadı.':
        "La géométrie de poteau située entièrement hors de la limite de délimitation du bloc (XCLIP) n'est pas visible dans le dessin ; elle n'a pas été comptée.",
    'Kolon geometrisi blok kırpma (XCLIP) sınırını kesiyor; görünen kısmı belirsiz olduğundan kolon olarak sayılmadı.':
        "La géométrie du poteau coupe la limite de délimitation du bloc (XCLIP) ; sa partie visible est incertaine, elle n'a donc pas été comptée comme poteau.",
    'Blok kırpma (XCLIP) sınırı güvenilir biçimde çözülemedi; bu bloktaki geometri için kesin kolon sonucu üretilmedi.':
        "La limite de délimitation du bloc (XCLIP) n'a pas pu être résolue de façon fiable ; aucun résultat de poteau certain n'a été produit pour la géométrie de ce bloc.",
    "Hükmün kaynağı ve sayısı birincil metinden doğrulanmadı; kontrol etkin değil.":
        "La source et la valeur de la clause n'ont pas été vérifiées dans un texte primaire ; la vérification n'est pas active.",
    "Profil, deprem tasarım hükümlerinin bu ülkede uygulanmadığını belirtiyor.":
        "Le profil indique que les règles de conception parasismique ne sont pas appliquées dans ce pays.",
    "Hüküm {0} için; eleman sınıfı {1}.":
        "La clause vise {0} ; la classe de l'élément est {1}.",
    "Hüküm bu geometri türü için değil ({0}).":
        "La clause ne vise pas ce type de géométrie ({0}).",
    "Hüküm {0} = {1} için; verilen değer {2}.":
        "La clause s'applique pour {0} = {1} ; la valeur donnée est {2}.",
    "Eksik girdi: {0}.":
        "Donnée manquante : {0}.",
    "Plan kesitindeki ölçünün eşikle karşılaştırılmasıdır; yönetmelik uygunluk kararı değildir.":
        "Comparaison de la dimension de la section en plan avec le seuil ; ce n'est pas une décision de conformité réglementaire.",
    "Geometrik ön taramadır: SCA yönetmelik uygunluk kararı vermez, statik hesap yapmaz.":
        "Pré-contrôle géométrique : SCA ne décide pas de la conformité réglementaire et n'effectue pas de calcul de structure.",
    "Düşey elemanlar {0} ayrık çizim kümesinde toplanıyor (eleman adetleri: {1}). Sayım bütün kümeleri kapsar; tek bir kat planı bekleniyorsa bölge seçerek yeniden analiz edin.":
        "Les éléments verticaux forment {0} groupes de dessin séparés (nombre d'éléments : {1}). Le décompte couvre tous les groupes ; si un seul plan d'étage est attendu, sélectionnez une zone et relancez l'analyse.",
    "Küme {0} ile küme {1} aynı eleman düzenini farklı ölçekte gösteriyor (ölçek oranı {2}): bir plan ile büyütülmüş ya da küçültülmüş kopyası olabilir. Eleman silinmedi; iki küme de sayıma dahildir.":
        "Le groupe {0} et le groupe {1} montrent la même disposition d'éléments à des échelles différentes (rapport d'échelle {2}) : peut-être un plan et sa copie agrandie ou réduite. Aucun élément n'a été supprimé ; les deux groupes sont comptés.",
    "Aynı eleman düzeni {0} kümede aynı ölçekte tekrarlanıyor (kümeler: {1}; küme başına {2} eleman). Ayrı çizilmiş kat planları, aynı planın kopyaları ya da tek yapının eş blokları olabilir. Eleman silinmedi; bütün kümeler sayıma dahildir.":
        "La même disposition d'éléments se répète à la même échelle dans {0} groupes (groupes : {1} ; {2} éléments chacun). Il peut s'agir de plans d'étage dessinés séparément, de copies d'un même plan ou de blocs identiques d'un même bâtiment. Aucun élément n'a été supprimé ; tous les groupes sont comptés.",
    "{0} düşey elemanı öbürlerinden ayıran boşluk ayrım eşiğinin tam üstünde (boşluk {1}, eşik {2} çizim birimi): sayısal hata payı içinde karar verilemedi. Elemanlar aynı kümede bırakıldı.":
        "L'écart qui sépare {0} éléments verticaux des autres se trouve exactement sur le seuil de séparation (écart {1}, seuil {2} unités de dessin) : aucune décision n'était possible dans la marge d'arrondi. Les éléments sont restés dans le même groupe.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitin kenar oranıyla ({3}) uyuşmuyor. Etiket ile eleman ilişkisi yakınlığa dayanır; geometri değiştirilmedi.":
        "L'étiquette de section \"{0}\" ({1}/{2}) ne correspond pas au rapport des côtés de la section dessinée ({3}). L'étiquette est liée à l'élément par proximité ; la géométrie n'a pas été modifiée.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitle ({3}/{4} çizim birimi) aynı oranda ama farklı büyüklükte: kesit, çizimin uyumlu etiketlerine göre {5} kat çizilmiş. Büyütülmüş ya da küçültülmüş bir detay olabilir; etiket ile eleman ilişkisi yakınlığa dayanır, geometri değiştirilmedi.":
        "L'étiquette de section \"{0}\" ({1}/{2}) a les mêmes proportions que la section dessinée ({3}/{4} unités de dessin) mais une autre taille : la section est dessinée {5} fois la taille qu'impliquent les étiquettes concordantes du dessin. Il peut s'agir d'un détail agrandi ou réduit ; le lien entre l'étiquette et l'élément repose sur la proximité, la géométrie n'a pas été modifiée.",
    " Çizimde blok içine yazılmış {0} kesit etiketi var; etiketten ölçek önerisi blok içindeki yazıları kullanmaz (desteklenmiyor), bu yüzden etiketlerden ölçek önerilemedi.":
        " Le dessin contient {0} étiquettes de section écrites dans des blocs ; la suggestion d'échelle à partir des étiquettes n'utilise pas les textes situés dans les blocs (non pris en charge), aucune échelle n'a donc pu être suggérée à partir des étiquettes.",
    "{0} kesit etiketi yanındaki elemanın kesitiyle uyuşmuyor, ancak bu kodların ({1}) tespit edilen elemanlara ait olduğu gösterilemedi: etiketlerin ait olduğu elemanlar tespit edilmemiş olabilir. Hiçbir eleman adlandırılmadı.":
        "{0} étiquettes de section ne concordent pas avec la section de l'élément voisin, mais il n'a pas pu être montré que ces codes ({1}) appartiennent à des éléments détectés : les éléments qu'ils décrivent n'ont peut-être pas été détectés. Aucun élément n'a été désigné.",
    "{0} kesit etiketi çizilen ölçülerden ortak bir çarpanla ayrılıyor (etiket cm / çizim birimi = {1}; seçili birime göre beklenen {2}). Birim ya da ölçek seçimi ya da etiketler hatalı olabilir.":
        "{0} étiquettes de section s'écartent des dimensions dessinées d'un facteur commun (cm d'étiquette par unité de dessin = {1} ; attendu {2} pour l'unité choisie). Le choix de l'unité ou de l'échelle, ou les étiquettes, peuvent être erronés.",
    "Aynı düşey eleman konturu birden çok kez çizilmiş: konturlar çizim toleransı içinde çakışıyor. Eleman silinmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Le même contour d'élément vertical est dessiné plusieurs fois : les contours coïncident dans la tolérance de dessin. Aucun élément n'a été supprimé ; chaque contour reste un candidat distinct dans le décompte.",
    "Düşey eleman konturları planda üst üste biniyor (kaydırılmış ya da döndürülmüş aynı kontur, iç içe ya da kısmen örtüşen konturlar). Eleman silinmedi ya da birleştirilmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Des contours d'éléments verticaux se chevauchent en plan (même contour décalé ou tourné, contour à l'intérieur d'un autre ou contours qui se chevauchent en partie). Aucun élément n'a été supprimé ni fusionné ; chaque contour reste un candidat distinct dans le décompte.",
    "{0} düşey eleman adayının {1} tanesi {2} grupta üst üste biniyor. Adaylar en az {3}, en çok {0} ayrı elemanı gösterir; sayım satırları aday sayısını verir.":
        "{1} des {0} candidats d'éléments verticaux se chevauchent en {2} groupes. Les candidats représentent au moins {3} et au plus {0} éléments distincts ; les lignes de décompte donnent le nombre de candidats.",
    "{0} düşey eleman çiftinin planda örtüşüp örtüşmediği karara bağlanamadı (konturu doğrulanmayan eleman: {1}; tolerans elemandan büyük: {2}; derinlik belirlenemedi: {3}). Bu çiftler sayım aralığına katılmadı.":
        "Pour {0} paires d'éléments verticaux, il n'a pas pu être décidé si elles se chevauchent en plan (élément sans contour vérifié : {1} ; tolérance plus grande que l'élément : {2} ; profondeur non déterminée : {3}). Ces paires n'entrent pas dans l'intervalle de décompte.",
    'Kolon katmanında ({0}) perde oranında {1} açık çizgi çifti bulundu; etiket okunmadan, yalnız geometriyle perde adayı sayıldı':
        "{1} paires de lignes ouvertes au rapport d'un voile ont été trouvées sur le calque des poteaux ({0}) ; elles sont comptées comme voiles candidats par la seule géométrie, sans lecture d'étiquette",
    'Kolon katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        "Deux lignes de face parallèles sur le calque des poteaux : leur écart est une épaisseur de voile, leur longueur commune a un rapport de voile et une extrémité s'appuie sur un élément vertical ; sans étiquette, voile candidat géométrique seulement, type d'ouvrage/conformité non vérifiés",
    'Kolon kalemiyle çizilmiş kiriş katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        "Deux lignes de face parallèles sur un calque de poutres tracé avec la plume des poteaux : leur écart est une épaisseur de voile, leur longueur commune a un rapport de voile et une extrémité s'appuie sur un élément vertical ; sans étiquette, simple candidat voile géométrique, type de structure/conformité réglementaire non vérifiés",
    'Kiriş katmanı {0} kolon konturlarıyla aynı kalemle (renk ve çizgi kalınlığı) çizilmiş, öbür kiriş katmanı daha ince: bu katmanda perde oranındaki {1} çizgi çifti etiket okunmadan perde adayı sayıldı, bunlardan çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        "Le calque de poutres {0} est tracé avec la plume des contours de poteaux (couleur et épaisseur de trait), l'autre calque de poutres avec une plume plus fine : {1} paires de lignes au rapport de voile sur ce calque ont été comptées comme candidats voiles sans lire d'étiquette, et les {2} candidats poutres qui en résultaient ont été retirés de la liste des poutres",
    'Kolon katmanı adıyla bulunamadı; kesit ölçüsündeki kapalı konturların çoğu {0} katmanında ({1}/{2}). Bu katman kolon katmanı olarak okundu; etiket kullanılmadı.':
        "Aucun calque de poteau trouvé par son nom ; la plupart des contours fermés de taille de section sont sur le calque {0} ({1}/{2}). Ce calque a été lu comme calque des poteaux ; aucune étiquette n'a été utilisée.",
    'Kiriş katmanı adıyla bulunamadı; kolonlara dayanan çizgilerin çoğu {0} katmanında ({1}/{2}). Bu katman kiriş katmanı olarak okundu; etiket kullanılmadı.':
        "Aucun calque de poutre trouvé par son nom ; la plupart des lignes aboutissant aux poteaux sont sur le calque {0} ({1}/{2}). Ce calque a été lu comme calque des poutres ; aucune étiquette n'a été utilisée.",
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığı ve ortak boyu perde oranında; kiriş de perde de olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        "Deux lignes de face parallèles s'appuyant sur un poteau : leur écart est une épaisseur de voile et leur longueur commune est dans le rapport d'un voile ; il peut s'agir d'une poutre ou d'un voile. Aucun indice ne les distingue (étiquette de poutre, type de ligne interrompu ou plume différente des poteaux) ; aucun rôle définitif attribué",
    '{0} kiriş adayı kesilmiş düşey eleman biçiminde (kolona dayanan, perde kalınlığında iki paralel yüz) ve kirişi düşey elemandan ayıran kanıt yok: güvenilir kiriş listesinden belirsize alındı, iki yorum da raporda':
        "{0} candidats poutres ont la forme d'un élément vertical coupé (deux faces parallèles s'appuyant sur un poteau, à une épaisseur de voile) et rien ne distingue poutre et élément vertical : retirés de la liste des poutres fiables vers incertain, les deux lectures figurent dans le rapport",
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığında, ortak boyu perde oranının altında; kiriş de kesilmiş kısa bir düşey eleman da olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        "Deux lignes de face parallèles s'appuyant sur un poteau : leur écart est une épaisseur de voile, leur longueur commune est sous le rapport d'un voile ; il peut s'agir d'une poutre ou d'un court élément vertical coupé. Aucun indice ne les distingue (étiquette de poutre, type de ligne interrompu ou plume différente des poteaux) ; aucun rôle définitif attribué",
    'Yerel mimari plan bağlamı: eleman, mahal adları olan ve statik plan başlığı taşımayan bir plan bölgesinde; kendi eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        "Contexte local de plan d'architecte : l'élément se trouve dans une zone de plan avec des noms de pièces et sans titre de plan de structure ; il n'a pas d'étiquette propre ; non vérifié comme élément porteur",
    'Karışık çizimde {0} plan bölgesi mimari plan görünüyor (mahal adları var, statik plan başlığı yok): bu bölgelerdeki etiketsiz {1} düşey ve {2} kiriş adayı belirsiz bırakıldı, silinmedi':
        "Dans un dessin mixte, {0} zones de plan ressemblent à des plans d'architecte (noms de pièces, pas de titre de plan de structure) : {1} éléments verticaux et {2} candidats poutres non étiquetés y restent incertains, non supprimés",
    '{0} düşey eleman hiçbir plan bölgesine düşmüyor; bağlamı bilinmiyor, sınıfı değiştirilmedi, kaynak çizimle inceleyin':
        '{0} éléments verticaux ne se trouvent dans aucune zone de plan ; leur contexte est inconnu, leur classe est inchangée ; vérifiez-les sur le dessin source',
    'Oy {0}/{1}; başka katmanları gösteren balonlar da var ({2}): aksları kaynak çizimle karşılaştırın.':
        "Votes {0}/{1} ; certaines bulles désignent d'autres calques ({2}) : comparez les axes avec le dessin source.",
    'Aks balonlarından çıkan çizgiler birden çok katmanı gösteriyor ({0}); hiçbiri oyların yeterli payını almadı. Aks katmanı seçilmedi, bilinmiyor.':
        "Les lignes partant des bulles d'axe désignent plusieurs calques ({0}) ; aucun n'a obtenu une part suffisante des votes. Aucun calque d'axes choisi, il est inconnu.",
    "Aks balonları '{0}' katmanını gösteriyor, ancak çizimin bütün geometrisi bu tek katmanda; aks çizgileri kolon, perde ve kiriş çizgilerinden katman adıyla ayrılamıyor. Aks katmanı seçilmedi, bilinmiyor.":
        "Les bulles d'axe désignent le calque '{0}', mais tout le dessin est sur ce seul calque ; les lignes d'axe ne peuvent pas être distinguées des lignes de poteaux, voiles et poutres par le nom de calque. Aucun calque d'axes n'a été retenu ; il est inconnu.",
    'Perde katmanı bilinmiyor: rolü adından anlaşılmayan bir katmanda perde kalınlığında ve perde oranında bir geometri var ve bir taşıyıcı çizgiye ya da düşey elemana dayanıyor. Mimari duvar da aynı geometriyi verir; perde sayılmadı, insan denetimi gerekir':
        'Calque des voiles inconnu : sur un calque dont le nom ne donne aucun rôle se trouve une géométrie à épaisseur et rapport de voile, appuyée sur une ligne porteuse ou un élément vertical. Un mur architectural donne la même géométrie ; non compté comme voile, contrôle humain requis',
    'Perde katmanı adıyla bulunamadı; {0} katmanında perde geometrisinde {1} çizgi çifti var. Mimari duvardan ayrılamadığı için perde sayılmadı, belirsiz aday olarak listelendi':
        'Aucun calque de voiles trouvé par son nom ; le calque {0} contient {1} paires de lignes à géométrie de voile. Indiscernables de murs architecturaux, elles ne sont pas comptées comme voiles et sont listées comme candidats indécis',
    "Paftada kalıp planı başlığı yok, ancak {0} kiriş etiketi etikette yazan genişlikteki paralel çizgi çiftlerinin arasında duruyor; pafta detaylarla birlikte bir kalıp planı içeriyor olarak değerlendirildi.":
        "La feuille n'a pas de titre de plan de coffrage, mais {0} étiquettes de poutre se trouvent entre des paires de lignes parallèles espacées de la largeur indiquée ; la feuille a été considérée comme contenant un plan de coffrage avec des détails.",
    "Kiriş katmanı adıyla bulunamadı; {0} katmanında kolonlara dayanan kiriş yüzü çiftleri var ve {1}/{2} kiriş etiketi bu katmandaki, etikette yazan genişlikteki çizgi çiftlerinin arasında duruyor. İki bağımsız gözlem aynı katmanı gösterdiği için bu katman kiriş katmanı olarak okundu.":
        "Aucun calque de poutres trouvé par son nom ; le calque {0} contient des paires de faces de poutre aboutissant aux poteaux, et {1}/{2} étiquettes de poutre se trouvent entre des paires de lignes de ce calque espacées de la largeur indiquée. Deux observations indépendantes désignent le même calque ; il a été lu comme calque des poutres.",
    "Kolon-kiriş ağı dışında: kiriş ekseni ne bir düşey elemana ne de ona bağlı bir kirişe ulaşıyor; kesit, donatı veya birleşim detayı çizgisi olabilir. Silinmedi, plan kirişi olarak doğrulanmadı":
        "Hors du réseau poteaux-poutres : l'axe de la poutre n'atteint ni un élément vertical ni une poutre qui y est reliée ; il peut s'agir d'une ligne de coupe, de ferraillage ou de détail de nœud. Non supprimé, non vérifié comme poutre de plan",
    "{0} kiriş adayı kolon-kiriş ağının dışında (kiriş ekseni bir düşey elemana ya da ona bağlı bir kirişe ulaşmıyor); bunların {1} tanesi güvenilir sayılmıyordu, artık belirsiz. Kesit ve detay çizgisi olabilirler; silinmedi.":
        "{0} candidats poutres sont hors du réseau poteaux-poutres (l'axe n'atteint aucun élément vertical ni aucune poutre qui y est reliée) ; {1} d'entre eux étaient comptés comme fiables et sont maintenant incertains. Il peut s'agir de lignes de coupe et de détail ; non supprimés.",
    "Kolon-kiriş ağında, iki ucu da bir düşey elemana veya güvenilir bir ağ kirişine dayanan çift yüzlü aday; detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "Dans le réseau poteaux-poutres, un candidat à deux faces dont les deux extrémités reposent sur un élément vertical ou une poutre fiable du réseau ; l'heuristique de contexte de détail a été pesée contre cette preuve et le candidat a été accepté comme poutre géométrique",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; iki ucu da kolona veya güvenilir bir kirişe dayandığı için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} candidats poutres à deux faces étaient restés incertains à cause d'une heuristique de contexte de détail ; leurs deux extrémités reposant sur un poteau ou une poutre fiable, ils ont été acceptés comme poutres géométriques (la raison antérieure est conservée).",
    "Kolon-kiriş ağında, her ucu bir düşey elemana, güvenilir bir ağ kirişine veya aynı koşulu sağlayan başka bir çift yüzlü adaya birleşimle dayanan aday; adayların oluşturduğu grup birbirinden ayrı iki mesnet noktasına oturuyor (kolonsuz köşede birbirine dayanan kirişler). Detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "Dans le réseau poteaux-poutres, un candidat dont chaque extrémité repose, par un assemblage, sur un élément vertical, une poutre fiable du réseau ou un autre candidat à deux faces remplissant la même condition ; le groupe formé par les candidats repose sur deux points d'appui distincts (poutres se portant l'une l'autre à un angle sans poteau). L'heuristique de contexte de détail a été pesée contre cette preuve et le candidat a été accepté comme poutre géométrique",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; kolonsuz köşede birbirine dayandıkları ve grupları birbirinden ayrı iki mesnet noktasına (kolon veya güvenilir kiriş) oturduğu için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} candidats poutres à deux faces étaient restés incertains à cause d'une heuristique de contexte de détail ; comme ils se portent l'un l'autre à un angle sans poteau et que leur groupe repose sur deux points d'appui distincts (poteau ou poutre fiable), ils ont été acceptés comme poutres géométriques (la raison antérieure est conservée).",
    "Kolon katmanı dışında, kolon boyutunda ve bir kiriş çiftinin bittiği {0} daire yuvarlak kolon adayı olarak okundu (katman: {1}). Katman adı ve etiket kullanılmadı.":
        "{0} cercles de taille de poteau hors du calque des poteaux, où aboutit une paire de faces de poutre, ont été lus comme candidats poteaux circulaires (calque : {1}). Noms de calques et étiquettes non utilisés.",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): perde oranını ({1}) sağlayan kollar kesit alanının yarısından fazlasını oluşturuyor; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Contour mesuré par ses branches perpendiculaires dans son propre repère ({0} branches) : les branches qui satisfont le rapport de voile ({1}) couvrent plus de la moitié de la section ; voile candidat géométrique seulement, type structurel/conformité non vérifiés",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): hiçbir kol ve konturun kendi boyutları uzun kesit oranına ulaşmıyor; kolon adayıdır, yapı türü doğrulanmadı":
        "Contour mesuré par ses branches perpendiculaires dans son propre repère ({0} branches) : ni une branche ni l'étendue du contour n'atteint le rapport d'une section allongée ; poteau candidat, type structurel non vérifié",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol), ancak bir kolun kalınlığı ölçülen çizim kaymasından küçük; sınıf verilmedi":
        "Contour mesuré par ses branches perpendiculaires dans son propre repère ({0} branches), mais une branche est plus mince que le décalage de dessin mesuré ; aucune classe attribuée",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): uzun ya da perde oranına ulaşabilen kol var, ancak perde oranını kesin sağlayan kollar kesitin yarısını oluşturmuyor; kolon/perde türü için ek kanıt gerekli":
        "Contour mesuré par ses branches perpendiculaires dans son propre repère ({0} branches) : une branche peut atteindre le rapport d'une section allongée ou d'un voile, mais les branches qui satisfont sûrement le rapport de voile ne couvrent pas la moitié de la section ; d'autres indices sont nécessaires pour le type poteau/voile",
    "Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamaz. Birim geometriden otomatik {1} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.":
        "Un titre de dessin de la feuille indique plus d'une échelle de dessin ({0}) ; une seule échelle ne peut pas s'appliquer à toute la feuille. L'unité {1} a été choisie automatiquement d'après la géométrie ; les dimensions des parties dessinées à une autre échelle sont mal lues. Sélectionnez un seul plan comme zone d'analyse.",
    " Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamayacağı için kolon etiketlerinden ölçek önerilmedi.":
        " Un titre de dessin de la feuille indique plus d'une échelle de dessin ({0}) ; une seule échelle ne peut pas s'appliquer à toute la feuille, aucune échelle n'a donc été proposée à partir des étiquettes de poteaux.",
    'Bir veya daha fazla analiz adımı beklenmeyen bir hata nedeniyle atlandı; bu adımlara bağlı uyarılar ve sınıflandırmalar eksik olabilir. Sonuçları elle doğrulayın.':
        "Une ou plusieurs étapes de l'analyse ont été ignorées à cause d'une erreur inattendue ; des avertissements et des classifications qui en dépendent peuvent manquer. Vérifiez les résultats manuellement.",
}
