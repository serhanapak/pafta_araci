"""Engine messages, Turkish source text -> es.

Translated from the technical-English catalogue (pafta/dil_en.py); terms follow
docs/terim_sozlugu.md. Codes and field names stay untranslated. Not yet reviewed
by a native-speaking engineer.
"""

ES = {
    ' Kolon etiketleri bir ölçek gösteriyor, ancak bu önerinin güvenlik denetimlerinden biri çalıştırılamadı; doğrulanmamış ölçek önerilmedi.':
        ' Las etiquetas de pilares indican una escala, pero uno de los controles de seguridad de esta propuesta no pudo ejecutarse; no se propuso una escala no verificada.',
    'Aks katmanı adıyla bulunamadı; etiketli aks balonlarından çıkan çizgiler {0} katmanını gösteriyor ({1} balon). Bu katman aks katmanı olarak okundu.':
        'No se encontró ninguna capa de ejes por su nombre; las líneas que salen de los globos de eje etiquetados señalan la capa {0} ({1} globos). Esa capa se ha leído como capa de ejes.',
    'Analiz edilen çizimde mahal adları ({0}) ile yapısal eleman etiketleri birlikte bulunuyor: mimari ve statik çizim üst üste olabilir. Eleman sınıfları değiştirilmedi; adayları kaynak çizimle karşılaştırın.':
        'El dibujo analizado contiene nombres de estancias ({0}) junto con etiquetas de elementos estructurales: un dibujo de arquitectura y uno de estructura pueden superponerse. Las clases de los elementos no se han modificado; compare los candidatos con el dibujo de origen.',
    'Mimari plan bağlamı: çizimde mahal adları var, statik plan başlığı ve kaynak eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        'Contexto de planta de arquitectura: el dibujo contiene nombres de estancias, ningún título de plano estructural y ninguna etiqueta de elemento del origen; no verificado como elemento portante',
    'Analiz edilen çizim mimari plan görünüyor (mahal adları: {0}; statik plan başlığı ve eleman etiketi yok). Bulunan {1} düşey ve {2} kiriş geometrisi belirsiz aday olarak bırakıldı; taşıyıcı eleman sayılmadı. Statik kalıp planını analiz bölgesi olarak seçin.':
        'El dibujo analizado parece una planta de arquitectura (nombres de estancias: {0}; sin título de plano estructural ni etiqueta de elemento). Las {1} geometrías verticales y {2} geometrías de viga encontradas quedan como candidatos inciertos; ninguna se ha contado como elemento portante. Seleccione el plano de encofrado como región de análisis.',
    'Perde etiketleri kolon katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı':
        'Las etiquetas de muro señalan pares de líneas en la capa de pilares ({0}): {1} pares etiquetados contados como muros candidatos',
    'Perde etiketleri kiriş katmanındaki çizgi çiftlerini gösteriyor ({0}): {1} etiketli çift perde adayı sayıldı, bu çiftlerden çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        'Las etiquetas de muro señalan pares de líneas en la capa de vigas ({0}): {1} pares etiquetados se contaron como muros candidatos; las {2} vigas candidatas formadas por estos pares se retiraron de la lista de vigas',
    'Perde etiketi {0}: iki ölçüsü kiriş katmanındaki bir çizgi çiftiyle eşleşti; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Etiqueta de muro {0}: sus dos dimensiones coinciden con un par de líneas de la capa de vigas; solo muro candidato geométrico, tipo estructural/cumplimiento normativo no verificados',
    " Aynı aks etiketi kaynak çizimde {0} ayrı kapalı çevrimde tekrar ediyor.":
        " La misma etiqueta de eje se repite en {0} lazos cerrados distintos del dibujo de origen.",
    " Ayrıca paftanın başlıkları bunun bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'); SCA kat kalıp planlarını analiz eder.":
        " Los títulos del plano también indican un plano de detalle/cuadro/replanteo en lugar de una planta de encofrado (p. ej. '{0}'); SCA analiza plantas de encofrado.",
    " Kolon etiketleri ölçeği gösteriyor: {0}, kolon katmanı '{1}' ({2} kolon, ör. {3}). Onaylarsanız bu ölçek kalibrasyon olarak kullanılır.":
        " Las etiquetas de pilares indican una escala: {0}, capa de pilares '{1}' ({2} pilares, p. ej. {3}). Si la confirma, esta escala se usa como calibración.",
    " Yaklaşık bbox kısa kenarı: {0:.1f} {1}.":
        " Lado corto aproximado del rectángulo envolvente: {0:.1f} {1}.",
    " Ölçülen geometri '{0}' birimini gösteriyor; çizimi tanıyorsanız bu birimi seçebilirsiniz.":
        " La geometría medida indica la unidad '{0}'; si conoce el dibujo, puede elegir esta unidad.",
    "(sssetfirst nil {0})":
        "(sssetfirst nil {0})",
    ". Güvenli analiz için kullanıcı birimi açıkça seçmeli.":
        ". Para un análisis seguro, el usuario debe elegir la unidad explícitamente.",
    "0–360° dışı dönüş açısı":
        "inserciones con ángulo de rotación fuera de 0–360°",
    "1/{0} (çizim birimi {1})":
        "1/{0} (unidad de dibujo {1})",
    "3 köşeden az polyline analiz dışında bırakıldı ({0} köşe)":
        "polilínea con menos de 3 vértices excluida del análisis ({0} vértices)",
    "3D POLYLINE kiriş sınırı bu analizde güvenle ölçülmedi; kaynak geometri korundu.":
        "Un contorno de viga POLYLINE 3D no se midió de forma fiable en este análisis; se conservó la geometría de origen.",
    "4 veya altında (EN 1998-1:2004 5.1.2)":
        "como máximo 4 (EN 1998-1:2004 5.1.2)",
    "4'ten büyük (EN 1998-1:2004 5.1.2)":
        "mayor que 4 (EN 1998-1:2004 5.1.2)",
    "6'nın altında":
        "menor que 6",
    "ACadSharp DWG dönüştürmesi güvenli biçimde tamamlanmadı (exit={0}).":
        "La conversión DWG con ACadSharp no terminó de forma segura (exit={0}).",
    "ACadSharp DXF çıktısı ezdxf tarafından okunamadı: {0}":
        "ezdxf no pudo leer la salida DXF de ACadSharp: {0}",
    "ACadSharp birim başlığı tutarsız: DWG INSUNITS={0}, üretilen DXF INSUNITS={1}; analiz yapılmadı.":
        "Cabecera de unidades de ACadSharp incoherente: DWG INSUNITS={0}, DXF generado INSUNITS={1}; no se realizó ningún análisis.",
    "ACadSharp dönüşüm raporu başarılı olsa da geçerli çıktı dosyası yok":
        "El informe de conversión de ACadSharp indica éxito pero no existe un archivo de salida válido",
    "ACadSharp dönüşümünde modelspace geometrik nesne türü sayısı azaldı veya blok geometrik envanteri azaldı; çıktı analiz için reddedildi. Modelspace/blok tür-adet eşleşmesi tam geometrik eşdeğerlik kanıtlamaz. ":
        "En la conversión con ACadSharp disminuyó el número de un tipo de entidad geométrica del espacio modelo o el inventario geométrico de los bloques; la salida se rechazó para el análisis. Números de tipos iguales no prueban una equivalencia geométrica completa. ",
    "ACadSharp yan süreci DLL olarak bulundu ancak .NET 10 runtime bulunamadı":
        "Se encontró el programa auxiliar ACadSharp como DLL, pero no se encontró el entorno .NET 10",
    "ACadSharp yan süreci eski veya tutarsız envanter protokolü üretti; tür bazlı kaynak/çıktı karşılaştırması yapılamadığı için dönüşüm reddedildi: ":
        "El programa auxiliar ACadSharp produjo un protocolo de inventario obsoleto o incoherente; no fue posible comparar origen y salida por tipo, así que se rechazó la conversión: ",
    "ACadSharp yan süreci çalıştırılabilir değil: {0}":
        "El programa auxiliar ACadSharp no es ejecutable: {0}",
    "ACadSharp yan süreci çalıştırılamadı: {0}":
        "No se pudo ejecutar el programa auxiliar ACadSharp: {0}",
    "ACadSharp yan süreç sonucu okunamadı: {0}":
        "No se pudo leer el resultado del programa auxiliar ACadSharp: {0}",
    "ACadSharp {0} türünde {1} bildirim üretti; örnek: {2}":
        "ACadSharp emitió {1} avisos de tipo {0}; ejemplo: {2}",
    "Aday aralığı, aynı analiz katmanında benzer uzunluk/örtüşme taşıyan çoklu paralel kaynak çizgiler arasında tekrarlanıyor. Bu çizim dokusu ana kirişten çok tekrarlı dar geometriyi destekliyor; tek başına nervür veya fiziksel eleman doğrulaması değildir.":
        "La separación del candidato se repite entre varias líneas de origen paralelas de longitud/solape similares en la misma capa de análisis. Esta textura de dibujo apunta a una geometría estrecha repetitiva más que a una viga principal; por sí sola no verifica un nervio ni un elemento físico.",
    "Aday kaynak topolojisiyle aks-balonu sembolü olarak ayrıldı; KZ kiriş etiketi eşleştirmesi uygulanmadı.":
        "El candidato se separó como símbolo de burbuja de eje según su topología de origen; no se aplicó la asociación con etiquetas de viga KZ.",
    "Aday sınırlarından biri üç kenarlı HATCH yoluyla çakışıyor/aynı köşeyi paylaşıyor (çevrimin kapalı olup olmadığı ayrıca kaydedildi) ve aynı yerel bölgede birden çok çaplı donatı notu bulunuyor. Bu birleşik kaynak kanıtı ana plan kirişi kararını desteklemiyor; detayın kesin mühendislik alt türü belirsizdir.":
        "Un contorno del candidato coincide con un recorrido HATCH de tres lados o comparte su vértice (si el lazo es cerrado se anotó aparte), y en la misma zona hay varias notas de armadura con diámetro. Este conjunto de indicios no respalda una viga principal de la planta; el subtipo técnico exacto del detalle es incierto.",
    "Aday sınırına düzenli aralıklı, yaklaşık dik riser çizgileri bağlanıyor ve yakın kaynak metin/ölçü merdiven bağlamını destekliyor. Geometri merdivenle ilişkili inceleme adayıdır; taşıyıcı işlevi ve normal kat kirişi olduğu doğrulanmadı.":
        "Líneas de contrahuella regularmente espaciadas y aproximadamente perpendiculares se unen al contorno del candidato, y textos/cotas de origen cercanos indican un contexto de escalera. La geometría es un candidato a revisar relacionado con la escalera; no se verificó su función portante ni que sea una viga de planta ordinaria.",
    "Aday çizgisine paralel ikinci kaynak çizgi yüksek örtüşmeyle devam ediyor; iki çizgi de aynı yönde dönen, birbirine paralel ve aralık boyunca uzayan köşe kollarına bağlanıyor. Bu çoklu çevre konturu kanıtıdır; çizgilerin mimari işlevi veya taşıyıcı kiriş olup olmadığı tek başına belirlenemez.":
        "Una segunda línea de origen paralela sigue a la línea candidata con un solape alto; ambas líneas se unen a retornos de esquina orientados en el mismo sentido, paralelos entre sí y a lo largo de la luz. Es un indicio de contorno múltiple; por sí solo no permite saber si son líneas arquitectónicas o una viga portante.",
    "Adayın kaynak çift geometrisi veya kaynak handle'ları doğrulanamadı; kaynak KZ ilişkisi kurulmadı.":
        "No se verificaron el par de líneas de origen ni los handles de origen del candidato; no se estableció ninguna relación con una etiqueta KZ de origen.",
    "Aks balonu bloğundaki halka/radyal çizgiler anotasyon geometrisi olarak ayrıldı; aks çizgisi sayılmadı.":
        "Los anillos/líneas radiales del bloque de burbuja de eje se separaron como geometría de anotación; no se contaron como ejes.",
    "Aks etiketi kiriş etiketi olarak kullanılmadı.":
        "La etiqueta de eje no se usó como etiqueta de viga.",
    "Aks içerebilecek INSERT bloğu bulunamadı.":
        "No se encontró ningún bloque INSERT que pueda contener ejes.",
    "Aks içerebilecek INSERT geçersiz veya sıfıra yakın ölçek nedeniyle okunmadı.":
        "Un INSERT que podría contener ejes no se leyó por tener una escala no válida o casi nula.",
    "Aks için seçilen kaynak katmanı kolon, kiriş veya perde analizinde de kullanılıyor; bu katmandaki çizgi grupları kaynak aks sayılmadı.":
        "La capa de origen elegida para los ejes también se usa en el análisis de pilares, vigas o muros; los grupos de líneas de esta capa no se contaron como ejes de origen.",
    "Aks referansları hazırlanırken analiz iptal edildi":
        "Análisis cancelado durante la preparación de las referencias de ejes",
    "Aks üretimi için kolon merkezi bulunamadı":
        "No se encontró ningún centro de pilar para generar los ejes",
    "Analiz birimi kullanıcı tarafından seçildi; geometrik aday {0}, DXF başlık birimi {1}. Bu kanıtlar fiziksel birimi bağımsız doğrulamaz.":
        "La unidad de análisis la eligió el usuario; candidato geométrico {0}, unidad de la cabecera DXF {1}. Este indicio no verifica la unidad física de forma independiente.",
    "Analiz birimi kullanıcı tarafından seçildi; sıfır olmayan DXF birim başlığı desteklenmediği için başlıkla fiziksel uyum doğrulanamadı.":
        "La unidad de análisis la eligió el usuario; como la cabecera de unidades DXF no nula no es compatible, no se verificó la concordancia física con la cabecera.",
    "Analiz bölgesi dört sonlu koordinat içermeli":
        "El área de análisis debe contener cuatro coordenadas finitas",
    "Analiz bölgesinde minimum koordinatlar maksimumlardan küçük olmalı":
        "En el área de análisis las coordenadas mínimas deben ser menores que las máximas",
    "Structural CAD Analyzer yalnızca statik kalıp planlarının geometrik kontrolü için geliştirilmiştir. Lütfen mimari projeleri, donatı açılımlarını veya uygulama detaylarını yüklemeyiniz.":
        'Structural CAD Analyzer está desarrollado solo para el control geométrico de planos de encofrado estructural. No cargue proyectos de arquitectura, despieces de armaduras ni detalles constructivos.',
    "Statik kalıp planı bölgesini analiz bölgesi olarak seçin":
        'Elija el área del plano de encofrado como área de análisis',
    "Analiz kapsamı doğrulanmadı: bölge seçilmedi ve dosyanın tek bir kat planı olduğu beyan edilmedi. Karma paftada (plan, kesit, detay, mimari çizim) eleman bağlamı bilinmediğinden fiziksel ölçüler ve {0} ön taraması üretilmedi. Bir analiz bölgesi seçin veya dosya tek plansa kapsam_onayli=True / CLI --tek-plan kullanın.":
        "Alcance del análisis no verificado: no se eligió ningún área y el archivo no se declaró planta única. En un plano mixto (planta, sección, detalle, dibujo arquitectónico) el contexto de los elementos es desconocido, por lo que no se produjeron dimensiones físicas ni la preselección {0}. Elija un área de análisis o, si el archivo es una planta única, use kapsam_onayli=True / CLI --tek-plan.",
    "Analiz kullanıcı tarafından iptal edildi":
        "Análisis cancelado por el usuario",
    'Analiz çıktısı için ayrı bir yol belirtin; kaynak DXF/DWG hiçbir zaman değiştirilmez.':
        'Indique una ruta de salida distinta para el análisis; el DXF/DWG de origen nunca se modifica.',
    'Çıktı kaynak dosyanın kendisi; kaynak çizim hiçbir zaman değiştirilmez. Farklı bir çıktı yolu verin.':
        'La salida es el propio archivo de origen; el dibujo de origen nunca se modifica. Indique otra ruta de salida.',
    "Analiz ölçeği kullanıcı tarafından verilen fiziksel referanslardan kuruldu; bu, çizimin mühendislik doğrulaması değildir.":
        "La escala de análisis se fijó a partir de referencias físicas dadas por el usuario; no es una verificación técnica del dibujo.",
    "Ayar birimi ile ölçek modelinin fiziksel birimi aynı olmalıdır":
        "La unidad de la configuración y la unidad física del modelo de escala deben coincidir",
    "Aynı doğrultu/koordinattaki çizgiler arasında geometrik devamlılık kanıtı yok; parçalar bir aks olarak birleştirilmedi.":
        "No hay indicio geométrico de continuidad entre líneas con la misma dirección/coordenada; los segmentos no se unieron en un eje.",
    "Aynı eleman kodu için kaynak detay başlıkları çelişkili":
        "Los títulos de detalle de origen para el mismo código de elemento se contradicen",
    "Aynı etiketli iki kapalı, kompakt çokgen balon seçili plan bölgesinin karşılıklı kenarlarında hizalanıyor. Aradaki çizgi kaynak LINE olarak bulunmadı; bu kayıt yalnızca kaynağa dayalı aks referansıdır.":
        "Dos burbujas poligonales cerradas y compactas con la misma etiqueta se alinean en bordes opuestos del área de planta elegida. La línea entre ellas no se encontró como LINE de origen; este registro es solo una referencia de eje basada en el origen.",
    "Aynı katman ve analiz bölgesinde KZ etiketi var; kaynak geometriyle ilişki koşulları doğrulanamadı.":
        "Hay una etiqueta KZ en la misma capa y en el área de análisis; no se pudieron verificar las condiciones de relación con la geometría de origen.",
    "Aynı katmanda üç çizgili, açık U-çevrim topolojisi en az üç kez yineleniyor. Aday koridorunda K etiketi ankrajı ve uçta kolon merkezi yakınlığı bulunmadı. Kaynak çizgi çifti korunarak kesin geometrik kiriş statüsünden belirsiz incelemeye alındı; bu topoloji tek başına kiriş olmadığını kanıtlamaz.":
        "Una topología de lazo en U abierto de tres líneas se repite al menos tres veces en la misma capa. No se encontró ningún ancla de etiqueta K en el pasillo del candidato ni ningún centro de pilar cerca de los extremos. El par de líneas de origen se conservó y pasó de viga geométrica segura a revisión incierta; esta topología por sí sola no prueba que no sea una viga.",
    "Aynı katmandaki bazı KZ metinlerinin ankrajı çözülemedi; analiz bölgesi içinde olup olmadıkları belirlenemedi.":
        "No se resolvieron las anclas de algunos textos KZ de la misma capa; no se pudo saber si están en el área de análisis.",
    "Aynı kaynak etiketi, ortak katman, kesit genişliği ve birleşim aralığı uyumlu iki geometrik adayla ilişkilendirildi; segmentler birleştirilmedi ve fiziksel kiriş sayısı doğrulanmadı.":
        "La misma etiqueta de origen se asoció a dos candidatos geométricos coherentes en capa, ancho de sección y junta; los segmentos no se unieron y no se verificó el número físico de vigas.",
    "Aynı kaynak katmanı başka bir analiz rolüne de verildi; çizgi grubu bu nedenle kaynak aks olarak sayılmadı ve inceleme adayı olarak korundu.":
        "La misma capa de origen también se asignó a otro rol de análisis; por eso el grupo de líneas no se contó como eje de origen y quedó como candidato a revisar.",
    "Aynı kaynak modelspace katmanında tekil eşleşme; etiket ankrajı uç aralığı dışında olduğundan döndürülmüş yazı gövdesi örtüşmesi ve kesit ölçüsü mevcut ölçek hipotezi altında destekleyici kanıt olarak kullanıldı. Ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        "Asociación única en la misma capa de origen del espacio modelo; como el ancla de la etiqueta está fuera del rango de extremos, el solape del cuerpo del texto girado y la dimensión de sección se usaron como indicios de apoyo bajo la hipótesis de escala actual. La escala y la viga física no se consideran verificadas.",
    "Aynı kaynak modelspace katmanında; yön, eksen aralığı ve kesit şeridi koşulları sağlandı, eşleşme tekil. Kesit notu ayrı kanıt olarak sınıflandırıldı.":
        "En la misma capa de origen del espacio modelo; se cumplen las condiciones de dirección, intereje y franja de sección y la asociación es única. La nota de sección se clasificó como indicio aparte.",
    "Aynı kaynak nesne kullanıcı tarafından hem kolon hem perde rolünde seçilmiş":
        "El usuario eligió la misma entidad de origen tanto en el rol de pilar como en el de muro",
    "Aynı kaynak yazısı birden fazla aks için olası olduğundan etiket atanmadı.":
        "El mismo texto de origen es una posible etiqueta de varios ejes, así que no se asignó ninguna etiqueta.",
    "Aynı konumda mükerrer bulgu raporlandı.":
        "Se informó un hallazgo duplicado en el mismo lugar.",
    "Açık birim seçimi ile kalibrasyon aynı anda kullanılamaz":
        "No se pueden usar a la vez una elección explícita de unidad y una calibración",
    "Açık birim seçimi {0}, DXF başlığı {1}; fiziksel birim doğrulanmadı.":
        "Elección explícita de unidad {0}, cabecera DXF {1}; unidad física no verificada.",
    "Açık birim seçimi {0}, {1} bağımsız geometri örneğine dayanan {2} hipoteziyle çelişiyor. Analiz seçilen birim varsayımıyla sürdürüldü; fiziksel birim doğrulanmış sayılmaz.":
        "La elección explícita de unidad {0} contradice la hipótesis {2} basada en {1} muestras geométricas independientes. El análisis continuó con la unidad elegida; la unidad física no se considera verificada.",
    "Açık kullanıcı birimi için yeterli bağımsız geometrik kanıt yok. Analiz bu birimi yalnızca kullanıcı varsayımı olarak kullanır; fiziksel ölçüler doğrulanmış değildir.":
        "No hay suficientes indicios geométricos independientes para la unidad explícita del usuario. El análisis usa esta unidad solo como hipótesis del usuario; las dimensiones físicas no están verificadas.",
    "Açık kullanıcı birimini destekleyen yeterli ölçek kanıtı yok. Geometrik analiz kullanıcı varsayımıyla sürdü; fiziksel ölçü ve ön kontrol değerlendirilmedi.":
        "No hay suficientes indicios de escala para la unidad explícita del usuario. El análisis geométrico continuó con la hipótesis del usuario; no se evaluaron las dimensiones físicas ni la preselección.",
    "Açıklama yok":
        "Sin descripción",
    "Basit, kapalı ve kendini kesmeyen düzlemsel kontur doğrulandı; ortogonal olmayan geometri için fiziksel kesit ölçüsü veya COLUMN/PERDE türü çıkarılmadı":
        "Se verificó un contorno plano simple, cerrado y sin autointersección; para una geometría no ortogonal no se dedujo una dimensión física de sección ni el tipo PILAR/MURO",
    "Bağlam başlıkları bölgesel profil ve mekânsal bölge önerilerinde kanıt olarak raporlanır. Yakınlık tek başına üyelik veya eleman türü değildir; motor bölgeyi otomatik daraltmaz.":
        "Los títulos de contexto se indican como indicios en el perfil de área y en las propuestas de áreas espaciales. La sola proximidad no es pertenencia ni tipo de elemento; el motor no reduce el área automáticamente.",
    "Bağımsız fiziksel doğrulama beyanı kaynak türüyle uyumlu değil":
        "La declaración de verificación física independiente no es compatible con el tipo de origen",
    "Belirsizlik aralığı geçersiz":
        "Intervalo de incertidumbre no válido",
    "Belirsizlik negatif olamaz ve fiziksel mesafeden küçük olmalıdır":
        "La incertidumbre no puede ser negativa y debe ser menor que la distancia física",
    "Bilinmeyen kategori: {0}":
        "Categoría desconocida: {0}",
    "Birbiriyle yön ve boyuna izdüşüm örtüşmesi gösteren etiketsiz çiftler, taşıyıcı merkezlerinin izdüşüm zarfı dışında kümeleniyor; kesit/detay başlığı küme zarfında. Kaynak geometriler silinmedi; ana plan kirişi oldukları doğrulanmadı.":
        "Pares sin etiqueta que se solapan en dirección y proyección longitudinal se agrupan fuera de la envolvente proyectada de los centros de apoyo; un título de sección/detalle está dentro de la envolvente del grupo. La geometría de origen no se borró; no se verificó que sean vigas principales de la planta.",
    "Birden fazla etiket/geometri olasılığı var; otomatik ilişki kurulmadı.":
        "Hay varias posibilidades etiqueta/geometría; no se estableció ninguna relación automática.",
    "Birim belirsiz: {0}":
        "Unidad ambigua: {0}",
    "Birim için yeterli ve tutarlı kanıt bulunamadı":
        "No se encontró ningún indicio suficiente y coherente de la unidad",
    "Birim veya kalibrasyon kanıtı seçilen fiziksel ölçekle çelişiyor. Ham geometri analizi sürdü; fiziksel eşikler ve ölçeğe bağlı eşleştirme toleransları doğrulanmış kabul edilemez.":
        "El indicio de unidad o de calibración contradice la escala física elegida. El análisis de la geometría bruta continuó; los umbrales físicos y las tolerancias de asociación dependientes de la escala no pueden considerarse verificados.",
    "Birim, doğrulanmış kesit geometrilerinin boyut aralığı sezgisiyle seçildi; fiziksel birim bağımsız ölçüyle doğrulanmış değildir.":
        "La unidad se eligió con una heurística sobre el rango de tamaño de las geometrías de sección verificadas; la unidad física no está verificada por una medida independiente.",
    "Birim/kalibrasyon çelişkisi":
        "Conflicto unidad/calibración",
    "Boş insan doğrulama alanları yalnız proje sahibinin incelemesinden sonra doldurulabilir.":
        "Los campos vacíos de verificación humana solo pueden completarse tras la revisión del propietario del proyecto.",
    "Bu alan düşey taşıyıcı olma olasılığını kaynak pafta içi kanıtlarla ifade eder; kolon/perde türünü, fiziksel doğrulamayı veya yönetmelik uygunluğunu belirlemez.":
        "Este campo indica la probabilidad de un elemento portante vertical según los indicios del plano de origen; no determina el tipo pilar/muro, la verificación física ni la conformidad normativa.",
    "Bu çizgi çifti, aynı katmandaki daha geniş ve tekil olarak eşleşmiş; yazılı kesit boyutlarından biriyle çizim-içi ölçekte desteklenen bir koridorun içinde ve onunla paralel/örtüşen konumda. Dar çiftin ana kiriş olduğu veya nervür olduğu kanıtlanmadığından geometrisi korunarak belirsiz bırakıldı.":
        "Este par de líneas está dentro de un pasillo más ancho, asociado de forma única en la misma capa, paralelo y solapado; ese pasillo está respaldado a la escala del dibujo por una de las dimensiones de sección escritas. Como no está probado que el par estrecho sea una viga principal o un nervio, su geometría se conservó y quedó incierta.",
    "Bölge analizi için kaynak dosyadan farklı bir çıktı yolu gerekli":
        "El análisis de área requiere una ruta de salida distinta del archivo de origen",
    "Bölge dışında, sınırı kesen veya güvenle aktarılamayan nesneler analiz edilmedi.":
        "Las entidades fuera del área, en su borde o que no pueden transferirse de forma fiable no se analizaron.",
    "Bölge içindeki tekil eleman etiketi, aynı kodlu kolon/perde detay başlığıyla eşleşiyor; sınıf pafta içi adaydır":
        "La etiqueta única del elemento en el área coincide con un título de detalle de pilar/muro con el mismo código; la clase es un candidato interno del plano",
    "Bölge seçilmedi; kullanıcı dosyanın tek bir kat planı olduğunu beyan etti. Analiz bölgesi tüm çizimin sınırları (%1 pay) olarak alındı.":
        "No se eligió ningún área; el usuario declaró que el archivo es una planta única. Como área de análisis se tomó la extensión de todo el dibujo (margen del 1 %).",
    "Bölge türü için yeterli bağımsız bağlam kanıtı yok":
        "No hay suficientes indicios de contexto independientes para el tipo de área",
    "CADENA/CADENAS katmanının bağ kirişi, zincir veya başka çizim semantiği olduğu ayırt edilemedi":
        "No se pudo distinguir si la capa CADENA/CADENAS es una viga de atado (zuncho), una cadena u otro significado de dibujo",
    "DIMLFAC farkı tek başına fiziksel ölçeği kanıtlamaz; seçili bölgede ayrı ölçü bağlamları bulunabilir.":
        "Una diferencia de DIMLFAC por sí sola no prueba una escala física; en el área elegida puede haber contextos de acotación distintos.",
    "DWG analiz çıktısı .dxf olmalıdır; kaynak DWG üzerine yazılmaz":
        "La salida del análisis DWG debe ser .dxf; el DWG de origen no se sobrescribe",
    "DWG analiz çıktısı kaynak DWG ile aynı dosyaya çözümlenemez":
        "La salida del análisis DWG no puede apuntar al mismo archivo que el DWG de origen",
    "DWG analizi için kaynak DWG'den ayrı bir DXF çıkış yolu belirtin":
        "Para un análisis DWG indique una ruta de salida DXF distinta del DWG de origen",
    "DWG dosyası bulunamadı: {0}":
        "No se encontró el archivo DWG: {0}",
    "DWG dosyası seçili okuyucu ile geçici DXF formatına dönüştürüldü.":
        "El archivo DWG se convirtió en un DXF temporal con el lector elegido.",
    "DWG girdisi için okuyucuyu açıkça seçin: dwg_okuyucu='acadsharp'. LibreDWG ile önceden DXF'e dönüştürülen dosyalar mevcut DXF akışında açılabilir.":
        "Elija explícitamente el lector para una entrada DWG: dwg_okuyucu='acadsharp'. Los archivos ya convertidos a DXF con LibreDWG pueden abrirse en el flujo DXF existente.",
    "DWG okuyucusu desteklenmeyen veya eksik CAD verisi bildirimi üretti; analiz sonucu bu sınırlamayla değerlendirilmelidir.":
        "El lector DWG informó de datos CAD no compatibles o ausentes; el resultado del análisis debe valorarse con este límite.",
    "DWG, isteğe bağlı ACadSharp yan süreciyle geçici DXF'e dönüştürüldü; birim başlığı ve analiz güvenliği ayrıca değerlendirilir.":
        "El DWG se convirtió en un DXF temporal con el programa auxiliar opcional ACadSharp; la cabecera de unidades y la seguridad del análisis se evalúan por separado.",
    "DXF $INSUNITS={0} desteklenmiyor; açık kullanıcı birimi {1} ile analiz sürdürüldü, fiziksel birim doğrulanmadı.":
        "DXF $INSUNITS={0} no es compatible; el análisis continuó con la unidad explícita del usuario {1}, la unidad física no se verificó.",
    "DXF $INSUNITS={0} desteklenmiyor; geometri mm/cm/m birimine çevrilerek yorumlanmadı":
        "DXF $INSUNITS={0} no es compatible; la geometría no se interpretó convirtiéndola a mm/cm/m",
    "DXF $INSUNITS={0} uygulamanın fiziksel birim kapsamı dışında; kalibrasyon geometrik ölçek varsayımı olarak kullanılabilir ancak fiziksel ön kontrolü açmaz.":
        "DXF $INSUNITS={0} está fuera del ámbito de unidades físicas de la aplicación; una calibración puede usarse como hipótesis de escala geométrica pero no activa la preselección física.",
    "DXF başlığı {0}, ancak açık kullanıcı seçimi ve en az {1} bağımsız geometri örneği {2} biriminde uyuşuyor. Fiziksel ön kontrol koşullu ön tarama olarak yapıldı; başlık çelişkisi çözülmüş değil, gözden geçirilmeli.":
        "La cabecera DXF es {0}, pero la elección explícita del usuario y al menos {1} muestras geométricas independientes coinciden en la unidad {2}. El control físico se ejecutó como preselección condicional; el conflicto con la cabecera no está resuelto y debe revisarse.",
    "DXF başlığı {0}, geometrik aday {1}; kullanıcı seçimi bu çelişkiyi otomatik çözmez.":
        "Cabecera DXF {0}, candidato geométrico {1}; la elección del usuario no resuelve este conflicto automáticamente.",
    "DXF başlığında {0} birimi var; {1}":
        "La cabecera DXF indica la unidad {0}; {1}",
    "DXF birim başlığı bilinmiyor; {0}":
        "Cabecera de unidades DXF desconocida; {0}",
    "DXF içinde katman bulunamadı: {0}":
        "Capa no encontrada en el DXF: {0}",
    "Daireler düzenli çok-satırlı bir kafes oluşturuyor, kapalı sınırlarla çevrili ve yakındaki kaynak yazı donatı/etriye/çiroz detay bağlamını belirtiyor. Aday kolon sayımından çıkarıldı; kaynak nesneler silinmedi.":
        "Los círculos forman una retícula regular de varias filas dentro de contornos cerrados, y textos de origen cercanos indican un contexto de detalle de armaduras/estribos/horquillas. El candidato se quitó del recuento de pilares; las entidades de origen no se borraron.",
    "Desteklenmeyen aks katmanı geometrisinin analiz bölgesiyle ilişkisi hesaplanamadı.":
        "No se pudo calcular la relación de la geometría no compatible de la capa de ejes con el área de análisis.",
    "Desteklenmeyen fiziksel birim: {0}":
        "Unidad física no compatible: {0}",
    "Desteklenmeyen hedef birim: {0}":
        "Unidad de destino no compatible: {0}",
    "Desteklenmeyen referans birimi: {0}":
        "Unidad de referencia no compatible: {0}",
    "Desteklenmeyen yapılandırılmış kalibrasyon kaynak türü":
        "Tipo de origen de calibración estructurada no compatible",
    "Dikdörtgen kesit, tekil kaynak eleman etiketi ve kiriş ekseni bağlantısı birlikte kolon adayını destekliyor; fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "Una sección rectangular, una etiqueta de origen única del elemento y una unión a un eje de viga respaldan juntas un pilar candidato; el tipo físico y la conformidad deben revisarse por separado",
    "Dikdörtgen kesit, tekil yerel eleman etiketi ve geometrik kiriş teması kolon adayını destekliyor; kaynak detay sınıfı bulunmadığından fiziksel tür ve uygunluk ayrı doğrulanmalıdır":
        "Una sección rectangular, una etiqueta local única del elemento y un contacto geométrico con una viga respaldan un pilar candidato; como no hay clase de detalle en el origen, el tipo físico y la conformidad deben revisarse por separado",
    "Dikey elemanın özgün kaynak handle ilişkisi doğrulanamadı; analiz handle kaynak kimliği olarak kullanılmadı.":
        "No se pudo verificar la relación con el handle de origen original del elemento vertical; el handle de análisis no se usó como identidad de origen.",
    "Dosya başarıyla okundu ve ayrıştırıldı.":
        "El archivo se leyó y procesó correctamente.",
    "Dosya işlenirken kritik hata oluştu.":
        "Se produjo un error crítico al procesar el archivo.",
    "Doğrulanmış kesit oranı {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Relación de sección verificada {0}; solo muro candidato geométrico, tipo estructural/conformidad no verificados",
    "Doğrulanmış kesit; {0}; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Sección verificada; {0}; solo muro candidato geométrico, tipo estructural/conformidad no verificados",
    "Doğrulanmış sınırın oranı geometrik perde adaylığı için {0}":
        "La relación del contorno verificado es {0} para un muro candidato geométrico",
    "Döngüsel INSERT zinciri güvenli biçimde sonlandırıldı.":
        "Una cadena de INSERT cíclica se detuvo de forma segura.",
    "Dönüştürülen değer sonlu sayı olmalıdır":
        "El valor convertido debe ser un número finito",
    "Dönüşüm sonucu sonlu sayı olmalıdır":
        "El resultado de la conversión debe ser un número finito",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır ve en/boy oranı {0}; yalnız geometrik aday":
        "Contorno rectangular verificado en el plano global y relación de lados {0}; solo candidato geométrico",
    "Dünya düzleminde doğrulanmış dikdörtgen sınır; {0}; yalnız geometrik aday":
        "Contorno rectangular verificado en el plano global; {0}; solo candidato geométrico",
    "Düz XY düzleminde olmayan veya WCS merkezi hesaplanamayan CIRCLE kolon geometrisi dışlandı.":
        "Se excluyó la geometría de pilar CIRCLE fuera del plano XY o cuyo centro SCU no pudo calcularse.",
    "Düzenli donatı kesiti/etriye geometrisi kolon adayı sayılmadı; kaynak çizim nesneleri korunup bağlam kanıtı kaydedildi.":
        "Una geometría regular de sección de armaduras/estribos no se contó como pilar candidato; se conservaron las entidades del dibujo de origen y se registró el indicio de contexto.",
    "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; esiksiz deneysel inceleme metriği":
        "EZDXF_TEXT2PATH_WCS_KONTROL_ZARFI; métrica de control experimental sin umbral",
    "Eksen sonlu ve sıfırdan ayrılabilir bir uzunlukta doğrulanamadı.":
        "No se pudo verificar el eje con una longitud finita distinguible de cero.",
    "En yakın aynı katman KZ metninin WCS ankrajı veya yönü çözülemedi; ilişki kurulmadı.":
        "No se pudo resolver el ancla SCU o la dirección del texto KZ más cercano en la misma capa; no se estableció ninguna relación.",
    "Etiket ankrajı kaynak sınır çizgilerinin ortak boy aralığının dışında.":
        "El ancla de la etiqueta está fuera del rango de longitud común de las líneas de contorno de origen.",
    "Etiket ankrajının kiriş eksenine dik uzaklığı geometrik şerit yarı genişliğini aşıyor.":
        "La distancia perpendicular del ancla de la etiqueta al eje de la viga supera la mitad del ancho de la franja geométrica.",
    'Etiket yalnız bir adayın şeridi içinde ve o adayın doğrultusunda yazılmış; bu aday yalnız uç yakınlığıyla ilişkiliydi.':
        'La etiqueta está dentro de la franja de un solo candidato y escrita en su dirección; este candidato solo estaba relacionado por cercanía al extremo.',
    "Etiket konumundan birden fazla sınır adayı yarışıyordu; yazılı kesit boyutlarından biri yalnız bir adayın geometrik aralığıyla yazım hassasiyetinde uyuştu. Bu çizim-içi ilişki fiziksel kiriş doğrulaması değildir.":
        "Varios contornos candidatos competían desde la posición de la etiqueta; una de las dimensiones de sección escritas coincidía, dentro de la precisión de escritura, con la separación geométrica de un solo candidato. Esta relación interna del dibujo no es una verificación física de viga.",
    "Etiket okunamadı; seçili plan rolündeki kapalı kesit, aynı çizimde tekrarlanan çelişkisiz kolon/perde detay kesit ailesiyle uyuşuyor. Eleman kimliği ve fiziksel ölçü doğrulanmış sayılmaz.":
        "Etiqueta ilegible; la sección cerrada en el rol de planta elegido coincide con una familia de secciones de detalle de pilar/muro no contradictoria repetida en el mismo dibujo. La identidad del elemento y las dimensiones físicas no se consideran verificadas.",
    "Etiketle yarım santim içinde örtüşen en az iki kolon gerekli":
        "Se necesitan al menos dos pilares que solapen la etiqueta a menos de medio centímetro",
    "Etiketli balon sembolü kaynak geometridir; tek başına tam aks çizgisi veya fiziksel açıklık değildir.":
        "Un símbolo de burbuja con etiqueta es geometría de origen; por sí solo no es un eje completo ni una luz física.",
    "Exploded line/text geometry creates drawing-internal scale hypotheses only. Independent physical references and region verification are still required.":
        "La geometría de líneas/textos descompuestos solo crea hipótesis de escala internas del dibujo. Siguen haciendo falta referencias físicas independientes y una revisión del área.",
    "Eğik / açılı kiriş çizgisi ({0:.1f}°)":
        "Línea de viga oblicua / inclinada ({0:.1f}°)",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığındadır; farkın yuvarlama, çizim hassasiyeti veya farklı ölçüm tanımından kaynaklandığı belirlenemiyor.":
        "La diferencia está dentro del intervalo de medio dígito derivado de la precisión de escritura de la nota; no se puede saber si se debe al redondeo, a la precisión del dibujo o a otra definición de medida.",
    "Fark, notun yazım hassasiyetinden türeyen yarım basamak aralığını aşıyor; bu farkın tasarım uyuşmazlığı olup olmadığı ayrıca doğrulanmadı.":
        "La diferencia supera el intervalo de medio dígito derivado de la precisión de escritura de la nota; no se verificó por separado si es una incoherencia de proyecto.",
    "Farklı etiketli iki kaynak kiriş adayı, sınırlarından türetilen yarı genişlik zarfında T/L temas geometrisi gösteriyor. Bu yalnız geometrik bağlantıdır; fiziksel mesnet veya statik yeterlilik değildir.":
        "Dos vigas candidatas de origen con etiquetas distintas muestran una geometría de contacto en T/L dentro de la envolvente de medio ancho derivada de sus contornos. Es solo una unión geométrica, no un apoyo físico ni una suficiencia estructural.",
    "Fiziksel değerler seçili ölçek varsayımına çevrilmiştir; bu analiz tek başına bağımsız birim doğrulaması değildir.":
        "Los valores físicos se convierten con la hipótesis de escala elegida; este análisis por sí solo no es una verificación independiente de la unidad.",
    "Fiziksel doğrulama beyanı boolean olmalıdır":
        "La declaración de verificación física debe ser un booleano",
    "Fiziksel doğrulama beyanı için kaynak kalibrasyon referansları gereklidir.":
        "Una declaración de verificación física requiere referencias de calibración de origen.",
    "Fiziksel mesafe":
        "Distancia física",
    "Fiziksel mesafe hedef birimde temsil edilemiyor":
        "La distancia física no puede representarse en la unidad de destino",
    "Fiziksel mesafe sıfırdan büyük olmalıdır":
        "La distancia física debe ser mayor que cero",
    "Fiziksel minimum kesit ön kontrolü değerlendirilmedi; seçilen ölçek için yeterli ve çelişkisiz kanıt bulunmuyor. Ham geometri analizi bu uyarıdan bağımsızdır.":
        "No se evaluó la preselección física de sección mínima; no hay un indicio suficiente y no contradictorio para la escala elegida. El análisis de la geometría bruta es independiente de este aviso.",
    "Fiziksel ölçek güvenilir değil":
        "Escala física no fiable",
    "GUI kaynak görünürlüğü katman görünürlüğü ayarından; analiz girdisi ayrı rol seçimi ve WCS bölge politikasından belirlenir.":
        "La visibilidad del origen en la interfaz se ajusta con la visibilidad de las capas; la entrada del análisis, con la elección separada de roles y la regla de área SCU.",
    "Genel katmandaki nesne kolon için yeterli aks ve tarama kanıtı taşımıyor; değerlendirme dışında bırakıldı.":
        "La entidad de la capa general no tiene indicios suficientes de ejes y sombreado para ser un pilar; se excluyó de la evaluación.",
    "Geometri eşleşmesi aday kanıtıdır; KZ etiketi kaynak pafta ilişkisi, uç desteği ise fiziksel mesnet doğrulaması değildir.":
        "Una asociación geométrica es un indicio candidato; una etiqueta KZ es una relación interna del plano de origen y el apoyo en los extremos no es una verificación de apoyo físico.",
    "Geometrik aralık yazılı iki kesit boyutundan biriyle sayısal olarak uyuşuyor; çizim yönü ve kesit eksenleri doğrulanmadığı için bunun genişlik olduğu çıkarılamaz.":
        "La separación geométrica coincide numéricamente con una de las dos dimensiones de sección escritas; como la dirección del dibujo y los ejes de sección no están verificados, no se puede deducir que sea el ancho.",
    "Geometrik aralık, yazılı iki kesit boyutundan hiçbiriyle bu sayısal karşılaştırmada uyuşmuyor.":
        "En esta comparación numérica la separación geométrica no coincide con ninguna de las dos dimensiones de sección escritas.",
    "Geometrik eksen uzunluğu doğrulanamadı.":
        "No se pudo verificar la longitud geométrica del eje.",
    "Geometrik eşleştirme toleransları seçilen ölçek varsayımından türetilmiştir; birim çelişkisinde ham koordinatlardaki toleranslar fiziksel olarak güvenilir değildir.":
        "Las tolerancias de asociación geométrica se derivan de la hipótesis de escala elegida; con un conflicto de unidades, las tolerancias en coordenadas brutas no son físicamente fiables.",
    "Geometrik sınıf adayı ile aynı kodlu kaynak detay başlığı çelişiyor":
        "La clase geométrica candidata contradice el título de detalle de origen con el mismo código",
    "Geometrik ön tarama: doğrulanmış sınır kalınlığı ({0:.1f} {1}) yazılım içi inceleme eşiğinin ({2:.1f} {3}) altında. Kat yüksekliği, fiziksel eleman türü, süneklik ve uygulanabilir yönetmelik koşulları bilinmediğinden bu bir perde sayımı veya yönetmelik ihlali değildir.":
        "Preselección geométrica: el espesor del contorno verificado ({0:.1f} {1}) está por debajo del umbral interno de control del programa ({2:.1f} {3}). Como la altura de planta, el tipo físico del elemento, la ductilidad y las condiciones normativas aplicables son desconocidos, no es un recuento de muros ni un incumplimiento normativo.",
    "Gerçek geometrik çakışma tespit edildi.":
        "Se detectó un solape geométrico real.",
    "Geçersiz veya sayısal olarak ayırt edilemeyen eksen güvenilir geometri olarak raporlanmadı.":
        "Un eje no válido o numéricamente indistinguible no se informó como geometría fiable.",
    "Geçersiz şiddet: {0}":
        "Gravedad no válida: {0}",
    "Geçici DXF dosyası oluşturulamadı veya boş.":
        "No se pudo crear el archivo DXF temporal o está vacío.",
    "Geçici DXF doğrulanamadı.":
        "No se pudo verificar el DXF temporal.",
    "Groups use overlapping text-rounding intervals and distinct source geometry. No mean is calculated; grouping is review support only, not calibration.":
        "Los grupos usan intervalos de redondeo de texto solapados y geometrías de origen distintas. No se calcula una media; el agrupamiento es solo una ayuda de revisión, no una calibración.",
    "HATCH bileşik geometrisi mevcut ancak katmanı seçili kolon/perde bağlamında değil; aday olarak sınıflandırılmadı":
        "Existe una geometría HATCH compuesta, pero su capa no está en el contexto pilar/muro elegido; no se clasificó como candidata",
    "HATCH sınırı seçili kolon/perde katmanında değil; çoklu, eğri veya çözülemeyen sınır geometri adayı olarak kullanılmadı":
        "El contorno HATCH no está en una capa de pilar/muro elegida; un contorno múltiple, curvo o no resoluble no se usó como candidato geométrico",
    "HATCH sınırı tek kapalı, düzlemsel ve düz kenarlı ortogonal kontur olarak çözülemedi":
        "No se pudo resolver el contorno HATCH como un único contorno ortogonal cerrado, plano y de lados rectos",
    "HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "No se pudo verificar el HATCH como un único contorno rectangular plano cerrado",
    "HATCH çoklu path/iç boşluk içeriyor; birleşik kesit sınırı olarak yorumlanmadı":
        "El HATCH contiene varios recorridos/huecos interiores; no se interpretó como contorno de sección compuesta",
    "Ham WCS mesafesi hesaplanamadı":
        "No se pudo calcular la distancia SCU bruta",
    "Ham WCS mesafesi sonlu ve sıfırdan büyük olmalıdır":
        "La distancia SCU bruta debe ser finita y mayor que cero",
    "Her aks etiketi profil değeri (balon_katmanı, metin_katmanı) ikilisi olmalıdır":
        "Cada valor del perfil de etiqueta de eje debe ser un par (capa de burbuja, capa de texto)",
    "INSERT içindeki HATCH tek, kapalı, düzlemsel dikdörtgen sınır olarak doğrulanamadı":
        "No se pudo verificar el HATCH dentro del INSERT como un único contorno rectangular plano cerrado",
    "INSERT içindeki seçili HATCH tek, kapalı ve düzlemsel dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "No se pudo resolver el HATCH elegido dentro del INSERT como un único contorno rectangular plano cerrado; no se produjo ningún pilar candidato.",
    "INSERT içindeki seçili geometrik nesne desteklenen doğrulanmış kolon sınırına çevrilemedi.":
        "No se pudo convertir la entidad geométrica elegida dentro del INSERT en un contorno de pilar verificado compatible.",
    "INSERT içindeki seçili geometrinin fiziksel kesit ölçüsü doğrulanamadı; kaynak nesne kolon ölçüsü olarak kullanılmadı.":
        "No se pudo verificar la dimensión física de sección de la geometría elegida dentro del INSERT; la entidad de origen no se usó como dimensión de pilar.",
    "INSERT içindeki seçili katman geometrisi bu analiz yolunda bağımsız kolon sınırı olarak çözümlenmedi.":
        "La geometría de la capa elegida dentro del INSERT no se resolvió como contorno de pilar independiente en esta ruta de análisis.",
    "INSERT içindeki {0} nesnesi güvenle dönüştürülemedi":
        "No se pudo transformar de forma fiable la entidad {0} dentro del INSERT",
    "INSERT kırpma durumu belirlenemedi; iç aks geometrisi dışlandı.":
        "No se pudo determinar el estado de recorte del INSERT; se excluyó la geometría de ejes interior.",
    "INSERT kırpma durumu güvenilir biçimde belirlenemedi; iç geometri okunmadı.":
        "No se pudo determinar de forma fiable el estado de recorte del INSERT; no se leyó la geometría interior.",
    "INSERT çocukları güvenle dönüştürülemedi: {0}":
        "No se pudieron transformar de forma fiable los hijos del INSERT: {0}",
    "INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; iç geometri dışlandı.":
        "No se pudo calcular la relación del INSERT con el área de análisis; se excluyó la geometría interior.",
    "INSUNITS is a metadata hypothesis. Candidate comparisons can expose local agreement or conflict, but cannot establish whether the header or the exploded annotation is physically correct.":
        "INSUNITS es una hipótesis de metadatos. Las comparaciones de candidatos pueden mostrar acuerdo o conflicto local, pero no establecer si la cabecera o la anotación descompuesta es físicamente correcta.",
    "JSON raporunda desteklenmeyen değer türü: {0}":
        "Tipo de valor no compatible en el informe JSON: {0}",
    "JSON raporunda döngüsel veri yapısı desteklenmiyor":
        "Las estructuras de datos cíclicas no son compatibles en el informe JSON",
    "KOLON : {0} adet geometrik aday ({1} polyline/circle/line-loop + {2} modelspace HATCH + {3} blok) | açık->kapalı {4} | çakışık silinen {5} | geçersiz silinen {6} | çakışık blok (silinmedi) {7}":
        "PILAR : {0} candidatos geométricos ({1} polilínea/círculo/lazo de líneas + {2} HATCH del espacio modelo + {3} bloque) | abierto->cerrado {4} | solapados eliminados {5} | no válidos eliminados {6} | bloque solapado (no eliminado) {7}",
    "Kalibrasyon aralığı sonlu değil":
        "El intervalo de calibración no es finito",
    "Kalibrasyon geçersiz veya çelişkili ({0}); analiz yapılmadı. Referansları gözden geçirip kalibrasyonu yeniden hesaplayın.":
        "La calibración no es válida o es contradictoria ({0}); no se realizó ningún análisis. Revise las referencias y vuelva a calcular la calibración.",
    "Kalibrasyon katsayısı sonlu ve pozitif olmalıdır":
        "El factor de calibración debe ser finito y positivo",
    "Kalibrasyon referanslarının WCS noktaları seçili analiz bölgesinin dışında; başka plan/detay ölçeği bu bölgeye uygulanmadı. Bölge içinden yeniden kalibre edin.":
        "Los puntos SCU de las referencias de calibración están fuera del área de análisis elegida; la escala de otra planta/detalle no se aplicó a esta área. Vuelva a calibrar dentro del área.",
    "Kalibrasyon sayısal olarak tutarlı olsa bile referansların tümü birden fazla bağımsız fiziksel kaynakla kullanıcı tarafından doğrulanmış olarak işaretlenmedi; fiziksel ön kontrol yapılmadı.":
        "Aunque la calibración es numéricamente coherente, el usuario no marcó todas las referencias como verificadas por más de una fuente física independiente; no se realizó ninguna preselección física.",
    "Kalibrasyon ölçeği 1 {0} = {1:.12g} ham birim; başlık birimi {2}, geometrik hipotez {3}. Kullanıcı kalibrasyonu açıkça seçildi; başlık birim/ölçek çelişkisi gizlenmedi.":
        "Escala de calibración 1 {0} = {1:.12g} unidades brutas; unidad de la cabecera {2}, hipótesis geométrica {3}. La calibración del usuario se eligió explícitamente; el conflicto unidad de la cabecera/escala no se oculta.",
    "Kalibrasyon özeti kaynak referanslarıyla uyuşmuyor; yeniden hesaplayın.":
        "El resumen de la calibración no coincide con las referencias de origen; vuelva a calcularlo.",
    "Kapalı L kesit, tekil plan etiketi ve aynı bölgedeki açık perde detay başlığıyla eşleşen yön/ayna bağımsız kesit ailesiyle uyuşuyor; fiziksel uygunluk ayrı değerlendirilir":
        "La sección cerrada en L coincide con una familia de secciones independiente de dirección/simetría, asociada a una etiqueta de planta única y a un título de detalle de muro abierto en la misma área; la conformidad física se evalúa por separado",
    "Kapalı dikdörtgenin doğrulanmış ham geometri oranı {0}; fiziksel eleman türü belirlenmedi":
        "La relación verificada de la geometría bruta del rectángulo cerrado es {0}; no se determinó el tipo físico del elemento",
    "Kapalı dikdörtgenin {0}; fiziksel eleman türü belirlenmedi":
        "Rectángulo cerrado: {0}; no se determinó el tipo físico del elemento",
    "Kapalı ortogonal birleşik kesit geometrisi doğrulandı; COLUMN/PERDE fiziksel türü belirlenmedi":
        "Se verificó una geometría de sección compuesta ortogonal cerrada; no se determinó el tipo físico PILAR/MURO",
    "Kapalı, düz kenarlı, basit ortogonal sınır; değerler ham çizim birimindedir":
        "Contorno ortogonal simple, cerrado y de lados rectos; valores en unidades brutas del dibujo",
    "Kapalı, kompakt LINE döngüsünün içinde birden fazla olası aks etiketi bulundu.":
        "Se encontraron varias etiquetas de eje posibles en el lazo LINE cerrado y compacto.",
    "Kaynak KZ etiketinde kesit ölçüsü notu bulunmuyor.":
        "La etiqueta KZ de origen no lleva una nota de dimensión de sección.",
    "Kaynak LINE uçları kapalı, konveks ve karşılıklı kenarları eşleşen bir çevrim oluşturuyor; tek karakterli/numaralı yazı çevrimin içinde. Bu kayıt sembol çevrimidir, kiriş değildir.":
        "Los extremos de las LINE de origen forman un lazo cerrado y convexo con lados opuestos coincidentes; dentro del lazo hay un texto de un carácter/número. Este registro es un lazo de símbolo, no una viga.",
    "Kaynak LINE çifti etiketli kapalı aks-balonu çevriminin parçası; kiriş adayı olarak sunulmadı.":
        "El par de LINE de origen forma parte de un lazo cerrado de burbuja de eje con etiqueta; no se presentó como viga candidata.",
    "Kaynak LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin parçası; kiriş sınıflandırılmadı.":
        "El par de LINE de origen forma parte de un lazo de símbolo cerrado con una etiqueta de eje repetida; no se clasificó como viga.",
    "Kaynak aks blokları okunurken analiz iptal edildi":
        "Análisis cancelado durante la lectura de los bloques de ejes de origen",
    "Kaynak aks bulunamadı; akslar kolon merkezlerinden tahmin edildi.":
        "No se encontraron ejes de origen; los ejes se estimaron a partir de los centros de los pilares.",
    'Kaynak aks bulunamadı; çizim mimari plan göründüğü için belirsiz adaylardan aks tahmin edilmedi.':
        'No se encontró ningún eje de origen; el dibujo parece un plano de arquitectura, así que no se estimó ningún eje a partir de sus candidatos inciertos.',
    "Kaynak aks etiketi güvenilir biçimde eşleştirilemedi.":
        "No se pudo asociar de forma fiable la etiqueta de eje de origen.",
    "Kaynak aks geometrisi bulunamadı; kolon merkezi referansları kaynak aks sayısına veya açıklık hesabına katılmadı.":
        "No se encontró geometría de ejes de origen; las referencias de centros de pilares no se incluyeron en el recuento de ejes de origen ni en el cálculo de luces.",
    "Kaynak aks katmanındaki çizgi seçilen analiz bölgesinin dışında, fakat aynı plan için türetilen dar bağlam okuma alanında ve plan açıklığı boyunca uzanıyor. Geometri/etiket ilişkisi aday olarak saklandı; komşu planı dışlamak ve gerçek aksı doğrulamak için kaynak balon/etiket veya taşıyıcı hizası ayrıca incelenmeli.":
        "La línea de la capa de ejes de origen está fuera del área de análisis elegida, pero dentro de la estrecha zona de lectura de contexto derivada de la misma planta, y se extiende a lo largo de la luz de la planta. La relación geometría/etiqueta se registró como candidata; para descartar una planta vecina y verificar el eje real, deben revisarse por separado la burbuja/etiqueta de origen o la alineación de los elementos portantes.",
    "Kaynak aks ve aks tahmini için kolon bulunamadı":
        "No se encontró ningún pilar para los ejes de origen ni para la estimación de ejes",
    "Kaynak akslar okunurken analiz iptal edildi":
        "Análisis cancelado durante la lectura de los ejes de origen",
    "Kaynak geometri etikete göre doğrulanamadı.":
        "No se pudo verificar la geometría de origen respecto a la etiqueta.",
    "Kaynak geometrisinde sonlu olmayan koordinat var":
        "La geometría de origen contiene una coordenada no finita",
    "Perde rolüne seçilen katmanlardaki kapalı konturlar üzerindeki uç temasıdır; kolon rolü listesiyle aynı geometrik ölçüt kullanılır. Geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Açık çizgilerle çizilmiş perdelerin konturu yoktur ve aranmaz.":
        "Contactos de extremo sobre los contornos cerrados de las capas elegidas para el rol de muro; el mismo criterio geométrico que la lista del rol de pilar. Observación geométrica; no verifica un apoyo físico ni la adecuación del sistema portante. Los muros dibujados con líneas abiertas no tienen contorno y no se buscan.",
    "Kaynak kapalı düşey kontur üzerindeki uç teması geometrik gözlemdir; fiziksel mesnet veya taşıyıcı sistem uygunluğu doğrulamaz. Bu liste yalnız kolon rolüne seçilen katmanlardaki konturları arar; perde rolündeki katmanlar aranmaz. Listede perde bulunmaması kiriş ucunun perdeye değmediği anlamına gelmez.":
        "El contacto de extremo en el contorno vertical de origen cerrado es una observación geométrica; no verifica un apoyo físico ni la suficiencia del sistema estructural. Esta lista solo busca los contornos de las capas elegidas para el rol pilar; las capas del rol muro no se examinan. Que un muro no figure en esta lista no significa que el extremo de la viga no toque un muro.",
    "Kaynak kesit ölçüleri tek bir standart mm/cm/m hipotezini desteklemiyor. Açık kullanıcı birimi yalnız analiz varsayımıdır; fiziksel ölçek doğrulanmadı.":
        "Las dimensiones de sección de origen no respaldan una única hipótesis estándar mm/cm/m. La unidad explícita del usuario es solo una hipótesis de análisis; la escala física no se verificó.",
    "Kaynak sınır çizgileri aynı seçili katmanda değil.":
        "Las líneas de contorno de origen no están en la misma capa elegida.",
    "Kaynak sınır çizgilerinin tamamı doğrudan modelspace geometrisi değil; INSERT bağlamı çözümlenemedi.":
        "No todas las líneas de contorno de origen son geometría directa del espacio modelo; no se resolvió el contexto INSERT.",
    "Kaynak sınırın düzlemsel WCS uçları doğrulanamadı.":
        "No se pudieron verificar los extremos SCU planos del contorno de origen.",
    "Kaynak çevrim içindeki tekrar eden aks etiketi beam etiketi olarak kullanılmadı.":
        "La etiqueta de eje repetida en el lazo de origen no se usó como etiqueta de viga.",
    "Kesit ölçüsü doğrulanamadı":
        "Dimensión de sección no verificada",
    "Kesit/detay bağlam yazısı var; plan üyeliği ve eleman tekrar ilişkisi doğrulanmadı":
        "Hay un texto de contexto de sección/detalle; no se verificaron la pertenencia a la planta ni la relación de repetición de los elementos",
    "Kiriş adayı kaynak handle ile güvenilir biçimde eşleştirilemedi.":
        "No se pudo asociar de forma fiable la viga candidata a un handle de origen.",
    "Kiriş adayı olarak sınıflandırılmadı.":
        "No clasificado como viga candidata.",
    "Kiriş analizi kullanıcı tarafından iptal edildi":
        "Análisis de vigas cancelado por el usuario",
    "Kiriş parçaları işlenirken analiz iptal edildi":
        "Análisis cancelado durante el procesamiento de los segmentos de viga",
    "Kiriş ucu kolon merkezine yakalandı (s_fark={0:.2f}, e_fark={1:.2f})":
        "Extremo de viga ajustado al centro del pilar (s_diff={0:.2f}, e_diff={1:.2f})",
    "Kiriş çakışma toleransı sonlu ve pozitif olmalıdır":
        "La tolerancia de solape de vigas debe ser finita y positiva",
    "Kolon etiketi '{0}' ({1}), kullanıcı onaylı etiket ölçeği":
        "Etiqueta de pilar '{0}' ({1}), escala de etiquetas confirmada por el usuario",
    "Kolon hizalanması ve ek geometrik kayıtlar aday konumunu destekler; yapı aksı olarak bağımsız doğrulanmadı.":
        "La alineación de los pilares y otros registros geométricos respaldan la posición candidata; no se verificó de forma independiente como eje estructural.",
    "Kolon ile kiriş veya perde katmanları çakışıyor; blok içindeki bazı adaylar kiriş/perde motoruna aktarılmadı.":
        "Las capas de pilares se solapan con las de vigas o muros; algunos candidatos dentro de bloques no se pasaron al motor de vigas/muros.",
    "Kolon kısa kenar medyanı {0:.1f}, çizim cm değil (m/mm) olabilir.":
        "La mediana del lado corto de los pilares es {0:.1f}; puede que el dibujo no esté en cm (m/mm).",
    "Kolon merkezi mesafesi sınır geometrisi veya birleşim topolojisi değildir; fiziksel uç desteği doğrulanmadı.":
        "La distancia al centro del pilar no es geometría de contorno ni topología de nudo; no se verificó el apoyo físico del extremo.",
    "Kolon merkezi yakalama açık polyline sınırını sıfır uzunluğa indirecekti; kaynak WCS uçları analizde korundu.":
        "El ajuste al centro del pilar habría reducido el contorno de polilínea abierta a longitud cero; se conservaron en el análisis los extremos SCU de origen.",
    "Kolon merkezine analitik uç yakalama çizgiyi sıfır uzunluğa indiriyordu; ham XY uçları analizde korundu.":
        "El ajuste analítico del extremo al centro del pilar redujo la línea a longitud cero; se conservaron en el análisis los extremos XY brutos.",
    "Kolon merkezlerinin koordinat grubu; kaynak yapı aksı doğrulaması değildir.":
        "Grupo de coordenadas de centros de pilares; no es una verificación de un eje estructural de origen.",
    "Kolon ve perde sayıları geometri adaylarıdır, fiziksel eleman adedi değildir; tekil LINE perde sınırı kayıtları perde_sayisi alanına katılmaz":
        "Los números de pilares y muros son candidatos geométricos, no números de elementos físicos; los contornos de muro de LINE única no se incluyen en el campo perde_sayisi",
    "Kolon ölçüsü güvenilir biçimde doğrulanamadı; minimum kesit kontrolü yapılamadı.":
        "No se pudo verificar de forma fiable la dimensión del pilar; no se pudo hacer el control de sección mínima.",
    "Kolon ölçüsü {0} olduğundan minimum kesit kontrolü yapılamadı.{1}":
        "La dimensión del pilar es {0}, por lo que no se pudo hacer el control de sección mínima.{1}",
    "Kullanıcı kalibrasyonu: 1 {0} = {1:.12g} ham CAD birimi. {2} farklı WCS referans aralığı; aralıkların kaynakça bağımsızlığı ayrıca doğrulanmadı. Koordinatlar ve motor geometrileri ham WCS biriminde kalır.":
        "Calibración del usuario: 1 {0} = {1:.12g} unidades CAD brutas. {2} luces de referencia SCU distintas; la independencia de las fuentes de las luces no se verificó por separado. Las coordenadas y geometrías del motor siguen en unidades SCU brutas.",
    "Kullanımdan kaldırıldı: katman adlandırması yönetmelik konusu değildir; eski raporların okunabilmesi için tutulur.":
        "Obsoleto: la denominación de capas no es un requisito normativo; se conserva para poder leer informes antiguos.",
    "KİRİŞ : {0} adet aday | çift çizgiden eksen {1} | tek çizgi {2} | uç yakalanan {3} | çakışık silinen {4} | sıfır boy silinen {5} | kolon dışı uç {6}":
        "VIGA : {0} candidatos | eje de par de líneas {1} | línea única {2} | extremo ajustado {3} | solapados eliminados {4} | longitud cero eliminados {5} | extremo fuera de pilar {6}",
    "LINE uzunluğu ({0:.12g} ham birim) uç yakalama toleransından küçük/eşit; sıfır boy kabul edilmedi ve kaynak çizgi korundu.":
        "La longitud de la LINE ({0:.12g} unidades brutas) es menor o igual que la tolerancia de ajuste de extremos; no se aceptó la longitud cero y se conservó la línea de origen.",
    "MEASUREMENT başlığı farklı: DWG={0}, üretilen DXF={1}; fiziksel birim kararı değildir.":
        "La cabecera MEASUREMENT es distinta: DWG={0}, DXF generado={1}; no es una decisión de unidad física.",
    "Mekânsal bileşenler yalnız öneridir; kesişen/uzun geometri, yakın başlıksız çizimler ve blok içi üyelik insan veya açık bölge seçimi gerektirebilir.":
        "Los componentes espaciales son solo propuestas; una geometría secante/larga, dibujos cercanos sin título y la pertenencia dentro de bloques pueden requerir a una persona o una elección explícita de área.",
    "Metin kapsamı birden fazla yakın balonla örtüştüğü için etiket ilişkisi belirsiz bırakıldı.":
        "La relación de la etiqueta quedó incierta porque la extensión del texto se solapa con varias burbujas cercanas.",
    "Metin yönü tek başına kullanılmadı; ilişki için eksen içi konum veya ölçüyle desteklenen uç yakınlığı da doğrulanmadı.":
        "La dirección del texto no se usó sola; para la relación no se verificó ni una posición en el eje ni una proximidad al extremo respaldada por una cota.",
    "Mevcut geometri tek başına çift sınır kanıtı sağlamadı.":
        "La geometría existente por sí sola no dio un indicio de doble contorno.",
    "Mevcut geometrik koşulları sağlayan etiket/geometri ilişkisi tekil değil; kaynak etiketi doğrulanmadı.":
        "La relación etiqueta/geometría que cumple las condiciones geométricas actuales no es única; la etiqueta de origen no se verificó.",
    "Mevcut paralellik, genişlik ve örtüşme eşleştirmesi; fiziksel kiriş doğrulaması değildir.":
        "Asociación actual por paralelismo, ancho y solape; no es una verificación física de viga.",
    "Modelspace TEXT; font konturu yaklaşık; INSERT/MTEXT/XCLIP ilişkileri çözümlenmedi.":
        "TEXT del espacio modelo; contorno de fuente aproximado; relaciones INSERT/MTEXT/XCLIP no resueltas.",
    "Modelspace dışındaki layout ve çizim yöneticisi metadata'sı kopyalanmaz":
        "No se copian las presentaciones fuera del espacio modelo ni los metadatos del gestor de dibujos",
    "Mükerrer/silinen çizgi geometrik çakışması tespit edildi.":
        "Se detectó un solape geométrico de líneas duplicadas/eliminadas.",
    "Nesne analiz penceresini kesiyor; tam içerme politikası nedeniyle kaynak geometrisi analize kopyalanmadı.":
        "La entidad cruza la ventana de análisis; según la regla de inclusión completa, su geometría de origen no se copió al análisis.",
    "Nested INSERT dönüşümü çözümlenemedi; kaynak nesne aday olarak dışlandı.":
        "No se pudo resolver la transformación del INSERT anidado; la entidad de origen se excluyó como candidata.",
    "No physical scale is inferred from this observation.":
        "De esta observación no se deduce ninguna escala física.",
    "Not değeri ile geometrik genişlik sayısal olarak aynı; bu tek başına fiziksel ölçüyü doğrulamaz.":
        "El valor de la nota y el ancho geométrico son numéricamente iguales; por sí solo esto no verifica la dimensión física.",
    "Ortak düşey katmandaki sınır açık, eğri, kendini kesen veya düzlemsel ortogonal olmayan geometri olarak çözülemedi":
        "No se pudo resolver el contorno en la capa vertical compartida; es abierto, curvo, autointersecante o no es una geometría ortogonal plana",
    "Ortak katman INSERT geometrisi dönüştürülemedi: {0}":
        "No se pudo transformar la geometría INSERT de la capa compartida: {0}",
    "Ortak katman INSERT içindeki geometri güvenle dönüştürülemedi":
        "No se pudo transformar de forma fiable la geometría dentro del INSERT de la capa compartida",
    "Ortak katman geometrisi geçersiz INSERT ölçeği nedeniyle değerlendirilmedi":
        "La geometría de la capa compartida no se evaluó por una escala de INSERT no válida",
    "Ortak katman iç içe INSERT geometrisi değerlendirilmedi":
        "La geometría de INSERT anidado de la capa compartida no se evaluó",
    "PAFTA_ACADSHARP_READER dosyası bulunamadı: {0}":
        "No se encontró el archivo PAFTA_ACADSHARP_READER: {0}",
    "PERDE : {0} kapalı/outline geometri adayı | eksen {1}":
        "MURO : {0} candidatos geométricos cerrados/contorno | eje {1}",
    "Paftanın başlıkları bir kat kalıp planı değil, detay/tablo/aplikasyon paftası olduğunu gösteriyor (ör. '{0}'). Bölge seçilmeden bulunan eleman sayıları detay ve tablo çizimlerini de içerebilir.":
        "Los títulos del plano indican un plano de detalle/cuadro/replanteo en lugar de una planta de encofrado (p. ej. '{0}'). Sin un área elegida, los números de elementos también pueden incluir dibujos de detalle y cuadros.",
    "Paylaşılan belgede çizim kapsamı belirlenemedi; analiz durduruldu":
        "No se pudo determinar el alcance del dibujo en el documento compartido; análisis detenido",
    "Per-type modelspace and aggregate block-definition inventories are compared. A lower count for recognized geometric types blocks conversion. Aggregate counts do not prove per-block identity, coordinate, topology, INSERT-transform, or full DWG/DXF equivalence.":
        "Se comparan los inventarios por tipo del espacio modelo y los inventarios globales de las definiciones de bloque. Un número menor de tipos geométricos reconocidos bloquea la conversión. Los números globales no prueban la identidad por bloque, las coordenadas, la topología, la transformación INSERT ni la equivalencia DWG/DXF completa.",
    "Perde adayı en/boy oranı (uzun/kalınlık={0:.2f} < {1:.1f}) sınırının altında; eleman türü ek kanıtla belirlenmeli":
        "La relación de lados del muro candidato está por debajo del límite (longitud/espesor={0:.2f} < {1:.1f}); el tipo de elemento debe determinarse con otros indicios",
    "Perde geometrisi kesin doğrulanamadı":
        "No se pudo verificar con certeza la geometría del muro",
    "Perde kalınlığı fiziksel eşiğe göre karşılaştırılmadı; ölçek çelişkili veya bağımsız fiziksel doğrulama için yetersiz.":
        "El espesor del muro no se comparó con el umbral físico; la escala es contradictoria o insuficiente para una verificación física independiente.",
    "Plan bağlamı için analiz bölgesi belirtilmedi; kaynak etiket eşlemesi belirsiz bırakıldı.":
        "No se dio un área de análisis para el contexto de la planta; la asociación de etiquetas de origen quedó incierta.",
    "Plan başlığı veya iki yapısal etiket ailesi yalnız öneri düzeyinde plan kanıtı sağlıyor":
        "Un título de planta o dos familias de etiquetas estructurales dan indicios de planta solo a nivel de propuesta",
    "Plan başlığı/taşıyıcı etiket aileleri ile kesit/detay başlığı aynı mekânsal bileşende; otomatik üyelik güvenli değil":
        "El título de planta/las familias de etiquetas estructurales y un título de sección/detalle están en el mismo componente espacial; una pertenencia automática no es segura",
    "Plan geometrisi bir taşıyıcı blok (INSERT) içinde; tüm pafta bölge analizindeki kuralla düzleştirilerek analiz edildi. Ölçü (DIMENSION) gibi desteklenmeyen türler eleman motorlarına aktarılmadı, aks ve etiket okuması kaynak paftadan yapıldı.":
        "La geometría de la planta está en un bloque contenedor (INSERT); se descompuso y analizó con la misma regla que el análisis de área de todo el plano. Tipos no compatibles como las cotas (DIMENSION) no se pasaron a los motores de elementos; ejes y etiquetas se leyeron del plano de origen.",
    "Plan kesit geometrisi, aynı çizimde birden fazla açık kolon/perde detay başlığında tekrarlanan tekil kesit sınıfıyla uyuşuyor; bu pafta içi sınıf kanıtıdır, fiziksel birim veya yönetmelik değerlendirmesi değildir":
        "La geometría de sección de la planta coincide con una clase de sección única repetida en más de un título explícito de detalle de pilar/muro del mismo dibujo; es un indicio de clase interno del plano, no una evaluación de la unidad física ni de la norma",
    "Poligonun kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "No se pudo verificar que el polígono sea una viga; se conservó como candidato.",
    "Polyline kapalı, düz kenarlı dikdörtgen olarak doğrulanamadı; kiriş adayı üretilmedi.":
        "No se pudo verificar la polilínea como rectángulo cerrado de lados rectos; no se produjo ninguna viga candidata.",
    "Referans kaynağı boş olamaz":
        "La fuente de la referencia no puede estar vacía",
    "Seçili WCS bölgesinde farklı DIMLFAC bağlamları var. Bu değerler fiziksel ölçeği kanıtlamaz; çizim planı ve detay bölgeleri ayrılmadan fiziksel ön kontrol güvenli sayılamaz.":
        "En el área SCU elegida hay contextos DIMLFAC distintos. Estos valores no prueban la escala física; la preselección física solo puede considerarse segura una vez separadas las áreas de planta y de detalle.",
    "Seçili aks LINE koordinatları sonlu değil; geometri dışlandı.":
        "Las coordenadas de la LINE de eje elegida no son finitas; se excluyó la geometría.",
    "Seçili aks katmanındaki çizgi dışı geometri aks olarak yorumlanmadı.":
        "La geometría no lineal de la capa de ejes elegida no se interpretó como eje.",
    "Seçili analiz bağlamında tekil kaynak KZ etiketi eşleşmesi doğrulanamadı; INSERT içi metinler eşleştirilmedi.":
        "En el contexto de análisis elegido no se pudo verificar una asociación única con una etiqueta KZ de origen; los textos dentro de los INSERT no se asociaron.",
    'Seçili analiz bağlamında yön, ortak sınır aralığı ve kesit şeridi koşullarını sağlayan tekil kiriş etiketi bulunamadı.':
        'No se encontró una etiqueta única de viga que cumpla dirección, intervalo común de bordes y franja de sección en el contexto elegido.',
    "Kaynak INSERT zincirinden WCS'ye taşınan etikette yön, katman ve tekil eşleşme koşulları sağlandı; ölçek ve fiziksel kiriş doğrulanmış sayılmaz.":
        'La etiqueta transformada de la cadena INSERT de origen a WCS cumple dirección, capa y asociación única; la escala y la viga física siguen sin verificar.',
    "Seçili analiz bölgesinde kesit/detay/merdiven/donatı bağlamı başlığı bulundu. Bu geometri otomatik olarak ana plan elemanı veya aynı kalibrasyon alanı sayılmadı; başlık ve WCS bağlamını inceleyip plan ile detayları ayrı analiz edin.":
        "En el área de análisis elegida se encontró un título de contexto de sección/detalle/escalera/armado. Esta geometría no se consideró automáticamente elemento principal de la planta ni la misma área de calibración; revise el título y el contexto SCU y analice la planta y los detalles por separado.",
    "Seçili düşey eleman katmanında LINE uçlarından basit, kapalı ve kendini kesmeyen kontur kuruldu; ortogonal olmayan geometri için fiziksel kesit veya eleman türü çıkarılmadı":
        "En la capa de elementos verticales elegida se construyó, a partir de extremos de LINE, un contorno simple, cerrado y sin autointersección; para una geometría no ortogonal no se dedujeron sección física ni tipo de elemento",
    "Seçili düşey eleman katmanında LINE uçlarından topolojik olarak kapalı, düzlemsel ve basit bileşik kontur kuruldu; fiziksel eleman türü ayrıca doğrulanmadı":
        "En la capa de elementos verticales elegida se construyó, a partir de extremos de LINE, un contorno compuesto topológicamente cerrado, plano y simple; el tipo físico del elemento no se verificó por separado",
    "Seçili katman ve bölgede KZ etiketleri var, ancak hiçbir ilişki doğrulanmadı.":
        "Hay etiquetas KZ en la capa y el área elegidas, pero no se verificó ninguna relación.",
    "Seçili katmandaki HATCH tek, kapalı, düzlemsel ve doğrulanmış dikdörtgen sınır olarak çözülemedi; kolon adayı üretilmedi.":
        "No se pudo resolver el HATCH de la capa elegida como un único contorno rectangular cerrado, plano y verificado; no se produjo ningún pilar candidato.",
    "Seçili katmandaki eski POLYLINE kapalı, düz kenarlı ve doğrulanmış dikdörtgen 2D kesit olarak çözülemedi.":
        "No se pudo resolver la POLYLINE antigua de la capa elegida como sección 2D rectangular cerrada, de lados rectos y verificada.",
    "Seçili katmandaki eğik LINE aks olarak sınıflandırılmadı.":
        "Una LINE inclinada de la capa elegida no se clasificó como eje.",
    "Seçili kaynak katman ve analiz bölgesinde doğrudan modelspace KZ etiketi bulunamadı.":
        "En la capa de origen y el área de análisis elegidas no se encontró ninguna etiqueta KZ directa del espacio modelo.",
    "Seçili kiriş katmanında blok içi kaynak geometri bulundu; bu çağrı yolunda blok dönüşüm zinciri kiriş eşleştirmesine aktarılmadı.":
        "En la capa de vigas elegida se encontró geometría de origen dentro de bloques; en esta ruta de llamada la cadena de transformaciones de los bloques no se pasó a la asociación de vigas.",
    "Seçili kiriş katmanındaki HATCH sınırı otomatik olarak kiriş kabul edilmedi; çevrim, boşluk ve sınır ilişkisinin insan incelemesi gerekir.":
        "El contorno HATCH de la capa de vigas elegida no se aceptó automáticamente como viga; las relaciones de lazo, hueco y contorno requieren revisión humana.",
    "Seçili kiriş katmanındaki açık polyline iki noktalı, düzlemsel ve düz bir sınır olarak çözülemedi; kaynak geometri korundu.":
        "No se pudo resolver la polilínea abierta de la capa de vigas elegida como contorno recto, plano y de dos puntos; se conservó la geometría de origen.",
    "Seçili kolon katmanında doğrulanmış kesit; yapı türü adaydır":
        "Sección verificada en la capa de pilares elegida; el tipo estructural es un candidato",
    "Seçili kolon katmanında iç içe INSERT geometrisi bulundu; dönüşüm zinciri bu analiz yolunda çözümlenmedi.":
        "En la capa de pilares elegida se encontró geometría de INSERT anidado; la cadena de transformaciones no se resolvió en esta ruta de análisis.",
    "Seçili perde katmanındaki {0} nesnesi motor tarafından desteklenmiyor":
        "La entidad {0} de la capa de muros elegida no es compatible con el motor",
    "Seçili planın dışında kalan kaynak aks geometrisi bağlamsal inceleme adayı olarak korundu; kaynak aks sayısına eklenmedi.":
        "La geometría de ejes de origen fuera de la planta elegida se conservó como candidato de contexto a revisar; no se añadió al recuento de ejes de origen.",
    "Sonlu olmayan koordinat içeren LINE kiriş analizi dışında bırakıldı.":
        "Una LINE con una coordenada no finita se excluyó del análisis de vigas.",
    "Sonlu olmayan koordinat içeren polyline kolon analizi dışında bırakıldı.":
        "Una polilínea con una coordenada no finita se excluyó del análisis de pilares.",
    "Sonlu olmayan yarıçaplı dairesel kolon geometrisi analiz dışında bırakıldı.":
        "Una geometría de pilar circular con radio no finito se excluyó del análisis.",
    "Sıfır veya geçersiz ölçekli INSERT perde geometrisine dönüştürülmedi":
        "Un INSERT con escala nula o no válida no se convirtió en geometría de muro",
    "Sıfır/negatif yarıçaplı dairesel kolon elendi (r={0})":
        "Pilar circular con radio nulo/negativo eliminado (r={0})",
    "Sıfıra yakın uzunluktaki aks katmanı LINE nesnesi dışlandı.":
        "Se excluyó una LINE de la capa de ejes con longitud casi nula.",
    "Sınır doğrulanmadı; perde türü belirlenmedi":
        "Contorno no verificado; tipo de muro no determinado",
    "Sınır doğrulanmış dikdörtgen değil":
        "El contorno no es un rectángulo verificado",
    "Taşıyıcı blok düzleştirilerek analiz edildi; çıktı kaynak dosyanın blok yapısını korumaz. Kaynak dosyadan farklı bir çıktı yolu verin.":
        "El bloque contenedor se analizó descompuesto; la salida no conserva la estructura de bloques del archivo de origen. Indique una ruta de salida distinta del archivo de origen.",
    "Tek etiketli balona bağlı; aynı kaynak bağlamında başka aks çizgisiyle devam/kesişim kanıtı yok.":
        "Unido a una sola burbuja con etiqueta; no hay indicio de continuación/cruce con otro eje en el mismo contexto de origen.",
    "Tek etiketli balonla sınırlı çizgi parçası tam kaynak aks sayılmadı; belirsiz geometri adayı olarak korundu.":
        "Un segmento de línea limitado por una sola burbuja con etiqueta no se contó como eje de origen completo; se conservó como candidato geométrico incierto.",
    "Tek kolon merkezi ve ek geometrik/kaynak kanıtı yok; düşük kanıtlı referanstır.":
        "Un solo centro de pilar y ningún otro indicio geométrico/de origen; es una referencia de indicio débil.",
    "Tek çizgi perde sınır kalınlığını doğrulamıyor":
        "Una línea única no verifica el espesor del contorno del muro",
    "Tek çizginin kiriş olduğu doğrulanamadı; aday olarak korundu.":
        "No se pudo verificar que la línea única sea una viga; se conservó como candidata.",
    "Tekil K etiketi gövdesi ve aynı koridorda ölçülen sınır aralığıyla uyumlu ayrı kesit notu bulundu; kaynak çizgi ve metin ilişkisi inceleme adayıdır, fiziksel kiriş doğrulanmadı.":
        "Se encontró una nota de sección aparte, coherente con el cuerpo de una etiqueta K única y con la separación del contorno medida en el mismo pasillo; la relación línea de origen/texto es un candidato a revisar, la viga física no se verificó.",
    "Tekil LINE çifti tekrarlanan aks etiketi taşıyan kapalı sembol çevriminin kenarlarıdır; kiriş sınıflandırılmadı.":
        "El par de LINE único forma los lados de un lazo de símbolo cerrado con una etiqueta de eje repetida; no se clasificó como viga.",
    "Tekil kaynak KZ etiketi ilişkisi kurulmadığı için kesit notu geometrik genişlikle karşılaştırılmadı.":
        "Como no se estableció una relación única con una etiqueta KZ de origen, la nota de sección no se comparó con el ancho geométrico.",
    "Tekrarlanan açık kaynak çizim topolojisi nedeniyle aday kesin geometrik kiriş olarak sunulmadı; geometri ve handlelar korundu.":
        "Debido a una topología de dibujo de origen abierta repetida, el candidato no se presentó como viga geométrica segura; se conservaron la geometría y los handles.",
    "Tekrarlanan paralel çizgi konumlarının bir ucu ortak tabana, diğer uçları yaklaşık doğrusal değişen sınıra oturuyor. Bu, eğik taşıyıcı sınırında farklı boyda nervür/ikincil çizgi örüntüsünü destekler; tek başına nervür veya fiziksel sınıf kanıtı değildir.":
        "Un extremo de las posiciones de líneas paralelas repetidas está en una base común y los otros en un contorno que varía de forma aproximadamente lineal. Esto apunta a un patrón de nervios/líneas secundarias de longitud variable sobre un contorno de apoyo inclinado; por sí solo no es un indicio de nervio ni de clase física.",
    "Tüm dosyadaki geometrik adaylar; kat/plan ayrımı yapılmadı":
        "Candidatos geométricos en todo el archivo; sin separación por planta/nivel",
    "Tüm kayıtlar KalibrasyonReferansi olmalıdır":
        "Todos los registros deben ser KalibrasyonReferansi",
    "UYARI: seçilen birim {0}, DXF başlığı {1}; birim doğrulanmadı":
        "AVISO: unidad elegida {0}, cabecera DXF {1}; unidad no verificada",
    "Uzun dikdörtgen ve kiriş bağlantısı var; tekil kaynak eleman etiketi bulunmadığından kolon/perde türü açık kaldı":
        "Rectángulo alargado unido a una viga; al no haber una etiqueta de origen única del elemento, el tipo pilar/muro quedó abierto",
    "Uzun kesit: kolon/perde türü için ek kanıt gerekli":
        "Sección alargada: se necesitan más indicios para el tipo pilar/muro",
    "Uçları uzak ({0:.2f} > {1}) açık kolon polyline'ı kapatılmadı":
        "Polilínea de pilar abierta con extremos lejanos ({0:.2f} > {1}) no cerrada",
    "Uçları yakın ({0:.2f} <= {1}) açık kolon polyline'ı kapatıldı":
        "Polilínea de pilar abierta con extremos cercanos ({0:.2f} <= {1}) cerrada",
    "WCS başlangıç ve bitiş koordinatları aynı olan sıfır boylu LINE elendi.":
        "Se eliminó una LINE de longitud cero con coordenadas SCU de inicio y fin iguales.",
    "WCS koordinatı":
        "Coordenada SCU",
    "WCS noktaları aynı boyutta olmalıdır":
        "Los puntos SCU deben tener la misma dimensión",
    "WCS noktası 2 veya 3 koordinat içermelidir":
        "Un punto SCU debe contener 2 o 3 coordenadas",
    "XCLIP içeren INSERT aks geometrisi güvenle çözümlenemedi.":
        "No se pudo resolver de forma fiable la geometría de ejes INSERT con XCLIP.",
    "XCLIP içeren INSERT bölgede çözülmez; iç içe INSERT en fazla 16 seviye açılır":
        "Un INSERT con XCLIP no se resuelve en el área; los INSERT anidados se expanden hasta 16 niveles",
    "XCLIP içeren INSERT perde analizi dışında bırakıldı":
        "Se excluyó un INSERT con XCLIP del análisis de muros",
    "XCLIP içeren ortak katman INSERT geometrisi değerlendirilmedi":
        "La geometría INSERT de la capa compartida con XCLIP no se evaluó",
    "XCLIP sınırı çözümlenemediği için INSERT içindeki aks geometrisi okunmadı.":
        "La geometría de ejes dentro del INSERT no se leyó porque no se resolvió el contorno XCLIP.",
    "XDATA ve özel nesne dictionary ilişkilerinin tamamı garanti edilmez":
        "No se garantizan todas las relaciones XDATA ni de diccionarios de objetos personalizados",
    "XY plan izdüşümü sıfır olan fakat WCS uçları farklı LINE kiriş ekseni olarak işlenmedi; kaynak nesne korundu.":
        "Una LINE con proyección en planta XY nula pero extremos SCU distintos no se trató como eje de viga; se conservó la entidad de origen.",
    "Yakın etiket/ölçü notunun özgün kaynak handle ilişkisi doğrulanamadı.":
        "No se pudo verificar la relación con el handle de origen original de la etiqueta/nota de cota cercana.",
    "Yakın ölçü notu ile doğrulanmış geometri çelişiyor; ilişki doğrulanmadı":
        "La nota de cota cercana contradice la geometría verificada; la relación no se verificó",
    "Yalnız ONERI durumundaki etiket ölçeği kalibrasyona çevrilebilir":
        "Solo una escala de etiquetas en estado ONERI puede convertirse en calibración",
    "Yalnız inceleme metriği; etiket eşleşmesi veya fiziksel kiriş kanıtı değildir.":
        "Solo métrica de control; no es una asociación de etiqueta ni un indicio de viga física.",
    "Yalnız kayan nokta yuvarlaması: 8 koordinat ULP'si belirsizlik aralığının alt fiziksel mesafesine bölünür ve 8 katsayı ULP'si eklenir; çizim veya mühendislik toleransı değildir.":
        "Solo redondeo en coma flotante: 8 ULP de coordenada se dividen por la distancia física inferior del intervalo de incertidumbre y se suman 8 ULP de coeficiente; no es una tolerancia de dibujo ni de ingeniería.",
    "Yalnız kayan-nokta sayısal gürültüsü seviyesindeki koordinatlar gruplandı; CAD yakınlık eşiği kullanılmadı.":
        "Solo se agruparon coordenadas al nivel del ruido numérico de coma flotante; no se usó ningún umbral de proximidad CAD.",
    "Yalnızca {0} geometrik örnek var (en az {1} bağımsız kaynak ve bir doğrulanmış dikdörtgen gerekli)":
        "Solo {0} muestras geométricas (se necesitan al menos {1} fuentes independientes y un rectángulo verificado)",
    "Yerel HATIL kesit notu ve paralel sınır genişliği uyumlu; geometrik kayıt hatıl bağlamı adayıdır, normal kat kirişi veya fiziksel eleman doğrulanmadı.":
        "La nota de sección HATIL local y el ancho del contorno paralelo coinciden; el registro geométrico es un candidato en contexto de zuncho (hatıl), no se verificó una viga de planta ordinaria ni un elemento físico.",
    "Yerel plan etiketi geometriyle ilişkilendirildi; kaynak detay başlığı kesin yapı türü vermiyor.":
        "La etiqueta de planta local se asoció a la geometría; el título de detalle de origen no da un tipo estructural seguro.",
    "Yerel plan etiketi, aynı kodu taşıyan perde detay başlığıyla eşleşti; bu pafta içi sınıflandırma kanıtıdır, fiziksel doğrulama veya yönetmelik sonucu değildir.":
        "La etiqueta de planta local coincidió con un título de detalle de muro con el mismo código; es un indicio de clasificación interno del plano, no una verificación física ni un resultado normativo.",
    "aks tahmini : {0} adet kolon merkezinden türetildi; kaynak aks değildir ve doğrulanmamıştır":
        "estimación de ejes : derivada de {0} centros de pilares; no es un eje de origen y no está verificada",
    "analiz bölgesi : {0} | politika: {1}":
        "área de análisis : {0} | regla: {1}",
    "aynalanmış (negatif ölçekli) yerleşim":
        "inserciones en espejo (escala negativa)",
    "birim : {0} | başlık $INSUNITS={1} ({2}) | karar kaynağı: {3} | durum: {4}":
        "unidad : {0} | cabecera $INSUNITS={1} ({2}) | fuente de la decisión: {3} | estado: {4}",
    "blockDefinitionCount is missing or invalid":
        "blockDefinitionCount ausente o no válido",
    "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez":
        "dogrudan_modelspace_TEXT_MTEXT; INSERT_ici_etiketler_eslestirilmez",
    "doğrulanmış dikdörtgen veya daire çapı örneği yok":
        "no hay muestras verificadas de rectángulo ni de diámetro de círculo",
    "aynı katmanlarda başka CAD gösterimiyle (eski POLYLINE, tarama veya dört çizgi) çizilmiş doğrulanmış kesitler {0} birimini destekliyor, polyline/daire kanıtı ise {1}; otomatik seçim yapılmadı":
        'secciones verificadas dibujadas con otra representación CAD en las mismas capas (POLYLINE antigua, sombreado o cuatro líneas) indican la unidad {0}, mientras que las polilíneas/círculos indican {1}; no se hizo una elección automática',
    "doğrulanmış geometrik ölçüler farklı birim aralıklarına düşüyor; otomatik seçim yapılmadı":
        "las dimensiones geométricas verificadas caen en rangos de unidades distintos; no se hizo ninguna elección automática",
    "doğrulanmış geometrik ölçüler güvenilir aralığa uymuyor (medyan {0:.2f})":
        "las dimensiones geométricas verificadas no entran en ningún rango fiable (mediana {0:.2f})",
    "dwg_okuyucu yalnızca .dwg girdisi için kullanılabilir":
        "dwg_okuyucu solo puede usarse con una entrada .dwg",
    "düşey eleman adayları : {0} (kesin yapı türü değildir)":
        "elementos verticales candidatos : {0} (no es un tipo estructural seguro)",
    "dışlanan nesneler : {0} | nedenler: {1}":
        "entidades excluidas : {0} | motivos: {1}",
    "en az 6":
        "al menos 6",
    "entityCount is missing or invalid":
        "entityCount ausente o no válido",
    "fiziksel ön kontrol: {0}":
        "preselección física: {0}",
    "geometri ve WCS koordinatları: ham CAD birimi":
        "geometría y coordenadas SCU: unidades CAD brutas",
    "geometrik eşleştirme ölçek uyarısı: {0}":
        "aviso de escala de la asociación geométrica: {0}",
    "geometrik ve belirsiz aday toplamı":
        "total de candidatos geométricos e inciertos",
    "geometrik ölçüler tutarlı bir birim aralığını desteklemiyor; otomatik seçim yapılmadı":
        "las dimensiones geométricas no respaldan un rango de unidades coherente; no se hizo ninguna elección automática",
    "giriş : {0}":
        "entrada : {0}",
    "kalibrasyon_sonucu KalibrasyonSonucu olmalıdır":
        "kalibrasyon_sonucu debe ser un KalibrasyonSonucu",
    "katman adı geometri nesnesi varlığını kanıtlamaz":
        "un nombre de capa no prueba la existencia de entidades geométricas",
    "kaynak aks geometrisi inceleme adayı: {0}; aks sayısına dahil değildir":
        "candidato a revisar de geometría de eje de origen: {0}; no incluido en el recuento de ejes",
    "kaynak akslar: {0} LINE kaynak gözlemi | {1} benzersiz koordinat doğrultusu ({2} düşey, {3} yatay)":
        "ejes de origen: {0} observaciones de origen LINE | {1} direcciones de coordenada únicas ({2} verticales, {3} horizontales)",
    "kaynak_belge yalnızca analiz bölgesi veya tek plan beyanıyla kullanılabilir":
        "kaynak_belge solo puede usarse con un área de análisis o una declaración de planta única",
    "kiriş adayları : {0} geometrik eşleşme | {1} belirsiz":
        "vigas candidatas : {0} asociaciones geométricas | {1} inciertas",
    "kiriş kanıtları: geometrik çift={0} | kaynak KZ eşleşmesi={1} | etiket belirsiz={2} | uç desteği belirsiz={3} | fiziksel kiriş doğrulandı={4}":
        "indicios de viga: par geométrico={0} | asociación KZ de origen={1} | etiqueta incierta={2} | apoyo de extremo incierto={3} | viga física verificada={4}",
    "missing block or invalid scale":
        "bloque ausente o escala no válida",
    "modelspaceTypeCounts does not reconcile with entityCount":
        "modelspaceTypeCounts no coincide con entityCount",
    "motor aday sayaçları: kolon={0} | perde={1} (bağımsız motor sonuçları; tekil eleman sayısı değildir)":
        "contadores de candidatos del motor: pilar={0} | muro={1} (resultados independientes del motor; no es un número único de elementos)",
    "not: kiris_sayisi ve guvenilir_kiris_sayisi fiziksel kiriş adedi değildir.":
        "nota: kiris_sayisi y guvenilir_kiris_sayisi no son números de vigas físicas.",
    "olcek_modeli bir OlcekModeli olmalıdır":
        "olcek_modeli debe ser un OlcekModeli",
    "ortak katman bileşik kesit inceleme adayları: {0} (geometrik şekil kaydı; fiziksel perde türü doğrulanmadı)":
        "candidatos a revisar de sección compuesta en capa compartida: {0} (registro de forma geométrica; tipo físico de muro no verificado)",
    "perde sınırı olarak incelenen tekil LINE kaydı: {0} (fiziksel perde sayısına dahil edilmedi; tek/çift sınır çizgileri belirsizdir)":
        "registro de LINE única verificado como contorno de muro: {0} (no incluido en el número físico de muros; las líneas de contorno simples/dobles son inciertas)",
    "reader protocolVersion={0!r}; required version is 1":
        "protocolVersion del lector={0!r}; la versión requerida es 1",
    "source modelspace/block entity type inventories are missing":
        "faltan los inventarios de tipos de entidad del espacio modelo/de los bloques de origen",
    "sınır sonlu değil":
        "contorno no finito",
    "sınır yok":
        "sin contorno",
    "tekil dikey geometri: {0} aday (kesin yapı elemanı adedi değildir)":
        "geometría vertical única: {0} candidatos (no es un número seguro de elementos portantes)",
    "yan süreç rapor üretmedi":
        "el programa auxiliar no produjo ningún informe",
    "yeterli geometri {0} birimini destekliyor; başlıkla çelişki otomatik çözülemedi":
        "una geometría suficiente respalda la unidad {0}; el conflicto con la cabecera no se resolvió automáticamente",
    "yönetmelik profili : {0} (deneysel; Avrupa paftasıyla doğrulanmadı)":
        "perfil normativo : {0} (experimental; no validado en un plano europeo)",
    "{0} adet kolonsuz aks kesişimi tespit edildi":
        "Se detectaron {0} intersecciones de ejes sin pilar",
    "{0} adı {1} bağlamına işaret ediyor; otomatik geometri katmanı seçilmedi.":
        "El nombre {0} remite al contexto {1}; no se eligió automáticamente ninguna capa de geometría.",
    "{0} birden fazla kategoriyle eşleşiyor: {1}":
        "{0} coincide con más de una categoría: {1}",
    "{0} bloğunda sıfır ölçek bulundu, hayalet kolon oluşturulmadı":
        "Escala nula encontrada en el bloque {0}; no se creó ningún pilar fantasma",
    "{0} bloğunda sıfır ölçek bulundu.":
        "Escala nula encontrada en el bloque {0}.",
    "{0} bloğunda {1} {2}; geometri dönüşümle doğru okunur.":
        "Bloque {0}: {1} {2}; la geometría se lee correctamente mediante la transformación.",
    "{0} bloğunda çakışık geometri tespit edildi":
        "Se detectó geometría solapada en el bloque {0}",
    "{0} contains invalid entity counts":
        "{0} contiene números de entidades no válidos",
    "{0} kategorisinde tanınan katman yok.":
        "No se reconoció ninguna capa en la categoría {0}.",
    "{0} katman otomatik tanınamadı.":
        "No se pudieron reconocer automáticamente {0} capas.",
    "{0} katmanında yalnız metin/ölçülendirme nesneleri var; otomatik geometri katmanı seçilmedi.":
        "La capa {0} solo contiene textos/cotas; no se eligió automáticamente ninguna capa de geometría.",
    "{0} kiriş ucu kolon merkezine bağlanmadı":
        "{0} extremos de viga no se unieron a un centro de pilar",
    "{0} kirişle ilişkili olabilir; katman adı tek başına otomatik seçim için yeterli değil.":
        "{0} puede referirse a vigas; el nombre de la capa por sí solo no basta para una elección automática.",
    "{0} sonlu sayı olmalıdır":
        "{0} debe ser un número finito",
    "Çakışık dairesel kolon elendi":
        "Pilar circular solapado eliminado",
    "Çakışık kiriş çizgisi elendi":
        "Línea de viga solapada eliminada",
    "Çakışık kolon polyline'ı elendi":
        "Polilínea de pilar solapada eliminada",
    "Çizim birimi güvenilir biçimde belirlenemedi: {0}{1}. Analiz yapılmadı. DXF $INSUNITS başlığını doğrulayın veya birimi açıkça seçin (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).":
        "No se pudo determinar de forma fiable la unidad del dibujo: {0}{1}. No se realizó ningún análisis. Revise la cabecera DXF $INSUNITS o elija la unidad explícitamente (Python: birim_zorla='mm'/'cm'/'m', CLI: --birim mm|cm|m).",
    "Çizim içi kesit ölçüleri: kullanıcı doğrulamalı proje ölçeği; bağımsız fiziksel doğrulama ve {0} uygunluk sonucu değildir.":
        "Dimensiones de sección internas del dibujo: escala del proyecto verificada por el usuario; no es una verificación física independiente ni un resultado de conformidad {0}.",
    "Ölçek dönüşümü temsil edilebilir aralığın dışında":
        "La conversión de escala está fuera del rango representable",
    "Ölçek katsayısı analiz aralığında temsil edilebilir olmalıdır":
        "El factor de escala debe poder representarse en el rango de análisis",
    "Ölçek katsayısı analiz eşiklerinde temsil edilebilir olmalıdır":
        "El factor de escala debe poder representarse en los umbrales de análisis",
    "Ölçek katsayısı sonlu ve pozitif olmalıdır":
        "El factor de escala debe ser finito y positivo",
    "Ölçek çelişkisi saptanmadı; boyut bulguları koşullu ön taramadır, fiziksel eleman sınıfı veya yönetmelik uygunluğu doğrulamaz.":
        "No se detectó ningún conflicto de escala; los hallazgos dimensionales son una preselección condicional y no verifican la clase física del elemento ni la conformidad normativa.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Preselección: el diámetro del contorno circular verificado ({0:.1f} {1}) es menor que el valor {2:.1f} {3} indicado en EN 1998-1:2004 5.5.1.2.2 para pilares sísmicos primarios de clase de ductilidad DCH. La clase física del elemento, la clase de ductilidad y la aplicabilidad del apartado no pueden determinarse a partir de este plano; no es un hallazgo de incumplimiento.",
    "Ön tarama: doğrulanmış dairesel sınır çapı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Preselección: el diámetro del contorno circular verificado ({0:.1f} {1}) es menor que el valor {2:.1f} {3} indicado en TBDY 2018 7.3.1.1 (Reglamento sísmico turco de edificación) para pilares de ductilidad alta. La clase física del elemento, el nivel de ductilidad y la aplicabilidad del apartado no pueden determinarse a partir de este plano; no es un hallazgo de incumplimiento.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), EN 1998-1:2004 5.5.1.2.2'de DCH sınıfı birincil deprem kolonları için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik sınıfı ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Preselección: el lado corto del contorno rectangular verificado ({0:.1f} {1}) es menor que el valor {2:.1f} {3} indicado en EN 1998-1:2004 5.5.1.2.2 para pilares sísmicos primarios de clase de ductilidad DCH. La clase física del elemento, la clase de ductilidad y la aplicabilidad del apartado no pueden determinarse a partir de este plano; no es un hallazgo de incumplimiento.",
    "Ön tarama: doğrulanmış dikdörtgen sınırın kısa kenarı ({0:.1f} {1}), TBDY 2018 7.3.1.1'de yüksek süneklik düzeyli kolonlar için verilen {2:.1f} {3} değerinin altında. Fiziksel eleman sınıfı, süneklik düzeyi ve hükmün uygulanabilirliği bu paftadan belirlenemedi; bu bir yönetmelik aykırılığı sonucu değildir.":
        "Preselección: el lado corto del contorno rectangular verificado ({0:.1f} {1}) es menor que el valor {2:.1f} {3} indicado en TBDY 2018 7.3.1.1 (Reglamento sísmico turco de edificación) para pilares de ductilidad alta. La clase física del elemento, el nivel de ductilidad y la aplicabilidad del apartado no pueden determinarse a partir de este plano; no es un hallazgo de incumplimiento.",
    "Özel ölçek tek fiziksel referansa dayanıyor; bağımsız ikinci referansla tutarlılık kontrolü yok.":
        "La escala personalizada se basa en una sola referencia física; no hay control de coherencia con una segunda referencia independiente.",
    "çıkış : {0}":
        "salida : {0}",
    "ölçülen oran 6.0 ±0.001: tam 6 kabul edildi (TBDY 2018 7.6.1.2 \"en az altı\")":
        "relación medida 6.0 ±0.001: tomada como exactamente 6 (TBDY 2018 7.6.1.2, Reglamento sísmico turco de edificación: «al menos seis»)",
    "özel ölçek: 1 {0} = {1:.12g} ham CAD birimi | durum: {2} | referans: {3} (farklı WCS aralığı: {4}; kaynakların bağımsızlığı doğrulanmadı)":
        "escala personalizada: 1 {0} = {1:.12g} unidades CAD brutas | estado: {2} | referencias: {3} (luces SCU distintas: {4}; independencia de las fuentes no verificada)",
    "İki kaynak sınır çizgisinin ortak boyuna aralığı ve genişliği doğrulanamadı.":
        "No se pudieron verificar el rango longitudinal común ni el ancho de las dos líneas de contorno de origen.",
    "İsteğe bağlı ACadSharp yan süreci bulunamadı. Araç paketini derleyin veya PAFTA_ACADSHARP_READER ile çalıştırılabilir dosya/DLL yolunu belirtin.":
        "No se encontró el programa auxiliar opcional ACadSharp. Compile el paquete de herramientas o indique la ruta del ejecutable/DLL con PAFTA_ACADSHARP_READER.",
    "İç içe INSERT geometrisi perde analizine katılmadı":
        "La geometría de INSERT anidado no se incluyó en el análisis de muros",
    "İç içe INSERT'in analiz bölgesiyle ilişkisi hesaplanamadı; geometri dışlandı.":
        "No se pudo calcular la relación del INSERT anidado con el área de análisis; se excluyó la geometría.",
    "… {0} ek okuyucu bildirimi":
        "… otros {0} avisos del lector",
    "kolon katmanlarında yalnız dört ayrı çizgiden oluşan {0} dikdörtgen var (polyline, daire veya tarama yok); kısa kenar medyanı {1:g} çizim birimi: mm ise {2:g} cm, cm ise {3:g} cm, m ise {4:g} cm. Çizgi dikdörtgenleri birimi tek başına belirlemez; kolonlar sembol olarak çizilmiş de olabilir":
        "las capas de pilares solo contienen {0} rectángulos hechos de cuatro líneas sueltas (ni polilínea, ni círculo, ni sombreado); mediana del lado corto {1:g} unidades de dibujo: {2:g} cm si es mm, {3:g} cm si es cm, {4:g} cm si es m. Los rectángulos de líneas por sí solos no determinan la unidad; los pilares también pueden estar dibujados como símbolos",
    " (hepsi aynı ölçüde)":
        " (todos del mismo tamaño)",
    "Aynı katmandaki dikdörtgen kolonların kısa kenar medyanının dörtte birinden küçük {0} daire kolon sayılmadı (işaret noktası veya donatı çizimi gibi); kaynak nesneler korundu.":
        "{0} círculos menores que la cuarta parte de la mediana del lado corto de los pilares rectangulares de la misma capa no se contaron como pilares (dibujados como puntos de referencia o barras); los objetos de origen se conservaron.",
    " Seçili bölgede yeterli kolon etiketi yok; ölçek paftanın tamamındaki kolon etiketlerinden okundu, bölgedeki kolonlar aynı ölçeği doğruluyor.":
        " El área elegida tiene muy pocas etiquetas de pilares; la escala se leyó de las etiquetas de pilares de todo el plano y los pilares del área la confirman.",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; en/boy oranı {1}; yalnız geometrik aday":
        "Par de líneas paralelas abiertas de igual longitud en la capa de muros; etiqueta de elemento ({0}) con separación coincidente en la franja; relación {1}; solo candidato geométrico",
    "Perde katmanında eş boylu, uçları açık paralel çizgi çifti; aralığı eşleşen eleman etiketi ({0}) şeritte; oran geometrik perde adaylığı için {1}":
        "Par de líneas paralelas abiertas de igual longitud en la capa de muros; etiqueta de elemento ({0}) con separación coincidente en la franja; relación para un candidato a muro geométrico {1}",
    "Perde katmanı perde etiketlerinden seçildi: {0} ({1}/{2} etiket, etiketin iki ölçüsü çizgi çiftiyle eşleşti)":
        "Capa de muros elegida a partir de las etiquetas de muros: {0} ({1}/{2} etiquetas; las dos dimensiones de la etiqueta coinciden con un par de líneas)",
    "TBDY":
        "TBDY (Reglamento sísmico turco de edificación)",
    "EN 1998-1":
        "EN 1998-1 (Eurocódigo 8)",
    'Birim geometriden otomatik {0} seçildi, ancak kolon yazıları başka bir ölçek gösteriyor: {1} ({2} eşleşme). Ölçüler yazılı kesitlerle uyuşmuyor olabilir; bildiğiniz bir ölçüyle doğrulayın.':
        'La unidad se eligió automáticamente a partir de la geometría como {0}, pero las etiquetas de los pilares indican otra escala: {1} ({2} coincidencias). Las medidas pueden no coincidir con las secciones escritas; compruébelo con una cota conocida.',
    'Kolon yazıları paftada birden çok çizim ölçeği gösteriyor. Birim geometriden otomatik {0} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.':
        'Las etiquetas de los pilares indican más de una escala de dibujo en este plano. La unidad se eligió automáticamente a partir de la geometría como {0}; las partes dibujadas a otra escala se miden mal. Seleccione una sola planta como zona de análisis.',
    'Aday, bütün başlıkları kesit ya da görünüş adı olan bir çizimin içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'El candidato está dentro de un dibujo cuyos títulos solo nombran secciones o alzados; no se confirmó como viga de la planta. La geometría de origen no se eliminó.',
    'Aday, kot işaretleri yükseklikleriyle orantılı duran bir düşey görünüşün (kesit ya da cephe) içinde; kat planı kirişi olduğu doğrulanmadı. Kaynak geometri silinmedi.':
        'El candidato está dentro de una vista vertical (sección o alzado) cuyas cotas de nivel se sitúan a alturas proporcionales a sus valores; no se confirmó como viga de la planta. La geometría de origen no se eliminó.',
    '{0} nesnenin uzunluğu sıfır ya da sonlu olmayan ekstrüzyon vektörü (0, 0, 1) kabul edildi; kaynak dosya değiştirilmedi':
        'El vector de extrusión de longitud cero o no finito de {0} entidades se tomó como (0, 0, 1); el archivo de origen no se modificó',
    'Görünmez işaretli {0} nesne analiz dışında bırakıldı ve hiçbir eleman sayımına katılmadı':
        '{0} objetos marcados como invisibles se excluyeron del análisis y no participan en ningún recuento de elementos',
    'Blok kırpma (XCLIP) sınırının tamamen dışında kalan kolon geometrisi çizimde görünmez; sayılmadı.':
        'La geometría de pilar situada por completo fuera del contorno de delimitación del bloque (XCLIP) no es visible en el dibujo; no se contó.',
    'Kolon geometrisi blok kırpma (XCLIP) sınırını kesiyor; görünen kısmı belirsiz olduğundan kolon olarak sayılmadı.':
        'La geometría del pilar cruza el contorno de delimitación del bloque (XCLIP); su parte visible es incierta, por lo que no se contó como pilar.',
    'Blok kırpma (XCLIP) sınırı güvenilir biçimde çözülemedi; bu bloktaki geometri için kesin kolon sonucu üretilmedi.':
        'El contorno de delimitación del bloque (XCLIP) no pudo resolverse de forma fiable; no se produjo ningún resultado definitivo de pilar para la geometría de este bloque.',
    "Hükmün kaynağı ve sayısı birincil metinden doğrulanmadı; kontrol etkin değil.":
        "La fuente y el valor de la cláusula no se verificaron en un texto primario; la comprobación no está activa.",
    "Profil, deprem tasarım hükümlerinin bu ülkede uygulanmadığını belirtiyor.":
        "El perfil indica que las reglas de diseño sísmico no se aplican en este país.",
    "Hüküm {0} için; eleman sınıfı {1}.":
        "La cláusula se refiere a {0}; la clase del elemento es {1}.",
    "Hüküm bu geometri türü için değil ({0}).":
        "La cláusula no se refiere a este tipo de geometría ({0}).",
    "Hüküm {0} = {1} için; verilen değer {2}.":
        "La cláusula se aplica para {0} = {1}; el valor dado es {2}.",
    "Eksik girdi: {0}.":
        "Dato que falta: {0}.",
    "Plan kesitindeki ölçünün eşikle karşılaştırılmasıdır; yönetmelik uygunluk kararı değildir.":
        "Comparación de la dimensión de la sección en planta con el umbral; no es una decisión de conformidad normativa.",
    "Geometrik ön taramadır: SCA yönetmelik uygunluk kararı vermez, statik hesap yapmaz.":
        "Precomprobación geométrica: SCA no decide la conformidad normativa ni realiza cálculos estructurales.",
    "Düşey elemanlar {0} ayrık çizim kümesinde toplanıyor (eleman adetleri: {1}). Sayım bütün kümeleri kapsar; tek bir kat planı bekleniyorsa bölge seçerek yeniden analiz edin.":
        "Los elementos verticales forman {0} grupos de dibujo separados (número de elementos: {1}). El recuento abarca todos los grupos; si se espera una sola planta, seleccione una región y analice de nuevo.",
    "Küme {0} ile küme {1} aynı eleman düzenini farklı ölçekte gösteriyor (ölçek oranı {2}): bir plan ile büyütülmüş ya da küçültülmüş kopyası olabilir. Eleman silinmedi; iki küme de sayıma dahildir.":
        "El grupo {0} y el grupo {1} muestran la misma disposición de elementos a escalas distintas (relación de escala {2}): quizá una planta y su copia ampliada o reducida. No se eliminó ningún elemento; ambos grupos se cuentan.",
    "Aynı eleman düzeni {0} kümede aynı ölçekte tekrarlanıyor (kümeler: {1}; küme başına {2} eleman). Ayrı çizilmiş kat planları, aynı planın kopyaları ya da tek yapının eş blokları olabilir. Eleman silinmedi; bütün kümeler sayıma dahildir.":
        "La misma disposición de elementos se repite a la misma escala en {0} grupos (grupos: {1}; {2} elementos cada uno). Pueden ser plantas dibujadas por separado, copias de una misma planta o bloques iguales de un mismo edificio. No se eliminó ningún elemento; todos los grupos se cuentan.",
    "{0} düşey elemanı öbürlerinden ayıran boşluk ayrım eşiğinin tam üstünde (boşluk {1}, eşik {2} çizim birimi): sayısal hata payı içinde karar verilemedi. Elemanlar aynı kümede bırakıldı.":
        "El hueco que separa {0} elementos verticales de los demás está exactamente en el umbral de separación (hueco {1}, umbral {2} unidades de dibujo): no se pudo decidir dentro del error de redondeo. Los elementos quedaron en el mismo grupo.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitin kenar oranıyla ({3}) uyuşmuyor. Etiket ile eleman ilişkisi yakınlığa dayanır; geometri değiştirilmedi.":
        "La etiqueta de sección \"{0}\" ({1}/{2}) no concuerda con la relación de lados de la sección dibujada ({3}). La etiqueta se asocia al elemento por proximidad; la geometría no se modificó.",
    "Kesit etiketi \"{0}\" ({1}/{2}) çizilen kesitle ({3}/{4} çizim birimi) aynı oranda ama farklı büyüklükte: kesit, çizimin uyumlu etiketlerine göre {5} kat çizilmiş. Büyütülmüş ya da küçültülmüş bir detay olabilir; etiket ile eleman ilişkisi yakınlığa dayanır, geometri değiştirilmedi.":
        "La etiqueta de sección \"{0}\" ({1}/{2}) tiene las mismas proporciones que la sección dibujada ({3}/{4} unidades de dibujo) pero otro tamaño: la sección está dibujada {5} veces el tamaño que implican las etiquetas concordantes del dibujo. Puede ser un detalle ampliado o reducido; la relación entre etiqueta y elemento se basa en la proximidad, la geometría no se modificó.",
    " Çizimde blok içine yazılmış {0} kesit etiketi var; etiketten ölçek önerisi blok içindeki yazıları kullanmaz (desteklenmiyor), bu yüzden etiketlerden ölçek önerilemedi.":
        " El dibujo contiene {0} etiquetas de sección escritas dentro de bloques; la sugerencia de escala a partir de etiquetas no usa los textos dentro de bloques (no admitido), por lo que no se pudo sugerir una escala a partir de las etiquetas.",
    "{0} kesit etiketi yanındaki elemanın kesitiyle uyuşmuyor, ancak bu kodların ({1}) tespit edilen elemanlara ait olduğu gösterilemedi: etiketlerin ait olduğu elemanlar tespit edilmemiş olabilir. Hiçbir eleman adlandırılmadı.":
        "{0} etiquetas de sección no concuerdan con la sección del elemento contiguo, pero no se pudo mostrar que estos códigos ({1}) pertenezcan a elementos detectados: es posible que los elementos que describen no se hayan detectado. No se señaló ningún elemento.",
    "{0} kesit etiketi çizilen ölçülerden ortak bir çarpanla ayrılıyor (etiket cm / çizim birimi = {1}; seçili birime göre beklenen {2}). Birim ya da ölçek seçimi ya da etiketler hatalı olabilir.":
        "{0} etiquetas de sección difieren de las dimensiones dibujadas en un factor común (cm de etiqueta por unidad de dibujo = {1}; esperado {2} para la unidad seleccionada). La selección de unidad o de escala, o las etiquetas, pueden ser erróneas.",
    "Aynı düşey eleman konturu birden çok kez çizilmiş: konturlar çizim toleransı içinde çakışıyor. Eleman silinmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "El mismo contorno de elemento vertical está dibujado más de una vez: los contornos coinciden dentro de la tolerancia de dibujo. No se eliminó ningún elemento; cada contorno sigue siendo un candidato distinto en el recuento.",
    "Düşey eleman konturları planda üst üste biniyor (kaydırılmış ya da döndürülmüş aynı kontur, iç içe ya da kısmen örtüşen konturlar). Eleman silinmedi ya da birleştirilmedi; her kontur sayımda ayrı aday olarak duruyor.":
        "Contornos de elementos verticales se superponen en planta (el mismo contorno desplazado o girado, un contorno dentro de otro o contornos que se superponen en parte). No se eliminó ni se unió ningún elemento; cada contorno sigue siendo un candidato distinto en el recuento.",
    "{0} düşey eleman adayının {1} tanesi {2} grupta üst üste biniyor. Adaylar en az {3}, en çok {0} ayrı elemanı gösterir; sayım satırları aday sayısını verir.":
        "{1} de los {0} candidatos de elementos verticales se superponen en {2} grupos. Los candidatos representan como mínimo {3} y como máximo {0} elementos distintos; las líneas de recuento indican el número de candidatos.",
    "{0} düşey eleman çiftinin planda örtüşüp örtüşmediği karara bağlanamadı (konturu doğrulanmayan eleman: {1}; tolerans elemandan büyük: {2}; derinlik belirlenemedi: {3}). Bu çiftler sayım aralığına katılmadı.":
        "Para {0} pares de elementos verticales no se pudo decidir si se superponen en planta (elemento sin contorno verificado: {1}; tolerancia mayor que el elemento: {2}; profundidad no determinada: {3}). Estos pares no entran en el intervalo de recuento.",
    'Kolon katmanında ({0}) perde oranında {1} açık çizgi çifti bulundu; etiket okunmadan, yalnız geometriyle perde adayı sayıldı':
        'En la capa de pilares ({0}) se hallaron {1} pares de líneas abiertas con proporción de muro; se contaron como muros candidatos solo por geometría, sin leer etiquetas',
    'Kolon katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Dos líneas de cara paralelas en la capa de pilares: su separación es un espesor de muro, su longitud común tiene proporción de muro y un extremo se apoya en un elemento vertical; sin etiqueta, solo muro candidato geométrico, tipo de estructura/cumplimiento no verificados',
    'Kolon kalemiyle çizilmiş kiriş katmanında iki paralel yüz çizgisi: aralığı perde kalınlığı, ortak boyu perde oranında ve ucu bir düşey elemana dayanıyor; etiketsiz, yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı':
        'Dos líneas de cara paralelas en una capa de vigas dibujada con la pluma de los pilares: su separación es un espesor de muro, su longitud común tiene proporción de muro y un extremo se apoya en un elemento vertical; sin etiqueta, solo candidato a muro geométrico, tipo estructural/conformidad normativa no verificados',
    'Kiriş katmanı {0} kolon konturlarıyla aynı kalemle (renk ve çizgi kalınlığı) çizilmiş, öbür kiriş katmanı daha ince: bu katmanda perde oranındaki {1} çizgi çifti etiket okunmadan perde adayı sayıldı, bunlardan çıkan {2} kiriş adayı kiriş listesinden ayrıldı':
        'La capa de vigas {0} está dibujada con la pluma de los contornos de pilares (color y grosor de línea) y la otra capa de vigas con una más fina: {1} pares de líneas con proporción de muro en esta capa se contaron como candidatos a muro sin leer etiquetas, y los {2} candidatos a viga que daban se quitaron de la lista de vigas',
    'Kolon katmanı adıyla bulunamadı; kesit ölçüsündeki kapalı konturların çoğu {0} katmanında ({1}/{2}). Bu katman kolon katmanı olarak okundu; etiket kullanılmadı.':
        'No se halló capa de pilar por nombre; la mayoría de los contornos cerrados de tamaño de sección están en la capa {0} ({1}/{2}). Esa capa se leyó como capa de pilares; no se usó ninguna etiqueta.',
    'Kiriş katmanı adıyla bulunamadı; kolonlara dayanan çizgilerin çoğu {0} katmanında ({1}/{2}). Bu katman kiriş katmanı olarak okundu; etiket kullanılmadı.':
        'No se halló capa de viga por nombre; la mayoría de las líneas que terminan en los pilares están en la capa {0} ({1}/{2}). Esa capa se leyó como capa de vigas; no se usó ninguna etiqueta.',
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığı ve ortak boyu perde oranında; kiriş de perde de olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Dos líneas de cara paralelas apoyadas en un pilar: su distancia es un espesor de muro y su longitud común está en la relación de un muro; puede ser una viga o un muro. Ninguna evidencia los distingue (etiqueta de viga, tipo de línea discontinuo o plumilla distinta de los pilares); no se asignó un rol definitivo',
    '{0} kiriş adayı kesilmiş düşey eleman biçiminde (kolona dayanan, perde kalınlığında iki paralel yüz) ve kirişi düşey elemandan ayıran kanıt yok: güvenilir kiriş listesinden belirsize alındı, iki yorum da raporda':
        '{0} candidatos a viga tienen forma de elemento vertical cortado (dos caras paralelas apoyadas en un pilar, a un espesor de muro) y nada distingue viga de elemento vertical: pasaron de la lista de vigas fiables a incierto, ambas lecturas figuran en el informe',
    'Kolona dayanan iki paralel yüz çizgisi: aralığı perde kalınlığında, ortak boyu perde oranının altında; kiriş de kesilmiş kısa bir düşey eleman da olabilir. Kiriş etiketi, kesikli çizgi tipi ya da kolondan farklı kalem gibi ayırt edici bir kanıt yok; kesin rol atanmadı':
        'Dos líneas de cara paralelas apoyadas en un pilar: su distancia es un espesor de muro, su longitud común está por debajo de la relación de un muro; puede ser una viga o un elemento vertical corto cortado. Ninguna evidencia los distingue (etiqueta de viga, tipo de línea discontinuo o plumilla distinta de los pilares); no se asignó un rol definitivo',
    'Yerel mimari plan bağlamı: eleman, mahal adları olan ve statik plan başlığı taşımayan bir plan bölgesinde; kendi eleman etiketi yok; taşıyıcı eleman olarak doğrulanmadı':
        'Contexto local de plano arquitectónico: el elemento está en una zona de plano con nombres de estancias y sin título de plano estructural; no tiene etiqueta propia; no verificado como elemento portante',
    'Karışık çizimde {0} plan bölgesi mimari plan görünüyor (mahal adları var, statik plan başlığı yok): bu bölgelerdeki etiketsiz {1} düşey ve {2} kiriş adayı belirsiz bırakıldı, silinmedi':
        'En un dibujo mixto {0} zonas de plano parecen planos arquitectónicos (nombres de estancias, sin título de plano estructural): {1} elementos verticales y {2} candidatos a viga sin etiqueta quedaron inciertos, no se eliminaron',
    '{0} düşey eleman hiçbir plan bölgesine düşmüyor; bağlamı bilinmiyor, sınıfı değiştirilmedi, kaynak çizimle inceleyin':
        '{0} elementos verticales no están en ninguna zona de plano; su contexto es desconocido, su clase no cambia; revíselos con el dibujo fuente',
    'Oy {0}/{1}; başka katmanları gösteren balonlar da var ({2}): aksları kaynak çizimle karşılaştırın.':
        'Votos {0}/{1}; algunas burbujas señalan otras capas ({2}): compare los ejes con el dibujo fuente.',
    'Aks balonlarından çıkan çizgiler birden çok katmanı gösteriyor ({0}); hiçbiri oyların yeterli payını almadı. Aks katmanı seçilmedi, bilinmiyor.':
        'Las líneas que salen de las burbujas de eje señalan varias capas ({0}); ninguna obtuvo una parte suficiente de los votos. No se eligió capa de ejes; es desconocida.',
    "Aks balonları '{0}' katmanını gösteriyor, ancak çizimin bütün geometrisi bu tek katmanda; aks çizgileri kolon, perde ve kiriş çizgilerinden katman adıyla ayrılamıyor. Aks katmanı seçilmedi, bilinmiyor.":
        "Las burbujas de ejes señalan la capa '{0}', pero todo el dibujo está en esta única capa; las líneas de eje no se distinguen de las de pilares, muros y vigas por el nombre de capa. No se seleccionó ninguna capa de ejes; es desconocida.",
    'Perde katmanı bilinmiyor: rolü adından anlaşılmayan bir katmanda perde kalınlığında ve perde oranında bir geometri var ve bir taşıyıcı çizgiye ya da düşey elemana dayanıyor. Mimari duvar da aynı geometriyi verir; perde sayılmadı, insan denetimi gerekir':
        'Capa de muros desconocida: en una capa cuyo nombre no indica función hay una geometría con espesor y proporción de muro apoyada en una línea portante o un elemento vertical. Un muro arquitectónico da la misma geometría; no se contó como muro, requiere revisión humana',
    'Perde katmanı adıyla bulunamadı; {0} katmanında perde geometrisinde {1} çizgi çifti var. Mimari duvardan ayrılamadığı için perde sayılmadı, belirsiz aday olarak listelendi':
        'No se encontró la capa de muros por su nombre; la capa {0} contiene {1} pares de líneas con geometría de muro. No se distinguen de muros arquitectónicos, así que no se contaron como muros y se listan como candidatos indecisos',
    "Paftada kalıp planı başlığı yok, ancak {0} kiriş etiketi etikette yazan genişlikteki paralel çizgi çiftlerinin arasında duruyor; pafta detaylarla birlikte bir kalıp planı içeriyor olarak değerlendirildi.":
        "La hoja no tiene título de plano de encofrado, pero {0} etiquetas de viga están entre pares de líneas paralelas separadas por el ancho indicado; se consideró que la hoja contiene un plano de encofrado junto con detalles.",
    "Kiriş katmanı adıyla bulunamadı; {0} katmanında kolonlara dayanan kiriş yüzü çiftleri var ve {1}/{2} kiriş etiketi bu katmandaki, etikette yazan genişlikteki çizgi çiftlerinin arasında duruyor. İki bağımsız gözlem aynı katmanı gösterdiği için bu katman kiriş katmanı olarak okundu.":
        "No se encontró la capa de vigas por su nombre; la capa {0} contiene pares de caras de viga que terminan en pilares, y {1}/{2} etiquetas de viga están entre pares de líneas de esta capa separadas por el ancho indicado. Dos observaciones independientes señalan la misma capa, por lo que se leyó como capa de vigas.",
    "Kolon-kiriş ağı dışında: kiriş ekseni ne bir düşey elemana ne de ona bağlı bir kirişe ulaşıyor; kesit, donatı veya birleşim detayı çizgisi olabilir. Silinmedi, plan kirişi olarak doğrulanmadı":
        "Fuera de la red de pilares y vigas: el eje de la viga no alcanza ni un elemento vertical ni una viga conectada a él; puede ser una línea de sección, armado o detalle de nudo. No eliminado, no verificado como viga de planta",
    "{0} kiriş adayı kolon-kiriş ağının dışında (kiriş ekseni bir düşey elemana ya da ona bağlı bir kirişe ulaşmıyor); bunların {1} tanesi güvenilir sayılmıyordu, artık belirsiz. Kesit ve detay çizgisi olabilirler; silinmedi.":
        "{0} candidatos a viga están fuera de la red de pilares y vigas (el eje no alcanza ningún elemento vertical ni viga conectada a él); {1} se contaban como fiables y ahora son inciertos. Pueden ser líneas de sección y de detalle; no eliminados.",
    "Kolon-kiriş ağında, iki ucu da bir düşey elemana veya güvenilir bir ağ kirişine dayanan çift yüzlü aday; detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "En la red de pilares y vigas, un candidato de dos caras con ambos extremos apoyados en un elemento vertical o en una viga fiable de la red; la heurística de contexto de detalle se ponderó frente a esta evidencia y el candidato se aceptó como viga geométrica",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; iki ucu da kolona veya güvenilir bir kirişe dayandığı için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} candidatos a viga de dos caras habían quedado inciertos por una heurística de contexto de detalle; como ambos extremos se apoyan en un pilar o una viga fiable, se aceptaron como vigas geométricas (el motivo anterior se conserva en el registro).",
    "Kolon-kiriş ağında, her ucu bir düşey elemana, güvenilir bir ağ kirişine veya aynı koşulu sağlayan başka bir çift yüzlü adaya birleşimle dayanan aday; adayların oluşturduğu grup birbirinden ayrı iki mesnet noktasına oturuyor (kolonsuz köşede birbirine dayanan kirişler). Detay bağlamı sezgisi bu kanıtla tartıldı ve geometrik kiriş olarak kabul edildi":
        "En la red de pilares y vigas, un candidato en el que cada extremo se apoya, mediante un nudo, en un elemento vertical, en una viga fiable de la red o en otro candidato de dos caras que cumple la misma condición; el grupo formado por los candidatos descansa en dos puntos de apoyo separados (vigas que se sostienen entre sí en una esquina sin pilar). La heurística de contexto de detalle se ponderó frente a esta evidencia y el candidato se aceptó como viga geométrica",
    "{0} çift yüzlü kiriş adayı detay bağlamı sezgisiyle belirsiz kalmıştı; kolonsuz köşede birbirine dayandıkları ve grupları birbirinden ayrı iki mesnet noktasına (kolon veya güvenilir kiriş) oturduğu için geometrik kiriş olarak kabul edildi (önceki gerekçe kayıtta).":
        "{0} candidatos a viga de dos caras habían quedado inciertos por una heurística de contexto de detalle; como se sostienen entre sí en una esquina sin pilar y su grupo descansa en dos puntos de apoyo separados (pilar o viga fiable), se aceptaron como vigas geométricas (el motivo anterior se conserva en el registro).",
    "Kolon katmanı dışında, kolon boyutunda ve bir kiriş çiftinin bittiği {0} daire yuvarlak kolon adayı olarak okundu (katman: {1}). Katman adı ve etiket kullanılmadı.":
        "{0} círculos de tamaño de pilar fuera de la capa de pilares, donde termina un par de caras de viga, se leyeron como candidatos a pilar circular (capa: {1}). No se usaron nombres de capa ni etiquetas.",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): perde oranını ({1}) sağlayan kollar kesit alanının yarısından fazlasını oluşturuyor; yalnız geometrik perde adayı, yapı türü/yönetmelik uygunluğu doğrulanmadı":
        "Contorno medido por sus brazos perpendiculares en su propio sistema ({0} brazos): los brazos que cumplen la relación de muro ({1}) cubren más de la mitad de la sección; solo muro candidato geométrico, tipo estructural/conformidad no verificados",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): hiçbir kol ve konturun kendi boyutları uzun kesit oranına ulaşmıyor; kolon adayıdır, yapı türü doğrulanmadı":
        "Contorno medido por sus brazos perpendiculares en su propio sistema ({0} brazos): ni un brazo ni la extensión del contorno alcanza la relación de una sección alargada; pilar candidato, tipo estructural no verificado",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol), ancak bir kolun kalınlığı ölçülen çizim kaymasından küçük; sınıf verilmedi":
        "Contorno medido por sus brazos perpendiculares en su propio sistema ({0} brazos), pero un brazo es más delgado que el desvío de dibujo medido; no se asignó clase",
    "Kontur kendi ekseninde dik kollarına ayrılarak ölçüldü ({0} kol): uzun ya da perde oranına ulaşabilen kol var, ancak perde oranını kesin sağlayan kollar kesitin yarısını oluşturmuyor; kolon/perde türü için ek kanıt gerekli":
        "Contorno medido por sus brazos perpendiculares en su propio sistema ({0} brazos): un brazo puede alcanzar la relación de sección alargada o de muro, pero los brazos que cumplen con certeza la relación de muro no cubren la mitad de la sección; se necesitan más indicios para el tipo pilar/muro",
    "Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamaz. Birim geometriden otomatik {1} seçildi; başka ölçekte çizilmiş bölümlerin ölçüleri yanlış okunur. Tek bir planı analiz bölgesi olarak seçin.":
        "Un título de dibujo del plano indica más de una escala de dibujo ({0}); no se puede aplicar una sola escala a todo el plano. La unidad {1} se eligió automáticamente a partir de la geometría; las medidas de las partes dibujadas a otra escala se leen mal. Seleccione una sola planta como zona de análisis.",
    " Paftadaki bir çizim başlığı birden çok çizim ölçeği yazıyor ({0}); tek ölçek bütün paftaya uygulanamayacağı için kolon etiketlerinden ölçek önerilmedi.":
        " Un título de dibujo de la hoja indica más de una escala de dibujo ({0}); una sola escala no puede aplicarse a toda la hoja, por lo que no se propuso ninguna escala a partir de las etiquetas de pilares.",
    'Bir veya daha fazla analiz adımı beklenmeyen bir hata nedeniyle atlandı; bu adımlara bağlı uyarılar ve sınıflandırmalar eksik olabilir. Sonuçları elle doğrulayın.':
        'Uno o más pasos del análisis se omitieron por un error inesperado; pueden faltar advertencias y clasificaciones que dependen de esos pasos. Verifique los resultados manualmente.',
}
