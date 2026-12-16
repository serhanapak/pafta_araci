"""Italian interface text (English source text -> Italian).

Terms follow docs/terim_sozlugu.md (verified multilingual table).
Strings without an entry fall back to English. Not yet reviewed by a native-speaking engineer.
"""

IT = {
    "{0}. {1} · {2} columns":
        "{0}. {1} · {2} pilastri",
    "untitled plan":
        "pianta senza titolo",
    " · same title, {0} of {1} from the left":
        " · stesso titolo, {0} di {1} da sinistra",
    "Unlabeled":
        "Senza etichetta",
    "Candidate":
        "Candidato",
    "Source geometry has not been classified as an axis":
        "La geometria sorgente non è stata classificata come asse",
    "Inclined line not supported":
        "Linea inclinata non supportata",
    "Inclined axis geometry not supported":
        "Geometria d'asse inclinata non supportata",
    "Axis piece joined to a bubble; unresolved":
        "Tratto d'asse collegato a un pallino; non risolto",
    "Header unit not supported":
        "Unità dell'intestazione non supportata",
    "User calibration":
        "Calibrazione dell'utente",
    "Calibration: several consistent references":
        "Calibrazione: più riferimenti coerenti",
    "Calibration: single reference":
        "Calibrazione: un solo riferimento",
    "Overlap of vertical outlines not decidable":
        "Sovrapposizione di contorni verticali non decidibile",
    "Same vertical outline drawn more than once":
        "Stesso contorno verticale disegnato più volte",
    "System check…":
        "Verifica del sistema…",
    "System check":
        "Verifica del sistema",
    "Item":
        "Voce",
    "Value":
        "Valore",
    "Vertical outlines overlap in plan":
        "Contorni verticali sovrapposti in pianta",
    "Vertical elements form separate groups":
        "Gli elementi verticali formano gruppi separati",
    "Group is a scaled copy of another":
        "Gruppo copia in scala di un altro",
    "Same element layout repeated":
        "Stessa disposizione di elementi ripetuta",
    "Group separation on the threshold":
        "Separazione dei gruppi sulla soglia",
    "Section label differs from drawn section":
        "L'etichetta di sezione differisce dalla sezione disegnata",
    "Section labels differ by a common factor":
        "Le etichette di sezione differiscono per un fattore comune",
    "Section labels could not be related to detected elements":
        "Etichette di sezione non riferibili agli elementi rilevati",
    "Vertical-element count is an interval":
        "Il conteggio degli elementi verticali è un intervallo",
    "overlapping outlines: {0} to {1} separate elements":
        "contorni sovrapposti: da {0} a {1} elementi distinti",
    "unknown":
        "sconosciuto",
    "{0:.1f} GB":
        "{0:.1f} GB",
    "Low (8 GB class or ≤ 2 cores)":
        "Bassa (classe 8 GB o ≤ 2 core)",
    "Medium":
        "Media",
    "High (≥ 16 GB and ≥ 6 cores)":
        "Alta (≥ 16 GB e ≥ 6 core)",
    "No OpenGL graphics context (headless or driver missing)":
        "Nessun contesto grafico OpenGL (senza schermo o driver mancante)",
    "software renderer (drawn by the processor)":
        "renderer software (disegnato dal processore)",
    "Operating system":
        "Sistema operativo",
    "Python / Qt":
        "Python / Qt",
    "Memory (total / free)":
        "Memoria (totale / libera)",
    "Memory used by SCA":
        "Memoria usata da SCA",
    "Processor cores":
        "Core del processore",
    "Graphics (GPU)":
        "Grafica (GPU)",
    "Machine class":
        "Classe della macchina",
    "Single-core speed score":
        "Punteggio di velocità single-core",
    "{0:.1f} million operations/s (compares machines only)":
        "{0:.1f} milioni di operazioni/s (serve solo a confrontare le macchine)",
    "Memory of the open drawing":
        "Memoria del disegno aperto",
    "the open drawing is released before another is read":
        "il disegno aperto viene rilasciato prima di leggerne un altro",
    "memory is returned to the system after each analysis":
        "la memoria viene restituita al sistema dopo ogni analisi",
    "the analysis runs at low priority so the window stays responsive":
        "l'analisi gira a bassa priorità perché la finestra resti reattiva",
    "a warning is shown when an analysis may not fit in free memory":
        "viene mostrato un avviso se un'analisi potrebbe non stare nella memoria libera",
    "Adaptations in force":
        "Adattamenti attivi",
    "Graphics use":
        "Uso della grafica",
    "The drawing is painted by Qt's raster engine on every machine; analysis results never depend on the graphics card.":
        "Il disegno è dipinto dal motore raster di Qt su ogni macchina; i risultati dell'analisi non dipendono mai dalla scheda grafica.",
    "Low memory":
        "Memoria scarsa",
    "The analysis of this drawing is expected to need about {0:.1f} GB more memory; {1:.1f} GB is free. The computer may slow down sharply. Close other programs before continuing.\n\nStart the analysis anyway?":
        "L'analisi di questo disegno dovrebbe richiedere circa {0:.1f} GB di memoria in più; {1:.1f} GB sono liberi. Il computer può rallentare molto. Chiudi altri programmi prima di continuare.\n\nAvviare comunque l'analisi?",
    'Work area':
        'Area di lavoro',
    'Switch between light and dark work area':
        'Passa tra area di lavoro chiara e scura',
    'source drawing axes':
        'assi del disegno sorgente',
    'estimated from column centres':
        'stimati dai centri dei pilastri',
    'Whole element inside the region':
        "Elemento interamente nell'area",
    'Whole sheet; carrier blocks flattened':
        'Tavola intera; blocchi portanti esplosi',
    'not reported':
        'non indicato',
    'Conditional pre-screen':
        'Controllo preliminare condizionato',
    'Not assessed':
        'Non valutato',
    'raw CAD units':
        'unità CAD grezze',
    'single reference':
        'un solo riferimento',
    'several consistent references':
        'più riferimenti coerenti',
    'Sheet type':
        'Tipo di tavola',
    'Not a formwork plan?':
        'Non è una pianta di carpenteria?',
    "The sheet's own titles name sections, details or other drawings, not a floor formwork plan (e.g. '{0}'). Choosing a unit by hand analyses it anyway, and the counts will include non-structural shapes such as furniture or stair outlines.":
        "I titoli della tavola indicano sezioni, dettagli o altri disegni, non una pianta di carpenteria di piano (es. '{0}'). Scegliendo l'unità a mano l'analisi viene eseguita comunque e i conteggi includeranno forme non strutturali come arredi o contorni di scale.",
    'Theme':
        'Tema',
    'Follow the system':
        'Segui il sistema',
    'Light':
        'Chiaro',
    'Dark':
        'Scuro',
    'The file was not found. It may have been moved, renamed or deleted.':
        'File non trovato. Potrebbe essere stato spostato, rinominato o eliminato.',
    'The file cannot be read: no permission. Copy it to a folder you own and open the copy.':
        'Impossibile leggere il file: permesso negato. Copiatelo in una cartella vostra e aprite la copia.',
    'Not enough memory to read this drawing. Close other programs, or save only the needed plan to a new file.':
        'Memoria insufficiente per leggere il disegno. Chiudete altri programmi o salvate solo la pianta necessaria in un nuovo file.',
    'The DWG file could not be read. Save it as DXF in your CAD program (or run AUDIT / RECOVER first) and open the DXF.':
        'Impossibile leggere il file DWG. Salvatelo come DXF nel programma CAD (eventualmente dopo AUDIT / RECOVER) e aprite il DXF.',
    'The file is damaged or is not a DXF drawing. Run AUDIT / RECOVER in your CAD program, save it again and retry.':
        'Il file è danneggiato o non è un disegno DXF. Eseguite AUDIT / RECOVER nel programma CAD, salvate di nuovo e riprovate.',
    'Technical detail:':
        'Dettaglio tecnico:',
    "\nDWG reader: ACadSharp {0}; status {1}; notices {2}; review required={3}\n":
        "\nLettore DWG: ACadSharp {0}; stato {1}; avvisi {2}; verifica richiesta={3}\n",
    " Cancellation requested for the running analysis.":
        " Annullamento richiesto per l'analisi in corso.",
    " · ACadSharp · {0} reader notices":
        " · ACadSharp · {0} avvisi del lettore",
    "(handle unavailable)":
        "(handle non disponibile)",
    "(source INSERT handle unavailable)":
        "(handle dell'INSERT sorgente non disponibile)",
    "(source handle unavailable)":
        "(handle sorgente non disponibile)",
    "({0}, {1}) → ({2}, {3}) raw units":
        "({0}; {1}) → ({2}; {3}) unità grezze",
    "1 · Select region":
        "1 · Scegli l'area",
    "2 · Analyze region":
        "2 · Analizza l'area",
    ": review the original source geometry and the technical details panel.":
        ": controllare la geometria sorgente originale e il pannello dei dettagli tecnici.",
    "; custom calibration {0}: 1 {1} = {2:.12g} raw CAD units; physical scale is user-supplied, not independently verified":
        "; calibrazione personalizzata {0}: 1 {1} = {2:.12g} unità CAD grezze; la scala fisica è fornita dall'utente, non verificata in modo indipendente",
    "; geometry matching tolerances: {0}":
        "; tolleranze di abbinamento geometrico: {0}",
    "; physical prescreen: {0}":
        "; preselezione fisica: {0}",
    "; text override {0!r}":
        "; testo sostitutivo {0!r}",
    "A CAD drawing is already loading":
        "Un disegno CAD è già in caricamento",
    "A calibration for this same file hash is saved for a different WCS region; it was not loaded.":
        "Una calibrazione per lo stesso hash del file è salvata per un'altra area WCS; non è stata caricata.",
    "A saved calibration exists for an earlier file hash; it was not loaded.":
        "Esiste una calibrazione salvata per un hash di file precedente; non è stata caricata.",
    "A valid SHA-256 digest is required":
        "È richiesto un digest SHA-256 valido",
    "Absolute uncertainty (same unit)":
        "Incertezza assoluta (stessa unità)",
    "Active calibration belongs to a different WCS region; analysis stopped":
        "La calibrazione attiva appartiene a un'altra area WCS; analisi interrotta",
    "Active calibration cleared. Saved calibration history remains available for review.":
        "Calibrazione attiva cancellata. La cronologia delle calibrazioni salvate resta consultabile.",
    "Add checked proposals":
        "Aggiungi le proposte selezionate",
    "Add entered reference":
        "Aggiungi il riferimento inserito",
    "Add largest consistent group":
        "Aggiungi il gruppo coerente più grande",
    "Add largest local group":
        "Aggiungi il gruppo locale più grande",
    "Added {0} drawing-derived proposal(s). Check consistency; these do not establish physical truth.":
        "Aggiunte {0} proposte ricavate dal disegno. Verificare la coerenza; non stabiliscono la realtà fisica.",
    "Adds every usable DIMENSION in the largest numerical-scale group; it does not apply the scale.":
        "Aggiunge tutte le quote (DIMENSION) utilizzabili del gruppo di scala numerica più grande; non applica la scala.",
    "Adds only usable DIMENSION proposals whose definition points lie in the selected WCS region. This does not apply or physically verify the scale.":
        "Aggiunge solo le proposte DIMENSION utilizzabili i cui punti di definizione sono nell'area WCS scelta. La scala non viene applicata né verificata fisicamente.",
    "Advanced: enter WCS coordinates manually":
        "Avanzate: inserire le coordinate WCS a mano",
    "Analysis":
        "Analisi",
    "Analysis DXF exported: {0}":
        "DXF di analisi esportato: {0}",
    "Analysis cancelled; partial output discarded":
        "Analisi annullata; risultato parziale scartato",
    "Analysis complete · candidate semantics and unit warnings are shown below":
        "Analisi completata · gli elementi candidati e gli avvisi sull'unità sono mostrati sotto",
    "Analysis error":
        "Errore di analisi",
    "Analysis failed; details are in the results panel":
        "Analisi non riuscita; dettagli nel pannello dei risultati",
    "Analysis handle":
        "Handle di analisi",
    "Analysis handles":
        "Handle di analisi",
    "Analysis input does not match the verified source content":
        "I dati di analisi non corrispondono al contenuto sorgente verificato",
    "Analysis input; independent of visibility":
        "Dato di analisi; indipendente dalla visibilità",
    "Analysis layer inputs":
        "Layer di ingresso dell'analisi",
    "Analysis region changed; previous results were cleared.":
        "Area di analisi cambiata; i risultati precedenti sono stati cancellati.",
    "Analysis region changed; the previous region calibration was cleared.":
        "Area di analisi cambiata; la calibrazione dell'area precedente è stata cancellata.",
    "Analysis region selected in WCS coordinates":
        "Area di analisi scelta in coordinate WCS",
    "Analysis results":
        "Risultati dell'analisi",
    "Analysis running in background…":
        "Analisi in background…",
    "Analysis stopped":
        "Analisi interrotta",
    "Analysis stopped: calibration references conflict or are insufficient":
        "Analisi interrotta: riferimenti di calibrazione in conflitto o insufficienti",
    "Analysis stopped: unit could not be selected safely":
        "Analisi interrotta: l'unità non può essere scelta in modo sicuro",
    "Analysis-region clipping for display only; the motor supplied a coordinate, not source line endpoints":
        "Ritaglio sull'area di analisi solo per la visualizzazione; il motore ha fornito una coordinata, non gli estremi delle linee sorgente",
    "Analyze selected region":
        "Analizza l'area scelta",
    "Analyze whole drawing as one floor plan":
        "Analizza tutto il disegno come un'unica pianta",
    "Apply calibration":
        "Applica la calibrazione",
    "Approximate geometry measurement":
        "Misura geometrica approssimata",
    "Approximate label evidence":
        "Indizio approssimato dall'etichetta",
    "Approximate section-note evidence":
        "Indizio approssimato dalla nota di sezione",
    "Aspect ratio":
        "Rapporto dei lati",
    "Auto (safe)":
        "Auto (sicuro)",
    "Automatic":
        "Automatico",
    "Automatic geometry choice; header recognized":
        "Scelta geometrica automatica; intestazione riconosciuta",
    "Automatic geometry choice; header unavailable":
        "Scelta geometrica automatica; intestazione non disponibile",
    "Automatic geometry-based selection":
        "Selezione automatica in base alla geometria",
    "Automatic layer detection":
        "Rilevamento automatico dei layer",
    "Automatic mode stops on unit ambiguity. Explicit units remain identified as user assumptions.":
        "La modalità automatica si ferma se l'unità è ambigua. Le unità esplicite restano indicate come ipotesi dell'utente.",
    "Automatic unit safety stopped the analysis. Review the source and choose an explicit unit only when appropriate; the resulting report will retain the conflict warning. ":
        "La sicurezza automatica dell'unità ha interrotto l'analisi. Controllare la sorgente e scegliere un'unità esplicita solo se appropriata; il rapporto manterrà l'avviso di conflitto. ",
    "Axes":
        "Assi",
    "Axis finding":
        "Ricerca degli assi",
    "Axis origin":
        "Origine degli assi",
    "Axis symbol":
        "Simbolo d'asse",
    "Axis {0}; source label: {1}":
        "Asse {0}; etichetta sorgente: {1}",
    "Beam candidate":
        "Trave candidata",
    "Beam geometry":
        "Geometria della trave",
    "Beam geometry {0:03d}":
        "Geometria della trave {0:03d}",
    "Beam-axis diagnostics":
        "Diagnostica degli assi delle travi",
    "Beams":
        "Travi",
    "Boundary review required":
        "Verifica del contorno richiesta",
    "CAD drawing could not be opened":
        "Impossibile aprire il disegno CAD",
    "CAD drawings (*.dxf *.dwg)":
        "Disegni CAD (*.dxf *.dwg)",
    "CAD load failed":
        "Caricamento CAD non riuscito",
    "Calibrate":
        "Calibra",
    "Calibrate custom scale…":
        "Calibra una scala personalizzata…",
    "Calibrate drawing scale":
        "Calibra la scala del disegno",
    "Calibration":
        "Calibrazione",
    "Calibration analysis region must be finite WCS bounds":
        "L'area di analisi della calibrazione deve avere limiti WCS finiti",
    "Calibration applied and saved for this {0}":
        "Calibrazione applicata e salvata per questo {0}",
    "Calibration applied but could not be saved: {0}":
        "Calibrazione applicata ma non salvata: {0}",
    "Calibration applied; source hash unavailable, so it was not saved":
        "Calibrazione applicata; hash sorgente non disponibile, quindi non è stata salvata",
    "Calibration belongs to a selected region; clear it or analyse that region":
        "La calibrazione appartiene a un'area scelta; cancellarla o analizzare quell'area",
    "Calibration consistency tolerance":
        "Tolleranza di coerenza della calibrazione",
    "Calibration history unavailable: {0}":
        "Cronologia delle calibrazioni non disponibile: {0}",
    "Calibration invalid: {0}":
        "Calibrazione non valida: {0}",
    "Calibration is inconsistent; analysis stopped":
        "Calibrazione incoerente; analisi interrotta",
    "Calibration not applied: every reference endpoint must lie inside the selected WCS region.":
        "Calibrazione non applicata: ogni estremo di riferimento deve trovarsi nell'area WCS scelta.",
    "Calibration point selection cancelled":
        "Scelta dei punti di calibrazione annullata",
    "Calibration reference endpoints must lie inside the selected WCS region":
        "Gli estremi dei riferimenti di calibrazione devono trovarsi nell'area WCS scelta",
    "Calibration references":
        "Riferimenti di calibrazione",
    "Calibration scope: selected WCS analysis region. Dimensions outside this region remain visible for context and are excluded from bulk proposal actions.":
        "Ambito della calibrazione: area di analisi WCS scelta. Le quote fuori da quest'area restano visibili come contesto e sono escluse dalle azioni di gruppo.",
    "Calibration status":
        "Stato della calibrazione",
    "Calibration store contains a non-object record":
        "L'archivio di calibrazione contiene un record che non è un oggetto",
    "Calibration store contains a non-object reference":
        "L'archivio di calibrazione contiene un riferimento che non è un oggetto",
    "Calibration store contains an invalid reference: {0}":
        "L'archivio di calibrazione contiene un riferimento non valido: {0}",
    "Calibration store contains an invalid source record":
        "L'archivio di calibrazione contiene un record sorgente non valido",
    "Calibration store has an unsupported or invalid format":
        "L'archivio di calibrazione ha un formato non supportato o non valido",
    "Calibration store physical-evidence metadata conflicts":
        "Metadati di prova fisica in conflitto nell'archivio di calibrazione",
    "Calibration store physical-verification flag is invalid":
        "Indicatore di verifica fisica non valido nell'archivio di calibrazione",
    "Calibration store reference has an unsupported source type":
        "Un riferimento dell'archivio di calibrazione ha un tipo di sorgente non supportato",
    "Calibration store reference has invalid WCS coordinates":
        "Un riferimento dell'archivio di calibrazione ha coordinate WCS non valide",
    "Calibration store reference has invalid physical distance":
        "Un riferimento dell'archivio di calibrazione ha una distanza fisica non valida",
    "Calibration store reference has invalid uncertainty":
        "Un riferimento dell'archivio di calibrazione ha un'incertezza non valida",
    "Calibration store reference has invalid unit or source provenance":
        "Un riferimento dell'archivio di calibrazione ha un'unità o una provenienza non valida",
    "Calibration store reference is missing required fields":
        "Un riferimento dell'archivio di calibrazione non ha i campi richiesti",
    "Calibration was not applied because the selected WCS region changed while the dialog was open.":
        "La calibrazione non è stata applicata perché l'area WCS scelta è cambiata mentre la finestra era aperta.",
    "Cancel active interaction":
        "Annulla l'interazione in corso",
    "Cancel analysis":
        "Annulla l'analisi",
    "Cancellation requested; work will stop at the next safe checkpoint and partial results will be discarded":
        "Annullamento richiesto; il lavoro si fermerà al prossimo punto sicuro e i risultati parziali saranno scartati",
    "Cancelled":
        "Annullato",
    "Category":
        "Categoria",
    "Class confidence":
        "Affidabilità della classe",
    "Classification categories; not verified physical member counts":
        "Categorie di classificazione; non numeri di elementi fisici verificati",
    "Clear active calibration":
        "Cancella la calibrazione attiva",
    "Clear calibration":
        "Cancella la calibrazione",
    "Clear the active scale hypothesis and stale analysis; saved calibration history is retained":
        "Cancella l'ipotesi di scala attiva e l'analisi non aggiornata; la cronologia delle calibrazioni è conservata",
    "Closed axis-bubble cycle {0:03d}":
        "Ciclo chiuso di bolla d'asse {0:03d}",
    "Closed axis-bubble cycle {0:03d} · {1}":
        "Ciclo chiuso di bolla d'asse {0:03d} · {1}",
    "Closed source WCS outline; grid label {0} #{1}":
        "Contorno WCS sorgente chiuso; etichetta di griglia {0} n.{1}",
    "Closed source contour; geometric shape candidate only · raw CAD units":
        "Contorno sorgente chiuso; solo forma geometrica candidata · unità CAD grezze",
    "Closing after the current read or analysis reaches a safe cancellation checkpoint…":
        "Chiusura quando la lettura o l'analisi in corso raggiunge un punto di annullamento sicuro…",
    "Column candidate":
        "Pilastro candidato",
    "Column-center reference":
        "Riferimento del centro del pilastro",
    "Columns":
        "Pilastri",
    "Controls source drawing visibility only. Analysis input layers are selected above; analysis overlays are controlled separately in the results panel.":
        "Controlla solo la visibilità del disegno sorgente. I layer di ingresso dell'analisi si scelgono sopra; le sovrapposizioni di analisi si regolano nel pannello dei risultati.",
    "Coordinate reference {0:03d} · provisional label {1}":
        "Riferimento di coordinate {0:03d} · etichetta provvisoria {1}",
    "Coordinates":
        "Coordinate",
    "Counters":
        "Contatori",
    "DIMENSION {0}; layer {1}; style {2}; {3}{4}; drawing-derived proposal only":
        "DIMENSION {0}; layer {1}; stile {2}; {3}{4}; solo proposta ricavata dal disegno",
    "DIMLFAC={0:g} (effective modelspace factor {1:g})":
        "DIMLFAC={0:g} (fattore effettivo nello spazio modello {1:g})",
    "DXF $INSUNITS={0} ({1}); geometric hypothesis: {2}; analysis unit: {3}; geometry and coordinates remain {4}":
        "DXF $INSUNITS={0} ({1}); ipotesi geometrica: {2}; unità di analisi: {3}; geometria e coordinate restano in {4}",
    "DXF definition points; type unsupported":
        "Punti di definizione DXF; tipo non supportato",
    "DXF drawings (*.dxf)":
        "Disegni DXF (*.dxf)",
    "DXF file to open":
        "File DXF da aprire",
    "DXF type":
        "Tipo DXF",
    "Details":
        "Dettagli",
    "Dim source drawing behind results":
        "Attenua il disegno sorgente dietro i risultati",
    "Dimension diagnostics":
        "Diagnostica delle quote",
    "Dimension-based scale proposals · inspect every group and conflict":
        "Proposte di scala dalle quote · esaminare ogni gruppo e conflitto",
    "Displayed extent":
        "Estensione mostrata",
    "Distinct WCS reference spans":
        "Luci di riferimento WCS distinte",
    "Drag a rectangle to select a region in world coordinates":
        "Trascinare un rettangolo per scegliere un'area in coordinate globali",
    "Drawing changed while a read-only working snapshot was being created":
        "Il disegno è cambiato durante la creazione di una copia di lavoro in sola lettura",
    "Drawing changed while it was being loaded; loaded data was discarded":
        "Il disegno è cambiato durante il caricamento; i dati caricati sono stati scartati",
    "Drawing content changed during analysis; the result was discarded":
        "Il contenuto del disegno è cambiato durante l'analisi; il risultato è stato scartato",
    "Drawing header and geometry disagree on units":
        "L'intestazione e la geometria del disegno non concordano sulle unità",
    "Drawing information":
        "Informazioni sul disegno",
    "Drawing information…":
        "Informazioni sul disegno…",
    "Drawing point selection is unavailable until a drawing is loaded.":
        "La scelta dei punti non è disponibile finché non viene caricato un disegno.",
    "Drawing scale requires unit review":
        "La scala del disegno richiede una verifica dell'unità",
    "Drawing-derived section dimensions":
        "Dimensioni di sezione ricavate dal disegno",
    "ESTIMATE · not source CAD":
        "STIMA · non geometria CAD sorgente",
    "End support evidence":
        "Indizio di appoggio alle estremità",
    "Endpoint and segment-midpoint snaps are available near visible geometry. Dimension proposals are drawing-derived hypotheses, not independent physical proof. {0}":
        "Lo snap a estremi e punti medi è disponibile vicino alla geometria visibile. Le proposte dalle quote sono ipotesi ricavate dal disegno, non una prova fisica indipendente. {0}",
    "Engine layer mapping":
        "Corrispondenza dei layer del motore",
    "Enter both X and Y coordinates":
        "Inserire le coordinate X e Y",
    "Enter one or more known physical distances between raw WCS points":
        "Inserire una o più distanze fisiche note tra punti WCS grezzi",
    "Enter the source of the independently known physical distance.":
        "Indicare la fonte della distanza fisica nota in modo indipendente.",
    "Error":
        "Errore",
    "Estimate · {0} column centers":
        "Stima · {0} centri di pilastri",
    "Evidence":
        "Indizi",
    "Evidence class":
        "Classe dell'indizio",
    "Evidence level":
        "Livello dell'indizio",
    "Exact geometry measurement":
        "Misura geometrica esatta",
    "Explicit analysis layer mapping":
        "Corrispondenza esplicita dei layer di analisi",
    "Explicit user attestation only. Drawing dimensions and DIMLFAC proposals cannot qualify.":
        "Solo attestazione esplicita dell'utente. Le quote del disegno e le proposte DIMLFAC non sono ammesse.",
    "Explicitly export unverified column-center references as dashed geometry on the separate AKS_TAHMIN layer":
        "Esporta esplicitamente i riferimenti dei centri dei pilastri non verificati come tratteggio sul layer separato AKS_TAHMIN",
    "Exploded LINE/TEXT measurement candidates · review source geometry; not calibration proof":
        "Candidati di misura LINE/TEXT esplosi · controllare la geometria sorgente; non prova di calibrazione",
    "Export analysis DXF":
        "Esporta il DXF di analisi",
    "Export analysis DXF…":
        "Esporta il DXF di analisi…",
    "Export failed":
        "Esportazione non riuscita",
    "Extent meaning":
        "Significato dell'estensione",
    "File":
        "File",
    "File: {0}\nDXF version: {1}\n$INSUNITS raw header code: {2!r} (metadata only; no unit inference)\n\nModelspace entities: {3:,}\nDisplayed geometry instances: {4:,}\nDisplayed layers: {5}\nLoad: {6:.3f}s parse + {7:.3f}s scene build\nRSS increase / process peak: {8} / {9} MiB\n\n{10}\nDisplayed types: {11}\n\nNot rendered / unsupported counts: {12}\n\nDisplay limitations: curve tessellation is approximate; text glyphs use local system font metrics; entity linetype/lineweight and some annotative/dynamic block behavior are not fully reproduced. This is a read-only review viewport, not a CAD editor or analysis result.":
        "File: {0}\nVersione DXF: {1}\nCodice grezzo $INSUNITS dell'intestazione: {2!r} (solo metadato; nessuna unità dedotta)\n\nEntità dello spazio modello: {3:,}\nIstanze di geometria mostrate: {4:,}\nLayer mostrati: {5}\nCaricamento: {6:.3f}s lettura + {7:.3f}s costruzione della scena\nAumento RSS / picco del processo: {8} / {9} MiB\n\n{10}\nTipi mostrati: {11}\n\nConteggi non resi / non supportati: {12}\n\nLimiti di visualizzazione: la tassellazione delle curve è approssimata; i glifi usano i font del sistema; tipi e spessori di linea delle entità e alcuni comportamenti dei blocchi annotativi/dinamici non sono riprodotti del tutto. È una vista di controllo in sola lettura, non un editor CAD né un risultato di analisi.",
    "Filter layers…":
        "Filtra i layer…",
    "Finding":
        "Rilievo",
    "Fit drawing":
        "Adatta il disegno",
    "Fit drawing (F)":
        "Adatta il disegno (F)",
    "Floor plans found by their titles (… KALIP PLANI) and the columns above them. Choosing one selects its region; check the frame before analysing.":
        "Piante trovate dai loro titoli (… KALIP PLANI) e dai pilastri sopra. Sceglierne una ne seleziona l'area; controllare la cornice prima dell'analisi.",
    "Geometric score={0}; alternatives={1}; alternative geometry={2}; text WCS={3}; text bounds={4}; witness segments={5}; baseline segments={6}; scale intervals={7}; Drawing-internal hypothesis only; independently verify before entering a physical reference.":
        "Punteggio geometrico={0}; alternative={1}; geometria alternativa={2}; testo WCS={3}; limiti del testo={4}; segmenti testimone={5}; segmenti di base={6}; intervalli di scala={7}; Solo ipotesi interna al disegno; verificare in modo indipendente prima di inserire un riferimento fisico.",
    "Geometric shape":
        "Forma geometrica",
    "Geometric shape confidence":
        "Affidabilità della forma geometrica",
    "Geometric shape only · physical wall type unverified":
        "Solo forma geometrica · tipo fisico di parete non verificato",
    "Geometric unit evidence is conflicting":
        "Gli indizi geometrici sull'unità sono in conflitto",
    "Geometric unit hypothesis":
        "Ipotesi geometrica dell'unità",
    "Geometry matching scale warning":
        "Avviso di scala dell'abbinamento geometrico",
    "Geometry measurement unit":
        "Unità di misura geometrica",
    "Grid label":
        "Etichetta di griglia",
    "Grid label WCS":
        "WCS dell'etichetta di griglia",
    "Grid label handle":
        "Handle dell'etichetta di griglia",
    "Grid label layer":
        "Layer dell'etichetta di griglia",
    "Group {0} ({1})":
        "Gruppo {0} ({1})",
    "Handle / layer":
        "Handle / layer",
    "Header $INSUNITS={0} ({1}); this does not verify the selected physical unit.":
        "Intestazione $INSUNITS={0} ({1}); questo non verifica l'unità fisica scelta.",
    "Header unit":
        "Unità dell'intestazione",
    "Header units are unset/unspecified; calibration remains a user hypothesis.":
        "Le unità dell'intestazione non sono impostate; la calibrazione resta un'ipotesi dell'utente.",
    "Hide All":
        "Nascondi tutto",
    "Horizontal":
        "Orizzontale",
    "I independently verified this distance from an external physical reference":
        "Ho verificato questa distanza in modo indipendente da un riferimento fisico esterno",
    "INSERT chain":
        "Catena di INSERT",
    "INSUNITS unset":
        "INSUNITS non impostato",
    "Information":
        "Informazione",
    "Initial raw-coordinate view window":
        "Finestra di vista iniziale in coordinate grezze",
    "Insufficient geometric evidence for selected unit":
        "Indizi geometrici insufficienti per l'unità scelta",
    "Known physical distance":
        "Distanza fisica nota",
    "L-shaped contour":
        "Contorno a L",
    "Label references were inconsistent; scale not used":
        "Riferimenti delle etichette incoerenti; scala non usata",
    "Label rejection diagnostics":
        "Diagnostica delle etichette scartate",
    "Label scale could not be used: {0}":
        "Impossibile usare la scala delle etichette: {0}",
    "Label scale not used; choose a unit or calibrate manually":
        "Scala delle etichette non usata; scegliere un'unità o calibrare a mano",
    "Layer":
        "Layer",
    "Layers":
        "Layer",
    "Load saved calibration":
        "Carica la calibrazione salvata",
    "Loaded read-only · {0:.2f}s · {1}":
        "Caricato in sola lettura · {0:.2f}s · {1}",
    "Loaded read-only · {0:.2f}s · {1} unsupported/unrendered entity instances · {2}":
        "Caricato in sola lettura · {0:.2f}s · {1} istanze di entità non supportate/non rese · {2}",
    "Loaded saved references for the exact source path and content hash. Review before applying.":
        "Riferimenti salvati caricati per lo stesso percorso sorgente e lo stesso hash del contenuto. Controllare prima di applicare.",
    "Low evidence · not a source axis":
        "Indizio debole · non è un asse sorgente",
    "Low-evidence references":
        "Riferimenti con indizio debole",
    "MINSERT placement":
        "Inserimento MINSERT",
    "Measurement confidence":
        "Affidabilità della misura",
    "Measurement unit basis":
        "Base dell'unità di misura",
    "Multi-column axis estimates":
        "Stime di assi con più pilastri",
    "Multiple DIMENSION scale groups occur inside this region; select a spatially coherent subregion or choose references individually.":
        "In quest'area ci sono più gruppi di scala DIMENSION; scegliere una sottoarea spazialmente coerente o i riferimenti uno per uno.",
    "Multiple numerical scale groups lie in this region. Select a spatially coherent subregion or choose proposals individually.":
        "In quest'area ci sono più gruppi di scala numerica. Scegliere una sottoarea spazialmente coerente o le proposte una per una.",
    "Next: choose the unit, then Analysis → Select analysis region around one floor plan and Analyze selected region (or Analyze whole drawing if the file is a single plan)":
        "Poi: scegliere l'unità, quindi Analisi → Scegli l'area di analisi attorno a una pianta e Analizza l'area scelta (o Analizza tutto il disegno se il file contiene una sola pianta)",
    "No analysis result":
        "Nessun risultato di analisi",
    "No calibration references entered":
        "Nessun riferimento di calibrazione inserito",
    "No calibration references entered. {0}":
        "Nessun riferimento di calibrazione inserito. {0}",
    "No drawing":
        "Nessun disegno",
    "No multi-geometry scale group.":
        "Nessun gruppo di scala con più geometrie.",
    "No result":
        "Nessun risultato",
    "No result yet":
        "Ancora nessun risultato",
    "No successful analysis result is available to export":
        "Nessun risultato di analisi riuscito da esportare",
    "No usable DIMENSION reference lies in this region. Use a known local WCS span instead.":
        "Nessun riferimento DIMENSION utilizzabile in quest'area. Usare invece una luce WCS locale nota.",
    "No usable DIMENSION reference lies inside the selected region; use a known local WCS span instead.":
        "Nessun riferimento DIMENSION utilizzabile nell'area scelta; usare invece una luce WCS locale nota.",
    "No usable dimension-based scale group was found.":
        "Non è stato trovato alcun gruppo di scala utilizzabile dalle quote.",
    "No usable dimension-derived scale proposal was found.":
        "Non è stata trovata alcuna proposta di scala utilizzabile dalle quote.",
    "None recorded":
        "Nulla di registrato",
    "Not checked":
        "Non controllato",
    "Not selected":
        "Non scelto",
    "Not stated":
        "Non indicato",
    "Objects":
        "Oggetti",
    "One reference; not cross-checked and not physically verified.":
        "Un solo riferimento; non confrontato e non verificato fisicamente.",
    "Only DXF and DWG drawings are supported":
        "Sono supportati solo disegni DXF e DWG",
    "Open CAD drawing":
        "Apri un disegno CAD",
    "Open DXF (Ctrl+O)":
        "Apri DXF (Ctrl+O)",
    "Open DXF / DWG…":
        "Apri DXF / DWG…",
    "Open a DXF or DWG before analysis":
        "Aprire un DXF o DWG prima dell'analisi",
    "Open a drawing before calibrating its scale":
        "Aprire un disegno prima di calibrarne la scala",
    "Original WCS region":
        "Area WCS originale",
    "Original message":
        "Messaggio originale",
    "Owner-reviewed project measurements support drawing-derived section dimensions. Independent physical verification and physical prescreens remain separate.":
        "Le misure di progetto verificate dal proprietario supportano le dimensioni di sezione ricavate dal disegno. La verifica fisica indipendente e le preselezioni fisiche restano separate.",
    "Paired line geometry":
        "Geometria di linee accoppiate",
    "Paired source LINE handles":
        "Handle delle LINE sorgente accoppiate",
    "Parent INSERT handle":
        "Handle dell'INSERT padre",
    "Physical beam verified":
        "Trave fisica verificata",
    "Physical dimensions":
        "Dimensioni fisiche",
    "Physical distance":
        "Distanza fisica",
    "Physical prescreen reason":
        "Motivo della preselezione fisica",
    "Physical prescreen status":
        "Stato della preselezione fisica",
    "Physical scale confidence":
        "Affidabilità della scala fisica",
    "Physical section dimensions (scale hypothesis)":
        "Dimensioni fisiche di sezione (ipotesi di scala)",
    "Physical type":
        "Tipo fisico",
    "Pick WCS point {0} in the viewport; ESC cancels point selection.":
        "Scegliere il punto WCS {0} nella vista; ESC annulla la scelta.",
    "Pick point {0} on drawing…":
        "Scegli il punto {0} sul disegno…",
    "Pick point {0}; endpoint/midpoint snaps are active. ESC cancels.":
        "Scegliere il punto {0}; snap a estremo/punto medio attivo. ESC annulla.",
    "Placement ID":
        "ID di inserimento",
    "Placement column":
        "Colonna di inserimento",
    "Placement row":
        "Riga di inserimento",
    "Point selection cancelled; calibration references were unchanged.":
        "Scelta del punto annullata; i riferimenti di calibrazione non sono cambiati.",
    "Point {0}":
        "Punto {0}",
    "Pre-screen: {0}":
        "Preselezione: {0}",
    "Properties":
        "Proprietà",
    "Property":
        "Proprietà",
    "Proximity candidate only":
        "Solo candidato per vicinanza",
    "Quit":
        "Esci",
    "Raw WCS axis endpoints":
        "Estremi grezzi dell'asse WCS",
    "Raw corners WCS":
        "Vertici grezzi WCS",
    "Raw dimensions":
        "Dimensioni grezze",
    "Raw section dimensions":
        "Dimensioni grezze di sezione",
    "Raw span":
        "Luce grezza",
    "Raw units per physical unit":
        "Unità grezze per unità fisica",
    "Raw world coordinate in the source drawing":
        "Coordinata globale grezza nel disegno sorgente",
    "Raw → candidate":
        "Grezzo → candidato",
    "Re-running with label scale {0}, column layer {1}…":
        "Nuova analisi con la scala delle etichette {0}, layer dei pilastri {1}…",
    "Read-only desktop DXF viewer prototype":
        "Prototipo di visualizzatore DXF desktop in sola lettura",
    "Reading CAD drawing…":
        "Lettura del disegno CAD…",
    "Reason":
        "Motivo",
    "Reason code / text":
        "Codice / testo del motivo",
    "Rectangular contour":
        "Contorno rettangolare",
    "Reference not added: {0}":
        "Riferimento non aggiunto: {0}",
    "Reference source":
        "Fonte del riferimento",
    "Reference {0}":
        "Riferimento {0}",
    "Region":
        "Area",
    "Region selection is too small":
        "L'area scelta è troppo piccola",
    "Region set to '{0}'. Check the orange frame, then Analyze selected region.":
        "Area impostata su «{0}». Controllare la cornice arancione, poi Analizza l'area scelta.",
    "Region: not selected":
        "Area: non scelta",
    "Region: whole drawing (single floor plan)":
        "Area: tutto il disegno (una sola pianta)",
    "Regulatory status":
        "Stato normativo",
    "Remove selected":
        "Rimuovi la selezione",
    "Result":
        "Risultato",
    "Review status":
        "Stato della verifica",
    "Run the existing analysis engine without blocking the interface":
        "Avvia il motore di analisi senza bloccare l'interfaccia",
    "Running existing engine…":
        "Motore in esecuzione…",
    "SOURCE CAD geometry":
        "Geometria CAD SORGENTE",
    "Saved calibration record is invalid: {0}":
        "Il record di calibrazione salvato non è valido: {0}",
    "Saved references loaded for the exact source path and hash; {0}. Review before applying.":
        "Riferimenti salvati caricati per lo stesso percorso sorgente e lo stesso hash; {0}. Controllare prima di applicare.",
    "Scale evidence level":
        "Livello dell'indizio di scala",
    "Scale found in column labels":
        "Scala trovata nelle etichette dei pilastri",
    "Scale group":
        "Gruppo di scala",
    "Scale groups":
        "Gruppi di scala",
    "Scale hypotheses (raw/cm)":
        "Ipotesi di scala (grezzo/cm)",
    "Scale source":
        "Fonte della scala",
    "Scope is determined only from DIMENSION WCS definition points and the selected analysis rectangle.":
        "L'ambito è determinato solo dai punti di definizione WCS delle DIMENSION e dal rettangolo di analisi scelto.",
    "Scope note: {0} DIMENSION object(s) occur in block definitions and are not included in modelspace scale proposals.":
        "Nota sull'ambito: {0} oggetti DIMENSION si trovano in definizioni di blocco e non sono inclusi nelle proposte di scala dello spazio modello.",
    "Section note evidence":
        "Indizio dalla nota di sezione",
    "Section note within notation precision; unresolved":
        "Nota di sezione entro la precisione di scrittura; non risolto",
    "Select a rectangular analysis region first, or use Analysis → Analyze whole drawing as one floor plan":
        "Scegliere prima un'area di analisi rettangolare, oppure usare Analisi → Analizza tutto il disegno come un'unica pianta",
    "Select analysis region (drag rectangle)":
        "Scegli l'area di analisi (trascina un rettangolo)",
    "Select analysis region…":
        "Scegli l'area di analisi…",
    "Select or enter both WCS points A and B before adding this reference.":
        "Scegliere o inserire entrambi i punti WCS A e B prima di aggiungere questo riferimento.",
    "Select the source layer used by the {0} analysis. This is independent of source-layer visibility.":
        "Scegliere il layer sorgente usato dall'analisi «{0}». È indipendente dalla visibilità dei layer sorgente.",
    "Selected analysis unit":
        "Unità di analisi scelta",
    "Selected source text · handle {0}":
        "Testo sorgente scelto · handle {0}",
    "Selected unit conflicts with drawing header":
        "L'unità scelta è in conflitto con l'intestazione del disegno",
    "Selected unit differs from geometric hypothesis":
        "L'unità scelta differisce dall'ipotesi geometrica",
    "Selected {0} · source handle {1}":
        "{0} scelto · handle sorgente {1}",
    "Selection source":
        "Fonte della selezione",
    "Separate output required":
        "Uscita separata richiesta",
    "Severity":
        "Gravità",
    "Show All":
        "Mostra tutto",
    "Show or hide {0} analysis overlays; source drawing layers are controlled separately":
        "Mostra o nascondi le sovrapposizioni di analisi «{0}»; i layer del disegno sorgente si regolano separatamente",
    "Show source drawing":
        "Mostra il disegno sorgente",
    "Show/hide layer {0}":
        "Mostra/nascondi il layer {0}",
    "Some geometry was excluded by region policy":
        "Parte della geometria è stata esclusa dalla regola dell'area",
    "Source / provenance":
        "Fonte / provenienza",
    "Source A={0}; B={1}; calibration A={2}; B={3}; DIMENSION measurement={4}; DIMTYPE={5}; coordinate basis={6}; DIMLFAC raw={7}; effective={8}; raw override={9!r}":
        "Sorgente A={0}; B={1}; calibrazione A={2}; B={3}; misura DIMENSION={4}; DIMTYPE={5}; base delle coordinate={6}; DIMLFAC grezzo={7}; effettivo={8}; sostituzione grezza={9!r}",
    "Source WCS outline vertices":
        "Vertici del contorno WCS sorgente",
    "Source axes":
        "Assi sorgente",
    "Source axis":
        "Asse sorgente",
    "Source axis {0:03d} · {1}":
        "Asse sorgente {0:03d} · {1}",
    "Source closed-cycle topology":
        "Topologia di ciclo chiuso sorgente",
    "Source cycle handles":
        "Handle del ciclo sorgente",
    "Source drawing changed after it was loaded; reload before analysis":
        "Il disegno sorgente è cambiato dopo il caricamento; ricaricarlo prima dell'analisi",
    "Source drawing label matched":
        "Etichetta del disegno sorgente abbinata",
    "Source drawing remains read-only; generated DXF output is temporary":
        "Il disegno sorgente resta in sola lettura; il DXF generato è temporaneo",
    "Source drawing semantic candidate":
        "Elemento candidato del disegno sorgente",
    "Source entity INSERT contexts":
        "Contesti INSERT dell'entità sorgente",
    "Source entity type":
        "Tipo di entità sorgente",
    "Source geometry supports conflicting standard unit hypotheses. The selected unit remains an analysis assumption, not a verified physical scale.":
        "La geometria sorgente supporta ipotesi di unità standard in conflitto. L'unità scelta resta un'ipotesi di analisi, non una scala fisica verificata.",
    "Source geometry type":
        "Tipo di geometria sorgente",
    "Source geometry {0}{1}; dimensions {2} raw drawing units; {3}":
        "Geometria sorgente {0}{1}; dimensioni {2} unità grezze del disegno; {3}",
    "Source handle":
        "Handle sorgente",
    "Source handle unresolved":
        "Handle sorgente non risolto",
    "Source handles":
        "Handle sorgente",
    "Source handles unavailable":
        "Handle sorgente non disponibili",
    "Source label handle":
        "Handle dell'etichetta sorgente",
    "Source label layer":
        "Layer dell'etichetta sorgente",
    "Source label text":
        "Testo dell'etichetta sorgente",
    "Source layer visibility is independent":
        "La visibilità dei layer sorgente è indipendente",
    "Source layers":
        "Layer sorgente",
    "Source of the known physical distance":
        "Fonte della distanza fisica nota",
    "Source relation resolved":
        "Relazione sorgente risolta",
    "Source relations":
        "Relazioni sorgente",
    "Source semantic evidence":
        "Indizio di significato nella sorgente",
    "Source symbol topology · excluded from beam results":
        "Topologia di simbolo sorgente · esclusa dai risultati delle travi",
    "Source topology review":
        "Verifica della topologia sorgente",
    "Source topology · excluded from beam candidates":
        "Topologia sorgente · esclusa dalle travi candidate",
    "Source-axis geometry diagnostics":
        "Diagnostica della geometria degli assi sorgente",
    "Status":
        "Stato",
    "Structural CAD Analyzer — {0}":
        "Structural CAD Analyzer — {0}",
    "Summary":
        "Riepilogo",
    "Supporting source handles":
        "Handle sorgente a supporto",
    "T-shaped contour":
        "Contorno a T",
    "Technical axis candidate":
        "Asse tecnico candidato",
    "Technical axis record":
        "Record tecnico dell'asse",
    "Technical class":
        "Classe tecnica",
    "Technical finding code":
        "Codice tecnico del rilievo",
    "Technical geometry status":
        "Stato tecnico della geometria",
    "Technical region policy":
        "Regola tecnica dell'area",
    "Technical shape code":
        "Codice tecnico della forma",
    "Technical source-label status":
        "Stato tecnico dell'etichetta sorgente",
    "Text handle / value":
        "Handle / valore del testo",
    "The active calibration changed; previous analysis results were cleared.":
        "La calibrazione attiva è cambiata; i risultati di analisi precedenti sono stati cancellati.",
    "The current engine stage completed; no partial result was accepted.":
        "La fase attuale del motore è terminata; nessun risultato parziale è stato accettato.",
    "The header and geometry-based unit hypothesis disagree. Physical units remain unresolved.":
        "L'intestazione e l'ipotesi di unità geometrica non concordano. Le unità fisiche restano non risolte.",
    "The original source entity could not be resolved with sufficient confidence.":
        "Non è stato possibile risolvere l'entità sorgente originale con sufficiente affidabilità.",
    "The selected analysis unit conflicts with the DXF header. The selected unit was retained; physical units remain unverified.":
        "L'unità di analisi scelta è in conflitto con l'intestazione DXF. L'unità scelta è stata mantenuta; le unità fisiche restano non verificate.",
    "The selected unit differs from the geometry-based hypothesis. No automatic unit override was applied.":
        "L'unità scelta differisce dall'ipotesi geometrica. Non è stata applicata alcuna sostituzione automatica dell'unità.",
    "The source drawing cannot be used as the analysis output target.":
        "Il disegno sorgente non può essere usato come destinazione dell'uscita di analisi.",
    "The unit could not be determined automatically, but {0} column labels agree with the drawn shapes at one standard scale:\n\n    Scale: {1}  ({2:g} cm per drawing unit)\n    Column layer: {3}\n    Labels read: {4}\n\nCheck the title block (e.g. 1/50). If it matches, the analysis will use this scale as a calibration. It is read from the drawing, not physically verified; the report keeps that warning.\n\nAnalyse with this scale?":
        "Non è stato possibile determinare l'unità automaticamente, ma {0} etichette di pilastri concordano con le forme disegnate a una scala standard:\n\n    Scala: {1}  ({2:g} cm per unità di disegno)\n    Layer dei pilastri: {3}\n    Etichette lette: {4}\n\nControllare il cartiglio (ad es. 1/50). Se corrisponde, l'analisi userà questa scala come calibrazione. È letta dal disegno, non verificata fisicamente; il rapporto mantiene questo avviso.\n\nAnalizzare con questa scala?",
    "There is not enough independent geometry to validate the selected unit. Physical dimensions remain unverified.":
        "Non c'è abbastanza geometria indipendente per convalidare l'unità scelta. Le dimensioni fisiche restano non verificate.",
    "These are drawing-derived hypotheses, grouped by overlapping display-rounding intervals and distinct source handles; repeated graphics are not independent proof. ":
        "Sono ipotesi ricavate dal disegno, raggruppate per intervalli di arrotondamento di visualizzazione sovrapposti e per handle sorgente distinti; grafiche ripetute non sono una prova indipendente. ",
    "This file holds {0} floor plans: pick one in the Plan list of the Analysis toolbar (analysing the whole file as one plan is meaningless)":
        "Questo file contiene {0} piante: sceglierne una nell'elenco Pianta della barra Analisi (analizzare tutto il file come una sola pianta non ha senso)",
    'This file holds one floor plan beside other titled drawings (sections, details, tables): pick it in the Plan list of the Analysis toolbar so that only the plan is analysed':
        "Questo file contiene una pianta accanto ad altri disegni con titolo (sezioni, dettagli, tabelle): sceglila nell'elenco Pianta della barra Analisi perché venga analizzata solo la pianta",
    "This vertical geometry is an analysis candidate; its physical structural type is unresolved.":
        "Questa geometria verticale è un candidato di analisi; il suo tipo strutturale fisico non è risolto.",
    "Topology evidence":
        "Indizio topologico",
    "U-shaped contour":
        "Contorno a U",
    "UNIT AMBIGUOUS · automatic unit selection stopped":
        "UNITÀ AMBIGUA · selezione automatica dell'unità interrotta",
    "UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred":
        "UNITÀ AMBIGUA — analisi automatica interrotta; nessuna unità dedotta",
    "UNIT UNVERIFIED · DXF $INSUNITS={0} ({1}); header metadata does not verify physical units":
        "UNITÀ NON VERIFICATA · DXF $INSUNITS={0} ({1}); i metadati dell'intestazione non verificano le unità fisiche",
    "UNIT: CALIBRATION INCONSISTENT — analysis stopped":
        "UNITÀ: CALIBRAZIONE INCOERENTE — analisi interrotta",
    "UNIT: not analyzed":
        "UNITÀ: non analizzata",
    "Uncertain":
        "Incerto",
    "Uncertainty":
        "Incertezza",
    "Unclassified source-axis geometry":
        "Geometria d'asse sorgente non classificata",
    "Unit":
        "Unità",
    "Unit confidence":
        "Affidabilità dell'unità",
    "Unit confidence details":
        "Dettagli sull'affidabilità dell'unità",
    "Unit safety":
        "Sicurezza dell'unità",
    "Unit selection and DXF header conflict remain visible here":
        "La scelta dell'unità e il conflitto con l'intestazione DXF restano visibili qui",
    "Unit status code":
        "Codice di stato dell'unità",
    "Unit status unavailable — analysis failed":
        "Stato dell'unità non disponibile — analisi non riuscita",
    "Unit status: not analyzed":
        "Stato dell'unità: non analizzata",
    "Unresolved":
        "Non risolto",
    "Use when the file contains a single floor plan only (no sections or details); no region selection needed":
        "Usare solo se il file contiene una sola pianta (senza sezioni né dettagli); non serve scegliere l'area",
    "User-selected unit":
        "Unità scelta dall'utente",
    "User-selected unit agrees with header":
        "L'unità scelta dall'utente concorda con l'intestazione",
    "User-selected unit conflicts with header":
        "L'unità scelta dall'utente è in conflitto con l'intestazione",
    "User-selected unit conflicts with header and geometry hypothesis":
        "L'unità scelta dall'utente è in conflitto con l'intestazione e con l'ipotesi geometrica",
    "User-selected unit; header unit unknown":
        "Unità scelta dall'utente; unità dell'intestazione sconosciuta",
    "User-supplied calibration is an explicit scale hypothesis. WCS coordinates and geometry remain raw; INSUNITS conflicts and physical-check restrictions remain active. Physical evidence is user-attested, not software-audited.":
        "La calibrazione fornita dall'utente è un'ipotesi di scala esplicita. Coordinate WCS e geometria restano grezze; i conflitti INSUNITS e le restrizioni di controllo fisico restano attivi. La prova fisica è attestata dall'utente, non verificata dal software.",
    "Vertical":
        "Verticale",
    "Vertical candidate {0:03d} · {1}":
        "Candidato verticale {0:03d} · {1}",
    "Vertical classes: columns {0}":
        "Classi verticali: pilastri {0}",
    "Vertical geometry":
        "Geometria verticale",
    "Vertical geometry paths: {0} column-path records + {1} dedicated-wall-path records; {2} unique vertical geometries. Beam pairs {3} geometric + {4} uncertain; Axis motor separately: {5} vertical / {6} horizontal ({7})":
        "Percorsi della geometria verticale: {0} record dal percorso pilastri + {1} dal percorso pareti; {2} geometrie verticali uniche. Coppie di travi {3} geometriche + {4} incerte; motore degli assi a parte: {5} verticali / {6} orizzontali ({7})",
    "Vertical-element class requires review":
        "La classe dell'elemento verticale richiede una verifica",
    "View":
        "Vista",
    "View tools":
        "Strumenti di vista",
    "WCS aligned definition points":
        "Punti di definizione WCS allineati",
    "WCS closed outline; paired source LINEs {0}; grid-label TEXT #{1}; not classified as a beam":
        "Contorno WCS chiuso; LINE sorgente accoppiate {0}; TEXT dell'etichetta di griglia n.{1}; non classificato come trave",
    "WCS coordinate {0}; source geometry":
        "Coordinata WCS {0}; geometria sorgente",
    "WCS coordinate {0}; supporting columns {1}; support spread {2}":
        "Coordinata WCS {0}; pilastri a supporto {1}; dispersione del supporto {2}",
    "WCS coordinates; raw drawing units":
        "Coordinate WCS; unità grezze del disegno",
    "WCS point {0}":
        "Punto WCS {0}",
    "WCS region: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}":
        "Area WCS: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}",
    "WCS span":
        "Luce WCS",
    "WCS witness points projected along OCS dimension direction":
        "Punti testimone WCS proiettati lungo la direzione di quota OCS",
    "Wait for or cancel the current analysis before changing the region.":
        "Attendere la fine dell'analisi in corso o annullarla prima di cambiare l'area.",
    "Wait for or cancel the running analysis before clearing calibration.":
        "Attendere la fine dell'analisi in corso o annullarla prima di cancellare la calibrazione.",
    "Wait for the current analysis to finish before opening another drawing":
        "Attendere la fine dell'analisi in corso prima di aprire un altro disegno",
    "Wall candidates":
        "Pareti candidate",
    "Wall shape {0:03d} · {1}":
        "Forma di parete {0:03d} · {1}",
    "Wall-shape candidate":
        "Forma di parete candidata",
    "Wall-type candidate":
        "Tipo di parete candidato",
    "Walls":
        "Pareti",
    "Warning":
        "Avviso",
    "Whole drawing = one plan":
        "Tutto il disegno = una pianta",
    "Witness + baseline handles":
        "Handle testimone + di base",
    "Write estimated axes to DXF (AKS_TAHMIN)":
        "Scrivi gli assi stimati nel DXF (AKS_TAHMIN)",
    "X {0:,.3f}   Y {1:,.3f}   (raw drawing units)":
        "X {0:,.3f}   Y {1:,.3f}   (unità grezze del disegno)",
    "X —   Y —   (raw drawing units)":
        "X —   Y —   (unità grezze del disegno)",
    "Zoom in":
        "Ingrandisci",
    "Zoom in (+)":
        "Ingrandisci (+)",
    "Zoom out":
        "Riduci",
    "Zoom out (−)":
        "Riduci (−)",
    "bbox {0}, {1} — {2}, {3} raw units":
        "bbox {0}; {1} — {2}; {3} unità grezze",
    "boundary review {0}":
        "verifica del contorno {0}",
    "display text unavailable":
        "testo di visualizzazione non disponibile",
    "free WCS point · no snap within 14 screen pixels":
        "punto WCS libero · nessuno snap entro 14 pixel",
    "no detail heading":
        "nessun titolo di dettaglio",
    "non-finite WCS definition point":
        "punto di definizione WCS non finito",
    "non-finite dimension measurement or projected point":
        "misura di quota o punto proiettato non finito",
    "non-positive or non-finite dimension data":
        "dati di quota nulli, negativi o non finiti",
    "original definition points retained":
        "punti di definizione originali mantenuti",
    "owner-reviewed drawing scale":
        "scala del disegno verificata dal proprietario",
    "section note {0} #{1}":
        "nota di sezione {0} n.{1}",
    "selected region and exact source hash":
        "area scelta e hash sorgente esatto",
    "unrepresentable dimension scale proposal":
        "proposta di scala da quota non rappresentabile",
    "unverified scale hypothesis":
        "ipotesi di scala non verificata",
    "user-attested external references":
        "riferimenti esterni attestati dall'utente",
    "virtual/no handle":
        "virtuale/senza handle",
    "wall candidates {0}":
        "pareti candidate {0}",
    "whole drawing and exact source hash":
        "tutto il disegno e hash sorgente esatto",
    "zero DIMLFAC cannot produce a usable length proposal":
        "un DIMLFAC nullo non può dare una lunghezza utilizzabile",
    "{0} dimension-derived scale group(s) are listed; none is applied.":
        "Sono elencati {0} gruppi di scala ricavati dalle quote; nessuno è applicato.",
    "{0} distinct WCS spans; numerical consistency only, not physical verification.":
        "{0} luci WCS distinte; solo coerenza numerica, non verifica fisica.",
    "{0} distinct references are user-attested as externally verified. The software has not independently audited those sources.":
        "{0} riferimenti distinti sono attestati dall'utente come verificati esternamente. Il software non ha verificato tali fonti.",
    "{0} errors, {1} warnings, {2} notes. Counts are geometric candidates, not verified members.":
        "{0} errori, {1} avvisi, {2} note. I numeri sono candidati geometrici, non elementi verificati.",
    "{0} multi-geometry groups; largest: {1}":
        "{0} gruppi con più geometrie; il più grande: {1}",
    "{0} paired beams ({1} with a source label)":
        "{0} travi accoppiate ({1} con etichetta sorgente)",
    "{0} plans found — choose…":
        "{0} piante trovate — scegli…",
    "{0} to review":
        "{0} da verificare",
    "{0} vertical elements: ":
        "{0} elementi verticali: ",
    "{0} wall candidates":
        "{0} pareti candidate",
    "{0} {1}: {2} independent source geometry / {3} labels":
        "{0} {1}: {2} geometrie sorgente indipendenti / {3} etichette",
    "{0} · source label {1} · physical member unverified":
        "{0} · etichetta sorgente {1} · elemento fisico non verificato",
    "{0}: 1 {1} = {2:.12g} raw CAD units. Raw WCS geometry is unchanged. {3}":
        "{0}: 1 {1} = {2:.12g} unità CAD grezze. La geometria WCS grezza non cambia. {3}",
    "{0}: conflicting or insufficient references. Analysis will not run.":
        "{0}: riferimenti in conflitto o insufficienti. L'analisi non verrà eseguita.",
    "Language / Dil":
        "Lingua / Dil",
    "Wait for the current reading or analysis to finish before changing the language.":
        "Attendere la fine della lettura o dell'analisi in corso prima di cambiare lingua.",
    "Interface language for this run (tr, en, de, fr, it, es or sv); read at start-up":
        "Lingua dell'interfaccia per questa esecuzione (tr, en, de, fr, it, es o sv); letta all'avvio",
    "Use":
        "Usa",
    "On":
        "Attivo",
    "{0} columns":
        "{0} pilastri",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit":
        "UNITÀ: PERSONALIZZATA {0} · {1:.8g} grezzo/unità",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit · {2}":
        "UNITÀ: PERSONALIZZATA {0} · {1:.8g} grezzo/unità · {2}",
    "{0} · {1} · {2:,} displayed{3}":
        "{0} · {1} · {2:,} mostrati{3}",
    "UNIT: {0} · {1} · {2}":
        "UNITÀ: {0} · {1} · {2}",
    "none":
        "nessuno",
    "unavailable":
        "non disponibile",
    "unresolved":
        "non risolto",
    "Displayed category":
        "Categoria mostrata",
    "Displayed result":
        "Risultato mostrato",
    "Displayed evidence":
        "Indizio mostrato",
    "Source handle(s)":
        "Handle sorgente",
    "Display details":
        "Dettagli di visualizzazione",
    "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.\n\nPrepare the plan in AutoCAD as a separate DWG/DXF file (WBLOCK). Then open it: File → Open DXF / DWG… (Ctrl+O), a recent file, or drag a .dxf / .dwg file here.":
        "Caricare solo la carpenteria in cemento armato di un singolo piano. Il caricamento di piante architettoniche, sezioni, dettagli di armatura o tavole miste può causare risultati di analisi errati.\n\nPreparare la pianta in AutoCAD come file DWG/DXF separato (WBLOCK). Poi aprirla: File → Apri DXF / DWG… (Ctrl+O), un file recente, oppure trascinare qui un file .dxf / .dwg.",
    "Recent files":
        "File recenti",
    "Export element list (CSV)…":
        "Esporta l'elenco degli elementi (CSV)…",
    "Columns, walls and beams with labels, sizes and classes, for a spreadsheet":
        "Pilastri, pareti e travi con etichette, dimensioni e classi, per un foglio di calcolo",
    "CSV tables (*.csv)":
        "Tabelle CSV (*.csv)",
    "{0} elements written to {1}":
        "{0} elementi scritti in {1}",
    "Search results: label, class, handle… (Ctrl+F)":
        "Cerca nei risultati: etichetta, classe, handle… (Ctrl+F)",
    "Search results":
        "Cerca nei risultati",
    "Help":
        "Aiuto",
    "User guide…":
        "Guida all'uso…",
    "User guide":
        "Guida all'uso",
    "Close":
        "Chiudi",
    "◀ Previous uncertain":
        "◀ Incerto precedente",
    "Next uncertain ▶":
        "Incerto successivo ▶",
    "Go to the previous uncertain item (Shift+F3)":
        "Vai all'elemento incerto precedente (Shift+F3)",
    "Go to the next uncertain item (F3)":
        "Vai all'elemento incerto successivo (F3)",
    "Next uncertain item":
        "Elemento incerto successivo",
    "Previous uncertain item":
        "Elemento incerto precedente",
    "No uncertain items in the results":
        "Nessun elemento incerto nei risultati",
    "Uncertain item {0} of {1}":
        "Elemento incerto {0} di {1}",
    "{0} s":
        "{0} s",
    "{0} min {1} s":
        "{0} min {1} s",
    "{0} · {1} · {2}":
        "{0} · {1} · {2}",
    "{0} {1}":
        "{0} {1}",
    "reading the drawing":
        "lettura del disegno",
    "columns":
        "pilastri",
    "walls":
        "pareti",
    "beams":
        "travi",
    "classifying columns and walls":
        "classificazione di pilastri e pareti",
    "axes":
        "assi",
    "writing the result":
        "scrittura del risultato",
    "Check":
        "Controllo",
    "You marked this result as correct":
        "Avete segnato questo risultato come corretto",
    "You marked this result as wrong":
        "Avete segnato questo risultato come errato",
    "Not checked yet: right-click, or Ctrl+1 correct / Ctrl+2 wrong":
        "Non ancora controllato: clic destro, oppure Ctrl+1 corretto / Ctrl+2 errato",
    "Select a result row first":
        "Scegliete prima una riga di risultato",
    "This row has no source handle; it cannot be marked":
        "Questa riga non ha un handle sorgente; non può essere segnata",
    "The check could not be saved: {0}":
        "Impossibile salvare il controllo: {0}",
    "Checked results in this drawing: {0} correct, {1} wrong":
        "Risultati controllati in questo disegno: {0} corretti, {1} errati",
    "Mark as correct (Ctrl+1)":
        "Segna come corretto (Ctrl+1)",
    "Mark as wrong (Ctrl+2)":
        "Segna come errato (Ctrl+2)",
    "Clear check mark (Ctrl+0)":
        "Togli il segno di controllo (Ctrl+0)",
    "Mark result as correct":
        "Segna il risultato come corretto",
    "Mark result as wrong":
        "Segna il risultato come errato",
    "Clear check mark":
        "Togli il segno di controllo",
    "Open error log folder":
        "Apri la cartella del registro errori",
    "The error log folder could not be created: {0}":
        "Impossibile creare la cartella del registro errori: {0}",
    "Could not open error log folder":
        "Impossibile aprire la cartella del registro",
    "The system file manager did not open this folder:\n{0}\n\nUse Copy path to open it manually.":
        "Il file manager non ha aperto questa cartella:\n{0}\n\nUsa Copia percorso per aprirla manualmente.",
    "Copy path":
        "Copia percorso",
    "Export check marks (JSON)…":
        "Esporta i segni di controllo (JSON)…",
    "Your correct/wrong marks for this drawing, without file names, as ground truth":
        "I vostri segni corretto/errato per questo disegno, senza nomi di file, come riferimento (ground truth)",
    "No check marks for this drawing yet":
        "Nessun segno di controllo per questo disegno",
    "JSON files (*.json)":
        "File JSON (*.json)",
    "{0} check marks written to {1}":
        "{0} segni di controllo scritti in {1}",
    "Quick start…":
        "Guida rapida…",
    "Quick start":
        "Guida rapida",
    "Keyboard and mouse…":
        "Tastiera e mouse…",
    "Keyboard and mouse":
        "Tastiera e mouse",
    "1. Open a DXF or DWG (Ctrl+O, Recent files, or drag it onto the window). The source is never changed.\n2. A file with a single plan can use Whole drawing = one plan. If the sheet holds several floor plans, pick one in the Plan list; otherwise use 1 · Select region and drag a rectangle around one floor plan.\n3. Press 2 · Analyze region. If the unit is unclear (e.g. a 1/50 sheet drawn in paper metres), the program offers the scale it reads from the column labels; accept it only if it matches the title block.\n4. Read the Summary row first. Double-click a result row to zoom to it; Ctrl+F searches the results.\n5. File → Export element list (CSV) gives a spreadsheet; Export analysis DXF gives the marked drawing.\n\nEvery class is a candidate found from geometry and labels; an engineer checks it before use.":
        "1. Aprire un DXF o DWG (Ctrl+O, File recenti, o trascinarlo sulla finestra). La sorgente non viene mai modificata.\n2. Un file con una sola pianta può usare Tutto il disegno = una pianta. Se la tavola contiene più piante, sceglierne una nell'elenco Pianta; altrimenti usare 1 · Scegli l'area e tracciare un rettangolo attorno a una pianta.\n3. Premere 2 · Analizza l'area. Se l'unità non è chiara (ad es. una tavola 1/50 disegnata in metri carta), il programma propone la scala letta dalle etichette dei pilastri; accettarla solo se corrisponde al cartiglio.\n4. Leggere prima la riga Riepilogo. Doppio clic su una riga di risultato per ingrandire l'elemento; Ctrl+F cerca nei risultati.\n5. File → Esporta l'elenco degli elementi (CSV) dà un foglio di calcolo; Esporta il DXF di analisi dà il disegno annotato.\n\nOgni classe è un candidato trovato da geometria ed etichette; un ingegnere la verifica prima dell'uso.",
    "Ctrl+O  open drawing\nF  fit drawing\n+ / −  zoom\nMouse wheel  zoom at the pointer\nMiddle button drag  pan\nEsc  cancel the current interaction\nCtrl+F  search results\nDouble-click a result  zoom to the element\nF3 / Shift+F3  next / previous uncertain item\nCtrl+1 / Ctrl+2 / Ctrl+0  mark the result correct / wrong, clear the mark\nF1  user guide\nCtrl+Q  quit":
        "Ctrl+O  apri disegno\nF  adatta il disegno\n+ / −  zoom\nRotella  zoom sul puntatore\nTrascinamento col tasto centrale  sposta la vista\nEsc  annulla l'interazione in corso\nCtrl+F  cerca nei risultati\nDoppio clic su un risultato  ingrandisci l'elemento\nF3 / Shift+F3  elemento incerto successivo / precedente\nCtrl+1 / Ctrl+2 / Ctrl+0  segna il risultato corretto / errato, togli il segno\nF1  guida all'uso\nCtrl+Q  esci",
    "Show only this layer":
        "Mostra solo questo layer",
    "Show only these {0} layers":
        "Mostra solo questi {0} layer",
    "Design code":
        "Normativa di progetto",
    "TBDY 2018 (Turkish Building Earthquake Code)":
        "TBDY 2018 (Normativa sismica turca per gli edifici)",
    "EN 1998-1:2004 (Eurocode 8, experimental)":
        "EN 1998-1:2004 (Eurocodice 8, sperimentale)",
    "Wall definition and minimum column prescreen thresholds; applies to the next analysis":
        "Definizione di parete e soglie minime di preselezione dei pilastri; vale per la prossima analisi",
    "Design code: {0}. It applies to the next analysis.":
        "Normativa di progetto: {0}. Vale per la prossima analisi.",
    "({0:.12g}, {1:.12g}) WCS · manual":
        "({0:.12g}, {1:.12g}) WCS · manuale",
    "{0} snap · {1} · {2}":
        "snap {0} · {1} · {2}",
    "Endpoint":
        "Estremo",
    "Midpoint":
        "Punto medio",
    "label {0}: {1} #{2}":
        "etichetta {0}: {1} n.{2}",
    ", {0} uncertain":
        ", {0} incerti",
    "uncertain {0}":
        "incerti {0}",
    "DIMENSION {0}; layer {1}; unresolved DIMLFAC":
        "DIMENSION {0}; layer {1}; DIMLFAC non risolto",
    "Beam layer from beam labels: {0} ({1} of {2} beam labels sit next to two parallel lines spaced by their width on this layer). It is selected together with the scale.":
        "Layer delle travi dalle etichette delle travi: {0} ({1} delle {2} etichette di travi sono accanto a due linee parallele distanti quanto la loro larghezza su questo layer). Viene scelto insieme alla scala.",

    'Development build': 'Versione di sviluppo',
    'Loading application modules…': 'Caricamento dei moduli…',
    'Restoring preferences…': 'Ripristino delle preferenze…',
    'Preparing workspace…': 'Preparazione dell’area di lavoro…',
    'About SCA': 'Informazioni su SCA',
    'macOS did not provide an accessible display. Open Structural CAD Analyzer from Finder in your normal desktop session.': 'macOS non ha fornito uno schermo accessibile. Apri Structural CAD Analyzer dal Finder nella normale sessione desktop.',
    'Drawing region':
        'Area di disegno',
    'Scale stated by labels':
        'Scala indicata dalle etichette',
    "No scale could be suggested for the whole sheet. In this drawing region the column labels indicate the scale {0} (column layer '{1}', {2} matches). Select this region as the analysis region and run the analysis again; the suggestion applies to that region only. Region corners: {3}":
        "Non è stato possibile proporre una scala per l'intera tavola. In quest'area di disegno le etichette dei pilastri indicano la scala {0} (layer dei pilastri '{1}', {2} corrispondenze). Selezionate quest'area come area di analisi ed eseguite di nuovo l'analisi; la proposta vale solo per quest'area. Vertici dell'area: {3}",
    '{0} drawing regions state a scale — choose…':
        '{0} aree di disegno indicano una scala — scegliere…',
    'Region · {0} · {1} matches':
        'Area · {0} · {1} corrispondenze',
    'Wait until the drawing has loaded':
        'Attendere il caricamento del disegno',
    'Unit evidence':
        'Evidenze sull’unità',
    'not stated':
        'non indicata',
    'The DXF header says {0}, but the measured column sizes indicate {1}. This conflict is not resolved automatically.':
        'L’intestazione DXF indica {0}, ma le dimensioni misurate dei pilastri indicano {1}. Il conflitto non viene risolto automaticamente.',
    'The verified column sizes point to different units, so no unit is chosen automatically.':
        'Le dimensioni verificate dei pilastri indicano unità diverse; nessuna unità viene scelta automaticamente.',
    'Columns are drawn only with separate lines; the unit is not inferred from lines alone.':
        'I pilastri sono disegnati solo con linee separate; l’unità non viene dedotta dalle sole linee.',
    'The DXF header states a unit that automatic selection does not support.':
        'L’intestazione DXF indica un’unità non supportata dalla selezione automatica.',
    'Automatic selection needs at least {0} independent column sections, one of them a verified rectangle; this drawing area gave {1}.':
        'La selezione automatica richiede almeno {0} sezioni di pilastro indipendenti, di cui un rettangolo verificato; quest’area del disegno ne ha fornite {1}.',
    'The verified sizes do not fit the column size range in any supported unit.':
        'Le dimensioni verificate non rientrano nell’intervallo dei pilastri in nessuna unità supportata.',
    'What you can do: if you know the drawing unit, choose it in the Unit list and run the analysis again (the report keeps this warning); or calibrate the scale from a known distance; or select a region that contains more labelled columns.':
        'Cosa potete fare: se conoscete l’unità del disegno, sceglietela nell’elenco Unità e rieseguite l’analisi (il rapporto mantiene questo avviso); oppure calibrate la scala da una distanza nota; oppure selezionate una regione con più pilastri etichettati.',
    'Header: {0} · Geometry: {1} · Sources: {2}/{3}':
        'Intestazione: {0} · Geometria: {1} · Fonti: {2}/{3}',
    'Unit indicated by geometry':
        'Unità indicata dalla geometria',
    'Independent column sections':
        'Sezioni di pilastro indipendenti',
    'Verified samples':
        'Campioni verificati',
    'Stop code':
        'Codice di arresto',
    'Finding group':
        'Gruppo di rilievi',
    '{0} findings · {1} distinct source handles. Double-click to list them.':
        '{0} rilievi · {1} handle sorgente distinti. Doppio clic per elencarli.',
    'Findings':
        'Rilievi',
    'Distinct source handles':
        'Handle sorgente distinti',
    'The drawing changed on disk while the language was changed; previous results were discarded.':
        'Il disegno è cambiato sul disco durante il cambio di lingua; i risultati precedenti sono stati scartati.',
    'Language':
        'Lingua',
    'Results carried over':
        'Risultati mantenuti',
    "These results were computed before the language change. Their codes and labels follow the new language; the engine's own reasons stay in the language the analysis ran in. Run the analysis again to have them in the new language.":
        'Questi risultati sono stati calcolati prima del cambio di lingua. Codici ed etichette seguono la nuova lingua; le motivazioni del motore restano nella lingua dell’analisi. Rieseguite l’analisi per averle nella nuova lingua.',
    'Results carried over to the new language; engine reasons keep the language of the analysis.':
        'Risultati mantenuti nella nuova lingua; le motivazioni del motore mantengono la lingua dell’analisi.',
    'The carried results do not belong to the reopened drawing or analysis region; they were discarded. Run the analysis again.':
        "I risultati trasferiti non appartengono al disegno riaperto o all'area di analisi; sono stati scartati. Eseguire di nuovo l'analisi.",
    'The drawing could not be opened again after the language change; previous results were discarded.':
        'Non è stato possibile riaprire il disegno dopo il cambio di lingua; i risultati precedenti sono stati scartati.',
    'missing or unreadable':
        'mancante o illeggibile',
    'Export refused':
        'Esportazione rifiutata',
    'The drawing on disk is no longer the version this output belongs to (analysed SHA-256 {0}…, on disk: {1}). Nothing was written. Open the drawing again and run the analysis on the current file.':
        "Il disegno su disco non è più la versione a cui appartiene questo output (SHA-256 analizzato {0}…, su disco: {1}). Non è stato scritto nulla. Riaprire il disegno ed eseguire l'analisi sul file attuale.",
    'Source file':
        'File sorgente',
    'Results belong to the previous version':
        'Risultati della versione precedente',
    'The file on disk changed after the analysis (analysed SHA-256 {0}…, on disk: {1}). These results belong to the previous version of the file; exports are disabled. Open the drawing again and run the analysis on the current file.':
        "Il file su disco è cambiato dopo l'analisi (SHA-256 analizzato {0}…, su disco: {1}). Questi risultati appartengono alla versione precedente del file; l'esportazione è disattivata. Riaprire il disegno ed eseguire l'analisi sul file attuale.",
    'Results belong to the previous version of the file (analysed SHA-256 {0}…); exports are disabled.':
        "I risultati appartengono alla versione precedente del file (SHA-256 analizzato {0}…); l'esportazione è disattivata.",
    'shown':
        'mostrata',
    'not resolved in viewport':
        'non risolta nella vista',
    ' · four source LINEs; closed WCS contour':
        ' · quattro LINE sorgente; contorno WCS chiuso',
    'no approximate label or note':
        'nessuna etichetta o nota vicina',
    'source tag {0} #{1} · {2}':
        'etichetta sorgente {0} #{1} · {2}',
    '{0} undecided geometries: beams {1}, vertical elements {2}, label-free wall candidates {3}; in two lists {4}; also decided elsewhere {5}':
        '{0} geometrie indecise: travi {1}, elementi verticali {2}, candidati pareti senza etichetta {3}; in due elenchi {4}; decise altrove {5}',
    'Competing hypotheses':
        'Ipotesi concorrenti',
    'Beam uncertainty rate':
        'Tasso di incertezza travi',
    'Vertical uncertainty rate':
        'Tasso di incertezza elementi verticali',
    'Uncertain inventory':
        'Inventario delle incertezze',
    'Each record needs human review; none is a verified member or a decided non-member':
        'Ogni voce richiede un controllo umano; nessuna è un elemento verificato o un non-elemento deciso',
    'One record per source geometry across every result list':
        'Una voce per geometria sorgente in tutti gli elenchi di risultati',
    'Report keys':
        'Chiavi del rapporto',
    # Finding codes that reached the results table untranslated (Beta 3 language audit).
    'Axis label not matched':
        "Etichetta dell'asse non associata",
    'Layers not recognised automatically':
        'Layer non riconosciuti automaticamente',
    'Whole drawing analysed as one plan':
        'Tutto il disegno analizzato come una pianta',
    'Beam or wall: not distinguishable':
        'Trave o parete: non distinguibile',
    'Yes':
        'Sì',
    'No':
        'No',
    'Conditional scale hypothesis':
        'Ipotesi di scala condizionata',
    'Unverified dimension':
        'Dimensione non verificata',
    'Exact geometry':
        'Geometria esatta',
    'Not enough free disk space. Free some space or choose another drive, then export again.':
        "Spazio su disco insufficiente. Liberate spazio o scegliete un'altra unità, poi esportate di nuovo.",
    'No permission to write in this folder. Choose a folder you own, e.g. Documents.':
        'Nessuna autorizzazione di scrittura in questa cartella. Scegliete una cartella vostra, ad es. Documenti.',
    'The folder does not exist or is not reachable. Choose another folder.':
        "La cartella non esiste o non è raggiungibile. Scegliete un'altra cartella.",
    'The file could not be written.':
        'Impossibile scrivere il file.',
    'Nothing else was changed; an existing file with this name was kept.':
        "Nient'altro è stato modificato; un file esistente con questo nome è stato conservato.",
    'Choose a .dxf or .dwg file. Other formats (PDF, images, text) cannot be analysed; save the plan as DXF in your CAD program first.':
        'Scegliete un file .dxf o .dwg. Altri formati (PDF, immagini, testo) non possono essere analizzati; salvate prima la pianta in DXF nel vostro programma CAD.',
    'The file is empty (0 bytes). It may still be copying or downloading; wait until it is complete, or save it again in your CAD program.':
        'Il file è vuoto (0 byte). Potrebbe essere ancora in copia o in download; attendete che sia completo, oppure salvatelo di nuovo nel vostro programma CAD.',
    'The file is empty (0 bytes).':
        'Il file è vuoto (0 byte).',
    'Unit ambiguous':
        'Unità ambigua',
    'Calibration invalid':
        'Calibrazione non valida',
    'unrecognized':
        'non riconosciuto',
    'unitless':
        'senza unità',
    'inches':
        'pollici',
    'feet':
        'piedi',
    'miles':
        'miglia',
    'unsupported code':
        'codice non supportato',
    'unset':
        'non impostato',
    'European drawings (also the sample plans demo_IT, demo_ES and demo_SV): choose Analysis → Design code → EN 1998-1 before analysing; European beam labels and wall layer names are recognised only under that profile.':
        "Disegni europei (anche le piante di esempio demo_IT, demo_ES e demo_SV): prima dell'analisi scegliere Analisi → Normativa di progetto → EN 1998-1; le etichette europee delle travi e i nomi dei layer delle pareti sono riconosciuti solo con questo profilo.",
}
