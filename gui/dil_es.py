"""Spanish interface text (English source text -> Spanish).

Terms follow docs/terim_sozlugu.md (verified multilingual table).
Strings without an entry fall back to English. Not yet reviewed by a native-speaking engineer.
"""

ES = {
    "{0}. {1} · {2} columns":
        "{0}. {1} · {2} pilares",
    "untitled plan":
        "planta sin título",
    " · same title, {0} of {1} from the left":
        " · mismo título, {0} de {1} desde la izquierda",
    "Unlabeled":
        "Sin etiqueta",
    "Candidate":
        "Candidato",
    "Source geometry has not been classified as an axis":
        "La geometría de origen no se ha clasificado como eje",
    "Inclined line not supported":
        "Línea inclinada no admitida",
    "Inclined axis geometry not supported":
        "Geometría de eje inclinada no admitida",
    "Axis piece joined to a bubble; unresolved":
        "Tramo de eje unido a un globo; sin resolver",
    "Header unit not supported":
        "Unidad del encabezado no admitida",
    "User calibration":
        "Calibración del usuario",
    "Calibration: several consistent references":
        "Calibración: varias referencias coherentes",
    "Calibration: single reference":
        "Calibración: una sola referencia",
    "Overlap of vertical outlines not decidable":
        "Superposición de contornos verticales no decidible",
    "Same vertical outline drawn more than once":
        "Mismo contorno vertical dibujado más de una vez",
    "System check…":
        "Comprobación del sistema…",
    "System check":
        "Comprobación del sistema",
    "Item":
        "Elemento",
    "Value":
        "Valor",
    "Vertical outlines overlap in plan":
        "Contornos verticales superpuestos en planta",
    "Vertical elements form separate groups":
        "Los elementos verticales forman grupos separados",
    "Group is a scaled copy of another":
        "Grupo copia a escala de otro",
    "Same element layout repeated":
        "Misma disposición de elementos repetida",
    "Group separation on the threshold":
        "Separación de grupos en el umbral",
    "Section label differs from drawn section":
        "La etiqueta de sección difiere de la sección dibujada",
    "Section labels differ by a common factor":
        "Las etiquetas de sección difieren en un factor común",
    "Section labels could not be related to detected elements":
        "Etiquetas de sección no relacionadas con elementos detectados",
    "Vertical-element count is an interval":
        "El recuento de elementos verticales es un intervalo",
    "overlapping outlines: {0} to {1} separate elements":
        "contornos superpuestos: de {0} a {1} elementos distintos",
    "unknown":
        "desconocido",
    "{0:.1f} GB":
        "{0:.1f} GB",
    "Low (8 GB class or ≤ 2 cores)":
        "Baja (clase de 8 GB o ≤ 2 núcleos)",
    "Medium":
        "Media",
    "High (≥ 16 GB and ≥ 6 cores)":
        "Alta (≥ 16 GB y ≥ 6 núcleos)",
    "No OpenGL graphics context (headless or driver missing)":
        "Sin contexto gráfico OpenGL (sin pantalla o falta el controlador)",
    "software renderer (drawn by the processor)":
        "renderizador por software (lo dibuja el procesador)",
    "Operating system":
        "Sistema operativo",
    "Python / Qt":
        "Python / Qt",
    "Memory (total / free)":
        "Memoria (total / libre)",
    "Memory used by SCA":
        "Memoria usada por SCA",
    "Processor cores":
        "Núcleos del procesador",
    "Graphics (GPU)":
        "Gráficos (GPU)",
    "Machine class":
        "Clase de equipo",
    "Single-core speed score":
        "Puntuación de velocidad de un núcleo",
    "{0:.1f} million operations/s (compares machines only)":
        "{0:.1f} millones de operaciones/s (solo compara equipos)",
    "Memory of the open drawing":
        "Memoria del dibujo abierto",
    "the open drawing is released before another is read":
        "el dibujo abierto se libera antes de leer otro",
    "memory is returned to the system after each analysis":
        "la memoria se devuelve al sistema tras cada análisis",
    "the analysis runs at low priority so the window stays responsive":
        "el análisis se ejecuta con prioridad baja para que la ventana siga respondiendo",
    "a warning is shown when an analysis may not fit in free memory":
        "se muestra un aviso si un análisis puede no caber en la memoria libre",
    "Adaptations in force":
        "Adaptaciones activas",
    "Graphics use":
        "Uso de gráficos",
    "The drawing is painted by Qt's raster engine on every machine; analysis results never depend on the graphics card.":
        "El dibujo se pinta con el motor raster de Qt en todos los equipos; los resultados del análisis nunca dependen de la tarjeta gráfica.",
    "Low memory":
        "Poca memoria",
    "The analysis of this drawing is expected to need about {0:.1f} GB more memory; {1:.1f} GB is free. The computer may slow down sharply. Close other programs before continuing.\n\nStart the analysis anyway?":
        "Se espera que el análisis de este dibujo necesite unos {0:.1f} GB más de memoria; hay {1:.1f} GB libres. El equipo puede ralentizarse mucho. Cierre otros programas antes de continuar.\n\n¿Iniciar el análisis de todos modos?",
    'Work area':
        'Zona de trabajo',
    'Switch between light and dark work area':
        'Cambiar entre zona de trabajo clara y oscura',
    'source drawing axes':
        'ejes del dibujo original',
    'estimated from column centres':
        'estimados a partir de los centros de pilares',
    'Whole element inside the region':
        'Elemento completamente dentro de la zona',
    'Whole sheet; carrier blocks flattened':
        'Plano completo; bloques portadores descompuestos',
    'not reported':
        'no indicado',
    'Conditional pre-screen':
        'Comprobación previa condicional',
    'Not assessed':
        'No evaluado',
    'raw CAD units':
        'unidades CAD sin escalar',
    'single reference':
        'una sola referencia',
    'several consistent references':
        'varias referencias coherentes',
    'Sheet type':
        'Tipo de plano',
    'Not a formwork plan?':
        '¿No es un plano de estructura?',
    "The sheet's own titles name sections, details or other drawings, not a floor formwork plan (e.g. '{0}'). Choosing a unit by hand analyses it anyway, and the counts will include non-structural shapes such as furniture or stair outlines.":
        "Los títulos del plano nombran secciones, detalles u otros dibujos, no un plano de estructura de planta (p. ej. '{0}'). Si elige la unidad a mano, el análisis se hace igualmente y los recuentos incluirán formas no estructurales como mobiliario o contornos de escalera.",
    'Theme':
        'Tema',
    'Follow the system':
        'Seguir el sistema',
    'Light':
        'Claro',
    'Dark':
        'Oscuro',
    'The file was not found. It may have been moved, renamed or deleted.':
        'No se encontró el archivo. Puede que se haya movido, renombrado o eliminado.',
    'The file cannot be read: no permission. Copy it to a folder you own and open the copy.':
        'No se puede leer el archivo: sin permiso. Cópielo a una carpeta propia y abra la copia.',
    'Not enough memory to read this drawing. Close other programs, or save only the needed plan to a new file.':
        'No hay memoria suficiente para leer este dibujo. Cierre otros programas o guarde solo el plano necesario en un archivo nuevo.',
    'The DWG file could not be read. Save it as DXF in your CAD program (or run AUDIT / RECOVER first) and open the DXF.':
        'No se pudo leer el archivo DWG. Guárdelo como DXF en su programa CAD (si hace falta, tras AUDIT / RECOVER) y abra el DXF.',
    'The file is damaged or is not a DXF drawing. Run AUDIT / RECOVER in your CAD program, save it again and retry.':
        'El archivo está dañado o no es un dibujo DXF. Ejecute AUDIT / RECOVER en su programa CAD, guárdelo de nuevo y vuelva a intentarlo.',
    'Technical detail:':
        'Detalle técnico:',
    "\nDWG reader: ACadSharp {0}; status {1}; notices {2}; review required={3}\n":
        "\nLector DWG: ACadSharp {0}; estado {1}; avisos {2}; revisión necesaria={3}\n",
    " Cancellation requested for the running analysis.":
        " Se ha pedido cancelar el análisis en curso.",
    " · ACadSharp · {0} reader notices":
        " · ACadSharp · {0} avisos del lector",
    "(handle unavailable)":
        "(handle no disponible)",
    "(source INSERT handle unavailable)":
        "(handle del INSERT de origen no disponible)",
    "(source handle unavailable)":
        "(handle de origen no disponible)",
    "({0}, {1}) → ({2}, {3}) raw units":
        "({0}; {1}) → ({2}; {3}) unidades brutas",
    "1 · Select region":
        "1 · Elegir zona",
    "2 · Analyze region":
        "2 · Analizar zona",
    ": review the original source geometry and the technical details panel.":
        ": revise la geometría de origen y el panel de detalles técnicos.",
    "; custom calibration {0}: 1 {1} = {2:.12g} raw CAD units; physical scale is user-supplied, not independently verified":
        "; calibración personalizada {0}: 1 {1} = {2:.12g} unidades CAD brutas; la escala física la da el usuario y no está verificada de forma independiente",
    "; geometry matching tolerances: {0}":
        "; tolerancias de emparejamiento geométrico: {0}",
    "; physical prescreen: {0}":
        "; preselección física: {0}",
    "; text override {0!r}":
        "; texto de sustitución {0!r}",
    "A CAD drawing is already loading":
        "Ya se está cargando un dibujo CAD",
    "A calibration for this same file hash is saved for a different WCS region; it was not loaded.":
        "Hay una calibración guardada para el mismo hash del archivo pero para otra zona SCU; no se ha cargado.",
    "A saved calibration exists for an earlier file hash; it was not loaded.":
        "Hay una calibración guardada para un hash de archivo anterior; no se ha cargado.",
    "A valid SHA-256 digest is required":
        "Se necesita un resumen SHA-256 válido",
    "Absolute uncertainty (same unit)":
        "Incertidumbre absoluta (misma unidad)",
    "Active calibration belongs to a different WCS region; analysis stopped":
        "La calibración activa pertenece a otra zona SCU; análisis detenido",
    "Active calibration cleared. Saved calibration history remains available for review.":
        "Calibración activa borrada. El historial de calibraciones guardadas sigue disponible.",
    "Add checked proposals":
        "Añadir las propuestas marcadas",
    "Add entered reference":
        "Añadir la referencia introducida",
    "Add largest consistent group":
        "Añadir el mayor grupo coherente",
    "Add largest local group":
        "Añadir el mayor grupo local",
    "Added {0} drawing-derived proposal(s). Check consistency; these do not establish physical truth.":
        "Se han añadido {0} propuestas sacadas del dibujo. Compruebe la coherencia; no establecen la realidad física.",
    "Adds every usable DIMENSION in the largest numerical-scale group; it does not apply the scale.":
        "Añade todas las cotas (DIMENSION) utilizables del mayor grupo de escala numérica; no aplica la escala.",
    "Adds only usable DIMENSION proposals whose definition points lie in the selected WCS region. This does not apply or physically verify the scale.":
        "Añade solo las propuestas DIMENSION utilizables cuyos puntos de definición están en la zona SCU elegida. La escala no se aplica ni se verifica físicamente.",
    "Advanced: enter WCS coordinates manually":
        "Avanzado: introducir las coordenadas SCU a mano",
    "Analysis":
        "Análisis",
    "Analysis DXF exported: {0}":
        "DXF de análisis exportado: {0}",
    "Analysis cancelled; partial output discarded":
        "Análisis cancelado; resultado parcial descartado",
    "Analysis complete · candidate semantics and unit warnings are shown below":
        "Análisis terminado · los elementos candidatos y los avisos de unidad se muestran abajo",
    "Analysis error":
        "Error de análisis",
    "Analysis failed; details are in the results panel":
        "El análisis ha fallado; detalles en el panel de resultados",
    "Analysis handle":
        "Handle de análisis",
    "Analysis handles":
        "Handles de análisis",
    "Analysis input does not match the verified source content":
        "Los datos de análisis no coinciden con el contenido de origen verificado",
    "Analysis input; independent of visibility":
        "Dato de análisis; independiente de la visibilidad",
    "Analysis layer inputs":
        "Capas de entrada del análisis",
    "Analysis region changed; previous results were cleared.":
        "Zona de análisis cambiada; se han borrado los resultados anteriores.",
    "Analysis region changed; the previous region calibration was cleared.":
        "Zona de análisis cambiada; se ha borrado la calibración de la zona anterior.",
    "Analysis region selected in WCS coordinates":
        "Zona de análisis elegida en coordenadas SCU",
    "Analysis results":
        "Resultados del análisis",
    "Analysis running in background…":
        "Análisis en segundo plano…",
    "Analysis stopped":
        "Análisis detenido",
    "Analysis stopped: calibration references conflict or are insufficient":
        "Análisis detenido: referencias de calibración contradictorias o insuficientes",
    "Analysis stopped: unit could not be selected safely":
        "Análisis detenido: no se pudo elegir la unidad de forma segura",
    "Analysis-region clipping for display only; the motor supplied a coordinate, not source line endpoints":
        "Recorte por la zona de análisis solo para mostrar; el motor dio una coordenada, no los extremos de las líneas de origen",
    "Analyze selected region":
        "Analizar la zona elegida",
    "Analyze whole drawing as one floor plan":
        "Analizar todo el dibujo como una sola planta",
    "Apply calibration":
        "Aplicar calibración",
    "Approximate geometry measurement":
        "Medición geométrica aproximada",
    "Approximate label evidence":
        "Indicio aproximado de etiqueta",
    "Approximate section-note evidence":
        "Indicio aproximado de nota de sección",
    "Aspect ratio":
        "Relación de lados",
    "Auto (safe)":
        "Auto (seguro)",
    "Automatic":
        "Automático",
    "Automatic geometry choice; header recognized":
        "Elección geométrica automática; cabecera reconocida",
    "Automatic geometry choice; header unavailable":
        "Elección geométrica automática; cabecera no disponible",
    "Automatic geometry-based selection":
        "Selección automática por la geometría",
    "Automatic layer detection":
        "Detección automática de capas",
    "Automatic mode stops on unit ambiguity. Explicit units remain identified as user assumptions.":
        "El modo automático se detiene si la unidad es ambigua. Las unidades explícitas quedan marcadas como hipótesis del usuario.",
    "Automatic unit safety stopped the analysis. Review the source and choose an explicit unit only when appropriate; the resulting report will retain the conflict warning. ":
        "La seguridad automática de unidad ha detenido el análisis. Revise el origen y elija una unidad explícita solo si procede; el informe mantendrá el aviso de conflicto. ",
    "Axes":
        "Ejes",
    "Axis finding":
        "Búsqueda de ejes",
    "Axis origin":
        "Origen de los ejes",
    "Axis symbol":
        "Símbolo de eje",
    "Axis {0}; source label: {1}":
        "Eje {0}; etiqueta de origen: {1}",
    "Beam candidate":
        "Viga candidata",
    "Beam geometry":
        "Geometría de viga",
    "Beam geometry {0:03d}":
        "Geometría de viga {0:03d}",
    "Beam-axis diagnostics":
        "Diagnóstico de ejes de vigas",
    "Beams":
        "Vigas",
    "Boundary review required":
        "Hay que revisar el contorno",
    "CAD drawing could not be opened":
        "No se pudo abrir el dibujo CAD",
    "CAD drawings (*.dxf *.dwg)":
        "Dibujos CAD (*.dxf *.dwg)",
    "CAD load failed":
        "Fallo al cargar el CAD",
    "Calibrate":
        "Calibrar",
    "Calibrate custom scale…":
        "Calibrar escala personalizada…",
    "Calibrate drawing scale":
        "Calibrar la escala del dibujo",
    "Calibration":
        "Calibración",
    "Calibration analysis region must be finite WCS bounds":
        "La zona de análisis de la calibración debe tener límites SCU finitos",
    "Calibration applied and saved for this {0}":
        "Calibración aplicada y guardada para este {0}",
    "Calibration applied but could not be saved: {0}":
        "Calibración aplicada pero no guardada: {0}",
    "Calibration applied; source hash unavailable, so it was not saved":
        "Calibración aplicada; hash de origen no disponible, por eso no se ha guardado",
    "Calibration belongs to a selected region; clear it or analyse that region":
        "La calibración pertenece a una zona elegida; bórrela o analice esa zona",
    "Calibration consistency tolerance":
        "Tolerancia de coherencia de la calibración",
    "Calibration history unavailable: {0}":
        "Historial de calibraciones no disponible: {0}",
    "Calibration invalid: {0}":
        "Calibración no válida: {0}",
    "Calibration is inconsistent; analysis stopped":
        "Calibración incoherente; análisis detenido",
    "Calibration not applied: every reference endpoint must lie inside the selected WCS region.":
        "Calibración no aplicada: cada extremo de referencia debe estar dentro de la zona SCU elegida.",
    "Calibration point selection cancelled":
        "Selección de puntos de calibración cancelada",
    "Calibration reference endpoints must lie inside the selected WCS region":
        "Los extremos de las referencias de calibración deben estar dentro de la zona SCU elegida",
    "Calibration references":
        "Referencias de calibración",
    "Calibration scope: selected WCS analysis region. Dimensions outside this region remain visible for context and are excluded from bulk proposal actions.":
        "Alcance de la calibración: zona de análisis SCU elegida. Las cotas fuera de esta zona siguen visibles como contexto y quedan fuera de las acciones en bloque.",
    "Calibration status":
        "Estado de la calibración",
    "Calibration store contains a non-object record":
        "El registro de calibración contiene una entrada que no es un objeto",
    "Calibration store contains a non-object reference":
        "El registro de calibración contiene una referencia que no es un objeto",
    "Calibration store contains an invalid reference: {0}":
        "El registro de calibración contiene una referencia no válida: {0}",
    "Calibration store contains an invalid source record":
        "El registro de calibración contiene una entrada de origen no válida",
    "Calibration store has an unsupported or invalid format":
        "El registro de calibración tiene un formato no admitido o no válido",
    "Calibration store physical-evidence metadata conflicts":
        "Metadatos de prueba física contradictorios en el registro de calibración",
    "Calibration store physical-verification flag is invalid":
        "Indicador de verificación física no válido en el registro de calibración",
    "Calibration store reference has an unsupported source type":
        "Una referencia del registro de calibración tiene un tipo de origen no admitido",
    "Calibration store reference has invalid WCS coordinates":
        "Una referencia del registro de calibración tiene coordenadas SCU no válidas",
    "Calibration store reference has invalid physical distance":
        "Una referencia del registro de calibración tiene una distancia física no válida",
    "Calibration store reference has invalid uncertainty":
        "Una referencia del registro de calibración tiene una incertidumbre no válida",
    "Calibration store reference has invalid unit or source provenance":
        "Una referencia del registro de calibración tiene una unidad o procedencia no válida",
    "Calibration store reference is missing required fields":
        "A una referencia del registro de calibración le faltan campos obligatorios",
    "Calibration was not applied because the selected WCS region changed while the dialog was open.":
        "La calibración no se aplicó porque la zona SCU elegida cambió mientras la ventana estaba abierta.",
    "Cancel active interaction":
        "Cancelar la interacción en curso",
    "Cancel analysis":
        "Cancelar el análisis",
    "Cancellation requested; work will stop at the next safe checkpoint and partial results will be discarded":
        "Cancelación pedida; el trabajo se detendrá en el próximo punto seguro y se descartarán los resultados parciales",
    "Cancelled":
        "Cancelado",
    "Category":
        "Categoría",
    "Class confidence":
        "Confianza de la clase",
    "Classification categories; not verified physical member counts":
        "Categorías de clasificación; no son números de elementos físicos verificados",
    "Clear active calibration":
        "Borrar la calibración activa",
    "Clear calibration":
        "Borrar calibración",
    "Clear the active scale hypothesis and stale analysis; saved calibration history is retained":
        "Borrar la hipótesis de escala activa y el análisis desfasado; el historial de calibraciones se conserva",
    "Closed axis-bubble cycle {0:03d}":
        "Ciclo cerrado de burbuja de eje {0:03d}",
    "Closed axis-bubble cycle {0:03d} · {1}":
        "Ciclo cerrado de burbuja de eje {0:03d} · {1}",
    "Closed source WCS outline; grid label {0} #{1}":
        "Contorno SCU de origen cerrado; etiqueta de retícula {0} n.º {1}",
    "Closed source contour; geometric shape candidate only · raw CAD units":
        "Contorno de origen cerrado; solo forma geométrica candidata · unidades CAD brutas",
    "Closing after the current read or analysis reaches a safe cancellation checkpoint…":
        "Cerrando cuando la lectura o el análisis en curso llegue a un punto de cancelación seguro…",
    "Column candidate":
        "Pilar candidato",
    "Column-center reference":
        "Referencia de centro de pilar",
    "Columns":
        "Pilares",
    "Controls source drawing visibility only. Analysis input layers are selected above; analysis overlays are controlled separately in the results panel.":
        "Controla solo la visibilidad del dibujo de origen. Las capas de entrada del análisis se eligen arriba; las superposiciones del análisis se controlan en el panel de resultados.",
    "Coordinate reference {0:03d} · provisional label {1}":
        "Referencia de coordenadas {0:03d} · etiqueta provisional {1}",
    "Coordinates":
        "Coordenadas",
    "Counters":
        "Contadores",
    "DIMENSION {0}; layer {1}; style {2}; {3}{4}; drawing-derived proposal only":
        "DIMENSION {0}; capa {1}; estilo {2}; {3}{4}; solo propuesta sacada del dibujo",
    "DIMLFAC={0:g} (effective modelspace factor {1:g})":
        "DIMLFAC={0:g} (factor efectivo en el espacio modelo {1:g})",
    "DXF $INSUNITS={0} ({1}); geometric hypothesis: {2}; analysis unit: {3}; geometry and coordinates remain {4}":
        "DXF $INSUNITS={0} ({1}); hipótesis geométrica: {2}; unidad de análisis: {3}; la geometría y las coordenadas siguen en {4}",
    "DXF definition points; type unsupported":
        "Puntos de definición DXF; tipo no admitido",
    "DXF drawings (*.dxf)":
        "Dibujos DXF (*.dxf)",
    "DXF file to open":
        "Archivo DXF que abrir",
    "DXF type":
        "Tipo DXF",
    "Details":
        "Detalles",
    "Dim source drawing behind results":
        "Atenuar el dibujo de origen detrás de los resultados",
    "Dimension diagnostics":
        "Diagnóstico de cotas",
    "Dimension-based scale proposals · inspect every group and conflict":
        "Propuestas de escala a partir de cotas · revise cada grupo y conflicto",
    "Displayed extent":
        "Extensión mostrada",
    "Distinct WCS reference spans":
        "Luces de referencia SCU distintas",
    "Drag a rectangle to select a region in world coordinates":
        "Arrastre un rectángulo para elegir una zona en coordenadas universales",
    "Drawing changed while a read-only working snapshot was being created":
        "El dibujo cambió mientras se creaba una copia de trabajo de solo lectura",
    "Drawing changed while it was being loaded; loaded data was discarded":
        "El dibujo cambió mientras se cargaba; los datos cargados se han descartado",
    "Drawing content changed during analysis; the result was discarded":
        "El contenido del dibujo cambió durante el análisis; el resultado se ha descartado",
    "Drawing header and geometry disagree on units":
        "La cabecera y la geometría del dibujo no coinciden en las unidades",
    "Drawing information":
        "Información del dibujo",
    "Drawing information…":
        "Información del dibujo…",
    "Drawing point selection is unavailable until a drawing is loaded.":
        "La selección de puntos no está disponible hasta que se cargue un dibujo.",
    "Drawing scale requires unit review":
        "La escala del dibujo requiere revisar la unidad",
    "Drawing-derived section dimensions":
        "Dimensiones de sección sacadas del dibujo",
    "ESTIMATE · not source CAD":
        "ESTIMACIÓN · no es geometría CAD de origen",
    "End support evidence":
        "Indicio de apoyo en los extremos",
    "Endpoint and segment-midpoint snaps are available near visible geometry. Dimension proposals are drawing-derived hypotheses, not independent physical proof. {0}":
        "Hay referencia a extremos y puntos medios cerca de la geometría visible. Las propuestas de cotas son hipótesis sacadas del dibujo, no una prueba física independiente. {0}",
    "Engine layer mapping":
        "Correspondencia de capas del motor",
    "Enter both X and Y coordinates":
        "Introduzca las coordenadas X e Y",
    "Enter one or more known physical distances between raw WCS points":
        "Introduzca una o más distancias físicas conocidas entre puntos SCU brutos",
    "Enter the source of the independently known physical distance.":
        "Indique la fuente de la distancia física conocida de forma independiente.",
    "Error":
        "Error",
    "Estimate · {0} column centers":
        "Estimación · {0} centros de pilares",
    "Evidence":
        "Indicios",
    "Evidence class":
        "Clase de indicio",
    "Evidence level":
        "Nivel de indicio",
    "Exact geometry measurement":
        "Medición geométrica exacta",
    "Explicit analysis layer mapping":
        "Correspondencia explícita de capas de análisis",
    "Explicit user attestation only. Drawing dimensions and DIMLFAC proposals cannot qualify.":
        "Solo declaración explícita del usuario. Las cotas del dibujo y las propuestas DIMLFAC no sirven.",
    "Explicitly export unverified column-center references as dashed geometry on the separate AKS_TAHMIN layer":
        "Exportar de forma explícita las referencias de centros de pilares no verificadas como trazo discontinuo en la capa aparte AKS_TAHMIN",
    "Exploded LINE/TEXT measurement candidates · review source geometry; not calibration proof":
        "Candidatos de medida LINE/TEXT descompuestos · revise la geometría de origen; no es prueba de calibración",
    "Export analysis DXF":
        "Exportar DXF de análisis",
    "Export analysis DXF…":
        "Exportar DXF de análisis…",
    "Export failed":
        "Fallo al exportar",
    "Extent meaning":
        "Significado de la extensión",
    "File":
        "Archivo",
    "File: {0}\nDXF version: {1}\n$INSUNITS raw header code: {2!r} (metadata only; no unit inference)\n\nModelspace entities: {3:,}\nDisplayed geometry instances: {4:,}\nDisplayed layers: {5}\nLoad: {6:.3f}s parse + {7:.3f}s scene build\nRSS increase / process peak: {8} / {9} MiB\n\n{10}\nDisplayed types: {11}\n\nNot rendered / unsupported counts: {12}\n\nDisplay limitations: curve tessellation is approximate; text glyphs use local system font metrics; entity linetype/lineweight and some annotative/dynamic block behavior are not fully reproduced. This is a read-only review viewport, not a CAD editor or analysis result.":
        "Archivo: {0}\nVersión DXF: {1}\nCódigo bruto $INSUNITS de la cabecera: {2!r} (solo metadato; no se deduce ninguna unidad)\n\nEntidades del espacio modelo: {3:,}\nInstancias de geometría mostradas: {4:,}\nCapas mostradas: {5}\nCarga: {6:.3f}s lectura + {7:.3f}s construcción de la escena\nAumento de RSS / pico del proceso: {8} / {9} MiB\n\n{10}\nTipos mostrados: {11}\n\nRecuentos no representados / no admitidos: {12}\n\nLímites de visualización: la teselación de curvas es aproximada; los glifos usan las fuentes del sistema; los tipos y grosores de línea de las entidades y algunos comportamientos de bloques anotativos/dinámicos no se reproducen por completo. Es una vista de revisión de solo lectura, no un editor CAD ni un resultado de análisis.",
    "Filter layers…":
        "Filtrar capas…",
    "Finding":
        "Hallazgo",
    "Fit drawing":
        "Ajustar el dibujo",
    "Fit drawing (F)":
        "Ajustar el dibujo (F)",
    "Floor plans found by their titles (… KALIP PLANI) and the columns above them. Choosing one selects its region; check the frame before analysing.":
        "Plantas encontradas por sus títulos (… KALIP PLANI) y los pilares encima. Elegir una selecciona su zona; compruebe el marco antes de analizar.",
    "Geometric score={0}; alternatives={1}; alternative geometry={2}; text WCS={3}; text bounds={4}; witness segments={5}; baseline segments={6}; scale intervals={7}; Drawing-internal hypothesis only; independently verify before entering a physical reference.":
        "Puntuación geométrica={0}; alternativas={1}; geometría alternativa={2}; texto SCU={3}; límites del texto={4}; segmentos testigo={5}; segmentos de base={6}; intervalos de escala={7}; Solo hipótesis interna del dibujo; verifique de forma independiente antes de introducir una referencia física.",
    "Geometric shape":
        "Forma geométrica",
    "Geometric shape confidence":
        "Confianza de la forma geométrica",
    "Geometric shape only · physical wall type unverified":
        "Solo forma geométrica · tipo físico de muro no verificado",
    "Geometric unit evidence is conflicting":
        "Los indicios geométricos de unidad se contradicen",
    "Geometric unit hypothesis":
        "Hipótesis geométrica de unidad",
    "Geometry matching scale warning":
        "Aviso de escala del emparejamiento geométrico",
    "Geometry measurement unit":
        "Unidad de medida geométrica",
    "Grid label":
        "Etiqueta de retícula",
    "Grid label WCS":
        "SCU de la etiqueta de retícula",
    "Grid label handle":
        "Handle de la etiqueta de retícula",
    "Grid label layer":
        "Capa de la etiqueta de retícula",
    "Group {0} ({1})":
        "Grupo {0} ({1})",
    "Handle / layer":
        "Handle / capa",
    "Header $INSUNITS={0} ({1}); this does not verify the selected physical unit.":
        "Cabecera $INSUNITS={0} ({1}); esto no verifica la unidad física elegida.",
    "Header unit":
        "Unidad de la cabecera",
    "Header units are unset/unspecified; calibration remains a user hypothesis.":
        "Las unidades de la cabecera no están definidas; la calibración sigue siendo una hipótesis del usuario.",
    "Hide All":
        "Ocultar todo",
    "Horizontal":
        "Horizontal",
    "I independently verified this distance from an external physical reference":
        "He verificado esta distancia de forma independiente con una referencia física externa",
    "INSERT chain":
        "Cadena de INSERT",
    "INSUNITS unset":
        "INSUNITS sin definir",
    "Information":
        "Información",
    "Initial raw-coordinate view window":
        "Ventana de vista inicial en coordenadas brutas",
    "Insufficient geometric evidence for selected unit":
        "Indicios geométricos insuficientes para la unidad elegida",
    "Known physical distance":
        "Distancia física conocida",
    "L-shaped contour":
        "Contorno en L",
    "Label references were inconsistent; scale not used":
        "Las referencias de etiquetas no son coherentes; escala no usada",
    "Label rejection diagnostics":
        "Diagnóstico de etiquetas rechazadas",
    "Label scale could not be used: {0}":
        "No se pudo usar la escala de etiquetas: {0}",
    "Label scale not used; choose a unit or calibrate manually":
        "Escala de etiquetas no usada; elija una unidad o calibre a mano",
    "Layer":
        "Capa",
    "Layers":
        "Capas",
    "Load saved calibration":
        "Cargar calibración guardada",
    "Loaded read-only · {0:.2f}s · {1}":
        "Cargado en solo lectura · {0:.2f}s · {1}",
    "Loaded read-only · {0:.2f}s · {1} unsupported/unrendered entity instances · {2}":
        "Cargado en solo lectura · {0:.2f}s · {1} instancias de entidades no admitidas/no representadas · {2}",
    "Loaded saved references for the exact source path and content hash. Review before applying.":
        "Referencias guardadas cargadas para la misma ruta de origen y el mismo hash de contenido. Revíselas antes de aplicar.",
    "Low evidence · not a source axis":
        "Indicio débil · no es un eje de origen",
    "Low-evidence references":
        "Referencias con indicio débil",
    "MINSERT placement":
        "Inserción MINSERT",
    "Measurement confidence":
        "Confianza de la medición",
    "Measurement unit basis":
        "Base de la unidad de medida",
    "Multi-column axis estimates":
        "Estimaciones de ejes con varios pilares",
    "Multiple DIMENSION scale groups occur inside this region; select a spatially coherent subregion or choose references individually.":
        "En esta zona hay varios grupos de escala DIMENSION; elija una subzona espacialmente coherente o las referencias una a una.",
    "Multiple numerical scale groups lie in this region. Select a spatially coherent subregion or choose proposals individually.":
        "En esta zona hay varios grupos de escala numérica. Elija una subzona espacialmente coherente o las propuestas una a una.",
    "Next: choose the unit, then Analysis → Select analysis region around one floor plan and Analyze selected region (or Analyze whole drawing if the file is a single plan)":
        "Después: elija la unidad y luego Análisis → Elegir zona de análisis alrededor de una planta y Analizar la zona elegida (o Analizar todo el dibujo si el archivo tiene una sola planta)",
    "No analysis result":
        "Sin resultado de análisis",
    "No calibration references entered":
        "No se ha introducido ninguna referencia de calibración",
    "No calibration references entered. {0}":
        "No se ha introducido ninguna referencia de calibración. {0}",
    "No drawing":
        "Sin dibujo",
    "No multi-geometry scale group.":
        "No hay grupo de escala con varias geometrías.",
    "No result":
        "Sin resultado",
    "No result yet":
        "Aún no hay resultado",
    "No successful analysis result is available to export":
        "No hay ningún resultado de análisis correcto que exportar",
    "No usable DIMENSION reference lies in this region. Use a known local WCS span instead.":
        "No hay ninguna referencia DIMENSION utilizable en esta zona. Use en su lugar una luz SCU local conocida.",
    "No usable DIMENSION reference lies inside the selected region; use a known local WCS span instead.":
        "No hay ninguna referencia DIMENSION utilizable dentro de la zona elegida; use en su lugar una luz SCU local conocida.",
    "No usable dimension-based scale group was found.":
        "No se ha encontrado ningún grupo de escala utilizable a partir de cotas.",
    "No usable dimension-derived scale proposal was found.":
        "No se ha encontrado ninguna propuesta de escala utilizable a partir de cotas.",
    "None recorded":
        "Nada registrado",
    "Not checked":
        "Sin comprobar",
    "Not selected":
        "Sin elegir",
    "Not stated":
        "No indicado",
    "Objects":
        "Objetos",
    "One reference; not cross-checked and not physically verified.":
        "Una sola referencia; sin contrastar y sin verificar físicamente.",
    "Only DXF and DWG drawings are supported":
        "Solo se admiten dibujos DXF y DWG",
    "Open CAD drawing":
        "Abrir dibujo CAD",
    "Open DXF (Ctrl+O)":
        "Abrir DXF (Ctrl+O)",
    "Open DXF / DWG…":
        "Abrir DXF / DWG…",
    "Open a DXF or DWG before analysis":
        "Abra un DXF o DWG antes del análisis",
    "Open a drawing before calibrating its scale":
        "Abra un dibujo antes de calibrar su escala",
    "Original WCS region":
        "Zona SCU original",
    "Original message":
        "Mensaje original",
    "Owner-reviewed project measurements support drawing-derived section dimensions. Independent physical verification and physical prescreens remain separate.":
        "Las mediciones del proyecto revisadas por el propietario respaldan las dimensiones de sección sacadas del dibujo. La verificación física independiente y las preselecciones físicas siguen siendo aparte.",
    "Paired line geometry":
        "Geometría de líneas emparejadas",
    "Paired source LINE handles":
        "Handles de las LINE de origen emparejadas",
    "Parent INSERT handle":
        "Handle del INSERT padre",
    "Physical beam verified":
        "Viga física verificada",
    "Physical dimensions":
        "Dimensiones físicas",
    "Physical distance":
        "Distancia física",
    "Physical prescreen reason":
        "Motivo de la preselección física",
    "Physical prescreen status":
        "Estado de la preselección física",
    "Physical scale confidence":
        "Confianza de la escala física",
    "Physical section dimensions (scale hypothesis)":
        "Dimensiones físicas de sección (hipótesis de escala)",
    "Physical type":
        "Tipo físico",
    "Pick WCS point {0} in the viewport; ESC cancels point selection.":
        "Elija el punto SCU {0} en la vista; ESC cancela la selección.",
    "Pick point {0} on drawing…":
        "Elegir el punto {0} en el dibujo…",
    "Pick point {0}; endpoint/midpoint snaps are active. ESC cancels.":
        "Elija el punto {0}; referencia a extremo/punto medio activa. ESC cancela.",
    "Placement ID":
        "ID de inserción",
    "Placement column":
        "Columna de inserción",
    "Placement row":
        "Fila de inserción",
    "Point selection cancelled; calibration references were unchanged.":
        "Selección de punto cancelada; las referencias de calibración no han cambiado.",
    "Point {0}":
        "Punto {0}",
    "Pre-screen: {0}":
        "Preselección: {0}",
    "Properties":
        "Propiedades",
    "Property":
        "Propiedad",
    "Proximity candidate only":
        "Solo candidato por proximidad",
    "Quit":
        "Salir",
    "Raw WCS axis endpoints":
        "Extremos brutos del eje SCU",
    "Raw corners WCS":
        "Esquinas brutas SCU",
    "Raw dimensions":
        "Dimensiones brutas",
    "Raw section dimensions":
        "Dimensiones brutas de sección",
    "Raw span":
        "Luz bruta",
    "Raw units per physical unit":
        "Unidades brutas por unidad física",
    "Raw world coordinate in the source drawing":
        "Coordenada universal bruta en el dibujo de origen",
    "Raw → candidate":
        "Bruto → candidato",
    "Re-running with label scale {0}, column layer {1}…":
        "Nuevo análisis con la escala de etiquetas {0}, capa de pilares {1}…",
    "Read-only desktop DXF viewer prototype":
        "Prototipo de visor DXF de escritorio de solo lectura",
    "Reading CAD drawing…":
        "Leyendo el dibujo CAD…",
    "Reason":
        "Motivo",
    "Reason code / text":
        "Código / texto del motivo",
    "Rectangular contour":
        "Contorno rectangular",
    "Reference not added: {0}":
        "Referencia no añadida: {0}",
    "Reference source":
        "Fuente de la referencia",
    "Reference {0}":
        "Referencia {0}",
    "Region":
        "Zona",
    "Region selection is too small":
        "La zona elegida es demasiado pequeña",
    "Region set to '{0}'. Check the orange frame, then Analyze selected region.":
        "Zona fijada en «{0}». Compruebe el marco naranja y luego Analizar la zona elegida.",
    "Region: not selected":
        "Zona: sin elegir",
    "Region: whole drawing (single floor plan)":
        "Zona: todo el dibujo (una sola planta)",
    "Regulatory status":
        "Estado normativo",
    "Remove selected":
        "Quitar lo seleccionado",
    "Result":
        "Resultado",
    "Review status":
        "Estado de la revisión",
    "Run the existing analysis engine without blocking the interface":
        "Ejecutar el motor de análisis sin bloquear la interfaz",
    "Running existing engine…":
        "Motor en ejecución…",
    "SOURCE CAD geometry":
        "Geometría CAD de ORIGEN",
    "Saved calibration record is invalid: {0}":
        "La calibración guardada no es válida: {0}",
    "Saved references loaded for the exact source path and hash; {0}. Review before applying.":
        "Referencias guardadas cargadas para la misma ruta de origen y el mismo hash; {0}. Revíselas antes de aplicar.",
    "Scale evidence level":
        "Nivel de indicio de la escala",
    "Scale found in column labels":
        "Escala encontrada en las etiquetas de pilares",
    "Scale group":
        "Grupo de escala",
    "Scale groups":
        "Grupos de escala",
    "Scale hypotheses (raw/cm)":
        "Hipótesis de escala (bruto/cm)",
    "Scale source":
        "Fuente de la escala",
    "Scope is determined only from DIMENSION WCS definition points and the selected analysis rectangle.":
        "El alcance se determina solo por los puntos de definición SCU de las DIMENSION y el rectángulo de análisis elegido.",
    "Scope note: {0} DIMENSION object(s) occur in block definitions and are not included in modelspace scale proposals.":
        "Nota de alcance: {0} objetos DIMENSION están en definiciones de bloque y no se incluyen en las propuestas de escala del espacio modelo.",
    "Section note evidence":
        "Indicio de la nota de sección",
    "Section note within notation precision; unresolved":
        "Nota de sección dentro de la precisión de escritura; sin resolver",
    "Select a rectangular analysis region first, or use Analysis → Analyze whole drawing as one floor plan":
        "Elija primero una zona de análisis rectangular, o use Análisis → Analizar todo el dibujo como una sola planta",
    "Select analysis region (drag rectangle)":
        "Elegir zona de análisis (arrastrar un rectángulo)",
    "Select analysis region…":
        "Elegir zona de análisis…",
    "Select or enter both WCS points A and B before adding this reference.":
        "Elija o introduzca los dos puntos SCU A y B antes de añadir esta referencia.",
    "Select the source layer used by the {0} analysis. This is independent of source-layer visibility.":
        "Elija la capa de origen que usa el análisis «{0}». Es independiente de la visibilidad de las capas de origen.",
    "Selected analysis unit":
        "Unidad de análisis elegida",
    "Selected source text · handle {0}":
        "Texto de origen elegido · handle {0}",
    "Selected unit conflicts with drawing header":
        "La unidad elegida contradice la cabecera del dibujo",
    "Selected unit differs from geometric hypothesis":
        "La unidad elegida difiere de la hipótesis geométrica",
    "Selected {0} · source handle {1}":
        "{0} elegido · handle de origen {1}",
    "Selection source":
        "Fuente de la selección",
    "Separate output required":
        "Se necesita una salida aparte",
    "Severity":
        "Gravedad",
    "Show All":
        "Mostrar todo",
    "Show or hide {0} analysis overlays; source drawing layers are controlled separately":
        "Mostrar u ocultar las superposiciones de análisis «{0}»; las capas del dibujo de origen se controlan aparte",
    "Show source drawing":
        "Mostrar el dibujo de origen",
    "Show/hide layer {0}":
        "Mostrar/ocultar la capa {0}",
    "Some geometry was excluded by region policy":
        "Parte de la geometría quedó excluida por la regla de zona",
    "Source / provenance":
        "Fuente / procedencia",
    "Source A={0}; B={1}; calibration A={2}; B={3}; DIMENSION measurement={4}; DIMTYPE={5}; coordinate basis={6}; DIMLFAC raw={7}; effective={8}; raw override={9!r}":
        "Origen A={0}; B={1}; calibración A={2}; B={3}; medida DIMENSION={4}; DIMTYPE={5}; base de coordenadas={6}; DIMLFAC bruto={7}; efectivo={8}; sustitución bruta={9!r}",
    "Source WCS outline vertices":
        "Vértices del contorno SCU de origen",
    "Source axes":
        "Ejes de origen",
    "Source axis":
        "Eje de origen",
    "Source axis {0:03d} · {1}":
        "Eje de origen {0:03d} · {1}",
    "Source closed-cycle topology":
        "Topología de ciclo cerrado de origen",
    "Source cycle handles":
        "Handles del ciclo de origen",
    "Source drawing changed after it was loaded; reload before analysis":
        "El dibujo de origen cambió después de cargarse; vuelva a cargarlo antes del análisis",
    "Source drawing label matched":
        "Etiqueta del dibujo de origen asociada",
    "Source drawing remains read-only; generated DXF output is temporary":
        "El dibujo de origen sigue en solo lectura; el DXF generado es temporal",
    "Source drawing semantic candidate":
        "Elemento candidato del dibujo de origen",
    "Source entity INSERT contexts":
        "Contextos INSERT de la entidad de origen",
    "Source entity type":
        "Tipo de entidad de origen",
    "Source geometry supports conflicting standard unit hypotheses. The selected unit remains an analysis assumption, not a verified physical scale.":
        "La geometría de origen respalda hipótesis de unidad estándar contradictorias. La unidad elegida sigue siendo una hipótesis de análisis, no una escala física verificada.",
    "Source geometry type":
        "Tipo de geometría de origen",
    "Source geometry {0}{1}; dimensions {2} raw drawing units; {3}":
        "Geometría de origen {0}{1}; dimensiones {2} unidades brutas del dibujo; {3}",
    "Source handle":
        "Handle de origen",
    "Source handle unresolved":
        "Handle de origen sin resolver",
    "Source handles":
        "Handles de origen",
    "Source handles unavailable":
        "Handles de origen no disponibles",
    "Source label handle":
        "Handle de la etiqueta de origen",
    "Source label layer":
        "Capa de la etiqueta de origen",
    "Source label text":
        "Texto de la etiqueta de origen",
    "Source layer visibility is independent":
        "La visibilidad de las capas de origen es independiente",
    "Source layers":
        "Capas de origen",
    "Source of the known physical distance":
        "Fuente de la distancia física conocida",
    "Source relation resolved":
        "Relación de origen resuelta",
    "Source relations":
        "Relaciones de origen",
    "Source semantic evidence":
        "Indicio de significado en el origen",
    "Source symbol topology · excluded from beam results":
        "Topología de símbolo de origen · excluida de los resultados de vigas",
    "Source topology review":
        "Revisión de la topología de origen",
    "Source topology · excluded from beam candidates":
        "Topología de origen · excluida de las vigas candidatas",
    "Source-axis geometry diagnostics":
        "Diagnóstico de geometría de ejes de origen",
    "Status":
        "Estado",
    "Structural CAD Analyzer — {0}":
        "Structural CAD Analyzer — {0}",
    "Summary":
        "Resumen",
    "Supporting source handles":
        "Handles de origen de apoyo",
    "T-shaped contour":
        "Contorno en T",
    "Technical axis candidate":
        "Eje técnico candidato",
    "Technical axis record":
        "Registro técnico de eje",
    "Technical class":
        "Clase técnica",
    "Technical finding code":
        "Código técnico del hallazgo",
    "Technical geometry status":
        "Estado técnico de la geometría",
    "Technical region policy":
        "Regla técnica de zona",
    "Technical shape code":
        "Código técnico de forma",
    "Technical source-label status":
        "Estado técnico de la etiqueta de origen",
    "Text handle / value":
        "Handle / valor del texto",
    "The active calibration changed; previous analysis results were cleared.":
        "La calibración activa ha cambiado; se han borrado los resultados de análisis anteriores.",
    "The current engine stage completed; no partial result was accepted.":
        "La etapa actual del motor ha terminado; no se ha aceptado ningún resultado parcial.",
    "The header and geometry-based unit hypothesis disagree. Physical units remain unresolved.":
        "La cabecera y la hipótesis de unidad geométrica no coinciden. Las unidades físicas siguen sin resolver.",
    "The original source entity could not be resolved with sufficient confidence.":
        "No se pudo resolver la entidad de origen con suficiente confianza.",
    "The selected analysis unit conflicts with the DXF header. The selected unit was retained; physical units remain unverified.":
        "La unidad de análisis elegida contradice la cabecera DXF. Se ha mantenido la unidad elegida; las unidades físicas siguen sin verificar.",
    "The selected unit differs from the geometry-based hypothesis. No automatic unit override was applied.":
        "La unidad elegida difiere de la hipótesis geométrica. No se ha aplicado ninguna sustitución automática de unidad.",
    "The source drawing cannot be used as the analysis output target.":
        "El dibujo de origen no puede usarse como destino de la salida del análisis.",
    "The unit could not be determined automatically, but {0} column labels agree with the drawn shapes at one standard scale:\n\n    Scale: {1}  ({2:g} cm per drawing unit)\n    Column layer: {3}\n    Labels read: {4}\n\nCheck the title block (e.g. 1/50). If it matches, the analysis will use this scale as a calibration. It is read from the drawing, not physically verified; the report keeps that warning.\n\nAnalyse with this scale?":
        "No se pudo determinar la unidad automáticamente, pero {0} etiquetas de pilares concuerdan con las formas dibujadas a una escala estándar:\n\n    Escala: {1}  ({2:g} cm por unidad de dibujo)\n    Capa de pilares: {3}\n    Etiquetas leídas: {4}\n\nCompruebe el cajetín (p. ej. 1/50). Si coincide, el análisis usará esta escala como calibración. Se lee del dibujo, no está verificada físicamente; el informe mantiene ese aviso.\n\n¿Analizar con esta escala?",
    "There is not enough independent geometry to validate the selected unit. Physical dimensions remain unverified.":
        "No hay suficiente geometría independiente para validar la unidad elegida. Las dimensiones físicas siguen sin verificar.",
    "These are drawing-derived hypotheses, grouped by overlapping display-rounding intervals and distinct source handles; repeated graphics are not independent proof. ":
        "Son hipótesis sacadas del dibujo, agrupadas por intervalos de redondeo de visualización que se solapan y por handles de origen distintos; los gráficos repetidos no son prueba independiente. ",
    "This file holds {0} floor plans: pick one in the Plan list of the Analysis toolbar (analysing the whole file as one plan is meaningless)":
        "Este archivo contiene {0} plantas: elija una en la lista Planta de la barra Análisis (analizar todo el archivo como una sola planta no tiene sentido)",
    'This file holds one floor plan beside other titled drawings (sections, details, tables): pick it in the Plan list of the Analysis toolbar so that only the plan is analysed':
        'Este archivo contiene una planta junto a otros dibujos con título (secciones, detalles, tablas): elíjala en la lista Planta de la barra Análisis para analizar solo la planta',
    "This vertical geometry is an analysis candidate; its physical structural type is unresolved.":
        "Esta geometría vertical es un candidato de análisis; su tipo estructural físico no está resuelto.",
    "Topology evidence":
        "Indicio topológico",
    "U-shaped contour":
        "Contorno en U",
    "UNIT AMBIGUOUS · automatic unit selection stopped":
        "UNIDAD AMBIGUA · selección automática de unidad detenida",
    "UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred":
        "UNIDAD AMBIGUA — análisis automático detenido; no se ha deducido ninguna unidad",
    "UNIT UNVERIFIED · DXF $INSUNITS={0} ({1}); header metadata does not verify physical units":
        "UNIDAD SIN VERIFICAR · DXF $INSUNITS={0} ({1}); los metadatos de la cabecera no verifican las unidades físicas",
    "UNIT: CALIBRATION INCONSISTENT — analysis stopped":
        "UNIDAD: CALIBRACIÓN INCOHERENTE — análisis detenido",
    "UNIT: not analyzed":
        "UNIDAD: sin analizar",
    "Uncertain":
        "Incierto",
    "Uncertainty":
        "Incertidumbre",
    "Unclassified source-axis geometry":
        "Geometría de eje de origen sin clasificar",
    "Unit":
        "Unidad",
    "Unit confidence":
        "Confianza de la unidad",
    "Unit confidence details":
        "Detalles de la confianza de la unidad",
    "Unit safety":
        "Seguridad de la unidad",
    "Unit selection and DXF header conflict remain visible here":
        "La elección de unidad y el conflicto con la cabecera DXF siguen visibles aquí",
    "Unit status code":
        "Código de estado de la unidad",
    "Unit status unavailable — analysis failed":
        "Estado de la unidad no disponible — el análisis falló",
    "Unit status: not analyzed":
        "Estado de la unidad: sin analizar",
    "Unresolved":
        "Sin resolver",
    "Use when the file contains a single floor plan only (no sections or details); no region selection needed":
        "Úselo solo si el archivo tiene una sola planta (sin secciones ni detalles); no hace falta elegir zona",
    "User-selected unit":
        "Unidad elegida por el usuario",
    "User-selected unit agrees with header":
        "La unidad elegida por el usuario coincide con la cabecera",
    "User-selected unit conflicts with header":
        "La unidad elegida por el usuario contradice la cabecera",
    "User-selected unit conflicts with header and geometry hypothesis":
        "La unidad elegida por el usuario contradice la cabecera y la hipótesis geométrica",
    "User-selected unit; header unit unknown":
        "Unidad elegida por el usuario; unidad de la cabecera desconocida",
    "User-supplied calibration is an explicit scale hypothesis. WCS coordinates and geometry remain raw; INSUNITS conflicts and physical-check restrictions remain active. Physical evidence is user-attested, not software-audited.":
        "La calibración del usuario es una hipótesis de escala explícita. Las coordenadas SCU y la geometría siguen brutas; los conflictos INSUNITS y las restricciones de control físico siguen activos. La prueba física la declara el usuario, el programa no la audita.",
    "Vertical":
        "Vertical",
    "Vertical candidate {0:03d} · {1}":
        "Candidato vertical {0:03d} · {1}",
    "Vertical classes: columns {0}":
        "Clases verticales: pilares {0}",
    "Vertical geometry":
        "Geometría vertical",
    "Vertical geometry paths: {0} column-path records + {1} dedicated-wall-path records; {2} unique vertical geometries. Beam pairs {3} geometric + {4} uncertain; Axis motor separately: {5} vertical / {6} horizontal ({7})":
        "Rutas de geometría vertical: {0} registros por la ruta de pilares + {1} por la ruta de muros; {2} geometrías verticales únicas. Pares de vigas {3} geométricos + {4} inciertos; motor de ejes aparte: {5} verticales / {6} horizontales ({7})",
    "Vertical-element class requires review":
        "La clase del elemento vertical requiere revisión",
    "View":
        "Ver",
    "View tools":
        "Herramientas de vista",
    "WCS aligned definition points":
        "Puntos de definición SCU alineados",
    "WCS closed outline; paired source LINEs {0}; grid-label TEXT #{1}; not classified as a beam":
        "Contorno SCU cerrado; LINE de origen emparejadas {0}; TEXT de etiqueta de retícula n.º {1}; no clasificado como viga",
    "WCS coordinate {0}; source geometry":
        "Coordenada SCU {0}; geometría de origen",
    "WCS coordinate {0}; supporting columns {1}; support spread {2}":
        "Coordenada SCU {0}; pilares de apoyo {1}; dispersión del apoyo {2}",
    "WCS coordinates; raw drawing units":
        "Coordenadas SCU; unidades brutas del dibujo",
    "WCS point {0}":
        "Punto SCU {0}",
    "WCS region: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}":
        "Zona SCU: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}",
    "WCS span":
        "Luz SCU",
    "WCS witness points projected along OCS dimension direction":
        "Puntos testigo SCU proyectados según la dirección de cota SCO",
    "Wait for or cancel the current analysis before changing the region.":
        "Espere a que termine el análisis en curso o cancélelo antes de cambiar la zona.",
    "Wait for or cancel the running analysis before clearing calibration.":
        "Espere a que termine el análisis en curso o cancélelo antes de borrar la calibración.",
    "Wait for the current analysis to finish before opening another drawing":
        "Espere a que termine el análisis en curso antes de abrir otro dibujo",
    "Wall candidates":
        "Muros candidatos",
    "Wall shape {0:03d} · {1}":
        "Forma de muro {0:03d} · {1}",
    "Wall-shape candidate":
        "Forma de muro candidata",
    "Wall-type candidate":
        "Tipo de muro candidato",
    "Walls":
        "Muros",
    "Warning":
        "Aviso",
    "Whole drawing = one plan":
        "Todo el dibujo = una planta",
    "Witness + baseline handles":
        "Handles testigo + de base",
    "Write estimated axes to DXF (AKS_TAHMIN)":
        "Escribir los ejes estimados en el DXF (AKS_TAHMIN)",
    "X {0:,.3f}   Y {1:,.3f}   (raw drawing units)":
        "X {0:,.3f}   Y {1:,.3f}   (unidades brutas del dibujo)",
    "X —   Y —   (raw drawing units)":
        "X —   Y —   (unidades brutas del dibujo)",
    "Zoom in":
        "Acercar",
    "Zoom in (+)":
        "Acercar (+)",
    "Zoom out":
        "Alejar",
    "Zoom out (−)":
        "Alejar (−)",
    "bbox {0}, {1} — {2}, {3} raw units":
        "bbox {0}; {1} — {2}; {3} unidades brutas",
    "boundary review {0}":
        "revisión del contorno {0}",
    "display text unavailable":
        "texto de visualización no disponible",
    "free WCS point · no snap within 14 screen pixels":
        "punto SCU libre · sin referencia a menos de 14 píxeles",
    "no detail heading":
        "sin título de detalle",
    "non-finite WCS definition point":
        "punto de definición SCU no finito",
    "non-finite dimension measurement or projected point":
        "medida de cota o punto proyectado no finito",
    "non-positive or non-finite dimension data":
        "datos de cota nulos, negativos o no finitos",
    "original definition points retained":
        "puntos de definición originales conservados",
    "owner-reviewed drawing scale":
        "escala del dibujo revisada por el propietario",
    "section note {0} #{1}":
        "nota de sección {0} n.º {1}",
    "selected region and exact source hash":
        "zona elegida y hash de origen exacto",
    "unrepresentable dimension scale proposal":
        "propuesta de escala de cota no representable",
    "unverified scale hypothesis":
        "hipótesis de escala sin verificar",
    "user-attested external references":
        "referencias externas declaradas por el usuario",
    "virtual/no handle":
        "virtual/sin handle",
    "wall candidates {0}":
        "muros candidatos {0}",
    "whole drawing and exact source hash":
        "todo el dibujo y hash de origen exacto",
    "zero DIMLFAC cannot produce a usable length proposal":
        "un DIMLFAC nulo no puede dar una longitud utilizable",
    "{0} dimension-derived scale group(s) are listed; none is applied.":
        "Se listan {0} grupos de escala sacados de cotas; no se aplica ninguno.",
    "{0} distinct WCS spans; numerical consistency only, not physical verification.":
        "{0} luces SCU distintas; solo coherencia numérica, no verificación física.",
    "{0} distinct references are user-attested as externally verified. The software has not independently audited those sources.":
        "{0} referencias distintas las declara el usuario como verificadas externamente. El programa no ha auditado esas fuentes.",
    "{0} errors, {1} warnings, {2} notes. Counts are geometric candidates, not verified members.":
        "{0} errores, {1} avisos, {2} notas. Los recuentos son candidatos geométricos, no elementos verificados.",
    "{0} multi-geometry groups; largest: {1}":
        "{0} grupos con varias geometrías; el mayor: {1}",
    "{0} paired beams ({1} with a source label)":
        "{0} vigas emparejadas ({1} con etiqueta de origen)",
    "{0} plans found — choose…":
        "{0} plantas encontradas — elegir…",
    "{0} to review":
        "{0} por revisar",
    "{0} vertical elements: ":
        "{0} elementos verticales: ",
    "{0} wall candidates":
        "{0} muros candidatos",
    "{0} {1}: {2} independent source geometry / {3} labels":
        "{0} {1}: {2} geometrías de origen independientes / {3} etiquetas",
    "{0} · source label {1} · physical member unverified":
        "{0} · etiqueta de origen {1} · elemento físico sin verificar",
    "{0}: 1 {1} = {2:.12g} raw CAD units. Raw WCS geometry is unchanged. {3}":
        "{0}: 1 {1} = {2:.12g} unidades CAD brutas. La geometría SCU bruta no cambia. {3}",
    "{0}: conflicting or insufficient references. Analysis will not run.":
        "{0}: referencias contradictorias o insuficientes. El análisis no se ejecutará.",
    "Language / Dil":
        "Idioma / Dil",
    "Wait for the current reading or analysis to finish before changing the language.":
        "Espere a que termine la lectura o el análisis en curso antes de cambiar el idioma.",
    "Interface language for this run (tr, en, de, fr, it, es or sv); read at start-up":
        "Idioma de la interfaz para esta ejecución (tr, en, de, fr, it, es o sv); se lee al iniciar",
    "Use":
        "Usar",
    "On":
        "Activo",
    "{0} columns":
        "{0} pilares",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit":
        "UNIDAD: PERSONALIZADA {0} · {1:.8g} bruto/unidad",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit · {2}":
        "UNIDAD: PERSONALIZADA {0} · {1:.8g} bruto/unidad · {2}",
    "{0} · {1} · {2:,} displayed{3}":
        "{0} · {1} · {2:,} mostrados{3}",
    "UNIT: {0} · {1} · {2}":
        "UNIDAD: {0} · {1} · {2}",
    "none":
        "ninguno",
    "unavailable":
        "no disponible",
    "unresolved":
        "sin resolver",
    "Displayed category":
        "Categoría mostrada",
    "Displayed result":
        "Resultado mostrado",
    "Displayed evidence":
        "Indicio mostrado",
    "Source handle(s)":
        "Handle(s) de origen",
    "Display details":
        "Detalles de visualización",
    "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.\n\nPrepare the plan in AutoCAD as a separate DWG/DXF file (WBLOCK). Then open it: File → Open DXF / DWG… (Ctrl+O), a recent file, or drag a .dxf / .dwg file here.":
        "Cargue únicamente el plano de encofrado de hormigón armado de una sola planta. Cargar planos de arquitectura, secciones, detalles de armado o láminas mixtas puede producir resultados de análisis incorrectos.\n\nPrepare el plano en AutoCAD como archivo DWG/DXF independiente (WBLOCK). Después ábralo: Archivo → Abrir DXF / DWG… (Ctrl+O), un archivo reciente, o arrastre aquí un archivo .dxf / .dwg.",
    "Recent files":
        "Archivos recientes",
    "Export element list (CSV)…":
        "Exportar lista de elementos (CSV)…",
    "Columns, walls and beams with labels, sizes and classes, for a spreadsheet":
        "Pilares, muros y vigas con etiquetas, dimensiones y clases, para una hoja de cálculo",
    "CSV tables (*.csv)":
        "Tablas CSV (*.csv)",
    "{0} elements written to {1}":
        "{0} elementos escritos en {1}",
    "Search results: label, class, handle… (Ctrl+F)":
        "Buscar en los resultados: etiqueta, clase, handle… (Ctrl+F)",
    "Search results":
        "Buscar en los resultados",
    "Help":
        "Ayuda",
    "User guide…":
        "Guía de uso…",
    "User guide":
        "Guía de uso",
    "Close":
        "Cerrar",
    "◀ Previous uncertain":
        "◀ Incierto anterior",
    "Next uncertain ▶":
        "Incierto siguiente ▶",
    "Go to the previous uncertain item (Shift+F3)":
        "Ir al elemento incierto anterior (Shift+F3)",
    "Go to the next uncertain item (F3)":
        "Ir al elemento incierto siguiente (F3)",
    "Next uncertain item":
        "Elemento incierto siguiente",
    "Previous uncertain item":
        "Elemento incierto anterior",
    "No uncertain items in the results":
        "No hay elementos inciertos en los resultados",
    "Uncertain item {0} of {1}":
        "Elemento incierto {0} de {1}",
    "{0} s":
        "{0} s",
    "{0} min {1} s":
        "{0} min {1} s",
    "{0} · {1} · {2}":
        "{0} · {1} · {2}",
    "{0} {1}":
        "{0} {1}",
    "reading the drawing":
        "leyendo el dibujo",
    "columns":
        "pilares",
    "walls":
        "muros",
    "beams":
        "vigas",
    "classifying columns and walls":
        "clasificando pilares y muros",
    "axes":
        "ejes",
    "writing the result":
        "escribiendo el resultado",
    "Check":
        "Revisión",
    "You marked this result as correct":
        "Marcó este resultado como correcto",
    "You marked this result as wrong":
        "Marcó este resultado como erróneo",
    "Not checked yet: right-click, or Ctrl+1 correct / Ctrl+2 wrong":
        "Aún no revisado: clic derecho, o Ctrl+1 correcto / Ctrl+2 erróneo",
    "Select a result row first":
        "Elija primero una fila de resultados",
    "This row has no source handle; it cannot be marked":
        "Esta fila no tiene handle de origen; no se puede marcar",
    "The check could not be saved: {0}":
        "No se pudo guardar la revisión: {0}",
    "Checked results in this drawing: {0} correct, {1} wrong":
        "Resultados revisados en este dibujo: {0} correctos, {1} erróneos",
    "Mark as correct (Ctrl+1)":
        "Marcar como correcto (Ctrl+1)",
    "Mark as wrong (Ctrl+2)":
        "Marcar como erróneo (Ctrl+2)",
    "Clear check mark (Ctrl+0)":
        "Quitar la marca de revisión (Ctrl+0)",
    "Mark result as correct":
        "Marcar el resultado como correcto",
    "Mark result as wrong":
        "Marcar el resultado como erróneo",
    "Clear check mark":
        "Quitar la marca de revisión",
    "Open error log folder":
        "Abrir la carpeta del registro de errores",
    "The error log folder could not be created: {0}":
        "No se pudo crear la carpeta del registro de errores: {0}",
    "Could not open error log folder":
        "No se pudo abrir la carpeta del registro",
    "The system file manager did not open this folder:\n{0}\n\nUse Copy path to open it manually.":
        "El gestor de archivos no abrió esta carpeta:\n{0}\n\nUse Copiar ruta para abrirla manualmente.",
    "Copy path":
        "Copiar ruta",
    "Export check marks (JSON)…":
        "Exportar las marcas de revisión (JSON)…",
    "Your correct/wrong marks for this drawing, without file names, as ground truth":
        "Sus marcas correcto/erróneo para este dibujo, sin nombres de archivo, como referencia (ground truth)",
    "No check marks for this drawing yet":
        "Todavía no hay marcas de revisión en este dibujo",
    "JSON files (*.json)":
        "Archivos JSON (*.json)",
    "{0} check marks written to {1}":
        "{0} marcas de revisión escritas en {1}",
    "Quick start…":
        "Inicio rápido…",
    "Quick start":
        "Inicio rápido",
    "Keyboard and mouse…":
        "Teclado y ratón…",
    "Keyboard and mouse":
        "Teclado y ratón",
    "1. Open a DXF or DWG (Ctrl+O, Recent files, or drag it onto the window). The source is never changed.\n2. A file with a single plan can use Whole drawing = one plan. If the sheet holds several floor plans, pick one in the Plan list; otherwise use 1 · Select region and drag a rectangle around one floor plan.\n3. Press 2 · Analyze region. If the unit is unclear (e.g. a 1/50 sheet drawn in paper metres), the program offers the scale it reads from the column labels; accept it only if it matches the title block.\n4. Read the Summary row first. Double-click a result row to zoom to it; Ctrl+F searches the results.\n5. File → Export element list (CSV) gives a spreadsheet; Export analysis DXF gives the marked drawing.\n\nEvery class is a candidate found from geometry and labels; an engineer checks it before use.":
        "1. Abra un DXF o DWG (Ctrl+O, Archivos recientes, o arrástrelo a la ventana). El origen nunca se modifica.\n2. Un archivo con una sola planta puede usar Todo el dibujo = una planta. Si el plano tiene varias plantas, elija una en la lista Planta; si no, use 1 · Elegir zona y trace un rectángulo alrededor de una planta.\n3. Pulse 2 · Analizar zona. Si la unidad no está clara (p. ej. un plano 1/50 dibujado en metros de papel), el programa propone la escala leída en las etiquetas de pilares; acéptela solo si coincide con el cajetín.\n4. Lea primero la fila Resumen. Doble clic en una fila de resultado para acercarse; Ctrl+F busca en los resultados.\n5. Archivo → Exportar lista de elementos (CSV) da una hoja de cálculo; Exportar DXF de análisis da el dibujo marcado.\n\nCada clase es un candidato hallado a partir de la geometría y las etiquetas; un ingeniero lo comprueba antes de usarlo.",
    "Ctrl+O  open drawing\nF  fit drawing\n+ / −  zoom\nMouse wheel  zoom at the pointer\nMiddle button drag  pan\nEsc  cancel the current interaction\nCtrl+F  search results\nDouble-click a result  zoom to the element\nF3 / Shift+F3  next / previous uncertain item\nCtrl+1 / Ctrl+2 / Ctrl+0  mark the result correct / wrong, clear the mark\nF1  user guide\nCtrl+Q  quit":
        "Ctrl+O  abrir dibujo\nF  ajustar el dibujo\n+ / −  zoom\nRueda del ratón  zoom en el puntero\nArrastrar con el botón central  desplazar\nEsc  cancelar la interacción en curso\nCtrl+F  buscar en los resultados\nDoble clic en un resultado  acercarse al elemento\nF3 / Shift+F3  elemento incierto siguiente / anterior\nCtrl+1 / Ctrl+2 / Ctrl+0  marcar el resultado correcto / erróneo, quitar la marca\nF1  guía de uso\nCtrl+Q  salir",
    "Show only this layer":
        "Mostrar solo esta capa",
    "Show only these {0} layers":
        "Mostrar solo estas {0} capas",
    "Design code":
        "Norma de cálculo",
    "TBDY 2018 (Turkish Building Earthquake Code)":
        "TBDY 2018 (Reglamento sísmico turco de edificación)",
    "EN 1998-1:2004 (Eurocode 8, experimental)":
        "EN 1998-1:2004 (Eurocódigo 8, experimental)",
    "Wall definition and minimum column prescreen thresholds; applies to the next analysis":
        "Definición de muro y umbrales mínimos de preselección de pilares; se aplica al próximo análisis",
    "Design code: {0}. It applies to the next analysis.":
        "Norma de cálculo: {0}. Se aplica al próximo análisis.",
    "({0:.12g}, {1:.12g}) WCS · manual":
        "({0:.12g}, {1:.12g}) SCU · manual",
    "{0} snap · {1} · {2}":
        "referencia {0} · {1} · {2}",
    "Endpoint":
        "Extremo",
    "Midpoint":
        "Punto medio",
    "label {0}: {1} #{2}":
        "etiqueta {0}: {1} n.º {2}",
    ", {0} uncertain":
        ", {0} inciertos",
    "uncertain {0}":
        "inciertos {0}",
    "DIMENSION {0}; layer {1}; unresolved DIMLFAC":
        "DIMENSION {0}; capa {1}; DIMLFAC sin resolver",
    "Beam layer from beam labels: {0} ({1} of {2} beam labels sit next to two parallel lines spaced by their width on this layer). It is selected together with the scale.":
        "Capa de vigas según las etiquetas de vigas: {0} ({1} de {2} etiquetas de vigas están junto a dos líneas paralelas separadas por su ancho en esta capa). Se elige junto con la escala.",

    'Development build': 'Versión de desarrollo',
    'Loading application modules…': 'Cargando módulos…',
    'Restoring preferences…': 'Restaurando preferencias…',
    'Preparing workspace…': 'Preparando el espacio de trabajo…',
    'About SCA': 'Acerca de SCA',
    'macOS did not provide an accessible display. Open Structural CAD Analyzer from Finder in your normal desktop session.': 'macOS no proporcionó una pantalla accesible. Abra Structural CAD Analyzer desde Finder en su sesión de escritorio habitual.',
    'Drawing region':
        'Zona de dibujo',
    'Scale stated by labels':
        'Escala indicada por las etiquetas',
    "No scale could be suggested for the whole sheet. In this drawing region the column labels indicate the scale {0} (column layer '{1}', {2} matches). Select this region as the analysis region and run the analysis again; the suggestion applies to that region only. Region corners: {3}":
        "No se pudo proponer una escala para todo el plano. En esta zona de dibujo las etiquetas de los pilares indican la escala {0} (capa de pilares '{1}', {2} coincidencias). Seleccione esta zona como zona de análisis y vuelva a ejecutar el análisis; la propuesta solo vale para esa zona. Esquinas de la zona: {3}",
    '{0} drawing regions state a scale — choose…':
        '{0} zonas de dibujo indican una escala — elegir…',
    'Region · {0} · {1} matches':
        'Zona · {0} · {1} coincidencias',
    'Wait until the drawing has loaded':
        'Espere a que termine de cargarse el dibujo',
    'Unit evidence':
        'Evidencia de unidad',
    'not stated':
        'no indicada',
    'The DXF header says {0}, but the measured column sizes indicate {1}. This conflict is not resolved automatically.':
        'La cabecera DXF indica {0}, pero las dimensiones medidas de los pilares indican {1}. Este conflicto no se resuelve automáticamente.',
    'The verified column sizes point to different units, so no unit is chosen automatically.':
        'Las dimensiones verificadas de los pilares indican unidades distintas; no se elige ninguna unidad automáticamente.',
    'Columns are drawn only with separate lines; the unit is not inferred from lines alone.':
        'Los pilares están dibujados solo con líneas sueltas; la unidad no se deduce solo de líneas.',
    'The DXF header states a unit that automatic selection does not support.':
        'La cabecera DXF indica una unidad que la selección automática no admite.',
    'Automatic selection needs at least {0} independent column sections, one of them a verified rectangle; this drawing area gave {1}.':
        'La selección automática necesita al menos {0} secciones de pilar independientes, una de ellas un rectángulo verificado; esta zona del dibujo dio {1}.',
    'The verified sizes do not fit the column size range in any supported unit.':
        'Las dimensiones verificadas no encajan en el rango de pilares en ninguna unidad admitida.',
    'What you can do: if you know the drawing unit, choose it in the Unit list and run the analysis again (the report keeps this warning); or calibrate the scale from a known distance; or select a region that contains more labelled columns.':
        'Qué puede hacer: si conoce la unidad del dibujo, elíjala en la lista Unidad y vuelva a ejecutar el análisis (el informe conserva este aviso); o calibre la escala con una distancia conocida; o seleccione una región con más pilares etiquetados.',
    'Header: {0} · Geometry: {1} · Sources: {2}/{3}':
        'Cabecera: {0} · Geometría: {1} · Fuentes: {2}/{3}',
    'Unit indicated by geometry':
        'Unidad indicada por la geometría',
    'Independent column sections':
        'Secciones de pilar independientes',
    'Verified samples':
        'Muestras verificadas',
    'Stop code':
        'Código de parada',
    'Finding group':
        'Grupo de hallazgos',
    '{0} findings · {1} distinct source handles. Double-click to list them.':
        '{0} hallazgos · {1} handles de origen distintos. Doble clic para listarlos.',
    'Findings':
        'Hallazgos',
    'Distinct source handles':
        'Handles de origen distintos',
    'The drawing changed on disk while the language was changed; previous results were discarded.':
        'El dibujo cambió en el disco durante el cambio de idioma; los resultados anteriores se descartaron.',
    'Language':
        'Idioma',
    'Results carried over':
        'Resultados conservados',
    "These results were computed before the language change. Their codes and labels follow the new language; the engine's own reasons stay in the language the analysis ran in. Run the analysis again to have them in the new language.":
        'Estos resultados se calcularon antes del cambio de idioma. Los códigos y etiquetas siguen el nuevo idioma; los motivos del motor quedan en el idioma del análisis. Vuelva a ejecutar el análisis para tenerlos en el nuevo idioma.',
    'Results carried over to the new language; engine reasons keep the language of the analysis.':
        'Resultados conservados en el nuevo idioma; los motivos del motor mantienen el idioma del análisis.',
    'The carried results do not belong to the reopened drawing or analysis region; they were discarded. Run the analysis again.':
        'Los resultados transferidos no pertenecen al dibujo reabierto ni a la zona de análisis; se descartaron. Ejecute el análisis de nuevo.',
    'The drawing could not be opened again after the language change; previous results were discarded.':
        'No se pudo volver a abrir el dibujo tras el cambio de idioma; los resultados anteriores se descartaron.',
    'missing or unreadable':
        'falta o no se puede leer',
    'Export refused':
        'Exportación rechazada',
    'The drawing on disk is no longer the version this output belongs to (analysed SHA-256 {0}…, on disk: {1}). Nothing was written. Open the drawing again and run the analysis on the current file.':
        'El dibujo en el disco ya no es la versión a la que pertenece esta salida (SHA-256 analizado {0}…, en el disco: {1}). No se escribió nada. Vuelva a abrir el dibujo y ejecute el análisis sobre el archivo actual.',
    'Source file':
        'Archivo de origen',
    'Results belong to the previous version':
        'Resultados de la versión anterior',
    'The file on disk changed after the analysis (analysed SHA-256 {0}…, on disk: {1}). These results belong to the previous version of the file; exports are disabled. Open the drawing again and run the analysis on the current file.':
        'El archivo en el disco cambió después del análisis (SHA-256 analizado {0}…, en el disco: {1}). Estos resultados pertenecen a la versión anterior del archivo; la exportación está desactivada. Vuelva a abrir el dibujo y ejecute el análisis sobre el archivo actual.',
    'Results belong to the previous version of the file (analysed SHA-256 {0}…); exports are disabled.':
        'Los resultados pertenecen a la versión anterior del archivo (SHA-256 analizado {0}…); la exportación está desactivada.',
    'shown':
        'mostrada',
    'not resolved in viewport':
        'no resuelta en la vista',
    ' · four source LINEs; closed WCS contour':
        ' · cuatro LINE de origen; contorno WCS cerrado',
    'no approximate label or note':
        'sin etiqueta o nota cercana',
    'source tag {0} #{1} · {2}':
        'etiqueta de origen {0} #{1} · {2}',
    '{0} undecided geometries: beams {1}, vertical elements {2}, label-free wall candidates {3}; in two lists {4}; also decided elsewhere {5}':
        '{0} geometrías indecisas: vigas {1}, elementos verticales {2}, candidatos a muro sin etiqueta {3}; en dos listas {4}; decididas en otro lugar {5}',
    'Competing hypotheses':
        'Hipótesis en competencia',
    'Beam uncertainty rate':
        'Tasa de incertidumbre de vigas',
    'Vertical uncertainty rate':
        'Tasa de incertidumbre de elementos verticales',
    'Uncertain inventory':
        'Inventario de incertidumbres',
    'Each record needs human review; none is a verified member or a decided non-member':
        'Cada registro requiere revisión humana; ninguno es un elemento verificado ni un no-elemento decidido',
    'One record per source geometry across every result list':
        'Un registro por geometría de origen en todas las listas de resultados',
    'Report keys':
        'Claves del informe',
    # Finding codes that reached the results table untranslated (Beta 3 language audit).
    'Axis label not matched':
        'Etiqueta de eje no emparejada',
    'Layers not recognised automatically':
        'Capas no reconocidas automáticamente',
    'Whole drawing analysed as one plan':
        'Todo el dibujo analizado como una planta',
    'Beam or wall: not distinguishable':
        'Viga o muro: no distinguible',
    'Yes':
        'Sí',
    'No':
        'No',
    'Conditional scale hypothesis':
        'Hipótesis de escala condicional',
    'Unverified dimension':
        'Dimensión no verificada',
    'Exact geometry':
        'Geometría exacta',
    'Not enough free disk space. Free some space or choose another drive, then export again.':
        'No hay suficiente espacio libre en el disco. Libere espacio o elija otra unidad y vuelva a exportar.',
    'No permission to write in this folder. Choose a folder you own, e.g. Documents.':
        'Sin permiso de escritura en esta carpeta. Elija una carpeta propia, p. ej. Documentos.',
    'The folder does not exist or is not reachable. Choose another folder.':
        'La carpeta no existe o no es accesible. Elija otra carpeta.',
    'The file could not be written.':
        'No se pudo escribir el archivo.',
    'Nothing else was changed; an existing file with this name was kept.':
        'No se modificó nada más; se conservó el archivo existente con este nombre.',
    'Choose a .dxf or .dwg file. Other formats (PDF, images, text) cannot be analysed; save the plan as DXF in your CAD program first.':
        'Elija un archivo .dxf o .dwg. Otros formatos (PDF, imágenes, texto) no se pueden analizar; guarde primero el plano como DXF en su programa CAD.',
    'The file is empty (0 bytes). It may still be copying or downloading; wait until it is complete, or save it again in your CAD program.':
        'El archivo está vacío (0 bytes). Puede que aún se esté copiando o descargando; espere a que termine, o guárdelo de nuevo en su programa CAD.',
    'The file is empty (0 bytes).':
        'El archivo está vacío (0 bytes).',
    'Unit ambiguous':
        'Unidad ambigua',
    'Calibration invalid':
        'Calibración no válida',
    'unrecognized':
        'no reconocido',
    'unitless':
        'sin unidad',
    'inches':
        'pulgadas',
    'feet':
        'pies',
    'miles':
        'millas',
    'unsupported code':
        'código no admitido',
    'unset':
        'no definido',
    'European drawings (also the sample plans demo_IT, demo_ES and demo_SV): choose Analysis → Design code → EN 1998-1 before analysing; European beam labels and wall layer names are recognised only under that profile.':
        'Dibujos europeos (también los planos de ejemplo demo_IT, demo_ES y demo_SV): antes del análisis elija Análisis → Norma de cálculo → EN 1998-1; las etiquetas europeas de vigas y los nombres de capa de muros solo se reconocen con este perfil.',
}
